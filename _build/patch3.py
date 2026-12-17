import os, re
os.chdir('/tmp/bh')

# 1) covers: drop the in-image category chip (the card markup draws its own chip)
p = '_build/covers.py'
s = open(p, encoding='utf-8').read()
if '<div class="chip">__CHIP__</div>' in s:
    s = s.replace('    <div class="chip">__CHIP__</div>\n', '')
    open(p, 'w', encoding='utf-8').write(s)
    print('cover chip removed')
else:
    print('chip already removed?')

# 2) slider arrows: svg chevrons instead of text glyphs
p = '_build/build_theme.py'
s = open(p, encoding='utf-8').read()
old = """    <button type="button" data-slider="#cmSlider" data-dir="prev" aria-label="السابق">›</button>
    <button type="button" data-slider="#cmSlider" data-dir="next" aria-label="التالي">‹</button>"""
new = """    <button type="button" data-slider="#cmSlider" data-dir="prev" aria-label="السابق"><svg viewBox="0 0 24 24"><path d="M15 4 7 12l8 8 1.6-1.6L10.2 12l6.4-6.4Z"/></svg></button>
    <button type="button" data-slider="#cmSlider" data-dir="next" aria-label="التالي"><svg viewBox="0 0 24 24"><path d="M9 4 7.4 5.6 13.8 12l-6.4 6.4L9 20l8-8Z"/></svg></button>"""
if old in s:
    s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s)
    print('slider arrows patched')
else:
    print('arrows pattern not found')

# 3) css for the new arrow svgs
css = '_build/theme.css'
c = open(css, encoding='utf-8').read()
if '.cm-slider-nav button svg' not in c:
    c += """
.cm-slider-nav button svg{width:13px;height:13px;fill:currentColor}
.cm-slider-nav button[data-dir="prev"] svg{transform:scaleX(-1)}
"""
    open(css, 'w', encoding='utf-8').write(c)
    print('arrow css added')
