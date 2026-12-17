import json, collections, os
os.chdir('/tmp/bh')
meta = json.load(open('_build/meta.json', encoding='utf-8'))
c = collections.Counter(a['cat'] for a in meta['articles'])
for k, v in c.most_common():
    print(v, '|', k)
print('---- tools:', len(meta.get('tools', [])))
