import os, re
os.chdir('/tmp/bh')
old_prev = '<button type="button" data-slider="#cmSlider" data-dir="prev" aria-label="السابق">›</button>'
old_next = '<button type="button" data-slider="#cmSlider" data-dir="next" aria-label="التالي">‹</button>'
new_prev = '<button type="button" data-slider="#cmSlider" data-dir="prev" aria-label="السابق"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8 1.6-1.6L10.2 12l6.4-6.4Z"/></svg></button>'
new_next = '<button type="button" data-slider="#cmSlider" data-dir="next" aria-label="التالي"><svg viewBox="0 0 24 24"><path d="M9 4 7.4 5.6 13.8 12l-6.4 6.4L9 20l8-8Z"/></svg></button>'
n = 0
for dp, dn, fn in os.walk('.'):
    if '.git' in dp or '_build' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(dp, f)
        t = open(fp, encoding='utf-8').read()
        t2 = t.replace(old_prev, new_prev).replace(old_next, new_next)
        if t2 != t:
            open(fp, 'w', encoding='utf-8').write(t2)
            n += 1
print('arrow markup replaced in', n, 'pages')
