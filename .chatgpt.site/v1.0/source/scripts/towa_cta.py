"""Shared Towa treatment for conversion actions; keep destinations and labels intact."""
from html import escape
import re


def cta_stage(pose='guide'):
    """Large, decorative portrait beside a primary inquiry action."""
    pose = pose if pose in ('guide', 'presenting', 'pointing') else 'guide'
    width, height = (773, 1024) if pose == 'guide' else (880, 1168)
    return f'''<div class="cta-towa-stage">
      <div class="cta-towa-portrait" aria-hidden="true"><img src="/assets/towa/{escape(pose)}.webp" alt="" width="{width}" height="{height}" loading="lazy" decoding="async"></div>
      <p class="cta-towa-signature">AI広報担当 <strong>トワ</strong></p>
    </div>'''


_ANCHOR = re.compile(r'<a\b(?P<attrs>[^>]*)>(?P<body>.*?)</a>', re.DOTALL)
_CLASS = re.compile(r'\bclass="([^"]*)"')
_HREF = re.compile(r'\bhref="([^"]*)"')


def decorate_ctas(markup):
    """Decorate contact actions at build time, including future imported services.

    Ordinary navigation and secondary details links keep their original design.
    Large contact bands have their own portrait. Stateful form buttons use a
    CSS image so contact-form.js can update their text without losing artwork.
    """
    def decorate(match):
        attrs, body = match['attrs'], match['body']
        href_match, class_match = _HREF.search(attrs), _CLASS.search(attrs)
        if not href_match or not class_match:
            return match[0]
        href = href_match[1]
        classes = class_match[1].split()
        if not (href.startswith('/contact/') or href.startswith('https://labu.co.jp/contact/') or href == '#inquiry-start' or 'data-towa-cta' in attrs):
            return match[0]
        if set(classes) & {'towa-cta-button', 'contact-main', 'btn-white', 'inquiry-primary'}:
            return match[0]
        if not set(classes) & {'btn', 'header-contact', 'text-link', 'service-link', 'service-cta'}:
            return match[0]
        header = 'header-contact' in classes
        classes += ['towa-cta-button'] + (['towa-cta-header'] if header else [])
        attrs = attrs[:class_match.start(1)] + ' '.join(classes) + attrs[class_match.end(1):]
        loading = 'eager' if header else 'lazy'
        portrait = f'<span class="cta-button-portrait" aria-hidden="true"><img src="/assets/towa/pointing.webp" alt="" width="880" height="1168" loading="{loading}" decoding="async"></span>'
        return f'<a{attrs}>{portrait}<span class="cta-button-label">{body}</span></a>'
    return _ANCHOR.sub(decorate, markup)
