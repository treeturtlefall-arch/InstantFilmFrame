"""
generate_paper_texture_steps.py
InstantFilmFrame の「0〜100 印画紙質感スライダー (paper_texture)」の連続変化を
5段階（0%, 25%, 50%, 75%, 100%）で可視化する比較ストリップ生成スクリプト。
candidate-photo の「放課後・夕暮れの教室窓辺 (Portrait / instax mini)」を使用し、
新品のポリマー印画紙から自然な繊維感、そして経年変化（日焼け・フォクシング斑点）までの推移を表現します。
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


def generate_paper_texture_strip(
    src_path,
    out_path,
    paper_tone="Pure White",
    caption="放課後、いつもの場所で。",
    date_str="17:45",
):
    print(f"画像読み込み: {src_path}")
    src_np = load_normalized_image(src_path, max_dim=1200)

    texture_steps = [0, 25, 50, 75, 100]
    step_labels = [
        ("0%", "Flat Digital", "Zero Texture / Digital Flat Base"),
        ("25%", "Smooth Polymer", "Pristine Card / Die-cut Edges"),
        ("50%", "Natural Fiber", "Balanced Texture & Paper Waviness (Default)"),
        ("75%", "Mild Aging", "Gentle Warmth & Natural Storage Patina"),
        ("100%", "Vintage Patina", "Organic Foxing, Yellowing & Rich Fibers"),
    ]

    rendered_cards = []
    for t in texture_steps:
        print(f"  レンダリング: paper_texture = {t} ...")
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            emulation_strength=60,
            film_tone="Warm Amber (70s Vintage)",
            paper_tone=paper_tone,
            paper_texture=t,
            caption_text=caption,
            date_string=date_str,
            handwriting_style="Diary Pen (Casual Notes)",
            font_choice="Zen Kurenaido (Ballpoint)",
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=1.0,
            handwriting_wobble=45,
            crop_position="Center",
            seed=108,
        )
        out_np, _, c_mask, _ = render_instant_film_frame(src_np, cfg)
        pil_im = Image.fromarray((out_np * 255).astype(np.uint8), mode="RGB")
        mask_im = Image.fromarray((np.clip(c_mask, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
        rendered_cards.append((pil_im, mask_im))

    card_sample = rendered_cards[0][0]
    target_card_w = 440
    scale = target_card_w / card_sample.width
    target_card_h = int(card_sample.height * scale)

    num_cards = len(texture_steps)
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

    title_text = "0–100 Physical Paper Texture & Materiality Pipeline"
    sub_text = "Separated physical modeling: Pristine modern polymer card stock to balanced natural fibers and organic decades-aged patina"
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
            b_bg = (52, 42, 28)
            b_border = (145, 105, 55)
            b_accent = (255, 195, 105)
        else:
            b_bg = (28, 30, 36)
            b_border = (50, 54, 64)
            b_accent = (215, 220, 230)

        draw.rounded_rectangle(badge_rect, radius=8, fill=b_bg, outline=b_border, width=1)
        draw.text((cx + 16, badge_y + 7), f"Paper Texture: {pct}", fill=b_accent, font=f_badge_pct)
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
        "Texture 0: Flat digital bypass   |   Texture 50: Default authentic polymer & fiber   |   Texture 100: Heavy vintage oxidation, yellowing & foxing",
        fill=(175, 182, 195),
        font=f_footer,
    )

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"印画紙ストリップ保存完了: {out_path} ({canvas_w}x{canvas_h})")


if __name__ == "__main__":
    anime_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")
    src_classroom = os.path.join(anime_dir, "案2. 【Portrait  縦型】放課後・夕暮れの教室窓辺（エモーショナルな青春スナップ）.png")

    out_file = os.path.join(PROJECT_ROOT, "assets", "paper_texture_steps.png")
    generate_paper_texture_strip(
        src_path=src_classroom,
        out_path=out_file,
        paper_tone="Pure White",
        caption="放課後、いつもの場所で。",
        date_str="17:45",
    )
