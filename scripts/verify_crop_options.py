"""
InstantFilmFrame - クロップ（Fill）・端切り抜き機能の検証テストスクリプト
ComfyUI/output 内の実画像を用いて、
・Center (従来デフォルト)
・Left (左端)
・Right (右端)
・Top-Right + Zoom 1.4 (右上クローズアップ)
・Bottom-Left + Zoom 1.4 (左下クローズアップ)
をレンダリングし、比較グリッド画像を生成する。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# プロジェクトルートを追加
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    # テスト対象画像 (横長 16:9 画像)
    input_path = r"C:\Users\coffe\Documents\ComfyUI\output\rec_2000s_digicam_00017_.png"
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
        # 安全フォールバック: 16:9 のテスト用グラデーション画像
        input_path = "fallback_synthetic_16x9.png"
        h_fb, w_fb = 540, 960
        arr_fb = np.zeros((h_fb, w_fb, 3), dtype=np.uint8)
        for y in range(h_fb):
            for x in range(w_fb):
                arr_fb[y, x, 0] = int(100 + 100 * (x / w_fb))
                arr_fb[y, x, 1] = int(160 + 60 * (y / h_fb))
                arr_fb[y, x, 2] = int(210 - 50 * (x / w_fb))
        pil_raw = Image.fromarray(arr_fb, mode="RGB")

    print(f"Loading test image: {input_path}")
    w_orig, h_orig = pil_raw.size
    print(f"Original dimensions: {w_orig}x{h_orig}")
    max_dim = 1280
    if max(w_orig, h_orig) > max_dim:
        scale = max_dim / float(max(w_orig, h_orig))
        pil_raw = pil_raw.resize((int(w_orig * scale), int(h_orig * scale)), Image.Resampling.LANCZOS)
    img_np = np.array(pil_raw, dtype=np.float32) / 255.0

    # テストバリエーション
    variations = [
        {
            "title": "1. Center (Zoom 1.0) [従来の自動中央]",
            "crop_pos": "Center",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "中央自動切り抜き (Center)",
        },
        {
            "title": "2. Left (Zoom 1.0) [左端の被写体]",
            "crop_pos": "Left",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "左端に寄せて切り抜き (Left)",
        },
        {
            "title": "3. Right (Zoom 1.0) [右端の被写体]",
            "crop_pos": "Right",
            "zoom": 1.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Classic 70s Square (SX-70)",
            "caption": "右端に寄せて切り抜き (Right)",
        },
        {
            "title": "4. Top-Right (Zoom 1.45) [右上の四隅クローズアップ]",
            "crop_pos": "Top-Right",
            "zoom": 1.45,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Nostalgic 90s Snap (600)",
            "caption": "右上を拡大して切り抜き (Top-Right)",
        },
        {
            "title": "5. Bottom-Left (Zoom 1.45) [左下の四隅クローズアップ]",
            "crop_pos": "Bottom-Left",
            "zoom": 1.45,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "preset": "Heisei Cheki Mini (Pop)",
            "caption": "左下を拡大して切り抜き (Bottom-Left)",
        },
    ]

    rendered_images = []

    for idx, var in enumerate(variations):
        print(f"Rendering variation {idx+1}: {var['title']}...")
        cfg = InstantFrameConfig(
            style_preset=var["preset"],
            crop_position=var["crop_pos"],
            crop_zoom=var["zoom"],
            pan_x=var["pan_x"],
            pan_y=var["pan_y"],
            caption_text=var["caption"],
            date_string="auto",
            seed=42 + idx,
        )
        out_np, win_mask, card_mask, text_out = render_instant_film_frame(img_np, cfg)
        out_pil = Image.fromarray((out_np * 255.0).clip(0, 255).astype(np.uint8), mode="RGB")
        rendered_images.append((var["title"], out_pil))

    # 比較用グリッド画像の構築
    # 上段に元画像（全体縮小プレビュー）、下段に5枚のバリエーションを並べる
    print("Building comparison contact sheet...")
    card_target_h = 600
    scaled_cards = []
    for title, card in rendered_images:
        w_c, h_c = card.size
        new_w = int(round(w_c * (card_target_h / float(h_c))))
        card_res = card.resize((new_w, card_target_h), Image.Resampling.LANCZOS)
        scaled_cards.append((title, card_res))

    # 各カードの横幅 + マージン
    gap = 30
    total_cards_w = sum(c[1].size[0] for c in scaled_cards) + gap * (len(scaled_cards) - 1)
    sheet_w = max(1920, total_cards_w + 80)
    sheet_h = card_target_h + 380

    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 25, 28))
    draw = ImageDraw.Draw(sheet)

    # ヘッダー描画
    try:
        font_title = ImageFont.truetype("arial.ttf", 32)
        font_sub = ImageFont.truetype("arial.ttf", 20)
        font_card = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title
        font_card = font_title

    draw.text((40, 25), "InstantFilmFrame - Crop & Framing Verification (Real Test)", fill=(255, 255, 255), font=font_title)
    draw.text((40, 68), f"Source Image: {os.path.basename(input_path)} ({w_orig}x{h_orig})  |  Anchor + Zoom Framing Demo", fill=(180, 185, 195), font=font_sub)

    # 元画像のミニ全体プレビュー（上部中央・右寄り）
    preview_h = 160
    preview_w = int(round(w_orig * (preview_h / float(h_orig))))
    preview_pil = pil_raw.resize((preview_w, preview_h), Image.Resampling.LANCZOS)
    prev_x = sheet_w - preview_w - 40
    prev_y = 20
    sheet.paste(preview_pil, (prev_x, prev_y))
    draw.rectangle([prev_x - 1, prev_y - 1, prev_x + preview_w, prev_y + preview_h], outline=(100, 105, 120), width=1)
    draw.text((prev_x, prev_y + preview_h + 5), f"Original 16:9 View", fill=(150, 155, 165), font=font_card)

    # 下段に各バリエーションを配置
    cards_start_x = (sheet_w - total_cards_w) // 2
    cur_x = cards_start_x
    cards_y = 260

    for title, card_img in scaled_cards:
        cw, ch = card_img.size
        # タイトルテキスト
        draw.text((cur_x, cards_y - 30), title, fill=(240, 240, 245), font=font_card)
        sheet.paste(card_img, (cur_x, cards_y))
        cur_x += cw + gap

    out_file = os.path.join(assets_dir, "crop_framing_test.png")
    sheet.save(out_file, quality=95)
    print(f"Saved comparison test sheet to: {out_file}")

    # 個別画像も保存
    for idx, (title, card_img) in enumerate(rendered_images):
        single_path = os.path.join(assets_dir, f"crop_sample_{idx+1}_{variations[idx]['crop_pos']}.png")
        card_img.save(single_path, quality=95)
        print(f"Saved single sample: {single_path}")


if __name__ == "__main__":
    main()
