import articleData from '../data/column/articles.json';
import legacyData from '../data/column/legacy.json';
import type { PageMeta } from './page';
import { site } from '../config/site';

export const PAGE_SIZE = 12;

export const categories = {
  consulting: {
    name: '経営・コンサルティング',
    short: '経営・コンサルティング',
    service: '/service/consulting/',
    cta: '経営・事業の課題を相談する',
    headline: '経営の課題を、次の行動へ。',
    intro: '経営会議、事業計画、店舗改善。数字と現場をつなぐ実践のヒントをまとめています。',
  },
  ma: {
    name: 'M&A・事業承継',
    short: 'M&A・事業承継',
    service: 'https://ma-gear-labu.lab-u-8756.chatgpt.site/',
    cta: 'M&Aの進め方を相談する',
    headline: 'M&Aを、実行できる計画へ。',
    intro: '買収候補の探し方、条件の確認、買収後の準備。M&Aを検討するときの実務を整理します。',
  },
  marketing: {
    name: '集客・マーケティング',
    short: '集客・マーケティング',
    service: '/business/marketing/',
    cta: '集客・マーケティングを相談する',
    headline: '集客の課題を、一緒に整理。',
    intro: '広告、Web、店舗集客。顧客との接点を見直し、実行と改善につなげる考え方を紹介します。',
  },
  creative: {
    name: 'クリエイティブ',
    short: 'クリエイティブ',
    service: '/service/creative/',
    cta: 'Web・デザイン制作を相談する',
    headline: '伝えたい価値を、届く形に。',
    intro: 'Webサイト、LP、ブランド、営業資料。目的に合う制作と運用の進め方を解説します。',
  },
  'ai-dx': {
    name: 'AI導入・業務改革（DX・システム導入／開発）',
    short: 'AI・DX・システム',
    service: '/business/ai-transformation/',
    cta: 'AI・業務改善を相談する',
    headline: '日々の業務を、使いやすい仕組みへ。',
    intro: 'AI活用、業務の見直し、システムの導入・開発。現場で使い続けるための手順を紹介します。',
  },
} as const;

export type CategoryKey = keyof typeof categories;

export interface Article {
  id: string;
  slug: string;
  title: string;
  description: string;
  keyword?: string;
  lead?: string;
  sections: [string, string | null][];
  steps?: string[];
  stepDetails?: string[];
  closing?: string;
  publishedAt: string;
  updatedAt: string;
  categoryKey: CategoryKey;
  category: string;
  coverImage: string;
  related?: string[];
  problem?: string;
  status?: string;
}

export interface CardItem {
  id: string;
  slug: string;
  route: string;
  title: string;
  description: string;
  categoryKey: CategoryKey;
  category: string;
  publishedAt: string;
  updatedAt: string;
  coverImage: string;
  keyword?: string;
  legacy?: boolean;
}

export const columnStyles = [
  '/assets/style.css',
  '/assets/visual.css',
  '/assets/fusion-scene.css',
  '/assets/future.css',
  '/assets/business-details.css',
  '/assets/polish.css',
  '/assets/readability.css',
  '/assets/towa-cta.css',
  '/assets/column.css',
];

export const columnScripts = [
  '/assets/column.js',
  '/assets/app.js',
  '/assets/motion.js',
  '/assets/towa-motion.js',
  '/assets/fusion-scene.js',
];

const allIntro = '経営、集客、制作、AI・DX。現場で使える考え方と具体的な手順を、関心のあるテーマからお読みいただけます。';

function byDate<T extends { publishedAt?: string; id?: string }>(a: T, b: T) {
  const dateA = Number((a.publishedAt || '00000000').replaceAll('-', '').slice(0, 8));
  const dateB = Number((b.publishedAt || '00000000').replaceAll('-', '').slice(0, 8));
  if (dateA !== dateB) return dateB - dateA;
  return (a.id || '').localeCompare(b.id || '');
}

export const articles: Article[] = (articleData as Article[])
  .filter((item) => item.status === 'published')
  .map((item) => ({
    ...item,
    category: categories[item.categoryKey].name,
    coverImage: item.coverImage || '/assets/labu-portal.webp',
  }))
  .sort(byDate);

const articleCards: CardItem[] = articles.map((item) => ({
  id: item.id,
  slug: item.slug,
  route: `/column/${item.slug}/`,
  title: item.title,
  description: item.description,
  categoryKey: item.categoryKey,
  category: item.category,
  publishedAt: item.publishedAt,
  updatedAt: item.updatedAt,
  coverImage: item.coverImage,
  keyword: item.keyword ?? '',
  legacy: false,
}));

export const listingItems: CardItem[] = [...articleCards, ...(legacyData as CardItem[])].sort(byDate);

export function categoryRoute(category: string, number = 1) {
  const base = category === 'all' ? '/column/' : `/column/category/${category}/`;
  return number === 1 ? base : `${base}page/${number}/`;
}

export function dateLabel(value: string) {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(value || '');
  return match ? `${match[1]}.${match[2]}.${match[3]}` : '';
}

export function counts() {
  const result = Object.fromEntries(Object.keys(categories).map((key) => [key, 0])) as Record<CategoryKey, number>;
  for (const item of listingItems) result[item.categoryKey] += 1;
  return result;
}

export function pageCount(category: string) {
  const total = category === 'all' ? listingItems.length : listingItems.filter((item) => item.categoryKey === category).length;
  return Math.max(1, Math.ceil(total / PAGE_SIZE));
}

export function listing(category: string, number: number) {
  const entries = category === 'all' ? listingItems : listingItems.filter((item) => item.categoryKey === category);
  const pages = Math.max(1, Math.ceil(entries.length / PAGE_SIZE));
  const visible = entries.slice((number - 1) * PAGE_SIZE, number * PAGE_SIZE);
  const titleBase = category === 'all' ? 'LAB.U コラム' : `${categories[category as CategoryKey].name}のコラム`;
  const title = number > 1 ? `${titleBase}｜${number}ページ目` : titleBase;
  const intro = category === 'all' ? allIntro : categories[category as CategoryKey].intro;
  return {
    title,
    intro,
    entries,
    visible,
    total: entries.length,
    pages,
    start: entries.length ? (number - 1) * PAGE_SIZE + 1 : 0,
    end: Math.min(number * PAGE_SIZE, entries.length),
    route: categoryRoute(category, number),
  };
}

export function pagination(category: string, current: number, total: number) {
  if (total < 2) return [];
  const numbers = [...new Set([1, total, ...Array.from({ length: Math.min(total, current + 2) - Math.max(1, current - 2) + 1 }, (_, index) => Math.max(1, current - 2) + index)])].sort((a, b) => a - b);
  return numbers;
}

function tokens(item: { title?: string; keyword?: string; problem?: string }) {
  const words = [item.title, item.keyword, item.problem].filter(Boolean).join(' ');
  const found = new Set((words.toLowerCase().match(/[a-z0-9&]{2,}/g) ?? []));
  for (const part of words.match(/[一-龥ぁ-んァ-ヶー]{2,}/g) ?? []) {
    for (let index = 0; index < part.length - 1; index += 1) found.add(part.slice(index, index + 2));
  }
  return found;
}

export function relatedArticles(item: Article) {
  const lookup = new Map(articles.map((article) => [article.slug, article]));
  const chosen: Article[] = [];
  for (const slug of item.related ?? []) {
    const match = lookup.get(slug);
    if (match && match.categoryKey === item.categoryKey && match.slug !== item.slug && !chosen.includes(match)) chosen.push(match);
  }
  const focus = tokens(item);
  const pool = articles.filter((article) => article.slug !== item.slug && !chosen.includes(article));
  const relevance = (candidate: Article) => {
    const set = tokens(candidate);
    let shared = 0;
    for (const token of set) if (focus.has(token)) shared += 1;
    const union = new Set([...focus, ...set]).size;
    const similarity = shared / Math.max(1, union);
    const same = candidate.categoryKey === item.categoryKey ? 2 : item.categoryKey === 'ma' && candidate.categoryKey === 'consulting' ? 1 : 0;
    return [-same, -similarity, candidate.slug] as const;
  };
  pool.sort((a, b) => {
    const left = relevance(a);
    const right = relevance(b);
    if (left[0] !== right[0]) return left[0] - right[0];
    if (left[1] !== right[1]) return left[1] - right[1];
    return left[2].localeCompare(right[2]);
  });
  return [...chosen, ...pool].slice(0, 3);
}

export function readingMinutes(item: Article) {
  const text = JSON.stringify({
    lead: item.lead ?? null,
    sections: item.sections,
    stepDetails: item.stepDetails ?? null,
    closing: item.closing ?? null,
  });
  return Math.max(2, Math.ceil(text.length / 500));
}

function escapeHtml(value: string) {
  return value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
}

export function richText(value?: string | null) {
  if (!value) return '';
  return value.split(/\n\s*\n/).filter((part) => part.trim()).map((part) => `<p>${linkedText(part.trim())}</p>`).join('');
}

function linkedText(value: string) {
  const pattern = /https:\/\/[A-Za-z0-9._~:/?#\[\]@!$&()*+,;=%-]+/g;
  let output = '';
  let end = 0;
  for (const match of value.matchAll(pattern)) {
    const raw = match[0];
    const url = raw.replace(/[.,;:!?)]+$/, '');
    if (!url) continue;
    const start = match.index ?? 0;
    output += escapeHtml(value.slice(end, start));
    output += `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(url)}</a>`;
    end = start + url.length;
  }
  return output + escapeHtml(value.slice(end));
}

export function columnMeta(options: { title: string; description: string; route: string; ogType?: string; ogImage?: string; jsonLd?: unknown }): PageMeta {
  const canonical = `${site.origin}${options.route}`;
  return {
    title: `${options.title} | ${site.companyName}`,
    description: options.description,
    route: options.route,
    bodyClass: 'page-column',
    robots: 'index,follow',
    canonical,
    ogTitle: options.title,
    ogDescription: options.description,
    ogType: options.ogType ?? 'website',
    ogImage: options.ogImage ?? `${site.origin}/assets/labu-portal.webp`,
    ogUrl: canonical,
    stylesheets: columnStyles,
    preloads: ['<link rel="preload" href="/assets/fonts/noto-jp-regular.woff" as="font" type="font/woff" crossorigin>'],
    scripts: columnScripts,
    jsonLd: options.jsonLd,
  };
}

export function articleJsonLd(item: Article) {
  const route = `/column/${item.slug}/`;
  const canonical = `${site.origin}${route}`;
  const image = item.coverImage.startsWith('/') ? `${site.origin}${item.coverImage}` : item.coverImage;
  return {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'BlogPosting',
        '@id': `${canonical}#article`,
        url: canonical,
        mainEntityOfPage: { '@type': 'WebPage', '@id': canonical },
        headline: item.title,
        description: item.description,
        datePublished: item.publishedAt,
        dateModified: item.updatedAt,
        inLanguage: 'ja',
        articleSection: item.category,
        image,
        author: { '@type': 'Organization', name: site.companyName, url: `${site.origin}/` },
        publisher: {
          '@type': 'Organization',
          name: site.companyName,
          url: `${site.origin}/`,
          logo: { '@type': 'ImageObject', url: `${site.origin}/assets/labu-logo-official.webp` },
        },
      },
      {
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'ホーム', item: `${site.origin}/` },
          { '@type': 'ListItem', position: 2, name: 'コラム', item: `${site.origin}/column/` },
          { '@type': 'ListItem', position: 3, name: item.category, item: `${site.origin}${categoryRoute(item.categoryKey)}` },
          { '@type': 'ListItem', position: 4, name: item.title, item: canonical },
        ],
      },
    ],
  };
}
