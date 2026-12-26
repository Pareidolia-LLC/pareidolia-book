# -*- coding: utf-8 -*-
"""The pictures. One face, one walker, one record.

The masthead: a near ridge that is the book's own return curve, a far ridge that
is the S&P 500 over the same dates on the same vertical scale, and a very small
figure on the last session. Change the curve and the ground changes with it.
Behind them, too large for the frame, a face. That is what pareidolia means.

FACE is drawn once and reused. Every other tab is an extreme close-up of it.
Colours come from classes in style.css, so each tab can light it differently.
"""
W, H = 1600, 700
EDGE = 1392            # x of the last session
TOP, BOTTOM = 512, 640 # y of the best and worst point on either line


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


FACE = (
    '<path class="f-skin" d="M322 700L316 900C270 930 190 948 130 1000L690 1000C630 950 540 930 500 902L486 700Z"/>'
    '<path class="f-tone" d="M322 742C350 800 380 822 408 822C440 822 470 790 488 748L500 902C480 880 420 868 320 806Z"/>'
    '<path class="f-skin" d="M236 330C224 470 238 580 270 662C300 738 360 806 406 808C450 806 508 738 534 662C566 580 578 470 566 330C540 190 262 190 236 330Z"/>'
    '<path class="f-tone" d="M566 330C578 470 566 580 534 662C508 738 450 806 406 808C452 770 484 716 494 660C520 640 536 590 528 540C520 520 526 470 540 420Z"/>'
    '<path class="f-lid" d="M250 474C262 426 324 412 364 444C378 456 386 472 388 490C346 462 296 462 268 488Z"/>'
    '<path class="f-lid" d="M554 474C542 426 480 412 440 444C426 456 418 472 416 490C458 462 508 462 536 488Z"/>'
    '<path class="f-white" d="M272 489C296 466 346 464 374 488C344 507 300 509 272 489Z"/>'
    '<path class="f-white" d="M532 489C508 466 458 464 430 488C460 507 504 509 532 489Z"/>'
    '<path class="f-iris" d="M322 474A19 19 0 1 0 357 474Z"/><path class="f-iris" d="M480 474A19 19 0 1 0 515 474Z"/>'
    '<circle class="f-ink" cx="341" cy="484" r="9"/><circle class="f-ink" cx="499" cy="484" r="9"/>'
    '<path class="f-ink" d="M226 462L264 476C290 446 350 442 386 492L374 491C346 470 298 470 274 494C254 492 238 480 226 462Z"/>'
    '<path class="f-ink" d="M578 462L540 476C514 446 454 442 418 492L430 491C458 470 506 470 530 494C550 492 566 480 578 462Z"/>'
    '<path class="f-ink" d="M282 497C306 511 344 511 368 494C344 517 304 518 282 497ZM522 497C498 511 460 511 436 494C460 517 500 518 522 497Z"/>'
    '<path class="f-ink" d="M240 414C276 376 336 374 386 410L383 424C338 398 284 400 246 430ZM564 414C528 376 468 374 418 410L421 424C466 398 520 400 558 430Z"/>'
    '<path class="f-tone" d="M424 474C424 520 436 566 446 594C450 612 438 622 420 616L428 596C420 560 416 514 424 474Z"/>'
    '<path class="f-ink" d="M368 612C376 603 389 605 394 617C386 612 378 611 368 612ZM436 612C428 603 415 605 410 617C418 612 426 611 436 612Z"/>'
    '<path class="f-lip" d="M334 690C358 676 380 658 392 663L403 669L414 663C426 658 448 676 472 690C440 688 420 696 403 696C386 696 366 688 334 690Z"/>'
    '<path class="f-lip2" d="M342 694C366 694 386 701 403 701C420 701 440 694 464 694C448 722 426 737 403 737C380 737 358 722 342 694Z"/>'
    '<path class="f-white" d="M376 711C388 717 404 717 416 713C404 725 388 723 376 711Z"/>'
    '<path class="f-ink" d="M250 606C206 470 178 330 226 240C280 150 380 150 470 186C420 230 380 290 300 320C258 336 236 440 250 606ZM468 184C500 250 544 290 554 360C564 430 566 520 554 606C600 500 620 380 596 290C576 220 520 190 468 184Z"/>'
    '<path class="f-ear" d="M242 636L264 744L214 744Z"/><path class="f-ear" d="M560 636L588 744L538 744Z"/>')


def _walker(x, y, k):
    """Small on purpose."""
    return ('<g transform="translate(%.1f %.1f) scale(%s)">' % (x, y, k) +
            '<path class="w-cape" d="M4-80L-16-76L-50-72L-92-62L-76-52L-96-32L-64-32L-46-13L-22-2L-8-24Z"/>'
            '<path class="w-cape2" d="M4-80L-16-76L-34-46L-64-32L-46-13L-22-2L-8-24Z"/>'
            '<path class="f-ink" d="M-13 0L-8-26L-9-48L-13-66L-7-78L0-81L0-86L-3-92L0-100L7-101L11-95L9-86L7-82L16-77L20-66L30-58L28-54L15-60L12-48L14-28L21 0L13 0L5-28L2-30L-5 0Z"/>'
            '<path class="f-ink" d="M25 2L31-124L28-126L33-146L39-125L35-124L29 2Z"/></g>')


def symbol():
    return '<svg class="defs" aria-hidden="true" focusable="false"><symbol id="face" viewBox="0 0 800 1000" overflow="visible">' + FACE + '</symbol></svg>'


def _use(x, y, k):
    """The face with its (0,0) at x,y and one drawing unit k pixels wide."""
    return '<use href="#face" x="%.0f" y="%.0f" width="%.0f" height="%.0f"/>' % (x, y, 800 * k, 1000 * k)


def cuts():
    """One film strip per tab: two slanted panels, a close-up and the walker."""
    # name: (scale, x, y) of the face in a 1000 x 220 strip, then where the walker stands
    shots = {"record": (1.62, -290, -670), "ideation": (2.6, -640, -1130), "story": (1.9, -400, -1190), "dispatch": (3.3, -1290, -1500)}
    out = []
    for name, (k, x, y) in shots.items():
        out.append(
            '<svg class="cut cut-%s" viewBox="0 0 1000 220" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" focusable="false">' % name +
            '<clipPath id="c1-%s"><path d="M70 0H760L690 220H0Z"/></clipPath><clipPath id="c2-%s"><path d="M776 0H1000V220H706Z"/></clipPath>' % (name, name) +
            '<g clip-path="url(#c1-%s)"><path class="f-ink" d="M0 0H1000V220H0Z"/>%s</g>' % (name, _use(x, y, k)) +
            '<g clip-path="url(#c2-%s)"><path class="s-slab" d="M700 0H1000V220H700Z"/><circle class="s-disc" cx="890" cy="96" r="74"/>' % name +
            '<path class="f-ink" d="M690 190L780 176L838 184L884 172L908 172L916 196L940 220H690Z"/>' + _walker(892, 173, .62) + '</g></svg>')
    return "".join(out)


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
        far = '<path class="s-far" d="M%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (_path(fp), fx + 22, fy + 34, fx + 62, H, H)
    return (
        '<svg class="art" viewBox="0 0 %d %d" preserveAspectRatio="xMaxYMax slice" aria-hidden="true" focusable="false">' % (W, H) +
        '<path class="s-slab" d="M-400-400H2000V700H-400Z"/><circle class="s-disc" cx="1150" cy="300" r="372"/>'
        '<path class="f-ink" d="M1352 170C1336 10 1236-86 1090-86C900-86 780 26 560 40C360 52 200 8-60 62L-60 128L150 112L-60 186L-60 424L214 400L-60 470L-60 496L330 436L170 512C420 470 640 530 800 470L716 566C870 566 980 540 1062 474L1212 474C1262 498 1286 536 1296 592L1322 480L1346 520C1364 390 1364 270 1352 170Z"/>'
        '<path class="f-cut" d="M1060-60C900-40 800 52 600 66C420 78 240 48 60 84C260 66 430 100 620 86C820 70 930-20 1060-60ZM1010 440C880 500 700 440 500 446C400 448 340 458 280 472C420 462 560 470 700 480C840 490 950 480 1010 440ZM1290 60C1340 160 1340 300 1326 420C1318 300 1316 170 1290 60Z"/>' +
        _use(818, -112, .78) + far +
        '<path class="s-edge" d="M%s%s"/>' % (_path(near), cliff) +
        '<path class="f-ink" d="M0 %d L%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (H, _path([(a - 1, b + 5) for a, b in near]), x + 24, y + 7, x + 40, H, H) +
        _walker(x + 6, y + 3, .92) + "</svg>")
