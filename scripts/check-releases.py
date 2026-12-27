"""Verify current or versioned Northwake archives without fetching binaries."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen


DIRECTORY = Path(__file__).resolve().parents[1] / "releases"
ROWS = {
    "macOS 14+ · Apple Silicon": ("macos", "Northwake.app.zip"),
    "macOS 14+ · Intel": ("macos", "Northwake-x86_64.app.zip"),
    "Android and TV 7+": ("android", "Northwake-{}-android-debug.apk"),
    "iOS Simulator": ("ios", "Northwake-{}-iOS-Simulator.app.zip"),
    "iPhone and iPad 17+": ("ios", "Northwake-{}-iOS-Unsigned.app.zip"),
}


# Engine archives shipped by the 0.1.1 through 0.1.4 previews. Keep old
# versions selectable when a future client changes its pinned engine.
ENGINE_SOURCES = {
    "macos": "veil-core-0.2.7-source.tar.gz",
    "android": "veil-core-0.2.8-source.tar.gz",
    "ios": "Xray-core-v1.260327.0-source.zip",
}


def client_assets(versions, sums):
    """Reconstruct each platform manifest, including its own published checksum."""
    result = {}
    expected_names = set()
    for client, source in ENGINE_SOURCES.items():
        names = [pattern.format(versions[client]) for app, pattern in ROWS.values() if client == app]
        names.append(source)
        if not set(names).issubset(sums):
            raise ValueError(f"Missing app or engine source archive for {client}")
        expected_names.update(names)
        lines = "".join(f"{sums[name][7:]}  {name}\n" for name in names).encode("utf-8")
        files = {name: sums[name] for name in names}
        files[f"SHA256SUMS-{client}.txt"] = "sha256:" + hashlib.sha256(lines).hexdigest()
        result[client] = files
    if sums.keys() != expected_names:
        raise ValueError("Unexpected archive in the checksum list")
    return result


def parse_checksums(manifest):
    sums = {}
    for line in manifest.splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)", line)
        if not match or match[2] in sums:
            raise ValueError(f"Invalid or duplicate checksum entry: {line}")
        sums[match[2]] = "sha256:" + match[1]

    return sums


def snapshot_catalog(directory, version):
    """Match an older download to its own release. Mac filenames are reused."""
    if not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", version):
        raise ValueError("Expected a numeric snapshot version such as 0.1.3")
    folder = directory / version
    manifest = folder / "SHA256SUMS"
    if not manifest.is_file():
        raise ValueError(f"No published checksum list for snapshot {version} in this checkout")
    sums = parse_checksums(manifest.read_text(encoding="utf-8"))
    versions = {}
    for client, pattern in ROWS.values():
        versions[client] = version
        if pattern.format(version) not in sums:
            raise ValueError(f"Missing or mismatched {client} archive in snapshot {version}")
    client_assets(versions, sums)
    return versions, sums


def catalog(table, manifest):
    sums = parse_checksums(manifest)
    versions = {}
    seen = set()
    # Other sections contain separate tables for setup and engine licenses.
    header = "| Platform | Version | File | Test constraints |"
    lines = table.splitlines()
    if lines.count(header) != 1:
        raise ValueError("Missing or repeated download table")
    for line in lines[lines.index(header) + 1:]:
        if not line.startswith("|"):
            break
        if re.fullmatch(r"[|: -]+", line):
            continue
        fields = [cell.strip() for cell in line.strip("|").split("|")]
        if len(fields) != 4:
            raise ValueError("Invalid download row")
        platform, link, file, _ = fields
        if platform not in ROWS or platform in seen:
            raise ValueError(f"Unknown or duplicate platform: {platform}")
        seen.add(platform)
        client, pattern = ROWS[platform]
        label = re.fullmatch(r"\[(\d+\.\d+\.\d+)\]\((.+)\)", link)
        if not label:
            raise ValueError(f"Expected a version link for {platform}")
        version, url = label.groups()
        target = f"releases/tag/v{version}"
        if platform == "iPhone and iPad 17+":
            target = f"tree/v{version}#signing-for-an-iphone-or-ipad"
        if url != f"https://github.com/eg5or/northwake-{client}/{target}":
            raise ValueError(f"Wrong link for {platform} {version}")
        if versions.setdefault(client, version) != version:
            raise ValueError(f"Inconsistent versions for {client}")
        name = pattern.format(version)
        if file != f"`{name}`" or name not in sums:
            raise ValueError(f"Expected file and checksum for {name}")
    if seen != ROWS.keys():
        raise ValueError(f"Missing platforms: {ROWS.keys() - seen}")
    client_assets(versions, sums)
    return versions, sums


def snapshot_links(versions, directory):
    """Clients may ship individually between common releases."""
    def components(version):
        return tuple(map(int, version.split(".")))

    snapshots = [p.name for p in directory.iterdir()
                 if p.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", p.name)]
    if not snapshots:
        raise ValueError("Missing shared release snapshot")
    version = max(snapshots, key=components)
    if any(components(v) < components(version) for v in versions.values()):
        raise ValueError("A client version predates the shared release")
    if len(set(versions.values())) == 1 and version not in versions.values():
        raise ValueError("Missing snapshot for the current shared release")
    table = (directory / "README.md").read_text(encoding="utf-8")
    if f"[{version} snapshot]({version}/)" not in table:
        raise ValueError("Missing current snapshot link")
    notes = (directory / version / "README.md").read_text(encoding="utf-8")
    tags = re.findall(r"\]\((https://github\.com/eg5or/northwake-[^/]+/releases/tag/[^)]+)\)", notes)
    expected = {f"https://github.com/eg5or/northwake-{app}/releases/tag/v{version}" for app in versions}
    if set(tags) != expected:
        raise ValueError(f"Stale client links in snapshot {version}")
    return version


def overview_link(version, path):
    """The release notes are shared, even when individual downloads are newer."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        labels = re.findall(rf"\[([^\]]+)\]\(releases/{re.escape(version)}/\)", text)
    else:
        base = "https://github.com/eg5or/northwake/releases/tag/"
        tags = re.findall(rf'<a\b[^>]*href="({re.escape(base)}[^"]+)"[^>]*>([^<]*)', text)
        labels = [label for url, label in tags if url == base + "v" + version]
    if len(labels) != 1 or re.findall(r"\d+\.\d+\.\d+", labels[0]) != [version]:
        raise ValueError(f"Stale shared release link in {path}")


def device_links(versions, path):
    """The bilingual device tables and download cards should point to the listed tags."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        table = "\n".join(line for line in text.splitlines() if line.startswith("|"))
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", table)
    else:
        cards = re.findall(r"<article\b[^>]*>(.*?)</article>", text, re.S)
        links = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>([^<]*)', "\n".join(cards))
        links = [(label, url) for url, label in links]
    for client, version in versions.items():
        base = f"https://github.com/eg5or/northwake-{client}/releases"
        matches = [(label, url) for label, url in links if url.startswith(base)]
        if len(matches) != 1:
            raise ValueError(f"{path.name} needs a single {client} release link")
        label, url = matches[0]
        if url != f"{base}/tag/v{version}" or re.findall(r"\d+\.\d+\.\d+", label) != [version]:
            raise ValueError(f"Stale {client} download in {path}")


def setup_guide(version, path):
    """Keep the signing, download and checksum instructions on one shared release."""
    text = path.read_text(encoding="utf-8")
    heading = text.split("\n", 1)[0]
    if re.findall(r"\d+\.\d+\.\d+", heading) != [version]:
        raise ValueError(f"Stale guide title in {path}")
    links = re.findall(r"\]\(([^)]+)\)", text)
    snapshot = f"releases/{version}/"
    if sorted(x for x in links if re.match(r"releases/[0-9]", x)) != [snapshot, snapshot + "SHA256SUMS"]:
        raise ValueError(f"Wrong snapshot or checksums in {path}")
    prefix = "https://github.com/eg5or/northwake-"
    required = [f"{prefix}{app}/releases/tag/v{version}" for app in ("macos", "ios", "android")]
    required.extend([
        f"{prefix}ios/tree/v{version}#signing-for-an-iphone-or-ipad",
        f"{prefix}macos/tree/v{version}#build-and-verify",
    ])
    if sorted(x for x in links if x.startswith(prefix)) != sorted(required):
        raise ValueError(f"Wrong client downloads or build instructions in {path}")


def verify_file(path, sums, *, inspect_versions=None):
    """Hash the file before optional inspection. Never install or execute it."""
    expected = sums.get(path.name)
    if expected is None:
        raise ValueError("File name is not in the selected release manifest")
    try:
        if not path.is_file():
            raise ValueError(f"Expected a local archive named {path.name}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
            if "sha256:" + digest.hexdigest() != expected:
                raise ValueError(f"SHA-256 mismatch for {path.name}. Do not install this file.")
            if inspect_versions is not None:
                from release_contents import inspect_archive
                inspect_archive(stream, path.name, inspect_versions)
    except OSError:
        raise ValueError(f"Cannot read {path.name}") from None


def check_publication(client, version, expected, release):
    if release["draft"] or release["tag_name"] != "v" + version:
        raise ValueError(f"Unexpected release for {client}")
    actual = {}
    for asset in release["assets"]:
        name = asset["name"]
        if asset["state"] != "uploaded" or not asset["digest"] or name in actual:
            raise ValueError(f"Incomplete or duplicated asset for {client}")
        actual[name] = asset["digest"]
    diff = {name for name in expected.keys() | actual.keys() if expected.get(name) != actual.get(name)}
    if diff:
        raise ValueError(f"GitHub metadata differs for {client} on " + ", ".join(sorted(diff)))


def published(versions, sums):
    for client, expected in client_assets(versions, sums).items():
        version = versions[client]
        path = f"eg5or/northwake-{client}/releases/tags/v{version}"
        with urlopen(f"https://api.github.com/repos/{path}", timeout=20) as response:
            data = json.load(response)
        check_publication(client, version, expected, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Compare GitHub release metadata")
    local = parser.add_mutually_exclusive_group()
    local.add_argument("--directory", type=Path, metavar="FOLDER",
                       help="Verify every listed archive in this folder, without scanning other files")
    parser.add_argument("--inspect", action="store_true",
                        help="After each checksum matches, check the internal release layout offline")
    local.add_argument("--file", type=Path, action="append", default=[], metavar="ARCHIVE",
                        help="Verify a local file against the current manifest. Repeat for more files.")
    parser.add_argument("--snapshot", metavar="X.Y.Z",
                        help="Check a specific shared release instead of the current downloads")
    args = parser.parse_args()
    if args.inspect and not args.file and args.directory is None:
        parser.error("--inspect needs --file or --directory")
    try:
        if args.snapshot is not None:
            versions, sums = snapshot_catalog(DIRECTORY, args.snapshot)
        else:
            versions, sums = catalog(
                (DIRECTORY / "README.md").read_text(encoding="utf-8"),
                (DIRECTORY / "SHA256SUMS").read_text(encoding="utf-8"),
            )
            shared = snapshot_links(versions, DIRECTORY)
            if set(versions.values()) == {shared} and snapshot_catalog(DIRECTORY, shared)[1] != sums:
                raise ValueError("Current and versioned checksum lists disagree")
            for guide in ("START.md", "START.ru.md"):
                setup_guide(shared, DIRECTORY.parent / guide)
            for file in ("README.md", "README.ru.md", "docs/index.html", "docs/ru/index.html"):
                device_links(versions, DIRECTORY.parent / file)
                overview_link(shared, DIRECTORY.parent / file)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.online:
        try:
            published(versions, sums)
        except (ValueError, KeyError, TypeError, OSError) as error:
            parser.error(f"Cannot verify GitHub release metadata. {error}")
    files = args.file if args.directory is None else [args.directory / name for name in sums]
    for archive in files:
        try:
            verify_file(archive, sums, inspect_versions=versions if args.inspect else None)
        except ValueError as error:
            parser.error(str(error))
        print("SHA-256 OK", archive.name + (" contents OK" if args.inspect else ""))
    print("PASS", versions, len(sums), "checksums", "online" if args.online else "offline")
