(function () {
  'use strict';
  const panel = document.querySelector('[data-builder-tool]');
  if (!panel || !window.SH_BUILDER) return;
  const guide = panel.dataset.builderTool;
  const es = document.documentElement.lang === 'es';
  const t = (en, sp) => es ? sp : en;
  const money = new Intl.NumberFormat(es ? 'es-US' : 'en-US', {style:'currency', currency:'USD', minimumFractionDigits:0, maximumFractionDigits:2});
  const format = value => money.format(value);
  const el = id => document.getElementById(id);
  const read = id => el(id).validity.valid ? el(id).valueAsNumber : NaN;
  const write = (id, text) => { el(id).textContent = text; };
  const results = panel.querySelector('.bt-results');
  const error = panel.querySelector('.bt-error');

  function updateLand() {
    const p = {mode:'owned', soft:0, contingency:0, finance:0};
    for (const key of ['land','payoff','hard','excluded','value','ltc','ltv']) p[key] = read('le-' + key);
    const result = window.SH_CONSTRUCTION.size(p);
    if (!result) return false;
    result.available = Math.max(0, result.loan - p.payoff);
    for (const key of ['landEquity','loan','byCost','byValue','available','gap']) write('le-' + key, format(result[key]));
    const notes = {
      need: t('The model covers the eligible uses. Check cash timing before the first draw.', 'El cálculo cubre los usos elegibles. Revise el efectivo antes del primer desembolso.'),
      cost: t('The cost limit sets the loan amount.', 'El límite sobre costo determina el préstamo.'),
      value: t('The completed value limits the loan amount.', 'El valor final limita el préstamo.')
    };
    let note = notes[result.binding];
    if (result.loan < p.payoff) note += t(' Cash needed for the payoff alone is ', ' Solo para liquidar la deuda necesitaría ') + format(p.payoff - result.loan) + '.';
    write('le-comment', note);
    window.shDrawTiming(result);
    return true;
  }

  function updateTerms() {
    const project = {};
    for (const key of ['cost','uses','value','months']) project[key] = read('tc-' + key);
    const offers = {};
    for (const letter of ['A','B']) {
      const prefix = 'tc-' + letter + '-';
      const offer = {};
      for (const key of ['loan','average','rate','points','reserve','fees']) offer[key] = read(prefix + key);
      const result = window.SH_BUILDER.proposal(project, offer);
      if (!result) return false;
      offers[letter] = result;
      for (const [key, value] of Object.entries(result)) {
        const ratio = key === 'ltc' || key === 'ltv';
        write(prefix + key, ratio ? value.toFixed(1) + '%' : format(value));
      }
    }
    const difference = Math.round(offers.A.total * 100) - Math.round(offers.B.total * 100);
    const gap = Math.round(offers.A.gap * 100) - Math.round(offers.B.gap * 100);
    const lower = difference > 0 ? 'B' : 'A';
    const smaller = gap > 0 ? 'B' : 'A';
    const costText = difference === 0 ? t('Estimated charges are equal.', 'Los cargos estimados son iguales.') :
      t(lower + ' costs ' + format(Math.abs(difference) / 100) + ' less in estimated charges.',
        lower + ' cuesta ' + format(Math.abs(difference) / 100) + ' menos en cargos estimados.');
    const gapText = gap === 0 ? t('Both have the same budget gap.', 'El déficit es igual en ambas ofertas.') :
      t(smaller + ' leaves a ' + format(Math.abs(gap) / 100) + ' smaller budget gap.',
        smaller + ' reduce el déficit en ' + format(Math.abs(gap) / 100) + '.');
    write('tc-comment', costText + ' ' + gapText);
    return true;
  }

  let lots = [];
  let parked = [];
  const keys = ['sale','costs','release','start'];
  const select = el('lr-selected');
  function showSelected() {
    const index = select.selectedIndex;
    for (const key of keys) {
      const field = el('lr-custom-' + key);
      field.value = lots[index].edits[key] ?? '';
      field.placeholder = el('lr-' + key).value;
    }
    el('lr-up').disabled = index === 0;
    el('lr-down').disabled = index === lots.length - 1;
  }
  function refreshOrder(index) {
    const options = lots.map((lot, i) => new Option(t('Sale ', 'Venta ') + (i + 1) + t(' · Lot ', ' · Lote ') + lot.id, lot.id));
    select.replaceChildren(...options);
    select.selectedIndex = Math.max(0, Math.min(index, lots.length - 1));
    showSelected();
  }
  function resizeLots(count) {
    if (lots.length === count) return;
    if (count < lots.length) parked = lots.splice(count).concat(parked);
    while (lots.length < count) {
      lots.push(parked.shift() || {id: lots.length + 1, edits:{}});
    }
    refreshOrder(select.selectedIndex);
  }
  function updateLots() {
    const count = read('lr-count');
    if (!Number.isInteger(count)) return false;
    resizeLots(count);
    const base = {};
    for (const key of keys) {
      base[key] = read('lr-' + key);
      el('lr-custom-' + key).placeholder = el('lr-' + key).value;
    }
    const sales = lots.map(lot => {
      const sale = {...base};
      for (const [key, value] of Object.entries(lot.edits)) sale[key] = Number(value);
      return sale;
    });
    const result = window.SH_BUILDER.subdivision(read('lr-debt'), sales);
    if (!result) return false;
    write('lr-net', format(result.schedule[0].net));
    write('lr-gap', format(result.schedule[0].cash));
    write('lr-funding', format(result.funding));
    write('lr-cash', format(result.cash));
    const peak = result.lowAt ? t('The largest gap occurs after sale ', 'El mayor déficit se produce tras la venta ') + result.lowAt + '. ' :
      t('Sale proceeds cover the modeled allocations. ', 'Los ingresos cubren los importes previstos. ');
    const payoff = result.paidOffAt ? t('The loan is paid off at sale ', 'La deuda se liquida en la venta ') + result.paidOffAt + '.' : '';
    write('lr-comment', peak + payoff);
    const first = result.schedule[0];
    const timing = window.SH_BUILDER.lateSale(first, read('lr-delay'), read('lr-carry'));
    el('lr-warning').hidden = !!timing;
    el('late-sale').querySelectorAll('dl').forEach(row => { row.hidden = !timing; });
    if (timing) {
      write('lr-ontime', format(Math.max(0, -first.cash)));
      write('lr-extra', format(timing.carry));
      write('lr-before', format(timing.before));
      write('lr-after', format(timing.gap));
    }
    const rows = document.createDocumentFragment();
    result.schedule.forEach((sale, index) => {
      const tr = document.createElement('tr');
      for (const value of [index + 1, lots[index].id, format(sale.payment), format(sale.debt), format(sale.net), format(sale.cash)]) {
        const cell = document.createElement('td');
        cell.textContent = value;
        tr.append(cell);
      }
      rows.append(tr);
    });
    el('lr-sales').replaceChildren(rows);
    return true;
  }

  function updateDraws() {
    const phases = [];
    for (let i = 1; i <= read('wc-count'); i++) {
      const row = {};
      for (const k of ['bill','paid','gross','received']) row[k] = read('wc-' + i + '-' + k);
      phases.push(row);
    }
    const run = delay => window.SH_BUILDER.workingCapital(read('wc-cash'), read('wc-hold'), delay, phases);
    const base = run(0), stress = run(read('wc-delay'));
    if (!base || !stress) return false;
    write('wc-base', format(base.gap));
    for (const k of ['gap','held','end']) write('wc-' + k, format(stress[k]));
    write('wc-comment', stress.gap
      ? t('With the delay, the largest shortfall is on day ', 'Con la demora, el mayor déficit ocurre el día ') +
        stress.peakDay + t(', before receipts that day.', ', antes de los cobros de ese día.')
      : t('Starting cash covers all modeled payments, even with the delay.', 'El efectivo inicial cubre los pagos incluso con la demora.'));
    const fragment = document.createDocumentFragment();
    for (const values of stress.schedule) {
      const tr = document.createElement('tr');
      values.forEach((value, index) => {
        const cell = document.createElement(index ? 'td' : 'th');
        if (!index) cell.scope = 'row';
        cell.textContent = index ? format(value) : value;
        tr.append(cell);
      });
      fragment.append(tr);
    }
    el('wc-days').replaceChildren(fragment);
    return true;
  }

  const calculate = {'draw-gap':updateDraws, 'lot-release':updateLots, 'owned-land':updateLand, 'term-sheet':updateTerms}[guide];
  function update(event) {
    if (guide === 'draw-gap' && el('wc-count').validity.valid) {
      panel.querySelectorAll('.wc-phase').forEach((row, i) => {
        row.disabled = row.hidden = i >= read('wc-count');
      });
    }
    const inputsValid = Array.from(panel.querySelectorAll('input')).every(input => input.closest('.cash-timing') || input.validity.valid);
    if (select) {
      select.disabled = !inputsValid;
      el('lr-up').disabled = !inputsValid || select.selectedIndex <= 0;
      el('lr-down').disabled = !inputsValid || select.selectedIndex === lots.length - 1;
    }
    const valid = inputsValid && calculate();
    results.hidden = !valid;
    error.hidden = valid;
    const timing = event && event.target.closest('.cash-timing');
    if (valid && event && event.isTrusted && event.target !== select &&
        (!timing || timing.querySelector('[id$="-warning"]').hidden)) {
      document.dispatchEvent(new CustomEvent('sh-builder-edit'));
    }
  }
  if (select) {
    select.addEventListener('change', () => {
      showSelected();
      update();
    });
    for (const key of keys) {
      const field = el('lr-custom-' + key);
      field.addEventListener('input', () => {
        const edits = lots[select.selectedIndex].edits;
        if (field.value === '') delete edits[key];
        else edits[key] = field.value;
      });
    }
    function move(offset, event) {
      const index = select.selectedIndex;
      const target = index + offset;
      if (target < 0 || target >= lots.length) return;
      [lots[index], lots[target]] = [lots[target], lots[index]];
      refreshOrder(target);
      update(event);
    }
    el('lr-up').addEventListener('click', event => move(-1, event));
    el('lr-down').addEventListener('click', event => move(1, event));
  }
  if (el('tc-print')) {
    el('tc-print').addEventListener('click', () => {
      document.body.classList.add('print-offers');
      window.print();
    });
    window.addEventListener('afterprint', () => document.body.classList.remove('print-offers'));
  }
  panel.addEventListener('input', update);
  el('bt-reset').addEventListener('click', () => {
    for (const input of panel.querySelectorAll('input')) input.value = input.defaultValue;
    lots = [];
    parked = [];
    if (select) select.replaceChildren();
    update();
    panel.querySelector('input').focus();
  });
  update();
  panel.hidden = false;
  el('bt-open').hidden = false;
  const fallback = el('lot-release-table');
  if (fallback) fallback.hidden = true;
})();
