"""
InstantFilmFrame - 手書きフォント総合ショーケース生成スクリプト
既存6書体 ＋ 新規取得14書体の全20+フォントを比較レンダリングし、
全体コンタクトシートおよび質感クローズアップ画像を生成します。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# パス設定
PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PACKAGE_ROOT)

import instant_config
from instant_config import InstantFrameConfig, INK_COLORS, INK_PHYSICS
from instant_frame import render_instant_film_frame

# ショーケース対象フォント定義
# (表示名, フォントファイル名, 推奨インク, 推奨用紙, 視覚正規化係数, ライセンス表記)
SHOWCASE_FONTS = [
    # --- 1. 太マーカー・油性マジック系 ---
    {
        "id": "RocknRollOne",
        "label": "RocknRoll One (現行)",
        "file": "RocknRollOne-Regular.ttf",
        "ink": "Marker Black",
        "paper": "Warm Ivory",
        "norm": 0.95,
        "license": "SIL OFL 1.1",
        "category": "太マーカー・油性マジック",
        "caption": "98年 渋谷スクランブル、珈琲の香り。",
        "date": "'98 10 24",
    },
    {
        "id": "YuseiMagic",
        "label": "Yusei Magic (油性マジック)",
        "file": "YuseiMagic-Regular.ttf",
        "ink": "Marker Black",
        "paper": "Warm Ivory",
        "norm": 0.98,
        "license": "SIL OFL 1.1",
        "category": "太マーカー・油性マジック",
        "caption": "98年 渋谷スクランブル、珈琲の香り。",
        "date": "'98 10 24",
    },
    {
        "id": "851MakaPop",
        "label": "851マカポップ (太マーカー)",
        "file": "851MkPOP_101.ttf",
        "ink": "Marker Black",
        "paper": "Warm Ivory",
        "norm": 0.95,
        "license": "独自フリー",
        "category": "太マーカー・油性マジック",
        "caption": "98年 渋谷スクランブル、珈琲の香り。",
        "date": "'98 10 24",
    },

    # --- 2. 日常メモ・自然な走り書き系 ---
    {
        "id": "ZenKurenaido",
        "label": "Zen Kurenaido (現行)",
        "file": "ZenKurenaido-Regular.ttf",
        "ink": "Ballpoint Blue",
        "paper": "Pure White",
        "norm": 1.05,
        "license": "SIL OFL 1.1",
        "category": "日常メモ・自然な走り書き",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },
    {
        "id": "TekitouPoem",
        "label": "適当ポエム (無造作な日常メモ)",
        "file": "TekitouPoem.ttf",
        "ink": "Ballpoint Blue",
        "paper": "Pure White",
        "norm": 1.05,
        "license": "SIL OFL 1.1 (全JIS水準網羅)",
        "category": "日常メモ・自然な走り書き",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },
    {
        "id": "TekitouPoemBold",
        "label": "適当ポエム Bold (サインペン)",
        "file": "TekitouPoem_Bold.ttf",
        "ink": "Ballpoint Blue",
        "paper": "Pure White",
        "norm": 1.05,
        "license": "SIL OFL 1.1",
        "category": "日常メモ・自然な走り書き",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },
    {
        "id": "851Zatsu",
        "label": "851手書き雑 (生々しい殴り書き)",
        "file": "851tegaki_zatsu_normal_0883.ttf",
        "ink": "Ballpoint Blue",
        "paper": "Pure White",
        "norm": 1.08,
        "license": "独自フリー",
        "category": "日常メモ・自然な走り書き",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },
    {
        "id": "Mushin",
        "label": "無心 (脱力ゆる手書き)",
        "file": "mushin.otf",
        "ink": "Ballpoint Blue",
        "paper": "Pure White",
        "norm": 1.04,
        "license": "独自フリー",
        "category": "日常メモ・自然な走り書き",
        "caption": "夕暮れの坂道、微睡む風と君の横顔。",
        "date": "'98 12 24",
    },

    # --- 3. チェキ・ポスカ・手書き丸文字系 ---
    {
        "id": "HachiMaruPop",
        "label": "Hachi Maru Pop (現行)",
        "file": "HachiMaruPop-Regular.ttf",
        "ink": "Posca Pink",
        "paper": "Pure White",
        "norm": 0.98,
        "license": "SIL OFL 1.1",
        "category": "チェキ・ポスカ丸文字",
        "caption": "放課後アイスとチェキ日和☆",
        "date": "'99 07 20",
    },
    {
        "id": "NaikaiFont",
        "label": "内海フォント (リアル手書き丸文字)",
        "file": "NaikaiFont-Regular.ttf",
        "ink": "Posca Pink",
        "paper": "Pure White",
        "norm": 1.00,
        "license": "SIL OFL 1.1",
        "category": "チェキ・ポスカ丸文字",
        "caption": "放課後アイスとチェキ日和☆",
        "date": "'99 07 20",
    },
    {
        "id": "SetoFont",
        "label": "瀬戸フォント (親しみ丸文字)",
        "file": "SetoFont.ttf",
        "ink": "Posca Pink",
        "paper": "Pure White",
        "norm": 1.00,
        "license": "SIL OFL 1.1",
        "category": "チェキ・ポスカ丸文字",
        "caption": "放課後アイスとチェキ日和☆",
        "date": "'99 07 20",
    },
    {
        "id": "FZKorota",
        "label": "FZコロタ (カフェメモ細字)",
        "file": "FZ-Korota-light.ttf",
        "ink": "Posca Pink",
        "paper": "Pure White",
        "norm": 1.12,
        "license": "SIL OFL 1.1",
        "category": "チェキ・ポスカ丸文字",
        "caption": "放課後アイスとチェキ日和☆",
        "date": "'99 07 20",
    },

    # --- 4. 万年筆・硬筆・古文書・記録系 ---
    {
        "id": "KleeOne",
        "label": "Klee One (現行・几帳面硬筆)",
        "file": "KleeOne-Regular.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.06,
        "license": "SIL OFL 1.1",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "YujiSyuku",
        "label": "Yuji Syuku (佑字 肅・万年筆)",
        "file": "YujiSyuku-Regular.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.05,
        "license": "SIL OFL 1.1",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "YujiBoku",
        "label": "Yuji Boku (佑字 朴・素朴筆)",
        "file": "YujiBoku-Regular.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.02,
        "license": "SIL OFL 1.1",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "YujiMai",
        "label": "Yuji Mai (佑字 舞・流麗筆)",
        "file": "YujiMai-Regular.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.05,
        "license": "SIL OFL 1.1",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "NaniFont",
        "label": "なにフォント (おつとめ派生筆ペン)",
        "file": "NaniFont-Regular.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.00,
        "license": "SIL OFL 1.1",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },
    {
        "id": "851Chikara",
        "label": "851チカラヅヨク (感情筆致)",
        "file": "851CHIKARA-DZUYOKU_kanaA_004.ttf",
        "ink": "Stamp Navy",
        "paper": "Aged Vintage",
        "norm": 1.02,
        "license": "独自フリー",
        "category": "万年筆・記録・筆",
        "caption": "昭和五十三年 秋 琥珀色の記憶",
        "date": "'78 11 03",
    },

    # --- 5. 繊細独白・英字・スクリプト系 ---
    {
        "id": "Yomogi",
        "label": "Yomogi (現行・繊細独白)",
        "file": "Yomogi-Regular.ttf",
        "ink": "Metallic Silver",
        "paper": "Matte Black",
        "norm": 1.10,
        "license": "SIL OFL 1.1",
        "category": "繊細独白・英字スクリプト",
        "caption": "Tokyo Midnight Dream '98",
        "date": "'98 09 15",
    },
    {
        "id": "CaveatBrush",
        "label": "Caveat Brush (現行・流麗英字)",
        "file": "CaveatBrush-Regular.ttf",
        "ink": "Metallic Silver",
        "paper": "Matte Black",
        "norm": 1.15,
        "license": "SIL OFL 1.1",
        "category": "繊細独白・英字スクリプト",
        "caption": "Tokyo Midnight Dream '98",
        "date": "'98 09 15",
    },
    {
        "id": "SlacksideOne",
        "label": "Slackside One (脱力サインペン)",
        "file": "SlacksideOne-Regular.ttf",
        "ink": "Metallic Silver",
        "paper": "Matte Black",
        "norm": 1.18,
        "license": "SIL OFL 1.1",
        "category": "繊細独白・英字スクリプト",
        "caption": "Tokyo Midnight Dream '98",
        "date": "'98 09 15",
    },
]


def load_source_image(max_dim=768):
    source_path = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"
    if os.path.exists(source_path):
        im = Image.open(source_path).convert("RGB")
        w, h = im.size
        if max(w, h) > max_dim:
            scale = max_dim / max(w, h)
            im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        return np.array(im, dtype=np.float32) / 255.0
    # フォールバック
    h, w = 600, 450
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            arr[y, x, 0] = int(220 - 50 * (y / h))
            arr[y, x, 1] = int(180 + 30 * (x / w))
            arr[y, x, 2] = int(160 + 70 * (y / h))
    return np.array(Image.fromarray(arr, mode="RGB"), dtype=np.float32) / 255.0


def main():
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "showcase_fonts")
    os.makedirs(out_dir, exist_ok=True)

    print("==================================================")
    print("InstantFilmFrame: 手書きフォント総合ショーケース生成")
    print(f"出力先: {out_dir}")
    print("==================================================")

    base_img = load_source_image(max_dim=700)
    rendered_cards = {}
    chin_crops = {}

    # レンダリングエンジンのマッピングに全フォントを一時登録
    for item in SHOWCASE_FONTS:
        style_key = item["label"]
        instant_config.HANDWRITING_FONTS[style_key] = item["file"]
        instant_config.FONT_NORM_FACTORS[style_key] = item["norm"]

    print(f"\n[1/3] 個別フォントレンダリング実行中 ({len(SHOWCASE_FONTS)} 書体)...")
    for idx, item in enumerate(SHOWCASE_FONTS, 1):
        print(f"  ({idx:2d}/{len(SHOWCASE_FONTS)}) {item['label']} [{item['file']}]")

        # 構図: ポートレート（チェキ縦長実寸準拠）
        is_dark = (item["paper"] == "Matte Black")
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            emulation_strength=65,
            paper_tone=item["paper"],
            paper_texture=50,
            caption_text=item["caption"],
            date_string=item["date"],
            handwriting_style=item["label"],
            ink_color=item["ink"],
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            seed=42 + idx * 7,
        )

        res_np, win_mask, card_mask, _ = render_instant_film_frame(base_img, cfg)
        card_pil = Image.fromarray((res_np * 255.0).astype(np.uint8))
        rendered_cards[item["id"]] = card_pil

        # アゴ（手書き文字領域）の等倍クロップ
        # win_mask == 0 かつ 写真窓より下の領域を抽出
        h, w = res_np.shape[:2]
        chin_top = int(h * 0.72) # アゴ上部
        chin_pil = card_pil.crop((0, chin_top, w, h))
        chin_crops[item["id"]] = chin_pil

    # -------------------------------------------------------------
    # 成果物 1: カテゴリ別 直接対決シート (Category Showdown)
    # -------------------------------------------------------------
    print("\n[2/3] カテゴリ別直接対決シートを生成中...")
    categories = [
        "太マーカー・油性マジック",
        "日常メモ・自然な走り書き",
        "チェキ・ポスカ丸文字",
        "万年筆・記録・筆",
        "繊細独白・英字スクリプト",
    ]

    header_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 24)
    sub_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "ZenKurenaido-Regular.ttf"), 16)
    badge_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "ZenKurenaido-Regular.ttf"), 13)

    # カテゴリごとに横並びまたは縦ブロックで配置
    # 各カードのサムネイル幅: 320px
    thumb_w = 320
    first_card = next(iter(rendered_cards.values()))
    orig_w, orig_h = first_card.size
    thumb_h = int(orig_h * (thumb_w / orig_w))

    card_pad_x = 20
    card_pad_y = 70
    section_margin_y = 60

    # 全体サイズ計算
    max_cols = max(len([f for f in SHOWCASE_FONTS if f["category"] == cat]) for cat in categories)
    sheet_w = max_cols * (thumb_w + card_pad_x) + card_pad_x + 40
    sheet_h = 120 + len(categories) * (thumb_h + card_pad_y + section_margin_y)

    showdown_img = Image.new("RGB", (sheet_w, sheet_h), (245, 245, 247))
    draw_sd = ImageDraw.Draw(showdown_img)

    # タイトルバナー
    draw_sd.rectangle([0, 0, sheet_w, 90], fill=(28, 30, 36))
    draw_sd.text((30, 20), "InstantFilmFrame - 手書きフォント総合ショーケース（新旧直接対決）", fill=(255, 255, 255), font=header_font)
    draw_sd.text((32, 55), "物理フレーム ＆ 0〜100化学現像エミュレーションにおける余白筆致のリアリズム検証", fill=(180, 185, 195), font=sub_font)

    curr_y = 110
    for cat in categories:
        cat_items = [f for f in SHOWCASE_FONTS if f["category"] == cat]
        
        # セクション見出し
        draw_sd.rectangle([30, curr_y, sheet_w - 30, curr_y + 36], fill=(230, 232, 238))
        draw_sd.text((45, curr_y + 6), f"■ {cat} （{len(cat_items)}書体）", fill=(30, 35, 45), font=ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 18))
        curr_y += 48

        # カード配置
        for c_idx, item in enumerate(cat_items):
            c_x = 35 + c_idx * (thumb_w + card_pad_x)
            c_y = curr_y

            # サムネイルリサイズ
            im_full = rendered_cards[item["id"]]
            im_thumb = im_full.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            showdown_img.paste(im_thumb, (c_x, c_y))

            # ラベルとライセンスバッジ
            lbl_y = c_y + thumb_h + 8
            is_current = "(現行)" in item["label"]
            name_color = (195, 35, 40) if is_current else (20, 90, 180)
            draw_sd.text((c_x + 4, lbl_y), item["label"], fill=name_color, font=ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "ZenKurenaido-Regular.ttf"), 16))
            
            badge_text = f"[{item['license']}]"
            draw_sd.text((c_x + 4, lbl_y + 22), badge_text, fill=(110, 115, 125), font=badge_font)

        curr_y += thumb_h + card_pad_y + section_margin_y

    showdown_path = os.path.join(out_dir, "01_font_comparison_categories.png")
    showdown_img.save(showdown_path, quality=95)
    print(f"  -> 保存完了: {showdown_path} ({showdown_img.size})")

    # -------------------------------------------------------------
    # 成果物 2: 手書きアゴ部分 等倍クローズアップ・ストリップ (Closeup Strips)
    # -------------------------------------------------------------
    print("\n[3/3] 余白手書き文字の等倍クローズアップ比較シートを生成中...")
    # 各フォントのアゴ部分（幅原寸、高さ原寸）を縦にズラリと並べる
    strip_w = chin_crops[SHOWCASE_FONTS[0]["id"]].width
    strip_h_single = chin_crops[SHOWCASE_FONTS[0]["id"]].height
    
    total_strip_w = strip_w + 380 # 左側に詳細解説ラベル領域
    total_strip_h = 100 + len(SHOWCASE_FONTS) * (strip_h_single + 16) + 30

    strip_canvas = Image.new("RGB", (total_strip_w, total_strip_h), (240, 241, 244))
    draw_sc = ImageDraw.Draw(strip_canvas)

    draw_sc.rectangle([0, 0, total_strip_w, 80], fill=(24, 26, 32))
    draw_sc.text((30, 16), "余白タイポグラフィ ＆ インク物理質感 等倍クローズアップ一覧", fill=(255, 255, 255), font=header_font)
    draw_sc.text((32, 48), "紙面微細凹凸・インクの微細滲み・筆圧かすれ・ハネの抑揚を1:1ピクセルで比較", fill=(175, 180, 190), font=sub_font)

    sy = 100
    for idx, item in enumerate(SHOWCASE_FONTS):
        chin_im = chin_crops[item["id"]]
        
        # 背景プレート
        draw_sc.rectangle([20, sy - 4, total_strip_w - 20, sy + strip_h_single + 8], fill=(255, 255, 255), outline=(215, 218, 225))

        # 左側ラベル領域
        is_current = "(現行)" in item["label"]
        prefix = "★ [現行] " if is_current else "◆ [新候補] "
        title_col = (180, 30, 40) if is_current else (15, 75, 160)
        draw_sc.text((35, sy + 15), f"{prefix}{item['label']}", fill=title_col, font=ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 16))
        draw_sc.text((35, sy + 40), f"ファイル: {item['file']}", fill=(90, 95, 105), font=badge_font)
        draw_sc.text((35, sy + 60), f"ライセンス: {item['license']}", fill=(90, 95, 105), font=badge_font)
        draw_sc.text((35, sy + 80), f"インク設定: {item['ink']} ({item['paper']})", fill=(60, 65, 75), font=badge_font)

        # 右側クロップ配置
        strip_canvas.paste(chin_im, (360, sy))

        sy += strip_h_single + 16

    closeup_path = os.path.join(out_dir, "02_handwriting_closeup_strips.png")
    strip_canvas.save(closeup_path, quality=95)
    print(f"  -> 保存完了: {closeup_path} ({strip_canvas.size})")

    print("\n==================================================")
    print("ショーケース画像の生成が完了しました！")
    print(f"1. カテゴリ別直接対決: {showdown_path}")
    print(f"2. 等倍クローズアップ: {closeup_path}")
    print("==================================================")


if __name__ == "__main__":
    main()


def generate_highlight_sheet():
    out_dir = os.path.join(PACKAGE_ROOT, "assets", "showcase_fonts")
    
    # 主要4カテゴリの対決カード
    showdown_groups = [
        {
            "title": "1. 太マーカー対決 (Traveler Marker)",
            "sub": "活字ポップ（現行）から、本物の油性マジック・太マーカーの筆致へ",
            "ids": ["RocknRollOne", "YuseiMagic", "851MakaPop"],
        },
        {
            "title": "2. 日常メモ対決 (Diary Pen)",
            "sub": "整ったペン字から、大人の無造作な日常走り書き・殴り書きへ",
            "ids": ["ZenKurenaido", "TekitouPoem", "851Zatsu"],
        },
        {
            "title": "3. チェキ丸文字対決 (Heisei Pop)",
            "sub": "幾何学レタリングから、ペンタブ手書きのリアルな丸文字・カフェ細字へ",
            "ids": ["HachiMaruPop", "NaikaiFont", "FZKorota"],
        },
        {
            "title": "4. 万年筆・記録対決 (Archivist Note)",
            "sub": "丁寧な教科書硬筆から、クラシックな万年筆・筆ペンの墨色へ",
            "ids": ["KleeOne", "YujiSyuku", "NaniFont"],
        },
    ]

    header_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 22)
    item_title_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 16)
    sub_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "ZenKurenaido-Regular.ttf"), 14)
    badge_font = ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "ZenKurenaido-Regular.ttf"), 12)

    thumb_w = 260
    base_img = load_source_image(max_dim=700)
    
    # テンポラリでレンダリング
    cards = {}
    for item in SHOWCASE_FONTS:
        style_key = item["label"]
        instant_config.HANDWRITING_FONTS[style_key] = item["file"]
        instant_config.FONT_NORM_FACTORS[style_key] = item["norm"]
        
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            emulation_strength=65,
            paper_tone=item["paper"],
            paper_texture=50,
            caption_text=item["caption"],
            date_string=item["date"],
            handwriting_style=item["label"],
            ink_color=item["ink"],
            layout_mode="Center Caption + Right Date",
            seed=42,
        )
        res_np, _, _, _ = render_instant_film_frame(base_img, cfg)
        cards[item["id"]] = Image.fromarray((res_np * 255.0).astype(np.uint8))

    first_card = next(iter(cards.values()))
    orig_w, orig_h = first_card.size
    thumb_h = int(orig_h * (thumb_w / orig_w))

    cols = 3
    card_gap = 18
    row_gap = 36
    block_h = 45 + thumb_h + 55 + row_gap

    sheet_w = 40 + cols * thumb_w + (cols - 1) * card_gap + 40
    sheet_h = 100 + len(showdown_groups) * block_h + 30

    hl_canvas = Image.new("RGB", (sheet_w, sheet_h), (246, 246, 248))
    draw_hl = ImageDraw.Draw(hl_canvas)

    # タイトル
    draw_hl.rectangle([0, 0, sheet_w, 75], fill=(22, 24, 30))
    draw_hl.text((30, 15), "InstantFilmFrame - 主要4大カテゴリ 新旧手書き対決ハイライト", fill=(255, 255, 255), font=header_font)
    draw_hl.text((32, 45), "現行同梱フォント（左端）と新フォント候補（中央・右）の筆致と空気感を直接比較", fill=(175, 180, 190), font=sub_font)

    cy = 95
    font_meta = {f["id"]: f for f in SHOWCASE_FONTS}

    for g_idx, group in enumerate(showdown_groups):
        # グループ見出し
        draw_hl.rectangle([30, cy, sheet_w - 30, cy + 32], fill=(232, 234, 240))
        draw_hl.text((42, cy + 6), group["title"], fill=(25, 30, 40), font=item_title_font)
        draw_hl.text((360, cy + 8), group["sub"], fill=(100, 105, 115), font=badge_font)
        cy += 42

        # 3枚並べる
        for col_idx, fid in enumerate(group["ids"]):
            c_x = 40 + col_idx * (thumb_w + card_gap)
            c_y = cy

            card_pil = cards[fid]
            im_th = card_pil.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            hl_canvas.paste(im_th, (c_x, c_y))

            item = font_meta[fid]
            lbl_y = c_y + thumb_h + 6
            is_cur = col_idx == 0
            title_col = (190, 30, 40) if is_cur else (15, 75, 160)
            tag = "[現行] " if is_cur else "[新候補] "
            draw_hl.text((c_x + 4, lbl_y), f"{tag}{item['label']}", fill=title_col, font=ImageFont.truetype(os.path.join(instant_config.FONTS_DIR, "RocknRollOne-Regular.ttf"), 14))
            draw_hl.text((c_x + 4, lbl_y + 20), f"ライセンス: {item['license']}", fill=(100, 105, 115), font=badge_font)

        cy += thumb_h + 55 + row_gap

    hl_path = os.path.join(out_dir, "03_highlight_showdown_4cards.png")
    hl_canvas.save(hl_path, quality=95)
    print(f"  -> 保存完了: {hl_path} ({hl_canvas.size})")

if __name__ == "__main__":
    generate_highlight_sheet()
