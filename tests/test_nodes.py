"""
InstantFilmFrame - ComfyUI ノード層 (nodes.py) の単体テストスイート
"""
import unittest
import numpy as np
import os
import sys

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

try:
    import torch
    from nodes import InstantFilmFrame
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False


@unittest.skipUnless(HAS_TORCH, "PyTorch (torch) is required for node layer tests")
class TestInstantFilmFrameNode(unittest.TestCase):
    def setUp(self):
        self.node = InstantFilmFrame()

    def test_single_image_batch(self):
        # 1枚のバッチ [1, 128, 128, 3] (新パラメータシグネチャ)
        tensor_in = torch.full((1, 128, 128, 3), 0.5, dtype=torch.float32)
        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            frame_format="Portrait (Vertical)",
            fit_mode="Crop to Window",
            emulation_strength=60,
            paper_tone="Pure White",
            caption_text="New Signature Test",
        )
        self.assertEqual(out_img.shape[0], 1)
        self.assertEqual(win_mask.shape[0], 1)
        self.assertEqual(card_mask.shape[0], 1)
        self.assertEqual(out_img.shape[1] % 8, 0)
        self.assertEqual(out_img.shape[2] % 8, 0)
        self.assertIn("New Signature Test", out_text)

    def test_backward_compatibility_node(self):
        # 旧シグネチャ (style_preset, frame_aspect) による後方互換呼び出しテスト
        tensor_in = torch.full((1, 128, 128, 3), 0.5, dtype=torch.float32)
        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            style_preset="Classic 70s Square (SX-70)",
            frame_aspect="Square (1:1)",
            paper_tone="Warm Ivory",
            emulation_strength=50,
            caption_text="Legacy Test",
        )
        self.assertEqual(out_img.shape[0], 1)
        self.assertIn("Legacy Test", out_text)

    def test_crop_position_and_zoom_node(self):
        # crop_position と crop_zoom を指定して問題なく動作すること
        tensor_in = torch.full((1, 160, 240, 3), 0.6, dtype=torch.float32)
        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            style_preset="Classic 70s Square (SX-70)",
            frame_aspect="Square (1:1)",
            paper_tone="Warm Ivory",
            emulation_strength=50,
            crop_position="Top-Right",
            crop_zoom=1.4,
            pan_x=-0.05,
            pan_y=0.05,
            caption_text="Zoom Test",
        )
        self.assertEqual(out_img.shape[0], 1)
        self.assertEqual(win_mask.shape[0], 1)
        self.assertEqual(card_mask.shape[0], 1)
        self.assertEqual(out_img.shape[1] % 8, 0)
        self.assertEqual(out_img.shape[2] % 8, 0)
        self.assertIn("Zoom Test", out_text)

    def test_multi_image_batch_same_size(self):
        # 3枚の同一サイズバッチ [3, 128, 128, 3]
        tensor_in = torch.full((3, 128, 128, 3), 0.5, dtype=torch.float32)
        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            style_preset="Nostalgic 90s Snap (600)",
            frame_aspect="Keep Aspect",
            paper_tone="Pure White",
            emulation_strength=50,
            caption_text="Multi Batch",
            date_string="random",
            seed=100,
        )
        self.assertEqual(out_img.shape[0], 3)
        self.assertEqual(win_mask.shape[0], 3)
        self.assertEqual(card_mask.shape[0], 3)
        self.assertEqual(out_img.shape[1] % 8, 0)
        self.assertEqual(out_img.shape[2] % 8, 0)

    def test_heterogeneous_batch_padding_safety(self):
        # 内部処理で異なる寸法が発生した場合のパディング安全性テスト
        # 手動で異なるサイズの結果を作成してパディングロジックを直接検証
        img1 = torch.full((128, 128, 3), 0.8, dtype=torch.float32)
        img2 = torch.full((160, 144, 3), 0.4, dtype=torch.float32)
        mask1 = torch.ones((128, 128), dtype=torch.float32)
        mask2 = torch.ones((160, 144), dtype=torch.float32)

        out_images = [img1, img2]
        out_masks = [mask1, mask2]

        shapes = [img.shape[:2] for img in out_images]
        self.assertNotEqual(shapes[0], shapes[1])

        max_h = max(s[0] for s in shapes)
        max_w = max(s[1] for s in shapes)
        scanner_bg = torch.tensor([22 / 255.0, 23 / 255.0, 26 / 255.0], dtype=torch.float32)

        padded_images = []
        padded_masks = []
        for img, mask in zip(out_images, out_masks):
            cur_h, cur_w, _ = img.shape
            if cur_h == max_h and cur_w == max_w:
                padded_images.append(img)
                padded_masks.append(mask)
                continue

            canvas_img = scanner_bg.view(1, 1, 3).repeat(max_h, max_w, 1)
            canvas_mask = torch.zeros((max_h, max_w), dtype=torch.float32)

            off_y = (max_h - cur_h) // 2
            off_x = (max_w - cur_w) // 2

            canvas_img[off_y : off_y + cur_h, off_x : off_x + cur_w, :] = img
            canvas_mask[off_y : off_y + cur_h, off_x : off_x + cur_w] = mask

            padded_images.append(canvas_img)
            padded_masks.append(canvas_mask)

        # torch.stack がクラッシュせずに成功すること
        stacked_img = torch.stack(padded_images, dim=0)
        stacked_mask = torch.stack(padded_masks, dim=0)
        self.assertEqual(stacked_img.shape, (2, 160, 144, 3))
        self.assertEqual(stacked_mask.shape, (2, 160, 144))

    def test_node_input_types_defaults(self):
        # paper_texture のデフォルト値が 50 に設定されていること
        input_types = self.node.INPUT_TYPES()
        req = input_types["required"]
        self.assertEqual(req["paper_texture"][1]["default"], 50)
        # handwriting_wobble のデフォルト値が 50 に設定されていること
        self.assertIn("handwriting_wobble", req)
        self.assertEqual(req["handwriting_wobble"][1]["default"], 50)
        # date_string のデフォルト値が "today" に設定されていること
        self.assertIn("date_string", req)
        self.assertEqual(req["date_string"][1]["default"], "today")
        # optional に subject_mask が存在すること
        opt = input_types["optional"]
        self.assertIn("subject_mask", opt)
        self.assertEqual(opt["subject_mask"][0], "MASK")

    def test_node_font_choice_integration(self):
        # handwriting_style と font_choice を指定したノード実行テスト
        tensor_in = torch.full((1, 128, 128, 3), 0.5, dtype=torch.float32)
        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            frame_format="Portrait (Vertical)",
            handwriting_style="Traveler Marker (太マーカー・油性マジック)",
            font_choice="Yusei Magic (油性マジック)",
            caption_text="Marker Yusei Test",
        )
        self.assertEqual(out_img.shape[0], 1)
        self.assertIn("Marker Yusei Test", out_text)

    def test_subject_mask_in_node(self):
        # 横長画像 [1, 120, 240, 3] と 右上マスク [1, 120, 240] を渡して正常実行できること
        tensor_in = torch.zeros((1, 120, 240, 3), dtype=torch.float32)
        tensor_in[:, 20:60, 180:220, :] = 1.0

        mask_in = torch.zeros((1, 120, 240), dtype=torch.float32)
        mask_in[:, 20:60, 180:220] = 1.0

        out_img, win_mask, card_mask, out_text = self.node.apply_frame(
            image=tensor_in,
            subject_mask=mask_in,
            frame_format="Square (Polaroid)",
            fit_mode="Crop to Window",
            caption_text="Smart Framing Node Test",
        )
        self.assertEqual(out_img.shape[0], 1)
        self.assertEqual(win_mask.shape[0], 1)
        self.assertEqual(card_mask.shape[0], 1)
        self.assertEqual(out_img.shape[1] % 8, 0)
        self.assertEqual(out_img.shape[2] % 8, 0)
        self.assertIn("Smart Framing Node Test", out_text)


if __name__ == "__main__":
    unittest.main()
