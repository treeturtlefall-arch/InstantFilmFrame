# Changelog

All notable changes to `InstantFilmFrame` will be documented in this file.

## [1.4.0] - 2026-11-07
### Changed & Optimized (`handwriting_wobble` の運動生理学モデル刷新 ＆ パラメーター厳密連動)
- **実寸スパン基準の手首ピボット曲線 ＆ 短文減衰ゲート**:
  - 文字数比率（`i / (N-1)`）による正規化アークを撤廃し、人間の手首可動域（約8.5文字分 `wrist_span`）に基づく実寸物理距離モデルへ刷新。
  - 短文減衰ゲートを導入し、2〜3文字の短い単語（例: 「海へ」「夏休み」）や短い日付で発生していた不自然な山型・谷型の折れ曲がりや文字の「ハの字」開きを根本解消。
- **書体・ペン種別の書字キネマティクス体系 (`FONT_KINEMATICS` / `get_handwriting_kinematics`)**:
  - 全書体同一乱数を廃止し、書体の骨格・筆記具の構造に応じた6大キネマティクスプロファイルを新設：
    - **Connected Script (筆記体)**: 字間スラックゼロ（`dx_mul = 0.0`）、回転・上下ジッターを大幅抑制し、リガチャー（繋ぎ線）の切断を防止。
    - **Neat / Subtitle (端正・字幕)**: 几帳面な大人の上品な筆致（アーク・ジッターを約50%に抑制）。
    - **Heisei Pop (丸文字・チェキ)**: コロコロと弾む愛らしい字粒リズム。
    - **Quick Scribble (走り書き)**: 勢いのあるラフな筆致と右上がりバイアス。
    - **Rubber Stamp (`Stamp Navy`)**: 手首アークゼロ（`arc_mul = 0.0`）、ジッター極小の剛体スタンプ特性＋片当たり印圧ムラを再現。
- **1次自己相関（AR(1)）運動ドリフト ＆ 文字種・日付別リズム**:
  - 隣り合う文字が前の文字の角度・上下・字粒を引き継ぐ運動慣性モデルを導入し、機械的な切り貼り感を一掃。
  - 漢字（重心安定・字粒大）、ひらがな（流麗）、記号（末尾アクセント）、日付（数字列の整然とした引き締め）の役割連動を実現。
  - グリフのベースライン中心をピボットとしたサブピクセルアフィン変換により、整数丸めによる階段状ガタつきを解消。
- **筆記速度連動インク物理 ＆ 余白幾何予算クランプ**:
  - `wobble` 連動の横方向筆圧グラデーション（書き始めのインク溜まりと書き終わりの抜け）と印圧ムラを付与。
  - 余白高さに対する最大傾斜角 $\theta_{\max} = \min(2.8^\circ, \arctan(\Delta h / W))$ の動的算出・受け渡しにより、長文時の余白食い潰しや写真窓・日付との衝突を完全防止。
  - 充填率連動のマクロ配置ダンパーにより、長文時ほど整然とした安定配置を担保。
- **全ドキュメント・テスト同期**:
  - `SPEC.md`, `tests/test_instant_frame.py` に新規仕様と4件の単体テストを追加し、全36件のテストが完全通過することを確認。

## [1.3.0] - 2026-11-07
### Changed & Optimized (`film_tone` の「色・質感ファースト」刷新 ＆ ラインナップ最適化)
- **ユーザーフレンドリーな命名体系への統一**:
  - 機種名先行から、ドロップダウンを開いた瞬間に仕上がりの色味・空気感が直感的に伝わる `[視覚的トーン] ([世界観・機種])` 規則へ再編。
  - **新設**:
    - `Pastel Muted (Soft Dream)`: 現代のアイドルチェキや淡色イラスト・ポートレートに最適なふんわりハイキー・ミルクフェード軟調トーン。
    - `Vivid Pop (Summer Punch)`: 夏の海やフェス、ストリートスナップ向けの原色が鮮烈に弾ける高彩度・トイカメラ風トーン。
    - `Classic B&W (Monochrome)`: 公式ポラロイド・チェキ白黒フィルムの階調美を再現する本格銀塩モノクロ。
  - **洗練・改名**:
    - `70s Warm Vintage (SX-70)` → `Warm Amber (70s Vintage)`: 夕暮れ・琥珀暖色トーン。セピアの役割も自然に包含。
    - `90s Cool Snap (Polaroid 600)` → `Cool Cyan (90s Snap)`: 爽やかな青緑日常スナップ。
    - `Cinematic Noir (Faded Film)` → `Cinematic Teal (Moody Film)`: 重厚な映画調ティール＆オレンジ・夜景フラッシュトンネル減光。
  - **断捨離**:
    - `Archival Sepia (Documentary)` を削除（`Warm Amber` と用紙質感 `Warm Ivory` / `Aged Vintage` の組み合わせでより自然に表現できるため、選択肢の重複と決定麻痺を解消）。
- **光化学現像エミュレーションの進化（純銀塩グレイン ＆ 有機的カラー粒子）**:
  - `instant_frame.py` の粒子生成ロジックを改良。白黒フィルム（`saturation <= 0.01`）時は完全な輝度ノイズのみを加算し、不自然なカラーノイズの混入を徹底排除。
  - カラーフィルム時も主輝度グレイン75%＋微小色素雲クロマグレイン25%のブレンド構成に最適化し、より有機的で本物感のあるフィルム粒子へ進化。
- **全ドキュメント・テスト完全同期**:
  - `SPEC.md`, `README.md`, `README_ja.md`, `tests/test_instant_frame.py` を新仕様に同期し、全39件のテストが完全通過することを確認。

## [1.2.1] - 2026-11-07
### Changed
- **`paper_texture` スライダーの初期値を `30` に変更**:
  - デフォルトの印画紙質感を、より清潔で滑らかなポリマー印画紙（ダイカット断面・サテン微光沢・アゴ立体感、経年劣化ゼロ）である `30` に更新。
  - `nodes.py`, `instant_config.py`, サンプルワークフロー、ドキュメント、テストスイートを一括同期。

### Fixed
- **高解像度・大きな文字サイズ時の末尾文字クリッピング不具合を修正**:
  - `_render_handwritten_text_layer` において、中間キャンバス余白が固定値（+40 / 15px）であったため、フォントサイズが拡大した際に末尾文字（"s" 等）の右端がキャンバス境界で垂直に切り落とされていた問題を解消。
  - フォントサイズに比例する動的セーフティマージン（`margin_x = max(40, int(font_size * 1.5))`、`margin_y = max(40, int(font_size * 1.0))`）を導入し、全20書体でクリッピングが起きないことを検証・回帰テストを追加。

## [1.2.0] - 2026-11-07
### Changed (英語プライマリ / English-Primary への完全刷新)
- **ウィジェット選択肢・定数キーの英語プライマリ統一**:
  - ComfyUIエコシステムおよび国際標準（OSSスタンダード）に準拠し、内部キーおよびUIドロップダウンの選択肢から日本語を完全排除してクリーンな英語表記へ刷新。
  - **`film_tone`**:
    - `Auto (構図連動)` → `Auto (Match Format)`
    - `Modern Clear (instax風ハイキー)` → `Modern Clear (instax)`
    - `70s Warm Vintage (SX-70風濃厚暖色)` → `70s Warm Vintage (SX-70)`
    - `90s Cool Snap (600風青緑スナップ)` → `90s Cool Snap (Polaroid 600)`
    - `Archival Sepia (几帳面な記録・セピア)` → `Archival Sepia (Documentary)`
    - `Cinematic Noir (クール退色シネマ)` → `Cinematic Noir (Faded Film)`
    - `Bypass (色調変更なし)` → `Bypass (No Filter)`
  - **`paper_tone`**:
    - `Auto (構図連動)` → `Auto (Match Format)`
  - **`handwriting_style`**:
    - `Diary Pen (日常メモ・大人の走り書き)` → `Diary Pen (Casual Notes)`
    - `Heisei Pop (チェキ・ポスカ丸文字)` → `Heisei Pop (Round Cheki)`
    - `Traveler Marker (太マーカー・油性マジック)` → `Traveler Marker (Chisel Tip)`
    - `Archivist Note (万年筆・記録・古文書)` → `Archivist Note (Fountain Pen)`
    - `Cinema Monologue (繊細独白・英字スクリプト)` → `Cinema Monologue (Subtitles & Script)`
    - `All Fonts (全書体から選択)` → `All Fonts (Direct Access)`
  - **`font_choice` (全20書体)**:
    - ローマ字フォント名＋英語筆致補足の国際標準表記に統一（例: `Tekitou Poem (Casual Notes)`, `Seto Font (Round Pop)`, `Yusei Magic (Permanent Marker)`, `Cinecaption (Cinema Subtitle)` 等）。
  - **`ink_color` (全14色)**:
    - 物理プロファイル英語表記に統一（例: `Marker Black (Permanent)`, `Posca Pink (Opaque Paint)`, `Glitter Gold (Metallic)`, `Ballpoint Blue (Ballpoint)`, `Stamp Navy (Ink Stamp)` 等）。
- **フロントエンド & ワークフロー同期**:
  - `web/js/instant_film_frame.js` の動的連動キーを `All Fonts (Direct Access)` に同期。
  - 公式サンプルワークフロー `workflows/instant_film_frame_workflow.json` のウィジェット値を新英語キーへ更新。
- **テストスイート & スクリプト同期**:
  - `tests/test_instant_frame.py`, `tests/test_nodes.py` を更新し、全37件の単体テストが完全通過することを確認。
  - `scripts/*.py` 内のパラメータ指定を新英語キーに更新。
- **公式ドキュメント同期**:
  - `README.md`, `README_ja.md`, `SPEC.md`, `AGENTS.md` のパラメータ表・仕様解説を最新仕様に更新。

## [1.1.0] - 2026-11-07
### Removed (設定の断捨離・不要ロジックの完全切断)
- **`crop_zoom` の完全削除**:
  - ノードのパラメータをスリム化し、クロップ微調整を「9方向アンカー（`crop_position`）」、「パンオフセット（`pan_x`, `pan_y`）」、および「被写体追従（`subject_mask`）」の3本柱に集約。
- **`Auto (Smart Subject)` の削除（正直なプロ仕様への一本化）**:
  - `crop_position` から、背景の高周波エッジに引っ張られて頭が切れるリスクのあった古典的エッジヒューリスティクス（`Auto (Smart Subject)`）を撤廃。
  - 被写体追従は、SAM / YOLO 等のニューラルネットワーク認識マスクを接続する極めて信頼性の高い `subject_mask` のみに一本化。
- **古いバックアップファイル (`*.bak`) の完全撤去**:
  - ワークスペース内に残留していた `instant_config.py.bak`, `instant_frame.py.bak`, `nodes.py.bak`, `SPEC.md.bak` を完全削除。

### Changed & Optimized (UI階層と思考フローの最適化)
- **`film_tone` の Level 3 昇格（`required` 化）**:
  - `optional` の最下部に埋もれていた `film_tone` を、Level 3（現像エミュレーション）の `emulation_strength` 直上へ移動。
  - デフォルトは `Auto (構図連動)` を維持し、スライダー1本での手軽さと明快なトーン指定の両立を実現。
- **`seed` の `required` 末尾移動**:
  - ComfyUI の乱数生成ウィジェット（control_after_generate: fixed / randomize / increment）と確実に連動するよう `required` 末尾へ配置。
- **`optional` スロットの純化**:
  - `optional` を純粋な外部ノード接続端子である `subject_mask`（`MASK`）のみに整理。
- **シグネチャとフォント解決の厳密化**:
  - `nodes.py` の `IS_CHANGED` から不要な `**kwargs` を削除。
  - `instant_config.py` の `resolve_handwriting_font` から不要な拡張子直打ちフォールバックを排除。
  - `tests/test_instant_frame.py` 内に残存していた古いインクキー表記（`"Metallic Silver"`）を正式名称（`"Metallic Silver (シルバーラメ)"`）へ修正。
- **公式ドキュメント・ワークフロー完全同期**:
  - `workflows/instant_film_frame_workflow.json`, `SPEC.md`, `README.md`, `README_ja.md`, 全テスト（全37件パス）を新仕様に完全同期。

## [1.0.0] - 2026-11-07
### Added (公式ビジュアルアセット & リリースドキュメント)
- **看板ヒーローバナー (`assets/hero_banner.png`)**:
  - スタジオデスク背景に構図の異なるインスタント写真（instax mini 縦長チェキ・カメラを構える少女）を自然な影と立体チルト角で配置した、世界水準の看板グラフィック。
- **物理質感比較グラフィック (`assets/comparison_flat_vs_physics.png`)**:
  - 従来の素朴な透過PNG枠合成と本作の物理エミュレーション（内窓ダイカット微小角丸 320% マクロ、油性インク毛細管現象 320% マクロ、ダイレクト描画チェックリスト）の対比を視覚化したキラーインフォグラフィック。
- **0〜100 光化学現像ステップ比較 (`assets/emulation_strength_steps.png`)**:
  - Polaroid SX-70 (70s Warm Vintage) を用いた 0% (非破壊バイパス), 25%, 50%, 75%, 100% (極限現像) の 5 段階連続変化比較シート。
- **0〜100 印画紙質感・エイジングステップ比較 (`assets/paper_texture_steps.png`)**:
  - instax mini 縦長チェキを用いた 0% (フラットデジタル), 25% (新品ポリマー), 50% (天然パルプ繊維), 75% (マイルドエイジング), 100% (ヴィンテージパティナ) の 5 段階比較シート。
- **代表作例ギャラリー 6 選 (`assets/showcase_gallery/`)**:
  - 多様な構図（Portrait 3:4 / Square 1:1 / Landscape 16:10）、用紙カラー（Pure White / Warm Ivory / Aged Vintage / Matte Black）、現像トーン、インク色（マッキー、ポスカ、銀ペンラメ、スタンプ紺）を組み合わせたフル解像度作例 6 点と一覧グリッドシート (`overview_grid.jpg`)。
- **日英 1:1 完全同期ドキュメント (`README.md`, `README_ja.md`)**:
  - `readme-craft` スキルの規律に準拠し、黄金比ヘッダー、アンチテーゼ比較表、GFM 半角スペース太字規則を徹底した世界水準の公式ドキュメントを公開。

### Improved (印画紙質感スライダーの数理カーブ刷新)
- **`paper_texture` の知覚線形化と立体感強化**:
  - `instant_frame.py` の `_generate_scanned_instant_paper` におけるスライダー応答曲線を再設計。
  - 従来 0〜50% で変化が知覚されにくかった問題を解消し、`eff_s ** 0.70` による自然なパルプ凹凸の立ち上がりと、`((eff_s - 0.08) / 0.92) ** 1.35` による緩やかな経年酸化・フォクシングのグラデーションを実現。
  - 窓枠ダイカットベベルおよびエンボス振幅を最適化し、新品カードから半世紀を経たヴィンテージまで豊かに表現。

## [0.12.0] - 2026-11-07
### Removed (後方互換レイヤーの完全切断)
- **旧インクキー後方互換辞書 (`INK_COLOR_ALIASES`) の完全削除**:
  - `instant_config.py` から `INK_COLOR_ALIASES` を削除。インク名は正式名称（全14種）のみを直接受け付ける厳格な仕様へ一本化。
  - `resolve_ink_key` のあいまい検索・部分一致探索ロジックを廃止し、正規キーの直接引当および未指定時の安全なデフォルト値返却のみに単純化。
  - ワークフロー JSON (`workflows/instant_film_frame_workflow.json`) および全スクリプト（`scripts/*.py`）内の旧インクキー表記（`"Ballpoint Blue"`, `"Marker Black"`, `"Sharpie Red"` 等）をすべて正式名称へ置換・更新。
- **日付パーサーの旧キー `"custom"` 判定を切断**:
  - `resolve_date_string` およびノードの `IS_CHANGED` から旧パラメータ名残の `"custom"` 判定を削除。`"today"` のみ当日の日付自動生成とし、ユーザーが `"custom"` と書いた場合はそのまま文字列として印字される自然な挙動に統一。
- **フォント自動選択のあいまい判定クリーンアップ**:
  - `resolve_handwriting_font` の不要な `startswith("Auto")` をクリーンアップし、`Auto` 表記に厳密統一。

### Optimized (パフォーマンスと堅牢性の向上)
- **フォント cmap テーブル解析の高速化**:
  - `_get_font_supported_chars` に `@functools.lru_cache(maxsize=32)` を適用。フォントファイルのバイナリパース（cmap format 4 / 12）を初回のみに抑え、テキスト幅計測・自動縮小・混植フォールバックを大幅に高速化。
- **単体テストスイートの厳格化**:
  - `tests/test_instant_frame.py` から旧エイリアス依存テストを削除し、正式キー直接解決および自由文字列 `"custom"` の挙動検証へ移行（全37件パス）。

## [0.11.0] - 2026-11-07
### Changed
- **`ink_color` のデフォルトを `"Marker Black (油性マッキー黒)"` に刷新**:
  - インスタント写真（印画紙表面の樹脂ラミネート層）の物理特性を考慮し、ボールペンによる滑りや紙傷つきの違和感を解消。現実世界でチェキやポラロイドに書く際の圧倒的デファクトスタンダードである「油性サインペン（マッキー）」をデフォルトに設定。

### Added
- **アイドル販売チェキ・デコカルチャー対応の新インクパレット（4系統・全14色）**:
  - **定番・油性マーカー (Marker / マッキー系)**:
    - `Marker Black (油性マッキー黒)` ★新デフォルト: わずかに青紫・アンバーを帯びた油性染料漆黒。フェルト芯の微小滲み（Bleed）とインク溜まり。
    - `Marker Red (油性マッキー赤)`: 鮮烈な油性レッド。
    - `Marker Blue (油性マッキー青)`: クッキリした油性ブルーサインペン。
  - **アイドル・デコカラー (Posca / 不透明水性顔料系)**:
    - アイドル・コンカフェのサインチェキやデコ落書きで愛されるポスカ極細・細字の質感をエミュレート。高隠蔽・マット均一な発色。
    - `Posca Pink (アイドルピンク)`: 王道アイドルチェキ！高発色ネオンピンク・ハートマークの定番。
    - `Posca Yellow (ビビッドイエロー)`: 星やハイライト落書きに最適な鮮烈カナリアイエロー。
    - `Posca Sky Blue (パステルスカイ)`: 清涼感あふれるシアン水色。推し色（青・水色担当）。
    - `Posca Lime (パステルグリーン)`: 爽やかなミント黄緑。推し色（緑担当）。
    - `Posca Violet (ラベンダーパープル)`: 華やかで小悪魔なラベンダー紫。推し色（紫担当）。
    - `Posca Orange (ビビッドオレンジ)`: 元気なビタミンカラー。推し色（橙担当）。
    - `Posca White (不透明ホワイト)`: **重要デコペン**。黒枠（Matte Black）や暗い写真窓の上に重ね描きできる不透明ピュアホワイト。
  - **キラキラ・金属粉 (Metallic / スペキュララメ系)**:
    - `Glitter Gold (ゴールドラメ)`: 生誕記念・限定チェキ用の金粉スペキュラ反射ノイズ。
    - `Metallic Silver (シルバーラメ)`: 黒枠やダーク写真に映える銀粉スペキュラ反射ノイズ。
  - **クラシック・記録 (Ballpoint / Stamp系)**:
    - `Ballpoint Blue (青ボールペン)`: 金属ボールペン特有の筆圧かすれ（高周波スクラッチ）。昭和〜平成の手帳メモ風。
    - `Stamp Navy (記録スタンプ紺)`: ゴム印・万年筆特有のインク抜けと掠れ。アーカイブ記録風。
- **イエロー・グリーン・オレンジの視認性向上・白飛び防止チューニング**:
  - 白地用紙（Pure White / Warm Ivory）での可読性を大幅に改善。イエローはコシのある濃厚カナリアイエロー（コントラスト比 1.28:1 → 2.0:1）、ライムは鮮明な輪郭を持つ引き締まったグリーン（1.78:1 → 3.1:1）、オレンジはパキッと締まる高発色ビタミンカラー（2.51:1 → 3.4:1）に再設計。
- **未収録文字・Unicode絵文字に対する未定義文字（豆腐）防止セーフガード**:
  - 主フォントにも全水準フォールバックフォントにも収録されていない文字（Unicode絵文字など）が入力された際に、FreeTypeによる不格好な未定義グリフ（四角い「豆腐」□）の描画を防ぎ安全にスキップするガードを `_measure_text_width` および `_render_handwritten_text_layer` に実装。
- **旧インクキー後方互換解決レイヤー (`resolve_ink_key`, `get_ink_color_rgb`, `get_ink_physics`)**:
  - 既存の保存済みワークフローや旧キー名（`Marker Black`, `Ballpoint Blue`, `Sharpie Red`, `Posca Pink`, `Metallic Silver`, `Stamp Navy`）が渡された場合でも、正規名称へ自動解決しエラーなく描画。
- **全14色レンダリング検証テスト＆テストアセット**:
  - `tests/test_instant_frame.py` にエイリアス解決テストを追加（全36件パス）。
  - 昭和王子スキャン写真集を用いた全14色検証コンタクトシート・アゴ部分クローズアップ画像を生成。

## [0.10.0] - 2026-11-06
### Removed (後方互換レイヤーの完全断捨離)
- **旧スタイルプリセット (`style_preset`) の完全廃止**:
  - `nodes.py`, `instant_config.py`, `instant_frame.py`, `web/js/instant_film_frame.js` から `STYLE_PRESETS` および `style_preset` 入力スロットを完全削除。構図ファースト（Portrait / Square / Landscape）の明快な階層に一本化。
- **旧フレームアスペクト (`frame_aspect`) の完全廃止**:
  - `FRAME_ASPECTS` および `frame_aspect` 入力スロットを削除（`frame_format` と `fit_mode` に集約）。
- **旧エイリアス・互換シンボルの完全削除**:
  - `FRAME_SPECS` から旧エイリアス5件 (`Mini Vertical (3:4)`, `Square (1:1)`, `Wide (4:3)`, `Keep Original`, `Keep Aspect (Original)`) を削除。
  - `DEFAULT_FORMAT_TONES` から旧構図名エイリアスを削除。
  - `STYLE_DEFAULT_FONTS`, `HANDWRITING_FONTS`, `FONT_NORM_FACTORS` から旧スタイル名エイリアス（6件）および統合元フォント名（`内海フォント`, `Yuji Boku`, `Yuji Mai`）を削除。
  - コアエンジン内の未使役互換関数 `_get_font()` を削除。
  - `nodes.py` の `apply_frame` から未知の互換キーワード引数（`**kwargs`）を削除し、厳密な引数検証を実現。

### Changed & Optimized (設定・アーキテクチャ最適化)
- **印画紙用紙カラーの Smart Default 化**:
  - `paper_tone` に `Auto (構図連動)` を新設し、ノードのデフォルト値に設定。構図選択（Square選択時にWarm Ivory、Portrait/Landscape選択時にPure White）と用紙カラーが美しく自動連動。
- **フォント選択ウィジェットの「Auto」表記統一**:
  - `font_choice` の各スタイル推奨表記をシンプルな `"Auto"` 1つに統一。
- **JS・Python 間のフォント定義二重管理を解消**:
  - `nodes.py` の `font_choice` ウィジェットオプション経由で `STYLE_FONT_GROUPS` をフロントエンドへ連携。
  - `web/js/instant_film_frame.js` から約160行の重複ハードコード（旧プリセット・スタイル辞書・旧スタイルマップ）を全廃し、78行に劇的スリム化。
- **日付パーサー (`date_string`) の仕様明確化**:
  - `today`（当日動的取得）、`random`（過去日付ランダム）、`custom`（自由記述文字列または当日日付）の3パターンとして整理。
- **データクラス (`InstantFrameConfig`) の具象デフォルト値化**:
  - `Optional[str] = None` の多層フォールバックを整理し、明快なデフォルト値を持つ堅牢な構造へ刷新。
- **補助スクリプトの同期**:
  - `generate_font_showcase.py`: 実在する同梱フォント20書体に同期。
  - `download_handwriting_fonts.py`: Google Fonts 収録分を含めた全20フォントの自動取得に対応。
- **テストスイートの刷新**:
  - 旧互換引数テストを新世代API検証（`test_frame_format_selection`, `test_keep_aspect_fit_mode`, `test_all_film_tones_render_successfully` 等）へ更新し、全35テスト通過。

## [0.9.4] - 2026-11-06
### Changed
- **`date_string` のデフォルト値を `"today"` に変更**:
  - `InstantFrameConfig.date_string` および ComfyUI ノード (`nodes.py`) の `date_string` 初期値を固定日付 (`"'98 12 24"`) から動的当日日付 (`"today"`) に変更。
  - 公式ワークフロー JSON (`instant_film_frame_workflow.json`) およびドキュメント（`README.md`, `README_ja.md`）の仕様テーブルを同期更新。
  - デフォルト値の単体テストを拡充。

## [0.9.3] - 2026-11-06
### Added
- **手書き文字の「揺らぎ（Human Wobble）」物理モデル ＆ 0〜100 スライダー (`handwriting_wobble`)**:
  - **二大階層モデルの導入**:
    - **レイヤーA（配置アンカーの目分量揺らぎ）**: 人間が目分量で書き始めたときの自然な重心偏り（左右・上下スラックに応じた $\pm 28\% \times w$ のズレ）。2段書き（`Left Stacked`）時の1行目・2行目独立インデント不揃い効果を実装。カード外枠やキャプション・日付同士の衝突を防ぐ Safe Box クランプ機構を完備。
    - **レイヤーB（手首ピボット曲線・独立行傾斜）**: 手首の回転運動をモデル化した緩やかなアーク放物線＋半周期うねり曲線（Wrist Arc）を導入し、文字の回転角がカーブの接線に自然に追従。キャプションと日付が独立した角度（最大 $\pm 2.8^\circ \times w$）で傾き、長文時は余白高さに応じた最大角度に安全クリップ。
  - **完全デジタライズ（`wobble = 0`）保証**: `0` では位置ズレ・傾き・うねり・1文字ジッターがすべて厳密に `0` となり、1pxの狂いもない幾何学的整列（デジタルスタンプ・活字ライク）を再現可能。
  - **デフォルト値 `50`（リアル手書き）**: 日常の手書きの呼吸感を自然に表現。`100` ではエモーショナルな走り書き・チェキ落書きを再現。
  - ComfyUI ノードウィジェット、設定データクラス、プリセット連携、ワークフロー JSON を同期更新。
- **単体テストスイート拡充**:
  - `wobble=0` と `wobble=100` の差分検証、全4レイアウトモード描画検証、長文安全境界テストを追加（全38テスト通過）。

## [0.9.2] - 2026-11-06
### Changed & Optimized
- **描画エンジン (`instant_frame.py`) の大幅高速化・省メモリ最適化**:
  - **微細エンボス生成の最適化**: 5レイヤー個別の `_norm_std` を廃止して合算後一括正規化し、`np.gradient` のフルサイズ2枚中間配列アロケーションを境界スライス差分計算に置換（103ms → 80ms）。
  - **印画紙幾何学シェーディングの 1D LUT 化**: `win_bevel_shade` の全画面距離指数計算を1次元ルックアップテーブルで事前計算（16.8ms → 6.3ms）。
  - **微細繊維・チリ描画のグレースケールマスク化**: 単色繊維・ダスト描画を 4チャンネル RGBA ではなく 1チャンネル `"L"` マスクで描画・ブラー処理することで、メモリと変換負荷を 1/3 に削減（35.9ms → 11.5ms）。
  - **現像エミュレーションのインプレース＆2Dマスク統合**: コントラスト・黒浮き・ハイライトティント計算をインプレース走査で最適化（46.2ms → 27.7ms）。周辺減光とローラー展開ムラの 2D マスク事前乗算により 3D 配列への乗算回数を半減（16.5ms → 12.0ms）。
  - **窓枠落ち影の 1D プロファイル直積化**: 窓全体の 2D ガウスブラーを廃止し、X/Y 境界プロファイルのガウス平滑化後の外積直積計算に置き換え、全画面ブラーと PIL 変換を大幅削減（8.3ms → 0.7ms）。
  - **内窓角丸マスクの四隅パッチ化**: 画面全体の PIL 描画を廃止し、四隅コーナーパッチ配置で高速生成。
  - **空テキスト高速パス ＆ アゴ領域（Chin）局所 PIL 変換**: キャプションおよび日付が未指定の場合に PIL 往復を完全スキップ。テキスト描画時も全画面ではなくアゴ領域スライスのみを PIL 変換して合成することで不要な全画面コピーを根絶。
  - **ベンチマーク結果**: 1024×768 において、標準印画紙（`paper_texture=50`）で **約23%高速化（612ms → 470ms）**、極限ヴィンテージ（`paper_texture=100`）で **約1.87倍高速化（1034ms → 554ms、ほぼ半減）**、空テキストで **455ms** を達成。
- **設定・フロントエンド・ドキュメントの整合性修正（Single Source of Truth 化）**:
  - `instant_config.py`: フォント表示名・ファイル名の双方向から正規化係数を解決できる `get_font_norm_factor` を新設。混植フォールバック時（`_render_handwritten_text_layer`）および幅計測時（`_measure_text_width`）のフォールバックサイズ計算の不一致を完全解消。
  - `STYLE_DEFAULT_FONTS`: 旧スタイル名互換エントリの値を正規フォント表示名に統一。
  - `web/js/instant_film_frame.js`: `Midnight Dark Frame (Noir)` の推奨フォント指定を `しねきゃぷしょん` に同期。
  - `workflows/instant_film_frame_workflow.json`: `widgets_values` に `font_choice`（`"Auto (推奨)"`）を追加し、ノード層ウィジェット定義と完全に一致。
  - `README.md` / `README_ja.md`: 最新20書体ラインナップに同期。
  - `__init__.py` / `pyproject.toml`: バージョンを `0.9.2` に更新。
- **ワークスペース・アセットの劇的スリム化（約 145 MB 削減）**:
  - `assets/`: Git管理外の途中比較生成物ディレクトリ（5種: `font_comparisons/`, `investigation/`, `investigation_v2/`, `demo_smart_default/`, `showcase_fonts/`, `verify_comp/`）および未参照の旧検証画像（13枚）を安全にクリーンアップし、**148.31 MB (155ファイル) → 3.09 MB (2ファイル)** に軽量化。
  - `scripts/`: フォント取得を `download_handwriting_fonts.py` に一本化し、役目を終えた個別比較・初期プロトタイプスクリプト20本を整理。コアスクリプト4本（`benchmark_render.py`, `demo_smart_default.py`, `download_handwriting_fonts.py`, `generate_font_showcase.py`）に集約。
- **単体テストスイート拡充**:
  - 正規化係数逆引きテスト、空キャプション高速パステスト、混植幅計測テストを追加（全35テスト通過）。

## [0.9.1] - 2026-11-06
### Changed
- **Traveler Marker スタイルプリセットの Auto（推奨）フォント更新**:
  - `Traveler Marker (太マーカー・油性マジック)` の Auto 推奨フォントを、無造作な日常太字・手書きの味と可読性を両立する **`適当ポエム Bold (サインペン)`** に変更。
  - `STYLE_FONT_GROUPS` の Traveler Marker 候補群に `適当ポエム Bold (サインペン)` を追加。既存フォントはすべて同梱維持。
- **Heisei Pop のスリム化 ＆ 瀬戸フォントの Auto 昇格**:
  - 直接対決比較に基づき、筆致の近かった `内海フォント`（25.2 MB）を同梱から安全に削除（約12.1 MB の大幅軽量化）。
  - `Heisei Pop (チェキ・ポスカ丸文字)` の Auto 推奨フォントを **`瀬戸フォント (親しみ丸文字)`** に昇格。
  - 後方互換性維持のため、旧設定で `内海フォント` が指定されていた場合は `瀬戸フォント` へ自動エイリアスリダイレクトする安全設計を適用。
- **Archivist Note のスリム化 ＆ 佑字3兄弟の整理（シナリオA採用）**:
  - 直接対決比較に基づき、端正な万年筆硬筆筆致で圧倒的完成度を誇る **`Yuji Syuku (佑字 肅)`** を Auto 推奨および代表書体として維持。
  - 重複感のあった `Yuji Boku (佑字 朴)`（8.5 MB）および `Yuji Mai (佑字 舞)`（8.5 MB）の2書体を同梱から安全に削除（**約 17.0 MB の大幅軽量化**）。
  - 後方互換性維持のため、旧設定で Boku / Mai が指定されていた場合は自動的に Syuku で描画されるエイリアス安全リダイレクトを設定。
- **Cinema Monologue の再編と「しねきゃぷしょん」Auto 採用 ＆ Pinyon Script 導入**:
  - `Yomogi (繊細独白)` をボールペン掠れとの相性が抜群な `Diary Pen` へ移行。
  - Heisei Pop と重複していた `FZコロタ (カフェ細字)` を Cinema Monologue の選択肢から除外整理。
  - 映画のワンシーン・字幕の金字塔である **`しねきゃぷしょん`**（1.59 MB）を正式導入し、Cinema Monologue の **Auto（推奨フォント）** に選定。
  - 格調高い本格英字カリグラフィー **`Pinyon Script`**（0.14 MB）を新規導入（重いしっぽり明朝は見送り）。
  - ComfyUI フロントエンド JS拡張（`instant_film_frame.js`）および単体テストスイートを同期更新（32テスト全通過）。
- **スタイルプリセット自体の表示順序を直感的なユーザー思考フローに再編**:
  - 1: `Diary Pen`（日常メモ・大人の走り書き）
  - 2: `Heisei Pop`（チェキ・ポスカ丸文字）
  - 3: `Traveler Marker`（太マーカー・油性マジック）
  - 4: `Archivist Note`（万年筆・記録・古文書）
  - 5: `Cinema Monologue`（繊細独白・英字スクリプト）
  - 6: `All Fonts`（全書体から選択）
  - デフォルト値（`Diary Pen`）とドロップダウン最上段の並びが完全に一致し、日常からエモーショナルへと流れる直感的な操作感を実現。

## [0.9.0] - 2026-11-06
### Added
- **日本語手書きフォント全21書体の正式収録 ＆ 2階層スマートセレクターUI**:
  - **新旧手書き直接対決ラインナップ**: 油性マジック筆致の `Yusei Magic`、約16,100字（全JIS水準）網羅の `適当ポエム`（Regular / Bold）、リアル手書き丸文字の `内海フォント` / `瀬戸フォント`、クラシック万年筆の `Yuji Syuku`（佑字 肅）/ `Yuji Boku` / `Yuji Mai`、カフェ細字の `FZコロタ`、筆ペンの `なにフォント`、横太マーカーの `851マカポップ`、殴り書きメモの `851手書き雑`、脱力サインペンの `無心` など全21書体を正式収録。
  - **2階層スマートセレクター（`handwriting_style` ⇄ `font_choice`）**:
    - 第1階層（`handwriting_style`）で5大スタイル枠（`Traveler Marker`, `Diary Pen`, `Heisei Pop`, `Archivist Note`, `Cinema Monologue`）を選ぶと、ComfyUIフロントエンドJS拡張により第2階層（`font_choice`）の選択肢がその世界観に適したフォント群にリアルタイムで自動連動・絞り込み。
    - `Auto (推奨: ...)` を標準選択肢とし、スタイル枠を変えるだけで最もおすすめの看板フォント（Travelerなら Yusei Magic、Diaryなら 適当ポエム）が自動適用。
    - `All Fonts (全書体から選択)` を選択することで、全書体からのフラット直接指定も完全サポート。
- **欧和混植 ＆ 自動フォールバックパイプライン**:
  - **高速cmapバイナリパーサー**: 外部依存なし（標準ライブラリ `struct`）で各TTF/OTFの収録文字テーブルを解析し、コードポイント単位でのグリフ有無を O(1) で判定。
  - **豆腐（□）完全撲滅**: `Slackside One`（英数かな特化）など漢字非収録フォントに漢字キャプションが渡された場合でも、約16,100字網羅の `適当ポエム` へ文字単位で自動フォールバックしてシームレスに混植描画。
  - **フォント間サイズ整合**: 混植時も各フォントの `FONT_NORM_FACTORS`（視覚正規化係数）を考慮してフォントサイズを動的にスケーリングし、文字の高さを自然に整合。
- **単体テストスイートの拡充**:
  - スタイル枠 ＆ フォント選択の解決テスト、全21書体の描画テスト、欧和混植フォールバックテスト、ノード層インプット連携テストを追加（計32テスト全通過）。

## [0.8.1] - 2026-11-06
### Changed
- **コア描画エンジン (`instant_frame.py`) の高速化・省メモリ最適化**:
  - **外枠角丸マスクの四隅パッチ化**: 全画面（最大700万画素超）の2倍スーパサンプリング描画を廃止し、四隅コーナー（約20×20px）のみを対称パッチで高速生成して配置（26.8ms → 1.4ms、約18倍高速化、ピクセル差分完全一致 0.0）。
  - **外周距離の1D LUT化**: `outer_bevel` / `heat_seal_line` / `edge_prox` / `edge_wear` の指数関数計算を1次元ルックアップテーブルで事前計算（26.2ms → 9.2ms）。
  - **うねり波の三角関数加法定理による1D分離**: 2D配列全体での `np.sin` / `np.cos` 計算を1D直交ベクトルの積和演算に置き換え、float32丸め誤差レベルで等価に高速化。
  - **モノクロ陰影項の2D事前合算**: 立体構造、反り、シボ、微細凹凸の各変調を2次元上で1枚の `luma_mod` に合成してから1回で3D加算することで、大量の中間3D配列アロケーションとメモリ帯域消費を大幅削減（68.1ms → 27.3ms）。
  - **彩度補間ループのベクトル化**: チャンネルごとの for ループを排除し、一括ベクトル演算で処理。
  - **フォント読み込みのメモリキャッシュ化**: `_get_font` に `@functools.lru_cache(maxsize=64)` を適用し、同一フォント・サイズのディスク再読み込みを根絶。
- **コード品質・型アノテーション・保守性の改善**:
  - `instant_frame.py`: `render_instant_film_frame` の戻り値型アノテーションを実態（4要素タプル）に合わせて `Tuple[np.ndarray, np.ndarray, np.ndarray, str]` に修正。
  - `nodes.py`: バッチ処理ループ内の全フィールド手動コピーを `dataclasses.replace` による安全かつシンプルな複製にリファクタリング。
  - `web/js/instant_film_frame.js`: 未使用変数・設定を整理し、プリセット更新時のイベントループ防止ガードを追加。
- **`scripts/` 内の検証・比較スクリプト群の整理・修復**:
  - `compare_framing_modes.py` / `compare_framing_modes_landscape.py`: 未定義関数呼び出しやアンパック要素数不整合を解消し、現行の `Crop to Window` / `Auto Aspect` / `Keep Aspect` 3大適合モードを比較検証できる堅牢なスクリプトとして修復。
  - `demo_smart_default.py`: 存在しないフォント・インク色名を正規定数に更新し、外部依存パスを整理。
  - `prototype_paper_texture.py` / `prototype_extreme_aging.py` / `prototype_smooth_texture.py`: 開発途中の旧コピペコード（約1,680行）を解消し、本番エンジンを直接呼び出す軽量検証スクリプトへリファクタリング。
  - 各スクリプトにテスト用合成グラデーション画像の安全フォールバックを実装し、外部実画像が存在しない環境でも単体実行可能に整備。
- **配布パッケージ設定の適正化**:
  - `.comfyignore`: `assets/` ディレクトリ全体および `CHANGELOG.md` を追加し、ComfyUIノード配布時のパッケージサイズを大幅に軽量化。

## [0.8.0] - 2026-11-06
### Added
- **スマート被写体オートフレーミング（SAMマスク連動 ＆ 将来のAIエージェント共通設計）**:
  - ComfyUI の SAM (Segment Anything) や Face/Person Detector 等からのマスク出力を接続できる **`subject_mask` (`MASK`, optional)** スロットを新設。
  - **自動優先ディスパッチ**: マスクが接続されていれば、ユーザーが `crop_position`（デフォルト: `Center`）を意識して変更しなくても、自動的にマスクの重心とバウンディングボックスを検知してフレーミングを最適化。
  - **カメラマン構図ロジック**: 被写体を単に写真のド真ん中に置くのではなく、ポートレート・スナップ写真で最も心地よい「上から約42%（三分割法の黄金位置）」に重心を自動配置。
  - **ヘッドルーム（頭上余白）保護 ＆ 見切れ防止ガード**: 被写体の上端が窓枠で不自然に切れないよう、最低 6% の頭上余白（ヘッドルーム）を幾何学的に保証。
  - **単体 `Auto (Smart Subject)` モード**: 外部マスク未接続時でも、NumPy完結の高速顕著性（エッジエネルギー＋コントラスト＋中央優遇ガウス重み）により主要被写体を自動推定。
  - **将来のAIエージェント（CLI）連携**: コアエンジン（`instant_frame.py`）レベルで `subject_bbox` / `focus_point` の直接指定に対応し、将来の VLM（マルチモーダルLLM）連携と 100% 共通の幾何学ロジックを共有。
  - **単体テストスイートの拡充**: マスク追従テスト、エージェント用座標指定テスト、空マスク安全フォールバックテスト、ノード層マスク連携テストを追加（計28テスト全通過）。

## [0.7.0] - 2026-11-05
### Added
- **印画紙質感エンジンの再設計（案B: マテリアル物理質感とエイジング劣化の二重分離）**:
  - 実物のポラロイド・チェキ（instax mini）が持つ「滑らかなプラスチック/コートカード質感（サテン微光沢・ダイカット落ち影・アゴの薬液ポッド立体構造）」と「数十年のヴィンテージ経年劣化（黄ばみ酸化・カビ斑点・薬液染み・繊維くず）」を二重分離したカーブ設計を導入。
  - **マテリアル物理カーブ (`struct_curve = eff_s ** 0.85`)**: 0〜50 の範囲でも滑らかに立ち上がり、清潔な白枠の明るさを損なうことなく上品な厚みとサテン反射を表現。
  - **エイジング遅延カーブ (`aging_curve`)**: `eff_s <= 0.40` では完全ゼロに抑え、0.40 を超えて初めて非線形で立ち上がる設計を採用。初期〜中域での不自然な黄ばみやカビ斑点を根絶。
  - **白枠の純度維持（グレー化防止）**: 初期〜中域における明度低下を従来の 6〜8% から 0.5% 未満（明度低下わずか 1.3/255）へと劇的に改善。
  - **繊維くず（Fibers）の抑制**: 画用紙・和紙に見える元凶だった過剰なパルプ毛羽立ちを初期〜中域で排除し、ヴィンテージ領域でも本数を 1/8 に厳選。
  - **新デフォルト値の採択 (`paper_texture = 50`)**: 「滑らかで清潔な本物の印画紙カード感」と「ダイカット・サテン反射の美しい立体感」が最も理想的に調和する `paper_texture = 50` を新標準デフォルトに設定。

### Changed
- `nodes.py`: `paper_texture` のデフォルト値を `70` から `50` に更新。
- `instant_config.py`: `InstantFrameConfig.paper_texture` のデフォルト値を `70` から `50` に更新。
- `SPEC.md`, `README.md`, `README_ja.md`, 公式ワークフロー JSON を最新仕様に更新。
- 単体テストスイートに新質感エンジンのカーブ分離とデフォルト値の検証テスト（`test_smooth_paper_texture_default_and_curve`, `test_node_input_types_defaults`）を追加（計23テスト）。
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
