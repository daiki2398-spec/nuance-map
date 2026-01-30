# Nuance Map デプロイガイド

Nuance Mapを本番環境（インターネット上で誰でも使える状態）に公開する手順です。

## 1. Gitの準備 (必須)

デプロイにはソースコードをGitHubにアップロードする必要があります。
現在、お使いの環境で `git` コマンドが使えないようです。

1.  **Gitのインストール**:
    *   [Git for Windows](https://git-scm.com/download/win) からダウンロードしてインストールしてください。
    *   または PowerShell で: `winget install Git.Git`
2.  **インストールの確認**:
    *   ターミナル（VS Code）を再起動し、`git --version` と入力してバージョンが表示されればOKです。

## 2. GitHubへのプッシュ

1.  **リポジトリの作成**:
    *   [GitHub](https://github.com/new) で新しいリポジトリ（例: `nuance-map`）を作成します。
2.  **コードのアップロード**:
    *   VS Codeのターミナルで以下を実行します：
    ```bash
    git init
    git add .
    git commit -m "First commit"
    git branch -M main
    git remote add origin https://github.com/<あなたのユーザー名>/nuance-map.git
    git push -u origin main
    ```

## 3. バックエンドのデプロイ (Render)

1.  [Render Dashboard](https://dashboard.render.com/) にアクセスし、「New +」→「Web Service」を選択。
2.  「Build and deploy from a Git repository」を選択し、先ほどのリポジトリを接続。
3.  **設定**:
    *   **Name**: `nuance-map-backend`
    *   **Root Directory**: `.` (空欄でOK)
    *   **Runtime**: `Python 3`
    *   **Build Command**: `pip install -r requirements.txt`
    *   **Start Command**: `uvicorn src.backend.main:app --host 0.0.0.0 --port 10000`
4.  **環境変数 (Environment Variables)**:
    *   `.env` の内容をすべて設定します。
    *   `SUPABASE_URL`, `SUPABASE_KEY`
    *   `GOOGLE_API_KEY`, `PINECONE_API_KEY`
    *   `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`
    *   `FRONTEND_URL`: 後でVercelのURLが決まったら設定します（一旦 `http://localhost` 等でも可）

## 4. フロントエンドのデプロイ (Vercel)

1.  [Vercel Dashboard](https://vercel.com/dashboard) にアクセスし、「Add New...」→「Project」を選択。
2.  GitHubリポジトリをインポート。
3.  **設定**:
    *   **Framework Preset**: `Vite`
    *   **Root Directory**: `src/frontend` (ここ重要！「Edit」を押して選択)
4.  **環境変数**:
    *   `VITE_SUPABASE_URL`: (Renderと同じ設定)
    *   `VITE_SUPABASE_KEY`: (Renderと同じ設定)
    *   `VITE_API_URL`: RenderでデプロイしたバックエンドのURL（例: `https://nuance-map-backend.onrender.com/search`）
        *   **注意**: `/search` まで含めるか確認してください。コードでは `API_URL` を直接fetchしているので、`/search` が必要です。

## 完了後のチェック
*   VercelのURLを開き、検索ができるか確認。
*   ログインができるか確認。
*   Stripe支払いが機能するか確認（本番用のWebhook設定が別途必要になります）。
