<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 8 Contributing and Bug Reporting · fetched 2026-11-16 -->

# Contributing and Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
- [README.rst](README.rst)
- [admin-tools/.gitignore](admin-tools/.gitignore)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/install-all-3.7-3.10.sh](admin-tools/install-all-3.7-3.10.sh)
- [admin-tools/make-dist-3.7-3.10.sh](admin-tools/make-dist-3.7-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-3.7.sh](admin-tools/merge-for-3.7.sh)
- [admin-tools/pyenv-3.7-3.10-versions](admin-tools/pyenv-3.7-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-3.7.sh](admin-tools/setup-python-3.7.sh)
- [decompyle3/version.py](decompyle3/version.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [test/simple_source/expression/06_huge_list.py](test/simple_source/expression/06_huge_list.py)

</details>



This page covers how to set up a development environment, how to work with the two-branch repository strategy, how to use the `admin-tools` release scripts, and how to report bugs or request features. For information about the test suites themselves (unit tests, integration tests, CI workflows), see pages [7](#7), [7.1](#7.1), [7.2](#7.2), and [7.3](#7.3). For the public API and CLI, see page [6](#6).

---

## Development Environment Setup

### Prerequisites

The project depends on two external libraries that are actively co-developed. When working from source, you may need the latest unreleased versions of these:

| Dependency | PyPI name | Git repository | Role |
|---|---|---|---|
| `xdis` | `xdis > 6.2` | `rocky/python-xdis` | Bytecode reading and disassembly |
| `spark-parser` | `spark-parser >= 1.8.9, < 1.9.2` | `rocky/python-spark` | Earley parser engine |

Runtime and development dependencies are split across two files:

- [requirements.txt:1-9]() — runtime dependencies plus `hypothesis` and `pytest` pinned for stable CI
- [requirements-dev.txt:1-3]() — `flake8`, `hypothesis`, and `pytest` for local development

To install for local development:

```
pip install -e .
pip install -r requirements-dev.txt
```

The CI workflows (e.g., [.github/workflows/ubuntu.yml:24-26]()) install `xdis` directly from the `master` branch of its git repository when the current PyPI release is behind:

```
pip install --local -e git+https://github.com/rocky/python-xdis.git#egg=xdis
```

Sources: [requirements.txt:1-9](), [requirements-dev.txt:1-3](), [.github/workflows/ubuntu.yml:1-50](), [pyproject.toml:12-16]()

---

### Code Style

The project uses `pre-commit` hooks defined in [.pre-commit-config.yaml:1-28](). The active hooks are:

| Hook | Purpose |
|---|---|
| `check-merge-conflict` | Prevents committing unresolved merge markers |
| `debug-statements` | Detects stray `pdb`/`breakpoint()` calls |
| `end-of-file-fixer` | Ensures files end with a newline |
| `trailing-whitespace` | Strips trailing whitespace |
| `isort` | Sorts imports according to [.isort.cfg:1-10]() |
| `black` | Formats Python code (Python 3, `click` dependency) |

Editor settings are specified in [.editorconfig:1-25](): Python files use 4-space indentation, all files use LF line endings.

Sources: [.pre-commit-config.yaml:1-28](), [.isort.cfg:1-10](), [.editorconfig:1-25]()

---

## Two-Branch Strategy

The repository maintains two active branches with different Python version targets. This affects which version of `xdis` and `spark-parser` you check out when working on either branch.

**Branch overview:**

| Branch | Runs on Python | Decompiles bytecode | Key dependency branches |
|---|---|---|---|
| `master` | 3.13 | 3.7–3.8 (target) | `python-xdis@master`, `python-spark@master` |
| `python-3.7-to-3.10` | 3.8 | 3.7–3.10 | `python-xdis@python-3.6`, `python-spark@python-3.6` |

The following diagram shows the relationship between branches and the `admin-tools` scripts that manage them.

**Branch and Admin Script Relationships**

```mermaid
graph TD
    subgraph "Branches"
        master["master\n(Python 3.13 runtime)"]
        branch37["python-3.7-to-3.10\n(Python 3.8 runtime)"]
    end

    subgraph "admin-tools/"
        setup_master["setup-master.sh\nPYTHON_VERSION=3.13"]
        setup_37["setup-python-3.7.sh\nPYTHON_VERSION=3.7"]
        merge_37["merge-for-3.7.sh"]
        checkout_common["checkout_common.sh\nsetup_version()\ncheckout_finish()"]
        pyenv_new["pyenv-newest-versions\nPYVERSIONS=3.11,3.12,3.13"]
        pyenv_old["pyenv-3.7-3.10-versions\nPYVERSIONS=3.7,pypy3.7,pypy3.8,3.8,3.9,3.10"]
    end

    subgraph "Dependency Repos"
        xdis_master["python-xdis @ master"]
        spark_master["python-spark @ master"]
        xdis_36["python-xdis @ python-3.6"]
        spark_36["python-spark @ python-3.6"]
    end

    setup_master --> checkout_common
    setup_master --> xdis_master
    setup_master --> spark_master
    setup_master --> master

    setup_37 --> checkout_common
    setup_37 --> xdis_36
    setup_37 --> spark_36
    setup_37 --> branch37

    merge_37 --> setup_37
    merge_37 --> master

    pyenv_new --> setup_master
    pyenv_old --> setup_37
```

Sources: [admin-tools/setup-master.sh:1-21](), [admin-tools/setup-python-3.7.sh:1-23](), [admin-tools/merge-for-3.7.sh:1-9](), [admin-tools/checkout_common.sh:1-23](), [admin-tools/pyenv-newest-versions:1-9](), [admin-tools/pyenv-3.7-3.10-versions:1-9](), [.github/workflows/ubuntu.yml:1-50](), [.github/workflows/windows.yml:1-50]()

### Sourcing the Setup Scripts

The `setup-master.sh` and `setup-python-3.7.sh` scripts must be *sourced*, not executed directly. They call `checkout_common.sh` which defines two shell functions:

- `setup_version(repo, branch)` — checks out the given branch of a sibling repository and runs its own `admin-tools/setup-<branch>.sh`
- `checkout_finish(branch)` — switches the local `pyenv` version and pulls the target branch

Sources: [admin-tools/checkout_common.sh:7-22]()

---

## Release Management

Release artifacts are built using scripts in `admin-tools/`. Version is read from [decompyle3/version.py:16]() (`__version__`), which is also consumed by `pyproject.toml` via:

```toml
[tool.setuptools.dynamic]
version = {attr = "decompyle3.version.__version__"}
```

**Release script inventory:**

| Script | Branch target | What it does |
|---|---|---|
| `make-dist-newest.sh` | `master` | Builds a wheel and source distribution for Python 3.11–3.13 |
| `make-dist-3.7-3.10.sh` | `python-3.7-to-3.10` | Builds per-version wheels for 3.7, PyPy 3.7/3.8, Pyston, 3.8–3.10; renames tarball to `decompyle3_37-<ver>.tar.gz` |
| `install-all-3.7-3.10.sh` | `python-3.7-to-3.10` | Installs the tarball under each pyenv version in `PYVERSIONS` |
| `check-newest-versions.sh` | `master` | Runs `make check` under each pyenv version in `pyenv-newest-versions` |

Sources: [admin-tools/make-dist-newest.sh:1-28](), [admin-tools/make-dist-3.7-3.10.sh:1-76](), [admin-tools/install-all-3.7-3.10.sh:1-34](), [admin-tools/check-newest-versions.sh:1-29](), [decompyle3/version.py:16](), [pyproject.toml:53-54]()

---

## Bug Reporting

The full bug-reporting guide lives at [HOW-TO-REPORT-A-BUG.md:1-234](). The GitHub issue template is at [.github/ISSUE_TEMPLATE/bug-report.md:1-131](). This section summarizes the requirements and decision logic.

### Is It Actually a Bug?

Before filing, work through this decision flow:

**Bug Triage Decision Flow**

```mermaid
flowchart TD
    A["Decompilation produced unexpected output"]
    B{"Is bytecode disassemblable\nwith pydisasm?"}
    C["Not a decompiler bug.\nBytecode is invalid, obfuscated,\nor from unsupported version"]
    D{"Is Python version\n3.7 or 3.8?"}
    E["Unsupported version.\nSee README.rst for version matrix"]
    F{"Is emitted code\nsemanticaly equivalent\nto original?"}
    G["Not a bug.\nCompiler optimization\neliminated source-level info"]
    H{"Can you narrow\nbug to < 30 lines?"}
    I["File a bug report\nwith bytecode + source + invocation"]
    J["Narrow further.\nRemove functions/classes\nthat decompile correctly"]

    A --> B
    B -- "No" --> C
    B -- "Yes" --> D
    D -- "No" --> E
    D -- "Yes" --> F
    F -- "Yes" --> G
    F -- "No" --> H
    H -- "Yes" --> I
    H -- "No" --> J
    J --> H
```

Sources: [HOW-TO-REPORT-A-BUG.md:65-142](), [README.rst:135-174]()

### Semantic Equivalence Is Not a Bug

The Python compiler discards syntactic information before generating bytecode. Examples that are correct decompilation output even when the text differs from the original:

| Original source | Acceptable decompiled output | Reason |
|---|---|---|
| `if a:\n  if b:\n    x=1` | `if a and b:\n  x=1` | Equivalent boolean logic |
| `else:\n  if ...` | `elif ...` | Equivalent structure |
| `if True:\n  x = 5` | `x = 5` | Compiler constant-folds `if True` |
| `if False:\n  ...` | *(entire block absent)* | Compiler eliminates dead code |
| `(x*y) + 5` | `x * y + 5` | Parentheses are discarded in AST |

Sources: [HOW-TO-REPORT-A-BUG.md:79-142]()

### Validating Bytecode

Before reporting, confirm the bytecode is valid using `pydisasm` from the `xdis` package:

```
pydisasm -F extended <file.pyc>
```

If `pydisasm` fails or produces garbage, the issue is with the bytecode, not the decompiler. The decompiler explicitly does **not** support:

- PJOrion or other obfuscated bytecode
- Release-candidate `.pyc` files
- Python versions beyond 3.8 (bytecode decompilation; it can *run* on newer Pythons)
- Py2EXE bundles, Cython, or MicroPython

Sources: [HOW-TO-REPORT-A-BUG.md:68-78](), [README.rst:135-145]()

### Minimum Requirements for a Bug Report

The issue template at [.github/ISSUE_TEMPLATE/bug-report.md:64-131]() requires:

**Required:**

| Item | How to provide |
|---|---|
| Python bytecode (`.pyc`) | Attach as zip or GitHub Gist |
| Python source text (if available) | Attach inline or as Gist |
| Command invocation used | Paste console log |
| Output produced (including error) | Paste console log |

**Recommended:**

| Item | How to obtain |
|---|---|
| `decompyle3` version | `decompyle3 --version` or `pip show decompyle3` |
| Python interpreter version | `python -c "import sys; print(sys.version)"` |
| OS and version | e.g., `Ubuntu 22.04` |

**File size constraint:** If the bytecode cannot be attached to a GitHub issue or Gist, it is too large. Do not use download services that require registration.

Sources: [HOW-TO-REPORT-A-BUG.md:144-167](), [.github/ISSUE_TEMPLATE/bug-report.md:43-110]()

### Narrowing a Bug Report

The decompiler processes code object by code object. Most bugs manifest in a single function or the module-level code, not the entire file. Steps to narrow:

1. Remove functions and classes that decompile correctly.
2. Try decompiling the same bytecode with a neighboring Python version (e.g., if 3.8 fails, try 3.7).
3. Check whether the bug exists in a hand-written minimal `.py` file compiled with `python -m py_compile`.

The expected ceiling for a reproducible bug report is approximately 30 lines of source.

Sources: [HOW-TO-REPORT-A-BUG.md:180-193](), [.github/ISSUE_TEMPLATE/bug-report.md:11-14]()

### If You Do Not Have the Source

On parse errors, the decompiler prints assembly output. You can also get a full disassembly with:

```
pydisasm <file.pyc>
```

Opcodes are documented in the Python `dis` module documentation. A hand-disassembly can serve as a stand-in for missing source.

Sources: [HOW-TO-REPORT-A-BUG.md:169-178]()

### Confidentiality

Bug reports on the GitHub issue tracker are public. There is no confidentiality guarantee. If needed, variable names and comments can be changed before submitting. For private consulting, contact the maintainer directly by email (rates are stated in [HOW-TO-REPORT-A-BUG.md:233]()).

Sources: [HOW-TO-REPORT-A-BUG.md:221-234](), [.github/ISSUE_TEMPLATE/bug-report.md:52-55]()

---

## Ethics and Scope

The issue tracker must not be used for bytecode from software you do not own or have permission to reverse-engineer. Issues that appear to involve potentially illegal activity may be labelled as suspicious. The maintainer reserves the right to close such issues without action.

The issue tracker is also not a support channel for general installation questions, Python tracebacks unrelated to decompilation bugs, or requests for help with tasks that are properly the requester's own work. StackOverflow and ChatGPT are the suggested venues for those.

Sources: [HOW-TO-REPORT-A-BUG.md:28-48](), [.github/ISSUE_TEMPLATE/bug-report.md:7-40]()

---

## Feature Requests

The feature request template is at [.github/ISSUE_TEMPLATE/feature-request.md:1-31](). It asks for:

| Section | Content |
|---|---|
| **Description** | Short description of the feature, including sample input/output |
| **Background** | User scenarios or value of the feature |
| **Priority** | Whether it blocks important work; otherwise assumed lowest priority |
| **Tests** | Suggestions for how to test the feature |

As with bugs, feature requests from project sponsors receive higher priority.

Sources: [.github/ISSUE_TEMPLATE/feature-request.md:1-31]()

---

## Key Files Reference

The following diagram maps the contribution workflow to the concrete files involved.

**Contribution Workflow File Map**

```mermaid
flowchart LR
    subgraph "Bug Reporting"
        HOW["HOW-TO-REPORT-A-BUG.md"]
        BUG_TMPL[".github/ISSUE_TEMPLATE/bug-report.md"]
        FEAT_TMPL[".github/ISSUE_TEMPLATE/feature-request.md"]
    end

    subgraph "Dev Setup"
        REQ["requirements.txt\nrequirements-dev.txt"]
        PYPROJECT["pyproject.toml"]
        PRECOMMIT[".pre-commit-config.yaml\n.isort.cfg\n.editorconfig"]
    end

    subgraph "Version and Release"
        VERSION["decompyle3/version.py\n__version__"]
        MAKE_NEW["admin-tools/make-dist-newest.sh"]
        MAKE_OLD["admin-tools/make-dist-3.7-3.10.sh"]
        INSTALL_OLD["admin-tools/install-all-3.7-3.10.sh"]
    end

    subgraph "Branch Setup"
        SETUP_MASTER["admin-tools/setup-master.sh"]
        SETUP_37["admin-tools/setup-python-3.7.sh"]
        COMMON["admin-tools/checkout_common.sh"]
        MERGE_37["admin-tools/merge-for-3.7.sh"]
    end

    subgraph "CI"
        UB[".github/workflows/ubuntu.yml"]
        WIN[".github/workflows/windows.yml"]
        MAC[".github/workflows/macos.yml"]
    end

    PYPROJECT --> VERSION
    MAKE_NEW --> VERSION
    MAKE_OLD --> VERSION
    SETUP_MASTER --> COMMON
    SETUP_37 --> COMMON
    MERGE_37 --> SETUP_37
    UB --> REQ
    WIN --> REQ
    MAC --> REQ
```

Sources: [decompyle3/version.py:16](), [pyproject.toml:53-54](), [admin-tools/make-dist-newest.sh:1-28](), [admin-tools/make-dist-3.7-3.10.sh:1-76](), [admin-tools/setup-master.sh:1-21](), [admin-tools/setup-python-3.7.sh:1-23](), [admin-tools/checkout_common.sh:1-23](), [HOW-TO-REPORT-A-BUG.md:1-234](), [.github/ISSUE_TEMPLATE/bug-report.md:1-131](), [.github/ISSUE_TEMPLATE/feature-request.md:1-31]()