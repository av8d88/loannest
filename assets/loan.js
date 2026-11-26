/* LoanNest calculation engine */
(function (global) {
  "use strict";

  // Monthly payment for an amortizing loan
  function payment(principal, annualRatePct, years) {
    var n = Math.round(years * 12);
    if (n <= 0) return 0;
    var r = annualRatePct / 100 / 12;
    if (r === 0) return principal / n;
    var f = Math.pow(1 + r, n);
    return principal * r * f / (f - 1);
  }

  // Full mortgage breakdown
  // o: {price, downPct, rate, years, ptaxPct (annual % of value), insuranceYear, pmiPct (annual, if down<20%)}
  function mortgage(o) {
    var down = o.price * (o.downPct / 100);
    var principal = Math.max(0, o.price - down);
    var pi = payment(principal, o.rate, o.years);
    var taxM = o.price * (o.ptaxPct / 100) / 12;
    var insM = (o.insuranceYear || 1800) / 12;
    var pmiM = (o.downPct < 20 && principal > 0) ? principal * ((o.pmiPct || 0.5) / 100) / 12 : 0;
    var n = Math.round(o.years * 12);

    // totals (PMI drops at 78% LTV)
    var bal = principal, totalInterest = 0, totalPmi = 0, r = o.rate / 100 / 12;
    var sched = [];
    for (var i = 1; i <= n; i++) {
      var intPart = bal * r;
      var prinPart = pi - intPart;
      bal = Math.max(0, bal - prinPart);
      totalInterest += intPart;
      if (o.downPct < 20 && bal > 0.78 * o.price) totalPmi += pmiM;
      if (i % 12 === 0) sched.push({ year: i / 12, balance: bal });
    }
    return {
      down: down, principal: principal, pi: pi, taxM: taxM, insM: insM, pmiM: pmiM,
      totalM: pi + taxM + insM + pmiM,
      totalInterest: totalInterest, totalPmi: totalPmi,
      totalCost: principal + totalInterest, yearly: sched
    };
  }

  // Generic loan (auto / personal)
  function loan(o) {
    var pmt = payment(o.principal, o.rate, o.years);
    var n = Math.round(o.years * 12);
    return { pmt: pmt, totalInterest: pmt * n - o.principal, total: pmt * n, months: n };
  }

  // Credit card payoff: months & interest with fixed monthly payment
  function ccPayoff(balance, aprPct, monthly) {
    var r = aprPct / 100 / 12;
    if (monthly <= balance * r) return { never: true };
    var months = Math.ceil(-Math.log(1 - balance * r / monthly) / Math.log(1 + r));
    var total = 0, bal = balance, m = 0;
    while (bal > 0 && m < 1200) {
      var interest = bal * r;
      bal = Math.max(0, bal + interest - monthly);
      total += Math.min(monthly, bal + interest + monthly - (bal + interest - monthly)) || monthly;
      total = total; // keep simple
      m++;
    }
    // recompute total paid precisely
    bal = balance; var paid = 0;
    for (var i = 0; i < m; i++) {
      var int2 = bal * r;
      var pay = Math.min(monthly, bal + int2);
      paid += pay;
      bal = bal + int2 - pay;
    }
    return { months: m, totalPaid: paid, totalInterest: paid - balance };
  }

  // Compound growth: principal + monthly contributions
  function compound(o) {
    var r = o.rate / 100 / 12, bal = o.principal, rows = [];
    for (var y = 1; y <= o.years; y++) {
      for (var m = 0; m < 12; m++) bal = bal * (1 + r) + o.monthly;
      rows.push({ year: y, value: bal });
    }
    var contrib = o.principal + o.monthly * 12 * o.years;
    return { final: bal, contrib: contrib, growth: bal - contrib, rows: rows };
  }

  // Extra payment impact on an amortizing loan
  function extraPay(o) {
    var basePmt = payment(o.principal, o.rate, o.years);
    var r = o.rate / 100 / 12;
    function sim(monthlyPay) {
      var bal = o.principal, months = 0, interest = 0;
      while (bal > 0 && months < 1200) {
        var int = bal * r;
        interest += int;
        bal = bal + int - Math.min(monthlyPay, bal + int);
        months++;
      }
      return { months: months, interest: interest };
    }
    var a = sim(basePmt), b = sim(basePmt + o.extra);
    return {
      basePmt: basePmt,
      baseMonths: a.months, newMonths: b.months,
      monthsSaved: a.months - b.months,
      interestSaved: a.interest - b.interest,
      baseInterest: a.interest, newInterest: b.interest
    };
  }

  function money(n) { return "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function money0(n) { return "$" + Math.round(n).toLocaleString("en-US"); }

  global.LN = { payment: payment, mortgage: mortgage, loan: loan, ccPayoff: ccPayoff,
    compound: compound, extraPay: extraPay, money: money, money0: money0 };
})(window);
