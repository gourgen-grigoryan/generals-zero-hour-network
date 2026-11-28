"""Isolated real PostgreSQL service-dispatch integration; not HTTP/native acceptance."""
import contextlib
import sys
import uuid
import psycopg2
import service

name = sys.argv[1]
if not name.startswith('gzh_009_test_'):
    raise SystemExit('Scratch database required')

@contextlib.contextmanager
def tx():
    conn=psycopg2.connect(dbname=name)
    try:
        with conn, conn.cursor() as cur:
            cur.execute('SET LOCAL ROLE gzh_lobby')
            cur.execute('SET LOCAL search_path=pg_catalog')
            yield cur
    finally:
        conn.close()

service.transaction=tx

def call(pid,path,data,expected):
    try:
        status,result=service.dispatch('POST',path,pid,data)
    except service.ApiError as exc:
        status,result=exc.status,{'error':exc.code}
    assert status==expected, (path,status,result,expected)
    return result

def u(): return str(uuid.uuid4())

with psycopg2.connect(dbname=name) as conn, conn.cursor() as cur:
    cur.execute('SET LOCAL ROLE gzh_dev_owner')
    people=[]
    for _ in range(3):
        key=u()
        cur.execute('INSERT INTO identity.accounts(email) VALUES(%s) RETURNING account_id',(key+'@example.invalid',))
        cur.execute('INSERT INTO identity.players(account_id,nickname) VALUES(%s,%s) RETURNING player_id::text',(cur.fetchone()[0],key))
        people.append(cur.fetchone()[0])
    cur.execute('INSERT INTO game.maps(map_key,display_name) VALUES(%s,%s) RETURNING map_id::text',(u(),'isolated test'))
    map_id=cur.fetchone()[0]
    cur.execute('INSERT INTO game.versions(version_label) VALUES(%s) RETURNING version_id::text',(u(),))
    version_id=cur.fetchone()[0]
    cur.execute("INSERT INTO lobby.rooms(host_player_id,name,capacity) VALUES(%s,'isolated test',2) RETURNING room_id::text",(people[0],))
    room=cur.fetchone()[0]
    for p in people[:2]:
        cur.execute('INSERT INTO lobby.room_members(room_id,player_id) VALUES(%s,%s)',(room,p))
        cur.execute("INSERT INTO lobby.presence(player_id,expires_at) VALUES(%s,now()+interval '10 minutes')",(p,))
a,b,c=people
req={'request_id':u(),'room_id':room,'map_id':map_id,'version_id':version_id}
assert call(b,'/v1/matches/register',req,403)['error']=='room_host_required'
r=call(a,'/v1/matches/register',req,201); mid=r['match_id']; args={'match_id':mid}
assert r['integrity_status']=='pending' and r['game_launch_supported'] is False
assert call(a,'/v1/matches/register',req,200)['match_id']==mid
assert call(a,'/v1/matches/register',dict(req,map_id=u()),409)['error']=='registration_conflict'
assert call(a,'/v1/matches/register',dict(req,request_id=u()),409)['error']=='player_busy'
assert call(c,'/v1/matches/registration',args,404)['error']=='match_not_found'
assert call(a,'/v1/matchmaking/join',{'mode':'normal'},409)['error']=='active_match_registration'
obs=dict(args,source_event_id=u(),kind='start_claim',payload={'claim_sha256':'a'*64})
assert call(a,'/v1/matches/observations',obs,409)['error']=='registration_not_ready'
assert not call(a,'/v1/matches/readiness',args,200)['all_accepted']
assert call(b,'/v1/matches/readiness',args,200)['all_accepted']
assert call(c,'/v1/matches/observations',obs,404)['error']=='match_not_found'
e=call(a,'/v1/matches/observations',obs,201)
assert not e['verified'] and call(a,'/v1/matches/observations',obs,200)==e
assert call(a,'/v1/matches/observations',dict(obs,kind='end_claim'),409)['error']=='observation_conflict'
assert call(b,'/v1/matches/cancel',args,403)['error']=='registration_owner_required'
assert call(a,'/v1/matches/cancel',args,200)['closed']
assert call(a,'/v1/matches/observations',dict(obs,source_event_id=u()),409)['error']=='registration_not_ready'
# Registration expiry reaped on a subsequent successful request.
r2=call(a,'/v1/matches/register',dict(req,request_id=u()),201)
with psycopg2.connect(dbname=name) as conn,conn.cursor() as cur:
    cur.execute("UPDATE match_lifecycle.registrations SET created_at=now()-interval '2 minutes',expires_at=now()-interval '1 minute' WHERE match_id=%s",(r2['match_id'],))
assert call(a,'/v1/matches/registration',{'match_id':r2['match_id']},200)['closed']
assert call(c,'/v1/matchmaking/join',{'mode':'ranked'},403)['error']=='ranked_not_enabled'
with psycopg2.connect(dbname=name) as conn,conn.cursor() as cur:
    cur.execute('SELECT count(*) FROM match_lifecycle.active_players'); assert cur.fetchone()[0]==0
    cur.execute("SELECT count(*) FROM matches.matches WHERE integrity_status<>'pending' OR status<>'cancelled' OR started_at IS NOT NULL OR ended_at IS NOT NULL"); assert cur.fetchone()[0]==0
    cur.execute('SELECT count(*) FROM matches.participants WHERE result IS NOT NULL'); assert cur.fetchone()[0]==0
    cur.execute('SELECT count(*) FROM match_evidence.observations'); assert cur.fetchone()[0]==1
    cur.execute('SELECT count(*) FROM match_lifecycle.evidence_payloads'); assert cur.fetchone()[0]==1
print('[PASS] Isolated real PostgreSQL service-dispatch lifecycle contract; no official results')
