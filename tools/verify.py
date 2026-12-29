"""Verify a Debug iPhoneOS build and, with --signed, its actual signing identities."""
import argparse
from pathlib import Path
import plistlib
import subprocess

root = Path(__file__).resolve().parents[1]
src = root / "ios-native"
app = root / "Build/Build/Products/Debug-iphoneos/Alma.app"


def read_config():
    values = {}
    for name in ("AlmaLocal.xcconfig", "Signing.local.xcconfig"):
        path = src / name
        if not path.is_file():
            continue
        for line in path.read_text().splitlines():
            key, sep, value = line.partition("//")[0].partition("=")
            if sep:
                values[key.strip()] = value.strip()
    return values


def signed_entitlements(path):
    subprocess.run(["codesign", "--verify", "--strict", path], check=True)
    raw = subprocess.check_output(["codesign", "-d", "--entitlements", ":-", path],
                                  stderr=subprocess.DEVNULL)
    return plistlib.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signed", action="store_true")
    args = parser.parse_args()
    config = read_config()
    base = config["ALMA_LOCAL_BUNDLE_ID"]
    team = config.get("DEVELOPMENT_TEAM")
    if args.signed and not team:
        parser.error("Set DEVELOPMENT_TEAM in ios-native/Signing.local.xcconfig")
    share_group = None
    for target, suffix in (("Alma", ""), ("AlmaWidgets", ".widgets"), ("AlmaShare", ".share")):
        path = app / "PlugIns" / (target + ".appex") if suffix else app
        info = plistlib.loads((path / "Info.plist").read_bytes())
        assert info["CFBundleIdentifier"] == base + suffix, target
        assert info["CFBundleDisplayName"] == "Alma Local", target
        assert info["CFBundleSupportedPlatforms"] == ["iPhoneOS"], target
        if not suffix:
            url = info["CFBundleURLTypes"][0]
            assert url["CFBundleURLSchemes"] == ["almalocal"] and url["CFBundleURLName"] == base
        binary = path / info["CFBundleExecutable"]
        assert "arm64" in subprocess.check_output(["lipo", "-archs", binary], text=True).split()
        if args.signed:
            ent = signed_entitlements(path)
            profile = plistlib.loads(subprocess.check_output(
                ["security", "cms", "-D", "-i", path / "embedded.mobileprovision"]))
            assert team in profile["TeamIdentifier"], target
            prefix = profile["ApplicationIdentifierPrefix"][0] + "."
            assert ent["application-identifier"] == prefix + base + suffix, target
            if not suffix:
                assert ent["aps-environment"] == "development"
                assert profile["Entitlements"]["aps-environment"] == "development"
                assert prefix + base in ent["keychain-access-groups"]
                share_group = prefix + base + ".share"
            if target != "AlmaWidgets":
                assert info["AlmaShareAccessGroup"] == share_group, target
                assert share_group in ent["keychain-access-groups"], target
            print(target, "profile expires (UTC)", profile["ExpirationDate"])
        print(target, "verified for iPhoneOS arm64")
    for mode, env in (("Debug", "development"), ("", "production")):
        ent = plistlib.loads((src / "Alma" / ("Alma" + mode + ".entitlements")).read_bytes())
        assert ent["aps-environment"] == env


if __name__ == "__main__":
    main()
