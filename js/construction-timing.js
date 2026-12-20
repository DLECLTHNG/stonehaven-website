// Shared by the full planner and the owned-land guide. No storage or network.
(function () {
  'use strict';
  const el = id => document.getElementById(id);
  const panel = el('first-draw');
  if (!panel) return;
  const money = new Intl.NumberFormat(document.documentElement.lang === 'es' ? 'es-US' : 'en-US',
    {style:'currency', currency:'USD', minimumFractionDigits:0, maximumFractionDigits:2});
  window.shDrawTiming = function (result) {
    panel.hidden = !result;
    if (!result) return false;
    const first = el('first-invoice'), next = el('next-invoice');
    const amounts = first.validity.valid && next.validity.valid &&
      window.SH_CONSTRUCTION.beforeDraw(result, first.valueAsNumber, next.valueAsNumber);
    el('cash-warning').hidden = !!amounts;
    panel.querySelectorAll('dl').forEach(row => { row.hidden = !amounts; });
    if (!amounts) return false;
    for (const [id, key] of Object.entries({permanent:'gap', advance:'advance', first:'base', late:'late'})) {
      el('cash-' + id).textContent = money.format(amounts[key]);
    }
    return true;
  };
})();
