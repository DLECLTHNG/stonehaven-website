/* Netlify verifies platform event signatures before invoking this reserved
 * event function. Keep this filename: an ordinary public HTTP handler would
 * not have that platform protection. Forms capture and email alerts remain
 * primary; this function forwards the already-saved lead to the CRM.
 */
exports.handler = async (event) => {
  if (process.env.WEBSITE_CRM_RELAY_ENABLED !== '1') return { statusCode: 204, body: '' };
  let submission;
  try { submission = JSON.parse(event.body || '{}').payload; } catch { throw new Error('Invalid form event'); }
  const data = submission && submission.data;
  if (!data || (submission.form_name || data['form-name']) !== 'lead') return { statusCode: 204, body: '' };
  if (data.company_website || data.hp || submission.spam === true) return { statusCode: 204, body: '' };
  const { leadErrors } = await import('../shared/lead-validation.mjs');
  if (Object.keys(leadErrors(data)).length) {
    console.warn('CRM relay skipped an invalid lead');
    return { statusCode: 204, body: '' };
  }
  if (typeof submission.id !== 'string' || !/^[A-Za-z0-9_-]{1,100}$/.test(submission.id)) throw new Error('Missing form submission identity');
  // Page identity determines the Residential lane for dedicated home-loan forms.
  const residentialPage = /^(family-|residential(?:-|$)|heloc(?:-|$))/.test(data.page || '') ||
    ['cash-out', 'mortgage-calculator', 'refinance-calculator'].includes(data.page);

  const key = process.env.WEBSITE_RELAY_SECRET || '';
  let url;
  try { url = new URL(process.env.WEBSITE_CRM_INTAKE_URL); } catch { throw new Error('CRM relay URL missing'); }
  if (url.protocol !== 'https:' || url.username || url.password || url.search || url.hash || url.pathname !== '/api/intake/website' || key.length < 32) {
    throw new Error('CRM relay configuration invalid');
  }
  const payload = { submission_id: submission.id };
  for (const field of ['name', 'email', 'phone', 'product', 'about', 'page', 'lang']) {
    if (typeof data[field] === 'string') payload[field] = data[field];
  }
  // Preserve captured context. Browser forms currently save structured answers
  // within about; no inference of consent or product eligibility is made here.
  if (residentialPage) payload.product = 'Residential';
  let extra = {};
  if (typeof data.extra === 'string' && data.extra.length <= 24000) {
    try { const parsed = JSON.parse(data.extra); if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) extra = parsed; } catch {}
  }
  // Only the dedicated construction forms can claim a public guide source.
  const constructionForm = /^(?:quick-(?:es-)?(?:commercial-(?:construction-loans|spec-home-construction-loans|land-development-loans)|construction-loan-calculator|construction-(?:interest-reserve|builder-cash|owned-land|lot-release|term-sheet|draw-gap))|commercial-(?:construction-loans|spec-home-construction-loans|land-development-loans))$/.test(data.page || '');
  if (!constructionForm || !['owned-land', 'lot-release', 'interest-reserve', 'builder-cash', 'draw-interest', 'term-sheet', 'draw-gap', 'multi-spec', 'land-development'].includes(extra.construction_guide)) delete extra.construction_guide;
  const worksheet = /^quick-(?:es-)?construction-(owned-land|lot-release|term-sheet|draw-gap)$/.exec(data.page || '');
  if (!worksheet || worksheet[1] !== extra.construction_guide || extra.construction_tool_used !== 'yes') {
    delete extra.construction_tool_used;
  }
  if (constructionForm) extra.source_form_id = data.page;
  if (data.page === 'commercial-spec-home-construction-loans') {
    payload.page = 'website-commercial';
    payload.product = 'Commercial';
  }
  if (data.page === 'contact') {
    if (['Financing', 'Professional introduction'].includes(data.inquiry_purpose)) {
      extra.inquiry_purpose = data.inquiry_purpose;
    }
    if (['Commercial', 'Residential', 'SBA', 'DSCR', 'Not sure'].includes(data.product_choice)) {
      payload.product = data.product_choice;
    }
  }
  if (data.page === 'commercial-multifamily' && ['Email', 'Text'].includes(data.contact_preference)) {
    extra.contact_preference = data.contact_preference;
  }
  // Native quick forms retain reply choice even when JavaScript is unavailable.
  if (data.inquiry_path === 'quick-v1') {
    for (const field of ['inquiry_path', 'loan_program', 'contact_preference']) {
      if (typeof data[field] === 'string' && data[field].length <= 160 && extra[field] === undefined) extra[field] = data[field];
    }
  }
  // The CRM accepts a fixed set of page identifiers. Keep the specific new
  // form in context and route quick inquiries through its existing product lane.
  if (extra.inquiry_path === 'quick-v1' && /^quick-/.test(payload.page || '')) {
    const crmPage = { DSCR: 'website-dscr', Commercial: 'website-commercial', SBA: 'website-sba', Residential: 'residential' }[payload.product];
    if (crmPage) {
      extra.source_form_id = payload.page;
      payload.page = crmPage;
    }
  }
  payload.extra = { ...extra, netlify_submission_id: submission.id };
  let failure = 'network';
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      const response = await fetch(url.href, {
        method: 'POST', redirect: 'error', signal: AbortSignal.timeout(2500),
        headers: { 'Content-Type': 'application/json', 'X-Stonehaven-Relay-Key': key },
        body: JSON.stringify(payload),
      });
      const result = await response.json().catch(() => null);
      if (response.ok && ['created', 'duplicate'].includes(result?.status) && result?.lead?.id) {
        console.info('CRM relay accepted', submission.id);
        return { statusCode: 200, body: '' };
      }
      failure = 'HTTP ' + response.status;
      if (response.status >= 400 && response.status < 500 && response.status !== 429) break;
    } catch { failure = 'network'; }
  }
  // Do not log contact details, response bodies, or the shared secret. The
  // original submission remains in Forms, with its email notification intact.
  throw new Error(`CRM relay failed (${failure}); retained Netlify submission ${submission.id}`);
};
