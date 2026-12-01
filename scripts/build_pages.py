# Writes every .html page with the shared header and footer. Run: python -I scripts/build_pages.py
import os, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://chankir.com'  # matches CNAME
# Paste each full profile URL to link it in the footer and in Google's brand data. Blank ones are left out.
SOCIALS = {
 'Instagram': '',
 'TikTok': '',
 'Facebook': '',
 'Pinterest': '',
}
LINKED = {k: v for k, v in SOCIALS.items() if v}
ORG = json.dumps({
 '@context': 'https://schema.org',
 '@graph': [
  {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'Chankir', 'url': f'{SITE}/', 'logo': f'{SITE}/assets/img/chankir-logo.png',
   'email': 'hello@chankir.com', 'sameAs': list(LINKED.values())},
  {'@type': 'WebSite', 'name': 'Chankir', 'url': f'{SITE}/', 'publisher': {'@id': f'{SITE}/#org'},
   'potentialAction': {'@type': 'SearchAction', 'target': f'{SITE}/shop.html?q={{search_term_string}}', 'query-input': 'required name=search_term_string'}},
 ]}, indent=1)

ICON = {
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
 'bag': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
 'ruler': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="2" y="8" width="20" height="8" rx="1.5"/><path d="M6 8v3M10 8v4M14 8v3M18 8v4"/></svg>',
 'palette': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.6-.8 1.6-1.6 0-1.2-1-1.4-1-2.5 0-.9.7-1.4 1.6-1.4H17a4 4 0 0 0 4-4c0-4.7-4-8.5-9-8.5z"/><circle cx="7.5" cy="11" r="1.2"/><circle cx="10.5" cy="7" r="1.2"/><circle cx="15.5" cy="7.5" r="1.2"/></svg>',
 'hanger': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 7.5a2 2 0 1 1 2-2"/><path d="M12 7.5v1.5L2.5 16a1.2 1.2 0 0 0 .7 2.2h17.6a1.2 1.2 0 0 0 .7-2.2L12 9"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6 8.5-6"/></svg>',
}

NAV = [('shop.html', 'Shop all'), ('shop.html?type=swimsuit', 'Swimsuits'), ('shop.html?type=bikini', 'Bikinis'),
       ('shop.html?q=bandeau', 'Bandeaus'), ('shop.html?type=coverup', 'Cover-ups'), ('COLOURS', ''),
       ('shop.html?colour=jmd', 'JMD collection'), ('size-guide.html', 'Size guide'), ('about.html', 'About')]

def nav(current):
    out = []
    for h, t in NAV:
        if h == 'COLOURS':
            out.append('          <li><details data-colour-nav><summary>Shop by colour</summary><div class="colour-menu" data-colour-menu></div></details></li>')
        else:
            cls = ' class="nav-jmd"' if 'jmd' in h else ''
            cur = ' aria-current="page"' if h == current else ''
            out.append(f'          <li><a href="{h}"{cls}{cur}>{t}</a></li>')
    return '\n'.join(out)

def page(fname, key, title, desc, body, current=None):
    url = f'{SITE}/' if fname == 'index.html' else f'{SITE}/{fname}'
    # Shop and product pages change with ?type= / ?id=, so main.js writes their canonical and og:url
    canon = '' if key in ('shop', 'product') else f'\n  <link rel="canonical" href="{url}">\n  <meta property="og:url" content="{url}">'
    ld = f'\n  <script type="application/ld+json">\n{ORG}\n  </script>' if key == 'home' else ''
    follow = ''.join(f'\n            <li><a href="{u}" rel="me noopener" target="_blank">{n}</a></li>' for n, u in LINKED.items())
    follow = f'''
        <div>
          <h3>Follow</h3>
          <ul>{follow}
          </ul>
        </div>''' if LINKED else ''
    html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">{canon}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Chankir">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{SITE}/assets/img/products/aria-grape.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#273a4c">{ld}
  <link rel="icon" href="assets/img/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,300..800,0..100;1,9..144,300..800,0..100&family=Manrope:wght@400..800&display=swap">
  <link rel="stylesheet" href="assets/css/style.css">
</head>
<body data-page="{key}">
  <a class="skip" href="#main">Skip to content</a>
  <div class="announce" role="region" aria-label="Announcements">
    <div class="wrap announce-inner">
      <button type="button" data-announce="-1" aria-label="Previous announcement">&lsaquo;</button>
      <div class="announce-msgs" aria-live="polite">
        <p class="is-on">New: the JMD collection.<a href="shop.html?colour=jmd">Shop JMD</a></p>
        <p>Between sizes? Measure in two minutes.<a href="size-guide.html">Size guide</a></p>
        <p>Questions about an order?<a href="contact.html">Contact us</a></p>
      </div>
      <button type="button" data-announce="1" aria-label="Next announcement">&rsaquo;</button>
    </div>
  </div>
  <header class="header">
    <div class="wrap header-main">
      <a href="index.html" aria-label="Chankir home"><span class="logo" aria-hidden="true"></span></a>
      <form class="search" action="shop.html" role="search">
        <label class="sr-only" for="q">Search swimwear</label>
        {ICON['search']}
        <input id="q" name="q" type="search" placeholder="Search styles or colours" autocomplete="off">
      </form>
      <div class="header-actions">
        <button class="icon-link" type="button" data-open-bag>{ICON['bag']}<span class="label">Bag</span> <span class="bag-count" data-bag-count>0</span></button>
      </div>
    </div>
    <nav class="nav" aria-label="Main">
      <div class="wrap">
        <ul>
{nav(current)}
        </ul>
      </div>
    </nav>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="footer">
    <div class="wrap">
      <div class="footer-inner">
        <div>
          <span class="logo" aria-label="Chankir" role="img"></span>
          <p class="footer-tag">Cool. Effortless. By the water.</p>
        </div>
        <div>
          <h3>Shop</h3>
          <ul>
            <li><a href="shop.html?type=swimsuit">Swimsuits</a></li>
            <li><a href="shop.html?type=bikini">Bikinis</a></li>
            <li><a href="shop.html?type=coverup">Cover-ups</a></li>
            <li><a href="shop.html?colour=jmd">JMD collection</a></li>
          </ul>
        </div>
        <div>
          <h3>Help</h3>
          <ul>
            <li><a href="size-guide.html">Size guide</a></li>
            <li><a href="contact.html">Contact us</a></li>
          </ul>
        </div>
        <div>
          <h3>Chankir</h3>
          <ul>
            <li><a href="about.html">About</a></li>
            <li><a href="mailto:hello@chankir.com">hello@chankir.com</a></li>
          </ul>
        </div>{follow}
      </div>
      <p class="footer-base">&copy; 2026 Chankir</p>
    </div>
  </footer>

  <script src="assets/js/products.js"></script>
  <script src="assets/js/main.js"></script>
</body>
</html>
'''
    open(os.path.join(ROOT, fname), 'w', encoding='utf8').write(html)

def img(name, alt, lazy=True):
    return f'<img src="assets/img/products/{name}.jpg" alt="{alt}" width="1000" height="1000"{" loading=\"lazy\"" if lazy else ""}>'

def circle(href, image, label, tone):
    return f'''          <a class="circle" href="{href}" style="--tone:{tone}"><div class="circle-img">{img(image, '')}</div>{label}</a>'''

def row(title, sub, link, link_text, key):
    return f'''    <section class="section wrap" aria-labelledby="{key}-title">
      <div class="section-head">
        <h2 class="heading" id="{key}-title">{title}</h2>
        <p>{sub}</p>
        <a class="text-link" href="{link}">{link_text}</a>
      </div>
      <div class="row-wrap">
        <button class="row-btn" type="button" data-dir="-1" aria-label="Scroll back">&lsaquo;</button>
        <div class="row" data-row="{key}"></div>
        <button class="row-btn" type="button" data-dir="1" aria-label="Scroll forward">&rsaquo;</button>
      </div>
    </section>'''

page('index.html', 'home', 'Chankir | Swimsuits and bikinis in every colour',
 'Chankir swimsuits and bikinis in ten colourways, sizes XS to XL.', f'''    <section class="hero" aria-labelledby="hero-title">
      <span class="mark hero-mark" aria-hidden="true"></span>
      <div class="wrap hero-inner">
        <div>
          <h1 class="heading" id="hero-title">Cool. Effortless. By the water.</h1>
          <p class="lede">Swimsuits and bikinis in ten colourways, from soft chocolate to green apple. Sizes XS to XL.</p>
          <div class="hero-ctas">
            <a class="btn" href="shop.html?type=swimsuit">Shop swimsuits</a>
            <a class="btn btn-ghost" href="shop.html?type=bikini">Shop bikinis</a>
          </div>
        </div>
        <div class="collage" aria-hidden="true">
          <figure>{img('leo-tangerine', '', False)}</figure>
          <figure>{img('aria-grape', '', False)}</figure>
          <figure>{img('gemm-green-apple', '', False)}</figure>
        </div>
      </div>
    </section>

    <section class="promises" aria-label="Why Chankir">
      <ul class="wrap">
        <li>{ICON['ruler']}Sizes XS to XL</li>
        <li>{ICON['palette']}10 colourways</li>
        <li>{ICON['hanger']}16 styles</li>
        <li>{ICON['mail']}Order help by email</li>
      </ul>
    </section>

    <section class="section wrap" aria-labelledby="cat-title">
      <div class="section-head"><h2 class="heading" id="cat-title">Shop by category</h2></div>
      <div class="circles">
{circle('shop.html?type=swimsuit', 'truth-tangerine', 'Swimsuits', '#f0650f')}
{circle('shop.html?type=bikini', 'leo-pink', 'Bikinis', '#d11a72')}
{circle('shop.html?q=bandeau', 'bali-crimson', 'Bandeaus', '#c21632')}
{circle('shop.html?type=coverup', 'daze-pink-multi', 'Cover-ups', '#d11a72')}
{circle('shop.html?colour=jmd', 'maia-jmd', 'JMD collection', '#009b3a')}
      </div>
    </section>

{row('Swimsuits', 'One-pieces with cut-outs, ruching and bandeau necklines.', 'shop.html?type=swimsuit', 'View all swimsuits', 'swimsuit')}

    <section class="wrap" aria-label="Featured collections">
      <div class="promos">
        <a class="promo promo-jmd" href="shop.html?colour=jmd">
          <div class="promo-text">
            <h2 class="heading">The JMD collection</h2>
            <p>Black, green and gold. The Maia bandeau and Thea bikinis with beaded ties.</p>
            <span class="btn btn-sand">Shop JMD</span>
          </div>
          <div class="img-wrap">{img('maia-jmd', 'Maia Bandeau swimsuit in JMD')}</div>
        </a>
        <a class="promo promo-sand" href="product.html?id=truth&amp;colour=crimson">
          <div class="promo-text">
            <h2 class="heading">The Truth, ruched</h2>
            <p>Ruched sides with long ties, in seven colours.</p>
            <span class="btn">Shop the Truth</span>
          </div>
          {img('truth-crimson', 'Truth Ruched swimsuit in crimson')}
        </a>
      </div>
    </section>

{row('Bikinis', 'Triangle tops, bandeaus and tie sides.', 'shop.html?type=bikini', 'View all bikinis', 'bikini')}

    <section class="section wrap" aria-labelledby="colour-title" style="padding-top:0">
      <div class="section-head"><h2 class="heading" id="colour-title">Shop by colour</h2><p>Pick a colour and see every style that comes in it.</p></div>
      <div class="colours" data-colour-row></div>
    </section>

    <section class="section brand-block" aria-labelledby="brand-title">
      <div class="wrap">
        <span class="mark" aria-hidden="true"></span>
        <h2 class="heading" id="brand-title">Find your shape, then pick your colour.</h2>
        <p>Chankir makes a tight set of swimsuit and bikini shapes and cuts each one in a wide set of colours. Come back next summer and choose again.</p>
        <a class="btn btn-ghost" href="about.html">About Chankir</a>
      </div>
    </section>''')

page('shop.html', 'shop', 'Shop | Chankir', 'Shop Chankir swimsuits, bikinis and cover-ups by shape and colour.', '''    <div class="wrap">
      <header class="page-head">
        <p class="crumbs"><a href="index.html">Home</a> / Shop</p>
        <h1 class="heading" data-shop-title>All swimwear</h1>
      </header>
      <div class="filters">
        <div class="chips" role="group" aria-label="Filter by shape">
          <button class="chip" type="button" data-filter-type="all">All</button>
          <button class="chip" type="button" data-filter-type="swimsuit">Swimsuits</button>
          <button class="chip" type="button" data-filter-type="bikini">Bikinis</button>
          <button class="chip" type="button" data-filter-type="coverup">Cover-ups</button>
        </div>
        <ul class="swatches" data-colour-filter aria-label="Filter by colour"></ul>
        <p class="result-count" data-count aria-live="polite"></p>
      </div>
      <div class="grid" data-grid></div>
    </div>
    <div class="section"></div>''', 'shop.html')

page('product.html', 'product', 'Chankir', 'Chankir swimwear.', '''    <div class="wrap pdp" data-pdp></div>
    <section class="section wrap" data-more-section hidden aria-labelledby="more-title">
      <div class="section-head"><h2 class="heading" id="more-title" data-more-title>More colours</h2></div>
      <div class="grid" data-more></div>
    </section>''')

rows = [('XS', '76-81', '58-63', '84-89'), ('S', '82-87', '64-69', '90-95'), ('M', '88-93', '70-75', '96-101'), ('L', '94-100', '76-82', '102-108'), ('XL', '101-107', '83-89', '109-115')]
trs = '\n'.join(f'              <tr><th scope="row">{s}</th><td data-cm="{b}">{b.replace("-", "–")}</td><td data-cm="{w}">{w.replace("-", "–")}</td><td data-cm="{h}">{h.replace("-", "–")}</td></tr>' for s, b, w, h in rows)
page('size-guide.html', 'size', 'Size guide | Chankir', 'Measure yourself and find your Chankir size.', f'''    <div class="wrap">
      <header class="page-head">
        <h1 class="heading">Size guide</h1>
        <p class="lede">Measure over underwear, tape level and snug but not tight. Between sizes? Go by your hip for bottoms and one-pieces, your bust for tops.</p>
      </header>
      <div class="split section" style="padding-top:1rem">
        <div>
          <!-- shortcut: standard measurements, replace with Chankir's own pattern sizes before launch -->
          <fieldset class="chips unit-toggle">
            <legend class="sr-only">Units</legend>
            <label class="opt"><input type="radio" name="unit" value="cm" checked><span class="chip">Centimetres</span></label>
            <label class="opt"><input type="radio" name="unit" value="in"><span class="chip">Inches</span></label>
          </fieldset>
          <div class="table-wrap">
            <table>
              <caption class="sr-only">Body measurements by size</caption>
              <thead><tr><th scope="col">Size</th><th scope="col">Bust</th><th scope="col">Waist</th><th scope="col">Hip</th></tr></thead>
              <tbody>
{trs}
              </tbody>
            </table>
          </div>
        </div>
        <div class="prose">
          <h2 style="margin-top:0">How to measure</h2>
          <p><strong>Bust.</strong> Around the fullest part of your chest, tape straight across your back.</p>
          <p><strong>Waist.</strong> Around the narrowest part of your torso, usually just above the belly button.</p>
          <p><strong>Hip.</strong> Around the fullest part of your hips and seat, feet together.</p>
          <h2>Still not sure?</h2>
          <p>Send us your measurements and the style you like. We&rsquo;ll tell you which size to order.</p>
          <p><a class="text-link" href="contact.html">Ask about sizing</a></p>
        </div>
      </div>
    </div>''', 'size-guide.html')

pal = ['chocolate', 'black', 'coffee', 'crimson', 'grape', 'green-apple', 'pink', 'tangerine', 'white', 'jmd']
page('about.html', 'about', 'About | Chankir', 'Chankir is swimwear built around colour.', '''    <div class="wrap">
      <header class="page-head">
        <h1 class="heading">Colour first</h1>
        <p class="lede">Chankir makes swimsuits and bikinis in a tight set of shapes and a wide set of colours.</p>
      </header>
      <!-- shortcut: brand story is a draft from the catalogue; replace with the founder's own words -->
      <div class="split section" style="padding-top:1rem">
        <div class="prose">
          <p>Every Chankir style starts as a shape worth wearing for years: the Aria with its flower cut-out, the ruched Truth, the barely-there Leo. Then we cut it in colour, from quiet chocolate and coffee to crimson, grape, tangerine and green apple.</p>
          <p>The idea is simple. Find the shape that fits you, then pick the colour that feels like you. Come back next summer and do it again.</p>
          <p>The JMD collection brings it home, with black, green and gold pieces in Jamaica&rsquo;s colours.</p>
          <p style="margin-top:2rem"><a class="btn" href="shop.html">Shop all styles</a></p>
        </div>
        <div class="palette" aria-label="Chankir colourways">
''' + '\n'.join(f'          <div data-pal="{c}"></div>' for c in pal) + '''
        </div>
      </div>
    </div>''', 'about.html')

page('contact.html', 'contact', 'Contact | Chankir', 'Get in touch with Chankir about orders, sizing or anything else.', '''    <div class="wrap">
      <header class="page-head">
        <h1 class="heading">Contact us</h1>
        <p class="lede">Questions about an order, sizing or a colour? Write to us and we&rsquo;ll reply by email.</p>
      </header>
      <div class="split section" style="padding-top:1rem">
        <form class="form" data-contact>
          <label>Name <input name="name" autocomplete="name" required></label>
          <label>Email <input name="email" type="email" autocomplete="email" required></label>
          <label>Topic
            <select name="topic">
              <option>Order question</option>
              <option>Sizing help</option>
              <option>Returns</option>
              <option>Something else</option>
            </select>
          </label>
          <label>Message <textarea name="message" required></textarea></label>
          <button class="btn" type="submit">Send message</button>
          <p data-sent aria-live="polite"></p>
        </form>
        <div class="prose">
          <h2 style="margin-top:0">Email</h2>
          <p><a class="text-link" href="mailto:hello@chankir.com">hello@chankir.com</a></p>
        </div>
      </div>
    </div>''')

# Sitemap: every page, shop category and colour, and each style's product page
js = open(os.path.join(ROOT, 'assets', 'js', 'products.js'), encoding='utf8').read()
products = json.loads(re.search(r'=\s*(\[.*\]);', js, re.S).group(1))
colours = sorted({c['id'] for p in products for c in p['colours']})
paths = ['', 'shop.html', 'size-guide.html', 'about.html', 'contact.html']
paths += [f'shop.html?type={t}' for t in ('swimsuit', 'bikini', 'coverup')]
paths += [f'shop.html?colour={c}' for c in colours]
paths += [f'product.html?id={p["id"]}' for p in products]
urls = '\n'.join(f'  <url><loc>{SITE}/{p.replace("&", "&amp;")}</loc></url>' for p in paths)
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf8').write(
 f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print('pages, sitemap.xml and robots.txt written')
