# Editor setup

How to set up Visual Studio 2022 and VS Code so that they apply, while you write, the same tools and
settings as pre-commit and the CI. The editor only gives earlier feedback: the reference is still
`python scripts/dev.py all` and `pre-commit run --all-files` (see `AGENTS.md`), which use the same
configuration files.

| What | Configuration | Visual Studio 2022 | VS Code |
|---|---|---|---|
| Basic format (UTF-8, final newline, spaces) | `.editorconfig` | Built in | EditorConfig extension |
| C++ format | `.clang-format` | clang-format of LLVM 23, as you type and on demand | C/C++ extension, with LLVM 23's clang-format, on save |
| C++ static analysis | `.clang-tidy` | clang-tidy 23, when building (the CMake build runs it) | C/C++ extension, with clang-tidy 23, on open and on save |
| Quality and security | SonarQube Cloud's quality profile | SonarQube for IDE, in connected mode (not tried yet) | SonarQube for IDE, in connected mode |
| Spelling | `.editorconfig` and `exclusion.dic` (Visual Studio) | Built-in spell checker (C++ files) | Code Spell Checker |
| Python lint and format | `ruff.toml` | Not covered: pre-commit | ruff extension, on save |
| CMake | `.gersemirc`, `.cmakelintrc` | CMake support (presets, targets) | CMake Tools; the format, by pre-commit |
| Workflows (YAML) | Their schemas | Not covered: pre-commit | YAML (schemas) and GitHub Actions extensions |
| Tests | CTest | Test Explorer | CMake Tools' test explorer |
| Doxygen comments | `cmake/doxygen.cmake` | `///` comment stubs | Doxygen Documentation Generator |

Both editors need the setup in `AGENTS.md` first: LLVM 23's clang-format and clang-tidy in
`LLVM_TOOLS_DIR`, Conan, and a configured preset (e.g. `Windows x64 Debug`), whose build folder has
the `compile_commands.json` that clang-tidy and SonarQube for IDE read.

Open the folder in **one editor at a time**: both configure the same preset in the same build folder
(`build/Windows x64 Debug`), and with both open, VS Code's extensions stopped responding.

Tried on Visual Studio 2022 17.14, and on VS Code 1.145 with C/C++ 1.35.6, CMake Tools 1.14.33,
SonarQube for IDE 6.6.0, Ruff 2026.102.0, YAML 2.0.0 and EditorConfig 0.18.2.

## Visual Studio 2022

Open the repository's folder (**File > Open > Folder**): Visual Studio reads `CMakePresets.json`.
Choose the `Windows x64 Debug` configure preset. The solution (`CoffeeShop.sln`) is only for
comparing the MSBuild build (see "Visual Studio project" in `AGENTS.md`).

- **EditorConfig:** built in; it applies `.editorconfig` when you edit and save.
- **clang-format:** **Tools > Options > Text Editor > C/C++ > Code Style > Formatting**: "Enable
  ClangFormat support", and "Use custom clang-format.exe" with
  `D:\LLVM\23.1.4\bin\clang-format.exe` (the folder of `LLVM_TOOLS_DIR`). Visual Studio's own
  clang-format is older, and formats some code differently from the pre-commit hook. It formats as
  you type, and **Ctrl+K, Ctrl+D** formats the whole file.
- **Format on save:** **Tools > Options > Text Editor > Code Cleanup**, "Run Code Cleanup profile on
  Save", with a profile that has the step that formats the document (**Analyze > Code Cleanup >
  Configure Code Cleanup**). No extension is needed. If you prefer the **Format on Save** extension
  (`WinstonFeng.VSFormatOnSave2022`), turn on only its FormatDocument option (Visual Studio's own
  format, so the custom clang-format applies). Leave off ForceUtf8WithBom (`.editorconfig` asks for
  UTF-8 without a BOM), RemoveTrailingSpaces (the `tests/AppScenarios/*.expected.txt` files keep
  their trailing spaces on purpose), TabToSpace (`CoffeeShop.sln` uses tabs) and UnifyLineBreak (git
  decides the line endings).
- **clang-tidy:** building (**Ctrl+Shift+B**) runs clang-tidy 23 on each file that is compiled, as
  the CI does, and its findings appear in the Error List as errors. Visual Studio's own background
  analysis isn't enabled (`enableClangTidyCodeAnalysis` isn't set in the presets): it would use the LLVM that
  Visual Studio bundles, which reports different findings, and its documentation has no setting to
  point a CMake project at another clang-tidy.
- **MSVC Code Analysis:** it runs when building the Visual Studio project (`CoffeeShop.vcxproj`) in Debug (see
  "Visual Studio project" in `AGENTS.md`).
- **Spelling:** **Edit > Advanced > Toggle Spell Checker** (Visual Studio 2022 17.5 or later). Its
  settings are in `.editorconfig`: the strings, names and comments of the C++ files, in American
  English, reported as errors in the Error List. A valid word that it doesn't know goes in
  `exclusion.dic`, one per line. It works differently from codespell: it reports words that aren't
  in its dictionary, where codespell reports known misspellings.
- **SonarQube for IDE** (not tried yet in Visual Studio): install it from **Extensions > Manage
  Extensions**, and bind the folder in connected mode to SonarQube Cloud, as in VS Code below. The
  binding is shared in `.sonarlint/CoffeeShop.json`, named after the folder. Each developer needs
  their own token, which stays in the IDE.
- **Tests:** **Test > Test Explorer** lists the CTest tests of the preset.
- **Doxygen comments:** **Tools > Options > Text Editor > C/C++ > Code Style > General**,
  "Generated documentation comments style": "Doxygen (///)". Typing `///` above a function writes
  the `@brief`, `@param` and `@return` stubs.

**Visual Studio 2026** hasn't been tried. It should work the same way; check that the custom
clang-format setting still points to LLVM 23.

## VS Code

Open the repository's folder. VS Code proposes the extensions in `.vscode/extensions.json`:

| Extension | What for |
|---|---|
| C/C++ (`ms-vscode.cpptools`) | IntelliSense, clang-format and clang-tidy |
| CMake Tools (`ms-vscode.cmake-tools`) | The presets, the build, the tests, and the compile commands for IntelliSense |
| SonarQube for IDE (`sonarsource.sonarlint-vscode`) | SonarQube Cloud's rules, live |
| Code Spell Checker (`streetsidesoftware.code-spell-checker`) | Spelling of every file, also names split at capital letters |
| EditorConfig (`editorconfig.editorconfig`) | `.editorconfig`: VS Code doesn't read it by itself |
| Ruff (`charliermarsh.ruff`) | Lint and format of `scripts/dev.py`, with `ruff.toml` |
| YAML (`redhat.vscode-yaml`) | The workflows checked against their schema, as `check-jsonschema` does |
| GitHub Actions (`github.vscode-github-actions`) | The workflows' expressions, inputs and runs |
| Doxygen Documentation Generator (`cschlosser.doxdocgen`) | `///` comment stubs |

Then these settings, in your user settings or in `.vscode/settings.json` (which isn't committed:
each developer keeps their own):

```jsonc
{
  // CMake Tools: the project's presets, and IntelliSense from the configured preset.
  "cmake.useCMakePresets": "always",
  "C_Cpp.default.configurationProvider": "ms-vscode.cmake-tools",

  // C++: LLVM 23's clang-format on save, and clang-tidy 23 on open and on save. The C/C++
  // extension expands ${env:...}. On Linux, where pipx puts the tools on PATH, leave both paths out.
  "C_Cpp.formatting": "clangFormat",
  "C_Cpp.clang_format_path": "${env:LLVM_TOOLS_DIR}/clang-format.exe",
  "C_Cpp.codeAnalysis.clangTidy.enabled": true,
  "C_Cpp.codeAnalysis.clangTidy.path": "${env:LLVM_TOOLS_DIR}/clang-tidy.exe",
  "[cpp]": {
    "editor.defaultFormatter": "ms-vscode.cpptools",
    "editor.formatOnSave": true
  },

  // Python: ruff formats and sorts the imports on save.
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": { "source.organizeImports": "explicit" }
  }
}
```

- **clang-tidy** reads `.clang-tidy`, and runs on a file when it is opened or saved; its findings
  appear in the Problems panel. It is slower than IntelliSense: about 10 seconds per file.
- **SonarQube for IDE**, in connected mode: it uses SonarQube Cloud's quality profile, and doesn't
  report the issues already accepted there. In its view (the SonarQube icon), panel **Connected
  Mode**:
  1. the icon "Connect to SonarQube Cloud" in the panel's title: organization `joset15`; "Generate
     Token" opens SonarQube Cloud in the browser. Each developer needs their own token, which stays
     in the IDE;
  2. on that connection, the icon "Add Project Binding": the project `joset15_CoffeeShop`. The
     repository already shares it in `.sonarlint/CoffeeShop.json` (organization, project and region,
     no token), so the extension may propose the binding by itself;
  3. for C++, the compile commands: command palette, "SonarQube: Configure the compilation database
     for C and C++ analysis", and choose `build/Windows x64 Debug/compile_commands.json`.

  Steps 1 and 2 are icons in the panel, not commands of the command palette. The icon "Share" on the bound
  folder writes `.sonarlint/CoffeeShop.json` again; check that it has no token before committing it.
- **Spelling:** Code Spell Checker has its own dictionaries, separate from Visual Studio's
  `exclusion.dic` and codespell's `.codespell-ignore-words.txt`. A valid word that it reports can be
  added to your settings ("Add Word to User Settings").
- **CMake:** CMake Tools builds and runs the tests with the presets. gersemi and cmake-lint have no
  extension: pre-commit runs them.
- **zizmor** has an extension too (`zizmor.zizmor-vscode`), experimental, which needs the zizmor
  command installed apart. It isn't recommended: the pre-commit hook already runs it.
