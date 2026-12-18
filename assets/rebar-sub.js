/* محرّك استبدال حديد التسليح — بدون مكتبات.
   As = (π/4 × d²) / s  (لكل متر طول) — والمسافة المكافئة لقطر جديد = (π/4 × d²) / As المطلوبة.

   الحدود كلها من ECP 203/2025 نفسه (الباب السابع — التفاصيل الإنشائية):

   أسياخ مفردة — بند 7-3-3-1 وشكل 7-2(أ):
     المسافة الصافية b لا تقل عن الأكبر من (قطر السيخ الأكبر φmax، و١.٥ × المقاس الاعتباري الأكبر للركام).

   أسياخ مجمعة (حزمة) — بند 7-3-3-1 وشكل 7-2(ب) + بند 4-2-5-1-2-5:
     القطر المكافئ للحزمة: φe = 1.40φ لسيخين، و1.70φ لثلاثة أسياخ (بنود الكود نفسها، مش √n).
     المسافة الصافية a بين حزمتين متجاورتين لا تقل عن الأكبر من (φe، و١.٥ × الركام، والركام + ١٥ مم).
     تعريف b للحزمة = الأكبر من (φmax، φe، ١.٥ × الركام) وده أصغر من a دايمًا، فالحكم على a.
     شروط بند 7-3-3-4: حديد ذو نتوءات فقط، وأكبر سيخ في الحزمة ≤ ٢٨ مم، وفرق الأقطار ≤ ٤ مم.

   أقصى مسافة مسموحة في العنصر (maxSpacing) لازم تيجي من المستخدم — مفيش قيمة افتراضية صامتة.
   وعرض الحزمة بيتحسب من الترتيب الفعلي (صف واحد أو مثلث) زي ما بند 4-2-5-1-2-5 بيقول إن
   المسافة والغطاء بيقيسوا على ترتيب الأسياخ الفعلي في القطاع. */
var RS = (function () {
  var DIAMS = [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32];
  /* بند 4-2-5-1-2-5 — القطر المكافئ للحزمة */
  var PHI_E = { 2: 1.40, 3: 1.70 };

  function area(d) { return Math.PI / 4 * d * d; }
  function weight(d) { return d * d / 162; }
  /* مساحة الحديد لكل متر طول (مم²/م) */
  function asPerMeter(d, s) { return area(d) * 1000 / s; }
  /* المسافة اللي بتدي نفس مساحة الحديد لقطر جديد */
  function spacingFor(dNew, as) { return area(dNew) * 1000 / as; }
  /* b — أسياخ مفردة، بند 7-3-3-1: الأكبر من قطر السيخ و١.٥ × الركام */
  function minClear(d, agg) {
    var a = agg || 20;
    return Math.max(d, 1.5 * a);
  }
  /* a — أسياخ مجمعة، بند 7-3-3-1: الأكبر من φe و١.٥ × الركام و(الركام + ١٥ مم) */
  function minClearBundle(phiE, agg) {
    var g = agg || 20;
    return Math.max(phiE, 1.5 * g, g + 15);
  }
  /* φe — بند 4-2-5-1-2-5: 1.40φ لسيخين و1.70φ لثلاثة. أكتر من ٣ مش معطى في الكود */
  function phiE(d, n) {
    var k = PHI_E[n];
    return k ? k * d : null;
  }
  /* عرض الحزمة في اتجاه المسافة، من الترتيب الفعلي */
  function bundleWidth(d, n, arr) {
    if (n === 3 && arr === 'tri') return 2 * d;
    return n * d;
  }

  function analyse(o) {
    var d = +o.d, s = +o.spacing, agg = +o.agg || 20;
    var maxS = +o.maxSpacing;
    var hasMax = isFinite(maxS) && maxS > 0;
    var bundled = !!o.bundled;
    var n = bundled ? (+o.n || 2) : 1;
    var arr = o.arr || 'row';
    var ribbed = o.ribbed !== false;
    var nOk = !bundled || (n === 2 || n === 3);
    var phiOrig = bundled && nOk ? phiE(d, n) : null;
    var wOrig = bundled ? bundleWidth(d, n, arr) : d;
    var as = asPerMeter(d, s) * n;                 /* الحزمة = n أسياخ لكل مسافة */
    var clearOrig = s - wOrig;
    var minClearOrig = bundled
      ? (phiOrig === null ? null : minClearBundle(phiOrig, agg))
      : minClear(d, agg);
    var judgedAll = bundled ? (hasMax && nOk && ribbed) : hasMax;
    var rows = [];
    for (var i = 0; i < DIAMS.length; i++) {
      var dn = DIAMS[i];
      var sn = spacingFor(dn, as / n);             /* مسافة مراكز الحزم */
      var diff = (asPerMeter(dn, sn) * n - as) / as * 100;
      /* مسافة عملية: أقرب ٥ مم، وده اللي بيتنفذ فعلاً */
      var sp = Math.max(5, Math.floor(sn / 5) * 5);   /* بنقرّب لتحت عشان الحديد ميقلش */
      var ap = asPerMeter(dn, sp) * n;
      var dp = (ap - as) / as * 100;
      var w = bundled ? bundleWidth(dn, n, arr) : dn;
      var clear = sp - w;
      var ph = bundled ? phiE(dn, n) : null;
      var minC = bundled
        ? (ph === null ? null : minClearBundle(ph, agg))
        : minClear(dn, agg);
      var issues = [];
      if (Math.abs(diff) > 0.5) issues.push('area');
      if (minC !== null && clear < minC - 1e-9) issues.push('tight');
      if (sp < w) issues.push('overlap');
      if (bundled && dn > 28) issues.push('dia28');   /* بند 7-3-3-4-ب — قبل فحص المسافة */
      if (hasMax && sp > maxS + 1e-9) issues.push('wide');
      rows.push({
        d: dn, n: n, spacing: sn, spacingCm: sn / 10, area: asPerMeter(dn, sn) * n, diff: diff,
        pract: sp, practCm: sp / 10, areaPract: ap, diffPract: dp,
        width: w, clear: clear, minClear: minC, phiE: ph,
        judged: judgedAll, ok: judgedAll && issues.length === 0, issues: issues
      });
    }
    return { d: d, spacing: s, as: as, agg: agg, n: n, arr: arr, ribbed: ribbed, nOk: nOk,
             maxSpacing: hasMax ? maxS : null, hasMax: hasMax,
             bundled: bundled, judged: judgedAll, phiEOrig: phiOrig,
             widthOrig: wOrig, clearOrig: clearOrig, minClearOrig: minClearOrig, rows: rows };
  }
  function fmt(x, dec) {
    if (typeof x !== 'number' || !isFinite(x)) return '—';
    var p = Math.pow(10, dec == null ? 2 : dec);
    return String(Math.round(x * p) / p);
  }
  return { DIAMS: DIAMS, PHI_E: PHI_E, area: area, weight: weight, asPerMeter: asPerMeter,
           spacingFor: spacingFor, minClear: minClear, minClearBundle: minClearBundle,
           phiE: phiE, bundleWidth: bundleWidth, analyse: analyse, fmt: fmt };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = RS;
