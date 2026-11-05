"""
InstantFilmFrame - トリミング方式の比較画像生成スクリプト（修正版）
プリセット上書きバグを回避するため style_preset="Custom" を明示
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig, STYLE_PRESETS
from instant_frame import render_instant_film_frame

ARTIFACT_DIR = r"C:\Users\coffe\.gemini\antigravity\brain\b8d0bd69-6a1f-4eee-b6c1-e41f130d5373"
INPUT_IMAGE_PATH = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"

def render_mode_crop(img_np: np.ndarray) -> np.ndarray:
    """1. Crop (Fill): 正方形 1:1 に切り抜き"""
    cfg = InstantFrameConfig(
        style_preset="Nostalgic 90s Snap (600)",
        frame_aspect="Square (1:1)",
        caption_text="1. Crop (Fill) - 切り抜き",
        date_string="'98 08 15",
        seed=42,
    )
    rendered_img, _, _, _ = render_instant_film_frame(img_np, cfg)
    return rendered_img

def render_mode_keep_aspect(img_np: np.ndarray) -> np.ndarray:
    """3. Keep Aspect: プリセット(90s Snap)のまま元比率 2:3 を維持"""
    cfg = InstantFrameConfig(
        style_preset="Nostalgic 90s Snap (600)",
        frame_aspect="Keep Aspect",
        caption_text="3. Keep Aspect - 比率維持",
        date_string="'98 08 15",
        seed=42,
    )
    rendered_img, _, _, _ = render_instant_film_frame(img_np, cfg)
    return rendered_img

def create_comparison_sheet():
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    print(f"Loading input: {INPUT_IMAGE_PATH}")
    pil_in = Image.open(INPUT_IMAGE_PATH).convert("RGB")
    max_side = 1024
    if max(pil_in.size) > max_side:
        scale = max_side / max(pil_in.size)
        new_size = (int(round(pil_in.width * scale)), int(round(pil_in.height * scale)))
        pil_in = pil_in.resize(new_size, Image.Resampling.LANCZOS)

    img_np = np.array(pil_in, dtype=np.float32) / 255.0

    print("Rendering 1: Crop (Fill)...")
    pil_crop = Image.fromarray((render_mode_crop(img_np) * 255.0).astype(np.uint8))

    print("Rendering 2: Fit (Black Pad)...")
    pil_fit = Image.fromarray((render_mode_fit(img_np) * 255.0).astype(np.uint8))

    print("Rendering 2b: Fit (White Pad)...")
    pil_fit_white = Image.fromarray((render_mode_fit_white(img_np) * 255.0).astype(np.uint8))

    print("Rendering 3: Keep Aspect (Smart Margin)...")
    pil_keep = Image.fromarray((render_mode_keep_aspect(img_np) * 255.0).astype(np.uint8))

    # 各画像を個別保存
    pil_crop.save(os.path.join(ARTIFACT_DIR, "framing_mode_crop.png"))
    pil_fit.save(os.path.join(ARTIFACT_DIR, "framing_mode_fit_black.png"))
    pil_fit_white.save(os.path.join(ARTIFACT_DIR, "framing_mode_fit_white.png"))
    pil_keep.save(os.path.join(ARTIFACT_DIR, "framing_mode_keep.png"))

    # 横並び比較シート作成（高さを揃える）
    target_h = 700
    images = [pil_in, pil_crop, pil_fit, pil_fit_white, pil_keep]
    labels = [
        "元画像 (2:3 縦長)",
        "1. Crop (Fill: 正方形)",
        "2a. Fit (Black Pad)",
        "2b. Fit (White Pad)",
        "3. Keep Aspect (縦長枠)"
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
        # 日本語フォントを探す
        font_path = os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf")
        font = ImageFont.truetype(font_path, 20)
    except Exception:
        font = ImageFont.load_default()

    curr_x = gap
    for im, label in zip(resized_imgs, labels):
        sheet.paste(im, (curr_x, pad_top))
        draw.text((curr_x + 8, 18), label, fill=(240, 242, 245), font=font)
        curr_x += im.width + gap

    sheet_path = os.path.join(ARTIFACT_DIR, "framing_modes_comparison.png")
    sheet.save(sheet_path)
    print(f"Saved comparison sheet to {sheet_path}")

if __name__ == "__main__":
    create_comparison_sheet()
