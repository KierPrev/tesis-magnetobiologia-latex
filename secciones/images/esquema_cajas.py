"""Esquema del recipiente plástico (tupper) con 27 cajas de acrílico.

Tres pisos apilados (A inferior, B medio, C superior), cada uno con una
grilla de 3x3 cajas. Numeración por piso: 1-3 atrás, 4-6 medio, 7-9 frente,
de izquierda a derecha.

Coordenadas:
  x: columnas (0 = izquierda, 1 = centro, 2 = derecha)
  y: filas    (0 = frente,    1 = medio,  2 = atrás)
  z: altura

Proyección: perspectiva caballera reducida (frente en verdadera magnitud,
profundidad acortada en diagonal). Es más legible que la isométrica pura,
que gira la grilla 45° y hace que los pisos se solapen.

Uso:  python esquema_cajas.py   ->  esquema_cajas.pdf / esquema_cajas.png
"""
import math

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Polygon

# ---------------------------------------------------------------- tipografía
# Misma familia que el cuerpo de la tesis (TeX Gyre Pagella / Palatino).
for f in font_manager.findSystemFonts():
    if "texgyrepagella" in f.lower():
        font_manager.fontManager.addfont(f)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["TeX Gyre Pagella", "Palatino", "Palatino Linotype",
                   "DejaVu Serif"],
    "font.size": 9,
    "pdf.fonttype": 42,       # fuentes embebidas como TrueType (texto editable)
})

# ---------------------------------------------------------------- proyección
K, ANG = 0.42, math.radians(35)          # acortamiento y ángulo de fuga
DX, DY = K * math.cos(ANG), K * math.sin(ANG)


def P(x, y, z):
    return (x + y * DX, z + y * DY)


# ---------------------------------------------------------------- geometría
PASO = 1.0        # separación entre centros de cajas
LADO = 0.78       # lado de cada caja
ALTO = 0.30       # altura de cada caja
SEP_PISO = 1.25   # separación vertical entre pisos
MARGEN = 0.12     # borde de la bandeja de cada piso
PISOS = ["A", "B", "C"]
ANCHO_GRILLA = 2 * PASO + LADO

# ---------------------------------------------------------------- estilo
TOPE, FRENTE, LATERAL = "#f4f4f4", "#d9d9d9", "#bdbdbd"
LINEA = "#2b2b2b"
GRIS_TEXTO = "#4d4d4d"
LW_CAJA, LW_BANDEJA, LW_RECIP = 0.55, 0.8, 0.7


def cara(ax, pts, color, z, lw=LW_CAJA):
    ax.add_patch(Polygon([P(*p) for p in pts], closed=True, facecolor=color,
                         edgecolor=LINEA, linewidth=lw, joinstyle="round",
                         zorder=z))


def caja(ax, x0, y0, z0, numero, orden):
    x1, y1, z1 = x0 + LADO, y0 + LADO, z0 + ALTO
    cara(ax, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], FRENTE, orden)
    cara(ax, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], LATERAL, orden)
    cara(ax, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], TOPE, orden)
    cx, cy = P(x0 + LADO / 2, y0 + LADO / 2, z1)
    ax.text(cx, cy, str(numero), ha="center", va="center", fontsize=8.5,
            zorder=orden + 0.5)


def bandeja(ax, z, orden):
    a, b = -MARGEN, ANCHO_GRILLA + MARGEN
    cara(ax, [(a, a, z), (b, a, z), (b, b, z), (a, b, z)], "white", orden,
         lw=LW_BANDEJA)


fig, ax = plt.subplots(figsize=(6.0, 4.9))

# ---------------------------------------------------------------- pisos
orden = 1
for k, piso in enumerate(PISOS):
    z = k * SEP_PISO
    bandeja(ax, z, orden)
    orden += 1
    for fila in (2, 1, 0):          # de atrás hacia adelante (pintor)
        for col in (0, 1, 2):       # de izquierda a derecha
            numero = (2 - fila) * 3 + col + 1
            caja(ax, col * PASO, fila * PASO, z, numero, orden)
            orden += 1
    lx, ly = P(-MARGEN, 0, z)
    ax.text(lx - 0.40, ly + 0.22, f"Piso {piso}", ha="right", va="center",
            fontsize=10, fontweight="bold")

# ---------------------------------------------------------------- recipiente
a, b = -0.30, ANCHO_GRILLA + 0.30
zb, zt = -0.08, (len(PISOS) - 1) * SEP_PISO + ALTO + 0.35
aristas = [
    ((a, a, zb), (b, a, zb)), ((b, a, zb), (b, b, zb)),
    ((a, a, zb), (a, a, zt)), ((b, a, zb), (b, a, zt)), ((b, b, zb), (b, b, zt)),
    ((a, a, zt), (b, a, zt)), ((b, a, zt), (b, b, zt)),
    ((b, b, zt), (a, b, zt)), ((a, b, zt), (a, a, zt)),
]
for p, q in aristas:
    (x1, y1), (x2, y2) = P(*p), P(*q)
    ax.plot([x1, x2], [y1, y2], ls=(0, (4, 3)), lw=LW_RECIP, color="#7a7a7a",
            zorder=0.5)
tx, ty = P((a + b) / 2, b, zt)
ax.text(tx, ty + 0.07, "recipiente plástico (tupper)", ha="center",
        va="bottom", fontsize=9, style="italic", color=GRIS_TEXTO)

# ---------------------------------------------------------------- caja de acrílico
# Rótulo con línea guía horizontal hacia la cara lateral de la caja 9 del piso C.
zc = (len(PISOS) - 1) * SEP_PISO
px, py = P(2 * PASO + LADO, LADO / 2, zc + ALTO / 2)
rx = P(b, 2 * PASO + LADO, 0)[0] + 0.15
ry = py
ax.plot([px, rx - 0.05], [py, ry], lw=0.6, color=LINEA, zorder=300)
ax.plot(px, py, marker="o", ms=2.2, color=LINEA, zorder=301)
ax.text(rx, ry, "caja de acrílico", ha="left", va="center", fontsize=9,
        zorder=300)

# ---------------------------------------------------------------- ejes
for col, nombre in enumerate(["izquierda", "centro", "derecha"]):
    x, y = P(col * PASO + LADO / 2, -MARGEN, zb)
    ax.text(x, y - 0.07, nombre, ha="center", va="top", fontsize=9)
for fila, nombre in enumerate(["frente", "medio", "atrás"]):
    x, y = P(b + 0.22, fila * PASO + LADO / 2, zb)
    ax.text(x, y, nombre, ha="left", va="center", fontsize=9)

# Lado del observador
xo = P(PASO + LADO / 2, 0, 0)[0]
ax.add_patch(FancyArrowPatch((xo, zb - 0.72), (xo, zb - 0.40),
                             arrowstyle="-|>", mutation_scale=9, lw=0.8,
                             color=LINEA, zorder=300))
ax.text(xo, zb - 0.76, "observador", ha="center", va="top", fontsize=8.5,
        color=GRIS_TEXTO)

ax.set_aspect("equal")
ax.axis("off")
ax.autoscale_view()
fig.tight_layout(pad=0.2)
for ext in ("pdf", "png"):
    fig.savefig(f"esquema_cajas.{ext}", dpi=300, bbox_inches="tight",
                pad_inches=0.03, facecolor="white")
print("ok")
