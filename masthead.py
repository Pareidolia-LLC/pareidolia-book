# -*- coding: utf-8 -*-
"""The masthead picture, drawn from the record.

The near ridge is the book's own return curve. The far ridge is the S&P 500 over
the same dates, on the same vertical scale. Both stop at the last session, which
is where the figure stands. Nothing in the picture is decoration that pretends to
be data: change the curve and the mountains change with it.

The sun has a face in it, faintly. That is what the word pareidolia means.
"""
W, H = 1600, 420
EDGE = 1392            # x of the last session
TOP, BOTTOM = 258, 374 # y of the best and worst point on either line


def _pts(vals, lo, hi):
    n = len(vals)
    return [(i * EDGE / (n - 1), BOTTOM - (v - lo) / (hi - lo) * (BOTTOM - TOP))
            for i, v in enumerate(vals)]


def _bench(dates, bench):
    """SPY on every curve date, straight lines between its weekly closes."""
    known = [(i, bench[d]) for i, d in enumerate(dates) if bench.get(d) is not None]
    if len(known) < 2:
        return None
    base, out, k = known[0][1], [], 0
    for i in range(len(dates)):
        while k < len(known) - 2 and i > known[k + 1][0]:
            k += 1
        (a, va), (b, vb) = known[k], known[k + 1]
        t = max(0.0, min(1.0, (i - a) / float(b - a)))
        out.append((va + (vb - va) * t) / base - 1)
    return out


def _path(pts, drop=0):
    return "L".join("%.1f %.1f" % (x, y + drop) for x, y in pts)


def draw(curve):
    book = curve["cps"]
    spy = _bench(curve["dates"], curve.get("bench") or {})
    both = book + (spy or [])
    lo, hi = min(both), max(both)
    near = _pts(book, lo, hi)
    x, y = near[-1]
    cliff = "L%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %dL0 %dZ" % (
        x + 34, y + 1, x + 41, y + 30, x + 30, y + 62, x + 58, H, H)
    far = ""
    if spy:
        fp = _pts(spy, lo, hi)
        fx, fy = fp[-1]
        far = ('<path fill="#8E1F12" d="M%sL%.1f %.1fL%.1f %dL0 %dZ"/>'
               '<path fill="#6A160E" d="M%sL%.1f %dL0 %dZ"/>') % (
            _path(fp), fx + 22, fy + 34, fx + 62, H, H, _path(fp, 26), fx + 40, H, H)
    figure = (
        '<g transform="translate(%.1f %.1f) scale(1.3)">' % (x + 6, y + 3) +
        '<path fill="#B3152B" d="M4-80L-16-76L-50-72L-92-62L-76-52L-96-32L-64-32L-46-13L-22-2L-8-24Z"/>'
        '<path fill="#7A0D1D" d="M4-80L-16-76L-34-46L-64-32L-46-13L-22-2L-8-24Z"/>'
        '<path fill="#0C0706" d="M-13 0L-8-26L-9-48L-13-66L-7-78L0-81L0-86L-3-92L0-100L7-101L11-95L9-86L7-82L16-77L20-66L30-58L28-54L15-60L12-48L14-28L21 0L13 0L5-28L2-30L-5 0Z"/>'
        '<path fill="#0C0706" d="M25 2L31-124L28-126L33-146L39-125L35-124L29 2Z"/></g>')
    return (
        '<svg class="art" viewBox="0 0 %d %d" preserveAspectRatio="xMaxYMax slice" aria-hidden="true" focusable="false">' % (W, H) +
        '<circle cx="1210" cy="176" r="620" fill="#1B0B08"/><circle cx="1210" cy="176" r="440" fill="#2C0E09"/>'
        '<circle cx="1210" cy="176" r="300" fill="#471109"/><circle cx="1210" cy="176" r="212" fill="#7A1A0C"/>'
        '<circle cx="1210" cy="176" r="150" fill="#FF6B1A"/>'
        '<g fill="#EC4F12"><path d="M1210 26A150 150 0 0 0 1064 210L1112 172L1126 110L1190 74L1262 84L1312 66A150 150 0 0 0 1210 26Z"/>'
        '<path d="M1136 141L1164 128L1194 136L1166 134Z"/><path d="M1232 135L1260 126L1290 138L1260 132Z"/>'
        '<path d="M1218 150L1228 196L1212 204L1204 200L1216 194Z"/></g>'
        '<g fill="#5A130B"><path d="M1140 160L1162 149L1192 160L1164 167Z"/><path d="M1236 159L1262 148L1290 158L1262 166Z"/></g>'
        '<path fill="#C21E2C" d="M1186 232L1204 224L1212 228L1221 224L1240 231L1212 236Z"/><path fill="#A3162A" d="M1190 235L1212 239L1236 234L1213 249Z"/>' +
        far +
        '<path fill="#FF6B1A" d="M%s%s"/>' % (_path(near), cliff) +
        '<path fill="#0C0706" d="M0 %d L%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (H, _path([(a - 1, b + 5) for a, b in near]), x + 24, y + 7, x + 40, H, H) +
        figure + "</svg>")
