#!/usr/bin/env python3
"""منشئ السيرة الذاتية ATS — /tools/cv-builder/"""
import json
import os
import re
import sys

os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import build_theme as bt

SLUG = 'cv-builder'
H1 = 'منشئ السيرة الذاتية (ATS)'
URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/tools/%s/' % SLUG
SITE = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'
DESC = ('منشئ سيرة ذاتية عربي/إنجليزي في المتصفح للمهندسين: معاينة مباشرة، تصدير PDF بنص حقيقي '
        'وWord ونص عادي، فحص ATS بقواعد معلنة، حفظ تلقائي في المتصفح، واستيراد/تصدير بياناتك.')

CSS = """
/* ------------------------------------------------- منشئ السيرة الذاتية */
.cv-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 14px}
.cv-tab{border:1px solid var(--cm-line);background:var(--cm-white);color:var(--cm-ink);border-radius:999px;
  padding:7px 14px;font:inherit;font-size:.82rem;font-weight:700;cursor:pointer}
.cv-tab[aria-selected="true"]{background:var(--cm-blue);border-color:var(--cm-blue);color:#fff}
.cv-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,420px);gap:16px;align-items:start}
.cv-panel{background:var(--cm-white);border:1px solid var(--cm-line);border-radius:var(--cm-radius);
  padding:14px;box-shadow:var(--cm-shadow)}
.cv-panel[hidden]{display:none}
.cv-f{display:block;margin:0 0 9px}
.cv-f span{display:block;font-size:.74rem;font-weight:700;color:var(--muted);margin-bottom:3px}
.cv-f input,.cv-f textarea{width:100%;padding:8px 10px;border:1px solid var(--cm-line);border-radius:8px;
  background:var(--cm-white);color:var(--cm-ink);font:inherit;font-size:.86rem;resize:vertical}
.cv-f2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.cv-rep{border:1px dashed var(--cm-line);border-radius:10px;padding:10px;margin:0 0 10px;position:relative}
.cv-del{position:absolute;top:6px;left:6px;width:24px;height:24px;border-radius:50%;border:1px solid var(--cm-line);
  background:var(--cm-soft);color:#b3261e;font:inherit;font-size:.9rem;line-height:1;cursor:pointer}
.cv-add{border:1px solid var(--cm-blue);background:var(--cm-soft);color:var(--cm-blue);border-radius:999px;
  padding:6px 14px;font:inherit;font-size:.78rem;font-weight:700;cursor:pointer;margin:0 0 10px}
.cv-empty{color:var(--muted);font-size:.8rem;margin:0 0 10px}
.cv-actions{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}
.cv-btn{border:1px solid var(--cm-line);background:var(--cm-white);color:var(--cm-ink);border-radius:999px;
  padding:8px 16px;font:inherit;font-size:.82rem;font-weight:700;cursor:pointer}
.cv-btn.primary{background:var(--cm-blue);border-color:var(--cm-blue);color:#fff}
.cv-btn:hover{border-color:var(--cm-blue)}
.cv-saved{font-size:.74rem;color:#137a3a;margin-inline-start:auto;align-self:center}
.cv-prev{position:sticky;top:60px}
.cv-doc{background:#fff;color:#111;border:1px solid #ddd;border-radius:6px;padding:22px 24px;
  box-shadow:0 10px 24px -18px rgba(0,0,0,.5);min-height:520px;font-size:.86rem;line-height:1.55}
.cv-doc h1{font-size:1.35rem;margin:0 0 2px;color:#111}
.cv-doc .cv-title{margin:0 0 2px;font-weight:700;color:#333}
.cv-doc .cv-contact{margin:0;font-size:.76rem;color:#444;word-break:break-word}
.cv-doc h2{font-size:.9rem;margin:14px 0 5px;border-bottom:1px solid #bbb;padding-bottom:2px;color:#111}
.cv-doc .cv-item{margin:0 0 9px}
.cv-doc .cv-row{display:flex;justify-content:space-between;gap:10px;font-size:.82rem}
.cv-doc .cv-row span{color:#444;white-space:nowrap;font-size:.76rem}
.cv-doc ul{margin:4px 0 0;padding-inline-start:18px}
.cv-doc li{margin:0 0 2px}
.cv-doc p{margin:0 0 4px}
.cv-doc .cv-skills{margin:0}
.cv-score{display:flex;align-items:center;gap:12px;border-radius:10px;padding:10px 12px;margin:0 0 12px;
  background:var(--cm-soft);border:1px solid var(--cm-line)}
.cv-score b{font-size:1.5rem}
.cv-score span{font-size:.8rem;color:var(--muted)}
.cv-score.ok b{color:#137a3a}.cv-score.mid b{color:#8a5a00}.cv-score.low b{color:#b3261e}
.cv-atslist{list-style:none;margin:0;padding:0}
.cv-atslist li{border:1px solid var(--cm-line);border-radius:10px;padding:9px 11px;margin:0 0 8px;background:var(--cm-white)}
.cv-atslist li.good{border-inline-start:4px solid #1f9d55}
.cv-atslist li.warn{border-inline-start:4px solid #e0a100}
.cv-atslist li.bad{border-inline-start:4px solid #d64545}
.cv-atslist b{font-size:.84rem}
.cv-atslist p{margin:4px 0 0;font-size:.78rem;color:var(--muted)}
.cv-note{font-size:.78rem;color:var(--muted);margin:10px 0 0}
@media (max-width:900px){ .cv-layout{grid-template-columns:1fr} .cv-prev{position:static} }
@media print{
  body *{visibility:hidden !important}
  #cvDoc,#cvDoc *{visibility:visible !important}
  #cvDoc{position:absolute;inset-block-start:0;inset-inline-start:0;width:100%;max-width:none;
    border:0;box-shadow:none;padding:0;font-size:11pt}
  @page{size:A4;margin:15mm}
}
"""


def page(meta):
    title = 'منشئ السيرة الذاتية ATS | المكتب الفني بالعربي'
    ref = bt.read('tools/slab-chair-height-calculator/index.html')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', ref).group(0)
    counter = re.search(r'<script defer src="https://cdn\.counter\.dev/script\.js"[^>]*></script>', ref).group(0)
    gtag = re.search(r'<!-- Google Analytics 4 -->.*?</script>', ref, re.S).group(0)
    icons = '\n  '.join(x.strip() for x in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', ref))
    ld = [{'@context': 'https://schema.org', '@type': 'WebApplication', 'name': H1, 'url': URL,
           'inLanguage': 'ar', 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Any',
           'isAccessibleForFree': True, 'description': DESC,
           'publisher': {'@type': 'Organization', 'name': 'المكتب الفني بالعربي', 'url': SITE}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': 'الحاسبات', 'item': SITE + 'tools/'},
              {'@type': 'ListItem', 'position': 3, 'name': H1, 'item': URL}]}]
    lds = '\n  '.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)

    def f(path, label, kind='text'):
        if kind == 'textarea':
            return ('<label class="cv-f"><span>%s</span><textarea data-path="%s" rows="3"></textarea></label>'
                    % (label, path))
        return '<label class="cv-f"><span>%s</span><input type="text" data-path="%s"></label>' % (label, path)

    head = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {csp}
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{title}</title>
  <meta name="description" content="{DESC}">
  <link rel="canonical" href="{URL}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{DESC}">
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
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../tools/">الحاسبات والأدوات</a> <span>/</span> <span>منشئ السيرة الذاتية</span></nav>
<header class="art-header">
  <span class="art-keyword">أدوات</span>
  <h1>{H1}</h1>
  <p class="art-intro">اكتب سيرتك في المتصفح وشوفها بتتبني قدامك، وبعدين نزّلها PDF بنص حقيقي (مش صورة) عشان قارئ ATS يقراها، أو Word، أو نص عادي. البيانات بتتحفظ في متصفحك بس، وتقدر تصدّرها ملف وترجع تفتحها في أي وقت.</p>
</header>
<div class="cv-tabs" role="tablist">
  <button type="button" class="cv-tab" role="tab" data-tab="content" aria-selected="true">المحتوى</button>
  <button type="button" class="cv-tab" role="tab" data-tab="design" aria-selected="false">التصدير والتصميم</button>
  <button type="button" class="cv-tab" role="tab" data-tab="ats" aria-selected="false">فحص ATS</button>
  <button type="button" class="cv-btn" data-act="lang" style="margin-inline-start:auto"><span id="cvLangLabel">English</span></button>
</div>
<div class="cv-layout">
  <div>
    <section class="cv-panel" data-panel="content">
      <div class="cv-f2">
        {f('personal.name', 'الاسم')}
        {f('personal.title', 'التخصص / المسمى')}
        {f('personal.email', 'البريد الإلكتروني')}
        {f('personal.phone', 'الهاتف')}
        {f('personal.city', 'المدينة')}
        {f('personal.linkedin', 'لينكد إن')}
        {f('personal.portfolio', 'موقع / بورتفوليو')}
      </div>
      {f('summary', 'الملخص المهني', 'textarea')}
      <h3 style="font-size:.9rem;margin:12px 0 6px">الخبرات العملية</h3>
      <div data-list="experience"></div>
      <button type="button" class="cv-add" data-add="experience" data-addlabel="خبرة">إضافة خبرة</button>
      <h3 style="font-size:.9rem;margin:12px 0 6px">التعليم</h3>
      <div data-list="education"></div>
      <button type="button" class="cv-add" data-add="education" data-addlabel="تعليم">إضافة تعليم</button>
      <h3 style="font-size:.9rem;margin:12px 0 6px">المهارات</h3>
      <div data-list="skills"></div>
      <h3 style="font-size:.9rem;margin:12px 0 6px">الشهادات</h3>
      <div data-list="certs"></div>
      <button type="button" class="cv-add" data-add="certs" data-addlabel="شهادة">إضافة شهادة</button>
      <h3 style="font-size:.9rem;margin:12px 0 6px">اللغات</h3>
      <div data-list="languages"></div>
      <button type="button" class="cv-add" data-add="languages" data-addlabel="لغة">إضافة لغة</button>
      <h3 style="font-size:.9rem;margin:12px 0 6px">الدورات</h3>
      <div data-list="courses"></div>
      <button type="button" class="cv-add" data-add="courses" data-addlabel="دورة">إضافة دورة</button>
      <h3 style="font-size:.9rem;margin:12px 0 6px">المشاريع</h3>
      <div data-list="projects"></div>
      <button type="button" class="cv-add" data-add="projects" data-addlabel="مشروع">إضافة مشروع</button>
    </section>

    <section class="cv-panel" data-panel="design" hidden>
      <h2 style="font-size:.95rem;margin:0 0 8px">التصدير</h2>
      <p class="cv-note">تصدير PDF بيستخدم طباعة المتصفح: اضغط «تصدير PDF» وبعدين اختار «حفظ كـ PDF» في نافذة الطباعة. الناتج نص حقيقي في عمود واحد بمقاس A4 — مفيش صور ولا جداول ولا أعمدة، وده اللي بيخلي قارئ ATS يقراه.</p>
      <div class="cv-actions">
        <button type="button" class="cv-btn primary" data-act="print">تصدير PDF</button>
        <button type="button" class="cv-btn" data-act="doc">تصدير Word (.doc)</button>
        <button type="button" class="cv-btn" data-act="txt">نص عادي (.txt)</button>
        <button type="button" class="cv-btn" data-act="copy">نسخ السيرة كنص</button>
      </div>
      <h2 style="font-size:.95rem;margin:16px 0 8px">بياناتك</h2>
      <div class="cv-actions">
        <button type="button" class="cv-btn" data-act="json">تصدير ملف البيانات (JSON)</button>
        <button type="button" class="cv-btn" data-act="import">فتح ملف بيانات</button>
        <input id="cvFile" type="file" accept=".json,application/json" hidden>
      </div>
      <p class="cv-note">البيانات محفوظة في متصفحك (localStorage) على نفس الجهاز. لو مسحت بيانات المتصفح بتضيع، فصدّر ملف JSON لو محتاج تنقلها لجهاز تاني.</p>
      <h2 style="font-size:.95rem;margin:16px 0 8px">قوالب</h2>
      <div class="cv-actions">
        <button type="button" class="cv-btn" data-act="tpl" data-tpl="ar">قالب عربي</button>
        <button type="button" class="cv-btn" data-act="tpl" data-tpl="en">English template</button>
        <button type="button" class="cv-btn" data-act="blank">ابدأ سيرة فارغة</button>
      </div>
    </section>

    <section class="cv-panel" data-panel="ats" hidden>
      <div id="cvAts"></div>
      <p class="cv-note">القواعد المعلنة: بيانات اتصال كاملة · عناوين أقسام قياسية · عمود واحد بدون جداول أو صور · الطول صفحة إلى صفحتين · صيغة تواريخ موحدة (YYYY-MM) · طول الملخص ٣٠–١٠٠ كلمة · عدد مهارات كافٍ بدون تكرار · إنجازات فيها أرقام. كل ملاحظة مكتوب معاها سببها.</p>
    </section>
    <p class="cv-saved" id="cvSaved"></p>
  </div>
  <div class="cv-prev">
    <div class="cv-panel">
      <div style="display:flex;align-items:center;gap:8px;margin:0 0 8px">
        <b style="font-size:.85rem">معاينة مباشرة</b>
        <span style="font-size:.72rem;color:var(--muted);margin-inline-start:auto">A4 · عمود واحد</span>
      </div>
      <article id="cvDoc" class="cv-doc" dir="rtl" lang="ar"></article>
    </div>
  </div>
</div>
<section class="art-section">
  <h2>ليه التصدير بنص حقيقي؟</h2>
  <p>أنظمة تتبع المتقدمين (ATS) بتقرأ ملف الـPDF كنص. لو السيرة متصدّرة صورة أو من كانفس أو فيها جداول وأعمدة، النص بيطلع مبعثر أو فاضي، والملف بيترفض قبل ما حد يشوفه. عشان كده التصدير هنا عمود واحد بخطوط نظام واضحة، من غير صور ولا أيقونات ولا جداول — وده أنضف شكل للقراءة الآلية والبشرية في نفس الوقت.</p>
  <h2>نصايح سريعة ترفع فرصك</h2>
  <ul>
    <li>اكتب المهارات بنفس كلمات الوصف الوظيفي (AutoCAD، Revit، Primavera، حصر كميات، مستخلصات).</li>
    <li>خلّي كل نقطة خبرة فيها رقم: مساحة، كمية، قيمة، نسبة توفير، عدد أفراد.</li>
    <li>التواريخ بصيغة سنة-شهر في كل السيرة، و«حتى الآن» للوظيفة الحالية.</li>
    <li>صفحة واحدة كفاية لأول ٥–٧ سنين خبرة، واتنين كحد أقصى بعد كده.</li>
    <li>متحطش صورة شخصية ولا أيقونات ولا شعارات — مش بتتقرأ وبتاخد مساحة.</li>
  </ul>
</section>
<aside class="related"><h2>كمّل من هنا</h2><ul>
  <li>أداة: <a href="../../tools/unit-converter/">تحويل الوحدات</a></li>
  <li>مقال: <a href="../../articles/choose-technical-office/">إزاي تختار مكتب فني تشتغل فيه</a></li>
  <li>مقال: <a href="../../articles/technical-office-role/">دور المكتب الفني في المشروع</a></li>
</ul></aside>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/cv-ats.js" defer></script>
<script src="../../assets/cv-builder.js" defer></script>
<script src="../../assets/theme.js" defer></script>
</body></html>'''
    return head + body


def main():
    cssp = '_build/theme.css'
    css = open(cssp, encoding='utf-8').read()
    if 'منشئ السيرة الذاتية' not in css:
        css += CSS
        open(cssp, 'w', encoding='utf-8').write(css)
    open('assets/theme.css', 'w', encoding='utf-8').write(css)

    ti = bt.read('tools/index.html')
    if f'{SLUG}/' not in ti:
        anchor = '<h2><a href="finishing-statement-sheet/">'
        card = ('<h2><a href="%s/">منشئ السيرة الذاتية (ATS)</a></h2>\n'
                '        <p>سيرة عربي/إنجليزي في المتصفح: معاينة مباشرة، تصدير PDF بنص حقيقي وWord '
                'ونص عادي، فحص ATS بقواعد معلنة، وحفظ تلقائي.</p>\n'
                '        <p><a class="calc-btn" style="display:inline-block;text-decoration:none" '
                'href="%s/">افتح المنشئ</a></p>\n        ' % (SLUG, SLUG))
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
            link = '<a href="%stools/%s/">منشئ السيرة الذاتية</a>' % (m.group(2), SLUG)
            bt.write(p, s[:m.end()] + link + s[m.end():])
            n += 1
    print('menu patched', n)

    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    os.makedirs(f'tools/{SLUG}', exist_ok=True)
    bt.write(f'tools/{SLUG}/index.html', page(meta))
    print('page bytes', os.path.getsize(f'tools/{SLUG}/index.html'))
    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    bt.site_index(meta)
    print('search items', bt.search_index(meta))


if __name__ == '__main__':
    main()
