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
    'person': ('#141413', 1), 'brick': ('#9A4B36', 1), 'pend': ('#1F1F20', 1), 'bin': ('#3D4A3E', 1),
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
    'R-S-CIELO', 'R-S-SUELO', 'S-TERRENO', 'S-VISTA', 'R-S-VISTA', 'R-S-SOMBRA', 'S-PERSONAS', 'S-CORTADO',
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


PLAN = View(50, 268, 1 / 75, dxf=(0, 0))
SEC = View(236, 104, 1 / 75, dxf=(14000, 0))
DIA = View(228, 216, 1 / 300)
SHEET = View(0, 0, 1, flip=False)

# ===================================================================
#  GEOMETRIA (mm). Origen: esquina frente-izquierda del predio. +y hacia el fondo.
# ===================================================================
W, L, T = 10000, 18000, 200
YF0, YF1 = 3400, 3550                  # fachada vidriada (terraza delante)
TF = 150                               # reja/murete de antejardin
GATE = (3200, 4700)                    # acceso desde la vereda
VANO = (3250, 4650)                    # puerta principal (2 hojas x 0,70)
XBB, XAI, X_BODY, XBT, XST = 800, 1800, 2450, 2600, 3200     # contrabarra, paso, cuerpo, cubierta, banquetas
XR0, XR1 = 3200, 4700                  # ruta accesible (criterio 1,50)
XC_S0, XCT0, XCT1, XC_S1 = 4700, 5300, 6400, 7000              # mesa comunitaria y bandas de pisos
XBA1, XBO1 = 8300, W - T               # pasillo de boxes y boxes
Y_CAJA0, YB0, YB1 = 4750, 5350, 9600   # caja (cabecera de barra) y barra
YC0, YC1 = 5200, 9200                  # mesa comunitaria
BOX_Y = [3650 + 1800 * i for i in range(4)]
BT = (T, YF1, 2000, 4650)              # bodega de mobiliario de terraza (interior)
Y_X0, Y_X1 = 9800, 11000               # pasillo transversal
YK0, YK1 = 11000, 11150                # muro cocina / comedor
YKB0, YKB1 = 15900, 16050              # muro cocina / camaras
XK1, XK2 = 6400, 6550                  # muro cocina / banos-patio
YBN1, YBN2 = 14800, 14950              # muro banos / patio
GATE_S = (8200, 9700)                  # porton de servicio (calle posterior)
Y_CUT = 6200
STOOLS_BAR = [5650 + 600 * i for i in range(7)]
STOOLS_C = [5450 + 600 * i for i in range(7)]
TURN_C, TURN_R = (8975, 11975), 750    # giro 1,50 en bano universal

obst = {}

# ---------------------------------------------------------------- planta
v = PLAN
k = v.k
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
# despiece: hormigon pulido con juntas 1,20; cocina 0,30; banos 0,60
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

def wall(x0, y0, x1, y1, style='part', m='part'):
    rect(v, 'A-TABIQUE' if style == 'part' else 'A-MURO', style, x0, y0, x1, y1, m=m)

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
# mesas plegables 0,70 x 0,70 (2 sillas apilables c/u). 'x': sillas a los lados en x; 'y': en y
TS, CS = 700, 450
T_TAB = [(2700, 1250, 'y'), (1300, 2850, 'x')] + [(cx, cy, 'x') for cx in (6000, 8500) for cy in (800, 1800, 2800)]
TT_RECTS, TC_RECTS = [], []
for i, (cx, cy, o_) in enumerate(T_TAB):
    tb = (cx - TS / 2, cy - TS / 2, cx + TS / 2, cy + TS / 2)
    TT_RECTS.append(tb)
    rect(v, 'A-MOBILIARIO', 'med', *tb, 30, m='ply')
    obst[f'mesa terraza {i + 1}'] = box(*tb)
    for sg in (-1, 1):
        if o_ == 'x':
            x0 = cx + sg * TS / 2 if sg > 0 else cx - TS / 2 - CS
            cr = (x0, cy - CS / 2, x0 + CS, cy + CS / 2)
        else:
            y0 = cy + TS / 2 if sg > 0 else cy - TS / 2 - CS
            cr = (cx - CS / 2, y0, cx + CS / 2, y0 + CS)
        TC_RECTS.append(cr)
        rect(v, 'A-MOBILIARIO', 'med', *cr, 40, m='chair')
        obst[f'silla terraza {i + 1}{"ab"[sg > 0]}'] = box(*cr)
# toldo retractil sobre el deck (proyeccion, recogido de noche)
TOLDO = (DECK[0], 400, DECK[2], YF0)
rect(v, 'A-PROYECCION', 'proj', *TOLDO)
# reja plegable en el vano de acceso (cierre nocturno): paneles en zigzag recogidos junto a cada pilar
for x0, sg in ((GATE[0], 1), (GATE[1], -1)):
    zz = [(x0 + sg * 60 * j, TF / 2 + (45 if j % 2 else -45)) for j in range(7)]
    poly(v, 'A-MURO', 'med', zz, closed=False)
line(v, 'A-PROYECCION', 'proj', (GATE[0] + 360, TF / 2), (GATE[1] - 360, TF / 2))

# ---- bodega de mobiliario de terraza (junto al acceso; se carga por P12 desde la espera)
wall(BT[2], YF1, BT[2] + 100, 3750); wall(BT[2], 4550, BT[2] + 100, Y_CAJA0)
wall(T, BT[3], BT[2], Y_CAJA0)
RACK = (250, 3600, 1000, 4200)                           # rack de 8 mesas plegadas de canto
STACKS = [(250, 4180, 750, 4630), (800, 4180, 1300, 4630)]  # 2 pilas de 8 sillas apilables
rect(v, 'A-MOBILIARIO', 'fine_bg', *RACK)
for j in range(8):
    yy = RACK[1] + 40 + j * 70
    line(v, 'A-MOBILIARIO', 'fine', (RACK[0] + 30, yy), (RACK[2] - 30, yy))
for st_ in STACKS:
    rect(v, 'A-MOBILIARIO', 'med', *st_, 40, m='chair')
    for d_ in (60, 120):
        rect(v, 'A-MOBILIARIO', 'fine', st_[0] + d_, st_[1] + d_, st_[2] - d_, st_[3] - d_, 30)
BT_FREE = (1300, 3600, BT[2], BT[3])                      # area de maniobra frente a la puerta

# ---- barra, caja, contrabarra y despacho
rect(v, 'A-BARRA', 'med', T, Y_CAJA0, XBT, YB0, m='bartop')                   # mueble de caja
rect(v, 'A-BARRA', 'med', XAI, YB0, XBT, YB1, m='bartop')                      # cubierta barra
line(v, 'A-BARRA', 'hidden', (X_BODY, YB0), (X_BODY, YB1))
rect(v, 'A-BARRA', 'med', T, YB0, XBB, YB1, m='steel_k')                       # contrabarra
for y in range(YB0 + 900, YB1, 900):
    line(v, 'A-BARRA', 'fine', (T, y), (XBB, y))
obst['barra'] = box(XAI, YB0, XBT, YB1)
obst['caja'] = box(T, Y_CAJA0, XBT, YB0)
obst['contrabarra'] = box(T, YB0, XBB, YB1)
rect(v, 'A-EQUIPOS', 'fine_bg', 2150, 4850, 2500, 5100, 30, m='steel_k')        # POS en la cabecera
rect(v, 'A-EQUIPOS', 'fine_bg', 300, 4850, 1100, 5250, 30, m='steel')            # repisa de retiro take-away
TAPS = [6000 + 150 * i for i in range(8)]
for y in TAPS:
    circle(v, 'A-EQUIPOS', 'fine_bg', (2150, y), 45, m='steel')
rect(v, 'A-EQUIPOS', 'fine_bg', 1880, 7600, 2300, 8000, 30, m='steel')          # bacha
rect(v, 'A-EQUIPOS', 'hidden', 260, 5800, 740, 7300)                            # camara de barriles bajo contrabarra
rect(v, 'A-EQUIPOS', 'hidden', 260, 7500, 740, 9300)                            # refrigeradores botellas
rect(v, 'A-MOBILIARIO', 'med', T, 10400, 1400, YK0, m='steel')                  # meson de despacho
obst['meson despacho'] = box(T, 10400, 1400, YK0)
for y in STOOLS_BAR:
    circle(v, 'A-MOBILIARIO', 'med', (2900, y), 200, m='stool')
    circle(v, 'A-MOBILIARIO', 'fine', (2900, y), 120, m='seat')
    obst[f'piso barra y={fmt(y)}'] = Point(2900, y).buffer(200)

# ---- mesa comunitaria
rect(v, 'A-MOBILIARIO', 'med', XCT0, YC0, XCT1, YC1, 30, m='ply')
obst['mesa comunitaria'] = box(XCT0, YC0, XCT1, YC1)
for y in STOOLS_C:
    for x in (5000, 6700):
        circle(v, 'A-MOBILIARIO', 'med', (x, y), 190, m='stool')
        circle(v, 'A-MOBILIARIO', 'fine', (x, y), 110, m='seat')
        obst[f'piso comunitaria {x}-{y}'] = Point(x, y).buffer(190)

# ---- boxes
for i, y0 in enumerate(BOX_Y):
    for a, b, back in ((y0, y0 + 550, (y0, y0 + 120)), (y0 + 1250, y0 + 1800, (y0 + 1680, y0 + 1800))):
        rect(v, 'A-MOBILIARIO', 'med', XBA1, a, XBO1, b, m='leather')
        rect(v, 'A-MOBILIARIO', 'med', XBA1, back[0], XBO1, back[1], m='leather_b')
    rect(v, 'A-MOBILIARIO', 'med', 8500, y0 + 550, XBO1 - 50, y0 + 1250, 25, m='ply')
    obst[f'box {i + 1}'] = box(XBA1, y0, XBO1, y0 + 1800)

# ---- maceteros interiores (vegetacion real en la version ilustrada)
POTS = [((5100, 3950), 280, 'maceta_geranio'), ((5850, 9500), 240, 'maceta_singonio')]
for c, r, _ in POTS:
    circle(v, 'A-VEGETACION', 'med', c, r, m='soil')
    circle(v, 'A-VEGETACION', 'fine', c, r * .7, m='plant')
    obst[f'macetero {c}'] = Point(*c).buffer(r)

# ---- cocina
def eq(x0, y0, x1, y1, lab_=None, rot=0, m='equip', st='med', size=1.25, layer='A-COCINA'):
    rect(v, layer, st, x0, y0, x1, y1, m=m)
    if lab_:
        text(v, 'A-TEXTO', ((x0 + x1) / 2, (y0 + y1) / 2), lab_, size=size, rot=rot, valign='mid', color=INK2)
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
eq(2550, YK1, 2950, 11550, 'lm', size=1.1)
eq(4600, YK1, 4900, 11850, None)
eq(4900, YK1, 5500, 11850, 'lavavajillas', size=1.1)
eq(5500, YK1, XK1, 11850, 'retiro', size=1.1)
eq(5700, 12100, XK1, 13900, 'vajilla limpia', 90, m='shelf', size=1.1)
eq(4800, 15200, 5600, YKB0, 'basura', m='bin', size=1.1)
obst['linea caliente'] = box(T, 12000, 1000, 15500)
obst['isla'] = box(2200, 12600, 4600, 14100)

# ---- camaras, bodega, personal
rect(v, 'A-COCINA', 'fine', 300, 16150, 2100, 17700)                              # panel aislado camara
for x0, x1 in ((300, 700), (1700, 2100)):
    rect(v, 'A-COCINA', 'fine_bg', x0, 16900, x1, 17700, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 2350, 17350, 4000, 17800 - T + 0, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 2350, 16850, 2750, 17350, m='shelf')
rect(v, 'A-COCINA', 'fine_bg', 4150, 16900, 4500, 17800 - T, m='shelf')         # lockers
rect(v, 'A-SANITARIO', 'med', 5900, 16150, 6350, 16800, 60, m='sanit')            # WC personal
rect(v, 'A-SANITARIO', 'med', 5350, YKB1, 5800, 16400, 60, m='sanit')             # lavamanos personal

# ---- banos publicos
rect(v, 'A-SANITARIO', 'med', XK2, 12400, 7050, 13800, m='bartop')               # cubierta lavamanos
for y in (12750, 13450):
    circle(v, 'A-SANITARIO', 'fine_bg', (6800, y), 170, m='sanit')
rect(v, 'A-SANITARIO', 'med', 9200, 12750, 9650, 13450, 80, m='sanit')            # WC universal
rect(v, 'A-SANITARIO', 'med', 8150, 12850, 8600, 13450, 60, m='sanit')            # lavamanos universal
line(v, 'A-SANITARIO', 'med', (9750, 12200), (9750, 13300))                       # barra fija
line(v, 'A-SANITARIO', 'med', (9100, 12650), (9100, 13450))                       # barra abatible
circle(v, 'A-SANITARIO', 'hidden', TURN_C, TURN_R)
rect(v, 'A-SANITARIO', 'med', 9200, 14100, 9650, YBN1, 80, m='sanit')             # WC 2
rect(v, 'A-SANITARIO', 'med', 8150, 13600, 8600, 14000, 60, m='sanit')            # lavamanos WC 2
obst['lavamanos banos'] = box(XK2, 12400, 7050, 13800)

# ---- patio de servicio
eq(9000, 15100, 9750, 16300, 'contenedores', 90, m='bin', layer='A-MOBILIARIO')
CARCAJ = (7300, 16500)
circle(v, 'A-VEGETACION', 'med', CARCAJ, 450, m='soil')
circle(v, 'A-VEGETACION', 'fine', CARCAJ, 320, m='plant')
eq(6650, 17350, 7650, L - T, 'medidores', m='steel', layer='A-MOBILIARIO', size=1.1)

# ---- muros (poche)
walls = [
    [(0, 0), (T, 0), (T, L - T), (GATE_S[0], L - T), (GATE_S[0], L), (0, L)],           # medianero izq + fondo
    [(W, 0), (W, L), (GATE_S[1], L), (GATE_S[1], L - T), (W - T, L - T), (W - T, 0)],   # medianero der + fondo
]
for pw in walls:
    poly(v, 'A-MURO', 'wall', pw, m='wall')
# muro cocina / comedor con pasaplatos, P3, ventana de retiro y acceso a banos
for a, b in ((T, 300), (1300, 1500), (2400, 5500), (6300, 7100), (8000, W - T)):
    wall(a, YK0, b, YK1, 'wall', 'wall')
for a, b in ((300, 1300), (5500, 6300)):            # vanos a 0,90-1,50 (sobre el plano de corte: repisa)
    line(v, 'A-VIDRIO', 'fine', (a, YK0 + 50), (b, YK0 + 50))
    line(v, 'A-VIDRIO', 'fine', (a, YK1 - 50), (b, YK1 - 50))
# tabique despacho con P2
wall(XBT, YB1, XBT + 100, 9900); wall(XBT, 10800, XBT + 100, YK0)
# muro cocina / banos-patio con puerta al patio
wall(XK1, YK1, XK2, 15000, 'wall', 'wall'); wall(XK1, 15900, XK2, L - T, 'wall', 'wall')
# muro cocina / camaras con 3 puertas
for a, b in ((T, 900), (1700, 2800), (3600, 4250), (5050, XK1)):
    wall(a, YKB0, b, YKB1, 'wall', 'wall')
wall(2200, YKB1, 2350, L - T); wall(4000, YKB1, 4150, L - T)
wall(5150, YKB1, 5300, 16900); wall(5150, 17600, 5300, L - T)
# banos
wall(XK2, YBN1, W - T, YBN2, 'wall', 'wall')
wall(8050, YK1, 8150, 12300); wall(8050, 13200, 8150, 13700); wall(8050, 14500, 8150, YBN1)
wall(8150, 13450, W - T, 13600)
# reja de antejardin
for a, b in ((T, GATE[0]), (GATE[1], W - T)):
    rect(v, 'A-MURO', 'part', a, 0, b, TF, m='fence')
# fachada vidriada: marcos y paños
wall(T, YF0, BT[2] + 100, YF1, 'wall', 'wall')            # fachada ciega de la bodega de terraza
for a, b in ((BT[2] + 100, 2200), (3100, VANO[0]), (VANO[1], 4800), (W - T - 200, W - T)):
    rect(v, 'A-VIDRIO', 'part', a, YF0, b, YF1, m='part')
for a, b in ((2200, 3100), (4800, W - T - 200)):
    rect(v, 'A-VIDRIO', 'glass', a, YF0 + 50, b, YF1 - 50, m='glass')
    for x in range(a + 1350, b, 1350):
        rect(v, 'A-VIDRIO', 'part', x - 30, YF0, x + 30, YF1, m='part')

# puertas (hoja abierta + barrido)
doors = {
    'P1 hoja izq.': ((VANO[0], YF0 - 700, VANO[0] + 40, YF0), ((VANO[0], YF0), 700, 270, 360)),
    'P1 hoja der.': ((VANO[1] - 40, YF0 - 700, VANO[1], YF0), ((VANO[1], YF0), 700, 180, 270)),
    'P2 despacho': ((XBT - 900, 10760, XBT, 10800), ((XBT, 10800), 900, 180, 270)),
    'P3 cocina': ((2360, YK1, 2400, YK1 + 900), ((2400, YK1), 900, 90, 180)),
    'P4 banos': ((7960, YK1, 8000, YK1 + 900), ((8000, YK1), 900, 90, 180)),
    'P5 universal': ((7150, 13160, 8050, 13200), ((8050, 13200), 900, 180, 270)),
    'P6 WC': ((7250, 14460, 8050, 14500), ((8050, 14500), 800, 180, 270)),
    'P7 patio': ((XK2, 15860, XK2 + 900, 15900), ((XK2, 15900), 900, 270, 360)),
    'P8 camara': ((1660, YKB0 - 800, 1700, YKB0), ((1700, YKB0), 800, 180, 270)),
    'P9 bodega': ((3560, YKB1, 3600, YKB1 + 800), ((3600, YKB1), 800, 90, 180)),
    'P10 vestidor': ((5010, YKB1, 5050, YKB1 + 800), ((5050, YKB1), 800, 90, 180)),
    'P12 bodega terraza': ((BT[2] + 100, 4510, BT[2] + 900, 4550), ((BT[2] + 100, 4550), 800, 270, 360)),
    'P11 WC personal': ((5300, 17560, 6000, 17600), ((5300, 17600), 700, 270, 360)),
}
for name, (lr, (c, r, a0, a1)) in doors.items():
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', c, r, a0, a1)
    obst['hoja abierta ' + name] = box(*lr)
# porton de servicio: 2 hojas de 0,75 hacia el patio
for hx, a0, a1, lr in ((GATE_S[0], 270, 360, (GATE_S[0], L - T - 750, GATE_S[0] + 40, L - T)),
                       (GATE_S[1], 180, 270, (GATE_S[1] - 40, L - T - 750, GATE_S[1], L - T))):
    rect(v, 'A-PUERTA', 'leaf', *lr, m='door')
    arc(v, 'A-PUERTA', 'swing', (hx, L - T), 750, a0, a1)
    obst[f'hoja porton {hx}'] = box(*lr)

# olivo (copa en linea de proyeccion)
CAN_R = 1600
cloud = [(OLIVO[0] + CAN_R * (1 + .05 * math.sin(7 * a)) * math.cos(a), OLIVO[1] + CAN_R * (1 + .05 * math.sin(7 * a)) * math.sin(a))
         for a in [2 * math.pi * i / 64 for i in range(64)]]
clp = LineString(cloud + [cloud[0]]).intersection(box(T, 0, W - T, YF0))
for g_ in getattr(clp, 'geoms', [clp]):
    poly(v, 'A-COPA', 'canopy', list(g_.coords), closed=False)
circle(v, 'A-VEGETACION', 'trunk', OLIVO, 180, m='plant')

# ruta accesible (criterio)
ROUTE = unary_union([box(XR0, YF1, XR1, Y_X1), box(XR0, Y_X0, XBA1, Y_X1), box(XC_S1, YF1, XBA1, Y_X1)])
for x in (XR0, XR1):
    line(v, 'A-RUTA', 'axis', (x, YF1), (x, Y_X0 if x == XR1 else Y_X1))
line(v, 'A-RUTA', 'axis', (XR1, Y_X0), (XC_S1, Y_X0))

# linea de corte A-A
line(v, 'A-CORTE', 'cutln', (-10 * k, Y_CUT), (W + 10 * k, Y_CUT))
for xa, xb_ in ((-17 * k, -11 * k), (W + 11 * k, W + 17 * k)):
    line(v, 'A-CORTE', 'cutend', (xa, Y_CUT), (xb_, Y_CUT))
    xm = (xa + xb_) / 2
    poly(v, 'A-CORTE', 'arrow_k', [(xm - 1.2 * k, Y_CUT + .5 * k), (xm + 1.2 * k, Y_CUT + .5 * k), (xm, Y_CUT + 2.8 * k)])
    text(v, 'A-CORTE', (xm, Y_CUT - 3.4 * k), 'A', size=3.0, weight=700, color=ACC, halo=False)

# ---- cotas de planta
chain(v, 'A-COTAS', 'x', [0, GATE[0], GATE[1], W], -7 * k, ext=0, total=W)
chain(v, 'A-COTAS', 'x', [0, W], -13 * k, total=W)
line(v, 'A-COTAS', 'dim', (0, -.8 * k), (0, -14.2 * k)); line(v, 'A-COTAS', 'dim', (W, -.8 * k), (W, -14.2 * k))
chain(v, 'A-COTAS', 'y', [0, YF1, YK0, YK1, YKB0, YKB1, L], -7 * k, side=-1, ext=0, total=L)
chain(v, 'A-COTAS', 'y', [0, L], -13 * k, side=-1, total=L)
line(v, 'A-COTAS', 'dim', (-.8 * k, 0), (-14.2 * k, 0)); line(v, 'A-COTAS', 'dim', (-.8 * k, L), (-14.2 * k, L))
chain(v, 'A-COTAS', 'y', [YF1] + BOX_Y + [BOX_Y[-1] + 1800, YK0], W + 7 * k, side=1, ext=W, total=YK0 - YF1)
chain(v, 'A-COTAS', 'y', [YK1, YBN1, YBN2, L - T], W + 7 * k, side=1, ext=W, total=L - T - YK1)
Y_DIM = 4150
fx = [T, XBB, XAI, XBT, XST, XR1, XCT0, XCT1, XC_S1, XBA1, W - T]
chain(v, 'A-COTAS', 'x', fx, 10300, side=1, total=W - 2 * T, size=1.5)
chain(v, 'A-COTAS', 'x', [T, 1000, 2200, 4600, XK1], 15700, side=1, total=XK1 - T, size=1.5)
chain(v, 'A-COTAS', 'y', [12600, 14100, YKB0], 5200, side=1, size=1.5)

def lab(p, s_, size=1.8, rot=0, weight=600, **kw):
    text(v, 'A-TEXTO', p, s_, size=size, rot=rot, weight=weight, valign='mid', **kw)
lab((1600, 5050), 'CAJA', size=1.6)
lab((2900, 5050), 'retiro', size=1.1, weight=400)
lab((500, 6550), 'barriles 2 °C', rot=90, size=1.1, weight=400)
lab((500, 8400), 'CONTRABARRA', rot=90, size=1.5)
lab((1300, 7400), 'PASO DE TRABAJO', rot=90, size=1.6)
lab((2120, 8700), 'BARRA', rot=90, size=1.6, color=BG if COLOR else INK, halo=not COLOR)
lab((2120, 5650), 'choperas', rot=90, size=1.2, weight=400, color=BG if COLOR else INK, halo=not COLOR)
lab((1650, 4020), 'BODEGA', size=1.2)
lab((1650, 3760), 'terraza', size=1.0, weight=400)
lab((2650, 3800), 'P12', size=1.1, weight=500)
lab((3950, 7400), 'RUTA ACCESIBLE 1,50 · CRITERIO', rot=90, size=1.6, color=ACC)
lab((5850, 7400), 'MESA COMUNITARIA', rot=90, size=1.6)
lab((5850, 8750), f'{2 * len(STOOLS_C)} pisos altos', rot=90, size=1.2, weight=400)
lab((7650, 6800), 'PASILLO BOXES', rot=90, size=1.4, weight=500)
lab((9050, 8700), 'BOX', size=1.3)
lab((2000, 10200), 'DESPACHO', size=1.4)
lab((3100, 12200), 'COCINA', size=2.2)
lab((3100, 11800), 'línea caliente con campana', size=1.2, weight=400)
lab((1200, 16900), 'CÁMARA', size=1.5)
lab((1200, 16550), 'de frío', size=1.2, weight=400)
lab((3170, 16600), 'BODEGA', size=1.5)
lab((4650, 16550), 'VESTIDOR', size=1.2, rot=90)
lab((5850, 17050), 'WC', size=1.3)
lab((7300, 11750), 'VESTÍBULO', size=1.3, rot=90)
lab((8950, 12300), 'BAÑO', size=1.5)
lab((8950, 11950), 'UNIVERSAL', size=1.3)
lab((8650, 14350), 'WC', size=1.5)
lab((8000, 16050), 'PATIO DE SERVICIO', size=1.6)
lab((8000, 15700), 'recepción · residuos', size=1.2, weight=400)
lab((8950, 16900), 'portón 2 hojas', size=1.2, weight=400)
lab((7130, 1750), 'TERRAZA · DECK', rot=90, size=1.6)
lab((7400, 1750), 'mobiliario móvil · toldo retráctil', rot=90, size=1.05, weight=400)
lab((1300, 1950), 'OLIVO', size=1.5)
lab((3950, 1500), 'ACCESO', size=1.7, rot=90)
lab((3950, 420), 'reja plegable', size=1.05, weight=400)
lab((3950, 690), 'cierre nocturno', size=1.05, weight=400)
lab((3950, 3950), 'P1', size=1.3, weight=500)
lab((2400, 10650), 'P2', size=1.2, weight=500)
lab((2150, 11600), 'P3', size=1.2, weight=500)
lab((7550, 11400), 'P4', size=1.2, weight=500)
lab((-3.0 * k, 1250), 'calle', rot=90, size=1.3, weight=400, halo=False)
lab((W / 2, L + 3.2 * k), 'calle de servicio', size=1.3, weight=400, halo=False)

# ===================================================================
#  CORTE A-A (x, h). Mira hacia el fondo (+y).
# ===================================================================
s = SEC
k = s.k
H_CL, H_BM, H_RF = 3600, 3900, 4050
for i in range(-10, 90):
    x0 = i * 150
    c = LineString([(x0, -450), (x0 + 300, -150)]).intersection(box(T, -450, W - T, -150))
    if not c.is_empty and c.geom_type == 'LineString':
        line(s, 'S-TERRENO', 'ground', *list(c.coords))
rect(s, 'S-CORTADO', 'slab', T, -150, W - T, 0, m='slab')
for x0 in (0, W - T):
    rect(s, 'S-MURO', 'wall', x0, -450, x0 + T, H_RF + 250, m='brick')
rect(s, 'S-CORTADO', 'slab', T, H_BM, W - T, H_RF, m='slab')                    # cubierta panel
rect(s, 'S-VISTA', 'seen_bg', T, H_CL, W - T, H_BM)                               # viga en vista
# en vista: muro de fondo (y=11,00) con vanos
for a, b, h0, h1 in ((300, 1300, 900, 1500), (5500, 6300, 900, 1500)):
    rect(s, 'S-VISTA', 'seen_bg', a, h0, b, h1)
for a, b in ((1500, 2400), (7100, 8000)):
    rect(s, 'S-VISTA', 'seen', a, 0, b, 2100)
rect(s, 'S-VISTA', 'seen_bg', XBT, 0, XBT + 100, H_CL)                            # tabique despacho
rect(s, 'S-VISTA', 'seen', 3400, 2350, 5300, 3050)                                # letrero
rect(s, 'S-VISTA', 'seen', XBA1, 0, XBO1, 1100)                                   # respaldo box siguiente
rect(s, 'S-VISTA', 'seen', XBA1, 0, XBO1, 450)
# personas
SIL = json.load(open(os.path.join(HERE, 'personas', 'siluetas.json')))
def person(nombre, xc, flip=False):
    sg = -1 if flip else 1
    for ring in SIL[nombre]['rings']:
        poly(s, 'S-PERSONAS', 'person', [(xc + sg * x, y) for x, y in ring], m='person')
person('barman', 1300)
person('clienta_barra', 3250, flip=True)
person('amigas', 4180)
person('cliente', 7650, flip=True)
# cortados
poly(s, 'S-CORTADO', 'fcut', [(T, 0), (XBB - 60, 0), (XBB - 60, 100), (XBB, 100), (XBB, 900), (T, 900)], m='steel_k')
for hs in (1500, 1900):
    rect(s, 'S-CORTADO', 'fcut', T, hs, 500, hs + 30, m='shelf')
poly(s, 'S-CORTADO', 'fcut', [(XAI + 50, 0), (X_BODY, 0), (X_BODY, 1060), (XBT, 1060), (XBT, 1100), (XAI, 1100),
                              (XAI, 900), (XAI + 50, 900)], m='barbody')
rect(s, 'S-CORTADO', 'fcut', XAI, 1060, XBT, 1100, m='bartop')
rect(s, 'S-VISTA', 'seen_bg', 2100, 1100, 2180, 1550, m='steel')                   # torre de choperas
line(s, 'S-CORTADO', 'fine', (X_BODY, 220), (2560, 220))
def stool(xc, hs):
    rect(s, 'S-CORTADO', 'fcut', xc - 190, hs - 50, xc + 190, hs, m='seat')
    rect(s, 'S-VISTA', 'seen', xc - 20, 0, xc + 20, hs - 50)
    line(s, 'S-VISTA', 'seen', (xc - 150, 0), (xc + 150, 0))
    line(s, 'S-VISTA', 'seen', (xc - 140, 300), (xc + 140, 300))
stool(2900, 800)
stool(5000, 750); stool(6700, 750)
rect(s, 'S-CORTADO', 'fcut', XCT0, 1020, XCT1, 1060, m='ply')
for lx in (XCT0 + 150, XCT1 - 210):
    rect(s, 'S-VISTA', 'seen', lx, 0, lx + 60, 1020)
for xp in (5550, 6150):
    line(s, 'S-VISTA', 'seen', (xp, H_CL), (xp, 2350))
    poly(s, 'S-VISTA', 'seen_bg', [(xp - 60, 2350), (xp + 60, 2350), (xp + 180, 2150), (xp - 180, 2150)], m='pend')
rect(s, 'S-CORTADO', 'fcut', 8500, 720, XBO1 - 50, 750, m='ply')
rect(s, 'S-VISTA', 'seen', 9050, 0, 9110, 720)
chain(s, 'S-COTAS', 'x', [0, T, XBB, XAI, XBT, XST, XR1, XCT0, XCT1, XC_S1, XBA1, W - T, W], -850, side=-1, ext=-450, total=W)
chain(s, 'S-COTAS', 'y', [0, 1100, H_CL, H_BM, H_RF], -7 * k, side=-1, ext=0, total=H_RF)
chain(s, 'S-COTAS', 'y', [0, 450, 750, 1100, H_CL], W + 7 * k, side=1, ext=W, total=H_CL)
def slab_(p, s_, size=1.35, **kw):
    text(s, 'S-TEXTO', p, s_, size=size, valign='mid', **kw)
slab_((500, 1250), 'contrabarra')
slab_((2200, 1750), 'barra +1,10', anchor='middle')
slab_((3950, 2150), 'ruta 1,50', color=ACC)
slab_((5850, 1250), 'mesa comunitaria +1,05')
slab_((9050, 1300), 'box')
slab_((4350, 3250), 'letrero luminoso', size=1.25, color=INK2)
slab_((1950, 3300), 'despacho · pasaplatos', size=1.2, color=INK2)
slab_((5850, 3300), 'lámparas colgantes', size=1.2, color=INK2)
slab_((7550, 2300), 'baños', size=1.2, color=INK2)
slab_((W / 2, H_RF + 450), 'cubierta panel aislado sobre vigas de acero a la vista', size=1.3, color=INK2)
slab_((330, -300), 'NPT ±0,00', size=1.2, anchor='start')
text(s, 'S-TEXTO', (100, 1900), 'medianero', size=1.2, rot=90, valign='mid', color=BG, halo=False)
text(s, 'S-TEXTO', (W - 100, 1900), 'medianero', size=1.2, rot=90, valign='mid', color=BG, halo=False)

# ===================================================================
#  DIAGRAMA DE FLUJOS 1:300
# ===================================================================
d = DIA
for pw in walls:
    poly(d, 'D-DIAGRAMA', 'd_wall', pw)
for g_ in (box(T, YK0, W - T, YK1), box(XK1, YK1, XK2, L - T), box(T, YKB0, XK1, YKB1), box(XK2, YBN1, W - T, YBN2),
           box(T, YF0, W - T, YF1)):
    rect(d, 'D-DIAGRAMA', 'd_wall', *g_.bounds)
for r_ in [(T, Y_CAJA0, XBT, YB0), (XAI, YB0, XBT, YB1), (T, YB0, XBB, YB1), (XCT0, YC0, XCT1, YC1),
           (2200, 12600, 4600, 14100), (T, 12000, 1000, 15500), (T, YF1, BT[2] + 100, Y_CAJA0), DECK] + [(XBA1, y, XBO1, y + 1800) for y in BOX_Y]:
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
flow('d_pub', [(3950, -1200), (3950, 10400), (7650, 10400), (7650, 12300)])
flow('d_pub', [(3950, 5050), (2700, 5050)])
flow('d_night', [(8500, 1300), (4400, 1300), (4400, 4150), (2200, 4150)])
flow('d_srv', [(800, 12300), (800, 10700), (3300, 10700), (6850, 10700), (6850, 5200)])
flow('d_ret', [(7350, 4200), (7350, 10100), (5900, 10100), (5900, 11500)])
flow('d_rep', [(8600, L + 1200), (8600, 15450), (5200, 15450), (3200, 15450), (3200, 16700)])
flow('d_rep', [(5200, 15450), (1300, 15450), (1300, 16600)])

# ===================================================================
#  LAMINA
# ===================================================================
g = SHEET
rect(g, 'L-MARCO', 'frame', 8, 8, 412, 289)
def T_(p, s_, size=2.0, anchor='start', weight=400, color=INK, rot=0, ls=0, fam=None):
    text(g, 'L-TEXTO', p, s_, size=size, anchor=anchor, weight=weight, color=color, rot=rot, halo=False, ls=ls, fam=fam)
T_((22, 18), 'PLANTA GENERAL', 4.0, weight=700, color=ACC, ls=0.4, fam=FCOND)
T_((68, 18), 'ESCALA 1:75 · plano de corte h ≈ 1,20 m', 2.2, color=INK2)
T_((222, 18), 'CORTE A–A', 4.0, weight=700, color=ACC, ls=0.4, fam=FCOND)
T_((254, 18), 'ESCALA 1:75 · alturas propuestas', 2.2, color=INK2)
line(g, 'L-MARCO', 'rule', (214, 8), (214, 289))
line(g, 'L-MARCO', 'rule', (214, 132), (412, 132))
T_((222, 140), 'FLUJOS', 3.2, weight=700, color=ACC, ls=0.3, fam=FCOND)
T_((240, 140), '1:300 · esquemático', 1.8, color=INK2)
lx0, ly = 266, 147
for st_, t1, t2 in (('d_pub', 'Público', 'acceso › caja › mesas › baños'),
                    ('d_srv', 'Servicio a mesa', 'pasaplatos › P2 › pasillo de boxes'),
                    ('d_ret', 'Retiro de vajilla', 'mesas › ventana de retiro'),
                    ('d_rep', 'Abastecimiento', 'calle de servicio › patio › cocina'),
                    ('d_night', 'Cierre nocturno', 'terraza › P1 › bodega de terraza')):
    line(g, 'D-TEXTO', st_, (lx0, ly), (lx0 + 8, ly))
    T_((lx0 + 10, ly + .7), t1, 1.9, weight=600)
    T_((lx0 + 10, ly + 3.4), t2, 1.5, color=INK2)
    ly += 8.2
rect(g, 'D-TEXTO', 'd_share', lx0, ly - 1.8, lx0 + 8, ly + 1.8)
rect(g, 'D-TEXTO', 'rule', lx0, ly - 1.8, lx0 + 8, ly + 1.8)
T_((lx0 + 10, ly + .7), 'Tramo compartido', 1.9, weight=600)
T_((lx0 + 10, ly + 3.4), 'pasillo transversal: garzón y público', 1.5, color=INK2)
for i in range(5):
    rect(g, 'D-TEXTO', 'gfill' if i % 2 == 0 else 'rule', 228 + i * 3.333, 224, 228 + (i + 1) * 3.333, 225.1)
T_((228, 228.4), '0', 1.4, anchor='middle'); T_((244.7, 228.4), '5 m', 1.4, anchor='middle')

# superficies (calculadas desde la geometria)
A = lambda g_: g_.area / 1e6
a_bt = A(box(*BT))
a_com, a_ter = A(dining) - a_bt - A(box(BT[2], YF1, BT[2] + 100, Y_CAJA0)) - A(box(T, BT[3], BT[2], Y_CAJA0)), A(terr)
a_coc = A(kitchen) + A(expo)
a_apo = A(box(T, YKB1, 2200, L - T)) + A(box(2350, YKB1, 4000, L - T)) + A(box(4150, YKB1, XK1, L - T)) + a_bt
a_ban, a_pat = A(baths), A(patio)
seats = len(STOOLS_BAR) + 2 * len(STOOLS_C) + 4 * len(BOX_Y) + len(TC_RECTS)
r_com = a_com / (a_com + a_coc + a_apo)
AREAS = dict(comedor=a_com, terraza=a_ter, cocina=a_coc, apoyo=a_apo, banos=a_ban, patio=a_pat, puestos=seats, ratio=r_com)

nx, ny = 320, 140
def block(title, lines_, y, x=nx):
    T_((x, y), title, 2.4, weight=700, color=ACC, ls=0.3, fam=FCOND)
    y += 3.5
    for ln in lines_:
        bullet, txt = (ln[0], ln[1:]) if ln[:1] in '•' else ('', ln)
        if bullet:
            T_((x, y), '•', 1.8, color=AMB)
        T_((x + 2.0, y), txt.strip(), 1.65)
        y += 2.6
    return y + 1.3
f1 = lambda a: f'{a:.1f}'.replace('.', ',')
y_ = block('PROGRAMA · SUPERFICIES ÚTILES', [
    f'• Comedor y barra {f1(a_com)} m² · terraza {f1(a_ter)} m² · {seats} puestos',
    f'  ({len(STOOLS_BAR)} barra · {2 * len(STOOLS_C)} comunitaria · {4 * len(BOX_Y)} boxes · {len(TC_RECTS)} terraza)',
    f'• Cocina y despacho {f1(a_coc)} m² · cámara, bodegas y personal {f1(a_apo)} m²',
    f'• Baños {f1(a_ban)} m² (universal + WC) · patio de servicio {f1(a_pat)} m²',
    f'• Comedor / producción: {round(100 * r_com)} / {100 - round(100 * r_com)} (guía de referencia ≈ 60 / 40)'], ny)
y_ = block('CRITERIOS DE PROYECTO', [
    '• Ruta de 1,50 m del acceso a los baños: criterio de diseño, sin invasión de',
    '  pisos, hojas de puertas ni maceteros (ver control geométrico).',
    '• Público y servicio separados: abastecimiento y residuos por la calle',
    '  de servicio y el patio; nunca cruzan el comedor.',
    '• El garzón sale por P2 y comparte solo el pasillo transversal.',
    '• Vajilla sucia por ventana de retiro, directo a la zona de lavado.'], y_)
y_ = block('VERIFICACIONES PENDIENTES · no se afirma cumplimiento', [
    '• OGUC: carga de ocupación, evacuación y número de artefactos sanitarios.',
    '• Accesibilidad universal (DS 50): ruta, baño y tramo de barra rebajado.',
    '• Reglamento sanitario de alimentos: cámara, lavado, vestidor y campana.',
    '• Estructura de cubierta, extracción de humos y clima.'], y_)
y_ = block('TERRAZA MÓVIL Y OPERACIÓN', [
    f'• Terraza 100 % móvil: {len(TT_RECTS)} mesas plegables 0,70 × 0,70 y {len(TC_RECTS)} sillas',
    '  apilables. Fijos: jardinera del olivo, deck y toldo retráctil.',
    '• Al cierre: sillas y mesas entran por P1 a la bodega de terraza',
    '  (rack de 8 mesas + 2 pilas de 8 sillas), se recoge el toldo y se',
    '  cierra la reja plegable del acceso.',
    '• Caja en la cabecera de la barra: pedido, pago y retiro take-away',
    '  sin entrar al comedor; el corredor lleva el pedido a la mesa.',
    '• Barra: barriles en cámara bajo la contrabarra, frente a las choperas.',
    '• Cocina lineal: patio › cámara y bodega › mesón refrigerado › plancha',
    '  y freidoras › armado › emplatado › pasaplatos.',
    '• Personal: entra por el patio, vestidor y WC propios, luego cocina.'], y_)
GUARD_NOTES_BOTTOM = y_

# rotulo: banda negra con nombre en ambar
ry0 = 236
rect(g, 'L-MARCO', 'kfill', 214, ry0, 412, 289)
T_((222, ry0 + 13), NOMBRE, 10.5, weight=800, color=AMB, ls=0.8, fam=FCOND)
T_((222, ry0 + 19.5), 'Hamburguesas y cerveza artesanal · propuesta de interiorismo', 2.2, color=BG)
rect(g, 'L-MARCO', 'gfill', 222, ry0 + 22.5, 304, ry0 + 28)
text(g, 'L-TEXTO', (263, ry0 + 26.3), 'ANTEPROYECTO CONCEPTUAL · NO CONSTRUIDO', size=2.1, anchor='middle',
     weight=700, color=BG, halo=False, ls=0.15)
T_((222, ry0 + 33), 'Propuesta especulativa de portafolio, no encargada por el local.', 1.6, color='#D8D3CB')
T_((222, ry0 + 35.7), f'Recinto supuesto de {fmt(W)} × {fmt(L)} m ({round(W * L / 1e6)} m²) entre medianeros.', 1.6, color='#D8D3CB')
T_((222, ry0 + 41.5), 'Paleta de materiales' if COLOR else 'Simbología', 1.8, weight=600, color=AMB)
sy = ry0 + 45
if COLOR:
    MATS = (('floor', 'hormigón pulido'), ('bartop', 'madera oscura'), ('barbody', 'barra rojo vino'),
            ('leather', 'cuero ámbar · boxes'), ('ply', 'contrachapado'), ('steel_k', 'acero negro'),
            ('kitchen', 'baldosa cocina'), ('bath', 'terrazo · baños'), ('deck', 'deck terraza'))
    for i, (mk, lbl_) in enumerate(MATS):
        cx_, cy_ = 222 + (i % 3) * 28, sy + (i // 3) * 3.4
        rect(g, 'L-MARCO', 'fine', cx_, cy_ - 1.4, cx_ + 4, cy_ + 0.5, m=mk)
        T_((cx_ + 5.2, cy_ + 0.2), lbl_, 1.45, color=BG)
else:
    for i, (st_, lbl_) in enumerate((('wall', 'muro cortado'), ('med_nf', 'mobiliario'), ('proj', 'campana · toldo (proyección)'),
                                     ('axis', 'ruta accesible (criterio)'), ('canopy', 'copa del olivo'), ('hidden', 'bajo cubierta / giro Ø1,50'))):
        cx_, cy_ = 222 + (i % 2) * 42, sy + (i // 2) * 3.4
        if st_ == 'wall':
            rect(g, 'L-MARCO', 'afill', cx_, cy_ - 1.1, cx_ + 7, cy_ + 0.3)
        else:
            line(g, 'L-MARCO', 'lg_' + st_.replace('med_nf', 'med'), (cx_, cy_ - 0.4), (cx_ + 7, cy_ - 0.4))
        T_((cx_ + 9, cy_ + 0.2), lbl_, 1.5, color=BG)
line(g, 'L-MARCO', 'rule', (308, ry0 + 3), (308, 286))
fields = [('LÁMINA', 'Planta · Corte A–A · Flujos'), ('ESCALAS', '1:75 planta y corte · 1:300 flujos'),
          ('FORMATO', 'A3 horizontal · imprimir al 100 %'), ('UNIDADES', 'cotas en m entre caras terminadas'),
          ('FECHA', 'diciembre 2026 · v01' + (' · ilustrada' if COLOR else ''))]
fy = ry0 + 6
for lbl_, val in fields:
    T_((312, fy), lbl_, 1.4, weight=700, color=AMB, ls=0.2)
    T_((312, fy + 2.6), val, 1.65, color=BG)
    fy += 6.0
T_((372, ry0 + 6), 'LÁMINA N.º', 1.4, weight=700, color=AMB, ls=0.2)
T_((372, ry0 + 20), 'A-01', 11, weight=800, color=BG, fam=FCOND)
T_((312, ry0 + 39), 'ESCALA GRÁFICA 1:75', 1.4, weight=700, color=AMB, ls=0.2)
for i in range(5):
    rect(g, 'L-MARCO', 'afill' if i % 2 == 0 else 'fine', 312 + i * 13.333, ry0 + 41.5, 312 + (i + 1) * 13.333, ry0 + 42.8)
for i in range(6):
    T_((312 + i * 13.333, ry0 + 46.3), f'{i}' + (' m' if i == 5 else ''), 1.4, anchor='middle', color=BG)
T_((345, ry0 + 50), f'Control: {fmt(W)} m = {W / 75:.1f} mm en la planta impresa al 100 %', 1.35, anchor='middle', color='#D8D3CB')

# ===================================================================
#  CONTROLES
# ===================================================================
check(XR1 - XR0 == 1500 and Y_X1 - Y_X0 == 1200, 'Ruta: 1,50 longitudinal y 1,20 transversal hasta P4 (baños)')
for name, geom in obst.items():
    if name.startswith('fachada'):
        continue
    check(geom.intersection(ROUTE).area == 0, f'Ruta accesible no invadida por: {name}')
check(XAI - XBB == 1000, f'Paso de trabajo tras la barra: {fmt(XAI - XBB)}')
check(XBA1 - XC_S1 == 1300, f'Pasillo de boxes: {fmt(XBA1 - XC_S1)}')
check(2200 - 1000 == 1200, 'Cocina: pasillo línea caliente–isla 1,20')
check(YKB0 - 14100 == 1800, 'Cocina: isla a muro de cámaras 1,80 (apertura de P8 incluida)')
uni = box(8150, YK1, W - T, 13450)
circ_ = Point(*TURN_C).buffer(TURN_R)
check(uni.contains(circ_), 'Baño universal: círculo de giro Ø1,50 dentro del recinto')
fixtures = [box(9200, 12750, 9650, 13450), box(8150, 12850, 8600, 13450)]
check(all(not circ_.intersects(f_) for f_ in fixtures), 'Baño universal: giro Ø1,50 libre de WC y lavamanos')
supply = LineString([(8600, L), (8600, 15450), (XK2, 15450), (3200, 15450)])
check(not supply.buffer(300).intersects(Point(*CARCAJ).buffer(450)) and not supply.buffer(300).intersects(box(9000, 15100, 9750, 16300)), 'Recorrido de abastecimiento (0,60 libre) sin chocar macetero ni contenedores')
check(not supply.intersects(dining) and not supply.intersects(baths), 'Abastecimiento sin cruzar comedor ni baños')
cut = LineString([(0, Y_CUT), (W, Y_CUT)])
hit = sorted(n for n, gm in obst.items() if gm.intersects(cut))
need = {'barra', 'contrabarra', 'mesa comunitaria', 'box 2', f'piso barra y={fmt(6250)}'}
check(need <= set(hit), f'Corte A–A (y={fmt(Y_CUT)}) atraviesa: {", ".join(hit)}')
check(STOOLS_BAR[0] - 200 >= YB0 and STOOLS_BAR[-1] + 200 <= YB1, f'{len(STOOLS_BAR)} pisos de barra dentro del largo de la barra')
# terraza movil y cierre nocturno
check(len(TT_RECTS) == 8 and len(TC_RECTS) == 16, f'Terraza: {len(TT_RECTS)} mesas y {len(TC_RECTS)} sillas, todas móviles')
check(8 * 70 <= RACK[3] - RACK[1] and len(STACKS) * 8 >= len(TC_RECTS), 'Bodega de terraza: rack para 8 mesas plegadas y 2 pilas de 8 sillas')
stored = unary_union([box(*RACK)] + [box(*q) for q in STACKS])
check(box(*BT).contains(stored), 'Bodega de terraza: mobiliario guardado dentro del recinto')
check(box(*BT_FREE).intersection(stored).area == 0 and BT_FREE[2] - BT_FREE[0] >= 700, 'Bodega de terraza: maniobra libre de 0,70 frente a P12')
tpieces = [box(*q) for q in TT_RECTS + TC_RECTS]
gate_path = box(GATE[0], TF, GATE[1], YF0)
check(all(not q.intersects(gate_path) for q in tpieces), 'Terraza: mesas y sillas fuera del paso de acceso de 1,50')
check(all(terr.contains(q) and not q.intersects(Polygon(JT)) for q in tpieces), 'Terraza: mobiliario dentro del antejardín y fuera de la jardinera')
check(all(not a_.intersects(b_) for i_, a_ in enumerate(tpieces) for b_ in tpieces[i_ + 1:] if a_.intersection(b_).area > 0) and
      all(a_.intersection(b_).area == 0 for i_, a_ in enumerate(tpieces) for b_ in tpieces[i_ + 1:]), 'Terraza: mesas y sillas sin traslapes')
aisle_d = (8500 - TS / 2 - CS) - (6000 + TS / 2 + CS)
check(aisle_d >= 900, f'Deck: pasillo central de servicio {fmt(aisle_d)}')
ty_d = 1800 - TS / 2 - (800 + TS / 2)
check(ty_d >= 300, f'Deck: separación entre filas de mesas {fmt(ty_d)} (sillas a los costados)')
check(0.55 <= r_com <= 0.75, f'Relación comedor/producción {r_com:.2f} dentro del rango de referencia')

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
