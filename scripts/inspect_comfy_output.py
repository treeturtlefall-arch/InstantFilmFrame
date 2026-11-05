import os
from PIL import Image

output_dir = r"C:\Users\coffe\Documents\ComfyUI\output"
files = [f for f in os.listdir(output_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]

print(f"Total images found: {len(files)}")
for f in files[:15]:
    path = os.path.join(output_dir, f)
    try:
        with Image.open(path) as img:
            print(f"{f}: size={img.size}, mode={img.mode}")
    except Exception as e:
        print(f"{f}: error={e}")
