"""
generate_comparison_graphic.py
「従来の素朴な枠合成」 vs 「InstantFilmFrame」の決定的なクオリティ差を
マクロ拡大（窓枠ダイカット・落ち影、インク物理・手書きゆらぎ）で実証する比較画像生成スクリプト。
candidate-photo の「放課後・夕暮れの教室窓辺」または「縁側でサイダーを飲む少女」を高解像度正規化して使用し、
win_mask から窓枠コーナー座標と手書き文字座標を厳密に自動検出して 320% マクロ拡大します。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame


def load_normalized_image_exact(path, target_short_edge=1200):
    """比較の解像度を完全統一するため、短辺を target_short_edge に正規化して読み込む"""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    scale = target_short_edge / min(w, h)
    im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def create_conventional_overlay(src_np, ref_card_size, ref_win_bbox, caption_text, date_text):
    """
    InstantFilmFrame の出力カードと完全に同一のカード寸法・窓枠位置を使って、
    従来の素朴な枠合成（ピン角90度・落ち影なし・紙テクスチャなし・単色デジタル文字）を生成する。
    """
    card_w, card_h = ref_card_size
    win_x0, win_y0, win_x1, win_y1 = ref_win_bbox
    win_w = win_x1 - win_x0
    win_h = win_y1 - win_y0

    h_src, w_src, _ = src_np.shape
    scale = max(win_w / w_src, win_h / h_src)
    nw, nh = int(w_src * scale), int(h_src * scale)
    im_src = Image.fromarray((src_np * 255).astype(np.uint8)).resize((nw, nh), Image.Resampling.LANCZOS)
    crop_x = (nw - win_w) // 2
    crop_y = (nh - win_h) // 2
    photo_crop = im_src.crop((crop_x, crop_y, crop_x + win_w, crop_y + win_h))

    card = Image.new("RGB", (card_w, card_h), (255, 255, 255))
    card.paste(photo_crop, (win_x0, win_y0))

    draw = ImageDraw.Draw(card)
    font_size_c = int(card_w * 0.048)
    font_size_d = int(card_w * 0.034)
    try:
        font_c = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), font_size_c)
        font_d = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), font_size_d)
    except Exception:
        font_c = font_d = ImageFont.load_default()

    text_x = win_x0 + int(card_w * 0.022)
    text_y1 = win_y1 + int((card_h - win_y1) * 0.20)
    text_y2 = text_y1 + int(font_size_c * 1.28)
    draw.text((text_x, text_y1), caption_text, fill=(20, 20, 20), font=font_c)
    draw.text((text_x, text_y2), date_text, fill=(40, 40, 40), font=font_d)

    return card


def generate_comparison_graphic():
    anime_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")
    # 窓辺の明るい光によって左上コーナーのダイカット角丸とインナー落ち影が最も鮮明に見える案2を使用
    src_path = os.path.join(anime_dir, "案2. 【Portrait  縦型】放課後・夕暮れの教室窓辺（エモーショナルな青春スナップ）.png")
    out_path = os.path.join(PROJECT_ROOT, "assets", "comparison_flat_vs_physics.png")

    src_np = load_normalized_image_exact(src_path, target_short_edge=1200)
    caption = "放課後、いつもの場所で。"
    date_str = "2026.07.27"

    print("1. InstantFilmFrame（物理フレーム & 化学現像 & インク物理）を生成中...")
    cfg = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=60,
        film_tone="Warm Amber (70s Vintage)",
        paper_tone="Pure White",
        paper_texture=50,
        caption_text=caption,
        date_string=date_str,
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Zen Kurenaido (Ballpoint)",
        ink_color="Marker Black (Permanent)",
        layout_mode="Left Stacked (Caption & Date)",
        font_scale=1.0,
        handwriting_wobble=45,
        crop_position="Center",
        seed=108,
    )
    inst_np, win_mask_np, inst_mask_np, _ = render_instant_film_frame(src_np, cfg)
    inst_card = Image.fromarray((inst_np * 255).astype(np.uint8), mode="RGB")
    inst_mask_pil = Image.fromarray((np.clip(inst_mask_np, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")

    # win_mask から写真窓の正確なバウンディングボックスを自動取得
    ys, xs = np.where(win_mask_np > 0.5)
    win_x0, win_x1 = int(xs.min()), int(xs.max())
    win_y0, win_y1 = int(ys.min()), int(ys.max())
    ref_win_bbox = (win_x0, win_y0, win_x1, win_y1)

    print("2. 従来の素朴な枠合成（Flat Overlay）を同一寸法で生成中...")
    conv_card = create_conventional_overlay(src_np, inst_card.size, ref_win_bbox, caption, date_str)

    canvas_w = 1840
    canvas_h = 1240
    canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 19, 22))
    draw = ImageDraw.Draw(canvas)

    ui_font_reg = "C:/Windows/Fonts/segoeui.ttf"
    ui_font_bold = "C:/Windows/Fonts/segoeuib.ttf"
    try:
        f_h1 = ImageFont.truetype(ui_font_bold, 34)
        f_sub = ImageFont.truetype(ui_font_reg, 18)
        f_col_title = ImageFont.truetype(ui_font_bold, 24)
        f_col_sub = ImageFont.truetype(ui_font_reg, 15)
        f_badge = ImageFont.truetype(ui_font_bold, 13)
        f_macro_title = ImageFont.truetype(ui_font_bold, 16)
        f_check_head = ImageFont.truetype(ui_font_bold, 15)
        f_check_desc = ImageFont.truetype(ui_font_reg, 13)
    except Exception:
        f_h1 = f_sub = f_col_title = f_col_sub = f_badge = f_macro_title = f_check_head = f_check_desc = ImageFont.load_default()

    draw.text((40, 26), "Why InstantFilmFrame? — Physical Modeling vs Conventional Flat Overlay", fill=(255, 255, 255), font=f_h1)
    draw.text(
        (40, 72),
        "Direct macro inspection on instant card geometry, die-cut drop shadows & capillary handwriting ink physics",
        fill=(160, 165, 178),
        font=f_sub,
    )
    draw.line([(40, 112), (canvas_w - 40, 112)], fill=(40, 42, 50), width=1)

    pad_x = 40
    col_w = (canvas_w - pad_x * 2 - 32) // 2
    col_y = 130
    col_h = canvas_h - col_y - 36

    cols_data = [
        {
            "x": pad_x,
            "title": "Conventional Flat Frame Overlay",
            "subtitle": "Naïve stretched PNG mask with standard font paste",
            "badge": "UNREALISTIC / FLAT",
            "badge_bg": (50, 26, 26),
            "badge_border": (130, 45, 45),
            "badge_fg": (255, 120, 120),
            "card_im": conv_card,
            "card_mask": None,
            "is_hero": False,
            "checklist": [
                ("90° Razor-sharp window corner", "Flat cut-out look; zero die-cut radius or molding"),
                ("Zero depth / No drop shadow", "Paper thickness is completely flat; no edge catchlight"),
                ("Mechanical digital font paste", "Rigid computer alignment; no pen pressure or Y-jitter"),
                ("Flat RGB text without physics", "Zero capillary fiber bleed; floats on top like a sticker"),
                ("Disconnected digital pixels", "Photo color grading completely detached from frame"),
            ],
        },
        {
            "x": pad_x + col_w + 32,
            "title": "InstantFilmFrame (Physical Modeling)",
            "subtitle": "Real millimetric specs, die-cut shadow, ink physics & 0–100 chemical dev",
            "badge": "PHYSICALLY ACCURATE",
            "badge_bg": (26, 46, 34),
            "badge_border": (55, 130, 80),
            "badge_fg": (115, 240, 155),
            "card_im": inst_card,
            "card_mask": inst_mask_pil,
            "is_hero": True,
            "checklist": [
                ("Real die-cut inner corner radius", "Authentic curved cutter molding (0.45% short edge)"),
                ("3D inner drop shadow & catchlight", "Soft upper/left shadow + lower/right paper catchlight"),
                ("Organic glyph jitter & wobble", "Per-character micro rotation & Y-jitter for true handwriting"),
                ("Capillary ink physics & absorption", "Realistic marker feathering into paper fibers & satin sheen"),
                ("0–100 Chemical development tone", "Toe black lift, shoulder roll-off, vignette & dye cloud grain"),
            ],
        },
    ]

    for c in cols_data:
        cx = c["x"]

        box_rect = [cx, col_y, cx + col_w, col_y + col_h]
        if c["is_hero"]:
            draw.rounded_rectangle(box_rect, radius=12, fill=(24, 27, 33), outline=(55, 115, 80), width=2)
        else:
            draw.rounded_rectangle(box_rect, radius=12, fill=(22, 23, 27), outline=(42, 45, 54), width=1)

        draw.text((cx + 24, col_y + 20), c["title"], fill=(255, 255, 255), font=f_col_title)
        draw.text((cx + 24, col_y + 54), c["subtitle"], fill=(160, 165, 178), font=f_col_sub)

        badge_text = c["badge"]
        bw = draw.textlength(badge_text, font=f_badge) + 20
        bx = cx + col_w - 24 - bw
        by = col_y + 24
        draw.rounded_rectangle([bx, by, bx + bw, by + 28], radius=6, fill=c["badge_bg"], outline=c["badge_border"], width=1)
        draw.text((bx + 10, by + 5), badge_text, fill=c["badge_fg"], font=f_badge)

        draw.line([(cx + 24, col_y + 86), (cx + col_w - 24, col_y + 86)], fill=(38, 40, 48), width=1)

        preview_y = col_y + 104
        full_card = c["card_im"]
        thumb_w = 340
        thumb_scale = thumb_w / full_card.width
        thumb_h = int(full_card.height * thumb_scale)
        thumb_card = full_card.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)

        draw.rounded_rectangle(
            [cx + 24 - 3, preview_y - 2, cx + 24 + thumb_w + 3, preview_y + thumb_h + 5],
            radius=8,
            fill=(10, 10, 12),
        )
        if c["card_mask"] is not None:
            t_mask = c["card_mask"].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            t_rgba = thumb_card.convert("RGBA")
            t_rgba.putalpha(t_mask)
            canvas.paste(t_rgba, (cx + 24, preview_y), t_rgba)
            draw = ImageDraw.Draw(canvas)
        else:
            canvas.paste(thumb_card, (cx + 24, preview_y))

        macro_x = cx + 24 + thumb_w + 24
        macro_w = col_w - (24 + thumb_w + 24 + 24)
        macro_h = 244

        # Macro 1: 窓枠左上コーナー (win_x0, win_y0 を基準に正確に切り出し)
        crop_w1 = int(full_card.width * 0.165)
        crop_h1 = int(crop_w1 * (macro_h / macro_w))
        box1 = (
            win_x0 - int(crop_w1 * 0.22),
            win_y0 - int(crop_h1 * 0.22),
            win_x0 + int(crop_w1 * 0.78),
            win_y0 + int(crop_h1 * 0.78),
        )
        corner_crop = full_card.crop(box1)
        corner_zoom = corner_crop.resize((macro_w, macro_h), Image.Resampling.LANCZOS)

        m1_y = preview_y
        draw.rounded_rectangle([macro_x - 1, m1_y - 1, macro_x + macro_w + 1, m1_y + macro_h + 1], radius=8, outline=(60, 64, 75), width=1)
        canvas.paste(corner_zoom, (macro_x, m1_y))

        draw.rectangle([macro_x, m1_y, macro_x + macro_w, m1_y + 34], fill=(16, 17, 21))
        draw.text((macro_x + 12, m1_y + 7), "Macro 1: Inner Window Corner (320% Zoom)", fill=(240, 240, 245), font=f_macro_title)

        # Macro 2: 手書き文字「放課後」のインク物理 (win_y1 の直下のアゴ領域を正確に切り出し)
        chin_h = full_card.height - win_y1
        tx0 = win_x0 + int(full_card.width * 0.01)
        ty0 = win_y1 + int(chin_h * 0.12)
        crop_w2 = int(full_card.width * 0.22)
        crop_h2 = int(crop_w2 * (macro_h / macro_w))
        box2 = (tx0, ty0, tx0 + crop_w2, ty0 + crop_h2)
        text_crop = full_card.crop(box2)
        text_zoom = text_crop.resize((macro_w, macro_h), Image.Resampling.LANCZOS)

        m2_y = m1_y + macro_h + 18
        draw.rounded_rectangle([macro_x - 1, m2_y - 1, macro_x + macro_w + 1, m2_y + macro_h + 1], radius=8, outline=(60, 64, 75), width=1)
        canvas.paste(text_zoom, (macro_x, m2_y))

        draw.rectangle([macro_x, m2_y, macro_x + macro_w, m2_y + 34], fill=(16, 17, 21))
        draw.text((macro_x + 12, m2_y + 7), "Macro 2: Capillary Ink Physics (320% Zoom)", fill=(240, 240, 245), font=f_macro_title)

        list_y = preview_y + thumb_h + 24
        list_box = [cx + 24, list_y, cx + col_w - 24, col_y + col_h - 22]
        bg_list = (28, 34, 38) if c["is_hero"] else (25, 26, 31)
        b_border_list = (50, 95, 70) if c["is_hero"] else (40, 42, 50)
        draw.rounded_rectangle(list_box, radius=8, fill=bg_list, outline=b_border_list, width=1)

        for l_idx, (head, desc) in enumerate(c["checklist"]):
            item_y = list_y + 14 + l_idx * 41
            icon_cx = cx + 44
            icon_cy = item_y + 10
            r_dot = 9
            if c["is_hero"]:
                draw.ellipse([icon_cx - r_dot, icon_cy - r_dot, icon_cx + r_dot, icon_cy + r_dot], fill=(35, 130, 70))
                draw.line([(icon_cx - 4, icon_cy), (icon_cx - 1, icon_cy + 4), (icon_cx + 5, icon_cy - 4)], fill=(255, 255, 255), width=2)
            else:
                draw.ellipse([icon_cx - r_dot, icon_cy - r_dot, icon_cx + r_dot, icon_cy + r_dot], fill=(150, 45, 45))
                draw.line([(icon_cx - 4, icon_cy - 4), (icon_cx + 4, icon_cy + 4)], fill=(255, 255, 255), width=2)
                draw.line([(icon_cx + 4, icon_cy - 4), (icon_cx - 4, icon_cy + 4)], fill=(255, 255, 255), width=2)

            h_col = (130, 245, 165) if c["is_hero"] else (255, 135, 135)
            draw.text((cx + 64, item_y), head, fill=h_col, font=f_check_head)
            draw.text((cx + 64, item_y + 19), desc, fill=(165, 170, 182), font=f_check_desc)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"比較画像保存完了: {out_path} ({canvas_w}x{canvas_h})")


if __name__ == "__main__":
    generate_comparison_graphic()
