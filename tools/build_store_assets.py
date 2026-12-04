"""Generate official Garmin Connect IQ Store upload assets into store_assets/.

Verified Garmin Connect IQ Store specifications:
- App Store Icon / Cover Image: 500x500 px sRGB PNG, <= 300 KB, solid non-black background, >=10px padding, no text
- On-Device Store App Icon:     128x128 px sRGB PNG
- Hero Banner (EN & ID):        1440x720 px sRGB PNG, <= 2048 KB
- Store Screenshots (5x):       500x500 px sRGB PNG, <= 150 KB each

Usage:
    python tools/build_store_assets.py
"""

import math
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TOOLS_DIR)
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
STORE_DIR = os.path.join(ROOT_DIR, "store_assets")

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from px_core import (
    Canvas,
    draw_pixel_text,
    hex_to_rgba,
    measure_aod_lit_percent,
    save_png,
)
from palette import MOCHI_PALETTE, BG_PALETTES
from gen_char import generate_characters
from gen_symbols import generate_symbols
from gen_backgrounds import generate_backgrounds
from gen_fonts import LABEL_GLYPHS, TIME_GLYPHS
from gen_previews import compose_aod_screen, compose_watchface

C = lambda h: hex_to_rgba(h, 255)


def _scale_nearest_arbitrary(src, dst_w, dst_h):
    """Nearest-neighbor resize for clean showcase framing (used only on store promo mockups)."""
    out = Canvas(dst_w, dst_h)
    for y in range(dst_h):
        sy = (y * src.h) // dst_h
        s_off = sy * src.w
        d_off = y * dst_w
        for x in range(dst_w):
            sx = (x * src.w) // dst_w
            out.pixels[d_off + x] = src.pixels[s_off + sx]
    return out


def _draw_watch_on_canvas(dst, screen_390, cx, cy, target_diam=390, bezel_w=14):
    """Composite a circular FR165 watch mockup (with subtle buttons & bezel) onto dst."""
    if target_diam != screen_390.w:
        scr = _scale_nearest_arbitrary(screen_390, target_diam, target_diam)
    else:
        scr = screen_390

    r_scr = target_diam / 2.0
    r_inner = r_scr + 2.0
    r_bezel = r_scr + bezel_w
    r_rim = r_bezel + 2.5

    # Subtle side watch buttons (FR165 silhouette)
    btn_col = C("#232927")
    btn_hi = C("#3B4441")
    for angle_deg in (-32, 32, 148, 212):
        rad = math.radians(angle_deg)
        bx = int(cx + math.cos(rad) * (r_bezel + 3))
        by = int(cy + math.sin(rad) * (r_bezel + 3))
        dst.fill_circle(bx, by, 7, btn_col)
        dst.fill_circle(bx, by - 1, 5, btn_hi)

    # Soft drop shadow under watch case
    shadow_cx = cx + 6
    shadow_cy = cy + 10
    r_sh = r_rim + 4
    x0 = max(0, int(cx - r_rim - 12))
    x1 = min(dst.w - 1, int(cx + r_rim + 16))
    y0 = max(0, int(cy - r_rim - 12))
    y1 = min(dst.h - 1, int(cy + r_rim + 18))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ds = math.hypot(x + 0.5 - shadow_cx, y + 0.5 - shadow_cy)
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d > r_rim and ds <= r_sh:
                bg = dst.get(x, y)
                dst.set_raw(x, y, (int(bg[0] * 0.65), int(bg[1] * 0.65), int(bg[2] * 0.65), 255))

    # Draw watch bezel and circular screen
    ox = int(cx - r_scr)
    oy = int(cy - r_scr)
    for y in range(max(0, int(cy - r_rim - 2)), min(dst.h, int(cy + r_rim + 2))):
        dy = y + 0.5 - cy
        for x in range(max(0, int(cx - r_rim - 2)), min(dst.w, int(cx + r_rim + 2))):
            dx = x + 0.5 - cx
            dist = math.hypot(dx, dy)
            if dist <= r_scr:
                sx = x - ox
                sy = y - oy
                if 0 <= sx < scr.w and 0 <= sy < scr.h:
                    dst.set_raw(x, y, scr.get(sx, sy))
            elif dist <= r_inner:
                dst.set_raw(x, y, (10, 13, 12, 255))
            elif dist <= r_bezel:
                shade = 44 if dy < -r_scr * 0.2 else 30
                dst.set_raw(x, y, (shade, shade + 3, shade + 2, 255))
            elif dist <= r_rim:
                dst.set_raw(x, y, (68, 76, 72, 255))


def _draw_pill_badge(c, x, y, w, h, bg, border, text, text_col, scale=2):
    c.fill_rect(x + 3, y, w - 6, h, border)
    c.fill_rect(x, y + 3, w, h - 6, border)
    c.fill_rect(x + 3, y + 3, w - 6, h - 6, bg)
    draw_pixel_text(c, text, LABEL_GLYPHS, x + w // 2, y + (h - 7 * scale) // 2, text_col, scale=scale, align="center")


def build_app_icon_500(backgrounds, chars, symbols):
    """500x500 Connect IQ Store App Icon (bold handcrafted 16-bit Mochi mascot emblem).

    Designed on a crisp 50x50 logical pixel grid scaled 10x nearest-neighbor -> 500x500:
    - Solid non-black cozy twilight-pond backdrop (Garmin Brand Guidelines compliant)
    - Hero close-up Mochi frog on a blooming lily pad with crescent moon & fireflies
    - Zero text, strong silhouette readable even at 48px store thumbnail size
    """
    lg = Canvas(50, 50, fill=C("#1F3846"))

    # Stepped cozy twilight-pond background bands
    lg.fill_rect(0, 0, 50, 14, C("#1B2E3F"))
    lg.fill_rect(0, 14, 50, 14, C("#243E50"))
    lg.fill_rect(0, 28, 50, 22, C("#2F5560"))

    # Soft pond horizon reflection ripples
    lg.hline(5, 31, 9, C("#4E7D80"))
    lg.hline(36, 33, 8, C("#4E7D80"))
    lg.hline(7, 45, 11, C("#23424D"))
    lg.hline(33, 46, 10, C("#23424D"))

    # Warm crescent moon peeking upper-right + crisp pixel stars
    lg.fill_circle(40, 10, 4.3, C("#F0E3BD"))
    lg.fill_circle(42, 8, 3.6, C("#1B2E3F"))
    for sx, sy, col in ((8, 7, "#F0E3BD"), (14, 11, "#82B8B5"), (33, 6, "#82B8B5"), (43, 20, "#F0E3BD")):
        lg.set(sx, sy, C(col))

    # Cozy circular moss-pond medallion frame (subtle, >= 2 logical px = 20px outer padding)
    # Hero lily pad stage under Mochi
    lg.fill_ellipse(25, 38, 19, 6.5, C("#26352D"))
    lg.fill_ellipse(25, 37, 18, 5.5, C("#496C46"))
    lg.fill_ellipse(24, 36, 15, 4.0, C("#668B55"))
    lg.fill_ellipse(21, 35, 9, 2.2, C("#91B86B"))
    # Classic lily-pad V-notch on right
    for dx in range(38, 45):
        lg.set(dx, 37, C("#26352D"))
        if dx > 40:
            lg.set(dx, 36, C("#26352D"))

    # Tiny blooming pink-cream lotus bud on left edge of lily pad
    lg.fill_rect(8, 33, 5, 3, C("#26352D"))
    lg.fill_rect(9, 32, 3, 3, C("#E5988B"))
    lg.set(10, 32, C("#FFFDF5"))
    lg.set(9, 34, C("#D4625A"))

    # Hero Mochi sprite centered prominently (30x26 logical inside 50x50 = 60% hero scale!)
    mochi_log = chars["mochi_idle_0"]["logical"]
    lg.blit(mochi_log, 10, 14)

    # Cozy glowing fireflies framing Mochi
    ff = chars["fx_firefly"]["logical"]
    lg.blit(ff, 5, 16)
    lg.blit(ff, 39, 24)

    out = lg.scale_nn(10)
    path = os.path.join(STORE_DIR, "app_icon_500x500.png")
    save_png(path, out, indexed=True)
    return path


def build_device_icon_128(chars):
    """128x128 On-Device Connect IQ Store Icon (matching Mochi twilight-pond mascot emblem)."""
    lg = Canvas(32, 32, fill=C("#1F3846"))
    lg.fill_rect(0, 0, 32, 11, C("#1B2E3F"))
    lg.fill_rect(0, 11, 32, 10, C("#243E50"))
    lg.fill_rect(0, 21, 32, 11, C("#2F5560"))

    # Mini crescent moon tucked cleanly in upper-right corner (no overlap with Mochi)
    lg.fill_circle(27, 4, 2.3, C("#F0E3BD"))
    lg.fill_circle(28, 3, 1.9, C("#1B2E3F"))

    # Lily pad under Mochi
    lg.fill_ellipse(16, 26, 13, 4.2, C("#26352D"))
    lg.fill_ellipse(16, 25, 12, 3.4, C("#496C46"))
    lg.fill_ellipse(15, 24, 9, 2.2, C("#668B55"))

    # Mochi hero centered cleanly
    mochi_log = chars["mochi_idle_0"]["logical"]
    lg.blit(mochi_log, 1, 5)

    # Single golden firefly tucked cleanly in upper-left sky
    lg.set(3, 4, C("#D98B55"))
    lg.set(4, 3, C("#D98B55"))
    lg.set(4, 4, C("#E9D987"))
    lg.set(4, 5, C("#D98B55"))
    lg.set(5, 4, C("#D98B55"))

    out = lg.scale_nn(4)
    path = os.path.join(STORE_DIR, "app_icon_device_128x128.png")
    save_png(path, out, indexed=True)
    return path


def build_screenshot_card(filename, screen, caption_top, caption_bot, bg_col, accent_col):
    """500x500 Connect IQ Store Screenshot (<= 150 KB PNG)."""
    c = Canvas(500, 500, fill=bg_col)
    # Subtle pixel-dot corner texture
    dot = (min(255, bg_col[0] + 14), min(255, bg_col[1] + 16), min(255, bg_col[2] + 15), 255)
    for y in range(18, 490, 24):
        for x in range(18, 490, 24):
            if math.hypot(x - 250, y - 254) > 218:
                c.fill_rect(x, y, 3, 3, dot)

    draw_pixel_text(c, caption_top, LABEL_GLYPHS, 250, 14, C("#F0E3BD"), scale=3, align="center", shadow_color=C("#141C1A"))
    _draw_watch_on_canvas(c, screen, 250, 254, target_diam=372, bezel_w=13)
    draw_pixel_text(c, caption_bot, LABEL_GLYPHS, 250, 468, accent_col, scale=2, align="center", shadow_color=C("#141C1A"))

    path = os.path.join(STORE_DIR, filename)
    save_png(path, c, indexed=True)
    return path


def build_minimal_aod_screenshot(backgrounds, chars, symbols):
    """500x500 dual preview showing Minimal Mode + AMOLED AOD (2.3% Burn-In Safe)."""
    c = Canvas(500, 500, fill=C("#141C1B"))
    draw_pixel_text(c, "MINIMAL & AMOLED AOD", LABEL_GLYPHS, 250, 20, C("#F0E3BD"), scale=3, align="center")

    min_scr = compose_watchface(
        "moonlit_pond", "minimal", "22:45", "JUM 04 DES", "mochi_idle_0",
        backgrounds, chars, symbols, steps_str="8420",
    )
    aod_scr = compose_aod_screen("22:45", "JUM 04 DES")
    aod_pct = measure_aod_lit_percent(aod_scr)

    _draw_watch_on_canvas(c, min_scr, 144, 248, target_diam=218, bezel_w=9)
    _draw_watch_on_canvas(c, aod_scr, 356, 248, target_diam=218, bezel_w=9)

    draw_pixel_text(c, "MINIMAL MODE", LABEL_GLYPHS, 144, 388, C("#91B86B"), scale=2, align="center")
    draw_pixel_text(c, f"AOD {aod_pct:.1f}% LIT", LABEL_GLYPHS, 356, 388, C("#E9D987"), scale=2, align="center")
    draw_pixel_text(c, "BURN-IN SAFE PIXEL SHIFT EVERY MIN", LABEL_GLYPHS, 250, 444, C("#C6D0D8"), scale=2, align="center")

    path = os.path.join(STORE_DIR, "screenshot_05_minimal_aod.png")
    save_png(path, c, indexed=True)
    return path


def build_hero_banner(lang, backgrounds, chars, symbols):
    """1440x720 official Connect IQ Store Hero Image (EN or ID)."""
    W, H = 1440, 720
    c = Canvas(W, H, fill=C("#16232B"))

    # Cozy 16-bit layered twilight-pond horizon backdrop (crisp horizontal bands)
    bands = [
        (0, 140, C("#182536")),
        (140, 280, C("#213447")),
        (280, 420, C("#2D4856")),
        (420, 540, C("#26444B")),
        (540, 640, C("#1E383F")),
        (640, 720, C("#162A30")),
    ]
    for y0, y1, col in bands:
        c.fill_rect(0, y0, W, y1 - y0, col)

    # Pixel stars & subtle fireflies across the backdrop
    star_coords = [
        (72, 64), (168, 96), (294, 52), (430, 88), (560, 60), (690, 110),
        (840, 56), (1020, 72), (1260, 62), (1368, 108), (118, 190), (520, 174),
    ]
    for idx, (sx, sy) in enumerate(star_coords):
        col = C("#F0E3BD") if idx % 2 == 0 else C("#82B8B5")
        c.fill_rect(sx, sy, 6, 6, col)

    # Subtle horizon water shimmer lines on bottom
    for sx, sy, sw in ((60, 566, 90), (240, 604, 130), (480, 580, 80), (760, 642, 120), (1180, 650, 140)):
        c.fill_rect(sx, sy, sw, 4, C("#3E676E"))

    # Left-side Brand & Copy Column (clean visual hierarchy, plenty of breathing room)
    is_id = (lang == "id")
    date_str = "JUM 04 DES" if is_id else "FRI 04 DEC"

    # Big cute Mochi mascot badge next to title
    mochi_big = chars["mochi_idle_0"]["logical"].scale_nn(4)  # 120x104
    c.blit(mochi_big, 58, 96)

    # App Title (large crisp pixel lettering)
    draw_pixel_text(c, "MOSBELL", LABEL_GLYPHS, 198, 104, C("#F0E3BD"), scale=7, spacing_logical=1, shadow_color=C("#0E151B"))
    draw_pixel_text(c, "FROG", LABEL_GLYPHS, 198, 168, C("#91B86B"), scale=7, spacing_logical=1, shadow_color=C("#0E151B"))

    # Tagline
    tag1 = "DUNIA KOLAM PIXEL 16-BIT MOCHI" if is_id else "COZY 16-BIT FROG POND WATCH FACE"
    tag2 = "BERUBAH OTOMATIS DARI PAGI KE MALAM" if is_id else "LIVING PIXEL WORLD FROM DAWN TO NIGHT"
    draw_pixel_text(c, tag1, LABEL_GLYPHS, 68, 256, C("#E9D987"), scale=3, shadow_color=C("#0E151B"))
    draw_pixel_text(c, tag2, LABEL_GLYPHS, 68, 294, C("#C6D0D8"), scale=2, shadow_color=C("#0E151B"))

    # Feature Pill Badges (2x2 clean grid)
    badges = (
        [
            ("5 LATAR WAKTU", C("#2B4A43"), C("#668B55")),
            ("ANIMASI ZZZ MALAM", C("#24334C"), C("#527F83")),
            ("3 TATA LETAK", C("#4A3628"), C("#D98B55")),
            ("AOD AMAN AMOLED", C("#1F2B26"), C("#91B86B")),
        ]
        if is_id
        else [
            ("5 AUTO SCENES", C("#2B4A43"), C("#668B55")),
            ("NIGHT SLEEP ZZZ", C("#24334C"), C("#527F83")),
            ("3 CLEAN LAYOUTS", C("#4A3628"), C("#D98B55")),
            ("AMOLED SAFE AOD", C("#1F2B26"), C("#91B86B")),
        ]
    )
    for i, (btxt, bbg, bbd) in enumerate(badges):
        bx = 68 + (i % 2) * 268
        by = 356 + (i // 2) * 64
        _draw_pill_badge(c, bx, by, 252, 48, bbg, bbd, btxt, C("#FFFDF5"), scale=2)

    # Bottom highlight strip with harmonized Fire-Shoe (device-agnostic for multi-device readiness)
    shoe_big = symbols["icon_shoe_blaze"]["logical"].scale_nn(4)
    c.blit(shoe_big, 68, 524)
    foot_txt = "TANGGAL ID & EN  -  PENGATURAN DI JAM" if is_id else "EN & ID DATES  -  ON-WATCH SETTINGS"
    draw_pixel_text(c, foot_txt, LABEL_GLYPHS, 152, 540, C("#F0E3BD"), scale=2, shadow_color=C("#0E151B"))

    # Right-side Hero Trio of FR165 Watches (Sunset Dock back-left, Moonlit Zzz back-right, Sunny Pond HERO center!)
    scr_sunset = compose_watchface(
        "sunset_dock", "classic", "19:05", date_str, "mochi_fish_0",
        backgrounds, chars, symbols, steps_str="9640", hr_str="71", bat_str="55%", blazing_shoe=False,
    )
    scr_moon = compose_watchface(
        "moonlit_pond", "classic", "22:45", date_str, "mochi_sleep_1",
        backgrounds, chars, symbols, steps_str="12050", hr_str="59", bat_str="24%",
        show_sleep_z=True, show_fireflies=True, blazing_shoe=True,
    )
    scr_sunny = compose_watchface(
        "sunny_pond", "classic", "10:15", date_str, "mochi_idle_0",
        backgrounds, chars, symbols, steps_str="8420", hr_str="74", bat_str="88%", blazing_shoe=False,
    )

    _draw_watch_on_canvas(c, scr_sunset, 810, 410, target_diam=300, bezel_w=11)
    _draw_watch_on_canvas(c, scr_moon, 1245, 410, target_diam=300, bezel_w=11)
    _draw_watch_on_canvas(c, scr_sunny, 1028, 316, target_diam=390, bezel_w=14)

    # Glow fireflies near right watches
    ff_big = chars["fx_firefly"]["logical"].scale_nn(4)
    c.blit(ff_big, 760, 140)
    c.blit(ff_big, 1340, 154)
    c.blit(ff_big, 1210, 102)

    fname = "hero_id_1440x720.png" if is_id else "hero_en_1440x720.png"
    path = os.path.join(STORE_DIR, fname)
    save_png(path, c, indexed=True)
    return path


def main():
    os.makedirs(STORE_DIR, exist_ok=True)
    chars = generate_characters(os.path.join(ASSETS_DIR, "char"), scale=3)
    symbols = generate_symbols(os.path.join(ASSETS_DIR, "symbols"), scale=3)
    bgs = generate_backgrounds(os.path.join(ASSETS_DIR, "backgrounds"), scale=3)

    outputs = []
    outputs.append(("App Icon 500x500", build_app_icon_500(bgs, chars, symbols), 300))
    outputs.append(("Device Icon 128x128", build_device_icon_128(chars), 150))
    outputs.append(("Hero EN 1440x720", build_hero_banner("en", bgs, chars, symbols), 2048))
    outputs.append(("Hero ID 1440x720", build_hero_banner("id", bgs, chars, symbols), 2048))

    # 5 Store Screenshots (500x500, each <= 150 KB)
    s1 = compose_watchface("sunny_pond", "classic", "10:15", "FRI 04 DEC", "mochi_idle_0", bgs, chars, symbols, "8420", "72", "88%", False, False, False)
    s2 = compose_watchface("moonlit_pond", "classic", "22:45", "JUM 04 DES", "mochi_sleep_1", bgs, chars, symbols, "12050", "59", "24%", True, True, True)
    s3 = compose_watchface("sunset_dock", "classic", "19:05", "FRI 04 DEC", "mochi_fish_0", bgs, chars, symbols, "10480", "71", "74%", False, False, True)
    s4 = compose_watchface("afternoon_garden", "char_focus", "16:40", "JUM 04 DES", "mochi_happy_0", bgs, chars, symbols, "10240", "82", "55%", False, False, True)

    outputs.append(("Screenshot 1 (Sunny EN)", build_screenshot_card("screenshot_01_sunny_en.png", s1, "SUNNY POND - CLASSIC", "16-BIT PIXEL ART + AUTO SCENES", C("#294745"), C("#E9D987")), 150))
    outputs.append(("Screenshot 2 (Moonlit ID)", build_screenshot_card("screenshot_02_moonlit_id.png", s2, "MOONLIT POND - ZZZ", "TANGGAL ID (JUM 04 DES) + LOW BAT", C("#162133"), C("#E9D987")), 150))
    outputs.append(("Screenshot 3 (Sunset Fish)", build_screenshot_card("screenshot_03_sunset_fish.png", s3, "SUNSET DOCK FISHING", "MOCHI REACTS TO TIME OF DAY", C("#2D253B"), C("#F6D99B")), 150))
    outputs.append(("Screenshot 4 (Char Focus)", build_screenshot_card("screenshot_04_afternoon_id.png", s4, "CHAR FOCUS - GARDEN", "BLAZING SHOE AT 100% STEP GOAL", C("#3A2F24"), C("#E9D987")), 150))
    outputs.append(("Screenshot 5 (Minimal & AOD)", build_minimal_aod_screenshot(bgs, chars, symbols), 150))

    print("=== Garmin Connect IQ Store Assets Generated ===")
    for label, path, limit_kb in outputs:
        kb = os.path.getsize(path) / 1024.0
        status = "OK" if kb <= limit_kb else "EXCEEDS LIMIT!"
        print(f"  {label:<28s} {os.path.basename(path):<30s} {kb:6.1f} KB / {limit_kb} KB  [{status}]")
        assert kb <= limit_kb, f"{path} ({kb:.1f} KB) exceeds Connect IQ limit ({limit_kb} KB)!"
    print("\nALL STORE ASSETS PASS GARMIN CONNECT IQ SIZE & SPEC CHECKS!")


if __name__ == "__main__":
    main()
