#!/usr/bin/env python3
"""صفحة خدمة: حسابات الشدة المعدنية للسقوف — /services/metal-formwork-design/"""
import json
import os
import re
import sys

os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import build_theme as bt

SLUG = 'metal-formwork-design'
H1 = 'حسابات الشدة المعدنية للسقوف'
URL = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/services/%s/' % SLUG
SITE = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'
DESC = ('تصميم وحسابات الشدة المعدنية للسقوف والبلاطات: حساب الأحمال، تحقّق الألواح والعروق '
        'والكمرات والعمدان، فحص الترخيم والقص، نوتة حسابية ورسومات توزيع وجدول كميات.')
WA = ('https://wa.me/201069609878?text=' + '%D8%A3%D9%87%D9%84%D8%A7%D9%8B%20%D9%85.%20%D9%85%D8%AD%D9%85%D9%88%D8%AF%D8%8C%20'
      '%D8%B9%D8%A7%D9%8A%D8%B2%20%D8%AD%D8%B3%D8%A7%D8%A8%D8%A7%D8%AA%20%D8%A7%D9%84%D8%B4%D8%AF%D8%A9%20'
      '%D8%A7%D9%84%D9%85%D8%B9%D8%AF%D9%86%D9%8A%D8%A9%20%D9%84%D9%84%D8%B3%D9%82%D9%81.%0A'
      '%D8%B3%D9%85%D9%83%20%D8%A7%D9%84%D8%B3%D9%82%D9%81%3A%20%0A'
      '%D8%A7%D9%84%D8%A8%D8%AD%D8%B1%20%D8%A7%D9%84%D8%A3%D9%83%D8%A8%D8%B1%3A%20%0A'
      '%D8%A7%D8%B1%D8%AA%D9%81%D8%A7%D8%B9%20%D8%A7%D9%84%D8%B4%D8%AF%D8%A9%3A%20%0A'
      '%D9%86%D9%88%D8%B9%20%D8%A7%D9%84%D8%B4%D8%AF%D8%A9%3A%20%0A')


def page(meta):
    title = 'حسابات الشدة المعدنية للسقوف | المكتب الفني بالعربي'
    ref = bt.read('tools/slab-chair-height-calculator/index.html')
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', ref).group(0)
    counter = re.search(r'<script defer src="https://cdn\.counter\.dev/script\.js"[^>]*></script>', ref).group(0)
    gtag = re.search(r'<!-- Google Analytics 4 -->.*?</script>', ref, re.S).group(0)
    icons = '\n  '.join(x.strip() for x in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', ref))
    ld = [{'@context': 'https://schema.org', '@type': 'Service', 'name': H1, 'url': URL,
           'serviceType': 'حسابات وتصميم الشدة المعدنية للسقوف', 'areaServed': 'EG',
           'inLanguage': 'ar', 'description': DESC,
           'provider': {'@type': 'Person', 'name': 'م. محمود صابر',
                        'jobTitle': 'مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي',
                        'url': SITE}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': 'الخدمات', 'item': SITE + 'services/'},
              {'@type': 'ListItem', 'position': 3, 'name': H1, 'item': URL}]}]
    lds = '\n  '.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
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
  <meta property="og:title" content="{H1}">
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
    body = f'''{bt.chrome('../../', 'services', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="../../">الرئيسية</a> <span>/</span> <a href="../../services/">الخدمات</a> <span>/</span> <span>حسابات الشدة المعدنية</span></nav>
<article>
<header class="art-header">
  <span class="art-keyword">خدمة</span>
  <h1>{H1}</h1>
  <p class="art-intro">تصميم وحسابات الشدة المعدنية للسقوف والبلاطات: من الأحمال على السقف الأخير لمسافات توزيع العروق والكمرات والعمدان، بنوتة حسابية ورسومات توزيع بدل ما الشدة تتظبط بالتقدير في الموقع.</p>
</header>
<div class="art-cta"><p>عندك سقف داخل على صب ومحتاج حسابات شدة؟ ابعت بيانات المشروع وأرجعلك بالنطاق والتكلفة كتابيًا بعد المراجعة.</p>
<a class="cta-button" href="{WA}" target="_blank" rel="noopener">ابعت بيانات مشروعك على واتساب</a></div>
<section class="art-section">
  <h2>الخدمة تشمل</h2>
  <ul>
    <li><b>حساب الأحمال:</b> الوزن الذاتي للخرسانة والحديد، أحمال التنفيذ (عمال، معدات، خامات مؤقتة)، وضغط الخرسانة الطازجة على الشدة.</li>
    <li><b>تصميم وتحقّق الألواح (البلايوود/الصاج):</b> السماكة والمسافات بين العروق اللي تحقق مقاومة الترخيم وحدود الاجهادات.</li>
    <li><b>العروق والكمرات:</b> القطاع المناسب والمسافات بين الكمرات والبحور المسموحة، مع فحص القص والترخيم.</li>
    <li><b>العمدان والدعامات:</b> الأحمال الرأسية على كل عمود، والتحقق من قدرة الاستيعاب والاستقرار، وتوزيعها على الأدوار اللي تحتها لو الشدة متعددة أدوار.</li>
    <li><b>التحقق من الترخيم والقص والضغط على الخرسانة:</b> فحص السقف نفسه تحت أحمال الشدة والدعامات، مش الشدة بس.</li>
    <li><b>تحديد مسافات التوزيع:</b> مسافات العروق والكمرات والعمدان على المسقط، بأرقام واضحة للمراجعة والتطبيق.</li>
  </ul>
  <h2>المخرجات</h2>
  <ul>
    <li><b>نوتة حسابية PDF:</b> المعادلات والقيم المستخدمة ونتيجة كل تحقق، ومراجع البنود اللي اتبنت عليها الافتراضات.</li>
    <li><b>رسومات توزيع الشدة:</b> مسقط بالمسافات (العروق، الكمرات، العمدان) للمراجعة والاعتماد.</li>
    <li><b>جدول كميات الشدة:</b> أطوال العروق والكمرات وعدد العمدان والدعامات، للمقايسة والمتابعة.</li>
  </ul>
  <div class="pricing-box">
    <p><b>قبل أي تنفيذ:</b> التصميم النهائي للشدة المؤقتة لازم يراجعه ويعتمده مهندس شدة مؤقتة مؤهل، على الأبعاد والتكوين الفعلي للمشروع. الأرقام اللي بنسأل عنها في الاستفسار (سماكة السقف، البحر الأكبر، ارتفاع الشدة، نوع النظام) لتحديد نطاق الشغل، ومش كفاية لوحدها لضمان تخطيط آمن. النوتة بتغطي التحقق من الأحمال والمسافات على البيانات المرسلة، ومش بديل عن تصميم شدة مؤقتة كامل للمشروع (استقرار الدعامات، مسار الأحمال، وتسلسل الصب).</p>
  </div>
  <h2>المطلوب منك</h2>
  <ul>
    <li>سمك السقف (واختلافاته لو فيه بلاطات بسماكات مختلفة).</li>
    <li>البحر الأكبر بين الركائز، ومسقط السقف لو متاح.</li>
    <li>ارتفاع الشدة (ارتفاع الصب عن الأرضية اللي عليها الدعامات).</li>
    <li>نوع الشدة: معدنية جاهزة (نظام عروق وكمرات) ولا دعامات ومواسير، ونوع الألواح لو متاح.</li>
    <li>أي أحمال خاصة: خامات متكدسة، معدة معينة على السقف، صب على مراحل، أو دورين شدة فوق بعض.</li>
  </ul>
  <h2>طريقة الشغل</h2>
  <ol>
    <li>تبعت بيانات المشروع (المقاسات والمسقط وأي تفاصيل متاحة).</li>
    <li>أراجع البيانات وأحدد النطاق والافتراضات، ولو فيه حاجة ناقصة أطلبها قبل البدء.</li>
    <li>أسلمك النوتة الحسابية والرسومات وجدول الكميات.</li>
  </ol>
  <p>التكلفة والمدة بتتحدد بعد مراجعة البيانات، وبتتكتب في الاتفاق قبل البدء.</p>
  <div class="pricing-box">
    <p>النوتة والرسومات بتتسلم لمراجعة واعتماد المصمم الإنشائي أو الاستشاري المسؤول عن المشروع حسب عقدك. الافتراضات المستخدمة مكتوبة صريحة في النوتة عشان أي مراجع يتحقق منها.</p>
  </div>
  <h2>مين اللي بيشتغل؟</h2>
  <p>م. محمود صابر — مهندس مدني بخبرة ١٢ سنة في أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي. الشغل بيتم بنفس أسلوب المكتب الفني: بيانات مكتوبة، افتراضات واضحة، ومخرجات تقدر تراجعها وتشتغل عليها.</p>
  <h2>ابعت بيانات مشروعك</h2>
  <p>أي قناة من دول توصلك:</p>
  <ul>
    <li>واتساب: <a href="{WA}" target="_blank" rel="noopener">ابعت بيانات السقف على واتساب</a> (201069609878).</li>
    <li>تليجرام: <a href="https://t.me/technical_office_ar" target="_blank" rel="noopener">t.me/technical_office_ar</a>.</li>
    <li>نموذج الموقع: <a href="../../contact/#contact-form">راسلنا من صفحة التواصل</a>.</li>
  </ul>
  <p>ابعت في أول رسالة: سمك السقف، البحر الأكبر، ارتفاع الشدة، ونوع الشدة — وكده أقدر أرد عليك بنطاق واضح بدل أسئلة متبادلة.</p>
</section>
</section>
<aside class="related"><h2>مرتبط بالخدمة</h2><ul>
  <li>خدمة: <a href="../../services/structural-design/">التصميم الإنشائي</a></li>
  <li>خدمة: <a href="../../services/shop-drawings/">الرسومات التنفيذية</a></li>
  <li>أداة مجانية: <a href="../../tools/unit-converter/">تحويل الوحدات الهندسية</a></li>
  <li>مقال: <a href="../../articles/concrete-pouring-mistakes/">أخطاء صب الخرسانة الشائعة</a></li>
  <li><a href="../../services/">كل الخدمات</a></li>
</ul></aside>
</article>
</main></div>{bt.sidebar('../../', meta)}</div>
{bt.footer('../../')}
<script src="../../assets/theme.js" defer></script>
</body></html>'''
    return head + body


def main():
    # 1) card in the services index list
    si = bt.read('services/index.html')
    if f'{SLUG}/' not in si:
        anchor = '<li><a href="structural-design/">'
        item = ('<li><a href="%s/"><strong>%s</strong></a>: حساب الأحمال وتحقّق الألواح والعروق '
                'والكمرات والعمدان، بنوتة حسابية ورسومات توزيع الشدة وجدول كميات.</li>' % (SLUG, H1))
        assert anchor in si, 'anchor missing in services/index.html'
        bt.write('services/index.html', si.replace(anchor, item + anchor, 1))
        print('services card added')

    # 2) menu dropdown «الخدمات» on every page
    n = 0
    for dp, dn, fn in os.walk('.'):
        if '.git' in dp or '_build' in dp:
            continue
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            s = bt.read(p)
            if f'services/{SLUG}/' in s or 'href="' not in s:
                continue
            m = re.search(r'(<a href="((?:\.\./)*)services/">الخدمات.*?<div class="cm-drop">)', s, re.S)
            if not m:
                continue
            link = '<a href="%sservices/%s/">حسابات الشدة المعدنية</a>' % (m.group(2), SLUG)
            bt.write(p, s[:m.end()] + link + s[m.end():])
            n += 1
    print('menu patched', n)

    # 3) the page
    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    os.makedirs(f'services/{SLUG}', exist_ok=True)
    bt.write(f'services/{SLUG}/index.html', page(meta))
    print('page bytes', os.path.getsize(f'services/{SLUG}/index.html'))

    # 4) site index + search index
    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    bt.site_index(meta)
    print('search items', bt.search_index(meta))


if __name__ == '__main__':
    main()
