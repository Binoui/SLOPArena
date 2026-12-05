# Frontend shell

The frontend is one scene with a persistent top bar (wordmark, `TRAINING` / `LOCAL PLAY` / `ONLINE`
tabs, Settings, identity, MENU) over pages: Home, Fighter Select, Stage Select, Mode Select, Server
Browser, Lobby Room and Results. Back returns one page; the MENU overlays resume/settings/feedback/quit.

## Sub-features

- `shell-home` shows Home with its mode cards (`menu-tutorial`, `menu-training`, `menu-local`, `menu-online`, `menu-workshop`, `menu-discord`).
- `shell-tabs` switches section from the top bar (`shell-nav-training`, `shell-nav-local`, `shell-nav-online`).
- `shell-back` returns one page with `btn-back`.
- `shell-menu` opens the MENU (`shell-menu-trigger`) with `shell-menu-resume`, `shell-menu-settings`, `shell-menu-feedback`, `shell-menu-quit`.
- `shell-layout` holds at other viewports (1920×1080, 1366×768).

## How to get to it (user POV)

- Start the game: Home appears.
- Click a top-bar tab, a Home card, `BACK`, or `MENU`. Controller: LB/RB cycle tabs, B backs out, View/Select opens MENU.

## Driving it with the Editor gateway

Preconditions:

- Doctor exits 0 or 2; Editor stopped on Frontend.

- **Home.** `["editor_play"]`, `["sloparena.ui.navigate","--page","Home"]`, then `["sloparena.ui.status"]` → `frontend.page = Home`; `buttons` contains the six `menu-*` cards. Capture `{{RUN}}/home.png`.
- **Tab.** `["sloparena.ui.click","--name","shell-nav-local"]` → `ui.status` page `ModeSelect`. `["sloparena.ui.click","--name","shell-nav-training"]` → `FighterSelect`, mode `Training`.
- **Back.** `["sloparena.ui.click","--name","btn-back"]` → the previous page. Capture before and after.
- **MENU.** `["sloparena.ui.click","--name","shell-menu-trigger"]`, capture, then `["sloparena.ui.click","--name","shell-menu-resume"]`; the page underneath is unchanged in `ui.status`.
- **Viewport.** `["sloparena.ui.viewport","--width","1366","--height","768","--gizmos","off"]` before a capture; restore `["sloparena.ui.viewport","--width","1920","--height","1080","--gizmos","off"]` in `restore` (the owner's Game View is Full HD).
- **Proof.** Each step pairs a capture with the `ui.status` page/mode that follows it, and the end-of-batch error log is empty.

## Gotchas

- `ui.navigate --mode` only works while the frontend is active; from a match, navigate `--page Home` first. `--mode Solo` and `--mode Arcade` both land on `ModeSelect`.
- `ui.navigate` refuses while a modal is open and while in an online room; close or leave through the live controls.
- `ui.status` `buttons` include controls that exist but are off-screen (chat, MENU items). A click succeeds only when the button is enabled, visible and hit-testable at its center.
- `viewport` reports `settings-applied`, not a fresh frame; the capture after it is the proof.
- `docs/contributing/unity-cli.md` shows `char-Manki`; live card names are lowercase (`char-manki`).
