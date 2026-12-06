#!/usr/bin/env bash
# Read-only health check: is the canonical SLOPArena Editor worth driving right now?
# Claims no lease and sends no Editor command. Exit 0 = drivable, 1 = not drivable, 2 = busy (wait in the gateway).
# Usage: skills/verify-sloparena/scripts/doctor.sh
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
PROJECT="$ROOT/client/Unity"
verdict=0
say() { printf '%-10s %s\n' "$1" "$2"; }

# 1. Tools
for t in bun unity jq; do
  command -v "$t" >/dev/null || { say FAIL "missing tool: $t"; verdict=1; }
done

# 2. Editor process (match the canonical project path, never a bare name)
pids="$(pgrep -f -- "-projectpath $PROJECT( |$)" || true)"
if [ -z "$pids" ]; then
  say FAIL "no Editor process for $PROJECT (launch: skills/verify-sloparena/scripts/launch-editor.sh, owner's OK needed)"
  verdict=1
else
  for p in $pids; do
    scope="$(sed -n 's|^0::.*/||p' "/proc/$p/cgroup" 2>/dev/null)"
    say OK "Editor pid $p in cgroup $scope"
    case "$scope" in
      t3code-*) say WARN "Editor lives in a T3 thread scope: it dies when that thread is settled or stopped";;
    esac
  done
  [ "$(echo "$pids" | wc -w)" -gt 1 ] && { say FAIL "more than one Editor on the canonical project"; verdict=1; }
fi

# 3. Editor version vs the project's pinned version
want="$(sed -n 's/^m_EditorVersion: //p' "$PROJECT/ProjectSettings/ProjectVersion.txt")"
if [ -n "$pids" ]; then
  exe="$(readlink -f "/proc/$(echo "$pids" | head -1)/exe" 2>/dev/null)"
  case "$exe" in *"$want"*) say OK "Editor binary matches pinned $want";;
                 *) say WARN "Editor binary $exe does not name pinned $want";; esac
fi

# 4. Gateway ownership status (observation only)
st="$(timeout 30 bun scripts/unity-editor-gateway.ts status --project-path client/Unity 2>&1)"
json="$(printf '%s' "$st" | sed -n '/^{/,$p')"
state="$(printf '%s' "$json" | jq -r '.state // empty' 2>/dev/null)"
if [ -z "$state" ]; then
  say FAIL "gateway status unavailable: $(printf '%s' "$st" | tail -1)"
  verdict=1
else
  settled="$(printf '%s' "$json" | jq -r '.settled')"
  ops="$(printf '%s' "$json" | jq -r '.activeOperations')"
  owner="$(printf '%s' "$json" | jq -r '.owner.callerId // .owner // "none"' 2>/dev/null)"
  case "$state" in
    free) if [ "$settled" = true ] && [ "$ops" = 0 ]; then say OK "lease free, settled, 0 ops"
          else say WARN "lease free but settled=$settled ops=$ops"; fi;;
    held|releasing) say BUSY "lease $state by $owner (a gateway call waits for it; human:owner = the owner is playing)"
          [ "$verdict" = 0 ] && verdict=2;;
    *) say FAIL "lease state '$state' (blocked/unknown): stop, preserve evidence, tell the user; never restart on your own"
       verdict=1;;
  esac
fi

# 5. Checkout facts worth recording with any proof
say INFO "HEAD $(git rev-parse --short HEAD) on $(git branch --show-current), $(git status --porcelain | wc -l) dirty paths (shared tree: other threads' edits are normal)"
case $verdict in 0) say VERDICT "drivable";; 2) say VERDICT "busy: run your batch anyway, the gateway waits";; *) say VERDICT "not drivable";; esac
exit $verdict
