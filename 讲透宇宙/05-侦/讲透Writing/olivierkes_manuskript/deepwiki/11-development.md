<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 11 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .travis.yml
- makefile
- manuskript/tests/__init__.py
- manuskript/tests/conftest.py
- manuskript/tests/models/conftest.py
- manuskript/tests/models/test_outlineItem.py
- manuskript/tests/models/test_references.py
- manuskript/tests/test_functions.py
- manuskript/tests/ui/__init__.py
- manuskript/tests/ui/test_welcome.py
- package/build_for_windows.sh
- package/create_rpm.sh
- package/create_rpm/manuskript.spec
- package/prepare_linux.sh
- package/prepare_osx.sh

</details>



This page is the parent entry point for developer-oriented documentation. It covers the overall development workflow, the toolchain required to work with the codebase, and the CI/CD pipeline. For detailed documentation of individual subsystems, see:

- [Building and Packaging](#11.1) — `makefile` targets, `.ui` compilation, localization compilation, and platform packaging scripts.
- [Testing](#11.2) — pytest configuration, fixture hierarchy, and test coverage.

---

## Development Environment Overview

Manuskript is a Python 3 / PyQt5 application. Working on it from source requires the following core dependencies:

| Dependency | Purpose |
|---|---|
| Python 3 | Runtime language |
| PyQt5 | Qt5 bindings for UI and models |
| `pyuic5` | Compiles `.ui` XML files to Python modules |
| `pyrcc5` | Compiles `.qrc` resource files to Python modules |
| `lrelease` | Compiles `.ts` translation sources to binary `.qm` files |
| `lxml` | XML parsing used in persistence and exporters |
| `pytest` | Test runner |

Optional dependencies for spell-checking backends (`pyenchant`, `pyspellchecker`, `symspellpy`, `language_tool_python`) and export features (`pandoc`, `markdown`) are not required to run the application from source but are needed for full functionality.

Sources: [package/prepare_linux.sh:1-12](), [package/prepare_osx.sh:1-28]()

---

## Repository Layout

The key directories and files relevant to development are:

```
manuskript/           # Main application package
  tests/              # pytest test suite
    __init__.py       # QApplication bootstrap for tests
    conftest.py       # Shared fixtures (MW, MWNoProject, MWEmptyProject, MWSampleProject)
    models/           # Model-specific tests and fixtures
    ui/               # UI-specific tests
makefile              # Build automation
package/              # Packaging scripts for all platforms
  prepare_linux.sh
  prepare_osx.sh
  build_for_windows.sh
  create_rpm.sh
  create_rpm/
    manuskript.spec
  create_deb/
.travis.yml           # CI pipeline definition
i18n/                 # Translation source (.ts) and binary (.qm) files
manuskript/ui/        # Qt Designer .ui files (compiled to .py by pyuic5)
```

Sources: [makefile:1-54](), [manuskript/tests/__init__.py:1-40](), [manuskript/tests/conftest.py:1-72]()

---

## Build System

All common development tasks are driven by the `makefile`.

**Key makefile targets:**

| Target | Command(s) | Purpose |
|---|---|---|
| `ui` | `pyuic5 *.ui` / `pyrcc5 *.qrc` | Compile all Qt Designer UI files and resource files to Python |
| `run` | `bin/manuskript` | Build UI files then launch the application |
| `debug` | `gdb --args python3 bin/manuskript` | Launch under GDB |
| `i18n` | `lrelease *.ts` | Compile all translation files to `.qm` |
| `translation` | `pylupdate5 i18n/manuskript.pro` | Extract new translatable strings into `.ts` files |
| `linguist` | `linguist` / `lrelease` | Open Qt Linguist for a specific language |
| `pyinstaller` | `pyinstaller manuskript.spec` | Build a standalone distributable |
| `snappkg` | `snapcraft snap` | Build a Snap package |
| `lineprof` | `kernprof` | Run with line profiler |
| `profile` | `python3 -m cProfile` | Run with cProfile |

The UI compilation rules use pattern matching: all `.ui` files under `manuskript/ui/` (including subdirectories) are compiled to sibling `.py` files, and `.qrc` files are compiled to `_rc.py` files.

Sources: [makefile:1-54]()

**UI and resource compilation pipeline:**

```mermaid
flowchart LR
    ui_files["manuskript/ui/**/*.ui"]
    qrc_files["manuskript/ui/**/*.qrc"]
    pyuic5["pyuic5"]
    pyrcc5["pyrcc5"]
    py_ui["manuskript/ui/**/*.py"]
    py_rc["manuskript/ui/**/*_rc.py"]

    ui_files --> pyuic5 --> py_ui
    qrc_files --> pyrcc5 --> py_rc
    py_ui --> app["bin/manuskript"]
    py_rc --> app
```

Sources: [makefile:45-53]()

---

## Continuous Integration

The project uses Travis CI, configured in `.travis.yml`. It runs on both Linux and macOS.

**CI pipeline stages:**

```mermaid
flowchart TD
    trigger["Git push / tag"]
    install_osx["package/prepare_osx.sh\n(brew: enchant, qt, hunspell)\n(pip3: pyinstaller, PyQt5, lxml, pyenchant, pytest, pillow, dmgbuild)"]
    install_linux["package/prepare_linux.sh\n(apt: qt5-default, libxml2-dev, libxslt1-dev, mesa)\n(pip3: pyqt5==5.9, lxml, pytest)"]
    test_osx["python3 -B -m pytest -vs"]
    test_linux["xvfb-run pytest -vs"]
    build_osx["package/build_osx.sh\n(PyInstaller → dist/manuskript-BRANCH-osx.zip)"]
    deploy_release["GitHub Releases\n(on tagged commits, osx only)"]
    deploy_ftp["FTP upload\n(on develop branch, osx only)"]

    trigger --> install_osx & install_linux
    install_osx --> test_osx --> build_osx
    install_linux --> test_linux
    build_osx --> deploy_release & deploy_ftp
```

The Linux CI runs tests inside a virtual framebuffer (`xvfb-run`) because Qt requires a display. The macOS CI builds a distributable artifact and deploys it on tagged commits or pushes to `develop`.

Sources: [.travis.yml:1-35](), [package/prepare_osx.sh:1-28](), [package/prepare_linux.sh:1-12]()

---

## Platform Packaging

### macOS

Preparation installs Homebrew dependencies (`enchant`, `qt`, `hunspell`) and pip packages including `pyinstaller`, `dmgbuild`, and `pillow`. PyInstaller is then invoked via the `pyinstaller` makefile target using `manuskript.spec`. A workaround for PyEnchant is applied by creating `/usr/local/share/aspell`.

Sources: [package/prepare_osx.sh:1-28]()

### Linux

Preparation installs Qt5 development headers, Mesa GL, and pip packages. No PyInstaller step is run in CI for Linux; test-only validation is performed.

Sources: [package/prepare_linux.sh:1-12]()

### Windows

`package/build_for_windows.sh` uses Wine to cross-compile a Windows build. It:

1. Downloads and installs Python 3.8.10 (win32 or win64) under a Wine prefix.
2. Downloads and installs Pandoc.
3. Uses `pip_install` via Wine to install `pyinstaller`, `lxml`, `PyQt5`, and optional spell-checking dependencies.
4. Clones the repository and runs `pyinstaller manuskript.spec` inside Wine.
5. Strips unnecessary DLLs (`Qt5Bluetooth.dll`, `ucrtbase.dll`, `api-ms-win-*`).
6. Runs `manuskript.exe` under Wine as a smoke test.
7. Packages the result as a `.zip` named `manuskript-VERSION-ARCH.zip`.

Sources: [package/build_for_windows.sh:1-123]()

### RPM (Fedora / openSUSE)

`package/create_rpm.sh` creates an RPM package. It reads the version from `manuskript/version.py`, uses `rsync` to copy source files (excluding `.git`, `dist`, etc.), fills in a spec template at `package/create_rpm/manuskript.spec`, and calls `rpmbuild`. The spec declares runtime dependencies on `python3`, `python3-qt5`, `python3-lxml`, `zlib`, `python3-markdown`, and `pandoc`, with platform-specific SVG and enchant variants for openSUSE vs Fedora.

Sources: [package/create_rpm.sh:1-96](), [package/create_rpm/manuskript.spec:1-62]()

**Platform packaging overview:**

```mermaid
flowchart TD
    source["Source Repository"]
    spec["manuskript.spec\n(PyInstaller spec)"]
    osx["package/prepare_osx.sh\n+ package/build_osx.sh\n→ manuskript-VERSION-osx.zip"]
    linux["package/prepare_linux.sh\n(tests only, no artifact)"]
    win["package/build_for_windows.sh\n(Wine cross-compile)\n→ manuskript-VERSION-ARCH.zip"]
    rpm["package/create_rpm.sh\n→ manuskript-VERSION.noarch.rpm"]
    deb["package/create_deb/\n→ .deb package"]

    source --> spec
    source --> osx
    source --> linux
    source --> win
    source --> rpm
    source --> deb
```

Sources: [package/build_for_windows.sh:1-123](), [package/create_rpm.sh:1-96](), [.travis.yml:1-35]()

---

## Test Suite

Tests live under `manuskript/tests/` and are run with `pytest`. See [Testing](#11.2) for a full breakdown of fixtures and test coverage.

### Initialization

`manuskript/tests/__init__.py` bootstraps the test environment. It must create a `QApplication` before any Qt objects are instantiated. The file uses a two-step approach: first creates and discards a bare `QApplication([])`, then calls `main.prepare(arguments, tests=True)` to produce the shared application and `MainWindow` instance used by all tests.

A known workaround is applied at [manuskript/tests/__init__.py:30-31](): `F.AUC` is overridden to `Qt.AutoConnection` to suppress a `TypeError: connection is not unique` that occurs when projects are closed and reopened during a test session.

Sources: [manuskript/tests/__init__.py:1-40]()

### Fixture Hierarchy

Fixtures are defined in `manuskript/tests/conftest.py` and `manuskript/tests/models/conftest.py`.

```mermaid
flowchart TD
    MW["MW fixture\n(conftest.py)\nReturns the shared MainWindow via F.mainWindow()"]
    MWNoProject["MWNoProject fixture\nCalls MW.closeProject()\nAsserts currentProject == None"]
    MWEmptyProject["MWEmptyProject fixture\nCloses project, creates temp .msk file\nCalls MW.welcome.createFile()"]
    MWSampleProject["MWSampleProject fixture\nCopies sample-projects/*.msk to tempfile\nCalls MW.loadProject()"]
    outlineModelBasic["outlineModelBasic fixture\n(models/conftest.py)\nRequires MWEmptyProject\nAdds Folder > Text and root Text to mdlOutline"]

    MW --> MWNoProject
    MW --> MWEmptyProject
    MW --> MWSampleProject
    MWEmptyProject --> outlineModelBasic
```

| Fixture | File | State |
|---|---|---|
| `MW` | `conftest.py` | Shared `MainWindow`, whatever state it's in |
| `MWNoProject` | `conftest.py` | `MainWindow` with no open project |
| `MWEmptyProject` | `conftest.py` | `MainWindow` with a fresh empty `.msk` project |
| `MWSampleProject` | `conftest.py` | `MainWindow` with a copy of the built-in Acts sample project |
| `outlineModelBasic` | `models/conftest.py` | `MWEmptyProject` + 3 outline items pre-inserted |

Sources: [manuskript/tests/conftest.py:1-72](), [manuskript/tests/models/conftest.py:1-23]()

### Running Tests

```bash
# Standard run
pytest -vs

# Linux (requires virtual display)
xvfb-run -s '-screen 0 640x480x24 +extension GLX' pytest -vs

# macOS
python3 -B -m pytest -vs
```

The `-B` flag (suppress `.pyc` writes) is used on macOS to avoid permission issues in CI.

Sources: [.travis.yml:11-12]()

---

