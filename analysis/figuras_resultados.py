"""Figuras de la versión 2: espectros absolutos por LED, deriva con la corriente y señal radiométrica frente a fotométrica."""
import sys, csv, warnings
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import colour

sys.path.insert(0, str(Path(__file__).resolve().parent))
import led_spectral as L
from traduccion_figuras import guardar, LANG
warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos" / "medidos" / "spf2"
FIG = RAIZ / "figuras" / "medidas"
CSV = FIG / "resultados_medidas.csv"
if not DATOS.exists():          # estructura del repositorio
    DATOS, FIG, CSV = RAIZ / "data" / "spf2", RAIZ / "figures", RAIZ / "results" / "resultados_medidas.csv"

INK, MUTED, GRID = "#1f2328", "#6b7280", "#e5e7eb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
LEDS = {"R": ("Rojo", "#C0392B", "o", "-", ["#F2B8B0", "#E07A6E", "#C0392B", "#7A1F17"]),
        "Y": ("Amarillo", "#C98A00", "s", "--", ["#F3DCA0", "#E2B54A", "#C98A00", "#7A5400"]),
        "G": ("Verde", "#2E8B3A", "^", ":", ["#BFE3C2", "#7CC283", "#2E8B3A", "#18531F"])}
RES = ["1k5", "680", "330", "150"]
T_INT = {"R": 0.1, "Y": 0.1, "G": 0.4}
filas = list(csv.DictReader(open(CSV), delimiter=";"))
cmfs = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
NOTA = "CCS200/M + CCSB1, sin corrección espectral · 5 V + R serie · I medida con multímetro"


def rd(f):
    b = open(f, "rb").read()
    return (np.frombuffer(b, "<f4", 3648, 6132).astype(float),
            np.frombuffer(b, "<f4", 3648, 20724).astype(float))


def serie(k, campo):
    return [float(f[campo]) for f in filas if f["led"] == LEDS[k][0]]


# 1) Espectros sin normalizar, un panel por LED ---------------------------------
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.6), sharey=True)
ventanas = {"R": (595, 670), "Y": (550, 625), "G": (535, 610)}
for ax, (k, (nom, col, mk, ls, ramp)) in zip(axs, LEDS.items()):
    Is = serie(k, "I_mA")
    picos = []
    lps = serie(k, "lambda_p_nm")
    for c, r, I, lp in zip(ramp, RES, Is, lps):
        wl, s = rd(DATOS / f"{k}{r}_md.spf2")
        sm = L.suavizar(wl, s, 1.0) / T_INT[k]
        sel = (wl > ventanas[k][0]) & (wl < ventanas[k][1])
        ax.plot(wl[sel], sm[sel], color=c, lw=1.8, label=f"{I:.1f} mA")
        picos.append((lp, float(np.interp(lp, wl, sm))))
    px, py = zip(*picos)
    ax.plot(px, py, ls="--", lw=1.2, color=INK, zorder=4)
    ax.plot(px, py, "o", ms=5, mfc="white", mec=INK, mew=1.3, zorder=5)
    ax.annotate(f"λp: {px[0]:.1f} → {px[-1]:.1f} nm", (px[-1], py[-1]), xytext=(8, -2), textcoords="offset points",
                fontsize=8.5, color=INK, va="center")
    ax.set_xlim(*ventanas[k]); ax.set_title(nom, loc="left", color=INK, fontsize=11)
    ax.set_xlabel("Longitud de onda (nm)")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
axs[0].set_ylabel("Señal / tiempo de integración\n(fracción de escala por s)")
fig.suptitle("Espectro de cada LED alimentado a cuatro corrientes distintas, con el fondo (DARK) ya restado. Los círculos marcan el pico λp.", x=0.01, ha="left", color=INK, fontsize=11.5)
fig.text(0.01, 0.01, NOTA + " · rojo y amarillo 100 ms, verde 400 ms", fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.95)); guardar(fig, FIG / "fig_m7_espectros_absolutos.png", facecolor="white"); plt.close(fig)

# 2) Deriva con la corriente: Δλp, FWHM y eficiencia relativa --------------------
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4))
for k, (nom, col, mk, ls, ramp) in LEDS.items():
    I = serie(k, "I_mA"); lp = np.array(serie(k, "lambda_p_nm"))
    kw = dict(color=col, marker=mk, ls=ls, lw=2, ms=6.5, mec="white", mew=1.1, label=nom)
    axs[0].plot(I, lp - lp[0], **kw)
    axs[1].plot(I, serie(k, "fwhm_nm"), **kw)
    axs[2].plot(I, serie(k, "eficiencia_rel"), **kw)
axs[2].axhline(1, color=MUTED, lw=0.8)
for a, t, yl in zip(axs, ("Desplazamiento del pico", "Anchura espectral", "Eficiencia relativa"),
                    ("Δλp respecto a 2 mA (nm)", "FWHM (nm)", "Luz / corriente (rel. a 2 mA)")):
    a.set_title(t, loc="left", color=INK, fontsize=11); a.set_ylabel(yl); a.set_xlabel("Corriente (mA)"); a.set_xlim(0, 22)
axs[0].legend(frameon=False, fontsize=8.5)
fig.text(0.01, 0.01, NOTA, fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); guardar(fig, FIG / "fig_m8_deriva_corriente.png", facecolor="white"); plt.close(fig)

# 3) Señal radiométrica frente a ponderada con V(λ) a ≈ 20 mA ---------------------
rad, lum = {}, {}
for k in LEDS:
    wl, s = rd(DATOS / f"{k}150_md.spf2"); s = s / T_INT[k]
    m = np.abs(wl - wl[np.argmax(L.suavizar(wl, s, 1.0))]) < 60
    rad[k] = np.trapezoid(s[m], wl[m])
    lum[k] = np.trapezoid((s * np.interp(wl, cmfs.wavelengths, cmfs.values[:, 1]))[m], wl[m])
r0, l0 = max(rad.values()), max(lum.values())
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = np.arange(3); wbar = 0.36
for i, k in enumerate(LEDS):
    nom, col = LEDS[k][0], LEDS[k][1]
    ax.bar(i - wbar / 2 - 0.01, rad[k] / r0, wbar, color=col, alpha=0.45, edgecolor="white", linewidth=2)
    ax.bar(i + wbar / 2 + 0.01, lum[k] / l0, wbar, color=col, edgecolor="white", linewidth=2)
    ax.text(i - wbar / 2 - 0.01, rad[k] / r0 + 0.02, f"{rad[k] / r0:.2f}", ha="center", fontsize=8.5, color=INK)
    ax.text(i + wbar / 2 + 0.01, lum[k] / l0 + 0.02, f"{lum[k] / l0:.2f}", ha="center", fontsize=8.5, color=INK)
ax.set_xticks(x, [({"Rojo": "Red", "Amarillo": "Yellow", "Verde": "Green"}[LEDS[k][0]] if LANG == "en" else LEDS[k][0]) for k in LEDS]); ax.set_ylim(0, 1.32); ax.grid(axis="x", visible=False)
ax.set_ylabel("Relativo al mayor de cada serie")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(fc="#9aa0a6", alpha=0.45, label="Energía emitida (∫S dλ)"), Patch(fc="#4b5563", label="Luz que percibe el ojo (∫S·V dλ)")],
          frameon=False, fontsize=8.5, loc="upper right")
ax.set_title("A ≈ 20 mA: el rojo emite más energía, pero el amarillo se ve más", loc="left", color=INK, fontsize=11)
ax.text(0, -0.17, NOTA.split(" · ")[0] + ": comparación entre LED orientativa", transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_m9_radiometrica_fotometrica.png", facecolor="white"); plt.close(fig)
print({k: (round(rad[k] / r0, 2), round(lum[k] / l0, 2)) for k in LEDS})
