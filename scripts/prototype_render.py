"""
InstantFilmFrame - 実画像を用いたプロトタイプレンダリング検証スクリプト
ComfyUI/output から実画像を読み込み、5つのプリセットでレンダリングして
assets/prototype_test.png および各個別サンプルを出力する。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# パス設定
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig, STYLE_PRESETS
from instant_frame import render_instant_film_frame


def load_image_as_float(path: str, max_size: int = 1024) -> np.ndarray:
    """画像を読み込み、必要に応じてリサイズして float32 [0.0, 1.0] で返す"""
    with Image.open(path) as img:
        img = img.convert("RGB")
        if max(img.size) > max_size:
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        return np.array(img, dtype=np.float32) / 255.0


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    comfy_output_dir = r"C:\Users\coffe\Documents\ComfyUI\output"

    # プリセットごとのテストケース設定 (プリセット名, 推奨画像パス, キャプション, 日付)
    # 実在する画像を優先的に割り当て
    cases = [
        {
            "preset": "Classic 70s Square (SX-70)",
            "img_rel": r"2026\LoRA\Eleanor\50.png",
            "fallback_rel": r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png",
            "caption": "木漏れ日の午後、テラスにて",
            "date": "'78 08 14",
        },
        {
            "preset": "Nostalgic 90s Snap (600)",
            "img_rel": r"2026\Haru\03\2026-03-15-005135__330547710789798.png",
            "fallback_rel": r"2026\LoRA\Eleanor\34.png",
            "caption": "いつもの帰り道、夕暮れ前の風",
            "date": "'94 07 20",
        },
        {
            "preset": "Heisei Cheki Mini (Pop)",
            "img_rel": r"Anima\2026-10-26-183105_divingAnima_v90_223624687965535.png",
            "fallback_rel": r"2026\LoRA\Eleanor\50.png",
            "caption": "放課後スタバで語り合い★",
            "date": "'03 11 05",
        },
        {
            "preset": "Archival Field Note (Doc)",
            "img_rel": r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png",
            "fallback_rel": r"2026\LoRA\Eleanor\50.png",
            "caption": "第3標本採取地点（観測記録）",
            "date": "1987.05.22",
        },
        {
            "preset": "Midnight Dark Frame (Noir)",
            "img_rel": r"Krea2\Fast_v1\2026-10-08-215850_4step_377996461912069.png",
            "fallback_rel": r"2026\LoRA\Eleanor\34.png",
            "caption": "All those moments will be lost",
            "date": "'82 11 19",
        },
    ]

    # また、同一画像（Eleanor 50）で5つのプリセットを比較した結果も生成
    single_ref_path = os.path.join(comfy_output_dir, r"2026\LoRA\Eleanor\50.png")
    if not os.path.exists(single_ref_path):
        single_ref_path = os.path.join(comfy_output_dir, r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png")

    print(f"Loading single reference image: {single_ref_path}")
    single_img_np = load_image_as_float(single_ref_path, max_size=768)

    rendered_items = []
    for c in cases:
        preset_name = c["preset"]
        caption = c["caption"]
        date_str = c["date"]

        # ターゲット画像の特定
        target_path = os.path.join(comfy_output_dir, c["img_rel"])
        if not os.path.exists(target_path):
            target_path = os.path.join(comfy_output_dir, c["fallback_rel"])
        if not os.path.exists(target_path):
            target_path = single_ref_path

        print(f"Rendering {preset_name} with {os.path.basename(target_path)}...")
        input_np = load_image_as_float(target_path, max_size=768)

        cfg = InstantFrameConfig(
            style_preset=preset_name,
            caption_text=caption,
            date_string=date_str,
            seed=42,
        )
        out_np, mask_np, card_mask_np, text_out = render_instant_film_frame(input_np, cfg)
        pil_img = Image.fromarray((out_np * 255.0).astype(np.uint8))
        rendered_items.append((preset_name, pil_img, text_out))

    # --- 5作例の統合グリッド生成 (assets/prototype_test.png) ---
    cols = 3
    rows = 2
    cell_w = 460
    cell_h = 580
    grid_img = Image.new("RGB", (cols * cell_w + 60, rows * cell_h + 60), (32, 34, 38))
    draw_grid = ImageDraw.Draw(grid_img)

    for idx, (pname, img, txt) in enumerate(rendered_items):
        col = idx % cols
        row = idx // cols
        thumb = img.copy()
        thumb.thumbnail((cell_w - 40, cell_h - 40), Image.Resampling.LANCZOS)
        x = 30 + col * cell_w + (cell_w - thumb.width) // 2
        y = 30 + row * cell_h + (cell_h - thumb.height) // 2

        # わずかな外側ドロップシャドウを背景に描画
        shadow_box = [x - 4, y - 4, x + thumb.width + 4, y + thumb.height + 4]
        draw_grid.rectangle(shadow_box, fill=(20, 22, 24))

        grid_img.paste(thumb, (x, y))

    out_path = os.path.join(assets_dir, "prototype_test.png")
    grid_img.save(out_path, quality=95)
    print(f"Saved prototype showcase grid to: {out_path}")

    # --- 同一画像による5プリセット比較シート (assets/comparison_single_subject.png) ---
    comp_items = []
    for c in cases:
        preset_name = c["preset"]
        cfg = InstantFrameConfig(
            style_preset=preset_name,
            caption_text=c["caption"],
            date_string=c["date"],
            seed=42,
        )
        out_np, _, _, text_out = render_instant_film_frame(single_img_np, cfg)
        comp_items.append((preset_name, Image.fromarray((out_np * 255.0).astype(np.uint8))))

    comp_grid = Image.new("RGB", (cols * cell_w + 60, rows * cell_h + 60), (32, 34, 38))
    draw_comp = ImageDraw.Draw(comp_grid)
    for idx, (pname, img) in enumerate(comp_items):
        col = idx % cols
        row = idx // cols
        thumb = img.copy()
        thumb.thumbnail((cell_w - 40, cell_h - 40), Image.Resampling.LANCZOS)
        x = 30 + col * cell_w + (cell_w - thumb.width) // 2
        y = 30 + row * cell_h + (cell_h - thumb.height) // 2

        shadow_box = [x - 4, y - 4, x + thumb.width + 4, y + thumb.height + 4]
        draw_comp.rectangle(shadow_box, fill=(20, 22, 24))
        comp_grid.paste(thumb, (x, y))

    comp_out_path = os.path.join(assets_dir, "comparison_single_subject.png")
    comp_grid.save(comp_out_path, quality=95)
    print(f"Saved single subject comparison to: {comp_out_path}")

    # --- emulation_strength 段階比較シート (assets/emulation_strength_steps.png) ---
    steps = [0, 25, 50, 75, 100]
    step_items = []
    for s in steps:
        cfg = InstantFrameConfig(
            style_preset="Classic 70s Square (SX-70)",
            emulation_strength=s,
            caption_text=f"Strength: {s}%",
            date_string="'78 08 14",
            seed=42,
        )
        out_np, _, _, text_out = render_instant_film_frame(single_img_np, cfg)
        step_items.append((s, Image.fromarray((out_np * 255.0).astype(np.uint8))))

    step_cols = 5
    step_grid = Image.new("RGB", (step_cols * cell_w + 60, cell_h + 60), (32, 34, 38))
    draw_step = ImageDraw.Draw(step_grid)
    for idx, (s_val, img) in enumerate(step_items):
        thumb = img.copy()
        thumb.thumbnail((cell_w - 40, cell_h - 40), Image.Resampling.LANCZOS)
        x = 30 + idx * cell_w + (cell_w - thumb.width) // 2
        y = 30 + (cell_h - thumb.height) // 2

        shadow_box = [x - 4, y - 4, x + thumb.width + 4, y + thumb.height + 4]
        draw_step.rectangle(shadow_box, fill=(20, 22, 24))
        step_grid.paste(thumb, (x, y))

    step_out_path = os.path.join(assets_dir, "emulation_strength_steps.png")
    step_grid.save(step_out_path, quality=95)
    print(f"Saved emulation strength comparison to: {step_out_path}")


if __name__ == "__main__":
    main()
