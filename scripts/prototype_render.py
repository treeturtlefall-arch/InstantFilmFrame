"""
InstantFilmFrame - プロトタイプレンダリング検証スクリプト
5つのプリセットでテスト画像をレンダリングし、assets/prototype_test.png としてグリッド出力する。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

# Add parent directory to path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import (
    InstantFrameConfig,
    STYLE_PRESETS,
)
from instant_frame import render_instant_film_frame


def create_sample_photo(width: int = 512, height: int = 512) -> np.ndarray:
    """グラデーションと図形を持ったサンプル写真画像を生成 (float32 [0.0, 1.0])"""
    img = Image.new("RGB", (width, height), (70, 120, 180))
    draw = ImageDraw.Draw(img)
    # 夕焼け空のようなグラデーション
    for y in range(height):
        r = int(50 + (190 * (y / height)))
        g = int(90 + (100 * (y / height)))
        b = int(180 - (90 * (y / height)))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 山のシルエット
    draw.polygon([(0, height), (width * 0.35, height * 0.55), (width * 0.7, height), (0, height)], fill=(40, 50, 70))
    draw.polygon([(width * 0.4, height), (width * 0.75, height * 0.48), (width, height), (width * 0.4, height)], fill=(25, 35, 55))

    # 太陽/光球
    draw.ellipse([width * 0.65, height * 0.25, width * 0.85, height * 0.45], fill=(255, 240, 200))
    return np.array(img, dtype=np.float32) / 255.0


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    base_sample = create_sample_photo(512, 512)
    presets = [
        ("Classic 70s Square (SX-70)", "Summer in Arizona", "'78 08 14"),
        ("Nostalgic 90s Snap (600)", "家族と行った海辺の夕暮れ", "'94 07 20"),
        ("Heisei Cheki Mini (Pop)", "放課後スタバで語り合い★", "'03 11 05"),
        ("Archival Field Note (Doc)", "第3標本採取地点（観測記録）", "1987.05.22"),
        ("Midnight Dark Frame (Noir)", "All those moments will be lost", "'82 11 19"),
    ]

    rendered_images = []
    for preset_name, caption, date_str in presets:
        cfg = InstantFrameConfig(
            style_preset=preset_name,
            caption_text=caption,
            date_string=date_str,
            seed=42,
        )
        out_np, mask_np, text_out = render_instant_film_frame(base_sample, cfg)
        pil_img = Image.fromarray((out_np * 255.0).astype(np.uint8))
        rendered_images.append((preset_name, pil_img))
        print(f"Rendered: {preset_name} -> size={pil_img.size}, text='{text_out}'")

    # 5枚を横または2段に並べて1枚のシートを作成
    # 3列2段のグリッド
    cols = 3
    rows = 2
    cell_w = 400
    cell_h = 520
    grid_img = Image.new("RGB", (cols * cell_w + 40, rows * cell_h + 40), (45, 45, 50))

    for idx, (pname, img) in enumerate(rendered_images):
        col = idx % cols
        row = idx // cols
        # アスペクト比を維持してセルに収まるようにリサイズ
        img_thumb = img.copy()
        img_thumb.thumbnail((cell_w - 20, cell_h - 20), Image.Resampling.LANCZOS)
        x = 20 + col * cell_w + (cell_w - img_thumb.width) // 2
        y = 20 + row * cell_h + (cell_h - img_thumb.height) // 2
        grid_img.paste(img_thumb, (x, y))

    out_path = os.path.join(assets_dir, "prototype_test.png")
    grid_img.save(out_path, quality=95)
    print(f"Saved prototype showcase grid: {out_path}")


if __name__ == "__main__":
    main()
