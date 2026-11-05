# Changelog

All notable changes to `InstantFilmFrame` will be documented in this file.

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
