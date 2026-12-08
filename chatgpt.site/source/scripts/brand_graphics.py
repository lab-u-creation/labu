"""Reusable LAB.U brand graphics. Decoration never replaces live content."""
from business_labels import area_title_html

def sculpture(theme='dark', extra='', eager=False):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'''<div class="sculpture-stage {extra}" data-scene-container>
      <img data-scene-fallback src="/assets/generated/fusion-sculpture.webp" alt="" width="1536" height="1024" {loading} decoding="async">
      <canvas data-fusion-scene data-scene-theme="{theme}" aria-hidden="true"></canvas>
    </div>'''


def flowing_lines(extra=''):
    return f'''<svg class="flowing-lines {extra}" viewBox="0 0 1000 660" fill="none" aria-hidden="true" focusable="false">
      <path class="flow-line" d="M-90 560C140 170 490 690 760 330S1040 90 1120 40"></path>
      <path class="flow-line secondary" d="M-130 600C160 260 470 720 810 350S1070 100 1150 80"></path>
      <path class="flow-line fine" d="M-60 480C200 100 540 620 780 260S1020 20 1120-60"></path>
    </svg>'''


def brand_ticker():
    phrase = '<span>EXPLORE.</span><span class="ticker-outline">IMAGINE.</span><span>CREATE.</span><i class="ticker-spark"></i>'
    return '<div class="brand-ticker" aria-hidden="true"><div class="ticker-track"><div>'+phrase+'</div><div>'+phrase+'</div></div></div>'


def fusion_panel():
    from business_content import AREAS
    disciplines = ''.join(f'<a href="/business/{a["slug"]}/"><span>{i:02d} / {a["en"]}</span><strong>{area_title_html(a["title"])}</strong></a>' for i,a in enumerate(AREAS,1))
    return f'''<section class="fusion-panel" aria-labelledby="fusion-title">
      <div class="fusion-light" aria-hidden="true"></div>{flowing_lines()}
      <div class="fusion-copy">
        <p class="eyebrow light">ONE TEAM. ALL THE WAY.</p>
        <h3 id="fusion-title">戦略から、<br>実行と<span>改善まで。</span></h3>
        <p>経営の課題を捉え、進む方向を描く。<br>集客・営業・現場の取り組みを動かす。<br>実行から学び、次の改善までつなぎます。</p>
        <a class="text-link fusion-link" href="/business/#strengths-heading">LAB.Uの強みを知る</a>
      </div>
      <div class="fusion-art" aria-hidden="true">{sculpture('dark')}<span class="fusion-art-word">CONNECT.</span></div>
      <div class="fusion-disciplines" aria-label="専門性を組み合わせた支援">
        {disciplines}
      </div>
    </section>'''
