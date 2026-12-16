<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 10 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [docs/source/build.rst](docs/source/build.rst)
- [pyproject.toml](pyproject.toml)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [tox.ini](tox.ini)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page covers the development workflow, project structure, code quality tooling, and contribution practices for the Thug codebase. For details on the test suite itself, see [Testing](#10.1). For CI/CD pipeline configuration and GitHub Actions workflows, see [CI/CD and Build System](#10.2).

---

## Project Layout

Thug is a standard Python package built with `setuptools`. The following table shows the top-level directories relevant to contributors.

| Directory | Purpose |
|---|---|
| `thug/` | All production source code |
| `tests/` | Functional and unit tests |
| `docs/` | Sphinx documentation source |
| `tools/` | Auxiliary scripts (e.g., distributed mode helper) |
| `utils/` | Utility scripts (e.g., BSON tools) |
| `.github/workflows/` | GitHub Actions CI definitions |

The package entry point is defined in [pyproject.toml:107-108](), mapping the `thug` command to `thug.thug:main`.

---

## Build System

Thug uses `setuptools` as its build backend, configured entirely via [pyproject.toml]().

**Build backend declaration** — [pyproject.toml:1-7]()

```
build-system:
  requires: setuptools>=65.5.1, appdirs, wheel
  build-backend: setuptools.build_meta
```

**Version** is read dynamically from `thug.__version__` [pyproject.toml:133-134]().

**Supported platforms** are `linux` and `darwin` [pyproject.toml:126-130]().

**Python version requirement** is `>=3.10` [pyproject.toml:22]().

### Optional Dependency Groups

Contributors installing for development should use the `test` extra, which pulls in all other non-shellcode optional groups.

| Extra | Packages included | Use case |
|---|---|---|
| `elasticsearch` | `elasticsearch` | ElasticSearch logging backend |
| `exploitgraph` | `pygraphviz` | Exploit graph PNG/SVG generation |
| `image` | `pytesseract`, `weasyprint` | Screenshot and OCR support |
| `shellcode` | `speakeasy-emulator` | Windows shellcode emulation |
| `documentation` | `sphinx`, `python-docs-theme` | Building HTML docs |
| `test` | all of `elasticsearch`, `exploitgraph`, `image` + test tools | Full development install |

[pyproject.toml:72-105]()

To install a full development environment:

```
pip install '.[test]'
```

Sources: [pyproject.toml:72-105]()

---

## Code Quality Tooling

The following diagram maps each tool to the configuration file and the stage at which it runs.

**Figure: Code Quality Tools and Their Configuration Locations**

```mermaid
graph TD
    subgraph "Configuration Files"
        PYPROJ["pyproject.toml"]
        TOXINI["tox.ini"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end

    subgraph "Static Analysis Tools"
        PYLINT["pylint\n(max-line-length=150)"]
        RUFF["ruff\n(excludes docs/)"]
        PRECOMMITHOOK["pre-commit hooks"]
    end

    subgraph "Test & Coverage Tools"
        PYTEST["pytest\n(--timeout 60 --exitfirst --cov=thug)"]
        CODECOV["codecov\n(XML report upload)"]
        COVERAGE["coverage.py\n(omits IPlugin.py)"]
    end

    subgraph "Test Runner"
        TOX["tox\n(py310-py314)"]
    end

    PYPROJ -->|"[tool.pylint]"| PYLINT
    PYPROJ -->|"[tool.ruff]"| RUFF
    PYPROJ -->|"[tool.pytest.ini_options]"| PYTEST
    PYPROJ -->|"[tool.coverage.run]"| COVERAGE
    TOXINI --> TOX
    TOX --> PYTEST
    TOX --> PRECOMMITHOOK
    PYTEST --> COVERAGE
    COVERAGE --> CODECOV
```

Sources: [pyproject.toml:136-185](), [tox.ini:32-36]()

### pylint

Configuration lives in `[tool.pylint]` in [pyproject.toml:139-177]().

Notable settings:

| Setting | Value |
|---|---|
| `max-line-length` | 150 |
| `max-returns` | 8 |
| `extension-pkg-whitelist` | `yara`, `pylibemu` |
| `ignore-patterns` | `IThugAPI.py`, `IPlugin.py` |

A broad set of pylint checks are suppressed because Thug's design (many public methods, many arguments, many branches) does not map well to default pylint limits. The full disabled list is at [pyproject.toml:143-168]().

### ruff

Configured via `[tool.ruff]` at [pyproject.toml:183-185](). The `docs/` directory is excluded.

### pre-commit

`pre-commit run --all-files` is executed as part of every `tox` run [tox.ini:36](). This ensures formatting and static checks are applied consistently across all contributors.

### Coverage

Coverage is configured via `[tool.coverage.run]` [pyproject.toml:178-181](). The only omitted file is `thug/Plugins/IPlugin.py`, which is an interface-only module.

Codecov exclusions are defined in [.codecov.yml]():

| Excluded file | Reason |
|---|---|
| `thug/thug.py` | CLI entry point, impractical to exercise in unit tests |
| `thug/ActiveX/modules/XMLDOMParseError.py` | Rarely reachable path |
| `thug/Analysis/awis/AWIS.py` | Requires live external service |

Sources: [pyproject.toml:136-185](), [.codecov.yml:1-7]()

---

## Development Workflow

**Figure: Local Development Cycle**

```mermaid
flowchart LR
    A["Clone repo\ngit clone"] --> B["Install dev deps\npip install .[test]"]
    B --> C["Install thug config\nsudo cp thug/conf/* /etc/thug/"]
    C --> D["Make changes"]
    D --> E["Run test suite\ntox OR pytest"]
    E --> F{"Tests pass?"}
    F -->|"No"| D
    F -->|"Yes"| G["pre-commit run --all-files"]
    G --> H{"Hooks pass?"}
    H -->|"No"| D
    H -->|"Yes"| I["Open pull request\nagainst master"]
```

Sources: [tox.ini:29-36](), [.github/workflows/linux.yml:44-49]()

### Installing the Thug Configuration

Thug reads its configuration from `/etc/thug/` by default (see page [2.2](#2.2) for the full config path precedence). During development, copy the bundled defaults:

```
sudo mkdir -p /etc/thug/
sudo cp -R thug/conf/* /etc/thug/
```

This step is part of all CI workflows [.github/workflows/linux.yml:46-49](), [.github/workflows/osx.yml:43-45]().

---

## tox Environment Matrix

`tox.ini` defines one environment per supported Python version.

```
envlist = py310, py311, py312, py313, py314
```

[tox.ini:2]()

Each `tox` environment:
1. Upgrades `pip`
2. Installs Thug from source (`pip install .`)
3. Installs test extras (`pip install .[test]`)
4. Verifies the CLI works (`thug --version`)
5. Runs pytest with XML coverage output
6. Runs `pre-commit` on all files

[tox.ini:29-36]()

The `[gh-actions]` section maps GitHub Actions Python version selectors to tox environments [tox.ini:4-11](), so each matrix job runs only its corresponding environment.

Sources: [tox.ini:1-36]()

---

## System-Level Build Dependencies

Some Thug dependencies have native components that must be installed at the OS level before `pip install` will succeed. The table below summarizes what each CI workflow installs.

| Dependency | Linux (apt) | macOS (brew) | Why needed |
|---|---|---|---|
| libemu | built from source | built from source | `pylibemu` shellcode emulation |
| graphviz / libgraphviz-dev | `graphviz libgraphviz-dev` | `graphviz` | `pygraphviz` exploit graphs |
| tesseract-ocr | `tesseract-ocr` | `tesseract` | `pytesseract` OCR |
| libfuzzy-dev | `libfuzzy-dev` | via `ssdeep` | `ssdeep` fuzzy hashing |
| libmagic | (system default) | `libmagic` | `python-magic` content detection |
| unrar | `unrar` | (implicit) | RAR archive extraction |
| fonts | `xfonts-base xfonts-75dpi` | — | `weasyprint` PDF rendering |

[.github/workflows/linux.yml:26-28](), [.github/workflows/osx.yml:26-28]()

libemu must be built from source on both platforms:

```
git clone https://github.com/buffer/libemu.git
cd libemu && autoreconf -v -i && ./configure && sudo make install
```

[.github/workflows/linux.yml:31-38]()

---

## Security Scanning

CodeQL runs on every push and pull request to `master`, and on a weekly schedule (every Wednesday at midnight UTC) [.github/workflows/codeql.yml:8-12]().

It analyzes both `python` and `javascript` language targets [.github/workflows/codeql.yml:29-30](). This covers the Python source code and the JavaScript files embedded in the Thug package (e.g., `thug.js`, `atob.js`, hook scripts).

Sources: [.github/workflows/codeql.yml:1-71]()

---

