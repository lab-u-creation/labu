"""Home-page industry imagery: illustrative scenes, never client-logo claims."""

from html import escape


INDUSTRIES = (
    ("enterprise", "企業・オフィス", "OFFICE", "緑のある広場と高層オフィスビルのイメージ"),
    ("restaurant", "飲食店", "RESTAURANT", "木のカウンターと料理が並ぶ街の飲食店のイメージ"),
    ("manufacturing", "製造業", "MANUFACTURING", "自然光が入る清潔な工場の生産ラインのイメージ"),
    ("retail", "小売・店舗", "RETAIL", "雑貨と衣料品が並ぶ街の店舗のイメージ"),
    ("professional", "専門サービス", "PROFESSIONAL", "落ち着いた専門職のオフィス内装のイメージ"),
    ("hospitality", "宿泊・ホスピタリティ", "HOSPITALITY", "庭を望む宿泊施設のロビーのイメージ"),
)


def _items(duplicate=False):
    items = []
    for slug, label, english, alt in INDUSTRIES:
        image_alt = "" if duplicate else alt
        items.append(
            f'<li class="industry-strip-item"><figure>'
            f'<img src="/assets/industries/{slug}.webp" alt="{escape(image_alt)}" '
            f'width="960" height="540" loading="lazy" decoding="async">'
            f'<figcaption><span>{escape(label)}</span>'
            f'<small aria-hidden="true">{english}</small></figcaption>'
            f'</figure></li>'
        )
    return "".join(items)


def industry_strip():
    """Insert once after the hero, immediately before the existing blue ticker."""
    return f'''<section class="industry-strip" aria-labelledby="industry-strip-title">
  <div class="industry-strip-heading wrap">
    <div class="industry-strip-copy"><h2 id="industry-strip-title"><span>上場企業から、</span><span>街の飲食店まで</span></h2><p>必要な力を、必要なところへ。</p></div>
    <div class="industry-strip-meta"><p id="industry-strip-description">さまざまな事業を支える支援イメージ</p>
      <button class="industry-strip-toggle" type="button" data-motion-toggle aria-label="動きを止める" aria-pressed="false">
        <svg viewBox="0 0 20 20" width="20" height="20" fill="none" aria-hidden="true"><g class="industry-pause-icon"><path d="M7 5v10M13 5v10" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></g><path class="industry-play-icon" d="m7 4 9 6-9 6V4Z" fill="currentColor"/></svg><span class="visually-hidden" data-motion-label>動きを止める</span>
      </button>
    </div>
  </div>
  <div class="industry-strip-viewport" tabindex="0" role="region" aria-label="業種イメージ写真" aria-describedby="industry-strip-description">
    <div class="industry-strip-track">
      <ul class="industry-strip-group">{_items()}</ul>
      <ul class="industry-strip-group industry-strip-duplicate" aria-hidden="true" inert>{_items(duplicate=True)}</ul>
    </div>
  </div>
</section>'''
