import json, sys, os, re
os.chdir('/tmp/bh')
sys.path.insert(0, '_build')

p = '_build/build_theme.py'
s = open(p, encoding='utf-8').read()
old = """    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    page = f'''{head}<body>
{chrome(prefix, 'articles', meta)}"""
new = """    head = read('articles/index.html')
    head = head[:head.index('</head>') + 7]
    # this page sits two levels deep; the head was copied from a one-level page
    head = head.replace('"../assets/', '"../../assets/').replace("'../assets/", "'../../assets/")
    page = f'''{head}<body>
{chrome(prefix, 'articles', meta)}"""
if old in s:
    s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s)
    print('head paths fixed')
else:
    print('pattern not found')

import importlib
import build_theme as bt
importlib.reload(bt)
meta = json.load(open('_build/meta.json', encoding='utf-8'))
bt.META_CACHE.update(meta)
for slug in bt.SECTION_META:
    bt.sections_page(slug, meta)
print('sections regenerated')
print(re.findall(r'(?:href|src)="[^"]*assets/[^"]*"', open('sections/shop-drawings/index.html', encoding='utf-8').read())[:5])
