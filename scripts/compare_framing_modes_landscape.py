"""
InstantFilmFrame - 横長画像 (16:9) でのトリミング方式比較スクリプト
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame

ARTIFACT_DIR = r"C:\Users\coffe\.gemini\antigravity\brain\b8d0bd69-6a1f-4eee-b6c1-e41f130d5373"
INPUT_LANDSCAPE_PATH = r"C:\Users\coffe\Documents\ComfyUI\output\rec_2000s_digicam_00001_.png"

def render_mode_crop(img_np: np.ndarray) -> np.ndarray:
    cfg = InstantFrameConfig(
        style_preset="Custom",
        frame_aspect="Square (1:1)",
        paper_tone="Pure White",
        emulation_strength=65,
        handwriting_style="Diary Pen (丁寧な日常ボールペン)",
        ink_color="Ballpoint Blue",
        caption_text="1. Crop (Fill) - 左右切り落とし",
        date_string="'98 08 15",
        seed=42,
    )
    rendered_img, _, _, _ = render_instant_film_frame(img_np, cfg)
    return rendered_img

def render_mode_fit(img_np: np.ndarray, pad_color=(18, 18, 20)) -> np.ndarray:
    h, w, c = img_np.shape
    target_dim = max(h, w)
    padded_np = np.zeros((target_dim, target_dim, 3), dtype=np.float32)
    for ch in range(3):
        padded_np[:, :, ch] = pad_color[ch] / 255.0

    offset_y = (target_dim - h) // 2
    offset_x = (target_dim - w) // 2
    padded_np[offset_y:offset_y + h, offset_x:offset_x + w, :] = img_np

    cfg = InstantFrameConfig(
        style_preset="Custom",
        frame_aspect="Square (1:1)",
        paper_tone="Pure White",
        emulation_strength=65,
        handwriting_style="Diary Pen (丁寧な日常ボールペン)",
        ink_color="Ballpoint Blue",
        caption_text="2. Fit (Pad) - 上下レターボックス",
        date_string="'98 08 15",
        seed=42,
    )
    rendered_img, _, _ = render_instant_film_frame(padded_np, cfg)
    return rendered_img

def render_mode_keep_aspect(img_np: np.ndarray) -> np.ndarray:
    cfg = InstantFrameConfig(
        style_preset="Custom",
        frame_aspect="Keep Original",
        paper_tone="Pure White",
        emulation_strength=65,
        handwriting_style="Diary Pen (丁寧な日常ボールペン)",
        ink_color="Ballpoint Blue",
        caption_text="3. Keep Aspect - ワイド横長枠",
        date_string="'98 08 15",
        seed=42,
    )
    rendered_img, _, _, _ = render_instant_film_frame(img_np, cfg)
    return rendered_img

def create_landscape_comparison():
    print(f"Loading landscape input: {INPUT_LANDSCAPE_PATH}")
    pil_in = Image.open(INPUT_LANDSCAPE_PATH).convert("RGB")
    max_side = 1024
    if max(pil_in.size) > max_side:
        scale = max_side / max(pil_in.size)
        new_size = (int(round(pil_in.width * scale)), int(round(pil_in.height * scale)))
        pil_in = pil_in.resize(new_size, Image.Resampling.LANCZOS)

    img_np = np.array(pil_in, dtype=np.float32) / 255.0

    print("Rendering Landscape 1: Crop (Fill)...")
    pil_crop = Image.fromarray((render_mode_crop(img_np) * 255.0).astype(np.uint8))

    print("Rendering Landscape 2: Fit (Black Pad)...")
    pil_fit = Image.fromarray((render_mode_fit(img_np) * 255.0).astype(np.uint8))

    print("Rendering Landscape 3: Keep Aspect (Smart Margin)...")
    pil_keep = Image.fromarray((render_mode_keep_aspect(img_np) * 255.0).astype(np.uint8))

    # 横並び比較シート作成（高さを揃える）
    target_h = 550
    images = [pil_in, pil_crop, pil_fit, pil_keep]
    labels = [
        "元画像 (16:9 横長)",
        "1. Crop (Fill: 左右カット)",
        "2. Fit (Pad: 上下レターボックス)",
        "3. Keep Aspect (ワイド横長枠)"
    ]

    resized_imgs = []
    for im in images:
        ratio = target_h / im.height
        new_w = int(round(im.width * ratio))
        resized_imgs.append(im.resize((new_w, target_h), Image.Resampling.LANCZOS))

    gap = 20
    pad_top = 60
    pad_bottom = 30
    total_w = sum(im.width for im in resized_imgs) + gap * (len(resized_imgs) + 1)
    total_h = target_h + pad_top + pad_bottom

    sheet = Image.new("RGB", (total_w, total_h), (26, 28, 32))
    draw = ImageDraw.Draw(sheet)

    try:
        font_path = os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf")
        font = ImageFont.truetype(font_path, 20)
    except Exception:
        font = ImageFont.load_default()

    curr_x = gap
    for im, label in zip(resized_imgs, labels):
        sheet.paste(im, (curr_x, pad_top))
        draw.text((curr_x + 8, 18), label, fill=(240, 242, 245), font=font)
        curr_x += im.width + gap

    sheet_path = os.path.join(ARTIFACT_DIR, "framing_modes_landscape_comparison.png")
    sheet.save(sheet_path)
    print(f"Saved landscape comparison sheet to {sheet_path}")

if __name__ == "__main__":
    create_landscape_comparison()
