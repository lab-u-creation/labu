export interface PageMeta {
  title: string;
  description?: string;
  route: string;
  bodyClass?: string;
  themeColor?: string;
  robots?: string;
  canonical?: string;
  ogTitle?: string;
  ogDescription?: string;
  ogType?: string;
  ogImage?: string;
  ogUrl?: string;
  stylesheets?: string[];
  preloads?: string[];
  scripts?: string[];
  jsonLd?: unknown;
}
