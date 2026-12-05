# Online play

Online play lists public rooms from the room directory, lets a player create or join a room, lock in
fighters with other players, and start a rollback-netcode match on a GameServer, then return to the
room after Results.

## Sub-features

- `online-browser` shows the Server Browser with the room list, refresh and create-room form.
- `online-room` creates or joins a room and shows the Lobby Room with seats and lock-in.
- `online-match` starts a networked match and returns to the room after Results.

## How to get to it (user POV)

- Home → `ONLINE` card (`menu-online`) or the top-bar `ONLINE` tab (`shell-nav-online`).
- Server Browser: `btn-refresh`, a room's join control, `btn-create-room`, `btn-direct-connect`.
- Lobby Room: fighter pick, `btn-lockin`, leader `btn-start-match`, `btn-leave`.

## Driving it with the Editor gateway

Preconditions:

- Doctor exits 0 or 2; Editor stopped on Frontend.
- For `online-room` and `online-match`: a reachable room directory and GameServer, and a second
  client (another machine or a packaged player). The Editor alone has none of these. See
  `skills/sloparena-netcode/` and `skills/sloparena-ops/` for servers and logs.

- **Browser.** `["editor_play"]`, `["sloparena.ui.navigate","--page","Home"]`, `["sloparena.ui.navigate","--mode","PvP"]` → `ui.status` page `ServerBrowser`, mode `PvP`; buttons include `btn-refresh`, `btn-create-room`, `btn-direct-connect`. Capture `{{RUN}}/online.png`.
- **Refresh.** `["sloparena.ui.click","--name","btn-refresh"]`, capture. With a directory: rooms listed. Without: the red line "Couldn't reach the room directory. Check your connection, then retry."
- **Room and match.** Not scripted by this skill yet. With servers and a second client, drive create/lock-in/start through `ui.click` and record the Lobby Room and match captures; otherwise report `online-room`/`online-match` as not run, naming the missing server.
- **Proof.** Browser capture plus `ui.status`; for the offline case, the capture showing the directory error is the expected end state, not a pass of `online-room`.

## Gotchas

- The Editor plays offline (identity shows `<name> // OFFLINE`); the directory error is expected there and is not a regression by itself.
- `ui.navigate` refuses to leave a Lobby Room; leave through `btn-leave` first, or the batch's later navigation fails.
- Editor Mono float math differs from the .NET GameServer; tick-exact agreement between them is not expected (authoritative-state anchoring covers it).
- Never point a verify run at the production VPS to create rooms without the owner's go: other players see public rooms.
