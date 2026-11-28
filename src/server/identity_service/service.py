"""GZH-owned identity API. Local development only; no legacy protocol endpoints."""
import hashlib
import json
import re
import secrets
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from contextlib import contextmanager

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError
import psycopg2
from psycopg2.errors import UniqueViolation

HASHER = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2, type=Type.ID)
DUMMY_HASH = HASHER.hash(secrets.token_urlsafe(32))
EMAIL = re.compile(r'[^\s@]+@[^\s@]+\.[^\s@]+')
NICK = re.compile(r'[A-Za-z0-9_.-]{3,32}')
TOKEN = re.compile(r'[A-Za-z0-9_-]{43}')

class ApiError(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code

@contextmanager
def transaction():
    conn = psycopg2.connect(dbname='gzh_network_dev', user='gzh_identity', host='/var/run/postgresql', connect_timeout=3, options='-c statement_timeout=5000 -c search_path=pg_catalog')
    try:
        with conn:
            with conn.cursor() as cur:
                yield cur
    finally:
        conn.close()

def credentials(data, registration=False):
    expected = {'email','password','nickname'} if registration else {'email','password'}
    if set(data) != expected or not all(isinstance(v,str) for v in data.values()):
        raise ApiError(400,'invalid_request')
    email, password = data['email'].strip().lower(), data['password']
    if not 3 <= len(email) <= 254 or not EMAIL.fullmatch(email) or '\x00' in email:
        raise ApiError(400,'invalid_request')
    if not (12 if registration else 1) <= len(password) <= 128 or '\x00' in password:
        raise ApiError(400,'invalid_request')
    if registration and not NICK.fullmatch(data['nickname']):
        raise ApiError(400,'invalid_request')
    return email, password

def digest(token):
    return hashlib.sha256(token.encode('ascii')).digest()

def event(cur, kind, player_id):
    cur.execute('INSERT INTO integration.outbox_events(event_type,aggregate_type,aggregate_id,payload) VALUES (%s,%s,%s,%s::jsonb)',
                (kind,'player',player_id,json.dumps({'player_id':player_id})))

def register(data):
    email,password = credentials(data,True)
    encoded = HASHER.hash(password)
    try:
        with transaction() as cur:
            cur.execute('INSERT INTO identity.accounts(email) VALUES (%s) RETURNING account_id::text',(email,))
            account = cur.fetchone()[0]
            cur.execute('INSERT INTO identity.players(account_id,nickname) VALUES (%s,%s) RETURNING player_id::text',(account,data['nickname']))
            player = cur.fetchone()[0]
            cur.execute('INSERT INTO identity.nickname_history(player_id,nickname) VALUES (%s,%s)',(player,data['nickname']))
            cur.execute('INSERT INTO identity.password_credentials(account_id,password_hash) VALUES (%s,%s)',(account,encoded))
            cur.execute('SELECT native_profile_id FROM identity.native_profiles WHERE player_id=%s',(player,))
            native_profile_id = cur.fetchone()[0]
            event(cur,'identity.player_registered',player)
    except UniqueViolation:
        raise ApiError(409,'account_or_nickname_unavailable') from None
    return {'player_id':player,'nickname':data['nickname'],'email_verified':False,'native_profile_id':native_profile_id}

def login(data):
    email,password = credentials(data)
    with transaction() as cur:
        cur.execute('SELECT a.account_id::text,p.player_id::text,p.nickname,a.status,c.password_hash,n.native_profile_id FROM identity.accounts a JOIN identity.players p USING(account_id) JOIN identity.password_credentials c USING(account_id) JOIN identity.native_profiles n USING(player_id) WHERE lower(a.email)=%s',(email,))
        row=cur.fetchone()
        try:
            valid=HASHER.verify(row[4] if row else DUMMY_HASH,password)
        except VerificationError:
            valid=False
        if not row or not valid or row[3]!='active':
            raise ApiError(401,'invalid_credentials')
        if HASHER.check_needs_rehash(row[4]):
            cur.execute('UPDATE identity.password_credentials SET password_hash=%s,updated_at=now() WHERE account_id=%s AND password_hash=%s',(HASHER.hash(password),row[0],row[4]))
        token=secrets.token_urlsafe(32)
        cur.execute("INSERT INTO identity.sessions(account_id,token_digest,expires_at) VALUES (%s,%s,now()+interval '8 hours') RETURNING expires_at",(row[0],digest(token)))
        expiry=cur.fetchone()[0]
    return {'access_token':token,'token_type':'Bearer','expires_at':expiry.isoformat(),'player_id':row[1],'nickname':row[2],'native_profile_id':row[5]}

def session(cur,token):
    cur.execute('SELECT s.session_id::text,p.player_id::text,p.nickname,a.email_verified_at IS NOT NULL,n.native_profile_id FROM identity.sessions s JOIN identity.accounts a USING(account_id) JOIN identity.players p USING(account_id) JOIN identity.native_profiles n USING(player_id) WHERE s.token_digest=%s AND s.revoked_at IS NULL AND s.expires_at>now() AND a.status=%s',(digest(token),'active'))
    row=cur.fetchone()
    if not row: raise ApiError(401,'invalid_session')
    return row

def me(token):
    with transaction() as cur:
        row=session(cur,token)
        return {'player_id':row[1],'nickname':row[2],'email_verified':row[3],'native_profile_id':row[4]}

def logout(token):
    with transaction() as cur:
        row=session(cur,token)
        cur.execute('UPDATE identity.sessions SET revoked_at=now() WHERE session_id=%s',(row[0],))
    return {'revoked':True}

# Single-process local development throttling, not a distributed abuse control.
ATTEMPTS=[]
def throttle():
    now=time.monotonic()
    ATTEMPTS[:]=[t for t in ATTEMPTS if now-t<60]
    if len(ATTEMPTS)>=20: raise ApiError(429,'rate_limited')
    ATTEMPTS.append(now)

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)
    def log_message(self,*args):
        pass  # Never log request targets, credentials, or tokens.
    def send_json(self,status,data):
        body=json.dumps(data,separators=(',',':')).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def body(self):
        if self.headers.get('Transfer-Encoding') or self.headers.get_content_type()!='application/json':
            raise ApiError(415,'json_required')
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096: raise ValueError()
            value=json.loads(self.rfile.read(size))
            if not isinstance(value,dict): raise ValueError()
            return value
        except (ValueError,UnicodeError): raise ApiError(400,'invalid_request') from None
    def token(self):
        value=self.headers.get('Authorization','')
        if not value.startswith('Bearer ') or not TOKEN.fullmatch(value[7:]):
            raise ApiError(401,'invalid_session')
        return value[7:]
    def dispatch(self):
        if self.command=='GET' and self.path=='/health':
            with transaction() as cur:
                cur.execute('SELECT 1 FROM identity.native_profiles LIMIT 0')
            return 200,{'service':'gzh-identity','status':'ok','environment':'development'}
        if self.command=='POST' and self.path=='/v1/accounts':
            throttle(); return 201,register(self.body())
        if self.command=='POST' and self.path=='/v1/sessions':
            throttle(); return 200,login(self.body())
        if self.command=='GET' and self.path=='/v1/me': return 200,me(self.token())
        if self.command=='POST' and self.path=='/v1/logout': return 200,logout(self.token())
        raise ApiError(404,'not_found')
    def handle_api(self):
        try:
            status,data=self.dispatch()
        except ApiError as exc:
            status,data=exc.status,{'error':exc.code}
        except psycopg2.Error:
            status,data=503,{'error':'database_unavailable'}
        except Exception:
            status,data=500,{'error':'internal_error'}
        self.send_json(status,data)
    do_GET=do_POST=handle_api

if __name__=='__main__':
    print('GZH Identity API: 127.0.0.1:18096 (development only)',flush=True)
    HTTPServer(('127.0.0.1',18096),Handler).serve_forever()
