#!/usr/bin/env python3
"""كوفرات بوستات فيسبوك 1200x1200 بهوية الموقع — HTML في Chrome headless (تشكيل عربي صح)."""
import os
import subprocess
import sys

sys.path.insert(0, '/tmp/bh/_build')
import covers  # لإعادة استخدام تحميل خط Cairo

OUT = '/downloads'
TMP = '/tmp/postcovers'

TPL = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>
@font-face{font-family:'CairoLocal';src:url('file:///tmp/covercards/Cairo.ttf') format('truetype');font-weight:400 900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1200px;height:1200px;overflow:hidden}
body{background:#141519;font-family:'CairoLocal','Cairo',sans-serif}
.card{position:relative;width:1200px;height:1200px;overflow:hidden;background:
  radial-gradient(900px 620px at 85% -10%, __ACCENT__33 0%, transparent 62%),
  linear-gradient(160deg,#202128 0%,#17181d 62%,#121317 100%);}
.pattern{position:absolute;inset:0;background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.028) 0 1px,transparent 1px 34px)}
.ring{position:absolute;border-radius:50%;border:1px solid rgba(255,255,255,.055)}
.r1{width:760px;height:760px;left:-220px;bottom:-300px}
.r2{width:480px;height:480px;left:-60px;bottom:-160px;border-color:rgba(255,255,255,.04)}
.corner{position:absolute;top:-140px;left:-140px;width:380px;height:380px;background:__ACCENT__;opacity:.13;transform:rotate(18deg);border-radius:32px}
.wrap{position:absolute;inset:0;padding:96px 88px 84px;display:flex;flex-direction:column}
.icon{width:150px;height:150px;border-radius:28px;background:rgba(255,255,255,.06);
  border:1px solid rgba(255,255,255,.12);display:flex;align-items:center;justify-content:center;margin-bottom:54px}
.icon svg{width:84px;height:84px}
.title{font-size:104px;line-height:1.24;font-weight:900;color:#fff;text-shadow:0 3px 0 rgba(0,0,0,.22)}
.title em{font-style:normal;color:__ACCENTLIGHT__}
.bar{width:132px;height:9px;background:__ACCENT__;border-radius:5px;margin:44px 0 34px}
.sub{font-size:44px;line-height:1.6;color:#e7e8ee;font-weight:700}
.foot{margin-top:auto;border-top:1px solid rgba(255,255,255,.14);padding-top:30px;
  display:flex;align-items:center;justify-content:space-between}
.foot b{color:#fff;font-size:33px;font-weight:900}
.foot span{color:#9fa1b0;font-size:29px}
</style></head>
<body><div class="card">
  <div class="pattern"></div><div class="corner"></div><div class="ring r1"></div><div class="ring r2"></div>
  <div class="wrap">
    <div class="icon">__ICON__</div>
    <div class="title">__TITLE__</div>
    <div class="bar"></div>
    <div class="sub">__SUB__</div>
    <div class="foot"><b>المكتب الفني بالعربي</b><span>م. محمود صابر</span></div>
  </div>
</div></body></html>"""

CV_ICON = """<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
<path d="M6 2.8h7.2L18 7.6V21a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V3.8a1 1 0 0 1 1-1Z"/>
<path d="M13 3v5h5" stroke="#255ff4"/>
<path d="M8.2 12.4h6M8.2 15.6h6M8.2 18.4h3.6"/>
<path d="M14.2 16.6l1.6 1.6 3-3.4" stroke="#255ff4" stroke-width="2"/></svg>"""

SHEET_ICON = """<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
<rect x="3.4" y="4" width="17.2" height="16" rx="1.6"/>
<path d="M3.4 9.2h17.2M3.4 14.4h17.2M9.6 9.2V20M15 9.2V20" stroke="#255ff4"/>
<path d="M6.2 6.6h2.6M11.6 6.6h2.6M17 6.6h1.8" stroke="#255ff4"/></svg>"""

POSTS = [
    dict(name='post-cv-builder', accent='#255ff4', accentlight='#8fb0ff',
         title='منشئ سيرة ذاتية<br><em>مجاني</em>', icon=CV_ICON,
         sub='متوافق مع ATS · عربي وإنجليزي<br>تصدير PDF وملف Word'),
    dict(name='post-finishing-sheet', accent='#7c3aed', accentlight='#c4b0ff',
         title='شيت مستخلص<br>التشطيبات <em>جاهز</em>', icon=SHEET_ICON,
         sub='٥٨ بند في ١٣ حزمة · معادلات جاهزة<br>صافي وضرايب بالحروف'),
]


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    covers.ensure_font()
    for p in POSTS:
        html = (TPL.replace('__ACCENTLIGHT__', p['accentlight'])
                   .replace('__ACCENT__', p['accent'])
                   .replace('__ICON__', p['icon'])
                   .replace('__TITLE__', p['title'])
                   .replace('__SUB__', p['sub']))
        hp = os.path.join(TMP, p['name'] + '.html')
        open(hp, 'w', encoding='utf-8').write(html)
        png = os.path.join(OUT, p['name'] + '.png')
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                        '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--virtual-time-budget=4000', '--window-size=1200,1200',
                        '--screenshot=' + png, 'file://' + hp], capture_output=True)
        print(p['name'], os.path.exists(png), os.path.getsize(png) if os.path.exists(png) else 0)


if __name__ == '__main__':
    main()
