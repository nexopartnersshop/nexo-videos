"""Utilidades de ilustracion para la lamina en color: texturas CC0 en mosaico recortado,
imagenes de vegetacion renderizada, degradados, recortes y madera."""
import math, random, os, base64
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from shapely import affinity

DEFS = []
TEXDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texturas')
_img, _tex = set(), {}


def tex(name, v, size, rot=0, ext='jpg'):
    """Textura real (Poly Haven, CC0). size = lado del mosaico en mm reales.
    Devuelve un marcador que path() convierte en mosaico de <use> recortado a la pieza
    (no se usa <pattern>: Chromium lo rasteriza a pagina completa al exportar PDF)."""
    if name not in _img:
        mime = 'jpeg' if ext == 'jpg' else 'png'
        b = base64.b64encode(open(os.path.join(TEXDIR, f'{name}.{ext}'), 'rb').read()).decode()
        DEFS.append(f'<image id="img_{name}" width="1" height="1" preserveAspectRatio="none" href="data:image/{mime};base64,{b}"/>')
        _img.add(name)
    return f'TEX|{name}|{size}|{rot}'


def tiles(v, geom, marker, op=1.0):
    _, name, size, rot = marker.split('|')
    size, rot = float(size), float(rot)
    cid = clip(v, geom)
    x0, y0, x1, y1 = geom.bounds
    w = size * v.s
    out = [f'<g clip-path="url(#{cid})"' + (f' opacity="{op}"' if op < 1 else '') + '>']
    gx = x0
    while gx < x1:
        gy = y0
        while gy < y1:
            px, py = v.p(gx, gy + size)
            r = f' rotate({rot:.0f},{w / 2:.3f},{w / 2:.3f})' if rot else ''
            out.append(f'<use href="#img_{name}" transform="translate({px:.3f},{py:.3f}){r} scale({w:.3f})"/>')
            gy += size
        gx += size
    out.append('</g>')
    return ''.join(out)

VEGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vegetacion')
_png = {}


def png(v, name, x, y, w, rot=0, op=1.0, ax=.5, ay=.5, flip=False):
    """Inserta un PNG real (vegetacion Poly Haven CC0 renderizada en ortogonal).
    (x, y) en mm del modelo; w = ancho real en mm; (ax, ay) = punto de anclaje en fraccion de la imagen
    (0,0 = arriba-izquierda). La imagen se define una vez y se reutiliza con <use>."""
    if name not in _png:
        from PIL import Image
        fn = os.path.join(VEGDIR, f'{name}.png')
        iw, ih = Image.open(fn).size
        b = base64.b64encode(open(fn, 'rb').read()).decode()
        DEFS.append(f'<image id="veg_{name}" width="1" height="1" preserveAspectRatio="none" href="data:image/png;base64,{b}"/>')
        _png[name] = ih / iw
    W_ = w * v.s
    H_ = W_ * _png[name]
    px, py = v.p(x, y)
    fl = ' scale(-1,1)' if flip else ''
    return (f'<use href="#veg_{name}" opacity="{op:.2f}" transform="translate({px:.3f},{py:.3f}) rotate({rot:.1f}){fl} '
            f'translate({-ax * W_:.3f},{-ay * H_:.3f}) scale({W_:.3f},{H_:.3f})"/>')

_n = [0]


def uid(p):
    _n[0] += 1
    return f'{p}{_n[0]}'


def f2(v):
    return f'{v:.2f}'


def pd(v, geom):
    parts = []
    for g in getattr(geom, 'geoms', [geom]):
        if g.is_empty or g.geom_type != 'Polygon':
            continue
        for ring in [g.exterior] + list(g.interiors):
            pts = [v.p(x, y) for x, y in ring.coords]
            parts.append('M' + ' L'.join(f'{f2(x)},{f2(y)}' for x, y in pts) + 'Z')
    return ' '.join(parts)


def path(v, geom, fill, op=1.0, stroke='none', sw=0.0, extra=''):
    d = pd(v, geom)
    if not d:
        return ''
    if fill.startswith('TEX|'):
        t = tiles(v, geom, fill, op)
        return t + (path(v, geom, 'none', stroke=stroke, sw=sw) if stroke != 'none' else '')
    o = f' fill-opacity="{op}"' if op < 1 else ''
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != 'none' else ''
    return f'<path d="{d}" fill="{fill}"{o}{s} fill-rule="evenodd" {extra}/>'


def poly_d(v, pts, close=False):
    pp = [v.p(x, y) for x, y in pts]
    return 'M' + ' L'.join(f'{f2(x)},{f2(y)}' for x, y in pp) + (' Z' if close else '')


def circ(v, c, r, fill, op=1.0, extra=''):
    x, y = v.p(*c)
    o = f' fill-opacity="{op:.2f}"' if op < 1 else ''
    return f'<circle cx="{f2(x)}" cy="{f2(y)}" r="{r * v.s:.3f}" fill="{fill}"{o} {extra}/>'


def lin(stops, x1=0, y1=0, x2=1, y2=0):
    i = uid('lg')
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a < 1 else '') + '/>'
                 for o, c, a in [(s + (1,))[:3] for s in stops])
    DEFS.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
    return f'url(#{i})'


def rad(stops, cx=.5, cy=.5, r=.5, fx=None, fy=None):
    i = uid('rg')
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a < 1 else '') + '/>'
                 for o, c, a in [(s + (1,))[:3] for s in stops])
    fxy = f' fx="{fx}" fy="{fy}"' if fx is not None else ''
    DEFS.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{fxy}>{st}</radialGradient>')
    return f'url(#{i})'


def clip(v, geom):
    i = uid('cp')
    DEFS.append(f'<clipPath id="{i}"><path d="{pd(v, geom)}" fill-rule="evenodd"/></clipPath>')
    return i


def jitter(hexc, rng, amt=6):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    d = rng.uniform(-amt, amt)
    c = [max(0, min(255, int(x + d + rng.uniform(-1.5, 1.5)))) for x in (r, g, b)]
    return '#%02X%02X%02X' % tuple(c)


# ----------------------------------------------------------------- materiales
def wood(v, geom, light, dark, grain, axis='y', spacing=45, rng=None, outline=0.25, ink='#262523', op=1.0, tx=None, tsize=1200):
    """Madera: degradado + vetas onduladas recortadas a la pieza."""
    rng = rng or random.Random(1)
    cid = clip(v, geom)
    x0, y0, x1, y1 = geom.bounds
    gr = lin([(0, light), (0.55, dark if False else light), (1, dark)], 0, 0, 1, 1)
    out = [f'<g clip-path="url(#{cid})"' + (f' opacity="{op}"' if op < 1 else '') + '>', path(v, geom, gr)]
    if tx:
        out.append(path(v, geom, tex(tx, v, tsize, 0 if axis == 'y' else 90)))
        out.append(path(v, geom, lin([(0, '#FFF4DC', .22), (.5, '#FFF4DC', 0), (1, '#2A1A0C', .22)], 0, 0, 1, 1)))
        out.append('</g>')
        if outline:
            out.append(path(v, geom, 'none', stroke=ink, sw=outline))
        return ''.join(out)
    a0, a1, b0, b1 = (x0, x1, y0, y1) if axis == 'y' else (y0, y1, x0, x1)
    u = a0 + rng.uniform(0, spacing)
    ds = []
    while u < a1:
        amp, per, ph = spacing * rng.uniform(.12, .35), rng.uniform(600, 1800), rng.uniform(0, 6.3)
        n = max(8, int((b1 - b0) / 60))
        pts = []
        for i in range(n + 1):
            t = b0 + (b1 - b0) * i / n
            w = u + amp * math.sin(2 * math.pi * t / per + ph) + amp * .3 * math.sin(2 * math.pi * t / (per * .37))
            pts.append((w, t) if axis == 'y' else (t, w))
        sw = rng.uniform(.04, .11)
        opg = rng.uniform(.18, .45)
        ds.append(f'<path d="{poly_d(v, pts)}" fill="none" stroke="{grain}" stroke-width="{sw:.3f}" stroke-opacity="{opg:.2f}"/>')
        u += spacing * rng.uniform(.55, 1.45)
    out += ds
    if rng.random() < .5 and (a1 - a0) > 250:  # nudo
        kx, ky = rng.uniform(x0 + 80, x1 - 80), rng.uniform(y0 + 150, y1 - 150)
        cx, cy = v.p(kx, ky)
        rx, ry = (1.2, .45) if axis == 'y' else (.45, 1.2)
        rx, ry = (ry, rx)
        out.append(f'<ellipse cx="{f2(cx)}" cy="{f2(cy)}" rx="{ry * .7:.2f}" ry="{rx * .7:.2f}" fill="none" stroke="{grain}" stroke-width=".06" stroke-opacity=".45"/>')
    out.append('</g>')
    if outline:
        out.append(path(v, geom, 'none', stroke=ink, sw=outline))
    return ''.join(out)


