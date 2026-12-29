#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../ios-native"
build_dir="$(cd .. && /bin/pwd -P)/Build"
mode=${1:-check}
options=()
case "$mode" in
check) options+=(CODE_SIGNING_ALLOWED=NO);;
signed) options+=(CODE_SIGNING_ALLOWED=YES);;
provision) options+=(CODE_SIGNING_ALLOWED=YES -allowProvisioningUpdates);;
*) exit 2;;
esac
exec xcodebuild -project Alma.xcodeproj -scheme Alma -configuration Debug -destination 'generic/platform=iOS' -derivedDataPath "$build_dir" -jobs 4 "${options[@]}" build
