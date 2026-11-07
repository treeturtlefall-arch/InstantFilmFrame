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
> **フィルムトーン選択の設計決定（構図連動 Smart Default ＆ 独立トーン選択）**
> - **Smart Default 連動**: ユーザーが最上段で構図（`Portrait`, `Square`, `Landscape`）を選択すると、その構図に最も適したフィルム現像トーン（現代チェキ風人肌ハイキー / 70s暖色SX-70 / 90s青緑600）が自動連動。ユーザーは `emulation_strength`（0〜100）スライダーを動かすだけで迷わず直感的な現像を行えます。
> - **直感的かつ全方位をカバーする独立トーン（`film_tone`）**: 「色・質感ファースト」の命名体系（暖色・寒色・自然・淡色・鮮やか・白黒・映画調）を採用し、構図とは独立して自由にスタイルを選択可能。内部パラメータも銀塩モノクロノイズや有機的フィルムグレインに最適化されています。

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
  ・Crop to Window (Fill) : 実在規格の窓いっぱいに切り抜き (9方向アンカー / パン対応)
  ・Auto Aspect           : 画像の縦横比から Portrait / Square / Landscape を自動判別
  ・Keep Aspect           : 元画像比率を100%維持し、シミュラークルを保護したスマート外枠を付与
  ・Smart Subject Framing : SAM/Detector の subject_mask から被写体を黄金比位置 (上から約42%) へ自動配置＆頭上余白保護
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
  ・paper_texture (0〜100 スライダー, default 30): マテリアル感とエイジング劣化を分離した新エンジン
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
| **`Portrait (Vertical)`**<br>*(デフォルト)* | **FUJIFILM instax mini** | **46 × 62 mm**<br>(`0.7419` ≈ **3:4**) | **54 × 86 mm**<br>(`1 : 1.593` クレカ比率) | 左右: **8.7%**<br>上部: **13.0%**<br>下部(アゴ): **39.1%** | **Modern Clear (instax)**<br>(チェキ風・人肌ハイキー) |
| **`Square (Polaroid)`** | **Polaroid 600 / SX-70** | **79 × 79 mm**<br>(`1.0000` = **1:1**) | **88.5 × 107.5 mm**<br>(`1 : 1.215`) | 左右: **6.0%**<br>上部: **6.3%**<br>下部(アゴ): **29.7%** | **Warm Amber (70s Vintage)**<br>(SX-70風・濃厚暖色) |
| **`Landscape (Wide)`** | **instax WIDE** | **99 × 62 mm**<br>(`1.5968` ≈ **16:10**) | **108 × 86 mm**<br>(`1.256 : 1` ≈ **5:4**) | 左右: **7.3%**<br>上部: **8.1%**<br>下部(アゴ): **30.6%** | **Cool Cyan (90s Snap)**<br>(600/WIDE風・青緑スナップ) |

---

## 4. 独立トーンプロファイル定義 (`FILM_TONES`)

「色・質感ファースト」の直感的な命名規則 `[視覚的トーン] ([世界観・機種])` を採用し、写真表現の全方位を過不足なくカバーする厳選ラインナップ（全9項目 / 実質7トーン）：

1. **`Auto (Match Format)`**: 構図選択（Portrait / Square / Landscape）に自動連動する Smart Default。
2. **`Modern Clear (instax)`**: 明るいハイキー・清潔感のある発色・人肌の赤みと透明感を重視した現代チェキ風トーン。
3. **`Warm Amber (70s Vintage)`**: 黄色〜琥珀ハイライト・濃厚な青紫黒浮き・中度レンズボケ・70年代SX-70特有の濃厚なノスタルジートーン。
4. **`Cool Cyan (90s Snap)`**: 90年代ポラロイド特有の青緑がかった黒浮き・日常スナップに適した自然で爽やかなコントラスト。
5. **`Pastel Muted (Soft Dream)`** ★新設: 軟調・低めの彩度・ふんわり白浮き（ミルクフェード）・控えめな周辺減光。現代のアイドルチェキや淡色イラストに最適。
6. **`Vivid Pop (Summer Punch)`** ★新設: 原色がパキッと弾ける高彩度・高コントラスト・トイレンズ微色収差。夏・海・フェス・ロモ風ストリート。
7. **`Classic B&W (Monochrome)`** ★新設: 完全脱色（スライダー連動で階調調整）・温黒調ハイライト・純銀塩輝度グレイン（カラーノイズゼロ）。公式ポラロイド/チェキ白黒フィルムの階調美。
8. **`Cinematic Teal (Moody Film)`** 改名整理: 青緑（ティール）黒浮き・青白いハイライト・強烈なトンネル減光。夜景・フラッシュ直焚き・映画のワンシーン。
9. **`Bypass (No Filter)`**: 元画像のRGBピクセル値を完全維持し、現像エミュレートを行わない（フレームと手書き文字のみ合成）。

---

## 5. 手書きタイポグラフィ ＆ ペン別インク物理仕様

### 5.1 2階層スマートセレクター（`handwriting_style` ⇄ `font_choice`）
ユーザーの直感的な思考フローに沿い、第1階層の「世界観スタイル枠」を選択すると、第2階層の「フォント選択肢」がリアルタイムに連動して最適候補に絞り込まれる2階層UIを採用：

1. **`Diary Pen (Casual Notes)`** (日常メモ・大人の走り書き):
   - `Auto (推奨: Tekitou Poem)`: 大人が無造作に書き留めた自然な抜け感。
   - `Tekitou Poem (Casual Notes)` [SIL OFL 1.1 / JIS第1〜第4水準・約16,100字網羅]
   - `Tekitou Poem Bold (Sign Pen)` [SIL OFL 1.1]
   - `Zen Kurenaido (Ballpoint)` [SIL OFL 1.1]
   - `Yomogi (Delicate Script)` [SIL OFL 1.1]
   - `851 Tegaki Zatsu (Quick Scribble)` [独自フリー]
   - `Mushin (Relaxed Script)` [独自フリー]
2. **`Heisei Pop (Round Cheki)`** (チェキ・ポスカ丸文字):
   - `Auto (推奨: Seto Font)`: 親しみやすくぽってり愛らしい手書き丸文字。
   - `Seto Font (Round Pop)` [SIL OFL 1.1]
   - `Hachi Maru Pop (Retro Pop)` [SIL OFL 1.1]
   - `FZ Korota (Cafe Light)` [SIL OFL 1.1]
3. **`Traveler Marker (Chisel Tip)`** (太マーカー・油性マジック):
   - `Auto (推奨: Tekitou Poem Bold)`: 無造作な太字手書き・サインペン調の自然な抜け感と高い可読性。
   - `Tekitou Poem Bold (Sign Pen)` [SIL OFL 1.1]
   - `Yusei Magic (Permanent Marker)` [SIL OFL 1.1]
   - `851 MakaPop (Thick Marker)` [独自フリー]
   - `RocknRoll One (Geometric Pop)` [SIL OFL 1.1]
4. **`Archivist Note (Fountain Pen)`** (万年筆・記録・古文書):
   - `Auto (推奨: Yuji Syuku)`: クラシックな万年筆・小筆のインク溜まりと端正な払い。
   - `Yuji Syuku (Fountain Pen)` [SIL OFL 1.1]
   - `Klee One (Neat Pen)` [SIL OFL 1.1]
   - `Nani Font (Brush Pen)` [SIL OFL 1.1]
   - `851 Chikara (Emotional Brush)` [独自フリー]
5. **`Cinema Monologue (Subtitles & Script)`** (繊細独白・英字スクリプト):
   - `Auto (推奨: Cinecaption)`: 洋画の手書き映画字幕そのものの情緒とシネマ感。
   - `Cinecaption (Cinema Subtitle)` [独自フリー]
   - `Caveat Brush (Casual Brush)` [SIL OFL 1.1]
   - `Pinyon Script (Calligraphy)` [SIL OFL 1.1]
   - `Slackside One (Relaxed Felt)` [SIL OFL 1.1]
6. **`All Fonts (Direct Access)`** (全書体から選択): 全20書体からフラットに直接選択可能。

### 5.2 欧和混植 ＆ 自動フォールバックパイプライン
- **cmap高速パース**: 外部依存なし（標準ライブラリ `struct`）で各フォントの cmap テーブル（format 4 / format 12）をバイナリ解析し、収録文字コードを O(1) で即座に判定。
- **豆腐（□）ゼロ保証**: 選択フォントにグリフが無い文字（例: `Slackside One` に漢字を渡した場合や、一般的な手書きフォントで第2〜第4水準の難読漢字が入力された場合）は、約16,100文字を網羅する `Tekitou Poem`（`TekitouPoem.ttf`）へ自動フォールバック。
- **文字サイズ動的正規化**: 混植時もフォントごとの正規化係数（`FONT_NORM_FACTORS`）を考慮してサイズを動的調整し、文字の高さ・太さの違和感を排除。

### 5.3 視覚サイズ自動正規化 (`FONT_NORM_FACTORS`)
フォント固有のEM仮想ボディや字面（x-height）の差異を吸収し、同一の視覚占有面積・高さを保持：
- `Yusei Magic`: `0.98`
- `Tekitou Poem`: `1.05`
- `Seto Font`: `1.00`
- `Yuji Syuku`: `1.05`
- `Yomogi`: `1.10`
- `Cinecaption`: `1.04`
- `Caveat Brush`: `1.15`
- `Pinyon Script`: `1.25`
- `Slackside One`: `1.18`
- `851 Tegaki Zatsu`: `1.08`
- `851 MakaPop`: `0.95`
- `Mushin`: `1.04`
- `FZ Korota`: `1.12`

### 5.4 インク物理プロファイル (`INK_PHYSICS`)
印画紙表面の物理特性（樹脂ラミネート層）および現代のインスタント写真文化（日常スナップ・アイドル販売チェキ）を忠実に再現する、4系統・全14色のインク物理体系：

1. **定番・油性マーカー (Marker / マッキー系)**
   - **`Marker Black (Permanent)`** ★【新デフォルト】: わずかに青紫・アンバーを帯びた濃厚な油性染料漆黒。フェルト芯から紙繊維に染み出す微小な滲み（Bleed）と文字端のインク溜まり。
   - **`Marker Red (Permanent)`**: 鮮烈な油性レッド。マル付けや強調メッセージ。
   - **`Marker Blue (Permanent)`**: クッキリした油性ブルーサインペン。旅の記録。
2. **アイドル・デコカラー (Posca / 不透明水性顔料系)**
   - チェキ会やコンカフェで多用されるポスカ極細・細字の質感をエミュレート。高隠蔽・マット均一な発色で、下地の写真や濃色ペーパーの上からでも鮮明に描画可能。
   - **`Posca Pink (Opaque Paint)`**: 王道アイドルチェキ！高発色ネオンピンク・ハートマークの代名詞。
   - **`Posca Yellow (Opaque Paint)`**: 白地用紙でも白飛びせずパキッと読める濃厚カナリアイエロー（コントラスト比 2.0:1）。星やハイライト落書きに最適。
   - **`Posca Sky Blue (Opaque Paint)`**: 清涼感あふれるシアン水色。推し色（青・水色担当）。
   - **`Posca Lime (Opaque Paint)`**: 白地でも文字輪郭がしっかりと立つ高視認性ライムグリーン（コントラスト比 3.1:1）。推し色（緑担当）。
   - **`Posca Violet (Opaque Paint)`**: 華やかで小悪魔なラベンダー紫。推し色（紫担当）。
   - **`Posca Orange (Opaque Paint)`**: 赤みを効かせて白飛びを防いだ高発色ビタミンカラー（コントラスト比 3.4:1）。推し色（橙担当）。
   - **`Posca White (Opaque Paint)`**: **重要デコペン**。黒枠（Matte Black）や暗い写真窓の上に重ね描きできる不透明ピュアホワイト。
3. **キラキラ・金属粉 (Metallic / スペキュララメ系)**
   - **`Glitter Gold (Metallic)`**: 生誕記念・限定チェキ用の金粉スペキュラ反射ノイズ。
   - **`Metallic Silver (Metallic)`**: 暗い紙枠（Matte Black等）の上で煌めく銀粉スペキュラ反射ノイズ。
4. **クラシック・記録 (Ballpoint / Stamp系)**
   - **`Ballpoint Blue (Ballpoint)`**: 金属ボールペン特有の筆圧によるかすれ（高周波スクラッチ）。昭和〜平成の手帳メモ風。
   - **`Stamp Navy (Ink Stamp)`**: ゴム印・万年筆特有のインク抜けと掠れ。公的・学術アーカイブ記録風。

> [!NOTE]
> **未収録グリフ（Unicode絵文字など）の安全フォールバック**:
> 主フォントおよび全水準漢字フォールバックフォントに収録されていない特殊文字（携帯絵文字など）が入力された場合、FreeTypeによる不格好な未定義四角枠（「豆腐」□）の描画を防止するため、描画エンジン（`_measure_text_width` / `_render_handwritten_text_layer`）が安全にスキップしてレイアウト破綻を防ぎます。なお、一般的な記号（`♡`, `♥`, `☆`, `★`, `♪`, `〜`, `！`, `？` 等）は全書体・フォールバックで完全対応しています。

### 5.5 手書きの「揺らぎ（Human Wobble）」運動生理学モデル (`handwriting_wobble: 0〜100`)
デジタルな完全整列（`0`）から、生き生きとした手書きの呼吸（`50`）、そしてエモーショナルな走り書き（`100`）までを1本のスライダーでシームレスに再現する運動生理学シミュレーション：

1. **物理横移動距離ベースの手首ピボット曲線（実寸スパン & 短文減衰ゲート）**:
   - 文字数インデックス比（`i / (N-1)`）による正規化を撤廃し、人間の手首が無理なく自然に回転する実寸スパン（約8.5文字分 `wrist_span`）に基づく物理無次元距離 $u = (x - x_{\text{mid}}) / \text{wrist\_span}$ を導入。
   - 短文減衰ゲート $g_{\text{len}} = \text{clip}((L_{\text{total}} - 0.8 s) / 2.8 s, 0.0, 1.0)$ により、2〜3文字の単語（例: 「海へ」「夏休み」）や短い日付に対して急激な山型・谷型の折れ曲がりや文字の「ハの字」開きが起きる現象を原理的に解消。
2. **書体・ペン種別の書字キネマティクス（`FONT_KINEMATICS`）**:
   - **筆記体 (`Connected Script`: `Pinyon Script`, `Caveat Brush`)**: リガチャー（繋ぎ線）の切断を防止するため字間揺らぎをゼロ（`dx_mul = 0.0`）、文字回転・上下ジッターを大幅抑制し、行全体の優美なうねりで表現。
   - **端正・字幕 (`Neat / Subtitle`: `Cinecaption`, `Klee One`, `Yuji Syuku`)**: 几帳面な大人の筆致を再現し、アークや回転・上下ジッターを上品に抑制。
   - **丸文字 (`Heisei Pop`: `Seto Font`, `Hachi Maru Pop`, `FZ Korota`)**: コロコロと弾む字粒感と愛らしいリズム（回転・スケール増幅）。
   - **走り書き (`Quick Scribble`: `851 Tegaki Zatsu`, `851 MakaPop`, `851 Chikara`)**: 勢いのあるラフな筆致と右上がりバイアス。
   - **ゴム印 (`pen_type == "stamp"`: `Stamp Navy`)**: 手首アークゼロ（`arc_mul = 0.0`）、文字ジッター極小の剛体スタンプとして振る舞い、印面全体の一括傾きと「片当たり印圧ムラ」で表現。
3. **1次自己相関（AR(1)）運動ドリフト ＆ 文字種リズム**:
   - 隣り合う文字の角度・上下・字粒が前の文字の状態を引き継ぐ運動慣性（自己相関）を導入し、機械的なホワイトノイズ（切り貼り感）を排除（空白文字でペンが紙から離れた際に慣性を緩和リセット）。
   - 文字種（漢字: 重心安定・字粒+1.5%、かな: 流麗・字粒-1.5%、記号: 末尾アクセント+3.0%）および日付モード（`is_date=True`: 数字列の整然とした引き締め）に応じた人間の筆記リズムを再現。
   - グリフのベースライン中心をピボットとしたサブピクセルアフィン変換により、階段状のガタつきを解消。
4. **筆記速度連動のインク物理変調**:
   - `wobble` が高い（速書き）ときほど、横方向の微細筆圧グラデーション（書き始めのインク溜まりと書き終わりの抜け）および濃度ムラ・かすれが強調。
   - ゴム印では押し当て時の偏り（片当たり印圧グラデーション）を再現。
5. **余白幾何予算・`max_tilt_deg` 動的クランプ ＆ 充填率連動マクロ配置**:
   - キャプションの推定横幅と余白上下余裕から幾何学的最大傾斜角 $\theta_{\max} = \min(2.8^\circ, \arctan(\Delta h / W))$ を動的算出してクランプ。長文時ほど自然に水平を保ち、余白の食い潰しや写真窓・日付との衝突を完全防止。
   - 充填率（Fill Ratio）ダンパーにより、余白に余裕がある短文では自由な目分量配置を許容し、余白一杯の長文では整然とした位置を維持。

---

## 6. 入出力スロット仕様（ComfyUI ノード）

### 入力パラメータ（思考フロー順）
- `image` (`IMAGE`): 入力画像テンソル `[B, H, W, C]`
- `frame_format` (`COMBO`): `Portrait (Vertical)`, `Square (Polaroid)`, `Landscape (Wide)`
- `fit_mode` (`COMBO`): `Crop to Window`, `Auto Aspect`, `Keep Aspect`
- `crop_position` (`COMBO`): 9方向クロップアンカー (`Center`, `Top`, `Bottom`, `Left`, `Right`, `Top-Left`, `Top-Right`, `Bottom-Left`, `Bottom-Right`, default `Center`)
- `pan_x` / `pan_y` (`FLOAT`, `-1.0`〜`1.0`, default `0.0`): アンカー位置からの微調整パンオフセット
- `film_tone` (`COMBO`): 独立フィルム現像トーン（default `Auto (構図連動)`）
- `emulation_strength` (`INT` / Slider `0`〜`100`, default `65`):
  - `0`: 写真の色調は完全非破壊バイパス（元画像ピクセル完全維持）
  - `1〜100`: 光学ソフトネス・色収差・現像トーン・薬液ムラ・輝度連動粒子を連続付与
- `paper_tone` (`COMBO`): `Auto (構図連動)`, `Pure White`, `Warm Ivory`, `Aged Vintage`, `Matte Black` (default `Auto (構図連動)`)
- `paper_texture` (`INT` / Slider `0`〜`100`, default `30`):
  - `0`: 完全デジタルフラット白枠（テクスチャ無効）
  - `30` 【デフォルト】: 滑らかで清潔なポリマー印画紙（ダイカット断面・サテン微光沢・アゴ立体感、黄ばみ/カビ/繊維ゼロ）
  - `50`: 本物感・清潔な白枠と立体感・微光沢が調和した標準印画紙カード
  - `75`: 自然な保管経年感（わずかな日焼け・微小チリ）
  - `100`: 極限ヴィンテージ経年劣化（数十年の強い酸化日焼け・薬液浸透染み・フォクシング斑点・反り）
- `caption_text` (`STRING`): 余白に書き込む短文（日本語・英語対応）
- `date_string` (`STRING`): 日付文字列（`today`, `random`, または任意文字）
- `handwriting_style` (`COMBO`): 書き手の人物像・世界観スタイル枠 (5大スタイル + All Fonts)
- `font_choice` (`COMBO`): スタイル枠連動のフォント選択 (default `Auto`)
- `ink_color` (`COMBO`): ペンのインク色と物理特性 (全14種, default `Marker Black (油性マッキー黒)`)
- `layout_mode` (`COMBO`): 配置レイアウト (4種)
- `font_scale` (`FLOAT`, `0.5`〜`2.0`, default `1.0`): フォント拡大縮小率
- `handwriting_wobble` (`INT` / Slider `0`〜`100`, default `50`): 手書き文字の揺らぎ度（`0`: 完全デジタル整列、`50`: 自然な手書き、`100`: ラフな走り書き）
- `seed` (`INT`, default `0`): 手書き微小ゆらぎ・ランダム日付再現用シード
- `subject_mask` (`MASK`, optional): SAM (Segment Anything) や Face/Person Detector 等からの被写体マスク。接続時は最優先で被写体を自動追従し、写真窓の三分割黄金位置（上から約42%）へ自動フレーミング＆頭上余白を保護。

### 出力スロット
- `image` (`IMAGE`): フレーム・現像・手書き文字が合成された完成画像テンソル `[B, H, W, C]`
- `window_mask` (`MASK`): ダイカット角丸を反映した写真窓領域の高精度マスク `[B, H, W]`
- `card_mask` (`MASK`): 外枠ダイカット角丸を反映したポラロイドカード本体の高精度マスク `[B, H, W]`
- `caption_out` (`STRING`): 実際に描画されたテキスト情報（キャプション ＋ 日付）
