# InstantFilmFrame 仕様書 (SPEC.md)

## 1. パイプライン全体構造

入力画像（RGB）に対し、以下の4ステージでインスタント写真を生成する：

1. **Stage 1: 窓トリミング & アスペクト適合 (Window Cropping / Aspect Fit)**
   - フレーム種別（Square 1:1 / Mini Vertical 3:4 / Wide 4:3 等）の窓比率に合わせて入力画像をクロップ（またはフィット）。
   - `pan_x`, `pan_y`（-1.0〜+1.0）によるフレーミング微調整に対応。
2. **Stage 2: インスタント現像エミュレーション (`emulation_strength`: 0〜100)**
   - `0` の場合は入力ピクセルを完全維持（バイパス）。
   - `> 0` の場合、強度 $t = \text{emulation\_strength} / 100.0$ に比例して以下を適用：
     - **トーンカーブ & 色相シフト**: 暗部の持ち上げ（Lifted Blacks）、ハイライトのウォームクリーム化、プリセット固有のカラーバランス。
     - **光学周辺減光 (Lens Vignette)**: 簡易プラスチックレンズ特有の四隅の光量落ち。
     - **窓エッジの内側シャドウ (Inner Recess Shadow)**: 白枠の厚みによって写真窓の縁に落ちる微細な影。
3. **Stage 3: フレーム生成と紙面マテリアル (Frame & Paper Materiality)**
   - インスタントフィルム特有の非対称マージン（上・左右の細い縁 ＋ 下部の広い顎「Chin」領域）。
   - 紙の色味（Pure White / Warm Ivory / Aged Vintage / Matte Black）と微細な紙粒子ノイズ。
4. **Stage 4: 余白の短文（Caption）＆ タイムスタンプ描画 (Margin Handwriting & Stamp)**
   - 下部余白（Chin）に対して、`caption_text`（短文）および `date_text`（日付）を描画。
   - **手書き物理効果**:
     - 微小なベースライン傾き・文字ごとの位置ゆらぎ。
     - 油性マーカー／ボールペン／スタンプインクの濃度ムラ（インク溜まり・かすれ）。

---

## 2. 5つのスタイルプリセット（案・MVPターゲット）

| # | プリセット名 | フレーム形状・紙質 | 現像トーン (Emulation) | 書き手の人物像・フォントスタイル |
|---|---|---|---|---|
| 1 | **`Classic 70s Square (SX-70)`** | 正方形 (1:1) / 経年アイボリー紙 | 暖色クリームハイライト・深いシアンシャドウ | **無造作な旅人・アーティスト**：黒の油性マジック（Sharpie風）でサラッと書かれた英語・日本語メモ |
| 2 | **`nostalgic 90s Snap (600)`** | 正方形 (1:1) / クリーンホワイト紙 | 90年代ポラロイド特有の少し緑〜青みがかったノスタルジック発色 | **日常の記録者・家族アルバム**：少し丸みのある丁寧なボールペン／サインペン手書き文字 |
| 3 | **`Heisei Cheki Mini (Pop)`** | 縦長 (3:4) / ホワイト紙 | 明るくハイキー・少しマゼンタ寄りの肌色重視トーン | **放課後・推し活・ギャル**：丸文字ポップ体（ポスカ風カラーインク対応）で可愛く書かれた一言 |
| 4 | **`Archival Field Note (Doc)`** | 横長 (4:3) または正方形 / 少しくすんだ記録紙 | 彩度を抑えた渋いドキュメンタリートーン | **几帳面な研究者・探偵**：端正なペン字または回転ゴム印（日付スタンプ）による記録調 |
| 5 | **`Midnight Dark Frame (Noir)`** | 正方形 (1:1) / マットブラック枠 | コントラスト高め・退色したシネマティックトーン | **静かな独白・映画のワンシーン**：黒枠の上にシルバー（銀ペン）/ ホワイトマーカーで書かれた詩的な短文 |

---

## 3. 入出力スロット仕様（ComfyUI ノード MVP）

### 入力パラメータ（案）
- `image` (`IMAGE`): 入力画像テンソル
- `style_preset` (`COMBO`): `Custom` + 上記5プリセット
- `frame_aspect` (`COMBO`): `Square (1:1)`, `Mini Vertical (3:4)`, `Wide (4:3)`, `Keep Original`
- `paper_tone` (`COMBO`): `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black`
- `emulation_strength` (`INT` / Slider `0`〜`100`, default `65`): 画質変化エミュレート強度（`0`で元画像非破壊）
- `caption_text` (`STRING`, multiline=False): 余白に書き込む短文（空欄可）
- `date_string` (`STRING`): 余白に書き込む日付（空欄、`auto`, `today`, `random`, または任意文字列）
- `handwriting_style` (`COMBO`): 書き手のパーソナリティを表すフォント選択
- `ink_color` (`COMBO`): `Marker Black`, `Ballpoint Blue`, `Sharpie Red`, `Posca Pink`, `Metallic Silver`, `Stamp Navy`
- `layout_mode` (`COMBO`): キャプションと日付の配置バランス（`Center Caption + Right Date`, `Left Stacked`, `Caption Only`, `Date Only`）
- `pan_x` / `pan_y` (`FLOAT`, `-1.0`〜`1.0`): トリミング位置オフセット
- `seed` (`INT`): 手書きゆらぎ・ランダム日付用シード

### 出力スロット
- `image` (`IMAGE`): フレーム・現像・手書き文字が合成された完成画像
- `mask` (`MASK`): 写真窓領域（または手書き文字領域）のマスク
- `caption_out` (`STRING`): 実際に描画されたテキスト情報（キャプション＋日付）
