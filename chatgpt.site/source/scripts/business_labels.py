"""Readable business labels without shortening the published category name."""
from html import escape


def area_title_html(title):
    """Keep the merged area name and its scope together at distinct type sizes."""
    if title.startswith('AI導入・業務改革（'):
        main, note = title.split('（', 1)
        return f'<span class="business-title-main">{escape(main)}</span><span class="business-title-note">（{escape(note)}</span>'
    return escape(title)
