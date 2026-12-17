#!/usr/bin/env python3
"""صفحة تحميل شيت مستخلص بنود التشطيبات (/tools/finishing-statement-sheet/).

الملف نفسه في assets/files/finishing-statement-sheet.xlsx — الصفحة مش بتنشر
غير لما الملف يتحط ويتأكد إنه بيفتح.
"""
import html
import json
import os
import re
import sys

os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import build_theme as bt

SLUG = 'finishing-statement-sheet'
FILE = 'finishing-statement-sheet.xlsx'
FILE_PATH = 'assets/files/' + FILE
URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/tools/%s/' % SLUG
SITE = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'

CSS = """
/* ------------------------------------------- صفحة تحميل ملف */
.dl-box{background:var(--cm-white);border:1px solid var(--cm-line);border-radius:var(--cm-radius);
  padding:16px;box-shadow:var(--cm-shadow);margin:0 0 18px}
.dl-file{display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.dl-ico{width:44px;height:44px;border-radius:10px;background:#e6f4ea;color:#137a3a;display:flex;
  align-items:center;justify-content:center;font-weight:900;font-size:.78rem}
.dl-meta{flex:1;min-width:200px}
.dl-meta b{display:block;font-size:.95rem;color:var(--cm-ink)}
.dl-meta small{color:var(--muted);font-size:.78rem}
.dl-btn{display:inline-block;background:var(--cm-blue);color:#fff;text-decoration:none;
  border-radius:999px;padding:10px 22px;font-weight:800;font-size:.9rem}
.dl-btn:hover{filter:brightness(1.07);text-decoration:none;color:#fff}
.dl-list{margin:14px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:8px}
.dl-list li{background:var(--cm-soft);border:1px solid var(--cm-line);border-radius:8px;
  padding:8px 10px;font-size:.82rem}
.dl-list b{color:var(--cm-blue)}
@media (max-width:560px){ .dl-list{grid-template-columns:1fr} .dl-btn{width:100%;text-align:center} }
"""


def page(meta, size_txt, updated):
    title = 'شيت مستخلص بنود التشطيبات (Excel جاهز) | المكتب الفني بالعربي'
    desc = ('تحميل شيت إكسل عربي لمستخلص بنود التشطيبات: ٥ شيتات — بيانات المشروع، جدول '
            'كميات بـ٥٨ بند في ١٣ حزمة، المستخلص (سابق/حالي/تراكمي ونسبة إنجاز)، الملخص، '
            'ومثال محسوب — بمعادلات مفتوحة ونِسب تعدّلها من خلية واحدة.')
    ref = bt.read('tools/slab-chair-height-calculator/index.html')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', ref).group(0)
    counter = re.search(r'<script defer src="https://cdn\.counter\.dev/script\.js"[^>]*></script>', ref).group(0)
    gtag = re.search(r'<!-- Google Analytics 4 -->.*?</script>', ref, re.S).group(0)
    icons = '\n  '.join(x.strip() for x in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', ref))
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': URL,
           'inLanguage': 'ar', 'description': desc,
           'publisher': {'@type': 'Organization', 'name': 'المكتب الفني بالعربي', 'url': SITE}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': 'الحاسبات', 'item': SITE + 'tools/'},
              {'@type': 'ListItem', 'position': 3, 'name': 'شيت مستخلص بنود التشطيبات', 'item': URL}]}]
    lds = '\n  '.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
    head = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {csp}
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{URL}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{URL}">
  <meta property="og:image" content="{SITE}assets/og-image.png">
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
    body = f'''{bt.chrome('../../', 'tools', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../tools/">الحاسبات والأدوات</a> <span>/</span> <span>شيت مستخلص بنود التشطيبات</span></nav>
<header class="art-header">
  <span class="art-keyword">ملفات</span>
  <h1>شيت مستخلص بنود التشطيبات</h1>
  <p class="art-intro">شيت إكسل جاهز لمستخلص بنود التشطيبات: تكتب الكميات المنفذة سابقًا والنسبة الحالية، والشيت بيحسب التراكمي ونسبة الإنجاز وقيمة الأعمال، ويخصم الدفعة المقدمة والتأمين والغرامات، ويضيف الضريبة، ويطلع الصافي.</p>
</header>
<section class="dl-box">
  <div class="dl-file">
    <div class="dl-ico">XLSX</div>
    <div class="dl-meta"><b>{FILE}</b><small>إكسل · {size_txt} · آخر تحديث {updated} · عربي RTL · معادلات مفتوحة</small></div>
    <a class="dl-btn" href="../../{FILE_PATH}" download>نزّل الشيت</a>
    <a class="dl-btn" style="background:var(--cm-soft);color:var(--cm-blue);border:1px solid var(--cm-line)"
       href="../../assets/files/finishing-statement-sheet-preview.pdf" target="_blank" rel="noopener">شوف الشيت قبل ما تنزله (PDF)</a>
  </div>
  <ul class="dl-list">
    <li><b>٥ شيتات:</b> «بيانات المشروع» (بيانات العقد والنِسب)، «جدول الكميات» (٥٨ بند في ١٣ حزمة تشطيبات)، «المستخلص»، «الملخص»، و«مثال محسوب» شغال بأرقام توضيحية.</li>
    <li><b>الكميات:</b> تعاقدية وسابق وحالي وتراكمي بمعادلات، ونسبة الإنجاز % لكل بند.</li>
    <li><b>الفلوس:</b> سعر الوحدة (فاضي عمدًا — تكتب سعر العقد)، وقيمة الأعمال السابقة والحالية والتراكمية.</li>
    <li><b>الاستقطاعات:</b> دفعة مقدمة، وتأمين (احتجاز)، وغرامات — النِسب كلها أصفار في «بيانات المشروع» وتعدّلها زي عقدك.</li>
    <li><b>الضرائب:</b> القيمة المضافة، والخصم والإضافة.</li>
    <li><b>الصافي + التفقيط:</b> الصافي المستحق في «الملخص»، والمبلغ بالحروف من شيت مساعد مدمج.</li>
  </ul>
  <p class="rb-note">الكميات التعاقدية تقديرية لمشروع سكني بمساحة بناء نحو ٣٥٠ م² — عدّلها حسب مشروعك. النِسب في «بيانات المشروع» كلها صفر لأن مفيش نسب قانونية مفروضة، وسعر الوحدة فاضي عن قصد عشان تحط أسعار عقدك.</p>
</section>
<section class="art-section">
  <h2>طريقة الاستخدام</h2>
  <ol>
    <li>نزّل الشيت وافتحه في Excel أو Google Sheets (ارفعه على درايف وافتحه بـGoogle Sheets لو مش عندك إكسل).</li>
    <li>ابدأ من شيت «بيانات المشروع»: بيانات العقد والنِسب (استقطاعات وضرائب) — كل المعادلات بتقرأ منها.</li>
    <li>في «جدول الكميات» اكتب أسعار العقد، وفي «المستخلص» اكتب الكميات المنفذة سابقًا وحاليًا — التراكمي والإنجاز والصافي بيتحسبوا لوحدهم.</li>
    <li>راجع الصافي مع بنود العقد قبل ما تقدمه، واطبعه أو حوّله PDF.</li>
  </ol>
  <p>لو محتاج تحسب مستخلص واحد سريع من غير شيت: <a href="../../tools/payment-certificate-calculator/">حاسبة المستخلص الجاري</a>. ولو عايز تعرف أخطاء المستخلصات المتكررة: <a href="../../articles/statement-mistakes/">مقال أخطاء المستخلصات</a>.</p>
</section>
<aside class="related"><h2>كمّل من هنا</h2><ul>
  <li>أداة: <a href="../../tools/payment-certificate-calculator/">حاسبة المستخلص الجاري</a></li>
  <li>مقال: <a href="../../articles/statement-mistakes/">أخطاء المستخلصات الشائعة</a></li>
  <li>مقال: <a href="../../articles/subcontractor-statement-excel/">نموذج مستخلص مقاولات Excel</a></li>
  <li>مقال: <a href="../../articles/current-extract-calculation/">حساب المستخلص الجاري</a></li>
</ul></aside>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/theme.js" defer></script>
</body></html>'''
    return head + body


def main():
    cssp = '_build/theme.css'
    css = open(cssp, encoding='utf-8').read()
    if 'صفحة تحميل ملف' not in css:
        css += CSS
        open(cssp, 'w', encoding='utf-8').write(css)
    open('assets/theme.css', 'w', encoding='utf-8').write(css)

    size_txt = '—'
    updated = '—'
    if os.path.exists(FILE_PATH):
        kb = os.path.getsize(FILE_PATH) / 1024
        size_txt = '%.0f كيلوبايت' % kb
        import datetime
        updated = datetime.date.today().isoformat()

    ti = bt.read('tools/index.html')
    if f'{SLUG}/' not in ti:
        anchor = '<h2><a href="rebar-substitution/">'
        card = ('<h2><a href="%s/">شيت مستخلص بنود التشطيبات (Excel)</a></h2>\n'
                '        <p>شيت جاهز: كميات سابق/حالي/تراكمي، نسبة إنجاز، استقطاعات وضرائب، '
                'وصافي — بمعادلات مفتوحة وتنزيل مباشر.</p>\n'
                '        <p><a class="calc-btn" style="display:inline-block;text-decoration:none" '
                'href="%s/">افتح الصفحة</a></p>\n        ' % (SLUG, SLUG))
        assert anchor in ti
        bt.write('tools/index.html', ti.replace(anchor, card + anchor, 1))
        print('tools card added')

    n = 0
    for dp, dn, fn in os.walk('.'):
        if '.git' in dp or '_build' in dp:
            continue
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            s = bt.read(p)
            if f'tools/{SLUG}/' in s or 'الحاسبات والأدوات' not in s:
                continue
            m = re.search(r'(<a href="((?:\.\./)*)tools/">الحاسبات والأدوات.*?<div class="cm-drop">)', s, re.S)
            if not m:
                continue
            link = '<a href="%stools/%s/">شيت مستخلص التشطيبات</a>' % (m.group(2), SLUG)
            bt.write(p, s[:m.end()] + link + s[m.end():])
            n += 1
    print('menu patched', n)

    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    os.makedirs(f'tools/{SLUG}', exist_ok=True)
    bt.write(f'tools/{SLUG}/index.html', page(meta, size_txt, updated))
    print('page bytes', os.path.getsize(f'tools/{SLUG}/index.html'))
    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    bt.site_index(meta)
    print('search items', bt.search_index(meta))


if __name__ == '__main__':
    main()
