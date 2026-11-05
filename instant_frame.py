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
    インスタント写真の化学現像エミュレーション (黒浮き, ハイライトクリーム化, 彩度, ビネット, 粒子)
    strength: 0.0 (非破壊) 〜 1.0 (最大)
    """
    if strength <= 0.0:
        return img_np.copy()

    h, w, _ = img_np.shape
    rng = np.random.RandomState(seed & 0xFFFFFFFF)

    # 1. 黒浮き (Black lift) & ハイライトロールオフ
    black_lift = np.array(tone_profile.get("black_lift", (0.08, 0.08, 0.08)), dtype=np.float32)
    highlight_tint = np.array(tone_profile.get("highlight_tint", (1.0, 0.98, 0.92)), dtype=np.float32)
    contrast = float(tone_profile.get("contrast", 1.05))
    saturation = float(tone_profile.get("saturation", 0.92))
    vignette_amount = float(tone_profile.get("vignette", 0.35))
    grain_amount = float(tone_profile.get("grain", 1.5)) * 0.01

    res = img_np.copy()

    # コントラスト調整 (中点 0.45 基準)
    res = (res - 0.45) * contrast + 0.45

    # 暗部持ち上げ (Toe) & ハイライト肩 (Shoulder)
    res = np.clip(res, 0.0, 1.0)
    res = res * (1.0 - black_lift) + black_lift
    res = res * highlight_tint
    res = np.clip(res, 0.0, 1.0)

    # 彩度調整 (ITU-R BT.601 輝度)
    luma = 0.299 * res[:, :, 0] + 0.587 * res[:, :, 1] + 0.114 * res[:, :, 2]
    for c in range(3):
        res[:, :, c] = luma + (res[:, :, c] - luma) * saturation
    res = np.clip(res, 0.0, 1.0)

    # 周辺減光 (Lens Vignette)
    y_coords = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x_coords = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r_sq = (x_coords ** 2 + y_coords ** 2) * 0.5
    vignette_mask = 1.0 - np.clip(r_sq * vignette_amount, 0.0, 0.8)
    res = res * vignette_mask[:, :, None]

    # 銀塩・化学粒子 (Grain)
    if grain_amount > 0:
        noise = rng.normal(0.0, grain_amount, (h, w, 3)).astype(np.float32)
        res = np.clip(res + noise, 0.0, 1.0)

    # 元画像とエミュレート画像の補間 (strength: 0.0〜1.0)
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

    # プリセット上書き解決
    frame_aspect = config.frame_aspect if config.style_preset == "Custom" else preset_data.get("frame_aspect", config.frame_aspect)
    paper_tone_key = config.paper_tone if config.style_preset == "Custom" else preset_data.get("paper_tone", config.paper_tone)
    emulation_val = config.emulation_strength if config.style_preset == "Custom" else preset_data.get("emulation_strength", config.emulation_strength)
    handwriting_style = config.handwriting_style if config.style_preset == "Custom" else preset_data.get("handwriting_style", config.handwriting_style)
    ink_color_key = config.ink_color if config.style_preset == "Custom" else preset_data.get("ink_color", config.ink_color)
    layout_mode = config.layout_mode if config.style_preset == "Custom" else preset_data.get("layout_mode", config.layout_mode)

    spec = FRAME_SPECS.get(frame_aspect, FRAME_SPECS["Square (1:1)"])
    tone_profile = preset_data.get("tone_profile", STYLE_PRESETS["Classic 70s Square (SX-70)"]["tone_profile"])
    paper_tone = PAPER_TONES.get(paper_tone_key, PAPER_TONES["Warm Ivory"])
    ink_rgb = INK_COLORS.get(ink_color_key, (28, 30, 34))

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

    # 紙面テクスチャ生成
    canvas_np = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
    base_color = np.array(paper_tone["rgb"], dtype=np.float32) / 255.0
    canvas_np[:, :] = base_color

    # 微細な紙粒子 (Paper Grain)
    rng = np.random.RandomState((config.seed + 101) & 0xFFFFFFFF)
    paper_grain_std = float(paper_tone.get("grain", 1.5)) * 0.005
    if paper_grain_std > 0:
        paper_noise = rng.normal(0.0, paper_grain_std, (canvas_h, canvas_w, 1)).astype(np.float32)
        canvas_np = np.clip(canvas_np + paper_noise, 0.0, 1.0)

    # 写真窓の配置
    win_x0 = m_side
    win_y0 = m_top
    win_x1 = win_x0 + win_w
    win_y1 = win_y0 + win_h

    # 窓の縁の内側ドロップシャドウ (Inner Recess Shadow) を写真に重ねる
    # 上枠・左枠の影を微細に落として立体感を出す
    shadow_depth = max(2, int(round(s_ref * 0.008)))
    if shadow_depth > 0:
        for d in range(shadow_depth):
            factor = 1.0 - (0.15 * (1.0 - d / shadow_depth))
            # 上辺
            emulated_np[d, :, :] *= factor
            # 左辺
            emulated_np[:, d, :] *= factor

    # 写真をキャンバスに貼り付け
    canvas_np[win_y0:win_y1, win_x0:win_x1, :] = emulated_np

    # 窓マスクの作成 (1.0 = 写真領域, 0.0 = フレーム余白)
    window_mask = np.zeros((canvas_h, canvas_w), dtype=np.float32)
    window_mask[win_y0:win_y1, win_x0:win_x1] = 1.0

    # --- Stage 4: 余白の短文 & 日付の手書き描画 ---
    resolved_date = resolve_date_string(config.date_string, config.seed)
    caption = config.caption_text.strip()
    rendered_text = " | ".join(filter(None, [caption, resolved_date]))

    # PIL Image 変換して手書きテキストを描画
    canvas_uint8 = (canvas_np * 255.0).astype(np.uint8)
    pil_canvas = Image.fromarray(canvas_uint8, mode="RGB")
    draw = ImageDraw.Draw(pil_canvas)

    # 顎領域 (Chin) の座標範囲
    chin_y0 = win_y1
    chin_y1 = canvas_h
    chin_h = chin_y1 - chin_y0
    chin_w = canvas_w

    # フォントサイズ計算 (顎の高さと短辺基準)
    base_font_size = max(14, int(round(chin_h * 0.26 * config.font_scale)))
    date_font_size = max(11, int(round(base_font_size * 0.78)))

    font_caption = _get_font(handwriting_style, base_font_size)
    font_date = _get_font(handwriting_style, date_font_size)

    # わずかなインク滲み・かすれ効果用レイヤー
    text_overlay = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    text_draw = ImageDraw.Draw(text_overlay)

    # 手書きゆらぎ用オフセット (シード再現性)
    rng_text = random.Random(config.seed)
    jitter_y = rng_text.uniform(-1.5, 1.5)

    if layout_mode == "Center Caption + Right Date":
        # キャプション: 中央
        if caption:
            bbox = font_caption.getbbox(caption)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = (chin_w - tw) / 2.0
            ty = chin_y0 + (chin_h * 0.38) - (th / 2.0) + jitter_y
            text_draw.text((tx, ty), caption, fill=(*ink_rgb, 245), font=font_caption)

        # 日付: 右下
        if resolved_date:
            bbox_d = font_date.getbbox(resolved_date)
            dw = bbox_d[2] - bbox_d[0]
            dh = bbox_d[3] - bbox_d[1]
            dx = canvas_w - m_side - dw - max(4, int(s_ref * 0.02))
            dy = chin_y1 - max(8, int(chin_h * 0.22)) - dh + (jitter_y * 0.5)
            text_draw.text((dx, dy), resolved_date, fill=(*ink_rgb, 220), font=font_date)

    elif layout_mode == "Left Stacked (Caption & Date)":
        start_x = m_side + max(6, int(s_ref * 0.02))
        curr_y = chin_y0 + (chin_h * 0.22) + jitter_y
        if caption:
            text_draw.text((start_x, curr_y), caption, fill=(*ink_rgb, 245), font=font_caption)
            bbox = font_caption.getbbox(caption)
            curr_y += (bbox[3] - bbox[1]) + max(4, int(chin_h * 0.12))
        if resolved_date:
            text_draw.text((start_x, curr_y), resolved_date, fill=(*ink_rgb, 220), font=font_date)

    elif layout_mode == "Caption Only (Centered)":
        if caption:
            bbox = font_caption.getbbox(caption)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = (chin_w - tw) / 2.0
            ty = chin_y0 + (chin_h / 2.0) - (th / 2.0) + jitter_y
            text_draw.text((tx, ty), caption, fill=(*ink_rgb, 245), font=font_caption)

    elif layout_mode == "Date Only (Bottom Right)":
        if resolved_date:
            bbox_d = font_date.getbbox(resolved_date)
            dw = bbox_d[2] - bbox_d[0]
            dh = bbox_d[3] - bbox_d[1]
            dx = canvas_w - m_side - dw - max(4, int(s_ref * 0.02))
            dy = chin_y0 + (chin_h / 2.0) - (dh / 2.0) + jitter_y
            text_draw.text((dx, dy), resolved_date, fill=(*ink_rgb, 235), font=font_date)

    # インクの微細なアンチエイリアス・馴染み合成
    pil_canvas.paste(text_overlay, (0, 0), text_overlay)

    # 最終出力を float32 [0.0, 1.0] に変換
    final_np = np.array(pil_canvas, dtype=np.float32) / 255.0
    return final_np, window_mask, rendered_text
