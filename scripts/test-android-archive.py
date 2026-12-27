"""Synthetic, in-memory APK fragments for android_archive.check_apk."""

import io
import struct
import unittest
import zipfile

from android_archive import check_apk


VERSION = "1.2.3"
PACKAGE = "io.github.eg5or.northwake.android.debug"


def manifest(package=PACKAGE, version=VERSION):
    strings = bytearray()
    offsets = bytearray()
    for text in ("manifest", package, version):
        offsets.extend(struct.pack("<I", len(strings)))
        strings.extend(struct.pack("<H", len(text)) + text.encode("utf-16le") + b"\0\0")
    start = 28 + len(offsets)
    size = start + len(strings)
    header = struct.pack("<HHIIIIII", 1, 28, size, 3, 0, 0, start, 0)
    return struct.pack("<HHI", 3, 8, 8 + size) + header + offsets + strings


def elf(bits, machine):
    prefix = b"\x7fELF" + bytes((1 if bits == 32 else 2, 1, 1))
    data = prefix.ljust(16, b"\0") + struct.pack("<HHI", 3, machine, 1)
    return data.ljust(52 if bits == 32 else 64, b"\0")


def dex():
    fields = struct.pack("<III", 112, 112, 0x12345678)
    return (b"dex\n037\0".ljust(32, b"\0") + fields).ljust(112, b"\0")


def fixture():
    return {
        "AndroidManifest.xml": manifest(),
        "classes.dex": dex(),
        "lib/armeabi-v7a/librynet.so": elf(32, 40),
        "lib/arm64-v8a/librynet.so": elf(64, 183),
        "lib/x86_64/librynet.so": elf(64, 62),
    }


def inspect(files):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in files.items():
            archive.writestr(name, body)
    with zipfile.ZipFile(data) as archive:
        return check_apk(archive, VERSION)


class ArchiveTests(unittest.TestCase):
    def test_single_and_multiple_dex(self):
        files = fixture()
        self.assertIsNone(inspect(files))
        files.update({f"classes{i}.dex": dex() for i in range(2, 11)})
        files["lib/arm64-v8a/libother.so"] = b"unrelated"
        self.assertIsNone(inspect(files))

    def test_missing_and_empty_entries(self):
        for name in fixture():
            with self.subTest(name=name):
                files = fixture()
                del files[name]
                with self.assertRaises(ValueError):
                    inspect(files)
                files[name] = b""
                with self.assertRaises(ValueError):
                    inspect(files)

    def test_manifest_markers_and_bounds(self):
        unindexed = bytearray(manifest())
        struct.pack_into("<I", unindexed, 36 + 8, 0)
        for data in (b"plain text", manifest()[:-1], manifest(version=VERSION + "0"),
                     manifest(package=PACKAGE + ".other"), unindexed, bytes(1024 * 1024 + 1)):
            with self.assertRaises(ValueError):
                inspect({**fixture(), "AndroidManifest.xml": data})

    def test_secondary_dex_headers_and_numbering(self):
        for name, data in (("classes3.dex", dex()), ("classes2.dex", b""),
                           ("classes2.dex", dex() + b"x"), ("classes.dex", bytes(112))):
            with self.assertRaises(ValueError):
                inspect({**fixture(), name: data})

    def test_wrong_abi_class_endianness_and_type(self):
        arm = "lib/arm64-v8a/librynet.so"
        valid = elf(64, 183)
        for data in (elf(64, 62), elf(32, 183).ljust(64, b"\0"), valid[:24], bytes(64),
                     valid[:5] + b"\2" + valid[6:], valid[:16] + b"\2" + valid[17:]):
            with self.assertRaisesRegex(ValueError, "ELF"):
                inspect({**fixture(), arm: data})

    def test_unadvertised_core(self):
        with self.assertRaisesRegex(ValueError, "librynet"):
            inspect({**fixture(), "lib/x86/librynet.so": elf(32, 3)})


if __name__ == "__main__":
    unittest.main()
