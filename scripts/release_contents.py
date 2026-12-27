"""Read the structure of Northwake previews after checking the local digest.

No archive member is unpacked to disk, executed or installed. This checks our
specific release layout. It is not a general archive or code signing validator.
"""
import hashlib
import plistlib
import re
import stat
import struct
import tarfile
import zipfile
import zlib
from xml.parsers.expat import ExpatError


ARM64 = 0x0100000C
X86_64 = 0x01000007
MAC = "Northwake.app/Contents/"
IOS = "Northwake.app/"
TUNNEL = "PlugIns/NorthwakeTunnel.appex/"
WIDGET = "PlugIns/VeilWidgets.appex/Contents/"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def member_name(name, seen):
    """Reject ambiguous names even though we never write the contents."""
    name = name.removesuffix("/")
    require("\\" not in name and ":" not in name and not set(name.split("/")) & {"", ".", ".."},
            "Invalid archive path")
    require(name not in seen, "Duplicate archive member")
    seen.add(name)


def zip_members(archive):
    seen = set()
    for entry in archive.infolist():
        member_name(entry.orig_filename, seen)
        require(entry.filename == entry.orig_filename and not entry.flag_bits & 1,
                "Invalid or encrypted ZIP entry")
        kind = stat.S_IFMT(entry.external_attr >> 16)
        require(kind in (0, stat.S_IFREG, stat.S_IFDIR), "Unexpected ZIP entry type")


def read_small(archive, name):
    require(0 < archive.getinfo(name).file_size <= 1024 * 1024, f"Unexpected size of {name}")
    return archive.read(name)


def check_mach(archive, name, cpus):
    """Check CPU headers, including both actual slices of a universal binary."""
    size = archive.getinfo(name).file_size
    with archive.open(name) as stream:
        if len(cpus) == 1:
            slices = [(cpus[0], 0, size)]
        else:
            magic, count = struct.unpack(">II", stream.read(8))
            require(magic == 0xCAFEBABE and count == len(cpus), f"Expected a universal binary in {name}")
            slices = []
            for _ in range(count):
                cpu, _, offset, length, _ = struct.unpack(">IIIII", stream.read(20))
                slices.append((cpu, offset, length))
            require(sorted(c for c, _, _ in slices) == sorted(cpus), f"Wrong architectures in {name}")
        end = stream.tell()
        for cpu, start, length in sorted(slices, key=lambda s: s[1]):
            require(start >= end and length >= 32 and start + length <= size, f"Invalid slice in {name}")
            stream.seek(start)
            magic, actual = struct.unpack("<II", stream.read(8))
            require(magic == 0xFEEDFACF and actual == cpu, f"Wrong Mach-O architecture in {name}")
            end = start + length


def apple_app(archive, version, platform, cpus):
    mac = platform == "MacOSX"
    base = MAC if mac else IOS
    extension, extension_name, suffix = ((WIDGET, "VeilWidgets", ".widgets") if mac else
                                         (TUNNEL, "NorthwakeTunnel", ".tunnel"))
    identifier = "io.github.eg5or.northwake." + ("mac" if mac else "ios")
    point = "com.apple.widgetkit-extension" if mac else "com.apple.networkextension.packet-tunnel"
    minimum = "LSMinimumSystemVersion" if mac else "MinimumOSVersion"
    build = None
    for target in ("", extension):
        folder = base + target
        executable = extension_name if target else "Northwake"
        info = plistlib.loads(read_small(archive, folder + "Info.plist"))
        expected = {
            "CFBundleIdentifier": identifier + (suffix if target else ""),
            "CFBundleExecutable": executable,
            "CFBundleShortVersionString": version,
            "CFBundlePackageType": "XPC!" if target else "APPL",
            "CFBundleSupportedPlatforms": [platform],
            minimum: "14.0" if mac else "17.0",
        }
        require(isinstance(info, dict), "Invalid bundle metadata")
        for field, value in expected.items():
            require(info.get(field) == value, f"Wrong {field} in {folder}")
        if target:
            ext = info.get("NSExtension")
            require(isinstance(ext, dict) and ext.get("NSExtensionPointIdentifier") == point,
                    "Unexpected extension type")
            require(info.get("CFBundleVersion") == build, "Extension build differs from the app")
        else:
            build = info.get("CFBundleVersion")
            require(isinstance(build, str) and build, "Missing app build number")
        check_mach(archive, folder + ("MacOS/" if mac else "") + executable, cpus)
    if mac:
        helper = MAC + "Library/VeilHelper/"
        check_mach(archive, helper + "VeilHelper", cpus)
        for script in ("install-daemon.sh", "uninstall-daemon.sh"):
            read_small(archive, helper + script)
        hashes = set()
        for core in (MAC + "Resources/veil-core", helper + "veil-core"):
            check_mach(archive, core, cpus)
            digest = hashlib.sha256()
            with archive.open(core) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            hashes.add(digest.digest())
        require(len(hashes) == 1, "Mac app and helper have different cores")


def rust_source(stream, version):
    root = f"veil-core-{version}/"
    needed = {"Cargo.lock", "Cargo.toml", "LICENSE", "rv-android/src/lib.rs", "rv-desktop/src/main.rs"}
    seen = set()
    with tarfile.open(fileobj=stream, mode="r|gz") as archive:
        for entry in archive:
            member_name(entry.name, seen)
            require(entry.isdir() or entry.isfile(), "Unexpected source entry type")
            require(entry.name == root[:-1] or entry.name.startswith(root), "Unexpected source directory")
            relative = entry.name[len(root):]
            if relative in needed:
                require(entry.isfile() and entry.size > 0, f"Missing source file {relative}")
                needed.remove(relative)
                if relative == "Cargo.toml":
                    package = archive.extractfile(entry).read(65536).decode("utf-8")
                    require(f'version = "{version}"' in package and 'license = "GPL-3.0-or-later"' in package,
                            "Unexpected Rust package version or license")
                if relative == "LICENSE":
                    require(b"GNU GENERAL PUBLIC LICENSE" in archive.extractfile(entry).read(256),
                            "Unexpected Rust license text")
    require(not needed, "Incomplete Rust source archive")


def xray_source(archive, version):
    root = f"github.com/xtls/xray-core@v{version}/"
    require(read_small(archive, root + "LICENSE").startswith(b"Mozilla Public License Version 2.0"),
            "Unexpected Xray license")
    require(read_small(archive, root + "go.mod").startswith(b"module github.com/xtls/xray-core\n"),
            "Unexpected Go module")
    for item in ("go.sum", "core/xray.go", "main/main.go"):
        require(archive.getinfo(root + item).file_size > 0, f"Missing source file {item}")


def inspect_archive(stream, name, versions):
    """Use the same file descriptor that just passed the release SHA-256 check."""
    stream.seek(0)
    rust = re.fullmatch(r"veil-core-(\d+\.\d+\.\d+)-source\.tar\.gz", name)
    xray = re.fullmatch(r"Xray-core-v(\d+\.\d+\.\d+)-source\.zip", name)
    try:
        if rust:
            return rust_source(stream, rust[1])
        with zipfile.ZipFile(stream) as archive:
            zip_members(archive)
            if xray:
                return xray_source(archive, xray[1])
            if name in ("Northwake.app.zip", "Northwake-x86_64.app.zip"):
                cpus = (ARM64,) if name == "Northwake.app.zip" else (X86_64,)
                return apple_app(archive, versions["macos"], "MacOSX", cpus)
            if name == f"Northwake-{versions['ios']}-iOS-Simulator.app.zip":
                return apple_app(archive, versions["ios"], "iPhoneSimulator", (ARM64, X86_64))
            if name == f"Northwake-{versions['ios']}-iOS-Unsigned.app.zip":
                return apple_app(archive, versions["ios"], "iPhoneOS", (ARM64,))
            if name == f"Northwake-{versions['android']}-android-debug.apk":
                from android_archive import check_apk
                return check_apk(archive, versions["android"])
            raise ValueError("Unrecognized release file")
    except (KeyError, EOFError, struct.error, zipfile.BadZipFile, plistlib.InvalidFileException,
            tarfile.TarError, OSError, zlib.error, ExpatError, NotImplementedError) as exc:
        raise ValueError(f"Missing or invalid content in {name}") from exc
