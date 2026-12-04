"""Export approved pixel-art assets from assets/ into Connect IQ resources/.

Automatically generates:
- resources/drawables/*.png (including exact 54x54 FR165 launcher_icon.png)
- resources/drawables/drawables.xml with dithering="none" and explicit 4-bit <palette>
- resources/fonts/*.fnt + *.png and resources/fonts/fonts.xml
"""

import os
import shutil
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TOOLS_DIR)
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
RES_DIR = os.path.join(ROOT_DIR, "resources")

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from px_core import rgba_to_hex, save_png
from gen_char import generate_characters
from gen_symbols import generate_symbols, _make_launcher_icon
from gen_backgrounds import generate_backgrounds


def _to_id(name):
    parts = name.split("_")
    return "".join(p.capitalize() for p in parts)


def _palette_xml(canvas, disable_transparency=False):
    colors = canvas.unique_opaque_colors()
    dt = "true" if disable_transparency else "false"
    lines = [f'        <palette disableTransparency="{dt}">']
    for rgb in colors:
        lines.append(f"            <color>{rgba_to_hex(rgb)}</color>")
    lines.append("        </palette>")
    return "\n".join(lines)


def main():
    draw_dir = os.path.join(RES_DIR, "drawables")
    font_dir = os.path.join(RES_DIR, "fonts")
    os.makedirs(draw_dir, exist_ok=True)
    os.makedirs(font_dir, exist_ok=True)

    # Re-read/build canvases deterministically in memory so palettes are 100% exact
    chars = generate_characters(os.path.join(ASSETS_DIR, "char"), scale=3)
    symbols = generate_symbols(os.path.join(ASSETS_DIR, "symbols"), scale=3)
    bgs = generate_backgrounds(os.path.join(ASSETS_DIR, "backgrounds"), scale=3)

    entries = []

    # 1. Exact 54x54 launcher icon for FR165 (verified from compiler.json -> zero warnings!)
    launcher_54 = _make_launcher_icon(54)
    l_path = os.path.join(draw_dir, "launcher_icon.png")
    save_png(l_path, launcher_54, indexed=True)
    entries.append(
        '    <bitmap id="LauncherIcon" filename="launcher_icon.png" dithering="none" packingFormat="default">\n'
        + _palette_xml(launcher_54, disable_transparency=False)
        + "\n    </bitmap>"
    )

    # 2. Five opaque 390x390 backgrounds
    for name, info in bgs.items():
        dst = os.path.join(draw_dir, f"{name}.png")
        shutil.copy2(info["path"], dst)
        bid = _to_id(name)
        entries.append(
            f'    <bitmap id="{bid}" filename="{name}.png" dithering="none" packingFormat="default">\n'
            + _palette_xml(info["logical"], disable_transparency=True)
            + "\n    </bitmap>"
        )

    # 3. Character poses & FX (all transparent 4-bit indexed)
    for name, info in chars.items():
        dst = os.path.join(draw_dir, f"{name}.png")
        shutil.copy2(info["path"], dst)
        bid = _to_id(name)
        entries.append(
            f'    <bitmap id="{bid}" filename="{name}.png" dithering="none" packingFormat="default">\n'
            + _palette_xml(info["logical"], disable_transparency=False)
            + "\n    </bitmap>"
        )

    # 4. UI Symbols (harmonized fire-shoe, blaze shoe, heart, fire cal, battery)
    needed_symbols = [
        "icon_shoe_steps",
        "icon_shoe_blaze",
        "icon_heart",
        "icon_fire_cal",
        "icon_battery_low",
        "icon_battery_mid",
        "icon_battery_high",
    ]
    for name in needed_symbols:
        info = symbols[name]
        dst = os.path.join(draw_dir, f"{name}.png")
        shutil.copy2(info["path"], dst)
        bid = _to_id(name)
        entries.append(
            f'    <bitmap id="{bid}" filename="{name}.png" dithering="none" packingFormat="default">\n'
            + _palette_xml(info["logical"], disable_transparency=False)
            + "\n    </bitmap>"
        )

    drawables_xml = (
        '<drawables xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xsi:noNamespaceSchemaLocation="https://developer.garmin.com/downloads/connect-iq/resources.xsd">\n'
        + "\n".join(entries)
        + "\n</drawables>\n"
    )
    with open(os.path.join(draw_dir, "drawables.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(drawables_xml)

    # 5. Copy BMFonts (.fnt + .png)
    src_fonts = os.path.join(ASSETS_DIR, "fonts")
    for fname in os.listdir(src_fonts):
        if fname.endswith(".fnt") or fname.endswith(".png"):
            shutil.copy2(os.path.join(src_fonts, fname), os.path.join(font_dir, fname))

    fonts_xml = """<fonts xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="https://developer.garmin.com/downloads/connect-iq/resources.xsd">
    <font id="MosbellTimeFont" filename="mosbell_time_390.fnt" antialias="false" filter="0123456789:"/>
    <font id="MosbellTimeAodFont" filename="mosbell_time_aod_390.fnt" antialias="false" filter="0123456789:"/>
    <font id="MosbellLabelFont" filename="mosbell_label_390.fnt" antialias="false" filter="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:/%-.,! "/>
</fonts>
"""
    with open(os.path.join(font_dir, "fonts.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fonts_xml)

    print(f"Exported {len(entries)} drawables + 3 BMFonts into {RES_DIR}")


if __name__ == "__main__":
    main()
