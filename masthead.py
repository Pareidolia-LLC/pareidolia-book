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
    '<path class="f-skin" d="M344 690C344 800 342 860 326 906C284 934 200 950 140 1000L690 1000C630 950 530 934 490 906C474 860 470 800 470 690Z"/>'
    '<path class="f-tone" d="M344 730C362 778 384 800 408 800C436 800 456 772 470 730C470 810 474 866 490 906C460 876 402 856 343 806Z"/>'
    '<g transform="rotate(-5 406 770)">'
    '<path class="f-skin" d="M236 330C222 456 230 556 266 630C296 690 352 760 392 781C401 786 411 786 420 781C460 760 512 690 542 630C574 556 580 456 566 330C540 190 262 190 236 330Z"/>'
    '<path class="f-tone" d="M566 330C580 456 574 556 542 630C512 690 460 760 420 781C452 742 476 694 488 644C518 622 536 584 532 538C528 508 534 460 546 420Z"/>'
    '<path class="f-lid" d="M250 456C266 410 330 400 366 436C380 450 388 474 388 496C350 456 300 448 262 470Z"/>'
    '<path class="f-lid" d="M554 456C538 410 474 400 438 436C424 450 416 474 416 496C454 456 504 448 542 470Z"/>'
    '<path class="f-white" d="M268 480C294 450 346 452 376 496C348 520 296 518 268 480Z"/>'
    '<path class="f-white" d="M536 480C510 450 458 452 428 496C456 520 508 518 536 480Z"/>'
    '<circle class="f-iris" cx="327" cy="485" r="22"/><circle class="f-iris" cx="487" cy="485" r="22"/>'
    '<circle class="f-ink" cx="328" cy="484" r="11.5"/><circle class="f-ink" cx="488" cy="484" r="11.5"/>'
    '<path class="f-ink" d="M214 424C230 444 246 452 262 454C296 428 354 438 392 502L379 501C350 476 302 470 274 490C246 488 224 462 214 424Z"/>'
    '<path class="f-ink" d="M590 424C574 444 558 452 542 454C508 428 450 438 412 502L425 501C454 476 502 470 530 490C558 488 580 462 590 424Z"/>'
    '<path class="f-ink" d="M262 458C246 446 236 428 236 404C246 428 262 440 284 446ZM542 458C558 446 568 428 568 404C558 428 542 440 520 446Z"/>'
    '<path class="f-ink" d="M276 494C300 518 344 520 368 503C344 526 296 526 276 494ZM528 494C504 518 460 520 436 503C460 526 508 526 528 494Z"/>'
    '<path class="f-ink" d="M236 398C264 356 326 350 380 400L378 408C324 370 276 372 240 406ZM568 398C540 356 478 350 424 400L426 408C480 370 528 372 564 406Z"/>'
    '<path class="f-tone" d="M424 500C424 534 430 560 437 580C441 596 432 602 420 599L426 585C420 562 419 532 424 500Z"/>'
    '<path class="f-ink" d="M379 598C384 592 393 593 397 600C391 597 385 597 379 598ZM429 598C424 592 415 593 411 600C417 597 423 597 429 598Z"/>'
    '<path class="f-lip" d="M342 674C362 662 380 646 392 649C397 650 401 653 404 656C407 653 411 650 416 649C428 646 446 662 466 674C444 676 424 682 404 682C384 682 364 676 342 674Z"/>'
    '<path class="f-lip2" d="M348 678C370 680 386 686 404 686C422 686 438 680 460 678C450 716 428 735 404 735C380 735 358 716 348 678Z"/>'
    '<path class="f-white" d="M378 698C388 704 402 704 412 700C404 712 388 710 378 698Z"/>'
    '<circle class="f-ink" cx="334" cy="642" r="4.5"/>'
    '<path class="f-ink" d="M274 652C206 540 176 330 226 240C280 150 380 150 470 186C424 236 392 306 316 344C258 374 232 450 244 540C250 588 260 622 274 652ZM468 184C504 250 542 286 552 356C562 430 574 520 540 640C612 540 626 380 596 290C576 220 520 190 468 184Z"/>'
    '<path class="f-ear" d="M242 618L262 724L216 724Z"/><path class="f-ear" d="M564 618L590 724L544 724Z"/>'
    '<circle class="f-white" cx="336" cy="482" r="4.5"/><circle class="f-white" cx="496" cy="482" r="4.5"/>'
    '</g>')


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
    shots = {"record": (1.62, -240, -650), "ideation": (2.6, -610, -1145), "story": (1.9, -370, -1195), "dispatch": (3.3, -1160, -1490)}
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
        _use(838, -100, .78) + far +
        '<path class="s-edge" d="M%s%s"/>' % (_path(near), cliff) +
        '<path class="f-ink" d="M0 %d L%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (H, _path([(a - 1, b + 5) for a, b in near]), x + 24, y + 7, x + 40, H, H) +
        _walker(x + 6, y + 3, .92) + "</svg>")
