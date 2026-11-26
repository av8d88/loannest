/* Shared page logic for state mortgage calculator pages */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };

  function run() {
    var price = parseFloat($("price").value) || 0;
    var downPct = parseFloat($("down").value) || 0;
    var rate = parseFloat($("rate").value) || 0;
    var years = parseFloat($("years").value) || 30;
    var ptax = parseFloat($("ptax").value) || 0;
    var ins = parseFloat($("ins").value) || 0;

    var r = LN.mortgage({ price: price, downPct: downPct, rate: rate, years: years, ptaxPct: ptax, insuranceYear: ins });

    $("r-total").textContent = LN.money(r.totalM);
    $("r-pi").textContent = LN.money(r.pi);
    $("r-tax").textContent = LN.money(r.taxM);
    $("r-ins").textContent = LN.money(r.insM);
    $("r-pmi").textContent = LN.money(r.pmiM);
    $("r-down").textContent = LN.money0(r.down);
    $("r-principal").textContent = LN.money0(r.principal);
    $("r-interest").textContent = LN.money0(r.totalInterest);
    $("r-cost").textContent = LN.money0(r.totalCost + r.down + r.taxM * 12 * years + ins * years + r.totalPmi);

    var rows = "";
    r.yearly.forEach(function (y) {
      rows += "<tr><td>Year " + y.year + "</td><td class='num'>" + LN.money0(y.balance) + "</td></tr>";
    });
    $("r-sched").innerHTML = rows;

    $("results").classList.add("show");
  }

  document.addEventListener("DOMContentLoaded", function () {
    $("calc-btn").addEventListener("click", run);
    ["price", "down", "rate", "years", "ptax", "ins"].forEach(function (id) {
      $(id).addEventListener("change", run);
      $(id).addEventListener("input", run);
    });
  });
})();
