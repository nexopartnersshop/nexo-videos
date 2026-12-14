"""Capa ilustrada de Bar La Birra: texturas CC0 (Poly Haven) recoloreadas a la paleta rojo vino /
ambar / negro, sombras suaves de luz interior, vegetacion real renderizada (olivo, carcaj, maceteros,
suculentas) y corte con muro de ladrillo, letrero luminoso y lamparas colgantes.
Lineas, cotas y textos siguen vectoriales."""
import math, random
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from ilu_base import *          # DEFS, tex, png, path, poly_d, circ, lin, rad, clip, jitter, wood


def build(G):
    add = G['add']
    v, W, L, T = G['PLAN'], G['W'], G['L'], G['T']
    raw = lambda layer, svg, view=v: add(view, 'raw', layer, None, svg=svg)
    K = 0.12                                   # sombras suaves de luz interior/cenital

    dining, kitchen, baths, patio, terr = G['dining'], G['kitchen'], G['baths'], G['patio'], G['terr']
    YF0, YF1, YK1, YKB1 = G['YF0'], G['YF1'], G['YK1'], G['YKB1']
    XBB, XAI, XBT, YB0, YB1 = G['XBB'], G['XAI'], G['XBT'], G['YB0'], G['YB1']
    DECK = box(*G['DECK'])
    JT = Polygon(G['JT'])
    back = unary_union([box(T, YKB1, 2200, L - T), box(2350, YKB1, 4000, L - T), box(4150, YKB1, G['XK1'], L - T)])

    # ---------------------------------------------------------------- pavimentos
    o = []
    aisle = box(XBB, YB0, XAI, YB1)
    o.append(path(v, dining.difference(aisle), tex('hormigon_pulido', v, 2400), .9))
    o.append(path(v, dining, rad([(0, '#FFF3DD', .22), (1, '#000000', .10)], cx=.45, cy=.55, r=.8)))
    o.append(path(v, aisle, tex('caucho', v, 1200)))
    o.append(path(v, unary_union([kitchen, back]), tex('baldosa_cocina', v, 1200), .85))
    o.append(path(v, baths, tex('terrazzo', v, 1800), .9))
    o.append(path(v, patio, tex('hormigon_pulido', v, 2400), .75) + path(v, patio, '#4A4038', .12))
    grav = terr.difference(DECK).difference(JT)
    o.append(path(v, grav, tex('grava', v, 1000)))
    o.append(path(v, box(G['GATE'][0], 0, G['GATE'][1], YF0), tex('hormigon_pulido', v, 2400), .85))
    o.append(path(v, DECK, tex('deck', v, 1500, 90)) + path(v, DECK, lin([(0, '#FFE9C8', .18), (1, '#1A0E06', .22)], 0, 0, 1, 1)))
    for x in range(int(DECK.bounds[0]) + 1200, int(DECK.bounds[2]), 1200):
        o.append(f'<path d="{poly_d(v, [(x, DECK.bounds[1]), (x, DECK.bounds[3])])}" stroke="#3B2414" stroke-width=".1" stroke-opacity=".6"/>')
    raw('R-SUELO', ''.join(o))

    # ---------------------------------------------------------------- sombras
    def sweep(geom, h):
        dx, dy = K * h, -K * h
        parts = [geom, affinity.translate(geom, dx, dy)]
        for g in getattr(geom, 'geoms', [geom]):
            cs = list(g.exterior.coords)
            for a, b in zip(cs, cs[1:]):
                parts.append(Polygon([a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]).buffer(0))
        return unary_union(parts)
    low, high = [], []
    for name, gm in G['obst'].items():
        h = (1100 if name in ('barra', 'caja') else 900 if name == 'contrabarra' else 1100 if name.startswith('box')
             else 1050 if name.startswith('mesa comunitaria') else 750 if name.startswith('piso') or name.startswith('mesa')
             else 850 if name.startswith('silla') else 900 if name in ('meson despacho', 'linea caliente', 'isla')
             else 500 if name.startswith('macetero') or name.startswith('jardinera') else None)
        if h:
            low.append(sweep(gm, h))
    floor = unary_union([dining, kitchen, baths, patio, terr, back])
    for it in G['items']:
        if it['layer'] in ('A-MURO', 'A-TABIQUE') and it['kind'] == 'poly' and it['view'] is v:
            high.append(sweep(Polygon(it['pts']).buffer(0), 2400))
    H = unary_union(high).intersection(floor)
    Lw = unary_union(low).intersection(floor).difference(H)
    sh = '#24180F'
    raw('R-SOMBRAS', path(v, Lw.buffer(40), sh, .06) + path(v, Lw, sh, .16))
    tx, ty = G['OLIVO']
    cid0 = clip(v, terr)
    raw('R-SOMBRAS-ALTAS', path(v, H.buffer(50), sh, .05) + path(v, H, sh, .12) +
        f'<g clip-path="url(#{cid0})">' + png(v, 'olivo_planta_sombra', tx + 700, ty - 700, 3300, op=.6) + '</g>')

    # ---------------------------------------------------------------- jardinera terraza y maceteros
    o = []
    o.append(path(v, JT, tex('acero_negro', v, 900)) + path(v, JT, 'none', stroke='#111', sw=.25))
    soil = JT.buffer(-100, join_style=2)
    o.append(path(v, soil, tex('piedrecilla', v, 700)) + path(v, soil, rad([(0, '#000', 0), (1, '#000', .3)], r=.75)))
    rng = random.Random(5)
    jx0, jy0, jx1, jy1 = JT.bounds          # posiciones relativas a la jardinera (u, v en 0..1)
    sucs = [(jx0 + u * (jx1 - jx0), jy0 + w_ * (jy1 - jy0), s_ * (jx1 - jx0) / 2400) for u, w_, s_ in
            ((.17, .21, 520), (.83, .79, 460), (.85, .18, 420), (.15, .82, 480), (.29, .58, 300), (.73, .47, 320),
             (.54, .16, 300), (.40, .87, 280), (.08, .45, 300), (.92, .55, 260))]
    pl = []
    for i, (x, y, w) in enumerate(sucs):
        nm = f'suculenta_{i % 9}'; r_ = rng.uniform(0, 360)
        pl.append(png(v, nm + '_sombra', x + 60, y - 60, w, r_, .6) + png(v, nm, x, y, w, r_))
    cj = clip(v, soil)
    o.append(f'<g clip-path="url(#{cj})">' + ''.join(pl) + '</g>')
    for (c, r, nm) in G['POTS']:
        o.append(circ(v, c, r, '#2A2624') + circ(v, c, r * .85, '#5E4A3A'))
        o.append(png(v, nm + '_planta_sombra', c[0] + 120, c[1] - 120, r * 2.6, 0, .6) + png(v, nm + '_planta', c[0], c[1], r * 2.6, rng.uniform(0, 360)))
    cx, cy = G['CARCAJ']
    o.append(circ(v, (cx, cy), 450, '#6E5A48') + circ(v, (cx, cy), 380, '#4B3C30'))
    o.append(png(v, 'arbol_carcaj_planta_sombra', cx + 300, cy - 300, 1700, 20, .7) + png(v, 'arbol_carcaj_planta', cx, cy, 1700, 20))
    raw('R-JARDIN', ''.join(o))

    # ---------------------------------------------------------------- materiales y mobiliario
    o = []
    wr = random.Random(3)
    dark = ('#6A4A33', '#4E3626', '#2E1E14')
    ply = ('#E6C796', '#D2AC74', '#A57E4C')
    o.append(wood(v, box(T, G['Y_CAJA0'], XBT, YB0), *dark, 'x', 50, wr, tx='madera_oscura', tsize=1500))
    o.append(wood(v, box(XAI, YB0, XBT, YB1), *dark, 'y', 50, wr, tx='madera_oscura', tsize=1500))
    o.append(path(v, box(T, YB0, XBB, YB1), tex('acero_negro', v, 900)) + path(v, box(T, YB0, XBB, YB1), lin([(0, '#FFFFFF', .12), (1, '#000', .2)], 0, 0, 1, 0), stroke='#111', sw=.22))
    steel = lin([(0, '#EEF1F0'), (.5, '#BCC3C1'), (1, '#E2E6E4')], 0, 0, 1, 1)
    stools = rad([(0, '#F4C25A'), (.7, '#E2A12B'), (1, '#9C6A12')], cx=.4, cy=.4, r=.7)
    for name, gm in G['obst'].items():
        if name.startswith('piso'):
            c = gm.centroid; r = 200 if 'barra' in name else 190
            o.append(circ(v, (c.x, c.y), r, '#151515') + circ(v, (c.x, c.y), r * .72, stools))
    # mesa comunitaria y mesas
    # mesas fijas de 4: cubierta contrachapado, sillas negras
    for cr in G['MC_RECTS']:
        o.append(path(v, Polygon(G['rrect'](*cr, 40)), '#1C1C1D', stroke='#000', sw=.15))
        o.append(path(v, Polygon(G['rrect'](cr[0] + 60, cr[1] + 60, cr[2] - 60, cr[3] - 60, 30)), 'none', stroke='#4A4744', sw=.1))
    for tb in G['MT_RECTS']:
        o.append(wood(v, box(*tb), *ply, 'x', 40, wr, tx='contrachapado'))
    # terraza: mesas plegables (tablero contrachapado) y sillas apilables negras
    for tb in G['TT_RECTS']:
        o.append(wood(v, box(*tb), *ply, 'y', 40, wr, tx='contrachapado'))
    for cr in G['TC_RECTS'] + G['STACKS']:
        o.append(path(v, Polygon(G['rrect'](*cr, 40)), '#1C1C1D', stroke='#000', sw=.2))
        o.append(path(v, Polygon(G['rrect'](cr[0] + 70, cr[1] + 70, cr[2] - 70, cr[3] - 70, 30)), 'none', stroke='#4A4744', sw=.12))
    rk = box(*G['RACK'])
    o.append(path(v, rk, tex('contrachapado', v, 900), stroke='#5A4028', sw=.15))
    for j in range(8):
        yy = G['RACK'][1] + 40 + j * 70
        o.append(f'<path d="{poly_d(v, [(G["RACK"][0] + 30, yy), (G["RACK"][2] - 30, yy)])}" stroke="#2E1E14" stroke-width=".12"/>')
    # boxes en cuero ambar
    BP, BS = G['BOX_P'], G['BOX_S']
    for y0 in G['BOX_Y']:
        for a, b, bk in ((y0, y0 + BS, (y0, y0 + 120)), (y0 + BP - BS, y0 + BP, (y0 + BP - 120, y0 + BP))):
            seat = box(G['XBA1'], a, G['XBO1'], b)
            o.append(path(v, seat, tex('cuero_ambar', v, 900)) + path(v, seat, lin([(0, '#FFF0C8', .25), (1, '#3A2406', .25)], 0, 0, 1, 0), stroke='#4A2C08', sw=.2))
            o.append(path(v, box(G['XBA1'], *bk[:1], G['XBO1'], bk[1]) if False else box(G['XBA1'], bk[0], G['XBO1'], bk[1]), '#7A4A10', .85, stroke='#4A2C08', sw=.2))
            for xq in range(G['XBA1'] + 300, G['XBO1'], 300):
                o.append(circ(v, (xq, (a + b) / 2 + (0 if a == y0 else 0)), 14, '#5A360A', .8))
        o.append(wood(v, box(8500, y0 + BS, G['XBO1'] - 50, y0 + BP - BS), *ply, 'x', 40, wr, tx='contrachapado'))
    # despacho, cocina y equipos en acero
    for it in G['items']:
        if it['view'] is v and it['layer'] in ('A-COCINA', 'A-MOBILIARIO') and it.get('m') in ('equip', 'steel'):
            gm = Polygon(it['pts'])
            o.append(path(v, gm, steel, stroke='#3B3F3E', sw=.18))
        if it['view'] is v and it.get('m') == 'bin':
            o.append(path(v, Polygon(it['pts']), lin([(0, '#55665A'), (1, '#2E3A31')], 0, 0, 1, 1), stroke='#111', sw=.2))
        if it['view'] is v and it.get('m') == 'shelf':
            o.append(path(v, Polygon(it['pts']), tex('contrachapado', v, 900), stroke='#5A4028', sw=.15))
    # banos: cubierta de lavamanos y artefactos
    o.append(wood(v, box(G['XK2'], 12400 + G['DY'], 7050, 13800 + G['DY']), *dark, 'y', 40, wr, tx='madera_oscura'))
    for it in G['items']:
        if it['view'] is v and it.get('m') == 'sanit':
            gm = Polygon(it['pts']) if it['kind'] == 'poly' else Point(*it['c']).buffer(it['r'])
            o.append(path(v, gm, rad([(0, '#FFFFFF'), (1, '#D9DBDA')], cx=.4, cy=.4, r=.7), stroke='#55504B', sw=.15))
    raw('R-MADERA', ''.join(o))

    # ---------------------------------------------------------------- olivo
    cid = clip(v, box(0, 0, W, YF0))
    raw('R-ARBOL', f'<g clip-path="url(#{cid})">' + png(v, 'olivo_planta', tx, ty, 3300, op=.88) + '</g>')

    build_section(G)


def build_section(G):
    add = G['add']
    s, W, T = G['SEC'], G['W'], G['T']
    raw = lambda layer, svg, view=s: add(view, 'raw', layer, None, svg=svg)
    H_CL, H_RF = G['H_CL'], G['H_RF']
    # ---------------- A-A: muro de fondo en ladrillo con veladura, letrero luminoso
    o = []
    wallb = box(T, 0, W - T, H_CL)
    holes = [box(300, 900, 1300, 1500), box(5500, 900, 6300, 1500), box(1500, 0, 2400, 2100), box(7100, 0, 8000, 2100)]
    wb = wallb.difference(unary_union(holes))
    o.append(path(s, wb, tex('ladrillo', s, 1800)) + path(s, wb, '#FAF8F4', .30))
    o.append(path(s, wallb, lin([(0, '#000000', .18), (.25, '#000', 0), (1, '#000', .08)], 0, 0, 0, 1)))
    for hb in holes:
        o.append(path(s, hb, '#3A332E', .55 if hb.bounds[1] > 0 else .75, stroke='#2B2826', sw=.12))
    o.append(path(s, box(G['XBT'], 0, G['XBT'] + 100, H_CL), '#2B2826'))
    sign = box(3400, 2350, 5300, 3050)
    o.append(path(s, sign, '#1B1A19', stroke='#000', sw=.2))
    gx, gy = s.p(4350, 2700)
    glow = rad([(0, '#E2A12B', .45), (1, '#E2A12B', 0)], r=.5)
    o.append(f'<ellipse cx="{gx:.2f}" cy="{gy:.2f}" rx="{1900 * s.s * .75:.2f}" ry="{700 * s.s * 1.1:.2f}" fill="{glow}"/>')
    nm = G['NOMBRE'].replace('BAR ', '')
    o.append(f'<text x="{gx:.2f}" y="{gy + 2.2:.2f}" font-weight="800" font-size="6.6" '
             f'text-anchor="middle" fill="#FFD27A" letter-spacing=".8" style="paint-order:stroke;font-family:{G["FCOND"]}" stroke="#E2A12B" '
             f'stroke-width=".5" stroke-opacity=".6">{nm}</text>')
    # luz de las repisas de la contrabarra
    for hs in (1500, 1900, 2300):
        x0_, y0_ = s.p(T, hs + 330)
        x1_, y1_ = s.p(500, hs)
        o.append(f'<rect x="{x0_:.2f}" y="{y0_:.2f}" width="{x1_ - x0_:.2f}" height="{y1_ - y0_:.2f}" fill="{lin([(0, "#FFD98A", .0), (1, "#FFD98A", .45)], 0, 0, 0, 1)}"/>')
    raw('R-S-CIELO', ''.join(o))
    o = []
    for xp, hb in ((2200, 2150), (5400, 1550), (6750, 1550)):
        cx, cy = s.p(xp, hb)
        g2 = rad([(0, '#FFD98A', .6), (1, '#FFD98A', 0)], r=.5)
        o.append(f'<ellipse cx="{cx:.2f}" cy="{cy + 3:.2f}" rx="9" ry="9" fill="{g2}"/>')
    raw('R-S-VISTA', ''.join(o))
    raw('R-S-SUELO', path(s, box(T, -450, W - T, -150), tex('grava', s, 1000), .8) +
        path(s, box(T, -150, W - T, 0), tex('hormigon_pulido', s, 2400)))
    o = []
    for x0, x1 in ((T, 800), (1830, 2450), (2690, 3110), (4850, 5950), (6200, 7300), (8300, 9800)):
        g = rad([(0, '#24180F', .45), (1, '#24180F', 0)], r=.5)
        cx, cy = s.p((x0 + x1) / 2, 0)
        o.append(f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{(x1 - x0) * s.s * .62:.2f}" ry="1.1" fill="{g}"/>')
    raw('R-S-SOMBRA', ''.join(o))
    o = []
    for x0 in (0, W - T):
        wl = box(x0, -450, x0 + T, H_RF + 250)
        o.append(path(s, wl, tex('ladrillo', s, 900)) + path(s, wl, '#1B1A19', .35, stroke='#111', sw=.5))
    raw('R-S-MURO', ''.join(o))

    # ---------------- B-B: medianero izquierdo en vista (ladrillo), olivo, luces y suelos
    b = G['LON']
    L, YF0, YF1, YK0, YK1 = G['L'], G['YF0'], G['YF1'], G['YK0'], G['YK1']
    o = []
    bw = box(YF1, 0, YK0, H_CL)
    o.append(path(b, bw, tex('ladrillo', b, 1800)) + path(b, bw, '#FAF8F4', .38))
    o.append(path(b, box(YK1, 0, G['YKB0'], G['H_KC']), tex('baldosa_cocina', b, 1200), .55))
    for hs in (1500, 1900, 2300):
        x0_, y0_ = b.p(G['YB0'] + 200, hs + 330)
        x1_, y1_ = b.p(G['YB1'] - 300, hs)
        o.append(f'<rect x="{x0_:.2f}" y="{y0_:.2f}" width="{x1_ - x0_:.2f}" height="{y1_ - y0_:.2f}" fill="{lin([(0, "#FFD98A", .0), (1, "#FFD98A", .4)], 0, 0, 0, 1)}"/>')
    o.append(png(b, 'olivo_alzado', G['OLIVO'][1], 450, 3300, ax=.5, ay=1, op=.95))
    raw('R-S-CIELO', ''.join(o), b)
    o = []
    for yc in G['ROWS']:
        cx, cy = b.p(yc, 1550)
        g2 = rad([(0, '#FFD98A', .6), (1, '#FFD98A', 0)], r=.5)
        o.append(f'<ellipse cx="{cx:.2f}" cy="{cy + 2:.2f}" rx="5" ry="5" fill="{g2}"/>')
    raw('R-S-VISTA2', ''.join(o), b)
    raw('R-S-SUELO', path(b, box(0, -450, L, -150), tex('grava', b, 1000), .8) +
        path(b, box(YF0, -150, L - G['T'], 0), tex('hormigon_pulido', b, 2400)) +
        path(b, box(G['DECK'][1], -60, G['DECK'][3], 0), tex('deck', b, 1500)), b)
    o = []
    for u0, u1 in ((L - G['T'], L), (YF0, YF0 + 150)):
        wl = box(u0, -450 if u0 > YF0 + 200 else 2800, u1, H_RF + 250)
        o.append(path(b, wl, tex('ladrillo', b, 900)) + path(b, wl, '#1B1A19', .3, stroke='#111', sw=.4))
    raw('R-S-MURO', ''.join(o), b)
