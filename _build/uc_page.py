#!/usr/bin/env python3
"""Render /tools/unit-converter/ from _build/units_data.py."""
import html
import json
import re
import sys

sys.path.insert(0, '/tmp/bh/_build')
import build_theme as bt
from units_data import CATS, REF, convert, fmt, umap

H1 = 'تحويل الوحدات'
DESC = ('محوّل وحدات شامل بالعربي: أكثر من ٢٠ قسم — الطول والمساحة والحجم والوزن والقوة '
        'والإجهاد والسرعة والطاقة والقدرة والزمن والزاوية والبيانات والكهرباء واللزوجة '
        'واستهلاك الوقود والطبخ — بتحويل فوري بدون أي مكتبة خارجية.')
URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/tools/unit-converter/'

CSS = """
/* ------------------------------------------------- محوّل الوحدات */
.uc-box{background:var(--cm-white);border:1px solid var(--cm-line);border-radius:var(--cm-radius);
  padding:14px;box-shadow:var(--cm-shadow);margin:0 0 18px}
.uc-q{position:relative;margin:0 0 12px}
.uc-q input{width:100%;padding:10px 12px;border:1px solid var(--cm-line);border-radius:10px;
  background:var(--cm-white);color:var(--cm-ink);font:inherit;font-size:.9rem}
.uc-q input:focus{outline:2px solid var(--cm-blue);outline-offset:1px}
.uc-res{position:absolute;top:44px;right:0;left:0;z-index:30;background:var(--cm-white);
  border:1px solid var(--cm-line);border-radius:10px;box-shadow:0 16px 30px -14px rgba(0,0,0,.45);
  padding:6px;max-height:260px;overflow:auto}
.uc-res[hidden]{display:none}
.uc-res button{display:flex;width:100%;gap:8px;justify-content:space-between;align-items:center;
  border:0;background:none;padding:8px 10px;border-radius:8px;font:inherit;font-size:.84rem;
  color:var(--cm-ink);cursor:pointer;text-align:right}
.uc-res button:hover{background:var(--cm-soft);color:var(--cm-blue)}
.uc-res small{color:var(--muted);font-size:.72rem;white-space:nowrap}
.uc-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px}
.uc-card{border:1px solid var(--cm-line);background:var(--cm-white);border-radius:10px;padding:10px;
  text-align:right;font:inherit;cursor:pointer;display:flex;flex-direction:column;gap:3px}
.uc-card b{font-size:.84rem;color:var(--cm-ink)}
.uc-card small{color:var(--muted);font-size:.7rem}
.uc-card:hover{border-color:var(--cm-blue)}
.uc-card[aria-pressed="true"]{border-color:var(--cm-blue);background:var(--cm-soft)}
.uc-card[aria-pressed="true"] b{color:var(--cm-blue)}
.uc-panel{margin-top:14px;padding-top:12px;border-top:1px solid var(--cm-line)}
.uc-panel[hidden]{display:none}
.uc-head{display:flex;align-items:center;gap:10px;margin:0 0 10px}
.uc-head h2{margin:0;font-size:.98rem;color:var(--cm-ink)}
.uc-back{display:none;margin-inline-start:auto;border:1px solid var(--cm-line);background:var(--cm-soft);
  color:var(--cm-blue);border-radius:999px;padding:5px 12px;font:inherit;font-size:.76rem;font-weight:700;cursor:pointer}
.uc-row{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:end}
.uc-field label{display:block;font-size:.76rem;font-weight:700;color:var(--muted);margin-bottom:4px}
.uc-field select,.uc-field input{width:100%;padding:9px 10px;border:1px solid var(--cm-line);
  border-radius:8px;background:var(--cm-white);color:var(--cm-ink);font:inherit;font-size:.9rem}
.uc-field input{direction:ltr;text-align:left}
.uc-swap{width:38px;height:38px;border-radius:10px;border:1px solid var(--cm-line);
  background:var(--cm-soft);color:var(--cm-blue);font-size:1.05rem;font-weight:900;cursor:pointer;line-height:1}
.uc-swap:hover{border-color:var(--cm-blue)}
.uc-in{margin-top:10px}
.uc-out{margin-top:12px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  background:var(--cm-soft);border:1px solid var(--cm-line);border-radius:10px;padding:10px 12px}
.uc-out .uc-val{font-size:1.22rem;font-weight:900;color:var(--cm-ink);direction:ltr;unicode-bidi:plaintext}
.uc-out .uc-unit{color:var(--muted);font-size:.82rem}
.uc-copy{margin-inline-start:auto;border:1px solid var(--cm-blue);background:var(--cm-blue);color:#fff;
  border-radius:999px;padding:6px 14px;font:inherit;font-size:.78rem;font-weight:700;cursor:pointer}
.uc-eq{margin:8px 0 0;font-size:.78rem;color:var(--muted);direction:ltr;text-align:left}
.uc-note{margin:10px 0 0;font-size:.76rem;color:var(--muted);background:var(--cm-soft);
  border-radius:8px;padding:8px 10px}
.uc-faq{border:1px solid var(--cm-line);border-radius:10px;padding:10px 12px;margin:0 0 8px;background:var(--cm-white)}
.uc-faq summary{cursor:pointer;font-weight:700;font-size:.88rem}
.uc-faq p{margin:8px 0 0;font-size:.86rem}
.cm-tablewrap{overflow-x:auto;margin:10px 0}
table.uc-ref{width:100%;border-collapse:collapse;font-size:.84rem;background:var(--cm-white)}
table.uc-ref th,table.uc-ref td{border-bottom:1px solid var(--cm-line);padding:8px 10px;text-align:right}
table.uc-ref td:nth-child(2){color:var(--muted);text-align:center;width:24px}
table.uc-ref b{color:var(--cm-blue);direction:ltr;unicode-bidi:plaintext}
@media (max-width:700px){
  .uc-box[data-open="1"] .uc-cards{display:none}
  .uc-box[data-open="1"] .uc-back{display:inline-block}
  .uc-cards{grid-template-columns:1fr 1fr}
}
@media (max-width:520px){
  .uc-row{grid-template-columns:1fr}
  .uc-swap{width:100%;height:34px}
  .uc-out .uc-copy{margin-inline-start:0;width:100%}
}
"""


def label(u):
    return '%s — %s' % (u[1], u[2])


def cards_html():
    out = ['<div class="uc-cards" role="group" aria-label="أقسام الوحدات">']
    for c in CATS:
        out.append('<button type="button" class="uc-card" data-cat="%s" aria-pressed="false">'
                   '<b>%s</b><small>%d وحدات</small></button>'
                   % (c['id'], html.escape(c['name']), len(c['units'])))
    out.append('</div>')
    return ''.join(out)


def panel_html(c):
    a, b = c['d']

    def opt(u, side):
        sel = ' selected' if u[0] == (a if side == 'a' else b) else ''
        return '<option value="%s"%s>%s</option>' % (u[0], sel, html.escape(label(u)))
    opts_a = ''.join(opt(u, 'a') for u in c['units'])
    opts_b = ''.join(opt(u, 'b') for u in c['units'])
    note = ''
    if c.get('approx'):
        note = ('<p class="uc-note">الجرام والرطل هنا للوزن، والكوب والملعقة للحجم — '
                'التحويل بينهم تقريبي على أساس كثافة الماء (١ جم = ١ مل). للدقيق والسكر والزيت '
                'الوزن بيختلف حسب المادة.</p>')
    if c.get('id') == 'data':
        note = ('<p class="uc-note">الكيلوبايت هنا = ١٠٠٠ بايت (النظام العشري اللي بتقيس بيه '
                'الشركات وأجهزة التخزين). الكيب بايت KiB = ١٠٢٤ بايت، وهو اللي ويندوز بيعرضه '
                'أحيانًا باسم KB.</p>')
    if c.get('inv'):
        note = ('<p class="uc-note">استهلاك الوقود بالعلاقة العكسية: كل ما الرقم في لتر/١٠٠ كم '
                'يقل، العربية بتوفر أكتر.</p>')
    return f'''<div class="uc-panel" id="uc-{c['id']}" role="tabpanel" aria-labelledby="ucc-{c['id']}" hidden>
  <div class="uc-row">
    <div class="uc-field"><label for="uc-{c['id']}-a">من وحدة</label>
      <select id="uc-{c['id']}-a" data-cat="{c['id']}">{opts_a}</select></div>
    <button type="button" class="uc-swap" data-cat="{c['id']}" title="عكس الوحدتين" aria-label="عكس الوحدتين">⇄</button>
    <div class="uc-field"><label for="uc-{c['id']}-b">إلى وحدة</label>
      <select id="uc-{c['id']}-b" data-cat="{c['id']}">{opts_b}</select></div>
  </div>
  <div class="uc-field uc-in"><label for="uc-{c['id']}-v">القيمة</label>
    <input id="uc-{c['id']}-v" type="text" inputmode="decimal" autocomplete="off" value="1" data-cat="{c['id']}"></div>
  <div class="uc-out" id="uc-{c['id']}-out" aria-live="polite">
    <b class="uc-val">—</b><small class="uc-unit"></small>
    <button type="button" class="uc-copy" data-cat="{c['id']}">نسخ النتيجة</button>
  </div>
  <p class="uc-eq" id="uc-{c['id']}-eq"></p>
  {note}
</div>'''


def ref_table():
    rows = []
    for cat_id, v, a, b in REF:
        c = next(x for x in CATS if x['id'] == cat_id)
        m = umap(c)
        rows.append('<tr><td>%s %s</td><td>=</td><td><b>%s</b> %s</td></tr>'
                    % (fmt(v), html.escape(m[a][1] + ' — ' + m[a][2]),
                       fmt(convert(cat_id, v, a, b)),
                       html.escape(m[b][1] + ' — ' + m[b][2])))
    return ('<div class="cm-tablewrap"><table class="uc-ref"><thead><tr><th>التحويل</th><th></th>'
            '<th>النتيجة</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def units_js():
    data = [{'id': c['id'], 'name': c['name'], 'temp': bool(c.get('temp')),
             'inv': bool(c.get('inv')),
             'units': [{'k': u[0], 'n': u[1], 's': u[2], 'f': u[3]} for u in c['units']]}
            for c in CATS]
    fuel = {'l100': None, 'kml': 1.0, 'mpgus': 1.609344 / 3.785411784, 'mpguk': 1.609344 / 4.54609}
    return ('''/* محرّك تحويل الوحدات — بدون أي مكتبة خارجية. المعاملات من هنا بس. */
var UC = (function () {
  var CATS = %s;
  var FUEL = %s;
  var IDX = {};
  CATS.forEach(function (c) {
    c.map = {};
    c.units.forEach(function (u) { c.map[u.k] = u; });
    IDX[c.id] = c;
  });
  function conv(id, v, a, b) {
    var c = IDX[id];
    if (!c || !c.map[a] || !c.map[b] || typeof v !== 'number' || !isFinite(v)) return NaN;
    if (c.temp) {
      var cv = a === 'c' ? v : (a === 'f' ? (v - 32) * 5 / 9 : v - 273.15);
      return b === 'c' ? cv : (b === 'f' ? cv * 9 / 5 + 32 : cv + 273.15);
    }
    if (c.inv) {
      var kml = a === 'l100' ? 100 / v : v * FUEL[a];
      if (!isFinite(kml) || kml === 0) return NaN;
      return b === 'l100' ? 100 / kml : kml / FUEL[b];
    }
    return v * c.map[a].f / c.map[b].f;
  }
  function parse(s) {
    if (typeof s === 'number') return s;
    s = String(s == null ? '' : s)
      .replace(/[\\u0660-\\u0669]/g, function (d) { return d.charCodeAt(0) - 0x0660; })
      .replace(/[\\u06F0-\\u06F9]/g, function (d) { return d.charCodeAt(0) - 0x06F0; })
      .replace(/[\\u066C,\\s]/g, '').replace(/\\u066B/g, '.');
    if (!s) return NaN;
    var v = parseFloat(s);
    return isFinite(v) ? v : NaN;
  }
  function fmt(x) {
    if (typeof x !== 'number' || !isFinite(x)) return '—';
    if (x === 0) return '0';
    var ax = Math.abs(x);
    if (ax >= 1e9 || ax < 1e-6) return x.toExponential(6);
    var d = Math.max(0, 6 - Math.floor(Math.log10(ax)) - 1);
    var s = x.toFixed(Math.min(d, 12));
    if (s.indexOf('.') > -1) s = s.replace(/0+$/, '').replace(/\\.$/, '');
    return s;
  }
  return { CATS: CATS, idx: IDX, conv: conv, parse: parse, fmt: fmt };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = UC;
''' % (json.dumps(data, ensure_ascii=False, indent=1), json.dumps(fuel)))


JS = r"""
document.addEventListener('DOMContentLoaded', function () {
  var box = document.querySelector('.uc-box');
  var cards = [].slice.call(document.querySelectorAll('.uc-card'));
  var panels = [].slice.call(document.querySelectorAll('.uc-panel'));
  function open(id, unitKey, scroll) {
    cards.forEach(function (c) {
      c.setAttribute('aria-pressed', c.getAttribute('data-cat') === id ? 'true' : 'false');
    });
    panels.forEach(function (p) {
      if (p.id === 'uc-' + id) { p.removeAttribute('hidden'); } else { p.setAttribute('hidden', ''); }
    });
    box.setAttribute('data-open', '1');
    var ttl = document.getElementById('uc-title');
    if (ttl) ttl.textContent = UC.idx[id].name;
    if (unitKey) {
      var sel = document.getElementById('uc-' + id + '-a');
      if (sel) { sel.value = unitKey; run(id); }
    }
    if (history.replaceState) history.replaceState(null, '', '#' + id);
    if (scroll) {
      var top = box.getBoundingClientRect().top + window.pageYOffset - 12;
      window.scrollTo({ top: top, behavior: 'smooth' });
    }
  }
  function run(id) {
    var a = document.getElementById('uc-' + id + '-a').value;
    var b = document.getElementById('uc-' + id + '-b').value;
    var v = UC.parse(document.getElementById('uc-' + id + '-v').value);
    var box2 = document.getElementById('uc-' + id + '-out');
    var valEl = box2.querySelector('.uc-val');
    var unitEl = box2.querySelector('.uc-unit');
    var eq = document.getElementById('uc-' + id + '-eq');
    var C = UC.idx[id];
    if (!C) return;
    if (!isFinite(v)) {
      valEl.textContent = '—';
      unitEl.textContent = 'اكتب رقم صحيح';
      eq.textContent = '';
      return;
    }
    var out = UC.conv(id, v, a, b);
    valEl.textContent = UC.fmt(out);
    unitEl.textContent = C.map[b].n + ' — ' + C.map[b].s;
    eq.textContent = UC.fmt(v) + ' ' + C.map[a].s + ' = ' + UC.fmt(out) + ' ' + C.map[b].s;
  }
  cards.forEach(function (c) {
    c.addEventListener('click', function () { open(c.getAttribute('data-cat'), null, true); });
  });
  var back = document.querySelector('.uc-back');
  if (back) back.addEventListener('click', function () {
    box.removeAttribute('data-open');
    var ttl2 = document.getElementById('uc-title');
    if (ttl2) ttl2.textContent = 'اختار قسم من فوق';
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
    window.scrollTo({ top: box.getBoundingClientRect().top + window.pageYOffset - 12, behavior: 'smooth' });
  });
  panels.forEach(function (p) {
    var id = p.id.replace('uc-', '');
    p.addEventListener('input', function (e) {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') run(id);
    });
    p.addEventListener('change', function () { run(id); });
    var sw = p.querySelector('.uc-swap');
    if (sw) sw.addEventListener('click', function () {
      var A = document.getElementById('uc-' + id + '-a');
      var B = document.getElementById('uc-' + id + '-b');
      var t = A.value; A.value = B.value; B.value = t; run(id);
    });
    var cp = p.querySelector('.uc-copy');
    if (cp) cp.addEventListener('click', function () {
      var txt = p.querySelector('.uc-val').textContent;
      var done = function () {
        var old = cp.textContent; cp.textContent = 'اتنسخ ✓';
        setTimeout(function () { cp.textContent = old; }, 1400);
      };
      var fallback = function () {
        var ta = document.createElement('textarea');
        ta.value = txt; ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.top = '-1000px';
        document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (e) {}
        document.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(done, fallback);
      } else { fallback(); }
    });
    run(id);
  });
  /* بحث الوحدات والأقسام */
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/\s+/g, ' ').trim();
  }
  var IDX = [];
  UC.CATS.forEach(function (c) {
    IDX.push({ t: norm(c.name), name: c.name, sub: 'قسم كامل', cat: c.id, key: null });
    c.units.forEach(function (u) {
      IDX.push({ t: norm(u.n + ' ' + u.s + ' ' + c.name), name: u.n, sub: u.s + ' — ' + c.name,
                 cat: c.id, key: u.k });
    });
  });
  var q = document.getElementById('ucq');
  var res = document.getElementById('uc-res');
  if (q && res) {
    var show = function () {
      var words = norm(q.value).split(' ').filter(Boolean);
      if (!words.length) { res.hidden = true; res.innerHTML = ''; return; }
      var hits = IDX.filter(function (it) {
        return words.every(function (w) { return it.t.indexOf(w) > -1; });
      }).slice(0, 8);
      if (!hits.length) {
        res.innerHTML = '<button type="button" disabled>مفيش وحدة بالاسم ده</button>';
      } else {
        res.innerHTML = hits.map(function (h, i) {
          return '<button type="button" data-i="' + i + '"><span>' + h.name +
                 '</span><small>' + h.sub + '</small></button>';
        }).join('');
        [].slice.call(res.querySelectorAll('button')).forEach(function (b) {
          b.addEventListener('click', function () {
            var h = hits[+b.getAttribute('data-i')];
            res.hidden = true; q.value = '';
            open(h.cat, h.key, true);
          });
        });
      }
      res.hidden = false;
    };
    q.addEventListener('input', show);
    q.addEventListener('focus', show);
    q.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        var first = res.querySelector('button:not([disabled])');
        if (first) { first.click(); e.preventDefault(); }
      }
      if (e.key === 'Escape') { res.hidden = true; }
    });
    document.addEventListener('click', function (e) {
      if (!res.contains(e.target) && e.target !== q) res.hidden = true;
    });
  }
  var h = (location.hash || '').replace('#', '');
  if (h && UC.idx[h]) open(h, null, false);
});
"""


def page_html(meta):
    ref = bt.read('tools/slab-chair-height-calculator/index.html')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', ref).group(0)
    counter = re.search(r'<script defer src="https://cdn\.counter\.dev/script\.js"[^>]*></script>', ref).group(0)
    gtag = re.search(r'<!-- Google Analytics 4 -->.*?</script>', ref, re.S).group(0)
    icons = '\n  '.join(x.strip() for x in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', ref))
    ld_app = json.dumps({'@context': 'https://schema.org', '@type': 'WebApplication', 'name': H1,
                         'url': URL, 'inLanguage': 'ar', 'applicationCategory': 'UtilitiesApplication',
                         'operatingSystem': 'Any', 'isAccessibleForFree': True, 'description': DESC,
                         'publisher': {'@type': 'Organization', 'name': 'المكتب الفني بالعربي',
                                       'url': 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'}},
                        ensure_ascii=False)
    ld_crumb = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية',
         'item': 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'الحاسبات',
         'item': 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/tools/'},
        {'@type': 'ListItem', 'position': 3, 'name': H1, 'item': URL}]}, ensure_ascii=False)
    faq = [
        ('التحويلات دي مضبوطة؟',
         'المعاملات مبنية على التعريفات الدولية: البوصة 25.4 مم بالظبط، القدم 0.3048 م، '
         'الرطل 0.45359237 كجم، الكيلوجرام-قوة 9.80665 نيوتن، الpsi 6894.757 باسكال، '
         'الضغط الجوي 101325 باسكال، والفدان المصري 4200.833 م².'),
        ('إيه الفرق بين الكيلوبايت والميبا بايت؟',
         'الكيلوبايت kB = 1000 بايت (النظام العشري اللي بتقيس بيه الشركات)، والكيب بايت KiB = 1024 بايت. '
         'ونفس الفرق بين MB وMiB.'),
        ('ليه نتيجة الأرقام الصغيرة بتطلع بصيغة أسية؟',
         'عشان الرقم يفضل ظاهر بدل ما يتقرب لصفر: 1.000000e-7 يعني 0.0000001.'),
        ('التحويل بين الجرام والكوب دقيق؟',
         'لأ، ده تقريبي على أساس كثافة الماء. الدقيق والسكر والزيت لكل واحد وزن مختلف لنفس الحجم.'),
    ]
    ld_faq = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
        ensure_ascii=False)
    faq_html = ''.join('<details class="uc-faq"><summary>%s</summary><p>%s</p></details>'
                       % (html.escape(q), html.escape(a)) for q, a in faq)

    body = f'''{bt.chrome('../../', 'tools', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../tools/">الحاسبات والأدوات</a> <span>/</span> <span>{H1}</span></nav>
<header class="art-header">
  <span class="art-keyword">أدوات</span>
  <h1>{H1}</h1>
  <p class="art-intro">٢٦ قسم للوحدات في صفحة واحدة: الطول والمساحة والحجم والوزن والقوة والإجهاد والسرعة والطاقة والقدرة والزمن والزاوية والبيانات والكهرباء واللزوجة واستهلاك الوقود والطبخ. اكتب الرقم، أو دوّر على اسم الوحدة في الخانة اللي فوق، وشوف النتيجة في نفس اللحظة — من غير جداول ولا تحميل أي حاجة.</p>
</header>
<section class="uc-box" aria-label="محوّل الوحدات">
  <div class="uc-q">
    <input id="ucq" type="search" placeholder="دوّر على وحدة أو قسم… مثال: ميجاباسكال، عقدة، جيجابايت" aria-label="ابحث عن وحدة" autocomplete="off">
    <div class="uc-res" id="uc-res" hidden></div>
  </div>
  {cards_html()}
  <div class="uc-head"><h2 id="uc-title">اختار قسم من فوق</h2>
    <button type="button" class="uc-back">كل الأقسام</button></div>
  {''.join(panel_html(c) for c in CATS)}
</section>
<section class="art-section">
  <h2>إمتى تحتاج التحويل فعلًا؟</h2>
  <p>اللوحات والمواصفات المصرية بتكتب الأبعاد بالسنتيمتر والمتر، والإجهاد بالميجاباسكال أو الكيلوجرام على السنتيمتر المربع، لكن كتالوجات المعدات والتقارير الأجنبية بتيجي بالبوصة والقدم والpsi والكيب. أغلب الغلط مش في الحساب، الغلط في الوحدة: رقم صح في وحدة غلط بيطلع بند غلط في المقايسة.</p>
  <ul>
    <li><b>الإجهاد:</b> 1 كجم/سم² = 0.0981 ميجاباسكال، و1 ميجاباسكال = 10.197 كجم/سم² = 145.038 psi. أول تحويل تعمله لو المواصفة أمريكية والتنفيذ مصري.</li>
    <li><b>القوة:</b> الكيب = 1000 رطل-قوة = 4.448 كيلونيوتن = 0.4536 طن-قوة.</li>
    <li><b>الطول والمساحة:</b> القدم المربع = 0.0929 م² مش 0.3048، وده أكتر غلط متكرر في المقايسات.</li>
    <li><b>الحجم والتصرف:</b> مضخات الخرسانة والمواسير باللتر/ث أو المتر المكعب/ساعة، وكتالوجات المضخات بالجالون/دقيقة.</li>
    <li><b>الطاقة والقدرة:</b> فواتير الكهرباء والمولدات بالكيلوواط.ساعة، وكتالوجات المعدات بالحصان — الحصان المتري 735.5 واط والميكانيكي 745.7 واط، والفرق مش صغير على محرك كبير.</li>
    <li><b>الحرارة:</b> المعالجة والاختبارات في المواصفات الأمريكية بالفهرنهايت، وعندنا بالمئوية.</li>
  </ul>
</section>
<section class="art-section">
  <h2>أكثر التحويلات استخدامًا</h2>
  {ref_table()}
</section>
<section class="art-section">
  <h2>أسئلة سريعة</h2>
  {faq_html}
</section>
<aside class="related"><h2>كمّل من هنا</h2><ul>
  <li>كل الأدوات: <a href="../../tools/">الحاسبات والأدوات</a></li>
  <li>أداة مرتبطة: <a href="../../tools/concrete-price-calculator/">حاسبة سعر متر الخرسانة</a></li>
  <li>مقال: <a href="../../articles/concrete-steel-quantities/">حساب كميات الخرسانة والحديد</a></li>
  <li>مقال: <a href="../../articles/concrete-price-analysis/">تحليل سعر الخرسانة</a></li>
</ul></aside>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/uc-units.js" defer></script>
<script src="../../assets/theme.js" defer></script>
<script defer>{JS}</script>
</body></html>'''

    head = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {csp}
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{H1} | المكتب الفني بالعربي</title>
  <meta name="description" content="{DESC}">
  <link rel="canonical" href="{URL}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{H1}">
  <meta property="og:description" content="{DESC}">
  <meta property="og:url" content="{URL}">
  <meta property="og:image" content="https://mahmoudsaberabdelaleem-bit.github.io/builder-home/assets/og-image.png">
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
  <script type="application/ld+json">{ld_app}</script>
  <script type="application/ld+json">{ld_crumb}</script>
  <script type="application/ld+json">{ld_faq}</script>
  {counter}
  {gtag}
</head>
'''
    return head + body
