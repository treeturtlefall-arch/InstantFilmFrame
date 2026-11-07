"""
demo_smart_default.py
Smart Default連動（構図ファーストによる自動トーン・印画紙連動）のデモ画像を生成するスクリプト
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from instant_config import InstantFrameConfig, DEFAULT_FORMAT_TONES, DEFAULT_FORMAT_PAPERS
from instant_frame import render_instant_film_frame

def load_image_normalized(path, max_dim=1200, fallback_aspect="portrait"):
    if os.path.exists(path):
        try:
            im = Image.open(path).convert("RGB")
            w, h = im.size
            if max(w, h) > max_dim:
                scale = max_dim / max(w, h)
                im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
            return np.array(im, dtype=np.float32) / 255.0
        except Exception:
            pass
    # フォールバック画像
    if fallback_aspect == "portrait":
        h, w = 900, 600
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        for y in range(h):
            for x in range(w):
                arr[y, x, 0] = int(220 - 60 * (y / h))
                arr[y, x, 1] = int(180 + 30 * (x / w))
                arr[y, x, 2] = int(160 + 80 * (y / h))
    else:
        h, w = 540, 960
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        for y in range(h):
            for x in range(w):
                arr[y, x, 0] = int(100 + 100 * (x / w))
                arr[y, x, 1] = int(160 + 60 * (y / h))
                arr[y, x, 2] = int(210 - 50 * (x / w))
    return np.array(Image.fromarray(arr, mode="RGB"), dtype=np.float32) / 255.0

def main():
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_dir = os.path.join(root_dir, "assets", "demo_smart_default")
    os.makedirs(assets_dir, exist_ok=True)

    portrait_source = r"C:\Users\coffe\Documents\ComfyUI\output\2026-10-22-193650_waiIllustriousSDXL_v170_650487736493138.png"
    landscape_source = r"C:\Users\coffe\Documents\ComfyUI\output\rec_2000s_digicam_00001_.png"

    print("Loading source images...")
    img_portrait = load_image_normalized(portrait_source, max_dim=1024, fallback_aspect="portrait")
    img_landscape = load_image_normalized(landscape_source, max_dim=1024, fallback_aspect="landscape")

    # -------------------------------------------------------------
    # デモ1: 同一ポートレート画像における3大構図の Smart Default 連動
    # -------------------------------------------------------------
    print("Generating Demo 1: 3 Frame Formats with Smart Defaults...")
    
    # 1-1. Portrait (Vertical) -> Modern Clear (instax風ハイキー) + Pure White
    cfg_portrait = InstantFrameConfig(
        frame_format="Portrait (Vertical)",
        fit_mode="Crop to Window",
        emulation_strength=70,
        caption_text="渋谷・透明な冬の午後",
        date_string="today",
        handwriting_style="Diary Pen (Casual Notes)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    res_portrait, _, _, _ = render_instant_film_frame(img_portrait, cfg_portrait)
    im_portrait = Image.fromarray((res_portrait * 255.0).astype(np.uint8))
    im_portrait.save(os.path.join(assets_dir, "01_smart_default_portrait.png"))

    # 1-2. Square (Polaroid) -> 70s Warm Vintage (SX-70風濃厚暖色) + Warm Ivory
    cfg_square = InstantFrameConfig(
        frame_format="Square (Polaroid)",
        fit_mode="Crop to Window",
        emulation_strength=75,
        caption_text="Sunny Afternoon Memory",
        date_string="'79 10 14",
        handwriting_style="Traveler Marker (Chisel Tip)",
        ink_color="Marker Black (Permanent)",
        seed=42,
    )
    res_square, _, _, _ = render_instant_film_frame(img_portrait, cfg_square)
    im_square = Image.fromarray((res_square * 255.0).astype(np.uint8))
    im_square.save(os.path.join(assets_dir, "02_smart_default_square.png"))

    # 1-3. Landscape (Wide) -> 90s Cool Snap (600風青緑スナップ) + Pure White
    cfg_landscape = InstantFrameConfig(
        frame_format="Landscape (Wide)",
        fit_mode="Crop to Window",
        emulation_strength=70,
        caption_text="Tokyo City Walk '98",
        date_string="'98 08 24",
        handwriting_style="Heisei Pop (Round Cheki)",
        ink_color="Ballpoint Blue (Ballpoint)",
        seed=42,
    )
    res_landscape, _, _, _ = render_instant_film_frame(img_portrait, cfg_landscape)
    im_landscape = Image.fromarray((res_landscape * 255.0).astype(np.uint8))
    im_landscape.save(os.path.join(assets_dir, "03_smart_default_landscape.png"))

    # -------------------------------------------------------------
    # デモ2: emulation_strength による化学現像変化（Square / 70s Warm Vintage）
    # 0 (原画非破壊) -> 50 (日常フィルム) -> 100 (濃厚ケミカル現像)
    # -------------------------------------------------------------
    print("Generating Demo 2: Emulation Strength progression (0, 50, 100)...")
    strength_imgs = []
    for strength in [0, 50, 100]:
        cfg_str = InstantFrameConfig(
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            emulation_strength=strength,
            caption_text=f"Strength {strength}% (70s Warm)",
            date_string="'79 09 21",
            seed=42,
        )
        res_str, _, _, _ = render_instant_film_frame(img_portrait, cfg_str)
        im_str = Image.fromarray((res_str * 255.0).astype(np.uint8))
        im_str.save(os.path.join(assets_dir, f"04_strength_{strength}.png"))
        strength_imgs.append((strength, im_str))

    # -------------------------------------------------------------
    # デモ3: Auto Aspect 連動（横長画像入力 -> Landscape + 90s Cool Snap 自動適用）
    # -------------------------------------------------------------
    print("Generating Demo 3: Auto Aspect detection with landscape input...")
    cfg_auto = InstantFrameConfig(
        fit_mode="Auto Aspect",
        emulation_strength=70,
        caption_text="City Twilight Drive",
        date_string="auto",
        handwriting_style="Traveler Marker (Chisel Tip)",
        ink_color="Marker Black (Permanent)",
        seed=123,
    )
    res_auto, _, _, _ = render_instant_film_frame(img_landscape, cfg_auto)
    im_auto = Image.fromarray((res_auto * 255.0).astype(np.uint8))
    im_auto.save(os.path.join(assets_dir, "05_auto_aspect_landscape.png"))

    # -------------------------------------------------------------
    # 比較まとめ画像（コンタクトシート）の作成
    # -------------------------------------------------------------
    print("Composing Summary Contact Sheets...")

    # シート1: 3大構図 Smart Default 連動比較 (Portrait vs Square vs Landscape)
    # 高さを統一して並べる
    target_h = 700
    p_scaled = im_portrait.resize((int(im_portrait.width * target_h / im_portrait.height), target_h), Image.Resampling.LANCZOS)
    s_scaled = im_square.resize((int(im_square.width * target_h / im_square.height), target_h), Image.Resampling.LANCZOS)
    l_scaled = im_landscape.resize((int(im_landscape.width * target_h / im_landscape.height), target_h), Image.Resampling.LANCZOS)

    gap = 40
    header_h = 100
    footer_h = 90
    total_w = p_scaled.width + s_scaled.width + l_scaled.width + gap * 4
    total_h = target_h + header_h + footer_h

    sheet1 = Image.new("RGB", (total_w, total_h), (24, 25, 28))
    draw1 = ImageDraw.Draw(sheet1)

    # タイトル
    try:
        font_title = ImageFont.truetype(os.path.join(root_dir, "fonts", "ZenKurenaido-Regular.ttf"), 38)
        font_sub = ImageFont.truetype(os.path.join(root_dir, "fonts", "ZenKurenaido-Regular.ttf"), 22)
        font_desc = ImageFont.truetype(os.path.join(root_dir, "fonts", "ZenKurenaido-Regular.ttf"), 19)
    except Exception:
        font_title = font_sub = font_desc = ImageFont.load_default()

    draw1.text((gap, 25), "InstantFilmFrame : Smart Default 連動デモンストレーション", fill=(255, 255, 255), font=font_title)
    draw1.text((gap, 68), "構図（Frame Format）を選ぶだけで、最適なフィルム現像トーン ＆ 印画紙マテリアルが自動選択されます", fill=(180, 185, 195), font=font_sub)

    x_offset = gap
    items = [
        (p_scaled, "Portrait (Vertical)", "instax mini 実寸", "トーン: Modern Clear (人肌ハイキー)", "印画紙: Pure White"),
        (s_scaled, "Square (Polaroid)", "Polaroid SX-70 実寸", "トーン: 70s Warm Vintage (濃厚暖色)", "印画紙: Warm Ivory"),
        (l_scaled, "Landscape (Wide)", "instax WIDE 実寸", "トーン: 90s Cool Snap (青緑スナップ)", "印画紙: Pure White"),
    ]

    for img, name, spec, tone, paper in items:
        sheet1.paste(img, (x_offset, header_h))
        # 下部ラベル
        draw1.text((x_offset, header_h + target_h + 12), f"{name} [{spec}]", fill=(255, 220, 140), font=font_desc)
        draw1.text((x_offset, header_h + target_h + 38), f"▶ 連動{tone}", fill=(200, 210, 225), font=font_desc)
        draw1.text((x_offset, header_h + target_h + 60), f"▶ 連動{paper}", fill=(160, 170, 185), font=font_desc)
        x_offset += img.width + gap

    sheet1_path = os.path.join(assets_dir, "summary_smart_default_comparison.png")
    sheet1.save(sheet1_path)
    print(f"Saved: {sheet1_path}")

    # シート2: emulation_strength 変化比較 (0%, 50%, 100%)
    target_h2 = 620
    scaled_str_imgs = [im.resize((int(im.width * target_h2 / im.height), target_h2), Image.Resampling.LANCZOS) for _, im in strength_imgs]
    total_w2 = sum(im.width for im in scaled_str_imgs) + gap * 4
    total_h2 = target_h2 + header_h + footer_h

    sheet2 = Image.new("RGB", (total_w2, total_h2), (24, 25, 28))
    draw2 = ImageDraw.Draw(sheet2)
    draw2.text((gap, 25), "emulation_strength (0〜100 スライダー) による化学現像の連続制御", fill=(255, 255, 255), font=font_title)
    draw2.text((gap, 68), "Smart Defaultで選ばれた 70s Warm Vintage の黒浮き・色収差・周辺減光・粒子の効き幅", fill=(180, 185, 195), font=font_sub)

    x_offset = gap
    str_descs = [
        ("Strength: 0 (完全非破壊)", "元画像のピクセル色調を完全維持", "フレームと手書き文字のみ合成"),
        ("Strength: 50 (標準フィルム)", "自然な黒浮き・適度な暖色ハイライト", "日常スナップに調和する現像感"),
        ("Strength: 100 (濃厚ケミカル)", "深い青紫黒浮き・強い周辺減光・粒子", "70年代ヴィンテージポラ独特の重厚感"),
    ]
    for (img), (title, d1, d2) in zip(scaled_str_imgs, str_descs):
        sheet2.paste(img, (x_offset, header_h))
        draw2.text((x_offset, header_h + target_h2 + 12), title, fill=(255, 220, 140), font=font_desc)
        draw2.text((x_offset, header_h + target_h2 + 38), d1, fill=(200, 210, 225), font=font_desc)
        draw2.text((x_offset, header_h + target_h2 + 60), d2, fill=(160, 170, 185), font=font_desc)
        x_offset += img.width + gap

    sheet2_path = os.path.join(assets_dir, "summary_emulation_strength_comparison.png")
    sheet2.save(sheet2_path)
    print(f"Saved: {sheet2_path}")

    print("All demo images successfully generated and exported!")

if __name__ == "__main__":
    main()
