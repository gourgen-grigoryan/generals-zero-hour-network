"""Unapproved offline team Elo preview; no DB, network, or official rating writes."""
import math


def preview_delta(team_a, team_b, score_a, k=32.0):
    """Two equally sized teams (1..4); same provisional delta for each teammate."""
    a, b = tuple(team_a), tuple(team_b)
    if not 1 <= len(a) == len(b) <= 4:
        raise ValueError('equal teams of 1..4 required')
    if score_a not in (0, 0.5, 1) or not math.isfinite(k) or not 0 < k <= 1000:
        raise ValueError('invalid score or K')
    if any(not math.isfinite(x) or not 0 <= x <= 100000 for x in a+b):
        raise ValueError('invalid rating')
    difference = (sum(b)-sum(a))/len(a)
    expected = 1/(1+10**(max(-100, min(100, difference/400))))
    delta = round(k*(score_a-expected), 4)
    return delta, -delta
