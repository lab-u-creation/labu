export const site = {
  name: 'LAB.U',
  companyName: '株式会社LAB.U',
  legalName: 'LAB.U, Inc.',
  tagline: 'EXPLORE. IMAGINE. CREATE.',
  description: 'LAB.Uは、マーケティングと実行支援に強い総合コンサルティング企業です。経営・事業の課題整理から、集客・営業・現場改善まで一貫して伴走。制作・システム・AIも課題解決の手段として活用します。',
  phoneDisplay: '03-5919-1170',
  phoneTel: '0359191170',
  phoneHours: '平日 10:00–19:00 / 問い合わせフォームもご利用ください',
  addressLines: ['東京都渋谷区千駄ヶ谷5-16-11', 'L’tia OFFICE YOYOGI 6F'],
  origin: 'https://labu.co.jp',
  themeColor: '#0758e8',
  positioning: 'マーケティングと実行に強い総合コンサルティング企業',
  nav: [
    { href: '/mission/', label: '私たちについて' },
    { href: '/business/', label: '事業案内' },
    { href: '/service/', label: 'サービス' },
    { href: '/column/', label: 'コラム' },
    { href: '/recruit/', label: '採用情報' },
  ],
  footerNav: [
    { href: '/mission/', label: '私たちについて' },
    { href: '/business/', label: '事業案内' },
    { href: '/service/', label: 'サービス' },
    { href: '/column/', label: 'コラム' },
    { href: '/recruit/', label: '採用情報' },
    { href: '/news/', label: 'お知らせ' },
    { href: '/contact/', label: 'お問い合わせ' },
    { href: '/privacy/', label: 'プライバシーポリシー' },
  ],
} as const;

export type SiteNavItem = (typeof site.nav)[number];
