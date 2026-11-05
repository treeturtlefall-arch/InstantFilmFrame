"""
InstantFilmFrame - 横長画像 (16:9) でのトリミング・アスペクト適合方式の比較画像生成スクリプト
1. Crop to Window (instax WIDE 窓いっぱいにクロップ)
2. Auto Aspect (横長比率を検知して自動で WIDE 適用)
3. Keep Aspect (16:9 原画比率を100%維持したスマート横長枠)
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

OUT_DIR = os.path.join(base_dir, "assets")
INPUT_LANDSCAPE_PATH = r"C:\Users\coffe\Documents\ComfyUI\output\rec_2000s_digicam_00001_.png"


def load_or_create_landscape_image(max_side: int = 1024) -> Image.Image:
    if os.path.exists(INPUT_LANDSCAPE_PATH):
        try:
            pil_in = Image.open(INPUT_LANDSCAPE_PATH).convert("RGB")
            if max(pil_in.size) > max_side:
                scale = max_side / max(pil_in.size)
                new_size = (int(round(pil_in.width * scale)), int(round(pil_in.height * scale)))
                pil_in = pil_in.resize(new_size, Image.Resampling.LANCZOS)
            return pil_in
        except Exception:
            pass

    # フォールバック: 横長 16:9 のテスト用グラデーション画像
    h, w = 540, 960
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            arr[y, x, 0] = int(100 + 100 * (x / w))
            arr[y, x, 1] = int(160 + 60 * (y / h))
            arr[y, x, 2] = int(210 - 50 * (x / w))
    return Image.fromarray(arr, mode="RGB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pil_in = load_or_create_landscape_image()
    img_np = np.array(pil_in, dtype=np.float32) / 255.0

    print("Rendering Landscape 1: Crop to Window (instax WIDE)...")
    cfg_crop = InstantFrameConfig(
        frame_format="Landscape (Wide)",
        fit_mode="Crop to Window",
        caption_text="1. Crop to Window (WIDE切り抜き)",
        date_string="'98 08 15",
        seed=42,
    )
    res_crop, _, _, _ = render_instant_film_frame(img_np, cfg_crop)
    pil_crop = Image.fromarray((res_crop * 255.0).astype(np.uint8))

    print("Rendering Landscape 2: Auto Aspect (Auto WIDE)...")
    cfg_auto = InstantFrameConfig(
        fit_mode="Auto Aspect",
        caption_text="2. Auto Aspect (自動判定WIDE)",
        date_string="'98 08 15",
        seed=42,
    )
    res_auto, _, _, _ = render_instant_film_frame(img_np, cfg_auto)
    pil_auto = Image.fromarray((res_auto * 255.0).astype(np.uint8))

    print("Rendering Landscape 3: Keep Aspect (16:9 Original Ratio)...")
    cfg_keep = InstantFrameConfig(
        frame_format="Landscape (Wide)",
        fit_mode="Keep Aspect",
        caption_text="3. Keep Aspect (16:9比率維持)",
        date_string="'98 08 15",
        seed=42,
    )
    res_keep, _, _, _ = render_instant_film_frame(img_np, cfg_keep)
    pil_keep = Image.fromarray((res_keep * 255.0).astype(np.uint8))

    target_h = 520
    images = [pil_in, pil_crop, pil_auto, pil_keep]
    labels = [
        "元画像 (16:9 横長)",
        "1. Crop to Window (WIDE)",
        "2. Auto Aspect (自動WIDE)",
        "3. Keep Aspect (原画比率維持)",
    ]

    resized_imgs = []
    for im in images:
        ratio = target_h / im.height
        new_w = int(round(im.width * ratio))
        resized_imgs.append(im.resize((new_w, target_h), Image.Resampling.LANCZOS))

    gap = 20
    pad_top = 50
    pad_bottom = 30
    total_w = sum(im.width for im in resized_imgs) + gap * (len(resized_imgs) + 1)
    total_h = target_h + pad_top + pad_bottom

    sheet = Image.new("RGB", (total_w, total_h), (26, 28, 32))
    draw = ImageDraw.Draw(sheet)

    try:
        font_path = os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf")
        font = ImageFont.truetype(font_path, 18)
    except Exception:
        font = ImageFont.load_default()

    curr_x = gap
    for im, label in zip(resized_imgs, labels):
        sheet.paste(im, (curr_x, pad_top))
        draw.text((curr_x + 6, 16), label, fill=(240, 242, 245), font=font)
        curr_x += im.width + gap

    sheet_path = os.path.join(OUT_DIR, "compare_framing_modes_landscape.png")
    sheet.save(sheet_path, quality=95)
    print(f"Saved landscape comparison sheet to {sheet_path}")


if __name__ == "__main__":
    main()
