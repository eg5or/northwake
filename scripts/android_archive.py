"""Offline packaging checks for a Northwake universal debug APK."""

import re
import struct
import zipfile
import zlib


PACKAGE = "io.github.eg5or.northwake.android.debug"
# ELF class (1 = 32-bit, 2 = 64-bit) and e_machine.
CORE = {
    "lib/armeabi-v7a/librynet.so": (1, 40),
    "lib/arm64-v8a/librynet.so": (2, 183),
    "lib/x86_64/librynet.so": (2, 62),
}


def _read(archive, name, limit):
    try:
        with archive.open(name) as member:
            return member.read(limit)
    except (KeyError, zipfile.BadZipFile, OSError, EOFError, RuntimeError, zlib.error) as error:
        raise ValueError(f"Cannot read APK member {name}") from error


def _check_manifest(archive, version):
    # Current builds use a binary XML header followed by a UTF-16 string pool.
    # Check complete string entries only. This does not resolve XML attributes.
    limit = 1024 * 1024
    data = _read(archive, "AndroidManifest.xml", limit + 1)
    if not 36 <= len(data) <= limit or data[:8] != struct.pack("<HHI", 3, 8, len(data)):
        raise ValueError("Invalid AndroidManifest.xml header or size")
    kind, header, size, count, styles, flags, start = struct.unpack_from("<HHIIIII", data, 8)
    if ((kind, header) != (1, 28) or flags & 0x100 or size > len(data) - 8
            or not header + 4 * (count + styles) <= start < size):
        raise ValueError("Unexpected AndroidManifest.xml string pool")
    offsets = data[8 + header:8 + header + 4 * count]
    pool = data[8 + start:8 + size]
    for label, text in (("package", PACKAGE), ("version", version)):
        value = struct.pack("<H", len(text)) + text.encode("utf-16le") + b"\0\0"
        if not any(pool.startswith(value, offset) for (offset,) in struct.iter_unpack("<I", offsets)):
            raise ValueError(f"Missing expected {label} string in AndroidManifest.xml")


def check_apk(archive, version):
    """Inspect an open ZipFile after SHA-256, path and duplicate-name checks."""
    if (not isinstance(version, str) or len(version) > 128
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)):
        raise ValueError("Expected an Android release version")
    _check_manifest(archive, version)

    names = archive.namelist()
    dex = {name for name in names if re.fullmatch(r"classes[0-9]*\.dex", name)}
    if dex != {"classes.dex"} | {f"classes{i}.dex" for i in range(2, len(dex) + 1)}:
        raise ValueError("Missing classes.dex or a gap in the APK multidex sequence")
    for name in sorted(dex):
        data = _read(archive, name, 44)
        size = archive.getinfo(name).file_size
        if (not 112 <= size <= 0xffffffff or not re.fullmatch(rb"dex\n[0-9]{3}\0", data[:8])
                or data[32:44] != struct.pack("<III", size, 112, 0x12345678)):
            raise ValueError(f"Invalid DEX header in {name}")

    cores = {name for name in names if name.startswith("lib/") and name.endswith("/librynet.so")}
    if cores != CORE.keys():
        raise ValueError("Expected librynet.so for armeabi-v7a, arm64-v8a and x86_64")
    for name, (elf_class, machine) in CORE.items():
        size = 52 if elf_class == 1 else 64
        data = _read(archive, name, size)
        # Little-endian ELF shared object (ET_DYN) for the advertised ABI.
        if (len(data) != size or data[:7] != b"\x7fELF" + bytes((elf_class, 1, 1))
                or data[16:24] != struct.pack("<HHI", 3, machine, 1)):
            raise ValueError(f"Invalid ELF header or ABI in {name}")
