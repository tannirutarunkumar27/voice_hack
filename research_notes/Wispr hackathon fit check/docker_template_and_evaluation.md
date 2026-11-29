# India Runs on Voice (Scaler x Wispr Flow) Round 2: "Docker template", live link, video, deck, and evaluation

Research date: 2026-11-29. Tags: [read] = I fetched and read the file or page itself (raw.githubusercontent.com via curl, or github.com via WebFetch, which summarises with a small model so quotes are as returned). [snippet] = only a search-result description or search-engine summary. [local] = taken from the two local official-text files supplied (landing page text and dashboard prototype text; I did not re-fetch hackos.scaler.com).

Access notes: hackos.scaler.com not reachable (per brief). No code search on GitHub (needs sign-in). `gh api` for repo search works; `gh api` for issues/contents of a specific repo returns 403 ("not enabled for this session"). raw.githubusercontent.com via curl works. Sample size for the participant-repo statistics: 137 README files (of 142 repos found by 5 GitHub repository searches), plus 8 docker-compose.yml/Dockerfile pairs read in full. This is a sample, not a census (search indexes about 330 matching repos per the earlier pass).

## Is there a public "Docker template" repo or starter for this hackathon, and what is in it?

### Takeaway
I found no public Docker template, starter, or template repo from Scaler or Wispr. Searches on GitHub (repositories, issues, READMEs) and the web return nothing, and not one of 137 participant READMEs uses the phrase "Docker template". Its contents are therefore unknown; do not assume any file, port or health endpoint is mandated. The only official wording is the dashboard line "Codebase: On the Docker template" (no further text).

### Cited Findings
- Official dashboard prototype text, Round 2 card: "Codebase On the Docker template / Live link Working until 2 Dec / Video walkthrough Public link / Idea deck On your theme / See what to build -> How builds are evaluated". Nothing else on the template (no repo name, link, file list). [local] — official_dashboard_prototype_text.txt (the page is a prototype with "Preview only / Not part of the page" test controls, so wording may differ in production)
- Landing page FAQ: "05 What do I submit? Each round has its own rules. We'll share them with each round when it goes live." and "07 How are entries judged? The evaluation criteria for each round are shared in that round's details when it goes live." No Docker, template, live link or deck wording on the public landing page. [local] — official_landing_page_text.txt
- GitHub repository searches returned zero template repos: queries "India Runs on Voice template", "wispr scaler docker template", "build-out-loud scaler wispr", "scaler wispr hackathon starter docker compose" each returned 0 results (is_template is false for every hackathon repo returned by broader searches such as "scaler wispr hackathon", 57 results, and "india runs on voice", 48 results). [read] — GitHub repository search via gh api
- README full-text search for "docker template" with wispr, and with scaler plus hackathon, returned no hackathon-related repo (matches were unrelated: a macOS dictation app, a Laravel docker template, awesome-lists). [read] — GitHub repository search via gh api
- Issue search for "India Runs on Voice" returned only two issues: JannetEkka/DSProjects#89 (a participant's Round 1 tracker) and ishanavasthi/clinicflow#6; neither mentions a template. [read] — GitHub issue search via gh api
- Grepping 137 participant READMEs for "docker template" returned 0 hits; grepping for "template" near docker/round 2/organiser/Scaler returned only unrelated awesome-star lists. [read] — local grep of fetched READMEs (repo list: scratchpad repos.txt)
- A web search (extended mode) for the dashboard phrases returned no page with a "Docker template"; the one summary that restated rules said judges "clone the public repo, run docker compose up with no keys, and the main screen must start" (this is a participant's issue, see next section) and that no source specified a "hosted live link or a walkthrough video format". [snippet] — [web search summary](https://hackos.scaler.com/wispr/)

### Inferences
- "On the Docker template" most plausibly means: the repo builds and starts as a Docker/Compose project in the same way participants already read it ("clone, `docker compose up`, no keys, main screen appears"). That is an interpretation of 110 READMEs, not a published spec.
- It may also be a literal organiser-provided starter (Dockerfile + compose) shown to participants only on the logged-in Round 2 page. Nothing public confirms or denies that. If one exists, its file list would only be visible on the dashboard.

### Gaps
- No official or participant-quoted file list, port, health endpoint, env convention or README sections for a "Docker template". Needs the logged-in Round 2 page ("See what to build") or the problem-statement page.

## How participant repos satisfy "on the Docker template": common layout, ports, keyless proof, CI

### Takeaway
Participants uniformly read it as "public repo that boots with `docker compose up` (or `up --build`) with no `.env` and no keys, showing the main screen". Common conventions: a root `Dockerfile` plus root `docker-compose.yml`, one `build: .` service, a host port mapped to 3000/8000/8080, optional keys passed as `${KEY:-}` (empty default), a `/health` or `/healthz` or `/api/health` endpoint, and a "key not set" banner. Only a minority (Samjho, bol-order-bol) run a fresh-clone compose job in CI.

### Cited Findings
- Participants' rule statement (secondary, a team's own Round 2 issue): "The rule: judges clone the public repo, run `docker compose up` with no keys, and the main screen must start." Same issue: "Round 2 is live: build due 30 Nov, 11:59 PM; submit once." and the other deliverables are "a demo video of 3 minutes or less, and a pitch deck PDF covering ... problem/solution, users and how many, dependencies and what happens if they fail, and the launch plan." The page does not state a live link, judging criteria or a "Docker template" item. [read] — [Nah-I-d-hack/wispr-hackathon-2026 issue #84](https://github.com/Nah-I-d-hack/wispr-hackathon-2026/issues/84)
- Same team, issue #90: PR #83 titled "docker compose up, runs without keys (Round 2 build requirement)"; "A judge on Windows is a real possibility." (they fixed CRLF line endings in deploy/start.sh breaking the container; the Dockerfile has `sed -i 's/\r$//' deploy/start.sh`). [read] — [issue #90](https://github.com/Nah-I-d-hack/wispr-hackathon-2026/issues/90) and [Dockerfile](https://raw.githubusercontent.com/Nah-I-d-hack/wispr-hackathon-2026/main/Dockerfile)
- Checklist in a participant README (Voice Sahayak): "Public GitHub repo, starts with **no secret keys**, Dockerfile + `docker-compose.yml` included -- `docker compose up` works on a new machine with no `.env` file."; "Pitch deck PDF (<= 10 MB): problem, users, what it depends on, launch plan"; "YouTube demo link (public/unlisted, <= 3 min ...)"; "Repo kept public until 2 Dec (results / finale shortlist)."; "Deadline: 30 Nov, 11:59 PM. Submit only once -- no resubmission." (participant's words; the "<= 10 MB" and "no resubmission" are not confirmed officially). [read] — [Pranav-Chaudhari07/voice-sahayak-for-scaler README](https://raw.githubusercontent.com/Pranav-Chaudhari07/voice-sahayak-for-scaler/main/README.md)
- Another checklist (bolke-kaam) names the four dashboard items directly: "Public repo / YouTube video walkthrough / Idea deck / Deployed link -- optional"; "Deadline: Mon 30 Nov 2026, 23:59 IST." [read] — [rsaxena3011/bolke-kaam README](https://raw.githubusercontent.com/rsaxena3011/bolke-kaam/main/README.md)
- Earlier-pass restatements (not re-read now): Samjho BUILD_LOG "public GitHub that starts with docker compose and no keys," "code written in the window (300+ lines)," "an optional live link tested by the organisers until 2 Dec"; bol-ke-order "Required: public GitHub repository with Docker Compose and keyless startup ... Live link optional." [read in earlier pass] — [Samjho BUILD_LOG](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docs/BUILD_LOG.md), [bol-ke-order](https://github.com/chetankukreja4/bol-ke-order-scaler-round-2)
- Prevalence in my 137-README sample: 110 contain "docker compose up"; 76 mention `.env.example`; 30 mention `/health` or `/healthz`; localhost ports mentioned (counts of mentions, not repos): 3000 x131, 8000 x52, 8080 x47, 5173 x15 (Vite dev), 5000 x4, 8010 x3. [read] — local grep of fetched READMEs
- Compose layouts read in full (8 repos): all have `build: .` on the app service, `ports:` mapping the app to one host port, and optional keys as empty defaults. Quoted examples:
  - Samjho: header comment "One command: docker compose up --build, then open http://localhost:7860 / Every key is optional. Without keys the app still starts and shows its main screen; features that need a key say 'not set'."; env `SARVAM_API_KEY: ${SARVAM_API_KEY:-}` etc.; `restart: unless-stopped`; Dockerfile `FROM python:3.11-slim-bookworm`, `EXPOSE 7860`, `HEALTHCHECK ... /healthz`, `CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT}`. [read] — [docker-compose.yml](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docker-compose.yml), [Dockerfile](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/Dockerfile)
  - Bolo (Nah-I-d-hack): ports `"8000:8000"`; healthcheck `urllib.request.urlopen('http://localhost:8000/v1/health')` every 10 s, 6 retries; keys `${GEMINI_API_KEY:-}`, `${WISPR_API_KEY:-}`; Whisper model baked into the image so first start needs no download. [read] — [docker-compose.yml](https://raw.githubusercontent.com/Nah-I-d-hack/wispr-hackathon-2026/main/docker-compose.yml), [Dockerfile](https://raw.githubusercontent.com/Nah-I-d-hack/wispr-hackathon-2026/main/Dockerfile)
  - Order Kural: port 8000, `SARVAM_API_KEY: ${SARVAM_API_KEY:-}` with comment that it "works on every Compose v2 version", healthcheck `curl -fsS http://localhost:8000/health`, named volume `orderkural-data`; Dockerfile `python:3.12-slim`. [read] — [docker-compose.yml](https://raw.githubusercontent.com/kb2326/order-kural/main/docker-compose.yml)
  - BolKhata: port 3000, `LLM_API_KEY: ${LLM_API_KEY:-}`, `init: true`, Dockerfile `node:22-alpine` with `HEALTHCHECK ... /api/health`, runs `USER node`, no npm install. [read] — [docker-compose.yml](https://raw.githubusercontent.com/trupti328/bolkhata/main/docker-compose.yml)
  - VoiceOPD: multi-service (app, Postgres 16, Whisper, Piper) with `env_file: - path: .env  required: false` and DB credentials baked into compose; app deliberately does not wait for whisper/piper (falls back to mock/browser voice). [read] — [docker-compose.yml](https://raw.githubusercontent.com/Prathamesh9284/voiceopd-india-runs-on-voice/main/docker-compose.yml)
  - BolSehat: static React build served by nginx, `"8080:80"`, `curl -f http://localhost/` healthcheck, base images pinned by digest. [read] — [docker-compose.yml](https://raw.githubusercontent.com/amankumar7571/bolsehat/main/docker-compose.yml)
  - voice-khata (3000, Node 22 alpine multi-stage), BoliGuard (3000, Next.js standalone, optional key commented out). [read] — [voice-khata](https://raw.githubusercontent.com/OmxKamesh/voice-khata/main/docker-compose.yml), [BoliGuard](https://raw.githubusercontent.com/Rahulrachu/BoliGuard/main/docker-compose.yml)
- How "keyless start" is proved: Samjho's CI job `fresh-clone-boot` (comment: "What a judge does: clone, docker compose up with no keys, open the main screen."): `docker compose up --build -d`, poll `curl -fsS http://localhost:7860/healthz` up to 60 x 2 s, then `curl -fsS http://localhost:7860/ | grep -q "Samjho"` and `curl -fsS .../api/status | grep -q "SARVAM_API_KEY not set"`, then `docker compose down`. Separate `tests` job runs pytest. [read] — [Samjho .github/workflows/ci.yml](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/.github/workflows/ci.yml)
- Keyless-fallback phrasing in READMEs: "Key not set -- using fallback" status rows (hajri-call), "key not set" banner (Order Kural, Bolo), calm "key not set" note (dawashield-voice), browser Web Speech API / typed input when no STT key. [read] — [Rudransh-03/hajri-call](https://github.com/Rudransh-03/hajri-call), [micneeraj/dawashield-voice](https://github.com/micneeraj/dawashield-voice) (READMEs in local fetch set)

### Inferences
- MaalCheck should match the dominant pattern: root `Dockerfile` + root `docker-compose.yml`; a single service `build: .`; map one port (3000 or 8000 are most common; 8080 for nginx static); all keys as `${KEY:-}`; no required `.env` (use `env_file` with `required: false` if any); `/health`-style endpoint; main screen renders and typed/browser-speech fallback works with no keys; a visible "key not set" status rather than a crash.
- Make the build robust for a judge on Windows/Apple Silicon: LF line endings for shell scripts (Bolo's CRLF failure), no host-specific paths, no required downloads at first start that can time out (Bolo bakes the Whisper model in; VoiceOPD lets the app start before models finish).
- A CI fresh-clone job like Samjho's is cheap proof and mirrors what participants believe judges do; it is a participant convention, not an official requirement.

### Gaps
- Whether judges actually run the compose file, or an automated script does, is not stated in any official source; the "judges clone ... run docker compose up" sentence comes from one team's issue (CyberRik/Nah-I-d-hack), whose source for it is unknown (probably the Round 2 brief on the dashboard).
- Compose version, resource limits, port conventions, and whether a Dockerfile-only (no compose) repo is accepted: unknown.

## Live link ("Working until 2 Dec"): how it is likely checked, cold starts, sleeping hosts

### Takeaway
No source says how the live link is checked. The dashboard says "Working until 2 Dec" (the shortlist date) and participants treat it as optional and tested by organisers until then; a free host that sleeps is a known risk and participants mitigate with keep-alive pings, scripted fallbacks, or non-sleeping hosts.

### Cited Findings
- Official wording: "Live link Working until 2 Dec" on the Round 2 card; landing page timeline: "27 Nov Problem statement goes live / 29 Nov Submit your build / 2 Dec Shortlist announced" (note: the earlier pass found the same page's search summary says "30 Nov Submit your build"; participant repos say 30 Nov 11:59 PM, so the prototype's 29 Nov may be stale; the dashboard prototype also shows previews "29 Nov Final day", "30 Nov R2 closes"). [local] — official_landing_page_text.txt, official_dashboard_prototype_text.txt
- "optional" is a participant reading, not official: Samjho "an optional live link tested by the organisers until 2 Dec"; bol-ke-order "Live link optional."; bolke-kaam "Deployed link -- optional". [read] — [Samjho BUILD_LOG](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docs/BUILD_LOG.md), [bolke-kaam](https://raw.githubusercontent.com/rsaxena3011/bolke-kaam/main/README.md)
- Sleeping-host evidence 1: bolo-line on Render: "It is on free hosting. After 15 minutes with no visitors it sleeps, and the next visit waits about a minute on the host's loading page ... Until 3 Dec 2026, a scheduled request keeps it awake from 07:30 to 00:30 IST." This is a participant explicitly sizing the keep-alive window to the "until 2 Dec" date (+1 day). [read] — [vj-io/bolo-line README](https://github.com/vj-io/bolo-line)
- Sleeping-host evidence 2: sahayak (Render): "The free API sleeps after 15 idle minutes, so the page pings `/api/health` as soon as it loads to start waking it". [read] — [yashdagar/sahayak README](https://github.com/yashdagar/sahayak)
- Earlier pass: bol-khata on Render "free hosting, so the first load after a quiet spell can take about a minute"; Samjho said "a laptop cannot be trusted to stay up through judging" and moved to Railway; Railway without a volume resets SQLite on redeploy; Cloud Run SQLite is not persistent; pagar/proofline keeps a scripted backup demo at `/?mode=scripted`. [read in earlier pass] — [Samjho BUILD_LOG](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docs/BUILD_LOG.md), [proofline](https://github.com/anshaiml369/proofline)
- Hosts seen across repos: Render, Railway, Vercel, Netlify, GitHub Pages (Actions), Cloud Run asia-south1. [read in earlier pass]
- One participant's live link ran with a Sarvam key set while the Docker path is keyless (bol-register: "The live link runs with a Sarvam key"), i.e. the live link can legitimately differ in key configuration from the Docker run. [read] — [harshareddy-bathala/bol-register README](https://github.com/harshareddy-bathala/bol-register)

### Inferences
- Likely check (unconfirmed): an organiser or reviewer opens the URL some time between submission and 2 Dec; a cold-start of about a minute may be seen as "not working" by a human or a script with a short timeout. Safest: use a host that does not sleep, or keep it warm for the whole window (to 2 Dec, ideally 3 Dec), add `/health`, make the first paint static, and display a "waking up" message.
- Keep the live link keyed state independent of fragile free credits; if a key runs out, fall back to browser speech/typed input like the Docker path does.

### Gaps
- No participant or organiser describes the actual check, timeouts, or any penalty/bonus for the live link. The earlier pass's "small bonus if it works" wording was a requester's note and is not confirmed by any source I read.
- Unknown whether an HTTPS requirement, mic permission (needs HTTPS/localhost for getUserMedia and Web Speech) or login wall is judged; the browser mic requirement itself is a technical fact, not a stated rule.

## "Video walkthrough: public link" and "Idea deck: on your theme"

### Takeaway
Official card says only "Public link" and "On your theme". Participants read the video as a public/unlisted YouTube link of at most 3 minutes and the deck as a PDF covering problem/solution, users, dependencies/failure fallbacks and a launch plan. "On your theme" is not defined anywhere I could read.

### Cited Findings
- Official: "Video walkthrough Public link"; "Idea deck On your theme". [local] — official_dashboard_prototype_text.txt
- Participants: "a demo video of 3 minutes or less, and a pitch deck PDF covering ... problem/solution, users and how many, dependencies and what happens if they fail, and the launch plan." [read] — [issue #84](https://github.com/Nah-I-d-hack/wispr-hackathon-2026/issues/84)
- Participants: "YouTube demo link (public/unlisted, <= 3 min, ...)", "Pitch deck PDF (<= 10 MB) ...". [read] — [Voice Sahayak README](https://raw.githubusercontent.com/Pranav-Chaudhari07/voice-sahayak-for-scaler/main/README.md)
- Round 2 problem statement is the same for everyone ("Round 2 · One problem statement for everyone, rooted in a real Indian need"); the five tracks are Civic services, Healthcare, Education, Small business, Everyday access. [local] — official_landing_page_text.txt. Participants nonetheless label their builds by track (e.g. "Theme: Livelihoods and small business" in Voice Sahayak; "Healthcare track" in Bolo), so "your theme" likely means the track the team picks. [read] — [Voice Sahayak README](https://raw.githubusercontent.com/Pranav-Chaudhari07/voice-sahayak-for-scaler/main/README.md)

### Inferences
- The deck should state the chosen theme/track explicitly and cover the four participant-reported sections; keep it text-readable (an earlier source said the deck may be "read as text").

### Gaps
- Official deck length/format, video length cap, whether unlisted counts as "public", and what "on your theme" requires: not found.

## How builds are evaluated: official quotes vs participant guesses

### Takeaway
No criteria, weights, automated checks or voice-as-main-task checks are public. Officially, the dashboard links "How builds are evaluated" but the text is not in the supplied files, and the landing page says criteria are shared per round when it goes live. Everything about a clone-and-run check and about weights is participant inference.

### Cited Findings
- Official quote: "07 How are entries judged? The evaluation criteria for each round are shared in that round's details when it goes live." [local] — official_landing_page_text.txt
- Official: Round 2 card link "How builds are evaluated" (target not captured); Round 1 dashboard text "Points appear as your activities pass their checks", "0 /100", "Next quality-check result: Pass quality check / Needs changes", with a note that prototype "Quality results and scores are simulated, not an AI assessment." That is Round 1 only, but it shows Scaler uses automated "quality checks" there. [local] — official_dashboard_prototype_text.txt
- Official: rewards are by "Highest total score" (1st), "Second-highest score", "Third-highest score"; "Ranking is by total score across rounds" is a participant's paraphrase. [local] and [read] — official_landing_page_text.txt; [Nah-I-d-hack docs/HACKATHON.md](https://raw.githubusercontent.com/Nah-I-d-hack/wispr-hackathon-2026/main/docs/HACKATHON.md)
- Official: Round 3 finale: "Shortlisted teams build and demo in person, in front of Wispr leadership, AI founders and investors." Round 2 outputs "Shortlist announced 2 Dec". [local] — official_landing_page_text.txt
- Official: theme definition "tools where voice is the main way in, made for how India lives and works, and built hands-free with Wispr Flow." This is the only public text hinting that voice must be the main input in the product and that the build process is by voice. [local] — official_landing_page_text.txt
- Participant guess (single source): "judges clone the public repo, run docker compose up with no keys, and the main screen must start." [read] — [issue #84](https://github.com/Nah-I-d-hack/wispr-hackathon-2026/issues/84)
- Participant behaviour consistent with a gate-style or rubric-style check (not evidence of one): Samjho's CI "What a judge does", measured evals, per-language accuracy tables, "synthetic data only" and "every README/deck claim must point to code or a logged result". [read in earlier pass] — [Samjho ROADMAP](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docs/ROADMAP.md)
- A participant repo's note says: "Per-round rules and judging criteria are published only when each round opens"; "Check each round's rules for whether we must show proof (screen recording, Flow stats)." (they did not know). [read in earlier pass] — [Nah-I-d-hack docs/HACKATHON.md](https://raw.githubusercontent.com/Nah-I-d-hack/wispr-hackathon-2026/main/docs/HACKATHON.md)
- Web searches for "how builds are evaluated" with Scaler/Wispr returned nothing about this event (only unrelated hackathons, e.g. WeMakeDevs "No Hands: The Wispr Challenge", which is a separate event, not Scaler). [snippet] — web search results

### Inferences
- Likely (not confirmed) evaluation stack: automated or semi-automated gate on the repo (clone, compose up, main screen up), manual look at live link, video and deck, scored to a total; top ranks decided by a total score. Any weight guess would be fabricated; none is offered.
- Because the theme stresses "voice is the main way in", a product with typed-only or optional voice is a risk; keep a real spoken path (browser Web Speech or local Whisper) working without keys.

### Gaps
- Criteria, weights, number of reviewers, automation, tie-breakers, voice-as-main-task checks: not found. The "How builds are evaluated" panel exists only on the logged-in page.

## Rules on disclosing AI tools, Wispr Flow use, proof of voice-built work in Round 2

### Takeaway
Nothing found in official text beyond: AI tools are allowed (FAQ 09, any round), theme says "built hands-free with Wispr Flow", and Round 1 "Wispr Flow verification" affects "R1 prize eligibility" only. No Round 2 disclosure or proof-of-voice rule is public; participants disclose voluntarily.

### Cited Findings
- Official FAQ: "09 Can I use any editor or AI tool? Yes. Use the editor, terminal and AI tools you like, such as ChatGPT, Claude or Cursor. Flow types wherever your cursor is, so it works with all of them." [local] — official_landing_page_text.txt
- Official dashboard: "Wispr Flow verification ... Use the email you signed up to Wispr Flow with. Matching refreshes every 30 minutes. It only affects R1 prize eligibility."; "Wispr Flow: Not detected yet" status chip; "Not unlocked yet. It can take up to 24 hours after you sign in". [local] — official_dashboard_prototype_text.txt
- Official: theme "built hands-free with Wispr Flow"; "Build your answer by voice, solo or in a team of up to 3." (Round 2). [local] — official_landing_page_text.txt
- Participants' voluntary disclosure patterns: "Built by voice: ... dictates instructions to Claude Code with Wispr Flow (see FLOW_LOG.md)" (Samjho); "Built with Wispr Flow + Claude Code"; "built hands-free with Wispr Flow: the idea, the specs and every instruction to the AI coding assistant were spoken" (bol-khata). [read in earlier pass] — [Samjho BUILD_LOG](https://raw.githubusercontent.com/Adwaith-R-Nair/Samjho/main/docs/BUILD_LOG.md), [bol-khata](https://github.com/sahilgupta145sg-coder/bol-khata)
- Participants' content rules they set themselves: "All code is written during the hackathon window" (Samjho); "Reconcile the final scope and eligibility of advance work with the released rules" (BolRelay); a participant "reports that competition organizers permit reuse of previously used projects and repositories; official competition eligibility remains subject to final organizer confirmation" (SvaraPrana; unverified). [read in earlier pass / local] — [BolRelay](https://github.com/GODOSTROYER/BolRelay), [Haris87-star/SvaraPrana-Scaler-2026](https://github.com/Haris87-star/SvaraPrana-Scaler-2026)

### Inferences
- Low-cost safe practice: a short README line stating AI tools used and that the build was voice-dictated with Wispr Flow (and optionally a log), since no rule forbids it and many do it; do not claim anything unmeasured.

### Gaps
- No official Round 2 rule on AI-use disclosure, proof of Wispr usage, pre-existing code, or reuse of Round 1 ideas was found; Round 1 statements do not carry over by default.
