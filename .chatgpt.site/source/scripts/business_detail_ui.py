"""Visual explanations, scoped price examples and real inquiry links.

Unconfirmed fees are editorial model cases, never company tariffs. Confirmed
monthly prices link to the current primary service pages. Illustrative visuals
describe work and outputs; they do not claim client results.
"""
from html import escape
from urllib.parse import urlencode

from business_offers import BUSINESS_OFFERS
from service_summary_ui import overview_services
from towa_cta import cta_stage
from service_visuals import offer_thumbnail, offer_name_html, MARKETING_PLANS
from service_catalog import CATALOGS, public_price, pricing_catalog, consultation_entry, marketing_related


PRICING = {
    'ma-gear': dict(kind='confirmed', amount='50', unit='万円 / 月', label='月額サービス', tax='税抜', scope='御社専用のM&Aチームとして伴走', note='外部専門家の費用は別途。支援範囲はご相談時に確認します。', source='https://ma-gear-labu.lab-u-8756.chatgpt.site/', basis='owner-provided'),
    'web-ad-management': dict(kind='confirmed', amount='30', unit='万円 / 月', label='プロ運用スタンダードプラン', tax='税別', scope='Web広告運用・月次レポート・改善提案', note='広告費は別途実費。初期費用・契約条件はお問い合わせください。', source='https://www.product-mp.com/pro-light', basis='official-live-page-2026-12-01'),
    'marketing-advisor': dict(kind='confirmed', amount='5', unit='万円 / 月', label='専属顧問プラン', tax='税別', scope='月1回のオンラインMTG・数値レビュー・改善提案', note='広告運用の判断を支えるアドバイス型のプランです。', source='https://www.product-mp.com/exclusive-advisor', basis='official-live-page-2026-12-01'),
    'instagram-management': dict(kind='confirmed', amount='5', unit='万円〜 / 月', label='Instagram運用代行プラン', tax='税別', scope='投稿企画・画像制作・投稿文作成・投稿代行。週2回・月8回投稿が目安。', note='投稿頻度・制作内容により料金は異なります。リールなどの動画制作は別途お見積り。', source='https://www.product-mp.com/service/instagram', basis='official-live-page-2026-12-04'),
}

# Supplied summaries supersede editorial examples for the same exact products.
# Broad service groups no longer advertise a single potentially misleading fee.
for _key in ('landing-page', 'corporate-website'):
    PRICING[_key] = public_price(_key)
PRICING['local-search'] = public_price('chikara-meo')

VISUAL_DATA = {
    'consulting': ('STRATEGY INTO ACTION', '課題を、実行計画へ。', ['課題を整理', '戦略を描く', '実行・改善'], ['現状と強み', '優先する施策', '進め方と役割']),
    'marketing': ('CONNECT WITH CUSTOMERS', '出会いから、相談まで。', ['知ってもらう', '魅力を伝える', '相談につなぐ'], ['広告・検索・SNS', 'Web・店舗情報', '予約・問い合わせ']),
    'creative': ('GIVE IDEAS A SHAPE', '価値が伝わる、体験へ。', ['言葉を整える', '表現をつくる', '体験をつなぐ'], ['コンセプト', 'Web・デザイン', '広告・ブランド']),
    'system-development': ('DESIGN HOW WORK FLOWS', '業務をつなぐ、仕組みへ。', ['情報を集める', '業務をつなぐ', '使いやすくする'], ['顧客・営業', '見積・請求', '管理・運用']),
    'ai-transformation': ('DESIGN BETTER WORK', '業務を、よりよく。', ['業務を整理', 'AI・システム導入', '運用・改善'], ['課題・優先順位', '設計・開発', '現場への定着']),
    'customer-contact': ('CONNECT EVERY CONVERSATION', '顧客との接点を、ひとつに。', ['声を受ける', '状況をつかむ', '次につなぐ'], ['電話・チャット', '相談・問い合わせ', '対応・フォロー']),
}


def graphic(slug, variant='section'):
    """An exact, code-native conceptual visual with useful text alternatives."""
    en, title, stages, outputs = VISUAL_DATA[slug]
    columns = ''.join(f'<div class="work-graphic-stage"><span class="work-stage-index">0{i}</span><strong>{escape(stage)}</strong><span>{escape(output)}</span></div>' for i, (stage, output) in enumerate(zip(stages, outputs), 1))
    if slug == 'consulting':
        centerpiece = '<div class="graphic-roadmap"><div><i></i><i></i><i></i></div><div><i></i><i></i></div><div><i></i><i></i><i></i></div><span>ISSUE</span><span>STRATEGY</span><span>ACTION</span></div>'
    elif slug == 'marketing':
        centerpiece = '<div class="graphic-discovery"><div class="graphic-search"><span></span><i></i></div><div class="graphic-result"><i></i><span></span><span></span></div><div class="graphic-route"><i></i><i></i><i></i></div><div class="graphic-action">CONTACT <b>↗</b></div></div>'
    elif slug == 'creative':
        centerpiece = '<div class="graphic-design"><div class="design-desktop"><i></i><div><span>MAKE<br>IT MATTER.</span><b></b></div><em></em><em></em></div><div class="design-phone"><i></i><b></b><em></em></div><div class="design-swatches"><i></i><i></i><i></i></div></div>'
    elif slug == 'system-development':
        centerpiece = '<div class="graphic-system"><div class="system-window"><span><i></i><i></i><i></i></span><div><b></b><em></em><em></em><em></em></div></div><div class="system-node node-one">CRM</div><div class="system-node node-two">WORKFLOW</div><div class="system-node node-three">DATA</div></div>'
    elif slug == 'ai-transformation':
        centerpiece = '<div class="graphic-system graphic-transformation"><div class="system-window"><span><i></i><i></i><i></i></span><div><b></b><em></em><em></em><em></em></div></div><div class="system-node node-one">AI</div><div class="system-node node-two">WORKFLOW</div><div class="system-node node-three">SYSTEM</div></div>'
    elif slug == 'customer-contact':
        centerpiece = '<div class="graphic-conversation"><div class="contact-orbit"></div><div class="contact-channel channel-phone"><span>↗</span><b>PHONE</b></div><div class="contact-channel channel-chat"><span>···</span><b>CHAT</b></div><div class="contact-channel channel-mail"><span><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 6 9 7 9-7"/></svg></span><b>MAIL</b></div></div>'
    else:
        centerpiece = '<div class="graphic-ai"><div class="ai-papers"><i></i><i></i><i></i></div><div class="ai-core"><span>AI</span><i></i></div><div class="ai-review"><b>✓</b><span>HUMAN<br>REVIEW</span></div><span class="ai-connector"></span></div>'
    return f'<figure class="work-graphic work-graphic-{slug} work-graphic-{variant}"><div class="work-graphic-top"><span>{escape(en)}</span><i aria-hidden="true">＋</i></div><div class="work-graphic-art" aria-hidden="true">{centerpiece}</div><figcaption><strong>{escape(title)}</strong><span>支援内容のイメージ</span></figcaption><div class="work-graphic-stages">{columns}</div></figure>'


def inquiry_link(label, classes='btn btn-primary', service=''):
    href = '/contact/' + ('?' + urlencode({'service': service}) if service else '')
    return f'<a class="{classes}" href="{escape(href)}">{escape(label)}<span class="outbound-icon" aria-hidden="true">↗</span></a>'


def hero_actions(slug):
    data = BUSINESS_OFFERS[slug]
    return '<div class="detail-hero-actions">' + inquiry_link(data['cta']['label'], service=slug) + '<a class="text-link" href="#plans">サービス・料金を見て選ぶ</a></div>'


def stories(slug):
    return overview_services(slug)


def consultation_bridge(slug):
    return '<aside class="consultation-bridge"><div><span class="eyebrow">START WITH A CONVERSATION</span><h2>どこから始めるかも、<wbr>一緒に考えます。</h2><p>ご相談内容が具体的になる前でも、お聞かせください。</p></div>' + inquiry_link('まずは相談してみる', 'btn btn-outline', service=slug) + '</aside>'


def plans(slug):
    if slug in CATALOGS:
        return pricing_catalog(slug)
    data = BUSINESS_OFFERS[slug]
    rows = []
    for offer in data['offers']:
        price = PRICING.get(offer['id'])
        if price:
            badge = '参考価格例 / MODEL CASE' if price['kind'] == 'model' else price['label']
            price_html = f'<span class="offer-price-label {price["kind"]}">{escape(badge)}</span><p class="offer-price"><strong>{price["amount"]}</strong><span>{escape(price["unit"])}</span></p><span class="offer-tax">{escape(price["tax"])}</span><p class="offer-price-scope">{escape(price["scope"])}</p><p class="offer-price-note">{escape(price["note"])}</p>'
            if price.get('source'):
                price_html += f'<a class="offer-source" href="{escape(price["source"])}" target="_blank" rel="noopener noreferrer">サービスの詳細を見る <span aria-hidden="true">↗</span></a>'
        else:
            price_html = '<span class="offer-price-label">CUSTOM PLAN</span><p class="offer-price custom"><strong>個別お見積り</strong></p><p class="offer-price-scope">課題・ご予算・社内体制に合わせて、<br>必要な支援範囲をご提案します。</p>'
        items = ''.join('<li>' + escape(x) + '</li>' for x in offer['deliverables'])
        marketing_plan = MARKETING_PLANS.get(offer['id'])
        plan_label = f'<p class="offer-plan-label">{escape(marketing_plan)}</p>' if marketing_plan and (not price or marketing_plan != price['label']) else ''
        thumbnail = offer_thumbnail(offer['id'], slug)
        rows.append(f'<article class="price-card" id="plan-{escape(offer["id"])}"><header class="price-card-heading">{thumbnail}<div><h3>{offer_name_html(offer["name"])}</h3>{plan_label}</div></header><div class="offer-commercial">{price_html}{inquiry_link(offer["cta"], service=offer["id"])}</div><details class="price-scope"><summary>含まれる支援内容</summary><ul>{items}</ul></details></article>')

    note = ''
    if any(PRICING.get(o['id'], {}).get('kind') == 'model' for o in data['offers']):
        note = '<aside class="price-model-note"><strong>参考価格例について</strong><p>記載の価格例は、支援範囲を想定したモデルケースです。正式な料金ではありません。ご要望・制作量・開発要件を確認のうえ、個別にお見積りします。</p></aside>'
    series_intro = f'<p class="pricing-series-label"><img src="/assets/offers/shukyaku-no-chikara-wordmark.svg" alt="集客のチカラ" width="140" height="24" loading="lazy">Web集客支援シリーズの{len(data["offers"])}つのプラン</p>' if slug == 'marketing' else ''
    grid_class = 'pricing-grid pricing-grid-four' if len(data['offers']) == 4 else 'pricing-grid'
    return f'<section class="detail-plans" id="plans" aria-labelledby="plans-title"><div class="detail-section-heading"><div><p class="eyebrow">SERVICES & PRICING</p><h2 id="plans-title">料金の目安。</h2></div><p>必要な支援から、ご予算に合わせて。<br>具体的な範囲は、ご相談のうえご提案します。</p></div>{series_intro}<div class="{grid_class}">{"".join(rows)}</div>{note}</section>'


def faq_and_cta(slug):
    data = BUSINESS_OFFERS[slug]
    faqs = ''.join(f'<details class="business-faq-item"><summary>{escape(f["question"])}</summary><p>{escape(f["answer"])}</p></details>' for f in data['faqs'])
    return '<section class="business-faq"><div><p class="eyebrow">BEFORE YOU START</p><h2>ご相談の前に。</h2></div><div>' + faqs + '</div></section>' + f'<section class="business-inquiry" aria-labelledby="business-inquiry-title"><div class="inquiry-watermark" aria-hidden="true">NEXT<br>STEP.</div><div class="business-inquiry-copy"><p class="eyebrow light">LET’S MOVE FORWARD</p><h2 id="business-inquiry-title">{escape(data["cta"]["title"])}</h2><p>課題がまとまっていなくても大丈夫です。ご予算や体制を伺い、進め方をご提案します。</p></div>{cta_stage("presenting")}<div class="business-inquiry-action">{inquiry_link(data["cta"]["label"], "btn btn-white", service=slug)}<p>フォームは24時間受付<br>内容を確認し、担当者よりご連絡します。</p><a class="inquiry-phone" href="tel:0359191170">03-5919-1170</a><span>お電話：平日 10:00–19:00</span></div></section>'


def business_detail(slug):
    related = marketing_related() if slug == 'marketing' else ''
    return stories(slug) + plans(slug) + related + consultation_entry(slug) + faq_and_cta(slug)
