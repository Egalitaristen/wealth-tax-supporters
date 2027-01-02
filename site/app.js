'use strict';
/* Wealth Tax Supporters: a static, single-page front end over data/*.json built by scripts/build_site.py. */
const REPO = 'Egalitaristen/wealth-tax-supporters';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const enc = encodeURIComponent;
const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '';
const fmt = n => Number(n || 0).toLocaleString('en');
const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const year = d => (d || '').slice(0, 4);
const issueUrl = (title, fields = {}) =>
  `https://github.com/${REPO}/issues/new?template=data-report.yml&title=${enc(title)}` +
  Object.entries(fields).map(([k, v]) => `&${k}=${enc(v)}`).join('');
// The site's own report-a-mistake form (no account needed), prefilled with the country, entry and name where known.
const reportUrl = (fields = {}) => '/report' + (Object.keys(fields).length ? '?' + new URLSearchParams(fields) : '');
const DISCORD = 'https://discord.gg/yCjEK47aeh';
// The site's own suggestion form (no account needed), prefilled with a country and place where known.
const suggestUrl = (fields = {}) => '/contribute' + (Object.keys(fields).length ? '?' + new URLSearchParams(fields) : '') + '#suggest';
const githubSuggestUrl = (fields = {}) =>
  `https://github.com/${REPO}/issues/new?template=suggest-supporter.yml` + Object.entries(fields).map(([k, v]) => `&${k}=${enc(v)}`).join('');
const ext = (href, text, cls = '') => `<a class="${cls}" href="${esc(href)}" target="_blank" rel="noopener noreferrer nofollow">${text}</a>`;

const TYPE = {politician: 'Politician', party: 'Party', government_body: 'Council or public body', academic: 'Academic', economist: 'Economist', think_tank: 'Think tank', ngo_campaign: 'Campaign group', union: 'Union', union_official: 'Union official', journalist: 'Commentator', media_outlet: 'Media outlet', legal_tax_professional: 'Legal or tax expert', wealthy_individual: 'Wealthy individual', business_leader: 'Business leader', faith: 'Faith leader or body', cultural_figure: 'Cultural figure', campaigner: 'Campaigner', international_body: 'International body', funder: 'Funder', other: 'Other'};
const TYPES_PL = {politician: 'Politicians', party: 'Parties', government_body: 'Councils and bodies', academic: 'Academics', economist: 'Economists', think_tank: 'Think tanks', ngo_campaign: 'Campaign groups', union: 'Unions', union_official: 'Union officials', journalist: 'Commentators', media_outlet: 'Media outlets', legal_tax_professional: 'Legal and tax experts', wealthy_individual: 'Wealthy individuals', business_leader: 'Business leaders', faith: 'Faith', cultural_figure: 'Cultural figures', campaigner: 'Campaigners', international_body: 'International bodies', funder: 'Funders', other: 'Others'};
const typeSlug = c => (TYPES_PL[c] || c).toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');
const typeFromSlug = sl => Object.keys(TYPES_PL).find(c => typeSlug(c) === sl) || '';
const DES = {annual_net_wealth: 'Annual net wealth tax', one_off_levy: 'One-off wealth levy', billionaire_minimum: 'Billionaire minimum tax', unrealised_gains: 'Tax on unrealised gains', partial_wealth: 'Partial wealth tax', defend_existing: 'Keep an existing wealth tax', wealth_tax_unspecified: 'A wealth tax, design open'};
const EVT = {open_letter: 'Open letter', motion_signature: 'Signed a motion', motion: 'Motion', vote: 'Vote', campaign: 'Campaign', op_ed: 'Op-ed', editorial: 'Editorial', speech: 'Speech', statement: 'Statement', policy_adoption: 'Adopted policy', publication: 'Publication', report: 'Report', funding: 'Funding', coalition_membership: 'Coalition member', interview: 'Interview', manifesto: 'Manifesto', bill_sponsorship: 'Bill sponsor', testimony: 'Testimony', social_post: 'Social post', petition: 'Petition', other: 'Other'};
const PLAT = {official_page: 'Official page', website: 'Website', x: 'X', bluesky: 'Bluesky', mastodon: 'Mastodon', instagram: 'Instagram', facebook: 'Facebook', youtube: 'YouTube', tiktok: 'TikTok', linkedin: 'LinkedIn', substack: 'Substack', wikipedia: 'Wikipedia'};
const GRADE = {A: 'Explicit', B: 'Named', C: 'Implied'};
const GRADE_LONG = {A: 'Explicit support: a formal act or a specific proposal', B: 'Named support for a wealth tax', C: 'Implied support, read from context'};
const LEVEL = {national: 'National', regional: 'Regional', local: 'Local', supranational: 'International'};
// Public opinion polls from meta.json: [{support, support_text, oppose, scope, question, pollster, commissioned_by, published, url, ...}]
const pollFig = p => `${Math.round(p.support)}%`;  // a clear whole percentage; the nuance is on the poll's own page
const pollDate = d => { const [y, m] = String(d || '').split('-'); return m ? new Date(+y, +m - 1, 1).toLocaleString('en', {month: 'short', year: 'numeric'}) : (y || ''); };
const pollSource = p => [p.pollster, p.commissioned_by ? `for ${p.commissioned_by}` : '', pollDate(p.published)].filter(Boolean).join(', ');
const glyph = g => `<i class="g ${esc(g)}" title="${esc(GRADE_LONG[g] || '')}"></i>`;
const label = (map, k) => map[k] || String(k || '').replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());
// People rows from build_site.py
const P_ = {id: 0, name: 1, kind: 2, type: 3, role: 4, aff: 5, level: 6, loc: 7, grade: 8, n: 9, first: 10, last: 11, des: 12, notes: 13, web: 14, party: 15, other: 16, prof: 17, qid: 18};
const E_ = {actor: 0, date: 1, grade: 2, type: 3, des: 4, detail: 5, quote: 6, url: 7, title: 8, pub: 9, archive: 10, id: 11};

// ---------- data ----------
const cache = {};
// The build stamps a hash of the data files into the page, so each deploy fetches fresh data instead of a cached copy (data is cached for five minutes).
const DV = document.querySelector('meta[name=data-version]')?.content || '';
const getJSON = url => cache[url] || (cache[url] = fetch(DV ? `${url}?v=${DV}` : url).then(r => { if (!r.ok) throw new Error(r.status + ' ' + url); return r.json(); }));
const FLAGS = {};  // register folder -> flag file code, from the world data
const OLD = {};  // old folder code -> folder, so an old ?country=fr link still works after a rename
const folderOf = s => OLD[s] || s;
const WORLD = () => getJSON('/data/world.json').then(W => { for (const c of [...W.countries, ...(W.bodies || [])]) { FLAGS[c.slug] = c.flag; if (c.code && c.code !== c.slug) OLD[c.code] = c.slug; } return W; });
const INDEX = () => getJSON('/data/index.json');
// The world outlines are two thirds of the world file and only the map pages draw them, so they load on their own.
const mapReady = async W => { if (!W.paths) W.paths = (await getJSON('/data/map.json')).paths; };
async function drawWorld(W, opts) {
  await mapReady(W);
  const box = $('#world');
  return box && box.isConnected ? worldMap(box, W, opts) : () => {};
}
const prepared = {};
function loadCountry(slug) {
  return prepared[slug] || (prepared[slug] = getJSON(`/data/${slug}.json`).then(D => {
    D.byId = Object.fromEntries(D.P.map(p => [p[P_.id], p]));
    // C[8] is an index into UP, the parent's place path; rebuild the unit's own path from it.
    if (D.UP) D.C.forEach(c => { if (typeof c[8] === 'number') c[8] = (D.UP[c[8]] ? D.UP[c[8]] + ' > ' : '') + c[0]; });
    D.evBy = {};
    D.E.forEach(e => (D.evBy[e[E_.actor]] = D.evBy[e[E_.actor]] || []).push(e));
    // Every place that can be selected: map units (C) and unmapped units with people (O).
    D.places = [
      ...D.C.map(c => ({name: c[0], path: c[8], ids: c[6], state: c[2], sweep: c[3], notes: c[5], mapped: true})),
      ...D.O.map(o => ({name: o[0], path: o[5], ids: o[4], state: 'support', sweep: o[2], notes: o[3], mapped: false}))];
    // The list of places to browse: every area and every region above it, counting everyone inside.
    // Built in one pass with maps: a commune map has tens of thousands of places.
    const own = new Map(), agg = new Map();
    D.places.forEach(pl => {
      own.set(pl.path, pl);
      const parts = pl.path.split(' > ');
      for (let i = 1; i < parts.length; i++) {
        const path = parts.slice(0, i + 1).join(' > ');
        const a = agg.get(path) || agg.set(path, {ids: new Set(), mapped: false}).get(path);
        pl.ids.forEach(x => a.ids.add(x));
        if (pl.mapped) a.mapped = true;
      }
    });
    D.placeList = [...agg].map(([path, a]) => { const o = own.get(path);
      return {path, name: path.split(' > ').pop(), n: a.ids.size, state: o ? o.state : 'support', notes: o ? o.notes : '', mapped: a.mapped}; });
    // A city-state is both a region and its only area (Berlin in Berlin): list it once.
    const byPath = new Map(D.placeList.map(p => [p.path, p]));
    D.placeList = D.placeList.filter(pl => { const parts = pl.path.split(' > '), parent = byPath.get(parts.slice(0, -1).join(' > '));
      return !(parent && parts.length > 2 && parts[parts.length - 1] === parts[parts.length - 2] && parent.n === pl.n) || !pl.mapped; });
    const root = D.places.find(pl => !pl.path.includes(' > '));
    D.nationalOnly = root ? root.ids.length : 0;
    return D;
  }));
}
function idsForPlace(D, path) {
  const out = new Set();
  D.places.forEach(pl => { if (pl.path === path || pl.path.startsWith(path + ' > ')) pl.ids.forEach(i => out.add(i)); });
  return out;
}
const rank = p => ({A: 0, B: 1, C: 2}[p[P_.grade]] ?? 3);
const byStrength = (a, b) => rank(a) - rank(b) || b[P_.n] - a[P_.n] || (b[P_.last] || '').localeCompare(a[P_.last] || '') || a[P_.name].localeCompare(b[P_.name]);
const placeShort = loc => { const p = (loc || '').split('>').map(s => s.trim()).filter(Boolean); return p.length > 1 ? p.slice(-2).join(', ') : (p[0] || ''); };

// ---------- routing ----------
const main = $('#main');
let leaving = () => {};
function go(url, {replace = false} = {}) {
  history[replace ? 'replaceState' : 'pushState'](null, '', url);
  render(true);
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[href]');
  if (!a || a.target || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const u = new URL(a.href, location.href);
  if (u.origin !== location.origin || /^\/(data|download)\//.test(u.pathname) || a.hasAttribute('download')) return;
  e.preventDefault();
  closePalette();
  if (u.pathname === location.pathname && u.search === location.search) {
    if (u.hash) { history.replaceState(null, '', u.hash); scrollToHash(); } else window.scrollTo({top: 0});
    return;
  }
  go(u.pathname + u.search + u.hash);
});
window.addEventListener('popstate', () => render(false));
function scrollToHash() {
  const el = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (el) el.scrollIntoView({block: 'start'});
}
async function render(fresh) {
  leaving(); leaving = () => {};
  if (location.pathname === '/suggest') history.replaceState(null, '', '/contribute' + location.search + '#suggest');  // merged into Contribute
  if (location.pathname === '/polls') history.replaceState(null, '', '/resources?kind=poll');  // polls moved into Resources
  if (location.pathname === '/' && location.hash === '#countries') history.replaceState(null, '', '/countries');  // old links to the section
  const parts = location.pathname.split('/').filter(Boolean).map(decodeURIComponent);
  const params = new URLSearchParams(location.search);
  setCanonical();
  $('.top').classList.remove('menu-open'); $('#menu').setAttribute('aria-expanded', 'false');
  $$('.nav a, .fb-link').forEach(a => a.removeAttribute('aria-current'));
  try {
    const W = await WORLD();
    $('#built').textContent = `Data built ${W.built} · ${W.countries.length} countries · ${fmt(W.unique_supporters != null ? W.unique_supporters : W.countries.reduce((n, c) => n + c.supporters, 0))} supporters`;
    const country = W.countries.find(c => c.slug === (parts[0] || '').toLowerCase()) || (W.bodies || []).find(c => c.slug === (parts[0] || '').toLowerCase());
    if (!parts.length) await home(W);
    else if (parts[0] === 'countries' && parts.length === 1) await countriesPage(W);
    else if (parts[0] === 'resources' && parts.length === 1) await resourcesPage(W);
    else if (parts[0] === 'resources' && parts.length === 2 && parts[1] === 'polls') { history.replaceState(null, '', '/resources?kind=poll'); await resourcesPage(W); }
    else if (parts[0] === 'resources' && parts.length === 2) await resourcePage(W, parts[1]);
    else if (parts[0] === 'arguments' && parts.length <= 2) await argumentsPage(parts[1] || 'hub');
    else if (parts[0] === 'measures' && parts.length === 2) await measurePage(parts[1]);
    else if (parts[0] === 'parliaments' && parts.length === 1) await parliamentsPage(W);
    else if (parts[0] === 'method' && parts.length === 1) methodPage(W);
    else if (parts[0] === 'about' && parts.length === 1) aboutPage(W);
    else if (parts[0] === 'changelog' && parts.length === 1) await changelogPage(W);
    else if (parts[0] === 'directory' && parts.length === 1) await globalDirectory(W, params);
    else if (parts[0] === 'directory' && parts.length === 2 && typeFromSlug(parts[1])) { params.set('type', typeFromSlug(parts[1])); await globalDirectory(W, params); }
    else if ((parts[0] === 'contribute' || parts[0] === 'suggest') && parts.length === 1) contributePage(W, params);
    else if (parts[0] === 'calculator' && parts.length === 1) calcPage(params);
    else if (parts[0] === 'wealth-inequality' && parts.length <= 2) await inequalityRoute(parts[1], params);
    else if (parts[0] === 'feedback' && parts.length === 1) feedbackPage(params);
    else if (parts[0] === 'report' && parts.length === 1) reportPage(params);
    else if (parts[0] === 'quiz' && parts.length === 1) await quizPage();
    else if (parts[0] === 'volunteer' && parts.length === 1) await volunteerPage(params);
    else if (parts[0] === 'certificate' && parts.length === 1) await certificatePage(params);
    else if (country && parts.length === 1) await countryPage(country.slug, params);
    else if (country && parts.length === 2 && SECTIONS[parts[1]]) await countryPage(country.slug, params, parts[1]);
    else if (country && parts.length === 3 && parts[1] === 'seats') { params.set('level', parts[2]); await countryPage(country.slug, params, 'seats'); }
    else if (country && parts.length === 2) await personPage(country.slug, parts[1]);
    else notFound();
    const navKey = {countries: '/countries', parliaments: '/parliaments', directory: '/directory', arguments: '/arguments', resources: '/resources', calculator: '/calculator', 'wealth-inequality': '/wealth-inequality', method: '/method', about: '/about', changelog: '/changelog', contribute: '/contribute', suggest: '/contribute', feedback: '/feedback', report: '/feedback', quiz: '/quiz', certificate: '/quiz', volunteer: '/quiz'}[parts[0]] || null;
    if (navKey) $$('.nav a, .fb-link').forEach(a => { if (a.getAttribute('href') === navKey) a.setAttribute('aria-current', 'page'); });
  } catch (err) {
    console.error(err);
    main.innerHTML = `<div class="wrap page-head"><div class="kicker">Something went wrong</div><h1>Could not load the data.</h1>
      <p class="lede" style="margin-top:20px">Try reloading the page. If you opened the file directly, serve the built site instead: <code>python scripts/serve.py</code>.</p></div>`;
  }
  if (location.hash) {
    // Scroll at once, again on the next frame, and again when the fonts arrive (they change line heights above the target). A hidden tab never runs frames.
    const h = location.hash, t0 = Date.now();
    scrollToHash();
    requestAnimationFrame(scrollToHash);
    if (document.fonts) document.fonts.ready.then(() => { if (location.hash === h && Date.now() - t0 < 2000) scrollToHash(); });
  }
  else if (fresh) window.scrollTo({top: 0});
}
// A page the server has no HTML of its own for (a person, a tab) is the shell, so the app points the canonical link at the address it is showing,
// without the query string, so that a shared calculator link or a filtered list is not counted as another copy. It always names the real
// domain, so the workers.dev address is not listed as a second site.
function setCanonical() {
  let l = document.querySelector('link[rel="canonical"]');
  if (!l) { l = document.createElement('link'); l.rel = 'canonical'; document.head.appendChild(l); }
  const polls = location.pathname === '/resources' && location.search === '?kind=poll';  // the polls list has its own share card and canonical address
  l.href = 'https://wealthtaxsupporters.com' + (location.pathname.replace(/\/+$/, '') || '/') + (polls ? '?kind=poll' : '');
}
function setTitle(t) { document.title = t ? `${t} · Wealth Tax Supporters` : 'Wealth Tax Supporters: who backs a wealth tax near you?'; }
function notFound() {
  setTitle('Not found');
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">404</div><h1>Nothing <em>here.</em></h1>
    <p class="lede" style="margin:22px 0 28px">This page does not exist, or the entry has moved. Try searching for the person, organisation or place.</p>
    <p><a class="btn" href="/">Back to the start</a></p></div><div style="height:80px"></div>`;
}

// ---------- search ----------
let SEARCH = null;
async function searchData() {
  if (SEARCH) return SEARCH;
  const [I, W, ARGS] = await Promise.all([INDEX(), WORLD(), getJSON('/data/arguments.json').catch(() => [])]);
  const cname = Object.fromEntries(W.countries.map(c => [c.slug, c.name])), ciso = Object.fromEntries(W.countries.map(c => [c.slug, c.iso2]));
  SEARCH = {
    people: I.people.map(r => ({slug: r[0], id: r[1], name: r[2], type: r[3], role: r[4], place: r[5], grade: r[6], n: r[7], qid: r[8] || '',
      nkey: norm(r[2]), key: norm([r[2], r[4], r[5], TYPE[r[3]] || '', TYPES_PL[r[3]] || '', cname[r[0]]].join(' '))})),
    places: I.places.map(r => ({slug: r[0], path: r[1], n: r[2], name: r[1].split(' > ').pop(), key: norm(r[1])})),
    countries: W.countries.map(c => ({slug: c.slug, name: c.name, n: c.supporters, key: norm(c.name + ' ' + c.iso2)})),
    arguments: ARGS.map(a => ({slug: a.slug, short: a.short, objection: a.objection, key: norm(a.key)})),
    cname, ciso};
  // One entry per person: the same Wikidata id on several countries' registers is one person. The entry shown is the one with the
  // strongest evidence; `also` lists the other countries, and `key` holds every country name so a search for any of them still finds it.
  const best = (a, b) => ('ABC'.indexOf(a.grade) - 'ABC'.indexOf(b.grade)) || (b.n - a.n);
  const byQid = new Map(), one = [];
  for (const p of SEARCH.people) {
    if (!p.qid) { one.push(p); continue; }
    if (!byQid.has(p.qid)) byQid.set(p.qid, []);
    byQid.get(p.qid).push(p);
  }
  for (const [qid, grp] of byQid) {
    // Show the person under their home country when it is known, otherwise under the strongest entry.
    grp.sort((x, y) => ((y.slug === (W.home || {})[qid]) - (x.slug === (W.home || {})[qid])) || best(x, y));
    // A home country with no register of its own for this person (Piketty is French, and France's register does not list him) is still
    // the country shown; the link goes to the strongest entry and `also` lists every register that has one.
    const hs = (W.home || {})[qid], away = hs && !grp.some(p => p.slug === hs);
    one.push(grp.length === 1 ? grp[0] : Object.assign({}, grp[0], {also: (away ? grp : grp.slice(1)).map(p => p.slug), disp: away ? hs : grp[0].slug, key: grp.map(p => p.key).join(' ') + (away ? ' ' + norm(cname[hs] || '') : ''), n: grp.reduce((s, p) => s + p.n, 0), all: grp}));
  }
  SEARCH.uniq = one;
  return SEARCH;
}
function runSearch(S, q, f = {}) {
  const toks = norm(q).trim().split(/\s+/).filter(Boolean), active = !!(f.country || f.type || f.grade);
  if (!toks.length && !active) return null;
  const hit = k => toks.every(t => k.includes(t));
  const countries = active ? [] : S.countries.filter(c => hit(c.key));
  const args = (active || !toks.length) ? [] : S.arguments.filter(a => hit(a.key)).slice(0, 4);
  const places = S.places.filter(p => (!f.type && !f.grade) && (!f.country || p.slug === f.country) && toks.length && (hit(norm(p.name)) || (toks.length > 1 && hit(p.key))))
    .sort((a, b) => (norm(b.name).startsWith(toks[0]) - norm(a.name).startsWith(toks[0])) || b.n - a.n).slice(0, 6);
  const people = (f.country ? S.people : S.uniq).filter(p => hit(p.key) && (!f.country || p.slug === f.country) && (!f.type || p.type === f.type) && (!f.grade || p.grade === f.grade)).map(p => {
    let s = 0;
    if (toks.length) { if (p.nkey.startsWith(toks[0])) s += 4; else if (p.nkey.split(/\s+/).some(w => w.startsWith(toks[0]))) s += 3; else if (hit(p.nkey)) s += 2; }
    s += {A: .6, B: .3, C: 0}[p.grade] || 0;
    return [s + Math.min(p.n, 10) / 40, p];
  }).sort((a, b) => b[0] - a[0]).map(x => x[1]);
  return {countries, args, places, people: people.slice(0, 14), total: people.length};
}
function mark(text, q) {
  const toks = norm(q).trim().split(/\s+/).filter(t => t.length > 1);
  let out = esc(text);
  if (!toks.length) return out;
  const n = norm(text);
  // Highlight the first match of the first token only when lengths line up (no accents changed lengths).
  if (n.length !== text.length) return out;
  const i = n.indexOf(toks[0]);
  if (i < 0) return out;
  return esc(text.slice(0, i)) + '<mark>' + esc(text.slice(i, i + toks[0].length)) + '</mark>' + esc(text.slice(i + toks[0].length));
}
function resultsHtml(S, res, q) {
  if (!res) return '';
  const groups = [];
  if (res.countries.length) groups.push(`<div class="rgroup">Countries</div>` + res.countries.map(c =>
    `<a class="ritem" href="/${c.slug}"><span class="rm"><span class="rn">${flag(c.slug)}${mark(c.name, q)}</span><span class="rs">${fmt(c.n)} on record so far</span></span><span class="rc">Country</span></a>`).join(''));
  if (res.args.length) groups.push(`<div class="rgroup">Arguments</div>` + res.args.map(a =>
    `<a class="ritem" href="/arguments/${a.slug}"><span class="rm"><span class="rn">${mark(a.short, q)}</span><span class="rs">“${esc(a.objection)}”</span></span><span class="rc">Argument</span></a>`).join(''));
  if (res.places.length) groups.push(`<div class="rgroup">Places</div>` + res.places.map(p =>
    `<a class="ritem" href="/${p.slug}?place=${enc(p.path)}"><span class="rm"><span class="rn">${mark(p.name, q)}</span><span class="rs">${esc(p.path)}</span></span><span class="rc">${fmt(p.n)}</span></a>`).join(''));
  if (res.people.length) groups.push(`<div class="rgroup">People and organisations${res.total > res.people.length ? ` · top ${res.people.length} of ${fmt(res.total)}` : ''}</div>` + res.people.map(p =>
    `<a class="ritem" href="/${p.slug}/${enc(p.id)}">${glyph(p.grade)}<span class="rm"><span class="rn">${mark(p.name, q)}</span><span class="rs">${esc([TYPE[p.type], p.role, p.place].filter(Boolean).join(' · '))}</span></span><span class="rc" title="${esc((p.disp && p.disp !== p.slug ? p.also : [p.slug, ...(p.also || [])]).map(s => S.cname[s]).join(', '))}">${flag(p.disp || p.slug) || esc(S.ciso[p.disp || p.slug])}${p.also ? ` +${p.also.length}` : ''}</span></a>`).join(''));
  return groups.join('') || `<div class="rempty">${q.trim() ? `No match for “${esc(q)}”.` : 'No one matches these filters.'} Try a surname, a town, or a type such as “economists”, or loosen the filters.</div>`;
}
// A "Filters" button that opens a small panel (country, who, strength). Collapsed until asked for; the count shows what is on.
function filterBar(root, onChange) {
  root.classList.add('fbar');
  root.innerHTML = '<button type="button" class="fbtn" aria-expanded="false"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h14M6 10h8M9 15h2"/></svg>Filters<b class="fcount" hidden></b></button>';
  const btn = $('.fbtn', root), panel = document.createElement('div');
  panel.className = 'fpanel'; panel.hidden = true; root.append(panel);
  const fill = () => searchData().then(S => {
    const countries = S.countries.slice().sort((a, b) => a.name.localeCompare(b.name));
    const types = [...new Set(S.people.map(p => p.type))].sort((a, b) => (TYPES_PL[a] || a).localeCompare(TYPES_PL[b] || b));
    panel.innerHTML = `<label>Country<select data-f="country"><option value="">All countries</option>${countries.map(c => `<option value="${esc(c.slug)}">${esc(c.name)}</option>`).join('')}</select></label>
      <label>Who<select data-f="type"><option value="">Everyone</option>${types.map(t => `<option value="${esc(t)}">${esc(TYPES_PL[t] || TYPE[t] || t)}</option>`).join('')}</select></label>
      <label>Strength of evidence<select data-f="grade"><option value="">Any</option>${['A', 'B', 'C'].map(g => `<option value="${g}">${esc(GRADE[g])}</option>`).join('')}</select></label>
      <button type="button" class="flink" data-clear>Clear</button>`;
  });
  let filled = false;
  const get = () => Object.fromEntries($$('select[data-f]', panel).map(s => [s.dataset.f, s.value]));
  const sync = () => { const n = Object.values(get()).filter(Boolean).length, c = $('.fcount', root); c.hidden = !n; c.textContent = n; root.classList.toggle('on', n > 0); };
  btn.addEventListener('click', e => { e.preventDefault(); if (!filled) { filled = true; fill(); } panel.hidden = !panel.hidden; btn.setAttribute('aria-expanded', String(!panel.hidden)); });
  panel.addEventListener('change', () => { sync(); onChange(); });
  panel.addEventListener('click', e => { if (e.target.closest('[data-clear]')) { $$('select', panel).forEach(s => { s.value = ''; }); sync(); onChange(); } });
  return get;
}
// Enter opens the directory filtered by what was typed. Only when the reader has moved to a result with the arrow keys does Enter open that result instead.
function goDirectory(q, f = {}) {
  const u = new URLSearchParams({q: q.trim()});
  ['country', 'type', 'grade'].forEach(k => { if (f[k]) u.set(k, f[k]); });
  go('/directory?' + u);
}
function attachSearch(input, box, {onOpen = () => {}, onClose = () => {}, onGo = () => {}, filters = () => ({})} = {}) {
  let act = -1, moved = false;
  const items = () => $$('.ritem', box);
  const setAct = i => { const it = items(); act = Math.max(-1, Math.min(it.length - 1, i)); it.forEach((el, j) => el.classList.toggle('act', j === act)); if (it[act]) it[act].scrollIntoView({block: 'nearest'}); };
  const update = async () => {
    const S = await searchData(), q = input.value;
    const res = runSearch(S, q, filters());
    box.innerHTML = resultsHtml(S, res, q);
    box.hidden = !res; act = -1; moved = false;
    if (res) { setAct(0); onOpen(); } else onClose();
  };
  input.addEventListener('input', update);
  input.addEventListener('focus', () => { searchData(); if (input.value.trim()) update(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); moved = true; setAct(act + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); moved = true; setAct(act - 1); }
    else if (e.key === 'Enter') {
      const it = items()[act];
      if (moved && it) { e.preventDefault(); it.click(); }
      else if (input.value.trim()) { e.preventDefault(); onGo(); goDirectory(input.value, filters()); }
    }
  });
  return update;
}
// The palette opens from the header button or the "/" key.
const pal = $('#palette'), palQ = $('#pal-q'), palRes = $('#pal-res');
function openPalette(q = '') {
  pal.hidden = false; palQ.value = q; palQ.focus();
  if (q || Object.values(palFilters()).some(Boolean)) palUpdate(); else palRes.innerHTML = `<div class="rempty">Search ${'people, organisations, places and countries'}. Use ↑ ↓ and Enter. Open Filters to narrow by country, who or strength.</div>`;
  searchData();
}
function closePalette() { if (!pal.hidden) pal.hidden = true; }
let palFilters = () => ({});
const palUpdate = attachSearch(palQ, palRes, {onClose: () => { palRes.hidden = false; palRes.innerHTML = ''; }, onGo: () => closePalette(), filters: () => palFilters()});
palFilters = filterBar($('#pal-f'), () => { palRes.hidden = false; palUpdate(); });
$('#open-search').addEventListener('click', () => openPalette());
['pointerenter', 'touchstart', 'focus'].forEach(ev => $('#open-search').addEventListener(ev, () => searchData(), {once: true, passive: true}));
$('#pal-close').addEventListener('click', closePalette);
pal.addEventListener('click', e => { if (e.target === pal) closePalette(); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closePalette();
  const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
  if (!typing && (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'))) { e.preventDefault(); openPalette(); }
});

// ---------- theme ----------
const dark = () => document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
$('#theme').addEventListener('click', () => {
  const t = dark() ? 'light' : 'dark';
  document.documentElement.dataset.theme = t;
  try { localStorage.setItem('theme', t); } catch (e) { /* storage blocked: the choice lasts for this page only */ }
  window.dispatchEvent(new Event('themechange'));
});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => window.dispatchEvent(new Event('themechange')));
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

// ---------- tooltip ----------
const tip = $('#tip');
function showTip(html, x, y) { tip.innerHTML = html; tip.hidden = false; tip.style.left = x + 'px'; tip.style.top = y + 'px'; }
function hideTip() { tip.hidden = true; }
window.addEventListener('scroll', hideTip, {passive: true});

// Supporters sitting / seats, one line per national chamber (one or two), named as the country names it.
function countryRows(cs) {
  return cs.slice().sort((a, b) => b.supporters - a.supporters).map(c => {
    const ch = c.chambers || [];
    return `
      <a class="crow" href="/${c.slug}">
        <span class="iso">${flag(c.slug) || esc(c.iso2)}</span>
        <span class="nm">${esc(c.name)}</span>
        <span class="st inl"><b>${fmt(c.supporters)}</b> <span>on record so far</span></span>
        <span class="st hide-s seatcol">${ch.length ? ch.map(x => `<span class="sl"><span title="${esc(x[0])}">${esc(x[0])}</span> <b>${fmt(x[2])}<i> / ${fmt(x[1])}</i></b></span>`).join('') : '<b>·</b>'}</span>
        <span class="st hide-s"><b>${c.units ? fmt(c.units_with_supporters) + '<i> / ' + fmt(c.units) + '</i>' : '·'}</b><span>areas with a supporter</span></span>
        <span class="arrow">→</span>
      </a>`;
  }).join('');
}
// The world map and the countries list, shared by the home page and /countries.
function countriesBlock(cs) {
  return `<div class="worldmap" id="world">
      <div class="crumb"></div>
      <div class="zoomer"><button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">−</button><button type="button" data-z="fit" aria-label="Show the whole world">⤢</button></div>
    </div>
    <div class="countries">${countryRows(cs)}
      <a class="crow add" href="/contribute"><span class="iso">+</span><span class="nm">Your country next?</span><span class="st hide-s"></span><span class="st hide-s"></span><span class="st"><span class="muted">Start a register</span></span><span class="arrow">→</span></a>
    </div>`;
}
async function countriesPage(W) {
  setTitle('Countries');
  const cs = W.countries;
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">The map so far</div><h1>Country <em>by</em> country</h1>
    <p class="lede" style="margin-top:18px">${cs.length} countries so far. Each is researched separately, from parliaments and councils down to unions and open letters. Pick one to see who is on record there.</p></div>
    <div class="wrap" style="margin-top:24px">${countriesBlock(cs)}</div><div style="height:72px"></div>`;
  let stopWorld = () => {};
  leaving = () => stopWorld();
  drawWorld(W).then(stop => { stopWorld = stop; });
}
// Seats of every legislature we chart: supranational bodies first, then countries. Dots lit are sitting supporters found so far.
function parliamentRows(items, slugOf) {
  return items.map(c => {
    const ch = c.chambers || [];
    return `
      <a class="crow par" href="${slugOf(c)}">
        <span class="iso">${flag(c.slug) || esc(c.iso2 || c.slug.toUpperCase())}</span>
        <span class="nm">${esc(c.name)}</span>
        <span class="st seatcol">${ch.map(x => `<span class="sl"><span title="${esc(x[0])}">${esc(x[0])}</span> <b>${fmt(x[2])}<i> / ${fmt(x[1])}</i></b></span>`).join('')}</span>
        <span class="arrow">→</span>
      </a>`;
  }).join('');
}
async function parliamentsPage(W) {
  setTitle('Parliaments');
  const cs = W.countries.filter(c => (c.chambers || []).length).sort((a, b) => litTotal(b) - litTotal(a) || a.name.localeCompare(b.name));
  const bodies = W.bodies || [], planned = W.planned || [];
  const seatsAll = [...cs, ...bodies].reduce((n, c) => n + (c.chambers || []).reduce((m, x) => m + x[1], 0), 0);
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Political maps</div><h1>Who <em>sits</em> where</h1>
    <p class="lede" style="margin-top:18px">One dot per seat, lit where a sitting member has a public statement for a wealth tax on the record. ${cs.length} countries and ${bodies.length} supranational ${bodies.length === 1 ? 'body' : 'bodies'} so far, ${fmt(seatsAll)} seats in all. An unlit seat means nothing found yet, not opposition.</p></div>
    <div class="wrap" style="margin-top:24px">
      ${bodies.length || planned.length ? `<div class="sec-head" style="margin-top:0"><div><div class="kicker">Above the countries</div><h2>Supranational bodies</h2></div></div>
        <div class="countries">${parliamentRows(bodies, c => `/${c.slug}/seats`)}
          ${planned.map(p => `<div class="crow par planned"><span class="iso">${esc(p.slug.toUpperCase())}</span><span class="nm">${esc(p.name)}</span><span class="st"><span class="muted">${esc(p.note)}</span></span><span class="arrow"></span></div>`).join('')}</div>` : ''}
      <div class="sec-head" style="margin-top:48px"><div><div class="kicker">The map so far</div><h2>Country by country</h2></div></div>
      <div class="worldmap" id="world">
        <div class="crumb"></div>
        <div class="zoomer"><button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">−</button><button type="button" data-z="fit" aria-label="Show the whole world">⤢</button></div>
      </div>
      <div class="countries">${parliamentRows(cs, c => `/${c.slug}/seats`)}</div></div><div style="height:72px"></div>`;
  let stopWorld = () => {};
  leaving = () => stopWorld();
  drawWorld(W, {seats: true}).then(stop => { stopWorld = stop; });
}

// The six quotes on the home page. The set changes once a day (UTC) and is the same for every visitor that day: the day's date seeds a shuffle
// of the countries that have quotes, and each country gives one of its quotes. At most one person and one quote each, no more than two of a
// person type, and at least one quote that was written in English.
function dailyQuotes(cs, day = new Date().toISOString().slice(0, 10), n = 6) {
  let h = 1779033703 ^ day.length;
  for (let i = 0; i < day.length; i++) { h = Math.imul(h ^ day.charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; }
  let a = h >>> 0;
  const rnd = () => { a = a + 1831565813 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const shuffle = xs => { const o = xs.slice(); for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o; };
  const picked = [], names = new Set(), quotes = new Set(), types = {};
  const take = (c, f) => { names.add(norm(f[1])); quotes.add(norm(f[4])); types[f[2]] = (types[f[2]] || 0) + 1; picked.push([c, f]); };
  const ok = f => !names.has(norm(f[1])) && !quotes.has(norm(f[4])) && (types[f[2]] || 0) < 2;
  const english = f => !f[9];
  const pool = shuffle(cs.filter(c => (c.featured || []).length));
  for (const c of pool) {
    if (picked.length >= n) break;
    const f = shuffle(c.featured).find(ok);
    if (f) take(c, f);
  }
  if (picked.length && !picked.some(([, f]) => english(f))) {  // swap the last pick for an English-language quote from another country
    for (const c of pool) {
      if (picked.some(([pc]) => pc === c)) continue;
      const f = shuffle(c.featured).find(x => english(x) && !names.has(norm(x[1])) && !quotes.has(norm(x[4])));
      if (f) { picked.pop(); take(c, f); break; }
    }
  }
  return picked;
}
// Polls, papers, reports and bills, filterable by kind, place and year. The filters live in the query string, so a view can be shared.
const RES_KIND = {poll: ['Polls', 'Poll'], paper: ['Papers', 'Paper'], report: ['Reports and proposals', 'Report'], bill: ['Bills and laws', 'Bill or law'], petition: ['Petitions', 'Petition']};
const PET_STATE = {open: 'Open', closed: 'Closed', unknown: 'Status unclear'};
// A full date (YYYY-MM-DD) as 3 Mar 2025; a month (YYYY-MM) as Mar 2025.
const petDate = d => /^\d{4}-\d{2}-\d{2}$/.test(d || '') ? new Date(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10)).toLocaleString('en-GB', {day: 'numeric', month: 'short', year: 'numeric'}) : pollDate(d);
// The "Take action" box in a country's overview (to the right of "Who they are"): that country's open petitions, soonest end date first, then the
// ones with the most signatures. Two are shown, the rest behind a link. Empty string when the country has none, so the overview keeps its three boxes.
// A global or supranational petition is not a country's; it stays on /resources.
const PET_BOX_SHOWN = 2;
const countryPetitions = (slug, all) => all.filter(r => r.kind === 'petition' && r.pstate === 'open' && r.country === slug)
  .sort((a, b) => (!a.ends - !b.ends) || String(a.ends || '').localeCompare(String(b.ends || '')) || (b.signatures || 0) - (a.signatures || 0));
const petBox = (slug, pets) => !pets.length ? '' : `<div class="ov ov-act">
        <div class="kicker">Take action</div>
        <ul class="ov-pets">${pets.slice(0, PET_BOX_SHOWN).map(r => `<li>${ext(r.url, esc(r.title) + ' ↗')}<span>${esc(r.by)}${r.signatures != null ? ` · ${fmt(r.signatures)} signatures` : ''}</span></li>`).join('')}</ul>
        <div class="ov-foot"><a href="/resources?kind=petition&country=${enc(slug)}">${pets.length > PET_BOX_SHOWN ? `See all ${fmt(pets.length)} open petitions` : `${pets.length === 1 ? 'Petition' : 'Petitions'} on the Resources page`} →</a></div>
      </div>`;
// A petition's card: who runs it, who it is addressed to, when it ends, and a link to the page where one signs. The site never collects signatures.
const petCard = (r, place = true) => `<article class="res res-pet">
      <div class="res-k"><span class="rk rk-petition">Petition</span><span class="pet-st pet-${esc(r.pstate)}">${esc(PET_STATE[r.pstate] || '')}</span>${place ? `<span>${r.country === 'global' ? esc(r.cname) : `<a href="/${esc(r.country)}">${flag(r.country)}${esc(r.cname)}</a>`}</span>` : ''}${r.level ? `<span>${esc(label(LEVEL, r.level))}</span>` : ''}</div>
      <h3>${ext(r.url, esc(r.title) + ' ↗')}</h3>
      <div class="res-by">${esc(r.by)}${r.target ? ` · to ${esc(r.target)}` : ''}</div>
      ${r.summary ? `<p>${esc(r.summary)}</p>` : ''}
      <div class="res-st">${r.ends ? `${r.pstate === 'closed' ? 'Ended' : 'Ends'} ${esc(petDate(r.ends))}` : 'No end date stated'} · ${r.published ? `Started ${esc(petDate(r.published))}` : 'No start date stated'}${r.signatures != null ? ` · <span class="pet-n">${fmt(r.signatures)}${r.goal ? ' of ' + fmt(r.goal) : ''} signatures</span> on ${esc(petDate(r.signatures_as_of))}` : ''}</div>
      <div class="res-st">${r.pstate === 'open' ? ext(r.url, 'Sign the petition ↗', 'btn sm') : ext(r.url, 'See the petition ↗')}${(r.people || []).length ? ` <span class="pet-who"><b>In the register</b> ${resPeople(r.people)}</span>` : ''}</div>
    </article>`;
const RES_STATE = {in_force: 'In force', pending: 'Pending', rejected: 'Rejected', lapsed: 'Lapsed', adopted: 'Adopted'};
// A country's flag, by register folder (data/countries.csv gives the flag file; the African Union and `global` have none).
const flag = slug => { const c = FLAGS[slug] || ''; return c ? `<img class="flag" src="/flags/${c}.svg" alt="" width="16" height="12" loading="lazy">` : ''; };
// A bill's supporters, linked. A long list (a ballot measure can have hundreds) shows its first names and folds the rest behind "+N more".
const RES_PEOPLE_SHOWN = 12;
const resPeople = people => {
  const link = ([s, i, n]) => `<a href="/${esc(s)}/${enc(i)}">${esc(n)}</a>`;
  if (people.length <= RES_PEOPLE_SHOWN + 3) return people.map(link).join(', ');
  return `${people.slice(0, RES_PEOPLE_SHOWN).map(link).join(', ')}<details class="res-more"><summary>+${fmt(people.length - RES_PEOPLE_SHOWN)} more</summary>${people.slice(RES_PEOPLE_SHOWN).map(link).join(', ')}</details>`;
};
const resCard = (r, place = true) => r.kind === 'petition' ? petCard(r, place) : `<article class="res">
      <div class="res-k"><span class="rk rk-${r.kind}">${esc(RES_KIND[r.kind][1])}</span>${place ? `<span>${r.country === 'global' ? esc(r.cname) : `<a href="/${esc(r.country)}">${flag(r.country)}${esc(r.cname)}</a>`}</span>` : ''}${r.level ? `<span>${esc(label(LEVEL, r.level))}</span>` : ''}<span>${esc(pollDate(r.published))}</span></div>
      ${r.fig ? `<div class="res-fig">${esc(r.fig)}</div>` : ''}
      <h3>${r.slug ? `<a href="/resources/${esc(r.slug)}">${esc(r.title)}</a>` : ext(r.url, esc(r.title) + ' ↗')}</h3>
      <div class="res-by">${esc(r.by)}</div>
      ${r.summary ? `<p>${esc(r.summary)}</p>` : ''}
      ${r.slug ? `<div class="res-st"><a href="/resources/${esc(r.slug)}">Read the page</a> · ${ext(r.url, 'Official text ↗')}</div>` : ''}
      ${r.status ? `<div class="res-st"><b>${esc(RES_STATE[r.state] || 'Status')}</b> ${esc(r.status)}</div>` : ''}
      ${(r.people || []).length ? `<div class="res-st"><b>In the register</b> ${resPeople(r.people)}</div>` : ''}
    </article>`;
// A bill's own page (/resources/<slug>) is built as HTML by the site build. Opened directly it is already in the page; reached from another page of
// the app, the app fetches that HTML and shows its <main>.
async function resourcePage(W, slug) {
  const r = (W.resources || []).find(x => x.slug === slug);
  if (!r) return notFound();
  setTitle(r.kind === 'poll' && r.fig ? `${r.fig} in support of a wealth tax · ${r.cname}` : r.title);
  if (main.querySelector('[data-res-page]')?.dataset.resPage === slug) return;
  main.innerHTML = '<div class="loading">Loading</div>';
  const res = await fetch(location.pathname, {headers: {accept: 'text/html'}});
  const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
  const page = doc.querySelector('#main [data-res-page]');
  if (!page) return notFound();
  main.innerHTML = doc.getElementById('main').innerHTML;
  window.scrollTo({top: 0});
}
// ---------- arguments: /arguments and /arguments/<slug> are built as HTML by the site build (content/arguments/*.md) ----------
// Opened directly, the page is already in <main>; reached from another page of the app, the app fetches that HTML and shows its <main>.
async function argumentsPage(key) {
  const list = await getJSON('/data/arguments.json'), a = key === 'hub' ? null : list.find(x => x.slug === key);
  if (key !== 'hub' && !a) return notFound();
  setTitle(a ? `${a.objection} · Arguments` : 'Arguments: the objections to a wealth tax, answered');
  if (main.querySelector('[data-arg-page]')?.dataset.argPage !== key) {
    main.innerHTML = '<div class="loading">Loading</div>';
    const res = await fetch(location.pathname, {headers: {accept: 'text/html'}});
    const page = new DOMParser().parseFromString(await res.text(), 'text/html').querySelector('#main [data-arg-page]');
    if (!page) return notFound();
    main.replaceChildren(page);
    window.scrollTo({top: 0});
  }
  if (a) storyBehaviour(main);
}
// A story about one ballot measure or law (content/stories/measures/*.md): built as HTML, shown the same way as an argument page.
async function measurePage(slug) {
  if (main.querySelector('[data-arg-page]')?.dataset.argPage !== 'measure-' + slug) {
    main.innerHTML = '<div class="loading">Loading</div>';
    const res = await fetch(location.pathname, {headers: {accept: 'text/html'}});
    const page = new DOMParser().parseFromString(await res.text(), 'text/html').querySelector('#main [data-arg-page]');
    if (!page || page.dataset.argPage !== 'measure-' + slug) return notFound();
    main.replaceChildren(page);
    window.scrollTo({top: 0});
  }
  setTitle($('h1', main).textContent);
  storyBehaviour(main);
}
async function resourcesPage(W) {
  setTitle('Resources');
  const all = W.resources || [], q0 = new URLSearchParams(location.search);
  const f = {kind: q0.get('kind') || '', country: folderOf(q0.get('country') || ''), year: q0.get('year') || '', state: q0.get('state') || '', level: q0.get('level') || '', q: q0.get('q') || '', closed: q0.get('closed') || ''};
  const yearOf = r => String(r.published || '').slice(0, 4);
  const places = [...new Map(all.map(r => [r.country, r.cname])).entries()].sort((a, b) => (a[0] === 'global') - (b[0] === 'global') || a[1].localeCompare(b[1]));
  const years = [...new Set(all.map(yearOf).filter(Boolean))].sort().reverse();
  const states = Object.keys(RES_STATE).filter(k => all.some(r => r.state === k)), levels = [...new Set(all.map(r => r.level).filter(Boolean))].sort();
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Polls, papers, reports, bills and petitions</div><h1>Resources</h1>
    <p class="lede" style="margin-top:18px">What the evidence and the legislation say about a wealth tax. Polls are checked against the pollster's own report; papers, reports and bills link to the original. Petitions are open ones you can sign. Only material about an actual wealth tax is listed.</p></div>
    <div class="wrap" style="margin-top:28px;padding-bottom:72px">
      <div class="rtabs" id="rk"></div>
      <div class="rfilters">
        <input id="rq" type="search" class="field" placeholder="Search titles, authors, places…" aria-label="Search resources" autocomplete="off">
        <select id="rc" class="field" aria-label="Place"><option value="">All places</option>${places.map(([k, n]) => `<option value="${esc(k)}">${esc(n)}</option>`).join('')}</select>
        <select id="ry" class="field" aria-label="Year"><option value="">Any year</option>${years.map(y => `<option>${esc(y)}</option>`).join('')}</select>
        <select id="rs" class="field" aria-label="Status of bills"><option value="">Any status</option>${states.map(k => `<option value="${k}">${esc(RES_STATE[k])}</option>`).join('')}</select>
        <select id="rv" class="field" aria-label="Level of government"><option value="">Any level</option>${levels.map(k => `<option value="${esc(k)}">${esc(label(LEVEL, k))}</option>`).join('')}</select>
      </div>
      <label class="rclosed" id="rcl" hidden><input type="checkbox" id="rcb"> Include closed and unclear petitions</label>
      <div class="rcount" id="rn" aria-live="polite"></div>
      <div class="rlist" id="rl"></div></div>`;
  const kinds = $('#rk'), list = $('#rl'), rq = $('#rq'), rc = $('#rc'), ry = $('#ry'), rs = $('#rs'), rv = $('#rv');
  rq.value = f.q; rc.value = f.country; ry.value = f.year; rs.value = f.state; rv.value = f.level;
  const hit = (r, skip) => (skip === 'kind' || !f.kind || r.kind === f.kind) && (!f.country || r.country === f.country) && (!f.year || yearOf(r) === f.year) && (!f.state || r.state === f.state) && (!f.level || r.level === f.level) &&
    (r.kind !== 'petition' || r.pstate === 'open' || f.closed === '1') &&
    (!f.q || norm([r.title, r.by, r.cname, r.summary, r.status, r.target].join(' ')).includes(norm(f.q)));
  const draw = () => {
    const counts = {}; all.filter(r => hit(r, 'kind')).forEach(r => { counts[r.kind] = (counts[r.kind] || 0) + 1; });
    const tot = Object.values(counts).reduce((a, b) => a + b, 0);
    kinds.innerHTML = `<button type="button" class="chip${f.kind ? '' : ' on'}" data-k="">All <b>${tot}</b></button>` +
      Object.entries(RES_KIND).map(([k, [pl]]) => `<button type="button" class="chip${f.kind === k ? ' on' : ''}" data-k="${k}">${pl} <b>${counts[k] || 0}</b></button>`).join('');
    const rows = all.filter(r => hit(r));
    // Petitions: open ones first; then the soonest end date, then newest start (or last check); those with no end date follow.
    if (f.kind === 'petition') rows.sort((a, b) => ((a.pstate !== 'open') - (b.pstate !== 'open')) || (!a.ends - !b.ends) || String(a.ends || '').localeCompare(String(b.ends || '')) || String(b.published || b.checked || '').localeCompare(String(a.published || a.checked || '')));
    $('#rcl').hidden = f.kind !== 'petition'; $('#rcb').checked = f.closed === '1';
    $('#rn').textContent = `${rows.length} ${rows.length === 1 ? 'resource' : 'resources'}`;
    list.innerHTML = rows.map(r => resCard(r)).join('') || '<div class="rempty">Nothing matches these filters.</div>';
    const u = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
    history.replaceState(null, '', '/resources' + (u ? '?' + u : ''));
  };
  kinds.addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (b) { f.kind = b.dataset.k; draw(); } });
  rq.addEventListener('input', () => { f.q = rq.value; draw(); });
  rc.addEventListener('change', () => { f.country = rc.value; draw(); });
  ry.addEventListener('change', () => { f.year = ry.value; draw(); });
  rs.addEventListener('change', () => { f.state = rs.value; draw(); });
  rv.addEventListener('change', () => { f.level = rv.value; draw(); });
  $('#rcb').addEventListener('change', e => { f.closed = e.target.checked ? '1' : ''; draw(); });
  draw();
}

// ---------- home ----------
async function home(W) {
  setTitle('');
  const cs = W.countries;
  const tot = k => k === 'supporters' && W.unique_supporters != null ? W.unique_supporters : cs.reduce((n, c) => n + (c[k] || 0), 0);
  const latest = cs.map(c => c.updated).sort().pop() || W.built;
  const types = {}, designs = {};
  // One count per person: the same Wikidata id on several registers is one person, as in the directory.
  if (W.types) { Object.assign(types, W.types); Object.assign(designs, W.designs || {}); }
  else cs.forEach(c => { Object.entries(c.types || {}).forEach(([k, v]) => types[k] = (types[k] || 0) + v); Object.entries(c.designs || {}).forEach(([k, v]) => designs[k] = (designs[k] || 0) + v); });
  const feats = dailyQuotes(cs);
  const bars = (obj, labels, link) => {
    const rows = Object.entries(obj).sort((a, b) => b[1] - a[1]).slice(0, 9), mx = rows[0] ? rows[0][1] : 1;
    return rows.map(([k, v]) => `<div class="hb"><span>${esc(label(labels, k))}</span><span class="hb-bar"><i style="width:${(v / mx * 100).toFixed(1)}%"></i></span><span class="n">${fmt(v)}</span></div>`).join('');
  };
  // the biggest five types, with the rest folded into one row
  const typeRows = Object.entries(types).sort((a, b) => b[1] - a[1]);
  const whoRows = typeRows.slice(0, 5).map(([k, v]) => [k, label(TYPES_PL, k), v]);
  if (typeRows.length > 5) whoRows.push(['', 'Other types', typeRows.slice(5).reduce((n, [, v]) => n + v, 0)]);
  const whoMax = Math.max(1, ...whoRows.map(r => r[2]));
  // A different set of suggestions on every visit, from words that all return people: places, roles, organisations and a few famous names.
  // The search reads roles and descriptions too, so these show that it is not only names and categories.
  const pick = (a, n) => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b.slice(0, n); };
  const tries = [...pick(['Leeds', 'California', 'Stockholm', 'Catalonia', 'Bavaria', 'Quebec'], 1),
    ...pick(['CEO', 'mayor', 'councillor', 'senator', 'professor', 'journalist', 'founder', 'author', 'lawyer', 'historian', 'student', 'governor', 'philanthropist', 'entrepreneur', 'MEP', 'musician'], 2),
    ...pick(['Oxfam', 'Greenpeace', 'Attac', 'Greens', 'Podemos', 'Labour', 'think tank', 'trade union', 'foundation', 'charity', 'youth wing'], 2),
    ...pick(['Nobel', 'millionaire', 'Zucman', 'Piketty', 'economists'], 1)];
  main.innerHTML = `
  <section class="wrap hero fade">
    <div class="kicker">An open, sourced register · <b>${cs.length} ${cs.length === 1 ? 'country' : 'countries'} so far</b> · updated ${esc(latest)}</div>
    <div class="hero-grid">
      <div>
        <h1>Who backs a wealth tax <em>near you?</em></h1>
        <p class="lede">${fmt(tot('supporters'))} public figures and organisations in ${cs.length} countries who back a wealth tax on the record, from heads of government to local councillors, economists to union leaders, campaigners to billionaires. Not a poll: every name comes with the statement, vote or letter it rests on.</p>
        <div class="big-search">
          <div class="box">
            <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M13 13l4.5 4.5"/></svg>
            <input id="hq" type="search" placeholder="Search a name, a town, a party…" autocomplete="off" spellcheck="false" aria-label="Search supporters and places">
            <button class="btn" id="hgo" type="button">Search</button>
          </div>
          <div id="hf"></div>
          <div class="drop results" id="hres" hidden></div>
        </div>
        <div class="try"><span class="try-l">Try</span> ${tries.map(t => `<button class="chip" type="button" data-try="${esc(t)}">${esc(t)}</button>`).join('')}</div>
      </div>
      <div class="hero-side">
        <div class="ledger">
          <div><b>${fmt(tot('supporters'))}</b><span>public figures and organisations found <em>so far</em></span></div>
          <div><b>${cs.length}</b><span>${cs.length === 1 ? 'country' : 'countries'}, and counting</span></div>
        </div>
        <div class="who">
          <div class="kicker">Who they are</div>
          ${whoRows.map(([k, label, v]) => `<${k ? `a href="/directory?type=${enc(k)}"` : 'a href="/directory"'} class="wr"><span>${esc(label)}</span><b>${fmt(v)}</b><i style="width:${(v / whoMax * 100).toFixed(1)}%"></i></a>`).join('')}
        </div>
      </div>
    </div>
  </section>

  ${cs.some(c => (c.polls || []).length) ? `<section class="sec opinion"><div class="wrap">
    <div class="sec-head"><div><div class="kicker">Public opinion</div><h2>Most people <em>already agree</em></h2></div>
      <p>The register counts who has said it in public. Polls show how many more agree. Each figure is for the design the poll asked about.</p></div>
    <div class="polls home">${pick(cs.filter(c => (c.polls || []).length), 3).map(c => { const p = c.polls[Math.floor(Math.random() * c.polls.length)]; return `<div class="poll">
      <div class="poll-fig"><b>${esc(pollFig(p))}</b><span>${flag(c.slug)}${esc(c.name)}</span></div>
      <div class="poll-body"><p>back ${esc(p.question.replace(/^./, x => x.toLowerCase()))}.</p>
        <div class="poll-meta">${ext(p.url, esc(pollSource(p)) + ' ↗')} · <a href="/${c.slug}/method#polls">all polls</a></div></div>
    </div>`; }).join('')}</div>
    <p class="polls-more"><a href="/resources?kind=poll">See all ${cs.reduce((n, c) => n + (c.polls || []).length, 0)} polls →</a></p>
  </div></section>` : ''}

  <section class="sec" id="countries"><div class="wrap">
    <div class="sec-head"><div><div class="kicker">The map so far</div><h2>Country <em>by</em> country</h2></div>
      <p>Each country is researched separately, from parliaments and councils down to unions and open letters. Pick one to see who is on record there. <a href="/countries">Open as its own page →</a></p></div>
    ${countriesBlock(cs)}
  </div></section>

  ${feats.length ? `<section class="sec"><div class="wrap">
    <div class="sec-head"><div><div class="kicker">On the record</div><h2>In their <em>own words</em></h2></div>
      <p>Short extracts from speeches, letters, articles and parliamentary records. Follow the link to read the full source.</p></div>
    <div class="quotes">${feats.map(([c, f]) => `
      <figure class="quote" style="margin:0">
        <blockquote>${esc(f[4])}</blockquote>
        ${f[9] ? `<p class="quote-en" lang="en">${esc(f[9])}</p>` : ''}
        <figcaption class="who"><div><a class="name" href="/${c.slug}/${enc(f[0])}">${esc(f[1])}</a><span>${esc(label(TYPE, f[2]))} · ${flag(c.slug)}${esc(c.name)}${f[7] ? ' · ' + esc(year(f[7])) : ''}</span></div>
          ${safeUrl(f[5]) ? ext(f[5], 'Source ↗', 'src') : ''}</figcaption>
      </figure>`).join('')}</div>
  </div></section>` : ''}

  <section class="sec"><div class="wrap">
    <div class="sec-head"><div><div class="kicker">Across every country</div><h2>Who they are, <em>what they back</em></h2></div>
      <p>Supporters by type, and the kinds of wealth tax they have backed. One supporter can back more than one design.</p></div>
    <div class="split">
      <div><div class="kicker" style="margin-bottom:10px">Supporters by type</div><div class="hbars">${bars(types, TYPES_PL)}</div></div>
      <div><div class="kicker" style="margin-bottom:10px">Designs backed</div><div class="hbars">${bars(designs, DES)}</div></div>
    </div>
  </div></section>

  <section class="sec"><div class="wrap">
    <div class="sec-head"><div><div class="kicker">How it works</div><h2>No source, <em>no entry</em></h2></div>
      <p>The same rules bind the researchers and the automatic checks. <a href="/method">Read the full method →</a></p></div>
    <div class="principles six">
      <div><div class="kicker">01</div><h3>An actual wealth tax</h3><p>A tax on what people own, not on what they earn or sell. Higher income tax, capital gains and inheritance taxes, mansion taxes and "tax the rich" slogans do not count on their own.</p></div>
      <div><div class="kicker">02</div><h3>Their own words</h3><p>Each person is listed for something they said or did themselves: a vote, a bill, a speech, a signed letter. A party's manifesto lists the party, not every member.</p></div>
      <div><div class="kicker">03</div><h3>Quoted and linked</h3><p>Every statement is quoted word for word, dated and linked to where it was said, with an archived copy if the page disappears. Quotes are checked against the page automatically.</p></div>
      <div><div class="kicker">04</div><h3>Graded by strength</h3>
        <div class="grades">${['A', 'B', 'C'].map(g => `<div>${glyph(g)}<span><b>${GRADE[g]}</b> · ${esc(GRADE_LONG[g].split(': ').pop().replace(/^./, c => c.toLowerCase()))}</span></div>`).join('')}</div>
        <p>One vote or signed letter makes someone Explicit, however many weaker statements they have.</p></div>
      <div><div class="kicker">05</div><h3>AI searches, people check</h3><p>An AI workflow does the searching, in each language, to written rules. Every change is reviewed in a public pull request before it goes live, and the checks are public too.</p></div>
      <div><div class="kicker">06</div><h3>Open and corrected in public</h3><p>Free to reuse under CC BY 4.0, with CSV downloads for every country. Anyone listed can ask to be removed or corrected. An empty place on the map means nobody recorded yet, never that nobody supports it.</p></div>
    </div>
  </div></section>`;

  const hq = $('#hq'), hres = $('#hres');
  let hfilters = () => ({});
  const hupdate = attachSearch(hq, hres, {filters: () => hfilters()});
  hfilters = filterBar($('#hf'), () => { hres.hidden = false; hupdate(); });
  $('#hgo').addEventListener('click', () => { if (hq.value.trim()) goDirectory(hq.value, hfilters()); else hq.focus(); });
  $$('[data-try]').forEach(b => b.addEventListener('click', () => { hq.value = b.dataset.try; hq.dispatchEvent(new Event('input')); hq.focus(); }));
  const outside = e => { if (!e.target.closest('.big-search, .try')) hres.hidden = true; };
  document.addEventListener('click', outside);
  let stopWorld = () => {};
  leaving = () => { document.removeEventListener('click', outside); stopWorld(); };
  drawWorld(W).then(stop => { stopWorld = stop; });
}

// Pan and zoom for any map element. The view is a rectangle [x, y, w, h] in map units and onView draws it.
// Drag pans, the wheel zooms toward the pointer, a double click zooms in; a click without a drag calls onTap.
function panZoom(el, base, {onView, onTap = () => {}, onHover = () => {}, onWheel = () => {}, maxOut = 2, maxIn = 80} = {}) {
  const [bx, by, bw, bh] = base;
  let x = bx, y = by, w = bw, h = bh, anim = 0, drag = null, moved = false;
  const set = () => onView(x, y, w, h);
  const aspect = () => { const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2 ? r.width / r.height : bw / bh; };
  // The view that shows a box with padding at the element's current aspect ratio.
  function target(tx, ty, tw, th, pad = .08) {
    const a = aspect();
    let nw = tw * (1 + pad * 2), nh = th * (1 + pad * 2);
    if (nw / nh > a) nh = nw / a; else nw = nh * a;
    return [tx + (tw - nw) / 2, ty + (th - nh) / 2, nw, nh];
  }
  function animate(to, done) {
    cancelAnimationFrame(anim);
    const from = [x, y, w, h], t0 = performance.now(), dur = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 480;
    const step = now => {
      const k = dur ? Math.min(1, (now - t0) / dur) : 1, e = 1 - Math.pow(1 - k, 3);
      [x, y, w, h] = from.map((v, i) => v + (to[i] - v) * e); set();
      if (k < 1) anim = requestAnimationFrame(step); else if (done) done();
    };
    anim = requestAnimationFrame(step);
  }
  const fitView = () => target(bx, by, bw, bh, .02);
  const fit = (smooth = true) => { const v = fitView(); if (smooth) animate(v); else { [x, y, w, h] = v; set(); } };
  function zoomAt(f, fx = .5, fy = .5, smooth = true) {
    const nw = Math.min(fitView()[2] * maxOut, Math.max(bw / maxIn, w * f)), nh = h * nw / w;
    const v = [x + (w - nw) * fx, y + (h - nh) * fy, nw, nh];
    if (smooth) animate(v); else { cancelAnimationFrame(anim); [x, y, w, h] = v; set(); }
  }
  const frac = e => { const r = el.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  // One pointer pans; two pointers (a pinch on a touch screen) zoom around the midpoint between them and pan with it.
  const ptrs = new Map();
  let pinch = null;
  const startPinch = () => {
    const [a, b] = [...ptrs.values()], r = el.getBoundingClientRect();
    pinch = {d: Math.hypot(a.x - b.x, a.y - b.y) || 1, cx: (a.x + b.x) / 2, cy: (a.y + b.y) / 2, v: [x, y, w, h], r};
    drag = null; moved = true; cancelAnimationFrame(anim); el.classList.add('dragging'); hideTip();
  };
  el.addEventListener('pointerdown', e => {
    if (e.button) return;
    ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
    if (ptrs.size === 2) { for (const id of ptrs.keys()) { try { el.setPointerCapture(id); } catch (err) {} } startPinch(); }
    else if (ptrs.size === 1) { drag = {x: e.clientX, y: e.clientY}; moved = false; }
  });
  el.addEventListener('pointermove', e => {
    if (ptrs.has(e.pointerId)) ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
    if (pinch && ptrs.size >= 2) {
      const [a, b] = [...ptrs.values()], [vx, vy, vw, vh] = pinch.v, r = pinch.r;
      const d = Math.hypot(a.x - b.x, a.y - b.y) || 1, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2;
      const nw = Math.min(fitView()[2] * maxOut, Math.max(bw / maxIn, vw * pinch.d / d)), nh = vh * nw / vw;
      const ax = vx + (pinch.cx - r.left) / r.width * vw, ay = vy + (pinch.cy - r.top) / r.height * vh;  // the map point that was under the fingers
      w = nw; h = nh; x = ax - (cx - r.left) / r.width * nw; y = ay - (cy - r.top) / r.height * nh;
      set(); return;
    }
    if (drag) {
      const r = el.getBoundingClientRect(), dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!moved && Math.abs(dx) + Math.abs(dy) > 4) { moved = true; el.setPointerCapture(e.pointerId); el.classList.add('dragging'); }
      if (moved) { cancelAnimationFrame(anim); x -= dx * w / r.width; y -= dy * h / r.height; drag = {x: e.clientX, y: e.clientY}; set(); hideTip(); return; }
    }
    onHover(e);
  });
  const lift = (e, tap) => {
    const was = moved;
    ptrs.delete(e.pointerId);
    if (ptrs.size >= 2) { startPinch(); return; }
    pinch = null;
    if (ptrs.size === 1) { const [p] = [...ptrs.values()]; drag = {x: p.x, y: p.y}; return; }  // one finger left after a pinch: keep panning, never a tap
    drag = null; moved = false; el.classList.remove('dragging');
    if (tap && !was) onTap(e);
  };
  el.addEventListener('pointerup', e => lift(e, true));
  el.addEventListener('pointercancel', e => lift(e, false));
  el.addEventListener('wheel', e => {
    e.preventDefault(); hideTip();
    const f = Math.exp(Math.max(-1, Math.min(1, e.deltaY * (e.deltaMode ? 33 : 1) / 300)));
    const [fx, fy] = frac(e);
    zoomAt(f, fx, fy, false);
    onWheel(f, e);
  }, {passive: false});
  el.addEventListener('dblclick', e => { e.preventDefault(); const [fx, fy] = frac(e); zoomAt(.5, fx, fy); });
  return {fit, fitView, zoomAt, animate, target, aspect, view: () => [x, y, w, h], set: v => { cancelAnimationFrame(anim); [x, y, w, h] = v; set(); },
    toWorld: e => { const [fx, fy] = frac(e); return [x + fx * w, y + fy * h]; }};
}

// Bounding boxes for each country: the whole outline, and its largest ring (used to zoom to it, so the
// US box does not stretch across the Aleutians), plus the extent of the world map.
let WORLDBOX = null;
function worldBoxes(W) {
  if (WORLDBOX) return WORLDBOX;
  const boxes = {}, mains = {};
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const id of Object.keys(W.paths)) {
    let best = -1;
    W.paths[id].path.split('Z').forEach(ring => {
      const n = ring.match(/-?\d+(\.\d+)?/g) || [];
      if (n.length < 6) return;
      let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity;
      for (let i = 0; i + 1 < n.length; i += 2) { const x = +n[i], y = +n[i + 1]; if (x < a) a = x; if (x > c) c = x; if (y < b) b = y; if (y > d) d = y; }
      if ((c - a) * (d - b) > best) { best = (c - a) * (d - b); mains[id] = [a, b, c - a, d - b]; }
      x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, c); y1 = Math.max(y1, d);
    });
  }
  y1 = y0 + (y1 - y0) * .93; // trim the empty far south
  WORLDBOX = {mains, extent: [x0, y0, x1 - x0, y1 - y0]};
  return WORLDBOX;
}

// The home page map: a world map shaded like the country maps. Scroll to zoom, drag to pan, and click a
// shaded country to open its page.
const litTotal = c => (c.chambers || []).reduce((n, x) => n + x[2], 0);
function worldMap(box, W, {seats = false} = {}) {
  const crumb = $('.crumb', box);
  const byNum = {}; W.countries.forEach(c => { if (c.numeric && (!seats || (c.chambers || []).length)) byNum[c.numeric] = c; });
  const {mains, extent} = worldBoxes(W);
  const measure = c => seats ? litTotal(c) : c.supporters;
  const mx = Math.max(1, ...W.countries.map(measure));
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'World map. Countries with a register are shaded.');
  // Countries that tax wealth (gold border) or used to (silver) are drawn last so a neighbour's outline does not cover theirs.
  const WT = W.wt_status || {};
  const drawn = Object.entries(W.paths).map(([id, p]) => { const c = byNum[id], tt = c ? (.35 + .65 * Math.log(measure(c) + 1) / Math.log(mx + 1)).toFixed(3) : 0;
    return [WT[id] ? 1 : 0, `<path data-id="${id}" class="${c ? 'u-sup' : 'u-none'}${WT[id] ? ' wt-' + WT[id] : ''}"${c ? ` style="--t:${tt}"` : ''} d="${p.path}"/>`]; });
  svg.innerHTML = `<g>${[...drawn.filter(d => !d[0]), ...drawn.filter(d => d[0]).sort((a, b) => (/wt-has/.test(a[1]) ? 1 : 0) - (/wt-has/.test(b[1]) ? 1 : 0))].map(d => d[1]).join('')}</g>`;
  box.insertAdjacentHTML('beforeend', '<div class="wt-key"><span><i class="has"></i>Has a wealth tax</span><span><i class="had"></i>Used to have one</span></div>');
  box.prepend(svg);
  // A country too small to see (Singapore, Malta) gets a dot a few pixels wide while its shape is under 6 px; zoom in and the shape takes over.
  const dots = Object.keys(byNum).filter(id => mains[id]).map(id => {
    const [bx, by, bw, bh] = mains[id], c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    c.setAttribute('cx', bx + bw / 2); c.setAttribute('cy', by + bh / 2); c.dataset.id = id; c.setAttribute('class', 'mk');
    c.setAttribute('style', svg.querySelector(`path[data-id="${id}"]`).getAttribute('style') || '');
    svg.append(c);
    return {c, size: Math.max(bw, bh)};
  });
  const countryAt = e => { const p = e.target.closest && e.target.closest('[data-id]'); return p ? p.dataset.id : null; };
  const pz = panZoom(svg, extent, {
    maxOut: 1, maxIn: 60,
    onView: (x, y, w, h) => {
      svg.setAttribute('viewBox', `${x} ${y} ${w} ${h}`);
      const upx = w / (svg.clientWidth || 1000);  // map units per screen pixel
      dots.forEach(d => { d.c.setAttribute('r', (3.4 * upx).toFixed(3)); d.c.style.display = d.size < 6 * upx ? '' : 'none'; });
    },
    onHover: e => {
      const id = countryAt(e);
      if (!id) return hideTip();
      const c = byNum[id], wts = WT[id] === 'has' ? '<span>Has a wealth tax</span>' : WT[id] === 'had' ? '<span>Used to have a wealth tax</span>' : '';
      showTip(c ? `<b>${esc(c.name)}</b><span>${seats ? `${fmt(litTotal(c))} sitting supporters found, ${fmt((c.chambers || []).reduce((n, x) => n + x[1], 0))} seats →` : `${fmt(c.supporters)} on record so far →`}</span>` : `<b>${esc(W.paths[id].name)}</b><span>${seats ? 'no seat chart yet' : 'no register yet'}</span>`, e.clientX, e.clientY);
    },
    onTap: e => {
      const id = countryAt(e); if (!id) return;
      hideTip();
      if (byNum[id]) go(`/${byNum[id].slug}${seats ? '/seats' : ''}`);
      else { const m = mains[id]; pz.animate(pz.target(m[0], m[1], m[2], m[3], .6)); }
    }});
  svg.addEventListener('pointerleave', hideTip);
  crumb.innerHTML = `<b>World</b><span class="muted">Scroll to zoom · click a shaded country to open ${seats ? 'its seats' : 'it'}</span>`;
  $('.zoomer', box).addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.z === 'in') pz.zoomAt(.6); else if (b.dataset.z === 'out') pz.zoomAt(1 / .6); else pz.fit();
  });
  // On a tall, narrow screen the whole world would be a thin strip: fill the box instead, with the Americas, Europe and Africa in view, and let the reader pan or zoom out.
  const start = () => {
    pz.fit(false);
    if (pz.aspect() >= 1.3) return;
    const [ex, ey, ew, eh] = extent, w = ew * .55, h = w / pz.aspect();
    pz.set([ex + ew * .4 - w / 2, ey + eh / 2 - h / 2, w, h]);
  };
  start();
  let lastW = svg.clientWidth;
  const ro = new ResizeObserver(() => { if (Math.abs(svg.clientWidth - lastW) > 1) { lastW = svg.clientWidth; start(); } });
  ro.observe(svg);
  return () => { ro.disconnect(); hideTip(); };
}

// ---------- country ----------
// A country has four pages: /gb (overview and map), /gb/directory, /gb/time and /gb/method.
const SECTIONS = {story: 'Story', map: 'Map', seats: 'Seats', directory: 'Directory', time: 'Over time', method: 'Method'};
function countryStats(D) {
  const perYear = {};
  D.E.forEach(e => { const y = +year(e[E_.date]); if (y) perYear[y] = (perYear[y] || 0) + 1; });
  const years = Object.keys(perYear).map(Number).sort((a, b) => a - b);
  const tally = f => { const o = {}; D.P.forEach(p => f(p).forEach(k => { if (k) o[k] = (o[k] || 0) + 1; })); return Object.entries(o).sort((a, b) => b[1] - a[1]); };
  return {perYear, years, tally, types: tally(p => [p[P_.type], ...p[P_.other]]), designs: tally(p => p[P_.des])};
}
async function countryPage(slug, params, section) {
  main.innerHTML = '<div class="loading">Loading</div>';
  const D = await loadCountry(slug), m = D.meta, S = countryStats(D);
  // A country with a story opens on it (/xx and /xx/story); its map is then /xx/map. Without a story the map is the landing page.
  const home = m.story ? 'story' : 'map';
  if (!section || (section === 'story' && !m.story)) section = home;
  const pets = !m.supranational && section === 'map' ? countryPetitions(slug, (await WORLD()).resources || []) : [];
  const ST = section === 'story' ? await getJSON(`/data/story-${slug}.json`) : null;
  if (section === 'seats' && !(D.legis || []).length) section = 'map';
  if (m.supranational && !['seats', 'directory'].includes(section)) section = 'seats';
  if (section === 'map' && !D.C.length) section = 'directory';
  setTitle(ST ? ST.title : section === 'map' && home === 'map' ? m.name : `${SECTIONS[section]} · ${m.name}`);
  const base = `/${slug}`;
  const {perYear, years} = S;
  const tab = (key, href, sub) => `<a href="${href}"${key === section ? ' class="on" aria-current="page"' : ''}><b>${SECTIONS[key]}</b><span>${sub}</span></a>`;
  main.innerHTML = `
  <div class="wrap fade">
    <nav class="crumbs" aria-label="Breadcrumb">${m.supranational ? '<a href="/parliaments">All parliaments</a>' : '<a href="/countries">All countries</a>'}<span>/</span>${section === home ? `<span>${esc(m.name)}</span>` : `<a href="${base}">${esc(m.name)}</a><span>/</span><span>${SECTIONS[section]}</span>`}</nav>
    ${ST ? '' : `<div class="c-top">
      <div class="c-title">
        <h1>${esc(m.name)}</h1>
        <p>${m.supranational && m.member_label === 'government' ? `${fmt(m.supporters)} member state${m.supporters === 1 ? '' : 's'} whose government has a public position for a wealth tax on the record, found so far, in ${fmt(m.evidence)} sourced statements and laws. A seat is a government, lit while it is in office. A register of what governments have said and done in public, not a vote and not a poll.`
          : m.supranational ? `${fmt(m.supporters)} sitting member${m.supporters === 1 ? '' : 's'} with a public statement for a wealth tax on the record, found so far, in ${fmt(m.evidence)} sourced statements. Each is recorded in the register of their own country. A register of who has said it in public, not a poll.`
          : `${fmt(m.supporters)} public figures and organisations on the record found so far, in ${fmt(m.evidence)} sourced statements. A register of who has said it in public, not a poll.`}</p>
        ${(m.polls || []).length ? (p => `<div class="c-poll"><b>${esc(pollFig(p))}</b><span><span class="kicker">In polls</span> back ${esc(p.question.replace(/^./, c => c.toLowerCase()))}. ${ext(p.url, esc(pollSource(p)) + ' ↗')}${m.polls.length > 1 ? ` · <a href="/${slug}/method#polls">${m.polls.length - 1} more poll${m.polls.length > 2 ? 's' : ''}</a>` : ''}</span></div>`)(m.polls[0]) : ''}
      </div>
      <div class="c-stats">
        <a href="${base}/directory"><b>${fmt(m.supporters)}</b><span>public figures and organisations found so far</span></a>
        ${(m.chambers || []).slice(0, 2).map(([name, seats, lit]) => `<a href="${base}/seats"><b>${fmt(lit)}</b><span>of ${fmt(seats)} seats in ${esc(name)}</span></a>`).join('')}
        ${m.supranational ? '' : `<a href="${m.story ? base + '/map' : base}"><b>${fmt(m.units_with_supporters)}</b><span>local areas with a public supporter found</span></a>`}
      </div>
    </div>`}
    ${section === 'map' ? overviewHtml(D, S, base, petBox(slug, pets)) : ''}
  </div>
  <nav class="c-tabs" aria-label="${esc(m.name)} pages"><div class="wrap">
    ${m.story ? tab('story', base, 'the case in one read') : ''}
    ${D.C.length ? tab('map', m.story ? `${base}/map` : base, `${fmt(m.units_with_supporters)} areas with supporters`) : ''}
    ${(D.legis || []).length ? tab('seats', `${base}/seats`, seatsTabSub(D)) : ''}
    ${tab('directory', `${base}/directory`, `${fmt(m.supporters)} entries`)}
    ${m.supranational ? '' : tab('time', `${base}/time`, years.length ? years[0] + '–' + years[years.length - 1] : 'by year')}
    ${m.supranational ? '' : tab('method', `${base}/method`, 'sources and downloads')}
  </div></nav>
  <div class="wrap" id="csec"></div>`;
  const box = $('#csec');
  if (section === 'story') storySection(box, ST, D, slug);
  else if (section === 'map') mapSection(box, D, slug, params);
  else if (section === 'seats') seatsSection(box, D, slug, params);
  else if (section === 'directory') directorySection(box, D, slug, params);
  else if (section === 'time') timeSection(box, D, slug, S);
  else methodSection(box, D, slug);
}

// ---------- country stories: data/story-<slug>.json, built from content/stories/<slug>.md ----------
// One content schema, several layouts (front matter `layout:`). The pieces below are shared by every layout; a layout only decides how they sit on the page.
// Story text (intro, sections[].html, sources) comes from the build, which has already escaped it and allowed only a small set of tags.
const storyDate = d => new Date(d + 'T00:00:00').toLocaleDateString('en', {day: 'numeric', month: 'long', year: 'numeric'});
const storyRef = id => id ? `<sup class="ref"><a href="#src-${esc(id)}">[${esc(id)}]</a></sup>` : '';
const storyFacts = S => S.facts.length ? `<dl class="facts">${S.facts.map(f => `<div><dt>${esc(f.label)}</dt><dd>${esc(f.value)}${storyRef(f.source)}</dd></div>`).join('')}</dl>` : '';
const storyToc = S => `<ol class="toc">${S.sections.map(x => `<li><a href="#${esc(x.id)}">${esc(x.title)}</a></li>`).join('')}${S.timeline.length ? '<li><a href="#timeline">Timeline</a></li>' : ''}<li><a href="#sources">Sources</a></li></ol>`;
const storyBody = S => S.sections.map(x => `<section class="story-sec" id="${esc(x.id)}"><h2><a class="anchor" href="#${esc(x.id)}" aria-label="Link to this section">#</a>${esc(x.title)}</h2>${x.html}</section>`).join('');
const storyTimeline = S => S.timeline.length ? `<section class="story-sec" id="timeline"><h2><a class="anchor" href="#timeline" aria-label="Link to this section">#</a>Timeline</h2>
  <ol class="timeline">${S.timeline.map(t => `<li><b>${esc(t.year)}</b><span>${esc(t.text)}${storyRef(t.source)}</span></li>`).join('')}</ol></section>` : '';
const storySources = S => `<section class="story-sec" id="sources"><h2><a class="anchor" href="#sources" aria-label="Link to this section">#</a>Sources</h2>
  <ol class="sources">${S.sources.map(r => `<li id="src-${esc(r.id)}"><span class="sn">[${esc(r.id)}]</span> ${ext(r.url, esc(r.title) + ' ↗')}</li>`).join('')}</ol></section>`;
const storyByline = S => `<p class="byline">${S.author ? `By <b>${esc(S.author)}</b> · ` : ''}Updated ${esc(storyDate(S.updated))} · ${Math.max(1, Math.round(S.words / 220))} min read</p>`;

// Layout A, "article": the story template. Three columns on a wide screen (sections on the left, the text, Key facts on the right); on a phone,
// a "Jump to" control comes first, then Key facts under the standfirst, then the text.
function renderStoryArticle(S, ctx) {
  return `<article class="story story-article fade">
    <header class="story-head">
      <div class="kicker">${flag(ctx.slug)}${esc(ctx.name)} · Story</div>
      ${S.status === 'final' ? '' : '<p class="draft-note"><span class="draft-pill">Draft</span> <span>The wording, numbers and structure of this page are still being revised and will change.</span></p>'}
      <h1>${esc(S.title)}</h1>
      <p class="standfirst">${esc(S.standfirst)}</p>
      ${storyByline(S)}
    </header>
    <div class="story-grid">
      <nav class="story-nav" aria-label="On this page"><details class="jump"><summary>Jump to</summary>${storyToc(S)}</details></nav>
      <aside class="story-side">
        <details class="keyfacts"><summary>Key facts</summary>${storyFacts(S)}</details>
      </aside>
      <div class="story-main">
        <div class="story-intro">${S.intro}</div>
        ${storyBody(S)}${storyTimeline(S)}${storySources(S)}
      </div>
    </div>
  </article>`;
}
// The "Who supports it" block, drawn from the country's register data. A story asks for it with a line `{{supporters}}` in its markdown;
// the build leaves an empty <div data-block="supporters"> there and storySection fills it in. Groups: parties, politicians, economists, unions.
const STORY_GROUPS = [['party', 'Parties'], ['politician', 'Politicians'], ['economist', 'Economists'], ['union', 'Unions']];
function storySupporters(D, slug) {
  const P = D.P || [];
  if (!P.length) return '';
  const has = (p, t) => p[P_.type] === t || p[P_.other].includes(t);
  const groups = STORY_GROUPS.map(([t, title]) => [t, title, P.filter(p => has(p, t)).sort(byStrength)]).filter(g => g[2].length);
  const explicit = P.filter(p => p[P_.grade] === 'A').length;
  return `<p class="sup-live"><b>${fmt(P.length)}</b> entries in the ${esc(D.meta.name)} register, <b>${fmt(explicit)}</b> with an explicit statement, vote or law behind them. <a href="/${slug}/directory">Open the directory →</a></p>
    <div class="sup-cols">${groups.map(([t, title, rows]) => `<div class="sup-col"><h3>${esc(title)} <span>${fmt(rows.length)}</span></h3>
      <ul>${rows.slice(0, 6).map(p => `<li><a href="/${slug}/${enc(p[P_.id])}">${glyph(p[P_.grade])}<span><b>${esc(p[P_.name])}</b><small>${esc([p[P_.party] && t !== 'party' ? p[P_.party] : '', p[P_.role]].filter(Boolean).join(' · ').slice(0, 70))}</small></span></a></li>`).join('')}</ul>
      ${rows.length > 6 ? `<a class="sup-more" href="/${slug}/directory?type=${enc(t)}">All ${fmt(rows.length)} →</a>` : ''}</div>`).join('')}</div>`;
}
function storySection(box, S, D, slug) {
  box.innerHTML = renderStoryArticle(S, {slug, name: D.meta.name, D});
  box.classList.add('story-box');
  $$('[data-block="supporters"]', box).forEach(el => { el.className = 'story-supporters'; el.innerHTML = storySupporters(D, slug); });
  storyBehaviour(box);
}
// On a wide screen the section list and Key facts are always open; on a phone they start closed. The section list marks where the reader is.
function storyBehaviour(box) {
  const wide = matchMedia('(min-width: 900px)'), panels = $$('.story-nav details, .keyfacts', box);
  const sync = () => panels.forEach(d => { d.open = wide.matches; });
  sync(); wide.addEventListener('change', sync);
  const links = new Map($$('.story-nav .toc a', box).map(a => [a.getAttribute('href').slice(1), a]));
  const secs = [...links.keys()].map(id => document.getElementById(id)).filter(Boolean);
  const prev = leaving;
  let io = null;
  if (secs.length && 'IntersectionObserver' in window) {
    io = new IntersectionObserver(es => es.forEach(e => { const a = links.get(e.target.id); if (a && e.isIntersecting) { links.forEach(x => x.removeAttribute('aria-current')); a.setAttribute('aria-current', 'location'); } }),
      {rootMargin: '-150px 0px -65% 0px'});
    secs.forEach(x => io.observe(x));
  }
  leaving = () => { if (io) io.disconnect(); wide.removeEventListener('change', sync); prev(); };
}
// ---------- seats: each chamber as a hemicycle, one dot per seat, lit where a supporter sits today ----------
const litIn = body => body.parties.reduce((n, q) => n + q[3].length, 0);
function seatsTabSub(D) {
  const lit = D.legis.reduce((n, b) => n + litIn(b), 0), all = D.legis.reduce((n, b) => n + b.seats, 0);
  return `${fmt(lit)} of ${fmt(all)} seats`;
}
// Dot positions for n seats in a half ring: rows of seats whose count grows with the radius, listed from the
// left end of the arc to the right so that neighbouring party blocks form wedges.
function hemicycle(n) {
  const r0 = 0.32;
  let rows = 1;
  const cap = R => { const dr = (1 - r0) / R; let c = 0; for (let i = 0; i < R; i++) c += Math.floor(Math.PI * (r0 + (i + .5) * dr) / dr); return c; };
  while (cap(rows) < n) rows++;
  const dr = (1 - r0) / rows, rad = i => r0 + (i + .5) * dr, sum = Array.from({length: rows}, (_, i) => rad(i)).reduce((a, b) => a + b, 0);
  const raw = Array.from({length: rows}, (_, i) => n * rad(i) / sum), per = raw.map(Math.floor);
  let left = n - per.reduce((a, b) => a + b, 0);
  raw.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (left > 0) { per[i]++; left--; } });
  const pts = [];
  per.forEach((k, i) => { for (let j = 0; j < k; j++) { const a = k === 1 ? Math.PI / 2 : Math.PI * (1 - j / (k - 1)); pts.push({a, r: rad(i), x: Math.cos(a) * rad(i), y: -Math.sin(a) * rad(i)}); } });
  pts.sort((p, q) => q.a - p.a || p.r - q.r);
  return {pts, dot: dr * 0.43};
}
function seatColour(hex) {
  const h = (hex || '').replace('#', '');
  if (!/^[0-9a-f]{6}$/i.test(h)) return '#8a8680';
  const l = (parseInt(h.slice(0, 2), 16) * 0.299 + parseInt(h.slice(2, 4), 16) * 0.587 + parseInt(h.slice(4, 6), 16) * 0.114) / 255;
  return l > 0.88 ? '#8a8680' : '#' + h;
}
function seatsSection(box, D, slug, params) {
  const person = new Map(D.P.map(p => [p[P_.id], p]));
  const levels = ['national', 'regional', 'local', 'supranational'].filter(l => D.legis.some(b => (b.level || 'national') === l));
  const levelsHtml = levels.length > 1 ? `<div class="seg seat-levels" role="group" aria-label="Level">${levels.map(l => `<button type="button" data-v="${esc(l)}">${esc(label(LEVEL, l))} <span>${D.legis.filter(b => (b.level || 'national') === l).length}</span></button>`).join('')}</div>` : '';
  box.innerHTML = `<section class="c-sec">
    <div class="sec-head"><div><div class="kicker">Seats</div><h2>Who sits in the chamber</h2></div>
      <p>${D.meta.member_label === 'government' ? 'One dot per member state, grouped by the UN regional group. A lit dot is a government in office whose public support for a wealth tax is on the record here. An unlit seat means nothing found yet, not that the government is against it.' : 'One dot per seat, grouped by party. A lit dot is a sitting member whose public support for a wealth tax is on the record here. An unlit seat means nothing found yet, not that the member is against it.'} Hover a dot to see who it is; click a lit dot or a name for a short profile, and open the full profile from there.</p></div>
    <div class="seat-grid" id="seat-grid"><nav class="seat-nav" id="seat-nav" aria-label="Levels and chambers on this page">${levelsHtml}<div id="seat-list"></div></nav><div id="seat-bodies"></div></div></section>`;
  const wide = matchMedia('(min-width: 900px)');
  let io = null;
  const syncJump = () => { const d = $('#seat-list details', box); if (d) d.open = wide.matches; };
  wide.addEventListener('change', syncJump);
  const showLevel = l => {
    const bs = D.legis.filter(b => levels.length < 2 || (b.level || 'national') === l);
    $('#seat-bodies', box).innerHTML = bs.map(b => bodyHtml(b, person, slug)).join('');
    // a list of the chambers to jump between, once there is more than one; the one in view is marked
    $('#seat-list', box).innerHTML = bs.length > 1 ? `<details class="jump"><summary>Chambers</summary><ol class="toc">${bs.map(b => `<li><a href="#seat-${esc(b.id)}">${esc(b.name)}<small>${fmt(litIn(b))} of ${fmt(b.seats)} seats</small></a></li>`).join('')}</ol></details>` : '';
    $('#seat-grid', box).classList.toggle('no-rail', bs.length < 2 && levels.length < 2);
    syncJump();
    if (io) io.disconnect();
    io = null;
    if (bs.length > 1 && 'IntersectionObserver' in window) {
      const links = new Map($$('#seat-list .toc a', box).map(a => [a.getAttribute('href').slice(1), a]));
      io = new IntersectionObserver(es => es.forEach(e => { const a = links.get(e.target.id); if (a && e.isIntersecting) { links.forEach(x => x.removeAttribute('aria-current')); a.setAttribute('aria-current', 'location'); } }),
        {rootMargin: '-150px 0px -65% 0px'});
      $$('.legis', box).forEach(x => io.observe(x));
    }
    $$('.seat-levels button', box).forEach(x => x.classList.toggle('on', x.dataset.v === l));
    const sub = levels.length > 1 && l !== levels[0];
    setTitle(sub ? `${label(LEVEL, l)} seats · ${D.meta.name}` : `Seats · ${D.meta.name}`);
    history.replaceState(null, '', `/${slug}/seats` + (sub ? '/' + l : ''));
  };
  $$('.seat-levels button', box).forEach(x => x.addEventListener('click', () => { close(); showLevel(x.dataset.v); }));
  showLevel(params && levels.includes(params.get('level')) ? params.get('level') : levels[0]);
  // An instant label on hover (the browser's own tooltip waits too long), and a floating profile preview on click.
  const tip = document.createElement('div'), pv = document.createElement('aside');
  tip.className = 'seat-tip'; tip.hidden = true; tip.setAttribute('role', 'tooltip');
  pv.className = 'seat-pv'; pv.hidden = true; pv.setAttribute('aria-live', 'polite');
  document.body.append(tip, pv);
  const moveTip = e => {
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - w - 8)) + 'px';
    tip.style.top = (e.clientY - h - 14 < 8 ? e.clientY + 18 : e.clientY - h - 14) + 'px';
  };
  box.addEventListener('mouseover', e => {
    const c = e.target.closest('circle[data-tip]');
    if (!c) return;
    tip.textContent = c.dataset.tip; tip.hidden = false; moveTip(e);
  });
  box.addEventListener('mousemove', e => { if (!tip.hidden) moveTip(e); });
  box.addEventListener('mouseout', e => { if (e.target.closest('circle[data-tip]')) tip.hidden = true; });
  const close = () => { pv.hidden = true; $$('.hemi .st.sel', box).forEach(c => c.classList.remove('sel')); };
  const open = id => {
    const p = D.byId[id];
    if (!p) return false;
    pv.innerHTML = profilePreview(D, slug, p);
    pv.scrollTop = 0; pv.hidden = false; tip.hidden = true;
    $('.pv-close', pv).onclick = close;
    $$('.hemi .st.sel', box).forEach(c => c.classList.remove('sel'));
    $$(`.hemi a[data-pid="${CSS.escape(id)}"] circle`, box).forEach(c => c.classList.add('sel'));
    return true;
  };
  box.addEventListener('click', e => {
    const a = e.target.closest('a[data-pid]');
    if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (open(a.dataset.pid)) e.preventDefault();  // a plain click previews; the full profile is one more click
  });
  const keys = e => { if (e.key === 'Escape' && !pv.hidden) close(); };
  document.addEventListener('keydown', keys);
  leaving = () => { document.removeEventListener('keydown', keys); wide.removeEventListener('change', syncJump); if (io) io.disconnect(); tip.remove(); pv.remove(); };
}
function bodyHtml(b, person, slug) {
  const {pts, dot} = hemicycle(b.seats), W = 220, H = 118, cx = 110, cy = 112, S = 100;
  const lit = litIn(b);
  let at = 0;
  const dots = b.parties.map(([party, n, colour, ids]) => {
    const own = pts.slice(at, at + n); at += n;
    const fill = seatColour(colour), who = new Map(ids.map((id, k) => [Math.floor((k + .5) * n / ids.length), id]));  // spread lit seats through the block
    return own.map((pt, i) => {
      const x = (cx + pt.x * S).toFixed(1), y = (cy + pt.y * S).toFixed(1), r = (dot * S).toFixed(1), id = who.get(i), p = id && person.get(id);
      return p ? `<a href="/${slug}/${esc(id)}" data-pid="${esc(id)}" aria-label="${esc(p[P_.name])}, ${esc(party)}"><circle class="st on" cx="${x}" cy="${y}" r="${r}" fill="${fill}" data-tip="${esc(p[P_.name])} · ${esc(party)}"></circle></a>`
               : `<circle class="st" cx="${x}" cy="${y}" r="${r}" fill="${fill}" data-tip="${esc(party)}: nothing found yet"></circle>`;
    }).join('');
  }).join('');
  const rows = b.parties.map(([party, n, colour, ids]) => {
    const names = ids.map(id => person.get(id)).filter(Boolean).sort((a, c) => a[P_.name].localeCompare(c[P_.name]));
    const pct = n && ids.length ? ` · ${(ids.length / n * 100).toFixed(ids.length / n < .1 ? 1 : 0)}%` : '';
    return `<div class="sp"><div class="sp-h"><i style="background:${seatColour(colour)}"></i><b>${esc(party)}</b><span>${fmt(ids.length)} of ${fmt(n)}${pct}</span></div>
      ${names.length ? `<p>${names.map(p => `<a href="/${slug}/${esc(p[P_.id])}" data-pid="${esc(p[P_.id])}">${esc(p[P_.name])}</a>`).join(', ')}</p>` : ''}</div>`;
  }).join('');
  return `<div class="legis" id="seat-${esc(b.id)}">
    <div class="legis-head"><h3>${esc(b.name)}</h3><p><b>${fmt(lit)}</b> of ${fmt(b.seats)} seats held by a supporter found so far · seats as of ${esc(b.as_of)}${b.src ? ` · ${ext(b.src, 'source')}` : ''}</p>${b.note ? `<p class="legis-note">${esc(b.note)}</p>` : ''}</div>
    <svg class="hemi" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(b.name)}: ${lit} of ${b.seats} seats held by a supporter found so far">${dots}</svg>
    <div class="sps">${rows}</div></div>`;
}
function overviewHtml(D, S, base, act = '') {
  const {perYear, years} = S;
  const span = years.slice(-10), yMax = Math.max(1, ...span.map(y => perYear[y]));
  const peak = years.reduce((a, y) => perYear[y] > (perYear[a] || 0) ? y : a, years[0]);
  const spark = span.length ? `<svg class="spark" viewBox="0 0 ${span.length * 12} 44" preserveAspectRatio="none" aria-hidden="true">${span.map((y, i) => {
    const h = Math.max(1.5, perYear[y] / yMax * 40); return `<rect x="${i * 12 + 1.5}" y="${44 - h}" width="9" height="${h}"${y === peak ? ' class="pk"' : ''}><title>${y}: ${perYear[y]}</title></rect>`; }).join('')}</svg>
    <div class="spark-x"><span>${span[0]}</span><span>${span[span.length - 1]}</span></div>` : '';
  const topDes = S.designs.slice(0, 3), desMax = topDes.length ? topDes[0][1] : 1;
  return `<div class="c-overview${act ? ' has-act' : ''}">
      <a class="ov" href="${base}/time">
        <div class="kicker">Statements per year</div>
        ${spark}
        <div class="ov-foot">Peak <b>${peak || '·'}</b> with ${fmt(perYear[peak] || 0)} · latest ${years.length ? years[years.length - 1] : '·'}</div>
      </a>
      <a class="ov" href="${base}/time">
        <div class="kicker">What they back</div>
        <div class="ov-bars">${topDes.map(([k, v]) => `<div><span>${esc(label(DES, k))}</span><i style="width:${(v / desMax * 100).toFixed(0)}%"></i><b>${fmt(v)}</b></div>`).join('')}</div>
      </a>
      <div class="ov">
        <div class="kicker">Who they are</div>
        <div class="ov-chips">${S.types.slice(0, 5).map(([k, v]) => `<a class="chip" href="${base}/directory?type=${enc(k)}">${esc(label(TYPES_PL, k))} <b>${fmt(v)}</b></a>`).join('')}</div>
      </div>${act}
    </div>`;
}

function mapSection(box, D, slug, params) {
  box.innerHTML = `<section class="c-sec">
      <div class="sec-head"><div><div class="kicker">Explore by place</div><h2>Where they are</h2></div>
        <p>Darker areas have more supporters. The search is never finished, so an empty area means nobody recorded yet, not nobody there.</p></div>
      <div class="atlas">
        <div class="mapbox" id="mapbox">
          <div class="zoomer"><button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">−</button><button type="button" data-z="fit" aria-label="Show the whole country">⤢</button></div>
          <div class="legend"><span><span class="ramp" style="display:inline-block;vertical-align:-1px;margin-right:6px"></span>Supporters</span>${D.C.some(c => c[9]) ? '<span><span class="ramp up" style="display:inline-block;vertical-align:-1px;margin-right:6px"></span>No one here yet<span class="lg-more">, but supporters elsewhere in the wider area</span></span>' : ''}<span><i class="sw none"></i>None recorded yet</span>${D.C.some(c => c[11]) ? '<span>● Location only; boundary unavailable</span>' : ''}</div>
        </div>
        <div class="panel" id="panel"></div>
      </div>
    </section>`;
  const api = countryMap(D, slug, path => go(`/${slug}/directory?place=${enc(path)}`));
  const place = params.get('place');
  if (place) api.select(place, false);
}

function timeSection(box, D, slug, S) {
  const hbars = (rows, labels, link) => { const mx = rows[0] ? rows[0][1] : 1; return rows.slice(0, 10).map(([k, v]) =>
    `<${link ? `a href="${link(k)}"` : 'div'} class="hb"><span>${esc(label(labels, k))}</span><span class="hb-bar"><i style="width:${(v / mx * 100).toFixed(1)}%"></i></span><span class="n">${fmt(v)}</span></${link ? 'a' : 'div'}>`).join(''); };
  box.innerHTML = `<section class="c-sec">
      <div class="sec-head"><div><div class="kicker">Over time</div><h2>When they said it</h2></div>
        <p>Statements per year, by strength of evidence. A person who spoke out several times counts each time.</p></div>
      <div class="charts">
        <div><div class="kicker" style="margin-bottom:12px">Statements per year</div>${yearChart(D.E)}
          <div class="chart-key"><span><i style="background:var(--ink)"></i>Explicit</span><span><i style="background:var(--signal)"></i>Named</span><span><i style="background:var(--rule-2)"></i>Implied</span></div></div>
        <div><div class="kicker" style="margin-bottom:10px">What they back</div><div class="hbars">${hbars(S.designs, DES)}</div>
          <div class="kicker" style="margin:28px 0 10px">Who they are · click to see them</div><div class="hbars">${hbars(S.types, TYPES_PL, k => `/${slug}/directory?type=${enc(k)}`)}</div></div>
      </div>
    </section>`;
}

async function methodSection(box, D, slug) {
  const W = await WORLD(), docs = (W.resources || []).filter(r => r.country === slug && r.kind !== 'poll' && r.kind !== 'petition');
  const m = D.meta, sup = D.places.filter(p => p.mapped && p.ids.length).length;
  box.innerHTML = `<section class="c-sec">
    ${(m.polls || []).length ? `<div id="polls" style="margin-bottom:48px">
      <div class="sec-head"><div><div class="kicker">Public opinion</div><h2>What polls say</h2></div>
        <p>The register lists who has said it in public. Polls show how many people agree. Support depends on the design asked about, so each poll is shown with its question.</p></div>
      <div class="polls">${m.polls.map(p => `<div class="poll">
        <div class="poll-fig"><b>${esc(pollFig(p))}</b><span>support</span></div>
        <div class="poll-body"><p>${esc(p.question)}.</p>
          ${p.question_original ? `<p class="poll-orig">“${esc(p.question_original)}”</p>` : ''}
          <div class="poll-meta">${esc([p.scope, p.sample, p.fieldwork ? 'fieldwork ' + p.fieldwork : ''].filter(Boolean).join(' · '))}</div>
          <div class="poll-meta">${ext(p.url, esc(pollSource(p)) + ' ↗')}</div></div>
      </div>`).join('')}</div></div>` : ''}
    ${docs.length ? `<div id="resources" style="margin-bottom:48px">
      <div class="sec-head"><div><div class="kicker">Bills, papers and reports</div><h2>What has been proposed and written</h2></div>
        <p>Bills, motions and laws about an actual wealth tax, with the reports behind them. <a href="/resources?country=${enc(slug)}">Open on the Resources page</a>.</p></div>
      <div class="rlist">${docs.map(r => resCard(r, false)).join('')}</div></div>` : ''}
    <div class="sec-head"><div><div class="kicker">Method and gaps</div><h2>How this was built</h2></div></div>
    <div class="method">
    <div class="prose">
      ${m.notes ? `<p>${esc(m.notes)}</p>` : ''}
      <p>Researchers search parliaments, councils, parties, unions, campaigns, open letters and the press, and record only statements that back an actual wealth tax. Each statement is quoted word for word, linked to its source and graded by how explicit it is.</p>
      <p>The register grows with every research run and will never be complete. ${fmt(m.units_with_supporters)} of ${fmt(m.units)} areas have at least one recorded supporter so far; an empty area means <em>nobody recorded yet</em>, not <em>no supporters</em>. ${m.excluded ? `${fmt(m.excluded)} candidates were looked at and left out, for example because they backed other taxes on the rich but not a wealth tax.` : ''}</p>
      <p>See something wrong, or want an entry removed? Every entry has a report link, and the form needs no account.</p>
      <p><a class="btn sm" href="${esc(reportUrl({country: slug, name: m.name}))}">Report a problem with ${esc(m.name)} →</a></p>
    </div>
    <div>
      <dl class="kv" style="margin:0">
        <div><span>Last research run</span><b>${esc(m.updated || '·')}</b></div>
        <div><span>Explicit, named, implied</span><b>${fmt(m.A)} · ${fmt(m.B)} · ${fmt(m.C)}</b></div>
        <div><span>Sourced statements</span><b>${fmt(m.evidence)}</b></div>
        <div><span>Areas shown on the map with a supporter</span><b>${fmt(sup)}</b></div>
        <div><span>Candidates left out</span><b>${fmt(m.excluded)}</b></div>
      </dl>
      ${m.map_source ? `<p class="map-source">Map: ${esc(m.map_source)}${m.map_licence && m.map_licence[0] ? ` Licence: ${safeUrl(m.map_licence[1]) ? ext(m.map_licence[1], esc(m.map_licence[0]) + ' ↗') : esc(m.map_licence[0])}.` : ''}</p>` : ''}
      <div class="kicker" style="margin-top:28px">Download (CSV, CC BY 4.0)</div>
      <div class="downloads">${['actors', 'evidence', 'profiles', 'geo_units'].map(f => `<a class="chip" href="/download/${slug}/${f}.csv" download>${f}.csv</a>`).join('')}
        ${ext(`https://github.com/${REPO}/tree/main/data/${slug}`, 'All files on GitHub ↗', 'chip')}</div>
    </div>
    </div></section>`;
}

// The directory: filters kept in the URL, a list, and a preview of the selected entry beside it
// (a bottom sheet on narrow screens). A plain click previews; the full profile is one more click.
function directorySection(box, D, slug, params) {
  const ST = {q: params.get('q') || '', type: params.get('type') || '', party: params.get('party') || '', level: params.get('level') || '',
    grade: params.get('grade') || '', place: params.get('place') || '', sort: params.get('sort') || 'strength', sel: params.get('sel') || '', limit: 50};
  const syncUrl = () => {
    const u = new URLSearchParams();
    ['q', 'type', 'party', 'level', 'grade', 'place'].forEach(k => { if (ST[k]) u.set(k, ST[k]); });
    if (ST.sort !== 'strength') u.set('sort', ST.sort);
    if (ST.sel && new URLSearchParams(location.search).has('sel') || ST.picked) u.set('sel', ST.sel);
    const s = u.toString();
    history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
  };
  const count = f => { const o = {}; D.P.forEach(p => f(p).forEach(k => { if (k) o[k] = (o[k] || 0) + 1; })); return Object.entries(o).sort((a, b) => b[1] - a[1]); };
  const typeCounts = count(p => [p[P_.type], ...p[P_.other]]), partyCounts = count(p => [p[P_.party]]), levelCounts = count(p => [p[P_.level]]);
  box.innerHTML = `<section class="c-sec">
    <div class="dir-layout">
      <div class="dir-main">
        <div class="filters">
          <input class="field q" id="f-q" type="search" placeholder="Filter by name, role or place" value="${esc(ST.q)}" aria-label="Filter the directory">
          <select class="field" id="f-type" aria-label="Type"><option value="">All types</option>${typeCounts.map(([k, n]) => `<option value="${esc(k)}">${esc(label(TYPES_PL, k))} (${n})</option>`).join('')}</select>
          <select class="field" id="f-party" aria-label="Party" ${partyCounts.length ? '' : 'disabled'}><option value="">${partyCounts.length ? 'All parties' : 'No party data'}</option>${partyCounts.map(([k, n]) => `<option value="${esc(k)}">${esc(k)} (${n})</option>`).join('')}</select>
          <select class="field" id="f-grade" aria-label="Evidence"><option value="">Any evidence</option><option value="A">Explicit only</option><option value="AB">Explicit or named</option></select>
          <select class="field" id="f-sort" aria-label="Sort"><option value="strength">Strongest evidence</option><option value="recent">Most recent</option><option value="count">Most statements</option><option value="az">A to Z</option></select>
        </div>
        <div class="filter-row">
          <div class="seg" id="f-level" role="group" aria-label="Level"><button type="button" data-v="">All levels</button>${levelCounts.map(([k]) => `<button type="button" data-v="${esc(k)}">${esc(label(LEVEL, k))}</button>`).join('')}</div>
          <span id="f-place"></span>
        </div>
        <div class="count-line" id="count"></div>
        <div class="dir-head" role="row">
          <span></span>
          <button type="button" data-sort="az">Name</button>
          <span>Recorded location</span>
          <button type="button" data-sort="recent">Latest statement</button>
        </div>
        <ul class="dir" id="dir"></ul>
        <div class="more" id="more"></div>
        <p class="dir-suggest">Someone missing? <a href="${esc(suggestUrl({country: D.meta.name}))}">Suggest a supporter →</a></p>
      </div>
      <aside class="preview" id="preview" aria-live="polite"></aside>
    </div></section>`;
  const setSel = () => {
    $('#f-type').value = ST.type; $('#f-party').value = ST.party; $('#f-grade').value = ST.grade; $('#f-sort').value = ST.sort;
    $$('#f-level button').forEach(b => b.classList.toggle('on', b.dataset.v === ST.level));
    $$('.dir-head [data-sort]').forEach(b => b.classList.toggle('on', b.dataset.sort === ST.sort));
    $('#f-place').innerHTML = ST.place ? `<button class="chip on" type="button" id="clear-place">${esc(ST.place.split(' > ').pop())} <span class="x" aria-label="Remove place filter">×</span></button>` : '';
    const cp = $('#clear-place'); if (cp) cp.onclick = () => { ST.place = ''; changed(); };
  };
  let list = [];
  const filtered = () => {
    const toks = norm(ST.q).trim().split(/\s+/).filter(Boolean);
    const inPlace = ST.place ? idsForPlace(D, ST.place) : null;
    const out = D.P.filter(p =>
      (!ST.type || p[P_.type] === ST.type || p[P_.other].includes(ST.type)) &&
      (!ST.party || p[P_.party] === ST.party) &&
      (!ST.level || p[P_.level] === ST.level) &&
      (!ST.grade || ST.grade.includes(p[P_.grade])) &&
      (!inPlace || inPlace.has(p[P_.id])) &&
      (!toks.length || toks.every(t => norm([p[P_.name], p[P_.role], p[P_.aff], p[P_.loc], p[P_.party]].join(' ')).includes(t))));
    const sorts = {strength: byStrength, recent: (a, b) => (b[P_.last] || '').localeCompare(a[P_.last] || '') || byStrength(a, b),
      count: (a, b) => b[P_.n] - a[P_.n] || byStrength(a, b), az: (a, b) => a[P_.name].localeCompare(b[P_.name])};
    return out.sort(sorts[ST.sort] || byStrength);
  };
  const row = p => {
    const tags = [p[P_.type], ...p[P_.other]].slice(0, 2).map(t => `<span class="tag">${esc(label(TYPE, t))}</span>`).join('');
    return `<li><a class="drow${p[P_.id] === ST.sel ? ' sel' : ''}" data-id="${esc(p[P_.id])}" href="/${slug}/${enc(p[P_.id])}">
      ${glyph(p[P_.grade])}
      <span class="dm"><span class="dn">${esc(p[P_.name])}</span><span class="dr">${esc([p[P_.role], p[P_.aff]].filter(Boolean).join(' · ').slice(0, 140))}</span>
        <span class="dt">${tags}${p[P_.party] ? `<span class="tag signal">${esc(p[P_.party])}</span>` : ''}</span></span>
      <span class="dp">${esc(placeShort(p[P_.loc]))}</span>
      <span class="dd"><b>${esc(p[P_.last] ? p[P_.last].slice(0, 7) : '·')}</b>${p[P_.n]} statement${p[P_.n] === 1 ? '' : 's'}</span>
    </a></li>`;
  };
  const wide = () => matchMedia('(min-width: 1021px)').matches;
  function drawList() {
    list = filtered();
    const shown = list.slice(0, ST.limit);
    const active = ['q', 'type', 'party', 'level', 'grade', 'place'].some(k => ST[k]);
    $('#count').innerHTML = `<span>Showing <b>${fmt(shown.length)}</b> of <b>${fmt(list.length)}</b>${list.length !== D.P.length ? ` (${fmt(D.P.length)} in total)` : ''}</span>
      <span style="display:flex;gap:16px">${active ? '<a href="#" id="clear-all">Clear filters</a>' : ''}<span class="grade-key">${glyph('A')} explicit ${glyph('B')} named ${glyph('C')} implied</span></span>`;
    $('#dir').innerHTML = shown.map(row).join('') || `<li class="empty">Nobody matches these filters yet. The register is never complete, so that does not mean nobody there supports a wealth tax.</li>`;
    $('#more').innerHTML = list.length > shown.length ? `<button class="btn ghost" type="button" id="more-btn">Show ${Math.min(50, list.length - shown.length)} more</button>` : '';
    const mb = $('#more-btn'); if (mb) mb.onclick = () => { ST.limit += 50; drawList(); };
    const ca = $('#clear-all'); if (ca) ca.onclick = e => { e.preventDefault(); Object.assign(ST, {q: '', type: '', party: '', level: '', grade: '', place: ''}); $('#f-q').value = ''; changed(); };
    // On wide screens the preview always shows something: the selected entry, or the first one.
    if (wide() && (!ST.sel || !shown.some(p => p[P_.id] === ST.sel)) && list.length) preview(list[0][P_.id], false, true);
    else if (!list.length) $('#preview').innerHTML = '';
  }
  function changed() { ST.limit = 50; syncUrl(); setSel(); drawList(); }
  // auto: the first entry shown by default, which is not written to the URL.
  function preview(id, open = true, auto = false) {
    const p = D.byId[id]; if (!p) return;
    ST.sel = id; if (!auto) syncUrl();
    $$('#dir .drow.sel').forEach(a => a.classList.remove('sel'));
    const a = $(`#dir .drow[data-id="${CSS.escape(id)}"]`); if (a) a.classList.add('sel');
    const pv = $('#preview');
    pv.innerHTML = profilePreview(D, slug, p);
    pv.scrollTop = 0;
    $('.pv-close', pv).onclick = closeSheet;
    if (open && !wide()) { pv.classList.add('open'); document.body.classList.add('sheet-open'); }
  }
  function closeSheet() { $('#preview').classList.remove('open'); document.body.classList.remove('sheet-open'); }
  $('#dir').addEventListener('click', e => {
    const a = e.target.closest('a.drow');
    if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    ST.picked = true;
    preview(a.dataset.id);
  });
  // Arrow keys move through the list while the preview follows.
  const keys = e => {
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || !pal.hidden) return;
    if (e.key === 'Escape') return closeSheet();
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp' && e.key !== 'Enter') return;
    const shown = list.slice(0, ST.limit), i = shown.findIndex(p => p[P_.id] === ST.sel);
    if (e.key === 'Enter') { if (ST.sel) go(`/${slug}/${enc(ST.sel)}`); return; }
    e.preventDefault();
    const j = Math.max(0, Math.min(shown.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1)));
    ST.picked = true;
    if (shown[j]) { preview(shown[j][P_.id], false); const r = $(`#dir .drow[data-id="${CSS.escape(shown[j][P_.id])}"]`); if (r) r.scrollIntoView({block: 'nearest'}); }
  };
  document.addEventListener('keydown', keys);
  let qt;
  $('#f-q').addEventListener('input', e => { clearTimeout(qt); qt = setTimeout(() => { ST.q = e.target.value; changed(); }, 120); });
  [['#f-type', 'type'], ['#f-party', 'party'], ['#f-grade', 'grade'], ['#f-sort', 'sort']].forEach(([s, k]) => $(s).addEventListener('change', e => { ST[k] = e.target.value; changed(); }));
  $('#f-level').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { ST.level = b.dataset.v; changed(); } });
  // A column header sorts by that column; a second click goes back to the strongest evidence first.
  $('.dir-head').addEventListener('click', e => { const b = e.target.closest('[data-sort]'); if (b) { ST.sort = ST.sort === b.dataset.sort ? 'strength' : b.dataset.sort; changed(); } });
  setSel(); drawList();
  if (ST.sel && D.byId[ST.sel]) preview(ST.sel, false);
  const prev = leaving;
  leaving = () => { prev(); document.removeEventListener('keydown', keys); document.body.classList.remove('sheet-open'); };
}

// Shared pieces of a person's profile, used by the preview and the full page.
function profileLinks(p, limit = 99) {
  const prof = p[P_.prof].slice().sort((a, b) => Object.keys(PLAT).indexOf(a[0]) - Object.keys(PLAT).indexOf(b[0]));
  const web = safeUrl(p[P_.web]);
  return [web && !prof.some(x => x[1] === web) ? ext(web, 'Website ↗', 'primary') : '',
    ...prof.filter(x => safeUrl(x[1])).map((x, i) => ext(x[1], esc(label(PLAT, x[0])) + ' ↗', !web && i === 0 ? 'primary' : ''))].filter(Boolean).slice(0, limit).join('');
}
function placeCrumbs(D, slug, p) {
  const parts = (p[P_.loc] || '').split('>').map(s => s.trim()).filter(Boolean);
  const reg = D.places.map(pl => pl.path);
  return parts.map((part, i) => {
    const path = parts.slice(0, i + 1).join(' > ');
    const known = i > 0 && reg.some(r => norm(r) === norm(path) || norm(r).startsWith(norm(path) + ' > '));
    const real = known ? reg.find(r => norm(r) === norm(path)) || path : null;
    return known ? `<a href="/${slug}?place=${enc(real)}">${esc(part)}</a>` : `<span>${esc(part)}</span>`;
  }).join('<span class="sep">›</span>');
}
const PIN = '<svg viewBox="0 0 20 20" width="14" height="14" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:1.6;flex:none"><path d="M10 18s6-5.3 6-10a6 6 0 0 0-12 0c0 4.7 6 10 6 10z"/><circle cx="10" cy="8" r="2"/></svg>';
function profilePreview(D, slug, p) {
  const id = p[P_.id], m = D.meta;
  const ev = (D.evBy[id] || []).slice().sort((a, b) => (a[E_.grade] || 'Z').localeCompare(b[E_.grade] || 'Z') || (b[E_.date] || '').localeCompare(a[E_.date] || ''));
  const links = profileLinks(p, 4), crumbs = placeCrumbs(D, slug, p);
  const firstY = year(p[P_.first]), lastY = year(p[P_.last]);
  return `<div class="pv-in">
    <button type="button" class="pv-close" aria-label="Close preview">×</button>
    <div class="kicker">${esc(label(TYPE, p[P_.type]))}${p[P_.level] ? ' · ' + esc(label(LEVEL, p[P_.level])) : ''}</div>
    <h3>${esc(p[P_.name])}</h3>
    <div class="pv-role">${esc([p[P_.role], p[P_.aff]].filter(Boolean).join(' · '))}</div>
    <div class="p-tags">${p[P_.party] ? `<span class="tag signal">${esc(p[P_.party])}</span>` : ''}${p[P_.other].map(t => `<span class="tag">${esc(label(TYPE, t))}</span>`).join('')}</div>
    ${crumbs ? `<div class="p-place">${PIN}${crumbs}</div>` : ''}
    ${links ? `<div class="p-links">${links}</div>` : ''}
    <div class="pv-sum">${glyph(p[P_.grade])} <b>${esc(GRADE[p[P_.grade]] || '')}</b> · ${p[P_.n]} statement${p[P_.n] === 1 ? '' : 's'}${firstY ? `, ${firstY === lastY ? firstY : firstY + '–' + lastY}` : ''}</div>
    ${p[P_.des].length ? `<div class="pv-des">Backs ${p[P_.des].map(d => esc(label(DES, d).replace(/^./, c => c.toLowerCase()))).join(', ')}</div>` : ''}
    <div class="pv-ev">${ev.slice(0, 2).map(e => `<div class="pv-q">
        <div class="ev-meta"><span class="d">${esc(e[E_.date] || 'Undated')}</span><span>${esc(label(EVT, e[E_.type]))}</span></div>
        ${e[E_.quote] ? `<blockquote>${/^[a-z]/.test(e[E_.quote]) ? '…' : ''}${esc(e[E_.quote])}</blockquote>` : ''}
        ${safeUrl(e[E_.url]) ? ext(e[E_.url], esc(e[E_.pub] || e[E_.title] || 'Source') + ' ↗', 'pv-src') : ''}
      </div>`).join('')}
      ${ev.length > 2 ? `<div class="muted" style="font-size:13px">and ${ev.length - 2} more on the full profile</div>` : ''}</div>
    <div class="pv-acts"><a class="btn sm" href="/${slug}/${enc(id)}">Open full profile →</a>
      <a class="report" style="margin:0" href="${esc(reportUrl({country: slug, entry: id, name: p[P_.name]}))}">Report →</a></div>
  </div>`;
}

function yearChart(E) {
  const by = {};
  E.forEach(e => { const y = +year(e[E_.date]); if (y) { by[y] = by[y] || {A: 0, B: 0, C: 0}; by[y][e[E_.grade]] = (by[y][e[E_.grade]] || 0) + 1; } });
  const ys = Object.keys(by).map(Number);
  if (!ys.length) return '<p class="empty">No dated statements yet.</p>';
  const y0 = Math.min(...ys), y1 = Math.max(...ys), n = y1 - y0 + 1;
  const tot = y => by[y] ? by[y].A + by[y].B + by[y].C : 0;
  const mx = Math.max(...ys.map(tot)), W = 720, H = 260, L = 34, B = 24, bw = (W - L) / n;
  const step = mx > 200 ? 100 : mx > 100 ? 50 : mx > 40 ? 20 : mx > 16 ? 10 : 5;
  let s = '';
  for (let v = 0; v <= mx; v += step) { const y = H - B - (v / mx) * (H - B - 10); s += `<line class="gl" x1="${L}" x2="${W}" y1="${y}" y2="${y}"/><text x="${L - 6}" y="${y + 3}" text-anchor="end">${v}</text>`; }
  const every = n > 24 ? 5 : n > 12 ? 2 : 1;
  for (let i = 0; i < n; i++) {
    const y = y0 + i, x = L + i * bw, d = by[y] || {A: 0, B: 0, C: 0};
    let top = H - B, g = `<g><title>${y}: ${tot(y)} statements (${d.A} explicit, ${d.B} named, ${d.C} implied)</title><rect class="hit" x="${x}" y="0" width="${bw}" height="${H - B}"/>`;
    ['A', 'B', 'C'].forEach(k => { const h = (d[k] / mx) * (H - B - 10); if (h > 0) { top -= h; g += `<rect class="${k}" x="${(x + bw * .14).toFixed(1)}" y="${top.toFixed(1)}" width="${(bw * .72).toFixed(1)}" height="${h.toFixed(1)}"/>`; } });
    s += g + '</g>';
    if ((y % every === 0) || n <= 12) s += `<text x="${x + bw / 2}" y="${H - 6}" text-anchor="middle">${n > 12 ? "'" + String(y).slice(2) : y}</text>`;
  }
  return `<svg class="yearchart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Statements per year from ${y0} to ${y1}">${s}</svg>`;
}

// The country map: pan by dragging, zoom with the buttons or a double click; a click selects an area.
function countryMap(D, slug, onShowAll) {
  const box = $('#mapbox'), panel = $('#panel');
  const [vx, vy, vw, vh] = D.vb;
  const mx = Math.max(1, ...D.C.map(c => c[6].length)), mxUp = Math.max(1, ...D.C.map(c => c[9] || 0));
  const svgNS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNS, 'svg');
  svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', `Map of ${D.meta.name} by area`);
  if (D.C.length > 2000) svg.classList.add('dense');
  // Areas with their own supporters are shaded from a clearly visible start; areas whose region has supporters
  // known only at a level above (a province, département, state or län) get a faint tint graded by how many are known
  // there, from 8% to 28%: always lighter than the 42% where real local supporters start, so the two never look
  // alike; region outlines go on top.
  svg.innerHTML = `<g>${D.C.map((c, i) => { const n = c[6].length, up = c[9] || 0;
      const point = c[11] ? ' location-point' : '';
      if (n) return `<path data-i="${i}" class="u-sup${point}" style="--t:${(.42 + .58 * Math.log(n + 1) / Math.log(mx + 1)).toFixed(3)}" d="${c[7]}"/>`;
      if (up) return `<path data-i="${i}" class="u-up${point}" style="--t:${(.08 + .2 * Math.log(up + 1) / Math.log(mxUp + 1)).toFixed(3)}" d="${c[7]}"/>`;
      return `<path data-i="${i}" class="u-none${point}" d="${c[7]}"/>`; }).join('')}</g>
    ${(D.R || []).length ? `<g class="regions${(D.R2 || []).length ? ' lower' : ''}">${D.R.map(d => `<path d="${d}"/>`).join('')}</g>` : ''}
    ${(D.R2 || []).length ? `<g class="regions upper">${D.R2.map(d => `<path d="${d}"/>`).join('')}</g>` : ''}`;
  const frame = document.createElement('div'); frame.className = 'mapframe'; frame.appendChild(svg);
  box.prepend(frame);
  box.style.setProperty('--ar', Math.max(.75, Math.min(1.6, vw / vh)).toFixed(3));
  const pz = panZoom(svg, D.vb, {
    onView: (x, y, w, h) => svg.setAttribute('viewBox', `${x} ${y} ${w} ${h}`),
    onHover: e => {
      const p = e.target.closest('path[data-i]');
      if (p) { const c = D.C[+p.dataset.i], n = c[6].length;
        showTip(`<b>${esc(c[0])}</b><span>${n ? fmt(n) + ' supporter' + (n === 1 ? '' : 's') : c[9] ? `none recorded here yet; ${fmt(c[9])} elsewhere in ${esc(c[10])}` : 'none recorded yet'}${c[11] ? ' · location only; boundary unavailable' : ''}</span>`, e.clientX, e.clientY); }
      else hideTip();
    },
    onTap: e => { const p = e.target.closest('path[data-i]'); if (p) select(D.C[+p.dataset.i][8]); }});
  svg.addEventListener('pointerleave', hideTip);
  const fit = smooth => pz.fit(smooth);
  box.querySelector('.zoomer').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.z === 'in') pz.zoomAt(.6); else if (b.dataset.z === 'out') pz.zoomAt(1 / .6); else { select(null); fit(); } });
  let selPath = null;
  const ro = new ResizeObserver(() => { if (!selPath) fit(false); });
  ro.observe(svg);

  function select(path, smooth = true) {
    selPath = path;
    $$('path.sel', svg).forEach(p => p.classList.remove('sel'));
    if (!path) { home(); fit(smooth); return; }
    const idx = D.C.map((c, i) => [c, i]).filter(([c]) => c[8] === path || c[8].startsWith(path + ' > ')).map(([, i]) => i);
    const els = idx.map(i => svg.querySelector(`path[data-i="${i}"]`)).filter(Boolean);
    els.forEach(p => { p.classList.add('sel'); p.parentNode.appendChild(p); });
    if (els.length) {
      let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity;
      els.forEach(p => { const bb = p.getBBox(); a = Math.min(a, bb.x); b = Math.min(b, bb.y); c = Math.max(c, bb.x + bb.width); d = Math.max(d, bb.y + bb.height); });
      const minW = vw / 6, cw = Math.max(c - a, minW), chh = Math.max(d - b, minW / pz.aspect());
      const v = pz.target((a + c) / 2 - cw / 2, (b + d) / 2 - chh / 2, cw, chh, .35);
      if (smooth) pz.animate(v); else pz.set(v);
    }
    detail(path);
  }
  function home() {
    const withSup = D.placeList.filter(p => p.n).sort((a, b) => b.n - a.n);
    panel.innerHTML = `<div class="kicker">All places</div><h3 style="margin-top:8px">${esc(D.meta.name)}</h3>
      <input class="field" id="pl-q" type="search" placeholder="Find a place" style="margin-top:14px;width:100%" aria-label="Find a place">
      <div class="scroll" id="pl-list"></div>
      <p class="note" style="margin-bottom:0">${fmt(D.meta.units_with_supporters)} of ${fmt(D.meta.units)} areas have a recorded supporter${D.nationalOnly ? `, and ${fmt(D.nationalOnly)} supporters work at national level with no local area` : ''}. Click an area on the map, or pick one here.</p>`;
    const list = $('#pl-list', panel);
    const draw = q => {
      const t = norm(q);
      const rows = (t ? D.placeList.filter(p => norm(p.name).includes(t)).sort((a, b) => b.n - a.n) : withSup).slice(0, 200);
      list.innerHTML = rows.map(p => `<button type="button" class="prow" data-p="${esc(p.path)}"><span>${esc(p.name)}<span class="sub">${esc(p.path.split(' > ').slice(1, -1).join(' › ') || D.meta.name)}</span></span><span class="n">${p.n || '·'}</span></button>`).join('')
        || '<p class="empty" style="padding:16px 0">No place by that name.</p>';
    };
    draw('');
    $('#pl-q', panel).addEventListener('input', e => draw(e.target.value));
    list.addEventListener('click', e => { const b = e.target.closest('[data-p]'); if (b) select(b.dataset.p); });
  }
  function detail(path) {
    const pl = D.placeList.find(p => p.path === path);
    const ids = [...idsForPlace(D, path)];
    const person = i => D.byId[i];
    const people = ids.map(person).filter(Boolean).sort(byStrength);
    const name = pl ? pl.name : path.split(' > ').pop();
    const state = people.length ? `${fmt(people.length)} supporter${people.length === 1 ? '' : 's'}` : 'Nobody recorded yet';
    const row = p => `<a class="prow" href="/${slug}/${enc(p[P_.id])}"><span>${glyph(p[P_.grade])}&nbsp; ${esc(p[P_.name])}<span class="sub">${esc([label(TYPE, p[P_.type]), p[P_.role]].filter(Boolean).join(' · ').slice(0, 80))}</span></span><span class="n">→</span></a>`;
    // The wider area: each level above this place (nearest first, then the country) with the supporters placed at
    // that level as a whole, such as a state's legislators. A place with nobody of its own shows the nearest of them.
    const parts = path.split(' > ');
    const own = new Map(D.places.map(q => [q.path, q.ids]));
    // A level below the country counts everyone inside it (someone in Suffolk is also in the East of England); the country level
    // counts only those placed at the national level as a whole.
    const wider = parts.slice(0, -1).map((_, k) => parts.slice(0, k + 1).join(' > ')).reverse()
      .map(a => ({path: a, name: a.includes(' > ') ? a.split(' > ').pop() : `${D.meta.name}, national level`, inside: a.includes(' > '),
                  ids: (a.includes(' > ') ? [...idsForPlace(D, a)] : (own.get(a) || [])).filter(i => person(i) && !people.includes(person(i)))}))
      .filter(w => w.ids.length);
    const near = !people.length && wider[0];
    const shown = near ? near.ids.map(person).sort(byStrength) : people;
    panel.innerHTML = `<div><button class="chip" type="button" id="pl-back">← All places</button></div>
      <h3 style="margin-top:16px">${esc(name)}</h3>
      <div class="path">${esc(path)}</div>
      <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap"><span class="tag ${people.length ? 'signal' : ''}">${esc(state)}</span></div>
      <div class="scroll">
        ${near ? `<div class="kicker" style="margin-top:6px">${near.inside ? `Elsewhere in ${esc(near.name)}` : `Known for ${esc(near.name)} as a whole`} · ${fmt(near.ids.length)}</div>` : ''}
        ${shown.slice(0, 40).map(row).join('')}
        ${wider.length ? `<div class="kicker" style="margin-top:18px">The wider area</div>
          ${wider.map((w, k) => `<button type="button" class="prow" data-up="${k}"><span>${esc(w.name)}<span class="sub">${w.inside ? 'supporters elsewhere in this area' : 'supporters for the area as a whole'}</span></span><span class="n">${fmt(w.ids.length)} →</span></button>`).join('')}` : ''}
        </div>
      <div class="pl-actions">
        ${people.length ? `<button class="btn sm ghost" type="button" id="pl-all">Show ${people.length > 40 ? 'all ' + fmt(people.length) : 'them'} in the directory ↓</button>`
          : near && near.ids.length > 40 ? `<button class="btn sm ghost" type="button" id="pl-near">Show all ${fmt(near.ids.length)} in ${esc(near.name)} ↓</button>` : ''}
        <a class="btn sm" href="${esc(suggestUrl({country: D.meta.name, place: path.split(' > ').slice(1).reverse().join(', ')}))}">Suggest a supporter from ${esc(name)} →</a>
      </div>`;
    $('#pl-back', panel).onclick = () => select(null);
    const all = $('#pl-all', panel); if (all) all.onclick = () => onShowAll(path);
    const nb = $('#pl-near', panel); if (nb) nb.onclick = () => onShowAll(near.path);
    $$('[data-up]', panel).forEach(b => b.onclick = () => { const w = wider[+b.dataset.up]; w.path.includes(' > ') ? select(w.path) : go(`/${slug}/directory?level=national`); });
  }
  fit(false); home();
  return {select};
}

// ---------- person ----------
async function personPage(slug, id) {
  main.innerHTML = '<div class="loading">Loading</div>';
  const D = await loadCountry(slug), m = D.meta, p = D.byId[id];
  if (!p) return notFound();
  const docs = ((await WORLD()).resources || []).filter(r => (r.people || []).some(x => x[0] === slug && x[1] === id));
  setTitle(`${p[P_.name]} (${m.name})`);
  const ev = (D.evBy[id] || []).slice().sort((a, b) => (b[E_.date] || '').localeCompare(a[E_.date] || '') || (a[E_.grade] || '').localeCompare(b[E_.grade] || ''));
  const crumbs = placeCrumbs(D, slug, p), linkBtns = profileLinks(p);
  // Others in the same, most specific area.
  const mine = D.places.filter(pl => pl.ids.includes(id) && pl.path.includes(' > ')).sort((a, b) => b.path.length - a.path.length)[0];
  const near = mine ? [...idsForPlace(D, mine.path)].filter(i => i !== id).map(i => D.byId[i]).filter(Boolean).sort(byStrength).slice(0, 8) : [];
  // Linked entries carry each entry's own description (type and role, as in Nearby), not the wording of the link. Leaders and staff come first.
  // A person's own party is already a tag at the top of their page, so that link is not listed again.
  const LINK_ORDER = ['leads', 'works_for', 'founded', 'funds', 'member_of', 'coalition_partner', 'co_author', 'co_signatory', 'party_of'];
  const links = D.L.filter(l => (l[0] === id || l[1] === id) && !(l[2] === 'party_of' && l[0] === id)).map(l => [D.byId[l[0] === id ? l[1] : l[0]], l]).filter(x => x[0])
    .sort((a, b) => LINK_ORDER.indexOf(a[1][2]) - LINK_ORDER.indexOf(b[1][2]));
  // The type is dropped when the role already begins with it ("Think tank · Think tank / research unit").
  const linkDesc = q => { const t = label(TYPE, q[P_.type]), r = q[P_.role] || ''; return r && norm(r).startsWith(norm(t)) ? r : [t, r].filter(Boolean).join(' · '); };
  const linkRow = ([q]) => `<a href="/${slug}/${enc(q[P_.id])}">${esc(q[P_.name])}<span>${esc(linkDesc(q))}</span></a>`;
  const LINKS_SHOWN = 12;
  const firstY = year(p[P_.first]), lastY = year(p[P_.last]);
  main.innerHTML = `
  <div class="wrap fade">
    <nav class="crumbs" aria-label="Breadcrumb">${m.supranational ? '<a href="/parliaments">All parliaments</a>' : '<a href="/countries">All countries</a>'}<span>/</span><a href="/${slug}">${esc(m.name)}</a><span>/</span><a href="/${slug}/directory">Directory</a></nav>
    <div class="person">
      <aside class="p-side">
        <div class="kicker">${esc(label(TYPE, p[P_.type]))}${p[P_.level] ? ' · ' + esc(label(LEVEL, p[P_.level])) : ''}</div>
        <h1>${esc(p[P_.name])}</h1>
        <div class="p-role">${esc([p[P_.role], p[P_.aff]].filter(Boolean).join(' · '))}</div>
        <div class="p-tags">${p[P_.party] ? `<a class="tag signal" style="text-decoration:none" href="/${slug}/directory?party=${enc(p[P_.party])}">${esc(p[P_.party])}</a>` : ''}${p[P_.other].map(t => `<span class="tag">${esc(label(TYPE, t))}</span>`).join('')}</div>
        ${crumbs ? `<div class="p-place">${PIN}${crumbs}</div>` : ''}
        ${linkBtns ? `<div class="p-links">${linkBtns}</div>` : ''}
        <dl class="kv p-summary" style="margin-top:28px">
          <div><span>Strongest evidence</span><b>${glyph(p[P_.grade])}&nbsp; ${esc(GRADE[p[P_.grade]] || '')}</b></div>
          <div><span>Statements on record</span><b>${p[P_.n]}${firstY ? ` · ${firstY === lastY ? firstY : firstY + '–' + lastY}` : ''}</b></div>
          ${p[P_.des].length ? `<div><span>Backs</span><b>${p[P_.des].map(d => esc(label(DES, d))).join('<br>')}</b></div>` : ''}
        </dl>
        <div id="elsewhere"></div>
        ${p[P_.notes] ? `<p class="p-note">${esc(p[P_.notes])}</p>` : ''}
        <a class="report" href="${esc(reportUrl({country: slug, entry: id, name: p[P_.name], page: `/${slug}/${id}`}))}">Something wrong, or want this removed? Report it →</a>
      </aside>
      <div class="statements">
        <h2>On the record <span class="n">${ev.length} statement${ev.length === 1 ? '' : 's'}</span></h2>
        <div style="margin-top:18px">${ev.map(e => evCard(e, m, slug)).join('')}</div>
        ${docs.length ? `<div class="nearby"><div class="kicker">Bills and reports</div><h3>Sponsored or written by ${esc(p[P_.name])}</h3><div class="rlist">${docs.map(r => resCard(r)).join('')}</div></div>` : ''}
        ${near.length ? `<div class="nearby"><div class="kicker">Nearby</div><h3>Also in ${esc(mine.name)}</h3>
          <div class="mini">${near.map(q => `<a href="/${slug}/${enc(q[P_.id])}">${glyph(q[P_.grade])}&nbsp; ${esc(q[P_.name])}<span>${esc([label(TYPE, q[P_.type]), q[P_.role]].filter(Boolean).join(' · '))}</span></a>`).join('')}</div>
          <p style="margin-top:14px;font-size:14px"><a href="/${slug}/directory?place=${enc(mine.path)}">See everyone in ${esc(mine.name)} →</a></p></div>` : ''}
        ${links.length ? `<div class="nearby"><div class="kicker">Connections</div><h3>Linked entries</h3>
          <div class="mini linked">${links.slice(0, LINKS_SHOWN).map(linkRow).join('')}</div>
          ${links.length > LINKS_SHOWN ? `<details class="res-more"><summary>+${fmt(links.length - LINKS_SHOWN)} more</summary><div class="mini linked">${links.slice(LINKS_SHOWN).map(linkRow).join('')}</div></details>` : ''}</div>` : ''}
      </div>
    </div>
  </div>`;
  // The same person on other countries' registers, linked by their Wikidata ID.
  if (p[P_.qid]) Promise.all([INDEX(), WORLD()]).then(([I, W]) => {
    const names = Object.fromEntries((W.countries || []).map(c => [c.slug, c.name]));
    const other = I.people.filter(r => r[8] === p[P_.qid] && r[0] !== slug);
    const box = $('#elsewhere');
    if (box && other.length) box.innerHTML = `<p class="p-else">Also on the record in ${other.map(r => `<a href="/${r[0]}/${enc(r[1])}">${esc(names[r[0]] || r[0].toUpperCase())}</a>`).join(', ')}</p>`;
  });
}
function evCard(e, m, slug) {
  const url = safeUrl(e[E_.url]);
  return `<article class="ev">
    <div class="ev-meta"><span class="d">${esc(e[E_.date] || 'Undated')}</span><span>${esc(label(EVT, e[E_.type]))}</span><span>${glyph(e[E_.grade])}&nbsp; ${esc(GRADE[e[E_.grade]] || '')}</span>${e[E_.des] ? `<span>${esc(label(DES, e[E_.des]))}</span>` : ''}</div>
    ${e[E_.quote] ? `<blockquote>${/^[a-z]/.test(e[E_.quote]) ? '…' : ''}${esc(e[E_.quote])}</blockquote>` : ''}
    ${e[E_.detail] ? `<p class="muted" style="font-size:14px;margin-top:-4px">${esc(e[E_.detail])}</p>` : ''}
    <div class="ev-src">
      <div>${url ? ext(url, esc(e[E_.title] || e[E_.pub] || url) + ' ↗', 's') : esc(e[E_.title])}<span class="pub">${esc(e[E_.pub])}</span></div>
      <div class="ev-foot">${safeUrl(e[E_.archive]) ? `<a href="${esc(safeUrl(e[E_.archive]))}" target="_blank" rel="noopener">Archived copy</a> · ` : ''}<a href="${esc(reportUrl({country: slug, evidence: e[E_.id]}))}">Report</a></div>
    </div>
  </article>`;
}

// ---------- static pages ----------
// ---------- about ----------
// What changed each day. The numbers are counted from git by scripts/changelog.py; the words are written by hand in data/changelog_notes.json.
const KIND_LABEL = {added: 'Added', improved: 'Improved', corrected: 'Corrected'};
async function changelogPage(W) {
  setTitle('Changelog');
  main.innerHTML = '<div class="loading">Loading</div>';
  const days = await getJSON('/data/changelog.json');
  const iso = {}; W.countries.forEach(c => { iso[c.slug] = c; });
  const dayFmt = d => new Date(d + 'T12:00:00').toLocaleDateString('en-GB', {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
  const sum = (rows, i) => rows.reduce((n, r) => n + r[i], 0);
  const entry = e => {
    const rows = e.countries, s = sum(rows, 2), ev = sum(rows, 4), removed = sum(rows, 3) + sum(rows, 5);
    const nums = [s ? `<b>${fmt(s)}</b> supporters added` : '', ev ? `<b>${fmt(ev)}</b> statements added` : '', e.new_countries.length ? `<b>${e.new_countries.length}</b> new ${e.new_countries.length === 1 ? 'country' : 'countries'}` : '', (e.stories || []).length ? `<b>${e.stories.length}</b> ${e.stories.length === 1 ? 'story' : 'stories'}` : '', (e.arguments || []).length ? `<b>${e.arguments.length}</b> argument ${e.arguments.length === 1 ? 'page' : 'pages'}` : ''].filter(Boolean);
    const table = rows.length ? `<details class="cl-by"><summary>By country (${rows.length})</summary><table><thead><tr><th>Country</th><th>Supporters</th><th>Statements</th></tr></thead><tbody>${rows.map(r => `<tr><td>${iso[r[0]] ? `<a href="/${r[0]}">${esc(r[1])}</a>` : esc(r[1])}</td><td>${r[2] ? '+' + fmt(r[2]) : ''}${r[3] ? ` <span class="muted">−${fmt(r[3])}</span>` : ''}</td><td>${r[4] ? '+' + fmt(r[4]) : ''}${r[5] ? ` <span class="muted">−${fmt(r[5])}</span>` : ''}</td></tr>`).join('')}</tbody></table>${removed ? '<p class="muted">Minus figures are entries merged or removed that day.</p>' : ''}</details>` : '';
    return `<article class="cl-day" id="d${e.date}"><h2>${dayFmt(e.date)}</h2>
      ${e.summary ? `<p class="cl-sum">${esc(e.summary)}</p>` : ''}
      ${nums.length ? `<p class="cl-nums">${nums.join(' · ')}</p>` : ''}
      ${(e.items || []).length ? `<ul class="cl-items">${e.items.map(i => `<li><span class="cl-kind cl-${i.kind}">${KIND_LABEL[i.kind] || ''}</span> ${esc(i.text)}</li>`).join('')}</ul>` : ''}
      ${table}</article>`;
  };
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Changelog</div><h1>What changed, <em>day by day</em></h1>
    <p class="lede" style="margin-top:18px">Every day the register or the site changed, newest first. Numbers are counted from the record of changes, so they are exact. Each change is counted once, on the day it was added.</p></div>
    <div class="wrap changelog" style="margin-top:28px">${days.map(entry).join('')}</div>`;
}
function aboutPage(W) {
  setTitle('About');
  const cs = W.countries, tot = k => k === 'supporters' && W.unique_supporters != null ? W.unique_supporters : cs.reduce((n, c) => n + (c[k] || 0), 0);
  const seats = [...cs, ...(W.bodies || [])].reduce((n, c) => n + (c.chambers || []).reduce((m, x) => m + x[1], 0), 0);
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">About</div><h1>A register of who <em>says so</em></h1></div>
  <div class="wrap two" style="margin-top:36px">
    <div class="prose">
      <p class="lede" style="max-width:none">Wealth Tax Supporters is an open, sourced register of the public figures and organisations that have backed a wealth tax on the record, country by country, from national parliaments down to a single town.</p>
      <h2>Why it exists</h2>
      <p>Supporters of a wealth tax are spread thin. A union in one country, a mayor in another, an economist who signed a letter, a party that put it in its programme. Nobody could see them in one place, so each looked alone, and the debate was left to those who oppose it. A register that shows who has said it, and where, lets supporters find each other and lets everyone else see how much backing there already is.</p>
      <h2>What it is, and is not</h2>
      <p>It lists supporters only. It is not a poll, so it does not say how many people agree (the <a href="/resources?kind=poll">polls</a> do), and it does not rank or score anyone. It counts only an actual tax on wealth, and every entry links to the statement, vote or letter it rests on. An empty place on a map means nobody has been recorded yet, never that nobody there supports it. <a href="/method">The method</a> sets out the rules.</p>
      <h2>Where it stands</h2>
      <p>${fmt(tot('supporters'))} public figures and organisations in ${cs.length} countries, ${fmt(tot('evidence'))} sourced statements, and ${fmt(seats)} parliamentary seats charted on the <a href="/parliaments">Parliaments</a> page, with the <a href="/resources">resources</a> behind the debate. It grows with every research run.</p>
      <h2>Who makes it</h2>
      <p>The register is built by <a href="https://github.com/Egalitaristen" target="_blank" rel="noopener">Egalitaristen</a> and contributors, working in the open. The research is done with an AI workflow that follows written rules, and every change is reviewed in a pull request before it goes live, because AI makes mistakes. Every claim carries its source, so anyone can check it, and corrections are made in public.</p>
      <h2>Open by design</h2>
      <p>The code and the data live in one <a href="https://github.com/${REPO}" target="_blank" rel="noopener">public repository</a>. The data is free to reuse under CC BY 4.0, with a CSV download for every country. The <a href="https://github.com/${REPO}/blob/main/ROADMAP.md" target="_blank" rel="noopener">roadmap</a> shows what is planned and what waits for a date.</p>
      <h2>Take part</h2>
      <ul>
        <li><a href="/contribute#suggest">Suggest a supporter</a> we have missed, with a link to where they said it.</li>
        <li><a href="/contribute">Start a register</a> for your country, or help check the entries already here.</li>
        <li><a href="/feedback">Send feedback or report a bug</a> about the site.</li>
        <li>Join the conversation on <a href="https://discord.gg/yCjEK47aeh" target="_blank" rel="noopener">Discord</a>.</li>
      </ul>
      <h2>Removal and corrections</h2>
      <p>Anyone listed can ask to be removed or corrected, using the report link on their entry or the <a href="/report?kind=removal">report form</a>.</p>
    </div>
    <aside class="aside-card"><h3>How is it built?</h3><p>What counts as support, how evidence is graded and how it is checked.</p>
      <p><a class="btn sm" href="/method">Read the method</a></p>
      <p style="margin:18px 0 0"><a href="https://github.com/${REPO}" target="_blank" rel="noopener">Source on GitHub ↗</a></p></aside>
  </div>`;
}

const DES_NOTE = {
  annual_net_wealth: 'a yearly tax on net assets above a threshold',
  one_off_levy: 'a single charge on net wealth',
  billionaire_minimum: 'a minimum tax, as a share of wealth, for the very rich',
  unrealised_gains: 'a yearly tax on gains that have not been sold yet',
  partial_wealth: 'a recurring tax on a broad class of assets, such as financial assets',
  defend_existing: 'opposing the repeal of a wealth tax, or backing a higher rate',
  wealth_tax_unspecified: '"we need a wealth tax", with no design given',
};
const NOT_COUNTED = [
  ['Taxes on income', 'higher income or dividend tax, or a surcharge on high earners'],
  ['Taxes on selling or passing on', 'capital gains when assets are sold, inheritance, estate and gift taxes, transaction taxes'],
  ['Taxes on one kind of property', 'mansion, council or property tax reform, land value tax'],
  ['Taxes on firms', 'corporate and windfall taxes'],
  ['Closing loopholes', 'tax-avoidance rules and enforcement on their own'],
  ['"Tax the rich"', 'or "fair share", with no words about wealth, net worth or unrealised gains'],
];
const GRADE_EXPLAIN = {
  A: {sum: 'The person or organisation backs a specific design, or has done something formal for it.',
    items: ['Voted for it, sponsored or co-sponsored a bill, or signed a motion or letter that calls for it', 'Named a rate, a threshold or a proposal ("2% on assets over £10m", a billionaire minimum tax)', 'An organisation adopted it as policy, or an author published a paper or report recommending it', 'Gave supportive testimony to a parliament or committee'],
    not: 'A vote on a whole budget, or on an inheritance or property tax, is not enough.'},
  B: {sum: 'They say they back "a wealth tax", a "billionaire tax" or the local equivalent, by name, without specifics.',
    items: ['A speech, op-ed, interview or post that says a wealth tax should be introduced', 'Listed as an endorser on a campaign\'s own page. That is the campaign\'s claim, so it stays at Named until the person\'s own statement, vote or signature is found'],
    not: 'Saying only that the rich should pay more is not B.'},
  C: {sum: 'The words probably mean a wealth tax but could mean something else, so the entry is flagged as appearing to support it.',
    items: ['"Make the super-rich pay on what they own", where the context points to wealth', 'A phrase such as "tax wealth like work", which can mean aligning capital gains with income tax, and nothing else in the person\'s record settles it'],
    not: 'C still needs words about wealth. "Those with most should contribute more", or a name on an event programme with no words spoken, is left out.'},
};

function methodPage(W) {
  setTitle('Method');
  const gh = path => `https://github.com/${REPO}/${path}`;
  const gl = (path, text) => `<a href="${gh(path)}" target="_blank" rel="noopener">${text} ↗</a>`;
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Method</div><h1>How the register <em>is built</em></h1></div>
  <div class="wrap two" style="margin-top:36px">
    <div class="prose">
      <p class="lede" style="max-width:none">Wealth Tax Supporters lists public figures and organisations that have backed a wealth tax in public. It is a register of who has said it on the record, not a poll, and it grows with every research run. It exists so that supporters can find each other, from national parliaments down to a single town.</p>
      <p>Supporters only: nobody is listed as an opponent, and nobody is ranked or scored. The rules below are the whole test. They are the same ones the researchers and the automatic checks follow, and the full text is on ${gl('blob/main/skill/references/definition-and-grades.md', 'GitHub')}.</p>

      <h2 id="support">What counts as support</h2>
      <p>Only an actual tax on wealth: a tax on the stock of what people own, not on what they earn or sell. The person or organisation has to back it in their own words or by their own act (a vote, a bill, a signed letter). These designs count:</p>
      <div class="counts">
        <div class="yes"><h3>Counts</h3>
          <ul>${Object.entries(DES).map(([k, v]) => `<li><b>${esc(v)}</b><span>${esc(DES_NOTE[k] || '')}</span></li>`).join('')}</ul>
          <p class="fine">A cap on individual wealth counts too, as a levy of 100% above a threshold.</p></div>
        <div class="no"><h3>Does not count on its own</h3>
          <ul>${NOT_COUNTED.map(([t, d]) => `<li><b>${esc(t)}</b><span>${esc(d)}</span></li>`).join('')}</ul>
          <p class="fine">Someone who backs one of these <em>and</em> a wealth tax is listed for the wealth tax only.</p></div>
      </div>
      <p>People who argue for the taxes in the right-hand column instead of a wealth tax are left out. They are logged as candidates left out, with the reason, so that nobody checks them twice.</p>
      <h3>Everyone needs their own evidence</h3>
      <p>A party's manifesto, a coalition statement or a campaign's list of endorsers is evidence about that party, coalition or list. It does not make every candidate, member or signatory a supporter. A person is added only for something of their own: their vote on the wealth tax itself, a bill or motion they sponsored or signed, their own speech or article, or a letter they signed that names the tax. Standing for a party, holding a seat or co-authoring a study that does not recommend the tax does not count.</p>

      <h2 id="grades">Grades</h2>
      <p>Every statement is graded on its own, by how explicit it is. The grade says how directly the evidence supports a wealth tax. It is not a measure of how important someone is or how strongly they feel.</p>
      <div class="gcards">${['A', 'B', 'C'].map(g => `<div class="gcard">
        <div class="gh">${glyph(g)}<h3>${esc(GRADE[g])}</h3><span class="kicker">Grade ${g}</span></div>
        <p>${esc(GRADE_EXPLAIN[g].sum)}</p>
        <ul>${GRADE_EXPLAIN[g].items.map(i => `<li>${esc(i)}</li>`).join('')}</ul>
        <p class="fine">${esc(GRADE_EXPLAIN[g].not)}</p></div>`).join('')}</div>
      <p>A supporter's grade is their strongest piece of evidence, so one vote or signed letter makes someone <b>Explicit</b> however many weaker statements they also have. Every grade comes with a one-line note saying why it was given. Weaker grades are targets: the research looks for the statement, vote or signature that would upgrade them. Filter the <a href="/directory">directory</a> by grade to see each group.</p>

      <h2 id="sources">Sources and checking</h2>
      <p>Every statement is quoted word for word from its source and linked to it, with the date of the act or statement. Quotes are checked against the page automatically, and a reviewer reads a sample of every run by hand and checks the grade and the meaning as well as the wording. Where a page is no longer online or blocks readers, an archived copy is linked. Anyone can follow the link and read the source. The checks and the review list are public: ${gl('blob/main/skill/references/pre-pr-checklist.md', 'the checklist')}.</p>
      <h2 id="ai">Made with AI, corrected in public</h2>
      <p>The research is done with an AI research workflow. It starts by asking the open web, in each language of the country, who has argued for a wealth tax and when, then searches parliaments, councils, parties, unions, campaigns and the press, and follows the leads it finds. It works to written rules for what counts (${gl('blob/main/skill/SKILL.md', 'the research skill')}). AI makes mistakes. That is why every claim carries its source, why every pull request is reviewed before it is merged, and why anyone can report an error, which is then fixed in the open.</p>
      <h2 id="coverage">Coverage</h2>
      <p>Countries are researched layer by layer, national first. Regional and local areas are sampled first and searched further where they turn up supporters. The register is never finished: an empty area on a map means <em>nobody recorded yet</em>, not <em>no supporters</em>. On the seat charts, an unlit seat means nothing was found, never opposition. Planned work is on the ${gl('', 'repository')} and the <a href="https://github.com/users/Egalitaristen/projects/3" target="_blank" rel="noopener">roadmap board ↗</a>.</p>
      <h2 id="removal">Removal and corrections</h2>
      <p>Anyone listed can ask to be removed or corrected. Use the report link on the entry or the <a href="/report?kind=removal">report form</a> (you can also <a href="${esc(issueUrl('Removal request: '))}" target="_blank" rel="noopener">open a request on GitHub ↗</a>). Say which entry and, if you can, link a source. People who have died are removed.</p>
      <h2 id="reuse">Reuse</h2>
      <p>The data is free to reuse under the Creative Commons Attribution 4.0 licence. Quotes stay the copyright of their publishers. Each country has CSV downloads on its Method tab, and the whole database is on ${gl('tree/main/data', 'GitHub')}.</p>
      <h2 id="next">What comes next</h2>
      <p>Today the register lists public figures and organisations only. A way for ordinary supporters to find each other in their own area is planned, with privacy and consent built in first. It is not open yet.</p>
    </div>
    <aside class="aside-card"><h3>Spotted a mistake?</h3><p>Say which entry is wrong and, if you can, link a source. No account needed.</p>
      <p><a class="btn sm" href="${reportUrl()}">Report a mistake →</a></p>
      <div class="kicker" style="margin-top:22px">Try it</div>
      <ul class="alinks"><li><a href="/calculator">Wealth tax bracket calculator</a></li></ul>
      <div class="kicker" style="margin-top:22px">Help build it</div>
      <ul class="alinks">
        <li><a href="/contribute#suggest">Suggest a supporter we missed</a></li>
        <li><a href="/contribute">Help check entries or start a country</a></li>
        <li><a href="/feedback">Send feedback</a></li>
        <li>${gl('blob/main/CONTRIBUTING.md', 'Contributing guide')}</li>
        <li><a href="${DISCORD}" target="_blank" rel="noopener">Join the Discord ↗</a></li>
      </ul>
      <div class="kicker" style="margin-top:22px">Read the rules</div>
      <ul class="alinks">
        <li>${gl('blob/main/skill/references/definition-and-grades.md', 'What counts and the grades')}</li>
        <li>${gl('blob/main/skill/SKILL.md', 'The full research method')}</li>
        <li>${gl('', 'Source code and data')}</li>
        <li><a href="https://github.com/users/Egalitaristen/projects/3" target="_blank" rel="noopener">Roadmap ↗</a></li>
      </ul></aside>
  </div>`;
}
function contributePage(W, params) {
  setTitle('Contribute');
  const started = new Set(W.countries.map(c => c.name));
  const names = W.all_countries || [...started].sort();
  const val = k => esc(params.get(k) || '');
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Contribute</div><h1>Help build <em>the register</em></h1>
    <p class="lede" style="margin-top:18px">The register is built in the open, by anyone. Suggest a supporter we have missed, help check what is here, or start a country. No account is needed to suggest someone.</p></div>
  <div class="wrap two" style="margin-top:36px">
    <div>
    <section id="suggest"><h2 class="sec-h">Suggest a supporter</h2>
    <p class="lede" style="max-width:none;margin:0 0 18px">Know a public figure or organisation who has backed a wealth tax in public? A name, a country and a link to where they said it is enough.</p>
    <form class="suggest" id="suggest-form" novalidate>
      <label><span>Who <b>*</b></span><input class="field" name="name" required maxlength="200" placeholder="Name of the person or organisation" autocomplete="off"></label>
      <div class="pair">
        <label><span>Country <b>*</b></span><input class="field" name="country" required maxlength="80" list="sg-countries" value="${val('country')}" placeholder="Any country, type to search" autocomplete="off"><small>Any country. Where no register has started yet, we keep the suggestion for when one does.</small></label>
        <label><span>Where in the country</span><input class="field" name="place" maxlength="200" value="${val('place')}" placeholder="Town, region or constituency" autocomplete="off"></label>
      </div>
      <datalist id="sg-countries">${names.map(n => `<option value="${esc(n)}"${started.has(n) ? ' label="Register started"' : ''}>`).join('')}</datalist>
      <label><span>Where they said it <b>*</b></span><textarea class="field" name="links" rows="3" required maxlength="2000" placeholder="https://… one link per line: an article, video, post, letter or vote"></textarea></label>
      <label><span>What they said, or why they belong here</span><textarea class="field" name="said" rows="5" maxlength="3000" placeholder="A quote, or a few words on what they back (a tax on wealth, not just “tax the rich”)"></textarea></label>
      <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="suggest-foot"><button class="btn" type="submit" id="sg-send">Send suggestion</button><span class="sg-msg" id="sg-msg" role="status"></span></div>
      <p class="fine">We check every suggestion against its source before it appears, so it can take a while. We don't ask who you are. To stop spam we keep a scrambled code of your connection that changes every day and can't be traced back to you.</p>
    </form></section>
    <div class="prose" style="margin-top:56px">
      <h2>Help check what is here</h2>
      <p>Open an entry, follow the source, and report anything that does not match. Polls, papers, reports and bills on the <a href="/resources">Resources</a> page can be added too: see the contributing guide.</p>
      <h2>Start a country</h2>
      <p>Registers are built one country at a time. ${W.countries.length} ${W.countries.length === 1 ? 'country is' : 'countries are'} underway: ${W.countries.map(c => esc(c.name)).join(', ')}.</p>
      <ol>
        <li><b>Open a "new country" issue</b> on GitHub, so nobody else starts the same one. Pick a depth: a seed run finds the most prominent supporters in every layer and plans the next runs.</li>
        <li><b>Run the research workflow.</b> The repository has a written workflow (a Claude skill) with the rules for what counts, how to grade evidence and how to record sources. It sets up the country folder and the geography for the map.</li>
        <li><b>Open a pull request</b> with the new <code>data/&lt;country&gt;/</code> folder. Checks run automatically, and the site rebuilds once it is merged.</li>
      </ol>
    </div></div>
    <aside class="aside-card"><h3>Other ways</h3>
      <p>Prefer to talk it through, or have a whole list? Post it in the Discord and someone will pick it up.</p>
      <p><a class="btn sm" href="${DISCORD}" target="_blank" rel="noopener">Join the Discord ↗</a></p>
      <p style="margin-top:18px">Have a GitHub account? Open an issue, and follow it as it is checked.</p>
      <p><a class="btn sm ghost" href="${esc(githubSuggestUrl({country: folderOf(params.get('country') || '')}))}" target="_blank" rel="noopener">Suggest on GitHub ↗</a></p>
      <p><a class="btn sm ghost" href="https://github.com/${REPO}/issues/new?template=new-country.yml" target="_blank" rel="noopener">Start a new country ↗</a></p>
      <p style="margin:18px 0 0"><a href="https://github.com/${REPO}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Contributing guide ↗</a><br><a href="https://github.com/${REPO}/blob/main/skill/SKILL.md" target="_blank" rel="noopener">The research workflow ↗</a></p>
      <p class="fine" style="margin-top:18px">What counts: a public statement, vote, letter or policy backing a tax on wealth (net assets), such as an annual wealth tax or a billionaire minimum tax. Read <a href="/method">the method</a>.</p></aside>
  </div>`;
  const form = $('#suggest-form'), msg = $('#sg-msg'), send = $('#sg-send');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    data.page = document.referrer && new URL(document.referrer).origin === location.origin ? new URL(document.referrer).pathname : '';
    if (!data.name.trim() || !data.country.trim() || !data.links.trim()) { msg.textContent = 'Please fill in who, the country and at least one link.'; msg.className = 'sg-msg err'; return; }
    send.disabled = true; msg.textContent = 'Sending…'; msg.className = 'sg-msg';
    try {
      const r = await fetch('/api/suggest', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(data)});
      const out = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(out.error || 'Could not send it. Please try again, or post it on Discord.');
      form.innerHTML = `<div class="sg-done"><h2>Thank you.</h2><p>We'll check <b>${esc(data.name)}</b> against the source and add them if it holds up.</p>
        <p style="margin-top:18px"><a class="btn" href="/contribute${data.country ? '?country=' + enc(data.country) : ''}#suggest">Suggest someone else</a></p></div>`;
    } catch (err) {
      msg.textContent = err.message; msg.className = 'sg-msg err'; send.disabled = false;
    }
  });
}

// ---------- the global directory: everyone, every country ----------
async function globalDirectory(W, params) {
  setTitle(TYPES_PL[params.get('type')] && !params.get('country') && !params.get('q') ? `${TYPES_PL[params.get('type')]} who back a wealth tax · Directory` : 'Directory');
  const S = await searchData();
  const csv = k => (params.get(k) || '').split(',').map(s => s.trim()).filter(Boolean);
  const rank = {A: 0, B: 1, C: 2};
  const countries = S.countries.slice().sort((a, b) => a.name.localeCompare(b.name));
  const types = [...new Set(S.people.map(p => p.type))].sort((a, b) => label(TYPES_PL, a).localeCompare(label(TYPES_PL, b)));
  const ST = {q: params.get('q') || '', countries: csv('country').map(folderOf).filter(s => S.cname[s]), types: csv('type').filter(t => types.includes(t)),
    grade: params.get('grade') || '', sort: params.get('sort') || 'strength', limit: 100};
  main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Everyone on the record</div><h1>The global <em>directory</em></h1>
    <p class="lede" style="margin-top:18px">${fmt(S.uniq.length)} public figures and organisations in ${S.countries.length} countries, each with the statement they rest on. Pick one or more countries and types, and the numbers beside each choice show how many people match everything else you have chosen.</p></div>
    <div class="wrap" style="margin-top:28px;padding-bottom:72px"><section class="c-sec"><div class="dir-main">
      <div class="filters g-filters">
        <div class="fl fl-q"><label for="g-q">Search</label><input class="field q" id="g-q" type="search" placeholder="Name, role, place or country" value="${esc(ST.q)}" autocomplete="off"></div>
        <div class="fl"><span class="fl-l" id="g-country-l">Countries</span>${msHtml('g-country', 'countries', 'Search countries')}</div>
        <div class="fl"><span class="fl-l" id="g-type-l">Types</span>${msHtml('g-type', 'types', '')}</div>
        <div class="fl"><label for="g-grade">Evidence</label><select class="field" id="g-grade"><option value="">Any evidence</option><option value="A">Explicit only</option><option value="AB">Explicit or named</option></select></div>
        <div class="fl"><label for="g-sort">Sort by</label><select class="field" id="g-sort"><option value="strength">Strongest evidence</option><option value="count">Most statements</option><option value="az">A to Z</option></select></div>
      </div>
      <div class="count-line" id="g-count"></div>
      <ul class="dir" id="g-dir"></ul>
      <div class="more" id="g-more"></div>
    </div></section></div>`;
  const q = $('#g-q'), sg = $('#g-grade'), ss = $('#g-sort');
  sg.value = ST.grade; ss.value = ST.sort;
  // The two multi-select menus: built once, counts and ticks updated on every change.
  const menus = {
    countries: {el: $('#g-country'), items: countries.map(c => ({v: c.slug, name: c.name})), all: 'All countries', many: n => `${n} countries`},
    types: {el: $('#g-type'), items: types.map(t => ({v: t, name: label(TYPES_PL, t)})), all: 'All types', many: n => `${n} types`}};
  for (const [k, m] of Object.entries(menus)) {
    const box = $('.ms-opts', m.el);
    box.innerHTML = m.items.map(it => `<label class="ms-opt"><input type="checkbox" value="${esc(it.v)}"><span class="ms-n">${esc(it.name)}</span><span class="ms-c"></span></label>`).join('');
    m.rows = $$('.ms-opt', box);
    box.addEventListener('change', e => {
      const v = e.target.value; ST[k] = e.target.checked ? [...ST[k], v] : ST[k].filter(x => x !== v); changed();
    });
    $('.ms-clear', m.el).onclick = () => { ST[k] = []; changed(); };
    const s = $('.ms-s', m.el);
    if (s) s.addEventListener('input', () => { const t = norm(s.value).trim(); m.rows.forEach((r, i) => { r.hidden = !!t && !norm(m.items[i].name).includes(t); }); });
  }
  const closeMenus = except => $$('.ms[open]').forEach(d => { if (d !== except) d.removeAttribute('open'); });
  $$('.ms').forEach(d => d.addEventListener('toggle', () => { if (d.open) closeMenus(d); }));
  document.addEventListener('click', onDoc);
  function onDoc(e) { if (!e.target.closest('.ms')) closeMenus(); }
  document.addEventListener('keydown', onKey);
  function onKey(e) { if (e.key === 'Escape') { const o = $('.ms[open]'); if (o) { o.removeAttribute('open'); $('summary', o).focus(); } } }
  const prevLeave = leaving;
  leaving = () => { prevLeave(); document.removeEventListener('click', onDoc); document.removeEventListener('keydown', onKey); };
  const row = p => `<li><a class="drow" href="/${esc(p.slug)}/${enc(p.id)}">${glyph(p.grade)}
      <span class="dm"><span class="dn">${esc(p.name)}</span><span class="dr">${esc(p.role.slice(0, 140))}</span>
        <span class="dt"><span class="tag">${esc(label(TYPE, p.type))}</span></span></span>
      <span class="dp" ${p.also ? `title="${esc([p.slug, ...p.also].map(s => S.cname[s] || s).join(', '))}"` : ''}>${flag(p.disp || p.slug)}${esc(S.cname[p.disp || p.slug] || p.slug)}${p.also ? ` +${p.also.length} more` : ''}${!p.also && p.place && p.place !== S.cname[p.slug] ? ' · ' + esc(p.place) : ''}</span>
      <span class="dd"><b>${p.n}</b>statement${p.n === 1 ? '' : 's'}</span></a></li>`;
  // The people the other filters leave, for one menu's counts: `skip` names the filter that menu is itself.
  const toks = () => norm(ST.q).trim().split(/\s+/).filter(Boolean);
  const matching = skip => {
    const t = toks(), cs = skip === 'countries' ? [] : ST.countries, ts = skip === 'types' ? [] : ST.types;
    let pool = cs.length ? S.people.filter(p => cs.includes(p.slug)) : S.uniq;
    if (cs.length > 1) { const seen = new Set(); pool = pool.filter(p => { if (!p.qid) return true; if (seen.has(p.qid)) return false; seen.add(p.qid); return true; }); }
    return pool.filter(p => (!ts.length || ts.includes(p.type)) && (!ST.grade || ST.grade.includes(p.grade)) && t.every(x => p.key.includes(x)));
  };
  const paintMenu = (k, counts) => {
    const m = menus[k];
    m.rows.forEach((r, i) => {
      const v = m.items[i].v, n = counts.get(v) || 0, on = ST[k].includes(v);
      $('input', r).checked = on; $('.ms-c', r).textContent = fmt(n);
      r.classList.toggle('zero', !n && !on);
    });
    const names = ST[k].map(v => m.items.find(it => it.v === v).name);
    $('.ms-v', m.el).textContent = !names.length ? m.all : names.length === 1 ? names[0] : names.length === 2 ? names.join(', ') : m.many(names.length);
    $('.ms-clear', m.el).hidden = !names.length;
  };
  const draw = () => {
    const sorts = {strength: (a, b) => rank[a.grade] - rank[b.grade] || b.n - a.n, count: (a, b) => b.n - a.n || rank[a.grade] - rank[b.grade], az: (a, b) => a.name.localeCompare(b.name)};
    const list = matching('').sort(sorts[ST.sort] || sorts.strength);
    const shown = list.slice(0, ST.limit), active = ST.q || ST.countries.length || ST.types.length || ST.grade;
    // Counts: for countries, everyone in that country who matches the search, types and evidence; for types, the people left by the search, countries and evidence.
    const cc = new Map(), tc = new Map(), ts = ST.types, t = toks();
    S.people.forEach(p => { if ((!ts.length || ts.includes(p.type)) && (!ST.grade || ST.grade.includes(p.grade)) && t.every(x => p.key.includes(x))) cc.set(p.slug, (cc.get(p.slug) || 0) + 1); });
    matching('types').forEach(p => tc.set(p.type, (tc.get(p.type) || 0) + 1));
    paintMenu('countries', cc); paintMenu('types', tc);
    $('#g-count').innerHTML = `<span>Showing <b>${fmt(shown.length)}</b> of <b>${fmt(list.length)}</b>${list.length !== S.uniq.length ? ` (${fmt(S.uniq.length)} in total)` : ''}</span>
      <span style="display:flex;gap:16px">${active ? '<a href="#" id="g-clear">Clear filters</a>' : ''}<span class="grade-key">${glyph('A')} explicit ${glyph('B')} named ${glyph('C')} implied</span></span>`;
    $('#g-dir').innerHTML = shown.map(row).join('') || '<li class="empty">Nobody matches these filters yet. The register is never complete, so that does not mean nobody there supports a wealth tax.</li>';
    $('#g-more').innerHTML = list.length > shown.length ? `<button class="btn ghost" type="button" id="g-more-btn">Show ${Math.min(100, list.length - shown.length)} more</button>` : '';
    const mb = $('#g-more-btn'); if (mb) mb.onclick = () => { ST.limit += 100; draw(); };
    const cl = $('#g-clear'); if (cl) cl.onclick = e => { e.preventDefault(); Object.assign(ST, {q: '', countries: [], types: [], grade: ''}); q.value = sg.value = ''; changed(); };
    const u = new URLSearchParams();
    if (ST.q) u.set('q', ST.q);
    if (ST.countries.length) u.set('country', ST.countries.join(','));
    if (ST.types.length) u.set('type', ST.types.join(','));
    if (ST.grade) u.set('grade', ST.grade);
    if (ST.sort !== 'strength') u.set('sort', ST.sort);
    const onlyType = ST.types.length === 1 && [...u.keys()].length === 1 ? '/' + typeSlug(ST.types[0]) : '';
    const us = u.toString().replace(/%2C/g, ',');
    history.replaceState(null, '', '/directory' + (onlyType || (us ? '?' + us : '')));
  };
  const changed = () => { ST.limit = 100; draw(); };
  q.addEventListener('input', () => { ST.q = q.value; changed(); });
  sg.addEventListener('change', () => { ST.grade = sg.value; changed(); });
  ss.addEventListener('change', () => { ST.sort = ss.value; changed(); });
  draw();
}

// A multi-select menu: a button that opens a list of ticked options, each with its count. Filled in by globalDirectory.
function msHtml(id, what, searchPh) {
  return `<details class="ms" id="${id}"><summary class="field ms-sum" aria-labelledby="${id}-l"><span class="ms-v"></span></summary>
    <div class="ms-panel">${searchPh ? `<input class="field ms-s" type="search" placeholder="${searchPh}" aria-label="${searchPh}" autocomplete="off">` : ''}
      <div class="ms-opts" role="group" aria-labelledby="${id}-l"></div>
      <button type="button" class="ms-clear" hidden>Clear ${what}</button></div></details>`;
}

// ---------- the Wealth Inequality Database ----------
// /wealth-inequality is the explorer, /wealth-inequality/<country> one page per country (all the same layout), with /compare and /method beside them.
// Our own estimate leads where we have one, with the source's figure beside it. Below zero is always drawn below zero, never floored.
const WI_REGIONS = ['All', 'Europe', 'Latin America', 'North America', 'Asia-Pacific', 'Middle East', 'Africa'];
const WI_EVIDENCE = {measured: ['Measured', 'Official figures, or our count of survey or tax records'],
  estimate: ['Survey, adjusted', 'A household survey brought to our standard, with debts it misses added'],
  model: ['Model', 'Built from surveys and national totals where household records are missing or closed']};
const WI_KINDS = {published: 'Published by the statistics office and shown as published, with our adjustments to the bottom where we have them.',
  converted: 'Published for households, families or taxpayers and converted by us to adults, with our adjustments to the bottom and, where the source misses it, the top.',
  tabulated: 'Our count of the country’s survey or tax records.', estimate: 'Our estimate from a household survey, brought to our standard.',
  model: 'Our model: the household records needed are missing or closed, so households are built from surveys and national totals.'};
// A model of the bottom alone builds no households: it borrows a shape, or works from a survey's published limits.
const WI_BOTTOM_MODEL = 'Our model: we have no net wealth by tenth for this country that we can use, so the two poorest tenths are worked out from other evidence.';
const WI_METRICS = {
  poorest: {label: 'Poorest tenth', what: 'Share of all net wealth held by the poorest tenth of households, or of adults where we count per adult. Below zero means they owe more than they own.', get: c => c.poorest, wid: c => c.wid_poorest, dir: 1},
  half: {label: 'Poorest half', what: 'Share of all net wealth held by the poorest half of households.', get: c => c.bottom_half, wid: null, dir: 1},
  top: {label: 'Richest tenth', what: 'Share of all net wealth held by the richest tenth of households.', get: c => c.top10, wid: c => c.wid_top10, dir: -1},
};
const WI_PARTS = [['homes', 'Home', 'var(--wx-home)'], ['savings', 'Savings', 'var(--wx-savings)'], ['vehicles', 'Vehicles', 'var(--wx-vehicles)'], ['other', 'Other property and assets', 'var(--wx-other)']];
const wiEvidence = c => c.kind === 'estimate' ? 'estimate' : c.kind === 'model' ? 'model' : 'measured';
const wiDot = c => `<i class="wx-ev ${wiEvidence(c)}" title="${WI_EVIDENCE[wiEvidence(c)][0]}"></i>`;
const wiLegend = () => Object.entries(WI_EVIDENCE).map(([k, [name, text]]) => `<span title="${esc(text)}"><i class="wx-ev ${k}"></i>${name}</span>`).join('');
// a country with no level of wealth to build on has percentages of an average household's wealth, never money
const WI_SHARES = '% of average';
const wiOfAverage = v => (v < 0 ? '−' : '') + Math.abs(v).toFixed(1) + '% of the average';
const wiCurrency = (v, cur, opts) => v == null ? '–' : cur === WI_SHARES ? wiOfAverage(v) : (v < 0 ? '−' : '') + new Intl.NumberFormat('en-GB', {style: 'currency', currency: cur, ...opts}).format(Math.abs(v));
const wiShort = (v, cur) => wiCurrency(v, cur, {notation: 'compact', maximumSignificantDigits: 3});
const wiFull = (v, cur) => wiCurrency(v, cur, {maximumFractionDigits: 0});
const wiPct = (v, plus) => v == null ? '–' : (v < 0 ? '−' : plus && v > 0 ? '+' : '') + Math.abs(v).toFixed(v && Math.abs(v) < 0.1 ? 2 : 1) + '%';
const wiLow = c => c.poorest_mean ?? c.fifth_mean;
const wiOne = c => c.unit === 'adults' ? 'an adult' : 'a household';  // most sources count households; some are worked out per adult
const wiTipText = c => `${c.name} ${c.year}|${WI_EVIDENCE[wiEvidence(c)][0]}|Poorest tenth: ${c.poorest == null ? 'no comparable share yet' : wiPct(c.poorest)}` +
  `${c.poorest_mean == null || c.currency === WI_SHARES ? '' : ` (${wiShort(c.poorest_mean, c.currency)} ${wiOne(c)})`}${c.top10 == null ? '' : `|Richest tenth: ${wiPct(c.top10)}`}`;

// one floating label for every chart and row on these pages: data-tip="heading|line|line"
function wiTooltips() {
  const tip = document.createElement('div');
  tip.className = 'wx-tip'; tip.hidden = true; tip.setAttribute('role', 'tooltip');
  document.body.appendChild(tip);
  const move = e => {
    const target = e.target.closest?.('[data-tip]');
    if (!target) { tip.hidden = true; return; }
    const [head, ...rest] = target.dataset.tip.split('|');
    tip.innerHTML = `<b>${esc(head)}</b>${rest.filter(Boolean).map(esc).join('<br>')}`;
    tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - w - 8)) + 'px';
    tip.style.top = (e.clientY + h + 24 > innerHeight ? e.clientY - h - 12 : e.clientY + 16) + 'px';
  };
  document.addEventListener('mousemove', move);
  return () => { document.removeEventListener('mousemove', move); tip.remove(); };
}
// charts are drawn to the width they get, so they are drawn again when it changes
function wiRedrawOnResize(draw) {
  let width = innerWidth, timer;
  const resize = () => { clearTimeout(timer); timer = setTimeout(() => { if (innerWidth !== width) { width = innerWidth; draw(); } }, 150); };
  addEventListener('resize', resize);
  return () => { clearTimeout(timer); removeEventListener('resize', resize); };
}

async function inequalityRoute(page, params) {
  if (!page && location.hash.startsWith('#wi-')) { go('/wealth-inequality/method' + (location.hash === '#wi-europe' ? '#wi-notes' : location.hash), {replace: true}); return; }
  if (!page && params.get('c')) { go('/wealth-inequality/' + encodeURIComponent(params.get('c')), {replace: true}); return; }  // the address country views used to have
  // set up what must be undone on leaving before anything loads, and draw nothing once the reader has moved on
  let gone = false, redraw = () => {};
  const off = wiTooltips(), stop = wiRedrawOnResize(() => redraw());
  leaving = () => { gone = true; off(); stop(); };
  const here = {gone: () => gone, onResize: draw => { redraw = draw; }};
  const index = await getJSON('/data/inequality-index.json');
  if (gone) return;
  if (!page) return wiExplorer(index, params);
  if (page === 'compare') return wiCompare(index, params, here);
  if (page === 'method') return wiMethod(index, here);
  if (!index.some(c => c.slug === page)) return notFound();
  const country = await getJSON(`/data/inequality-country-${page}.json`);
  if (!gone) wiCountry(index, country, here);
}

const wiStat = (kicker, value, note, red) => `<div class="wx-stat"><span class="kicker">${kicker}</span><b class="${red ? 'neg' : ''}">${value}</b><p>${note}</p></div>`;
const wiChips = (name, options, value) => `<span class="wx-seg" role="group">${options.map(([k, l]) => `<button type="button" class="chip${k === value ? ' on' : ''}" data-set="${name}" data-v="${esc(k)}" aria-pressed="${k === value}">${l}</button>`).join('')}</span>`;

// ---------- the explorer ----------
function wiExplorer(index, params) {
  setTitle('Wealth Inequality Database');
  const pick = (key, allowed, fallback) => allowed.includes(params.get(key)) ? params.get(key) : fallback;
  const s = {measure: pick('measure', Object.keys(WI_METRICS), 'poorest'), view: pick('view', ['rank', 'map', 'table'], 'rank'),
    region: pick('region', WI_REGIONS, 'All'), wid: params.get('wid') === '1', sort: ['poorest', 1]};
  const red = index.filter(c => wiLow(c) < 0);
  main.innerHTML = `<div class="wrap fade wx">
    <div class="page-head"><div class="kicker">Preliminary</div><h1>Wealth Inequality <em>Database</em></h1>
      <p class="lede">What households own after what they owe, country by country, with every figure traceable to its source.</p></div>
    <div class="wx-stats">
      ${wiStat('The poorest are in the red in', `${red.length} of ${index.length}`, 'countries: the bottom tenth or fifth owes more than it owns.', true)}
      ${wiStat('Of those, the World Inequality Database shows', String(red.filter(c => c.wid_poorest != null && c.wid_poorest >= 0).length), 'at zero or above at the bottom.')}
      ${wiStat('Every tenth, poorest to richest', String(index.filter(c => c.coverage === 'tenths').length), 'countries so far. For the rest the bottom is estimated.')}
    </div>
    <div class="wx-controls" id="wx-controls"></div>
    <div id="wx-view"></div>
    <p class="wx-more"><a href="/wealth-inequality/compare">Compare countries</a><a href="/wealth-inequality/method">How we measure, and where we differ from WID</a>
      <a href="/data/wealth-inequality-tenths.csv" download>Every figure by tenth (CSV)</a><a href="/feedback">Report a mistake</a></p></div>`;
  const inRegion = c => s.region === 'All' || c.region === s.region;
  const draw = () => {
    const m = WI_METRICS[s.measure];
    $('#wx-controls').innerHTML = `${wiChips('measure', Object.entries(WI_METRICS).map(([k, v]) => [k, v.label]), s.measure)}
      ${wiChips('view', [['rank', 'Ranking'], ['map', 'Map'], ['table', 'Table']], s.view)}
      <label>Region <select data-set="region">${WI_REGIONS.map(r => `<option${r === s.region ? ' selected' : ''}>${r}</option>`).join('')}</select></label>
      ${s.view === 'rank' && m.wid ? `<label><input type="checkbox" data-set="wid"${s.wid ? ' checked' : ''}> Show WID’s figure</label>` : ''}`;
    $('#wx-view').innerHTML = `<h2>${m.label}</h2><p class="fine">${m.what}</p>
      <div class="wx-legend">${wiLegend()}${s.view === 'rank' && s.measure === 'poorest' ? '<span><i class="wx-rangekey"></i>Range</span>' : ''}${s.view === 'rank' && s.wid && m.wid ? '<span><i class="wx-widkey"></i>WID</span>' : ''}</div>
      ${s.view === 'rank' ? wiRanking(index.filter(inRegion), s) : s.view === 'map' ? wiRamp(s.measure) + wiTiles(index, s.measure, null, inRegion) : wiTable(index.filter(inRegion), s)}
      ${s.view === 'rank' && s.measure === 'poorest' ? '<p class="fine">Sources do not all count the same things, so compare with care. Denmark is counted adult by adult, the others by household or family. Sweden’s figures are from 2007, the last year its wealth was measured.</p>' : ''}`;
  };
  const address = () => {
    const q = new URLSearchParams();
    if (s.measure !== 'poorest') q.set('measure', s.measure);
    if (s.view !== 'rank') q.set('view', s.view);
    if (s.region !== 'All') q.set('region', s.region);
    if (s.wid) q.set('wid', '1');
    history.replaceState(null, '', '/wealth-inequality' + (q.toString() ? '?' + q : ''));
  };
  const box = $('.wx');
  box.addEventListener('click', e => {
    const set = e.target.closest('button[data-set]');
    if (set) { s[set.dataset.set] = set.dataset.v; address(); draw(); return; }
    const sort = e.target.closest('th[data-sort]');
    if (sort) { s.sort = [sort.dataset.sort, s.sort[0] === sort.dataset.sort ? -s.sort[1] : 1]; draw(); return; }
    const row = e.target.closest('tr[data-go]');
    if (row && !e.target.closest('a')) go('/wealth-inequality/' + row.dataset.go);
  });
  box.addEventListener('change', e => {
    const key = e.target.dataset.set;
    if (key) { s[key] = e.target.type === 'checkbox' ? e.target.checked : e.target.value; address(); draw(); }
  });
  draw();
}

function wiRanking(countries, s) {
  const m = WI_METRICS[s.measure], showWid = s.wid && m.wid;
  const list = countries.filter(c => m.get(c) != null).sort((a, b) => (m.get(a) - m.get(b)) * m.dir);
  const missing = countries.filter(c => m.get(c) == null);
  const without = missing.length ? `<details class="wx-fold"><summary>${missing.length} more ${missing.length === 1 ? 'country' : 'countries'} without a comparable figure yet</summary><p>${missing.map(c => `<a href="/wealth-inequality/${c.slug}">${esc(c.name)}</a>`).join(', ')}</p></details>` : '';
  if (!list.length) return `<p class="fine">No country in this region has this figure yet.</p>${without}`;
  const values = list.map(m.get).concat(showWid ? list.map(m.wid).filter(v => v != null) : []);
  let lo = Math.min(0, ...values), hi = Math.max(0, ...values);
  const pad = (hi - lo) * .12 || 1;
  if (lo < 0) lo -= pad;
  hi += s.measure === 'top' ? 2 : Math.max(pad * .5, (hi - lo) * .06);
  const x = v => (v - lo) / (hi - lo) * 100, zero = x(0);
  const step = (hi - lo) > 40 ? 20 : (hi - lo) > 12 ? 5 : (hi - lo) > 4 ? 1 : .5;
  const ticks = [];
  for (let t = Math.ceil(lo / step) * step; t <= hi; t += step) ticks.push(Math.abs(t) < 1e-9 ? 0 : t);
  const row = c => {
    const v = m.get(c), w = showWid ? m.wid(c) : null, r = s.measure === 'poorest' ? c.poorest_range : null;
    let whisk = '';
    if (r) {
      const low = Math.min(...r), high = Math.max(...r), a = Math.max(lo, low), b = Math.min(hi, high);
      if (b - a > (hi - lo) * .006) whisk = `<i class="wx-whisk${low < lo ? ' cut-l' : ''}${high > hi ? ' cut-r' : ''}" style="left:${x(a)}%;width:${x(b) - x(a)}%"></i>`;
    }
    const tip = wiTipText(c) + (r ? `|Range ${wiPct(Math.min(...r))} to ${wiPct(Math.max(...r), true)}` : '') + (w != null ? `|WID: ${wiPct(w)}` : '');
    return `<a class="wx-row" href="/wealth-inequality/${c.slug}" data-tip="${esc(tip)}">
      <span class="wx-name">${wiDot(c)}<span>${esc(c.name)} <small>${c.year}</small></span></span>
      <span class="wx-track" aria-hidden="true"><i class="wx-zero" style="left:${zero}%"></i><i class="wx-bar ${v < 0 ? 'neg' : 'pos'}" style="left:${v < 0 ? x(v) : zero}%;width:${Math.abs(x(v) - zero)}%"></i>${whisk}${w != null ? `<i class="wx-wid" style="left:${x(w)}%"></i>` : ''}</span>
      <span class="wx-val${v < 0 ? ' neg' : ''}">${wiPct(v)}</span></a>`;
  };
  return `<div class="wx-axis" aria-hidden="true"><span></span><span>${ticks.map(t => `<span style="left:${x(t)}%">${t}%</span>`).join('')}</span><span></span></div>
    <div class="wx-rank">${list.map(row).join('')}</div>${without}`;
}

function wiTiles(index, measure, selected, inRegion = () => true) {
  const m = WI_METRICS[measure];
  const style = c => {
    const v = m.get(c);
    if (v == null) return '';
    const top = measure === 'top';
    const strength = top ? Math.max(0, Math.min(1, (v - 30) / 45)) : Math.min(1, Math.abs(v) / (measure === 'poorest' ? 3.5 : 10));
    const hue = top ? 'var(--wx-other)' : v < 0 ? 'var(--signal)' : 'var(--ink-3)';
    return `background:color-mix(in srgb, ${hue} ${Math.round(12 + strength * 83)}%, var(--paper-2));${strength > .55 ? 'color:var(--on-signal);' : ''}`;
  };
  return `<div class="wx-tiles">${index.map(c => {
    const v = m.get(c);
    return `<a class="wx-tile${v == null ? ' none' : ''}${selected === c.slug ? ' on' : ''}${inRegion(c) ? '' : ' off'}" href="/wealth-inequality/${c.slug}" style="grid-column:${c.col + 1};grid-row:${c.row + 1};${style(c)}" data-tip="${esc(wiTipText(c))}" aria-label="${esc(c.name)}: ${v == null ? 'no comparable figure' : wiPct(v)}">
      <b>${c.iso}</b><span>${v == null ? '–' : v.toFixed(1)}</span></a>`;
  }).join('')}</div>`;
}
const wiRamp = measure => {
  const hue = measure === 'top' ? 'var(--wx-other)' : 'var(--signal)';
  return `<div class="wx-legend"><span><span class="wx-ramp">${[15, 35, 55, 75, 95].map(p => `<i style="background:color-mix(in srgb, ${hue} ${p}%, var(--paper-2))"></i>`).join('')}</span>${measure === 'top' ? '30% to 75% of all wealth' : 'Near zero to further below zero'}</span>${measure !== 'top' ? '<span><i class="wx-sw" style="background:var(--ink-3)"></i>Above zero</span>' : ''}<span><i class="wx-sw wx-dash"></i>No comparable figure yet</span></div>`;
};

function wiTable(countries, s) {
  const cols = [['name', 'Country', c => c.name, c => `${wiDot(c)} <a href="/wealth-inequality/${c.slug}">${esc(c.name)}</a>`], ['year', 'Year', c => c.year, c => c.year],
    ['ev', 'How we know', c => wiEvidence(c), c => WI_EVIDENCE[wiEvidence(c)][0]],
    ['poorest', 'Poorest tenth', c => c.poorest, c => `<span class="${c.poorest < 0 ? 'neg' : ''}">${wiPct(c.poorest)}</span>`],
    ['mean', 'Per household', c => c.poorest_mean, c => wiShort(c.poorest_mean, c.currency)],
    ['half', 'Poorest half', c => c.bottom_half, c => wiPct(c.bottom_half)], ['top', 'Richest tenth', c => c.top10, c => wiPct(c.top10)],
    ['wid', 'WID poorest tenth', c => c.wid_poorest, c => wiPct(c.wid_poorest)]];
  const [key, dir] = s.sort, col = cols.find(c => c[0] === key);
  const list = countries.slice().sort((a, b) => {
    const x = col[2](a), y = col[2](b);
    if (x == null || y == null) return (x == null) - (y == null);
    return (typeof x === 'string' ? x.localeCompare(y) : x - y) * dir;
  });
  return `<div class="calc-tw wx-tw"><table class="calc-t wx-t"><thead><tr>${cols.map(c => `<th scope="col" data-sort="${c[0]}" aria-sort="${c[0] === key ? (dir > 0 ? 'ascending' : 'descending') : 'none'}">${c[1]}${c[0] === key ? (dir > 0 ? ' ↑' : ' ↓') : ''}</th>`).join('')}</tr></thead>
    <tbody>${list.map(c => `<tr data-go="${c.slug}">${cols.map(k => `<td>${k[3](c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}

// ---------- charts ----------
function wiTicks(lo, hi, count) {
  const rough = (hi - lo || 1) / count, pow = 10 ** Math.floor(Math.log10(rough)), step = [1, 2, 2.5, 5, 10].find(n => n * pow >= rough) * pow;
  const ticks = [];
  for (let t = Math.ceil(lo / step) * step; t <= hi + step / 1e6; t += step) ticks.push(Math.abs(t) < step / 1e6 ? 0 : t);
  return {ticks, step};
}
const wiGrid = (ticks, y, fmt, left, width) => ticks.map(t => `<line class="${t === 0 ? 'base' : 'grid'}" x1="${left}" x2="${width}" y1="${y(t)}" y2="${y(t)}"></line><text x="${left - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t)}</text>`).join('');

// one column per tenth, above and below zero; a faint band behind a column is its range
function wiColumns(el, {labels, values, ranges, fmt, tips, height = 280, domain, label}) {
  const W = Math.max(el.clientWidth, 260), H = height, left = 66, right = 8, top = 22, bottom = 26;
  const inRange = (ranges || []).filter(Boolean).flat();
  let lo = domain ? domain[0] : Math.min(0, ...values), hi = domain ? domain[1] : Math.max(0, ...values);
  if (!domain && inRange.length) {  // show the ranges, without letting a very wide one flatten the chart
    const span = hi - lo || 1;
    lo = Math.min(lo, Math.max(Math.min(...inRange), lo - span * .8));
    hi = Math.max(hi, Math.min(Math.max(...inRange), hi + span * .2));
  }
  const span = hi - lo || 1;
  lo -= lo < 0 ? span * .08 : 0; hi += span * .08;
  const y = v => top + (hi - v) / (hi - lo) * (H - top - bottom);
  const slot = (W - left - right) / values.length, width = Math.max(Math.min(46, slot - 6), 4);
  const bar = (v, x) => {
    const a = y(0), b = y(v), h = Math.max(Math.abs(b - a), 1), r = Math.min(4, h, width / 2);
    return v >= 0 ? `M${x},${a}V${a - h + r}q0,-${r} ${r},-${r}h${width - 2 * r}q${r},0 ${r},${r}V${a}Z`
      : `M${x},${a}V${a + h - r}q0,${r} ${r},${r}h${width - 2 * r}q${r},0 ${r},-${r}V${a}Z`;
  };
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(label)}">${wiGrid(wiTicks(lo, hi, 4).ticks, y, fmt, left, W - right)}
    ${values.map((v, i) => {
      const x = left + slot * i + (slot - width) / 2, mid = x + width / 2, r = ranges && ranges[i];
      let band = '';
      if (r) {
        const a = y(Math.min(hi, Math.max(...r))), b = y(Math.max(lo, Math.min(...r))), w = Math.min(width, 18);
        if (b - a > 6) band = `<rect x="${mid - w / 2}" y="${a}" width="${w}" height="${b - a}" rx="6" fill="var(--ink)" opacity=".13"></rect>`;
      }
      const text = slot > 58 ? `<text class="val" x="${mid}" y="${v >= 0 ? y(v) - 6 : y(v) + 15}" text-anchor="middle">${fmt(v)}</text>` : '';
      return `<g data-tip="${esc(tips[i])}"><rect x="${left + slot * i}" y="${top}" width="${slot}" height="${H - top - bottom}" fill="transparent"></rect>
        ${band}<path d="${bar(v, x)}" fill="${v < 0 ? 'var(--signal)' : 'var(--ink-3)'}"></path>${text}<text x="${mid}" y="${H - 8}" text-anchor="middle">${labels[i]}</text></g>`;
    }).join('')}</svg>`;
}

// what each tenth owns (above zero) and owes (below), with what is left marked
function wiStacked(el, c, count) {
  const rows = c.parts.slice(0, count), W = Math.max(el.clientWidth, 260), H = 320, left = 66, right = 8, top = 12, bottom = 26;
  let hi = Math.max(...rows.map(r => WI_PARTS.reduce((t, [k]) => t + r[k], 0))), lo = -Math.max(...rows.map(r => r.debts), 0);
  const pad = (hi - lo) * .05; hi += pad; lo -= pad;
  const y = v => top + (hi - v) / (hi - lo) * (H - top - bottom);
  const slot = (W - left - right) / rows.length, width = Math.max(Math.min(56, slot - 8), 6);
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="What each tenth owns and owes">${wiGrid(wiTicks(lo, hi, 5).ticks, y, t => wiShort(t, c.currency), left, W - right)}
    ${rows.map((r, i) => {
      const x = left + slot * i + (slot - width) / 2, mid = x + width / 2, net = c.means[i];
      let at = 0;
      const stack = WI_PARTS.map(([k, , colour]) => { const a = y(at), b = y(at += r[k]); return a - b > 2 ? `<rect x="${x}" y="${b + 1}" width="${width}" height="${a - b - 2}" fill="${colour}"></rect>` : ''; }).join('');
      const tip = `Tenth ${i + 1}|${WI_PARTS.map(([k, l]) => `${l}: ${wiShort(r[k], c.currency)}`).join('|')}|Debts: ${wiShort(-r.debts, c.currency)}|Net wealth: ${wiShort(net, c.currency)}`;
      return `<g data-tip="${esc(tip)}"><rect x="${left + slot * i}" y="${top}" width="${slot}" height="${H - top - bottom}" fill="transparent"></rect>${stack}
        <rect x="${x}" y="${y(0) + 1}" width="${width}" height="${Math.max(y(-r.debts) - y(0) - 1, 0)}" fill="var(--signal)"></rect>
        <path d="M${mid},${y(net) - 7}l7,7l-7,7l-7,-7Z" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"></path>
        <text x="${mid}" y="${H - 8}" text-anchor="middle">${i + 1}</text></g>`;
    }).join('')}</svg>`;
}

function wiLine(el, points, colour, label) {
  const W = Math.max(el.clientWidth, 240), H = 170, left = 52, right = 50, top = 12, bottom = 22;
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
  let lo = Math.min(...ys), hi = Math.max(...ys);
  const {step} = wiTicks(lo, hi === lo ? lo + 1 : hi, 2.5);
  lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
  if (hi <= lo) hi = lo + step;
  const x = v => left + (v - xs[0]) / (xs[xs.length - 1] - xs[0]) * (W - left - right), y = v => top + (hi - v) / (hi - lo || 1) * (H - top - bottom);
  const last = points[points.length - 1];
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(label)}">${wiGrid(wiTicks(lo, hi, 2.5).ticks, y, v => wiPct(v), left, W - right)}
    <polyline points="${points.map(p => `${x(p[0])},${y(p[1])}`).join(' ')}" fill="none" stroke="${colour}" stroke-width="2"></polyline>
    ${points.map(p => `<circle cx="${x(p[0])}" cy="${y(p[1])}" r="8" fill="transparent" data-tip="${esc(`${p[0]}|${wiPct(p[1])}`)}"></circle>`).join('')}
    <circle cx="${x(last[0])}" cy="${y(last[1])}" r="4" fill="${colour}" stroke="var(--card)" stroke-width="2"></circle>
    <text class="val" x="${x(last[0]) + 7}" y="${y(last[1]) + 4}">${wiPct(last[1])}</text>
    <text x="${x(xs[0])}" y="${H - 6}">${xs[0]}</text><text x="${x(last[0])}" y="${H - 6}" text-anchor="end">${last[0]}</text></svg>`;
}

// ---------- one country ----------
const wiStart = c => c.kind === 'converted' ? 'Converted to adults' : 'Source figure';  // where the steps start
const wiSteps = c => c.coverage === 'tenths' && c.steps.length ? [{label: wiStart(c), central: c.start}, ...c.steps] : c.steps;
function wiHow(c) {
  if (!c.steps.length) return '';
  const cur = c.currency;
  if (c.how_kind === 'range') {
    const items = c.steps.filter(h => Math.abs(h.deeper) + Math.abs(h.shallower) > 0)
      .sort((a, b) => (Math.abs(b.deeper) + Math.abs(b.shallower)) - (Math.abs(a.deeper) + Math.abs(a.shallower)));
    const max = Math.max(...items.flatMap(h => [Math.abs(h.deeper), Math.abs(h.shallower)]), 1);
    return `<h2>What could move the poorest tenth</h2><p>Each choice tried on its own, around our central figure of ${wiShort(c.poorest_mean, cur)}. Longer bars matter more.</p>
      <div class="wx-legend"><span><i class="wx-sw" style="background:var(--signal)"></i>Could be deeper</span><span><i class="wx-sw" style="background:var(--ink-3)"></i>Could be shallower</span></div>
      <div class="wx-box"><div class="wx-steps">${items.map(h => `<span>${esc(h.label)}</span>
        <span class="wx-track" data-tip="${esc(`${h.label}|${h.note}`)}"><i class="wx-zero" style="left:50%"></i>
          <i class="wx-bar neg" style="left:${50 - Math.abs(h.deeper) / max * 50}%;width:${Math.abs(h.deeper) / max * 50}%"></i><i class="wx-bar pos" style="left:50%;width:${Math.abs(h.shallower) / max * 50}%"></i></span>
        <span class="wx-num">${h.deeper ? wiShort(h.deeper, cur) : '0'} · ${h.shallower ? '+' + wiShort(Math.abs(h.shallower), cur) : '0'}</span>`).join('')}</div></div>`;
  }
  let at = 0;
  const steps = wiSteps(c).map((h, i) => { const from = i ? at : 0; at = from + h.central; return {label: h.label, note: h.note, from, to: at, v: h.central, first: !i}; });
  steps.push({label: 'Our estimate', from: 0, to: at, v: at, total: true});
  const lo = Math.min(0, ...steps.flatMap(s => [s.from, s.to])), hi = Math.max(0, ...steps.flatMap(s => [s.from, s.to])), x = v => (v - lo) / (hi - lo || 1) * 100;
  return `<h2>How the poorest tenth’s figure is built</h2><p>Each step from ${c.kind === 'converted' ? `the source’s ${c.source_unit || 'households'}, converted to adults,` : 'the source’s own figure'} to ours, per ${c.unit === 'adults' ? 'adult' : 'household'}.</p>
    <div class="wx-box"><div class="wx-steps">${steps.map(s => `<span>${s.total ? `<b>${esc(s.label)}</b>` : esc(s.label)}</span>
      <span class="wx-track"${s.note ? ` data-tip="${esc(`${s.label}|${s.note}`)}"` : ''}><i class="wx-zero" style="left:${x(0)}%"></i><i class="wx-bar ${s.to < s.from ? 'neg' : 'pos'}" style="left:${x(Math.min(s.from, s.to))}%;width:${Math.max(Math.abs(x(s.to) - x(s.from)), .5)}%"></i></span>
      <span class="wx-num">${s.total || s.first ? wiShort(s.v, cur) : (s.v > 0 ? '+' : '') + wiShort(s.v, cur)}</span>`).join('')}</div></div>`;
}
// every step with its range, basis and source, for a reader who wants to check the figure
function wiStepTable(c) {
  const cur = c.currency;
  if (c.coverage === 'bottom') {
    const cell = e => `<td><b>${wiFull(e[1], cur)}</b><span class="fine">${wiFull(e[0], cur)} to ${wiFull(e[2], cur)}</span></td>`;
    const rows = c.groups[0].steps.map((st, i) => `<tr><th scope="row">${esc(st[0])}</th>${c.groups.map(g => {
      const [, , v, high] = g.steps[i];
      return `<td>${i && v > 0 ? '+' : ''}${wiFull(v, cur)}${i && !v && high ? `<span class="fine">shallow end ${high > 0 ? '+' : ''}${wiFull(high, cur)}</span>` : ''}${!i && g.modelled ? '<span class="fine">modelled</span>' : ''}</td>`; }).join('')}</tr>`).join('');
    return `<details class="wx-fold"><summary>Every step, group by group</summary><div class="calc-tw"><table class="calc-t wx-t"><thead><tr><th scope="col">Step</th>${c.groups.map(g => `<th scope="col">${esc(g.label)}</th>`).join('')}</tr></thead>
      <tbody>${rows}<tr><th scope="row">Our estimate, with its range</th>${c.groups.map(g => cell(g.estimate)).join('')}</tr></tbody></table></div></details>`;
  }
  if (!c.steps.length) return '';
  const bn = v => { const tn = Math.abs(v) >= 1e12;  // won totals run to trillions
    return (v < 0 ? '−' : '') + new Intl.NumberFormat('en-GB', {style: 'currency', currency: cur, minimumFractionDigits: 2, maximumFractionDigits: 2}).format(Math.abs(v) / (tn ? 1e12 : 1e9)) + (tn ? 'tn' : 'bn'); };
  const start = c.start_total_m * 1e6, sum = [0, 1, 2].map(k => c.steps.reduce((t, s) => t + s.bn[k] * 1e9, start));
  return `<details class="wx-fold"><summary>Every step, with its source</summary><p class="fine">Totals for the whole tenth.</p><div class="calc-tw"><table class="calc-t wx-t"><thead><tr><th scope="col">Step</th><th scope="col">Shallowest</th><th scope="col">Central</th><th scope="col">Deepest</th><th scope="col">Basis</th></tr></thead><tbody>
    <tr><th scope="row">${wiStart(c)}</th>${[0, 1, 2].map(() => `<td>${bn(start)}</td>`).join('')}<td>${esc(c.source)}</td></tr>
    ${c.steps.map(it => `<tr><th scope="row">${esc(it.label)}</th>${it.bn.map(v => `<td>${v > 0 ? '+' : ''}${bn(v * 1e9)}</td>`).join('')}<td class="wx-note">${it.basis === 'assumption' ? '<b>Assumption.</b> ' : ''}${esc(it.note)}${it.url ? it.url.split('|').map((u, k) => ` <a href="${esc(u)}" rel="noopener">Source ${k + 1}</a>`).join('') : ''}</td></tr>`).join('')}
    <tr><th scope="row">Our estimate</th>${sum.map(v => `<td><b>${bn(v)}</b></td>`).join('')}<td></td></tr></tbody></table></div></details>`;
}

function wiCountry(index, c, here) {
  setTitle(`${c.name}: wealth inequality`);
  const cur = c.currency, money = v => wiShort(v, cur), first = c.ranges && c.ranges[0];
  const tiles = [
    c.poorest_mean != null ? wiStat(`Poorest tenth, ${wiOne(c)}`, money(c.poorest_mean), first ? `Range ${money(Math.min(...first))} to ${money(Math.max(...first))}`
      : c.poorest_range_money ? `Range ${money(Math.min(...c.poorest_range_money))} to ${money(Math.max(...c.poorest_range_money))}` : c.removed ? `Without ${esc(c.removed)}` : c.kind === 'converted' ? 'Converted to adults by us' : 'As the source counts it', c.poorest_mean < 0)
      : wiStat('Poorest fifth, a household', money(c.fifth_mean), 'No figure by tenth is published.', c.fifth_mean < 0),
    c.poorest != null ? wiStat('Its share of all wealth', wiPct(c.poorest), c.poorest < 0 ? 'Below zero: it owes more than it owns.' : 'Of all net wealth.', c.poorest < 0) : '',
    c.top10 != null ? wiStat('Richest tenth’s share', wiPct(c.top10), c.bottom_half != null ? `The poorest half holds ${wiPct(c.bottom_half)}.` : '') : '',
    c.survey_fifth != null && c.coverage === 'bottom' ? wiStat(`Poorest fifth in the ${esc(c.source_word)}`, money(c.survey_fifth), 'Before our changes.', c.survey_fifth < 0) : '',
    c.wid_poorest != null ? wiStat('WID’s poorest tenth', wiPct(c.wid_poorest), 'World Inequality Database, 2025.', c.wid_poorest < 0) : ''].join('');
  const used = c.sources.filter(r => r.status === 'used'), other = c.sources.filter(r => r.status !== 'used');
  const sourceRows = rows => rows.map(r => `<tr><th scope="row">${r.url.startsWith('http') ? `<a href="${esc(r.url)}" rel="noopener">${esc(r.title)}</a>` : esc(r.title)}<span class="fine">${esc(r.publisher)}${r.years ? `, ${esc(r.years)}` : ''}</span></th><td class="wx-note">${esc(r.used_for)}</td></tr>`).join('');
  main.innerHTML = `<div class="wrap fade wx wx-country">
    <p class="wx-crumbs"><a href="/wealth-inequality">Wealth Inequality Database</a> › ${esc(c.region)} › ${esc(c.name)}</p>
    <div class="page-head wx-head"><h1>${esc(c.name)}</h1>
      <label>Go to <select id="wx-jump">${index.map(x => `<option value="${x.slug}"${x.slug === c.slug ? ' selected' : ''}>${esc(x.name)}</option>`).join('')}</select></label></div>
    <p class="lede">${wiDot(c)} <b>${WI_EVIDENCE[wiEvidence(c)][0]}.</b> ${c.kind_note ? esc(c.kind_note) : c.kind === 'model' && c.coverage === 'bottom' ? WI_BOTTOM_MODEL : WI_KINDS[c.kind]} Figures for ${c.year}, after debts.</p>
    <p class="fine wx-about">${esc(c.about)}.${c.coverage === 'tenths' ? ` ${esc(c.unit[0].toUpperCase() + c.unit.slice(1))}, ranked by net wealth.${c.unit === 'adults' ? ` ${esc(c.split_note || 'Each adult holds an equal share of their household’s wealth and debts.')}` : ''}` : ''}${c.latest > c.year ? ` Shown for ${c.year}, the year our estimate covers; ${c.latest} is published.` : ''}${c.removed ? ` These figures leave out ${esc(c.removed)}, as our standard does. ${esc(c.ranking || 'The tenths keep the source’s ranking.')}` : ''}${c.note ? ` ${esc(c.note)}.` : ''}${c.average_basis ? ` The share of all wealth is set against an average household’s ${wiFull(c.average, cur)}: ${esc(c.average_basis)}.` : ''}</p>
    <div class="wx-stats">${tiles}</div>
    ${c.means ? `<section class="wx-block"><h2>Net wealth, tenth by tenth</h2><p>Average per ${c.unit === 'adults' ? 'adult' : 'household'}. A faint band behind a column is its range, where we have one.</p>
      <div class="wx-two"><div class="wx-box"><span class="kicker">The poorest half, on its own scale</span><div id="wx-bottom"></div></div>
      <div class="wx-box"><span class="kicker">All ten tenths</span><div id="wx-all"></div></div></div></section>`
      : `<section class="wx-block"><h2>Tenth by tenth</h2><p>Only the bottom is estimated for ${esc(c.name)} so far.</p></section>`}
    ${c.parts ? `<section class="wx-block"><h2>What each tenth owns and owes</h2><p>Assets above the line, debts below. The diamond is what is left.</p>
      <div class="wx-legend">${WI_PARTS.map(([, l, col]) => `<span><i class="wx-sw" style="background:${col}"></i>${l}</span>`).join('')}<span><i class="wx-sw" style="background:var(--signal)"></i>Debts</span><span><i class="wx-widkey"></i>Net wealth</span>
        <span class="wx-seg" role="group"><button type="button" class="chip on" data-parts="5" aria-pressed="true">Poorest five</button><button type="button" class="chip" data-parts="10" aria-pressed="false">All ten</button></span></div>
      <div class="wx-box"><div id="wx-parts"></div></div></section>` : ''}
    ${c.history.length > 1 ? `<section class="wx-block"><h2>Over time</h2><p>${c.kind === 'converted' ? `The source’s ${c.source_unit || 'households'}, converted to adults` : c.kind === 'tabulated' && c.unit === 'adults' ? 'Our count of the records, per adult, before any debt we add to the newest year' : `Figures as the source counts them${c.removed ? ', to our standard' : ''}`}. Each chart has its own scale.</p>
      <div class="wx-two"><div class="wx-box"><span class="kicker">Poorest tenth’s share</span><div id="wx-h1"></div></div><div class="wx-box"><span class="kicker">Richest tenth’s share</span><div id="wx-h2"></div></div></div></section>` : ''}
    ${c.steps.length ? `<section class="wx-block">${wiHow(c)}${wiStepTable(c)}</section>` : ''}
    <section class="wx-block"><h2>Against the World Inequality Database</h2>
      <div class="calc-tw"><table class="calc-t wx-t"><thead><tr><th scope="col">Share of all net wealth</th><th scope="col">Ours, ${c.year}</th>${c.wid_then && +c.wid_then.year !== +c.year ? `<th scope="col">Ours, ${c.wid_then.year}</th>` : ''}<th scope="col">WID, ${c.wid_then ? c.wid_then.year : 2025}</th></tr></thead><tbody>
      ${[['Poorest tenth', 'poorest'], ['Richest tenth', 'top10']].map(([label, k]) => `<tr><th scope="row">${label}</th><td>${wiPct(c[k])}</td>${c.wid_then && +c.wid_then.year !== +c.year ? `<td>${wiPct(c.wid_then[k])}</td>` : ''}<td>${wiPct((c.wid_then || c)['wid_' + k])}</td></tr>`).join('')}</tbody></table></div>
      <p class="fine">${c.wid_note ? esc(c.wid_note) : `WID ranks adults with a couple’s wealth split; our figures are for ${c.source_unit === 'taxpayers' ? 'adults, with a married couple’s wealth split between the two' : c.unit === 'adults' ? 'adults, with a household’s wealth split among all of them' : 'households'}.`}${c.files.differences ? ` <a href="${c.files.differences}" rel="noopener">What we found about the difference</a>.` : ''}</p></section>
    <section class="wx-block"><h2>Method and sources</h2>
      ${c.caveats.length ? `<ul class="wx-caveats">${c.caveats.map(t => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}
      ${Object.keys(c.definitions).length ? `<details class="wx-fold"><summary>What the figures count</summary><div class="calc-tw"><table class="calc-t wx-t"><tbody>${Object.entries(c.definitions).map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td class="wx-note">${esc(v)}</td></tr>`).join('')}</tbody></table></div></details>` : ''}
      <details class="wx-fold"><summary>Sources${used.length ? ` (${used.length} used)` : ''}</summary>
        <p><a href="${esc(c.url)}" rel="noopener">${esc(c.source)}</a>${c.licence ? `. ${esc(c.licence)}.` : ''}</p>
        ${used.length ? `<div class="calc-tw"><table class="calc-t wx-t"><tbody>${sourceRows(used)}</tbody></table></div>` : ''}
        ${other.length ? `<p class="kicker">Also looked at</p><div class="calc-tw"><table class="calc-t wx-t"><tbody>${sourceRows(other)}</tbody></table></div>` : ''}</details>
      <p class="wx-actions"><a class="chip" href="/data/wealth-inequality-country-${c.slug}.csv" download>Download ${esc(c.name)} (CSV)</a>
        ${c.files.method ? `<a class="chip" href="${c.files.method}" rel="noopener">Full method</a>` : ''}${c.files.gaps ? `<a class="chip" href="${c.files.gaps}" rel="noopener">What is missing</a>` : ''}
        ${c.means ? `<a class="chip" href="/wealth-inequality/compare?c=${c.slug}">Compare with others</a>` : ''}<a class="chip" href="/feedback">Report a mistake</a></p></section>
    <p class="wx-more"><a href="/wealth-inequality">Every country</a><a href="/wealth-inequality/method">How we measure</a></p></div>`;
  let count = 5;
  const charts = () => {
    if (c.means) {
      const tips = c.means.map((v, i) => `Tenth ${i + 1}|${money(v)} ${wiOne(c)}|${wiPct(c.shares[i])} of all wealth${c.ranges[i] ? `|Range ${money(Math.min(...c.ranges[i]))} to ${money(Math.max(...c.ranges[i]))}` : ''}`);
      wiColumns($('#wx-bottom'), {labels: [1, 2, 3, 4, 5], values: c.means.slice(0, 5), ranges: c.ranges.slice(0, 5), fmt: money, tips: tips.slice(0, 5), label: 'Net wealth of the five poorest tenths'});
      wiColumns($('#wx-all'), {labels: c.means.map((_, i) => i + 1), values: c.means, fmt: money, tips, label: 'Net wealth of all ten tenths'});
    }
    if (c.parts) wiStacked($('#wx-parts'), c, count);
    if (c.history.length > 1) {
      wiLine($('#wx-h1'), c.history.map(h => [h[0], h[1]]), 'var(--signal)', 'The poorest tenth’s share over time');
      wiLine($('#wx-h2'), c.history.map(h => [h[0], h[2]]), 'var(--wx-home)', 'The richest tenth’s share over time');
    }
  };
  charts();
  $('#wx-jump').addEventListener('change', e => go('/wealth-inequality/' + e.target.value));
  $('.wx').addEventListener('click', e => {
    const b = e.target.closest('[data-parts]');
    if (!b) return;
    count = +b.dataset.parts;
    $$('[data-parts]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
    wiStacked($('#wx-parts'), c, count);
  });
  here.onResize(charts);
}

// ---------- compare ----------
async function wiCompare(index, params, here) {
  setTitle('Compare countries · Wealth Inequality Database');
  const can = index.filter(c => c.coverage === 'tenths');
  let chosen = (params.get('c') || '').split(',').filter(s => can.some(c => c.slug === s)).slice(0, 4);
  if (chosen.length === 1) chosen.push(...['norway', 'netherlands', 'united-states', 'brazil'].filter(s => s !== chosen[0]).slice(0, 3));
  if (!chosen.length) chosen = ['norway', 'netherlands', 'united-states', 'brazil'];
  let shown = [];
  const charts = () => {
    const domain = [Math.min(0, ...shown.flatMap(c => c.shares)), Math.max(...shown.flatMap(c => c.shares))];
    shown.forEach(c => wiColumns($(`[data-multi="${c.slug}"]`), {labels: c.shares.map((_, i) => i + 1), values: c.shares, domain: [...domain], fmt: v => Math.round(v) + '%', height: 240,
      tips: c.shares.map((v, i) => `${c.name}, tenth ${i + 1}|${wiPct(v)} of all wealth|${wiShort(c.means[i], c.currency)} ${wiOne(c)}`), label: `${c.name}: each tenth’s share`}));
  };
  const draw = async () => {
    const loaded = await Promise.all(chosen.map(s => getJSON(`/data/inequality-country-${s}.json`)));
    if (here.gone()) return;
    shown = loaded;
    history.replaceState(null, '', '/wealth-inequality/compare?c=' + chosen.join(','));
    main.innerHTML = `<div class="wrap fade wx">
      <p class="wx-crumbs"><a href="/wealth-inequality">Wealth Inequality Database</a> › Compare</p>
      <div class="page-head"><h1>Compare <em>countries</em></h1><p class="lede">Each tenth’s share of all net wealth, on one scale, so that countries with different currencies can be set side by side.</p></div>
      <div class="wx-controls">${shown.map(c => `<button type="button" class="chip on" data-remove="${c.slug}" aria-label="Remove ${esc(c.name)}">${esc(c.name)} <span class="x">×</span></button>`).join('')}
        ${chosen.length < 4 ? `<select id="wx-add" aria-label="Add a country"><option value="">Add a country…</option>${can.filter(c => !chosen.includes(c.slug)).map(c => `<option value="${c.slug}">${esc(c.name)}</option>`).join('')}</select>` : ''}</div>
      <div class="wx-multi">${shown.map(c => `<div class="wx-box"><h3><a href="/wealth-inequality/${c.slug}">${esc(c.name)}</a> <small>${c.year}</small></h3><div data-multi="${c.slug}"></div></div>`).join('')}</div>
      <section class="wx-block"><h2>Side by side</h2><div class="calc-tw"><table class="calc-t wx-t"><thead><tr><th scope="col"></th>${shown.map(c => `<th scope="col">${esc(c.name)}</th>`).join('')}</tr></thead><tbody>
        ${[['How we know', c => WI_EVIDENCE[wiEvidence(c)][0]], ['Year', c => c.year], ['Poorest tenth', c => wiPct(c.poorest)], ['Poorest half', c => wiPct(c.bottom_half)], ['Richest tenth', c => wiPct(c.top10)],
          ['Poorest tenth, average', c => `${wiShort(c.poorest_mean, c.currency)} ${wiOne(c)}`], ['WID poorest tenth', c => wiPct(c.wid_poorest)]].map(([l, f]) => `<tr><th scope="row">${l}</th>${shown.map(c => `<td>${f(c)}</td>`).join('')}</tr>`).join('')}
      </tbody></table></div>${new Set(shown.map(wiOne)).size > 1 ? '<p class="fine">These countries are not all counted the same way: the money row says whether a figure is per adult or per household.</p>' : ''}</section>
      <p class="wx-more"><a href="/wealth-inequality">Every country</a><a href="/wealth-inequality/method">How we measure</a></p></div>`;
    charts();
    $('.wx').addEventListener('click', e => {
      const b = e.target.closest('[data-remove]');
      if (b && chosen.length > 1) { chosen = chosen.filter(s => s !== b.dataset.remove); draw(); }
    });
    $('#wx-add')?.addEventListener('change', e => { if (e.target.value) { chosen.push(e.target.value); draw(); } });
  };
  here.onResize(charts);
  await draw();
}

// ---------- how we measure, with what used to sit on the database's one long page ----------
async function wiMethod(index, here) {
  setTitle('How we measure · Wealth Inequality Database');
  const [D, F, X, E, W] = await Promise.all(['', '-fifths', '-tops', '-europe', '-wid'].map(k => getJSON(`/data/inequality${k}.json`)));
  if (here.gone()) return;
  const money = (v, cur) => cur === WI_SHARES ? wiOfAverage(v) : (v < 0 ? '−' : '') + new Intl.NumberFormat('en-GB', {style: 'currency', currency: cur, maximumFractionDigits: 0}).format(Math.abs(v));
  const pct = v => (v < 0 ? '−' : v > 0 ? '+' : '') + Math.abs(v).toFixed(v && Math.abs(v) < 0.1 ? 2 : 1) + '%';
  const latest = c => Object.keys(c.years).sort().pop();
  const estimate = (c, year, tenth) => c.estimates[year] && c.estimates[year][tenth];
  const bn = (v, cur) => { const tn = Math.abs(v) >= 1e12;  // won totals run to trillions
    return (v < 0 ? '−' : '') + new Intl.NumberFormat('en-GB', {style: 'currency', currency: cur, minimumFractionDigits: 2, maximumFractionDigits: 2}).format(Math.abs(v) / (tn ? 1e12 : 1e9)) + (tn ? 'tn' : 'bn'); };
  // rows of [label, value, text, title]; one zero line, the scale set by the rows shown
  const bars = (rows, label) => {
    const lo = Math.min(0, ...rows.map(r => r[1])), hi = Math.max(0, ...rows.map(r => r[1])), span = hi - lo || 1, zero = -lo / span * 100;
    const wide = rows.some(r => r[2].length > 12) ? ' wi-wide' : '';  // won and krónur need more room for the figure
    return `<div class="wi-bars${wide}" role="table" aria-label="${esc(label)}">${rows.map(([name, v, text, title]) => `<div class="wi-row" role="row" title="${esc(title || name + ': ' + text)}">
      <span role="rowheader">${esc(name)}</span>
      <span class="wi-track" role="cell" aria-hidden="true"><i class="${v < 0 ? 'neg' : 'pos'}" style="left:${v < 0 ? zero + v / span * 100 : zero}%;width:${Math.max(Math.abs(v) / span * 100, v ? .4 : 0)}%"></i><b style="left:${zero}%"></b></span>
      <span class="wi-val${v < 0 ? ' neg' : ''}" role="cell">${esc(text)}</span></div>`).join('')}</div>`;
  };
  const fields = [...new Set(Object.values(D).flatMap(c => Object.keys(c.definitions)))];
  // Where the World Inequality Database's poorest tenth comes from: what its technical note says it takes from data, against our own figure.
  const widSection = () => {
    const ours = slug => {
      const c = D[slug];
      if (c) {
        const y = Object.keys(c.estimates).sort().pop() || latest(c), e = estimate(c, y, '1');
        return {value: e ? e.mean[1] : (c.narrow[y] || c.years[y])[0][1], cur: c.currency, note: e ? '' : `${c.narrow[y] ? 'to our standard' : 'as published'}, ${y}`};
      }
      const x = E.find(v => v.slug === slug), g = x.groups.find(v => v.key === 'tenth1');
      if (g) return {value: g.estimate[1], cur: x.currency, note: g.modelled ? 'modelled' : x.note};
      return {value: x.fifth[1], cur: x.currency, note: 'poorest fifth; no tenths published'};
    };
    const all = W.filter(r => r.from_data === 'all'), gaps = W.filter(r => r.from_data !== 'all');
    const old = all.filter(r => +r.last_year <= 2019);
    const rows = [...gaps.sort((a, b) => (a.from_data === 'none') - (b.from_data === 'none') || a.name.localeCompare(b.name)),
      ...all.sort((a, b) => a.last_year - b.last_year || a.name.localeCompare(b.name))];
    const from = r => r.from_data === 'none' ? 'WID takes <b>nothing</b> from data' : r.from_data === 'top' ? `WID takes <b>the top ${esc(r.top_share)} only</b>, up to ${esc(r.last_year)}` : `WID takes all of it, up to ${esc(r.last_year)}`;
    return `<section id="wi-wid"><h2>Where WID’s poorest tenth comes from</h2>
      <p>The World Inequality Database (WID) is the usual source for who owns what. Its own technical note says, country by country, how much of each distribution is taken from data; the rest is filled in. For ${gaps.length} of these ${W.length} countries the poorest tenth is not among what is taken from data. For ${old.length} of the other ${all.length} the data stop in 2019 or earlier.</p>
      <div class="calc-tw"><table class="calc-t wi-t wi-eu wi-wid"><thead><tr><th scope="col">Country, and what WID takes from data</th><th scope="col">WID: share of all wealth, 2025</th><th scope="col">Ours: average after debts</th></tr></thead><tbody>${rows.map(r => {
        const o = ours(r.country), share = +r.wid_poorest_tenth_share_pct_2025;
        return `<tr><th scope="row"><a href="/wealth-inequality/${esc(r.country)}">${esc(r.name)}</a><span class="fine">${from(r)}</span></th>
          <td><b${share < 0 ? ' class="neg"' : ''}>${pct(share)}</b></td>
          <td><b${o.value < 0 ? ' class="neg"' : ''}>${money(o.value, o.cur)}</b>${o.note ? `<span class="fine">${o.note}</span>` : ''}</td></tr>`; }).join('')}</tbody></table></div>
      <p class="fine">From WID’s technical note 2026/14, <a href="https://wid.world/document/global-wealth-inequality-on-wid-world-estimates-and-imputations/" rel="noopener">Global wealth inequality on WID.world: estimates and imputations</a>, table A1 and section C.1, and wid.world, read 26 and 27 December 2026. WID ranks adults with a couple’s wealth split; our figures are for households, or for adults where a country’s page says so. “All of it” says the source covers the whole distribution, not how well it records debts. Each country’s name opens its page. <a href="/data/wealth-inequality-wid.csv" download>Download (CSV)</a></p></section>`;
  };
  // The euro-area survey publishes fifths, not tenths, so it has its own section: nothing finer is drawn than is published.
  const fifthsSection = () => {
    const rows = F.slice().sort((a, b) => a.groups[0][1] - b.groups[0][1]), wave = rows[0].year;
    const bottom = k => { const t = D[k].years['2023']; return money((t[0][1] + t[1][1]) / 2, D[k].currency); };
    const find = n => rows.find(c => c.name === n);
    return `<section id="wi-fifths"><h2>${rows.length} European countries, by fifths</h2>
      <p>The average net wealth of the poorest fifth of households in the European Central Bank's household finance survey, ${wave} wave. It counts voluntary pensions, life insurance, jewellery and other valuables, which our standard leaves out, so it puts the bottom higher than our figures would. For ${E.filter(c => c.currency === 'EUR').length} of these countries we have <a href="/wealth-inequality">our own figures</a>, on their pages.</p>
      ${bars(rows.map(c => [c.name, c.groups[0][1], money(c.groups[0][1], 'EUR'), `${c.name}: ${money(c.groups[0][1], 'EUR')}, ${c.below}% of households below zero`]), 'Average net wealth of the poorest fifth')}
      <p><b>A survey can put the bottom much higher than registers do,</b> partly from what it counts and partly from debts people do not report. Where we have both: in the Netherlands the survey has the poorest fifth at ${money(find('Netherlands').groups[0][1], 'EUR')}, the registers at ${bottom('netherlands')}. In Finland, where the survey draws on registers, they agree: ${money(find('Finland').groups[0][1], 'EUR')} and ${bottom('finland')}.</p>
      <p><b>A fifth hides how far down the bottom goes.</b> The survey does not publish tenths, but it gives the wealth below which a tenth and a fifth of households fall. Together with the fifth's average, that sets limits on the poorest tenth's average. In ${rows.filter(c => c.tenth[1] < 0).length} of these countries the tenth is below zero even at the upper limit.</p>
      <div class="calc-tw"><table class="calc-t wi-t"><thead><tr><th scope="col">Country</th><th scope="col">Poorest tenth, between</th><th scope="col">Poorest fifth</th><th scope="col">Second fifth</th><th scope="col">Households below zero</th><th scope="col">Richest tenth's share</th></tr></thead><tbody>${rows.map(c =>
        `<tr><th scope="row">${esc(c.name)}</th><td>${money(c.tenth[0], 'EUR')} and ${money(c.tenth[1], 'EUR')}</td><td>${money(c.groups[0][1], 'EUR')}</td><td>${money(c.groups[1][1], 'EUR')}</td><td>${c.below < 0.1 ? 'under 0.1' : c.below}%</td><td>${c.groups[5][2].toFixed(1)}%</td></tr>`).join('')}</tbody></table></div>
      <p class="fine">Source: <a href="https://www.ecb.europa.eu/stats/ecb_surveys/hfcs" rel="noopener">ECB Household Finance and Consumption Survey</a>, statistical tables A4, F3 and J3. The limits are on the published figures and leave out sampling error. Interviews ran from 2022 to 2025 depending on the country. <a href="/data/wealth-inequality-fifths.csv" download>Fifths (CSV)</a> · <a href="/data/wealth-inequality-tenth-limits.csv" download>Tenth limits (CSV)</a></p></section>`;
  };
  // The top is finer than tenths, and where a survey cannot reach the very rich a rich list is added and named.
  const NAMES = {'united-states': 'United States', norway: 'Norway', netherlands: 'Netherlands', 'united-kingdom': 'United Kingdom'};
  const topSection = () => {
    const groups = [...new Set(X.shares.map(r => r.group))], who = [...new Set(X.shares.map(r => r.country))];
    const share = (k, g) => X.shares.find(r => r.country === k && r.group === g);
    const sum = (v, cur) => new Intl.NumberFormat('en-GB', {style: 'currency', currency: cur, notation: 'compact', maximumFractionDigits: 1}).format(v);
    const lines = [...new Set(X.lines.map(r => r.country))].map(k => `<h3>${NAMES[k]}: wealth above set sums, ${X.lines.find(r => r.country === k).year}</h3>
      <div class="calc-tw"><table class="calc-t wi-t"><thead><tr><th scope="col">Line</th><th scope="col">Households above it</th><th scope="col">Wealth above the line</th></tr></thead><tbody>${X.lines.filter(r => r.country === k).map(r =>
        `<tr><th scope="row">${sum(+r.above, r.currency)}</th><td>${(+r.households).toLocaleString('en-GB')}</td><td>${sum(r.wealth_above_bn * 1e9, r.currency)}</td></tr>`).join('')}</tbody></table></div>`).join('');
    return `<section id="wi-top"><h2>The very top</h2>
      <p>The share of all net wealth held by the richest households. In the United States the survey leaves out the 400 richest families by design, so we add the Forbes 400. In the United Kingdom the official total leaves out private businesses and the survey cannot reach the very rich, so we add both. We show the figure without the addition too.</p>
      <div class="calc-tw"><table class="calc-t wi-t"><thead><tr><th scope="col">Share of net wealth</th>${who.map(k => `<th scope="col">${NAMES[k]} ${share(k, 'Top 1%').year}</th>`).join('')}</tr></thead><tbody>${groups.map(g =>
        `<tr><th scope="row">${g}</th>${who.map(k => { const r = share(k, g); return `<td>${r ? (+r.share_pct).toFixed(1) + '%' : 'Not published'}${r && r.share_without_list_pct ? ` <span class="fine">(survey alone ${(+r.share_without_list_pct).toFixed(1)}%)</span>` : ''}</td>`; }).join('')}</tr>`).join('')}</tbody></table></div>
      <p class="fine">Norway and the Netherlands come from registers, which value private companies well below what they might sell for, so their top is likely understated. The Forbes values are a magazine's estimates. The United Kingdom\u2019s shares above the richest 1% rest on a fitted curve.</p>
      ${lines}
      <p class="fine">The United Kingdom amounts above set sums come from a rich list extended statistically (Tippet and Zucman 2026). <a href="/data/wealth-inequality-tops.csv" download>Top shares (CSV)</a> · <a href="/data/wealth-inequality-lines.csv" download>Above set sums (CSV)</a> · <a href="${esc(X.shares[0].source_url)}" rel="noopener">Forbes 400, 2025</a></p></section>`;
  };
  const toc = [['wi-how', 'How we work'], ['wi-notes', 'Notes on the estimates'], ['wi-counted', 'What each source counts'], ['wi-wid', 'Where WID’s figures come from'], ['wi-top', 'The very top'], ['wi-fifths', 'European fifths'], ['wi-downloads', 'Downloads']];
  main.innerHTML = `<div class="wrap fade wx wi">
    <p class="wx-crumbs"><a href="/wealth-inequality">Wealth Inequality Database</a> › How we measure</p>
    <div class="page-head"><h1>How we <em>measure</em></h1>
      <p class="lede">What each tenth of households owns after what it owes. Nothing below zero is netted against someone else's savings, or set to zero.</p></div>
    <p class="wx-toc">${toc.map(([id, label]) => `<a class="chip" href="#${id}">${label}</a>`).join('')}</p>
    <section id="wi-how"><h2>How we work</h2>
      <p><b>Published figures</b> come from each country's statistics office and are shown as published. Shares and averages are theirs, or worked out from their totals. For the United States we work out the tenths ourselves from the Federal Reserve's public survey file. Argentina, Brazil, Colombia, Ecuador and Peru record wealth in no survey: there we model each household's balance sheet from household surveys and national debt figures. Thailand's survey records wealth but releases its records only on an official letter, so we rebuild its households from its published results.</p>
      <p><b>Our standard</b> counts savings, investments, businesses, homes, other property and cars, less all debts. Pensions, savings-type life insurance, jewellery, art and other household goods are left out. Where a source counts one of these and gives it by tenth, we take it out and mark the figure.</p>
      <p><b>Our estimate</b> takes the published total, subtracts debts the source does not record and adds assets it leaves out, such as cars. Each step is listed with its source. Where the sources do not give the figure outright, each step says how we got from what they do give to ours, with a low, a central and a high case. The tenths are not re-sorted after the debts are added.</p>
      <h3>How we know</h3>
      <ul class="wx-caveats">${Object.entries(WI_EVIDENCE).map(([k, [name, text]]) => `<li><i class="wx-ev ${k}"></i> <b>${name}.</b> ${text}.</li>`).join('')}</ul>
      <p><b>This is a first version.</b> All ten tenths for ${Object.keys(D).length} countries, our own figures for the bottom in ${E.length} more, and survey fifths for ${F.length} European countries so far. If you work with household wealth data and can sharpen a step, <a href="/feedback">please tell us</a>.</p></section>
    <section id="wi-notes"><h2>Notes on the estimates</h2>
      <p>We start from each country’s household survey, or a distribution published from it or by its statistics office, take out what our standard leaves out and add the debts the survey misses. Each figure is average net wealth per household, or per adult where the country’s page says so, with our low-to-high range under it.</p>
      <p class="fine">Germany, France and Belgium publish no tenths for recent years, so their two poorest are modelled from the survey’s limits. The missed debt is placed where a German household panel and INSEE’s 2015 figures put it. For Belgium and the countries below, most of it goes on the poorest tenth, as in the countries that publish debt by tenth (a median of 81% of what the two tenths owe), with an even split as the other case. The tenths for Greece, Portugal, Estonia, Lithuania, Latvia, Croatia, Slovenia, Cyprus, Czechia, Luxembourg, Malta, Slovakia, New Zealand, Poland, Uruguay and Taiwan are modelled from the survey’s limits, and India’s from tables that rank households by what they own, not by net worth. China’s start from researchers’ tenths of a university survey, which rank people rather than households, and its household goods and missed debt rest on assumptions. Singapore’s official figures come only in fifths, with pension savings in them: those are taken out, and its poorest tenth takes a third of the poorest fifth, as in four countries here where both are above zero. Romania has no wealth survey we may use: its two tenths hold the share of all wealth that the same tenths hold in nine neighbouring countries, on its central bank’s totals. Türkiye’s survey has not published wealth by tenth: its poorest tenth is modelled from the limits it did publish and from how common debt is and what a typical debtor owes. Bolivia’s one wealth study counts no debts: its two tenths hold the share of all wealth that the same tenths hold in eight Latin American neighbours, and no more than that study says they own. Nothing read gives Nigerian households’ net wealth: its two tenths hold the share they hold in India, Indonesia and the Philippines, shown against an average household’s wealth rather than in money. Malaysia’s one wealth study read counts homes, land and financial assets but no debts: its two tenths take the share held in Thailand, Indonesia and the Philippines, no higher than what they own in that study. No Algerian survey of household wealth was found: its two tenths hold the share of all wealth that the same tenths hold in Lithuania, Greece, Russia and Czechia, where, as in Algeria, few households owe debts. No Tunisian survey of household wealth was found: its two tenths take the middle of the shares held in ten countries where, as in Tunisia, between a third and a half of households have debt. No Venezuelan survey of household wealth was found: its two tenths hold what Algeria’s do, since few households there owe banks either. No Lebanese survey of household wealth was found: its two tenths take the middle of the shares held in five countries where, as in Lebanon, more than half of households have debt. No Paraguayan survey of household wealth was found: its two tenths take the middle of the shares held in eight Latin American countries. No Moroccan survey of household wealth was found: its two tenths take the middle of the shares in the 42 countries here with their own wealth data. These are the least certain figures here. Cyprus’s figures cover the government-controlled south only, not the north of the island. Unpaid tax and social security is counted as debt, less what the collector has written off, and spread evenly over households because nothing published says who owes it. It is very large in Italy and Greece. No total was found for France, Belgium or Poland, and for Germany and Lithuania only unpaid health contributions; India’s, Taiwan’s, China’s, Türkiye’s, Bolivia’s, Nigeria’s, Malaysia’s, Algeria’s, Tunisia’s, Venezuela’s, Lebanon’s, Paraguay’s and Morocco’s have not been read, and Uruguay’s survey counts only debts to public bodies as households report them. Spain publishes quarters in place of fifths. The last column is the poorest fifth in the European Central Bank’s table, which for Spain is an earlier year and for Poland, whose last survey was in 2016, the round before; New Zealand’s is from Stats NZ, whose margin of error on it is wide (−NZ$18,000 to +NZ$500); India’s survey publishes none; Uruguay’s is from its own report and Taiwan’s from its statistics office, which counts life insurance and pension reserves; Singapore’s is from its finance ministry, which counts pension savings; China’s is the researchers’ own. <a href="/data/wealth-inequality-europe.csv" download>Every step (CSV)</a></p></section>
    <section id="wi-counted"><h2>What each source counts</h2>
      <div class="calc-tw"><table class="calc-t wi-t"><thead><tr><th scope="col"></th>${Object.values(D).map(c => `<th scope="col">${esc(c.name)}</th>`).join('')}</tr></thead>
      <tbody><tr><th scope="row">Unit</th>${Object.values(D).map(c => `<td>${esc(c.source_unit === 'taxpayers' ? 'adults, married couples split' : c.unit)}</td>`).join('')}</tr>
      ${fields.map(f => `<tr><th scope="row">${esc(f)}</th>${Object.values(D).map(c => `<td>${esc(c.definitions[f] || 'Not stated')}</td>`).join('')}</tr>`).join('')}</tbody></table></div></section>
    ${widSection()}
    ${topSection()}
    ${fifthsSection()}
    <section id="wi-downloads"><h2>Downloads</h2>
      <p><a href="/data/wealth-inequality-tenths.csv" download>Every country, year and tenth (CSV)</a> · <a href="/data/wealth-inequality-adjustments.csv" download>The adjustments behind our estimate (CSV)</a> · <a href="/data/wealth-inequality-europe.csv" download>Every step for the estimated bottoms (CSV)</a> · <a href="/data/wealth-inequality-standard.csv" download>What we take out to reach our standard (CSV)</a></p>
      <p class="fine">Each country’s page has its own download and its list of sources.</p></section>
  </div>`;
}

// ---------- the bracket calculator ----------
// Every preset is a scheme the register documents with a source (data/resources.json); `src` is the page the scale was read from.
const CALC_PRESETS = [
  {id: 'es', g: 'in', label: 'Spain: solidarity tax (in force)', cur: 'EUR', rows: [[3700000, 1.7], [6047998.03, 2.1], [11395996.06, 3.5]],
    note: 'In force since 2022. The law taxes the base after a €700,000 exemption, in bands from €3,000,000 at 1.7%, 2.1% and 3.5%; the thresholds here add the €700,000 back, so they apply to net wealth. The regional wealth tax paid can be deducted, which this ignores.',
    src: ['spain-ley-38-2022', 'Ley 38/2022: Impuesto Temporal de Solidaridad de las Grandes Fortunas']},
  {id: 'no', g: 'in', label: 'Norway: state wealth tax 2026 (in force)', cur: 'NOK', rows: [[1900000, 0.65], [21500000, 0.75]],
    note: 'In force. The state rates for a single taxpayer; couples taxed together have twice the thresholds. A municipal rate of up to 0.35% comes on top and is not included.',
    src: ['norway-vedtak-om-skatt-av-inntekt-og-formue-mv-for', 'Storting tax decision for 2026']},
  {id: 'co', g: 'in', label: 'Colombia: impuesto al patrimonio (in force)', cur: 'COP', rows: [[3771000000, 0.5], [6389628000, 1], [12517386000, 1.5]],
    note: 'In force. The law sets the bands in UVT: 72,000, 122,000 and 239,000 at 0.5%, 1% and 1.5%. Converted at the 2026 UVT of COP 52,374 and rounded. The 1.5% band lapses after 2026.',
    src: ['colombia-ley-2277-de-2022', 'Ley 2277 de 2022']},
  {id: 'fr', g: 'end', label: 'France: ISF 2013 to 2017 (repealed)', cur: 'EUR', rows: [[800000, 0.5], [1300000, 0.7], [2570000, 1], [5000000, 1.25], [10000000, 1.5]],
    note: 'The last scale of the impôt de solidarité sur la fortune, repealed in 2017. Households owed the tax once they passed €1.3 million, with a discount smoothing the step; this shows the bands without the discount.',
    src: ['france-isf-rapport-final-2023', 'France Stratégie, final report on the ISF (2023)']},
  {id: 'is', g: 'end', label: 'Iceland: auðlegðarskattur 2012 to 2015 (expired)', cur: 'ISK', rows: [[75000000, 1.5], [150000000, 2]],
    note: 'The last scale for a single person; for couples the first threshold was ISK 100 million. The tax was last levied in 2014.',
    src: ['iceland-au-leg-arskattur', 'Auðlegðarskattur: the Icelandic net wealth tax']},
  {id: 'se', g: 'end', label: 'Sweden: förmögenhetsskatt 2006 (repealed)', cur: 'SEK', rows: [[1500000, 1.5]],
    note: 'A flat 1.5% above a threshold of SEK 1.5 million for a single person (SEK 3 million for couples taxed jointly). Repealed in 2007.',
    src: ['sweden-lag-1997-323-statlig-formogenhetsskatt', 'Lag (1997:323) om statlig förmögenhetsskatt']},
  {id: 'in', g: 'end', label: 'India: Wealth-tax Act (repealed 2015)', cur: 'INR', rows: [[3000000, 1]],
    note: '1% a year on net wealth above ₹30 lakh, but only on a short list of assets: houses, cars, jewellery, yachts, aircraft, urban land and cash above ₹50,000. Shares and deposits were outside it. Abolished in the 2015 Budget.',
    src: ['india-wealth-tax-act-1957', 'The Wealth-tax Act, 1957']},
  {id: 'us', g: 'prop', label: 'US: Ultra-Millionaire Tax Act (Warren)', cur: 'USD', rows: [[50000000, 2], [1000000000, 3]],
    note: 'A bill of 2021 that lapsed and has been reintroduced since: 2% on net worth between $50 million and $1 billion, 3% above $1 billion (6% in a year when a Medicare for All law is in effect, not shown).',
    src: ['united-states-ultra-millionaire-tax-act-of-2021', 'Ultra-Millionaire Tax Act of 2021']},
  {id: 'at', g: 'prop', label: 'Austria: SPÖ millionaire tax (proposal)', cur: 'EUR', rows: [[1000000, 0.5], [10000000, 1], [50000000, 2]],
    note: 'The SPÖ model for households and private foundations: 0.5% from €1 million, 1% from €10 million and 2% above €50 million. The owner-occupied home is free up to €1.5 million, which this does not model.',
    src: ['austria-spoe-millionaerssteuer-fragen-antworten', 'SPÖ, Millionärssteuer: questions and answers']},
  {id: 'fi', g: 'prop', label: 'Finland: Left Alliance millionaire tax (proposal)', cur: 'EUR', rows: [[1000000, 0.5]],
    note: 'Proposed in 2022: 0.5% a year above €1 million, with the home excluded.',
    src: ['finland-miljonaarivero-tpa-25-2022-vp', 'Motion TPA 25/2022 vp: Miljonäärivero']},
  {id: 'gb-green', g: 'prop', label: 'UK: Green Party (proposal)', cur: 'GBP', rows: [[10000000, 1], [1000000000, 2]],
    note: 'The Green Party of England and Wales proposes 1% a year on wealth above £10 million and 2% above £1 billion. The same wording is used in Green council motions.',
    src: ['united-kingdom-green-party-manifesto-2024', 'Green Party manifesto 2024']},
  {id: 'gb-tj', g: 'prop', label: 'UK: Tax Justice UK (proposal)', cur: 'GBP', rows: [[10000000, 2]],
    note: 'A 2% annual levy on individuals with assets above £10 million. Tax Justice UK, Oxfam GB and Patriotic Millionaires UK all campaign for it; the campaign estimates £24 billion a year.',
    src: ['united-kingdom-tax-justice-uk-ten-tax-reforms-2026', 'Tax Justice UK, ten tax reforms (March 2026)']},
  {id: 'de-left', g: 'prop', label: 'Germany: Die Linke (proposal, approximate)', cur: 'EUR', rows: [[1000000, 1], [25000000, 3], [50000000, 5], [1000000000, 12]],
    note: 'Motion 21/4029: net wealth above €1 million, with a further €5 million allowance for business assets. In the motion the rate rises in a straight line from 1% to 5% at €50 million and then jumps to 12% above €1 billion. Shown here as steps, so the middle is an approximation; the business allowance is not modelled.',
    src: ['germany-antrag-21-4029', 'Bundestag motion 21/4029']},
  {id: 'de-green', g: 'prop', label: 'Germany: Greens 500-million tax (proposal, approximate)', cur: 'EUR', rows: [[500000000, 2], [1000000000, 3], [10000000000, 4]],
    note: 'Motion 21/8267: an allowance of €500 million, then 2%, rising to 3% from €1 billion and 4% from €10 billion. The motion has the rate rise in a straight line between those points; shown here as steps. Income tax already paid would be credited against it, which this ignores.',
    src: ['germany-antrag-21-8267', 'Bundestag motion 21/8267']},
  {id: 'ca-ndp', g: 'prop', label: 'Canada: NDP 2025 platform (proposal)', cur: 'CAD', rows: [[10000000, 1], [50000000, 2], [100000000, 3]],
    note: 'The annual graduated wealth tax in the NDP’s 2025 election platform, as costed by the Parliamentary Budget Officer: 1%, 2% and 3% above C$10 million, C$50 million and C$100 million.',
    src: ['canada-implementing-annual-wealth-tax', 'PBO costing of the NDP wealth tax']},
  {id: 'it-equo', g: 'prop', label: 'Italy: 1% Equo popular initiative (proposal)', cur: 'EUR', rows: [[2000000, 1], [5000000, 1.7], [8000000, 2.1], [20000000, 3.5]],
    note: 'The popular initiative bill filed in May 2026: an annual tax above €2 million, excluding the main home, at 1% to €5 million, 1.7% to €8 million, 2.1% to €20 million and 3.5% above.',
    src: ['italy-proposta-di-legge-di-iniziativa-popolare', 'Popular initiative bill "Imposta grandi patrimoni"']},
  {id: 'it-orfini', g: 'prop', label: 'Italy: Orfini–Fratoianni amendment 2020 (proposal)', cur: 'EUR', rows: [[500000, 0.2], [1000000, 0.5], [5000000, 1], [50000000, 2], [1000000000, 3]],
    note: 'The budget-law amendment of December 2020 by Matteo Orfini (PD) and Nicola Fratoianni: 0.2% from €500,000, 0.5% from €1 million, 1% from €5 million, 2% from €50 million, and for 2021 a 3% rate above €1 billion. It was to replace IMU and the stamp duty on bank and securities holdings, which this ignores.',
    src: ['italy-emendamento-orfini-fratoianni-2020', 'Orfini–Fratoianni amendment to the 2021 budget law']},
];
const CALC_CUR = {EUR: '€', USD: '$', GBP: '£', CHF: 'CHF '};
const CALC_MIN = 1e6, CALC_MAX = 1e11;

// "15m", "1bn", "10,000,000" -> a number; NaN for anything else.
function parseAmount(s) {
  const m = /^(\d*\.?\d+)(k|m|mn|b|bn)?$/.exec(String(s ?? '').trim().toLowerCase().replace(/[\s,_']/g, ''));
  return m ? Number(m[1]) * ({k: 1e3, m: 1e6, mn: 1e6, b: 1e9, bn: 1e9}[m[2]] || 1) : NaN;
}
// Tax on wealth w: each rate applies to the slice of wealth in its band.
function calcTax(rows, mode, w) {
  let tax = 0;
  rows.forEach(([t, p], i) => { const hi = i + 1 < rows.length ? rows[i + 1][0] : Infinity; tax += Math.max(0, Math.min(w, hi) - t) * p / 100; });
  return tax;
}
const calcMarginal = (rows, w) => rows.reduce((r, [t, p]) => w > t ? p : r, 0);
const calcShort = n => { const f = (v, u) => +(v).toPrecision(3) + u; return n >= 1e9 ? f(n / 1e9, 'bn') : n >= 1e6 ? f(n / 1e6, 'M') : n >= 1e3 ? f(n / 1e3, 'k') : String(+n.toPrecision(3)); };
const calcPct = (x, d = 2) => x.toFixed(d);

// ---------- the revenue estimate ----------
// Arithmetic on a sourced wealth distribution (data/<country>/wealth*.csv, built into /data/wealth.json), not a forecast. See the method
// section of the calculator page and skill/references/data-format.md. `e` is the response: a payer cuts their taxable wealth by e times
// their average tax rate (7 means 7% of wealth for each 1% of average rate).
// How much is not declared depends on how the tax is built. A number e grows with the rate (see revYears); {flat} is a fixed share
// whatever the rate, as for a tax with a full base, third-party reporting and an exit charge: Tippet and Zucman (2026) take 10%.
const REV_CASES = [['none', 'No avoidance', 0, 'everything is declared', 'none lost'], ['flat', 'Loopholes closed', {flat: 0.1}, '10% is lost, whatever the rate', '10% lost'],
  ['mid', 'Avoidance rises with the rate', 7, '7% less declared per 1% of tax', '7% per 1% of tax']];
// A power law between sourced points (a Pareto tail): pts are [threshold, value] with rising thresholds and falling values.
// Below the first point there is no estimate (null); above the last it is extrapolated from the last two, and flagged.
function revFit(pts, t) {
  if (pts.length < 2 || !(t >= pts[0][0])) return null;
  let i = 0; while (i < pts.length - 2 && t > pts[i + 1][0]) i++;
  const [a, va] = pts[i], [b, vb] = pts[i + 1];
  return {v: va * Math.pow(t / a, Math.log(vb / va) / Math.log(b / a)), out: t > pts[pts.length - 1][0]};
}
// One model for every figure on the page. A synthetic population is read off the sourced curve of wealth above each threshold, and each
// fortune is taxed. It reports less wealth when taxed: what it declares is its wealth x exp(-e x its average tax rate), so e = 7 is about
// 7% less for each point of average rate, and the response can never exceed the wealth. It then keeps what is left, grows, and pays again.
// A rate of 100% or more is a wealth cap: what is above it is taken (no response assumed, so an upper bound), and each later year whatever
// has grown past it. REV_GROWTH is the pre-tax return to the wealth of the very rich after inflation (G. Zucman, report to the G20, 2024).
// Fortunes below the first published point are not in the data, so those that would grow into the tax from there are missed.
const REV_CAP = 100, REV_GROWTH = 7.5, REV_YEARS = 5;
const revCurve = ds => ds.anchors.map(a => [a[0], a[2] / (1 - a[3])]);
// [wealth, how many people] such that the wealth above any threshold matches the curve. The number of people above t is the slope of the
// curve; it is averaged over narrow intervals and, where the joins between published points would make it rise, pooled.
function revPeople(ds) {
  if (ds.people) return ds.people;
  const B = revCurve(ds), lo = B[0][0], hi = 1e13, M = 1500, at = i => lo * Math.pow(hi / lo, i / M), blocks = [];
  for (let i = 0; i < M; i++) {
    let b = {from: i, to: i + 1, sum: revFit(B, at(i)).v - revFit(B, at(i + 1)).v, len: at(i + 1) - at(i)};
    while (blocks.length && blocks[blocks.length - 1].sum / blocks[blocks.length - 1].len < b.sum / b.len) {
      const p = blocks.pop(); b = {from: p.from, to: b.to, sum: p.sum + b.sum, len: p.len + b.len};
    }
    blocks.push(b);
  }
  return ds.people = blocks.map((b, i) => [at(b.to), b.sum / b.len - (i + 1 < blocks.length ? blocks[i + 1].sum / blocks[i + 1].len : 0)]);
}
// Per year: what the rates take and what a cap takes, in the dataset's money.
function revYears(ds, rows, e, growth, years) {
  const cap = (rows.find(r => r[1] >= REV_CAP) || [Infinity])[0], rates = rows.filter(r => r[1] < REV_CAP);
  const out = Array.from({length: years}, () => ({tax: 0, over: 0}));
  for (const [start, n] of revPeople(ds)) {
    let w = start;
    for (let y = 0; y < years; y++) {
      const held = Math.min(w, cap), over = w - held, full = rates.length && held > 0 ? calcTax(rates, 'm', held) : 0;
      // A response that rises with the rate lowers what is declared; it is not applied to a cap. A fixed share lost comes off everything
      // collected, the cap too, and what escapes is not caught again the next year.
      const due = !full || e.flat !== undefined ? full : calcTax(rates, 'm', held * Math.exp(-e * full / held)), kept = 1 - (e.flat || 0);
      out[y].tax += n * due * kept; out[y].over += n * over * kept;
      w = (w - over - due) * (1 + growth / 100);
    }
  }
  return out;
}
// The yearly figure for the brackets `rows` with response `e`: the first year, or with a cap the second, when the one-off is behind.
function revenueAt(ds, rows, e, growth = REV_GROWTH) {
  const rs = rows.filter(r => r[1] >= 0).slice(); while (rs.length && !(rs[0][1] > 0)) rs.shift();
  if (!rs.length) return {none: true};
  const B = revCurve(ds), N = ds.anchors.filter(a => a[1]).map(a => [a[0], a[1]]);
  const fb = rs.map(r => revFit(B, r[0])), fn = revFit(N, rs[0][0]);
  if (fb.some(x => !x) || !fn) return {below: ds.anchors[0][0]};
  const cap = rs.find(r => r[1] >= REV_CAP), y = revYears(ds, rs, e, growth, cap ? 2 : 1), last = ds.anchors[ds.anchors.length - 1][0];
  // how much of the plain sum (rate step x wealth above the threshold) rests on the curve beyond its last published point
  let all = 0, beyond = 0;
  rs.forEach((r, k) => { const x = (Math.min(r[1], REV_CAP) - (k ? rs[k - 1][1] : 0)) / 100 * fb[k].v; all += x; if (r[0] > last) beyond += x; });
  const o = {R: cap ? y[1].tax + y[1].over : y[0].tax, payers: fn.v, payersOut: fn.out, extShare: all > 0 ? beyond / all : 0, from: rs[0][0],
    maxRate: Math.max(0, ...rs.filter(r => r[1] < REV_CAP).map(r => r[1])) / 100};
  return cap ? Object.assign(o, {cap: cap[0], once: y[0].over}) : o;
}

function calcPage(params) {
  setTitle('Wealth tax bracket calculator');
  // State, restored from the query string: w (wealth), b (t:rate,t:rate), c (currency).
  let wealth = parseAmount(params.get('w'));
  if (!(wealth >= 0 && wealth <= 1e15)) wealth = 15e6;
  let rows = (params.get('b') || '').split(',').map(x => x.split(':').map(Number));
  if (!rows.length || rows.some(r => r.length !== 2 || !(r[0] >= 0) || !(r[1] >= 0 && r[1] <= 100) || !isFinite(r[0])) || rows.some((r, i) => i && r[0] <= rows[i - 1][0]) || !params.get('b')) rows = [[10e6, 2]];
  const mode = 'm';
  let growth = Number(params.get('g'));
  if (!params.has('g') || !(growth >= -10 && growth <= 20)) growth = REV_GROWTH;
  let av = REV_CASES.some(c => c[0] === params.get('a')) ? params.get('a') : 'flat';
  const avCase = () => REV_CASES.find(c => c[0] === av);
  let cur = (params.get('c') || 'GBP').replace(/[^\p{L}\p{N}$€£¥]/gu, '').slice(0, 5) || 'EUR';
  main.innerHTML = `
  <div class="wrap calc-wrap">
    <h1 class="bd-h1">What would you build <em>with a wealth tax?</em></h1>
    <div class="calc calc2" id="c-app">
      <div class="calc-box calc-in" id="c-rates">
        <div class="bd-pick" role="group" aria-label="Country">${[['GBP', 'United Kingdom'], ['USD', 'United States']].map(([c, l]) =>
          `<button type="button" class="btn sm ghost" data-country="${c}">${l}</button>`).join('')}</div>
        <div id="bd-head" aria-live="polite"></div>
        <div id="bd-five"></div>
        <label class="bd-grow">Avoidance <select class="field" id="cav">${REV_CASES.map(c => `<option value="${c[0]}"${c[0] === av ? ' selected' : ''}>${c[1]} (${c[4]})</option>`).join('')}</select></label>
        <label class="bd-grow">Fortunes grow <input class="field num" id="cg" inputmode="decimal" autocomplete="off" value="${esc(growth)}"> % a year after inflation</label>
        <div class="calc-rows" id="cb"></div>
        <div class="bd-row"><button type="button" class="btn sm ghost" id="c-add">Add a bracket</button>
          <select class="field" id="cp" aria-label="Start from a real scheme"><option value="">Try a real scheme…</option>${[['in', 'In force'], ['end', 'Repealed or expired'], ['prop', 'Proposals']].map(([g, l]) => `<optgroup label="${l}">${CALC_PRESETS.filter(p => p.g === g).map(p => `<option value="${p.id}">${esc(p.label)}</option>`).join('')}</optgroup>`).join('')}</select></div>
        <p class="fine" id="cp-note" aria-live="polite"></p>
        <p class="calc-err" id="c-err" role="alert"></p>
        <h2 class="calc-h">What a fortune pays</h2>
        <div class="calc-top">
          <label class="calc-w"><span>Net wealth</span><input class="field num" id="cw" inputmode="decimal" autocomplete="off" aria-describedby="cw-help"></label>
          <label class="calc-c"><span>Currency</span><select class="field" id="cc" aria-describedby="cc-help">
            ${Object.entries(CALC_CUR).map(([k, v]) => `<option value="${k}">${k} ${v.trim()}</option>`).join('')}<option value="OTHER">Other symbol…</option></select></label>
          <label class="calc-c" id="co-wrap" hidden><span>Symbol</span><input class="field" id="co" maxlength="5" autocomplete="off" placeholder="kr"></label>
        </div>
        <label class="calc-s"><span class="sr">Net wealth slider, from 1 million to 100 billion, on a log scale</span>
          <input type="range" id="cs" min="0" max="1000" step="1"></label>
        <span class="sr" id="cw-help">Type a number, or something like 15m or 2bn. The currency symbol is only for display; nothing is converted.</span><span class="sr" id="cc-help"></span>
        <div id="c-res" aria-live="polite"></div>
      </div>
      <div class="calc-box" id="build" role="region" aria-label="Choose what to pay for"></div>
    </div>
    <details class="calc-more"><summary>Who pays what, by size of fortune</summary>
      <div id="c-chart"></div><div class="calc-tw" id="c-ex"></div>
      <p class="fine"><a id="c-share" href="/calculator">Link to this result</a> · the link holds your wealth, brackets, currency and choices.</p></details>
    <details class="calc-more" id="c-est"><summary>The estimate in detail</summary><div id="c-rev" aria-live="polite" hidden></div></details>
    <details class="calc-more" id="c-src"><summary>Method and sources</summary><section class="calc-method" id="revenue-method" aria-labelledby="rm-h"></section></details>
  </div>`;

  const cw = $('#cw'), cs = $('#cs'), cc = $('#cc'), co = $('#co'), cb = $('#cb'), err = $('#c-err');
  const money = n => {
    const s = cc.value in CALC_CUR ? CALC_CUR[cc.value] : (co.value.trim() ? co.value.trim() + ' ' : '');
    return s + Math.round(n).toLocaleString('en');
  };
  const moneyShort = n => money(0).replace(/0$/, '') + calcShort(n);
  const toSlider = w => Math.round(1000 * (Math.log10(Math.min(CALC_MAX, Math.max(CALC_MIN, w))) - 6) / 5);
  const fromSlider = v => { const x = Math.pow(10, 6 + v * 5 / 1000); const p = Math.pow(10, Math.floor(Math.log10(x)) - 2); return Math.round(x / p) * p; };
  const setCur = c => {
    if (c in CALC_CUR) cc.value = c; else { cc.value = 'OTHER'; co.value = c; }
    $('#co-wrap').hidden = cc.value !== 'OTHER';
  };
  const urlCur = () => cc.value === 'OTHER' ? (co.value.trim().replace(/[^\p{L}\p{N}$€£¥]/gu, '').slice(0, 5) || 'OTHER') : cc.value;

  // ----- revenue for the whole country, from the sourced wealth distributions (/data/wealth.json) -----
  let WEALTH = null, dsSel = '';
  const UNITS = {adult: 'adults', household: 'households', tax_unit: 'families'};
  const allDatasets = () => Object.entries(WEALTH || {}).flatMap(([slug, c]) => c.datasets.map(d => Object.assign({slug, country: c.name}, d)));
  const sym = ds => CALC_CUR[ds.currency] || ds.currency + ' ';
  const rmoney = (ds, n) => sym(ds) + calcShort(n);
  const about = n => Math.round(+n.toPrecision(2)).toLocaleString('en');
  const share = (r, ds) => { const s = r / ds.gdp * 100; return (s >= 1 ? s.toFixed(1) : s.toFixed(2)) + '%'; };
  // ----- what the yearly revenue could pay for: units = revenue (brought to the cost's year with the country's price index) / cost -----
  const unitsText = n => n <= 0 ? '0' : n >= 1e9 ? (+(n / 1e9).toPrecision(2)).toLocaleString('en') + ' billion' : n >= 1e6 ? (+(n / 1e6).toPrecision(2)).toLocaleString('en') + ' million' : Math.round(+n.toPrecision(2)).toLocaleString('en');
  const costMoney = (c, n) => (CALC_CUR[c.currency] || c.currency + ' ') + (n >= 100 ? Math.round(n).toLocaleString('en') : n.toFixed(2));
  // The revenue figures are in the wealth year's money; a cost is in its own year's money. Bring the revenue to the cost's year with the GDP deflator.
  const toCostYear = (c, prices, ds, r) => { const a = prices[c.year], b = prices[ds.year]; return a && b ? r * a.index / b.index : null; };
  // ----- the builder: pick what to pay for, and see whether the tax covers it -----
  // Everything is shown in the money of the latest cost year, so the revenue and the things it buys are in the same prices.
  const stack = new Map((params.get('s') || '').split(',').map(x => x.split(':')).filter(x => x[0] && +x[1] > 0).map(([k, n]) => [k, Math.round(+n)]));
  let built = null;
  const stackParam = () => [...stack].map(([k, n]) => k + ':' + n).join(',');
  const big = (cur, n) => (CALC_CUR[cur] || cur + ' ') + (n >= 1e9 ? +(n / 1e9).toPrecision(n >= 1e11 ? 3 : 2) + 'bn' : n >= 1e6 ? +(n / 1e6).toPrecision(2) + 'm' : Math.round(n).toLocaleString('en'));
  const count = n => n >= 1e6 ? (+(n / 1e6).toPrecision(2)).toLocaleString('en') + ' million' : Math.round(+n.toPrecision(3)).toLocaleString('en');
  const taxText = (ds, rs) => rs.filter(r => r[1] > 0).map(([t, p]) => p >= REV_CAP ? `a cap at ${rmoney(ds, t)}` : `${+p.toFixed(2)}% above ${rmoney(ds, t)}`).join(', ');
  // The smallest scaling of the rates (up to a top rate of 10%) whose middle-case revenue reaches `need`, in the wealth year's money.
  const ratesFor = (ds, rs, need) => {
    const top = Math.max(...rs.filter(r => r[1] < REV_CAP).map(r => r[1]));
    for (let k = 1.01; top > 0 && top * k <= 10; k *= 1.01) {
      const t = rs.map(([a, p]) => [a, p < REV_CAP ? Math.ceil(p * k * 10 - 1e-9) / 10 : p]);
      if (revenueAt(ds, t, avCase()[2], growth).R >= need) return t;
    }
    return null;
  };
  const lowerFor = (ds, rs) => {
    const t = rs.map(([a, p]) => [p < REV_CAP ? a / 2 : a, p]);
    return t[0][0] >= ds.anchors[0][0] ? t : null;
  };
  const open = new Set();
  let mslug = '';
  const pickCountry = c => $$('[data-country]').forEach(b => b.setAttribute('aria-pressed', b.dataset.country === c));
  const noBuild = why => { built = null; pickCountry(cc.value); $('#bd-head').innerHTML = ''; $('#bd-five').innerHTML = ''; $('#build').innerHTML = `<p class="bd-why">${why}</p>`; };
  const builder = (ds, lo, mid, hi, rs, payers) => {
    const co = WEALTH[ds.slug]; if (!co.packages || !co.packages.length) return noBuild('No priced list for this country yet.');
    const year = Math.max(...co.packages.map(p => p.year)), P = co.prices;
    const toNow = y => P[year].index / P[y].index;
    // Year by year, in today's prices, for each case.
    const runs = REV_CASES.map(c => revYears(ds, rs.filter((r, i) => r[1] > 0 || i), c[2], growth, REV_YEARS)), o = revenueAt(ds, rs, avCase()[2], growth), me = runs[REV_CASES.indexOf(avCase())];
    const ref = o.cap ? 1 : 0, at = run => (run[ref].tax + run[ref].over) * toNow(ds.year);
    const yrs = me.map((x, i) => ({tax: x.tax * toNow(ds.year), cap: i ? x.over * toNow(ds.year) : 0}));
    const have = yrs[ref].tax + yrs[ref].cap;
    // The year a cap starts it also takes everything already above it: that belongs in year one, though it cannot pay a yearly bill.
    yrs.forEach((y, i) => { y.once = o.cap && !i ? me[0].over * toNow(ds.year) : 0; y.all = y.tax + y.cap + y.once; });
    const top = Math.max(...yrs.map(y => y.all)) || 1;
    $('#bd-five').innerHTML = `<div class="bd-five" role="img" aria-label="Revenue over ${REV_YEARS} years: ${yrs.map((y, i) => `year ${i + 1}, ${big(ds.currency, y.all)}`).join('; ')}">${yrs.map((y, i) =>
      `<div title="${y.once ? `Rates ${big(ds.currency, y.tax)}, everything already above the cap at most ${big(ds.currency, y.once)}` : y.cap ? `Rates ${big(ds.currency, y.tax)}, cap at most ${big(ds.currency, y.cap)}` : `About ${big(ds.currency, y.tax)}`}"><b>${big(ds.currency, y.all)}</b><span>${y.once ? `<i class="c" style="height:${y.once / top * 60}px"></i>` : ''}${y.cap ? `<i class="c" style="height:${y.cap / top * 60}px"></i>` : ''}<i style="height:${y.tax / top * 60}px"></i></span><em>Year ${i + 1}</em></div>`).join('')}</div>
      <p class="fine bd-who">${big(ds.currency, yrs.reduce((a, y) => a + y.all, 0))} over ${REV_YEARS} years${o.cap ? '. Lighter: what the cap takes, at most' : ''}.</p>`;
    const price = p => p.amount * toNow(p.year);
    const chosen = co.packages.filter(p => stack.get(p.id) > 0).map(p => [p, Math.min(p.max, stack.get(p.id))]);
    const spent = chosen.reduce((s, [p, n]) => s + price(p) * n, 0), left = have - spent;
    const title = (p, n) => p.title.replace('{pct}', Math.round(p.share * 100 * n));
    const whole = Math.max(have, spent) || 1;
    let verdict = `<p class="bd-v">Tap what you want. You have <b>${big(ds.currency, have)}</b> a year${o.cap ? ', from year two' : ''}.</p>`;
    let fix = null;
    if (spent && left >= 0) verdict = `<p class="bd-v"><b>Paid for.</b> ${big(ds.currency, spent)} used, <b>${big(ds.currency, left)}</b> still to spend every year.</p>`;
    if (left < 0) {
      const need = spent / toNow(ds.year), up = ratesFor(ds, rs, need), low = lowerFor(ds, rs);
      fix = up || low;
      verdict = `<p class="bd-v bd-short"><b>${big(ds.currency, -left)} short.</b> ${up ? `${esc(taxText(ds, up))} would cover it.` : 'No top rate up to 10% covers it on this threshold.'}</p>`
        + (up ? `<button type="button" class="btn" data-fix>Raise the tax to pay for it</button>` : low ? `<button type="button" class="btn" data-fix>Tax from ${esc(rmoney(ds, low[0][0]))} instead</button>` : '');
    }
    built = {fix, ds};
    pickCountry(ds.currency);
    $('#bd-head').innerHTML = `<p class="bd-sum"><b>${big(ds.currency, o.cap ? yrs[0].all : have)}</b> ${o.cap ? (av === 'flat' ? 'in year one' : 'in year one, at most') : 'the first year'}</p>${o.cap ? `<p class="bd-once">Then about <b>${big(ds.currency, have)}</b> a year, which is what the cards are priced against.</p>` : ''}
      <p class="fine bd-who">From about ${esc(about(payers))} ${UNITS[ds.unit]}. From ${big(ds.currency, Math.min(...runs.map(at)))} if avoidance rises with the rate to ${big(ds.currency, Math.max(...runs.map(at)))} with no avoidance.</p>`;
    const card = p => {
      const n = Math.min(p.max, stack.get(p.id) || 0), m = Math.max(n, 1), units = p.base * p.share * m, shown = open.has(p.id);
      const detail = p.detail ? p.detail : p.share >= 1 ? `All ${count(p.base)} pupils, every school day` : p.each && p.unit ? `${count(units)} ${p.unit}, on top of ${count(p.base)}` : p.each ? `For all ${count(p.base)} pupils` : `On top of ${big(ds.currency, p.base)} a year today`;
      return `<li class="${n ? 'on' : ''}">
        <button type="button" class="bd-tap" data-toggle="${esc(p.id)}" aria-pressed="${n > 0}" title="${esc(detail)}"><b>${big(ds.currency, price(p) * m)}</b><span>${esc(title(p, m))}</span></button>
        <button type="button" class="bd-i" data-info="${esc(p.id)}" aria-expanded="${shown}" aria-label="About: ${esc(title(p, m))}" title="${esc(detail)}">i</button>
        ${n && p.max > 1 ? `<span class="bd-ctl"><button type="button" data-less="${esc(p.id)}" aria-label="Less">−</button><span>×${n}</span><button type="button" data-more="${esc(p.id)}" aria-label="More"${n >= p.max ? ' disabled' : ''}>+</button></span>` : ''}
        ${shown ? `<span class="bd-detail">${esc(detail)}. <a href="#cost-method">Source</a></span>` : ''}</li>`;
    };
    $('#build').innerHTML = `${verdict}
      <div class="bd-bar" role="img" aria-label="${big(ds.currency, spent)} of ${big(ds.currency, have)} used">${chosen.map(([p, n]) => `<span style="width:${price(p) * n / whole * 100}%" title="${esc(title(p, n))}"></span>`).join('')}${left < 0 ? `<i style="left:${have / whole * 100}%"></i>` : ''}</div>
      ${[...new Set(co.packages.map(p => p.kind))].map(kind => `<h2 class="bd-kind">${esc(kind)}</h2><ul class="bd-cards">${co.packages.filter(p => p.kind === kind).map(card).join('')}</ul>`).join('')}
      <p class="fine bd-note">Yearly costs in ${year} prices${ds.slug === 'united-kingdom' ? '; school and NHS figures are for England' : ''}. <a href="#cost-method">Sources</a></p>`;
    if (mslug !== ds.slug) { mslug = ds.slug; renderMethod(); }
  };
  const revBox = rs => {
    const box = $('#c-rev');
    if (!WEALTH) { box.hidden = true; return; }
    const cands = allDatasets().filter(d => d.currency === cc.value);
    box.hidden = false;
    if (!cands.length) {
      const have = Object.values(WEALTH).map(c => `${esc(c.name)} (${esc(CALC_CUR[c.currency] || c.currency)})`).join(' and ');
      box.innerHTML = `<h2 class="calc-h" style="margin-top:0">What this could raise for a country</h2><p class="fine" style="margin:0">No estimate for this currency. We give one only where the wealth distribution is documented and sourced, and so far that is ${have}. <a href="#revenue-method">How the estimate is made</a></p>`;
      window.WTS_REVENUE = null; return noBuild('Choose a country to start building.');
    }
    const first = (rs.find(r => r[1] > 0) || rs[0])[0];
    const covers = cands.filter(d => d.anchors[0][0] <= first).sort((a, b) => b.year - a.year);
    let ds = cands.find(d => d.id === dsSel);
    if (!ds || ds.anchors[0][0] > first && covers.length) ds = covers[0] || cands.slice().sort((a, b) => a.anchors[0][0] - b.anchors[0][0])[0];
    const pick = cands.length > 1 ? `<label class="fine rv-pick">Wealth data <select class="field" id="rv-ds">${cands.map(d => `<option value="${esc(d.id)}"${d.id === ds.id ? ' selected' : ''}>${esc(d.country)}, ${d.year}: ${esc(d.label.split(' (')[0])}</option>`).join('')}</select></label>` : '';
    const head = `<h2 class="calc-h" style="margin-top:0">What this could raise for the ${esc(ds.country)}</h2>`;
    const res = REV_CASES.map(([k, l, e]) => [k, l, e, revenueAt(ds, rs, e, growth)]);
    const r0 = res[0][3];
    if (r0.none) { box.innerHTML = head + `<p class="fine" style="margin:0">Set a rate above 0% to see an estimate.</p>`; window.WTS_REVENUE = null; return noBuild('Set a rate above 0% to start building.'); }
    if (r0.below) {
      box.innerHTML = head + `<p style="margin:0 0 8px">No estimate for a first threshold of ${esc(rmoney(ds, first))}. Our sourced wealth data for ${ds.year} start at ${esc(rmoney(ds, r0.below))}, and we do not guess below the data.</p>${pick}<p class="fine" style="margin:8px 0 0"><a href="#revenue-method">How the estimate is made</a></p>`;
      window.WTS_REVENUE = null; return noBuild('Raise the first threshold: our wealth data do not go that low.');
    }
    const all = res.map(x => x[3].R), lo = Math.min(...all), hi = Math.max(...all), sel = REV_CASES.indexOf(avCase()), mid = all[sel], u = UNITS[ds.unit];
    const warn = [];
    if (r0.extShare > 0.005) warn.push(`${Math.round(r0.extShare * 100)}% of the no-response figure comes from brackets above ${rmoney(ds, ds.anchors[ds.anchors.length - 1][0])}, beyond our last sourced figure. That part is extended from the trend and is the least certain.`);
    else if (r0.payersOut) warn.push(`The count of payers is extended beyond our last sourced figure.`);
    box.innerHTML = `${head}
      <div class="calc-stats rv-stats"><div><span class="kicker">Per year, full range</span><b>${esc(rmoney(ds, lo))} to ${esc(rmoney(ds, hi))}</b></div>
        <div><span class="kicker">${esc(avCase()[1])}</span><b>${esc(rmoney(ds, mid))}</b></div>
        <div><span class="kicker">Pay the tax</span><b>about ${esc(about(r0.payers))}</b>${u} above ${esc(rmoney(ds, r0.from))}</div></div>
      <div class="calc-tw"><table class="calc-t rv-t"><thead><tr><th scope="col">Case</th><th scope="col">Per year</th><th scope="col">Share of GDP</th></tr></thead><tbody>${res.map(([k, l, e, r]) =>
        `<tr${k === av ? ' class="you"' : ''}><th scope="row">${l}<span class="fine"> · ${REV_CASES.find(c => c[0] === k)[3]}</span></th><td>${esc(rmoney(ds, r.R))}</td><td>${share(r.R, ds)}</td></tr>`).join('')}</tbody></table></div>
      <p class="rv-est"><b>This is an estimate, not a forecast.</b> It is arithmetic on a published wealth distribution (${esc(ds.label.split(' (')[0])}): wealth as it was in ${ds.year}, in ${ds.year} money, against GDP of ${ds.gdp_year}. Nothing is projected forward and the cost of collecting the tax is not deducted. <a href="#revenue-method">How it is made and how it compares with published estimates</a></p>
      ${warn.map(w => `<p class="calc-err rv-warn" style="margin-top:8px">${esc(w)}</p>`).join('')}${pick}
      <details class="rv-det"><summary>What is counted and what is left out</summary><p class="fine"><b>Counted:</b> ${esc(ds.includes)}</p><p class="fine"><b>Left out:</b> ${esc(ds.excludes)}</p><p class="fine">Source: <a href="${esc(ds.url)}" rel="noopener">${esc(ds.label.split(' (')[0])}</a>. ${esc(ds.note)}</p></details>`;
    builder(ds, lo, mid, hi, rs, r0.payers);
    if (r0.cap) $('#bd-head').insertAdjacentHTML('beforeend', `<p class="bd-once"><b>Cap at ${esc(rmoney(ds, r0.cap))}:</b> everything above it is taken in year one, and again each year as fortunes grow past it.</p>`);
    if (warn.length) $('#bd-head').insertAdjacentHTML('beforeend', `<p class="fine bd-who">Part of this figure rests on extending our wealth data. See the estimate in detail below.</p>`);
    // One yearly figure per case, in the dataset's currency: what a later comparison with national costs (teachers, nurses, hospital beds) reads.
    window.WTS_REVENUE = {country: ds.slug, dataset: ds.id, currency: ds.currency, wealth_year: ds.year, unit: ds.unit, payers: r0.payers, rows: rs,
      per_year: {none: hi, chosen: mid, low: lo}, share_of_gdp: {none: hi / ds.gdp, chosen: mid / ds.gdp, low: lo / ds.gdp}, gdp: ds.gdp, gdp_year: ds.gdp_year, extrapolated_share: r0.extShare,
      pays_for: (WEALTH[ds.slug].costs || []).map(c => { const a = WEALTH[ds.slug].prices[c.year], b = WEALTH[ds.slug].prices[ds.year]; const f = r => a && b ? Math.max(0, r * a.index / b.index) / c.cost : null; return {id: c.id, label: c.label, cost: c.cost, cost_year: c.year, units: {none: f(hi), mid: f(mid), low: f(lo)}}; })};
    box.dataset.revenue = JSON.stringify(window.WTS_REVENUE);
  };

  // The method, in plain words, with each published estimate next to ours (computed here, from the same model and data).
  const reveal = hash => {
    const t = document.getElementById(hash.slice(1)); if (!t) return;
    $('#c-src').open = true; t.scrollIntoView();
  };
  const renderMethod = () => {
    const sec = $('#revenue-method'), all = allDatasets().filter(d => d.slug === mslug);
    const dsl = all.map(d => `<li><b>${esc(d.country)}, ${d.year}.</b> <a href="${esc(d.url)}" rel="noopener">${esc(d.label)}</a>. Unit: ${UNITS[d.unit]}. ${d.anchors.length} sourced points, from ${esc(rmoney(d, d.anchors[0][0]))} up. <i>Method:</i> ${esc(d.method)}</li>`).join('');
    const inc = all.map(d => `<li><b>${esc(d.country)}, ${d.year}.</b> Counted: ${esc(d.includes)} Left out: ${esc(d.excludes)}</li>`).join('');
    const rowsHtml = all.flatMap(d => d.checks.map(c => {
      const o = revenueAt(d, c.rows, c.e);
      const ours = o.R, diff = ours / c.revenue - 1;
      return `<tr><th scope="row"><a href="${esc(c.url)}" rel="noopener">${esc(c.label)}</a><span class="fine"> · ${esc(c.ref)} · ${esc(d.country)} data of ${d.year}</span></th><td>${esc(rmoney(d, c.revenue))}</td><td>${o.R == null ? 'n/a' : esc(rmoney(d, ours))}</td><td>${o.R == null ? '' : (diff >= 0 ? '+' : '−') + Math.abs(Math.round(diff * 100)) + '%'}</td><td class="rv-why">${esc(c.assumption)} ${esc(c.gap)}</td></tr>`;
    })).join('');
    sec.innerHTML = `<h2 id="rm-h">How the revenue estimate is made</h2>
    <p class="lede">A wealth tax on the very rich raises real money, and this page shows how much by simple sums on published data. It is an estimate of what the tax would collect in a year on wealth as it was when the data were collected. It is not a forecast of the economy.</p>
    <h3>1. Where the numbers come from</h3>
    <p>For each country we use a count of how many people hold more than a given amount, and how much wealth they hold above it, from a published study. Every figure has its table or page in the register's data files (<code>data/&lt;country&gt;/wealth.csv</code>), where the exact source and any arithmetic we did is written beside it. A country without such sourced data gets no estimate.</p>
    <ul>${dsl || '<li>Pick a country above to see its sources.</li>'}</ul>
    <h3>2. From a few published points to any threshold</h3>
    <p>A study gives wealth above a handful of lines, such as £1 million, £2 million and £5 million. Between two published points we join them with a straight line on a log scale, the shape that wealth at the top follows (a Pareto tail). Revenue is then each bracket's rate step times the wealth above its threshold, added up. Below the lowest published point we give no estimate. Above the highest we extend the last stretch and tell you how much of the figure depends on it.</p>
    <h3>3. What the rich do in response: the range</h3>
    <p>People can move, hide or give away wealth, or value it low. How much they manage depends on how the tax is written and enforced, so you can choose. <b>Loopholes closed</b>, the default: 10% of the tax is lost whatever the rate. This is for a tax on all assets, with values reported by banks and registries and a charge that follows people who leave; <a href="https://taxobservatory.world//www-site/uploads/2026/07/Taxing-Extreme-Wealth-in-the-United-Kingdom-Revenue-Estimates-for-a-2-Minimum-Tax-on-Ultra-High-Net-Worth-Households.pdf" rel="noopener">Tippet and Zucman (2026)</a> assume it for a 2% tax that stays due for ten years after a move abroad. <b>Avoidance rises with the rate</b>: declared wealth falls by about 7% for each 1% of average rate, the lower end of the 7% to 17% that <a href="https://warwick.ac.uk/fac/soc/economics/research/workingpapers/2021/twerp_1369_-_advani.pdf" rel="noopener">Advani and colleagues</a> report for a well-designed tax on all assets. It compounds (wealth × e<sup>−response × average rate</sup>), so it never exceeds the fortune. <b>No avoidance</b> is the ceiling.</p>
    <h3>4. What counts as wealth</h3>
    <ul>${inc}</ul>
    <h3>5. How it compares with published estimates</h3>
    <p>We run each published scheme through the model with the response that study assumed, and show both numbers. Where ours differs, the last column says why. Differences come from the data (an older year, a different survey), from how the study treated avoidance, and from reading a scheme's rates; they are not hidden.</p>
    <div class="calc-tw"><table class="calc-t rv-check"><thead><tr><th scope="col">Published estimate</th><th scope="col">Published, per year</th><th scope="col">Ours, same assumption</th><th scope="col">Difference</th><th scope="col">Assumption and gap</th></tr></thead><tbody>${rowsHtml || '<tr><td colspan="5">Loading…</td></tr>'}</tbody></table></div>
    <p class="fine">Figures are in each study's own currency and year. Where a source quotes a ten-year total we compare a single year, because that is what the model produces.</p>
    <h3>6. Five years</h3>
    <p>The chart under the figure follows the same fortunes for five years. Each year they pay the tax, what is left grows, and they pay again. The default growth, 7.5% a year after inflation, is the pre-tax return to the wealth of the very rich over four decades in <a href="https://gabriel-zucman.eu/files/report-g20.pdf" rel="noopener">Gabriel Zucman's report to the G20 (June 2024)</a>. Smaller fortunes have usually grown more slowly, so change the figure to see what difference it makes. The avoidance you chose applies every year. A cap takes everything above it in year one, then each year what has grown past it. With loopholes closed, 10% is lost from that too; in the other cases no response is applied to the cap, so read it as an upper bound. The cards are priced against the yearly figure from year two, because a one-off cannot pay a yearly bill. Figures are in today's prices. Fortunes below the first published point of the data are not followed.</p>
    <h3>7. What it leaves out</h3>
    <p>Growth in wealth between the data year and today, so older data understate what the tax would raise today. The cost of collecting the tax. Any effect on investment, growth or other taxes. Valuation disputes beyond what each study allowed for. These are choices of a simple model, with the assumptions on the page, so that anyone can check the arithmetic. If you find a number that is wrong or a better source, <a href="/feedback">tell us</a>.</p>`;
    const withCosts = Object.entries(WEALTH || {}).filter(([k, c]) => k === mslug && c.costs && c.costs.length);
    if (withCosts.length) sec.insertAdjacentHTML('beforeend', `<div id="cost-method"><h2 style="margin-top:44px">What the money could pay for: how the comparison is made</h2>
    <p class="lede">The calculator prices things a reader can pick, such as more teachers or nurses, at what they cost in the same country, against today's totals. It shows the scale of the money. It is not a spending plan, and not a forecast: the tax would have to be passed, collected and spent, and every item below is a bill that comes back each year.</p>
    <ul><li><b>Costs.</b> Each cost has its year, its currency, what it includes and leaves out, and its source below. Where we worked it out from published parts (for example pay plus the employer's pension and National Insurance), the formula is shown. Where no official source could be read, the item is left out, and a country with no sourced costs gets no comparison.</li>
    <li><b>Same year's prices.</b> The revenue is in the money of the wealth data's year; each cost is in its own year. We multiply the revenue by the official GDP deflator of the cost's year divided by that of the wealth year, so both are in the same prices.</li>
    <li><b>The sum.</b> One step costs today's total × the step (for example 10%) × the cost of one. We set that against the revenue with the avoidance you chose. When the list costs more, the button raises every rate by the same factor until it fits. The arithmetic runs in your browser on the numbers in the tables below.</li>
    <li><b>What it leaves out.</b> Costs vary across the country and with the size of a programme, and a very large programme would not cost the average. The numbers are rounded.</li></ul>
    ${withCosts.map(([slug, c]) => `<h3>${esc(c.name)}</h3>
    <div class="calc-tw"><table class="calc-t rv-check"><thead><tr><th scope="col">Item</th><th scope="col">Cost of one</th><th scope="col">What it includes and leaves out</th><th scope="col">Source</th></tr></thead><tbody>${c.costs.map(k => `<tr id="cost-${esc(k.id)}"><th scope="row">${esc(k.label[0].toUpperCase() + k.label.slice(1))}<span class="fine"> · ${esc(k.unit)}</span></th><td>${esc(costMoney(k, k.cost))}<span class="fine"> · ${esc(k.period)}</span></td><td class="rv-why"><b>Includes:</b> ${esc(k.includes)} <b>Leaves out:</b> ${esc(k.excludes)}${k.derived ? ` <b>Worked out:</b> ${esc(k.formula)}.` : ''} ${esc(k.note)}</td><td class="rv-why"><a href="${esc(k.url)}" rel="noopener">${esc(k.ref)}</a>${k.others.map(o => `<br><a href="${esc(o[1])}" rel="noopener">${esc(o[0])}</a>`).join('')}</td></tr>`).join('')}</tbody></table></div>
    ${c.packages && c.packages.length ? `<p class="fine">Today's totals behind the builder: ${c.packages.map(k => `${esc(k.title.replace('{pct}', Math.round(k.share * 100)))}: <a href="${esc(k.url)}" rel="noopener">${esc(k.ref)}</a> (${esc(k.when)}). ${esc(k.note)}`).join(' ')}</p>` : ''}
    <p class="fine">Price index (${esc(Object.values(c.prices)[0].base)}): ${Object.entries(c.prices).map(([y, p]) => `${y}: ${p.index}${p.derived ? ' (derived)' : ''}`).join(', ')}. <a href="${esc(Object.values(c.prices)[0].url)}" rel="noopener">${esc(Object.values(c.prices)[0].measure.split(',')[0])}</a>.</p>`).join('')}
    </div>`);
    if (/^#(revenue-method|cost-)/.test(location.hash)) reveal(location.hash);
  };

  // Bracket rows: built once per change in the number of rows; typing only recalculates.
  const drawRows = () => {
    cb.innerHTML = `<div class="calc-row calc-head" aria-hidden="true"><span>Over</span><span>Rate %</span><span></span></div>` + rows.map((r, i) => `
      <div class="calc-row"><input class="field num" data-k="t" inputmode="decimal" autocomplete="off" aria-label="Bracket ${i + 1}: wealth over" value="${esc(r[0].toLocaleString('en', {maximumFractionDigits: 2}))}">
        <input class="field num" data-k="r" inputmode="decimal" autocomplete="off" aria-label="Bracket ${i + 1}: rate in percent" value="${esc(r[1])}">
        <button type="button" class="btn sm ghost" data-del="${i}" aria-label="Remove bracket ${i + 1}"${rows.length < 2 ? ' disabled' : ''}>Remove</button></div>`).join('');
  };
  // Reads the table, returns {rows, error}; marks bad fields.
  const readRows = () => {
    const out = []; let bad = '';
    $$('.calc-row:not(.calc-head)', cb).forEach((tr, i) => {
      const t = tr.querySelector('[data-k=t]'), r = tr.querySelector('[data-k=r]');
      const tv = parseAmount(t.value), rv = /^\d*\.?\d+$/.test(r.value.trim().replace(',', '.')) ? Number(r.value.trim().replace(',', '.')) : NaN;
      const prev = out.length ? out[out.length - 1][0] : -1;
      const tb = !(tv >= 0) ? 'Bracket ' + (i + 1) + ': the threshold must be a number (15m, 2bn or 10,000,000).' : tv <= prev ? 'Bracket ' + (i + 1) + ': thresholds must go up, each above the one before.' : '';
      const rb = !(rv >= 0 && rv <= 100) ? 'Bracket ' + (i + 1) + ': the rate must be a number from 0 to 100.' : '';
      t.setAttribute('aria-invalid', tb ? 'true' : 'false'); r.setAttribute('aria-invalid', rb ? 'true' : 'false');
      const pc = out.length && out[out.length - 1][1] >= REV_CAP ? 'Bracket ' + (i + 1) + ': a rate of 100% is a cap, so nothing can come above it.' : '';
      if (pc) t.setAttribute('aria-invalid', 'true');
      bad = bad || tb || rb || pc;
      out.push([tv, rv]);
    });
    return {rows: out, error: bad};
  };

  const sample = (rs, md) => {
    const pts = [];
    for (let i = 0; i <= 200; i++) { const w = Math.pow(10, 6 + 5 * i / 200); pts.push([w, calcTax(rs, md, w) / w * 100]); }
    for (const [t] of rs) if (t > CALC_MIN && t < CALC_MAX) { pts.push([t, calcTax(rs, md, t) / t * 100], [t * 1.00001, calcTax(rs, md, t * 1.00001) / (t * 1.00001) * 100]); }
    return pts.sort((a, b) => a[0] - b[0]);
  };
  const chart = (rs, md, w, eff) => {
    const W = 420, H = 290, L = 46, R = 14, T = 18, B = 40, pw = W - L - R, ph = H - T - B;
    const capAt = (rs.find(r => r[1] >= REV_CAP) || [Infinity])[0];
    const all = sample(rs, md), pts = all.filter(p => p[0] <= capAt), mx = Math.max(0.5, ...pts.map(p => p[1]), w <= capAt ? eff : 0);
    const ymax = [1, 2, 4, 8, 12, 20, 40, 100].find(v => v >= mx * 1.1) || 100;
    const X = v => L + pw * (Math.log10(Math.min(CALC_MAX, Math.max(CALC_MIN, v))) - 6) / 5, Y = v => T + ph * (1 - v / ymax);
    const d = pts.map((p, i) => (i ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('');
    const xs = [[1e6, '1M'], [1e7, '10M'], [1e8, '100M'], [1e9, '1bn'], [1e10, '10bn'], [1e11, '100bn']];
    const yt = [0, 1, 2, 3, 4].map(i => ymax * i / 4), yl = v => (+v.toFixed(v >= 1 ? 1 : 2)) + '%';
    const mxp = X(w), myp = Y(Math.min(eff, ymax)), right = mxp > W * 0.6, below = myp < T + 26;
    return `<svg class="calc-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Chart: share of total wealth paid as tax, from 0% at 1 million to ${calcPct(pts[pts.length - 1][1])}% at 100 billion${capAt < CALC_MAX ? ', capped' : ''}. Your fortune of ${esc(money(w))} pays ${calcPct(eff)}%.">
      ${yt.map(v => `<line class="cg" x1="${L}" x2="${W - R}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/><text class="ct" x="${L - 6}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end">${yl(v)}</text>`).join('')}
      ${xs.map(([v, l]) => `<line class="cg" x1="${X(v).toFixed(1)}" x2="${X(v).toFixed(1)}" y1="${T}" y2="${T + ph}"/><text class="ct" x="${X(v).toFixed(1)}" y="${H - B + 18}" text-anchor="${v === 1e11 ? 'end' : 'middle'}">${l}</text>`).join('')}
      <text class="ct" x="${L + pw / 2}" y="${H - 4}" text-anchor="middle">Net wealth (log scale)</text>
      ${capAt < CALC_MAX ? `<rect class="ccap" x="${X(capAt).toFixed(1)}" y="${T}" width="${(L + pw - X(capAt)).toFixed(1)}" height="${ph}"/><text class="ct cy" x="${((X(capAt) + L + pw) / 2).toFixed(1)}" y="${T + 16}" text-anchor="middle">Cap</text>` : ''}
      <path class="cl" d="${d}"/>
      <line class="cm" x1="${mxp.toFixed(1)}" x2="${mxp.toFixed(1)}" y1="${T}" y2="${T + ph}"/>
      <circle class="cd" cx="${mxp.toFixed(1)}" cy="${myp.toFixed(1)}" r="5"/>
      <text class="ct cy" x="${(mxp + (right ? -9 : 9)).toFixed(1)}" y="${(below ? myp + 20 : myp - 10).toFixed(1)}" text-anchor="${right ? 'end' : 'start'}">You: ${calcPct(eff)}%</text></svg>`;
  };

  let okRows = rows, lastWealth = wealth;
  const update = (src) => {
    const {rows: rs, error} = readRows();
    const wv = parseAmount(cw.value);
    const wBad = !(wv >= 0 && wv <= 1e15) ? 'Net wealth must be a number, for example 15m or 2,000,000,000.' : '';
    err.textContent = wBad || error;
    cw.setAttribute('aria-invalid', wBad ? 'true' : 'false');
    const res = $('#c-res'), ex = $('#c-ex'), ch = $('#c-chart');
    if (wBad || error) { res.innerHTML = `<p class="fine">Fix the highlighted field to see the result.</p>`; ex.innerHTML = ch.innerHTML = ''; $('#c-rev').hidden = true; return; }
    okRows = rs; wealth = wv;
    revBox(rs);
    if (src !== 'slider') cs.value = toSlider(wealth);
    cs.setAttribute('aria-valuetext', money(wealth));
    const tax = calcTax(rs, mode, wealth), eff = wealth ? tax / wealth * 100 : 0, marg = calcMarginal(rs, wealth);
    const first = rs[0][0];
    const capAt = (rs.find(r => r[1] >= REV_CAP) || [Infinity])[0];
    const line = wealth > capAt ? `A fortune of ${money(wealth)} is over the cap: it pays ${money(tax)} the first year and keeps ${money(wealth - tax)}.` : tax === 0 ? (wealth > first ? 'This bracket has a 0% rate here, so nothing is due.' : `A fortune of ${money(wealth)} is below the first threshold of ${money(first)} and pays nothing.`)
      : `A fortune of ${money(wealth)} pays ${money(tax)} a year, ${calcPct(eff)}% of everything it owns.`;
    res.innerHTML = `<p class="bd-you">${esc(line)}${tax && wealth <= capAt ? ` Marginal rate ${+marg.toFixed(2)}%.` : ''}</p>`;
    const base = [0.9, 1.01, 1.5, 5, 100].map(f => +(first * f).toPrecision(3));
    const exs = [['Your wealth', wealth]].concat(base.map(v => [calcShort(v), v]));
    ex.innerHTML = `<table class="calc-t"><thead><tr><th scope="col">Net wealth</th><th scope="col">Tax per year</th><th scope="col">Share of wealth</th></tr></thead><tbody>${exs.map(([l, v], i) => {
      const t = calcTax(rs, mode, v); return `<tr${i ? '' : ' class="you"'}><th scope="row">${i ? '' : 'Yours '}${esc(moneyShort(v))}</th><td>${esc(money(t))}</td><td>${v ? calcPct(t / v * 100) : '0'}%</td></tr>`; }).join('')}</tbody></table>`;
    ch.innerHTML = chart(rs, mode, wealth, eff);
    // The address holds the state, so the result can be shared.
    const q = new URLSearchParams({w: String(Math.round(wealth * 100) / 100), b: rs.map(r => r[0] + ':' + r[1]).join(','), c: urlCur()});
    if (stack.size) q.set('s', stackParam());
    if (growth !== REV_GROWTH) q.set('g', String(growth));
    if (av !== 'flat') q.set('a', av);
    history.replaceState(null, '', '/calculator?' + q.toString().replace(/%3A/g, ':').replace(/%2C/g, ',') + location.hash);
    $('#c-share').href = location.pathname + location.search;
    const hit = CALC_PRESETS.find(x => JSON.stringify(x.rows) === JSON.stringify(rs)); $('#cp').value = hit ? hit.id : '';
    if (!hit) $('#cp-note').textContent = '';
  };

  const load = r => { rows = r.map(x => x.slice()); drawRows(); update(); };
  cw.value = wealth.toLocaleString('en', {maximumFractionDigits: 2});
  cs.value = toSlider(wealth);
  setCur(cur);
  drawRows(); update();

  $('#c-app').addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (a) { e.preventDefault(); reveal(a.getAttribute('href')); return; }
    const b = e.target.closest('button'); if (!b) return;
    const d = b.dataset;
    if (d.country) {
      const p = CALC_PRESETS.find(x => x.id === (d.country === 'GBP' ? 'gb-tj' : 'us'));
      stack.clear(); open.clear(); dsSel = ''; setCur(d.country); load(p ? p.rows : [[10e6, 2]]);
      return;
    }
    const key = ['toggle', 'more', 'less', 'info'].find(k => d[k]);
    if (key) {
      const id = d[key], n = stack.get(id) || 0;
      if (key === 'info') { if (open.has(id)) open.delete(id); else open.add(id); }
      else {
        const next = key === 'toggle' ? (n ? 0 : 1) : n + (key === 'more' ? 1 : -1);
        if (next > 0) stack.set(id, next); else stack.delete(id);
      }
      update();
      const again = $(`#build [data-${key}="${id}"]`) || $(`#build [data-toggle="${id}"]`); if (again) again.focus({preventScroll: true});
    } else if ('fix' in d && built && built.fix) load(built.fix);
  });

  renderMethod();
  getJSON('/data/wealth.json').then(w => { WEALTH = w; renderMethod(); update(); }).catch(() => { $('#revenue-method').innerHTML = ''; });
  $('#c-rev').addEventListener('change', e => { if (e.target.id === 'rv-ds') { dsSel = e.target.value; update(); } });
  cw.addEventListener('input', () => update());
  cw.addEventListener('change', () => { const v = parseAmount(cw.value); if (v >= 0) cw.value = v.toLocaleString('en', {maximumFractionDigits: 2}); });
  cs.addEventListener('input', () => { cw.value = fromSlider(+cs.value).toLocaleString('en'); update('slider'); });
  cc.addEventListener('change', () => { $('#co-wrap').hidden = cc.value !== 'OTHER'; if (cc.value === 'OTHER') co.focus(); update(); });
  co.addEventListener('input', () => update());
  $('#cav').addEventListener('change', e => { av = e.target.value; update(); });
  $('#cg').addEventListener('input', e => { const v = Number(e.target.value.trim().replace(',', '.')); if (e.target.value.trim() && v >= -10 && v <= 20) { growth = v; update(); } });
  cb.addEventListener('input', () => update());
  cb.addEventListener('change', e => { const v = parseAmount(e.target.value); if (e.target.dataset.k === 't' && v >= 0) e.target.value = v.toLocaleString('en', {maximumFractionDigits: 2}); });
  cb.addEventListener('click', e => {
    const b = e.target.closest('[data-del]'); if (!b || rows.length < 2) return;
    const cur2 = readRows().rows.map(r => r.map(x => isNaN(x) ? 0 : x)); cur2.splice(+b.dataset.del, 1); rows = cur2; drawRows(); update();
    ($('.calc-row [data-k=t]', cb) || cw).focus();
  });
  $('#c-add').addEventListener('click', () => {
    const {rows: rs} = readRows(), last = rs[rs.length - 1] || [0, 0], t = isNaN(last[0]) ? 0 : last[0];
    rows = rs.map(r => r.map(x => isNaN(x) ? 0 : x));
    if (last[1] >= REV_CAP) { // a cap stays on top: the new bracket goes under it
      const under = rows[rows.length - 2];
      rows.splice(rows.length - 1, 0, [+(under ? Math.sqrt(under[0] * t) : t / 5).toPrecision(2), under ? Math.min(99, under[1] + 1) : 1]);
    } else rows.push([t ? t * 5 : 1e6, isNaN(last[1]) ? 1 : Math.min(100, last[1] + 1)]);
    drawRows(); update();
    const ins = $$('.calc-row [data-k=t]', cb); ins[ins.length - 1].focus();
  });
  $('#cp').addEventListener('change', e => {
    const p = CALC_PRESETS.find(x => x.id === e.target.value); if (!p) return;
    // A fortune of three times the first threshold, so the result is not zero in a currency or at a scale the reader did not choose.
    cw.value = (+(p.rows[0][0] * 3).toPrecision(2)).toLocaleString('en');
    setCur(p.cur); load(p.rows);
    $('#cp-note').innerHTML = `${esc(p.note)} Source: <a href="/resources/${esc(p.src[0])}">${esc(p.src[1])}</a>`;
  });
}

// ---------- feedback and bug reports ----------
function feedbackPage(params) {
  setTitle('Feedback and bug reports');
  const bug = params.get('kind') === 'bug';
  const from = params.get('page') || (document.referrer && new URL(document.referrer).origin === location.origin ? new URL(document.referrer).pathname : '');
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Feedback</div><h1>Tell us what <em>to fix or improve.</em></h1>
    <p class="lede" style="margin-top:18px">Something broken, confusing or missing? An idea for the site? Write it here. No account needed.</p></div>
  <div class="wrap two" style="margin-top:36px">
    <form class="suggest" id="feedback-form" novalidate>
      <fieldset class="kinds"><legend>What is it?</legend>
        <label><input type="radio" name="kind" value="feedback"${bug ? '' : ' checked'}> Feedback or an idea</label>
        <label><input type="radio" name="kind" value="bug"${bug ? ' checked' : ''}> A bug</label>
      </fieldset>
      <label><span>Your message <b>*</b></span><textarea class="field" name="message" rows="7" required maxlength="4000" id="fb-message"></textarea></label>
      <label><span>Which page?</span><input class="field" name="page" maxlength="300" value="${esc(from)}" placeholder="For example /united-kingdom or /united-states/A0730" autocomplete="off"></label>
      <label><span>Email, if you would like a reply</span><input class="field" name="contact" type="email" maxlength="200" placeholder="Optional" autocomplete="off"><small>Only used to answer you about this message.</small></label>
      <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="suggest-foot"><button class="btn" type="submit" id="fb-send">Send</button><span class="sg-msg" id="fb-msg" role="status"></span></div>
      <p class="fine">We don't ask who you are. To stop spam we keep a scrambled code of your connection that changes every day and can't be traced back to you. For a bug we also keep your browser's name and version, to reproduce it.</p>
    </form>
    <aside class="aside-card"><h3>Other ways</h3>
      <p>Prefer to talk it through? Join the Discord.</p>
      <p><a class="btn sm" href="${DISCORD}" target="_blank" rel="noopener">Join the Discord ↗</a></p>
      <p style="margin-top:18px">Found a mistake in a person's entry? Use the report form.</p>
      <p><a class="btn sm ghost" href="${reportUrl()}">Report a mistake →</a></p>
      <p class="fine" style="margin-top:18px">Know a supporter we are missing? <a href="/contribute#suggest">Suggest a supporter</a>.</p></aside>
  </div>`;
  const form = $('#feedback-form'), msg = $('#fb-msg'), send = $('#fb-send'), text = $('#fb-message');
  const hint = () => {
    text.placeholder = form.kind.value === 'bug'
      ? 'What happened, what did you expect, and what did you click? Your device and browser help too.'
      : 'What would make the site better?';
  };
  form.addEventListener('change', hint); hint();
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.message.trim().length < 5) { msg.textContent = 'Please write a few words.'; msg.className = 'sg-msg err'; return; }
    send.disabled = true; msg.textContent = 'Sending…'; msg.className = 'sg-msg';
    try {
      const r = await fetch('/api/feedback', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(data)});
      const out = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(out.error || 'Could not send it. Please try again, or post it on Discord.');
      form.innerHTML = `<div class="sg-done"><h2>Thank you.</h2><p>${data.kind === 'bug' ? "We'll look into it." : 'We read every message.'}</p>
        <p style="margin-top:18px"><a class="btn" href="/">Back to the register</a></p></div>`;
    } catch (err) {
      msg.textContent = err.message; msg.className = 'sg-msg err'; send.disabled = false;
    }
  });
}

// ---------- the knowledge test and its certificate ----------
async function quizPage() {
  setTitle('The wealth tax knowledge test');
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Knowledge test</div><h1>Know the case. <em>Earn the certificate.</em></h1>
    <p class="lede" style="margin-top:18px">Twenty questions drawn at random from the arguments on this site. It is open book: read the <a href="/arguments">arguments</a> first, then answer. Get 16 right and you can claim a certificate with your name on it. Anyone can take it, and it is the first step to volunteering.</p></div>
  <div class="wrap two" style="margin-top:36px">
    <div id="quiz-box"><p><button class="btn" id="quiz-go">Start the test</button></p>
      <p class="fine" style="margin-top:14px">It takes 10 to 15 minutes. There is no account and no email. Nothing is stored unless you claim a certificate.</p></div>
    <aside class="aside-card"><h3>How it works</h3>
      <p>Each question links to the argument page that settles it. After you submit you see every answer, so a failed attempt still teaches you the case. Try again as often as you like.</p>
      <p style="margin-top:12px">The certificate is issued by Wealth Tax Supporters. It shows you know the arguments; it is not an accredited qualification.</p>
      <p style="margin-top:12px"><a class="btn sm ghost" href="/arguments">Read the arguments →</a></p></aside>
  </div>`;
  const box = $('#quiz-box');
  $('#quiz-go').addEventListener('click', () => runQuiz(box));
}

async function runQuiz(box) {
  box.innerHTML = '<p class="fine">Loading the questions…</p>';
  let t;
  try { const r = await fetch('/api/quiz/start'); t = await r.json(); if (!r.ok) throw new Error(t.error || 'Could not load the test.'); }
  catch (err) { box.innerHTML = `<p class="sg-msg err">${esc(err.message)}</p><p><button class="btn" id="quiz-retry">Try again</button></p>`; $('#quiz-retry').addEventListener('click', () => runQuiz(box)); return; }
  box.innerHTML = `<form class="quiz" id="quiz-form" novalidate>
    ${t.questions.map((q, i) => `<fieldset class="quiz-q"><legend><span class="quiz-n">${i + 1} of ${t.total}</span>${esc(q.text)}</legend>
      ${q.options.map(o => `<label><input type="radio" name="${esc(q.id)}" value="${esc(o.id)}"> <span>${esc(o.text)}</span></label>`).join('')}</fieldset>`).join('')}
    <div class="suggest-foot"><button class="btn" type="submit" id="quiz-send">Submit my answers</button><span class="sg-msg" id="quiz-msg" role="status"></span></div>
  </form>`;
  const form = $('#quiz-form'), msg = $('#quiz-msg'), send = $('#quiz-send');
  window.scrollTo({top: 0, behavior: 'smooth'});
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const answers = {};
    for (const q of t.questions) { const v = form.elements[q.id].value; if (v) answers[q.id] = v; }
    if (Object.keys(answers).length < t.total) { msg.textContent = `Please answer every question (${Object.keys(answers).length} of ${t.total} so far).`; msg.className = 'sg-msg err'; return; }
    send.disabled = true; msg.textContent = 'Marking…'; msg.className = 'sg-msg';
    try {
      const r = await fetch('/api/quiz/submit', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({token: t.token, answers})});
      const out = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(out.error || 'Could not send your answers. Please try again.');
      showQuizResult(box, t, answers, out);
    } catch (err) { msg.textContent = err.message; msg.className = 'sg-msg err'; send.disabled = false; }
  });
}

function showQuizResult(box, t, answers, out) {
  const byId = Object.fromEntries(t.questions.map(q => [q.id, q]));
  const review = out.results.map((r, i) => {
    const q = byId[r.id], pick = o => (o ? esc(o.text) : 'No answer');
    const right = q.options.find(o => o.id === r.answer), given = q.options.find(o => o.id === r.given);
    return `<li class="quiz-r ${r.correct ? 'ok' : 'no'}"><b>${i + 1}. ${esc(q.text)}</b>
      <p>${r.correct ? 'Correct' : `Your answer: ${pick(given)}`}. ${r.correct ? '' : `Right answer: <b>${pick(right)}</b>.`}</p>
      <p class="fine">${esc(r.explain)} <a href="/arguments/${esc(r.page)}">Read the argument →</a></p></li>`;
  }).join('');
  box.innerHTML = `<div class="quiz-score ${out.passed ? 'ok' : 'no'}"><div class="quiz-big">${out.score}<small> of ${out.total}</small></div>
      <p>${out.passed ? 'You passed. You know the case.' : `You need ${out.pass} to pass. Read the explanations below, then take it again: the questions are drawn at random.`}</p></div>
    ${out.passed ? `<form class="suggest" id="claim-form" novalidate style="margin:24px 0">
      <h2 style="font:400 28px/1.1 var(--serif);margin-bottom:10px">Claim your certificate</h2>
      <label><span>The name to put on it <b>*</b></span><input class="field" name="name" maxlength="60" required autocomplete="name" placeholder="A pseudonym is fine"><small>Anyone with the link can see the name, your score and the date. We store nothing else about you: no email, no account.</small></label>
      <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="suggest-foot"><button class="btn" type="submit" id="claim-send">Get my certificate</button><span class="sg-msg" id="claim-msg" role="status"></span></div></form>` : `<p><button class="btn" id="quiz-again">Take it again</button></p>`}
    <h2 style="font:400 26px/1.1 var(--serif);margin:28px 0 8px">Your answers</h2><ol class="quiz-rev">${review}</ol>`;
  window.scrollTo({top: 0, behavior: 'smooth'});
  if (!out.passed) $('#quiz-again').addEventListener('click', () => runQuiz(box));
  else {
    const cf = $('#claim-form'), cmsg = $('#claim-msg'), csend = $('#claim-send');
    cf.addEventListener('submit', async e => {
      e.preventDefault();
      const d = Object.fromEntries(new FormData(cf));
      if (String(d.name || '').trim().length < 2) { cmsg.textContent = 'Please give a name.'; cmsg.className = 'sg-msg err'; return; }
      csend.disabled = true; cmsg.textContent = 'Making it…'; cmsg.className = 'sg-msg';
      try {
        const r = await fetch('/api/quiz/claim', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({claim: out.claim, name: d.name, website: d.website})});
        const o = await r.json().catch(() => ({}));
        if (!r.ok || !o.code) throw new Error(o.error || 'Could not make the certificate. Please try again.');
        location.href = `/certificate?code=${encodeURIComponent(o.code)}`;
      } catch (err) { cmsg.textContent = err.message; cmsg.className = 'sg-msg err'; csend.disabled = false; }
    });
  }
}

async function certificatePage(params) {
  setTitle('Wealth tax knowledge certificate');
  const code = (params.get('code') || '').trim();
  const lookup = `<form class="suggest" id="cert-form" novalidate style="max-width:420px">
      <label><span>Certificate code</span><input class="field" name="code" maxlength="12" placeholder="XXXXX-XXXXX" autocomplete="off"></label>
      <div class="suggest-foot"><button class="btn" type="submit">Check it</button></div></form>`;
  if (!code) {
    main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Certificate</div><h1>Check a <em>certificate.</em></h1>
      <p class="lede" style="margin-top:18px">Enter the code printed on a Wealth Tax Supporters certificate to see who earned it and when.</p></div>
      <div class="wrap" style="margin-top:28px">${lookup}<p class="fine" style="margin-top:18px">Haven't got one? <a href="/quiz">Take the knowledge test.</a></p></div>`;
    $('#cert-form').addEventListener('submit', e => { e.preventDefault(); const c = new FormData(e.target).get('code'); location.href = `/certificate?code=${encodeURIComponent(String(c).trim())}`; });
    return;
  }
  main.innerHTML = '<div class="wrap page-head"><p class="fine">Looking it up…</p></div>';
  let c;
  try { const r = await fetch(`/api/quiz/certificate?code=${encodeURIComponent(code)}`); c = await r.json(); if (!r.ok) throw new Error(c.error || 'No certificate with that code.'); }
  catch (err) {
    main.innerHTML = `<div class="wrap page-head fade"><div class="kicker">Certificate</div><h1>We could not <em>find that one.</em></h1>
      <p class="lede" style="margin-top:18px">${esc(err.message)} Check the code and try again.</p></div><div class="wrap" style="margin-top:28px">${lookup}</div>`;
    $('#cert-form').addEventListener('submit', e => { e.preventDefault(); const v = new FormData(e.target).get('code'); location.href = `/certificate?code=${encodeURIComponent(String(v).trim())}`; });
    return;
  }
  const date = new Date(c.date + 'T12:00:00Z').toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});
  const mark = '<path d="M4 58 L4 57 C30 57 42 56.5 47 53 C52 49.5 54 42 54 30 C54.27 27.3 54.61 24.6 55.03 21.94 L60 21.94 L60 58 Z" fill="#f3efe6"/><path d="M55.03 16.94 C56.15 9.75 57.81 2.84 60 -3 L60 16.94 Z" fill="#ff6a3d"/>';
  const seal = `<svg class="cert-seal" viewBox="0 0 100 100" role="img" aria-label="Seal of Wealth Tax Supporters">
      <circle cx="50" cy="50" r="47" fill="none" stroke="#d9431e" stroke-width="1.6"/>
      <circle cx="50" cy="50" r="43" fill="none" stroke="#d9431e" stroke-width="1.2" stroke-dasharray="1.2 3"/>
      <circle cx="50" cy="50" r="37" fill="#17150f"/>
      <g transform="translate(26 28) scale(.75)">${mark}</g></svg>`;
  main.innerHTML = `<div class="wrap" style="margin-top:36px"><div class="cert fade">
      <i class="cert-c tl"></i><i class="cert-c tr"></i><i class="cert-c bl"></i><i class="cert-c br"></i>
      <svg class="cert-logo" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="12" fill="#17150f"/><g transform="translate(2 4) scale(.94)">${mark}</g></svg>
      <div class="cert-kicker">Wealth Tax Supporters</div>
      <h1 class="cert-title">Certificate of knowledge</h1>
      <div class="cert-rule" aria-hidden="true"><span></span><i></i><span></span></div>
      <p class="cert-line">This certifies that</p>
      <p class="cert-name">${esc(c.name)}</p>
      <p class="cert-line cert-body">has shown a thorough knowledge of the case for a wealth tax by passing the wealth tax knowledge test.</p>
      <div class="cert-foot">
        <div><b>${esc(date)}</b><span>Date</span></div>
        ${seal}
        <div><b>${esc(c.code)}</b><span>Certificate number</span></div>
      </div>
      <p class="cert-fine">Verify this certificate at wealthtaxsupporters.com/certificate</p>
      <p class="cert-fine">An open-book test on the arguments published at wealthtaxsupporters.com. Issued by wealthtaxsupporters.com; not an accredited qualification.</p>
    </div>
    <p class="cert-actions"><button class="btn" id="cert-print">Print or save as PDF</button> <button class="btn ghost" id="cert-copy">Copy the link</button> <a class="btn ghost" href="/quiz">Take it again</a></p>
    <p class="cert-actions fine">Want to help? <a href="/volunteer?code=${encodeURIComponent(c.code)}">Apply to volunteer →</a></p></div>`;
  $('#cert-print').addEventListener('click', () => window.print());
  $('#cert-copy').addEventListener('click', async e => { try { await navigator.clipboard.writeText(location.href); e.target.textContent = 'Link copied'; } catch { e.target.textContent = location.href; } });
}

// ---------- volunteer application ----------
const VOLUNTEER_ROLES = [
  ['proofreading', 'Proofreading and fact-checking', 'Read the arguments, stories and entries for errors and check them against their sources.'],
  ['research', 'Research', 'Find public statements, votes and bills by supporters and add them, with sources, to the register.'],
  ['outreach', 'Outreach', 'Write to groups, journalists, unions and politicians who should know about the register. Done with approved messages and a maintainer\'s go-ahead.'],
  ['events', 'Events', 'Plan or host a talk, screening or meet-up and let us advertise it. Events are paid for and run by the organiser.'],
  ['social', 'Social media', 'Share the case and the register where you are active.'],
  ['translation', 'Translation', 'Help the site reach readers in other languages.'],
  ['design', 'Design and video', 'Graphics, share cards, short videos.'],
  ['code', 'Code and data', 'Work on the site and the data on GitHub.'],
  ['other', 'Something else', 'Tell us in the box below.'],
];
const VOLUNTEER_CONDUCT = [
  'Be accurate. Say only what the register and its sources support, and correct a mistake in public as soon as you see it.',
  'Make the case with confidence and without insults. Take on arguments, not people.',
  'Speak for yourself. Do not present yourself as speaking for Wealth Tax Supporters, in public or to the press, unless a maintainer has agreed to it for that task.',
  'Respect privacy. Never publish or pass on anyone\'s private details, and do not message people in bulk.',
  'No harassment, threats, doxxing or spam, in the Discord, on GitHub or anywhere you act as a volunteer.',
  'No money in the site\'s name. Do not collect funds, sign contracts, book venues or spend money for the project unless a maintainer has agreed in writing.',
  'Say what you are connected to. Tell us about any party, campaign, employer or outlet we should know about, so we can avoid conflicts.',
  'Maintainers can pause or end a volunteer role at any time, and will explain the decision where we can.',
];

async function volunteerPage(params) {
  setTitle('Volunteer');
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Volunteer</div><h1>Help make the case. <em>Join the volunteers.</em></h1>
    <p class="lede" style="margin-top:18px">The register is built by volunteers: people who check, find, write, translate, organise and spread the word. Volunteers here know the case, so the first step is the <a href="/quiz">knowledge test</a>. Pass it, then apply with your certificate code.</p></div>
  <div class="wrap two" style="margin-top:36px">
    <div id="vol-box">
      <form class="suggest" id="vol-code-form" novalidate>
        <label><span>Your certificate code <b>*</b></span><input class="field" name="code" maxlength="12" placeholder="XXXXX-XXXXX" autocomplete="off" value="${esc((params.get('code') || '').trim())}"></label>
        <div class="suggest-foot"><button class="btn" type="submit" id="vol-check">Continue</button><span class="sg-msg" id="vol-code-msg" role="status"></span></div>
        <p class="fine">No code yet? <a href="/quiz">Take the knowledge test</a>. It is open book, about 15 minutes, and free.</p>
      </form></div>
    <aside class="aside-card"><h3>What volunteers do</h3>
      <p>Pick what suits you and the time you have. Most roles take an hour or two a week. We will talk first, then start with a small task.</p>
      <p style="margin-top:12px">Volunteers coordinate on <a href="${DISCORD}" target="_blank" rel="noopener">Discord</a> and GitHub.</p>
      <p class="fine" style="margin-top:12px">Your details go to the maintainers only. Nothing about you is shown on the site unless you say it may be.</p></aside>
  </div>`;
  const box = $('#vol-box'), cf = $('#vol-code-form'), cmsg = $('#vol-code-msg');
  cf.addEventListener('submit', async e => {
    e.preventDefault();
    const code = new FormData(cf).get('code').trim();
    if (!code) { cmsg.textContent = 'Please enter your certificate code.'; cmsg.className = 'sg-msg err'; return; }
    cmsg.textContent = 'Checking…'; cmsg.className = 'sg-msg';
    try {
      const r = await fetch(`/api/volunteer/check?code=${encodeURIComponent(code)}`);
      const o = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(o.error || 'Could not check the code. Please try again.');
      if (o.applied) { box.innerHTML = '<div class="sg-done"><h2>You have already applied.</h2><p>We have your application and will be in touch by email. If something has changed, write to us on Discord.</p></div>'; return; }
      volunteerForm(box, code, o.name);
    } catch (err) { cmsg.textContent = err.message; cmsg.className = 'sg-msg err'; }
  });
  if ((params.get('code') || '').trim()) cf.requestSubmit();
}

function volunteerForm(box, code, certName) {
  box.innerHTML = `<form class="suggest" id="vol-form" novalidate>
    <p style="margin:0 0 6px">Certificate verified for <b>${esc(certName)}</b>. Now tell us a little about yourself.</p>
    <div class="pair">
      <label><span>Your name <b>*</b></span><input class="field" name="name" maxlength="80" required value="${esc(certName)}" autocomplete="name"></label>
      <label><span>Email <b>*</b></span><input class="field" name="email" type="email" maxlength="200" required autocomplete="email"><small>Only maintainers see it. We will use it to reply.</small></label>
    </div>
    <div class="pair">
      <label><span>Discord name</span><input class="field" name="discord" maxlength="60" placeholder="Optional" autocomplete="off"></label>
      <label><span>GitHub name</span><input class="field" name="github" maxlength="60" placeholder="Optional" autocomplete="off"></label>
    </div>
    <div class="pair">
      <label><span>Where are you?</span><input class="field" name="country" maxlength="120" placeholder="Country, and city or region if you like" autocomplete="off"></label>
      <label><span>Languages you can work in</span><input class="field" name="languages" maxlength="200" placeholder="For example English, Spanish" autocomplete="off"></label>
    </div>
    <fieldset class="kinds vol-roles"><legend>What would you like to help with? <b>*</b></legend>
      ${VOLUNTEER_ROLES.map(([id, label, hint]) => `<label><input type="checkbox" name="roles" value="${id}"> <span><b>${esc(label)}</b><small>${esc(hint)}</small></span></label>`).join('')}
    </fieldset>
    <label><span>About how many hours a week could you give?</span><select class="field" name="hours"><option value="">Choose one</option><option value="1-2">1 to 2</option><option value="3-5">3 to 5</option><option value="6-10">6 to 10</option><option value="10+">More than 10</option></select></label>
    <label><span>Why do you want to help? <b>*</b></span><textarea class="field" name="motivation" rows="6" maxlength="2000" required placeholder="A few sentences: why a wealth tax, and why this project."></textarea></label>
    <label><span>Anything relevant you have done</span><textarea class="field" name="experience" rows="4" maxlength="1500" placeholder="Optional: organising, writing, research, languages, tools, a skill we should know about."></textarea></label>
    <label><span>Connections we should know about</span><textarea class="field" name="affiliations" rows="3" maxlength="800" placeholder="Optional: any party, campaign, employer or media outlet you work for or belong to."></textarea></label>
    <fieldset class="kinds"><legend>May we name you on the site as a volunteer? <small>We do not list volunteers yet. If we do, we will use only what you choose here.</small></legend>
      <label><input type="radio" name="credit" value="none" checked> No, keep me private</label>
      <label><input type="radio" name="credit" value="first_name"> First name only</label>
      <label><input type="radio" name="credit" value="full_name"> Full name</label>
    </fieldset>
    <div class="vol-conduct"><h3>Volunteer code of conduct</h3><ol>${VOLUNTEER_CONDUCT.map(t => `<li>${esc(t)}</li>`).join('')}</ol></div>
    <label class="check"><input type="checkbox" name="conduct" value="1"> <span>I have read the code of conduct and agree to follow it. <b>*</b></span></label>
    <label class="check"><input type="checkbox" name="consent" value="1"> <span>I agree that Wealth Tax Supporters stores what I have written here to consider my application. Only the maintainers see it. It is deleted after 12 months if I am not accepted, and at any time if I ask through the <a href="/feedback">feedback form</a> or on Discord. <b>*</b></span></label>
    <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
    <div class="suggest-foot"><button class="btn" type="submit" id="vol-send">Send my application</button><span class="sg-msg" id="vol-msg" role="status"></span></div>
    <p class="fine">Wealth Tax Supporters is run by one person for now. We will reply by email, but it can take a little while.</p>
  </form>`;
  const form = $('#vol-form'), msg = $('#vol-msg'), send = $('#vol-send');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(form);
    const data = Object.fromEntries(fd);
    data.roles = fd.getAll('roles'); data.code = code; data.conduct = !!data.conduct; data.consent = !!data.consent;
    const fail = t => { msg.textContent = t; msg.className = 'sg-msg err'; };
    if (!data.roles.length) return fail('Please choose at least one thing you would like to help with.');
    if (String(data.motivation).trim().length < 40) return fail('Please tell us a little more about why you want to help.');
    if (!data.conduct || !data.consent) return fail('Please agree to the code of conduct and to how we keep your details.');
    send.disabled = true; msg.textContent = 'Sending…'; msg.className = 'sg-msg';
    try {
      const r = await fetch('/api/volunteer', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(data)});
      const o = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(o.error || 'Could not send it. Please try again, or write to us on Discord.');
      box.innerHTML = `<div class="sg-done"><h2>Thank you.</h2><p>We have your application and will write to you at the email you gave. In the meantime, join us on <a href="${DISCORD}" target="_blank" rel="noopener">Discord</a>.</p>
        <p style="margin-top:18px"><a class="btn" href="/arguments">Read the arguments</a></p></div>`;
      window.scrollTo({top: 0, behavior: 'smooth'});
    } catch (err) { fail(err.message); send.disabled = false; }
  });
}

// ---------- report a mistake ----------
function reportPage(params) {
  setTitle('Report a mistake');
  const removal = params.get('kind') === 'removal';
  const country = folderOf((params.get('country') || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 40));
  const entry = (params.get('entry') || '').trim().slice(0, 40), evidence = (params.get('evidence') || '').trim().slice(0, 40);
  const name = (params.get('name') || '').trim().slice(0, 200);
  const from = params.get('page') || (document.referrer && new URL(document.referrer).origin === location.origin ? new URL(document.referrer).pathname : '');
  const pre = v => v ? ' class="field pre"' : ' class="field"';
  const gh = () => {
    const f = Object.fromEntries(new FormData($('#report-form')));
    const ref = f.entry || f.evidence || name;
    const fields = {};
    if (f.country) fields.country = f.country;
    if (f.entry || f.evidence) fields.entry = f.entry || f.evidence;
    return issueUrl(`${f.country ? `[${f.country.toUpperCase()}] ` : ''}${f.kind === 'removal' ? 'Removal request' : 'Report'}: ${ref || ''}`, fields);
  };
  main.innerHTML = `
  <div class="wrap page-head fade"><div class="kicker">Report a mistake</div><h1>Spotted a mistake? <em>Tell us.</em></h1>
    <p class="lede" style="margin-top:18px">Wrong quote, broken link, the wrong person, or an entry about you that should be corrected or removed. Say which entry and what is wrong. No account needed.</p></div>
  <div class="wrap two" style="margin-top:36px">
    <form class="suggest" id="report-form" novalidate>
      <fieldset class="kinds"><legend>What is it?</legend>
        <label><input type="radio" name="kind" value="wrong"${removal ? '' : ' checked'}> Something is wrong</label>
        <label><input type="radio" name="kind" value="removal"${removal ? ' checked' : ''}> Remove or correct an entry about me</label>
      </fieldset>
      ${name ? `<p class="fine" id="rp-name" style="margin:0">Reporting: <b style="color:var(--ink);font-weight:500">${esc(name)}</b></p>` : ''}
      <div class="pair">
        <label><span>Country</span><input${pre(country)} name="country" maxlength="20" value="${esc(country)}" placeholder="For example gb" autocomplete="off"></label>
        <label><span>Entry</span><input${pre(entry)} name="entry" maxlength="40" value="${esc(entry)}" placeholder="Name or ID, for example A0123" autocomplete="off"></label>
      </div>
      ${evidence ? `<label><span>Source (evidence ID)</span><input class="field pre" name="evidence" maxlength="40" value="${esc(evidence)}" autocomplete="off"></label>` : ''}
      <label><span>What is wrong? <b>*</b></span><textarea class="field" name="message" rows="6" required maxlength="4000" id="rp-message"></textarea></label>
      <label><span>A link that shows it</span><input class="field" name="source_url" type="url" maxlength="500" placeholder="Optional, starting with https://" autocomplete="off"></label>
      <label><span>Email, if you would like a reply</span><input class="field" name="contact" type="email" maxlength="200" placeholder="Optional" autocomplete="off"><small>Only used to answer you about this report.</small></label>
      <input type="hidden" name="page" value="${esc(from)}">
      <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="suggest-foot"><button class="btn" type="submit" id="rp-send">Send</button><span class="sg-msg" id="rp-msg" role="status"></span></div>
      <p class="fine">We don't ask who you are. To stop spam we keep a scrambled code of your connection that changes every day and can't be traced back to you. Anyone listed can ask to be removed or corrected; people who have died are removed.</p>
    </form>
    <aside class="aside-card"><h3>Other ways</h3>
      <p>Prefer a public record? Report it on GitHub instead, where it is tracked until it is fixed. Your GitHub name is shown on it.</p>
      <p><a class="btn sm" id="rp-gh" href="${esc(issueUrl('Report: ', country || entry || evidence ? {...(country && {country}), ...((entry || evidence) && {entry: entry || evidence})} : {}))}" target="_blank" rel="noopener">Report it on GitHub instead ↗</a></p>
      <p style="margin-top:18px">Prefer to talk it through? Join the Discord.</p>
      <p><a class="btn sm ghost" href="${DISCORD}" target="_blank" rel="noopener">Join the Discord ↗</a></p>
      <p class="fine" style="margin-top:18px">Not a mistake, but an idea or a bug on the site? <a href="/feedback">Send feedback</a>.</p></aside>
  </div>`;
  const form = $('#report-form'), msg = $('#rp-msg'), send = $('#rp-send'), text = $('#rp-message');
  const hint = () => {
    text.placeholder = form.kind.value === 'removal'
      ? 'Which entry is about you, and what should change or be removed? Say whether it is a correction or a removal.'
      : 'What is wrong, and what should it say? For example: the quote is not on that page, or the person has died.';
    $('#rp-gh').href = gh();
  };
  form.addEventListener('change', hint); form.addEventListener('input', hint); hint();
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.message.trim().length < 5) { msg.textContent = 'Please say what is wrong, in a few words.'; msg.className = 'sg-msg err'; return; }
    if (data.source_url.trim() && !/^https?:\/\//i.test(data.source_url.trim())) { msg.textContent = 'The source link should start with https:// (or leave it empty).'; msg.className = 'sg-msg err'; return; }
    send.disabled = true; msg.textContent = 'Sending…'; msg.className = 'sg-msg';
    try {
      const r = await fetch('/api/report', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(data)});
      const out = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(out.error || 'Could not send it. Please try again, or report it on GitHub.');
      form.innerHTML = `<div class="sg-done"><h2>Thank you.</h2><p>We'll check it against the source and fix it if it is wrong.</p>
        <p style="margin-top:18px"><a class="btn" href="/">Back to the register</a></p></div>`;
    } catch (err) {
      msg.textContent = err.message; msg.className = 'sg-msg err'; send.disabled = false;
    }
  });
}

// ---------- start ----------
$('#menu').addEventListener('click', () => { const o = $('.top').classList.toggle('menu-open'); $('#menu').setAttribute('aria-expanded', String(o)); });
$('#report-foot').href = reportUrl();
$('#repo-link').href = `https://github.com/${REPO}`;
render(false).finally(() => document.body.classList.add('ready'));
