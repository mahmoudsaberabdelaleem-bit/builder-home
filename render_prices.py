#!/usr/bin/env python3
"""Single source for Egypt steel/cement prices: data/prices.json.
Run `python3 render_prices.py` after adding a point to egypt.history. It rewrites every place that shows those
numbers (prices/index.html, the homepage widget, items[] in the JSON). `--check` fails if any page differs."""
import json,os,re,sys
R=os.path.dirname(os.path.abspath(__file__));os.chdir(R)
J="data/prices.json";P="prices/index.html";HOME="index.html"
MON={1:"يناير",2:"فبراير",3:"مارس",4:"أبريل",5:"مايو",6:"يونيو",7:"يوليو",8:"أغسطس",9:"سبتمبر",10:"أكتوبر",11:"نوفمبر",12:"ديسمبر"}
BASEURL="https://mahmoudsaberabdelaleem-bit.github.io/builder-home/"
def num(x):
    s=f"{x:,.2f}"
    return s.rstrip("0").rstrip(".") if "." in s else s
def sgn(x): return ("+" if x>0 else "-" if x<0 else "")+num(abs(x))
def cls(x): return "up" if x>0 else "down" if x<0 else ""
def dparts(s): y,m,d=map(int,s.split("-")); return y,m,d
def dar(s): y,m,d=dparts(s); return f"{d} {MON[m]} {y}"
def dshort(s): y,m,d=dparts(s); return f"{d} {MON[m]}"
d=json.load(open(J,encoding="utf-8")); H=d["egypt"]["history"]; L=H[-1]; Pv=H[-2]
NAMES=[("ezz","حديد عز"),("investment","حديد استثماري"),("cement","أسمنت رمادي (متوسط)")]
LISTS=[("bishay","حديد بشاي"),("masryeen","حديد المصريين"),("marakby","حديد المراكبي"),("attal","حديد العتال")]
def since(key):
    i=len(H)-1
    while i>0 and H[i-1][key]==H[i][key]: i-=1
    return H[i]["date"]
def pts_text():
    out=[];cur=None
    for h in H:
        y,m,dd=dparts(h["date"])
        if cur and cur[0]==m: cur[1].append(dd)
        else: cur=[m,[dd]]; out.append(cur)
    parts=[" و".join(map(str,days))+" "+MON[m] for m,days in out]
    return " و".join(parts)
def table():
    r=['<tr><th>البند</th><th>جنيه / طن</th><th>التغير عن آخر تحديث</th></tr>']
    for k,n in NAMES:
        c=round(L[k]-Pv[k],2); r.append(f'<tr><td>{n}</td><td class="n">{num(L[k])}</td><td class="n"><span class="{cls(c)}">{sgn(c)}</span></td></tr>')
    tail="".join(f'<tr><td>{n}</td><td class="n">{num(L[k])}</td><td>ثابت منذ {dar(since(k))}، شكله سعر قائمة</td></tr>' for k,n in LISTS if H[-1][k]==H[-2][k])
    note='<p class="src">التغير في العمود محسوب على آخر تحديث سجلناه إحنا في الصفحة. بوابة الأسعار بتراجع أرقامها بعد النشر، فممكن تلاقي أرقام اليوم اللي فات في تقارير تانية مختلفة شوية عن اللي سجلناه.</p>'
    return f'<h2>مصر: آخر تحديث {dar(L["date"])}</h2>\n<table>'+"\n".join(r)+tail+"</table>\n"+note+"\n"
def srcp():
    note=(" "+L["report_note"]) if L.get("report_note") else ""
    link=f'<a href="{L["url"]}" rel="nofollow noopener">مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC)</a>' if L.get("url") else "مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC)"
    return ('<p class="src">المصدر: '+link+'. الأرقام الأصلية من بوابة الأسعار المحلية والعالمية بمركز المعلومات ودعم اتخاذ القرار بمجلس الوزراء (IDSC)، وبننقلها من تقارير مصراوي. في الفحص اللي عملته ماوصلتش لواجهة بيانات عامة للبوابة، فبنعتمد على الصحافة. نقطة التسليم (أرض المصنع أو غيره) مش محددة بوضوح في المصادر، فاعتبر الأرقام استرشادية. أسعار بشاي والمصريين والمراكبي والعتال ثابتة من 26 نوفمبر، وده بيرجح إنها أسعار قوائم مش أسعار تعامل يومية، وكل مصنع ليه سعره. التحديث بقى يومي من الأحد 29 نوفمبر 2026، وأرقام النهارده اتسجلت من تقرير '
     +dar(L["date"])+'. التغير في الجدول محسوب من الأرقام المسجلة عندنا، وممكن يختلف شوية عن الرقم اللي بيذكره التقرير لأن البوابة بتعدّل أرقامها خلال اليوم.'+note+'</p>')
SER=[("ezz","حديد عز","#d4af37"),("investment","حديد استثماري","#6ea8fe"),("cement","أسمنت رمادي (متوسط)","#7fd48b")]
def xlab(s):
    y,m,dd=dparts(s); return f"{dd}/{m}"
def _panel(keys):
    W,Hh=640,190; pl,pr,pt,pb=72,66,18,26
    n=len(H)
    vals=[H[i][k] for k in keys for i in range(n)]
    lo,hi=min(vals),max(vals); span=(hi-lo) or 1
    ylo,yhi=lo-span*0.18,hi+span*0.18
    def X(i): return pl+(W-pl-pr)*(i/(n-1) if n>1 else 0.5)
    def Y(v): return pt+(Hh-pt-pb)*(1-(v-ylo)/(yhi-ylo))
    o=[f'<svg viewBox="0 0 {W} {Hh}" direction="ltr" preserveAspectRatio="xMidYMid meet" style="width:100%;min-width:520px;height:auto;display:block" role="img" aria-label="اتجاه السعر على {n} نقاط مسجلة">']
    for v,lab in ((hi,num(hi)),(lo,num(lo))):
        y=Y(v)
        o.append(f'<line x1="{pl}" y1="{y:.1f}" x2="{W-pr}" y2="{y:.1f}" stroke="#2c2c30" stroke-width="1"/>')
        o.append(f'<text x="6" y="{y+4:.1f}" fill="#8f8f96" font-size="12" text-anchor="start">{lab}</text>')
    for i,h in enumerate(H):
        o.append(f'<text x="{X(i):.1f}" y="{Hh-8}" fill="#8f8f96" font-size="12" text-anchor="middle">{xlab(h["date"])}</text>')
    for k,nm,col in SER:
        if k not in keys: continue
        pts=" ".join(f"{X(i):.1f},{Y(h[k]):.1f}" for i,h in enumerate(H))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
        for i,h in enumerate(H):
            o.append(f'<circle cx="{X(i):.1f}" cy="{Y(h[k]):.1f}" r="{3.6 if i==n-1 else 2.6}" fill="{col}"/>')
        last=H[-1][k]
        o.append(f'<text x="{X(n-1)-10:.1f}" y="{Y(last)-11:.1f}" fill="{col}" font-size="13" font-weight="700" text-anchor="end">{num(last)}</text>')
    o.append('</svg>')
    return "\n".join(o)
def chart():
    if len(H)<3: return ""
    lg="".join(f'<span style="display:inline-flex;align-items:center;gap:6px"><i style="display:inline-block;width:14px;height:3px;border-radius:2px;background:{c}"></i>{nm}</span>' for k,nm,c in SER)
    return ('<figure style="margin:18px 0 22px;padding:14px 14px 6px;background:var(--surface,#171717);border:1px solid #2a2a2a;border-radius:12px">\n'
     f'<div style="display:flex;flex-wrap:wrap;gap:14px;font-size:.9rem;color:#cfcfcf;margin-bottom:6px">{lg}</div>\n'
     '<div style="font-weight:700;color:#e8e8e8;font-size:.95rem;margin:10px 0 2px">الحديد المسلح (جنيه/طن)</div>\n'
     '<div style="overflow-x:auto;-webkit-overflow-scrolling:touch">' + _panel(["ezz","investment"]) + '</div>' +
     '\n<div style="font-weight:700;color:#e8e8e8;font-size:.95rem;margin:14px 0 2px">الأسمنت الرمادي (جنيه/طن)</div>\n'
     '<div style="overflow-x:auto;-webkit-overflow-scrolling:touch">' + _panel(["cement"]) + '</div>' +
     f'\n<figcaption style="font-size:.82rem;color:#8f8f96;margin:6px 0 8px">الرسم مبني على {len(H)} نقاط سعر مسجلة، ومحوره الأفقي يوم/شهر. المحور الرأسي لكل بند على مقياسه لوحده عشان فرق السعر بين الحديد والأسمنت.</figcaption>\n</figure>\n')
def cmp_():
    cards=[]
    for k,n in NAMES:
        c=round(L[k]-Pv[k],2); pc=c/Pv[k]*100
        cards.append(f'  <div class="cmp-card">\n    <div class="cmp-title">{n}</div>\n    <div class="cmp-diff {cls(c)}">{sgn(c)} ج.م/طن ({"+" if pc>0 else "-" if pc<0 else ""}{abs(pc):.2f}%)</div>\n    <div class="cmp-range">{dshort(Pv["date"])}: {num(Pv[k])} ← {dshort(L["date"])}: {num(L[k])} ج.م</div>\n  </div>')
    n=len(H)
    head=(f'<h2>حركة الأسعار من {dshort(H[0]["date"])} لـ {dar(L["date"])}</h2>\n'
     + chart() +
     f'\n<p>الرسم فوق مبني على نفس الأرقام اللي في الجدول، من {n} نقطة تحديث مسجلة ({pts_text()}؛ 28 نوفمبر كان ثابت على نفس أرقام 27). النقطة الجديدة بتظهر في الرسم أول ما تتسجل في بيانات الأسعار، ومن غير أي تعديل يدوي.</p>\n')
    return (head +
     f'<h2>الفرق بين آخر تحديثين ({dshort(Pv["date"])} ← {dar(L["date"])})</h2>\n<div class="cmp-grid">\n'
     +"\n".join(cards)+'\n</div>\n<div class="cta-row">\n  <a class="cta-button" href="../articles/calculator/">احسب كميات الخرسانة والحديد لمشروعك</a>\n  <a class="cta-outline" href="../services/quantity-surveying/">اطلب حصر كميات وتسعير من اللوحات</a>\n</div>\n'
     f'<p class="src" style="margin-top:12px">عدد نقاط التحديث المسجلة: {n} ({pts_text()}؛ 28 نوفمبر كان ثابت على نفس أرقام 27). الرسم بيتولد من نفس البيانات دي وقت البناء.</p>')

STEEL=["ezz","investment","bishay","masryeen","marakby","attal"]
def rng():
    vals=[L[k] for k in STEEL if k in L]
    return min(vals),max(vals)
def dtext(k):
    v=round(L[k]-Pv[k],2)
    return "مفيش تغير عن التحديث اللي قبله" if v==0 else f"{sgn(v)} جنيه عن التحديث اللي قبله"
def answer():
    lo,hi=rng(); d={n:round(L[k]-Pv[k],2) for k,n in NAMES}
    if all(v==0 for v in d.values()): chg="مفيش تغير عن التحديث اللي قبله"
    else: chg="التغير عن التحديث اللي قبله: "+"، ".join(f"{n} {sgn(v)} جنيه" for n,v in d.items() if v!=0)
    return ('<p class="answer"><strong>آخر تحديث '+dar(L["date"])+'.</strong> سعر طن حديد عز <strong>'
     +num(L["ezz"])+' جنيه</strong>، والحديد الاستثماري <strong>'+num(L["investment"])+' جنيه</strong>، والأسمنت الرمادي (متوسط) <strong>'
     +num(L["cement"])+' جنيه</strong>. النطاق المسجل للحديد عندنا من '+num(lo)+' لـ '+num(hi)+' جنيه للطن. '+chg
     +'. الأرقام استرشادية، واسأل الموزع على سعر النهاردة قبل ما تشتري.</p>')
def faqs():
    lo,hi=rng()
    return [
     ("أسعار الحديد والأسمنت النهاردة كام في مصر؟",
      f"آخر تحديث مسجل عندنا {dar(L['date'])}: طن حديد عز {num(L['ezz'])} جنيه، والحديد الاستثماري {num(L['investment'])} جنيه، والأسمنت الرمادي (متوسط) {num(L['cement'])} جنيه. الأرقام من تقارير مصراوي عن بوابة الأسعار بمجلس الوزراء، والتاريخ مكتوب معاها عشان تعرف إذا كانت لسه نهاردة ولا لأ."),
     ("سعر طن الحديد الاستثماري كام؟",
      f"الحديد الاستثماري مسجل عندنا بـ{num(L['investment'])} جنيه للطن في {dar(L['date'])}، {dtext('investment')}."),
     ("أسعار الحديد في مصر بتبدأ من كام؟",
      f"أقل سعر حديد مسجل في الجدول {num(lo)} جنيه للطن وأعلى سعر {num(hi)} جنيه، والفرق بيرجع لنوع الحديد والمصنع. دي أرقام استرشادية مش عرض سعر من المورد."),
     ("الأسعار دي نهائية ولا بتختلف؟",
      "استرشادية. السعر النهائي بيتحدد حسب المصنع والموزع والكمية والنقل والضريبة، وبيختلف من محافظة لمحافظة ومن مورد لمورد. راجع المورد قبل الشراء."),
     ("بتحدّثوا الأسعار كل يوم؟",
      f"بنحدّث يوميًا من الأحد للخميس أول ما ينزل تقرير الأسعار، وآخر تحديث مسجل {dar(L['date'])}. لو الرقم ما اتغيرش بنسجله زي ما هو، والتغير بيبان في عمود التغير."),
     ("ليه حديد بشاي والمصريين والمراكبي والعتال سعرهم ثابت؟",
      "لأن أرقامهم في المصادر بتفضل ثابتة فترة، وده بيرجح إنها أسعار قوائم مش أسعار تعامل يومية. كل مصنع ليه سعره، والثبات مش معناه إن السوق واقف."),
    ]
def faq():
    body="\n".join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i,(q,a) in enumerate(faqs()))
    return '<h2>أسئلة شائعة عن أسعار الحديد والأسمنت</h2>\n'+body
def widget():
    r=['<tr><th>البند (مصر، استرشادي)</th><th>جنيه / طن</th><th>التغير</th></tr>']
    for k,n in NAMES:
        c=round(L[k]-Pv[k],2); r.append(f'<tr><td>{n}</td><td class="n">{num(L[k])}</td><td class="n"><span class="{cls(c)}">{sgn(c)}</span></td></tr>')
    return ('<div class="price-widget"><table>'+"\n".join(r)+'</table>\n<p><small>آخر سعر مسجل بتاريخ '+dar(L["date"])+' · المصدر: مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC). الأسعار استرشادية وبتختلف حسب المصنع والتاجر. <a href="prices/">كل الأسعار والرسم البياني ←</a></small></p></div>')
def between(s,name,new,nl=True):
    a=f"<!--{name}-->";b=f"<!--/{name}-->"
    i=s.index(a)+len(a);j=s.index(b); assert s.count(a)==1
    return s[:i]+"\n"+new+"\n"+s[j:]

def products():
    lo=min(L[k] for k in STEEL if k in L)
    def block(title,k,extra=""):
        c=round(L[k]-Pv[k],2)
        mv=("مفيش تغير عن التحديث اللي قبله ("+dshort(Pv["date"])+").") if c==0 else ("التغير عن التحديث اللي قبله ("+dshort(Pv["date"])+"): "+sgn(c)+" جنيه.")
        st=since(k)
        stab="" if st==L["date"] else (" السعر ثابت عند المستوى ده من "+dar(st)+".")
        return ('<h2>سعر طن '+title+' النهاردة</h2>\n<p>سعر طن '+title+' المسجل عندنا <strong>'+num(L[k])
                +' جنيه</strong> بتاريخ '+dar(L["date"])+"، و"+mv+stab+extra+'</p>')
    out=[]
    out.append(block("حديد عز","ezz"," الرقم استرشادي زي باقي الجدول، ونقطة التسليم (أرض المصنع أو غيرها) مش محددة بوضوح في المصدر."))
    inv_extra=" الرقم استرشادي زي باقي الجدول، ونقطة التسليم مش محددة بوضوح في المصدر."
    if round(L["investment"],2)==round(lo,2): inv_extra=" وهو أقل سعر حديد مسجل عندنا دلوقتي."+inv_extra
    out.append(block("الحديد الاستثماري","investment",inv_extra))
    out.append(block("حديد العتال","attal"," بشاي والمصريين والمراكبي والعتال أرقامهم في المصادر ثابتة من 26 نوفمبر، والثبات ده بيرجح إنها أسعار قوائم مش أسعار تعامل يومية."))
    out.append(block("الأسمنت الرمادي","cement"," الرقم متوسط من نفس التقرير، وبيتحرك على مقياسه لوحده بعيد عن الحديد."))
    return "\n".join(out)

def intnum(x): return f"{round(x):,}"
def head_meta(s):
    """Title/description/OG/Twitter follow the latest price point so SERP text never goes stale."""
    t=f'أسعار الحديد والأسمنت اليوم في مصر — {dar(L["date"])}'
    ds=(f'سعر طن حديد عز {intnum(L["ezz"])} جنيه والاستثماري {intnum(L["investment"])} والأسمنت الرمادي {intnum(L["cement"])} '
        f'— آخر تحديث {dar(L["date"])}، بمصدر كل رقم والتغير عن التحديث اللي قبله.')
    s=re.sub(r'<title>.*?</title>',lambda m:'<title>'+t+'</title>',s,count=1,flags=re.S)
    for pat in [r'(<meta name="description" content=")[^"]*(")',
                r'(<meta property="og:description" content=")[^"]*(")',
                r'(<meta name="twitter:description" content=")[^"]*(")']:
        s=re.sub(pat,lambda m:m.group(1)+ds+m.group(2),s,count=1)
    for pat in [r'(<meta property="og:title" content=")[^"]*(")',
                r'(<meta name="twitter:title" content=")[^"]*(")']:
        s=re.sub(pat,lambda m:m.group(1)+t+m.group(2),s,count=1)
    return s

def render():
    out={}
    s=open(P,encoding="utf-8").read()
    s=between(s,"PR-TABLE",table().rstrip("\n")); s=between(s,"PR-SRC",srcp()); s=between(s,"PR-CMP",cmp_())
    s=between(s,"PR-ANSWER",answer()); s=between(s,"PR-PRODUCTS",products()); s=between(s,"PR-FAQ",faq())
    s=head_meta(s)
    m=re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)',s,re.S); ld=json.loads(m.group(2))
    for g in ld["@graph"]:
        if g.get("@type")=="WebPage": g["dateModified"]=L["date"]
        if g.get("@type")=="ItemList": g["itemListElement"]=[{"@type":"ListItem","position":i+1,"name":f"{n}: {num(L[k])} جنيه مصري للطن (استرشادي، {L['date']})"} for i,(k,n) in enumerate(NAMES)]
    ld["@graph"]=[g for g in ld["@graph"] if g.get("@type")!="FAQPage"]
    ld["@graph"].append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs()]})
    s=s[:m.start(2)]+json.dumps(ld,ensure_ascii=False)+s[m.end(2):]
    out[P]=s
    h=open(HOME,encoding="utf-8").read(); out[HOME]=between(h,"PRICE-WIDGET",widget())
    for it in d["items"]:
        for k,n in NAMES:
            if it["item"]==n: it["price"]=L[k]; it["updated"]=L["date"]
    out[J]=json.dumps(d,ensure_ascii=False,indent=1)
    return out
if __name__=="__main__":
    out=render(); bad=[]
    for f,t in out.items():
        cur=open(f,encoding="utf-8").read()
        if cur!=t:
            bad.append(f)
            if "--check" not in sys.argv: open(f,"w",encoding="utf-8").write(t)
    if "--check" in sys.argv:
        print("OUT OF SYNC: "+", ".join(bad) if bad else "prices in sync"); sys.exit(1 if bad else 0)
    print("updated:",bad or "nothing (already in sync)")
