import os
import sys
import time
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from instant_config import InstantFrameConfig
from instant_frame import render_instant_film_frame

src = r"C:\Users\coffe\Downloads\昭和王子\14354540540_0c951f7dda_o.jpg"
im = Image.open(src).convert("RGB")
im.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
arr = np.array(im, dtype=np.float32) / 255.0

cfg = InstantFrameConfig(
    frame_format="Landscape (Wide)",
    fit_mode="Crop to Window",
    emulation_strength=65,
    caption_text="王子駅前・昭和の面影",
    date_string="'82 10 24",
    handwriting_style="Traveler Marker (Chisel Tip)",
    font_choice="Auto",
    ink_color="Ballpoint Blue (Ballpoint)",
    seed=42,
)

t0 = time.time()
res, _, _, txt = render_instant_film_frame(arr, cfg)
t1 = time.time()
print(f"Rendered text: {txt}, shape={res.shape}, elapsed={t1-t0:.2f}s")

out_dir = r"C:\Users\coffe\Downloads\昭和王子_InstantFilmFrame_Test"
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "test_single.png")
Image.fromarray((res * 255.0).astype(np.uint8)).save(out_path)
print(f"Saved: {out_path}")
