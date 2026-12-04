"""Generate Mochi the Mosbell Frog character sprites (6 poses x 2 frames) + pixel effects.

Logical sprite grid: 30x26 (3x -> 90x78 px), except fishing pose 38x26 (3x -> 114x78 px)
to accommodate the bamboo fishing rod and bobber cleanly.
Every sprite uses <= 15 opaque colors + transparent (4-bit indexed PNG).
"""

import os
from px_core import Canvas, save_png
from palette import MOCHI_PALETTE, MOCHI_FISH_PALETTE, FX_PALETTE


def _make_sprite(rows, palette, scale=3):
    h = len(rows)
    w = max(len(r) for r in rows)
    norm = [r.ljust(w, ".") for r in rows]
    c = Canvas(w, h)
    c.draw_grid(norm, palette, 0, 0)
    return c.scale_nn(scale), c


# ---------------------------------------------------------------------------
# 1. IDLE / SIT (2 frames: frame 0 open glossy eyes, frame 1 cozy blink + breathe)
# ---------------------------------------------------------------------------
MOCHI_IDLE_0 = [
    "..............................",
    "..............................",
    "......OOOOO........OOOOO......",
    ".....OLLLLLO......OLLLLLO.....",
    "....OLHLLWKO..OO..OLHLLWKO....",
    "....OLLLKKKOOLLLLOOLLLKKKO....",
    "....OLLLKKKLLHLLLLLLLLKKKO....",
    ".....OLLGGGLLLLLLLLLLGGGO.....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGOOOOGGGPPGGGO....",
    "....OGGGGGGGGGGGGGGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "....OOGOrRRRRRRRRRRRROGRRRO...",
    "...OOGGGOOCCCCCCCCOOGGGOrRO...",
    "...OGGGGOCCCCCCCCCCOGGGGOOO...",
    "...OGGDGOCCCCCCCCCCOGDGGO.....",
    "...OGDDGOSCCCCCCCCSOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
]

MOCHI_IDLE_1 = [
    "..............................",
    "..............................",
    "..............................",
    "......OOOOO........OOOOO......",
    ".....OLLLLLO......OLLLLLO.....",
    "....OLHLLLLO..OO..OLHLLLLO....",
    "....OLLOOKOOOLLLLOOLLOOKOO....",
    "....OLLGGGGLLHLLLLLLLGGGGO....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGOOOOGGGPPGGGO....",
    "....OGGGGGGGGGGGGGGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "....OOGOrRRRRRRRRRRRROGRRRO...",
    "...OOGGGOOCCCCCCCCOOGGGOrRO...",
    "...OGGGGOCCCCCCCCCCOGGGGOOO...",
    "...OGGDGOCCCCCCCCCCOGDGGO.....",
    "...OGDDGOSCCCCCCCCSOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
]

# ---------------------------------------------------------------------------
# 2. WAKE UP (2 frames: sleepy half-lid -> big morning stretch + cute yawn)
# ---------------------------------------------------------------------------
MOCHI_WAKE_0 = [
    "..............................",
    "..............................",
    "......OOOOO........OOOOO......",
    ".....OLLLLLO......OLLLLLO.....",
    "....OLHLLLLO..OO..OLHLLLLO....",
    "....OLLLLLLOOLLLLOOLLLLLLO....",
    "....OLOOOKKLLHLLLLLLOOOKKO....",
    ".....OLLGGGLLLLLLLLLLGGGO.....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGGGGGGGOOGGGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "...OOGGGOrRRRRRRRRRRROGRRRO...",
    "..OGGGGOOOCCCCCCCCOOGGGOrRO...",
    "..OGGGO..OCCCCCCCCCOGGGGOOO...",
    "...OOO...OCCCCCCCCCOGDGGO.....",
    ".........OSCCCCCCCCOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
]

MOCHI_WAKE_1 = [
    "..............................",
    "..OOO....................OOO..",
    ".OGGGO.OOOOO......OOOOO.OGGGO.",
    ".OGLGGOLLLLLO....OLLLLLOGGLGO.",
    "..OGGGLHLLLLO.OO.OLHLLLGGGGO..",
    "...OGGLLOOKOOLLLLOLLOOKOGGO...",
    "....OGLLGGGGLLHLLLLGGGLGGO....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGOOOOGGGPPGGGO....",
    "....OGGGGGGGOPPPPOGGGGGGGO....",
    ".....OGGGGGGGGOOGGGGGGGGO.....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "....OOGOrRRRRRRRRRRRROGRRRO...",
    "....OGGGOOCCCCCCCCOOGGGOrRO...",
    "....OGGGOCCCCCCCCCCOGGGGOOO...",
    "....OGDGOCCCCCCCCCCOGDGGO.....",
    "....OGDDOSCCCCCCCCSOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
]

# ---------------------------------------------------------------------------
# 3. HOP / EXPLORE (2 frames: crouch prep -> mid-air joyful hop)
# ---------------------------------------------------------------------------
MOCHI_HOP_0 = [
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    ".....OOOOO..........OOOOO.....",
    "....OLLLLLO........OLLLLLO....",
    "...OLHLLWKO...OO...OLHLLWKO...",
    "...OLLLKKKOOOLLLLOOOLLLKKKO...",
    "...OLLLKKKLLLHLLLLLLLLLKKKO...",
    "....OLLGGGGLLLLLLLLLLGGGGO....",
    "...OGGGGGGGGGGLLGGGGGGGGGGO...",
    "..OGGGPPGGGGGGGGGGGGGGPPGGGO..",
    "..OGGGPPGGGGGOOOOGGGGGPPGGGO..",
    "...OORRRRRRRRRRRRRRRRRRRROO...",
    "..OOrRRRRRRRRRRRRRRRRRRRRrRO..",
    "..OOGGOrRRRRRRRRRRRRRRROGRRRO.",
    ".OOGGGGOOCCCCCCCCCCCCOOGGOrRO.",
    ".OGGGDGOCCCCCCCCCCCCCCOGDGGOO.",
    ".OGGDDGOSCCCCCCCCCCCCSOGDDGO..",
    "..OODDDOOSSSSSSSSSSSSOODDDO...",
    "..OODGGGGOOOOOOOOOOOOGGGDOO...",
    "..OOODDDDDO........ODDDDDOOO..",
    ".....OOOOO..........OOOOO.....",
    "..............................",
    "..............................",
]

MOCHI_HOP_1 = [
    "......OOOOO........OOOOO......",
    ".....OLLLLLO......OLLLLLO.....",
    "....OLHLLWKO..OO..OLHLLWKO....",
    "....OLLLKKKOOLLLLOOLLLKKKO....",
    "....OLLLKKKLLHLLLLLLLLKKKO....",
    ".....OLLGGGLLLLLLLLLLGGGO.....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGOOOOGGGPPGGGO....",
    "....OGGGGGGGGGGGGGGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrROO...",
    "...OOGGOrRRRRRRRRRRRROGRRRRO..",
    "..OGGGGOOCCCCCCCCCCOOOGGRrRO..",
    "..OGGGO.OCCCCCCCCCCO..OGGOO...",
    "...OOO..OCCCCCCCCCCO...OOO....",
    "........OSCCCCCCCCSO..........",
    ".......OOSSSSSSSSSSOO.........",
    "......OODGOOOOOOOOGDOO........",
    ".....OODGGO......OGGDOO.......",
    "....OODGGO........OGGDOO......",
    "....OODDO..........ODDOO......",
    ".....OOO............OOO.......",
    "..............................",
    "..............................",
    "..............................",
]

# ---------------------------------------------------------------------------
# 4. SLEEP / NAP (2 frames: cozy curled round loaf frog, gentle breathe)
# ---------------------------------------------------------------------------
MOCHI_SLEEP_0 = [
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    ".........OOOOOOOOOOOO.........",
    ".......OOLLLLLLLLLLLLOO.......",
    ".....OOLLHLLLLLLLLLLGGLOO.....",
    "....OLLGGGLLLLLLLLGGGGGGGO....",
    "...OGGGGGGGGGGGGGGGGGGGGGGO...",
    "...OGGGOOGGGGGGGGGGOOGGGGGO...",
    "..OGGGGOOOGGGGGGGGOOOGGGGGGO..",
    "..OGGGPPGGGGGGGGGGGGPPGGGGGO..",
    "..OGGGGGGGGOOORRRRRRGGGGGGGO..",
    "..OGGGGGGORRRRRRRRRRROGGGGGO..",
    "..OGGDDGORrRRRRRRRRRRrOGGDGO..",
    "...OGDDGOOCCCCCCCCCCOOOGDGO...",
    "...OODDGOCCCCCCCCCCCCOGDDOO...",
    "....OODDOSCCCCCCCCCCSOODDO....",
    ".....OODDOSSSSSSSSSSODDOO.....",
    "......OOOOOOOOOOOOOOOOOO......",
    "..............................",
    "..............................",
    "..............................",
]

MOCHI_SLEEP_1 = [
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    "..............................",
    ".........OOOOOOOOOOOO.........",
    ".......OOLLLLLLLLLLLLOO.......",
    ".....OOLLHLLLLLLLLLLGGLOO.....",
    "....OLLGGGLLLLLLLLGGGGGGGO....",
    "...OGGGGGGGGGGGGGGGGGGGGGGO...",
    "...OGGGOOGGGGGGGGGGOOGGGGGO...",
    "..OGGGGOOOGGGGGGGGOOOGGGGGGO..",
    "..OGGGPPGGGGGGGGGGGGPPGGGGGO..",
    "..OGGGGGGGGOOORRRRRRGGGGGGGO..",
    "..OGGGGGGORRRRRRRRRRROGGGGGO..",
    "..OGGDDGORrRRRRRRRRRRrOGGDGO..",
    "..OGGDDGOOCCCCCCCCCCOOOGGDGO..",
    "...OGDDGOCCCCCCCCCCCCOGDDGO...",
    "...OODDGOCCCCCCCCCCCCOGDDOO...",
    "....OODDOSCCCCCCCCCCSOODDO....",
    ".....OODDOSSSSSSSSSSODDOO.....",
    "......OOOOOOOOOOOOOOOOOO......",
    "..............................",
    "..............................",
    "..............................",
]

# ---------------------------------------------------------------------------
# 5. HAPPY / SURPRISE (frame 0 beaming happy arms up, frame 1 wide-eye surprise!)
# ---------------------------------------------------------------------------
MOCHI_HAPPY_0 = [
    "..............................",
    "..OOO....................OOO..",
    ".OGGGO..OOOOO....OOOOO..OGGGO.",
    ".OGLGGOOLLLLLO..OLLLLLOOGGLGO.",
    "..OGGGLHLLOOLLOOLLOOLLLHGGGO..",
    "...OGGLLLOLLOLLLLLOLLOLGGGO...",
    "....OGLLGGGGLLHLLLLGGGLGGO....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGOOOOGGGPPGGGO....",
    "....OGGGGGGGOPPPPOGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "....OOGOrRRRRRRRRRRRROGRRRO...",
    "....OGGGOOCCCCCCCCOOGGGOrRO...",
    "....OGGGOCCCCCCCCCCOGGGGOOO...",
    "....OGDGOCCCCCCCCCCOGDGGO.....",
    "....OGDDOSCCCCCCCCSOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
    "..............................",
]

MOCHI_HAPPY_1 = [
    "..............OO..............",
    "..............OO..............",
    "......OOOOO...OO...OOOOO......",
    ".....OLLLLLO......OLLLLLO.....",
    "....OLWWKKKO..OO..OLWWKKKO....",
    "....OLWKKKKOOLLLLOOLWKKKKO....",
    "....OLKKKKKLLHLLLLLLKKKKKO....",
    ".....OLLGGGLLLLLLLLLLGGGO.....",
    ".....OGGGGGGGLLLLGGGGGGGO.....",
    "....OGGGPPGGGGGGGGGGPPGGGO....",
    "....OGGGPPGGGGOOGGGGPPGGGO....",
    "....OGGGGGGGOPPPPOGGGGGGGO....",
    ".....OORRRRRRRRRRRRRRRROO.....",
    "....OOrRRRRRRRRRRRRRRRRrRO....",
    "....OOGOrRRRRRRRRRRRROGRRRO...",
    "...OOGGGOOCCCCCCCCOOGGGOrRO...",
    "...OGGGGOCCCCCCCCCCOGGGGOOO...",
    "...OGGDGOCCCCCCCCCCOGDGGO.....",
    "...OGDDGOSCCCCCCCCSOGDDGO.....",
    "....OODDOOSSSSSSSSOODDOO......",
    "....OODGGOOOOOOOOOOGGDOO......",
    "...OODGGGDO......ODGGGDDO.....",
    "...OOODDDDO......ODDDDOOO.....",
    "......OOOO........OOOO........",
    "..............................",
    "..............................",
]

# ---------------------------------------------------------------------------
# 6. FISH (44x28 logical -> 132x84 px: Mochi on dock casting rod out into open pond water!)
# ---------------------------------------------------------------------------
MOCHI_FISH_0 = [
    "............................................",
    ".......................................BO...",
    "......OOOOO........OOOOO..............B..F..",
    ".....OLLLLLO......OLLLLLO............B...F..",
    "....OLHLLWKO..OO..OLHLLWKO..........B....F..",
    "....OLLLKKKOOLLLLOOLLLKKKO.........B.....F..",
    "....OLLLKKKLLHLLLLLLLLKKKO........B......F..",
    ".....OLLGGGLLLLLLLLLLGGGO........B.......F..",
    ".....OGGGGGGGLLLLGGGGGGGO.......B........F..",
    "....OGGGPPGGGGGGGGGGPPGGGO.....B.........F..",
    "....OGGGPPGGGOOOOGGGPPGGGO....B..........F..",
    "....OGGGGGGGGGGGGGGGGGGGGO...B...........F..",
    ".....OORRRRRRRRRRRRRRRROO...B............F..",
    "....OOrRRRRRRRRRRRRRRRRrRO.B.............F..",
    "....OOGOrRRRRRRRRRRRROGBROB..............F..",
    "...OOGGGOOCCCCCCCCOOGGGGOO...............F..",
    "...OGGGGOCCCCCCCCCCOGGGGO................F..",
    "...OGGDGOCCCCCCCCCCOGDGGO................F..",
    "...OGDDGOSCCCCCCCCSOGDDGO................F..",
    "....OODDOOSSSSSSSSOODDOO.................F..",
    "....OODGGOOOOOOOOOOGGDOO.................F..",
    "...OODGGGDO......ODGGGDDO................F..",
    "...OOODDDDO......ODDDDOOO................F..",
    "......OOOO........OOOO...................F..",
    "........................................ObO.",
    "........................................OWO.",
    "......................................FF.O.F",
    ".......................................FFFF.",
]

MOCHI_FISH_1 = [
    "............................................",
    "............................................",
    "......OOOOO........OOOOO....................",
    ".....OLLLLLO......OLLLLLO............BBBO...",
    "....OLHLLWKO..OO..OLHLLWKO..........B....F..",
    "....OLLLKKKOOLLLLOOLLLKKKO.........B.....F..",
    "....OLLLKKKLLHLLLLLLLLKKKO........B......F..",
    ".....OLLGGGLLLLLLLLLLGGGO........B.......F..",
    ".....OGGGGGGGLLLLGGGGGGGO.......B........F..",
    "....OGGGPPGGGGGGGGGGPPGGGO.....B.........F..",
    "....OGGGPPGGGOOOOGGGPPGGGO....B..........F..",
    "....OGGGGGGGGGGGGGGGGGGGGO...B...........F..",
    ".....OORRRRRRRRRRRRRRRROO...B............F..",
    "....OOrRRRRRRRRRRRRRRRRrRO.B.............F..",
    "....OOGOrRRRRRRRRRRRROGBROB..............F..",
    "...OOGGGOOCCCCCCCCOOGGGGOO...............F..",
    "...OGGGGOCCCCCCCCCCOGGGGO................F..",
    "...OGGDGOCCCCCCCCCCOGDGGO................F..",
    "...OGDDGOSCCCCCCCCSOGDDGO................F..",
    "....OODDOOSSSSSSSSOODDOO.................F..",
    "....OODGGOOOOOOOOOOGGDOO.................F..",
    "...OODGGGDO......ODGGGDDO................F..",
    "...OOODDDDO......ODDDDOOO................F..",
    "......OOOO........OOOO...................F..",
    "........................................F.F.",
    ".......................................FObOF",
    "......................................FFOWOF",
    ".......................................FFOO.",
]

# ---------------------------------------------------------------------------
# PIXEL EFFECTS (Sleep Z small & large, Firefly, Water Ripple)
# ---------------------------------------------------------------------------
FX_SLEEP_Z_SM = [
    "OOOOOO",
    "OWWWYO",
    "OOOYOO",
    "OOYOOO",
    "OYWWYO",
    "OOOOOO",
]

FX_SLEEP_Z_LG = [
    "OOOOOOOO",
    "OWWWWWYO",
    "OOOOOYOO",
    "OOOOYOOO",
    "OOOYOOOO",
    "OOYOOOOO",
    "OYWWWWYO",
    "OOOOOOOO",
]

FX_FIREFLY = [
    "..R..",
    ".RYR.",
    "RYWYR",
    ".RYR.",
    "..R..",
]

FX_RIPPLE = [
    "....BBBBBB....",
    "..BA......AB..",
    ".B...AAAA...B.",
    "....BBBBBB....",
]


def generate_characters(out_dir, scale=3):
    """Generate all Mochi sprites and effect PNGs into out_dir. Returns dict of (scaled, logical) Canvas."""
    os.makedirs(out_dir, exist_ok=True)
    specs = {
        "mochi_idle_0": (MOCHI_IDLE_0, MOCHI_PALETTE),
        "mochi_idle_1": (MOCHI_IDLE_1, MOCHI_PALETTE),
        "mochi_wake_0": (MOCHI_WAKE_0, MOCHI_PALETTE),
        "mochi_wake_1": (MOCHI_WAKE_1, MOCHI_PALETTE),
        "mochi_hop_0": (MOCHI_HOP_0, MOCHI_PALETTE),
        "mochi_hop_1": (MOCHI_HOP_1, MOCHI_PALETTE),
        "mochi_sleep_0": (MOCHI_SLEEP_0, MOCHI_PALETTE),
        "mochi_sleep_1": (MOCHI_SLEEP_1, MOCHI_PALETTE),
        "mochi_happy_0": (MOCHI_HAPPY_0, MOCHI_PALETTE),
        "mochi_happy_1": (MOCHI_HAPPY_1, MOCHI_PALETTE),
        "mochi_fish_0": (MOCHI_FISH_0, MOCHI_FISH_PALETTE),
        "mochi_fish_1": (MOCHI_FISH_1, MOCHI_FISH_PALETTE),
        "fx_sleep_z_sm": (FX_SLEEP_Z_SM, FX_PALETTE),
        "fx_sleep_z_lg": (FX_SLEEP_Z_LG, FX_PALETTE),
        "fx_firefly": (FX_FIREFLY, FX_PALETTE),
        "fx_ripple": (FX_RIPPLE, FX_PALETTE),
    }

    results = {}
    for name, (rows, pal) in specs.items():
        scaled, logical = _make_sprite(rows, pal, scale=scale)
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
    return results
