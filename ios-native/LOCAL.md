# Alma Local for iPhone

This branch starts at [Alma v0.4.3139](https://github.com/yetone/alma/tree/v0.4.3139). It keeps the iOS app in the upstream directory and builds it under the name **Alma Local**. The app, Share extension and widget use a separate bundle namespace. Widget and share links use `almalocal://`. Scan pairing codes from inside Alma Local.

## Build

Use Xcode with the iOS SDK, Metal Toolchain and XcodeGen. The Debug build has been tested with Xcode 26.6. Run the following from the repository root.

```sh
(cd ios-native && xcodegen generate)
./tools/build.sh check
/usr/bin/python3 tools/verify.py
```

The unsigned check uses a generic iOS device. Its output replaces the Debug product in `Build/`. Keep a copy of any signed build you need before running it.

## Sign a personal copy

Create `ios-native/Signing.local.xcconfig` and supply your own values for these settings. Git ignores this file.

```xcconfig
DEVELOPMENT_TEAM = YOUR_TEAM_ID
ALMA_LOCAL_BUNDLE_ID = com.example.yourname.alma
```

Use a unique base identifier with Push Notifications enabled. Keep that identifier and the signing team stable across upgrades to retain pairing and shared Keychain access. The widget and Share extension append `.widgets` and `.share`.

Generate the project as above, then open `ios-native/Alma.xcodeproj` in Xcode. For an existing signing setup, run the following from the repository root.

```sh
./tools/build.sh signed
/usr/bin/python3 tools/verify.py --signed
```

The verifier checks the app and both extensions, including their signatures, bundle IDs, shared Keychain group and development push entitlement. To let Xcode register identifiers or update provisioning profiles, use `./tools/sign-local.sh` with an authorized Apple account. The script does not install or upload the app.

Debug notifications use APNs Sandbox. Configure the [self-hosted relay](https://github.com/yetone/alma-relay#phone-notifications) with the base identifier as its APNs topic. Keep the APNs private key and relay credentials outside this repository.

## Maintaining this branch

Keep the upstream repository as `upstream` and the fork as `origin`. To review a new release, fetch its tag and compare the changes under `ios-native/` before merging the tag into `ios-local`. If using a shallow checkout, fetch enough history for Git to find the common ancestor first. Regenerate the Xcode project after merging and repeat the signed checks.

The Swift changes split complex view expressions and use explicit model picker bindings for the Swift 6.3 compiler. Recheck those changes when updating Xcode or adopting newer upstream views.
