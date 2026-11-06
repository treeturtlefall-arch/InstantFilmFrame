"""
InstantFilmFrame - 佑字3兄弟（肅・朴・舞）直接対決検証スクリプト
Syuku (肅: 8.4MB) vs Boku (朴: 8.5MB) vs Mai (舞: 8.5MB) の筆致差を徹底比較し、
1〜2書体を削除して 8.5MB〜17MB のスリム化を図るための判断材料を生成する。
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
        "id": "YujiSyuku",
        "name": "Yuji Syuku (佑字 肅)",
        "desc": "肅（しゅく）: 端正・引き締まった硬筆万年筆調（現行Auto）",
        "file": "YujiSyuku-Regular.ttf",
        "norm": 1.05,
        "size": "8.4 MB",
    },
    {
        "id": "YujiBoku",
        "name": "Yuji Boku (佑字 朴)",
        "desc": "朴（ぼく）: 素朴・飾り気のない温かみのある太め筆致",
        "file": "YujiBoku-Regular.ttf",
        "norm": 1.02,
        "size": "8.5 MB",
    },
    {
        "id": "YujiMai",
        "name": "Yuji Mai (佑字 舞)",
        "desc": "舞（まい）: 舞うような軽やかさ・流麗な草書連綿調",
        "file": "YujiMai-Regular.ttf",
        "norm": 1.05,
        "size": "8.5 MB",
    },
]

PATTERNS = [
    {
        "id": "p1_record",
        "title": "Pattern 1: 昭和古文書・硬筆漢字",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "p2_classic",
        "title": "Pattern 2: 古典手記・ひらがな連綿曲線",
        "caption": "ゆく河の流れは絶えずして、元の水にあらず。",
        "date": "'72 05 10",
    },
    {
        "id": "p3_fieldnote",
        "title": "Pattern 3: 学術観察・英数フィールドノート",
        "caption": "Botanical Note: Iris 1974 / Kyoto",
        "date": "'74 06 20",
    },
    {
        "id": "p4_kyoto",
        "title": "Pattern 4: 情緒的短文・夕暮れの鐘",
        "caption": "古都の夕暮れ、鐘の音。",
        "date": "'76 10 28",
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
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "font_comparisons", "yuji_showdown")
    os.makedirs(out_dir, exist_ok=True)
    
    artifact_dir = r"C:\Users\coffe\.gemini\antigravity\brain\c93a0a41-bbc8-46cc-be5f-9a22953815bc"

    print("==================================================")
    print("佑字3兄弟 直接対決レンダリング開始")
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
                emulation_strength=70,
                paper_tone="Aged Vintage",
                paper_texture=55,
                caption_text=p["caption"],
                date_string=p["date"],
                handwriting_style=f["name"],
                ink_color="Stamp Navy",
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
    # シート 1: パターン別 佑字3段直接対決ストリップ
    # ---------------------------------------------------------
    print("\n[生成中] 01_yuji_chin_strips.png (3段直接対決ストリップ)...")
    
    first_chin = next(iter(chin_crops.values()))
    chin_w, chin_h = first_chin.size

    font_header = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 22)
    font_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 15)
    font_badge = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 13)

    label_w = 260
    pad = 16
    header_h = 90
    pat_header_h = 40
    group_h = pat_header_h + (chin_h * 3) + 12

    total_w = label_w + chin_w + pad * 2
    total_h = header_h + len(PATTERNS) * (group_h + pad) + pad

    strip_sheet = Image.new("RGB", (total_w, total_h), (242, 242, 245))
    draw_s = ImageDraw.Draw(strip_sheet)

    draw_s.rectangle([0, 0, total_w, header_h], fill=(28, 30, 36))
    draw_s.text((24, 18), "佑字3兄弟（肅・朴・舞）アゴ余白直接対決", fill=(255, 255, 255), font=font_header)
    draw_s.text((26, 52), "同じテキスト・経年紙×藍インクにおける筆致差（肅: 端正硬筆 vs 朴: 素朴太筆 vs 舞: 流麗草書）", fill=(180, 185, 195), font=font_sub)

    colors = {
        "YujiSyuku": ((245, 248, 255), (180, 205, 240), (20, 60, 140), "佑字 肅 (Syuku) - 端正"),
        "YujiBoku": ((255, 250, 240), (235, 210, 175), (140, 80, 20), "佑字 朴 (Boku) - 素朴"),
        "YujiMai": ((250, 245, 255), (220, 195, 240), (100, 30, 140), "佑字 舞 (Mai) - 流麗"),
    }

    curr_y = header_h + pad
    for p in PATTERNS:
        draw_s.rectangle([pad, curr_y, total_w - pad, curr_y + pat_header_h - 4], fill=(225, 228, 235))
        draw_s.text((pad + 12, curr_y + 8), p["title"] + f"  「{p['caption']}」", fill=(40, 45, 55), font=font_sub)
        curr_y += pat_header_h

        for f in TARGET_FONTS:
            bg_col, border_col, text_col, title_txt = colors[f["id"]]
            c_chin = chin_crops[(f["id"], p["id"])]
            
            draw_s.rectangle([pad, curr_y, pad + label_w, curr_y + chin_h], fill=bg_col, outline=border_col)
            draw_s.text((pad + 12, curr_y + 16), title_txt, fill=text_col, font=font_sub)
            draw_s.text((pad + 12, curr_y + 42), f["desc"][:24], fill=(80, 80, 90), font=font_badge)
            draw_s.text((pad + 12, curr_y + 64), f"容量: {f['size']}", fill=(110, 110, 120), font=font_badge)

            strip_sheet.paste(c_chin, (pad + label_w + 8, curr_y))
            draw_s.rectangle([pad + label_w + 8, curr_y, pad + label_w + 8 + chin_w, curr_y + chin_h], outline=(200, 200, 205), width=1)
            curr_y += chin_h + 4

        curr_y += pad

    strips_path = os.path.join(out_dir, "01_yuji_chin_strips.png")
    strip_sheet.save(strips_path)
    print(f"Saved: {strips_path}")

    # ---------------------------------------------------------
    # シート 2: 代表文字の200%拡大ディテール
    # ---------------------------------------------------------
    print("\n[生成中] 02_yuji_glyph_zoom.png (200%拡大詳細)...")
    
    zoom_w = 420
    zoom_h = 70
    crop_x1 = int((chin_w - zoom_w) / 2)
    crop_y1 = int((chin_h - zoom_h) / 2) + 4
    
    sample_pats = [PATTERNS[0], PATTERNS[1]] # 昭和秋琥珀, ゆく河
    
    zoom_sheet_w = 950
    zoom_sheet_h = 580
    zoom_sheet = Image.new("RGB", (zoom_sheet_w, zoom_sheet_h), (255, 255, 255))
    draw_z = ImageDraw.Draw(zoom_sheet)
    
    draw_z.rectangle([0, 0, zoom_sheet_w, 65], fill=(28, 30, 36))
    draw_z.text((20, 14), "佑字3兄弟 200% 等倍拡大ディテール（線の強弱・払いの鋭さ・丸み）", fill=(255, 255, 255), font=font_header)
    
    zy = 80
    for sp in sample_pats:
        draw_z.text((24, zy), f"対象テキスト: 「{sp['caption']}」", fill=(40, 45, 55), font=font_sub)
        zy += 28

        for f in TARGET_FONTS:
            bg_col, border_col, text_col, title_txt = colors[f["id"]]
            c_crop = chin_crops[(f["id"], sp["id"])].crop((crop_x1, crop_y1, crop_x1 + zoom_w, crop_y1 + zoom_h))
            c_zoom = c_crop.resize((zoom_w * 2, zoom_h * 2), Image.Resampling.NEAREST)
            
            draw_z.text((24, zy + 45), f["name"].split(" (")[1].replace(")", ""), fill=text_col, font=font_sub)
            zoom_sheet.paste(c_zoom, (120, zy))
            draw_z.rectangle([120, zy, 120 + zoom_w * 2, zy + zoom_h * 2], outline=border_col, width=2)
            zy += zoom_h * 2 + 8
        zy += 16

    zoom_path = os.path.join(out_dir, "02_yuji_glyph_zoom.png")
    zoom_sheet.save(zoom_path)
    print(f"Saved: {zoom_path}")

    # ---------------------------------------------------------
    # シート 3: 全体カード並列比較 (Full Cards 3x4)
    # ---------------------------------------------------------
    print("\n[生成中] 03_yuji_full_cards.png (全体カードグリッド)...")
    
    first_card = next(iter(rendered_cards.values()))
    card_w, card_h = first_card.size
    
    thumb_w = 260
    scale = thumb_w / card_w
    thumb_h = int(card_h * scale)

    grid_w = label_w + len(PATTERNS) * (thumb_w + pad) + pad
    grid_h = header_h + 40 + (thumb_h * 3) + pad * 4

    full_sheet = Image.new("RGB", (grid_w, grid_h), (242, 242, 245))
    draw_f = ImageDraw.Draw(full_sheet)

    draw_f.rectangle([0, 0, grid_w, header_h], fill=(28, 30, 36))
    draw_f.text((24, 18), "佑字3兄弟 全体カード俯瞰バランス比較", fill=(255, 255, 255), font=font_header)
    draw_f.text((26, 52), "チェキ写真全体における遠目での印象・万年筆らしさの違いを検証", fill=(180, 185, 195), font=font_sub)

    curr_x = label_w
    for p in PATTERNS:
        draw_f.text((curr_x + 10, header_h + 10), p["title"], fill=(60, 60, 70), font=font_sub)
        curr_x += thumb_w + pad

    curr_y = header_h + 40
    for f in TARGET_FONTS:
        bg_col, border_col, text_col, title_txt = colors[f["id"]]
        draw_f.rectangle([pad, curr_y, label_w - pad, curr_y + thumb_h], fill=bg_col, outline=border_col)
        draw_f.text((pad + 12, curr_y + 20), title_txt, fill=text_col, font=font_sub)
        draw_f.text((pad + 12, curr_y + 50), f"容量: {f['size']}", fill=(90, 90, 100), font=font_badge)

        p_x = label_w
        for p in PATTERNS:
            c_img = rendered_cards[(f["id"], p["id"])].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            full_sheet.paste(c_img, (p_x, curr_y))
            draw_f.rectangle([p_x, curr_y, p_x + thumb_w, curr_y + thumb_h], outline=(200, 200, 205), width=1)
            p_x += thumb_w + pad

        curr_y += thumb_h + pad

    full_path = os.path.join(out_dir, "03_yuji_full_cards.png")
    full_sheet.save(full_path)
    print(f"Saved: {full_path}")

    # アーティファクトディレクトリへコピー
    if os.path.exists(artifact_dir):
        shutil.copy2(strips_path, os.path.join(artifact_dir, "yuji_chin_strips.png"))
        shutil.copy2(zoom_path, os.path.join(artifact_dir, "yuji_glyph_zoom.png"))
        shutil.copy2(full_path, os.path.join(artifact_dir, "yuji_full_cards.png"))
        print(f"Copied to artifact directory: {artifact_dir}")

    print("\n==================================================")
    print("完了！佑字3兄弟 比較画像が出力されました。")
    print("==================================================")

if __name__ == "__main__":
    main()
