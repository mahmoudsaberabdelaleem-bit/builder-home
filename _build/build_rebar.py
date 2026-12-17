#!/usr/bin/env python3
"""Wire the rebar-substitution tool + article into the site."""
import os
import re
import sys

os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import build_theme as bt
import rebar_pages as rp
import covers

TOOL = 'rebar-substitution'
ART = rp.ART_SLUG


def main():
    cssp = '_build/theme.css'
    css = open(cssp, encoding='utf-8').read()
    if 'استبدال حديد التسليح' not in css:
        css += rp.CSS
        open(cssp, 'w', encoding='utf-8').write(css)
        print('css appended')
    open('assets/theme.css', 'w', encoding='utf-8').write(css)

    # غلاف المقال + صورة الـog
    covers.render([{'slug': ART, 'title': 'استبدال حديد التسليح: القاعدة والحدود وأمثلة محلولة',
                    'cat': rp.ART_CAT}])
    os.makedirs('assets/og', exist_ok=True)
    tmp_png = os.path.join(covers.TMP, ART + '.png')
    if os.path.exists(tmp_png):
        import shutil
        shutil.copyfile(tmp_png, f'assets/og/articles-{ART}.png')
        print('og image ok')

    ti = bt.read('tools/index.html')
    if f'{TOOL}/' not in ti:
        anchor = '<h2><a href="unit-converter/">'
        card = ('<h2><a href="rebar-substitution/">حاسبة استبدال حديد التسليح</a></h2>\n'
                '        <p>المسافة المكافئة لأي قطر بديل بنفس مساحة الحديد لكل متر، مع فحص '
                'التباعد الصافي والحد الأقصى المسموح.</p>\n'
                '        <p><a class="calc-btn" style="display:inline-block;text-decoration:none" '
                'href="rebar-substitution/">افتح الحاسبة</a></p>\n        ')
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
            if f'tools/{TOOL}/' in s or 'الحاسبات والأدوات' not in s:
                continue
            m = re.search(r'(<a href="((?:\.\./)*)tools/">الحاسبات والأدوات.*?<div class="cm-drop">)', s, re.S)
            if not m:
                continue
            link = '<a href="%stools/%s/">استبدال حديد التسليح</a>' % (m.group(2), TOOL)
            bt.write(p, s[:m.end()] + link + s[m.end():])
            n += 1
    print('menu patched', n)

    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    os.makedirs(f'tools/{TOOL}', exist_ok=True)
    os.makedirs(f'articles/{ART}', exist_ok=True)
    bt.write(f'tools/{TOOL}/index.html', rp.tool_page(meta))
    bt.write(f'articles/{ART}/index.html', rp.article_page(meta))
    print('pages written', os.path.getsize(f'tools/{TOOL}/index.html'),
          os.path.getsize(f'articles/{ART}/index.html'))

    meta = bt.collect_meta()
    bt.META_CACHE.update(meta)
    bt.articles_index(meta)
    bt.sections_page('shop-drawings', meta)
    bt.site_index(meta)
    print('tools', len(meta['tools']), 'articles', len(meta['articles']),
          'search items', bt.search_index(meta))
    a = [x for x in meta['articles'] if x['slug'] == ART]
    print('article meta', a)


if __name__ == '__main__':
    main()
