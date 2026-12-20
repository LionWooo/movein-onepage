# Architecture — Move-In One-Page

```
                    ┌──────────────────────────────┐
   browser ────────▶│ web/index.html (self-contained)│
                    │  ├ tasks.json → rules engine  │  ← pure JS engine (static path)
                    │  ├ print view / ICS / share link│
                    │  └ explain → fetch api/explain │
                    └──────────────┬───────────────┘
                                   │ (optional, when Flask/API is present)
                    ┌──────────────▼───────────────┐
                    │ movein/app.py (Flask)          │
                    │  /api/plan   /api/explain      │
                    │  /api/ics    /api/health       │
                    └───────┬─────────────┬─────────┘
                            │             │
                  movein/engine.py   movein/explain.py
                  (dates·ICS·state)  (rules text; optional Bedrock Converse
                                      with a "no new numbers" guard)
                            │
                  movein/tasks.py  → scripts/export_tasks.py → web/tasks.json
```

## Why two engines

AWS Amplify Hosting serves static files. To satisfy "a live public URL" with
zero account risk, the default deployment is static: the browser carries the
same rules engine as the Python tests. `movein/tasks.py` is the single source
of the catalog; `scripts/export_tasks.py` writes `web/tasks.json`; a unit
test asserts the two are byte-identical, and `scripts/shots.py` compares the
computed plan (item order, due dates, buckets, day counts) of both engines
for five profiles.

## Data flow

1. `build_plan(profile, move_date, today)`:
   - filters tasks by `requires` (tenure / children / vehicle / license / pet / business),
   - computes `due_date` from `timing.kind` (`before_days`, `on_day`, `within_days`, or none),
   - assigns a bucket: `overdue` · `today` · `week` (≤7) · `month` (≤30) · `later` · `anytime`,
   - sorts by `(due_date, catalog order)` with undated rows last.
2. Share state: `base64url(JSON{v, move, tenure, children, vehicle, license, pet, business})`
   in `?p=`; decoded defensively, invalid tokens are ignored.
3. ICS: one all-day VEVENT per dated row (`VALUE=DATE`), RFC 5545 escaping,
   75-octet folding, CRLF; undated rows skipped.
4. Explain: `local_explanation` is deterministic. With `MOVEIN_BEDROCK_MODEL_ID`
   set, `explain.py` calls Bedrock `converse` with only the task facts; a reply
   is accepted only if it is 30–700 characters and introduces no number absent
   from the facts. Otherwise the rules text is returned with `source: "rules"`.

## Verification

- `python3 -m unittest discover -s tests` → 35 tests (engine, share state,
  ICS, export parity, Flask API, explainer guard).
- `python3 scripts/shots.py` → JS/Python parity × 5 profiles, share-link
  round trip, `.ics` download, screenshots; fails on any console/page error.
- `python3 scripts/demo.py` → captioned silent walkthrough (webm → mp4).
