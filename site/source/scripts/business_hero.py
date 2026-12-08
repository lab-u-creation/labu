"""Business-specific first views with the original Towa editorial introductions.

The four detail pages share one composition. Original copy, portraits, inquiry
links, and conceptual artwork are reused; no new service claims are introduced.
"""
from html import escape

from business_labels import area_title_html
from towa_content import TOWA_NOTES


def business_towa_hero(area, intro, actions, artwork):
    slug = area['slug']
    note = TOWA_NOTES[slug]
    # Let Japanese sentences wrap naturally while retaining a deliberate pause.
    message = escape(note['message']).replace('。', '。<wbr>')
    actions = actions.replace('初回相談を申し込む', '<wbr><span class="business-hero-cta-phrase">初回相談を申し込む</span>')
    return f'''<section class="business-towa-hero business-towa-hero-{escape(slug)}" aria-labelledby="business-hero-title">
      <div class="business-hero-word" aria-hidden="true">{escape(area['en'])}</div>
      <div class="wrap">
        <nav class="breadcrumbs" aria-label="パンくずリスト"><a href="/">ホーム</a><span aria-hidden="true">/</span><span>{escape(area['title'])}</span></nav>
        <div class="business-hero-layout">
          <div class="business-hero-copy">
            <div class="business-hero-heading"><p class="eyebrow">{escape(area['en'])}</p><h1 id="business-hero-title">{area_title_html(area['title'])}</h1></div>
            <p class="business-hero-intro">{escape(intro)}</p>
            {actions}
          </div>
          <aside class="business-hero-guide towa-note" aria-label="AI広報担当トワからひとこと">
            <div class="business-hero-scene" aria-hidden="true">{artwork}</div>
            <div class="towa-note-portrait" aria-hidden="true"><img src="/assets/towa/{escape(note['image'])}.webp" alt="" width="880" height="1168" loading="eager" fetchpriority="high" decoding="async"></div>
            <div class="business-hero-quote"><p class="towa-note-label"><span>AI広報担当</span><strong>トワ</strong><i aria-hidden="true">TOWA</i></p><p class="towa-note-message">{message}</p></div>
          </aside>
        </div>
      </div>
    </section>'''
