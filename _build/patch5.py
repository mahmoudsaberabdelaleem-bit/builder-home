import os, re, subprocess
os.chdir('/tmp/bh')

css = '_build/theme.css'
c = open(css, encoding='utf-8').read()
add = """
/* keep the header tagline to two lines on phones */
@media (max-width:520px){
  .cm-logo-txt strong{font-size:.98rem;line-height:1.35}
  .cm-logo-txt em{font-size:.63rem;line-height:1.6;display:block;margin-top:2px}
  .cm-brand{padding:10px 12px 9px}
}
"""
if 'keep the header tagline to two lines' not in c:
    c += add
    open(css, 'w', encoding='utf-8').write(c)
open('assets/theme.css', 'w', encoding='utf-8').write(c)
print('css bytes', os.path.getsize('assets/theme.css'))

V = '2336'
n = 0
for dp, dn, fn in os.walk('.'):
    if '.git' in dp or '_build' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(dp, f)
        t = open(fp, encoding='utf-8').read()
        t2 = re.sub(r'assets/theme\.(css|js)(\?v=[0-9]+)?"', lambda m: 'assets/theme.%s?v=%s"' % (m.group(1), V), t)
        if t2 != t:
            open(fp, 'w', encoding='utf-8').write(t2)
            n += 1
print('versioned', n)

# page weight: home + one article + section, against the live main branch files
import urllib.request, gzip
def weight(path):
    b = open(path, 'rb').read()
    return len(b), len(gzip.compress(b, 9))
def deps(path):
    t = open(path, encoding='utf-8').read()
    css = re.findall(r'<link[^>]+href="([^"]+\.css[^"]*)"', t)
    js = re.findall(r'<script[^>]+src="([^"]+)"', t)
    return css, js

for page in ['index.html', 'articles/index.html', 'articles/slab-rebar-rates/index.html', 'sections/shop-drawings/index.html']:
    raw, gz = weight(page)
    print(page, 'html', raw, 'gz', gz, 'css/js', deps(page))
