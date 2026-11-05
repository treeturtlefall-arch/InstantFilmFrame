# InstantFilmFrame 仕様書 (SPEC.md)

インスタント写真（ポラロイド / チェキ等）の物理フレーム質感、0〜100で調整可能な化学現像エミュレーション、そして余白への手書き文字（書き手の個性・インク物理質感）と日時記入を再現する仕様書。

---

## 1. パイプライン全体構造

入力画像（RGB）に対し、以下の4ステージでインスタント写真を生成する：

```
[ 入力画像 (H, W, 3) ]
         │
         ▼
[ Stage 1: 窓トリミング & アスペクト適合 (Window Cropping / Aspect Fit) ]
  ・Crop (Fill): 実在フィルム規格の窓いっぱいに切り抜き (正方形 1:1 / ミニチェキ縦 3:4 / ワイド 4:3)
  ・Keep Aspect: 元画像比率を100%維持し、最適な専用外枠 (Smart Margin) を自動付与
  ・9方向アンカー (Center / 四隅 / 上下左右) とズーム倍率 (crop_zoom: 1.0〜3.0) による端・四隅の自由切り抜き
  ・pan_x / pan_y による構図微調整 (Crop 選択時)
         │
         ▼
[ Stage 2: 0〜100 光学・化学現像エミュレーション (Optical & Chemical Pipeline) ]
  ・Step 2.1: プラスチックレンズ光学緩和 (Optical Softness)
  ・Step 2.2: 水平・周辺微小色収差 (Subtle Chromatic Aberration)
  ・Step 2.3: 化学現像トーンカーブ ＆ スプリットトーニング (Black Lift & Roll-off)
  ・Step 2.4: ローラー薬液展開ムラ ＆ レンズ周辺減光 (Roller Chemistry & Vignette)
  ・Step 2.5: 輝度連動の色素雲グレイン (Luminance-Weighted Dye Cloud Grain)
         │
         ▼
[ Stage 3: ダイカット立体フレーム & 紙面マテリアル (Die-Cut Frame & Materiality) ]
  ・窓枠のダイカット微細角丸 (Die-Cut Inner Window Radius)
  ・上・左の内側ガウス落ち影 (Inner Drop Shadow) ＆ 下・右の紙断面ハイライト (Edge Catchlight)
  ・紙面テクスチャ (Meso Fiber + Micro Grain)
         │
         ▼
[ Stage 4: 余白の手書きタイポグラフィ ＆ インク物理描画 (Margin Handwriting & Ink) ]
  ・フォント別視覚サイズ自動正規化 (Visual Size Normalization)
  ・1文字単位の微小回転・Yジッター ＆ ベースライン整合
  ・行全体の自然な傾斜角
  ・ペン別インク物理プロファイル (油性マジック滲み・ボールペンかすれ・銀ペンラメ・ポスカ・スタンプ)
         │
         ▼
[ 出力画像 (IMAGE), 窓マスク (MASK), テキスト情報 (STRING) ]
```

---

## 2. 5大スタイルプリセット

| # | プリセット名 | フレーム形状・紙質 | 現像トーン (Emulation) | 書き手の人物像・フォント・インク |
|---|---|---|---|---|
| 1 | **`Classic 70s Square (SX-70)`** | 正方形 (1:1) / 経年アイボリー紙 | 暖色クリームハイライト・深いシアン黒浮き・中度レンズボケ | **無造作な旅人・アーティスト**：黒の油性太マジック（インク溜まり・滲み） |
| 2 | **`Nostalgic 90s Snap (600)`** | 正方形 (1:1) / クリーンホワイト紙 | 90年代ポラロイド特有の青緑がかった黒浮き・適度な彩度 | **日常の記録者・家族アルバム**：青のボールペン（筆圧かすれ） |
| 3 | **`Heisei Cheki Mini (Pop)`** | 縦長 (3:4) / ホワイト紙 | ハイキー・明るいマゼンタ寄り肌色トーン | **放課後・推し活・平成チェキ**：丸文字ポップ ＋ ポスカピンク（鮮やかなマット顔料） |
| 4 | **`Archival Field Note (Doc)`** | 横長 (4:3) / 経年記録紙 | 彩度を抑えた渋いドキュメンタリートーン・粒状強め | **几帳面な研究者・探偵**：端正なペン字／万年筆 ＋ 濃紺インク（インク抜け・掠れ） |
| 5 | **`Midnight Dark Frame (Noir)`** | 正方形 (1:1) / マットブラック枠 | コントラスト高め・クール退色シネマティック | **静かな独白・映画のワンシーン**：繊細な独白スクリプト ＋ メタリックシルバー（金属粉ラメ反射） |

---

## 3. 手書きタイポグラフィ ＆ ペン別インク物理仕様

### 3.1 視覚サイズ自動正規化 (`FONT_NORM_FACTORS`)
フォント固有のEM仮想ボディや字面（x-height）の差異を吸収し、`font_scale` を固定したままでも同一の視覚占有面積・高さを保ちます：
- `Traveler Marker` (`RocknRoll One`): `0.95`
- `Diary Pen` (`Zen Kurenaido`): `1.05`
- `Heisei Pop` (`Hachi Maru Pop`): `0.98`
- `Archivist Note` (`Klee One`): `1.06`
- `Cinema Monologue` (`Yomogi`): `1.10`
- `English Script` (`Caveat Brush`): `1.15`

### 3.2 インク物理プロファイル (`INK_PHYSICS`)
- **`Marker Black` / `Sharpie Red`**: エッジのわずかな紙滲み（Gaussian Bleed）と、ストローク内部の濃度ムラ（インク溜まり）。
- **`Ballpoint Blue`**: ボールペン特有の筆圧によるかすれ（高周波スクラッチ）。
- **`Posca Pink`**: 不透明水性顔料インク特有のマットで高隠蔽な均一発色。
- **`Metallic Silver`**: 暗い紙枠（Matte Black等）の上で煌めく金属粉ラメ反射粒子（スペキュラノイズ）。
- **`Stamp Navy`**: ゴム印・万年筆特有のインク抜け・掠れ。

---

## 4. 入出力スロット仕様（ComfyUI ノード）

### 入力パラメータ
- `image` (`IMAGE`): 入力画像テンソル `[B, H, W, C]`
- `style_preset` (`COMBO`): `Custom` + 5大プリセット
- `frame_aspect` (`COMBO`): `Square (1:1)`, `Mini Vertical (3:4)`, `Wide (4:3)`, `Keep Aspect` (または `Keep Original`)
- `paper_tone` (`COMBO`): `Warm Ivory`, `Pure White`, `Aged Vintage`, `Matte Black`
- `emulation_strength` (`INT` / Slider `0`〜`100`, default `65`):
  - `0`: 写真の色調は完全非破壊バイパス（元画像ピクセル完全維持）
  - `1〜100`: 光学ソフトネス・色収差・現像トーン・薬液ムラ・輝度連動粒子を連続付与
- `paper_texture` (`INT` / Slider `0`〜`100`, default `70`):
  - `0`: 完全デジタルフラット白枠（テクスチャ無効）
  - `35`: 清潔な新品スキャン印画紙（微細ポリマーシボ・薬液ポッド立体感・ダイカット角丸）
  - `70`: リアルな標準保管スキャン（適度な紙の反り・立体陰影・微細繊維・文字インク馴染み）
  - `100`: 極限ヴィンテージ経年劣化（数十年の酸化・強い日焼け飴色変色・薬液浸透染み・フォクシング斑点）
- `caption_text` (`STRING`): 余白に書き込む短文（日本語・英語対応）
- `date_string` (`STRING`): 日付文字列（`auto`, `today`, `random`, または任意文字）
- `handwriting_style` (`COMBO`): 書き手の人物像とフォント選択 (6種)
- `ink_color` (`COMBO`): ペンのインク色と物理特性 (6種)
- `layout_mode` (`COMBO`): 配置レイアウト (4種)
- `font_scale` (`FLOAT`, `0.5`〜`2.0`, default `1.0`): フォント拡大縮小率
- `crop_position` (`COMBO`, optional): 9方向クロップアンカー (`Center`, `Top`, `Bottom`, `Left`, `Right`, `Top-Left`, `Top-Right`, `Bottom-Left`, `Bottom-Right`, default `Center`)
- `crop_zoom` (`FLOAT`, `1.0`〜`3.0`, default `1.0`, optional): クロップズーム倍率（拡大して四隅や端の被写体をクローズアップ）
- `pan_x` / `pan_y` (`FLOAT`, `-1.0`〜`1.0`, default `0.0`, optional): アンカー位置からの微調整オフセット
- `seed` (`INT`, optional): 手書き微小ゆらぎ・ランダム日付再現用シード

### 出力スロット
- `image` (`IMAGE`): フレーム・現像・手書き文字が合成された完成画像テンソル `[B, H, W, C]`
- `window_mask` (`MASK`): ダイカット角丸を反映した写真窓領域の高精度マスク `[B, H, W]`
- `card_mask` (`MASK`): 外枠ダイカット角丸を反映したポラロイドカード本体の高精度マスク `[B, H, W]`
- `caption_out` (`STRING`): 実際に描画されたテキスト情報（キャプション ＋ 日付）
