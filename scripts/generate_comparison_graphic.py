"""
generate_comparison_graphic.py
「従来の素朴な枠合成」 vs 「InstantFilmFrame」の決定的なクオリティ差を
マクロ拡大（窓枠ダイカット・落ち影、インク物理・手書きゆらぎ）で実証する比較画像生成スクリプト。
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


def create_conventional_overlay(src_np, caption_text, date_text):
    """
    従来の素朴な枠合成（一般的なComfyUIワークフローや単純な枠画像オーバーレイ）を再現:
    1. 元画像ピクセルをそのまま（化学現像・色調補正ゼロ）
    2. 白ベタ塗りの長方形枠（落ち影・ハイライト・ダイカット角丸・紙テクスチャなし）
    3. 完全なピン角（直角90度）の写真窓
    4. 標準フォントによる単色RGBベタ塗り文字（ゆらぎ・滲み・かすれゼロ）
    """
    # InstantFilmFrame と完全に同じキャンバス解像度 (1344 x 2136) で生成
    card_w, card_h = 1344, 2136
    win_x, win_y = 102, 148
    win_w = 1344 - 102 * 2  # 1140
    # 写真窓の高さ (チェキ mini 比率 46x62mm -> 1140 * 62 / 46 ≈ 1536)
    win_h = 1536

    h_src, w_src, _ = src_np.shape
    scale = max(win_w / w_src, win_h / h_src)
    nw, nh = int(w_src * scale), int(h_src * scale)
    im_src = Image.fromarray((src_np * 255).astype(np.uint8)).resize((nw, nh), Image.Resampling.LANCZOS)
    crop_x = (nw - win_w) // 2
    crop_y = (nh - win_h) // 2
    photo_crop = im_src.crop((crop_x, crop_y, crop_x + win_w, crop_y + win_h))

    # 純白ベタ枠 (落ち影・角丸なし)
    card = Image.new("RGB", (card_w, card_h), (255, 255, 255))
    card.paste(photo_crop, (win_x, win_y))

    # 機械的なデジタルフォント配置
    draw = ImageDraw.Draw(card)
    try:
        font_c = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 64)
        font_d = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 44)
    except Exception:
        font_c = font_d = ImageFont.load_default()

    # 左揃えで機械的に描画 (インク滲み・ゆらぎ・紙エンボスなし)
    text_x = win_x + 30
    text_y1 = win_y + win_h + 65
    text_y2 = text_y1 + 80
    draw.text((text_x, text_y1), caption_text, fill=(20, 20, 20), font=font_c)
    draw.text((text_x, text_y2), date_text, fill=(40, 40, 40), font=font_d)

    return card, (win_x, win_y), (text_x, text_y1)


def generate_comparison_graphic():
    src_path = r"C:\Users\coffe\Documents\ComfyUI\output\2026-07-27\2026-07-27-031539_JANKUTrainedChenkinNoobai_v777_637917221586104.png"
    out_path = os.path.join(PROJECT_ROOT, "assets", "comparison_flat_vs_physics.png")

    src_np = load_normalized_image(src_path, max_dim=1600)
    caption = "やわらかな朝の光。"
    date_str = "2026.07.27"

    print("1. 従来の素朴な枠合成（Flat Overlay）を生成中...")
    conv_card, conv_win_pt, conv_text_pt = create_conventional_overlay(src_np, caption, date_str)

    print("2. InstantFilmFrame（物理フレーム & 化学現像 & インク物理）を生成中...")
    cfg = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=55,
        film_tone="Modern Clear (instax風ハイキー)",
        paper_tone="Pure White",
        paper_texture=50,
        caption_text=caption,
        date_string=date_str,
        handwriting_style="Diary Pen (日常メモ・大人の走り書き)",
        font_choice="Zen Kurenaido (上品日常ペン)",
        ink_color="Marker Black (油性マッキー黒)",
        layout_mode="Left Stacked (Caption & Date)",
        font_scale=1.0,
        handwriting_wobble=45,
        crop_position="Center",
        crop_zoom=1.0,
        seed=108,
    )
    inst_np, _, _, _ = render_instant_film_frame(src_np, cfg)
    inst_card = Image.fromarray((inst_np * 255).astype(np.uint8), mode="RGB")

    # =========================================================================
    # 比較キャンバス構築 (1840 x 1220)
    # =========================================================================
    canvas_w = 1840
    canvas_h = 1240
    canvas = Image.new("RGB", (canvas_w, canvas_h), (18, 19, 22))
    draw = ImageDraw.Draw(canvas)

    # フォント準備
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

    # ヘッダー描画
    draw.text((40, 26), "Why InstantFilmFrame? — Physical Modeling vs Conventional Flat Overlay", fill=(255, 255, 255), font=f_h1)
    draw.text(
        (40, 72),
        "Direct macro inspection on instant card geometry, die-cut drop shadows & capillary handwriting ink physics",
        fill=(160, 165, 178),
        font=f_sub,
    )
    draw.line([(40, 112), (canvas_w - 40, 112)], fill=(40, 42, 50), width=1)

    # 左右の2大カラム
    pad_x = 40
    col_w = (canvas_w - pad_x * 2 - 32) // 2  # ≈ 864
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
        card_w_box = col_w

        # カラム背景ボックス
        box_rect = [cx, col_y, cx + col_w, col_y + col_h]
        if c["is_hero"]:
            draw.rounded_rectangle(box_rect, radius=12, fill=(24, 27, 33), outline=(55, 115, 80), width=2)
        else:
            draw.rounded_rectangle(box_rect, radius=12, fill=(22, 23, 27), outline=(42, 45, 54), width=1)

        # カラムヘッダー
        draw.text((cx + 24, col_y + 20), c["title"], fill=(255, 255, 255), font=f_col_title)
        draw.text((cx + 24, col_y + 54), c["subtitle"], fill=(160, 165, 178), font=f_col_sub)

        # バッジ描画 (右上)
        badge_text = c["badge"]
        bw = draw.textlength(badge_text, font=f_badge) + 20
        bx = cx + col_w - 24 - bw
        by = col_y + 24
        draw.rounded_rectangle([bx, by, bx + bw, by + 28], radius=6, fill=c["badge_bg"], outline=c["badge_border"], width=1)
        draw.text((bx + 10, by + 5), badge_text, fill=c["badge_fg"], font=f_badge)

        # 区切り線
        draw.line([(cx + 24, col_y + 86), (cx + col_w - 24, col_y + 86)], fill=(38, 40, 48), width=1)

        # ---------------------------------------------------------------------
        # 左側: 全体カードプレビュー (幅 340px)
        # ---------------------------------------------------------------------
        preview_y = col_y + 104
        full_card = c["card_im"]
        thumb_w = 340
        thumb_scale = thumb_w / full_card.width
        thumb_h = int(full_card.height * thumb_scale)
        thumb_card = full_card.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)

        # ドロップシャドウ付きで配置
        draw.rounded_rectangle(
            [cx + 24 - 3, preview_y - 2, cx + 24 + thumb_w + 3, preview_y + thumb_h + 5],
            radius=8,
            fill=(10, 10, 12),
        )
        canvas.paste(thumb_card, (cx + 24, preview_y))

        # ---------------------------------------------------------------------
        # 右側: 2つのマクロズーム領域 (幅 450px)
        # ---------------------------------------------------------------------
        macro_x = cx + 24 + thumb_w + 24
        macro_w = col_w - (24 + thumb_w + 24 + 24)  # ≈ 450px
        macro_h = 244

        # Macro 1: 窓枠左上コーナー (ダイカット角丸 & 落ち影)
        # 左上角は正確に x=102, y=148
        cx1, cy1 = 102, 148
        # 中心から少し右下に寄せてコーナーを美しく見せる
        box1 = (cx1 - 45, cy1 - 45, cx1 + 175, cy1 + 135)
        corner_crop = full_card.crop(box1)
        corner_zoom = corner_crop.resize((macro_w, macro_h), Image.Resampling.LANCZOS)

        m1_y = preview_y
        draw.rounded_rectangle([macro_x - 1, m1_y - 1, macro_x + macro_w + 1, m1_y + macro_h + 1], radius=8, outline=(60, 64, 75), width=1)
        canvas.paste(corner_zoom, (macro_x, m1_y))

        # Macro 1 ヘッダーバー
        draw.rectangle([macro_x, m1_y, macro_x + macro_w, m1_y + 34], fill=(16, 17, 21))
        draw.text((macro_x + 12, m1_y + 7), "Macro 1: Inner Window Corner (320% Zoom)", fill=(240, 240, 245), font=f_macro_title)

        # Macro 2: 手書き文字「やわら」のインク物理
        # 文字「やわら」の位置: x≈135, y≈1785
        cx2, cy2 = 135, 1785
        box2 = (cx2 - 20, cy2 - 20, cx2 + 250, cy2 + 130)
        text_crop = full_card.crop(box2)
        text_zoom = text_crop.resize((macro_w, macro_h), Image.Resampling.LANCZOS)

        m2_y = m1_y + macro_h + 18
        draw.rounded_rectangle([macro_x - 1, m2_y - 1, macro_x + macro_w + 1, m2_y + macro_h + 1], radius=8, outline=(60, 64, 75), width=1)
        canvas.paste(text_zoom, (macro_x, m2_y))

        # Macro 2 ヘッダーバー
        draw.rectangle([macro_x, m2_y, macro_x + macro_w, m2_y + 34], fill=(16, 17, 21))
        draw.text((macro_x + 12, m2_y + 7), "Macro 2: Capillary Ink Physics (320% Zoom)", fill=(240, 240, 245), font=f_macro_title)

        # ---------------------------------------------------------------------
        # 下部: チェックリスト比較 (5項目)
        # ---------------------------------------------------------------------
        list_y = preview_y + thumb_h + 24
        list_box = [cx + 24, list_y, cx + col_w - 24, col_y + col_h - 22]
        bg_list = (28, 34, 38) if c["is_hero"] else (25, 26, 31)
        b_border_list = (50, 95, 70) if c["is_hero"] else (40, 42, 50)
        draw.rounded_rectangle(list_box, radius=8, fill=bg_list, outline=b_border_list, width=1)

        for l_idx, (head, desc) in enumerate(c["checklist"]):
            item_y = list_y + 14 + l_idx * 41

            # アイコン丸バッジを直接描画 (文字化け完全防止)
            icon_cx = cx + 44
            icon_cy = item_y + 10
            r_dot = 9
            if c["is_hero"]:
                draw.ellipse([icon_cx - r_dot, icon_cy - r_dot, icon_cx + r_dot, icon_cy + r_dot], fill=(35, 130, 70))
                # チェックマーク ✓ を描画
                draw.line([(icon_cx - 4, icon_cy), (icon_cx - 1, icon_cy + 4), (icon_cx + 5, icon_cy - 4)], fill=(255, 255, 255), width=2)
            else:
                draw.ellipse([icon_cx - r_dot, icon_cy - r_dot, icon_cx + r_dot, icon_cy + r_dot], fill=(150, 45, 45))
                # バツ印 ✕ を描画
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
