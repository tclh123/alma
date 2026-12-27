#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
./tools/build.sh provision
/usr/bin/python3 tools/verify.py --signed
echo 'VERIFIED_SIGNING'
