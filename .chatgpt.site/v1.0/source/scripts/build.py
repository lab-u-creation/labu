#!/usr/bin/env python3
"""Build the LAB.U corporate redesign as portable static HTML."""
from pathlib import Path
from html import escape
from urllib.parse import urlparse, unquote
import json, re, sys, os

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
sys.path.insert(0, str(ROOT / 'scripts'))
from brand_graphics import sculpture, flowing_lines, brand_ticker, fusion_panel
from business_content import AREAS
from business_labels import area_title_html
from service_content import service_home
from industry_strip import industry_strip
from towa_cta import cta_stage, decorate_ctas
ORIGIN = os.environ.get('LABU_SITE_ORIGIN', 'https://labu.co.jp').rstrip('/')
SOURCE = json.loads((ROOT / 'content/source-inventory.json').read_text())
ASSETS = json.loads((ROOT / 'content/asset-manifest.json').read_text())
IMAGE_MAP = {v['url']: '/assets/source/' + Path(v['path']).name for v in ASSETS if v.get('status') == 'ok'}

NAV = [('私たちについて', '/mission/', 'company'), ('事業案内', '/business/', 'business'), ('サービス', '/service/', 'service'), ('コラム', '/column/', 'column'), ('採用情報', '/recruit/', 'recruit')]

def icon(kind):
    paths = {
        'consulting': '<circle cx="33" cy="34" r="18"/><circle cx="63" cy="58" r="18"/><path d="M50 25h23v23M72 25L43 54"/>',
        'technology': '<rect x="19" y="19" width="48" height="48" rx="9"/><path d="M30 32l-8 10 8 10M55 32l8 10-8 10M47 30l-8 25"/><path d="M33 78h44a7 7 0 0 0 7-7V33"/>',
        'creative': '<path d="M18 71l9-28 31-25 19 19-25 31-28 9z"/><path d="M27 43l25 25M34 59l22-22"/><circle cx="71" cy="73" r="10"/>',
        'media': '<circle cx="48" cy="48" r="30"/><ellipse cx="48" cy="48" rx="13" ry="30"/><path d="M18 48h60M24 30h48M24 66h48"/>',
    }
    return '<svg viewBox="0 0 96 96" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+paths[kind]+'</svg>'

def header(section='home'):
    links=''.join(f'<a href="{url}"'+(' aria-current="page"' if section==key else '')+f'>{label}</a>' for label,url,key in NAV)
    return f'''<a class="skip-link" href="#main">本文へスキップ</a>
    <header class="site-header"><div class="header-inner">
      <a class="brand" href="/" aria-label="株式会社LAB.U ホーム"><span class="brand-mark"><img src="/assets/labu-logo-official.webp" alt="LAB.U" width="800" height="800"></span><span class="brand-caption">EXPLORE. IMAGINE. CREATE.</span></a>
      <nav class="desktop-nav" aria-label="メインナビゲーション">{links}</nav>
      <a class="header-contact" href="/contact/">お問い合わせ</a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="メニューを開く"><span></span><span></span></button>
    </div><nav class="mobile-nav" id="mobile-menu" aria-label="モバイルナビゲーション" hidden>{links}<a class="btn btn-primary mobile-nav-contact" href="/contact/">お問い合わせ</a></nav></header>'''

def footer(contact=True):
    cta='''<section class="contact-band"><div class="wrap contact-band-inner"><div><p class="eyebrow light">LET’S CREATE WHAT’S NEXT.</p><h2>次の一歩を、<br>ここから一緒に。</h2><p class="contact-lead">経営・集客・営業のこと。<br>まずは、いま困っていることから。</p></div><div class="contact-actions"><a class="contact-main" href="/contact/"><span class="contact-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 6l9 7 9-7"/></svg></span><span><small>24時間受付</small><strong>お問い合わせ・ご相談</strong></span></a><a class="contact-phone" href="tel:0359191170">03-5919-1170</a><p class="phone-hours">平日 10:00–19:00 / 問い合わせフォームもご利用ください</p></div></div></section>''' if contact else ''
    cta = cta.replace('<div class="contact-actions">', cta_stage('guide') + '<div class="contact-actions">')
    links=''.join(f'<a href="{url}">{label}</a>' for label,url,key in NAV)
    return cta+f'''<footer class="site-footer"><div class="wrap footer-main"><div class="footer-company"><a href="/" class="footer-logo" aria-label="株式会社LAB.U ホーム"><span class="company-logo-frame"><img src="/assets/labu-logo-official.webp" alt="LAB.U" width="800" height="800" loading="lazy"></span></a><strong>株式会社LAB.U</strong><p>マーケティングと実行に強い<br>総合コンサルティング企業</p><p>東京都渋谷区千駄ヶ谷5-16-11<br>L’tia OFFICE YOYOGI 6F</p></div><div class="footer-links">{links}<a href="/news/">お知らせ</a><a href="/contact/">お問い合わせ</a><a href="/privacy/">プライバシーポリシー</a></div><div class="footer-belief">探求と想像。<br>その先の創造へ。</div></div><div class="footer-wordmark" aria-hidden="true">UNLIMITED.</div><div class="wrap footer-bottom"><small>© LAB.U, Inc. All Rights Reserved.</small><button class="motion-toggle" data-motion-toggle type="button" aria-pressed="false"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M7 5v10M13 5v10" stroke="currentColor" stroke-width="2"/></svg><span data-motion-label>動きを止める</span></button><a href="#top">ページの先頭へ</a></div></footer>'''

def document(title, content, section='home', desc='', route='/'):
    safe=escape(title)
    is_landing = section == 'service-lp'
    video_assets='<link rel="stylesheet" href="/assets/service-video.css"><script src="/assets/service-video.js" defer></script>' if section in ('home','service') else ''
    towa_assets='<link rel="stylesheet" href="/assets/towa-notes.css">' if section=='business' else ''
    business_hero_assets='<link rel="stylesheet" href="/assets/business-towa-hero.css">' if 'class="business-towa-hero ' in content else ''
    hero_assets='<link rel="preload" href="/assets/towa/guide.webp" as="image"><link rel="stylesheet" href="/assets/towa-hero.css"><link rel="stylesheet" href="/assets/hero-fluid.css">' if section=='home' else ''
    detail_assets='<link rel="stylesheet" href="/assets/business-details.css">'
    offer_assets='<link rel="stylesheet" href="/assets/offer-thumbnails.css">' if section=='business' else ''
    if 'id="service-overview"' in content:
        offer_assets+='<link rel="stylesheet" href="/assets/service-overview.css"><link rel="stylesheet" href="/assets/business-emphasis.css">'
    series_assets='<link rel="stylesheet" href="/assets/service-series.css">' if section in ('home','service','business') else ''
    if section=='home':
        series_assets+='<link rel="stylesheet" href="/assets/home-service-cards.css">'
    contact_assets='<link rel="stylesheet" href="/assets/contact-form.css"><script src="/assets/contact-form.js" defer></script>' if section in ('contact', 'service-lp') else ''
    if section in ('home', 'business', 'service', 'company', 'contact'):
        contact_assets+='<link rel="stylesheet" href="/assets/brand-finishing.css">'
    if section == 'business':
        contact_assets+='<link rel="stylesheet" href="/assets/service-catalog.css"><script src="/assets/service-catalog.js" defer></script>'
    character_motion='<script src="/assets/towa-motion.js" defer></script>'
    if section=='home':
        character_motion+='<script src="/assets/vendor/pavel-fluid-engine.js" defer></script><script src="/assets/hero-fluid.js" defer></script>'
    industry_assets='<link rel="stylesheet" href="/assets/industry-strip.css"><script src="/assets/industry-strip.js" defer></script>' if section=='home' else ''
    landing_assets='<link rel="stylesheet" href="/assets/service-landing.css"><link rel="stylesheet" href="/assets/lp-stage.css"><script src="/assets/service-landing.js" defer></script>' if is_landing else ''
    column_assets = '<link rel="stylesheet" href="/assets/column.css">' if section in ('home', 'column') else ''
    column_meta_html = ''
    og_type, og_image = 'website', f'{ORIGIN}/assets/labu-portal.webp'
    if section == 'column':
        from column_content import column_head, column_meta
        column_assets += '<script src="/assets/column.js" defer></script>'
        column_meta_html = column_head(route, ORIGIN)
        metadata = column_meta(route)
        og_type = metadata.get('type', og_type)
        if metadata.get('image'):
            og_image = ORIGIN + metadata['image']
    page_header = header('service' if is_landing else section)
    if is_landing:
        page_header = page_header.replace('href="/contact/"', 'href="#inquiry-start"')
    desc=escape(desc or 'LAB.Uは、マーケティングと実行支援に強い総合コンサルティング企業です。経営・事業の課題整理から、集客・営業・現場改善まで一貫して伴走。制作・システム・AIも課題解決の手段として活用します。')
    markup = f'''<!doctype html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{safe} | 株式会社LAB.U</title><meta name="description" content="{desc}"><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#0758e8"><meta property="og:title" content="{safe} | LAB.U"><meta property="og:description" content="{desc}"><meta property="og:type" content="{escape(og_type)}"><meta property="og:image" content="{escape(og_image)}"><meta property="og:url" content="{ORIGIN}{route}"><link rel="icon" href="/assets/labu-logo-official.webp" type="image/webp"><link rel="preload" href="/assets/fonts/noto-jp-regular.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/visual.css"><link rel="stylesheet" href="/assets/fusion-scene.css"><link rel="stylesheet" href="/assets/future.css">{hero_assets}{video_assets}{towa_assets}{detail_assets}{industry_assets}<link rel="stylesheet" href="/assets/polish.css"><link rel="stylesheet" href="/assets/readability.css">{offer_assets}{series_assets}{contact_assets}<link rel="stylesheet" href="/assets/towa-cta.css">{landing_assets}{business_hero_assets}{column_assets}{column_meta_html}<script src="/assets/app.js" defer></script><script src="/assets/motion.js" defer></script>{character_motion}<script src="/assets/fusion-scene.js" defer></script></head><body id="top" class="page-{section}">{page_header}<main id="main">{content}</main>{footer(section not in ('contact','service-lp') and not (route.startswith('/business/') and route!='/business/'))}</body></html>'''
    return decorate_ctas(markup)

def article_cards():
    from column_content import home_column_cards
    return home_column_cards()


def home():
    cards=''.join(f'<a class="business-card business-{a["slug"]} image-business-card" href="/business/{a["slug"]}/"><div class="business-photo" data-parallax><img src="{a["image"]}" alt="{a["title"]}の事業イメージ" width="1400" height="933" loading="lazy" decoding="async"><span class="business-card-index" aria-hidden="true">{i:02d}</span></div><div class="business-card-copy"><p class="business-en">{a["en"]}</p><h3>{area_title_html(a["title"])}</h3><p class="business-description">{a["lead"]}</p><p class="business-topics">{" / ".join(a["topics"])}</p><span class="business-link">この領域について</span></div></a>' for i,a in enumerate(AREAS,1))
    news_route=next(urlparse(u).path for u,v in SOURCE.items() if v.get('key')=='news-7fd511b1')
    return f'''
    <section class="hero hero-with-towa hero-with-fluid" aria-labelledby="hero-title">
      <div class="hero-ambient" aria-hidden="true"></div>
      <div class="hero-fluid" aria-hidden="true"><canvas data-hero-fluid aria-hidden="true"></canvas></div>
      <span class="hero-fluid-hint" aria-hidden="true">マウスで、色が動き出す。</span>
      <figure class="hero-towa">
        <div class="hero-towa-portrait intro-animate" style="--intro-delay:160ms"><img src="/assets/towa/guide.webp" alt="手のひらを広げて案内する、LAB.UのAI広報担当トワ" width="773" height="1024" fetchpriority="high" decoding="async"></div>
        <figcaption class="towa-signature intro-animate" style="--intro-delay:480ms"><span>LAB.U AI広報担当</span><strong>トワ<span aria-hidden="true">TOWA</span></strong></figcaption>
      </figure>
      <div class="hero-copy"><p class="hero-eyebrow intro-animate">EXPLORE. IMAGINE. CREATE.</p>
        <h1 id="hero-title"><span class="hero-line intro-animate" style="--intro-delay:100ms">戦略を描き、</span><span class="hero-line intro-animate" style="--intro-delay:230ms"><span class="hero-accent">実行で変える。</span></span></h1>
        <p class="hero-kicker intro-animate" style="--intro-delay:310ms"><span class="no-wrap">マーケティングと実行に強い、</span><wbr><span class="no-wrap">総合コンサルティング企業。</span></p>
        <p class="hero-intro intro-animate" style="--intro-delay:360ms">経営・集客・営業の課題から、制作・システム・AIまで。<br>戦略づくりと現場の実行を、一緒に進めます。</p>
        <div class="hero-buttons intro-animate" style="--intro-delay:490ms"><a class="btn btn-primary" href="/contact/">事業の課題を相談する</a><a class="btn btn-plain" href="/business/">支援できることを見る</a></div>
      </div>
      <div class="hero-caption"><span>OPEN THE NEXT POSSIBILITY.</span><span class="hero-caption-line"></span></div>
      <a class="hero-scroll" href="#business">SCROLL TO EXPLORE<span aria-hidden="true"></span></a>
    </section>
    {industry_strip()}
    {brand_ticker()}
    <div class="wrap home-news"><span class="news-label">NEWS</span><time datetime="2024-03-22">2024.03.22</time><a href="{news_route}">サイト情報を更新しました</a><a class="news-all" href="/news/">お知らせ一覧</a></div>
    <section class="section business-section" id="business"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">OUR BUSINESS</p><h2>考える。その先の、<br>動かすところまで。</h2></div><p class="section-summary">集客を増やす。営業を変える。現場を動かす。<br>課題に必要な専門性を組み合わせます。</p></div>{fusion_panel()}<div class="business-grid">{cards}</div><div class="business-foot"><span>必要な専門性を、必要なところから。</span><a class="text-link" href="/business/">ワンストップの支援体制を知る</a></div></div></section>
    <section class="approach-band"><div class="approach-backdrop approach-lines" aria-hidden="true"></div><div class="wrap approach-inner"><p class="eyebrow light">OUR APPROACH</p><h2>データと、人の視点で。<br>戦略を、実行へつなぐ。</h2><div class="approach-steps"><div><strong>DATA</strong><span>数字の先の、人を見る</span></div><div><strong>THINK</strong><span>事業ごとの戦略を描く</span></div><div><strong>ACTION</strong><span>実行し、改善を続ける</span></div></div></div></section>
    {service_home()}
    <section class="about-section"><div class="about-image" data-parallax><img src="/assets/source/bg-sample.jpg" alt="LAB.Uが拠点を置く東京の街並み" width="1400" height="1050" loading="lazy"></div><div class="about-content"><p class="eyebrow light">WHO WE ARE</p><h2>壁にはいつも、<br>隠し扉がついていた。</h2><p>課題の先にいる人の想いに向き合う。<br>専門性を持ち寄り、現場で動き、解決への道をひらく。<br>その一歩に本気で向き合う、プロフェッショナル集団です。</p><a class="btn btn-light-outline" href="/mission/">LAB.Uについて</a><div class="company-facts"><div><strong>2020<span>年</span></strong><small>設立</small></div><div><strong>1<span>億円</span></strong><small>資本金</small></div><div><strong>{len(AREAS)}<span>つ</span></strong><small>専門領域</small></div></div></div></section>
    <section class="section column-section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">INSIGHTS & IDEAS</p><h2>ビジネスのヒントを、<br>もっと身近に。</h2></div><a class="text-link" href="/column/">LAB.U コラムを読む</a></div><div class="article-grid">{article_cards()}</div></div></section>
    <section class="recruit-strip"><div class="wrap recruit-strip-inner"><div><p class="eyebrow">CAREERS</p><h2>まだない価値を、つくっていく。</h2><p>現在、募集中の職種はありません。</p></div><a class="btn btn-outline" href="/recruit/">採用情報を見る</a><span class="recruit-watermark" aria-hidden="true">WITH<br>YOU.</span></div></section>'''

def page_hero(data):
    title=escape(data['title']); intro=data.get('intro',''); en=data.get('en','LAB.U')
    if data.get('hero_html'):
        return data['hero_html']
    visual=data.get('hero_image','')
    art=f'<div class="page-hero-photo" data-parallax><img src="{visual}" alt="" width="1400" height="933" fetchpriority="high"></div>' if visual else ''
    art+=f'<div class="page-hero-graphic">{data["hero_graphic"]}</div>' if data.get('hero_graphic') else ''
    return f'<section class="page-hero'+ (' has-photo' if visual else '') + (' has-graphic' if data.get('hero_graphic') else '') + f'">{art}{flowing_lines("page-flow")}<span class="page-hero-word" aria-hidden="true">{escape(en)}</span><div class="wrap"><nav class="breadcrumbs" aria-label="パンくずリスト"><a href="/">ホーム</a><span aria-hidden="true">/</span><span>{title}</span></nav><p class="eyebrow">{escape(en)}</p><h1>{area_title_html(data["title"])}</h1>'+ (f'<p class="page-intro">{intro}</p>' if intro else '') + data.get('hero_actions','') + '</div><span class="page-hero-shape" aria-hidden="true"></span></section>'

def main():
    DIST.mkdir(exist_ok=True)
    (DIST/'index.html').write_text(document('マーケティングと実行に強い総合コンサルティング企業',home()),encoding='utf-8')
    from inner_pages import build_pages
    pages=build_pages()
    manifest=[{'route':'/','title':'LAB.U Home'}]
    for route,data in pages.items():
        target=DIST/unquote(route).strip('/')/'index.html'
        target.parent.mkdir(parents=True,exist_ok=True)
        content=data['content'] if data.get('layout') == 'landing' else page_hero(data)+'<div class="inner-content wrap">'+data['content']+'</div>'
        target.write_text(document(data['title'],content,data.get('section','company'),desc=data.get('description',''),route=route),encoding='utf-8')
        manifest.append({'route':route,'title':data['title']})
    # Retired areas resolve to the relevant current pages, with no old offering copy.
    for old,new in [('t','ai-transformation'),('technology','ai-transformation'),('system-development','ai-transformation'),('digitalcontents','')]:
        alias=DIST/f'business/{old}/index.html';alias.parent.mkdir(parents=True,exist_ok=True)
        dest='/business/'+(new+'/' if new else '')
        default_hash='#service-requirements-planning' if new == 'ai-transformation' else ''
        fallback=dest+default_hash
        redirect_script=f'const destination={json.dumps(dest)};location.replace(destination+location.search+(location.hash||{json.dumps(default_hash)}));'
        alias.write_text(f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><noscript><meta http-equiv="refresh" content="0;url={fallback}"></noscript><title>事業案内 | LAB.U</title><script>{redirect_script}</script></head><body><a href="{fallback}">現在の事業案内へ</a></body></html>')
    # Do not republish stale LP files for services the owner no longer offers.
    for retired in ('inbound', 'outbound'):
        target = DIST / f'service/{retired}/index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><noscript><meta http-equiv="refresh" content="0;url=/service/"></noscript><title>サービス案内 | LAB.U</title><script>location.replace("/service/");</script></head><body><a href="/service/">現在のサービス案内へ</a></body></html>', encoding='utf-8')
    (DIST/'404.html').write_text(document('ページが見つかりません', '<section class="empty-state wrap"><p class="eyebrow">PAGE NOT FOUND</p><h1>お探しのページが見つかりません。</h1><p>ホームまたはメニューから目的の情報をご覧ください。</p><a class="btn btn-primary" href="/">ホームへ戻る</a></section>'))
    (ROOT/'content/page-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    (DIST/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    # Prevent image-loading layout shifts and retain service deep-link targets.
    from lxml import html as lh
    from PIL import Image
    sizes={}
    for target in DIST.rglob('*.html'):
        if target.name.startswith('__qa'): continue
        root=lh.fromstring(target.read_text(encoding='utf-8'))
        for image in root.xpath('//img[@src]'):
            src=image.get('src')
            if src.startswith('/assets/') and (not image.get('width') or not image.get('height')):
                path=DIST/src.lstrip('/')
                if path.exists():
                    if src not in sizes:
                        try:
                            with Image.open(path) as im: sizes[src]=im.size
                        except Exception: continue
                    w,h=sizes[src];image.set('width',str(w));image.set('height',str(h))
        if target==DIST/'service/index.html':
            for button in root.xpath('//button[@data-filter]'):
                key=button.get('data-filter');button.set('id','specialty' if key=='funeral' else key)
        target.write_text('<!doctype html>\n'+lh.tostring(root,encoding='unicode',method='html'),encoding='utf-8')
    print(json.dumps({'pages':len(manifest),'output':str(DIST)},ensure_ascii=False))

if __name__ == '__main__': main()
