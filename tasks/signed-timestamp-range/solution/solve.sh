#!/bin/sh
set -eu
cd /workspace
patch -p1 < "$(dirname "$0")/reference.patch"
mkdir -p /logs/artifacts
git add -N .
git diff --binary HEAD > /logs/artifacts/submission.patch
