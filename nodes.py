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
        FRAME_ASPECTS,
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
        FRAME_ASPECTS,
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
                "style_preset": (list(STYLE_PRESETS.keys()), {"default": "Classic 70s Square (SX-70)"}),
                "frame_aspect": (list(FRAME_ASPECTS.keys()), {"default": "Square (1:1)"}),
                "paper_tone": (list(PAPER_TONES.keys()), {"default": "Warm Ivory"}),
                "emulation_strength": ("INT", {"default": 65, "min": 0, "max": 100, "step": 1, "display": "slider"}),
                "paper_texture": ("INT", {"default": 70, "min": 0, "max": 100, "step": 1, "display": "slider"}),
                "caption_text": ("STRING", {"default": "", "multiline": False}),
                "date_string": ("STRING", {"default": "'98 12 24"}),
                "handwriting_style": (HANDWRITING_STYLES, {"default": "Traveler Marker (無造作な油性マジック)"}),
                "ink_color": (list(INK_COLORS.keys()), {"default": "Marker Black"}),
                "layout_mode": (LAYOUT_MODES, {"default": "Center Caption + Right Date"}),
                "font_scale": ("FLOAT", {"default": 1.0, "min": 0.5, "max": 2.0, "step": 0.05}),
            },
            "optional": {
                "pan_x": ("FLOAT", {"default": 0.0, "min": -1.0, "max": 1.0, "step": 0.05}),
                "pan_y": ("FLOAT", {"default": 0.0, "min": -1.0, "max": 1.0, "step": 0.05}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("image", "window_mask", "caption_out")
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
        style_preset: str,
        frame_aspect: str,
        paper_tone: str,
        emulation_strength: int,
        paper_texture: int = 70,
        caption_text: str = "",
        date_string: str = "'98 12 24",
        handwriting_style: str = "Traveler Marker (無造作な油性マジック)",
        ink_color: str = "Marker Black",
        layout_mode: str = "Center Caption + Right Date",
        font_scale: float = 1.0,
        pan_x: float = 0.0,
        pan_y: float = 0.0,
        seed: int = 0,
    ):
        config = InstantFrameConfig(
            style_preset=style_preset,
            frame_aspect=frame_aspect,
            paper_tone=paper_tone,
            emulation_strength=emulation_strength,
            paper_texture=paper_texture,
            caption_text=caption_text,
            date_string=date_string,
            handwriting_style=handwriting_style,
            ink_color=ink_color,
            layout_mode=layout_mode,
            font_scale=font_scale,
            pan_x=pan_x,
            pan_y=pan_y,
            seed=seed,
        )

        batch_size = image.shape[0]
        out_images = []
        out_masks = []
        last_text = ""

        for i in range(batch_size):
            img_np = image[i].detach().cpu().numpy().astype(np.float32)
            rendered_img, window_mask, rendered_text = render_instant_film_frame(img_np, config)
            out_images.append(torch.from_numpy(rendered_img))
            out_masks.append(torch.from_numpy(window_mask))
            last_text = rendered_text

        return (torch.stack(out_images, dim=0), torch.stack(out_masks, dim=0), last_text)


NODE_CLASS_MAPPINGS = {
    "InstantFilmFrame": InstantFilmFrame,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "InstantFilmFrame": "Instant Film Frame (Caption & Emulation)",
}
