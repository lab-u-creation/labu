import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const siteRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const repoRoot = path.resolve(siteRoot, '..');
const sourceRoot = path.join(repoRoot, '.chatgpt.site/public_html');
const pagesRoot = path.join(siteRoot, 'src/pages');

function attr(tag, name) {
  const match = tag.match(new RegExp(`${name}="([^"]*)"`, 'i'));
  return match?.[1] ?? '';
}

function metaContent(html, name) {
  const match = html.match(new RegExp(`<meta\\b[^>]*(?:name|property)="${name}"[^>]*>`, 'i'));
  return match ? attr(match[0], 'content') : '';
}

async function walk(dir) {
  const files = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) files.push(...await walk(full));
    else if (entry.name.endsWith('.html')) files.push(full);
  }
  return files;
}

function routeFromFile(file) {
  const relative = path.relative(sourceRoot, file).split(path.sep).join('/');
  if (relative === '404.html') return '/404.html';
  if (relative === 'index.html') return '/';
  return `/${relative.slice(0, -'/index.html'.length)}/`;
}

function isColumnTemplate(relative) {
  return relative === 'column/index.html'
    || relative.startsWith('column/labu-guide-')
    || relative.startsWith('column/page/')
    || relative.startsWith('column/category/');
}

function escapeAstro(html) {
  return html.replace(/[{}]/g, (char) => (char === '{' ? "{'{'}" : "{'}'}"));
}

function pageFile(relative) {
  if (relative === '404.html') return path.join(pagesRoot, '404.astro');
  if (relative === 'index.html') return path.join(pagesRoot, 'index.astro');
  return path.join(pagesRoot, relative.slice(0, -'index.html'.length), 'index.astro');
}

function layoutImport(file) {
  const relative = path.relative(path.dirname(file), path.join(siteRoot, 'src/components/layout/BaseLayout.astro'));
  const normalized = relative.split(path.sep).join('/');
  return normalized.startsWith('.') ? normalized : `./${normalized}`;
}

function renderPage(file, page, main) {
  const literal = !main.includes('<script') && !/[{}]/.test(main);
  const meta = JSON.stringify(page, null, 2);
  if (literal) {
    return `---
import BaseLayout from '${layoutImport(file)}';

const page = ${meta};
---

<BaseLayout page={page}>
${escapeAstro(main)}
</BaseLayout>
`;
  }
  const body = JSON.stringify(main).replaceAll('<', '\\u003c');
  return `---
import BaseLayout from '${layoutImport(file)}';

const page = ${meta};
const main = ${body};
---

<BaseLayout page={page}>
  <Fragment set:html={main} />
</BaseLayout>
`;
}

function renderRedirect(title, destination) {
  return `---
const destination = ${JSON.stringify(destination)};
---

<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>${title}</title>
  <meta name="robots" content="noindex,nofollow" />
  <noscript><meta http-equiv="refresh" content={\`0;url=\${destination}\`} /></noscript>
  <script is:inline define:vars={{ destination }}>
    location.replace(destination + location.search + (location.hash || ''));
  </script>
</head>
<body><a href={destination}>現在のページへ</a></body>
</html>
`;
}

const files = await walk(sourceRoot);
await mkdir(path.join(siteRoot, 'public'), { recursive: true });
await cp(path.join(sourceRoot, 'assets'), path.join(siteRoot, 'public/assets'), { recursive: true });
for (const name of ['robots.txt', 'sitemap.xml', 'release-settings.json']) {
  await cp(path.join(sourceRoot, name), path.join(siteRoot, 'public', name));
}
await mkdir(path.join(siteRoot, 'src/data/column'), { recursive: true });
await cp(path.join(repoRoot, '.chatgpt.site/source/content/column-articles.json'), path.join(siteRoot, 'src/data/column/articles.json'));
const index = JSON.parse(await readFile(path.join(sourceRoot, 'assets/column-index.json'), 'utf8'));
await writeFile(path.join(siteRoot, 'src/data/column/legacy.json'), `${JSON.stringify(index.articles.filter((item) => item.legacy), null, 2)}\n`);

await rm(path.join(pagesRoot, '[...slug].astro'), { force: true });
await rm(path.join(siteRoot, 'src/lib/pages.ts'), { force: true });

let written = 0;
for (const file of files) {
  const relative = path.relative(sourceRoot, file).split(path.sep).join('/');
  if (isColumnTemplate(relative)) continue;
  const html = await readFile(file, 'utf8');
  const target = pageFile(relative);
  await mkdir(path.dirname(target), { recursive: true });
  const main = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i);
  if (!main) {
    const destination = html.match(/destination="([^"]+)"/)?.[1] ?? '/';
    const title = html.match(/<title>([^<]*)<\/title>/i)?.[1] ?? 'LAB.U';
    await writeFile(target, renderRedirect(title, destination));
    written += 1;
    continue;
  }
  const bodyTag = html.match(/<body\b([^>]*)>/i)?.[0] ?? '<body>';
  const ld = html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/i);
  let jsonLd;
  if (ld) {
    try { jsonLd = JSON.parse(ld[1]); } catch { jsonLd = undefined; }
  }
  const page = {
    title: html.match(/<title>([^<]*)<\/title>/i)?.[1] ?? '',
    description: metaContent(html, 'description'),
    route: routeFromFile(file),
    bodyClass: attr(bodyTag, 'class'),
    themeColor: metaContent(html, 'theme-color') || '#0758e8',
    robots: metaContent(html, 'robots'),
    canonical: attr(html.match(/<link\b[^>]*rel="canonical"[^>]*>/i)?.[0] ?? '', 'href'),
    ogTitle: metaContent(html, 'og:title'),
    ogDescription: metaContent(html, 'og:description'),
    ogType: metaContent(html, 'og:type'),
    ogImage: metaContent(html, 'og:image'),
    ogUrl: metaContent(html, 'og:url'),
    stylesheets: [...html.matchAll(/<link\b[^>]*rel="stylesheet"[^>]*>/gi)].map((match) => attr(match[0], 'href')).filter(Boolean),
    preloads: [...html.matchAll(/<link\b[^>]*rel="preload"[^>]*>/gi)].map((match) => match[0]),
    scripts: [...html.matchAll(/<script\b[^>]*\bsrc="([^"]+)"[^>]*>\s*<\/script>/gi)].map((match) => match[1]),
    jsonLd,
  };
  const mainHtml = main[1].replaceAll('data-delivery-mode="preview"', 'data-delivery-mode="api"');
  await writeFile(target, renderPage(target, page, mainHtml));
  written += 1;
}

await rm(path.join(siteRoot, 'public_html'), { recursive: true, force: true });
console.log(`imported ${written} pages`);
