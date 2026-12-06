-- Certificates issued by the knowledge test (worker/quiz.js). Apply once, to the same database as the forms:
--   npx wrangler d1 execute wts-suggestions --remote --file infra/d1/certificates.sql
-- Stores a display name (a pseudonym is fine), the score and a scrambled daily connection code. No email, no account.
-- Community data lives only in D1 and is never committed (docs/community.md).

CREATE TABLE IF NOT EXISTS certificates (
  code         TEXT PRIMARY KEY,                  -- XXXXX-XXXXX, shown on the certificate and used to verify it
  created_at   TEXT NOT NULL,                     -- ISO 8601, UTC
  name         TEXT NOT NULL,                     -- display name chosen by the person; a pseudonym is fine
  score        INTEGER NOT NULL,
  total        INTEGER NOT NULL,
  bank_version INTEGER NOT NULL,                  -- version of content/quiz/questions.json it was taken against
  attempt      TEXT NOT NULL UNIQUE,              -- the attempt's nonce: one pass makes one certificate
  ip_hash      TEXT NOT NULL,                     -- keyed hash of the connection and the day (rate limit only)
  revoked      INTEGER NOT NULL DEFAULT 0 CHECK (revoked IN (0, 1)),
  review_note  TEXT
);

CREATE INDEX IF NOT EXISTS certificates_ip_day ON certificates (ip_hash, created_at);
