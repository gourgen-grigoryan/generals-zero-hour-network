"""One isolated development fixture; never submits results or MMR."""
import json
import secrets
import subprocess
import urllib.request
import urllib.error

I='http://127.0.0.1:18096'; L='http://127.0.0.1:18097'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def req(base,path,data=None,token=None,expected=200):
    headers={'Content-Type':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    r=urllib.request.Request(base+path,json.dumps(data).encode() if data is not None else None,headers)
    try:
        with opener.open(r,timeout=15) as res:
            assert res.status==expected,(path,res.status,expected)
            return json.load(res)
    except urllib.error.HTTPError as exc:
        if exc.code!=expected: raise RuntimeError(f'{path}: HTTP {exc.code}; expected {expected}') from None
        return json.load(exc)

def main():
    suffix=secrets.token_hex(6)
    # The fixture catalog rows are explicitly non-retail and isolated per run.
    sql=f"BEGIN; INSERT INTO game.maps(map_key,display_name) VALUES ('dev-smoke-{suffix}','Development smoke map') RETURNING map_id; INSERT INTO game.versions(version_label) VALUES ('dev-smoke-{suffix}') RETURNING version_id; COMMIT;"
    rows=subprocess.check_output(['sudo','-u','postgres','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-d','gzh_network_dev','-c',sql],text=True).splitlines()
    map_id,version_id=rows
    tokens=[]; players=[]
    try:
        for _ in range(2):
            tag=secrets.token_hex(5); email=f'mm-{tag}@example.invalid'; pw=secrets.token_urlsafe(24)
            a=req(I,'/v1/accounts',{'email':email,'nickname':'MM_'+tag,'password':pw},expected=201)
            s=req(I,'/v1/sessions',{'email':email,'password':pw}); tokens.append(s['access_token']); players.append(a['player_id'])
        a,b=tokens
        payload={'mode':'normal','team_size':1,'map_id':map_id,'version_id':version_id,'army':'random'}
        assert req(L,'/v1/matchmaking/join',{**payload,'mode':'ranked'},a,403)['error']=='ranked_not_enabled'
        assert req(L,'/v1/matchmaking/join',payload,a)['state']=='queued'
        assert req(L,'/v1/rooms',{'name':'blocked fixture','capacity':2},a,409)['error']=='matchmaking_busy'
        result=req(L,'/v1/matchmaking/join',{**payload,'army':'gla_stealth'},b)
        assert result['state']=='assigned' and len(result['participants'])==2
        assert {p['player_id'] for p in result['participants']}==set(players)
        assert {p['team_number'] for p in result['participants']}=={1,2}
        assert any(p['random_selected'] and p['selected_army_code'] is None for p in result['participants'])
        assert req(L,'/v1/matchmaking/state',token=a)['match_id']==result['match_id']
        req(L,'/v1/matchmaking/leave',{},a)
        assert req(L,'/v1/matchmaking/state',token=b)['state']=='idle'
        print('[PASS] Normal 1v1 assignment, shared match UUID, army metadata, room exclusion, cancellation and Ranked gate.')
        print('[NOTE] Two synthetic accounts, isolated catalog rows and a cancelled match remain. No gameplay or rating changes.')
    finally:
        for token in tokens:
            try: req(L,'/v1/matchmaking/leave',{},token)
            except Exception: pass
            try: req(I,'/v1/logout',{},token)
            except Exception: pass
if __name__=='__main__': main()
