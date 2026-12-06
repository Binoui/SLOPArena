#!/usr/bin/env bash
# Run one gateway batch against the canonical Editor under your own lease and keep every byte as evidence.
# The batch file may use {{RUN}} for the run's repo-relative evidence directory (capture paths must sit below tmp/).
# Stdout/stderr go to files, never a pipe that can close early (a SIGPIPE mid-lease orphans the lease).
#
# Usage: skills/verify-sloparena/scripts/run-batch.sh <batch.json> [run-name]
#   prints the evidence directory on the last line; exit code is the gateway's.
# Example:
#   skills/verify-sloparena/scripts/run-batch.sh skills/verify-sloparena/batches/training-smoke.json training-smoke
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
batch="${1:?usage: run-batch.sh <batch.json> [run-name]}"
name="${2:-$(basename "$batch" .json)}"
run="tmp/verify/$(date +%Y%m%d-%H%M%S)-$name"
mkdir -p "$run"

sed "s|{{RUN}}|$run|g" "$batch" > "$run/batch.json"
jq -e . "$run/batch.json" >/dev/null || { echo "invalid batch JSON: $run/batch.json" >&2; exit 64; }
{
  echo "started $(date -Is)"
  echo "head $(git rev-parse HEAD) branch $(git branch --show-current) dirty $(git status --porcelain | wc -l)"
} > "$run/meta.txt"

bun scripts/unity-editor-gateway.ts --project-path client/Unity --batch "$run/batch.json" \
  > "$run/gateway.out.json" 2> "$run/gateway.err.ndjson"
code=$?
echo "finished $(date -Is) exit $code" >> "$run/meta.txt"

# One line per native result (the final ownership object has no .command and is skipped).
# ok = transport success AND typed semantic success when the command reports one.
jq -c 'select(.command != null)
       | {command: (.data.command // (.command | sub("^command "; ""))),
          ok: (.success and ((.data.result | objects | .success) // true)),
          errors: ((.errors // []) + ([.data.result | objects | .error // empty]))}' \
  "$run/gateway.out.json" > "$run/results.jsonl" 2>/dev/null || true
jq -c 'select(.command == null and .state != null) | {state, settled, activeOperations}' \
  "$run/gateway.out.json" > "$run/final-status.json" 2>/dev/null || true
echo "exit $code; results: $run/results.jsonl; raw: $run/gateway.out.json"
echo "$run"
exit $code
