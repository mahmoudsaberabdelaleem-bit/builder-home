import os, json, random
from PIL import Image

os.chdir('/tmp/bh')
meta = json.load(open('_build/meta.json', encoding='utf-8'))
arts = meta['articles']
random.seed(7)
pick = [arts[0], arts[3], arts[10], arts[20]]
tiles = []
for a in pick:
    p = 'assets/cover/articles-%s.webp' % a['slug']
    im = Image.open(p).convert('RGB').resize((360, 203), Image.LANCZOS)
    tiles.append((im, a['slug']))
sheet = Image.new('RGB', (360 * 2 + 24, 203 * 2 + 24), (255, 255, 255))
for i, (im, _) in enumerate(tiles):
    x = (i % 2) * (360 + 12) + 6
    y = (i // 2) * (203 + 12) + 6
    sheet.paste(im, (x, y))
sheet.save('/tmp/shots/cover_sheet.png')
print('ok', [s for _, s in tiles])
