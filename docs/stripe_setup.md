# Stripe設定・テスト詳細ガイド

このガイドでは、Nuance MapにStripe決済機能を統合するための詳細手順を説明します。

## 1. Stripeダッシュボードでの設定

1.  **アカウント作成・ログイン**: [Stripe Dashboard](https://dashboard.stripe.com/) にアクセスします。
2.  **APIキーの取得**:
    *   Stripeダッシュボードにログインします。
    *   画面上部のナビゲーションバー（または左サイドバー）にある **「開発者 (Developers)」** タブをクリックします。
    *   サブメニューの **「APIキー (API keys)」** を選択します。
        *   *見つからない場合*: 右上の検索バーに「APIキー」と入力して検索してください。
    *   **「テスト環境」** のトグルスイッチがオン（オレンジ色）になっていることを確認します（開発中はテスト環境を使用します）。
    *   **公開可能キー (Publishable key)** (`pk_test_...`) は既に表示されています。
    *   **シークレットキー (Secret key)** は **「テストキーを表示 (Reveal test key)」** ボタンをクリックして表示させ、コピーします。
    *   `.env` ファイルを開き、`STRIPE_SECRET_KEY` にシークレットキーを貼り付けます。
    ```env
    STRIPE_SECRET_KEY=sk_test_...
    ```

3.  **商品の作成**:
    *   「商品 (Products)」→「商品を追加 (Add product)」をクリックします。
    *   名前: "Pro Plan" など
    *   価格情報:
        *   価格: 任意の金額 (例: 500円)
        *   請求期間: 「月次 (Monthly)」
    *   保存後、**価格ID (Price ID)** (`price_...`) をコピーします。

4.  **フロントエンドの更新**:
    *   `src/frontend/main.js` を開き、以下の行を探して、コピーした価格IDに書き換えます。
    ```javascript
    // 書き換え前
    const TEST_PRICE_ID = "price_H5ggYJDqQeaCw9"; 
    
    // 書き換え後 (例)
    const TEST_PRICE_ID = "price_1Pk..."; // あなたのPrice ID
    ```

## 2. ローカルでのWebhookテスト準備

ユーザーが支払いを完了したときに、バックエンドがそれ検知してデータベース (`is_pro = true`) を更新するには、Webhookが必要です。ローカル環境では **Stripe CLI** を使用します。

1.  **Stripe CLIのインストール**:
    *   **Windows (Winget)**: PowerShellで実行
        ```powershell
        winget install Stripe.StripeCLI
        ```
    *   または [公式サイト](https://docs.stripe.com/stripe-cli) からダウンロードしてPATHを通します。

2.  **ログイン**:
    ```powershell
    stripe login
    ```
    ブラウザが開くので承認します。

3.  **Webhookの転送設定**:
    ローカルのサーバー (ポート8001) にイベントを転送します。
    ```powershell
    stripe listen --forward-to localhost:8001/webhook
    ```

4.  **Webhook Secretの取得**:
    `stripe listen` コマンドを実行すると、以下のように出力されます。
    ```text
    > Ready! Your webhook signing secret is whsec_...
    ```
    この `whsec_...` で始まるキーをコピーします。

5.  **環境変数の更新**:
    `.env` ファイルの `STRIPE_WEBHOOK_SECRET` に貼り付けます。
    ```env
    STRIPE_WEBHOOK_SECRET=whsec_...
    ```
    **注意**: `.env` を変更した後は、バックエンドサーバーを再起動する必要があります。

## 3. 動作確認テスト

全ての設定が完了したら、実際に動作を確認します。

1.  **サーバーの起動**:
    *   バックエンド: `python -m uvicorn src.backend.main:app --reload --port 8001`
    *   フロントエンド: `npm run dev`
    *   Stripe Listener: `stripe listen --forward-to localhost:8001/webhook` (別ターミナルで実行中)

2.  **テスト実行**:
    *   ブラウザで `http://localhost:5173` を開きます。
    *   ログインします。
    *   「Upgrade to Pro」ボタンをクリックします。
    *   Stripeの決済画面（テストモード）に遷移します。
    *   テスト用カード番号（例: `4242 4242 4242 4242`）を入力して支払います。

3.  **確認**:
    *   成功すると元の画面に戻ります。
    *   `stripe listen` のターミナルに `200 OK` が表示されていることを確認します。
    *   Supabaseの `profiles` テーブルを確認し、対象ユーザーの `is_pro` が `TRUE` になっていれば成功です！
