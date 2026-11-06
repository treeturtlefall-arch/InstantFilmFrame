"""
InstantFilmFrame - 単体テストスイート
"""
import unittest
import numpy as np
import os
import sys

# Add root directory to sys.path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import (
    InstantFrameConfig,
    FRAME_FORMATS,
    FRAME_SPECS,
    FILM_TONES,
    PAPER_TONES,
    INK_COLORS,
    INK_COLOR_ALIASES,
    resolve_ink_key,
    get_ink_color_rgb,
    HANDWRITING_FONTS,
    ALL_AVAILABLE_FONTS,
    STYLE_FONT_GROUPS,
    get_font_norm_factor,
    resolve_date_string,
    resolve_handwriting_font,
)
from instant_frame import (
    render_instant_film_frame,
    _crop_and_fit_window,
    _apply_instant_emulation,
    _measure_text_width,
)


class TestInstantFilmFrame(unittest.TestCase):
    def setUp(self):
        # 128x128 のダミー画像 (float32 [0.0, 1.0])
        self.dummy_img = np.full((128, 128, 3), 0.5, dtype=np.float32)

    def test_resolve_date_string(self):
        self.assertEqual(resolve_date_string(""), "")
        self.assertEqual(resolve_date_string("  "), "")
        self.assertEqual(resolve_date_string("'99 12 31"), "'99 12 31")

        # today / custom
        today_res = resolve_date_string("today")
        self.assertTrue(today_res.startswith("'"))
        custom_res = resolve_date_string("custom")
        self.assertTrue(custom_res.startswith("'"))

        # random (シード再現性)
        rnd1 = resolve_date_string("random", seed=42)
        rnd2 = resolve_date_string("random", seed=42)
        rnd3 = resolve_date_string("random", seed=999)
        self.assertEqual(rnd1, rnd2)
        self.assertTrue(rnd1.startswith("'"))

    def test_crop_and_fit_window(self):
        # 横長 200x100 -> 1:1 にクロップ -> 100x100
        wide_img = np.ones((100, 200, 3), dtype=np.float32)
        cropped = _crop_and_fit_window(wide_img, target_aspect=1.0)
        self.assertEqual(cropped.shape, (100, 100, 3))

        # 縦長 100x200 -> 1:1 にクロップ -> 100x100
        tall_img = np.ones((200, 100, 3), dtype=np.float32)
        cropped_tall = _crop_and_fit_window(tall_img, target_aspect=1.0)
        self.assertEqual(cropped_tall.shape, (100, 100, 3))

        # None (Keep original)
        same = _crop_and_fit_window(wide_img, target_aspect=None)
        self.assertEqual(same.shape, wide_img.shape)

    def test_emulation_slider_zero_is_nondestructive(self):
        # emulation_strength == 0 の場合、元画像のピクセルが完全一致すること
        tone_profile = FILM_TONES["70s Warm Vintage (SX-70風濃厚暖色)"]
        emulated_zero = _apply_instant_emulation(self.dummy_img, strength=0.0, tone_profile=tone_profile)
        np.testing.assert_array_almost_equal(self.dummy_img, emulated_zero, decimal=6)

    def test_emulation_slider_nonzero_changes_image(self):
        tone_profile = FILM_TONES["70s Warm Vintage (SX-70風濃厚暖色)"]
        emulated_half = _apply_instant_emulation(self.dummy_img, strength=0.5, tone_profile=tone_profile)
        self.assertFalse(np.allclose(self.dummy_img, emulated_half))

    def test_all_film_tones_render_successfully(self):
        for tone_name in FILM_TONES.keys():
            cfg = InstantFrameConfig(
                film_tone=tone_name,
                caption_text="テスト短文",
                date_string="'95 08 24",
                seed=123,
            )
            out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(len(out_img.shape), 3)
            self.assertEqual(out_img.shape[2], 3)
            self.assertEqual(win_mask.shape, out_img.shape[:2])
            self.assertEqual(card_mask.shape, out_img.shape[:2])
            self.assertIn("テスト短文", text)
            self.assertIn("'95 08 24", text)

    def test_all_ink_colors_render_successfully(self):
        self.assertGreaterEqual(len(INK_COLORS), 14)
        for ink_name in INK_COLORS.keys():
            cfg = InstantFrameConfig(
                caption_text="Ink Test " + ink_name,
                date_string="'99 01 01",
                ink_color=ink_name,
                seed=42,
            )
            out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(len(out_img.shape), 3)
            self.assertEqual(card_mask.shape, out_img.shape[:2])
            self.assertIn("Ink Test", text)

    def test_ink_color_alias_resolution(self):
        # 旧エイリアスや部分一致が正常に解決されること
        self.assertEqual(resolve_ink_key("Marker Black"), "Marker Black (油性マッキー黒)")
        self.assertEqual(resolve_ink_key("Ballpoint Blue"), "Ballpoint Blue (青ボールペン)")
        self.assertEqual(resolve_ink_key("Sharpie Red"), "Marker Red (油性マッキー赤)")
        self.assertEqual(resolve_ink_key("Posca Pink"), "Posca Pink (アイドルピンク)")
        self.assertEqual(resolve_ink_key("Metallic Silver"), "Metallic Silver (シルバーラメ)")
        self.assertEqual(resolve_ink_key("Glitter Gold"), "Glitter Gold (ゴールドラメ)")
        self.assertEqual(resolve_ink_key(""), "Marker Black (油性マッキー黒)")
        self.assertEqual(resolve_ink_key(None), "Marker Black (油性マッキー黒)")

        # 旧キー指定でもレンダリングが例外なく成功すること
        for old_key in INK_COLOR_ALIASES.keys():
            cfg = InstantFrameConfig(
                caption_text="Alias Test",
                date_string="'99 01 01",
                ink_color=old_key,
                seed=42,
            )
            out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(len(out_img.shape), 3)

    def test_unsupported_glyph_safety(self):
        # Unicode絵文字や未収録記号が含まれていても例外なく安全にレンダリングされること
        cfg = InstantFrameConfig(
            caption_text="風\U0001f33f",
            date_string="today",
            font_choice="FZコロタ (カフェ細字)",
            ink_color="Posca Lime (パステルグリーン)",
            seed=42,
        )
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertIn("風", text)

    def test_custom_options(self):
        cfg = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            paper_tone="Matte Black",
            emulation_strength=0,
            paper_texture=85,
            caption_text="Noir Memo",
            date_string="today",
            handwriting_style="Cinema Monologue (繊細独白・英字スクリプト)",
            ink_color="Metallic Silver",
            layout_mode="Left Stacked (Caption & Date)",
        )
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertGreater(out_img.shape[0], out_img.shape[1])  # 縦長フレーム
        self.assertEqual(card_mask.shape, out_img.shape[:2])
        self.assertIn("Noir Memo", text)

    def test_paper_texture_zero_vs_hundred(self):
        cfg_zero = InstantFrameConfig(paper_texture=0, seed=42)
        cfg_hundred = InstantFrameConfig(paper_texture=100, seed=42)
        out_0, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_zero)
        out_100, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_hundred)
        # 0% と 100% でフレーム部分に有意な質感・色調差異が存在すること
        diff = np.abs(out_0 - out_100)
        self.assertGreater(float(np.max(diff)), 0.10)

    def test_smooth_paper_texture_default_and_curve(self):
        # 1. デフォルト値の確認
        cfg_default = InstantFrameConfig()
        self.assertEqual(cfg_default.paper_texture, 50)
        self.assertEqual(cfg_default.date_string, "today")
        self.assertEqual(cfg_default.paper_tone, "Auto (構図連動)")

        # 2. paper_texture=50（新デフォルト）で白枠純度が維持されていること（暗化が極微小）
        out_def, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_default)
        h, w, _ = out_def.shape
        # 左余白パッチ
        side_patch = out_def[int(h * 0.4):int(h * 0.6), 2:int(w * 0.05), :]
        mean_rgb = side_patch.mean(axis=(0, 1)) * 255.0
        # Pure White (248, 248, 246) に対し、平均明度が 240 以上を維持していること
        self.assertGreater(float(mean_rgb[0]), 244.0)
        self.assertGreater(float(mean_rgb[1]), 244.0)
        self.assertGreater(float(mean_rgb[2]), 240.0)

        # 3. paper_texture=100 では有意に酸化黄ばみ劣化（明度低下）が起きること
        cfg_vintage = InstantFrameConfig(paper_texture=100, seed=42)
        out_vin, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_vintage)
        vin_patch = out_vin[int(h * 0.4):int(h * 0.6), 2:int(w * 0.05), :]
        vin_rgb = vin_patch.mean(axis=(0, 1)) * 255.0
        self.assertLess(float(vin_rgb[0]), 230.0)
        self.assertLess(float(vin_rgb[2]), 220.0)

    def test_frame_format_selection(self):
        # Landscape (Wide) を指定した場合は横長フレーム (幅 > 高さ) になること
        cfg = InstantFrameConfig(
            frame_format="Landscape (Wide)",
            fit_mode="Crop to Window",
            seed=42,
        )
        out_img, _, _, _ = render_instant_film_frame(self.dummy_img, cfg)
        self.assertGreater(out_img.shape[1], out_img.shape[0])

    def test_keep_aspect_fit_mode(self):
        # fit_mode="Keep Aspect" が正常動作すること
        cfg = InstantFrameConfig(fit_mode="Keep Aspect", seed=42)
        out_img, win_mask, card_mask, _ = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertEqual(card_mask.shape, out_img.shape[:2])

    def test_mod8_alignment_for_various_dimensions(self):
        # 奇数・半端な解像度を含む様々な入力画像に対して、
        # 出力画像およびマスクの (H, W) が必ず 8 の倍数になること
        test_shapes = [
            (128, 128),
            (135, 203),  # 奇数解像度
            (256, 191),
            (300, 300),
            (500, 750),
        ]
        for h, w in test_shapes:
            img = np.full((h, w, 3), 0.5, dtype=np.float32)
            for fmt in FRAME_FORMATS:
                cfg = InstantFrameConfig(frame_format=fmt, seed=42)
                out_img, win_mask, card_mask, _ = render_instant_film_frame(img, cfg)
                out_h, out_w, _ = out_img.shape
                self.assertEqual(out_h % 8, 0, f"Height {out_h} not divisible by 8 for input ({h}, {w}) in {fmt}")
                self.assertEqual(out_w % 8, 0, f"Width {out_w} not divisible by 8 for input ({h}, {w}) in {fmt}")
                self.assertEqual(win_mask.shape, (out_h, out_w))
                self.assertEqual(card_mask.shape, (out_h, out_w))

            cfg_keep = InstantFrameConfig(fit_mode="Keep Aspect", seed=42)
            out_img, win_mask, card_mask, _ = render_instant_film_frame(img, cfg_keep)
            out_h, out_w, _ = out_img.shape
            self.assertEqual(out_h % 8, 0)
            self.assertEqual(out_w % 8, 0)

    def test_card_mask_properties(self):
        # card_mask が外枠角丸（四隅が外側 0.0、中央が 1.0）を正しく表現していること
        cfg = InstantFrameConfig(frame_format="Square (Polaroid)", paper_texture=70, seed=42)
        out_img, win_mask, card_mask, _ = render_instant_film_frame(self.dummy_img, cfg)
        h, w = card_mask.shape
        # 中央部分は確実に 1.0
        self.assertEqual(card_mask[h // 2, w // 2], 1.0)
        # 最外縁の四隅 (0, 0) はダイカット角丸により 0.0 または 1.0 未満
        self.assertLess(card_mask[0, 0], 0.90)
        self.assertLess(card_mask[0, w - 1], 0.90)
        self.assertLess(card_mask[h - 1, 0], 0.90)
        self.assertLess(card_mask[h - 1, w - 1], 0.90)

    def test_text_auto_fit_and_collision_avoidance(self):
        # 1. 極めて長いキャプションを渡してもエラーにならず描画が完遂すること
        long_caption = "2026年11月5日 友達と一緒に行った喫茶店のマスターが作ってくれた特別なクリームソーダの味が今でも忘れられない素晴らしい思い出"
        cfg = InstantFrameConfig(
            caption_text=long_caption,
            date_string="'26 11 05",
            layout_mode="Center Caption + Right Date",
            seed=42,
        )
        out_img, win_mask, card_mask, rendered_text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertIn("'26 11 05", rendered_text)
        self.assertEqual(card_mask.shape, out_img.shape[:2])
        self.assertTrue(len(rendered_text) > 0)

        # 2. Left Stacked モードでの長文テスト
        cfg_stacked = InstantFrameConfig(
            caption_text=long_caption,
            date_string="'26 11 05",
            layout_mode="Left Stacked (Caption & Date)",
            seed=42,
        )
        out_stacked, _, _, text_stacked = render_instant_film_frame(self.dummy_img, cfg_stacked)
        self.assertEqual(len(out_stacked.shape), 3)
        self.assertIn("'26 11 05", text_stacked)

    def test_crop_positions_and_zoom(self):
        h, w = 120, 240  # 横長 2:1
        y, x = np.mgrid[0:h, 0:w]
        grad_img = np.zeros((h, w, 3), dtype=np.float32)
        grad_img[:, :, 0] = x / float(w)  # 水平グラデーション (左0 -> 右1)
        grad_img[:, :, 1] = y / float(h)  # 垂直グラデーション (上0 -> 下1)

        # 1. ズーム 1.0 (横長画像を 1:1 正方形にクロップ)
        left_crop = _crop_and_fit_window(grad_img, target_aspect=1.0, crop_position="Left", crop_zoom=1.0)
        self.assertEqual(left_crop.shape[0], 120)
        self.assertEqual(left_crop.shape[1], 120)
        self.assertLess(float(np.mean(left_crop[:, :, 0])), 0.35)

        right_crop = _crop_and_fit_window(grad_img, target_aspect=1.0, crop_position="Right", crop_zoom=1.0)
        self.assertEqual(right_crop.shape[0], 120)
        self.assertEqual(right_crop.shape[1], 120)
        self.assertGreater(float(np.mean(right_crop[:, :, 0])), 0.65)

        # 2. ズーム 2.0 (拡大により上下・左右双方に余白が生じる)
        tr_crop = _crop_and_fit_window(grad_img, target_aspect=1.0, crop_position="Top-Right", crop_zoom=2.0)
        self.assertEqual(tr_crop.shape[0], 60)
        self.assertEqual(tr_crop.shape[1], 60)
        self.assertGreater(float(np.mean(tr_crop[:, :, 0])), 0.70)
        self.assertLess(float(np.mean(tr_crop[:, :, 1])), 0.30)

        bl_crop = _crop_and_fit_window(grad_img, target_aspect=1.0, crop_position="Bottom-Left", crop_zoom=2.0)
        self.assertEqual(bl_crop.shape[0], 60)
        self.assertEqual(bl_crop.shape[1], 60)
        self.assertLess(float(np.mean(bl_crop[:, :, 0])), 0.30)
        self.assertGreater(float(np.mean(bl_crop[:, :, 1])), 0.70)

        # 3. 総合レンダリングテスト (InstantFrameConfig 経由)
        cfg = InstantFrameConfig(
            frame_format="Square (Polaroid)",
            crop_position="Top-Right",
            crop_zoom=1.5,
            pan_x=-0.1,
            pan_y=0.1,
            seed=42,
        )
        out_img, win_mask, card_mask, _ = render_instant_film_frame(grad_img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertGreater(out_img.shape[0], out_img.shape[1])
        self.assertEqual(out_img.shape[0] % 8, 0)
        self.assertEqual(out_img.shape[1] % 8, 0)

    def test_frame_formats_geometry(self):
        # 1. Portrait (Vertical) - instax mini クレカ比率
        cfg_portrait = InstantFrameConfig(frame_format="Portrait (Vertical)", seed=42)
        out_p, win_mask_p, _, _ = render_instant_film_frame(self.dummy_img, cfg_portrait)
        self.assertGreater(out_p.shape[0], out_p.shape[1])
        win_rows = np.any(win_mask_p > 0.5, axis=1)
        win_cols = np.any(win_mask_p > 0.5, axis=0)
        h_win = np.sum(win_rows)
        w_win = np.sum(win_cols)
        self.assertGreater(h_win, w_win)

        # 2. Square (Polaroid) - Polaroid 600/SX-70
        cfg_square = InstantFrameConfig(frame_format="Square (Polaroid)", seed=42)
        out_s, win_mask_s, _, _ = render_instant_film_frame(self.dummy_img, cfg_square)
        self.assertGreater(out_s.shape[0], out_s.shape[1])  # 下余白があるため外枠は縦長
        win_rows_s = np.any(win_mask_s > 0.5, axis=1)
        win_cols_s = np.any(win_mask_s > 0.5, axis=0)
        self.assertEqual(np.sum(win_rows_s), np.sum(win_cols_s))  # 窓は 1:1 正方形

        # 3. Landscape (Wide) - instax WIDE
        cfg_wide = InstantFrameConfig(frame_format="Landscape (Wide)", seed=42)
        out_w, win_mask_w, _, _ = render_instant_film_frame(self.dummy_img, cfg_wide)
        self.assertGreater(out_w.shape[1], out_w.shape[0])  # 外枠も横長
        win_rows_w = np.any(win_mask_w > 0.5, axis=1)
        win_cols_w = np.any(win_mask_w > 0.5, axis=0)
        self.assertGreater(np.sum(win_cols_w), np.sum(win_rows_w))  # 窓も横長

    def test_fit_modes(self):
        # 縦長 120x80 (3:2) 入力画像
        tall_img = np.full((120, 80, 3), 0.5, dtype=np.float32)

        # Crop to Window: Square (Polaroid) では窓が正方形にトリミング
        cfg_crop = InstantFrameConfig(frame_format="Square (Polaroid)", fit_mode="Crop to Window")
        _, win_mask_crop, _, _ = render_instant_film_frame(tall_img, cfg_crop)
        w_crop = np.sum(np.any(win_mask_crop > 0.5, axis=0))
        h_crop = np.sum(np.any(win_mask_crop > 0.5, axis=1))
        self.assertEqual(w_crop, h_crop)

        # Auto Aspect: 縦長画像 (aspect < 0.88) なので自動的に Portrait (Vertical) が選ばれる
        cfg_auto = InstantFrameConfig(fit_mode="Auto Aspect")
        out_auto, win_mask_auto, _, _ = render_instant_film_frame(tall_img, cfg_auto)
        w_auto = np.sum(np.any(win_mask_auto > 0.5, axis=0))
        h_auto = np.sum(np.any(win_mask_auto > 0.5, axis=1))
        self.assertGreater(h_auto, w_auto)

        # Keep Aspect: トリミングなし、写真窓が入力画像のアスペクト比を維持
        cfg_keep = InstantFrameConfig(fit_mode="Keep Aspect")
        out_keep, win_mask_keep, _, _ = render_instant_film_frame(tall_img, cfg_keep)
        w_keep = np.sum(np.any(win_mask_keep > 0.5, axis=0))
        h_keep = np.sum(np.any(win_mask_keep > 0.5, axis=1))
        self.assertEqual(w_keep, 80)
        self.assertEqual(h_keep, 120)

    def test_smart_default_tones_and_overrides(self):
        # 1. 構図連動 Smart Default の動作検証
        cfg_auto_portrait = InstantFrameConfig(frame_format="Portrait (Vertical)", film_tone="Auto (構図連動)", seed=42)
        out_p, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_auto_portrait)

        cfg_auto_square = InstantFrameConfig(frame_format="Square (Polaroid)", film_tone="Auto (構図連動)", seed=42)
        out_s, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_auto_square)
        self.assertFalse(np.allclose(out_p[:60, :60, :], out_s[:60, :60, :]))

        # 2. 独立トーンの明示的オーバーライド検証
        cfg_override = InstantFrameConfig(
            frame_format="Portrait (Vertical)",
            film_tone="Cinematic Noir (クール退色シネマ)",
            seed=42,
        )
        out_ov, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_override)
        self.assertFalse(np.allclose(out_p[:60, :60, :], out_ov[:60, :60, :]))

    def test_smart_subject_framing(self):
        # 横長 120x240 画像の右上 [20:60, 180:220] に被写体が存在する場合
        h, w = 120, 240
        img = np.zeros((h, w, 3), dtype=np.float32)
        img[20:60, 180:220, :] = 1.0  # 右上の被写体

        # 1. 通常 Center クロップ (1:1 正方形)
        center_crop = _crop_and_fit_window(img, target_aspect=1.0, crop_position="Center")
        self.assertLess(float(np.mean(center_crop)), 0.05)

        # 2. Auto (Smart Subject) + subject_mask 指定
        mask = np.zeros((h, w), dtype=np.float32)
        mask[20:60, 180:220] = 1.0
        smart_crop = _crop_and_fit_window(
            img,
            target_aspect=1.0,
            crop_position="Auto (Smart Subject)",
            subject_mask=mask,
        )
        self.assertGreater(float(np.mean(smart_crop)), 0.10)

        # 3. subject_bbox 指定 (正規化座標)
        bbox_crop = _crop_and_fit_window(
            img,
            target_aspect=1.0,
            crop_position="Auto (Smart Subject)",
            subject_bbox=(180.0 / 240.0, 20.0 / 120.0, 220.0 / 240.0, 60.0 / 120.0),
        )
        self.assertGreater(float(np.mean(bbox_crop)), 0.10)

        # 4. focus_point 指定
        focus_crop = _crop_and_fit_window(
            img,
            target_aspect=1.0,
            crop_position="Auto (Smart Subject)",
            focus_point=(200.0 / 240.0, 40.0 / 120.0),
        )
        self.assertGreater(float(np.mean(focus_crop)), 0.10)

        # 5. InstantFrameConfig 統合レンダリングテスト
        cfg = InstantFrameConfig(
            frame_format="Square (Polaroid)",
            crop_position="Auto (Smart Subject)",
            subject_mask=mask,
            seed=42,
        )
        out_img, win_mask, card_mask, _ = render_instant_film_frame(img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertGreater(out_img.shape[0], out_img.shape[1])

    def test_resolve_handwriting_font(self):
        # 1. スタイル枠 Auto 時のデフォルトフォント解決
        f_trav, norm_trav = resolve_handwriting_font("Traveler Marker (太マーカー・油性マジック)", "Auto")
        self.assertEqual(f_trav, "TekitouPoem_Bold.ttf")
        self.assertAlmostEqual(norm_trav, 1.05)

        f_diary, norm_diary = resolve_handwriting_font("Diary Pen (日常メモ・大人の走り書き)", "Auto")
        self.assertEqual(f_diary, "TekitouPoem.ttf")

        f_cine, norm_cine = resolve_handwriting_font("Cinema Monologue (繊細独白・英字スクリプト)", "Auto")
        self.assertEqual(f_cine, "cinecaption.ttf")
        self.assertAlmostEqual(norm_cine, 1.04)

        # 2. 個別フォント指定
        f_maka, norm_maka = resolve_handwriting_font("Traveler Marker (太マーカー・油性マジック)", "851マカポップ (太マーカー)")
        self.assertEqual(f_maka, "851MkPOP_101.ttf")

    def test_composite_font_fallback_rendering(self):
        # 漢字非収録の Slackside One に難読漢字キャプションを渡しても、
        # TekitouPoem への自動フォールバック混植によりクラッシュせず正常描画されること
        cfg = InstantFrameConfig(
            handwriting_style="Cinema Monologue (繊細独白・英字スクリプト)",
            font_choice="Slackside One (脱力サインペン)",
            caption_text="渋谷の夕暮れ、琥珀の微睡み。'98",
            date_string="'98 12 24",
            seed=42,
        )
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(out_img.shape[2], 3)
        self.assertIn("琥珀", text)

    def test_all_available_fonts_render_successfully(self):
        # 全収録フォント（全20書体）でレンダリングが例外なく完了すること
        for font_name in ALL_AVAILABLE_FONTS:
            cfg = InstantFrameConfig(
                handwriting_style="All Fonts (全書体から選択)",
                font_choice=font_name,
                caption_text="テスト短文 1998",
                date_string="'98 12 24",
                seed=42,
            )
            out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(out_img.shape[2], 3)
            self.assertIn("テスト短文", text)

    def test_get_font_norm_factor(self):
        # 1. 表示名からの解決
        self.assertAlmostEqual(get_font_norm_factor("適当ポエム (無造作日常メモ)"), 1.05)
        self.assertAlmostEqual(get_font_norm_factor("Pinyon Script (流麗カリグラフィー)"), 1.25)
        # 2. ファイル名からの解決
        self.assertAlmostEqual(get_font_norm_factor("TekitouPoem.ttf"), 1.05)
        self.assertAlmostEqual(get_font_norm_factor("PinyonScript-Regular.ttf"), 1.25)
        self.assertAlmostEqual(get_font_norm_factor("cinecaption.ttf"), 1.04)
        # 3. 未知フォントは 1.0
        self.assertEqual(get_font_norm_factor("UnknownFont.ttf"), 1.0)

    def test_empty_caption_and_date_fast_path(self):
        # キャプション・日付が空の場合、高速パスで正常に画像とマスクが返ること
        cfg = InstantFrameConfig(caption_text="", date_string="", seed=42)
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(len(out_img.shape), 3)
        self.assertEqual(win_mask.shape, out_img.shape[:2])
        self.assertEqual(card_mask.shape, out_img.shape[:2])
        self.assertEqual(text, "")

    def test_measure_text_width_with_composite_fallback(self):
        # 混植時の幅計測が正常に行われ、幅が正の値になること
        w = _measure_text_width("渋谷 Sunset '98", "SlacksideOne-Regular.ttf", 32)
        self.assertGreater(w, 50.0)

    def test_handwriting_wobble_zero_vs_nonzero(self):
        # 1. wobble=0 と wobble=100 で文字配置・傾きに有意な差分が出ること
        cfg_zero = InstantFrameConfig(
            caption_text="渋谷の夕暮れ",
            date_string="'98 12 24",
            handwriting_wobble=0,
            seed=42,
        )
        cfg_wobble = InstantFrameConfig(
            caption_text="渋谷の夕暮れ",
            date_string="'98 12 24",
            handwriting_wobble=100,
            seed=42,
        )
        out_zero, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_zero)
        out_wobble, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_wobble)
        diff = np.abs(out_zero - out_wobble)
        self.assertGreater(float(np.max(diff)), 0.05)

    def test_handwriting_wobble_all_layout_modes(self):
        # 4つの全レイアウトモードで wobble=0, 50, 100 が安全にレンダリング完了すること
        from instant_config import LAYOUT_MODES
        for mode in LAYOUT_MODES:
            for wobble in [0, 50, 100]:
                cfg = InstantFrameConfig(
                    caption_text="レイアウト確認 " + mode[:5],
                    date_string="'98 12 24",
                    layout_mode=mode,
                    handwriting_wobble=wobble,
                    seed=123,
                )
                out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
                self.assertEqual(out_img.shape[2], 3)
                self.assertEqual(card_mask.shape, out_img.shape[:2])

    def test_handwriting_wobble_safe_bounds_with_long_text(self):
        # 極端に長いテキスト + wobble=100 でも境界エラーを起こさず安全に収まること
        long_caption = "あの日の海岸線で見上げた青空と打ち寄せる波の記憶、ずっと消えない大切な宝物"
        cfg = InstantFrameConfig(
            caption_text=long_caption,
            date_string="'98 12 24",
            layout_mode="Left Stacked (Caption & Date)",
            handwriting_wobble=100,
            seed=42,
        )
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertEqual(out_img.shape[2], 3)
        self.assertIn("あの日の海岸線", text)


if __name__ == "__main__":
    unittest.main()
