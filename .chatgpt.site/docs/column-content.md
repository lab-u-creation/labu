# LAB.U コラム原稿の管理

## 原稿

`content/column-articles.json` が追加100記事の原稿マスターです。`content/source-inventory.json` の旧5記事とURLは保持しています。`content/column-import-log.json` に取り込み元と修正履歴を記録しています。

各原稿は `id`、`slug`、`categoryKey`、`title`、`description`、`lead`、`sections`、`steps`、`stepDetails`、`closing`、`publishedAt`、`updatedAt`、`status`、`coverImage` を持ちます。`status` が `published` の記事だけを生成します。`sections` の本文が null の箇所には3段階の手順を表示します。本文は平文で管理し、HTTPSの参考URLはレンダラがリンク化します。

分類は consulting / ma / marketing / creative / ai-dx の5種類です。これは読者向け分類であり、事業メニューの4領域とは別です。システム開発記事も ai-dx に含まれます。関連記事は同カテゴリとテーマの関連性を優先します。

## 反映

1. 原稿マスターを編集する。slugは既存URLを変えるため原則固定。
2. `python3 scripts/build.py` を実行し、記事・一覧・カテゴリ別ページ・検索データを生成。
3. `python3 scripts/build_fonts.py` を実行し、日本語フォントの文字集合を更新。
4. 表示・リンク・分類を確認後、通常のSitesソース同期・デプロイ手順で反映。

これは静的サイトの原稿管理です。ブラウザ上で保存・公開できるCMSや永続APIは、この変更には含まれません。

## 日付と検索公開

回収した原稿は未掲載・公開日未設定のドラフトだったため、制作サイトへの初掲載日を2026-12-04としています。過去の掲載履歴を推定して日付を分散していません。旧5記事の元日付は保持しています。

現行サイトのowner-private権限、noindex/nofollow、robots.txtは維持しています。コラムには個別description・canonical・BlogPosting・パンくずの情報を設定していますが、本番の検索公開前には原稿内容・実際の公開URL・サイト全体の公開設定を確認してください。今回の取り込みは、全記事の専門家監修・盗用検査・SEO/AIO評価完了を意味しません。

元100記事のうちM&A記事は3本です。20本という希望数との差分は17本で、今回存在しない原稿を作成済みとして数えていません。
