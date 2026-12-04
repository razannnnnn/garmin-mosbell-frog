"""Generate UI/UX pixel symbols & launcher icons for Mosbell Frog.

Includes the iconic blazing running shoe inspired directly by ref/images.jpg,
harmonized into the Mosbell Frog pond-teal / warm-cream / sunset-flame palette.
"""

import os
from px_core import Canvas, save_png
from palette import SYMBOL_PALETTE, MOCHI_PALETTE, BG_PALETTES


def _make_symbol(rows, palette, scale=3):
    h = len(rows)
    w = max(len(r) for r in rows)
    norm = [r.ljust(w, ".") for r in rows]
    c = Canvas(w, h)
    c.draw_grid(norm, palette, 0, 0)
    return c.scale_nn(scale), c


# ---------------------------------------------------------------------------
# Running Shoe with Heel Flame (inspired by ref/images.jpg, harmonized palette)
# Facing left: rounded cyan-teal toe, cream laces & segmented sole, dark outline,
# and sweeping warm terracotta/orange/gold flame trail behind the heel!
# Logical: 17x10 -> 3x = 51x30 px (compact, crisp, readable on FR165)
# ---------------------------------------------------------------------------
ICON_SHOE_STEPS = [
    "................F",
    ".......OOO.....FR",
    "......OCCBO...FRF",
    ".....OCBCTBO.FRYF",
    "....OCBTTTNNFRRF.",
    ".OOOOCTAAAANRYYF.",
    "OAAAAATAAAARYYRF.",
    "OCBAAAACTTCYYRFF.",
    "OOCOOCCOOCCMYRF..",
    ".OOOOOOOOOOFFFF..",
]

# Blazing Goal-Reached Variant (100%+ daily step goal — bigger golden-white flame!)
ICON_SHOE_BLAZE = [
    "...............FR",
    ".......OOO....FRF",
    "......OCCBO..FRYF",
    ".....OCBCTBOFRWYF",
    "....OCBTTTNNRYWFF",
    ".OOOOCTAAAANRYWRF",
    "OAAAAATAAAARYYYFF",
    "OCBAAAACTTCYYRRF.",
    "OOCOOCCOOCCMYRFF.",
    ".OOOOOOOOOOFFFF..",
]

# Heart Rate icon (9x8 -> 27x24 px)
ICON_HEART = [
    ".OO...OO.",
    "OHHO.OHHO",
    "OWHHOHHHO",
    "OHHHHHhHO",
    ".OHHHhHO.",
    "..OHhHO..",
    "...OHO...",
    "....O....",
]

# Calories flame icon (8x9 -> 24x27 px)
ICON_FIRE_CAL = [
    "....F...",
    "...FRF..",
    "..FRYRF.",
    ".FRYYRF.",
    ".FRWYRF.",
    ".FRYYRF.",
    "..FRRF..",
    "...FF...",
    "........",
]

# Battery icons by charge level (10x7 -> 30x21 px, uniform 1px outline + dark interior)
# Low (0-30%): Red 2/7 bar | Mid (31-69%): Yellow 4/7 bar | High (70-100%): Green 7/7 bar
ICON_BATTERY_LOW = [
    "OOOOOOOOO.",
    "OHHNNNNNO.",
    "OHHNNNNNOO",
    "OHHNNNNNOO",
    "OHHNNNNNO.",
    "OOOOOOOOO.",
    "..........",
]

ICON_BATTERY_MID = [
    "OOOOOOOOO.",
    "OYYYYNNNO.",
    "OYYYYNNNOO",
    "OYYYYNNNOO",
    "OYYYYNNNO.",
    "OOOOOOOOO.",
    "..........",
]

ICON_BATTERY_HIGH = [
    "OOOOOOOOO.",
    "OGGGGGGGO.",
    "OGGGGGGGOO",
    "OGGGGGGGOO",
    "OGGGGGGGO.",
    "OOOOOOOOO.",
    "..........",
]

# Sun & Moon mini indicators (8x8 -> 24x24 px)
ICON_SUN = [
    "...R....",
    ".R.Y.R..",
    "..YYY...",
    "R.YWY.R.",
    "..YYY...",
    ".R.Y.R..",
    "...R....",
    "........",
]

ICON_MOON = [
    "...OOO..",
    "..OYYO..",
    ".OYWO...",
    ".OYO....",
    ".OYWO...",
    "..OYYOO.",
    "...OOOO.",
    "........",
]


def _make_launcher_icon(size_px):
    """Create a crisp circular/rounded-badge Mochi launcher icon at exact target size (e.g., 60x60)."""
    # Design on 20x20 logical grid then scale 3x -> 60x60 (or fit cleanly)
    logical = Canvas(20, 20)
    pond = BG_PALETTES["sunny_pond"]
    # Cozy pond leaf badge background
    logical.fill_circle(9.5, 9.5, 9.4, MOCHI_PALETTE["O"])
    logical.fill_circle(9.5, 9.5, 8.3, pond["water_mid"])
    logical.fill_ellipse(9.5, 14.0, 7.5, 4.2, MOCHI_PALETTE["D"])
    logical.fill_ellipse(9.5, 13.5, 6.8, 3.5, MOCHI_PALETTE["G"])

    # Cute closeup Mochi face (crisp, proportional eyes + blush + warm scarf)
    face = [
        "....OOOO....OOOO....",
        "...OLLLLOOOOLLLLO...",
        "..OLHLLWKO.OLHLLKO..",
        "..OLLLKKKO.OLLLKKKO.",
        "...OLLGLLLLLLLGGO...",
        "..OGGPPGGGOOGGPPGO..",
        "..OGGGGGGGGGGGGGGO..",
        "...OORRRRRRRRRROO...",
        "...OOrRRRRRRRRrRO...",
        "....OOCCCCCCCCOO....",
        ".....OOOOOOOOOO.....",
    ]
    logical.draw_grid(face, MOCHI_PALETTE, 0, 4)

    # Integer scale to closest fit then center onto exact size_px
    scale = max(1, size_px // 20)
    up = logical.scale_nn(scale)
    if up.w == size_px:
        return up
    out = Canvas(size_px, size_px)
    ox = (size_px - up.w) // 2
    oy = (size_px - up.h) // 2
    out.blit(up, ox, oy)
    return out


def generate_symbols(out_dir, scale=3):
    os.makedirs(out_dir, exist_ok=True)
    specs = {
        "icon_shoe_steps": (ICON_SHOE_STEPS, SYMBOL_PALETTE),
        "icon_shoe_blaze": (ICON_SHOE_BLAZE, SYMBOL_PALETTE),
        "icon_heart": (ICON_HEART, SYMBOL_PALETTE),
        "icon_fire_cal": (ICON_FIRE_CAL, SYMBOL_PALETTE),
        "icon_battery_low": (ICON_BATTERY_LOW, SYMBOL_PALETTE),
        "icon_battery_mid": (ICON_BATTERY_MID, SYMBOL_PALETTE),
        "icon_battery_high": (ICON_BATTERY_HIGH, SYMBOL_PALETTE),
        "icon_sun": (ICON_SUN, SYMBOL_PALETTE),
        "icon_moon": (ICON_MOON, SYMBOL_PALETTE),
    }

    results = {}
    for name, (rows, pal) in specs.items():
        scaled, logical = _make_symbol(rows, pal, scale=scale)
        n_col = len(logical.unique_opaque_colors())
        assert n_col <= 15, f"{name} exceeds 15 opaque colors ({n_col})"
        path = os.path.join(out_dir, f"{name}.png")
        save_png(path, scaled, indexed=True)
        results[name] = {
            "path": path,
            "canvas": scaled,
            "logical": logical,
            "colors": n_col,
        }

    # Launcher icon for FR165 (60x60)
    launcher = _make_launcher_icon(60)
    l_path = os.path.join(out_dir, "launcher_icon_60.png")
    save_png(l_path, launcher, indexed=True)
    results["launcher_icon_60"] = {
        "path": l_path,
        "canvas": launcher,
        "logical": launcher,
        "colors": len(launcher.unique_opaque_colors()),
    }
    return results
