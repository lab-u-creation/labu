"""The four current LAB.U business areas and their service narratives.

The owner merged system development into AI/business transformation in
December 2026. Consulting, marketing and creative remain separate areas;
AI導入・業務改革（DX・システム導入／開発） covers practical workflow improvement,
AI adoption and system introduction/development. Technology is a means of
business improvement, not the company's overall positioning.

Original source copy is retained in content/source-inventory.json. Future-site
reference provenance remains in content/future-site-reference.json. Existing
service IDs, scope, prices and illustrative cases are preserved by the merge.
No unverified client work, metrics or in-house capability is added here.
"""

AREAS = [
    {
        'slug': 'consulting',
        'title': 'コンサルティング',
        'en': 'CONSULTING',
        'lead': '経営の悩みを、動かせる計画と実行へ。',
        'desc': '経営診断・顧問、新規事業、創業、店舗の売上改善、M&A。数字と現場を捉え、計画づくりから実行まで伴走します。',
        'image': '/assets/generated/consulting.webp',
        'topics': ['経営診断・顧問', '新規事業・創業支援', '店舗改善・M&A'],
    },
    {
        'slug': 'marketing',
        'title': 'マーケティング',
        'en': 'MARKETING',
        'lead': '集客を、戦略から運用まで。',
        'desc': '市場・顧客分析からWeb広告・MEO・Instagram運用まで。問い合わせや来店につながる施策を実行・改善します。',
        'image': '/assets/generated/home-marketing.webp',
        'topics': ['集客・広告戦略', 'Web広告・MEO', 'Instagram運用'],
    },
    {
        'slug': 'creative',
        'title': 'クリエイティブ',
        'en': 'CREATIVE',
        'lead': '事業の強みを、伝わる形に。',
        'desc': 'ロゴ、Web・LP、営業資料、店舗販促物、パッケージまで。単発の制作から月額デザインサポートまで、伝わる表現を整えます。',
        'image': '/assets/generated/home-creative.webp',
        'topics': ['Web・LP・UI改善', 'ロゴ・販促物・パッケージ', '月額制作・クリエイティブ顧問'],
    },
    {
        'slug': 'ai-transformation',
        'title': 'AI導入・業務改革（DX・システム導入／開発）',
        'en': 'AI & BUSINESS TRANSFORMATION',
        'lead': 'AIと仕組みで、日々の仕事を変える。',
        'desc': 'AI診断・研修・アシスタント構築から、業務ツール導入、システム開発・データ連携まで。現場で使える仕組みと運用を整えます。',
        'image': '/assets/generated/ai-transformation.webp',
        'topics': ['AI診断・研修・開発', '業務ツール導入・DX', 'システム開発・連携・保守'],
    },
]


_DETAILS = {
    'consulting': '''
<section class="detail-scope">
  <h2>経営の課題を、数字と現場から整理する</h2>
  <p>決算書や事業別の採算を分析し、改善の優先順位を整理。中期経営計画、KPI設計、月次の経営顧問まで支援します。</p>
  <ul class="scope-list"><li>経営診断・収益性分析</li><li>経営計画・管理会計・KPI設計</li><li>経営顧問・重点施策の実行管理</li></ul>
</section>
<section class="detail-scope">
  <h2>新規事業と創業を、判断できる計画へ</h2>
  <p>自社の強みと市場を調べ、顧客の声で需要を検証。収支計画と進め方を具体化し、立ち上げに伴走します。創業時のブランド制作や集客も組み合わせられます。</p>
  <ul class="scope-list"><li>事業機会の探索・顧客ニーズ調査</li><li>事業計画・収支シミュレーション</li><li>創業計画・資金調達の準備・ブランド立ち上げ</li></ul>
</section>
<section class="detail-scope">
  <h2>現場で動かし、改善を続ける</h2>
  <p>業務の棚卸しや自動化の検討、飲食店・サービス店舗のメニュー、客単価、リピート施策を支援。必要な制作や研修もつなぎ、現場で続けられる形を整えます。</p>
  <ul class="delivery-list"><li>業務の可視化・改善の定着</li><li>店舗の集客・メニュー・リピート改善</li><li>M&amp;A GEARによる戦略・実行・PMI支援</li></ul>
</section>''',
    'marketing': '''
<section class="detail-scope">
  <h2>市場と顧客を理解し、選ばれる理由を描く</h2>
  <p>誰に、どんな価値を届けるのか。市場・競合・顧客の動きと、営業や接客の現場で得られる声を捉え、商品・サービスの強みや選ばれる理由を整理します。アクセスや広告のデータも、顧客を理解し、次の打ち手を考える材料として活用します。</p>
  <p>経営や事業の目標を踏まえ、集客、問い合わせ、来店・購入へとつながる流れを設計。Web上での見せ方、広告の伝え方、顧客との接点を整え、戦略づくりから日々の実行・改善まで伴走します。</p>
  <ul class="scope-list">
    <li>Webマーケティング・広告戦略の設計</li>
    <li>Web広告運用・データ分析・改善支援</li>
    <li>Google Mapsでの地域検索・MEO支援</li>
    <li>集客の相談・広告運用の顧問支援</li>
  </ul>
</section>
<section class="detail-scope">
  <h2>広告の設計から、運用・改善を続ける</h2>
  <p>企業ごとの目的・市場・競合を踏まえ、リスティング広告などのWeb広告を設計・運用します。広告文やキーワードの検討、数値のレビュー、改善提案まで対応。これから広告を始めたい場合も、自社運用を見直したい場合もご相談いただけます。</p>
  <p>Web集客支援の「集客のチカラ」シリーズでは、広告運用・専属顧問・MEO・Instagram運用の各プランを展開。事業の課題や運用体制に合わせて、必要な支援をご提案します。</p>
</section>
<section class="detail-scope" id="local-search">
  <h2>見つけてもらうことから、顧客との接点まで</h2>
  <p>Google Mapsで地域での見つけやすさを高め、来店・予約・問い合わせにつながる集客を支援します。WebサイトやLP、バナーの制作とも連携し、興味を持った人が次の行動に進めるよう、情報と導線を整えます。</p>
  <p>顧客対応を自社で行うための環境・運用体制づくりは、ジシャコールの内製化支援でご相談いただけます。電話・チャット・メールの接点を整理し、自社の担当者が対応できる体制を整えます。</p>
  <ul class="delivery-list">
    <li>データ・市場・顧客を踏まえた集客戦略</li>
    <li>広告・制作・地域検索・Instagram運用の実行</li>
    <li>数値の確認と運用・導線の改善</li>
  </ul>
</section>''',
    'creative': '''
<section class="detail-scope">
  <h2>伝える価値から、Webの構成と導線へ</h2>
  <p>LPや企業サイト、採用サイト、EC、オウンドメディアを、目的に合わせて制作。構成・コピー・デザイン・実装をつなぎ、問い合わせや利用の導線を整えます。</p>
  <ul class="scope-list"><li>Web・LP・採用サイトの制作</li><li>EC・オウンドメディアの構築</li><li>特設サイト・既存サイトのUI改善</li></ul>
</section>
<section class="detail-scope">
  <h2>ロゴも、営業資料も、店頭も。一つのブランドへ</h2>
  <p>ロゴ・CI/VIから、会社案内、営業資料、チラシ、店頭の販促物、パッケージまで。媒体ごとの役割を踏まえ、伝わる表現を設計します。</p>
  <ul class="scope-list"><li>ロゴ・CI/VI・ブランドガイドライン</li><li>会社案内・営業資料・チラシ</li><li>店舗販促物・ユニフォーム・パッケージ</li></ul>
</section>
<section class="detail-scope">
  <h2>日々の制作を、継続して頼める体制に</h2>
  <p>月額デザインサポートでは、契約した作業枠内でバナー・資料・サイト更新などを制作。クリエイティブ顧問では制作物の監修やレビュー、制作計画を支援します。</p>
  <ul class="delivery-list"><li>目的と必要な制作物を整理</li><li>コンセプトからデザイン・実装へ</li><li>月額制作・監修と改善の継続</li></ul>
</section>''',
    'ai-transformation': '''
<section class="detail-scope">
  <h2>AIの使いどころを、業務から見極める</h2>
  <p>業務を棚卸しし、AI活用のテーマを効果試算と優先順位付きで整理。情報の取り扱いルールと導入計画を定め、基礎・職種別研修や継続的な伴走まで支援します。</p>
  <ul class="scope-list"><li>AI活用診断・利用ガイドライン</li><li>基礎・職種別研修・AI顧問</li><li>生成AIツール・社内専用アシスタントの導入</li></ul>
</section>
<section class="detail-scope">
  <h2>社内検索や定型作業を、実際に使える仕組みへ</h2>
  <p>小さく試すPoCから、ナレッジ検索AI、チャットボット、AIエージェントの開発まで。出力を確認する手順と、人が対応する範囲も合わせて設計します。</p>
  <ul class="scope-list"><li>PoCによる精度・費用対効果の検証</li><li>社内文書の検索AI・問い合わせ自動応答</li><li>メール対応・見積作成・集計などの自動化</li></ul>
</section>
<section class="detail-scope">
  <h2>業務ツールの導入から、開発・連携・保守まで</h2>
  <p>顧客・案件管理、会計・請求、申請・承認、予約・POSなどの導入に対応。ノーコード構築から業務システム、顧客ポータルの開発、データ連携まで、現場に合う方法で進めます。</p>
  <ol class="delivery-list"><li>既存システムの調査・要件定義</li><li>ツール設定・システム開発・データ連携</li><li>操作説明・保守運用・情シス支援</li></ol>
</section>''',
}


def detail_content(slug):
    """Return semantic detail HTML for one of the four supported area slugs."""
    return _DETAILS[slug].strip()
