import re, io, os

p = '/tmp/bh/_build/build_theme.py'
s = open(p, encoding='utf-8').read()
orig = s

# ---------------------------------------------------------------- 1) config
s = s.replace("""SECTIONS = [
    ('articles/', 'المقالات'),
    ('tools/', 'الحاسبات والأدوات'),
    ('prices/', 'أسعار المواد'),
    ('services/', 'الخدمات'),
    ('about/', 'عن المهندس'),
]""",
"""SECTIONS = [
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
POPULAR = json.load(open(os.path.join(BUILD, 'popular.json'), encoding='utf-8')) \\
    if os.path.exists(os.path.join(BUILD, 'popular.json')) else None


def cat_slug(cat):
    return CAT_SLUG.get(cat, 'articles')


def cat_order(arts):
    out = []
    for a in arts:
        if a['cat'] not in out:
            out.append(a['cat'])
    return out""")

# ------------------------------------------------------- 2) recategorise
s = s.replace("""    arts.sort(key=lambda a: a['date'], reverse=True)""",
"""    for a in arts:
        if a['slug'] in RECAT:
            a['cat'] = RECAT[a['slug']]
    arts.sort(key=lambda a: a['date'], reverse=True)""")

# --------------------------------------------- 3) menu dropdown -> sections
s = s.replace("""    cats = []
    seen = []
    for a in arts:
        if a['cat'] not in seen:
            seen.append(a['cat'])
    for i, c in enumerate(seen, 1):
        cats.append((f'articles/#cat-{i}', c))""",
"""    cats = [(f'sections/{cat_slug(c)}/', c) for c in cat_order(arts)]""")

# --------------------------------------------------- 4) sidebar: sections
s = s.replace("""    cats = []
    seen = []
    for a in arts:
        if a['cat'] not in seen:
            seen.append(a['cat'])
    cat_links = ''.join(
        f'<li><a href="{prefix}articles/#cat-{i}">{html.escape(c)}</a></li>' for i, c in enumerate(seen, 1))""",
"""    order = cat_order(arts)
    counts = {c: sum(1 for a in arts if a['cat'] == c) for c in order}
    cat_links = ''.join(
        f'<li><a href="{prefix}sections/{cat_slug(c)}/"><span>{html.escape(c)}</span><b>{counts[c]}</b></a></li>'
        for c in order)""")

# ------------------------------------- 5) sidebar: most-viewed widget
s = s.replace("""  <div class="cm-widget">
    <h3 class="cm-w-title">مقالات مختارة</h3>
    {poplist(picks)}
  </div>""",
"""  {popular_widget(prefix)}""")

# ---------------------------------------- 6) covers: articles are ours now
s = s.replace("""    for a in meta['articles']:
        og = f"assets/og/articles-{a['slug']}.png"
        if os.path.exists(og):
            srcs.append((og, a['cover']))""",
"""    # article covers come from _build/covers.py (generated Arabic cards); never overwrite them
""")

open(p, 'w', encoding='utf-8').write(s)
print('patched part 1:', s != orig, len(s))
