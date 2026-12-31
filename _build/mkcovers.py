import os, json, subprocess
from PIL import Image

os.chdir('/tmp/bh')
meta = json.load(open('_build/meta.json', encoding='utf-8'))
# أغلفة مصوّرة (Google Flow + هوك) — متتكتبش عليها من هنا
PHOTO_COVERS = {
    'joinery-installation-inspection', 'what-is-boq', 'make-boq-from-scratch',
    'statement-mistakes', 'finishing-quantities-calculator', 'rebar-per-element-calculator',
    'calculator', 'slab-reinforcement-calculator', 'apartment-finishing-cost',
    'payment-certificate-calculator', 'quantity-surveying', 'shop-drawings',
    'consultation', 'structural-design',
}
slugs = [a['slug'] for a in meta['articles'] if a['slug'] not in PHOTO_COVERS]
done, missing = 0, []
for s in slugs:
    png = '/tmp/covercards/%s.png' % s
    if not os.path.exists(png):
        missing.append(s)
        continue
    im = Image.open(png).convert('RGB').resize((720, 405), Image.LANCZOS)
    im.save('assets/cover/articles-%s.webp' % s, 'WEBP', quality=82, method=4)
    done += 1
print('converted', done, 'missing', len(missing), missing[:5])
if os.path.exists('/tmp/covercards/site.png'):
    Image.open('/tmp/covercards/site.png').convert('RGB').resize((720, 405), Image.LANCZOS).save(
        'assets/cover/site.webp', 'WEBP', quality=82, method=4)
    print('site cover ok')
print(subprocess.run(['du', '-sh', 'assets/cover'], capture_output=True, text=True).stdout.strip())
sizes = [os.path.getsize(os.path.join('assets/cover', f)) for f in os.listdir('assets/cover') if f.startswith('articles-')]
print('article covers:', len(sizes), 'avg bytes', sum(sizes) // max(1, len(sizes)))
