"""Owner-supplied, cell-traceable service catalogue; public prices are estimates.

Summary tabs select the products. Detailed tabs supply the scope and exclusions.
The public page never serializes internal workbook notes or pricing rationale.
"""
from html import escape as e
from pathlib import Path
import json
from urllib.parse import urlencode

CONTENT = Path(__file__).resolve().parents[1] / 'content'
CATALOGS = {}
for filename in ('catalog-consulting.json', 'catalog-creative.json', 'catalog-ai-dx.json'):
    data = json.loads((CONTENT / filename).read_text(encoding='utf-8'))
    CATALOGS[data['area']] = data
PRODUCTS = {
    item['id']: dict(item, area=area, group=group['id'])
    for area, data in CATALOGS.items()
    for group in data['groups'] for item in group['products']
}
CONTACT_ALIASES = {'chikara-meo': 'local-search'}
FEATURED = {
    'consulting': ['management-quick-diagnosis', 'management-advisory', 'startup-business-planning'],
    'creative': ['creative-design-support', 'landing-page', 'logo-design'],
    'ai-transformation': ['ai-foundation-training', 'internal-ai-assistant', 'nocode-business-app'],
}
GROUP_ALIASES = {
    'management': ['strategy-planning', 'management-support'],
    'creative-branding': ['brand-creative'],
    'ai-diagnosis-governance': ['ai-workflow-planning'],
    'ai-tools-development': ['ai-implementation'],
    'ai-training-support': ['ai-adoption'],
    'business-tool-implementation': ['requirements-planning', 'business-system'],
    'automation-system-development': ['service-platform'],
}
EXAMPLE_PRODUCTS = {
    'strategy-planning': ['management-quick-diagnosis', 'business-financial-planning', 'startup-business-planning'],
    'management-support': ['management-advisory', 'operations-quick-diagnosis', 'restaurant-menu-strategy'],
    'landing-page': ['landing-page', 'campaign-website', 'ui-improvement'],
    'corporate-website': ['corporate-website', 'recruitment-website', 'ecommerce-website'],
    'brand-creative': ['logo-design', 'sales-material-design', 'creative-design-support'],
    'ai-workflow-planning': ['ai-diagnosis', 'ai-usage-guidelines'],
    'ai-implementation': ['internal-ai-assistant', 'knowledge-search-ai', 'customer-ai-chatbot'],
    'ai-adoption': ['ai-foundation-training', 'role-specific-ai-training', 'ai-advisory'],
    'requirements-planning': ['system-current-state-review', 'crm-sfa-implementation'],
    'business-system': ['nocode-business-app', 'small-task-automation', 'custom-business-system'],
    'service-platform': ['customer-member-portal', 'system-data-integration', 'system-maintenance-operations'],
}


def contact_url(product_id):
    return '/contact/?' + urlencode({'service': CONTACT_ALIASES.get(product_id, product_id)})


def catalog_options(area):
    """Additional inquiry choices, without duplicating canonical MEO selection."""
    return [p for p in PRODUCTS.values() if p['area'] == area and p['id'] not in CONTACT_ALIASES]


def public_price(product_id):
    """Compatibility view for the existing LP and marketing price components."""
    p = PRODUCTS[product_id]
    return dict(kind='reference', amount=p['price']['amount'], unit=p['price']['unit'],
                label='料金目安', tax='税別・参考価格', scope=p['description'],
                note=p['note'] or '支援範囲を確認のうえ、個別にお見積りします。',
                basis='owner-workbook-summary', source_ref=p['source'])


def overview_service_links(area):
    if area == 'marketing':
        items = [('集客のチカラ｜広告運用', '/business/marketing/#plan-web-ad-management', '30万円 / 月'),
                 ('集客のチカラ｜専属顧問', '/business/marketing/#plan-marketing-advisor', '5万円 / 月'),
                 ('集客のチカラ｜MEO', '/business/marketing/#plan-local-search', '月額3万円〜'),
                 ('集客のチカラ｜Instagram運用', '/business/marketing/#plan-instagram-management', '月額5万円〜')]
    else:
        items = [(PRODUCTS[i]['name'], f'/business/{area}/#product-{i}', PRODUCTS[i]['price']['display']) for i in FEATURED[area]]
    rows = ''.join(f'<a href="{e(href)}"><span>{e(name)}</span><strong>{e(price)}</strong><i aria-hidden="true">↗</i></a>' for name, href, price in items)
    return '<div class="business-offer-preview"><p>たとえば、こんなご依頼に。</p>' + rows + '<small>税別。参考料金を含みます。支援範囲に応じてお見積り。</small></div>'


def needs_navigation(area):
    data = CATALOGS.get(area)
    if not data:
        return ''
    links = ''.join(f'<a href="#catalog-{e(group["id"])}"><span class="catalog-need-index">{i:02d}</span><span><strong>{e(group["title"])}</strong><small>{e(group["need"])}</small></span><i aria-hidden="true">↗</i></a>' for i, group in enumerate(data['groups'], 1))
    return '<nav class="catalog-needs" aria-label="課題別にサービス・料金を探す">' + links + '</nav>'


def example_products(offer_id):
    ids = EXAMPLE_PRODUCTS.get(offer_id, [])
    if not ids:
        return ''
    links = ''.join(f'<a href="#product-{e(i)}"><span>{e(PRODUCTS[i]["name"])}</span><span aria-hidden="true">↗</span></a>' for i in ids)
    return '<div class="catalog-examples"><p>具体的に頼めるサービス</p>' + links + '</div>'


def _product_row(product, area):
    from catalog_visuals import catalog_thumbnail
    key = product['id']
    items = ''.join(f'<li>{e(s)}</li>' for s in product['deliverables'])
    note = f'<p class="catalog-product-note">{e(product["note"])}</p>' if product.get('note') else ''
    unit = product['price']['unit'].split('/')[-1].strip() if '/' in product['price']['unit'] else ''
    # The exact summary price remains visible. Billing units are separate labels.
    unit_label = {'月': '月額', '一式': '一式', '1回': '1回', '1本': '1本', '1点': '1点', '1アイテム': '1アイテム'}.get(unit, unit)
    return f'''<article class="catalog-product" id="product-{e(key)}" aria-labelledby="product-{e(key)}-title">
      <span id="plan-{e(key)}" class="catalog-anchor" aria-hidden="true"></span>
      <div class="catalog-product-heading">{catalog_thumbnail(key, area)}<div><h4 id="product-{e(key)}-title">{e(product['name'])}</h4><p>{e(product['promise'])}</p></div></div>
      <div class="catalog-product-price"><span class="catalog-price-caption">料金目安・税別{(' / ' + e(unit_label)) if unit_label else ''}</span><strong>{e(product['price']['display'])}</strong><small>期間目安：{e(product['duration'])}</small></div>
      <div class="catalog-product-bottom"><details class="catalog-product-detail"><summary>支援内容・条件を見る<span aria-hidden="true">＋</span></summary><div><p>{e(product['description'])}</p><ul>{items}</ul><p class="catalog-audience"><strong>こんな方に</strong>{e(product['audience'])}</p>{note}</div></details><a class="catalog-product-cta" href="{e(contact_url(key))}" aria-label="{e(product['name'])}について相談する">このサービスを相談<span aria-hidden="true">↗</span></a></div>
    </article>'''


def pricing_catalog(area):
    data = CATALOGS[area]
    sections = []
    for index, group in enumerate(data['groups'], 1):
        aliases = ''.join(f'<span id="plan-{e(alias)}" class="catalog-anchor" aria-hidden="true"></span>' for alias in GROUP_ALIASES.get(group['id'], []))
        rows = ''.join(_product_row(p, area) for p in group['products'])
        preview = ' / '.join(p['name'] for p in group['products'][:2])
        sections.append(f'''<details class="catalog-group" id="catalog-{e(group['id'])}"{' open' if index == 1 else ''}>
          <summary>{aliases}<span class="catalog-group-index">{index:02d}</span><span class="catalog-group-label"><strong>{e(group['title'])}</strong><small>{e(preview)}</small></span><span class="catalog-group-count">{len(group['products'])}サービス</span><span class="catalog-toggle" aria-hidden="true"></span></summary>
          <div class="catalog-group-body"><div class="catalog-group-intro"><h3>{e(group['need'])}</h3><p>{e(group['summary'])}</p></div><div class="catalog-product-list">{rows}</div></div>
        </details>''')
    if area == 'consulting':
        special = '''<article class="catalog-gear" id="plan-ma-gear"><img src="/assets/gear-logo.webp" alt="M&A GEAR" width="468" height="102" loading="lazy"><div><h3>御社専用のM&Aチーム。</h3><p>戦略立案から候補先探索、買収後のPMIまで。</p></div><div><span>月額サービス・税抜</span><strong>50万円 / 月</strong><small>外部専門家の費用は別途</small></div><a class="text-link" href="https://ma-gear-labu.lab-u-8756.chatgpt.site/" target="_blank" rel="noopener">サービスの詳細を見る<span aria-hidden="true"> ↗</span></a></article>'''
    else:
        special = ''
    exclusions = {
        'consulting': '交通・宿泊費、外部調査費、ツール利用料、制作・開発費などは支援範囲に応じて別途。',
        'creative': '印刷・製作・撮影関連費、素材費、サーバー・ドメイン・外部サービス利用料などは別途。',
        'ai-transformation': 'AI・SaaSの利用料、API・クラウド費、機器代、決済手数料などは別途。開発は診断・検証や要件整理を踏まえて正式にお見積りします。',
    }
    return f'''<section class="detail-plans catalog-plans" id="plans" aria-labelledby="plans-title">
      <div class="detail-section-heading"><div><p class="eyebrow">SERVICES & PRICING</p><h2 id="plans-title">頼みたい仕事と、<br>費用の目安。</h2></div><p>目的別に、支援内容・料金・期間をご覧いただけます。<br>必要なサービスだけでも、組み合わせても。</p></div>
      <p class="catalog-price-notice">掲載金額は税別の参考価格です。対象範囲・要件を確認のうえ、個別にお見積りします。</p>
      <div class="catalog-groups">{''.join(sections)}</div>{special}
      <p class="catalog-cost-note">{e(exclusions[area])} 期間は標準的な目安です。制作・開発の内容やご契約条件により変わります。</p>
    </section>'''


def consultation_entry(area):
    if area not in CATALOGS:
        return ''
    extra = ' / 1社1回まで' if area == 'consulting' else ''
    return f'''<aside class="catalog-consultation"><div><p class="eyebrow">START HERE</p><h2>何を頼むか、決まる前でも。</h2><p>お困りごとを伺い、支援の進め方と概算費用をご提案します。</p></div><div><span>初回相談 60分・無料{extra}</span><a class="btn btn-primary" href="/contact/?service={e(area)}">初回相談を申し込む<span aria-hidden="true">↗</span></a></div></aside>'''


def marketing_related():
    items = [('グルメサイト集客改善', 'gourmet-site-optimization'), ('リピート・常連化施策', 'restaurant-repeat-program'), ('店舗向けキャンペーン・広告', 'store-acquisition-campaign'), ('料金・メニューの見直し', 'store-pricing-design')]
    links = ''.join(f'<a href="/business/consulting/#product-{e(i)}"><span>{e(title)}</span><span aria-hidden="true">↗</span></a>' for title, i in items)
    return '<aside class="catalog-marketing-related"><p class="eyebrow">GROW YOUR STORE</p><h2>集客の先の、店舗づくりまで。</h2><p>来店を増やす施策と、客単価・再来店の見直しを組み合わせられます。</p><div>' + links + '</div></aside>'
