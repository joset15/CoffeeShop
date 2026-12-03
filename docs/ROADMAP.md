# Roadmap

The overall plan: why the project exists, the order of the versions, and the decisions that don't
fit in an issue. For the rest:

- **What is being done:** the [milestones and issues](https://github.com/joset15/CoffeeShop/milestones)
  on GitHub. They are the only place with the scope and status of each pull request, so this file
  doesn't repeat them.
- **What is done:** [`CHANGELOG.md`](../CHANGELOG.md).

`AGENTS.md` ("Planning") explains how they work together.

## Goals

CoffeeShop demonstrates Clean Architecture and multiplatform modern C++, with quality:

- it builds and is tested on Windows and Linux;
- it follows the C++ standard: C++20 today, C++23 next;
- it has several frontends next to `apps/ConsoleApp` that reuse the same layers;
- features are added only when strictly necessary: the value is in the architecture, not in the
  business rules.

## Versions

Each version has a milestone on GitHub with the same name. See "Versions and releases" in
`AGENTS.md` for the numbering.

| Version | Goal | Needs |
|---|---|---|
| `v0.6.0` | Linux: gcc build, tests, coverage and sanitizers, locally and in the CI | |
| `v0.7.0` | Visible quality and developer documentation: GitHub apps, README badges, README and Doxygen | `v0.6.0` |
| `v0.8.0` | Fuzzing and C++23 | `v0.6.0` |
| `v0.9.0` | Qt frontend | `v0.6.0`, and preferably `v0.8.0` |
| `v0.10.0` | Sciter frontend, if it is still worth doing after Qt | `v0.9.0` |
| `v1.0.0` | Multiplatform, with its frontends | the above |

```mermaid
flowchart LR
    Linux["v0.6.0<br/>Linux"] --> Quality["v0.7.0<br/>Quality and docs"]
    Quality --> Fuzzing["v0.8.0<br/>Fuzzing and C++23"]
    Fuzzing --> Qt["v0.9.0<br/>Qt"]
    Qt --> Sciter["v0.10.0<br/>Sciter (maybe)"]
    Sciter --> One["v1.0.0"]
```

## Decisions

### Linux

- MemorySanitizer is not planned: everything would have to be instrumented, for little value.
  ThreadSanitizer only if a frontend adds threads.

### Quality and documentation

- It comes after Linux so that the coverage badge and the developer documentation cover both
  platforms from the start.
- The repository became public, with the MIT license, so that the services, their badges and the CI
  are free (#30).
- Every analyzer is measured against clang-tidy before keeping it: it stays only if it finds what
  clang-tidy doesn't. The results are in `docs/analysis/quality-tools.md`; CodeQL, SonarQube Cloud,
  Semgrep and OpenSSF Scorecard are evaluated in #41.
- Badges show real data from the CI or a service. Don't add badges with fixed values.
- Developer documentation: review the README and `docs/README_development.md`, and try `BUILD_DOC`
  (Doxygen).
- Publish the Doxygen site from the CI, on GitHub Pages (free for public repositories). CodeDocs is
  the alternative.
- Measure the documentation coverage with Coverxygen on the public API, and show it as a badge (for
  example from a Gist and shields.io, as Codecov doesn't measure documentation).

### Fuzzing and C++23

- Fuzzing comes after Linux, because the candidates need clang. Compare FuzzTest, libFuzzer and
  RapidCheck before choosing, and always run it with ASan and UBSan.
- The first targets are the `ConsoleMenu` parsing (no crash on any input) and the director's rules
  (properties).
- C++23 comes after Linux so that every feature is checked on MSVC and gcc.
- With C++23, `OrderRepository::describeOrders()` and its test double (`FakeOrderRepository`) can
  build the vector with `std::views::transform` and `std::ranges::to` instead of a raw loop: cppcheck
  suggested it (`useStlAlgorithm`), and with C++20's `std::ranges::transform` it isn't clearer.

### Frontends

- Each frontend is a new CMake app under `apps/`, with its UI in Infrastructure and its presenters
  in InterfaceAdapters. The legacy Qt files are replaced, not patched.
- Choose between Qt Widgets and QML when planning `v0.9.0`.
- With the first frontend that has JavaScript (QML, or Sciter's HTML and JavaScript), review the
  analyzers for it: Semgrep was discarded for C++ but has many JavaScript rules, CodeQL already
  covers it, and `qmllint` (from Qt) checks the `.qml` files (see `docs/analysis/quality-tools.md`).
- Qt is the first dependency that ships with the app, under the LGPL (or a commercial license): at
  the latest with `v0.9.0`, each release declares its components and licenses in an SBOM (see
  [the analysis](analysis/sbom.md)).

### CI and services

- The CI uses its minutes sparingly although the repository is public and its standard runners are
  free: Markdown-only changes run nothing, drafts only run Linux, and a new push cancels the old run
  (see "Scripts and CI" in `AGENTS.md`). It keeps the CI quick, and ready if the repository becomes
  private again. **Review this policy** if the CI grows or the way of working changes: for example,
  running everything on drafts too.
- If the repository becomes **private** again, each minute uses the plan's monthly credit, and a
  Windows minute costs more than a Linux one. Then:
  1. keep the rules above, which already save minutes;
  2. review the run after each merge into `develop`: a full run per merge, about $0.20 at November
     2026 prices. Without it, the coverage badges stop updating and new pull requests start without
     caches;
  3. check the services: Codecov and the shields.io badges need a token or stop showing, and CodeQL
     and SonarQube Cloud (#41) stop being free.

## Ideas

Not planned yet. An idea gets an issue and a milestone when it is scheduled.

- More UIs and platforms, see [the analysis](analysis/ui-and-platforms.md): a text-based UI, a UI for
  IoT and low-power devices, macOS and Android.
- A workflow that publishes the GitHub Release when a tag is pushed, with the SBOM attached and
  signed (`actions/attest-sbom`, see [the SBOM analysis](analysis/sbom.md)).
- Install the tools the CI takes from pip with their hashes: requirements files with exact versions
  and `--require-hashes`, kept up to date by hand or with `pip-compile --generate-hashes`. It would
  raise OpenSSF Scorecard's Pinned-Dependencies (7/10 today, see `docs/analysis/quality-tools.md`).
  Hashes also pin a source package such as Conan 1, which would still be built from source
  (SonarQube Cloud's `S8541`, accepted until the migration to Conan 2).
- Migrate to Conan 2, which also allows GoogleTest 1.16 or later, and is published as a wheel: the
  CI could then install every tool with `--only-binary :all:` (SonarQube Cloud's `S8541`, accepted
  for Conan 1), and generate the SBOM in CycloneDX by itself (`conan.tools.sbom`, see
  [the SBOM analysis](analysis/sbom.md)). Postponed because the owner still uses Conan 1 in other
  projects; to do at the latest with the Qt frontend (`v0.9.0`), when there are dependencies to
  declare.
- `std::span<const Ingredient>` instead of `const std::vector<Ingredient> &` in the signatures that
  take ingredients.
- `static_assert` that the `ConsoleMenu` tables cover every value of their enum.
- Store orders on disk (very low priority, see "Gotchas" in `AGENTS.md`).
- Remove the `BeverageBuildDirector_Test` cases that repeat rows of the rules table.
- One presenter per use case (`AddNewOrderPresenter`, ...), as in Robert C. Martin's examples, instead
  of one `TextPresenter` that implements every output port. Worth it if a presenter grows or needs
  its own state.
- Precompiled headers aren't used: `BUILD_USING_PCH` is `OFF` in every preset and in the CI, because
  it can't be combined with clang-tidy. Add a preset without clang-tidy and with precompiled headers
  (as `Windows x64 Debug ASan` is without clang-tidy), with a precompiled header for the tests that
  includes `<gtest/gtest.h>` (they reuse `include/pch.h`, which doesn't). Measure the gain first.
- Review the `noexcept` suggestions of MSVC's C++ Core Check (25 functions, rule F.6): `noexcept`
  is a promise for the future, so only where a function must never throw (see
  `docs/analysis/quality-tools.md`).
- Protect `develop` and `main` with a ruleset: require a pull request and the CI jobs, and block force
  pushes and deletions. It protects the owner from mistakes and raises OpenSSF Scorecard's
  Branch-Protection (3/10). Without required approvals: the only developer can't approve their own
  pull requests (see `docs/analysis/quality-tools.md`).
- Update the owner's Python, 3.8 (end of life since October 2024), to a supported version, and
  pre-commit with it. Then the codespell hook can move to `v2.4` (it needs 3.9 or later), and the
  local pre-commit to the CI's 4.x (it needs 3.11). `scripts/dev.py` must stay compatible with 3.8
  until then. Check that the tools installed in that Python (Conan 1.61, ...) work in the new one.
- Register the project at https://www.bestpractices.dev (OpenSSF Best Practices, free): a
  self-assessment with its own badge, which Scorecard's CII-Best-Practices check looks for.
- Conventional Commits (`feat: ...`, `fix: ...`, `docs: ...`) instead of today's one sentence in
  past tense, from the start of a version, so the history doesn't mix both styles. Check the format
  with a tool:
  - in pre-commit, a `commit-msg` hook (e.g. conventional-pre-commit or commitizen). It only runs
    when installed as a git hook (`pre-commit install --hook-type commit-msg`), an exception to
    today's rule of running pre-commit by hand;
  - or in the CI: the pull request's title, which becomes the merge commit's message in `develop`,
    and maybe each commit (gitlint or commitlint).

  Then decide whether `CHANGELOG.md` stays written by hand (Keep a Changelog, easier to read) or is
  generated from the commits (git-cliff, release-please).
- Compiler warnings as errors in the CI (`/WX`, `-Werror`), through a CMake option set by the Debug
  presets: today they are kept at zero by review only (see "Zero warnings" in the README). Not in
  Release, where gcc 12 reports a false `-Wrestrict` in GoogleTest's code (see "Gotchas" in
  `AGENTS.md`).
- A pull request template (`.github/pull_request_template.md`) with the checklist of `AGENTS.md`
  (`dev.py all`, pre-commit, `CHANGELOG.md`, `Closes #N`), and a short `CONTRIBUTING.md` that points
  to `AGENTS.md`.
- Signed commits (SSH or GPG), shown as "Verified" on GitHub; a ruleset could then require them.
- Mark the leaf classes `final` (concrete builders, ingredient decorators) to say that they aren't
  meant to be derived from. gcc's `-Wsuggest-final-*` points at some of them, but it was left out
  because it also points at classes that have subclasses.
