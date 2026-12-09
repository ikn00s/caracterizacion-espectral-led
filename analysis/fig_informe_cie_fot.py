"""Figura combinada de la memoria: trayectorias CIE (m6) + energía frente a luz percibida (m9), ES y EN."""
from pathlib import Path
from PIL import Image
FIG = Path(__file__).resolve().parent.parent / "figures"
for suf in ("", "_en"):
    a = Image.open(FIG / f"fig_m6_trayectorias_cie{suf}.png").convert("RGB")
    b = Image.open(FIG / f"fig_m9_radiometrica_fotometrica{suf}.png").convert("RGB")
    h = 900
    a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
    b = b.resize((round(b.width * h / b.height), h), Image.LANCZOS)
    out = Image.new("RGB", (a.width + b.width + 40, h), "white")
    out.paste(a, (0, 0)); out.paste(b, (a.width + 40, 0))
    out.save(FIG / f"fig_informe_cie_fot{suf}.png", dpi=(300, 300))
