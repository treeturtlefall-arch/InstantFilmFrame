"""
generate_hero_banner.py
InstantFilmFrame の公式看板ヒーローバナー (assets/hero_banner.png) を生成するスクリプト。
デスク上に3枚の異なる世界観のインスタント写真（チェキmini・ポラロイド正方形・黒枠ノワール）が
エモくレイアウトされた世界水準のファーストビューバナーを作成します。
"""
import os
import sys
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame


def load_normalized_image(path, max_dim=1600):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def create_studio_background(w, h):
    """深みのあるダークスタジオデスク背景（ビネット＆微細グレイン）を生成"""
    rng = np.random.RandomState(42)

    y_grid, x_grid = np.ogrid[:h, :w]
    # 中央やや左上にスポットライト
    cx, cy = w * 0.48, h * 0.45
    dist = np.sqrt(((x_grid - cx) / w) ** 2 + ((y_grid - cy) / h) ** 2)

    # 放射状グラデーション (中心: #262932, 周辺: #121316)
    vignette = np.clip(1.0 - dist * 1.05, 0.0, 1.0) ** 1.3
    base_col_center = np.array([36, 40, 48], dtype=np.float32)
    base_col_edge = np.array([16, 17, 20], dtype=np.float32)

    bg = base_col_edge[None, None, :] + (base_col_center - base_col_edge)[None, None, :] * vignette[:, :, None]

    # 微細な木目・スタジオテクスチャノイズ
    wood_lines = np.sin((y_grid / 4.0) + rng.normal(0, 0.4, (h, 1))) * 1.5
    grain = rng.normal(0, 2.5, (h, w, 3)).astype(np.float32)

    bg = np.clip(bg + wood_lines[:, :, None] * 0.4 + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(bg)


def paste_rotated_card_with_shadow(canvas, card_img, center_pos, angle_deg, shadow_offset=(0, 18), shadow_blur=28, shadow_alpha=110):
    """カードを影付きで回転合成する"""
    # 1. 影用マスクの作成
    w, h = card_img.size
    shadow_pad = 60
    mask_canvas = Image.new("RGBA", (w + shadow_pad * 2, h + shadow_pad * 2), (0, 0, 0, 0))
    # 角丸矩形マスク
    mask_draw = ImageDraw.Draw(mask_canvas)
    radius = int(min(w, h) * 0.035)
    mask_draw.rounded_rectangle([shadow_pad, shadow_pad, shadow_pad + w, shadow_pad + h], radius=radius, fill=(0, 0, 0, shadow_alpha))

    # ガウスぼかし
    blurred_shadow = mask_canvas.filter(ImageFilter.GaussianBlur(shadow_blur))
    # 影を回転
    rot_shadow = blurred_shadow.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    # カードを RGBA 化して角丸マスクを適用
    card_rgba = card_img.convert("RGBA")
    corner_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(corner_mask).rounded_rectangle([0, 0, w, h], radius=radius, fill=255)
    card_rgba.putalpha(corner_mask)

    # カードを回転
    rot_card = card_rgba.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    # 座標計算
    sh_x = int(center_pos[0] - rot_shadow.width // 2 + shadow_offset[0])
    sh_y = int(center_pos[1] - rot_shadow.height // 2 + shadow_offset[1])
    canvas.paste(rot_shadow, (sh_x, sh_y), rot_shadow)

    card_x = int(center_pos[0] - rot_card.width // 2)
    card_y = int(center_pos[1] - rot_card.height // 2)
    canvas.paste(rot_card, (card_x, card_y), rot_card)


def generate_hero_banner():
    banner_w = 1920
    banner_h = 1080
    out_path = os.path.join(PROJECT_ROOT, "assets", "hero_banner.png")

    print("1. 背景スタジオテクスチャを生成中...")
    canvas = create_studio_background(banner_w, banner_h)

    # -------------------------------------------------------------------------
    # 2. 3枚の主役カードをレンダリング
    # -------------------------------------------------------------------------
    path_a = r"C:\Users\coffe\Documents\ComfyUI\output\Anima\2026-10-25-031034_anima_aestheticV11_42.png"
    path_e = r"C:\Users\coffe\Documents\ComfyUI\output\2026\Eleanor\02\2026-02-11-040710__226201694656457.png"
    path_f = r"C:\Users\coffe\Documents\ComfyUI\output\2026\Haru\02\2026-02-17-191012__1049626925841773.png"

    # [カード 1: 左側 (E)] スタジャン女性 (正方形 1:1, 70s Warm Vintage, アイボリー紙)
    print("2.1 左カード (70sポラロイド) レンダリング中...")
    src_e = load_normalized_image(path_e, max_dim=1400)
    cfg_e = InstantFrameConfig(
        frame_format="Square (Polaroid)",
        fit_mode="Crop to Window",
        emulation_strength=70,
        film_tone="70s Warm Vintage (SX-70風濃厚暖色)",
        paper_tone="Warm Ivory",
        paper_texture=55,
        caption_text="Chilly autumn breeze, '92.",
        date_string="'92 11 04",
        handwriting_style="Traveler Marker (太マーカー・油性マジック)",
        font_choice="RocknRoll One (極太マーカーPOP)",
        ink_color="Marker Black (油性マッキー黒)",
        layout_mode="Center Caption + Right Date",
        font_scale=1.0,
        handwriting_wobble=45,
        crop_position="Center",
        crop_zoom=1.0,
        seed=77,
    )
    np_e, _, _, _ = render_instant_film_frame(src_e, cfg_e)
    pil_e = Image.fromarray((np_e * 255).astype(np.uint8))

    # [カード 2: 右側 (F)] 夜の街角少女 (正方形 1:1, Cinematic Noir, 黒枠紙, 銀ペン)
    print("2.2 右カード (シネマノワール黒枠) レンダリング中...")
    src_f = load_normalized_image(path_f, max_dim=1400)
    cfg_f = InstantFrameConfig(
        frame_format="Square (Polaroid)",
        fit_mode="Crop to Window",
        emulation_strength=80,
        film_tone="Cinematic Noir (クール退色シネマ)",
        paper_tone="Matte Black",
        paper_texture=50,
        caption_text="City lights and midnight breeze.",
        date_string="'98 02 17",
        handwriting_style="Cinema Monologue (繊細独白・英字スクリプト)",
        font_choice="しねきゃぷしょん (映画字幕)",
        ink_color="Metallic Silver (シルバーラメ)",
        layout_mode="Center Caption + Right Date",
        font_scale=1.0,
        handwriting_wobble=40,
        crop_position="Center",
        crop_zoom=1.0,
        seed=333,
    )
    np_f, _, _, _ = render_instant_film_frame(src_f, cfg_f)
    pil_f = Image.fromarray((np_f * 255).astype(np.uint8))

    # [カード 3: 中央 (A)] カメラを構える少女 (縦長チェキ 3:4, Modern Clear, ピュアホワイト紙, ポスカピンク)
    print("2.3 中央主役カード (カメラ少女チェキ) レンダリング中...")
    src_a = load_normalized_image(path_a, max_dim=1600)
    cfg_a = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=60,
        film_tone="Modern Clear (instax風ハイキー)",
        paper_tone="Pure White",
        paper_texture=50,
        caption_text="ファインダー越しのキミ。",
        date_string="'26 10.25",
        handwriting_style="Heisei Pop (チェキ・ポスカ丸文字)",
        font_choice="瀬戸フォント (親しみ丸文字)",
        ink_color="Posca Pink (アイドルピンク)",
        layout_mode="Center Caption + Right Date",
        font_scale=1.05,
        handwriting_wobble=50,
        crop_position="Center",
        crop_zoom=1.0,
        seed=42,
    )
    np_a, _, _, _ = render_instant_film_frame(src_a, cfg_a)
    pil_a = Image.fromarray((np_a * 255).astype(np.uint8))

    # -------------------------------------------------------------------------
    # 3. カードのリサイズ ＆ デスク上へのレイアウト配置
    # -------------------------------------------------------------------------
    # 中央のチェキ: 高さ 680px 程度
    scale_a = 680 / pil_a.height
    thumb_a = pil_a.resize((int(pil_a.width * scale_a), 680), Image.Resampling.LANCZOS)

    # 左右のポラロイド: 高さ 590px 程度
    scale_e = 590 / pil_e.height
    thumb_e = pil_e.resize((int(pil_e.width * scale_e), 590), Image.Resampling.LANCZOS)

    scale_f = 590 / pil_f.height
    thumb_f = pil_f.resize((int(pil_f.width * scale_f), 590), Image.Resampling.LANCZOS)

    print("3. カードを角度と影付きで合成中...")
    # 配置順: 左 (E) -> 右 (F) -> 中央 (A 最前面)
    pos_e = (660, 680)
    pos_f = (1440, 690)
    pos_a = (1050, 650)

    paste_rotated_card_with_shadow(canvas, thumb_e, pos_e, angle_deg=-9.5, shadow_offset=(-4, 22), shadow_blur=32, shadow_alpha=120)
    paste_rotated_card_with_shadow(canvas, thumb_f, pos_f, angle_deg=8.5, shadow_offset=(6, 22), shadow_blur=32, shadow_alpha=130)
    paste_rotated_card_with_shadow(canvas, thumb_a, pos_a, angle_deg=1.5, shadow_offset=(2, 26), shadow_blur=38, shadow_alpha=140)

    # -------------------------------------------------------------------------
    # 4. ガラスモーフィズム調 タイトルカードの描画 (左上)
    # -------------------------------------------------------------------------
    print("4. タイトルカードを描画中...")
    card_box_w = 660
    card_box_h = 240
    bx0, by0 = 70, 65
    bx1, by1 = bx0 + card_box_w, by0 + card_box_h

    # ガラスモーフィズム背景 (半透明ダーク + 微細ハイライト境界)
    glass = Image.new("RGBA", (card_box_w, card_box_h), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glass)
    g_draw.rounded_rectangle([0, 0, card_box_w, card_box_h], radius=16, fill=(16, 18, 24, 220), outline=(70, 80, 100, 180), width=1)
    # 上辺の微細グローライン
    g_draw.line([(16, 1), (card_box_w - 16, 1)], fill=(200, 220, 255, 90), width=1)

    canvas.paste(glass, (bx0, by0), glass)

    draw = ImageDraw.Draw(canvas)

    ui_font_reg = "C:/Windows/Fonts/segoeui.ttf"
    ui_font_bold = "C:/Windows/Fonts/segoeuib.ttf"
    font_jp_bold = os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf")

    try:
        f_logo = ImageFont.truetype(ui_font_bold, 44)
        f_badge_v = ImageFont.truetype(ui_font_bold, 15)
        f_tagline = ImageFont.truetype(ui_font_bold, 20)
        f_subdesc = ImageFont.truetype(ui_font_reg, 15)
        f_pill = ImageFont.truetype(ui_font_bold, 13)
    except Exception:
        f_logo = f_badge_v = f_tagline = f_subdesc = f_pill = ImageFont.load_default()

    # タイトルロゴ
    tx = bx0 + 32
    ty = by0 + 26
    draw.text((tx, ty), "InstantFilmFrame", fill=(255, 255, 255), font=f_logo)

    # バージョンバッジ (v1.0.0)
    logo_w = draw.textlength("InstantFilmFrame", font=f_logo)
    v_box_x = tx + logo_w + 16
    v_box_y = ty + 12
    draw.rounded_rectangle([v_box_x, v_box_y, v_box_x + 64, v_box_y + 24], radius=6, fill=(40, 52, 68), outline=(75, 110, 160), width=1)
    draw.text((v_box_x + 10, v_box_y + 4), "v1.0.0", fill=(130, 190, 255), font=f_badge_v)

    # サブタイトル
    draw.text((tx, ty + 56), "Physical Emulation & Margin Typography Engine for ComfyUI", fill=(245, 190, 90), font=f_tagline)
    draw.text(
        (tx, ty + 88),
        "Authentic millimetric framing, 0–100 chemical development & expressive handwriting ink physics.",
        fill=(170, 175, 188),
        font=f_subdesc,
    )

    # 特長ピルタグ群
    pills = [
        ("Portrait / Square / Wide", (35, 45, 60), (70, 95, 135), (150, 195, 255)),
        ("0–100 Chemical Tone", (32, 50, 40), (60, 120, 85), (130, 240, 165)),
        ("Capillary Ink Physics", (55, 38, 32), (140, 80, 65), (255, 150, 120)),
        ("20 Hand Typefaces", (48, 35, 55), (120, 75, 145), (230, 160, 255)),
    ]

    px = tx
    py = ty + 128
    for p_text, p_bg, p_border, p_fg in pills:
        pw = draw.textlength(p_text, font=f_pill) + 20
        draw.rounded_rectangle([px, py, px + pw, py + 26], radius=6, fill=p_bg, outline=p_border, width=1)
        draw.text((px + 10, py + 5), p_text, fill=p_fg, font=f_pill)
        px += pw + 12

    # -------------------------------------------------------------------------
    # 5. 保存
    # -------------------------------------------------------------------------
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"看板ヒーローバナー保存完了: {out_path} ({banner_w}x{banner_h})")


if __name__ == "__main__":
    generate_hero_banner()
