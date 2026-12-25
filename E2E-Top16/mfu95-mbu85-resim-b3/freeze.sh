#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 verify.py > verify.log
find . -type f ! -name SHA256SUMS ! -path '*/__pycache__/*' -print0 |
    xargs -0 shasum -a 256 | LC_ALL=C sort -k2 > SHA256SUMS
shasum -a 256 -c SHA256SUMS
