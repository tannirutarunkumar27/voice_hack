# Deploying the live link

**What the official page says.** The Round 2 card lists the live link as *"Working until 2 Dec"* (2 Dec is the shortlist date). Your own dashboard calls it optional with a small bonus if it works. Nothing public says how it is checked, so the safe reading is: if you submit a link, it must answer, with the main screen, from now until at least 2 Dec, and again for the 13 Dec finale if you are shortlisted.

**Keeping a free host awake.** `.github/workflows/keepalive.yml` pings `/healthz` every 10 minutes and stops itself after 3 Dec. It does nothing until you add a repository variable `LIVE_URL` (Settings, Secrets and variables, Actions, Variables). A free Render instance still loses its database on a restart, so the seeded demo data comes back; do not rely on anything you typed in.

The live link is **optional** (the submission page calls it a small bonus if it works). A link that is asleep or broken when someone opens it is worse than none, so only deploy it if you can check it on the morning of submission and again until the results are out.

Nothing needs a secret key. One setting matters on any public URL: **`MAALCHECK_PIN`**, a PIN you choose. Without it anyone who finds the URL can change receipts. Tell the judges the PIN in the submission notes, or leave the PIN off a demo-only deployment that holds nothing real (and say so).

## Which host

| Host | Data survives a restart? | Sleeps when idle? | Notes |
|---|---|---|---|
| **Render, free plan** (`render.yaml`) | **No.** The free plan has no disk; the demo data is re-seeded on every start | Yes, after about 15 minutes. The first load after that takes up to a minute | Zero cost, fine for a demo you wake yourself |
| **Railway** with a volume mounted at `/data` | Yes | Not on a paid plan | Participants used it for live links; without a volume it also loses data on redeploy |
| **Fly.io** with a volume | Yes | Can be set to stay running | Needs the `fly` CLI and a card |

The app reads the port from `$PORT` and keeps its SQLite file at `MAALCHECK_DB` (default `/data/maalcheck.db` in the image).

## Render (free)

1. render.com, **New**, **Blueprint**, connect the GitHub repo. It reads `render.yaml`.
2. When asked for `MAALCHECK_PIN`, enter a PIN. (It is not stored in git.)
3. Wait for the first deploy, then open `https://<name>.onrender.com/api/health`: it should answer `{"status":"ok",...}`.
4. Open the main page once to wake it, and again shortly before you submit.

## Railway

1. New project from the GitHub repo (it builds the `Dockerfile`).
2. Add a **volume** at `/data`.
3. Variables: `MAALCHECK_PIN`.
4. Generate a domain; check `/api/health`.

## Checks before you paste the link into the submission

- Open it in a private window on your phone. It should load the truck-art home screen, not an error.
- Tap a delivery, type `steel 40 piece` in "Type instead", and see it save.
- If you set a PIN, confirm the login appears and a wrong PIN is refused.
- Voice only works over HTTPS (the hosts above provide it) in Chrome. Try the speak button once.
- Look at it again the next morning. Free hosts sleep.

I could not run Docker or deploy from the build environment, so the container start path is checked by the CI job `docker` in `.github/workflows/ci.yml` and by the commands above, not by me.
