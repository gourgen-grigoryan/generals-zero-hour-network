"""Development-only functional smoke. Claims must not become official outcomes."""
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
    sql=f"BEGIN; INSERT INTO game.maps(map_key,display_name) VALUES ('dev-life-{suffix}','Development lifecycle map') RETURNING map_id; INSERT INTO game.versions(version_label) VALUES ('dev-life-{suffix}') RETURNING version_id; COMMIT;"
    map_id,version_id=subprocess.check_output(['sudo','-u','postgres','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-d','gzh_network_dev','-c',sql],text=True).splitlines()
    tokens=[]
    try:
        for _ in range(3):
            tag=secrets.token_hex(5); email=f'life-{tag}@example.invalid'; pw=secrets.token_urlsafe(24)
            req(I,'/v1/accounts',{'email':email,'nickname':'Life_'+tag,'password':pw},expected=201)
            tokens.append(req(I,'/v1/sessions',{'email':email,'password':pw})['access_token'])
        a,b,outsider=tokens
        payload={'mode':'normal','team_size':1,'map_id':map_id,'version_id':version_id,'army':'random'}
        for conflict in (True,False):
            assert req(L,'/v1/matchmaking/join',payload,a)['state']=='queued'
            match=req(L,'/v1/matchmaking/join',payload,b); assert match['state']=='assigned'
            m={'match_id':match['match_id']}
            assert req(L,'/v1/matches/status',m,outsider,404)['error']=='match_not_found'
            assert req(L,'/v1/matches/accept',m,outsider,404)['error']=='match_not_found'
            claim={**m,'claimed_winner_team':1,'claimed_replay_sha256':'a'*64}
            assert req(L,'/v1/matches/report',claim,a,409)['error']=='acceptance_incomplete'
            assert req(L,'/v1/matches/accept',m,a)['accepted_players']==1
            assert req(L,'/v1/matches/accept',m,a)['accepted_players']==1
            ready=req(L,'/v1/matches/accept',m,b); assert ready['all_accepted'] and not ready['game_launch_supported']
            assert req(L,'/v1/matches/report',claim,a)['claim_status']=='awaiting_reports'
            assert req(L,'/v1/matches/report',claim,a)['reports_received']==1
            assert req(L,'/v1/matches/report',{**claim,'claimed_winner_team':2},a,409)['error']=='immutable_report_conflict'
            final=req(L,'/v1/matches/report',{**m,'claimed_winner_team':2 if conflict else 1},b)
            assert final['claim_status']==('claims_conflict' if conflict else 'claims_agree_unverified')
            assert final['match_status']=='created' and final['integrity_status']=='pending'
            req(L,'/v1/matchmaking/leave',{},a)
            final=req(L,'/v1/matches/status',m,b)
            assert final['match_status']=='cancelled' and final['integrity_status']=='pending'
            assert req(L,'/v1/matchmaking/state',token=b)['state']=='idle'
            # Database assertion: no official participant results or actual start/end were recorded.
            mid=str(__import__('uuid').UUID(m['match_id']))
            sql=f"SELECT (status='cancelled' AND integrity_status='pending' AND started_at IS NULL AND ended_at IS NULL AND NOT EXISTS (SELECT 1 FROM matches.participants p WHERE p.match_id=m.match_id AND p.result IS NOT NULL))::int FROM matches.matches m WHERE match_id='{mid}';"
            assert subprocess.check_output(['sudo','-u','postgres','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-d','gzh_network_dev','-c',sql],text=True).strip()=='1'
        print('[PASS] Acceptance, participant isolation, immutable claims, conflict and agreement, cancellation, official result unchanged.')
        print('[NOTE] Three synthetic accounts, isolated catalog and two cancelled matches with unverified claims remain. No gameplay, verified results or MMR.')
    finally:
        for token in tokens:
            try: req(L,'/v1/matchmaking/leave',{},token)
            except Exception: pass
            try: req(I,'/v1/logout',{},token)
            except Exception: pass
if __name__=='__main__': main()
