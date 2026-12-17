/* اختبار فحص ATS — node _build/test_cv.js */
const ATS = require('/tmp/bh/assets/cv-ats.js');
let pass = 0, fail = 0;
function ok(c, l, x) { if (c) pass++; else { fail++; console.log('FAIL', l, x === undefined ? '' : x); } }
function has(res, id, level) { return res.items.some(i => i.id === id && (!level || i.level === level)); }

const empty = { lang: 'ar', personal: {}, summary: '', experience: [], education: [], skills: [] };
const r0 = ATS.check(empty);
ok(has(r0, 'contact', 'bad'), 'سيرة فاضية: بيانات الاتصال ناقصة = خطأ');
ok(has(r0, 'sections', 'warn'), 'سيرة فاضية: أقسام ناقصة');
ok(has(r0, 'layout', 'good'), 'التخطيط عمود واحد دايماً');
ok(r0.score < 60, 'السيرة الفاضية سكورها واطي', r0.score);
ok(r0.items.every(i => i.why && i.why.length > 20), 'كل ملاحظة معاها سبب');

const full = {
  lang: 'ar',
  personal: { name: 'محمود صابر', title: 'مهندس مدني', email: 'm@example.com', phone: '01000000000', city: 'القاهرة', linkedin: 'linkedin.com/in/x' },
  summary: 'مهندس مدني بخبرة 12 سنة في إدارة أعمال المكتب الفني والتقديرات والتعاقدات وإدارة المشاريع السكنية والتجارية، أشرفت على مشاريع بمساحات تجاوزت 60 ألف متر مربع، وأدير فريق من 8 مهندسين وفنيين، وأعمل على تحسين دقة الحصر وتقليل الهالك بنسب ملموسة سنوياً.',
  experience: [{ role: 'مدير مكتب فني', company: 'شركة المقاولات', city: 'القاهرة', from: '2019-03', to: 'present',
                 bullets: 'أدرت حصر كميات 12 مشروعاً بقيمة 250 مليون جنيه\nقللت الهالك 8% بمراجعة تفريد الحديد' }],
  education: [{ degree: 'بكالوريوس هندسة مدنية', school: 'جامعة القاهرة', city: 'القاهرة', from: '2004-09', to: '2009-06' }],
  skills: ['AutoCAD', 'Revit', 'Excel', 'حصر الكميات', 'إدارة المشاريع', 'Primavera', 'Excel VBA', 'العقود'],
  certs: [{ name: 'PMP', issuer: 'PMI', year: '2022' }],
  languages: [{ name: 'العربية', level: 'اللغة الأم' }, { name: 'الإنجليزية', level: 'متقدم' }],
  courses: [{ name: 'إدارة المشاريع', provider: 'أكاديمية', year: '2021' }],
  projects: [{ name: 'مجمع سكني', desc: 'إدارة تنفيذ 40 عمارة', link: '' }]
};
const r1 = ATS.check(full);
ok(!r1.items.some(i => i.level === 'bad'), 'السيرة الكاملة: مفيش أخطاء', JSON.stringify(r1.items.filter(i => i.level === 'bad')));
ok(has(r1, 'contact', 'good'), 'السيرة الكاملة: بيانات الاتصال تمام');
ok(has(r1, 'sections', 'good'), 'السيرة الكاملة: الأقسام تمام');
ok(has(r1, 'dates', 'good'), 'السيرة الكاملة: التواريخ موحدة');
ok(has(r1, 'skills', 'good'), 'السيرة الكاملة: المهارات كافية');
ok(has(r1, 'numbers', 'good'), 'السيرة الكاملة: فيها أرقام');
ok(r1.score >= 90, 'السيرة الكاملة سكورها عالي', r1.score);

/* تواريخ مختلطة */
const mixed = JSON.parse(JSON.stringify(full));
mixed.experience[0].from = 'مارس 2019';
const r2 = ATS.check(mixed);
ok(has(r2, 'dates', 'warn'), 'تاريخ بصيغة مختلفة بينبّه');
ok(r2.items.find(i => i.id === 'dates').why.includes('YYYY'), 'سبب التواريخ بيشرح الصيغة المطلوبة');

/* سيرة طويلة */
const long = JSON.parse(JSON.stringify(full));
long.experience = Array.from({ length: 18 }, (_, i) => ({ role: 'مهندس ' + i, company: 'شركة ' + i,
  from: '2010-01', to: '2019-01', bullets: Array(60).fill('كلمة').join(' ') + ' 100' }));
const r3 = ATS.check(long);
ok(has(r3, 'length', 'warn'), 'السيرة الطويلة بينبّه على الطول');

/* مهارات مكررة وقليلة */
const dup = JSON.parse(JSON.stringify(full));
dup.skills = ['Excel', 'excel', 'AutoCAD'];
const r4 = ATS.check(dup);
ok(has(r4, 'skills', 'warn'), 'مهارات قليلة بينبّه');
ok(has(r4, 'dupes', 'warn'), 'المهارات المكررة بينبّه');

/* بريد غلط */
const bad = JSON.parse(JSON.stringify(full));
bad.personal.email = 'mahmoud-at-gmail';
ok(has(ATS.check(bad), 'email', 'warn'), 'البريد الغلط بينبّه');

/* الإنجليزية */
const en = JSON.parse(JSON.stringify(full)); en.lang = 'en'; en.personal.email = '';
const r5 = ATS.check(en);
ok(r5.items.find(i => i.id === 'contact').title.includes('Missing'), 'الرسائل بتتحول للإنجليزي');

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
