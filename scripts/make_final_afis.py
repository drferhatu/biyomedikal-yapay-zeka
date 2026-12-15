"""Final etkinliği afişi: final/afis.svg, final/afis.png ve public/final-afis.png üretir.

Kullanım: /opt/miniconda3/envs/ferhat_ml/bin/python scripts/make_final_afis.py
PNG için rsvg-convert gerekir (brew install librsvg).
"""
from pathlib import Path
import math
import subprocess

W, H = 1600, 900
BG, PANEL, GRID, MINT, WHITE, MUTED = "#0b1220", "#111c2e", "#1f2c42", "#7fe3cf", "#ffffff", "#94a3b8"
X0, X1, Y0, Y1 = 80, 1520, 330, 640          # kalp ritmi alanı
BASE = 500                                    # taban çizgisi


def vurus(x, t):
    """Tek bir kalp vuruşu: t in [0,1) -> taban çizgisinden sapma (yukarı pozitif)."""
    g = lambda m, s, a: a * math.exp(-((t - m) ** 2) / (2 * s * s))
    return (g(0.18, 0.030, 16)      # P dalgası
            - g(0.335, 0.010, 22)   # Q
            + g(0.37, 0.012, 150)   # R
            - g(0.405, 0.012, 46)   # S
            + g(0.62, 0.050, 34))   # T dalgası


def ritim():
    n, vurus_sayisi = 900, 3.25
    pts = []
    for i in range(n + 1):
        u = i / n
        x = X0 + u * (X1 - X0)
        t = (u * vurus_sayisi + 0.08) % 1.0
        pts.append((x, BASE - vurus(x, t)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def izgara():
    out = []
    for i in range(0, 25):
        x = X0 + i * (X1 - X0) / 24
        out.append(f'<line x1="{x:.1f}" y1="{Y0}" x2="{x:.1f}" y2="{Y1}"/>')
    for j in range(0, 6):
        y = Y0 + j * (Y1 - Y0) / 5
        out.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}"/>')
    return "\n    ".join(out)


FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">
  <defs>
    <linearGradient id="zemin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{PANEL}"/><stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <linearGradient id="sol" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{MINT}" stop-opacity="0.15"/><stop offset="0.12" stop-color="{MINT}"/>
      <stop offset="0.92" stop-color="{MINT}"/><stop offset="1" stop-color="{MINT}" stop-opacity="0.15"/>
    </linearGradient>
    <filter id="isik" x="-5%" y="-40%" width="110%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
  </defs>
  <rect width="{W}" height="{H}" rx="36" fill="url(#zemin)"/>
  <text x="{X0}" y="112" fill="{MINT}" font-size="30" letter-spacing="5">GRADUATE RESEARCH EVENT · 2026</text>
  <text x="{X0}" y="196" fill="{WHITE}" font-size="66" font-weight="700" letter-spacing="1">BIOMEDICAL AI</text>
  <text x="{X0}" y="276" fill="{MINT}" font-size="66" font-weight="700" letter-spacing="1">THE FINAL CHALLENGE</text>
  <g stroke="{GRID}" stroke-width="2">
    {izgara()}
  </g>
  <path d="{ritim()}" fill="none" stroke="{MINT}" stroke-width="10" opacity="0.35" filter="url(#isik)"/>
  <path d="{ritim()}" fill="none" stroke="url(#sol)" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>
  <text x="{X0}" y="712" fill="{WHITE}" font-size="34" opacity="0.92">Defend your research. Challenge the evidence. Solve the unexpected.</text>
  <line x1="{X0}" y1="760" x2="{X1}" y2="760" stroke="{GRID}" stroke-width="2"/>
  <text x="{X0}" y="820" fill="{MUTED}" font-size="28" letter-spacing="3">FIRAT UNIVERSITY · GRADUATE STUDIES</text>
  <text x="{X1}" y="820" fill="{MINT}" font-size="28" letter-spacing="3" text-anchor="end">30 ARALIK 2026 · 13.15 · SVY 5430</text>
</svg>
'''

out = Path(__file__).resolve().parent.parent / "final"
out.mkdir(exist_ok=True)
(out / "afis.svg").write_text(svg, encoding="utf-8")
subprocess.run(["rsvg-convert", "-w", "2400", str(out / "afis.svg"), "-o", str(out / "afis.png")], check=True)
# Sitede duyuruda kullanılan kopya (daha küçük)
site = out.parent / "public" / "final-afis.png"
subprocess.run(["rsvg-convert", "-w", "1600", str(out / "afis.svg"), "-o", str(site)], check=True)
print("yazıldı:", out / "afis.svg", out / "afis.png", site)
