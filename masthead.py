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
    '<path class="f-skin" d="M344 640C347 726 350 758 330 780C262 812 150 822 92 872C66 896 54 930 50 1060H600L560 830C530 806 496 796 480 780C460 758 461 726 464 640Z"/>'
    '<path class="f-tone" d="M340 690C360 722 384 734 404 734C428 734 450 718 468 690C468 740 462 770 440 788C400 790 362 760 340 690Z"/>'
    '<path class="f-knit" d="M474 777C560 800 668 826 736 888C780 930 796 990 806 1060H-10C6 990 28 946 60 918C180 960 320 1000 392 970C440 930 466 870 474 777Z"/>'
    '<path class="f-ink" d="M372 846C330 836 280 838 226 856C280 844 330 842 372 846ZM418 846C432 838 444 836 456 836C444 840 432 844 418 846Z"/>'
    '<g transform="rotate(-4 404 730)">'
    '<path class="f-skin" d="M264 488C244 482 238 506 244 530C248 550 258 562 270 560ZM544 488C564 482 570 506 564 530C560 550 550 562 538 560Z"/>'
    '<path class="f-ear" d="M250 556L258 556L262 676L246 676ZM550 556L558 556L562 676L546 676Z"/>'
    '<path class="f-skin" d="M262 440C254 520 260 588 288 638C316 686 362 730 404 732C446 730 492 686 520 638C548 588 554 520 546 440C540 235 268 235 262 440Z"/>'
    '<path class="f-ink" d="M382 604C386 600 393 601 397 607C392 604 387 603 382 604ZM426 604C422 600 415 601 411 607C416 604 421 603 426 604ZM394 616C400 620 408 620 414 616C410 623 398 623 394 616Z"/>'
    '<path class="f-lip" d="M352 652C370 643 386 632 395 633C399 634 402 636 404 639C406 636 409 634 413 633C422 632 438 643 456 652C438 651 422 655 404 655C386 655 370 651 352 652Z"/>'
    '<path class="f-lip2" d="M359 655C376 655 388 659 404 659C420 659 432 655 449 655C439 673 422 683 404 683C386 683 369 673 359 655Z"/>'
    '<path class="f-lid" d="M286 478C306 456 352 458 380 494C354 472 318 466 286 478Z"/>'
    '<path class="f-white" d="M298 494C316 484 346 486 370 508C350 517 316 514 298 494Z"/>'
    '<path class="f-iris" d="M324 482H352V500A14 14 0 0 1 324 500Z"/><circle class="f-ink" cx="338" cy="498" r="7"/>'
    '<path class="f-ink" d="M272 474C280 480 290 483 300 480C324 467 354 472 376 497C382 503 385 510 388 520C380 512 373 508 366 506C346 491 320 488 299 496C288 492 278 484 272 474Z"/>'
    '<path class="f-ink" d="M298 494C314 512 344 517 370 508C346 522 312 518 298 494Z"/>'
    '<path class="f-ink" d="M382 474C358 457 334 447 312 447C297 447 284 453 272 465C283 450 297 440 314 440C340 440 366 450 385 465Z"/>'
    '<g transform="matrix(-1 0 0 1 808 0)">'
    '<path class="f-lid" d="M286 478C306 456 352 458 380 494C354 472 318 466 286 478Z"/>'
    '<path class="f-white" d="M298 494C316 484 346 486 370 508C350 517 316 514 298 494Z"/>'
    '<path class="f-iris" d="M324 482H352V500A14 14 0 0 1 324 500Z"/><circle class="f-ink" cx="338" cy="498" r="7"/>'
    '<path class="f-ink" d="M272 474C280 480 290 483 300 480C324 467 354 472 376 497C382 503 385 510 388 520C380 512 373 508 366 506C346 491 320 488 299 496C288 492 278 484 272 474Z"/>'
    '<path class="f-ink" d="M298 494C314 512 344 517 370 508C346 522 312 518 298 494Z"/>'
    '<path class="f-ink" d="M382 474C358 457 334 447 312 447C297 447 284 453 272 465C283 450 297 440 314 440C340 440 366 450 385 465Z"/>'
    '</g>'
    '<path class="f-ink" d="M270 604C258 566 254 526 254 488C236 502 212 508 188 500C204 492 212 482 216 466C202 450 196 430 200 410C182 408 168 394 162 372C174 382 184 384 192 380C172 348 170 306 184 270C178 270 172 266 168 260C180 260 188 256 192 248C206 212 232 186 266 174C272 146 298 122 332 118C328 108 320 102 310 98C340 90 368 96 386 112C404 90 440 84 466 98C474 94 480 88 484 80C494 92 496 104 494 114C526 118 552 138 560 168C602 184 630 222 634 268C646 258 652 244 654 226C664 262 652 298 628 322C628 346 624 364 616 382C622 412 618 440 608 462C622 474 638 480 656 476C634 500 592 504 556 488C556 526 550 566 538 606C530 570 530 510 536 456C530 436 516 420 498 410C510 428 516 446 516 464C500 432 480 408 454 388C476 420 484 456 476 496C464 466 448 446 430 432C436 450 436 466 430 482C420 452 402 430 378 414C350 394 336 364 330 322C314 346 300 372 290 398C276 430 272 464 274 504C276 544 276 576 270 604Z"/>'
    '<path class="f-ink" d="M392 418C406 456 409 504 400 556C403 504 397 458 385 420ZM602 470C638 478 672 464 700 434C674 472 638 488 602 479ZM606 458C636 454 660 436 676 408C664 444 638 464 608 465Z"/>'
    '<path class="f-cut" d="M222 336C214 274 244 224 300 204C254 230 230 276 227 333ZM352 152C410 142 464 158 502 198C460 166 410 154 353 157ZM594 236C610 278 604 318 578 352C594 314 598 276 589 240ZM344 300C398 342 460 364 540 366C460 370 394 350 341 307ZM300 264C330 238 372 228 420 236C376 236 336 246 303 269ZM232 440C228 414 234 390 252 368C241 392 236 414 237 440ZM470 264C508 270 536 290 554 320C530 294 502 278 469 269Z"/>'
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
    shots = {"record": (1.9, -417, -838), "ideation": (2.5, -672, -1112), "story": (2.2, -514, -1324), "dispatch": (3.6, -816, -1690)}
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
        _use(889, 8, .595) + far +
        '<path class="s-edge" d="M%s%s"/>' % (_path(near), cliff) +
        '<path class="f-ink" d="M0 %d L%sL%.1f %.1fL%.1f %dL0 %dZ"/>' % (H, _path([(a - 1, b + 5) for a, b in near]), x + 24, y + 7, x + 40, H, H) +
        _walker(x + 6, y + 3, .92) + "</svg>")
