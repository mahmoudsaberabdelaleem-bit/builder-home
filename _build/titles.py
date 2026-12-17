import json, os, collections
os.chdir('/tmp/bh')
meta = json.load(open('_build/meta.json', encoding='utf-8'))
by = collections.defaultdict(list)
for a in meta['articles']:
    by[a['cat']].append(a['title'])
for cat, titles in by.items():
    print('##', cat, len(titles))
    for t in titles:
        print('   -', t)
paths = ['prices/', 'tools/slab-chair-height-calculator/', 'tools/', 'tools/plan-to-3d/',
         'articles/slab-rebar-rates/', 'articles/concrete-construction-joints/',
         'articles/finishing-quantities-calculator/', '', 'articles/calculator/']
print('---- path check')
for p in paths:
    f = os.path.join(p, 'index.html') if p else 'index.html'
    print(f, os.path.exists(f))
