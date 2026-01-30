# NQIS MVP 実装計画

## 目標記述
ニュースを収集し、（単なる要約ではなく）哲学的なフレーミングで分析し、厳格なMarkdown形式で「日刊ドラフトパック」を自動生成する「News-to-Question Intelligence System (NQIS)」MVPを構築します。システムは禁止コンテンツを除外し、ユーザーフィードバックを可能にする必要があります。

## ユーザーレビュー必須事項
- **設定**: `config/config.yaml` 内のソースリストとカテゴリ定義。
- **テンプレート**: 「日刊ドラフトパック」のプロンプト構造の確認。
- **スコアリング**: 「問いの豊かさ（Problem-Fertility）」要因の重み付け確認。

## 変更内容

### 設定 (Configuration)
#### [MODIFY] [config.py / settings.yaml]
- `SOURCES` (RSSフィード) の定義。
- `CATEGORIES` (政治、経済、技術など) の定義。
- `SCORING_CRITERIA` (採点基準) の重み定義。

### コアモジュール
#### [MODIFY] [src/nqis/feed_manager.py]
- 定義されたソースからの収集とデータの正規化（タイトル、本文、日付、ソース、URL）。
- SQLiteへの永続化。

#### [MODIFY] [src/nqis/deduplicator.py]
- トピック重複を避けるための類似性チェック実装。

#### [MODIFY] [src/nqis/scoring.py]
- 「問いの豊かさスコア (Problem-Fertility Score)」(0-100) の実装。
- 軸：価値の衝突、制度的含意、権力の非対称性、不確実性、日常との接続、言説汚染リスク（減点）。

#### [MODIFY] [src/nqis/generator.py]
- LLMプロンプトを更新し、「日刊ドラフトパック」フォーマット(A-I)を厳守させる。
- **重要**: 「捏造禁止」「偽の引用禁止」「ゴシップ禁止」の強制。

#### [MODIFY] [src/nqis/safety.py]
- 「最重要ルール」に違反するポストを却下する品質ゲートの実装。

#### [NEW] [src/nqis/exporter.py]
- `output/YYYY-MM-DD/draft.md`, `meta.json`, `candidates.json` へのエクスポート。

#### [NEW] [src/nqis/feedback.py]
- ユーザーフィードバック（タグ）の保存と重み調整（将来用）。

#### [MODIFY] [src/nqis/main.py]
- 手動実行とダッシュボードロジックのためのCLIコマンド。

### データベース
#### [NEW] [src/nqis/db.py]
- `articles`, `drafts`, `feedback` テーブルを持つSQLiteセットアップ。

## 検証計画
### 自動テスト
- `pytest tests/test_ingest.py`: 収集と正規化の検証。
- `pytest tests/test_scoring.py`: スコアリングロジックの範囲検証。
- `pytest tests/test_generator.py`: 出力フォーマットの準拠確認（セクションA-IのRegexチェック）。

### 手動検証
- `python -m src.nqis.main run-daily` を実行し `output/YYYY-MM-DD/` フォルダを確認。
- `draft.md` の内容品質を検証。
