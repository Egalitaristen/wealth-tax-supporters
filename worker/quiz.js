// The knowledge test and its certificate. Four endpoints, called from /quiz and /certificate:
//   GET  /api/quiz/start                 draws a random set of questions from the bank and returns them without the answers
//   POST /api/quiz/submit                scores the answers, returns the right answers with their explanations
//   POST /api/quiz/claim                 turns a passing score into a certificate under the name the person gives
//   GET  /api/quiz/certificate?code=...  looks a certificate up (the public verification page /certificate uses it)
// Nothing is stored until someone claims a certificate: an attempt is a signed token (HMAC with the HASH_KEY secret) that
// carries the question ids and the start time, so the server keeps no record of attempts and the questions cannot be changed
// between start and submit. The bank is content/quiz/questions.json (checked by scripts/check_quiz.py).
// A certificate stores a display name (a pseudonym is fine), the score, the date and a scrambled code of the sender's
// connection that changes every day. Table: infra/d1/certificates.sql.

import bank from '../content/quiz/questions.json';

const MIN_SECONDS = 60;            // faster than this is a script, not a person reading twenty questions
const MAX_SECONDS = 3 * 3600;      // an attempt older than this has expired
const CLAIM_SECONDS = 24 * 3600;   // a pass can be claimed for a day
const CLAIMS_PER_DAY = 5;          // certificates one sender can make in a day
const NAME_MAX = 60;
const ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';  // no 0/O, 1/I/L

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}});

const enc = new TextEncoder();
const b64 = (bytes) => btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64 = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));

async function hmacKey(env) {
  return crypto.subtle.importKey('raw', enc.encode(env.HASH_KEY), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign', 'verify']);
}
async function sign(env, payload) {
  const body = b64(enc.encode(JSON.stringify(payload)));
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', await hmacKey(env), enc.encode(body)));
  return `${body}.${b64(sig)}`;
}
async function verify(env, token) {
  const [body, sig] = String(token || '').split('.');
  if (!body || !sig) return null;
  let ok = false;
  try { ok = await crypto.subtle.verify('HMAC', await hmacKey(env), unb64(sig), enc.encode(body)); } catch { return null; }
  if (!ok) return null;
  try { return JSON.parse(new TextDecoder().decode(unb64(body))); } catch { return null; }
}

function randomInt(n) {  // unbiased
  const max = Math.floor(0x100000000 / n) * n;
  const a = new Uint32Array(1);
  do { crypto.getRandomValues(a); } while (a[0] >= max);
  return a[0] % n;
}
function shuffled(list) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = randomInt(i + 1); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
function newCode() {
  let s = '';
  for (let i = 0; i < 10; i++) s += ALPHABET[randomInt(ALPHABET.length)];
  return `${s.slice(0, 5)}-${s.slice(5)}`;
}

async function ipHash(env, ip) {
  const day = new Date().toISOString().slice(0, 10);
  const sig = await crypto.subtle.sign('HMAC', await hmacKey(env), enc.encode(`${day}|${ip}`));
  return [...new Uint8Array(sig)].slice(0, 16).map(b => b.toString(16).padStart(2, '0')).join('');
}

const byId = new Map(bank.questions.map(q => [q.id, q]));

function sameOrigin(req) {
  const origin = req.headers.get('origin');
  return !origin || new URL(origin).host === new URL(req.url).host;
}

async function start(req, env) {
  if (req.method !== 'GET') return json({error: 'Use GET.'}, 405);
  const picked = shuffled(bank.questions).slice(0, bank.draw);
  const token = await sign(env, {k: 'attempt', v: bank.version, ids: picked.map(q => q.id), t: Date.now(), n: crypto.randomUUID()});
  return json({
    token, pass: bank.pass, total: picked.length, min_seconds: MIN_SECONDS,
    questions: picked.map(q => ({id: q.id, text: q.text, options: shuffled(q.options)})),
  });
}

async function submit(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  if (!sameOrigin(req)) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the answers as JSON.'}, 400); }
  const att = await verify(env, f.token);
  if (!att || att.k !== 'attempt') return json({error: 'This attempt is not valid. Please start again.'}, 400);
  const secs = (Date.now() - att.t) / 1000;
  if (secs > MAX_SECONDS) return json({error: 'This attempt has expired. Please start again.'}, 400);
  if (secs < MIN_SECONDS) return json({error: `Please take your time: the test takes at least ${MIN_SECONDS} seconds. Read each question, then send it again.`, too_fast: true}, 400);
  const given = f.answers && typeof f.answers === 'object' ? f.answers : {};
  let score = 0;
  const results = att.ids.map(id => {
    const q = byId.get(id);
    const correct = given[id] === q.answer;
    if (correct) score++;
    return {id, correct, answer: q.answer, explain: q.explain, page: q.page, given: given[id] || null};
  });
  const total = att.ids.length;
  const passed = score >= bank.pass;
  const out = {score, total, pass: bank.pass, passed, results};
  if (passed) out.claim = await sign(env, {k: 'claim', v: att.v, n: att.n, score, total, t: Date.now()});
  return json(out);
}

async function claim(req, env) {
  if (req.method !== 'POST') return json({error: 'Use POST.'}, 405);
  if (!sameOrigin(req)) return json({error: 'Wrong origin.'}, 403);
  let f;
  try { f = await req.json(); } catch { return json({error: 'Send the form as JSON.'}, 400); }
  if (f.website) return json({ok: true});  // the hidden honeypot field: only bots fill it in
  const c = await verify(env, f.claim);
  if (!c || c.k !== 'claim') return json({error: 'This pass is not valid. Please take the test again.'}, 400);
  if (Date.now() - c.t > CLAIM_SECONDS * 1000) return json({error: 'This pass has expired. Please take the test again.'}, 400);
  const name = String(f.name || '').replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
  if (name.length < 2) return json({error: 'Please give a name to put on the certificate. A pseudonym is fine.'}, 400);
  if (/https?:|www\.|@/i.test(name)) return json({error: 'Please give just a name, without links or addresses.'}, 400);
  const hash = await ipHash(env, req.headers.get('cf-connecting-ip') || '');
  const today = new Date().toISOString().slice(0, 10);
  const {n} = await env.DB.prepare('SELECT COUNT(*) AS n FROM certificates WHERE ip_hash = ? AND created_at >= ?').bind(hash, today).first();
  if (n >= CLAIMS_PER_DAY) return json({error: 'That is a lot of certificates for one day. Please try again tomorrow.'}, 429);
  const done = await env.DB.prepare('SELECT code FROM certificates WHERE attempt = ?').bind(c.n).first();
  if (done) return json({ok: true, code: done.code});  // the same pass claimed twice returns the same certificate
  for (let tries = 0; tries < 5; tries++) {
    const code = newCode();
    try {
      await env.DB.prepare(`INSERT INTO certificates (code, created_at, name, score, total, bank_version, attempt, ip_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)`).bind(code, new Date().toISOString(), name, c.score, c.total, c.v, c.n, hash).run();
      return json({ok: true, code});
    } catch (e) {
      if (!/UNIQUE/i.test(String(e))) throw e;  // a code clash: try another one
      const again = await env.DB.prepare('SELECT code FROM certificates WHERE attempt = ?').bind(c.n).first();
      if (again) return json({ok: true, code: again.code});
    }
  }
  return json({error: 'Could not make the certificate. Please try again.'}, 500);
}

async function certificate(req, env) {
  if (req.method !== 'GET') return json({error: 'Use GET.'}, 405);
  const code = (new URL(req.url).searchParams.get('code') || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (code.length !== 10) return json({error: 'No certificate with that code.'}, 404);
  const row = await env.DB.prepare('SELECT code, created_at, name, score, total FROM certificates WHERE code = ? AND revoked = 0')
    .bind(`${code.slice(0, 5)}-${code.slice(5)}`).first();
  if (!row) return json({error: 'No certificate with that code.'}, 404);
  return json({code: row.code, name: row.name, score: row.score, total: row.total, date: row.created_at.slice(0, 10)});
}

export async function quizApi(req, env, path) {
  if (!env.HASH_KEY) return json({error: 'The test is not switched on yet.'}, 503);
  try {
    if (path === '/api/quiz/start') return await start(req, env);
    if (path === '/api/quiz/submit') return await submit(req, env);
    if (path === '/api/quiz/claim') return await claim(req, env);
    if (path === '/api/quiz/certificate') return await certificate(req, env);
  } catch (e) {
    return json({error: 'Something went wrong on our side. Please try again later.'}, 500);
  }
  return json({error: 'Not found.'}, 404);
}
