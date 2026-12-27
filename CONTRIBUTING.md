# Contributing to Northwake

Use this repository for the website, cross-platform reports and test plans. Send code changes to the platform repository listed in the [device guide](README.md). Include the problem, a small reproducible test and the supported OS versions you checked.

1. Reproduce the issue with a disposable or synthetic configuration. Use the reserved `.invalid` domain and made-up identifiers in fixtures.
2. Keep changes scoped to one behavior. Preserve manual disconnect, pinned-server choice and explicit consent for optional network checks.
3. Run the tests documented by the client repository. Explain which steps require hardware or signing.
4. Redact personal data from screenshots and logs. Review the diff for subscriptions, device paths, secret material and signing profiles.

For window performance or network recovery, use the [test protocol](TESTING.md). Please separate observed results from assumptions. A client window showing “connected” is insufficient evidence of routing behavior.

## Publishing previews

Run `python3 scripts/check-releases.py` from the repository root to check the current download table and filenames against the checksum manifest. It also checks each platform link and version in both languages on the website and in the two READMEs. Once the platform releases are public, add `--online` to compare every checksum with GitHub release metadata. This makes three public API requests and skips all binary downloads. Independently verify the local build outputs before publishing.

Use `--file PATH` once for each local archive you want to check. The name must match the release table or manifest. The default check and file hashing work offline. Run `python3 -B scripts/test-releases.py` for the regression tests.
