# Submission checklist

Updated 29 Nov, after the official pages were read for the first time (earlier versions could not reach them). Full reasoning and sources: `reports/Wispr hackathon fit check.md`.

## What each source is, and how far it can be trusted

| Source | What it is | Trust |
|---|---|---|
| Official landing page `hackos.scaler.com/wispr/` | Public marketing page, read in full on 29 Nov | First-hand, but it can lag the live dashboard |
| `.../dashboard.html` | A **design prototype**: it says "Preview only", its scores are "simulated", and its cutoff and timezone are "TBD". It contradicts the landing page on Round 1 dates | A hint about labels only. Do not take dates from it |
| Your screenshot of the live brief | What you see logged in | The most reliable for Round 2 deadline and deliverables |
| Participant repos, press, search snippets | Second-hand | Useful for conventions, never for rules |

## What the official text says (and what it settles)

| Item | Landing page | Dashboard prototype | Your screenshot |
|---|---|---|---|
| Deadline | "29 Nov: Submit your build" | "Round 2 closes 30 Nov", "your 3-day build 27 to 30 Nov" | 30 Nov 11:59 pm, no timezone |
| Deliverables | Per-round, "shared when the round goes live" | Codebase on the Docker template; Live link working until 2 Dec; Video walkthrough, public link; Idea deck on your theme | Public GitHub that starts with no secret keys; YouTube demo up to 3 minutes; PDF deck (problem, users, dependencies, launch plan); live link optional with a small bonus |
| Judging | "Shared in that round's details when it goes live" | A link "How builds are evaluated" (text not on the page) | Not shown |
| Shortlist, finale | Shortlist 2 Dec; finale 13 Dec on campus: shortlisted teams "build and demo in person" | Same | Not shown |
| Eligibility | Students and working professionals in India, 18 or over; solo or up to 3 | Team changes lock when Round 2 starts | Submit once |
| AI tools | "Yes. Use the editor, terminal and AI tools you like, such as ChatGPT, Claude or Cursor" | Wispr Flow matching "only affects R1 prize eligibility" | Not shown |

**The four old open questions:**

1. **Deadline.** Still a conflict between 29 Nov (landing page) and 30 Nov (prototype and your screenshot). **Treat tonight, 29 Nov, as the real deadline.** Submitting a day early costs nothing; a day late may not count. The timezone is assumed to be IST.
2. **Wispr Flow.** The only enforcement the official text shows is a Wispr Flow check that "only affects R1 prize eligibility". Round 2 is described as "build your answer by voice". Nothing official makes Flow a Round 2 submission rule, but nothing rules it out either: if your dashboard says otherwise, follow the dashboard.
3. **One shared problem statement.** Confirmed, and **not** a conflict. The landing page says Round 2 is "one problem statement for everyone, rooted in a real Indian need"; your screenshot is that statement (do by voice something people do today by typing, tapping or filling forms), after which each team picks a track. MaalCheck is on the **Livelihoods and small business** track, whose card gives *voice bookkeeping for shopkeepers* and *digital tools for India's kirana stores* as examples.
4. **Edit or resubmit.** No official source allows it in Round 2. Treat the submission as **one-shot**, and the team as locked after it.

## Things only you can do, in this order

1. **Open your logged-in dashboard** and read, word for word: **See what to build**, **How builds are evaluated**, and the submit form (it shows the exact deadline and timezone, and the Docker template). Paste them to me and I will line the project up against them. This is the one thing nothing else can replace.
2. **Look at the Docker template** if it is shown. No public template exists, so I could not check against it. We have a root `Dockerfile` and `docker-compose.yml` (one service, port 8000, `docker compose up --build`, no `.env`, health on `/healthz`), which matches what other participants built, but yours may differ.
3. **Test real speech on a phone** in Chrome: Hindi, Hinglish, English, some noise. Then `curl http://localhost:8000/api/export/utterances.json > field.json` and `python scripts/measure.py --file field.json`, and put the numbers (and what was not measured) in the README and on slide 5. This is the biggest thing never tested.
4. **Record the video** following `docs/DEMO.md` (the kirana delivery), 3 minutes or less, real spoken input. Upload to YouTube as public or unlisted and open the link in a private window.
5. **Decide the live link.** It is "working until 2 Dec", and 13 Dec if you are shortlisted. Either deploy it and keep it awake (`docs/DEPLOY.md`, `.github/workflows/keepalive.yml`, set `MAALCHECK_PIN`), or leave it out. A link that is asleep or shows a login wall is worse than none.
6. **Say how you built it.** The README says it was written with an AI coding assistant. If you dictated any of it with Wispr Flow, say that in your own words, and only if true. Flow is a dictation layer, not an API: do not describe the product as "powered by Wispr".
7. **Submit once, today.** Keep the confirmation.

## Already handled in the repository

- Public, keyless, `docker compose up --build`; CI starts it from a clean clone and runs the tests and the browser test in light and dark, with and without a PIN.
- Health answers on `/healthz`, `/health` and `/api/health`.
- A kirana delivery (`CH-2026-0533`, Hindi and Hinglish items, a wholesale distributor) for the Small business track, plus the builder's dock.
- Typed sample lines when a browser cannot listen, so a judge can still run the demo.
- Deck, README and demo script say what is true: AI-assisted, typed and synthetic test lines, real speech not yet measured. The deck's numbers come from running the tests and the harness.
- `tests/test_measure_gate.py` fails the build on any silent error in the labelled lines and checks the README quotes the real numbers.

## Not verified here

- The Docker image build and `docker compose up`: there is no Docker daemon in the build environment. CI does it from a fresh clone; I could not see whether it is green.
- Voice on a real phone.
- The judging criteria, the exact timezone, the edit policy and the finale task: all behind your dashboard.
