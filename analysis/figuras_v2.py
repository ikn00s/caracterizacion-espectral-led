"""Figuras de fundamentos, trayectorias CIE con la corriente, esquema de laboratorio y fotogramas del vídeo."""
import sys, csv, subprocess, warnings
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Arc, Wedge
import colour

sys.path.insert(0, str(Path(__file__).resolve().parent))
import led_spectral as L
from traduccion_figuras import guardar, LANG
warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "figures"
FIG.mkdir(parents=True, exist_ok=True)
DATOS = Path(__file__).resolve().parent.parent / "data" / "spf2"
VIDEO = Path(__file__).resolve().parent.parent / "video" / "original.mp4"

INK, MUTED, GRID, NAVY = "#1f2328", "#6b7280", "#e5e7eb", "#002B51"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
LEDS = {"R": ("Rojo", "#C0392B", "o"), "Y": ("Amarillo", "#C98A00", "s"), "G": ("Verde", "#2E8B3A", "^")}
RES = ["1k5", "680", "330", "150"]

filas = list(csv.DictReader(open(RAIZ / "results" / "resultados_medidas.csv"), delimiter=";"))


def rd(f):
    b = open(f, "rb").read()
    return (np.frombuffer(b, "<f4", 3648, 6132).astype(float),
            np.frombuffer(b, "<f4", 3648, 20724).astype(float))


cmfs = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
wl_c = cmfs.wavelengths
xb, yb, zb = cmfs.values[:, 0], cmfs.values[:, 1], cmfs.values[:, 2]

# 1) V(λ) con los tres LED ------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 3.9))
sel = (wl_c >= 380) & (wl_c <= 780)
ax.plot(wl_c[sel], 683 * yb[sel], color=INK, lw=2)
ax.annotate("V(λ) · 683 lm/W\n(ojo adaptado a la luz)", (555, 683), xytext=(440, 600), fontsize=9, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
for k, (nom, col, mk) in LEDS.items():
    wl, s = rd(DATOS / f"{k}330_md.spf2")
    sm = L.suavizar(wl, s, 1.0)
    m = (wl > 520) & (wl < 700)
    ax.fill_between(wl[m], 0, 683 * 0.62 * sm[m] / sm[m].max(), color=col, alpha=0.35, lw=0)
    f = [x for x in filas if x["led"] == nom and x["R_ohm"] == "330"][0]
    lp = float(f["lambda_p_nm"])
    Kv = 683 * np.interp(lp, wl_c, yb)
    ax.annotate(f"{nom}\n{lp:.0f} nm\n≈ {Kv:.0f} lm/W", (lp, 683 * 0.62), xytext={"R": (14, 6), "Y": (8, 58), "G": (-10, 6)}[k],
                textcoords="offset points", ha={"R": "left", "Y": "left", "G": "right"}[k], va="bottom", fontsize=8.5, color=INK)
ax.set_xlim(380, 780); ax.set_ylim(0, 760)
ax.set_xlabel("Longitud de onda (nm)"); ax.set_ylabel("Eficacia luminosa (lm/W)")
ax.set_title("El mismo vatio de luz no ilumina igual: depende de dónde caiga en V(λ)", loc="left", color=INK, fontsize=11)
ax.text(0, -0.22, "Áreas: espectros medidos de los tres LED (escala arbitraria). lm/W evaluado en λp.",
        transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_f1_V_lambda.png", facecolor="white"); plt.close(fig)

# 2) Funciones de igualación x̄ȳz̄ ----------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for v, lab, col, ls in ((xb, "x̄(λ)", "#B03A2E", "-"), (yb, "ȳ(λ) = V(λ)", "#2E7D32", "--"), (zb, "z̄(λ)", "#1F5FA8", ":")):
    ax.plot(wl_c[sel], v[sel], color=col, lw=2, ls=ls)
    i = np.argmax(v[sel]); ax.annotate(lab, (wl_c[sel][i], v[sel][i]), xytext=(-40, 8) if "V(" in lab else (6, 4), textcoords="offset points", fontsize=9, color=INK)
ax.set_xlim(380, 780); ax.set_ylim(0, 1.95)
ax.set_xlabel("Longitud de onda (nm)"); ax.set_ylabel("Valor triestímulo relativo")
ax.set_title("Observador patrón CIE 1931 (2°)", loc="left", color=INK, fontsize=11)
fig.tight_layout(); guardar(fig, FIG / "fig_f2_cmf.png", facecolor="white"); plt.close(fig)

# 3) Trayectorias en el CIE con la corriente ------------------------------------
xy_locus = colour.XYZ_to_xy(cmfs.values)
fig, ax = plt.subplots(figsize=(6.4, 5.2))
ax.plot(xy_locus[:, 0], xy_locus[:, 1], color=INK, lw=1.4)
for lam in range(560, 641, 10):
    i = np.argmin(abs(wl_c - lam)); px, py = xy_locus[i]
    ax.plot(px, py, "o", ms=3, color=INK)
    ax.annotate(f"{lam}", (px, py), xytext=(6, 4), textcoords="offset points", fontsize=8, color=MUTED)
for k, (nom, col, mk) in LEDS.items():
    ff = [x for x in filas if x["led"] == nom]
    xs = np.array([float(f["x"]) for f in ff]); ys = np.array([float(f["y"]) for f in ff])
    Is = [float(f["I_mA"]) for f in ff]
    ax.plot(xs, ys, color=col, lw=1.6, zorder=3)
    for j, (x_, y_) in enumerate(zip(xs, ys)):
        ax.plot(x_, y_, marker=mk, ms=5 + 2.2 * j, mfc=col, mec="white", mew=1.2, ls="none", zorder=4)
    d = np.hypot(xs[-1] - xs[0], ys[-1] - ys[0])
    off = {"R": (-120, -30), "Y": (-120, -26), "G": (-125, -24)}[k]
    ax.annotate(f"{nom}: Δ(x, y) = {d:.3f}\n{Is[0]:.0f} → {Is[-1]:.0f} mA", (xs[0], ys[0]), xytext=off,
                textcoords="offset points", fontsize=8.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=GRID))
ax.set_xlim(0.40, 0.74); ax.set_ylim(0.26, 0.60); ax.set_aspect("equal")
ax.set_xlabel("x"); ax.set_ylabel("y")
ax.set_title("Al subir la corriente: el rojo casi no cambia de color,\nel amarillo y el verde sí", loc="left", color=INK, fontsize=11)
ax.text(0, -0.13, "Marcador mayor = más corriente (≈ 2, 4,5, 9 y 20 mA). CIE 1931, sin corrección espectral.",
        transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_m6_trayectorias_cie.png", facecolor="white"); plt.close(fig)

# 4) Esquema de laboratorio: esfera integradora + goniofotómetro -----------------
fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.0))
for a in axs:
    a.set_aspect("equal"); a.axis("off")
a = axs[0]
a.add_patch(Circle((0, 0), 1.0, fc="#F4F6F9", ec=NAVY, lw=2.5))
a.add_patch(Circle((0, 0), 0.93, fc="none", ec="#C9D3DF", lw=1, ls="--"))
a.add_patch(Rectangle((-0.06, -1.06), 0.12, 0.16, fc="#C0392B", ec="none"))  # LED en puerto inferior
a.annotate("LED en ensayo", (0, -1.05), xytext=(0, -1.38), ha="center", fontsize=9, color=INK)
a.add_patch(Rectangle((0.15, -0.55), 0.05, 0.42, fc=MUTED, ec="none"))  # pantalla
a.annotate("pantalla (baffle)", (0.2, -0.35), xytext=(0.5, -0.75), fontsize=8.5, color=INK,
           arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
a.add_patch(Rectangle((0.98, -0.05), 0.22, 0.1, fc=NAVY, ec="none"))
a.annotate("detector /\nespectrorradiómetro", (1.2, 0), xytext=(1.28, 0.25), fontsize=8.5, color=INK)
a.add_patch(Rectangle((-1.2, -0.05), 0.22, 0.1, fc="#C98A00", ec="none"))
a.annotate("lámpara patrón\n(flujo conocido)", (-1.2, 0), xytext=(-1.95, 0.25), fontsize=8.5, color=INK)
for ang in (40, 100, 150):
    t = np.radians(ang)
    a.add_patch(FancyArrowPatch((0, -0.85), (0.9 * np.cos(t), 0.9 * np.sin(t)), arrowstyle="->", color="#C0392B", lw=0.9, alpha=0.7))
a.text(-0.95, 1.12, "Recubrimiento blanco difuso (BaSO₄ / PTFE)", fontsize=8.5, color=MUTED)
a.set_xlim(-2.0, 2.1); a.set_ylim(-1.5, 1.35)
a.set_title("Esfera integradora → flujo total (lm), espectro, color", fontsize=10.5, color=INK, loc="left")
b = axs[1]
b.add_patch(Wedge((0, 0), 1.0, 0, 180, width=0.02, fc=MUTED, ec="none"))
b.add_patch(Rectangle((-0.07, -0.07), 0.14, 0.14, fc="#C0392B", ec="none"))
b.annotate("LED en eje\n(gira θ, φ)", (0, -0.07), xytext=(0, -0.45), ha="center", fontsize=9, color=INK)
for ang, lab in ((90, "0°"), (45, "45°"), (135, "−45°")):
    t = np.radians(ang)
    b.add_patch(FancyArrowPatch((0, 0), (0.95 * np.cos(t), 0.95 * np.sin(t)), arrowstyle="->", color="#C0392B", lw=1, alpha=0.6))
    b.text(1.08 * np.cos(t), 1.08 * np.sin(t), lab, ha="center", va="center", fontsize=8.5, color=MUTED)
b.add_patch(Rectangle((1.22, 0.75), 0.18, 0.1, fc=NAVY, ec="none"))
b.annotate("fotómetro a distancia d\n(ley inversa del cuadrado)", (1.3, 0.75), xytext=(0.55, 1.15), fontsize=8.5, color=INK)
b.set_xlim(-1.4, 2.0); b.set_ylim(-0.7, 1.45)
b.set_title("Goniofotómetro → intensidad (cd) por dirección", fontsize=10.5, color=INK, loc="left")
fig.text(0.01, 0.01, "Esquemas ilustrativos, no a escala. Referencias: CIE 127:2007, CIE S 025, IES LM-79.", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); guardar(fig, FIG / "fig_f3_laboratorio.png", facecolor="white"); plt.close(fig)

# 5) Fotogramas del vídeo ---------------------------------------------------------
FOTOGRAMAS = ((5, "montaje_general"), (16, "montaje_detalle"), (50, "pantalla_bruto"), (60, "pantalla_dark"), (78.5, "pantalla_resta"))
for t, nom in (FOTOGRAMAS if VIDEO.exists() and LANG == "es" else ()):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(VIDEO), "-frames:v", "1",
                    "-vf", "scale=1280:-1", "-q:v", "3", str(FIG / f"foto_{nom}.jpg")], check=True)
print("ok")
