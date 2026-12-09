/*
 * LAB.U inquiry flow. The deployed review Site defaults to delivery-mode=preview.
 * Only an explicitly integrated delivery-mode=api instance may POST /api/contact.
 * API: JSON { company, department, name, email, phone, business, service,
 * inquiry_type, message, privacy_accepted, website, started_at }.
 * Confirmed delivery requires HTTP 2xx and JSON { ok: true, reference?: string }.
 * Failure: { ok: false, message?: string, errors?: { field: string } }.
 * No cookies, analytics events or browser storage are used for inquiry data.
 */
(() => {
  'use strict';
  const panel = document.querySelector('[data-inquiry]');
  const form = document.getElementById('contact-form');
  if (!panel || !form) return;

  const apiMode = panel.dataset.deliveryMode === 'api';
  const review = panel.querySelector('[data-inquiry-review]');
  const success = panel.querySelector('[data-inquiry-success]');
  const reviewList = panel.querySelector('[data-inquiry-review-list]');
  const errorsBox = panel.querySelector('[data-inquiry-errors]');
  const deliveryError = panel.querySelector('[data-inquiry-delivery-error]');
  const contextNote = panel.querySelector('[data-inquiry-context]');
  const sendButton = panel.querySelector('[data-inquiry-send]');
  const editButton = panel.querySelector('[data-inquiry-edit]');
  const sendNote = panel.querySelector('[data-inquiry-send-note]');
  const serviceSelect = form.elements.namedItem('service');
  const businessInputs = Array.from(form.querySelectorAll('input[name="business"]'));
  const businessLabels = new Map(businessInputs.map(input => [input.value, input.nextElementSibling.textContent.trim()]));
  const businessValues = new Set(businessLabels.keys());
  const serviceDefinitions = Array.from(serviceSelect.querySelectorAll('option[data-business]')).map(option => ({
    value: option.value,
    label: option.textContent,
    business: option.dataset.business,
    group: option.parentElement.label
  }));
  const serviceLookup = new Map(serviceDefinitions.map(item => [item.value, item]));
  const pageService = serviceLookup.get(panel.dataset.defaultService || '');
  const pageBusiness = businessValues.has(panel.dataset.defaultBusiness) ? panel.dataset.defaultBusiness : '';
  const contextLocked = Boolean(panel.dataset.contextLocked === 'true' && pageService && pageService.business === pageBusiness);
  const typeSelect = form.elements.namedItem('inquiry_type');
  const typeLabels = new Map(Array.from(typeSelect.options).map(option => [option.value, option.textContent]));
  const startedAt = new Date().toISOString();
  const fieldOrder = ['business', 'service', 'inquiry_type', 'message', 'company', 'department', 'name', 'email', 'phone', 'privacy_accepted'];
  const fieldIds = {
    business: 'inquiry-business', service: 'inquiry-service', inquiry_type: 'inquiry-type',
    message: 'inquiry-message', company: 'inquiry-company', department: 'inquiry-department',
    name: 'inquiry-name', email: 'inquiry-email', phone: 'inquiry-phone', privacy_accepted: 'inquiry-privacy'
  };
  let state = 'input';
  let sending = false;
  let completed = false;
  let fieldErrors = {};

  businessInputs.forEach(input => input.setAttribute('aria-describedby', 'inquiry-business-hint inquiry-business-error'));
  businessInputs[0].id = fieldIds.business;
  panel.querySelector('[data-inquiry-preview-notice]').hidden = apiMode;
  panel.querySelector('[data-inquiry-preview-review]').hidden = apiMode;
  panel.querySelector('[data-inquiry-official]').hidden = apiMode;
  sendButton.hidden = !apiMode;
  sendNote.hidden = !apiMode;

  function focusElement(element) {
    if (!element) return;
    element.focus({ preventScroll: true });
    element.scrollIntoView({ behavior: 'auto', block: 'center' });
  }

  function showState(nextState, moveFocus = true) {
    state = nextState;
    panel.dataset.inquiryState = nextState;
    form.hidden = nextState !== 'input';
    review.hidden = nextState !== 'review';
    success.hidden = nextState !== 'success';
    const order = ['input', 'review', 'success'];
    panel.querySelectorAll('[data-inquiry-step]').forEach(step => {
      const current = step.dataset.inquiryStep === nextState;
      if (current) step.setAttribute('aria-current', 'step');
      else step.removeAttribute('aria-current');
      step.classList.toggle('is-complete', order.indexOf(step.dataset.inquiryStep) < order.indexOf(nextState));
    });
    if (moveFocus) focusElement(document.getElementById(`inquiry-${nextState}-title`));
  }

  function collect() {
    const data = new FormData(form);
    const value = name => String(data.get(name) || '').trim();
    return {
      company: value('company'), department: value('department'), name: value('name'),
      email: value('email'), phone: value('phone').normalize('NFKC'),
      business: value('business'), service: value('service'), inquiry_type: value('inquiry_type'),
      message: value('message'), privacy_accepted: data.has('privacy_accepted'),
      website: value('website'), started_at: startedAt
    };
  }

  function validate(data) {
    const errors = {};
    if (!businessValues.has(data.business)) errors.business = 'ご相談の分野をお選びください。';
    if (data.service && (!serviceLookup.has(data.service) || (data.business !== 'general' && serviceLookup.get(data.service).business !== data.business))) {
      errors.service = 'ご相談の分野に合うサービスをお選びください。';
    }
    if (!typeLabels.has(data.inquiry_type)) errors.inquiry_type = 'お問い合わせの種類をお選びください。';
    if (!data.message) errors.message = 'お問い合わせ内容をご入力ください。';
    else if (data.message.length > 6000) errors.message = 'お問い合わせ内容は6,000文字以内でご入力ください。';
    if (!data.company) errors.company = '会社名・団体名をご入力ください。';
    else if (data.company.length > 100) errors.company = '会社名・団体名は100文字以内でご入力ください。';
    if (data.department.length > 100) errors.department = '部署・役職は100文字以内でご入力ください。';
    if (!data.name) errors.name = 'お名前をご入力ください。';
    else if (data.name.length > 80) errors.name = 'お名前は80文字以内でご入力ください。';
    if (!data.email) errors.email = 'メールアドレスをご入力ください。';
    else if (data.email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) errors.email = 'メールアドレスを正しくご入力ください。';
    if (data.phone && (data.phone.length > 30 || !/^[0-9+() .\-ー−‐–]+$/.test(data.phone) || data.phone.replace(/\D/g, '').length < 6)) {
      errors.phone = '電話番号を数字でご入力ください（ハイフン・国番号も使用できます）。';
    }
    if (!data.privacy_accepted) errors.privacy_accepted = '個人情報の取り扱いへの同意が必要です。';
    return errors;
  }

  function renderErrors(errors, moveFocus = false) {
    fieldErrors = errors;
    fieldOrder.forEach(name => {
      const controls = name === 'business' ? businessInputs : [form.elements.namedItem(name)];
      controls.filter(Boolean).forEach(control => {
        if (errors[name]) control.setAttribute('aria-invalid', 'true');
        else control.removeAttribute('aria-invalid');
      });
      const message = document.getElementById(`inquiry-${name}-error`);
      if (message) {
        message.textContent = errors[name] || '';
        message.hidden = !errors[name];
      }
    });
    const list = errorsBox.querySelector('ul');
    list.replaceChildren();
    fieldOrder.filter(name => errors[name]).forEach(name => {
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = `#${fieldIds[name]}`;
      link.textContent = errors[name];
      link.addEventListener('click', event => {
        event.preventDefault();
        focusElement(document.getElementById(fieldIds[name]));
      });
      item.append(link);
      list.append(item);
    });
    errorsBox.hidden = list.children.length === 0;
    if (moveFocus && !errorsBox.hidden) focusElement(errorsBox);
  }

  function updateServices(business, preferred = '') {
    serviceSelect.replaceChildren(new Option('まだ決まっていない・まとめて相談したい', ''));
    const groups = new Map();
    serviceDefinitions.filter(item => business === 'general' || item.business === business).forEach(item => {
      if (!groups.has(item.group)) {
        const group = document.createElement('optgroup');
        group.label = item.group;
        groups.set(item.group, group);
        serviceSelect.append(group);
      }
      groups.get(item.group).append(new Option(item.label, item.value));
    });
    if (Array.from(serviceSelect.options).some(option => option.value === preferred)) serviceSelect.value = preferred;
  }

  function setBusiness(value) {
    businessInputs.forEach(input => { input.checked = input.value === value; });
  }

  function fillReview(data) {
    const rows = [
      ['ご相談の分野', businessLabels.get(data.business)],
      ['サービス・プラン', serviceLookup.get(data.service)?.label || 'まだ決まっていない・まとめて相談したい'],
      ['お問い合わせの種類', typeLabels.get(data.inquiry_type)],
      ['会社名・団体名', data.company], ['部署・役職', data.department || '未入力'],
      ['お名前', data.name], ['メールアドレス', data.email], ['電話番号', data.phone || '未入力'],
      ['お問い合わせ内容', data.message]
    ];
    reviewList.replaceChildren();
    rows.filter(([label]) => !contextLocked || label !== '部署・役職').forEach(([label, value]) => {
      const row = document.createElement('div');
      const term = document.createElement('dt');
      const detail = document.createElement('dd');
      term.textContent = label;
      detail.textContent = value;
      if (label === 'お問い合わせ内容') row.className = 'inquiry-review-message';
      row.append(term, detail);
      reviewList.append(row);
    });
  }

  function hideDeliveryError() {
    deliveryError.hidden = true;
    deliveryError.replaceChildren();
  }

  function showDeliveryError(message, uncertain = false) {
    deliveryError.replaceChildren();
    const detail = document.createElement('p');
    detail.textContent = message;
    const recovery = document.createElement('p');
    recovery.append(document.createTextNode(uncertain
      ? '入力内容は保持されています。時間をおいて再度お試しいただくか、お電話で送信状況をお問い合わせください。'
      : '入力内容は保持されています。内容を修正して再度お試しいただくか、お電話でお問い合わせください。'));
    deliveryError.append(detail, recovery);
    deliveryError.hidden = false;
    focusElement(deliveryError);
  }

  function setSending(value) {
    sending = value;
    sendButton.disabled = value;
    editButton.disabled = value;
    review.setAttribute('aria-busy', String(value));
    sendButton.replaceChildren(document.createTextNode(value ? '送信しています…' : 'この内容で送信する'));
    if (!value && !contextLocked) {
      const arrow = document.createElement('span');
      arrow.setAttribute('aria-hidden', 'true');
      arrow.textContent = '→';
      sendButton.append(arrow);
    }
    sendNote.textContent = value ? '送信が完了するまで、この画面でお待ちください。' : '送信ボタンを押すと、お問い合わせを送信します。';
  }

  businessInputs.forEach(input => input.addEventListener('change', () => {
    updateServices(input.value, serviceSelect.value);
    contextNote.hidden = true;
  }));
  serviceSelect.addEventListener('change', () => {
    const selected = serviceLookup.get(serviceSelect.value);
    if (selected) {
      setBusiness(selected.business);
      updateServices(selected.business, selected.value);
    }
    contextNote.hidden = true;
  });
  form.addEventListener('input', event => {
    if (event.target.name === 'message') {
      panel.querySelector('[data-inquiry-count]').textContent = `${event.target.value.length.toLocaleString('ja-JP')} / 6,000`;
    }
    if (Object.keys(fieldErrors).length) {
      const nextErrors = validate(collect());
      const remaining = {};
      Object.keys(fieldErrors).forEach(name => { if (nextErrors[name]) remaining[name] = nextErrors[name]; });
      renderErrors(remaining);
    }
  });
  form.addEventListener('change', () => {
    if (Object.keys(fieldErrors).length) {
      const nextErrors = validate(collect());
      const remaining = {};
      Object.keys(fieldErrors).forEach(name => { if (nextErrors[name]) remaining[name] = nextErrors[name]; });
      renderErrors(remaining);
    }
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (sending || completed || state !== 'input') return;
    const data = collect();
    const errors = validate(data);
    renderErrors(errors);
    if (Object.keys(errors).length) {
      focusElement(errorsBox);
      return;
    }
    hideDeliveryError();
    fillReview(data);
    showState('review');
  });
  editButton.addEventListener('click', () => {
    if (sending || completed) return;
    hideDeliveryError();
    showState('input');
  });

  sendButton.addEventListener('click', async () => {
    // The preview must never create a live inquiry, even via a programmatic click.
    if (!apiMode || sending || completed || state !== 'review') return;
    const data = collect();
    const errors = validate(data);
    if (Object.keys(errors).length) {
      showState('input', false);
      renderErrors(errors, true);
      return;
    }
    hideDeliveryError();
    setSending(true);
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 25000);
    try {
      const response = await fetch('/api/contact', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        credentials: 'same-origin', redirect: 'error', body: JSON.stringify(data), signal: controller.signal
      });
      let result;
      try { result = await response.json(); } catch (_) { result = null; }
      if (response.ok && result && result.ok === true) {
        completed = true;
        const reference = panel.querySelector('[data-inquiry-reference]');
        if (typeof result.reference === 'string' && result.reference.trim()) {
          reference.textContent = `受付番号：${result.reference.trim().slice(0, 120)}`;
          reference.hidden = false;
        }
        form.reset();
        reviewList.replaceChildren();
        panel.querySelector('[data-inquiry-preview-notice]').hidden = true;
        showState('success');
        return;
      }
      const serverErrors = {};
      if (result && result.errors && typeof result.errors === 'object') {
        fieldOrder.forEach(name => {
          if (typeof result.errors[name] === 'string' && result.errors[name].trim()) serverErrors[name] = result.errors[name].slice(0, 400);
        });
      }
      if (Object.keys(serverErrors).length) {
        showState('input', false);
        renderErrors(serverErrors, true);
        return;
      }
      const defaultMessage = response.status === 429
        ? '続けて送信されたため、現在お問い合わせを受け付けられません。少し時間をおいてからお試しください。'
        : 'お問い合わせの送信を確認できませんでした。';
      showDeliveryError(typeof result?.message === 'string' && result.message.trim() ? result.message.slice(0, 400) : defaultMessage, response.status !== 429);
    } catch (_) {
      showDeliveryError('通信状況により、お問い合わせの送信結果を確認できませんでした。', true);
    } finally {
      window.clearTimeout(timeout);
      setSending(false);
    }
  });

  const parameters = new URLSearchParams(window.location.search);
  const requestedService = (parameters.get('service') || '').slice(0, 128);
  // Keep existing system-development inquiry URLs working after the area merger.
  // Individual service IDs stay unchanged and are mapped by the shared catalogue.
  const businessAliases = { 'system-development': 'ai-transformation' };
  const businessParameter = (parameters.get('business') || '').slice(0, 64);
  const requestedBusiness = businessAliases[businessParameter] || businessParameter;
  const requestedServiceArea = businessAliases[requestedService] || requestedService;
  const aliases = { 'M&A GEAR': 'ma-gear', '集客のチカラ': 'shukyaku-no-chikara' };
  const urlService = serviceLookup.get(aliases[requestedService] || requestedService);
  // A dedicated LP keeps its declared service, even when unrelated query
  // parameters are present. General inquiries still accept known deep links.
  const selectedService = contextLocked ? pageService : (urlService || pageService);
  const initialBusiness = selectedService?.business || (businessValues.has(requestedBusiness) ? requestedBusiness : businessValues.has(requestedServiceArea) ? requestedServiceArea : pageBusiness || 'general');
  setBusiness(initialBusiness);
  updateServices(initialBusiness, selectedService?.value || '');
  if (selectedService || initialBusiness !== 'general') {
    contextNote.textContent = contextLocked
      ? `「${panel.dataset.serviceName || selectedService.label}」についてのご相談`
      : `「${selectedService?.label || businessLabels.get(initialBusiness)}」のご相談として選択しています。内容は変更できます。`;
    contextNote.hidden = false;
  }
  showState('input', false);
})();
