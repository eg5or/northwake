"""Small synthetic packages to test the offline content checks on Linux and macOS."""
import hashlib
import io
from pathlib import Path
import plistlib
import runpy
import struct
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from release_contents import ARM64, X86_64, inspect_archive, member_name

CHECK = runpy.run_path(str(Path(__file__).with_name("check-releases.py")))
VERSION = "1.2.3"
VERSIONS = dict.fromkeys(("macos", "ios", "android"), VERSION)
MAC = "Northwake.app/Contents/"
IOS = "Northwake.app/"
TUNNEL = "PlugIns/NorthwakeTunnel.appex/"
WIDGET = "PlugIns/VeilWidgets.appex/Contents/"
DEVICE = f"Northwake-{VERSION}-iOS-Unsigned.app.zip"
SIMULATOR = f"Northwake-{VERSION}-iOS-Simulator.app.zip"


def zip_data(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
        for name, contents in files.items():
            z.writestr(name, contents)
    return stream


def macho(cpu):
    return struct.pack("<II", 0xFEEDFACF, cpu).ljust(32, b"\x00")


def universal():
    return (struct.pack(">II", 0xCAFEBABE, 2)
            + struct.pack(">IIIII", X86_64, 3, 48, 32, 0)
            + struct.pack(">IIIII", ARM64, 0, 80, 32, 0)
            + macho(X86_64) + macho(ARM64))


def apple(mac=False, simulator=False, cpu=ARM64):
    root, ext = (MAC, WIDGET) if mac else (IOS, TUNNEL)
    info = {
        "CFBundleIdentifier": "io.github.eg5or.northwake." + ("mac" if mac else "ios"),
        "CFBundleExecutable": "Northwake",
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": "5",
        "CFBundlePackageType": "APPL",
        "CFBundleSupportedPlatforms": ["MacOSX" if mac else "iPhoneSimulator" if simulator else "iPhoneOS"],
    }
    if mac:
        info["LSMinimumSystemVersion"] = "14.0"
    else:
        info["MinimumOSVersion"] = "17.0"
    point = "com.apple.widgetkit-extension" if mac else "com.apple.networkextension.packet-tunnel"
    other = dict(info, CFBundleExecutable="VeilWidgets" if mac else "NorthwakeTunnel",
                 CFBundleIdentifier=info["CFBundleIdentifier"] + (".widgets" if mac else ".tunnel"),
                 CFBundlePackageType="XPC!", NSExtension={"NSExtensionPointIdentifier": point})
    files = {}
    for folder, data in [(root, info), (root + ext, other)]:
        files[folder + "Info.plist"] = plistlib.dumps(data, fmt=plistlib.FMT_BINARY)
        executable = folder + ("MacOS/" if mac else "") + data["CFBundleExecutable"]
        files[executable] = universal() if simulator else macho(cpu)
    if mac:
        folder = MAC + "Library/VeilHelper/"
        for name in ("VeilHelper", "veil-core"):
            files[folder + name] = macho(cpu)
        files[MAC + "Resources/veil-core"] = macho(cpu)
        for action in ("install", "uninstall"):
            files[folder + action + "-daemon.sh"] = b"fixture"
    return files


class ContentTests(unittest.TestCase):
    def test_digest_precedes_parsing_and_uses_same_file(self):
        with tempfile.TemporaryDirectory() as root:
            data = zip_data(apple()).getvalue()
            path = Path(root) / DEVICE
            path.write_bytes(data)
            sums = {DEVICE: "sha256:" + hashlib.sha256(data).hexdigest()}
            CHECK["verify_file"](path, sums, inspect_versions=VERSIONS)
            path.write_bytes(data[:-1])
            with patch("release_contents.inspect_archive") as parse:
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    CHECK["verify_file"](path, sums, inspect_versions=VERSIONS)
                parse.assert_not_called()

    def test_mac_architecture_core_and_helper(self):
        for cpu, name in [(ARM64, "Northwake.app.zip"), (X86_64, "Northwake-x86_64.app.zip")]:
            files = apple(mac=True, cpu=cpu)
            inspect_archive(zip_data(files), name, VERSIONS)
            for path in files:
                with self.subTest(missing=path), self.assertRaises(ValueError):
                    inspect_archive(zip_data({k: v for k, v in files.items() if k != path}), name, VERSIONS)
            files[MAC + "Resources/veil-core"] += b"x"
            with self.assertRaisesRegex(ValueError, "different cores"):
                inspect_archive(zip_data(files), name, VERSIONS)
        with self.assertRaisesRegex(ValueError, "architecture"):
            inspect_archive(zip_data(apple(mac=True)), "Northwake-x86_64.app.zip", VERSIONS)

    def test_bundle_metadata_must_match(self):
        target = IOS + TUNNEL + "Info.plist"
        for field, altered in [("NSExtension", {}), ("CFBundleShortVersionString", "2.0.0"),
                               ("CFBundleIdentifier", "other"), ("CFBundleVersion", "6"),
                               ("MinimumOSVersion", "18.0"), ("CFBundleExecutable", "other")]:
            files = apple()
            info = plistlib.loads(files[target])
            info[field] = altered
            files[target] = plistlib.dumps(info)
            with self.subTest(field=field), self.assertRaises(ValueError):
                inspect_archive(zip_data(files), DEVICE, VERSIONS)

    def test_ios_device_and_simulator_are_distinct(self):
        files = apple(simulator=True)
        inspect_archive(zip_data(files), SIMULATOR, VERSIONS)
        with self.assertRaisesRegex(ValueError, "Platforms"):
            inspect_archive(zip_data(files), DEVICE, VERSIONS)
        for image in [macho(ARM64), universal()[:-1], universal()[:-32] + macho(X86_64),
                      universal()[:36] + struct.pack(">I", 48) + universal()[40:]]:
            files[IOS + TUNNEL + "NorthwakeTunnel"] = image
            with self.assertRaises(ValueError):
                inspect_archive(zip_data(files), SIMULATOR, VERSIONS)

    def test_ambiguous_names_and_corrupt_files(self):
        for path in ["../other", "/absolute", "C:/file", "./a", "a//b", "a/../b", "a\\b"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                member_name(path, set())
        with self.assertRaises(ValueError):
            member_name("file/", {"file"})
        with self.assertRaises(ValueError):
            inspect_archive(io.BytesIO(b"wrong type"), DEVICE, VERSIONS)

    def test_xray_sources(self):
        root = "github.com/xtls/xray-core@v1.2.3/"
        files = {root + x: b"fixture" for x in ("go.sum", "core/xray.go", "main/main.go")}
        files[root + "LICENSE"] = b"Mozilla Public License Version 2.0"
        files[root + "go.mod"] = b"module github.com/xtls/xray-core\n"
        name = "Xray-core-v1.2.3-source.zip"
        inspect_archive(zip_data(files), name, VERSIONS)
        for path in files:
            with self.subTest(path=path), self.assertRaises(ValueError):
                inspect_archive(zip_data({**files, path: b""}), name, VERSIONS)

    def test_rust_sources(self):
        def read(files):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w:gz") as archive:
                for path, data in files.items():
                    info = tarfile.TarInfo("veil-core-1.2.3/" + path)
                    info.size = len(data)
                    archive.addfile(info, io.BytesIO(data))
            inspect_archive(stream, "veil-core-1.2.3-source.tar.gz", VERSIONS)

        files = {"rv-android/src/lib.rs": b"fixture", "rv-desktop/src/main.rs": b"fixture",
                 "Cargo.lock": b"fixture", "LICENSE": b"GNU GENERAL PUBLIC LICENSE",
                 "Cargo.toml": b'version = "1.2.3"\nlicense = "GPL-3.0-or-later"\n'}
        read(files)
        for path in files:
            with self.subTest(path=path), self.assertRaises(ValueError):
                read({k: v for k, v in files.items() if k != path})
        with self.assertRaisesRegex(ValueError, "version or license"):
            read({**files, "Cargo.toml": b'version = "1.2.4"'})


if __name__ == "__main__":
    unittest.main()
