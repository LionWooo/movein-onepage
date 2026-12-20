# Demo video script — under 3:00 (target 2:20)

Record with the builder's own voice (English). Screen: `python3 -m movein.app`
→ http://127.0.0.1:5000 (or the live Amplify URL). Silent base:
`assets/demo-silent.mp4`.

| Time | Screen | Voice |
| --- | --- | --- |
| 0:00–0:15 | Open on the board with the rent+child+car sample, move date 2027-01-10 | "Moving in Korea starts a 14-day clock for the move-in report — and hides a dozen more deadlines. Miss one and it is a fine, a lost deposit protection, or a notice that never arrives." |
| 0:15–0:35 | Left panel: pick move date, toggle rent/jeonse, tick child, car, licence | "Tell it your move date and a few facts. That is all. Everything runs in the browser — no account, no personal data leaves the page." |
| 0:35–1:05 | Scroll the timeline: D-5 internet, D-0 lease stamp, D-14 move-in report, D-30 car and pet, undated rows | "A deterministic rules engine filters 13 tasks to your household and computes each due date from the move date. Statutory deadlines get a yellow badge. Here is the 14-day move-in report, the lease stamp for the same day, and the pet update within 30 days." |
| 1:05–1:30 | Open "Documents & where" on the car row | "Each row shows its statute, documents and office. And it is honest: the car address changes automatically with the move-in report by law — but a regional plate across metro cities does not. For the driving licence, no statutory deadline exists, so the app says 'no fixed date' instead of inventing one." |
| 1:30–1:55 | Click "Why does this matter?" | "Ask why, and it explains from the task's own facts. If Amazon Bedrock is configured, it only rephrases those facts — any reply that adds a number that is not in the facts is discarded and the rules answer stands." |
| 1:55–2:15 | Print one-page, download .ics, copy share link | "Print one page for the fridge, export the dated items to your phone calendar, or send a link that carries the household in the URL. Ticking items off stays on your device." |
| 2:15–2:30 | Toggle 한국어, end on repo URL | "Korean for the person actually moving, English for anyone helping. 35 tests, JS and Python engines agree on five profiles, zero console errors. github.com/LionWooo/movein-onepage — deployed on AWS Amplify Hosting." |

## Recording checklist

- [ ] Close other tabs; 1280×800 or 1920×1080; browser zoom 100%.
- [ ] Start with the rent+child+car sample and move date 2027-01-10 (or today+20).
- [ ] Show one "Why does this matter?" and one "Documents & where".
- [ ] Mention the AWS Amplify deployment and that the default path is static.
- [ ] Upload public YouTube (unlisted is not enough for most judges; public is safe) under 3 minutes.
