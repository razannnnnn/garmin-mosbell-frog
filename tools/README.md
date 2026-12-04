# Mosbell Frog — Pure-Python Pixel Art Pipeline (`tools/`)

Zero external dependencies (Python 3 standard library only: `struct`, `zlib`, `math`, `os`).

## Quick Start

```powershell
python tools\build_assets.py
```

Generates and validates all pixel-art assets on a `130×130` logical grid scaled `3×` nearest-neighbor to `390×390` (Garmin Forerunner 165):

- `assets/char/` — Mochi character sprites (6 poses × 2 frames) + effects (`Z`, firefly, ripple), ≤15 colors (4-bit indexed PNG).
- `assets/symbols/` — UI symbols including the harmonized fire-shoe (`ref/images.jpg`), heart, calories, battery, sun/moon, and 60×60 launcher icon.
- `assets/fonts/` — AngelCode BMFonts (`.fnt` + `.png`): Active Time, AOD Thin Time, and Label font.
- `assets/backgrounds/` — 5 opaque `390×390` cozy pond scenes (≤15 colors each).
- `assets/previews/` — Full circular FR165 UI/UX previews (6 time-of-day scenes, 4 layouts, AOD with automated `<10%` lit-pixel verification, and QA contact sheets).
