#!/usr/bin/env python3
"""Preview-host only: the branch preview is served through a proxy that redirects
image requests to raw.githubusercontent.com, which the site's own CSP (img-src 'self')
blocks. This adds that host to img-src for the preview branch only. The live deploy
does not need it."""
import os, re, sys
HOST = 'https://raw.githubusercontent.com'
REVERT = '--revert' in sys.argv
n = 0
for dp, dn, fn in os.walk('.'):
    if '.git' in dp or '_build' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        if 'Content-Security-Policy' not in s or HOST in s:
            continue
        if REVERT:
            s2 = s.replace(' ' + HOST, '', 1)
        else:
            s2 = re.sub(r'(img-src[^;]*?)(;)', lambda m: m.group(1) + ' ' + HOST + m.group(2), s, count=1)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            n += 1
print(('csp reverted:' if REVERT else 'csp patched:'), n)
