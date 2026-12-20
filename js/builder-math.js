// Educational cash-flow estimates. All monetary inputs are dollars.
(function (root) {
  'use strict';
  function dollars(value) {
    return Number.isFinite(value) && value >= 0 && value <= 1e12;
  }
  function cents(amount) { return Math.round(amount * 100); }

  // Sale proceeds are unavailable until closing. Count the first start once.
  function lateSale(first, months, monthly) {
    if (!first || ![first.cash, first.net].every(Number.isFinite) || !dollars(monthly) ||
        !Number.isInteger(months) || months < 0 || months > 120) return null;
    const carry = months * cents(monthly);
    const before = cents(first.net) - cents(first.cash) + carry;
    if (!Number.isSafeInteger(before) || before < 0) return null;
    return {before:before / 100, carry:carry / 100, gap:Math.max(0,carry - cents(first.cash)) / 100};
  }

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
  // Reimbursements enter cash only after that day's bills have cleared.
  function workingCapital(cash, hold, delay, phases) {
    const day = n => Number.isInteger(n) && n >= 0 && n <= 3650;
    if (!dollars(cash) || !Number.isFinite(hold) || hold < 0 || hold > 100 || !day(delay) ||
        !Array.isArray(phases) || !phases.length || phases.length > 12) return null;
    const days = new Map();
    function at(n) {
      if (!days.has(n)) days.set(n, {out:0, incoming:0});
      return days.get(n);
    }
    let held = 0;
    for (const row of phases) {
      if (!row || !day(row.paid) || !day(row.received) || !dollars(row.bill) ||
          !dollars(row.gross) || row.gross > row.bill || (row.gross && row.received < row.paid)) return null;
      const retention = Math.round(cents(row.gross) * (hold / 100));
      held += retention;
      at(row.paid).out += cents(row.bill);
      if (row.gross) at(row.received + delay).incoming += cents(row.gross) - retention;
    }
    let balance = cents(cash), low = 0, peakDay = null;
    const schedule = [];
    for (const n of [...days.keys()].sort((a,b) => a - b)) {
      const {out, incoming} = days.get(n);
      balance -= out;
      if (balance < low) { low = balance; peakDay = n; }
      const before = balance;
      balance += incoming;
      schedule.push([n, out / 100, incoming / 100, before / 100, balance / 100]);
    }
    return {gap:Math.abs(low) / 100, peakDay, held:held / 100, end:balance / 100, schedule};
  }

  var api = {lateSale: lateSale, workingCapital: workingCapital, subdivision: subdivision, proposal: proposal};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.SH_BUILDER = api;
})(typeof window !== 'undefined' ? window : globalThis);
