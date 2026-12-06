#!/usr/bin/env bash
# Tear down only what a verify run started. Evidence under tmp/verify/<run>/ is never touched.
# - Editor: stopped only if launch-editor.sh started it (scope name in tmp/verify/editor-scope)
#   and the gateway lease is free + settled. Anyone else's Editor, or a held lease, is left alone.
# - Headless player: stopped only by the scope name recorded in tmp/verify/player-scope.
# Play Mode, scenes, Training state and capture rigs are restored by each batch's own "restore" list, not here.
# Usage: skills/verify-sloparena/scripts/cleanup.sh [--keep-editor]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
keep_editor=0; [ "${1:-}" = --keep-editor ] && keep_editor=1

stop_scope() {  # $1 = recorded unit name
  local unit="$1"
  if systemctl --user is-active --quiet "$unit.scope"; then
    systemctl --user stop "$unit.scope" && echo "stopped $unit.scope"
  else
    echo "$unit.scope is not running"
  fi
}

if [ -f tmp/verify/player-scope ]; then
  stop_scope "$(cat tmp/verify/player-scope)"; rm -f tmp/verify/player-scope
fi

if [ -f tmp/verify/editor-scope ]; then
  unit="$(cat tmp/verify/editor-scope)"
  if [ "$keep_editor" = 1 ]; then
    echo "keeping Editor scope $unit (--keep-editor)"
  else
    st="$(timeout 30 bun scripts/unity-editor-gateway.ts status --project-path client/Unity 2>/dev/null | sed -n '/^{/,$p')"
    state="$(printf '%s' "$st" | jq -r '.state // empty' 2>/dev/null)"
    settled="$(printf '%s' "$st" | jq -r '.settled // empty' 2>/dev/null)"
    if [ "$state" = free ] && [ "$settled" = true ]; then
      # Graceful quit: SIGTERM (systemctl stop) crashes Unity 6000.0 in its quit path ("double fault").
      # Schedule EditorApplication.Exit 5 s out so this batch restores and releases first.
      batch="$(mktemp "${TMPDIR:-/tmp}/verify-quit.XXXXXX.json")"
      cat > "$batch" <<'EOF'
{"commands":[["editor_stop"],["eval","var t = UnityEditor.EditorApplication.timeSinceStartup + 5; UnityEditor.EditorApplication.CallbackFunction f = null; f = () => { if (UnityEditor.EditorApplication.timeSinceStartup >= t) { UnityEditor.EditorApplication.update -= f; UnityEditor.EditorApplication.Exit(0); } }; UnityEditor.EditorApplication.update += f; return \"exit scheduled\";"]],"restore":[]}
EOF
      bun scripts/unity-editor-gateway.ts --project-path client/Unity --batch "$batch" \
        > tmp/verify/quit.out.json 2> tmp/verify/quit.err.ndjson
      rm -f "$batch"
      for _ in $(seq 1 60); do
        systemctl --user is-active --quiet "$unit.scope" || break
        sleep 2
      done
      if systemctl --user is-active --quiet "$unit.scope"; then
        echo "graceful quit did not finish in 120 s; stopping the scope" >&2
        stop_scope "$unit"
      else
        echo "Editor in $unit.scope quit cleanly"
      fi
      rm -f tmp/verify/editor-scope
    else
      echo "Editor lease is '$state' (settled=$settled): someone is using it; leaving scope $unit running" >&2
    fi
  fi
else
  echo "no Editor started by verify-sloparena; leaving any running Editor alone"
fi
ls -d tmp/verify/*/ 2>/dev/null | tail -5 | sed 's/^/evidence kept: /'
