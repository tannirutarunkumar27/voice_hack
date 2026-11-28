# Review round 2

Three lenses, run after commit `036f588`: an engineering code review (security, performance, correctness, maintainability), a design-system audit, and a second deep-research pass (`reports/Voice repair and Chrome numbers.md`). Everything below was reproduced or measured before it was changed.

## Code review

**Summary.** The first round fixed data-loss and integrity bugs. This round found that the "record both sides can check" claim still did not work end to end, that the integrity check would slow as the log grew, and that the browser test, once it covered more screens, caught three bugs a unit test could not.

### Critical and high (all fixed)

| # | Where | Issue | Fix |
|---|---|---|---|
| 1 | `app/service.py`, shared note | The check code on a shared receipt was the **head of the whole log**, so it changed whenever any other receipt was touched. A supplier holding yesterday's code could never match it to the record. | Code = hash of the receipt's own sealing event; never changes. Public `GET /api/verify/{code}` and `/verify.html`, no login, no quantities revealed. |
| 2 | `app/audit.py`, health and result | `verify()` walked **every event** on each receipt view and on each health ping (every 30 s on most hosts). Cost grows with total history. | `verify_receipt()` checks only that receipt's events; health is a count; full walk stays on `/api/audit/verify`. |
| 3 | `web/style.css` | Contrast was claimed but never measured. Eight failures, including the "Listening…" label in dark mode at 2.25:1. | Tokens fixed; 56 contrast checks enforced by a test. |
| 4 | `app/main.py` | No Content-Security-Policy or other security headers; three inline styles would have blocked a strict one. | Strict CSP, `nosniff`, `no-referrer`, mic-only Permissions-Policy; inline styles removed; test forbids them. |
| 5 | `web/app.js` | Three UI bugs found by the browser test: the "Remembered that word" toast never showed when the same reply raised a follow-up question; removing the last learned word left it on screen; toasts covered the answer buttons. | Fixed; each is now asserted in `scripts/ui_smoke.js`. |

### Medium (all fixed)

| # | Issue | Fix |
|---|---|---|
| 6 | A wrongly tapped item taught a word for ever, with no way to undo it. | Removal API and a Settings list. Built-in words cannot be removed. |
| 7 | The idempotency table grew without bound. | Rows older than 7 days are pruned (at start, and occasionally on write). |
| 8 | The unit question pre-selected "same number, other unit", which turns 50 kg into 50 bags. | Typing the number is now the primary answer. |
| 9 | No protection from a double tap on forms. | `guard()` disables and marks the button busy. |
| 10 | Keyboard focus was lost when a question closed. | Focus returns to the speak button. |

### Suggestions (not done)

| Area | Suggestion |
|---|---|
| Maintainability | `web/app.js` is about 900 lines in one file. Split by screen once the product settles; the browser test is the safety net for that. |
| Operations | The only copy of the data is one SQLite file. Add a scheduled `sqlite3 .backup` or a nightly export before any real use. |
| Security | The PIN lockout is shared per proxy address. Real use needs per-person accounts, and rate limits on the other endpoints. |
| Performance | `build_result` still reads a receipt's events on each view. Fine to thousands of receipts; cache the sealed result if that changes. |
| Testing | No automated check of spoken input on a real phone, and JavaScript logic is covered only by the browser test. |

### What looks good

- Business rules live in `service.py` and the parser, apart from HTTP, and are covered by 247 tests.
- Every write is one transaction with its audit event and idempotency record.
- All user text reaches the page through `textContent`; the CSP is a second line of defence.
- The ask-engine and the number grammar are proven rather than sampled: all 100,000 numbers up to 99,999 round-trip through Hindi words, and all English numbers up to 999 are read.
- Claims are limited to what was measured, and the README says what was not.

**Verdict: approve.** The suggestions are follow-ups, not blockers.

## Design-system audit

See `docs/DESIGN_SYSTEM.md`: 8 contrast failures to 0, 14 font sizes to 6 tokens, no hover, pressed, busy or invalid states to all four, 3 inline styles to 0, and a test that keeps it that way.

## Research (`reports/Voice repair and Chrome numbers.md`)

Fetching was blocked again, so every figure is search-snippet level. What it changed:

- **Confirmed we were already doing:** blind count, all alternatives, risk-gated asking, a keypad after a failed attempt.
- **Added:** the heard number in large digits plus its Hindi word on risky confirmations; an exhaustive number-grammar test; and a field log so real `hi-IN` against `en-IN` speech can be scored, the gap the research could not close.
- **Deliberately not added:** Chrome `phrases` biasing (on-device only, unverified for Hindi), spoken read-back (poor in noise, `hi-IN` voice unconfirmed), and a confusable-pair confirmation for every matching number (no evidence for the pairs, and it would ask on very common values such as 50).
