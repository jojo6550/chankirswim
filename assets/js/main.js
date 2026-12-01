/* Chankir storefront: catalogue helpers, bag, and per-page behaviour. */
(() => {
  const PRODUCTS = window.CHANKIR_PRODUCTS || [];
  const STORE_EMAIL = 'hello@chankir.com'; // shortcut: orders and messages go by email until a checkout is connected
  const SIZES = ['XS', 'S', 'M', 'L', 'XL'];
  const TYPES = { swimsuit: 'Swimsuit', bikini: 'Bikini', coverup: 'Cover-up' };
  const PLURAL = { all: 'All swimwear', swimsuit: 'Swimsuits', bikini: 'Bikinis', coverup: 'Cover-ups' };
  const COLOURS = {
    chocolate:     { name: 'Chocolate',   tone: '#4a3128' },
    black:         { name: 'Black',       tone: '#1c1c1c' },
    coffee:        { name: 'Coffee',      tone: '#b8977a' },
    crimson:       { name: 'Crimson',     tone: '#c21632' },
    grape:         { name: 'Grape',       tone: '#4a2c9e' },
    'green-apple': { name: 'Green apple', tone: '#58b81e' },
    pink:          { name: 'Pink',        tone: '#d11a72' },
    tangerine:     { name: 'Tangerine',   tone: '#f0650f' },
    white:         { name: 'White',       tone: '#9fb0cc', sw: '#eef1f6', light: true },
    jmd:           { name: 'JMD',         tone: '#009b3a', sw: 'linear-gradient(135deg,#000 0 34%,#009b3a 34% 66%,#fed100 66%)' },
    'pink-multi':  { name: 'Pink multi',  tone: '#d11a72', sw: 'linear-gradient(135deg,#1c1c1c 0 40%,#e2508a 40%)' },
  };
  // Other words shoppers use for each colour and shape, so "red" finds crimson
  const ALSO = {
    crimson: 'red scarlet cherry ruby burgundy maroon wine',
    grape: 'purple violet plum lilac lavender',
    tangerine: 'orange coral',
    'green-apple': 'green lime',
    chocolate: 'brown dark',
    coffee: 'brown tan beige nude mocha latte caramel',
    pink: 'rose fuchsia magenta hot',
    'pink-multi': 'print pattern multicolour multicolor',
    white: 'ivory cream',
    black: 'noir dark',
    jmd: 'jamaica jamaican flag',
    swimsuit: 'one piece onepiece monokini bathing suit',
    bikini: 'two piece twopiece set',
    coverup: 'cover up wrap sarong kimono',
  };

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const money = n => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(n);
  const product = id => PRODUCTS.find(p => p.id === id);
  const variant = (p, c) => p.colours.find(x => x.id === c) || p.colours[0];
  const colour = id => COLOURS[id] || { name: id, tone: '#273a4c' };
  const sw = id => colour(id).sw || colour(id).tone;
  const params = new URLSearchParams(location.search);

  /* ---------- Stock ---------- */
  // Rows of product,colour,XS,S,M,L,XL. A blank cell means not tracked (available); 0 means sold out.
  // The owner edits assets/stock.csv on GitHub, or points STOCK_URL at a Google Sheet "Publish to web" CSV link.
  const STOCK_URL = 'assets/stock.csv';
  const STOCK_KEY = 'chankir-stock', STOCK_TTL = 5 * 60e3; // each visitor fetches at most once per 5 minutes
  let stock = {};
  const left = (id, c, size) => stock[`${id}/${c}`]?.[size]; // number, or undefined when untracked
  const soldOut = (id, c) => SIZES.every(s => left(id, c, s) === 0);
  function parseStock(csv) {
    const [head, ...rows] = csv.trim().split(/\r?\n/).map(l => l.split(',').map(s => s.replace(/^"|"$/g, '').trim()));
    const out = {};
    rows.forEach(([id, c, ...qty]) => {
      const sizes = {};
      head.slice(2).forEach((s, n) => { if (SIZES.includes(s.toUpperCase()) && /^\d+$/.test(qty[n])) sizes[s.toUpperCase()] = +qty[n]; });
      out[`${String(id).toLowerCase()}/${String(c).toLowerCase()}`] = sizes;
    });
    return out;
  }
  let fresh = false;
  try { const c = JSON.parse(sessionStorage.getItem(STOCK_KEY)); if (c && Date.now() - c.t < STOCK_TTL) { stock = c.stock; fresh = true; } } catch {}
  if (!fresh) {
    fetch(STOCK_URL, { cache: 'no-cache' })
      .then(r => r.ok ? r.text() : Promise.reject(r.status))
      .then(csv => {
        stock = parseStock(csv);
        try { sessionStorage.setItem(STOCK_KEY, JSON.stringify({ t: Date.now(), stock })); } catch {}
        document.dispatchEvent(new Event('chankir:stock'));
      })
      .catch(() => { /* stock unreachable: everything shows as available; orders are confirmed by email anyway */ });
  }

  /* ---------- Bag (localStorage) ---------- */
  const KEY = 'chankir-bag';
  const valid = i => {
    const p = i && product(i.id);
    return p && p.colours.some(c => c.id === i.colour) && SIZES.includes(i.size) && Number.isInteger(i.qty) && i.qty > 0 && i.qty < 100;
  };
  let bag = [];
  try { const v = JSON.parse(localStorage.getItem(KEY)); if (Array.isArray(v)) bag = v.filter(valid); } catch { /* corrupt storage: start empty */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(bag)); } catch {} renderBag(); };
  const count = () => bag.reduce((n, i) => n + i.qty, 0);
  const total = () => bag.reduce((n, i) => n + i.qty * product(i.id).price, 0);

  // Returns false when the bag already holds every one in stock
  function addToBag(id, c, size) {
    const hit = bag.find(i => i.id === id && i.colour === c && i.size === size);
    if ((hit?.qty || 0) >= (left(id, c, size) ?? 99)) return false;
    hit ? hit.qty++ : bag.push({ id, colour: c, size, qty: 1 });
    save();
    return true;
  }

  const drawer = document.createElement('dialog');
  drawer.className = 'drawer';
  drawer.setAttribute('aria-labelledby', 'bag-title');
  drawer.innerHTML = `
    <div class="drawer-head"><h2 id="bag-title">Your bag</h2><button class="icon-btn" type="button" data-close>Close</button></div>
    <div class="drawer-body"></div>
    <div class="drawer-foot"></div>`;
  document.body.append(drawer);
  drawer.addEventListener('click', e => { if (e.target === drawer || e.target.closest('[data-close]')) drawer.close(); });

  function renderBag() {
    $$('[data-bag-count]').forEach(el => { el.textContent = count(); });
    const body = $('.drawer-body', drawer), foot = $('.drawer-foot', drawer);
    if (!bag.length) {
      body.innerHTML = `<div class="drawer-empty"><span class="mark" aria-hidden="true"></span><p>Your bag is empty.</p><a class="btn" href="shop.html">Shop swimwear</a></div>`;
      foot.innerHTML = '';
      return;
    }
    body.innerHTML = bag.map((i, n) => {
      const p = product(i.id), v = variant(p, i.colour);
      return `<div class="line" style="--tone:${colour(i.colour).tone}">
        <a class="line-img" href="product.html?id=${p.id}&colour=${v.id}"><img src="${v.img}" alt="" width="160" height="160"></a>
        <div>
          <p class="line-name">${esc(p.name)}</p>
          <p class="line-meta">${esc(colour(v.id).name)}, size ${i.size}</p>
          <div class="qty" role="group" aria-label="Quantity of ${esc(p.name)}">
            <button type="button" data-qty="${n}" data-d="-1" aria-label="Remove one">&minus;</button>
            <output>${i.qty}</output>
            <button type="button" data-qty="${n}" data-d="1" aria-label="Add one">+</button>
          </div>
        </div>
        <div class="line-side"><span>${money(p.price * i.qty)}</span><button class="line-remove" type="button" data-remove="${n}">Remove</button></div>
      </div>`;
    }).join('');
    foot.innerHTML = `
      <p class="subtotal"><span>Subtotal</span><span>${money(total())}</span></p>
      <p class="drawer-note">Shipping is worked out when we confirm your order.</p>
      <a class="btn btn-block" href="${orderMailto()}">Email my order</a>`;
  }

  drawer.addEventListener('click', e => {
    const q = e.target.closest('[data-qty]'), r = e.target.closest('[data-remove]');
    if (q) {
      const i = bag[+q.dataset.qty], max = Math.min(99, left(i.id, i.colour, i.size) ?? 99);
      if (+q.dataset.d > 0 && i.qty >= max) return say(`Only ${max} in stock`);
      i.qty = Math.min(max, i.qty + +q.dataset.d);
      if (i.qty < 1) bag.splice(+q.dataset.qty, 1);
      save();
    } else if (r) { bag.splice(+r.dataset.remove, 1); save(); }
  });

  function orderMailto() {
    const lines = bag.map(i => { const p = product(i.id); return `${i.qty} x ${p.name}, ${colour(i.colour).name}, size ${i.size}: ${money(p.price * i.qty)}`; });
    const body = `Hi Chankir,\n\nI'd like to order:\n\n${lines.join('\n')}\n\nSubtotal: ${money(total())}\n\nName:\nShipping address:\nPhone:\n`;
    return `mailto:${STORE_EMAIL}?subject=${encodeURIComponent('Order request')}&body=${encodeURIComponent(body)}`;
  }

  const openBag = () => { renderBag(); drawer.showModal(); };
  $$('[data-open-bag]').forEach(b => b.addEventListener('click', openBag));
  renderBag();

  /* ---------- Toast ---------- */
  const toast = document.createElement('div');
  toast.className = 'toast'; toast.setAttribute('role', 'status');
  document.body.append(toast);
  let toastTimer;
  const say = msg => { toast.textContent = msg; toast.classList.add('is-on'); clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.classList.remove('is-on'), 2600); };

  /* ---------- Announcement bar ---------- */
  const msgs = $$('.announce-msgs p');
  let msgAt = 0, msgTimer;
  const showMsg = n => {
    msgAt = (n + msgs.length) % msgs.length;
    msgs.forEach((m, i) => m.classList.toggle('is-on', i === msgAt));
  };
  const autoMsg = () => { clearInterval(msgTimer); msgTimer = setInterval(() => { if (!document.hidden) showMsg(msgAt + 1); }, 6000); };
  $$('[data-announce]').forEach(b => b.addEventListener('click', () => { showMsg(msgAt + +b.dataset.announce); autoMsg(); }));
  if (msgs.length > 1) autoMsg();

  /* ---------- Shop by colour menu ---------- */
  const SHOP_COLOURS = Object.keys(COLOURS).filter(c => c !== 'pink-multi');
  const colourLink = c => `<a href="shop.html?colour=${c}"><span class="dot" style="--sw:${sw(c)}"></span>${esc(colour(c).name)}</a>`;
  $$('[data-colour-menu], [data-colour-row]').forEach(el => { el.innerHTML = SHOP_COLOURS.map(colourLink).join(''); });
  const colourNav = $('[data-colour-nav]');
  document.addEventListener('click', e => { if (colourNav?.open && !colourNav.contains(e.target)) colourNav.open = false; });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && colourNav?.open) { colourNav.open = false; $('summary', colourNav).focus(); } });

  /* ---------- Search box keeps the current query ---------- */
  const searchInput = $('.search input');
  if (searchInput && params.get('q')) searchInput.value = params.get('q');

  /* ---------- Product rows (carousels) ---------- */
  $$('.row-wrap').forEach(wrap => {
    const row = $('.row', wrap), [prev, next] = $$('.row-btn', wrap);
    const sync = () => { prev.disabled = row.scrollLeft < 8; next.disabled = row.scrollLeft + row.clientWidth > row.scrollWidth - 8; };
    [prev, next].forEach(b => b.addEventListener('click', () => row.scrollBy({ left: +b.dataset.dir * row.clientWidth * .8, behavior: 'smooth' })));
    row.addEventListener('scroll', sync, { passive: true });
    new ResizeObserver(sync).observe(row);
  });

  /* ---------- Product cards ---------- */
  function card(p, colourId) {
    const v = variant(p, colourId);
    return `<article class="card${soldOut(p.id, v.id) ? ' is-sold' : ''}" style="--tone:${colour(v.id).tone}">
      <a class="card-link" href="product.html?id=${p.id}&colour=${v.id}">
        <div class="card-media"><span class="card-badge">Sold out</span><img src="${v.img}" alt="${esc(p.name)} in ${esc(colour(v.id).name)}" width="1000" height="1000" loading="lazy">
        <span class="card-cta" aria-hidden="true">Choose your size</span></div>
        <h3 class="card-name">${esc(p.name)}</h3>
      </a>
      <p class="card-meta">${TYPES[p.type]}<span>${money(p.price)}</span></p>
      <ul class="swatches" aria-label="Colours for ${esc(p.name)}">${p.colours.map(c => `
        <li><button type="button" class="swatch" style="--sw:${sw(c.id)}" data-id="${p.id}" data-colour="${c.id}" aria-pressed="${c.id === v.id}" aria-label="${esc(colour(c.id).name)}" title="${esc(colour(c.id).name)}"></button></li>`).join('')}
      </ul>
    </article>`;
  }

  // Card swatches swap the shown colourway in place
  document.addEventListener('click', e => {
    const s = e.target.closest('.card .swatch');
    if (!s) return;
    const el = s.closest('.card'), p = product(s.dataset.id), v = variant(p, s.dataset.colour);
    el.style.setProperty('--tone', colour(v.id).tone);
    el.classList.toggle('is-sold', soldOut(p.id, v.id));
    const img = $('img', el);
    img.src = v.img; img.alt = `${p.name} in ${colour(v.id).name}`;
    $('.card-link', el).href = `product.html?id=${p.id}&colour=${v.id}`;
    $$('.swatch', el).forEach(b => b.setAttribute('aria-pressed', b === s));
  });

  $$('[data-pal]').forEach(el => {
    const c = el.dataset.pal;
    el.style.setProperty('--sw', sw(c));
    el.textContent = colour(c).name;
    el.classList.toggle('is-light', !!colour(c).light);
  });

  /* ---------- Search engine tags for pages that change with the URL ---------- */
  const SITE = 'https://chankir.com';
  function seo(desc, path, data) {
    const head = document.head, tag = (sel, html) => $(sel, head) || (head.insertAdjacentHTML('beforeend', html), $(sel, head));
    $('meta[name="description"]').content = desc;
    $('meta[property="og:description"]').content = desc;
    $('meta[property="og:title"]').content = document.title;
    tag('link[rel="canonical"]', '<link rel="canonical">').href = `${SITE}/${path}`;
    tag('meta[property="og:url"]', '<meta property="og:url">').content = `${SITE}/${path}`;
    if (data) tag('script[data-ld]', '<script type="application/ld+json" data-ld></script>').textContent = JSON.stringify(data);
  }

  /* ---------- Reload keeps scroll position, including sideways rows ---------- */
  const POS = 'chankir-pos';
  addEventListener('pagehide', () => {
    try { sessionStorage.setItem(POS, JSON.stringify({ url: location.href, y: scrollY, rows: $$('.row').map(r => r.scrollLeft) })); } catch {}
  });
  // Microtask runs once this script finishes, so the page below has rendered its cards
  queueMicrotask(() => {
    if (performance.getEntriesByType('navigation')[0]?.type !== 'reload') return;
    try {
      const pos = JSON.parse(sessionStorage.getItem(POS));
      if (pos?.url !== location.href) return;
      scrollTo({ top: pos.y, behavior: 'instant' });
      $$('.row').forEach((r, n) => r.scrollTo({ left: pos.rows[n] || 0, behavior: 'instant' }));
    } catch {}
  });

  /* ---------- Pages ---------- */
  const page = document.body.dataset.page;

  if (page === 'home') {
    // One card per style, each shown in a different colour so the row reads as a spread of colour
    const spread = type => {
      const used = new Set();
      return PRODUCTS.filter(p => p.type === type).map(p => {
        const v = p.colours.find(c => !used.has(c.id)) || p.colours[0];
        used.add(v.id);
        return card(p, v.id);
      }).join('');
    };
    const rows = () => $$('[data-row]').forEach(el => { el.innerHTML = spread(el.dataset.row); });
    rows();
    document.addEventListener('chankir:stock', rows);
  }

  if (page === 'shop') {
    const state = { type: TYPES[params.get('type')] ? params.get('type') : 'all', colour: COLOURS[params.get('colour')] ? params.get('colour') : '', q: (params.get('q') || '').trim().slice(0, 60) };
    // Every search word must start a word in the style's name, shape, colours or their ALSO words; "reds" also tries "red"
    const words = s => s.toLowerCase().split(/[\s-]+/).filter(Boolean);
    const matches = p => {
      const hay = words(`${p.name} ${TYPES[p.type]} ${PLURAL[p.type]} ${ALSO[p.type]} ${p.colours.map(c => `${colour(c.id).name} ${ALSO[c.id] || ''}`).join(' ')}`);
      return words(state.q).every(w => {
        const stem = w.length > 3 ? w.replace(/e?s$/, '') : w;
        return hay.some(h => h.startsWith(w) || h.startsWith(stem));
      });
    };
    const grid = $('[data-grid]'), countEl = $('[data-count]'), colourBox = $('[data-colour-filter]'), head = $('[data-shop-title]');
    colourBox.innerHTML = Object.keys(COLOURS).map(c => `<li><button type="button" class="swatch swatch-lg" style="--sw:${sw(c)}" data-filter-colour="${c}" aria-label="${esc(colour(c).name)}" title="${esc(colour(c).name)}"></button></li>`).join('');

    function render() {
      $$('[data-filter-type]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterType === state.type));
      $$('[data-filter-colour]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterColour === state.colour));
      const list = PRODUCTS.filter(p => (state.type === 'all' || p.type === state.type) && (!state.colour || p.colours.some(c => c.id === state.colour)) && matches(p));
      const typeName = PLURAL[state.type];
      head.textContent = state.q ? `Results for “${state.q}”` : state.colour ? `${typeName} in ${colour(state.colour).name.toLowerCase()}` : typeName;
      document.title = `${head.textContent} | Chankir`;
      countEl.textContent = `${list.length} ${list.length === 1 ? 'style' : 'styles'}`;
      grid.innerHTML = list.length ? list.map(p => card(p, state.colour)).join('')
        : `<div class="empty"><p>Nothing matches these filters yet.</p><button class="btn btn-ghost" type="button" data-clear>Clear filters</button></div>`;
      const q = new URLSearchParams();
      if (state.type !== 'all') q.set('type', state.type);
      if (state.colour) q.set('colour', state.colour);
      if (state.q) q.set('q', state.q);
      history.replaceState(null, '', q.size ? `?${q}` : location.pathname);
      q.delete('q'); // search results all point search engines at the unfiltered page
      seo(`${typeName}${state.colour ? ` in ${colour(state.colour).name.toLowerCase()}` : ''} from Chankir. ${list.length} ${list.length === 1 ? 'style' : 'styles'} in sizes XS to XL.`,
        `shop.html${q.size ? `?${q}` : ''}`);
    }
    document.addEventListener('click', e => {
      const t = e.target.closest('[data-filter-type]'), c = e.target.closest('[data-filter-colour]');
      if (t) state.type = t.dataset.filterType;
      else if (c) state.colour = state.colour === c.dataset.filterColour ? '' : c.dataset.filterColour;
      else if (e.target.closest('[data-clear]')) { Object.assign(state, { type: 'all', colour: '', q: '' }); if (searchInput) searchInput.value = ''; }
      else return;
      render();
    });
    // Live search: filters once typing pauses for 300ms, not on every keystroke
    let typing;
    const search = () => { clearTimeout(typing); state.q = searchInput.value.trim().slice(0, 60); render(); };
    searchInput?.addEventListener('input', () => { clearTimeout(typing); typing = setTimeout(search, 300); });
    searchInput?.form.addEventListener('submit', e => { e.preventDefault(); search(); });
    document.addEventListener('chankir:stock', render);
    render();
  }

  if (page === 'product') {
    const p = product(params.get('id'));
    const root = $('[data-pdp]');
    if (!p) {
      root.innerHTML = `<div class="empty"><p>We couldn't find that style.</p><a class="btn" href="shop.html">Browse all swimwear</a></div>`;
      return;
    }
    let v = variant(p, params.get('colour'));
    root.innerHTML = `
      <figure class="pdp-media"><img data-main width="1000" height="1000" alt=""></figure>
      <div>
        <p class="crumbs"><a href="shop.html">Shop</a> / <a href="shop.html?type=${p.type}">${PLURAL[p.type]}</a></p>
        <h1 class="heading">${esc(p.name)}</h1>
        <p class="pdp-price">${money(p.price)}</p>
        <form data-add novalidate>
          <fieldset class="field"><legend>Colour <span data-colour-name></span></legend>
            <div class="swatches">${p.colours.map(c => `
              <label class="opt"><input type="radio" name="colour" value="${c.id}" ${c.id === v.id ? 'checked' : ''} aria-label="${esc(colour(c.id).name)}"><span class="swatch swatch-lg" style="--sw:${sw(c.id)}" title="${esc(colour(c.id).name)}"></span></label>`).join('')}
            </div>
          </fieldset>
          <fieldset class="field"><legend>Size</legend>
            <div class="sizes">${SIZES.map(s => `<label class="opt"><input type="radio" name="size" value="${s}"><span>${s}</span></label>`).join('')}</div>
            <a class="size-help text-link" href="size-guide.html">Find your size</a>
          </fieldset>
          <p class="form-error" data-error aria-live="polite"></p>
          <button class="btn btn-block" type="submit">Add to bag</button>
        </form>
        <div class="details">
          <details open><summary>The piece</summary><p>${TYPES[p.type]} from Chankir, shown here in <span data-colour-name></span>. ${p.colours.length > 1 ? `Comes in ${p.colours.length} colours.` : 'One colourway only.'}</p></details>
          <details><summary>Care</summary><ul><li>Rinse in cool fresh water after every swim.</li><li>Hand wash with mild soap. Do not wring.</li><li>Dry flat in the shade, away from direct sun.</li></ul></details>
          <details><summary>Shipping and returns</summary><p>Email us with your order and we'll confirm shipping cost and timing before you pay. For hygiene, swimwear can only be returned unworn with the liner in place.</p></details>
        </div>
      </div>`;
    // shortcut: "The piece" copy is generic per type; add real descriptions per style to products.js when written
    const main = $('[data-main]');
    function setColour(id) {
      v = variant(p, id);
      root.style.setProperty('--tone', colour(v.id).tone);
      main.src = v.img; main.alt = `${p.name} in ${colour(v.id).name}`;
      $$('[data-colour-name]').forEach(el => { el.textContent = colour(v.id).name; });
      document.title = `${p.name} in ${colour(v.id).name} | Chankir`;
      history.replaceState(null, '', `?id=${p.id}&colour=${v.id}`);
      $$('[name="size"]', root).forEach(i => {
        const n = left(p.id, v.id, i.value);
        i.disabled = n === 0;
        if (i.disabled) i.checked = false;
        i.parentElement.title = n === 0 ? 'Sold out' : n <= 3 ? `Only ${n} left` : '';
      });
      const btn = $('[data-add] [type="submit"]', root);
      btn.disabled = soldOut(p.id, v.id);
      btn.textContent = btn.disabled ? 'Sold out' : 'Add to bag';
      // Every colour of a style shares one search listing
      const names = p.colours.map(c => colour(c.id).name.toLowerCase());
      seo(`${p.name} ${TYPES[p.type].toLowerCase()} from Chankir in ${names.join(', ')}. Sizes XS to XL, ${money(p.price)}.`, `product.html?id=${p.id}`, {
        '@context': 'https://schema.org', '@type': 'Product', name: p.name, category: TYPES[p.type], color: names.join(', '),
        brand: { '@type': 'Brand', name: 'Chankir' },
        image: p.colours.map(c => `${SITE}/${c.img}`),
        offers: { '@type': 'Offer', url: `${SITE}/product.html?id=${p.id}`, price: p.price, priceCurrency: 'USD',
          availability: `https://schema.org/${p.colours.every(c => soldOut(p.id, c.id)) ? 'OutOfStock' : 'InStock'}` },
      });
      const more = PRODUCTS.filter(x => x.id !== p.id && x.colours.some(c => c.id === v.id)).slice(0, 4);
      $('[data-more-title]').textContent = `More in ${colour(v.id).name.toLowerCase()}`;
      $('[data-more]').innerHTML = more.map(x => card(x, v.id)).join('');
      $('[data-more-section]').hidden = !more.length;
    }
    setColour(v.id);
    document.addEventListener('chankir:stock', () => setColour(v.id));
    const form = $('[data-add]'), err = $('[data-error]');
    form.addEventListener('change', e => { if (e.target.name === 'colour') setColour(e.target.value); if (e.target.name === 'size') err.textContent = ''; });
    form.addEventListener('submit', e => {
      e.preventDefault();
      const size = form.elements.size.value;
      if (!size) { err.textContent = 'Choose a size first.'; form.querySelector('input[name="size"]').focus(); return; }
      if (!addToBag(p.id, v.id, size)) { err.textContent = `Only ${left(p.id, v.id, size)} left in size ${size}, and they're all in your bag.`; return; }
      say(`Added ${p.name} in ${colour(v.id).name}, size ${size}`);
    });
  }

  if (page === 'contact') {
    const form = $('[data-contact]');
    form.addEventListener('submit', e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const f = form.elements;
      const body = `${f.message.value}\n\n${f.name.value}\n${f.email.value}`;
      location.href = `mailto:${STORE_EMAIL}?subject=${encodeURIComponent(f.topic.value)}&body=${encodeURIComponent(body)}`;
      $('[data-sent]').textContent = 'Your email app should open with the message ready to send.';
    });
  }

  if (page === 'size') {
    // Measurements are stored in cm; the toggle rewrites cells in inches
    const cells = $$('[data-cm]');
    $$('[name="unit"]').forEach(r => r.addEventListener('change', () => {
      const inch = r.value === 'in' && r.checked;
      if (!r.checked) return;
      cells.forEach(td => {
        const [a, b] = td.dataset.cm.split('-').map(Number);
        const f = n => inch ? Math.round(n / 2.54 * 2) / 2 : n;
        td.textContent = `${f(a)}–${f(b)}`;
      });
    }));
  }
})();
