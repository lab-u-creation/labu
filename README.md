# LAB.U ローカル開発環境

お名前.com レンタルサーバー RSプランへファイルを置いて動かすサイトです。本番サーバーでは Node.js も Docker も起動しません。

編集する場所は `site/src/` です。`.chatgpt.site/` は受領した元データで、ビルドでは使いません。ページ本文は `site/src/pages/`、コラム記事は `site/src/data/column/articles.json`、ヘッダーやフッターや会社情報は `site/src/components/layout/` と `site/src/config/site.ts` にあります。

## 構成

| 項目 | 内容 |
| --- | --- |
| 作業フォルダ | `site/` |
| ページ | Astro。ビルド結果は `public/` の静的 HTML |
| 見た目 | `site/public_html` の CSS。色と余白の基準は CSS 変数。補助に Tailwind CSS |
| 画面の操作 | Alpine.js（メニュー）。既存のアニメーションとフォーム操作は複製したスクリプト |
| お問い合わせ送信 | PHP 8.5.13 + Slim + PHPMailer。`POST /api/contact` |
| 公開 | `http://127.0.0.1:8080`（localhost のみ） |
| データベース | なし |

## 起動

文章や部品を変えたあとは、プロジェクトルートでビルドします。

```bash
docker compose --profile build run --rm assets npm run build
docker compose up -d
```

初回、または PHP の依存関係を入れ直すときは、その前に次を実行します。

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/site/php:/app" -w /app composer:2 install --no-dev --ignore-platform-reqs
```

停止は `docker compose down` です。

## メール送信

お問い合わせは、レンタルサーバーのメール機能で送ります。宛先は `info@lab-unlimited.com`、送信元は `noreply@labu.co.jp`、表示名は株式会社LAB.Uです。返信先は、フォームに入力されたメールアドレスです。

本番のドキュメントルートには、ビルドでできた `public/` の中身を置きます。同じドキュメントルートの中へ、`site/php/` の中身をフォルダ名 `php` として置きます。`php` フォルダはブラウザから開けない設定です。`.chatgpt.site/`、`docker/`、`site/src/` は本番に置きません。
