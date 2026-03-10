from __future__ import annotations

from typing import Dict
from .wealth_signals import detect_signals


def investor_score(rec: Dict) -> int:
    s = detect_signals(rec)
    score = 0
    # New scoring model per spec
    if s.get('raised_funding'):
        score += 4
    if s.get('exit_event'):
        score += 4
    if s.get('international'):
        score += 2
    if s.get('founder_role'):
        score += 1
    return int(min(10, max(0, score)))


def investor_bucket(score: int) -> str:
    if score >= 7:
        return 'high'
    if score >= 4:
        return 'moderate'
    return 'low'
