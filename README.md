# Spectral and colorimetric characterisation of LEDs

🇪🇸 [Versión en castellano](README.es.md)

How an LED is characterised (radiometry, photometry, colour spaces, integrating sphere, goniophotometer) and a **practical example with the available instrumentation**: three 5 mm LEDs (red, yellow and green) without datasheets, measured with a **Thorlabs CCS200/M** spectrometer and a **CCSB1 cosine corrector**, from the raw spectrum to the material, the CIE 1931 colour coordinates and their drift with current.

The repository includes the measured spectra (ThorSpectra `.spf2` files), the processing notebook, the figures, the video of the measurement and the presentation and report (in Spanish and English).

## Documentation

| Document | Spanish | English |
|---|---|---|
| Presentation (15 slides) | [Presentacion_Caracterizacion_LED_ES.pdf](docs/Presentacion_Caracterizacion_LED_ES.pdf) | [Presentation_LED_Characterisation_EN.pdf](docs/Presentation_LED_Characterisation_EN.pdf) |
| Report (3 pages) | [Memoria_Caracterizacion_LED_ES.pdf](docs/Memoria_Caracterizacion_LED_ES.pdf) | [Report_LED_Characterisation_EN.pdf](docs/Report_LED_Characterisation_EN.pdf) |
| Video of the measurement (88 s, Spanish captions) | [Caracterizacion_espectral_LED_Sanchis.mp4](video/Caracterizacion_espectral_LED_Sanchis.mp4) | — |

## Structure

```
data/spf2/   {R,Y,G}{1k5,680,330,150}_{dark,raw,md}.spf2   ThorSpectra spectra (md = raw − DARK)
analysis/    procesado_medidas_reales.ipynb                 Processing notebook (reading, quality check, metrics, figures)
             led_spectral.py                                Spectral and colorimetric metrics (λp, FWHM, x, y, λd, purity)
             figuras_medidas.py                             Results table and measurement figures
             figuras_teoria.py, figuras_resultados.py       Theory figures (V(λ), CMF, CIE, laboratory) and results figures
             fig_esquema_montaje.py, fig_informe_cie_fot.py Set-up diagram and combined report figure
             traduccion_figuras.py                          English versions of the figures (FIG_LANG=en)
results/     resultados_medidas.csv                         Metrics for every LED and current
figures/     *.png (Spanish), *_en.png (English), set-up photos
docs/        PDF presentation and report
video/       Edited video of the measurement
```

File, variable and column names are in Spanish (`resultados_medidas.csv`, `lambda_p_nm`, `eficiencia_rel`).

## Set-up and method

- **Spectrometer:** Thorlabs CCS200/M (200–1000 nm) with the CCSB1 cosine corrector screwed onto the input (no fibre), controlled with ThorSpectra. It gives the relative spectral distribution, without absolute radiometric calibration. Status LED covered; set-up enclosed in a black box covered with a towel.
- **Drive:** 5 V from a Long Wei TPR3005-2D power supply with 1 % series resistors (1.5 kΩ, 680 Ω, 330 Ω, 150 Ω) → ≈ 2, 4.5, 9 and 20 mA, measured with a multimeter.
- **Acquisition:** 100 ms × 100 averages (green: 400 ms), peak below 80 % of full scale. For each LED: adjustment at the highest current, DARK with the LED off, four currents from lowest to highest, raw − DARK subtraction.
- **Vf:** multimeter diode test (≈ 1 mA).

## How to reproduce it

```bash
pip install numpy matplotlib pandas colour-science jupyter
cd analysis
jupyter nbconvert --to notebook --execute procesado_medidas_reales.ipynb   # Spanish figures and results table
python figuras_teoria.py && python figuras_resultados.py && python fig_esquema_montaje.py
for s in figuras_medidas figuras_teoria figuras_resultados; do FIG_LANG=en python $s.py; done   # English figures
python fig_informe_cie_fot.py   # combined report figure (ES and EN)
```

The `.spf2` format is read directly: 3648 wavelengths (float32, offset 6132 bytes) and 3648 amplitudes (float32, offset 20724 bytes).

## Results

| LED | λp 2 / 20 mA (nm) | FWHM 2 / 20 mA (nm) | λd (nm) | (x, y) | Δ(x, y) | Vf (V) | hν (eV) |
|---|---|---|---|---|---|---|---|
| Red | 631.5 / 636.1 | 12.9 / 18.5 | 623.7 | (0.699, 0.301) | 0.002 | 1.76 | 1.96 |
| Yellow | 586.8 / 589.3 | 13.1 / 14.9 | 585.5 | (0.548, 0.451) | 0.018 | 1.86 | 2.11 |
| Green | 572.7 / 575.0 | 12.5 / 14.7 | 571.8 | (0.457, 0.542) | 0.025 | 1.85 | 2.16 |

λd, (x, y) and hν at ≈ 9 mA; Δ(x, y) between 2 and 20 mA; Vf at ≈ 1 mA. Spectra without spectral correction (same as Table 1 of the report).

- **Material:** narrow spectra and Vf < 2 V → the three LEDs are AlGaInP. The green (573 nm) is not a traffic-signal green (≈ 505 nm).
- **Current and colour:** the red shifts its peak the most (4.7 nm) but barely changes colour, while the yellow and green move about ten times more in (x, y): a consequence of the non-uniformity of the CIE 1931 space.
- **Current:** from 2 to 20 mA the integrated signal grows 8–12 times, the peak red-shifts 2.3–4.7 nm and the FWHM grows; if the whole shift were thermal, the junction would heat up by about 15–45 K.
- **Efficiency:** it rises at low current and drops as the junction heats up, more for the yellow (−24 %) and green (−22 %) than for the red.
- **Photometry:** at 20 mA the red emits almost twice the energy of the yellow, but weighted with V(λ) the yellow gives the most useful light (indicative, no spectral correction).

All metrics are in [results/resultados_medidas.csv](results/resultados_medidas.csv).

## Limitations

Without an integrating sphere or standard there are no absolute values (lm, cd); without spectral calibration the spectra are not corrected (the CCS200/M factory amplitude correction is not valid with the CCSB1); DC operation heats the junction. Intensities can only be compared within each LED's series.

## Context

Coursework for the Electronic and Photonic Devices course (68461) of the Multinational Master's Degree in Microelectronics at the Universitat de València (academic year 2026/27). It is part I of the joint project *LED signalling*; part II, *From the datasheet to the traffic light*, is by Vicent. The LEDs, the spectrometer and the rest of the equipment are the author's own, and the measurements were taken on 8 December 2026.

<sub>An AI assistant was used to review the documentation and for the layout. For me it is an exoskeleton for the brain: it lets me go further and faster, but the measurements, the analysis and the decisions are my own.</sub>

## License

- **Code** (Python scripts and notebook): [Apache 2.0](LICENSE). Keep the [NOTICE](NOTICE) file in any redistribution.
- **Documentation, figures, data and video** (`docs/`, `figures/`, `data/`, `results/`, `video/`): [CC BY 4.0](LICENSE-docs).
- **Exception:** `figures/foto_esfera_integradora_commons.png` (commercial integrating sphere) is by Electro Optical Industries, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), via Wikimedia Commons.

Thorlabs, CCS200/M, CCSB1 and ThorSpectra are trademarks of Thorlabs, Inc.

## How to cite

> Sanchis Muñoz, J. (2026). *Spectral and colorimetric characterisation of LEDs.* https://github.com/ikn00s/caracterizacion-espectral-led

See also [CITATION.cff](CITATION.cff).

## Author

**Javier Sanchis Muñoz** · javio@javio.org · [github.com/ikn00s](https://github.com/ikn00s)
