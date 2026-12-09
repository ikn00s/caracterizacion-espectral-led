"""
led_spectral.py — Procesado de signaturas espectrales de LED medidas con un
espectrómetro CCD Thorlabs CCS200/M (200–1000 nm) + corrector de coseno CCSB1.

Proyecto: Señalización LED — fundamentos, caracterización y montaje experimental
Asignatura: Dispositivos Electrónicos y Fotónicos (68461), Máster en Microelectrónica (UV)

Cadena de procesado
-------------------
1. Lectura de los ficheros exportados por el software del CCS (ThorSpectra / OSA).
2. Resta de corriente de oscuridad (espectro "dark" con la fuente tapada).
3. Normalización por tiempo de integración (cuentas/s).
4. Corrección de respuesta espectral RELATIVA del sistema (fibra + difusor +
   red + CCD) usando la fuente halógena estabilizada SLS201L como radiador
   cuasi-Planckiano a T = 2796 K (dato del fabricante, ±15 K):

        R(λ) = S_halógeno(λ) / B_λ(λ, 2796 K)
        S_LED,corr(λ) = S_LED(λ) / R(λ)

   Sin esfera integradora ni calibración absoluta, el resultado es la
   distribución espectral RELATIVA (forma), no W/m²·nm. Es suficiente para
   λp, λd, FWHM, centroide, pureza, (x, y) y eficacia luminosa de la radiación.
5. Métricas: λp, FWHM, λ centroide, (x, y) CIE 1931 2°, (u', v'),
   λd y pureza de excitación (punto blanco: equienergético E), y
   K = 683·∫S·V dλ / ∫S dλ  [lm/W óptico].

Dependencias: numpy, scipy, matplotlib, colour-science (pip install colour-science)
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np

try:
    import colour
except ImportError as e:  # pragma: no cover
    raise ImportError("Instala colour-science:  pip install colour-science") from e

H = 6.62607015e-34
C = 2.99792458e8
KB = 1.380649e-23
T_SLS201L = 2796.0  # K, temperatura de color nominal de la SLS201L (Thorlabs)

CMFS = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
V_LAMBDA = colour.SDS_LEFS["CIE 1924 Photopic Standard Observer"]
_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")
XY_E = np.array([1 / 3, 1 / 3])  # punto equienergético
# CMFs interpoladas a 0.1 nm para que λd no quede cuantizada a 1 nm
CMFS_FINA = CMFS.copy().interpolate(colour.SpectralShape(360, 830, 0.1))


# ---------------------------------------------------------------------------
# Lectura de ficheros
# ---------------------------------------------------------------------------
def leer_espectro(ruta: str | Path) -> tuple[np.ndarray, np.ndarray]:
    """Lee un espectro de 2 columnas (λ [nm], intensidad).

    Tolera cabeceras de texto, separador ',', ';' o tabulador y coma decimal
    (exportaciones en configuración regional española). Devuelve arrays
    ordenados por longitud de onda.
    """
    texto = Path(ruta).read_text(encoding="utf-8", errors="ignore")
    wl, val = [], []
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or linea[0].isalpha() or linea.startswith("#"):
            continue
        # Si usa ';' o tab como separador, la coma es decimal
        if ";" in linea or "\t" in linea:
            partes = re.split(r"[;\t]+", linea.replace(",", "."))
        else:
            partes = re.split(r"[,\s]+", linea)
        try:
            nums = [float(p) for p in partes if p != ""]
        except ValueError:
            continue
        if len(nums) >= 2:
            wl.append(nums[0])
            val.append(nums[1])
    if not wl:
        raise ValueError(f"No se han encontrado datos numéricos en {ruta}")
    wl, val = np.asarray(wl), np.asarray(val)
    orden = np.argsort(wl)
    return wl[orden], val[orden]


# ---------------------------------------------------------------------------
# Física y corrección
# ---------------------------------------------------------------------------
def planck(wl_nm: np.ndarray, T: float) -> np.ndarray:
    """Radiancia espectral de cuerpo negro B_λ (unidades arbitrarias consistentes)."""
    lam = wl_nm * 1e-9
    return (2 * H * C**2 / lam**5) / np.expm1(H * C / (lam * KB * T))


def respuesta_relativa(wl, halogeno, dark_halogeno=None, T=T_SLS201L,
                       rango=(380.0, 950.0), suavizado_nm=5.0):
    """Respuesta espectral relativa R(λ) del sistema a partir de la halógena.

    Se normaliza a 1 en su máximo y se anula fuera de `rango` (por debajo de
    ~380 nm la SLS201L apenas emite y la corrección no es fiable; el propio
    fabricante no corrige amplitud por debajo de 380 nm).
    """
    s = halogeno - (dark_halogeno if dark_halogeno is not None else 0.0)
    s = suavizar(wl, s, suavizado_nm)
    r = s / planck(wl, T)
    r[(wl < rango[0]) | (wl > rango[1])] = np.nan
    return r / np.nanmax(r)


def suavizar(wl, y, ancho_nm=5.0):
    """Media móvil de ancho aproximado `ancho_nm` (≈ 4 px/nm en el CCS200/M)."""
    paso = np.median(np.diff(wl))
    n = max(1, int(round(ancho_nm / paso)))
    if n <= 1:
        return y
    k = np.ones(n) / n
    return np.convolve(y, k, mode="same")


def corregir(wl, senal, dark, t_int_s=1.0, R=None, umbral_R=0.05):
    """Resta dark, normaliza por tiempo de integración y aplica R(λ)."""
    s = (senal - dark) / t_int_s
    if R is not None:
        Rm = np.where((R > umbral_R) & np.isfinite(R), R, np.nan)
        s = s / Rm
    s = np.nan_to_num(s, nan=0.0)
    s[s < 0] = 0.0
    return s


# ---------------------------------------------------------------------------
# Métricas
# ---------------------------------------------------------------------------
@dataclass
class Metricas:
    nombre: str
    lambda_p_nm: float
    fwhm_nm: float
    lambda_centroide_nm: float
    x: float
    y: float
    u_prima: float
    v_prima: float
    lambda_d_nm: float
    pureza: float
    K_lm_W: float

    def como_dict(self):
        return asdict(self)


def pico_y_fwhm(wl, s):
    """λ de pico (ajuste parabólico de 3 puntos) y FWHM (interpolación lineal)."""
    i = int(np.argmax(s))
    if 0 < i < len(s) - 1:
        y0, y1, y2 = s[i - 1], s[i], s[i + 1]
        den = y0 - 2 * y1 + y2
        delta = 0.5 * (y0 - y2) / den if den != 0 else 0.0
        paso = wl[i + 1] - wl[i]
        lp = wl[i] + delta * paso
    else:
        lp = wl[i]
    mitad = s[i] / 2
    izq = np.where(s[:i] < mitad)[0]
    der = np.where(s[i:] < mitad)[0]
    if len(izq) == 0 or len(der) == 0:
        return lp, np.nan
    a = izq[-1]
    b = i + der[0]
    wl_izq = np.interp(mitad, [s[a], s[a + 1]], [wl[a], wl[a + 1]])
    wl_der = np.interp(mitad, [s[b], s[b - 1]], [wl[b], wl[b - 1]])
    return lp, wl_der - wl_izq


def a_sd(wl, s, nombre="LED"):
    """Remuestrea a 360–780 nm cada 1 nm como SpectralDistribution de colour."""
    grid = np.arange(360, 781, 1.0)
    vals = np.interp(grid, wl, s, left=0.0, right=0.0)
    return colour.SpectralDistribution(dict(zip(grid, vals)), name=nombre)


def metricas(wl, s, nombre="LED") -> Metricas:
    # Suavizado de ~1 nm (por debajo de la resolución de 2 nm) para que el
    # ajuste del pico no dependa del ruido de un píxel
    lp, fwhm = pico_y_fwhm(wl, suavizar(wl, s, 1.0))
    mask = (wl >= 360) & (wl <= 830)
    centroide = _trapz(wl[mask] * s[mask], wl[mask]) / _trapz(s[mask], wl[mask])

    sd = a_sd(wl, s, nombre)
    XYZ = colour.sd_to_XYZ(sd, cmfs=CMFS, method="Integration")
    xy = colour.XYZ_to_xy(XYZ)
    uv = colour.xy_to_Luv_uv(xy)
    wl_d, xy_borde, _ = colour.dominant_wavelength(xy, XY_E, CMFS_FINA)
    # Pureza de excitación: distancia (E→muestra) / (E→locus)
    pureza = min(1.0, np.linalg.norm(xy - XY_E) / np.linalg.norm(np.asarray(xy_borde) - XY_E))

    grid = np.arange(360, 781, 1.0)
    S = np.interp(grid, wl, s, left=0.0, right=0.0)
    V = V_LAMBDA.copy().align(colour.SpectralShape(360, 780, 1)).values
    K = 683.0 * _trapz(S * V, grid) / _trapz(S, grid)

    return Metricas(nombre, float(lp), float(fwhm), float(centroide),
                    float(xy[0]), float(xy[1]), float(uv[0]), float(uv[1]),
                    float(wl_d), float(pureza), float(K))


def temperatura_union(lp_frio, lp_caliente, coef_nm_K, T_ref_C=25.0):
    """Estimación de Tj por desplazamiento del pico: Tj ≈ T_ref + Δλp / (dλp/dT).

    El coeficiente dλp/dT debe calibrarse (p. ej. en placa calefactora con
    pulsos cortos) o tomarse de la hoja de datos del LED.
    """
    return T_ref_C + (lp_caliente - lp_frio) / coef_nm_K


# ---------------------------------------------------------------------------
# Datos SIMULADOS para probar la cadena sin hardware
# ---------------------------------------------------------------------------
def _respuesta_ccd_modelo(wl):
    """Respuesta relativa ficticia (CCD Si × red × fibra) SOLO para simulación."""
    r = np.exp(-0.5 * ((wl - 600) / 170) ** 2) * (1 - np.exp(-(wl - 190) / 60))
    return np.clip(r, 0, None)


def led_modelo(wl, lp, anchura):
    """Modelo de LED de Ohno (2005): gaussiana con hombro, típico de LED reales."""
    g = np.exp(-((wl - lp) / anchura) ** 2)
    return (g + 2 * g**5) / 3


def generar_dataset_simulado(destino: str | Path, semilla=1):
    """Escribe CSV simulados (dark, halógena y LEDs) con ruido y respuesta CCD.

    ¡SON DATOS SIMULADOS! Sirven para depurar el notebook antes de medir.
    """
    rng = np.random.default_rng(semilla)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    wl = np.linspace(200, 1000, 3648)  # 3648 píxeles como el CCS200/M
    R = _respuesta_ccd_modelo(wl)
    dark = 0.004 + 0.0005 * rng.standard_normal(wl.size)

    def guarda(nombre, y):
        cab = ("# DATOS SIMULADOS — proyecto Señalización LED (no son medidas)\n"
               "Wavelength [nm], Intensity [a.u.]\n")
        np.savetxt(destino / nombre, np.column_stack([wl, y]), delimiter=",",
                   header=cab.strip("# \n"), comments="# ", fmt="%.4f")

    guarda("dark.csv", dark)
    halo = planck(wl, T_SLS201L)
    halo = 0.8 * halo / halo[(wl > 380) & (wl < 950)].max() * R
    guarda("halogeno_SLS201L.csv", halo + dark + 0.002 * rng.standard_normal(wl.size))

    leds = {
        "led_rojo.csv": (632, 17),
        "led_ambar.csv": (592, 15),
        "led_verde_trafico.csv": (503, 30),
        "led_verde_535.csv": (532, 33),
    }
    for nombre, (lp, fw) in leds.items():
        y = 0.7 * led_modelo(wl, lp, fw) * R / R[np.argmin(abs(wl - lp))]
        guarda(nombre, y + dark + 0.003 * rng.standard_normal(wl.size))

    # Serie térmica del LED rojo: deriva ~+0.13 nm/K y caída de flujo
    for i, T in enumerate([25, 45, 65, 85]):
        lp = 632 + 0.13 * (T - 25)
        amp = 0.7 * (1 - 0.009 * (T - 25))
        y = amp * led_modelo(wl, lp, 17 + 0.04 * (T - 25)) * R / R[np.argmin(abs(wl - 632))]
        guarda(f"led_rojo_T{T}C.csv", y + dark + 0.003 * rng.standard_normal(wl.size))
    # Filtros de color en el portafiltros de la SLS201L (montaje C)
    guarda("tau_vacio.csv", halo + dark + 0.002 * rng.standard_normal(wl.size))
    filtros = {
        "tau_rojo.csv": 0.85 / (1 + np.exp(-(wl - 610) / 8)),
        "tau_ambar.csv": 0.80 / (1 + np.exp(-(wl - 565) / 7)),
        "tau_verde.csv": 0.60 * np.exp(-0.5 * ((wl - 515) / 22) ** 2) + 0.55 / (1 + np.exp(-(wl - 720) / 15)),
    }
    for nombre, tau in filtros.items():
        guarda(nombre, halo * tau + dark + 0.002 * rng.standard_normal(wl.size))

    # Serie de corriente del LED rojo (autocalentamiento: ~0,13 nm/K, R_th ≈ 240 K/W)
    for I_mA, Vf in [(5, 1.85), (10, 1.9), (20, 1.95), (38, 2.1)]:
        dT = 240 * (I_mA / 1000) * Vf
        lp = 632 + 0.13 * dT
        y = (I_mA / 20) * 0.6 * led_modelo(wl, lp, 17) * R / R[np.argmin(abs(wl - 632))]
        guarda(f"led_rojo_I{I_mA:02d}mA.csv", y + dark + 0.003 * rng.standard_normal(wl.size))
    return destino


def eficiencia_filtro(wl, tau, T=T_SLS201L, rango=(380.0, 780.0)):
    """Fracción de la potencia visible (radiométrica) y de la luminosa de un
    cuerpo negro a T que atraviesa un filtro de transmitancia tau(λ).
    Modela el semáforo incandescente: lámpara + filtro de color."""
    m = (wl >= rango[0]) & (wl <= rango[1]) & np.isfinite(tau)
    B = planck(wl[m], T)
    V = np.interp(wl[m], V_LAMBDA.wavelengths, V_LAMBDA.values)
    t = np.clip(tau[m], 0, 1)
    return float(_trapz(B * t, wl[m]) / _trapz(B, wl[m])), float(_trapz(B * t * V, wl[m]) / _trapz(B * V, wl[m]))


# ---------------------------------------------------------------------------
# Transmitancia / reflectancia de materiales (lente, difusor, visera)
# ---------------------------------------------------------------------------
def cociente_referencia(muestra, referencia, dark, suavizado_nm=None, wl=None):
    """τ(λ) o ρ(λ) = (S_muestra − dark) / (S_referencia − dark).

    - Transmitancia: referencia = haz de la SLS201L sin muestra; muestra = con
      la lente/difusor interpuesto (misma geometría).
    - Reflectancia: sonda RP29 + soporte RPS-SMA; referencia = Spectralon
      (ρ ≈ 0.99), muestra = superficie (visera, carcasa, reflector).
      Resultado relativo al Spectralon (multiplicar por su ρ(λ) certificada
      si se dispone de ella).
    """
    num = muestra - dark
    den = referencia - dark
    if suavizado_nm and wl is not None:
        num, den = suavizar(wl, num, suavizado_nm), suavizar(wl, den, suavizado_nm)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(den > 0.02 * np.nanmax(den), num / den, np.nan)
    return r
