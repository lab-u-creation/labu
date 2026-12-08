"""Accessible inquiry form content for the LAB.U redesign.

The client sends JSON to /api/contact. Delivery is owned by that endpoint;
the presentation never treats a redirect or an unconfirmed request as success.
Service options follow the editable business offer catalogue.
"""
from html import escape

from business_content import AREAS
from business_offers import BUSINESS_OFFERS
from service_visuals import MARKETING_PLANS
from service_catalog import catalog_options


LANDING_SERVICES = {
    'consulting': {'name': 'コンサルティングサービス', 'business': 'consulting'},
    'creative': {'name': 'クリエイティブサービス', 'business': 'creative'},
}


def contact_hero_actions():
    return '<div class="contact-hero-actions"><a class="btn btn-primary" href="#inquiry-start">相談内容を入力する<span aria-hidden="true">↓</span></a></div>'


def contact_form(service_context=None):
    """Render one inquiry form; a known LP context fixes its service selection.

    ``service_context`` accepts service_id, name, business and placeholder.
    The catalogue determines the business, so an LP cannot select a mismatched
    service/area pair. Omitting context keeps the general inquiry experience.
    """
    context = None
    if isinstance(service_context, dict):
        service_id = service_context.get('service_id')
        if service_id in LANDING_SERVICES:
            definition = LANDING_SERVICES[service_id]
            context = {
                'service_id': service_id,
                'name': service_context.get('name') or definition['name'],
                'business': definition['business'],
                'placeholder': service_context.get('placeholder') or f'例：{definition["name"]}について、現在の課題と進め方を相談したいです。',
            }

    def service_option(value, label, business):
        selected = ' selected' if context and context['service_id'] == value else ''
        return f'<option value="{escape(value)}" data-business="{escape(business)}"{selected}>{escape(label)}</option>'

    area_options = []
    service_groups = []
    for area in AREAS:
        slug, title = area['slug'], area['title']
        area_options.append(
            f'<label class="inquiry-choice{(" inquiry-choice-wide") if slug == "ai-transformation" else ""}"><input type="radio" name="business" '
            f'value="{escape(slug)}"' + (' checked' if context and context['business'] == slug else '') + f'><span>{escape(title)}</span></label>'
        )
        options = []
        if slug in ('consulting', 'creative'):
            options.append(service_option(slug, LANDING_SERVICES[slug]['name'], slug))
        if slug == 'marketing':
            options.append(service_option('shukyaku-no-chikara', '集客のチカラ（シリーズ全体のご相談）', 'marketing'))
        existing_ids = {o['id'] for o in BUSINESS_OFFERS[slug]['offers']}
        for offer in BUSINESS_OFFERS[slug]['offers']:
            title = offer['name']
            if offer['id'] in MARKETING_PLANS:
                title = '集客のチカラ｜' + MARKETING_PLANS[offer['id']]
            options.append(service_option(offer['id'], title, slug))
        for product in catalog_options(slug):
            if product['id'] not in existing_ids:
                options.append(service_option(product['id'], product['name'], slug))
        if slug == 'marketing':
            options.append('<option value="customer-contact" data-business="marketing">ジシャコール｜コールセンター内製化支援</option>')
        service_groups.append(f'<optgroup label="{escape(area["title"])}">{"".join(options)}</optgroup>')

    markup = '''<section class="inquiry-layout" aria-label="お問い合わせフォーム">
  <aside class="inquiry-guide" aria-labelledby="inquiry-guide-title">
    <div class="inquiry-guide-statement">
      <p class="eyebrow">LET’S TALK.</p>
      <h2 id="inquiry-guide-title">いまの悩みを、<br><span>次の一歩に。</span></h2>
      <p>経営や集客の見直し、Web制作、<br>現場の業務改善など。<br>いま相談したいことを、お聞かせください。</p>
      <div class="inquiry-guide-rule" aria-hidden="true"><span></span><i></i></div>
      <ul class="inquiry-guide-points">
        <li>プラン・予算・開始時期は未定でも大丈夫です。</li>
        <li>分野をまたぐご相談も、まとめて承ります。</li>
        <li>内容を確認し、担当者から進め方をご案内します。</li>
      </ul>
      <span class="inquiry-guide-word" aria-hidden="true">NEXT<br>STARTS<br>HERE.</span>
    </div>
    <div class="inquiry-telephone">
      <p class="eyebrow">TELEPHONE</p>
      <p class="inquiry-telephone-label">お電話でも、お気軽に。</p>
      <a href="tel:0359191170">03-5919-1170<span aria-hidden="true">↗</span></a>
      <p>受付時間 10:00–19:00（平日）</p>
    </div>
  </aside>
  <div class="inquiry-panel" id="inquiry-start" tabindex="-1" data-inquiry data-delivery-mode="preview">
    <div class="inquiry-panel-top"><p class="eyebrow">CONTACT FORM</p><span>24時間受付</span></div>
    <ol class="inquiry-steps" aria-label="お問い合わせの進行状況">
      <li data-inquiry-step="input" aria-current="step"><span>01</span><strong>内容の入力</strong></li>
      <li data-inquiry-step="review"><span>02</span><strong>内容の確認</strong></li>
      <li data-inquiry-step="success"><span>03</span><strong>送信完了</strong></li>
    </ol>
    <p class="inquiry-preview-notice" data-inquiry-preview-notice><strong>確認用プレビュー</strong><span>この画面では入力・内容確認をお試しいただけます。実際のお問い合わせは<a href="https://labu.co.jp/contact/" target="_blank" rel="noopener">現行の公式フォーム<span class="sr-only">（新しいタブ）</span><span aria-hidden="true">↗</span></a>をご利用ください。</span></p>
    <noscript><div class="inquiry-nojs"><h2>お問い合わせはこちらから</h2><p>フォームをご利用いただくには、JavaScriptを有効にしてください。公式サイトのお問い合わせフォーム、またはお電話でもご相談いただけます。</p><a class="btn btn-primary" href="https://labu.co.jp/contact/">公式サイトのフォームを開く<span aria-hidden="true">↗</span></a></div></noscript>
    <form id="contact-form" class="inquiry-form" action="/api/contact" method="post" novalidate hidden>
      <div class="inquiry-intro"><h2 id="inquiry-input-title" tabindex="-1">ご相談内容とご連絡先</h2><p><span class="inquiry-required">必須</span> の項目をご入力ください。</p></div>
      <div class="inquiry-context" data-inquiry-context hidden></div>
      <div class="inquiry-error-summary" data-inquiry-errors role="alert" tabindex="-1" hidden><h3>入力内容をご確認ください。</h3><ul></ul></div>
      <fieldset class="inquiry-section">
        <legend><span>01</span>ご相談について</legend>
        <fieldset class="inquiry-field inquiry-business">
          <legend>ご相談の分野<span class="inquiry-required">必須</span></legend>
          <p class="inquiry-hint" id="inquiry-business-hint">最も近いものをお選びください。複数分野のご相談も承ります。</p>
          <div class="inquiry-choice-grid" aria-describedby="inquiry-business-hint inquiry-business-error">
            <label class="inquiry-choice"><input type="radio" name="business" value="general" required checked><span>まだ決まっていない</span></label>''' + ''.join(area_options) + '''
          </div>
          <p class="inquiry-field-error" id="inquiry-business-error" hidden></p>
        </fieldset>
        <div class="inquiry-field inquiry-service-field">
          <label for="inquiry-service">気になるサービス・プラン<span class="inquiry-optional">任意</span></label>
          <div class="inquiry-select-wrap"><select id="inquiry-service" name="service" aria-describedby="inquiry-service-error"><option value="">まだ決まっていない・まとめて相談したい</option>''' + ''.join(service_groups) + '''</select></div>
          <p class="inquiry-field-error" id="inquiry-service-error" hidden></p>
        </div>
        <div class="inquiry-field inquiry-type-field">
          <label for="inquiry-type">お問い合わせの種類<span class="inquiry-required">必須</span></label>
          <div class="inquiry-select-wrap"><select id="inquiry-type" name="inquiry_type" required aria-describedby="inquiry-inquiry_type-error"><option value="consultation">ご相談・サービスについて</option><option value="estimate">お見積もりについて</option><option value="partnership">協業・お取引について</option><option value="other">その他</option></select></div>
          <p class="inquiry-field-error" id="inquiry-inquiry_type-error" hidden></p>
        </div>
        <div class="inquiry-field">
          <label for="inquiry-message">お問い合わせ内容<span class="inquiry-required">必須</span></label>
          <p class="inquiry-hint" id="inquiry-message-hint">現在のお悩みや実現したいことを、わかる範囲でお聞かせください。</p>
          <textarea id="inquiry-message" name="message" rows="7" maxlength="6000" required aria-describedby="inquiry-message-hint inquiry-message-error" placeholder="例：店舗の集客を見直したいと考えています。現状の整理と、取り組む施策について相談したいです。"></textarea>
          <div class="inquiry-field-bottom"><p class="inquiry-field-error" id="inquiry-message-error" hidden></p><span class="inquiry-counter" data-inquiry-count aria-hidden="true">0 / 6,000</span></div>
        </div>
      </fieldset>
      <fieldset class="inquiry-section">
        <legend><span>02</span>ご連絡先</legend>
        <div class="inquiry-field">
          <label for="inquiry-company">会社名・団体名<span class="inquiry-required">必須</span></label>
          <input id="inquiry-company" name="company" type="text" autocomplete="organization" maxlength="100" required aria-describedby="inquiry-company-hint inquiry-company-error" placeholder="株式会社〇〇">
          <p class="inquiry-hint" id="inquiry-company-hint">個人でのお問い合わせは「個人」とご入力ください。</p>
          <p class="inquiry-field-error" id="inquiry-company-error" hidden></p>
        </div>
        <div class="inquiry-field inquiry-department-field">
          <label for="inquiry-department">部署・役職<span class="inquiry-optional">任意</span></label>
          <input id="inquiry-department" name="department" type="text" autocomplete="organization-title" maxlength="100" aria-describedby="inquiry-department-error" placeholder="マーケティング部">
          <p class="inquiry-field-error" id="inquiry-department-error" hidden></p>
        </div>
        <div class="inquiry-field">
          <label for="inquiry-name">お名前<span class="inquiry-required">必須</span></label>
          <input id="inquiry-name" name="name" type="text" autocomplete="name" maxlength="80" required aria-describedby="inquiry-name-error" placeholder="山田 太郎">
          <p class="inquiry-field-error" id="inquiry-name-error" hidden></p>
        </div>
        <div class="inquiry-field">
          <label for="inquiry-email">メールアドレス<span class="inquiry-required">必須</span></label>
          <input id="inquiry-email" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" maxlength="254" required aria-describedby="inquiry-email-hint inquiry-email-error" placeholder="name@example.co.jp">
          <p class="inquiry-hint" id="inquiry-email-hint">担当者からのご連絡先になります。入力後にお間違いがないかご確認ください。</p>
          <p class="inquiry-field-error" id="inquiry-email-error" hidden></p>
        </div>
        <div class="inquiry-field">
          <label for="inquiry-phone">電話番号<span class="inquiry-optional">任意</span></label>
          <input id="inquiry-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="30" aria-describedby="inquiry-phone-error" placeholder="03-1234-5678">
          <p class="inquiry-field-error" id="inquiry-phone-error" hidden></p>
        </div>
      </fieldset>
      <div class="inquiry-honeypot" aria-hidden="true"><label for="inquiry-website">この欄には入力しないでください</label><input id="inquiry-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
      <div class="inquiry-consent">
        <p>お預かりする情報は、<a href="/privacy/" target="_blank" rel="noopener">プライバシーポリシー<span class="sr-only">（新しいタブ）</span><span aria-hidden="true">↗</span></a>に基づき適切に取り扱います。</p>
        <label for="inquiry-privacy"><input id="inquiry-privacy" name="privacy_accepted" type="checkbox" required aria-describedby="inquiry-privacy_accepted-error"><span>個人情報の取り扱いに同意する<span class="inquiry-required">必須</span></span></label>
        <p class="inquiry-field-error" id="inquiry-privacy_accepted-error" hidden></p>
      </div>
      <div class="inquiry-submit-row"><button class="btn btn-primary inquiry-primary" type="submit">入力内容を確認する<span aria-hidden="true">→</span></button><p>次の画面で内容をご確認いただけます。</p></div>
    </form>
    <section class="inquiry-review" data-inquiry-review aria-labelledby="inquiry-review-title" hidden>
      <div class="inquiry-intro"><p class="eyebrow">REVIEW</p><h2 id="inquiry-review-title" tabindex="-1">入力内容をご確認ください。</h2><p>メールアドレスとご相談内容をご確認ください。</p></div>
      <dl class="inquiry-review-list" data-inquiry-review-list></dl>
      <p class="inquiry-review-consent">個人情報の取り扱いに同意いただいています。</p>
      <div class="inquiry-delivery-error" data-inquiry-delivery-error role="alert" tabindex="-1" hidden></div>
      <p class="inquiry-preview-review" data-inquiry-preview-review>現在は確認用プレビューです。内容の確認までお試しいただけます。お問い合わせの送信は、現行の公式フォームをご利用ください。<small>入力内容は公式フォームに自動では引き継がれません。</small></p>
      <div class="inquiry-review-actions"><button class="btn inquiry-edit" type="button" data-inquiry-edit><span aria-hidden="true">←</span>入力内容を修正する</button><button class="btn btn-primary inquiry-primary" type="button" data-inquiry-send hidden>この内容で送信する<span aria-hidden="true">→</span></button><a class="btn btn-primary inquiry-primary" href="https://labu.co.jp/contact/" target="_blank" rel="noopener" data-inquiry-official>公式フォームへ進む<span class="sr-only">（新しいタブ）</span><span aria-hidden="true">↗</span></a></div>
      <p class="inquiry-send-note" data-inquiry-send-note role="status" aria-live="polite" hidden>送信ボタンを押すと、お問い合わせを送信します。</p>
    </section>
    <section class="inquiry-success" data-inquiry-success aria-labelledby="inquiry-success-title" hidden>
      <span class="inquiry-success-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="m8 16 5 5 11-11" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      <p class="eyebrow">THANK YOU.</p><h2 id="inquiry-success-title" tabindex="-1">お問い合わせを受け付けました。</h2>
      <p>ご相談いただき、ありがとうございます。<br>内容を確認のうえ、担当者よりご連絡します。</p>
      <p class="inquiry-reference" data-inquiry-reference hidden></p>
      <a class="btn btn-primary" href="/">トップページに戻る<span aria-hidden="true">→</span></a>
    </section>
    <p class="inquiry-fallback">フォームをご利用いただけない場合は、<a href="https://labu.co.jp/contact/" target="_blank" rel="noopener">公式サイトのフォーム<span class="sr-only">（新しいタブ）</span><span aria-hidden="true">↗</span></a>またはお電話でお問い合わせください。</p>
  </div>
</section>'''
    if not context:
        return markup

    # A page-specific form stays in the existing delivery mode and retains the
    # underlying controls, validation and review fields. Only the redundant
    # selection UI and optional department are hidden on a dedicated LP.
    markup = markup.replace('class="inquiry-layout"', 'class="inquiry-layout inquiry-layout-service"', 1)
    markup = markup.replace('data-inquiry data-delivery-mode="preview"',
        'data-inquiry data-delivery-mode="preview" data-context-locked="true" '
        f'data-default-service="{escape(context["service_id"])}" data-default-business="{escape(context["business"])}" '
        f'data-service-name="{escape(context["name"])}"', 1)
    markup = markup.replace('value="general" required checked', 'value="general" required', 1)
    for class_name in ('inquiry-field inquiry-business', 'inquiry-field inquiry-service-field',
                       'inquiry-field inquiry-type-field', 'inquiry-field inquiry-department-field'):
        markup = markup.replace(f'class="{class_name}"', f'class="{class_name}" hidden', 1)
    markup = markup.replace('id="inquiry-department" name="department"', 'id="inquiry-department" name="department" disabled', 1)
    markup = markup.replace('<div class="inquiry-context" data-inquiry-context hidden></div>',
        f'<div class="inquiry-context inquiry-context-fixed" data-inquiry-context>「{escape(context["name"])}」についてのご相談</div>', 1)
    markup = markup.replace('いまの悩みを、<br><span>次の一歩に。</span>',
        f'<span class="inquiry-guide-service">{escape(context["name"])}</span><br><span>ご相談はこちら。</span>', 1)
    markup = markup.replace('経営や集客の見直し、Web制作、<br>現場の業務改善など。<br>いま相談したいことを、お聞かせください。',
        'ご相談内容は、まだまとまっていなくても大丈夫です。いま困っていることから、お聞かせください。', 1)
    markup = markup.replace('分野をまたぐご相談も、まとめて承ります。', '必要な支援範囲を、一緒に整理します。', 1)
    markup = markup.replace('placeholder="例：店舗の集客を見直したいと考えています。現状の整理と、取り組む施策について相談したいです。"',
        f'placeholder="{escape(context["placeholder"])}"', 1)
    markup = markup.replace('rows="7"', 'rows="5"', 1)
    for arrow in ('→', '←', '↗', '↓'):
        markup = markup.replace(f'<span aria-hidden="true">{arrow}</span>', '')
    return markup
