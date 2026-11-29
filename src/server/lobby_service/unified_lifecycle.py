"""Development registration/claims only. No native launch or authoritative results."""
import hashlib
import json
import uuid
from matchmaking import emit

PATHS = {'/v1/matches/register', '/v1/matches/readiness', '/v1/matches/observations', '/v1/matches/cancel', '/v1/matches/registration'}


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode('ascii')).hexdigest()


def uid(data, key, error):
    try:
        return str(uuid.UUID(data[key]))
    except (KeyError, ValueError, TypeError, AttributeError):
        raise error(400, 'invalid_uuid') from None


def fields(data, expected, error):
    if set(data) != set(expected):
        raise error(400, 'invalid_fields')


def busy(cur, pid):
    cur.execute('SELECT 1 FROM match_lifecycle.active_players WHERE player_id=%s', (pid,))
    return cur.fetchone() is not None


def close(cur, mid):
    cur.execute('UPDATE match_lifecycle.registrations SET closed_at=now() WHERE match_id=%s AND closed_at IS NULL', (mid,))
    if cur.rowcount:
        cur.execute("UPDATE matches.matches SET status='cancelled' WHERE match_id=%s AND status='created' AND integrity_status='pending'", (mid,))
        cur.execute('DELETE FROM match_lifecycle.active_players WHERE match_id=%s', (mid,))
        emit(cur, 'match.registration_closed', mid, {'match_id': mid})


def maintain(cur):
    cur.execute('SELECT match_id::text FROM match_lifecycle.registrations WHERE closed_at IS NULL AND expires_at<=now()')
    for (mid,) in cur.fetchall():
        close(cur, mid)


def snapshot(cur, mid, pid, error):
    cur.execute('''SELECT r.registered_by::text,r.roster,r.ruleset,r.closed_at,r.expires_at,m.status,m.integrity_status,
        (SELECT count(*) FROM match_lifecycle.readiness WHERE match_id=r.match_id)
        FROM match_lifecycle.registrations r JOIN matches.matches m USING(match_id) JOIN matches.participants p USING(match_id)
        WHERE r.match_id=%s AND p.player_id=%s''', (mid,pid))
    row=cur.fetchone()
    if row is None:
        raise error(404,'match_not_found')
    host,roster,rules,closed,expiry,status,integrity,accepted=row
    return {'match_id':mid,'registered_by':host,'roster':roster,'ruleset':rules,
            'closed':closed is not None,'expires_at':expiry.isoformat(),
            'accepted_players':accepted,'all_accepted':accepted==len(roster),
            'game_launch_supported':False,'match_status':status,'integrity_status':integrity}


def register(cur,pid,data,error):
    fields(data,('request_id','room_id','map_id','version_id'),error)
    rid=uid(data,'room_id',error); req=uid(data,'request_id',error)
    rules={'contract_version':1,'map_id':uid(data,'map_id',error),'version_id':uid(data,'version_id',error),'configuration':'human_membership_only'}
    request_hash=digest({'room_id':rid,'ruleset':rules})
    cur.execute('SELECT match_id::text,request_sha256 FROM match_lifecycle.registrations WHERE registered_by=%s AND request_id=%s',(pid,req))
    old=cur.fetchone()
    if old:
        if old[1]!=request_hash: raise error(409,'registration_conflict')
        return 200,snapshot(cur,old[0],pid,error)
    cur.execute('SELECT host_player_id::text FROM lobby.rooms WHERE room_id=%s AND closed_at IS NULL',(rid,))
    room=cur.fetchone()
    if not room or room[0]!=pid: raise error(403,'room_host_required')
    cur.execute('SELECT player_id::text FROM lobby.room_members WHERE room_id=%s ORDER BY player_id',(rid,))
    players=[r[0] for r in cur.fetchall()]
    if pid not in players or not 2<=len(players)<=8: raise error(409,'invalid_roster')
    for p in players:
        cur.execute('SELECT EXISTS(SELECT 1 FROM matchmaking.queue WHERE player_id=%s) OR EXISTS(SELECT 1 FROM matchmaking.reservations WHERE player_id=%s)',(p,p))
        if cur.fetchone()[0] or busy(cur,p): raise error(409,'player_busy')
    cur.execute('SELECT EXISTS(SELECT 1 FROM game.maps WHERE map_id=%s),EXISTS(SELECT 1 FROM game.versions WHERE version_id=%s)',(rules['map_id'],rules['version_id']))
    if not all(cur.fetchone()): raise error(400,'unknown_catalog_entry')
    roster=[{'slot':i+1,'player_id':p} for i,p in enumerate(players)]
    cur.execute("INSERT INTO matches.matches(mode,map_id,version_id) VALUES('normal',%s,%s) RETURNING match_id::text",(rules['map_id'],rules['version_id']))
    mid=cur.fetchone()[0]
    for member in roster:
        cur.execute('INSERT INTO matches.participants(match_id,slot,player_id) VALUES(%s,%s,%s)',(mid,member['slot'],member['player_id']))
    cur.execute("INSERT INTO match_evidence.contexts(match_id,origin,product_mode,room_id,ruleset_sha256,roster_sha256) VALUES(%s,'custom_lobby','normal',%s,%s,%s)",(mid,rid,digest(rules),digest(roster)))
    cur.execute("INSERT INTO match_lifecycle.registrations(match_id,registered_by,request_id,request_sha256,roster,ruleset,expires_at) VALUES(%s,%s,%s,%s,%s::jsonb,%s::jsonb,now()+interval '10 minutes')",(mid,pid,req,request_hash,encode(roster),encode(rules)))
    for p in players:
        cur.execute('INSERT INTO match_lifecycle.active_players(player_id,match_id) VALUES(%s,%s)',(p,mid))
    emit(cur,'match.registration_created',mid,{'match_id':mid,'origin':'custom_lobby','product_mode':'normal'})
    return 201,snapshot(cur,mid,pid,error)


def dispatch(cur,method,path,pid,data,error):
    if method!='POST' or path not in PATHS: raise error(404,'not_found')
    if path.endswith('/register'): return register(cur,pid,data,error)
    mid=uid(data,'match_id',error)
    before=snapshot(cur,mid,pid,error)
    if path.endswith('/registration'):
        fields(data,('match_id',),error); return 200,before
    if path.endswith('/cancel'):
        fields(data,('match_id',),error)
        if before['registered_by']!=pid: raise error(403,'registration_owner_required')
        close(cur,mid); return 200,snapshot(cur,mid,pid,error)
    if path.endswith('/readiness'):
        fields(data,('match_id',),error)
        if before['closed'] or before['match_status']!='created' or before['integrity_status']!='pending': raise error(409,'registration_closed')
        cur.execute('INSERT INTO match_lifecycle.readiness(match_id,player_id) VALUES(%s,%s) ON CONFLICT DO NOTHING',(mid,pid))
        if cur.rowcount: emit(cur,'match.registration_accepted',mid,{'match_id':mid,'player_id':pid})
        return 200,snapshot(cur,mid,pid,error)
    fields(data,('match_id','source_event_id','kind','payload'),error)
    ev=uid(data,'source_event_id',error); kind=data['kind']; payload=data['payload']
    if kind not in ('start_claim','end_claim','result_claim') or not isinstance(payload,dict): raise error(400,'invalid_observation')
    # Deliberately narrow opaque claim contract; no arbitrary free text or personal data.
    if set(payload)!= {'claim_sha256'} or not isinstance(payload['claim_sha256'],str) or len(payload['claim_sha256'])!=64 or any(c not in '0123456789abcdef' for c in payload['claim_sha256']): raise error(400,'invalid_observation')
    sha=digest(payload)
    cur.execute('SELECT observation_id::text,kind,payload_sha256 FROM match_evidence.observations WHERE match_id=%s AND player_id=%s AND source_event_id=%s',(mid,pid,ev))
    old=cur.fetchone()
    if old:
        if old[1:]!=(kind,sha): raise error(409,'observation_conflict')
        return 200,{'observation_id':old[0],'verified':False}
    if before['closed'] or before['match_status']!='created' or before['integrity_status']!='pending' or not before['all_accepted']: raise error(409,'registration_not_ready')
    cur.execute('SELECT count(*) FROM match_evidence.observations WHERE match_id=%s AND player_id=%s',(mid,pid))
    if cur.fetchone()[0]>=16: raise error(429,'observation_limit')
    cur.execute('INSERT INTO match_evidence.observations(match_id,player_id,kind,source_event_id,payload_sha256) VALUES(%s,%s,%s,%s,%s) RETURNING observation_id::text',(mid,pid,kind,ev,sha))
    oid=cur.fetchone()[0]
    cur.execute('INSERT INTO match_lifecycle.evidence_payloads(match_id,observation_id,payload) VALUES(%s,%s,%s::jsonb)',(mid,oid,encode(payload)))
    emit(cur,'match.observation_received',mid,{'match_id':mid,'observation_id':oid,'verified':False})
    return 201,{'observation_id':oid,'verified':False}
