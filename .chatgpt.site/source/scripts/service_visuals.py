"""Compact service imagery, separate from editable service and price copy.

Service marks are original brand assets. Other thumbnails illustrate the work
or deliverable; they are not client projects or production screenshots.
"""
from html import escape


ILLUSTRATIONS = {
    'strategy-planning': '課題と優先順位を実行計画に整理するイメージ',
    'management-support': '営業や経営の状況を確認し改善を続けるイメージ',
    'landing-page': '商品やサービスを伝えるランディングページの制作イメージ',
    'corporate-website': '会社の情報を整理したWebサイトの制作イメージ',
    'brand-creative': '色や書体、広告表現を揃えたブランド制作のイメージ',
    'requirements-planning': '業務の流れとシステム要件を整理するイメージ',
    'business-system': '顧客情報や日々の業務を管理するシステムのイメージ',
    'service-platform': '商品と購入の流れをつなぐEC・サービス基盤のイメージ',
    'ai-workflow-planning': '業務の中でAIを活用する場面を整理するイメージ',
    'ai-implementation': '社内文書を活用するAIアシスタントの導入イメージ',
    'ai-adoption': 'AIの使い方を学び日々の仕事に取り入れる研修のイメージ',
}

MARKETING_PLANS = {
    'web-ad-management': 'プロ運用スタンダードプラン',
    'marketing-advisor': '専属顧問プラン',
    'local-search': 'MEOプラン',
    'instagram-management': 'Instagram運用代行プラン',
}

AREA_FALLBACK = {
    'consulting': 'strategy-planning',
    'marketing': 'management-support',
    'creative': 'brand-creative',
    'system-development': 'business-system',
    'ai-transformation': 'ai-workflow-planning',
}


def offer_thumbnail(offer_id, area):
    if offer_id == 'ma-gear':
        src, alt, kind, width, height = '/assets/gear-logo.webp', 'M&A GEAR サービスロゴ', 'logo logo-gear', 1086, 362
    elif offer_id in MARKETING_PLANS:
        src, alt, kind, width, height = '/assets/offers/shukyaku-no-chikara.svg', '集客のチカラ シリーズロゴ', 'logo logo-shukyaku', 114, 104
    else:
        image_id = offer_id if offer_id in ILLUSTRATIONS else AREA_FALLBACK[area]
        src, alt, kind, width, height = f'/assets/offers/{image_id}.svg', ILLUSTRATIONS[image_id], 'illustration', 400, 300
    return f'<div class="offer-thumbnail offer-thumbnail-{kind}"><img src="{escape(src)}" alt="{escape(alt)}" width="{width}" height="{height}" loading="lazy" decoding="async"></div>'


def offer_name_html(name):
    """Prefer phrase boundaries while allowing unusually long names to wrap."""
    parts = name.split('・')
    return '<wbr>'.join(f'<span class="offer-title-chunk">{escape(part)}{"・" if i < len(parts) - 1 else ""}</span>' for i, part in enumerate(parts))


def marketing_series_intro():
    return '''<div class="pricing-series-intro"><div class="pricing-series-mark"><img src="/assets/offers/shukyaku-no-chikara-wordmark.svg" alt="集客のチカラ" width="140" height="24" loading="lazy" decoding="async"><span>WEB集客支援シリーズ</span></div><div><h3>集客の課題に合わせて、プランを選ぶ。</h3><p>広告運用・専属顧問・MEO・Instagram運用。<br class="desktop-only">「集客のチカラ」の各プランを、目的と運用体制に合わせてご紹介します。</p></div></div>'''
