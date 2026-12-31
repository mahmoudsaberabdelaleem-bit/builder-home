#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate one Arabic cover image per article: an HTML card rendered in headless
Chrome (so the Arabic shaping and the Cairo font are right), downscaled to a
720x405 webp for the listing cards. No stock photos, no third-party assets.

    python3 _build/covers.py            # all articles
    python3 _build/covers.py --test 3   # first N only
"""
import os, json, sys, subprocess, shutil, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
OUT = 'assets/cover'
TMP = '/tmp/covercards'
CHROME = 'google-chrome-stable'

# one muted accent per site section, so cards are tellable apart at 360px
ACCENTS = {
    'حصر الكميات والمقاييسات': '#255ff4',
    'حصر الكميات والمقايسات': '#255ff4',
    'المكتب الفني': '#0e7490',
    'الجودة واستلام الموقع': '#15803d',
    'العقود والإدارة': '#b45309',
    'المستخلصات ومتابعة التكاليف': '#7c3aed',
    'المباني والتشطيبات': '#be123c',
    'أعمال الموقع والتنفيذ': '#0f766e',
    'الشوب دروينج والتفصيل الإنشائي': '#4338ca',
    'أدوات': '#334155',
}
DROP = ('و', 'في', 'من', 'على', 'إلى', 'عن', 'مع', 'أو', 'ثم', 'لكل', 'بين')

# أغلفة مصوّرة (صور Google Flow + هوك بالكود) — مش من إنتاج السكربت ده.
# متولّدش ولا تتكتب عليها، عشان تشغيل covers.py ما يستبدلهاش بكارت نصي قديم.
PHOTO_COVERS = {
    'joinery-installation-inspection',
    'what-is-boq',
    'make-boq-from-scratch',
    'statement-mistakes',
    'finishing-quantities-calculator',
    'rebar-per-element-calculator',
    'calculator',
    'slab-reinforcement-calculator',
    'apartment-finishing-cost',
    'payment-certificate-calculator',
    'quantity-surveying',
    'shop-drawings',
    'consultation',
    'structural-design',
}

TPL = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>
@font-face{font-family:'CairoLocal';src:url('file:///tmp/covercards/Cairo.ttf') format('truetype');font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1280px;height:720px;overflow:hidden}
body{background:#191a1f;font-family:'CairoLocal','Cairo',sans-serif}
.card{position:relative;width:1280px;height:720px;overflow:hidden;background:
  radial-gradient(900px 520px at 88% -12%, __ACCENT__26 0%, transparent 62%),
  linear-gradient(160deg,#202128 0%,#17181d 62%,#141519 100%);}
.pattern{position:absolute;inset:0;background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.028) 0 1px,transparent 1px 26px)}
.ring{position:absolute;border-radius:50%;border:1px solid rgba(255,255,255,.055)}
.r1{width:560px;height:560px;left:-150px;bottom:-210px}
.r2{width:360px;height:360px;left:-40px;bottom:-110px;border-color:rgba(255,255,255,.04)}
.glow{position:absolute;width:150px;height:6px;background:__ACCENT__;opacity:.95;border-radius:3px;bottom:118px;right:72px}
.corner{position:absolute;top:-90px;left:-90px;width:260px;height:260px;background:__ACCENT__;opacity:.12;transform:rotate(18deg);border-radius:26px}
.wrap{position:absolute;inset:0;padding:64px 72px 54px;display:flex;flex-direction:column;justify-content:space-between}
.chip{align-self:flex-start;background:__ACCENT__;color:#fff;font-size:25px;font-weight:900;padding:9px 22px;border-radius:8px;letter-spacing:.01em}
.title{font-size:84px;line-height:1.32;font-weight:900;color:#fff;overflow:hidden;
  text-shadow:0 2px 0 rgba(0,0,0,.22)}
.brand{display:flex;align-items:center;justify-content:space-between;border-top:1px solid rgba(255,255,255,.13);padding-top:20px}
.brand b{color:#fff;font-size:26px;font-weight:900}
.brand span{color:#9fa1b0;font-size:22px}
</style></head>
<body><div class="card">
  <div class="pattern"></div><div class="corner"></div><div class="ring r1"></div><div class="ring r2"></div><div class="glow"></div>
  <div class="wrap">
    <div class="title" id="t">__TITLE__</div>
    <div class="brand"><b>المكتب الفني بالعربي</b><span>م. محمود صابر</span></div>
  </div>
</div>
<script>
/* shrink the headline until it fits three lines and the card width */
(function(){
  var t=document.getElementById('t');
  for(var size=92; size>=40; size-=3){
    t.style.fontSize=size+'px';
    t.style.maxHeight=(3*1.32*size)+'px';
    if(t.scrollHeight<=t.clientHeight+2 && t.scrollWidth<=t.clientWidth+2) break;
  }
})();
</script></body></html>"""


def short_title(title, max_words=7):
    words = [w for w in re.split(r'\s+', title.strip()) if w]
    if len(words) <= max_words:
        return title.strip()
    cut = words[:max_words]
    while len(cut) > 4 and cut[-1] in DROP:
        cut.pop()
    return ' '.join(cut)


def ensure_font():
    os.makedirs(TMP, exist_ok=True)
    dst = os.path.join(TMP, 'Cairo.ttf')
    if os.path.exists(dst) and os.path.getsize(dst) > 20000:
        return dst
    # pull the Cairo 900 face once, straight from Google Fonts
    css = subprocess.run(['curl', '-sS', '--max-time', '30',
                          'https://fonts.googleapis.com/css2?family=Cairo:wght@900'],
                         capture_output=True, text=True).stdout
    m = re.search(r'url\((https://[^)]+\.ttf)\)', css)
    if not m:
        print('font css:', css[:200])
        return None
    subprocess.run(['curl', '-sS', '--max-time', '40', '-o', dst, m.group(1)], check=True)
    return dst


def render(articles, limit=None):
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    if not ensure_font():
        print('WARNING: Cairo font not downloaded; falling back to system fonts')
    todo = [a for a in articles if a['slug'] not in PHOTO_COVERS]
    if limit:
        todo = todo[:limit]
    skipped = [a['slug'] for a in articles if a['slug'] in PHOTO_COVERS]
    if skipped:
        print('skip photo covers:', len(skipped))
    for i, a in enumerate(todo, 1):
        if a['slug'] in PHOTO_COVERS:
            continue
        accent = ACCENTS.get(a['cat'], '#255ff4')
        html = (TPL.replace('__ACCENT__', accent)
                   .replace('__CHIP__', a['cat'])
                   .replace('__TITLE__', short_title(a['title'])))
        hp = os.path.join(TMP, a['slug'] + '.html')
        open(hp, 'w', encoding='utf-8').write(html)
        png = os.path.join(TMP, a['slug'] + '.png')
        subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
                        '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--virtual-time-budget=3000',
                        '--window-size=1280,720', '--screenshot=' + png,
                        'file://' + hp],
                       capture_output=True)
        if not os.path.exists(png):
            print('render failed:', a['slug'])
            continue
        im = Image.open(png).convert('RGB')
        im = im.resize((720, 405), Image.LANCZOS)
        im.save(os.path.join(OUT, 'articles-%s.webp' % a['slug']), 'WEBP', quality=82, method=4)
        if i % 10 == 0:
            print('  covers:', i, '/', len(todo))


def default_cover():
    from PIL import Image
    hp = os.path.join(TMP, 'site.html')
    open(hp, 'w', encoding='utf-8').write(
        TPL.replace('__ACCENT__', '#255ff4')
           .replace('__CHIP__', 'المكتب الفني بالعربي')
           .replace('__TITLE__', 'أدوات ومقالات للمكتب الفني والمقاول'))
    png = os.path.join(TMP, 'site.png')
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                    '--virtual-time-budget=3000', '--window-size=1280,720', '--screenshot=' + png,
                    'file://' + hp], capture_output=True)
    Image.open(png).convert('RGB').resize((720, 405), Image.LANCZOS).save(
        os.path.join(OUT, 'site.webp'), 'WEBP', quality=82, method=4)


if __name__ == '__main__':
    meta = json.load(open('_build/meta.json', encoding='utf-8'))
    arts = meta['articles']
    limit = None
    if '--test' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--test') + 1])
    render(arts, limit)
    if not limit:
        default_cover()
    print('done', len([a for a in arts if a['slug'] not in PHOTO_COVERS]))
