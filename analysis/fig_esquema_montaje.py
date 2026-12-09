"""Esquema de bloques del montaje experimental (ES/EN) para la diapositiva 9."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "figures"
T = {"es": dict(caja="Caja negra + toalla", fuente="Fuente\n5 V", r="R serie\n1 %", a="Multímetro\n(mA)",
                led="LED", ccs="CCSB1 + CCS200/M\nespectrómetro", pc="PC\nThorSpectra", luz="luz", usb="USB",
                pie="R = 1,5 kΩ / 680 / 330 / 150 Ω → 2 / 4,5 / 9 / 20 mA"),
     "en": dict(caja="Black box + towel", fuente="Supply\n5 V", r="Series R\n1 %", a="Multimeter\n(mA)",
                led="LED", ccs="CCSB1 + CCS200/M\nspectrometer", pc="PC\nThorSpectra", luz="light", usb="USB",
                pie="R = 1.5 kΩ / 680 / 330 / 150 Ω → 2 / 4.5 / 9 / 20 mA")}
NAVY, TEAL, RED, GREY = "#002B4F", "#00968F", "#C8302C", "#5A6270"
def caja(ax, x, y, w, h, txt, ec=NAVY, fc="white", fs=10, b=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", ec=ec, fc=fc, lw=1.3))
    ax.text(x + w/2, y + h/2, txt, ha="center", va="center", fontsize=fs, color=NAVY, weight="bold" if b else "normal")
def flecha(ax, p, q, c=NAVY, txt=None, off=(0, 0.09), ls="-"):
    ax.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.3, ls=ls, shrinkA=0, shrinkB=0))
    if txt: ax.text((p[0]+q[0])/2 + off[0], (p[1]+q[1])/2 + off[1], txt, ha="center", va="center", fontsize=9, color=c, style="italic")
def linea(ax, p, q, c=NAVY): ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=1.3)
for L, t in T.items():
    fig = plt.figure(figsize=(4.7, 1.62), dpi=300); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 4.7); ax.set_ylim(0.32, 1.94); ax.axis("off")
    # caja negra
    ax.add_patch(Rectangle((2.95, 0.42), 1.68, 1.5, ec=GREY, fc="#EEF1F5", lw=1.1, ls="--"))
    ax.text(3.79, 1.80, t["caja"], ha="center", va="center", fontsize=9, color=GREY, style="italic")
    # circuito (fila superior)
    caja(ax, 0.05, 1.12, 0.7, 0.55, t["fuente"])
    caja(ax, 1.0, 1.12, 0.7, 0.55, t["r"])
    caja(ax, 1.95, 1.12, 0.82, 0.55, t["a"])
    caja(ax, 3.2, 1.17, 0.55, 0.45, t["led"], ec=RED, fs=10.5, b=True)
    linea(ax, (0.75, 1.50), (1.0, 1.50)); linea(ax, (1.7, 1.50), (1.95, 1.50)); linea(ax, (2.77, 1.50), (3.2, 1.50))
    # retorno al negativo de la fuente
    linea(ax, (3.2, 1.27), (2.9, 1.27)); linea(ax, (2.9, 1.27), (2.9, 0.99)); linea(ax, (2.9, 0.99), (0.4, 0.99))
    linea(ax, (0.4, 0.99), (0.4, 1.12))
    # luz hacia el espectrómetro
    caja(ax, 3.08, 0.5, 1.45, 0.4, t["ccs"], ec=TEAL, fs=9)
    flecha(ax, (3.475, 1.17), (3.475, 0.90), c=RED, txt=t["luz"], off=(0.17, 0.0))
    # PC
    caja(ax, 1.75, 0.38, 0.82, 0.5, t["pc"])
    flecha(ax, (3.08, 0.70), (2.57, 0.63), c=TEAL, txt=t["usb"], off=(0, 0.1))
    pass  # ax.text(0.05, 0.12, t["pie"], ha="left", va="center", fontsize=7.5, color=GREY)
    fig.savefig(OUT / ("fig_esquema_montaje.png" if L == "es" else "fig_esquema_montaje_en.png"), dpi=300, facecolor="white")
    plt.close(fig)
