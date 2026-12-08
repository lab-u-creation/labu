# Cursor 指示書：受領データの変更依頼

WEBサイトの作成をお願いいたします
指定されたフォルダ内の要素を複製し
doc\1-setup.md の仕様に基いた仕様に変更してください

## 1. 技術スタック

| 項目 | 指定内容 | 備考 | 
| フロントエンド(HTML)| https://astro.build/ |
| バックエンド(PHP) | https://www.slimframework.com/ |
| バックエンド(PHP／メール送信) | https://github.com/phpmailer/phpmailer |
| CSS | https://tailwindcss.com/ | tailwindcssのみで完結できない場合。または複雑になる場合はcssClassを作成。頻出する色番号やピクセル等があれば変数化する |
| Javascript | https://alpinejs.dev/ |

## 2. コーディング規約・デザインシステム
- HTML: HTML5（header, main, section, footerを適切に使用）
- レスポンシブ: モバイルファースト（SPサイズ基準、PCサイズでも崩れないように）

## 3. 変数・コンポーネント構造
- サイト名、電話番号、会社名など頻出する値は変数化してください
- 似通ったHTMLはAstroコンポーネント化してください
- ヘッダー、フッター等ほぼ大半のページで使用されるコンポーネントは /components/layout に格納
- ボタン、見出しなど汎用的なコンポーネントは /components/ui に格納
- 頻出する<section><article><aside>要素は /components/section に格納