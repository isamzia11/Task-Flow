#!/usr/bin/env bash
# Usage: verify.sh <base-url> <expected-version>
set -u
for attempt in $(seq 1 "${TRIES:-30}"); do
  body=$(curl -fsS --max-time 10 "$1/health" 2>/dev/null || true)
  echo "Attempt $attempt: ${body:-no response}"
  if echo "$body" | grep -Eq "\"version\": ?\"$2\""; then
    echo "Version $2 is live"
    exit 0
  fi
  sleep "${WAIT:-10}"
done
echo "Version $2 did not come up"
exit 1
