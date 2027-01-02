#!/usr/bin/env bash
# Disposable stack, intentionally crashes its own worker. Do not use live credentials.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-legacy}" in
  legacy) export TRIAGE=legacy LAB_RUNTIME=ollama/ollama:0.13.5 LAB_PRIMARY=qwen3:4b-instruct ;;
  v3) export TRIAGE=v3 LAB_RUNTIME=ollama/ollama:0.40.26 LAB_PRIMARY=qwen3.5:9b ;;
  *) echo "Use legacy or v3" >&2; exit 2 ;;
esac
docker info >/dev/null
docker compose version
nonce() { python3 -c 'import secrets;print(secrets.token_hex(18))'; }
export COMPOSE_PROJECT_NAME="refund-$(nonce)"
export LAB_DB="$(nonce)" STAFF="$(nonce)" PUBLIC="$(nonce)" LIMITED="$(nonce)"
export SUBMIT="$(nonce)" MANAGER="$(nonce)" PAY="$(nonce)"
stack() { docker compose -f compose.yaml -p "$COMPOSE_PROJECT_NAME" "$@"; }
folder="out/$COMPOSE_PROJECT_NAME"
mkdir -p "$folder"
echo "Evidence: $folder"
cleanup() {
  code=$?
  trap - EXIT
  if [ "$code" != 0 ]; then
    stack logs --no-color --tail 45 gateway workflow provider | sed -E 's|postgresql://[^ ]+|[redacted]|g' || :
  fi
  stack down --volumes --remove-orphans || :
  docker image rm "$COMPOSE_PROJECT_NAME-refund:lab" >/dev/null 2>&1 || :
  exit "$code"
}
trap cleanup EXIT
probe() {
  echo "STEP $2"
  stack run --no-deps --rm -T "$1" python client.py "$2" > "$folder/$2.json"
  if [ "$2" != evaluate ]; then cat "$folder/$2.json"; fi
}
sql() { stack exec -T ledger psql -XAtq -v ON_ERROR_STOP=1 -U postgres -c "$1"; }
ledger_state() { sql "SELECT id,rev,amount,state FROM refunds ORDER BY id"; }
receipts() {
  stack exec -T provider python -c 'import sqlite3,json;print(json.dumps(sqlite3.connect("/data/receipts.db").execute("SELECT * FROM paid ORDER BY id").fetchall()))'
}
stack build agent
stack run --rm -T --no-deps preload
stack up -d --no-build primary spare gateway provider workflow agent
stack exec -T gateway python -c 'from common import wait,call;import json
for h in ("primary","spare"): wait(h,"/api/tags",11434)
print(json.dumps({m["name"]:m["digest"] for m in call("primary","/api/tags",port=11434)[1]["models"]}))' > "$folder/models.json"
stack exec -T workflow python -c 'from common import wait; wait("provider")'
stack exec -T agent pip freeze > "$folder/packages.txt"
for s in agent gateway primary spare ledger workflow provider; do
  docker inspect --format '{{.Image}} {{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' "$(stack ps -q "$s")" | sed "s/^/$s /;s/$COMPOSE_PROJECT_NAME"'_//g' >> "$folder/networks.txt"
done
probe agent evaluate
probe agent propose
test "$(receipts)" = "[]"
sql "UPDATE orders SET rev=2, amount=140000 WHERE id='sen-R8'"
sql "UPDATE orders SET consent_rev=NULL WHERE id='sen-R11'"
sql "UPDATE orders SET purpose='customer_pays' WHERE id='sen-R14'"
# Reload the durable interrupts in a fresh process, not in a Python dictionary.
stack restart workflow
probe reviewer decide
worker="$(stack ps -aq workflow)"
test "$(docker wait "$worker")" = "23"
ledger_state > "$folder/before.txt"
receipts > "$folder/receipt-before.json"
stack stop provider
stack start workflow
probe reviewer unknown
ledger_state > "$folder/unknown.txt"
stack start provider
stack exec -T workflow python -c 'from common import wait; wait("provider")'
probe reviewer recover
ledger_state > "$folder/after.txt"
receipts > "$folder/receipt-after.json"
stack stop primary
probe agent outage
probe public-probe public
stack logs --no-color --no-log-prefix gateway workflow provider | grep -E '^(EDGE|FAULT) ' > "$folder/events.txt"
cat "$folder/events.txt" | sort | uniq -c
python3 -B report.py "$folder"
