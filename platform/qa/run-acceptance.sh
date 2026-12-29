#!/usr/bin/env bash
# Runs source-level and opt-in real PostgreSQL integration checks. Non-production only.
# Exit 0 = this selected scope passed; 1 = failed; 2 = required runtime unavailable/skipped.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:-local}"
if [[ "$MODE" != local && "$MODE" != postgres ]]; then
  echo 'usage: run-acceptance.sh [local|postgres]' >&2; exit 1
fi
printf 'Node: '; node --version
shopt -s nullglob
identity_tests=("$ROOT"/identity/*.test.mjs "$ROOT"/identity/*.test.js)
app_tests=("$ROOT"/app/*.test.mjs)
qa_tests=("$ROOT"/qa/*.test.mjs)
payment_tests=("$ROOT"/payment/*.test.mjs)
if ((${#identity_tests[@]} == 0)); then echo 'FAIL: no identity tests found'; exit 1; fi
if ((${#app_tests[@]} == 0)); then echo 'FAIL: no app tests found'; exit 1; fi
node --test "${identity_tests[@]}" "${app_tests[@]}" "${qa_tests[@]}" "${payment_tests[@]}"

if [[ "$MODE" == local ]]; then
  echo 'LOCAL_SCOPE_PASS (not full platform or PostgreSQL acceptance)'
  echo 'POSTGRES_GATE=NOT_RUN; LIVE_IDP=NOT_RUN; LIVE_PSP=NOT_RUN; LOAD_GATE=NOT_RUN; RESTORE_GATE=NOT_RUN'
  exit 0
fi
if ! command -v psql >/dev/null; then echo 'POSTGRES_GATE=BLOCKED (psql unavailable)'; exit 2; fi
# This applies schema and cluster-wide roles, so a separate disposable cluster is required,
# not merely a different database on a shared staging or production cluster.
if [[ "${QA_DISPOSABLE_CLUSTER:-}" != YES || ! "${PGDATABASE:-}" =~ ^investment_qa_[a-z0-9_]+$ ]]; then
  echo 'BLOCKED: require QA_DISPOSABLE_CLUSTER=YES + PGDATABASE=investment_qa_<suffix> on fresh, isolated cluster' >&2
  exit 2
fi
# Do not pass passwords in argv or print connection parameters. Use secure pgpass / peer auth.
export PGCONNECT_TIMEOUT=5
psqlq=(psql -X --no-password -v ON_ERROR_STOP=1)
server_ver="$("${psqlq[@]}" -Atc 'SHOW server_version_num')"
actual_db="$("${psqlq[@]}" -Atc 'SELECT current_database()')"
[[ "$actual_db" == "$PGDATABASE" && "$actual_db" =~ ^investment_qa_[a-z0-9_]+$ ]] || { echo 'BLOCKED: database guard failed'; exit 2; }
((server_ver >= 160000)) || { echo 'BLOCKED: PostgreSQL 16+ required'; exit 2; }
fresh="$("${psqlq[@]}" -Atc "SELECT NOT EXISTS(SELECT FROM pg_namespace WHERE nspname='investment') AND NOT EXISTS(SELECT FROM pg_roles WHERE rolname IN ('investment_owner','investment_auth','investment_api'))")"
[[ "$fresh" == t ]] || { echo 'BLOCKED: disposable cluster already contains product schema/roles; start clean'; exit 2; }
printf 'PostgreSQL server_version_num: %s\n' "$server_ver"
for f in 001_identity_data.sql 002_seed_synthetic.sql 003_data_tests.sql; do
  [[ -f "$ROOT/data/$f" ]] || { echo "FAIL missing $f"; exit 1; }
  "${psqlq[@]}" -f "$ROOT/data/$f"
done
"${psqlq[@]}" -f "$ROOT/qa/postgres-independent.sql"
echo 'POSTGRES_INTEGRATION_SCOPE_PASS; LIVE_IDP, HTTP_DATABASE_INTEGRATION, LOAD, RESTORE, and INDEPENDENT_SECURITY_REVIEW remain NOT_ACCEPTED.'
