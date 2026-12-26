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
TOP, BOTTOM = 574, 656 # y of the best and worst point on either line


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
    '<path class="f-skin" d="M338 680C340 770 340 830 332 872C280 900 180 920 90 1000L720 1000C640 925 530 900 480 872C470 830 468 770 470 680Z"/>'
    '<path class="f-knit" d="M318 880C250 906 110 926 10 1040L800 1040C700 930 560 908 494 880C480 930 450 975 414 1002C376 975 336 930 318 880Z"/>'
    '<path class="f-tone" d="M338 716C360 764 384 790 404 790C430 790 456 760 470 716L470 760C452 812 430 836 410 836C384 836 356 800 339 764Z"/>'
    '<g transform="rotate(4 404 770)">'
    '<path class="f-skin" d="M262 462C238 452 230 484 240 516C246 536 260 542 268 532ZM546 462C570 452 578 484 568 516C562 536 548 542 540 532Z"/>'
    '<path class="f-skin" d="M258 320C246 400 246 460 256 510C262 566 272 626 296 676C314 714 352 754 382 768C396 775 412 775 426 768C456 754 496 714 514 674C538 624 548 562 552 508C560 456 560 400 548 320C520 210 290 210 258 320Z"/>'
    '<path class="f-tone" d="M552 508C548 562 538 624 514 674C496 714 456 754 426 768C458 740 484 704 496 662C506 622 530 590 542 500Z"/>'
    '<path class="f-lid" d="M268 458C292 436 346 438 378 484C348 462 306 456 284 470ZM540 458C516 436 462 438 430 484C460 462 502 456 524 470Z"/>'
    '<path class="f-white" d="M284 474C306 460 340 462 370 487C344 498 308 496 284 474ZM524 474C502 460 468 462 438 487C464 498 500 496 524 474Z"/>'
    '<path class="f-iris" d="M318 466A15 15 0 1 0 346 470ZM462 470A15 15 0 1 0 490 466Z"/>'
    '<circle class="f-ink" cx="332" cy="478" r="7"/><circle class="f-ink" cx="476" cy="478" r="7"/>'
    '<path class="f-ink" d="M262 456C274 462 284 464 292 462C322 452 354 462 382 493L370 491C344 470 312 464 288 477C276 474 268 468 262 456ZM546 456C534 462 524 464 516 462C486 452 454 462 426 493L438 491C464 470 496 464 520 477C532 474 540 468 546 456Z"/>'
    '<path class="f-ink" d="M292 485C312 499 340 501 362 493C340 506 308 504 292 485ZM516 485C496 499 468 501 446 493C468 506 500 504 516 485Z"/>'
    '<path class="f-ink" d="M382 440C352 424 310 408 258 422C302 420 344 436 376 460ZM426 440C456 424 498 408 550 422C506 420 464 436 432 460Z"/>'
    '<path class="f-ink" d="M424 500C424 536 432 566 436 584C438 596 430 602 422 602C430 598 432 592 430 584C424 564 420 534 424 500ZM380 604C386 597 395 599 399 606C392 603 386 603 380 604ZM414 606C418 599 424 598 430 603C424 603 419 604 414 606Z"/>'
    '<path class="f-lip" d="M350 670C366 658 382 645 393 647C398 648 402 651 404 654C406 651 410 648 415 647C426 645 442 658 458 670C440 669 422 675 404 675C386 675 368 669 350 670Z"/>'
    '<path class="f-lip2" d="M358 673C374 674 388 679 404 679C420 679 434 674 450 673C440 700 424 710 404 710C384 710 368 700 358 673Z"/>'
    '<path class="f-ink" d="M264 524C238 474 222 422 226 372C214 374 204 381 195 392C197 361 209 337 230 318C214 316 200 320 185 330C197 293 220 268 250 252C240 238 226 232 208 233C238 206 268 200 298 206C296 186 287 170 268 157C311 155 340 168 358 186C364 154 386 126 424 108C413 134 412 152 418 166C440 135 478 114 526 112C502 130 491 146 488 162C524 145 562 145 602 161C576 168 561 180 554 196C590 202 616 221 632 250C610 242 595 244 582 252C606 276 617 306 614 342C603 324 594 317 584 314C596 348 596 380 588 412C580 454 566 494 546 528L550 430C548 392 540 360 526 334C522 352 516 366 506 380C504 356 498 336 488 318C482 336 474 350 462 362C458 336 450 316 438 298C422 330 398 354 366 370C374 354 380 340 382 326C358 358 330 378 294 390C304 376 310 362 312 348C284 374 268 406 262 448Z"/><path class="f-ink" d="M302 212C270 176 232 162 188 168C230 156 278 168 312 200ZM498 166C528 124 570 100 624 100C578 112 542 138 516 176ZM580 300C622 298 654 318 672 354C644 326 614 314 582 316ZM232 330C206 336 186 352 172 378C176 346 200 322 236 312Z"/>'
    '<path class="f-ink" d="M416 296C414 350 398 400 376 436C386 396 398 348 400 296ZM466 330C478 362 476 392 462 424C466 392 460 360 448 326ZM300 372C286 396 280 420 280 446C270 420 276 392 288 366Z"/>'
    '<path class="f-cut" d="M288 262C324 224 372 206 428 208C376 214 332 232 296 272ZM462 206C504 204 540 220 564 252C534 226 502 214 462 214ZM262 330C276 304 298 284 328 272C304 290 284 312 272 340Z"/>'
    '<path class="f-ear" d="M250 538L262 668L238 668ZM558 538L570 668L546 668Z"/>'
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
    shots = {"record": (1.9, -417, -800), "ideation": (2.5, -672, -1062), "story": (2.2, -514, -1368), "dispatch": (3.6, -852, -1580)}
    out = []
    for name, (k, x, y) in shots.items():
        out.append(
            '<svg class="cut cut-%s" viewBox="0 0 1000 220" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" focusable="false">' % name +
            '<clipPath id="c1-%s"><path d="M70 0H760L690 220H0Z"/></clipPath><clipPath id="c2-%s"><path d="M776 0H1000V220H706Z"/></clipPath>' % (name, name) +
            '<g clip-path="url(#c1-%s)"><path class="s-slab" d="M0 0H1000V220H0Z"/>%s</g>' % (name, _use(x, y, k)) +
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
        '<path class="s-slab" d="M-400-400H2000V700H-400Z"/><circle class="s-disc" cx="1130" cy="286" r="252"/>'
        '<g class="wedge"><path class="f-ink" d="M-400-400H1040L820 700H-400Z"/><path class="s-far" d="M1056-400H1082L862 700H836Z"/></g>' +
        _use(888, -20, .6) + far +
        '<path class="s-edge" d="M%s%s"/>' % (_path(near), cliff) +
        '<path class="f-ink" d="M0 %d L%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (H, _path([(a - 1, b + 5) for a, b in near]), x + 24, y + 7, x + 40, H, H) +
        _walker(x + 6, y + 3, .92) + "</svg>")
