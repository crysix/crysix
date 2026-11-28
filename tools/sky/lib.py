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
"""Colours, fonts, the SVG document and the low-poly geometry every piece is drawn with."""
import base64
import io
import math
import os
from collections import defaultdict
from functools import lru_cache

import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from scipy.spatial import Delaunay
from shapely.geometry import Point, Polygon

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')


def oklch(L, C, h):
    """An OKLCH colour as sRGB hex, so the tokens of the website can be written as they are there."""
    hr = math.radians(h)
    a, b = C * math.cos(hr), C * math.sin(hr)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    def enc(x):
        x = max(0.0, min(1.0, x))
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055

    return '#%02x%02x%02x' % tuple(round(enc(v) * 255) for v in (r, g, bl))


# the tokens of milkycode.com
VOID = oklch(0.135, 0.024, 248)
VOID_DEEP = oklch(0.105, 0.020, 250)
PLATE = oklch(0.266, 0.055, 249)
INK = oklch(0.970, 0.008, 230)
MUTE = oklch(0.800, 0.020, 232)
FAINT = oklch(0.660, 0.024, 232)
SIGNAL = oklch(0.815, 0.130, 218)
SIGNAL_DIM = oklch(0.640, 0.115, 224)
AMBER = oklch(0.805, 0.155, 68)
AMBER_DIM = oklch(0.640, 0.130, 66)
ON_ACCENT = oklch(0.13, 0.02, 245)


def hex2rgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a, b = hex2rgb(c1), hex2rgb(c2)
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- fonts

FONTS = {
    'teko': ('Teko[wght].ttf', 600),
    'kanitl': ('Kanit-Light.ttf', None),
    'kanitm': ('Kanit-Medium.ttf', None),
    'mono': ('JetBrainsMono[wght].ttf', 400),
    'monom': ('JetBrainsMono[wght].ttf', 500),
}


@lru_cache(None)
def _font(key):
    path, wght = FONTS[key]
    f = TTFont(os.path.join(FONT_DIR, path), recalcTimestamp=False)
    if wght is not None and 'fvar' in f:
        f = instancer.instantiateVariableFont(f, {'wght': wght})
    buf = io.BytesIO()
    f.recalcTimestamp = False
    f.save(buf)
    return buf.getvalue()


@lru_cache(None)
def _metrics(key):
    f = TTFont(io.BytesIO(_font(key)), recalcTimestamp=False)
    return f.getBestCmap(), {g: m[0] for g, m in f['hmtx'].metrics.items()}, f['head'].unitsPerEm


def measure(text, key, size, ls=0.0):
    cmap, adv, upm = _metrics(key)
    w = sum(adv.get(cmap.get(ord(ch)), 0) for ch in text)
    return w / upm * size + ls * size * max(0, len(text) - 1)


def font_face(key, text):
    """The font as a woff2 subset of just the characters this file uses."""
    f = TTFont(io.BytesIO(_font(key)), recalcTimestamp=False)
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['kern', 'liga']
    opts.name_IDs = []
    opts.notdef_outline = True
    opts.hinting = False
    s = subset.Subsetter(opts)
    s.populate(text=''.join(sorted(set(text))) + ' ')
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = 'woff2'
    f.recalcTimestamp = False
    f.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2')}" % (key, data)


# ---------------------------------------------------------------- svg document

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


class SVG:
    """An SVG built from string parts. Its CSS stops every animation under prefers-reduced-motion."""

    def __init__(self, w, h, title, round_corners=0):
        self.w, self.h, self.title = w, h, title
        self.defs, self.parts, self.css = [], [], []
        self.used = defaultdict(str)
        self.round = round_corners

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, font, size, fill, anchor='start', ls=0.0, extra=''):
        self.used[font] += s
        lsa = f' letter-spacing="{ls * size:.2f}"' if ls else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{fill}" '
                 f'text-anchor="{anchor}"{lsa} {extra}>{esc(s)}</text>')

    def render(self):
        faces = ''.join(font_face(k, t) for k, t in sorted(self.used.items()))
        css = faces + ''.join(dict.fromkeys(self.css)) + \
            '@media (prefers-reduced-motion:reduce){*{animation:none!important}.rm-hide{display:none}}'
        body = ''.join(self.parts)
        defs = ''.join(self.defs)
        if self.round:
            defs += f'<clipPath id="rnd"><rect width="{self.w}" height="{self.h}" rx="{self.round}"/></clipPath>'
            body = f'<g clip-path="url(#rnd)">{body}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" role="img"><title>{esc(self.title)}</title>'
                f'<defs>{defs}</defs><style>{css}</style>{body}</svg>\n')

    def save(self, path):
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(self.render())


def poly(points, fill, extra=''):
    pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{fill}" stroke-width="0.6" stroke-linejoin="round" {extra}/>'


def norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _glint(rng, col, glint, share, amount=0.5):
    if glint and rng.random() < share:
        k = rng.integers(1, 6)
        return f'class="g g{k}" style="--g:{mix(col, glint, amount)}"'
    return ''


# ---------------------------------------------------------------- low-poly helpers

def facet_shape(points, dark, light, light_dir=(-0.55, -0.6, 0.6), density=900, rough=0.55, seed=1,
                glint=None, glint_share=0.0, contrast=1.0, mid=0.5):
    """Fill a polygon with shaded low-poly facets. density is the area (px^2) per interior point."""
    rng = np.random.default_rng(seed)
    shape = Polygon(points)
    minx, miny, maxx, maxy = shape.bounds
    pts = list(points)
    ring = list(points) + [points[0]]
    step = math.sqrt(density) * 1.1
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) // step)
        for i in range(1, n):
            t = i / n
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    inner = shape.buffer(-math.sqrt(density) * 0.3)
    n_in = int(shape.area / density)
    tries = 0
    while n_in > 0 and tries < n_in * 30:
        tries += 1
        p = (rng.uniform(minx, maxx), rng.uniform(miny, maxy))
        if inner.contains(Point(p)):
            pts.append(p)
            n_in -= 1
    P = np.array(pts)
    Z = rng.normal(0, rough * math.sqrt(density), len(P))
    L = norm(light_dir)
    out = []
    for s in Delaunay(P).simplices:
        if not shape.contains(Point(P[s].mean(axis=0))):
            continue
        a, b, d = (np.array([*P[i], Z[i]]) for i in s)
        n = np.cross(b - a, d - a)
        if n[2] < 0:
            n = -n
        bright = mid + (max(0.0, float(np.dot(norm(n), L))) - mid) * contrast
        col = mix(dark, light, bright)
        out.append(poly(P[s], col, _glint(rng, col, glint, glint_share, 0.55)))
    return out


def terrain(W, H, ridge, dark, light, step=46, seed=3, light_dir=(-0.4, -0.75, 0.5), rough=0.5,
            rim=None, rim_width=0.0, depth_dark=0.0, glint=None, glint_share=0.0, contrast=1.0, mid=0.5):
    """A low-poly ground below the curve y = ridge(x)."""
    rng = np.random.default_rng(seed)
    pts = []
    xs = np.arange(-40, W + 41, step * 0.62)
    for x in xs:
        xx = x + rng.uniform(-step * 0.18, step * 0.18)
        pts.append((xx, ridge(xx)))
    ymin = min(ridge(x) for x in xs)
    for y in np.arange(ymin + step * 0.5, H + step, step * 0.8):
        for x in np.arange(-40, W + 41, step):
            px = x + rng.uniform(-step * 0.42, step * 0.42) + (step / 2 if int(y / step) % 2 else 0)
            py = y + rng.uniform(-step * 0.32, step * 0.32)
            if py > ridge(px) + step * 0.3:
                pts.append((px, py))
    for x in np.arange(-40, W + 41, step):
        pts.append((x, H + 30))
    P = np.array(pts)
    Z = rng.normal(0, rough * step, len(P))
    L = norm(light_dir)
    out = []
    for s in Delaunay(P).simplices:
        c = P[s].mean(axis=0)
        top = ridge(c[0])
        if c[1] < top + 0.5:
            continue
        a, b, d = (np.array([*P[i], Z[i]]) for i in s)
        n = np.cross(b - a, d - a)
        if n[2] < 0:
            n = -n
        bright = mid + (max(0.0, float(np.dot(norm(n), L))) - mid) * contrast
        bright *= (1 - depth_dark * (c[1] - top) / max(1.0, H - top))
        col = mix(dark, light, bright)
        if rim and c[1] - top < rim_width:
            col = mix(col, rim, 0.35 * (1 - (c[1] - top) / rim_width))
        out.append(poly(P[s], col, _glint(rng, col, glint, glint_share)))
    return out


def sphere_facets(cx, cy, r, dark, light, seed=5, rings=3, light_dir=(-0.6, -0.65, 0.55), glint=None,
                  glint_share=0.0):
    """A low-poly sphere: planet, moon or the head of a star."""
    rng = np.random.default_rng(seed)
    pts = [(cx + rng.uniform(-r * 0.08, r * 0.08), cy + rng.uniform(-r * 0.08, r * 0.08))]
    for k in range(1, rings + 1):
        n = 6 * k + (2 if k == rings else 0)
        off = rng.uniform(0, 2 * math.pi)
        for i in range(n):
            ang = off + 2 * math.pi * i / n
            if k == rings:
                rr = r
            else:
                rr = r * k / rings * rng.uniform(0.88, 1.08)
                ang += rng.uniform(-0.18, 0.18)
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    P = np.array(pts)
    L = norm(light_dir)

    def z(p):
        dx, dy = (p[0] - cx) / r, (p[1] - cy) / r
        return math.sqrt(max(0.0, 1 - dx * dx - dy * dy)) * r

    out = []
    for s in Delaunay(P).simplices:
        a, b, d = (np.array([*P[i], z(P[i])]) for i in s)
        n = np.cross(b - a, d - a)
        if n[2] < 0:
            n = -n
        col = mix(dark, light, max(0.0, float(np.dot(norm(n), L))) ** 1.15)
        out.append(poly(P[s], col, _glint(rng, col, glint, glint_share, 0.55)))
    return out


GLINT_CSS = ('.g{animation:glint 7s ease-in-out infinite}'
             '.g1{animation-duration:5.4s;animation-delay:-1.2s}.g2{animation-duration:6.6s;animation-delay:-3.9s}'
             '.g3{animation-duration:8.2s;animation-delay:-2.4s}.g4{animation-duration:9.4s;animation-delay:-6.1s}'
             '.g5{animation-duration:7.2s;animation-delay:-4.7s}@keyframes glint{50%{fill:var(--g)}}')

TWINKLE_CSS = ('.tw{transform-box:fill-box;transform-origin:center;animation:tw 4s ease-in-out infinite}'
               '.tw1{animation-duration:3.1s;animation-delay:-.7s}.tw2{animation-duration:4.7s;animation-delay:-2.2s}'
               '.tw3{animation-duration:6.3s;animation-delay:-4.1s}.tw4{animation-duration:5.2s;animation-delay:-1.6s}'
               '@keyframes tw{50%{opacity:.25;transform:scale(.6)}}')


def starfield(rng, W, H, n, y_max=None, r_range=(0.35, 1.1), op_range=(0.25, 0.85), color='#dcecff'):
    y_max = H if y_max is None else y_max
    out = []
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, y_max)
        r = r_range[0] + (r_range[1] - r_range[0]) * rng.random() ** 2.2
        op = op_range[0] + (op_range[1] - op_range[0]) * rng.random()
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}"/>')
    return out


def bright_star(x, y, s, color='#eaf6ff', cls='tw'):
    """A four-pointed glint star with a faint halo."""
    k = s * 0.22
    pts = [(x, y - s), (x + k, y - k), (x + s, y), (x + k, y + k), (x, y + s), (x - k, y + k), (x - s, y), (x - k, y - k)]
    p = ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)
    return (f'<g class="{cls}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{s * 0.9:.1f}" fill="{SIGNAL}" opacity=".12"/>'
            f'<polygon points="{p}" fill="{color}"/></g>')


def milky_band(svg, rng, p0, p1, width, n_stars, glow_op=0.2, blur=26):
    """The Milky Way from p0 to p1: blurred glow, a warm core, dense small stars and a dust lane."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    length = np.linalg.norm(d)
    u = d / length
    nrm = np.array([-u[1], u[0]])
    ang = math.degrees(math.atan2(u[1], u[0]))
    svg.defs.append(f'<filter id="mwb" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{blur}"/></filter>')
    svg.defs.append(f'<filter id="mwd" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{blur * 0.4:.1f}"/></filter>')

    def ell(t, rx, ry, col, op, off=0.0, dang=0.0):
        c = p0 + d * t + nrm * width * off
        return (f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="{length * rx:.1f}" ry="{width * ry:.1f}" fill="{col}" '
                f'opacity="{op:.2f}" transform="rotate({ang + dang:.1f} {c[0]:.1f} {c[1]:.1f})"/>')

    svg.add('<g filter="url(#mwb)">' + ell(0.2, 0.22, 0.9, '#3f6f99', glow_op) + ell(0.45, 0.26, 1.1, '#4f86b3', glow_op * 1.2)
            + ell(0.7, 0.24, 0.95, '#3f6f99', glow_op) + ell(0.5, 0.12, 0.55, '#9fc4e6', glow_op * 0.9)
            + ell(0.38, 0.1, 0.5, '#c9b7e8', glow_op * 0.6) + '</g>')
    stars = []
    for _ in range(n_stars):
        t = rng.uniform(-0.05, 1.05)
        off = rng.normal(0, width * 0.42) * (0.6 + 0.4 * math.sin(t * math.pi))
        p = p0 + d * t + nrm * off
        r = 0.3 + 0.85 * rng.random() ** 3
        op = 0.25 + 0.7 * rng.random() * math.exp(-abs(off) / (width * 0.9))
        stars.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.2f}" fill="#e6f1ff" opacity="{op:.2f}"/>')
    svg.add(''.join(stars))
    svg.add('<g filter="url(#mwd)">' + ell(0.33, 0.16, 0.12, VOID_DEEP, 0.55, 0.12, 2) + ell(0.55, 0.14, 0.12, VOID_DEEP, 0.5, -0.05, 2)
            + ell(0.74, 0.1, 0.12, VOID_DEEP, 0.4, 0.1, 2) + '</g>')
