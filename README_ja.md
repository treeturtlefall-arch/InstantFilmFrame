# InstantFilmFrame (ComfyUI Custom Node)

[English](README.md) | **日本語**

![Hero Showcase](assets/prototype_test.png)
![Emulation Steps](assets/emulation_strength_steps.png)

インスタント写真（ポラロイド / チェキ等）の**物理フレーム質感**、`0〜100` スライダーで非破壊から本格ヴィンテージ現像まで自在に調整できる**化学現像トーンエミュレーション**、そして**書き手の人物像（パーソナリティ）が滲み出る余白の手書き短文・日付記入**を再現する ComfyUI 専用カスタムノードパッケージです。

---

## 🌟 主な特徴

### 1. 0〜100 シームレス現像スライダー (`emulation_strength`)
- **`0`（完全非破壊バイパス）**: 入力画像の元ピクセルを100%そのまま維持。ComfyUI の別ノードで色調補正を行いたい場合や、純粋なフレーム付加のみを行いたい場合に最適です。
- **`1〜100`（化学現像エミュレーション）**: インスタント写真特有の物理・光化学現象を滑らかに付加：
  - **黒浮き（Lifted Blacks）**: インスタントフィルム特有のシアン・パープル・青緑がかったシャドウの浮き。
  - **クリーム色ハイライトロールオフ**: 柔らかく粘りのあるハイライトの階調と温かみ。
  - **プラスチックレンズ周辺減光（Vignette）**: 四隅の自然な光量落ち。
  - **内窓ドロップシャドウ（Inner Recess Shadow）**: 厚紙フレームの窓の縁が写真表面に落とす微細な影（埋め込まれ感・立体感の向上）。
  - **銀塩粒子＆紙面グレイン**: 微細な粒子ノイズ。

### 2. 世界観を再現する厳選5大プリセット
ワンクリックで時代やカルチャーの象徴的なスタイルを呼び出せます：
- **`Classic 70s Square (SX-70)`**: 正方形 (1:1)、経年アイボリー紙、温かみのあるクリームハイライト、油性太マジック（無造作な旅人・写真家）。
- **`Nostalgic 90s Snap (600)`**: 正方形 (1:1)、クリーンホワイト紙、90年代特有のノスタルジック発色、青ボールペン（日常の記録者・家族アルバム）。
- **`Heisei Cheki Mini (Pop)`**: 縦長 (3:4)、クリーンホワイト紙、ハイキー・肌色重視トーン、チェキ丸文字ポップ ＋ ポスカピンク（放課後・推し活・平成チェキ）。
- **`Archival Field Note (Doc)`**: 横長 (4:3)、経年記録紙、渋い彩度減衰、端正な万年筆ペン字 ＋ 濃紺インク（几帳面な研究者・探偵）。
- **`Midnight Dark Frame (Noir)`**: 正方形 (1:1)、マットブラック枠、コントラスト高めのシネマティックトーン、繊細な独白スクリプト ＋ メタリックシルバー（静かな独白・映画のワンシーン）。

### 3. 書き手の個性を表す手書きフォント（日本語・英語完全対応）
余白に書き込む文字は、単なるテキストではなく「誰がその写真を撮って文字を書いたのか」を雄弁に物語ります。日本語（漢字・かな）と英数字を美しく描画できる厳選オープンソースフォント（SIL OFLライセンス）を完全同梱：
- **Traveler Marker (無造作な油性マジック)**: `RocknRoll One`
- **Diary Pen (丁寧な日常ボールペン)**: `Zen Kurenaido`
- **Heisei Pop (放課後・チェキ丸文字)**: `Hachi Maru Pop`
- **Archivist Note (几帳面な記録・万年筆)**: `Klee One`
- **Cinema Monologue (繊細な独白スクリプト)**: `Yomogi`
- **English Script (流麗な英字ブラシ)**: `Caveat Brush`

### 4. 人間にもAIエージェントにも親和性の高い設計
`caption_text` と `date_string` の入力フィールドは、ユーザーが自分で思い出を書き込むだけでなく、**AIエージェント（Muse / Claude / Gemini / Antigravity 等）が画像の内容を読み取って気の利いたキャプションを自動記入する** ワークフローにも最適化されています。

---

## ⚙️ パラメータ仕様

| パラメータ名 | 型 / 選択肢 | デフォルト | 説明 |
|---|---|---|---|
| `frame_format` | `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)` | `Portrait (Vertical)` | 最適な実在フィルム構図（チェキ / ポラロイド / ワイド） |
| `fit_mode` | `Crop to Window`, `Auto Aspect`, `Keep Aspect` | `Crop to Window` | アスペクト適合方式（窓いっぱい / 自動判別 / 原画比率維持） |
| `emulation_strength` | INT スライダー (`0`〜`100`) | `65` | `0`で非破壊、`1〜100`で構図連動化学現像エミュレート |
| `paper_tone` | `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` | `Pure White` | 印画紙カードの用紙カラー |
| `paper_texture` | INT スライダー (`0`〜`100`) | `50` | 印画紙物理スキャン質感（マテリアル感とエイジング劣化を二重分離） |
| `caption_text` | STRING | `""` | 余白に書き込む短文（日本語・英語対応） |
| `date_string` | STRING | `'98 12 24` | 日付文字列（`auto`, `today`, `random`, または任意文字） |
| `handwriting_style` | ドロップダウン (6種) | `Diary Pen (丁寧な日常ボールペン)` | 書き手のパーソナリティとフォント |
| `ink_color` | `Marker Black`, `Ballpoint Blue`, `Sharpie Red`, `Posca Pink`, `Metallic Silver`, `Stamp Navy` | `Ballpoint Blue` | ペンのインク色と物理質感 |
| `layout_mode` | ドロップダウン (4種) | `Center Caption + Right Date` | 余白内の配置レイアウト |
| `font_scale` | FLOAT (`0.5`〜`2.0`) | `1.0` | 文字サイズの倍率 |
| `crop_position` | ドロップダウン (9方向, optional) | `Center` | 構図アンカー (`Center`, `Top`, `Bottom`, `Left`, `Right`, `Top-Left`, `Top-Right`, etc.) |
| `crop_zoom` | FLOAT (`1.0`〜`3.0`, optional) | `1.0` | クロップ拡大率（端や四隅の被写体をクローズアップ） |
| `pan_x` / `pan_y` | FLOAT (`-1.0`〜`1.0`, optional) | `0.0` | アンカー位置からの微調整オフセット |
| `seed` | INT (optional) | `0` | ランダム日付や手書き微小ゆらぎの再現用シード |

### 📤 出力スロット
- **`image`** (`IMAGE`): フレーム・現像・手書き文字が合成された画像テンソル `[B, H, W, C]`
- **`window_mask`** (`MASK`): 内窓ダイカット角丸を反映した写真領域の高精度マスク `[B, H, W]`
- **`card_mask`** (`MASK`): 外枠ダイカット角丸を反映したポラロイドカード本体の高精度マスク `[B, H, W]`
- **`caption_out`** (`STRING`): 実際に描画されたキャプションおよび日付文字列

---

## 📦 インストール方法

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/treeturtlefall-arch/InstantFilmFrame.git
```
ComfyUI を再起動後、ノード追加メニューより **`image` > `film` > `Instant Film Frame (Caption & Emulation)`** を選択してください。
