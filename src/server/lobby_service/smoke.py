"""Run on GZH-DEV-01. Creates two disposable dev accounts and one closed room."""
import json
import secrets
import urllib.request
import urllib.error

IDENTITY = 'http://127.0.0.1:18096'
LOBBY = 'http://127.0.0.1:18097'
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def request(base, path, data=None, token=None, expected=200):
    headers = {'Content-Type':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    req = urllib.request.Request(base+path, json.dumps(data).encode() if data is not None else None, headers)
    try:
        with OPENER.open(req, timeout=15) as res:
            assert res.status == expected, (path,res.status,expected)
            return json.load(res)
    except urllib.error.HTTPError as exc:
        if exc.code!=expected: raise RuntimeError(f'{path}: HTTP {exc.code}, expected {expected}') from None
        return json.load(exc)

def main():
    tokens=[]
    try:
        players=[]
        for _ in range(2):
            suffix=secrets.token_hex(5)
            email=f'lobby-{suffix}@example.invalid'
            password=secrets.token_urlsafe(24)
            a=request(IDENTITY,'/v1/accounts',{'email':email,'nickname':'Lobby_'+suffix,'password':password},expected=201)
            s=request(IDENTITY,'/v1/sessions',{'email':email,'password':password})
            tokens.append(s['access_token']); players.append(a['player_id'])
            assert a['player_id']==s['player_id'] and a['native_profile_id']==s['native_profile_id']>0
        a,b=tokens
        p,q=players
        request(LOBBY,'/v1/players',expected=401)
        for token in tokens: request(LOBBY,'/v1/presence',{},token)
        online=request(LOBBY,'/v1/players',token=a)['players']
        assert {p,q}<={row['player_id'] for row in online}
        room=request(LOBBY,'/v1/rooms',{'name':'Development smoke','capacity':2},a,201)['room_id']
        request(LOBBY,'/v1/rooms/join',{'room_id':room},b)
        listing=lambda: request(LOBBY,'/v1/rooms',token=b)['rooms']
        assert any(r['room_id']==room and r['member_count']==2 for r in listing())
        msg=request(LOBBY,'/v1/chat',{'message':'Development smoke message'},a,201)['message_id']
        assert any(m['message_id']==msg and m['sender_id']==p for m in request(LOBBY,'/v1/chat',token=b)['messages'])
        request(LOBBY,'/v1/rooms/leave',{},a)
        assert any(r['room_id']==room and r['host_player_id']==q and r['member_count']==1 for r in listing())
        request(LOBBY,'/v1/rooms/leave',{},b)
        assert all(r['room_id']!=room for r in listing())
        request(IDENTITY,'/v1/logout',{},a)
        request(LOBBY,'/v1/players',token=a,expected=401)
        print('[PASS] Authenticated Lobby: presence, create/join, chat, host transfer, room closure, revoked session rejection.')
        print('[NOTE] Two synthetic dev accounts, a closed room and a smoke chat message remain in PostgreSQL. No native game login tested.')
    finally:
        for token in tokens:
            try: request(LOBBY,'/v1/rooms/leave',{},token)
            except Exception: pass
            try: request(IDENTITY,'/v1/logout',{},token)
            except Exception: pass

if __name__=='__main__': main()
