"""
InstantFilmFrame - 印画紙（ポラロイド/チェキ枠）のリアルスキャン質感プロトタイプ検証スクリプト (v2)
画用紙のような粗い雲ムラではなく、本物のポラロイド/チェキ特有の
「緻密なポリマーコート微細シボ（シルク/リネンエンボス）＋ 滑らかな工業的立体構造（薬液ポッド膨らみ・圧着シーム・ダイカット断面）＋ 滑らかな経年エッジ酸化」を再現。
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
    render_instant_film_frame,
    _crop_and_fit_window,
    _apply_instant_emulation,
    _get_font,
    _render_handwritten_text_layer,
)


def _norm_std(arr: np.ndarray) -> np.ndarray:
    """配列を平均0・標準偏差1.0に正規化するヘルパー"""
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
    """大域的な滑らかフィールド生成（ブロッチ感のない超低周波グラデーション用）"""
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
    """
    ポラロイド/チェキの「ポリマーコート紙・シルク/リネン微細エンボス」を生成する。
    画用紙のような大きな塊ムラではなく、1.2〜2.5px周期の緻密で上品な微細シボと、
    微かな紙繊維の方向性（異方性マイクロファイバー）を返す。
    Returns:
        emboss_relief: スキャナ斜光による微細シボの陰影 (平均0, std 1.0)
        emboss_height: 微細シボの高さマップ (インクかすれ変調等に利用)
    """
    # 1. 1.5pxスケールの緻密な等方性マットシボ (Fine Polymer Stipple)
    hs1, ws1 = max(16, int(h * 0.72)), max(16, int(w * 0.72))
    n1 = rng.normal(0.0, 1.0, (hs1, ws1)).astype(np.float32)
    p1 = Image.fromarray(np.clip((n1 / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    stipple_fine = _norm_std(np.array(p1.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    # 2. 2.8pxスケールの極細シルクシボ (Subtle Silk Grain)
    hs2, ws2 = max(12, int(h * 0.42)), max(12, int(w * 0.42))
    n2 = rng.normal(0.0, 1.0, (hs2, ws2)).astype(np.float32)
    p2 = Image.fromarray(np.clip((n2 / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    stipple_mid = _norm_std(np.array(p2.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32))

    # 3. 縦横の極細繊維織り目（Linen Micro-Weave: 周期が細かく、塊にならない）
    hx, wx = max(16, int(h * 0.80)), max(16, int(w * 0.25))
    nx = rng.normal(0.0, 1.0, (hx, wx)).astype(np.float32)
    px = Image.fromarray(np.clip((nx / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    weave_h = _norm_std(np.array(px.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    hy, wy = max(16, int(h * 0.25)), max(16, int(w * 0.80))
    ny = rng.normal(0.0, 1.0, (hy, wy)).astype(np.float32)
    py = Image.fromarray(np.clip((ny / 5.5 + 0.5) * 255.0, 0, 255).astype(np.uint8), mode="L")
    weave_v = _norm_std(np.array(py.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32))

    # ごく淡い 8px スケールの下地繊維（強すぎると画用紙になるため 15% のみに抑える）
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

    # スキャナ光源（左上方向 + Seed微小ゆらぎ）によるバンプ陰影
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
    現実のポラロイド/チェキの印画紙枠をフラットベッドスキャナでスキャンしたような
    物理質感キャンバス (canvas_h, canvas_w, 3) float32 [0.0, 1.0] と
    微細エンボス高さマップ (canvas_h, canvas_w) を生成する。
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
    tone_grain_mul = float(paper_tone.get("grain", 2.0)) / 2.0  # 0.75 (Pure White) 〜 1.5 (Aged Vintage)

    eff_s = float(np.clip(texture_strength, 0.0, 1.0))
    if eff_s <= 0.001:
        flat = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
        flat[:, :] = raw_base_rgb
        return flat, np.zeros((canvas_h, canvas_w), dtype=np.float32)

    # ハイライト（シボ頂点の反射・断面の光）が白飛びしないためのわずかなヘッドルーム
    if not is_dark:
        base_rgb = raw_base_rgb - (0.016 * eff_s)
    else:
        base_rgb = raw_base_rgb + (0.010 * eff_s)

    y_px = np.arange(canvas_h, dtype=np.float32)[:, None]
    x_px = np.arange(canvas_w, dtype=np.float32)[None, :]
    yy = y_px / max(1.0, float(canvas_h - 1))
    xx = x_px / max(1.0, float(canvas_w - 1))

    # =========================================================================
    # 1. インスタントフィルム固有の工業的 3D 構造 (Clean Structural 3D Geometry)
    # =========================================================================
    # (A) 下部「顎 (Chin)」の現像薬液ポッドの枕状膨らみ (Developer Pod Pillow)
    chin_y = np.clip((y_px - win_y1) / max(1.0, float(m_bottom)), 0.0, 1.0)
    in_chin = (y_px >= win_y1).astype(np.float32)

    # 薬液ポッドの滑らかなドーム断面
    pod_dome_y = np.sin(chin_y * math.pi) ** 1.15
    # 上方スキャナ光に対するドームの滑らかな陰影（上半分がほんのり明るく、下端に向かって落ちる）
    pod_slope_light = np.cos(chin_y * math.pi) * (np.sin(chin_y * math.pi) ** 0.45) * in_chin

    # 窓直下（顎の上端 4% 付近）の薬液トラップ圧着ライン（シャープで薄いプレス筋）
    trap_top_crease = -np.exp(-((chin_y - 0.042) / 0.022) ** 2) * in_chin
    trap_top_ridge = 0.60 * np.exp(-((chin_y - 0.080) / 0.030) ** 2) * in_chin

    # 顎の左右（窓の左右端の延長線上付近）にある薬液トラップ左右端の縦圧着シーム (Vertical Trap Seams)
    seam_jitter_l = rng.uniform(-1.8, 1.8)
    seam_jitter_r = rng.uniform(-1.8, 1.8)
    seam_w = max(2.0, m_side * 0.10)
    crease_l = -np.exp(-((x_px - (win_x0 + seam_jitter_l)) / seam_w) ** 2) + 0.55 * np.exp(
        -((x_px - (win_x0 + seam_jitter_l + seam_w * 0.85)) / seam_w) ** 2
    )
    crease_r = -np.exp(-((x_px - (win_x1 + seam_jitter_r)) / seam_w) ** 2) - 0.55 * np.exp(
        -((x_px - (win_x1 + seam_jitter_r + seam_w * 0.85)) / seam_w) ** 2
    )

    pod_center_norm = (x_px - win_x0) / max(1.0, float(win_w))
    pod_dome_x = np.clip(np.sin(np.clip(pod_center_norm, 0.0, 1.0) * math.pi), 0.0, 1.0) ** 0.6
    # Seedによる薬液展開圧力のわずかな非対称性（滑らかな左右・上下バランス変化）
    pod_bias = 1.0 + rng.uniform(-0.20, 0.20) * (pod_center_norm - 0.5)

    chin_3d_shading = in_chin * (
        0.018 * pod_slope_light * pod_dome_x * pod_bias
        + 0.012 * (pod_dome_y * pod_dome_x - 0.35)
        + 0.016 * (trap_top_crease + trap_top_ridge) * pod_dome_x
        + 0.014 * (crease_l + crease_r) * (pod_dome_y ** 0.6)
    )

    # (B) 外周のヒートシール（熱圧着）境界線とカード断面ベベル
    dist_left = x_px
    dist_right = (canvas_w - 1) - x_px
    dist_top = y_px
    dist_bot = (canvas_h - 1) - y_px
    dist_outer = np.minimum(np.minimum(dist_left, dist_right), np.minimum(dist_top, dist_bot))

    # 外周 0〜4px の断面の丸み陰影
    outer_bevel = -0.032 * np.exp(-dist_outer / max(1.8, m_side * 0.06))
    # 外周から 20% 内側にある熱圧着シールライン（薄いプレス筋）
    seal_pos = max(4.0, m_side * 0.20)
    seal_w = max(1.2, m_side * 0.035)
    heat_seal_line = -0.011 * np.exp(-((dist_outer - seal_pos) / seal_w) ** 2) + 0.008 * np.exp(
        -((dist_outer - (seal_pos + seal_w * 1.1)) / seal_w) ** 2
    )

    # (C) 内窓（ダイカット開口部）周囲のプレス沈み込み（Die-cut Lip Bevel）
    dx_win = np.maximum(0.0, np.maximum(win_x0 - x_px, x_px - (win_x1 - 1)))
    dy_win = np.maximum(0.0, np.maximum(win_y0 - y_px, y_px - (win_y1 - 1)))
    dist_from_win = np.hypot(dx_win, dy_win)

    bevel_w = max(2.2, m_side * 0.10)
    win_bevel_shade = -0.015 * np.exp(-dist_from_win / bevel_w) + 0.010 * np.exp(
        -((dist_from_win - bevel_w * 1.25) / (bevel_w * 0.75)) ** 2
    )

    # (D) スキャン時の「カード全体の緩やかな反り (Macro Paper Curl / Wave)」(Seed連動)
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
    # 2. ポリマーコート紙の微細エンボス・シボ (Micro-Linen / Satin Emboss)
    # =========================================================================
    emboss_relief, emboss_height = _generate_coated_micro_emboss(canvas_h, canvas_w, rng)

    # 大域的なごく滑らかな紙の厚みゆらぎ（画用紙にならないよう grid_div=3.5 の大周期のみ）
    smooth_density = _generate_smooth_field(canvas_h, canvas_w, rng, grid_div=4)

    # コート紙特有のサテン・スペキュラ反射 (Satin Sheen)
    sheen_field = _norm_std(0.60 * macro_curl + 0.40 * (chin_3d_shading * 50.0))
    sheen_highlight = np.clip(sheen_field - 0.10, 0.0, 2.2) ** 1.5

    # =========================================================================
    # 3. 合成（清潔感のある工業印画紙からヴィンテージ経年までスライダーで連続制御）
    # =========================================================================
    canvas_np = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
    canvas_np[:, :] = base_rgb

    amp = (0.30 + 0.70 * eff_s)
    grain_amp = amp * (0.75 + 0.25 * tone_grain_mul)

    if not is_dark:
        # 1) 構造的立体感（顎の薬液ポッド膨らみ・圧着シーム・外周シール・窓ベベル）
        total_struct = chin_3d_shading + outer_bevel + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.10 * amp)

        # 2) カードの反り（Macro Curl）による滑らかなスキャナ明暗グラデーション
        canvas_np += macro_curl[:, :, None] * (0.013 * amp)
        canvas_np += smooth_density[:, :, None] * (0.006 * amp)

        # 3) 緻密な微細シボ（Micro-Linen / Stipple Emboss）
        # 画用紙のような大きなシミではなく、拡大したときに繊維とマットコートの粒子がシャープに見える
        canvas_np += emboss_relief[:, :, None] * (0.014 * grain_amp)

        # 4) コート紙のサテン反射ハイライト (Satin Sheen)
        sheen_rgb = np.array([1.0, 0.99, 0.96], dtype=np.float32)
        canvas_np += sheen_highlight[:, :, None] * sheen_rgb * (0.014 * amp)

        # 5) 外周エッジ＆四隅の滑らかな酸化・経年黄ばみ (Smooth Edge & Corner Oxidation)
        edge_prox = np.exp(-dist_outer / max(12.0, m_side * 0.75))
        corner_prox = (np.exp(-dist_left / (canvas_w * 0.25)) + np.exp(-dist_right / (canvas_w * 0.25))) * (
            np.exp(-dist_top / (canvas_h * 0.25)) + np.exp(-dist_bot / (canvas_h * 0.25))
        )
        # Seedによる非対称バランス（大周期で滑らかにどの角・辺がより日焼けしているか変化）
        aging_asym = np.clip(0.55 + 0.50 * _generate_smooth_field(canvas_h, canvas_w, rng, grid_div=3), 0.15, 1.5)
        oxidation_mask = np.clip((edge_prox * 0.55 + corner_prox * 0.45) * aging_asym, 0.0, 1.4)

        aging_tint = np.array([-0.008, -0.026, -0.062], dtype=np.float32)
        is_pure_white = (paper_tone["rgb"] == PAPER_TONES["Pure White"]["rgb"])
        aging_scale = (eff_s ** 1.2) * (0.35 if is_pure_white else 0.95 * tone_grain_mul)
        canvas_np += oxidation_mask[:, :, None] * aging_tint * aging_scale

        # 6) 顎（薬液ポッド）内部からのごく淡く滑らかな化学浸透トーン
        pod_stain = np.array([-0.003, -0.010, -0.024], dtype=np.float32)
        canvas_np += (in_chin * pod_dome_y * pod_dome_x)[:, :, None] * pod_stain * (0.45 * eff_s * tone_grain_mul)

    else:
        # Matte Black (黒枠)
        total_struct = chin_3d_shading + outer_bevel * 0.5 + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.10 * amp)
        canvas_np += macro_curl[:, :, None] * (0.015 * amp)
        canvas_np += emboss_relief[:, :, None] * (0.016 * grain_amp)
        canvas_np += sheen_highlight[:, :, None] * (0.020 * amp)
        edge_prox = np.exp(-dist_outer / max(6.0, m_side * 0.35))
        canvas_np += edge_prox[:, :, None] * (0.024 * eff_s)

    # =========================================================================
    # 4. ミクロなスキャンディテール (極細セルロース繊維 ＆ 微小スキャンチリ) (Seed連動)
    # =========================================================================
    canvas_np = np.clip(canvas_np, 0.0, 1.0)
    detail_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw_det = ImageDraw.Draw(detail_layer)

    # ごく控えめでリアルな微細繊維（数を厳選し、汚れに見えない繊細なレベルに制御）
    num_fibers = int(round((canvas_w * canvas_h) / 7500.0 * eff_s * tone_grain_mul))
    for _ in range(num_fibers):
        fx = py_rng.uniform(0, canvas_w - 1)
        fy = py_rng.uniform(0, canvas_h - 1)
        if win_x0 <= fx <= win_x1 and win_y0 <= fy <= win_y1:
            continue
        f_len = py_rng.uniform(2.0, 5.5)
        f_ang = py_rng.uniform(0, math.pi * 2)
        xm = fx + math.cos(f_ang) * (f_len * 0.5) + py_rng.uniform(-0.8, 0.8)
        ym = fy + math.sin(f_ang) * (f_len * 0.5) + py_rng.uniform(-0.8, 0.8)
        fx2 = fx + math.cos(f_ang) * f_len
        fy2 = fy + math.sin(f_ang) * f_len

        if py_rng.random() < 0.65 and not is_dark:
            alpha = int(py_rng.uniform(8, 20) * eff_s)
            col = (140, 126, 108, alpha)
        else:
            alpha = int(py_rng.uniform(10, 24) * eff_s)
            col = (255, 254, 250, alpha)
        draw_det.line([(fx, fy), (xm, ym), (fx2, fy2)], fill=col, width=1)

    # スキャナガラス上の極小チリ・ピンホール
    num_specks = int(round((canvas_w * canvas_h) / 9000.0 * eff_s * tone_grain_mul))
    for _ in range(num_specks):
        sx = py_rng.randint(0, canvas_w - 1)
        sy = py_rng.randint(0, canvas_h - 1)
        if win_x0 <= sx <= win_x1 and win_y0 <= sy <= win_y1:
            continue
        alpha = int(py_rng.uniform(10, 28) * eff_s)
        col = (130, 118, 102, alpha) if not is_dark else (110, 110, 116, alpha)
        draw_det.point((sx, sy), fill=col)

    detail_layer = detail_layer.filter(ImageFilter.GaussianBlur(radius=0.35))
    det_arr = np.array(detail_layer, dtype=np.float32) / 255.0
    det_a = det_arr[:, :, 3:4]
    canvas_np = canvas_np * (1.0 - det_a) + det_arr[:, :, :3] * det_a

    # =========================================================================
    # 5. 内窓のダイカット断面ハイライト＆ベベルシャドウ (Die-cut Window Rim)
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
    """
    手書き文字レイヤーを紙面に合成する際、印画紙の微細シボ（凹部・凸部）に応じて
    インクの乗り・微細なかすれを変調し、文字が紙の上に浮いて見えるのを防ぐ。
    """
    tx, ty = pos
    tw, th = text_layer.size
    ch, cw = emboss_height.shape

    # キャンバス範囲内のクリップ計算
    x0 = max(0, tx)
    y0 = max(0, ty)
    x1 = min(cw, tx + tw)
    y1 = min(ch, ty + th)
    if x1 <= x0 or y1 <= y0:
        return

    sub_text = text_layer.crop((x0 - tx, y0 - ty, x1 - tx, y1 - ty))
    t_arr = np.array(sub_text, dtype=np.float32) / 255.0
    sub_h = emboss_height[y0:y1, x0:x1]

    # 紙の微細な谷（sub_h < 0）ではわずかにインクが薄くなり、山ではしっかり乗る効果
    grain_mod = np.clip(1.0 + sub_h * (0.14 * texture_strength), 0.72, 1.08)
    t_arr[:, :, 3] = np.clip(t_arr[:, :, 3] * grain_mod, 0.0, 1.0)

    mod_layer = Image.fromarray((t_arr * 255.0).astype(np.uint8), mode="RGBA")
    pil_canvas.alpha_composite(mod_layer, (x0, y0))


def render_with_new_paper(
    img_np: np.ndarray,
    config: InstantFrameConfig,
    paper_texture_strength: float = 0.75,
) -> np.ndarray:
    """
    新・物理スキャン印画紙エンジンを組み込んだレンダリング関数。
    """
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

    # Stage 1 & 2
    cropped_np = _crop_and_fit_window(img_np, spec["aspect_ratio"], config.pan_x, config.pan_y)
    win_h, win_w, _ = cropped_np.shape
    strength = max(0.0, min(1.0, float(emulation_val) / 100.0))
    emulated_np = _apply_instant_emulation(cropped_np, strength, tone_profile, config.seed)

    # Stage 3: 新・物理スキャン印画紙キャンバス生成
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

    # 内窓のダイカット角丸マスク + 2層落ち影（密着アンブラ + 拡散ペナンブラ）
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

    # 紙枠と写真窓を角丸マスクでスムーズにブレンド
    alpha_win = win_cut_arr[:, :, None]
    canvas_np[win_y0:win_y1, win_x0:win_x1, :] = (
        canvas_np[win_y0:win_y1, win_x0:win_x1, :] * (1.0 - alpha_win)
        + emulated_shadowed * alpha_win
    )

    # 外枠のダイカット角丸処理 (コーナーにごく自然な丸みとスキャン背景境界の立体感を与える)
    outer_r = max(3, int(round(s_ref * spec.get("corner_radius", 0.018))))
    if outer_r > 0 and paper_texture_strength > 0:
        outer_mask = Image.new("L", (canvas_w * 2, canvas_h * 2), 0)
        draw_outer = ImageDraw.Draw(outer_mask)
        draw_outer.rounded_rectangle([0, 0, canvas_w * 2 - 1, canvas_h * 2 - 1], radius=outer_r * 2, fill=255)
        outer_mask = outer_mask.resize((canvas_w, canvas_h), Image.Resampling.LANCZOS)
        outer_arr = np.array(outer_mask, dtype=np.float32) / 255.0
        # 角丸の外側はダークなスキャナマット背景色 (RGB: 22, 23, 26) へ自然に落とす
        scanner_bg = np.array([22 / 255.0, 23 / 255.0, 26 / 255.0], dtype=np.float32)
        canvas_np = canvas_np * outer_arr[:, :, None] + scanner_bg * (1.0 - outer_arr[:, :, None])

    # Stage 4: 手書き文字合成（印画紙の微細シボと連動）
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


def load_test_image(max_size: int = 800) -> np.ndarray:
    comfy_output_dir = r"C:\Users\coffe\Documents\ComfyUI\output"
    candidates = [
        os.path.join(comfy_output_dir, r"2026\LoRA\Eleanor\50.png"),
        os.path.join(comfy_output_dir, r"Date_Novel_Eleanor\01\2026-02-26-093028__437293161915888.png"),
    ]
    for p in candidates:
        if os.path.exists(p):
            with Image.open(p) as img:
                img = img.convert("RGB")
                if max(img.size) > max_size:
                    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                return np.array(img, dtype=np.float32) / 255.0
    arr = np.zeros((640, 640, 3), dtype=np.float32)
    arr[:, :] = (0.4, 0.5, 0.6)
    return arr


def main():
    assets_dir = os.path.join(base_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    img_np = load_test_image(max_size=800)

    cfg_ivory = InstantFrameConfig(
        style_preset="Classic 70s Square (SX-70)",
        caption_text="木漏れ日の午後、テラスにて",
        date_string="'78 08 14",
        seed=42,
    )
    cfg_white = InstantFrameConfig(
        style_preset="Nostalgic 90s Snap (600)",
        caption_text="いつもの帰り道、夕暮れ前の風",
        date_string="'94 07 20",
        seed=42,
    )

    # 1. Before (現行) vs After (新・スキャン印画紙) の生成
    before_ivory_np, _, _, _ = render_instant_film_frame(img_np, cfg_ivory)
    after_ivory_np = render_with_new_paper(img_np, cfg_ivory, paper_texture_strength=0.80)

    before_white_np, _, _, _ = render_instant_film_frame(img_np, cfg_white)
    after_white_np = render_with_new_paper(img_np, cfg_white, paper_texture_strength=0.80)

    pil_before_ivory = Image.fromarray((before_ivory_np * 255.0).astype(np.uint8))
    pil_after_ivory = Image.fromarray((after_ivory_np * 255.0).astype(np.uint8))
    pil_before_white = Image.fromarray((before_white_np * 255.0).astype(np.uint8))
    pil_after_white = Image.fromarray((after_white_np * 255.0).astype(np.uint8))

    # --- 比較シート 1: Before vs After + アスペクト比正確な 200% ルーペ拡大 ---
    w_card, h_card = pil_after_ivory.size
    # 下部余白（左端〜薬液ポッド圧着シーム〜窓下端境界）の 180x160 領域を 2倍 (360x320) に拡大
    crop_w, crop_h = 200, 178
    crop_x0 = 0
    crop_y0 = h_card - crop_h
    crop_box = (crop_x0, crop_y0, crop_x0 + crop_w, crop_y0 + crop_h)

    board_w = 1660
    board_h = 980
    board = Image.new("RGB", (board_w, board_h), (24, 26, 30))
    draw = ImageDraw.Draw(board)
    font_title = _get_font("Traveler Marker (無造作な油性マジック)", 22)
    font_sub = _get_font("Archivist Note (几帳面な記録・万年筆)", 16)

    items = [
        ("BEFORE: 現行 (Pure White / 600)", pil_before_white, 40, 55),
        ("AFTER: 新・スキャン印画紙 (Pure White / 600)", pil_after_white, 435, 55),
        ("BEFORE: 現行 (Warm Ivory / SX-70)", pil_before_ivory, 855, 55),
        ("AFTER: 新・スキャン印画紙 (Warm Ivory / SX-70)", pil_after_ivory, 1250, 55),
    ]

    for label, p_img, x0, y0 in items:
        draw.text((x0, y0 - 30), label, fill=(235, 235, 240), font=font_sub)
        thumb = p_img.copy()
        thumb.thumbnail((360, 440), Image.Resampling.LANCZOS)
        board.paste(thumb, (x0, y0))

        # 拡大ルーペ (アスペクト比1:1維持で 1.8倍拡大)
        cropped = p_img.crop(crop_box).resize((360, 320), Image.Resampling.NEAREST)
        zy = y0 + thumb.height + 45
        draw.text((x0, zy - 26), "▲ 左下コーナー・窓境界・余白シボ拡大 (Zoom)", fill=(185, 195, 210), font=font_sub)
        board.paste(cropped, (x0, zy))
        draw.rectangle([x0, zy, x0 + 360, zy + 320], outline=(85, 90, 100), width=1)

    out1 = os.path.join(assets_dir, "paper_texture_before_after.png")
    board.save(out1, quality=95)
    print(f"Saved Before/After comparison to: {out1}")

    # --- 比較シート 2: スライダー連動 (0% / 35% / 70% / 100%) と Seed 個体差比較 ---
    board2 = Image.new("RGB", (1660, 940), (24, 26, 30))
    draw2 = ImageDraw.Draw(board2)

    draw2.text((40, 18), "1. スライダー連動による印画紙質感・経年コンディション変化 (0% -> 35% -> 70% -> 100%)", fill=(240, 240, 245), font=font_title)
    strengths = [0.0, 0.35, 0.70, 1.00]
    for idx, s_val in enumerate(strengths):
        res_np = render_with_new_paper(img_np, cfg_ivory, paper_texture_strength=s_val)
        p_img = Image.fromarray((res_np * 255.0).astype(np.uint8))
        x0 = 40 + idx * 400
        y0 = 60
        draw2.text((x0, y0), f"Slider: {int(s_val * 100)}%", fill=(210, 220, 230), font=font_sub)
        thumb = p_img.copy()
        thumb.thumbnail((365, 430), Image.Resampling.LANCZOS)
        board2.paste(thumb, (x0, y0 + 26))

    draw2.text((40, 535), "2. Seed値による個体差 (紙の反り・エッジ日焼けの偏り・薬液ポッド圧着・微細繊維のランダム変化)", fill=(240, 240, 245), font=font_title)
    seeds = [101, 202, 303, 404]
    for idx, sd in enumerate(seeds):
        cfg_s = InstantFrameConfig(
            style_preset="Classic 70s Square (SX-70)",
            caption_text=f"Polaroid Scan Seed #{sd}",
            date_string="'78 08 14",
            seed=sd,
        )
        res_np = render_with_new_paper(img_np, cfg_s, paper_texture_strength=0.90)
        p_img = Image.fromarray((res_np * 255.0).astype(np.uint8))
        w_c, h_c = p_img.size
        # 下部全体（窓下端〜顎全体）を正確なアスペクト比でクロップして並べる
        chin_h_crop = int(w_c * 0.48)
        chin_crop = p_img.crop((0, h_c - chin_h_crop, w_c, h_c)).resize((365, 175), Image.Resampling.LANCZOS)
        # さらに左下圧着部の等倍ルーペ
        corner_zoom = p_img.crop((0, h_c - 150, 320, h_c)).resize((365, 170), Image.Resampling.NEAREST)

        x0 = 40 + idx * 400
        y0 = 578
        draw2.text((x0, y0), f"Seed = {sd} (下部全体 + 左下拡大)", fill=(210, 220, 230), font=font_sub)
        board2.paste(chin_crop, (x0, y0 + 26))
        draw2.rectangle([x0, y0 + 26, x0 + 365, y0 + 26 + 175], outline=(85, 90, 100), width=1)
        board2.paste(corner_zoom, (x0, y0 + 26 + 185))
        draw2.rectangle([x0, y0 + 26 + 185, x0 + 365, y0 + 26 + 355], outline=(85, 90, 100), width=1)

    out2 = os.path.join(assets_dir, "paper_texture_slider_and_seeds.png")
    board2.save(out2, quality=95)
    print(f"Saved Slider & Seed comparison to: {out2}")


if __name__ == "__main__":
    main()
