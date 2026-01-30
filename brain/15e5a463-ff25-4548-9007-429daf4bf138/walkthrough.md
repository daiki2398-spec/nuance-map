# Google Gemini APIへの移行完了

OpenAI APIからGoogle Gemini APIへの移行が完了しました。
主要な変更点は以下の通りです。

## 変更内容

### 依存関係
- `openai`, `langchain-openai` を削除
- `google-generativeai` を追加 (`gemini-1.5-flash` を使用)
- `.env.example` の `OPENAI_API_KEY` を `GOOGLE_API_KEY` に変更

### 実装の変更
- **共通モジュール**: `src/nqis/llm.py` を作成し、Geminiの設定とLangChain互換のEmbeddingsクラスを集約しました。
- **Scorer**: `analyze_fertility` を `model.generate_content` (JSONモード) を使用するように変更しました。
- **Generator**: `generate_draft` を `model.generate_content` を使用するように変更しました。
- **Safety**: `check_safety` を `model.generate_content` (JSONモード) を使用するように変更しました。
- **Deduplicator**: `deduplicate_articles` をGeminiのEmbeddingsを使用するように変更しました。
- **Knowledge Base**: FAISSのベクトル化に `GeminiEmbeddings` を使用するように変更しました。

## 検証
検証スクリプト `tests/verify_refactor.py` を作成しました。
以下のコマンドで全機能の動作確認が可能です。

```bash
python tests/verify_refactor.py
```

> [!IMPORTANT]
> 実行には `.env` ファイルに `GOOGLE_API_KEY` の設定が必要です。
