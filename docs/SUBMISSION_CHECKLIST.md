# Submission checklist

Status as of 28 Nov. **The official hackathon pages could not be read from the build environment**, so everything below that comes from the rules rests on one first-hand source, the screenshot of the brief you pasted, and on second-hand notes from other participants' repositories. Read `reports/Hackathon requirements check.md` for exactly what is verified and what is not.

## What your screenshot says (first-hand)

| Requirement | Status |
|---|---|
| Public GitHub repository that starts without any secret keys | Done: repo is public (checked), keyless, `docker compose up --build` |
| YouTube demo, public or unlisted, up to 3 minutes, showing the product working | **You record it** (`docs/DEMO.md` is the script) |
| Pitch deck as a PDF: problem, users, what it depends on, launch plan | Done: `deck/MaalCheck_pitch.pdf` (rebuild with `python deck/build_deck.py`) |
| Live link, optional, small bonus if it works | Optional: see `docs/DEPLOY.md` |
| Submit once, by 30 Nov 11:59 pm | **You submit.** One-shot: do everything else first |
| Theme: Livelihoods and small business | Matches |
| The main task is done by speaking | Yes, with a typed fallback that exists for judges whose browser cannot listen |

## Things only you can do

1. **Read the logged-in dashboard** and paste the rules, the Round 2 problem statement and any judging text back to me. Other participants' notes disagree on four points, and your dashboard settles them:
   - **The deadline.** Your screenshot says 30 Nov 11:59 pm; some notes say 29 Nov. Treat 29 Nov evening as the real target; the extra day is only a buffer.
   - **Whether Wispr Flow is required.** One participant's notes quote "Use Wispr Flow for your submissions to qualify" and "Build by voice with Wispr Flow". If your dashboard says this, it is a rule about how *you* prepare the submission (for example dictating the deck text, the description or the video script with Wispr Flow) and may need proof. I cannot do it for you and I have not claimed it anywhere. If you use it, say so in the README.
   - Whether everyone gets one shared Round 2 problem statement (some notes say yes; your screenshot says choose a theme).
   - Whether you can edit or resubmit.
2. **Test real speech on a phone**, in Chrome, in Hindi, Hinglish and English, ideally with some noise. Then run:
   ```bash
   curl http://localhost:8000/api/export/utterances.json > field.json
   python scripts/measure.py --file field.json
   ```
   and put the numbers (and what was not measured) in the README Measurement section and on slide 5.
3. **Record the video** following `docs/DEMO.md`: real spoken input, a question being asked, the receipt. Open the link in a private window to check it plays.
4. **Deploy the live link** only if you will check it again before submitting (`docs/DEPLOY.md`). Set `MAALCHECK_PIN`.
5. **Submit once**, keep the confirmation.

## Already handled in the repository

- Public, keyless, starts with `docker compose up --build`; CI starts it from a clean clone.
- README says how it was built (AI-assisted), what is not new, and what was not measured.
- Deck numbers come from running the tests and the harness.
- Every claim about accuracy is gated by a test.

## Not verified here

- Docker was not available, so the image build and `docker compose up` have not been run by me. The CI job does it from a fresh clone.
- Voice on a real phone.
- Anything on the official hackathon pages.
