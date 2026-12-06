// Volunteer applications. Two endpoints, called from /volunteer:
//   GET  /api/volunteer/check?code=...   is this a valid knowledge-test certificate, and has it been used already?
//   POST /api/volunteer                  stores an application (table: infra/d1/volunteers.sql)
// The gate is a certificate from the knowledge test (worker/quiz.js). Applications are read by maintainers with
// scripts/suggestions.py; nothing about an applicant is shown on the site except what they allow in `credit`.

const ROLES = ['proofreading', 'research', 'outreach', 'events', 'social', 'translation', 'design', 'code', 'other'];
const HOURS = ['1-2', '3-5', '6-10', '10+'];
const CREDIT = ['none', 'first_name', 'full_name'];
const CONSENT_VERSION = '2026-12-07';
const LIMITS = {name: 80, email: 200, discord: 60, github: 60, country: 120, languages: 200, motivation: 2000, experience: 1500, affiliations: 800};
const PER_DAY = 3;

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}});

async function ipHash(env, ip) {
  const day = new Date().toISOString().slice(0, 10);
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.HASH_KEY), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${day}|${ip}`));
  return [...new Uint8Array(sig)].slice(0, 16).map(b => b.toString(16).padStart(2, '0')).join('');
}

function normCode(raw) {
  const c = String(raw || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  return c.length === 10 ? `${c.slice(0, 5)}-${c.slice(5)}` : null;
}

async function certificateFor(env, code) {
  return env.DB.prepare('SELECT code, name FROM certificates WHERE code = ? AND revoked = 0').bind(code).first();
}

async function check(req, env) {
  if (req.method !== 'GET') return json({error: 'Use GET.'}, 405);
  const code = normCode(new URL(req.url).searchParams.get('code'));
  const cert = code && await certificateFor(env, code);
  if (!cert) return json({error: 'We could not find a certificate with that code. Check it, or take the knowledge test first.'}, 404);
  const used = await env.DB.prepare('SELECT 1 AS x FROM volunteer_applications WHERE cert_code = ?').bind(code).first();
  return json({ok: true, name: cert.name, applied: !!used});
}

async function apply(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  const origin = req.headers.get('origin');
  if (origin && new URL(origin).host !== new URL(req.url).host) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the form as JSON.'}, 400); }
  if (f.website) return json({ok: true});  // the hidden honeypot field: only bots fill it in
  const v = {};
  for (const [k, max] of Object.entries(LIMITS)) v[k] = String(f[k] ?? '').replace(/[ \t]+/g, ' ').trim().slice(0, max);
  const code = normCode(f.code);
  const cert = code && await certificateFor(env, code);
  if (!cert) return json({error: 'We could not find a certificate with that code. Please take the knowledge test first.'}, 400);
  if (v.name.length < 2) return json({error: 'Please give the name we should use.'}, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) return json({error: 'Please give an email address we can reach you on.'}, 400);
  const roles = (Array.isArray(f.roles) ? f.roles : []).filter(r => ROLES.includes(r));
  if (!roles.length) return json({error: 'Please choose at least one thing you would like to help with.'}, 400);
  if (v.motivation.length < 40) return json({error: 'Please tell us a little more about why you want to help (a few sentences).'}, 400);
  if (!f.conduct || !f.consent) return json({error: 'Please agree to the code of conduct and to how we keep your details.'}, 400);
  const hours = HOURS.includes(f.hours) ? f.hours : null;
  const credit = CREDIT.includes(f.credit) ? f.credit : 'none';
  const hash = await ipHash(env, req.headers.get('cf-connecting-ip') || '');
  const today = new Date().toISOString().slice(0, 10);
  const {n} = await env.DB.prepare('SELECT COUNT(*) AS n FROM volunteer_applications WHERE ip_hash = ? AND created_at >= ?').bind(hash, today).first();
  if (n >= PER_DAY) return json({error: 'That is a lot of applications for one day. Please try again tomorrow.'}, 429);
  const used = await env.DB.prepare('SELECT 1 AS x FROM volunteer_applications WHERE cert_code = ?').bind(code).first();
  if (used) return json({error: 'There is already an application for this certificate. We will be in touch.'}, 409);
  await env.DB.prepare(`INSERT INTO volunteer_applications
    (id, created_at, cert_code, name, email, discord, github, country, languages, roles, hours, motivation, experience, affiliations, credit, consent_version, ip_hash)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(crypto.randomUUID(), new Date().toISOString(), code, v.name, v.email, v.discord || null, v.github || null, v.country || null,
      v.languages || null, roles.join(','), hours, v.motivation, v.experience || null, v.affiliations || null, credit, CONSENT_VERSION, hash).run();
  return json({ok: true});
}

export async function volunteerApi(req, env, path) {
  if (!env.HASH_KEY) return json({error: 'Applications are not switched on yet.'}, 503);
  try {
    if (path === '/api/volunteer/check') return await check(req, env);
    if (path === '/api/volunteer') return await apply(req, env);
  } catch (e) {
    return json({error: 'Something went wrong on our side. Please try again later, or write to us on Discord.'}, 500);
  }
  return json({error: 'Not found.'}, 404);
}
