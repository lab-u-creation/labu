#!/usr/bin/env python3
"""Configure this offline export's origin and search visibility. No network I/O."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import quote, urlsplit
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace

from lxml import html

PACKAGE = Path(__file__).resolve().parents[1]
PREVIEW_ORIGIN = 'https://labu-corporate-renewal.lab-u-8756.chatgpt.site'
DEFAULT_ORIGIN = 'https://labu.co.jp'


def valid_origin(value: str) -> str:
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or
            parsed.password or parsed.path not in ('', '/') or parsed.query or parsed.fragment):
        raise argparse.ArgumentTypeError('Use an HTTPS domain origin, without a path, credentials, query or fragment.')
    return f'https://{parsed.netloc}'


def configure(directory: Path, origin: str, mode: str) -> dict:
    directory = directory.resolve()
    if not (directory / 'index.html').is_file():
        raise ValueError(f'No index.html in {directory}')
    pages = sorted(directory.rglob('*.html'))
    origins = {PREVIEW_ORIGIN, DEFAULT_ORIGIN}
    # Read the previous configuration from this artifact, never from runtime state.
    config_path = directory / 'release-settings.json'
    if config_path.is_file():
        origins.add(json.loads(config_path.read_text(encoding='utf-8'))['origin'])

    def rebase(value):
        if isinstance(value, str):
            for previous in origins:
                if value == previous or value.startswith(previous + '/'):
                    return origin + value[len(previous):]
            return value
        if isinstance(value, list):
            return [rebase(v) for v in value]
        if isinstance(value, dict):
            return {k: rebase(v) for k, v in value.items()}
        return value

    indexable = []
    forms = []
    for path in pages:
        raw = path.read_text(encoding='utf-8')
        doc = html.fromstring(raw)
        head = doc.find('head')
        if head is None:
            raise ValueError(f'Missing head: {path}')
        relative = path.relative_to(directory).as_posix()
        route = '/' if relative == 'index.html' else '/' + relative.removesuffix('index.html')
        special = relative == '404.html' or bool(doc.xpath('//script[contains(text(), "location.replace(")]'))
        for el in doc.xpath('//*[@href or @src or @content]'):
            for attr in ('href', 'src', 'content'):
                if el.get(attr):
                    el.set(attr, rebase(el.get(attr)))
        for script in doc.xpath('//script[@type="application/ld+json"]'):
            if script.text:
                script.text = json.dumps(rebase(json.loads(script.text)), ensure_ascii=False, separators=(',', ':'))
        robots = doc.xpath('//meta[translate(@name,"ABCDEFGHIJKLMNOPQRSTUVWXYZ","abcdefghijklmnopqrstuvwxyz")="robots"]')
        for el in robots:
            el.getparent().remove(el)
        head.append(html.Element('meta', name='robots', content='index,follow' if mode == 'production' and not special else 'noindex,nofollow'))
        canonicals = doc.xpath('//link[@rel="canonical"]')
        for el in canonicals:
            el.getparent().remove(el)
        if not special:
            canonical = origin + quote(route, safe='/')
            head.append(html.Element('link', rel='canonical', href=canonical))
            indexable.append(canonical)
        if doc.xpath('//*[@data-delivery-mode="preview"]'):
            forms.append(route)
        path.write_text('<!doctype html>\n' + html.tostring(doc, encoding='unicode', method='html'), encoding='utf-8')

    namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    register_namespace('', namespace)
    sitemap = Element(f'{{{namespace}}}urlset')
    for location in sorted(set(indexable)):
        node = SubElement(sitemap, f'{{{namespace}}}url')
        SubElement(node, f'{{{namespace}}}loc').text = location
    ElementTree(sitemap).write(directory / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    rules = f'User-agent: *\nAllow: /\nSitemap: {origin}/sitemap.xml\n' if mode == 'production' else 'User-agent: *\nDisallow: /\n'
    (directory / 'robots.txt').write_text(rules, encoding='utf-8')
    config = {'version': '1.1', 'origin': origin, 'mode': mode, 'contact_delivery': 'preview_requires_integration'}
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {'html_files': len(pages), 'sitemap_urls': len(indexable), 'origin': origin, 'mode': mode,
            'forms_requiring_integration': forms, 'note': 'This only updates local files; it does not publish or enable mail delivery.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origin', type=valid_origin, default=DEFAULT_ORIGIN)
    parser.add_argument('--mode', choices=('production', 'staging'), required=True)
    parser.add_argument('--directory', type=Path, default=PACKAGE / 'public_html')
    args = parser.parse_args()
    print(json.dumps(configure(args.directory, args.origin, args.mode), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
