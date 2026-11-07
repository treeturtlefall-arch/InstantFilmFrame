"""
test_font_variations_case03.py
Case 03 (純喫茶メロンソーダ / クラシックダイナー) のフォントバリエーションをテスト生成します。
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from instant_config import InstantFrameConfig, FONTS_DIR
from instant_frame import render_instant_film_frame

def load_image_normalized(path: str) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    return np.array(im, dtype=np.float32) / 255.0

ANIME_SRC = os.path.join(PROJECT_ROOT, "candidate-photo", "anime", "案3. 【Square  正方形】純喫茶のメロンクリームソーダ（レトロアメリカン・ノスタルジー）.png")
REAL_SRC = os.path.join(PROJECT_ROOT, "candidate-photo", "real", "3. 【Square  正方形】クラシックダイナーの赤いソファ席（レトロアメリカン）.png")

OUT_DIR = os.path.join(PROJECT_ROOT, "candidate-photo", "rendered", "font_test_case03")
os.makedirs(OUT_DIR, exist_ok=True)

# アニメ版テスト候補
ANIME_FONTS = [
    {
        "id": "anime_A_hachimarupop",
        "name": "Hachi Maru Pop (Retro Pop)",
        "label": "候補A: Hachi Maru Pop (80s昭和丸文字・純喫茶レトロ)",
        "font": "Hachi Maru Pop (Retro Pop)",
        "scale": 1.05,
        "wobble": 45,
    },
    {
        "id": "anime_B_makapop",
        "name": "851 MakaPop (Thick Marker)",
        "label": "候補B: 851 MakaPop (昭和喫茶POP・太マジック)",
        "font": "851 MakaPop (Thick Marker)",
        "scale": 0.98,
        "wobble": 45,
    },
    {
        "id": "anime_C_yuseimagic",
        "name": "Yusei Magic (Permanent Marker)",
        "label": "候補C: Yusei Magic (油性マジック・温かみ手書き)",
        "font": "Yusei Magic (Permanent Marker)",
        "scale": 1.0,
        "wobble": 45,
    },
    {
        "id": "anime_D_tekitou_bold",
        "name": "Tekitou Poem Bold (Sign Pen)",
        "label": "候補D: Tekitou Poem Bold (サインペン・手帳日記)",
        "font": "Tekitou Poem Bold (Sign Pen)",
        "scale": 1.02,
        "wobble": 45,
    },
    {
        "id": "anime_E_cinecaption",
        "name": "Cinecaption (Cinema Subtitle)",
        "label": "候補E: Cinecaption (昭和レトロシネマ字幕調)",
        "font": "Cinecaption (Cinema Subtitle)",
        "scale": 1.02,
        "wobble": 35,
    },
    {
        "id": "anime_ref_rocknroll",
        "name": "RocknRoll One (Geometric Pop)",
        "label": "現在案 (参考): RocknRoll One (幾何学ポップ)",
        "font": "RocknRoll One (Geometric Pop)",
        "scale": 1.0,
        "wobble": 45,
    },
]

# リアル版テスト候補
REAL_FONTS = [
    {
        "id": "real_1_caveat",
        "name": "Caveat Brush (Casual Brush)",
        "label": "候補1: Caveat Brush (アメリカン・ダイナー手書きブラシ)",
        "font": "Caveat Brush (Casual Brush)",
        "scale": 1.15,
        "wobble": 40,
    },
    {
        "id": "real_2_slackside",
        "name": "Slackside One (Relaxed Felt)",
        "label": "候補2: Slackside One (70sアメリカン・ラフサインペン)",
        "font": "Slackside One (Relaxed Felt)",
        "scale": 1.15,
        "wobble": 45,
    },
    {
        "id": "real_3_pinyon",
        "name": "Pinyon Script (Calligraphy)",
        "label": "候補3: Pinyon Script (ヴィンテージ・エレガント筆記体)",
        "font": "Pinyon Script (Calligraphy)",
        "scale": 1.25,
        "wobble": 30,
    },
    {
        "id": "real_4_yuseimagic",
        "name": "Yusei Magic (Permanent Marker)",
        "label": "候補4: Yusei Magic (太字油性ペン・手書き)",
        "font": "Yusei Magic (Permanent Marker)",
        "scale": 1.0,
        "wobble": 45,
    },
    {
        "id": "real_5_cinecaption",
        "name": "Cinecaption (Cinema Subtitle)",
        "label": "候補5: Cinecaption (70sロードムービー字幕調)",
        "font": "Cinecaption (Cinema Subtitle)",
        "scale": 1.02,
        "wobble": 35,
    },
    {
        "id": "real_ref_rocknroll",
        "name": "RocknRoll One (Geometric Pop)",
        "label": "現在案 (参考): RocknRoll One (幾何学ポップ)",
        "font": "RocknRoll One (Geometric Pop)",
        "scale": 1.0,
        "wobble": 45,
    },
]

def main():
    print("Testing Case 03 Font Variations...")

    arr_anime = load_image_normalized(ANIME_SRC)
    arr_real = load_image_normalized(REAL_SRC)

    # 1. アニメ版レンダリング
    anime_results = []
    for item in ANIME_FONTS:
        cfg = InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Vivid Pop (Summer Punch)",
            paper_tone="Warm Ivory",
            paper_texture=45,
            caption_text="お気に入りの純喫茶にて☆",
            date_string="'83 07 14",
            handwriting_style="All Fonts (Direct Access)",
            font_choice=item["font"],
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=item["scale"],
            handwriting_wobble=item["wobble"],
            seed=77,
        )
        res, _, _, txt = render_instant_film_frame(arr_anime, cfg)
        out_pil = Image.fromarray((np.clip(res, 0.0, 1.0) * 255.0).astype(np.uint8))
        out_path = os.path.join(OUT_DIR, f"{item['id']}.png")
        out_pil.save(out_path)
        anime_results.append({
            "meta": item,
            "pil": out_pil,
            "path": out_path,
        })
        print(f"  [Anime] Saved {item['id']}: {item['name']}")

    # 2. リアル版レンダリング
    real_results = []
    for item in REAL_FONTS:
        cfg = InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            crop_position="Center",
            emulation_strength=65,
            film_tone="Warm Amber (70s Vintage)",
            paper_tone="Warm Ivory",
            paper_texture=45,
            caption_text="Classic Diner on Route 66",
            date_string="'75 06 20",
            handwriting_style="All Fonts (Direct Access)",
            font_choice=item["font"],
            ink_color="Marker Black (Permanent)",
            layout_mode="Center Caption + Right Date",
            font_scale=item["scale"],
            handwriting_wobble=item["wobble"],
            seed=77,
        )
        res, _, _, txt = render_instant_film_frame(arr_real, cfg)
        out_pil = Image.fromarray((np.clip(res, 0.0, 1.0) * 255.0).astype(np.uint8))
        out_path = os.path.join(OUT_DIR, f"{item['id']}.png")
        out_pil.save(out_path)
        real_results.append({
            "meta": item,
            "pil": out_pil,
            "path": out_path,
        })
        print(f"  [Real] Saved {item['id']}: {item['name']}")

    # 3. 比較シートの作成
    # 3-1. アニメ版 6枚一覧シート
    create_font_sheet(
        anime_results,
        title="Case 03 (Anime: 純喫茶メロンソーダ) — フォント比較候補",
        sub="「お気に入りの純喫茶にて☆  '83 07 14」",
        out_path=os.path.join(OUT_DIR, "compare_anime_case03_fonts.jpg"),
    )

    # 3-2. リアル版 6枚一覧シート
    create_font_sheet(
        real_results,
        title="Case 03 (Real: クラシックダイナー) — フォント比較候補",
        sub="「Classic Diner on Route 66  '75 06 20」",
        out_path=os.path.join(OUT_DIR, "compare_real_case03_fonts.jpg"),
    )

    # 3-3. 下部アゴ部分クローズアップ比較シート（手書き文字の質感がダイレクトに見える）
    create_closeup_sheet(
        anime_results,
        real_results,
        out_path=os.path.join(OUT_DIR, "compare_closeup_typography.jpg"),
    )

    print("\nAll font variation tests generated successfully!")


def create_font_sheet(items, title, sub, out_path):
    """3列2行のグリッドシート"""
    cols = 3
    rows = 2
    thumb_h = 480
    gap = 25
    pad = 35
    header_h = 100
    card_label_h = 40

    # サムネイル化
    thumbs = []
    for it in items:
        p = it["pil"]
        tw = int(p.width * (thumb_h / p.height))
        t = p.resize((tw, thumb_h), Image.Resampling.LANCZOS)
        thumbs.append((t, it["meta"]["label"]))

    card_w = thumbs[0][0].width
    total_w = pad * 2 + card_w * cols + gap * (cols - 1)
    total_h = header_h + pad + rows * (thumb_h + card_label_h + gap)

    canvas = Image.new("RGB", (total_w, total_h), (20, 22, 26))
    draw = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 30)
    f_sub = ImageFont.truetype(os.path.join(FONTS_DIR, "ZenKurenaido-Regular.ttf"), 20)
    f_card = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 16)

    draw.text((pad, 22), title, fill=(250, 250, 255), font=f_title)
    draw.text((pad, 62), sub, fill=(170, 180, 205), font=f_sub)

    for idx, (t_img, label) in enumerate(thumbs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (card_w + gap)
        y = header_h + pad + r * (thumb_h + card_label_h + gap)

        # ラベル
        draw.rectangle([(x, y), (x + card_w, y + 32)], fill=(32, 36, 44))
        draw.text((x + 10, y + 6), label, fill=(255, 220, 140) if "候補" in label else (180, 180, 190), font=f_card)

        # 画像
        canvas.paste(t_img, (x, y + 34))

    canvas.save(out_path, quality=93)
    print(f"Generated Sheet: {out_path}")


def create_closeup_sheet(anime_items, real_items, out_path):
    """下部アゴ（手書き文字部分）の横長クローズアップ比較シート"""
    pad = 30
    gap = 14
    header_h = 90
    item_h = 75
    crop_w = 780

    # アゴ部分切り出し
    def get_chin(pil_img):
        w, h = pil_img.size
        # 下部20%
        box = (int(w * 0.06), int(h * 0.81), int(w * 0.94), int(h * 0.96))
        c = pil_img.crop(box)
        scale = item_h / c.height
        new_w = int(c.width * scale)
        return c.resize((new_w, item_h), Image.Resampling.LANCZOS)

    total_w = pad * 2 + 1050
    total_h = header_h + (item_h + gap) * (len(anime_items) + len(real_items)) + 80

    canvas = Image.new("RGB", (total_w, total_h), (18, 20, 24))
    draw = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 28)
    f_cat = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 20)
    f_label = ImageFont.truetype(os.path.join(FONTS_DIR, "RocknRollOne-Regular.ttf"), 16)

    draw.text((pad, 25), "Case 03: 手書きタイポグラフィ・インク質感 クローズアップ比較", fill=(255, 255, 255), font=f_title)
    draw.text((pad, 60), "用紙の繊維質感（Warm Ivory）とインクの滲み・文字運動の差異を直接確認できます", fill=(170, 180, 195), font=f_label)

    curr_y = header_h + 15
    draw.text((pad, curr_y), "◆ アニメ版（日本語: お気に入りの純喫茶にて☆）", fill=(255, 170, 200), font=f_cat)
    curr_y += 32

    for it in anime_items:
        chin = get_chin(it["pil"])
        label = it["meta"]["label"]
        # ラベル描画（左側）
        draw.text((pad, curr_y + 25), label, fill=(230, 235, 245), font=f_label)
        # クロップ画像（右側）
        canvas.paste(chin, (pad + 440, curr_y))
        curr_y += item_h + gap

    curr_y += 25
    draw.text((pad, curr_y), "◆ リアル版（英語: Classic Diner on Route 66）", fill=(140, 215, 255), font=f_cat)
    curr_y += 32

    for it in real_items:
        chin = get_chin(it["pil"])
        label = it["meta"]["label"]
        draw.text((pad, curr_y + 25), label, fill=(230, 235, 245), font=f_label)
        canvas.paste(chin, (pad + 440, curr_y))
        curr_y += item_h + gap

    canvas.save(out_path, quality=93)
    print(f"Generated Closeup Sheet: {out_path}")

if __name__ == "__main__":
    main()
