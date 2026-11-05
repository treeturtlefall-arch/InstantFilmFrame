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
            out_img, mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(len(out_img.shape), 3)
            self.assertEqual(out_img.shape[2], 3)
            self.assertEqual(mask.shape, out_img.shape[:2])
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
            out_img, mask, text = render_instant_film_frame(self.dummy_img, cfg)
            self.assertEqual(len(out_img.shape), 3)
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
        out_img, mask, text = render_instant_film_frame(self.dummy_img, cfg)
        self.assertGreater(out_img.shape[0], out_img.shape[1])  # 縦長フレーム
        self.assertIn("Custom Noir Memo", text)

    def test_paper_texture_zero_vs_hundred(self):
        cfg_zero = InstantFrameConfig(paper_texture=0, seed=42)
        cfg_hundred = InstantFrameConfig(paper_texture=100, seed=42)
        out_0, _, _ = render_instant_film_frame(self.dummy_img, cfg_zero)
        out_100, _, _ = render_instant_film_frame(self.dummy_img, cfg_hundred)
        # 0% と 100% でフレーム部分に有意な質感・色調差異が存在すること
        diff = np.abs(out_0 - out_100)
        self.assertGreater(float(np.max(diff)), 0.10)


if __name__ == "__main__":
    unittest.main()
