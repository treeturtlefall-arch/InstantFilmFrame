"""
generate_handwriting_wobble_steps.py
InstantFilmFrame の「0〜100 手書き文字揺らぎスライダー (handwriting_wobble)」の連続変化を
5段階（0%, 25%, 50%, 75%, 100%）で可視化する公式比較ストリップ生成スクリプト。
インスタント写真カード全体プレビューと、余白（アゴ）手書き文字の 260% マクロ拡大（ベースライン追従ガイド付き）を
同一カラム内に上下配置し、機械的なデジタル整列（0%）から自然な手書き（50%）、奔放なフリーハンド（100%）までの
1文字ごとの回転・Yジッター・手首ピボット円弧・ベースライン傾斜の推移を明快に実証します。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame


def load_normalized_image_exact(path, target_short_edge=1200):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    scale = target_short_edge / min(w, h)
    im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def draw_dashed_line(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, fill: tuple, dash_len=6, gap_len=4, width=1):
    """水平点線ガイドラインを描画"""
    curr_x = x0
    while curr_x < x1:
        next_x = min(curr_x + dash_len, x1)
        draw.line([(curr_x, y0), (next_x, y1)], fill=fill, width=width)
        curr_x += dash_len + gap_len


def generate_handwriting_wobble_strip(
    src_path,
    out_path,
    frame_format="Portrait (Vertical)",
    film_tone="Warm Amber (70s Vintage)",
    paper_tone="Pure White",
    paper_texture=35,
    caption="放課後、いつもの場所で。",
    date_str="17:45",
    handwriting_style="Diary Pen (Casual Notes)",
    font_choice="Zen Kurenaido (Ballpoint)",
    ink_color="Marker Black (Permanent)",
    layout_mode="Center Caption + Right Date",
    font_scale=1.05,
    seed=108,
):
    print(f"画像読み込み: {src_path}")
    src_np = load_normalized_image_exact(src_path, target_short_edge=1200)

    wobble_steps = [0, 25, 50, 75, 100]
    step_labels = [
        ("0%", "Mechanical Alignment", "0° Rotation / Rigid Horizontal Baseline"),
        ("25%", "Neat Penmanship", "Careful Hand / Subtle Baseline Modulation"),
        ("50%", "Natural Hand (Default)", "Wrist Pivot Arc / Per-Glyph Angle Jitter"),
        ("75%", "Casual Scribble", "Lively Incline / Organic Kinetic Flow"),
        ("100%", "Kinetic Freehand", "Maximum Tilt, Rotation & Rough Drift"),
    ]

    rendered_cards = []
    for w_val in wobble_steps:
        print(f"  レンダリング: handwriting_wobble = {w_val} ...")
        cfg = InstantFrameConfig(
            frame_format=frame_format,
            fit_mode="Crop to Window",
            emulation_strength=65,
            film_tone=film_tone,
            paper_tone=paper_tone,
            paper_texture=paper_texture,
            caption_text=caption,
            date_string=date_str,
            handwriting_style=handwriting_style,
            font_choice=font_choice,
            ink_color=ink_color,
            layout_mode=layout_mode,
            font_scale=font_scale,
            handwriting_wobble=w_val,
            crop_position="Center",
            seed=seed,
        )
        out_np, win_mask_np, card_mask_np, _ = render_instant_film_frame(src_np, cfg)
        pil_card = Image.fromarray((out_np * 255).astype(np.uint8), mode="RGB")
        mask_pil = Image.fromarray((np.clip(card_mask_np, 0.0, 1.0) * 255.0).astype(np.uint8), mode="L")
        rendered_cards.append((pil_card, mask_pil, win_mask_np))

    # レイアウト定数設計
    num_cards = len(wobble_steps)
    target_card_w = 440
    ref_card = rendered_cards[0][0]
    card_scale = target_card_w / ref_card.width
    target_card_h = int(ref_card.height * card_scale)

    padding_x = 32
    gap = 24
    header_h = 130
    badge_h = 68
    macro_h = 195
    footer_h = 80

    canvas_w = padding_x * 2 + num_cards * target_card_w + (num_cards - 1) * gap
    canvas_h = header_h + badge_h + target_card_h + 20 + macro_h + footer_h

    canvas = Image.new("RGB", (canvas_w, canvas_h), (20, 21, 24))
    draw = ImageDraw.Draw(canvas)

    ui_font_reg = "C:/Windows/Fonts/segoeui.ttf"
    ui_font_bold = "C:/Windows/Fonts/segoeuib.ttf"
    try:
        f_title = ImageFont.truetype(ui_font_bold, 32)
        f_sub = ImageFont.truetype(ui_font_reg, 18)
        f_badge_pct = ImageFont.truetype(ui_font_bold, 20)
        f_badge_sub = ImageFont.truetype(ui_font_reg, 14)
        f_macro_tag = ImageFont.truetype(ui_font_bold, 12)
        f_macro_sub = ImageFont.truetype(ui_font_reg, 11)
        f_footer = ImageFont.truetype(ui_font_reg, 16)
    except Exception:
        f_title = f_sub = f_badge_pct = f_badge_sub = f_macro_tag = f_macro_sub = f_footer = ImageFont.load_default()

    # ヘッダー描画
    title_text = "0–100 Organic Handwriting Wobble Pipeline (handwriting_wobble)"
    sub_text = "From rigid digital alignment (0) to wrist pivot arcs, per-glyph rotation, and expressive kinetic notes (100)"
    draw.text((padding_x, 26), title_text, fill=(255, 255, 255), font=f_title)
    draw.text((padding_x, 72), sub_text, fill=(160, 165, 178), font=f_sub)
    draw.line([(padding_x, 114), (canvas_w - padding_x, 114)], fill=(42, 45, 52), width=1)

    for idx, ((card, c_mask, win_mask_np), (pct, label_main, label_desc)) in enumerate(zip(rendered_cards, step_labels)):
        cx = padding_x + idx * (target_card_w + gap)
        badge_y = header_h + 10
        card_y = badge_y + badge_h

        # バッジ領域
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
            b_bg = (52, 34, 46)
            b_border = (145, 75, 120)
            b_accent = (255, 155, 215)
        else:
            b_bg = (28, 30, 36)
            b_border = (50, 54, 64)
            b_accent = (215, 220, 230)

        draw.rounded_rectangle(badge_rect, radius=8, fill=b_bg, outline=b_border, width=1)
        draw.text((cx + 16, badge_y + 7), f"Wobble: {pct}", fill=b_accent, font=f_badge_pct)
        draw.text((cx + 16, badge_y + 31), f"{label_main} — {label_desc}", fill=(185, 190, 200), font=f_badge_sub)

        # 1. 全体カード（縮小＋角丸マスク＋ドロップシャドウ）
        thumb = card.resize((target_card_w, target_card_h), Image.Resampling.LANCZOS)
        thumb_mask = c_mask.resize((target_card_w, target_card_h), Image.Resampling.LANCZOS)
        shadow_rect = [cx - 4, card_y - 2, cx + target_card_w + 4, card_y + target_card_h + 6]
        draw.rounded_rectangle(shadow_rect, radius=10, fill=(10, 10, 12))

        thumb_rgba = thumb.convert("RGBA")
        thumb_rgba.putalpha(thumb_mask)
        canvas.paste(thumb_rgba, (cx, card_y), thumb_rgba)
        draw = ImageDraw.Draw(canvas)

        # 2. 余白（アゴ）手書き文字のマクロ拡大（260% Zoom）
        ys, xs = np.where(win_mask_np > 0.5)
        win_y1 = int(ys.max())
        chin_top = win_y1 + 14
        chin_crop = card.crop((int(card.width * 0.05), chin_top, int(card.width * 0.95), card.height - 14))
        macro_crop_zoom = chin_crop.resize((target_card_w, macro_h), Image.Resampling.LANCZOS)

        macro_y = card_y + target_card_h + 18
        draw.rounded_rectangle(
            [cx - 1, macro_y - 1, cx + target_card_w + 1, macro_y + macro_h + 1],
            radius=8,
            outline=(50, 54, 68),
            width=1,
        )
        canvas.paste(macro_crop_zoom, (cx, macro_y))
        draw = ImageDraw.Draw(canvas)

        # マクロ枠内に薄いシアンの基準点線ガイド（スタジオベースライン）を描画
        # キャプション文字の基準線位置（macro_hの約43%）
        guide_y = macro_y + int(macro_h * 0.44)
        draw_dashed_line(draw, cx + 12, guide_y, cx + target_card_w - 12, guide_y, fill=(75, 160, 230), dash_len=5, gap_len=5, width=1)

        # マクロタグバー（上部）
        draw.rectangle([cx, macro_y, cx + target_card_w, macro_y + 26], fill=(16, 18, 24, 235))
        draw.text((cx + 10, macro_y + 5), f"MARGIN ZOOM ({pct})", fill=b_accent, font=f_macro_tag)
        draw.text((cx + 155, macro_y + 6), "— Cyan Dashed Line: Rigid Baseline Guide", fill=(145, 155, 172), font=f_macro_sub)

    # フッター解説バー
    footer_y = canvas_h - footer_h + 18
    footer_rect = [padding_x, footer_y, canvas_w - padding_x, footer_y + 44]
    draw.rounded_rectangle(footer_rect, radius=8, fill=(28, 30, 36), outline=(46, 50, 60), width=1)

    draw.text(
        (padding_x + 22, footer_y + 11),
        "Wobble 0: Absolute digital alignment (0° rotation, zero Y-jitter)   |   Wobble 50: Recommended natural handwriting with organic wrist pivot   |   Wobble 100: Maximum character rotation, incline & expressive freehand flow",
        fill=(175, 182, 195),
        font=f_footer,
    )

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=95)
    print(f"手書きゆらぎストリップ保存完了: {out_path} ({canvas_w}x{canvas_h})")


if __name__ == "__main__":
    anime_dir = os.path.join(PROJECT_ROOT, "candidate-photo", "anime")
    src_classroom = os.path.join(anime_dir, "案2. 【Portrait  縦型】放課後・夕暮れの教室窓辺（エモーショナルな青春スナップ）.png")

    out_file = os.path.join(PROJECT_ROOT, "assets", "handwriting_wobble_steps.png")
    generate_handwriting_wobble_strip(
        src_path=src_classroom,
        out_path=out_file,
        frame_format="Portrait (Vertical)",
        film_tone="Warm Amber (70s Vintage)",
        paper_tone="Pure White",
        paper_texture=35,
        caption="放課後、いつもの場所で。",
        date_str="17:45",
        handwriting_style="Diary Pen (Casual Notes)",
        font_choice="Zen Kurenaido (Ballpoint)",
        ink_color="Marker Black (Permanent)",
        layout_mode="Center Caption + Right Date",
        font_scale=1.05,
        seed=108,
    )
