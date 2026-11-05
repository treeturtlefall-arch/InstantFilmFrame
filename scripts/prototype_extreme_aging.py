"""
InstantFilmFrame - 印画紙質感（paper_texture: 0〜100）極限経年劣化・倍率強化テストスクリプト
0%, 35%, 70%, 100% の変化と、100% での劇的な経年劣化（強い酸化・日焼け・薬品染み・角の擦れ傷・紙の反り・繊維）を視覚確認する。
"""
import os
import sys
import math
import random
from typing import Dict, Any, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import (
    InstantFrameConfig,
    PAPER_TONES,
    FRAME_SPECS,
    STYLE_PRESETS,
    INK_COLORS,
    INK_PHYSICS,
    FONT_NORM_FACTORS,
    resolve_date_string,
)
from instant_frame import (
    _crop_and_fit_window,
    _apply_instant_emulation,
    _get_font,
    _render_handwritten_text_layer,
)


def _norm_std(arr: np.ndarray) -> np.ndarray:
    mean = float(np.mean(arr))
    std = float(np.std(arr))
    if std < 1e-6:
        return arr - mean
    return (arr - mean) / std


def _generate_smooth_field(
    h: int,
    w: int,
    rng: np.random.RandomState,
    grid_div: int,
) -> np.ndarray:
    gh = max(2, int(round(h / grid_div)))
    gw = max(2, int(round(w / grid_div)))
    grid = rng.normal(0.0, 1.0, (gh, gw)).astype(np.float32)
    grid_u8 = np.clip((grid / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    pil_g = Image.fromarray(grid_u8, mode="L").resize((w, h), Image.Resampling.BICUBIC)
    return _norm_std(np.array(pil_g, dtype=np.float32))


def _generate_coated_micro_emboss(
    h: int,
    w: int,
    rng: np.random.RandomState,
) -> Tuple[np.ndarray, np.ndarray]:
    hs1, ws1 = max(16, int(h * 0.72)), max(16, int(w * 0.72))
    n1 = rng.normal(0.0, 1.0, (hs1, ws1)).astype(np.float32)
    p1 = Image.fromarray(np.clip((n1 / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    stipple_fine = _norm_std(np.array(p1.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    hs2, ws2 = max(12, int(h * 0.42)), max(12, int(w * 0.42))
    n2 = rng.normal(0.0, 1.0, (hs2, ws2)).astype(np.float32)
    p2 = Image.fromarray(np.clip((n2 / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    stipple_mid = _norm_std(np.array(p2.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32))

    hx, wx = max(16, int(h * 0.80)), max(16, int(w * 0.25))
    nx = rng.normal(0.0, 1.0, (hx, wx)).astype(np.float32)
    px = Image.fromarray(np.clip((nx / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    weave_h = _norm_std(np.array(px.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    hy, wy = max(16, int(h * 0.25)), max(16, int(w * 0.80))
    ny = rng.normal(0.0, 1.0, (hy, wy)).astype(np.float32)
    py = Image.fromarray(np.clip((ny / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    weave_v = _norm_std(np.array(py.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    hm, wm = max(8, int(h / 7.0)), max(8, int(w / 7.0))
    nm = rng.normal(0.0, 1.0, (hm, wm)).astype(np.float32)
    pm = Image.fromarray(np.clip((nm / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    sub_fiber = _norm_std(np.array(pm.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32))

    emboss_height = _norm_std(
        stipple_fine * 0.45
        + stipple_mid * 0.25
        + (weave_h + weave_v) * 0.15
        + sub_fiber * 0.15
    )

    light_angle = math.radians(-132.0 + rng.uniform(-12.0, 12.0))
    lx, ly = math.cos(light_angle), math.sin(light_angle)
    gy, gx = np.gradient(emboss_height)
    emboss_relief = _norm_std(gx * lx + gy * ly)

    return emboss_relief, emboss_height


def generate_scanned_instant_paper(
    canvas_h: int,
    canvas_w: int,
    win_box: Tuple[int, int, int, int],
    paper_tone: Dict[str, Any],
    texture_strength: float,  # 0.0 〜 1.0 (スライダー連動)
    seed: int = 0,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    印画紙キャンバス (canvas_h, canvas_w, 3) と 微細エンボス高さマップ を生成。
    texture_strength (0.0〜1.0):
      - 0.0: 完全デジタルフラット枠
      - 0.35: 綺麗な新品スキャン印画紙
      - 0.70: リアルな標準保管スキャン（適度な立体感・シボ）
      - 1.00: 【劇的変化】数十年の本格的経年劣化（強い酸化・日焼けムラ・紙の反り・薬品浸透・角擦れ）
    """
    rng = np.random.RandomState((seed * 747796405 + 2891336453) & 0xFFFFFFFF)
    py_rng = random.Random((seed + 98765) & 0xFFFFFFFF)

    win_x0, win_y0, win_x1, win_y1 = win_box
    win_w = win_x1 - win_x0
    win_h = win_y1 - win_y0
    m_side = win_x0
    m_top = win_y0
    m_bottom = canvas_h - win_y1

    raw_base_rgb = np.array(paper_tone["rgb"], dtype=np.float32) / 255.0
    is_dark = bool(paper_tone.get("dark", False))
    tone_grain_mul = float(paper_tone.get("grain", 2.0)) / 2.0

    eff_s = float(np.clip(texture_strength, 0.0, 1.0))
    if eff_s <= 0.001:
        flat = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
        flat[:, :] = raw_base_rgb
        return flat, np.zeros((canvas_h, canvas_w), dtype=np.float32)

    # 非線形カーブ: 0〜0.6は自然に立ち上がり、0.7〜1.0で劇的に経年劣化が加速するカーブ
    aging_curve = eff_s ** 1.8  # 1.0で急激に大きくなる
    struct_curve = eff_s ** 1.1

    if not is_dark:
        # 100%付近ではベースの白度も一段落ち、紙全体が酸化トーンに移行
        base_rgb = raw_base_rgb - (0.015 * eff_s + 0.025 * aging_curve)
    else:
        base_rgb = raw_base_rgb + (0.010 * eff_s)

    y_px = np.arange(canvas_h, dtype=np.float32)[:, None]
    x_px = np.arange(canvas_w, dtype=np.float32)[None, :]
    yy = y_px / max(1.0, float(canvas_h - 1))
    xx = x_px / max(1.0, float(canvas_w - 1))

    # =========================================================================
    # 1. 工業的立体構造 (3D Geometry)
    # =========================================================================
    chin_y = np.clip((y_px - win_y1) / max(1.0, float(m_bottom)), 0.0, 1.0)
    in_chin = (y_px >= win_y1).astype(np.float32)

    pod_dome_y = np.sin(chin_y * math.pi) ** 1.15
    pod_slope_light = np.cos(chin_y * math.pi) * (np.sin(chin_y * math.pi) ** 0.45) * in_chin

    trap_top_crease = -np.exp(-((chin_y - 0.042) / 0.022) ** 2) * in_chin
    trap_top_ridge = 0.60 * np.exp(-((chin_y - 0.080) / 0.030) ** 2) * in_chin

    seam_jitter_l = rng.uniform(-2.0, 2.0)
    seam_jitter_r = rng.uniform(-2.0, 2.0)
    seam_w = max(2.0, m_side * 0.10)
    crease_l = -np.exp(-((x_px - (win_x0 + seam_jitter_l)) / seam_w) ** 2) + 0.55 * np.exp(
        -((x_px - (win_x0 + seam_jitter_l + seam_w * 0.85)) / seam_w) ** 2
    )
    crease_r = -np.exp(-((x_px - (win_x1 + seam_jitter_r)) / seam_w) ** 2) - 0.55 * np.exp(
        -((x_px - (win_x1 + seam_jitter_r + seam_w * 0.85)) / seam_w) ** 2
    )

    pod_center_norm = (x_px - win_x0) / max(1.0, float(win_w))
    pod_dome_x = np.clip(np.sin(np.clip(pod_center_norm, 0.0, 1.0) * math.pi), 0.0, 1.0) ** 0.6
    pod_bias = 1.0 + rng.uniform(-0.25, 0.25) * (pod_center_norm - 0.5)

    chin_3d_shading = in_chin * (
        0.020 * pod_slope_light * pod_dome_x * pod_bias
        + 0.015 * (pod_dome_y * pod_dome_x - 0.35)
        + 0.020 * (trap_top_crease + trap_top_ridge) * pod_dome_x
        + 0.016 * (crease_l + crease_r) * (pod_dome_y ** 0.6)
    )

    dist_left = x_px
    dist_right = (canvas_w - 1) - x_px
    dist_top = y_px
    dist_bot = (canvas_h - 1) - y_px
    dist_outer = np.minimum(np.minimum(dist_left, dist_right), np.minimum(dist_top, dist_bot))

    outer_bevel = -0.036 * np.exp(-dist_outer / max(1.8, m_side * 0.06))
    seal_pos = max(4.0, m_side * 0.20)
    seal_w = max(1.2, m_side * 0.035)
    heat_seal_line = -0.012 * np.exp(-((dist_outer - seal_pos) / seal_w) ** 2) + 0.009 * np.exp(
        -((dist_outer - (seal_pos + seal_w * 1.1)) / seal_w) ** 2
    )

    dx_win = np.maximum(0.0, np.maximum(win_x0 - x_px, x_px - (win_x1 - 1)))
    dy_win = np.maximum(0.0, np.maximum(win_y0 - y_px, y_px - (win_y1 - 1)))
    dist_from_win = np.hypot(dx_win, dy_win)

    bevel_w = max(2.2, m_side * 0.10)
    win_bevel_shade = -0.016 * np.exp(-dist_from_win / bevel_w) + 0.011 * np.exp(
        -((dist_from_win - bevel_w * 1.25) / (bevel_w * 0.75)) ** 2
    )

    # カードの反り (Curl): 経年劣化が進むほど強く反る
    angle1 = rng.uniform(0, math.pi * 2)
    angle2 = angle1 + rng.uniform(1.0, 2.1)
    phase1 = rng.uniform(0, math.pi * 2)
    phase2 = rng.uniform(0, math.pi * 2)
    freq1 = rng.uniform(1.0, 1.6) * math.pi
    freq2 = rng.uniform(1.6, 2.4) * math.pi

    wave1 = np.sin((xx * math.cos(angle1) + yy * math.sin(angle1)) * freq1 + phase1)
    wave2 = np.cos((xx * math.cos(angle2) + yy * math.sin(angle2)) * freq2 + phase2)
    macro_curl = _norm_std((wave1 * 0.70 + wave2 * 0.30).astype(np.float32))

    # =========================================================================
    # 2. 微細シボ・エンボス
    # =========================================================================
    emboss_relief, emboss_height = _generate_coated_micro_emboss(canvas_h, canvas_w, rng)
    smooth_density = _generate_smooth_field(canvas_h, canvas_w, rng, grid_div=4)

    sheen_field = _norm_std(0.60 * macro_curl + 0.40 * (chin_3d_shading * 50.0))
    sheen_highlight = np.clip(sheen_field - 0.10, 0.0, 2.2) ** 1.5

    # =========================================================================
    # 3. 合成 & 経年劣化の強化倍率適用
    # =========================================================================
    canvas_np = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
    canvas_np[:, :] = base_rgb

    amp = (0.25 + 0.75 * struct_curve)
    grain_amp = amp * (0.75 + 0.25 * tone_grain_mul)

    if not is_dark:
        # 立体構造
        total_struct = chin_3d_shading + outer_bevel + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.15 * amp)

        # 反り（100%では反りによる光沢ムラが倍増）
        curl_scale = 0.012 * eff_s + 0.022 * aging_curve
        canvas_np += macro_curl[:, :, None] * curl_scale
        canvas_np += smooth_density[:, :, None] * (0.006 * amp)

        # 微細シボ
        canvas_np += emboss_relief[:, :, None] * (0.015 * grain_amp)

        # サテン反射（劣化するとツヤは少しマット化・不均一化）
        sheen_rgb = np.array([1.0, 0.99, 0.96], dtype=np.float32)
        sheen_mod = max(0.4, 1.0 - 0.4 * aging_curve)
        canvas_np += sheen_highlight[:, :, None] * sheen_rgb * (0.015 * amp * sheen_mod)

        # ★【劇的強化】外周エッジ＆四隅の酸化・日焼け・黄ばみ (Edge & Corner Oxidation)
        edge_prox = np.exp(-dist_outer / max(14.0, m_side * 0.85))
        corner_prox = (np.exp(-dist_left / (canvas_w * 0.28)) + np.exp(-dist_right / (canvas_w * 0.28))) * (
            np.exp(-dist_top / (canvas_h * 0.28)) + np.exp(-dist_bot / (canvas_h * 0.28))
        )
        # 不均一な日焼けムラ（片側や特定の角が強く日焼けする）
        aging_asym = np.clip(0.60 + 0.55 * _generate_smooth_field(canvas_h, canvas_w, rng, grid_div=3), 0.15, 1.8)
        oxidation_mask = np.clip((edge_prox * 0.60 + corner_prox * 0.55) * aging_asym, 0.0, 2.0)

        # 経年変色トーン（青・緑が強く減衰し、濃厚なセピア・アンバー・飴色へ）
        # 倍率を大幅強化（100%時はしっかりとしたヴィンテージ飴色）
        aging_tint = np.array([-0.035, -0.085, -0.190], dtype=np.float32)
        is_pure_white = (paper_tone["rgb"] == PAPER_TONES["Pure White"]["rgb"])
        aging_scale = (0.35 if is_pure_white else 0.85 * tone_grain_mul) * (0.25 * eff_s + 1.25 * aging_curve)
        canvas_np += oxidation_mask[:, :, None] * aging_tint * aging_scale

        # ★【劇的強化】薬液ポッドの経年化学浸透染み (Chemical Stain from Pod)
        # 100%付近では薬液袋の薬剤が数十年かけて紙に滲み出たような有機的な染みが出る
        pod_stain_tint = np.array([-0.020, -0.050, -0.110], dtype=np.float32)
        pod_bleed_asym = 0.7 + 0.3 * np.sin(x_px / 40.0 + seed)
        canvas_np += (in_chin * (pod_dome_y ** 1.3) * pod_dome_x * pod_bleed_asym)[:, :, None] * pod_stain_tint * (
            (0.20 * eff_s + 1.20 * aging_curve) * tone_grain_mul
        )

        # ★【新設】フォクシング・経年斑点（Foxing / Age Mottling）
        # 70%以上でうっすら、100%で古い紙特有の不均一な有機的黄変斑点
        if aging_curve > 0.15:
            foxing_noise = np.clip(_generate_smooth_field(canvas_h, canvas_w, rng, grid_div=6) - 0.25, 0.0, 2.0)
            foxing_tint = np.array([-0.015, -0.032, -0.065], dtype=np.float32)
            canvas_np += foxing_noise[:, :, None] * foxing_tint * (aging_curve * 0.85 * tone_grain_mul)

    else:
        # Matte Black (黒枠): 100%時はエッジが擦れて白く剥げ、微細な傷・褪色が顕著に
        total_struct = chin_3d_shading + outer_bevel * 0.5 + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.10 * amp)
        canvas_np += macro_curl[:, :, None] * (0.015 * amp)
        canvas_np += emboss_relief[:, :, None] * (0.016 * grain_amp)
        canvas_np += sheen_highlight[:, :, None] * (0.020 * amp)
        # 角や端の擦れ剥げ（Edge Wear & Scuff）
        edge_wear = np.exp(-dist_outer / max(4.0, m_side * 0.25))
        corner_wear = (np.exp(-dist_left / 20.0) + np.exp(-dist_right / 20.0)) * (np.exp(-dist_top / 20.0) + np.exp(-dist_bot / 20.0))
        canvas_np += (edge_wear * 0.6 + corner_wear * 0.8)[:, :, None] * (0.030 * eff_s + 0.080 * aging_curve)

    # =========================================================================
    # 4. 微細繊維・スキャンチリ・経年スクラッチ
    # =========================================================================
    canvas_np = np.clip(canvas_np, 0.0, 1.0)
    detail_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw_det = ImageDraw.Draw(detail_layer)

    # 繊維の数・濃さも aging_curve に応じて増加
    fiber_multiplier = 0.5 + 2.0 * aging_curve
    num_fibers = int(round((canvas_w * canvas_h) / 6000.0 * eff_s * tone_grain_mul * fiber_multiplier))
    for _ in range(num_fibers):
        fx = py_rng.uniform(0, canvas_w - 1)
        fy = py_rng.uniform(0, canvas_h - 1)
        if win_x0 <= fx <= win_x1 and win_y0 <= fy <= win_y1:
            continue
        f_len = py_rng.uniform(2.5, 7.5)
        f_ang = py_rng.uniform(0, math.pi * 2)
        xm = fx + math.cos(f_ang) * (f_len * 0.5) + py_rng.uniform(-1.0, 1.0)
        ym = fy + math.sin(f_ang) * (f_len * 0.5) + py_rng.uniform(-1.0, 1.0)
        fx2 = fx + math.cos(f_ang) * f_len
        fy2 = fy + math.sin(f_ang) * f_len

        if py_rng.random() < 0.65 and not is_dark:
            alpha = int(py_rng.uniform(10, 32) * min(1.5, eff_s + 0.5 * aging_curve))
            col = (130, 110, 85, alpha)
        else:
            alpha = int(py_rng.uniform(12, 36) * min(1.5, eff_s + 0.5 * aging_curve))
            col = (255, 252, 245, alpha)
        draw_det.line([(fx, fy), (xm, ym), (fx2, fy2)], fill=col, width=1)

    # スキャンチリ・フォクシング小点
    num_specks = int(round((canvas_w * canvas_h) / 7500.0 * eff_s * tone_grain_mul * fiber_multiplier))
    for _ in range(num_specks):
        sx = py_rng.randint(0, canvas_w - 1)
        sy = py_rng.randint(0, canvas_h - 1)
        if win_x0 <= sx <= win_x1 and win_y0 <= sy <= win_y1:
            continue
        alpha = int(py_rng.uniform(12, 45) * min(1.5, eff_s + 0.6 * aging_curve))
        col = (115, 95, 75, alpha) if not is_dark else (120, 120, 128, alpha)
        draw_det.point((sx, sy), fill=col)

    detail_layer = detail_layer.filter(ImageFilter.GaussianBlur(radius=0.35))
    det_arr = np.array(detail_layer, dtype=np.float32) / 255.0
    det_a = det_arr[:, :, 3:4]
    canvas_np = canvas_np * (1.0 - det_a) + det_arr[:, :, :3] * det_a

    # =========================================================================
    # 5. 内窓ダイカット断面
    # =========================================================================
    rim_px = max(2, int(round(min(win_w, win_h) * 0.0045)))
    if not is_dark:
        for r in range(1, rim_px + 1):
            w_f = ((rim_px + 1 - r) / rim_px) * 0.038 * amp
            if win_y0 - r >= 0:
                canvas_np[win_y0 - r, win_x0:win_x1, :] -= w_f
            if win_x0 - r >= 0:
                canvas_np[win_y0:win_y1, win_x0 - r, :] -= w_f * 0.85
        for r in range(rim_px):
            w_f = ((rim_px - r) / rim_px) * 0.052 * amp
            if win_y1 + r < canvas_h:
                canvas_np[win_y1 + r, win_x0:win_x1, :] += w_f
            if win_x1 + r < canvas_w:
                canvas_np[win_y0:win_y1, win_x1 + r, :] += w_f * 0.85
    else:
        for r in range(rim_px):
            w_f = ((rim_px - r) / rim_px) * 0.070 * amp
            if win_y1 + r < canvas_h:
                canvas_np[win_y1 + r, win_x0:win_x1, :] += w_f
            if win_x1 + r < canvas_w:
                canvas_np[win_y0:win_y1, win_x1 + r, :] += w_f * 0.85

    return np.clip(canvas_np, 0.0, 1.0), emboss_height


def _composite_text_with_paper_grain(
    pil_canvas: Image.Image,
    text_layer: Image.Image,
    pos: Tuple[int, int],
    emboss_height: np.ndarray,
    texture_strength: float,
) -> None:
    tx, ty = pos
    tw, th = text_layer.size
    ch, cw = emboss_height.shape

    x0 = max(0, tx)
    y0 = max(0, ty)
    x1 = min(cw, tx + tw)
    y1 = min(ch, ty + th)
    if x1 <= x0 or y1 <= y0:
        return

    sub_text = text_layer.crop((x0 - tx, y0 - ty, x1 - tx, y1 - ty))
    t_arr = np.array(sub_text, dtype=np.float32) / 255.0
    sub_h = emboss_height[y0:y1, x0:x1]

    # 100%付近ではインク自体も経年で微かに退色・掠れが進む
    aging_fade = max(0.68, 1.0 - 0.25 * (texture_strength ** 1.5))
    grain_mod = np.clip(1.0 + sub_h * (0.16 * texture_strength), 0.70, 1.10) * aging_fade
    t_arr[:, :, 3] = np.clip(t_arr[:, :, 3] * grain_mod, 0.0, 1.0)

    mod_layer = Image.fromarray((t_arr * 255.0).astype(np.uint8), mode="RGBA")
    pil_canvas.alpha_composite(mod_layer, (x0, y0))


def render_with_new_paper(
    img_np: np.ndarray,
    config: InstantFrameConfig,
    paper_texture_strength: float = 0.75,
) -> np.ndarray:
    preset_data = STYLE_PRESETS.get(config.style_preset, {})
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

    cropped_np = _crop_and_fit_window(img_np, spec["aspect_ratio"], config.pan_x, config.pan_y)
    win_h, win_w, _ = cropped_np.shape
    strength = max(0.0, min(1.0, float(emulation_val) / 100.0))
    emulated_np = _apply_instant_emulation(cropped_np, strength, tone_profile, config.seed)

    s_ref = min(win_w, win_h)
    m_top = max(12, int(round(s_ref * spec["margin_top"])))
    m_bottom = max(36, int(round(s_ref * spec["margin_bottom"])))
    m_side = max(10, int(round(s_ref * spec["margin_sides"])))

    canvas_w = win_w + 2 * m_side
    canvas_h = win_h + m_top + m_bottom

    win_x0, win_y0 = m_side, m_top
    win_x1, win_y1 = win_x0 + win_w, win_y0 + win_h

    canvas_np, emboss_height = generate_scanned_instant_paper(
        canvas_h,
        canvas_w,
        (win_x0, win_y0, win_x1, win_y1),
        paper_tone,
        texture_strength=paper_texture_strength,
        seed=config.seed,
    )

    inner_r = max(2, int(round(s_ref * spec.get("inner_radius", 0.006))))
    window_cutout_mask = Image.new("L", (win_w, win_h), 0)
    draw_cutout = ImageDraw.Draw(window_cutout_mask)
    draw_cutout.rounded_rectangle([0, 0, win_w - 1, win_h - 1], radius=inner_r, fill=255)
    win_cut_arr = np.array(window_cutout_mask, dtype=np.float32) / 255.0

    shadow_depth = max(4, int(round(s_ref * 0.015)))
    shadow_mask = np.ones((win_h, win_w), dtype=np.float32)
    for d in range(shadow_depth):
        t = (shadow_depth - d) / shadow_depth
        shadow_mask[d, :] *= (1.0 - 0.28 * (t ** 1.6))
        shadow_mask[:, d] *= (1.0 - 0.24 * (t ** 1.6))
    for d in range(min(3, shadow_depth)):
        t = (min(3, shadow_depth) - d) / min(3, shadow_depth)
        shadow_mask[-(d + 1), :] *= (1.0 - 0.10 * t)
        shadow_mask[:, -(d + 1)] *= (1.0 - 0.10 * t)

    shadow_pil = Image.fromarray((shadow_mask * 255.0).astype(np.uint8), mode="L")
    shadow_pil = shadow_pil.filter(ImageFilter.GaussianBlur(radius=max(1.0, shadow_depth * 0.32)))
    shadow_soft = np.array(shadow_pil, dtype=np.float32) / 255.0

    emulated_shadowed = emulated_np * shadow_soft[:, :, None]

    alpha_win = win_cut_arr[:, :, None]
    canvas_np[win_y0:win_y1, win_x0:win_x1, :] = (
        canvas_np[win_y0:win_y1, win_x0:win_x1, :] * (1.0 - alpha_win)
        + emulated_shadowed * alpha_win
    )

    outer_r = max(3, int(round(s_ref * spec.get("corner_radius", 0.018))))
    if outer_r > 0 and paper_texture_strength > 0:
        outer_mask = Image.new("L", (canvas_w * 2, canvas_h * 2), 0)
        draw_outer = ImageDraw.Draw(outer_mask)
        draw_outer.rounded_rectangle([0, 0, canvas_w * 2 - 1, canvas_h * 2 - 1], radius=outer_r * 2, fill=255)
        outer_mask = outer_mask.resize((canvas_w, canvas_h), Image.Resampling.LANCZOS)
        outer_arr = np.array(outer_mask, dtype=np.float32) / 255.0
        scanner_bg = np.array([22 / 255.0, 23 / 255.0, 26 / 255.0], dtype=np.float32)
        canvas_np = canvas_np * outer_arr[:, :, None] + scanner_bg * (1.0 - outer_arr[:, :, None])

    resolved_date = resolve_date_string(config.date_string, config.seed)
    caption = config.caption_text.strip()

    canvas_uint8 = (canvas_np * 255.0).astype(np.uint8)
    pil_canvas = Image.fromarray(canvas_uint8, mode="RGB").convert("RGBA")

    chin_y0 = win_y1
    chin_y1 = canvas_h
    chin_h = chin_y1 - chin_y0
    chin_w = canvas_w

    font_norm = FONT_NORM_FACTORS.get(handwriting_style, 1.0)
    base_font_size = max(14, int(round(chin_h * 0.25 * config.font_scale * font_norm)))
    date_font_size = max(11, int(round(base_font_size * 0.78)))

    font_caption = _get_font(handwriting_style, base_font_size)
    font_date = _get_font(handwriting_style, date_font_size)

    if caption:
        layer_caption = _render_handwritten_text_layer(
            caption, font_caption, ink_rgb, ink_profile, seed=config.seed + 11
        )
        if layer_caption:
            tx = int(round((chin_w - layer_caption.width) / 2.0))
            ty = int(round(chin_y0 + (chin_h * 0.38) - (layer_caption.height / 2.0)))
            _composite_text_with_paper_grain(
                pil_canvas, layer_caption, (tx, ty), emboss_height, paper_texture_strength
            )

    if resolved_date:
        layer_date = _render_handwritten_text_layer(
            resolved_date, font_date, ink_rgb, ink_profile, seed=config.seed + 37
        )
        if layer_date:
            dx = int(round(canvas_w - m_side - layer_date.width - max(4, int(s_ref * 0.02))))
            dy = int(round(chin_y1 - max(8, int(chin_h * 0.24)) - layer_date.height))
            _composite_text_with_paper_grain(
                pil_canvas, layer_date, (dx, dy), emboss_height, paper_texture_strength
            )

    final_rgb = pil_canvas.convert("RGB")
    return np.array(final_rgb, dtype=np.float32) / 255.0


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    comfy_output_dir = r"C:\Users\coffe\Documents\ComfyUI\output"
    target_path = os.path.join(comfy_output_dir, r"2026\LoRA\Eleanor\50.png")
    if not os.path.exists(target_path):
        target_path = os.path.join(comfy_output_dir, r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png")

    with Image.open(target_path) as img:
        img = img.convert("RGB")
        img.thumbnail((768, 768), Image.Resampling.LANCZOS)
        img_np = np.array(img, dtype=np.float32) / 255.0

    # 4段階ステップ: 0%, 35%, 70%, 100% (Warm Ivory)
    cfg = InstantFrameConfig(
        style_preset="Classic 70s Square (SX-70)",
        caption_text="木漏れ日の午後、テラスにて",
        date_string="'78 08 14",
        seed=42,
    )

    steps = [0.0, 0.35, 0.70, 1.00]
    board = Image.new("RGB", (1660, 960), (24, 26, 30))
    draw = ImageDraw.Draw(board)
    font_title = _get_font("Traveler Marker (無造作な油性マジック)", 22)
    font_sub = _get_font("Archivist Note (几帳面な記録・万年筆)", 16)

    draw.text((40, 18), "paper_texture (0〜100) 劇的経年変化テスト (0% デジタル枠 -> 35% 新品 -> 70% 標準 -> 100% 極限ヴィンテージ)", fill=(240, 240, 245), font=font_title)

    for idx, s_val in enumerate(steps):
        res_np = render_with_new_paper(img_np, cfg, paper_texture_strength=s_val)
        p_img = Image.fromarray((res_np * 255.0).astype(np.uint8))
        x0 = 40 + idx * 400
        y0 = 60

        tag = "0%: 完全フラット" if s_val == 0.0 else ("35%: 新品スキャン" if s_val == 0.35 else ("70%: 標準保管" if s_val == 0.70 else "100%: 極限ヴィンテージ劣化"))
        draw.text((x0, y0), f"paper_texture = {int(s_val * 100)}% ({tag})", fill=(210, 220, 230), font=font_sub)

        thumb = p_img.copy()
        thumb.thumbnail((365, 430), Image.Resampling.LANCZOS)
        board.paste(thumb, (x0, y0 + 26))

        # 下部拡大ルーペ
        w_c, h_c = p_img.size
        chin_h_crop = int(w_c * 0.48)
        chin_crop = p_img.crop((0, h_c - chin_h_crop, w_c, h_c)).resize((365, 175), Image.Resampling.LANCZOS)
        corner_zoom = p_img.crop((0, h_c - 150, 320, h_c)).resize((365, 170), Image.Resampling.NEAREST)

        zy = y0 + 26 + thumb.height + 20
        board.paste(chin_crop, (x0, zy))
        draw.rectangle([x0, zy, x0 + 365, zy + 175], outline=(85, 90, 100), width=1)
        board.paste(corner_zoom, (x0, zy + 185))
        draw.rectangle([x0, zy + 185, x0 + 365, zy + 355], outline=(85, 90, 100), width=1)

    out_path = os.path.join(assets_dir, "paper_texture_extreme_aging_test.png")
    board.save(out_path, quality=95)
    print(f"Saved extreme aging comparison to: {out_path}")


if __name__ == "__main__":
    main()
