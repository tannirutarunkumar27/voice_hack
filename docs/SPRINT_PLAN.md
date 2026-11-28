# Sprint plan: MaalCheck to submission

**Dates:** 28 Nov (now) to 30 Nov 11:59 pm | **Team:** 1 builder (Claude implements, the owner records, deploys and submits)
**Freeze target:** 29 Nov evening. 30 Nov is buffer only.

**Sprint goal:** A storekeeper can run a whole delivery end to end on a phone, with no wrong quantity saved silently, a tamper-evident record, and an export an accountant can import.

## Where we are (audit of the current build)

The domain logic works and 77 tests pass, but several things stop it being a product:

| Gap found in the current code | Why it matters |
|---|---|
| Number parser reads only the first number ("ek sau pachaas" gives 100, not 150) | A silent wrong quantity is the worst failure the pitch promises to avoid |
| Ambiguous words in the number table ("so", "no", "sat") | Ordinary words can become quantities |
| No way to correct or undo a saved line | One misheard count cannot be fixed |
| No audit trail | A record "both sides can check" has no history |
| Deliveries exist only as seed data | Nobody can use it on their own order |
| Item aliases are hard-coded | Cannot learn a storekeeper's own words |
| No export | The receipt cannot reach Tally or a supplier |
| No retry safety (a double tap can save a line twice) | Bad on flaky mobile networks |
| Frontend is a generic dark card layout, online only | Not memorable, and unusable when the network drops |
| Pinned `requirements.txt` never tested in a clean environment | The Docker build could fail on judging day |

## Capacity

| Block | Hours available | Planned load (70 to 80%) |
|---|---|---|
| 28 Nov remainder | about 6 | 4.5 |
| 29 Nov | about 10 | 7.5 |
| 30 Nov (buffer) | about 4 | 0 planned |

## Backlog

| Priority | Item | Est. | Owner | Depends on |
|---|---|---|---|---|
| P0 | Compositional Hindi number parser (0 to 99, hundreds, thousands, dedh, dhai, sava, paune), remove ambiguous tokens | 3 h | Claude | Number research notes |
| P0 | Append-only, hash-chained audit log; edit and undo of a saved line | 3 h | Claude | None |
| P0 | Idempotency keys on every write | 1 h | Claude | None |
| P0 | Delivery management: create supplier, PO, challan and lines by API and CSV import | 3 h | Claude | None |
| P0 | Item catalogue with aliases and units; learn an alias when a human resolves "which item?" | 3 h | Claude | None |
| P0 | Exports: GRN as CSV and JSON, plus Tally-importable file | 3 h | Claude | Dock workflow research |
| P0 | Metrics endpoint and a stricter harness (held-out speakers, confidence interval) | 2 h | Claude | None |
| P0 | Frontend redesign, mobile first, offline queue, keypad repair | 6 h | Claude | Offline research |
| P0 | Pinned requirements verified in a clean venv; Docker hardening and health check | 1 h | Claude | None |
| P0 | Code review pass and fixes | 2 h | Claude | All of the above |
| P1 | Optional PIN login and rate limit | 2 h | Claude | None |
| P1 | Fuzzy item matching with a calibrated "ask" threshold | 2 h | Claude | Number and item research |
| P2 | Offline Vosk recogniser | 4 h | Claude | Not before submission |
| Owner | Record 50 to 100 real utterances from 3 or more speakers, some in noise | 2 h | Owner | Working UI |
| Owner | Talk to 2 or 3 storekeepers about how they receive goods today | 1 h | Owner | None |
| Owner | Record the 3 minute video, deploy a live link, submit | 3 h | Owner | Code pushed |

P0 load is about 27 h against about 12 h of safe capacity, so **P0 does not all fit.** Cut order if time runs short: Tally file (keep CSV), offline queue (keep the typed fallback), CSV import (keep the create API), alias learning.

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Real speech differs from typed test lines | The "0 silent errors" figure is meaningless | Owner records real utterances; quote only those results |
| Browser speech fails on a judge's device | Demo dies | Typed fallback, named tested browsers, sample lines |
| Scope exceeds capacity | Nothing is finished | Strict cut order above; freeze 29 Nov |
| Tally import format is wrong | Export is useless | Label it "draft, verify with your accountant"; CSV is the supported path |
| MSMED panel misread as legal advice | Credibility | Keep the gating and the disclaimer |

## Definition of done

- [ ] Tests pass, including new ones for every P0 item
- [ ] Code review findings fixed
- [ ] Fresh clone runs from the README with no keys
- [ ] README and deck match what actually shipped
- [ ] Every change committed and pushed

## Key dates

| Date | Event |
|---|---|
| 28 Nov | Backend P0 items; frontend redesign starts |
| 29 Nov morning | Frontend, exports, metrics |
| 29 Nov afternoon | Real utterances, review, freeze |
| 29 Nov evening | Fresh-clone test, video |
| 30 Nov | Buffer; submit before 11:59 pm |


## Status on 28 Nov (end of day)

| Item | Result |
|---|---|
| Compositional number parser, ambiguous tokens removed | Done. Researched 0-99 table, scales and fractions; 0 spelling collisions, tested |
| Audit log, edit and undo | Done. Hash chain, SQLite triggers, quantities sealed at finish |
| Idempotency keys | Done |
| Delivery management API, CSV import | Done (all-or-nothing) |
| Item catalogue and learned aliases | Done |
| Exports | CSV done. **Tally XML cut**: layout unverifiable without a sample from a real Tally |
| Metrics endpoint, stricter harness | Done. Held-out speakers, Wilson bound |
| Frontend redesign, offline queue, keypad | Done. Verified in a real browser, including offline and Hindi |
| Pinned requirements, Docker hardening | Done. Image itself not built here (no Docker daemon); start command verified |
| Code review and fixes | Done. 10 findings, all fixed, each with a regression test |
| Optional PIN login | Done (promoted from P1 after the review) |
| Vosk offline recogniser | Not started (P2, after submission) |

Still needed from the owner: real utterances from several speakers, a conversation with a storekeeper, the recorded video, the live deploy (set `MAALCHECK_PIN` first) and the submission.
