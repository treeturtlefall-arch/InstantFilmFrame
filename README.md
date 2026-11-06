<div align="center">

# 📷 InstantFilmFrame

### Authentic instant film physical frame textures, 0–100 chemical development emulation, and expressive handwritten margin typography for ComfyUI.

[![Version](https://img.shields.io/badge/version-v1.0.0-ff8c00?style=flat-square)](https://github.com/treeturtlefall-arch/InstantFilmFrame/releases)
[![ComfyUI](https://img.shields.io/badge/ComfyUI-Custom_Node-2ea44f?style=flat-square)](https://github.com/comfyanonymous/ComfyUI)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Physics Engine](https://img.shields.io/badge/physics-Die__Cut__%26__Chemical__Dev-e04000?style=flat-square)](#-why-physical-modeling)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue?style=flat-square)](LICENSE)
[![Fonts: OFL 1.1](https://img.shields.io/badge/fonts-SIL_OFL_1.1-8a2be2?style=flat-square)](fonts/LICENSE-OFL.txt)

**[🇺🇸 English](README.md)** | **[🇯🇵 日本語 (Japanese)](README_ja.md)**

[Why Physical Modeling?](#-why-physical-modeling) •
[0–100 Chemical Development](#-0100-photochemical-development-emulation-emulation_strength) •
[Paper Texture Slider](#-0100-paper-texture--aging-slider-paper_texture) •
[Showcase Gallery](#-showcase-gallery) •
[Handwritten Typography](#-expressive-handwritten-typography--pen-physics) •
[Parameters](#%EF%B8%8F-parameters) •
[Installation](#-installation)

<br>

![InstantFilmFrame Hero Banner](assets/hero_banner.png)

*Beyond pasting flat white overlays: Physical millimeter die-cut bevels, 0–100 photochemical development, and realistic capillary ink bleeding that breathes character into every snapshot.*

</div>

---

## 🔬 Why Physical Modeling?

Real instant photographs (such as Polaroid or instax prints) are **never just a photo with a flat white border on top** .

In reality, a real print is a multi-layered mechanical assembly: photosensitive emulsion viewed through a die-cut cardboard window with **subtle die-cut rounded corners** , a **gentle inner drop shadow and edge highlight** cast by the paper thickness onto the photograph, and a bottom reservoir bulging slightly where the chemical reagent pod sits. Furthermore, handwritten margin notes are not clean digital vectors; they exhibit **capillary ink absorption into paper fibers, micro-rotation, and organic pressure variations** .

Naive digital composites (such as pasting a transparent PNG or stamping uniform digital fonts) suffer from an artificial "sticker overlay" look. **InstantFilmFrame** restores authentic physical presence through a unified multi-layer optical, geometric, and ink-physics pipeline:

| Aspect & Philosophy | Naive Digital Overlay | Generic Framing Nodes | **InstantFilmFrame (Physical Modeling)** |
| :--- | :---: | :---: | :---: |
| **Photo Window Corners (Die-Cut)** | ❌ Sharp 90° pin corners | ⚠️ Simple CSS-style round rect | ✅ **Millimeter Die-Cut Microradius** (`inner_radius: 0.45%`) |
| **Frame Thickness & Depth** | ❌ Flat fill with no depth | ⚠️ Uniform drop shadow | ✅ **Inner Drop Shadow & Cross-Section Highlight** (Paper card depth) |
| **Margin Handwriting** | ❌ Mechanically aligned digital text | ❌ Uniform font stamp | ✅ **Organic Per-Glyph Jitter** (Subtle rotation, Y-jitter, baseline preservation) |
| **Pen Ink Physics** | ❌ Flat RGB solid fill | ❌ Alpha blending only | ✅ **Capillary Ink Bleed & Physical Profiles** (Permanent marker, opaque paint, glitter reflection) |
| **Photo & Frame Integration** | ❌ Input image sits detached on top | ⚠️ Static LUT overlay | ✅ **0–100 Photochemical Emulation** (Lifted toe, highlight roll-off, dye clouds, vignetting) |
| **Modern AI Compositions** | ❌ Rigid 1:1 square crop only | ⚠️ Stretched fixed bounds | ✅ **Composition-First (Portrait 3:4 / Square 1:1 / Landscape 16:10)** |

<br>

![Why InstantFilmFrame Comparison](assets/comparison_flat_vs_physics.png)

---

## 🧪 0–100 Photochemical Development Emulation (`emulation_strength`)

A continuous slider providing complete control over chemical film development. From **non-destructive bypass (`0`)** for creators grading in external nodes to **rich vintage chemistry (`100`)** :

![Emulation Strength Steps](assets/emulation_strength_steps.png)

- **`0%` (Non-Destructive Bypass)**:
  Preserves input image pixels **100% untouched** . Composes the physical card and handwritten notes while leaving all source color grading intact.
- **`25%` (Subtle Tone)**:
  Gentle optical softening and contrast relaxation. Removes digital harshness while maintaining natural color tonality.
- **`50%` (Balanced Film - Recommended Default)**:
  Authentic lifted blacks (toe) and plastic lens peripheral vignetting. The golden balance for everyday snapshots.
- **`75%` (Vivid Instant)**:
  Creamy highlight roll-off (shoulder) and distinctive cyan-purple / teal split toning characteristic of instant chemistry.
- **`100%` (Deep Chemistry)**:
  Dense luminance-weighted dye cloud grain, chemical reagent roller spread variations, and pronounced tunnel vignetting.

---

## 📜 0–100 Paper Texture & Aging Slider (`paper_texture`)

Smoothly controls the tactile card surface and temporal aging through a dual-separated mathematical curve:

![Paper Texture Steps](assets/paper_texture_steps.png)

- **`0%` (Flat Digital)**:
  Completely flat digital solid color with zero paper noise or texture.
- **`25%` (Smooth Polymer)**:
  Sleek industrial polymer card feel resembling a brand-new instax print (clean die-cut bevel and subtle satin sheen).
- **`50%` (Natural Fiber - Recommended Default)**:
  Natural pulp fiber embossing, gentle card waviness, and balanced warmth of an authentic photographic print.
- **`75%` (Mild Aging)**:
  Gentle sun tanning from album storage and delicate amber oxidation around card borders.
- **`100%` (Vintage Patina)**:
  Heavy yellowing, foxing spots (fungal & oxidation marks), and rich fibrous texture accumulated across decades.

---

## 🎨 Showcase Gallery

Representative combinations of composition formats (Portrait / Square / Landscape), paper tones (4 variants), film tones, and handwritten typography:

![Showcase Gallery](assets/showcase_gallery/overview_grid.jpg)

1. **Girl × Beach Onigiri Snack (`Portrait / 3:4`)**:
   instax mini scale × Modern Clear (high-key skin tone) × Pure White paper × Posca Pink ink × Seto Font
2. **Girl × Indoor Natural Window Light (`Portrait / 3:4`)**:
   instax mini scale × Modern Clear × Pure White paper × Marker Black ink × Zen Kurenaido (Left Stacked 2-line layout)
3. **Woman × Coastal Classic Car (`Square / 1:1`)**:
   Polaroid 600/SX-70 scale × 70s Warm Vintage × Warm Ivory paper × Marker Black ink × RocknRoll One
4. **Woman × Midnight Lounge Bar (`Square / 1:1`)**:
   Polaroid scale × Cinematic Noir × Matte Black frame × Metallic Silver glitter ink × Cinecaption
5. **Woman × Lounge Sofa (`Landscape / 16:10`)**:
   instax WIDE scale × 90s Cool Snap × Pure White paper × Marker Blue ink × Tekitou Poem
6. **Girl × Midsummer Beach (`Portrait / 3:4`)**:
   instax mini scale × Archival Sepia × Aged Vintage paper × Stamp Navy ink × Klee One

---

## ✍️ Expressive Handwritten Typography & Pen Physics

Margin notes in instant photos are not mere text labels; they convey **who captured the memory and wrote the note** .

### 1. 2-Tier Smart Selector (`handwriting_style` ⇄ `font_choice`)
Select a style category (Tier 1) to automatically load curated signature fonts (Tier 2):
- **`Diary Pen (Casual Notes & Adult Cursive)`**: `Tekitou Poem` (Recommended), `Zen Kurenaido`, `Yomogi`, `851 Zatsu`, `Mushin`
- **`Heisei Pop (Round Cheki & Posca)`**: `Seto Font` (Recommended), `Hachi Maru Pop`, `FZ Korota`
- **`Traveler Marker (Bold Chisel & Permanent Marker)`**: `Tekitou Poem Bold` (Recommended), `RocknRoll One`, `Yusei Magic`, `851 MakaPop`
- **`Archivist Note (Fountain Pen & Archival Ledger)`**: `Yuji Syuku` (Recommended), `Klee One`, `Nani Font`, `851 Chikara`
- **`Cinema Monologue (Subtle Subtitles & Western Script)`**: `Cinecaption` (Recommended - movie subtitles), `Caveat Brush`, `Pinyon Script`, `Slackside One`
- **`All Fonts (Direct Access)`**: Flat direct selection across all 20 bundled typefaces.

### 2. Zero-Missing-Glyph Pipeline (~16,100 Kanji Auto-Fallback)
Even when inputting Japanese kanji into Latin or kana-focused typefaces, no broken missing glyph boxes (□) will appear. The engine automatically routes unmapped characters to **`Tekitou Poem` (~16,100 glyphs covering full JIS Levels 1–4)** .

### 3. Authentic Pen Ink Physics (14 Color Profiles)
Simulates physical permanent marker bleed into paper fibers, opaque acrylic paint buildup (Posca), specular metallic glitter flakes (Silver pen), fountain pen shading, and rubber stamp gradations.

---

## ⚙️ Parameters

| Parameter | Type / Options | Default | Description |
|---|---|---|---|
| `frame_format` | `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)` | `Portrait (Vertical)` | Authentic film composition format (instax mini / Polaroid 600 / instax WIDE) |
| `fit_mode` | `Crop to Window`, `Auto Aspect`, `Keep Aspect` | `Crop to Window` | Aspect ratio fitting mode (Fill window / Auto detect / Keep source ratio) |
| `emulation_strength` | INT Slider (`0` to `100`) | `65` | `0` = non-destructive bypass, `1-100` = photochemical film emulation |
| `paper_tone` | `Auto (構図連動)`, `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` | `Auto (構図連動)` | Instant card paper color (Smart default linked to composition) |
| `paper_texture` | INT Slider (`0` to `100`) | `50` | Physical paper scan texture (Material tactile feel & aging separated engine) |
| `caption_text` | STRING | `""` | Handwritten text on bottom margin (supports Japanese, English, and symbols) |
| `date_string` | STRING | `today` | Date text (`today`, `random`, or any custom date string) |
| `handwriting_style` | Combo (5 Styles + All) | `Diary Pen (日常メモ・大人の走り書き)` | Handwriting personality & worldview style category |
| `font_choice` | Combo (Style-linked) | `Auto` | Font variant linked to style category (Auto applies recommended default) |
| `ink_color` | Combo (14 colors) | `Marker Black (油性マッキー黒)` | Pen ink color and physical physics profile (Marker, Posca, Metallic, etc.) |
| `layout_mode` | Combo (4 Layouts) | `Center Caption + Right Date` | Margin layout positioning (Center, Left Stacked 2-line, Caption only, Date only) |
| `font_scale` | FLOAT (`0.5` to `2.0`) | `1.0` | Font size multiplier |
| `handwriting_wobble` | INT Slider (`0` to `100`) | `50` | Handwriting organic wobble (`0` = mechanical align, `50` = natural, `100` = rough scribble) |
| `subject_mask` | MASK (optional) | `None` | Subject mask for automatic composition tracking (SAM mask support) |
| `crop_position` | Combo (9 directions, optional) | `Center` | Composition framing anchor (`Center`, `Auto (Smart Subject)`, `Top`, `Bottom`, etc.) |
| `crop_zoom` | FLOAT (`1.0` to `3.0`, optional) | `1.0` | Crop zoom multiplier (enables framing corner & edge subjects) |
| `pan_x` / `pan_y` | FLOAT (`-1.0` to `1.0`, optional) | `0.0` | Fine position offset from the anchor |
| `seed` | INT (optional) | `0` | Reproducible seed for random date generation and organic handwriting jitter |
| `film_tone` | Combo (optional) | `Auto (構図連動)` | Standalone film development tone profile (Auto or explicit override) |

### 📤 Outputs
- **`image`** (`IMAGE`): Rendered instant photo tensor `[B, H, W, C]`.
- **`window_mask`** (`MASK`): High-precision mask of the photo window with inner die-cut corners `[B, H, W]`.
- **`card_mask`** (`MASK`): High-precision mask of the outer rounded instant card `[B, H, W]`.
- **`caption_out`** (`STRING`): The resolved caption and date text.

---

## 📦 Installation

### Via ComfyUI Manager (Recommended)
1. Open ComfyUI Manager.
2. Search for **`InstantFilmFrame`** and click `Install`.
3. Restart ComfyUI.

### Manual Installation (Git)
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/treeturtlefall-arch/InstantFilmFrame.git
```
Restart ComfyUI and find the node under **`image` > `film` > `Instant Film Frame (Caption & Emulation)`**.

---

## 📄 License

- **Source Code**: [MIT License](LICENSE)
- **Bundled Fonts**: Distributed under open licenses such as [SIL Open Font License 1.1](fonts/LICENSE-OFL.txt), suitable for both personal and commercial use.
