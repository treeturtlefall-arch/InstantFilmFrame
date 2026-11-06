# InstantFilmFrame (ComfyUI Custom Node)

[English](README.md) | [日本語](README_ja.md)

![Hero Showcase](assets/prototype_test.png)
![Emulation Steps](assets/emulation_strength_steps.png)

A specialized ComfyUI custom node package that authentically simulates **instant film frames (Polaroid & instax styles)**, customizable **chemical development tone emulation (0-100 slider)**, and **expressive handwritten margin captions** that convey the personality of the writer.

---

## 🌟 Key Features

### 1. Seamless 0–100 Emulation Slider (`emulation_strength`)
- **`0` (Non-Destructive Bypass)**: Preserves the input image pixels 100% untouched. Perfect if you prefer doing color grading in separate ComfyUI nodes or want pure physical framing.
- **`1–100` (Chemical Development Emulation)**: Progressively applies authentic instant photography characteristics:
  - **Lifted Blacks (Toe)**: Cyan/purple or teal shadows typical of instant chemistry.
  - **Cream Highlight Roll-Off (Shoulder)**: Soft, warm highlight roll-off.
  - **Plastic Lens Vignetting**: Natural peripheral illumination fall-off.
  - **Inner Recess Shadow**: Subtle drop shadow cast by the thick paper frame onto the photo surface.
  - **Paper & Emulsion Grain**: Microscopic silver halide and paper texture.

### 2. 5 Distinct Worldview Presets
Switch between iconic eras and cultural styles in one click:
- `Classic 70s Square (SX-70)`: 1:1 Square, Warm Ivory paper, warm creamy highlights, Traveler Marker (`RocknRoll One`).
- `Nostalgic 90s Snap (600)`: 1:1 Square, Pure White paper, 90s teal/blue tones, Diary Pen (`Zen Kurenaido`).
- `Heisei Cheki Mini (Pop)`: 3:4 Vertical, Pure White paper, bright high-key tones, Heisei Cheki Pop (`Hachi Maru Pop`) with Posca pink ink.
- `Archival Field Note (Doc)`: 4:3 Wide, Aged Vintage paper, desaturated archival tones, Archivist Pen (`Klee One`) with stamp navy ink.
- `Midnight Dark Frame (Noir)`: 1:1 Square, Matte Black frame, cinematic cool contrast, Cinema Monologue (`Yomogi`) with metallic silver ink.

### 3. Expressive Character Handwriting (20 Typefaces & 2-Tier Smart Selector)
Margin captions aren't just text; they convey who took the picture. Choosing a style category (`handwriting_style`) dynamically updates font choices (`font_choice`) with recommended defaults. Features an automatic glyph fallback pipeline to **Tekitou Poem (~16,100 Kanji covered)**, preventing missing glyphs (□) even on Western/Kana-focused scripts:
- **Diary Pen**: `Tekitou Poem` (Recommended, full JIS Level 1-4 Kanji), `Tekitou Poem Bold`, `Zen Kurenaido`, `Yomogi`, `851 Zatsu`, `Mushin`
- **Heisei Pop**: `Seto Font` (Recommended), `Hachi Maru Pop`, `FZ Korota`
- **Traveler Marker**: `Tekitou Poem Bold` (Recommended), `Yusei Magic`, `851 MakaPop`, `RocknRoll One`
- **Archivist Note**: `Yuji Syuku` (Recommended), `Klee One`, `Nani Font`, `851 Chikara`
- **Cinema Monologue**: `Cinecaption` (Recommended, movie subtitle font), `Caveat Brush`, `Pinyon Script`, `Slackside One`
- **All Fonts**: Direct access to all 20 bundled handwriting typefaces.

### 4. Human & AI Agent Friendly
The caption and date fields are designed for both human manual input and AI agents (Muse / Claude / Gemini / Antigravity) generating witty, contextual handwritten notes.

---

## ⚙️ Parameters

| Parameter | Type / Options | Default | Description |
|---|---|---|---|
| `frame_format` | `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)` | `Portrait (Vertical)` | Composition format (instax mini / Polaroid / WIDE) |
| `fit_mode` | `Crop to Window`, `Auto Aspect`, `Keep Aspect` | `Crop to Window` | Window fit mode (Fill / Auto detect / Keep ratio) |
| `emulation_strength` | INT Slider (`0` to `100`) | `65` | `0` = non-destructive bypass, `1-100` = chemical film look |
| `paper_tone` | `Auto (構図連動)`, `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` | `Auto (構図連動)` | Frame paper color (Smart default linked to composition) |
| `paper_texture` | INT Slider (`0` to `100`) | `50` | Paper physical texture (Material & Aging separated engine) |
| `caption_text` | STRING | `""` | Handwritten text on bottom margin |
| `date_string` | STRING | `today` | Date text (`today`, `random`, `custom`, or any custom string) |
| `handwriting_style` | Combo (5 Styles + All) | `Diary Pen (日常メモ・大人の走り書き)` | Handwriting personality & style category |
| `font_choice` | Combo (Style-linked) | `Auto` | Font variant linked to handwriting style (Auto applies recommended default) |
| `ink_color` | `Marker Black`, `Ballpoint Blue`, `Sharpie Red`, `Posca Pink`, `Metallic Silver`, `Stamp Navy` | `Ballpoint Blue` | Pen ink color and physical bleeding/texture |
| `layout_mode` | Combo (4 Layouts) | `Center Caption + Right Date` | Margin layout positioning |
| `font_scale` | FLOAT (`0.5` to `2.0`) | `1.0` | Font size multiplier |
| `handwriting_wobble` | INT Slider (`0` to `100`) | `50` | Handwriting organic wobble (`0` = mechanical align, `50` = natural, `100` = expressive rough) |
| `subject_mask` | MASK (optional) | `None` | Subject mask for automatic framing (SAM mask support) |
| `crop_position` | Combo (9 directions, optional) | `Center` | Framing anchor (`Center`, `Auto (Smart Subject)`, `Top`, `Bottom`, etc.) |
| `crop_zoom` | FLOAT (`1.0` to `3.0`, optional) | `1.0` | Crop zoom multiplier (enables framing corner & edge subjects) |
| `pan_x` / `pan_y` | FLOAT (`-1.0` to `1.0`, optional) | `0.0` | Fine position offset from the anchor |
| `seed` | INT (optional) | `0` | Reproducible seed for random date and organic jitter |
| `film_tone` | Combo (optional) | `Auto (構図連動)` | Standalone film development tone profile (Auto or explicit selection) |

### Outputs
- `image` (`IMAGE`): Rendered instant photo tensor `[B, H, W, C]`.
- `window_mask` (`MASK`): High-precision mask of the photo window area `[B, H, W]`.
- `card_mask` (`MASK`): High-precision mask of the outer rounded instant card `[B, H, W]`.
- `caption_out` (`STRING`): The resolved caption and date text.

---

## 📦 Installation

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/treeturtlefall-arch/InstantFilmFrame.git
```
Restart ComfyUI and find the node under **`image` > `film` > `Instant Film Frame (Caption & Emulation)`**.
