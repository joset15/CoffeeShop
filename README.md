[![CI](https://github.com/joset15/CoffeeShop/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/joset15/CoffeeShop/actions/workflows/ci.yml?query=branch%3Adevelop)
[![Coverage Windows](https://img.shields.io/codecov/c/github/joset15/CoffeeShop/develop?flag=windows&label=coverage%20windows&logo=codecov)](https://app.codecov.io/gh/joset15/CoffeeShop/tree/develop?flags%5B0%5D=windows)
[![Coverage Linux](https://img.shields.io/codecov/c/github/joset15/CoffeeShop/develop?flag=linux&label=coverage%20linux&logo=codecov)](https://app.codecov.io/gh/joset15/CoffeeShop/tree/develop?flags%5B0%5D=linux)
[![Documentation coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fjoset15.github.io%2FCoffeeShop%2Fdoc-coverage.json&logo=readthedocs&logoColor=white)](https://joset15.github.io/CoffeeShop/)
[![Release](https://img.shields.io/github/v/release/joset15/CoffeeShop)](https://github.com/joset15/CoffeeShop/releases/latest)
[![License: MIT](https://img.shields.io/github/license/joset15/CoffeeShop)](./LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)

[![CodeQL](https://github.com/joset15/CoffeeShop/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/joset15/CoffeeShop/actions/workflows/github-code-scanning/codeql)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=joset15_CoffeeShop&metric=alert_status)](https://sonarcloud.io/summary/overall?id=joset15_CoffeeShop)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/joset15/CoffeeShop/badge)](https://scorecard.dev/viewer/?uri=github.com/joset15/CoffeeShop)

# CoffeeShop
Management of drink orders.

## Developer documents

Documents for the [developers](./docs/README_development.md).

The API documentation, generated with Doxygen: https://joset15.github.io/CoffeeShop/.

## Quality tools

| Tool | Status |
|---|---|
| clang-tidy 23 (about 490 checks, on every build) | In use |
| Compiler warnings (MSVC and gcc) | In use |
| AddressSanitizer and UndefinedBehaviorSanitizer, in the tests | In use |
| cppcheck 2.10 | Tried and discarded: nothing relevant that clang-tidy misses |
| DeepSource | Tried and discarded: it doubled SonarQube Cloud in C++ and showed nothing on GitHub's pull requests |
| Codecov | In use: the coverage of both systems, in the badges above |
| CodeQL (GitHub code scanning, default setup with the Extended suite) | In use: C++, Python and the GitHub Actions workflows |
| Dependency graph and Dependabot alerts | In use: the workflows' actions (GitHub doesn't read Conan's files) |
| Semgrep (Community) | Discarded for now: no C++ rules; to review with the JavaScript frontends |
| SonarQube Cloud (automatic analysis) | In use: no false positives; findings in the workflows, fixed |
| Codacy | Tried and discarded: it found the most in a probe, but with many false positives on the real code |
| OpenSSF Scorecard | In use: the repository's security practices, in the badge above |
| MSVC Code Analysis (native rules, in the Visual Studio project) | In use: nothing found so far |
| MSVC C++ Core Check | Tried and discarded: no real bug, mostly noise from GoogleTest's macros |
| Lizard | Tried and discarded: low complexity; clang-tidy limits it instead |
| codespell (a pre-commit hook) | In use: the spelling of comments, documentation and names |
| Doxygen | In use: any undocumented public API breaks the CI's documentation job |
| Coverxygen | In use: the documentation coverage of the public API, in the badge above |

How each one was measured, and why it was kept or discarded:
[docs/analysis/quality-tools.md](./docs/analysis/quality-tools.md).

## Security

To report a vulnerability, see [SECURITY.md](./SECURITY.md).

## License

[MIT](./LICENSE).
