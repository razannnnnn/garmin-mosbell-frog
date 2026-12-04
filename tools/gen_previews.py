"""Compose full FR165 (390x390) UI/UX watch-face previews and QA contact sheets in assets/previews/."""

import os
from px_core import (
    Canvas,
    apply_round_watch_frame,
    draw_checkerboard,
    draw_pixel_text,
    measure_aod_lit_percent,
    measure_text_width,
    save_png,
)
from palette import AOD_COLORS, MOCHI_PALETTE, SCENE_UI_STYLE, SYMBOL_PALETTE
from gen_fonts import LABEL_GLYPHS, TIME_AOD_GLYPHS, TIME_GLYPHS


def _draw_metrics_bar(screen, y_top, symbols, style, steps_str="8420", hr_str="72", blazing=False, show_second=True):
    """Draw bottom safe-zone metric row featuring the harmonized fire-shoe icon."""
    shoe = symbols["icon_shoe_blaze" if blazing else "icon_shoe_steps"]["canvas"]
    heart = symbols["icon_heart"]["canvas"]

    w_steps_txt = measure_text_width(steps_str, LABEL_GLYPHS, scale=3, spacing_logical=1)
    w_m1 = shoe.w + 6 + w_steps_txt

    if show_second:
        w_hr_txt = measure_text_width(hr_str, LABEL_GLYPHS, scale=3, spacing_logical=1)
        w_m2 = heart.w + 6 + w_hr_txt
        gap = 18
        total_w = w_m1 + gap + w_m2
        x0 = 195 - total_w // 2

        # Metric 1: Fire Shoe + Steps
        screen.blit(shoe, x0, y_top)
        draw_pixel_text(
            screen, steps_str, LABEL_GLYPHS,
            x0 + shoe.w + 6, y_top + 6,
            style["label"], scale=3, spacing_logical=1,
            shadow_color=style["shadow"],
        )

        # Metric 2: Heart + HR
        x1 = x0 + w_m1 + gap
        screen.blit(heart, x1, y_top + 3)
        draw_pixel_text(
            screen, hr_str, LABEL_GLYPHS,
            x1 + heart.w + 6, y_top + 6,
            style["label"], scale=3, spacing_logical=1,
            shadow_color=style["shadow"],
        )
    else:
        x0 = 195 - w_m1 // 2
        screen.blit(shoe, x0, y_top)
        draw_pixel_text(
            screen, steps_str, LABEL_GLYPHS,
            x0 + shoe.w + 6, y_top + 6,
            style["label"], scale=3, spacing_logical=1,
            shadow_color=style["shadow"],
        )


def _draw_battery_top(screen, y_top, symbols, style, pct_str="86%"):
    pct_val = int(pct_str.rstrip("%"))
    if pct_val <= 30:
        bat = symbols["icon_battery_low"]["canvas"]
    elif pct_val <= 69:
        bat = symbols["icon_battery_mid"]["canvas"]
    else:
        bat = symbols["icon_battery_high"]["canvas"]
    w_txt = measure_text_width(pct_str, LABEL_GLYPHS, scale=3, spacing_logical=1)
    total_w = bat.w + 6 + w_txt
    x0 = 195 - total_w // 2
    screen.blit(bat, x0, y_top)
    draw_pixel_text(
        screen, pct_str, LABEL_GLYPHS,
        x0 + bat.w + 6, y_top,
        style["label"], scale=3, spacing_logical=1,
        shadow_color=style["shadow"],
    )


def compose_watchface(
    scene_key,
    layout,
    time_str,
    date_str,
    pose_key,
    backgrounds,
    chars,
    symbols,
    steps_str="8420",
    hr_str="72",
    bat_str="86%",
    show_sleep_z=False,
    show_fireflies=False,
    blazing_shoe=False,
):
    """Render a 390x390 screen canvas matching the exact Connect IQ layout coordinates."""
    style = SCENE_UI_STYLE[scene_key]
    mochi = chars[pose_key]["canvas"]

    if layout == "minimal":
        # Ultra-clean dark moss-slate backdrop with subtle pond floor silhouette
        screen = Canvas(390, 390, fill=(18, 25, 22, 255))
        screen.fill_ellipse(195, 315, 96, 22, (38, 53, 45, 255))
        screen.fill_ellipse(195, 312, 86, 17, (73, 108, 70, 255))
        screen.fill_ellipse(195, 309, 70, 12, (102, 139, 85, 255))

        # Date above time
        draw_pixel_text(
            screen, date_str, LABEL_GLYPHS, 195, 69,
            (182, 200, 174, 255), scale=3, align="center",
        )
        # Centered big crisp digital clock
        draw_pixel_text(
            screen, time_str, TIME_GLYPHS, 195, 108,
            (240, 227, 189, 255), scale=3, spacing_logical=2, align="center",
            shadow_color=(10, 14, 12, 255),
        )
        # Mochi seated peacefully below
        mx = 195 - mochi.w // 2
        my = 236
        screen.blit(mochi, mx, my)
        # Single clean metric with fire shoe
        _draw_metrics_bar(
            screen, 324, symbols,
            {"label": (240, 227, 189, 255), "shadow": (10, 14, 12, 255)},
            steps_str=steps_str, blazing=blazing_shoe, show_second=False,
        )
        return screen

    # Full scene background (Classic, Character Focus, Scene Showcase)
    screen = backgrounds[f"bg_{scene_key}"]["canvas"].copy()

    if layout == "classic":
        _draw_battery_top(screen, 30, symbols, style, bat_str)
        draw_pixel_text(
            screen, time_str, TIME_GLYPHS, 195, 63,
            style["time"], scale=3, spacing_logical=2, align="center",
            shadow_color=style["shadow"], outline_color=style["shadow"],
        )
        draw_pixel_text(
            screen, date_str, LABEL_GLYPHS, 195, 126,
            style["label"], scale=3, align="center",
            shadow_color=style["shadow"],
        )
        mx = 150 if pose_key.startswith("mochi_fish") else (195 - mochi.w // 2)
        my = 222
        screen.blit(mochi, mx, my)
        _draw_metrics_bar(screen, 321, symbols, style, steps_str=steps_str, hr_str=hr_str, blazing=blazing_shoe, show_second=True)

    elif layout == "char_focus":
        # Compact top time + date, Mochi prominently featured with spacious scenery
        draw_pixel_text(
            screen, time_str, TIME_GLYPHS, 195, 48,
            style["time"], scale=3, spacing_logical=2, align="center",
            shadow_color=style["shadow"], outline_color=style["shadow"],
        )
        draw_pixel_text(
            screen, f"{date_str}  {bat_str}", LABEL_GLYPHS, 195, 108,
            style["label"], scale=3, align="center",
            shadow_color=style["shadow"],
        )
        mx = 150 if pose_key.startswith("mochi_fish") else (195 - mochi.w // 2)
        my = 216
        screen.blit(mochi, mx, my)
        _draw_metrics_bar(screen, 327, symbols, style, steps_str=steps_str, blazing=blazing_shoe, show_second=False)

    # Ambient / Signature Effects
    if show_fireflies:
        ff = chars["fx_firefly"]["canvas"]
        for fx, fy in ((96, 174), (276, 186), (138, 240)):
            screen.blit(ff, fx, fy)

    if show_sleep_z:
        z_sm = chars["fx_sleep_z_sm"]["canvas"]
        z_lg = chars["fx_sleep_z_lg"]["canvas"]
        screen.blit(z_sm, 222, 210)
        screen.blit(z_lg, 243, 180)

    return screen


def compose_aod_screen(time_str="22:45", date_str="FRI 04 DEC", shift_x=0, shift_y=0):
    """Render AMOLED-safe Always-On Display (< 10% lit pixels on pure #000000)."""
    screen = Canvas(390, 390, fill=AOD_COLORS["bg"])

    # Thin single-pixel-stroke digital clock
    draw_pixel_text(
        screen, time_str, TIME_AOD_GLYPHS, 195 + shift_x, 144 + shift_y,
        AOD_COLORS["time"], scale=3, spacing_logical=2, align="center",
    )
    # Compact dim date below
    draw_pixel_text(
        screen, date_str, LABEL_GLYPHS, 195 + shift_x, 210 + shift_y,
        AOD_COLORS["label"], scale=3, spacing_logical=1, align="center",
    )
    # Minimal 1-logical-px sleeping frog silhouette outline (super tiny pixel budget!)
    mini_frog = [
        "..###....###..",
        ".#...####...#.",
        "#..##....##..#",
        "#............#",
        ".############.",
    ]
    ox = 195 - (len(mini_frog[0]) * 3) // 2 + shift_x
    oy = 252 + shift_y
    for ry, row in enumerate(mini_frog):
        for rx, ch in enumerate(row):
            if ch == "#":
                screen.fill_rect(ox + rx * 3, oy + ry * 3, 3, 3, AOD_COLORS["accent"])

    return screen


def _build_char_sheet(chars, out_path):
    """Build contact sheet showing every Mochi pose + effect on checkerboard transparency."""
    entries = [
        ("IDLE 0", "mochi_idle_0"), ("IDLE 1", "mochi_idle_1"),
        ("WAKE 0", "mochi_wake_0"), ("WAKE 1", "mochi_wake_1"),
        ("HOP 0", "mochi_hop_0"), ("HOP 1", "mochi_hop_1"),
        ("SLEEP 0", "mochi_sleep_0"), ("SLEEP 1", "mochi_sleep_1"),
        ("HAPPY", "mochi_happy_0"), ("SURPRISE", "mochi_happy_1"),
        ("FISH 0", "mochi_fish_0"), ("FISH 1", "mochi_fish_1"),
        ("Z SM", "fx_sleep_z_sm"), ("Z LG", "fx_sleep_z_lg"),
        ("FIREFLY", "fx_firefly"), ("RIPPLE", "fx_ripple"),
    ]
    cols = 4
    cell_w, cell_h = 156, 132
    pad = 16
    header_h = 42
    W = cols * cell_w + pad * 2
    H = header_h + 4 * cell_h + pad * 2

    sheet = Canvas(W, H, fill=(22, 28, 25, 255))
    draw_pixel_text(sheet, "MOSBELL FROG - MOCHI CHARACTER & FX SHEET", LABEL_GLYPHS, W // 2, 14, (240, 227, 189, 255), scale=2, align="center")

    for i, (label, key) in enumerate(entries):
        col = i % cols
        row = i // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        box = Canvas(cell_w - 12, cell_h - 28)
        draw_checkerboard(box, cell_size=6)
        spr = chars[key]["canvas"]
        # Enlarge tiny FX sprites 2x for inspection clarity
        disp = spr.scale_nn(2) if key.startswith("fx_") else spr
        box.blit(disp, (box.w - disp.w) // 2, (box.h - disp.h) // 2)

        sheet.blit(box, cx + 6, cy)
        sheet.rect_outline(cx + 6, cy, box.w, box.h, (90, 114, 96, 255))
        draw_pixel_text(sheet, label, LABEL_GLYPHS, cx + cell_w // 2, cy + box.h + 6, (233, 217, 135, 255), scale=2, align="center")

    save_png(out_path, sheet, indexed=False)


def _build_symbols_fonts_sheet(symbols, out_path):
    """Build contact sheet for harmonized fire-shoe, UI symbols, palettes, and BMFont specimens."""
    W, H = 680, 520
    sheet = Canvas(W, H, fill=(22, 28, 25, 255))
    draw_pixel_text(sheet, "MOSBELL FROG - SYMBOLS, SHOES & FONTS QA", LABEL_GLYPHS, W // 2, 14, (240, 227, 189, 255), scale=2, align="center")

    # Section 1: Symbols (on checkerboard with clean label spacing)
    sym_items = [
        ("SHOE", "icon_shoe_steps"),
        ("BLAZE", "icon_shoe_blaze"),
        ("HEART", "icon_heart"),
        ("BAT LO", "icon_battery_low"),
        ("BAT MD", "icon_battery_mid"),
        ("BAT HI", "icon_battery_high"),
    ]
    sx = 20
    sy = 48
    for label, key in sym_items:
        bw, bh = 100, 74
        box = Canvas(bw, bh)
        draw_checkerboard(box, cell_size=6)
        spr = symbols[key]["canvas"]
        disp = spr if key == "launcher_icon_60" else spr.scale_nn(1)
        box.blit(disp, (bw - disp.w) // 2, (bh - disp.h) // 2)
        sheet.blit(box, sx, sy)
        sheet.rect_outline(sx, sy, bw, bh, (90, 114, 96, 255))
        draw_pixel_text(sheet, label, LABEL_GLYPHS, sx + bw // 2, sy + bh + 6, (233, 217, 135, 255), scale=2, align="center")
        sx += bw + 8

    # Section 2: Master Swatches (Mochi + Harmonized Shoe)
    draw_pixel_text(sheet, "MOCHI & SHOE HARMONIZED PALETTE", LABEL_GLYPHS, 24, 158, (182, 200, 174, 255), scale=2)
    sw_x = 24
    for col in list(MOCHI_PALETTE.values())[:10] + [SYMBOL_PALETTE["N"], SYMBOL_PALETTE["T"], SYMBOL_PALETTE["A"], SYMBOL_PALETTE["F"], SYMBOL_PALETTE["Y"]]:
        sheet.fill_rect(sw_x, 180, 36, 24, col)
        sheet.rect_outline(sw_x, 180, 36, 24, (12, 16, 14, 255))
        sw_x += 41

    # Section 3: Font Specimens (exact 3x scale as rendered on FR165)
    draw_pixel_text(sheet, "ACTIVE TIME FONT (3X)", LABEL_GLYPHS, 24, 224, (182, 200, 174, 255), scale=2)
    draw_pixel_text(sheet, "01234 56789 : 10:42", TIME_GLYPHS, 24, 248, (255, 253, 245, 255), scale=2, spacing_logical=2, shadow_color=(38, 53, 45, 255))

    draw_pixel_text(sheet, "AOD THIN TIME FONT (3X)", LABEL_GLYPHS, 24, 308, (182, 200, 174, 255), scale=2)
    sheet.fill_rect(20, 330, 640, 56, (0, 0, 0, 255))
    draw_pixel_text(sheet, "01234 56789 : 22:45", TIME_AOD_GLYPHS, 28, 340, AOD_COLORS["time"], scale=2, spacing_logical=2)

    draw_pixel_text(sheet, "LABEL PIXEL FONT (3X)", LABEL_GLYPHS, 24, 404, (182, 200, 174, 255), scale=2)
    draw_pixel_text(sheet, "ABCDEFGHIJKLM NOPQRSTUVWXYZ", LABEL_GLYPHS, 24, 430, (240, 227, 189, 255), scale=3)
    draw_pixel_text(sheet, "FRI 04 DEC  8420  72  86%  100%", LABEL_GLYPHS, 24, 464, (233, 217, 135, 255), scale=3)

    save_png(out_path, sheet, indexed=False)


def generate_previews(out_dir, backgrounds, chars, symbols):
    os.makedirs(out_dir, exist_ok=True)
    report = {}

    # 1. Contact Sheets
    _build_char_sheet(chars, os.path.join(out_dir, "sheet_characters.png"))
    _build_symbols_fonts_sheet(symbols, os.path.join(out_dir, "sheet_symbols_fonts.png"))

    # 2. All 6 Time-of-Day Scenes (Classic Layout)
    scene_specs = [
        ("preview_scene_01_misty", "MISTY MORNING 06:30", "misty_morning", "classic", "06:30", "FRI 04 DEC", "mochi_wake_1", "1240", "64", "94%", False, False, False),
        ("preview_scene_02_sunny", "SUNNY POND 10:15", "sunny_pond", "classic", "10:15", "FRI 04 DEC", "mochi_idle_0", "5380", "76", "88%", False, False, False),
        ("preview_scene_03_noon_nap", "NOON NAP 13:20", "sunny_pond", "classic", "13:20", "FRI 04 DEC", "mochi_sleep_0", "6910", "68", "84%", False, False, False),
        ("preview_scene_04_afternoon", "AFTERNOON 16:40", "afternoon_garden", "classic", "16:40", "FRI 04 DEC", "mochi_hop_1", "10240", "82", "55%", False, False, True),
        ("preview_scene_05_sunset", "SUNSET DOCK 19:05", "sunset_dock", "classic", "19:05", "FRI 04 DEC", "mochi_fish_0", "11480", "71", "74%", False, False, True),
        ("preview_scene_06_moonlit_zzz", "MOONLIT ZZZ 22:45", "moonlit_pond", "classic", "22:45", "FRI 04 DEC", "mochi_sleep_1", "12050", "59", "24%", True, True, True),
    ]

    framed_cards = []
    for fname, title, skey, lay, tstr, dstr, pkey, st, hr, bat, sz, ff, blz in scene_specs:
        scr = compose_watchface(
            skey, lay, tstr, dstr, pkey, backgrounds, chars, symbols,
            steps_str=st, hr_str=hr, bat_str=bat,
            show_sleep_z=sz, show_fireflies=ff, blazing_shoe=blz,
        )
        framed = apply_round_watch_frame(scr, bezel_pad=18, show_safe_ring=False)
        path = os.path.join(out_dir, f"{fname}.png")
        save_png(path, framed, indexed=False)
        framed_cards.append((title, framed))

    # 3. All 3 Layouts Comparison
    layout_specs = [
        ("preview_layout_A_classic", "LAYOUT A: CLASSIC", "sunny_pond", "classic", "10:15", "FRI 04 DEC", "mochi_idle_0", False, False),
        ("preview_layout_B_charfocus", "LAYOUT B: CHAR FOCUS", "afternoon_garden", "char_focus", "16:40", "FRI 04 DEC", "mochi_happy_0", False, False),
        ("preview_layout_C_minimal", "LAYOUT C: MINIMAL", "moonlit_pond", "minimal", "22:45", "FRI 04 DEC", "mochi_idle_0", False, False),
    ]

    for fname, title, skey, lay, tstr, dstr, pkey, sz, ff in layout_specs:
        scr = compose_watchface(
            skey, lay, tstr, dstr, pkey, backgrounds, chars, symbols,
            steps_str="8420", hr_str="72", bat_str="86%",
            show_sleep_z=sz, show_fireflies=ff, blazing_shoe=False,
        )
        framed = apply_round_watch_frame(scr, bezel_pad=18, show_safe_ring=False)
        path = os.path.join(out_dir, f"{fname}.png")
        save_png(path, framed, indexed=False)
        framed_cards.append((title, framed))

    # 4. AMOLED Always-On Display (AOD) + Lit Pixel Audit (< 10%)
    aod_scr = compose_aod_screen("22:45", "FRI 04 DEC", shift_x=0, shift_y=0)
    aod_pct = measure_aod_lit_percent(aod_scr)
    assert aod_pct < 10.0, f"AOD lit pixel ratio {aod_pct:.2f}% violates Garmin 10% limit!"
    aod_framed = apply_round_watch_frame(aod_scr, bezel_pad=18, show_safe_ring=False)
    save_png(os.path.join(out_dir, "preview_aod_lowpower.png"), aod_framed, indexed=False)
    framed_cards.append((f"AOD LOW-POWER ({aod_pct:.1f}%)", aod_framed))
    report["aod_lit_percent"] = aod_pct

    # 5. Master Gallery Board (4 columns x 3 rows = 11 watches + info tile)
    cols = 4
    rows_n = 3
    card_w = 426
    card_h = 462
    pad = 24
    header_h = 64
    W = cols * card_w + (cols + 1) * pad
    H = header_h + rows_n * card_h + (rows_n + 1) * pad

    board = Canvas(W, H, fill=(14, 17, 16, 255))
    draw_pixel_text(
        board,
        "MOSBELL FROG - FR165 (390X390) MASTER DESIGN PREVIEW",
        LABEL_GLYPHS, W // 2, 22, (240, 227, 189, 255), scale=3, align="center",
    )

    for idx, (title, img) in enumerate(framed_cards):
        col = idx % cols
        row = idx // cols
        bx = pad + col * (card_w + pad)
        by = header_h + pad + row * (card_h + pad)
        board.blit(img, bx, by)
        draw_pixel_text(
            board, title, LABEL_GLYPHS,
            bx + card_w // 2, by + card_w + 10,
            (233, 217, 135, 255), scale=2, align="center",
        )

    # 12th slot: Quick Spec Card
    sx = pad + 3 * (card_w + pad)
    sy = header_h + pad + 2 * (card_h + pad) + 40
    board.fill_rect(sx + 16, sy, card_w - 32, 340, (24, 34, 30, 255))
    board.rect_outline(sx + 16, sy, card_w - 32, 340, (102, 139, 85, 255))
    spec_lines = [
        ("MOSBELL FROG", (233, 217, 135, 255)),
        ("TARGET: FR165", (240, 227, 189, 255)),
        ("GRID: 130X130 -> 3X", (182, 200, 174, 255)),
        ("RES: 390X390 AMOLED", (182, 200, 174, 255)),
        ("PALETTE: <=15 / 4-BIT", (182, 200, 174, 255)),
        ("5 SCENES / 3 LAYOUTS", (182, 200, 174, 255)),
        ("6 MOCHI POSES X 2F", (182, 200, 174, 255)),
        ("SHOE: HARMONIZED", (130, 184, 181, 255)),
        (f"AOD LIT: {aod_pct:.2f}% (<10%)", (145, 184, 107, 255)),
        ("PURE PYTHON PIPELINE", (217, 139, 85, 255)),
    ]
    for li, (txt, col) in enumerate(spec_lines):
        draw_pixel_text(board, txt, LABEL_GLYPHS, sx + card_w // 2, sy + 24 + li * 30, col, scale=2, align="center")

    save_png(os.path.join(out_dir, "preview_all_grid.png"), board, indexed=False)
    report["total_previews"] = len(framed_cards) + 3
    return report
