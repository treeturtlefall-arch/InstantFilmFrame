"""
InstantFilmFrame - 印画紙質感（滑らかさ・白枠純度）の検証スクリプト
本番のコア描画エンジン (instant_frame.py) を直接呼び出し、
各paper_textureレベルにおけるマージン部分の明度・色調統計および比較画像を検証する。
"""
import os
import sys
import numpy as np
from PIL import Image

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame


def main():
    w, h = 600, 800
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for y in range(h):
        for x in range(w):
            arr[y, x, 0] = 0.88 - 0.22 * (y / h)
            arr[y, x, 1] = 0.72 + 0.12 * (x / w)
            arr[y, x, 2] = 0.68 + 0.22 * (y / h)

    test_levels = [0, 30, 50, 70, 100]

    print("--- Paper Texture Margin Statistics (Pure White) ---")
    for lvl in test_levels:
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            paper_tone="Pure White",
            paper_texture=lvl,
            emulation_strength=50,
            caption_text="Tokyo Sunset Cafe",
            date_string="'98 08 15",
            seed=42,
        )
        out_img, _, _, _ = render_instant_film_frame(arr, cfg)
        card_h, card_w, _ = out_img.shape

        # 左余白パッチ
        patch = out_img[int(card_h * 0.4):int(card_h * 0.6), 2:int(card_w * 0.06), :] * 255.0
        mean_rgb = patch.mean(axis=(0, 1)).round(1)
        std_rgb = patch.std(axis=(0, 1)).round(2)
        print(f"paper_texture = {lvl:3d}: RGB mean={mean_rgb}, std={std_rgb}")

    print("Verification completed successfully.")


if __name__ == "__main__":
    main()
