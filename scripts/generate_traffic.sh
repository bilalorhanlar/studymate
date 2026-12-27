#!/usr/bin/env bash
# Sends normal and deliberately failing requests to the StudyMate API so the
# Prometheus/Grafana panels have data to show.
#
# Usage: ./scripts/generate_traffic.sh [BASE_URL] [ROUNDS]
#   BASE_URL defaults to http://localhost:8000, ROUNDS to 20.
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"
ROUNDS="${2:-20}"

request() {
  # Prints "<status> <method> <path>" and never aborts on HTTP errors.
  local method="$1" path="$2" body="${3:-}"
  local status
  if [ -n "$body" ]; then
    status=$(curl -s -o /dev/null -w "%{http_code}" -X "$method" "$BASE_URL$path" \
      -H "Content-Type: application/json" -d "$body")
  else
    status=$(curl -s -o /dev/null -w "%{http_code}" -X "$method" "$BASE_URL$path")
  fi
  echo "$status $method $path"
}

for i in $(seq 1 "$ROUNDS"); do
  request GET /health
  request GET /tasks
  request POST /tasks "{\"title\":\"Traffic test $i\",\"due_date\":\"2026-12-31\"}"
  request PATCH /tasks/1 '{"completed":true}'

  # Controlled errors so the error panels are not empty.
  if [ $((i % 5)) -eq 0 ]; then
    request PATCH /tasks/999999 '{"completed":true}'   # 404
    request POST /tasks '{"title":""}'                  # 422
  fi
  sleep 0.5
done

echo "Done. Wait ~15 seconds for the next Prometheus scrape, then check Grafana."
