#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Redesign pass: rebuild builder-home's chrome, listings and homepage in the
civilmaker-style structure (white + charcoal + one blue), keeping every existing
page, URL and calculator untouched inside.

Run from anywhere:  python3 _build/build_theme.py
"""
import os, re, json, html, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, '_build')
os.chdir(ROOT)

BASE = '/builder-home/'
SITE = 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/'
WA = 'https://wa.me/201069609878'
TG = 'https://t.me/technical_office_ar'

SECTIONS = [
    ('articles/', 'المقالات'),
    ('tools/', 'الحاسبات والأدوات'),
    ('prices/', 'أسعار المواد'),
    ('services/', 'الخدمات'),
    ('about/', 'عن المهندس'),
]

# article categories -> /sections/<slug>/ pages (slug + copy live in sections.json)
CAT_SLUG = {
    'حصر الكميات والمقايسات': 'quantity-surveying',
    'الشوب دروينج والتفصيل الإنشائي': 'shop-drawings',
    'أعمال الموقع والتنفيذ': 'site-works',
    'الجودة واستلام الموقع': 'quality-handover',
    'العقود والإدارة': 'contracts-management',
    'المستخلصات ومتابعة التكاليف': 'statements-cost-tracking',
    'المباني والتشطيبات': 'buildings-finishing',
    'أدوات': 'tools-and-calculators',
    'المكتب الفني': 'technical-office',
}

# articles whose section in the old listing was clearly wrong; moved, and reported
RECAT = {
    'apartment-finishing-cost-100m-2026': 'المباني والتشطيبات',
    'finishing-boq-template': 'المباني والتشطيبات',
    'cement-sand-aggregate-rates': 'حصر الكميات والمقايسات',
    'foundation-rebar-quantities': 'حصر الكميات والمقايسات',
    'slab-rebar-rates': 'حصر الكميات والمقايسات',
}

SECTION_META = json.load(open(os.path.join(BUILD, 'sections.json'), encoding='utf-8'))
POPULAR = json.load(open(os.path.join(BUILD, 'popular.json'), encoding='utf-8')) \
    if os.path.exists(os.path.join(BUILD, 'popular.json')) else None


def cat_slug(cat):
    return CAT_SLUG.get(cat, 'articles')


def cat_order(arts):
    out = []
    for a in arts:
        if a['cat'] not in out:
            out.append(a['cat'])
    return out

ICONS = {
    'wa': '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.2 1.2-1.7 1.2-.4 0-1 .1-3.3-.9-2.8-1.2-4.5-4-4.6-4.2-.2-.2-1.1-1.5-1.1-2.8 0-1.3.7-2 .9-2.2.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.4.6c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.1 1 2 1.3 2.3 1.4.2.1.4.1.6-.1l.8-1c.2-.2.4-.2.6-.1l2 1c.2.1.4.2.4.3.1.2.1.7-.1 1.3Z"/></svg>',
    'tg': '<svg viewBox="0 0 24 24"><path d="M21.9 4.3 19 20c-.2 1-.8 1.2-1.6.8l-4.5-3.3-2.2 2.1c-.2.2-.4.4-.9.4l.3-4.5 8.3-7.5c.4-.3-.1-.5-.6-.2L7.4 13l-4.4-1.4c-1-.3-1-1 .2-1.4l17-6.6c.8-.3 1.5.2 1.7 1.7Z"/></svg>',
    'fb': '<svg viewBox="0 0 24 24"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1V7.9c0-.9.2-1.5 1.5-1.5h1.7V3.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v2.3H7.6V13h2.7v8h3.2Z"/></svg>',
    'x': '<svg viewBox="0 0 24 24"><path d="M17.3 3h3.2l-7 8 8.2 10h-6.4l-5-6.1-5.7 6.1H1.4l7.5-8.6L1 3h6.6l4.5 5.6L17.3 3Zm-1.1 16h1.8L7.9 4.9H6L16.2 19Z"/></svg>',
    'li': '<svg viewBox="0 0 24 24"><path d="M4.9 3.5a2.4 2.4 0 1 0 0 4.8 2.4 2.4 0 0 0 0-4.8ZM2.9 9.9h4V21h-4V9.9Zm6.6 0h3.8v1.5h.1c.5-.9 1.8-1.9 3.7-1.9 3.9 0 4.6 2.5 4.6 5.8V21h-4v-5c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4V9.9Z"/></svg>',
    'mail': '<svg viewBox="0 0 24 24"><path d="M2 5.5A1.5 1.5 0 0 1 3.5 4h17A1.5 1.5 0 0 1 22 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 18.5v-13Zm2.2.5 7.8 5.6L19.8 6H4.2Z"/></svg>',
    'link': '<svg viewBox="0 0 24 24"><path d="M10.6 13.4a1 1 0 0 1 0-1.4l2.1-2.1a3 3 0 0 1 4.3 4.3l-1.6 1.6 1.4 1.4 1.6-1.6a5 5 0 0 0-7.1-7.1l-2.1 2.1a1 1 0 0 0 1.4 1.4Zm2.8-2.8a1 1 0 0 1 0 1.4l-2.1 2.1a3 3 0 0 1-4.3-4.3l1.6-1.6L7.2 6.8 5.6 8.4a5 5 0 0 0 7.1 7.1l2.1-2.1a1 1 0 0 0-1.4-1.4Z"/></svg>',
    'reddit': '<svg viewBox="0 0 24 24"><path d="M22 12a2 2 0 0 0-3.4-1.4 11 11 0 0 0-5.6-1.7l1-4.4 3.1.7a1.6 1.6 0 1 0 .3-1.4l-3.9-.9-1.3 5.9a11 11 0 0 0-5.7 1.7A2 2 0 1 0 4 14c0 .3 0 .6.1.9-.1.3-.1.6-.1.9 0 3 3.6 5.4 8 5.4s8-2.4 8-5.4c0-.3 0-.6-.1-.9A2 2 0 0 0 22 12ZM8.4 13.7a1.3 1.3 0 1 1 2.6 0 1.3 1.3 0 0 1-2.6 0Zm7 3.5c-1 .9-2.6 1.1-3.4 1.1-.8 0-2.4-.2-3.4-1.1-.2-.2-.2-.4 0-.6.2-.2.4-.2.6 0 .6.6 1.8.8 2.8.8s2.2-.2 2.8-.8c.2-.2.4-.2.6 0 .2.2.2.4 0 .6Zm-.4-2.2a1.3 1.3 0 1 1 0-2.6 1.3 1.3 0 0 1 0 2.6Z"/></svg>',
    'pin': '<svg viewBox="0 0 24 24"><path d="M12 2a9 9 0 0 0-3.3 17.4c-.1-1-.2-2.5 0-3.6l1.1-4.6s-.3-.6-.3-1.4c0-1.3.8-2.3 1.7-2.3.8 0 1.2.6 1.2 1.4 0 .8-.5 2-.8 3.2-.2 1 .5 1.7 1.4 1.7 1.7 0 2.9-2.2 2.9-4.7 0-2-1.3-3.4-3.7-3.4a4.2 4.2 0 0 0-4.4 4.2c0 .8.3 1.4.6 1.8.1.2.2.3.1.5l-.2.9c0 .2-.2.3-.4.2-1.2-.5-1.8-1.9-1.8-3.5C7 8.3 9.2 5.2 13 5.2c3 0 5 2.2 5 4.6 0 3.1-1.7 5.4-4.3 5.4-.9 0-1.7-.5-2-1l-.5 2c-.2.7-.7 1.6-1 2.1A9 9 0 1 0 12 2Z"/></svg>',
}


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)



def fix_head(head, url, title, desc, name=None):
    """The head was copied from articles/index.html; give the page its own title,
    description, canonical and social tags instead of inheriting the articles ones."""
    full = title + ' | المكتب الفني بالعربي'
    def rep(pat, repl):
        nonlocal head
        new, n = re.subn(pat, lambda m: repl, head, count=1)
        if n:
            head = new
    rep(r'<title>[^<]*</title>', f'<title>{html.escape(full)}</title>')
    rep(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">')
    rep(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    rep(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(full)}">')
    rep(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">')
    rep(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">')
    rep(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{html.escape(full)}">')
    rep(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{html.escape(desc)}">')
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', head, re.S)
    if m:
        try:
            data = json.loads(m.group(2))
        except Exception:
            data = None
        if isinstance(data, dict):
            data['url'] = url
            if name:
                data['name'] = name
            head = head[:m.start(2)] + json.dumps(data, ensure_ascii=False) + head[m.end(2):]
    return head


def is_stub(txt):
    return 'http-equiv="refresh"' in txt[:3000]


def depth_prefix(path):
    d = os.path.dirname(path)
    if not d:
        return ''
    return '../' * (d.count('/') + 1)


# --------------------------------------------------------------------- meta
def collect_meta():
    mp = os.path.join(BUILD, 'meta.json')
    cats = {}
    old = read('articles/index.html') if os.path.exists('articles/index.html') else ''
    if 'cat-title' in old:
        cur = None
        for m in re.finditer(r'<h2 class="cat-title"[^>]*>(.*?)</h2>|<a class="card" href="([^"/]+)/"', old, re.S):
            if m.group(1):
                cur = html.unescape(re.sub('<[^>]+>', '', m.group(1))).strip()
            elif m.group(2) and cur:
                cats[m.group(2)] = cur
    if os.path.exists(mp):
        saved = json.load(open(mp, encoding='utf-8'))
        for k, v in saved.get('cats', {}).items():
            cats.setdefault(k, v)
    # redesign listing: slug -> section chip straight from the rendered cards
    for m in re.finditer(r'<a class="cm-card"(.*?)</a>', old, re.S):
        hh = re.search(r'href="([^"/]+)/"', m.group(1))
        cc = re.search(r'<span class="cm-chip">([^<]*)</span>', m.group(1))
        if hh and cc:
            cats.setdefault(hh.group(1), html.unescape(cc.group(1)))

    arts = []
    for slug in sorted(os.listdir('articles')):
        p = f'articles/{slug}/index.html'
        if not os.path.exists(p):
            continue
        t = read(p)
        if is_stub(t):
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        if not h1:
            continue
        title = html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip()
        desc = re.search(r'<meta name="description" content="([^"]*)"', t)
        desc = html.unescape(desc.group(1)).strip() if desc else ''
        date = (re.search(r'بتاريخ\s*(?:<[^>]+>\s*)?(\d{4}-\d{2}-\d{2})', t)
                or re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"', t))
        date = date.group(1) if date else '2026-01-01'
        kw = re.search(r'<span class="art-keyword">(.*?)</span>', t, re.S)
        kw = html.unescape(re.sub('<[^>]+>', '', kw.group(1))).strip() if kw else ''
        rt = re.search(r'وقت القراءة:\s*([^·<]+)', t)
        rt = html.unescape(rt.group(1)).strip() if rt else ''
        og = f'assets/og/articles-{slug}.png'
        arts.append({
            'slug': slug, 'title': title, 'desc': desc, 'date': date,
            'cat': cats.get(slug, kw or 'مقالات'), 'kw': kw, 'read': rt,
            'cover': f'assets/cover/articles-{slug}.webp' if os.path.exists(og) else 'assets/cover/site.webp',
        })
    for a in arts:
        if a['slug'] in RECAT:
            a['cat'] = RECAT[a['slug']]
    arts.sort(key=lambda a: a['date'], reverse=True)

    tools = []
    named = {}
    if os.path.exists('tools/index.html'):
        ti = read('tools/index.html')
        for href, name in re.findall(r'<h2><a href="([a-z0-9-]+)/">(.*?)</a></h2>', ti, re.S):
            named[href] = html.unescape(re.sub('<[^>]+>', '', name)).strip()
    for slug in sorted(os.listdir('tools')):
        p = f'tools/{slug}/index.html'
        if not os.path.exists(p):
            continue
        t = read(p)
        if is_stub(t):
            continue
        if slug in named:
            title = named[slug]
        else:
            h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
            title = html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip() if h1 else slug
        tools.append({'slug': slug, 'title': title})

    meta = {'cats': cats, 'articles': arts, 'tools': tools}
    write(mp, json.dumps(meta, ensure_ascii=False, indent=1))
    return meta


def make_covers(meta):
    from PIL import Image
    os.makedirs('assets/cover', exist_ok=True)
    made = 0
    srcs = [('assets/og-image.png', 'assets/cover/site.webp')]
    # article covers come from _build/covers.py (generated Arabic cards); never overwrite them

    for slug in os.listdir('tools'):
        og = f'assets/og/tools-{slug}.png'
        if os.path.exists(og):
            srcs.append((og, f'assets/cover/tools-{slug}.webp'))
    for slug in os.listdir('services'):
        og = f'assets/og/services-{slug}.png'
        if os.path.exists(og):
            srcs.append((og, f'assets/cover/services-{slug}.webp'))
    # أغلفة مصوّرة (Google Flow + هوك بالكود) — متتكتبش عليها من هنا
    PHOTO_COVERS = {
        'tools-apartment-finishing-cost.webp', 'tools-payment-certificate-calculator.webp',
        'services-quantity-surveying.webp', 'services-shop-drawings.webp',
        'services-consultation.webp', 'services-structural-design.webp',
    }
    srcs = [(s, d) for s, d in srcs if os.path.basename(d) not in PHOTO_COVERS]
    for src, dst in srcs:
        if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
            continue
        try:
            im = Image.open(src).convert('RGB')
            w, h = im.size
            tw = 720
            im = im.resize((tw, max(1, round(h * tw / w))), Image.LANCZOS)
            if im.size[1] > 405:
                top = max(0, (im.size[1] - 405) // 2)
                im = im.crop((0, top, tw, top + 405))
            im.save(dst, 'WEBP', quality=80, method=4)
            made += 1
        except Exception as e:
            print('cover fail', src, e)
    return made


# ------------------------------------------------------------------ chrome
def dropdown_links(prefix, items):
    return ''.join(f'<a href="{prefix}{u}">{html.escape(n)}</a>' for u, n in items)


def chrome(prefix, active, meta):
    arts = meta['articles']
    latest = arts[0]
    cats = [(f'sections/{cat_slug(c)}/', c) for c in cat_order(arts)]
    by_slug = {t['slug']: t['title'] for t in meta.get('tools', [])}
    tools_drop = [(f'tools/{s}/', by_slug.get(s, s)) for s in
                  ['slab-reinforcement-calculator', 'apartment-finishing-cost',
                   'payment-certificate-calculator', 'concrete-price-calculator',
                   'excavation-calculator', 'pdf-to-excel'] if s in by_slug]
    svc_drop = [(f'services/{s}/', n) for s, n in [
        ('quantity-surveying', 'حصر الكميات وتفصيل الأسعار'),
        ('shop-drawings', 'الرسومات التنفيذية'),
        ('consultation', 'الاستشارة الفنية'),
        ('structural-design', 'التصميم الإنشائي')]]

    caret = '<svg viewBox="0 0 24 24"><path d="M12 16 4 8h16l-8 8Z"/></svg>'
    menu = []
    for url, name in SECTIONS:
        cls = ' active' if active == url.strip('/') else ''
        drop = ''
        if url == 'articles/':
            drop = f'<div class="cm-drop">{dropdown_links(prefix, cats)}</div>'
        elif url == 'tools/':
            drop = f'<div class="cm-drop">{dropdown_links(prefix, tools_drop)}</div>'
        elif url == 'services/':
            drop = f'<div class="cm-drop">{dropdown_links(prefix, svc_drop)}</div>'
        arrow = caret if drop else ''
        menu.append(f'<div class="cm-item{cls}"><a href="{prefix}{url}">{html.escape(name)}{arrow}</a>{drop}</div>')

    return f'''<div class="cm-topbar">
  <div class="cm-topbar-in">
    <time class="cm-date" id="cmDate">المكتب الفني بالعربي</time>
    <div class="cm-utility">
      <a href="{prefix}about/">عن المدونة</a>
      <a href="{prefix}privacy/">سياسة الخصوصية</a>
      <a href="{prefix}terms/">اتفاقية الاستخدام</a>
      <a href="{prefix}site-index/">فهرس الموقع</a>
      <a href="{prefix}contact/">راسلنا</a>
    </div>
    <div class="cm-social">
      <a href="{WA}" target="_blank" rel="noopener" aria-label="واتساب">{ICONS['wa']}</a>
      <a href="{TG}" target="_blank" rel="noopener" aria-label="تيليجرام">{ICONS['tg']}</a>
    </div>
  </div>
</div>
<header class="cm-brand">
  <a class="cm-logo" href="{prefix}">
    <img src="{prefix}assets/icon-192.png" alt="المكتب الفني بالعربي" width="58" height="58">
    <span class="cm-logo-txt"><strong>المكتب الفني بالعربي</strong><em>م. محمود صابر · مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي</em></span>
  </a>
</header>
<div class="cm-menubar site-nav">
  <div class="cm-menubar-in">
    <a class="cm-home-btn" href="{prefix}">الرئيسية</a>
    <nav class="cm-menu" id="cmMenu" aria-label="التنقل الرئيسي">{''.join(menu)}</nav>
    <div class="cm-tools">
      <form class="cm-search" data-index="{prefix}search-index.json" action="{prefix}site-index/" method="get" role="search">
        <input type="search" name="q" placeholder="ابحث في الموقع" aria-label="ابحث في الموقع">
        <button type="submit" aria-label="بحث"><svg viewBox="0 0 24 24"><path d="M10 2a8 8 0 1 1-5 14.3l-3 3-1.4-1.4 3-3A8 8 0 0 1 10 2Zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12Z"/></svg></button>
      </form>
      <button type="button" class="cm-dark" id="cmDark" aria-label="الوضع الليلي" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9Z"/></svg></button>
      <button type="button" class="cm-burger" id="cmBurger" aria-label="القائمة" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
</div>
<div class="cm-ticker">
  <div class="cm-ticker-in">
    <span class="cm-ticker-lbl">المواضيـع الجـديـدة</span>
    <a href="{prefix}articles/{latest['slug']}/">{html.escape(latest['title'])}</a>
    <time>{latest['date']}</time>
  </div>
</div>'''


def sidebar(prefix, meta):
    arts = meta['articles']
    latest = arts[0]
    picks = [a for a in arts if a['slug'] in (
        'what-is-boq', 'make-boq-from-scratch', 'statement-mistakes',
        'plaster-acceptance-checklist', 'concrete-price-analysis')] or arts[1:6]

    def poplist(items):
        return '<ol class="cm-pop">' + ''.join(
            f'<li><a href="{prefix}articles/{a["slug"]}/">{html.escape(a["title"])}</a></li>' for a in items
        ) + '</ol>'

    order = cat_order(arts)
    counts = {c: sum(1 for a in arts if a['cat'] == c) for c in order}
    cat_links = ''.join(
        f'<li><a href="{prefix}sections/{cat_slug(c)}/"><span>{html.escape(c)}</span><b>{counts[c]}</b></a></li>'
        for c in order)

    return f'''<aside class="cm-sidebar">
  <div class="cm-widget cm-follow">
    <a class="cm-follow-btn wa" href="{WA}" target="_blank" rel="noopener">{ICONS['wa']} واتساب</a>
    <a class="cm-follow-btn tg" href="{TG}" target="_blank" rel="noopener">{ICONS['tg']} تيليجرام</a>
  </div>
  <a class="cm-widget cm-feat" href="{prefix}articles/{latest['slug']}/">
    <img src="{prefix}{latest['cover']}" alt="{html.escape(latest['title'])}" width="720" height="405" loading="lazy">
    <div class="cm-feat-b"><span>{html.escape(latest['cat'])}</span><h3>{html.escape(latest['title'])}</h3></div>
  </a>
  {popular_widget(prefix)}
  <div class="cm-widget cm-tabs">
    <div class="cm-tabbtns" role="tablist">
      <button type="button" data-tab="latest" aria-selected="true" role="tab">آخر المقالات</button>
      <button type="button" data-tab="picks" aria-selected="false" role="tab">مقالات مختارة</button>
    </div>
    <div class="cm-tabpanel on" data-panel="latest">{poplist(arts[:4])}</div>
    <div class="cm-tabpanel" data-panel="picks">{poplist(picks[:4])}</div>
  </div>
  <div class="cm-widget">
    <h3 class="cm-w-title">الأقسام</h3>
    <ul class="cm-cats">{cat_links}</ul>
  </div>
  <div class="cm-widget cm-about">
    <img src="{prefix}assets/icon-192.png" alt="المكتب الفني بالعربي" width="52" height="52" loading="lazy">
    <p>موقع عملي للمكتب الفني والمقاول: حاسبات كميات وتشطيبات، أسعار مواد بمصدر وتاريخ، ومقالات من الشغل اليومي. م. محمود صابر، مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي.</p>
    <div class="cm-social">
      <a href="{WA}" target="_blank" rel="noopener" aria-label="واتساب">{ICONS['wa']}</a>
      <a href="{TG}" target="_blank" rel="noopener" aria-label="تيليجرام">{ICONS['tg']}</a>
      <a href="{prefix}contact/" aria-label="راسلنا">{ICONS['mail']}</a>
    </div>
  </div>
</aside>'''


STORE_BLOCK = '''<section class="cm-store" aria-label="منظومات إكسل جاهزة للمكتب الفني" style="max-width:1100px;margin:30px auto;padding:24px 18px;border:1px solid var(--cm-line,#e4e5ec);border-radius:14px;background:var(--cm-soft,#f5f6fa);text-align:center">
  <h2 style="margin:0 0 10px;font-size:1.15rem">منظومات إكسل جاهزة للمكتب الفني</h2>
  <p style="margin:0 0 16px;line-height:1.9;font-size:.95rem">مستخلصات شهرية، مقايسات، حصر كميات، وتشطيبات — ملفات إكسل بتشتغل فورًا. فيه نسخة مجانية تبدأ بيها.</p>
  <p style="margin:0;display:flex;gap:10px;flex-wrap:wrap;justify-content:center;align-items:center">
    <a class="cm-btn" href="https://productivityhabitpro.gumroad.com/l/mohandes-plus-v2" target="_blank" rel="noopener">شوف المنظومات</a>
    <a class="cm-btn" style="background:transparent;color:var(--cm-blue,#255ff4);border:1px solid currentColor" href="https://productivityhabitpro.gumroad.com/l/buqllr" target="_blank" rel="noopener">جرّب النسخة المجانية</a>
  </p>
  <p style="margin:14px 0 0;font-size:.8rem;opacity:.75">الأسعار بالدولار على المتجر، والدفع آمن عبر جمرود.</p>
</section>
'''


def footer(prefix):
    return STORE_BLOCK + f'''<footer class="cm-footer">
  <div class="cm-footer-in">
    <div>
      <div class="cm-footer-brand">
        <img src="{prefix}assets/icon-192.png" alt="" width="40" height="40" loading="lazy">
        <div><strong>المكتب الفني بالعربي</strong><span>م. محمود صابر · مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي</span></div>
      </div>
      <p>حاسبات كميات وتشطيبات ومستخلصات مجانية، وأسعار حديد وأسمنت بمصدر وتاريخ كل رقم، ومقالات عملية في أعمال المكتب الفني من م. محمود صابر.</p>
    </div>
    <div>
      <h3>أقسام الموقع</h3>
      <ul>{''.join(f'<li><a href="{prefix}{u}">{n}</a></li>' for u, n in SECTIONS)}</ul>
    </div>
    <div>
      <h3>تواصل</h3>
      <ul>
        <li><a href="{WA}" target="_blank" rel="noopener">واتساب: 01069609878</a></li>
        <li><a href="{TG}" target="_blank" rel="noopener">قناة تيليجرام</a></li>
        <li><a href="{prefix}contact/">صفحة التواصل</a></li>
        <li><a href="{prefix}quote/">اطلب مقايسة</a></li>
      </ul>
    </div>
  </div>
  <div class="cm-footer-bottom">
    <div>
      <a href="{prefix}">الرئيسية</a>
      <a href="{prefix}articles/">المقالات</a>
      <a href="{prefix}tools/">الحاسبات</a>
      <a href="{prefix}prices/">الأسعار</a>
      <a href="{prefix}services/">الخدمات</a>
      <a href="{prefix}site-index/">فهرس الموقع</a>
      <a href="{prefix}privacy/">سياسة الخصوصية</a>
      <a href="{prefix}terms/">اتفاقية الاستخدام</a>
      <a href="{prefix}contact/">راسلنا</a>
    </div>
  </div>
</footer>'''


# ---------------------------------------------------------------- transform
NAV_RE = re.compile(r'<nav class="site-nav"[^>]*>.*?</nav>', re.S)
# التصميم الحالي: التنقل داخل <div class="cm-menubar site-nav">، والتيكر بلوك مستقل بعده
MENUBAR_RE = re.compile(r'<div class="cm-menubar site-nav">[\s\S]*?\n</div>', re.S)
TICK_RE = re.compile(r'<div class="cm-ticker">[\s\S]*?\n</div>', re.S)
SLIDER_RE = re.compile(r'<div class="cm-slider-wrap">[\s\S]*?</div>\s*</div>', re.S)
FOOT_RE = re.compile(r'<footer[^>]*>.*?</footer>', re.S)


def add_toc_and_share(txt, prefix, canonical, slug):
    art = re.search(r'<article>.*?</article>', txt, re.S)
    if not art:
        return txt
    body = art.group(0)
    heads = list(re.finditer(r'<h2([^>]*)>(.*?)</h2>', body, re.S))
    if len(heads) < 3:
        return txt
    new_body = body
    toc = []
    for i, m in enumerate(heads, 1):
        label = html.unescape(re.sub('<[^>]+>', '', m.group(2))).strip()
        toc.append(f'<li><a href="#cm-s{i}">{html.escape(label)}</a></li>')
        attrs = m.group(1)
        if 'id=' not in attrs:
            new_body = new_body.replace(m.group(0), f'<h2 id="cm-s{i}"{attrs}>{m.group(2)}</h2>', 1)
    toc_html = ('<nav class="cm-toc" aria-label="محتويات المقال"><h2>محتويات المقال</h2><ol>'
                + ''.join(toc) + '</ol></nav>')
    # insert the contents list right after the article header (title + intro)
    new_body = re.sub(r'</header>', '</header>\n' + toc_html, new_body, count=1)

    u = html.escape(canonical, quote=True)
    title = html.escape(slug, quote=True)
    share = f'''<div class="cm-share">
  <h2>شارك المقال</h2>
  <div class="cm-share-in">
    <a href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener" aria-label="فيسبوك">{ICONS['fb']}</a>
    <a href="https://twitter.com/intent/tweet?url={u}" target="_blank" rel="noopener" aria-label="إكس">{ICONS['x']}</a>
    <a href="https://wa.me/?text={u}" target="_blank" rel="noopener" aria-label="واتساب">{ICONS['wa']}</a>
    <a href="https://t.me/share/url?url={u}" target="_blank" rel="noopener" aria-label="تيليجرام">{ICONS['tg']}</a>
    <a href="https://www.linkedin.com/sharing/share-offsite/?url={u}" target="_blank" rel="noopener" aria-label="لينكدإن">{ICONS['li']}</a>
    <a href="https://www.reddit.com/submit?url={u}" target="_blank" rel="noopener" aria-label="ريديت">{ICONS['reddit']}</a>
    <a href="https://pinterest.com/pin/create/button/?url={u}" target="_blank" rel="noopener" aria-label="بينترست">{ICONS['pin']}</a>
    <a href="mailto:?body={u}" aria-label="بريد">{ICONS['mail']}</a>
    <button type="button" aria-label="نسخ الرابط" onclick="navigator.clipboard&&navigator.clipboard.writeText(location.href);this.setAttribute('aria-pressed','true')">{ICONS['link']}</button>
  </div>
</div>'''
    new_body = new_body.replace('</article>', share + '\n</article>', 1)
    return txt.replace(body, new_body, 1)


def cover_for(href, meta):
    """map a site-relative link to a cover webp that exists"""
    slug = href.strip('/').replace('/', '-')
    p = f'assets/cover/{slug}.webp'
    return p if os.path.exists(p) else 'assets/cover/site.webp'


def transform(path, meta, stats):
    txt = read(path)
    if is_stub(txt):
        stats['stub'] += 1
        return
    orig = txt
    prefix = BASE if path == '404.html' else depth_prefix(path)
    parts = path.split('/')
    active = parts[0] if len(parts) > 1 else ''
    if active not in ('articles', 'tools', 'prices', 'services', 'about'):
        active = ''

    txt, n = NAV_RE.subn(chrome(prefix, active, meta), txt, count=1)
    if not n:
        stats['no-nav'] += 1
        # التصميم الحالي: القائمة مبنية داخل <div class="cm-menubar site-nav"> وبتتظبط
        # لكل صفحة عند توليدها، فمش بنعيد بناءها هنا (ده هيستبدل قائمة الأدوات المنسقة).
        # اللي لازم يتحدث مع كل مقال جديد هو التيكر، فبنعمله من meta (أحدث مقال).
        if not MENUBAR_RE.search(txt):
            return
        latest = meta['articles'][0]
        tick = ('<div class="cm-ticker">\n  <div class="cm-ticker-in">\n'
                '    <span class="cm-ticker-lbl">المواضيـع الجـديـدة</span>\n'
                f'    <a href="{prefix}articles/{latest["slug"]}/">{html.escape(latest["title"])}</a>\n'
                f'    <time>{latest["date"]}</time>\n  </div>\n</div>')
        txt2, nt = TICK_RE.subn(tick, txt, count=1)
        if nt and txt2 != txt:
            stats['ticker'] += 1
        if path == 'index.html':
            txt3, ns = SLIDER_RE.subn(slider_html(meta), txt2, count=1)
            if ns and txt3 != txt2:
                txt2 = txt3
                stats['slider'] += 1
        if txt2 != txt:
            write(path, txt2)
        return
    txt = FOOT_RE.sub(footer(prefix), txt, count=1)
    txt = txt.replace('<script src="assets/nav.js" defer></script>', '')
    txt = txt.replace('<script src="../assets/nav.js" defer></script>', '')
    txt = txt.replace('<script src="../../assets/nav.js" defer></script>', '')

    # article pages: contents list + share row
    if path.startswith('articles/') and path.count('/') == 2:
        slug = parts[1]
        canonical = SITE + f'articles/{slug}/'
        txt = add_toc_and_share(txt, prefix, canonical, slug)

    # two-column shell
    if '<main class="article-wrap">' in txt and path != 'articles/index.html':
        txt = txt.replace('<main class="article-wrap">',
                          f'<div class="cm-layout"><div class="cm-main"><main class="article-wrap">', 1)
        txt = txt.replace('</main>', f'</main></div>{sidebar(prefix, meta)}</div>', 1)
    elif path == 'index.html':
        txt = txt.replace('<main>', f'<div class="cm-layout"><div class="cm-main"><main>', 1)
        txt = txt.replace('</main>', f'</main></div>{sidebar(prefix, meta)}</div>', 1)
        txt = home_extras(txt, prefix, meta)

    if '<link rel="stylesheet" href="assets/theme.css">' not in txt and 'assets/theme.css' not in txt:
        txt = txt.replace('</head>', f'<link rel="stylesheet" href="{prefix}assets/theme.css">\n</head>', 1)
    if 'assets/theme.js' not in txt:
        txt = txt.replace('</body>', f'<script src="{prefix}assets/theme.js" defer></script>\n</body>', 1)

    if txt != orig:
        write(path, txt)
        stats['pages'] += 1


def slider_html(meta):
    arts = meta['articles']
    slide = ''.join(f'''<a class="cm-card" href="articles/{a['slug']}/">
  <span class="cm-card-media"><img src="{a['cover']}" alt="{html.escape(a['title'])}" width="720" height="405" {'loading="lazy"' if i else ''}><span class="cm-chip">{html.escape(a['cat'])}</span></span>
  <span class="cm-card-b"><h2>{html.escape(a['title'])}</h2>
  <span class="cm-meta"><span class="cm-ava">م</span>{a['date']}{(' · ' + a['read']) if a['read'] else ''}</span>
  <p>{html.escape(a['desc'][:140])}</p><span class="cm-btn">قراءة المزيد</span></span></a>''' for i, a in enumerate(arts[:4]))

    slider = f'''<div class="cm-slider-wrap">
  <div class="cm-slider" id="cmSlider">{slide}</div>
  <div class="cm-slider-nav">
    <button type="button" data-slider="#cmSlider" data-dir="prev" aria-label="السابق"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8 1.6-1.6L10.2 12l6.4-6.4Z"/></svg></button>
    <button type="button" data-slider="#cmSlider" data-dir="next" aria-label="التالي"><svg viewBox="0 0 24 24"><path d="M9 4 7.4 5.6 13.8 12l-6.4 6.4L9 20l8-8Z"/></svg></button>
  </div>
</div>'''
    return slider


def home_extras(txt, prefix, meta):
    txt = txt.replace('<main>', '<main>' + slider_html(meta), 1)

    # cover images inside the existing home cards
    def a_card(m):
        href = m.group(1)
        cov = cover_for(href, meta)
        return f'<a class="home-card" href="{href}"><img class="cm-cover" src="{cov}" alt="" loading="lazy" width="720" height="405">'

    txt = re.sub(r'<a class="home-card" href="([^"]+)">', a_card, txt)

    def d_card(m):
        start = m.end()
        nxt = txt[start:start + 600]
        href = re.search(r'href="(services/[^"]+/)"', nxt)
        if not href:
            return m.group(0)
        cov = cover_for(href.group(1), meta)
        return m.group(0) + f'<img class="cm-cover" src="{cov}" alt="" loading="lazy" width="720" height="405">'

    txt = re.sub(r'<div class="home-card">', d_card, txt)
    return txt


# ------------------------------------------------------------- new listings
# ------------------------------------------------------- sidebar: most viewed
def popular_widget(prefix):
    """Real page views from counter.dev (snapshot in _build/popular.json).
    Falls back to hand-picked articles until a snapshot exists."""
    if not POPULAR or len(POPULAR.get('items', [])) < 3:
        return ''
    rows = []
    for it in POPULAR['items'][:5]:
        path = it['path']
        page = path + 'index.html' if path else 'index.html'
        if not os.path.exists(page):
            continue
        title = None
        if path.startswith('articles/'):
            for a in META_CACHE['articles']:
                if a['slug'] == path.strip('/').split('/')[-1]:
                    title = a['title']
        if not title:
            t = read(page)
            m = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
            title = html.unescape(re.sub('<[^>]+>', '', m.group(1))).strip() if m else path
        rows.append((path, title, it['views']))
    if len(rows) < 3:
        return ''
    items = ''.join(
        f'<li><a href="{prefix}{p}">{html.escape(t)}</a><b>{v}</b></li>' for p, t, v in rows)
    return (f'<div class="cm-widget"><h3 class="cm-w-title">الأكثر زيارة</h3>'
            f'<ol class="cm-pop cm-pop-views">{items}</ol>'
            f'<p class="cm-note">زيارات آخر ٧ أيام من counter.dev حتى {POPULAR.get("_read_at", "")}</p></div>')


# ------------------------------------------------------------ section pages
def sections_page(slug, meta):
    prefix = '../../'
    key = None
    for c, sl in CAT_SLUG.items():
        if sl == slug:
            key = c
    if not key:
        return
    info = SECTION_META[slug]
    arts = [a for a in meta['articles'] if a['cat'] == key]
    cards = ''.join(f'''<a class="cm-card" href="{prefix}articles/{a['slug']}/">
  <span class="cm-card-media"><img src="{prefix}{a['cover']}" alt="{html.escape(a['title'])}" width="720" height="405" loading="lazy"><span class="cm-chip">{html.escape(a['cat'])}</span></span>
  <span class="cm-card-b"><h2>{html.escape(a['title'])}</h2>
  <span class="cm-meta"><span class="cm-ava">م</span>{a['date']}{(' · ' + a['read']) if a['read'] else ''}</span>
  <p>{html.escape(a['desc'])}</p>
  <span class="cm-btn">قراءة المزيد</span></span>
</a>''' for a in arts)
    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    # this page sits two levels deep; the head was copied from a one-level page
    head = head.replace('"../assets/', '"../../assets/').replace("'../assets/", "'../../assets/")
    head = fix_head(head, f'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/sections/{slug}/',
                    info.get('seo', info['title']), info['desc'], info['title'])
    page = f'''{head}<body>
{chrome(prefix, 'articles', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="{prefix}">الرئيسية</a> <span>/</span> <a href="{prefix}articles/">المقالات</a> <span>/</span> <span>{html.escape(info['title'])}</span></nav>
<header class="art-header">
  <span class="art-keyword">قسم</span>
  <h1>{html.escape(info['title'])}</h1>
  <p class="art-intro">{html.escape(info['desc'])}</p>
  <p class="cm-sectionmeta">{len(arts)} مقالًا · مرتبة بالأحدث</p>
</header>
<div class="cm-cards">{cards}</div>
</main></div>{sidebar(prefix, meta)}</div>
{footer(prefix)}
<script src="{prefix}assets/theme.js" defer></script>
</body></html>'''
    write(f'sections/{slug}/index.html', page)


def search_index(meta):
    items = []
    for a in meta['articles']:
        items.append({'t': a['title'], 'u': f"articles/{a['slug']}/", 'c': a['cat'], 'k': 'مقال'})
    for t in meta.get('tools', []):
        items.append({'t': t['title'], 'u': f"tools/{t['slug']}/", 'c': 'أدوات وحاسبات', 'k': 'أداة'})
    for slug in sorted(os.listdir('services')):
        if not os.path.exists(f'services/{slug}/index.html'):
            continue
        t = read(f'services/{slug}/index.html')
        m = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        if m:
            items.append({'t': html.unescape(re.sub('<[^>]+>', '', m.group(1))).strip(),
                          'u': f'services/{slug}/', 'c': 'خدمات', 'k': 'خدمة'})
    for slug, info in SECTION_META.items():
        items.append({'t': info['title'], 'u': f'sections/{slug}/', 'c': 'أقسام الموقع', 'k': 'قسم'})
    for u, t in [('prices/', 'أسعار الحديد والأسمنت'), ('articles/', 'كل المقالات'),
                 ('tools/', 'كل الحاسبات'), ('services/', 'الخدمات'),
                 ('about/', 'عن المهندس'), ('contact/', 'تواصل معنا'),
                 ('quote/', 'اطلب مقايسة'), ('site-index/', 'فهرس الموقع')]:
        items.append({'t': t, 'u': u, 'c': 'صفحات الموقع', 'k': 'صفحة'})
    write('search-index.json', json.dumps({'items': items}, ensure_ascii=False, separators=(',', ':')))
    return len(items)


# ------------------------------------------------------------- job title pass
TITLE_NEW = 'مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي'


def unify_titles():
    rules = [
        ('مهندس مدني · خبير أعمال المكتب الفني وإدارة المشاريع والتحول الرقمي', TITLE_NEW),
        ('مهندس مدني ومدير مكتب فني', TITLE_NEW),
        ('م. محمود صابر · مدير مكتب فني', 'م. محمود صابر · ' + TITLE_NEW),
        ('"jobTitle": "مدير مكتب فني"', '"jobTitle": "%s"' % TITLE_NEW),
    ]
    n = 0
    for dp, dn, fn in os.walk('.'):
        if '.git' in dp or '_build' in dp:
            continue
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            s = read(p)
            s2 = s
            for a, b in rules:
                s2 = s2.replace(a, b)
            if s2 != s:
                write(p, s2)
                n += 1
    return n


def articles_index(meta):
    prefix = '../'
    arts = meta['articles']
    cards = []
    for i, a in enumerate(arts):
        hidden = ' data-hidden="1"' if i >= 6 else ''
        cards.append(f'''<a class="cm-card" data-cat="{cat_slug(a['cat'])}" data-t="{html.escape(a['title'])}" href="{a['slug']}/"{hidden}>
  <span class="cm-card-media"><img src="{prefix}{a['cover']}" alt="{html.escape(a['title'])}" width="720" height="405" {'loading="lazy"' if i >= 2 else ''}><span class="cm-chip">{html.escape(a['cat'])}</span></span>
  <span class="cm-card-b"><h2>{html.escape(a['title'])}</h2>
  <span class="cm-meta"><span class="cm-ava">م</span>{a['date']}{(' · ' + a['read']) if a['read'] else ''}</span>
  <p>{html.escape(a['desc'])}</p>
  <span class="cm-btn">قراءة المزيد</span></span>
</a>''')
    order = cat_order(arts)
    counts = {c: sum(1 for a in arts if a['cat'] == c) for c in order}
    secgrid = ''.join(
        f'<a class="cm-seccard" href="{prefix}sections/{cat_slug(c)}/">'
        f'<strong>{html.escape(c)}</strong><span>{counts[c]} مقالًا</span></a>' for c in order)

    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    if 'assets/theme.css' not in head:
        head = head.replace('</head>', f'<link rel="stylesheet" href="{prefix}assets/theme.css">\n</head>')
    head = fix_head(head, 'https://mahmoudsaberabdelaleem-bit.github.io/builder-home/site-index/',
                    'فهرس الموقع: كل الصفحات والمقالات',
                    'كل صفحات الموقع في مكان واحد: المقالات والحاسبات والأسعار والخدمات، مع بحث سريع للتصفية.',
                    'فهرس الموقع')

    page = f'''{head}<body>
{chrome(prefix, 'articles', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="{prefix}">الرئيسية</a> <span>/</span> <span>المقالات</span></nav>
<header class="art-header">
  <span class="art-keyword">المقالات</span>
  <h1>مقالات هندسية</h1>
  <p class="art-intro">مقالات عملية في المقايسات وجداول الكميات والمستخلصات وعمل المكتب الفني، مكتوبة من الشغل اليومي الفعلي في شركات المقاولات. الأحدث أولًا.</p>
</header>
<div class="cm-filter">
  <input type="search" id="cmListFilter" placeholder="فلتر مقالات القسم بالكتابة…" aria-label="فلترة المقالات">
  <span id="cmListCount"></span>
</div>
<div class="cm-cards" id="cmCards">{''.join(cards)}</div>
<p class="cm-more-wrap"><button type="button" class="cm-more" data-target=".cm-card" data-step="6" data-scope="#cmCards">المزيد من المشاركات</button></p>
<section class="cm-catindex">
<h2 class="cat-title" style="margin-top:30px">الأقسام</h2>
<div class="cm-secgrid">{secgrid}</div>
</section>
</main></div>{sidebar(prefix, meta)}</div>
{footer(prefix)}
<script src="{prefix}assets/theme.js" defer></script>
</body></html>'''
    write('articles/index.html', page)


def site_index(meta):
    prefix = '../'
    arts = meta['articles']
    tools = []
    for slug in sorted(os.listdir('tools')):
        p = f'tools/{slug}/index.html'
        if not os.path.exists(p):
            continue
        t = read(p)
        if is_stub(t):
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        title = html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip() if h1 else slug.replace('-', ' ')
        tools.append((f'tools/{slug}/', title))
    services = []
    for slug in sorted(os.listdir('services')):
        p = f'services/{slug}/index.html'
        if not os.path.exists(p):
            continue
        t = read(p)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        title = html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip() if h1 else slug.replace('-', ' ')
        services.append((f'services/{slug}/', title))
    pages = [('', 'الرئيسية'), ('articles/', 'المقالات'), ('tools/', 'الحاسبات والأدوات'),
             ('prices/', 'أسعار مواد البناء'), ('services/', 'الخدمات'), ('about/', 'عن المهندس'),
             ('contact/', 'تواصل معنا'), ('quote/', 'اطلب مقايسة'), ('sample/', 'نموذج عمل'),
             ('privacy/', 'سياسة الخصوصية'), ('terms/', 'اتفاقية الاستخدام'), ('site-index/', 'فهرس الموقع')]

    def ul(items):
        return '<ul class="cm-idx">' + ''.join(
            f'<li><a href="{prefix}{u}">{html.escape(t)}</a></li>' for u, t in items) + '</ul>'

    artlinks = [(f'articles/{a["slug"]}/', a['title']) for a in arts]
    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    if 'assets/theme.css' not in head:
        head = head.replace('</head>', f'<link rel="stylesheet" href="{prefix}assets/theme.css">\n</head>')
    page = f'''{head}<body>
{chrome(prefix, '', meta)}
<div class="cm-layout"><div class="cm-main"><main class="article-wrap">
<nav class="breadcrumb" aria-label="مسار التصفح"><a href="{prefix}">الرئيسية</a> <span>/</span> <span>فهرس الموقع</span></nav>
<header class="art-header">
  <span class="art-keyword">فهرس الموقع</span>
  <h1>فهرس الموقع</h1>
  <p class="art-intro">كل صفحات الموقع في مكان واحد: المقالات والحاسبات والأسعار والخدمات. اكتب كلمة في البحث تحت لتصفية القائمة.</p>
</header>
<div class="cm-idxsearch">
  <input type="search" id="cmIndexQ" placeholder="ابحث في فهرس الموقع…" aria-label="ابحث في فهرس الموقع">
  <span id="cmIndexCount"></span>
</div>
<ul id="cmIndexList" class="cm-idx">
{''.join(f'<li><a href="{prefix}{u}">{html.escape(t)}</a></li>' for u, t in (artlinks + tools + services + pages))}
</ul>
<h2 class="cat-title">بالأقسام</h2>
<h3 class="cm-idxh">المقالات ({len(artlinks)})</h3>{ul(artlinks)}
<h3 class="cm-idxh">الحاسبات والأدوات ({len(tools)})</h3>{ul(tools)}
<h3 class="cm-idxh">الخدمات ({len(services)})</h3>{ul(services)}
<h3 class="cm-idxh">صفحات الموقع</h3>{ul(pages)}
</main></div>{sidebar(prefix, meta)}</div>
{footer(prefix)}
<script src="{prefix}assets/theme.js" defer></script>
</body></html>'''
    write('site-index/index.html', page)


META_CACHE = {}


def main():
    meta = collect_meta()
    META_CACHE.update(meta)
    print('articles:', len(meta['articles']), 'categories:', len(set(a['cat'] for a in meta['articles'])))
    print('covers written:', make_covers(meta))
    write('assets/theme.css', read(os.path.join(BUILD, 'theme.css')))
    write('assets/theme.js', read(os.path.join(BUILD, 'theme.js')))

    stats = {'pages': 0, 'stub': 0, 'no-nav': 0, 'ticker': 0, 'slider': 0}
    for dp, dn, fn in os.walk('.'):
        if '.git' in dp or '_build' in dp:
            continue
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)[2:].replace(os.sep, '/')
            if p in ('articles/index.html',):
                continue
            transform(p, meta, stats)
    print('transformed:', stats)
    articles_index(meta)
    for slug in SECTION_META:
        sections_page(slug, meta)
    site_index(meta)
    print('search index entries:', search_index(meta))
    print('titles unified in pages:', unify_titles())
    print('done')


if __name__ == '__main__':
    main()
