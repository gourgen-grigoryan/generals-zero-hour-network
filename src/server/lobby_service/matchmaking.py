"""First-party development queue. No verified gameplay, ranking or native protocol."""
import json
import uuid


def emit(cur, kind, match_id, payload):
    cur.execute('INSERT INTO integration.outbox_events(event_type,aggregate_type,aggregate_id,payload) VALUES (%s,%s,%s,%s::jsonb)',(kind,'match',match_id,json.dumps(payload)))


def cancel(cur, mid, reason):
    cur.execute("UPDATE matches.matches SET status='cancelled' WHERE match_id=%s AND status='created'",(mid,))
    if cur.rowcount != 1:
        return False
    cur.execute('UPDATE matchmaking.assignments SET cancelled_at=now() WHERE match_id=%s',(mid,))
    cur.execute('DELETE FROM matchmaking.reservations WHERE match_id=%s',(mid,))
    emit(cur,'match.assignment_cancelled',mid,{'match_id':mid,'reason':reason})
    return True


def maintain(cur):
    # Caller already holds the shared lobby transaction lock (20261128,4).
    cur.execute('DELETE FROM matchmaking.queue WHERE expires_at<=now()')
    cur.execute('SELECT match_id::text FROM matchmaking.assignments WHERE cancelled_at IS NULL AND expires_at<=now()')
    for (mid,) in cur.fetchall():
        cancel(cur,mid,'assignment_expired')


def busy(cur,pid):
    cur.execute('SELECT EXISTS(SELECT 1 FROM matchmaking.queue WHERE player_id=%s) OR EXISTS(SELECT 1 FROM matchmaking.reservations WHERE player_id=%s)',(pid,pid))
    return cur.fetchone()[0]


def state(cur,pid):
    cur.execute('SELECT a.match_id::text,a.team_size,a.expires_at,m.mode,m.map_id::text,m.version_id::text FROM matchmaking.reservations r JOIN matchmaking.assignments a USING(match_id) JOIN matches.matches m USING(match_id) WHERE r.player_id=%s',(pid,))
    row=cur.fetchone()
    if row:
        mid,size,expiry,mode,map_id,version_id=row
        cur.execute('SELECT slot,player_id::text,team_number,selected_army_code,random_selected FROM matches.participants WHERE match_id=%s ORDER BY slot',(mid,))
        return {'state':'assigned','match_id':mid,'team_size':size,'expires_at':expiry.isoformat(),'mode':mode,'map_id':map_id,'version_id':version_id,'participants':[dict(zip(('slot','player_id','team_number','selected_army_code','random_selected'),r)) for r in cur.fetchall()]}
    cur.execute('SELECT mode,team_size,map_id::text,version_id::text,selected_army_code,random_selected,expires_at FROM matchmaking.queue WHERE player_id=%s',(pid,))
    row=cur.fetchone()
    if row:
        return {'state':'queued','mode':row[0],'team_size':row[1],'map_id':row[2],'version_id':row[3],'selected_army_code':row[4],'random_selected':row[5],'expires_at':row[6].isoformat()}
    return {'state':'idle'}


def dispatch(cur, method,path,pid,data,ApiError):
    if (method,path)==('GET','/v1/matchmaking/state'):
        return 200,state(cur,pid)
    if (method,path)==('POST','/v1/matchmaking/leave'):
        cur.execute('SELECT match_id::text FROM matchmaking.reservations WHERE player_id=%s',(pid,))
        row=cur.fetchone()
        if row: cancel(cur,row[0],'participant_cancelled')
        cur.execute('DELETE FROM matchmaking.queue WHERE player_id=%s',(pid,))
        return 200,{'state':'idle'}
    if (method,path)!=('POST','/v1/matchmaking/join'):
        raise ApiError(404,'not_found')
    mode=data.get('mode')
    if mode=='ranked': raise ApiError(403,'ranked_not_enabled')
    size=data.get('team_size')
    if mode!='normal' or type(size) is not int or not 1<=size<=4:
        raise ApiError(400,'invalid_pool')
    try:
        map_id=str(uuid.UUID(data['map_id']))
        version_id=str(uuid.UUID(data['version_id']))
    except (KeyError,ValueError,TypeError,AttributeError):
        raise ApiError(400,'invalid_catalog_ids') from None
    army=data.get('army')
    if not isinstance(army,str) or len(army)>64: raise ApiError(400,'invalid_army')
    random_selected=army=='random'
    selected=None if random_selected else army
    cur.execute('SELECT EXISTS(SELECT 1 FROM game.maps WHERE map_id=%s), EXISTS(SELECT 1 FROM game.versions WHERE version_id=%s), EXISTS(SELECT 1 FROM game.armies WHERE army_code=%s)',(map_id,version_id,selected))
    has_map,has_version,has_army=cur.fetchone()
    if not has_map or not has_version or (not random_selected and not has_army): raise ApiError(400,'unknown_catalog_entry')
    cur.execute('SELECT 1 FROM lobby.room_members WHERE player_id=%s',(pid,))
    if cur.fetchone(): raise ApiError(409,'already_in_room')
    current=state(cur,pid)
    if current['state']=='assigned': return 200,current
    if current['state']=='queued':
        if (current['mode'],current['team_size'],current['map_id'],current['version_id'],current['selected_army_code'])!=(mode,size,map_id,version_id,selected):
            raise ApiError(409,'leave_existing_queue_first')
        cur.execute("UPDATE matchmaking.queue SET expires_at=now()+interval '120 seconds' WHERE player_id=%s",(pid,))
    else:
        cur.execute("INSERT INTO matchmaking.queue(player_id,mode,team_size,map_id,version_id,selected_army_code,random_selected,expires_at) VALUES (%s,%s,%s,%s,%s,%s,%s,now()+interval '120 seconds')",(pid,mode,size,map_id,version_id,selected,random_selected))
    cur.execute('SELECT q.player_id::text,q.selected_army_code,q.random_selected FROM matchmaking.queue q JOIN lobby.presence p USING(player_id) WHERE q.mode=%s AND q.team_size=%s AND q.map_id=%s AND q.version_id=%s AND p.expires_at>now() AND q.expires_at>now() ORDER BY q.queued_at,q.player_id LIMIT %s',(mode,size,map_id,version_id,2*size))
    candidates=cur.fetchall()
    if len(candidates)==2*size:
        cur.execute("INSERT INTO matches.matches(mode,map_id,version_id) VALUES (%s,%s,%s) RETURNING match_id::text",(mode,map_id,version_id))
        mid=cur.fetchone()[0]
        cur.execute("INSERT INTO matchmaking.assignments(match_id,team_size,expires_at,policy_version) VALUES (%s,%s,now()+interval '120 seconds','dev-fifo-v1')",(mid,size))
        for i,(player,chosen,random_flag) in enumerate(candidates):
            cur.execute('INSERT INTO matches.participants(match_id,slot,player_id,team_number,selected_army_code,random_selected) VALUES (%s,%s,%s,%s,%s,%s)',(mid,i+1,player,1+i%2,chosen,random_flag))
            cur.execute('INSERT INTO matchmaking.reservations(player_id,match_id) VALUES (%s,%s)',(player,mid))
            cur.execute('DELETE FROM matchmaking.queue WHERE player_id=%s',(player,))
        emit(cur,'match.assigned',mid,{'match_id':mid,'mode':mode,'team_size':size,'map_id':map_id,'version_id':version_id,'policy_version':'dev-fifo-v1'})
    return 200,state(cur,pid)
