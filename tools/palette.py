"""Master hue-shifted 16-bit palettes for Mosbell Frog.

Every asset and background stays <= 15 opaque colors (+ optional transparent)
so Garmin Connect IQ stores them cleanly as 4-bit indexed bitmaps with dithering="none".
"""

from px_core import hex_to_rgba

C = lambda h: hex_to_rgba(h, 255)

# Core Mosbell Frog Character Palette (12 colors + transparent = 13 <= 16)
MOCHI_PALETTE = {
    "O": C("#26352D"),  # Deep Moss Outline
    "D": C("#496C46"),  # Frog Shadow Green
    "G": C("#668B55"),  # Moss Green Base
    "L": C("#91B86B"),  # Frog Light Green
    "H": C("#BDD684"),  # Frog Highlight
    "S": C("#D5C392"),  # Warm Cream Shadow
    "C": C("#F0E3BD"),  # Warm Cream Belly
    "P": C("#E5988B"),  # Soft Blush Cheek
    "r": C("#AE5936"),  # Scarf Shadow Orange
    "R": C("#D98B55"),  # Scarf Warm Orange
    "K": C("#19221D"),  # Eye Pupil
    "W": C("#FFFDF5"),  # Eye Sparkle / Bright Cream
}

# Fishing prop extras (shares outline/scarf/cream to stay <= 15 colors total)
MOCHI_FISH_PALETTE = {
    **MOCHI_PALETTE,
    "B": C("#8A6243"),  # Bamboo Rod
    "b": C("#C45335"),  # Bobber Red
    "F": C("#82B8B5"),  # Water Splash / Line
}

# Effects Palette (Sleep Z, Fireflies, Ripples, Bubbles)
FX_PALETTE = {
    "O": C("#26352D"),
    "Y": C("#E9D987"),  # Firefly / Z Gold
    "W": C("#F5EED6"),  # Z Cream Highlight
    "R": C("#D98B55"),  # Warm Firefly Halo
    "A": C("#82B8B5"),  # Ripple Light
    "B": C("#527F83"),  # Ripple Mid
}

# UI/UX Harmonized Symbols Palette (Shoe from ref/images.jpg adapted to Mosbell Frog palette!)
SYMBOL_PALETTE = {
    "O": C("#233638"),  # Deep Pond Outline
    "N": C("#355B65"),  # Shoe Deep Pond Teal (shadow)
    "T": C("#527F83"),  # Shoe Pond Teal (base)
    "A": C("#7FB7B3"),  # Shoe Bright Aqua-Mist (highlight)
    "B": C("#A8DBD4"),  # Shoe Specular Highlight
    "C": C("#F0E3BD"),  # Warm Cream Midsole / Laces
    "S": C("#C9BA92"),  # Cream Sole Shadow
    "M": C("#8C9A96"),  # Heel Metallic Trim
    "F": C("#C45335"),  # Flame Outer Terracotta-Red
    "R": C("#D98B55"),  # Flame Mid Warm Orange
    "Y": C("#E9D987"),  # Flame Core Firefly Gold
    "W": C("#FFFDF5"),  # Sparkle / Brightest Core
    "H": C("#D4625A"),  # Heart / Coral Accent
    "h": C("#9E3F3B"),  # Heart Shadow
    "G": C("#7EB068"),  # Battery / Positive Moss Green
}

# UI Text / HUD Colors per Scene (high contrast for circular AMOLED)
SCENE_UI_STYLE = {
    "misty_morning": {
        "time": C("#FFFDF5"),
        "shadow": C("#26352D"),
        "label": C("#F0E3BD"),
        "accent": C("#E9D987"),
    },
    "sunny_pond": {
        "time": C("#FFFDF5"),
        "shadow": C("#26352D"),
        "label": C("#F4F0E0"),
        "accent": C("#E9D987"),
    },
    "afternoon_garden": {
        "time": C("#FFFDF5"),
        "shadow": C("#3A2B22"),
        "label": C("#F5EED6"),
        "accent": C("#E9D987"),
    },
    "sunset_dock": {
        "time": C("#FFF6E5"),
        "shadow": C("#26232D"),
        "label": C("#F6D99B"),
        "accent": C("#F0B975"),
    },
    "moonlit_pond": {
        "time": C("#F0E3BD"),
        "shadow": C("#131A26"),
        "label": C("#C6D0D8"),
        "accent": C("#E9D987"),
    },
}

# 5 Scene Background Palettes (strictly <= 15 colors each, opaque)
BG_PALETTES = {
    "misty_morning": {
        "sky_top": C("#587878"),
        "sky_mid": C("#7D9E99"),
        "sky_low": C("#A7C2BA"),
        "mist": C("#CEDFD6"),
        "tree_far": C("#466462"),
        "tree_near": C("#354F4B"),
        "bank_dark": C("#496C46"),
        "bank_mid": C("#668B55"),
        "bank_light": C("#8FB56D"),
        "water_deep": C("#355B65"),
        "water_mid": C("#4E7D80"),
        "water_hi": C("#7AA6A3"),
        "hut_dark": C("#583E2E"),
        "hut_mid": C("#866146"),
        "outline": C("#26352D"),
    },
    "sunny_pond": {
        "sky_top": C("#4A8CA8"),
        "sky_mid": C("#72B0C7"),
        "sky_low": C("#A6D1DC"),
        "cloud": C("#F4F0E0"),
        "fol_dark": C("#3D5E3E"),
        "fol_mid": C("#668B55"),
        "fol_light": C("#91B86B"),
        "fol_hi": C("#BDD684"),
        "water_deep": C("#355B65"),
        "water_mid": C("#527F83"),
        "water_hi": C("#82B8B5"),
        "hut_dark": C("#5E3F2C"),
        "hut_mid": C("#8D6244"),
        "flower": C("#E5988B"),
        "outline": C("#26352D"),
    },
    "afternoon_garden": {
        "sky_top": C("#A67F5B"),
        "sky_mid": C("#CFA778"),
        "sky_low": C("#E8C999"),
        "sun_glow": C("#F4E4BE"),
        "fol_dark": C("#42613D"),
        "fol_mid": C("#668B55"),
        "fol_light": C("#91B86B"),
        "fol_hi": C("#BDD684"),
        "water_deep": C("#3B6368"),
        "water_mid": C("#527F83"),
        "earth_dark": C("#664530"),
        "earth_mid": C("#946948"),
        "shroom_red": C("#C45335"),
        "shroom_cap": C("#D98B55"),
        "outline": C("#26352D"),
    },
    "sunset_dock": {
        "sky_top": C("#3B3854"),
        "sky_mid1": C("#6D4A63"),
        "sky_mid2": C("#B2625C"),
        "sky_low": C("#DF8B5E"),
        "sun_gold": C("#F0B975"),
        "sun_core": C("#F6DEA3"),
        "tree_sil": C("#283036"),
        "water_deep": C("#2C3B4D"),
        "water_mid": C("#4A4F66"),
        "water_ref1": C("#B86E56"),
        "water_ref2": C("#E6B06E"),
        "dock_dark": C("#4A3125"),
        "dock_mid": C("#734C38"),
        "dock_hi": C("#9E6D4E"),
        "outline": C("#211E29"),
    },
    "moonlit_pond": {
        "sky_top": C("#141D2B"),
        "sky_mid": C("#1E2C42"),
        "sky_low": C("#2A3D58"),
        "moon": C("#F0E3BD"),
        "star": C("#B8C7D4"),
        "tree_sil": C("#192826"),
        "fol_dark": C("#253D36"),
        "fol_mid": C("#3A5B4B"),
        "water_deep": C("#182B3A"),
        "water_mid": C("#264354"),
        "water_hi": C("#466D78"),
        "hut_dark": C("#291E1B"),
        "hut_mid": C("#44322B"),
        "glow_gold": C("#E9D987"),
        "glow_warm": C("#D98B55"),
    },
}

# AOD Low-Power Colors (AMOLED safe: soft dim moss-cream, no harsh white/blue)
AOD_COLORS = {
    "bg": C("#000000"),
    "time": C("#8DA684"),     # Soft moss gray-green
    "label": C("#6D8267"),    # Dimmer moss for date
    "accent": C("#9E8D5B"),   # Dim warm firefly gold
}
