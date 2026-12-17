/* اختبارات محرّك استبدال الحديد — node _build/test_rebar.js */
const RS = require('/tmp/bh/assets/rebar-sub.js');
let pass = 0, fail = 0;
function ok(cond, label, extra) {
  if (cond) { pass++; } else { fail++; console.log('FAIL', label, extra === undefined ? '' : extra); }
}
function near(a, b, tol, label) { ok(Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)), label, a + ' vs ' + b); }
function is(a, b, label) { ok(a === b, label, a + ' vs ' + b); }

/* --- المثال المرجعي: 16 مم كل 20 سم --- */
const as = RS.asPerMeter(16, 200);
near(as, 1005.31, 1e-4, 'As(16@200) = 1005.31 مم²/م');
near(RS.spacingFor(12, as), 112.5, 1e-3, '12 مم كل 11.25 سم');
near(RS.spacingFor(14, as), 153.1, 1e-3, '14 مم كل 15.3 سم');
near(RS.spacingFor(20, as), 312.5, 1e-3, '20 مم كل 31.25 سم');

/* --- الحالة 2: 12 مم كل 15 سم = 754 مم²/م --- */
const as2 = RS.asPerMeter(12, 150);
near(as2, 753.98, 1e-4, 'As(12@150) = 753.98');
near(RS.spacingFor(10, as2), 104.2, 1e-3, '10 مم كل 10.4 سم');

/* --- الحالة 3: 20 مم كل 25 سم = 1256.6 مم²/م --- */
const as3 = RS.asPerMeter(20, 250);
near(as3, 1256.64, 1e-4, 'As(20@250) = 1256.64');
near(RS.spacingFor(16, as3), 160.0, 1e-3, '16 مم كل 16 سم');

/* --- الأوزان --- */
near(RS.weight(16), 1.5802, 1e-3, 'وزن 16 = 1.58 كجم/م');
near(RS.weight(12), 0.8889, 1e-3, 'وزن 12 = 0.889 كجم/م');
near(RS.area(25), 490.87, 1e-4, 'مساحة 25 = 490.9 مم²');

/* --- ECP 203/2025 بند 7-3-3-1: الأكبر من (قطر السيخ، 1.5 × الركام) --- */
is(RS.minClear(12, 20), 30, 'minClear(12, ركام 20) = 30 مم');
is(RS.minClear(25, 20), 30, 'minClear(25, ركام 20) = 30 مم (الركام أكبر)');
is(RS.minClear(32, 20), 32, 'minClear(32, ركام 20) = 32 مم (القطر أكبر)');
is(RS.minClear(10, 25), 37.5, 'minClear(10, ركام 25) = 37.5');
is(RS.minClear(8, 10), 15, 'minClear(8, ركام 10) = 15 (القطر 8 أصغر)');
is(RS.minClear(20, 10), 20, 'minClear(20, ركام 10) = 20 (القطر أكبر)');
/* مجمعة: الأكبر من 1.5×المقاس و(المقاس+15) */
is(RS.minClear(16, 20, true), 35, 'مجمعة ركام 20 = 35 مم');
is(RS.minClear(16, 25, true), 40, 'مجمعة ركام 25 = 40 مم');

/* --- الحالة المرجعية كاملة --- */
const r = RS.analyse({ d: 16, spacing: 200, agg: 20, maxSpacing: 250 });
near(r.as, 1005.31, 1e-4, 'analyse As');
is(r.rows.length, 11, '11 قطر بديل');
const r12 = r.rows.find(x => x.d === 12);
near(r12.spacing, 112.5, 1e-3, 'صف 12 مم: 112.5 مم');
ok(r12.clear > r12.minClear, '12 مم كل 11.25 سم: الصافي 100.5 مم أوسع من الحد الأدنى', r12.clear);
ok(r12.issues.indexOf('tight') === -1, 'مفيش تحذير تزاحم في الحالة العادية');
const dense = RS.analyse({ d: 25, spacing: 100, agg: 20, maxSpacing: 250 });
const d12 = dense.rows.find(x => x.d === 12);
ok(d12.clear < d12.minClear, 'الحالة المزدحمة: الصافي أقل من الحد الأدنى', d12.clear);
ok(d12.issues.indexOf('tight') > -1, 'تحذير التزاحم بيظهر في الحالة المزدحمة');
const r16 = r.rows.find(x => x.d === 16);
ok(r16.ok, '16 مم هو الأصل: من غير تحذير');
const r25 = r.rows.find(x => x.d === 25);
near(r25.spacing, 490.87 * 1000 / 1005.31, 1e-4, '25 مم: مسافة أكبر');
ok(r25.issues.indexOf('wide') > -1, '25 مم: تحذير تجاوز الحد الأقصى 250 مم');

/* --- المسافة العملية (أقرب ٥ مم لتحت) لازم متقللش الحديد --- */
const rp12 = RS.analyse({ d: 16, spacing: 200, agg: 20, maxSpacing: 250 }).rows.find(x => x.d === 12);
is(rp12.pract, 110, 'المسافة العملية 12 مم = 110 مم');
ok(rp12.diffPract >= -1e-9, 'المسافة العملية مش بتقلل الحديد', rp12.diffPract);
near(rp12.areaPract, 1028.2, 1e-3, 'مساحة الحديد العملية 1028 مم²/م');

/* --- استبدال بعدد الأسياخ مش بالمسافة: نفس المساحة --- */
near(RS.asPerMeter(18, 1000 / (5)), 5 * RS.area(18), 1e-9, '5 أسياخ 18 = 5×المساحة');

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
