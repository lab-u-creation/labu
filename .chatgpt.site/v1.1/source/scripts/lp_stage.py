"""Readable, illustrative deliverables for the four service landing-page heroes.

These are explanatory samples, not a product UI or promised standard deliverables.
The accompanying stylesheet is entirely scoped to .lp-art-stage.
"""


_ARROW = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
_CHECK = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m5 12 4 4 10-10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
_PHONE = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m7 3 3 5-3 2c1 3 4 6 7 7l2-3 5 3-1 3c-1 3-7 0-11-4S2 6 5 4l2-1Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>'


def _frame(slug, body, caption='支援内容のイメージ'):
    return f'''<figure class="lp-art-stage lp-art-{slug}" aria-labelledby="lp-art-caption-{slug}">
      {body.strip()}
      <figcaption class="lp-art-caption" id="lp-art-caption-{slug}"><span aria-hidden="true"></span>{caption}</figcaption>
    </figure>'''


def _consulting():
    return _frame('consulting', f'''
      <div class="lp-art-plan lp-art-enter">
        <div class="lp-art-document-head"><p class="lp-art-document-title">課題から、実行の道筋へ。</p><span class="lp-art-document-tab" aria-hidden="true"></span></div>
        <ol class="lp-art-plan-steps">
          <li class="lp-art-enter lp-art-delay-1"><span class="lp-art-step-number">01</span><div><p class="lp-art-field-label">いまの課題</p><p class="lp-art-step-copy">相談が、商談につながらない</p></div></li>
          <li class="lp-art-enter lp-art-delay-2"><span class="lp-art-step-number">02</span><div><p class="lp-art-field-label">優先して取り組むこと</p><p class="lp-art-step-copy">提案の手順を見直す</p></div></li>
        </ol>
        <div class="lp-art-action-card lp-art-enter lp-art-delay-3">
          <span class="lp-art-step-number">03</span><div><p class="lp-art-field-label">次のアクション</p><p class="lp-art-step-copy">営業チームと改善を実行</p><p class="lp-art-action-owner"><span>担当</span>営業チーム ＋ LAB.U</p></div>{_ARROW}
        </div>
      </div>''')


def _creative():
    return _frame('creative', f'''
      <div class="lp-art-creative-rule" aria-hidden="true"></div>
      <div class="lp-art-desktop lp-art-enter">
        <div class="lp-art-browser" aria-hidden="true"><i></i><i></i><i></i><span></span></div>
        <div class="lp-art-web-header"><span>BRAND</span><span class="lp-art-nav-lines" aria-hidden="true"></span></div>
        <div class="lp-art-web-hero">
          <div class="lp-art-web-copy"><p>選ばれる理由を、<br>伝える。</p><span>想いを、ひとつの体験に。</span><span class="lp-art-web-link">もっと知る {_ARROW}</span></div>
          <img src="/assets/generated/home-creative.webp" alt="Webサイトの制作見本に用いた、統一された紙媒体とWebデザインのイメージ" width="1536" height="1024" decoding="async">
        </div>
        <div class="lp-art-web-foot" aria-hidden="true"><span></span><span></span><span></span></div>
      </div>
      <div class="lp-art-ad lp-art-enter lp-art-delay-2"><span class="lp-art-ad-label">広告・バナー</span><p>その魅力、<br>もっと届く。</p><span class="lp-art-ad-arrow">{_ARROW}</span></div>
      <div class="lp-art-mobile lp-art-enter lp-art-delay-1">
        <div class="lp-art-mobile-speaker" aria-hidden="true"></div>
        <span class="lp-art-mobile-brand">BRAND</span>
        <p>選ばれる<br>理由を、<br>伝える。</p>
        <img src="/assets/generated/creative.webp" alt="スマートフォン向けWebデザインの制作見本" width="1400" height="933" decoding="async">
        <span class="lp-art-mobile-line" aria-hidden="true"></span>
      </div>
      <p class="lp-art-creative-label">Webも、広告も。伝わり方をそろえる。</p>''', '制作イメージ')


def _inbound():
    return _frame('inbound', f'''
      <div class="lp-art-inquiry lp-art-enter"><span class="lp-art-contact-icon">{_PHONE}</span><div><span class="lp-art-field-label">お客様からの問い合わせ</span><p>予約内容を変更したいのですが…</p></div></div>
      <div class="lp-art-inbound-connector" aria-hidden="true"><span></span></div>
      <div class="lp-art-reception lp-art-enter lp-art-delay-1">
        <div class="lp-art-record-head"><p>受付内容を、わかる形に。</p></div>
        <dl class="lp-art-record-fields">
          <div><dt>用件</dt><dd>ご予約内容の変更</dd></div>
          <div><dt>案内内容</dt><dd>希望日時・変更内容を確認</dd></div>
          <div><dt>次の対応</dt><dd>担当者から折り返しご連絡</dd></div>
        </dl>
      </div>
      <div class="lp-art-handoff lp-art-enter lp-art-delay-2"><span class="lp-art-handoff-mark">{_ARROW}</span><div><p>必要な情報とともに、担当者へ。</p><span>お客様の声を、次の対応につなぐ</span></div></div>''')


def _outbound():
    return _frame('outbound', f'''
      <div class="lp-art-lead-label lp-art-enter"><span class="lp-art-contact-icon">{_PHONE}</span><p>ご案内して、反応を聞く。</p></div>
      <div class="lp-art-sales-note lp-art-enter lp-art-delay-1">
        <div class="lp-art-sales-head"><p>次につながる、営業メモ。</p></div>
        <dl class="lp-art-sales-fields">
          <div><dt>検討状況</dt><dd><span class="lp-art-status">情報収集中</span></dd></div>
          <div><dt>関心のあること</dt><dd>導入費用・運用方法</dd></div>
        </dl>
        <div class="lp-art-next-action lp-art-enter lp-art-delay-2"><span class="lp-art-field-label">次のアクション</span><p>資料を送り、検討時期に再連絡</p>{_ARROW}</div>
      </div>
      <div class="lp-art-sales-handoff lp-art-enter lp-art-delay-3"><span class="lp-art-handoff-mark">{_CHECK}</span><p>会話の背景まで、営業担当へ引き継ぐ。</p></div>''')


def service_stage(slug):
    """Return the hero illustration for a supported service slug."""
    renderers = {'consulting': _consulting, 'creative': _creative, 'inbound': _inbound, 'outbound': _outbound}
    if slug not in renderers:
        raise ValueError(f'Unsupported LP stage: {slug}')
    return renderers[slug]()
