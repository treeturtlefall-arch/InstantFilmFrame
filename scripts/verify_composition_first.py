"""
verify_composition_first.py
新・構図ファースト設計と実測寸法のレンダリング検証スクリプト
"""
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame

def main():
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "verify_comp")
    os.makedirs(out_dir, exist_ok=True)

    # 1. 縦長AI画像 (832 x 1216 相当のグラデーション・模擬ポートレート)
    h, w = 608, 416 # 2:3 相当
    y, x = np.mgrid[0:h, 0:w]
    portrait_img = np.zeros((h, w, 3), dtype=np.float32)
    portrait_img[:, :, 0] = 0.85 - 0.3 * (y / float(h)) # 赤〜オレンジ
    portrait_img[:, :, 1] = 0.70 - 0.2 * (x / float(w))
    portrait_img[:, :, 2] = 0.55 + 0.3 * (y / float(h))

    # A: Portrait (Vertical) + Crop to Window (instax mini 実寸)
    cfg_p = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        caption_text="渋谷スクランブル 2026",
        date_string="today",
        seed=42,
    )
    out_p, _, _, _ = render_instant_film_frame(portrait_img, cfg_p)
    Image.fromarray((out_p * 255.0).astype(np.uint8)).save(os.path.join(out_dir, "01_portrait_vertical.png"))
    print(f"[OK] 01_portrait_vertical: shape={out_p.shape}")

    # B: Portrait (Vertical) + Keep Aspect (元画像比率維持・シミュラークル保護)
    cfg_keep = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Keep Aspect",
        caption_text="夕暮れの立ち絵 (Keep Aspect)",
        date_string="'26 11 05",
        seed=42,
    )
    out_keep, _, _, _ = render_instant_film_frame(portrait_img, cfg_keep)
    Image.fromarray((out_keep * 255.0).astype(np.uint8)).save(os.path.join(out_dir, "02_portrait_keep_aspect.png"))
    print(f"[OK] 02_portrait_keep_aspect: shape={out_keep.shape}")

    # C: Square (Polaroid) + Crop to Window (王道ポラ SX-70)
    cfg_sq = InstantFrameConfig(
        frame_format="Square (Polaroid)",
        fit_mode="Crop to Window",
        caption_text="Coffee & Notebook",
        date_string="'79 09 21",
        seed=42,
    )
    out_sq, _, _, _ = render_instant_film_frame(portrait_img, cfg_sq)
    Image.fromarray((out_sq * 255.0).astype(np.uint8)).save(os.path.join(out_dir, "03_square_polaroid.png"))
    print(f"[OK] 03_square_polaroid: shape={out_sq.shape}")

    # D: Landscape (Wide) + Auto Aspect (横長画像 600x400 を入力)
    h_w, w_w = 400, 600
    land_img = np.full((h_w, w_w, 3), 0.5, dtype=np.float32)
    land_img[:, :, 0] += 0.2 * np.sin(np.linspace(0, 3.14, w_w))[None, :]
    cfg_wide = InstantFrameConfig(
        fit_mode="Auto Aspect",
        caption_text="湖畔のキャンプ 2026",
        date_string="auto",
        seed=100,
    )
    out_wide, _, _, _ = render_instant_film_frame(land_img, cfg_wide)
    Image.fromarray((out_wide * 255.0).astype(np.uint8)).save(os.path.join(out_dir, "04_landscape_wide.png"))
    print(f"[OK] 04_landscape_wide: shape={out_wide.shape}")

    # E: アプローチ1 (明示的トーン指定) の検証: 縦長フレームに Cinematic Noir トーン + 黒枠
    cfg_noir = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        film_tone="Cinematic Noir (クール退色シネマ)",
        paper_tone="Matte Black",
        caption_text="雨の交差点・独白",
        handwriting_style="Cinema Monologue (繊細な独白スクリプト)",
        ink_color="Metallic Silver",
        seed=200,
    )
    out_noir, _, _, _ = render_instant_film_frame(portrait_img, cfg_noir)
    Image.fromarray((out_noir * 255.0).astype(np.uint8)).save(os.path.join(out_dir, "05_portrait_noir.png"))
    print(f"[OK] 05_portrait_noir: shape={out_noir.shape}")

if __name__ == "__main__":
    main()
