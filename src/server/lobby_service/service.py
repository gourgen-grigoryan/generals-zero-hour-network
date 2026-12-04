"""First-party GZH development lobby. Not an EA/GameSpy wire endpoint."""
import json
import re
import uuid
import urllib.request
import urllib.error
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg2
import matchmaking
import lifecycle
import unified_lifecycle

TOKEN = re.compile(r'[A-Za-z0-9_-]{43}')
IDENTITY_URL = 'http://127.0.0.1:18096/v1/me'
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

class ApiError(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code

def actor(header):
    if not header.startswith('Bearer ') or not TOKEN.fullmatch(header[7:]):
        raise ApiError(401, 'invalid_session')
    req = urllib.request.Request(IDENTITY_URL, headers={'Authorization':header})
    try:
        with OPENER.open(req, timeout=4) as response:
            return str(uuid.UUID(json.load(response)['player_id']))
    except urllib.error.HTTPError as exc:
        raise ApiError(401 if exc.code == 401 else 503, 'invalid_session' if exc.code == 401 else 'identity_unavailable') from None
    except (OSError, ValueError, KeyError, TypeError):
        raise ApiError(503, 'identity_unavailable') from None

@contextmanager
def transaction():
    conn = psycopg2.connect(dbname='gzh_network_dev', user='gzh_lobby', host='/var/run/postgresql', connect_timeout=3, options='-c statement_timeout=5000 -c search_path=pg_catalog')
    try:
        with conn:
            with conn.cursor() as cur:
                yield cur
    finally:
        conn.close()

def text_field(data, key, limit):
    value = data.get(key)
    if not isinstance(value, str):
        raise ApiError(400, 'invalid_request')
    value = value.strip()
    if not 1 <= len(value) <= limit or any(ord(c)<32 or 127<=ord(c)<=159 for c in value):
        raise ApiError(400, 'invalid_request')
    return value

def room_id(data):
    try:
        return str(uuid.UUID(data['room_id']))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ApiError(400,'invalid_room_id') from None

def event(cur, kind, aggregate, identifier, payload):
    cur.execute('INSERT INTO integration.outbox_events(event_type,aggregate_type,aggregate_id,payload) VALUES (%s,%s,%s,%s::jsonb)', (kind,aggregate,identifier,json.dumps(payload)))

def reconcile_room(cur, rid):
    cur.execute('SELECT player_id::text FROM lobby.room_members WHERE room_id=%s ORDER BY joined_at,player_id', (rid,))
    members = [row[0] for row in cur.fetchall()]
    cur.execute('SELECT host_player_id::text FROM lobby.rooms WHERE room_id=%s AND closed_at IS NULL', (rid,))
    row = cur.fetchone()
    if not row:
        return
    if not members:
        cur.execute('UPDATE lobby.rooms SET closed_at=now() WHERE room_id=%s', (rid,))
        event(cur,'lobby.room_closed','room',rid,{'room_id':rid})
    elif row[0] not in members:
        cur.execute('UPDATE lobby.rooms SET host_player_id=%s WHERE room_id=%s',(members[0],rid))
        event(cur,'lobby.host_changed','room',rid,{'room_id':rid,'host_player_id':members[0]})

def maintain(cur, pid):
    # Serialize development lobby changes across processes; no lock on identity API.
    cur.execute('SELECT pg_advisory_xact_lock(20261128, 4)')
    cur.execute('DELETE FROM lobby.room_members m USING lobby.presence p WHERE m.player_id=p.player_id AND p.expires_at<=now() RETURNING m.room_id::text,m.player_id::text')
    expired = cur.fetchall()
    for rid, player in expired:
        event(cur,'lobby.member_left','room',rid,{'room_id':rid,'player_id':player,'reason':'presence_expired'})
    for rid in sorted({row[0] for row in expired}):
        reconcile_room(cur,rid)
    cur.execute('DELETE FROM lobby.presence WHERE expires_at<=now()')
    cur.execute("INSERT INTO lobby.presence(player_id,expires_at) VALUES (%s,now()+interval '120 seconds') ON CONFLICT (player_id) DO UPDATE SET expires_at=excluded.expires_at",(pid,))

def membership(cur,pid):
    cur.execute('SELECT room_id::text FROM lobby.room_members WHERE player_id=%s',(pid,))
    row=cur.fetchone()
    return row[0] if row else None

def dispatch(method,path,pid,data):
    with transaction() as cur:
        maintain(cur,pid)
        matchmaking.maintain(cur)
        unified_lifecycle.maintain(cur)
        if path in unified_lifecycle.PATHS:
            return unified_lifecycle.dispatch(cur,method,path,pid,data,ApiError)
        if method=='POST' and path in ('/v1/rooms','/v1/rooms/join','/v1/matchmaking/join'):
            if unified_lifecycle.busy(cur,pid):
                raise ApiError(409,'active_match_registration')
        if path.startswith('/v1/matches/'):
            return lifecycle.dispatch(cur,method,path,pid,data,ApiError)
        if path.startswith('/v1/matchmaking/'):
            return matchmaking.dispatch(cur,method,path,pid,data,ApiError)
        if (method,path)==('POST','/v1/presence'):
            return 200,{'player_id':pid,'lease_seconds':120}
        if (method,path)==('GET','/v1/players'):
            cur.execute('SELECT p.player_id::text,p.nickname FROM lobby.presence l JOIN identity.players p USING(player_id) WHERE l.expires_at>now() ORDER BY p.nickname,p.player_id LIMIT 1000')
            return 200,{'players':[{'player_id':r[0],'nickname':r[1]} for r in cur.fetchall()]}
        if (method,path)==('GET','/v1/rooms/membership'):
            return 200,{'room_id':membership(cur,pid)}
        if (method,path)==('GET','/v1/rooms'):
            cur.execute('SELECT r.room_id::text,r.name,r.capacity,r.host_player_id::text,count(m.player_id) FROM lobby.rooms r LEFT JOIN lobby.room_members m USING(room_id) WHERE r.closed_at IS NULL GROUP BY r.room_id ORDER BY r.created_at,r.room_id LIMIT 1000')
            return 200,{'rooms':[dict(zip(('room_id','name','capacity','host_player_id','member_count'),r)) for r in cur.fetchall()]}
        if (method,path)==('POST','/v1/rooms'):
            if matchmaking.busy(cur,pid): raise ApiError(409,'matchmaking_busy')
            name=text_field(data,'name',64)
            cap=data.get('capacity')
            if type(cap) is not int or not 2<=cap<=8: raise ApiError(400,'invalid_capacity')
            if membership(cur,pid): raise ApiError(409,'already_in_room')
            cur.execute('INSERT INTO lobby.rooms(host_player_id,name,capacity) VALUES (%s,%s,%s) RETURNING room_id::text',(pid,name,cap))
            rid=cur.fetchone()[0]
            cur.execute('INSERT INTO lobby.room_members(room_id,player_id) VALUES (%s,%s)',(rid,pid))
            event(cur,'lobby.room_created','room',rid,{'room_id':rid,'host_player_id':pid})
            return 201,{'room_id':rid,'host_player_id':pid,'capacity':cap}
        if (method,path)==('POST','/v1/rooms/join'):
            if matchmaking.busy(cur,pid): raise ApiError(409,'matchmaking_busy')
            rid=room_id(data)
            old=membership(cur,pid)
            if old==rid: return 200,{'room_id':rid,'joined':True}
            if old: raise ApiError(409,'already_in_room')
            cur.execute('SELECT capacity FROM lobby.rooms WHERE room_id=%s AND closed_at IS NULL',(rid,))
            row=cur.fetchone()
            if not row: raise ApiError(404,'room_not_found')
            cur.execute('SELECT count(*) FROM lobby.room_members WHERE room_id=%s',(rid,))
            if cur.fetchone()[0]>=row[0]: raise ApiError(409,'room_full')
            cur.execute('INSERT INTO lobby.room_members(room_id,player_id) VALUES (%s,%s)',(rid,pid))
            event(cur,'lobby.member_joined','room',rid,{'room_id':rid,'player_id':pid})
            return 200,{'room_id':rid,'joined':True}
        if (method,path)==('POST','/v1/rooms/leave'):
            rid=membership(cur,pid)
            if not rid: return 200,{'left':False}
            cur.execute('DELETE FROM lobby.room_members WHERE player_id=%s',(pid,))
            event(cur,'lobby.member_left','room',rid,{'room_id':rid,'player_id':pid,'reason':'explicit'})
            reconcile_room(cur,rid)
            return 200,{'left':True,'room_id':rid}
        if (method,path)==('POST','/v1/chat'):
            message=text_field(data,'message',512)
            cur.execute("SELECT 1 FROM lobby.chat_messages WHERE sender_id=%s AND created_at>now()-interval '1 second' LIMIT 1",(pid,))
            if cur.fetchone(): raise ApiError(429,'chat_rate_limited')
            cur.execute('INSERT INTO lobby.chat_messages(sender_id,message) VALUES (%s,%s) RETURNING message_id::text',(pid,message))
            mid=cur.fetchone()[0]
            event(cur,'lobby.chat_created','chat_message',mid,{'message_id':mid,'sender_id':pid})
            return 201,{'message_id':mid}
        if (method,path)==('GET','/v1/chat'):
            cur.execute('SELECT c.message_id::text,c.sender_id::text,p.nickname,c.message,c.created_at FROM lobby.chat_messages c JOIN identity.players p ON p.player_id=c.sender_id ORDER BY c.created_at DESC,c.message_id DESC LIMIT 50')
            return 200,{'messages':[{'message_id':r[0],'sender_id':r[1],'nickname':r[2],'message':r[3],'created_at':r[4].isoformat()} for r in reversed(cur.fetchall())]}
        raise ApiError(404,'not_found')

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup(); self.connection.settimeout(5)
    def log_message(self,*args):
        pass
    def body(self):
        if self.headers.get('Transfer-Encoding') or self.headers.get_content_type()!='application/json':
            raise ApiError(415,'json_required')
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096: raise ValueError()
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict): raise ValueError()
            return data
        except (ValueError,UnicodeError): raise ApiError(400,'invalid_request') from None
    def handle_api(self):
        try:
            if self.command=='GET' and self.path=='/health':
                with transaction() as cur:
                    cur.execute('SELECT 1 FROM matchmaking.queue LIMIT 0')
                    cur.execute('SELECT 1 FROM matches.result_reports LIMIT 0')
                    cur.execute('SELECT 1 FROM matches.match_acceptances LIMIT 0')
                    cur.execute('SELECT 1 FROM matches.result_evidence LIMIT 0')
                    cur.execute('SELECT 1 FROM match_lifecycle.registrations LIMIT 0')
                    cur.execute('SELECT 1 FROM match_evidence.observations LIMIT 0')
                status,data=200,{'service':'gzh-lobby','status':'ok','environment':'development'}
            else:
                pid=actor(self.headers.get('Authorization',''))
                status,data=dispatch(self.command,self.path,pid,self.body() if self.command=='POST' else {})
        except ApiError as exc: status,data=exc.status,{'error':exc.code}
        except psycopg2.Error: status,data=503,{'error':'database_unavailable'}
        except Exception: status,data=500,{'error':'internal_error'}
        payload=json.dumps(data,separators=(',',':')).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers(); self.wfile.write(payload)
    do_GET=do_POST=handle_api

if __name__=='__main__':
    print('GZH Lobby API: 127.0.0.1:18097 (development only)',flush=True)
    HTTPServer(('127.0.0.1',18097),Handler).serve_forever()
