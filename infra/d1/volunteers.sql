-- Volunteer applications from /volunteer (worker/volunteer.js). Apply once, to the same database as the forms:
--   npx wrangler d1 execute wts-suggestions --remote --file infra/d1/volunteers.sql
-- Personal data (name, email, Discord and GitHub names, motivation). Lives only in D1, never in git (docs/community.md).
-- Applicants consent on the form; unsuccessful applications are deleted after 12 months, accepted ones on request or when the person leaves.
-- Review: python scripts/suggestions.py volunteers   (decide: python scripts/suggestions.py vmark ID accepted|declined|waitlist|new [NOTE])

CREATE TABLE IF NOT EXISTS volunteer_applications (
  id              TEXT PRIMARY KEY,                -- random UUID
  created_at      TEXT NOT NULL,                   -- ISO 8601, UTC
  cert_code       TEXT NOT NULL UNIQUE,            -- the knowledge-test certificate it rests on: one application per certificate
  name            TEXT NOT NULL,                   -- the name on the certificate, or what the person gave
  email           TEXT NOT NULL,                   -- how to reach them; shown only to maintainers
  discord         TEXT,
  github          TEXT,
  country         TEXT,                            -- country and, if they like, region or city
  languages       TEXT,
  roles           TEXT NOT NULL,                   -- comma-separated role ids
  hours           TEXT,                            -- hours a week they can give
  motivation      TEXT NOT NULL,
  experience      TEXT,
  affiliations    TEXT,                            -- party, campaign, employer or outlet they want us to know about
  credit          TEXT NOT NULL DEFAULT 'none'     -- how they may be named on the site: none | first_name | full_name
                  CHECK (credit IN ('none', 'first_name', 'full_name')),
  consent_version TEXT NOT NULL,                   -- version of the privacy and conduct text they agreed to
  ip_hash         TEXT NOT NULL,                   -- keyed hash of the connection and the day (rate limit only)
  status          TEXT NOT NULL DEFAULT 'new'      -- new | accepted | declined | waitlist
                  CHECK (status IN ('new', 'accepted', 'declined', 'waitlist')),
  review_note     TEXT,
  reviewed_at     TEXT
);

CREATE INDEX IF NOT EXISTS volunteer_status ON volunteer_applications (status, created_at);
CREATE INDEX IF NOT EXISTS volunteer_ip_day ON volunteer_applications (ip_hash, created_at);
