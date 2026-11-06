"""
InstantFilmFrame - 設定データクラス・幾何学仕様・トーンプロファイル・フォントおよびインク定義
"""
from dataclasses import dataclass
import datetime
import os
import random
from typing import Dict, Tuple, Any, Optional

# ディレクトリ基準パス
PACKAGE_ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(PACKAGE_ROOT, "fonts")

# Level 1: 構図選択肢 (Frame Formats)
FRAME_FORMATS = [
    "Portrait (Vertical)",
    "Square (Polaroid)",
    "Landscape (Wide)",
]

# Level 2: アスペクト適合方式 (Fit Modes)
FIT_MODES = [
    "Crop to Window",
    "Auto Aspect",
    "Keep Aspect",
]

# 実在フィルム規格の物理実測値に基づく幾何学プロポーション
# 基準寸法: s_ref = min(win_w, win_h)
FRAME_SPECS: Dict[str, Dict[str, Any]] = {
    # 1. instax mini (チェキ) 縦長
    # 写真窓: 46mm × 62mm (比率約 0.7419 ≈ 3:4) / 外枠: 54mm × 86mm (クレカ比率 1:1.593)
    "Portrait (Vertical)": {
        "aspect_ratio": 46.0 / 62.0,  # 0.741935...
        "margin_top": 0.130,          # 上余白 (実測 6.0mm / 46.0mm)
        "margin_bottom": 0.391,       # 下余白・顎 (実測 18.0mm / 46.0mm)
        "margin_sides": 0.087,        # 左右余白 (実測 4.0mm / 46.0mm)
        "corner_radius": 0.035,       # 外枠角丸
        "inner_radius": 0.008,        # 内窓ダイカット角丸
    },
    # 2. Polaroid 600 / SX-70 正方形
    # 写真窓: 79mm × 79mm (1:1) / 外枠: 88.5mm × 107.5mm (1:1.215)
    "Square (Polaroid)": {
        "aspect_ratio": 1.0,          # 1:1 正方形
        "margin_top": 0.063,          # 上余白 (実測 5.0mm / 79.0mm)
        "margin_bottom": 0.297,       # 下余白・顎 (実測 23.5mm / 79.0mm)
        "margin_sides": 0.060,        # 左右余白 (実測 4.75mm / 79.0mm)
        "corner_radius": 0.020,
        "inner_radius": 0.005,
    },
    # 3. instax WIDE 横長
    # 写真窓: 99mm × 62mm (比率約 1.5968 ≈ 16:10) / 外枠: 108mm × 86mm (1.256:1)
    "Landscape (Wide)": {
        "aspect_ratio": 99.0 / 62.0,  # 1.596774...
        "margin_top": 0.081,          # 上余白 (実測 5.0mm / 62.0mm)
        "margin_bottom": 0.306,       # 下余白・顎 (実測 19.0mm / 62.0mm)
        "margin_sides": 0.073,        # 左右余白 (実測 4.5mm / 62.0mm)
        "corner_radius": 0.020,
        "inner_radius": 0.005,
    },
}

# クロップ位置アンカー定義 (9方向 + スマート被写体自動)
CROP_POSITIONS = [
    "Center",
    "Auto (Smart Subject)",
    "Top",
    "Bottom",
    "Left",
    "Right",
    "Top-Left",
    "Top-Right",
    "Bottom-Left",
    "Bottom-Right",
]

# 独立フィルム現像トーンプロファイル
FILM_TONES: Dict[str, Dict[str, Any]] = {
    "Auto (構図連動)": {},
    "Modern Clear (instax風ハイキー)": {
        "black_lift": (0.16, 0.12, 0.20),     # マゼンタ寄りのクリアな黒浮き
        "highlight_tint": (1.00, 0.94, 0.97), # 明るい人肌ハイキー
        "saturation": 1.15,
        "contrast": 1.10,
        "vignette": 0.42,
        "grain": 1.8,
        "softness": 0.45,
        "chroma_aberration": 1.8,
        "roller_unevenness": 0.04,
    },
    "70s Warm Vintage (SX-70風濃厚暖色)": {
        "black_lift": (0.22, 0.17, 0.26),     # クラシックな濃厚青紫黒浮き
        "highlight_tint": (1.00, 0.88, 0.72), # 濃厚な夕暮れクリームハイライト
        "saturation": 0.82,
        "contrast": 1.22,
        "vignette": 0.68,                     # 深い周辺減光
        "grain": 3.0,
        "softness": 0.75,
        "chroma_aberration": 3.0,
        "roller_unevenness": 0.08,
    },
    "90s Cool Snap (600風青緑スナップ)": {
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
    "Archival Sepia (几帳面な記録・セピア)": {
        "black_lift": (0.26, 0.22, 0.15),     # 濃厚なセピア・アンバー黒浮き
        "highlight_tint": (0.92, 0.86, 0.72),
        "saturation": 0.60,
        "contrast": 1.28,
        "vignette": 0.65,
        "grain": 3.8,
        "softness": 0.65,
        "chroma_aberration": 2.6,
        "roller_unevenness": 0.10,
    },
    "Cinematic Noir (クール退色シネマ)": {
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
    "Bypass (色調変更なし)": {
        "black_lift": (0.0, 0.0, 0.0),
        "highlight_tint": (1.0, 1.0, 1.0),
        "saturation": 1.0,
        "contrast": 1.0,
        "vignette": 0.0,
        "grain": 0.0,
        "softness": 0.0,
        "chroma_aberration": 0.0,
        "roller_unevenness": 0.0,
    },
}

# 構図連動デフォルトトーン（Smart Default）
DEFAULT_FORMAT_TONES: Dict[str, str] = {
    "Portrait (Vertical)": "Modern Clear (instax風ハイキー)",
    "Square (Polaroid)": "70s Warm Vintage (SX-70風濃厚暖色)",
    "Landscape (Wide)": "90s Cool Snap (600風青緑スナップ)",
}

# 構図連動デフォルト用紙
DEFAULT_FORMAT_PAPERS: Dict[str, str] = {
    "Portrait (Vertical)": "Pure White",
    "Square (Polaroid)": "Warm Ivory",
    "Landscape (Wide)": "Pure White",
}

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

PAPER_CHOICES = ["Auto (構図連動)"] + list(PAPER_TONES.keys())

# インク色定義 (RGB)
INK_COLORS: Dict[str, Tuple[int, int, int]] = {
    # 1. 定番・油性マーカー (マッキー系)
    "Marker Black (油性マッキー黒)": (24, 25, 28),
    "Marker Red (油性マッキー赤)": (208, 32, 40),
    "Marker Blue (油性マッキー青)": (26, 68, 172),
    # 2. アイドル・デコ (ポスカ顔料系)
    "Posca Pink (アイドルピンク)": (246, 65, 142),
    "Posca Yellow (ビビッドイエロー)": (226, 162, 8),      # 白地でも白飛びしない濃厚カナリアイエロー
    "Posca Sky Blue (パステルスカイ)": (54, 184, 240),
    "Posca Lime (パステルグリーン)": (52, 160, 56),        # 白地でも輪郭が立つ高視認性ライムグリーン
    "Posca Violet (ラベンダーパープル)": (162, 86, 212),
    "Posca Orange (ビビッドオレンジ)": (232, 88, 16),       # 白飛びを防ぎパキッと締まる高発色オレンジ
    "Posca White (不透明ホワイト)": (252, 252, 254),
    # 3. キラキラ・金属粉 (メタリックラメ系)
    "Glitter Gold (ゴールドラメ)": (226, 186, 88),
    "Metallic Silver (シルバーラメ)": (218, 222, 230),
    # 4. クラシック・記録 (ボールペン・スタンプ系)
    "Ballpoint Blue (青ボールペン)": (32, 64, 150),
    "Stamp Navy (記録スタンプ紺)": (36, 60, 105),
}

# 旧キー後方互換エイリアス
INK_COLOR_ALIASES: Dict[str, str] = {
    "Marker Black": "Marker Black (油性マッキー黒)",
    "Sharpie Red": "Marker Red (油性マッキー赤)",
    "Posca Pink": "Posca Pink (アイドルピンク)",
    "Metallic Silver": "Metallic Silver (シルバーラメ)",
    "Ballpoint Blue": "Ballpoint Blue (青ボールペン)",
    "Stamp Navy": "Stamp Navy (記録スタンプ紺)",
}

# 手書きスタイル枠（第1階層カテゴリ）
HANDWRITING_STYLES = [
    "Diary Pen (日常メモ・大人の走り書き)",
    "Heisei Pop (チェキ・ポスカ丸文字)",
    "Traveler Marker (太マーカー・油性マジック)",
    "Archivist Note (万年筆・記録・古文書)",
    "Cinema Monologue (繊細独白・英字スクリプト)",
    "All Fonts (全書体から選択)",
]

# 手書きスタイル枠ごとの収録フォント選択肢（第2階層バリエーション）
STYLE_FONT_GROUPS: Dict[str, list] = {
    "Diary Pen (日常メモ・大人の走り書き)": [
        "Auto",
        "適当ポエム (無造作日常メモ)",
        "適当ポエム Bold (サインペン)",
        "Zen Kurenaido (丁寧ボールペン)",
        "Yomogi (繊細独白)",
        "851手書き雑 (殴り書きメモ)",
        "無心 (脱力手書き)",
    ],
    "Heisei Pop (チェキ・ポスカ丸文字)": [
        "Auto",
        "瀬戸フォント (親しみ丸文字)",
        "Hachi Maru Pop (昭和平成ポップ)",
        "FZコロタ (カフェ細字)",
    ],
    "Traveler Marker (太マーカー・油性マジック)": [
        "Auto",
        "適当ポエム Bold (サインペン)",
        "Yusei Magic (油性マジック)",
        "851マカポップ (太マーカー)",
        "RocknRoll One (活字ポップ)",
    ],
    "Archivist Note (万年筆・記録・古文書)": [
        "Auto",
        "Yuji Syuku (佑字 肅・万年筆)",
        "Klee One (几帳面硬筆)",
        "なにフォント (筆ペン)",
        "851チカラヅヨク (感情筆致)",
    ],
    "Cinema Monologue (繊細独白・英字スクリプト)": [
        "Auto",
        "しねきゃぷしょん (映画字幕)",
        "Caveat Brush (流麗英字)",
        "Pinyon Script (流麗カリグラフィー)",
        "Slackside One (脱力サインペン)",
    ],
}

# 全フォント一覧 (全20書体)
ALL_AVAILABLE_FONTS = [
    # Traveler系
    "Yusei Magic (油性マジック)",
    "851マカポップ (太マーカー)",
    "RocknRoll One (活字ポップ)",
    # Diary系
    "適当ポエム (無造作日常メモ)",
    "適当ポエム Bold (サインペン)",
    "Zen Kurenaido (丁寧ボールペン)",
    "Yomogi (繊細独白)",
    "851手書き雑 (殴り書きメモ)",
    "無心 (脱力手書き)",
    # Heisei系
    "瀬戸フォント (親しみ丸文字)",
    "Hachi Maru Pop (昭和平成ポップ)",
    "FZコロタ (カフェ細字)",
    # Archivist系
    "Yuji Syuku (佑字 肅・万年筆)",
    "Klee One (几帳面硬筆)",
    "なにフォント (筆ペン)",
    "851チカラヅヨク (感情筆致)",
    # Cinema / English系
    "しねきゃぷしょん (映画字幕)",
    "Caveat Brush (流麗英字)",
    "Pinyon Script (流麗カリグラフィー)",
    "Slackside One (脱力サインペン)",
]
STYLE_FONT_GROUPS["All Fonts (全書体から選択)"] = ["Auto"] + ALL_AVAILABLE_FONTS

# スタイル枠 Auto 時の推奨デフォルトフォント
STYLE_DEFAULT_FONTS: Dict[str, str] = {
    "Diary Pen (日常メモ・大人の走り書き)": "適当ポエム (無造作日常メモ)",
    "Heisei Pop (チェキ・ポスカ丸文字)": "瀬戸フォント (親しみ丸文字)",
    "Traveler Marker (太マーカー・油性マジック)": "適当ポエム Bold (サインペン)",
    "Archivist Note (万年筆・記録・古文書)": "Yuji Syuku (佑字 肅・万年筆)",
    "Cinema Monologue (繊細独白・英字スクリプト)": "しねきゃぷしょん (映画字幕)",
    "All Fonts (全書体から選択)": "適当ポエム (無造作日常メモ)",
}

# 全フォント候補（ComfyUIウィジェット用フラット一覧）
FONT_CHOICES = ["Auto"] + ALL_AVAILABLE_FONTS

# 手書きフォント名 ⇄ ファイル名マッピング (全20書体)
HANDWRITING_FONTS: Dict[str, str] = {
    # 1. Traveler Marker系
    "Yusei Magic (油性マジック)": "YuseiMagic-Regular.ttf",
    "851マカポップ (太マーカー)": "851MkPOP_101.ttf",
    "RocknRoll One (活字ポップ)": "RocknRollOne-Regular.ttf",
    # 2. Diary Pen系
    "適当ポエム (無造作日常メモ)": "TekitouPoem.ttf",
    "適当ポエム Bold (サインペン)": "TekitouPoem_Bold.ttf",
    "Zen Kurenaido (丁寧ボールペン)": "ZenKurenaido-Regular.ttf",
    "851手書き雑 (殴り書きメモ)": "851tegaki_zatsu_normal_0883.ttf",
    "無心 (脱力手書き)": "mushin.otf",
    # 3. Heisei Pop系
    "瀬戸フォント (親しみ丸文字)": "SetoFont.ttf",
    "Hachi Maru Pop (昭和平成ポップ)": "HachiMaruPop-Regular.ttf",
    "FZコロタ (カフェ細字)": "FZ-Korota-light.ttf",
    # 4. Archivist Note系
    "Yuji Syuku (佑字 肅・万年筆)": "YujiSyuku-Regular.ttf",
    "Klee One (几帳面硬筆)": "KleeOne-Regular.ttf",
    "なにフォント (筆ペン)": "NaniFont-Regular.ttf",
    "851チカラヅヨク (感情筆致)": "851CHIKARA-DZUYOKU_kanaA_004.ttf",
    # 5. Cinema Monologue / English系
    "しねきゃぷしょん (映画字幕)": "cinecaption.ttf",
    "Pinyon Script (流麗カリグラフィー)": "PinyonScript-Regular.ttf",
    "Yomogi (繊細独白)": "Yomogi-Regular.ttf",
    "Caveat Brush (流麗英字)": "CaveatBrush-Regular.ttf",
    "Slackside One (脱力サインペン)": "SlacksideOne-Regular.ttf",
}

# フォントごとの視覚サイズ自動正規化係数 (Visual Size Normalization)
FONT_NORM_FACTORS: Dict[str, float] = {
    # 1. Traveler Marker系
    "Yusei Magic (油性マジック)": 0.98,
    "851マカポップ (太マーカー)": 0.95,
    "RocknRoll One (活字ポップ)": 0.95,
    # 2. Diary Pen系
    "適当ポエム (無造作日常メモ)": 1.05,
    "適当ポエム Bold (サインペン)": 1.05,
    "Zen Kurenaido (丁寧ボールペン)": 1.05,
    "851手書き雑 (殴り書きメモ)": 1.08,
    "無心 (脱力手書き)": 1.04,
    # 3. Heisei Pop系
    "瀬戸フォント (親しみ丸文字)": 1.00,
    "Hachi Maru Pop (昭和平成ポップ)": 0.98,
    "FZコロタ (カフェ細字)": 1.12,
    # 4. Archivist Note系
    "Yuji Syuku (佑字 肅・万年筆)": 1.05,
    "Klee One (几帳面硬筆)": 1.06,
    "なにフォント (筆ペン)": 1.00,
    "851チカラヅヨク (感情筆致)": 1.02,
    # 5. Cinema Monologue / English系
    "しねきゃぷしょん (映画字幕)": 1.04,
    "Pinyon Script (流麗カリグラフィー)": 1.25,
    "Yomogi (繊細独白)": 1.10,
    "Caveat Brush (流麗英字)": 1.15,
    "Slackside One (脱力サインペン)": 1.18,
}

# 全水準漢字を網羅するフォールバックフォント（約16,100字収録）
FALLBACK_FONT_FILE = "TekitouPoem.ttf"

# ファイル名 ⇄ 視覚正規化係数マッピング
FONT_FILE_NORM_FACTORS: Dict[str, float] = {}
for _disp_name, _file_name in HANDWRITING_FONTS.items():
    if _disp_name in FONT_NORM_FACTORS:
        FONT_FILE_NORM_FACTORS[_file_name] = FONT_NORM_FACTORS[_disp_name]
FONT_FILE_NORM_FACTORS[FALLBACK_FONT_FILE] = FONT_NORM_FACTORS.get("適当ポエム (無造作日常メモ)", 1.05)


def get_font_norm_factor(font_key_or_file: str) -> float:
    """フォント表示名またはファイル名から視覚正規化係数を取得する"""
    if not font_key_or_file:
        return 1.0
    if font_key_or_file in FONT_NORM_FACTORS:
        return FONT_NORM_FACTORS[font_key_or_file]
    if font_key_or_file in FONT_FILE_NORM_FACTORS:
        return FONT_FILE_NORM_FACTORS[font_key_or_file]
    # ファイル名ベース（パス付き等）
    base = os.path.basename(font_key_or_file)
    return FONT_FILE_NORM_FACTORS.get(base, 1.0)


# インク種別ごとの物理質感プロファイル (Ink Physics Profiles)
INK_PHYSICS: Dict[str, Dict[str, Any]] = {
    # 1. 定番・油性マーカー (マッキー系)
    "Marker Black (油性マッキー黒)": {
        "pen_type": "marker",
        "bleed_radius": 0.65,         # フェルト芯から染み出る微小滲み
        "unevenness": 0.12,          # インク溜まり・濃度ムラ
        "opacity": 0.96,             # 濃厚な油性染料
        "glitter": 0.0,
    },
    "Marker Red (油性マッキー赤)": {
        "pen_type": "marker",
        "bleed_radius": 0.65,
        "unevenness": 0.14,
        "opacity": 0.95,
        "glitter": 0.0,
    },
    "Marker Blue (油性マッキー青)": {
        "pen_type": "marker",
        "bleed_radius": 0.60,
        "unevenness": 0.14,
        "opacity": 0.95,
        "glitter": 0.0,
    },
    # 2. アイドル・デコ (ポスカ顔料系: 高隠蔽・マット均一)
    "Posca Pink (アイドルピンク)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca Yellow (ビビッドイエロー)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca Sky Blue (パステルスカイ)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca Lime (パステルグリーン)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca Violet (ラベンダーパープル)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca Orange (ビビッドオレンジ)": {
        "pen_type": "posca",
        "bleed_radius": 0.25,
        "unevenness": 0.06,
        "opacity": 0.99,
        "glitter": 0.0,
    },
    "Posca White (不透明ホワイト)": {
        "pen_type": "posca",
        "bleed_radius": 0.20,
        "unevenness": 0.04,
        "opacity": 1.00,
        "glitter": 0.0,
    },
    # 3. キラキラ・金属粉 (メタリックラメ系: スペキュラ反射)
    "Glitter Gold (ゴールドラメ)": {
        "pen_type": "metallic",
        "bleed_radius": 0.10,
        "unevenness": 0.22,
        "opacity": 0.95,
        "glitter": 0.45,
    },
    "Metallic Silver (シルバーラメ)": {
        "pen_type": "metallic",
        "bleed_radius": 0.10,
        "unevenness": 0.25,
        "opacity": 0.92,
        "glitter": 0.40,
    },
    # 4. クラシック・記録 (ボールペン・スタンプ系)
    "Ballpoint Blue (青ボールペン)": {
        "pen_type": "ballpoint",
        "bleed_radius": 0.20,
        "unevenness": 0.22,          # 筆圧かすれ・高周波スクラッチ
        "opacity": 0.88,
        "glitter": 0.0,
    },
    "Stamp Navy (記録スタンプ紺)": {
        "pen_type": "stamp",
        "bleed_radius": 0.50,
        "unevenness": 0.30,          # ゴム印・万年筆のインク抜け・かすれ
        "opacity": 0.89,
        "glitter": 0.0,
    },
}


def resolve_ink_key(key: str) -> str:
    """旧キーや略称を正規のインクカラー名へ解決する"""
    if not key:
        return "Marker Black (油性マッキー黒)"
    if key in INK_COLORS:
        return key
    if key in INK_COLOR_ALIASES:
        return INK_COLOR_ALIASES[key]
    lower_k = key.strip().lower()
    for full_key in INK_COLORS.keys():
        if full_key.lower().startswith(lower_k) or lower_k in full_key.lower():
            return full_key
    return "Marker Black (油性マッキー黒)"


def get_ink_color_rgb(key: str) -> Tuple[int, int, int]:
    canonical = resolve_ink_key(key)
    return INK_COLORS.get(canonical, (24, 25, 28))


def get_ink_physics(key: str) -> Dict[str, Any]:
    canonical = resolve_ink_key(key)
    return INK_PHYSICS.get(canonical, INK_PHYSICS["Marker Black (油性マッキー黒)"])

LAYOUT_MODES = [
    "Center Caption + Right Date",
    "Left Stacked (Caption & Date)",
    "Caption Only (Centered)",
    "Date Only (Bottom Right)",
]


@dataclass
class InstantFrameConfig:
    # Level 1: 構図選択
    frame_format: str = "Portrait (Vertical)"
    # Level 2: アスペクト適合
    fit_mode: str = "Crop to Window"
    # Level 3: 現像エミュレーション
    emulation_strength: int = 65  # 0 to 100
    # Level 4: 印画紙マテリアル
    paper_tone: str = "Auto (構図連動)"
    paper_texture: int = 50       # 0 to 100
    # Level 5: 手書きタイポグラフィ
    caption_text: str = ""
    date_string: str = "today"
    handwriting_style: str = "Diary Pen (日常メモ・大人の走り書き)"
    font_choice: str = "Auto"
    ink_color: str = "Marker Black (油性マッキー黒)"
    layout_mode: str = "Center Caption + Right Date"
    font_scale: float = 1.0
    handwriting_wobble: int = 50  # 0 to 100
    # クロップ微調整
    crop_position: str = "Center"
    crop_zoom: float = 1.0
    pan_x: float = 0.0
    pan_y: float = 0.0
    seed: int = 0
    # スマート被写体フレーミング (SAMマスク / AIエージェント共通)
    subject_mask: Optional[Any] = None  # np.ndarray [H, W] float32
    subject_bbox: Optional[Tuple[float, float, float, float]] = None  # (x0, y0, x1, y1) in 0.0~1.0
    focus_point: Optional[Tuple[float, float]] = None  # (cx, cy) in 0.0~1.0
    # 独立フィルム現像トーン（構図連動 Smart Default または個別指定）
    film_tone: str = "Auto (構図連動)"


def resolve_date_string(date_string: str, seed: int = 0) -> str:
    """
    日付文字列を解決する。
    - 'today' または 'custom'（未指定時）: 今日の日付 ('%y %m %d)
    - 'random': 1975〜2005年のランダムな過去日付
    - 自由記述（例: '98 08 15, 2024.12.24 等）: そのまま印字
    """
    raw = str(date_string).strip()
    if not raw:
        return ""
    key = raw.lower()
    if key in ("today", "custom"):
        now = datetime.datetime.now()
        return now.strftime("'%y %m %d")
    if key == "random":
        rng = random.Random(seed)
        year = rng.randint(1975, 2005)
        month = rng.randint(1, 12)
        day = rng.randint(1, 28)
        return f"'{year % 100:02d} {month:02d} {day:02d}"
    return raw


def resolve_handwriting_font(
    style_name: Optional[str] = None,
    font_choice: Optional[str] = None,
) -> Tuple[str, float]:
    """
    スタイル枠 (style_name) とフォント選択 (font_choice) から、
    使用するフォントファイル名と視覚正規化係数を解決する。
    """
    eff_style = style_name or "Diary Pen (日常メモ・大人の走り書き)"
    eff_choice = (font_choice or "").strip()

    # 1. font_choice が Auto または未指定の場合
    if not eff_choice or eff_choice == "Auto" or eff_choice.startswith("Auto"):
        font_key = STYLE_DEFAULT_FONTS.get(eff_style, "適当ポエム (無造作日常メモ)")
    else:
        font_key = eff_choice

    # 2. フォントファイル名の特定
    font_file = HANDWRITING_FONTS.get(font_key)
    if not font_file:
        if font_key.endswith(".ttf") or font_key.endswith(".otf"):
            font_file = font_key
        else:
            font_file = FALLBACK_FONT_FILE

    # 3. 正規化係数の取得
    norm_factor = get_font_norm_factor(font_key)
    if norm_factor == 1.0 and font_file:
        norm_factor = get_font_norm_factor(font_file)
    return font_file, norm_factor
