# AWS Amplify Your Ideas Hackathon — submission draft

- **Event**: Amplify Your Ideas — AWS Builder Center
  <https://builder.aws.com/build/hackathons/f6996585-e410-3e91-911c-cffaf779e7ae/amplify-your-ideas>
- **Deadline**: Jan 15, 2027 11:59 PM PST = **2027-01-16 16:59 KST**
- **Eligibility checked**: 18+ with a builder.aws.com profile; Korea is an eligible country; solo or team up to 5; one entry; free.
- **Category tag**: `#daily-life-enhancement` (fallback: `#social-good`)
- **Awards**: 5 category champions $15,000 + $5,000 AWS credits; 5 runners-up $5,000 + $5,000 credits.
- **Timeline**: projects due Jan 15 → Gate 1 (AI + human, top 100) week of Jan 18 → Gate 2 (human, 50 finalists) week of Jan 25 → finalists refine for one week → Gate 3 week of Feb 8 → winners week of Feb 22, 2027.
- **Scoring (25% each)**: technical innovation & originality · craft & execution (public URL reliability, UI, repo, README) · usefulness & impact · creativity & storytelling (article + video).

> ⛔ Not submitted. The AWS account steps (builder profile, Amplify skill
> proof, Amplify deploy, voice-over video, article paste, submit button) are
> the owner's — see `docs/DEPLOY-AMPLIFY.md`.

---

## 1. Short pitch (submission card)

> In Korea, moving starts a 14-day clock for the move-in report and hides a
> dozen more deadlines. Move-In One-Page turns your move date and household
> into one dated checklist with the statute behind every row — rules-based,
> bilingual, no account, no PII.

## 2. Project description (long form)

Moving in Korea starts one clock and hides a dozen others. The move-in report
(전입신고) is due within 14 days. A stamped lease (확정일자) should be done
the same day. A registered pet's address must be updated within 30 days. The
car's address changes automatically with the move-in report by law — unless
you carry a regional plate and move to another metro city. Banks, card
issuers and insurers never update automatically.

**Move-In One-Page** is a static web app (Flask locally, plain HTML/JS on
AWS Amplify Hosting) that turns a move date and six household facts into one
dated page:

- **Deterministic rules engine** — 13 tasks, each with a timing rule relative
  to the move date, a `requires` filter (tenure, children, car, licence, pet,
  business), and a statutory basis checked on 2026-12-21 (주민등록법 제16조,
  주택임대차보호법 제3조의2②, 자동차등록령 제22조①·②5호,
  동물보호법 제15조②2호, 우편법 제31조의2).
- **Honest about what is not law** — where no statutory deadline was found
  (e.g., the driving-licence address) the card says "no fixed date" and
  labels it *Recommended* instead of inventing a deadline.
- **Why · basis · documents · where** — every row carries its statute,
  documents, office and an official link.
- **Explain** — a local deterministic explanation for each row, with an
  optional Amazon Bedrock Converse path that is only allowed to rephrase the
  task's own facts; any reply containing a number not in the facts is thrown
  away.
- **Take it with you** — print a one-page fridge sheet, export an `.ics`
  calendar, copy a share link that encodes the household in the URL
  (`?p=…`), tick items off locally.
- **Bilingual** — 한국어 / English.
- **No account, no tracking, no server state** — the default deploy is static
  files only; calculations run in the browser.

Measured on the bundled profiles (today = 2026-12-21, move-in = 2027-01-10):
rent + elementary child + car + licence → **11 items** (4 due within 30 days,
4 later, 3 undated); own + pet → 8 items. 35 automated tests pass; the
browser engine matches the Python engine on all 5 profiles checked by
`scripts/shots.py`; zero console/page errors.

## 3. Requirement checklist

| # | AWS requirement | Where it stands |
| --- | --- | --- |
| 1 | Amplify skill installed in AWS Agent Toolkit + used | **Owner step** (needs builder.aws.com profile) |
| 2 | App deployed on AWS Amplify free tier | `amplify.yml` ready; **owner step** |
| 3 | Live public URL | after deploy |
| 4 | GitHub repo + README | Local repo committed; **repo creation returned 403** for the agent (`Resource not accessible by integration`) → owner creates `LionWooo/movein-onepage` and pushes |
| 5 | Demo video < 3 min | Silent captioned draft `assets/demo-silent.mp4`; narration script `docs/DEMO-SCRIPT.md` → record voice |
| 6 | Article 500+ words | Draft `docs/ARTICLE.md` (~560 words) → personalise the "aha" line |
| 7 | Category tag | `#daily-life-enhancement` |
| 8 | Original work | Yes — first release |

## 4. Submission form fields

| Field | Value |
| --- | --- |
| Project title | Move-In One-Page (전입 한 장) |
| Category tag | `#daily-life-enhancement` |
| GitHub repository | https://github.com/LionWooo/movein-onepage *(after push)* |
| Live app URL | `https://main.<amplify-app-id>.amplifyapp.com` *(after Amplify deploy)* |
| Demo video | `____` (YouTube/public link, < 3 min, builder's own voice) |
| Article | `docs/ARTICLE.md` (paste into the project / Builder Center post) |
| Agent Toolkit proof | screenshot of the Amplify skill installed in AWS Agent Toolkit |
| Tech stack | HTML/CSS/JS (no framework), Python 3.12 Flask for local/API path, AWS Amplify Hosting; optional Amazon Bedrock (Converse) |
| AI use disclosure | Built with an AI coding assistant; the runtime app is deterministic rules code; the optional explainer uses Amazon Bedrock with a fact-only guard. |

## 5. Evidence in the repo

- `assets/shots/01-board.png` … `07-mobile-full.png` — real browser captures
  (Playwright, 1280×900 & 390×844), desk + mobile + Korean + print view.
- `assets/demo-silent.mp4` — ~45 s captioned screen walkthrough.
- `tests/` — 35 tests: rules engine, share state, ICS, Flask API, explainer guard.
- `scripts/shots.py` — JS/Python parity check + share-link round trip + ICS download.
