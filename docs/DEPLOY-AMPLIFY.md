# Deploying on AWS Amplify Hosting

The app is a pure static site (`web/index.html` + `web/tasks.json`), so
Amplify Hosting can serve it with no build step. `amplify.yml` at the repo
root points the artifact at `web/`.

## What the hackathon requires (and who does it)

| Requirement | Status | Who |
| --- | --- | --- |
| 1. Amplify skill installed in AWS Agent Toolkit, used to build the app | **Not done** — needs an AWS Builder Center profile and the Agent Toolkit | Account owner (재현님) |
| 2. Web app deployed on AWS Amplify (free tier) | **Ready to deploy** — repo + `amplify.yml` prepared | Account owner |
| 3. Live public URL | After deploy | Account owner |
| 4. GitHub repo + README | Prepared locally — push pending repo creation | Account owner |
| 5. Demo video < 3 min | Silent captioned draft recorded (`assets/demo-silent.mp4`); record the builder's own voice | Account owner |
| 6. Article 500+ words | Draft written: `docs/ARTICLE.md` | Review + paste |
| 7. Category tag | Suggested: `#daily-life-enhancement` | On submission |
| 8. Original work, not published before | Yes — brand-new app, first public release here | — |

## Steps for the account owner

1. **Create a builder.aws.com profile** (18+; Korea is an eligible country).
2. **Install the Amplify skill in the AWS Agent Toolkit** and keep a
   screenshot or log showing the skill installed and used (requirement 1).
3. **Create the GitHub repository** `LionWooo/movein-onepage` (public) and
   push this folder (the agent's GitHub connection could not create repos:
   `Resource not accessible by integration`).
   ```bash
   cd movein-onepage
   git init -b main && git add -A && git commit -m "Move-In One-Page: Korean move-in checklist (AWS Amplify Your Ideas 2027)"
   git remote add origin https://github.com/LionWooo/movein-onepage.git
   git push -u origin main
   ```
4. **AWS Console → Amplify → Host an app → GitHub** → pick
   `LionWooo/movein-onepage`, branch `main`. Amplify reads `amplify.yml`,
   serves `web/`, and gives a public `https://main.<id>.amplifyapp.com` URL.
   No environment variables are needed — the page works with the in-browser
   rules engine.
5. **Open the live URL** in a private window: the board should render 8–13
   cards for the default household, in under 3 minutes. That satisfies
   requirement 3.
6. **Optional AWS extra (Amazon Bedrock explainer).** `movein/explain.py`
   already calls Bedrock's Converse API when `MOVEIN_BEDROCK_MODEL_ID` is
   set (`converse` permission). To use it on Amplify, run `movein/app.py`
   behind a Lambda/API Gateway (e.g. AWS SAM or Amplify Gen 2 function) and
   proxy `/api/explain`. Without it, the explainer falls back to the local
   rules text — nothing breaks. This path was unit-tested with an injected
   client but not called against live Bedrock here (no AWS credentials in
   the build environment).
7. **Record the video** (< 3 min, `docs/DEMO-SCRIPT.md`) and update the
   article (`docs/ARTICLE.md`) with your real "aha" moment.
8. **Submit on AWS Builder Center**: title, repo URL, live URL, video URL,
   article, tag `#daily-life-enhancement`, and the Agent Toolkit proof.
   Deadline: **2027-01-16 16:59 KST** (Jan 15, 2027 11:59 PM PST).

## Cost to run

Static hosting only: no server, no database, no API calls in the default
path. At personal traffic this sits inside Amplify Hosting's free tier; if
the optional Bedrock explainer is enabled, each explanation is one short
prompt to the chosen model (sub-cent per call at typical usage — state your
actual model in the submission article).
