"""
InstantFilmFrame - 設定データクラス・5大プリセット・フォントおよびインク定義
"""
from dataclasses import dataclass
import datetime
import os
import random
from typing import Dict, Tuple, Any, Optional

# ディレクトリ基準パス
PACKAGE_ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(PACKAGE_ROOT, "fonts")

# フレーム種別と幾何学比率 (窓比率 w:h, マージン比率 [top, bottom, left, right] relative to min(w, h))
FRAME_SPECS: Dict[str, Dict[str, Any]] = {
    "Square (1:1)": {
        "aspect_ratio": 1.0,         # 1:1 正方形 (Polaroid 600 / SX-70)
        "margin_top": 0.08,          # 上余白
        "margin_bottom": 0.28,       # 下余白（顎・Chin）
        "margin_sides": 0.06,        # 左右余白
        "corner_radius": 0.02,       # 外枠角丸
        "inner_radius": 0.005,       # 内窓角丸
    },
    "Mini Vertical (3:4)": {
        "aspect_ratio": 0.75,        # 3:4 縦長 (instax mini)
        "margin_top": 0.09,
        "margin_bottom": 0.32,
        "margin_sides": 0.065,
        "corner_radius": 0.03,
        "inner_radius": 0.008,
    },
    "Wide (4:3)": {
        "aspect_ratio": 1.3333,      # 4:3 横長 (instax WIDE / Spectra)
        "margin_top": 0.08,
        "margin_bottom": 0.25,
        "margin_sides": 0.06,
        "corner_radius": 0.02,
        "inner_radius": 0.005,
    },
    "Keep Aspect": {
        "aspect_ratio": None,        # 元画像比率を維持 (Smart Margin)
        "margin_top": 0.08,
        "margin_bottom": 0.28,
        "margin_sides": 0.06,
        "corner_radius": 0.02,
        "inner_radius": 0.005,
    },
    "Keep Original": {
        "aspect_ratio": None,        # 互換用エイリアス
        "margin_top": 0.08,
        "margin_bottom": 0.28,
        "margin_sides": 0.06,
        "corner_radius": 0.02,
        "inner_radius": 0.005,
    },
    "Keep Aspect (Original)": {
        "aspect_ratio": None,        # 互換用エイリアス
        "margin_top": 0.08,
        "margin_bottom": 0.28,
        "margin_sides": 0.06,
        "corner_radius": 0.02,
        "inner_radius": 0.005,
    },
}

FRAME_ASPECTS = [
    "Square (1:1)",
    "Mini Vertical (3:4)",
    "Wide (4:3)",
    "Keep Aspect",
]

# クロップ位置アンカー定義 (9方向)
CROP_POSITIONS = [
    "Center",
    "Top",
    "Bottom",
    "Left",
    "Right",
    "Top-Left",
    "Top-Right",
    "Bottom-Left",
    "Bottom-Right",
]

# 紙面カラー・質感定義
PAPER_TONES: Dict[str, Dict[str, Any]] = {
    "Pure White": {
        "rgb": (248, 248, 246),
        "grain": 1.5,
        "dark": False,
    },
    "Warm Ivory": {
        "rgb": (245, 239, 226),
        "grain": 2.0,
        "dark": False,
    },
    "Aged Vintage": {
        "rgb": (236, 225, 202),
        "grain": 3.0,
        "dark": False,
    },
    "Matte Black": {
        "rgb": (28, 28, 30),
        "grain": 2.2,
        "dark": True,
    },
}

# インク色定義 (RGB)
INK_COLORS: Dict[str, Tuple[int, int, int]] = {
    "Marker Black": (28, 30, 34),
    "Ballpoint Blue": (32, 64, 150),
    "Sharpie Red": (195, 35, 40),
    "Posca Pink": (240, 70, 150),
    "Metallic Silver": (218, 222, 230),
    "Stamp Navy": (36, 60, 105),
}

# 手書きスタイル名 ⇄ フォントファイル対応
HANDWRITING_FONTS: Dict[str, str] = {
    "Traveler Marker (無造作な油性マジック)": "RocknRollOne-Regular.ttf",
    "Diary Pen (丁寧な日常ボールペン)": "ZenKurenaido-Regular.ttf",
    "Heisei Pop (放課後・チェキ丸文字)": "HachiMaruPop-Regular.ttf",
    "Archivist Note (几帳面な記録・万年筆)": "KleeOne-Regular.ttf",
    "Cinema Monologue (繊細な独白スクリプト)": "Yomogi-Regular.ttf",
    "English Script (流麗な英字ブラシ)": "CaveatBrush-Regular.ttf",
}

# フォントごとの視覚サイズ自動正規化係数 (Visual Size Normalization)
FONT_NORM_FACTORS: Dict[str, float] = {
    "Traveler Marker (無造作な油性マジック)": 0.95,
    "Diary Pen (丁寧な日常ボールペン)": 1.05,
    "Heisei Pop (放課後・チェキ丸文字)": 0.98,
    "Archivist Note (几帳面な記録・万年筆)": 1.06,
    "Cinema Monologue (繊細な独白スクリプト)": 1.10,
    "English Script (流麗な英字ブラシ)": 1.15,
}

# インク種別ごとの物理質感プロファイル (Ink Physics Profiles)
INK_PHYSICS: Dict[str, Dict[str, Any]] = {
    "Marker Black": {
        "pen_type": "marker",
        "bleed_radius": 0.6,          # エッジの微細滲み
        "unevenness": 0.12,           # インク濃度ムラ
        "opacity": 0.96,              # 透過度
        "glitter": 0.0,
    },
    "Ballpoint Blue": {
        "pen_type": "ballpoint",
        "bleed_radius": 0.2,
        "unevenness": 0.22,           # 筆圧によるかすれ
        "opacity": 0.88,
        "glitter": 0.0,
    },
    "Sharpie Red": {
        "pen_type": "marker",
        "bleed_radius": 0.7,
        "unevenness": 0.15,
        "opacity": 0.94,
        "glitter": 0.0,
    },
    "Posca Pink": {
        "pen_type": "posca",
        "bleed_radius": 0.3,
        "unevenness": 0.08,           # マットで均一な顔料インク
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Metallic Silver": {
        "pen_type": "metallic",
        "bleed_radius": 0.1,
        "unevenness": 0.25,
        "opacity": 0.92,
        "glitter": 0.40,              # 微細な金属ラメ反射
    },
    "Stamp Navy": {
        "pen_type": "stamp",
        "bleed_radius": 0.5,
        "unevenness": 0.30,           # ゴム印・万年筆特有のインク抜け・掠れ
        "opacity": 0.89,
        "glitter": 0.0,
    },
}

HANDWRITING_STYLES = list(HANDWRITING_FONTS.keys())

LAYOUT_MODES = [
    "Center Caption + Right Date",
    "Left Stacked (Caption & Date)",
    "Caption Only (Centered)",
    "Date Only (Bottom Right)",
]

# 5大スタイルプリセット
STYLE_PRESETS: Dict[str, Dict[str, Any]] = {
    "Custom": {},
    "Classic 70s Square (SX-70)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Warm Ivory",
        "emulation_strength": 75,
        "handwriting_style": "Traveler Marker (無造作な油性マジック)",
        "ink_color": "Marker Black",
        "layout_mode": "Center Caption + Right Date",
        "tone_profile": {
            "black_lift": (0.22, 0.17, 0.26),     # クラシックな濃厚青紫黒浮き
            "highlight_tint": (1.00, 0.88, 0.72), # 濃厚な夕暮れクリームハイライト
            "saturation": 0.82,
            "contrast": 1.22,
            "vignette": 0.68,                     # 深い周辺減光
            "grain": 3.0,
            "softness": 0.75,                     # プラスチックレンズの明確な柔らかさ
            "chroma_aberration": 3.0,             # 存在感のある周辺色収差 (px)
            "roller_unevenness": 0.08,            # ローラー薬液展開ムラ
        },
    },
    "Nostalgic 90s Snap (600)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "handwriting_style": "Diary Pen (丁寧な日常ボールペン)",
        "ink_color": "Ballpoint Blue",
        "layout_mode": "Center Caption + Right Date",
        "tone_profile": {
            "black_lift": (0.15, 0.22, 0.25),     # 90年代ポラ特有の青緑黒浮き
            "highlight_tint": (0.94, 0.98, 0.88),
            "saturation": 0.88,
            "contrast": 1.16,
            "vignette": 0.55,
            "grain": 2.4,
            "softness": 0.60,
            "chroma_aberration": 2.4,
            "roller_unevenness": 0.06,
        },
    },
    "Heisei Cheki Mini (Pop)": {
        "frame_aspect": "Mini Vertical (3:4)",
        "paper_tone": "Pure White",
        "emulation_strength": 55,
        "handwriting_style": "Heisei Pop (放課後・チェキ丸文字)",
        "ink_color": "Posca Pink",
        "layout_mode": "Left Stacked (Caption & Date)",
        "tone_profile": {
            "black_lift": (0.18, 0.12, 0.22),     # マゼンタ黒浮き
            "highlight_tint": (1.00, 0.92, 0.96), # 明るいハイキー
            "saturation": 1.18,
            "contrast": 1.08,
            "vignette": 0.40,
            "grain": 1.8,
            "softness": 0.50,
            "chroma_aberration": 1.8,
            "roller_unevenness": 0.04,
        },
    },
    "Archival Field Note (Doc)": {
        "frame_aspect": "Wide (4:3)",
        "paper_tone": "Aged Vintage",
        "emulation_strength": 70,
        "handwriting_style": "Archivist Note (几帳面な記録・万年筆)",
        "ink_color": "Stamp Navy",
        "layout_mode": "Left Stacked (Caption & Date)",
        "tone_profile": {
            "black_lift": (0.26, 0.22, 0.15),     # 濃厚なセピア・アンバー黒浮き
            "highlight_tint": (0.92, 0.86, 0.72),
            "saturation": 0.60,                   # 退色した彩度
            "contrast": 1.28,
            "vignette": 0.65,
            "grain": 3.8,                         # 粗い銀塩粒子
            "softness": 0.65,
            "chroma_aberration": 2.6,
            "roller_unevenness": 0.10,
        },
    },
    "Midnight Dark Frame (Noir)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Matte Black",
        "emulation_strength": 80,
        "handwriting_style": "Cinema Monologue (繊細な独白スクリプト)",
        "ink_color": "Metallic Silver",
        "layout_mode": "Center Caption + Right Date",
        "tone_profile": {
            "black_lift": (0.08, 0.14, 0.25),     # クールダーク
            "highlight_tint": (0.84, 0.90, 1.00), # 青白いシネマティックハイライト
            "saturation": 0.68,
            "contrast": 1.40,
            "vignette": 0.78,                     # 強烈なトンネル減光
            "grain": 2.8,
            "softness": 0.75,
            "chroma_aberration": 3.2,
            "roller_unevenness": 0.08,
        },
    },
}


@dataclass
class InstantFrameConfig:
    style_preset: str = "Classic 70s Square (SX-70)"
    frame_aspect: str = "Square (1:1)"
    paper_tone: str = "Warm Ivory"
    emulation_strength: int = 65  # 0 to 100 (現像エミュレーション)
    paper_texture: int = 70       # 0 to 100 (印画紙物理スキャン質感・経年劣化)
    caption_text: str = ""
    date_string: str = "'98 12 24"
    handwriting_style: str = "Traveler Marker (無造作な油性マジック)"
    ink_color: str = "Marker Black"
    layout_mode: str = "Center Caption + Right Date"
    font_scale: float = 1.0
    crop_position: str = "Center" # 9方向アンカー ("Center", "Top", "Top-Right", etc.)
    crop_zoom: float = 1.0        # クロップズーム倍率 (1.0〜3.0)
    pan_x: float = 0.0            # 水平微調整 (-1.0〜1.0)
    pan_y: float = 0.0            # 垂直微調整 (-1.0〜1.0)
    seed: int = 0


def resolve_date_string(date_string: str, seed: int = 0) -> str:
    raw = str(date_string).strip()
    if not raw:
        return ""
    key = raw.lower()
    if key in ("auto", "today", "now"):
        now = datetime.datetime.now()
        return now.strftime("'%y %m %d")
    if key == "random":
        rng = random.Random(seed)
        year = rng.randint(1975, 2005)
        month = rng.randint(1, 12)
        day = rng.randint(1, 28)
        return f"'{year % 100:02d} {month:02d} {day:02d}"
    return raw
