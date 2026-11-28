"""First-party readiness and unverified result claims. Never finalizes a match."""
import re
import uuid
from matchmaking import emit


def classify(expected, accepted, claims):
    if expected < 2 or accepted != expected:
        return 'awaiting_acceptance'
    if len(set(claims)) > 1:
        return 'claims_conflict'
    if len(claims) != expected:
        return 'awaiting_reports'
    return 'claims_agree_unverified'


def snapshot(cur, mid, pid, error):
    cur.execute('''SELECT m.status,m.integrity_status,a.expires_at,a.team_size
        FROM matches.matches m JOIN matchmaking.assignments a USING(match_id)
        JOIN matches.participants p USING(match_id)
        WHERE m.match_id=%s AND p.player_id=%s''', (mid,pid))
    row=cur.fetchone()
    if not row:
        raise error(404,'match_not_found')
    status,integrity,expires,size=row
    cur.execute('SELECT count(*) FROM matches.participants WHERE match_id=%s',(mid,))
    expected=cur.fetchone()[0]
    cur.execute('SELECT count(*) FROM matches.match_acceptances WHERE match_id=%s',(mid,))
    accepted=cur.fetchone()[0]
    cur.execute('SELECT claimed_winner_team FROM matches.result_reports WHERE match_id=%s',(mid,))
    claims=[r[0] for r in cur.fetchall()]
    return {'match_id':mid,'match_status':status,'integrity_status':integrity,
            'expected_players':expected,'accepted_players':accepted,'reports_received':len(claims),
            'all_accepted':expected==2*size and accepted==expected,
            'claim_status':classify(expected,accepted,claims),
            'expires_at':expires.isoformat(),'game_launch_supported':False}


def dispatch(cur,method,path,pid,data,error):
    if method!='POST' or path not in ('/v1/matches/status','/v1/matches/accept','/v1/matches/report'):
        raise error(404,'not_found')
    try:
        mid=str(uuid.UUID(data['match_id']))
    except (KeyError,ValueError,TypeError,AttributeError):
        raise error(400,'invalid_match_id') from None
    before=snapshot(cur,mid,pid,error)
    if path.endswith('/status'):
        return 200,before
    cur.execute('''SELECT 1 FROM matchmaking.reservations r JOIN matchmaking.assignments a USING(match_id)
        WHERE r.match_id=%s AND r.player_id=%s AND a.expires_at>now() AND a.cancelled_at IS NULL''',(mid,pid))
    if not cur.fetchone() or before['match_status']!='created':
        raise error(409,'assignment_not_active')
    if path.endswith('/accept'):
        cur.execute('''INSERT INTO matches.match_acceptances(match_id,player_id) VALUES (%s,%s)
            ON CONFLICT DO NOTHING''',(mid,pid))
        if cur.rowcount:
            emit(cur,'match.participant_accepted',mid,{'match_id':mid,'player_id':pid})
            after=snapshot(cur,mid,pid,error)
            if after['all_accepted'] and not before['all_accepted']:
                emit(cur,'match.all_participants_accepted',mid,{'match_id':mid,'game_launch_supported':False})
            return 200,after
        return 200,before
    if not before['all_accepted']:
        raise error(409,'acceptance_incomplete')
    winner=data.get('claimed_winner_team')
    digest=data.get('claimed_replay_sha256')
    if type(winner) is not int or winner not in (0,1,2):
        raise error(400,'invalid_claimed_winner_team')
    if digest is not None and (not isinstance(digest,str) or not re.fullmatch('[a-f0-9]{64}',digest)):
        raise error(400,'invalid_claimed_replay_sha256')
    cur.execute('''SELECT r.claimed_winner_team,e.claimed_replay_sha256
        FROM matches.result_reports r LEFT JOIN matches.result_evidence e USING(match_id,player_id)
        WHERE r.match_id=%s AND r.player_id=%s''',(mid,pid))
    existing=cur.fetchone()
    if existing:
        if existing!=(winner,digest):
            raise error(409,'immutable_report_conflict')
        return 200,before
    cur.execute('INSERT INTO matches.result_reports(match_id,player_id,claimed_winner_team) VALUES (%s,%s,%s)',(mid,pid,winner))
    if digest is not None:
        cur.execute('INSERT INTO matches.result_evidence(match_id,player_id,claimed_replay_sha256) VALUES (%s,%s,%s)',(mid,pid,digest))
    emit(cur,'match.unverified_report_received',mid,{'match_id':mid,'player_id':pid})
    after=snapshot(cur,mid,pid,error)
    if after['claim_status']!=before['claim_status'] and after['claim_status'] in ('claims_conflict','claims_agree_unverified'):
        emit(cur,'match.claim_review_required',mid,{'match_id':mid,'claim_status':after['claim_status']})
    return 200,after
