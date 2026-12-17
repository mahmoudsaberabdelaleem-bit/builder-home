#!/usr/bin/env python3
"""Wire /tools/unit-converter/ into the site: css, js engine, page, tools card,
menu dropdowns, site index, search index. Run from /tmp/bh."""
import os
import re
import sys

os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import build_theme as bt
import uc_page
from units_data import CATS, REF, convert, fmt

SLUG = 'unit-converter'


def main():
    cssp = '_build/theme.css'
    css = open(cssp, encoding='utf-8').read()
    if 'محوّل الوحدات' not in css:
        css += uc_page.CSS
        open(cssp, 'w', encoding='utf-8').write(css)
        print('css appended')
    open('assets/theme.css', 'w', encoding='utf-8').write(css)

    open('assets/uc-units.js', 'w', encoding='utf-8').write(uc_page.units_js())
    print('uc-units.js bytes', os.path.getsize('assets/uc-units.js'))

    ti = bt.read('tools/index.html')
    if 'unit-converter/' not in ti:
        anchor = '<h2><a href="slab-chair-height-calculator/">'
        card = ('<h2><a href="unit-converter/">تحويل الوحدات</a></h2>\n'
                '        <p>محوّل شامل بأكثر من ٢٠ قسم: الطول والمساحة والحجم والوزن والقوة '
                'والإجهاد والسرعة والطاقة والقدرة والزمن والزاوية والبيانات والكهرباء واللزوجة '
                'واستهلاك الوقود والطبخ، بتحويل فوري.</p>\n'
                '        <p><a class="calc-btn" style="display:inline-block;text-decoration:none" '
                'href="unit-converter/">افتح الأداة</a></p>\n        ')
        assert anchor in ti, 'anchor missing in tools/index.html'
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
            if 'tools/unit-converter/' in s or 'الحاسبات والأدوات' not in s:
                continue
            m = re.search(r'(<a href="((?:\.\./)*)tools/">الحاسبات والأدوات.*?<div class="cm-drop">)', s, re.S)
            if not m:
                continue
            link = '<a href="%stools/unit-converter/">تحويل الوحدات</a>' % m.group(2)
            bt.write(p, s[:m.end()] + link + s[m.end():])
            n += 1
    print('menu patched', n)

    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    os.makedirs(f'tools/{SLUG}', exist_ok=True)
    bt.write(f'tools/{SLUG}/index.html', uc_page.page_html(meta))
    print('page bytes', os.path.getsize(f'tools/{SLUG}/index.html'))
    meta = bt.collect_meta()          # again, now that the page exists
    bt.META_CACHE.update(meta)
    bt.site_index(meta)
    print('tools in meta', len(meta['tools']))
    print('search items', bt.search_index(meta))
    for cat_id, v, a, b in REF:
        print('REF', cat_id, v, a, '->', b, '=', fmt(convert(cat_id, v, a, b)))


if __name__ == '__main__':
    main()
