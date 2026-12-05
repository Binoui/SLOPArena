---
name: verify-sloparena
description: "Drive the real SLOPArena game in the canonical Unity Editor through the gateway (Play Mode, frontend menus, Training, Local Play, settings) and capture proof: screenshots, Shared hit/state receipts, console errors. Use to prove a Unity-facing change works the way a player meets it, before filing a human check or reporting done. Not for Shared-only unit tests (sim-test) or move-preview scenarios (sloparena-ability-lab)."
---
# Verify SLOPArena in the real game

The player-facing surface is the Unity client. Agents drive it inside the **one canonical
Editor** (`client/Unity`) through `scripts/unity-editor-gateway.ts`, which gives each batch its
own lease, waits while someone else holds it, runs declared restoration and releases. Typed
`sloparena.*` commands click the real UI Toolkit buttons, start real matches and read Shared
state; `sloparena.capture.game-view --source screen` captures the composited frame with HUD.

Read once before your first run: [shared Editor protocol](../../docs/contributing/unity-editor-coordination.md)
and [Unity CLI](../../docs/contributing/unity-cli.md). This skill is the short path through them.

**Isolation: there is none.** One Editor, one project, shared by every thread and by the owner
(`human:owner` = the owner pressed Play). Never open a second Editor on the project, never drive
it from a worktree, never use raw `unity command`. The gateway serializes; your job is to keep
each batch bounded and to restore what you change.

Other surfaces, not covered here: the packaged Windows player (release builds, see
`skills/sloparena-build-export/`), the browser demo in `client/Web/` (`node client/Web/scripts/smoke.mjs`),
and the headless GameServer (`src/Server/`, `tests/Server.Tests/`).

## Launch

The owner normally keeps the Editor open from the desktop or Hub. Check first:

```bash
skills/verify-sloparena/scripts/doctor.sh
```

If it reports no Editor process, **ask the owner** before opening one, then:

```bash
skills/verify-sloparena/scripts/launch-editor.sh      # optional arg: timeout seconds (default 900)
```

It refuses when an Editor already runs (a second open rotates `Editor.log` and quits), needs
`DISPLAY`/`WAYLAND_DISPLAY`, starts the pinned Editor binary (`~/Unity/Hub/Editor/<version>/Editor/Unity`,
override with `UNITY_EDITOR_PATH`) in its **own systemd user scope** (an Editor started in a T3
thread's scope dies when that thread is settled), records the scope name in
`tmp/verify/editor-scope`, and returns when gateway status is `free` + `settled`. Ready means that
status, not just a process: the descriptor appears only after import and compile finish. If the
process disappears it fails at once and prints the log tail; the Editor's own stdout/stderr is in
`tmp/verify/<scope>.log`. A first open after a pull can take minutes; a license or safe-mode
dialog blocks it until the timeout (check `~/.config/unity3d/Editor.log`).

`cannot open display: :0` in that log while the desktop works means the X socket file is gone:
check `xdpyinfo -display :0`. On 2026-11-17 `/tmp/.X11-unix/X0` vanished while Xwayland (Hyprland)
kept listening, and the sibling socket `X0_` still connected. Tell the owner; with their OK,
`ln -s /tmp/.X11-unix/X0_ /tmp/.X11-unix/X0` restored it until reboot.

The Editor opens on `Assets/Scenes/Frontend.unity`, stopped. Every drive starts from there.

## Doctor

`skills/verify-sloparena/scripts/doctor.sh` is read-only (no lease, no Editor command).
It checks tools, exactly one Editor process on the canonical path and its cgroup scope, the
binary against `ProjectVersion.txt`, gateway ownership, and prints HEAD + dirty count.
Exit 0 drivable, 2 busy (just run your batch; the gateway waits), 1 not drivable.

On `blocked`, unknown status, or `ECONNREFUSED`: stop. Check the Editor process,
`tail ~/.config/unity3d/Editor.log`, `journalctl --user --since -10min | grep -i scope`, then tell the
user. Never restart the Editor, recover a lease or take one over on your own.

## Drive

Write a batch file and run it with the helper. One batch = one lease = setup, action, capture
and restoration together; separate invocations release in between and may interleave with others.

```bash
skills/verify-sloparena/scripts/run-batch.sh <batch.json> [run-name]
```

`{{RUN}}` in the batch becomes the run's evidence directory (`tmp/verify/<stamp>-<name>`),
so captures land next to the logs. The helper writes the gateway's stdout and stderr to files:
**never pipe gateway output into `head`/`grep -m`**, a SIGPIPE mid-lease orphans the lease
until the owner recovers it by hand.

Shipped batch, the proven smoke (Home → Training → Manki → Training stage → match → jab hits):

```bash
skills/verify-sloparena/scripts/run-batch.sh skills/verify-sloparena/batches/training-smoke.json training-smoke
```

Building blocks (stable handles are UXML element names; list what is clickable now with `sloparena.ui.status`):

| Step | Command |
| --- | --- |
| Enter Play Mode (frontend loads) | `["editor_play"]` then `["sloparena.ui.navigate","--page","Home"]` |
| Top-level mode | `["sloparena.ui.navigate","--mode","Training"]` (also `Solo`/`Arcade` → ModeSelect, `PvP` → ServerBrowser, `Tutorial`) |
| Press a button | `["sloparena.ui.click","--name","char-manki"]`: fighters `char-<id>` lowercase, stages `stage-<arena>`, `btn-select`, `btn-confirm`, `btn-back`, Local Play cards `local-mode-<Brawl\|Slopball\|CharacterCourse\|MankiMayhem>` |
| Wait for a local match | `["sloparena.ui.wait-local-match"]` (first Shared tick with fighters) |
| Training setup | `["sloparena.training.arrange","--distance","1","--behavior","Idle"]` (Idle/Attack/Shield/Avoid, 1–25 m; resets damage) |
| Semantic input with receipts | `["sloparena.training.run","--steps","[{\"ticks\":1,\"slot\":\"1\"},{\"ticks\":45}]"]` |
| Real pad input | `["sloparena.input.pad-run","--timeline","tmp/…json","--timeout","180"]` (see the Unity CLI guide) |
| Read UI state | `["sloparena.ui.status"]` → `frontend.page`, `frontend.mode`, `buttons`, `hud`, `viewport` |
| Capture | `["sloparena.capture.game-view","--source","screen","--output","{{RUN}}/name.png"]` (output must be new, repo-relative, below `tmp/`) |
| Errors | `["get_console_logs","--severity","error","--limit","20"]` before and after |

Discover anything else live: put `["--query","sloparena.<family>","--detail","full"]` in a batch.
The [feature map](features/README.md) has the journey per feature.

Restoration: every batch that enters Play Mode declares `"restore":[["editor_stop"],["editor_status"]]`.
Capture rigs add their own restore lists (`pad-stop`, `target-clear`, `photo.live-end --wait 0`,
`photo.stop`, `photo.restore`, in that order). `restore` runs even after a failed command.

## Evidence

Each run leaves `tmp/verify/<stamp>-<name>/` (gitignored, survives cleanup):

- `batch.json`: the exact commands run; `meta.txt`: HEAD, branch, dirty count, start/end, exit code
- `gateway.out.json`: every native result (concatenated JSON objects; read with `jq`)
- `results.jsonl`: one line per command with `ok` (transport and typed `success`) and errors
- `final-status.json`: the lease state after release (must be `free`, `settled: true`)
- `*.png`: the captures; open and look at them, a successful capture can still show the wrong screen

Proof standards:

- Drive the real path a player takes: menu clicks and Training input, not `eval` setters. `eval`
  is for diagnostics no typed command covers; a proof built on it says so.
- Capture the action and the result: the screen before, the screen after, and the Shared receipt
  that explains it (`training.run` → `steps[].hits`, `entities[].damagePercent`, `presentationEvents`).
- Check side effects alongside the picture: console errors stayed at zero, settings persisted
  (`settings.apply` reports `persisted`), files a command claims to write exist.
- `training.run` is semantic Shared input. It does not prove key bindings or the InputController;
  use `input.pad-run` for that.
- Editor Mono is not the shipped player and not the .NET GameServer: float math differs, so a
  tick-exact Editor result is not a promise about online play.
- A human feel/look verdict still goes on the board: `python3 tools/factory.py check add`
  (see AGENTS.md). Cite the evidence directory in your report.

## Cleanup

```bash
skills/verify-sloparena/scripts/cleanup.sh               # or --keep-editor
```

It stops the Editor **only** if `launch-editor.sh` started it (scope name in
`tmp/verify/editor-scope`) **and** the lease is free and settled; any other Editor, or one in use,
is left running. It quits through the gateway (`editor_stop`, then an `eval` that schedules
`EditorApplication.Exit(0)` five seconds later so the batch releases first) and falls back to
`systemctl --user stop` after 120 s. Plain SIGTERM crashes this Editor in its quit path
("Exiting early due to double fault"). It never kills by process name and never touches `tmp/verify/<run>/` evidence.
Play Mode and scene state are restored by each batch's `restore`, not by cleanup. If a batch
died before restoring, run `{"commands":[["editor_stop"],["editor_status"]],"restore":[]}`.
Before cancelling an agent that drives the Editor, check gateway status: killing it mid-lease
orphans the lease.

## Helpers

| Script | What it does |
| --- | --- |
| `scripts/doctor.sh` | Read-only health check, exit 0/1/2 |
| `scripts/launch-editor.sh [timeout]` | Owner-approved Editor start in its own scope, waits for free + settled |
| `scripts/run-batch.sh <batch> [name]` | One leased batch, `{{RUN}}` substitution, evidence files, prints the run dir last |
| `scripts/cleanup.sh [--keep-editor]` | Stops only what this skill started |
| `batches/training-smoke.json` | The proven Training journey with five captures and a hit receipt |

Keep the map honest as the game changes: `features/README.md` lists each journey; fix the file
when a handle or flow moves.
