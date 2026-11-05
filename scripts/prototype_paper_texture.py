"""
InstantFilmFrame - 印画紙質感・スライダー（0〜100）およびシード個体差の検証スクリプト
本番のコア描画エンジン (instant_frame.py) を直接呼び出し、
スライダー変化およびシード個体差の比較シートを生成する。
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

    cfg_ivory = InstantFrameConfig(
        style_preset="Classic 70s Square (SX-70)",
        caption_text="木漏れ日の午後、テラスにて",
        date_string="'78 08 14",
        seed=42,
    )

    # 1. スライダー変化 (0%, 35%, 50%, 70%, 100%)
    strengths = [0, 35, 50, 70, 100]
    rendered_slider = []
    for s_val in strengths:
        cfg = InstantFrameConfig(
            style_preset="Classic 70s Square (SX-70)",
            paper_texture=s_val,
            caption_text=f"Texture: {s_val}%",
            date_string="'78 08 14",
            seed=42,
        )
        out_np, _, _, _ = render_instant_film_frame(img_np, cfg)
        rendered_slider.append(Image.fromarray((out_np * 255.0).astype(np.uint8)))

    # スライダー比較シート
    card_w, card_h = rendered_slider[0].size
    target_h = 420
    scaled_cards = [im.resize((int(im.width * target_h / im.height), target_h), Image.Resampling.LANCZOS) for im in rendered_slider]

    gap = 20
    sheet_w = sum(im.width for im in scaled_cards) + gap * (len(scaled_cards) + 1)
    sheet_h = target_h + 80

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype(os.path.join(base_dir, "fonts", "ZenKurenaido-Regular.ttf"), 18)
    except Exception:
        font = ImageFont.load_default()

    draw.text((gap, 15), "paper_texture スライダー比較 (0: デジタルフラット -> 50: 標準印画紙 -> 100: ヴィンテージ)", fill=(240, 240, 245), font=font)

    curr_x = gap
    for im, s_val in zip(scaled_cards, strengths):
        tag = " (Default)" if s_val == 50 else ""
        draw.text((curr_x + 4, 45), f"{s_val}%{tag}", fill=(200, 210, 225), font=font)
        sheet.paste(im, (curr_x, 70))
        curr_x += im.width + gap

    out_slider = os.path.join(assets_dir, "paper_texture_slider_and_seeds.png")
    sheet.save(out_slider, quality=95)
    print(f"Saved slider test to: {out_slider}")


if __name__ == "__main__":
    main()
