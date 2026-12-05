# Local Play

Local Play is offline play on one machine: pick a mode card (Brawl, Slopball, Character Course,
Manki Mayhem), fill up to four seats with local players or CPUs at Easy/Normal/Hard, pick a stage,
and play a match to the Results page.

## Sub-features

- `local-mode` picks a mode card on Mode Select.
- `local-seats` sets P2–P4 seats (CPU difficulty, remove, colour, team camp) on Fighter Select.
- `local-stage` picks a PvP stage or an Arcade entry on Stage Select and starts the match.
- `local-match` runs a four-seat Brawl to the end card and Results.

## How to get to it (user POV)

- Home → `LOCAL PLAY` card (`menu-local`) or the top-bar `LOCAL PLAY` tab (`shell-nav-local`).
- Mode Select: a card `local-mode-Brawl`, `local-mode-Slopball`, `local-mode-CharacterCourse`, `local-mode-MankiMayhem`.
- Fighter Select: fighter card, seat controls (`solo-slot-p2`…`p4`, `seat-<n>-easy|normal|hard|remove`), `SELECT`.
- Stage Select: `stage-<arena>` or the Arcade tab (`stage-tab-arcade`), then `CONFIRM`.

## Driving it with the Editor gateway

Preconditions:

- Doctor exits 0 or 2; Editor stopped on Frontend.
- For `local-match`, about 60 s of lease time; keep it in one batch.

- **Mode.** `["editor_play"]`, `["sloparena.ui.navigate","--page","Home"]`, `["sloparena.ui.navigate","--mode","Solo"]`, then a capture (`{{RUN}}/mode-select.png`), then `["sloparena.ui.click","--name","local-mode-Brawl"]`. `ui.status` → page `FighterSelect`, mode `Solo`.
- **Fighter and seats.** `["sloparena.ui.click","--name","char-manki"]`; optionally `["sloparena.ui.click","--name","seat-2-hard"]`; then `["sloparena.ui.click","--name","btn-select"]` → page `StageSelect`.
- **Stage.** `["sloparena.ui.click","--name","stage-slop_pit"]`, `["sloparena.ui.click","--name","btn-confirm"]`, `["sloparena.ui.wait-local-match"]` → `mode = Solo`, `localMode = Brawl`, `fighters ≥ 2`. Capture the HUD.
- **Full match (four seats).** From a four-seat Solo stage selection or match, `["sloparena.solo.test-match","--output","{{RUN}}/solo","--scripted-falls","true"]` observes it to Results with idle P1 and real CPU controllers, and writes HUD, end-card and Results captures under that directory.
- **Proof.** Mode Select, Fighter Select and match captures with the `ui.status` page/mode after each click; `wait-local-match` receipt; `solo.test-match` captures when run.

## Gotchas

- Mode Select ignores a card click in its first 0.25 s. A click right after `ui.navigate` succeeds but does nothing (page stays `ModeSelect`). Put a capture or `ui.status` between them, and assert the page after the click.
- `solo.test-match` needs four seats set up first; with fewer it fails with "Open a disposable four-seat Solo stage selection or match first."
- Character Course and Slopball have their own runners (`docs/testing/course-replay.md`, `sloparena.arcade.slopball.*`); this map only covers entering them.
- A disabled mode card (`LocalChallengeSetup.Available` false) is absent from the clickable list; report it rather than forcing it.
