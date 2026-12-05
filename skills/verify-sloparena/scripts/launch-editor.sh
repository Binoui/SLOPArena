#!/usr/bin/env bash
# Open the canonical Editor in its own systemd user scope and wait until the gateway reports it usable.
# Only with the owner's OK, and only when no Editor runs on the project. Needs a display (DISPLAY/WAYLAND_DISPLAY).
# Writes the scope unit name to tmp/verify/editor-scope so cleanup.sh stops only the Editor this script started.
# Usage: skills/verify-sloparena/scripts/launch-editor.sh [timeout-seconds, default 900]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
PROJECT="$ROOT/client/Unity"
TIMEOUT="${1:-900}"
mkdir -p tmp/verify

if pgrep -f -- "-projectpath $PROJECT( |$)" >/dev/null; then
  echo "An Editor already runs on $PROJECT; not opening a second one (it would rotate Editor.log and quit)." >&2
  exit 0
fi
if [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
  echo "No DISPLAY/WAYLAND_DISPLAY in this shell; ask the owner to open client/Unity from the desktop or Hub." >&2
  exit 1
fi

version="$(sed -n 's/^m_EditorVersion: //p' "$PROJECT/ProjectSettings/ProjectVersion.txt")"
editor="${UNITY_EDITOR_PATH:-$HOME/Unity/Hub/Editor/$version/Editor/Unity}"
[ -x "$editor" ] || { echo "Editor $version not found at $editor (set UNITY_EDITOR_PATH)" >&2; exit 1; }

unit="sloparena-editor-$(date +%s)"
# A scope of its own: settling or stopping this agent thread must not kill the shared Editor.
# Start the Editor binary itself, not `unity open`: the CLI wrapper swallows the Editor's own
# stderr, so a startup failure such as "cannot open display" never reached the log (2026-11-17).
systemd-run --user --scope --unit="$unit" --description="SLOPArena canonical Unity Editor" \
  "$editor" -projectpath "$PROJECT" >"tmp/verify/$unit.log" 2>&1 &
echo "$unit" > tmp/verify/editor-scope
echo "started scope $unit; waiting up to ${TIMEOUT}s for the gateway (first import after a pull can take minutes)"

deadline=$(( $(date +%s) + TIMEOUT ))
seen=0
while [ "$(date +%s)" -lt "$deadline" ]; do
  if pgrep -f -- "-projectpath $PROJECT( |$)" >/dev/null; then
    seen=1
  elif [ "$seen" = 1 ] || [ "$(( deadline - $(date +%s) ))" -lt "$(( TIMEOUT - 60 ))" ]; then
    echo "the Editor process is gone (or never appeared); last log lines:" >&2
    tail -15 ~/.config/unity3d/Editor.log >&2
    rm -f tmp/verify/editor-scope
    exit 1
  fi
  st="$(timeout 30 bun scripts/unity-editor-gateway.ts status --project-path client/Unity 2>/dev/null | sed -n '/^{/,$p' || true)"
  state="$(printf '%s' "$st" | jq -r '.state // empty' 2>/dev/null || true)"
  settled="$(printf '%s' "$st" | jq -r '.settled // empty' 2>/dev/null || true)"
  if [ "$state" = free ] && [ "$settled" = true ]; then
    echo "ready: gateway reports free + settled"
    exit 0
  fi
  [ -n "$state" ] && echo "  gateway state=$state settled=$settled"
  sleep 15
done
echo "timed out; inspect ~/.config/unity3d/Editor.log and tmp/verify/$unit.log (license/sign-in dialog? safe-mode prompt for compile errors?)" >&2
exit 1
