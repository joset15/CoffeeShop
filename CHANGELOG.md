# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- MIT license. The repository is public.
- Codecov: the CI uploads the coverage of both systems, each with its own flag.
- README badges: coverage per system, last release and license. The CI badge shows `develop`.
- The CI also runs after every merge into `develop`, for the coverage badges and the caches.
- Quality and security tools: CodeQL (GitHub code scanning), SonarQube Cloud, OpenSSF Scorecard (a
  workflow), and the dependency graph with Dependabot alerts. Their badges in the README.
- `SECURITY.md`: how to report a vulnerability privately.
- `docs/analysis/quality-tools.md`: every tool tried, how it was measured and why it was kept or
  discarded.
- codespell, as a pre-commit hook: the spelling of comments, documentation and names, also in the
  CI. Its settings in `.codespellrc`, and valid words in `.codespell-ignore-words.txt`.
- Architecture tests (`Architecture.LayerIncludes`, `Architecture.LayerLinks`): the Clean
  Architecture dependency rule, checked on the includes and on the libraries' links.
- The API documentation (Doxygen, with UML class diagrams), published on GitHub Pages
  (https://joset15.github.io/CoffeeShop/) after each merge into `develop`. The CI generates it on
  every pull request, and any Doxygen warning fails it. `python scripts/dev.py docs` and the
  `Docs` presets generate it locally, without Conan or clang-tidy.
- The graph of the libraries and their links (`cmake --graphviz`), published with the documentation
  as `libraries.svg`.
- The documentation coverage of the public API, measured with Coverxygen by `dev.py docs` and the
  CI: in the job summary and as a README badge. Below 100% it fails. The namespaces are documented
  (`docs/doxygen/namespaces.dox`).
- ruff (lint, with security rules, and format of the Python code) and zizmor (the security of the
  GitHub Actions workflows), as pre-commit hooks, with their settings in `ruff.toml` and
  `.github/zizmor.yml`. actionlint and gitleaks were tried and discarded; the reasons are in
  `docs/analysis/quality-tools.md`.
- `docs/editor-setup.md`: how to set up Visual Studio 2022 and VS Code so that they apply the CI's
  tools while you write (clang-format, clang-tidy, SonarQube for IDE, spelling, ruff, the
  workflows' schema), `.vscode/extensions.json` with the recommended VS Code extensions, and
  `.sonarlint/CoffeeShop.json`, which shares SonarQube for IDE's binding to SonarQube Cloud (no token).
- An independent review of every pull request before it is opened, docs-only ones too, and a code
  review of each version before its release, by a reviewer that didn't write the change
  (`AGENTS.md`, "Git / PR guidelines").
- Milestones titled `vX.Y.Z · <short goal>`, with a Markdown description (goal, scope, what is out
  or discarded, status), see `AGENTS.md`, "Planning".

### Changed

- The Windows coverage report (`cobertura.xml`) has paths relative to the repository, as on Linux.
- Every GitHub action is pinned by commit SHA. The tools the CI installs with pip have exact
  versions, and come from wheels only (except Conan 1, only published as source).
- `BUILD_DOC` uses CMake's `doxygen_add_docs()` (`cmake/doxygen.cmake`) instead of a full
  Doxyfile with absolute paths, documents only the public API (`include/`), needs Doxygen 1.18,
  and its `doc_doxygen` target is no longer built with everything else.
- Every class and function of the public API is documented, with its parameters and results.
- clang-tidy's cognitive complexity threshold is 15 (it was the default, 25).
- The README describes the project: its architecture, tests, clean code, memory safety, zero
  warnings, quality tools, CI, security and supply chain, documentation and roadmap.
- `docs/README_development.md` shows the real folders, the libraries' graph and where the class
  diagrams are, instead of a planned layout. The old class diagram is no longer maintained.
- codespell 2.4.3 (it was 2.3.0, which still ran on Python 3.8).
- `scripts/dev.py` needs Python 3.11 or later (it was 3.8), and is formatted by ruff. Conan 1 stays
  in a Python up to 3.11: it doesn't run on 3.12.
- The CI's checkouts don't keep the token in `.git/config` (`persist-credentials: false`), and
  Dependabot only proposes versions published at least 7 days before.
- The README shows the quality and security tools per language (DevSecOps), after the ones for the
  whole repository: what runs in the CI and what the editor shows. `docs/analysis/quality-tools.md`
  has the inventory per language, with its gaps and what is planned.
- The README's memory safety section is a table by risk (leaks, dangling references, out of bounds,
  uninitialized memory, use after move, undefined behavior, data races, malformed input): how the
  code prevents it, what detects it, and what is planned.

### Removed

- DeepSource (`.deepsource.toml`), after comparing it with SonarQube Cloud and Codacy on a
  pull request with deliberate defects: SonarQube Cloud stays, and Codacy was discarded too. The
  comparison is in `docs/analysis/quality-tools.md`.
- Option `CPPCHECK_ENABLED`: it had never run, and measured against clang-tidy, cppcheck 2.10 only
  suggested two `std::transform` loops.

### Fixed

- `.editorconfig`: comments on their own line, as EditorConfig requires (after a value they were
  read as part of it, e.g. in Visual Studio's spelling settings), each language's indentation, no
  invalid `end_of_line` value, and UTF-8 with a byte order mark only for the `.sln` file (the two
  READMEs lose theirs).
- `.vscode/settings.json` is ignored by git, as the other personal files of that folder: each
  developer keeps their own.

## [0.6.0] - 2026-11-13

### Added

- Linux build with gcc 12 or later: `Linux GCC Debug` and `Linux GCC Release` presets. The tests, the
  coverage (gcovr) and the sanitizers also run on Linux.
- `scripts/dev.py` for the usual tasks on Windows and Linux: build, tests, sanitizers, coverage and,
  on Windows, MSBuild. It runs `conan install` when the package is missing, without letting Conan
  rewrite `CMakeUserPresets.json`.
- GitHub Actions workflow: tests and coverage, AddressSanitizer and the Visual Studio project on
  Windows; tests, sanitizers and coverage on Linux; and pre-commit. Dependabot keeps its actions up
  to date.
- CMake build, test and workflow presets, including `Windows x64 Debug ASan`,
  `Linux GCC Debug Sanitizers` (AddressSanitizer and UndefinedBehaviorSanitizer) and a `Coverage`
  preset per system.
- Option `UBSAN_ENABLED` (gcc and clang). A UBSan error makes the test fail.
- The console app run end to end as CTest tests (`tests/AppScenarios`).

### Changed

- The `Windows x64 Release` preset builds in `build/` instead of `out/build/`.
- The libraries declare the libraries they use, which gcc's linker needs.
- Compiler warnings: gcc no longer uses `-Weffc++`, `-Wswitch-default`, `-Wmultiple-inheritance`,
  `-Wsuggest-final-*` or `-fno-rtti`, and MSVC adds C4061. A `switch` over an enum lists every
  value, without `default`.

### Fixed

- The tests stopped with a false `container-overflow` error under AddressSanitizer on Windows.

## [0.5.0] - 2026-10-29

### Added

- Console menu to order a beverage with ingredients, list the orders on screen, print them to
  `orders.txt` and cancel all orders.
- Builders for latte, decaf and green tea. The director builds cocoa and enforces the ingredient
  rules of each beverage (see the rules table in `AGENTS.md`); a refused ingredient rejects the order.
- `ListOrdersUC` and `CancelOrdersUC` use cases.
- One output port per use case and `TextPresenter`, which writes to any `std::ostream`.
- `coverage` target (OpenCppCoverage, `COVERAGE_ENABLED`): 99.9% of lines covered by 107 tests.
- Static analysis: clang-tidy with about 490 checks as errors, also on the project headers;
  optional cppcheck (`CPPCHECK_ENABLED`) and Doxygen (`BUILD_DOC`).
- pre-commit hooks: clang-format, gersemi, cmake-lint and file hygiene checks.
- `AGENTS.md`: architecture, conventions, build, testing and workflow.

### Changed

- C++17 to C++20.
- The code lives in one namespace per layer (`coffee_shop::domain`, `coffee_shop::application`, ...).
- Ownership with `std::unique_ptr` (decorators, factories, builders, repository), and dependency
  injection with `main()` as the composition root instead of singletons.
- GoogleTest 1.14.0 from Conan; tests split into `UnitTests` and `IntegrationTests`, with shared test
  doubles in `tests/Common`.
- clang-tidy and clang-format from LLVM 23; CMake and the Visual Studio project check the version.
- CMake 3.25 or later, with presets, and embedded debug info (`/Z7`) so ccache can cache MSVC builds.
- Includes grouped by layer, and every file includes what it uses (`misc-include-cleaner`).

### Removed

- The singleton factories, the `UseCase` base class, `IRequest`, `IBeverage::BeverageType` and the
  `CancelExistingOrderUC` skeleton.
- Dead and commented-out code.

### Fixed

- New orders were not saved to the repository.
- `BeverageController` always reported success.
- Crashes on unsupported beverages and invalid ingredients.
- The Visual Studio project (`CoffeeShop.vcxproj`) did not compile.
- The black tea test used the espresso builder.
- Building with AddressSanitizer (`ASAN_ENABLED`) and the `resolve_project_paths` CMake function.

## [0.4.0] - 2024-12-26

### Added

- CMake build, with Visual Studio folders.
- pre-commit configuration with gersemi, cmake-lint and the standard hooks.

### Fixed

- Precompiled headers in the GoogleTest project.

## [0.3.0] - 2024-12-06

### Added

- First console menu to add new orders, and `NewOrderReq`.
- Parameterized tests for `TeaBlackBuilder`.
- Precompiled headers.
- StarUML model (`docs/CoffeShop.mdj`, tracked with Git LFS) and `README_development.md`.

### Changed

- Folders follow the Clean Architecture layers: `include/` and `src/` with `Domain`,
  `Application/UseCases` and `InterfaceAdapters` (`Gateways`), and the console app in
  `apps/ConsoleApp`.
- `BeverageBuilderFactory` renamed to `BeverageBuilderSimpleFactory`.
- Smart pointers passed more efficiently as parameters.

## [0.2.0] - 2024-03-24

### Added

- Ingredients as decorators (Decorator pattern) and beverage varieties.
- Beverage builders (Builder pattern) for cocoa, espresso and black tea, with `BeverageBuildDirector`.
- `BeverageFactory`, `IngredientFactory` and `BeverageBuilderFactory` (Simple Factory).
- `UseCase` base class.
- GoogleTest from Conan, with unit, integration and parameterized tests.
- DeepSource configuration.

### Changed

- The Qt project became a plain C++ Visual Studio 2019 project.
- The build methods return `bool`.
- clang-tidy naming conventions.

### Fixed

- clang-tidy, Cppcheck and MSVC warnings, and the memory leak report.

## [0.1.0] - 2023-12-31

### Added

- First version: a Qt Widgets application (qmake) to manage drink orders, with `Model`, `UseCase`,
  `Adapter` and `Data` folders.

[Unreleased]: https://github.com/joset15/CoffeeShop/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/joset15/CoffeeShop/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/joset15/CoffeeShop/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/joset15/CoffeeShop/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/joset15/CoffeeShop/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/joset15/CoffeeShop/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/joset15/CoffeeShop/releases/tag/v0.1.0
