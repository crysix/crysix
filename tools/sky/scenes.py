#
# This file is part of milkycode GitHub profiles.
#
# Copyright (c) 2026 milkycode GmbH, Cologne, Germany
# https://milkycode.com
# All rights reserved.
#
# This source code is proprietary and confidential. Unauthorized copying,
# modification or distribution of this file, via any medium, is strictly
# prohibited unless permitted by a written agreement with milkycode GmbH.
#
# SPDX-License-Identifier: LicenseRef-milkycode-proprietary
#
"""The figures of the scenes: the observatory, a shooting star and Theo, the office dog."""
import math

import numpy as np

from .lib import AMBER, AMBER_DIM, SIGNAL, facet_shape, mix, norm, poly


def observatory(svg, cx, gy, s=1.0, slit=True, beacon=True):
    """A low-poly observatory standing on the ground y=gy, centred on x=cx."""
    out = []
    L = norm((-0.55, 0.55, 0.62))  # x right, y up, z towards the viewer
    bw, bh = 118 * s, 62 * s
    top = gy - bh
    n = 7
    for i in range(n):
        t0, t1 = -90 + 180 * i / n, -90 + 180 * (i + 1) / n
        x0 = cx + bw / 2 * math.sin(math.radians(t0))
        x1 = cx + bw / 2 * math.sin(math.radians(t1))
        tm = math.radians((t0 + t1) / 2)
        b = max(0.0, float(np.dot([math.sin(tm), 0, math.cos(tm)], L)))
        out.append(poly([(x0, top), (x1, top), (x1, gy + 2), (x0, gy + 2)], mix('#0b1a26', '#2f5d77', b)))
    out.append(poly([(cx - bw / 2 - 5 * s, top - 4 * s), (cx + bw / 2 + 5 * s, top - 4 * s),
                     (cx + bw / 2 + 3 * s, top + 3 * s), (cx - bw / 2 - 3 * s, top + 3 * s)], '#1d3d52'))
    dw, dh = 20 * s, 32 * s
    dx = cx - 30 * s
    svg.defs.append(f'<radialGradient id="spill" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{AMBER}" stop-opacity=".45"/>'
                    f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>')
    out.append(f'<ellipse cx="{dx:.1f}" cy="{gy + 6 * s:.1f}" rx="{46 * s:.1f}" ry="{9 * s:.1f}" fill="url(#spill)"/>')
    out.append(poly([(dx - dw / 2, gy), (dx - dw / 2, gy - dh + 6 * s), (dx, gy - dh), (dx + dw / 2, gy - dh + 6 * s),
                     (dx + dw / 2, gy)], AMBER, 'class="lamp"'))
    out.append(f'<rect x="{cx + 22 * s:.1f}" y="{top + 18 * s:.1f}" width="{12 * s:.1f}" height="{14 * s:.1f}" fill="{AMBER_DIM}" opacity=".8"/>')
    R = 60 * s
    lats = [0, 24, 48, 70, 90]
    lons = [-90 + 180 * i / 9 for i in range(10)]

    def pt(lat, lon):
        la, lo = math.radians(lat), math.radians(lon)
        return (cx + R * math.cos(la) * math.sin(lo), top - 4 * s - R * math.sin(la))

    def shade(lat, lon):
        la, lo = math.radians(lat), math.radians(lon)
        return max(0.0, float(np.dot([math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)], L)))

    for a in range(len(lats) - 1):
        for o in range(len(lons) - 1):
            la0, la1, lo0, lo1 = lats[a], lats[a + 1], lons[o], lons[o + 1]
            col = mix('#0d2130', '#7aa6bf', shade((la0 + la1) / 2, (lo0 + lo1) / 2) ** 1.2)
            if la1 == 90:
                out.append(poly([pt(la0, lo0), pt(la0, lo1), pt(90, 0)], col))
            else:
                out.append(poly([pt(la0, lo0), pt(la0, lo1), pt(la1, lo1), pt(la1, lo0)], col))
    if slit:
        lo_a, lo_b = -34, -14
        sl = [pt(0, lo_a), pt(0, lo_b)] + [pt(la, lo_b) for la in (24, 48, 70)] + [pt(86, -6), pt(86, -16)] + \
             [pt(la, lo_a) for la in (70, 48, 24)]
        svg.defs.append(f'<linearGradient id="slitg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{AMBER}"/>'
                        '<stop offset="1" stop-color="#4a2c08"/></linearGradient>')
        out.append(poly(sl, 'url(#slitg)'))
        bx, by = pt(40, -24)
        ang = math.radians(-128)
        ln, wd = 66 * s, 13 * s
        ux, uy = math.cos(ang), math.sin(ang)
        px, py = -uy, ux
        p0 = (bx + px * wd / 2, by + py * wd / 2)
        p1 = (bx - px * wd / 2, by - py * wd / 2)
        p2 = (p1[0] + ux * ln, p1[1] + uy * ln)
        p3 = (p0[0] + ux * ln * 1.04, p0[1] + uy * ln * 1.04)
        m0 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        m1 = ((p2[0] + p3[0]) / 2, (p2[1] + p3[1]) / 2)
        out.append(poly([p0, m0, m1, p3], '#5d89a3'))
        out.append(poly([m0, p1, p2, m1], '#22465c'))
        out.append(poly([p3, p2, (p2[0] + ux * 5 * s, p2[1] + uy * 5 * s), (p3[0] + ux * 5 * s, p3[1] + uy * 5 * s)], '#9cc3d8'))
    if beacon:
        mx = cx + bw / 2 + 22 * s
        out.append(f'<line x1="{mx:.1f}" y1="{gy:.1f}" x2="{mx:.1f}" y2="{top - 46 * s:.1f}" stroke="#2a4d63" stroke-width="{2.2 * s:.1f}"/>')
        out.append(f'<line x1="{mx - 7 * s:.1f}" y1="{top - 30 * s:.1f}" x2="{mx + 7 * s:.1f}" y2="{top - 30 * s:.1f}" stroke="#2a4d63" stroke-width="{1.6 * s:.1f}"/>')
        out.append(f'<circle class="beacon" cx="{mx:.1f}" cy="{top - 48 * s:.1f}" r="{3.2 * s:.1f}" fill="{AMBER}"/>')
        svg.css.append('.beacon{animation:beacon 2.6s steps(1) infinite}@keyframes beacon{50%{opacity:.15}}')
    svg.css.append('.lamp{animation:lamp 6s ease-in-out infinite}@keyframes lamp{50%{opacity:.82}}')
    svg.add(''.join(out))


def shooting_star(svg, x, y, dx, dy, dur=11, delay=0, length=130, name='sh'):
    ang = math.degrees(math.atan2(dy, dx))
    svg.defs.append(f'<linearGradient id="{name}g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/>'
                    f'<stop offset="1" stop-color="#ffffff" stop-opacity=".95"/></linearGradient>')
    svg.add(f'<g class="{name}"><g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
            f'<rect x="{-length}" y="-0.9" width="{length}" height="1.8" rx=".9" fill="url(#{name}g)"/>'
            f'<circle cx="0" cy="0" r="1.8" fill="#fff"/></g></g>')
    svg.css.append(f'.{name}{{opacity:0;animation:{name} {dur}s linear {delay}s infinite}}'
                   f'@keyframes {name}{{0%{{opacity:0;transform:translate(0,0)}}1%{{opacity:1}}'
                   f'7%{{opacity:0;transform:translate({dx:.0f}px,{dy:.0f}px)}}100%{{opacity:0;transform:translate({dx:.0f}px,{dy:.0f}px)}}}}')


# Theo lies on the ground facing right; local units, the ground at y=97.
THEO_BODY = [(40, 56), (48, 46), (64, 39), (84, 36), (112, 36), (136, 39), (152, 46), (162, 58), (165, 72), (158, 86),
             (130, 92), (80, 94), (50, 92), (36, 80)]
THEO_THIGH = [(44, 60), (70, 52), (90, 64), (88, 86), (72, 94), (46, 93), (36, 78)]
THEO_HIND_PAW = [(60, 90), (92, 88), (99, 93), (96, 97), (58, 97)]
THEO_LEG_FAR = [(146, 76), (160, 74), (198, 88), (201, 96), (150, 97)]
THEO_LEG_NEAR = [(150, 70), (166, 68), (206, 86), (210, 92), (204, 97), (152, 97)]
THEO_TAIL_DOWN = [(42, 60), (40, 70), (14, 86), (4, 93), (10, 95), (44, 76)]
THEO_TAIL_UP = [(44, 58), (46, 68), (22, 52), (10, 40), (14, 36), (30, 46)]
THEO_HEAD_DOWN = [(158, 58), (176, 50), (194, 54), (202, 64), (217, 73), (222, 82), (216, 89), (196, 90), (174, 88), (160, 80)]
THEO_EAR_DOWN = [(168, 56), (184, 54), (188, 68), (180, 84), (168, 76)]
THEO_NOSE_DOWN = [(215, 75), (222, 78), (222, 85), (215, 84)]
THEO_NECK = [(146, 48), (166, 38), (180, 56), (166, 72), (148, 66)]
THEO_HEAD_UP = [(160, 22), (176, 14), (194, 18), (204, 28), (220, 34), (226, 44), (220, 52), (202, 54), (184, 56), (166, 48), (158, 36)]
THEO_EAR_UP = [(166, 22), (182, 20), (186, 36), (178, 52), (166, 42)]
THEO_NOSE_UP = [(219, 36), (227, 40), (226, 47), (219, 46)]


def _grow(points, cx, cy, k=1.14):
    return [(cx + (px - cx) * k, cy + (py - cy) * k) for px, py in points]


THEO_HEAD_UP, THEO_EAR_UP, THEO_NOSE_UP = (_grow(p, 186, 38) for p in (THEO_HEAD_UP, THEO_EAR_UP, THEO_NOSE_UP))
THEO_HEAD_DOWN, THEO_EAR_DOWN, THEO_NOSE_DOWN = (_grow(p, 188, 72) for p in (THEO_HEAD_DOWN, THEO_EAR_DOWN, THEO_NOSE_DOWN))


def theo(svg, x, y, s=1.0, awake=False, seed=3):
    """Theo, a brown labrador in low poly, lying down. x, y is the top left of his 230 x 97 box."""
    dark, light = '#22130b', '#9a6640'

    def tr(points):
        return [(x + px * s, y + py * s) for px, py in points]

    def fs(points, sd, d=dark, li=light, dens=150):
        return ''.join(facet_shape(tr(points), d, li, light_dir=(-0.5, -0.7, 0.55), density=dens * s * s, rough=0.35,
                                   contrast=0.75, seed=seed + sd))

    out = []
    tail = fs(THEO_TAIL_UP if awake else THEO_TAIL_DOWN, 1, li='#7d5130')
    if awake:
        out.append(f'<g class="wag">{tail}</g>')
        svg.css.append('.wag{transform-box:fill-box;transform-origin:100% 100%;animation:wag .5s ease-in-out infinite alternate}'
                       '@keyframes wag{from{transform:rotate(-14deg)}to{transform:rotate(16deg)}}')
    else:
        out.append(tail)
    out.append(fs(THEO_LEG_FAR, 2, d='#1a0e08', li='#6e4529'))
    out.append(fs(THEO_BODY, 3))
    out.append(fs(THEO_THIGH, 4, li='#a8724a'))
    out.append(fs(THEO_HIND_PAW, 5, li='#8a5a38', dens=90))
    if awake:
        out.append(fs(THEO_NECK, 6))
        cx, cy = (x + 160 * s, y + 52 * s)
        out.append(fs(THEO_LEG_NEAR, 7, li='#a8724a'))
        out.append(f'<path d="M{x + 150 * s:.1f} {y + 48 * s:.1f} Q{x + 166 * s:.1f} {y + 64 * s:.1f} {x + 180 * s:.1f} {y + 56 * s:.1f}" '
                   f'stroke="{SIGNAL}" stroke-width="{4 * s:.1f}" fill="none" stroke-linecap="round"/>')
        out.append(f'<circle cx="{x + 168 * s:.1f}" cy="{y + 64 * s:.1f}" r="{3.4 * s:.1f}" fill="{AMBER}"/>')
        out.append(fs(THEO_HEAD_UP, 8, li='#a8724a'))
        out.append(fs(THEO_EAR_UP, 9, d='#1a0e08', li='#6a4126', dens=90))
        out.append(poly(tr(THEO_NOSE_UP), '#120a06'))
        out.append(f'<circle cx="{x + 197 * s:.1f}" cy="{y + 28 * s:.1f}" r="{2.8 * s:.1f}" fill="#120a06"/>'
                   f'<circle cx="{x + 197.9 * s:.1f}" cy="{y + 27.1 * s:.1f}" r="{0.9 * s:.1f}" fill="{AMBER}"/>')
        out.append(f'<path d="M{x + 217 * s:.1f} {y + 52 * s:.1f} q{4 * s:.1f} {6 * s:.1f} {9 * s:.1f} {1 * s:.1f}" stroke="#120a06" '
                   f'stroke-width="{1.6 * s:.1f}" fill="#c0546a" stroke-linecap="round"/>')
    else:
        out.append(fs(THEO_LEG_NEAR, 7, li='#a8724a'))
        out.append(f'<path d="M{x + 160 * s:.1f} {y + 54 * s:.1f} Q{x + 154 * s:.1f} {y + 68 * s:.1f} {x + 160 * s:.1f} {y + 82 * s:.1f}" '
                   f'stroke="{SIGNAL}" stroke-width="{4 * s:.1f}" fill="none" stroke-linecap="round"/>')
        out.append(fs(THEO_HEAD_DOWN, 8, li='#a8724a'))
        out.append(fs(THEO_EAR_DOWN, 9, d='#1a0e08', li='#6a4126', dens=90))
        out.append(poly(tr(THEO_NOSE_DOWN), '#120a06'))
        out.append(f'<path d="M{x + 193 * s:.1f} {y + 63 * s:.1f} q{4 * s:.1f} {3 * s:.1f} {8 * s:.1f} 0" stroke="#120a06" '
                   f'stroke-width="{1.6 * s:.1f}" fill="none" stroke-linecap="round"/>')
    svg.add(''.join(out))
