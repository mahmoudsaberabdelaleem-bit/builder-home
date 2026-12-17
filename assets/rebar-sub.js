/* محرّك استبدال حديد التسليح — بدون مكتبات.
   As = (π/4 × d²) / s  (لكل متر طول) — والمسافة المكافئة لقطر جديد = (π/4 × d²) / As المطلوبة. */
var RS = (function () {
  var DIAMS = [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32];

  function area(d) { return Math.PI / 4 * d * d; }
  function weight(d) { return d * d / 162; }
  /* مساحة الحديد لكل متر طول (مم²/م) */
  function asPerMeter(d, s) { return area(d) * 1000 / s; }
  /* المسافة اللي بتدي نفس مساحة الحديد لقطر جديد */
  function spacingFor(dNew, as) { return area(dNew) * 1000 / as; }
  /* ECP 203/2025 بند 7-3-3-1:
     أسياخ مفردة: الأكبر من قطر السيخ الأكبر، و1.5 × المقاس الاعتباري الأكبر للركام.
     أسياخ مجمعة: الأكبر من 1.5 × المقاس، و(المقاس + 15 مم) — مع مراعاة القطر الكاف للجزمة. */
  function minClear(d, agg, bundled) {
    var a = agg || 20;
    if (bundled) return Math.max(1.5 * a, a + 15);
    return Math.max(d, 1.5 * a);
  }

  function analyse(o) {
    var d = +o.d, s = +o.spacing, agg = +o.agg || 20, maxS = +o.maxSpacing || 250;
    var as = asPerMeter(d, s);
    var rows = [];
    for (var i = 0; i < DIAMS.length; i++) {
      var dn = DIAMS[i];
      var sn = spacingFor(dn, as);
      var diff = (asPerMeter(dn, sn) - as) / as * 100;
      /* مسافة عملية: أقرب ٥ مم، وده اللي بيتنفذ فعلاً */
      var sp = Math.max(5, Math.floor(sn / 5) * 5);   /* بنقرّب لتحت عشان الحديد ميقلش */
      var ap = asPerMeter(dn, sp);
      var dp = (ap - as) / as * 100;
      var clear = sp - dn;
      var minC = minClear(dn, agg, o.bundled);
      var status = [];
      if (Math.abs(diff) > 0.5) status.push('area');
      if (clear < minC - 1e-9) status.push('tight');
      if (sp > maxS + 1e-9) status.push('wide');
      if (sp < dn) status.push('overlap');
      rows.push({
        d: dn, spacing: sn, spacingCm: sn / 10, area: asPerMeter(dn, sn), diff: diff,
        pract: sp, practCm: sp / 10, areaPract: ap, diffPract: dp,
        clear: clear, minClear: minC, ok: status.length === 0, issues: status
      });
    }
    return { d: d, spacing: s, as: as, agg: agg, maxSpacing: maxS,
             bundled: !!o.bundled, minClearOrig: minClear(d, agg, o.bundled),
             clearOrig: s - d, rows: rows };
  }
  function fmt(x, dec) {
    if (typeof x !== 'number' || !isFinite(x)) return '—';
    var p = Math.pow(10, dec == null ? 2 : dec);
    return String(Math.round(x * p) / p);
  }
  return { DIAMS: DIAMS, area: area, weight: weight, asPerMeter: asPerMeter,
           spacingFor: spacingFor, minClear: minClear, analyse: analyse, fmt: fmt };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = RS;
