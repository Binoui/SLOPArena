# Training match

Training lets a player pick a fighter and a stage, drop into an endless practice duel against a CPU
dummy, set the dummy's behavior and distance, and see attacks land with damage on the HUD.

## Sub-features

- `training-enter` reaches a running Training match from Home through fighter and stage select.
- `training-arrange` places the CPU at a chosen distance with Idle, Attack, Shield or Avoid behavior.
- `training-hit` lands a normal on the dummy: Shared hit receipt and HUD percent both change.
- `training-pad` drives the player with a virtual gamepad through real bindings (right-stick specials).

## How to get to it (user POV)

- Home → `TRAINING` card (`menu-training`) or the top-bar `TRAINING` tab (`shell-nav-training`).
- Fighter Select: pick a fighter card, `SELECT`. Stage Select: pick a stage card, `CONFIRM`.
- In the match, Esc/Start opens the Training panel (CPU behavior, roster).

## Driving it with the Editor gateway

Preconditions:

- Doctor exits 0 or 2; Editor stopped on Frontend.
- Fighter `manki` and stage `training` are admitted (they are the defaults).

- **Enter.** `["editor_play"]`, `["sloparena.ui.navigate","--page","Home"]`, `["sloparena.ui.navigate","--mode","Training"]`. `ui.status` → `frontend.page = FighterSelect`, `mode = Training`.
- **Pick fighter.** `["sloparena.ui.click","--name","char-manki"]`, then `["sloparena.ui.click","--name","btn-select"]`. Page becomes `StageSelect`.
- **Pick stage.** `["sloparena.ui.click","--name","stage-training"]`, `["sloparena.ui.click","--name","btn-confirm"]`, then `["sloparena.ui.wait-local-match"]` → `scene = Arena_Offline`, `fighters = 2`, `mode = Training`.
- **Arrange.** `["sloparena.training.arrange","--distance","1","--behavior","Idle"]` → `player` and `target` positions 1 m apart; the HUD shows P1 and P2 at 0%.
- **Hit.** `["sloparena.training.run","--steps","[{\"ticks\":20},{\"ticks\":1,\"slot\":\"1\"},{\"ticks\":45}]"]`. Proof: a step's `hits[]` has `ownerEntityId 1 → targetEntityId 100` with nonzero `damage`, target `entities[].damagePercent` rises, `presentationEvents` has the strike, and the after-capture shows the P2 percent above 0.
- **Pad input (optional).** Write a timeline under `tmp/` and run `["sloparena.input.pad-run","--timeline","tmp/<file>.json","--timeout","180"]`; restore with `["sloparena.input.pad-stop"]` and `["sloparena.training.target-clear"]` before `editor_stop`. Format: [Unity CLI, live gameplay clips](../../../docs/contributing/unity-cli.md#live-gameplay-clips-with-a-controller).
- **Proof.** `batches/training-smoke.json` does all of the above with captures `01-home` … `05-after-jab` and console reads at both ends.

## Gotchas

- Manki's jab (slot `1`) whiffs at `--distance 2`; use 1 m. A whiff is not a failure of Training, so choose a distance inside the move's reach before reading `hits`.
- `entities[].matchState` reads `Waiting` throughout local Training. That is normal and does not block hits.
- `training.arrange` resets damage to 0; capture after `training.run`, not after arrange, for the HUD change.
- `training.run` is semantic Shared input: it does not exercise key bindings, `InputController` or the right-stick special mapping. Use `input.pad-run` for those.
- `slot` labels are `1/2/3/4/A/E/R/F`; receipts report the internal `attackSlot` index, which is a different number.
- If Play Mode stays paused at frame 1 with an "Invalid editor window … Failed to load" error, the console's Error Pause is on. `pad-run` then fails with "Use unpaused, running Play Mode." Ask the owner, or turn Error Pause off in your batch and back on in `restore`.
