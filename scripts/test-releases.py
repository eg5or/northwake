"""Offline regression tests for archive checks and multilingual release links."""
import hashlib
from pathlib import Path
import runpy
import tempfile
import unittest

CHECK = runpy.run_path(str(Path(__file__).with_name("check-releases.py")))
ROOT = CHECK["DIRECTORY"].parent
TABLE = (ROOT / "releases/README.md").read_text(encoding="utf-8")
MANIFEST = (ROOT / "releases/SHA256SUMS").read_text(encoding="utf-8")


class ReleaseTests(unittest.TestCase):
    def test_hash_streams_and_rejects_mutation(self):
        data = bytes(range(256)) * 4096 + b"end"
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "Northwake.app.zip"
            sums = {file.name: "sha256:" + hashlib.sha256(data).hexdigest()}
            file.write_bytes(data)
            CHECK["verify_file"](file, sums)
            file.write_bytes(data[:-1] + b"!")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                CHECK["verify_file"](file, sums)

    def test_missing_unknown_and_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            known = Path(folder) / "archive.apk"
            sums = {known.name: "sha256:" + "0" * 64}
            with self.assertRaises(ValueError):
                CHECK["verify_file"](known, sums)
            known.mkdir()
            with self.assertRaises(ValueError):
                CHECK["verify_file"](known, sums)
            renamed = Path(folder) / "other.apk"
            renamed.touch()
            with self.assertRaisesRegex(ValueError, "not in"):
                CHECK["verify_file"](renamed, sums)

    def test_catalog_requires_unique_complete_entries(self):
        lines = MANIFEST.splitlines()
        for bad in (MANIFEST + "\n" + lines[0], MANIFEST.replace("Northwake.app.zip", "other.zip"),
                    MANIFEST.replace("Northwake.app.zip", "../Northwake.app.zip"),
                    MANIFEST.replace("-iOS-Unsigned.app.zip", "-other.app.zip")):
            with self.assertRaises(ValueError):
                CHECK["catalog"](TABLE, bad)
        with self.assertRaisesRegex(ValueError, "Expected file"):
            CHECK["catalog"](TABLE.replace("-iOS-Unsigned.app.zip", "-other.app.zip"), MANIFEST)

    def test_only_the_download_table_describes_app_packages(self):
        versions, sums = CHECK["catalog"](TABLE, MANIFEST)
        unrelated = "\n\n| Header | Detail |\n|---|---|\n| A | B |\n"
        self.assertEqual(CHECK["catalog"](unrelated + TABLE + unrelated, MANIFEST), (versions, sums))
        for bad in (TABLE + "\n" + TABLE, TABLE.replace("| Platform |", "| Other |", 1),
                    TABLE.replace("| Android and TV 7+ |", "| Missing | Cell |", 1)):
            with self.assertRaises(ValueError):
                CHECK["catalog"](bad, MANIFEST)

    def test_catalog_also_requires_each_engine_source(self):
        for name in CHECK["ENGINE_SOURCES"].values():
            without = "\n".join(line for line in MANIFEST.splitlines() if not line.endswith(name))
            with self.subTest(source=name), self.assertRaisesRegex(ValueError, "engine source"):
                CHECK["catalog"](TABLE, without)
        with self.assertRaisesRegex(ValueError, "Unexpected archive"):
            CHECK["catalog"](TABLE, MANIFEST.rstrip() + "\n" + "0" * 64 + "  unlisted.zip")

    def test_publication_checks_the_platform_and_its_own_list(self):
        versions, sums = CHECK["catalog"](TABLE, MANIFEST)
        by_client = CHECK["client_assets"](versions, sums)
        for client, expected in by_client.items():
            checksum = f"SHA256SUMS-{client}.txt"
            lines = "".join(line for line in MANIFEST.splitlines(keepends=True)
                            if line.split()[1] in expected).encode("utf-8")
            self.assertEqual(expected[checksum], "sha256:" + hashlib.sha256(lines).hexdigest())
            assets = [dict(name=name, digest=digest, state="uploaded")
                      for name, digest in expected.items()]
            tag = "v" + versions[client]
            release = dict(draft=False, tag_name=tag, assets=assets)
            verify = CHECK["check_publication"]
            verify(client, versions[client], expected, release)
            for changed in [dict(draft=True), dict(tag_name=tag + "0"), dict(assets=assets[:-1]),
                            dict(assets=assets + assets[:1]),
                            dict(assets=assets[:-1] + [dict(assets[-1], digest="sha256:" + "0" * 64)]),
                            dict(assets=[dict(assets[0], state="new")] + assets[1:])]:
                with self.subTest(client=client), self.assertRaises(ValueError):
                    verify(client, versions[client], expected, {**release, **changed})

    def test_swapping_sources_between_repos_is_not_a_valid_release(self):
        versions, sums = CHECK["catalog"](TABLE, MANIFEST)
        targets = CHECK["client_assets"](versions, sums)
        files = targets["macos"].copy()
        del files[CHECK["ENGINE_SOURCES"]["macos"]]
        other = CHECK["ENGINE_SOURCES"]["android"]
        files[other] = sums[other]
        assets = [dict(name=name, digest=digest, state="uploaded") for name, digest in files.items()]
        version = versions["macos"]
        with self.assertRaisesRegex(ValueError, "metadata differs"):
            CHECK["check_publication"]("macos", version, targets["macos"],
                                       dict(draft=False, tag_name="v" + version, assets=assets))

    def test_shared_snapshot_and_independent_client_updates(self):
        versions, _ = CHECK["catalog"](TABLE, MANIFEST)
        directory = ROOT / "releases"
        shared = CHECK["snapshot_links"](versions, directory)
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            (copy / shared).mkdir()
            (copy / "README.md").write_text(TABLE, encoding="utf-8")
            notes = (directory / shared / "README.md").read_text(encoding="utf-8")
            page = copy / shared / "README.md"
            page.write_text(notes, encoding="utf-8")
            newer = dict(versions, android="999.0.0")
            self.assertEqual(CHECK["snapshot_links"](newer, copy), shared)
            with self.assertRaisesRegex(ValueError, "predates"):
                CHECK["snapshot_links"](dict(versions, android="0.0.0"), copy)
            with self.assertRaisesRegex(ValueError, "Missing snapshot"):
                CHECK["snapshot_links"](dict.fromkeys(versions, "999.0.0"), copy)
            page.write_text(notes.replace(f"android/releases/tag/v{shared}",
                                          "android/releases/tag/v0.0.0", 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Stale client links"):
                CHECK["snapshot_links"](versions, copy)

    def test_snapshot_rejects_bad_names_missing_and_mislabeled_lists(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("", "0.1", "v0.1.3", "../0.1.3", "0.1.3/extra", "0.1.9"):
                with self.assertRaises(ValueError):
                    CHECK["snapshot_catalog"](root, name)
            (root / "999.0.0").mkdir()
            (root / "999.0.0/SHA256SUMS").write_text(MANIFEST, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mismatched"):
                CHECK["snapshot_catalog"](root, "999.0.0")

    def test_mac_archive_with_reused_name_requires_the_right_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            archive = root / "Northwake.app.zip"
            archive.write_bytes(b"first build")
            for version, data in [("1.0.0", b"first build"), ("1.0.1", b"new build")]:
                (root / version).mkdir()
                lines = [hashlib.sha256(data).hexdigest() + "  " + pattern.format(version)
                         for _, pattern in CHECK["ROWS"].values()]
                lines.extend("0" * 64 + "  " + name for name in CHECK["ENGINE_SOURCES"].values())
                (root / version / "SHA256SUMS").write_text("\n".join(lines), encoding="utf-8")
            _, first = CHECK["snapshot_catalog"](root, "1.0.0")
            _, newer = CHECK["snapshot_catalog"](root, "1.0.1")
            CHECK["verify_file"](archive, first)
            with self.assertRaisesRegex(ValueError, "mismatch"):
                CHECK["verify_file"](archive, newer)

    def test_all_archived_checksum_lists(self):
        directory = ROOT / "releases"
        for manifest in directory.glob("*/SHA256SUMS"):
            version = manifest.parent.name
            with self.subTest(version=version):
                versions, entries = CHECK["snapshot_catalog"](directory, version)
                self.assertEqual(set(versions), {"macos", "ios", "android"})
                self.assertTrue(all(v == version for v in versions.values()))
                self.assertEqual(len(entries), len(manifest.read_text(encoding="utf-8").splitlines()))

    def test_setup_guides_use_one_shared_release_even_between_client_updates(self):
        versions, _ = CHECK["catalog"](TABLE, MANIFEST)
        shared = CHECK["snapshot_links"](dict(versions, android="999.0.0"), ROOT / "releases")
        with tempfile.TemporaryDirectory() as folder:
            for name in ("START.md", "START.ru.md"):
                guide = ROOT / name
                CHECK["setup_guide"](shared, guide)
                data = guide.read_text(encoding="utf-8")
                temp = Path(folder) / name
                for target in [shared, f"releases/{shared}/SHA256SUMS", f"releases/{shared}/)",
                               "macos/tree", "ios/tree", "ios/releases", "macos/releases",
                               "android/releases", "#build-and-verify", "#signing-for-an-iphone-or-ipad"]:
                    with self.subTest(guide=name, altered=target):
                        self.assertIn(target, data)
                        temp.write_text(data.replace(target, "broken", 1), encoding="utf-8")
                        with self.assertRaises(ValueError):
                            CHECK["setup_guide"](shared, temp)

    def test_localized_links_and_labels(self):
        versions, _ = CHECK["catalog"](TABLE, MANIFEST)
        shared = CHECK["snapshot_links"](versions, ROOT / "releases")
        with tempfile.TemporaryDirectory() as folder:
            for name in ("README.md", "README.ru.md", "docs/index.html", "docs/ru/index.html"):
                path = ROOT / name
                CHECK["device_links"](versions, path)
                CHECK["overview_link"](shared, path)
                data = path.read_text(encoding="utf-8")
                temp = Path(folder) / path.name
                overview = (f"releases/{shared}/" if path.suffix == ".md"
                            else f"northwake/releases/tag/v{shared}")
                temp.write_text(data.replace(overview, "missing"), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Stale shared"):
                    CHECK["overview_link"](shared, temp)
                for app, version in versions.items():
                    url = f"https://github.com/eg5or/northwake-{app}/releases/tag/v{version}"
                    # Corrupt only this row, even when all clients share a version.
                    row = next(line for line in data.splitlines() if url in line)
                    wrong_label = row.replace(version, version + "0").replace("/v" + version + "0", "/v" + version)
                    self.assertNotEqual(wrong_label, row)
                    self.assertIn(url, wrong_label)
                    for broken in (data.replace(url, url + "0"),
                                   data.replace(url, "https://example.invalid/"),
                                   data.replace(row, wrong_label, 1)):
                        with self.subTest(page=name, client=app):
                            temp.write_text(broken, encoding="utf-8")
                            with self.assertRaises(ValueError):
                                CHECK["device_links"](versions, temp)


if __name__ == "__main__":
    unittest.main()
