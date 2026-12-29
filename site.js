{
const root = document.documentElement, body = document.body, lang = root.lang;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const keep = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v) } catch {} };
const kept = k => { try { return localStorage.getItem(k) } catch { return null } };
const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x };

/* своё для устройства: на телефоне и планшете Android — Android, на iPhone, iPad и Mac — Apple; на других компьютерах кнопки обеих */
/* большой планшет Android называет себя компьютером с Linux: его выдают пальцы вместо мыши */
const ua = navigator.userAgent, pad = /Linux/.test(ua) && navigator.maxTouchPoints > 1 && matchMedia('(hover: none)').matches, mine = pad || /Android/i.test(ua) ? 'android' : /iPhone|iPad|iPod|Macintosh/.test(ua) ? 'apple' : '';
if (mine) $$('[data-for]').forEach(x => x.hidden = x.dataset.for !== mine);

/* язык: предлагаем, не переводим сами */
const langs = $$('.langs nav a'), code = l => langs.find(a => a.lang === l) || langs.find(a => a.lang.split('-')[0] === l.split('-')[0].replace('iw', 'he'));
for (const a of langs) a.addEventListener('click', () => keep('lang', a.lang));
const want = (navigator.languages || [navigator.language]).map(code).find(Boolean), bar = $('.offer');
if (want && want.lang !== lang && !kept('lang') && !body.matches('.nf')) {
  const a = bar.querySelector('a'); a.href = want.href; a.lang = want.lang; a.dir = want.dir; a.textContent = want.dataset.say;
  a.onclick = () => keep('lang', want.lang); bar.querySelector('button').onclick = () => { bar.hidden = true; keep('lang', lang) }; bar.hidden = false;
}
const pops = $$('.pop');
addEventListener('click', e => pops.forEach(p => p.contains(e.target) || (p.open = false)));
addEventListener('keydown', e => { if (e.key === 'Escape') for (const p of pops) if (p.open) { p.open = false; p.querySelector('summary').focus() } });

/* полка «Другие приложения» — на этой же странице; адрес не меняем: в руководстве он выбирает главу */
for (const x of $$('a[href="#more"]')) x.addEventListener('click', e => { e.preventDefault(); pops.forEach(p => p.open = false); $('#more').scrollIntoView() });

/* праздники языка и страны посетителя; в обычный день ничего нет и ничего не грузится */
if (window.Festive && $('.scene')) {
  const f = Festive.start({ hero: $('.scene'), caps: '.ledge', words: '.say', page: 'main > .wrap, main > :not(.scene) > :is(.wrap, .apps), footer > *', holiday: new URLSearchParams(location.search).get('holiday') || undefined });
  if (f.holiday) {
    const all = ['.wide', '.menu nav'].map(s => { const b = el('button', 'fest', f.label); b.type = 'button'; b.setAttribute('role', 'switch'); b.onclick = () => { f.toggle(); say() }; $(s).append(b); return b });
    const say = () => { all.forEach(b => b.setAttribute('aria-checked', !!f.on)); root.classList.toggle('festive', !!f.on) }; say();
  }
}

/* главная: список */
const data = $('#data') && JSON.parse($('#data').textContent);
if (data) {
  const G = data.goods, box = $('.secs'), tick = $('.o').cloneNode(true), other = data.sections.length - 1;
  const src = Object.fromEntries($$('.shelf button').map(b => [b.dataset.k, b.querySelector('img').src]));
  const art = k => { const i = el('img'); i.src = src[k]; i.alt = ''; i.width = i.height = 100; return i };
  const low = s => s.toLocaleLowerCase(lang).replace(/[\u064b-\u0652]/g, '').trim();
  /* слово из фразы и слово товара: падежи и число различаются только окончанием */
  const same = (a, w) => { if (a === w) return true; const n = w.length > 6 ? w.length - 2 : w.length > 3 ? w.length - 1 : 99; return a.length >= n && a.slice(0, n) === w.slice(0, n) && a.length - w.length < 4 };
  const find = t => {
    t = low(t);
    const whole = G.find(g => g.w.some(w => low(w) === t)); if (whole) return whole;
    const long = G.find(g => g.w.some(w => w.includes(' ') && t.startsWith(low(w)))); if (long) return long;
    const words = t.split(/\s+/), order = /^(en|tr)/.test(lang) ? words.slice(-1) : /^(ru|uk)/.test(lang) ? words : words.slice(0, 1);
    for (const x of order) { const g = G.find(g => g.w.some(w => !w.includes(' ') && same(x, low(w)))); if (g) return g }
  };
  const unit = /^(\d+(?:[.,]\d+)?)\s*(kg|кг|g|гр?|l|л|ml|мл|lb|oz|шт\.?|уп\.?|ק["״]ג|קילו|גרם|ליטר|كغ|كيلو|غ|ل|لتر)?(?=\s)\s*/i;
  const parse = text => text.split(/[,،;\n]/).flatMap(p => {
    if (/^(he|ar)$/.test(lang)) { const m = p.match(lang === 'he' ? /^(.*\S)\s+ו(.+)$/ : /^(.*\S)\s+و\s?(.+)$/); return m && find(m[2].replace(unit, '')) ? [m[1], m[2]] : [p] }
    return p.split(new RegExp(data.and, 'i'));
  }).map(p => p.trim()).filter(Boolean).slice(0, 12).map(p => {
    const m = p.match(unit), n = (m ? p.slice(m[0].length) : p).replace(/^(?:de la |de l[’']|des |du |de |d[’']|of |some |a |an )/i, ''), g = find(n);
    const extra = g && !g.w.some(w => same(low(n), low(w)) || low(n) === low(g.n)) && n.includes(' ');
    return { g, n: g && !extra ? g.n : n[0].toLocaleUpperCase(lang) + n.slice(1, 40), a: m ? m[1] + (m[2] ? ' ' + m[2] : '') : '' };
  });
  let L = [], touched = false;
  const draw = (fresh = []) => {
    box.replaceChildren(...data.sections.flatMap((name, i) => {
      const rows = L.filter(x => (x.g ? x.g.s : other) === i); if (!rows.length) return [];
      const s = el('div', 'sec'); s.append(el('p', '', name));
      for (const x of rows) {
        const b = el('button', 'row' + (fresh.includes(x) ? ' new' : '')); b.type = 'button'; b.setAttribute('aria-pressed', !!x.on); b.append(tick.cloneNode(true));
        if (x.g) b.append(art(x.g.k)); b.append(el('span', '', x.n)); if (x.a) b.append(el('small', '', x.a));
        if (fresh.includes(x)) b.style.animationDelay = fresh.indexOf(x) * .12 + 's';
        b.onclick = () => { touched = true; x.on = !x.on; b.setAttribute('aria-pressed', x.on); count() }; s.append(b);
      }
      return [s];
    })); count();
  };
  const count = () => $('.count').textContent = data.buy.replace('%lld', L.filter(x => !x.on).length);
  const add = text => {
    const fresh = parse(text).map(x => { const old = L.find(y => y.n === x.n); if (old) { old.on = false; old.a = x.a || old.a; return old } L.unshift(x); return x });
    if (L.length > 14) L.length = 14; draw(fresh);
  };
  /* на телефоне список ниже поля: показать, куда легли товары */
  const q = $('#q'), first = q.value, narrow = () => innerWidth <= 900, see = () => $('#list').scrollIntoView({ block: 'start' });
  $('#ask').onsubmit = e => { e.preventDefault(); touched = true; if (q.value.trim()) add(q.value); q.value = ''; narrow() ? (q.blur(), see()) : q.focus() };
  for (const b of $$('.try button')) b.onclick = () => { touched = true; add(b.textContent); if (narrow()) see() };
  L = data.start.map((k, i) => { const g = G.find(g => g.k === k); return { g, n: g.n, a: '', on: !i } });
  if (root.classList.contains('move')) {
    draw();
    const w = new IntersectionObserver(x => { if (!x[0].isIntersecting) return; w.disconnect(); setTimeout(() => { if (!touched && q.value === first) add(first) }, 700) }, { threshold: .35 }); w.observe($('#list'));
  } else add(first);

  /* рассказ отмечается по мере чтения */
  const marks = $$('.story .toc a'), chs = $$('.ch'), strip = $('.story .toc div'); let last = -1;
  const read = () => {
    let n = 0; chs.forEach((c, i) => { const on = c.getBoundingClientRect().bottom < innerHeight * .62; marks[i].classList.toggle('done', on); if (on) n = i + 1 });
    if (n !== last && strip.scrollWidth > strip.clientWidth) { const a = marks[Math.min(n, marks.length - 1)], r = a.getBoundingClientRect(), s = strip.getBoundingClientRect(); strip.scrollBy({ left: r.left + r.width / 2 - s.left - s.width / 2, behavior: 'smooth' }) } last = n;
  };
  addEventListener('scroll', read, { passive: true }); read();

  /* прилавок */
  const basket = new Set(['milk', 'bread', 'tomatoes']), much = x => '₪' + x.toFixed(2), rate = [1, 1.13, 1.06];
  const price = (g, i) => g.p * rate[i] * (1 + ((g.k.charCodeAt(0) * (i + 3)) % 9 - 4) / 40);
  const bars = data.stores.map(n => { const r = el('div', 'shop'), d = el('div'), u = el('u'), v = el('span'); v.dir = 'ltr'; d.append(u); r.append(el('span', '', n), d, v); $('.bars').append(r); return { r, u, v } });
  const weigh = () => {
    const sums = rate.map((_, i) => G.reduce((a, g) => a + (basket.has(g.k) ? price(g, i) : 0), 0)), min = Math.min(...sums), max = Math.max(...sums);
    $('.bars').hidden = !basket.size; $('.diff').textContent = basket.size ? data.diff.replace('{x}', '\u2068' + much(max - min) + '\u2069') : data.empty;
    bars.forEach((b, i) => { b.r.classList.toggle('best', sums[i] === min); b.u.style.width = max ? sums[i] / max * 100 + '%' : 0; b.v.textContent = much(sums[i]) });
    for (const b of $$('.shelf button')) b.setAttribute('aria-pressed', basket.has(b.dataset.k));
  };
  for (const b of $$('.shelf button')) b.onclick = () => { const k = b.dataset.k; basket.has(k) ? basket.delete(k) : basket.add(k); weigh() }; weigh();

  /* шесть тем */
  const looks = $$('.looks button'), show = () => looks.forEach(b => b.setAttribute('aria-pressed', b.dataset.look === (root.dataset.look || 'shuk')));
  for (const b of looks) b.onclick = () => { const v = b.dataset.look; if (v === 'shuk') { delete root.dataset.look; keep('look') } else { root.dataset.look = v; keep('look', v) } show() }; show();
}

/* руководство: обложка глав, поиск, выбор устройства */
if (body.matches('.guide')) {
  const chaps = $$('.chap'), toc = $$('.toc a'), found = $('.found'), find = $('#find'), dev = $$('.devices button');
  const plain = s => s.toLocaleLowerCase(lang).replace(/[’‘׳ʼ]/g, "'").replace(/[״“”„«»]/g, '"').replace(/ё/g, 'е');
  const device = d => { dev.forEach(b => b.setAttribute('aria-pressed', b.value === d)); for (const x of $$('.dev')) { const on = x.dataset.dev.split(' '); x.hidden = !!d && !on.includes(d); x.firstElementChild.hidden = !!d } };
  for (const b of dev) b.onclick = () => { keep('device', b.value); device(b.value); if (find.value) search() };
  const asked = new URLSearchParams(location.search).get('device'); device(dev.some(b => b.value === asked) ? asked : kept('device') || '');
  /* прочитанные главы остаются отмеченными, как купленное в списке */
  const seen = new Set((kept('read') || '').split(' ')), mark = () => toc.forEach(a => a.classList.toggle('done', seen.has(a.hash.slice(1)))); mark();
  const open = () => {
    let id; try { id = decodeURIComponent(location.hash.slice(1)) } catch { id = '' }
    const at = id && document.getElementById(id), chap = at && at.closest('.chap');
    chaps.forEach(c => c === chap ? c.removeAttribute('hidden') : c.setAttribute('hidden', 'until-found'));
    body.classList.add('ready'); body.classList.toggle('open', !!chap);
    toc.forEach(a => chap && a.hash === '#' + chap.id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    if (!chap) { if (id === 'all') scrollTo({ top: 0, behavior: 'instant' }); return }
    seen.add(chap.id); keep('read', [...seen].join(' ').trim()); mark();
    chap.querySelectorAll('img').forEach(i => i.loading = 'eager'); find.value = ''; found.replaceChildren(); $('.toc').hidden = false;
    at === chap ? scrollTo({ top: 0, behavior: 'instant' }) : at.scrollIntoView({ behavior: 'instant' });
    if (at === chap && innerWidth <= 900) chap.scrollIntoView({ behavior: 'instant' });
  };
  for (const c of chaps) c.addEventListener('beforematch', () => { if (location.hash !== '#' + c.id) history.replaceState(null, '', '#' + c.id); setTimeout(open) });
  const search = () => {
    const words = plain(find.value).split(/\s+/).filter(Boolean); found.replaceChildren(); $('.toc').hidden = !!words.length; if (!words.length) return;
    /* конец слова открыт: «списки» находит и «списка» */
    const stems = words.map(w => w.length > 5 ? w.slice(0, -2) : w.length > 3 ? w.slice(0, -1) : w), hits = [];
    for (const c of chaps) {
      const title = c.querySelector('h2').textContent; let at = c.id, head = title, text = '';
      const flush = () => { const p = plain(title + ' ' + head + ' ' + text); if (stems.every(s => p.includes(s))) hits.push({ at, title, head, text, w: (stems.every(s => plain(head).includes(s)) ? 2 : 0) + (at === c.id ? 1 : 0) }); text = '' };
      const walk = n => { for (const x of n.children) { if (x.hidden || x.matches('.up,.step,h2')) continue; if (x.matches('h3')) { flush(); at = x.id; head = x.textContent } else if (x.matches('.dev')) walk(x); else text += ' ' + x.textContent } };
      walk(c); flush();
    }
    hits.sort((a, b) => b.w - a.w);
    if (!hits.length) return found.append(el('p', '', found.dataset.none));
    for (const h of hits.slice(0, 12)) {
      const a = el('a'), s = el('small'), i = Math.max(0, plain(h.text).indexOf(stems[0])), from = Math.max(0, h.text.lastIndexOf(' ', i - 40)); a.href = '#' + h.at;
      s.textContent = (from ? '…' : '') + h.text.slice(from, from + 150).trim() + (h.text.length > from + 150 ? '…' : ''); a.append(el('b', '', h.head === h.title ? h.title : h.title + ': ' + h.head), s); found.append(a);
    }
  };
  find.oninput = search; found.addEventListener('click', e => { const a = e.target.closest('a'); if (a && a.hash === location.hash) open() });
  addEventListener('hashchange', open); open();
}

/* сообщение об ошибке: приложение передаёт отчёт в адресе */
const form = $('#rf');
if (form) {
  const p = new URLSearchParams(location.search), f = form.elements; f.report.value = p.get('report') || ''; f.what.value = p.get('what') || '';
  if (location.search) history.replaceState(null, '', location.pathname);
  form.onsubmit = e => {
    e.preventDefault(); const line = f.what.value.trim().split('\n')[0].slice(0, 80);
    const u = new URLSearchParams({ template: 'problem.yml', labels: 'problem', title: line, what: f.what.value.trim().slice(0, 1500), steps: f.steps.value.trim().slice(0, 1000), report: f.report.value.trim().slice(0, 3000) });
    open(form.dataset.repo + '/issues/new?' + u, '_blank', 'noopener');
  };
  $('#cp').onclick = async e => { const b = e.currentTarget, t = b.textContent; try { await navigator.clipboard.writeText(f.report.value) } catch { const x = el('textarea'); x.value = f.report.value; body.append(x); x.select(); document.execCommand('copy'); x.remove() } b.textContent = b.dataset.ok; setTimeout(() => b.textContent = t, 2500) };
}
}
