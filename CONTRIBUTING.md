# Contributing to Northwake

Use this repository for the website, cross-platform reports and test plans. Send code changes to the platform repository listed in the [device guide](README.md). Include the problem, a small reproducible test and the supported OS versions you checked.

1. Reproduce the issue with a disposable or synthetic configuration. Use the reserved `.invalid` domain and made-up identifiers in fixtures.
2. Keep changes scoped to one behavior. Preserve manual disconnect, pinned-server choice and explicit consent for optional network checks.
3. Run the tests documented by the client repository. Explain which steps require hardware or signing.
4. Redact personal data from screenshots and logs. Review the diff for subscriptions, device paths, secret material and signing profiles.

For window performance or network recovery, use the [test protocol](TESTING.md). Please separate observed results from assumptions. A client window showing “connected” is insufficient evidence of routing behavior.
