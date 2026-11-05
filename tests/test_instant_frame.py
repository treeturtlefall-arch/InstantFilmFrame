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
    STYLE_PRESETS,
    FRAME_SPECS,
    PAPER_TONES,
    INK_COLORS,
    HANDWRITING_FONTS,
    resolve_date_string,
)
from instant_frame import render_instant_film_frame, _crop_and_fit_window, _apply_instant_emulation


class TestInstantFilmFrame(unittest.TestCase):
    def setUp(self):
        # 128x128 のダミー画像 (float32 [0.0, 1.0])
        self.dummy_img = np.full((128, 128, 3), 0.5, dtype=np.float32)

    def test_resolve_date_string(self):
        self.assertEqual(resolve_date_string(""), "")
        self.assertEqual(resolve_date_string("  "), "")
        self.assertEqual(resolve_date_string("'99 12 31"), "'99 12 31")

        # auto / today
        today_res = resolve_date_string("today")
        self.assertTrue(today_res.startswith("'"))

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
        self.assertEqual(same.shape, (100, 200, 3))

    def test_emulation_slider_zero_is_nondestructive(self):
        # emulation_strength == 0 の場合、元画像のピクセルが完全一致すること
        tone_profile = STYLE_PRESETS["Classic 70s Square (SX-70)"]["tone_profile"]
        emulated_zero = _apply_instant_emulation(self.dummy_img, strength=0.0, tone_profile=tone_profile)
        np.testing.assert_array_almost_equal(self.dummy_img, emulated_zero, decimal=6)

    def test_emulation_slider_nonzero_changes_image(self):
        tone_profile = STYLE_PRESETS["Classic 70s Square (SX-70)"]["tone_profile"]
        emulated_half = _apply_instant_emulation(self.dummy_img, strength=0.5, tone_profile=tone_profile)
        self.assertFalse(np.allclose(self.dummy_img, emulated_half))

    def test_all_style_presets_render_successfully(self):
        for preset_name in STYLE_PRESETS.keys():
            if preset_name == "Custom":
                continue
            cfg = InstantFrameConfig(
                style_preset=preset_name,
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

    def test_custom_options(self):
        cfg = InstantFrameConfig(
            style_preset="Custom",
            frame_aspect="Mini Vertical (3:4)",
            paper_tone="Matte Black",
            emulation_strength=0,
            paper_texture=85,
            caption_text="Custom Noir Memo",
            date_string="auto",
            handwriting_style="Cinema Monologue (繊細な独白スクリプト)",
            ink_color="Metallic Silver",
            layout_mode="Left Stacked (Caption & Date)",
        )
        out_img, win_mask, card_mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertGreater(out_img.shape[0], out_img.shape[1])  # 縦長フレーム
        self.assertEqual(card_mask.shape, out_img.shape[:2])
        self.assertIn("Custom Noir Memo", text)

    def test_paper_texture_zero_vs_hundred(self):
        cfg_zero = InstantFrameConfig(paper_texture=0, seed=42)
        cfg_hundred = InstantFrameConfig(paper_texture=100, seed=42)
        out_0, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_zero)
        out_100, _, _, _ = render_instant_film_frame(self.dummy_img, cfg_hundred)
        # 0% と 100% でフレーム部分に有意な質感・色調差異が存在すること
        diff = np.abs(out_0 - out_100)
        self.assertGreater(float(np.max(diff)), 0.10)


    def test_preset_override_with_custom_frame_aspect(self):
        # プリセットが "Classic 70s Square (SX-70)" (標準は正方形 1:1) であっても、
        # frame_aspect="Wide (4:3)" を指定した場合は横長フレームが優先されること
        cfg = InstantFrameConfig(
            style_preset="Classic 70s Square (SX-70)",
            frame_aspect="Wide (4:3)",
            seed=42,
        )
        out_img, _, _, _ = render_instant_film_frame(self.dummy_img, cfg)
        # 横長フレームなので幅 > 高さ
        self.assertGreater(out_img.shape[1], out_img.shape[0])

    def test_keep_aspect_naming_compatibility(self):
        # "Keep Aspect" と "Keep Original" の双方が動作すること
        cfg1 = InstantFrameConfig(frame_aspect="Keep Aspect")
        cfg2 = InstantFrameConfig(frame_aspect="Keep Original")
        out1, _, _, _ = render_instant_film_frame(self.dummy_img, cfg1)
        out2, _, _, _ = render_instant_film_frame(self.dummy_img, cfg2)
        self.assertEqual(out1.shape, out2.shape)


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
            for aspect in ["Square (1:1)", "Mini Vertical (3:4)", "Wide (4:3)", "Keep Aspect"]:
                cfg = InstantFrameConfig(frame_aspect=aspect, seed=42)
                out_img, win_mask, card_mask, _ = render_instant_film_frame(img, cfg)
                out_h, out_w, _ = out_img.shape
                self.assertEqual(out_h % 8, 0, f"Height {out_h} not divisible by 8 for input ({h}, {w}) in {aspect}")
                self.assertEqual(out_w % 8, 0, f"Width {out_w} not divisible by 8 for input ({h}, {w}) in {aspect}")
                self.assertEqual(win_mask.shape, (out_h, out_w))
                self.assertEqual(card_mask.shape, (out_h, out_w))


    def test_card_mask_properties(self):
        # card_mask が外枠角丸（四隅が外側 0.0、中央が 1.0）を正しく表現していること
        cfg = InstantFrameConfig(frame_aspect="Square (1:1)", paper_texture=70, seed=42)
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


if __name__ == "__main__":
    unittest.main()
