/* محرّك استبدال حديد التسليح — بدون مكتبات.
   As = (π/4 × d²) / s  (لكل متر طول) — والمسافة المكافئة لقطر جديد = (π/4 × d²) / As المطلوبة.
   الأسياخ المفردة فقط هي اللي المحرّك بيحكم عليها. وضع الأسياخ المجمعة (bundled) مش محسوب:
   القطر المكافئ للمجموعة وهندسة المجموعة لسه مش منفذين، فالأداة بترجع judged=false
   عشان الواجهة تعلّم النتيجة «مش متحسب» بدل ما تطلع pass.
   وأقصى مسافة مسموحة في العنصر لازم تيجي من المستخدم (maxSpacing) — مفيش قيمة افتراضية صامتة. */
var RS = (function () {
  var DIAMS = [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32];

  function area(d) { return Math.PI / 4 * d * d; }
  function weight(d) { return d * d / 162; }
  /* مساحة الحديد لكل متر طول (مم²/م) */
  function asPerMeter(d, s) { return area(d) * 1000 / s; }
  /* المسافة اللي بتدي نفس مساحة الحديد لقطر جديد */
  function spacingFor(dNew, as) { return area(dNew) * 1000 / as; }
  /* الحد الأدنى للصافي — أسياخ مفردة، ECP 203/2025 بند 7-3-3-1:
     الأكبر من قطر السيخ الأكبر، و1.5 × المقاس الاعتباري الأكبر للركام. */
  function minClear(d, agg) {
    var a = agg || 20;
    return Math.max(d, 1.5 * a);
  }

  function analyse(o) {
    var d = +o.d, s = +o.spacing, agg = +o.agg || 20;
    var maxS = +o.maxSpacing;
    var hasMax = isFinite(maxS) && maxS > 0;
    var bundled = !!o.bundled;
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
      var clear = sp - dn;                            /* مفردة فقط */
      var minC = minClear(dn, agg);
      var issues = [];
      if (Math.abs(diff) > 0.5) issues.push('area');
      if (clear < minC - 1e-9) issues.push('tight');
      if (hasMax && sp > maxS + 1e-9) issues.push('wide');
      if (sp < dn) issues.push('overlap');
      /* الحكم بيتعلق بالوضع المفرد + وجود أقصى مسافة من المستخدم */
      var judged = !bundled && hasMax;
      rows.push({
        d: dn, spacing: sn, spacingCm: sn / 10, area: asPerMeter(dn, sn), diff: diff,
        pract: sp, practCm: sp / 10, areaPract: ap, diffPract: dp,
        clear: bundled ? null : clear, minClear: minC,
        judged: judged, ok: judged && issues.length === 0, issues: issues
      });
    }
    return { d: d, spacing: s, as: as, agg: agg,
             maxSpacing: hasMax ? maxS : null, hasMax: hasMax,
             bundled: bundled, judged: !bundled && hasMax,
             minClearOrig: minClear(d, agg), clearOrig: s - d, rows: rows };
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
