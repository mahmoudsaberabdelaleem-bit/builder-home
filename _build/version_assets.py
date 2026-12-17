import os, re, sys, time

os.chdir('/tmp/bh')
V = sys.argv[1] if len(sys.argv) > 1 else str(int(time.time()))[-5:]
n = 0
for dp, dn, fn in os.walk('.'):
    if '.git' in dp or '_build' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        s2 = re.sub(r'assets/theme\.(css|js)(\?v=[0-9]+)?"',
                    lambda m: 'assets/theme.%s?v=%s"' % (m.group(1), V), s)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            n += 1
print('versioned', n, 'v=' + V)
