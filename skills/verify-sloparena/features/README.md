# SLOPArena verification map

The maintained list of player-facing journeys to drive in the canonical Editor with
[verify-sloparena](../SKILL.md). Read this index, then use the matching feature file as the recipe.

## Baseline preconditions

- `skills/verify-sloparena/scripts/doctor.sh` exits 0 (or 2: busy, the gateway waits).
- The Editor is stopped on `Assets/Scenes/Frontend.unity`. Each batch starts with `["editor_play"]`
  and `["sloparena.ui.navigate","--page","Home"]`, and restores `[["editor_stop"],["editor_status"]]`.
- The roster is the admitted one in `content-cooked/roster/manifest.json`: today `manki`, `fightguy`,
  `wibou`, `bonk`, `bashie`, `salamander`, `nyx`. Stages: `training`, `after_hours`, `hamster_habitat`,
  `last_stop`, `log_off`, `slop_pit`, `splash_deck`, `table_manners`.
- The Editor plays offline: no Steam session, no room directory. Online journeys need extra setup.

## Driving conventions

- One journey = one batch file run with `scripts/run-batch.sh`, so it holds one lease.
- Handles are UXML element names passed to `sloparena.ui.click --name`. When a click fails, its error
  lists every enabled, visible button; `sloparena.ui.status` lists them without clicking.
- Typed `sloparena.*` commands only. No `eval` to set state a player would reach through menus.
- Training state is disposable; persisted settings are not: restore every setting you apply.

## Proof and skip reporting

- Capture before and after with `sloparena.capture.game-view --source screen --output {{RUN}}/<n>.png`
  and open the PNGs. Pair each with the receipt (`ui.status` page/mode, `training.run` hits/damage).
- Read `get_console_logs --severity error` at the start and end; new errors fail the journey.
- Report the run directory `tmp/verify/<stamp>-<name>/` and the feature ID with every claim.
- A journey whose precondition is missing (no server for Online, no second pad) is reported as not
  run, with the reason. Never substitute a different entry point and call it verified.

## Feature entry contract

Each file has an H1, one paragraph of user-visible behavior, then exactly these H2s in order:
`Sub-features`, `How to get to it (user POV)`, `Driving it with the Editor gateway` (starting with
`Preconditions:`), `Gotchas`. Name user paths, handles, commands and observable proof only.

## Features

- [Training match](./training-match.md): fighter and stage pick into Training, CPU arrangement, attacks that hit. **Proven** by `batches/training-smoke.json`.
- [Frontend shell](./frontend-shell.md): Home, top-bar tabs, MENU and page navigation.
- [Local Play](./local-play.md): mode cards (Brawl, Slopball, Course, Mayhem), seats, stage, match start.
- [Settings](./settings.md): the Settings overlay tabs and persisted player preferences.
- [Online play](./online-play.md): server browser, rooms and a networked match (needs servers).

Covered by other skills, not this map: move preview and scenarios (`skills/sloparena-ability-lab/`),
all-angle move capture (`tools/move_review.py`), Arcade course replays (`docs/testing/course-replay.md`),
stage camera views (`skills/sloparena-stage-authoring/`).
