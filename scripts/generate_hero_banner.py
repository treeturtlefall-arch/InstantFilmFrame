"""
generate_hero_banner.py
InstantFilmFrame の公式看板ヒーローバナー (assets/hero_banner.png) を生成するスクリプト。
candidate-photo の厳選作例（アニメ調 × フォトリアル、全4種の印画紙カラー Pure White / Warm Ivory / Aged Vintage / Matte Black）を
ダークスタジオデスク上に各カードの手書き文字がすべて美しく読める黄金バランスでレイアウトします。
"""
import os
import sys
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
    cx, cy = w * 0.50, h * 0.56
    dist = np.sqrt(((x_grid - cx) / w) ** 2 + ((y_grid - cy) / h) ** 2)

    vignette = np.clip(1.0 - dist * 1.05, 0.0, 1.0) ** 1.25
    base_col_center = np.array([38, 42, 52], dtype=np.float32)
    base_col_edge = np.array([15, 16, 20], dtype=np.float32)

    bg = base_col_edge[None, None, :] + (base_col_center - base_col_edge)[None, None, :] * vignette[:, :, None]

    wood_lines = np.sin((y_grid / 4.0) + rng.normal(0, 0.4, (h, 1))) * 1.3
    grain = rng.normal(0, 2.2, (h, w, 3)).astype(np.float32)

    bg = np.clip(bg + wood_lines[:, :, None] * 0.4 + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(bg)


def paste_rotated_card_with_shadow(
    canvas,
    card_img,
    card_mask_np,
    center_pos,
    target_h,
    angle_deg,
    shadow_offset=(0, 20),
    shadow_blur=30,
    shadow_alpha=140,
    is_black_paper=False,
):
    """カードを本来の card_mask アルファ・リム光・立体ドロップシャドウ付きで回転合成する"""
    scale = target_h / card_img.height
    tw = int(card_img.width * scale)
    th = target_h

    resized_card = card_img.resize((tw, th), Image.Resampling.LANCZOS)
    mask_pil = Image.fromarray((np.clip(card_mask_np, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
    resized_mask = mask_pil.resize((tw, th), Image.Resampling.LANCZOS)

    shadow_pad = 64
    mask_canvas = Image.new("RGBA", (tw + shadow_pad * 2, th + shadow_pad * 2), (0, 0, 0, 0))
    sh_alpha_mask = Image.eval(resized_mask, lambda a: int(a * (shadow_alpha / 255.0)))
    sh_fill = Image.new("RGBA", (tw, th), (0, 0, 0, 255))
    mask_canvas.paste(sh_fill, (shadow_pad, shadow_pad), sh_alpha_mask)

    blurred_shadow = mask_canvas.filter(ImageFilter.GaussianBlur(shadow_blur))
    rot_shadow = blurred_shadow.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    card_rgba = resized_card.convert("RGBA")
    if is_black_paper:
        rim_canvas = Image.new("RGBA", (tw + 4, th + 4), (0, 0, 0, 0))
        rim_mask = resized_mask.resize((tw + 4, th + 4), Image.Resampling.BILINEAR)
        rim_fill = Image.new("RGBA", (tw + 4, th + 4), (95, 105, 125, 185))
        rim_canvas.paste(rim_fill, (0, 0), rim_mask)
        card_rgba.putalpha(resized_mask)
        rim_canvas.paste(card_rgba, (2, 2), card_rgba)
        rot_card = rim_canvas.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    else:
        card_rgba.putalpha(resized_mask)
        rot_card = card_rgba.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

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

    anime_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")
    real_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "real")

    # 4枚の象徴的なカードを横方向にゆったり広げ、手書きキャプションが互いに隠れないように配置
    cards_spec = [
        # [1: 左端] Real Sunset Pier (Portrait, Warm Amber, Aged Vintage)
        {
            "name": "Real Sunset Pier (Aged Vintage)",
            "src": os.path.join(real_dir, "2. 【Portrait  縦型】夕暮れの防波堤に佇む女性（エモーショナルな旅の記憶）.png"),
            "cfg": InstantFrameConfig(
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
            "pos": (290, 690),
            "target_h": 575,
            "angle": 8.0,
            "sh_offset": (-6, 22),
            "is_black": False,
        },
        # [2: 右端] Anime Neon Alley (Square, Cinematic Teal, Matte Black, Silver Glitter)
        {
            "name": "Anime Neon Alley (Matte Black)",
            "src": os.path.join(anime_dir, "案4. 【Square  正方形】雨上がりの夜・ネオン路地裏（シネマティック・夜景）.png"),
            "cfg": InstantFrameConfig(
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
            "pos": (1605, 650),
            "target_h": 575,
            "angle": -7.5,
            "sh_offset": (8, 22),
            "is_black": True,
        },
        # [3: 中央右] Real Classic Diner (Square, Warm Amber, Warm Ivory, Slackside One)
        {
            "name": "Real Classic Diner (Warm Ivory)",
            "src": os.path.join(real_dir, "3. 【Square  正方形】クラシックダイナーの赤いソファ席（レトロアメリカン）.png"),
            "cfg": InstantFrameConfig(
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
            "pos": (1155, 665),
            "target_h": 610,
            "angle": -2.2,
            "sh_offset": (4, 25),
            "is_black": False,
        },
        # [4: 中央左・最前面] Anime Summer Ramune (Portrait, Modern Clear, Pure White, Posca Pink)
        {
            "name": "Anime Summer Ramune (Pure White)",
            "src": os.path.join(anime_dir, "案1. 【Portrait  縦型】夏の縁側ラムネ少女（日常スナップ・清涼感）.png"),
            "cfg": InstantFrameConfig(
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
            "pos": (705, 650),
            "target_h": 645,
            "angle": 2.5,
            "sh_offset": (2, 28),
            "is_black": False,
        },
    ]

    for c_spec in cards_spec:
        print(f"2. レンダリング & 合成中: {c_spec['name']}...")
        src_arr = load_normalized_image(c_spec["src"], max_dim=1500)
        res_np, _, c_mask, _ = render_instant_film_frame(src_arr, c_spec["cfg"])
        pil_card = Image.fromarray((np.clip(res_np, 0.0, 1.0) * 255.0).astype(np.uint8))
        paste_rotated_card_with_shadow(
            canvas=canvas,
            card_img=pil_card,
            card_mask_np=c_mask,
            center_pos=c_spec["pos"],
            target_h=c_spec["target_h"],
            angle_deg=c_spec["angle"],
            shadow_offset=c_spec["sh_offset"],
            shadow_blur=32,
            shadow_alpha=145,
            is_black_paper=c_spec["is_black"],
        )

    # -------------------------------------------------------------------------
    # ガラスモーフィズム調 タイトルカードの描画 (上部)
    # -------------------------------------------------------------------------
    print("3. タイトルカードを描画中...")
    card_box_w = 820
    card_box_h = 225
    bx0, by0 = 64, 42

    glass = Image.new("RGBA", (card_box_w, card_box_h), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glass)
    g_draw.rounded_rectangle(
        [0, 0, card_box_w, card_box_h],
        radius=16,
        fill=(15, 17, 23, 228),
        outline=(68, 78, 98, 190),
        width=1,
    )
    g_draw.line([(16, 1), (card_box_w - 16, 1)], fill=(200, 220, 255, 95), width=1)

    canvas.paste(glass, (bx0, by0), glass)

    draw = ImageDraw.Draw(canvas)
    ui_font_reg = "C:/Windows/Fonts/segoeui.ttf"
    ui_font_bold = "C:/Windows/Fonts/segoeuib.ttf"

    try:
        f_logo = ImageFont.truetype(ui_font_bold, 44)
        f_badge_v = ImageFont.truetype(ui_font_bold, 15)
        f_tagline = ImageFont.truetype(ui_font_bold, 20)
        f_subdesc = ImageFont.truetype(ui_font_reg, 15)
        f_pill = ImageFont.truetype(ui_font_bold, 13)
    except Exception:
        f_logo = f_badge_v = f_tagline = f_subdesc = f_pill = ImageFont.load_default()

    tx = bx0 + 30
    ty = by0 + 22
    draw.text((tx, ty), "InstantFilmFrame", fill=(255, 255, 255), font=f_logo)

    logo_w = draw.textlength("InstantFilmFrame", font=f_logo)
    v_box_x = tx + logo_w + 16
    v_box_y = ty + 12
    draw.rounded_rectangle(
        [v_box_x, v_box_y, v_box_x + 64, v_box_y + 24],
        radius=6,
        fill=(40, 52, 68),
        outline=(75, 110, 160),
        width=1,
    )
    draw.text((v_box_x + 10, v_box_y + 4), "v1.0.0", fill=(130, 190, 255), font=f_badge_v)

    ap_x = v_box_x + 74
    ap_text = "Anime & Photorealistic"
    ap_w = draw.textlength(ap_text, font=f_badge_v) + 22
    draw.rounded_rectangle(
        [ap_x, v_box_y, ap_x + ap_w, v_box_y + 24],
        radius=6,
        fill=(48, 30, 44),
        outline=(135, 70, 110),
        width=1,
    )
    draw.text((ap_x + 11, v_box_y + 4), ap_text, fill=(255, 165, 210), font=f_badge_v)

    draw.text(
        (tx, ty + 56),
        "Physical Emulation & Margin Typography Engine for ComfyUI",
        fill=(245, 190, 90),
        font=f_tagline,
    )
    draw.text(
        (tx, ty + 86),
        "Authentic millimetric die-cut framing, 0–100 chemical development & capillary handwriting ink physics.",
        fill=(172, 178, 192),
        font=f_subdesc,
    )

    pills = [
        ("Portrait 3:4 / Square 1:1 / Wide 16:10", (35, 45, 60), (70, 95, 135), (150, 195, 255)),
        ("0–100 Chemical Tone", (32, 50, 40), (60, 120, 85), (130, 240, 165)),
        ("4 Paper Stocks", (52, 44, 30), (135, 105, 60), (245, 205, 130)),
        ("Capillary Ink Physics", (55, 35, 42), (140, 75, 95), (255, 155, 185)),
        ("20 Hand Typefaces", (48, 35, 55), (120, 75, 145), (230, 160, 255)),
    ]

    px = tx
    py = ty + 124
    for p_text, p_bg, p_border, p_fg in pills:
        pw = draw.textlength(p_text, font=f_pill) + 18
        draw.rounded_rectangle([px, py, px + pw, py + 26], radius=6, fill=p_bg, outline=p_border, width=1)
        draw.text((px + 9, py + 5), p_text, fill=p_fg, font=f_pill)
        px += pw + 10

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"看板ヒーローバナー保存完了: {out_path} ({banner_w}x{banner_h})")


if __name__ == "__main__":
    generate_hero_banner()
