# NQIS MVP 実装完了報告 (Walkthrough)

## 概要
**News-to-Question Intelligence System (NQIS)** MVPの実装が完了しました。本システムは、日々のニュースを収集し、哲学的な「問いの豊かさ（Problem-Fertility）」に基づいて分析し、厳格なガイドラインに沿った「日刊ドラフトパック」を生成します。

## 実装されたコンポーネント
1.  **Collector**: 設定されたRSSフィード（Reuters, BBC等）から記事を取得し、SQLite (`data/nqis.db`) に保存します。
2.  **Deduplicator**: Google Gemini Embeddings を使用して、トピックの重複を検出し排除します。
3.  **Scorer**: 記事を5つの軸（価値対立、制度的含意など）＋汚染リスク（ペナルティ）で評価・採点します。
4.  **Draft Generator**: `gemini-1.5-flash` を使用して、セクションA〜Iで構成される「日刊ドラフトパック」Markdownを生成します。
5.  **Quality Gate**: 禁止トピック（ゴシップ、偽の引用など）をフィルタリングし、テンプレート構造を検証します。
6.  **Exporter**: 生成されたドラフトを `output/YYYY-MM-DD/draft.md` に、メタデータを `meta.json` に保存します。
7.  **Feedback Store**: CLI経由でユーザーの採用/却下およびタグ付けを記録します。
8.  **Main Interface**: `src/nqis/main.py` がこれら全てのパイプラインを統括します。

## セットアップ要件
> [!IMPORTANT]
> AI機能を有効にするには、**GOOGLE_API_KEY** を環境変数（または `.env` ファイル）に設定する必要があります。

1.  **依存関係のインストール**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **APIキーの設定**:
    ```bash
    export GOOGLE_API_KEY="your-key-here"
    # または .env ファイルを作成して設定
    ```

## 使用方法

### 1. 手動収集 (Manual Collection)
処理を行わずにニュース収集のみを行います（DBテスト用）:
```bash
python src/nqis/main.py collect
```

### 2. 日次自動実行 (Full Daily Automation)
全パイプライン（収集 -> 重複排除 -> 採点 -> 生成 -> エクスポート）を実行します:
```bash
python src/nqis/main.py daily
```
**注意**: APIキーが設定されていない場合、生成フェーズでエラーになります。

### 3. レビューとフィードバック (Dashboard)
システムの統計情報や保留中のアイテムを表示します:
```bash
python src/nqis/main.py dashboard
```
ドラフトに対するフィードバックを記録します:
```bash
python src/nqis/main.py feedback --draft-id 1 --status approved --tags "insightful,good_conflict"
```

## 出力の確認
`output/` ディレクトリ（日付別）に結果が保存されます:
- `output/YYYY-MM-DD/draft.md`: 日刊ドラフト（Markdown）。
- `output/YYYY-MM-DD/meta.json`: 詳細な採点ロジックとメタデータ。
- `output/YYYY-MM-DD/candidates.json`: 上位候補のリスト。

## 今後の拡張予定
- Web UI ダッシュボード (FastAPI/Streamlit) の実装。
- フィードバックタグに基づいた重み付けの自動調整機能。
