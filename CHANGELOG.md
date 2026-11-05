# Changelog

All notable changes to `InstantFilmFrame` will be documented in this file.

## [0.6.0] - 2026-11-05
### Added
- **構図ファースト設計への抜本的再構築（上流から下流へのパラメータ思考フロー）**:
  - 最上段で手元の画像構図に合わせた「適した構図（`frame_format`）」を選択し、次に「アスペクト適合（`fit_mode`）」、次に「現像エミュレーション（0〜100）」、「印画紙質感」、「手書き文字」へと流れる明快な5層構造を採用。
  - **`frame_format` (3大構図)**:
    - **`Portrait (Vertical)`** 【デフォルト・AIポートレート最大公約数】: FUJIFILM instax mini 実寸準拠（窓 46×62mm ≈ 3:4 / 外枠 54×86mm クレカ比率）。SDXL/Fluxの縦長ポートレート（3:4, 2:3）がほぼノークロップで美しく収まる。
    - **`Square (Polaroid)`** 【王道クラシック】: Polaroid 600/SX-70 実寸準拠（窓 79×79mm 1:1 / 外枠 88.5×107.5mm）。
    - **`Landscape (Wide)`** 【横長ワイド】: instax WIDE 実寸準拠（窓 99×62mm ≈ 16:10 / 外枠 108×86mm）。
  - **`fit_mode` (3大適合方式)**:
    - **`Crop to Window`**: 選択した構図の窓いっぱいに切り抜き（9方向アンカー・ズーム対応）。
    - **`Auto Aspect`**: 入力画像の縦横比から Portrait / Square / Landscape を自動判別して最適フレームを適用。
    - **`Keep Aspect`**: 元画像比率を100%維持しつつ、縦長画像でもアゴの存在感を保つ「シミュラークル保護」付きスマートマージンを適用。
- **実在フィルム物理寸法の精密再現（リアリティ）＆ シミュラークル（記号性）の担保**:
  - 窓に対する左右・上部・下部（アゴ）のマージン比率をミリ単位の実測データに基づいて再計算（instax mini: 左右8.7%, 上13.0%, 下39.1% / SX-70: 左右6.0%, 上6.3%, 下29.7% / instax WIDE: 左右7.3%, 上8.1%, 下30.6%）。
- **スマートトーン連動（アプローチ2採用 ＆ アプローチ1への拡張性保持）**:
  - 構図を選ぶだけで最適なフィルム現像トーン（Portrait: Modern Clear / Square: 70s Warm Vintage / Landscape: 90s Cool Snap）が内部で自動連動。ユーザーは `emulation_strength`（0〜100）スライダーを動かすだけで直感的に現像可能。
  - 内部では `FILM_TONES` を構図から独立した辞書として保持し、将来的にUI上で明示的に選択する方式（アプローチ1）への切り替え余地を確保。
- **網羅的テストスイートの拡充**:
  - 構図幾何学テスト（`test_frame_formats_geometry`）、適合モードテスト（`test_fit_modes`）、トーン互換テスト（`test_tone_approach_compatibility`）、ノード層新旧シグネチャテスト（`test_backward_compatibility_node`）を追加し、計22テスト全通過を確認。
- **ドキュメント・ワークフローの刷新**:
  - `SPEC.md`, `AGENTS.md`, `workflows/instant_film_frame_workflow.json`, `web/js/instant_film_frame.js` を全面改定。

## [0.5.0] - 2026-11-05
### Added
- **構図自由度を最大化する「9方向クロップアンカー」＆「ズーム拡大スライダー」**:
  - 設定の煩雑さを防ぎつつ「写真の端や四隅の被写体を切り抜きたい」というリクエストを直感的に達成するため、`crop_position`（9方向アンカー）と `crop_zoom`（ズーム倍率 1.0〜3.0）をノードの `optional` スロットに新設。
  - **`crop_position` (9方向)**: `Center`（デフォルト）, `Top`, `Bottom`, `Left`, `Right`, `Top-Left`, `Top-Right`, `Bottom-Left`, `Bottom-Right` を選択可能。
  - **`crop_zoom` (1.0〜3.0x)**: ズームを適用することで短辺側にもスラック（余白）が生まれ、横長・縦長画像を問わず四隅の被写体（例: 右上の人物の顔、左下の小物等）を自由自在にクローズアップしてフレーム窓に配置可能に。
  - **アンカー連動パン微調整 (`pan_x`, `pan_y`)**: アンカー位置を基準としたまま、±1.0 の範囲で自然に微調整スライドが可能。
  - `Keep Aspect` モードでもズーム倍率とアンカー指定が機能し、元画像比率を維持したまま特定エリアをクローズアップ可能。
  - 単体テストスイート (`test_crop_positions_and_zoom`, `test_crop_position_and_zoom_node`) を追加。

## [0.4.0] - 2026-11-05
### Added
- **ポラロイドカード本体マスク (`card_mask`) の出力スロット新設**:
  - 外枠のダイカット角丸（四隅が外側 0.0、カード本体が 1.0）を反映したアンチエイリアスマスクを出力スロット第3段（`image`, `window_mask`, `card_mask`, `caption_out`）に追加。
  - 後段の `Image Composite Masked` 等と組み合わせることで、ポラロイドカード全体を透明背景PNGとして書き出したり、机や壁のテクスチャの上に自然に重ねる合成が可能に。
  - バッチパディングにも追従し、単体テスト（`test_card_mask_properties`）を追加。
  - 公式ワークフロー JSON (`workflows/instant_film_frame_workflow.json`) および `SPEC.md` を更新。
- **手書きテキストの自動スケーリング ＆ 衝突回避 (Auto-fit & Conflict Avoidance)**:
  - 長文キャプション入力時における左右枠外オーバーフローおよび右下日付との物理的衝突（文字の重なり）を完全解消。
  - `_auto_fit_font_and_text` によるリアルタイム文字幅計測・プロポーショナルフォント縮小。
  - 最小フォントサイズでも収まらない極端な超長文に対する安全な末尾省略（`…`）フォールバック。
  - `Center Caption + Right Date` における上下段の幾何学的分離センタリング配置により、日付の存在下でもキャプションが横幅を目一杯自然に活用可能に。
  - 長文キャプション・複数レイアウトモードでのテストケース (`test_text_auto_fit_and_collision_avoidance`) を追加。
- **ComfyUI バッチ処理の安全性ガード (Batch Safety Guard & Max-Canvas Padding)**:
  - バッチ入力（`[B, H, W, 3]`）処理時に、万が一画像間で出力サイズ（`H, W`）の不一致が生じた場合、バッチ内の最大寸法（`max_h, max_w`）へスキャナー背景色（`#16171a`）で安全に中央パディングを行い、`torch.stack` クラッシュを恒久防止。
  - バッチ内の全画像が同一サイズの場合は追加コピーなし（ゼロオーバーヘッド）で高速処理。
  - バッチ画像ごとに `seed + i` の微小オフセットを与え、同一バッチ内でも紙の繊維・テクスチャや手書きインクの揺らぎが自然に変化する演出を追加。
  - バッチ内テキストの重複排除・改行結合出力。
  - ノード層専用の単体テストスイート (`tests/test_nodes.py`) を追加。
- **Mod-8 解像度アライメント (`_align_dimension`, 切り上げ安全マージン方式)**:
  - 出力画像およびマスクの寸法（`canvas_w, canvas_h`）が常に 8 の倍数（VAE エンコードおよび ControlNet 完全互換）になるよう自動整列。
  - 左右対称マージンを崩さず、下余白（顎・Chin）の微細ピクセル調整で端数を安全に吸収。
  - 奇数解像度や極小画像でもマージン下限を割り込まない切り上げ（ceil）安全方式を採用。
  - 様々なサイズ・アスペクト比に対する網羅的単体テスト（`test_mod8_alignment_for_various_dimensions`）を追加。

### Changed & Fixed
- **フレーミング方式の集約 (`Crop (Fill)` ＆ `Keep Aspect` の2択化)**:
  - レターボックス（黒帯/余白パディング）を伴う `Fit (Pad)` を廃止し、実在規格の窓いっぱいに切り抜く **`Crop (Fill)`** と、元画像構図を完全維持した外枠を自動生成する **`Keep Aspect`** の2択に体験を集約。
  - `FRAME_SPECS` および `FRAME_ASPECTS` に `Keep Aspect` を正式追加（既存 `Keep Original` との完全互換を維持）。
- **プリセット選択時の個別パラメータ上書きバグ解消**:
  - `style_preset != "Custom"` の際に、引数で渡された `frame_aspect`、`paper_tone`、`handwriting_style`、`ink_color`、`layout_mode` がプリセット固定値で潰されていた問題を修正。ユーザーの明示的指定が常に最優先される仕様に是正。
  - ComfyUI ノード (`nodes.py`) の `frame_aspect` 選択肢一覧定義を修正。

## [0.3.0] - 2026-11-05
### Added
- **印画紙物理スキャン質感エンジン (`paper_texture: 0〜100` 独立スライダ新設)**:
  - 外部画像不要・NumPy/Pillow 完結の物理プロシージャル印画紙生成パイプラインを実装。
  - **ポリマーコート微細シボ (Micro-Linen / Satin Emboss)**: 1.2〜2.5px 周期の緻密なマット・シルク調エンボス凹凸を法線勾配（Bump Mapping）で計算し、左上スキャナ斜光による微細な立体陰影を付与。
  - **薬液ポッド立体構造 (Developer Pod Pillow & Seams)**: 下部余白（顎）のポッド膨らみ、トラップ上端プレス筋、左右縦シームの3Dハイトマップ。
  - **ダイカット断面 ＆ 外枠角丸**: 内窓ダイカット刃の沈み込み・断面反射ハイライト、および外枠のダイカット角丸。
  - **極限ヴィンテージ経年劣化 (100% 時の倍率強化)**: 非線形カーブにより、100% 指定時に数十年の強い酸化日焼け（飴色アンバー変色）、薬液浸透染み、フォクシング経年斑点、紙の反りを劇的に付与。
  - **Seed 連動個体差**: 紙肌、紙の反り方向、日焼けの非対称偏り、微細パルプ繊維・スキャンチリの配置が Seed ごとにランダム変化。
  - **インク・紙シボ相互作用**: 手書き文字が印画紙の微細凹凸に応じて自然に馴染み・掠れるブレンド処理を追加。

## [0.2.0] - 2026-11-05
### Added
- **5段階光学・化学現像エミュレーション (`_apply_instant_emulation`)**:
  - プラスチックレンズ光学緩和（Optical Softness: マイクロコントラスト減衰）。
  - 水平・周辺微小色収差（Chromatic Aberration）。
  - 化学現像トーンカーブ＆スプリットトーニング（Lifted Blacks & Highlight Roll-off）。
  - 排出ローラー薬液展開ムラ ＆ レンズ周辺減光（Vignette）。
  - 暗部優先の輝度連動色素雲グレイン（Luminance-Weighted Dye Cloud Grain）。
- **ダイカット立体フレーム構造**:
  - 内窓の微細角丸型抜きマスク（Die-Cut Inner Window Radius）。
  - 上・左の内側ガウス落ち影（Inner Drop Shadow）と下・右の紙断面反射（Edge Catchlight）。
  - 紙面の2階層テクスチャ（Meso Fiber + Micro Grain）。
- **手書きタイポグラフィ ＆ インク物理エンジン**:
  - フォント別視覚サイズ自動正規化テーブル（`FONT_NORM_FACTORS`）。
  - 1文字単位の微小回転・Yジッター・字間ゆらぎ ＆ 正確なベースライン整合（句読点浮きの解消）。
  - 行全体の自然な微小傾斜。
  - ペン種別インク物理プロファイル（`INK_PHYSICS`: マジック滲み・ボールペンかすれ・ポスカ・銀ペンラメ・スタンプ）。
- **プロトタイプ検証スクリプト拡張**:
  - `emulation_strength` 5段階比較シート（0% / 25% / 50% / 75% / 100%）の自動生成。

### Fixed & Enhanced
- **プリセット選択時の強度上書きバグ解消**:
  - `style_preset != "Custom"` の際に `config.emulation_strength` が無視されてプリセット固定値で上書きされていた問題を修正。
- **リニア補間モデルによる二重減衰の解消**:
  - 各エフェクトの二乗減衰を廃止し、完全現像状態から元画像への素直なリニアブレンドに一本化。
- **エミュレーションダイナミックレンジの大幅拡張**:
  - 旧100%の効き目を新50%基準とし、新100%では濃厚な青紫黒浮き、ゴールデンクリームハイライト、ドリーミーなレンズボケ、色収差、深いトンネル減光が劇的に現れるエフェクティブな仕様に刷新。

## [0.1.0] - 2026-11-05
### Added
- Initial project setup and architecture definition (`AGENTS.md`, `SPEC.md`).
