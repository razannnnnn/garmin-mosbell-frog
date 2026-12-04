"""Generate the 5 Mosbell Frog 16-bit cozy pond backgrounds on a 130x130 logical grid.

Each background scales 3x nearest-neighbor -> 390x390 px, opaque (no transparency),
and strictly uses <= 15 unique colors (4-bit indexed PNG).
Top region (logical y=0..50) is kept clean and high-contrast for the digital clock.
"""

import math
import os
from px_core import Canvas, save_png
from palette import BG_PALETTES


def _draw_sky_bands(c, bands):
    """Fill horizontal sky bands: list of (y_start, y_end_excl, color)."""
    for y0, y1, col in bands:
        c.fill_rect(0, y0, c.w, y1 - y0, col)


def _draw_cloud(c, cx, cy, w, col):
    """Soft pixel-art puffy cloud with flat bottom."""
    c.fill_rect(cx - w // 2, cy, w, 3, col)
    c.fill_rect(cx - w // 2 + 2, cy - 2, w - 4, 2, col)
    c.fill_rect(cx - w // 4, cy - 4, max(3, w // 2 - 1), 2, col)


def _draw_pine_silhouette(c, x, base_y, h, col):
    """Layered pixel pine tree silhouette."""
    for i in range(h):
        y = base_y - h + i
        tier = (i % 4)
        half_w = (i * 5) // max(1, h) + (1 if tier >= 2 else 0)
        c.hline(x - half_w, y, half_w * 2 + 1, col)


def _draw_treeline(c, base_y, trees, col):
    for tx, th in trees:
        _draw_pine_silhouette(c, tx, base_y, th, col)


def _draw_wooden_hut(c, ox, oy, p, lit_window=False):
    """Draw Mochi's cozy tiny wooden hut beside the pond (logical ~24x22)."""
    dark = p["hut_dark"]
    mid = p["hut_mid"]
    out = p.get("outline", p.get("tree_sil", dark))
    roof_hi = p.get("bank_mid", p.get("fol_mid", mid))
    roof_dk = p.get("bank_dark", p.get("fol_dark", dark))
    win_col = p.get("glow_gold", p.get("sky_low", mid))
    win_warm = p.get("glow_warm", mid)

    # Pitched mossy-wood roof
    for i in range(9):
        rx = ox + 10 - i
        rw = 4 + i * 2
        c.hline(rx - 1, oy + i, rw + 2, out)
        c.hline(rx, oy + i, rw, roof_hi if i < 6 else roof_dk)
    # Chimney
    c.fill_rect(ox + 16, oy + 1, 3, 5, dark)
    c.rect_outline(ox + 15, oy, 5, 6, out)

    # Timber walls
    c.fill_rect(ox + 3, oy + 9, 18, 12, out)
    c.fill_rect(ox + 4, oy + 10, 16, 10, mid)
    for py in (12, 15, 18):
        c.hline(ox + 4, oy + py, 16, dark)

    # Tiny rounded doorway
    c.fill_rect(ox + 6, oy + 14, 5, 6, out)
    c.fill_rect(ox + 7, oy + 15, 3, 5, dark)

    # Cozy round window
    c.fill_rect(ox + 13, oy + 13, 5, 5, out)
    if lit_window:
        c.fill_rect(ox + 14, oy + 14, 3, 3, win_col)
        c.set(ox + 15, oy + 15, win_warm)
    else:
        c.fill_rect(ox + 14, oy + 14, 3, 3, dark)
        c.set(ox + 14, oy + 14, win_col)


def _draw_reeds(c, base_x, base_y, count, stem_col, tip_col, outline_col):
    """Draw graceful pixel reeds/cattails near pond edge."""
    for i in range(count):
        rx = base_x + i * 3
        rh = 10 + ((i * 5) % 7)
        lean = -1 if i % 2 == 0 else 1
        for k in range(rh):
            x = rx + (lean if k > rh // 2 else 0)
            y = base_y - k
            c.set(x, y, stem_col)
        if i % 2 == 1:
            # Cattail head
            tx = rx + lean
            c.fill_rect(tx, base_y - rh + 1, 2, 3, tip_col)
            c.set(tx, base_y - rh, outline_col)


def _draw_lily_pad(c, cx, cy, rx, ry, col_dark, col_mid, col_light, col_out, notch_right=True):
    """Draw a pixel lily pad with classic V-notch and soft rim highlight."""
    c.fill_ellipse(cx, cy + 1, rx + 1, ry + 1, col_out)
    c.fill_ellipse(cx, cy, rx, ry, col_dark)
    c.fill_ellipse(cx, cy - 1, max(2, rx - 2), max(1, ry - 1), col_mid)
    c.fill_ellipse(cx - rx // 4, cy - 1, max(1, rx // 2), max(1, ry // 2), col_light)
    # V-notch cut on side so it reads unmistakably as a lily pad
    if notch_right:
        for dx in range(rx - 4, rx + 2):
            c.set(cx + dx, cy, col_out)
            if dx > rx - 2:
                c.set(cx + dx, cy - 1, col_out)
    else:
        for dx in range(rx - 4, rx + 2):
            c.set(cx - dx, cy, col_out)


def _draw_lotus(c, cx, cy, petal_col, hi_col, out_col):
    c.fill_rect(cx - 2, cy, 5, 2, out_col)
    c.fill_rect(cx - 2, cy - 1, 5, 2, petal_col)
    c.fill_rect(cx - 1, cy - 2, 3, 2, petal_col)
    c.set(cx, cy - 2, hi_col)
    c.set(cx - 1, cy - 1, hi_col)


def _draw_mushroom(c, cx, cy, cap_col, cap_hi, stem_col, out_col):
    c.fill_rect(cx - 1, cy - 1, 3, 3, out_col)
    c.set(cx, cy, stem_col)
    c.set(cx, cy + 1, stem_col)
    c.fill_rect(cx - 3, cy - 3, 7, 3, out_col)
    c.fill_rect(cx - 2, cy - 3, 5, 2, cap_col)
    c.fill_rect(cx - 1, cy - 4, 3, 1, cap_col)
    c.set(cx - 1, cy - 3, cap_hi)
    c.set(cx + 1, cy - 2, cap_hi)


def _draw_water_shimmer(c, y_start, y_end, deep, mid, hi):
    c.fill_rect(0, y_start, c.w, y_end - y_start, mid)
    # Depth band near bottom so bottom metrics read cleanly
    c.fill_rect(0, y_end - 22, c.w, 22, deep)
    # Crisp horizontal pixel water reflections
    shimmers = [
        (24, y_start + 5, 14),
        (78, y_start + 7, 18),
        (46, y_start + 13, 10),
        (92, y_start + 17, 12),
        (18, y_start + 22, 16),
        (56, y_start + 34, 18),
        (32, y_start + 40, 10),
        (84, y_start + 39, 12),
    ]
    for sx, sy, sw in shimmers:
        if y_start <= sy < y_end - 2:
            c.hline(sx, sy, sw, hi if sy < y_end - 20 else mid)


def _draw_bank_shores(c, p, bank_y=72):
    dark = p.get("bank_dark", p.get("fol_dark", p.get("tree_sil")))
    mid = p.get("bank_mid", p.get("fol_mid", dark))
    light = p.get("bank_light", p.get("fol_light", mid))
    out = p.get("outline", p.get("tree_sil", dark))

    # Left grassy bank behind hut & curving into pond
    c.fill_ellipse(24, bank_y + 4, 36, 12, out)
    c.fill_ellipse(24, bank_y + 3, 35, 11, dark)
    c.fill_ellipse(22, bank_y + 1, 32, 8, mid)
    c.fill_ellipse(18, bank_y - 1, 24, 5, light)

    # Right grassy bank curving into pond
    c.fill_ellipse(112, bank_y + 5, 28, 11, out)
    c.fill_ellipse(112, bank_y + 4, 27, 10, dark)
    c.fill_ellipse(114, bank_y + 2, 24, 7, mid)
    c.fill_ellipse(116, bank_y, 18, 4, light)

    # Bottom-edge subtle mossy corners (outside safe metric center)
    c.fill_ellipse(10, 122, 22, 12, out)
    c.fill_ellipse(10, 123, 20, 10, dark)
    c.fill_ellipse(120, 122, 22, 12, out)
    c.fill_ellipse(120, 123, 20, 10, dark)


# ---------------------------------------------------------------------------
# SCENE 1: MISTY MORNING (05:00-07:59)
# ---------------------------------------------------------------------------
def build_misty_morning():
    p = BG_PALETTES["misty_morning"]
    c = Canvas(130, 130, fill=p["sky_top"])
    _draw_sky_bands(c, [
        (0, 18, p["sky_top"]),
        (18, 34, p["sky_mid"]),
        (34, 52, p["sky_low"]),
        (52, 74, p["mist"]),
    ])
    # Distant misty pine silhouettes
    _draw_treeline(c, 64, [(8, 22), (18, 26), (30, 19), (44, 15), (90, 16), (104, 22), (116, 26), (126, 20)], p["tree_far"])
    _draw_treeline(c, 68, [(4, 16), (14, 18), (112, 19), (122, 17)], p["tree_near"])
    # Soft drifting mist ribbons
    c.fill_rect(12, 57, 44, 3, p["mist"])
    c.fill_rect(72, 55, 42, 3, p["mist"])
    c.fill_rect(34, 63, 56, 2, p["mist"])

    _draw_water_shimmer(c, 72, 130, p["water_deep"], p["water_mid"], p["water_hi"])
    _draw_bank_shores(c, p, bank_y=72)
    _draw_wooden_hut(c, 14, 51, p, lit_window=False)
    _draw_reeds(c, 102, 72, 6, p["tree_near"], p["hut_mid"], p["outline"])

    # Hero lily pad for Mochi + small side pads
    _draw_lily_pad(c, 65, 97, 23, 7, p["bank_dark"], p["bank_mid"], p["bank_light"], p["outline"])
    _draw_lily_pad(c, 32, 92, 9, 3, p["bank_dark"], p["bank_mid"], p["bank_light"], p["outline"], notch_right=False)
    _draw_lily_pad(c, 99, 95, 10, 3, p["bank_dark"], p["bank_mid"], p["bank_light"], p["outline"])
    # Morning dew sparkles on leaves
    for dx, dy in ((48, 95), (80, 96), (29, 91), (102, 94)):
        c.set(dx, dy, p["mist"])
    return c


# ---------------------------------------------------------------------------
# SCENE 2: SUNNY POND (08:00-14:59 — Morning Explore + Noon Nap)
# ---------------------------------------------------------------------------
def build_sunny_pond():
    p = BG_PALETTES["sunny_pond"]
    c = Canvas(130, 130, fill=p["sky_top"])
    _draw_sky_bands(c, [
        (0, 18, p["sky_top"]),
        (18, 38, p["sky_mid"]),
        (38, 72, p["sky_low"]),
    ])
    # Cozy clouds pushed cleanly to outer sky so clock & date stay 100% crisp
    _draw_cloud(c, 24, 22, 16, p["cloud"])
    _draw_cloud(c, 106, 26, 15, p["cloud"])

    # Lush sunny treeline & bush silhouettes
    _draw_treeline(c, 67, [(6, 20), (16, 24), (28, 18), (98, 17), (108, 23), (120, 21)], p["fol_dark"])
    c.fill_ellipse(96, 66, 12, 7, p["fol_mid"])
    c.fill_ellipse(108, 65, 14, 8, p["fol_light"])
    c.fill_ellipse(20, 66, 16, 7, p["fol_mid"])

    _draw_water_shimmer(c, 72, 130, p["water_deep"], p["water_mid"], p["water_hi"])
    _draw_bank_shores(c, p, bank_y=72)
    _draw_wooden_hut(c, 14, 51, p, lit_window=False)
    _draw_reeds(c, 102, 72, 6, p["fol_dark"], p["hut_mid"], p["outline"])

    # Hero lily pad + small pads + blooming lotus flowers
    _draw_lily_pad(c, 65, 97, 23, 7, p["fol_dark"], p["fol_mid"], p["fol_light"], p["outline"])
    _draw_lily_pad(c, 31, 92, 10, 3, p["fol_dark"], p["fol_mid"], p["fol_light"], p["outline"], notch_right=False)
    _draw_lily_pad(c, 100, 94, 11, 4, p["fol_dark"], p["fol_mid"], p["fol_light"], p["outline"])
    _draw_lotus(c, 30, 91, p["flower"], p["cloud"], p["outline"])
    _draw_lotus(c, 102, 92, p["flower"], p["cloud"], p["outline"])
    # Tiny shore flowers
    for fx, fy in ((16, 74), (26, 76), (110, 74)):
        c.set(fx, fy, p["flower"])
        c.set(fx + 1, fy, p["cloud"])
    return c


# ---------------------------------------------------------------------------
# SCENE 3: AFTERNOON GARDEN (15:00-17:59)
# ---------------------------------------------------------------------------
def build_afternoon_garden():
    p = BG_PALETTES["afternoon_garden"]
    c = Canvas(130, 130, fill=p["sky_top"])
    _draw_sky_bands(c, [
        (0, 18, p["sky_top"]),
        (18, 38, p["sky_mid"]),
        (38, 60, p["sky_low"]),
        (60, 72, p["sun_glow"]),
    ])
    # Warm sun peeking softly on far right horizon
    c.fill_circle(104, 56, 7, p["sun_glow"])

    # Lush garden hedges & bushes
    for bx, by, brx, bry in [(14, 66, 18, 10), (36, 68, 16, 8), (94, 67, 16, 9), (114, 65, 18, 11)]:
        c.fill_ellipse(bx, by, brx, bry, p["fol_dark"])
        c.fill_ellipse(bx, by - 2, brx - 3, bry - 3, p["fol_mid"])
        c.fill_ellipse(bx - 2, by - 4, max(4, brx - 7), max(2, bry - 5), p["fol_light"])

    # Garden ground meadow + small pond pool on right-bottom
    c.fill_rect(0, 72, 130, 58, p["fol_mid"])
    c.fill_rect(0, 106, 130, 24, p["fol_dark"])
    # Winding warm earth garden path in center-lower foreground
    c.fill_ellipse(65, 96, 30, 10, p["outline"])
    c.fill_ellipse(65, 95, 29, 9, p["earth_dark"])
    c.fill_ellipse(65, 94, 26, 7, p["earth_mid"])
    # Cozy corner pond splash on lower-right
    c.fill_ellipse(108, 92, 18, 9, p["outline"])
    c.fill_ellipse(108, 92, 17, 8, p["water_deep"])
    c.fill_ellipse(106, 91, 13, 5, p["water_mid"])

    # Cozy hut tucked on left garden edge
    _draw_wooden_hut(c, 12, 50, {
        "hut_dark": p["earth_dark"],
        "hut_mid": p["earth_mid"],
        "outline": p["outline"],
        "bank_mid": p["fol_mid"],
        "bank_dark": p["fol_dark"],
        "sky_low": p["sun_glow"],
    }, lit_window=False)

    # Charming spotted garden mushrooms & wildflowers!
    _draw_mushroom(c, 28, 92, p["shroom_red"], p["sun_glow"], p["sun_glow"], p["outline"])
    _draw_mushroom(c, 36, 96, p["shroom_cap"], p["sun_glow"], p["sun_glow"], p["outline"])
    _draw_mushroom(c, 92, 86, p["shroom_red"], p["sun_glow"], p["sun_glow"], p["outline"])
    for fx, fy in ((20, 82), (46, 80), (78, 79), (104, 78), (22, 104), (104, 106)):
        c.set(fx, fy, p["sun_glow"])
        c.set(fx + 1, fy, p["shroom_cap"])
        c.set(fx, fy + 1, p["fol_hi"])
    return c


# ---------------------------------------------------------------------------
# SCENE 4: SUNSET DOCK (18:00-20:59)
# ---------------------------------------------------------------------------
def build_sunset_dock():
    p = BG_PALETTES["sunset_dock"]
    c = Canvas(130, 130, fill=p["sky_top"])
    _draw_sky_bands(c, [
        (0, 18, p["sky_top"]),
        (18, 34, p["sky_mid1"]),
        (34, 48, p["sky_mid2"]),
        (48, 60, p["sky_low"]),
        (60, 72, p["sun_gold"]),
    ])
    # Warm setting sun resting over the distant pond horizon
    c.fill_circle(65, 67, 11, p["sun_gold"])
    c.fill_circle(65, 68, 8, p["sun_core"])

    # Distant dark silhouette pine banks left & right framing the sun
    _draw_treeline(c, 72, [(6, 20), (16, 24), (26, 17), (34, 12), (96, 13), (106, 20), (116, 25), (125, 19)], p["tree_sil"])
    c.fill_ellipse(16, 73, 24, 6, p["tree_sil"])
    c.fill_ellipse(114, 73, 24, 6, p["tree_sil"])

    # Sunset pond water with shimmering golden-coral reflections
    c.fill_rect(0, 72, 130, 58, p["water_mid"])
    c.fill_rect(0, 106, 130, 24, p["water_deep"])
    # Vertical sun reflection ladder across the water
    for i, rw in enumerate((18, 16, 13, 11, 9, 7, 12, 8, 6)):
        ry = 74 + i * 3
        col = p["water_ref2"] if i % 2 == 0 else p["water_ref1"]
        c.hline(65 - rw // 2, ry, rw, col)
    # Extra side water ripples
    for sx, sy, sw in ((22, 80, 12), (92, 82, 14), (88, 94, 10), (26, 102, 14)):
        c.hline(sx, sy, sw, p["water_ref1"])

    # Tiny cozy wooden dock extending from left to x=80 so right side opens to pond water for fishing
    # Support pilings in water
    for px in (24, 42, 60, 74):
        c.fill_rect(px, 95, 4, 11, p["outline"])
        c.fill_rect(px + 1, 96, 2, 9, p["dock_dark"])
    # Dock deck planks (ends cleanly at logical x=80)
    c.fill_rect(10, 88, 71, 10, p["outline"])
    c.fill_rect(10, 89, 69, 8, p["dock_mid"])
    c.hline(10, 89, 69, p["dock_hi"])
    for plank_x in range(18, 78, 9):
        c.vline(plank_x, 89, 8, p["dock_dark"])
    # Cute dock mooring post on left side (leaves right edge unobstructed for fishing rod)
    c.fill_rect(32, 83, 5, 10, p["outline"])
    c.fill_rect(33, 84, 3, 8, p["dock_mid"])
    c.hline(33, 84, 3, p["dock_hi"])
    return c


# ---------------------------------------------------------------------------
# SCENE 5: MOONLIT POND (21:00-04:59 — Mochi sleeps + floating Zzz)
# ---------------------------------------------------------------------------
def build_moonlit_pond():
    p = BG_PALETTES["moonlit_pond"]
    c = Canvas(130, 130, fill=p["sky_top"])
    _draw_sky_bands(c, [
        (0, 22, p["sky_top"]),
        (22, 46, p["sky_mid"]),
        (46, 72, p["sky_low"]),
    ])
    # Crescent moon in upper-right clear sky (clean margin from clock & showcase panel)
    c.fill_circle(107, 23, 5, p["moon"])
    c.fill_circle(110, 21, 4, p["sky_mid"])

    # Crisp pixel stars (kept to upper corners so clock stays super clean)
    stars = [(24, 18), (34, 12), (90, 14), (114, 38), (16, 36), (44, 44), (86, 46), (112, 18)]
    for idx, (sx, sy) in enumerate(stars):
        c.set(sx, sy, p["moon"] if idx % 3 == 0 else p["star"])
        if idx in (0, 2):
            c.set(sx - 1, sy, p["star"])
            c.set(sx + 1, sy, p["star"])

    # Dark moonlit pine silhouettes
    _draw_treeline(c, 68, [(6, 22), (16, 26), (28, 19), (96, 18), (108, 24), (118, 26), (126, 20)], p["tree_sil"])

    # Moonlit pond water
    _draw_water_shimmer(c, 72, 130, p["water_deep"], p["water_mid"], p["water_hi"])
    # Moon reflection shimmer on right pond water
    for i, rw in enumerate((8, 6, 10, 5)):
        c.hline(102 - rw // 2, 76 + i * 4, rw, p["moon"] if i < 2 else p["water_hi"])

    # Dark mossy banks
    _draw_bank_shores(c, {
        "bank_dark": p["tree_sil"],
        "bank_mid": p["fol_dark"],
        "bank_light": p["fol_mid"],
        "outline": p["sky_top"],
    }, bank_y=72)

    # Cozy wooden hut with WARM GLOWING WINDOW at night!
    _draw_wooden_hut(c, 14, 51, {
        "hut_dark": p["hut_dark"],
        "hut_mid": p["hut_mid"],
        "outline": p["sky_top"],
        "bank_mid": p["fol_mid"],
        "bank_dark": p["fol_dark"],
        "glow_gold": p["glow_gold"],
        "glow_warm": p["glow_warm"],
    }, lit_window=True)

    _draw_reeds(c, 102, 72, 6, p["fol_dark"], p["hut_mid"], p["sky_top"])

    # Hero sleeping lily pad + glowing shore mushrooms + ambient fireflies
    _draw_lily_pad(c, 65, 97, 23, 7, p["tree_sil"], p["fol_dark"], p["fol_mid"], p["sky_top"])
    _draw_lily_pad(c, 32, 92, 9, 3, p["tree_sil"], p["fol_dark"], p["fol_mid"], p["sky_top"], notch_right=False)
    _draw_mushroom(c, 22, 76, p["glow_warm"], p["glow_gold"], p["moon"], p["sky_top"])
    _draw_mushroom(c, 108, 77, p["glow_warm"], p["glow_gold"], p["moon"], p["sky_top"])
    # Soft static firefly dots in distance
    for fx, fy in ((44, 62), (88, 66), (36, 78)):
        c.set(fx, fy, p["glow_gold"])
        c.set(fx + 1, fy, p["glow_warm"])
    return c


def generate_backgrounds(out_dir, scale=3):
    os.makedirs(out_dir, exist_ok=True)
    builders = {
        "bg_misty_morning": build_misty_morning,
        "bg_sunny_pond": build_sunny_pond,
        "bg_afternoon_garden": build_afternoon_garden,
        "bg_sunset_dock": build_sunset_dock,
        "bg_moonlit_pond": build_moonlit_pond,
    }
    results = {}
    for name, fn in builders.items():
        logical = fn()
        n_col = len(logical.unique_opaque_colors())
        assert not logical.has_transparency(), f"{name} must be opaque!"
        assert n_col <= 15, f"{name} exceeds 15 colors ({n_col})"
        scaled = logical.scale_nn(scale)
        path = os.path.join(out_dir, f"{name}.png")
        save_png(path, scaled, indexed=True)
        results[name] = {
            "path": path,
            "canvas": scaled,
            "logical": logical,
            "colors": n_col,
        }
    return results
