"""
InstantFilmFrame - 印画紙質感（paper_texture: 0〜100）極限経年劣化テストスクリプト
本番のコア描画エンジン (instant_frame.py) を直接呼び出し、
0%, 35%, 50%, 70%, 100% の経年劣化変化シート (assets/paper_texture_extreme_aging_test.png) を生成する。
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


def load_test_image(max_size: int = 800) -> np.ndarray:
    comfy_output_dir = r"C:\Users\coffe\Documents\ComfyUI\output"
    candidates = [
        os.path.join(comfy_output_dir, r"2026\LoRA\Eleanor\50.png"),
        os.path.join(comfy_output_dir, r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png"),
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                with Image.open(p) as img:
                    img = img.convert("RGB")
                    if max(img.size) > max_size:
                        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    return np.array(img, dtype=np.float32) / 255.0
            except Exception:
                pass

    # フォールバック画像
    arr = np.zeros((640, 640, 3), dtype=np.float32)
    for y in range(640):
        for x in range(640):
            arr[y, x, 0] = 0.85 - 0.25 * (y / 640.0)
            arr[y, x, 1] = 0.70 + 0.15 * (x / 640.0)
            arr[y, x, 2] = 0.60 + 0.25 * (y / 640.0)
    return arr


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    img_np = load_test_image()

    steps = [0, 35, 50, 70, 100]
    board_imgs = []

    for s_val in steps:
        cfg = InstantFrameConfig(
            style_preset="Classic 70s Square (SX-70)",
            paper_texture=s_val,
            caption_text=f"Texture: {s_val}%",
            date_string="'78 08 14",
            seed=42,
        )
        res_np, _, _, _ = render_instant_film_frame(img_np, cfg)
        board_imgs.append((s_val, Image.fromarray((res_np * 255.0).astype(np.uint8))))

    target_h = 440
    scaled_items = []
    for s_val, im in board_imgs:
        new_w = int(round(im.width * (target_h / im.height)))
        scaled_items.append((s_val, im.resize((new_w, target_h), Image.Resampling.LANCZOS)))

    gap = 25
    sheet_w = sum(im.width for _, im in scaled_items) + gap * (len(scaled_items) + 1)
    sheet_h = target_h + 100

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype(os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf"), 18)
        font_title = ImageFont.truetype(os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf"), 22)
    except Exception:
        font = ImageFont.load_default()
        font_title = font

    draw.text((gap, 15), "paper_texture (0〜100) 経年劣化テスト (0: デジタル -> 50: 標準 -> 100: 極限ヴィンテージ)", fill=(240, 240, 245), font=font_title)

    curr_x = gap
    for s_val, im in scaled_items:
        tag = "0%: 完全フラット" if s_val == 0 else ("35%: 新品スキャン" if s_val == 35 else ("50%: 標準印画紙 (Default)" if s_val == 50 else ("70%: 自然な経年保管" if s_val == 70 else "100%: 極限ヴィンテージ劣化")))
        draw.text((curr_x + 4, 55), f"texture={s_val}% [{tag}]", fill=(200, 210, 225), font=font)
        sheet.paste(im, (curr_x, 80))
        curr_x += im.width + gap

    out_path = os.path.join(assets_dir, "paper_texture_extreme_aging_test.png")
    sheet.save(out_path, quality=95)
    print(f"Saved extreme aging comparison to: {out_path}")


if __name__ == "__main__":
    main()
