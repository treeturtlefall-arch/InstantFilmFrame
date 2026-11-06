"""
verify_composite_fallback.py
混植（フォールバック）機能の検証用スクリプト
英字・かな特化フォント (Slackside One / Caveat Brush) に漢字キャプションを与え、
適当ポエム (TekitouPoem) とのシームレスな混植描画を検証します。
"""
import os
import sys
import numpy as np
from PIL import Image

PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PACKAGE_ROOT)

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame

def main():
    source_path = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"
    if os.path.exists(source_path):
        im = Image.open(source_path).convert("RGB")
        im.thumbnail((700, 700), Image.Resampling.LANCZOS)
        arr = np.array(im, dtype=np.float32) / 255.0
    else:
        arr = np.full((600, 450, 3), 0.8, dtype=np.float32)

    cfg = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        handwriting_style="Cinema Monologue (繊細独白・英字スクリプト)",
        font_choice="Slackside One (脱力サインペン)",
        caption_text="Tokyo Coffee & 珈琲と微睡み。",
        date_string="'98 12 24",
        ink_color="Marker Black",
        paper_tone="Warm Ivory",
        seed=42,
    )

    out_np, _, _, text = render_instant_film_frame(arr, cfg)
    out_im = Image.fromarray((out_np * 255.0).astype(np.uint8))
    
    save_dir = os.path.join(PACKAGE_ROOT, "assets", "showcase_fonts")
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, "04_composite_font_fallback_demo.png")
    out_im.save(save_path)
    print(f"Composite demo saved to: {save_path}")
    print(f"Rendered Text: {text}")

if __name__ == "__main__":
    main()
