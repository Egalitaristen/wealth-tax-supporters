// The site's Worker: static assets for everything, plus two forms that store what people send in D1 (database
// wts-suggestions) for the maintainers to review: POST /api/suggest (a supporter suggestion, infra/d1/suggestions.sql),
// POST /api/feedback (feedback or a bug report, infra/d1/feedback.sql) and POST /api/report (a mistake in an entry,
// infra/d1/reports.sql), plus the knowledge test and its certificates (worker/quiz.js, infra/d1/certificates.sql).
// No accounts and no contact details: a suggestion is a public figure, a country and links to where they said it.

import {newPath} from './redirects.js';
import {quizApi} from './quiz.js';
import {volunteerApi} from './volunteer.js';

const LIMITS = {name: 200, country: 80, place: 200, links: 2000, said: 3000, page: 300};
const PER_DAY = 20;  // suggestions one sender can make in a day
const FEEDBACK_LIMITS = {message: 4000, page: 300, contact: 200};
const FEEDBACK_PER_DAY = 10;  // feedback messages one sender can make in a day
const REPORT_LIMITS = {country: 40, entry: 40, evidence: 40, page: 300, message: 4000, source_url: 500, contact: 200};
const REPORT_PER_DAY = 10;  // mistake reports one sender can make in a day

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}});

async function ipHash(env, ip) {
  // A keyed hash of the IP and the day: enough to count a sender's suggestions today, useless for anything else.
  const day = new Date().toISOString().slice(0, 10);
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.HASH_KEY || 'unset'),
    {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${day}|${ip}`));
  return [...new Uint8Array(sig)].slice(0, 16).map(b => b.toString(16).padStart(2, '0')).join('');
}

async function suggest(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  const origin = req.headers.get('origin');
  if (origin && new URL(origin).host !== new URL(req.url).host) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the form as JSON.'}, 400); }
  if (f.website) return json({ok: true});  // the hidden honeypot field: only bots fill it in
  const v = {};
  for (const [k, max] of Object.entries(LIMITS)) v[k] = String(f[k] || '').trim().slice(0, max);
  const links = v.links.split(/\s+/).filter(Boolean);
  if (!v.name || !v.country) return json({error: 'Please give a name and a country.'}, 400);
  if (!links.length || links.some(l => !/^https?:\/\/[^\s/]+\.[^\s]+$/i.test(l)))
    return json({error: 'Please give at least one link (starting with https://) to where they said it.'}, 400);
  if (links.length > 10) return json({error: 'Ten links at most, please.'}, 400);
  const hash = await ipHash(env, req.headers.get('cf-connecting-ip') || '');
  const today = new Date().toISOString().slice(0, 10);
  const {n} = await env.DB.prepare('SELECT COUNT(*) AS n FROM suggestions WHERE ip_hash = ? AND created_at >= ?')
    .bind(hash, today).first();
  if (n >= PER_DAY) return json({error: 'That is a lot of suggestions for one day. Thank you! Please send the rest tomorrow, or post them on Discord.'}, 429);
  await env.DB.prepare(`INSERT INTO suggestions (id, created_at, name, country, place, links, said, page, ip_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(crypto.randomUUID(), new Date().toISOString(), v.name, v.country, v.place || null, links.join('\n'),
      v.said || null, v.page || null, hash).run();
  return json({ok: true});
}

async function feedback(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  const origin = req.headers.get('origin');
  if (origin && new URL(origin).host !== new URL(req.url).host) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the form as JSON.'}, 400); }
  if (f.website) return json({ok: true});  // the hidden honeypot field: only bots fill it in
  const v = {};
  for (const [k, max] of Object.entries(FEEDBACK_LIMITS)) v[k] = String(f[k] || '').trim().slice(0, max);
  const kind = f.kind === 'bug' ? 'bug' : 'feedback';
  if (v.message.length < 5) return json({error: 'Please write a few words.'}, 400);
  const hash = await ipHash(env, req.headers.get('cf-connecting-ip') || '');
  const today = new Date().toISOString().slice(0, 10);
  const {n} = await env.DB.prepare('SELECT COUNT(*) AS n FROM feedback WHERE ip_hash = ? AND created_at >= ?')
    .bind(hash, today).first();
  if (n >= FEEDBACK_PER_DAY) return json({error: 'That is a lot of messages for one day. Thank you! Please send the rest tomorrow, or post them on Discord.'}, 429);
  const ua = kind === 'bug' ? (req.headers.get('user-agent') || '').slice(0, 300) : '';
  await env.DB.prepare(`INSERT INTO feedback (id, created_at, kind, message, page, contact, user_agent, ip_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(crypto.randomUUID(), new Date().toISOString(), kind, v.message, v.page || null, v.contact || null,
      ua || null, hash).run();
  return json({ok: true});
}

async function report(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  const origin = req.headers.get('origin');
  if (origin && new URL(origin).host !== new URL(req.url).host) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the form as JSON.'}, 400); }
  if (f.website) return json({ok: true});  // the hidden honeypot field: only bots fill it in
  const v = {};
  for (const [k, max] of Object.entries(REPORT_LIMITS)) v[k] = String(f[k] || '').trim().slice(0, max);
  const kind = f.kind === 'removal' ? 'removal' : 'wrong';
  if (v.message.length < 5) return json({error: 'Please say what is wrong, in a few words.'}, 400);
  if (v.source_url && !/^https?:\/\/[^\s/]+\.[^\s]+$/i.test(v.source_url))
    return json({error: 'The source link should start with https:// (or leave it empty).'}, 400);
  const hash = await ipHash(env, req.headers.get('cf-connecting-ip') || '');
  const today = new Date().toISOString().slice(0, 10);
  const {n} = await env.DB.prepare('SELECT COUNT(*) AS n FROM reports WHERE ip_hash = ? AND created_at >= ?')
    .bind(hash, today).first();
  if (n >= REPORT_PER_DAY) return json({error: 'That is a lot of reports for one day. Thank you! Please send the rest tomorrow, or open them on GitHub.'}, 429);
  await env.DB.prepare(`INSERT INTO reports (id, created_at, kind, country, entry, evidence, page, message, source_url, contact, ip_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(crypto.randomUUID(), new Date().toISOString(), kind, v.country || null, v.entry || null, v.evidence || null,
      v.page || null, v.message, v.source_url || null, v.contact || null, hash).run();
  return json({ok: true});
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname.startsWith('/api/quiz/')) return quizApi(req, env, url.pathname);
    if (url.pathname === '/api/volunteer' || url.pathname.startsWith('/api/volunteer/')) return volunteerApi(req, env, url.pathname);
    if (url.pathname === '/api/suggest') {
      try { return await suggest(req, env); } catch (e) { return json({error: 'Something went wrong on our side. Please try again later, or use Discord.'}, 500); }
    }
    if (url.pathname === '/api/feedback') {
      try { return await feedback(req, env); } catch (e) { return json({error: 'Something went wrong on our side. Please try again later, or use Discord.'}, 500); }
    }
    if (url.pathname === '/api/report') {
      try { return await report(req, env); } catch (e) { return json({error: 'Something went wrong on our side. Please try again later, or report it on GitHub.'}, 500); }
    }
    // The polls list has its own share card: /resources?kind=poll gets the page built at /resources/polls (the address bar keeps the query).
    if (url.pathname === '/resources' && url.searchParams.get('kind') === 'poll' && [...url.searchParams.keys()].every(k => k === 'kind')) {
      const page = await env.ASSETS.fetch(new Request(new URL('/resources/polls', url), {headers: req.headers}));
      if (page.ok) return page;
    }
    const res = await env.ASSETS.fetch(req);
    if (res.status !== 404) return res;
    const get = (path) => env.ASSETS.fetch(new Request(new URL(path, url), {method: 'HEAD'}));
    const moved = newPath(url.pathname);
    if (moved) {
      // only to an address that exists: the file itself, or any page of a country that has been renamed
      const found = (await get(moved.path)).status < 400 || (moved.page && (await get(`/data/${moved.page}.json`)).status < 400);
      if (found) return Response.redirect(new URL(moved.path + url.search, url).href, 301);
    }
    // client-side routes such as /gb/some-view get the app, as the single-page fallback did
    return env.ASSETS.fetch(new Request(new URL('/', url), {method: req.method, headers: req.headers}));
  },
};
