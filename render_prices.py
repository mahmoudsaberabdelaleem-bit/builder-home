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
    return f'<h2>مصر: آخر تحديث {dar(L["date"])}</h2>\n<table>'+"\n".join(r)+tail+"</table>\n"
def srcp():
    note=(" "+L["report_note"]) if L.get("report_note") else ""
    link=f'<a href="{L["url"]}" rel="nofollow noopener">مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC)</a>' if L.get("url") else "مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC)"
    return ('<p class="src">المصدر: '+link+'. الأرقام الأصلية من بوابة الأسعار المحلية والعالمية بمركز المعلومات ودعم اتخاذ القرار بمجلس الوزراء (IDSC)، وبننقلها من تقارير مصراوي. في الفحص اللي عملته ماوصلتش لواجهة بيانات عامة للبوابة، فبنعتمد على الصحافة. نقطة التسليم (أرض المصنع أو غيره) مش محددة بوضوح في المصادر، فاعتبر الأرقام استرشادية. أسعار بشاي والمصريين والمراكبي والعتال ثابتة من 26 نوفمبر، وده بيرجح إنها أسعار قوائم مش أسعار تعامل يومية، وكل مصنع ليه سعره. التحديث بقى يومي من الأحد 29 نوفمبر 2026، وأرقام النهارده اتسجلت من تقرير '
     +dar(L["date"])+'. التغير في الجدول محسوب من الأرقام المسجلة عندنا، وممكن يختلف شوية عن الرقم اللي بيذكره التقرير لأن البوابة بتعدّل أرقامها خلال اليوم.'+note+'</p>')
def cmp_():
    cards=[]
    for k,n in NAMES:
        c=round(L[k]-Pv[k],2); pc=c/Pv[k]*100
        cards.append(f'  <div class="cmp-card">\n    <div class="cmp-title">{n}</div>\n    <div class="cmp-diff {cls(c)}">{sgn(c)} ج.م/طن ({"+" if pc>0 else "-" if pc<0 else ""}{abs(pc):.2f}%)</div>\n    <div class="cmp-range">{dshort(Pv["date"])}: {num(Pv[k])} ← {dshort(L["date"])}: {num(L[k])} ج.م</div>\n  </div>')
    n=len(H)
    return (f'<h2>حركة الأسعار بين آخر تحديثين ({dshort(Pv["date"])} ← {dar(L["date"])})</h2>\n'
     f'<p>الرسم البياني هيظهر بعد تسجيل 7 نقاط تحديث على الأقل، عشان نقطتين مايدوش صورة حقيقية لاتجاه السوق (النقاط المسجلة دلوقتي: {n} من 7). لحد ما يكتمل الرسم، ده ملخص الفرق الفعلي بين آخر تحديثين مسجلين للحديد والأسمنت:</p>\n<div class="cmp-grid">\n'
     +"\n".join(cards)+'\n</div>\n<div class="cta-row">\n  <a class="cta-button" href="../tools/calculator/">احسب كميات الخرسانة والحديد لمشروعك</a>\n  <a class="cta-outline" href="../services/quantity-surveying/">اطلب حصر كميات وتسعير من اللوحات</a>\n</div>\n'
     f'<p class="src" style="margin-top:12px">عدد نقاط التحديث المسجلة: {n} من 7 ({pts_text()}؛ 28 نوفمبر كان ثابت على نفس أرقام 27). الرسم البياني بيظهر تلقائيًا مع اكتمال 7 نقاط.</p>')
def widget():
    r=['<tr><th>البند (مصر، استرشادي)</th><th>جنيه / طن</th><th>التغير</th></tr>']
    for k,n in NAMES:
        c=round(L[k]-Pv[k],2); r.append(f'<tr><td>{n}</td><td class="n">{num(L[k])}</td><td class="n"><span class="{cls(c)}">{sgn(c)}</span></td></tr>')
    return ('<div class="price-widget"><table>'+"\n".join(r)+'</table>\n<p><small>آخر سعر مسجل بتاريخ '+dar(L["date"])+' · المصدر: مصراوي عن بوابة الأسعار بمجلس الوزراء (IDSC). الأسعار استرشادية وبتختلف حسب المصنع والتاجر. <a href="prices/">كل الأسعار والرسم البياني ←</a></small></p></div>')
def between(s,name,new,nl=True):
    a=f"<!--{name}-->";b=f"<!--/{name}-->"
    i=s.index(a)+len(a);j=s.index(b); assert s.count(a)==1
    return s[:i]+"\n"+new+"\n"+s[j:]
def render():
    out={}
    s=open(P,encoding="utf-8").read()
    s=between(s,"PR-TABLE",table().rstrip("\n")); s=between(s,"PR-SRC",srcp()); s=between(s,"PR-CMP",cmp_())
    m=re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)',s,re.S); ld=json.loads(m.group(2))
    for g in ld["@graph"]:
        if g.get("@type")=="WebPage": g["dateModified"]=L["date"]
        if g.get("@type")=="ItemList": g["itemListElement"]=[{"@type":"ListItem","position":i+1,"name":f"{n}: {num(L[k])} جنيه مصري للطن (استرشادي، {L['date']})"} for i,(k,n) in enumerate(NAMES)]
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
