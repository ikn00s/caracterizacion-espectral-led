"""Figuras y tabla de resultados a partir de las medidas reales (CCS200/M + CCSB1, 8/12/2026)."""
import sys, warnings, csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from colour.plotting import plot_chromaticity_diagram_CIE1931

sys.path.insert(0, str(Path(__file__).resolve().parent))
import led_spectral as L
from traduccion_figuras import guardar, LANG
warnings.filterwarnings("ignore")

DATOS = Path(__file__).resolve().parent.parent / "data" / "spf2"
FIG = Path(__file__).resolve().parent.parent / "figures"
FIG.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#1f2328", "#6b7280", "#e5e7eb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})

LEDS = {"R": ("Rojo", "#C0392B", "o", "-"), "Y": ("Amarillo", "#C98A00", "s", "--"), "G": ("Verde", "#2E8B3A", "^", ":")}
RES = ["1k5", "680", "330", "150"]
OHM = {"1k5": 1500, "680": 680, "330": 330, "150": 150}
T_INT = {"R": 0.1, "Y": 0.1, "G": 0.4}  # s
# Corriente medida con el multímetro en serie (mA)
VS = 5.03  # V, tensión de la fuente medida
I_MED = {"R": [2.14, 4.55, 9.36, 19.82], "Y": [2.05, 4.51, 9.11, 19.5], "G": [2.05, 4.55, 9.26, 19.92]}


def rd(f):
    b = open(f, "rb").read()
    return (np.frombuffer(b, "<f4", 3648, 6132).astype(float),
            np.frombuffer(b, "<f4", 3648, 20724).astype(float))


filas, esp = [], {}
for k in LEDS:
    for j, r in enumerate(RES):
        wl, s = rd(DATOS / f"{k}{r}_md.spf2")
        m0 = L.metricas(wl, s, f"{k}{r}")
        # Ventana ±60 nm alrededor del pico: evita que el ruido de las colas sesgue (x, y)
        s = np.where(np.abs(wl - m0.lambda_p_nm) < 60, s, 0.0)
        m = L.metricas(wl, s, f"{k}{r}")
        sm = L.suavizar(wl, s, 1.0)
        band = (wl > m.lambda_p_nm - 60) & (wl < m.lambda_p_nm + 60)
        area = np.trapezoid(s[band], wl[band]) / T_INT[k]
        esp[(k, r)] = (wl, sm)
        filas.append(dict(led=LEDS[k][0], R_ohm=OHM[r], I_mA=I_MED[k][j], t_int_ms=T_INT[k] * 1000,
                          lambda_p_nm=round(m.lambda_p_nm, 2), fwhm_nm=round(m.fwhm_nm, 2),
                          lambda_d_nm=round(m.lambda_d_nm, 1), x=round(m.x, 4), y=round(m.y, 4),
                          pureza=round(m.pureza, 3), Vf_V=round(VS - I_MED[k][j] * 1e-3 * OHM[r], 3), Eph_eV=round(1239.84 / m.lambda_p_nm, 3),
                          intensidad_rel_por_s=area))
for k in LEDS:
    a0 = [f for f in filas if f["led"] == LEDS[k][0]]
    base = a0[0]["intensidad_rel_por_s"] / a0[0]["I_mA"]
    for f in a0:
        f["intensidad_norm"] = round(f["intensidad_rel_por_s"] / a0[0]["intensidad_rel_por_s"], 3)
        f["eficiencia_rel"] = round(f["intensidad_rel_por_s"] / f["I_mA"] / base, 3)
        f["intensidad_rel_por_s"] = round(f["intensidad_rel_por_s"], 4)

DIR_RESULTADOS = Path(__file__).resolve().parent.parent / "results"
DIR_RESULTADOS.mkdir(exist_ok=True)
with open(DIR_RESULTADOS / ("resultados_medidas.csv" if LANG == "es" else "/dev/null"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()), delimiter=";")
    w.writeheader(); w.writerows(filas)

def serie(k, campo):
    return [f[campo] for f in filas if f["led"] == LEDS[k][0]]

NOTA = "CCS200/M + CCSB1, sin corrección espectral · 5 V + R serie · I medida con multímetro"

# F1: espectros normalizados a ~9 mA ---------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for k, (nom, col, mk, ls) in LEDS.items():
    wl, sm = esp[(k, "330")]
    sel = (wl > 530) & (wl < 690)
    ax.plot(wl[sel], sm[sel] / sm[sel].max(), color=col, lw=2)
    f = [x for x in filas if x["led"] == nom and x["R_ohm"] == 330][0]
    ax.annotate(f"{nom}\nλp {f['lambda_p_nm']:.1f} nm\nFWHM {f['fwhm_nm']:.1f} nm",
                (f["lambda_p_nm"], 1.0), xytext={"R": (10, 8), "Y": (12, 8), "G": (-34, 8)}[k], textcoords="offset points",
                ha={"R": "left", "Y": "left", "G": "right"}[k], va="bottom", fontsize=8.5, color=INK)
ax.set_xlim(530, 690); ax.set_ylim(0, 1.45)
ax.set_xlabel("Longitud de onda (nm)"); ax.set_ylabel("Intensidad normalizada")
ax.set_title("Firma espectral de los tres LED a ≈ 9 mA (R = 330 Ω)", loc="left", color=INK, fontsize=11)
ax.text(0, -0.22, NOTA, transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_m1_espectros_normalizados.png", facecolor="white"); plt.close(fig)

# F2: rojo a las cuatro corrientes (rampa secuencial) ------------------------
ramp = ["#F2B8B0", "#E07A6E", "#C0392B", "#7A1F17"]
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for c, r, I in zip(ramp, RES, I_MED["R"]):
    wl, sm = esp[("R", r)]
    sel = (wl > 590) & (wl < 680)
    ax.plot(wl[sel], sm[sel] / sm[sel].max(), color=c, lw=2, label=f"{I:.1f} mA")
ax.legend(title="Corriente", frameon=False, fontsize=8.5, title_fontsize=8.5)
ax.set_xlabel("Longitud de onda (nm)"); ax.set_ylabel("Intensidad normalizada")
ax.set_title("LED rojo: al subir la corriente el pico se desplaza al rojo y se ensancha",
             loc="left", color=INK, fontsize=11)
ax.text(0, -0.22, NOTA, transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_m2_rojo_corrientes.png", facecolor="white"); plt.close(fig)

# F3: λp y FWHM frente a I (dos paneles, un eje cada uno) -------------------
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.8))
for k, (nom, col, mk, ls) in LEDS.items():
    I = serie(k, "I_mA")
    lp = np.array(serie(k, "lambda_p_nm"))
    axs[0].plot(I, lp - lp[0], color=col, marker=mk, ls=ls, lw=2, ms=7, mec="white", mew=1.2, label=nom)
    axs[1].plot(I, serie(k, "fwhm_nm"), color=col, marker=mk, ls=ls, lw=2, ms=7, mec="white", mew=1.2, label=nom)
axs[0].set_ylabel("Δλp respecto a 2 mA (nm)"); axs[1].set_ylabel("FWHM (nm)")
for a in axs:
    a.set_xlabel("Corriente (mA)"); a.set_xlim(0, 22)
axs[0].legend(frameon=False, fontsize=8.5)
axs[0].set_title("Desplazamiento del pico", loc="left", color=INK, fontsize=11)
axs[1].set_title("Anchura espectral", loc="left", color=INK, fontsize=11)
fig.text(0.01, 0.01, NOTA, fontsize=7, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1)); guardar(fig, FIG / "fig_m3_deriva_corriente.png", facecolor="white"); plt.close(fig)

# F4: eficiencia relativa frente a I -----------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for k, (nom, col, mk, ls) in LEDS.items():
    I = serie(k, "I_mA"); e = serie(k, "eficiencia_rel")
    ax.plot(I, e, color=col, marker=mk, ls=ls, lw=2, ms=7, mec="white", mew=1.2)
    ax.annotate(nom, (I[-1], e[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
ax.axhline(1, color=MUTED, lw=0.8)
ax.set_xlim(0, 24); ax.set_xlabel("Corriente (mA)")
ax.set_ylabel("Luz emitida / corriente\n(relativa a 2 mA)")
ax.set_title("Eficiencia relativa: sube a baja corriente y cae al calentarse la unión",
             loc="left", color=INK, fontsize=11)
ax.text(0, -0.22, NOTA + " · intensidad integrada ±60 nm del pico", transform=ax.transAxes, fontsize=7, color=MUTED)
fig.tight_layout(); guardar(fig, FIG / "fig_m4_eficiencia_relativa.png", facecolor="white"); plt.close(fig)

# F5: CIE 1931 -----------------------------------------------------------------
fig, ax = plot_chromaticity_diagram_CIE1931(standalone=False, title=False)
fig.set_size_inches(6.0, 6.0); fig.patch.set_facecolor("white"); ax.set_facecolor("white")
for k, (nom, col, mk, ls) in LEDS.items():
    xs, ys = serie(k, "x"), serie(k, "y")
    f = [x for x in filas if x["led"] == nom and x["R_ohm"] == 330][0]
    ax.plot(f["x"], f["y"], marker=mk, ms=11, mfc=col, mec="white", mew=2, ls="none", zorder=5)
    ax.annotate(f"{nom}\nλd {f['lambda_d_nm']:.0f} nm", (f["x"], f["y"]),
                xytext={"R": (-70, -40), "Y": (14, -10), "G": (14, 4)}[k], textcoords="offset points",
                fontsize=9, color=INK, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
ax.plot(1/3, 1/3, "+", color=INK, ms=9); ax.annotate("E", (1/3, 1/3), xytext=(5, -12), textcoords="offset points", fontsize=8)
ax.set_xlim(-0.05, 0.8); ax.set_ylim(-0.05, 0.9)
ax.set_xlabel("x", color=INK); ax.set_ylabel("y", color=INK); ax.set_title("")
ax.text(0.0, -0.11, "Puntos medidos a ≈ 9 mA (R = 330 Ω) · " + NOTA.split(" · ")[0], transform=ax.transAxes, fontsize=7, color=MUTED)
guardar(fig, FIG / "fig_m5_cie1931.png", facecolor="white", bbox_inches="tight"); plt.close(fig)

for f in filas:
    print(f)
