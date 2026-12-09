"""A restrained, single Towa introduction on each business detail page.

The owner supplied the transparent portraits. These are original image files,
displayed with CSS only; the short lines are editorial introductions, not
testimonials or promises of measured outcomes.
"""
from html import escape


TOWA_NOTES = {
    'consulting': {
        'image': 'planning',
        'message': 'まずは経営の悩みから。一緒に、次の一歩を考えましょう。',
    },
    'marketing': {
        'image': 'thumbs-up',
        'message': 'お客様に選ばれる理由を、一緒に見つけましょう。',
    },
    'creative': {
        'image': 'presenting-left',
        'message': '伝えたい想いを、伝わるカタチに。',
    },
    'ai-transformation': {
        'image': 'tablet',
        'message': '日々の「ちょっと不便」から。AIと仕組みでできることを考えましょう。',
    },
}


def towa_note(slug):
    note = TOWA_NOTES.get(slug)
    if not note:
        return ''
    return f'''<aside class="towa-note" aria-label="AI広報担当トワからひとこと" data-reveal>
      <div class="towa-note-portrait" aria-hidden="true"><img src="/assets/towa/{escape(note['image'])}.webp" alt="" width="880" height="1168" loading="lazy" decoding="async"></div>
      <div class="towa-note-copy"><p class="towa-note-label"><span>AI広報担当</span><strong>トワ</strong></p><p class="towa-note-message">{escape(note['message'])}</p></div>
    </aside>'''
