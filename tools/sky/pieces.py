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
"""Every image of a profile README, each written by its own function from the profile's configuration."""
import math
import os

import numpy as np

from .lib import (AMBER, FAINT, GLINT_CSS, INK, MUTE, ON_ACCENT, PLATE, SIGNAL, SIGNAL_DIM, SVG, TWINKLE_CSS,
                  VOID_DEEP, bright_star, measure, milky_band, mix, poly, sphere_facets, starfield, terrain)
from .scenes import observatory, shooting_star, theo

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

STACK = [
    ('BACKEND', 40, [('PHP', 70, 210), ('Laravel', 120, 108), ('Livewire', 220, 150), ('Filament', 250, 64)],
     [(0, 1), (1, 2), (1, 3), (2, 3)]),
    ('E-COMMERCE', 330, [('Magento 2', 370, 96), ('Hyvä', 480, 70), ('Shopware', 450, 196)], [(0, 1), (0, 2)]),
    ('FRONTEND', 620, [('Tailwind CSS', 650, 130), ('Alpine.js', 760, 70), ('WordPress', 700, 214), ('Bricks', 840, 176)],
     [(0, 1), (0, 2), (2, 3)]),
    ('AI', 920, [('Claude Code', 950, 90), ('MCP', 1050, 150), ('Python', 960, 212), ('n8n', 1120, 70)],
     [(0, 1), (1, 2), (1, 3)]),
]


def _path(cfg, name):
    return os.path.join(cfg['out'], name)


def _plate(svg, W, H, horizontal=False):
    """The navy plate of cards and bars, with its hairline frame drawn by _frame()."""
    x2, y2 = ('1', '0') if horizontal else ('1', '1')
    svg.defs.append(f'<linearGradient id="pl" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{PLATE}"/>'
                    f'<stop offset="1" stop-color="{mix(PLATE, VOID_DEEP, 0.6 if horizontal else 0.55)}"/></linearGradient>')
    svg.defs.append(f'<clipPath id="cc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath>')
    svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="url(#pl)"/>')


def _frame(svg, W, H):
    svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="#ffffff" stroke-opacity=".14" stroke-width="2"/>')


# ------------------------------------------------------------------ the head

def hero(cfg):
    h = cfg['hero']
    W, H = 1200, 460
    svg = SVG(W, H, h['alt'], round_corners=15)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(42)
    svg.defs.append(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID_DEEP}"/>'
                    '<stop offset="1" stop-color="#0f2738"/></linearGradient>')
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    svg.defs.append('<filter id="hz" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="30"/></filter>')
    svg.add(f'<ellipse cx="{W / 2}" cy="380" rx="{W * 0.6}" ry="40" fill="{SIGNAL_DIM}" opacity=".22" filter="url(#hz)"/>')
    svg.add(''.join(starfield(rng, W, H, 280, y_max=400)))
    milky_band(svg, rng, (1280, 380), (300, -90), 100, 2100, glow_op=0.36)
    for i in range(20):
        svg.add(bright_star(rng.uniform(600, 1180), rng.uniform(16, 280), rng.uniform(3, 6.5), cls=f'tw tw{i % 5}'))
    for i in range(7):
        svg.add(bright_star(rng.uniform(40, 600), rng.uniform(14, 66), rng.uniform(2.5, 4.2), cls=f'tw tw{i % 5}'))
    shooting_star(svg, 1040, 36, -300, 130, dur=12, delay=2)
    obs_x = 930

    def back(x):
        rise = 1 / (1 + math.exp(-(x - 620) / 90))
        return 430 - 92 * rise - 16 * math.sin(x / 120 + 0.4) * rise - 9 * math.sin(x / 47)

    def front(x):
        hump = 112 * math.exp(-((x - obs_x) / 175) ** 2) + 10 * math.exp(-((x - obs_x) / 55) ** 2)
        return 452 - hump - 7 * math.sin(x / 53) * (1 - math.exp(-((x - obs_x) / 90) ** 2))

    svg.add(''.join(terrain(W, H, back, '#0e2434', '#2a536c', step=52, seed=7, rough=0.4, contrast=0.55,
                            rim='#5d97b8', rim_width=18, depth_dark=0.4)))
    svg.defs.append('<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f2738" stop-opacity="0"/>'
                    '<stop offset=".6" stop-color="#0f2738" stop-opacity=".55"/><stop offset="1" stop-color="#0f2738" stop-opacity="0"/></linearGradient>')
    svg.add(f'<rect x="0" y="320" width="{W}" height="140" fill="url(#haze)"/>')
    observatory(svg, obs_x, front(obs_x) + 2, s=1.08)
    svg.add(''.join(terrain(W, H, front, '#060f17', '#1d4058', step=42, seed=9, rough=0.45, contrast=0.7,
                            rim=SIGNAL_DIM, rim_width=14, depth_dark=0.6, glint='#5aa9cf', glint_share=0.07)))
    x, y = 72, 112
    svg.text(x, y, h['label'], 'monom', 15, SIGNAL, ls=0.14)
    size = 124
    while measure(h['title'], 'teko', size, 0.01) > 560:
        size -= 2
    svg.text(x - 4, y + 104, h['title'], 'teko', size, INK, ls=0.01)
    svg.text(x, y + 150, h['lines'][0], 'kanitl', 27, MUTE)
    svg.text(x, y + 186, h['lines'][1], 'kanitl', 27, MUTE)
    w = measure(h['pill'], 'monom', 14, 0.12) + 30
    svg.add(f'<rect x="{x}" y="{y + 214}" width="{w:.1f}" height="30" rx="15" fill="none" stroke="{AMBER}" stroke-width="1.6"/>')
    svg.text(x + 15, y + 234, h['pill'], 'monom', 14, AMBER, ls=0.12)
    svg.save(_path(cfg, 'hero.svg'))


# ------------------------------------------------------------------ bars that open a <details>

def _bar(cfg, name, title, subtitle, alt, icon, text_x=150):
    W, H = 1200, 120
    svg = SVG(W, H, alt)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(len(name) * 7)
    _plate(svg, W, H, horizontal=True)
    svg.add('<g clip-path="url(#cc)">' + ''.join(starfield(rng, W, H, 70, op_range=(0.15, 0.6))))
    for i in range(5):
        svg.add(bright_star(rng.uniform(700, 1060), rng.uniform(16, 104), rng.uniform(2.5, 4), cls=f'tw tw{i}'))

    def ridge(x):
        return 104 - 26 * math.exp(-((x - 70) / 90) ** 2) - 4 * math.sin(x / 40)
    svg.add(''.join(terrain(W, H, ridge, '#081420', '#1e4259', step=26, seed=2, rough=0.45, contrast=0.6,
                            rim=SIGNAL_DIM, rim_width=8)))
    svg.add('</g>')
    icon(svg)
    svg.text(text_x, 62, title, 'teko', 44, INK, ls=0.04)
    svg.text(text_x, 92, subtitle, 'kanitl', 19, MUTE)
    cx, cy = 1128, 60
    svg.add(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="24" fill="none" stroke="{AMBER}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="24" fill="{AMBER}" opacity=".12"/>'
            f'<path class="chev" d="M{cx - 9} {cy - 4} L{cx} {cy + 6} L{cx + 9} {cy - 4}" fill="none" stroke="{AMBER}" '
            'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    svg.css.append('.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite}'
                   '@keyframes pulse{0%{transform:scale(1);opacity:.9}100%{transform:scale(1.5);opacity:0}}'
                   '.chev{animation:chev 2.6s ease-in-out infinite}@keyframes chev{50%{transform:translateY(4px)}}')
    _frame(svg, W, H)
    svg.save(_path(cfg, name))


def dome_bar(cfg):
    _bar(cfg, 'dome-bar.svg', 'OPEN THE DOME', cfg['dome']['subtitle'],
         'Open the dome: ' + cfg['dome']['subtitle'], lambda svg: observatory(svg, 76, 82, s=0.42, beacon=False))


def more_bar(cfg):
    def rocks(svg):
        for i, (x, y, r) in enumerate([(56, 66, 17), (94, 46, 10), (100, 84, 12), (70, 30, 6)]):
            svg.add(''.join(sphere_facets(x, y, r, '#15303f', '#9fc4d8', seed=60 + i, rings=2, glint='#e6f6ff', glint_share=0.2)))
        svg.add(f'<circle cx="118" cy="62" r="3" fill="{AMBER}"/>')
    _bar(cfg, 'more-bar.svg', 'MORE OPEN SOURCE', cfg['more']['subtitle'],
         'More open source: ' + cfg['more']['subtitle'], rocks)


def theo_bar(cfg):
    def sleeping(svg):
        theo(svg, 14, 41, s=0.62)
        for i in range(3):
            svg.text(146 + i * 10, 46 - i * 10, 'z', 'teko', 18 + i * 4, SIGNAL, extra=f'class="zz z{i}"')
        svg.css.append('.zz{opacity:0;animation:zz 3.6s ease-out infinite}.z1{animation-delay:1.2s}.z2{animation-delay:2.4s}'
                       '@keyframes zz{0%{opacity:0;transform:translate(0,6px)}25%{opacity:.9}100%{opacity:0;transform:translate(8px,-14px)}}')
    _bar(cfg, 'theo-bar.svg', 'THEO IS ASLEEP BY THE DOME', 'Our office dog and Feel Good Manager. Click to wake him.',
         'Theo is asleep by the dome. Our office dog and Feel Good Manager. Click to wake him.', sleeping, text_x=196)


def theo_awake(cfg):
    W, H = 1200, 340
    svg = SVG(W, H, 'Theo, the office dog and Feel Good Manager of milkycode, is awake and wags his tail.', round_corners=15)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(77)
    svg.defs.append(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID_DEEP}"/>'
                    '<stop offset="1" stop-color="#10283a"/></linearGradient>')
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    svg.add(''.join(starfield(rng, W, H, 160, y_max=260, op_range=(0.15, 0.7))))
    for i in range(8):
        svg.add(bright_star(rng.uniform(560, 1160), rng.uniform(20, 200), rng.uniform(2.5, 5), cls=f'tw tw{i % 5}'))

    def ridge(x):
        return 300 - 40 * math.exp(-((x - 1112) / 150) ** 2) - 6 * math.sin(x / 50)
    observatory(svg, 1112, ridge(1112) + 2, s=0.62, slit=True)
    svg.add(''.join(terrain(W, H, ridge, '#060f17', '#1d4058', step=36, seed=12, rough=0.45, contrast=0.65,
                            rim=SIGNAL_DIM, rim_width=10, depth_dark=0.5)))
    svg.defs.append(f'<radialGradient id="warm" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{AMBER}" stop-opacity=".22"/>'
                    f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>')
    svg.add('<ellipse cx="230" cy="296" rx="230" ry="40" fill="url(#warm)"/>')
    theo(svg, 50, 120, s=1.9, awake=True)
    svg.text(526, 150, "HI, I'M THEO.", 'teko', 84, INK, ls=0.02)
    svg.text(530, 196, 'Office dog and Feel Good Manager at milkycode.', 'kanitl', 23, MUTE)
    svg.text(530, 230, 'Thanks for waking me up.', 'kanitl', 23, MUTE)
    svg.save(_path(cfg, 'theo-awake.svg'))


# ------------------------------------------------------------------ through the telescope

def telescope(cfg):
    targets = cfg['telescope']
    W, H = 1200, 400
    svg = SVG(W, H, 'Through the telescope: ' + ', '.join(t['name'] for t in targets) + ', one after the other', round_corners=15)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(21)
    svg.add(f'<rect width="{W}" height="{H}" fill="{VOID_DEEP}"/>')
    cx, cy, R = 300, 200, 172
    svg.defs.append(f'<clipPath id="lens"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
    svg.defs.append('<radialGradient id="vig" cx="50%" cy="50%" r="50%"><stop offset=".72" stop-color="#000" stop-opacity="0"/>'
                    '<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>')
    svg.defs.append('<filter id="tglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>')
    svg.add(f'<g clip-path="url(#lens)"><rect x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}" fill="#0a1824"/>')
    svg.add(''.join(starfield(rng, W, H, 240, op_range=(0.2, 0.9))))
    for i, t in enumerate(targets):
        dark, light = t['hue']
        svg.add(f'<g class="tg tg{i}"><circle cx="{cx + 6}" cy="{cy + 4}" r="104" fill="{light}" opacity=".18" filter="url(#tglow)"/>'
                + ''.join(sphere_facets(cx + 6, cy + 4, 104, dark, mix(light, '#ffffff', 0.25), seed=50 + i, rings=4,
                                        glint=mix(light, '#ffffff', 0.5), glint_share=0.1)) + '</g>')
    svg.add(f'<rect x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}" fill="url(#vig)"/></g>')
    svg.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#2c5068" stroke-width="10"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{R + 7}" fill="none" stroke="#14293a" stroke-width="5"/>')
    for a in range(0, 360, 10):
        ln = 12 if a % 90 == 0 else 6
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        svg.add(f'<line x1="{cx + (R - 4) * ca:.1f}" y1="{cy + (R - 4) * sa:.1f}" x2="{cx + (R - 4 - ln) * ca:.1f}" '
                f'y2="{cy + (R - 4 - ln) * sa:.1f}" stroke="{SIGNAL}" stroke-width="1.4" opacity=".55"/>')
    for x1, y1, x2, y2 in [(-40, 0, -14, 0), (14, 0, 40, 0), (0, -40, 0, -14), (0, 14, 0, 40)]:
        svg.add(f'<line x1="{cx + x1}" y1="{cy + y1}" x2="{cx + x2}" y2="{cy + y2}" stroke="{SIGNAL}" stroke-width="1.2" opacity=".6"/>')
    svg.text(560, 110, 'NOW IN VIEW', 'monom', 15, SIGNAL, ls=0.14)
    for i, t in enumerate(targets):
        g0 = len(svg.parts)
        svg.text(556, 184, t['name'], 'teko', 88, INK, ls=0.01)
        svg.text(560, 230, t['lines'][0], 'kanitl', 22, MUTE)
        svg.text(560, 262, t['lines'][1], 'kanitl', 22, MUTE)
        block = ''.join(svg.parts[g0:])
        del svg.parts[g0:]
        svg.add(f'<g class="tg tg{i}">{block}</g>')
    n = len(targets)
    for i in range(n):
        svg.add(f'<circle cx="{566 + i * 22}" cy="318" r="5" fill="{SIGNAL_DIM}" opacity=".35"/>'
                f'<circle class="tg tg{i}" cx="{566 + i * 22}" cy="318" r="5" fill="{AMBER}"/>')
    cyc = 5 * n
    share = 100 / n
    svg.css.append(f'.tg{{opacity:0;animation:tg {cyc}s ease-in-out infinite}}'
                   + ''.join(f'.tg{i}{{animation-delay:{i * 5}s}}' for i in range(n))
                   + f'@keyframes tg{{0%{{opacity:0}}{share * 0.09:.1f}%,{share * 0.9:.1f}%{{opacity:1}}{share:.1f}%,100%{{opacity:0}}}}'
                   + '@media (prefers-reduced-motion:reduce){.tg0{opacity:1}}')
    svg.save(_path(cfg, 'telescope.svg'))


# ------------------------------------------------------------------ cards

def card(cfg, c, stars, seed):
    W, H = 400, 214
    svg = SVG(W, H, f'{c["name"]}: {" ".join(c["desc"])}')
    svg.css += [GLINT_CSS]
    rng = np.random.default_rng(seed)
    _plate(svg, W, H)
    svg.add('<g clip-path="url(#cc)">' + ''.join(starfield(rng, W, 150, 40, op_range=(0.15, 0.55))) + '</g>')
    cx, cy, r = 330, 74, 42
    dark, light = c['hue']
    svg.defs.append('<filter id="pg" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="14"/></filter>')
    svg.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{light}" opacity=".22" filter="url(#pg)"/>')
    if c.get('product'):
        svg.add(f'<g transform="rotate(-16 {cx} {cy})"><path d="M{cx - 64},{cy} A64,17 0 0,1 {cx + 64},{cy}" fill="none" '
                f'stroke="{AMBER}" stroke-width="1.6" opacity=".55"/></g>')
    svg.add(''.join(sphere_facets(cx, cy, r, mix(dark, VOID_DEEP, 0.25), light, seed=seed, rings=3,
                                  glint=mix(light, '#ffffff', 0.4), glint_share=0.12)))
    if c.get('product'):
        svg.add(f'<g transform="rotate(-16 {cx} {cy})"><path d="M{cx + 64},{cy} A64,17 0 0,1 {cx - 64},{cy}" fill="none" '
                f'stroke="{AMBER}" stroke-width="1.8" opacity=".9"/>'
                f'<circle class="rm-hide" r="4" fill="{AMBER}"><animateMotion dur="9s" repeatCount="indefinite" '
                f'path="M{cx - 64},{cy} A64,17 0 0,0 {cx + 64},{cy}" keyPoints="0;1;1" keyTimes="0;.5;1" calcMode="linear"/>'
                '<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.48;.5;.98;1" dur="9s" repeatCount="indefinite"/>'
                '</circle></g>')
    size = 44
    while measure(c['name'], 'teko', size, 0.01) > 248:
        size -= 1
    svg.text(26, 70, c['name'], 'teko', size, INK, ls=0.01)
    svg.text(26, 112, c['desc'][0], 'kanitl', 17, MUTE)
    svg.text(26, 136, c['desc'][1], 'kanitl', 17, MUTE)
    svg.add(f'<rect x="26" y="160" width="{W - 52}" height="1" fill="#ffffff" opacity=".12"/>')
    svg.text(26, 190, c['tags'], 'monom', 12.5, FAINT, ls=0.08)
    if c.get('product'):
        right, colour = c['label'] + '  ↗', AMBER
    else:
        n = stars.get(c['repo'])
        right, colour = (f'★ {n}' if n else 'GitHub  ↗'), SIGNAL
    svg.text(W - 26, 190, right, 'monom', 12.5, colour, anchor='end')
    _frame(svg, W, H)
    svg.save(_path(cfg, f'card-{c["key"]}.svg'))


def cards(cfg, stars):
    for i, c in enumerate(cfg['cards']):
        card(cfg, c, stars, seed=30 + i)


# ------------------------------------------------------------------ commit milky way

def commits(cfg, calendar):
    W, H = 1200, 300
    weeks = calendar['weeks']
    total = calendar['totalContributions']
    svg = SVG(W, H, f'Commit Milky Way: {total:,} contributions in the last year, one star per day, brighter on busier days',
              round_corners=15)
    svg.css += [TWINKLE_CSS]
    rng = np.random.default_rng(5)
    svg.defs.append(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID_DEEP}"/>'
                    '<stop offset="1" stop-color="#0c1e2c"/></linearGradient>')
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    svg.add(''.join(starfield(rng, W, H, 160, op_range=(0.1, 0.5))))
    x0, x1 = 60, 1140
    days = [dd for w in weeks for dd in w['contributionDays']]
    mx = max([dd['contributionCount'] for dd in days] + [1])
    wsum = [sum(dd['contributionCount'] for dd in w['contributionDays']) for w in weeks]
    mws = max(wsum + [1])

    def xw(i):
        return x0 + (x1 - x0) * i / max(1, len(weeks) - 1)

    def yc(x):
        return 138 + 34 * math.sin(2 * math.pi * (x / W) * 0.85 + 0.6)

    svg.defs.append('<filter id="wg" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="16"/></filter>')
    glow = ['<g filter="url(#wg)">']
    for i, ws in enumerate(wsum):
        v = math.log1p(ws) / math.log1p(mws)
        glow.append(f'<ellipse cx="{xw(i):.1f}" cy="{yc(xw(i)):.1f}" rx="16" ry="{30 + 26 * v:.1f}" fill="#4f86b3" opacity="{0.04 + 0.32 * v:.2f}"/>')
    svg.add(''.join(glow) + '</g>')
    out = []
    for i, w in enumerate(weeks):
        x = xw(i)
        for dd in w['contributionDays']:
            c = dd['contributionCount']
            px = x + rng.uniform(-5, 5)
            py = yc(x) + (dd['weekday'] - 3) * 13 + rng.uniform(-4, 4)
            if c == 0:
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r=".7" fill="#8fb3cc" opacity=".18"/>')
                continue
            v = math.log1p(c) / math.log1p(mx)
            col = mix(SIGNAL_DIM, '#effaff', v)
            if v > 0.78:
                out.append(bright_star(px, py, 3 + 5 * v, color=col, cls=f'tw tw{rng.integers(0, 5)}'))
            else:
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{0.9 + 3.0 * v:.2f}" fill="{col}" opacity="{0.45 + 0.5 * v:.2f}"/>')
    svg.add(''.join(out))
    last = weeks[-1]['contributionDays'][-1]
    ty = yc(x1) + (last['weekday'] - 3) * 13
    svg.add(f'<circle class="today" cx="{x1}" cy="{ty:.1f}" r="9" fill="none" stroke="{AMBER}" stroke-width="1.6"/>'
            f'<circle cx="{x1}" cy="{ty:.1f}" r="3" fill="{AMBER}"/>')
    svg.css.append('.today{transform-box:fill-box;transform-origin:center;animation:today 2.4s ease-out infinite}'
                   '@keyframes today{0%{transform:scale(.5);opacity:1}100%{transform:scale(1.8);opacity:0}}')
    last_m = None
    for i, w in enumerate(weeks):
        m = w['contributionDays'][0]['date'][5:7]
        if last_m is not None and m != last_m:
            svg.text(xw(i), 276, MONTHS[int(m) - 1], 'mono', 13, FAINT, anchor='middle')
        last_m = m
    svg.text(40, 42, 'COMMIT MILKY WAY', 'monom', 14, SIGNAL, ls=0.14)
    svg.text(40, 66, f'{total:,} contributions in the last year. One star per day.', 'kanitl', 18, MUTE)
    svg.text(W - 40, 42, 'today', 'mono', 13, AMBER, anchor='end')
    svg.save(_path(cfg, 'commit-milky-way.svg'))


# ------------------------------------------------------------------ the stack as constellations

def stack(cfg):
    W, H = 1200, 360
    names = '; '.join(f'{g[0].lower()}: ' + ', '.join(s[0] for s in g[2]) for g in STACK)
    svg = SVG(W, H, f'Tech stack as constellations, {names}', round_corners=15)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(9)
    svg.defs.append(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID_DEEP}"/>'
                    '<stop offset="1" stop-color="#0d2131"/></linearGradient>')
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    svg.add(''.join(starfield(rng, W, H, 220, y_max=300, op_range=(0.1, 0.55))))
    for gi, (name, gx, stars, edges) in enumerate(STACK):
        for a, b in edges:
            (_, xa, ya), (_, xb, yb) = stars[a], stars[b]
            svg.add(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{yb}" stroke="{SIGNAL_DIM}" stroke-width="1.2" opacity=".55" stroke-dasharray="2 5"/>')
        for k, (label, x, y) in enumerate(stars):
            svg.add(bright_star(x, y, 7.5 if k == 0 else rng.uniform(4.5, 6.5), cls=f'tw tw{(gi + k) % 5}'))
            svg.text(x + 14, y + 5, label, 'mono', 15, MUTE)
        svg.text(gx + 10, 286, name, 'teko', 30, SIGNAL_DIM, ls=0.08)

    def ridge(x):
        return 312 - 10 * math.sin(x / 90) - 8 * math.sin(x / 37)
    svg.add(''.join(terrain(W, H, ridge, '#081420', '#1c3d53', step=40, seed=4, rough=0.45, contrast=0.6,
                            rim=SIGNAL_DIM, rim_width=10, glint='#5aa9cf', glint_share=0.06)))
    svg.save(_path(cfg, 'stack.svg'))


# ------------------------------------------------------------------ section icons

def icons(cfg):
    def icon(name, parts):
        svg = SVG(64, 64, '')
        svg.css.append(GLINT_CSS)
        svg.add(''.join(parts))
        svg.save(_path(cfg, f'h-{name}.svg'))

    c = 32
    pts = [(c, 3), (c + 9, c - 9), (61, c), (c + 9, c + 9), (c, 61), (c - 9, c + 9), (3, c), (c - 9, c - 9)]
    cols = ['#8fe0ff', '#3c97c2', '#6cc8ef', '#2a7aa3', '#4fb1dc', '#215f80', '#7ad6fb', '#2d84ad']
    star = [poly([pts[i], pts[(i + 1) % 8], (c, c)], cols[i], f'class="g g{i % 5 + 1}" style="--g:#d9f6ff"') for i in range(8)]
    icon('about', star + [f'<circle cx="{c}" cy="{c}" r="4.5" fill="{AMBER}"/>'])
    planet = [f'<ellipse cx="32" cy="34" rx="29" ry="8" fill="none" stroke="{AMBER}" stroke-width="2.4" opacity=".6" transform="rotate(-18 32 34)"/>']
    planet += sphere_facets(32, 32, 19, '#123a52', '#8fe0ff', seed=4, rings=2, glint='#ffffff', glint_share=0.2)
    planet.append(f'<path d="M3.5 41 A29 8 0 0 0 60.5 27" transform="rotate(-18 32 34)" fill="none" stroke="{AMBER}" stroke-width="2.6"/>')
    icon('build', planet)
    rng = np.random.default_rng(2)
    band = []
    for _ in range(40):
        t = rng.uniform(0, 1)
        band.append(f'<circle cx="{4 + 56 * t:.1f}" cy="{50 - 36 * t + rng.normal(0, 5):.1f}" r="{rng.uniform(1, 3):.1f}" '
                    f'fill="{mix(SIGNAL_DIM, "#e9f8ff", rng.random())}"/>')
    icon('sky', band + [f'<circle cx="54" cy="16" r="4" fill="{AMBER}"/>'])
    s = [(10, 44), (24, 16), (42, 30), (56, 10), (50, 54)]
    con = [f'<polyline points="{" ".join(f"{a},{b}" for a, b in s[:4])}" fill="none" stroke="{SIGNAL_DIM}" stroke-width="2"/>',
           f'<line x1="42" y1="30" x2="50" y2="54" stroke="{SIGNAL_DIM}" stroke-width="2"/>']
    con += [f'<circle cx="{a}" cy="{b}" r="{5.5 if i == 1 else 4}" fill="{AMBER if i == 1 else "#bfeeff"}"/>' for i, (a, b) in enumerate(s)]
    icon('stack', con)
    dome = [poly([(8, 58), (8, 40), (56, 40), (56, 58)], '#1f4a63'), poly([(8, 58), (8, 40), (24, 40), (24, 58)], '#2f6683')]

    def pt(la, lo):
        return (32 + 22 * math.cos(math.radians(la)) * math.sin(math.radians(lo)), 38 - 22 * math.sin(math.radians(la)))
    lats = [0, 30, 60, 90]
    for a in range(3):
        for o in range(6):
            lo0, lo1, la0, la1 = -90 + 30 * o, -60 + 30 * o, lats[a], lats[a + 1]
            b = 0.25 + 0.75 * max(0, -math.sin(math.radians((lo0 + lo1) / 2)) * 0.6 + math.sin(math.radians((la0 + la1) / 2)) * 0.5 + 0.3)
            col = mix('#16384d', '#9fdcf5', min(1, b))
            if la1 == 90:
                dome.append(poly([pt(la0, lo0), pt(la0, lo1), pt(90, 0)], col))
            else:
                dome.append(poly([pt(la0, lo0), pt(la0, lo1), pt(la1, lo1), pt(la1, lo0)], col))
    dome += [poly([(26, 38), (31, 38), (31, 17), (27, 19)], AMBER), poly([(14, 58), (14, 48), (20, 46), (20, 58)], AMBER)]
    icon('connect', dome)


# ------------------------------------------------------------------ buttons

def buttons(cfg):
    for b in cfg['buttons']:
        label, primary = b['label'], b.get('primary', False)
        W, H = int(measure(label, 'kanitm', 18) + 92), 52
        svg = SVG(W, H, b.get('alt', label))
        bg, fg = (AMBER, ON_ACCENT) if primary else ('#0d1c2a', INK)
        svg.defs.append(f'<clipPath id="b"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath>')
        svg.defs.append('<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                        '<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="{bg}" stroke="{"none" if primary else "#ffffff"}" '
                'stroke-opacity=".24" stroke-width="2"/>')
        k, dx, dy = 7, 26, 26
        dia = [(dx, dy - k), (dx + k, dy), (dx, dy + k), (dx - k, dy)]
        c1, c2 = ('#5a3a06', '#8a5a10') if primary else (SIGNAL, SIGNAL_DIM)
        svg.add(poly([dia[0], dia[1], (dx, dy)], c1) + poly([dia[1], dia[2], (dx, dy)], c2)
                + poly([dia[2], dia[3], (dx, dy)], c1) + poly([dia[3], dia[0], (dx, dy)], mix(c1, '#ffffff', 0.3)))
        svg.text(44, 32.5, label, 'kanitm', 18, fg)
        svg.text(W - 22, 32, '↗', 'monom', 16, fg, anchor='end')
        svg.add(f'<g clip-path="url(#b)"><rect class="sh" x="-80" y="0" width="60" height="{H}" fill="url(#sheen)" transform="skewX(-20)"/></g>')
        svg.css.append(f'.sh{{animation:sh 7s ease-in-out infinite}}@keyframes sh{{0%,70%{{transform:skewX(-20deg) translateX(0)}}'
                       f'90%,100%{{transform:skewX(-20deg) translateX({W + 160}px)}}}}')
        svg.save(_path(cfg, f'btn-{b["key"]}.svg'))


# ------------------------------------------------------------------ the end

def footer(cfg):
    W, H = 1200, 240
    svg = SVG(W, H, 'Clear skies. ' + cfg['footer']['line'], round_corners=15)
    svg.css += [TWINKLE_CSS, GLINT_CSS]
    rng = np.random.default_rng(31)
    svg.defs.append(f'<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID_DEEP}"/>'
                    '<stop offset=".7" stop-color="#132c3d"/><stop offset="1" stop-color="#3b3a3a"/></linearGradient>')
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#dawn)"/>')
    svg.defs.append('<filter id="sun" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="36"/></filter>')
    svg.add(f'<ellipse class="sun" cx="{W / 2}" cy="232" rx="380" ry="46" fill="{AMBER}" opacity=".28" filter="url(#sun)"/>')
    svg.css.append('.sun{animation:sun 9s ease-in-out infinite}@keyframes sun{50%{opacity:.4}}')
    svg.add(''.join(starfield(rng, W, H, 120, y_max=130, op_range=(0.1, 0.6))))

    def ridge(x):
        return 196 - 30 * math.exp(-((x - 1010) / 130) ** 2) - 8 * math.sin(x / 70) - 6 * math.sin(x / 23)
    observatory(svg, 1010, ridge(1010) + 2, s=0.62, slit=False)
    svg.add(''.join(terrain(W, H, ridge, '#060f17', '#203f55', step=34, seed=6, rough=0.45, contrast=0.6, rim='#c9894a', rim_width=10)))
    svg.text(W / 2, 84, 'CLEAR SKIES.', 'teko', 62, INK, anchor='middle', ls=0.04)
    svg.text(W / 2, 120, cfg['footer']['line'], 'kanitl', 19, MUTE, anchor='middle')
    svg.save(_path(cfg, 'footer.svg'))


STATIC = [hero, dome_bar, telescope, more_bar, stack, icons, buttons, theo_bar, theo_awake, footer]
