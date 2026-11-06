# InstantFilmFrame 仕様書 (SPEC.md)

インスタント写真（ポラロイド / チェキ等）の物理フレーム質感、0〜100で調整可能な化学現像エミュレーション、そして余白への手書き文字（書き手の個性・インク物理質感）と日時記入を再現する仕様書。

---

## 1. 設計思想と3大原則

1. **リアリティ（実際の印画紙と写真の大きさを精密再現）**
   - 実在するインスタントフィルム規格（Polaroid 600/SX-70、instax mini、instax WIDE）の写真窓と外枠カードのミリ単位の実測比率を忠実にエミュレート。
2. **シミュラークル（ポラロイドとしての記号的認知）**
   - 「細い上・左右の余白」と「分厚い下部余白（アゴ／薬液ポッドスペース）」の黄金比率を守り、画像を見た誰もが即座に「ポラロイド／チェキのエミュレートである」と理解できる視覚的プロポーションを担保。
3. **利便性（現代AI生成画像の縦長需要との調和）**
   - SDXL / Flux 等で最も多用される縦長画像（`3:4` や `2:3`）をほぼノークロップで美しく受け止める縦長チェキ型フレーム（`Portrait (Vertical)`）を最上段の主役に据える。

> [!NOTE]
> **フィルムトーン選択の設計決定（アプローチ2採用 ＆ アプローチ1への拡張性）**
> - **現在採用（アプローチ2: Smart Default連動）**: ユーザーが最上段で構図（`Portrait`, `Square`, `Landscape`）を選択すると、その構図に最も適したフィルム現像トーン（現代チェキ風人肌ハイキー / 70s暖色SX-70 / 90s青緑600）が内部で自動連動。ユーザーは `emulation_strength`（0〜100）スライダーを動かすだけで迷わず直感的な現像を行えます。
> - **将来への拡張性（アプローチ1: 明示的トーン選択への変更可能性）**: 将来的に「構図とは独立して70s / 90s / Modern / Noir等のトーンをUI上で明示的に選びたい」という要求（アプローチ1）へいつでも移行できるよう、コード内部では `FILM_TONES` を構図から完全に独立したプロファイル辞書として定義・維持しています。

---

## 2. パイプライン全体構造

入力画像（RGB）に対し、以下の5つの階層（ユーザーの自然な思考フロー）でインスタント写真を生成する：

```
[ 入力画像 (H, W, 3) ]
         │
         ▼
[ Level 1: 構図選択 (Frame Format) ]
  ・Portrait (Vertical) : 縦長チェキ型 (窓 46×62mm ≈ 3:4 / 外枠 54×86mm) ★AI縦長の最大公約数
  ・Square (Polaroid)   : 正方形ポラロイド (窓 79×79mm = 1:1 / 外枠 88.5×107.5mm)
  ・Landscape (Wide)    : 横長ワイド (窓 99×62mm ≈ 16:10 / 外枠 108×86mm)
         │
         ▼
[ Level 2: アスペクト適合 (Fit Mode) ＆ スマート被写体フレーミング ]
  ・Crop to Window (Fill) : 実在規格の窓いっぱいに切り抜き (9方向アンカー / ズーム / パン対応)
  ・Auto Aspect           : 画像の縦横比から Portrait / Square / Landscape を自動判別
  ・Keep Aspect           : 元画像比率を100%維持し、シミュラークルを保護したスマート外枠を付与
  ・Smart Subject Framing : SAM/Detector の subject_mask または Auto 顕著性から被写体を黄金比位置 (上から約42%) へ自動配置
         │
         ▼
[ Level 3: 0〜100 光学・化学現像エミュレーション (Optical & Chemical Pipeline) ]
  ・構図連動スマートトーン（内部独立 FILM_TONES）× emulation_strength (0〜100 スライダー)
  ・Step 3.1: プラスチックレンズ光学緩和 (Optical Softness)
  ・Step 3.2: 水平・周辺微小色収差 (Subtle Chromatic Aberration)
  ・Step 3.3: 化学現像トーンカーブ ＆ スプリットトーニング (Black Lift & Roll-off)
  ・Step 3.4: ローラー薬液展開ムラ ＆ レンズ周辺減光 (Roller Chemistry & Vignette)
  ・Step 3.5: 輝度連動の色素雲グレイン (Luminance-Weighted Dye Cloud Grain)
         │
         ▼
[ Level 4: ダイカット立体フレーム & 印画紙マテリアル (Paper & Materiality) ]
  ・paper_tone: Pure White, Warm Ivory, Aged Vintage, Matte Black
  ・paper_texture (0〜100 スライダー, default 50): マテリアル感とエイジング劣化を分離した新エンジン
  ・窓枠のダイカット微細角丸 (Inner Window Radius)
  ・上・左の内側ガウス落ち影 (Inner Drop Shadow) ＆ 下・右の紙断面ハイライト (Edge Catchlight)
         │
         ▼
[ Level 5: 余白の手書きタイポグラフィ ＆ インク物理描画 (Margin Handwriting & Ink) ]
  ・フォント別視覚サイズ自動正規化 (Visual Size Normalization)
  ・1文字単位の微小回転・Yジッター ＆ ベースライン整合
  ・ペン別インク物理プロファイル (油性マジック滲み・ボールペンかすれ・銀ペンラメ・ポスカ・スタンプ)
         │
         ▼
[ 出力画像 (IMAGE), 窓マスク (MASK), カードマスク (MASK), テキスト情報 (STRING) ]
```

---

## 3. 幾何学仕様と物理実測寸法（リアリティ ＆ シミュラークル）

実在するフィルムの物理実測値に基づき、写真窓に対する各辺の余白比率を定義：

| 構図（Frame Format） | 実在モデル | 写真窓実寸 (アスペクト比) | 外枠カード実寸 (アスペクト比) | 窓基準マージン比率（実測） | 自動連動トーン（Smart Default） |
|---|---|---|---|---|---|
| **`Portrait (Vertical)`**<br>*(デフォルト)* | **FUJIFILM instax mini** | **46 × 62 mm**<br>(`0.7419` ≈ **3:4**) | **54 × 86 mm**<br>(`1 : 1.593` クレカ比率) | 左右: **8.7%**<br>上部: **13.0%**<br>下部(アゴ): **39.1%** | **Modern Clear**<br>(チェキ風・人肌ハイキー) |
| **`Square (Polaroid)`** | **Polaroid 600 / SX-70** | **79 × 79 mm**<br>(`1.0000` = **1:1**) | **88.5 × 107.5 mm**<br>(`1 : 1.215`) | 左右: **6.0%**<br>上部: **6.3%**<br>下部(アゴ): **29.7%** | **70s Warm Vintage**<br>(SX-70風・濃厚暖色) |
| **`Landscape (Wide)`** | **instax WIDE** | **99 × 62 mm**<br>(`1.5968` ≈ **16:10**) | **108 × 86 mm**<br>(`1.256 : 1` ≈ **5:4**) | 左右: **7.3%**<br>上部: **8.1%**<br>下部(アゴ): **30.6%** | **90s Cool Snap**<br>(600/WIDE風・青緑スナップ) |

---

## 4. 独立トーンプロファイル定義 (`FILM_TONES`)

構図から分離された独立トーンプロファイル（アプローチ1への即時移行を担保）：

1. **`Modern Clear (instax)`**: 明るいハイキー・清潔感のある発色・人肌の赤みと透明感を重視した現代チェキ風トーン。
2. **`70s Warm Vintage (SX-70)`**: 暖色クリームハイライト・深い青紫黒浮き・中度レンズボケ・ヴィンテージポラロイド特有の濃厚な空気感。
3. **`90s Cool Snap (600)`**: 90年代ポラロイド特有の青緑がかった黒浮き・日常スナップに適した自然なコントラスト。
4. **`Archival Sepia (Doc)`**: 彩度を抑えたセピア・アンバー黒浮き・粗い銀塩粒子感・ドキュメンタリートーン。
5. **`Cinematic Noir (Noir)`**: コントラスト高め・深いトンネル減光・青白いシネマティックハイライト。
6. **`Bypass (Neutral)`**: 元画像のRGBピクセル値を完全維持し、現像エミュレートを行わない。

---

## 5. 手書きタイポグラフィ ＆ ペン別インク物理仕様

### 5.1 2階層スマートセレクター（`handwriting_style` ⇄ `font_choice`）
ユーザーの直感的な思考フローに沿い、第1階層の「世界観スタイル枠」を選択すると、第2階層の「フォント選択肢」がリアルタイムに連動して最適候補に絞り込まれる2階層UIを採用：

1. **`Diary Pen (日常メモ・大人の走り書き)`**:
   - `Auto (推奨: 適当ポエム)`: 大人が無造作に書き留めた自然な抜け感。
   - `適当ポエム (無造作日常メモ)` [SIL OFL 1.1 / JIS第1〜第4水準・約16,100字網羅]
   - `適当ポエム Bold (サインペン)` [SIL OFL 1.1]
   - `Zen Kurenaido (丁寧ボールペン)` [SIL OFL 1.1]
   - `Yomogi (繊細独白)` [SIL OFL 1.1]
   - `851手書き雑 (殴り書きメモ)` [独自フリー]
   - `無心 (脱力手書き)` [独自フリー]
2. **`Heisei Pop (チェキ・ポスカ丸文字)`**:
   - `Auto (推奨: 瀬戸フォント)`: 親しみやすくぽってり愛らしい手書き丸文字。
   - `瀬戸フォント (親しみ丸文字)` [SIL OFL 1.1]
   - `Hachi Maru Pop (昭和平成ポップ)` [SIL OFL 1.1]
   - `FZコロタ (カフェ細字)` [SIL OFL 1.1]
3. **`Traveler Marker (太マーカー・油性マジック)`**:
   - `Auto (推奨: 適当ポエム Bold)`: 無造作な太字手書き・サインペン調の自然な抜け感と高い可読性。
   - `適当ポエム Bold (サインペン)` [SIL OFL 1.1]
   - `Yusei Magic (油性マジック)` [SIL OFL 1.1]
   - `851マカポップ (太マーカー)` [独自フリー]
   - `RocknRoll One (活字ポップ)` [SIL OFL 1.1]
4. **`Archivist Note (万年筆・記録・古文書)`**:
   - `Auto (推奨: Yuji Syuku)`: クラシックな万年筆・小筆のインク溜まりと端正な払い。
   - `Yuji Syuku (佑字 肅・万年筆)` [SIL OFL 1.1]
   - `Klee One (几帳面硬筆)` [SIL OFL 1.1]
   - `なにフォント (筆ペン)` [SIL OFL 1.1]
   - `851チカラヅヨク (感情筆致)` [独自フリー]
5. **`Cinema Monologue (繊細独白・英字スクリプト)`**:
   - `Auto (推奨: しねきゃぷしょん)`: 洋画の手書き映画字幕そのものの情緒とシネマ感。
   - `しねきゃぷしょん (映画字幕)` [独自フリー]
   - `Caveat Brush (流麗英字)` [SIL OFL 1.1]
   - `Pinyon Script (流麗カリグラフィー)` [SIL OFL 1.1]
   - `Slackside One (脱力サインペン)` [SIL OFL 1.1]
6. **`All Fonts (全書体から選択)`**: 全20書体からフラットに直接選択可能。

### 5.2 欧和混植 ＆ 自動フォールバックパイプライン
- **cmap高速パース**: 外部依存なし（標準ライブラリ `struct`）で各フォントの cmap テーブル（format 4 / format 12）をバイナリ解析し、収録文字コードを O(1) で即座に判定。
- **豆腐（□）ゼロ保証**: 選択フォントにグリフが無い文字（例: `Slackside One` に漢字を渡した場合や、一般的な手書きフォントで第2〜第4水準の難読漢字が入力された場合）は、約16,100文字を網羅する `適当ポエム`（`TekitouPoem.ttf`）へ自動フォールバック。
- **文字サイズ動的正規化**: 混植時もフォントごとの正規化係数（`FONT_NORM_FACTORS`）を考慮してサイズを動的調整し、文字の高さ・太さの違和感を排除。

### 5.3 視覚サイズ自動正規化 (`FONT_NORM_FACTORS`)
フォント固有のEM仮想ボディや字面（x-height）の差異を吸収し、同一の視覚占有面積・高さを保持：
- `Yusei Magic`: `0.98`
- `適当ポエム`: `1.05`
- `瀬戸フォント`: `1.00`
- `Yuji Syuku`: `1.05`
- `Yomogi`: `1.10`
- `しねきゃぷしょん`: `1.04`
- `Caveat Brush`: `1.15`
- `Pinyon Script`: `1.25`
- `Slackside One`: `1.18`
- `851手書き雑`: `1.08`
- `851マカポップ`: `0.95`
- `無心`: `1.04`
- `FZコロタ`: `1.12`

### 5.4 インク物理プロファイル (`INK_PHYSICS`)
- **`Marker Black` / `Sharpie Red`**: エッジのわずかな紙滲み（Gaussian Bleed）と、ストローク内部の濃度ムラ（インク溜まり）。
- **`Ballpoint Blue`**: ボールペン特有の筆圧によるかすれ（高周波スクラッチ）。
- **`Posca Pink`**: 不透明水性顔料インク特有のマットで高隠蔽な均一発色。
- **`Metallic Silver`**: 暗い紙枠（Matte Black等）の上で煌めく金属粉ラメ反射粒子（スペキュラノイズ）。
- **`Stamp Navy`**: ゴム印・万年筆特有のインク抜け・掠れ。

### 5.5 手書きの「揺らぎ（Human Wobble）」物理モデル (`handwriting_wobble: 0〜100`)
デジタルな完全整列（`0`）から、生き生きとした手書きの呼吸（`50`）、そしてエモーショナルな走り書き（`100`）までを1本のスライダーでシームレスに再現：
- **レイヤーA：配置アンカーの目分量揺らぎ（Macro Offset）**:
  - `Center Caption` / `Caption Only`: 左右の空きスラックに対して目分量で最大 $\pm 28\% \times w$ の偏り、上下も $\pm 25\% \times w$ のズレ。
  - `Left Stacked`: キャプションと日付の左端がピタッと揃わず、2行目（日付）に独立したインデント揺らぎが生じる。
  - 安全保護: いずれの揺らぎも外枠ダイカット角丸境界（Safe Box）およびキャプション・日付の重複防止クリアランスによって自動クランプ。
- **レイヤーB：手首ピボット曲線・独立行傾斜（Baseline Wave & Slant）**:
  - 手首の回転運動をモデル化した緩やかなアーク曲線（放物線 $+$ 半周期うねり）に沿ってベースラインがカーブし、文字の回転角も曲線の接線に追従。
  - 1文字単位の回転・上下左右ジッターも $w$ に完全連動（`w = 0` では完全ゼロ）。
  - キャプションと日付が独立した角度（最大 $\pm 2.8^\circ \times w$）で傾斜し、長文時は余白高さに応じた最大角度に安全クリップ。

---

## 6. 入出力スロット仕様（ComfyUI ノード）

### 入力パラメータ（思考フロー順）
- `image` (`IMAGE`): 入力画像テンソル `[B, H, W, C]`
- `frame_format` (`COMBO`): `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)`
- `fit_mode` (`COMBO`): `Crop to Window`, `Auto Aspect`, `Keep Aspect`
- `emulation_strength` (`INT` / Slider `0`〜`100`, default `65`):
  - `0`: 写真の色調は完全非破壊バイパス（元画像ピクセル完全維持）
  - `1〜100`: 光学ソフトネス・色収差・現像トーン・薬液ムラ・輝度連動粒子を連続付与
- `paper_tone` (`COMBO`): `Auto (構図連動)`, `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` (default `Auto (構図連動)`)
- `paper_texture` (`INT` / Slider `0`〜`100`, default `50`):
  - `0`: 完全デジタルフラット白枠（テクスチャ無効）
  - `30`: 滑らかで清潔なポリマー印画紙（ダイカット断面・サテン微光沢・アゴ立体感、黄ばみ/カビ/繊維ゼロ）
  - `50` 【デフォルト】: 本物感・清潔な白枠と立体感・微光沢が調和した標準印画紙カード
  - `75`: 自然な保管経年感（わずかな日焼け・微小チリ）
  - `100`: 極限ヴィンテージ経年劣化（数十年の強い酸化日焼け・薬液浸透染み・フォクシング斑点・反り）
- `caption_text` (`STRING`): 余白に書き込む短文（日本語・英語対応）
- `date_string` (`STRING`): 日付文字列（`today`, `random`, `custom`, または任意文字）
- `handwriting_style` (`COMBO`): 書き手の人物像・世界観スタイル枠 (5大スタイル + All Fonts)
- `font_choice` (`COMBO`): スタイル枠連動のフォント選択 (default `Auto`)
- `ink_color` (`COMBO`): ペンのインク色と物理特性 (6種)
- `layout_mode` (`COMBO`): 配置レイアウト (4種)
- `font_scale` (`FLOAT`, `0.5`〜`2.0`, default `1.0`): フォント拡大縮小率
- `handwriting_wobble` (`INT` / Slider `0`〜`100`, default `50`): 手書き文字の揺らぎ度（`0`: 完全デジタル整列、`50`: 自然な手書き、`100`: ラフな走り書き）
- `subject_mask` (`MASK`, optional): SAM (Segment Anything) や Face/Person Detector 等からの被写体マスク。接続時は最優先で被写体を自動追従し、写真窓の三分割黄金位置（上から約42%）へ自動フレーミング。
- `crop_position` (`COMBO`, optional): クロップアンカー (`Center`, `Auto (Smart Subject)`, `Top`, `Bottom`, `Left`, `Right`, `Top-Left`, `Top-Right`, `Bottom-Left`, `Bottom-Right`, default `Center`)
- `crop_zoom` (`FLOAT`, `1.0`〜`3.0`, default `1.0`, optional): クロップズーム倍率
- `pan_x` / `pan_y` (`FLOAT`, `-1.0`〜`1.0`, default `0.0`, optional): アンカー位置からの微調整オフセット
- `seed` (`INT`, optional): 手書き微小ゆらぎ・ランダム日付再現用シード
- `film_tone` (`COMBO`, optional): 独立フィルム現像トーン（default `Auto (構図連動)`）

### 出力スロット
- `image` (`IMAGE`): フレーム・現像・手書き文字が合成された完成画像テンソル `[B, H, W, C]`
- `window_mask` (`MASK`): ダイカット角丸を反映した写真窓領域の高精度マスク `[B, H, W]`
- `card_mask` (`MASK`): 外枠ダイカット角丸を反映したポラロイドカード本体の高精度マスク `[B, H, W]`
- `caption_out` (`STRING`): 実際に描画されたテキスト情報（キャプション ＋ 日付）
