#!/usr/bin/env python3
"""HTML for the rebar-substitution tool + article (chrome from build_theme)."""
import html
import json
import re
import sys

sys.path.insert(0, '/tmp/bh/_build')
import build_theme as bt

TOOL_URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/tools/rebar-substitution/'
ART_URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/articles/rebar-substitution-rules/'
SITE = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'
ART_SLUG = 'rebar-substitution-rules'
ART_CAT = 'الشوب دروينج والتفصيل الإنشائي'

CSS = """
/* ------------------------------------------- استبدال حديد التسليح */
.rb-box{background:var(--cm-white);border:1px solid var(--cm-line);border-radius:var(--cm-radius);
  padding:14px;box-shadow:var(--cm-shadow);margin:0 0 18px}
.rb-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.rb-grid label{display:block;font-size:.76rem;font-weight:700;color:var(--muted);margin-bottom:4px}
.rb-grid select,.rb-grid input{width:100%;padding:9px 10px;border:1px solid var(--cm-line);
  border-radius:8px;background:var(--cm-white);color:var(--cm-ink);font:inherit;font-size:.9rem}
.rb-sum{margin:12px 0 0;background:var(--cm-soft);border:1px solid var(--cm-line);border-radius:10px;
  padding:10px 12px;font-size:.84rem;display:flex;gap:14px;flex-wrap:wrap;align-items:center}
.rb-sum b{color:var(--cm-blue);direction:ltr;unicode-bidi:plaintext}
.rb-copy{margin-inline-start:auto;border:1px solid var(--cm-blue);background:var(--cm-blue);color:#fff;
  border-radius:999px;padding:6px 14px;font:inherit;font-size:.78rem;font-weight:700;cursor:pointer}
.rb-tbl{width:100%;border-collapse:collapse;font-size:.84rem;margin:12px 0 0;background:var(--cm-white)}
.rb-tbl th,.rb-tbl td{border-bottom:1px solid var(--cm-line);padding:7px 8px;text-align:right}
.rb-tbl thead th{background:var(--cm-soft);font-size:.76rem;color:var(--muted)}
.rb-tbl td.num{direction:ltr;unicode-bidi:plaintext;font-variant-numeric:tabular-nums}
.rb-tbl tr[data-state="good"] td:first-child{border-inline-start:4px solid #1f9d55}
.rb-tbl tr[data-state="ok"] td:first-child{border-inline-start:4px solid #255ff4}
.rb-tbl tr[data-state="warn"] td:first-child{border-inline-start:4px solid #e0a100}
.rb-tbl tr[data-state="bad"] td:first-child{border-inline-start:4px solid #d64545}
.rb-tbl .tag{font-size:.7rem;border-radius:999px;padding:2px 8px;white-space:nowrap}
.rb-tbl .tag.good{background:#e3f6ea;color:#146c3a}
.rb-tbl .tag.ok{background:#e6eeff;color:#1b3fa8}
.rb-tbl .tag.warn{background:#fdf1d3;color:#8a5a00}
.rb-tbl .tag.bad{background:#fbe3e3;color:#9c1f1f}
.rb-note{font-size:.78rem;color:var(--muted);margin:10px 0 0}
.rb-grid label.rb-chk{display:flex;align-items:center;gap:6px;margin:0;line-height:1.5}
.rb-grid label.rb-chk input{width:18px;height:18px;padding:0;flex:0 0 auto;accent-color:var(--cm-blue)}
@media (max-width:700px){ .rb-grid{grid-template-columns:1fr 1fr} }
@media (max-width:430px){ .rb-grid{grid-template-columns:1fr} }
"""

TOOL_JS = r"""
document.addEventListener('DOMContentLoaded', function () {
  var box = document.querySelector('.rb-box');
  if (!box) return;
  var dEl = document.getElementById('rb-d'), sEl = document.getElementById('rb-s');
  var aggEl = document.getElementById('rb-agg'), maxEl = document.getElementById('rb-max');
  var bEl = document.getElementById('rb-bundle');
  var nEl = document.getElementById('rb-n'), arrEl = document.getElementById('rb-arr'), ribEl = document.getElementById('rb-rib');
  var nWrap = document.getElementById('rb-nwrap'), arrWrap = document.getElementById('rb-arrwrap'), ribWrap = document.getElementById('rb-ribwrap');
  var sum = document.getElementById('rb-sum'), warn = document.getElementById('rb-warn');
  var tbody = document.querySelector('#rb-tbl tbody');
  var ISSUE = { tight: 'تزاحم: الصافي أقل من الحد الأدنى', wide: 'المسافة أكبر من الحد الأقصى',
                overlap: 'المسافة أصغر من عرض الحزمة', area: 'فرق مساحة',
                dia28: 'قطر أكبر من ٢٨ مم في حزمة' };
  var NA_MAX = 'اكتب أقصى مسافة مسموحة في العنصر فوق. الحاسبة مش بتفترض رقم من عندها، فلحد ما تكتبه مفيش حكم على أي بديل.';
  var NA_N = 'عدد الأسياخ في الحزمة لازم ٢ أو ٣: الكود بيدي القطر المكافئ للحزمة المكونة من سيخين أو ثلاثة بس (بند 4-2-5-1-2-5)، فعدد أكبر من كده مش محسوب هنا.';
  var NA_RIB = 'بند 7-3-3-4-أ بيسمح بتجميع الأسياخ في حزم للأسياخ ذات النتوءات فقط. علّم الخانة فوق لو الحديد المستخدم مشرشر، وإلا مفيش حكم على الحزمة.';
  function label(d, n) { return n > 1 ? ('Ø' + d + ' ×' + n) : ('Ø' + d); }
  function run() {
    var bundled = bEl.value === '1';
    nWrap.style.display = bundled ? '' : 'none';
    arrWrap.style.display = (bundled && nEl.value === '3') ? '' : 'none';
    ribWrap.style.display = bundled ? '' : 'none';
    var res = RS.analyse({ d: dEl.value, spacing: sEl.value, agg: aggEl.value,
                           maxSpacing: maxEl.value, bundled: bundled,
                           n: nEl.value, arr: arrEl.value, ribbed: ribEl.checked });
    var notes = [];
    if (res.bundled) {
      if (!res.nOk) notes.push(NA_N);
      if (!res.ribbed) notes.push(NA_RIB);
    }
    if (!res.hasMax) notes.push(NA_MAX);
    if (notes.length) { warn.textContent = notes.join(' '); warn.hidden = false; }
    else { warn.hidden = true; warn.textContent = ''; }
    if (!isFinite(res.as) || res.as <= 0) { tbody.innerHTML = ''; sum.textContent = '—';
      box.removeAttribute('data-as'); box.setAttribute('data-judged', '0');
      box.setAttribute('data-note', notes.join(' ')); return; }
    var sumTxt = 'مساحة الحديد المطلوبة <b>' + RS.fmt(res.as, 1) + '</b> مم²/م · ';
    if (res.bundled) {
      sumTxt += 'حزمة ' + label(res.d, res.n) + ' كل ' + RS.fmt(res.spacing, 0) +
                ' مم بين مراكز الحزم · القطر المكافئ φe = <b>' + RS.fmt(res.phiEOrig, 1) +
                '</b> مم · الصافي الحالي <b>' + RS.fmt(res.clearOrig, 1) + '</b> مم (الحد الأدنى a = ' +
                RS.fmt(res.minClearOrig, 1) + ' مم)';
    } else {
      sumTxt += 'الصافي الحالي <b>' + RS.fmt(res.clearOrig, 1) + '</b> مم (الحد الأدنى ' +
        RS.fmt(res.minClearOrig, 1) + ' مم) · القطر الأصلي ' + res.d + ' مم كل ' +
        RS.fmt(res.spacing, 0) + ' مم';
    }
    sum.innerHTML = sumTxt;
    var rows = res.rows.map(function (r) {
      var state = 'ok', tag = 'مكافئ';
      if (!r.judged) { state = 'na'; tag = res.hasMax ? 'مش محسوب' : 'محتاج أقصى مسافة'; }
      else if (!r.ok) { state = (r.issues.indexOf('tight') > -1 || r.issues.indexOf('overlap') > -1 ||
                                 r.issues.indexOf('dia28') > -1) ? 'bad' : 'warn';
                        tag = ISSUE[r.issues[0]] || 'تحذير'; }
      else if (Math.abs(r.diffPract) <= 1) { state = 'good'; tag = 'فرق أقل من ١٪'; }
      return '<tr data-state="' + state + '"><td>' + label(r.d, res.n) + '</td>' +
        '<td class="num">' + RS.fmt(r.spacing, 1) + '</td>' +
        '<td class="num">' + RS.fmt(r.pract, 0) + ' مم</td>' +
        '<td class="num">' + RS.fmt(r.practCm, 2) + ' سم</td>' +
        '<td class="num">' + RS.fmt(r.areaPract, 0) + '</td>' +
        '<td class="num">' + (r.diffPract >= 0 ? '+' : '') + RS.fmt(r.diffPract, 1) + '%</td>' +
        '<td class="num">' + RS.fmt(r.clear, 0) + '</td>' +
        '<td><span class="tag ' + state + '">' + tag + '</span></td></tr>';
    }).join('');
    tbody.innerHTML = rows;
    box.setAttribute('data-as', res.as);
    box.setAttribute('data-judged', res.judged ? '1' : '0');
    box.setAttribute('data-note', notes.join(' '));
  }
  [dEl, sEl, aggEl, maxEl, bEl, nEl, arrEl, ribEl].forEach(function (el) {
    el.addEventListener('input', run); el.addEventListener('change', run);
  });
  var cp = document.getElementById('rb-copy');
  if (cp) cp.addEventListener('click', function () {
    var lines = [];
    if (box.getAttribute('data-judged') !== '1') {
      var n = box.getAttribute('data-note');
      if (n) lines.push('تنبيه: ' + n);
    }
    var bn = bEl.value === '1';
    lines.push('استبدال حديد: ' + (bn ? ('حزمة ' + nEl.value + '×' + dEl.value) : dEl.value) +
               ' مم كل ' + sEl.value + ' مم' + (bn ? ' بين مراكز الحزم' : ''));
    lines.push('مساحة الحديد = ' + RS.fmt(box.getAttribute('data-as'), 1) + ' مم²/م');
    [].slice.call(tbody.querySelectorAll('tr')).forEach(function (tr) {
      var c = tr.querySelectorAll('td');
      lines.push(c[0].textContent + ' كل ' + c[3].textContent + ' (' + c[5].textContent + ') — ' + c[7].textContent);
    });
    var txt = lines.join('\n');
    var done = function () { var o = cp.textContent; cp.textContent = 'اتنسخ ✓';
                             setTimeout(function () { cp.textContent = o; }, 1400); };
    var fb = function () { var ta = document.createElement('textarea'); ta.value = txt;
      ta.style.position = 'fixed'; ta.style.top = '-1000px'; document.body.appendChild(ta);
      ta.select(); try { document.execCommand('copy'); done(); } catch (e) {}
      document.body.removeChild(ta); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(done, fb);
    else fb();
  });
  run();
});
"""


def head(kind, title, desc, url, extra_ld):
    ref = bt.read('tools/slab-chair-height-calculator/index.html')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', ref).group(0)
    counter = re.search(r'<script defer src="https://cdn\.counter\.dev/script\.js"[^>]*></script>', ref).group(0)
    gtag = re.search(r'<!-- Google Analytics 4 -->.*?</script>', ref, re.S).group(0)
    icons = '\n  '.join(x.strip() for x in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', ref))
    lds = '\n  '.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False)
                      for x in extra_ld)
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {csp}
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{'article' if kind == 'article' else 'website'}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}assets/og/articles-{ART_SLUG}.png">
  <meta property="og:locale" content="ar_EG">
  <meta property="og:site_name" content="المكتب الفني بالعربي">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../assets/style.css">
  <link rel="stylesheet" href="../../assets/theme.css">
  {icons}
  {lds}
  {counter}
  {gtag}
</head>
'''


def tool_page(meta):
    title = 'حاسبة استبدال حديد التسليح | المكتب الفني بالعربي'
    desc = ('احسب المسافة المكافئة لأي قطر حديد بديل بنفس مساحة الحديد لكل متر، مع فحص '
            'الحد الأدنى للمسافة الصافية بين الأسياخ والحد الأقصى المسموح.')
    opts_d = ''.join('<option value="%d"%s>Ø%d مم</option>' % (d, ' selected' if d == 16 else '', d)
                     for d in [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32])
    ld = [{'@context': 'https://schema.org', '@type': 'WebApplication',
           'name': 'حاسبة استبدال حديد التسليح', 'url': TOOL_URL, 'inLanguage': 'ar',
           'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any',
           'isAccessibleForFree': True, 'description': desc,
           'publisher': {'@type': 'Organization', 'name': 'المكتب الفني بالعربي', 'url': SITE}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': 'الحاسبات', 'item': SITE + 'tools/'},
              {'@type': 'ListItem', 'position': 3, 'name': 'حاسبة استبدال حديد التسليح', 'item': TOOL_URL}]}]
    body = f'''{bt.chrome('../../', 'tools', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../tools/">الحاسبات والأدوات</a> <span>/</span> <span>استبدال حديد التسليح</span></nav>
<header class="art-header">
  <span class="art-keyword">أدوات</span>
  <h1>حاسبة استبدال حديد التسليح</h1>
  <p class="art-intro">القطر اللي في اللوحة مش موجود في السوق؟ اكتب القطر الأصلي والمسافة بين الأسياخ، وشوف لكل قطر متاح المسافة اللي بتدي نفس مساحة الحديد لكل متر — مع فحص التباعد الصافي والحد الأقصى قبل ما تقرر.</p>
</header>
<section class="rb-box" aria-label="حاسبة الاستبدال">
  <div class="rb-grid">
    <div><label for="rb-d">القطر الأصلي (مم)</label><select id="rb-d">{opts_d}</select></div>
    <div><label for="rb-s">المسافة بين الأسياخ (مم)</label><input id="rb-s" type="text" inputmode="decimal" value="200"></div>
    <div><label for="rb-agg">أكبر مقاس ركام (مم)</label>
      <select id="rb-agg"><option value="10">10</option><option value="20" selected>20</option><option value="25">25</option></select></div>
    <div><label for="rb-max">أقصى مسافة مسموحة في العنصر (مم) — مطلوب</label><input id="rb-max" type="text" inputmode="decimal" placeholder="اكتب رقمك من الكود/التصميم" value="" aria-describedby="rb-maxhint"></div>
    <div><label for="rb-bundle">نوع التسليح</label>
      <select id="rb-bundle"><option value="0" selected>أسياخ مفردة</option><option value="1">أسياخ مجمعة (حزمة)</option></select></div>
    <div id="rb-nwrap" style="display:none"><label for="rb-n">عدد الأسياخ في الحزمة</label>
      <select id="rb-n"><option value="2" selected>٢ سيخ</option><option value="3">٣ أسياخ</option></select></div>
    <div id="rb-arrwrap" style="display:none"><label for="rb-arr">ترتيب الحزمة</label>
      <select id="rb-arr"><option value="row" selected>صف واحد (جنب بعضه)</option><option value="tri">مثلث (٢ تحت و١ فوق)</option></select></div>
    <div id="rb-ribwrap" style="display:none"><label class="rb-chk" for="rb-rib"><input id="rb-rib" type="checkbox"> الحديد ذو نتوءات فقط (بند 7-3-3-4-أ)</label></div>
  </div>
  <p class="rb-hint" id="rb-maxhint">أقصى مسافة مسموحة بتتحدد حسب نوع العنصر وحدود الكود والتصميم، فمفيش رقم افتراضي جاهز ، اكتب الرقم اللي انت متأكد منه.</p>
  <p class="rb-warn" id="rb-warn" hidden></p>
  <p class="rb-sum" id="rb-sum">—</p>
  <div class="cm-tablewrap"><table class="rb-tbl" id="rb-tbl">
    <thead><tr><th>القطر البديل</th><th>المكافئة (مم)</th><th>العملية (مم)</th><th>بالسنتيمتر</th><th>الحديد (مم²/م)</th><th>الفرق</th><th>الصافي (مم)</th><th>الحالة</th></tr></thead>
    <tbody></tbody>
  </table></div>
  <p class="rb-note"><b>أسياخ مفردة (بند 7-3-3-1، شكل 7-2-أ):</b> المسافة الصافية لا تقل عن الأكبر من قطر السيخ الأكبر φmax و١.٥ × المقاس الاعتباري الأكبر للركام. بركام ٢٠ مم الحد الأدنى ٣٠ مم.</p>
  <p class="rb-note"><b>أسياخ مجمعة في حزمة (شكل 7-2-ب):</b> القطر المكافئ للحزمة من بند 4-2-5-1-2-5 هو φe = 1.40φ لسيخين و1.70φ لثلاثة أسياخ، والمسافة الصافية بين حزمتين متجاورتين لا تقل عن الأكبر من φe و١.٥ × الركام و(الركام + ١٥ مم) — بركام ٢٠ مم يعني ٣٥ مم. الحاسبة بتقيس الصافي = المسافة بين مراكز الحزم − عرض الحزمة (٢×φ لسيخين، و٣×φ لثلاثة في صف واحد، و٢×φ لثلاثة في مثلث)، وبتطبّق شروط بند 7-3-3-4: حديد ذو نتوءات فقط، وأكبر سيخ في الحزمة ≤ ٢٨ مم. اللي مش محسوب: الغطاء الخرساني للحزمة، وحالة النشر (بند 7-3-3-3) اللي بتستخدم φe برضه، وحزم من أكثر من ٣ أسياخ — راجعها انت.</p>
  <p><button type="button" class="rb-copy" id="rb-copy">نسخ النتيجة</button></p>
</section>
<section class="art-section">
  <h2>القاعدة اللي الحاسبة ماشية عليها</h2>
  <p>الاستبدال الصح بيحافظ على <b>مساحة الحديد لكل متر طول</b>، مش على عدد الأسياخ ولا على قطرها. مساحة المقطع لسيخ واحد = (π/4) × القطر²، ومساحة الحديد لكل متر = مساحة السيخ × ١٠٠٠ ÷ المسافة بين الأسياخ.</p>
  <p>فلو عندك ١٦ مم كل ٢٠ سم، فمساحة الحديد = ٢٠١ × ١٠٠٠ ÷ ٢٠٠ ≈ <b>١٠٠٥ مم²/م</b>. ولو عايز تستبدله بـ١٢ مم، المسافة = ١١٣.١ × ١٠٠٠ ÷ ١٠٠٥ ≈ <b>١١٢.٥ مم</b>، يعني ١١.٢٥ سم — وده اللي الحاسبة بتطلعه بالظبط.</p>
</section>
<section class="art-section">
  <h2>جدول مرجعي لأشهر الحالات</h2>
  <div class="cm-tablewrap"><table class="rb-tbl">
    <thead><tr><th>الأصل</th><th>الحديد (مم²/م)</th><th>بديل ١٠ مم</th><th>بديل ١٢ مم</th><th>بديل ١٤ مم</th><th>بديل ١٦ مم</th></tr></thead>
    <tbody>
      <tr><td>Ø12 كل ١٥ سم</td><td class="num">754</td><td class="num">10.4 سم</td><td class="num">15 سم</td><td class="num">20.4 سم</td><td class="num">26.7 سم</td></tr>
      <tr><td>Ø14 كل ٢٠ سم</td><td class="num">770</td><td class="num">10.2 سم</td><td class="num">14.7 سم</td><td class="num">20 سم</td><td class="num">26.1 سم</td></tr>
      <tr><td>Ø16 كل ٢٠ سم</td><td class="num">1005</td><td class="num">7.9 سم</td><td class="num">11.3 سم</td><td class="num">15.3 سم</td><td class="num">20 سم</td></tr>
      <tr><td>Ø18 كل ٢٠ سم</td><td class="num">1272</td><td class="num">6.2 سم</td><td class="num">8.9 سم</td><td class="num">12.1 سم</td><td class="num">15.8 سم</td></tr>
      <tr><td>Ø20 كل ٢٥ سم</td><td class="num">1257</td><td class="num">6.3 سم</td><td class="num">9 سم</td><td class="num">12.2 سم</td><td class="num">16 سم</td></tr>
    </tbody>
  </table></div>
  <p class="rb-note">الأرقام دي محسوبة بنفس معادلة الحاسبة. أي خانة بتبقى أصغر من الحد الأدنى للتباعد الصافي بتبقى غير قابلة للتنفيذ عمليًا، والحاسبة بتحذّر منها.</p>
</section>
<section class="art-section">
  <h2>اقرأ قبل ما تستبدل</h2>
  <ul>
    <li>الاستبدال بيتحسب بمساحة الحديد، بس القرار مش رياضي بحت: لازم الأقطار البديلة تعدّي التباعد الصافي وعدد الأسياخ في العرض وطول التثبيت.</li>
    <li>تصغير القطر مع تكرار الأسياخ بيقلل التباعد الصافي — ساعات لدرجة الاستحالة في العناصر المزدحمة.</li>
    <li>تكبير القطر مع تقليل العدد بيقلل مساحة التلاصق الكلية، فممكن يزيد طول التثبيت المطلوب.</li>
    <li>أي استبدال لازم يعدّي على المصمم أو الاستشاري، وأرقام البنود في الكود تتأكد من نسخة الكود السارية.</li>
  </ul>
  <p>التفاصيل الكاملة والاشتراطات والأمثلة المحلولة في مقال: <a href="../../articles/{ART_SLUG}/">استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة</a>.</p>
</section>
<aside class="related"><h2>كمّل من هنا</h2><ul>
  <li>مقال: <a href="../../articles/{ART_SLUG}/">استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة</a></li>
  <li>أداة: <a href="../../tools/unit-converter/">تحويل الوحدات</a></li>
  <li>مقال: <a href="../../articles/rebar-detailing-rules/">قواعد تفصيل حديد التسليح</a></li>
  <li>مقال: <a href="../../articles/reading-rebar-drawings/">قراءة لوحات التسليح</a></li>
</ul></aside>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/rebar-sub.js?v=2351" defer></script>
<script src="../../assets/theme.js" defer></script>
<script defer>{TOOL_JS}</script>
</body></html>'''
    return head('tool', title, desc, TOOL_URL, ld) + body


def article_page(meta):
    title = 'استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة | المكتب الفني بالعربي'
    desc = ('قاعدة تساوي مساحة الحديد عند استبدال قطر بقطر، اشتراطات التباعد الصافي، '
            'أثر تغيير القطر على التماسك وطول التثبيت، وثلاثة أمثلة محلولة بالأرقام.')
    ld = [{'@context': 'https://schema.org', '@type': 'Article',
           'headline': 'استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة',
           'description': desc, 'datePublished': '2026-12-18', 'dateModified': '2026-12-18',
           'inLanguage': 'ar', 'author': {'@type': 'Person', 'name': 'م. محمود صابر'},
           'publisher': {'@type': 'Organization', 'name': 'المكتب الفني بالعربي', 'url': SITE},
           'mainEntityOfPage': ART_URL},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': 'المقالات', 'item': SITE + 'articles/'},
              {'@type': 'ListItem', 'position': 3, 'name': 'استبدال حديد التسليح', 'item': ART_URL}]}]
    faq = [
        ('ينفع أستبدل ١٦ مم بـ١٢ مم بنفس المسافة؟',
         'لأ. نفس المسافة بقطر أصغر معناها حديد أقل. لو غيّرت ١٦ مم كل ٢٠ سم إلى ١٢ مم بنفس ٢٠ سم، '
         'مساحة الحديد تنزل من ١٠٠٥ إلى ٥٦٥ مم²/م، يعني أقل من نص التصميم. الصح ١٢ مم كل ١١.٢٥ سم.'),
        ('إيه أول حاجة توقف الاستبدال؟',
         'التباعد الصافي. لو المسافة المكافئة صغيرة لدرجة إن الصافي بين الأسياخ أقل من الأكبر من '
         '(قطر السيخ الأكبر، و١.٥ × المقاس الاعتباري الأكبر للركام) حسب بند 7-3-3-1 من ECP 203/2025، '
         'الاستبدال ده مش قابل للتنفيذ حتى لو المساحة متساوية.'),
        ('ينفع أجمع الأسياخ في حزمة بدل ما أغيّر القطر؟',
         'ينفع بشروط بند 7-3-3-4: حديد ذو نتوءات فقط، وأكبر سيخ في الحزمة ٢٨ مم، والفرق بين أقطار '
         'الحزمة ما يزيدش عن ٤ مم. والقطر المكافئ للحزمة من بند 4-2-5-1-2-5 هو 1.40φ لسيخين و1.70φ '
         'لثلاثة، والمسافة الصافية بين حزمتين بتتحسب على φe مش على قطر السيخ — بركام ٢٠ مم الحد الأدنى ٣٥ مم.'),
        ('استبدال ١٦ مم بـ٢٠ مم أقل عدد أسياخ — إيه اللي يتغير؟',
         'مساحة الحديد تفضل زي ما هي، بس مساحة التلاصق الكلية بتقل (عدد أقل × محيط أكبر مش بيكافئ)، '
         'فطول التثبيت المطلوب بيزيد، والتباعد بيزيد برضه — فلازم تراجع أقصى مسافة مسموحة في العنصر.'),
    ]
    faq_html = ''.join('<details class="uc-faq"><summary>%s</summary><p>%s</p></details>'
                       % (html.escape(q), html.escape(a)) for q, a in faq)
    body = f'''{bt.chrome('../../', 'articles', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../articles/">المقالات</a> <span>/</span> <span>استبدال حديد التسليح</span></nav>
<header class="art-header">
  <span class="art-keyword">{ART_CAT}</span>
  <h1>استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة</h1>
  <p class="art-intro">القطر اللي في اللوحة مش دايماً اللي في السوق. الاستبدال مسموح، لكن بشرط واحد أساسي: نفس مساحة الحديد لكل متر — وبعد كده اشتراطات تباعد وتثبيت هي اللي بتحكم القرار.</p>
  <p class="art-meta">بقلم م. محمود صابر · وقت القراءة: 7 دقائق تقريبًا · بتاريخ <span style="white-space:nowrap">2026-12-18</span></p>
</header>
<section class="art-section">
  <h2>القاعدة: مساحة الحديد مش عدد الأسياخ</h2>
  <p>أساس الحساب هو مساحة مقطع الحديد في المتر الطولي: مساحة سيخ واحد = (π/4) × القطر². ومساحة الحديد لكل متر = مساحة السيخ × ١٠٠ ÷ المسافة بالسنتيمتر، أو مساحة السيخ × ١٠٠٠ ÷ المسافة بالمليمتر. الـ١٠٠ والـ١٠٠٠ دول معاملات تحويل الطول للمتر (١٠٠ سم في المتر، ١٠٠٠ مم في المتر)، بيتقسّم عليها الطول، مش بيتضرب فيها.</p>
  <p>والمساحة لوحدها مش كفاية للحكم على الاستبدال: لازم كمان التباعد الصافي بين الأسياخ يعدّي الحد الأدنى، والمسافة متتجاوزش الحد الأقصى المسموح في العنصر، والعنصر مش في منطقة حرجة محتاجة موافقة خاصة. اللي بعد كده بيفصّل كل فحص لوحده.</p>
  <p>مثال: ٦ أسياخ ١٦ مم في كمرة معناها ٦ × ٢٠١ = ١٢٠٦ مم². البديل بنفس المساحة: ٤ × ٢٠ مم = ١٢٥٧ مم² (زيادة ٤٪)، أو ٥ × ١٨ مم = ١٢٧٢ مم²، أو ٨ × ١٤ مم = ١٢٣٢ مم². كلهم بيعدّوا على الورق، والقرار بينهم بيرجع للتباعد وطول التثبيت وسهولة التنفيذ.</p>
</section>
<section class="art-section">
  <h2>متى يجوز الاستبدال ومتى ممنوع</h2>
  <p>يجوز لو الأقطار البديلة متوفرة، والمساحة متساوية أو أكبر في حدود مقبولة، والتباعد الصافي بيعدّي الحد الأدنى، والعنصر مش في منطقة حرجة محتاجة موافقة خاصة (وصلات الزلازل، الأعمدة القصيرة، الكوابيل، مناطق تكثيف القص).</p>
  <p>ممنوع أو محتاج موافقة صريحة لو: الاستبدال بيغيّر سلوك العنصر (زي استبدال حديد سفلي بعلوي)، أو العنصر شغال بقص عالي، أو التباعد الصافي مش متحقق، أو الطول المثبت مش متوفر، أو اللوحة بتذكر قطر بعينه لأسباب تنفيذية (زي الأعمدة الرفيعة أو الفواتير). القرار النهائي للمصمم، والتنفيذ بيشتغل بورقة استبدال موقّعة.</p>
</section>
<section class="art-section">
  <h2>اشتراطات التباعد الصافي</h2>
  <p>الكود المصري ECP 203/2025 (الطبعة السادسة) بيعالج المسافات في الباب السابع «التفاصيل الإنشائية»: البند <b>7-3-3</b> «الحد الأدنى والحد الأقصى للمسافات بين الأسياخ»، والبند الفرعي <b>7-3-3-1</b> «الحد الأدنى للمسافات بين الأسياخ». الشرط الأساسي إن المسافات — للأسياخ المفردة أو المجمعة — تكون كافية لصب ودمك الخرسانة وتماسك التسليح، والقيم بترجع لشكل 7-2(أ) و7-2(ب) في الكود.</p>
  <p><b>الأسياخ المفردة (شكل 7-2-أ):</b> المسافة الصافية b لا تقل عن الأكبر من قطر السيخ الأكبر φmax و١.٥ × المقاس الاعتباري الأكبر للركام. يعني بركام ٢٠ مم الحد الأدنى ٣٠ مم، وبركام ٢٥ مم بيبقى ٣٧.٥ مم.</p>
  <p><b>الأسياخ المجمعة (شكل 7-2-ب):</b> المسافة الصافية a بين حزمتين متجاورتين لا تقل عن الأكبر من: القطر المكافئ للحزمة φe طبقًا لبند 4-2-5-1-2-5، و١.٥ × المقاس الاعتباري الأكبر للركام، و(المقاس الاعتباري الأكبر للركام + ١٥ مم). بركام ٢٠ مم يعني ٣٥ مم. وتعريف b في نفس البند = الأكبر من φmax وφe و١.٥ × الركام، وهو أصغر من a دايمًا، فالحكم على a.</p>
  <p><b>القطر المكافئ للحزمة</b> الكود بيديه في بند 4-2-5-1-2-5 نفسه: φe = 1.40φ لحزمة مكوّنة من سيخين، و1.70φ لحزمة من ثلاثة أسياخ متساوية القطر. مش الجذر التربيعي لعدد الأسياخ مضروب في القطر زي ما بيتقال في مراجع تانية. والكود بيستخدم φe في الحد الأدنى للغطاء الخرساني للحزمة، وفي المسافة الصافية بين الحزم المتجاورة، وفي استيفاء حالة النشر.</p>
  <p>وشروط بند 7-3-3-4 لتجميع الأسياخ: حديد ذو نتوءات فقط، وأكبر سيخ في الحزمة ما يزيدش عن ٢٨ مم، والفرق بين أكبر وأصغر قطر في الحزمة ما يزيدش عن ٤ مم، مع ربط الأسياخ على تلاصقها أثناء التركيب والصبة. والغطاء الخرساني c بيرجع لقيم جدول (4-3-1) والبند (4-3-2-3-2) في الكود، وبيتقاس على ترتيب الأسياخ الفعلي في القطاع زي ما بند 4-2-5-1-2-5 بيقول.</p>
  <p><b>والحاسبة بقت بتحسب وضع الحزمة:</b> بتاخد منك عدد الأسياخ في الحزمة (٢ أو ٣) وترتيبها، وبتحسب φe، والمسافة الصافية = المسافة بين مراكز الحزم − عرض الحزمة، وبتطبّق شرط الـ٢٨ مم وشرط الحديد المشرشر. اللي مش محسوب فيها: الغطاء الخرساني للحزمة، وحالة النشر (بند 7-3-3-3) اللي بتستخدم φe برضه، وحزم من أكثر من ٣ أسياخ لأن الكود ما بيديش φe ليها.</p>
  <p>مثال: ١٦ مم كل ٢٠ سم = ١٠٠٥ مم²/م. لو اتنفذت كحزمة من ٢×١٢ مم كل ٢٢٥ مم بين المراكز: المساحة = ٢ × ١١٣.١ × ١٠٠٠ ÷ ٢٢٥ = ١٠٠٥ مم²/م، وφe = 1.40 × ١٢ = ١٦.٨ مم، وعرض الحزمة ٢٤ مم، فالصافي = ٢٢٥ − ٢٤ = ٢٠١ مم — أكبر من الحد الأدنى ٣٥ مم بكتير. التباعد مش هو المشكلة هنا؛ المشكلة في التماسك والغطاء وفي ازدحام الحزمة في سمك البلاطة.</p>
  <p>خد بالك من فرق مهم: قيم ٢٥ مم و١.٣٣ × المقاس مش من ECP — دي من ACI. لو لقيت جدول بيقول كده وبيتنسب للكود المصري، فهو نقل غير دقيق.</p>
  <p><b>الحد الأقصى:</b> بند 7-3-3-2 مش بيحدد رقم واحد، بيحيل على بنود العناصر: (4-2-1-6-1) للبلاطات المصمتة والكمرية، و(4-2-1-6-2-ج) للكمرات، و(4-6-7) للأعمدة، و(5-2-6-2) للحوائط المسلحة. وعلشان كده الحاسبة بتاخد منك أقصى مسافة بدل ما تفترضها.</p>
  <p>ومعنى ده عمليًا إن تصغير القطر مع زيادة عدد الأسياخ بيزوّد خطر التزاحم: ١٢ مم كل ٦ سم مش قابل للتنفيذ مهما كانت مساحته صح، لأن الصافي بين الأسياخ ٤٨ مم بس — أقل من الحد الأدنى بركام كبير، وأقل من قطر السيخ نفسه في حالات تانية.</p>
</section>
<section class="art-section">
  <h2>أثر تغيير القطر على التماسك وطول التثبيت</h2>
  <p>مساحة التلاصق بتتوقف على محيط السيخ، والمحيط بيزيد خطيًا مع القطر، بينما المساحة بتزيد بمربع القطر. فلو كبّرت القطر وقللت العدد بنفس المساحة، مساحة التلاصق الكلية بتقل، وطول التثبيت المطلوب بيزيد بنسبة معقولة. العكس صحيح عند تصغير القطر.</p>
  <p>وكمان الغطاء الخرساني: القطر الأكبر بيقلل المسافة بين وش الخرسانة والحديد لو الأبعاد ثابتة، فلازم تتأكد إن الغطاء المطلوب لظروف التعرض لسه متحقق. وعدد الأسياخ في العرض بيتأثر، وده بيربط مباشرة بالتباعد الصافي.</p>
</section>
<section class="art-section">
  <h2>ثلاثة أمثلة محلولة</h2>
  <p><b>١) بلاطة: ١٦ مم كل ٢٠ سم.</b> الحديد = ٢٠١ × ١٠٠٠ ÷ ٢٠٠ = ١٠٠٥ مم²/م. البدائل: ١٢ مم كل ١١٢.٥ مم (١١.٢٥ سم)، ١٤ مم كل ١٥٣ مم (١٥.٣ سم)، ٢٠ مم كل ٣١٢.٥ مم (٣١.٢٥ سم). الأخير بيتجاوز أقصى مسافة مسموحة في البلاطات، فالأقرب للتنفيذ ١٤ مم كل ١٥ سم.</p>
  <p><b>٢) كمرة: ١٢ مم كل ١٥ سم.</b> الحديد = ١١٣.١ × ١٠٠٠ ÷ ١٥٠ = ٧٥٤ مم²/م. البديل ١٠ مم كل ١٠٤ مم (١٠.٤ سم) — الصافي ٩٤ مم، أوسع من الحد الأدنى، لكن عدد الأسياخ بيزيد في نفس العرض، فلو الكمرة ضيقة الأفضل ١٤ مم كل ٢٠٤ مم.</p>
  <p><b>٣) عمود مزدحم: ٢٥ مم كل ١٠ سم.</b> الحديد = ٤٩٠.٩ × ١٠٠٠ ÷ ١٠٠ = ٤٩٠٩ مم²/م. البديل ١٢ مم لازم كل ٢٣ مم، والصافي ١١ مم بس — أقل من الحد الأدنى، فالاستبدال ده مرفوض تنفيذيًا مهما كانت المساحة صح. الحل: قطر أكبر (٢٠ مم كل ٦٤ مم) مع مراجعة توزيع الأسياخ في المقطع.</p>
</section>
<section class="art-section">
  <h2>الخلاصة</h2>
  <ul>
    <li>احسب مساحة الحديد لكل متر، وبعدها اختار القطر والمسافة اللي بتدي نفس المساحة.</li>
    <li>افحص التباعد الصافي (بند 7-3-3-1): الأكبر من (قطر السيخ، ١.٥ × المقاس الاعتباري للركام)، وللمجمع زوّد (المقاس + ١٥ مم).</li>
    <li>افحص أقصى مسافة مسموحة من بنود العنصر (بند 7-3-3-2 بيحيل على 4-2-1-6-1 للبلاطات، 4-2-1-6-2-ج للكمرات، 4-6-7 للأعمدة، 5-2-6-2 للحوائط).</li>
    <li>راجع طول التثبيت والغطاء بعد تغيير القطر.</li>
    <li>خلّي الاستبدال موثّق وموقّع من المصمم قبل التنفيذ.</li>
  </ul>
  <p>الحاسبة بتعمل الحساب والفحص في ثانية: <a href="../../tools/rebar-substitution/">حاسبة استبدال حديد التسليح</a>.</p>
</section>
<section class="art-section">
  <h2>أسئلة سريعة</h2>
  {faq_html}
</section>
<aside class="related"><h2>كمّل من هنا</h2><ul>
  <li>أداة: <a href="../../tools/rebar-substitution/">حاسبة استبدال حديد التسليح</a></li>
  <li>مقال: <a href="../../articles/rebar-detailing-rules/">قواعد تفصيل حديد التسليح: الغطاء والوصلات والهوكات</a></li>
  <li>مقال: <a href="../../articles/rebar-site-inspection/">استلام حديد التسليح في الموقع</a></li>
  <li>مقال: <a href="../../articles/reading-rebar-drawings/">قراءة لوحات التسليح</a></li>
</ul></aside>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/theme.js" defer></script>
</body></html>'''
    return head('article', title, desc, ART_URL, ld) + body
