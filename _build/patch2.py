import os

p = '/tmp/bh/_build/build_theme.py'
s = open(p, encoding='utf-8').read()

NEW_FUNCS = '''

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
    prefix = '../'
    key = None
    for c, sl in CAT_SLUG.items():
        if sl == slug:
            key = c
    if not key:
        return
    info = SECTION_META[slug]
    arts = [a for a in meta['articles'] if a['cat'] == key]
    cards = ''.join(f\'\'\'<a class="cm-card" href="{prefix}articles/{a['slug']}/">
  <span class="cm-card-media"><img src="{prefix}{a['cover']}" alt="{html.escape(a['title'])}" width="720" height="405" loading="lazy"><span class="cm-chip">{html.escape(a['cat'])}</span></span>
  <span class="cm-card-b"><h2>{html.escape(a['title'])}</h2>
  <span class="cm-meta"><span class="cm-ava">م</span>{a['date']}{(' · ' + a['read']) if a['read'] else ''}</span>
  <p>{html.escape(a['desc'])}</p>
  <span class="cm-btn">قراءة المزيد</span></span>
</a>\'\'\' for a in arts)
    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    page = f\'\'\'{head}<body>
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
</body></html>\'\'\'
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


'''

s = s.replace("def articles_index(meta):", NEW_FUNCS.lstrip('\n') + "def articles_index(meta):", 1)

# cards get filter attributes + chips stay text
s = s.replace('''        cards.append(f\'\'\'<a class="cm-card" href="{a['slug']}/"{hidden}>''',
              '''        cards.append(f\'\'\'<a class="cm-card" data-cat="{cat_slug(a['cat'])}" data-t="{html.escape(a['title'])}" href="{a['slug']}/"{hidden}>''')

# filter box + sections index instead of the old category dump
s = s.replace('''<div class="cm-cards" id="cmCards">{''.join(cards)}</div>''',
'''<div class="cm-filter">
  <input type="search" id="cmListFilter" placeholder="فلتر مقالات القسم بالكتابة…" aria-label="فلترة المقالات">
  <span id="cmListCount"></span>
</div>
<div class="cm-cards" id="cmCards">{''.join(cards)}</div>''')

s = s.replace('''<section class="cm-catindex">
<h2 class="cat-title" style="margin-top:30px">فهرس المقالات بالأقسام</h2>
{''.join(catblocks)}
</section>''',
'''<section class="cm-catindex">
<h2 class="cat-title" style="margin-top:30px">الأقسام</h2>
<div class="cm-secgrid">{secgrid}</div>
</section>''')

s = s.replace('''    seen = []
    for a in arts:
        if a['cat'] not in seen:
            seen.append(a['cat'])
    catblocks = []
    for i, c in enumerate(seen, 1):
        links = ''.join(f'<li><a href="{a["slug"]}/">{html.escape(a["title"])}</a></li>'
                        for a in arts if a['cat'] == c)
        catblocks.append(f'<h2 class="cat-title" id="cat-{i}">{html.escape(c)}</h2><ul class="cm-catlist">{links}</ul>')''',
'''    order = cat_order(arts)
    counts = {c: sum(1 for a in arts if a['cat'] == c) for c in order}
    secgrid = ''.join(
        f'<a class="cm-seccard" href="{prefix}sections/{cat_slug(c)}/">'
        f'<strong>{html.escape(c)}</strong><span>{counts[c]} مقالًا</span></a>' for c in order)''')

# search form carries the index url
s = s.replace('''<form class="cm-search" action="{prefix}site-index/" method="get" role="search">''',
              '''<form class="cm-search" data-index="{prefix}search-index.json" action="{prefix}site-index/" method="get" role="search">''')

# main(): new steps
s = s.replace('''    articles_index(meta)
    site_index(meta)
    print('done')''',
'''    articles_index(meta)
    for slug in SECTION_META:
        sections_page(slug, meta)
    site_index(meta)
    print('search index entries:', search_index(meta))
    print('titles unified in pages:', unify_titles())
    print('done')''')

# META_CACHE used by popular_widget
s = s.replace("""def main():
    meta = collect_meta()""",
"""META_CACHE = {}


def main():
    meta = collect_meta()
    META_CACHE.update(meta)""")

open(p, 'w', encoding='utf-8').write(s)
print('patched part 2', len(s))
