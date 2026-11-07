"""
render_candidate_photos.py
candidate-photo 配下のリアル風・アニメ風写真に対して InstantFilmFrame のフレーム・現像エミュレーション・手書き文字を付与し、
README用の高品位な作例・比較画像（スタジオダークUIカード仕様）・総合ギャラリーを生成します。
"""
import os
import sys
import time
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# プロジェクトルートをパスに追加
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame


def load_image_normalized(path: str) -> np.ndarray:
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    im = Image.open(path).convert("RGB")
    return np.array(im, dtype=np.float32) / 255.0


ANIME_DIR = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")
REAL_DIR = os.path.join(PROJECT_ROOT, "candidate-photo", "real")
OUT_DIR = os.path.join(PROJECT_ROOT, "candidate-photo", "rendered")
ASSETS_GALLERY_DIR = os.path.join(PROJECT_ROOT, "assets", "showcase_gallery")

# 10アイテムの定義
ITEMS = [
    # ------------------- ANIME -------------------
    {
        "category": "anime",
        "id": "01_anime_portrait_ramune",
        "title": "夏の縁側ラムネ少女",
        "en_scene": "Summer Engawa & Ramune",
        "subtitle": "日常スナップ・清涼感",
        "src": os.path.join(ANIME_DIR, "案1. 【Portrait  縦型】夏の縁側ラムネ少女（日常スナップ・清涼感）.png"),
        "config": InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=60,
            film_tone="Modern Clear (instax)",
            paper_tone="Pure White",
            paper_texture=35,
            caption_text="夏休み初日！",
            date_string="2026.08.01",
            handwriting_style="Heisei Pop (Round Cheki)",
            font_choice="Seto Font (Round Pop)",
            ink_color="Posca Pink (Opaque Paint)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.05,
            handwriting_wobble=50,
            seed=42,
        ),
    },
    {
        "category": "anime",
        "id": "02_anime_portrait_classroom",
        "title": "放課後・夕暮れの教室窓辺",
        "en_scene": "After-School Sunset Window",
        "subtitle": "青春ノスタルジースナップ",
        "src": os.path.join(ANIME_DIR, "案2. 【Portrait  縦型】放課後・夕暮れの教室窓辺（エモーショナルな青春スナップ）.png"),
        "config": InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=70,
            film_tone="Warm Amber (70s Vintage)",
            paper_tone="Aged Vintage",
            paper_texture=55,
            caption_text="放課後、いつもの場所で。",
            date_string="17:45",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Zen Kurenaido (Ballpoint)",
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=45,
            seed=108,
        ),
    },
    {
        "category": "anime",
        "id": "03_anime_square_cream_soda",
        "title": "純喫茶のメロンクリームソーダ",
        "en_scene": "Retro Cafe Cream Soda",
        "subtitle": "レトロアメリカン・ポップ",
        "src": os.path.join(ANIME_DIR, "案3. 【Square  正方形】純喫茶のメロンクリームソーダ（レトロアメリカン・ノスタルジー）.png"),
        "config": InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Vivid Pop (Summer Punch)",
            paper_tone="Warm Ivory",
            paper_texture=45,
            caption_text="お気に入りの純喫茶にて☆",
            date_string="'83 07 14",
            handwriting_style="Traveler Marker (Chisel Tip)",
            font_choice="851 MakaPop (Thick Marker)",
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=0.98,
            handwriting_wobble=45,
            seed=77,
        ),
    },
    {
        "category": "anime",
        "id": "04_anime_square_neon_alley",
        "title": "雨上がりの夜・ネオン路地裏",
        "en_scene": "Rainy Neon Back Alley",
        "subtitle": "シネマティック・ミッドナイト",
        "src": os.path.join(ANIME_DIR, "案4. 【Square  正方形】雨上がりの夜・ネオン路地裏（シネマティック・夜景）.png"),
        "config": InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=75,
            film_tone="Cinematic Teal (Moody Film)",
            paper_tone="Matte Black",
            paper_texture=40,
            caption_text="Midnight wanderer.",
            date_string="02:15 AM",
            handwriting_style="Cinema Monologue (Subtitles & Script)",
            font_choice="Cinecaption (Cinema Subtitle)",
            ink_color="Metallic Silver (Metallic)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=35,
            seed=333,
        ),
    },
    {
        "category": "anime",
        "id": "05_anime_landscape_drive",
        "title": "海沿いドライブの助手席スナップ",
        "en_scene": "Coastal Drive Passenger Seat",
        "subtitle": "ロードトリップ・開放感",
        "src": os.path.join(ANIME_DIR, "案5. 【Landscape  横型】海沿いドライブの助手席スナップ（ロードトリップ・開放感）.png"),
        "config": InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Cool Cyan (90s Snap)",
            paper_tone="Pure White",
            paper_texture=40,
            caption_text="風が気持ちいい！海沿いドライブ",
            date_string="'98 08 12",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Tekitou Poem (Casual Notes)",
            ink_color="Marker Blue (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=50,
            seed=555,
        ),
    },
    # ------------------- REAL -------------------
    {
        "category": "real",
        "id": "01_real_portrait_cider",
        "title": "縁側でサイダーを飲む少女",
        "en_scene": "Summer Engawa & Cider",
        "subtitle": "夏の日常スナップ・ポートレート",
        "src": os.path.join(REAL_DIR, "1. 【Portrait  縦型】縁側でサイダーを飲む少女（夏の日常スナップ）.png"),
        "config": InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=60,
            film_tone="Modern Clear (instax)",
            paper_tone="Pure White",
            paper_texture=35,
            caption_text="縁側のサイダー、夏の午後。",
            date_string="'26 08.01",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Zen Kurenaido (Ballpoint)",
            ink_color="Posca Pink (Opaque Paint)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=45,
            seed=42,
        ),
    },
    {
        "category": "real",
        "id": "02_real_portrait_sunset_pier",
        "title": "夕暮れの防波堤に佇む女性",
        "en_scene": "Golden Hour at the Pier",
        "subtitle": "エモーショナルな旅の記憶",
        "src": os.path.join(REAL_DIR, "2. 【Portrait  縦型】夕暮れの防波堤に佇む女性（エモーショナルな旅の記憶）.png"),
        "config": InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=70,
            film_tone="Warm Amber (70s Vintage)",
            paper_tone="Aged Vintage",
            paper_texture=55,
            caption_text="夕暮れの防波堤にて。",
            date_string="17:45",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Zen Kurenaido (Ballpoint)",
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=45,
            seed=108,
        ),
    },
    {
        "category": "real",
        "id": "03_real_square_diner_booth",
        "title": "クラシックダイナーの赤いソファ席",
        "en_scene": "Route 66 Classic Diner Booth",
        "subtitle": "レトロアメリカン・70sヴィンテージ",
        "src": os.path.join(REAL_DIR, "3. 【Square  正方形】クラシックダイナーの赤いソファ席（レトロアメリカン）.png"),
        "config": InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Warm Amber (70s Vintage)",
            paper_tone="Warm Ivory",
            paper_texture=45,
            caption_text="Classic Diner on Route 66",
            date_string="'75 06 20",
            handwriting_style="Traveler Marker (Chisel Tip)",
            font_choice="Slackside One (Relaxed Felt)",
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.15,
            handwriting_wobble=45,
            seed=77,
        ),
    },
    {
        "category": "real",
        "id": "04_real_square_bar_counter",
        "title": "深夜の静寂なバーカウンター",
        "en_scene": "Midnight Bar Sanctuary",
        "subtitle": "黒枠ポラロイド・ミッドナイト",
        "src": os.path.join(REAL_DIR, "4. 【Square  正方形】深夜の静寂なバーカウンター（黒枠ポラロイド）.png"),
        "config": InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=75,
            film_tone="Cinematic Teal (Moody Film)",
            paper_tone="Matte Black",
            paper_texture=40,
            caption_text="Midnight sanctuary.",
            date_string="01:45 AM",
            handwriting_style="Cinema Monologue (Subtitles & Script)",
            font_choice="Cinecaption (Cinema Subtitle)",
            ink_color="Metallic Silver (Metallic)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=35,
            seed=333,
        ),
    },
    {
        "category": "real",
        "id": "05_real_landscape_coastal_drive",
        "title": "オープンカーで海岸道路を走るロードトリップ",
        "en_scene": "Pacific Coast Convertible",
        "subtitle": "instax WIDE・90sスナップ",
        "src": os.path.join(REAL_DIR, "5. 【Landscape  横型】オープンカーで海岸道路を走るロードトリップ.png"),
        "config": InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Cool Cyan (90s Snap)",
            paper_tone="Pure White",
            paper_texture=40,
            caption_text="海沿いハイウェイ、夏の午後。",
            date_string="'98 08 14",
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Tekitou Poem (Casual Notes)",
            ink_color="Marker Blue (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=50,
            seed=555,
        ),
    },
]


def load_ui_fonts():
    """スタジオUI描画用のフォント群を読み込む（絵文字豆腐を完全排除し、日英ともに美しい書体を使用）"""
    ui_bold = "C:/Windows/Fonts/segoeuib.ttf"
    ui_reg = "C:/Windows/Fonts/segoeui.ttf"
    jp_bold = os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf")
    jp_reg = os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf")

    fonts = {}
    try:
        fonts["en_h1"] = ImageFont.truetype(ui_bold, 30)
        fonts["en_sub"] = ImageFont.truetype(ui_reg, 17)
        fonts["en_badge"] = ImageFont.truetype(ui_bold, 14)
        fonts["en_pill_label"] = ImageFont.truetype(ui_bold, 12)
        fonts["en_pill_val"] = ImageFont.truetype(ui_bold, 15)
        fonts["jp_h1"] = ImageFont.truetype(jp_bold, 25)
        fonts["jp_sub"] = ImageFont.truetype(jp_reg, 19)
        fonts["grid_h1"] = ImageFont.truetype(ui_bold, 38)
        fonts["grid_sub"] = ImageFont.truetype(ui_reg, 20)
        fonts["grid_row"] = ImageFont.truetype(ui_bold, 18)
        fonts["grid_col_title"] = ImageFont.truetype(ui_bold, 18)
        fonts["grid_col_sub"] = ImageFont.truetype(ui_reg, 14)
        fonts["grid_spec"] = ImageFont.truetype(ui_reg, 14)
        fonts["grid_spec_bold"] = ImageFont.truetype(ui_bold, 14)
    except Exception:
        default_f = ImageFont.load_default()
        for k in [
            "en_h1", "en_sub", "en_badge", "en_pill_label", "en_pill_val",
            "jp_h1", "jp_sub", "grid_h1", "grid_sub", "grid_row",
            "grid_col_title", "grid_col_sub", "grid_spec", "grid_spec_bold"
        ]:
            fonts[k] = default_f
    return fonts


def paste_card_with_studio_shadow(
    canvas: Image.Image,
    card_rgb: Image.Image,
    card_mask_np: np.ndarray,
    pos: tuple[int, int],
    target_size: tuple[int, int],
    is_black_paper: bool = False,
):
    """
    外枠のダイカット角丸マスク (card_mask) をアルファ適用し、
    ダークスタジオ背景上で立体的に浮かび上がるドロップシャドウとエッジリム光を付与して合成する。
    """
    tw, th = target_size
    resized_rgb = card_rgb.resize((tw, th), Image.Resampling.LANCZOS)

    mask_pil = Image.fromarray((np.clip(card_mask_np, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
    resized_mask = mask_pil.resize((tw, th), Image.Resampling.LANCZOS)

    # ドロップシャドウの生成
    pad = 36
    shadow_layer = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    shadow_alpha = Image.eval(resized_mask, lambda a: int(a * 0.62))
    shadow_color = Image.new("RGBA", (tw, th), (0, 0, 0, 255))
    shadow_layer.paste(shadow_color, (pad, pad + 10), shadow_alpha)
    shadow_blurred = shadow_layer.filter(ImageFilter.GaussianBlur(16))

    x, y = pos
    canvas.paste(shadow_blurred, (x - pad, y - pad), shadow_blurred)

    # 黒枠ポラロイド (Matte Black) の場合、ダーク背景に沈まないよう微細なスタジオ環境リムハイライトを描画
    if is_black_paper:
        rim_layer = Image.new("RGBA", (tw + 4, th + 4), (0, 0, 0, 0))
        rim_mask = resized_mask.resize((tw + 2, th + 2), Image.Resampling.BILINEAR)
        rim_color = Image.new("RGBA", (tw + 2, th + 2), (82, 90, 108, 160))
        rim_layer.paste(rim_color, (1, 1), rim_mask)
        canvas.paste(rim_layer, (x - 1, y - 1), rim_layer)

    card_rgba = resized_rgb.convert("RGBA")
    card_rgba.putalpha(resized_mask)
    canvas.paste(card_rgba, (x, y), card_rgba)


def draw_vector_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, color: tuple[int, int, int]):
    """絵文字フォント非依存のシャープなベクターアイコンを描画"""
    if kind == "anime":
        # 4芒星スパークルアイコン (Illustration / Anime)
        pts = [
            (cx, cy - 7),
            (cx + 2, cy - 2),
            (cx + 7, cy),
            (cx + 2, cy + 2),
            (cx, cy + 7),
            (cx - 2, cy + 2),
            (cx - 7, cy),
            (cx - 2, cy - 2),
        ]
        draw.polygon(pts, fill=color)
    else:
        # カメラフレーム＆レンズアイコン (Photorealistic)
        draw.rounded_rectangle([cx - 7, cy - 5, cx + 7, cy + 6], radius=2, outline=color, width=2)
        draw.ellipse([cx - 3, cy - 2, cx + 3, cy + 4], outline=color, width=2)
        draw.rectangle([cx - 3, cy - 7, cx + 3, cy - 5], fill=color)


def draw_spec_grid(
    draw: ImageDraw.ImageDraw,
    box_x: int,
    box_y: int,
    box_w: int,
    cfg: InstantFrameConfig,
    fonts: dict,
    override_font_label: str = None,
):
    """カード下部に4項目（Film Tone / Paper Stock / Pen & Ink / Typography）の2×2スペックピルを美しく整列描画"""
    tone_short = f"{cfg.film_tone.split('(')[0].strip()} ({cfg.emulation_strength}%)"
    paper_short = f"{cfg.paper_tone.split('(')[0].strip()} (Tex: {cfg.paper_texture})"
    ink_short = cfg.ink_color.split("(")[0].strip()
    font_short = override_font_label if override_font_label else cfg.font_choice.split("(")[0].strip()

    specs = [
        ("FILM TONE", tone_short, (130, 215, 170)),
        ("PAPER STOCK", paper_short, (240, 210, 145)),
        ("PEN & INK", ink_short, (255, 165, 195)),
        ("TYPOGRAPHY", font_short, (155, 200, 255)),
    ]

    gap_x = 12
    gap_y = 10
    cell_w = (box_w - gap_x) // 2
    cell_h = 52

    for idx, (label, val, accent_col) in enumerate(specs):
        col = idx % 2
        row = idx // 2
        cx = box_x + col * (cell_w + gap_x)
        cy = box_y + row * (cell_h + gap_y)

        draw.rounded_rectangle(
            [cx, cy, cx + cell_w, cy + cell_h],
            radius=8,
            fill=(16, 18, 23),
            outline=(38, 42, 52),
            width=1,
        )
        # 左端のカラーアクセントバー
        draw.rounded_rectangle([cx, cy + 8, cx + 3, cy + cell_h - 8], radius=1, fill=accent_col)

        draw.text((cx + 12, cy + 7), label, fill=(135, 142, 158), font=fonts["en_pill_label"])
        draw.text((cx + 12, cy + 24), val, fill=(235, 238, 245), font=fonts["en_pill_val"])


def build_side_by_side_comparison(
    anime_data: dict,
    real_data: dict,
    case_num: str,
    en_title: str,
    jp_title: str,
    format_badge: str,
    fonts: dict,
    override_real_pil: Image.Image = None,
    override_real_font_name: str = None,
) -> Image.Image:
    """
    アニメ調（左）× フォトリアル（右）の比較ショーケース画像をスタジオダークUIで生成する。
    """
    img_a = anime_data["pil"]
    mask_a = anime_data["card_mask"]
    cfg_a = anime_data["config"]
    item_a = anime_data["item"]

    img_r = override_real_pil if override_real_pil is not None else real_data["pil"]
    mask_r = real_data["card_mask"]
    cfg_r = real_data["config"]
    item_r = real_data["item"]

    # 写真の高さ・サイズ設計（Portrait/Squareは高さ 860px、Landscapeは幅が広いため高さ 640px に最適化）
    is_landscape = "Landscape" in cfg_a.frame_format
    target_h = 640 if is_landscape else 840
    w_a = int(img_a.width * (target_h / img_a.height))
    w_r = int(img_r.width * (target_h / img_r.height))

    # カラム内の2×2スペックピルが絶対に窮屈にならない最小カラム内幅を保証
    min_inner_w = 560
    inner_w_a = max(w_a, min_inner_w)
    inner_w_r = max(w_r, min_inner_w)

    col_pad = 28
    col_w_a = inner_w_a + col_pad * 2
    col_w_r = inner_w_r + col_pad * 2

    col_top_bar_h = 56
    spec_grid_h = 114
    col_h = col_top_bar_h + target_h + 24 + spec_grid_h + col_pad

    outer_pad = 32
    col_gap = 28
    header_h = 96

    total_w = outer_pad + col_w_a + col_gap + col_w_r + outer_pad
    total_h = header_h + col_h + outer_pad

    canvas = Image.new("RGB", (total_w, total_h), (15, 17, 21))
    draw = ImageDraw.Draw(canvas)

    # 1. トップヘッダー領域
    case_pill_text = f"CASE {case_num}"
    cp_w = int(draw.textlength(case_pill_text, font=fonts["en_badge"])) + 24
    cp_x = outer_pad
    cp_y = 26
    draw.rounded_rectangle(
        [cp_x, cp_y, cp_x + cp_w, cp_y + 30],
        radius=6,
        fill=(40, 52, 72),
        outline=(75, 105, 150),
        width=1,
    )
    draw.text((cp_x + 12, cp_y + 6), case_pill_text, fill=(145, 200, 255), font=fonts["en_badge"])

    # 英語メインタイトル + 日本語サブタイトル
    title_x = cp_x + cp_w + 16
    draw.text((title_x, 21), en_title, fill=(248, 250, 252), font=fonts["en_h1"])
    en_title_w = int(draw.textlength(en_title, font=fonts["en_h1"]))
    draw.text((title_x + en_title_w + 18, 25), f"—  {jp_title}", fill=(175, 182, 198), font=fonts["jp_sub"])

    # 右上フォーマットバッジ
    fb_w = int(draw.textlength(format_badge, font=fonts["en_badge"])) + 28
    fb_x = total_w - outer_pad - fb_w
    fb_y = 26
    draw.rounded_rectangle(
        [fb_x, fb_y, fb_x + fb_w, fb_y + 30],
        radius=6,
        fill=(28, 32, 40),
        outline=(58, 64, 78),
        width=1,
    )
    draw.text((fb_x + 14, fb_y + 6), format_badge, fill=(210, 218, 232), font=fonts["en_badge"])

    # ヘッダー区切りライン
    draw.line([(outer_pad, 74), (total_w - outer_pad, 74)], fill=(34, 38, 46), width=1)

    # 2. 左右カラムコンテナの描画
    columns = [
        {
            "x": outer_pad,
            "col_w": col_w_a,
            "inner_w": inner_w_a,
            "kind": "anime",
            "badge_text": "ANIME / ILLUSTRATION",
            "badge_bg": (48, 26, 38),
            "badge_border": (135, 60, 95),
            "badge_fg": (255, 155, 195),
            "scene_label": item_a["en_scene"],
            "pil": img_a,
            "mask": mask_a,
            "photo_w": w_a,
            "cfg": cfg_a,
            "override_font": None,
        },
        {
            "x": outer_pad + col_w_a + col_gap,
            "col_w": col_w_r,
            "inner_w": inner_w_r,
            "kind": "real",
            "badge_text": "PHOTOREALISTIC / LIVE",
            "badge_bg": (22, 40, 54),
            "badge_border": (55, 115, 155),
            "badge_fg": (135, 215, 255),
            "scene_label": item_r["en_scene"],
            "pil": img_r,
            "mask": mask_r,
            "photo_w": w_r,
            "cfg": cfg_r,
            "override_font": override_real_font_name,
        },
    ]

    col_y = header_h
    for col in columns:
        cx = col["x"]
        cw = col["col_w"]

        # カラム背景パネル
        draw.rounded_rectangle(
            [cx, col_y, cx + cw, col_y + col_h],
            radius=14,
            fill=(22, 25, 31),
            outline=(42, 46, 56),
            width=1,
        )

        # カラム上部バー（写真枠の上に被せず、独立ヘッダーとして配置）
        b_text = col["badge_text"]
        bw = int(draw.textlength(b_text, font=fonts["en_badge"])) + 38
        bx = cx + col_pad
        by = col_y + 16
        draw.rounded_rectangle(
            [bx, by, bx + bw, by + 28],
            radius=6,
            fill=col["badge_bg"],
            outline=col["badge_border"],
            width=1,
        )
        draw_vector_icon(draw, col["kind"], bx + 15, by + 14, col["badge_fg"])
        draw.text((bx + 28, by + 5), b_text, fill=col["badge_fg"], font=fonts["en_badge"])

        # シーン名（カラム右上）
        sc_text = col["scene_label"]
        sc_w = int(draw.textlength(sc_text, font=fonts["en_sub"]))
        draw.text(
            (cx + cw - col_pad - sc_w, by + 3),
            sc_text,
            fill=(170, 178, 192),
            font=fonts["en_sub"],
        )

        # インスタント写真カードの貼り付け（中央揃え + 外枠角丸マスク + ドロップシャドウ）
        photo_x = cx + (cw - col["photo_w"]) // 2
        photo_y = col_y + col_top_bar_h + 6
        is_black = "Black" in col["cfg"].paper_tone
        paste_card_with_studio_shadow(
            canvas=canvas,
            card_rgb=col["pil"],
            card_mask_np=col["mask"],
            pos=(photo_x, photo_y),
            target_size=(col["photo_w"], target_h),
            is_black_paper=is_black,
        )

        # ImageDraw再バインド（RGBA合成後）
        draw = ImageDraw.Draw(canvas)

        # カラム下部 2×2 スペックピルグリッド
        spec_y = photo_y + target_h + 22
        draw_spec_grid(
            draw=draw,
            box_x=cx + col_pad,
            box_y=spec_y,
            box_w=col["inner_w"],
            cfg=col["cfg"],
            fonts=fonts,
            override_font_label=col["override_font"],
        )

    return canvas


def build_overview_gallery_10(rendered_map: dict, fonts: dict) -> Image.Image:
    """
    全10作例（5 Cases × 上段Anime / 下段Photorealistic）を一覧できる
    高視認性マスターショーケースバナーを生成する。
    各列に Case ヘッダー、各カード下に Tone / Paper / Ink & Font タグを配置。
    """
    case_meta = [
        ("01", "Summer Memory", "Portrait • instax mini (3:4)", "01_anime_portrait_ramune", "01_real_portrait_cider"),
        ("02", "Sunset Nostalgia", "Portrait • instax mini (3:4)", "02_anime_portrait_classroom", "02_real_portrait_sunset_pier"),
        ("03", "Retro Diner & Soda", "Square • Polaroid 600 (1:1)", "03_anime_square_cream_soda", "03_real_square_diner_booth"),
        ("04", "Midnight Noir", "Square • Polaroid Black (1:1)", "04_anime_square_neon_alley", "04_real_square_bar_counter"),
        ("05", "Coastal Roadtrip", "Landscape • instax WIDE (16:10)", "05_anime_landscape_drive", "05_real_landscape_coastal_drive"),
    ]

    thumb_h = 540
    col_pad_inner = 16
    col_gap = 20
    outer_pad = 36

    # 各列の幅を算出
    columns_info = []
    for c_num, c_title, c_fmt, a_id, r_id in case_meta:
        a_pil = rendered_map[a_id]["pil"]
        tw = int(a_pil.width * (thumb_h / a_pil.height))
        col_w = max(tw + col_pad_inner * 2, 390)
        columns_info.append({
            "num": c_num,
            "title": c_title,
            "fmt": c_fmt,
            "a_data": rendered_map[a_id],
            "r_data": rendered_map[r_id],
            "thumb_w": tw,
            "col_w": col_w,
        })

    total_w = outer_pad * 2 + sum(c["col_w"] for c in columns_info) + col_gap * (len(columns_info) - 1)
    top_banner_h = 108
    col_header_h = 64
    row_badge_h = 38
    card_spec_h = 58
    row_block_h = row_badge_h + thumb_h + card_spec_h + 16
    row_gap = 22

    total_h = top_banner_h + col_header_h + row_block_h * 2 + row_gap + outer_pad

    canvas = Image.new("RGB", (total_w, total_h), (14, 16, 20))
    draw = ImageDraw.Draw(canvas)

    # メインタイトル＆サブタイトル
    draw.text(
        (outer_pad, 24),
        "InstantFilmFrame — 10-Shot Showcase Gallery (Anime & Photorealistic Versatility)",
        fill=(250, 252, 255),
        font=fonts["grid_h1"],
    )
    draw.text(
        (outer_pad, 70),
        "3 Physical Formats (instax mini 3:4 • Polaroid 600 1:1 • instax WIDE 16:10)  ×  0–100 Chemical Development  ×  4 Paper Stocks  ×  Capillary Ink Physics",
        fill=(165, 175, 192),
        font=fonts["grid_sub"],
    )

    # 各列の描画
    curr_x = outer_pad
    for col in columns_info:
        cw = col["col_w"]
        tw = col["thumb_w"]
        ch_y = top_banner_h

        # 列ヘッダーボックス
        draw.rounded_rectangle(
            [curr_x, ch_y, curr_x + cw, ch_y + col_header_h - 8],
            radius=10,
            fill=(24, 28, 36),
            outline=(48, 54, 68),
            width=1,
        )
        draw.text(
            (curr_x + 14, ch_y + 8),
            f"Case {col['num']}: {col['title']}",
            fill=(240, 244, 250),
            font=fonts["grid_col_title"],
        )
        draw.text(
            (curr_x + 14, ch_y + 32),
            col["fmt"],
            fill=(140, 185, 240),
            font=fonts["grid_col_sub"],
        )

        # 上段 (Anime) & 下段 (Real)
        rows_pair = [
            ("anime", "ANIME / ILLUSTRATION", (255, 155, 195), (46, 24, 36), col["a_data"], ch_y + col_header_h),
            ("real", "PHOTOREALISTIC / LIVE", (135, 215, 255), (20, 38, 52), col["r_data"], ch_y + col_header_h + row_block_h + row_gap),
        ]

        for kind, r_label, r_fg, r_bg, data, ry in rows_pair:
            # カードスロット枠
            draw.rounded_rectangle(
                [curr_x, ry, curr_x + cw, ry + row_block_h],
                radius=12,
                fill=(20, 23, 29),
                outline=(38, 42, 52),
                width=1,
            )

            # カテゴリミニバー
            draw.rounded_rectangle(
                [curr_x + 12, ry + 8, curr_x + cw - 12, ry + 32],
                radius=6,
                fill=r_bg,
            )
            draw_vector_icon(draw, kind, curr_x + 26, ry + 20, r_fg)
            draw.text((curr_x + 38, ry + 11), r_label, fill=r_fg, font=fonts["en_pill_label"])

            # インスタント写真本体
            px = curr_x + (cw - tw) // 2
            py = ry + row_badge_h + 4
            cfg = data["config"]
            paste_card_with_studio_shadow(
                canvas=canvas,
                card_rgb=data["pil"],
                card_mask_np=data["card_mask"],
                pos=(px, py),
                target_size=(tw, thumb_h),
                is_black_paper=("Black" in cfg.paper_tone),
            )
            draw = ImageDraw.Draw(canvas)

            # 下部スペック2行要約
            sy = py + thumb_h + 10
            tone_s = f"{cfg.film_tone.split('(')[0].strip()} ({cfg.emulation_strength}%)"
            paper_s = cfg.paper_tone.split("(")[0].strip()
            ink_s = cfg.ink_color.split("(")[0].strip()
            font_s = cfg.font_choice.split("(")[0].strip()

            line1 = f"Tone: {tone_s}  •  Paper: {paper_s}"
            line2 = f"Ink: {ink_s}  •  Font: {font_s}"
            draw.text((curr_x + 14, sy), line1, fill=(215, 222, 235), font=fonts["grid_spec_bold"])
            draw.text((curr_x + 14, sy + 20), line2, fill=(155, 165, 182), font=fonts["grid_spec"])

        curr_x += cw + col_gap

    return canvas


def main():
    print("=" * 68)
    print("InstantFilmFrame - Rendering 10 Showcase Candidates & Studio Comparisons")
    print("=" * 68)

    fonts = load_ui_fonts()
    rendered_map = {}

    for item in ITEMS:
        category = item["category"]
        item_id = item["id"]
        title = item["title"]
        src_path = item["src"]
        cfg = item["config"]

        category_out_dir = os.path.join(OUT_DIR, category)
        os.makedirs(category_out_dir, exist_ok=True)
        out_png = os.path.join(category_out_dir, f"{item_id}.png")

        print(f"\nRendering [{category}] {title}...")
        t0 = time.time()
        arr = load_image_normalized(src_path)
        res, win_mask, card_mask, txt = render_instant_film_frame(arr, cfg)
        t1 = time.time()

        out_pil = Image.fromarray((np.clip(res, 0.0, 1.0) * 255.0).astype(np.uint8))
        out_pil.save(out_png)
        rendered_map[item_id] = {
            "pil": out_pil,
            "card_mask": card_mask,
            "win_mask": win_mask,
            "item": item,
            "config": cfg,
            "text": txt,
            "path": out_png,
        }
        print(f"  -> Saved: {out_png} ({out_pil.size[0]}x{out_pil.size[1]}, {t1-t0:.2f}s)")

    # ------------------- 比較画像の生成 (Studio Side-by-Side) -------------------
    compare_out_dir = os.path.join(OUT_DIR, "comparison")
    os.makedirs(compare_out_dir, exist_ok=True)
    os.makedirs(ASSETS_GALLERY_DIR, exist_ok=True)

    pairs = [
        (
            "01",
            "01_anime_portrait_ramune",
            "01_real_portrait_cider",
            "01_compare_portrait_summer",
            "Summer Memory",
            "夏の縁側日常スナップ",
            "Portrait (instax mini) • 3:4 Aspect",
        ),
        (
            "02",
            "02_anime_portrait_classroom",
            "02_real_portrait_sunset_pier",
            "02_compare_portrait_sunset",
            "Sunset Nostalgia",
            "夕暮れと旅の記憶",
            "Portrait (instax mini) • 3:4 Aspect",
        ),
        (
            "03",
            "03_anime_square_cream_soda",
            "03_real_square_diner_booth",
            "03_compare_square_diner_soda",
            "Retro Diner & Cream Soda",
            "純喫茶 ＆ アメリカンダイナー",
            "Square (Polaroid 600) • 1:1 Aspect",
        ),
        (
            "04",
            "04_anime_square_neon_alley",
            "04_real_square_bar_counter",
            "04_compare_square_noir_bar_neon",
            "Midnight Cinematic Noir",
            "深夜の静寂と雨上がりネオン",
            "Square (Polaroid Black) • 1:1 Aspect",
        ),
        (
            "05",
            "05_anime_landscape_drive",
            "05_real_landscape_coastal_drive",
            "05_compare_landscape_roadtrip",
            "Coastal Highway Roadtrip",
            "海沿い海岸線ドライブ",
            "Landscape (instax WIDE) • 16:10 Aspect",
        ),
    ]

    for case_num, anime_key, real_key, pair_id, en_title, jp_title, fmt_badge in pairs:
        canvas = build_side_by_side_comparison(
            anime_data=rendered_map[anime_key],
            real_data=rendered_map[real_key],
            case_num=case_num,
            en_title=en_title,
            jp_title=jp_title,
            format_badge=fmt_badge,
            fonts=fonts,
        )
        pair_out_path = os.path.join(compare_out_dir, f"{pair_id}.png")
        canvas.save(pair_out_path)
        shutil.copy2(pair_out_path, os.path.join(ASSETS_GALLERY_DIR, f"{pair_id}.png"))
        print(f"Generated studio comparison: {pair_out_path} ({canvas.size[0]}x{canvas.size[1]})")

        # Case 03 の場合、リアル版も 851 MakaPop にしたバリエーションも生成
        if pair_id == "03_compare_square_diner_soda":
            real_makapop_path = os.path.join(
                PROJECT_ROOT, "candidate-photo", "rendered", "font_test_case03", "real_test_makapop.png"
            )
            if os.path.exists(real_makapop_path):
                img_r_maka = Image.open(real_makapop_path).convert("RGB")
                canvas_maka = build_side_by_side_comparison(
                    anime_data=rendered_map[anime_key],
                    real_data=rendered_map[real_key],
                    case_num=case_num,
                    en_title=en_title,
                    jp_title=f"{jp_title} (851 MakaPop 統一版)",
                    format_badge=fmt_badge,
                    fonts=fonts,
                    override_real_pil=img_r_maka,
                    override_real_font_name="851 MakaPop",
                )
                alt_pair_path = os.path.join(compare_out_dir, "03_compare_square_diner_soda_both_makapop.png")
                canvas_maka.save(alt_pair_path)
                shutil.copy2(
                    alt_pair_path,
                    os.path.join(ASSETS_GALLERY_DIR, "03_compare_square_diner_soda_both_makapop.png"),
                )
                print(f"Generated studio comparison (Both MakaPop): {alt_pair_path}")

    # ------------------- 総合一覧グリッド (Overview Showcase Grid) -------------------
    grid_canvas = build_overview_gallery_10(rendered_map, fonts)
    grid_out_path = os.path.join(compare_out_dir, "overview_gallery_10.jpg")
    grid_canvas.save(grid_out_path, quality=94)
    shutil.copy2(grid_out_path, os.path.join(ASSETS_GALLERY_DIR, "overview_gallery_10.jpg"))
    # 旧 overview_grid.jpg を参照している箇所との互換のためにもコピー
    shutil.copy2(grid_out_path, os.path.join(ASSETS_GALLERY_DIR, "overview_grid.jpg"))
    print(f"\nGenerated 10-shot overview grid: {grid_out_path} ({grid_canvas.size[0]}x{grid_canvas.size[1]})")
    print("=" * 68)
    print("All tasks completed successfully!")


if __name__ == "__main__":
    main()
