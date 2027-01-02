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

A modern C++ project (C++20, moving to C++23) for Windows and Linux that implements **Clean
Architecture** and classic GoF design patterns on a small domain: drink orders in a coffee shop.

The domain is deliberately simple. The goal is to show, on real code, how to:

- keep the dependencies between layers pointing inward, and test it;
- build and test the same code with MSVC on Windows and gcc on Linux;
- assure the software's quality at every level, from the editor to the CI;
- try quality and security tools, and keep only those that find something relevant;
- put several user interfaces on the same core (a console today; Qt and others planned).

## Architecture

| Layer | What it holds |
|---|---|
| Domain | Beverages, ingredients (Decorator), factories (Simple Factory), builders and their director (Builder) |
| Application | The use cases, their output ports and the order repository interface |
| InterfaceAdapters | The controller, the text presenter and the order repository |
| Infrastructure | The console menus |
| App | `main()`: the composition root, which creates and wires everything |

```mermaid
flowchart LR
    Infrastructure --> InterfaceAdapters --> Application --> Domain
```

Dependencies point inward only. Two architecture tests check it with the other tests, on every
pull request: on the `#include`s and on the libraries' links. The [API documentation](https://joset15.github.io/CoffeeShop/)
has the UML class diagram of each class.

## Getting started

Requirements: CMake 3.30 or later (3.x), Ninja, Python 3.11 or later, Conan 1.x (in a Python up to
3.11), and MSVC (Visual Studio 2022) on Windows or gcc 12 or later on Linux. clang-tidy 23 runs on
every build. The details, for both systems, are in [the setup](./AGENTS.md#setup).

```bash
python scripts/dev.py test        # configure, build and run every test
python scripts/dev.py all         # everything the CI runs on this system
python scripts/dev.py docs        # the API documentation and its coverage (needs Doxygen)
```

## Tests

| Kind | What it checks | Count |
|---|---|---|
| Unit tests (GoogleTest) | Each class on its own, with hand-written test doubles | 55 |
| Integration tests (GoogleTest) | The builders and the director with the real domain, and the table of ingredient rules | 52 |
| Architecture tests (CTest) | The dependency rule between the layers: includes and links | 2 |
| App scenarios (CTest) | The console app end to end, with redirected input | 2 |

They run with AddressSanitizer (Windows and Linux), and with LeakSanitizer and
UndefinedBehaviorSanitizer (Linux). The line coverage is measured on both systems (badges above).

## Clean code

- **Naming:** classes `CamelCase`, functions and variables `camelBack`, members `m_` + `CamelCase`,
  namespaces `lower_case`. clang-tidy checks it, and a wrong name breaks the build.
- **Format:** clang-format for C++ (Allman braces, 80 columns, includes grouped by layer), gersemi
  and cmake-lint for CMake, ruff for Python, and EditorConfig for every file.
- **Spelling:** codespell checks comments, documentation and also the words inside names.
- **Static analysis:** clang-tidy 23 (about 490 checks, cognitive complexity at most 15, include
  what you use). Its findings break the build, and a noisy check is disabled with its reason, never
  silenced with `NOLINT`.
- **Design:** Clean Architecture with its dependency rule tested, GoF patterns, dependencies
  injected by reference, and `main()` as the composition root: no singletons or global state.
- **Documentation:** Doxygen comments on the whole public API, at 100% (badge above).

## Memory safety

Memory safety is the main criticism of C and C++ today: Microsoft and the Chromium project have
reported that about 70% of their serious security bugs are memory safety bugs. This project shows how far
modern C++ and its tools go against each risk, and says what is still left:

| Risk | Prevented by (how the code is written) | Detected by | Gaps and plans |
|---|---|---|---|
| Leaks | One owner per object (`std::unique_ptr`), RAII, no `new` or `delete` | LeakSanitizer (Linux), the MSVC CRT leak check in Debug, clang-tidy (`owning-memory`, `NewDeleteLeaks`) | |
| Use after free, dangling references | References for what is only used; `main()` creates the objects in dependency order, so none outlives what it points to | AddressSanitizer; clang-tidy (`dangling-handle`, `return-const-ref-from-parameter`) | A Safe C++ measurement ([#64](https://github.com/joset15/CoffeeShop/issues/64)); `std::reference_wrapper` for the injected dependencies (`v0.9.0`) |
| Out of bounds | `std::vector`, `std::array` and ranges; no C arrays and no unchecked `operator[]` | AddressSanitizer; MSVC Debug's checked iterators; clang-tidy (`avoid-c-arrays`, `pro-bounds-*`); MSVC Code Analysis | The standard library's hardening ([#64](https://github.com/joset15/CoffeeShop/issues/64)); fuzzing (`v0.9.0`) |
| Uninitialized memory | Every member initialized in its declaration or its constructor | clang-tidy (`init-variables`, `pro-type-member-init`); MSVC Code Analysis | MemorySanitizer isn't planned |
| Use after move | | clang-tidy (`use-after-move`, `cplusplus.Move`) | |
| Undefined behavior | No C casts, `reinterpret_cast`, `const_cast` or unions | UndefinedBehaviorSanitizer (Linux; MSVC has none); clang-tidy (`pro-type-cstyle-cast`, `-reinterpret-cast`, `-const-cast`, `-union-access`) | |
| Data races | No threads yet | | ThreadSanitizer with the threads (`v0.10.0`) |
| Malformed input | `ConsoleMenu` parses each answer with `std::from_chars`, checks its range, and reads its tables with `.at()` | Unit tests and end-to-end scenarios | Fuzzing (`v0.9.0`) |

- clang-tidy's findings break the build, and the sanitizers run with the tests on every pull request
  (see "Software quality").
- MSVC Code Analysis runs on the Visual Studio project, which builds the app without the tests.

## Zero warnings

No warning gets into `develop`:

- clang-tidy, Doxygen, the documentation coverage (below 100%) and the Visual Studio project
  (`/warnaserror`) break the build on any warning;
- the compiler warnings (MSVC `/W4`, gcc `-Wall -Wextra` and many more) are at zero, kept so in
  review. Making them errors in the CI is planned.

## Software quality

The quality and security tools (DevSecOps), one table per language after one for the whole
repository. Each row says what runs in the CI (pre-commit, the build, the tests or a service) and
what the editor shows while you write, with the same settings:
[docs/editor-setup.md](./docs/editor-setup.md). Every tool tried, how it was measured, and why it
was kept or discarded: [docs/analysis/quality-tools.md](./docs/analysis/quality-tools.md).

**The whole repository**

| Category | In the CI | In the editor | Notes |
|---|---|---|---|
| Basic format | pre-commit: trailing whitespace, final newline, line endings | EditorConfig | `.editorconfig` |
| File hygiene | pre-commit: JSON and YAML validity, large files, merge conflicts, Windows-illegal names | | |
| Spelling | codespell, in pre-commit | Visual Studio's spell checker; Code Spell Checker (VS Code) | codespell also checks the words inside names |
| Secrets | GitHub's secret scanning, with push protection | | |
| Dependencies | Dependabot alerts and the dependency graph | | Conan's dependencies get no alerts; an SBOM is planned |
| Repository practices | OpenSSF Scorecard | | Badge above |

Tried and discarded: gitleaks (found nothing; push protection already blocks known tokens).

**C++**

| Category | In the CI | In the editor | Notes |
|---|---|---|---|
| Format | clang-format 23, in pre-commit | clang-format 23: as you type and on save (Visual Studio), on save (VS Code) | `.clang-format` |
| Static analysis and naming | clang-tidy 23 on every build, compiler warnings, MSVC Code Analysis | clang-tidy 23: the Error List when building (Visual Studio), on open and on save (VS Code) | About 490 checks; a finding breaks the build |
| Quality and security (SAST) | SonarQube Cloud, CodeQL | SonarQube for IDE, in connected mode | |
| Tests | Unit, integration, architecture and end-to-end tests (GoogleTest, CTest) | Test Explorer (Visual Studio), CMake Tools (VS Code) | |
| Dynamic analysis | AddressSanitizer (Windows, Linux), UndefinedBehaviorSanitizer (Linux) | | See "Memory safety" |
| Coverage | OpenCppCoverage and gcovr, sent to Codecov | | Lines, badges above |
| Documentation | Doxygen (warnings break the build), Coverxygen (100%) | `///` comment stubs | |

Tried and discarded: cppcheck (nothing that clang-tidy misses), MSVC C++ Core Check (noise, no
real bug), Lizard (low complexity; clang-tidy limits it), DeepSource (doubled SonarQube Cloud),
Codacy (too many false positives), Semgrep (no C++ rules). Planned: fuzzing and the standard
library's hardening (`v0.9.0`), ThreadSanitizer and micro-benchmarks (`v0.10.0`).

**CMake**

| Category | In the CI | In the editor | Notes |
|---|---|---|---|
| Format | gersemi, in pre-commit | | `.gersemirc` |
| Lint | cmake-lint, in pre-commit | | `.cmakelintrc` |
| Architecture | The `Architecture.LayerLinks` test: the libraries' links point inward | | |

Both editors open the project through its presets (Visual Studio's CMake support, CMake Tools).

**Python** (`scripts/dev.py`)

| Category | In the CI | In the editor | Notes |
|---|---|---|---|
| Format | ruff, in pre-commit | ruff (VS Code), on save | `ruff.toml` |
| Lint and security | ruff, with its security rules, in pre-commit; CodeQL, SonarQube Cloud | ruff and SonarQube for IDE (VS Code) | |
| Tests | None yet | | An idea in the roadmap |

**Workflows** (GitHub Actions)

| Category | In the CI | In the editor | Notes |
|---|---|---|---|
| Schema | check-jsonschema, in pre-commit | YAML and GitHub Actions extensions (VS Code) | |
| Security | zizmor, in pre-commit; CodeQL, SonarQube Cloud, OpenSSF Scorecard | | Actions pinned by commit SHA; read-only tokens, except in the jobs that publish |
| Dependencies | Dependabot: a monthly pull request, versions at least a week old | | |

Tried and discarded: actionlint (only found what five other tools find).

**Planned languages:** QML with Qt (qmlformat, qmllint, Qt Quick Test), and JavaScript, HTML and CSS
with Sciter (Prettier, ESLint, Stylelint; CodeQL and SonarQube Cloud already cover JavaScript).
Each one gets its table when it arrives.

## Continuous integration

GitHub Actions runs the tests, the sanitizers, the coverage, the Visual Studio project, the
documentation and pre-commit, on Windows and Linux, on every pull request. Draft pull requests run
only the Linux jobs, to save minutes. After each merge into `develop`, it publishes the
documentation on GitHub Pages. There is no continuous delivery yet: releases are made by hand.

## Security and supply chain

- **Code scanning:** CodeQL (C++, Python and the workflows) and SonarQube Cloud.
- **Dependencies:** Dependabot alerts, and a monthly pull request that updates the GitHub Actions,
  with versions published at least a week before.
- **Secrets:** secret scanning, with push protection.
- **The workflows:** every action pinned by commit SHA, read-only tokens except in the jobs that
  publish (the documentation, and Scorecard's results), no token left in the checkouts, tools
  installed with exact versions, and Doxygen's binary checked against its SHA256. zizmor audits them before each commit.
- **Practices:** OpenSSF Scorecard (badge above).
- **SBOM:** planned with the migration to Conan 2 and the Qt frontend, attached to each release:
  see [the analysis](./docs/analysis/sbom.md).
- **Vulnerabilities:** reported privately, see [SECURITY.md](./SECURITY.md).

## Documentation

- **API:** https://joset15.github.io/CoffeeShop/, generated by Doxygen from the public headers,
  with UML class diagrams, and published by the CI after each merge into `develop`.
- **For developers:** [docs/README_development.md](./docs/README_development.md) (the folders and
  the libraries) and [AGENTS.md](./AGENTS.md) (how the project is organized, built and tested, and
  its conventions).
- **Plans:** [the roadmap](./docs/ROADMAP.md), and [the analyses](./docs/analysis/) of the options
  considered.
- **Changes:** [CHANGELOG.md](./CHANGELOG.md), in the [Keep a Changelog](https://keepachangelog.com/)
  format, with [Semantic Versioning](https://semver.org/).

## User interfaces

| Interface | Status |
|---|---|
| Console | Done |
| Text-based UI (FTXUI), showing the orders prepared in threads | Planned (`v0.10.0`) |
| Qt (Widgets or QML) | Planned (`v0.11.0`) |
| Sciter | Planned (`v0.12.0`), if it is still worth it after Qt |
| IoT, macOS, Android | Ideas, see [the analysis](./docs/analysis/ui-and-platforms.md) |

## Roadmap

| Version | Goal |
|---|---|
| `v0.6.0` | Linux build (released) |
| `v0.7.0` | Visible quality and developer documentation |
| `v0.8.0` | Architecture decision records (ADRs), and releases built by the CI |
| `v0.9.0` | Fuzzing and C++23 |
| `v0.10.0` | Concurrency and performance: threads, a text-based UI, benchmarks and a profiler |
| `v0.11.0` | Qt frontend |
| `v0.12.0` | Sciter frontend, if it is still worth it |
| `v1.0.0` | Multiplatform, with its frontends |

See [docs/ROADMAP.md](./docs/ROADMAP.md) and the
[milestones](https://github.com/joset15/CoffeeShop/milestones).

## License

[MIT](./LICENSE).
