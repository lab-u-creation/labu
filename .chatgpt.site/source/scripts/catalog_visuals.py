"""Small, decorative service diagrams for the workbook-backed catalogue.

These are conceptual diagrams, not client work or screenshots of live tools.
All product labels and accessible descriptions belong to the surrounding card.
Existing service marks are used unchanged when a branded service is shown.
"""
from html import escape


PRODUCT_MOTIFS = {
    # Consulting: the deliverable or work involved, rather than stock portraits.
    'management-quick-diagnosis': 'report',
    'management-advisory': 'research',
    'midterm-business-plan': 'roadmap',
    'profitability-analysis': 'metrics',
    'kpi-management-accounting': 'metrics',
    'business-opportunity-discovery': 'research',
    'customer-needs-research': 'research',
    'business-financial-planning': 'finance',
    'new-business-mentoring': 'roadmap',
    'operations-quick-diagnosis': 'report',
    'workflow-visualization': 'workflow',
    'workflow-automation-advisory': 'workflow',
    'improvement-retainer': 'operations',
    'startup-business-planning': 'roadmap',
    'startup-finance-support': 'finance',
    'startup-brand-package': 'brand',
    'gourmet-site-optimization': 'store',
    'restaurant-menu-strategy': 'document',
    'restaurant-repeat-program': 'store',
    'store-acquisition-campaign': 'campaign',
    'store-pricing-design': 'document',
    'store-retention-improvement': 'store',
    # Creative: print, brand, packaging, garment and interface work.
    'creative-design-support': 'layout',
    'creative-advisor': 'report',
    'logo-design': 'brand',
    'brand-identity': 'brand',
    'company-brochure': 'document',
    'sales-material-design': 'document',
    'flyer-design': 'campaign',
    'store-promotion-package': 'store',
    'uniform-design': 'apparel',
    'package-design': 'package',
    'package-renewal': 'package',
    'landing-page': 'website',
    'corporate-website': 'website',
    'recruitment-website': 'website',
    'ecommerce-website': 'store',
    'owned-media': 'knowledge',
    'campaign-website': 'campaign',
    'ui-improvement': 'layout',
    # AI and DX stay in one business area, with distinct concrete motifs.
    'ai-diagnosis': 'report',
    'ai-usage-guidelines': 'report',
    'generative-ai-tool-setup': 'system',
    'internal-ai-assistant': 'ai',
    'ai-proof-of-concept': 'workflow',
    'knowledge-search-ai': 'knowledge',
    'customer-ai-chatbot': 'ai',
    'ai-agent-automation': 'workflow',
    'ai-foundation-training': 'training',
    'role-specific-ai-training': 'training',
    'ai-advisory': 'research',
    'system-current-state-review': 'report',
    'nocode-business-app': 'system',
    'crm-sfa-implementation': 'system',
    'accounting-expense-system': 'finance',
    'electronic-contract-workflow': 'workflow',
    'reservation-pos-store-system': 'store',
    'small-task-automation': 'workflow',
    'custom-business-system': 'system',
    'customer-member-portal': 'website',
    'system-data-integration': 'database',
    'bi-dashboard': 'metrics',
    'outsourced-it-operations': 'operations',
    'system-maintenance-operations': 'operations',
}

AREA_MOTIFS = {
    'consulting': 'roadmap',
    'marketing': 'campaign',
    'creative': 'layout',
    'ai-transformation': 'workflow',
    'system-development': 'system',
}

LOGOS = {
    'chikara-meo': ('/assets/offers/shukyaku-no-chikara-wordmark.svg', 140, 24),
    'ma-gear': ('/assets/gear-logo.webp', 1086, 362),
}

# Diagrams share a 112 x 84 canvas, navy outlines and a single blue accent.
# No IDs, filters or definitions are needed, so repeated thumbnails are safe.
MOTIFS = {
    'report': '''
      <path d="M25 14h38l13 13v43H25z" fill="white"/>
      <path d="M63 14v13h13M35 25h17M35 35h28M35 42h20"/>
      <rect x="34" y="53" width="6" height="8" fill="#9fb9e3" stroke="none"/>
      <rect x="44" y="48" width="6" height="13" fill="#9fb9e3" stroke="none"/>
      <rect x="54" y="44" width="6" height="17" fill="#0054ff" stroke="none"/>
      <path d="M65 54l7 7 14-18" stroke="#0054ff" stroke-width="3"/>
    ''',
    'roadmap': '''
      <path d="M14 60h84M25 60V44m30 16V31m30 29V18" stroke="#9fb0c6"/>
      <rect x="14" y="34" width="22" height="15" rx="2" fill="white"/>
      <rect x="44" y="22" width="22" height="15" rx="2" fill="#e4edff"/>
      <rect x="74" y="10" width="22" height="15" rx="2" fill="#0054ff" stroke="#0054ff"/>
      <path d="M36 41h8m22-12h8M20 40h10m20-12h10"/>
      <path d="M80 16h10" stroke="white"/>
      <path d="M23 70h35m8 0h21" stroke="#9fb0c6"/>
    ''',
    'metrics': '''
      <rect x="14" y="14" width="84" height="56" rx="3" fill="white"/>
      <path d="M14 25h84M21 20h8m6 0h4M22 60V34" stroke="#9fb0c6"/>
      <path d="M22 60h41" stroke="#9fb0c6"/>
      <path d="M28 53V45m11 8V40m11 13V33m11 20V27" stroke="#0054ff" stroke-width="5"/>
      <rect x="73" y="34" width="16" height="11" rx="1" fill="#e4edff" stroke="none"/>
      <path d="M74 53h14m-14 6h10"/>
    ''',
    'research': '''
      <path d="M15 18h50v30H42L31 58V48H15z" fill="white"/>
      <path d="M24 28h29m-29 8h21"/>
      <path d="M64 37h31v25h-9l-9 8v-8H64z" fill="#e4edff" stroke="#0054ff"/>
      <path d="M72 46h15m-15 8h9" stroke="#0054ff"/>
      <path d="M22 66h32" stroke="#9fb0c6"/>
    ''',
    'workflow': '''
      <rect x="10" y="31" width="23" height="22" rx="2" fill="white"/>
      <rect x="45" y="14" width="23" height="22" rx="2" fill="#0054ff" stroke="#0054ff"/>
      <rect x="45" y="51" width="23" height="22" rx="2" fill="white"/>
      <rect x="80" y="31" width="23" height="22" rx="2" fill="#e4edff"/>
      <path d="M33 42h5V25h7m-7 17v20h7m23-37h5v17h7m-12 20h5V42" stroke="#9fb0c6"/>
      <path d="M16 39h11m-11 6h7m24 14h11m-11 6h7m25-26h11m-11 6h7"/>
      <path d="M51 22h11m-11 6h7" stroke="white"/>
    ''',
    'finance': '''
      <path d="M17 16h47v52H17z" fill="white"/>
      <path d="M25 26h30m-30 11h30m-30 10h30m-30 10h30M43 32v30" stroke="#9fb0c6"/>
      <rect x="58" y="34" width="35" height="39" rx="3" fill="#e4edff"/>
      <rect x="64" y="40" width="23" height="9" fill="white" stroke="#0054ff"/>
      <path d="M65 56h3m7 0h3m7 0h1m-21 8h3m7 0h3m7 0h1" stroke="#0054ff" stroke-width="3"/>
    ''',
    'brand': '''
      <rect x="14" y="16" width="57" height="48" rx="2" fill="white"/>
      <path d="M26 50l12-24 12 24m-19-8h14" stroke-width="2.5"/>
      <path d="M55 29h7m-7 8h7m-7 8h7" stroke="#9fb0c6"/>
      <rect x="54" y="52" width="17" height="17" rx="1" fill="#142b4a"/>
      <rect x="71" y="52" width="17" height="17" rx="1" fill="#0054ff" stroke="#0054ff"/>
      <rect x="88" y="52" width="10" height="17" rx="1" fill="#dbe7fc" stroke="#9fb0c6"/>
    ''',
    'document': '''
      <path d="M15 19h39l8 5 8-5h27v48H70l-8 4-8-4H15z" fill="white"/>
      <path d="M62 24v47M24 29h26m-26 8h26m-26 8h17m-17 12h26M71 51h18m-18 7h12" stroke="#9fb0c6"/>
      <rect x="72" y="29" width="17" height="14" rx="1" fill="#0054ff" stroke="#0054ff"/>
      <path d="M76 39l4-4 5 3" stroke="white"/>
    ''',
    'store': '''
      <path d="M20 31h64v38H20z" fill="white"/>
      <path d="M20 18h64l6 15H14z" fill="#e4edff"/>
      <path d="M30 18l-3 15m16-15-1 15m15-15 1 15m13-15 3 15" stroke="#0054ff"/>
      <rect x="28" y="41" width="20" height="18" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M57 69V41h18v28M62 52h2"/>
      <path d="M88 46h13v23H88z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M91 52h7m-7 5h7m-7 5h4" stroke="white"/>
    ''',
    'package': '''
      <path d="M28 29l28-14 28 14v32L56 75 28 61z" fill="white"/>
      <path d="M28 29l28 14 28-14M56 43v32M42 22l28 14"/>
      <path d="M42 22l14-7 28 14-14 7z" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M35 41l14 7v13l-14-7z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M64 52l12-6m-12 13 12-6" stroke="#9fb0c6"/>
    ''',
    'website': '''
      <rect x="12" y="15" width="73" height="49" rx="3" fill="white"/>
      <path d="M12 25h73M19 20h3m4 0h3m4 0h3" stroke="#9fb0c6"/>
      <rect x="19" y="32" width="33" height="8" rx="1" fill="#0054ff" stroke="none"/>
      <path d="M19 47h25m-25 6h20M57 32h20v21H57z" stroke="#9fb0c6"/>
      <path d="M48 64v6m-15 0h30"/>
      <rect x="76" y="36" width="22" height="36" rx="3" fill="white"/>
      <rect x="81" y="43" width="12" height="14" rx="1" fill="#e4edff" stroke="none"/>
      <path d="M81 62h12m-8 5h4" stroke="#0054ff"/>
    ''',
    'campaign': '''
      <rect x="18" y="13" width="51" height="58" rx="2" fill="white"/>
      <path d="M26 23h22m-22 6h15M26 55h32m-32 7h20" stroke="#9fb0c6"/>
      <path d="M30 41l23-10v21L30 44z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M30 41h-6v4h6m6 1 4 8h6l-5-10"/>
      <path d="M61 33l8-3m-8 11h11m-11 8 8 3" stroke="#0054ff"/>
      <path d="M79 22h13v28H79z" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M83 28h5m-5 6h5M78 64h16m-8-8v16" stroke="#0054ff"/>
    ''',
    'layout': '''
      <rect x="14" y="17" width="67" height="48" rx="2" fill="white"/>
      <path d="M14 27h67M22 22h16" stroke="#9fb0c6"/>
      <rect x="22" y="34" width="18" height="22" fill="#e4edff" stroke="#9fb0c6"/>
      <rect x="47" y="34" width="25" height="8" fill="#0054ff" stroke="#0054ff"/>
      <path d="M47 49h25m-25 7h17" stroke="#9fb0c6"/>
      <path d="M74 44l24 14-12 3-5 12z" fill="white" stroke-width="2"/>
      <path d="M14 12v-3m-5 8H6m75-5V9M14 70v3" stroke="#0054ff"/>
    ''',
    'training': '''
      <path d="M17 15h78v41H17z" fill="white"/>
      <path d="M56 56v12m-12 6 12-6 12 6" stroke="#9fb0c6"/>
      <path d="M29 25h28m-28 8h20m-20 8h24"/>
      <path d="M70 25l13 10-13 10z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M13 73v-7c0-7 17-7 17 0v7m52 0v-7c0-7 17-7 17 0v7" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M17 56a4 4 0 1 0 8 0a4 4 0 1 0-8 0m69 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0" fill="white"/>
    ''',
    'ai': '''
      <path d="M15 19h68v37H48L35 67V56H15z" fill="white"/>
      <path d="M26 30h30m-30 8h39m-39 8h25" stroke="#9fb0c6"/>
      <path d="M82 36l4 12 12 4-12 4-4 12-4-12-12-4 12-4z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M87 17l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#e4edff" stroke="#9fb0c6"/>
    ''',
    'knowledge': '''
      <path d="M16 17h43v47H16z" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M24 23h43v47H24z" fill="white"/>
      <path d="M33 32h24m-24 8h24m-24 8h17m-17 8h24" stroke="#9fb0c6"/>
      <circle cx="78" cy="45" r="12" fill="white" stroke="#0054ff" stroke-width="2"/>
      <path d="M87 54l12 13" stroke="#0054ff" stroke-width="4"/>
      <path d="M73 45h10m-5-5v10" stroke="#0054ff"/>
    ''',
    'database': '''
      <path d="M13 23v35c0 10 31 10 31 0V23" fill="white"/>
      <ellipse cx="28.5" cy="23" rx="15.5" ry="6" fill="#e4edff"/>
      <path d="M13 37c0 9 31 9 31 0m-31 14c0 9 31 9 31 0" stroke="#9fb0c6"/>
      <path d="M68 23v35c0 10 31 10 31 0V23" fill="white"/>
      <ellipse cx="83.5" cy="23" rx="15.5" ry="6" fill="#e4edff"/>
      <path d="M68 37c0 9 31 9 31 0m-31 14c0 9 31 9 31 0" stroke="#9fb0c6"/>
      <path d="M49 35h14m-4-4 4 4-4 4M63 52H49m4-4-4 4 4 4" stroke="#0054ff" stroke-width="2"/>
    ''',
    'system': '''
      <rect x="13" y="15" width="86" height="55" rx="3" fill="white"/>
      <path d="M13 26h86M32 26v44M20 21h9" stroke="#9fb0c6"/>
      <path d="M20 35h5m-5 9h5m-5 9h5m-5 9h5"/>
      <rect x="40" y="34" width="21" height="12" rx="1" fill="#0054ff" stroke="#0054ff"/>
      <rect x="68" y="34" width="22" height="12" rx="1" fill="#e4edff" stroke="#9fb0c6"/>
      <path d="M40 54h50m-50 7h29" stroke="#9fb0c6"/>
    ''',
    'operations': '''
      <rect x="13" y="18" width="58" height="41" rx="3" fill="white"/>
      <path d="M13 28h58M20 23h13M24 45h8l5-8 6 14 5-9h11" stroke="#9fb0c6"/>
      <path d="M42 59v9m-13 0h26"/>
      <path d="M80 33l18 7v15c0 10-18 19-18 19S62 65 62 55V40z" fill="#e4edff" stroke="#0054ff"/>
      <path d="M71 53l6 6 12-14" stroke="#0054ff" stroke-width="2.5"/>
    ''',
    'apparel': '''
      <path d="M38 17l-18 9-9 18 15 7 7-12v33h46V39l7 12 15-7-9-18-18-9c-4 13-32 13-36 0z" fill="white"/>
      <path d="M38 17c1 22 35 22 36 0M33 39V28m46 11V28" stroke="#9fb0c6"/>
      <path d="M45 44h22v13H45z" fill="#0054ff" stroke="#0054ff"/>
      <path d="M49 50h14M40 65h32" stroke="#e4edff"/>
    ''',
}


def catalog_thumbnail(product_id, area):
    """Return a lightweight decorative thumbnail with safe area fallbacks."""
    if product_id in LOGOS:
        src, width, height = LOGOS[product_id]
        return (
            '<span class="catalog-thumb catalog-thumb-logo" aria-hidden="true">'
            f'<img src="{escape(src, quote=True)}" alt="" '
            f'width="{width}" height="{height}" loading="lazy" decoding="async" '
            'style="object-fit:contain">'
            '</span>'
        )
    motif = PRODUCT_MOTIFS.get(product_id, AREA_MOTIFS.get(area, 'report'))
    return (
        f'<span class="catalog-thumb catalog-thumb-{escape(motif, quote=True)}" aria-hidden="true">'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 84" '
        'width="112" height="84" focusable="false" aria-hidden="true">'
        '<g fill="none" stroke="#142b4a" stroke-width="1.4" '
        'stroke-linecap="round" stroke-linejoin="round">'
        f'{MOTIFS[motif]}</g></svg></span>'
    )
