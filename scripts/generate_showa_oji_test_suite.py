"""
generate_showa_oji_test_suite.py
昭和王子の実写スキャン画像を使用した、InstantFilmFrameプリセット最終確認テストスイート生成スクリプト
"""
import os
import sys
import glob
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from instant_config import (
    InstantFrameConfig,
    FRAME_SPECS,
    PAPER_TONES,
    INK_COLORS,
    FILM_TONES,
    DEFAULT_FORMAT_TONES,
    DEFAULT_FORMAT_PAPERS,
    HANDWRITING_FONTS,
    FONTS_DIR,
)
from instant_frame import render_instant_film_frame

SRC_DIR = r"C:\Users\coffe\Downloads\昭和王子"
OUT_BASE = r"C:\Users\coffe\Downloads\昭和王子_InstantFilmFrame_Test"


def get_ui_font(size=24):
    """ラベル描画用の日本語フォントを取得"""
    candidates = [
        os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"),
        os.path.join(FONTS_DIR, "KleeOne-Regular.ttf"),
        "C:\\Windows\\Fonts\\meiryo.ttc",
        "C:\\Windows\\Fonts\\msgothic.ttc",
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def load_normalized_image(path, max_dim=1400):
    """画像を読み込み、長辺max_dimにリサイズして [0.0, 1.0] float32 で返す"""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def render_and_save(img_np, config, out_path):
    """レンダリングして保存し、PIL Imageを返す"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    res, _, _, rendered_text = render_instant_film_frame(img_np, config)
    im = Image.fromarray((res * 255.0).astype(np.uint8))
    im.save(out_path, quality=95)
    return im, rendered_text


def create_contact_sheet(images_with_labels, title, out_path, cols=None, thumb_max=(600, 600)):
    """
    複数の画像とラベルを並べたコンタクトシート（比較画像）を生成する
    images_with_labels: [(PIL.Image, label_text), ...]
    """
    n = len(images_with_labels)
    if n == 0:
        return
    if cols is None:
        if n <= 3:
            cols = n
        elif n <= 6:
            cols = 3
        elif n <= 8:
            cols = 4
        else:
            cols = 4
    rows = (n + cols - 1) // cols

    font_title = get_ui_font(28)
    font_label = get_ui_font(20)

    # 各画像のサムネイルサイズ計算
    thumbs = []
    max_tw, max_th = 0, 0
    for im, lbl in images_with_labels:
        t = im.copy()
        t.thumbnail(thumb_max, Image.Resampling.LANCZOS)
        thumbs.append((t, lbl))
        max_tw = max(max_tw, t.width)
        max_th = max(max_th, t.height)

    cell_w = max_tw + 40
    cell_h = max_th + 70
    title_height = 80

    total_w = cols * cell_w + 40
    total_h = rows * cell_h + title_height + 40

    sheet = Image.new("RGB", (total_w, total_h), (24, 26, 30))
    draw = ImageDraw.Draw(sheet)

    # タイトル描画
    draw.text((40, 25), title, fill=(240, 240, 245), font=font_title)
    draw.line([(40, 65), (total_w - 40, 65)], fill=(70, 75, 85), width=2)

    for idx, (t, lbl) in enumerate(thumbs):
        c = idx % cols
        r = idx // cols
        x0 = 40 + c * cell_w
        y0 = title_height + 30 + r * cell_h

        # サムネイルをセル中央に配置
        im_x = x0 + (cell_w - t.width) // 2
        im_y = y0 + 10
        sheet.paste(t, (im_x, im_y))

        # ラベル描画（枠下に中央揃え）
        bbox = draw.textbbox((0, 0), lbl, font=font_label)
        lbl_w = bbox[2] - bbox[0]
        lbl_x = x0 + (cell_w - lbl_w) // 2
        lbl_y = im_y + t.height + 12
        draw.text((lbl_x, lbl_y), lbl, fill=(210, 215, 225), font=font_label)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path, quality=92)
    print(f"  [Sheet Saved] {out_path}")


def create_crop_zoom_contact_sheet(images_with_labels, title, out_path, crop_box_ratio=(0.0, 0.72, 1.0, 1.0), cols=2):
    """
    フレームのアゴ部分（手書き文字・インク質感）をズーム拡大した比較シート
    crop_box_ratio: (left_r, top_r, right_r, bottom_r)
    """
    zooms = []
    for im, lbl in images_with_labels:
        w, h = im.size
        box = (
            int(w * crop_box_ratio[0]),
            int(h * crop_box_ratio[1]),
            int(w * crop_box_ratio[2]),
            int(h * crop_box_ratio[3]),
        )
        c = im.crop(box)
        zooms.append((c, lbl))
    create_contact_sheet(zooms, title, out_path, cols=cols, thumb_max=(800, 300))


def main():
    t_start = time.time()
    print("=" * 60)
    print("昭和王子 InstantFilmFrame プリセット最終確認テストスイート生成開始")
    print("=" * 60)

    # 1. 元画像のリストアップ
    raw_files = sorted(glob.glob(os.path.join(SRC_DIR, "*.jpg")))
    if not raw_files:
        print(f"Error: No images found in {SRC_DIR}")
        return

    print(f"元画像ファイル数: {len(raw_files)} 枚")

    # 代表画像の選定
    # 横長1: 14354540540 (街路・昭和の街並み)
    # 横長2: 14354542480 (店舗・看板・ディテール)
    # 横長3: 14537800811 (広角の風景)
    # 縦長: 14354738217 (唯一の縦構図ポートレート/スナップ)
    img_h1_raw = raw_files[0]
    img_h2_raw = raw_files[1] if len(raw_files) > 1 else raw_files[0]
    img_h3_raw = raw_files[5] if len(raw_files) > 5 else raw_files[0]

    # 縦長画像を特定
    img_v_raw = None
    for f in raw_files:
        with Image.open(f) as tmp:
            if tmp.height > tmp.width:
                img_v_raw = f
                break
    if not img_v_raw:
        img_v_raw = raw_files[0]

    print(f"横長画像 1: {os.path.basename(img_h1_raw)}")
    print(f"横長画像 2: {os.path.basename(img_h2_raw)}")
    print(f"縦長画像:   {os.path.basename(img_v_raw)}")

    img_h1 = load_normalized_image(img_h1_raw, max_dim=1400)
    img_h2 = load_normalized_image(img_h2_raw, max_dim=1400)
    img_v = load_normalized_image(img_v_raw, max_dim=1400)

    # =============================================================
    # パック 1: 構図とアスペクト適合 (Level 1: Frame Formats & Fit Modes)
    # =============================================================
    print("\n[Pack 1/7] 構図とアスペクト適合比較の生成...")
    p1_dir = os.path.join(OUT_BASE, "01_構図とフィット比較")
    p1_items = []

    # 1-1: Landscape (Wide) × Crop to Window
    cfg = InstantFrameConfig(
        frame_format="Landscape (Wide)",
        fit_mode="Crop to Window",
        emulation_strength=65,
        caption_text="王子駅前・昭和の夕暮れ",
        date_string="'82 10 24",
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Tekitou Poem (Casual Notes)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    p = os.path.join(p1_dir, "01_Landscape_Crop.png")
    im, _ = render_and_save(img_h1, cfg, p)
    p1_items.append((im, "Landscape (Wide) / Crop to Window"))

    # 1-2: Landscape (Wide) × Keep Aspect
    cfg = InstantFrameConfig(
        frame_format="Landscape (Wide)",
        fit_mode="Keep Aspect",
        emulation_strength=65,
        caption_text="王子駅前・昭和の夕暮れ (全体収容)",
        date_string="'82 10 24",
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Tekitou Poem (Casual Notes)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    p = os.path.join(p1_dir, "02_Landscape_KeepAspect.png")
    im, _ = render_and_save(img_h1, cfg, p)
    p1_items.append((im, "Landscape (Wide) / Keep Aspect"))

    # 1-3: Square (Polaroid) × Crop to Window (横長を正方形にクロップ)
    cfg = InstantFrameConfig(
        frame_format="Square (Polaroid)",
        fit_mode="Crop to Window",
        emulation_strength=65,
        caption_text="王子・都電沿いの午後",
        date_string="'79 05 18",
        handwriting_style="Traveler Marker (Chisel Tip)",
        font_choice="Yusei Magic (Permanent Marker)",
        ink_color="Marker Black (Permanent)",
        seed=42,
    )
    p = os.path.join(p1_dir, "03_Square_Polaroid.png")
    im, _ = render_and_save(img_h1, cfg, p)
    p1_items.append((im, "Square (Polaroid) / Crop to Window"))

    # 1-4: Portrait (Vertical) × Crop to Window (横長を縦長にクロップ)
    cfg = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=65,
        caption_text="王子の街角",
        date_string="'84 11 03",
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Zen Kurenaido (Ballpoint)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    p = os.path.join(p1_dir, "04_Portrait_From_Landscape.png")
    im, _ = render_and_save(img_h1, cfg, p)
    p1_items.append((im, "Portrait (Vertical) / Crop from Landscape"))

    # 1-5: Portrait (Vertical) × 縦長元画像 (チェキ mini 完璧フィット)
    cfg = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=65,
        caption_text="路地裏の静寂",
        date_string="'83 08 12",
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Tekitou Poem (Casual Notes)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    p = os.path.join(p1_dir, "05_Vertical_Portrait_PerfectFit.png")
    im, _ = render_and_save(img_v, cfg, p)
    p1_items.append((im, "Portrait (Vertical) / Native Vertical"))

    # コンタクトシート生成
    create_contact_sheet(
        p1_items,
        "Level 1 & 2: 構図とアスペクト適合方式の比較 (Formats & Fit Modes)",
        os.path.join(p1_dir, "comparison_formats.png"),
        cols=3,
        thumb_max=(500, 500),
    )

    # =============================================================
    # パック 2: 現像エミュレーション強度 (Level 3: emulation_strength)
    # =============================================================
    print("\n[Pack 2/7] 現像エミュレーション強度の比較生成 (0, 35, 65, 85, 100)...")
    p2_dir = os.path.join(OUT_BASE, "02_現像エミュレーション強度")
    p2_items = []
    strengths = [
        (0, "000_Bypass", "強度 0: 完全非破壊 (色調変化なし)"),
        (35, "035_Subtle", "強度 35: ナチュラル微調整 (わずかなフィルム感)"),
        (65, "065_Standard", "強度 65: 標準推奨値 (絶妙な黒浮き・粒子・減光)"),
        (85, "085_Rich", "強度 85: 濃厚レトロ (深い影・ハイライトロールオフ)"),
        (100, "100_Vintage", "強度 100: 極限アナログ (強い粒子・ローラームラ)"),
    ]

    for st_val, file_suffix, label in strengths:
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            emulation_strength=st_val,
            caption_text="昭和王子・現像強度テスト",
            date_string="'82 10 24",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Tekitou Poem (Casual Notes)",
            ink_color="Ballpoint Blue (Ballpoint)",
            seed=42,
        )
        p = os.path.join(p2_dir, f"strength_{file_suffix}.png")
        im, _ = render_and_save(img_h1, cfg, p)
        p2_items.append((im, label))

    create_contact_sheet(
        p2_items,
        "Level 3: 化学現像エミュレーション強度の比較 (0〜100 スライダー検証)",
        os.path.join(p2_dir, "comparison_strengths.png"),
        cols=5,
        thumb_max=(380, 380),
    )

    # =============================================================
    # パック 3: フィルムトーン比較 (Film Tones)
    # =============================================================
    print("\n[Pack 3/7] フィルムトーン比較の生成 (5種類)...")
    p3_dir = os.path.join(OUT_BASE, "03_フィルムトーン比較")
    p3_items = []
    tones = [
        ("Modern Clear (instax)", "01_Modern_Clear", "Modern Clear: instax風ハイキー (クリア・透明感)"),
        ("70s Warm Vintage (SX-70)", "02_70s_Warm_Vintage", "70s Warm Vintage: SX-70風濃厚暖色 (夕暮れクリーム・琥珀)"),
        ("90s Cool Snap (Polaroid 600)", "03_90s_Cool_Snap", "90s Cool Snap: 600風青緑スナップ (青緑黒浮き・ストリート)"),
        ("Archival Sepia (Documentary)", "04_Archival_Sepia", "Archival Sepia: 几帳面な記録 (濃厚セピア・歴史的風合い)"),
        ("Cinematic Noir (Faded Film)", "05_Cinematic_Noir", "Cinematic Noir: クール退色シネマ (クールダーク・高コントラスト)"),
    ]

    for tone_name, file_suffix, label in tones:
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            film_tone=tone_name,
            emulation_strength=70,
            caption_text="王子本町・風景トーン比較",
            date_string="'81 04 15",
            handwriting_style="Traveler Marker (Chisel Tip)",
            font_choice="Yusei Magic (Permanent Marker)",
            ink_color="Ballpoint Blue (Ballpoint)",
            seed=42,
        )
        p = os.path.join(p3_dir, f"tone_{file_suffix}.png")
        im, _ = render_and_save(img_h2, cfg, p)
        p3_items.append((im, label))

    create_contact_sheet(
        p3_items,
        "Film Tones: 独立フィルム現像トーン5種の比較 (同一写真での色彩差異)",
        os.path.join(p3_dir, "comparison_tones.png"),
        cols=5,
        thumb_max=(380, 380),
    )

    # =============================================================
    # パック 4: 印画紙トーンとテクスチャ (Level 4: Paper Material)
    # =============================================================
    print("\n[Pack 4/7] 印画紙トーンとテクスチャ比較の生成...")
    p4_dir = os.path.join(OUT_BASE, "04_印画紙トーンとテクスチャ")
    p4_items = []

    papers = [
        ("Pure White", "01_Pure_White", "Pure White: 清潔な現代純白", "Ballpoint Blue (Ballpoint)"),
        ("Warm Ivory", "02_Warm_Ivory", "Warm Ivory: ポラロイド標準アイボリー", "Marker Black (Permanent)"),
        ("Aged Vintage", "03_Aged_Vintage", "Aged Vintage: 経年ヴィンテージ黄ばみ", "Marker Red (Permanent)"),
        ("Matte Black", "04_Matte_Black", "Matte Black: モード黒枠 (Metallic Silver印字)", "Metallic Silver (Metallic)"),
    ]

    for paper_name, file_suffix, label, ink in papers:
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            paper_tone=paper_name,
            paper_texture=50,
            emulation_strength=65,
            caption_text=f"王子・{paper_name}用紙テスト",
            date_string="'80 09 20",
            handwriting_style="Traveler Marker (Chisel Tip)",
            font_choice="Yusei Magic (Permanent Marker)",
            ink_color=ink,
            seed=42,
        )
        p = os.path.join(p4_dir, f"paper_{file_suffix}.png")
        im, _ = render_and_save(img_h1, cfg, p)
        p4_items.append((im, label))

    create_contact_sheet(
        p4_items,
        "Level 4: 印画紙カラー4種の比較 (Pure White / Warm Ivory / Aged Vintage / Matte Black)",
        os.path.join(p4_dir, "comparison_papers.png"),
        cols=4,
        thumb_max=(450, 450),
    )

    # テクスチャ強度 0, 50, 80 の比較
    p4_tex_items = []
    for tex_val in [0, 50, 80]:
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            paper_tone="Warm Ivory",
            paper_texture=tex_val,
            emulation_strength=65,
            caption_text=f"Paper Texture: {tex_val}",
            date_string="'80 09 20",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Tekitou Poem (Casual Notes)",
            ink_color="Ballpoint Blue (Ballpoint)",
            seed=42,
        )
        p = os.path.join(p4_dir, f"texture_val_{tex_val:02d}.png")
        im, _ = render_and_save(img_h1, cfg, p)
        p4_tex_items.append((im, f"Texture {tex_val} ({'平滑' if tex_val==0 else '標準' if tex_val==50 else 'ざらざら繊維'})"))

    create_crop_zoom_contact_sheet(
        p4_tex_items,
        "Level 4: 印画紙テクスチャ強度比較 (アゴ部分の紙面繊維・粒状感クローズアップ)",
        os.path.join(p4_dir, "comparison_textures_zoom.png"),
        crop_box_ratio=(0.1, 0.76, 0.9, 0.98),
        cols=3,
    )

    # =============================================================
    # パック 5: 手書きスタイルと主要フォント比較 (Level 5: Handwriting Fonts)
    # =============================================================
    print("\n[Pack 5/7] 手書きスタイルと主要フォント比較の生成...")
    p5_dir = os.path.join(OUT_BASE, "05_手書きスタイルと主要フォント")
    p5_items = []

    # 5大スタイルから代表的なフォントを精選
    key_fonts = [
        # 1. Diary Pen
        ("Diary Pen (Casual Notes)", "Tekitou Poem (Casual Notes)", "Ballpoint Blue (Ballpoint)", "日常メモ・無造作走り書き (定番)"),
        ("Diary Pen (Casual Notes)", "Zen Kurenaido (Ballpoint)", "Ballpoint Blue (Ballpoint)", "丁寧な細字ボールペン"),
        ("Diary Pen (Casual Notes)", "851 Tegaki Zatsu (Quick Scribble)", "Marker Black (Permanent)", "殴り書きメモ・勢いある筆致"),
        # 2. Heisei Pop
        ("Heisei Pop (Round Cheki)", "Seto Font (Round Pop)", "Posca Pink (Opaque Paint)", "親しみやすい可愛い丸文字"),
        ("Heisei Pop (Round Cheki)", "Hachi Maru Pop (Retro Pop)", "Posca Pink (Opaque Paint)", "昭和・平成レトロポップ丸文字"),
        # 3. Traveler Marker
        ("Traveler Marker (Chisel Tip)", "Yusei Magic (Permanent Marker)", "Marker Black (Permanent)", "油性マジック・太字の力強さ"),
        ("Traveler Marker (Chisel Tip)", "Tekitou Poem Bold (Sign Pen)", "Ballpoint Blue (Ballpoint)", "サインペン・自然な太さ"),
        ("Traveler Marker (Chisel Tip)", "851 MakaPop (Thick Marker)", "Marker Black (Permanent)", "極太マーカーPOP"),
        # 4. Archivist Note
        ("Archivist Note (Fountain Pen)", "Yuji Syuku (Fountain Pen)", "Stamp Navy (Ink Stamp)", "万年筆・格調高い記録筆致"),
        ("Archivist Note (Fountain Pen)", "Klee One (Neat Pen)", "Stamp Navy (Ink Stamp)", "几帳面な教科書硬筆"),
        ("Archivist Note (Fountain Pen)", "Nani Font (Brush Pen)", "Stamp Navy (Ink Stamp)", "柔らかな筆ペン・和風"),
        # 5. Cinema Monologue
        ("Cinema Monologue (Subtitles & Script)", "Cinecaption (Cinema Subtitle)", "Marker Black (Permanent)", "クラシック映画字幕フォント"),
        ("Cinema Monologue (Subtitles & Script)", "Pinyon Script (Calligraphy)", "Marker Black (Permanent)", "流麗な英字カリグラフィー"),
    ]

    for idx, (style, font_name, ink, desc) in enumerate(key_fonts):
        caption = "王子・昭和の記憶" if "Pinyon" not in font_name else "Oji Nostalgia '82"
        date_str = "'82 10 24"
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            emulation_strength=65,
            caption_text=caption,
            date_string=date_str,
            handwriting_style=style,
            font_choice=font_name,
            ink_color=ink,
            seed=42 + idx,
        )
        safe_fname = font_name.split(" ")[0].replace("(", "").replace(")", "")
        p = os.path.join(p5_dir, f"{idx+1:02d}_{safe_fname}.png")
        im, _ = render_and_save(img_h1, cfg, p)
        p5_items.append((im, f"{font_name.split(' ')[0]}: {desc}"))

    # 全体コンタクトシート
    create_contact_sheet(
        p5_items,
        "Level 5: 手書きスタイル・主要13書体の比較一覧 (全20書体から精選)",
        os.path.join(p5_dir, "comparison_fonts_overview.png"),
        cols=4,
        thumb_max=(450, 450),
    )

    # アゴ部分文字拡大コンタクトシート（文字の線・筆致・サイズ感の比較）
    create_crop_zoom_contact_sheet(
        p5_items,
        "Level 5: 手書きフォント印字クローズアップ比較 (文字の線幅・視覚バランス・かすれ)",
        os.path.join(p5_dir, "comparison_fonts_zoom.png"),
        crop_box_ratio=(0.05, 0.76, 0.95, 0.98),
        cols=2,
    )

    # =============================================================
    # パック 6: インク色と物理質感 (Level 5: Ink Physics & Colors)
    # =============================================================
    print("\n[Pack 6/7] インク色と物理質感比較の生成...")
    p6_dir = os.path.join(OUT_BASE, "06_インク色と物理質感")
    p6_items = []

    inks = [
        ("Ballpoint Blue (Ballpoint)", "Pure White", "01_Ballpoint_Blue", "Ballpoint Blue: 青ボールペン (筆圧ムラ・かすれ)"),
        ("Marker Black (Permanent)", "Pure White", "02_Marker_Black", "Marker Black: 黒油性マジック (微細滲み・高濃度)"),
        ("Marker Red (Permanent)", "Pure White", "03_Sharpie_Red", "Sharpie Red: 赤ペン (鮮烈・メモ注釈感)"),
        ("Posca Pink (Opaque Paint)", "Pure White", "04_Posca_Pink", "Posca Pink: ポスカ桃 (均一マット顔料・チェキデコ)"),
        ("Stamp Navy (Ink Stamp)", "Warm Ivory", "05_Stamp_Navy", "Stamp Navy: スタンプ紺 (ゴム印・掠れ・万年筆)"),
        ("Metallic Silver (Metallic)", "Matte Black", "06_Metallic_Silver", "Metallic Silver: 銀インク (黒枠に映える微細金属ラメ反射)"),
    ]

    for ink_name, paper_name, file_suffix, label in inks:
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            paper_tone=paper_name,
            emulation_strength=65,
            caption_text="王子銀座商店街・インク質感",
            date_string="'83 07 19",
            handwriting_style="Traveler Marker (Chisel Tip)",
            font_choice="Yusei Magic (Permanent Marker)",
            ink_color=ink_name,
            seed=42,
        )
        p = os.path.join(p6_dir, f"ink_{file_suffix}.png")
        im, _ = render_and_save(img_h1, cfg, p)
        p6_items.append((im, label))

    create_contact_sheet(
        p6_items,
        "Level 5: インク色 ＆ 物理質感 6種の比較 (ボールペン / マーカー / 赤 / ポスカ / スタンプ / 金属ラメ銀)",
        os.path.join(p6_dir, "comparison_inks.png"),
        cols=3,
        thumb_max=(500, 500),
    )

    create_crop_zoom_contact_sheet(
        p6_items,
        "Level 5: インク物理質感クローズアップ (エッジの滲み・濃度ムラ・透過度・ラメ反射)",
        os.path.join(p6_dir, "comparison_inks_zoom.png"),
        crop_box_ratio=(0.08, 0.76, 0.92, 0.98),
        cols=2,
    )

    # =============================================================
    # パック 7: 昭和王子・完成形作品集 (Masterpiece Showcases)
    # =============================================================
    print("\n[Pack 7/7] 昭和王子・完成形作品集 (おすすめプリセット) の生成...")
    p7_dir = os.path.join(OUT_BASE, "07_昭和王子_完成形作品集")
    p7_items = []

    showcases = [
        {
            "img_raw": raw_files[0],
            "title": "作品 1: 昭和街道の夕暮れ",
            "desc": "Landscape (Wide) + 70s Warm Vintage + Warm Ivory + 万年筆 (Yuji Syuku)",
            "cfg": InstantFrameConfig(
                frame_format="Landscape (Wide)",
                fit_mode="Crop to Window",
                film_tone="70s Warm Vintage (SX-70)",
                paper_tone="Warm Ivory",
                paper_texture=55,
                emulation_strength=72,
                caption_text="王子駅前・昭和の夕暮れ",
                date_string="'82 10 24",
                handwriting_style="Archivist Note (Fountain Pen)",
                font_choice="Yuji Syuku (Fountain Pen)",
                ink_color="Stamp Navy (Ink Stamp)",
                seed=101,
            ),
            "file": "showcase_01_retro_street.png",
        },
        {
            "img_raw": raw_files[1] if len(raw_files) > 1 else raw_files[0],
            "title": "作品 2: 都電の走る路地裏",
            "desc": "Square (Polaroid) + 90s Cool Snap + Pure White + 油性マジック (Yusei Magic)",
            "cfg": InstantFrameConfig(
                frame_format="Square (Polaroid)",
                fit_mode="Crop to Window",
                film_tone="90s Cool Snap (Polaroid 600)",
                paper_tone="Pure White",
                paper_texture=50,
                emulation_strength=68,
                caption_text="都電荒川線、路地裏の記憶",
                date_string="'91 06 14",
                handwriting_style="Traveler Marker (Chisel Tip)",
                font_choice="Yusei Magic (Permanent Marker)",
                ink_color="Marker Black (Permanent)",
                seed=202,
            ),
            "file": "showcase_02_polaroid_street.png",
        },
        {
            "img_raw": raw_files[2] if len(raw_files) > 2 else raw_files[0],
            "title": "作品 3: 歴史の記録・古写真",
            "desc": "Landscape (Wide) + Archival Sepia + Aged Vintage + 几帳面硬筆 (Klee One)",
            "cfg": InstantFrameConfig(
                frame_format="Landscape (Wide)",
                fit_mode="Crop to Window",
                film_tone="Archival Sepia (Documentary)",
                paper_tone="Aged Vintage",
                paper_texture=65,
                emulation_strength=80,
                caption_text="北区王子・街並み記録写真",
                date_string="'76 11 08",
                handwriting_style="Archivist Note (Fountain Pen)",
                font_choice="Klee One (Neat Pen)",
                ink_color="Marker Black (Permanent)",
                seed=303,
            ),
            "file": "showcase_03_archival_sepia.png",
        },
        {
            "img_raw": img_v_raw,
            "title": "作品 4: 街角スナップ・チェキ縦長",
            "desc": "Portrait (Vertical) + Modern Clear + Pure White + 日常メモ (適当ポエム)",
            "cfg": InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                film_tone="Modern Clear (instax)",
                paper_tone="Pure White",
                paper_texture=45,
                emulation_strength=60,
                caption_text="王子・路地裏の光と影",
                date_string="'84 03 21",
                handwriting_style="Diary Pen (Casual Notes)",
                font_choice="Tekitou Poem (Casual Notes)",
                ink_color="Ballpoint Blue (Ballpoint)",
                seed=404,
            ),
            "file": "showcase_04_instax_portrait.png",
        },
        {
            "img_raw": raw_files[3] if len(raw_files) > 3 else raw_files[0],
            "title": "作品 5: シネマティック・ノワール夜景/陰影",
            "desc": "Landscape (Wide) + Cinematic Noir + Matte Black + 銀インク (Metallic Silver)",
            "cfg": InstantFrameConfig(
                frame_format="Landscape (Wide)",
                fit_mode="Crop to Window",
                film_tone="Cinematic Noir (Faded Film)",
                paper_tone="Matte Black",
                paper_texture=50,
                emulation_strength=75,
                caption_text="Oji Station at Night '85",
                date_string="'85 12 28",
                handwriting_style="Cinema Monologue (Subtitles & Script)",
                font_choice="Cinecaption (Cinema Subtitle)",
                ink_color="Metallic Silver (Metallic)",
                seed=505,
            ),
            "file": "showcase_05_cinematic_black.png",
        },
        {
            "img_raw": raw_files[4] if len(raw_files) > 4 else raw_files[0],
            "title": "作品 6: 昭和ポップ・看板スナップ",
            "desc": "Square (Polaroid) + 70s Warm Vintage + Warm Ivory + 昭和丸文字 (Hachi Maru Pop)",
            "cfg": InstantFrameConfig(
                frame_format="Square (Polaroid)",
                fit_mode="Crop to Window",
                film_tone="70s Warm Vintage (SX-70)",
                paper_tone="Warm Ivory",
                paper_texture=50,
                emulation_strength=65,
                caption_text="懐かしの商店街めぐり",
                date_string="'80 04 29",
                handwriting_style="Heisei Pop (Round Cheki)",
                font_choice="Hachi Maru Pop (Retro Pop)",
                ink_color="Marker Red (Permanent)",
                seed=606,
            ),
            "file": "showcase_06_pop_retro.png",
        },
    ]

    for item in showcases:
        img_np = load_normalized_image(item["img_raw"], max_dim=1400)
        p = os.path.join(p7_dir, item["file"])
        im, _ = render_and_save(img_np, item["cfg"], p)
        p7_items.append((im, f"{item['title']}\n({item['desc']})"))

    create_contact_sheet(
        p7_items,
        "Masterpiece: 昭和王子の写真に最適なプリセット完成形 6選",
        os.path.join(p7_dir, "comparison_showcase.png"),
        cols=3,
        thumb_max=(550, 550),
    )

    # =============================================================
    # 8. インタラクティブHTMLギャラリービューア (index.html) の生成
    # =============================================================
    print("\n[HTML View] インタラクティブ比較ギャラリー (index.html) の生成...")
    generate_html_viewer(OUT_BASE)

    t_end = time.time()
    print("=" * 60)
    print(f"全テストスイートの生成が完了しました！ 所要時間: {t_end - t_start:.2f}秒")
    print(f"出力先フォルダ: {OUT_BASE}")
    print(f"ブラウザ閲覧用ビューア: {os.path.join(OUT_BASE, 'index.html')}")
    print("=" * 60)


def generate_html_viewer(base_dir):
    """HTMLビューアを作成"""
    html_content = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>InstantFilmFrame - プリセット最終確認テストギャラリー (昭和王子)</title>
<style>
  :root {
    --bg-dark: #121418;
    --card-bg: #1c1f26;
    --card-border: #2d3340;
    --accent: #ff8533;
    --accent-glow: rgba(255, 133, 51, 0.3);
    --text-primary: #f0f2f5;
    --text-secondary: #9da7b8;
    --tab-active: #ff8533;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background-color: var(--bg-dark);
    color: var(--text-primary);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
    line-height: 1.6;
    padding: 24px;
  }
  header {
    max-width: 1400px;
    margin: 0 auto 24px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--card-border);
  }
  h1 {
    font-size: 26px;
    font-weight: 700;
    color: #fff;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .badge {
    background: linear-gradient(135deg, #e65c00, #F9D423);
    color: #111;
    font-size: 13px;
    font-weight: 800;
    padding: 3px 10px;
    border-radius: 20px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .subtitle {
    color: var(--text-secondary);
    font-size: 14px;
    margin-top: 6px;
  }
  .tabs {
    display: flex;
    gap: 8px;
    max-width: 1400px;
    margin: 0 auto 24px;
    overflow-x: auto;
    padding-bottom: 8px;
  }
  .tab-btn {
    background: #1c1f26;
    color: var(--text-secondary);
    border: 1px solid var(--card-border);
    padding: 10px 18px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    white-space: nowrap;
    transition: all 0.2s;
  }
  .tab-btn:hover {
    background: #272c36;
    color: #fff;
  }
  .tab-btn.active {
    background: var(--accent);
    color: #111;
    border-color: var(--accent);
    box-shadow: 0 0 12px var(--accent-glow);
  }
  .section-content {
    display: none;
    max-width: 1400px;
    margin: 0 auto;
  }
  .section-content.active {
    display: block;
  }
  .desc-box {
    background: #181b22;
    border-left: 4px solid var(--accent);
    padding: 14px 18px;
    border-radius: 0 8px 8px 0;
    margin-bottom: 24px;
    font-size: 14px;
    color: #c0c8d6;
  }
  .contact-sheet-container {
    background: #181b22;
    border: 1px solid var(--card-border);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 28px;
    text-align: center;
  }
  .contact-sheet-container h3 {
    font-size: 16px;
    margin-bottom: 12px;
    color: #ffb077;
    text-align: left;
  }
  .contact-sheet-img {
    max-width: 100%;
    height: auto;
    border-radius: 8px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.5);
    cursor: pointer;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 20px;
  }
  .card {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 10px;
    overflow: hidden;
    transition: transform 0.2s, box-shadow 0.2s;
  }
  .card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 24px rgba(0,0,0,0.4);
    border-color: #3e4657;
  }
  .card-img-wrap {
    background: #0f1013;
    padding: 12px;
    text-align: center;
    cursor: pointer;
  }
  .card-img-wrap img {
    max-width: 100%;
    max-height: 380px;
    height: auto;
    border-radius: 4px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.5);
  }
  .card-body {
    padding: 14px 16px;
  }
  .card-title {
    font-size: 15px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 4px;
  }
  .card-desc {
    font-size: 12px;
    color: var(--text-secondary);
  }

  /* Modal */
  .modal {
    display: none;
    position: fixed;
    top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.88);
    z-index: 9999;
    justify-content: center;
    align-items: center;
    padding: 20px;
  }
  .modal.active { display: flex; }
  .modal-content {
    max-width: 95%;
    max-height: 95%;
    object-fit: contain;
    border-radius: 8px;
    box-shadow: 0 0 30px rgba(0,0,0,0.8);
  }
  .modal-close {
    position: absolute;
    top: 20px; right: 28px;
    font-size: 32px;
    color: #fff;
    cursor: pointer;
  }
</style>
</head>
<body>

<header>
  <h1>InstantFilmFrame プリセット最終確認ギャラリー <span class="badge">Showa-Oji Test Suite</span></h1>
  <p class="subtitle">テスト素材: "C:\\Users\\coffe\\Downloads\\昭和王子" 実写スキャン写真 / レンダリング品質・トーン・フォント質感・インク滲み総合検証</p>
</header>

<div class="tabs">
  <button class="tab-btn active" onclick="showTab('tab-showcase')">🏆 07. 完成形おすすめ作品集 (6選)</button>
  <button class="tab-btn" onclick="showTab('tab-formats')">📐 01. 構図とフィット比較</button>
  <button class="tab-btn" onclick="showTab('tab-strengths')">⚡ 02. 現像強度スライダー (0〜100)</button>
  <button class="tab-btn" onclick="showTab('tab-tones')">🎨 03. フィルムトーン5種</button>
  <button class="tab-btn" onclick="showTab('tab-papers')">📜 04. 印画紙・テクスチャ</button>
  <button class="tab-btn" onclick="showTab('tab-fonts')">✍️ 05. 手書きフォント主要13書体</button>
  <button class="tab-btn" onclick="showTab('tab-inks')">✒️ 06. インク物理質感・色</button>
</div>

<!-- Tab 7: Showcase -->
<div id="tab-showcase" class="section-content active">
  <div class="desc-box">
    <strong>【完成形おすすめ作品集】</strong> 昭和王子の味わい深い写真に対し、最適な「構図 × 現像トーン × 用紙 × フォント × インク」をフルコーディネートしたベストプラクティス集です。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 一覧比較コンタクトシート (クリックで拡大)</h3>
    <img src="07_昭和王子_完成形作品集/comparison_showcase.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="grid">
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_01_retro_street.png')">
        <img src="07_昭和王子_完成形作品集/showcase_01_retro_street.png">
      </div>
      <div class="card-body">
        <div class="card-title">01. 昭和街道の夕暮れ</div>
        <div class="card-desc">Landscape (Wide) / 70s Warm Vintage / Warm Ivory / 万年筆 (Yuji Syuku) / Stamp Navy</div>
      </div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_02_polaroid_street.png')">
        <img src="07_昭和王子_完成形作品集/showcase_02_polaroid_street.png">
      </div>
      <div class="card-body">
        <div class="card-title">02. 都電の走る路地裏</div>
        <div class="card-desc">Square (Polaroid) / 90s Cool Snap / Pure White / 油性マジック (Yusei Magic) / Marker Black</div>
      </div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_03_archival_sepia.png')">
        <img src="07_昭和王子_完成形作品集/showcase_03_archival_sepia.png">
      </div>
      <div class="card-body">
        <div class="card-title">03. 歴史の記録・古写真</div>
        <div class="card-desc">Landscape (Wide) / Archival Sepia / Aged Vintage / 几帳面硬筆 (Klee One) / Marker Black</div>
      </div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_04_instax_portrait.png')">
        <img src="07_昭和王子_完成形作品集/showcase_04_instax_portrait.png">
      </div>
      <div class="card-body">
        <div class="card-title">04. 街角スナップ・チェキ縦長</div>
        <div class="card-desc">Portrait (Vertical) / Modern Clear / Pure White / 日常メモ (適当ポエム) / Ballpoint Blue</div>
      </div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_05_cinematic_black.png')">
        <img src="07_昭和王子_完成形作品集/showcase_05_cinematic_black.png">
      </div>
      <div class="card-body">
        <div class="card-title">05. シネマティック・ノワール</div>
        <div class="card-desc">Landscape (Wide) / Cinematic Noir / Matte Black / 映画字幕 (しねきゃぷしょん) / Metallic Silver</div>
      </div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('07_昭和王子_完成形作品集/showcase_06_pop_retro.png')">
        <img src="07_昭和王子_完成形作品集/showcase_06_pop_retro.png">
      </div>
      <div class="card-body">
        <div class="card-title">06. 昭和ポップ・看板スナップ</div>
        <div class="card-desc">Square (Polaroid) / 70s Warm Vintage / Warm Ivory / 昭和丸文字 (Hachi Maru Pop) / Sharpie Red</div>
      </div>
    </div>
  </div>
</div>

<!-- Tab 1: Formats -->
<div id="tab-formats" class="section-content">
  <div class="desc-box">
    <strong>【Level 1 & 2: 構図とアスペクト適合方式】</strong> フィルム規格固有の窓比率（instax mini 3:4 / Polaroid 1:1 / instax WIDE 16:10）およびクロップ方式（Crop to Window / Keep Aspect）の違いを確認できます。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 構図比較コンタクトシート (クリックで拡大)</h3>
    <img src="01_構図とフィット比較/comparison_formats.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="grid">
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('01_構図とフィット比較/01_Landscape_Crop.png')"><img src="01_構図とフィット比較/01_Landscape_Crop.png"></div>
      <div class="card-body"><div class="card-title">Landscape (Wide) / Crop</div><div class="card-desc">横長写真をWIDE窓いっぱいにクロップ配置。迫力あるスナップ写真に。</div></div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('01_構図とフィット比較/02_Landscape_KeepAspect.png')"><img src="01_構図とフィット比較/02_Landscape_KeepAspect.png"></div>
      <div class="card-body"><div class="card-title">Landscape (Wide) / Keep Aspect</div><div class="card-desc">3:2の元写真全体を欠損なくWIDE窓内に収容。左右に美しい余白。</div></div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('01_構図とフィット比較/03_Square_Polaroid.png')"><img src="01_構図とフィット比較/03_Square_Polaroid.png"></div>
      <div class="card-body"><div class="card-title">Square (Polaroid) / Crop</div><div class="card-desc">1:1の正方形に中央クロップ。ポラロイド特有のどっしりしたアゴと存在感。</div></div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('01_構図とフィット比較/04_Portrait_From_Landscape.png')"><img src="01_構図とフィット比較/04_Portrait_From_Landscape.png"></div>
      <div class="card-body"><div class="card-title">Portrait (Vertical) / Crop from Landscape</div><div class="card-desc">横長写真の中央をチェキ縦長(3:4)にトリミング。</div></div>
    </div>
    <div class="card">
      <div class="card-img-wrap" onclick="openModal('01_構図とフィット比較/05_Vertical_Portrait_PerfectFit.png')"><img src="01_構図とフィット比較/05_Vertical_Portrait_PerfectFit.png"></div>
      <div class="card-body"><div class="card-title">Portrait (Vertical) / Native Vertical</div><div class="card-desc">唯一の縦構図写真をチェキmini窓に配置。黄金プロポーション。</div></div>
    </div>
  </div>
</div>

<!-- Tab 2: Strengths -->
<div id="tab-strengths" class="section-content">
  <div class="desc-box">
    <strong>【Level 3: 現像エミュレーション強度 (0〜100)】</strong> 数値に応じて、黒浮き（Lift）、ハイライトロールオフ、周辺減光（Vignette）、輝度連動粒子（Grain）、薬液ムラが滑らかに変化します。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 強度別比較コンタクトシート (クリックで拡大)</h3>
    <img src="02_現像エミュレーション強度/comparison_strengths.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="grid">
    <div class="card"><div class="card-img-wrap" onclick="openModal('02_現像エミュレーション強度/strength_000_Bypass.png')"><img src="02_現像エミュレーション強度/strength_000_Bypass.png"></div><div class="card-body"><div class="card-title">強度 0 (Bypass)</div><div class="card-desc">完全非破壊。元画像のピクセル色調・コントラストを100%保持。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('02_現像エミュレーション強度/strength_035_Subtle.png')"><img src="02_現像エミュレーション強度/strength_035_Subtle.png"></div><div class="card-body"><div class="card-title">強度 35 (Subtle)</div><div class="card-desc">ナチュラル微調整。ほんのりとしたフィルムの温もり。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('02_現像エミュレーション強度/strength_065_Standard.png')"><img src="02_現像エミュレーション強度/strength_065_Standard.png"></div><div class="card-body"><div class="card-title">強度 65 (Standard - 推奨デフォルト)</div><div class="card-desc">最もバランスが良い基準値。リアルな黒浮きと自然な粒子。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('02_現像エミュレーション強度/strength_085_Rich.png')"><img src="02_現像エミュレーション強度/strength_085_Rich.png"></div><div class="card-body"><div class="card-title">強度 85 (Rich)</div><div class="card-desc">濃厚レトロ。深い影とクラシックなハイライトの粘り。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('02_現像エミュレーション強度/strength_100_Vintage.png')"><img src="02_現像エミュレーション強度/strength_100_Vintage.png"></div><div class="card-body"><div class="card-title">強度 100 (Vintage Max)</div><div class="card-desc">極限アナログ現像。強い粒子と薬液展開ムラ。</div></div></div>
  </div>
</div>

<!-- Tab 3: Tones -->
<div id="tab-tones" class="section-content">
  <div class="desc-box">
    <strong>【Film Tones: 独立フィルム現像トーン5種】</strong> 構図とは独立して指定可能な、時代やフィルムブランドを象徴するトーンプロファイルです。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 トーン比較コンタクトシート (クリックで拡大)</h3>
    <img src="03_フィルムトーン比較/comparison_tones.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="grid">
    <div class="card"><div class="card-img-wrap" onclick="openModal('03_フィルムトーン比較/tone_01_Modern_Clear.png')"><img src="03_フィルムトーン比較/tone_01_Modern_Clear.png"></div><div class="card-body"><div class="card-title">Modern Clear</div><div class="card-desc">instax風ハイキー。明るくクリアで肌色が綺麗に映える。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('03_フィルムトーン比較/tone_02_70s_Warm_Vintage.png')"><img src="03_フィルムトーン比較/tone_02_70s_Warm_Vintage.png"></div><div class="card-body"><div class="card-title">70s Warm Vintage</div><div class="card-desc">SX-70風濃厚暖色。夕暮れのような温かいクリームと琥珀色の黒浮き。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('03_フィルムトーン比較/tone_03_90s_Cool_Snap.png')"><img src="03_フィルムトーン比較/tone_03_90s_Cool_Snap.png"></div><div class="card-body"><div class="card-title">90s Cool Snap</div><div class="card-desc">Polaroid 600風青緑スナップ。90年代ストリートスナップのクールな空気感。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('03_フィルムトーン比較/tone_04_Archival_Sepia.png')"><img src="03_フィルムトーン比較/tone_04_Archival_Sepia.png"></div><div class="card-body"><div class="card-title">Archival Sepia</div><div class="card-desc">几帳面な記録・セピア。昭和初期の歴史的写真や博物館の記録写真の趣。</div></div></div>
    <div class="card"><div class="card-img-wrap" onclick="openModal('03_フィルムトーン比較/tone_05_Cinematic_Noir.png')"><img src="03_フィルムトーン比較/tone_05_Cinematic_Noir.png"></div><div class="card-body"><div class="card-title">Cinematic Noir</div><div class="card-desc">クール退色シネマ。高コントラストと青白いハイライトが静寂を演出。</div></div></div>
  </div>
</div>

<!-- Tab 4: Papers -->
<div id="tab-papers" class="section-content">
  <div class="desc-box">
    <strong>【Level 4: 印画紙トーンとテクスチャ】</strong> 印画紙のカラー（白・アイボリー・ヴィンテージ黄ばみ・黒）と紙面テクスチャ（繊維粒状感）の比較です。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 用紙カラー比較 (クリックで拡大)</h3>
    <img src="04_印画紙トーンとテクスチャ/comparison_papers.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="contact-sheet-container">
    <h3>🔍 紙面テクスチャ強度ズーム比較 (0 / 50 / 80)</h3>
    <img src="04_印画紙トーンとテクスチャ/comparison_textures_zoom.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
</div>

<!-- Tab 5: Fonts -->
<div id="tab-fonts" class="section-content">
  <div class="desc-box">
    <strong>【Level 5: 手書きスタイル・主要13書体】</strong> 昭和王子の情景に合わせたフォント表現力と、視覚サイズ正規化による均整の取れたレイアウトを確認できます。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 フォント一覧コンタクトシート (クリックで拡大)</h3>
    <img src="05_手書きスタイルと主要フォント/comparison_fonts_overview.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="contact-sheet-container">
    <h3>🔍 文字部分クローズアップ比較 (筆致・線幅・インクかすれ)</h3>
    <img src="05_手書きスタイルと主要フォント/comparison_fonts_zoom.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
</div>

<!-- Tab 6: Inks -->
<div id="tab-inks" class="section-content">
  <div class="desc-box">
    <strong>【Level 5: インク色と物理質感】</strong> ペン種ごとの物理プロファイル（エッジの滲み、筆圧によるかすれ、顔料の均一性、金属ラメ反射）の微細な質感です。
  </div>
  <div class="contact-sheet-container">
    <h3>📊 インク色比較コンタクトシート (クリックで拡大)</h3>
    <img src="06_インク色と物理質感/comparison_inks.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
  <div class="contact-sheet-container">
    <h3>🔍 インク物理質感クローズアップ (滲み・ラメ反射)</h3>
    <img src="06_インク色と物理質感/comparison_inks_zoom.png" class="contact-sheet-img" onclick="openModal(this.src)">
  </div>
</div>

<!-- Image Modal -->
<div id="imageModal" class="modal" onclick="closeModal()">
  <span class="modal-close">&times;</span>
  <img id="modalImg" class="modal-content">
</div>

<script>
function showTab(tabId) {
  document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.section-content').forEach(sec => sec.classList.remove('active'));
  event.target.classList.add('active');
  document.getElementById(tabId).classList.add('active');
}
function openModal(src) {
  document.getElementById('modalImg').src = src;
  document.getElementById('imageModal').classList.add('active');
}
function closeModal() {
  document.getElementById('imageModal').classList.remove('active');
}
document.addEventListener('keydown', function(e) {
  if (e.key === "Escape") closeModal();
});
</script>
</body>
</html>
"""
    out_html = os.path.join(base_dir, "index.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"  [Viewer Created] {out_html}")


if __name__ == "__main__":
    main()
