# Mosbell Frog

<p align="center">
  <img src="store_assets/hero_en_1440x720.png" alt="Mosbell Frog Garmin Watch Face" width="100%" />
</p>

<p align="center">
  <strong>A cozy 16-bit pixel-art frog watch face that lives gently along with your day.</strong><br/>
  Built for Garmin Forerunner 165 AMOLED with 5 living pond scenes, expressive animated Mochi poses, 3 clean layouts, bilingual EN/ID dates, and burn-in safe Always-On Display.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Garmin%20Connect%20IQ-007CC3?style=flat-square" alt="Garmin Connect IQ" />
  <img src="https://img.shields.io/badge/Language-Monkey%20C-26352D?style=flat-square" alt="Monkey C" />
  <img src="https://img.shields.io/badge/Min%20API-5.0.0-496C46?style=flat-square" alt="Min API 5.0.0" />
  <img src="https://img.shields.io/badge/Target-Forerunner%20165%20(390x390)-D98B55?style=flat-square" alt="Forerunner 165" />
  <img src="https://img.shields.io/badge/Permissions-None%20Required-668B55?style=flat-square" alt="No Permissions" />
</p>

---

## Preview

<table>
  <tr>
    <td width="50%">
      <img src="store_assets/screenshot_01_sunny_en.png" alt="Sunny Pond — Classic Layout" width="100%" />
    </td>
    <td width="50%">
      <img src="store_assets/screenshot_03_sunset_fish.png" alt="Sunset Dock — Mochi Fishing" width="100%" />
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="store_assets/screenshot_02_moonlit_id.png" alt="Moonlit Pond — Night Sleep Zzz & Indonesian Date" width="100%" />
    </td>
    <td width="50%">
      <img src="store_assets/screenshot_05_minimal_aod.png" alt="Minimal Layout & Burn-In Safe AMOLED AOD" width="100%" />
    </td>
  </tr>
</table>

<details>
  <summary><strong>View Full Scene, Layout & AOD Master Preview Grid</strong></summary>
  <br/>
  <img src="assets/previews/preview_all_grid.png" alt="Mosbell Frog Master Preview Grid" width="100%" />
</details>

---

## Features

- **5 Living Pond Scenes (Auto or Manual)** — Handcrafted on a `130×130` logical pixel grid scaled `3×` nearest-neighbor to `390×390` (`dithering="none"`, ≤ 15 colors / 4-bit indexed PNG):
  - **Misty Morning** (`05:00–07:59`) — Soft misty pine pond as Mochi wakes up and stretches.
  - **Sunny Pond** (`08:00–14:59`) — Bright daytime lily pad with a cozy midday nap (`12:00–14:59`).
  - **Afternoon Garden** (`15:00–17:59`) — Golden garden banks with mushrooms as Mochi hops around.
  - **Sunset Dock** (`18:00–20:59`) — Warm dusk sky as Mochi fishes off the wooden pier.
  - **Moonlit Pond** (`21:00–04:59`) — Starry crescent-moon night with fireflies and floating `Zzz` while Mochi sleeps.
- **6 Expressive 2-Frame Mochi Poses** — `Wake`, `Idle`, `Happy`, `Hop`, `Fish`, and `Sleep`, driven by short battery-conscious burst animations that stop immediately when the watch enters low-power mode.
- **3 Clean Layouts** — Switch anytime between **Classic** (time, date, battery, Mochi, and 2 configurable metrics), **Char Focus** (spacious world showcase), and **Minimal** (ultra-clean dark focus).
- **Blazing Step-Goal Shoe & 3-Color Battery** — The pixel running shoe ignites into a brighter flame once you hit `100%` of your daily step goal; the battery indicator shifts dynamically across **Red** (`0–30%`), **Yellow** (`31–69%`), and **Green** (`70–100%`).
- **Bilingual English & Indonesian Dates** — Automatically follows your watch language (`FRI 04 DEC` / `JUM 04 DES`), or can be overridden manually in settings.
- **Burn-In Safe AMOLED Always-On Display (AOD)** — Renders a thin-stroke dimmed pixel clock and date on pure black (`#000000`, `~2.3–2.4%` lit pixels — well under Garmin's `10%` limit) with deterministic pixel shifting every minute.
- **On-Watch & Mobile Customization** — Configure everything directly on the watch via native `Menu2` or through Garmin Connect IQ Mobile / Express.
- **Lightweight & Memory-Safe** — Lazily loads only the active scene's bitmaps and unloads unused themes to stay well within the Forerunner 165's 128 KB watch face heap.
- **Zero-Dependency Pixel-Art Pipeline** — Every background, character sprite, icon, BMFont, and store preview is generated deterministically in pure Python (`struct` + `zlib`).

---

## Customization Options

Hold **UP** on your watch → **Watch Face** → **Customize** (or open settings in Garmin Connect IQ):

| Setting | Options | Default |
|---|---|---|
| **Layout** | `Classic`, `Char Focus`, `Minimal` | `Classic` |
| **Scene Mode** | `Automatic`, `Manual` | `Automatic` |
| **Manual Scene** | `Misty Morning`, `Sunny Pond`, `Afternoon Garden`, `Sunset Dock`, `Moonlit Pond` | `Sunny Pond` |
| **Time-Based Mochi** | `On` / `Off` | `On` |
| **Night Sleep Zzz** | `On` / `Off` | `On` |
| **Ambient FX** | `On` / `Off` | `On` |
| **Metric 1** | `None`, `Steps`, `Heart Rate`, `Calories`, `Battery` | `Steps` |
| **Metric 2** | `None`, `Steps`, `Heart Rate`, `Calories`, `Battery` | `Heart Rate` |
| **Show Date** | `On` / `Off` | `On` |
| **Date Language** | `Auto (Watch)`, `English`, `Indonesia` | `Auto (Watch)` |

---

## Supported Device

- **Garmin Forerunner 165** (`390×390` circular AMOLED, Connect IQ API `5.0.0+`)

---

## Project Structure

```text
.
├── manifest.xml                 # Connect IQ manifest (FR165, API 5.0.0, EN/ID, zero permissions)
├── monkey.jungle                # Build configuration & Indonesian string resource override
├── source/
│   ├── MosbellFrogApp.mc        # App lifecycle & on-watch settings entry point
│   ├── MosbellFrogView.mc       # Main watch face renderer, animations & burn-in safe AOD
│   ├── FrogLogic.mc             # Pure testable logic (scenes, poses, metrics, date & AOD shift)
│   ├── SceneAssets.mc           # Lazy-loading asset manager per active scene
│   └── SettingsMenu.mc          # On-watch Menu2 customization UI & property helpers
├── tests/
│   └── MosbellFrogTests.mc      # Automated Toybox.Test unit test suite
├── resources/                   # Base drawables (4-bit indexed), BMFonts, strings, properties & settings
├── resources-ind/               # Indonesian localized UI strings
├── tools/                       # Pure-Python pixel-art & BMFont generator pipeline (zero external deps)
├── assets/                      # Generated sprites, backgrounds, fonts & QA preview sheets
├── store_assets/                # Connect IQ Store banners, icons, screenshots & descriptions
└── prd.md                       # Product Requirements & pixel-art design specification
```

---

## Build, Test & Run Locally

### Prerequisites

1. [Garmin Connect IQ SDK Manager](https://developer.garmin.com/connect-iq/sdk/) (API `5.0.0+` with the `fr165` device profile installed)
2. A Garmin Connect IQ developer key (`developer_key.der`)
3. Python 3 (optional — only needed to regenerate pixel-art assets and store graphics)

### Build & Run in Simulator

```bash
# 1. Strict type-checked build for Forerunner 165
monkeyc -d fr165 -f monkey.jungle -o bin/MosbellFrog_fr165.prg -y path/to/developer_key.der -l 3 -w

# 2. Launch in the Garmin Connect IQ Simulator
monkeydo bin/MosbellFrog_fr165.prg fr165

# 3. Build & run automated unit tests (:test)
monkeyc -d fr165 -f monkey.jungle -o bin/MosbellFrog_test.prg -y path/to/developer_key.der -l 3 --unit-test
monkeydo bin/MosbellFrog_test.prg fr165 -t

# 4. Export a release .iq package for the Connect IQ Store
monkeyc -e -f monkey.jungle -o bin/MosbellFrog.iq -y path/to/developer_key.der -r -l 3
```

### Regenerate Pixel-Art Assets (Optional)

All art assets and Connect IQ resource XML files can be rebuilt deterministically using Python 3 standard library only:

```bash
python tools/build_assets.py
python tools/export_connectiq.py
python tools/build_store_assets.py
```

---

## Permissions & Privacy

**No special permissions required.** Mosbell Frog reads only standard on-device watch face telemetry (time, battery, steps, heart rate, and calories) locally on your watch. No personal data is ever collected or transmitted.

---

## Author

Built by **Razan** ([@razannnnnn](https://github.com/razannnnnn)).
