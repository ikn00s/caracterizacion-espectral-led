# Spectral and colorimetric characterisation of LEDs

🇪🇸 [Versión en castellano](README.es.md)

How an LED is characterised (radiometry, photometry, colour spaces, integrating sphere, goniophotometer) and a **practical example with the available instrumentation**: three 5 mm LEDs (red, yellow and green) without datasheets, measured with a **Thorlabs CCS200** spectrometer and a **CCSB1 cosine corrector**, from the raw spectrum to the material, the CIE 1931 colour coordinates and their drift with current.

The repository includes the measured spectra (ThorSpectra `.spf2` files), the processing notebook, the figures, the video of the measurement and the presentation and report (in Spanish and English).

## Documentation

| Document | Spanish | English |
|---|---|---|
| Presentation (14 slides) | [Presentacion_Caracterizacion_LED_ES.pdf](docs/Presentacion_Caracterizacion_LED_ES.pdf) | [Presentation_LED_Characterisation_EN.pdf](docs/Presentation_LED_Characterisation_EN.pdf) |
| Report (3 pages) | [Memoria_Caracterizacion_LED_ES.pdf](docs/Memoria_Caracterizacion_LED_ES.pdf) | [Report_LED_Characterisation_EN.pdf](docs/Report_LED_Characterisation_EN.pdf) |
| Video of the measurement (88 s, Spanish captions) | [Caracterizacion_espectral_LED_Sanchis.mp4](video/Caracterizacion_espectral_LED_Sanchis.mp4) | — |

## Structure

```
data/spf2/   {R,Y,G}{1k5,680,330,150}_{dark,raw,md}.spf2   ThorSpectra spectra (md = raw − DARK)
analysis/    procesado_medidas_reales.ipynb                 Processing notebook (reading, quality check, metrics, figures)
             led_spectral.py                                Spectral and colorimetric metrics (λp, FWHM, x, y, λd, purity)
             figuras_medidas.py, figuras_v2.py, figuras_v2b.py   Figure and results-table scripts
             traduccion_figuras.py                          English versions of the figures (FIG_LANG=en)
results/     resultados_medidas.csv                         Metrics for every LED and current
figures/     *.png (Spanish), *_en.png (English), video frames
docs/        PDF presentation and report
video/       Edited video of the measurement
```

File, variable and column names are in Spanish (`resultados_medidas.csv`, `lambda_p_nm`, `eficiencia_rel`).

## Set-up and method

- **Spectrometer:** Thorlabs CCS200 (200–1000 nm) with the CCSB1 cosine corrector screwed onto the input (no fibre). Status LED covered, black cloth over the set-up.
- **Drive:** 5.03 V with 1 % series resistors (1.5 kΩ, 680 Ω, 330 Ω, 150 Ω) → ≈ 2, 4.5, 9 and 20 mA, measured with a multimeter.
- **Acquisition:** 100 ms × 100 averages (green: 400 ms), peak below 80 % of full scale. For each LED: adjustment at the highest current, DARK with the LED off, four currents from lowest to highest, raw − DARK subtraction.
- **Vf:** multimeter diode test (≈ 1 mA).

## How to reproduce it

```bash
pip install numpy matplotlib pandas colour-science jupyter
cd analysis
jupyter nbconvert --to notebook --execute procesado_medidas_reales.ipynb   # Spanish figures and results table
FIG_LANG=en python figuras_medidas.py && FIG_LANG=en python figuras_v2.py   # English figures
```

The `.spf2` format is read directly: 3648 wavelengths (float32, offset 6132 bytes) and 3648 amplitudes (float32, offset 20724 bytes).

## Results (≈ 9 mA, R = 330 Ω)

| LED | λp (nm) | FWHM (nm) | λd (nm) | (x, y) | hν (eV) | Vf (V) | Δ(x, y) from 2 to 20 mA |
|---|---|---|---|---|---|---|---|
| Red | 633.1 | 16.1 | 623.7 | (0.699, 0.301) | 1.96 | 1.76 | 0.002 |
| Yellow | 587.9 | 14.1 | 585.5 | (0.548, 0.451) | 2.11 | 1.86 | 0.018 |
| Green | 573.8 | 13.6 | 571.8 | (0.457, 0.542) | 2.16 | 1.85 | 0.025 |

- **Material:** narrow spectra and Vf < 2 V → the three LEDs are AlGaInP. The green (572 nm) is not a traffic-signal green (≈ 505 nm).
- **Current and colour:** the red shifts its peak the most (4.7 nm) but barely changes colour, while the yellow and green move about ten times more in (x, y): a consequence of the non-uniformity of the CIE 1931 space.
- **Current:** from 2 to 20 mA the integrated signal grows 8–12 times, the peak red-shifts 2.3–4.7 nm and the FWHM grows; if the whole shift were thermal, the junction would heat up by about 15–45 K.
- **Efficiency:** it rises at low current and drops as the junction heats up, more for the yellow (−24 %) and green (−22 %) than for the red.
- **Photometry:** at 20 mA the red emits almost twice the energy of the yellow, but weighted with V(λ) the yellow gives the most useful light (indicative, no spectral correction).

All metrics are in [results/resultados_medidas.csv](results/resultados_medidas.csv).

## Limitations

Without an integrating sphere or standard there are no absolute values (lm, cd); without spectral calibration the spectra are not corrected (the CCS200 factory amplitude correction is not valid with the CCSB1); DC operation heats the junction. Intensities can only be compared within each LED's series.

## Versions

- **v2** (`main` and branch [`v2`](../../tree/v2)): unnormalised spectra at the four currents, drift with current (peak, FWHM, efficiency, junction temperature estimate) and radiometric versus photometric comparison.
- **v1** (branch [`v1`](../../tree/v1)): first version.

## Context

Coursework for the Electronic and Photonic Devices course (68461) of the Multinational Master's Degree in Microelectronics at the Universitat de València (academic year 2026/27). It is part I of the joint project *LED signalling*; part II, *From the datasheet to the traffic light*, is by Vicent. The LEDs, the spectrometer and the rest of the equipment are the author's own, and the measurements were taken on 8 December 2026.

<sub>An AI assistant was used to review the documentation and for the layout. For me it is an exoskeleton for the brain: it lets me go further and faster, but the measurements, the analysis and the decisions are my own.</sub>

## License

- **Code** (Python scripts and notebook): [Apache 2.0](LICENSE). Keep the [NOTICE](NOTICE) file in any redistribution.
- **Documentation, figures, data and video** (`docs/`, `figures/`, `data/`, `results/`, `video/`): [CC BY 4.0](LICENSE-docs).

Thorlabs, CCS200, CCSB1 and ThorSpectra are trademarks of Thorlabs, Inc.

## How to cite

> Sanchis Muñoz, J. (2026). *Spectral and colorimetric characterisation of LEDs.* https://github.com/ikn00s/caracterizacion-espectral-led

See also [CITATION.cff](CITATION.cff).

## Author

**Javier Sanchis Muñoz** · javio@javio.org · [github.com/ikn00s](https://github.com/ikn00s)
