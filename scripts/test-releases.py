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
                    MANIFEST.replace("Northwake.app.zip", "../Northwake.app.zip")):
            with self.assertRaises(ValueError):
                CHECK["catalog"](TABLE, bad)

    def test_localized_links_and_labels(self):
        versions, _ = CHECK["catalog"](TABLE, MANIFEST)
        with tempfile.TemporaryDirectory() as folder:
            for name in ("README.md", "README.ru.md", "docs/index.html", "docs/ru/index.html"):
                path = ROOT / name
                CHECK["device_links"](versions, path)
                data = path.read_text(encoding="utf-8")
                temp = Path(folder) / path.name
                for app, version in versions.items():
                    url = f"https://github.com/eg5or/northwake-{app}/releases/tag/v{version}"
                    for broken in (data.replace(url, url + "0"),
                                   data.replace(url, "https://example.invalid/"),
                                   data.replace(version, version + "0").replace("/v" + version + "0", "/v" + version)):
                        with self.subTest(page=name, client=app):
                            temp.write_text(broken, encoding="utf-8")
                            with self.assertRaises(ValueError):
                                CHECK["device_links"](versions, temp)


if __name__ == "__main__":
    unittest.main()
