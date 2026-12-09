"""Traducción de los textos de las figuras al inglés (FIG_LANG=en) en el momento de guardarlas."""
import os
from pathlib import Path
import matplotlib.text as mtext

LANG = os.environ.get("FIG_LANG", "es")
ES_EN = [
    ("Espectro de cada LED alimentado a cuatro corrientes distintas, con el fondo (DARK) ya restado. Los círculos marcan el pico λp.", "Spectrum of each LED driven at four different currents, with the background (DARK) subtracted. Circles mark the peak λp."),
    ("Espectros medidos a las cuatro corrientes (bruto − DARK, sin normalizar)", "Spectra measured at the four currents (raw − DARK, not normalised)"),
    ("Señal / tiempo de integración\n(fracción de escala por s)", "Signal / integration time\n(fraction of full scale per s)"),
    (" · rojo y amarillo 100 ms, verde 400 ms", " · red and yellow 100 ms, green 400 ms"),
    ("Luz / corriente (rel. a 2 mA)", "Light / current (rel. to 2 mA)"),
    ("Eficiencia relativa", "Relative efficiency"),
    ("Relativo al máximo", "Relative to maximum"),
    ("Energía emitida (∫S dλ)", "Emitted energy (∫S dλ)"), ("Luz que percibe el ojo (∫S·V dλ)", "Light seen by the eye (∫S·V dλ)"), ("Relativo al mayor de cada serie", "Relative to the largest in each series"),
    ("A ≈ 20 mA: el rojo emite más energía, pero el amarillo se ve más", "At ≈ 20 mA: the red emits more energy, but the yellow looks brighter"),
    (": comparación entre LED orientativa", ": comparison between LEDs is indicative"),
    ("Firma espectral de los tres LED a ≈ 9 mA (R = 330 Ω)", "Spectral signature of the three LEDs at ≈ 9 mA (R = 330 Ω)"),
    ("LED rojo: al subir la corriente el pico se desplaza al rojo y se ensancha", "Red LED: as the current rises the peak red-shifts and broadens"),
    ("Eficiencia relativa: sube a baja corriente y cae al calentarse la unión", "Relative efficiency: rises at low current, drops as the junction heats up"),
    ("Al subir la corriente: el rojo casi no cambia de color,\nel amarillo y el verde sí", "As the current rises: the red barely changes colour,\nthe yellow and green do"),
    ("El mismo vatio de luz no ilumina igual: depende de dónde caiga en V(λ)", "One watt of light is not equally bright: it depends on where it falls in V(λ)"),
    ("Observador patrón CIE 1931 (2°)", "CIE 1931 standard observer (2°)"),
    ("Esfera integradora → flujo total (lm), espectro, color", "Integrating sphere → total flux (lm), spectrum, colour"),
    ("Goniofotómetro → intensidad (cd) por dirección", "Goniophotometer → intensity (cd) per direction"),
    ("Recubrimiento blanco difuso (BaSO₄ / PTFE)", "Diffuse white coating (BaSO₄ / PTFE)"),
    ("lámpara patrón\n(flujo conocido)", "standard lamp\n(known flux)"),
    ("detector /\nespectrorradiómetro", "detector /\nspectroradiometer"),
    ("pantalla (baffle)", "baffle"), ("LED en ensayo", "LED under test"),
    ("LED en eje\n(gira θ, φ)", "LED on axis\n(rotates θ, φ)"),
    ("fotómetro a distancia d\n(ley inversa del cuadrado)", "photometer at distance d\n(inverse-square law)"),
    ("Esquemas ilustrativos, no a escala.", "Illustrative sketches, not to scale."),
    ("Referencias:", "References:"),
    ("CCS200/M + CCSB1, sin corrección espectral · 5 V + R serie · I medida con multímetro",
     "CCS200/M + CCSB1, no spectral correction · 5 V + series R · I measured with a multimeter"),
    (" · intensidad integrada ±60 nm del pico", " · ±60 nm integration"),
    ("Puntos medidos a ≈ 9 mA (R = 330 Ω)", "Points measured at ≈ 9 mA (R = 330 Ω)"),
    ("Marcador mayor = más corriente (≈ 2, 4,5, 9 y 20 mA). CIE 1931, sin corrección espectral.",
     "Larger marker = more current (≈ 2, 4.5, 9 and 20 mA). CIE 1931, no spectral correction."),
    ("Áreas: espectros medidos de los tres LED (escala arbitraria). lm/W evaluado en λp.",
     "Shaded: measured spectra of the three LEDs (arbitrary scale). lm/W evaluated at λp."),
    ("V(λ) · 683 lm/W\n(ojo adaptado a la luz)", "V(λ) · 683 lm/W\n(light-adapted eye)"),
    ("Δλp respecto a 2 mA (nm)", "Δλp relative to 2 mA (nm)"),
    ("Luz emitida / corriente\n(relativa a 2 mA)", "Emitted light / current\n(relative to 2 mA)"),
    ("Desplazamiento del pico", "Peak shift"), ("Anchura espectral", "Spectral width"),
    ("Longitud de onda (nm)", "Wavelength (nm)"), ("Intensidad normalizada", "Normalised intensity"),
    ("Eficacia luminosa (lm/W)", "Luminous efficacy (lm/W)"), ("Valor triestímulo relativo", "Relative tristimulus value"),
    ("Corriente (mA)", "Current (mA)"), ("Corriente", "Current"),
    ("Amarillo", "Yellow"), ("Rojo", "Red"), ("Verde", "Green"),
    ("sin corrección espectral", "no spectral correction"),
]


def _tr(s):
    for es, en in ES_EN:
        s = s.replace(es, en)
    return s


def guardar(fig, ruta, **kw):
    ruta = Path(ruta)
    if LANG == "en":
        for t in fig.findobj(mtext.Text):
            txt = t.get_text()
            if txt:
                t.set_text(_tr(txt))
        ruta = ruta.with_name(ruta.stem + "_en" + ruta.suffix)
    fig.savefig(ruta, **kw)
