# NQIS Web アプリケーション 実装完了報告

## 概要
CLIベースだったNQISに、モダンで美しいWebインターフェースを追加しました。
これにより、黒画面（ターミナル）を使わずに、ブラウザ上で直感的にニュースを選び、哲学的問いを生成できるようになりました。

## 主な機能
1.  **Dashboard**: 「問いになりそうな」ニュース候補をタイル表示。スコアとソースが一目でわかります。
    *   Dark Mode基調の高級感あるデザイン。
2.  **Generate Inquiry**: ワンクリックでAIがニュースを読み込み、仕様書通りの「Daily Draft Pack」を生成します。
3.  **Draft Reader**: 生成されたマークダウンを、没入感のあるリーダー画面でプレビューできます。

## 技術スタック
*   **Backend**: FastAPI (Python) - 高速なAPIサーバー
*   **Frontend**: Vite + React + TailwindCSS - モダンなUI構築
*   **Design**: Interフォント、Deep Slate背景、Goldアクセント

## 使い方
以下の手順でアプリを起動します。

1. **バックエンド起動** (APIサーバー)
```bash
python -m uvicorn nqis.api:app --reload
```

2. **フロントエンド起動** (UI)
別のターミナルを開いて実行:
```bash
cd web
npm run dev
```

3. **ブラウザでアクセス**
`http://localhost:5173` を開くと、NQISのWeb UIが表示されます。
