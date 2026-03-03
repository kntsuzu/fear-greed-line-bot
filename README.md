# 📊 S&P500 Fear & Greed 指数 LINE通知Bot

CNNのFear & Greed Indexを毎朝LINEに通知するBotです。GitHub Actionsで自動実行されます。

## 通知イメージ

```
━━━━━━━━━━━━━━━━━━
😨 Fear & Greed Index
━━━━━━━━━━━━━━━━━━

📅 2026/03/03 (Tue)

スコア: 35.2 / 100
ステータス: 恐怖

[███████░░░░░░░░░░░░░]
 恐怖 ← → 強欲
前日比: 📉 -3.5

━━━━━━━━━━━━━━━━━━
```

---

## 🚀 セットアップ手順

### Step 1: LINE Messaging APIの準備

#### 1-1. LINE Developersに登録

1. [LINE Developers](https://developers.line.biz/ja/) にアクセス
2. LINEアカウントでログイン
3. 初回は開発者情報を入力して登録

#### 1-2. プロバイダー・チャネルの作成

1. コンソールで「**プロバイダーを作成**」→ 任意の名前を入力（例: `MyBot`）
2. 「**Messaging API**」チャネルを作成
   - チャネル名: `Fear & Greed通知`（任意）
   - チャネル説明: 任意
   - カテゴリ: 個人 → 適当なものを選択
3. 作成完了

#### 1-3. アクセストークンの取得

1. チャネル設定の「**Messaging API**」タブを開く
2. 一番下の「**チャネルアクセストークン（長期）**」の「**発行**」をクリック
3. 表示されたトークンをコピー → **後で使います**

#### 1-4. ユーザーIDの取得

1. チャネル設定の「**チャネル基本設定**」タブを開く
2. 「**あなたのユーザーID**」をコピー → **後で使います**

#### 1-5. Botと友だちになる

1. 「**Messaging API**」タブにあるQRコードをLINEアプリで読み取る
2. Botを友だちに追加する

> ⚠️ **友だち追加しないとメッセージを受信できません！**

---

### Step 2: GitHubリポジトリの設定

#### 2-1. リポジトリの作成

1. [GitHub](https://github.com) で新しいリポジトリを作成
2. このプロジェクトのファイルをプッシュ:

```bash
cd fear-greed-line-bot
git init
git add .
git commit -m "初回コミット"
git branch -M main
git remote add origin https://github.com/<あなたのユーザー名>/fear-greed-line-bot.git
git push -u origin main
```

#### 2-2. Secretsの設定

1. リポジトリの **Settings** → **Secrets and variables** → **Actions** を開く
2. 「**New repository secret**」で以下の2つを追加:

| Name | Value |
|------|-------|
| `LINE_CHANNEL_ACCESS_TOKEN` | Step 1-3 で取得したトークン |
| `LINE_USER_ID` | Step 1-4 で取得したユーザーID |

---

### Step 3: 動作確認

#### ローカルでテスト（LINE送信なし）

```bash
pip install -r requirements.txt
python notify_fear_greed.py --dry-run
```

#### ローカルでテスト（LINE送信あり）

```bash
export LINE_CHANNEL_ACCESS_TOKEN="取得したトークン"
export LINE_USER_ID="取得したユーザーID"
python notify_fear_greed.py
```

#### GitHub Actionsで手動実行

1. リポジトリの **Actions** タブを開く
2. 左メニューから「**Fear & Greed Index LINE通知**」を選択
3. 「**Run workflow**」ボタンをクリック

---

## ⚙️ カスタマイズ

### 通知時間の変更

`.github/workflows/notify.yml` の `cron` を編集（UTC時間）:

```yaml
schedule:
  - cron: "0 22 * * *"  # UTC 22:00 = JST 07:00
```

例:
- JST 8:00 → `"0 23 * * *"`
- JST 12:00 → `"0 3 * * *"`
- 平日のみ → `"0 22 * * 1-5"`

---

## 📁 ファイル構成

```
fear-greed-line-bot/
├── .github/
│   └── workflows/
│       └── notify.yml          # GitHub Actions設定
├── notify_fear_greed.py        # メインスクリプト
├── requirements.txt            # 依存パッケージ
└── README.md                   # このファイル
```
