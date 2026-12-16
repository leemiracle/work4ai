<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-decompile3 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [COPYING](COPYING)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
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
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [test/simple_source/README](test/simple_source/README)
- [test/simple_source/bug33/01_if_try_except.py](test/simple_source/bug33/01_if_try_except.py)

</details>



This page introduces `decompyle3`: what it does, which Python bytecode versions it targets, how it is structured at a high level, and where it sits relative to related tools. For installation steps and CLI usage details, see [Installation and Usage](#1.1). For the full decompilation pipeline data flow, see [Decompilation Pipeline](#2.1). For the project's lineage from `uncompyle6`, see [Project History and Lineage](#1.2).

---

## What decompyle3 Does

`decompyle3` is a Python bytecode decompiler. Given a compiled `.pyc` file, it reconstructs equivalent Python source code. The tool operates on Python **3.7 and 3.8** bytecode. It will run on CPython 3.7 through 3.13 as a host interpreter, but the bytecode it can fully decompile is limited to the 3.7 and 3.8 instruction sets.

The project is a reworking and continuation of `uncompyle6`, with a focus on improved control-flow handling via grammar-based parsing rather than purely pattern-based instruction matching.

Sources: [README.rst:7-21](), [pyproject.toml:1-36]()

---

## Supported Bytecode Versions

| Bytecode Version | Decompilation Support | Notes |
|---|---|---|
| Python 3.7 | ✅ Full | Primary target; `Scanner37Base`, `Python37Parser` |
| Python 3.8 | ✅ Full | Secondary target; `Scanner38`, `Python38Parser` |
| Python 3.6 and earlier | ❌ | Use `uncompyle6` instead |
| Python 3.9–3.13 | ❌ | Tool can run on these hosts but does not decompile them |
| PyPy 3.7, PyPy 3.8 | ⚠️ Partial | Separate scanner/parser paths exist; known bugs remain |

Sources: [README.rst:56-62](), [pyproject.toml:22-35]()

---

## Quick Start

```
$ decompyle3 my_module.cpython-37.pyc
```

For syntax verification against the running interpreter:

```
$ decompyle3 --syntax-verify my_module.cpython-37.pyc
```

Three CLI commands are installed by the package:

| Command | Entry Point | Purpose |
|---|---|---|
| `decompyle3` | `decompyle3.bin.decompile:main_bin` | Decompile `.pyc` files to source |
| `decompyle3-code` | `decompyle3.bin.decompile_code_type:main` | Decompile a specific code-object type (e.g. generator, comprehension) |
| `decompyle3-tokenize` | `decompyle3.bin.decompile_tokens:main` | Show scanner token output for a `.pyc` file |

Sources: [pyproject.toml:48-51](), [README.rst:96-118]()

---

## High-Level Architecture

The library is organized into four major layers. Each layer corresponds to a distinct phase of decompilation and maps to a concrete directory under `decompyle3/`.

**Diagram: Major Subsystems and Their Corresponding Code Locations**

```mermaid
graph TD
    subgraph "CLI Layer"
        cmd1["decompyle3\ndecompyle3/bin/decompile.py"]
        cmd2["decompyle3-code\ndecompyle3/bin/decompile_code_type.py"]
        cmd3["decompyle3-tokenize\ndecompyle3/bin/decompile_tokens.py"]
    end

    subgraph "Orchestration"
        main["decompyle3/main.py\ndecompile_file()\ncode_deparse()"]
    end

    subgraph "Phase 1: Scan"
        scanner["decompyle3/scanners/\nScanner37Base.ingest()\nScanner38\nScanner39"]
    end

    subgraph "Phase 2: Parse"
        parser["decompyle3/parsers/\nPython37Parser\nPython38Parser\nget_python_parser()"]
    end

    subgraph "Phase 3: Generate Source"
        semantics["decompyle3/semantics/\nSourceWalker\nTreeTransform\nNonterminalActions"]
    end

    subgraph "External Dependencies"
        xdis["xdis\nbytecode reading\ncode object access"]
        spark["spark-parser\nEarley parsing engine"]
    end

    cmd1 --> main
    cmd2 --> semantics
    cmd3 --> scanner
    main --> scanner
    main --> parser
    main --> semantics
    scanner --> xdis
    parser --> spark
```

Sources: [pyproject.toml:12-16](), [README.rst:180-181]()

---

## The Three-Phase Decompilation Pipeline

All decompilation passes through three sequential phases. The entry point that coordinates them is `decompile_file()` and `code_deparse()` in [decompyle3/main.py]().

**Diagram: Data Flow Through the Pipeline (file and class names)**

```mermaid
flowchart TD
    PYC[".pyc file"]
    CO["Python code object\n(via xdis)"]

    subgraph "Phase 1: Scan — decompyle3/scanners/"
        S["Scanner37Base.ingest(co)\nor Scanner38.ingest(co)"]
        TOK["Token list + customize dict"]
    end

    subgraph "Phase 2: Parse — decompyle3/parsers/"
        SEL["get_python_parser(version, compile_mode)\nparsers/main.py"]
        PARSER["Python37Parser / Python38Parser\n(spark-parser Earley grammar)"]
        AST_RAW["Raw SyntaxTree\n(parsers/treenode.py)"]
        CHECK["checker()\nsemantics/check_ast.py"]
        TRANSFORM["TreeTransform.transform()\nsemantics/transform.py"]
        AST["Transformed SyntaxTree"]
    end

    subgraph "Phase 3: Generate Source — decompyle3/semantics/"
        WALKER["SourceWalker\nsemantics/pysource.py"]
        SRC["Python source text (StringIO)"]
    end

    PYC --> CO
    CO --> S
    S --> TOK
    TOK --> SEL
    SEL --> PARSER
    TOK --> PARSER
    PARSER --> AST_RAW
    AST_RAW --> CHECK
    CHECK --> TRANSFORM
    TRANSFORM --> AST
    AST --> WALKER
    WALKER --> SRC
```

| Phase | Key Class/Function | Location |
|---|---|---|
| Scan | `Scanner37Base.ingest()`, `Scanner38` | `decompyle3/scanners/` |
| Parse | `Python37Parser`, `Python38Parser`, `get_python_parser()` | `decompyle3/parsers/` |
| AST validation | `checker()` | `decompyle3/semantics/check_ast.py` |
| AST transformation | `TreeTransform.transform()` | `decompyle3/semantics/transform.py` |
| Source emission | `SourceWalker` | `decompyle3/semantics/pysource.py` |

For a detailed walkthrough of each step, see [Decompilation Pipeline](#2.1).

Sources: [README.rst:7-55]()

---

## External Dependencies

The library delegates two important responsibilities to external packages:

| Dependency | Version Constraint | Role |
|---|---|---|
| `xdis` | `> 6.2` | Reads `.pyc` magic numbers, provides disassembled code objects, supplies instruction metadata |
| `spark-parser` | `>= 1.8.9, < 1.9.2` | Provides the Earley parsing engine (`GenericASTTraversal`, `GenericParser`) that the grammar-based parsers extend |
| `click` | any | CLI argument parsing for the `decompyle3` command |

These are not optional. The scanner layer depends on `xdis` for raw bytecode access; the parser layer depends on `spark-parser` for the grammar execution engine. Neither phase can function without its respective dependency.

Sources: [pyproject.toml:12-16](), [requirements.txt:1-9]()

---

## Known Limitations

- Only **released** Python versions are supported, not release candidates.
- Obfuscated bytecode (e.g., PJOrion) is not handled.
- Windows `.exe` files created by Py2EXE are not directly decompilable.
- Cython and MicroPython are not supported (they do not use standard CPython bytecode).
- Pathologically long literal collections (very large lists, sets, dicts) are slow to process.
- There are known decompilation bugs. The standard-library test suite exposes dozens of them.

Sources: [README.rst:133-175]()

---

## Relationship to Related Tools

| Tool | Relationship |
|---|---|
| `uncompyle6` | Predecessor; handles Python 2.x and 3.x up to 3.8 using older pattern-matching approach |
| `python-xdis` | Hard dependency; provides bytecode reading used by the scanner |
| `spark-parser` | Hard dependency; provides the Earley parsing engine |
| `python-control-flow` | Future direction; dominator analysis intended to replace the current `COME_FROM` marker approach |
| `unpyc37` | Independent alternative decompiler using a different (stack-walking) approach |

Sources: [README.rst:23-55](), [README.rst:179-183]()

---

