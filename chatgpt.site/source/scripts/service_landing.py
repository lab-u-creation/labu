"""Service LPs: concrete scope, visible work examples and contextual inquiries.

Prices stay in the existing catalogue. Examples are explicitly illustrative;
none of the sample work or metrics is represented as an actual client result.
"""
from html import escape
import json
import re
from pathlib import Path

from business_detail_ui import PRICING
from business_offers import BUSINESS_OFFERS
from contact_content import contact_form
from lp_stage import service_stage

ROOT = Path(__file__).resolve().parents[1]
CONTENT = json.loads((ROOT / 'content/service-landing-pages.json').read_text(encoding='utf-8'))
OFFERS = {offer['id']: offer for group in BUSINESS_OFFERS.values() for offer in group['offers']}
VISUALS = {
    'consulting': {'photo': 'detail-consulting', 'pose': 'confident', 'alt': '経営課題と実行する施策を整理する打ち合わせのイメージ'},
    'creative': {'photo': 'detail-creative', 'pose': 'okay', 'alt': '写真と配色からブランドの表現を考える制作現場のイメージ'},
    'inbound': {'photo': 'customer-support', 'pose': 'guide', 'alt': 'お客様の問い合わせに対応するサポート窓口のイメージ'},
    'outbound': {'photo': 'service-outbound', 'pose': 'pointing', 'alt': '営業の対話と次のアクションを整理する現場のイメージ'},
}
SCENARIO_VISUALS = {
    'inbound': {'photo': 'service-inhouse', 'alt': '電話対応と記録を行うために整えた受付デスクのイメージ'},
    'outbound': {'photo': 'service-advisor', 'alt': '初回のご案内から担当者との商談につなぐオンライン対話のイメージ'},
}


def e(value):
    return escape(str(value), quote=True)


def lines(value):
    return '<br>'.join(e(part) for part in value.split('\n'))


def heading(eyebrow, title, lead=''):
    lead_html = f'<p>{e(lead)}</p>' if lead else ''
    return f'<div class="lp-heading" data-lp-reveal><p class="lp-eyebrow">{e(eyebrow)}</p><h2>{lines(title)}</h2>{lead_html}</div>'


def inquiry_button(label, classes='btn btn-primary', portrait=True):
    mark = ' data-towa-cta' if portrait else ''
    return f'<a class="{e(classes)}" href="#inquiry-start"{mark}>{e(label)}</a>'


def hero(slug, data):
    v, d = VISUALS[slug], data['hero']
    w, h = (773, 1024) if v['pose'] == 'guide' else (880, 1168)
    title = ''.join(f'<span class="{("lp-title-accent" if i == len(d["lines"]) - 1 else "lp-title-line")}">{e(line)}</span>' for i, line in enumerate(d['lines']))
    tags = ''.join(f'<li>{e(tag)}</li>' for tag in d['tags'])
    promises = ''.join(f'<p>{e(item)}</p>' for item in data['promise'])
    split_word = {'consulting': 'コンサルティング', 'outbound': 'フォロー支援'}.get(slug)
    label_parts = [d['service_label']]
    if split_word and split_word in d['service_label']:
        before, word, after = d['service_label'].partition(split_word)
        label_parts = [before, word + after]
    service_label = ''.join(f'<span>{e(part)}</span>' for part in label_parts if part)
    return f'''<section class="lp-hero" aria-labelledby="lp-title">
      <div class="lp-wrap">
        <nav class="lp-breadcrumbs" aria-label="パンくずリスト"><a href="/">ホーム</a><span aria-hidden="true">/</span><a href="/service/">サービス</a><span aria-hidden="true">/</span><span>{e(data['name'])}</span></nav>
        <div class="lp-hero-grid">
          <div class="lp-hero-copy">
            <p class="lp-eyebrow">{e(data['eyebrow'])}</p>
            <p class="lp-service-name">{service_label}</p>
            <h1 id="lp-title">{title}</h1>
            <p class="lp-hero-lead">{e(d['lead'])}</p>
            <ul class="lp-tags" aria-label="主な支援内容">{tags}</ul>
            <div class="lp-hero-actions">{inquiry_button(d['cta'])}<a class="lp-text-link" href="#lp-services">支援内容を見る</a></div>
            <p class="lp-hero-note">{e(d['note'])}</p>
          </div>
          <div class="lp-hero-visual">
            {service_stage(slug)}
            <div class="lp-hero-guide">
              <figure class="lp-guide-portrait"><img src="/assets/towa/{e(v['pose'])}.webp" alt="LAB.UのAI広報担当トワ" width="{w}" height="{h}" decoding="async"></figure>
              <p class="lp-guide-message"><small>AI広報担当 トワ</small><strong>{e(data['cta']['towa_line'])}</strong></p>
            </div>
          </div>
        </div>
      </div>
    </section>
    <div class="lp-promise-band"><div class="lp-wrap">{promises}</div></div>
    <nav class="lp-jump-nav" aria-label="このサービスのご案内"><div class="lp-wrap"><a href="#lp-services">任せられること</a><a href="#lp-pricing">料金・ご依頼範囲</a><a href="#lp-faq">よくある質問</a></div></nav>'''


def problems(data):
    d = data['problems']
    items = ''.join(f'<article data-lp-reveal><p class="lp-problem-before">{e(item)}</p><span class="lp-problem-divider" aria-hidden="true"></span><h3>{e(d["answers"][i])}</h3></article>' for i, item in enumerate(d['items']))
    return f'<section class="lp-section lp-problems"><div class="lp-wrap">{heading("YOUR CHALLENGE", d["title"])}<div class="lp-problem-grid">{items}</div></div></section>'


def solution(data):
    d = data['solution']
    features = []
    for feature in d['features']:
        items = ''.join(f'<li>{e(item)}</li>' for item in feature['items'])
        output_rows = ''.join(f'<div><dt>{e(row["label"])}</dt><dd>{e(row["value"])}</dd></div>' for row in feature['output_rows'])
        features.append(f'''<article class="lp-feature" data-lp-reveal>
          <div class="lp-feature-copy"><p class="lp-feature-kicker">ご依頼いただけること</p><h3>{e(feature['title'])}</h3><p>{e(feature['body'])}</p><ul>{items}</ul></div>
          <div class="lp-output-sheet"><p class="lp-output-label">{e(feature['output_label'])}</p><h4>{e(feature['output_title'])}</h4><dl>{output_rows}</dl><p class="lp-output-note">支援内容のイメージです。実施・納品範囲はご相談のうえ決定します。</p></div>
        </article>''')
    return f'<section class="lp-section lp-solution" id="lp-services"><div class="lp-wrap">{heading(d["eyebrow"], d["title"], d["lead"])}<div class="lp-feature-list">{"".join(features)}</div></div></section>'


def trust(slug, data):
    d, v = data['trust'], VISUALS[slug]
    points = ''.join(f'<article data-lp-reveal><h3>{e(item["title"])}</h3><p>{e(item["body"])}</p></article>' for item in d['points'])
    return f'''<section class="lp-section lp-trust"><div class="lp-wrap">
      {heading('WHY LAB.U', d['title'], d['body'])}
      <div class="lp-trust-grid"><figure data-lp-reveal><img src="/assets/generated/{e(v['photo'])}.webp" alt="{e(v['alt'])}" width="1536" height="1024" loading="lazy" decoding="async"><figcaption>支援・制作現場のイメージ</figcaption></figure><div class="lp-trust-points">{points}</div></div>
    </div></section>'''


def bridge(data):
    d = data['cta']
    return f'''<section class="lp-bridge" aria-label="サービスについて相談する"><div class="lp-wrap">
      <div class="lp-bridge-copy" data-lp-reveal><p class="lp-eyebrow">LET’S MOVE FORWARD.</p><h2>{lines(d['title'])}</h2><p>{e(d['towa_line'])}</p></div>
      <div class="lp-bridge-action">{inquiry_button(d['label'], 'btn btn-white', False)}<small>任せる範囲・進め方・費用をご相談いただけます。</small></div>
      <div class="lp-bridge-towa" aria-hidden="true"><img src="/assets/towa/presenting.webp" alt="" width="880" height="1168" loading="lazy" decoding="async"><span>AI広報担当 トワ</span></div>
    </div></section>'''



def pricing(data):
    d, rows = data['pricing'], []
    for offer_id in d['offer_ids']:
        offer, price = OFFERS[offer_id], PRICING.get(offer_id)
        if price:
            kind = '参考価格例' if price['kind'] == 'model' else price['label']
            value = f'<span class="lp-price-kind">{e(kind)}</span><p><strong>{e(price["amount"])}</strong><span>{e(price["unit"])}</span></p><small>{e(price["tax"])}</small><p class="lp-price-note">{e(price["scope"])}<br>{e(price["note"])}</p>'
        else:
            value = '<span class="lp-price-kind">ご相談内容に合わせて</span><p><strong>個別お見積り</strong></p><p class="lp-price-note">必要な支援の範囲・期間を伺い、ご提案します。</p>'
        rows.append(f'<article class="lp-price-row" data-lp-reveal><div class="lp-price-copy"><h3>{e(offer["name"])}</h3><p>{e(offer["for"])}</p></div><div class="lp-price-value">{value}</div></article>')
    if not rows:
        rows.append(f'<article class="lp-price-row" data-lp-reveal><div class="lp-price-copy"><h3>{e(data["name"])}</h3><p>任せる内容と必要な体制を、ご相談のうえ整理します。</p></div><div class="lp-price-value"><span class="lp-price-kind">ご相談内容に合わせて</span><p><strong>個別お見積り</strong></p><p class="lp-price-note">対応範囲・件数・時間帯・運用方法を確認してご提案します。</p></div></article>')
    factors = ''.join(f'<li>{e(item)}</li>' for item in d['factors'])
    return f'''<section class="lp-section lp-pricing" id="lp-pricing"><div class="lp-wrap">
      {heading('SCOPE & PRICING', d['title'], d['lead'])}<div class="lp-price-list">{''.join(rows)}</div><p class="lp-pricing-note">{e(d['note'])}</p>
      <div class="lp-pricing-intro"><p>お見積り時に確認すること</p><ul class="lp-price-factors">{factors}</ul></div>
      <div class="lp-section-action">{inquiry_button('支援範囲・見積りを相談する')}</div>
    </div></section>'''


def process(data):
    labels = ['ご相談', 'ご提案・すり合わせ', '支援の実施', '確認・次のアクション']
    steps = ''.join(f'<article data-lp-reveal><p class="lp-step-label">{labels[i]}</p><h3>{e(step["title"])}</h3><p>{e(step["body"])}</p></article>' for i, step in enumerate(data['process']))
    return f'<section class="lp-section lp-process"><div class="lp-wrap">{heading("HOW WE WORK", "何から始めるかも、\n一緒に整理します。", "ご相談の時点で、依頼内容が決まっていなくても大丈夫です。")}<div class="lp-process-grid">{steps}</div></div></section>'


def faq(data):
    items = ''.join(f'<details><summary>{e(item["question"])}</summary><p>{e(item["answer"])}</p></details>' for item in data['faqs'])
    return f'<section class="lp-section lp-faq" id="lp-faq"><div class="lp-wrap lp-faq-grid">{heading("FAQ", "ご相談の前に。", "気になることを、先に解消。")}<div class="lp-faq-list">{items}</div></div></section>'


def inquiry(slug, data):
    business = slug if slug in ('consulting', 'creative') else 'marketing'
    contexts = {
        'consulting': '例：売上の伸び悩みについて、課題整理から実行支援まで相談したいです。',
        'creative': '例：サービス紹介のLPを新しく制作したいです。構成とデザインから相談したいです。',
        'inbound': '例：店舗への予約や問い合わせの電話対応をお願いしたいです。対応内容と時間帯から相談したいです。',
        'outbound': '例：営業先へのご案内と、その後のフォロー体制について相談したいです。',
    }
    form = contact_form({'service_id': data['service_id'], 'name': data['name'], 'business': business, 'placeholder': contexts[slug]})
    points = '<ul class="inquiry-guide-points">' + ''.join(f'<li>{e(item)}</li>' for item in data['inquiry_points']) + '</ul>'
    form = re.sub(r'<ul class="inquiry-guide-points">.*?</ul>', points, form, count=1, flags=re.S)
    return f'<section class="lp-section lp-contact" id="lp-contact"><div class="lp-wrap">{heading("LET’S TALK", "この仕事、任せられる？\nそのひと言から。", data["cta"]["body"])}{form}</div></section>'


def landing_content(slug, data):
    content = hero(slug, data) + problems(data) + solution(data) + trust(slug, data) + bridge(data)
    content += pricing(data) + process(data) + faq(data) + inquiry(slug, data)
    sticky = f'<aside class="lp-sticky-cta is-hidden" aria-label="このサービスのお問い合わせ" inert aria-hidden="true"><div class="lp-wrap"><div class="lp-sticky-copy"><strong>{e(data["name"])}</strong><span>任せる範囲・進め方・費用をご相談</span></div>{inquiry_button(data["hero"]["cta"])}</div></aside>'
    return f'<div class="service-landing lp-{e(slug)}">{content}</div>{sticky}'


def landing_pages():
    return {data['route']: {'title': data['name'], 'section': 'service-lp', 'layout': 'landing', 'description': data['hero']['lead'], 'content': landing_content(slug, data)} for slug, data in CONTENT['pages'].items()}
