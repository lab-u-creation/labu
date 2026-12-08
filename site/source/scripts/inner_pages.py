"""Build the redesigned corporate content pages from the preserved source inventory.

Outputs static content fragments; layout, shared navigation and styles are owned
by the outer site builder. Run with the installed primary Python runtime (lxml).
"""
from __future__ import annotations

import copy
import html as h
import json
import re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from lxml import html as lh
from business_content import AREAS, detail_content
from business_labels import area_title_html
from business_detail_ui import business_detail, graphic, hero_actions
from service_content import service_catalog
from business_hero import business_towa_hero
from visual_sections import business_masthead, business_map, business_strengths
from service_catalog import overview_service_links
from company_copy import MISSION_TITLE, MISSION_PARAGRAPHS, VALUE_TITLE, VALUE_PARAGRAPHS, MESSAGE_TITLE, MESSAGE_PARAGRAPHS
from contact_content import contact_form, contact_hero_actions

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'content/source-inventory.json'
ORIGIN = 'https://labu.co.jp'
LIVE_SERVICE_PATHS = {'/rpa', '/rpa/', '/souginochikara', '/souginochikara/'}
SPECIAL_ASSETS = {
    'スクリーンショット-2022-02-09-17.04.36.png': 'ed82febf.png',
    'スクリーンショット-2022-02-09-17.04.36-300x200.png': 'fc69e1b4.png',
}


def esc(value):
    return h.escape(str(value), quote=True)


def asset(url):
    name = unquote(urlsplit(urljoin(ORIGIN, url)).path.rsplit('/', 1)[-1])
    return '/assets/source/' + SPECIAL_ASSETS.get(name, name)


def local_link(url):
    if not url or url.startswith(('#', 'tel:', 'mailto:')):
        return url
    u = urlsplit(urljoin(ORIGIN, url))
    if u.hostname in {'labu.co.jp', 'www.labu.co.jp'}:
        if u.path in LIVE_SERVICE_PATHS or u.path.startswith('/wp-content/'):
            return 'https://labu.co.jp' + u.path + ('?' + u.query if u.query else '') + ('#' + u.fragment if u.fragment else '')
        return u.path + ('?' + u.query if u.query else '') + ('#' + u.fragment if u.fragment else '')
    return url


def serialize(node):
    return lh.tostring(node, encoding='unicode', method='html', with_tail=False)


def sanitize(source_html, *, keep_images=True):
    """Remove legacy presentation and scripts while keeping the complete text."""
    root = lh.fragment_fromstring(source_html or '<div></div>', create_parent='div')
    for node in list(root.iterdescendants()):
        if not isinstance(node.tag, str):
            node.getparent().remove(node)
            continue
        cls = node.get('class', '')
        if node.tag in {'script', 'style', 'noscript', 'form', 'button', 'input', 'textarea', 'nav'} or any(x in cls for x in ['veu_pageList_ancestor', 'wp-block-spacer', 'icon-bottom']):
            node.drop_tree()
    allowed = {'p', 'a', 'strong', 'em', 'b', 'i', 'u', 'br', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'figure', 'figcaption', 'img', 'blockquote', 'hr', 'sup', 'sub', 'span'}
    for node in list(root.iterdescendants()):
        if not isinstance(node.tag, str) or node.getparent() is None:
            continue
        old = dict(node.attrib)
        node.attrib.clear()
        if old.get('id'):
            node.set('id', old['id'])
        if node.tag == 'a':
            href = local_link(old.get('href', ''))
            if not href or href.startswith('javascript:'):
                node.drop_tag()
                continue
            node.set('href', href)
            if href.startswith('http'):
                node.set('target', '_blank')
                node.set('rel', 'noopener noreferrer')
        if node.tag == 'img':
            src = old.get('src', '')
            name = unquote(urlsplit(src).path.rsplit('/', 1)[-1])
            if not keep_images or not src or name.startswith(('fig_decoration_', 'btn_', 'pic_human_')) or name in {'bg-sample.jpg'}:
                node.drop_tree()
                continue
            node.set('src', asset(src))
            node.set('alt', old.get('alt', ''))
            node.set('loading', 'lazy')
            node.set('decoding', 'async')
            node.set('class', 'content-image')
        if node.tag == 'table':
            node.set('class', 'company-table')
            for tr in node.xpath('.//tr'):
                cells = tr.xpath('./td')
                if len(cells) > 1:
                    cells[0].tag = 'th'
                    cells[0].set('scope', 'row')
        if node.tag in {'td', 'th'}:
            for name in ('colspan', 'rowspan', 'scope'):
                if old.get(name):
                    node.set(name, old[name])
        if node.tag in {'h5', 'h6'}:
            node.tag = 'h3'
        if node.tag not in allowed:
            node.drop_tag()
    for node in list(root.xpath('.//p | .//figure | .//span | .//a')):
        if node.getparent() is not None and not node.text_content().strip() and not node.xpath('.//img | .//br'):
            node.drop_tree()
    return ''.join(serialize(x) for x in root)


def paragraphs(lines):
    return ''.join('<p>' + esc(x) + '</p>' for x in lines if x.strip())


def section(title, content, *, en='', ident='', extra=''):
    return f'<section class="content-section {extra}"{(" id=" + chr(34) + esc(ident) + chr(34)) if ident else ""}>' + (f'<p class="eyebrow">{esc(en)}</p>' if en else '') + f'<h2 class="section-title">{title}</h2>{content}</section>'


def page(title, en, intro, content, section_name):
    return {'title': title, 'en': en, 'intro': intro, 'content': content, 'section': section_name}


def business_nav(current=''):
    links = []
    for area in AREAS:
        active = area['slug'] == current
        links.append(f'<a class="filter-button{(" active") if active else ""}" href="/business/{area["slug"]}/"{(" aria-current=" + chr(34) + "page" + chr(34)) if active else ""}><span>{area_title_html(area["title"])}</span></a>')
    return '<nav class="filter-row business-nav" aria-label="事業案内">' + ''.join(links) + '</nav>'


def build_company(data):
    source = data[ORIGIN + '/mission/']
    raw = lh.fragment_fromstring(source['entry_html'], create_parent='div')
    table = raw.xpath('.//table')[0]
    business_scopes = {
        'consulting': '経営・事業・営業戦略、課題分析、新規事業・店舗開発、現場改善の支援',
        'marketing': '市場・顧客分析、集客・広告戦略、Web広告運用、PR・ブランディングの支援',
        'creative': '事業の価値を伝えるWebサイト・LP・広告の設計、デザイン、制作',
        'ai-transformation': '業務の棚卸しと改善、AI活用・DXの設計、業務システムの導入・開発、現場での運用定着の支援',
    }
    # The owner has revised the business portfolio. All other profile cells
    # retain their original contents, including legal name, address and capital.
    for row in table.xpath('.//tr'):
        cells = row.xpath('./th | ./td')
        if len(cells) > 1 and cells[0].text_content().strip() == '事業内容':
            cell = cells[-1]
            cell.text = None
            for child in list(cell):
                cell.remove(child)
            for area in AREAS:
                fragment = '<p><strong>' + area_title_html(area['title']) + '</strong><br>' + esc(business_scopes[area['slug']]) + '</p>'
                cell.append(lh.fragment_fromstring(fragment))
            for additional_scope, description in (
                ('店舗開発・運営', 'サービス業店舗の開発・運営・支援'),
                ('ECサイトの構築・運営（古物商免許取得済み）', 'ECサイトの開発・運営・支援'),
            ):
                cell.append(lh.fragment_fromstring('<p><strong>' + esc(additional_scope) + '</strong><br>' + esc(description) + '</p>'))
    company_table = sanitize(serialize(table), keep_images=False)
    iframe = raw.xpath('.//iframe')
    access = '<p>東京都渋谷区千駄ヶ谷5‐16‐11<br>L’tia OFFICE YOYOGI 6F</p>'
    if iframe:
        access += f'<iframe class="access-map" src="{esc(iframe[0].get("src"))}" title="LAB.U 本社所在地の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>'
    access += '<a class="btn btn-outline" href="https://www.google.com/maps/search/?api=1&amp;query=東京都渋谷区千駄ヶ谷5-16-11" target="_blank" rel="noopener noreferrer">Google マップで見る</a>'
    jump = '<nav class="filter-row" aria-label="会社案内の目次"><a class="filter-button" href="#mission">使命</a><a class="filter-button" href="#sec4">価値</a><a class="filter-button" href="#sec2">ご挨拶</a><a class="filter-button" href="#summary">会社概要</a><a class="filter-button" href="#sec5">アクセス</a></nav>'
    content = jump
    content += section(MISSION_TITLE, '<div class="prose">' + paragraphs(MISSION_PARAGRAPHS) + '</div><figure class="principle-visual" data-parallax><img src="/assets/labu-portal.webp" alt="新しい可能性をひらく、青い扉のブランドビジュアル" width="1536" height="1024" loading="lazy"></figure>', en='MISSION', ident='mission', extra='company-principle')
    content += section(esc(VALUE_TITLE), '<div class="prose">' + paragraphs(VALUE_PARAGRAPHS) + '</div><div class="company-value-words" aria-hidden="true"><div>EXPLORE.<span>探求する</span></div><div>IMAGINE.<span>想像する</span></div><div>CREATE.<span>創造する</span></div></div>', en='VALUE', ident='sec4', extra='company-principle')
    message_intro = '<div class="company-message-intro"><p>課題の前で、ともに考え、ともに動く。<br>私たちは、解決に情熱を注ぐプロフェッショナル集団です。</p><p>経営と現場の声を聞き、マーケティングの視点と専門性を持ち寄る。戦略を描き、実行と改善まで向き合います。</p></div>'
    message_detail = '<details class="company-message-details"><summary>代表メッセージを読む</summary><div class="prose">' + paragraphs(MESSAGE_PARAGRAPHS) + '<div class="signature"><img src="/assets/source/pic_signature.png" alt="Yuki" width="150" height="106" loading="lazy"></div></div></details>'
    content += section(esc(MESSAGE_TITLE), message_intro + message_detail, en='MESSAGE', ident='sec2')
    content += section('会社概要', '<div class="company-brand company-logo-frame"><img src="/assets/labu-logo-official.webp" alt="株式会社LAB.U" width="800" height="800" loading="lazy"></div><div id="sec3">' + company_table + '</div><a class="btn btn-outline" href="/business/">事業案内を見る</a>', en='COMPANY PROFILE', ident='summary')
    content += section('アクセス', access, en='ACCESS', ident='sec5')
    return page('会社案内', 'ABOUT US', 'マーケティングと実行に強い、総合コンサルティング企業。', content, 'company')


def build_business(data):
    pages = {}
    features = []
    for index, area in enumerate(AREAS, start=1):
        slug, title, en = area['slug'], area['title'], area['en']
        lead, desc, visual = area['lead'], area['desc'], area['image']
        chips = '<ul class="capability-tags">' + ''.join(f'<li>{esc(topic)}</li>' for topic in area['topics']) + '</ul>'
        features.append(
            ('<span id="system-development" class="service-anchor" aria-hidden="true"></span>' if slug == 'ai-transformation' else '') + f'<article class="business-feature business-feature-{slug}" id="{slug}">'
            f'<div class="business-feature-visual">{graphic(slug, "overview")}</div>'
            f'<div class="business-feature-copy"><span class="business-feature-index" aria-hidden="true">{index:02d}</span><p class="eyebrow business-feature-en">{esc(en)}</p><h3>{area_title_html(title)}</h3><p class="business-feature-lead">{esc(lead)}</p><p class="business-feature-description">{esc(desc)}</p>{chips}{overview_service_links(slug)}<a class="btn btn-outline" href="/business/{slug}/">サービス・料金を詳しく見る</a></div></article>'
        )
        content = business_nav(slug) + business_detail(slug)
        related = '<ul class="related-business-links">' + ''.join(f'<li><a href="/business/{other["slug"]}/">{area_title_html(other["title"])}</a></li>' for other in AREAS if other['slug'] != slug) + '</ul>'
        content += section('課題に合わせて組み合わせる専門領域', related, en='RELATED EXPERTISE', extra='related-businesses')
        content += '<div class="detail-related-service"><a class="text-link" href="/service/">サービス一覧を見る</a></div>'
        from service_summary_ui import SUMMARIES
        pages[f'/business/{slug}/'] = page(title, en, SUMMARIES['areas'][slug]['lead'], content, 'business')
        pages[f'/business/{slug}/']['hero_html'] = business_towa_hero(area, SUMMARIES['areas'][slug]['lead'], hero_actions(slug), graphic(slug, 'hero'))
    overview_content = business_map() + business_strengths() + f'<section class="business-areas" aria-labelledby="business-areas-title"><div class="section-heading"><div><p class="eyebrow">OUR BUSINESS AREAS</p><h2 id="business-areas-title">経営の課題に、<br>{len(AREAS)}つの専門性を。</h2></div><p class="section-summary">課題を整理し、戦略を描く。<br>マーケティングと現場での実行を中心に、<br>必要な専門性を組み合わせます。</p></div>' + ''.join(features) + '</section>'
    pages['/business/'] = page('事業案内', 'OUR BUSINESS', f'経営・事業の課題整理から、集客・営業・現場改善の実行まで。マーケティングを軸に{len(AREAS)}つの専門領域を組み合わせ、課題解決に伴走します。', overview_content, 'business')
    pages['/business/']['hero_html'] = business_masthead()
    return pages



def build_services():
    return page('サービス案内', 'OUR SERVICES', '経営課題、集客、制作、M&A、顧客対応の内製化。いま必要な支援から選べます。', service_catalog(), 'service')


def build_recruit(data):
    # Explicit owner instruction, 2026-12-01: no current openings. Historical
    # vacancies remain only in the research inventory, never in public output.
    content = '<section class="content-section recruitment-status"><p class="eyebrow">RECRUITMENT STATUS</p><h2 class="section-title">現在、募集中の職種は<span class="no-wrap">ありません。</span></h2><div class="prose"><p>LAB.Uの採用情報にご関心をお寄せいただき、ありがとうございます。</p><p>募集を再開する際は、こちらのページでお知らせいたします。</p></div><div class="recruitment-links"><a class="btn btn-primary" href="/mission/">LAB.Uについて知る</a><a class="btn btn-outline" href="/business/">事業案内を見る</a></div></section>'
    return page('採用案内', 'CAREERS', '課題の先にある可能性を見つけ、現場から変化をつくる。', content, 'recruit')


def title_of(item):
    return item['title'].removesuffix(' - 株式会社LAB.U').strip()


def dates_of(item):
    dates = re.findall(r'\d{4}年\d{1,2}月\d{1,2}日', item.get('main_text', ''))
    return (dates[0] if dates else '', dates[1] if len(dates) > 1 else '')


def date_iso(japanese):
    m = re.match(r'(\d+)年(\d+)月(\d+)日', japanese)
    return f'{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}' if m else ''


def category_of(item):
    title = title_of(item)
    if 'DX' in title or '経費' in title:
        return '業務改善', 'operations'
    if 'Webサイト' in title:
        return '制作・開発', 'creative'
    return '集客・マーケティング', 'marketing'


def article_card(item):
    title = title_of(item)
    route = urlsplit(item['url']).path
    date, _ = dates_of(item)
    category, key = category_of(item)
    image = item.get('images', [{}])[0].get('src', '') if item.get('images') else ''
    visual = f'<img src="{esc(asset(image))}" alt="" loading="lazy">' if image else '<span>LAB.U</span>'
    return f'<article class="article-card" data-category="{key}"><a href="{esc(route)}" class="article-visual">{visual}</a><div class="article-copy"><div class="article-meta"><time datetime="{date_iso(date)}">{esc(date)}</time><span class="tag">{esc(category)}</span></div><h2><a href="{esc(route)}">{esc(title)}</a></h2><a class="text-link" href="{esc(route)}">記事を読む</a></div></article>'


def build_articles(data):
    pages = {}
    items = [v for k, v in data.items() if re.search(r'/20\d\d/\d\d/\d\d/', k)]
    items.sort(key=lambda item: date_iso(dates_of(item)[0]), reverse=True)
    filters = '<div class="filter-row" role="group" aria-label="コラムの絞り込み">' + ''.join(f'<button class="filter-button{(" active") if key == "all" else ""}" type="button" data-filter="{key}" aria-pressed="{str(key == "all").lower()}">{label}</button>' for key, label in [('all', 'すべて'), ('marketing', '集客・マーケティング'), ('operations', '業務改善'), ('creative', '制作・開発')]) + '</div>'
    pages['/column/'] = page('LAB.U コラム', 'INSIGHTS', '経営と現場の課題を考える、ビジネスのヒントを。集客・マーケティング、Web活用、業務改善の視点をお届けします。', filters + '<div class="article-grid">' + ''.join(article_card(item) for item in items) + '</div>', 'column')
    for item in items:
        date, updated = dates_of(item)
        category, _ = category_of(item)
        meta = f'<div class="article-meta"><time datetime="{date_iso(date)}">公開日：{esc(date)}</time>' + (f'<span>最終更新：{esc(updated)}</span>' if updated else '') + f'<span class="tag">{esc(category)}</span><span>LAB.U</span></div>'
        content = meta + '<article class="article-body prose">' + sanitize(item['entry_html']) + '</article><div class="article-back"><a class="btn btn-outline" href="/column/">コラム一覧に戻る</a><a class="text-link" href="/contact/">LAB.Uに相談する</a></div>'
        pages[urlsplit(item['url']).path] = page(title_of(item), 'LAB.U INSIGHTS', '', content, 'column')
    from column_content import column_pages
    pages.update(column_pages(items))
    return pages


def build_news(data):
    pages = {}
    items = [v for k, v in data.items() if urlsplit(k).path.startswith('/news/') and urlsplit(k).path != '/news/']
    items.sort(key=lambda item: date_iso(dates_of(item)[0]), reverse=True)
    listing = '<div class="news-list">'
    for item in items:
        route = urlsplit(item['url']).path
        date, updated = dates_of(item)
        title = title_of(item)
        listing += f'<a class="news-item" href="{esc(route)}"><time datetime="{date_iso(date)}">{esc(date)}</time><span class="tag">お知らせ</span><strong>{esc(title)}</strong></a>'
        meta = f'<div class="article-meta"><time datetime="{date_iso(date)}">公開日：{esc(date)}</time>' + (f'<span>最終更新：{esc(updated)}</span>' if updated else '') + '</div>'
        body = sanitize(item['entry_html'], keep_images=False)
        if not re.sub('<[^>]*>', '', body).strip():
            body = '<p>サイト情報を更新しました。</p>'
        note = '<p class="info-note">こちらは公開当時のお知らせです。現在の所在地・電話番号は<a href="/mission/#summary">会社概要</a>をご確認ください。</p>' if '本社移転' in title else ''
        content = meta + '<article class="article-body prose">' + body + note + '</article><a class="btn btn-outline" href="/news/">お知らせ一覧に戻る</a>'
        pages[route] = page(title, 'NEWS', '', content, 'news')
    listing += '</div>'
    pages['/news/'] = page('お知らせ', 'NEWS', 'LAB.Uからのお知らせをお届けします。', listing, 'news')
    return pages


def build_contact():
    data = page('お問い合わせ', 'CONTACT', '経営・集客・営業・現場の課題を、一緒に整理するところから。まずは、今のお悩みや実現したいことをお聞かせください。', contact_form(), 'contact')
    data['hero_actions'] = contact_hero_actions()
    return data


def build_pages():
    data = json.loads(SOURCE.read_text(encoding='utf-8'))
    pages = {'/mission/': build_company(data)}
    pages.update(build_business(data))
    pages['/service/'] = build_services()
    from service_landing import landing_pages
    pages.update(landing_pages())
    pages['/recruit/'] = build_recruit(data)
    pages.update(build_articles(data))
    pages.update(build_news(data))
    pages['/privacy/'] = page('プライバシーポリシー', 'PRIVACY POLICY', '', '<article class="article-body prose privacy-body">' + sanitize(data[ORIGIN + '/privacy/']['entry_html'], keep_images=False) + '</article>', 'privacy')
    pages['/contact/'] = build_contact()
    # Preserve the historical URL without claiming an inquiry was submitted.
    # The new form shows receipt only after its delivery handler confirms it.
    pages['/contact/thanks/'] = page('お問い合わせのご案内', 'CONTACT', '', '<section class="content-section prose"><p>お問い合わせは、専用フォームからお送りください。</p><a class="btn btn-primary" href="/contact/">お問い合わせフォームへ</a></section>', 'contact')
    for route, image in {
        '/recruit/': '/assets/labu-portal.webp',
    }.items():
        pages[route]['hero_image'] = image
    return pages


if __name__ == '__main__':
    result = build_pages()
    print(json.dumps({'pages': len(result), 'routes': list(result)}, ensure_ascii=False, indent=2))
