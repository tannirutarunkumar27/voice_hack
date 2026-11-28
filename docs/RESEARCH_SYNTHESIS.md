# Research synthesis: what the evidence says about MaalCheck

**Method:** Desk research only. **Participants:** none. No storekeeper has been interviewed yet.
**Source:** the competitor, hackathon and legal research the project owner supplied. Claims below are carried over from it and have **not** been independently re-verified here. The three deep-research notes in `research_notes/` add a second, separately sourced layer.

## Executive summary

Voice receiving already exists, so the product cannot win on novelty. The evidence points to three things that can differentiate it: handling doubt visibly, a short repair path when speech fails, and a record that survives scrutiny. The savings case and the legal panel are both weaker than the first pitch implied. The biggest unknown is not technical: nobody has yet confirmed how a real storekeeper receives goods.

## Themes

### 1. The category exists; only the handling of doubt is open
**Evidence:** warehouse vendors sell voice receiving; ArgusAI (a hackathon prototype) matches spoken receipts to purchase orders and drafts claims; another prototype handles Hinglish delivery reports.
**Implication:** never claim "voice goods receipt" as new. Pitch the discipline: ask only when doubtful or costly, and show the record.

### 2. Confirming only doubtful input has research support
**Evidence:** work on spoken dialogue systems found that confirming only low-confidence input is a workable policy.
**Implication:** the "ask engine" is the product. Measure questions per receipt and wrong-and-unflagged values, not word error rate.

### 3. Repair matters more than recognition
**Evidence:** an older dictation study found re-speaking corrected far less than typing; browser confidence scores may be fixed values; phrase biasing is unsupported on Android Chrome.
**Implication:** the keypad and tap choices are first-class, not a fallback. Do not build on the browser's confidence score.

### 4. The legal panel helps only a narrow case and can be misused
**Evidence:** MSMED payment rules cover registered micro and small suppliers only; traders are excluded; a written objection can move deemed acceptance later, so a one-tap draft can be abused by a buyer wanting more time.
**Implication:** gate on eligibility, show "not determined" when inputs are missing, keep the earlier date on screen, never display "days gained".

### 5. The savings case rests on invented numbers
**Evidence:** the 1.5 lakh figure assumes 7 minutes saved per receipt and 0.2% recovery, neither measured.
**Implication:** report break-even and your own timing, labelled as estimates.

### 6. The receipt has to leave the app
**Evidence:** typed alternatives sell goods-received notes; an ERPNext change already flags covered MSME suppliers on purchase documents.
**Implication:** a receipt nobody can import into accounts is a dead end. Export (CSV first, Tally file second) is core, not polish.

## Insights to opportunities

| Insight | Opportunity | Impact | Effort |
|---|---|---|---|
| A wrong silent quantity ends the pitch | Compositional number parser; remove ambiguous tokens | High | Medium |
| Repair beats re-speaking | Keypad and tap repair as the main path; edit and undo | High | Low |
| "Record both sides can check" needs history | Hash-chained audit log | High | Medium |
| Receipts must reach accounts | GRN CSV and Tally file export | High | Medium |
| Storekeepers use their own words | Learn aliases from resolved questions | Medium | Medium |
| Mobile networks drop | Idempotent writes and an offline queue | Medium | Medium |
| Judges remember what they see | Distinct, dock-specific interface | Medium | Medium |

## Segments (hypotheses, unvalidated)

| Segment | Characteristics | Needs |
|---|---|---|
| Storekeeper at a manufacturer or distributor | Busy hands, Hindi/Hinglish, low-end Android | Fast count, easy fix, no typing |
| Accounts clerk | Re-keys the count into Tally later | Clean export |
| Owner or purchase manager | Pays; wants claims raised in time | Discrepancy list, objection draft |

## Recommendations

1. **Fix the number parser first.** It is the one place a silent error can still slip through.
2. **Add the audit log, edit and undo.** Cheap and it makes the record defensible.
3. **Ship exports.** Without them the product stops at the dock door.
4. **Collect real utterances and one storekeeper conversation.** They can overturn assumptions faster than any code.

## Questions for further research

- How does a storekeeper count today: on the challan, in a register, by photo?
- Who re-types the count, and how long does that take?
- Is the unit written on the challan the same one the storekeeper says aloud?
- Do suppliers accept a phone-generated objection, or only a signed challan?

## Limitations

No primary data. Every theme above is from secondary sources, some of them marketing material or single prototypes. Treat prevalence as unknown.
