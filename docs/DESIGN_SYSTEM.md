# MaalCheck design system

The source of truth is `web/style.css`. `tests/test_design_tokens.py` reads it and fails the build on a contrast regression, a stray colour or type size, an undefined token or an inline style. `docs/DESIGN.md` explains the thinking (the challan slip); this file is the reference.

## Audit (28 Nov, second review)

Measured with scripts, not by eye.

| | Before | After |
|---|---|---|
| Text and UI contrast pairs checked | not measured (DESIGN.md claimed "at least 4.5:1") | 28 pairs in 2 themes = 56 checks |
| Pairs failing WCAG AA | **8**: error text on the page 4.22; "asked" mark on a problem row 4.31; input border 1.58 (light). In dark: **"Listening…" label on the speak button 2.25**, finish button 2.20, muted text on yellow 4.50, blue on yellow 4.47, input border 1.44 | **0** |
| Colour tokens | 14 | 22 (adds `danger`, `warn-ink`, `on-accent`, `field-edge`, `hover` and structural tokens) |
| Hex colours outside the tokens | 6 | 0 (print rules excepted) |
| Font sizes in use | 14 different literals | 6 tokens |
| Corner radii | 5 literals | 4 tokens, one per kind of surface |
| Spacing values | 13 literals | 5-step scale (4, 8, 12, 16, 24) |
| Tap-target heights | 7 literals | 3 tokens (48, 56, 64) |
| z-index values | 4 literals | 4 tokens |
| Animation durations | 3 literals | 3 tokens |
| Pressed or hover states | none | all pressable things |
| Busy and invalid states | none | `aria-busy`, `aria-invalid` |
| Inline styles | 3 | 0 (so a strict CSP can stay on) |

Score: from roughly 55 to 90 of 100. What still holds it below 100 is listed under *Not done*.

## Tokens

| Group | Tokens |
|---|---|
| Scene | `--sky-top`, `--sky-mid`, `--sky-low` (the gradient), `--far`, `--mid`, `--ground`, `--sun`, `--near-filter`; text tokens `--scene-ink`, `--scene-muted`, `--scene-link` |
| Bar and boards | `--bar`, `--on-bar`, `--bar-link`, `--board`, `--on-board`, `--board-accent`, `--board-edge`, `--focus-on-dark` |
| Paper | `--slip`, `--slip-edge` (its thickness), `--yellow`, `--pink` |
| Ink | `--ink`, `--muted`, `--blue`, `--violet`, `--danger` (error text), `--warn-ink`, `--on-accent`, `--digit-edge` |
| Actions | `--action`, `--on-action`, `--action-edge`, `--action-text` (peacock); `--hero`, `--on-hero`, `--hero-edge` (marigold, the speak key and keys on boards); `--live` (listening) |
| Plate | `--plate`, `--on-plate` |
| Structure | `--yellow-edge`, `--pink-edge` (fills and borders, never text), `--rule` (decoration), `--field-edge`, `--focus`, `--hover`, shadows `--shadow`, `--shadow-up`, `--key-drop` |
| Space | `--s1` 4 to `--s5` 24 |
| Radius | `--r-slip` 2, `--r-tag` 3, `--r-ctl` 8, `--r-hero` 12 |
| Type | `--t-xs` to `--t-xxl`, `--t-brand` (the wordmark), `--t-base`; weights `--w-med`, `--w-bold` |
| Touch | `--tap` 48, `--tap-lg` 56, `--tap-xl` 64 |
| Depth | `--lift` (how tall a key stands), `--persp` |
| Layers and motion | `--z-dock`, `--z-sheet`, `--z-toast`, `--z-skip`; `--dur-rise`, `--dur-stamp`, `--dur-flash`, `--dur-drop`, `--dur-press` |

Scoped variables set per surface: `.board` and `.dock` re-point `--btn-bg`, `--btn-fg`, `--btn-edge` (marigold keys) and `--link`; `.top`, `.board` and `.dock` re-point `--focus`. A component reads `var(--link, var(--blue))` so it never fights the surface it sits on. (Declaring `--link` on the component itself once made a link 1.3:1 on a board; the rendered audit now catches that.)

Rule: **a text colour must come from an ink token and sit on a surface it was checked against.**

## Components

### Button
| Variant | Use when |
|---|---|
| `.btn` (filled blue) | The one main action on a screen |
| `.btn.quiet` (outline) | A supporting action next to a main one |
| `.btn.as-link` | An anchor that must look like a button (CSV download) |
| `.link` (text) | Navigation and low-weight actions; 48px tall |
| `.speak` (hero) | The microphone only. `.live` while listening |

States: default, hover (pointer devices only), pressed (`:active`, 1px down), focus (`:focus-visible` 3px ring), disabled (50%), busy (`aria-busy`, set by `guard()` in `app.js`, blocks a second tap).
Accessibility: native `<button>`, 48px minimum. Keyboard: Enter and Space. The speak button also takes Enter and Space for tap-to-start.

### Slip
The white surface for content. `.slip` (shadow, 2px corners), `.slip.pad`, `.slip.form`, `.slip.result` (adds the scalloped tear edge). Colour never carries meaning alone: every state also has a word.

### Ledger line (`.line`)
One challan item. Count in `--t-xl`, tabular figures. States: uncounted (dash, muted), counted (blue number; challan, damaged, accepted below), `.problem` (pink row), `.flash` (yellow fade for one second when it changes). Counted lines are buttons (tap to correct); uncounted lines are not.

### Question sheet (`.sheet`)
The yellow slip that rises from the bottom when the app asks. Contains the question (`role="alert"`), optional `.bignum`, then answer buttons or the keypad.
- Answers: `.opt`, the safest answer is `.primary`. For the unit question the primary is *type the number*, because "same number, other unit" is a guess.
- `.bignum`: the heard number in `--t-xxl` with its Hindi word, so it can be checked by eye and ear. Shown for count, value, damage and part-shipment questions. `aria-hidden` because the question text already says the number.
- While a sheet is open the dock is hidden and toasts move to the top, so nothing covers an answer.
- Focus moves to the first answer; on close it returns to the speak button.

### Keypad (`.keypad`)
3-column grid, 64px keys, display `.keyval`. The check key is `.go`. No hardware-keyboard handling yet.

### Stamp (`.stamp`)
The one bold element: an inline SVG with a displacement filter for a rubber-stamp edge, showing the date and check code. Lands once (`.land`, 0.38s) when a receipt is finalised; not animated when only viewing.

### Banner and toast
`.banner` (yellow, left edge) for standing conditions such as offline or waiting lines. `.toast` for one-off news, cleared on every screen change, `role="status"`.

### Field and input
`.field` (label above, `for` linked), `.input` (2px `--field-edge` border, 56px). Invalid: `aria-invalid="true"` turns the border `--danger`, with the message in an element named by `aria-describedby`.

### Delivery row, mark, problem strip
`.delivery` (a button row with status), `.mark.clean|.asked` (bordered tag, text not colour), `.problem-strip` (pink) and `.problem-strip.info` (yellow, for a part shipment, which is information and not a fault).

### Scene
`.scene` is a fixed backdrop of three layers (`.far`, `.mid`, `.near`) plus `.sun`, `aria-hidden`. The far and mid layers are single-colour SVG silhouettes used as CSS masks, so one file serves both themes; the near layer is full-colour crates. `scene.js` sets `--sy` (scroll) and `--px` (pointer) and each layer moves a different amount. Under reduced motion nothing moves; under data saver the mid and near layers are not drawn.

### Shop-type themes (`body[data-trade]`)
The look follows the kind of shop receiving the goods. `trade` is stored on each delivery (`kirana`, `hardware`, `building`, `general`); when it is not given it is derived from the items by majority (`app/parse/aliases.py: derive_trade`), and the New delivery form lets the person pick it and previews the theme. `app.js: setTrade()` only sets `document.body.dataset.trade`; CSS does the rest.

| Trade | Palette | Scene art | Sign |
|---|---|---|---|
| kirana | forest green bars and board, turmeric hero and keys | shopfront and awnings, shelves of jars, sacks and tins | red and cream awning band |
| hardware | navy bars, copper keys | pegboard tools, stacked pipe ends, 3D pipes and fittings | copper and blue pipe band |
| building / general | the default peacock and marigold dock | truck art | none |

A trade block overrides only the tokens `--bar`, `--board`, `--hero`, `--action`, `--stripe-a/b` and the three `--img-*` scene images, each with a dark variant. The home list and every neutral screen stay on the default theme so the app does not change colour as the person moves between menus.

### Board and bar
Deep peacock signs with a marigold edge. All text that is not on paper sits on one. A board switches the buttons inside it to marigold and the links to `--bar-link`.

### 3D key
`.btn`, `.opt`, `.keypad button`, `.speak` stand `--lift` tall on an edge colour (`--edge`) and sink on `:active`. Peacock is the usual key, marigold the speak key and any key on a board, vermilion with a cream rim while listening.

### Plate
The challan number on a yellow commercial number plate (`.plate`).

### Hero
The painted sign with the extruded wordmark, the truck and three crates that drop in once per visit.

### Tilt
`.tilt` slips tilt at most 3 degrees toward a mouse. Never applied to forms with inputs. Off on touch devices and under reduced motion.

## Patterns

- **Question chain.** A question's draft is echoed back with the answer; the server asks the next thing or saves. The same kind is never asked twice.
- **Blind count.** The challan quantity is hidden until a line is counted; it appears in the question that follows a mismatch.
- **Hold or tap to speak.** Hold for a quick line, tap to start and let silence end it. Never always-on.
- **Offline.** A banner says so; lines wait in the outbox; the shell opens from cache.
- **Language.** Hindi and English; Hindi falls back to English per string, never to a blank.

## Enforced by tests

Rendered contrast on every screen in both themes (`scripts/ui_smoke.js`, in a real browser); the art budget (each file under 12 KB, each theme's three layers under 25 KB), that every image the CSS uses exists, is cached offline and contains no scripts or network references; that motion respects the person (`prefers-reduced-motion`, data saver).

Token level:

Contrast for every token pair in six themes (light, dark, and each of kirana and hardware in both); the rendered audit also runs on the kirana and hardware receive screens; no hex colour, font-size literal or z-index literal outside the tokens; every `var(--x)` defined; dark theme overrides only known tokens; no inline `style`, `<style>` or inline `<script>` anywhere in `web/`.

## Not done

- No manual light/dark switch (follows the phone only).
- Devanagari line height and clipping were checked by eye on one font, not across devices.
- Not tested with the phone's large-text setting beyond 320px width.
- Keypad has no hardware-keyboard support.
- Spacing is a scale but a few one-off literals remain (`168px` bottom padding, `5px` edges).
- No documented guidance for adding a component; this file is the start of it.
