<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-uncompyle6 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [DECOMPYLE-2.4-CHANGELOG.txt](DECOMPYLE-2.4-CHANGELOG.txt)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.md](NEWS.md)
- [NEW_FEATURES.rst](NEW_FEATURES.rst)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/bytecode_2.7/03_if_1_else.pyc](test/bytecode_2.7/03_if_1_else.pyc)
- [test/bytecode_2.7/04_try_tryelse.pyc](test/bytecode_2.7/04_try_tryelse.pyc)
- [test/bytecode_3.5/11_return_val.pyc](test/bytecode_3.5/11_return_val.pyc)
- [test/bytecode_3.5_run/05_control_flow_bugs.pyc](test/bytecode_3.5_run/05_control_flow_bugs.pyc)
- [test/bytecode_3.6/02_kwargs.pyc](test/bytecode_3.6/02_kwargs.pyc)
- [test/simple_source/bug27+/04_try_tryelse.py](test/simple_source/bug27+/04_try_tryelse.py)
- [test/simple_source/bug36/02_kwargs.py](test/simple_source/bug36/02_kwargs.py)
- [test/simple_source/stmts/11_return_val.py](test/simple_source/stmts/11_return_val.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



Uncompyle6 is a native Python cross-version decompiler and code fragment decompiler that translates Python bytecode back into equivalent Python source code. It is the successor to `decompyle`, `uncompyle`, and `uncompyle2`, designed to work across a wide range of Python versions while providing robust decompilation capabilities.

For information about specific decompilation features and techniques, see [Core Decompilation Pipeline](#2). For installation instructions, see [Installation and Usage](#1.2).

## Core Features

Uncompyle6 provides several key capabilities:

- **Wide Python Version Support**: Decompiles bytecode from Python 1.0 to Python 3.8, spanning over 24 years of Python releases [README.rst:18-21]().
- **Fragment Decompilation**: Can deparse just fragments of code and provide source-code information around a specific bytecode offset [README.rst:33-35]().
- **Runtime Fragment Deparsing**: Usable at runtime inside `trepan` debuggers to show source context [README.rst:37-41]().
- **Cross-Version Operation**: Can run on modern Python versions (up to 3.14) while decompiling older bytecode [README.rst:80-83](), [pyproject.toml:43-46]().

The decompiler uses compiler technology to create a parse tree from bytecode instructions, building nodes that resemble a Python AST. This enables accurate classification and understanding of Python bytecode sections [README.rst:26-31]().

Sources: [README.rst:10-41](), [pyproject.toml:43-46]()

## System Architecture

The uncompyle6 system follows a classic compiler pipeline in reverse, transforming bytecode back into source code through several distinct phases. As of version 3.9.1, these phases are more clearly separated [NEWS.md:20-25]().

```mermaid
flowchart LR
    subgraph "Decompilation Pipeline"
        direction LR
        PYC["Python Bytecode\n(.pyc/.pyo file)"] --> LOAD["Bytecode Loader\n(xdis)"]
        LOAD --> SCAN["Scanner\n(Tokenization)"]
        SCAN -->|"Tokens"| PARSE["Parser\n(spark_parser)"]
        PARSE -->|"AST"| TRANSFORM["Tree Transformer\n(Abstraction)"]
        TRANSFORM -->|"Optimized AST"| WALKER["Source Walker\n(Printing)"]
        WALKER --> SOURCE["Python Source Code"]
    end
    
    PYVER["Python Version\nDetection"] -.-> LOAD
    PYVER -.->|"Selects"| SCAN
    PYVER -.->|"Selects"| PARSE
    PYVER -.->|"Selects"| TRANSFORM
    PYVER -.->|"Selects"| WALKER
```

Each component in the pipeline is version-specific and selected based on the detected Python version:

1. **Bytecode Loader**: Unmarshals Python bytecode files using the `xdis` library [pyproject.toml:15-15]().
2. **Scanner**: Tokenizes the bytecode, transforming instructions into a token stream [NEWS.md:22-22]().
3. **Parser**: Builds an AST according to Python grammar rules using the `spark_parser` engine [pyproject.toml:14-14](), [NEWS.md:23-23]().
4. **Tree Transformer**: Optimizes and simplifies the AST (e.g., converting `if/raise` patterns to `assert` statements) [NEWS.md:24-24]().
5. **Source Walker**: Traverses the AST to generate human-readable Python source code [NEWS.md:25-25]().

For details, see [Architecture](#1.1).

Sources: [NEWS.md:20-25](), [pyproject.toml:12-16](), [README.rst:25-41]()

## Version Support Architecture

Uncompyle6 supports multiple Python versions through version-specific components and a branching strategy to handle language evolution [README.rst:85-98]().

```mermaid
graph TD
    subgraph "Version Support Architecture"
        CORE["uncompyle6 Core"] --> XDIS["xdis\nDisassembler"]
        CORE --> SPARK["spark_parser\nGrammar Engine"]
        
        CORE --> SCANNER["Scanner System"]
        CORE --> PARSER["Parser System"]
        CORE --> SEMANTIC["Semantics System"]
        
        SCANNER --> SC2["Scanner2.x"]
        SCANNER --> SC3["Scanner3.x"]
        
        PARSER --> P2["Python2Parser"]
        PARSER --> P3["Python3Parser"]
    end
    
    subgraph "Git Branches (Environment)"
        MASTER["master\n(Python 3.11+)"]
        PY36["python-3.6-to-3.10"]
        PY33["python-3.3-to-3.5"]
        PY30["python-3.0-to-3.2"]
        PY24["python-2.4-to-2.7"]
    end
    
    MASTER --- PY36
    PY36 --- PY33
    PY33 --- PY30
    PY30 --- PY24
```

The codebase is organized into Git branches targeting different Python version ranges to handle incompatible packaging and syntax [README.rst:88-98]():
- **master**: Python 3.11 and up (uses `poetry` and newer idioms) [README.rst:88-89]().
- **python-3.6-to-3.10**: Python 3.6 through 3.10 (uses f-strings and modern type annotations) [README.rst:90-91]().
- **python-2.4-to-2.7**: Generic Python 2 support [README.rst:96-97]().

For details, see [Python Version Support](#1.3).

Sources: [README.rst:85-98](), [HISTORY.md:53-59]()

## Supported Python Versions

Uncompyle6 supports an extensive range of Python versions for both running the decompiler and decompiling bytecode:

| Aspect | Supported Versions | Notes |
|--------|-------------------|-------|
| Running the decompiler | 2.4 to 3.14 | Except 3.0-3.2 [README.rst:80-83](), [.github/workflows/ubuntu.yml:14-14]() |
| PyPy support | PyPy 2.4 and later | [README.rst:99-99]() |
| Decompilable bytecode | 1.0 to 3.8 | Tested on 1.4, 2.1-2.7, 3.0-3.8 [README.rst:101-103]() |
| Dropbox bytecode | Python 2.5 | Custom interpreter support [README.rst:20-21]() |

The system generally does not support decompiling bytecode versions newer than 3.8, although the code can run on newer interpreters [NEWS.md:27-27]().

Sources: [README.rst:80-103](), [NEWS.md:27-27](), [pyproject.toml:28-46]()

## Installation and Usage

For recent Python releases (3.11+), uncompyle6 can be installed via pip:

```bash
pip install uncompyle6
```
[README.rst:108-110]()

Older versions require specific tarballs from GitHub Releases (e.g., `uncompyle6_36-x.y.z.tar.gz` for Python 3.6-3.10) [README.rst:112-120](), [setup.py:14-25]().

The package provides two main command-line tools [pyproject.toml:61-63]():
- `uncompyle6`: The main decompiler [uncompyle6/bin/uncompile.py:main_bin]().
- `uncompyle6-tokenize` (pydisassemble): Disassembles Python bytecode files [uncompyle6/bin/pydisassemble.py:main]().

For details, see [Installation and Usage](#1.2).

Sources: [README.rst:108-124](), [pyproject.toml:61-63](), [setup.py:14-25]()

## Dependencies and Integration

Uncompyle6 relies on several key dependencies to perform its decompilation work:

```mermaid
graph LR
    UNCOMPYLE["uncompyle6\n(Core)"] --> XDIS["xdis\n(Disassembler)"]
    UNCOMPYLE --> SPARK["spark_parser\n(Grammar Engine)"]
    UNCOMPYLE --> CLICK["click\n(CLI Toolkit)"]
    
    subgraph "Integration Points"
        TREPAN["Trepan Debuggers"]
        FRAGMENT["Fragment API"]
        CLI["uncompyle6 CLI"]
    end
    
    UNCOMPYLE --- TREPAN
    UNCOMPYLE --- FRAGMENT
    UNCOMPYLE --- CLI
```

Key dependencies [pyproject.toml:12-16]():
- **xdis**: Cross-version Python bytecode disassembler and unmarshaler.
- **spark_parser**: Earley-algorithm based grammar parsing engine.
- **click**: Command-line interface toolkit.

Sources: [README.rst:37-48](), [pyproject.toml:12-16](), [HISTORY.md:34-39]()

## History and Evolution

Uncompyle6 has evolved from several earlier decompiler projects, aiming to provide a single, maintained codebase [README.rst:50-59]().

| Period | Project | Key Features |
|--------|---------|-------------|
| 1999-2006 | `decompyle` | Original decompiler up to Python 2.4 [HISTORY.md:3-5]() |
| 2009-2012 | `uncompyle`/`unpyc` | Support for Python 2.5-2.7 [HISTORY.md:12-18]() |
| 2012+ | `uncompyle2` | Fork focused on Python 2.7 [HISTORY.md:29-31]() |
| 2015+ | `uncompyle6` | Integrated approach supporting Python 1.0-3.8 [HISTORY.md:31-33]() |

Uncompyle6 differs from its predecessors by maintaining a separate grammar per Python version, which is cleaner and scales better than bytecode rewriting [HISTORY.md:41-44]().

Sources: [HISTORY.md:1-44](), [README.rst:50-59]()

---

