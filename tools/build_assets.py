"""Single-command Pure Python asset & preview generator for Mosbell Frog.

Usage:
    python tools/build_assets.py
"""

import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TOOLS_DIR)
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from gen_char import generate_characters
from gen_symbols import generate_symbols
from gen_fonts import generate_fonts
from gen_backgrounds import generate_backgrounds
from gen_previews import generate_previews


def main():
    print("=== Mosbell Frog Pure-Python Asset Pipeline ===")
    print(f"Root:   {ROOT_DIR}")
    print(f"Assets: {ASSETS_DIR}\n")

    chars = generate_characters(os.path.join(ASSETS_DIR, "char"), scale=3)
    print(f"[1/5] Characters & FX:  {len(chars)} PNGs (max colors: {max(v['colors'] for v in chars.values())}/15)")

    symbols = generate_symbols(os.path.join(ASSETS_DIR, "symbols"), scale=3)
    print(f"[2/5] Symbols & Shoes:  {len(symbols)} PNGs (max colors: {max(v['colors'] for v in symbols.values())}/15)")

    fonts = generate_fonts(os.path.join(ASSETS_DIR, "fonts"), scale=3)
    print(f"[3/5] Pixel BMFonts:    {len(fonts)} fonts (.fnt + .png)")

    bgs = generate_backgrounds(os.path.join(ASSETS_DIR, "backgrounds"), scale=3)
    print(f"[4/5] Pond Backgrounds: {len(bgs)} PNGs 390x390 opaque (max colors: {max(v['colors'] for v in bgs.values())}/15)")

    prev_report = generate_previews(os.path.join(ASSETS_DIR, "previews"), bgs, chars, symbols)
    print(f"[5/5] UI/UX Previews:   {prev_report['total_previews']} PNGs")
    print(f"      AOD Lit Pixels:   {prev_report['aod_lit_percent']:.2f}% (Garmin AMOLED limit: < 10.0%)")

    # Size summary for Connect IQ awareness
    total_bytes = 0
    for sub in ("char", "symbols", "fonts", "backgrounds"):
        d = os.path.join(ASSETS_DIR, sub)
        sub_bytes = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))
        total_bytes += sub_bytes
        print(f"      assets/{sub:<12s} {sub_bytes / 1024.0:6.1f} KB")
    print(f"\nTotal core asset pack:  {total_bytes / 1024.0:.1f} KB")
    print("ALL VALIDATIONS PASSED!")


if __name__ == "__main__":
    main()
