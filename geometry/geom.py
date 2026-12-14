"""Generic box overlap and conservative text-width helpers.
Standalone; no project imports.
"""

def _text_px_width(text, font_px):
    """Conservative pixel width estimate (CJK ~1.04em, ASCII ~0.62em)."""
    w = 0.0
    for ch in str(text or ''):
        w += (0.62 if ord(ch) < 128 else 1.04) * font_px
    return w


def overlaps(boxes):
    """Pairs of boxes that intersect. A box is [y0, y1] (full-width bands) or [x0, y0, x1, y1]."""
    def iv(v):
        return (v[0], v[1], None, None) if len(v) == 2 else (v[1], v[3], v[0], v[2])
    names = [k for k, v in boxes.items() if iv(v)[1] > iv(v)[0]]
    bad = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ay0, ay1, ax0, ax1 = iv(boxes[a])
            by0, by1, bx0, bx1 = iv(boxes[b])
            x_hit = ax0 is None or bx0 is None or (ax0 < bx1 and bx0 < ax1)
            if ay0 < by1 and by0 < ay1 and x_hit:
                bad.append((a, b))
    return bad
