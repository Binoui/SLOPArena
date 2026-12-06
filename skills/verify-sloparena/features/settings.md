# Settings

Settings is an overlay with Audio, Controls, Video, Gameplay and Accessibility tabs, a reset with
confirmation, and Back. Gameplay and accessibility preferences (camera style, UI scale, target
opacity, screen shake, overhead damage, reduced flashing, 8-way stick snap, session log) persist.

## Sub-features

- `settings-open` opens the overlay from the top bar or the MENU and closes it with Back.
- `settings-tabs` switches tabs (`settings-tab-audio|controls|video|gameplay|accessibility`).
- `settings-persist` changes a preference and reads it back from the saved settings.
- `settings-reset` resets to defaults after a confirmation.

## How to get to it (user POV)

- Top-bar `SETTINGS` (`shell-settings`), or MENU → `shell-menu-settings`, from any frontend page or the pause menu.
- Controller: Settings LB/RB cycle tabs; B closes one layer.

## Driving it with the Editor gateway

Preconditions:

- Doctor exits 0 or 2; Editor stopped on Frontend.
- Note the current values first (`settings.inspect`): they are the owner's real preferences.

- **Open.** `["editor_play"]`, `["sloparena.ui.navigate","--page","Home"]`, `["sloparena.ui.click","--name","shell-settings"]`. `ui.status` buttons now include `settings-tab-*`, `settings-reset`, `settings-back`; `frontend.page` stays `Home` (it is an overlay).
- **Tab.** `["sloparena.ui.click","--name","settings-tab-gameplay"]`, capture `{{RUN}}/settings-gameplay.png`.
- **Read.** `["sloparena.settings.inspect"]` → `before` holds every supported key.
- **Change and persist.** `["sloparena.settings.apply","--patch","{\"screenShake\":0}"]` is a dry run (`proposed`, nothing written). Apply with `--dry-run false --confirm true`; require `persisted: true` and `after.screenShake = 0`, capture the tab again.
- **Restore.** Apply the original value the same way inside `restore`, before `editor_stop`, and check the next `inspect` matches `before`.
- **Close.** `["sloparena.ui.click","--name","settings-back"]`; `buttons` no longer list `settings-*`.

## Gotchas

- `settings.inspect`/`apply` need Play Mode: the settings owner is created at runtime.
- `apply` defaults to dry-run; a "success" without `--dry-run false --confirm true` changed nothing.
- Values are bounded: `uiScale` 80–140 in steps of 10, `targetOpacity` 20–100, `screenShake` 0–100; unknown keys fail before any setter runs.
- These are the owner's saved preferences, shared with their own play. Never leave a changed value behind; a partial failure is not rolled back for you.
- Camera style default is `Steady`; the owner tuned it, so restore it exactly.
