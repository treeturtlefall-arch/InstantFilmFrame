"""
InstantFilmFrame - 印画紙質感 案B（マテリアル感とエイジング劣化の分離）プロトタイプ検証スクリプト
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

import instant_frame
from instant_config import (
    InstantFrameConfig,
    PAPER_TONES,
)


def _generate_scanned_instant_paper_v2(
    canvas_h: int,
    canvas_w: int,
    win_box: Tuple[int, int, int, int],
    paper_tone: Dict[str, Any],
    texture_strength: float,  # 0.0 〜 1.0 (スライダー連動)
    seed: int = 0,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    案B: マテリアル質感（滑らかな工業カード感）と エイジング劣化（黄ばみ・カビ・繊維）を分離した新エンジン
    
    0.0: 完全デジタルフラット枠
    0.30: 【新・初期推奨】滑らかで清潔なポリマー印画紙（ダイカット断面・サテン光沢・アゴ立体感、黄ばみ/カビ/繊維ゼロ）
    0.50: やや落ち着きのある標準印画紙（ごく微細なスキャン感）
    0.75: 自然な経年保管感（わずかな日焼け・微小チリ）
    1.00: 【極限ヴィンテージ】数十年の強い酸化日焼け・薬液浸透染み・フォクシング斑点・反り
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

    # =========================================================================
    # 案B コア設計: カーブの二重分離
    # 1. struct_curve: 物理カードのマテリアル感（立体感・ダイカット・サテン光沢・アゴ構造）
    # 2. aging_curve: 経年劣化（黄ばみ・カビ斑点・薬液染み・波打ち・繊維くず）
    #    eff_s <= 0.40 では完全ゼロ。0.40 を超えて初めて立ち上がる
    # =========================================================================
    struct_curve = eff_s ** 0.85

    if eff_s <= 0.40:
        aging_curve = 0.0
    else:
        aging_curve = ((eff_s - 0.40) / 0.60) ** 2.2

    # 白枠の暗化（グレー化）防止: 0〜40では清潔な白（Pure White）を完全維持
    if not is_dark:
        base_rgb = raw_base_rgb - (0.003 * struct_curve + 0.035 * aging_curve)
    else:
        base_rgb = raw_base_rgb + (0.010 * eff_s)

    y_px = np.arange(canvas_h, dtype=np.float32)[:, None]
    x_px = np.arange(canvas_w, dtype=np.float32)[None, :]
    yy = y_px / max(1.0, float(canvas_h - 1))
    xx = x_px / max(1.0, float(canvas_w - 1))

    # 1. 工業的立体構造 (3D Geometry: 薬液ポッド・外枠プレス)
    chin_y = np.clip((y_px - win_y1) / max(1.0, float(m_bottom)), 0.0, 1.0)
    in_chin = (y_px >= win_y1).astype(np.float32)

    pod_dome_y = np.sin(chin_y * math.pi) ** 1.15
    pod_slope_light = np.cos(chin_y * math.pi) * (np.sin(chin_y * math.pi) ** 0.45) * in_chin

    trap_top_crease = -np.exp(-((chin_y - 0.042) / 0.022) ** 2) * in_chin
    trap_top_ridge = 0.60 * np.exp(-((chin_y - 0.080) / 0.030) ** 2) * in_chin

    seam_jitter_l = rng.uniform(-1.5, 1.5)
    seam_jitter_r = rng.uniform(-1.5, 1.5)
    seam_w = max(2.0, m_side * 0.10)
    crease_l = -np.exp(-((x_px - (win_x0 + seam_jitter_l)) / seam_w) ** 2) + 0.55 * np.exp(
        -((x_px - (win_x0 + seam_jitter_l + seam_w * 0.85)) / seam_w) ** 2
    )
    crease_r = -np.exp(-((x_px - (win_x1 + seam_jitter_r)) / seam_w) ** 2) - 0.55 * np.exp(
        -((x_px - (win_x1 + seam_jitter_r + seam_w * 0.85)) / seam_w) ** 2
    )

    pod_center_norm = (x_px - win_x0) / max(1.0, float(win_w))
    pod_dome_x = np.clip(np.sin(np.clip(pod_center_norm, 0.0, 1.0) * math.pi), 0.0, 1.0) ** 0.6
    pod_bias = 1.0 + rng.uniform(-0.15, 0.15) * (pod_center_norm - 0.5)

    chin_3d_shading = in_chin * (
        0.014 * pod_slope_light * pod_dome_x * pod_bias
        + 0.009 * (pod_dome_y * pod_dome_x - 0.35)
        + 0.013 * (trap_top_crease + trap_top_ridge) * pod_dome_x
        + 0.010 * (crease_l + crease_r) * (pod_dome_y ** 0.6)
    )

    dist_left = x_px
    dist_right = (canvas_w - 1) - x_px
    dist_top = y_px
    dist_bot = (canvas_h - 1) - y_px
    dist_outer = np.minimum(np.minimum(dist_left, dist_right), np.minimum(dist_top, dist_bot))

    outer_bevel = -0.026 * np.exp(-dist_outer / max(1.8, m_side * 0.06))
    seal_pos = max(4.0, m_side * 0.20)
    seal_w = max(1.2, m_side * 0.035)
    heat_seal_line = -0.008 * np.exp(-((dist_outer - seal_pos) / seal_w) ** 2) + 0.006 * np.exp(
        -((dist_outer - (seal_pos + seal_w * 1.1)) / seal_w) ** 2
    )

    dx_win = np.maximum(0.0, np.maximum(win_x0 - x_px, x_px - (win_x1 - 1)))
    dy_win = np.maximum(0.0, np.maximum(win_y0 - y_px, y_px - (win_y1 - 1)))
    dist_from_win = np.hypot(dx_win, dy_win)

    bevel_w = max(2.2, m_side * 0.10)
    win_bevel_shade = -0.013 * np.exp(-dist_from_win / bevel_w) + 0.009 * np.exp(
        -((dist_from_win - bevel_w * 1.25) / (bevel_w * 0.75)) ** 2
    )

    # 2. 紙の反り（うねり・波打ち）: 劣化要素なので aging_curve 連動
    angle1 = rng.uniform(0, math.pi * 2)
    angle2 = angle1 + rng.uniform(1.0, 2.1)
    phase1 = rng.uniform(0, math.pi * 2)
    phase2 = rng.uniform(0, math.pi * 2)
    freq1 = rng.uniform(1.0, 1.6) * math.pi
    freq2 = rng.uniform(1.6, 2.4) * math.pi

    wave1 = np.sin((xx * math.cos(angle1) + yy * math.sin(angle1)) * freq1 + phase1)
    wave2 = np.cos((xx * math.cos(angle2) + yy * math.sin(angle2)) * freq2 + phase2)
    macro_curl = instant_frame._norm_std((wave1 * 0.70 + wave2 * 0.30).astype(np.float32))

    # 3. 滑らかなポリマーコート微細シボ ＆ サテン反射
    emboss_relief, emboss_height = instant_frame._generate_coated_micro_emboss(canvas_h, canvas_w, rng)
    smooth_density = instant_frame._generate_smooth_field(canvas_h, canvas_w, rng, grid_div=4)

    sheen_field = instant_frame._norm_std(0.50 * macro_curl + 0.50 * (chin_3d_shading * 50.0))
    sheen_highlight = np.clip(sheen_field - 0.05, 0.0, 2.0) ** 1.6

    # 4. 合成
    canvas_np = np.zeros((canvas_h, canvas_w, 3), dtype=np.float32)
    canvas_np[:, :] = base_rgb

    # 工業構造の立体感
    amp = 0.30 + 0.70 * struct_curve
    grain_amp = amp * (0.80 + 0.20 * tone_grain_mul)

    if not is_dark:
        total_struct = chin_3d_shading + outer_bevel + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.00 * amp)

        # 反り（エイジング時のみ）
        curl_scale = 0.002 * struct_curve + 0.024 * aging_curve
        canvas_np += macro_curl[:, :, None] * curl_scale
        canvas_np += smooth_density[:, :, None] * (0.003 * struct_curve)

        # ポリマー微細シボ（滑らかで上品なエンボス：以前の 0.015 から 0.008 に抑え、キメの細かさを重視）
        canvas_np += emboss_relief[:, :, None] * (0.008 * grain_amp)

        # サテン光沢ハイライト（清潔で高級感のある反射）
        sheen_rgb = np.array([1.0, 0.99, 0.97], dtype=np.float32)
        sheen_mod = max(0.3, 1.0 - 0.4 * aging_curve)
        canvas_np += sheen_highlight[:, :, None] * sheen_rgb * (0.012 * amp * sheen_mod)

        # 外周エッジ＆四隅の酸化・日焼け・黄ばみ (aging_curve がある場合のみ)
        if aging_curve > 0.001:
            edge_prox = np.exp(-dist_outer / max(14.0, m_side * 0.85))
            corner_prox = (np.exp(-dist_left / (canvas_w * 0.28)) + np.exp(-dist_right / (canvas_w * 0.28))) * (
                np.exp(-dist_top / (canvas_h * 0.28)) + np.exp(-dist_bot / (canvas_h * 0.28))
            )
            aging_asym = np.clip(0.60 + 0.55 * instant_frame._generate_smooth_field(canvas_h, canvas_w, rng, grid_div=3), 0.15, 1.8)
            oxidation_mask = np.clip((edge_prox * 0.60 + corner_prox * 0.55) * aging_asym, 0.0, 2.0)

            aging_tint = np.array([-0.035, -0.085, -0.190], dtype=np.float32)
            is_pure_white = (paper_tone["rgb"] == PAPER_TONES["Pure White"]["rgb"])
            aging_scale = (0.35 if is_pure_white else 0.85 * tone_grain_mul) * (1.30 * aging_curve)
            canvas_np += oxidation_mask[:, :, None] * aging_tint * aging_scale

            # 薬液ポッドの経年化学浸透染み
            pod_stain_tint = np.array([-0.020, -0.050, -0.110], dtype=np.float32)
            pod_bleed_asym = 0.7 + 0.3 * np.sin(x_px / 40.0 + seed)
            canvas_np += (in_chin * (pod_dome_y ** 1.3) * pod_dome_x * pod_bleed_asym)[:, :, None] * pod_stain_tint * (
                1.30 * aging_curve * tone_grain_mul
            )

        # フォクシング・経年斑点 (aging_curve が 0.20 を超えたヴィンテージ領域のみ)
        if aging_curve > 0.20:
            foxing_noise = np.clip(instant_frame._generate_smooth_field(canvas_h, canvas_w, rng, grid_div=6) - 0.25, 0.0, 2.0)
            foxing_tint = np.array([-0.015, -0.032, -0.065], dtype=np.float32)
            canvas_np += foxing_noise[:, :, None] * foxing_tint * (aging_curve * 0.90 * tone_grain_mul)

    else:
        # Matte Black (黒枠)
        total_struct = chin_3d_shading + outer_bevel * 0.5 + heat_seal_line + win_bevel_shade
        canvas_np += total_struct[:, :, None] * (1.00 * amp)
        canvas_np += macro_curl[:, :, None] * (0.005 * struct_curve + 0.015 * aging_curve)
        canvas_np += emboss_relief[:, :, None] * (0.008 * grain_amp)
        canvas_np += sheen_highlight[:, :, None] * (0.015 * amp)
        if aging_curve > 0.001:
            edge_wear = np.exp(-dist_outer / max(4.0, m_side * 0.25))
            corner_wear = (np.exp(-dist_left / 20.0) + np.exp(-dist_right / 20.0)) * (np.exp(-dist_top / 20.0) + np.exp(-dist_bot / 20.0))
            canvas_np += (edge_wear * 0.6 + corner_wear * 0.8)[:, :, None] * (0.080 * aging_curve)

    # 5. 微細繊維・チリ（本数を大幅に抑制し、画用紙感を排除）
    canvas_np = np.clip(canvas_np, 0.0, 1.0)
    
    # 繊維はエイジング劣化時（aging_curve > 0.05）のみごくわずかに発生
    if aging_curve > 0.05:
        detail_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw_det = ImageDraw.Draw(detail_layer)

        # 本数を以前の約 1/8 に抑制
        num_fibers = int(round((canvas_w * canvas_h) / 48000.0 * aging_curve * tone_grain_mul))
        for _ in range(num_fibers):
            fx = py_rng.uniform(0, canvas_w - 1)
            fy = py_rng.uniform(0, canvas_h - 1)
            if win_x0 <= fx <= win_x1 and win_y0 <= fy <= win_y1:
                continue
            f_len = py_rng.uniform(2.0, 4.5)
            f_ang = py_rng.uniform(0, math.pi * 2)
            xm = fx + math.cos(f_ang) * (f_len * 0.5) + py_rng.uniform(-0.5, 0.5)
            ym = fy + math.sin(f_ang) * (f_len * 0.5) + py_rng.uniform(-0.5, 0.5)
            fx2 = fx + math.cos(f_ang) * f_len
            fy2 = fy + math.sin(f_ang) * f_len

            alpha = int(py_rng.uniform(8, 18) * min(1.2, aging_curve))
            col = (130, 110, 85, alpha) if not is_dark else (255, 252, 245, alpha)
            draw_det.line([(fx, fy), (xm, ym), (fx2, fy2)], fill=col, width=1)

        # チリ（スキャナーの微小ダスト）
        num_specks = int(round((canvas_w * canvas_h) / 30000.0 * (0.05 * struct_curve + aging_curve)))
        for _ in range(num_specks):
            sx = py_rng.randint(0, canvas_w - 1)
            sy = py_rng.randint(0, canvas_h - 1)
            if win_x0 <= sx <= win_x1 and win_y0 <= sy <= win_y1:
                continue
            alpha = int(py_rng.uniform(8, 20) * min(1.2, 0.2 * struct_curve + aging_curve))
            col = (115, 95, 75, alpha) if not is_dark else (120, 120, 128, alpha)
            draw_det.point((sx, sy), fill=col)

        detail_layer = detail_layer.filter(ImageFilter.GaussianBlur(radius=0.35))
        det_arr = np.array(detail_layer, dtype=np.float32) / 255.0
        det_a = det_arr[:, :, 3:4]
        canvas_np = canvas_np * (1.0 - det_a) + det_arr[:, :, :3] * det_a

    # 6. 内窓ダイカット断面
    rim_px = max(2, int(round(min(win_w, win_h) * 0.0045)))
    if not is_dark:
        for r in range(1, rim_px + 1):
            w_f = ((rim_px + 1 - r) / rim_px) * 0.035 * amp
            if win_y0 - r >= 0:
                canvas_np[win_y0 - r, win_x0:win_x1, :] -= w_f
            if win_x0 - r >= 0:
                canvas_np[win_y0:win_y1, win_x0 - r, :] -= w_f * 0.85
        for r in range(rim_px):
            w_f = ((rim_px - r) / rim_px) * 0.045 * amp
            if win_y1 + r < canvas_h:
                canvas_np[win_y1 + r, win_x0:win_x1, :] += w_f
            if win_x1 + r < canvas_w:
                canvas_np[win_y0:win_y1, win_x1 + r, :] += w_f * 0.85
    else:
        for r in range(rim_px):
            w_f = ((rim_px - r) / rim_px) * 0.065 * amp
            if win_y1 + r < canvas_h:
                canvas_np[win_y1 + r, win_x0:win_x1, :] += w_f
            if win_x1 + r < canvas_w:
                canvas_np[win_y0:win_y1, win_x1 + r, :] += w_f * 0.85

    return np.clip(canvas_np, 0.0, 1.0), emboss_height


if __name__ == "__main__":
    from instant_frame import render_instant_film_frame
    
    # テスト画像（美しい人物・夕暮れポートレート風グラデーション）
    w, h = 600, 800
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for y in range(h):
        for x in range(w):
            arr[y, x, 0] = 0.88 - 0.22 * (y / h)
            arr[y, x, 1] = 0.72 + 0.12 * (x / w)
            arr[y, x, 2] = 0.68 + 0.22 * (y / h)
    
    out_dir = os.path.join(base_dir, "assets", "investigation_v2")
    os.makedirs(out_dir, exist_ok=True)
    
    test_levels = [0, 30, 50, 70, 100]
    results_v1 = []
    results_v2 = []
    
    orig_generator = instant_frame._generate_scanned_instant_paper
    
    print("Generating v1 (current) vs v2 (proposed) comparison...")
    for lvl in test_levels:
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            paper_tone="Pure White",
            paper_texture=lvl,
            emulation_strength=50,
            caption_text="Tokyo Sunset Cafe",
            date_string="'98 08 15",
            handwriting_style="Diary Pen (丁寧な日常ボールペン)",
            ink_color="Ballpoint Blue",
            seed=42,
        )
        
        # 1. v1 (現行)
        instant_frame._generate_scanned_instant_paper = orig_generator
        out_v1, _, _, _ = render_instant_film_frame(arr, cfg)
        pil_v1 = Image.fromarray((np.clip(out_v1, 0.0, 1.0) * 255).astype(np.uint8))
        results_v1.append(pil_v1)
        pil_v1.save(os.path.join(out_dir, f"v1_tex_{lvl}.png"))
        
        # 2. v2 (案B: モンキーパッチ)
        instant_frame._generate_scanned_instant_paper = _generate_scanned_instant_paper_v2
        out_v2, _, _, _ = render_instant_film_frame(arr, cfg)
        pil_v2 = Image.fromarray((np.clip(out_v2, 0.0, 1.0) * 255).astype(np.uint8))
        results_v2.append(pil_v2)
        pil_v2.save(os.path.join(out_dir, f"v2_tex_{lvl}.png"))

    # 復元
    instant_frame._generate_scanned_instant_paper = orig_generator

    card_w, card_h = results_v1[0].size
    
    # 2段 × 5列 の大型比較シート (上段: v1現行, 下段: v2案B)
    sheet_w = card_w * len(test_levels)
    sheet_h = card_h * 2 + 120
    sheet = Image.new("RGB", (sheet_w, sheet_h), (20, 21, 24))
    draw = ImageDraw.Draw(sheet)
    
    for i, lvl in enumerate(test_levels):
        x = i * card_w
        tag = " (Current Default)" if lvl == 70 else (" (Proposed Default)" if lvl == 30 else "")
        draw.text((x + 15, 12), f"paper_texture = {lvl}{tag}", fill=(240, 240, 240))
        
        # v1
        sheet.paste(results_v1[i], (x, 40))
        # v2
        sheet.paste(results_v2[i], (x, 40 + card_h + 35))
        
    draw.text((15, 40 + card_h + 12), "▼ v2 (Proposed 案B: Material & Aging Separated)", fill=(100, 215, 255))
    draw.text((15, 26), "▲ v1 (Current: Over-Grunge)", fill=(255, 140, 100))
    
    sheet.save(os.path.join(out_dir, "v1_vs_v2_comparison_sheet.png"))
    print("Saved comparison sheet: assets/investigation_v2/v1_vs_v2_comparison_sheet.png")
    
    # アゴ部分のクローズアップシート
    crop_w, crop_h = 320, 260
    chin_y = int(card_h * 0.74)
    chin_x = int(card_w * 0.12)
    
    chin_sheet = Image.new("RGB", (crop_w * len(test_levels), crop_h * 2 + 80), (20, 21, 24))
    draw_chin = ImageDraw.Draw(chin_sheet)
    
    for i, lvl in enumerate(test_levels):
        x = i * crop_w
        c_v1 = results_v1[i].crop((chin_x, chin_y, chin_x + crop_w, chin_y + crop_h))
        c_v2 = results_v2[i].crop((chin_x, chin_y, chin_x + crop_w, chin_y + crop_h))
        
        chin_sheet.paste(c_v1, (x, 30))
        chin_sheet.paste(c_v2, (x, 30 + crop_h + 20))
        draw_chin.text((x + 10, 8), f"tex={lvl}", fill=(230, 230, 230))
        
    draw_chin.text((10, 30 + crop_h + 4), "v2 案B (Smooth & Clean)", fill=(100, 215, 255))
    chin_sheet.save(os.path.join(out_dir, "v1_vs_v2_chin_closeup.png"))
    print("Saved chin closeup: assets/investigation_v2/v1_vs_v2_chin_closeup.png")
    
    # 統計出力
    print("\n--- Statistics Comparison (Side Margin Pure White) ---")
    for lvl, p1, p2 in zip(test_levels, results_v1, results_v2):
        a1 = np.array(p1, dtype=np.float32)
        a2 = np.array(p2, dtype=np.float32)
        
        # 左余白パッチ
        patch1 = a1[int(card_h * 0.4):int(card_h * 0.6), 2:int(card_w * 0.06), :]
        patch2 = a2[int(card_h * 0.4):int(card_h * 0.6), 2:int(card_w * 0.06), :]
        
        m1 = patch1.mean(axis=(0, 1)).round(1)
        m2 = patch2.mean(axis=(0, 1)).round(1)
        s1 = patch1.std(axis=(0, 1)).round(2)
        s2 = patch2.std(axis=(0, 1)).round(2)
        
        print(f"tex = {lvl:3d}:")
        print(f"  v1 (現行): RGB={m1}, std={s1}")
        print(f"  v2 (案B) : RGB={m2}, std={s2}")
