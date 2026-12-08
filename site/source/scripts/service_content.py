"""Service presentation aligned to the owner's forthcoming-site artwork.

Current identity stays LAB.U. Acquisition plans form one service series in
overview surfaces; individual plans and prices belong on the marketing detail
page. Direct inbound/outbound operations were retired by the owner on 2026-12-04.
M&A GEAR is included under consulting at the owner's explicit request.
"""
from html import escape
from video_content import video_link, video_dialog
from business_detail_ui import graphic

SERVICES = [
    dict(brand='M&A GEAR',title='M&A実行支援',category='consulting',label='CONSULTING',image='graphic-consulting',logo='gear-logo',desc='専任チームによる戦略立案・M&A実務・買収後のPMI。',href='https://ma-gear-labu.lab-u-8756.chatgpt.site/',cta='M&A GEARのサービスを見る'),
    dict(brand='集客のチカラ',title='Web集客支援シリーズ',category='marketing',label='MARKETING',image='graphic-marketing',series='shukyaku-no-chikara',desc='Web広告運用・専属顧問・MEO・Instagram運用。広告から地域の集客、SNSの継続発信まで、目的に合わせて選べます。',href='https://www.product-mp.com/',cta='シリーズの支援内容を見る'),
    dict(brand='ジシャコール',title='コールセンター内製化支援',category='operations',label='IN-HOUSE OPERATIONS',image='service-inhouse',desc='電話・チャット・メールの対応環境と運用を整え、顧客対応を内製化。',href='https://jishacall.com',cta='ジシャコールを見る'),
    dict(brand='コンサルティングサービス',title='経営課題の整理・実行支援',category='consulting',label='CONSULTING',image='detail-consulting',desc='経営課題の整理から、事業計画・営業改善・実行支援まで。',href='/service/consulting/',cta='サービスの詳細を見る'),
    dict(brand='クリエイティブサービス',title='Web・LP・ブランド制作',category='creative',label='CREATIVE',image='graphic-creative',desc='Web・LP・広告・ブランド表現の企画と制作を、一貫して。',href='/service/creative/',cta='サービスの詳細を見る'),
]


def acquisition_series_brand():
    """Keep the official horizontal wordmark unmodified on a white surface."""
    return '<div class="service-series-brand"><img class="service-series-wordmark" src="/assets/offers/shukyaku-no-chikara-wordmark.svg" alt="集客のチカラ" width="280" height="48" loading="lazy" decoding="async"></div>'


def growth_feature(heading='h3', photograph=True):
    visual = '<div class="growth-feature-art" data-parallax><img src="/assets/generated/home-growth.webp" alt="カフェでスマートフォンからサービスを探す利用者のイメージ" width="1536" height="1024" loading="lazy"><span aria-hidden="true">DATA.<br>HUMAN.<br>GROWTH.</span></div>' if photograph else '<div class="growth-feature-art service-growth-graphic">' + graphic('marketing', 'growth') + '</div>'
    return f'''<article class="growth-feature growth-series-feature home-service-card home-service-featured" data-tilt>
      <div class="growth-feature-copy">
        <p class="eyebrow light">MARKETING / SERVICE SERIES</p>
        {acquisition_series_brand()}
        <{heading}>集客の悩みに、<br><span>プロのチカラを。</span></{heading}>
        <p>Web広告運用・専属顧問・MEO・Instagram運用。<br>集客の悩みに応じて選べる支援プラン。</p>
        <a class="growth-instagram-link" href="/business/marketing/#service-instagram-management">Instagramの企画・制作・投稿もお任せください <span aria-hidden="true">↗</span></a>
        <a class="btn btn-light-outline" data-towa-cta href="https://www.product-mp.com/" target="_blank" rel="noopener noreferrer">シリーズの支援内容を見る</a>
      </div>
      {visual}
    </article>'''


def service_home():
    return '''<section class="section services-section" id="services" aria-labelledby="home-services-title"><div class="wrap">
      <div class="section-heading"><div><p class="eyebrow">OUR SERVICES</p><h2 id="home-services-title">戦略を、<br>現場で動く支援へ。</h2></div><a class="btn btn-outline" href="/service/">すべてのサービスを見る</a></div><div class="home-service-showcase">''' + growth_feature() + '''
      <div class="home-service-pair" id="service-options">
        <article class="growth-feature home-service-card home-service-compact home-service-ma" aria-labelledby="home-ma-title" data-tilt>
          <div class="growth-feature-art" data-parallax><img src="/assets/generated/home-ma.webp" alt="製造業とビジネス街が共存する都市の俯瞰イメージ" width="1536" height="1024" loading="lazy" decoding="async"></div>
          <div class="growth-feature-copy">
            <p class="eyebrow light">CONSULTING</p>
            <div class="home-service-brand"><img src="/assets/gear-logo.webp" alt="M&amp;A GEAR" width="1086" height="362" loading="lazy" decoding="async"></div>
            <h3 id="home-ma-title">御社専用の<br><span>M&amp;Aチーム。</span></h3>
            <p>戦略立案・M&amp;A実務・買収後のPMIまで。</p>
            <div class="home-service-actions"><a class="btn btn-light-outline" data-towa-cta href="https://ma-gear-labu.lab-u-8756.chatgpt.site/" target="_blank" rel="noopener noreferrer">M&amp;A GEARのサービスを見る</a>''' + video_link() + '''</div>
          </div>
        </article>
        <article class="growth-feature home-service-card home-service-compact home-service-contact" aria-labelledby="home-contact-title" data-tilt>
          <div class="growth-feature-art home-service-contact-art" aria-hidden="true">''' + graphic('customer-contact', 'home') + '''</div>
          <div class="growth-feature-copy">
            <p class="eyebrow light">IN-HOUSE OPERATIONS</p>
            <div class="home-service-brand home-service-name">ジシャコール</div>
            <h3 id="home-contact-title">顧客対応を、<br><span>自社の力に。</span></h3>
            <p>電話・チャット・メールの対応環境と、自社の運用体制づくりを支援。</p>
            <div class="home-service-actions"><a class="btn btn-light-outline" data-towa-cta href="/service/#operations">顧客対応の内製化支援を見る</a></div>
          </div>
        </article>
      </div>
      <div class="home-service-pair">
        <article class="growth-feature home-service-card home-service-compact home-service-consulting" aria-labelledby="home-consulting-title" data-tilt>
          <div class="growth-feature-art" data-parallax><img src="/assets/generated/detail-consulting.webp" alt="現場の課題と実行の流れを整理する打ち合わせのイメージ" width="1536" height="1024" loading="lazy" decoding="async"></div>
          <div class="growth-feature-copy">
            <p class="eyebrow light">CONSULTING SERVICE</p>
            <div class="home-service-brand home-service-name">コンサルティング</div>
            <h3 id="home-consulting-title">経営の課題を、<br><span>動かせる戦略へ。</span></h3>
            <p>経営課題の整理・事業計画・実行支援。</p>
            <div class="home-service-actions"><a class="btn btn-light-outline" data-towa-cta href="/service/consulting/">サービスの詳細を見る</a></div>
          </div>
        </article>
        <article class="growth-feature home-service-card home-service-compact home-service-creative" aria-labelledby="home-creative-title" data-tilt>
          <div class="growth-feature-art" data-parallax><img src="/assets/generated/detail-creative.webp" alt="写真と配色を組み合わせてWebやブランドの表現を考えるイメージ" width="1536" height="1024" loading="lazy" decoding="async"></div>
          <div class="growth-feature-copy">
            <p class="eyebrow light">CREATIVE SERVICE</p>
            <div class="home-service-brand home-service-name">クリエイティブ</div>
            <h3 id="home-creative-title">事業の魅力を、<br><span>伝わるカタチに。</span></h3>
            <p>Web・LP・広告・ブランドの企画と制作。</p>
            <div class="home-service-actions"><a class="btn btn-light-outline" data-towa-cta href="/service/creative/">サービスの詳細を見る</a></div>
          </div>
        </article>
      </div></div></div></section>''' + video_dialog()


def service_catalog():
    cards=[]
    for item in SERVICES:
        a={key:escape(value,quote=True) for key,value in item.items()}
        outside=' target="_blank" rel="noopener noreferrer"' if item['href'].startswith('https:') else ''
        if item.get('series') == 'shukyaku-no-chikara':
            brand = acquisition_series_brand()
        else:
            brand=(f'<div class="ma-gear-catalog-brand"><img class="ma-gear-wordmark" src="/assets/{a["logo"]}.webp" alt="{a["brand"]}" width="2172" height="724" loading="lazy"></div>'
                   if item.get('logo') else f'<p class="service-brand">{a["brand"]}</p>')
        action=f'<a class="text-link" data-towa-cta href="{a["href"]}"{outside}>{a["cta"]}</a>'
        if item.get('series') == 'shukyaku-no-chikara':
            action += '<a class="text-link service-instagram-link" href="https://www.product-mp.com/service/instagram" target="_blank" rel="noopener noreferrer">Instagram運用代行の詳細を見る <span aria-hidden="true">↗</span></a>'
        if item.get('logo') == 'gear-logo':
            action='<div class="ma-gear-actions">'+action+video_link()+'</div>'
        visual = graphic(item['image'].removeprefix('graphic-'), 'service') if item['image'].startswith('graphic-') else f'<img src="/assets/generated/{a["image"]}.webp" alt="{a["title"]}の事業イメージ" width="1536" height="1024" loading="lazy">'
        series_class = ' service-series-card' if item.get('series') else ''
        cards.append(f'''<article class="service-card reference-service-card{series_class}" data-category="{a['category']}">
          <div class="service-editorial-image" data-parallax>{visual}</div>
          <div class="service-copy"><p class="eyebrow">{a['label']}</p>{brand}<h3>{a['title']}</h3><p>{a['desc']}</p>{action}</div>
        </article>''')
    filters=''.join(f'<button class="filter-button'+(' active' if value=='all' else '')+f'" type="button" id="{value}" data-filter="{value}" aria-pressed="'+('true' if value=='all' else 'false')+f'">{label}</button>' for value,label in [('all','すべて'),('consulting','コンサルティング'),('marketing','集客・広告'),('creative','クリエイティブ'),('operations','顧客対応の内製化')])
    return '''<section class="content-section service-lineup" aria-labelledby="service-lineup-title"><div class="section-heading"><div><p class="eyebrow">SERVICE LINEUP</p><h2 id="service-lineup-title">頼みたいことから、<br>サービスを選ぶ。</h2></div><p class="section-summary">経営・M&amp;A・集客・制作から、顧客対応の内製化まで。</p></div><span id="specialty" aria-hidden="true"></span><div class="filter-row" role="group" aria-label="サービスの絞り込み">'''+filters+f'</div><p class="service-result" data-result-count aria-live="polite">{len(SERVICES)}件のサービス</p><div class="service-grid" id="service-catalog">'+''.join(cards)+'</div></section>'+video_dialog()
