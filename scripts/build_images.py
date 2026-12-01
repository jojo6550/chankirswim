# Resize source photos into assets/img and emit assets/js/products.js. Run: python -I scripts/build_images.py
import json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw')
OUT = os.path.join(ROOT, 'assets', 'img', 'products')
os.makedirs(OUT, exist_ok=True)

# (style id, name, type, colour id, source path)
SRC = [
 ('aria','Aria','swimsuit','chocolate','attachments/Aria Swimsuit - Chocolate.jpg'),
 ('aria','Aria','swimsuit','black','blackcollection/Aria Swimsuit - Black.jpg'),
 ('aria','Aria','swimsuit','coffee','coffeecollection/Aria Swimsuit - Coffee.jpg'),
 ('aria','Aria','swimsuit','grape','grapecollection/Aria Swimsuit - Grape.jpg'),
 ('aria','Aria','swimsuit','pink','pinkcollection/Aria Swimsuit - Pink.jpg'),
 ('aria','Aria','swimsuit','tangerine','tangerinecollection/Aria swimsuit - Tangerine.jpg'),
 ('aria-bandeau','Aria Bandeau','swimsuit','crimson','crimsoncollection/Aria Bandeau Swimsuit - Crimson.jpg'),
 ('aria-bandeau','Aria Bandeau','swimsuit','green-apple','greenapplecollection/Aria Bandeau Swimsuit - Green Apple.jpg'),
 ('aria-bandeau','Aria Bandeau','swimsuit','white','whitecollection/Aria Bandeau Swimsuit - White.jpg'),
 ('aria-full','Aria Full','swimsuit','chocolate','attachments/Aria Full Swimsuit.jpg'),
 ('aria-full','Aria Full','swimsuit','white','whitecollection/Aria Full Swimsuit - White.jpg'),
 ('annie','Annie','swimsuit','black','blackcollection/Annie swimsuit.jpg'),
 ('annie','Annie','swimsuit','grape','grapecollection/Annie Swimsuit - Grape.jpg'),
 ('annie','Annie','swimsuit','tangerine','tangerinecollection/Annie Swimsuit - Tangerine Hot Pink.jpg'),
 ('cleo','Cleo','swimsuit','chocolate','attachments/Cleo Swimsuit - Chocolate.jpg'),
 ('cleo','Cleo','swimsuit','black','blackcollection/Cleo Swimsuit - Black.jpg'),
 ('maia','Maia Bandeau','swimsuit','chocolate','attachments/Maia Bandeau Swimsuit - Chocolate.jpg'),
 ('maia','Maia Bandeau','swimsuit','jmd','jmdcollection/Maia Bandeau Swimsuit - JMD.jpg'),
 ('truth','Truth Ruched','swimsuit','chocolate','attachments/Truth Swimsuit - Chocolate.jpg'),
 ('truth','Truth Ruched','swimsuit','coffee','coffeecollection/Truth Swimsuit - Coffee.jpg'),
 ('truth','Truth Ruched','swimsuit','crimson','crimsoncollection/Truth Ruched Swimsuit - Crimson.jpg'),
 ('truth','Truth Ruched','swimsuit','grape','grapecollection/Truth Swimsuit - Grape.jpg'),
 ('truth','Truth Ruched','swimsuit','green-apple','greenapplecollection/Truth ruched Swimsuit - Green apple.jpg'),
 ('truth','Truth Ruched','swimsuit','pink','pinkcollection/Truth Ruched Swimsuit - Pink.jpg'),
 ('truth','Truth Ruched','swimsuit','tangerine','tangerinecollection/Truth ruched swimsuit - Tangerine.jpg'),
 ('primrose','PrimRose','swimsuit','crimson','crimsoncollection/PrimRose swimsuit - Crimson.jpg'),
 ('primrose','PrimRose','swimsuit','white','whitecollection/PrimRose Swimsuit - White.jpg'),
 ('belle','Belle','bikini','chocolate','attachments/Belle Bikini - Chocolate.jpg'),
 ('belle','Belle','bikini','black','blackcollection/Belle Bikini - Black.jpg'),
 ('belle','Belle','bikini','coffee','coffeecollection/Belle Bikini - Coffee.jpg'),
 ('belle','Belle','bikini','pink','pinkcollection/Belle Bikini - Pink.jpg'),
 ('belle','Belle','bikini','tangerine','tangerinecollection/Belle bikini - Tangerine.jpg'),
 ('leo','Leo','bikini','chocolate','attachments/Leo Bikini - Chocolate.jpg'),
 ('leo','Leo','bikini','black','blackcollection/Leo bikini in black.jpg'),
 ('leo','Leo','bikini','coffee','coffeecollection/Leo Bikini - Coffee.jpg'),
 ('leo','Leo','bikini','crimson','crimsoncollection/Leo Bikini - Crimson.jpg'),
 ('leo','Leo','bikini','grape','grapecollection/Leo Bikini - Grape.jpg'),
 ('leo','Leo','bikini','green-apple','greenapplecollection/Leo Bikini - Green Apple.jpg'),
 ('leo','Leo','bikini','pink','pinkcollection/Leo Bikini - Pink.jpg'),
 ('leo','Leo','bikini','tangerine','tangerinecollection/Leo bikini -  Tangerine.jpg'),
 ('leo','Leo','bikini','white','whitecollection/Leo Bikini - White 2.jpg'),
 ('bali','Bali Bandeau','bikini','black','blackcollection/Bali Bandeau bikini - Black.jpg'),
 ('bali','Bali Bandeau','bikini','crimson','crimsoncollection/Bali Bikini - Crimson 1.jpg'),
 ('bali','Bali Bandeau','bikini','pink','pinkcollection/Bali Bikini - Pink.jpg'),
 ('bali','Bali Bandeau','bikini','white','whitecollection/Bali Bandaue bikini white.jpg'),
 ('fern','Fern','bikini','black','blackcollection/Fern Bikini Black (1).jpg'),
 ('fern','Fern','bikini','crimson','crimsoncollection/Fern Bikini - Crimson.jpg'),
 ('fern','Fern','bikini','grape','grapecollection/Fern Bikini - Grape.jpg'),
 ('gemm','Gemm','bikini','black','blackcollection/Gemm bikini - black.jpg'),
 ('gemm','Gemm','bikini','crimson','crimsoncollection/Gemm Bikini - Crimson.jpg'),
 ('gemm','Gemm','bikini','grape','grapecollection/Gemm Bikini - Grape.jpg'),
 ('gemm','Gemm','bikini','green-apple','greenapplecollection/Gemm Bikini - Green Apple.jpg'),
 ('gemm','Gemm','bikini','pink','pinkcollection/Gemm Bikini - Barbie Pink.jpg'),
 ('gemm','Gemm','bikini','tangerine','tangerinecollection/Gemm  bikini - Tangerine.jpg'),
 ('thea','Thea','bikini','crimson','jmdcollection/Thea Bikini - Crimson (JMD).jpg'),
 ('thea','Thea','bikini','black','jmdcollection/Thea bikini - Black (JMD).jpg'),
 ('aura','Aura','bikini','white','whitecollection/Aura Bikini - White (1).jpg'),
 ('daze','Daze Wrap','coverup','pink-multi','../images/Daze Wrap - Pink Multi.jpg'),
]
# shortcut: placeholder prices in USD, replace with real ones in assets/js/products.js
PRICE = {'swimsuit': 85, 'bikini': 70, 'coverup': 40}
JMD_STYLES = {'thea'}  # Thea pieces belong to the JMD collection whatever their colour

styles = {}
for sid, name, typ, col, path in SRC:
    out = f'{sid}-{col}.jpg'
    im = Image.open(os.path.join(RAW, path)).convert('RGB')
    im.thumbnail((1000, 1000), Image.LANCZOS)
    im.save(os.path.join(OUT, out), quality=80, optimize=True, progressive=True)
    s = styles.setdefault(sid, {'id': sid, 'name': name, 'type': typ, 'price': PRICE[typ], 'colours': []})
    s['colours'].append({'id': col, 'img': f'assets/img/products/{out}', 'jmd': col == 'jmd' or sid in JMD_STYLES})

assert len(SRC) == sum(len(s['colours']) for s in styles.values())
for s in styles.values():
    assert len({c['id'] for c in s['colours']}) == len(s['colours']), s['id']

js = ('// Generated by scripts/build_images.py, then safe to hand-edit.\n'
      '// shortcut: prices are placeholders; set real prices before launch.\n'
      'window.CHANKIR_PRODUCTS = ' + json.dumps(list(styles.values()), indent=1) + ';\n')
open(os.path.join(ROOT, 'assets', 'js', 'products.js'), 'w', encoding='utf8').write(js)

# Logo: sand-on-white jpg -> alpha mask png, so CSS can colour it
logo = Image.open(os.path.join(ROOT, 'images', 'Chankir Logo.jpg')).convert('L')
bbox = Image.eval(logo, lambda v: 255 if v < 235 else 0).getbbox()
logo = logo.crop(bbox)
alpha = Image.eval(logo, lambda v: max(0, min(255, int((250 - v) * 255 / 80))))
mark = Image.new('RGBA', logo.size, (39, 58, 76, 255)); mark.putalpha(alpha)
mark.thumbnail((256, 256), Image.LANCZOS)
os.makedirs(os.path.join(ROOT, 'assets', 'img'), exist_ok=True)
mark.save(os.path.join(ROOT, 'assets', 'img', 'ck-mark.png'))
# Full lockup (mark + CHANKIR wordmark) from the sand banner -> alpha mask png
ban = Image.open(os.path.join(RAW, 'chankikrswim', 'ckbanner.jpg')).convert('L')
lock = Image.eval(ban, lambda v: max(0, min(255, int((150 - v) * 255 / 60))))  # sand ~160 -> 0, ink ~70 -> 255
lock = lock.crop(lock.point(lambda v: 255 if v > 60 else 0).getbbox())
full = Image.new('RGBA', lock.size, (39, 58, 76, 255)); full.putalpha(lock)
full.save(os.path.join(ROOT, 'assets', 'img', 'chankir-logo.png'))
fav = Image.open(os.path.join(RAW, 'chankikrswim', 'ChanKir Profile Photo (colour) - Symbol.jpg')).convert('RGB')
fav.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, 'assets', 'img', 'favicon.png'))
print(len(styles), 'styles,', len(SRC), 'images')
