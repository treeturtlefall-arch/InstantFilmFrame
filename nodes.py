"""
InstantFilmFrame - ComfyUI Node Layer
Handles PyTorch Tensor conversions, parameter dispatch, and batch processing.
"""
import torch
import numpy as np

try:
    from .instant_config import (
        InstantFrameConfig,
        STYLE_PRESETS,
        FRAME_FORMATS,
        FIT_MODES,
        FRAME_ASPECTS,
        CROP_POSITIONS,
        FILM_TONES,
        PAPER_TONES,
        INK_COLORS,
        HANDWRITING_STYLES,
        LAYOUT_MODES,
    )
    from .instant_frame import render_instant_film_frame
except (ImportError, ValueError):
    from instant_config import (
        InstantFrameConfig,
        STYLE_PRESETS,
        FRAME_FORMATS,
        FIT_MODES,
        FRAME_ASPECTS,
        CROP_POSITIONS,
        FILM_TONES,
        PAPER_TONES,
        INK_COLORS,
        HANDWRITING_STYLES,
        LAYOUT_MODES,
    )
    from instant_frame import render_instant_film_frame


class InstantFilmFrame:
    """
    Simulates authentic instant film frames (Polaroid / instax style),
    chemical film development emulation (0-100 slider), and handwritten margin captions.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                # Level 1: 構図選択 (Frame Format)
                "frame_format": (FRAME_FORMATS, {"default": "Portrait (Vertical)"}),
                # Level 2: アスペクト適合 (Fit Mode)
                "fit_mode": (FIT_MODES, {"default": "Crop to Window"}),
                # Level 3: 現像エミュレーション (0-100 スライダー, 構図連動 Smart Default)
                "emulation_strength": ("INT", {"default": 65, "min": 0, "max": 100, "step": 1, "display": "slider"}),
                # Level 4: 印画紙マテリアル
                "paper_tone": (list(PAPER_TONES.keys()), {"default": "Pure White"}),
                "paper_texture": ("INT", {"default": 50, "min": 0, "max": 100, "step": 1, "display": "slider"}),
                # Level 5: 手書きタイポグラフィ & インク
                "caption_text": ("STRING", {"default": "", "multiline": False}),
                "date_string": ("STRING", {"default": "'98 12 24"}),
                "handwriting_style": (HANDWRITING_STYLES, {"default": "Diary Pen (丁寧な日常ボールペン)"}),
                "ink_color": (list(INK_COLORS.keys()), {"default": "Ballpoint Blue"}),
                "layout_mode": (LAYOUT_MODES, {"default": "Center Caption + Right Date"}),
                "font_scale": ("FLOAT", {"default": 1.0, "min": 0.5, "max": 2.0, "step": 0.05}),
            },
            "optional": {
                "subject_mask": ("MASK",),
                "crop_position": (CROP_POSITIONS, {"default": "Center"}),
                "crop_zoom": ("FLOAT", {"default": 1.0, "min": 1.0, "max": 3.0, "step": 0.05}),
                "pan_x": ("FLOAT", {"default": 0.0, "min": -1.0, "max": 1.0, "step": 0.05}),
                "pan_y": ("FLOAT", {"default": 0.0, "min": -1.0, "max": 1.0, "step": 0.05}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                # 将来アプローチ1用 & 後方互換用スロット
                "film_tone": (list(FILM_TONES.keys()), {"default": "Auto (構図連動)"}),
                "style_preset": (list(STYLE_PRESETS.keys()), {"default": "Custom"}),
                "frame_aspect": (FRAME_ASPECTS, {"default": "Portrait (Vertical)"}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "MASK", "STRING")
    RETURN_NAMES = ("image", "window_mask", "card_mask", "caption_out")
    FUNCTION = "apply_frame"
    CATEGORY = "image/film"

    @classmethod
    def IS_CHANGED(cls, image, date_string="'98 12 24", **kwargs):
        raw_key = str(date_string).strip().lower()
        if raw_key in ("auto", "today", "now"):
            return float("NaN")
        return ""

    def apply_frame(
        self,
        image: torch.Tensor,
        frame_format: str = "Portrait (Vertical)",
        fit_mode: str = "Crop to Window",
        emulation_strength: int = 65,
        paper_tone: str = "Pure White",
        paper_texture: int = 50,
        caption_text: str = "",
        date_string: str = "'98 12 24",
        handwriting_style: str = "Diary Pen (丁寧な日常ボールペン)",
        ink_color: str = "Ballpoint Blue",
        layout_mode: str = "Center Caption + Right Date",
        font_scale: float = 1.0,
        crop_position: str = "Center",
        crop_zoom: float = 1.0,
        pan_x: float = 0.0,
        pan_y: float = 0.0,
        seed: int = 0,
        film_tone: str = "Auto (構図連動)",
        style_preset: str = None,
        frame_aspect: str = None,
        subject_mask: torch.Tensor = None,
        **kwargs,
    ):
        config = InstantFrameConfig(
            frame_format=frame_format,
            fit_mode=fit_mode,
            emulation_strength=emulation_strength,
            paper_tone=paper_tone,
            paper_texture=paper_texture,
            caption_text=caption_text,
            date_string=date_string,
            handwriting_style=handwriting_style,
            ink_color=ink_color,
            layout_mode=layout_mode,
            font_scale=font_scale,
            crop_position=crop_position,
            crop_zoom=crop_zoom,
            pan_x=pan_x,
            pan_y=pan_y,
            seed=seed,
            film_tone=film_tone,
            style_preset=style_preset,
            frame_aspect=frame_aspect,
        )

        batch_size = image.shape[0]
        out_images = []
        out_masks = []
        out_card_masks = []
        rendered_texts = []

        # subject_mask の事前NumPy変換・形状判定
        mask_np_batch = None
        if subject_mask is not None:
            try:
                mask_np_batch = subject_mask.detach().cpu().numpy().astype(np.float32)
            except Exception:
                mask_np_batch = None

        for i in range(batch_size):
            img_np = image[i].detach().cpu().numpy().astype(np.float32)

            cur_sub_mask = None
            if mask_np_batch is not None:
                if mask_np_batch.ndim == 2:
                    cur_sub_mask = mask_np_batch
                elif mask_np_batch.ndim == 3:
                    if mask_np_batch.shape[0] == 1:
                        cur_sub_mask = mask_np_batch[0]
                    else:
                        cur_sub_mask = mask_np_batch[min(i, mask_np_batch.shape[0] - 1)]

            # バッチ内の各画像に固有のシード微小オフセットを与えて個体差・ランダム性を自然に演出
            cur_config = InstantFrameConfig(
                frame_format=config.frame_format,
                fit_mode=config.fit_mode,
                emulation_strength=config.emulation_strength,
                paper_tone=config.paper_tone,
                paper_texture=config.paper_texture,
                caption_text=config.caption_text,
                date_string=config.date_string,
                handwriting_style=config.handwriting_style,
                ink_color=config.ink_color,
                layout_mode=config.layout_mode,
                font_scale=config.font_scale,
                crop_position=config.crop_position,
                crop_zoom=config.crop_zoom,
                pan_x=config.pan_x,
                pan_y=config.pan_y,
                seed=config.seed + i,
                subject_mask=cur_sub_mask,
                film_tone=config.film_tone,
                style_preset=config.style_preset,
                frame_aspect=config.frame_aspect,
            )
            rendered_img, window_mask, card_mask, rendered_text = render_instant_film_frame(img_np, cur_config)
            out_images.append(torch.from_numpy(rendered_img))
            out_masks.append(torch.from_numpy(window_mask))
            out_card_masks.append(torch.from_numpy(card_mask))
            rendered_texts.append(rendered_text)

        # バッチ安全ガード: 出力寸法が不一致の場合、最大寸法へスキャナー背景でパディングして torch.stack 破綻を完全防止
        shapes = [img.shape[:2] for img in out_images]
        if not all(s == shapes[0] for s in shapes):
            max_h = max(s[0] for s in shapes)
            max_w = max(s[1] for s in shapes)
            scanner_bg = torch.tensor([22 / 255.0, 23 / 255.0, 26 / 255.0], dtype=torch.float32)

            padded_images = []
            padded_masks = []
            padded_card_masks = []
            for img, mask, cmask in zip(out_images, out_masks, out_card_masks):
                cur_h, cur_w, _ = img.shape
                if cur_h == max_h and cur_w == max_w:
                    padded_images.append(img)
                    padded_masks.append(mask)
                    padded_card_masks.append(cmask)
                    continue

                canvas_img = scanner_bg.view(1, 1, 3).repeat(max_h, max_w, 1)
                canvas_mask = torch.zeros((max_h, max_w), dtype=torch.float32)
                canvas_cmask = torch.zeros((max_h, max_w), dtype=torch.float32)

                off_y = (max_h - cur_h) // 2
                off_x = (max_w - cur_w) // 2

                canvas_img[off_y : off_y + cur_h, off_x : off_x + cur_w, :] = img
                canvas_mask[off_y : off_y + cur_h, off_x : off_x + cur_w] = mask
                canvas_cmask[off_y : off_y + cur_h, off_x : off_x + cur_w] = cmask

                padded_images.append(canvas_img)
                padded_masks.append(canvas_mask)
                padded_card_masks.append(canvas_cmask)

            out_images = padded_images
            out_masks = padded_masks
            out_card_masks = padded_card_masks

        # テキスト出力: 重複排除または改行結合
        unique_texts = list(dict.fromkeys(filter(None, rendered_texts)))
        caption_out = "\n".join(unique_texts) if unique_texts else (rendered_texts[0] if rendered_texts else "")

        return (
            torch.stack(out_images, dim=0),
            torch.stack(out_masks, dim=0),
            torch.stack(out_card_masks, dim=0),
            caption_out,
        )


NODE_CLASS_MAPPINGS = {
    "InstantFilmFrame": InstantFilmFrame,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "InstantFilmFrame": "Instant Film Frame (Caption & Emulation)",
}
