"""
InstantFilmFrame - 内海フォント vs 瀬戸フォント 直接対決検証スクリプト
2書体の微細な筆致差（ひらがな曲線、漢字バランス、英数記号、拡大ディテール）を徹底比較し、
内海フォント（25.2MB）を瀬戸フォント（13.1MB）に統合・スリム化可能かを検証する。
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
        "id": "NaikaiFont",
        "name": "内海フォント",
        "desc": "現行Auto (25.2 MB)",
        "file": "NaikaiFont-Regular.ttf",
        "norm": 1.00,
        "size": "25.2 MB",
    },
    {
        "id": "SetoFont",
        "name": "瀬戸フォント",
        "desc": "スリム化候補 (13.1 MB / 約50%減)",
        "file": "SetoFont.ttf",
        "norm": 1.00,
        "size": "13.1 MB",
    },
]

PATTERNS = [
    {
        "id": "p1_kana",
        "title": "Pattern 1: ひらがな曲線・促音・濁点",
        "caption": "放課後アイスとチェキ日和☆ ぎゅっと",
        "date": "'99 07 20",
    },
    {
        "id": "p2_kanji",
        "title": "Pattern 2: 漢字の丸まり・手書きバランス",
        "caption": "平成十三年 夏祭り 秘密の思い出",
        "date": "'01 08 15",
    },
    {
        "id": "p3_symbols",
        "title": "Pattern 3: 英数・ハート・顔文字記号",
        "caption": "LOVE & PEACE! 1999 (o^^o) ☆",
        "date": "'99 12 31",
    },
    {
        "id": "p4_short",
        "title": "Pattern 4: 王道チェキ落書き（ズッ友）",
        "caption": "ずっとズッ友！！大好き☆",
        "date": "'99 08 14",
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
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "font_comparisons", "naikai_vs_seto")
    os.makedirs(out_dir, exist_ok=True)
    
    artifact_dir = r"C:\Users\coffe\.gemini\antigravity\brain\c93a0a41-bbc8-46cc-be5f-9a22953815bc"

    print("==================================================")
    print("内海フォント vs 瀬戸フォント: 直接対決レンダリング開始")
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
                emulation_strength=55,
                paper_tone="Pure White",
                paper_texture=40,
                caption_text=p["caption"],
                date_string=p["date"],
                handwriting_style=f["name"],
                ink_color="Posca Pink",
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

    # ---------------------------------------------------------
    # シート 1: パターン別 交互上下比較 (Pattern-by-Pattern Direct Strips)
    # ---------------------------------------------------------
    print("\n[生成中] 01_naikai_vs_seto_chin_strips.png (交互上下ストリップ)...")
    
    first_chin = next(iter(chin_crops.values()))
    chin_w, chin_h = first_chin.size

    font_header = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 22)
    font_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 15)
    font_badge = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 13)

    label_w = 260
    pad = 16
    header_h = 90
    pat_header_h = 40
    pair_h = pat_header_h + (chin_h * 2) + 8

    total_w = label_w + chin_w + pad * 2
    total_h = header_h + len(PATTERNS) * (pair_h + pad) + pad

    strip_sheet = Image.new("RGB", (total_w, total_h), (242, 242, 245))
    draw_s = ImageDraw.Draw(strip_sheet)

    draw_s.rectangle([0, 0, total_w, header_h], fill=(28, 30, 36))
    draw_s.text((24, 18), "内海フォント vs 瀬戸フォント アゴ余白直接対決", fill=(255, 255, 255), font=font_header)
    draw_s.text((26, 52), "同一テキスト・同一インクによる上下直接対比（内海: 25.2MB vs 瀬戸: 13.1MB）", fill=(180, 185, 195), font=font_sub)

    curr_y = header_h + pad
    for p in PATTERNS:
        # パターンセクションヘッダー
        draw_s.rectangle([pad, curr_y, total_w - pad, curr_y + pat_header_h - 4], fill=(225, 228, 235))
        draw_s.text((pad + 12, curr_y + 8), p["title"] + f"  「{p['caption']}」", fill=(40, 45, 55), font=font_sub)
        curr_y += pat_header_h

        # 内海フォント (上)
        u_chin = chin_crops[("NaikaiFont", p["id"])]
        draw_s.rectangle([pad, curr_y, pad + label_w, curr_y + chin_h], fill=(255, 240, 245), outline=(230, 180, 200))
        draw_s.text((pad + 12, curr_y + 20), "内海フォント (現行Auto)", fill=(160, 20, 60), font=font_sub)
        draw_s.text((pad + 12, curr_y + 46), "容量: 25.2 MB / リアル手書き丸文字", fill=(90, 90, 100), font=font_badge)
        strip_sheet.paste(u_chin, (pad + label_w + 8, curr_y))
        draw_s.rectangle([pad + label_w + 8, curr_y, pad + label_w + 8 + chin_w, curr_y + chin_h], outline=(200, 200, 205), width=1)
        curr_y += chin_h + 4

        # 瀬戸フォント (下)
        s_chin = chin_crops[("SetoFont", p["id"])]
        draw_s.rectangle([pad, curr_y, pad + label_w, curr_y + chin_h], fill=(240, 248, 255), outline=(180, 210, 240))
        draw_s.text((pad + 12, curr_y + 20), "瀬戸フォント (スリム化候補)", fill=(20, 80, 160), font=font_sub)
        draw_s.text((pad + 12, curr_y + 46), "容量: 13.1 MB (-12.1MB軽量化)", fill=(90, 90, 100), font=font_badge)
        strip_sheet.paste(s_chin, (pad + label_w + 8, curr_y))
        draw_s.rectangle([pad + label_w + 8, curr_y, pad + label_w + 8 + chin_w, curr_y + chin_h], outline=(200, 200, 205), width=1)
        curr_y += chin_h + pad

    strips_path = os.path.join(out_dir, "01_naikai_vs_seto_chin_strips.png")
    strip_sheet.save(strips_path)
    print(f"Saved: {strips_path}")

    # ---------------------------------------------------------
    # シート 2: 代表文字の拡大クローズアップ (200% Zoom)
    # 文字中央部（「放課後」「アイス」「ズッ友」「☆ '99」）を切り出して2倍拡大
    # ---------------------------------------------------------
    print("\n[生成中] 02_naikai_vs_seto_glyph_zoom.png (200%拡大詳細)...")
    
    # Pattern 1 (放課後アイス) と Pattern 4 (ズッ友) の文字領域をクローズアップ
    zoom_w = 420
    zoom_h = 70
    
    # アゴ画像の文字周辺をクロップ
    crop_x1 = int((chin_w - zoom_w) / 2)
    crop_y1 = int((chin_h - zoom_h) / 2) + 4
    
    sample_pats = [PATTERNS[0], PATTERNS[3]] # 放課後アイス, ズッ友
    
    zoom_sheet_w = 950
    zoom_sheet_h = 420
    zoom_sheet = Image.new("RGB", (zoom_sheet_w, zoom_sheet_h), (255, 255, 255))
    draw_z = ImageDraw.Draw(zoom_sheet)
    
    draw_z.rectangle([0, 0, zoom_sheet_w, 65], fill=(28, 30, 36))
    draw_z.text((20, 14), "200% 等倍拡大ディテール比較（線の太さ・角丸・筆跡の揺らぎ）", fill=(255, 255, 255), font=font_header)
    
    zy = 85
    for sp in sample_pats:
        draw_z.text((24, zy), f"対象テキスト: 「{sp['caption']}」", fill=(40, 45, 55), font=font_sub)
        zy += 30
        
        # 内海
        u_crop = chin_crops[("NaikaiFont", sp["id"])].crop((crop_x1, crop_y1, crop_x1 + zoom_w, crop_y1 + zoom_h))
        u_zoom = u_crop.resize((zoom_w * 2, zoom_h * 2), Image.Resampling.NEAREST)
        draw_z.text((24, zy + 45), "内海フォント\n(25.2 MB)", fill=(160, 20, 60), font=font_badge)
        zoom_sheet.paste(u_zoom, (120, zy))
        draw_z.rectangle([120, zy, 120 + zoom_w * 2, zy + zoom_h * 2], outline=(220, 150, 180), width=2)
        zy += zoom_h * 2 + 10
        
        # 瀬戸
        s_crop = chin_crops[("SetoFont", sp["id"])].crop((crop_x1, crop_y1, crop_x1 + zoom_w, crop_y1 + zoom_h))
        s_zoom = s_crop.resize((zoom_w * 2, zoom_h * 2), Image.Resampling.NEAREST)
        draw_z.text((24, zy + 45), "瀬戸フォント\n(13.1 MB)", fill=(20, 80, 160), font=font_badge)
        zoom_sheet.paste(s_zoom, (120, zy))
        draw_z.rectangle([120, zy, 120 + zoom_w * 2, zy + zoom_h * 2], outline=(150, 180, 220), width=2)
        zy += zoom_h * 2 + 25

    zoom_path = os.path.join(out_dir, "02_naikai_vs_seto_glyph_zoom.png")
    zoom_sheet.save(zoom_path)
    print(f"Saved: {zoom_path}")

    # ---------------------------------------------------------
    # シート 3: 全体カード並列比較 (Full Cards Side-by-Side)
    # ---------------------------------------------------------
    print("\n[生成中] 03_naikai_vs_seto_full_cards.png (全体カード並列)...")
    
    first_card = next(iter(rendered_cards.values()))
    card_w, card_h = first_card.size
    
    thumb_w = 260
    scale = thumb_w / card_w
    thumb_h = int(card_h * scale)

    full_w = pad + len(PATTERNS) * (thumb_w * 2 + pad * 2)
    # 4パターン × 2フォント横並び
    # レイアウト: 4列（各パターン）× 2行（内海 / 瀬戸）
    grid_w = label_w + len(PATTERNS) * (thumb_w + pad) + pad
    grid_h = header_h + 40 + (thumb_h * 2) + pad * 3

    full_sheet = Image.new("RGB", (grid_w, grid_h), (242, 242, 245))
    draw_f = ImageDraw.Draw(full_sheet)

    draw_f.rectangle([0, 0, grid_w, header_h], fill=(28, 30, 36))
    draw_f.text((24, 18), "内海フォント vs 瀬戸フォント 全体カード俯瞰比較", fill=(255, 255, 255), font=font_header)
    draw_f.text((26, 52), "チェキ写真全体における遠目での印象・馴染み具合の違いを検証", fill=(180, 185, 195), font=font_sub)

    # パターン列ヘッダー
    curr_x = label_w
    for p in PATTERNS:
        draw_f.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += thumb_w + pad

    # 内海行
    curr_y = header_h + 40
    draw_f.rectangle([pad, curr_y, label_w - pad, curr_y + thumb_h], fill=(255, 240, 245), outline=(230, 180, 200))
    draw_f.text((pad + 12, curr_y + 20), "内海フォント", fill=(160, 20, 60), font=font_sub)
    draw_f.text((pad + 12, curr_y + 48), "現行Auto (25.2 MB)", fill=(90, 90, 100), font=font_badge)

    p_x = label_w
    for p in PATTERNS:
        c_img = rendered_cards[("NaikaiFont", p["id"])].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        full_sheet.paste(c_img, (p_x, curr_y))
        draw_f.rectangle([p_x, curr_y, p_x + thumb_w, curr_y + thumb_h], outline=(200, 200, 205), width=1)
        p_x += thumb_w + pad

    # 瀬戸行
    curr_y += thumb_h + pad
    draw_f.rectangle([pad, curr_y, label_w - pad, curr_y + thumb_h], fill=(240, 248, 255), outline=(180, 210, 240))
    draw_f.text((pad + 12, curr_y + 20), "瀬戸フォント", fill=(20, 80, 160), font=font_sub)
    draw_f.text((pad + 12, curr_y + 48), "スリム化候補 (13.1 MB)", fill=(90, 90, 100), font=font_badge)

    p_x = label_w
    for p in PATTERNS:
        c_img = rendered_cards[("SetoFont", p["id"])].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        full_sheet.paste(c_img, (p_x, curr_y))
        draw_f.rectangle([p_x, curr_y, p_x + thumb_w, curr_y + thumb_h], outline=(200, 200, 205), width=1)
        p_x += thumb_w + pad

    full_path = os.path.join(out_dir, "03_naikai_vs_seto_full_cards.png")
    full_sheet.save(full_path)
    print(f"Saved: {full_path}")

    # アーティファクトディレクトリへコピー
    if os.path.exists(artifact_dir):
        shutil.copy2(strips_path, os.path.join(artifact_dir, "naikai_vs_seto_chin_strips.png"))
        shutil.copy2(zoom_path, os.path.join(artifact_dir, "naikai_vs_seto_glyph_zoom.png"))
        shutil.copy2(full_path, os.path.join(artifact_dir, "naikai_vs_seto_full_cards.png"))
        print(f"Copied to artifact directory: {artifact_dir}")

    print("\n==================================================")
    print("完了！内海 vs 瀬戸 比較画像が出力されました。")
    print("==================================================")

if __name__ == "__main__":
    main()
