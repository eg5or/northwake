"""Cross-check the current download table and SHA-256 manifest without fetching binaries."""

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
    "iPhone and iPad 17+": ("ios", None),
}


def catalog(table, manifest):
    sums = {}
    for line in manifest.splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)", line)
        if not match or match[2] in sums:
            raise ValueError(f"Invalid or duplicate checksum entry: {line}")
        sums[match[2]] = "sha256:" + match[1]

    versions = {}
    seen = set()
    for line in table.splitlines():
        if not line.startswith("| ") or line.startswith("| Platform |"):
            continue
        platform, link, file, _ = (cell.strip() for cell in line.strip("|").split("|"))
        if platform not in ROWS or platform in seen:
            raise ValueError(f"Unknown or duplicate platform: {platform}")
        seen.add(platform)
        client, pattern = ROWS[platform]
        label = re.fullmatch(r"\[(\d+\.\d+\.\d+)\]\((.+)\)", link)
        if not label:
            raise ValueError(f"Expected a version link for {platform}")
        version, url = label.groups()
        target = f"releases/tag/v{version}" if pattern else f"tree/v{version}#signing-for-an-iphone-or-ipad"
        if url != f"https://github.com/eg5or/northwake-{client}/{target}":
            raise ValueError(f"Wrong link for {platform} {version}")
        if versions.setdefault(client, version) != version:
            raise ValueError(f"Inconsistent versions for {client}")
        if pattern:
            name = pattern.format(version)
            if file != f"`{name}`" or name not in sums:
                raise ValueError(f"Expected file and checksum for {name}")
    if seen != ROWS.keys():
        raise ValueError(f"Missing platforms: {ROWS.keys() - seen}")
    if f"Northwake-{versions['ios']}-iOS-Unsigned.app.zip" not in sums:
        raise ValueError("Missing unsigned iOS checksum")
    return versions, sums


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


def verify_file(path, sums):
    """Hash the chosen archive without opening it as a package or executing it."""
    expected = sums.get(path.name)
    if expected is None:
        raise ValueError("File name is not in this checkout's release manifest")
    try:
        if not path.is_file():
            raise ValueError(f"Expected a local archive named {path.name}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError:
        raise ValueError(f"Cannot read {path.name}") from None
    if "sha256:" + digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}. Do not install this file.")


def published(versions):
    result = {}
    for client, version in versions.items():
        path = f"eg5or/northwake-{client}/releases/tags/v{version}"
        with urlopen(f"https://api.github.com/repos/{path}", timeout=20) as response:
            release = json.load(response)
        if release["draft"] or release["tag_name"] != "v" + version:
            raise ValueError(f"Unexpected release at {path}")
        for asset in release["assets"]:
            name = asset["name"]
            if asset["state"] != "uploaded" or not asset["digest"]:
                raise ValueError(f"Incomplete asset: {name}")
            if name == f"SHA256SUMS-{client}.txt":
                continue
            if name in result:
                raise ValueError(f"Duplicate asset: {name}")
            result[name] = asset["digest"]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Compare GitHub release metadata")
    parser.add_argument("--file", type=Path, action="append", default=[], metavar="ARCHIVE",
                        help="Verify a local file against the current manifest. Repeat for more files.")
    args = parser.parse_args()
    versions, sums = catalog(
        (DIRECTORY / "README.md").read_text(encoding="utf-8"),
        (DIRECTORY / "SHA256SUMS").read_text(encoding="utf-8"),
    )
    for file in ("README.md", "README.ru.md", "docs/index.html", "docs/ru/index.html"):
        device_links(versions, DIRECTORY.parent / file)
    if args.online:
        remote = published(versions)
        diff = {name for name in sums.keys() | remote.keys() if sums.get(name) != remote.get(name)}
        if diff:
            parser.error("GitHub metadata differs for " + ", ".join(sorted(diff)))
    for archive in args.file:
        try:
            verify_file(archive, sums)
        except ValueError as error:
            parser.error(str(error))
        print("SHA-256 OK", archive.name)
    print("PASS", versions, len(sums), "checksums", "online" if args.online else "offline")
