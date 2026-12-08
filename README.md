# LAB.U ローカル開発環境

お名前.com レンタルサーバー RSプランへファイルを置いて動かすサイトです。本番サーバーでは Node.js も Docker も起動しません。

`chatgpt.site/` は受領した静的データです。ここは変更せず、共通部分を Astro コンポーネントへ組み替えたサイトを `public/` に書き出します。

## 構成

| 項目 | 内容 |
| --- | --- |
| ページ | Astro。ビルド結果は静的 HTML |
| 見た目 | 受領データの CSS。色と余白の基準は CSS 変数。補助に Tailwind CSS |
| 画面の操作 | Alpine.js（メニュー）。既存のアニメーションとフォーム操作は受領データのスクリプト |
| お問い合わせ送信 | PHP 8.5.13 + Slim + PHPMailer。`POST /api/contact` |
| 公開 | `http://127.0.0.1:8080`（localhost のみ） |
| データベース | なし |

PHP 本家の最新安定系列は 8.6 ですが、2026年12月8日時点の RSプラン公式対応は 8.5 までです。Ubuntu の Node.js は v18.19.1 のため、ビルドは Node.js 26.14.0 のコンテナで行います。

## 起動

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/php:/app" -w /app composer:2 install --no-dev --ignore-platform-reqs
docker compose --profile build run --rm assets npm run build
docker compose up -d --build
```

停止は `docker compose down` です。

## メール送信

`php/.env.example` の項目を、プロジェクト直下の `.env` に書いてください。`MAIL_HOST`、`MAIL_FROM`、`MAIL_TO` が空のあいだはメールを送らず、成功応答も返しません。パスワードはリポジトリに含めないでください。

本番のドキュメントルートは `public/` です。`php/` はドキュメントルートの外（ローカルでは `/var/www/php`）に置きます。`docker/` と `web/` は本番に置きません。`docker/php/conf.d/zz-local.ini` は画面にエラーを出すローカル専用設定です。
