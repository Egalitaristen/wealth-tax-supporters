# The knowledge test and certificate

`/quiz` is an open-book test on the arguments published at `/arguments`. Twenty questions are drawn at random from the bank;
16 right passes. A pass can be claimed as a certificate under a display name (a pseudonym is fine) at `/certificate?code=XXXXX-XXXXX`,
which doubles as the public verification page. It is the first gate for volunteers; the second is a conversation with a maintainer.

## Where things live

| Thing | Where |
|---|---|
| Question bank | `content/quiz/questions.json` (draw size, pass mark and every question with its answer and explanation) |
| Bank check | `scripts/check_quiz.py`, run by CI: every question's page must exist and every `fact`/`check` must still match the page's `facts:` |
| API | `worker/quiz.js`: `GET /api/quiz/start`, `POST /api/quiz/submit`, `POST /api/quiz/claim`, `GET /api/quiz/certificate?code=` |
| Pages | `quizPage` and `certificatePage` in `site/app.js` |
| Table | `infra/d1/certificates.sql` (database `wts-suggestions`) |

## How it works

- `start` draws the questions and returns them without answers, plus a token signed with the `HASH_KEY` secret (question ids and start time).
  The server stores nothing for an attempt.
- `submit` refuses an attempt faster than 60 seconds or older than three hours, marks it, and returns the right answers with their
  explanations and a link to the argument that settles each one. A pass also returns a signed claim token.
- `claim` turns a pass into a certificate row: name, score, date, a keyed hash of the connection and the day (rate limit, five a day),
  and the attempt's nonce, so one pass makes one certificate.
- No email and no account. Nothing about a person is kept unless they claim a certificate, and then only the name they typed.

## Switching it on

1. Apply the table once: `npx wrangler d1 execute wts-suggestions --remote --file infra/d1/certificates.sql`
2. The Worker needs the `HASH_KEY` secret (the forms use it too). Without it the API answers 503 and the page says the test is not switched on.
3. `python scripts/deploy.py`

## Keeping the bank right

- Add a question to `content/quiz/questions.json`: the next `q0NN` id, the `page` slug, the question, 3 or 4 options with ids `a` to `d`,
  the `answer` id, and an `explain` line. For a number, set `fact` (the start of the label in the page's `facts:`) and `check` (text its
  value must contain). Then run `python scripts/check_quiz.py`.
- When an argument page changes a number, the check fails until the question is updated. The explanation shows after submit, so it must agree with the page.
- Bump `version` in the bank when questions change in a way that affects old certificates.
- The test argues the case the pages argue. Do not add a question whose right answer concedes the objection.

## Reviewing and revoking

```
npx wrangler d1 execute wts-suggestions --remote --command "SELECT code, created_at, name, score FROM certificates ORDER BY created_at DESC LIMIT 50"
npx wrangler d1 execute wts-suggestions --remote --command "UPDATE certificates SET revoked = 1, review_note = 'reason' WHERE code = 'XXXXX-XXXXX'"
```

A revoked certificate stops verifying. Delete a person's row on request (their name is the only personal data).

## The volunteer application (`/volunteer`)

The second gate. A person enters the code of their certificate; `GET /api/volunteer/check` confirms it and returns the name on it, and the form
opens. `POST /api/volunteer` stores the application (`worker/volunteer.js`, table in `infra/d1/volunteers.sql`). One application per certificate.
The certificate page links to `/volunteer?code=...`, which opens the form directly.

- **Fields:** name, email, optional Discord and GitHub names, place, languages, roles (proofreading, research, outreach, events, social media,
  translation, design and video, code and data, other), hours a week, motivation, experience, connections to disclose, how they may be named on the
  site (not at all, first name, full name), agreement to the code of conduct and consent to keep the details.
- **Code of conduct and privacy wording** live in `site/app.js` (`VOLUNTEER_CONDUCT` and the consent line). `CONSENT_VERSION` in `worker/volunteer.js`
  is stored with each application; change it when that wording changes materially.
- **Personal data:** email and the free text are personal data, stored in D1 only. Unsuccessful applications are to be deleted after 12 months, and any
  application on request (`DELETE FROM volunteer_applications WHERE id = ...`).
- **Review:** `python scripts/suggestions.py volunteers` lists new applications; `python scripts/suggestions.py vmark ID accepted|declined|waitlist|new [NOTE]` records the decision.
- **Deletion:** the form promises deletion after 12 months for anyone not accepted, and on request through the feedback form or Discord. Run `python scripts/suggestions.py vold` now and then (monthly is enough) to list the expired ones, and `python scripts/suggestions.py vdelete ID` to remove one.
- **Rules kept on purpose:** volunteers do not speak for the site in public or to the press without a maintainer's agreement for that task (outreach runs on approved messages); the form asks no stance question, since the test and the motivation box cover it; names on the site are stored as a preference only until volunteers are listed.
- **Switching it on:** `npx wrangler d1 execute wts-suggestions --remote --file infra/d1/volunteers.sql`, then deploy. It needs the certificates table and `HASH_KEY` too.
