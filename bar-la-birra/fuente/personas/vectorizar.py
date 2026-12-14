"""Vectoriza siluetas de personas reales (imagen entregada por el cliente) a poligonos en mm.

Uso: python3 vectorizar.py  ->  siluetas.json  {nombre: {"h": alto_mm, "rings": [[[x, y], ...], ...]}}
Coordenadas: origen en los pies (centro), +y hacia arriba, ya escaladas a la altura indicada.
"""
import json, os
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
# (nombre, bbox en px de la imagen original, altura real en mm)
SEL = {
    'barman':        ((449, 655, 69, 184), 1750),   # hombre de pie, frontal
    'clienta_barra': ((1010, 185, 45, 168), 1650),  # mujer de pie
    'amigas':        ((704, 420, 114, 176), 1680),  # dos mujeres conversando
    'cliente':       ((175, 658, 66, 181), 1780),   # hombre de pie
}
img = cv2.imread(os.path.join(AQUI, 'siluetas_origen.png'), cv2.IMREAD_GRAYSCALE)
out = {}
for nombre, ((x, y, w, h), alto) in SEL.items():
    crop = img[y - 2:y + h + 2, x - 2:x + w + 2]
    bw = (crop < 120).astype(np.uint8) * 255
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, np.ones((5, 2), np.uint8))   # cierra rayas de compresion
    bw = cv2.resize(bw, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    bw = (cv2.GaussianBlur(bw, (11, 11), 0) > 127).astype(np.uint8) * 255
    cs, hier = cv2.findContours(bw, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    ys, xs = np.nonzero(bw)
    top, bot, cx = ys.min(), ys.max(), (xs.min() + xs.max()) / 2
    f = alto / (bot - top)
    rings = []
    for c in cs:
        if cv2.contourArea(c) < 60:
            continue
        a = cv2.approxPolyDP(c, 2.2, True)[:, 0, :]
        rings.append([[round((px - cx) * f, 1), round((bot - py) * f, 1)] for px, py in a])
    out[nombre] = {'h': alto, 'rings': rings}
    print(nombre, len(rings), sum(len(r) for r in rings), 'pts')
json.dump(out, open(os.path.join(AQUI, 'siluetas.json'), 'w'))
