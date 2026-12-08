"""Concrete services first, with examples directly beneath each summary."""
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode

from business_offers import BUSINESS_OFFERS
from service_visuals import offer_thumbnail, offer_name_html, MARKETING_PLANS
from service_catalog import needs_navigation, example_products


SUMMARIES = json.loads((Path(__file__).resolve().parents[1] / 'content/service-summaries.json').read_text(encoding='utf-8'))

PHOTOS = {
    'strategy-planning': ('detail-consulting.webp', '現場の課題と実行計画を整理する場面のイメージ'),
    'web-ad-management': ('detail-marketing.webp', '広告の数値と配信内容を確認する場面のイメージ'),
    'marketing-advisor': ('service-advisor.webp', 'オンラインで集客施策を相談する場面のイメージ'),
    'local-search': ('service-meo.webp', '店舗の情報と来店導線を確認する場面のイメージ'),
    'brand-creative': ('detail-creative.webp', '色やデザインを組み合わせてブランド表現を整える場面のイメージ'),
    'business-system': ('detail-system.webp', '業務で使うシステムを確認する場面のイメージ'),
    'ai-implementation': ('detail-ai.webp', 'AIの出力と元の資料を照らし合わせる場面のイメージ'),
}


def overview_services(slug):
    data = BUSINESS_OFFERS[slug]
    area = SUMMARIES['areas'][slug]
    jump = ''.join(f'<a href="#service-{escape(o["id"])}">{escape(o["name"])}</a>' for o in data['offers'])
    items = []
    for offer in data['offers']:
        key = offer['id']
        entry = SUMMARIES['services'].get(key, {})
        # New rows imported from the editable price sheet can render before
        # custom overview copy or a case sample has been added.
        summary = {
            'promise': entry.get('promise') or offer['for'],
            'summary': entry.get('summary') or offer['description'],
            'actions': entry.get('actions') or offer['deliverables'][:3],
        }
        if key == 'instagram-management':
            visual = '<div class="instagram-service-visual"><div class="instagram-service-caption"><span>INSTAGRAM</span><strong>企画から、<br>投稿まで。</strong><ol><li>投稿を企画</li><li>画像・文章を制作</li><li>継続して発信</li></ol></div><img src="/assets/offers/instagram-phone.png" alt="Instagramの投稿一覧を表示したスマートフォンのイメージ" width="175" height="353" loading="lazy" decoding="async"></div>'
            visual_class = ' service-feature-instagram'
        elif key in PHOTOS:
            filename, alt = PHOTOS[key]
            visual = f'<img src="/assets/generated/{filename}" alt="{escape(alt)}" width="1536" height="1024" loading="lazy" decoding="async">'
            visual_class = ' service-feature-photo'
        else:
            visual = offer_thumbnail(key, slug)
            visual_class = ' service-feature-art'
        image_note = 'サービスロゴ' if key == 'ma-gear' else '支援内容のイメージ'
        actions = ''.join(f'<li>{escape(item)}</li>' for item in summary['actions'])
        concrete_services = example_products(key) or f'<ul class="service-feature-actions-list">{actions}</ul>'
        series = f'<p class="service-feature-plan">集客のチカラ / {escape(MARKETING_PLANS[key])}</p>' if key in MARKETING_PLANS else ''
        legacy_anchor = '<span id="local-search" class="service-anchor" aria-hidden="true"></span>' if key == 'local-search' else ''
        contact = '/contact/?' + urlencode({'service': key})
        items.append(f'''<article class="service-feature-block" id="service-{escape(key)}" aria-labelledby="service-{escape(key)}-title">
          {legacy_anchor}<div class="service-feature-summary">
            <figure class="service-feature-visual{visual_class}">{visual}<figcaption>{image_note}</figcaption></figure>
            <div class="service-feature-copy">
              <p class="eyebrow">{escape(offer['eyebrow'])}</p>
              <h2 id="service-{escape(key)}-title">{offer_name_html(offer['name'])}</h2>{series}
              <p class="service-feature-promise">{escape(summary['promise'])}</p>
              <p class="service-feature-intro">{escape(summary['summary'])}</p>
              {concrete_services}
            </div>
          </div>
          <div class="service-feature-cta"><a class="btn btn-primary" href="{escape(contact)}">{escape(offer['cta'])}</a><a class="text-link" href="#plan-{escape(key)}">料金・支援範囲を見る</a></div>
        </article>''')
    related = '<aside class="service-related-note"><p>電話・チャット・メールの対応を、自社で運用したい方へ。</p><a class="text-link" href="/service/#operations">顧客対応の内製化支援を見る</a></aside>' if slug == 'marketing' else ''
    quick_class = 'service-quick-links service-quick-links-four' if len(data['offers']) == 4 else 'service-quick-links'
    return f'''<section class="service-overview" id="service-overview" aria-labelledby="service-overview-title">
      <div class="service-overview-heading"><div><p class="eyebrow">WHAT WE DO</p><h2 id="service-overview-title">{escape(area['question'])}</h2></div><p>{escape(area['answer'])}</p></div>
      {needs_navigation(slug) or f'<nav class="{quick_class}" aria-label="このページで紹介するサービス">{jump}</nav>'}
      <div class="service-feature-list">{''.join(items)}</div>{related}
    </section>'''
