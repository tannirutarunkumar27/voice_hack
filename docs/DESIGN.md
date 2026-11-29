# MaalCheck interface design

## Who and where

A storekeeper on a loading dock: one hand free, phone in bright sun, noise, Hindi first and English second, a low-end Android phone on patchy data. Readable at arm's length, every control under a thumb.

## The idea: the dock, in the colours of Indian goods transport

Trucks in India are painted: marigold, vermilion, peacock blue, a name on the cab, "HORN OK PLEASE" on the tail. Commercial vehicles carry yellow number plates. Goods move on carbon-copy challan books. The interface takes all three because they are the subject's own vocabulary, and each already carries a meaning the product needs.

**The scene is atmosphere; the paper is the meaning.**

| Layer | What it is |
|---|---|
| Scene | A sunrise dock by day, a night dock after dark. Three parallax layers painted from committed SVG: far skyline of cranes and sheds, mid container stacks, near isometric crates. Nothing is read on it. |
| Bar and boards | Deep peacock signs with a marigold edge. Every piece of text that is not on paper sits here. |
| Paper | White slip counted clean; yellow doubt; pink problem; blue ink entered by a person; violet stamp final. |
| Plate | The challan number on a yellow commercial plate. |

## Where the 3D comes from

Not from effects: from the subject. The crates are isometric; the scene has depth that moves a little with scroll and pointer; keys stand on a visible edge and sink when pressed; slips have a thick edge and tilt a few degrees toward a mouse; counted numbers are extruded; the question sheet tips up from the bottom; the stamp lands from above. On a phone, only scroll parallax and the key and sheet motion run.

## Layout

```
Home                         Receive                       Result
+-------------------+        +---------------------+       +-------------------+
| bar: crate Deliv. |        | bar: Back  CH-0481  |       | bar: Back Receipt |
| [board: MaalCheck ]        | slip: ledger        |       | slip: GRN, stamp  |
| [ truck    crates ]        |   Cement      --    |       |   table, problems |
| slip: plates list |        | heard: "..."        |       |   due date        |
| [board: buttons ] |        | [board: Type inst.] |       | [board: share/csv]|
| ~~ crates parallax|        | dock: (SPEAK) Finish|       |                   |
+-------------------+        +---------------------+       +-------------------+
```

Left-aligned. The speak key sits at the bottom in thumb reach.

## Behaviour decisions

- **Blind count:** the challan quantity is hidden until a line is counted.
- **Questions are a sheet** with large answers and a keypad. The heard number appears large with its Hindi word.
- **Tap or hold to speak.** Never always-on.
- **Retry is safe:** every write carries an id.
- **Hindi and English**, chosen from the phone and switchable.

## Where the boldness goes

Two places, because the brief asked for a 3D, image-rich site: the painted dock scene with the truck and crates on the home screen, and the one stamp that lands when a receipt is sealed. Reading surfaces stay plain.

## Review against generic defaults

First considered and **rejected**:

- Glass panels, gradient blobs and floating spheres, the stock look of a "3D website": it could be any product.
- Hazard yellow on black dock signage: the near-black plus one bright accent default.
- A cream background with a serif and a clay accent.

Checked and avoided: identical rounded cards with one shadow (slips are square-edged with a thick edge, keys are chunky, plates are plates), all-caps eyebrow labels, dot-joined metadata, monospace labels (only the check code), arrows on buttons.

Motion: the crates drop in once on the home screen; the sheet tips up and the stamp lands in answer to an action; keys sink when pressed. Parallax and tilt follow the person. Under reduced motion all of it is off.

## Quality floor

48 px minimum touch targets, visible focus (marigold on dark surfaces), `aria-live` for the transcript and questions, works from 320 px wide, dark mode follows the phone. Contrast is measured, not claimed: `tests/test_design_tokens.py` checks the tokens, and `scripts/ui_smoke.js` checks **rendered** text on every screen in both themes (it caught a link that was 1.3:1 on a board, which no token test could see). Art is capped at 12 KB per file and cached for offline use.
