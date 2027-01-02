# Analysis: quality and security tools

Every static analysis or quality tool that was tried on the project, with how it would be
integrated, what it costs, what it found compared with clang-tidy, and the decision. A tool that is
discarded stays here, so it isn't tried again without a reason.

The reference depends on the code:

- **C++:** clang-tidy (LLVM 23, about 490 checks, see "Code style" in `AGENTS.md`), which runs on
  every build and breaks it on any finding. A new tool stays only if it finds something relevant
  that clang-tidy doesn't.
- **Everything else** (Python in `scripts/`, the GitHub Actions workflows, and later the JavaScript
  and HTML of the Qt and Sciter frontends): clang-tidy doesn't analyze it, so a tool stays if it
  finds something relevant there.

## Inventory per language

What covers each language today, what is missing, and what is planned. The README shows the same per
language, with the editor's tools; `docs/editor-setup.md` explains how to set up the editors.

| Language | In use | Gaps | Planned |
|---|---|---|---|
| The whole repository | EditorConfig and pre-commit's hygiene hooks, codespell, secret scanning with push protection, Dependabot alerts, OpenSSF Scorecard | Conan's dependencies get no vulnerability alerts (see [the SBOM analysis](sbom.md)); Markdown has no lint | An SBOM with each release (Conan 2); markdownlint, if it finds something relevant (roadmap) |
| C++ | clang-format, clang-tidy, the compilers' warnings, MSVC Code Analysis, SonarQube Cloud, CodeQL, unit, integration, architecture and end-to-end tests, ASan and UBSan, coverage (Codecov), Doxygen and Coverxygen | No fuzzing; no ThreadSanitizer (no threads yet); no standard library hardening with gcc or in Release builds (only MSVC Debug's checked iterators); the compilers' warnings aren't errors in the CI | Fuzzing (`v0.9.0`); the standard library's hardening and a Safe C++ measurement (`v0.9.0`, #64); ThreadSanitizer, `concurrency-*` checks, Google Benchmark and Tracy (`v0.10.0`); warnings as errors (roadmap) |
| CMake | gersemi, cmake-lint, the `Architecture.LayerLinks` test | Nothing in the editor besides the presets: pre-commit formats and lints | |
| Python (`scripts/dev.py`) | ruff (with its security rules), CodeQL, SonarQube Cloud | **No tests:** the CI runs `dev.py` on every pull request | Tests with pytest (roadmap) |
| Workflows (GitHub Actions) | check-jsonschema, zizmor, CodeQL, SonarQube Cloud, OpenSSF Scorecard, actions pinned by SHA, Dependabot with a cooldown | pip tools installed without hashes (Scorecard's Pinned-Dependencies) | `--require-hashes` (roadmap) |
| QML (Qt, `v0.11.0`) | | | qmlformat, qmllint, Qt Quick Test |
| JavaScript, HTML and CSS (Sciter, `v0.12.0`) | | | Prettier, ESLint, Stylelint; CodeQL and SonarQube Cloud already cover JavaScript; review Semgrep |

## Every tool tried

| Tool | Kind | Status | Decision |
|---|---|---|---|
| clang-tidy 23 | Static analysis, at build time | In use | The reference |
| Compiler warnings | MSVC `/W4`, gcc `-Wall -Wextra` and more | In use | See `cmake/cpp_warnings.cmake` |
| AddressSanitizer, UndefinedBehaviorSanitizer | Dynamic analysis, in the tests | In use | ASan on Windows, ASan and UBSan on Linux |
| cppcheck 2.10 | Static analysis | **Discarded** (2026-11) | Nothing relevant that clang-tidy misses |
| DeepSource | External service, on every pull request | **Discarded** (2026-12) | Nothing in the project's code; in the comparison it showed nothing on GitHub's pull requests, and doubled SonarQube Cloud in C++; see "Comparison of the services" |
| CodeQL | Security, GitHub code scanning (default setup, Extended) | **In use** (2026-11) | Nothing in C++ or Python; two real findings in the workflows; it will also cover JavaScript |
| SonarQube Cloud | External service, automatic analysis | **In use** (2026-12, after the comparison) | Nothing in C++ or Python; four findings in the workflows that CodeQL missed; no false positives; see "Comparison of the services" |
| Codacy | External service, on every pull request | **Discarded** (2026-12) | The most findings in the probe, but 17 false positives on the real code; see "Comparison of the services" |
| Semgrep (Community) | Pattern-based rules | **Discarded for now** (2026-11) | No C++ rules in the Community edition; review it with the first frontend that has JavaScript |
| OpenSSF Scorecard | Repository security practices, a workflow | **In use** (2026-11) | Pinned dependencies and a security policy fixed; see its section |
| MSVC Code Analysis, native rules | Static analysis, in the Visual Studio project | **In use** (it already ran, silently) | Nothing found; a finding fails the MSBuild job |
| MSVC C++ Core Check | Static analysis (C++ Core Guidelines) | **Discarded** (2026-11) | Noise from GoogleTest's macros, `noexcept` suggestions and GSL rules; no real bug |
| Lizard 1.26.1 | Complexity metrics | **Discarded** (2026-11) | Low complexity; clang-tidy's cognitive complexity is enforced instead (threshold 15) |
| Dependency graph and Dependabot alerts | Known vulnerabilities in the dependencies GitHub can read | **In use** (2026-11) | Today it only sees the actions; more useful with JavaScript dependencies |
| Codecov | Coverage service, with badges | In use (2026-11) | Both systems' reports, one flag each; see "Scripts and CI" in `AGENTS.md` |
| codespell 2.4.3 | Spelling, a pre-commit hook | **In use** (2026-11) | One misspelling, inside a name; it only finds those when names are split into words; see its section |
| Doxygen 1.18 | Documentation of the public API, a CI job | **In use** (2026-12) | 60 warnings when they were enabled, all fixed; now they break the build; see its section |
| Coverxygen 1.8.2 | Documentation coverage, a CI job | **In use** (2026-12) | 13 items that Doxygen didn't report, all fixed; below 100% it breaks the build; see its section |
| ruff 0.17.7 | Python lint, with security rules, and format; a pre-commit hook | **In use** (2026-12) | One real finding in `dev.py`; 8 of the probe's 9 Python defects, as Codacy, with two rules ignored for its false positives; see "pre-commit hooks for Python and the workflows" |
| zizmor 1.33.1 | Security of the workflows, a pre-commit hook | **In use** (2026-12) | 7 real findings that no other tool reported (persisted credentials, Dependabot without a cooldown), all fixed; see the same section |
| actionlint 1.7.12 | Workflow lint, a pre-commit hook | **Discarded** (2026-12) | Nothing in the real workflows; in the probe, only the injection that five other tools find |
| gitleaks 8.30.1 | Secrets, a pre-commit hook | **Discarded** (2026-12) | Nothing in the code or its history, nor the probe's passwords; GitHub's push protection already blocks known tokens |

## cppcheck 2.10

**Discarded.** The `CPPCHECK_ENABLED` option, which had never run, was removed.

- **Integration:** CMake runs it on every file with `CMAKE_CXX_CPPCHECK`, or by hand with the
  compile commands of a build. It has to be installed on every machine and in the CI (Debian 12 has
  2.10 in `apt`).
- **How it was measured:** on Debian 12, over the 45 files of the `Linux GCC Debug` build
  (`--project=compile_commands.json --std=c++20`).

  | Mode | Findings |
  |---|---|
  | As `CPPCHECK_ENABLED` ran it: no options, errors only | No real ones. Without `--library=googletest` it reports a false `syntaxError` in each of the 17 test files, because it doesn't expand GoogleTest's macros |
  | `--enable=warning,style,performance,portability --library=googletest` | 2 `useStlAlgorithm`: use `std::transform` instead of the loop in `OrderRepository::describeOrders()` and in its test double |

- **Decision:** the only finding is a style suggestion that isn't clearer with C++20's
  `std::ranges::transform`. With C++23 (`std::ranges::to`) it is, so it is noted in
  `docs/ROADMAP.md`. Keeping the tool would mean installing it and keeping its options on three
  systems, for nothing that clang-tidy misses.
- **Reconsider it** with a newer cppcheck, or if clang-tidy is ever dropped.

## DeepSource

**Discarded** (2026-12), after the comparison with SonarQube Cloud and Codacy (see "Comparison of
the services"): it showed nothing on GitHub's pull requests, didn't analyze workflows, and doubled
SonarQube Cloud in C++. `.deepsource.toml` was removed. This section is what was measured before.

- **Integration:** a GitHub app with access to the repository, and `.deepsource.toml` (the C++
  analyzer only). It analyzes every pull request and the default branch, and shows the result as a
  status (`DeepSource: C & C++`) on the pull request. It is not a required check.
- **Configuration:** `exclude_patterns` skips the same legacy files as pre-commit's global
  `exclude` (the old Qt project and the old Visual Studio test project). Its default branch, in
  its own settings, must be `develop`: with `main` it had no baseline for the pull requests, and
  warned that the comparison might not be accurate.
- **How it was measured:** the open issues on the repository, before the exclusions.

  | Finding | File | Status |
  |---|---|---|
  | `<stdio.h>` instead of `<cstdio>` | `tests/pch.h` (legacy Visual Studio test project) | Fixed |
  | `MainWindow` can be a pointer to const | `ui_mainwindow.h` (generated by Qt's uic 5.12) | Excluded |

  Both were minor, and in files outside the build. **In the project's code (`include/`, `src/`,
  `apps/` and `tests/`) it found nothing.**
- **Cost:** none in the CI (it runs on DeepSource's side), and almost no maintenance. One more
  check on every pull request.
- **How it was removed:** `.deepsource.toml` deleted; the repository deactivated in DeepSource's
  dashboard; and the repository removed from the app's access (GitHub > Settings > Applications > Installed GitHub
  Apps > DeepSource > Configure), which is what stops the analysis of every pull request; and update
  the tables here, in `AGENTS.md` and in the README.

## Semgrep (Community Edition) 1.185.0

**Discarded for now:** it has no rules for C++ in its free edition. **Review it when the first
frontend with JavaScript arrives** (QML's JavaScript with Qt, or Sciter's HTML and JavaScript), where
its community rules are many.

- **Integration:** a local tool (`pipx install semgrep`) or a CI job; no account needed for
  `semgrep scan`. The registry rulesets are downloaded at each run.
- **How it was measured:** on Debian 12, `semgrep scan --metrics=off --config <ruleset>` over
  `include/`, `src/`, `apps/` and `tests/`.

  | Ruleset | Rules that ran | Files | Findings |
  |---|---|---|---|
  | `p/c` | 2 C rules, only on `include/pch.h` | 1 | 0 |
  | `p/cpp` | Doesn't exist (HTTP 404 from the registry) | | |
  | `p/default` (1074 rules) | 47 "multilang" (generic patterns, e.g. secrets) and 5 C rules on `pch.h` | 89 | 0 |
  | `p/security-audit` (225 rules) | 2 "multilang" and 9 C rules on `pch.h` | 89 | 0 |

  No rule for C++ ran on the `.cpp` and `.hpp` files: its C/C++ support, "generally available" in
  its documentation, refers to the Pro rules, which need an account. Its default `.semgrepignore`
  also skips `tests/` (61 files).
- **Not tried:** the extra free registry rules that `semgrep login` offers, with an account.

## CodeQL (GitHub code scanning)

**In use**, with GitHub's default setup and the **Extended** query suite.

- **Integration:** enabled in the repository's settings (Settings > Code security > CodeQL
  analysis > Default); no file in the repository. It analyzes `develop` and every pull request, and
  shows its alerts in the Security tab and on the pull request. It detects the languages by itself:
  C/C++, Python and GitHub Actions today, JavaScript when a frontend adds it.
- **C/C++ without a build:** the default setup uses `build-mode: none`, which doesn't analyze
  generated code and can be less precise than a build. A build would need an advanced setup (a
  workflow of its own); not worth it while it finds nothing in C++.
- **How it was measured:** CodeQL 2.27.4 on `develop`, with both query suites.

  | Language | Default | Extended |
  |---|---|---|
  | C/C++ | 58 rules, 0 alerts | 95 rules, 0 alerts |
  | Python (`scripts/dev.py`) | 43 rules, 0 alerts | 50 rules, 0 alerts |
  | GitHub Actions | 17 rules, 0 alerts | 23 rules, **2 alerts** |

  The two alerts were `actions/unpinned-tag` (medium): `codecov/codecov-action@v7`, a third-party
  action used by a mutable tag in a job that has the `CODECOV_TOKEN` secret. Fixed by pinning it by
  commit SHA, with the version in a comment; Dependabot keeps updating it. GitHub's own actions
  (`actions/*`) are published immutable, so it doesn't report them.
- **Cost:** its runs are GitHub Actions jobs that GitHub manages, free for public repositories
  (with a private repository it needs GitHub Code Security, which is paid). No maintenance.
- **Decision:** kept. In C++ it agrees with clang-tidy, but it analyzes what clang-tidy can't: the
  Python script, the workflows (where it found something real), and the future JavaScript.

## Dependency graph and Dependabot alerts

**In use**, enabled in the repository's settings (Settings > Code security): no file in the
repository. Dependabot alerts were already on; the dependency graph was enabled on 2026-11-20.

- **What it sees** (no open alerts when enabled):

  | Dependency | From |
  |---|---|
  | `actions/checkout`, `actions/cache`, `actions/setup-python`, `actions/upload-artifact`, `codecov/codecov-action` | The workflows. Codecov's version is read from the comment next to its SHA |
  | `Microsoft.googletest...` 1.8.1.4 (NuGet) | `tests/packages.config`, of the legacy Visual Studio test project, outside the build |

- **What it doesn't see:** GoogleTest 1.14.0 from Conan, which the build uses (GitHub doesn't read
  `conanfile.txt`), and the tools that the CI installs with `pip` inside the workflows (no
  dependency file). So an alert about GoogleTest 1.8.1 would be about a legacy file; it goes away
  when the Qt frontend replaces the legacy files (`v0.11.0`). Submitting the Conan dependencies to
  the dependency graph wouldn't add alerts either: C/C++ and Conan aren't among the ecosystems that
  GitHub's Advisory Database reviews (see `docs/analysis/sbom.md`).
- **Decision:** kept, as it costs nothing. Today it adds little next to Dependabot's monthly updates
  of the actions; it will matter with the frontends' JavaScript dependencies (`package.json`). The
  automatic security updates (a pull request per alert) are left off until then.

## SonarQube Cloud

**In use:** the only external analysis service, after the comparison with DeepSource and Codacy
(see "Comparison of the services").

- **Integration:** the organization `joset15` on sonarcloud.io, with the free plan for open source,
  and the project `joset15_CoffeeShop` with **automatic analysis**: no file, secret or CI job in the
  repository. It analyzes `develop` and every pull request, which it decorates. Its results are
  public (https://sonarcloud.io/project/overview?id=joset15_CoffeeShop) and can be read through its
  API. Automatic analysis doesn't take coverage (Codecov has it) and can't be combined with a
  CI-based analysis.
- **How it was measured:** the first analysis of `develop`, 4051 lines (C++ 3529, C 89 for the
  `.h` files, YAML 218, Python 211, XML 4).

  | Code | Findings |
  |---|---|
  | C++, C and Python | None: no bugs, code smells, vulnerabilities or security hotspots, and 0% duplication |
  | GitHub Actions workflows | 6 "major" vulnerabilities (security rating C) |

  | Rule | Where | Finding | What was done |
  |---|---|---|---|
  | `githubactions:S7637` (2) | `ci.yml`, the two uses of `codecov/codecov-action@v7` | Use the full commit SHA | The same as CodeQL's two alerts; fixed by pinning the SHA |
  | `githubactions:S8544` (2) | `setup-linux/action.yml` and the pre-commit job in `ci.yml` | `pip install` without exact versions (`cmake>=3.30,<4`, `ninja`, `pre-commit`) | Exact versions: `cmake==3.31.10`, `ninja==1.13.2`, `pre-commit==4.7.0` |
  | `githubactions:S8541` (2) | The same two lines | Without `--only-binary :all:`, pip may run a package's setup scripts | `--only-binary :all:` for every tool, **except Conan 1**: it is only published as source (1.61.0 and 1.66.0, the last 1.x, have no wheel), so pip builds it, and also two of its dependencies (`patch-ng`, `pluginbase`). Accepted in SonarQube Cloud until the migration to Conan 2, which publishes wheels. As it was a new line, the pull request's quality gate ("Sonar way") failed until it was accepted |

  The Windows setup wasn't reported: its `pip install`s already use exact versions.
- **Compared with the other tools:** in C++ it agrees with clang-tidy. In the workflows it found
  four things that CodeQL didn't (how the tools are installed with pip), next to the two they both
  found.
- **Cost:** none in the CI (it runs on SonarQube Cloud's side), and one more check on every pull
  request. It also covers JavaScript and HTML, for the frontends.

## OpenSSF Scorecard

**In use**, with `.github/workflows/scorecard.yml`. It scores the repository's security practices,
not the code.

- **Integration:** `ossf/scorecard-action` on every push to `develop`, on pull requests (an
  experimental trigger: it analyzes but doesn't publish) and every Monday. The results go to the
  Security tab (as CodeQL's) and to an artifact; from `develop` they are also published, for its
  public API and badge (https://scorecard.dev/viewer/?uri=github.com/joset15/CoffeeShop).
  Publishing has rules: no workflow-level write permissions, an Ubuntu runner and only a few
  allowed actions. The workflow has `contents: read` at its level, not `read-all`, as SonarQube
  Cloud asked (`githubactions:S8234`).
- **How it was measured:** its first analysis, on pull request #44.

  | Check | Before | After | What was done |
  |---|---|---|---|
  | Pinned-Dependencies | 5/10 | 8/10 | Every action pinned by commit SHA, with its version in a comment (Dependabot updates them). What is left: `pip install` without hashes, accepted: the versions are exact and come from wheels only |
  | Security-Policy | 0/10 | Fixed | `SECURITY.md`, with GitHub's private vulnerability reporting (enabled in the repository's settings) |
  | SAST | 0/10 | | It looks at merged pull requests: it grows with CodeQL on the next ones |
  | Fuzzing | 0/10 | | Planned for `v0.9.0` |
  | Binary-Artifacts, Dangerous-Workflow, Dependency-Update-Tool, License, Packaging, Token-Permissions, Vulnerabilities | No findings | | |

- **Published score:** **7/10** after the first run on `develop` (2026-11-20). Some checks only show
  up there:

  | Check | Score | Why, and what could be done |
  |---|---|---|
  | Maintained, Security-Policy, Token-Permissions, Dangerous-Workflow, Dependency-Update-Tool, Binary-Artifacts, Vulnerabilities, License, CI-Tests | 10 | |
  | Pinned-Dependencies | 8 | `pip install` without hashes, accepted (see above) |
  | Branch-Protection | 3 | `develop` and `main` aren't fully protected. A ruleset could require a pull request and the CI jobs, and block force pushes: it also protects the owner from mistakes. An idea in the roadmap |
  | SAST | 2 | Not every merged pull request was analyzed yet; it grows with CodeQL |
  | Code-Review | 0 | No pull request has an approval: the only developer can't approve their own. Accepted |
  | CII-Best-Practices | 0 | The project isn't registered at https://www.bestpractices.dev (free, a self-assessment with its own badge). An idea in the roadmap |
  | Fuzzing | 0 | Planned for `v0.9.0` |
  | Contributors | 0 | Counts contributors from other organizations. Doesn't apply |
  | Packaging, Signed-Releases | No score | No workflow publishes packages; Signed-Releases says "no releases found" although there are releases (not looked into) |

  Each check below 10 is an open alert in the Security tab; it closes by itself when the check
  reaches 10.
- **2026-12-03, after the documentation job (#32): 7.3/10.** What changed:

  | Check | Score | Why |
  |---|---|---|
  | SAST | 2 → 8 | The pull requests merged since then were analyzed by CodeQL |
  | Pinned-Dependencies | 8 → 7 | One more `pip install` without hashes (CMake and Ninja in the documentation job), accepted as the others. The download of Doxygen doesn't count: its SHA256 is checked |
  | Token-Permissions | 10 | The write permissions of the GitHub Pages job (`pages: write`, `id-token: write`, at job level) don't lower it |

  Installing the pip tools with hashes (`--require-hashes`) would raise Pinned-Dependencies: an
  idea in the roadmap.
- **On pull requests, its check is "neutral"** ("2 configurations not found"). On `develop` it
  uploads three categories of results (`supply-chain/local`, `supply-chain/online-scm` and
  `supply-chain/branch-protection`); on a pull request only the first, because the others need the
  repository's settings and the published results. GitHub then can't compare the other two with
  `develop`. Expected: it doesn't block the pull request.
- **Cost:** a job of about 20 seconds on Linux. The actions it uses are pinned by SHA.

## MSVC Code Analysis (`/analyze`)

The analyzer of Visual Studio's compiler, with two kinds of rules. Measured on 2026-11-20 in build
folders of their own, with clang-tidy and ccache off, leaving out external headers
(`/analyze:external-`, `/external:anglebrackets`).

| Rules | Findings | Decision |
|---|---|---|
| Native (`NativeRecommendedRules`, `C6xxx`: null pointers, buffer overruns, uninitialized memory...) | 0 | **In use**, in the Visual Studio project |
| C++ Core Check (`CppCoreCheckRules`, `C26xxx`) | 397, none a real bug | **Discarded** |

- **The native rules already ran** in the Visual Studio project: its Debug configuration has
  `RunCodeAnalysis`, which compiles with `/analyze` and `NativeRecommendedRules`. MSBuild passes
  `/analyze:quiet`, so nothing showed in the console, but a finding is reported as a warning, and
  `dev.py msbuild` builds with `/warnaserror`: a deliberate null pointer dereference (`C6011`) in
  `src/` made the MSBuild job fail. It analyzes the app's 25 files, without the tests; no extra cost.
  It may find more in the future than today, with more complex or Windows-specific code: it is a
  different engine from clang-tidy's `clang-analyzer-*`.
- **C++ Core Check** found 397 warnings: 367 in the tests, from GoogleTest's macros (globals that
  `TEST` creates, `new` inside them, a hidden `operator=`, `switch`es without `default`); and 30 in
  the project's code: 25 "can be declared `noexcept`" (F.6) and one default constructor; 2 arithmetic
  overflows in `ConsoleMenu.cpp` that are false positives (the number is checked to be at least 1);
  and 2 that ask for `gsl::narrow` (the project doesn't use the GSL). The `noexcept` suggestions are
  noted as an idea in the roadmap.
- **Cost:** a clean build took 25 s without analysis, 51 s with the native rules and 49 s with Core
  Check.
- **Pitfall when measuring it again:** `/analyze` writes its warnings as `file(line) : warning`, with
  a space before the colon. A pattern for `file(line): warning` found none, which looked like a
  clean result; a deliberate defect showed the mistake.

## Lizard 1.26.1

**Discarded:** the code's complexity is low, and clang-tidy already enforces a limit.

- **Integration:** a Python tool (`pip install lizard`); a pre-commit hook or a GitHub Action would
  have to come from third parties.
- **How it was measured:** `lizard -l cpp include src apps tests` on Windows, 209 functions.

  | Metric | Result |
  |---|---|
  | Default thresholds (cyclomatic complexity 15, length, parameters) | None exceeded |
  | Cyclomatic complexity | 178 functions with 1; the highest is 10 (`TeaBuilder::addMilk`) |
  | Longest function | 38 lines (`run`, in `main.cpp`) |
  | Most parameters | 4 |

  The three `addMilk` are the "most complex" because Lizard counts each `case`, and their `switch`es
  list every value of the enum (see "Code style" in `AGENTS.md`). Cognitive complexity counts a
  `switch` once.
- **Instead:** clang-tidy's `readability-function-cognitive-complexity`, which breaks the build,
  went from its default threshold (25) to **15** in `.clang-tidy`. The highest today is 6 (`run`, in
  `main.cpp`). SonarQube Cloud also shows the complexity of each function.

## codespell

**In use**, as a pre-commit hook (so also in the CI's pre-commit job). It checks the spelling of
every text file against a list of common misspellings; it isn't a dictionary of valid words, so it
doesn't report unknown names.

- **Integration:** the hook from `codespell-project/codespell`, with its settings in `.codespellrc`
  and the valid words in `.codespell-ignore-words.txt` (see "Lint / pre-commit" in `AGENTS.md`).
  About 1.5 seconds over the repository.
- **Version:** `v2.4.3` since 2026-12 (#57). Until then it was pinned to `v2.3.0`: from `v2.4` it
  needs Python 3.9 or later, and pre-commit builds the hook's environment with the Python that runs
  it, which was 3.8 on the owner's machine until it moved to 3.12. `v2.4.3` found nothing new.
- **How it was measured** (2026-11-20, with `v2.3.0`), over the 200 text files that pre-commit
  checks:

  | Settings | Findings |
  |---|---|
  | Default (dictionaries `clear` and `rare`) | 2, both false: ids in the StarUML model (`docs/CoffeShop.mdj`) |
  | Names split at `_` and capital letters (`regex`) | 1 real: `STATIC_ANALISYS`, in a comment of `CMakeLists.txt`. And 35 "Te", from "LaTeX" in `Doxyfile.in` <!-- codespell:ignore analisys,te --> |
  | Every dictionary (`code`, `usage`, `informal`, `names`, `en-GB_to_en-US`) | None real: `deque`, `stdio`, `copyable`, `UIs` and `/Od` (MSVC's option), and British spellings (`cancelled`, also in names such as `ordersCancelled`) |

  By default codespell takes a whole name as one word (`_` counts as a letter, and it doesn't split
  `camelCase`), so it didn't find `STATIC_ANALISYS`; it does find `analisys` on its own. A probe file <!-- codespell:ignore analisys -->
  with `STATIC_ANALISYS`, `getDescripton` and `teh` showed that the split finds all three. <!-- codespell:ignore analisys,descripton,teh -->
- **Decisions:**
  - Split the names, so they are checked too, and ignore "TeX", "LaTeX" and "BibTeX" with
    `ignore-regex`. In the word list they wouldn't help: it is compared with the pieces, and
    ignoring "Te" would also hide a real "Te" for "The". <!-- codespell:ignore te -->
  - Skip the StarUML model and the word list itself (it would report the words in it).
  - Keep the default dictionaries: the others found nothing real.
  - The comment with `STATIC_ANALISYS` was removed, not fixed: it was left from an old name of the <!-- codespell:ignore analisys -->
    option.
  - The valid words go in a file, one per line, instead of `ignore-words-list` in `.codespellrc`:
    easier to read and to review. It is empty today, which a file allows and the list doesn't
    (`expected one argument`). It has no comments: codespell takes a `#` line as one more word.
  - Text that quotes a misspelling on purpose, as this section, ignores it on that line with an
    inline comment that names it, e.g. `<!-- codespell:ignore teh -->` in Markdown.

## Doxygen 1.18

**In use**, as the CI's documentation job, which also publishes the site on GitHub Pages (see
"Documentation" in `AGENTS.md`). Besides generating the documentation, it checks that the public
API is documented: its warnings break the build, as clang-tidy's findings do.

- **Integration:** `cmake/doxygen.cmake` with CMake's `doxygen_add_docs()`, the `Docs` presets and
  `python scripts/dev.py docs`. It replaced a full Doxyfile (2896 lines) that had absolute paths of
  one machine, so it only worked there.
- **How it was measured** (2026-12), over `include/`:

  | Settings | Warnings |
  |---|---|
  | The old ones (`EXTRACT_ALL = YES`) | 0: it documents everything, also what has no comment, so it reports nothing |
  | Undocumented members, missing `@param` and `@return`, with Doxygen 1.10 | 73 |
  | The same with Doxygen 1.18 | 60: 23 classes without a comment, 20 missing `@return`, 13 missing `@param`, 4 members |

  The two versions report different warnings, so the same one runs locally and in the CI: the
  build stops with another one.
- **Decisions:**
  - Fix the 60 warnings, instead of hiding them with `EXTRACT_ALL`. The comments say what each
    function does and when it fails (e.g. when a builder refuses an ingredient), as `AGENTS.md`
    asks.
  - Any new warning fails the build (`WARN_AS_ERROR = FAIL_ON_WARNINGS`). A probe without a
    `@return` made it fail, with the file and line.
  - Only the public API (`include/`): no `src/`, tests or private members, and no local paths.
  - UML class diagrams with Graphviz (`UML_LOOK`): about 120 SVG files, 5 MB in all. No include
    graphs per file (they need a `@file` comment in each header) and no call graphs (they need
    `src/`).
- **Cost:** about 15 seconds locally and a minute in the CI, without Conan or clang-tidy.

## Coverxygen 1.8.2

**In use**, in the CI's documentation job, through `python scripts/dev.py docs`. It measures the
documentation coverage of the public API from Doxygen's XML: the README's badge, and the job
summary.

- **Integration:** a Python package, run as `python -m coverxygen` (it has no command, so pipx
  can't install it). `dev.py` runs it after Doxygen and writes `doc-coverage.json` into the site,
  which a shields.io endpoint badge reads from GitHub Pages. No other service is needed: Codecov
  would have mixed it with the code coverage.
- **How it was measured** (2026-12-03), public and protected items of `include/`:

  | | Before | After |
  |---|---|---|
  | Classes | 47/47 | 47/47 |
  | Functions | 129/135 | 135/135 |
  | Namespaces | 0/7 | 7/7 |
  | Structs, variables | 16/16 | 16/16 |
  | **Total** | **93.2%** | **100% (205/205)** |

  It found what Doxygen doesn't report: 5 defaulted constructors of the beverages, the deleted
  one of `NewOrderReq`, and the 7 namespaces. Documenting the namespaces (in
  `docs/doxygen/namespaces.dox`) uncovered one more: Doxygen only checks the members of a
  documented namespace, and the `Ingredient` enum had no comment.
- **Decisions:**
  - Below 100%, `dev.py docs` fails and lists each item with its file and line, as Doxygen's
    warnings do.
  - Not counted:
    - **enums:** Coverxygen 1.8.2 crashes on them (`'str' object has no attribute 'iter'`, its
      [issue #37](https://github.com/psycofdj/coverxygen/issues/37), open since March 2026). The
      older versions are only published as source, against the rule of wheels only. Doxygen checks
      the enums anyway. Count them again (`enum`, `enumvalue`) with a fixed version;
    - **files and macros:** the headers have no `@file` comment, and the macros are the include
      guards, which aren't API;
    - **`std`**, which Doxygen's STL support adds.
  - Pitfalls when running it by hand:
    - The XML paths start in `include/`, because `STRIP_FROM_PATH` removes the local folders, so
      `--src-dir` is `include/`. With the repository's root, `--prefix` matched nothing (0 of 0).
    - `--exclude` matches the whole path, so `std` needs `.*\[STL\]`. `--excludesymbols` doesn't
      apply to namespaces.
- **Cost:** a second or two after Doxygen, and no extra `pip install` in the CI: it goes in the
  same command as CMake and Ninja, so OpenSSF Scorecard's Pinned-Dependencies doesn't drop again.

## Codacy

**Discarded** (2026-12), after the comparison below. It was the one that found the most in the
probe, but also the one with the most noise on the real code.

- **Integration:** a GitHub app with access to the repository, and `.codacy.yml` (the legacy files
  skipped, as pre-commit does), with its default tools. For C++ it runs cppcheck, Flawfinder,
  Opengrep, Trivy and Lizard; clang-tidy only works by uploading its results from the CI, which
  wasn't done: the build already fails on them. For Python it runs Bandit, Opengrep, Pylint and
  Prospector. It also enabled tools that don't apply here (a C# analyzer, and it took the legacy
  `CoffeeShop.pro` for Prolog). Its results can be read through its public API. It reports on
  pull requests with a check and a comment, once its GitHub integrations are enabled in its
  settings.
- **Found:** see the comparison below. On the real code of `develop`: 17 findings, all labeled
  "Security", **none real**:

  | Finding | Tools | Count | Why it isn't a problem |
  |---|---|---|---|
  | `subprocess` "with user controlled data" or "without a static string", in `dev.py` | Opengrep, Bandit | 12 | `dev.py` runs its own commands, built from its own constants: no data comes from outside |
  | `shell=True` in `dev.py` | Bandit, Opengrep | 2 | The call to `vcvars64.bat`, which needs the shell to set up Visual Studio's environment, with the path that `vswhere` returns |
  | XML parsed with `xml.etree` (XXE) | Bandit, Opengrep | 2 | It reads the `cobertura.xml` that the project's own tools write. `defusedxml` would break the rule that `dev.py` uses only the standard library |
  | "Hardcoded tokens" in `ci.yml` | Opengrep | 1 | The line `id-token: write`: the name of a permission |

  It could be tuned rule by rule, but that is maintenance that the other services don't need.

## Comparison of the services (#49)

DeepSource and SonarQube Cloud were on trial until `v0.7.0`; Codacy was added to the comparison.
**Decision (2026-12): keep SonarQube Cloud only**, next to the tools that are already in use
(clang-tidy, CodeQL, OpenSSF Scorecard).

**How it was measured:**

- On the real code: none of them found anything real. SonarQube Cloud and DeepSource reported
  nothing; Codacy reported 17 false positives (see its section).
- As the code is clean, a **probe pull request with deliberate defects** (#55, never merged: closed,
  and its branch deleted) gave something to find: 10 defects in C++, 9 in Python and 5 in a
  workflow, each with an id. The workflow used `pull_request_target`, so it never ran (that
  trigger runs the base branch's workflows). DeepSource had its Python analyzer enabled for the
  test, as the others analyze Python. The tools already in use were measured too.

**C++** (✅ found, ❌ not found):

| Defect | clang-tidy | CodeQL | SonarQube Cloud | Codacy |
|---|---|---|---|---|
| C1 null pointer dereference | ✅ | ❌ | ✅ | ✅ cppcheck |
| C2 uninitialized variable | ✅ | ❌ | ✅ | ✅ cppcheck |
| C3 `strcpy` overflow | ✅ | ✅ | ✅ | ✅ cppcheck, Flawfinder |
| C4 memory leak | ✅ | ❌ | ✅ | ✅ cppcheck |
| C5 use after `std::move` | ✅ | ❌ | ❌ | ❌ |
| C6 division by zero | ✅ | ❌ | ✅ | ✅ cppcheck |
| C7 reference to a local variable | ✅ | ✅ | ✅ | ✅ cppcheck |
| C8 `sprintf` into a fixed buffer | ✅ (generic rules) | ❌ | ✅ | ✅ Flawfinder |
| C9 hard-coded password | ❌ | ❌ | ❌ | ❌ |
| C10 duplicated code | ❌ | ❌ | not reported | ✅ (as a metric: 2 clones) |
| **Total** | **8/10** | **2/10** | **8/10** | **9/10** |

**Python:**

| Defect | CodeQL | SonarQube Cloud | Codacy |
|---|---|---|---|
| P1 hard-coded password | ❌ | ❌ | ✅ Bandit, Prospector |
| P2 command injection (`shell=True`) | ❌ | ❌ | ✅ Bandit, Opengrep |
| P3 `eval` | ❌ | ❌ | ✅ Bandit, Opengrep, Pylint |
| P4 `pickle.loads` | ❌ | ❌ | ✅ Bandit, Opengrep |
| P5 MD5 for a password | ❌ | ✅ | ✅ Opengrep |
| P6 bare `except:` | ❌ | ❌ | ✅ Bandit, Pylint |
| P7 mutable default argument | ❌ | ❌ | ✅ Pylint |
| P8 path traversal | ❌ | ❌ | ❌ |
| P9 unused variable, `== None` | ❌ | ❌ | ✅ (the unused variable) |
| **Total** | **0/9** | **1/9** | **8/9** |

CodeQL and SonarQube Cloud only report a Python injection when they see data coming from outside
(a request, a form): in standalone functions they report almost nothing, by design.

**Workflows:**

| Defect | CodeQL | OpenSSF Scorecard | SonarQube Cloud | Codacy |
|---|---|---|---|---|
| W1 `permissions: write-all` | ❌ | ✅ | ✅ | ❌ |
| W2 action pinned by tag, not SHA | ❌ | ✅ | ❌ | ❌ |
| W3 `pull_request_target` checking out the pull request | ✅ | ✅ | ✅ | ✅ |
| W4 script injection of the pull request's title | ✅ | ✅ | ✅ | ✅ |
| W5 `curl ... \| bash` | ❌ | ✅ | ✅ | ❌ |
| **Total** | **2/5** | **5/5** | **4/5** | **2/5** |

**DeepSource** reported 7 issues in C++ and 12 in Python (major and minor), but only shows them in
its own web, where they can't be copied: GitHub only gets a status. So which defects it found is
unknown, and it doesn't analyze workflows.

**The services side by side:**

| | SonarQube Cloud | DeepSource | Codacy |
|---|---|---|---|
| C++ | As clang-tidy (8/10) | 7 issues | 9/10, but clang-tidy already breaks the build on 8 |
| Python | Weak (1/9) | 12 issues | The best (8/9) |
| Workflows | Good (4/5) | Not analyzed | 2/5 |
| False positives on the real code | None | None | 17 |
| On the pull request | A summary comment and its quality gate | A status only | A comment and a check |
| Setup | None (automatic analysis) | `.deepsource.toml` | `.codacy.yml`, plus tuning |
| Future JavaScript (frontends) | Strong | An analyzer | Groups ESLint and others |

**Decision:**

- **SonarQube Cloud stays:** no false positives, no settings in the repository, a quality gate and
  a badge, as good as clang-tidy in C++ and good in workflows, and strong in JavaScript for the
  frontends. Its weak point is Python, which here is only `scripts/dev.py`.
- **DeepSource is removed:** it shows nothing on GitHub's pull requests, doesn't analyze workflows,
  and doubles SonarQube Cloud in C++.
- **Codacy is removed:** too much noise with its defaults; tuning it would be upkeep that the other
  services don't need.
- In workflows, the tools already in use cover every defect of the probe: OpenSSF Scorecard (5/5)
  and CodeQL.
- In C++, no service adds much to clang-tidy, which breaks the build. Neither catches a hard-coded
  password (C9); only Codacy reported the duplicated code (C10).
- **Reconsider** Codacy (tuned) or DeepSource if the project's Python grows, e.g. with a Python
  frontend or more scripts.
- The gaps that were left, Python and the secrets, were measured next with pre-commit hooks (see
  the next section).

## pre-commit hooks for Python and the workflows (#57)

The comparison above left gaps that a pre-commit hook could close before each commit, without one
more service: Python, where SonarQube Cloud found 1 of the 9 defects; the workflows, checked before
they reach the CI; and the secrets, as no tool found the hard-coded passwords (C9, P1). Four
candidates were measured (2026-12) with a temporary pre-commit configuration, on the real code and
on the defects of the probe pull request (#55), restored as untracked files and deleted afterwards.

| Hook | Real code | The probe's defects | Decision |
|---|---|---|---|
| ruff 0.17.7, its default rules | 1, real | 3/9 in Python (P6, P7, P9) | |
| ruff, plus the `S` and `B` rules | 4 more, false | **8/9** in Python (all but P8) | **In use**, with two rules ignored |
| zizmor 1.33.1 | 15: 7 real, fixed | 3/5 in the workflows (W2, W3, W4) | **In use** |
| actionlint 1.7.12 | 0 | 1/5 in the workflows (W4) | **Discarded** |
| gitleaks 8.30.1 | 0, also in the 237 commits of the history | 0/2 passwords (C9, P1) | **Discarded** |

### ruff 0.17.7

**In use**, as two pre-commit hooks (`ruff-check` and `ruff-format`), so also in the CI's
pre-commit job. It lints and formats the project's Python, today only `scripts/dev.py`.

- **Integration:** `astral-sh/ruff-pre-commit`, a wheel, under a second. Its settings are in
  `ruff.toml`, at the root: Python 3.11 (`target-version`), 100 columns as the CMake files (its
  default is 88), and its default rules plus `S` (flake8-bandit, security) and `B`
  (flake8-bugbear, likely bugs).
- **How it was measured:**

  | Rules | `scripts/dev.py` | The probe (9 Python defects) |
  |---|---|---|
  | Default | 1, real: `import xml.etree.ElementTree as ElementTree` instead of `from xml.etree import ElementTree` (`PLR0402`). Fixed | 3/9: the bare `except:` (P6), the mutable default argument (P7) and the unused variable (P9) |
  | Plus `S` and `B` | 4 more, all false, the same as Codacy's: the `shell=True` that calls `vcvars64.bat` (`S602`), two `subprocess` calls (`S603`), and the XML parsing of `cobertura.xml` (`S314`) | **8/9**, as Codacy: also the password (P1), `shell=True` (P2), `eval` (P3), `pickle` (P4) and MD5 (P5). Only the path traversal (P8) escapes |

  `ruff format` reformatted `dev.py` mechanically: at 100 columns it splits the long argument
  lists, one per line.
- **Decisions:**
  - The `S` and `B` rules: with them it finds what Codacy found, before the commit. Their false
    positives are ignored with a reason, rather than dropping the rules:
    - `S603` and `S314` in `ruff.toml`: every `subprocess` call reports `S603`, and `dev.py` only
      runs its own commands, built from its constants; the only XML it reads is the
      `cobertura.xml` that the project's coverage tools write (`defusedxml` would break the rule
      that `dev.py` uses only the standard library).
    - `S602` only on its line, with `# noqa: S602` and the reason in a comment: a `.bat` file only
      runs through the shell. A new `shell=True` is still reported. ruff reports it on the line
      of `subprocess.run(`, not on the one with `shell=True`, so the `noqa` goes there.
  - `dev.py`'s minimum Python goes from 3.8 to **3.11**, the CI's (3.11 in the setup actions, 3.12
    in the documentation and pre-commit jobs), now that the owner's machine has 3.12; ruff checks
    it through `target-version`.
  - The line length (`E501`) isn't checked: the formatter keeps the code at 100 columns, and two
    strings are longer.
- **Compared with the services:** in Python it found as much as Codacy (8/9) without its noise,
  once the two rules are ignored, and closes the gap that SonarQube Cloud leaves (1/9).

### zizmor 1.33.1

**In use**, as a pre-commit hook. It audits the security of the GitHub Actions workflows, the
composite actions and Dependabot's settings.

- **Integration:** `zizmorcore/zizmor-pre-commit`, a wheel, 1 or 2 seconds. It runs offline:
  without a GitHub token, the audits that query GitHub (e.g. actions with known vulnerabilities)
  don't run; Dependabot covers those. Its settings are in `.github/zizmor.yml`.
- **How it was measured:** 15 findings in the real code (and 4 more that it filters out by
  default, as "suppressed"):

  | Finding | Count | Real? | What was done |
  |---|---|---|---|
  | `artipacked`: `actions/checkout` without `persist-credentials: false`, in `ci.yml` | 6 | Yes, a low risk: the token stays in `.git/config` during the job, where any later step can read it | `persist-credentials: false` in the six: no job pushes. `scorecard.yml` already had it |
  | `dependabot-cooldown`: Dependabot proposes a version the day it is published | 1 | Yes | `cooldown` of 7 days: a malicious version that is withdrawn soon never reaches the CI |
  | `github-env`: writes to `GITHUB_ENV` in the two setup actions | 4 | No: the values are constant paths (`$RUNNER_TEMP/...`), not data from the pull request | Ignored on each line, `# zizmor: ignore[github-env]`, with the reason in a comment. In a composite action, a finding can only be ignored inline |
  | `self-repository`: use GitHub's new syntax for local actions (`$/...` instead of `./...`) | 4 | No: a suggestion, not a risk | Disabled in `.github/zizmor.yml`: its documentation doesn't confirm the syntax for local composite actions such as `.github/actions/setup-*`. Review it before using it |

  In the probe's workflow: 3/5, the action pinned by tag (W2), `pull_request_target` checking out
  the pull request (W3) and the injection of the title (W4), plus the persisted credentials of its
  checkout. It missed `permissions: write-all` (W1) and `curl ... | bash` (W5), which OpenSSF
  Scorecard and SonarQube Cloud find.
- **Decision:** kept. It is the only tool that found something real in the workflows as they were:
  CodeQL, OpenSSF Scorecard and SonarQube Cloud had reported neither the persisted credentials nor
  the missing cooldown. And it checks before the commit, where the others answer after the push.

### actionlint 1.7.12

**Discarded** (2026-12).

- **Integration:** the hook from `rhysd/actionlint`, written in Go: the first time, pre-commit
  downloads Go and builds it (a few minutes). It checks the workflows' syntax, expressions and
  types, and the `run:` scripts with shellcheck if it is on `PATH`; its hook doesn't bring
  shellcheck, so it ran without it.
- **How it was measured:** nothing in the real workflows. In the probe, 1/5: the injection of the
  pull request's title (W4).
- **Why it was discarded:** it found nothing real, and the only defect of the probe that it found,
  W4, is also found by CodeQL, SonarQube Cloud, Codacy, OpenSSF Scorecard and zizmor. The structure
  of the workflows is already checked against their schemas (`check-jsonschema`).
- **Reconsider it** if the workflows grow, e.g. with the releases' continuous delivery (`v0.8.0`),
  and with shellcheck for their scripts.

### gitleaks 8.30.1

**Discarded** (2026-12).

- **Integration:** the hook from `gitleaks/gitleaks`, written in Go as actionlint. The hook only
  scans the staged changes (`--staged`), so it only makes sense installed as a git hook; with
  `pre-commit run --all-files`, as the project runs it by hand and in the CI, it has nothing to
  scan.
- **How it was measured:** by hand, `gitleaks git` over the whole history (237 commits) and
  `gitleaks dir` over the working tree: no leaks. In the probe, 0/2: neither the C++ password (C9)
  nor the Python one (P1). It looks for known token formats and high-entropy strings, not for
  generic passwords; ruff's `S105` finds P1.
- **Why it was discarded:** it found nothing, and GitHub's secret scanning, with push protection,
  already blocks the tokens of known formats before they reach the repository. Its hook would also
  break the rule of running pre-commit by hand.
- **Reconsider it** if the hooks are ever installed as git hooks (e.g. for the commit messages, an
  idea in the roadmap).
