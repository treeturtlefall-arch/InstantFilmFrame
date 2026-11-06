"""
InstantFilmFrame - パフォーマンス＆レンダリング速度ベンチマークスクリプト
1024x768 および 1024x1536（高解像度ポートレート）での実行時間を計測します。
"""
import time
import os
import sys
import numpy as np

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from instant_config import InstantFrameConfig
import instant_frame as iff


def run_benchmark():
    print("=" * 60)
    print("  InstantFilmFrame Rendering Benchmark")
    print("=" * 60)

    # 1. 1024x768 Standard Landscape/Portrait
    img_std = np.random.rand(1024, 768, 3).astype(np.float32)

    # Warmup
    cfg_warmup = InstantFrameConfig(caption_text="Warmup", seed=1)
    iff.render_instant_film_frame(img_std, cfg_warmup)

    # Case A: paper_texture = 50 (Default)
    cfg_def = InstantFrameConfig(
        caption_text="渋谷の夕暮れ、琥珀の微睡み。1998",
        date_string="'98 12 24",
        paper_texture=50,
        emulation_strength=65,
        seed=42,
    )
    t0 = time.perf_counter()
    n_runs = 5
    for _ in range(n_runs):
        iff.render_instant_film_frame(img_std, cfg_def)
    t_def = (time.perf_counter() - t0) / n_runs * 1000

    # Case B: paper_texture = 100 (Extreme Aging)
    cfg_vintage = InstantFrameConfig(
        caption_text="渋谷の夕暮れ、琥珀の微睡み。1998",
        date_string="'98 12 24",
        paper_texture=100,
        emulation_strength=65,
        seed=42,
    )
    t0 = time.perf_counter()
    for _ in range(n_runs):
        iff.render_instant_film_frame(img_std, cfg_vintage)
    t_vin = (time.perf_counter() - t0) / n_runs * 1000

    # Case C: Empty text (Fast Path)
    cfg_empty = InstantFrameConfig(
        caption_text="",
        date_string="",
        paper_texture=50,
        emulation_strength=65,
        seed=42,
    )
    t0 = time.perf_counter()
    for _ in range(n_runs):
        iff.render_instant_film_frame(img_std, cfg_empty)
    t_emp = (time.perf_counter() - t0) / n_runs * 1000

    # Case D: Non-destructive bypass (emulation_strength = 0)
    cfg_zero = InstantFrameConfig(
        caption_text="Bypass",
        paper_texture=50,
        emulation_strength=0,
        seed=42,
    )
    t0 = time.perf_counter()
    for _ in range(n_runs):
        iff.render_instant_film_frame(img_std, cfg_zero)
    t_zero = (time.perf_counter() - t0) / n_runs * 1000

    print(f"[Input 1024x768]")
    print(f"  - paper_texture=50 (Default)      : {t_def:6.2f} ms")
    print(f"  - paper_texture=100 (Extreme Aging): {t_vin:6.2f} ms")
    print(f"  - empty caption/date (Fast Path)  : {t_emp:6.2f} ms")
    print(f"  - emulation_strength=0 (Bypass)   : {t_zero:6.2f} ms")

    # 2. 1024x1536 High-Res Vertical
    img_tall = np.random.rand(1536, 1024, 3).astype(np.float32)
    t0 = time.perf_counter()
    for _ in range(3):
        iff.render_instant_film_frame(img_tall, cfg_def)
    t_tall = (time.perf_counter() - t0) / 3 * 1000

    print(f"\n[Input 1536x1024 (High-Res)]")
    print(f"  - paper_texture=50 (Default)      : {t_tall:6.2f} ms")
    print("=" * 60)


if __name__ == "__main__":
    run_benchmark()
