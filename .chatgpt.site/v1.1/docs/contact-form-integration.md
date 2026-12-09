# お問い合わせフォーム：プレビューと本番送信の接続

## 現在の実装範囲

新しい静的サイトには、入力・確認・入力エラー・送信結果の画面があります。`data-delivery-mode="preview"` では送信要求を行いません。プレビューの確認画面を完了しても、問い合わせメールが送信されたことにはなりません。

本書のWordPressパッケージは**既存Contact Form 7（以下CF7）を使う別の本番方式**です。独自の `/api/contact` や `/wp-json/labu/v1/contact` は提供していません。メールアドレス、メール送信APIキー、reCAPTCHAキーを新たに推測・設定することもありません。

本番でのメール到達、既存WPの最新CF7設定、reCAPTCHAの実行は未検証です。この作業では本番フォームのテスト送信をしていません。

## 推奨：既存WordPressのCF7を利用する

保存された原サイトHTMLにはフォームID `117`、unit tag `wpcf7-f117-p32-o1`、CF7 `5.5.6`、`_wpcf7_recaptcha_response` が記録されています。**これらは保存時の値**です。公開作業では管理画面で現在の対象フォームと設定を確認してください。保存時バージョンを再インストールする手順ではありません。

この方法では新デザインのフォームをCF7自身が出力し、CF7のネイティブ送信処理で検証・スパム判定・メール処理を行います。配送設定やCAPTCHAの無効化フックは追加しません。

### ファイル

- `integration/wordpress/labu-contact-native/`：WordPressプラグイン。`[labu_contact]` で新デザインの案内欄とCF7を表示します。
- `integration/wordpress/contact-form-7-template.html`：CF7の「フォーム」タブに設定するテンプレート。外側のHTML formは含めません。
- `integration/wordpress/mail-body-additions.txt`：メール本文に残す既存項目と追記する項目の例。配送先・送信元設定ではありません。

### 設定手順

1. 対象WordPressの現在のフォーム・メール・メッセージ・その他設定をバックアップします。管理画面で既存フォームIDと、そのフォームが使われているページを確認します。同じフォームを他ページでも使用している場合は、そのページにも新フォーム項目が適用されます。
2. `labu-contact-native` フォルダを `wp-content/plugins/` 配下へ設置し、管理画面で有効化します。通常のWPプラグインZIPにする場合は、このフォルダをZIPの最上位フォルダにします。
3. 対象CF7の「フォーム」タブに `contact-form-7-template.html` の内容を設定します。テンプレートのプライバシーポリシーリンク `/privacy/` を、本番の実際のURLに合わせます。必須の本文、任意の電話番号、文字数上限は新フォームに合わせてあります。
4. CF7のメールの **To / From / Reply-To / 件名・配送設定を保持**します。`mail-body-additions.txt` を参照し、ご相談分野・サービス・同意をメール本文へ追記します。自動返信を使用中なら、その本文にも必要な項目を反映します。既存 `your-subject` は `お問い合わせ` のまま保持しています。
5. 「その他の設定」に `acceptance_as_validation: on` を追加すると、未同意時に通常の入力エラーとして案内できます。`demo_mode`、`skip_mail`、`wpcf7_skip_mail` など、実配送せず成功扱いにする設定・フィルターが本番で有効になっていないことを担当者が確認してください。
6. CF7の「インテグレーション」にある現在のreCAPTCHA等の設定を保持します。新しい本番ドメインに移す場合は、そのドメインがCAPTCHA側で許可されていることを管理者が確認します。対策を無効にして移行しないでください。CF7本体のJavaScript、CSS、REST API、CAPTCHAスクリプトを読み込める状態にします。
7. WordPressのお問い合わせ固定ページの**ショートコードブロック**に `[labu_contact id="117"]` を設置します。実際のIDが異なる場合は置き換えます。ページ内のフォームは1個にし、テーマに `wp_head()` と `wp_footer()` があることを確認します。テーマ独自のPHPから呼ぶ場合は、head出力前に `labu_contact_native_assets()` を呼んでください。
8. 静的プレビューの `#contact-form` とAPI送信JSを、このCF7フォームの送信処理へ重ねないでください。WordPress方式ではIDが `labu-native-contact` となり、CF7が生成したフォームのaction・hidden項目・検証をそのまま使います。
9. 本番運用担当者が、未入力・メール形式・同意・スマホ・キーボード操作・サービス導線を確認します。**実メールの送受信確認は担当者が許可したテスト宛先・テスト環境で実施**し、実際の受信、返信先、スパム判定、メール失敗時の表示まで確認してから切り替えます。

### フロントエンドの契約

WordPress版は**入力して送信するCF7標準のフロー**です。静的プレビューの確認ステップをAPI経由で流用するものではありません。送信ボタンには「この内容で送信する」と表示し、押すと実際のネイティブ送信が始まることを明示します。CF7標準の入力エラー・スパム・送信失敗の応答は隠しません。

`contact-native.js` は以下だけを担当します。

- `?business=marketing&service=shukyaku-no-chikara` など、現行カタログに一致するURLパラメーターを選択肢へ反映する。
- 旧 `?business=system-development`・`?service=system-development` は、統合先の `ai-transformation` として選択する。既存のシステム開発サービスIDは変更せず、同じ統合先へ対応付ける。
- `inquiry_type=consultation|estimate|partnership|other` を対応する種類へ反映する。
- 対象フォームから **`wpcf7mailsent`** が来た場合だけ完了表示に切り替え、見出しへフォーカスする。

`wpcf7submit` は成功・失敗の両方で発生するため、完了の判定には使いません。メール成功イベントはCF7の送信処理結果であり、受信者の受信トレイへの到達を証明するものではありません。入力値はアクセス解析やconsoleへ出力せず、独自の保存処理も加えていません。

### 項目の対応

| 新サイトAPIのキー | CF7の名前 | 条件 |
|---|---|---|
| `company` | `your-organization` | 必須、100文字まで |
| `department` | `your-position` | 任意、100文字まで |
| `name` | `your-name` | 必須、80文字まで |
| `email` | `your-email` | 必須、email、254文字まで |
| `phone` | `your-tel` | 任意、tel、30文字まで |
| `business` | `your-business` | 必須、5選択肢。4事業と「まだ決まっていない」 |
| `service` | `your-service` | 任意。現行のサービスカタログと未定の選択肢 |
| `inquiry_type` | `your-check` | 必須。相談・見積・協業・その他 |
| `message` | `your-message` | 必須、6,000文字まで |
| `privacy_accepted` | `your-privacy` | CF7標準の必須acceptance |
| `website` / `started_at` | 対応なし | API方式の情報。CF7方式はCF7の迷惑送信対策を使用 |

CF7の選択肢はメール本文で読みやすい日本語値です。APIのslugを直接POSTしません。サービスを増減した場合は、CF7テンプレートの選択肢とプラグインJSのカタログも更新します。既存の `your-check` 値を前提にしたメール振り分け等があれば、その設定も新しい4選択肢に合わせて確認します。

## サービス専用LPのフォーム（2026-12-04更新）

`scripts/contact_content.py` の `contact_form(service_context=None)` は、既存のお問い合わせページに加え、専用LP内でも同じ入力・確認処理を使います。指定を省略した通常フォームは、これまでどおり分野とサービスを選択できます。

LPでは `service_context={"service_id": "consulting", "name": "コンサルティングサービス", "business": "consulting", "placeholder": "相談例…"}` のように指定します。サービスIDと分野は次の組み合わせに固定し、任意の未知IDや不一致の分野を採用しません。

| LP | `service_id` | `business` |
|---|---|---|
| コンサルティング | `consulting` | `consulting` |
| クリエイティブ | `creative` | `creative` |

`.inquiry-layout-service` のページ内フォームは、`data-default-service`・`data-default-business`・`data-context-locked="true"` を出力します。対応するサービスを表示し、分野・サービスの再選択とお問い合わせ種別の入力を省きます。会社名・お名前・メールアドレス・相談内容と、任意の電話番号を入力します。非表示の部署欄は無効化して自動入力値も収集せず、APIデータでは空文字になります。お問い合わせ種別は `consultation` です。

LPの固定コンテキストはURLパラメーターより優先します。通常フォームでは既知の `?service=instagram-management` などを反映し、未知値は無視します。受電・架電代行とジシャコールの選択肢は削除済みです。旧 `?service=customer-contact` は未知のサービス指定として無視し、現在のサービスを選び直せる通常フォームを表示します。旧受電・架電LPのURLは現在のサービス一覧へ移動し、旧サービス指定を引き継ぎません。フォームはページに1つだけ配置し、既存の `contact-form.css` と `contact-form.js` を読み込みます。

**LPも現在は `preview` モードです。** 入力・確認・修正までの動作と公式フォーム・電話への案内を提供し、独立したAPI、メール配送、データ保存は追加していません。公式フォームへ入力内容が自動転送されることもありません。WordPressへ移行するときは、上記の追加サービスをCF7テンプレートと `contact-native.js` の選択肢へ反映し、既存のメール処理・迷惑送信対策で検証してください。

## 別方式：独立したAPIへ接続する場合

これは今後APIを用意する場合の契約であり、上記プラグインにAPIを追加する指示ではありません。**CF7のREST APIへ以下のJSONを直接送っても互換にはなりません。** CF7への独自JSONブリッジは、reCAPTCHA・検証・CF7の応答をすべて正しく実装する必要があるため、この引き渡しでは作っていません。

静的フォームの送信モードを `api` に変える前に、同一オリジンの `POST /api/contact` を実装・検証します。入力は `Content-Type: application/json` です。

```json
{
  "company": "会社名",
  "name": "お名前",
  "email": "person@example.com",
  "phone": "",
  "department": "",
  "business": "marketing",
  "service": "shukyaku-no-chikara",
  "inquiry_type": "consultation",
  "message": "お問い合わせ内容",
  "privacy_accepted": true,
  "website": "",
  "started_at": "2026-12-03T00:00:00.000Z"
}
```

`business` の許可値は `general`、`consulting`、`marketing`、`creative`、`ai-transformation`。`ai-transformation` の表示名は「AI導入・業務改革（DX・システム導入／開発）」です。旧分野 `system-development` のURLパラメーターはフロントエンドで `ai-transformation` に正規化します。既存の `requirements-planning`・`business-system`・`service-platform` はサービスIDを保持し、所属分野だけを統合先へ変更しています。`service` は空文字または現行のサービスIDです。API側で長さ・メール形式・許可値・必須同意を再検証し、実際の配送設定と迷惑送信対策を行います。ブラウザー由来の `website` や `started_at` だけを信頼してスパム対策が完了したことにしません。

成功は **HTTP 2xx + `{ "ok": true }`**。入力エラー等は、適切な非2xxと次の形を返します。

```json
{
  "ok": false,
  "message": "入力内容をご確認ください。",
  "errors": { "email": "メールアドレスをご確認ください。" }
}
```

通信のタイムアウト、HTMLのエラーページ、単なる200応答、`ok` がない応答を成功と判定しません。未接続のままプレビューから送信モードへ変更しないでください。

## この引き渡しで確認したこと

`contact-native.js` は `node --check` による構文確認済みです。実行環境にPHPがないためPHPのlintは未実施で、WordPressへのインストール・CF7での実表示・実メールの到達も未確認です。公開前に対象環境でPHP構文とCF7の設定を確認してください。現行サーバーへのインストールやフォーム管理設定の変更は、この作業では行っていません。

## 参照資料

- 現行フォーム：<https://labu.co.jp/contact/>
- 保存HTML：`content/source-inventory.json` の `/contact/` 項目
- CF7のフォーム項目と必須指定：<https://contactform7.com/text-fields/>
- CF7のacceptance：<https://contactform7.com/acceptance-checkbox/>
- CF7のDOMイベント：<https://contactform7.com/dom-events/>
- CF7のreCAPTCHA：<https://contactform7.com/recaptcha/>
- reCAPTCHAの許可ドメイン：<https://developers.google.com/recaptcha/docs/domain_validation>
