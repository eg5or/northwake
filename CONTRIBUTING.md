# Contributing to Northwake

Use this repository for the website, cross-platform reports and test plans. Send code changes to the platform repository listed in the [device guide](README.md). Include the problem, a small reproducible test and the supported OS versions you checked.

1. Reproduce the issue with a disposable or synthetic configuration. Use the reserved `.invalid` domain and made-up identifiers in fixtures.
2. Keep changes scoped to one behavior. Preserve manual disconnect, pinned-server choice and explicit consent for optional network checks.
3. Run the tests documented by the client repository. Explain which steps require hardware or signing.
4. Redact personal data from screenshots and logs. Review the diff for subscriptions, device paths, secret material and signing profiles.

For window performance or network recovery, use the [test protocol](TESTING.md). Please separate observed results from assumptions. A client window showing “connected” is insufficient evidence of routing behavior.

## Publishing previews

Run `python3 scripts/check-releases.py` from the repository root to check the current download table and filenames against the checksum manifest. It also checks each platform link and version in both languages on the website and in the two READMEs. Once the platform releases are public, add `--online` to compare every checksum with GitHub release metadata. This makes three public API requests and skips all binary downloads. Independently verify the local build outputs before publishing.

For a complete local preview, place the five builds and three matching engine source archives in the same folder. Use a trusted checkout and Python 3.9 or later.

```sh
python3 -B scripts/check-releases.py --directory path/to/release --inspect
python3 -B scripts/test-releases.py
python3 -B scripts/test-contents.py
python3 -B scripts/test-android-archive.py
```

For one file use `--file PATH --inspect`. The [package checks](releases/README.md#inspect-a-download-without-installing-it) read an archive only after a digest match. Test fixtures use synthetic files. GitHub Actions runs those tests without downloading the app archives.

Publish each platform’s own source archive and checksum file alongside its app builds. The platform lists use two spaces between each lowercase SHA-256 and the filename, one LF per line, in the order of the app table followed by the engine source. The online check verifies the resulting `SHA256SUMS-macos.txt`, `SHA256SUMS-ios.txt` and `SHA256SUMS-android.txt` digests against the corresponding release. Missing, extra or misplaced assets fail verification.

The Mac Release workflow creates its own tag and attaches the two app builds. Add the source archive and platform checksum list separately. The iOS and Android build workflows produce CI artifacts. A tag alone does not publish those previews. When changing engines or package layouts, keep the previous snapshots verifiable and add matching fixtures before changing the checks.
