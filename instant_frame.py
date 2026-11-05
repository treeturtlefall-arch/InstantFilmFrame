"""
InstantFilmFrame - コア描画・現像エミュレーションエンジン (NumPy + Pillow)
ComfyUI 非依存で単体動作可能。
"""
import os
import math
import random
from typing import Tuple, Dict, Any, Optional
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try:
    from .instant_config import (
        InstantFrameConfig,
        FRAME_SPECS,
        PAPER_TONES,
        INK_COLORS,
        HANDWRITING_FONTS,
        FONT_NORM_FACTORS,
        INK_PHYSICS,
        STYLE_PRESETS,
        FONTS_DIR,
        resolve_date_string,
    )
except (ImportError, ValueError):
    from instant_config import (
        InstantFrameConfig,
        FRAME_SPECS,
        PAPER_TONES,
        INK_COLORS,
        HANDWRITING_FONTS,
        FONT_NORM_FACTORS,
        INK_PHYSICS,
        STYLE_PRESETS,
        FONTS_DIR,
        resolve_date_string,
    )


def _crop_and_fit_window(
    img_np: np.ndarray,
    target_aspect: Optional[float],
    pan_x: float = 0.0,
    pan_y: float = 0.0,
) -> np.ndarray:
    """
    指定アスペクト比 (w / h) に合わせて入力画像を中央＋パン位置でクロップ。
    target_aspect が None の場合は元画像をそのまま返す。
    """
    h, w, c = img_np.shape
    if target_aspect is None or target_aspect <= 0:
        return img_np

    current_aspect = w / h
    if math.isclose(current_aspect, target_aspect, rel_tol=1e-3):
        return img_np

    if current_aspect > target_aspect:
        # 画像が横長すぎる -> 左右をクロップ
        new_w = int(round(h * target_aspect))
        max_offset_x = (w - new_w) / 2.0
        # pan_x: -1.0(左端) 〜 +1.0(右端)
        shift_x = int(round(pan_x * max_offset_x))
        start_x = max(0, min(w - new_w, int(round((w - new_w) / 2.0 + shift_x))))
        return img_np[:, start_x : start_x + new_w, :]
    else:
        # 画像が縦長すぎる -> 上下をクロップ
        new_h = int(round(w / target_aspect))
        max_offset_y = (h - new_h) / 2.0
        # pan_y: -1.0(上端) 〜 +1.0(下端)
        shift_y = int(round(pan_y * max_offset_y))
        start_y = max(0, min(h - new_h, int(round((h - new_h) / 2.0 + shift_y))))
        return img_np[start_y : start_y + new_h, :, :]


def _apply_instant_emulation(
    img_np: np.ndarray,
    strength: float,
    tone_profile: Dict[str, Any],
    seed: int = 0,
) -> np.ndarray:
    """
    インスタント写真の化学現像 ＆ 光学エミュレーション (5段階パイプライン)
    strength: 0.0 (完全非破壊バイパス) 〜 1.0 (最大化学現像エミュレート)
    完全現像状態 (res) を生成し、最後に元画像 (img_np) と strength でリニアブレンド。
    """
    if strength <= 0.0:
        return img_np.copy()

    h, w, _ = img_np.shape
    rng = np.random.RandomState(seed & 0xFFFFFFFF)

    # --- Step 2.1: プラスチックレンズ光学緩和 (Optical Softness) ---
    softness = float(tone_profile.get("softness", 0.75))
    if softness > 0.05:
        pil_tmp = Image.fromarray((img_np * 255.0).astype(np.uint8))
        blur_radius = max(0.6, 1.6 * softness)
        blurred_pil = pil_tmp.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        blurred_np = np.array(blurred_pil, dtype=np.float32) / 255.0
        soft_blend = min(0.65, 0.65 * softness)
        res = img_np * (1.0 - soft_blend) + blurred_np * soft_blend
    else:
        res = img_np.copy()

    # --- Step 2.2: 水平・周辺微小色収差 (Chromatic Aberration) ---
    ca_amount = float(tone_profile.get("chroma_aberration", 2.8))
    shift_px = int(round(ca_amount))
    if shift_px > 0:
        r_shifted = np.pad(res[:, :-shift_px, 0], ((0, 0), (shift_px, 0)), mode="edge")
        b_shifted = np.pad(res[:, shift_px:, 2], ((0, 0), (0, shift_px)), mode="edge")
        res[:, :, 0] = r_shifted
        res[:, :, 2] = b_shifted

    # --- Step 2.3: 化学現像トーンカーブ ＆ スプリットトーニング ---
    black_lift = np.array(tone_profile.get("black_lift", (0.24, 0.18, 0.28)), dtype=np.float32)
    highlight_tint = np.array(tone_profile.get("highlight_tint", (1.00, 0.88, 0.72)), dtype=np.float32)
    contrast = float(tone_profile.get("contrast", 1.22))
    saturation = float(tone_profile.get("saturation", 0.78))
    vignette_amount = float(tone_profile.get("vignette", 0.68))
    grain_amount = float(tone_profile.get("grain", 3.2)) * 0.01
    roller_unevenness = float(tone_profile.get("roller_unevenness", 0.08))

    # コントラスト調整 (中点 0.45 基準)
    res = (res - 0.45) * contrast + 0.45
    res = np.clip(res, 0.0, 1.0)

    # 暗部リフト (Lifted Blacks) & ハイライト肩 (Warm Highlight Roll-off)
    res = res * (1.0 - black_lift) + black_lift
    res = res * highlight_tint
    res = np.clip(res, 0.0, 1.0)

    # 彩度調整 (ITU-R BT.601 輝度)
    luma = 0.299 * res[:, :, 0] + 0.587 * res[:, :, 1] + 0.114 * res[:, :, 2]
    for c in range(3):
        res[:, :, c] = luma + (res[:, :, c] - luma) * saturation
    res = np.clip(res, 0.0, 1.0)

    # --- Step 2.4: ローラー薬液展開ムラ & レンズ周辺減光 (Vignette) ---
    y_coords = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x_coords = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r_sq = (x_coords ** 2 + y_coords ** 2) * 0.5
    vignette_mask = 1.0 - np.clip(r_sq * vignette_amount, 0.0, 0.88)
    res = res * vignette_mask[:, :, None]

    if roller_unevenness > 0:
        roller_grad = 1.0 + roller_unevenness * np.sin(np.linspace(0, np.pi * 1.5, h, dtype=np.float32))[:, None, None]
        res = np.clip(res * roller_grad, 0.0, 1.0)

    # --- Step 2.5: 輝度連動の色素雲グレイン (Luminance-Weighted Dye Cloud Grain) ---
    if grain_amount > 0:
        cur_luma = 0.299 * res[:, :, 0] + 0.587 * res[:, :, 1] + 0.114 * res[:, :, 2]
        luma_clamped = np.clip(cur_luma, 0.0, 1.0)
        grain_weight = (1.0 - luma_clamped ** 1.3) * (0.35 + 0.65 * np.sqrt(luma_clamped))
        grain_weight = np.clip(grain_weight, 0.0, 1.0)[:, :, None]

        raw_noise = rng.normal(0.0, grain_amount * 1.4, (h, w, 3)).astype(np.float32)
        res = np.clip(res + raw_noise * grain_weight, 0.0, 1.0)

    # ★ 元画像 (非破壊) と 完全現像 (res) を strength (0.0〜1.0) でリニア補間
    out = img_np * (1.0 - strength) + res * strength
    return np.clip(out, 0.0, 1.0)


def _get_font(style_name: str, font_size: int) -> ImageFont.FreeTypeFont:
    """フォントオブジェクトの安全な取得 (見つからない場合はデフォルトフォント)"""
    font_file = HANDWRITING_FONTS.get(style_name, "RocknRollOne-Regular.ttf")
    font_path = os.path.join(FONTS_DIR, font_file)
    if os.path.exists(font_path):
        try:
            return ImageFont.truetype(font_path, font_size)
        except Exception:
            pass
    return ImageFont.load_default()


def _render_handwritten_text_layer(
    text: str,
    font: ImageFont.FreeTypeFont,
    ink_rgb: Tuple[int, int, int],
    ink_profile: Dict[str, Any],
    seed: int = 0,
) -> Optional[Image.Image]:
    """
    1行の手書きテキストを、1文字ごとのゆらぎ・ベースライン傾き・インク物理質感を持った
    透過RGBA Imageとしてレンダリングする。
    """
    clean_text = text.strip()
    if not clean_text:
        return None

    rng = random.Random(seed & 0xFFFFFFFF)
    np_rng = np.random.RandomState(seed & 0xFFFFFFFF)

    pen_type = ink_profile.get("pen_type", "marker")
    base_opacity = int(round(255 * ink_profile.get("opacity", 0.95)))
    bleed_radius = float(ink_profile.get("bleed_radius", 0.5))
    unevenness = float(ink_profile.get("unevenness", 0.15))
    glitter = float(ink_profile.get("glitter", 0.0))

    # 1. 各文字のサイズと描画 (ベースライン整合)
    char_images = []
    total_w = 0
    max_h = 0

    try:
        ascent, descent = font.getmetrics()
    except Exception:
        ascent = int(font.size * 0.8)
        descent = int(font.size * 0.2)

    line_h_ref = ascent + descent + max(14, int(font.size * 0.4))
    base_y_offset = max(6, int(font.size * 0.2))

    for char in clean_text:
        try:
            char_advance = font.getlength(char)
        except Exception:
            bbox = font.getbbox(char)
            char_advance = float(bbox[2] - bbox[0]) if bbox else float(font.size * 0.5)

        if char.isspace():
            space_w = max(4, int(round(char_advance)))
            char_images.append((None, space_w, 0.0))
            total_w += space_w
            continue

        bbox = font.getbbox(char)
        if bbox is None or bbox[2] <= bbox[0] or bbox[3] <= bbox[1]:
            space_w = max(4, int(font.size * 0.32))
            char_images.append((None, space_w, 0.0))
            total_w += space_w
            continue

        pad_x = max(6, int(font.size * 0.25))
        cw = max(int(round(char_advance)), bbox[2] - bbox[0]) + pad_x * 2
        ch = line_h_ref

        tmp_img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        tmp_draw = ImageDraw.Draw(tmp_img)
        # フォントの本来の原点・ベースライン整合性を維持して描画
        draw_x = pad_x - bbox[0]
        draw_y = base_y_offset
        tmp_draw.text((draw_x, draw_y), char, fill=(*ink_rgb, base_opacity), font=font)

        # 1文字単位の微小回転 (Jitter angle: ±1.0°)
        char_rot = rng.uniform(-1.0, 1.0)
        if abs(char_rot) > 0.15:
            tmp_img = tmp_img.rotate(char_rot, resample=Image.Resampling.BICUBIC, expand=False)

        # 1文字単位のYジッター (±0.6px) & 字間ゆらぎ
        char_dy = rng.uniform(-0.6, 0.6)
        char_dx = rng.uniform(-0.3, 0.4)

        step_w = max(2, int(round(char_advance + char_dx)))
        total_w += step_w
        max_h = max(max_h, ch)
        char_images.append((tmp_img, step_w, char_dy))

    if not char_images or total_w <= 0:
        return None

    # 2. 全文字を配置するキャンバス
    line_w = total_w + 40
    line_h = max_h + 20
    line_canvas = Image.new("RGBA", (line_w, line_h), (0, 0, 0, 0))

    curr_x = 15
    for img_c, step_w, dy in char_images:
        if img_c is not None:
            paste_x = int(round(curr_x))
            paste_y = int(round(10 + dy))
            line_canvas.alpha_composite(img_c, (paste_x, paste_y))
        curr_x += step_w

    # 3. インクの物理質感処理 (Bleed, Ink Pooling / Unevenness, Metallic glitter)
    arr = np.array(line_canvas, dtype=np.float32) / 255.0
    alpha = arr[:, :, 3]

    if np.any(alpha > 0.05):
        # (A) インクの濃度ムラ / かすれ
        if unevenness > 0:
            noise_map = np_rng.uniform(1.0 - unevenness, 1.0 + unevenness * 0.5, alpha.shape).astype(np.float32)
            if pen_type == "ballpoint":
                # ボールペン: 筆圧による掠れ (高周波スクラッチ)
                scratch = np_rng.uniform(0.75, 1.05, alpha.shape).astype(np.float32)
                alpha = alpha * scratch
            for c in range(3):
                arr[:, :, c] = np.clip(arr[:, :, c] * noise_map, 0.0, 1.0)

        # (B) メタリック銀ペンの金属ラメ (Glitter)
        if glitter > 0 and pen_type == "metallic":
            glitter_noise = (np_rng.uniform(0.0, 1.0, alpha.shape) > 0.88).astype(np.float32)
            sparkle = glitter_noise * glitter * alpha
            for c in range(3):
                arr[:, :, c] = np.clip(arr[:, :, c] + sparkle, 0.0, 1.0)

        # (C) 油性マジックのエッジ微小滲み (Bleed)
        if bleed_radius > 0 and pen_type in ("marker", "stamp"):
            alpha_pil = Image.fromarray((alpha * 255.0).astype(np.uint8), mode="L")
            bleed_alpha = alpha_pil.filter(ImageFilter.GaussianBlur(radius=bleed_radius))
            alpha_out = np.maximum(alpha, np.array(bleed_alpha, dtype=np.float32) / 255.0 * 0.45)
            arr[:, :, 3] = np.clip(alpha_out, 0.0, 1.0)
        else:
            arr[:, :, 3] = np.clip(alpha, 0.0, 1.0)

        line_canvas = Image.fromarray((arr * 255.0).astype(np.uint8), mode="RGBA")

    # 4. 行全体のベースライン微小傾き角 (±0.6°〜1.1°)
    line_tilt = rng.uniform(-0.9, 0.9)
    if abs(line_tilt) > 0.15:
        line_canvas = line_canvas.rotate(line_tilt, resample=Image.Resampling.BICUBIC, expand=True)

    # 有効領域 (Bounding Box) で Tight クロップ
    bbox_tight = line_canvas.getbbox()
    if bbox_tight:
        line_canvas = line_canvas.crop(bbox_tight)

    return line_canvas


def render_instant_film_frame(
    img_np: np.ndarray,
    config: InstantFrameConfig,
) -> Tuple[np.ndarray, np.ndarray, str]:
    """
    入力画像 (H, W, 3) float32 [0.0, 1.0] に対してインスタントフィルム現像・フレーム・手書き文字を合成する。
    Returns:
        out_img: (H_out, W_out, 3) float32 [0.0, 1.0]
        window_mask: (H_out, W_out) float32 [0.0, 1.0] (写真窓領域のマスク)
        rendered_text: 実際に描画されたテキスト (caption + date)
    """
    preset_data = STYLE_PRESETS.get(config.style_preset, {})

    # プリセット解決
    # emulation_strength はスライダーの指定値を100%尊重するため、プリセット値で上書きしない
    emulation_val = config.emulation_strength

    frame_aspect = config.frame_aspect if config.style_preset == "Custom" else preset_data.get("frame_aspect", config.frame_aspect)
    paper_tone_key = config.paper_tone if config.style_preset == "Custom" else preset_data.get("paper_tone", config.paper_tone)
    handwriting_style = config.handwriting_style if config.style_preset == "Custom" else preset_data.get("handwriting_style", config.handwriting_style)
    ink_color_key = config.ink_color if config.style_preset == "Custom" else preset_data.get("ink_color", config.ink_color)
    layout_mode = config.layout_mode if config.style_preset == "Custom" else preset_data.get("layout_mode", config.layout_mode)

    spec = FRAME_SPECS.get(frame_aspect, FRAME_SPECS["Square (1:1)"])
    tone_profile = preset_data.get("tone_profile", STYLE_PRESETS["Classic 70s Square (SX-70)"]["tone_profile"])
    paper_tone = PAPER_TONES.get(paper_tone_key, PAPER_TONES["Warm Ivory"])
    ink_rgb = INK_COLORS.get(ink_color_key, (28, 30, 34))
    ink_profile = INK_PHYSICS.get(ink_color_key, INK_PHYSICS["Marker Black"])

    # --- Stage 1: 窓トリミング & アスペクト適合 ---
    cropped_np = _crop_and_fit_window(img_np, spec["aspect_ratio"], config.pan_x, config.pan_y)
    win_h, win_w, _ = cropped_np.shape

    # --- Stage 2: 現像エミュレーション (0〜100) ---
    strength = max(0.0, min(1.0, float(emulation_val) / 100.0))
    emulated_np = _apply_instant_emulation(cropped_np, strength, tone_profile, config.seed)

    # --- Stage 3: フレーム寸法と余白キャンバスの構築 ---
    s_ref = min(win_w, win_h)
    m_top = max(12, int(round(s_ref * spec["margin_top"])))
    m_bottom = max(36, int(round(s_ref * spec["margin_bottom"])))
    m_side = max(10, int(round(s_ref * spec["margin_sides"])))

    canvas_w = win_w + 2 * m_side
    canvas_h = win_h + m_top + m_bottom

    # 紙面テクスチャ生成 (Meso Fiber + Micro Grain)
    canvas_np = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
    base_color = np.array(paper_tone["rgb"], dtype=np.float32) / 255.0
    canvas_np[:, :] = base_color

    rng = np.random.RandomState((config.seed + 101) & 0xFFFFFFFF)
    paper_grain_std = float(paper_tone.get("grain", 1.5)) * 0.004
    if paper_grain_std > 0:
        # Micro grain (1pxノイズ)
        micro_noise = rng.normal(0.0, paper_grain_std, (canvas_h, canvas_w, 1)).astype(np.float32)
        # Meso fiber (低周波繊維ムラ: 1/4スケール生成後にリサイズ平滑化)
        low_h, low_w = max(4, canvas_h // 4), max(4, canvas_w // 4)
        meso_small = rng.normal(0.0, paper_grain_std * 0.75, (low_h, low_w)).astype(np.float32)
        meso_pil = Image.fromarray(((meso_small + 0.5).clip(0, 1) * 255.0).astype(np.uint8), mode="L")
        meso_fiber = (np.array(meso_pil.resize((canvas_w, canvas_h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0 - 0.5)
        canvas_np = np.clip(canvas_np + micro_noise + meso_fiber[:, :, None], 0.0, 1.0)

    # 写真窓の配置
    win_x0 = m_side
    win_y0 = m_top
    win_x1 = win_x0 + win_w
    win_y1 = win_y0 + win_h

    # 内窓のダイカット角丸マスク
    inner_r = max(2, int(round(s_ref * spec.get("inner_radius", 0.006))))
    window_cutout_mask = Image.new("L", (win_w, win_h), 0)
    draw_cutout = ImageDraw.Draw(window_cutout_mask)
    draw_cutout.rounded_rectangle([0, 0, win_w - 1, win_h - 1], radius=inner_r, fill=255)
    win_cut_arr = np.array(window_cutout_mask, dtype=np.float32) / 255.0

    # 写真窓に角丸を適用
    emulated_np = emulated_np * win_cut_arr[:, :, None]

    # 上・左の内側落ち影 (Inner Drop Shadow: 厚紙の厚みによる自然な立体影)
    shadow_depth = max(3, int(round(s_ref * 0.012)))
    shadow_mask = np.ones((win_h, win_w), dtype=np.float32)
    for d in range(shadow_depth):
        factor_top = 1.0 - (0.22 * ((shadow_depth - d) / shadow_depth) ** 1.5)
        shadow_mask[d, :] *= factor_top
        factor_left = 1.0 - (0.18 * ((shadow_depth - d) / shadow_depth) ** 1.5)
        shadow_mask[:, d] *= factor_left

    shadow_pil = Image.fromarray((shadow_mask * 255.0).astype(np.uint8), mode="L")
    shadow_pil = shadow_pil.filter(ImageFilter.GaussianBlur(radius=max(1.0, shadow_depth * 0.35)))
    shadow_soft = np.array(shadow_pil, dtype=np.float32) / 255.0
    emulated_np = emulated_np * shadow_soft[:, :, None]

    # 下・右の紙断面キャッチライト (Edge Catchlight)
    # 明るい紙枠の場合、窓の下端と右端の紙の断面に微細な光の反射線を入れる
    if not paper_tone.get("dark", False):
        catch_depth = max(1, int(round(s_ref * 0.003)))
        catch_val = 0.08
        emulated_np[-catch_depth:, :, :] = np.clip(emulated_np[-catch_depth:, :, :] + catch_val, 0.0, 1.0)
        emulated_np[:, -catch_depth:, :] = np.clip(emulated_np[:, -catch_depth:, :] + catch_val, 0.0, 1.0)

    # 写真をキャンバスに貼り付け
    canvas_np[win_y0:win_y1, win_x0:win_x1, :] = emulated_np

    # 窓マスクの作成 (1.0 = 写真領域, 0.0 = フレーム余白)
    window_mask = np.zeros((canvas_h, canvas_w), dtype=np.float32)
    window_mask[win_y0:win_y1, win_x0:win_x1] = win_cut_arr

    # --- Stage 4: 余白の短文 & 日付の手書き描画 ---
    resolved_date = resolve_date_string(config.date_string, config.seed)
    caption = config.caption_text.strip()
    rendered_text = " | ".join(filter(None, [caption, resolved_date]))

    canvas_uint8 = (canvas_np * 255.0).astype(np.uint8)
    pil_canvas = Image.fromarray(canvas_uint8, mode="RGB").convert("RGBA")

    chin_y0 = win_y1
    chin_y1 = canvas_h
    chin_h = chin_y1 - chin_y0
    chin_w = canvas_w

    # フォントサイズ自動正規化
    font_norm = FONT_NORM_FACTORS.get(handwriting_style, 1.0)
    base_font_size = max(14, int(round(chin_h * 0.25 * config.font_scale * font_norm)))
    date_font_size = max(11, int(round(base_font_size * 0.78)))

    font_caption = _get_font(handwriting_style, base_font_size)
    font_date = _get_font(handwriting_style, date_font_size)

    # 手書きテキストレイヤーの個別生成 (インク物理適用)
    layer_caption = None
    if caption:
        layer_caption = _render_handwritten_text_layer(
            caption, font_caption, ink_rgb, ink_profile, seed=config.seed + 11
        )

    layer_date = None
    if resolved_date:
        layer_date = _render_handwritten_text_layer(
            resolved_date, font_date, ink_rgb, ink_profile, seed=config.seed + 37
        )

    # 余白内への配置レイアウト
    if layout_mode == "Center Caption + Right Date":
        if layer_caption:
            tx = int(round((chin_w - layer_caption.width) / 2.0))
            ty = int(round(chin_y0 + (chin_h * 0.38) - (layer_caption.height / 2.0)))
            pil_canvas.alpha_composite(layer_caption, (tx, ty))

        if layer_date:
            dx = int(round(canvas_w - m_side - layer_date.width - max(4, int(s_ref * 0.02))))
            dy = int(round(chin_y1 - max(8, int(chin_h * 0.24)) - layer_date.height))
            pil_canvas.alpha_composite(layer_date, (dx, dy))

    elif layout_mode == "Left Stacked (Caption & Date)":
        start_x = int(round(m_side + max(6, int(s_ref * 0.02))))
        curr_y = int(round(chin_y0 + (chin_h * 0.20)))
        if layer_caption:
            pil_canvas.alpha_composite(layer_caption, (start_x, curr_y))
            curr_y += layer_caption.height + max(4, int(chin_h * 0.08))
        if layer_date:
            pil_canvas.alpha_composite(layer_date, (start_x, curr_y))

    elif layout_mode == "Caption Only (Centered)":
        if layer_caption:
            tx = int(round((chin_w - layer_caption.width) / 2.0))
            ty = int(round(chin_y0 + (chin_h / 2.0) - (layer_caption.height / 2.0)))
            pil_canvas.alpha_composite(layer_caption, (tx, ty))

    elif layout_mode == "Date Only (Bottom Right)":
        if layer_date:
            dx = int(round(canvas_w - m_side - layer_date.width - max(4, int(s_ref * 0.02))))
            dy = int(round(chin_y0 + (chin_h / 2.0) - (layer_date.height / 2.0)))
            pil_canvas.alpha_composite(layer_date, (dx, dy))

    # 最終出力を RGB float32 [0.0, 1.0] に変換
    final_rgb = pil_canvas.convert("RGB")
    final_np = np.array(final_rgb, dtype=np.float32) / 255.0
    return final_np, window_mask, rendered_text
