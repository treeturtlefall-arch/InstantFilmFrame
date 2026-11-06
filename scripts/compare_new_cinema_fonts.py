"""
InstantFilmFrame - Cinema Monologue 新候補フォント比較検証スクリプト
1. しねきゃぷしょん (Cinecaption: 映画字幕・1.59MB)
2. Pinyon Script (流麗カリグラフィー・0.14MB)
3. Shippori Mincho (しっぽり明朝・8.28MB)
4. Caveat Brush (流麗英字・0.30MB)
5. Slackside One (脱力サインペン・0.17MB)
黒フレーム×銀ペンにおけるアゴ等倍ストリップおよび全体カードを生成する。
"""
import os
import sys
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PACKAGE_ROOT)

import instant_config
from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame

TARGET_FONTS = [
    {
        "id": "Cinecaption",
        "name": "しねきゃぷしょん",
        "desc": "洋画の手書き映画字幕（大本命）",
        "file": "cinecaption.ttf",
        "norm": 1.04,
        "size": "1.59 MB",
        "license": "独自フリー (商用・再配布可)",
    },
    {
        "id": "PinyonScript",
        "name": "Pinyon Script",
        "desc": "流麗英字カリグラフィー・映画タイトル",
        "file": "PinyonScript-Regular.ttf",
        "norm": 1.25,
        "size": "0.14 MB",
        "license": "SIL OFL 1.1 (極小サイズ)",
    },
    {
        "id": "ShipporiMincho",
        "name": "しっぽり明朝",
        "desc": "文芸シネマ明朝・映画クレジット",
        "file": "ShipporiMincho-Regular.ttf",
        "norm": 1.02,
        "size": "8.28 MB",
        "license": "SIL OFL 1.1",
    },
    {
        "id": "CaveatBrush",
        "name": "Caveat Brush",
        "desc": "流麗英字スクリプト・サイン調",
        "file": "CaveatBrush-Regular.ttf",
        "norm": 1.15,
        "size": "0.30 MB",
        "license": "SIL OFL 1.1",
    },
    {
        "id": "SlacksideOne",
        "name": "Slackside One",
        "desc": "脱力サインペン英字",
        "file": "SlacksideOne-Regular.ttf",
        "norm": 1.18,
        "size": "0.17 MB",
        "license": "SIL OFL 1.1",
    },
]

PATTERNS = [
    {
        "id": "p1_subtitle",
        "title": "Pattern 1: 映画日本語字幕（モノローグ）",
        "caption": "きっと、すべてうまくいくよ。",
        "date": "'98 09 15",
    },
    {
        "id": "p2_title",
        "title": "Pattern 2: 英語映画タイトル・夜のシネマ",
        "caption": "Tokyo Midnight Dream '98",
        "date": "'98 09 15",
    },
    {
        "id": "p3_quote",
        "title": "Pattern 3: 英語字幕引用・エピローグ",
        "caption": "Stay young, stay wild. - Epilogue",
        "date": "Scene 42",
    },
]

def load_source_image(max_dim=700):
    source_path = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"
    if os.path.exists(source_path):
        im = Image.open(source_path).convert("RGB")
        w, h = im.size
        if max(w, h) > max_dim:
            scale = max_dim / max(w, h)
            im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        return np.array(im, dtype=np.float32) / 255.0
    h, w = 600, 450
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            arr[y, x, 0] = int(220 - 50 * (y / h))
            arr[y, x, 1] = int(180 + 30 * (x / w))
            arr[y, x, 2] = int(160 + 70 * (y / h))
    return np.array(Image.fromarray(arr, mode="RGB"), dtype=np.float32) / 255.0

def main():
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "font_comparisons", "cinema_new")
    os.makedirs(out_dir, exist_ok=True)
    
    artifact_dir = r"C:\Users\coffe\.gemini\antigravity\brain\c93a0a41-bbc8-46cc-be5f-9a22953815bc"

    print("==================================================")
    print("Cinema Monologue 新候補フォント比較レンダリング開始")
    print(f"出力先: {out_dir}")
    print("==================================================")

    base_img = load_source_image(max_dim=700)

    for f in TARGET_FONTS:
        instant_config.HANDWRITING_FONTS[f["name"]] = f["file"]
        instant_config.FONT_NORM_FACTORS[f["name"]] = f["norm"]

    rendered_cards = {}
    chin_crops = {}

    for f_idx, f in enumerate(TARGET_FONTS):
        print(f"\n--- [{f['name']}] ({f['desc']}) ---")
        for p_idx, p in enumerate(PATTERNS):
            print(f"  Rendering {p['title']}...")
            cfg = InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                emulation_strength=65,
                paper_tone="Matte Black",
                paper_texture=50,
                caption_text=p["caption"],
                date_string=p["date"],
                handwriting_style=f["name"],
                ink_color="Metallic Silver",
                layout_mode="Center Caption + Right Date",
                font_scale=1.0,
                seed=42 + f_idx * 10 + p_idx,
            )
            res_np, win_mask, card_mask, _ = render_instant_film_frame(base_img, cfg)
            card_pil = Image.fromarray((res_np * 255.0).astype(np.uint8))
            
            key = (f["id"], p["id"])
            rendered_cards[key] = card_pil

            h, w = res_np.shape[:2]
            chin_top = int(h * 0.72)
            chin_pil = card_pil.crop((0, chin_top, w, h))
            chin_crops[key] = chin_pil

            single_path = os.path.join(out_dir, f"{f['id']}_{p['id']}.png")
            card_pil.save(single_path)

    # ---------------------------------------------------------
    # シート 1: アゴ部分（等倍ストリップ比較シート）
    # ---------------------------------------------------------
    print("\n[生成中] 01_cinema_new_chin_strips.png (アゴ等倍ストリップ比較)...")
    
    first_chin = next(iter(chin_crops.values()))
    chin_w, chin_h = first_chin.size

    font_header = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 22)
    font_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 15)
    font_badge = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 13)

    label_col_w = 260
    pad = 16
    header_h = 90
    col_header_h = 40

    total_w = label_col_w + len(PATTERNS) * (chin_w + pad) + pad
    total_h = header_h + col_header_h + len(TARGET_FONTS) * (chin_h + pad) + pad

    strip_sheet = Image.new("RGB", (total_w, total_h), (242, 242, 245))
    draw_s = ImageDraw.Draw(strip_sheet)

    draw_s.rectangle([0, 0, total_w, header_h], fill=(28, 30, 36))
    draw_s.text((24, 18), "Cinema Monologue 新候補フォント アゴ余白ストリップ比較", fill=(255, 255, 255), font=font_header)
    draw_s.text((26, 52), "映画字幕（しねきゃぷしょん）/ カリグラフィー（Pinyon Script）/ 文芸明朝（しっぽり明朝）の比較 (原寸)", fill=(180, 185, 195), font=font_sub)

    curr_x = label_col_w
    for p in PATTERNS:
        draw_s.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += chin_w + pad

    curr_y = header_h + col_header_h
    for f in TARGET_FONTS:
        draw_s.rectangle([pad, curr_y, label_col_w - pad, curr_y + chin_h], fill=(255, 255, 255), outline=(210, 210, 215))
        draw_s.text((pad + 12, curr_y + 14), f["name"], fill=(20, 20, 25), font=font_sub)
        draw_s.text((pad + 12, curr_y + 38), f["desc"][:20], fill=(80, 80, 90), font=font_badge)
        draw_s.text((pad + 12, curr_y + 60), f"容量: {f['size']}", fill=(110, 110, 120), font=font_badge)
        draw_s.text((pad + 12, curr_y + 80), f"License: {f['license']}", fill=(110, 110, 120), font=font_badge)

        p_x = label_col_w
        for p in PATTERNS:
            chin_img = chin_crops[(f["id"], p["id"])]
            strip_sheet.paste(chin_img, (p_x, curr_y))
            draw_s.rectangle([p_x, curr_y, p_x + chin_w, curr_y + chin_h], outline=(200, 200, 205), width=1)
            p_x += chin_w + pad

        curr_y += chin_h + pad

    strips_path = os.path.join(out_dir, "01_cinema_new_chin_strips.png")
    strip_sheet.save(strips_path)
    print(f"Saved: {strips_path}")

    # ---------------------------------------------------------
    # シート 2: 全体カードコンタクトシート
    # ---------------------------------------------------------
    print("\n[生成中] 02_cinema_new_full_cards.png (全体カードグリッド)...")
    
    first_card = next(iter(rendered_cards.values()))
    card_w, card_h = first_card.size
    
    thumb_w = 280
    scale = thumb_w / card_w
    thumb_h = int(card_h * scale)

    grid_w = label_col_w + len(PATTERNS) * (thumb_w + pad) + pad
    grid_h = header_h + col_header_h + len(TARGET_FONTS) * (thumb_h + pad) + pad

    grid_sheet = Image.new("RGB", (grid_w, grid_h), (242, 242, 245))
    draw_g = ImageDraw.Draw(grid_sheet)

    draw_g.rectangle([0, 0, grid_w, header_h], fill=(28, 30, 36))
    draw_g.text((24, 18), "Cinema Monologue 新候補 全体カード俯瞰バランス比較", fill=(255, 255, 255), font=font_header)
    draw_g.text((26, 52), "黒フレームチェキ全体における映画字幕・カリグラフィー文字と写真のシネマ感検証", fill=(180, 185, 195), font=font_sub)

    curr_x = label_col_w
    for p in PATTERNS:
        draw_g.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += thumb_w + pad

    curr_y = header_h + col_header_h
    for f in TARGET_FONTS:
        draw_g.rectangle([pad, curr_y, label_col_w - pad, curr_y + thumb_h], fill=(255, 255, 255), outline=(210, 210, 215))
        draw_g.text((pad + 12, curr_y + 18), f["name"], fill=(20, 20, 25), font=font_sub)
        draw_g.text((pad + 12, curr_y + 44), f["desc"][:20], fill=(80, 80, 90), font=font_badge)
        draw_g.text((pad + 12, curr_y + 70), f"容量: {f['size']}", fill=(110, 110, 120), font=font_badge)
        draw_g.text((pad + 12, curr_y + 92), f"License: {f['license']}", fill=(110, 110, 120), font=font_badge)

        p_x = label_col_w
        for p in PATTERNS:
            card_img = rendered_cards[(f["id"], p["id"])]
            card_thumb = card_img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            grid_sheet.paste(card_thumb, (p_x, curr_y))
            draw_g.rectangle([p_x, curr_y, p_x + thumb_w, curr_y + thumb_h], outline=(180, 180, 190), width=1)
            p_x += thumb_w + pad

        curr_y += thumb_h + pad

    grid_path = os.path.join(out_dir, "02_cinema_new_full_cards.png")
    grid_sheet.save(grid_path)
    print(f"Saved: {grid_path}")

    # アーティファクトディレクトリへコピー
    if os.path.exists(artifact_dir):
        shutil.copy2(strips_path, os.path.join(artifact_dir, "cinema_new_chin_strips.png"))
        shutil.copy2(grid_path, os.path.join(artifact_dir, "cinema_new_full_cards.png"))
        print(f"Copied to artifact directory: {artifact_dir}")

    print("\n==================================================")
    print("完了！新候補フォント比較画像が出力されました。")
    print("==================================================")

if __name__ == "__main__":
    main()
