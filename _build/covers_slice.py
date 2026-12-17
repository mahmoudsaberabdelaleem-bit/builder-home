import json, os, sys
os.chdir('/tmp/bh')
sys.path.insert(0, '_build')
import covers

meta = json.load(open('_build/meta.json', encoding='utf-8'))
arts = meta['articles']
a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
b = int(sys.argv[2]) if len(sys.argv) > 2 else len(arts)
covers.render(arts[a:b])
print('slice done', a, b)
