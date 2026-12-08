import { readFileSync, readdirSync, statSync } from 'node:fs';
import path from 'node:path';

const sourceRoot = path.resolve(process.cwd(), '../chatgpt.site/public_html');

export interface SourcePage {
  route: string;
  slug: string | undefined;
  kind: 'page' | 'redirect';
  title: string;
  description: string;
  themeColor: string;
  robots: string;
  canonical: string;
  ogTitle: string;
  ogDescription: string;
  ogType: string;
  ogImage: string;
  ogUrl: string;
  bodyClass: string;
  stylesheets: string[];
  preloads: string[];
  scripts: string[];
  mainHtml: string;
  headHtml: string;
  bodyHtml: string;
}

function walk(dir: string): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = path.join(dir, entry);
    if (statSync(full).isDirectory()) files.push(...walk(full));
    else if (entry.endsWith('.html')) files.push(full);
  }
  return files;
}

function attr(tag: string, name: string): string {
  const match = tag.match(new RegExp(`${name}="([^"]*)"`, 'i'));
  return match?.[1] ?? '';
}

function metaContent(html: string, name: string): string {
  const match = html.match(new RegExp(`<meta\\b[^>]*(?:name|property)="${name}"[^>]*>`, 'i'));
  return match ? attr(match[0], 'content') : '';
}

function routeFromFile(file: string): string {
  const relative = path.relative(sourceRoot, file).split(path.sep).join('/');
  if (relative === '404.html') return '/404.html';
  if (relative === 'index.html') return '/';
  return `/${relative.slice(0, -'/index.html'.length)}/`;
}

export function loadSourcePages(): SourcePage[] {
  return walk(sourceRoot)
    .filter((file) => path.basename(file) !== '404.html')
    .map((file) => parsePage(file))
    .sort((a, b) => a.route.localeCompare(b.route, 'ja'));
}

export function loadNotFoundPage(): SourcePage {
  return parsePage(path.join(sourceRoot, '404.html'));
}

function parsePage(file: string): SourcePage {
  const html = readFileSync(file, 'utf8');
  const route = routeFromFile(file);
  const title = html.match(/<title>([^<]*)<\/title>/i)?.[1] ?? '';
  const bodyTag = html.match(/<body\b([^>]*)>/i)?.[0] ?? '<body>';
  const bodyClass = attr(bodyTag, 'class');
  const main = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i);
  const head = html.match(/<head>([\s\S]*?)<\/head>/i)?.[1] ?? '';
  const body = html.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i)?.[1] ?? '';
  const stylesheets = [...html.matchAll(/<link\b[^>]*rel="stylesheet"[^>]*>/gi)]
    .map((match) => attr(match[0], 'href'))
    .filter(Boolean);
  const preloads = [...html.matchAll(/<link\b[^>]*rel="preload"[^>]*>/gi)].map((match) => match[0]);
  const scripts = [...html.matchAll(/<script\b[^>]*\bsrc="([^"]+)"[^>]*>\s*<\/script>/gi)].map((match) => match[1]);
  const kind = main ? 'page' : 'redirect';
  const mainHtml = (main?.[1] ?? '').replaceAll('data-delivery-mode="preview"', 'data-delivery-mode="api"');

  return {
    route,
    slug: route === '/' ? undefined : route.replace(/^\/|\/$/g, ''),
    kind,
    title,
    description: metaContent(html, 'description'),
    themeColor: metaContent(html, 'theme-color') || '#0758e8',
    robots: metaContent(html, 'robots'),
    canonical: attr(html.match(/<link\b[^>]*rel="canonical"[^>]*>/i)?.[0] ?? '', 'href'),
    ogTitle: metaContent(html, 'og:title'),
    ogDescription: metaContent(html, 'og:description'),
    ogType: metaContent(html, 'og:type'),
    ogImage: metaContent(html, 'og:image'),
    ogUrl: metaContent(html, 'og:url'),
    bodyClass,
    stylesheets,
    preloads,
    scripts,
    mainHtml,
    headHtml: head,
    bodyHtml: body,
  };
}
