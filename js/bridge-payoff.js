// This estimate runs locally and does not submit or store any inputs.
(() => {
  const panel = document.querySelector('.payoff-check');
  if (!panel) return;
  const fields = Array.from(panel.querySelectorAll('input'));
  const result = panel.querySelector('output');
  const gapField = result.querySelector('.cash-gap');
  const status = result.querySelector('.cash-status');
  const target = result.querySelector('.cash-target');
  const presets = panel.querySelectorAll('[data-loan]');
  const number = new Intl.NumberFormat('en-US');
  const dollars = value => '$' + number.format(value);

  function amount(input) {
    const text = input.value.trim();
    if (!/^\$?(?:\d+|\d{1,3}(?:,\d{3})+)$/.test(text)) return NaN;
    const value = Number(text.replace(/[$,]/g, ''));
    return Number.isSafeInteger(value) ? value : NaN;
  }

  function update() {
    const values = fields.map(amount);
    fields.forEach((field, i) => field.setAttribute('aria-invalid', String(!Number.isFinite(values[i]))));
    const [loan, payoff, costs] = values;
    const needed = payoff + costs;
    for (const button of presets) {
      const matches = loan === Number(button.dataset.loan) && payoff === 4600000 && costs === 150000;
      button.setAttribute('aria-pressed', String(matches));
    }
    if (!Number.isFinite(loan) || !Number.isSafeInteger(needed)) {
      gapField.textContent = '';
      status.textContent = 'Enter a valid whole dollar amount of zero or more in each field.';
      target.textContent = '';
      return;
    }
    const gap = loan - needed;
    gapField.textContent = dollars(Math.abs(gap));
    gapField.toggleAttribute('data-long', gapField.textContent.length > 11);
    status.textContent = gap < 0 ? 'additional cash needed'
      : gap > 0 ? 'estimated cushion' : 'The loan covers the payoff and costs exactly.';
    const amountDue = document.createElement('b');
    amountDue.textContent = dollars(needed);
    target.replaceChildren('Break-even loan amount ', amountDue);
  }

  for (const field of fields) {
    field.addEventListener('input', update);
    field.addEventListener('blur', () => {
      if (Number.isFinite(amount(field))) field.value = number.format(amount(field));
    });
  }
  for (const button of presets) {
    button.addEventListener('click', () => {
      const example = [Number(button.dataset.loan), 4600000, 150000];
      fields.forEach((field, i) => { field.value = number.format(example[i]); });
      update();
    });
  }
  update();
  panel.hidden = false;
})();
