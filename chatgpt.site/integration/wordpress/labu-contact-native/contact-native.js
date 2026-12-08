/* Presentation only. CF7 owns all network requests and anti-spam checks. */
(() => {
  'use strict';
  const catalog = {
  "areas": {
    "general": "まだ決まっていない",
    "consulting": "コンサルティング",
    "marketing": "マーケティング",
    "creative": "クリエイティブ",
    "ai-transformation": "AI導入・業務改革（DX・システム導入／開発）"
  },
  "services": {
    "consulting": "コンサルティングサービス",
    "strategy-planning": "経営診断・事業計画",
    "management-support": "経営顧問・現場改善",
    "ma-gear": "M&A GEAR",
    "management-quick-diagnosis": "経営クイック診断",
    "management-advisory": "経営顧問(月額顧問)",
    "midterm-business-plan": "中期経営計画策定",
    "profitability-analysis": "事業・収益性分析",
    "kpi-management-accounting": "KPI設計・管理会計構築",
    "business-opportunity-discovery": "事業機会探索・テーマ選定",
    "customer-needs-research": "顧客ニーズ調査・インタビュー",
    "business-financial-planning": "事業計画・収支シミュレーション",
    "new-business-mentoring": "新規事業 伴走支援",
    "operations-quick-diagnosis": "業務クイック診断",
    "workflow-visualization": "業務可視化・棚卸し",
    "workflow-automation-advisory": "業務自動化支援(RPA・生成AI)",
    "improvement-retainer": "改善定着・伴走支援",
    "startup-business-planning": "創業プラン設計・事業計画書作成",
    "startup-finance-support": "創業融資支援",
    "startup-brand-package": "創業ブランド立ち上げパック",
    "gourmet-site-optimization": "グルメサイト集客改善",
    "restaurant-menu-strategy": "メニュー戦略・客単価アップ設計",
    "restaurant-repeat-program": "リピート・常連化施策",
    "store-acquisition-campaign": "新規客獲得キャンペーン・Web広告運用",
    "store-pricing-design": "メニュー・料金設計の見直し",
    "store-retention-improvement": "リピート率・次回予約率の改善",
    "shukyaku-no-chikara": "集客のチカラ（シリーズ全体のご相談）",
    "web-ad-management": "集客のチカラ｜プロ運用スタンダードプラン",
    "marketing-advisor": "集客のチカラ｜専属顧問プラン",
    "local-search": "集客のチカラ｜MEOプラン",
    "instagram-management": "集客のチカラ｜Instagram運用代行プラン",
    "customer-contact": "ジシャコール｜コールセンター内製化支援",
    "creative": "クリエイティブサービス",
    "landing-page": "ランディングページ制作",
    "corporate-website": "コーポレートサイト制作・改修",
    "brand-creative": "ブランド・販促クリエイティブ",
    "creative-design-support": "月額デザインサポート",
    "creative-advisor": "クリエイティブ顧問",
    "logo-design": "ロゴデザイン",
    "brand-identity": "CI/VI開発",
    "company-brochure": "会社案内・パンフレット",
    "sales-material-design": "営業資料・提案書デザイン",
    "flyer-design": "チラシ・フライヤー",
    "store-promotion-package": "店舗販促物 一式パック",
    "uniform-design": "制服・ユニフォームデザイン",
    "package-design": "パッケージデザイン",
    "package-renewal": "パッケージリニューアル",
    "recruitment-website": "採用サイト制作",
    "ecommerce-website": "ECサイト構築",
    "owned-media": "オウンドメディア構築",
    "campaign-website": "キャンペーン・特設サイト制作",
    "ui-improvement": "既存サービス・サイトのUI改善",
    "ai-workflow-planning": "業務診断・AI活用設計",
    "ai-implementation": "AI導入・アシスタント開発",
    "ai-adoption": "AI運用・研修支援",
    "requirements-planning": "業務整理・要件定義",
    "business-system": "業務ツール導入・システム開発",
    "service-platform": "顧客ポータル・サービス基盤開発",
    "ai-diagnosis": "AI活用診断",
    "ai-usage-guidelines": "AI利用ガイドライン策定",
    "generative-ai-tool-setup": "生成AIツール導入支援",
    "internal-ai-assistant": "社内専用AIアシスタント構築",
    "ai-proof-of-concept": "PoC（概念実証）",
    "knowledge-search-ai": "社内ナレッジ検索AI（RAG）構築",
    "customer-ai-chatbot": "AIチャットボット構築",
    "ai-agent-automation": "AIエージェント・業務自動化開発",
    "ai-foundation-training": "生成AI基礎研修",
    "role-specific-ai-training": "職種別AI実践研修",
    "ai-advisory": "AI活用 伴走支援（AI顧問）",
    "system-current-state-review": "システム現状調査（技術診断）",
    "nocode-business-app": "ノーコード業務アプリ構築（kintone等）",
    "crm-sfa-implementation": "CRM・SFA導入構築",
    "accounting-expense-system": "会計・経費・請求システム導入",
    "electronic-contract-workflow": "電子契約・ワークフロー導入",
    "reservation-pos-store-system": "予約・POS・店舗システム導入",
    "small-task-automation": "小規模自動化ツール開発",
    "custom-business-system": "業務システム開発（オーダーメイド）",
    "customer-member-portal": "顧客向けポータル・会員サイト開発",
    "system-data-integration": "システム間データ連携構築",
    "bi-dashboard": "BIダッシュボード構築",
    "outsourced-it-operations": "情シス代行",
    "system-maintenance-operations": "システム保守・運用"
  },
  "serviceBusiness": {
    "consulting": "consulting",
    "strategy-planning": "consulting",
    "management-support": "consulting",
    "ma-gear": "consulting",
    "management-quick-diagnosis": "consulting",
    "management-advisory": "consulting",
    "midterm-business-plan": "consulting",
    "profitability-analysis": "consulting",
    "kpi-management-accounting": "consulting",
    "business-opportunity-discovery": "consulting",
    "customer-needs-research": "consulting",
    "business-financial-planning": "consulting",
    "new-business-mentoring": "consulting",
    "operations-quick-diagnosis": "consulting",
    "workflow-visualization": "consulting",
    "workflow-automation-advisory": "consulting",
    "improvement-retainer": "consulting",
    "startup-business-planning": "consulting",
    "startup-finance-support": "consulting",
    "startup-brand-package": "consulting",
    "gourmet-site-optimization": "consulting",
    "restaurant-menu-strategy": "consulting",
    "restaurant-repeat-program": "consulting",
    "store-acquisition-campaign": "consulting",
    "store-pricing-design": "consulting",
    "store-retention-improvement": "consulting",
    "shukyaku-no-chikara": "marketing",
    "web-ad-management": "marketing",
    "marketing-advisor": "marketing",
    "local-search": "marketing",
    "instagram-management": "marketing",
    "customer-contact": "marketing",
    "creative": "creative",
    "landing-page": "creative",
    "corporate-website": "creative",
    "brand-creative": "creative",
    "creative-design-support": "creative",
    "creative-advisor": "creative",
    "logo-design": "creative",
    "brand-identity": "creative",
    "company-brochure": "creative",
    "sales-material-design": "creative",
    "flyer-design": "creative",
    "store-promotion-package": "creative",
    "uniform-design": "creative",
    "package-design": "creative",
    "package-renewal": "creative",
    "recruitment-website": "creative",
    "ecommerce-website": "creative",
    "owned-media": "creative",
    "campaign-website": "creative",
    "ui-improvement": "creative",
    "ai-workflow-planning": "ai-transformation",
    "ai-implementation": "ai-transformation",
    "ai-adoption": "ai-transformation",
    "requirements-planning": "ai-transformation",
    "business-system": "ai-transformation",
    "service-platform": "ai-transformation",
    "ai-diagnosis": "ai-transformation",
    "ai-usage-guidelines": "ai-transformation",
    "generative-ai-tool-setup": "ai-transformation",
    "internal-ai-assistant": "ai-transformation",
    "ai-proof-of-concept": "ai-transformation",
    "knowledge-search-ai": "ai-transformation",
    "customer-ai-chatbot": "ai-transformation",
    "ai-agent-automation": "ai-transformation",
    "ai-foundation-training": "ai-transformation",
    "role-specific-ai-training": "ai-transformation",
    "ai-advisory": "ai-transformation",
    "system-current-state-review": "ai-transformation",
    "nocode-business-app": "ai-transformation",
    "crm-sfa-implementation": "ai-transformation",
    "accounting-expense-system": "ai-transformation",
    "electronic-contract-workflow": "ai-transformation",
    "reservation-pos-store-system": "ai-transformation",
    "small-task-automation": "ai-transformation",
    "custom-business-system": "ai-transformation",
    "customer-member-portal": "ai-transformation",
    "system-data-integration": "ai-transformation",
    "bi-dashboard": "ai-transformation",
    "outsourced-it-operations": "ai-transformation",
    "system-maintenance-operations": "ai-transformation"
  },
  "types": {
    "consultation": "ご相談・サービスについて",
    "estimate": "お見積もりについて",
    "partnership": "協業・お取引について",
    "other": "その他"
  }
};
  const businessAliases = { 'system-development': 'ai-transformation' };
  const normalizeBusiness = value => businessAliases[value] || value;
  const serviceAliases = {"chikara-meo": "local-search"};
  const normalizeService = value => serviceAliases[value] || value;
  const init = () => {
    document.querySelectorAll('[data-labu-cf7-id]').forEach(root => {
      const cf7 = root.querySelector('.wpcf7');
      const form = cf7 && cf7.querySelector('form');
      if (!form) return;
      const params = new URLSearchParams(window.location.search);
      const setKnown = (name, key, choices) => {
        if (!key || !Object.prototype.hasOwnProperty.call(choices, key)) return false;
        const select = form.elements.namedItem(name);
        const label = choices[key];
        if (!select || !Array.from(select.options || []).some(o => o.value === label)) return false;
        select.value = label;
        return true;
      };
      const serviceId = normalizeService(params.get('service'));
      setKnown('your-business', normalizeBusiness(params.get('business')), catalog.areas);
      // General business CTAs use the same service query key as plan CTAs.
      setKnown('your-business', normalizeBusiness(serviceId), catalog.areas);
      if (setKnown('your-service', serviceId, catalog.services)) {
        setKnown('your-business', catalog.serviceBusiness[serviceId], catalog.areas);
      }
      setKnown('your-check', params.get('inquiry_type'), catalog.types);
      cf7.addEventListener('wpcf7mailsent', event => {
        if (String(event.detail.contactFormId) !== root.dataset.labuCf7Id) return;
        const success = root.querySelector('[data-labu-native-success]');
        if (!success) return;
        cf7.hidden = true;
        success.hidden = false;
        success.querySelector('h2').focus();
      });
      // Never interpret wpcf7submit, spam, invalid or mailfailed as success.
      // Leave CF7's native errors and editable values visible for correction.
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
