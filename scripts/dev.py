"""Usual tasks of the CoffeeShop project: build, tests, AddressSanitizer, coverage, documentation
and MSBuild.

Run it from any folder and any terminal. On Windows it sets up the x64 Visual Studio environment
by itself (no "x64 Native Tools" prompt needed); on Linux it uses gcc. It runs `conan install`
when the GoogleTest package for the configuration is missing. The same commands run locally and in
the CI.

    python scripts/dev.py help
"""

import argparse
import contextlib
import json
import os
import platform
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
USER_PRESETS = ROOT / "CMakeUserPresets.json"
CONFIGS = ("Debug", "Release")


class DevError(Exception):
    """A step failed; the message says which one and how to fix it."""


# ------------------------------------------------------------------------------------------------
# Environment


def is_windows():
    """Tells whether this is Windows (MSVC); otherwise it is Linux (gcc)."""
    return platform.system() == "Windows"


def windows_only(task):
    """Stops a task that only exists on Windows."""
    if not is_windows():
        raise DevError(f"'{task}' only runs on Windows.")


def preset_name(config, asan=False):
    """Returns the CMake preset for a configuration (see CMakePresets.json).

    With `asan`, the sanitizers preset: AddressSanitizer on Windows, and also
    UndefinedBehaviorSanitizer on Linux (MSVC has none).
    """
    system = platform.system()
    if system == "Windows":
        return "Windows x64 Debug ASan" if asan else f"Windows x64 {config}"
    if system == "Linux":
        return "Linux GCC Debug Sanitizers" if asan else f"Linux GCC {config}"
    raise DevError(f"{system} is not supported: only Windows and Linux.")


def visual_studio_environment():
    """Returns the environment of the x64 Visual Studio developer prompt (vcvars64.bat)."""
    if os.environ.get("VSCMD_ARG_TGT_ARCH") == "x64":
        return dict(os.environ)  # Already an x64 developer environment.

    program_files = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    vswhere = Path(program_files) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if not vswhere.exists():
        raise DevError(f"Visual Studio not found ({vswhere} is missing).")
    installation = subprocess.run(
        [
            str(vswhere),
            "-latest",
            "-products",
            "*",
            "-requires",
            "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-property",
            "installationPath",
        ],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    vcvars = Path(installation) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
    if not installation or not vcvars.exists():
        raise DevError("No Visual Studio with the C++ x64 tools was found.")

    # A .bat file only runs through the shell; the command is built from vswhere's own path.
    result = subprocess.run(  # noqa: S602
        f'"{vcvars}" >nul && set',
        shell=True,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise DevError(f"{vcvars} failed.")
    return dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)


def user_llvm_tools_dir():
    """Returns LLVM_TOOLS_DIR from the user's environment variables in the registry.

    A terminal opened before the variable was set doesn't have it yet.
    """
    try:
        import winreg  # Windows only.

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            return winreg.QueryValueEx(key, "LLVM_TOOLS_DIR")[0]
    except (ImportError, OSError):
        return None


def build_environment():
    """Returns the environment to run CMake, CTest and MSBuild in."""
    if not is_windows():
        return dict(os.environ)
    env = visual_studio_environment()
    if "LLVM_TOOLS_DIR" not in env:
        llvm_tools_dir = user_llvm_tools_dir()
        if llvm_tools_dir:
            env["LLVM_TOOLS_DIR"] = llvm_tools_dir
    return env


def run(command, env, cwd=ROOT):
    """Runs a command, showing it first, and fails if it fails."""
    print(f"\n>>> {subprocess.list2cmdline(command)}", flush=True)
    executable = shutil.which(command[0], path=env.get("PATH", env.get("Path")))
    if executable is None:
        raise DevError(f"'{command[0]}' not found on PATH.")
    if subprocess.run([executable, *command[1:]], env=env, cwd=cwd, check=False).returncode != 0:
        raise DevError(f"'{subprocess.list2cmdline(command)}' failed.")


def conan_generators_dir(config):
    """Returns where Conan writes the CMake files of a configuration.

    With Visual Studio there is one folder for every configuration; with gcc, one per configuration.
    """
    return BUILD_DIR / "generators" if is_windows() else BUILD_DIR / config / "generators"


@contextlib.contextmanager
def user_presets_kept():
    """Keeps CMakeUserPresets.json as it was while Conan runs.

    Conan 1 adds its own presets to that file, with paths of the system it runs on. In a folder
    shared by Windows and WSL, those paths would break the other system's build.
    """
    saved = USER_PRESETS.read_bytes() if USER_PRESETS.exists() else None
    try:
        yield
    finally:
        if saved is None:
            if USER_PRESETS.exists():
                USER_PRESETS.unlink()
        else:
            USER_PRESETS.write_bytes(saved)


def conan_install(config, env):
    """Installs GoogleTest with Conan for a configuration, if it isn't installed yet."""
    if any(conan_generators_dir(config).glob(f"GTest-{config.lower()}-*-data.cmake")):
        return
    if shutil.which("conan", path=env.get("PATH", env.get("Path"))) is None:
        raise DevError(
            "Conan not found. Install Conan 1.x in a Python up to 3.11 (Conan 1 doesn't run on 3.12):"
            ' python -m pip install "conan==1.61.0".'
        )
    command = ["conan", "install", ".", "-s", f"build_type={config}", "--build=missing"]
    if not is_windows():
        # gcc's standard library has two ABIs. The one named "C++11" is gcc's default since gcc 5,
        # for every -std (also C++20); Conan 1 detects the old one, and GoogleTest wouldn't link.
        command += ["-s", "compiler.libcxx=libstdc++11"]
    with user_presets_kept():
        run(command, env)


# ------------------------------------------------------------------------------------------------
# Commands


def command_build(args, env):
    """Configures and builds (with clang-tidy)."""
    conan_install(args.config, env)
    preset = preset_name(args.config)
    run(["cmake", "--preset", preset, *(["--fresh"] if args.fresh else [])], env)
    run(["cmake", "--build", "--preset", preset], env)


def command_test(args, env):
    """Configures, builds and runs the tests (CMake workflow preset)."""
    conan_install(args.config, env)
    fresh = ["--fresh"] if args.fresh else []
    run(["cmake", "--workflow", "--preset", preset_name(args.config), *fresh], env)


def command_asan(args, env):
    """Builds and runs the tests with the sanitizers (Debug, without clang-tidy).

    AddressSanitizer on Windows; AddressSanitizer and UndefinedBehaviorSanitizer on Linux.
    """
    conan_install("Debug", env)
    fresh = ["--fresh"] if args.fresh else []
    run(["cmake", "--workflow", "--preset", preset_name("Debug", asan=True), *fresh], env)


def command_coverage(args, env):
    """Measures the tests' line coverage (Debug) and prints a summary.

    The "<system> Coverage" workflow preset builds the coverage target: OpenCppCoverage on the
    Debug build on Windows, a build with --coverage and gcovr on Linux.
    """
    conan_install("Debug", env)
    if is_windows():
        preset, build_dir = "Windows x64 Coverage", "Windows x64 Debug"  # It shares Debug's folder.
    else:
        preset = build_dir = "Linux GCC Coverage"
    fresh = ["--fresh"] if args.fresh else []
    run(["cmake", "--workflow", "--preset", preset, *fresh], env)
    print_coverage_summary(BUILD_DIR / build_dir / "coverage")


def print_coverage_summary(coverage_dir):
    """Prints the total line coverage, and adds it to the GitHub Actions job summary."""
    report = ElementTree.parse(coverage_dir / "cobertura.xml").getroot()
    covered = int(report.get("lines-covered"))
    valid = int(report.get("lines-valid"))
    percent = 100.0 * covered / valid if valid else 100.0
    system = "Windows" if is_windows() else "Linux"
    print(f"\nCoverage ({system}): {percent:.1f}% of lines ({covered} of {valid}).")
    print(f"Report: {coverage_dir / 'html' / 'index.html'}")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as file:
            file.write(f"### Coverage ({system})\n\n| Lines | Covered | Total |\n|---|---|---|\n")
            file.write(f"| **{percent:.1f}%** | {covered} | {valid} |\n")


def command_docs(args, env):
    """Generates the API documentation with Doxygen (the "<system> Docs" workflow preset), and
    measures its coverage with Coverxygen.

    Without the tests, so it needs neither Conan nor clang-tidy. Doxygen's warnings are printed.
    """
    check_coverxygen()
    preset = "Windows x64 Docs" if is_windows() else "Linux GCC Docs"
    fresh = ["--fresh"] if args.fresh else []
    run(["cmake", "--workflow", "--preset", preset, *fresh], env)
    docs_dir = BUILD_DIR / preset / "docs"
    write_libraries_graph(BUILD_DIR / preset, docs_dir, env)
    print_doc_coverage_summary(docs_dir, env)
    print(f"Documentation: {docs_dir / 'html' / 'index.html'}")


def write_libraries_graph(build_dir, docs_dir, env):
    """Draws the project's libraries and their links (`cmake --graphviz`, with the options of
    cmake/CMakeGraphVizOptions.cmake) as html/libraries.svg, published with the documentation.
    Without Graphviz (`dot`), it only writes the .dot file."""
    dot_file = docs_dir / "libraries.dot"
    run(["cmake", f"--graphviz={dot_file}", str(build_dir)], env)
    if shutil.which("dot", path=env.get("PATH", env.get("Path"))) is None:
        print("Graphviz (dot) not found: no libraries.svg.")
        return
    run(["dot", "-Tsvg", str(dot_file), "-o", str(docs_dir / "html" / "libraries.svg")], env)


# The same version locally and in the CI (.github/workflows/ci.yml).
COVERXYGEN_VERSION = "1.8.2"
# What the documentation coverage counts: the public and protected API in include/. Without
# enums: Coverxygen 1.8.2 crashes on them (its issue #37); Doxygen checks them anyway. Without files
# and macros: the headers have no @file comment, and the include guards aren't API.
DOC_COVERAGE_KINDS = "class,struct,union,function,variable,typedef,namespace"


def check_coverxygen():
    """Stops if Coverxygen isn't installed, with the project's version, in the Python that runs
    this script: it has no command of its own, so it runs as `python -m coverxygen`."""
    try:
        version = metadata.version("coverxygen")
    except metadata.PackageNotFoundError:
        version = None
    if version != COVERXYGEN_VERSION:
        found = f"version {version} is installed" if version else "it isn't installed"
        raise DevError(
            f"Coverxygen {COVERXYGEN_VERSION} is needed in {sys.executable}, but {found}. "
            "Install it with:\n"
            f'  "{sys.executable}" -m pip install --only-binary :all: '
            f'"coverxygen=={COVERXYGEN_VERSION}"\n'
            "On Linux, where the system's Python may refuse pip, run dev.py from a virtual "
            "environment that has it."
        )


def print_doc_coverage_summary(docs_dir, env):
    """Measures the documentation coverage from Doxygen's XML, prints it, adds it to the GitHub
    Actions job summary, and writes html/doc-coverage.json for the README badge (shields.io).

    Fails if anything in the public API is undocumented.
    """
    report = run_coverxygen(docs_dir, "json-summary", env)
    documented = report["total"]["documented_symbol_count"]
    total = report["total"]["symbol_count"]
    percent = 100.0 * documented / total if total else 100.0
    print(f"\nDocumentation coverage: {percent:.1f}% of the public API ({documented} of {total}).")
    for kind, counts in sorted(report["kinds"].items()):
        print(f"  {kind:<10} {counts['documented_symbol_count']:>4} of {counts['symbol_count']}")

    # The badge: a shields.io "endpoint" JSON, published with the site.
    color = (
        "brightgreen"
        if percent >= 100
        else "green"
        if percent >= 90
        else "yellow"
        if percent >= 75
        else "red"
    )
    message = f"{percent:.1f}".rstrip("0").rstrip(".") + "%"
    badge = {"schemaVersion": 1, "label": "doc coverage", "message": message, "color": color}
    (docs_dir / "html" / "doc-coverage.json").write_text(json.dumps(badge) + "\n", encoding="utf-8")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as file:
            file.write(
                "### Documentation coverage\n\n| Public API | Documented | Total |\n"
                f"|---|---|---|\n| **{percent:.1f}%** | {documented} | {total} |\n"
            )

    # As Doxygen's warnings: nothing undocumented gets in. Coverxygen also sees what Doxygen doesn't
    # report, e.g. a defaulted constructor or a namespace without a comment.
    if documented < total:
        details = run_coverxygen(docs_dir, "json-v3", env)
        missing = [
            f"  {Path(file).relative_to(ROOT).as_posix()}:{item['line']}: {item['symbol']}"
            for file, items in sorted(details["files"].items())
            for item in items
            if not item["documented"]
        ]
        raise DevError(
            f"{total - documented} item(s) of the public API have no documentation:\n"
            + "\n".join(missing)
        )


def run_coverxygen(docs_dir, output_format, env):
    """Runs Coverxygen on Doxygen's XML with the project's settings, and returns its JSON report."""
    include_dir = ROOT / "include"
    output = docs_dir / f"doc-coverage-{output_format}.json"
    # The XML paths start in include/ (Doxygen's STRIP_FROM_PATH), so it is the source folder.
    # "std" comes from Doxygen's STL support; its file is "[STL]".
    run(
        [
            sys.executable,
            "-m",
            "coverxygen",
            "--xml-dir",
            str(docs_dir / "xml"),
            "--src-dir",
            str(include_dir),
            "--prefix",
            str(include_dir),
            "--exclude",
            r".*\[STL\]",
            "--scope",
            "public,protected",
            "--kind",
            DOC_COVERAGE_KINDS,
            "--format",
            output_format,
            "--output",
            str(output),
        ],
        env,
    )
    return json.loads(output.read_text(encoding="utf-8"))


def command_msbuild(args, env):
    """Rebuilds the Visual Studio project CoffeeShop.vcxproj (warnings are errors)."""
    windows_only("msbuild")
    configs = CONFIGS if args.config is None else (args.config,)
    for config in configs:
        run(
            [
                "msbuild",
                "CoffeeShop.vcxproj",
                "/t:Rebuild",
                f"/p:Configuration={config}",
                "/p:Platform=x64",
                "/m",
                "/nologo",
                "/v:minimal",
                "/warnaserror",
            ],
            env,
        )


def command_all(args, env):
    """What the CI checks: tests, sanitizers, coverage and, on Windows, MSBuild (Debug and Release)."""
    args.config = "Debug"
    command_test(args, env)
    command_asan(args, env)
    command_coverage(args, env)
    if is_windows():
        args.config = None
        command_msbuild(args, env)


COMMANDS = {
    "build": command_build,
    "test": command_test,
    "asan": command_asan,
    "coverage": command_coverage,
    "docs": command_docs,
    "msbuild": command_msbuild,
    "all": command_all,
}


# ------------------------------------------------------------------------------------------------
# Command line


class HelpOnErrorParser(argparse.ArgumentParser):
    """Shows the full help, with every command, when the command line is wrong."""

    main_parser = None  # Set on the parsers of the commands.

    def error(self, message):
        main = self.main_parser or self
        main.print_help(sys.stderr)
        if main is not self:
            sys.stderr.write(f"\n{self.format_usage()}")
        self.exit(2, f"\nerror: {message}\n")


def make_parser():
    """Builds the command line parser: one subcommand per task, plus `help`."""
    parser = HelpOnErrorParser(
        prog="python scripts/dev.py",
        description="Usual tasks of the CoffeeShop project. On Windows, every command sets up the\n"
        "x64 Visual Studio environment; on Linux, it uses gcc. Every command runs `conan install`\n"
        "first if GoogleTest is missing. `msbuild` only exists on Windows.",
        epilog="Examples:\n"
        "  python scripts/dev.py test                     build and run the tests (Debug)\n"
        "  python scripts/dev.py build --config Release   build Release\n"
        "  python scripts/dev.py all                      everything the CI checks on this system\n\n"
        "python scripts/dev.py <command> -h shows the options of a command.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(
        dest="command", metavar="<command>", parser_class=HelpOnErrorParser
    )
    commands.add_parser("help", help="show this help").main_parser = parser

    def add(name, help_text, config=True, config_default="Debug"):
        command = commands.add_parser(name, help=help_text, description=help_text)
        command.main_parser = parser
        if config:
            command.add_argument(
                "--config",
                choices=CONFIGS,
                default=config_default,
                help=f"build configuration (default: {config_default or 'both'})",
            )
        if name != "msbuild":
            command.add_argument(
                "--fresh", action="store_true", help="configure from scratch (cmake --fresh)"
            )

    add("build", "configure and build, with clang-tidy")
    add("test", "configure, build and run the tests (CMake workflow preset)")
    add(
        "asan",
        "build and run the tests with AddressSanitizer (Debug), and on Linux also with\n"
        "UndefinedBehaviorSanitizer",
        config=False,
    )
    add(
        "coverage",
        "measure the tests' line coverage (Debug; OpenCppCoverage on Windows, gcovr\non Linux)",
        config=False,
    )
    add(
        "docs",
        "generate the API documentation with Doxygen (build/<system> Docs/docs/html), and\n"
        "measure its coverage with Coverxygen",
        config=False,
    )
    add(
        "msbuild",
        "rebuild CoffeeShop.vcxproj with MSBuild, warnings as errors (Windows only)",
        config_default=None,
    )
    add(
        "all",
        "as the CI: tests, sanitizers and coverage, and on Windows MSBuild Debug and\nRelease",
        config=False,
    )
    return parser


def main():
    """Runs the command given on the command line."""
    parser = make_parser()
    args = parser.parse_args()
    if args.command in (None, "help"):
        parser.print_help()
        return 0

    try:
        COMMANDS[args.command](args, build_environment())
    except DevError as error:
        print(
            f"\nerror: {error}\nRun 'python scripts/dev.py help' to see the commands.",
            file=sys.stderr,
        )
        return 1
    print(f"\n'{args.command}' finished successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
