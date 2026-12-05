# SLOPArena

SLOPArena is a Unity 6 C# 3D platform fighter. `src/Shared` holds the server-authoritative 60 Hz simulation, which runs on the GameServer and in client prediction. Unity presents its state and events and never decides hits, damage, timing or admission. The lobby (Master) server lives in a separate repository.

## Working here

- Other agent threads work in this checkout at the same time and share its index. Never stage every file. Never run Git commands that discard, stash or apply changes across the tree or a directory (`checkout -- .`, `restore .`, `reset --hard`, `clean -f`, `stash`, `revert`, `cherry-pick`, `merge`). Undo your own edits by editing them back.
- Commit only when asked, and push only when asked. Rewrite history only when asked.
- Ask before installing tools.
- Treat numbers the owner picked as binding. Raise a concern once, then use them.
- Propose architecture changes as options and wait for approval. Within an approved scope, finish without asking again.
- Before you finish a change to Shared or Server code, run the whole `dotnet test SlopArena.sln`. Gameplay changes can move recorded-fight expectations that focused tests miss.
- Launch the player (`SLOPArena.exe`, Proton or native) with `-mute` (or `SLOPARENA_MUTE=1` in its environment) so it plays silently on the owner's speakers; it does not change saved volumes. Leave it off only when the capture needs the game's sound (social clips, trailers).
- Operate the live Unity Editor only through `scripts/unity-editor-gateway.ts`, under your own caller identity and runtime lease, on the canonical project.
- For Unity-facing implementation, file each human check with `python3 tools/factory.py check add` and give the QA brief it prints, unchanged, to one fresh background subagent.
- Scripts that fighter assets reference are cook inputs. Any byte change, even a comment, fails the release cook check until the package is recooked.
