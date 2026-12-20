# Move-In One-Page · 전입 한 장

**Tell it your move date and a few facts. Get one dated page for every office you have to visit after moving in Korea — with the law behind each row and nothing guessed.**

![Move-In One-Page board](assets/shots/01-board.png)

Moving in Korea starts one clock and hides a dozen others. The move-in
report (전입신고) is due within **14 days**; a stamped lease (확정일자) should
be done the same day; a registered pet's address must be changed within
**30 days**; the car address changes *automatically* with the move-in report
by law — unless you carry a regional plate and cross into another metro city.
Bank, card and insurance addresses change automatically: never.

Move-In One-Page turns all of that into one dated page. No account, no
server state, no personal data leaves the browser.

## What it does

| Step | What happens |
| --- | --- |
| 1. Tell it | Move date, rent / jeonse / owned, children, car, licence, pet, business. |
| 2. Rules engine | A deterministic catalog of 13 Korean move-in tasks filters by your household and computes each due date from the move date (`move ± N days`). |
| 3. Dated timeline | Buckets: overdue · today · within 7 days · within 30 days · later · no fixed date. Statutory deadlines carry a yellow **Statutory** badge; recommendations say **Recommended**. |
| 4. Why · basis · where | Every card shows why it matters, the statute or guidance it rests on, the documents to bring, the office or website, and an official link. |
| 5. Explain | "Why does this matter?" uses a local, deterministic explanation. If `MOVEIN_BEDROCK_MODEL_ID` is configured, Amazon Bedrock rephrases the task's own facts — and any reply that adds a number not in the facts is discarded. |
| 6. Take it with you | Print a one-page fridge sheet, export an `.ics` calendar (RFC 5545, all-day events), copy a share link that encodes your choices in the URL (`?p=…`), tick items off (saved locally). |
| 7. 한국어 / English | Full bilingual UI. |

### Checked against the law (2026-12-21)

| Task | Rule the app encodes | Source |
| --- | --- | --- |
| 전입신고 | within 14 days of moving | 주민등록법 제16조① |
| 우편물 전송 | tick the mail-forwarding box on the move-in form | 우편법 제31조의2 |
| 확정일자 | same day as the move-in report (lease households) | 주택임대차보호법 제3조의2② |
| 반려동물 주소 | within 30 days | 동물보호법 제15조②2호 |
| 자동차 주소 | move-in report counts as the change registration; regional plate across metros needs a separate plate change within 30 days | 자동차등록령 제22조①·②5호 |
| 운전면허 주소 | **no statutory deadline found** — shown as "no fixed date" with a prompt to update it | 도로교통법 시행규칙 별지 제55호서식 안내 |
| 은행·카드·보험 | does not change automatically — update each provider | guidance |

Where no deadline exists the app says so instead of inventing one.

## How to run

Python 3.11+; only Flask is needed (`pip install -r requirements.txt`).
The tests use the standard library only.

```bash
python3 -m movein.app          # http://127.0.0.1:5000
python3 -m unittest discover -s tests        # 35 tests
python3 scripts/shots.py       # real-browser parity check + screenshots (Playwright)
python3 scripts/demo.py        # silent captioned demo → assets/demo-silent.mp4
```

The page loads its catalog from `web/tasks.json`, exported from
`movein/tasks.py`; the browser runs the same engine in JavaScript so the app
also works as a **pure static site** (that is what `amplify.yml` deploys).
`scripts/shots.py` compares the JS engine with the Python engine for five
household profiles on every run.

## Architecture

```
movein/tasks.py    13 tasks: timing rule, who it applies to, why, basis, docs, where, link
movein/engine.py   build_plan · share-state encode/decode · ICS (RFC 5545, 75-octet folding)
movein/explain.py  local explanation + optional Amazon Bedrock Converse with a number guard
movein/app.py      Flask: /, /tasks.json, /api/plan, /api/explain, /api/ics, /api/health
web/index.html     single self-contained bilingual page (no external scripts or fonts)
web/tasks.json     exported catalog the page loads
amplify.yml        AWS Amplify Hosting config — serves web/ as a static site
docs/              SUBMISSION.md · DEMO-SCRIPT.md · DEPLOY-AMPLIFY.md · ARCHITECTURE.md
```

## Limits, stated honestly

* A general checklist, not legal advice. Statutes were checked on 2026-12-21;
  confirm the final deadline and documents at 주민센터, Gov24 or the agency.
* The Bedrock explainer path is covered by unit tests with an injected
  client; a live Bedrock call was **not** made in this environment (no AWS
  credentials here). The app works fully without it.
* The live AWS Amplify deployment and the AWS Agent Toolkit proof (Amplify
  skill) are account-owner steps — see `docs/DEPLOY-AMPLIFY.md`.

## License

MIT — see [LICENSE](LICENSE).
