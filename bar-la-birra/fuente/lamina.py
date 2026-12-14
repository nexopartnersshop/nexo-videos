#!/usr/bin/env python3
"""Bar La Birra - hamburgueseria y bar de cerveza. Lamina A-01 de anteproyecto conceptual.

Genera desde una unica geometria en milimetros:
  * SVG A3 (420 x 297 mm, capas por tipo de linea), base del PDF vectorial
  * DXF en escala real 1:1 (mm) con planta y corte A-A (solo version tecnica)
  * control_geometrico.txt con las verificaciones
Uso: python3 lamina.py <carpeta_salida> [color] [--nombre "BAR SANTIAGO"]
"""
import math, os, sys, json
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
import ezdxf
from ezdxf.enums import TextEntityAlignment

ARGS = [a for a in sys.argv[1:]]
NOMBRE = 'BAR LA BIRRA'
if '--nombre' in ARGS:
    i = ARGS.index('--nombre'); NOMBRE = ARGS[i + 1].upper(); del ARGS[i:i + 2]
OUT = ARGS[0] if ARGS else '.'
COLOR = len(ARGS) > 1 and ARGS[1] == 'color'
BASE = ''.join(w.capitalize() for w in NOMBRE.split()) + '_A01'
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ identidad grafica
BG, INK, INK2 = '#FAF8F4', '#1B1A19', '#55504B'
ACC, AMB = '#8C2A22', '#E2A12B'          # rojo vino (titulos) y ambar (acentos)
GREEN = ACC                             # alias usado por el motor de cotas/diagrama
HATCH, POCHE, FURN = '#C9C4BC', '#2B2826', '#E9E4DC'
FONT = "Barlow, 'Barlow Condensed', sans-serif"
FCOND = "'Barlow Condensed', Barlow, sans-serif"

PAL = {  # (relleno, opacidad) version ilustrada
    'floor': ('#CFCCC6', 1), 'kitchen': ('#E4E4E1', 1), 'bath': ('#E8DCD3', 1), 'rubber': ('#2E2E31', 1),
    'deck': ('#8B5A35', 1), 'path': ('#BDB6AA', 1), 'patio': ('#B8B4AC', 1),
    'wall': ('#2B2826', 1), 'part': ('#4A4542', 1), 'fence': ('#3A3633', 1), 'glass': ('#BFD6DA', .7),
    'bartop': ('#4E3626', 1), 'barbody': ('#7A2620', 1), 'steel_k': ('#2F2F31', 1), 'steel': ('#C9CDCD', 1),
    'ply': ('#D9B98A', 1), 'leather': ('#D9962A', 1), 'leather_b': ('#A5681A', 1), 'stool': ('#1F1F20', 1),
    'seat': ('#E2A12B', 1), 'chair': ('#1F1F20', 1), 'soil': ('#7A6A58', 1), 'plant': ('#6E8A55', 1),
    'canopy': ('#6E7F55', .16), 'door': ('#B9B2A8', 1), 'equip': ('#D5D8D8', 1), 'hood': ('#8C2A22', .03),
    'cold': ('#DDE8EC', 1), 'shelf': ('#B08A5E', 1), 'sanit': ('#F7F7F5', 1), 'slab': ('#9C978E', 1),
    'person': ('#141413', 1), 'brass': ('#B8893A', 1), 'bottle': ('#6B3E16', .92), 'bottle_g': ('#2F4A2A', .92),
    'bottle_c': ('#D9C9A3', .85), 'brick': ('#9A4B36', 1), 'pend': ('#1F1F20', 1), 'bin': ('#3D4A3E', 1),
}

ST = {  # stroke width en mm de lamina
    'wall':   dict(sw=0.50, s=INK, f=POCHE),
    'part':   dict(sw=0.35, s=INK, f=POCHE),
    'med':    dict(sw=0.22, s=INK, f=BG),
    'med_nf': dict(sw=0.22, s=INK, f='none'),
    'leaf':   dict(sw=0.28, s=INK, f=BG),
    'fine':   dict(sw=0.12, s=INK2, f='none'),
    'fine_bg':dict(sw=0.12, s=INK2, f=BG),
    'swing':  dict(sw=0.09, s=INK2, f='none'),
    'hatch':  dict(sw=0.05, s=HATCH, f='none'),
    'hidden': dict(sw=0.12, s=INK2, f='none', d='0.9 0.6'),
    'proj':   dict(sw=0.16, s=INK2, f='none', d='2 1'),
    'axis':   dict(sw=0.15, s=ACC, f='none', d='5 0.8 0.6 0.8'),
    'canopy': dict(sw=0.12, s='#77736A', f='none', d='2.4 0.7 0.5 0.7'),
    'dim':    dict(sw=0.09, s=INK, f='none'),
    'cutln':  dict(sw=0.12, s=INK, f='none', d='5 0.8 0.6 0.8'),
    'cutend': dict(sw=0.60, s=INK, f='none'),
    'planter':dict(sw=0.22, s=INK, f='url(#soil)'),
    'fcut':   dict(sw=0.32, s=INK, f=FURN),
    'seen':   dict(sw=0.14, s=INK2, f='none'),
    'seen_bg':dict(sw=0.14, s=INK2, f=BG),
    'ground': dict(sw=0.08, s=INK2, f='none'),
    'slab':   dict(sw=0.32, s=INK, f='#8D897F'),
    'person': dict(sw=0.0, s='none', f='#262523'),
    'frame':  dict(sw=0.35, s=INK, f='none'),
    'rule':   dict(sw=0.15, s=INK, f='none'),
    'gfill':  dict(sw=0.0, s='none', f=ACC),
    'kfill':  dict(sw=0.0, s='none', f=INK),
    'cfill':  dict(sw=0.1, s=INK2, f='#EFE7DA'),
    'afill':  dict(sw=0.0, s='none', f=AMB),
    'trunk':  dict(sw=0.30, s=INK, f=BG),
    'glass':  dict(sw=0.10, s=INK2, f='none'),
    'fill_only': dict(sw=0, s='none', f='none'),
    'lg_med':   dict(sw=0.25, s='#EDE8E0', f='none'),
    'lg_proj':  dict(sw=0.20, s='#EDE8E0', f='none', d='2 1'),
    'lg_axis':  dict(sw=0.25, s='#E26A5E', f='none', d='5 0.8 0.6 0.8'),
    'lg_canopy':dict(sw=0.20, s='#BFB9AF', f='none', d='2.4 0.7 0.5 0.7'),
    'lg_hidden':dict(sw=0.20, s='#EDE8E0', f='none', d='0.9 0.6'),
    'd_wall': dict(sw=0.22, s=INK, f='#6E6A62'),
    'd_obj':  dict(sw=0.06, s='#8A867D', f='#E6E1D8'),
    'd_pub':  dict(sw=0.42, s=INK, f='none'),
    'd_srv':  dict(sw=0.42, s=ACC, f='none', d='1.4 0.7'),
    'd_ret':  dict(sw=0.30, s=INK, f='none', d='2 0.6 0.4 0.6'),
    'd_rep':  dict(sw=0.65, s='#B07A12', f='none', d='0.1 0.9', cap='round'),
    'd_night':dict(sw=0.36, s='#55504B', f='none', d='0.6 0.6'),
    'd_share':dict(sw=0.0, s='none', f='url(#share)'),
    'arrow_k':dict(sw=0, s='none', f=INK),
    'arrow_g':dict(sw=0, s='none', f=ACC),
    'arrow_a':dict(sw=0, s='none', f='#B07A12'),
    'arrow_n':dict(sw=0, s='none', f='#55504B'),
}

LAYER_ORDER = [
    'A-PAVIMENTO', 'R-SUELO', 'R-SOMBRAS', 'A-JARDINERA', 'R-JARDIN', 'A-VEGETACION', 'A-TERRAZA',
    'A-MOBILIARIO', 'A-BARRA', 'A-COCINA', 'A-SANITARIO', 'R-MADERA', 'A-EQUIPOS', 'R-SOMBRAS-ALTAS',
    'A-MURO', 'A-TABIQUE', 'A-VIDRIO', 'A-PUERTA', 'A-PROYECCION', 'R-ARBOL', 'A-COPA',
    'A-RUTA', 'A-CORTE', 'A-COTAS', 'A-TEXTO',
    'R-S-CIELO', 'R-S-SUELO', 'S-TERRENO', 'S-VISTA', 'R-S-VISTA', 'R-S-SOMBRA', 'S-PERSONAS', 'S-VISTA2', 'R-S-VISTA2', 'S-CORTADO',
    'R-S-MAT', 'S-MURO', 'R-S-MURO', 'S-COTAS', 'S-TEXTO',
    'D-DIAGRAMA', 'D-FLUJOS', 'D-TEXTO', 'L-MARCO', 'L-TEXTO']

class View:
    def __init__(self, ox, oy, s, flip=True, dxf=None):
        self.ox, self.oy, self.s, self.flip, self.dxf = ox, oy, s, flip, dxf

    def p(self, x, y):
        return (self.ox + x * self.s, self.oy - y * self.s if self.flip else self.oy + y * self.s)

    @property
    def k(self):  # unidades de modelo por mm de lamina
        return 1.0 / self.s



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
         valign='base', ls=0, fam=None):
    add(v, 'text', layer, None, p=p, s=s, size=size, anchor=anchor, rot=rot, weight=weight,
        color=color, halo=halo, valign=valign, ls=ls, fam=fam)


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


PLAN = View(32, 272, 1 / 100, dxf=(0, 0))
SEC = View(196, 183, 1 / 50, dxf=(14000, 0))          # corte A-A transversal (x, h)
LON = View(162, 70, 1 / 100, dxf=(14000, 7000))       # corte B-B longitudinal (y del modelo, h)
DIA = View(164, 279, 1 / 400)
SHEET = View(0, 0, 1, flip=False)

# ===================================================================
#  GEOMETRIA (mm). Origen: esquina frente-izquierda del predio. +y hacia el fondo.
# ===================================================================
W, T = 10000, 200
DY = 6000                              # largo agregado al comedor respecto del esquema de 18 m
L_OLD = 18000
L = L_OLD + DY                         # 24,00 m entre calle y calle de servicio
TF = 150                               # reja/murete de antejardin
GATE = (3200, 4700)                    # acceso desde la vereda
VANO = (3250, 4650)                    # puerta principal (2 hojas x 0,70)
XBB, XAI, X_BODY, XBT, XST = 800, 1800, 2450, 2600, 3200     # contrabarra, paso, cuerpo, cubierta, pisos
XR0, XR1 = 3200, 4700                  # ruta accesible (criterio 1,50)
XM0, XM1 = 4700, 7300                  # banda de mesas fijas
XBA1, XBO1 = 8300, W - T               # pasillo de boxes (1,00) y boxes
GATE_S = (8200, 9700)                  # porton de servicio (calle posterior)

# --- trasera (cocina, banos, apoyo, patio): se dibuja en las cotas del esquema de 18 m y luego se desplaza DY
YK0, YK1 = 11000, 11150                # muro cocina / comedor
YKB0, YKB1 = 15900, 16050              # muro cocina / camaras
XK1, XK2 = 6400, 6550                  # muro cocina / banos-patio
YBN1, YBN2 = 14800, 14950              # muro banos / patio
TURN_C, TURN_R = (8975, 11975), 750    # giro 1,50 en bano universal
CARCAJ = (7300, 16500)

obst = {}
v = PLAN
k = v.k


def wall(x0, y0, x1, y1, style='part', m='part'):
    rect(v, 'A-TABIQUE' if style == 'part' else 'A-MURO', style, x0, y0, x1, y1, m=m)


def eq(x0, y0, x1, y1, lab_=None, rot=0, m='equip', st='med', size=1.1, layer='A-COCINA'):
    rect(v, layer, st, x0, y0, x1, y1, m=m)
    if lab_:
        text(v, 'A-TEXTO', ((x0 + x1) / 2, (y0 + y1) / 2), lab_, size=size, rot=rot, valign='mid', color=INK2)


def lab(p, s_, size=1.5, rot=0, weight=600, **kw):
    text(v, 'A-TEXTO', p, s_, size=size, rot=rot, weight=weight, valign='mid', **kw)


n_back, keys_back = len(items), set(obst)
L = L_OLD
# ---- despacho (entre el fin de la barra y la cocina)
rect(v, 'A-MOBILIARIO', 'med', T, 10400, 1400, YK0, m='steel')                  # meson de despacho
obst['meson despacho'] = box(T, 10400, 1400, YK0)
wall(XBT, 9600, XBT + 100, 9900); wall(XBT, 10800, XBT + 100, YK0)
# ---- cocina
eq(T, YK1, 1300, 11850, 'emplatado')
eq(T, 12000, 1000, 12800, 'freidoras', 90)
eq(T, 12800, 1000, 14000, 'plancha', 90)
eq(T, 14000, 1000, 14800, 'cocina', 90)
for cx_, cy_ in ((420, 14200), (780, 14200), (420, 14600), (780, 14600)):
    circle(v, 'A-COCINA', 'fine', (cx_, cy_), 110)
eq(T, 14800, 1000, 15500, 'mesón', 90)
rect(v, 'A-PROYECCION', 'proj', T, 11950, 1300, 15000, m='hood')
eq(2200, 12600, 4600, 13400, 'mesón de armado')
eq(2200, 13400, 4600, 14100, 'mesón refrigerado')
eq(2550, YK1, 2950, 11550, 'lm', size=1.0)
eq(4600, YK1, 4900, 11850, None)
eq(4900, YK1, 5500, 11850, 'lavado', size=0.95)
eq(5500, YK1, XK1, 11850, 'retiro', size=0.95)
eq(5700, 12100, XK1, 13900, 'vajilla limpia', 90, m='shelf', size=1.0)
eq(4800, 15200, 5600, YKB0, 'basura', m='bin', size=1.0)
obst['linea caliente'] = box(T, 12000, 1000, 15500)
obst['isla'] = box(2200, 12600, 4600, 14100)
# ---- camaras, bodega, personal
rect(v, 'A-COCINA', 'fine', 300, 16150, 2100, 17700)
for x0, x1 in ((300, 700), (1700, 2100)):
    rect(v, 'A-COCINA', 'fine_bg', x0, 16900, x1, 17700, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 2350, 17350, 4000, L - T, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 2350, 16850, 2750, 17350, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 4150, 16900, 4500, L - T, m='shelf')            # lockers
rect(v, 'A-SANITARIO', 'med', 5900, 16150, 6350, 16800, 60, m='sanit')         # WC personal
rect(v, 'A-SANITARIO', 'med', 5350, YKB1, 5800, 16400, 60, m='sanit')          # lavamanos personal
# ---- banos publicos
rect(v, 'A-SANITARIO', 'med', XK2, 12400, 7050, 13800, m='bartop')
for y in (12750, 13450):
    circle(v, 'A-SANITARIO', 'fine_bg', (6800, y), 170, m='sanit')
rect(v, 'A-SANITARIO', 'med', 9200, 12750, 9650, 13450, 80, m='sanit')
rect(v, 'A-SANITARIO', 'med', 8150, 12850, 8600, 13450, 60, m='sanit')
line(v, 'A-SANITARIO', 'med', (9750, 12200), (9750, 13300))
line(v, 'A-SANITARIO', 'med', (9100, 12650), (9100, 13450))
circle(v, 'A-SANITARIO', 'hidden', TURN_C, TURN_R)
rect(v, 'A-SANITARIO', 'med', 9200, 14100, 9650, YBN1, 80, m='sanit')
rect(v, 'A-SANITARIO', 'med', 8150, 13600, 8600, 14000, 60, m='sanit')
obst['lavamanos banos'] = box(XK2, 12400, 7050, 13800)
# ---- patio de servicio
eq(9000, 15100, 9750, 16300, 'contenedores', 90, m='bin', layer='A-MOBILIARIO')
circle(v, 'A-VEGETACION', 'med', CARCAJ, 450, m='soil')
circle(v, 'A-VEGETACION', 'fine', CARCAJ, 320, m='plant')
eq(6650, 17350, 7650, L - T, 'medidores', m='steel', layer='A-MOBILIARIO', size=1.0)
# ---- muros interiores de la trasera
for a, b in ((T, 300), (1300, 1500), (2400, 5500), (6300, 7100), (8000, W - T)):
    wall(a, YK0, b, YK1, 'wall', 'wall')
for a, b in ((300, 1300), (5500, 6300)):
    line(v, 'A-VIDRIO', 'fine', (a, YK0 + 50), (b, YK0 + 50))
    line(v, 'A-VIDRIO', 'fine', (a, YK1 - 50), (b, YK1 - 50))
wall(XK1, YK1, XK2, 15000, 'wall', 'wall'); wall(XK1, 15900, XK2, L - T, 'wall', 'wall')
for a, b in ((T, 900), (1700, 2800), (3600, 4250), (5050, XK1)):
    wall(a, YKB0, b, YKB1, 'wall', 'wall')
wall(2200, YKB1, 2350, L - T); wall(4000, YKB1, 4150, L - T)
wall(5150, YKB1, 5300, 16900); wall(5150, 17600, 5300, L - T)
wall(XK2, YBN1, W - T, YBN2, 'wall', 'wall')
wall(8050, YK1, 8150, 12300); wall(8050, 13200, 8150, 13700); wall(8050, 14500, 8150, YBN1)
wall(8150, 13450, W - T, 13600)
doors_back = {
    'P2 despacho': ((XBT - 900, 10760, XBT, 10800), ((XBT, 10800), 900, 180, 270)),
    'P3 cocina': ((2360, YK1, 2400, YK1 + 900), ((2400, YK1), 900, 90, 180)),
    'P4 banos': ((7960, YK1, 8000, YK1 + 900), ((8000, YK1), 900, 90, 180)),
    'P5 universal': ((7150, 13160, 8050, 13200), ((8050, 13200), 900, 180, 270)),
    'P6 WC': ((7250, 14460, 8050, 14500), ((8050, 14500), 800, 180, 270)),
    'P7 patio': ((XK2, 15860, XK2 + 900, 15900), ((XK2, 15900), 900, 270, 360)),
    'P8 camara': ((1660, YKB0 - 800, 1700, YKB0), ((1700, YKB0), 800, 180, 270)),
    'P9 bodega': ((3560, YKB1, 3600, YKB1 + 800), ((3600, YKB1), 800, 90, 180)),
    'P10 vestidor': ((5010, YKB1, 5050, YKB1 + 800), ((5050, YKB1), 800, 90, 180)),
    'P11 WC personal': ((5300, 17560, 6000, 17600), ((5300, 17600), 700, 270, 360)),
}
for name, (lr, (c, r, a0, a1)) in doors_back.items():
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', c, r, a0, a1)
    obst['hoja abierta ' + name] = box(*lr)
for hx, a0, a1, lr in ((GATE_S[0], 270, 360, (GATE_S[0], L - T - 750, GATE_S[0] + 40, L - T)),
                       (GATE_S[1], 180, 270, (GATE_S[1] - 40, L - T - 750, GATE_S[1], L - T))):
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', (hx, L - T), 750, a0, a1)
    obst[f'hoja porton {hx}'] = box(*lr)
# ---- rotulos de la trasera
lab((2000, 10180), 'DESPACHO', size=1.2)
lab((3400, 12250), 'COCINA', size=1.8)
lab((3400, 11900), 'línea caliente con campana', size=1.0, weight=400)
lab((1200, 16950), 'CÁMARA', size=1.2)
lab((1200, 16650), 'de frío', size=1.0, weight=400)
lab((3170, 16650), 'BODEGA', size=1.2)
lab((4650, 16600), 'VESTIDOR', size=1.0, rot=90)
lab((5850, 17100), 'WC', size=1.1)
lab((7300, 11750), 'VESTÍBULO', size=1.1, rot=90)
lab((8950, 12350), 'BAÑO', size=1.2)
lab((8950, 12050), 'UNIVERSAL', size=1.1)
lab((8650, 14380), 'WC', size=1.2)
lab((8000, 16100), 'PATIO DE SERVICIO', size=1.3)
lab((8000, 15780), 'recepción · residuos', size=1.0, weight=400)
lab((8950, 16950), 'portón 2 hojas', size=1.0, weight=400)
lab((2150, 11600), 'P3', size=1.0, weight=500)
lab((7550, 11400), 'P4', size=1.0, weight=500)
lab((2420, 10350), 'P2', size=1.0, weight=500)

# desplazamiento de la trasera al largo definitivo
from shapely import affinity
for it in items[n_back:]:
    if it['view'] is not PLAN:
        continue
    if 'pts' in it:
        it['pts'] = [(x, y + DY) for x, y in it['pts']]
    if 'c' in it:
        it['c'] = (it['c'][0], it['c'][1] + DY)
    if 'p' in it:
        it['p'] = (it['p'][0], it['p'][1] + DY)
for k_ in list(obst):
    if k_ not in keys_back:
        obst[k_] = affinity.translate(obst[k_], 0, DY)
L = L_OLD + DY
YK0, YK1, YKB0, YKB1, YBN1, YBN2 = (y + DY for y in (YK0, YK1, YKB0, YKB1, YBN1, YBN2))
TURN_C = (TURN_C[0], TURN_C[1] + DY)
CARCAJ = (CARCAJ[0], CARCAJ[1] + DY)

# --- frente: terraza, fachada, comedor
YF0, YF1 = 3400, 3550                  # fachada vidriada
Y_CAJA0, YB0 = 4750, 5350              # caja (cabecera de barra) y barra
YB1 = 9600 + DY                        # fin de barra = despacho
Y_WS = 13900                           # estacion de garzones (extremo de barra sin pisos)
Y_X0, Y_X1 = 9800 + DY, YK0            # pasillo transversal
BT = (T, YF1, 2300, 4650)              # bodega de mobiliario de terraza (interior)
STOOLS_BAR = [5650 + 600 * i for i in range(14)]
TW, TD = 1100, 800                     # mesa fija de 4: 1,10 x 0,80
TABLE_X = [(4850, 5950), (6200, 7300)]
ROWS = [4450 + 2100 * i for i in range(6)]
BOX_P, BOX_S = 1740, 550               # paso de boxes y fondo de banqueta
BOX_Y = [3600 + BOX_P * i for i in range(7)]
Y_CUT = ROWS[2]                        # A-A: por el eje de la 3a fila de mesas
X_CUT = (TABLE_X[0][0] + TABLE_X[0][1]) // 2   # B-B: por el eje de la primera columna de mesas

dining = box(T, YF1, W - T, YK0)
expo = box(T, YB1, XBT, YK0)
kitchen = box(T, YK1, XK1, YKB0)
baths = box(XK2, YK1, W - T, YBN1)
patio = box(XK2, YBN2, W - T, L - T)
terr = box(T, TF, W - T, YF0)
if COLOR:
    for g_, m_ in ((dining, 'floor'), (kitchen, 'kitchen'), (baths, 'bath'), (patio, 'patio'), (terr, 'path')):
        rect(v, 'A-PAVIMENTO', 'fill_only', *g_.bounds, m=m_)
    rect(v, 'A-PAVIMENTO', 'fill_only', XBB, YB0, XAI, YB1, m='rubber')
for x in range(T + 1200, W - T, 1200):
    line(v, 'A-PAVIMENTO', 'hatch', (x, YF1), (x, YK0))
for y in range(YF1 + 1200, YK0, 1200):
    line(v, 'A-PAVIMENTO', 'hatch', (T, y), (W - T, y))
for x in range(T + 300, XK1, 300):
    line(v, 'A-PAVIMENTO', 'hatch', (x, YK1), (x, YKB0))
for y in range(YK1 + 300, YKB0, 300):
    line(v, 'A-PAVIMENTO', 'hatch', (T, y), (XK1, y))
for x in range(XK2 + 600, W - T, 600):
    line(v, 'A-PAVIMENTO', 'hatch', (x, YK1), (x, YBN1))

# ---- terraza (antejardin): todo el mobiliario es movil y se guarda de noche
JT = [(400, 400), (2200, 400), (2200, 2200), (400, 2200)]
poly(v, 'A-JARDINERA', 'planter', JT, m='soil')
poly(v, 'A-JARDINERA', 'fine', [(500, 500), (2100, 500), (2100, 2100), (500, 2100)])
obst['jardinera terraza'] = Polygon(JT)
OLIVO = (1300, 1300)
for c, r in [((750, 750), 170), ((1900, 1900), 150), ((1900, 700), 140), ((700, 1850), 160)]:
    circle(v, 'A-VEGETACION', 'fine_bg', c, r, m='plant')
DECK = (4800, 250, W - T - 100, YF0 - 100)
rect(v, 'A-TERRAZA', 'med', *DECK, m='deck')
for x in range(DECK[0] + 1200, DECK[2], 1200):
    line(v, 'A-TERRAZA', 'fine', (x, DECK[1]), (x, DECK[3]))
# mesas plegables; (cx, cy, ancho x, largo y, sillas por lado, lado de sillas)
CS = 450
T_TAB = [(2700, 1250, 700, 700, 1, 'y'), (1300, 2850, 700, 700, 1, 'x')] + \
        [(cx, cy, 700, 1200, 2, 'x') for cx in (6000, 8500) for cy in (1000, 2550)]
TT_RECTS, TC_RECTS = [], []
for i, (cx, cy, tw_, tl_, n_, o_) in enumerate(T_TAB):
    tb = (cx - tw_ / 2, cy - tl_ / 2, cx + tw_ / 2, cy + tl_ / 2)
    TT_RECTS.append(tb)
    rect(v, 'A-MOBILIARIO', 'med', *tb, 30, m='ply')
    obst[f'mesa terraza {i + 1}'] = box(*tb)
    offs = [0] if n_ == 1 else [-300, 300]
    for sg in (-1, 1):
        for d_ in offs:
            if o_ == 'x':
                x0 = cx + tw_ / 2 if sg > 0 else cx - tw_ / 2 - CS
                cr = (x0, cy + d_ - CS / 2, x0 + CS, cy + d_ + CS / 2)
            else:
                y0 = cy + tl_ / 2 if sg > 0 else cy - tl_ / 2 - CS
                cr = (cx + d_ - CS / 2, y0, cx + d_ + CS / 2, y0 + CS)
            TC_RECTS.append(cr)
            rect(v, 'A-MOBILIARIO', 'med', *cr, 40, m='chair')
            obst[f'silla terraza {len(TC_RECTS)}'] = box(*cr)
TOLDO = (DECK[0], 400, DECK[2], YF0)
rect(v, 'A-PROYECCION', 'proj', *TOLDO)
for x0, sg in ((GATE[0], 1), (GATE[1], -1)):
    zz = [(x0 + sg * 60 * j, TF / 2 + (45 if j % 2 else -45)) for j in range(7)]
    poly(v, 'A-MURO', 'med', zz, closed=False)
line(v, 'A-PROYECCION', 'proj', (GATE[0] + 360, TF / 2), (GATE[1] - 360, TF / 2))

# ---- bodega de mobiliario de terraza
wall(BT[2], YF1, BT[2] + 100, 3750); wall(BT[2], 4550, BT[2] + 100, Y_CAJA0)
wall(T, BT[3], BT[2], Y_CAJA0)
N_MESAS_T, N_SILLAS_T = len(TT_RECTS), len(TC_RECTS)
RACK = (250, 3600, 1500, 4150)                           # rack de mesas plegadas de canto
STACKS = [(250, 4150, 750, 4630), (800, 4150, 1300, 4630)]  # 2 pilas de 10 sillas apilables
rect(v, 'A-MOBILIARIO', 'fine_bg', *RACK)
for j in range(N_MESAS_T):
    yy = RACK[1] + 60 + j * 80
    line(v, 'A-MOBILIARIO', 'fine', (RACK[0] + 30, yy), (RACK[2] - 30, yy))
for st_ in STACKS:
    rect(v, 'A-MOBILIARIO', 'med', *st_, 40, m='chair')
    for d_ in (60, 120):
        rect(v, 'A-MOBILIARIO', 'fine', st_[0] + d_, st_[1] + d_, st_[2] - d_, st_[3] - d_, 30)
BT_FREE = (1600, 3600, BT[2], BT[3])

# ---- barra, caja, contrabarra
rect(v, 'A-BARRA', 'med', T, Y_CAJA0, XBT, YB0, m='bartop')
rect(v, 'A-BARRA', 'med', XAI, YB0, XBT, YB1, m='bartop')
line(v, 'A-BARRA', 'hidden', (X_BODY, YB0), (X_BODY, YB1))
line(v, 'A-BARRA', 'fine', (XAI, Y_WS), (XBT, Y_WS))
rect(v, 'A-BARRA', 'med', T, YB0, XBB, YB1, m='steel_k')
for y in range(YB0 + 900, YB1, 900):
    line(v, 'A-BARRA', 'fine', (T, y), (XBB, y))
obst['barra'] = box(XAI, YB0, XBT, YB1)
obst['caja'] = box(T, Y_CAJA0, XBT, YB0)
obst['contrabarra'] = box(T, YB0, XBB, YB1)
rect(v, 'A-EQUIPOS', 'fine_bg', 2150, 4850, 2500, 5100, 30, m='steel_k')       # POS
rect(v, 'A-EQUIPOS', 'fine_bg', 300, 4850, 1100, 5250, 30, m='steel')          # repisa take-away
TAPS = [6000 + 150 * i for i in range(8)]
for y in TAPS:
    circle(v, 'A-EQUIPOS', 'fine_bg', (2150, y), 45, m='steel')
for y0 in (7600, 11600):
    rect(v, 'A-EQUIPOS', 'fine_bg', 1880, y0, 2300, y0 + 400, 30, m='steel')   # bachas
rect(v, 'A-EQUIPOS', 'hidden', 260, 5800, 740, 7300)                           # camara de barriles
rect(v, 'A-EQUIPOS', 'hidden', 260, 7500, 740, 12500)                          # refrigeradores
for y in STOOLS_BAR:
    circle(v, 'A-MOBILIARIO', 'med', (2900, y), 200, m='stool')
    circle(v, 'A-MOBILIARIO', 'fine', (2900, y), 120, m='seat')
    obst[f'piso barra y={fmt(y)}'] = Point(2900, y).buffer(200)

# ---- mesas fijas de 4 con pedestal anclado
MT_RECTS, MC_RECTS = [], []
for r_, yc in enumerate(ROWS):
    for c_, (x0, x1) in enumerate(TABLE_X):
        tb = (x0, yc - TD / 2, x1, yc + TD / 2)
        MT_RECTS.append(tb)
        rect(v, 'A-MOBILIARIO', 'med', *tb, 30, m='ply')
        circle(v, 'A-MOBILIARIO', 'hidden', ((x0 + x1) / 2, yc), 300)          # base anclada
        obst[f'mesa {r_ + 1}-{c_ + 1}'] = box(*tb)
        for xc in ((x0 + x1) / 2 - 275, (x0 + x1) / 2 + 275):
            for ya, yb in ((yc - 750, yc - 300), (yc + 300, yc + 750)):
                cr = (xc - 225, ya, xc + 225, yb)
                MC_RECTS.append(cr)
                rect(v, 'A-MOBILIARIO', 'med', *cr, 40, m='chair')
                obst[f'silla {r_ + 1}-{c_ + 1}-{len(MC_RECTS)}'] = box(*cr)
# ---- boxes
for i, y0 in enumerate(BOX_Y):
    for a, b, back in ((y0, y0 + BOX_S, (y0, y0 + 120)), (y0 + BOX_P - BOX_S, y0 + BOX_P, (y0 + BOX_P - 120, y0 + BOX_P))):
        rect(v, 'A-MOBILIARIO', 'med', XBA1, a, XBO1, b, m='leather')
        rect(v, 'A-MOBILIARIO', 'med', XBA1, back[0], XBO1, back[1], m='leather_b')
    rect(v, 'A-MOBILIARIO', 'med', 8500, y0 + BOX_S, XBO1 - 50, y0 + BOX_P - BOX_S, 25, m='ply')
    obst[f'box {i + 1}'] = box(XBA1, y0, XBO1, y0 + BOX_P)
# ---- maceteros
POTS = [((2900, 15250), 220, 'maceta_singonio'), ((9450, 1775), 200, 'maceta_geranio'),
        ((4990, 1775), 180, 'maceta_suculenta')]
for c, r, _ in POTS:
    circle(v, 'A-VEGETACION', 'med', c, r, m='soil')
    circle(v, 'A-VEGETACION', 'fine', c, r * .7, m='plant')
    obst[f'macetero {c}'] = Point(*c).buffer(r)

# ---- muros perimetrales y fachada
walls = [
    [(0, 0), (T, 0), (T, L - T), (GATE_S[0], L - T), (GATE_S[0], L), (0, L)],
    [(W, 0), (W, L), (GATE_S[1], L), (GATE_S[1], L - T), (W - T, L - T), (W - T, 0)],
]
for pw in walls:
    poly(v, 'A-MURO', 'wall', pw, m='wall')
for a, b in ((T, GATE[0]), (GATE[1], W - T)):
    rect(v, 'A-MURO', 'part', a, 0, b, TF, m='fence')
wall(T, YF0, BT[2] + 100, YF1, 'wall', 'wall')
for a, b in ((BT[2] + 100, 2500), (3100, VANO[0]), (VANO[1], 4800), (W - T - 200, W - T)):
    rect(v, 'A-VIDRIO', 'part', a, YF0, b, YF1, m='part')
for a, b in ((2500, 3100), (4800, W - T - 200)):
    rect(v, 'A-VIDRIO', 'glass', a, YF0 + 50, b, YF1 - 50, m='glass')
    for x in range(a + 1350, b, 1350):
        rect(v, 'A-VIDRIO', 'part', x - 30, YF0, x + 30, YF1, m='part')
doors = {
    'P1 hoja izq.': ((VANO[0], YF0 - 700, VANO[0] + 40, YF0), ((VANO[0], YF0), 700, 270, 360)),
    'P1 hoja der.': ((VANO[1] - 40, YF0 - 700, VANO[1], YF0), ((VANO[1], YF0), 700, 180, 270)),
    'P12 bodega terraza': ((BT[2] + 100, 4510, BT[2] + 900, 4550), ((BT[2] + 100, 4550), 800, 270, 360)),
}
for name, (lr, (c, r, a0, a1)) in doors.items():
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', c, r, a0, a1)
    obst['hoja abierta ' + name] = box(*lr)

# olivo (copa en linea de proyeccion)
CAN_R = 1600
cloud = [(OLIVO[0] + CAN_R * (1 + .05 * math.sin(7 * a)) * math.cos(a), OLIVO[1] + CAN_R * (1 + .05 * math.sin(7 * a)) * math.sin(a))
         for a in [2 * math.pi * i / 64 for i in range(64)]]
clp = LineString(cloud + [cloud[0]]).intersection(box(T, 0, W - T, YF0))
for g_ in getattr(clp, 'geoms', [clp]):
    poly(v, 'A-COPA', 'canopy', list(g_.coords), closed=False)
circle(v, 'A-VEGETACION', 'trunk', OLIVO, 180, m='plant')

# ruta accesible (criterio)
ROUTE = unary_union([box(XR0, YF1, XR1, Y_X1), box(XR0, Y_X0, XBA1, Y_X1)])
for x in (XR0, XR1):
    line(v, 'A-RUTA', 'axis', (x, YF1), (x, Y_X0 if x == XR1 else Y_X1))
line(v, 'A-RUTA', 'axis', (XR1, Y_X0), (XBA1, Y_X0))

# lineas de corte A-A (mira +y) y B-B (mira -x)
line(v, 'A-CORTE', 'cutln', (-10 * k, Y_CUT), (W + 10 * k, Y_CUT))
for xa, xb_ in ((-17 * k, -11 * k), (W + 11 * k, W + 17 * k)):
    line(v, 'A-CORTE', 'cutend', (xa, Y_CUT), (xb_, Y_CUT))
    xm = (xa + xb_) / 2
    poly(v, 'A-CORTE', 'arrow_k', [(xm - 1.2 * k, Y_CUT + .5 * k), (xm + 1.2 * k, Y_CUT + .5 * k), (xm, Y_CUT + 2.8 * k)])
    text(v, 'A-CORTE', (xm, Y_CUT - 3.4 * k), 'A', size=2.6, weight=700, color=ACC, halo=False)
line(v, 'A-CORTE', 'cutln', (X_CUT, -3 * k), (X_CUT, L + 2 * k))
for ya, yb_ in ((-6 * k, -3 * k), (L + 2 * k, L + 5 * k)):
    line(v, 'A-CORTE', 'cutend', (X_CUT, ya), (X_CUT, yb_))
    ym = (ya + yb_) / 2
    poly(v, 'A-CORTE', 'arrow_k', [(X_CUT - .5 * k, ym - 1.2 * k), (X_CUT - .5 * k, ym + 1.2 * k), (X_CUT - 2.8 * k, ym)])
    text(v, 'A-CORTE', (X_CUT + 2.4 * k, ym - 1.0 * k), 'B', size=2.6, weight=700, color=ACC, halo=False)

# ---- cotas de planta
chain(v, 'A-COTAS', 'x', [0, GATE[0], GATE[1], W], -7 * k, ext=0, total=W, size=1.4)
chain(v, 'A-COTAS', 'x', [0, W], -13 * k, total=W, size=1.4)
line(v, 'A-COTAS', 'dim', (0, -.8 * k), (0, -14.2 * k)); line(v, 'A-COTAS', 'dim', (W, -.8 * k), (W, -14.2 * k))
chain(v, 'A-COTAS', 'y', [0, YF1, YK0, YKB0, L], -7 * k, side=-1, ext=0, total=L, size=1.4)
chain(v, 'A-COTAS', 'y', [0, L], -13 * k, side=-1, total=L, size=1.4)
line(v, 'A-COTAS', 'dim', (-.8 * k, 0), (-14.2 * k, 0)); line(v, 'A-COTAS', 'dim', (-.8 * k, L), (-14.2 * k, L))
chain(v, 'A-COTAS', 'y', [YF1, BOX_Y[0]] + BOX_Y[1:] + [BOX_Y[-1] + BOX_P, YK0], W + 7 * k, side=1, ext=W, total=YK0 - YF1, size=1.2)
chain(v, 'A-COTAS', 'y', [YK1, YBN1, YBN2, L - T], W + 7 * k, side=1, ext=W, total=L - T - YK1, size=1.2)
fx = [T, XBB, XAI, XBT, XST, XR1, XM1, XBA1, W - T]
chain(v, 'A-COTAS', 'x', fx, Y_X0 + 500, side=1, total=W - 2 * T, size=1.2)
yr = ROWS[3]
chain(v, 'A-COTAS', 'y', [yr - 750, yr - 400, yr + 400, yr + 750, ROWS[4] - 750], 7800, side=1, size=1.1)
chain(v, 'A-COTAS', 'x', [T, 1000, 2200, 4600, XK1], 15700 + DY, side=1, total=XK1 - T, size=1.2)

lab((1500, 5050), 'CAJA', size=1.3)
lab((2900, 5050), 'retiro', size=0.95, weight=400)
lab((1950, 4000), 'BODEGA', size=1.05)
lab((1950, 3760), 'terraza', size=0.9, weight=400)
lab((2800, 3820), 'P12', size=0.95, weight=500)
lab((500, 6550), 'barriles 2 °C', rot=90, size=0.95, weight=400)
lab((500, 10200), 'CONTRABARRA', rot=90, size=1.25)
lab((1300, 9700), 'PASO DE TRABAJO', rot=90, size=1.3)
lab((2120, 10400), 'BARRA', rot=90, size=1.3, color=BG if COLOR else INK, halo=not COLOR)
lab((2120, 5600), 'choperas', rot=90, size=0.95, weight=400, color=BG if COLOR else INK, halo=not COLOR)
lab((2200, 14750), 'garzones', rot=90, size=0.95, weight=400, color=BG if COLOR else INK, halo=not COLOR)
lab((3950, 9700), 'RUTA ACCESIBLE 1,50 · CRITERIO', rot=90, size=1.3, color=ACC)
lab((6075, 9700), 'MESAS FIJAS DE 4 · PEDESTAL ANCLADO', rot=90, size=1.1)
lab((7800, 7300), 'PASILLO BOXES 1,00', rot=90, size=1.1, weight=500)
lab((9125, BOX_Y[3] + BOX_P / 2), 'BOX', size=1.0)
lab((7250, 1750), 'TERRAZA · DECK', rot=90, size=1.3)
lab((7480, 1750), 'mobiliario móvil · toldo', rot=90, size=0.9, weight=400)
lab((1300, 1950), 'OLIVO', size=1.2)
lab((3950, 1500), 'ACCESO', size=1.4, rot=90)
lab((3950, 420), 'reja plegable', size=0.9, weight=400)
lab((3950, 700), 'cierre nocturno', size=0.9, weight=400)
lab((3950, 3900), 'P1', size=1.1, weight=500)
lab((-3.0 * k, 1250), 'calle', rot=90, size=1.2, weight=400, halo=False)
lab((2500, L + 2.6 * k), 'calle de servicio', size=1.2, weight=400, halo=False)

# ===================================================================
#  BIBLIOTECA DE MOBILIARIO EN CORTE (coordenada horizontal u, altura h)
# ===================================================================
H_CL, H_BM, H_RF, H_KC = 3600, 3900, 4050, 2700
H_TOP = 760


def chair_front(s, uc, cut_seat=False, ly='S-VISTA2'):
    """Silla vista de frente (respaldo detras del asiento)."""
    for d_ in (-1, 1):
        rect(s, ly, 'seen_bg', uc + d_ * 195 - 15, 0, uc + d_ * 195 + 15, 860, m='chair')       # postes traseros
    rect(s, ly, 'seen_bg', uc - 210, 640, uc + 210, 860, 30, m='chair')                         # respaldo curvo
    line(s, ly, 'seen', (uc - 180, 820), (uc + 180, 820))
    for d_ in (-1, 1):
        rect(s, ly, 'seen_bg', uc + d_ * 200 - 18, 0, uc + d_ * 200 + 18, 430, m='chair')       # patas delanteras
    line(s, ly, 'seen', (uc - 185, 150), (uc + 185, 150))
    if cut_seat:
        rect(s, 'S-CORTADO', 'fcut', uc - 225, 430, uc + 225, 470, m='chair')
    else:
        rect(s, ly, 'seen_bg', uc - 225, 430, uc + 225, 470, 12, m='chair')


def chair_side(s, ua, ub, back_at_a=True, ly='S-VISTA2'):
    """Silla de perfil: asiento ua..ub, respaldo en el lado exterior."""
    bu = ua if back_at_a else ub
    fu = ub if back_at_a else ua
    sg = 1 if back_at_a else -1
    poly(s, ly, 'seen_bg', [(bu, 0), (bu + sg * 30, 0), (bu + sg * 40, 860), (bu + sg * 5, 860)], m='chair')   # pata/poste trasero
    rect(s, ly, 'seen_bg', min(fu, fu - sg * 30), 0, max(fu, fu - sg * 30), 430, m='chair')                  # pata delantera
    rect(s, ly, 'seen_bg', min(ua, ub), 430, max(ua, ub), 470, 12, m='chair')                                  # asiento
    poly(s, ly, 'seen_bg', [(bu + sg * 15, 560), (bu + sg * 45, 560), (bu + sg * 55, 840), (bu + sg * 25, 840)], m='chair')
    line(s, ly, 'seen', (min(ua, ub) + 30, 160), (max(ua, ub) - 30, 160))


def table_cut(s, u0, u1, top_m='ply'):
    """Mesa fija cortada: cubierta, sobrecubierta, columna y placa anclada."""
    uc = (u0 + u1) / 2
    rect(s, 'S-CORTADO', 'fcut', uc - 300, 0, uc + 300, 15, m='steel_k')                 # placa base
    poly(s, 'S-CORTADO', 'fcut', [(uc - 120, 15), (uc + 120, 15), (uc + 45, 90), (uc - 45, 90)], m='steel_k')
    rect(s, 'S-CORTADO', 'fcut', uc - 40, 90, uc + 40, H_TOP - 70, m='steel_k')          # columna
    rect(s, 'S-CORTADO', 'fcut', uc - 260, H_TOP - 70, uc + 260, H_TOP - 40, m='steel_k')  # cruceta
    rect(s, 'S-CORTADO', 'fcut', u0, H_TOP - 40, u1, H_TOP, m='ply')                     # cubierta 40
    for du in (-220, 220):                                                               # anclajes quimicos
        line(s, 'S-CORTADO', 'hidden', (uc + du, 0), (uc + du, -110))


def table_seen(s, u0, u1, ly='S-VISTA'):
    uc = (u0 + u1) / 2
    rect(s, ly, 'seen_bg', uc - 300, 0, uc + 300, 15, m='steel_k')
    rect(s, ly, 'seen_bg', uc - 40, 15, uc + 40, H_TOP - 40, m='steel_k')
    rect(s, ly, 'seen_bg', u0, H_TOP - 40, u1, H_TOP, m='ply')


def stool_cut(s, uc):
    rect(s, 'S-CORTADO', 'fcut', uc - 210, 0, uc + 210, 15, m='steel_k')
    poly(s, 'S-CORTADO', 'fcut', [(uc - 130, 15), (uc + 130, 15), (uc + 30, 70), (uc - 30, 70)], m='steel_k')
    rect(s, 'S-CORTADO', 'fcut', uc - 25, 70, uc + 25, 690, m='steel_k')
    line(s, 'S-VISTA2', 'seen', (uc - 170, 300), (uc + 170, 300))
    for d_ in (-1, 1):
        rect(s, 'S-CORTADO', 'fcut', uc + d_ * 170 - 12, 288, uc + d_ * 170 + 12, 312, m='brass')
    rect(s, 'S-CORTADO', 'fcut', uc - 170, 680, uc + 170, 700, m='steel_k')
    rect(s, 'S-CORTADO', 'fcut', uc - 190, 700, uc + 190, 770, 25, m='seat')


def stool_seen(s, uc, ly='S-VISTA2'):
    rect(s, ly, 'seen_bg', uc - 210, 0, uc + 210, 15, m='steel_k')
    rect(s, ly, 'seen_bg', uc - 25, 15, uc + 25, 700, m='steel_k')
    rect(s, ly, 'seen_bg', uc - 170, 290, uc + 170, 310, m='brass')
    rect(s, ly, 'seen_bg', uc - 190, 700, uc + 190, 770, 25, m='seat')


def pendant(s, uc, hb, ly='S-VISTA'):
    line(s, ly, 'seen', (uc, H_CL), (uc, hb + 200))
    poly(s, ly, 'seen_bg', [(uc - 55, hb + 200), (uc + 55, hb + 200), (uc + 190, hb + 20), (uc + 190, hb),
                            (uc - 190, hb), (uc - 190, hb + 20)], m='pend')


def bottles(s, u0, u1, hs, ly='S-VISTA', step=110, seed=1):
    import random as _r
    rg = _r.Random(seed)
    u = u0 + 40
    while u + 80 < u1:
        hb = rg.choice((260, 280, 300, 230))
        w_ = rg.choice((70, 75, 80))
        mm = rg.choice(('bottle', 'bottle', 'bottle_g', 'bottle_c'))
        poly(s, ly, 'seen_bg', [(u, hs), (u + w_, hs), (u + w_, hs + hb * .62), (u + w_ / 2 + 14, hs + hb * .78),
                                (u + w_ / 2 + 14, hs + hb), (u + w_ / 2 - 14, hs + hb), (u + w_ / 2 - 14, hs + hb * .78),
                                (u, hs + hb * .62)], m=mm)
        u += step + rg.choice((0, 0, 20, 60))


def person_at(s, nombre, xc, flip=False, ly='S-PERSONAS'):
    sg = -1 if flip else 1
    for ring in SIL[nombre]['rings']:
        poly(s, ly, 'person', [(xc + sg * x, y) for x, y in ring], m='person')


SIL = json.load(open(os.path.join(HERE, 'personas', 'siluetas.json')))

# ===================================================================
#  CORTE A-A (x, h) 1:50. Mira hacia el fondo (+y), por la 3a fila de mesas.
# ===================================================================
s = SEC
k = s.k
for i in range(-10, 90):
    x0 = i * 150
    c = LineString([(x0, -450), (x0 + 300, -150)]).intersection(box(T, -450, W - T, -150))
    if not c.is_empty and c.geom_type == 'LineString':
        line(s, 'S-TERRENO', 'ground', *list(c.coords))
rect(s, 'S-CORTADO', 'slab', T, -150, W - T, 0, m='slab')
for x0 in (0, W - T):
    rect(s, 'S-MURO', 'wall', x0, -450, x0 + T, H_RF + 250, m='brick')
rect(s, 'S-CORTADO', 'slab', T, H_BM, W - T, H_RF, m='slab')
rect(s, 'S-VISTA', 'seen_bg', T, H_CL, W - T, H_BM)                                 # viga en vista
# fondo en vista: muro cocina (y = YK0) con pasaplatos, P3, ventana de retiro y P4
for a, b, h0, h1 in ((300, 1300, 900, 1500), (5500, 6300, 900, 1500)):
    rect(s, 'S-VISTA', 'seen', a, h0, b, h1)
for a, b in ((1500, 2400), (7100, 8000)):
    rect(s, 'S-VISTA', 'seen', a, 0, b, 2100)
rect(s, 'S-VISTA', 'seen_bg', XBT, 0, XBT + 100, H_CL, m='part')                    # tabique despacho
rect(s, 'S-VISTA', 'seen', 3400, 2350, 5300, 3050)                                  # letrero
# boxes: respaldo en vista del box siguiente
# contrabarra: repisas con botellas (en vista)
for hs in (1500, 1900, 2300):
    bottles(s, T + 10, 500, hs + 30, seed=hs)
# personas
person_at(s, 'barman', 1300)
person_at(s, 'clienta_barra', 3420, flip=True)
person_at(s, 'amigas', 4150)
person_at(s, 'cliente', 7800, flip=True)
# contrabarra cortada: mueble bajo refrigerado (camara de barriles), cubierta y repisas
poly(s, 'S-CORTADO', 'fcut', [(T, 0), (XBB - 60, 0), (XBB - 60, 100), (XBB - 20, 100), (XBB - 20, 900), (T, 900)], m='steel_k')
rect(s, 'S-CORTADO', 'fcut', T, 900, XBB, 940, m='bartop')
line(s, 'S-CORTADO', 'fine', (T + 60, 500), (XBB - 80, 500))
for hs in (1500, 1900, 2300):
    rect(s, 'S-CORTADO', 'fcut', T, hs, 500, hs + 30, m='shelf')
    line(s, 'S-VISTA', 'seen', (T, hs - 20), (480, hs - 20))
# barra cortada: modulo de trabajo, cuerpo con listones, cubierta, apoyapies y torre de choperas
rect(s, 'S-CORTADO', 'fcut', XAI + 30, 100, 2100, 850, m='steel')                  # bajo barra (lavavasos / hielo)
rect(s, 'S-CORTADO', 'fcut', XAI, 850, 2100, 890, m='steel')
poly(s, 'S-CORTADO', 'fcut', [(2100, 100), (2420, 100), (2420, 0), (X_BODY, 0), (X_BODY, 1060), (2100, 1060)], m='barbody')
for xs in range(2150, X_BODY, 80):
    line(s, 'S-CORTADO', 'fine', (xs, 130), (xs, 1030))
rect(s, 'S-CORTADO', 'fcut', 1980, 1060, XBT, 1100, m='bartop')
poly(s, 'S-CORTADO', 'fcut', [(X_BODY, 200), (X_BODY + 60, 200), (X_BODY + 60, 215), (X_BODY, 215)], m='brass')
circle(s, 'S-CORTADO', 'fcut', (X_BODY + 85, 210), 25, m='brass')
rect(s, 'S-VISTA', 'seen_bg', 2110, 1100, 2190, 1520, m='steel')                     # torre de choperas
for hh in (1320, 1420):
    rect(s, 'S-VISTA', 'seen_bg', 2190, hh, 2290, hh + 25, m='steel')
    rect(s, 'S-VISTA', 'seen_bg', 2250, hh + 25, 2280, hh + 140, m='brass')
stool_cut(s, 2900)
pendant(s, 2200, 2150)
# mesas fijas cortadas por el eje, sillas del otro lado en vista
for x0, x1 in TABLE_X:
    xc = (x0 + x1) / 2
    for du in (-275, 275):
        chair_front(s, xc + du)
    table_cut(s, x0, x1)
    pendant(s, xc, 1550)
# box: banqueta cortada a lo largo y respaldo capitone en vista
rect(s, 'S-VISTA', 'seen_bg', XBA1, 450, XBO1, 1100, m='leather')
for xs in range(XBA1 + 150, XBO1, 150):
    line(s, 'S-VISTA', 'seen', (xs, 480), (xs, 1070))
rect(s, 'S-VISTA', 'seen_bg', XBA1, 1100, XBO1, 1140, m='bartop')
rect(s, 'S-CORTADO', 'fcut', XBA1 + 40, 0, XBO1, 340, m='bartop')
rect(s, 'S-CORTADO', 'fcut', XBA1, 340, XBO1, 450, 40, m='leather')
line(s, 'S-VISTA', 'seen', (XBO1 - 60, 1500), (XBO1 - 60, 1750))
poly(s, 'S-VISTA', 'seen_bg', [(XBO1, 1580), (XBO1 - 160, 1620), (XBO1 - 160, 1760), (XBO1, 1800)], m='pend')  # aplique
chain(s, 'S-COTAS', 'x', [0, T, XBB, XAI, XBT, XST, XR1, XM1, XBA1, W - T, W], -850, side=-1, ext=-450, total=W, size=1.4)
chain(s, 'S-COTAS', 'y', [0, 1100, H_CL, H_BM, H_RF], -7 * k, side=-1, ext=0, total=H_RF, size=1.4)
chain(s, 'S-COTAS', 'y', [0, 450, H_TOP, 1140, H_CL], W + 7 * k, side=1, ext=W, total=H_CL, size=1.4)


def slab_(p, s_, size=1.3, view=None, **kw):
    text(view or s, 'S-TEXTO', p, s_, size=size, valign='mid', **kw)


slab_((500, 1200), 'contrabarra · barriles')
slab_((2200, 1800), 'barra +1,10')
slab_((2900, 1000), 'piso alto +0,77', size=1.1, color=INK2)
slab_((3950, 2120), 'ruta 1,50', color=ACC)
slab_((6075, 2050), 'mesas fijas 1,10 × 0,80 · pedestal anclado')
slab_((9050, 1350), 'box en cuero')
slab_((4350, 3300), 'letrero luminoso', size=1.2, color=INK2)
slab_((1600, 3300), 'despacho · pasaplatos', size=1.2, color=INK2)
slab_((6075, 3300), 'lámparas colgantes', size=1.2, color=INK2)
slab_((7550, 2300), 'baños', size=1.2, color=INK2)
slab_((W / 2, H_RF + 400), 'cubierta panel aislado sobre vigas de acero a la vista', size=1.25, color=INK2)
slab_((330, -300), 'NPT ±0,00', size=1.1, anchor='start')
text(s, 'S-TEXTO', (100, 1900), 'medianero', size=1.1, rot=90, valign='mid', color=BG, halo=False)
text(s, 'S-TEXTO', (W - 100, 1900), 'medianero', size=1.1, rot=90, valign='mid', color=BG, halo=False)

# ===================================================================
#  CORTE B-B (y, h) 1:100. Longitudinal por la 1a columna de mesas; mira hacia la barra (-x).
# ===================================================================
b_ = LON
k = b_.k
for i in range(-10, 175):
    x0 = i * 150
    c = LineString([(x0, -450), (x0 + 300, -150)]).intersection(box(0, -450, L, -150))
    if not c.is_empty and c.geom_type == 'LineString':
        line(b_, 'S-TERRENO', 'ground', *list(c.coords))
rect(b_, 'S-CORTADO', 'slab', TF, -150, YF0, -60, m='slab')
rect(b_, 'S-CORTADO', 'fcut', DECK[1], -60, DECK[3], 0, m='deck')
rect(b_, 'S-CORTADO', 'slab', YF0, -150, L - T, 0, m='slab')
# ---- fondo en vista: contrabarra con botellas sobre la barra, bodega de terraza, despacho
rect(b_, 'S-VISTA', 'seen_bg', YF1, 0, Y_CAJA0, H_CL, m='part')                     # tabique bodega terraza
rect(b_, 'S-VISTA', 'seen_bg', 3750, 0, 4550, 2100, m='door')                        # P12 cerrada
for hs in (1500, 1900, 2300):
    line(b_, 'S-VISTA', 'seen', (YB0 + 200, hs), (YB1 - 300, hs))
    bottles(b_, YB0 + 220, YB1 - 320, hs, step=150, seed=hs)
rect(b_, 'S-VISTA', 'seen_bg', YB1, 0, YK0, H_CL, m='part')                          # tabique despacho
rect(b_, 'S-VISTA', 'seen_bg', 9900 + DY, 0, 10800 + DY, 2100, m='door')            # P2
# cocina en vista
rect(b_, 'S-VISTA', 'seen_bg', 12000 + DY, 0, 15500 + DY, 900, m='steel')            # linea caliente
rect(b_, 'S-VISTA', 'seen_bg', YK1, 0, 11850 + DY, 900, m='steel')                   # emplatado
rect(b_, 'S-VISTA', 'seen_bg', YK1, 1450, 11850 + DY, 1490, m='steel')               # repisa calor
poly(b_, 'S-VISTA', 'seen_bg', [(11950 + DY, 2000), (15000 + DY, 2000), (15000 + DY, 2450), (14700 + DY, H_KC),
                                (12250 + DY, H_KC), (11950 + DY, 2450)], m='steel')   # campana
rect(b_, 'S-VISTA', 'seen_bg', 13300 + DY, H_KC, 13700 + DY, H_RF + 400, m='steel')   # ducto
rect(b_, 'S-VISTA', 'seen_bg', 12600 + DY, 0, 14100 + DY, 900, m='steel')            # isla
line(b_, 'S-VISTA', 'seen', (12650 + DY, 220), (14050 + DY, 220))
rect(b_, 'S-VISTA', 'seen_bg', YKB1, 0, L - T, H_KC, m='part')                       # tabique vestidor
rect(b_, 'S-VISTA', 'seen_bg', 16900 + DY, 0, 17600 + DY, 2100, m='door')            # P11
# terraza en vista: jardinera y olivo
rect(b_, 'S-VISTA', 'seen_bg', JT[0][1], 0, JT[2][1], 450, m='steel_k')
if not COLOR:
    tree = [(OLIVO[1] + 1500 * math.cos(a) * (1 + .06 * math.sin(9 * a)), 2900 + 1150 * math.sin(a) * (1 + .06 * math.sin(9 * a)))
            for a in [2 * math.pi * i / 72 for i in range(72)]]
    poly(b_, 'S-VISTA', 'canopy', tree)
    for d_ in (-60, 60):
        line(b_, 'S-VISTA', 'seen', (OLIVO[1] + d_, 450), (OLIVO[1] + d_ * 2, 1900))
person_at(b_, 'barman', 9200)
# barra y caja en vista
rect(b_, 'S-VISTA2', 'seen_bg', Y_CAJA0, 0, YB0, 1100, m='bartop')
rect(b_, 'S-VISTA2', 'seen_bg', YB0, 100, YB1, 1060, m='barbody')
rect(b_, 'S-VISTA2', 'seen_bg', YB0 + 30, 0, YB1, 100, m='steel_k')
for us in range(YB0 + 150, YB1, 150):
    line(b_, 'S-VISTA2', 'seen', (us, 130), (us, 1030))
rect(b_, 'S-VISTA2', 'seen_bg', YB0, 1060, YB1, 1100, m='bartop')
rect(b_, 'S-VISTA2', 'seen_bg', YB0, 190, Y_WS, 230, m='brass')                       # apoyapies
rect(b_, 'S-VISTA2', 'seen_bg', TAPS[0], 1100, TAPS[-1], 1450, m='steel')            # choperas
for y in TAPS:
    rect(b_, 'S-VISTA2', 'seen_bg', y - 15, 1250, y + 15, 1400, m='brass')
rect(b_, 'S-VISTA2', 'seen_bg', 4850, 1100, 5100, 1350, m='steel_k')                 # POS
for y in STOOLS_BAR:
    stool_seen(b_, y)
person_at(b_, 'amigas', 16350, ly='S-VISTA2')
person_at(b_, 'cliente', 2950, flip=True, ly='S-VISTA2')
# mesas fijas: sillas en vista (perfil) y mesas cortadas
for yc in ROWS:
    chair_side(b_, yc - 750, yc - 300, back_at_a=True)
    chair_side(b_, yc + 300, yc + 750, back_at_a=False)
    table_cut(b_, yc - TD / 2, yc + TD / 2)
    pendant(b_, yc, 1550, ly='S-VISTA2')
# terraza: sillas cortadas del deck (respaldo en vista), toldo y reja
for cr in TC_RECTS:
    if cr[0] <= X_CUT <= cr[2]:
        rect(b_, 'S-VISTA2', 'seen_bg', cr[1] + 20, 470, cr[3] - 20, 860, 30, m='chair')
        for d_ in (cr[1] + 25, cr[3] - 25):
            rect(b_, 'S-VISTA2', 'seen_bg', d_ - 15, 0, d_ + 15, 430, m='chair')
        rect(b_, 'S-CORTADO', 'fcut', cr[1], 430, cr[3], 470, m='chair')
poly(b_, 'S-CORTADO', 'fcut', [(YF0, 2760), (400, 2360), (400, 2320), (YF0, 2720)], m='barbody')
rect(b_, 'S-CORTADO', 'fcut', 380, 2140, 420, 2360, m='barbody')
line(b_, 'S-VISTA', 'seen', (YF0, 2250), (900, 2400))
rect(b_, 'S-CORTADO', 'wall', 0, -150, TF, 450, m='wall')
rect(b_, 'S-CORTADO', 'fcut', 55, 450, 95, 1600, m='steel_k')
# fachada, muros y cubierta cortados
rect(b_, 'S-CORTADO', 'fcut', YF0, 0, YF1, 50, m='steel_k')
rect(b_, 'S-CORTADO', 'glass', YF0 + 50, 50, YF1 - 50, 2750, m='glass')
rect(b_, 'S-CORTADO', 'fcut', YF0, 2750, YF1, 2800, m='steel_k')
rect(b_, 'S-MURO', 'wall', YF0, 2800, YF1, H_RF + 250, m='brick')
rect(b_, 'S-CORTADO', 'slab', YF1, H_BM, L - T, H_RF, m='slab')
for u0, u1, hh in ((YK0, YK1, H_BM), (YKB0, YKB1, H_BM)):
    rect(b_, 'S-MURO', 'wall', u0, 0, u1, hh, m='wall')
rect(b_, 'S-MURO', 'wall', L - T, -450, L, H_RF + 250, m='brick')
rect(b_, 'S-CORTADO', 'fcut', YK1, H_KC, YKB0, H_KC + 40, m='slab')                  # cielo lavable cocina
rect(b_, 'S-CORTADO', 'fcut', YKB1, H_KC, L - T, H_KC + 40, m='slab')
rect(b_, 'S-CORTADO', 'fcut', YK1, 0, 11850 + DY, 880, m='steel')                     # lavado cortado
rect(b_, 'S-CORTADO', 'fcut', 15200 + DY, 0, YKB0, 800, m='bin')                      # basura
rect(b_, 'S-CORTADO', 'fcut', YKB1, 780, 16400 + DY, 850, m='sanit')                  # lavamanos personal
chain(b_, 'S-COTAS', 'x', [0, YF0, YF1, Y_X0, YK0, YKB0, L], -850, side=-1, ext=-450, total=L, size=1.3)
chain(b_, 'S-COTAS', 'y', [0, 1100, H_KC, H_CL, H_RF], -7 * k, side=-1, ext=0, total=H_RF, size=1.3)
slab_((1800, 3300), 'TERRAZA', size=1.3, view=b_, weight=600)
slab_((1900, 1900), 'toldo retráctil', size=1.1, view=b_, color=INK2)
slab_((3475, -1150), 'fachada', size=1.05, view=b_, color=INK2)
slab_((9600, 3150), 'COMEDOR · mesas fijas de 4 y barra de 10 m en vista', size=1.3, view=b_, weight=600)
slab_((14750, 1260), 'estación garzones', size=1.05, view=b_, color=INK2)
slab_((16400, 3150), 'despacho', size=1.1, view=b_, color=INK2)
slab_((19500, 3150), 'COCINA', size=1.3, view=b_, weight=600)
slab_((19800, 1500), 'isla · línea caliente', size=1.05, view=b_, color=INK2)
slab_((22950, 3150), 'personal', size=1.1, view=b_, color=INK2)
slab_((L / 2, H_RF + 600), 'cubierta panel aislado · cielo lavable h 2,70 en cocina', size=1.2, view=b_, color=INK2)
slab_((TF + 80, -320), 'NPT ±0,00', size=1.05, view=b_, anchor='start')

# ===================================================================
#  DIAGRAMA DE FLUJOS 1:400
# ===================================================================
d = DIA
for pw in walls:
    poly(d, 'D-DIAGRAMA', 'd_wall', pw)
for g_ in (box(T, YK0, W - T, YK1), box(XK1, YK1, XK2, L - T), box(T, YKB0, XK1, YKB1), box(XK2, YBN1, W - T, YBN2),
           box(T, YF0, W - T, YF1)):
    rect(d, 'D-DIAGRAMA', 'd_wall', *g_.bounds)
for r_ in [(T, Y_CAJA0, XBT, YB0), (XAI, YB0, XBT, YB1), (T, YB0, XBB, YB1), (2200, 12600 + DY, 4600, 14100 + DY),
           (T, 12000 + DY, 1000, 15500 + DY), (T, YF1, BT[2] + 100, Y_CAJA0), DECK] + \
        [(XBA1, y, XBO1, y + BOX_P) for y in BOX_Y] + MT_RECTS:
    rect(d, 'D-DIAGRAMA', 'd_obj', *r_)
SHARE = box(XBT + 100, Y_X0, XBA1, Y_X1)
poly(d, 'D-FLUJOS', 'd_share', list(SHARE.exterior.coords)[:-1])


def flow(style, pts, arrow=True):
    poly(d, 'D-FLUJOS', style, pts, closed=False)
    if arrow:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        L_, w_ = 2.0 * d.k, 0.85 * d.k
        bx_, by_ = x2 - L_ * math.cos(a), y2 - L_ * math.sin(a)
        nx, ny = -math.sin(a) * w_, math.cos(a) * w_
        poly(d, 'D-FLUJOS', {'d_srv': 'arrow_g', 'd_rep': 'arrow_a', 'd_night': 'arrow_n'}.get(style, 'arrow_k'),
             [(x2, y2), (bx_ + nx, by_ + ny), (bx_ - nx, by_ - ny)])
flow('d_pub', [(3950, -1200), (3950, 16400), (7550, 16400), (7550, 18300)])
flow('d_pub', [(3950, 5050), (2700, 5050)])
flow('d_srv', [(800, 18300), (800, 16700), (3300, 16700), (7650, 16700), (7650, 4300)])
flow('d_srv', [(3300, 16700), (3300, 14500)])
flow('d_ret', [(7950, 4300), (7950, 16100), (5900, 16100), (5900, 17500)])
flow('d_night', [(8500, 1300), (4400, 1300), (4400, 4150), (2500, 4150)])
flow('d_rep', [(8600, L + 1200), (8600, 15450 + DY), (5200, 15450 + DY), (3200, 15450 + DY), (3200, 16700 + DY)])
flow('d_rep', [(5200, 15450 + DY), (1300, 15450 + DY), (1300, 16600 + DY)])

# ===================================================================
#  LAMINA
# ===================================================================
g = SHEET
rect(g, 'L-MARCO', 'frame', 8, 8, 412, 289)
def T_(p, s_, size=2.0, anchor='start', weight=400, color=INK, rot=0, ls=0, fam=None):
    text(g, 'L-TEXTO', p, s_, size=size, anchor=anchor, weight=weight, color=color, rot=rot, halo=False, ls=ls, fam=fam)
T_((18, 18), 'PLANTA GENERAL', 4.0, weight=700, color=ACC, ls=0.4, fam=FCOND)
T_((58, 18), 'ESCALA 1:100 · corte a h ≈ 1,20 m', 1.9, color=INK2)
T_((158, 18), 'CORTE B–B · LONGITUDINAL', 4.0, weight=700, color=ACC, ls=0.4, fam=FCOND)
T_((222, 18), 'ESCALA 1:100 · mira hacia la barra', 1.9, color=INK2)
T_((158, 102), 'CORTE A–A', 4.0, weight=700, color=ACC, ls=0.4, fam=FCOND)
T_((158, 107.5), 'TRANSVERSAL', 2.4, weight=700, color=INK, ls=0.3, fam=FCOND)
T_((158, 112), 'ESCALA 1:50', 1.8, color=INK2)
T_((158, 115), 'mira al fondo', 1.6, color=INK2)
T_((158, 120), 'mobiliario', 1.5, weight=600, color=INK)
for i, t_ in enumerate(('• mesa fija con', '  pedestal de acero', '  anclado al piso', '• silla apilable', '  de acero negro',
                        '• piso alto con', '  aro de bronce', '• box en cuero', '  capitoné')):
    T_((158, 123.3 + i * 2.6), t_, 1.35, color=INK2)
line(g, 'L-MARCO', 'rule', (152, 8), (152, 289))
line(g, 'L-MARCO', 'rule', (152, 88), (412, 88))
line(g, 'L-MARCO', 'rule', (152, 205), (412, 205))
line(g, 'L-MARCO', 'rule', (238, 205), (238, 289))
line(g, 'L-MARCO', 'rule', (324, 205), (324, 289))
T_((158, 212), 'FLUJOS', 3.0, weight=700, color=ACC, ls=0.3, fam=FCOND)
T_((174, 212), '1:400', 1.6, color=INK2)
lx0, ly = 194, 219
for st_, t1, t2 in (('d_pub', 'Público', 'acceso › caja › mesas › baños'),
                    ('d_srv', 'Servicio a mesa', 'pasaplatos › P2 › mesas y boxes'),
                    ('d_ret', 'Retiro de vajilla', 'mesas › ventana de retiro'),
                    ('d_rep', 'Abastecimiento', 'calle de servicio › patio'),
                    ('d_night', 'Cierre nocturno', 'terraza › P1 › bodega')):
    line(g, 'D-TEXTO', st_, (lx0, ly), (lx0 + 6, ly))
    T_((lx0 + 8, ly + .6), t1, 1.6, weight=600)
    T_((lx0 + 8, ly + 3.0), t2, 1.25, color=INK2)
    ly += 7.6
rect(g, 'D-TEXTO', 'd_share', lx0, ly - 1.5, lx0 + 6, ly + 1.5)
rect(g, 'D-TEXTO', 'rule', lx0, ly - 1.5, lx0 + 6, ly + 1.5)
T_((lx0 + 8, ly + .6), 'Tramo compartido', 1.6, weight=600)
T_((lx0 + 8, ly + 3.0), 'pasillo transversal', 1.25, color=INK2)
for i in range(5):
    rect(g, 'D-TEXTO', 'gfill' if i % 2 == 0 else 'rule', 194 + i * 2.5, 283, 194 + (i + 1) * 2.5, 284)
T_((194, 287), '0', 1.2, anchor='middle'); T_((206.5, 287), '5 m', 1.2, anchor='middle')

# superficies
A = lambda g_: g_.area / 1e6
a_bt = A(box(*BT))
a_com = A(dining) - a_bt - A(box(BT[2], YF1, BT[2] + 100, Y_CAJA0)) - A(box(T, BT[3], BT[2], Y_CAJA0))
a_ter = A(terr)
a_coc = A(kitchen) + A(expo)
a_apo = A(box(T, YKB1, 2200, L - T)) + A(box(2350, YKB1, 4000, L - T)) + A(box(4150, YKB1, XK1, L - T)) + a_bt
a_ban, a_pat = A(baths), A(patio)
n_bar, n_mes, n_box, n_ter = len(STOOLS_BAR), len(MC_RECTS), 4 * len(BOX_Y), len(TC_RECTS)
seats = n_bar + n_mes + n_box + n_ter
r_com = a_com / (a_com + a_coc + a_apo)
AREAS = dict(comedor=a_com, terraza=a_ter, cocina=a_coc, apoyo=a_apo, banos=a_ban, patio=a_pat, puestos=seats, ratio=r_com)

nx, ny = 242, 211
def block(title, lines_, y, x=nx):
    T_((x, y), title, 2.1, weight=700, color=ACC, ls=0.25, fam=FCOND)
    y += 3.2
    for ln in lines_:
        bullet, txt = (ln[0], ln[1:]) if ln[:1] in '•' else ('', ln)
        if bullet:
            T_((x, y), '•', 1.6, color=AMB)
        T_((x + 1.8, y), txt.strip(), 1.38)
        y += 2.32
    return y + 1.1
f1 = lambda a: f'{a:.1f}'.replace('.', ',')
y_ = block('PROGRAMA Y CAPACIDAD', [
    f'• {seats} puestos sentados: {n_bar} barra · {n_mes} mesas · {n_box} boxes · {n_ter} terraza',
    f'• Comedor y barra {f1(a_com)} m² · terraza {f1(a_ter)} m²',
    f'• Cocina y despacho {f1(a_coc)} m² · apoyo {f1(a_apo)} m² · baños {f1(a_ban)} m²',
    f'• Comedor / producción {round(100 * r_com)} / {100 - round(100 * r_com)} (referencia 60/40 a 75/25)'], ny)
y_ = block('DISEÑO Y OPERACIÓN', [
    f'• {len(MT_RECTS)} mesas fijas de 4 (1,10 × 0,80) con pedestal anclado;',
    '  filas cada 2,10 m: 0,60 libre entre respaldos.',
    '• Ruta de 1,50 del acceso a los baños sin invasión; pasillo de boxes 1,00.',
    '• Caja en la cabecera de la barra: pedido, pago y take-away',
    '  sin entrar al comedor.',
    '• Fin de barra = estación de garzones, junto a P2 y al pasaplatos.',
    '• Barriles en cámara bajo la contrabarra, frente a las choperas.',
    '• Cocina lineal: cámara › refrigerado › plancha › armado › pasaplatos;',
    '  vajilla por ventana de retiro; residuos y personal por el patio.',
    f'• Terraza móvil: {N_MESAS_T} mesas plegables y {N_SILLAS_T} sillas apilables. Al',
    '  cierre entran por P1 a la bodega de terraza; toldo y reja se cierran.'], y_)
y_ = block('VERIFICACIONES PENDIENTES', [
    '• OGUC: carga de ocupación, evacuación y artefactos sanitarios',
    f'  para {seats} puestos (probable ampliación de baños).',
    '• Accesibilidad DS 50 · reglamento sanitario de alimentos.',
    '• Estructura, extracción de humos, clima y acústica.'], y_)
GUARD_NOTES_BOTTOM = y_

# rotulo claro con la paleta de la marca
X0 = 328
T_((X0, 216), NOMBRE, 9.2, weight=800, color=ACC, ls=0.6, fam=FCOND)
T_((X0, 221.2), 'Hamburguesas y cerveza artesanal · interiorismo', 1.7, color=INK)
rect(g, 'L-MARCO', 'gfill', X0, 223, 408, 227.6)
text(g, 'L-TEXTO', (368, 226.1), 'ANTEPROYECTO CONCEPTUAL · NO CONSTRUIDO', size=1.75, anchor='middle',
     weight=700, color=BG, halo=False, ls=0.12)
T_((X0, 230.6), 'Propuesta especulativa de portafolio, no encargada por el local.', 1.3, color=INK2)
T_((X0, 233.0), f'Recinto supuesto de {fmt(W)} × {fmt(L)} m ({round(W * L / 1e6)} m²) entre medianeros.', 1.3, color=INK2)
for i, (st_, nm_, hx_, tc_) in enumerate((('gfill', 'rojo vino', '#8C2A22', BG), ('afill', 'ámbar', '#E2A12B', INK),
                                          ('kfill', 'negro', '#1B1A19', BG), ('cfill', 'crema', '#EFE7DA', INK))):
    x_ = X0 + i * 20
    rect(g, 'L-MARCO', st_, x_, 235.2, x_ + 19.4, 240.2)
    T_((x_ + 1.2, 238.4), nm_, 1.25, weight=600, color=tc_)
    T_((x_ + 1.2, 242.6), hx_, 1.15, color=INK2)
T_((X0, 247), 'Paleta de materiales' if COLOR else 'Simbología', 1.6, weight=700, color=ACC)
sy = 250.2
if COLOR:
    MATS = (('floor', 'hormigón pulido'), ('bartop', 'madera oscura'), ('barbody', 'barra rojo vino'),
            ('leather', 'cuero ámbar'), ('ply', 'contrachapado'), ('steel_k', 'acero negro'),
            ('kitchen', 'baldosa cocina'), ('bath', 'terrazo baños'), ('deck', 'deck terraza'))
    for i, (mk, lbl_) in enumerate(MATS):
        cx_, cy_ = X0 + (i % 3) * 27, sy + (i // 3) * 3.0
        rect(g, 'L-MARCO', 'fine', cx_, cy_ - 1.3, cx_ + 3.6, cy_ + 0.4, m=mk)
        T_((cx_ + 4.6, cy_ + 0.2), lbl_, 1.25)
else:
    for i, (st_, lbl_) in enumerate((('wall', 'muro cortado'), ('med', 'mobiliario'), ('proj', 'campana · toldo'),
                                     ('axis', 'ruta (criterio)'), ('canopy', 'copa del olivo'), ('hidden', 'bajo cubierta'))):
        cx_, cy_ = X0 + (i % 3) * 27, sy + (i // 3) * 3.0
        if st_ == 'wall':
            rect(g, 'L-MARCO', 'kfill', cx_, cy_ - 1.1, cx_ + 5, cy_ + 0.3)
        else:
            line(g, 'L-MARCO', st_, (cx_, cy_ - 0.4), (cx_ + 5, cy_ - 0.4))
        T_((cx_ + 6.2, cy_ + 0.2), lbl_, 1.25)
fields = [('LÁMINA', 'Planta · cortes A–A y B–B · flujos'), ('ESCALAS', '1:100 · 1:50 · 1:400'),
          ('FORMATO', 'A3 horizontal · al 100 %'), ('FECHA', 'diciembre 2026 · v02' + (' · ilustrada' if COLOR else ''))]
for i, (lbl_, val) in enumerate(fields):
    fx_, fy_ = X0 + (i % 2) * 42, 261 + (i // 2) * 5.6
    T_((fx_, fy_), lbl_, 1.2, weight=700, color=ACC, ls=0.2)
    T_((fx_, fy_ + 2.4), val, 1.35)
for j, (sc_, n_, lbl_, yy) in enumerate(((100, 4, '1:100', 276), (50, 2, '1:50', 284))):
    T_((X0, yy - 1.2), lbl_, 1.2, weight=700, color=ACC)
    seg = 1000 / sc_
    for i in range(n_ * (2 if sc_ == 50 else 1)):
        w_ = seg / (2 if sc_ == 50 else 1)
        rect(g, 'L-MARCO', 'afill' if i % 2 == 0 else 'rule', X0 + 9 + i * w_, yy - 2.2, X0 + 9 + (i + 1) * w_, yy - 1.2)
    for i in range(n_ + 1):
        T_((X0 + 9 + i * seg, yy + 1.4), f'{i}' + (' m' if i == n_ else ''), 1.1, anchor='middle', color=INK2)
T_((388, 274.5), 'LÁMINA N.º', 1.2, weight=700, color=ACC, ls=0.2)
T_((385, 285.5), 'A-01', 10, weight=800, color=INK, fam=FCOND)

# ===================================================================
#  CONTROLES
# ===================================================================
check(XR1 - XR0 == 1500 and Y_X1 - Y_X0 == 1200, 'Ruta: 1,50 longitudinal y 1,20 transversal hasta P4 (baños)')
for name, geom in obst.items():
    check(geom.intersection(ROUTE).area == 0, f'Ruta accesible no invadida por: {name}')
check(XAI - XBB == 1000, f'Paso de trabajo tras la barra: {fmt(XAI - XBB)}')
check(XBA1 - XM1 == 1000, f'Pasillo de boxes: {fmt(XBA1 - XM1)}')
check(2200 - 1000 == 1200, 'Cocina: pasillo línea caliente–isla 1,20')
check(YKB0 - (14100 + DY) == 1800, 'Cocina: isla a muro de cámaras 1,80 (apertura de P8 incluida)')
uni = box(8150, YK1, W - T, 13450 + DY)
circ_ = Point(*TURN_C).buffer(TURN_R)
check(uni.contains(circ_), 'Baño universal: círculo de giro Ø1,50 dentro del recinto')
fixtures = [box(9200, 12750 + DY, 9650, 13450 + DY), box(8150, 12850 + DY, 8600, 13450 + DY)]
check(all(not circ_.intersects(f_) for f_ in fixtures), 'Baño universal: giro Ø1,50 libre de WC y lavamanos')
supply = LineString([(8600, L), (8600, 15450 + DY), (XK2, 15450 + DY), (3200, 15450 + DY)])
check(not supply.buffer(300).intersects(Point(*CARCAJ).buffer(450)) and not supply.buffer(300).intersects(box(9000, 15100 + DY, 9750, 16300 + DY)),
      'Recorrido de abastecimiento (0,60 libre) sin chocar macetero ni contenedores')
check(not supply.intersects(dining) and not supply.intersects(baths), 'Abastecimiento sin cruzar comedor ni baños')
cut = LineString([(0, Y_CUT), (W, Y_CUT)])
hit = sorted(n for n, gm in obst.items() if gm.intersects(cut) and not n.startswith('silla'))
need = {'barra', 'contrabarra', 'mesa 3-1', 'mesa 3-2', 'box 3', f'piso barra y={fmt(Y_CUT)}'}
check(need <= set(hit), f'Corte A–A (y={fmt(Y_CUT)}) atraviesa: {", ".join(hit)}')
cutb = LineString([(X_CUT, 0), (X_CUT, L)])
hitb = sorted(n for n, gm in obst.items() if gm.intersects(cutb) and n.startswith('mesa '))
check(len(hitb) == len(ROWS), f'Corte B–B (x={fmt(X_CUT)}) atraviesa las {len(hitb)} mesas de la 1a columna')
check(all(not cutb.intersects(box(*q)) for q in MC_RECTS), 'Corte B–B pasa entre sillas (sillas en vista)')
check(STOOLS_BAR[0] - 200 >= YB0 and STOOLS_BAR[-1] + 200 <= Y_WS, f'{n_bar} pisos de barra antes de la estación de garzones')
check(ROWS[-1] + 750 <= Y_X0 and ROWS[0] - 750 >= YF1, 'Filas de mesas entre fachada y pasillo transversal')
check(ROWS[1] - ROWS[0] - 1500 >= 600, f'Mesas fijas: {fmt(ROWS[1] - ROWS[0] - 1500)} libre entre respaldos de filas')
check(TABLE_X[1][0] - TABLE_X[0][1] >= 250 and TABLE_X[0][0] - XR1 >= 150, 'Mesas fijas: separación entre mesas y a la ruta')
check(BOX_Y[-1] + BOX_P <= Y_X0, f'{len(BOX_Y)} boxes antes del pasillo transversal')
check(seats >= 100, f'Capacidad sentada: {seats} puestos (objetivo ≥ 100)')
check(N_SILLAS_T <= len(STACKS) * 10 and RACK[2] - RACK[0] >= 1250 and N_MESAS_T * 80 <= RACK[3] - RACK[1],
      f'Bodega de terraza: rack para {N_MESAS_T} mesas plegadas y 2 pilas de 10 sillas')
stored = unary_union([box(*RACK)] + [box(*q) for q in STACKS])
check(box(*BT).contains(stored), 'Bodega de terraza: mobiliario guardado dentro del recinto')
check(box(*BT_FREE).intersection(stored).area == 0 and BT_FREE[2] - BT_FREE[0] >= 700, 'Bodega de terraza: maniobra libre de 0,70 frente a P12')
tpieces = [box(*q) for q in TT_RECTS + TC_RECTS]
gate_path = box(GATE[0], TF, GATE[1], YF0)
check(all(not q.intersects(gate_path) for q in tpieces), 'Terraza: mesas y sillas fuera del paso de acceso de 1,50')
check(all(terr.contains(q) and not q.intersects(Polygon(JT)) for q in tpieces), 'Terraza: mobiliario dentro del antejardín y fuera de la jardinera')
check(all(a_.intersection(b2).area == 0 for i_, a_ in enumerate(tpieces) for b2 in tpieces[i_ + 1:]), 'Terraza: mesas y sillas sin traslapes')
mpieces = [box(*q) for q in MT_RECTS + MC_RECTS]
cps = [box(*q) for q in MC_RECTS]
check(all(a_.intersection(b2).area == 0 for i_, a_ in enumerate(cps) for b2 in cps[i_ + 1:]), 'Comedor: sillas sin traslapes entre sí (0,10 bajo la cubierta de la mesa)')
pot_g = [Point(*c).buffer(r) for c, r, _ in POTS]
check(all(not p_.intersects(q) for p_ in pot_g for q in tpieces + mpieces), 'Maceteros libres de mesas y sillas')
aisle_d = (8500 - 350 - CS) - (6000 + 350 + CS)
check(aisle_d >= 900, f'Deck: pasillo central de servicio {fmt(aisle_d)}')
check(0.55 <= r_com <= 0.78, f'Relación comedor/producción {r_com:.2f} dentro del rango de referencia')

# ===================================================================
#  SALIDA SVG
# ===================================================================
def svg_out(path):
    o = []
    o.append('<?xml version="1.0" encoding="UTF-8"?>')
    o.append('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
             'width="420mm" height="297mm" viewBox="0 0 420 297">')
    o.append('<title>%s · A-01 · Anteproyecto conceptual · No construido</title>' % NOMBRE.title() + '')
    o.append('<defs><style>text{font-family:%s;font-kerning:normal}'
             '.h{paint-order:stroke;stroke:%s;stroke-width:0.55;stroke-linejoin:round}</style>' % (FONT, BG))
    o.append('<pattern id="soil" patternUnits="userSpaceOnUse" width="1.6" height="1.6">'
             '<circle cx="0.4" cy="0.4" r="0.09" fill="#8E897E"/><circle cx="1.2" cy="1.15" r="0.07" fill="#8E897E"/></pattern>')
    o.append('<pattern id="share" patternUnits="userSpaceOnUse" width="1.2" height="1.2" patternTransform="rotate(45)">'
             '<rect width="1.2" height="1.2" fill="#8C2A22" fill-opacity="0.12"/>'
             '<line x1="0" y1="0" x2="0" y2="1.2" stroke="#8C2A22" stroke-width="0.18"/></pattern>')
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
                if it.get('fam'):
                    attrs += f' style="font-family:{it["fam"]}"'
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
          'cutln': 'DASHDOT', 'glass': 'CONTINUOUS'}
    lw = {'wall': 50, 'part': 35, 'cutend': 60, 'fcut': 35, 'med': 25, 'med_nf': 25, 'leaf': 30, 'trunk': 35,
          'slab': 35}
    for lay in LAYER_ORDER:
        if lay[0] in 'AS' and lay not in doc.layers:
            col = {'A-PAVIMENTO': 9, 'A-JARDINERA': 8, 'A-VEGETACION': 8, 'A-COPA': 8, 'S-COPA': 8,
                   'S-PERSONAS': 8, 'S-TERRENO': 8, 'A-COTAS': 3, 'S-COTAS': 3, 'A-PROYECCION': 5, 'A-RUTA': 1,
                   'A-CORTE': 1}.get(lay, 7)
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
    for (x, y, s_) in ((0, -2400, NOMBRE + ' - PLANTA GENERAL (1:1 mm; lamina a 1:75)'),
                       (14000, -2400, 'CORTE A-A (alturas propuestas)'),
                       (14000, 6000, 'CORTE B-B LONGITUDINAL (abscisa = eje y de la planta)'),
                       (0, -2900, 'ANTEPROYECTO CONCEPTUAL - NO CONSTRUIDO')):
        t = msp.add_text(s_, height=180, dxfattribs={'layer': 'A-TEXTO'})
        t.set_placement((x, y), align=TextEntityAlignment.BOTTOM_LEFT)
    doc.saveas(path)


SUF = '_color' if COLOR else ''
if COLOR:
    import ilustracion as ILU
    ILU.build(globals())
svg_out(os.path.join(OUT, f'{BASE}{SUF}.svg'))
if not COLOR:
    dxf_out(os.path.join(OUT, f'{BASE}.dxf'))
with open(os.path.join(OUT, 'control_geometrico.txt'), 'w', encoding='utf-8') as fh:
    for ok, msg in checks:
        fh.write(('OK    ' if ok else 'FALLA ') + msg + '\n')
    fh.write('\nSuperficies: ' + json.dumps({k_: round(v_, 2) for k_, v_ in AREAS.items()}, ensure_ascii=False) + '\n')
bad = [m for ok, m in checks if not ok]
print(f'{len(checks)} controles, {len(bad)} fallas')
for m in bad:
    print('  FALLA', m)
