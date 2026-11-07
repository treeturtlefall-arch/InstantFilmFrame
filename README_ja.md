<div align="center">

# 📷 InstantFilmFrame

### インスタント写真の物理フレーム質感、0〜100化学現像、そして余白の手書きタイポグラフィを再現する ComfyUI カスタムノード

[![Version](https://img.shields.io/badge/version-v1.0.0-ff8c00?style=flat-square)](https://github.com/treeturtlefall-arch/InstantFilmFrame/releases)
[![ComfyUI](https://img.shields.io/badge/ComfyUI-Custom_Node-2ea44f?style=flat-square)](https://github.com/comfyanonymous/ComfyUI)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Physics Engine](https://img.shields.io/badge/physics-Die__Cut__%26__Chemical__Dev-e04000?style=flat-square)](#-なぜ物理エミュレーションphysical-modelingなのか)
[![Styles](https://img.shields.io/badge/versatility-Anime__%26__Photorealistic-ff69b4?style=flat-square)](#-代表作例ギャラリー-showcase-gallery)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue?style=flat-square)](LICENSE)
[![Fonts: OFL 1.1](https://img.shields.io/badge/fonts-SIL_OFL_1.1-8a2be2?style=flat-square)](fonts/LICENSE-OFL.txt)

**[🇺🇸 English](README.md)** | **[🇯🇵 日本語 (Japanese)](README_ja.md)**

[なぜ物理エミュレーションなのか？](#-なぜ物理エミュレーションphysical-modelingなのか) •
[作例ギャラリー](#-代表作例ギャラリー-showcase-gallery) •
[0〜100 化学現像](#-0100-光化学現像エミュレーション-emulation_strength) •
[印画紙質感スライダー](#-0100-印画紙質感--経年変化スライダー-paper_texture) •
[手書き文字揺らぎスライダー](#-0100-手書き文字揺らぎスライダー-handwriting_wobble) •
[手書きタイポグラフィ](#-書き手の個性を宿す手書きタイポグラフィ--ペン物理) •
[パラメータ仕様](#%EF%B8%8F-パラメータ仕様) •
[インストール](#-インストール方法)

<br>

![InstantFilmFrame Hero Banner](assets/hero_banner.png)

*単なる「四角い枠画像の貼り付け」からの完全脱却。実寸ミリ規格のダイカット立体感、0〜100の光化学現像、そして書き手の個性を宿す手書きインクの毛細管滲みが、アニメイラストから実写ポートレートまで本物の実在感を与えます。*

</div>

---

## 🔬 なぜ「物理エミュレーション（Physical Modeling）」なのか？

本物のインスタント写真（チェキやポラロイド）は、 **「写真の上に白い板を乗せたもの」ではありません** 。

厚紙の窓枠から感光印画紙が覗く構造になっており、打ち抜き刃による **微細なダイカット角丸** や、紙の厚みが写真表面に落とす **ふんわりとした落ち影（Inner Drop Shadow）** 、そして下部余白（アゴ）に封入された現像薬液ポッドの立体的な膨らみを持っています。さらに、余白に書かれた文字はデジタルフォントのベタ塗りではなく、 **紙の繊維へ染み込んだ油性インクの毛細管滲みや筆圧のゆらぎ** を伴っています。

従来のデジタル合成（単純な透過PNG枠の重ね合わせや標準フォントの均一配置）では「ステッカーを貼ったような違和感」が拭えませんでした。 **InstantFilmFrame** は、光学・幾何・インク物理の多層パイプラインによって本物の実在感を再現します：

| 項目・設計思想 | 従来の素朴な枠合成 | 一般的な枠付けノード | **InstantFilmFrame（物理モデリング）** |
| :--- | :---: | :---: | :---: |
| **写真窓の四隅（金型加工）** | ❌ 完全な直角90度ピン角 | ⚠️ 単純な角丸のみ | ✅ **金型実寸ダイカット微小角丸** （`inner_radius: 0.45%`） |
| **フレームの厚みと立体深度** | ❌ 影のない平面ベタ塗り | ⚠️ 均一なドロップシャドウ | ✅ **内側ガウス落ち影 ＆ 断面ハイライト** （厚紙の立体深度） |
| **余白の手書き文字** | ❌ 機械的直列配置のデジタル文字 | ❌ 均一フォント貼り付け | ✅ **有機的1文字ゆらぎ** （微小回転・Yジッター・ベースライン整合） |
| **ペンのインク物理質感** | ❌ 単一RGBの平坦な塗り | ❌ アルファ合成のみ | ✅ **毛細管インク滲み ＆ 物理プロファイル** （マッキー・ポスカ・銀ペンラメ） |
| **写真とフレームの調和** | ❌ 元画像が枠から浮いて孤立 | ⚠️ 一律のLUT適用 | ✅ **0〜100 化学現像エミュレーション** （黒浮き・ロールオフ・周辺減光・色素雲） |
| **現代AI構図への適合** | ❌ 正方形1:1のみ（要クロップ） | ⚠️ 固定サイズ引き伸ばし | ✅ **構図ファースト（Portrait 3:4 / Square 1:1 / Landscape 16:10）** |

<br>

![Why InstantFilmFrame Comparison](assets/comparison_flat_vs_physics.png)

---

## 🎨 代表作例ギャラリー (Showcase Gallery)

**InstantFilmFrame** は、鮮やかなアニメ・イラスト作品から階調豊かな実写・フォトリアルスナップまで、 **あらゆる画風に対して本物のインスタント写真が持つ光学的温かみと物理的な紙の質感** を与えます。

![InstantFilmFrame 10選総合ギャラリー](assets/showcase_gallery/overview_gallery_10.jpg)

### 📊 全10作例 パラメータ対比表（アニメ調 × 実写スナップ）

| Case | テーマ・構図 | 現像トーン (`film_tone`) | 印画紙 (`paper_tone`) | インク ＆ 書体 (`ink_color` / `font_choice`) | キャプション ＆ 日付 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | **夏の縁側日常スナップ**<br>`Portrait (Vertical)`<br>*instax mini 実寸 (3:4)* | `Modern Clear (instax)`<br>強さ: `60%` | `Pure White`<br>テクスチャ: `35` | **ポスカピンク** (`Posca Pink`)<br>• Anime: `瀬戸フォント`<br>• Real: `Zen Kurenaido` | • Anime: `夏休み初日！` (`2026.08.01`)<br>• Real: `縁側のサイダー、夏の午後。` (`'26 08.01`) |
| **02** | **夕暮れと旅の記憶**<br>`Portrait (Vertical)`<br>*instax mini 実寸 (3:4)* | `Warm Amber (70s Vintage)`<br>強さ: `70%` | `Aged Vintage`<br>テクスチャ: `55` | **油性マッキー黒** (`Marker Black`)<br>• 共通: `Zen Kurenaido` | • Anime: `放課後、いつもの場所で。` (`17:45`)<br>• Real: `夕暮れの防波堤にて。` (`17:45`) |
| **03** | **純喫茶 ＆ レトロダイナー**<br>`Square (Polaroid)`<br>*Polaroid 600 実寸 (1:1)* | • Anime: `Vivid Pop` (`65%`)<br>• Real: `Warm Amber` (`65%`) | `Warm Ivory`<br>テクスチャ: `45` | **油性マッキー黒** (`Marker Black`)<br>• Anime: `851 MakaPop`<br>• Real: `Slackside One` | • Anime: `お気に入りの純喫茶にて☆` (`'83 07 14`)<br>• Real: `Classic Diner on Route 66` (`'75 06 20`) |
| **04** | **深夜シネマティック・ノワール**<br>`Square (Polaroid)`<br>*黒枠ポラロイド (1:1)* | `Cinematic Teal (Moody Film)`<br>強さ: `75%` | `Matte Black`<br>テクスチャ: `40` | **メタリック銀ペン** (`Metallic Silver`)<br>• 共通: `しねきゃぷしょん` | • Anime: `Midnight wanderer.` (`02:15 AM`)<br>• Real: `Midnight sanctuary.` (`01:45 AM`) |
| **05** | **海沿い海岸線ドライブ**<br>`Landscape (Wide)`<br>*instax WIDE 実寸 (16:10)* | `Cool Cyan (90s Snap)`<br>強さ: `65%` | `Pure White`<br>テクスチャ: `40` | **油性マッキー青** (`Marker Blue`)<br>• 共通: `適当ポエム` | • Anime: `風が気持ちいい！海沿いドライブ` (`'98 08 12`)<br>• Real: `海沿いハイウェイ、夏の午後。` (`'98 08 14`) |

---

### 🔍 アニメ調 × 実写フォト 左右比較ショーケース

#### Case 01 — 夏の縁側日常スナップ (`Portrait / instax mini 3:4`)
*日常の瑞々しい光と清涼感。`Modern Clear (instax)` による人肌ハイキー現像と、`Pure White` 印画紙に映える不透明顔料 `Posca Pink`（ポスカピンク）の手書き文字。*

![Case 01 Comparison](assets/showcase_gallery/01_compare_portrait_summer.png)

#### Case 02 — 夕暮れと旅の記憶 (`Portrait / instax mini 3:4`)
*夕暮れの茜色と琥珀色のノスタルジー。`Warm Amber (70s Vintage)` の深い周辺減光と、長年アルバムに保管されたような `Aged Vintage`（経年黄ばみ紙）、`Zen Kurenaido` の繊細なボールペン字。*

![Case 02 Comparison](assets/showcase_gallery/02_compare_portrait_sunset.png)

#### Case 03 — 純喫茶 ＆ レトロアメリカン・ダイナー (`Square / Polaroid 600 1:1`)
*温かみのある `Warm Ivory`（アイボリー紙）の正方形ポラロイド。昭和純喫茶のメロンソーダ（`Vivid Pop` × `851マカポップ`）と、70年代ルート66ダイナー（`Warm Amber` × `Slackside One`）の対比。*

![Case 03 Comparison](assets/showcase_gallery/03_compare_square_diner_soda.png)

#### Case 04 — 深夜シネマティック・ノワール (`Square / Polaroid Black 1:1`)
*深夜の静寂と雨上がりのネオン。`Cinematic Teal`（75%）の重厚な映画調トーンと、`Matte Black`（黒枠印画紙）の上でラメ反射が輝く `Metallic Silver`（銀ペン）× `しねきゃぷしょん`。*

![Case 04 Comparison](assets/showcase_gallery/04_compare_square_noir_bar_neon.png)

#### Case 05 — 海沿い海岸線のロードトリップ (`Landscape / instax WIDE 16:10`)
*開放感あふれるワイド画角（16:10）。90年代スナップ特有の青緑トーン `Cool Cyan (90s Snap)` に、油性青マッキー（`Marker Blue`）× `適当ポエム` で勢いよく書き留めた旅の記録。*

![Case 05 Comparison](assets/showcase_gallery/05_compare_landscape_roadtrip.png)

<details>
<summary><b>📋 全10作例の完全な再現パラメータ・スクリプト実行手順を表示</b></summary>

<br>

各作例の Python `InstantFrameConfig` コード定義および詳細リファレンスは [`candidate-photo/SHOWCASE_PARAMETERS.md`](candidate-photo/SHOWCASE_PARAMETERS.md) に収録されています。以下のコマンドでいつでも全作例・比較バナーを一括再生成できます：

```bash
python scripts/render_candidate_photos.py
```

</details>

---

## 🧪 0〜100 光化学現像エミュレーション (`emulation_strength`)

写真乳剤の化学現像をシームレスに調整できる連続スライダーです。外部ノードで色調補正を行いたいクリエイターのための **完全非破壊バイパス (`0`)** から、濃厚なヴィンテージ化学現像 (`100`) まで無段階にコントロールできます：

![Emulation Strength Steps](assets/emulation_strength_steps.png)

- **`0%` (Non-Destructive Bypass)**:
  元画像のピクセル色調を **100%完全維持** 。フレームと余白文字のみを合成し、入力画像の色合いを一切損ないません。
- **`25%` (Subtle Tone)**:
  わずかな光学ソフトネスとコントラスト緩和。自然な階調を保ちつつデジタルの硬さを除去。
- **`50%` (Balanced Film - 日常スナップ推奨バランス)**:
  自然な黒浮き（Lifted Blacks）とプラスチックレンズ周辺減光（Vignetting）。日常スナップに最適な黄金バランス。
- **`75%` (Vivid Instant)**:
  特徴的なクリーム色ハイライトロールオフ（Shoulder）と、インスタント特有のアンバー・青緑の深いスプリットトーニング。
- **`100%` (Deep Chemistry)**:
  濃厚な色素雲グレイン（Luminance-Weighted Dye Cloud Grain）、ローラー薬液展開ムラ、トンネル減光が重厚に乗った極限現像。

---

## 📜 0〜100 印画紙質感 ＆ 経年変化スライダー (`paper_texture`)

印画紙カード自体の物理マテリアル感と経年エイジングを、数理カーブによって滑らかにコントロールします：

![Paper Texture Steps](assets/paper_texture_steps.png)

- **`0%` (Flat Digital)**:
  テクスチャ・ノイズのない完全フラットなデジタルベタ塗り。
- **`25%` (Smooth Polymer)**:
  現代の新品チェキのような、滑らかで清廉な工業ポリマーカード（ダイカットベベルと微細なサテン光沢）。
- **`50%` (Natural Fiber - 標準バランス)**:
  パルプ繊維の自然な凹凸、アゴの波打ち、かすかな日焼けの温かみが調和した本物の印画紙カード。
- **`75%` (Mild Aging)**:
  アルバム保管による優しい日焼けとエッジ付近のアンバー酸化グラデーション。
- **`100%` (Vintage Patina)**:
  数十年経過したかのような重厚な日焼け（黄ばみ）、フォクシング（カビ・酸化斑点）、豊かな繊維感。

---

## ✍️ 0〜100 手書き文字揺らぎスライダー (`handwriting_wobble`)

余白の手書き文字に、手首のピボット円弧・1文字ごとの微小回転・ベースラインの上下ジッターを付与する連続スライダーです。機械的な直線フォント配置から、生き生きとした人間味ある走り書きまでを自在に表現します：

![Handwriting Wobble Steps](assets/handwriting_wobble_steps.png)

- **`0%` (Mechanical Alignment - 機械的整列)**:
  文字の回転角・上下オフセットが完全ゼロの水平直線。定規を当てたような精密整列やロゴ風スタンプに最適。
- **`25%` (Neat Penmanship - 丁寧な清書)**:
  ごくわずかなベースラインの揺れを伴う綺麗な手書き文字。丁寧なアルバム記録やポートレートのサインに調和。
- **`50%` (Natural Hand - 自然な手書き / 推奨デフォルト)**:
  手首の自然なピボット円弧運動と、1文字ごとの心地よい角度ゆらぎ。日常スナップ写真の温かみを再現する黄金バランス。
- **`75%` (Casual Scribble - 軽やかな走り書き)**:
  勢いのある行全体の傾斜とリズミカルな文字間隔。旅先の開放感や楽しい瞬間をサッと書き留めたような躍動感。
- **`100%` (Kinetic Freehand - 奔放なフリーハンド)**:
  大胆な文字回転、ベースラインからのダイナミックな浮き沈み、ラフな日付の傾きが重なるエモーショナルなフリーハンド。

---

## ✒️ 書き手の個性を宿す手書きタイポグラフィ ＆ ペン物理

余白に書き込む文字は、単なるキャプションではなく **「誰がその写真を撮って文字を書いたのか」** というキャラクター性を表現します。

### 1. 2階層スマートセレクター（`handwriting_style` ⇄ `font_choice`）
世界観スタイル枠（第1階層）を選ぶだけで、おすすめの厳選フォント（第2階層）が自動適用されます：
- **`Diary Pen (Casual Notes)`** （日常メモ・大人の走り書き）: 『適当ポエム』(推奨), 『Zen Kurenaido』, 『Yomogi』, 『851手書き雑』, 『無心』
- **`Heisei Pop (Round Cheki)`** （チェキ・ポスカ丸文字）: 『瀬戸フォント』(推奨), 『Hachi Maru Pop』, 『FZコロタ』
- **`Traveler Marker (Chisel Tip)`** （太マーカー・油性マジック）: 『適当ポエム Bold』(推奨), 『RocknRoll One』, 『Yusei Magic』, 『851マカポップ』
- **`Archivist Note (Fountain Pen)`** （万年筆・記録・古文書）: 『Yuji Syuku (佑字 肅)』(推奨), 『Klee One』, 『なにフォント』, 『851チカラヅヨク』
- **`Cinema Monologue (Subtitles & Script)`** （繊細独白・英字スクリプト）: 『しねきゃぷしょん』(推奨・映画字幕), 『Caveat Brush』, 『Pinyon Script』, 『Slackside One』
- **`All Fonts (Direct Access)`** （全書体から選択）: 全20書体からフラットに直接選択も可能

### 2. 漢字欠落防止（約16,100文字自動フォールバック）
英字専用フォントやカナ特化フォントで日本語漢字を入力しても、四角い豆腐（□）を出さず、自動的に **約16,100文字網羅の『適当ポエム』** へフォールバックする安心設計を搭載。

### 3. ペン別インク物理プロファイル（全14色）
油性マッキーの毛細管浸透、ポスカの不透明顔料マット盛り上がり、メタリック銀ペンのラメ反射光沢、ボールペンのかすれ、公文スタンプインクの濃淡を物理エミュレート。

---

## ⚙️ パラメータ仕様

| パラメータ名 | 型 / 選択肢 | デフォルト | 説明 |
|---|---|---|---|
| `frame_format` | `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)` | `Portrait (Vertical)` | 最適な実在フィルム構図（チェキ mini / ポラロイド 600 / WIDE） |
| `fit_mode` | `Crop to Window`, `Auto Aspect`, `Keep Aspect` | `Crop to Window` | アスペクト適合方式（窓いっぱい / 自動判別 / 原画比率維持） |
| `crop_position` | ドロップダウン (9方向) | `Center` | 構図アンカー (`Center`, `Top`, `Bottom`, `Left`, `Right`, etc.) |
| `pan_x` / `pan_y` | FLOAT (`-1.0`〜`1.0`) | `0.0` | アンカー位置からの微調整パンオフセット |
| `film_tone` | ドロップダウン (全9種) | `Auto (Match Format)` | 独立フィルム現像トーン（`Auto`, `Modern Clear`, `Warm Amber`, `Cool Cyan`, `Pastel Muted`, `Vivid Pop`, `Classic B&W`, `Cinematic Teal`, `Bypass`） |
| `emulation_strength` | INT スライダー (`0`〜`100`) | `65` | `0`で非破壊バイパス、`1〜100`で化学現像エミュレート |
| `paper_tone` | `Auto (Match Format)`, `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` | `Auto (Match Format)` | 印画紙カードの用紙カラー（Autoで構図連動） |
| `paper_texture` | INT スライダー (`0`〜`100`) | `30` | 印画紙物理スキャン質感（マテリアル感とエイジング劣化を二重分離） |
| `caption_text` | STRING | `""` | 余白に書き込む短文（日本語・英語・記号対応） |
| `date_string` | STRING | `today` | 日付文字列（`today`, `random`, または任意の日付文字列） |
| `handwriting_style` | ドロップダウン (5大スタイル + 全書体) | `Diary Pen (Casual Notes)` | 書き手のパーソナリティ・世界観スタイル枠 |
| `font_choice` | ドロップダウン (スタイル連動) | `Auto` | スタイル枠連動の個別フォント選択（Autoで看板フォント自動適用） |
| `ink_color` | ドロップダウン (全14種) | `Marker Black (Permanent)` | ペンのインク色と物理質感（油性マーカー、不透明顔料、金属ラメ等） |
| `layout_mode` | ドロップダウン (4種) | `Center Caption + Right Date` | 余白内の配置レイアウト（中央、左揃え2段、文字のみ、日付のみ） |
| `font_scale` | FLOAT (`0.5`〜`2.0`) | `1.0` | 文字サイズの倍率 |
| `handwriting_wobble` | INT スライダー (`0`〜`100`) | `50` | 手書き文字の揺らぎ度（`0`: デジタル整列、`50`: 自然、`100`: ラフな走り書き） |
| `seed` | INT | `0` | ランダム日付や手書き微小ゆらぎの再現用シード |
| `subject_mask` | MASK (optional) | `None` | SAM等の被写体マスク（被写体を黄金比位置へ自動追従＆頭上余白保護） |

### 📤 出力スロット
- **`image`** (`IMAGE`): フレーム・現像・手書き文字が合成された画像テンソル `[B, H, W, C]`
- **`window_mask`** (`MASK`): 内窓ダイカット角丸を反映した写真領域の高精度マスク `[B, H, W]`
- **`card_mask`** (`MASK`): 外枠ダイカット角丸を反映したポラロイドカード本体の高精度マスク `[B, H, W]`
- **`caption_out`** (`STRING`): 実際に描画されたキャプションおよび日付文字列

---

## 📦 インストール方法

### ComfyUI Manager からのインストール（推奨）
1. ComfyUI Manager を開きます。
2. **`InstantFilmFrame`** を検索して `Install` をクリックします。
3. ComfyUI を再起動します。

### 手動インストール（Git）
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/treeturtlefall-arch/InstantFilmFrame.git
```
ComfyUI を再起動後、ノード追加メニューより **`image` > `film` > `Instant Film Frame (Caption & Emulation)`** を選択してください。

---

## 📄 ライセンス

- **プログラムコード** : [MIT License](LICENSE)
- **同梱フォント** : [SIL Open Font License 1.1](fonts/LICENSE-OFL.txt) 等のオープンライセンスに準拠しており、商用・非商用問わず自由にご利用いただけます。
