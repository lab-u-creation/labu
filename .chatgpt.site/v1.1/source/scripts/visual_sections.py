"""Editorial business sections for LAB.U's four core capabilities.

Consulting connects strategy with delivery. Capabilities are selected for each
client; the four delivery concepts describe a process, not required purchases.
Generated photography and sculpture are illustrative business imagery.
"""

from html import escape

from brand_graphics import flowing_lines, sculpture
from business_content import AREAS
from business_labels import area_title_html


def business_masthead():
    """Open the business page with the consulting-to-execution proposition."""
    return f'''<section class="business-masthead" aria-labelledby="business-masthead-title">
  <span class="masthead-word" aria-hidden="true">BEYOND.</span>
  {flowing_lines('masthead-flow')}
  <div class="wrap">
    <nav class="breadcrumbs" aria-label="パンくずリスト">
      <a href="/">ホーム</a><span aria-hidden="true">/</span><span aria-current="page">事業案内</span>
    </nav>
    <div class="masthead-grid">
      <div class="masthead-copy" data-reveal>
        <p class="eyebrow">OUR BUSINESS <span>/ 事業案内</span></p>
        <h1 id="business-masthead-title">経営戦略から、<br>現場の実行まで。<br><span>ワンストップで。</span></h1>
        <div class="masthead-lead">
          <p>LAB.Uは、マーケティングと実行に強い総合コンサルティング企業。集客・営業・現場改善を、戦略から実務まで担います。</p>
          <p>制作・システム開発・AIも組み合わせ、現場で使える形にします。</p>
        </div>
        <ul class="masthead-tags" aria-label="LAB.Uの強み">
          <li>マーケティングの視点</li>
          <li>現場での実行・改善</li>
          <li>専門性をつなぐ解決力</li>
        </ul>
        <div class="masthead-actions"><a class="btn btn-primary" href="/contact/">事業の課題を相談する</a><a class="text-link" href="#expertise-heading">{len(AREAS)}つの専門領域を見る</a></div>
      </div>
      <div class="masthead-visual">
        <figure class="masthead-photo-main" data-parallax="10">
          <img src="/assets/generated/overview-main.webp" alt="専門領域の異なるメンバーが制作・開発に取り組むスタジオのイメージ" width="1536" height="1024" decoding="async" fetchpriority="high">
        </figure>
        <figure class="masthead-photo-sub" data-parallax="16">
          <img src="/assets/generated/overview-sub.webp" alt="業務を支えるネットワーク機器のイメージ" width="1536" height="1024" decoding="async">
        </figure>
        <p class="masthead-visual-label">FROM STRATEGY TO EXECUTION</p>
      </div>
    </div>
  </div>
</section>'''


def business_map(compact=False):
    """Connect the current capabilities with one shared delivery approach."""
    variant = ' is-compact' if compact else ''
    heading_id = 'expertise-heading-compact' if compact else 'expertise-heading'
    links = '\n'.join(
        f'''<a class="expertise-item" href="/business/{escape(area['slug'])}/" data-reveal>
      <span class="expertise-index" aria-hidden="true">{index:02d}</span>
      <span class="expertise-label">
        <strong class="expertise-title">{area_title_html(area['title'])}</strong>
        <span class="expertise-en" lang="en">{escape(area['en'])}</span>
      </span>
    </a>'''
        for index, area in enumerate(AREAS, start=1)
    )
    steps = (
        ('DISCOVER', '課題整理'),
        ('DESIGN', '戦略設計'),
        ('DELIVER', '実行・運用'),
        ('IMPROVE', '改善・定着'),
    )
    delivery = '\n'.join(
        f'''<li class="delivery-step" data-reveal>
      <span class="delivery-number" aria-hidden="true">{index:02d}</span>
      <span class="delivery-en" lang="en">{english}</span>
      <strong class="delivery-title">{japanese}</strong>
    </li>'''
        for index, (english, japanese) in enumerate(steps, start=1)
    )
    return f'''<section class="business-map-section{variant}" aria-labelledby="{heading_id}">
  <div class="business-map-copy" data-reveal>
    <p class="eyebrow light">CONNECT OUR EXPERTISE</p>
    <h2 id="{heading_id}">{len(AREAS)}つの専門性を、<br><span>ひとつの実行力へ。</span></h2>
    <p>戦略に合わせて、集客・制作・開発・業務改革を実行。<br>ひとつの領域から、複数を組み合わせたご相談まで対応します。</p>
  </div>
  <div class="expertise-visual" aria-hidden="true">
    {flowing_lines('expertise-flow')}
    {sculpture('dark')}
    <span class="expertise-word">CONNECT.</span>
  </div>
  <nav class="expertise-rail" aria-label="{len(AREAS)}つの事業領域">
    {links}
  </nav>
  <ol class="delivery-flow" aria-label="相談から実行・定着までの支援の進め方">
    {delivery}
  </ol>
</section>'''


def business_strengths():
    """Show practical experience, in-house craft and operational fit."""
    return '''<section class="business-strengths" aria-labelledby="strengths-heading">
  <figure class="strengths-visual" data-parallax="12">
    <img src="/assets/generated/overview-strengths.webp" alt="紙の画面設計と開発用のキーボードを使い、デザインと開発をつなぐ手元のイメージ" width="1536" height="1024" loading="lazy" decoding="async">
    <figcaption>事業イメージ</figcaption>
  </figure>
  <div class="strengths-copy" data-reveal>
    <p class="eyebrow">WHY LAB.U</p>
    <h2 id="strengths-heading">考える力と、<br>実行する力。</h2>
    <div class="strengths-list">
      <article class="strength-item" data-reveal>
        <span class="strength-index" aria-hidden="true">01</span>
        <div class="strength-text">
          <h3>選ばれる理由をつくる</h3>
          <p>市場と顧客を分析し、集客から相談・購入までの流れを設計。</p>
        </div>
      </article>
      <article class="strength-item" data-reveal>
        <span class="strength-index" aria-hidden="true">02</span>
        <div class="strength-text">
          <h3>現場で動かし、改善する</h3>
          <p>営業・接客・業務改善を実践。研修・同伴営業・運用まで担います。</p>
        </div>
      </article>
      <article class="strength-item" data-reveal>
        <span class="strength-index" aria-hidden="true">03</span>
        <div class="strength-text">
          <h3>専門性をひとつのチームに</h3>
          <p>コンサルタントと自社のデザイナー・エンジニアが連携。予算と現場に合う制作・開発・AI活用を進めます。</p>
        </div>
      </article>
    </div>
  </div>
</section>'''
