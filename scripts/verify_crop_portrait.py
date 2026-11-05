"""
InstantFilmFrame - 縦長画像（1024x1536）を用いたクロップ・フレーミング検証テスト
・Center (中央)
・Top (上端・顔・頭部)
・Bottom (下端・足元・衣装)
・Top-Right + Zoom 1.35 (顔・目元のクローズアップ)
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


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    input_path = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"
    pil_raw = None
    if os.path.exists(input_path):
        try:
            pil_raw = Image.open(input_path).convert("RGB")
        except Exception:
            pass
    if pil_raw is None:
        import glob
        files = glob.glob(r"C:\Users\coffe\Documents\ComfyUI\output\*.png")
        for f in files:
            try:
                pil_raw = Image.open(f).convert("RGB")
                input_path = f
                break
            except Exception:
                pass
    if pil_raw is None:
        # 安全フォールバック: 2:3 の縦長テスト用グラデーション画像
        input_path = "fallback_synthetic_vertical.png"
        h_fb, w_fb = 900, 600
        arr_fb = np.zeros((h_fb, w_fb, 3), dtype=np.uint8)
        for y in range(h_fb):
            for x in range(w_fb):
                arr_fb[y, x, 0] = int(220 - 60 * (y / h_fb))
                arr_fb[y, x, 1] = int(180 + 30 * (x / w_fb))
                arr_fb[y, x, 2] = int(160 + 80 * (y / h_fb))
        pil_raw = Image.fromarray(arr_fb, mode="RGB")

    print(f"Loading vertical test image: {input_path}")
    w_orig, h_orig = pil_raw.size
    print(f"Original vertical dimensions: {w_orig}x{h_orig}")
    max_dim = 1280
    if max(w_orig, h_orig) > max_dim:
        scale = max_dim / float(max(w_orig, h_orig))
        pil_raw = pil_raw.resize((int(w_orig * scale), int(h_orig * scale)), Image.Resampling.LANCZOS)
    img_np = np.array(pil_raw, dtype=np.float32) / 255.0

    variations = [
        {
            "title": "1. Center (Zoom 1.0) [自動中央]",
            "crop_pos": "Center",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "中央クロップ (お腹付近が中心)",
        },
        {
            "title": "2. Top (Zoom 1.0) [上端・顔にフォーカス]",
            "crop_pos": "Top",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "上端クロップ (顔と頭部が綺麗に収まる)",
        },
        {
            "title": "3. Bottom (Zoom 1.0) [下端・衣装にフォーカス]",
            "crop_pos": "Bottom",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "下端クロップ (足元とドレス)",
        },
        {
            "title": "4. Top-Right (Zoom 1.35) [右上の顔アップ]",
            "crop_pos": "Top-Right",
            "zoom": 1.35,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Nostalgic 90s Snap (600)",
            "caption": "右上の表情へズームクローズアップ",
        },
    ]

    rendered_images = []
    for idx, var in enumerate(variations):
        print(f"Rendering vertical variation {idx+1}: {var['title']}...")
        cfg = InstantFrameConfig(
            style_preset=var["preset"],
            frame_aspect="Square (1:1)",
            crop_position=var["crop_pos"],
            crop_zoom=var["zoom"],
            pan_x=var["pan_x"],
            pan_y=var["pan_y"],
            caption_text=var["caption"],
            date_string="auto",
            seed=100 + idx,
        )
        out_np, _, _, _ = render_instant_film_frame(img_np, cfg)
        out_pil = Image.fromarray((out_np * 255.0).clip(0, 255).astype(np.uint8), mode="RGB")
        rendered_images.append((var["title"], out_pil))

    # コンタクトシート作成
    card_target_h = 600
    scaled_cards = []
    for title, card in rendered_images:
        w_c, h_c = card.size
        new_w = int(round(w_c * (card_target_h / float(h_c))))
        scaled_cards.append((title, card.resize((new_w, card_target_h), Image.Resampling.LANCZOS)))

    gap = 30
    total_w = sum(c[1].size[0] for c in scaled_cards) + gap * (len(scaled_cards) - 1)
    sheet_w = max(1600, total_w + 80)
    sheet_h = card_target_h + 380

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 25, 28))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype("arial.ttf", 32)
        font_sub = ImageFont.truetype("arial.ttf", 20)
        font_card = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title
        font_card = font_title

    draw.text((40, 25), "InstantFilmFrame - Vertical Image Crop Verification (Top/Face Test)", fill=(255, 255, 255), font=font_title)
    draw.text((40, 68), f"Source Image: Vertical (1024x1536) -> Square Frame Framing", fill=(180, 185, 195), font=font_sub)

    preview_h = 180
    preview_w = int(round(w_orig * (preview_h / float(h_orig))))
    preview_pil = pil_raw.resize((preview_w, preview_h), Image.Resampling.LANCZOS)
    prev_x = sheet_w - preview_w - 40
    prev_y = 20
    sheet.paste(preview_pil, (prev_x, prev_y))
    draw.rectangle([prev_x - 1, prev_y - 1, prev_x + preview_w, prev_y + preview_h], outline=(100, 105, 120), width=1)
    draw.text((prev_x, prev_y + preview_h + 5), "Original 2:3 Vertical", fill=(150, 155, 165), font=font_card)

    cards_start_x = (sheet_w - total_w) // 2
    cur_x = cards_start_x
    cards_y = 260

    for title, card_img in scaled_cards:
        cw, ch = card_img.size
        draw.text((cur_x, cards_y - 30), title, fill=(240, 240, 245), font=font_card)
        sheet.paste(card_img, (cur_x, cards_y))
        cur_x += cw + gap

    out_file = os.path.join(assets_dir, "crop_vertical_test.png")
    sheet.save(out_file, quality=95)
    print(f"Saved vertical comparison sheet to: {out_file}")


if __name__ == "__main__":
    main()
