"""
InstantFilmFrame - Diary Pen 比較検証スクリプト
5書体 × 3テキストパターンでアゴ等倍ストリップおよび全体カードを生成し、
Auto選定と同梱整理のための比較シートを作成する。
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
        "id": "TekitouPoem",
        "name": "適当ポエム",
        "desc": "無造作日常メモ（現行Auto）",
        "file": "TekitouPoem.ttf",
        "norm": 1.05,
        "size": "5.5 MB",
        "license": "SIL OFL 1.1 (約16,100字網羅)",
    },
    {
        "id": "TekitouPoemBold",
        "name": "適当ポエム Bold",
        "desc": "サインペン調・太字",
        "file": "TekitouPoem_Bold.ttf",
        "norm": 1.05,
        "size": "5.5 MB",
        "license": "SIL OFL 1.1",
    },
    {
        "id": "ZenKurenaido",
        "name": "Zen Kurenaido",
        "desc": "丁寧ボールペン（旧仕様）",
        "file": "ZenKurenaido-Regular.ttf",
        "norm": 1.05,
        "size": "4.3 MB",
        "license": "SIL OFL 1.1",
    },
    {
        "id": "851Zatsu",
        "name": "851手書き雑",
        "desc": "生々しい殴り書きメモ",
        "file": "851tegaki_zatsu_normal_0883.ttf",
        "norm": 1.08,
        "size": "28.5 MB",
        "license": "独自フリー",
    },
    {
        "id": "Mushin",
        "name": "無心",
        "desc": "脱力ゆる手書き",
        "file": "mushin.otf",
        "norm": 1.04,
        "size": "4.0 MB",
        "license": "独自フリー",
    },
]

PATTERNS = [
    {
        "id": "p1_lyric",
        "title": "Pattern 1: 日本語日常・情景ポエム",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },
    {
        "id": "p2_english",
        "title": "Pattern 2: 英語メモ・日常日記",
        "caption": "Coffee & rainy afternoon at home.",
        "date": "Nov 24 '98",
    },
    {
        "id": "p3_scribble",
        "title": "Pattern 3: リアル走り書き・生活メモ",
        "caption": "牛乳とパン買うこと！ 忘れずに",
        "date": "12/24 17:30",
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
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "font_comparisons", "diary_pen")
    os.makedirs(out_dir, exist_ok=True)
    
    artifact_dir = r"C:\Users\coffe\.gemini\antigravity\brain\c93a0a41-bbc8-46cc-be5f-9a22953815bc"

    print("==================================================")
    print("Diary Pen: フォント比較レンダリング開始")
    print(f"出力先: {out_dir}")
    print("==================================================")

    base_img = load_source_image(max_dim=700)

    # フォント辞書に一時登録
    for f in TARGET_FONTS:
        instant_config.HANDWRITING_FONTS[f["name"]] = f["file"]
        instant_config.FONT_NORM_FACTORS[f["name"]] = f["norm"]

    rendered_cards = {}  # (font_id, pattern_id) -> PIL.Image
    chin_crops = {}      # (font_id, pattern_id) -> PIL.Image

    for f_idx, f in enumerate(TARGET_FONTS):
        print(f"\n--- [{f['name']}] ({f['desc']}) ---")
        for p_idx, p in enumerate(PATTERNS):
            print(f"  Rendering {p['title']}...")
            cfg = InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                emulation_strength=65,
                paper_tone="Pure White",
                paper_texture=50,
                caption_text=p["caption"],
                date_string=p["date"],
                handwriting_style=f["name"],
                ink_color="Ballpoint Blue",
                layout_mode="Center Caption + Right Date",
                font_scale=1.0,
                seed=42 + f_idx * 10 + p_idx,
            )
            res_np, win_mask, card_mask, _ = render_instant_film_frame(base_img, cfg)
            card_pil = Image.fromarray((res_np * 255.0).astype(np.uint8))
            
            key = (f["id"], p["id"])
            rendered_cards[key] = card_pil

            # アゴ部分切り出し (下28%)
            h, w = res_np.shape[:2]
            chin_top = int(h * 0.72)
            chin_pil = card_pil.crop((0, chin_top, w, h))
            chin_crops[key] = chin_pil

            single_path = os.path.join(out_dir, f"{f['id']}_{p['id']}.png")
            card_pil.save(single_path)

    # ---------------------------------------------------------
    # シート 1: アゴ部分（等倍ストリップ比較シート）
    # ---------------------------------------------------------
    print("\n[生成中] 01_diary_chin_strips.png (アゴ等倍ストリップ比較)...")
    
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

    # ヘッダー
    draw_s.rectangle([0, 0, total_w, header_h], fill=(28, 30, 36))
    draw_s.text((24, 18), "Diary Pen フォント筆致・アゴ余白ストリップ比較", fill=(255, 255, 255), font=font_header)
    draw_s.text((26, 52), "ボールペン（Ballpoint Blue）の筆圧掠れ・日常走り書き・大人の生活感検証 (原寸クロップ)", fill=(180, 185, 195), font=font_sub)

    # 列ヘッダー
    curr_x = label_col_w
    for p in PATTERNS:
        draw_s.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += chin_w + pad

    # 行（各フォント）
    curr_y = header_h + col_header_h
    for f in TARGET_FONTS:
        draw_s.rectangle([pad, curr_y, label_col_w - pad, curr_y + chin_h], fill=(255, 255, 255), outline=(210, 210, 215))
        draw_s.text((pad + 12, curr_y + 14), f["name"], fill=(20, 20, 25), font=font_sub)
        draw_s.text((pad + 12, curr_y + 38), f["desc"], fill=(80, 80, 90), font=font_badge)
        draw_s.text((pad + 12, curr_y + 60), f"容量: {f['size']}", fill=(110, 110, 120), font=font_badge)
        draw_s.text((pad + 12, curr_y + 80), f"License: {f['license']}", fill=(110, 110, 120), font=font_badge)

        p_x = label_col_w
        for p in PATTERNS:
            chin_img = chin_crops[(f["id"], p["id"])]
            strip_sheet.paste(chin_img, (p_x, curr_y))
            draw_s.rectangle([p_x, curr_y, p_x + chin_w, curr_y + chin_h], outline=(200, 200, 205), width=1)
            p_x += chin_w + pad

        curr_y += chin_h + pad

    strips_path = os.path.join(out_dir, "01_diary_chin_strips.png")
    strip_sheet.save(strips_path)
    print(f"Saved: {strips_path}")

    # ---------------------------------------------------------
    # シート 2: 全体カードコンタクトシート
    # ---------------------------------------------------------
    print("\n[生成中] 02_diary_full_cards.png (全体カードグリッド)...")
    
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
    draw_g.text((24, 18), "Diary Pen 全体カード俯瞰バランス比較", fill=(255, 255, 255), font=font_header)
    draw_g.text((26, 52), "チェキ縦長 (Portrait) フレーム全体におけるボールペン筆跡と写真の調和検証", fill=(180, 185, 195), font=font_sub)

    curr_x = label_col_w
    for p in PATTERNS:
        draw_g.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += thumb_w + pad

    curr_y = header_h + col_header_h
    for f in TARGET_FONTS:
        draw_g.rectangle([pad, curr_y, label_col_w - pad, curr_y + thumb_h], fill=(255, 255, 255), outline=(210, 210, 215))
        draw_g.text((pad + 12, curr_y + 18), f["name"], fill=(20, 20, 25), font=font_sub)
        draw_g.text((pad + 12, curr_y + 44), f["desc"], fill=(80, 80, 90), font=font_badge)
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

    grid_path = os.path.join(out_dir, "02_diary_full_cards.png")
    grid_sheet.save(grid_path)
    print(f"Saved: {grid_path}")

    # アーティファクトディレクトリへコピー
    if os.path.exists(artifact_dir):
        shutil.copy2(strips_path, os.path.join(artifact_dir, "diary_chin_strips.png"))
        shutil.copy2(grid_path, os.path.join(artifact_dir, "diary_full_cards.png"))
        print(f"Copied to artifact directory: {artifact_dir}")

    print("\n==================================================")
    print("完了！比較画像が出力されました。")
    print("==================================================")

if __name__ == "__main__":
    main()
