"""Generic overlapping token shingles and Jaccard similarity.

Standalone helpers. No corpus, identity, or site logic.
"""
from __future__ import annotations


def shingles(ws: list[str], n: int=3) -> set[str]:
    return {' '.join(ws[i:i + n]) for i in range(len(ws) - n + 1)}

def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0
