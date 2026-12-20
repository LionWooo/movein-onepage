# One page for the two weeks after you move

*(Draft article for the AWS Builder Center submission — 560+ words. Replace the marked "aha" line with what actually surprised you while building.)*

## What I built

**Move-In One-Page** (전입 한 장) is a small, bilingual web app for households
moving home in Korea. You enter the move-in date and six facts — rent,
jeonse or owned; children; a car; a driving licence; a pet; a business — and
it returns one dated page of everything you have to do, sorted by deadline,
with the law behind each row, the documents to bring, and the office or
website to visit. It prints as a single fridge sheet, exports the dated items
to your phone calendar as an `.ics` file, and turns your choices into a
shareable link. There is no account and no tracking; in its default
deployment it is just two static files on AWS Amplify Hosting.

## Why it matters

Moving in Korea is not one errand. It is a small project with hidden clocks.
The move-in report (전입신고) is due within 14 days under the Resident
Registration Act. For a renter, the lease should be stamped (확정일자) the
same day, or the deposit protection that the Housing Lease Protection Act
offers starts later than it should. A registered pet's address must be
updated within 30 days under the Animal Protection Act. And the car? Most
people assume it needs a separate trip — but article 22 of the Auto
Registration Decree treats the move-in report itself as the change
registration, except when a regional number plate crosses into another
metro city. Meanwhile banks, card issuers and insurers change nothing
automatically. The information exists, scattered across statutes and
community-centre counter conversations, usually discovered after a missed
deadline.

I have watched people walk into a community centre holding the wrong papers,
or ask which form covers the lease stamp. The project turns that counter
knowledge into a deterministic checklist that anyone can run before they
pack.

## The build

The core is a plain rules engine: 13 tasks, each with a timing rule relative
to the move date (`move − 5 days` to book internet transfer, `move + 14` for
the move-in report, `move + 30` for a pet's address), a `requires` filter
for the household, and a basis checked against official sources on
2026-12-21. The same engine runs in Python (Flask API, tests) and in the
browser, so the app can be hosted as a static site on AWS Amplify Hosting
with no backend. `scripts/shots.py` compares both engines on five household
profiles in a real browser and fails if a single due date or bucket differs.

For plain-language explanations the app first uses a local, deterministic
explanation built from the task's own fields. Optionally, Amazon Bedrock's
Converse API can rephrase those facts — with a guard that rejects any reply
containing a number not present in the facts, falling back to the rules text.

## The "aha" moment

**Aha (replace with your own):** the hardest design decision was not adding
a task, it was *subtracting* one. I wanted a row for "change the driving
licence address within 30 days", because every blog says so. When I went
looking for the statute and the fine, they were not there — only a form
notice advising people to update it promptly. So the card now says "no
fixed date — recommended" instead of a fake deadline. A checklist that
invents deadlines is worse than no checklist. In the same pass, the car row
got *smaller* too: the move-in report already handles it in most cases.

## A tip that helped

Check the primary text, not the summary blog. `easylaw.go.kr` (찾기 쉬운
생활법령) and the Auto Registration Decree article 22 settled three
questions in ten minutes, and the AWS Amplify Hosting docs made a static
deployment reproducible with one `amplify.yml`. Keeping the browser engine
in sync with the Python engine via a parity script saved more debugging time
than any single feature.

## What I learned and would do differently

Rules code is easy; knowing when *not* to state a rule is the real work.
Next time I would start with the statutory texts first and only then write
the catalog, instead of fact-checking rows after they looked polished. I
would also add a "ask your 주민센터" print line earlier, since local
practice can differ by district.

## What it costs to run

The default deploy is static files on AWS Amplify Hosting — no server, no
database, no API calls, comfortably inside the free tier for personal
traffic. If the optional Amazon Bedrock explainer is enabled, each
explanation is one short prompt, well under a cent per call at typical use.
