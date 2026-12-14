#!/bin/sh
set -eu
# Harbor separate-verifier entrypoint; workspace starts clean.
if [ "$#" -gt 0 ]; then
    exec python "$(dirname "$0")/grade.py" "$1"
fi
mkdir -p /logs/verifier
cd /workspace
p=/logs/artifacts/submission.patch
if [ ! -f "$p" ] || [ -L "$p" ] || ! git apply --check "$p" || ! git apply "$p"; then
    printf '0\n' > /logs/verifier/reward.txt
    printf '{"reward":0,"score":0}\n' > /logs/verifier/reward.json
    printf 'Missing or invalid submission patch\n' >&2
    exit 0
fi
exec python "$(dirname "$0")/grade.py" /workspace
