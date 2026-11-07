"""
generate_emulation_steps.py
InstantFilmFrame の「0〜100 化学現像エミュレーション」の連続的な変化を
5段階（0%, 25%, 50%, 75%, 100%）で美しく可視化する比較ストリップ生成スクリプト。
candidate-photo の 70s アメリカンダイナー (Real Square) および 夏の縁側ラムネ少女 (Anime Portrait) を使用します。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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


def generate_steps_strip(
    src_path,
    out_path,
    frame_format="Square (Polaroid)",
    film_tone="Warm Amber (70s Vintage)",
    paper_tone="Warm Ivory",
    paper_texture=45,
    caption="Classic Diner on Route 66",
    date_str="'75 06 20",
    handwriting_style="Traveler Marker (Chisel Tip)",
    font_choice="Slackside One (Relaxed Felt)",
    ink_color="Marker Black (Permanent)",
    font_scale=1.15,
    title_text="0–100 Chemical Development Emulation Pipeline (Polaroid 600 / SX-70)",
    sub_text="Seamless transition from 100% untouched pixels (Bypass) to authentic instant photochemical development",
):
    print(f"画像読み込み: {src_path}")
    src_np = load_normalized_image(src_path, max_dim=1200)

    strengths = [0, 25, 50, 75, 100]
    step_labels = [
        ("0%", "Bypass", "100% Untouched Pixels"),
        ("25%", "Subtle Tone", "Soft Toe & Micro Optical Blur"),
        ("50%", "Balanced", "Natural Shadows & Vignetting"),
        ("75%", "Vivid Instant", "Cream Roll-off & Split Tones"),
        ("100%", "Deep Chemistry", "Dye Grain & Chemical Fall-off"),
    ]

    rendered_cards = []
    for s in strengths:
        print(f"  レンダリング: emulation_strength = {s} ...")
        cfg = InstantFrameConfig(
            frame_format=frame_format,
            fit_mode="Crop to Window",
            emulation_strength=s,
            film_tone=film_tone,
            paper_tone=paper_tone,
            paper_texture=paper_texture,
            caption_text=caption,
            date_string=date_str,
            handwriting_style=handwriting_style,
            font_choice=font_choice,
            ink_color=ink_color,
            layout_mode="Center Caption + Right Date",
            font_scale=font_scale,
            handwriting_wobble=45,
            crop_position="Center",
            seed=77,
        )
        out_np, _, c_mask, _ = render_instant_film_frame(src_np, cfg)
        pil_im = Image.fromarray((out_np * 255).astype(np.uint8), mode="RGB")
        mask_im = Image.fromarray((np.clip(c_mask, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
        rendered_cards.append((pil_im, mask_im))

    card_sample = rendered_cards[0][0]
    target_card_w = 440
    scale = target_card_w / card_sample.width
    target_card_h = int(card_sample.height * scale)

    num_cards = len(strengths)
    padding_x = 32
    gap = 24
    header_h = 130
    footer_h = 80
    badge_h = 68

    canvas_w = padding_x * 2 + num_cards * target_card_w + (num_cards - 1) * gap
    canvas_h = header_h + badge_h + target_card_h + footer_h

    canvas = Image.new("RGB", (canvas_w, canvas_h), (20, 21, 24))
    draw = ImageDraw.Draw(canvas)

    ui_font_reg = "C:/Windows/Fonts/segoeui.ttf"
    ui_font_bold = "C:/Windows/Fonts/segoeuib.ttf"
    try:
        f_title = ImageFont.truetype(ui_font_bold, 32)
        f_sub = ImageFont.truetype(ui_font_reg, 18)
        f_badge_pct = ImageFont.truetype(ui_font_bold, 20)
        f_badge_sub = ImageFont.truetype(ui_font_reg, 14)
        f_footer = ImageFont.truetype(ui_font_reg, 16)
    except Exception:
        f_title = f_sub = f_badge_pct = f_badge_sub = f_footer = ImageFont.load_default()

    draw.text((padding_x, 26), title_text, fill=(255, 255, 255), font=f_title)
    draw.text((padding_x, 72), sub_text, fill=(160, 165, 178), font=f_sub)
    draw.line([(padding_x, 114), (canvas_w - padding_x, 114)], fill=(42, 45, 52), width=1)

    for idx, ((card, c_mask), (pct, label_main, label_desc)) in enumerate(zip(rendered_cards, step_labels)):
        cx = padding_x + idx * (target_card_w + gap)
        badge_y = header_h + 10
        card_y = badge_y + badge_h

        badge_w = target_card_w
        badge_rect = [cx, badge_y, cx + badge_w, badge_y + 54]
        if pct == "0%":
            b_bg = (30, 44, 62)
            b_border = (65, 105, 155)
            b_accent = (115, 185, 255)
        elif pct == "50%":
            b_bg = (30, 48, 38)
            b_border = (65, 125, 85)
            b_accent = (125, 235, 165)
        elif pct == "100%":
            b_bg = (48, 32, 28)
            b_border = (135, 75, 65)
            b_accent = (255, 135, 105)
        else:
            b_bg = (28, 30, 36)
            b_border = (50, 54, 64)
            b_accent = (215, 220, 230)

        draw.rounded_rectangle(badge_rect, radius=8, fill=b_bg, outline=b_border, width=1)
        draw.text((cx + 16, badge_y + 7), f"Strength: {pct}", fill=b_accent, font=f_badge_pct)
        draw.text((cx + 16, badge_y + 31), f"{label_main} — {label_desc}", fill=(185, 190, 200), font=f_badge_sub)

        thumb = card.resize((target_card_w, target_card_h), Image.Resampling.LANCZOS)
        thumb_mask = c_mask.resize((target_card_w, target_card_h), Image.Resampling.LANCZOS)
        shadow_rect = [cx - 4, card_y - 2, cx + target_card_w + 4, card_y + target_card_h + 6]
        draw.rounded_rectangle(shadow_rect, radius=10, fill=(10, 10, 12))

        thumb_rgba = thumb.convert("RGBA")
        thumb_rgba.putalpha(thumb_mask)
        canvas.paste(thumb_rgba, (cx, card_y), thumb_rgba)
        draw = ImageDraw.Draw(canvas)

    footer_y = canvas_h - footer_h + 18
    footer_rect = [padding_x, footer_y, canvas_w - padding_x, footer_y + 44]
    draw.rounded_rectangle(footer_rect, radius=8, fill=(28, 30, 36), outline=(46, 50, 60), width=1)

    draw.text(
        (padding_x + 22, footer_y + 11),
        "Strength 0: Pure bypass (pixels 100% preserved)   |   Strength 50: Recommended balanced vintage   |   Strength 100: Maximum organic chemistry & grain",
        fill=(175, 182, 195),
        font=f_footer,
    )

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"ストリップ保存完了: {out_path} ({canvas_w}x{canvas_h})")


if __name__ == "__main__":
    real_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "real")
    anime_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")

    # 1. 正方形ポラロイド版 (Real Classic Diner / Warm Amber 70s Vintage)
    src_diner = os.path.join(real_dir, "3. 【Square  正方形】クラシックダイナーの赤いソファ席（レトロアメリカン）.png")
    out_file = os.path.join(PROJECT_ROOT, "assets", "emulation_strength_steps.png")
    generate_steps_strip(
        src_path=src_diner,
        out_path=out_file,
        frame_format="Square (Polaroid)",
        film_tone="Warm Amber (70s Vintage)",
        paper_tone="Warm Ivory",
        paper_texture=45,
        caption="Classic Diner on Route 66",
        date_str="'75 06 20",
        handwriting_style="Traveler Marker (Chisel Tip)",
        font_choice="Slackside One (Relaxed Felt)",
        ink_color="Marker Black (Permanent)",
        font_scale=1.15,
        title_text="0–100 Chemical Development Emulation Pipeline (Polaroid 600 / Warm Amber)",
        sub_text="Seamless transition from 100% untouched pixels (Bypass) to authentic instant photochemical development",
    )

    # 2. 縦長チェキ版 (Anime Summer Ramune / Modern Clear)
    src_ramune = os.path.join(anime_dir, "案1. 【Portrait  縦型】夏の縁側ラムネ少女（日常スナップ・清涼感）.png")
    out_portrait = os.path.join(PROJECT_ROOT, "assets", "emulation_strength_portrait.png")
    generate_steps_strip(
        src_path=src_ramune,
        out_path=out_portrait,
        frame_format="Portrait (Vertical)",
        film_tone="Modern Clear (instax)",
        paper_tone="Pure White",
        paper_texture=35,
        caption="夏休み初日！",
        date_str="2026.08.01",
        handwriting_style="Heisei Pop (Round Cheki)",
        font_choice="Seto Font (Round Pop)",
        ink_color="Posca Pink (Opaque Paint)",
        font_scale=1.05,
        title_text="0–100 Emulation Pipeline (Portrait instax mini / Modern Clear)",
        sub_text="Clean high-key skin tones, gentle highlight roll-off, and subtle toe lift for anime & portrait photography",
    )
