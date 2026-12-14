"""Capa de ilustracion (render vectorial) para la lamina en color de Patio de Barrio.

Agrega sobre la geometria tecnica: pavimentos con piezas y variacion de tono, sombras
arrojadas (sol desde arriba-izquierda), vetas de madera, tapiz, piedra, acero,
jardineras y arbol conservado con vegetacion real (Poly Haven CC0, renders ortogonales en fuente/vegetacion).
Lineas, cotas y textos siguen vectoriales; texturas y vegetacion son imagenes CC0 embebidas.
"""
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


def speckle_pattern(colors, size=1.6, n=9, seed=3, rmin=.03, rmax=.09, bg=None):
    rng = random.Random(seed)
    i = uid('pt')
    els = f'<rect width="{size}" height="{size}" fill="{bg}"/>' if bg else ''
    for _ in range(n):
        els += (f'<circle cx="{rng.uniform(0, size):.3f}" cy="{rng.uniform(0, size):.3f}" '
                f'r="{rng.uniform(rmin, rmax):.3f}" fill="{rng.choice(colors)}" fill-opacity="{rng.uniform(.4, .9):.2f}"/>')
    DEFS.append(f'<pattern id="{i}" patternUnits="userSpaceOnUse" width="{size}" height="{size}">{els}</pattern>')
    return f'url(#{i})'


# ------------------------------------------------------------------ vegetacion
LEAF = {
    'green': [('#A9C27A', '#6E9148', '#35532A'), ('#9DB86A', '#5F8440', '#2F4A26'), ('#B5C985', '#7A9A50', '#3C5A2E')],
    'olive': [('#B7C2A0', '#8C9A78', '#55634A'), ('#C4CCB0', '#97A383', '#5E6B52')],
    'dark':  [('#7FA068', '#4D6E3C', '#243A1F'), ('#8DAA70', '#567A42', '#2A4223')],
    'lime':  [('#C9D98E', '#94B158', '#4E6B30')],
}
_leaf_cache = {}


def leaf_grad(kind, i, cx=.36, cy=.32):
    key = (kind, i % len(LEAF[kind]), cx, cy)
    if key not in _leaf_cache:
        a, b, c = LEAF[kind][i % len(LEAF[kind])]
        _leaf_cache[key] = rad([(0, a), (.55, b), (1, c)], cx=cx, cy=cy, r=.72, fx=cx - .06, fy=cy - .06)
    return _leaf_cache[key]


def blobpts(x, y, r, rng, n=22, rough=.16):
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + rough * (.55 * math.sin(5 * a + ph[0]) + .3 * math.sin(9 * a + ph[1]) + .25 * math.sin(13 * a + ph[2]))
        k += rough * .6 * (rng.random() - .5)
        pts.append((x + r * k * math.cos(a), y + r * k * math.sin(a)))
    return pts


def lobe(v, x, y, r, rng, cols, light):
    """Grupo de follaje: sombra propia desplazada + cara iluminada de borde irregular."""
    hi, mid, dk = cols
    lx, ly = light
    sh = blobpts(x - lx * r * .12, y - ly * r * .12, r, rng)
    face = blobpts(x + lx * r * .05, y + ly * r * .05, r * .86, rng)
    hl = blobpts(x + lx * r * .3, y + ly * r * .3, r * .42, rng, 14, .25)
    return (f'<path d="{poly_d(v, sh, True)}" fill="{dk}"/>'
            f'<path d="{poly_d(v, face, True)}" fill="{mid}"/>'
            f'<path d="{poly_d(v, hl, True)}" fill="{hi}" fill-opacity=".55"/>')


def leafdot(v, x, y, r, col, op, rng):
    a = rng.uniform(0, math.pi)
    cx, cy = v.p(x, y)
    rr = r * v.s
    return (f'<ellipse cx="{f2(cx)}" cy="{f2(cy)}" rx="{rr:.3f}" ry="{rr * .55:.3f}" fill="{col}" fill-opacity="{op:.2f}" '
            f'transform="rotate({math.degrees(a):.0f} {f2(cx)} {f2(cy)})"/>')


def canopy(v, cx, cy, R, rng, kind='green', n=30, specks=16, ell=(1, 1), light=(-1, 1), flower=None,
           lobes=(0.2, 0.34), spread=.72, branches=None):
    """Copa: grupos de follaje sombreados + textura de hojas. Devuelve (svg, silueta shapely)."""
    rx, ry = ell
    cl = []
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.uniform(0, 1)) * spread
        cr = R * rng.uniform(*lobes)
        cl.append((cx + R * rx * rr * math.cos(a), cy + R * ry * rr * math.sin(a), cr))
    blob = unary_union([Point(x, y).buffer(r, 20) for x, y, r in cl])
    out = [path(v, blob, LEAF[kind][0][2])]
    lx, ly = light
    # primero los grupos alejados de la luz, al final los iluminados (efecto de volumen)
    cl.sort(key=lambda c: (c[0] - cx) * lx + (c[1] - cy) * ly)
    leaf_cols = {'green': ['#C3D48F', '#8FAE5B', '#6B8D45', '#4B6B35', '#A7C072'],
                 'olive': ['#D2D8BF', '#A8B293', '#86937A', '#6A7860'],
                 'dark': ['#9DB984', '#6C8F54', '#4A6A3A', '#33502A'],
                 'lime': ['#DCE7A3', '#B3C978', '#8AA552', '#6E8A3F']}[kind]
    cut = int(len(cl) * .55)
    for i, (x, y, r) in enumerate(cl):
        if branches and i == cut:
            out.append(branches)
        out.append(lobe(v, x, y, r, rng, LEAF[kind][i % len(LEAF[kind])], light))
        for _ in range(specks):
            a = rng.uniform(0, 2 * math.pi)
            d = r * math.sqrt(rng.uniform(0, 1)) * .9
            px, py = x + d * math.cos(a), y + d * math.sin(a)
            lit = ((px - x) * lx + (py - y) * ly) / (r + 1e-6)
            col = leaf_cols[0 if lit > .35 else (1 if lit > -.1 else (2 if lit > -.5 else 3))]
            if rng.random() < .25:
                col = rng.choice(leaf_cols)
            out.append(leafdot(v, px, py, r * rng.uniform(.05, .12), col, rng.uniform(.5, .95), rng))
        if flower:
            for _ in range(int(specks * .6)):
                a = rng.uniform(0, 2 * math.pi)
                d = r * math.sqrt(rng.uniform(0, 1)) * .85
                out.append(circ(v, (x + d * math.cos(a), y + d * math.sin(a)), r * rng.uniform(.04, .08),
                                rng.choice(flower), rng.uniform(.7, 1)))
    # volumen global: luz arriba-izquierda, sombra propia abajo-derecha
    out.append(path(v, blob, rad([(0, '#FFF7D6', .28), (.45, '#FFF7D6', 0), (.8, '#10200C', .18), (1, '#10200C', .38)],
                                 cx=.38, cy=.36, r=.75, fx=.3, fy=.28)))
    out.append(path(v, blob, 'none', stroke='#22341B', sw=.12, extra='stroke-opacity=".55"'))
    return ''.join(out), blob


def grass(v, cx, cy, R, rng, col='#7C9450', n=22):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.2, .2)
        L = R * rng.uniform(.6, 1)
        bend = rng.uniform(-.5, .5)
        pts = [(cx, cy), (cx + L * .5 * math.cos(a + bend * .3), cy + L * .5 * math.sin(a + bend * .3)),
               (cx + L * math.cos(a + bend), cy + L * math.sin(a + bend))]
        c = jitter(col, rng, 14)
        out.append(f'<path d="{poly_d(v, pts)}" fill="none" stroke="{c}" stroke-width="{rng.uniform(.12, .22):.2f}" stroke-linecap="round"/>')
    out.append(circ(v, (cx, cy), R * .18, '#5D7440'))
    return ''.join(out)


# =============================================================== PLANTA
def build(G):
    add = G['add']
    PLAN, SEC = G['PLAN'], G['SEC']
    T, W, L = G['T'], G['W'], G['L']
    rng = random.Random(7)
    v = PLAN
    raw = lambda layer, svg, view=v: add(view, 'raw', layer, None, svg=svg)

    J1, J3, J4 = Polygon(G['J1']), Polygon(G['J3']), Polygon(G['J4'])
    planters = unary_union([J1, J3, J4])
    XCB, XAIS, XBAR, X_LEDGE, X_BODY = G['XCB'], G['XAIS'], G['XBAR'], G['X_LEDGE'], G['X_BODY']
    Y0, Y1, YL1 = G['Y_BAR0'], G['Y_BAR1'], G['Y_LAV1']
    TABX, Y_AP1 = G['TABX'], G['Y_AP1']
    staff = unary_union([box(XCB, Y0, XAIS, Y1), box(T, Y1, TABX[0], Y_AP1 - 100)])
    interior = unary_union([box(T, T, W - T, L - T), box(G['VANO'][0], 0, G['VANO'][1], T)])
    public = interior.difference(planters).difference(staff)

    # ---- pavimentos: baldosa 60x60 publico, 30x30 personal
    out = []
    joint = '#BFAE8E'
    jts, sjts = [], []
    for x in range(0, W, 600):
        for y in range(0, L, 600):
            c = box(x + T % 600, y + T % 600, x + T % 600 + 600, y + T % 600 + 600)
            g = c.intersection(public)
            if not g.is_empty:
                out.append(path(v, g, jitter('#E8DAC0', rng, 5)))
                jts.append(g)
    sj = '#B8C1B8'
    for x in range(T, W, 300):
        for y in range(T, L, 300):
            g = box(x, y, x + 300, y + 300).intersection(staff)
            if not g.is_empty:
                out.append(path(v, g, jitter('#D5DCD4', rng, 4)))
                sjts.append(g)
    out.append(path(v, public, tex('piedra_publico', v, 1200), .62))
    out.append(path(v, staff, tex('baldosa_personal', v, 900), .7))
    out.append(''.join(path(v, g, 'none', stroke=joint, sw=.1) for g in jts))
    out.append(''.join(path(v, g, 'none', stroke=sj, sw=.08) for g in sjts))
    # franja: muy sutil
    out.append(path(v, box(G['XFR0'], 0, G['XFR1'], G['FR_Y1']), '#163A2C', op=.045))
    # luz rasante: veladura cálida desde arriba-izquierda
    out.append(path(v, interior, lin([(0, '#FFF6DF', .35), (.6, '#FFF6DF', 0), (1, '#3B2E1E', .06)], 0, 0, 1, 1)))
    raw('R-SUELO', ''.join(out))

    # ---- sombras arrojadas (sol arriba-izquierda): desplazamiento k*h hacia abajo-derecha
    K = 0.30
    def sweep(geom, h):
        dx, dy = K * h, -K * h
        parts = [geom, affinity.translate(geom, dx, dy)]
        for g in getattr(geom, 'geoms', [geom]):
            cs = list(g.exterior.coords)
            for a, b in zip(cs, cs[1:]):
                parts.append(Polygon([a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]).buffer(0))
        return unary_union(parts)

    obst = G['obst']
    low, high = [], []
    for name, gm in obst.items():
        h = (900 if name in ('contrabarra',) else 1100 if name == 'barra' else 750 if name.startswith('M')
             else 850 if name.startswith('silla') else 900 if name == 'banqueta' else 450 if name.startswith('J')
             else 2000 if 'hoja abierta P1' in name else None)
        if h:
            low.append(sweep(gm, h))
        elif name.startswith('pilar'):
            high.append(sweep(gm, 2600))
    for pw in (G['P1'], G['P2'], G['P3']):
        high.append(sweep(Polygon(pw), 3400))
    high.append(sweep(box(TABX[0], Y1, TABX[1], Y_AP1), 2400))
    high.append(sweep(box(T, Y_AP1 - 100, TABX[1], Y_AP1), 2400))
    high.append(sweep(box(T, 9200, 2100, 9600), 2000))
    # pergola: viga y costaneras
    px0, py0, px1, py1 = G['PERG']
    perg = [box(5050, py0, 5150, py1)] + [box(px0, y - 30, px1, y + 30) for y in G['JOISTS']]
    for pg in perg:
        high.append(affinity.translate(pg, K * 3000, -K * 3000))
    # arbol: jacaranda real (modelo 3D Poly Haven CC0, vista superior ortogonal)
    tx, ty = G['TREE']
    TREE_W = 5000
    floor = interior
    H = unary_union(high).intersection(floor)
    Lw = unary_union(low).intersection(floor).difference(H)
    sh = '#3A2C1C'
    raw('R-SOMBRAS', path(v, Lw.buffer(40), sh, .07) + path(v, Lw, sh, .17))
    raw('R-SOMBRAS-ALTAS', path(v, H.buffer(60), sh, .06) + path(v, H, sh, .18))
    cid0 = clip(v, floor)
    raw('R-SOMBRAS-ALTAS', f'<g clip-path="url(#{cid0})">' +
        png(v, 'jacaranda_planta_sombra', tx + K * 4200, ty - K * 4200, TREE_W, op=.55) + '</g>')

    # ---- jardineras: borde de hormigón + tierra/mulch + plantas
    curb = '#CFC8BA'
    out = []
    for pj in (J1, J3, J4):
        out.append(path(v, pj, curb) + path(v, pj, tex('hormigon', v, 1000)))
        soil = pj.buffer(-110, join_style=2)
        out.append(path(v, soil, tex('mulch', v, 700)) + path(v, soil, rad([(0, '#000', 0), (1, '#2A1E12', .35)], r=.75)))
        out.append(path(v, soil, 'none', stroke='#6E6658', sw=.12) + path(v, pj, 'none', stroke='#262523', sw=.25))
    # plantas reales (modelos Poly Haven CC0 renderizados en planta): (x, y, ancho mm, imagen)
    shrubs = [
        (650, 650, 800, 'shrub_03_top_0'), (1300, 520, 560, 'shrub_01_top_0'), (1350, 1350, 760, 'fern_02_top_0'),
        (600, 1500, 620, 'shrub_01_top_8'), (1050, 1000, 420, 'shrub_02_top_1'),
        (5900, 480, 520, 'shrub_01_top_1'), (6600, 500, 560, 'shrub_03_top_1'), (7350, 480, 520, 'shrub_01_top_7'),
        (700, 10350, 860, 'fern_02_top_1'), (1500, 10900, 700, 'shrub_03_top_0'), (2500, 10250, 600, 'shrub_01_top_6'),
        (900, 11350, 620, 'shrub_01_top_0'), (2200, 11400, 720, 'shrub_03_top_1'), (3100, 11450, 560, 'shrub_02_top_3'),
        (5850, 11500, 560, 'shrub_01_top_8'), (6600, 11500, 640, 'fern_02_top_0'), (7400, 11480, 520, 'shrub_03_top_3'),
        (5000, 10050, 520, 'shrub_01_top_1'), (1900, 10200, 420, 'shrub_02_top_0'), (4950, 11550, 420, 'shrub_02_top_1'),
        (1750, 11650, 380, 'shrub_01_top_5'), (7700, 11300, 380, 'shrub_02_top_3'), (300, 1100, 380, 'shrub_01_top_4'),
        (1600, 300, 380, 'shrub_01_top_2'),
    ]
    srng = random.Random(33)
    cidj = clip(v, planters.buffer(-60, join_style=2))
    pl = []
    for x, y, w, nm in shrubs:
        r_ = srng.uniform(0, 360)
        pl.append(png(v, nm + '_sombra', x + K * 600, y - K * 600, w, r_, .7))
        pl.append(png(v, nm, x, y, w, r_))
    out.append(f'<g clip-path="url(#{cidj})">' + ''.join(pl) + '</g>')
    raw('R-JARDIN', ''.join(out))

    # ---- maderas, tapiz, piedra y acero
    out = []
    wr = random.Random(5)
    walnut = ('#B07C50', '#8A5A35', '#5E3A1F')
    oak = ('#E2C497', '#CDA674', '#9C7448')
    out.append(wood(v, box(T, Y0, XCB, Y1), *walnut, 'y', 40, wr, tx='nogal'))               # contrabarra
    out.append(wood(v, box(XAIS, Y0, X_LEDGE, Y1), *walnut, 'y', 38, wr, tx='nogal'))        # cubierta trabajo
    stone = box(X_LEDGE, Y0, XBAR, Y1)
    out.append(path(v, stone, tex('piedra_cubierta', v, 700)) +
               path(v, stone, lin([(0, '#FFFFFF', .25), (1, '#000000', .08)], 0, 0, 1, 1)) +
               path(v, stone, 'none', stroke='#262523', sw=.25))
    out.append(f'<path d="{poly_d(v, [(X_BODY, Y0), (X_BODY, Y1)])}" stroke="#8C8272" stroke-width=".12" stroke-dasharray=".9 .6"/>')
    steel = lin([(0, '#E7EBE9'), (.5, '#B9C0BC'), (1, '#DDE2DF')], 0, 0, 1, 1)
    out.append(path(v, box(T, Y1, XCB, YL1), steel, stroke='#262523', sw=.25))
    out.append(path(v, box(2100, 8000, TABX[0], 9200), steel, stroke='#262523', sw=.25))
    out.append(wood(v, box(T, 9200, 2100, 9600), '#D2B184', '#B48D5E', '#7E5A36', 'x', 60, wr, tx='roble'))
    out.append(f'<path d="{poly_d(v, [(T, 9400), (2100, 9400)])}" stroke="#6E5235" stroke-width=".1"/>')
    for i, ty in enumerate(G['TABLES']):
        tb = Polygon(G['rrect'](G['TX0'], ty, G['TX1'], ty + 1200, 20))
        out.append(wood(v, tb, *oak, 'y', 55, wr, tx='roble'))
    # sillas verde bosque
    seat_g = rad([(0, '#3F7A5E'), (.6, '#235640'), (1, '#143326')], cx=.35, cy=.35, r=.8)
    for name, gm in obst.items():
        if name.startswith('silla'):
            x0, y0, x1, y1 = gm.bounds
            seat = Polygon(G['rrect'](x0 + 50, y0, x1, y1, 45))
            back = Polygon(G['rrect'](x0, y0 + 15, x0 + 70, y1 - 15, 25))
            out.append(path(v, seat, tex('verde_silla', v, 900)) + path(v, seat, seat_g, .45, stroke='#0E2219', sw=.25))
            out.append(path(v, seat.buffer(-50), 'none', stroke='#5E9478', sw=.08, extra='stroke-opacity=".6"'))
            out.append(path(v, back, '#123024', stroke='#0E2219', sw=.25))
    # banqueta tapizada
    bx0, bxr, bxw, by0, by1 = G['BQ']
    cush = [by0] + G['PIL_Y'][1:-1] + [by1]
    for a, b in zip(cush, cush[1:]):
        c_ = Polygon(G['rrect'](bx0 + 10, a + 15, bxr - 5, b - 15, 60))
        out.append(path(v, c_, tex('tapiz_terracota', v, 600)) + path(v, c_, lin([(0, '#FFE2D0', .25), (.5, '#FFE2D0', 0), (1, '#3A1408', .3)], 0, 0, 1, 0), stroke='#5E2A1A', sw=.2))
        for yy in range(int(a) + 300, int(b) - 150, 300):  # capitoné
            out.append(circ(v, ((bx0 + bxr) / 2, yy), 18, '#7E3A26', .8))
        rb = Polygon(G['rrect'](bxr, a + 15, bxw - 10, b - 15, 30))
        out.append(path(v, rb, tex('tapiz_terracota', v, 600)) + path(v, rb, '#3A1408', .35, stroke='#5E2A1A', sw=.2))
    raw('R-MADERA', ''.join(out))

    # ---- pergola real (vista superior, levemente translúcida)
    out = []
    pwood = lin([(0, '#B98A5A'), (1, '#8A5E37')], 0, 0, 0, 1)
    for y in G['JOISTS']:
        out.append(path(v, box(px0, y - 30, px1, y + 30), tex('madera_pergola', v, 1500, 90), stroke='#4E3420', sw=.08))
    out.append(path(v, box(5050, py0, 5150, py1), tex('madera_pergola', v, 1500), stroke='#3E2814', sw=.12))
    out.append(path(v, box(7700, py0, px1, py1), '#7A4E2D', stroke='#3E2814', sw=.1))
    raw('R-PERGOLA', ''.join(out))

    # ---- arbol conservado (copa recortada al recinto)
    cid = clip(v, box(0, 0, W, L))
    raw('R-ARBOL', f'<g clip-path="url(#{cid})">' + png(v, 'jacaranda_planta', *G['TREE'], TREE_W, op=.55) + '</g>')

    build_section(G, add)


# =============================================================== CORTE
def build_section(G, add):
    s = G['SEC']
    raw = lambda layer, svg: add(s, 'raw', layer, None, svg=svg)
    T, W = G['T'], G['W']
    rng = random.Random(11)
    out = []
    # cielo y muro de fondo en elevacion
    out.append(path(s, box(0, 0, W, 5300), lin([(0, '#F5F1E7', 0), (1, '#CFDFDF', .75)], 0, 0, 0, 1)))
    back = box(T, 0, W - T, 3400)
    out.append(path(s, back, tex('estuco', s, 2000)) + path(s, back, lin([(0, '#FFFFFF', .2), (1, '#5A4A30', .12)], 0, 0, 0, 1)))
    out.append(path(s, box(T, 3330, W - T, 3400), '#CDBFA5', stroke='#8C8170', sw=.1))     # albardilla
    out.append(path(s, box(T, 3260, W - T, 3330), '#3A2C1C', .08))
    # jardinera del fondo y arbustos en elevacion
    # jacaranda y plantas del fondo en elevacion (modelos Poly Haven CC0, vista lateral ortogonal).
    # El arbol va opaco pero aclarado hacia el tono del muro (perspectiva aerea): se lee detras sin transparencias.
    out.append(png(s, 'jacaranda_alzado_fondo', 4000, 300, 5200, ax=.53, ay=1))
    for x, w, nm in ((650, 900, 'fern_02_side_0'), (1450, 600, 'shrub_01_side_1'), (2300, 760, 'shrub_02_side_0'),
                     (5150, 560, 'shrub_01_side_8'), (5900, 860, 'fern_02_side_1'), (6750, 640, 'shrub_02_side_1'),
                     (7450, 560, 'shrub_01_side_7')):
        out.append(png(s, nm, x, 450, w, op=.8, ay=1))
    # bandejon / jardinera del fondo en elevacion: hormigon visto con huella de encofrado de tablas
    # (Poly Haven wood_textured_concrete, CC0). Se vela hacia el fondo para leerse detras del plano de corte.
    for a, b in ((T, 5400), (5400, W - T)):
        jb = box(a, 0, b, 450)
        out.append(path(s, jb, '#CFC7B8') + path(s, jb, tex('hormigon_encofrado', s, 1200, 90)))
        out.append(path(s, jb, lin([(0, '#FFFFFF', .10), (1, '#3A2C1C', .18)], 0, 0, 0, 1)))
        out.append(path(s, jb, '#F5F1E7', .10))                                  # velo de fondo (atras del corte)
        out.append(path(s, box(a, 420, b, 450), '#B7AE9E', .9))                  # canto superior
        out.append(path(s, box(a, 400, b, 420), '#3A2C1C', .10))                 # sombra bajo canto
        out.append(path(s, jb, 'none', stroke='#6E6658', sw=.12))
        for yt in (150, 300):                                                     # tablas del encofrado (15 cm)
            out.append(f'<path d="{poly_d(s, [(a, yt), (b, yt)])}" stroke="#5E574B" stroke-width=".05" stroke-opacity=".55"/>')
        for xj in range(int(a) + 1200, int(b) - 200, 1200):                      # juntas de hormigonado
            out.append(f'<path d="{poly_d(s, [(xj, 0), (xj, 450)])}" stroke="#6E6658" stroke-width=".06" stroke-opacity=".6"/>')
    raw('R-S-CIELO', ''.join(out))

    # suelo: tierra y pavimento
    out = [path(s, box(T, -400, W - T, -120), tex('tierra', s, 1000))]
    raw('R-S-SUELO', ''.join(out))

    # sombras de contacto
    out = []
    for x0, x1 in ((T, 820), (1780, 2620), (5830, 6380), (6330, 7170), (7180, W - T), (5000, 5200)):
        g = rad([(0, '#2A2014', .45), (1, '#2A2014', 0)], r=.5)
        cx, cy = s.p((x0 + x1) / 2, 0)
        out.append(f'<ellipse cx="{f2(cx)}" cy="{f2(cy)}" rx="{(x1 - x0) * s.s * .62:.2f}" ry="0.9" fill="{g}"/>')
    raw('R-S-SOMBRA', ''.join(out))

    # materiales de piezas cortadas
    out = []
    wr = random.Random(9)
    walnut = ('#B07C50', '#8A5A35', '#5E3A1F')
    XCB, XAIS, XBAR, X_LEDGE, X_BODY = G['XCB'], G['XAIS'], G['XBAR'], G['X_LEDGE'], G['X_BODY']
    cb_ = Polygon([(T, 0), (700, 0), (700, 100), (760, 100), (760, 860), (XCB, 860), (XCB, 900), (T, 900)])
    out.append(wood(s, cb_, *walnut, 'x', 70, wr, outline=.35, tx='nogal'))
    bar = Polygon([(1850, 0), (X_BODY, 0), (X_BODY, 1060), (2350, 1060), (2350, 900), (XAIS, 900), (XAIS, 100), (1850, 100)])
    out.append(wood(s, bar, *walnut, 'y', 45, wr, outline=.35, tx='nogal'))
    led = box(X_LEDGE, 1060, XBAR, 1100)
    out.append(path(s, led, tex('piedra_cubierta', s, 700), stroke='#262523', sw=.35))
    out.append(path(s, box(XAIS, 860, 2350, 900), '#E9E1D2', stroke='#262523', sw=.2))
    for hs in (1480, 1880):
        out.append(wood(s, box(T, hs, 500, hs + 30), '#D2B184', '#B48D5E', '#7E5A36', 'x', 30, wr, outline=.25))
        for k_, (bx_, h_, c_) in enumerate(((240, 230, '#3E5A44'), (300, 280, '#7A3A26'), (360, 200, '#C9A15A'), (420, 250, '#2E4636'))):
            out.append(path(s, box(bx_, hs + 30, bx_ + 45, hs + 30 + h_), c_, .9, stroke='#262523', sw=.06))
    xb, CH_D = G['CH_USE'], G['CH_D']
    out.append(path(s, Polygon([(xb + 40, 430), (xb + CH_D, 430), (xb + CH_D, 460), (xb + 40, 460)]), '#235640', stroke='#0E2219', sw=.3))
    out.append(path(s, Polygon([(xb + 10, 430), (xb + 50, 430), (xb + 20, 860), (xb - 20, 860)]), '#1A4434', stroke='#0E2219', sw=.3))
    TX0, TX1 = G['TX0'], G['TX1']
    out.append(wood(s, box(TX0, 720, TX1, 750), '#E2C497', '#CDA674', '#9C7448', 'x', 15, wr, outline=.35, tx='roble'))
    bx0, bxr, bxw = G['BQ'][:3]
    out.append(wood(s, Polygon([(bx0 + 50, 0), (bxw, 0), (bxw, 380), (bx0, 380), (bx0, 100), (bx0 + 50, 100)]),
                    *walnut, 'x', 60, wr, outline=.3, tx='nogal'))
    out.append(path(s, Polygon([(bx0, 380), (bxr, 380), (bxr, 450), (bx0, 450)]).buffer(15, join_style=1),
                    tex('tapiz_terracota', s, 600), stroke='#5E2A1A', sw=.3))
    out.append(path(s, Polygon([(bxr, 450), (bxr + 50, 900), (bxw, 900), (bxw, 380), (bxr, 380)]),
                    tex('tapiz_terracota', s, 600), stroke='#5E2A1A', sw=.3))
    raw('R-S-MAT', ''.join(out))
