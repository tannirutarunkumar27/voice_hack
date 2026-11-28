# MaalCheck interface design

## Who and where

A storekeeper on a loading dock: one hand free, phone in bright sun, noise, Hindi first and English second, a low-end Android phone on patchy data. The screen must be readable at arm's length and every control reachable with a thumb.

## The idea: the receipt is a challan slip

Indian trade runs on carbon-copy challan books: white top copy, yellow and pink duplicates, ballpoint in blue, and a violet "received" rubber stamp. The interface borrows that vocabulary because it already carries the meaning the product needs.

| Paper | Meaning in the app |
|---|---|
| White slip | A line that was counted and needed no question |
| Yellow slip | Something is doubtful: a question is open |
| Pink slip | A discrepancy: shortage, excess, damage; also the objection draft |
| Blue ink | Anything the person entered or confirmed |
| Violet stamp | The receipt is final, with its check code |

Colour never carries meaning alone: every state also has a word.

## Tokens

| Token | Light | Dark |
|---|---|---|
| Dock (page ground) | `#E4E7EB` | `#15181D` |
| Slip white | `#FFFFFF` | `#232830` |
| Carbon yellow | `#FFEFA3` | `#4A4118` |
| Carbon pink | `#FFD6DB` | `#4A222A` |
| Ink black | `#14161A` | `#ECEFF3` |
| Muted ink | `#4F5762` | `#A5ADB8` |
| Ballpoint blue | `#1B3FA6` | `#8FA8FF` |
| Stamp violet | `#6A2C91` | `#C79BFF` |

Type: the device's own sans (Roboto or Noto Sans Devanagari on Android), so Hindi always renders and nothing is downloaded. Personality comes from scale and numerals: counts are set large in tabular figures, labels are sentence case, weights 500 and 800 only.

## Layout

```
Home                    Receive                         Result
+------------------+    +--------------------------+    +------------------+
| Deliveries       |    | CH-0481  Shakti Cement   |    | slip, scalloped  |
|------------------|    | tally |||| |||            |    |  [RECEIVED stamp]|
| CH-0481  Receive>|    |--------------------------|    |  lines           |
| CH-0512  Done    |    | Cement          ?        |    |  pink: problems  |
|                  |    | Steel rod       40  clean|    |  due date block  |
| [New] [Import]   |    | Paint           ?        |    |  objection slip  |
+------------------+    |--------------------------|    |  Share  CSV  Print|
                        | heard: "cement 98 bag"   |    +------------------+
                        | [ yellow question sheet ]|
                        | ( hold to speak )  type  |
                        +--------------------------+
```

Left-aligned throughout. The ledger rows are ruled lines, not cards. The speak button sits at the bottom, in thumb reach.

## Behaviour decisions

- **Blind count.** The challan quantity is hidden until a line is counted, so the number heard is a real count and not a nod to a visible target. A setting turns it off.
- **Questions are a sheet that rises from the bottom,** yellow, with answers as large buttons. The keypad is the main repair path.
- **Tap or hold to speak.** Hold works for quick lines; a tap starts and silence ends it, for when both hands are full.
- **Retry is safe.** Every write carries a client id; a lost response is retried and the server never saves twice.
- **Hindi and English** for all interface text and questions, chosen from the phone's language and switchable.

## Where the boldness goes

One place: the violet RECEIVED stamp that lands once when a receipt is finalised, with the record check code in it. Everything else is quiet and flat.

## Review against generic defaults

First direction considered: hazard-yellow and black dock signage. **Rejected** because it is the near-black plus single bright accent look that appears whatever the subject. The carbon-copy system replaced it because each colour maps to a state the product needs.

Checked and avoided: cream background with a serif and a clay accent (the ground is cool grey); identical rounded cards with the same shadow (rows are ruled lines, slips have squared edges and a scalloped tear edge); small all-caps labels above headings; dot-joined metadata strings; monospace labels (used only for the check code, which is a code); arrows appended to buttons.

Motion: the stamp lands once, and the question sheet slides up when a question appears. Nothing else moves on its own. All motion stops under `prefers-reduced-motion`.

## Quality floor

48 px minimum touch targets, visible keyboard focus, `aria-live` for the transcript and questions, works from 320 px wide, dark mode follows the phone. Contrast was first only claimed; when measured it failed in 8 places (see `DESIGN_SYSTEM.md`). It is now fixed and enforced by `tests/test_design_tokens.py` (4.5:1 for text, 3:1 for input borders and focus rings, both themes).
