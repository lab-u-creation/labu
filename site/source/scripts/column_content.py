"""Static, searchable column library backed by the imported editorial master.

The original five WordPress article routes remain owned by inner_pages.py.
This module builds their listing entries alongside the new original articles.
"""
from __future__ import annotations

from collections import Counter
from datetime import date
from functools import lru_cache
from html import escape
import json
import math
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
CONTENT_FILE = ROOT / 'content/column-articles.json'
PAGE_SIZE = 12
CATEGORIES = {
    'consulting': {'name': '経営・コンサルティング', 'short': '経営・コンサルティング', 'image': '/assets/cases/strategy-planning.webp', 'service': '/service/consulting/', 'cta': '経営・事業の課題を相談する', 'headline': '経営の課題を、次の行動へ。', 'intro': '経営会議、事業計画、店舗改善。数字と現場をつなぐ実践のヒントをまとめています。'},
    'ma': {'name': 'M&A・事業承継', 'short': 'M&A・事業承継', 'image': '/assets/cases/ma-gear.svg', 'service': 'https://ma-gear-labu.lab-u-8756.chatgpt.site/', 'cta': 'M&Aの進め方を相談する', 'headline': 'M&Aを、実行できる計画へ。', 'intro': '買収候補の探し方、条件の確認、買収後の準備。M&Aを検討するときの実務を整理します。'},
    'marketing': {'name': '集客・マーケティング', 'short': '集客・マーケティング', 'image': '/assets/cases/web-ad-management.webp', 'service': '/business/marketing/', 'cta': '集客・マーケティングを相談する', 'headline': '集客の課題を、一緒に整理。', 'intro': '広告、Web、店舗集客。顧客との接点を見直し、実行と改善につなげる考え方を紹介します。'},
    'creative': {'name': 'クリエイティブ', 'short': 'クリエイティブ', 'image': '/assets/cases/brand-creative.svg', 'service': '/service/creative/', 'cta': 'Web・デザイン制作を相談する', 'headline': '伝えたい価値を、届く形に。', 'intro': 'Webサイト、LP、ブランド、営業資料。目的に合う制作と運用の進め方を解説します。'},
    'ai-dx': {'name': 'AI導入・業務改革（DX・システム導入／開発）', 'short': 'AI・DX・システム', 'image': '/assets/cases/business-system.svg', 'service': '/business/ai-transformation/', 'cta': 'AI・業務改善を相談する', 'headline': '日々の業務を、使いやすい仕組みへ。', 'intro': 'AI活用、業務の見直し、システムの導入・開発。現場で使い続けるための手順を紹介します。'},
}
FALLBACK_CATEGORY = {'コンサルティング': 'consulting', 'マーケティング': 'marketing', 'クリエイティブ': 'creative', 'AI導入・業務改革': 'ai-dx', 'システム開発': 'ai-dx'}


def e(value):
    return escape(str(value or ''), quote=True)


def paragraphs(value):
    if not isinstance(value, str):
        return ''
    return ''.join(f'<p>{linked_text(p.strip())}</p>' for p in re.split(r'\n\s*\n', value) if p.strip())


def linked_text(value):
    """Allow only explicit HTTPS references; escape all surrounding prose."""
    pattern = re.compile(r'https://[A-Za-z0-9._~:/?#\[\]@!$&()*+,;=%-]+')
    output, end = [], 0
    for match in pattern.finditer(value):
        url = match.group().rstrip('.,;:!?)')
        if not url:
            continue
        output.append(e(value[end:match.start()]))
        output.append(f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(url)}</a>')
        end = match.start() + len(url)
    output.append(e(value[end:]))
    return ''.join(output)


def date_label(value):
    try:
        return date.fromisoformat(str(value)[:10]).strftime('%Y.%m.%d')
    except (TypeError, ValueError):
        return ''


def category_route(category='all', number=1):
    base = '/column/' if category == 'all' else f'/column/category/{category}/'
    return base if number == 1 else f'{base}page/{number}/'


@lru_cache(maxsize=1)
def _articles():
    if not CONTENT_FILE.is_file():
        return []
    source = json.loads(CONTENT_FILE.read_text(encoding='utf-8'))
    if not isinstance(source, list):
        raise ValueError('The column master must contain an article array')
    records, seen = [], set()
    for raw in source:
        if raw.get('status') != 'published':
            continue
        item = dict(raw)
        slug = str(item.get('slug', ''))
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in seen:
            raise ValueError(f'Invalid or duplicate column slug: {slug!r}')
        seen.add(slug)
        key = item.get('categoryKey') or FALLBACK_CATEGORY.get(item.get('category'), 'consulting')
        if key not in CATEGORIES:
            raise ValueError(f'Unknown column category: {key!r}')
        for field in ('publishedAt', 'updatedAt'):
            if not date_label(item.get(field)):
                raise ValueError(f'{slug}: {field} must be an ISO date')
        item.update(categoryKey=key, category=CATEGORIES[key]['name'], route=f'/column/{slug}/', legacy=False)
        image = item.get('coverImage') or CATEGORIES[key]['image']
        if isinstance(image, dict):
            image = image.get('src') or CATEGORIES[key]['image']
        item['coverImage'] = image
        records.append(item)
    return sorted(records, key=lambda a: (-int(a['publishedAt'].replace('-', '')[:8]), a.get('id', a['slug'])))


def _legacy_item(raw):
    title = raw.get('title', '').removesuffix(' - 株式会社LAB.U').strip()
    key = 'ai-dx' if any(word in title for word in ('DX', '経費')) else 'creative' if 'Webサイト' in title else 'consulting' if '強み' in title else 'marketing'
    dates = re.findall(r'(\d{4})年(\d{1,2})月(\d{1,2})日', raw.get('main_text', ''))
    values = [f'{int(y):04}-{int(m):02}-{int(d):02}' for y, m, d in dates]
    image = CATEGORIES[key]['image']
    if raw.get('images'):
        name = unquote(urlsplit(raw['images'][0].get('src', '')).path.rsplit('/', 1)[-1])
        special = {'スクリーンショット-2022-02-09-17.04.36.png': 'ed82febf.png', 'スクリーンショット-2022-02-09-17.04.36-300x200.png': 'fc69e1b4.png'}
        candidate = '/assets/source/' + special.get(name, name)
        if name and (ROOT / 'dist' / candidate.lstrip('/')).is_file():
            image = candidate
    plain = re.sub(r'\s+', ' ', re.sub('<[^>]*>', '', raw.get('entry_html', ''))).strip()
    return {'id': raw.get('key', raw['url']), 'slug': raw.get('key', ''), 'route': urlsplit(raw['url']).path, 'title': title, 'description': plain[:105] + ('…' if len(plain) > 105 else ''), 'categoryKey': key, 'category': CATEGORIES[key]['name'], 'publishedAt': values[0] if values else '', 'updatedAt': values[1] if len(values) > 1 else (values[0] if values else ''), 'coverImage': image, 'keyword': '', 'legacy': True}


def _metadata(item):
    return {key: item.get(key, '') for key in ('id', 'slug', 'route', 'title', 'description', 'categoryKey', 'category', 'publishedAt', 'updatedAt', 'coverImage', 'keyword', 'legacy')}


def card(item, *, heading='h2', compact=False):
    key = item['categoryKey']
    image = item['coverImage']
    graphic = str(image).lower().endswith('.svg')
    summary = '' if compact else f'<p class="column-card-description">{e(item.get("description"))}</p>'
    return f'''<article class="column-card column-card-{e(key)}">
      <a class="column-card-image{' column-card-graphic' if graphic else ''}" href="{e(item['route'])}" tabindex="-1" aria-hidden="true"><img src="{e(image)}" alt="" width="800" height="500" loading="lazy" decoding="async"></a>
      <div class="column-card-copy"><div class="column-card-meta"><span>{e(CATEGORIES[key]['short'])}</span><time datetime="{e(item.get('publishedAt'))}">{e(date_label(item.get('publishedAt')))}</time></div>
      <{heading}><a href="{e(item['route'])}">{e(item['title'])}</a></{heading}>{summary}<a class="column-card-read" href="{e(item['route'])}" aria-label="{e(item['title'])}を読む">記事を読む</a></div>
    </article>'''


def home_column_cards():
    """Feature different themes from the newest publication day."""
    items = _articles()
    if not items:
        return ''
    newest = items[0]['publishedAt']
    candidates = [a for a in items if a['publishedAt'] == newest]
    picks = []
    for ident in ('COL-008', 'COL-021', 'COL-081'):
        item = next((a for a in candidates if a.get('id') == ident), None)
        if item:
            picks.append(item)
    for key in ('ma', 'marketing', 'ai-dx'):
        item = next((a for a in candidates if a['categoryKey'] == key and a not in picks), None)
        if any(a['categoryKey'] == key for a in picks):
            continue
        if item:
            picks.append(item)
    picks.extend(a for a in items if a not in picks)
    return ''.join(card(a, heading='h3', compact=True) for a in picks[:3])


def _pagination(category, current, total):
    if total < 2:
        return ''
    numbers = sorted({1, total, *range(max(1, current - 2), min(total, current + 2) + 1)})
    links = []
    if current > 1:
        links.append(f'<a href="{e(category_route(category,current-1))}" rel="prev" data-column-page="{current-1}">前へ</a>')
    previous = None
    for number in numbers:
        if previous is not None and number > previous + 1:
            links.append('<span class="column-pagination-gap" aria-hidden="true">…</span>')
        if number == current:
            links.append(f'<span class="column-page-current" aria-current="page"><span class="sr-only">現在のページ </span>{number}</span>')
        else:
            links.append(f'<a href="{e(category_route(category,number))}" aria-label="{number}ページ目" data-column-page="{number}">{number}</a>')
        previous = number
    if current < total:
        links.append(f'<a href="{e(category_route(category,current+1))}" rel="next" data-column-page="{current+1}">次へ</a>')
    return ''.join(links)


def _category_navigation(category, counts):
    links = []
    entries = [('all', 'すべて', sum(counts.values()))] + [(key, value['name'], counts[key]) for key, value in CATEGORIES.items()]
    for key, label, count in entries:
        active = ' aria-current="page"' if category == key else ''
        links.append(f'<a href="{category_route(key)}" data-column-category="{key}"{active}><span>{e(label)}</span><small>{count}<span class="sr-only">記事</span></small></a>')
    return '<nav class="column-categories" aria-label="コラムのカテゴリ">' + ''.join(links) + '</nav>'


def _listing(items, counts, category, number):
    entries = items if category == 'all' else [a for a in items if a['categoryKey'] == category]
    total = len(entries)
    pages = max(1, math.ceil(total / PAGE_SIZE))
    visible = entries[(number - 1) * PAGE_SIZE:number * PAGE_SIZE]
    start = (number - 1) * PAGE_SIZE + 1 if total else 0
    end = min(number * PAGE_SIZE, total)
    title = 'LAB.U コラム' if category == 'all' else f'{CATEGORIES[category]["name"]}のコラム'
    description = '経営、集客、制作、AI・DX。現場で使える考え方と具体的な手順を、関心のあるテーマからお読みいただけます。' if category == 'all' else CATEGORIES[category]['intro']
    content = f'''<div class="column-library" data-column-library data-category="{category}" data-page="{number}" data-page-size="{PAGE_SIZE}">
      {_category_navigation(category,counts)}
      <form class="column-search" role="search" action="{category_route(category)}" method="get" data-column-search hidden><label for="column-query">キーワードで探す</label><div><input type="search" name="q" id="column-query" placeholder="例：集客、事業計画、AI" maxlength="120" autocomplete="off"><button type="submit">検索</button><a class="column-search-reset" href="{category_route(category)}" hidden>検索を解除</a></div></form>
      <div class="column-result-bar" id="column-results" tabindex="-1"><p data-column-count aria-live="polite" aria-atomic="true"><strong>{total}</strong>記事<span>／ {start}–{end}件を表示</span></p><p class="column-sort-label">新しい記事から表示</p></div>
      <div class="column-grid" data-column-grid>{''.join(card(a) for a in visible)}</div>
      <p class="column-empty" data-column-empty hidden>該当する記事がありません。キーワードを短くするか、別のカテゴリでお試しください。</p>
      <nav class="column-pagination" aria-label="コラム一覧のページ" data-column-pagination>{_pagination(category,number,pages)}</nav>
      <noscript><p class="column-noscript">カテゴリとページ番号から、すべての記事をお読みいただけます。</p></noscript>
    </div>'''
    return {'title': title + (f'｜{number}ページ目' if number > 1 else ''), 'en': 'INSIGHTS & IDEAS', 'intro': e(description), 'content': content, 'section': 'column', 'description': description}


def _tokens(item):
    words = ' '.join(str(item.get(key, '')) for key in ('title', 'keyword', 'problem'))
    tokens = set(re.findall(r'[a-z0-9&]{2,}', words.lower()))
    for part in re.findall(r'[一-龥ぁ-んァ-ヶー]{2,}', words):
        tokens.update(part[i:i+2] for i in range(len(part)-1))
    return tokens


def related_articles(item):
    candidates = _articles()
    lookup = {a['slug']: a for a in candidates}
    chosen = []
    for slug in item.get('related', []):
        match = lookup.get(slug)
        if match and match['categoryKey'] == item['categoryKey'] and match['slug'] != item['slug'] and match not in chosen:
            chosen.append(match)
    focus = _tokens(item)
    pool = [a for a in candidates if a['slug'] != item['slug'] and a not in chosen]
    def relevance(candidate):
        tokens = _tokens(candidate)
        similarity = len(tokens & focus) / max(1, len(tokens | focus))
        same = 2 if candidate['categoryKey'] == item['categoryKey'] else 1 if item['categoryKey'] == 'ma' and candidate['categoryKey'] == 'consulting' else 0
        return (-same, -similarity, candidate['slug'])
    chosen.extend(sorted(pool, key=relevance))
    return chosen[:3]


def _article_hero(item):
    category = item['categoryKey']
    total_text = len(json.dumps({k: item.get(k) for k in ('lead', 'sections', 'stepDetails', 'closing')}, ensure_ascii=False))
    minutes = max(2, math.ceil(total_text / 500))
    published = item['publishedAt']
    updated = item['updatedAt']
    changed = f'<span>更新 <time datetime="{e(updated)}">{date_label(updated)}</time></span>' if updated != published else ''
    return f'''<header class="column-hero"><div class="wrap"><nav class="column-breadcrumbs" aria-label="パンくずリスト"><a href="/">ホーム</a><span aria-hidden="true">/</span><a href="/column/">コラム</a><span aria-hidden="true">/</span><a href="{category_route(category)}">{e(CATEGORIES[category]['short'])}</a></nav><p class="eyebrow">LAB.U INSIGHTS</p><a class="column-article-category" href="{category_route(category)}">{e(item['category'])}</a><h1>{e(item['title'])}</h1><div class="column-article-meta"><span>公開 <time datetime="{e(published)}">{date_label(published)}</time></span>{changed}<span>LAB.U</span><span>約{minutes}分で読めます</span></div></div></header>'''


def _article_page(item):
    sections, toc = [], []
    for index, pair in enumerate(item.get('sections', []), start=1):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError(f'{item["slug"]}: unexpected section structure')
        heading, body = pair
        if not heading:
            continue
        anchor = f'section-{index}'
        toc.append(f'<li><a href="#{anchor}">{e(heading)}</a></li>')
        if body is None:
            steps = []
            for pos, step in enumerate(item.get('steps', [])):
                details = item.get('stepDetails', [])
                detail = details[pos] if pos < len(details) else ''
                if isinstance(detail, str) and detail.startswith(step + '。'):
                    detail = detail[len(step) + 1:].strip()
                steps.append(f'<li><h3>{e(step)}</h3>{paragraphs(detail)}</li>')
            text = '<ol class="column-steps">' + ''.join(steps) + '</ol>'
        else:
            text = paragraphs(body)
        sections.append(f'<section class="column-article-section" aria-labelledby="{anchor}"><h2 id="{anchor}">{e(heading)}</h2>{text}</section>')
    if item.get('closing'):
        toc.append('<li><a href="#next-action">次の一歩</a></li>')
        sections.append('<section class="column-article-section column-next-action" aria-labelledby="next-action"><h2 id="next-action">次の一歩</h2>' + paragraphs(item['closing']) + '</section>')
    takeaways = '<section class="column-takeaways" aria-labelledby="article-points"><h2 id="article-points">この記事のポイント</h2><ul>' + ''.join(f'<li>{e(step)}</li>' for step in item.get('steps', [])) + '</ul></section>'
    category = item['categoryKey']
    config = CATEGORIES[category]
    service_cta = f'''<section class="column-service-cta" aria-labelledby="column-service-title"><p class="eyebrow">FROM IDEAS TO ACTION</p><h2 id="column-service-title">{e(config['headline'])}</h2><p>自社では何から取り組むか。現在の状況と体制に合わせて、必要な支援を一緒に整理します。</p><div><a class="btn btn-primary" href="{'/contact/?service=ma-gear' if category=='ma' else '/contact/'}">{e(config['cta'])}</a><a class="text-link" href="{e(config['service'])}">サービスの詳細を見る</a></div></section>'''
    related = related_articles(item)
    related_html = f'''<section class="column-related" aria-labelledby="column-related-title"><div class="column-section-heading"><div><p class="eyebrow">KEEP EXPLORING</p><h2 id="column-related-title">このテーマを、もう少し。</h2></div><a class="text-link" href="{category_route(category)}">同じカテゴリの記事を見る</a></div><div class="column-grid">{''.join(card(a,heading='h3',compact=True) for a in related)}</div></section>'''
    body = f'''<div class="column-article-layout"><aside class="column-toc"><nav aria-label="記事の目次"><h2>この記事の内容</h2><ol>{''.join(toc)}</ol></nav></aside><article class="column-prose"><div class="column-lead">{paragraphs(item.get('lead'))}</div>{takeaways}{''.join(sections)}{service_cta}</article></div>{related_html}<div class="column-back"><a class="text-link" href="/column/">コラム一覧に戻る</a></div>'''
    return {'title': item['title'], 'en': 'LAB.U INSIGHTS', 'intro': '', 'content': body, 'section': 'column', 'description': item.get('description') or item.get('lead', '')[:150], 'hero_html': _article_hero(item)}


def column_pages(legacy_items):
    articles = _articles()
    legacy = [_legacy_item(a) for a in legacy_items]
    items = sorted([*articles, *legacy], key=lambda a: (-int((a.get('publishedAt') or '0000-00-00').replace('-', '')[:8]), a.get('id','')))
    counts = Counter(a['categoryKey'] for a in items)
    pages = {}
    for key in ('all', *CATEGORIES.keys()):
        count = len(items) if key == 'all' else counts[key]
        for number in range(1, max(1, math.ceil(count / PAGE_SIZE)) + 1):
            pages[category_route(key,number)] = _listing(items,counts,key,number)
    for item in articles:
        pages[item['route']] = _article_page(item)
    index = {'version': 1, 'pageSize': PAGE_SIZE, 'categories': {k: {'name': v['name'], 'short': v['short']} for k,v in CATEGORIES.items()}, 'articles': [_metadata(a) for a in items]}
    target = ROOT / 'dist/assets/column-index.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    return pages


def column_meta(route):
    item = next((a for a in _articles() if a['route'] == route), None)
    return {'type': 'article', 'image': item['coverImage']} if item else {}


def column_head(route, origin):
    """Semantic metadata without changing the site's indexing/access policy."""
    if not route.startswith('/column/'):
        return ''
    base = origin.rstrip('/')
    canonical = base + route
    item = next((a for a in _articles() if a['route'] == route), None)
    head = f'<link rel="canonical" href="{e(canonical)}">'
    if item:
        key = item['categoryKey']
        image = item['coverImage']
        image_url = base + image if str(image).startswith('/') else image
        schema = {'@context':'https://schema.org','@graph':[
            {'@type':'BlogPosting','@id':canonical+'#article','url':canonical,'mainEntityOfPage':{'@type':'WebPage','@id':canonical},'headline':item['title'],'description':item.get('description',''),'datePublished':item['publishedAt'],'dateModified':item['updatedAt'],'inLanguage':'ja','articleSection':item['category'],'image':image_url,'author':{'@type':'Organization','name':'株式会社LAB.U','url':base+'/'},'publisher':{'@type':'Organization','name':'株式会社LAB.U','url':base+'/','logo':{'@type':'ImageObject','url':base+'/assets/labu-logo-official.webp'}}},
            {'@type':'BreadcrumbList','itemListElement':[
                {'@type':'ListItem','position':1,'name':'ホーム','item':base+'/'},
                {'@type':'ListItem','position':2,'name':'コラム','item':base+'/column/'},
                {'@type':'ListItem','position':3,'name':item['category'],'item':base+category_route(key)},
                {'@type':'ListItem','position':4,'name':item['title'],'item':canonical}]}]}
    else:
        schema = {'@context':'https://schema.org','@type':'CollectionPage','url':canonical,'name':'LAB.U コラム','inLanguage':'ja'}
    encoded = json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return head + '<script type="application/ld+json">'+encoded+'</script>'
