"""
generate_showcase_gallery.py
InstantFilmFrame の魅力を最大限にアピールするための代表作例6選を生成するスクリプト。
ユーザーの指定した ComfyUI output (2026-07-27, 2026-07-02) の高品質画像を使用します。
"""
import os
import sys
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# プロジェクトルートをパスに追加
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import (
    InstantFrameConfig,
    FRAME_SPECS,
    FILM_TONES,
    PAPER_TONES,
    INK_COLORS,
    HANDWRITING_FONTS,
    FONTS_DIR,
)
from instant_frame import render_instant_film_frame


def load_normalized_image(path, max_dim=1800):
    """画像を [0.0, 1.0] float32 RGB として読み込む。大きすぎる場合は max_dim にリサイズ。"""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Source image not found: {path}")
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.float32) / 255.0


def create_gallery():
    out_dir = os.path.join(PROJECT_ROOT, "assets", "showcase_gallery")
    os.makedirs(out_dir, exist_ok=True)

    # ソース画像定義
    src_dir_27 = r"C:\Users\coffe\Documents\ComfyUI\output\2026-07-27"
    src_dir_02 = r"C:\Users\coffe\Documents\ComfyUI\output\2026-07-02"

    showcases = [
        {
            "id": "01_haru_onigiri_pop",
            "title": "01: 少女 × ビーチおにぎりチェキ (Portrait)",
            "desc": "Modern Clear × Pure White × ポスカピンク × 瀬戸フォント",
            "src": os.path.join(src_dir_27, "2026-07-27-033506_JANKUTrainedChenkinNoobai_v777_138974129217658.png"),
            "config": InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                emulation_strength=60,
                film_tone="Modern Clear (instax風ハイキー)",
                paper_tone="Pure White",
                paper_texture=40,
                caption_text="海でおにぎり最強説！",
                date_string="'26 07.27",
                handwriting_style="Heisei Pop (チェキ・ポスカ丸文字)",
                font_choice="瀬戸フォント (親しみ丸文字)",
                ink_color="Posca Pink (アイドルピンク)",
                layout_mode="Center Caption + Right Date",
                font_scale=1.05,
                handwriting_wobble=55,
                crop_position="Center",
                crop_zoom=1.0,
                seed=42,
            ),
        },
        {
            "id": "02_haru_morning_diary",
            "title": "02: 少女 × 室内自然光ポートレート (Portrait)",
            "desc": "Modern Clear × Pure White × 油性マッキー黒 × Zen Kurenaido",
            "src": os.path.join(src_dir_27, "2026-07-27-031539_JANKUTrainedChenkinNoobai_v777_637917221586104.png"),
            "config": InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                emulation_strength=55,
                film_tone="Modern Clear (instax風ハイキー)",
                paper_tone="Pure White",
                paper_texture=45,
                caption_text="やわらかな朝の光。",
                date_string="2026.07.27",
                handwriting_style="Diary Pen (日常メモ・大人の走り書き)",
                font_choice="Zen Kurenaido (上品日常ペン)",
                ink_color="Marker Black (油性マッキー黒)",
                layout_mode="Left Stacked (Caption & Date)",
                font_scale=1.0,
                handwriting_wobble=45,
                crop_position="Center",
                crop_zoom=1.0,
                seed=108,
            ),
        },
        {
            "id": "03_eleanor_car_70s",
            "title": "03: 女性 × クラシックカー海辺 (Square 1:1)",
            "desc": "70s Warm Vintage × Warm Ivory × 油性マッキー黒 × RocknRoll One",
            "src": os.path.join(src_dir_02, "2026-07-02-130344_JANKUTrainedNoobaiRouwei_v69_383059654048468.png"),
            "config": InstantFrameConfig(
                frame_format="Square (Polaroid)",
                fit_mode="Crop to Window",
                emulation_strength=75,
                film_tone="70s Warm Vintage (SX-70風濃厚暖色)",
                paper_tone="Warm Ivory",
                paper_texture=55,
                caption_text="Summer road trip with '72 sedan.",
                date_string="'72 07 02",
                handwriting_style="Traveler Marker (太マーカー・油性マジック)",
                font_choice="RocknRoll One (極太マーカーPOP)",
                ink_color="Marker Black (油性マッキー黒)",
                layout_mode="Center Caption + Right Date",
                font_scale=1.0,
                handwriting_wobble=50,
                crop_position="Center",
                crop_zoom=1.0,
                seed=77,
            ),
        },
        {
            "id": "04_eleanor_bar_noir",
            "title": "04: 女性 × 深夜のバー (Square 1:1)",
            "desc": "Cinematic Noir × Matte Black × メタリック銀ペン × しねきゃぷしょん",
            "src": os.path.join(src_dir_02, "2026-07-02-123907_JANKUTrainedNoobaiRouwei_v69_296745157019801.png"),
            "config": InstantFrameConfig(
                frame_format="Square (Polaroid)",
                fit_mode="Crop to Window",
                emulation_strength=80,
                film_tone="Cinematic Noir (クール退色シネマ)",
                paper_tone="Matte Black",
                paper_texture=50,
                caption_text="At the corner of the bar, midnight.",
                date_string="'98 07 02",
                handwriting_style="Cinema Monologue (繊細独白・英字スクリプト)",
                font_choice="しねきゃぷしょん (映画字幕)",
                ink_color="Metallic Silver (シルバーラメ)",
                layout_mode="Center Caption + Right Date",
                font_scale=1.0,
                handwriting_wobble=40,
                crop_position="Center",
                crop_zoom=1.0,
                seed=333,
            ),
        },
        {
            "id": "05_eleanor_resort_wide",
            "title": "05: 女性 × ラウンジソファ (Landscape 16:10)",
            "desc": "90s Cool Snap × Pure White × マッキー青 × 適当ポエム",
            "src": r"C:\Users\coffe\Documents\ComfyUI\output\2026\Eleanor\02\2026-02-05-024050__154122334750949.png",
            "config": InstantFrameConfig(
                frame_format="Landscape (Wide)",
                fit_mode="Crop to Window",
                emulation_strength=65,
                film_tone="90s Cool Snap (600風青緑スナップ)",
                paper_tone="Pure White",
                paper_texture=45,
                caption_text="静かな午後のラウンジにて。",
                date_string="'98 02 05",
                handwriting_style="Diary Pen (日常メモ・大人の走り書き)",
                font_choice="適当ポエム (無造作日常メモ)",
                ink_color="Marker Blue (油性マッキー青)",
                layout_mode="Center Caption + Right Date",
                font_scale=1.0,
                handwriting_wobble=50,
                crop_position="Center",
                crop_zoom=1.0,
                seed=555,
            ),
        },
        {
            "id": "06_haru_sunset_sepia",
            "title": "06: 少女 × 真夏のビーチ (Portrait)",
            "desc": "Archival Sepia × Aged Vintage × スタンプ紺 × Klee One",
            "src": os.path.join(src_dir_27, "2026-07-27-032557_JANKUTrainedChenkinNoobai_v777_569751194812039.png"),
            "config": InstantFrameConfig(
                frame_format="Portrait (Vertical)",
                fit_mode="Crop to Window",
                emulation_strength=70,
                film_tone="Archival Sepia (几帳面な記録・セピア)",
                paper_tone="Aged Vintage",
                paper_texture=65,
                caption_text="真夏の正午、眩しい日差しの中で。",
                date_string="1985.08.03",
                handwriting_style="Archivist Note (万年筆・記録・古文書)",
                font_choice="Klee One (几帳面教科書)",
                ink_color="Stamp Navy (記録スタンプ紺)",
                layout_mode="Left Stacked (Caption & Date)",
                font_scale=1.0,
                handwriting_wobble=35,
                crop_position="Center",
                crop_zoom=1.0,
                seed=999,
            ),
        },
    ]

    rendered_images = []
    print("=" * 60)
    print("InstantFilmFrame - 代表作例6選レンダリング開始")
    print("=" * 60)

    for item in showcases:
        t0 = time.time()
        print(f"レンダリング中: {item['title']} ...")
        src_np = load_normalized_image(item["src"], max_dim=1600)
        out_np, w_mask, c_mask, resolved = render_instant_film_frame(src_np, item["config"])

        # PIL画像へ変換して保存
        out_pil = Image.fromarray((out_np * 255).astype(np.uint8), mode="RGB")
        out_path = os.path.join(out_dir, f"{item['id']}.png")
        out_pil.save(out_path, quality=95)
        dt = time.time() - t0
        print(f"  -> 保存完了: {out_path} ({out_pil.size[0]}x{out_pil.size[1]}, {dt:.2f}s)")
        rendered_images.append((item, out_pil))

    # 一覧コンタクトシート（3列 × 2行）を生成
    print("\n一覧コンタクトシートを生成中...")
    create_overview_grid(rendered_images, os.path.join(out_dir, "overview_grid.jpg"))
    print("全行程完了！")


def create_overview_grid(rendered_items, out_path):
    """作例6選を 3列 × 2行 の見やすいグリッド画像にまとめる"""
    cols = 3
    rows = 2
    cell_w = 640
    cell_h = 920
    header_h = 100
    footer_h = 40
    padding = 24

    grid_w = cols * cell_w + (cols + 1) * padding
    grid_h = rows * cell_h + (rows + 1) * padding + header_h

    grid_im = Image.new("RGB", (grid_w, grid_h), (24, 25, 28))
    draw = ImageDraw.Draw(grid_im)

    # フォント取得
    try:
        font_title = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 38)
        font_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 22)
        font_card_title = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 20)
        font_card_desc = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 16)
    except Exception:
        font_title = font_sub = font_card_title = font_card_desc = ImageFont.load_default()

    # ヘッダー描画
    draw.text((padding, 24), "InstantFilmFrame - Showcase Gallery (作例6選)", fill=(240, 240, 245), font=font_title)
    draw.text(
        (padding, 68),
        "3大構図（チェキmini・ポラロイド600・WIDE）× 0-100化学現像トーン × 手書きタイポグラフィ",
        fill=(160, 165, 175),
        font=font_sub,
    )

    for idx, (item, pil_img) in enumerate(rendered_items):
        c = idx % cols
        r = idx // cols
        cx = padding + c * (cell_w + padding)
        cy = header_h + padding + r * (cell_h + padding)

        # セル背景（カードスロット）
        draw.rounded_rectangle([cx, cy, cx + cell_w, cy + cell_h], radius=12, fill=(34, 36, 40), outline=(50, 52, 58), width=1)

        # タイトルと説明文
        draw.text((cx + 18, cy + 14), item["title"], fill=(230, 230, 235), font=font_card_title)
        draw.text((cx + 18, cy + 42), item["desc"], fill=(140, 145, 155), font=font_card_desc)

        # 画像をリサイズしてセル内に配置
        avail_w = cell_w - 36
        avail_h = cell_h - 80
        thumb = pil_img.copy()
        thumb.thumbnail((avail_w, avail_h), Image.Resampling.LANCZOS)

        img_x = cx + (cell_w - thumb.width) // 2
        img_y = cy + 74 + (avail_h - thumb.height) // 2

        # わずかなドロップシャドウ
        shadow_rect = [img_x - 4, img_y - 4, img_x + thumb.width + 4, img_y + thumb.height + 4]
        draw.rounded_rectangle(shadow_rect, radius=6, fill=(15, 15, 18))

        grid_im.paste(thumb, (img_x, img_y))

    grid_im.save(out_path, quality=90)
    print(f"グリッドプレビュー保存: {out_path} ({grid_w}x{grid_h})")


if __name__ == "__main__":
    create_gallery()
