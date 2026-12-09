# Caracterización espectral y colorimétrica de LED

🇬🇧 [English version](README.md)

Cómo se caracteriza un LED (radiometría, fotometría, espacios de color, esfera integradora, goniofotómetro) y un **ejemplo práctico con la instrumentación disponible**: tres LED de 5 mm (rojo, amarillo y verde) sin datasheet, medidos con un espectrómetro **Thorlabs CCS200/M** y un **corrector de coseno CCSB1**, desde el espectro en bruto hasta el material, las coordenadas de color CIE 1931 y su deriva con la corriente.

El repositorio incluye los espectros medidos (archivos `.spf2` de ThorSpectra), el notebook de procesado, las figuras, el vídeo de la medida y la presentación y la memoria (en castellano y en inglés).

## Documentación

| Documento | Castellano | English |
|---|---|---|
| Presentación (15 diapositivas) | [Presentacion_Caracterizacion_LED_ES.pdf](docs/Presentacion_Caracterizacion_LED_ES.pdf) | [Presentation_LED_Characterisation_EN.pdf](docs/Presentation_LED_Characterisation_EN.pdf) |
| Memoria (3 páginas) | [Memoria_Caracterizacion_LED_ES.pdf](docs/Memoria_Caracterizacion_LED_ES.pdf) | [Report_LED_Characterisation_EN.pdf](docs/Report_LED_Characterisation_EN.pdf) |
| Vídeo de la medida (88 s, rótulos en castellano) | [Caracterizacion_espectral_LED_Sanchis.mp4](video/Caracterizacion_espectral_LED_Sanchis.mp4) | — |

## Estructura

```
data/spf2/   {R,Y,G}{1k5,680,330,150}_{dark,raw,md}.spf2   Espectros de ThorSpectra (md = bruto − DARK)
analysis/    procesado_medidas_reales.ipynb                 Notebook de procesado (lectura, control de calidad, métricas, figuras)
             led_spectral.py                                Métricas espectrales y colorimétricas (λp, FWHM, x, y, λd, pureza)
             figuras_medidas.py                             Tabla de resultados y figuras de las medidas
             figuras_teoria.py, figuras_resultados.py       Figuras de teoría (V(λ), CMF, CIE, laboratorio) y de resultados
             fig_esquema_montaje.py, fig_informe_cie_fot.py Esquema del montaje y figura combinada de la memoria
             traduccion_figuras.py                          Versión inglesa de las figuras (FIG_LANG=en)
results/     resultados_medidas.csv                         Métricas de cada LED y corriente
figures/     *.png (castellano), *_en.png (inglés), fotos del montaje
docs/        Presentación y memoria en PDF
video/       Vídeo editado de la medida
```

## Montaje y método

- **Espectrómetro:** Thorlabs CCS200/M (200–1000 nm) con el corrector de coseno CCSB1 roscado en la entrada (sin fibra), controlado con ThorSpectra. Da la distribución espectral relativa, sin calibración radiométrica absoluta. LED de estado tapado; montaje dentro de una caja negra cubierta con una toalla.
- **Alimentación:** 5 V con una fuente Long Wei TPR3005-2D y resistencias en serie del 1 % (1,5 kΩ, 680 Ω, 330 Ω, 150 Ω) → ≈ 2, 4,5, 9 y 20 mA, medidos con multímetro.
- **Adquisición:** 100 ms × 100 promedios (verde: 400 ms), pico por debajo del 80 % del fondo de escala. Para cada LED: ajuste con la corriente máxima, DARK con el LED apagado, cuatro corrientes de menor a mayor y resta bruto − DARK.
- **Vf:** prueba de diodos del multímetro (≈ 1 mA).

## Cómo reproducirlo

```bash
pip install numpy matplotlib pandas colour-science jupyter
cd analysis
jupyter nbconvert --to notebook --execute procesado_medidas_reales.ipynb   # figuras en castellano y tabla de resultados
python figuras_teoria.py && python figuras_resultados.py && python fig_esquema_montaje.py
for s in figuras_medidas figuras_teoria figuras_resultados; do FIG_LANG=en python $s.py; done   # figuras en inglés
python fig_informe_cie_fot.py   # figura combinada de la memoria (ES y EN)
```

El formato `.spf2` se lee directamente: 3648 longitudes de onda (float32, desplazamiento 6132 bytes) y 3648 amplitudes (float32, desplazamiento 20724 bytes).

## Resultados

| LED | λp 2 / 20 mA (nm) | FWHM 2 / 20 mA (nm) | λd (nm) | (x, y) | Δ(x, y) | Vf (V) | hν (eV) |
|---|---|---|---|---|---|---|---|
| Rojo | 631,5 / 636,1 | 12,9 / 18,5 | 623,7 | (0,699; 0,301) | 0,002 | 1,76 | 1,96 |
| Amarillo | 586,8 / 589,3 | 13,1 / 14,9 | 585,5 | (0,548; 0,451) | 0,018 | 1,86 | 2,11 |
| Verde | 572,7 / 575,0 | 12,5 / 14,7 | 571,8 | (0,457; 0,542) | 0,025 | 1,85 | 2,16 |

λd, (x, y) y hν a ≈ 9 mA; Δ(x, y) entre 2 y 20 mA; Vf a ≈ 1 mA. Espectros sin corrección espectral (igual que la tabla 1 de la memoria).

- **Material:** espectros estrechos y Vf < 2 V → los tres LED son de AlGaInP. El verde (573 nm) no es un verde de semáforo (≈ 505 nm).
- **Corriente y color:** el rojo es el que más desplaza su pico (4,7 nm), pero casi no cambia de color, mientras que el amarillo y el verde se mueven unas diez veces más en (x, y): consecuencia de la no uniformidad del espacio CIE 1931.
- **Corriente:** de 2 a 20 mA la señal integrada crece entre 8 y 12 veces, el pico se desplaza 2,3–4,7 nm hacia el rojo y la FWHM aumenta; si todo el desplazamiento fuera térmico, la unión se calentaría unos 15–45 K.
- **Eficiencia:** sube a baja corriente y cae al calentarse la unión, más en el amarillo (−24 %) y el verde (−22 %) que en el rojo.
- **Fotometría:** a 20 mA el rojo emite casi el doble de energía que el amarillo, pero ponderando con V(λ) el amarillo da más luz útil (orientativo, sin corrección espectral).

Todas las métricas están en [results/resultados_medidas.csv](results/resultados_medidas.csv).

## Limitaciones

Sin esfera integradora ni patrón no hay valores absolutos (lm, cd); sin calibración espectral los espectros no están corregidos (la corrección de amplitud de fábrica del CCS200/M no es válida con el CCSB1); la medida en continua calienta la unión. Las intensidades solo son comparables dentro de la serie de cada LED.

## Contexto

Trabajo de la asignatura Dispositivos Electrónicos y Fotónicos (68461) del Máster Multinacional en Microelectrónica de la Universitat de València (curso 2026/27). Es la parte I del trabajo conjunto *Señalización LED*; la parte II, *Del datasheet al semáforo*, es de Vicent. Los LED, el espectrómetro y el resto del material son del autor, y las medidas se hicieron el 8 de diciembre de 2026.

<sub>Se ha usado un asistente de IA para revisar la documentación y para la maquetación. Para mí es un exoesqueleto para el cerebro: me permite llegar más lejos y más rápido, pero las medidas, el análisis y las decisiones son míos.</sub>

## Licencia

- **Código** (scripts de Python y notebook): [Apache 2.0](LICENSE). Conserva el archivo [NOTICE](NOTICE) en cualquier redistribución.
- **Documentación, figuras, datos y vídeo** (`docs/`, `figures/`, `data/`, `results/`, `video/`): [CC BY 4.0](LICENSE-docs).
- **Excepción:** `figures/foto_esfera_integradora_commons.png` (esfera integradora comercial) es de Electro Optical Industries, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), vía Wikimedia Commons.

Thorlabs, CCS200/M, CCSB1 y ThorSpectra son marcas de Thorlabs, Inc.

## Cómo citar

> Sanchis Muñoz, J. (2026). *Caracterización espectral y colorimétrica de LED.* https://github.com/ikn00s/caracterizacion-espectral-led

Ver también [CITATION.cff](CITATION.cff).

## Autor

**Javier Sanchis Muñoz** · javio@javio.org · [github.com/ikn00s](https://github.com/ikn00s)
