// Educational cash-flow estimates. All monetary inputs are dollars.
(function (root) {
  'use strict';
  function dollars(value) {
    return Number.isFinite(value) && value >= 0 && value <= 1e12;
  }
  function cents(amount) { return Math.round(amount * 100); }

  function subdivision(debt, lots) {
    if (!dollars(debt) || !Array.isArray(lots) || !lots.length || lots.length > 500) return null;
    var outstanding = cents(debt);
    var cash = 0, low = 0, lowAt = 0, paidOffAt = null;
    var schedule = [];
    for (var i = 0; i < lots.length; i++) {
      var lot = lots[i];
      if (!lot || ![lot.sale, lot.costs, lot.release, lot.start].every(dollars)) return null;
      // Final sale retires any remaining debt. No draws or re-borrowing.
      var payment = i === lots.length - 1 ? outstanding : Math.min(outstanding, cents(lot.release));
      outstanding -= payment;
      if (!outstanding && payment > 0) paidOffAt = i + 1;
      var net = cents(lot.sale) - cents(lot.costs) - payment;
      cash += net - cents(lot.start);
      if (!Number.isSafeInteger(cash)) return null;
      if (cash < low) {
        low = cash;
        lowAt = i + 1;
      }
      schedule.push({payment: payment / 100, debt: outstanding / 100, net: net / 100, cash: cash / 100});
    }
    return {schedule: schedule, funding: Math.abs(low) / 100, lowAt: lowAt, paidOffAt: paidOffAt, cash: cash / 100};
  }

  function proposal(project, offer) {
    if (!project || !offer || ![project.cost, project.uses, project.value, offer.loan, offer.average,
        offer.reserve, offer.fees].every(dollars) || !project.cost || !project.value || !offer.loan ||
        !Number.isSafeInteger(project.months) || project.months < 1 || project.months > 600 ||
        offer.average > offer.loan || offer.reserve > offer.loan ||
        ![offer.rate, offer.points].every(value => Number.isFinite(value) && value >= 0 && value <= 100)) return null;
    var interest = offer.average * (offer.rate / 100) * (project.months / 12);
    var charge = offer.loan * (offer.points / 100);
    var total = interest + charge + offer.fees;
    // Uses already include a financing allowance. A reserve inside the loan
    // pays interest only, so it cannot also fund ordinary construction costs.
    return {
      ltc: offer.loan / project.cost * 100,
      ltv: offer.loan / project.value * 100,
      gap: Math.max(0, project.uses - offer.loan),
      interest: interest,
      charge: charge,
      total: total,
      unreserved: offer.loan - offer.reserve,
      uncovered: Math.max(0, interest - offer.reserve)
    };
  }
  var api = {subdivision: subdivision, proposal: proposal};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.SH_BUILDER = api;
})(typeof window !== 'undefined' ? window : globalThis);
