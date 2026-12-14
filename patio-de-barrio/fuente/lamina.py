#!/usr/bin/env python3
"""Patio de Barrio (bar en Copiapo) - lamina A-01 de anteproyecto conceptual.

Genera, desde una unica geometria en milimetros:
  * SVG editable A3 (420 x 297 mm, capas por tipo de linea)
  * DXF en escala real 1:1 (mm) con planta y corte A-A
  * control.txt con las verificaciones geometricas
Uso: python3 lamina.py <carpeta_salida>
"""
import math, os, sys
from shapely.geometry import Polygon, LineString, box, Point
import ezdxf
from ezdxf.enums import TextEntityAlignment

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
COLOR = len(sys.argv) > 2 and sys.argv[2] == 'color'
# Paleta de materiales (version ilustrada). (relleno, opacidad)
PAL = {
    'floor':   ('#E9DDC6', 1), 'staff':  ('#D9E0D9', 1), 'franja': ('#163A2C', 0.07),
    'wall':    ('#2E3430', 1), 'part':   ('#4A524C', 1),
    'walnut':  ('#9C6841', 1), 'walnut_d': ('#7A4E2D', 1), 'stone':  ('#E3DACA', 1),
    'oak':     ('#D7B588', 1), 'chair':  ('#1F4A38', 1), 'chair_b': ('#163A2C', 1),
    'banq':    ('#C46A4A', 1), 'banq_b': ('#9E4E36', 1),
    'soil':    ('#B39A78', 1), 'plant':  ('#7E9A5F', 1), 'plant_c': ('#4F6B3F', 1),
    'canopy':  ('#5E7F4F', 0.14), 'trunk':  ('#8A6447', 1),
    'steel':   ('#C4CAC6', 1), 'steel_d': ('#9FA7A2', 1), 'door':  ('#A9B6AE', 1),
    'pilar':   ('#5A3B24', 1), 'shelf':  ('#BE9B70', 1), 'slab':   ('#B3A894', 1),
    'sky':     ('#DCE7E6', 0.55), 'person': ('#141413', 1), 'ledger': ('#7A4E2D', 1),
}
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ estilo
BG, GREEN, INK, INK2 = '#F5F1E7', '#163A2C', '#262523', '#4A4844'
HATCH, POCHE, FURN = '#B9B3A6', '#34322F', '#E3DDCF'
FONT = "Jost, 'Century Gothic', sans-serif"

ST = {  # stroke width en mm de lamina
    'wall':   dict(sw=0.50, s=INK, f=POCHE),
    'part':   dict(sw=0.35, s=INK, f=POCHE),
    'med':    dict(sw=0.25, s=INK, f=BG),
    'med_nf': dict(sw=0.25, s=INK, f='none'),
    'leaf':   dict(sw=0.30, s=INK, f=BG),
    'fine':   dict(sw=0.13, s=INK2, f='none'),
    'fine_bg':dict(sw=0.13, s=INK2, f=BG),
    'swing':  dict(sw=0.10, s=INK2, f='none'),
    'hatch':  dict(sw=0.06, s=HATCH, f='none'),
    'hidden': dict(sw=0.13, s=INK2, f='none', d='0.9 0.6'),
    'proj':   dict(sw=0.18, s=INK2, f='none', d='2 1'),
    'proj_f': dict(sw=0.09, s=INK2, f='none', d='1.2 0.9'),
    'axis':   dict(sw=0.15, s=INK2, f='none', d='5 0.8 0.6 0.8'),
    'canopy': dict(sw=0.12, s='#77736A', f='none', d='2.4 0.7 0.5 0.7'),
    'dim':    dict(sw=0.10, s=INK, f='none'),
    'cutln':  dict(sw=0.12, s=INK, f='none', d='5 0.8 0.6 0.8'),
    'cutend': dict(sw=0.60, s=INK, f='none'),
    'planter':dict(sw=0.25, s=INK, f='url(#soil)'),
    'fcut':   dict(sw=0.35, s=INK, f=FURN),
    'seen':   dict(sw=0.15, s=INK2, f='none'),
    'seen_bg':dict(sw=0.15, s=INK2, f=BG),
    'ground': dict(sw=0.08, s=INK2, f='none'),
    'slab':   dict(sw=0.35, s=INK, f='#8D897F'),
    'person': dict(sw=0.0, s='none', f='#262523'),
    'frame':  dict(sw=0.35, s=INK, f='none'),
    'rule':   dict(sw=0.15, s=INK, f='none'),
    'rule_g': dict(sw=0.30, s=GREEN, f='none'),
    'gfill':  dict(sw=0.0, s='none', f=GREEN),
    'trunk':  dict(sw=0.35, s=INK, f=BG),
    'fill_only': dict(sw=0, s='none', f='none'),
    # diagrama
    'd_wall': dict(sw=0.25, s=INK, f='#6E6A62'),
    'd_obj':  dict(sw=0.08, s='#8A867D', f='#E4DFD3'),
    'd_pub':  dict(sw=0.45, s=INK, f='none'),
    'd_srv':  dict(sw=0.45, s=GREEN, f='none', d='1.4 0.7'),
    'd_rep':  dict(sw=0.70, s=GREEN, f='none', d='0.1 0.9', cap='round'),
    'd_ret':  dict(sw=0.30, s=INK, f='none', d='2 0.6 0.4 0.6'),
    'd_share':dict(sw=0.0, s='none', f='url(#share)'),
    'arrow_k':dict(sw=0, s='none', f=INK),
    'arrow_g':dict(sw=0, s='none', f=GREEN),
}

LAYER_ORDER = [
    'A-PAVIMENTO', 'R-SUELO', 'R-SOMBRAS', 'A-JARDINERA', 'R-JARDIN', 'A-VEGETACION', 'A-MOBILIARIO',
    'A-BARRA', 'R-MADERA', 'A-EQUIPOS', 'R-SOMBRAS-ALTAS',
    'A-MURO', 'A-TABIQUE', 'A-PILAR', 'A-PUERTA', 'A-PERGOLA-PROY', 'R-PERGOLA', 'R-ARBOL', 'A-COPA',
    'A-FRANJA', 'A-CORTE', 'A-COTAS', 'A-TEXTO',
    'R-S-CIELO', 'R-S-SUELO', 'S-TERRENO', 'S-VISTA', 'S-COPA', 'R-S-SOMBRA', 'S-PERSONAS', 'S-CORTADO',
    'R-S-MAT', 'S-MURO', 'S-COTAS', 'S-TEXTO',
    'D-DIAGRAMA', 'D-FLUJOS', 'D-TEXTO', 'L-MARCO', 'L-TEXTO']


class View:
    def __init__(self, ox, oy, s, flip=True, dxf=None):
        self.ox, self.oy, self.s, self.flip, self.dxf = ox, oy, s, flip, dxf

    def p(self, x, y):
        return (self.ox + x * self.s, self.oy - y * self.s if self.flip else self.oy + y * self.s)

    @property
    def k(self):  # unidades de modelo por mm de lamina
        return 1.0 / self.s


PLAN = View(35, 264, 1 / 50, dxf=(0, 0))
SEC = View(232, 121, 1 / 50, dxf=(12000, 0))
DIA = View(224, 222, 1 / 200)
SHEET = View(0, 0, 1, flip=False)

items = []


def add(view, kind, layer, style, **kw):
    items.append(dict(view=view, kind=kind, layer=layer, style=style, **kw))


def poly(v, layer, style, pts, closed=True, m=None):
    add(v, 'poly', layer, style, pts=list(pts), closed=closed, m=m)


def line(v, layer, style, a, b):
    poly(v, layer, style, [a, b], closed=False)


def rect(v, layer, style, x0, y0, x1, y1, r=0, m=None):
    poly(v, layer, style, rrect(x0, y0, x1, y1, r), m=m)


def rrect(x0, y0, x1, y1, r=0, n=4):
    if r <= 0:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle(v, layer, style, c, r, m=None):
    add(v, 'circle', layer, style, c=c, r=r, m=m)


def arc(v, layer, style, c, r, a0, a1):
    add(v, 'arc', layer, style, c=c, r=r, a0=a0, a1=a1)


def text(v, layer, p, s, size=2.0, anchor='middle', rot=0, weight=400, color=INK, halo=True,
         valign='base', ls=0):
    add(v, 'text', layer, None, p=p, s=s, size=size, anchor=anchor, rot=rot, weight=weight,
        color=color, halo=halo, valign=valign, ls=ls)


def fmt(mm):
    return f'{mm / 1000:.2f}'.replace('.', ',')


def tw(s, size):  # ancho estimado de texto en mm de lamina (Jost)
    return 0.53 * size * len(s)


checks = []  # (ok, descripcion)


def check(ok, msg):
    checks.append((bool(ok), msg))


# --------------------------------------------------------------- cotas
def chain(v, layer, axis, pos, at, side=1, ext=None, size=1.7, overshoot=1.2, total=None, tlayer=None):
    """Cadena de cotas. axis 'x' (horizontal) o 'y' (vertical). side: lado del texto (+1 = +modelo)."""
    k = v.k
    tl = tlayer or layer
    pos = list(pos)
    segs = [b - a for a, b in zip(pos, pos[1:])]
    if total is not None:
        check(sum(segs) == total, f'Cadena {axis}@{at}: parciales {"+".join(fmt(s) for s in segs)} = {fmt(sum(segs))} (general {fmt(total)})')
    def P(u, w):
        return (u, w) if axis == 'x' else (w, u)
    line(v, layer, 'dim', P(pos[0] - 1.2 * k, at), P(pos[-1] + 1.2 * k, at))
    t = 0.75 * k
    for i, u in enumerate(pos):
        if axis == 'x':
            line(v, layer, 'dim', (u - t, at - t), (u + t, at + t))
        else:
            line(v, layer, 'dim', (at - t, u - t), (at + t, u + t))
        e = ext[i] if isinstance(ext, (list, tuple)) else ext
        if e is not None:
            sgn = 1 if at > e else -1
            line(v, layer, 'dim', P(u, e + sgn * 0.8 * k), P(u, at + sgn * overshoot * k))
    for i, (a, b) in enumerate(zip(pos, pos[1:])):
        s = fmt(b - a)
        m, sd = (a + b) / 2, side
        if (b - a) / k < tw(s, size) + 0.8:
            if i == 0:
                m = a - (tw(s, size) / 2 + 1.6) * k
            elif i == len(pos) - 2:
                m = b + (tw(s, size) / 2 + 1.6) * k
            else:
                sd = -side
        cap = 0.70 * size
        off = (0.6 if sd > 0 else 0.6 + cap) * k
        w = at + off if sd > 0 else at - off
        if axis == 'x':
            text(v, tl, (m, w), s, size=size)
        else:
            # texto girado 90: su "arriba" apunta a -x
            w = at - 0.6 * k if sd < 0 else at + (0.6 + cap) * k
            text(v, tl, (w, m), s, size=size, rot=90)
    return segs


# ===================================================================
#  GEOMETRIA DE PROYECTO (mm). Origen: esquina exterior frente-izquierda.
#  +x hacia la derecha, +y hacia el fondo.
# ===================================================================
W, L, T = 8000, 12000, 200
VANO = (2800, 5200)                 # acceso
XCB, XAIS, XBAR, XATN, XFR0, XFR1 = 800, 1800, 2600, 3200, 3200, 4800
X_LEDGE = 2250                      # inicio cubierta de atencion
X_BODY = 2500                       # cara del cuerpo de barra (bajo voladizo)
Y_BAR0, Y_BAR1 = 2000, 6800
Y_LAV1 = 7800
TABX = (2500, 2600)                 # tabique apoyo
Y_P2 = (6900, 7800)                 # paso de personal
Y_AP1 = 9700                        # cara posterior tabique apoyo
Y_P3 = (7900, 8800)                 # cocina
Y_P4 = (9800, 10700)                # SS.HH.
TABLES = [2000, 3800, 5600, 7400]   # y inicio de mesas 0,80 x 1,20
TX0, TX1 = 6350, 7150
BQ = (7200, 7650, 7800, 1800, 8800) # banqueta: frente, respaldo, muro, y0, y1
CH_D, CH_W = 500, 450
CH_USE = 5850                       # respaldo silla en uso
CH_OUT = 5550                       # respaldo silla retirada
PIL_X = (5000, 5200)
PIL_Y = [1700, 3500, 5300, 7100, 8900]
PERG = (4900, 1600, 7800, 9000)
TREE = (4000, 10750)
Y_CUT = 4200
FR_Y1 = 9700                        # franja termina en jardinera del arbol

obst = {}  # obstaculos fisicos en planta (para controles)

# ---------------------------------------------------------------- planta
v = PLAN
# pavimento 0,60 x 0,60
if COLOR:
    rect(v, 'A-PAVIMENTO', 'fill_only', T, T, W - T, L - T, m='floor')
    rect(v, 'A-PAVIMENTO', 'fill_only', VANO[0], 0, VANO[1], T, m='floor')
    rect(v, 'A-PAVIMENTO', 'fill_only', XCB, Y_BAR0, XAIS, Y_BAR1, m='staff')
    rect(v, 'A-PAVIMENTO', 'fill_only', T, Y_BAR1, TABX[0], Y_AP1 - 100, m='staff')
    rect(v, 'A-PAVIMENTO', 'fill_only', XFR0, 0, XFR1, FR_Y1, m='franja')
for x in range(T + 600, W - T, 600):
    line(v, 'A-PAVIMENTO', 'hatch', (x, T), (x, L - T))
for y in range(T + 600, L - T, 600):
    line(v, 'A-PAVIMENTO', 'hatch', (T, y), (W - T, y))
for x in (VANO[0] + 600 * i for i in range(1, 4)):
    line(v, 'A-PAVIMENTO', 'hatch', (x, 0), (x, T))

# jardineras
J1 = [(T, T), (XAIS, T), (XAIS, Y_BAR0), (T, Y_BAR0)]
J3 = [(5400, T), (W - T, T), (W - T, 800), (5400, 800)]
J4 = [(T, Y_AP1), (5400, Y_AP1), (5400, 11200), (W - T, 11200), (W - T, L - T), (T, L - T)]
for name, pj, inner in (('J1', J1, [(XAIS - 100, T), (XAIS - 100, Y_BAR0 - 100), (T, Y_BAR0 - 100)]),
                        ('J3', J3, [(5500, T), (5500, 700), (W - T, 700)]),
                        ('J4', J4, [(T, Y_AP1 + 150), (5250, Y_AP1 + 150), (5250, 11350), (W - T, 11350)])):
    poly(v, 'A-JARDINERA', 'planter', pj, m='soil')
    poly(v, 'A-JARDINERA', 'fine', inner, closed=False)
    obst[name] = Polygon(pj)
for c, r in [((700, 700), 320), ((1300, 1500), 240), ((550, 1600), 180), ((1350, 600), 220),
             ((6000, 500), 220), ((6700, 480), 200), ((7350, 500), 230),
             ((900, 10400), 330), ((1700, 11100), 300), ((2600, 10500), 260), ((5900, 11500), 230),
             ((6750, 11500), 200), ((7450, 11500), 220), ((1000, 11350), 220)]:
    circle(v, 'A-VEGETACION', 'fine_bg', c, r, m='plant')
    circle(v, 'A-VEGETACION', 'fine', c, r * 0.35, m='plant_c')

# barra y contrabarra
rect(v, 'A-BARRA', 'med', T, Y_BAR0, XCB, Y_BAR1, m='walnut')                 # contrabarra
rect(v, 'A-BARRA', 'med', T, Y_BAR1, XCB, Y_LAV1, m='steel')                 # meson de lavado
rect(v, 'A-BARRA', 'med', XAIS, Y_BAR0, X_BODY, Y_BAR1, m='walnut')           # cuerpo barra
rect(v, 'A-BARRA', 'med', X_LEDGE, Y_BAR0, XBAR, Y_BAR1, m='stone')          # cubierta de atencion
line(v, 'A-BARRA', 'hidden', (X_BODY, Y_BAR0), (X_BODY, Y_BAR1))  # cara cuerpo bajo voladizo
obst['barra'] = box(XAIS, Y_BAR0, XBAR, Y_BAR1)
obst['contrabarra'] = box(T, Y_BAR0, XCB, Y_LAV1)
# equipos
rect(v, 'A-EQUIPOS', 'fine_bg', 1900, 2330, 2150, 2620, 30, m='steel_d')       # caja
rect(v, 'A-EQUIPOS', 'fine_bg', 1880, 4300, 2190, 4700, 40, m='steel')       # bacha barra
rect(v, 'A-EQUIPOS', 'fine', 1930, 4350, 2140, 4650, 30)
circle(v, 'A-EQUIPOS', 'fine', (2035, 4500), 25)
rect(v, 'A-EQUIPOS', 'fine_bg', 270, 4250, 720, 4950, 30, m='steel_d')         # cafetera
rect(v, 'A-EQUIPOS', 'fine_bg', 270, 6900, 730, 7300, 40, m='steel_d')         # bacha lavado
rect(v, 'A-EQUIPOS', 'fine', 320, 6950, 680, 7250, 30)
circle(v, 'A-EQUIPOS', 'fine', (500, 7100), 25)
rect(v, 'A-EQUIPOS', 'hidden', 240, 7340, 770, 7770)              # lavavajillas bajo cubierta
for i, (y, lab) in enumerate(((2475, 'caja'), (4500, 'bebidas'), (6200, 'entrega'))):
    circle(v, 'A-EQUIPOS', 'hidden', (1300, y), 300)
    text(v, 'A-TEXTO', (1300, y), f'PT{i + 1}', size=1.6, valign='mid')
    text(v, 'A-TEXTO', ((X_LEDGE + XBAR) / 2, y), lab, size=1.5, rot=90, valign='mid', color=INK2)

# apoyo
rect(v, 'A-MOBILIARIO', 'med', 2100, 8000, TABX[0], 9200, m='steel')         # meson retiro de vajilla
rect(v, 'A-MOBILIARIO', 'med', T, 9200, 2100, 9600, m='shelf')               # estanteria
line(v, 'A-MOBILIARIO', 'fine', (T, 9400), (2100, 9400))
obst['apoyo'] = box(T, Y_BAR1, TABX[1], Y_AP1)

# comedor
for i, ty in enumerate(TABLES):
    rect(v, 'A-MOBILIARIO', 'med', TX0, ty, TX1, ty + 1200, 20, m='oak')
    text(v, 'A-TEXTO', ((TX0 + TX1) / 2, ty + 600), f'M{i + 1}', size=2.0, valign='mid', weight=500)
    obst[f'M{i+1}'] = box(TX0, ty, TX1, ty + 1200)


def chair(xb, yc, tag):
    rect(v, 'A-MOBILIARIO', 'med', xb + 50, yc - CH_W / 2, xb + CH_D, yc + CH_W / 2, 45, m='chair')
    rect(v, 'A-MOBILIARIO', 'med', xb, yc - CH_W / 2 + 15, xb + 70, yc + CH_W / 2 - 15, 25, m='chair_b')
    obst[tag] = box(xb, yc - CH_W / 2, xb + CH_D, yc + CH_W / 2)


RETIRED = ('M3', 1)
for i, ty in enumerate(TABLES):
    for j, off in enumerate((300, 900)):
        xb = CH_OUT if (f'M{i+1}', j + 1) == RETIRED else CH_USE
        chair(xb, ty + off, f'silla M{i+1}-{j+1}' + (' (retirada)' if xb == CH_OUT else ''))
bx0, bxr, bxw, by0, by1 = BQ
rect(v, 'A-MOBILIARIO', 'med', bx0, by0, bxw, by1, m='banq')
rect(v, 'A-MOBILIARIO', 'med', bxr, by0, bxw, by1, m='banq_b')
line(v, 'A-MOBILIARIO', 'med', (bxr, by0), (bxr, by1))
for y in PIL_Y[1:-1]:
    line(v, 'A-MOBILIARIO', 'fine', (bx0, y), (bxr, y))
obst['banqueta'] = box(bx0, by0, bxw, by1)

# pergola (proyeccion)
px0, py0, px1, py1 = PERG
rect(v, 'A-PERGOLA-PROY', 'proj', px0, py0, px1, py1)
for x in (5050, 5150):
    line(v, 'A-PERGOLA-PROY', 'proj', (x, py0), (x, py1))
JOISTS = [1650 + i * (8950 - 1650) / 12 for i in range(13)]
for y in JOISTS:
    line(v, 'A-PERGOLA-PROY', 'proj_f', (px0, y), (px1, y))
line(v, 'A-PERGOLA-PROY', 'proj_f', (7700, py0), (7700, py1))

# muros (poche) -- tres paños separados por vanos
P1 = [(VANO[0], 0), (VANO[0], T), (T, T), (T, Y_P3[0]), (0, Y_P3[0]), (0, 0)]
P2 = [(0, Y_P3[1]), (T, Y_P3[1]), (T, L - T), (W - T, L - T), (W - T, Y_P4[1]), (W, Y_P4[1]), (W, L), (0, L)]
P3 = [(W, Y_P4[0]), (W - T, Y_P4[0]), (W - T, T), (VANO[1], T), (VANO[1], 0), (W, 0)]
for pw in (P1, P2, P3):
    poly(v, 'A-MURO', 'wall', pw, m='wall')
# tabiques apoyo (e = 0,10)
rect(v, 'A-TABIQUE', 'part', TABX[0], Y_BAR1, TABX[1], Y_P2[0], m='part')
poly(v, 'A-TABIQUE', 'part', [(TABX[0], Y_P2[1]), (TABX[1], Y_P2[1]), (TABX[1], Y_AP1), (T, Y_AP1),
                              (T, Y_AP1 - 100), (TABX[0], Y_AP1 - 100)], m='part')
# pilares 0,20 x 0,20
for y in PIL_Y:
    rect(v, 'A-PILAR', 'part', PIL_X[0], y - 100, PIL_X[1], y + 100, m='pilar')
    obst[f'pilar y={fmt(y)}'] = box(PIL_X[0], y - 100, PIL_X[1], y + 100)

# puertas (hojas abiertas + abatimiento)
line(v, 'A-PUERTA', 'fine', (VANO[0], 0), (VANO[1], 0))
line(v, 'A-PUERTA', 'fine', (VANO[0], T), (VANO[1], T))
doors = {
    'P1 hoja izq.': ((VANO[0], T, VANO[0] + 40, T + 1200), ((VANO[0], T), 1200, 0, 90)),
    'P1 hoja der.': ((VANO[1] - 40, T, VANO[1], T + 1200), ((VANO[1], T), 1200, 90, 180)),
    'P2 personal': ((1600, Y_P2[1] - 40, TABX[0], Y_P2[1]), ((TABX[0], Y_P2[1]), 900, 180, 270)),
    'P3 cocina': ((T, Y_P3[1] - 40, T + 900, Y_P3[1]), ((T, Y_P3[1]), 900, 270, 360)),
    'P4 SS.HH.': ((W - T - 900, Y_P4[1] - 40, W - T, Y_P4[1]), ((W - T, Y_P4[1]), 900, 180, 270)),
}
for name, (lr, (c, r, a0, a1)) in doors.items():
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', c, r, a0, a1)
    obst['hoja abierta ' + name] = box(*lr)

# arbol
CAN_R = 2400
cloud = []
for i in range(72):
    a = 2 * math.pi * i / 72
    rr = CAN_R * (1 + 0.035 * math.sin(9 * a) + 0.02 * math.sin(5 * a + 1))
    cloud.append((TREE[0] + rr * math.cos(a), TREE[1] + rr * math.sin(a)))
cl = LineString(cloud + [cloud[0]]).intersection(box(0, 0, W, L))
for g in getattr(cl, 'geoms', [cl]):
    poly(v, 'A-COPA', 'canopy', list(g.coords), closed=False)
if COLOR:
    cp = Polygon(cloud).intersection(box(0, 0, W, L))
    poly(v, 'A-COPA', 'fill_only', list(cp.exterior.coords), m='canopy')
circle(v, 'A-VEGETACION', 'trunk', TREE, 200, m='trunk')
circle(v, 'A-VEGETACION', 'fine', TREE, 120)

# franja libre (criterio)
for x in (XFR0, XFR1):
    line(v, 'A-FRANJA', 'axis', (x, 0), (x, FR_Y1))

# linea de corte A-A
k = v.k
line(v, 'A-CORTE', 'cutln', (-17 * k + 7 * k, Y_CUT), (W + 12 * k, Y_CUT))
for xa, xb_ in ((-24 * k, -17.5 * k), (W + 12 * k, W + 18.5 * k)):
    line(v, 'A-CORTE', 'cutend', (xa, Y_CUT), (xb_, Y_CUT))
    xm = (xa + xb_) / 2
    poly(v, 'A-CORTE', 'arrow_k', [(xm - 1.3 * k, Y_CUT + 0.5 * k), (xm + 1.3 * k, Y_CUT + 0.5 * k), (xm, Y_CUT + 3.0 * k)])
    text(v, 'A-CORTE', (xm, Y_CUT - 3.4 * k), 'A', size=3.0, weight=600, color=GREEN, halo=False)

# ---- cotas de planta
chain(v, 'A-COTAS', 'x', [0, VANO[0], VANO[1], W], -7 * k, ext=0, total=W)
chain(v, 'A-COTAS', 'x', [0, W], -14 * k, ext=None, total=W)
line(v, 'A-COTAS', 'dim', (0, -0.8 * k), (0, -15.2 * k)); line(v, 'A-COTAS', 'dim', (W, -0.8 * k), (W, -15.2 * k))
chain(v, 'A-COTAS', 'y', [0, T, Y_BAR0, Y_BAR1, Y_AP1, L - T, L], -7 * k, side=-1, ext=0, total=L)
chain(v, 'A-COTAS', 'y', [0, L], -14 * k, side=-1, total=L)
line(v, 'A-COTAS', 'dim', (-0.8 * k, 0), (-15.2 * k, 0)); line(v, 'A-COTAS', 'dim', (-0.8 * k, L), (-15.2 * k, L))
ry = [0, T] + sum(([t, t + 1200] for t in TABLES), []) + [L - T, L]
chain(v, 'A-COTAS', 'y', ry, W + 7 * k, side=1, ext=W, total=L)
# cadena funcional interior (caras terminadas)
Y_CH = 5160
fx = [T, XCB, XAIS, XBAR, XATN, XFR1, CH_OUT, TX0, TX1, W - T]
segs = chain(v, 'A-COTAS', 'x', fx, Y_CH, side=-1, total=W - 2 * T)
line(v, 'A-COTAS', 'dim', (CH_OUT, Y_CH - 0.8 * k), (CH_OUT, 5600 + 75 + 0.6 * k * 0))
line(v, 'A-COTAS', 'dim', (TX0, Y_CH + 0.8 * k), (TX0, 5600 - 0.8 * k))
# paso libre portón y pilar-franja
chain(v, 'A-COTAS', 'x', [VANO[0] + 40, VANO[1] - 40], 1000, side=1, size=1.6)
chain(v, 'A-COTAS', 'x', [XFR1, PIL_X[0]], PIL_Y[1], side=1, size=1.5)

# ---- rotulos de planta
def lab(p, s, size=1.9, rot=0, weight=500, **kw):
    text(v, 'A-TEXTO', p, s, size=size, rot=rot, weight=weight, valign='mid', **kw)

lab((500, 3300), 'CONTRABARRA', rot=90)
lab((495, 4600), 'café', size=1.5, rot=90, weight=400)
lab((500, 7560), 'LV', size=1.5, weight=400)
lab((1300, 3480), 'PASO DE TRABAJO', rot=90)
lab((2025, 3400), 'BARRA', rot=90)
lab((2900, 3300), 'ATENCIÓN', rot=90, size=1.7)
lab((4000, 7300), 'FRANJA LIBRE 1,60 · CRITERIO DE DISEÑO', rot=90, size=1.9)
lab((1450, 8560), 'APOYO', size=2.1, weight=600)
lab((1450, 8300), 'reposición · retiro', size=1.5, weight=400)
lab((2300, 8600), 'retiro de vajilla', size=1.4, rot=90, weight=400)
lab((1150, 9400), 'estantería', size=1.4, weight=400)
lab((900, 1100), 'JARDINERA', size=1.6, weight=400)
lab((6600, 450), 'JARDINERA', size=1.6, weight=400)
lab((1700, 10450), 'JARDINERA', size=1.6, weight=400)
lab((4000, 11330), 'ÁRBOL CONSERVADO', size=2.0, weight=600)
lab((4000, 11100), 'a cielo abierto', size=1.6, weight=400)
lab((6300, 10200), 'PATIO POSTERIOR', size=1.7)
lab((6300, 9980), 'a cielo abierto', size=1.5, weight=400)
lab((4000, 1600), 'P1 · ACCESO · portón 2 hojas × 1,20', size=1.6)
lab((2150, 7480), 'P2', size=1.5)
lab((480, 8420), 'P3', size=1.5)
lab((7450, 10350), 'P4', size=1.5)
lab((5320, 2620), 'COMEDOR BAJO PÉRGOLA', rot=90, size=1.7)
lab((5320, 6200), 'silla retirada', rot=90, size=1.5, weight=400)
lab((7425, 6200), 'BANQUETA', rot=90, size=1.7)
lab((6350, 9200), 'PÉRGOLA PROYECTADA · h 2,60–3,05', size=1.5, weight=400)
lab((-3.3 * k, 8350), 'COCINA / BODEGA · fuera de esta lámina', rot=90, size=1.5, weight=400, halo=False)
lab((W + 3.6 * k, 10250), 'SS.HH. · fuera de esta lámina', rot=90, size=1.5, weight=400, halo=False)

# ===================================================================
#  CORTE A-A  (coordenadas x, h). Mira hacia el fondo (+y).
# ===================================================================
s = SEC
k = s.k
# terreno y losa
gl = []
for i in range(-20, 80):
    x0 = i * 150
    gl.append(LineString([(x0, -400), (x0 + 280, -120)]))
for g in gl:
    c = g.intersection(box(T, -400, W - T, -120))
    if not c.is_empty and c.geom_type == 'LineString':
        line(s, 'S-TERRENO', 'ground', *list(c.coords))
rect(s, 'S-CORTADO', 'slab', T, -120, W - T, 0, m='slab')
# muros medianeros
for x0 in (0, W - T):
    rect(s, 'S-MURO', 'wall', x0, -400, x0 + T, 3400, m='wall')
# en vista: tabique apoyo, jardinera, arbol, pilar, costanera
H_TAB = 2400
rect(s, 'S-VISTA', 'seen', TABX[0], 1100, TABX[1], H_TAB)
line(s, 'S-VISTA', 'seen', (T, H_TAB), (TABX[0], H_TAB))
for a_, b_ in ((TABX[1], PIL_X[0]), (PIL_X[1], 5400)):
    line(s, 'S-VISTA', 'seen', (a_, 450), (b_, 450))
line(s, 'S-VISTA', 'seen', (5400, 0), (5400, 450))
canopy = []
for i in range(90):
    a = 2 * math.pi * i / 90
    rx, ry = 2500 * (1 + 0.04 * math.sin(11 * a)), 1150 * (1 + 0.05 * math.sin(7 * a + .5))
    canopy.append((4000 + rx * math.cos(a), 3750 + ry * math.sin(a)))
poly(s, 'S-COPA', 'canopy', canopy, m='canopy')
poly(s, 'S-COPA', 'seen_bg', [(3820, 450), (3850, 2300), (3400, 3000), (3470, 3040), (3900, 2500),
                              (3960, 3200), (4040, 3200), (4100, 2500), (4600, 3000), (4660, 2950),
                              (4150, 2300), (4180, 450)], m='trunk')
rect(s, 'S-VISTA', 'seen_bg', PIL_X[0], 0, PIL_X[1], 2600, m='pilar')       # pilar en y=5,30
rect(s, 'S-VISTA', 'seen_bg', PERG[0], 2850, W - T, 3050, m='walnut')  # costanera en vista
# personas de escala: siluetas de personas reales vectorizadas (fuente/personas, ver vectorizar.py)
import json as _json
SIL = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'personas', 'siluetas.json')))
def person(nombre, xc, flip=False):
    sg = -1 if flip else 1
    for ring in SIL[nombre]['rings']:
        poly(s, 'S-PERSONAS', 'person', [(xc + sg * x, y) for x, y in ring], m='person')
person('barman', 1300)                     # paso de trabajo, detras de la barra
person('clienta_barra', 2930, flip=True)   # clienta en la atencion, mirando a la barra
person('cliente_camina', 4050)             # cliente recorriendo la franja libre
# cortado: contrabarra
poly(s, 'S-CORTADO', 'fcut', [(T, 0), (700, 0), (700, 100), (760, 100), (760, 860), (XCB, 860), (XCB, 900), (T, 900)], m='walnut')
for hs in (1480, 1880):
    rect(s, 'S-CORTADO', 'fcut', T, hs, 500, hs + 30, m='shelf')
# barra
poly(s, 'S-CORTADO', 'fcut', [(1850, 0), (X_BODY, 0), (X_BODY, 1060), (XBAR, 1060), (XBAR, 1100),
                              (X_LEDGE, 1100), (X_LEDGE, 1060), (2350, 1060), (2350, 900), (XAIS, 900),
                              (XAIS, 100), (1850, 100)], m='walnut')
line(s, 'S-CORTADO', 'fine', (XAIS, 860), (2350, 860))
circle(s, 'S-CORTADO', 'med', (2560, 200), 25)
line(s, 'S-CORTADO', 'fine', (X_BODY, 200), (2535, 200))
# silla en uso (M2-1), mesa M2, banqueta
xb = CH_USE
poly(s, 'S-CORTADO', 'fcut', [(xb + 40, 430), (xb + CH_D, 430), (xb + CH_D, 460), (xb + 40, 460)], m='chair')
poly(s, 'S-CORTADO', 'fcut', [(xb + 10, 430), (xb + 50, 430), (xb + 20, 860), (xb - 20, 860)], m='chair')
for lx in (xb + 30, xb + CH_D - 40):
    rect(s, 'S-VISTA', 'seen', lx, 0, lx + 25, 430)
rect(s, 'S-CORTADO', 'fcut', TX0, 720, TX1, 750, m='oak')
for lx in (TX0 + 50, TX1 - 90):
    rect(s, 'S-VISTA', 'seen', lx, 0, lx + 40, 720)
poly(s, 'S-CORTADO', 'fcut', [(bx0 + 50, 0), (bxw, 0), (bxw, 900), (bxr + 50, 900), (bxr, 450),
                              (bx0, 450), (bx0, 100), (bx0 + 50, 100)], m='banq')
line(s, 'S-CORTADO', 'fine', (bx0, 380), (bxr, 380))
# pergola cortada: viga sobre pilares y solera en muro
rect(s, 'S-CORTADO', 'part', 5050, 2600, 5150, 2850, m='pilar')
rect(s, 'S-CORTADO', 'part', 7700, 2850, W - T, 3050, m='ledger')
# franja en el corte
line(s, 'S-COTAS', 'axis', (XFR0, 0), (XFR0, 2200))
line(s, 'S-COTAS', 'axis', (XFR1, 0), (XFR1, 2200))
# cotas del corte
chain(s, 'S-COTAS', 'x', [0, T, XCB, XAIS, XBAR, XATN, XFR1, CH_USE, TX0, TX1, W - T, W], -800, side=-1, ext=-400, total=W)
chain(s, 'S-COTAS', 'y', [0, 900, 1100, H_TAB, 3400], -7 * k, side=-1, ext=0, total=3400)
chain(s, 'S-COTAS', 'y', [0, 450, 750, 2600, 2850, 3050, 3400], W + 7 * k, side=1, ext=W, total=3400)
def slab_(p, s_, size=1.5, **kw):
    text(s, 'S-TEXTO', p, s_, size=size, valign='mid', **kw)
slab_((500, 1200), 'contrabarra')
slab_((2150, 1300), 'barra')
slab_((2150, 1530), '+0,90 trabajo · +1,10 atención', size=1.3, color=INK2)
slab_((3500, 1950), 'franja libre 1,60', size=1.3)
slab_((6100, 1050), 'silla en uso')
slab_((6750, 900), 'mesa M2')
slab_((7480, 1100), 'banqueta')
slab_((6350, 3250), 'pérgola · costaneras sobre viga', size=1.4)
slab_((6300, 2420), 'pilar en vista', size=1.3, color=INK2)
slab_((1850, 4300), 'árbol conservado (en vista, al fondo)', size=1.4, color=INK2)
slab_((6900, 4300), 'cielo abierto', size=1.4, color=INK2)
slab_((330, -260), 'NPT ±0,00', size=1.3, anchor='start', halo=True)
text(s, 'S-TEXTO', (100, 1700), 'muro medianero', size=1.3, rot=90, valign='mid', color=BG, halo=False)
text(s, 'S-TEXTO', (W - 100, 1500), 'muro medianero', size=1.3, rot=90, valign='mid', color=BG, halo=False)

# ===================================================================
#  DIAGRAMA DE FLUJOS 1:200
# ===================================================================
d = DIA
for pw in (P1, P2, P3):
    poly(d, 'D-DIAGRAMA', 'd_wall', pw)
for r_ in [(T, Y_BAR0, XCB, Y_LAV1), (XAIS, Y_BAR0, XBAR, Y_BAR1), (T, Y_BAR1, TABX[1], Y_AP1),
           (bx0, by0, bxw, by1)] + [(TX0, t, TX1, t + 1200) for t in TABLES]:
    rect(d, 'D-DIAGRAMA', 'd_obj', *r_)
for pj in (J1, J3, J4):
    poly(d, 'D-DIAGRAMA', 'd_obj', pj)
circle(d, 'D-DIAGRAMA', 'd_obj', TREE, 300)
# zona compartida
poly(d, 'D-FLUJOS', 'd_share', [(XATN, Y_P2[0]), (XFR1, Y_P2[0]), (XFR1, by0), (CH_OUT, by0), (CH_OUT, by1),
                                 (XFR1, by1), (XFR1, Y_P2[1]), (XATN, Y_P2[1])])

def flow(style, pts, arrow=True):
    poly(d, 'D-FLUJOS', style, pts, closed=False)
    if arrow:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        L_, w_ = 2.2 * d.k, 0.9 * d.k
        bx_, by_ = x2 - L_ * math.cos(a), y2 - L_ * math.sin(a)
        nx, ny = -math.sin(a) * w_, math.cos(a) * w_
        poly(d, 'D-FLUJOS', 'arrow_g' if style in ('d_srv', 'd_rep') else 'arrow_k',
             [(x2, y2), (bx_ + nx, by_ + ny), (bx_ - nx, by_ - ny)])

flow('d_pub', [(4000, -900), (4000, 9300), (6900, 9300), (7700, 10250)])
flow('d_pub', [(4000, 2475), (XBAR + 150, 2475)])
flow('d_pub', [(4000, 4400), (CH_USE - 150, 4400)])
flow('d_srv', [(2300, 7250), (5150, 7250), (5150, 2700)])
flow('d_ret', [(5400, 3000), (5400, 7600), (2400, 7600), (2300, 8300)])
flow('d_rep', [(-900, 8350), (1300, 8350), (1300, 2300)])

# ===================================================================
#  LAMINA: marco, titulos, notas, rotulo
# ===================================================================
g = SHEET
rect(g, 'L-MARCO', 'frame', 8, 8, 412, 289)
def T_(p, s_, size=2.0, anchor='start', weight=400, color=INK, rot=0, ls=0):
    text(g, 'L-TEXTO', p, s_, size=size, anchor=anchor, weight=weight, color=color, rot=rot, halo=False, ls=ls)

# titulos de dibujos
T_((35, 17.5), 'PLANTA GENERAL', 3.4, weight=600, color=GREEN, ls=0.3)
T_((79, 17.5), 'ESCALA 1:50 · plano de corte h ≈ 1,20 m', 2.2, color=INK2)
T_((232, 15.5), 'CORTE A–A', 3.4, weight=600, color=GREEN, ls=0.3)
T_((262, 15.5), 'ESCALA 1:50 · alturas propuestas, no levantadas', 2.2, color=INK2)
line(g, 'L-MARCO', 'rule', (218, 151), (412, 151))
T_((224, 157), 'DIAGRAMA DE FLUJOS', 2.6, weight=600, color=GREEN, ls=0.2)
T_((224, 160.6), '1:200 · esquemático', 1.8, color=INK2)

# leyenda de flujos
lx0, ly = 270, 166
for st_, t1, t2 in (('d_pub', 'Público', 'acceso › caja › mesas › SS.HH.'),
                    ('d_srv', 'Servicio a mesa', 'sale por P2 y cruza la franja'),
                    ('d_ret', 'Retiro de vajilla', 'mesas › P2 › mesón de retiro'),
                    ('d_rep', 'Reposición', 'cocina › apoyo › paso de trabajo'),):
    line(g, 'D-TEXTO', st_, (lx0, ly), (lx0 + 9, ly))
    T_((lx0 + 11, ly + 0.7), t1, 1.9, weight=600)
    T_((lx0 + 11, ly + 3.5), t2, 1.6, color=INK2)
    ly += 9.5
rect(g, 'D-TEXTO', 'd_share', lx0, ly - 1.8, lx0 + 9, ly + 1.8)
rect(g, 'D-TEXTO', 'rule', lx0, ly - 1.8, lx0 + 9, ly + 1.8)
T_((lx0 + 11, ly + 0.7), 'Tramo compartido', 1.9, weight=600)
T_((lx0 + 11, ly + 3.5), 'personal y clientes', 1.6, color=INK2)
T_((lx0 + 11, ly + 6.1), '(cruce de franja y banda de mesas)', 1.6, color=INK2)
# escala grafica del diagrama
for i in range(5):
    rect(g, 'D-TEXTO', 'gfill' if i % 2 == 0 else 'rule', 224 + i * 5, 226, 229 + i * 5, 227.2)
T_((224, 230.4), '0', 1.4, anchor='middle'); T_((249, 230.4), '5 m', 1.4, anchor='middle')

# notas
nx, ny = 318, 157
def block(title, lines_, y, x=nx, w=None):
    T_((x, y), title, 2.1, weight=600, color=GREEN, ls=0.2)
    y += 3.6
    for ln in lines_:
        bullet, txt = (ln[0], ln[1:]) if ln[:1] in '•–' else ('', ln)
        if bullet:
            T_((x, y), bullet, 1.75, color=GREEN)
        T_((x + 2.2, y), txt.strip(), 1.75)
        y += 2.75
    return y + 1.2

y_ = block('CRITERIOS DE PROYECTO', [
    '• Franja libre de 1,60 m en el eje acceso–árbol: criterio de diseño, no exigencia',
    '  normativa. No la invaden sillas en uso o retiradas, pilares ni hojas abiertas.',
    '• Reposición solo por zona de personal: cocina › P3 › apoyo › paso de trabajo.',
    '• Servicio a mesa: sale por P2, cruza la franja y atiende desde la banda de 0,75',
    '  junto a las sillas; ese tramo se comparte con clientes (ver diagrama).',
    '• Pérgola parcial sobre el comedor: pilares retirados 0,20 de la franja y',
    '  alineados con los espacios entre mesas; costaneras ancladas al medianero.'], ny)
y_ = block('AJUSTES DE ESTA VERSIÓN · contrastar con esquema anterior y render', [
    '• Portón de acceso de 2 hojas abatidas a 90° hacia dentro, fuera de la franja.',
    '• Pasillo de trabajo cerrado al frente por la jardinera: el público no entra tras la barra.',
    '• P2 abre hacia el apoyo y P4 (SS.HH.) hacia el patio posterior, no hacia la franja.',
    '• Retiro de vajilla junto a P2, para que la loza sucia no recorra la barra.'], y_)
y_ = block('VERIFICACIONES PENDIENTES · no se afirma cumplimiento', [
    '• OGUC: vías de evacuación, anchos de puertas y carga de ocupación (aforo).',
    '• Accesibilidad universal: ruta accesible, tramo de barra rebajado, SS.HH.',
    '• Requisitos sanitarios: manipulación, lavado y abastecimiento de alimentos.',
    '• Estructura y anclaje de la pérgola; aguas lluvia; raíces del árbol; cubierta del apoyo.'], y_)
GUARD_NOTES_BOTTOM = y_

# rotulo
ry0 = 236
rect(g, 'L-MARCO', 'frame', 218, ry0, 412, 289)
line(g, 'L-MARCO', 'rule', (306, ry0), (306, 289))
line(g, 'L-MARCO', 'rule', (370, ry0), (370, 289))
line(g, 'L-MARCO', 'rule', (306, 272), (412, 272))
T_((222, ry0 + 9), 'PATIO DE BARRIO', 6.4, weight=600, color=GREEN, ls=0.6)
T_((222, ry0 + 14.5), 'Bar en Copiapó · patio con comedor bajo pérgola', 2.4, color=INK2)
rect(g, 'L-MARCO', 'gfill', 222, ry0 + 17.5, 302, ry0 + 23.5)
text(g, 'L-TEXTO', (262, ry0 + 21.6), 'ANTEPROYECTO CONCEPTUAL · NO CONSTRUIDO', size=2.35, anchor='middle',
     weight=600, color=BG, halo=False, ls=0.15)
T_((222, ry0 + 28.5), 'Ejercicio conceptual en un recinto supuesto de 8,00 × 12,00 m', 1.75)
T_((222, ry0 + 31.3), '(96 m² brutos; 7,60 × 11,60 m interiores). No es levantamiento ni', 1.75)
T_((222, ry0 + 34.1), 'proyecto para permisos. Referencia espacial: render del concepto.', 1.75)
T_((222, ry0 + 39.5), 'Paleta de materiales' if COLOR else 'Simbología', 1.9, weight=600, color=GREEN)
sy = ry0 + 43
MATS = (('walnut', 'nogal · barra'), ('stone', 'piedra · atención'), ('steel', 'acero inox.'),
        ('oak', 'roble · mesas'), ('chair', 'sillas verde bosque'), ('banq', 'tapiz terracota'),
        ('floor', 'baldosa · público'), ('staff', 'baldosa · personal'), ('plant', 'jardineras'))
if COLOR:
    for i, (mk, lbl) in enumerate(MATS):
        cx_, cy_ = 222 + (i % 3) * 27, sy + (i // 3) * 3.6
        rect(g, 'L-MARCO', 'fine', cx_, cy_ - 1.5, cx_ + 4, cy_ + 0.5, m=mk)
        T_((cx_ + 5.2, cy_ + 0.2), lbl, 1.5)
for i, (st_, lbl) in enumerate((('wall', 'muro / pilar cortado'), ('med_nf', 'mobiliario, carpintería'),
                                ('proj', 'pérgola proyectada'), ('axis', 'franja libre (criterio)'),
                                ('canopy', 'copa del árbol'), ('hidden', 'bajo cubierta / puesto PT'))[:0 if COLOR else 6]):
    cx_, cy_ = 222 + (i % 2) * 42, sy + (i // 2) * 3.6
    if st_ == 'wall':
        rect(g, 'L-MARCO', 'wall', cx_, cy_ - 1.1, cx_ + 7, cy_ + 0.3)
    else:
        line(g, 'L-MARCO', st_, (cx_, cy_ - 0.4), (cx_ + 7, cy_ - 0.4))
    T_((cx_ + 9, cy_ + 0.2), lbl, 1.6)
fields = [('LÁMINA', 'Planta general · Corte A–A · Flujos'),
          ('ESCALAS', '1:50 planta y corte · 1:200 diagrama'),
          ('FORMATO', 'A3 horizontal · imprimir al 100 %'),
          ('UNIDADES', 'cotas en m entre caras terminadas'),
          ('', 'dibujo en mm · alturas propuestas'),
          ('FECHA', 'diciembre 2026 · versión 01' + (' · ilustrada' if COLOR else ''))]
fy = ry0 + 5
for lbl, val in fields:
    if lbl:
        T_((309, fy), lbl, 1.45, weight=600, color=GREEN, ls=0.2)
        fy += 2.7
    T_((309, fy), val, 1.75)
    fy += 3.4
T_((374, ry0 + 6), 'LÁMINA N.º', 1.45, weight=600, color=GREEN, ls=0.2)
T_((374, ry0 + 21), 'A-01', 12, weight=600, color=GREEN)
T_((374, ry0 + 27), 'Portafolio · interiorismo', 1.6, color=INK2)
T_((374, ry0 + 29.8), 'gastronómico', 1.6, color=INK2)
# escala grafica 1:50 (5 m = 100 mm)
T_((309, 276.2), 'ESCALA GRÁFICA 1:50', 1.45, weight=600, color=GREEN, ls=0.2)
sx0 = 309
for i in range(5):
    rect(g, 'L-MARCO', 'gfill' if i % 2 == 0 else 'rule', sx0 + i * 20, 279, sx0 + (i + 1) * 20, 280.4)
for i in range(1, 10, 2):
    pass
for i in range(6):
    T_((sx0 + i * 20, 284.2), f'{i}' + (' m' if i == 5 else ''), 1.5, anchor='middle')
T_((309 + 100 / 2, 287.5), 'Control: 8,00 m = 160 mm en la planta impresa al 100 %', 1.45, anchor='middle', color=INK2)

# ===================================================================
#  CONTROLES GEOMETRICOS
# ===================================================================
franja = box(XFR0, 0, XFR1, FR_Y1)
check(XFR1 - XFR0 == 1600, f'Franja libre: {fmt(XFR1 - XFR0)} m de ancho, de y=0,00 a y={fmt(FR_Y1)}')
for name, geom in obst.items():
    a = geom.intersection(franja).area
    if name.startswith('J4'):
        a = geom.intersection(box(XFR0, 0, XFR1, FR_Y1 - 1)).area
    check(a == 0, f'Franja libre no invadida por: {name}')
check(True, 'P1: durante la maniobra las hojas barren la franja; quedan retenidas a 90° fuera de ella')
check(XAIS - XCB == 1000, f'Paso de trabajo entre caras: {fmt(XAIS - XCB)}')
check(XBAR - XAIS == 800, f'Ancho de barra (caras terminadas, con cubierta de atención): {fmt(XBAR - XAIS)}')
gaps = [TABLES[i + 1] - (TABLES[i] + 1200) for i in range(3)]
check(all(gg == 600 for gg in gaps), f'Espacio libre entre mesas: {", ".join(fmt(gg) for gg in gaps)}')
check(CH_OUT - XFR1 == 750, f'Borde de franja a respaldo de silla retirada: {fmt(CH_OUT - XFR1)}')
check(PIL_X[0] - XFR1 == 200, f'Borde de franja a cara de pilar: {fmt(PIL_X[0] - XFR1)}')
check((VANO[1] - 40) - (VANO[0] + 40) == 2320, 'Paso libre en P1 con hojas abiertas: 2,32')
cut = LineString([(0, Y_CUT), (W, Y_CUT)])
hit = sorted(n for n, gm in obst.items() if gm.intersects(cut))
check({'barra', 'contrabarra', 'M2', 'banqueta', 'silla M2-1'} <= set(hit),
      f'Corte A–A (y={fmt(Y_CUT)}) atraviesa: {", ".join(hit)}')
for jy in JOISTS:
    pass
check(min(abs(jy - Y_CUT) for jy in JOISTS) > 25, 'El plano de corte no coincide con una costanera (se ve la siguiente en vista)')
check(not box(CH_USE, 4100 - CH_W / 2, CH_USE + CH_D, 4100 + CH_W / 2).intersection(cut).is_empty,
      'La silla cortada en A–A es la M2-1, en uso, igual que en planta')

# ===================================================================
#  SALIDA SVG
# ===================================================================
def svg_out(path):
    o = []
    o.append('<?xml version="1.0" encoding="UTF-8"?>')
    o.append('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
             'width="420mm" height="297mm" viewBox="0 0 420 297">')
    o.append('<title>Patio de Barrio · Bar en Copiapó · A-01 · Anteproyecto conceptual · No construido</title>')
    o.append('<defs><style>text{font-family:%s;font-kerning:normal}'
             '.h{paint-order:stroke;stroke:%s;stroke-width:0.55;stroke-linejoin:round}</style>' % (FONT, BG))
    o.append('<pattern id="soil" patternUnits="userSpaceOnUse" width="1.6" height="1.6">'
             '<circle cx="0.4" cy="0.4" r="0.09" fill="#8E897E"/><circle cx="1.2" cy="1.15" r="0.07" fill="#8E897E"/></pattern>')
    o.append('<pattern id="share" patternUnits="userSpaceOnUse" width="1.2" height="1.2" patternTransform="rotate(45)">'
             '<rect width="1.2" height="1.2" fill="#163A2C" fill-opacity="0.12"/>'
             '<line x1="0" y1="0" x2="0" y2="1.2" stroke="#163A2C" stroke-width="0.18"/></pattern>')
    if COLOR:
        o.extend(ILU.DEFS)
    o.append('</defs>')
    o.append(f'<rect id="fondo" width="420" height="297" fill="{BG}"/>')
    for lay in LAYER_ORDER:
        its = [it for it in items if it['layer'] == lay]
        if COLOR and lay in ('A-VEGETACION', 'A-COPA', 'S-COPA'):
            continue
        if not its:
            continue
        o.append(f'<g id="{lay}" inkscape:groupmode="layer" inkscape:label="{lay}">')
        for it in its:
            vw = it['view']
            if it['kind'] == 'raw':
                o.append(it['svg'])
                continue
            if it['kind'] == 'text':
                x, y = vw.p(*it['p'])
                sz = it['size']
                if it['valign'] == 'mid':
                    r = math.radians(it['rot'])
                    # desplaza la linea base perpendicular al texto
                    off = 0.35 * sz
                    x += math.sin(r) * off
                    y += math.cos(r) * off
                attrs = f'x="{x:.3f}" y="{y:.3f}" font-size="{sz}" text-anchor="{it["anchor"]}" fill="{it["color"]}"'
                if it['weight'] != 400:
                    attrs += f' font-weight="{it["weight"]}"'
                if it['ls']:
                    attrs += f' letter-spacing="{it["ls"]}"'
                if it['rot']:
                    attrs += f' transform="rotate({-it["rot"]} {x:.3f} {y:.3f})"'
                if it['halo']:
                    attrs += ' class="h"'
                st = it['s'].replace('&', '&amp;').replace('<', '&lt;')
                o.append(f'<text {attrs}>{st}</text>')
                continue
            sty = ST[it['style']]
            a = f'stroke="{sty["s"]}" stroke-width="{sty["sw"]}" fill="{sty["f"]}"'
            if sty['sw'] == 0:
                a = f'stroke="none" fill="{sty["f"]}"'
            mat = it.get('m')
            if COLOR and mat in PAL:
                fc, fo = PAL[mat]
                a = a.replace(f'fill="{sty["f"]}"', f'fill="{fc}"' + (f' fill-opacity="{fo}"' if fo < 1 else ''))
                sty = dict(sty, f=fc)
            if 'd' in sty:
                a += f' stroke-dasharray="{sty["d"]}"'
            a += f' stroke-linecap="{sty.get("cap", "butt")}" stroke-linejoin="miter" stroke-miterlimit="4"'
            if it['kind'] == 'poly':
                pts = [vw.p(*q) for q in it['pts']]
                dd = 'M' + ' L'.join(f'{x:.3f},{y:.3f}' for x, y in pts) + (' Z' if it['closed'] else '')
                if not it['closed']:
                    a = a.replace(f'fill="{sty["f"]}"', 'fill="none"')
                o.append(f'<path d="{dd}" {a}/>')
            elif it['kind'] == 'circle':
                cx, cy = vw.p(*it['c'])
                o.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{it["r"] * vw.s:.3f}" {a}/>')
            elif it['kind'] == 'arc':
                c, r = it['c'], it['r']
                p0 = vw.p(c[0] + r * math.cos(math.radians(it['a0'])), c[1] + r * math.sin(math.radians(it['a0'])))
                p1 = vw.p(c[0] + r * math.cos(math.radians(it['a1'])), c[1] + r * math.sin(math.radians(it['a1'])))
                large = 1 if (it['a1'] - it['a0']) % 360 > 180 else 0
                rs = r * vw.s
                a = a.replace(f'fill="{sty["f"]}"', 'fill="none"')
                o.append(f'<path d="M{p0[0]:.3f},{p0[1]:.3f} A{rs:.3f},{rs:.3f} 0 {large} 0 {p1[0]:.3f},{p1[1]:.3f}" {a}/>')
        o.append('</g>')
    o.append('</svg>')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(o))


# ===================================================================
#  SALIDA DXF (mm, escala real)
# ===================================================================
def dxf_out(path):
    doc = ezdxf.new('R2013', setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    lt = {'hidden': 'HIDDEN', 'proj': 'DASHED', 'proj_f': 'DASHED', 'axis': 'DASHDOT', 'canopy': 'DASHDOT',
          'cutln': 'DASHDOT'}
    lw = {'wall': 50, 'part': 35, 'cutend': 60, 'fcut': 35, 'med': 25, 'med_nf': 25, 'leaf': 30, 'trunk': 35,
          'slab': 35}
    for lay in LAYER_ORDER:
        if lay[0] in 'AS' and lay not in doc.layers:
            col = {'A-PAVIMENTO': 9, 'A-JARDINERA': 8, 'A-VEGETACION': 8, 'A-COPA': 8, 'S-COPA': 8,
                   'S-PERSONAS': 8, 'S-TERRENO': 8, 'A-COTAS': 3, 'S-COTAS': 3, 'A-PERGOLA-PROY': 5,
                   'A-FRANJA': 1, 'A-CORTE': 1}.get(lay, 7)
            doc.layers.add(lay, color=col)
    for it in items:
        vw = it['view']
        if vw.dxf is None:
            continue
        ox, oy = vw.dxf
        P = lambda q: (q[0] + ox, q[1] + oy)
        at = {'layer': it['layer']}
        if it['kind'] == 'text':
            x, y = P(it['p'])
            h = it['size'] * 0.70 * vw.k
            al = {'start': 'LEFT', 'middle': 'CENTER', 'end': 'RIGHT'}[it['anchor']]
            al = ('MIDDLE_' if it['valign'] == 'mid' else 'BOTTOM_') + al
            t = msp.add_text(it['s'], height=h, rotation=it['rot'], dxfattribs=at)
            t.set_placement((x, y), align=TextEntityAlignment[al])
            continue
        style = it['style']
        if style in lt:
            at['linetype'] = lt[style]
            at['ltscale'] = 12 if style != 'proj_f' else 8
        at['lineweight'] = lw.get(style, 13)
        if it['kind'] == 'poly':
            pts = [P(q) for q in it['pts']]
            msp.add_lwpolyline(pts, close=it['closed'], dxfattribs=at)
            if style in ('wall', 'part', 'arrow_k') and it['closed']:
                hch = msp.add_hatch(color=250, dxfattribs={'layer': it['layer']})
                hch.paths.add_polyline_path(pts, is_closed=True)
            if style == 'planter':
                hch = msp.add_hatch(dxfattribs={'layer': it['layer']})
                hch.set_pattern_fill('AR-SAND', scale=20)
                hch.paths.add_polyline_path(pts, is_closed=True)
        elif it['kind'] == 'circle':
            msp.add_circle(P(it['c']), it['r'], dxfattribs=at)
        elif it['kind'] == 'arc':
            msp.add_arc(P(it['c']), it['r'], it['a0'], it['a1'], dxfattribs=at)
    for (x, y, s_) in ((0, -1600, 'PATIO DE BARRIO - PLANTA GENERAL (1:1 mm; lamina a 1:50)'),
                       (12000, -1800, 'CORTE A-A (alturas propuestas)'),
                       (0, -2100, 'ANTEPROYECTO CONCEPTUAL - NO CONSTRUIDO')):
        t = msp.add_text(s_, height=180, dxfattribs={'layer': 'A-TEXTO'})
        t.set_placement((x, y), align=TextEntityAlignment.BOTTOM_LEFT)
    doc.saveas(path)


SUF = '_color' if COLOR else ''
if COLOR:
    import ilustracion as ILU
    ILU.build(globals())
svg_out(os.path.join(OUT, f'PatioDeBarrio_A01{SUF}.svg'))
if not COLOR:
    dxf_out(os.path.join(OUT, 'PatioDeBarrio_A01.dxf'))
with open(os.path.join(OUT, 'control_geometrico.txt'), 'w', encoding='utf-8') as fh:
    for ok, msg in checks:
        fh.write(('OK    ' if ok else 'FALLA ') + msg + '\n')
bad = [m for ok, m in checks if not ok]
print(f'{len(checks)} controles, {len(bad)} fallas')
for m in bad:
    print('  FALLA', m)
