# Page: Overview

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

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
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
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-3.7.sh](admin-tools/setup-python-3.7.sh)
- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/util.py](decompyle3/util.py)
- [decompyle3/version.py](decompyle3/version.py)
- [pyproject.toml](pyproject.toml)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/validate.py](pytest/validate.py)
- [requirements.txt](requirements.txt)
- [tox.ini](tox.ini)

</details>



This page covers how to install `decompyle3`, the three CLI commands it provides, the verification options available, and how to call the library programmatically via its public Python API.

For background on what `decompyle3` does and which bytecode versions it supports, see the Overview page [1](). For details on the internal decompilation pipeline that these commands drive, see the Decompilation Pipeline page [2.1]().

---

## Requirements

The tool itself runs on **Python 3.7 or 3.8**. The bytecode it can decompile is limited to `.pyc` files compiled by Python **3.7** or **3.8**.

The supported bytecode versions are declared as a frozenset in [decompyle3/scanner.py:50-51]():

```python
PYTHON_VERSIONS = frozenset(((3, 7), (3, 8)))
```

Runtime dependencies, declared in [pyproject.toml:12-16]():

| Package | Constraint | Role |
|---|---|---|
| `click` | any | CLI argument parsing |
| `spark-parser` | `>= 1.8.9, < 1.9.2` | Earley parsing engine |
| `xdis` | `> 6.2` | Bytecode reading and disassembly |

---

## Installation

### From PyPI

```
pip install decompyle3
```

### Editable install (development)

```
pip install -e .
```

This installs the package in editable mode so that local changes take effect immediately. `requirements.txt` also pins `-e .` for this purpose.

### From source

```
python setup.py install
```

or using the provided GNU Makefile:

```
make install
```

The build system is configured in [pyproject.toml:1-56]() using `setuptools`. The package version is read dynamically from [decompyle3/version.py:16]():

```python
__version__ = "3.9.4.dev0"
```

---

## CLI Commands

Three commands are registered as entry points in [pyproject.toml:48-51]():

```toml
[project.scripts]
decompyle3          = "decompyle3.bin.decompile:main_bin"
decompyle3-code     = "decompyle3.bin.decompile_code_type:main"
decompyle3-tokenize = "decompyle3.bin.decompile_tokens:main"
```

**CLI commands and their code entry points:**

```mermaid
flowchart TD
    decompyle3["decompyle3 (CLI)"] --> main_bin["main_bin()\nbin/decompile.py"]
    decompyle3_code["decompyle3-code (CLI)"] --> main_code["main()\nbin/decompile_code_type.py"]
    decompyle3_tokenize["decompyle3-tokenize (CLI)"] --> main_tok["main()\nbin/decompile_tokens.py"]
    main_bin --> main_fn["main()\nmain.py"]
    main_fn --> decompile_file_fn["decompile_file()\nmain.py"]
    main_code --> decompile_file_fn
    main_tok --> get_scanner["get_scanner()\nscanner.py"]
    get_scanner --> Scanner37["Scanner37\nscanners/scanner37.py"]
    get_scanner --> Scanner38["Scanner38\nscanners/scanner38.py"]
```

Sources: [pyproject.toml:48-51](), [decompyle3/bin/decompile.py:1-268](), [decompyle3/bin/decompile_code_type.py:1-219](), [decompyle3/main.py:198-271](), [decompyle3/scanner.py:533-585]()

---

### `decompyle3`

The primary command. Accepts one or more `.pyc` or `.pyo` files and writes decompiled Python source to stdout or an output file.

Entry point: `main_bin()` in [decompyle3/bin/decompile.py:87-264]()

**Basic usage:**

```
decompyle3 compiled_file.pyc
decompyle3 -h
```

**All options:**

| Flag | Short | Description |
|---|---|---|
| `--asm` | `-a` | Show disassembly after tokenization |
| `--asm++` | `-A` | Show disassembly both before and after tokenization |
| `--tree` | `-t` | Show the parse tree (before transformation) |
| `--tree++` | `-T` | Show both parse tree and final AST |
| `--grammar` | `-g` | Show grammar reduce events during parsing |
| `--linemaps` | | Emit offset-to-line-number mapping alongside source |
| `--verify` | | Verify decompilation result (`syntax` or `run`) |
| `--recurse` | `-r` | Recursively process directories |
| `--output PATH` | `-o` | Write output to file or directory |
| `--start-offset N` | | Begin decompilation at bytecode offset N (default: 0) |
| `--stop-offset N` | | Stop at bytecode offset N (default: -1, meaning no limit) |
| `--version` | | Print the version and exit |

`main_bin()` validates that the running Python is at least 3.7 [decompyle3/bin/decompile.py:104-110](), then calls `main()` from [decompyle3/main.py:275-486]() with the parsed arguments.

---

### `decompyle3-code`

Decompiles all code objects of a specific type inside a `.pyc` file, rather than doing a full top-level decompilation.

Entry point: `main()` in [decompyle3/bin/decompile_code_type.py:34-215]()

**Usage:**

```
decompyle3-code --format lambda compiled_file.pyc
decompyle3-code --format list-comprehension compiled_file.pyc
```

**`--format` choices:**

| Value | Decompilation target |
|---|---|
| `exec` | Full module (same as `decompyle3`) |
| `lambda` | Lambda function bodies (default) |
| `generator` | Generator expression bodies |
| `list-comprehension` | List comprehension bodies |
| `dict-comprehension` | Dict comprehension bodies |
| `set-comprehension` | Set comprehension bodies |
| `code-fragments` | All code fragments with offset index |

The format selection dispatches to functions in [decompyle3/code_fns.py]() such as `decompile_lambda_fns`, `decompile_generators`, etc.

---

### `decompyle3-tokenize`

Tokenizes a `.pyc` file and prints the resulting token stream to stdout, without performing full decompilation. Useful for debugging scanner behavior.

Entry point: `main()` in `decompyle3/bin/decompile_tokens.py`

The scanner subsystem is described in detail on the Scanner page [3]().

---

## Verification

The `--verify` option to `decompyle3` validates the decompiled output after it is written. Two modes are available [decompyle3/bin/decompile.py:51-56]():

| Mode | Behavior |
|---|---|
| `--verify syntax` | Parses the output with `ast.parse()` to check Python syntax validity |
| `--verify run` | Executes the output file as a subprocess and checks for a zero return code |

**Important:** `--verify syntax` uses the Python interpreter running `decompyle3` to parse the output. This is only meaningful if the bytecode version matches the interpreter version. For example, verifying Python 3.8 bytecode output while running on Python 3.7 may produce incorrect results.

The `syntax_check` function is defined at [decompyle3/main.py:57-65]().

---

## Python API

`decompyle3/__init__.py` exports three public functions [decompyle3/__init__.py:40-52]():

```python
from decompyle3.main import decompile_file
from decompyle3.semantics.pysource import code_deparse, deparse_code2str
```

**Public API entry points and their call paths:**

```mermaid
flowchart TD
    user["Caller code"]
    user --> code_deparse["code_deparse(co, out, version, ...)\nsemantics/pysource.py"]
    user --> deparse_code2str["deparse_code2str(co, out, ...)\nsemantics/pysource.py"]
    user --> decompile_file_pub["decompile_file(filename, outstream, ...)\nmain.py"]

    code_deparse --> SourceWalker["SourceWalker\nsemantics/pysource.py"]
    deparse_code2str --> code_deparse
    decompile_file_pub --> load_module["load_module()\nxdis"]
    decompile_file_pub --> decompile_fn["decompile(co, ...)\nmain.py"]
    decompile_fn --> code_deparse
    SourceWalker --> deparsed_obj["deparsed object\n(.text, .ast, .offsets)"]
```

Sources: [decompyle3/__init__.py:40-52](), [decompyle3/main.py:198-271](), [decompyle3/main.py:68-179]()

---

### `code_deparse`

Decompiles a single Python code object in memory. Defined in `decompyle3/semantics/pysource.py` and re-exported from `decompyle3/__init__.py`.

```python
from decompyle3 import code_deparse
from io import StringIO

out = StringIO()
deparsed = code_deparse(
    co,              # a Python code object
    out=out,
    version=(3, 8),  # optional; defaults to current interpreter version
    compile_mode="exec",
    debug_opts=DEFAULT_DEBUG_OPTS,
)
print(deparsed.text)  # the reconstructed source
```

Returns a `SourceWalker` instance. The `.text` attribute holds the decompiled source string.

From the test suite [pytest/test_code_deparse.py:22-29]():

```python
code = compile(expr + "\n", "<string>", compile_mode)
deparsed = code_deparse(
    code, out=out, compile_mode=orig_compile_mode, debug_opts=DEFAULT_DEBUG_OPTS
)
```

---

### `deparse_code2str`

A convenience wrapper around `code_deparse` that returns the decompiled source text as a string directly, rather than requiring the caller to read from a `StringIO` buffer.

```python
from decompyle3.semantics.pysource import deparse_code2str

text = deparse_code2str(co, out=StringIO())
```

From [pytest/test_deparse_offset.py:36-37]():

```python
deparsed_text = deparse_code2str(assign_code, out)
assert deparsed_text == "a = 1\nb = 2\nc = 3\nreturn a + b + c\n"
```

Also supports `start_offset` and `stop_offset` to decompile a sub-range of bytecode [pytest/test_deparse_offset.py:39-41]():

```python
deparsed_text = deparse_code2str(assign_code, out, start_offset=4)
assert deparsed_text == "b = 2\nc = 3\nreturn a + b + c\n"
```

---

### `decompile_file`

Reads a `.pyc` file from disk using `xdis.load_module`, then decompiles all code objects found in it. Defined at [decompyle3/main.py:198-271]().

```python
from decompyle3 import decompile_file

deparsed_objects = decompile_file("example.pyc")
```

Returns a list of deparsed objects (one per top-level code object in the file). Each object has a `.text` attribute with the decompiled source.

---

### `compile_mode` Parameter

Both `code_deparse` and `deparse_code2str` accept a `compile_mode` parameter that changes how the bytecode is parsed. The valid values are:

| Value | Meaning |
|---|---|
| `"exec"` | Full module or script (default) |
| `"eval"` | Single expression |
| `"single"` | Single interactive statement |
| `"lambda"` | Lambda expression body (decompyle3 extension; compiled with `"eval"` internally) |

The `"lambda"` mode is a decompyle3-specific compile mode. It directs the parser to use the lambda grammar rules rather than the standard statement grammar. See [pytest/test_code_deparse.py:18-28]() for how the test suite exercises these modes.

Sources: [decompyle3/__init__.py:1-52](), [decompyle3/main.py:68-179](), [decompyle3/main.py:198-271](), [pytest/test_code_deparse.py:12-128](), [pytest/test_deparse_offset.py:33-83]()

---

# Page: Project History and Lineage

# Project History and Lineage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [test/simple_source/README](test/simple_source/README)
- [test/simple_source/bug33/01_if_try_except.py](test/simple_source/bug33/01_if_try_except.py)

</details>



This page covers the origin and evolution of `decompyle3`: where it came from, what problems motivated its creation, how the approach to control-flow detection changed across four successive generations, and how it relates to its external dependencies. For details on the current architecture that resulted from this evolution, see [Architecture](#2) and the [Decompilation Pipeline](#2.1).

---

## Origins

`decompyle3` is described in [README.rst:11]() as "a reworking of uncompyle6." It exists because `uncompyle6` — itself a descendant of a lineage spanning back to Python 1.5 — has a fundamental structural problem with control-flow analysis that becomes increasingly difficult to work around as CPython's compiler grows more sophisticated.

The project's own [HISTORY.md:1-3]() points back to a shared history of more than 18 years:

> This project has history of over 18 years spanning back to Python 1.5. See the uncompyle6 history for details.

The test source directory [test/simple_source/README:12]() also records intermediate projects in the chain:

> Code and organization merged from uncompyle3, uncompyle{,2}, and pycdc

**Sources:** [README.rst:1-55](), [HISTORY.md:1-3](), [test/simple_source/README:12]()

---

## The Lineage of Python Decompilers

The following diagram traces the ancestry of `decompyle3` through its known predecessor projects.

**Diagram: Decompiler Project Lineage**

```mermaid
graph TD
    PY15["Python 1.5 era decompiler"]
    uncompyle["uncompyle"]
    uncompyle2["uncompyle2"]
    uncompyle3["uncompyle3"]
    pycdc["pycdc"]
    uncompyle6["uncompyle6\n(PyPI: uncompyle6)"]
    decompyle3["decompyle3\n(PyPI: decompyle3)\nPython 3.7–3.8 bytecode"]
    future["future project\n(dominator-based, non-public)"]

    PY15 --> uncompyle
    uncompyle --> uncompyle2
    uncompyle2 --> uncompyle3
    uncompyle3 --> uncompyle6
    pycdc --> uncompyle6
    uncompyle6 --> decompyle3
    decompyle3 --> future
```

**Sources:** [README.rst:11](), [HISTORY.md:1-3](), [test/simple_source/README:12]()

---

## The Core Problem: Control-Flow Detection

The defining technical problem in this lineage is how to reconstruct high-level control-flow structures (`if`, `while`, `for`, `try`) from flat bytecode. CPython's compiler has become progressively more aggressive about jump optimization, which invalidates assumptions made by older approaches. [README.rst:26-54]() documents four successive strategies.

### Generation 1: Pattern Matching

In early Python versions, code was generated in a template-oriented way with little optimization. Control-flow structures could be identified by scanning the instruction stream for specific patterns of opcodes. This worked well enough for Python 1.x and 2.x with minimal optimization.

**Limitation:** As CPython added jump optimizations, the same high-level construct could produce different bytecode sequences, breaking pattern-based detection.

### Generation 2: `COME_FROM` Markers

The first attempt to handle jump variation was to inject synthetic marker instructions into the token stream. A `COME_FROM` pseudo-instruction was inserted at jump targets, giving the grammar something stable to anchor patterns against.

In the current codebase, this approach is still visible in the scanner layer. The `Scanner37Base` class (in `decompyle3/scanners/`) produces these synthetic tokens, and the grammar rules in `decompyle3/parsers/` reference them. The `COME_FROM` concept appears throughout `decompyle3/parsers/parse37_base.py` and `decompyle3/parsers/parse38_base.py`.

**Limitation:** A single `COME_FROM` was insufficient to distinguish different jump contexts.

### Generation 3: Typed `COME_FROM` Markers + Grammar-Reduce Checks

To handle ambiguity, the `COME_FROM` concept was specialized. `COME_FROM_LOOP` and `COME_FROM_WITH` variants were added to mark different jump contexts explicitly. Additionally, checks at grammar-reduce time were introduced to validate that jump offsets actually match supposed `COME_FROM` targets.

In the current codebase, this is reflected in:
- The `reduce_check_table` on `Python38BaseParser` (documented in [4.3](#4.3))
- Grammar rules that reference `COME_FROM_LOOP` and `COME_FROM_WITH` tokens
- The rewriting and refactoring of the grammar that characterizes `decompyle3` relative to `uncompyle6`

The README describes this approach as "complicated, not robust, has greatly slowed down deparsing and is not really tenable" — motivating the next generation.

**Sources:** [README.rst:26-54]()

### Generation 4: Dominator Analysis (In Progress)

The correct solution, as stated in [README.rst:47-48](), requires computing dominators and reverse-dominators over the control-flow graph:

> Control flow needs to be addressed by using dominators and reverse-dominators, which the `python-control-flow` project can give.

This work is described as ongoing in a separate non-public project. The `python-control-flow` library exists at `https://github.com/rocky/python-control-flow` and represents the planned architectural foundation for a future generation of this toolchain.

**Sources:** [README.rst:44-54]()

---

## Summary: Four Generations of Control-Flow Detection

| Generation | Strategy | Mechanism | Status |
|---|---|---|---|
| 1 | Pattern matching | Scan raw opcode sequences | Used in early uncompyle; obsolete |
| 2 | `COME_FROM` markers | Inject synthetic tokens at jump targets | Inherited from uncompyle6; still present |
| 3 | Typed markers + reduce checks | `COME_FROM_LOOP`, `COME_FROM_WITH`; grammar-reduce validation | Current approach in decompyle3 |
| 4 | Dominator analysis | Control-flow graph via `python-control-flow` | In development, non-public |

---

## Relationship to External Dependencies

`decompyle3` depends on three external libraries that were developed alongside it and are closely related in authorship and purpose.

**Diagram: Dependency Relationships**

```mermaid
graph TD
    subgraph "decompyle3 core"
        scanner["decompyle3/scanners/\nScanner37Base, Scanner38, ..."]
        parsers["decompyle3/parsers/\nPython37Parser, Python38Parser"]
        semantics["decompyle3/semantics/\nSourceWalker, TreeTransform"]
    end

    subgraph "python-xdis"
        xdis_co["Code object reader\n(load_module, iscode)"]
        xdis_dis["Cross-version disassembler\n(get_instructions_bytes)"]
    end

    subgraph "spark-parser"
        earley["GenericASTTraversal\nEarley parser engine"]
        grammar["Grammar rule management\n(addRule, check_sets)"]
    end

    subgraph "python-control-flow (future)"
        dominator["Dominator tree\nReverse-dominator tree"]
        cfg["Control-flow graph"]
    end

    scanner -->|"reads bytecode via"| xdis_co
    scanner -->|"iterates instructions via"| xdis_dis
    parsers -->|"grammar engine from"| earley
    parsers -->|"rule management from"| grammar
    semantics -->|"tree traversal from"| earley
    scanner -.->|"planned replacement"| dominator
    scanner -.->|"planned replacement"| cfg
```

**Sources:** [README.rst:180-182](), [requirements.txt:7]()

### `python-xdis`

- **PyPI name:** `xdis`
- **Role:** Provides cross-version bytecode reading. The scanner layer uses it to load `.pyc` files and iterate over instructions regardless of which Python version produced the bytecode.
- **Boundary:** Everything above the scanner (parsers, semantics) operates on `Token` objects produced by the scanner; `xdis` is not visible above that layer.
- **Minimum version:** `xdis>=6.0.4` as specified in [requirements.txt:7]()

### `spark-parser`

- **PyPI name:** `spark_parser`
- **Role:** Provides the Earley parsing engine and the `GenericASTTraversal` base class. `PythonBaseParser` inherits from spark-parser's grammar management infrastructure. `SourceWalker` inherits from `GenericASTTraversal` to walk the syntax tree.
- **Boundary:** `spark-parser` owns the parsing algorithm; `decompyle3` contributes the grammar rules and semantic actions.

### `python-control-flow`

- **Role:** Planned future dependency for dominator-based control-flow analysis.
- **Current status:** Not yet integrated into `decompyle3`. Referenced in [README.rst:47-48]() as the path forward beyond the current `COME_FROM`-based approach.

---

## Relationship to `unpyc37`

The README mentions `unpyc37` as a related but independent tool. It uses a different decompilation technique — walking instructions and building strings from the stack — rather than the grammar-based approach used here. Because they work differently, bugs in one are often absent from the other, making `unpyc37` useful for cross-verification. See [README.rst:179]().

---

## Why `decompyle3` Exists Separately from `uncompyle6`

`decompyle3` is not a drop-in replacement for `uncompyle6`. The split was made deliberately:

- `uncompyle6` continues to handle Python bytecode **older than 3.7**. For Python 2.x through 3.6, `uncompyle6` remains the appropriate tool.
- `decompyle3` targets **Python 3.7 and 3.8** bytecode specifically, and runs on Python 3.7 or 3.8 interpreters.
- The grammar was rewritten from scratch for `decompyle3` to address the control-flow ambiguity problems that accumulated in `uncompyle6`.

This boundary is stated directly in [README.rst:19-21]():

> It accepts bytecodes from Python version 3.7 on. For decompilation of older Python bytecode, see uncompyle6.

**Sources:** [README.rst:18-22](), [README.rst:59-62]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/parsers/main.py](decompyle3/parsers/main.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize.py](decompyle3/semantics/customize.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/simple_source/bug_pypy37/01_callback.py](test/simple_source/bug_pypy37/01_callback.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests3.sh](test/stdlib/runtests3.sh)

</details>



This page describes the top-level structure of `python-decompyle3`: the three phases of decompilation, the key classes that implement each phase, and the external dependencies that define each phase boundary. Coordination between phases is handled by `decompyle3/main.py`.

For a step-by-step trace of how data flows through the full pipeline from `.pyc` to source text, see the [Decompilation Pipeline](#2.1). For scanner internals, see [Scanner](#3). For parser internals, see [Parser](#4). For semantic layer internals, see [Semantic Layer](#5).

---

## Phases at a Glance

Decompilation proceeds in three sequential phases:

| Phase | Input | Output | Key Class | External Dependency |
|---|---|---|---|---|
| **Scan** | Python code object (`co`) | Token list + `customize` dict | `Scanner37Base` / `Scanner38` | `xdis` |
| **Parse** | Token list + `customize` dict | `SyntaxTree` (raw) | `Python37Parser` / `Python38Parser` | `spark-parser` |
| **Generate** | `SyntaxTree` (transformed) | Python source text (`StringIO`) | `SourceWalker` | — |

Between the parse and generate phases, two internal sub-steps run:

- **Validation** — `checker()` in `decompyle3/semantics/check_ast.py` rejects trees with structural errors (e.g., `break` outside a loop).
- **Transformation** — `TreeTransform` in `decompyle3/semantics/transform.py` simplifies the raw parse tree before `SourceWalker` traverses it.

---

## Subsystem Map

The following diagram maps each subsystem to its primary source files and external library boundary.

**Diagram: Subsystems and file locations**

```mermaid
graph TD
    subgraph "CLI (decompyle3/bin/)"
        bin1["decompile.py"]
        bin2["decompile_code_type.py"]
        bin3["decompile_tokens.py"]
    end

    subgraph "Orchestration"
        main["decompyle3/main.py\ndecompile()\ndecompile_file()"]
    end

    subgraph "Phase 1: Scan"
        scanner_mod["decompyle3/scanner.py\nScanner (ABC)\nCode\nget_scanner()"]
        scanner37b["decompyle3/scanners/scanner37base.py\nScanner37Base.ingest()"]
        scanner38["decompyle3/scanners/scanner38.py\nScanner38"]
        tok["decompyle3/scanners/tok.py\nToken\nNoneToken"]
    end

    subgraph "Phase 2: Parse"
        parsers_main["decompyle3/parsers/main.py\nget_python_parser()\npython_parser()"]
        parse_heads["decompyle3/parsers/parse_heads.py\nPythonBaseParser\nPythonParserLambda"]
        p37["decompyle3/parsers/p37/\nPython37BaseParser\nPython37Parser"]
        p38["decompyle3/parsers/p38/\nPython38BaseParser\nPython38Parser"]
        treenode["decompyle3/parsers/treenode.py\nSyntaxTree"]
    end

    subgraph "Phase 3: Generate"
        pysource["decompyle3/semantics/pysource.py\nSourceWalker\ncode_deparse()"]
        transform["decompyle3/semantics/transform.py\nTreeTransform"]
        n_actions["decompyle3/semantics/n_actions.py\nNonterminalActions"]
        gencomp["decompyle3/semantics/gencomp.py\nComprehensionMixin"]
        consts["decompyle3/semantics/consts.py\nTABLE_DIRECT\nTABLE_R\nPRECEDENCE"]
        custom["decompyle3/semantics/customize37.py\ncustomize_for_version37()"]
        custom38["decompyle3/semantics/customize38.py\ncustomize_for_version38()"]
        check["decompyle3/semantics/check_ast.py\nchecker()"]
    end

    subgraph "External Dependencies"
        xdis["xdis\nBytecode reading\nInstruction objects"]
        spark["spark-parser\nGenericASTTraversal\nEarley engine"]
    end

    bin1 --> main
    bin2 --> pysource
    bin3 --> scanner_mod
    main --> scanner_mod
    main --> pysource
    scanner_mod --> scanner37b
    scanner_mod --> scanner38
    scanner37b --> tok
    scanner38 --> tok
    scanner_mod --> xdis
    parsers_main --> p37
    parsers_main --> p38
    p37 --> parse_heads
    p38 --> p37
    parse_heads --> spark
    pysource --> parsers_main
    pysource --> transform
    pysource --> n_actions
    pysource --> gencomp
    pysource --> consts
    pysource --> check
    pysource --> custom
    pysource --> custom38
```

Sources: [decompyle3/main.py:1-200](), [decompyle3/scanner.py:1-120](), [decompyle3/scanners/scanner37base.py:1-90](), [decompyle3/scanners/scanner38.py:1-50](), [decompyle3/parsers/main.py:1-50](), [decompyle3/semantics/pysource.py:132-312](), [decompyle3/semantics/transform.py:93-145](), [decompyle3/semantics/consts.py:182-240]()

---

## External Dependencies

Two libraries define the boundaries between phases.

### xdis

`xdis` provides the raw bytecode-reading layer. The `Scanner` base class in `decompyle3/scanner.py` imports `xdis.Bytecode` and calls `build_instructions()` to turn a Python code object into a list of `xdis.Instruction` objects. The scanner then processes those into `decompyle3` `Token` objects.

The `Scanner` class at [decompyle3/scanner.py:83-107]() loads the appropriate `xdis.opcodes.opcode_NN` module for the target Python version and stores it as `self.opc`, which is used throughout the scan phase for opcode classification.

### spark-parser

`spark-parser` provides the Earley parsing engine and the base traversal class. Two imports from `spark_parser` appear everywhere:

- `GenericASTTraversal` — base class for both `SourceWalker` ([decompyle3/semantics/pysource.py:196]()) and `TreeTransform` ([decompyle3/semantics/transform.py:93]()).
- The Earley parser engine — inherited by `PythonBaseParser` through `parse_heads.py`, which all version-specific parsers extend.

---

## Orchestration: `main.py`

`decompyle3/main.py` contains the two primary entry points:

| Function | Purpose |
|---|---|
| `decompile(co, ...)` | Accepts a code object; calls `code_deparse()` or `deparse_code_with_map()` |
| `decompile_file(filename, ...)` | Loads a `.pyc` via `xdis.load_module`, then calls `decompile()` |

The `decompile()` function at [decompyle3/main.py:68-179]() writes a header comment block and then delegates to `code_deparse()` from `decompyle3/semantics/pysource.py`. It does not directly call the scanner or parser — those are invoked inside `SourceWalker.__init__` and `SourceWalker.build_ast()`.

**Diagram: Call sequence from `decompile_file` to source output**

```mermaid
sequenceDiagram
    participant "CLI (decompile.py)" as cli
    participant "main.decompile_file()" as dmf
    participant "main.decompile()" as dm
    participant "pysource.code_deparse()" as cd
    participant "SourceWalker.__init__()" as sw_init
    participant "get_python_parser()" as gpp
    participant "Scanner37Base.ingest()" as ingest
    participant "SourceWalker.build_ast()" as build
    participant "python_parser.parse()" as parse
    participant "TreeTransform.transform()" as transform
    participant "SourceWalker.gen_source()" as gen

    cli ->> dmf: decompile_file(filename)
    dmf ->> dm: decompile(co, ...)
    dm ->> cd: code_deparse(co, out, version, ...)
    cd ->> sw_init: SourceWalker(version, out, scanner, ...)
    sw_init ->> gpp: get_python_parser(version, compile_mode)
    cd ->> ingest: scanner.ingest(co)
    ingest -->> cd: tokens, customize
    cd ->> build: build_ast(tokens, customize, code)
    build ->> parse: python_parser.parse(p, tokens, customize)
    parse -->> build: raw SyntaxTree
    build ->> transform: treeTransform.transform(parse_tree, code)
    transform -->> build: transformed SyntaxTree
    build -->> cd: transformed SyntaxTree
    cd ->> gen: gen_source(tree, name, customize)
    gen -->> cd: source text written to out
```

Sources: [decompyle3/main.py:68-179](), [decompyle3/semantics/pysource.py:998-1100](), [decompyle3/semantics/pysource.py:205-311]()

---

## Phase 1: Scan

The scanner converts a Python code object into a flat list of `Token` objects and a `customize` dictionary.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `Scanner` | `decompyle3/scanner.py` | Abstract base; loads `xdis.opcodes`, provides `build_instructions()` |
| `Scanner37Base` | `decompyle3/scanners/scanner37base.py` | Implements `ingest()`; adds `COME_FROM` tokens; classifies `LOAD_CONST` variants |
| `Scanner37` | `decompyle3/scanners/scanner37.py` | Concrete class for Python 3.7 |
| `Scanner38` | `decompyle3/scanners/scanner38.py` | Extends `Scanner37` for Python 3.8 opcode differences |
| `Token` | `decompyle3/scanners/tok.py` | Represents one instruction; has `kind`, `attr`, `pattr`, `offset` fields |
| `Code` | `decompyle3/scanner.py` | Wraps a code object; stores `_tokens` and `_customize` after calling `ingest()` |

The `customize` dict maps opcode-variant names (e.g., `CALL_FUNCTION_3`) to argument counts. It is passed through the pipeline and used by both parsers and semantic handlers to add rules and table entries dynamically.

`Scanner37Base.ingest()` at [decompyle3/scanners/scanner37base.py:268-550]() performs several transformations:
- Renames `LOAD_CONST` to `LOAD_LAMBDA`, `LOAD_GENEXPR`, `LOAD_DICTCOMP`, etc. based on the type of constant loaded.
- Inserts synthetic `COME_FROM` and `COME_FROM_LOOP` tokens at jump targets to assist grammar matching.
- Appends argument counts to variable-argument opcodes (e.g., `BUILD_LIST_3`).
- Removes `EXTENDED_ARG` instructions (with one exception noted in the code).

---

## Phase 2: Parse

The parser converts the token list into a `SyntaxTree` using an Earley algorithm provided by `spark-parser`.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `PythonBaseParser` | `decompyle3/parsers/parse_heads.py` | Manages grammar rules; `addRule()`, `add_unique_rule()`, `check_sets()` |
| `Python37BaseParser` | `decompyle3/parsers/p37/base.py` | Defines static grammar rules; implements `customize_grammar_rules37()` |
| `Python37LambdaParser` | `decompyle3/parsers/p37/lambda_expr.py` | Adds lambda-mode grammar rules |
| `Python37Parser` | `decompyle3/parsers/p37/full.py` | Full statement grammar; `start_symbol = "stmts"` |
| `Python38Parser` | `decompyle3/parsers/p38/full.py` | Extends `Python37Parser` for 3.8 differences |
| `SyntaxTree` | `decompyle3/parsers/treenode.py` | Node type used throughout parse and semantic phases |

Grammar rules are defined in two ways:

1. **Static** — `p_*` methods on parser classes containing docstring BNF rules (e.g., `p_stmt`, `p_for_loop` in [decompyle3/parsers/p37/full.py:115-188]()).
2. **Dynamic** — `customize_grammar_rules37()` in [decompyle3/parsers/p37/base.py:130-450]() iterates over the token list and adds rules for opcodes whose argument counts vary (e.g., one rule per distinct `CALL_FUNCTION_n`).

`get_python_parser()` in `decompyle3/parsers/main.py` selects and instantiates the correct parser class for the given version and `compile_mode` (`exec`, `lambda`, or `single`).

---

## Phase 3: Generate Source

The semantic layer converts the transformed `SyntaxTree` into Python source text.

**Key classes:**

| Class | File | Role |
|---|---|---|
| `SourceWalker` | `decompyle3/semantics/pysource.py` | Main traversal class; coordinates all sub-components |
| `NonterminalActions` | `decompyle3/semantics/n_actions.py` | Mixin providing `n_*` handler methods for complex nodes |
| `ComprehensionMixin` | `decompyle3/semantics/gencomp.py` | Mixin for list/set/dict comprehensions and generator expressions |
| `TreeTransform` | `decompyle3/semantics/transform.py` | Pre-traversal pass that simplifies the raw parse tree |
| `checker` | `decompyle3/semantics/check_ast.py` | Validates tree before transformation (break/continue placement, etc.) |

`SourceWalker` inherits from all three of `GenericASTTraversal`, `NonterminalActions`, and `ComprehensionMixin` ([decompyle3/semantics/pysource.py:196]()). It holds a `TreeTransform` instance as `self.treeTransform` ([decompyle3/semantics/pysource.py:258-262]()).

**Output dispatch** follows two paths:

- **`TABLE_DIRECT`** — A dict in `decompyle3/semantics/consts.py` mapping nonterminal names to printf-style format strings. `SourceWalker.default()` looks up a node's kind in this table and calls `template_engine()` to expand it ([decompyle3/semantics/pysource.py:793-804]()).
- **`n_*` methods** — When a nonterminal requires logic that cannot be expressed as a format string, a method named `n_<nonterminal>` on `NonterminalActions` or `SourceWalker` is called instead.

Version-specific additions to `TABLE_DIRECT` and custom `n_*` handlers are injected at construction time by `customize_for_version()` ([decompyle3/semantics/pysource.py:310]()) which chains calls to `customize_for_version3()`, `customize_for_version37()`, and `customize_for_version38()`.

**Diagram: `SourceWalker` class composition and data routing**

```mermaid
classDiagram
    class "GenericASTTraversal" {
        +preorder(node)
        +prune()
    }
    class "NonterminalActions" {
        +n_assign()
        +n_classdef()
        +n_return()
        +n_LOAD_CONST()
        +n_mkfunc()
    }
    class "ComprehensionMixin" {
        +closure_walk()
        +comprehension_walk()
        +n_set_comp()
        +n_genexpr()
    }
    class "SourceWalker" {
        +version: tuple
        +prec: int
        +indent: str
        +compile_mode: str
        +treeTransform: TreeTransform
        +p: Python37Parser or Python38Parser
        +scanner: Scanner37Base or Scanner38
        +build_ast(tokens, customize, code)
        +gen_source(tree, name, customize)
        +traverse(node)
        +template_engine(entry, startnode)
        +default(node)
        +customize(customize)
        +_get_mapping(node)
    }
    class "TreeTransform" {
        +transform(parse_tree, code, println)
        +n_ifstmt()
        +n_mkfunc()
        +n_ifelsestmt()
        +strip_pseudo_ops()
        +preorder(node)
    }
    class "TABLE_DIRECT" {
        Dict nonterminal_name to format_string
    }
    class "TABLE_R" {
        Dict nonterminal_name to format_string
    }

    "GenericASTTraversal" <|-- "SourceWalker"
    "NonterminalActions" <|-- "SourceWalker"
    "ComprehensionMixin" <|-- "SourceWalker"
    "SourceWalker" --> "TreeTransform" : treeTransform
    "SourceWalker" --> "TABLE_DIRECT" : default() lookups
    "SourceWalker" --> "TABLE_R" : customize() lookups
```

Sources: [decompyle3/semantics/pysource.py:196-312](), [decompyle3/semantics/transform.py:93-145](), [decompyle3/semantics/consts.py:182-240](), [decompyle3/semantics/customize37.py:48-430]()

---

## Version Support Matrix

The scanner and parser are both organized in version-specific inheritance chains.

| Version | Scanner Class | Parser Class | Notes |
|---|---|---|---|
| 3.7 | `Scanner37` (via `Scanner37Base`) | `Python37Parser` | Baseline for this codebase |
| 3.8 | `Scanner38` | `Python38Parser` | Adds walrus operator, changes to exception handling |
| PyPy 3.8 | `Scanner38` with `is_pypy=True` | `Python38Parser` | Adds `CALL_METHOD_KW` handling in semantic layer |

The `PYTHON_VERSIONS` frozenset in [decompyle3/scanner.py:50]() limits accepted versions to `{(3, 7), (3, 8)}`.

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/parsers/main.py](decompyle3/parsers/main.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize.py](decompyle3/semantics/customize.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)
- [test/simple_source/bug_pypy37/01_callback.py](test/simple_source/bug_pypy37/01_callback.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests3.sh](test/stdlib/runtests3.sh)

</details>



## Purpose and Scope

This page traces the complete data path that transforms a `.pyc` bytecode file into reconstructed Python source text. It covers every stage — code object ingestion, token production, grammar-based parsing, AST validation, structural simplification, and source emission — and identifies the precise class or function responsible for each transition.

This page focuses on the *mechanics of data flow*. For the Scanner subsystem in depth, see [Scanner](#3). For parser grammar rules, see [Parser](#4). For the semantic layer and `SourceWalker`, see [Semantic Layer](#5).

---

## Pipeline Overview

### Summary of Stages

| Stage | Input | Output | Key Entry Point | File |
|---|---|---|---|---|
| 1. Ingestion | `.pyc` path | code object (`co`) | `load_module()` (xdis) | external |
| 2. Scanning | code object | `list[Token]`, `customize` dict | `Scanner37Base.ingest()` | `decompyle3/scanners/scanner37base.py` |
| 3. Parsing | `list[Token]`, `customize` | raw `SyntaxTree` | `python_parser.parse()` | `decompyle3/parsers/main.py` |
| 4. Validation | raw `SyntaxTree` | validated `SyntaxTree` | `checker()` | `decompyle3/semantics/check_ast.py` |
| 5. Transformation | validated `SyntaxTree` | transformed `SyntaxTree` | `TreeTransform.transform()` | `decompyle3/semantics/transform.py` |
| 6. Emission | transformed `SyntaxTree` | Python source `str` | `SourceWalker.gen_source()` | `decompyle3/semantics/pysource.py` |

### End-to-End Data Flow

**Diagram: Decompilation Pipeline — Code Entity View**

```mermaid
flowchart TD
    PYC[".pyc file"]
    LOADMOD["load_module() via xdis"]
    CO["code object (co)"]
    CODEWRAP["Code.__init__(co, scanner)\ndecompyle3/scanner.py"]
    INGEST["Scanner37Base.ingest(co)\nscanner37base.py"]
    TOKENS["list[Token]\n(kind, attr, pattr, offset)"]
    CUSTOMIZE["customize dict\n{opname: argc}"]
    GETPARSER["get_python_parser(version, compile_mode)\nparsers/main.py"]
    PARSER["Python37Parser / Python38Parser\nparsers/p37/full.py, parsers/p38/full.py"]
    CUSTOMRULES["customize_grammar_rules37/38(tokens, customize)\nparsers/p37/base.py"]
    PARSE["python_parser.parse(p, tokens, customize)\nparsers/main.py"]
    RAWTREE["raw SyntaxTree\nparsers/treenode.py"]
    CHECKER["checker(ast, tokens)\nsemantics/check_ast.py"]
    TRANSFORM["TreeTransform.transform(parse_tree, code)\nsemantics/transform.py"]
    XFTREE["transformed SyntaxTree"]
    CUSTVER["customize_for_version(self, impl, version)\nsemantics/customize.py"]
    WALKER["SourceWalker\nsemantics/pysource.py"]
    BUILDAST["SourceWalker.build_ast(tokens, customize, code)"]
    GENSOURCE["SourceWalker.gen_source(tree, name, customize)"]
    TRAVERSE["SourceWalker.traverse(node)"]
    TMPL["template_engine(entry, startnode)"]
    OUT["Python source text (StringIO)"]

    PYC --> LOADMOD --> CO
    CO --> CODEWRAP --> INGEST
    INGEST --> TOKENS
    INGEST --> CUSTOMIZE
    TOKENS --> GETPARSER --> PARSER
    TOKENS --> CUSTOMRULES
    CUSTOMIZE --> CUSTOMRULES
    CUSTOMRULES --> PARSER
    TOKENS --> PARSE
    CUSTOMIZE --> PARSE
    PARSER --> PARSE
    PARSE --> RAWTREE
    RAWTREE --> CHECKER
    CHECKER --> TRANSFORM
    TRANSFORM --> XFTREE
    CUSTVER --> WALKER
    WALKER --> BUILDAST
    XFTREE --> GENSOURCE
    BUILDAST --> GENSOURCE
    GENSOURCE --> TRAVERSE
    TRAVERSE --> TMPL --> OUT
```

Sources: [decompyle3/main.py:68-179](), [decompyle3/scanner.py:64-81](), [decompyle3/scanners/scanner37base.py:268-300](), [decompyle3/semantics/pysource.py:196-311](), [decompyle3/semantics/pysource.py:998-1100]()

---

## Stage 1: Code Object Ingestion

The pipeline starts when `decompile()` in [decompyle3/main.py:68-86]() receives a code object `co`. For `.pyc` files, the caller uses xdis's `load_module()` to deserialize the file into a code object before calling `decompile()`.

The `Code` wrapper class in [decompyle3/scanner.py:64-81]() bundles the raw code object with the scanner output. Its `__init__` immediately triggers scanning:

```python
self._tokens, self._customize = scanner.ingest(co, classname, show_asm=show_asm)
```

This is the boundary between xdis (bytecode reading) and decompyle3's internal representation.

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/main.py:68-86]()

---

## Stage 2: Scanning — `Scanner37Base.ingest()`

`Scanner37Base.ingest()` in [decompyle3/scanners/scanner37base.py:268-600+]() takes a code object and produces two outputs: a list of `Token` objects and a `customize` dict.

### Token Production

Each CPython bytecode instruction is transformed into a `Token` (defined in [decompyle3/scanners/tok.py]()). The scanner performs several classification passes during `ingest()`:

| Transformation | Example |
|---|---|
| `LOAD_CONST` of a lambda code object → `LOAD_LAMBDA` | Distinguishes lambdas from general constants |
| `LOAD_CONST` of a genexpr → `LOAD_GENEXPR` | Comprehension disambiguation |
| `LOAD_CONST` of a dictcomp → `LOAD_DICTCOMP` | Comprehension disambiguation |
| `CALL_FUNCTION_n` / `MAKE_FUNCTION_n` → name suffixed with arg count | Grammar rule parameterization |
| `LOAD_GLOBAL AssertionError` before `RAISE_VARARGS` → `LOAD_ASSERT` | Assert vs. raise detection |
| Synthetic `COME_FROM` tokens inserted at jump targets | Control-flow graph reconstruction |
| `EXTENDED_ARG` instructions removed (mostly) | Parser simplification |

`COME_FROM` tokens are the primary mechanism for control-flow recovery. For each offset that is the target of a jump, a `COME_FROM` (or `COME_FROM_LOOP`, `COME_FROM_EXCEPT`, etc.) token is injected immediately before the instruction at that offset. The specific variant is derived from the opname of the originating instruction (e.g., `SETUP_LOOP` → `COME_FROM_LOOP`). See [decompyle3/scanners/scanner37base.py:411-448]().

### The Customize Dict

The `customize` dict is populated during `ingest()` with entries like `{"CALL_FUNCTION_3": 3, "MAKE_FUNCTION_1": 1}`. Each key is an opcode name (with argument count suffix) that was encountered in the bytecode. The parser's `customize_grammar_rules()` method reads this dict to add grammar productions that are specific to the opcodes actually present in the current code object. This avoids a combinatorial explosion of grammar rules in the static grammar definition.

**Diagram: ingest() — Token Stream Production**

```mermaid
flowchart TD
    CO["code object"]
    BINSTR["xdis Bytecode\nbuild_instructions(co)"]
    INSTS["self.insts: list[Instruction]"]
    ASSERTSCAN["assert detection pass\nload_asserts set"]
    EXTARG["EXTENDED_ARG removal pass"]
    JUMPTGT["find_jump_targets()\njump_targets dict"]
    TOKLOOP["main token loop"]
    CF["inject COME_FROM tokens\nat jump target offsets"]
    CLASSIFY["classify LOAD_CONST:\nLOAD_LAMBDA / LOAD_GENEXPR\nLOAD_DICTCOMP / LOAD_SETCOMP\nLOAD_CODE / LOAD_STR"]
    SUFFIX["suffix variable-arg opcodes:\nCALL_FUNCTION_n\nMAKE_FUNCTION_n\nBUILD_LIST_n"]
    CUSTOMFILL["populate customize dict"]
    TOKOUT["list[Token]"]
    CUSTOUT["customize dict"]

    CO --> BINSTR --> INSTS
    INSTS --> ASSERTSCAN
    INSTS --> EXTARG
    INSTS --> JUMPTGT
    ASSERTSCAN --> TOKLOOP
    EXTARG --> TOKLOOP
    JUMPTGT --> TOKLOOP
    TOKLOOP --> CF
    TOKLOOP --> CLASSIFY
    TOKLOOP --> SUFFIX
    TOKLOOP --> CUSTOMFILL
    CF --> TOKOUT
    CLASSIFY --> TOKOUT
    SUFFIX --> TOKOUT
    CUSTOMFILL --> CUSTOUT
```

Sources: [decompyle3/scanners/scanner37base.py:268-600](), [decompyle3/scanners/scanner38.py:46-150](), [decompyle3/scanners/tok.py]()

---

## Stage 3: Parser Selection and Parsing

### `get_python_parser()`

`get_python_parser()` in [decompyle3/parsers/main.py]() selects the correct parser class based on the bytecode version tuple and `compile_mode`:

| Version | `compile_mode` | Parser class |
|---|---|---|
| `(3, 7)` | `"exec"` or `"single"` | `Python37Parser` |
| `(3, 7)` | `"lambda"` | `Python37LambdaParser` |
| `(3, 8)` | `"exec"` or `"single"` | `Python38Parser` |
| `(3, 8)` | `"lambda"` | `Python38LambdaParser` |

Parsers are cached to avoid recompiling grammar tables on each call.

### Grammar Customization at Parse Time

Before parsing, `parser.customize_grammar_rules()` scans the token list and the `customize` dict to dynamically add production rules. For example, if `"CALL_FUNCTION_3"` appears in `customize`, a rule like `call ::= expr expr expr expr CALL_FUNCTION_3` is added. This is implemented in `customize_grammar_rules37()` in [decompyle3/parsers/p37/base.py:130-500+]().

The underlying parsing engine is spark-parser's Earley algorithm. All static grammar rules are defined in `p_*` methods on the parser classes; dynamic rules are injected via `add_unique_rule()` / `addRule()`.

### SyntaxTree Output

`python_parser.parse()` in [decompyle3/parsers/main.py]() calls the parser's `parse()` method (from spark-parser). The result is a `SyntaxTree` (defined in [decompyle3/parsers/treenode.py]()) rooted at the grammar's start symbol (`"stmts"` for `exec` mode, `"lambda_start"` for lambda mode).

Sources: [decompyle3/parsers/main.py](), [decompyle3/parsers/p37/base.py:130-500](), [decompyle3/parsers/p37/full.py:24-50]()

---

## Stage 4: AST Validation — `checker()`

`checker()` in `decompyle3/semantics/check_ast.py` performs a post-parse structural validation pass on the raw `SyntaxTree`. Its primary responsibility is to verify that `break` and `continue` statements only appear inside loops. If the tree fails this check, a `SourceWalkerError` is raised before any source text is emitted.

This pass is invoked inside `SourceWalker.build_ast()` [decompyle3/semantics/pysource.py:998-1100]() immediately after the raw parse tree is produced.

Sources: [decompyle3/semantics/pysource.py:998-1100]()

---

## Stage 5: Tree Transformation — `TreeTransform`

`TreeTransform` in [decompyle3/semantics/transform.py:93-500+]() is an independent `GenericASTTraversal` pass. It runs *before* `SourceWalker` and restructures the raw parse tree to simplify source generation. It does not produce source text; it produces a cleaner `SyntaxTree`.

### Structural Simplifications

| Method | Transformation |
|---|---|
| `n_ifstmt()` | Recognizes `if testtrue: raise AssertionError(...)` → rewrites to `assert` / `assert2` node |
| `n_ifelsestmt()` | Detects `if ... else: if ...` patterns → rewrites to `ifelifstmt` / `elifstmt` |
| `n_mkfunc()` | Extracts docstring from code constants → inserts `docstring` child node into `mkfunc` |
| `n_await_expr()` | Collapses `await(await expr)` double-wrapping |
| `strip_pseudo_ops()` | Removes bookkeeping nodes listed in `STRIPPED_NODES` (e.g., `_come_froms`, `come_froms`) |

The `STRIPPED_NODES` tuple in [decompyle3/semantics/transform.py:30-71]() lists all nonterminal names that are structural artifacts of the grammar (primarily COME_FROM-related markers) and should not appear in the final AST.

`TreeTransform.preorder()` in [decompyle3/semantics/transform.py:116-143]() drives the traversal. For each node, it:
1. Checks for a `n_<kind>` method and calls it if present.
2. If the node's kind is in `STRIPPED_NODES`, calls `strip_pseudo_ops()` instead of recursing.
3. Otherwise, recurses into children.

Each `n_*` method returns either the original node (unmodified) or a new `SyntaxTree` node with a `transformed_by` attribute set to the method name, enabling debug traces.

**Diagram: TreeTransform Pass**

```mermaid
flowchart TD
    RAWTREE["raw SyntaxTree\n(from parser)"]
    PREORDER["TreeTransform.preorder(node)\ntransform.py"]
    NMETH{"n_kind() method\nexists?"}
    CALLNMETH["call n_kind(node)\ne.g. n_ifstmt, n_mkfunc\nn_ifelsestmt, n_await_expr"]
    STRIPPED{"node.kind in\nSTRIPPED_NODES?"}
    STRIPOPS["strip_pseudo_ops(node)\nremove COME_FROM markers\n_come_froms, come_froms"]
    RECURSE["recurse into children"]
    XFTREE["transformed SyntaxTree\n(returned to build_ast)"]

    RAWTREE --> PREORDER
    PREORDER --> NMETH
    NMETH -- yes --> CALLNMETH --> STRIPPED
    NMETH -- no --> STRIPPED
    STRIPPED -- yes --> STRIPOPS --> XFTREE
    STRIPPED -- no --> RECURSE --> XFTREE
```

Sources: [decompyle3/semantics/transform.py:93-500]()

---

## Stage 6: Source Emission — `SourceWalker`

`SourceWalker` in [decompyle3/semantics/pysource.py:196-1200+]() is the final stage. It inherits from three bases:

| Base | Role |
|---|---|
| `GenericASTTraversal` (spark-parser) | Tree traversal engine; `preorder()` dispatch |
| `NonterminalActions` | `n_*` handler methods for complex nodes (assign, classdef, return, etc.) |
| `ComprehensionMixin` | Specialized walkers for list/set/dict comprehensions and generator expressions |

### `build_ast()` — Central Coordinator

`build_ast()` in [decompyle3/semantics/pysource.py:998-1100]() bridges the scanning/parsing stages with the semantic stage. It is called with the token list and customize dict from the `Code` object.

**Diagram: build_ast() Control Flow**

```mermaid
flowchart TD
    ENTER["build_ast(tokens, customize, code, is_lambda)"]
    LAMBDACHECK{"is_lambda?"}
    LAMBDATOK["mutate tokens:\nRETURN_VALUE → RETURN_VALUE_LAMBDA\nappend LAMBDA_MARKER\nuse self.p_lambda parser"]
    HIDECHECK{"hide_internal and\nends with RETURN_VALUE_LAMBDA?"}
    TRIMRETURN["remove implicit 'return None'\nat end of module-level code"]
    PARSE["python_parser.parse(p, tokens, customize, is_lambda)\nparsers/main.py"]
    CHECKER["checker(ast, tokens)\ncheck_ast.py"]
    TRANSFORM["self.treeTransform.transform(parse_tree, code, self.println)\ntransform.py"]
    RETURN["return transformed SyntaxTree"]

    ENTER --> LAMBDACHECK
    LAMBDACHECK -- yes --> LAMBDATOK --> PARSE
    LAMBDACHECK -- no --> HIDECHECK
    HIDECHECK -- yes --> TRIMRETURN --> PARSE
    HIDECHECK -- no --> PARSE
    PARSE --> CHECKER --> TRANSFORM --> RETURN
```

Sources: [decompyle3/semantics/pysource.py:998-1100]()

### `gen_source()` and `traverse()`

`gen_source()` [decompyle3/semantics/pysource.py:963-996]() is the top-level source generation entry point. It calls `self.customize(customize)` (which populates `TABLE_R` with per-opcode format entries) and then calls `self.traverse(tree)`. 

`traverse()` [decompyle3/semantics/pysource.py:421-439]() pushes a new parameter frame (with a fresh `StringIO` output buffer), calls `preorder(node)`, and returns the accumulated string. This makes it safe to call recursively for nested constructs like function bodies and class bodies.

### `template_engine()` and `default()`

When `preorder()` dispatches to a node that has no dedicated `n_*` method, `default()` [decompyle3/semantics/pysource.py:793-804]() is called. It looks up the node's kind in `TABLE_DIRECT` (or `TABLE_R` for certain opcodes via `_get_mapping()`), then calls `template_engine()` with the format entry.

`template_engine()` [decompyle3/semantics/pysource.py:616-791]() interprets a printf-style format string. Key format specifiers:

| Specifier | Meaning |
|---|---|
| `%c` | Recurse into child node at given index |
| `%p` | Recurse into child, setting operator precedence |
| `%C` | Recurse over a range of children with separator |
| `%P` | Like `%C`, but with precedence |
| `%\|` | Emit current indentation |
| `%+` / `%-` | Increase / decrease indentation level |
| `%{EXPR}` | Evaluate Python expression in context of current node |

`TABLE_DIRECT` is defined as a module-level dict in [decompyle3/semantics/consts.py:187-500+]() and extended at runtime by `customize_for_version37()` [decompyle3/semantics/customize37.py:48-421]() and `customize_for_version38()`.

**Diagram: Source Emission — Walker Dispatch**

```mermaid
flowchart TD
    PREORDER["SourceWalker.preorder(node)"]
    NMETH{"n_kind() method\non SourceWalker\nor mixin?"}
    CALLNMETH["call n_kind(node)\nNonterminalActions / ComprehensionMixin\nn_assign, n_classdef, n_return, etc."]
    DEFAULT["default(node)\npysource.py"]
    GETMAP["_get_mapping(node)\nlookup TABLE_DIRECT or TABLE_R"]
    TMPL["template_engine(entry, node)\ninterpret %c %p %C %| %+ %-"]
    WRITE["SourceWalker.write()\naccumulate to StringIO"]
    PRUNE["self.prune()\nskip children"]

    PREORDER --> NMETH
    NMETH -- yes --> CALLNMETH --> PRUNE
    NMETH -- no --> DEFAULT
    DEFAULT --> GETMAP --> TMPL --> WRITE
    WRITE --> PRUNE
```

Sources: [decompyle3/semantics/pysource.py:616-804](), [decompyle3/semantics/consts.py:182-500](), [decompyle3/semantics/customize37.py:48-421]()

---

## Lambda and Comprehension Variants

Two specialized code paths diverge from the main pipeline:

**Lambda mode** (`compile_mode="lambda"`): `build_ast()` mutates token kinds and appends a `LAMBDA_MARKER` synthetic token before invoking the lambda-specific grammar (`Python37LambdaParser` / `Python38LambdaParser`). A lazy-initialized `self.p_lambda` parser is used [decompyle3/semantics/pysource.py:1019-1030]().

**Comprehensions**: `ComprehensionMixin` provides `comprehension_walk()` and `closure_walk()` which re-enter the pipeline at the scanner level for the inner code object of the comprehension. The comprehension's code object is extracted from the `SyntaxTree` and scanned separately, producing a sub-token-stream that is parsed with `compile_mode` set to `"dictcomp"`, `"setcomp"`, or `"listcomp"`. This is documented in detail in [Comprehensions and Generator Expressions](#5.3).

Sources: [decompyle3/semantics/pysource.py:1011-1040](), [decompyle3/semantics/gencomp.py]()

---

# Page: Scanner

# Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)

</details>



This page documents the scanner subsystem: its class hierarchy, the role of `xdis` in providing raw bytecode, how `Scanner37Base.ingest()` transforms instructions into typed tokens, the `customize` dictionary, and how each version-specific scanner extends the base. For the broader pipeline context (how scanner output feeds into parsing), see [Architecture](#2) and [Decompilation Pipeline](#2.1). For the parser that consumes the token list, see [Parser](#4).

---

## Role in the Pipeline

The scanner is the first active processing stage. It accepts a Python code object (`co`) and produces two things:

- A **token list** — a sequence of `Token` objects, each representing one logical bytecode instruction with a (possibly renamed) `kind` field used as the grammar terminal symbol.
- A **`customize` dict** — a mapping of token kind strings to integer values, used by the parser to dynamically generate grammar rules for variable-argument instructions.

These two outputs are passed directly to the parser. The scanner never writes source text; it only classifies and transforms instructions.

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/scanners/scanner37base.py:268-291]()

---

## File Layout

| File | Contents |
|---|---|
| `decompyle3/scanner.py` | Abstract `Scanner` base class, `Code` wrapper, `get_scanner()` factory |
| `decompyle3/scanners/tok.py` | `Token` class and `NoneToken` sentinel, `off2int()` helper |
| `decompyle3/scanners/scanner37base.py` | `Scanner37Base` — core `ingest()` logic shared by 3.7+ |
| `decompyle3/scanners/scanner37.py` | `Scanner37` — 3.7-specific token post-processing |
| `decompyle3/scanners/scanner38.py` | `Scanner38` — 3.8-specific `BREAK_LOOP` detection |
| `decompyle3/scanners/scanner39.py` | `Scanner39` — thin 3.9 stub over `Scanner38` |

---

## Class Hierarchy

**Scanner inheritance chain (matching code entities to class names)**

```mermaid
classDiagram
    class Scanner {
        +version: tuple
        +show_asm
        +is_pypy: bool
        +opc: module
        +build_instructions(co)
        +build_lines_data(co)
        +build_prev_op()
        +ingest(co) "abstract"
        +get_inst(offset)
        +get_target(offset)
        +find_jump_targets() "abstract"
        +inst_matches()
        +op_range()
        +remove_extended_args()
    }
    class Scanner37Base {
        +statement_opcodes: frozenset
        +designator_ops: frozenset
        +varargs_ops: frozenset
        +pop_jump_tf: frozenset
        +setup_ops: frozenset
        +MAKE_FUNCTION_FLAGS: tuple
        +ingest(co)
        +find_jump_targets(debug)
        +build_statement_indices()
        +detect_control_flow(offset, inst_index)
        +bound_collection_from_tokens(...)
    }
    class Scanner37 {
        +ingest(co)
    }
    class Scanner38 {
        +ingest(co)
    }
    class Scanner39 {
    }

    Scanner <|-- Scanner37Base
    Scanner37Base <|-- Scanner37
    Scanner37 <|-- Scanner38
    Scanner38 <|-- Scanner39
```

Sources: [decompyle3/scanner.py:83-108](), [decompyle3/scanners/scanner37base.py:50-188](), [decompyle3/scanners/scanner37.py:36-42](), [decompyle3/scanners/scanner38.py:38-43](), [decompyle3/scanners/scanner39.py:33-38]()

---

## The `Token` Class

`Token` is defined in [decompyle3/scanners/tok.py:48-223](). It represents a single bytecode instruction after scanning. The parser treats the `kind` field as a grammar terminal symbol.

| Attribute | Type | Description |
|---|---|---|
| `kind` | `str` (interned) | The grammar terminal name; often a renamed opname (e.g. `LOAD_LAMBDA`, `COME_FROM`) |
| `attr` | any | Decoded argument value (`argval` from xdis) |
| `pattr` | `str` | Human-readable argument representation |
| `offset` | `int` or `str` | Bytecode offset; may be `"N_M"` string for extended-arg or COME_FROM tokens |
| `linestart` | `int` or `None` | Source line number if this instruction starts a line |
| `op` | `int` or `None` | Raw opcode integer |
| `opc` | module | Opcode module (e.g. `xdis.opcodes.opcode_37`) |
| `has_arg` | `bool` | Whether the instruction has an argument |
| `has_extended_arg` | `bool` | Whether preceded by `EXTENDED_ARG` |
| `tos_str` | `str` or `None` | xdis-computed top-of-stack string, used in display |

Two `Token` objects are equal if their `kind` matches and either their `pattr` or `attr` match — offsets and line numbers are ignored for equality. This matters during grammar rule matching.

`NoneToken` ([decompyle3/scanners/tok.py:225]()) is a sentinel `Token("LOAD_CONST", offset=-1, attr=None, pattr=None)` used in tree construction.

Sources: [decompyle3/scanners/tok.py:48-225]()

---

## The `Code` Wrapper Class

[decompyle3/scanner.py:64-81]() defines `Code`, a thin wrapper around a Python code object that immediately runs `scanner.ingest()` on construction, storing the results on the instance:

- `_tokens` — the token list
- `_customize` — the customize dict
- All `co_*` attributes from the original code object are copied to the wrapper

`Code` is used throughout the semantic layer (e.g., in `make_function36.py`) to recursively decompile nested code objects such as function bodies and comprehensions.

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/semantics/make_function36.py:141-142]()

---

## The `get_scanner()` Factory

[decompyle3/scanner.py:533-585]() provides the `get_scanner(version, python_implementation, show_asm)` factory. It:

1. Normalizes string versions to tuples via `xdis.canonic_python_version`.
2. Checks the version against `PYTHON_VERSIONS` (currently `{(3, 7), (3, 8)}`).
3. Dynamically imports `decompyle3.scanners.scanner{vstr}` (or `pypy{vstr}` for PyPy).
4. Instantiates and returns the appropriate class (e.g. `Scanner37`, `Scanner38`, `ScannerPyPy37`).

The currently supported versions are declared at [decompyle3/scanner.py:50-55]():

```
PYTHON_VERSIONS = frozenset(((3, 7), (3, 8)))
```

Sources: [decompyle3/scanner.py:50-55](), [decompyle3/scanner.py:533-585]()

---

## `Scanner` Abstract Base Class

`Scanner` in [decompyle3/scanner.py:83-531]() provides shared infrastructure used by all version-specific subclasses:

| Method | Purpose |
|---|---|
| `build_instructions(co)` | Calls `xdis.Bytecode`, runs `remove_extended_args()`, builds `self.insts` list and `self.offset2inst_index` mapping |
| `build_lines_data(co)` | Builds `self.lines`, a per-offset list of `LineTuple(l_no, next)` for line-number tracking |
| `build_prev_op()` | Builds `self.prev_op`, a list mapping each byte offset to the offset of the preceding instruction |
| `remove_extended_args(instructions)` | Strips `EXTENDED_ARG` instructions, folding their values into the following instruction's offset/flags |
| `get_inst(offset)` | Looks up an `Instruction` by offset, handling offset shifts caused by `EXTENDED_ARG` removal |
| `get_target(offset)` | Returns the jump target of the instruction at `offset` |
| `inst_matches(start, end, instr, target)` | Scans `self.insts` for all occurrences of an opcode in a range |
| `op_range(start, end)` | Yields valid opcode offsets in a byte range, skipping argument bytes |
| `ingest(co)` | Abstract; must be implemented by subclasses |

The `opc` attribute holds the version-specific opcode module loaded from `xdis` (e.g. `xdis.opcodes.opcode_37`). All opcode comparisons go through `self.opc`.

Sources: [decompyle3/scanner.py:83-531]()

---

## `Scanner37Base`: Core Ingestion Logic

`Scanner37Base` in [decompyle3/scanners/scanner37base.py:50-]() is the central implementation. Its `__init__` classifies opcodes into frozen sets used during ingestion:

| Attribute | Type | Purpose |
|---|---|---|
| `statement_opcodes` | `frozenset` | Opcodes that begin a statement; used by `build_statement_indices()` |
| `designator_ops` | `frozenset` | Store/unpack ops; used to exclude FOR_ITER targets from statement set |
| `varargs_ops` | `frozenset` | Ops with variable argument counts (BUILD_LIST, CALL_METHOD, etc.) |
| `pop_jump_tf` | `frozenset` | `{PJIF, PJIT}` — conditional pop-and-jumps |
| `pop_jump_if_pop` | `frozenset` | Both directional jump-if-false/true ops |
| `setup_ops` | `frozenset` | SETUP_* ops that create block structures |
| `jump_if_pop` | `frozenset` | `JUMP_IF_FALSE_OR_POP`, `JUMP_IF_TRUE_OR_POP` |
| `MAKE_FUNCTION_FLAGS` | `tuple` | `("default", "keyword-only", "annotation", "closure")` |

For Python 3.8+, two synthetic opcodes are injected into `self.opc` at init time because they were removed from the real bytecode but are still used as token kinds to help parsing ([decompyle3/scanners/scanner37base.py:85-87]()):

```
self.opc.BREAK_LOOP = 80
self.opc.CONTINUE_LOOP = 119
```

### The `ingest()` Method

[decompyle3/scanners/scanner37base.py:268-691]() is the primary entry point. Its overall flow:

**Scanner37Base.ingest() data flow**

```mermaid
flowchart TD
    A["co (code object)"]
    B["build_instructions(co)\nproduces self.insts, self.lines"]
    C["scan for assert patterns\n(load_asserts set)"]
    D["resolve JUMP_FORWARD-to-extended-jump chains"]
    E["find_jump_targets()\nreturns jump_targets dict"]
    F["main loop over self.insts"]
    G["emit COME_FROM tokens\nfor each jump target"]
    H["classify instruction\n(rename opname, compute pattr)"]
    I["tokens_append(j, Token(...))"]
    J["return tokens, customize"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> F
    F --> J
```

Sources: [decompyle3/scanners/scanner37base.py:268-691]()

---

## Token Transformations Performed by `ingest()`

The following table documents the specific opname renamings and token modifications that happen inside the `ingest()` main loop:

| Original opname | Condition | Resulting `kind` |
|---|---|---|
| `LOAD_CONST` | `argval` is a code object, `co_name == "<lambda>"` | `LOAD_LAMBDA` |
| `LOAD_CONST` | `co_name == "<genexpr>"` | `LOAD_GENEXPR` |
| `LOAD_CONST` | `co_name == "<dictcomp>"` | `LOAD_DICTCOMP` |
| `LOAD_CONST` | `co_name == "<setcomp>"` | `LOAD_SETCOMP` |
| `LOAD_CONST` | `co_name == "<listcomp>"` | `LOAD_LISTCOMP` |
| `LOAD_CONST` | any other code object | `LOAD_CODE` |
| `LOAD_CONST` | `argval` is a `str` | `LOAD_STR` |
| `IMPORT_NAME` | `argval` contains `"."` | `IMPORT_NAME_ATTR` |
| `LOAD_FAST` | `argval == ".0"` | `LOAD_ARG` (comprehension parameter) |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | flags == 8 | `MAKE_FUNCTION_CLOSURE` |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | flags == 9 | `MAKE_FUNCTION_CLOSURE_POS` |
| `MAKE_FUNCTION` / `MAKE_CLOSURE` | other flags `f` | `MAKE_FUNCTION_{f}` |
| ops in `varargs_ops` | `pos_args == n` | `{OPNAME}_{n}` |
| `JUMP_ABSOLUTE` | backward, is a loop back | `JUMP_LOOP` |
| `JUMP_ABSOLUTE` | backward, is a continue | `CONTINUE` |
| `JUMP_ABSOLUTE` | backward, is a break | `BREAK_LOOP` |
| `JUMP_ABSOLUTE` | forward | `JUMP_FORWARD` |
| `POP_JUMP_IF_*` | not a forward jump | `{OPNAME}_LOOP` |
| `LOAD_GLOBAL` | offset in `load_asserts` set | `LOAD_ASSERT` |
| `EXTENDED_ARG` | followed by non-`MAKE_FUNCTION` | skipped entirely |
| `UNPACK_EX` | any | `UNPACK_EX_{before}+{after}` |

Additionally, `MAKE_FUNCTION`/`MAKE_CLOSURE` tokens get a structured `attr` — a 4-element list of flag bits for `[default, keyword-only, annotation, closure]`.

Sources: [decompyle3/scanners/scanner37base.py:454-680]()

---

## `COME_FROM` Token Injection

A central innovation of the scanner is synthetic `COME_FROM` tokens. Before emitting any token for an instruction, the scanner checks whether that instruction's offset is a jump *target*. If so, it emits one `COME_FROM` token for each source offset that jumps here.

The `COME_FROM` token's `kind` is specialized based on what kind of block created the jump:

| Jump source opname | `COME_FROM` kind |
|---|---|
| `SETUP_LOOP` | `COME_FROM_LOOP` |
| `SETUP_EXCEPT` | `COME_FROM_EXCEPT` |
| `SETUP_FINALLY` | `COME_FROM_FINALLY` |
| `SETUP_WITH` | `COME_FROM_WITH` |
| offset in `except_targets` | `COME_FROM_EXCEPT_CLAUSE` |
| all others | `COME_FROM` |

Multiple `COME_FROM` tokens may precede a single instruction. They are sorted in *descending* jump-source-offset order so that the outermost block's `COME_FROM` appears last — this ensures grammar rules for outer loops match before inner-loop rules.

The `offset` of a `COME_FROM` token is formatted as `"{target_offset}_{jump_index}"`, making it unique and ordered. The parser uses these tokens to infer the structure of `if/else`, `while`, `for`, and `try` blocks.

Sources: [decompyle3/scanners/scanner37base.py:411-448]()

---

## Constant Collection Optimization

`Scanner37Base.bound_collection_from_tokens()` ([decompyle3/scanners/scanner37base.py:190-266]()) handles `BUILD_LIST`, `BUILD_SET`, and `BUILD_CONST_KEY_MAP` when all preceding arguments are simple loads (`LOAD_CONST`, `LOAD_FAST`, `LOAD_GLOBAL`, etc.).

For collections of 5 or more such uniform elements, it replaces the original `LOAD_*` tokens with:

1. A `COLLECTION_START` token marking the beginning
2. `ADD_VALUE` tokens replacing each original `LOAD_*`
3. A `BUILD_CONST_LIST` / `BUILD_CONST_SET` / `BUILD_CONST_DICT` terminator

This allows the parser to match these patterns with simpler grammar rules.

Sources: [decompyle3/scanners/scanner37base.py:190-266]()

---

## The `customize` Dict

The `customize` dict returned by `ingest()` tells the parser which variable-count grammar rules to generate. Its keys are token kind strings; its values are integer counts (or 0 for boolean presence).

Populated by:
- `customize["PyPy"] = 0` when running on PyPy.
- `customize["JUMP_IF_NOT_DEBUG"] = 0` for PyPy's debug opcode.
- Other entries are added by the parser's `customize_grammar_rules` methods when it encounters tokens from `customize` during rule setup.

The scanner itself adds relatively few entries directly; the parser's `customize_grammar_rules` pass reads the token list and uses `customize` to know which `CALL_FUNCTION_n` or `MAKE_FUNCTION_n` rules to activate.

Sources: [decompyle3/scanners/scanner37base.py:314-317](), [decompyle3/scanners/scanner37base.py:533-537]()

---

## Version-Specific Subclasses

### `Scanner37`

[decompyle3/scanners/scanner37.py:36-123]() adds a post-processing pass over the token list produced by `Scanner37Base.ingest()`. It:

- Calls `bound_collection_from_tokens()` for `BUILD_LIST`, `BUILD_SET`, and `BUILD_CONST_KEY_MAP`.
- Renames `CALL_FUNCTION_EX` with a keyword-argument flag to `CALL_FUNCTION_EX_KW`.
- Renames `BUILD_STRING` to `BUILD_STRING_{n}`.
- Renames `CALL_FUNCTION_KW` to `CALL_FUNCTION_KW_{n}`.
- Renames `FORMAT_VALUE` with the attribute bit set to `FORMAT_VALUE_ATTR`.
- Renames `BUILD_MAP_UNPACK_WITH_CALL` and `BUILD_TUPLE_UNPACK_WITH_CALL` with their argument counts.

### `Scanner38`

[decompyle3/scanners/scanner38.py:38-178]() adds a second post-processing pass over the tokens produced by `Scanner37Base.ingest()` (via `Scanner37`). Python 3.8 removed `BREAK_LOOP` and `CONTINUE_LOOP` opcodes; this pass re-introduces them as token kinds by:

1. Building `jump_back_targets` — a dict mapping loop-start offsets to loop-end offsets by scanning `JUMP_LOOP` tokens.
2. Iterating over tokens and reclassifying `JUMP_FORWARD` and `JUMP_ABSOLUTE` tokens that escape a loop boundary as `BREAK_LOOP`.

The heuristics distinguish a break from a continue by examining adjacent instructions and whether the jump exits the tracked loop range.

### `Scanner39`

[decompyle3/scanners/scanner39.py:33-38]() is a stub that inherits `Scanner38` unchanged, initializing with `(3, 9)`. It exists to support version dispatch, but Python 3.9 is not formally supported by the project.

Sources: [decompyle3/scanners/scanner37.py:36-108](), [decompyle3/scanners/scanner38.py:38-178](), [decompyle3/scanners/scanner39.py:33-38]()

---

## Control Flow Analysis

`Scanner37Base.find_jump_targets()` ([decompyle3/scanners/scanner37base.py:693-754]()) and `detect_control_flow()` ([decompyle3/scanners/scanner37base.py:846-]()) analyze the raw instruction stream to:

- Identify all bytecode offsets that are jump targets.
- Detect loop structures (`SETUP_LOOP`, `FOR_ITER`, `WHILE`) and record them in `self.structs`.
- Record `self.fixed_jumps` — overrides for nominal jump targets.
- Populate `self.except_targets` — offsets that are except-clause entry points.
- Populate `self.ignore_if` — conditional jump offsets that are part of loop structures, not standalone `if` statements.

The output of `find_jump_targets()` — a dict of `{target_offset: [source_offsets]}` — drives the `COME_FROM` injection step in `ingest()`.

Sources: [decompyle3/scanners/scanner37base.py:693-754](), [decompyle3/scanners/scanner37base.py:756-844](), [decompyle3/scanners/scanner37base.py:846-]()

---

## Summary: Data Flow Through the Scanner

**Data flow showing code entities involved in scanner processing**

```mermaid
flowchart LR
    co["co\n(Python code object)"]

    subgraph "decompyle3/scanner.py"
        get_scanner["get_scanner(version,\npython_implementation)"]
        Code_class["Code.__init__(co, scanner)"]
    end

    subgraph "xdis"
        Bytecode_cls["xdis.Bytecode(co, opc)"]
        load_module_fn["xdis.load_module()"]
    end

    subgraph "decompyle3/scanners/scanner37base.py"
        build_instructions["Scanner.build_instructions(co)"]
        find_jump_targets["Scanner37Base.find_jump_targets()"]
        ingest_37base["Scanner37Base.ingest(co)"]
    end

    subgraph "decompyle3/scanners/scanner37.py"
        ingest_37["Scanner37.ingest(co)"]
    end

    subgraph "decompyle3/scanners/scanner38.py"
        ingest_38["Scanner38.ingest(co)"]
    end

    subgraph "decompyle3/scanners/tok.py"
        Token_cls["Token(opname, attr, pattr, offset, ...)"]
    end

    tokens["tokens: list[Token]"]
    customize["customize: dict[str, int]"]

    load_module_fn --> co
    co --> get_scanner
    get_scanner --> ingest_37base
    get_scanner --> ingest_37
    get_scanner --> ingest_38
    co --> build_instructions
    build_instructions --> Bytecode_cls
    build_instructions --> find_jump_targets
    find_jump_targets --> ingest_37base
    ingest_37base --> Token_cls
    ingest_37base --> ingest_37
    ingest_37 --> ingest_38
    Token_cls --> tokens
    ingest_38 --> tokens
    ingest_38 --> customize
    Code_class --> tokens
    Code_class --> customize
```

Sources: [decompyle3/scanner.py:64-81](), [decompyle3/scanner.py:533-585](), [decompyle3/scanners/scanner37base.py:268-691](), [decompyle3/scanners/scanner37.py:44-108](), [decompyle3/scanners/scanner38.py:46-178](), [decompyle3/scanners/tok.py:48-116]()

---

# Page: Parser

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents the grammar-based parsing subsystem of `python-decompile3`: how an Earley parser turns a flat token stream from the scanner into a hierarchical `SyntaxTree`. It covers the role of `spark-parser`, the `PythonBaseParser` rule management API, the interaction between static grammar methods (`p_*`) and dynamic per-opcode rule generation (`customize_grammar_rules*`), the parser selection mechanism (`get_python_parser`), and the `SyntaxTree` data structure that is the output.

For version-specific detail on the Python 3.7 parser class hierarchy, see [Python 3.7 Parser](#4.1). For Python 3.8, see [Python 3.8 Parser](#4.2). For the reduce-check validation hooks that run during parsing, see [Reduce Checks](#4.3). For what happens after parsing — tree transformation and source emission — see the [Semantic Layer](#5).

---

## Position in the Pipeline

The parser is the second phase of the three-phase decompilation pipeline.

**Data flow through the parse phase:**

```mermaid
flowchart LR
    TOK["Token list\n(from Scanner)"]
    CUST["customize dict\n(from Scanner)"]
    SEL["get_python_parser()\nparsers/main.py"]
    P["Python37Parser /\nPython38Parser"]
    CG["customize_grammar_rules*\n(dynamic rule addition)"]
    PG["p_* methods\n(static grammar rules)"]
    PARSE["spark-parser\nEarley engine"]
    AST["SyntaxTree\ntreenode.py"]

    TOK --> SEL
    SEL --> P
    P --> PG
    P --> CG
    CUST --> CG
    TOK --> PARSE
    PG --> PARSE
    CG --> PARSE
    PARSE --> AST
```

Sources: [decompyle3/parsers/main.py](), [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/full.py](), [decompyle3/parsers/p37/base.py]()

---

## spark-parser and the Earley Engine

The parser depends on the `spark-parser` library, which implements an Earley parsing algorithm. Earley parsers can handle any context-free grammar, including ambiguous ones — a property important here because bytecode patterns are often structurally ambiguous without additional semantic constraints.

`spark-parser` exposes two key classes that are used directly:

| `spark-parser` class | How it is used here |
|---|---|
| `GenericParser` | Inherited by `PythonBaseParser`; provides `parse()`, `addRule()` |
| `GenericASTTraversal` | Inherited by `SourceWalker` and `TreeTransform` in the semantic phase |

Grammar rules are registered as BNF-style strings of the form:

```
lhs_nonterminal ::= rhs_symbol1 rhs_symbol2 ...
```

Terminal symbols in these rules are the *kind* strings of `Token` objects produced by the scanner (e.g., `LOAD_FAST`, `CALL_FUNCTION_1`, `COME_FROM`).

Sources: [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/base.py:1-55]()

---

## PythonBaseParser

`PythonBaseParser`, defined in [decompyle3/parsers/parse_heads.py](), is the root class for all version-specific parser classes. It wraps the spark-parser `GenericParser` and provides a rule management API used throughout the hierarchy.

### Key methods

| Method | Purpose |
|---|---|
| `addRule(rule_str, func)` | Add one or more grammar productions (inherited from spark) |
| `add_unique_rule(rule, opname, attr, customize)` | Add a rule only if it has not been added before; tracks additions in `self.added_rules` |
| `add_unique_doc_rules(rules_str, customize)` | Parse a docstring containing multiple rules, add each uniquely |
| `check_sets()` | Validate grammar: reports unused LHS symbols, duplicate RHS, and right-recursive rules |
| `customize_grammar_rules(tokens, customize)` | Abstract hook; overridden by each version-specific subclass |

The `nop_func` singleton (defined in `parse_heads.py`) is passed as the semantic action for most rules — the actual meaning of each rule is handled in the semantic phase, not during parsing.

`PythonParserLambda`, also in `parse_heads.py`, is a sibling base class with `start_symbol = "lambda_start"`. Lambda-mode parsers inherit from both this class and the version-specific lambda grammar class.

Sources: [decompyle3/parsers/parse_heads.py]()

---

## Grammar Rule Definition

Rules enter the parser through two distinct mechanisms that are composed at parse time.

### Static rules: `p_*` methods

Each `p_*` method on a parser class has a docstring containing one or more grammar productions. `spark-parser` scans all methods matching `p_` on the class and registers their docstring content as rules. This happens during `__init__` before any token stream is seen.

Example from `Python37Parser.p_stmt`:

```
pass         ::=
stmts        ::= stmt+
stmt         ::= ifstmt
stmt         ::= whilestmt
stmt         ::= for
stmt         ::= try_except
```

These define the structural skeleton of Python statements that applies regardless of which specific opcodes appear in any particular code object.

Static rule methods in `Python37Parser` include:

| Method | Content |
|---|---|
| `p_start37` | Top-level `stmts` rule |
| `p_stmt` | Statements, suites, returns |
| `p_stmt_loop` | Loop-specific `c_stmt` / `c_stmts` rules |
| `p_for_loop` | `for`, `forelsestmt`, `for_block` |
| `p_whilestmt` | `while1stmt`, `whilestmt`, `whileelsestmt` |
| `p_function_def` | `mkfunc`, `function_def`, decorators |
| `p_assign` | `assign`, `assign2`, `assign3` |
| `p_import37` | Import variants for 3.7 |
| `p_37_async` | `async_for_stmt*`, `async_forelse_stmt` |
| `p_grammar` | Miscellaneous terminal rules, break/continue, kwarg, classdef |

Sources: [decompyle3/parsers/p37/full.py:24-600](), [decompyle3/parsers/p37/lambda_expr.py:25-300]()

### Dynamic rules: `customize_grammar_rules*`

Static rules cannot know in advance which opcodes appear in a given code object. For example, `CALL_FUNCTION_3` and `CALL_FUNCTION_7` each need a distinct grammar production. The `customize_grammar_rules*` methods address this by iterating the token stream *before* parsing and adding rules based on which opcodes are present.

The main entry point is `Python37BaseParser.customize_grammar_rules37()` in [decompyle3/parsers/p37/base.py:130-]() . Its structure:

1. Builds `self.seen_ops` — a frozenset of all opname strings in the token stream.
2. Loops over tokens; skips any opname whose base prefix is not in `customize_instruction_basenames`.
3. For each relevant opname, calls `self.add_unique_rule(...)` or `self.addRule(...)` with a rule string that includes the specific opname as a terminal.

Example: when `MAKE_FUNCTION` is encountered, a rule like

```
mkfunc ::= kwargs LOAD_CODE LOAD_STR MAKE_FUNCTION_3
```

is generated — the `_3` suffix encodes the number of default arguments.

Similarly, `CALL_FUNCTION_n` tokens trigger rules of the form:

```
call ::= expr CALL_FUNCTION_4
```

The `customize` dictionary (produced by the scanner) passes information like PyPy-specific opcodes. When `"PyPy"` is a key in `customize`, PyPy-specific rules such as `assign2_pypy` and `assign3_pypy` are added.

Sources: [decompyle3/parsers/p37/base.py:130-550](), [decompyle3/parsers/p37/lambda_custom.py:28-200]()

### How the two mechanisms interact

```mermaid
sequenceDiagram
    participant Init as "Python37Parser.__init__"
    participant Spark as "GenericParser (spark)"
    participant Scan as "Scanner tokens + customize"
    participant Custom as "customize_grammar_rules37()"

    Init->>Spark: "register all p_* docstring rules"
    Scan-->>Custom: "tokens list + customize dict"
    Custom->>Spark: "add_unique_rule() per opcode seen"
    Spark->>Spark: "build Earley parse tables"
    Spark-->>Init: "parser ready"
```

Sources: [decompyle3/parsers/p37/base.py:49-130](), [decompyle3/parsers/p37/full.py:24-30]()

---

## Parser Selection: `get_python_parser`

`get_python_parser()` in [decompyle3/parsers/main.py]() is the factory that selects the correct parser class.

**Signature:**
```python
get_python_parser(version, debug_parser, compile_mode, python_implementation)
```

**Selection logic:**

| Condition | Returned parser class |
|---|---|
| `version == (3, 7)`, `compile_mode == "exec"` | `Python37Parser` |
| `version == (3, 7)`, `compile_mode == "lambda"` | `Python37LambdaParser` |
| `version == (3, 8)`, `compile_mode == "exec"` | `Python38Parser` |
| `version == (3, 8)`, `compile_mode == "lambda"` | `Python38LambdaParser` |
| PyPy 3.8 | `Python38PyPyParser` |

`SourceWalker` calls `get_python_parser` twice in [decompyle3/semantics/pysource.py:248-253](): once at startup for the main parser (`self.p`), and again lazily for lambda expressions (`self.p_lambda`) when first needed.

The `compile_mode` parameter controls the start symbol:
- `"exec"` → `start_symbol = "stmts"`
- `"lambda"` → `start_symbol = "lambda_start"`

Sources: [decompyle3/parsers/main.py](), [decompyle3/semantics/pysource.py:248-256]()

---

## Parser Class Hierarchy

**Parser class inheritance (annotated with file paths):**

```mermaid
classDiagram
    class PythonBaseParser {
        "parse_heads.py"
        +addRule()
        +add_unique_rule()
        +check_sets()
        +customize_grammar_rules()
    }
    class PythonParserLambda {
        "parse_heads.py"
        +start_symbol = lambda_start
    }
    class Python37BaseParser {
        "p37/base.py"
        +customize_grammar_rules37()
        +add_make_function_rule()
        +custom_build_class_rule()
        +check_reduce dict
    }
    class Python37LambdaCustom {
        "p37/lambda_custom.py"
        +customize_grammar_rules_lambda37()
    }
    class Python37LambdaParser {
        "p37/lambda_expr.py"
        +p_lambda()
        +p_and_or_not()
        +p_come_froms()
        +p_jump()
        +p_37chained()
    }
    class Python37Parser {
        "p37/full.py"
        +start_symbol = stmts
        +p_stmt()
        +p_for_loop()
        +p_whilestmt()
        +p_import37()
        +p_37_async()
    }
    class Python38BaseParser {
        "p38/base.py"
        +customize_grammar_rules38()
        +reduce_check_table
    }
    class Python38LambdaCustom {
        "p38/lambda_custom.py"
        +customize_grammar_rules_lambda38()
    }
    class Python38FullCustom {
        "p38/full_custom.py"
        +remove_rules_38()
    }
    class Python38Parser {
        "p38/full.py"
        +p_38_full_if_ifelse()
        +p_38_full_walrus()
    }

    PythonBaseParser <|-- Python37BaseParser
    PythonParserLambda <|-- Python37LambdaParser
    Python37BaseParser <|-- Python37LambdaCustom
    Python37LambdaCustom <|-- Python37LambdaParser
    Python37LambdaParser <|-- Python37Parser
    Python37BaseParser <|-- Python38BaseParser
    Python38BaseParser <|-- Python38LambdaCustom
    Python38LambdaCustom <|-- Python38FullCustom
    Python38FullCustom <|-- Python38Parser
    Python37Parser <|-- Python38Parser
```

Sources: [decompyle3/parsers/parse_heads.py](), [decompyle3/parsers/p37/base.py:49-55](), [decompyle3/parsers/p37/lambda_custom.py:23-27](), [decompyle3/parsers/p37/lambda_expr.py:25-38](), [decompyle3/parsers/p37/full.py:24-27](), [decompyle3/parsers/p38/lambda_custom.py:24-36](), [decompyle3/parsers/p38/full_custom.py:35-50]()

---

## The `SyntaxTree` Output

The parser returns a `SyntaxTree` instance (defined in [decompyle3/parsers/treenode.py]()). This is a tree node class that holds:

- `kind` — the nonterminal name (e.g., `"ifstmt"`, `"assign"`, `"expr"`)
- Children — either other `SyntaxTree` nodes or `Token` leaf nodes
- `transformed_by` — optionally set by `TreeTransform` to track which transformation method modified the node

The `SyntaxTree` class is passed as the `AST` class argument to `spark-parser`'s `GenericParser`, which instantiates it for each reduction.

### From tokens to tree: a simple example

For a simple assignment `x = 1`, the token stream would include roughly:

```
LOAD_CONST    (1)
STORE_FAST    (x)
```

After parsing, the resulting tree looks like:

```
assign
  expr
    LOAD_CONST  pattr=1
  store
    STORE_FAST  pattr='x'
```

The `assign` nonterminal is defined by the static rule:
```
assign ::= expr store
```

Sources: [decompyle3/parsers/treenode.py](), [decompyle3/parsers/p37/full.py:244-255]()

---

## The `check_reduce` Mechanism

During Earley parsing, before accepting a reduction, spark-parser calls a validation hook if one is registered. `PythonBaseParser` maintains a `check_reduce` dictionary mapping nonterminal names to validator functions. These functions return `True` to reject a candidate reduction (making it invalid) or `False` to accept it.

The validators are imported from the `decompyle3/parsers/reduce_check/` package and registered in `Python37BaseParser.__init__` and `customize_grammar_rules37`. For example:

```python
self.check_reduce["ifstmt"] = ifstmt
self.check_reduce["ifelsestmt"] = ifelsestmt
self.check_reduce["iflaststmt"] = iflaststmt
```

Each validator function receives `(self, lhs, n, rule, tree, tokens, first, last)` and uses bytecode offset information to determine whether the candidate reduction corresponds to a valid structural pattern.

This mechanism is documented in detail in [Reduce Checks](#4.3).

Sources: [decompyle3/parsers/p37/base.py:24-45](), [decompyle3/parsers/reduce_check/ifstmt.py](), [decompyle3/parsers/reduce_check/ifelsestmt.py](), [decompyle3/parsers/reduce_check/iflaststmt.py]()

---

## Grammar Testing

The `pytest/test_grammar.py` file contains two tests that directly exercise the parser grammar:

| Test | What it checks |
|---|---|
| `test_grammar()` | Calls `p.check_sets()` and asserts expected sets of unreachable LHS nonterminals, unused RHS symbols, and right-recursive rules |
| `test_dup_rule()` | Calls `python_parser()` on a live code frame with `dups: True` to detect duplicate grammar productions |

`get_python_parser` and `python_parser` are imported directly from `decompyle3.parsers.main` in the test.

Sources: [pytest/test_grammar.py:1-113]()

---

# Page: Python 3.7 Parser

# Python 3.7 Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug37/01_and_not_else.py](test/simple_source/bug37/01_and_not_else.py)
- [test/simple_source/bug37/01_chained_compare.py](test/simple_source/bug37/01_chained_compare.py)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents the grammar-based parser for Python 3.7 bytecode: the class hierarchy, the static grammar methods (`p_*` functions), the dynamic per-token rule customization (`customize_grammar_rules37`), and the separate lambda parser for `eval`-mode decompilation.

For background on how parsers fit into the decompilation pipeline and how the Earley engine is invoked, see [Parser](#4). For the Python 3.8 parser—which inherits from this hierarchy—see [Python 3.8 Parser](#4.2). For documentation on the reduce-check functions that guard against incorrect reductions, see [Reduce Checks](#4.3).

---

## Class Hierarchy

The Python 3.7 parser is assembled from five classes spread across four files, each adding a distinct layer of grammar or customization logic.

**Python 3.7 Parser Class Hierarchy**

```mermaid
classDiagram
    class PythonBaseParser {
        <<parsers/parse_heads.py>>
        +addRule()
        +add_unique_rule()
        +check_sets()
    }
    class PythonParserLambda {
        <<parsers/parse_heads.py>>
    }
    class Python37BaseParser {
        <<parsers/p37/base.py>>
        +customize_grammar_rules37(tokens, customize)
        +add_make_function_rule(rule, opname, attr, customize)
        +custom_build_class_rule(opname, i, token, tokens, customize)
        +call_fn_name(token)
    }
    class Python37LambdaCustom {
        <<parsers/p37/lambda_custom.py>>
        +customize_grammar_rules_lambda37(tokens, customize)
    }
    class Python37LambdaParser {
        <<parsers/p37/lambda_expr.py>>
        +start_symbol = "lambda_start"
        +customize_grammar_rules(tokens, customize)
        +p_lambda()
        +p_and_or_not()
        +p_come_froms()
        +p_jump()
        +p_37chained()
    }
    class Python37Parser {
        <<parsers/p37/full.py>>
        +start_symbol = "stmts"
        +p_start37()
        +p_stmt()
        +p_stmt_loop()
        +p_function_def()
        +p_for_loop()
        +p_whilestmt()
        +p_import37()
        +p_37_async()
    }

    PythonBaseParser <|-- Python37BaseParser
    Python37BaseParser <|-- Python37LambdaCustom
    Python37LambdaCustom <|-- Python37LambdaParser
    PythonParserLambda <|-- Python37LambdaParser
    Python37LambdaParser <|-- Python37Parser
```

Sources: [decompyle3/parsers/p37/base.py:49-55](), [decompyle3/parsers/p37/lambda_custom.py:23-30](), [decompyle3/parsers/p37/lambda_expr.py:25-38](), [decompyle3/parsers/p37/full.py:24-27](), [decompyle3/parsers/parse_heads.py:1-30]()

Each class's role:

| Class | File | Role |
|---|---|---|
| `PythonBaseParser` | `parsers/parse_heads.py` | Earley parser foundation; rule registration via `addRule` |
| `PythonParserLambda` | `parsers/parse_heads.py` | Lambda-mode start symbol wiring |
| `Python37BaseParser` | `parsers/p37/base.py` | Dynamic rule customization; reduce-check registration |
| `Python37LambdaCustom` | `parsers/p37/lambda_custom.py` | Lambda-specific dynamic customization |
| `Python37LambdaParser` | `parsers/p37/lambda_expr.py` | Static grammar for expressions, booleans, jumps, and lambda |
| `Python37Parser` | `parsers/p37/full.py` | Static grammar for statements, loops, imports, and async |

---

## Parser Instantiation

`get_python_parser()` (in `decompyle3/parsers/main.py`) selects the parser class based on `compile_mode`:

- `compile_mode = "exec"` or `"single"` → `Python37Parser(start_symbol="stmts")`
- `compile_mode = "lambda"` → `Python37LambdaParser(start_symbol="lambda_start")`

In `SourceWalker`, the exec-mode parser is created at `__init__` time. The lambda parser (`self.p_lambda`) is created on demand the first time `build_ast` is called with `is_lambda=True`.

**Parser Selection Flow**

```mermaid
flowchart TD
    A["get_python_parser(version=(3,7), compile_mode)"]
    B{"compile_mode?"}
    C["Python37Parser\nstart_symbol = 'stmts'"]
    D["Python37LambdaParser\nstart_symbol = 'lambda_start'"]
    E["token list + customize dict\n(from Scanner37Base.ingest)"]
    F["customize_grammar_rules37(tokens, customize)\nor\ncustomize_grammar_rules_lambda37(tokens, customize)"]
    G["Earley parse\n(spark-parser)"]
    H["SyntaxTree (raw)"]

    A --> B
    B -->|"exec / single"| C
    B -->|"lambda"| D
    E --> F
    C --> F
    D --> F
    F --> G
    E --> G
    G --> H
```

Sources: [decompyle3/semantics/pysource.py:248-253](), [decompyle3/semantics/pysource.py:1018-1033](), [decompyle3/parsers/p37/full.py:24-27](), [decompyle3/parsers/p37/lambda_expr.py:25-38]()

---

## Static Grammar Methods

Grammar rules are embedded in method docstrings and registered automatically by the spark-parser framework. Any method whose name starts with `p_` on a parser class contributes its docstring as a set of BNF grammar rules.

### `Python37LambdaParser` grammar methods

These rules cover expressions and control-flow constructs that can appear inside a lambda, including everything needed for full expressions. They are inherited by `Python37Parser`.

| Method | Key productions |
|---|---|
| `p_lambda` | `lambda_start`, `return_expr_lambda`, `if_exp_lambda`, `if_exp_not_lambda` |
| `p_and_or_not` | `and_parts`, `or_parts`, `nand`, `not_or`, `or_cond`, `and_or_expr` |
| `p_come_froms` | `come_from_opt ::= COME_FROM?`, `come_froms ::= COME_FROM+`, `_come_froms ::= COME_FROM*` |
| `p_jump` | `jump`, `jump_or_break`, `jump_forward_else`, `pjump_ift`, `pjump_iff` |
| `p_37chained` | `compare_chained37`, `compare_chained_middlea_37`, `chained_parts`, `chained_part` |

Sources: [decompyle3/parsers/p37/lambda_expr.py:47-284]()

### `Python37Parser` grammar methods

These methods add statement-level productions that cannot appear inside lambda expressions. `Python37Parser` inherits all of the lambda grammar.

| Method | Key productions |
|---|---|
| `p_start37` | `stmts ::= sstmt+` |
| `p_eval_mode` | `expr_stmt ::= expr POP_TOP` |
| `p_stmt_loop` | `c_stmts`, `c_stmt`, `c_returns`, `else_suitec`, loop-context wrappers |
| `p_stmt` | `stmt` alternatives: `classdef`, `ifstmt`, `whilestmt`, `for`, `try_except`, etc. |
| `p_function_def` | `function_def`, `mkfuncdeco`, `load_closure` |
| `p_augmented_assign` | `aug_assign1`, `aug_assign2`, all `inplace_op` terminals |
| `p_assign` | `assign`, `assign2`, `assign3` |
| `p_await` | `await_stmt ::= await_expr POP_TOP` |
| `p_for_loop` | `for`, `for_block`, `forelsestmt`, `forelselaststmt` (all using `SETUP_LOOP`) |
| `p_whilestmt` | `while1stmt`, `whilestmt`, `whileelsestmt`, `whileTruestmt`, `while1elsestmt` |
| `p_import20` | `import`, `import_from`, `alias`, `importmultiple` |
| `p_import37` | `import_from37`, `import_from_as37`, `importlist37`, `IMPORT_NAME_ATTR`-based rules |
| `p_32on` | `except_handler`, `tryelsestmt`, `kv3` |
| `p_35_on` | `ifelsestmtc`, `testexpr_cf`, `iflaststmt`, `jb_cf` |
| `p_37_async` | `async_for_stmt37`, `async_for_stmt2`, `async_forelse_stmt` |
| `p_grammar` | `break`, `continue`, `classdef`, `assert_invert`, `docstring`, `try_except`, `raise`, etc. |

Sources: [decompyle3/parsers/p37/full.py:32-700]()

---

## Dynamic Grammar Customization

Beyond static rules, `Python37BaseParser.customize_grammar_rules37` [decompyle3/parsers/p37/base.py:130-]() generates rules at parse time based on the actual opcodes observed in the token stream. This is how per-call-site rules like `CALL_FUNCTION_3` get added.

### How it works

1. Builds `self.seen_ops` (frozenset of all token kinds in this bytecode unit).
2. Iterates every token; skips tokens whose base name is not in `customize_instruction_basenames`.
3. For each matching opcode, calls `self.add_unique_rule(...)` or `self.addRule(...)` to register a new production.

### Key dynamic rules

| Trigger opcode | Rules added |
|---|---|
| `CALL_FUNCTION_n` | `call ::= expr pos_arg* CALL_FUNCTION_n` with `n` matching the observed argument count |
| `CALL_FUNCTION_KW_n` | `call_kw36 ::= expr pos_arg* LOAD_CONST CALL_FUNCTION_KW_n` |
| `CALL_FUNCTION_EX` | `call_ex ::= expr expr CALL_FUNCTION_EX` |
| `CALL_FUNCTION_EX_KW` | `call_ex_kw*` variants |
| `MAKE_FUNCTION_n` | `mkfunc` productions corresponding to annotation and default-argument counts |
| `BUILD_TUPLE_UNPACK_WITH_CALL` | rules for `f(*a, *b)` style positional unpacking |
| `LOAD_GENEXPR` / `LOAD_DICTCOMP` / `LOAD_SETCOMP` | comprehension inner-function rules |
| `SETUP_WITH` | `with` / `with_as` statement variants |
| `BEFORE_ASYNC_WITH` | `async_with_stmt`, `async_with_as_stmt` |
| `FORMAT_VALUE` | `formatted_value1 ::= expr FORMAT_VALUE` |
| `FORMAT_VALUE_ATTR` | `formatted_value2 ::= expr expr FORMAT_VALUE_ATTR` |
| `CALL_METHOD_n` (PyPy only) | `call_method` productions |

The static helper `call_fn_name` [decompyle3/parsers/p37/base.py:57-62]() converts a token into a name like `CALL_FUNCTION_3` by appending the argument count attribute. This name becomes a terminal symbol in dynamically generated rules.

`Python37LambdaCustom.customize_grammar_rules_lambda37` [decompyle3/parsers/p37/lambda_custom.py:28-]() calls `Python37BaseParser.customize_grammar_rules37` first, then adds lambda-specific rules for comprehension closures (`MAKE_FUNCTION_CLOSURE` with `LOAD_DICTCOMP`, `LOAD_SETCOMP`).

Sources: [decompyle3/parsers/p37/base.py:130-700](), [decompyle3/parsers/p37/lambda_custom.py:28-160]()

---

## Lambda Parser Mode

When `build_ast` is called with `is_lambda=True` [decompyle3/semantics/pysource.py:1011-1033](), the following adjustments are made before parsing:

1. Token kinds `RETURN_END_IF` → `RETURN_END_IF_LAMBDA` and `RETURN_VALUE` → `RETURN_VALUE_LAMBDA` are renamed in the token list.
2. A synthetic `LAMBDA_MARKER` token is appended.
3. A `Python37LambdaParser` instance is created (or reused from `self.p_lambda`) with `start_symbol="lambda_start"`.

The lambda grammar's start rule is:

```
lambda_start ::= return_expr_lambda LAMBDA_MARKER
```

`return_expr_lambda` can match various expression forms including:

```
return_expr_lambda ::= expr RETURN_VALUE_LAMBDA
return_expr_lambda ::= if_exp_lambda
return_expr_lambda ::= if_exp_not_lambda
return_expr_lambda ::= genexpr_func LOAD_CONST RETURN_VALUE_LAMBDA
return_expr_lambda ::= dict_comp_func
return_expr_lambda ::= set_comp_func
```

This keeps the lambda grammar separate from the statement grammar while still being able to deparse nested comprehensions and conditional expressions.

Sources: [decompyle3/parsers/p37/lambda_expr.py:47-80](), [decompyle3/semantics/pysource.py:1010-1033]()

---

## Notable Python 3.7-Specific Grammar Constructs

Several grammar productions are specific to Python 3.7 (or the 3.6–3.7 range) and differ from later versions.

### `SETUP_LOOP` for loops

Python 3.7 wraps `for` and `while` loops with a `SETUP_LOOP` / `POP_BLOCK` pair. The grammar reflects this:

```
setup_loop  ::= SETUP_LOOP _come_froms
for         ::= setup_loop expr get_for_iter store for_block POP_BLOCK
for         ::= setup_loop expr get_for_iter store for_block POP_BLOCK COME_FROM_LOOP
```

Python 3.8 removes `SETUP_LOOP`, requiring completely different productions. The `Python38FullCustom.remove_rules_38` method [decompyle3/parsers/p38/full_custom.py:51-]() explicitly strips these rules when building the 3.8 parser.

Sources: [decompyle3/parsers/p37/full.py:264-301]()

### Chained comparisons (`compare_chained37`)

Python 3.7 changed the bytecode for chained comparisons like `x <= y <= z`. The key productions are:

```
compare_chained37   ::= expr chained_parts
chained_parts       ::= chained_part+
chained_part        ::= expr DUP_TOP ROT_THREE COMPARE_OP come_from_opt POP_JUMP_IF_FALSE
```

The 3.7-specific names (e.g., `compare_chained_middlea_37`, `compare_chained_righta_37`) distinguish these from earlier chained-comparison rules.

Sources: [decompyle3/parsers/p37/lambda_expr.py:211-284]()

### `IMPORT_NAME_ATTR` for imports

The `Scanner37Base` scanner emits a synthetic `IMPORT_NAME_ATTR` token for imports that require attribute resolution (e.g., `from a.b import c`). The grammar has dedicated rules for this:

```
import_from37    ::= LOAD_CONST LOAD_CONST IMPORT_NAME_ATTR importlist37 POP_TOP
import_from_as37 ::= LOAD_CONST LOAD_CONST import_from_attr37 store POP_TOP
importattr37     ::= IMPORT_NAME_ATTR IMPORT_FROM
```

Sources: [decompyle3/parsers/p37/full.py:382-418]()

### Async for loops

Python 3.7 restructures the bytecode for `async for`, swapping the order of `LOAD_CONST` and `YIELD_FROM`:

```
async_for_stmt37 ::= setup_loop expr GET_AITER _come_froms
                     SETUP_EXCEPT GET_ANEXT LOAD_CONST YIELD_FROM store
                     POP_BLOCK JUMP_LOOP COME_FROM_EXCEPT ...
                     COME_FROM_LOOP
```

Sources: [decompyle3/parsers/p37/full.py:457-521]()

---

## Registered Reduce Checks

`Python37BaseParser` registers reduce-check functions into `self.check_reduce` during `customize_grammar_rules37`. These are called by the Earley parser before accepting a reduction to validate structural constraints that cannot be expressed in BNF alone.

| `check_reduce` key | Function | Source module |
|---|---|---|
| `"ifstmt"` | `ifstmt` | `parsers/reduce_check/ifstmt.py` |
| `"ifelsestmt"` | `ifelsestmt` | `parsers/reduce_check/ifelsestmt.py` |
| `"iflaststmt"` | `iflaststmt` | `parsers/reduce_check/iflaststmt.py` |
| `"testtrue"` | `testtrue` | `parsers/reduce_check/` |
| `"whilestmt"` | `whilestmt` | `parsers/reduce_check/` |
| `"while1stmt"` | `while1stmt` | `parsers/reduce_check/` |
| `"while1elsestmt"` | `while1elsestmt` | `parsers/reduce_check/` |
| `"and_cond"` | `and_cond_check` | `parsers/reduce_check/` |
| `"or_cond"` | `or_cond_check_invalid` | `parsers/reduce_check/` |
| `"not_or"` | `not_or_check` | `parsers/reduce_check/` |
| `"and_not"` | `and_not_check` | `parsers/reduce_check/` |
| `"tryexcept"` | `tryexcept` | `parsers/reduce_check/` |
| `"c_tryelsestmt"` | `c_tryelsestmt` | `parsers/reduce_check/` |
| `"lastc_stmt"` | `lastc_stmt` | `parsers/reduce_check/` |
| `"list_if_not"` | `list_if_not` | `parsers/reduce_check/` |
| `"if_and_stmt"` | `if_and_stmt` | `parsers/reduce_check/` |
| `"if_and_elsestmt"` | `if_and_elsestmt` | `parsers/reduce_check/` |

The `lambda_custom.py` layer also registers `check_reduce["call_kw"] = "AST"` [decompyle3/parsers/p37/lambda_custom.py:30](), which activates a structural AST check on `call_kw` reductions.

For a detailed explanation of what each check validates and why it exists, see [Reduce Checks](#4.3).

Sources: [decompyle3/parsers/p37/base.py:24-45](), [decompyle3/parsers/p37/base.py:130-170](), [decompyle3/parsers/p37/lambda_custom.py:28-32]()

---

## Grammar Validation

The unit test `test_grammar` in [pytest/test_grammar.py:13-54]() validates the Python 3.7 grammar by calling `p.check_sets()` and asserting:

- No unexpected left-hand-side symbols are unreachable.
- The only allowed right-recursive rule is `designList`.
- Known duplicates (e.g., `COME_FROM`, `JUMP_LOOP`) are tolerated.

This test runs against the currently-executing Python version's parser (Python 3.7 or 3.8) and is gated by version check at line 9.

Sources: [pytest/test_grammar.py:9-54]()

---

# Page: Python 3.8 Parser

# Python 3.8 Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p38/base.py](decompyle3/parsers/p38/base.py)
- [decompyle3/parsers/p38/full.py](decompyle3/parsers/p38/full.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38/lambda_expr.py](decompyle3/parsers/p38/lambda_expr.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/customize38.py](decompyle3/semantics/customize38.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [test/bytecode_3.7/run/10_extendedargifelse.pyc](test/bytecode_3.7/run/10_extendedargifelse.pyc)
- [test/bytecode_3.8/exec/02_try_except_ret.pyc](test/bytecode_3.8/exec/02_try_except_ret.pyc)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug37/10_extendedargifelse.py](test/simple_source/bug37/10_extendedargifelse.py)
- [test/simple_source/bug38/02_try_except_ret.py](test/simple_source/bug38/02_try_except_ret.py)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)

</details>



## Purpose and Scope

This page documents the parser subsystem for Python 3.8 bytecode: the class hierarchy, grammar rule organization, Python-3.8-specific grammar productions, dynamic customization, and the distinction between `exec` and `lambda` compile modes.

This page focuses on the grammar (token-sequence-to-AST) layer. For the reduce-check system that validates grammar reductions at parse time, see [Reduce Checks](#4.3). For the semantic layer that converts the resulting AST to source text, see [Semantic Layer](#5).

---

## Class Hierarchy

The Python 3.8 parser is composed of several classes spread across five files. Multiple inheritance is used throughout, following Python's MRO.

**Diagram: Python 3.8 Parser Class Hierarchy (class names mapped to source files)**

```mermaid
classDiagram
    class PythonBaseParser {
        "parse_heads.py"
        +addRule()
        +add_unique_rule()
        +check_reduce: dict
        +reduce_check_table: dict
    }
    class Python37BaseParser {
        "p37/base.py"
        +customize_grammar_rules37()
        +add_make_function_rule()
    }
    class Python38BaseParser {
        "p38/base.py"
        +customize_grammar_rules38()
        +reduce_check_table entries
    }
    class Python38LambdaCustom {
        "p38/lambda_custom.py"
        +customize_grammar_rules_lambda38()
    }
    class Python38LambdaParser {
        "p38/lambda_expr.py"
        +start_symbol = lambda_start
        +p_38walrus()
        +p_expr38()
        +customize_grammar_rules()
    }
    class Python38FullCustom {
        "p38/full_custom.py"
        +customize_grammar_rules_full38()
        +remove_rules_38()
        +customize_reduce_checks_full38()
    }
    class Python38Parser {
        "p38/full.py"
        +start_symbol = stmts
        +p_38_full_stmt()
        +p_38_full_if_ifelse()
        +p_38_full_walrus()
        +reduce_is_invalid()
    }
    class Python37Parser {
        "p37/full.py"
        +start_symbol = stmts
        +p_stmt()
    }
    class Python37LambdaParser {
        "p37/lambda_expr.py"
        +start_symbol = lambda_start
    }

    PythonBaseParser <|-- Python37BaseParser
    Python37BaseParser <|-- Python38BaseParser
    Python38BaseParser <|-- Python38LambdaCustom
    Python38LambdaCustom <|-- Python38LambdaParser
    Python37LambdaParser <|-- Python38LambdaParser
    Python38LambdaCustom <|-- Python38FullCustom
    Python38LambdaParser <|-- Python38Parser
    Python38FullCustom <|-- Python38Parser
    Python37Parser <|-- Python38Parser
```

Sources: [decompyle3/parsers/p38/base.py:1-55](), [decompyle3/parsers/p38/lambda_custom.py:1-37](), [decompyle3/parsers/p38/lambda_expr.py:26-70](), [decompyle3/parsers/p38/full_custom.py:35-55](), [decompyle3/parsers/p38/full.py:29-35]()

---

## Grammar Rule Architecture

Grammar rules are distributed across classes and methods following a consistent naming convention. The `p_*` methods provide static (always-present) grammar rules. Dynamic rules that depend on which opcodes appear in the token stream are added by `customize_grammar_rules*` methods.

**Diagram: Grammar rule source methods and their class locations**

```mermaid
graph TD
    subgraph "Python38Parser (p38/full.py)"
        p38_full_stmt["p_38_full_stmt()\nfor38, whilestmt38,\ntry_except38 variants,\nbreak, continue"]
        p38_full_if["p_38_full_if_ifelse()\nifelsestmtc, whileTruestmt38,\ncf_pt, ifpoplaststmtc"]
        p38_full_walrus["p_38_full_walrus()\nnamed_expr (walrus op)"]
        reduce_is_invalid["reduce_is_invalid()\ndefers to reduce_check_table"]
    end

    subgraph "Python38LambdaParser (p38/lambda_expr.py)"
        p_38walrus["p_38walrus()\nnamed_expr"]
        p_expr38["p_expr38()\nif_exp_compare38,\nor_in_ifexp, list_if_not38"]
    end

    subgraph "Python38FullCustom (p38/full_custom.py)"
        full38_custom["customize_grammar_rules_full38()\nCALL_FUNCTION_n rules,\nwith-statement rules, SETUP_WITH"]
        remove_rules["remove_rules_38()\nremoves: for, forelsestmt,\nSETUP_LOOP-based rules,\ntry_except36, tryfinally36"]
        reduce_checks["customize_reduce_checks_full38()\nadds ifstmt, or_cond_check_invalid\nif_not_stmtc_invalid checks"]
    end

    subgraph "Python38LambdaCustom (p38/lambda_custom.py)"
        lambda38_custom["customize_grammar_rules_lambda38()\nBUILD_*, FORMAT_VALUE,\nGET_AITER, LOAD_*COMP rules"]
    end

    subgraph "Python38BaseParser (p38/base.py)"
        base38["customize_grammar_rules38()\nregisters reduce_check_table entries:\nbreak, for38, forelsestmt38,\npop_return, whilestmt38, whileTruestmt38"]
    end

    base38 --> lambda38_custom
    lambda38_custom --> full38_custom
    full38_custom --> p38_full_stmt
```

Sources: [decompyle3/parsers/p38/full.py:41-620](), [decompyle3/parsers/p38/full_custom.py:51-127](), [decompyle3/parsers/p38/base.py:39-54]()

---

## Key Python 3.8 Bytecode Changes

Python 3.8 removed and added several opcodes compared to 3.7. Each change required new grammar productions and the removal of old ones.

| Opcode change | Effect on grammar |
|---|---|
| `SETUP_LOOP` removed | All `setup_loop`-based `for` and `while` rules removed via `remove_rules_38()` |
| `BREAK_LOOP` removed | `break` rules rewritten: now `POP_BLOCK BREAK_LOOP`, `POP_EXCEPT JUMP_FORWARD`, etc. |
| `CONTINUE_LOOP` removed | `continue` in try/except becomes `POP_EXCEPT JUMP_LOOP` |
| `CALL_FINALLY` introduced | Used in `try/finally` sequences; appears in `tryfinally38rstmt`, `pop3_except_return38`, etc. |
| `BEGIN_FINALLY` introduced | Marks entry to the finally block; appears in `tryfinally38stmt` |
| `POP_FINALLY` introduced | Appears in `tryfinally38rstmt4`, `tryfinally38astmt`, etc. |
| Walrus operator (`:=`) | New `named_expr ::= expr DUP_TOP store` production |
| `except_cond1` changed | 3.8 version ends with `POP_EXCEPT`; 3.7 version does not |
| `dict_comp_body` key/value order reversed | Semantic action updated to emit `key: value` in correct order |

Sources: [decompyle3/parsers/p38/full_custom.py:51-127](), [decompyle3/parsers/p38/full.py:72-611](), [decompyle3/parsers/p38/base.py:39-54]()

---

## Walrus Operator

The walrus operator (`:=`, PEP 572) was introduced in Python 3.8. Its bytecode is a `DUP_TOP` followed by a `store` (e.g. `STORE_FAST`). This is expressed in the grammar in two places:

In `Python38LambdaParser.p_38walrus` [decompyle3/parsers/p38/lambda_expr.py:29-34]():
```
expr       ::= named_expr
named_expr ::= expr DUP_TOP store
```

The identical rule also appears in `Python38Parser.p_38_full_walrus` [decompyle3/parsers/p38/full.py:613-618]() for the full (exec-mode) parser.

The corresponding semantic action is registered in `customize_for_version38` inside [decompyle3/semantics/customize38.py:156-160]():
```python
"named_expr": (
    "%c := %p",
    (2, "store"),
    (0, "expr", PRECEDENCE["named_expr"] - 1),
),
```

---

## Loop Grammar Changes

Python 3.8 eliminated `SETUP_LOOP`, `BREAK_LOOP`, and `CONTINUE_LOOP`. The `remove_rules_38` method in `Python38FullCustom` explicitly removes the 3.7 loop grammar productions that depend on these opcodes [decompyle3/parsers/p38/full_custom.py:51-127]().

### `for` loops

New productions are defined in `p_38_full_stmt` under the `for38` nonterminal [decompyle3/parsers/p38/full.py:235-239]():

```
for38 ::= expr get_iter store for_block JUMP_LOOP _come_froms
for38 ::= expr get_for_iter store for_block JUMP_LOOP _come_froms
for38 ::= expr get_for_iter store for_block _come_froms
for38 ::= expr get_for_iter store for_block JUMP_LOOP _come_froms POP_BLOCK
```

### `while` loops

The `whilestmt38` nonterminal has eight production alternatives [decompyle3/parsers/p38/full.py:271-281]() to cover all the ways Python 3.8 generates while-loop bytecode. `whileTruestmt38` covers the infinite `while True:` pattern [decompyle3/parsers/p38/full.py:287-289]().

### `break` and `continue`

`break` in 3.8 context spans multiple productions [decompyle3/parsers/p38/full.py:108-112]():

```
break ::= POP_BLOCK BREAK_LOOP
break ::= POP_BLOCK POP_TOP BREAK_LOOP
break ::= POP_TOP BREAK_LOOP
break ::= POP_EXCEPT BREAK_LOOP
break ::= POP_EXCEPT JUMP_FORWARD    (inside try/except)
break ::= POP_BLOCK POP_TOP JUMP_FORWARD
```

`continue` inside a try/except [decompyle3/parsers/p38/full.py:255]():

```
continue ::= POP_EXCEPT JUMP_LOOP
```

All `break` reductions are validated by the `break_invalid` reduce check, registered in `Python38BaseParser.customize_grammar_rules38` [decompyle3/parsers/p38/base.py:41-42]().

---

## Exception Handling Grammar

Python 3.8 changed `try/except` and `try/finally` bytecode substantially, introducing `CALL_FINALLY`, `BEGIN_FINALLY`, and `POP_FINALLY` and altering the placement of `POP_EXCEPT`.

### `try/except` variants

`p_38_full_stmt` defines many `try_except38` variants [decompyle3/parsers/p38/full.py:350-449](). They are numbered to disambiguate distinct bytecode patterns:

| Nonterminal | Distinguishing feature |
|---|---|
| `try_except38` | Basic try/except, no return in body |
| `try_except38r` | Return statement inside `try` body |
| `try_except38r2` – `try_except38r7` | Various combinations of returns and `CALL_FINALLY` sequences |
| `try_except_as` | `except Exception as e:` form |
| `try_except_ret38` / `try_except_ret38a` | Return in both `try` and `except` |

The 3.8 `except_cond1` production includes `POP_EXCEPT` at the end, unlike the 3.7 version [decompyle3/parsers/p38/full.py:294-297]():
```
except_cond1 ::= DUP_TOP expr COMPARE_OP POP_JUMP_IF_FALSE
                 POP_TOP POP_TOP POP_TOP
                 POP_EXCEPT
```

### `try/finally` variants

`try/finally` in 3.8 is structured around `BEGIN_FINALLY`, `CALL_FINALLY`, and `POP_FINALLY`. These appear in a family of nonterminals [decompyle3/parsers/p38/full.py:551-611]():

| Nonterminal | Purpose |
|---|---|
| `tryfinally38stmt` | Standard try/finally |
| `tryfinally38astmt` | try/finally preceded by `LOAD_CONST` |
| `tryfinally38rstmt` – `tryfinally38rstmt5` | try/finally with return in body |
| `tryfinally38_return` | try/finally ending in return |
| `tryfinally38a_return` | Variant with return inside try, finally executed |

Helper nonterminals like `sf_pb_call_returns`, `cf_cf_finally`, `ss_end_finally`, and `lc_setup_finally` are introduced to factor out repeated subsequences [decompyle3/parsers/p38/full.py:539-564]().

---

## Dynamic Grammar Customization

`Python38FullCustom.customize_grammar_rules_full38` is called at parse time for each token stream [decompyle3/parsers/p38/full_custom.py:206-210](). It chains three operations:

1. Calls `customize_grammar_rules_lambda38` (handles `BUILD_*`, `CALL_FUNCTION_n`, `FORMAT_VALUE`, `GET_AITER`, etc.)
2. Calls `customize_reduce_checks_full38` (installs reduce checks for `ifstmt`, `or_cond_check_invalid`, `if_not_stmtc_invalid`)
3. Calls `remove_rules_38` (removes inapplicable 3.7 rules)

After that, it iterates over the token stream adding opcode-specific rules for opcodes such as `SETUP_WITH`, `RAISE_VARARGS`, `RETURN_VALUE`, `LOAD_CLASSNAME`, and `CALL_FUNCTION_*` variants.

`Python38FullCustom.add_make_function_rule` formats rules that include `LOAD_STR` before `MAKE_FUNCTION`, a pattern introduced in Python 3.3 that also applies to 3.8 [decompyle3/parsers/p38/full_custom.py:36-41]().

---

## Reduce Checks

`Python38BaseParser.customize_grammar_rules38` installs the following entries into `reduce_check_table` [decompyle3/parsers/p38/base.py:39-54]():

| Nonterminal | Check function | Mode |
|---|---|---|
| `break` | `break_invalid` | `"tokens"` |
| `for38` | `for38_invalid` | `"tokens"` |
| `forelsestmt38` | `forelse38_invalid` | `"AST"` |
| `pop_return` | `pop_return_check` | `"tokens"` |
| `whilestmt38` | `whilestmt38_check` | `"tokens"` |
| `whileTruestmt38` | `whileTruestmt38_check` | `"AST"` |
| `try_elsestmtl38` | *(registered to `check_reduce` only)* | `"AST"` |

These check functions are defined under `decompyle3/parsers/reduce_check/`. The `reduce_is_invalid` method on `Python38Parser` [decompyle3/parsers/p38/full.py:621-665]() is the dispatch point: it first handles `call_kw` cycles, then looks up `self.reduce_check_table[lhs]`, and finally handles `aug_assign`, `annotate_tuple`, and `import_from37` inline.

For full documentation of what each check does, see [Reduce Checks](#4.3).

---

## Exec vs Lambda Compile Modes

Two parser classes are exposed for Python 3.8, distinguished by their `start_symbol`:

**Diagram: Parser selection by compile mode**

```mermaid
flowchart TD
    get_python_parser["get_python_parser(version=(3,8), compile_mode)"]
    exec_mode{"compile_mode == 'exec'\nor 'eval'"}
    lambda_mode{"compile_mode in\n'lambda','genexpr',\n'listcomp','dictcomp','setcomp'"}

    Python38Parser["Python38Parser\np38/full.py\nstart_symbol = 'stmts'"]
    Python38LambdaParser["Python38LambdaParser\np38/lambda_expr.py\nstart_symbol = 'lambda_start'"]

    customize_full["customize_grammar_rules()\n→ customize_grammar_rules_full38()"]
    customize_lambda["customize_grammar_rules()\n→ customize_grammar_rules_lambda38()"]

    get_python_parser --> exec_mode
    get_python_parser --> lambda_mode
    exec_mode -->|"yes"| Python38Parser
    lambda_mode -->|"yes"| Python38LambdaParser
    Python38Parser --> customize_full
    Python38LambdaParser --> customize_lambda
```

Sources: [decompyle3/parsers/p38/full.py:29-35](), [decompyle3/parsers/p38/lambda_expr.py:56-70]()

### `Python38Parser` (exec mode)

- `start_symbol = "stmts"`
- `customize_grammar_rules` dispatches to `customize_grammar_rules_full38` [decompyle3/parsers/p38/full.py:34-35]()
- Includes the full statement grammar: all `stmt` productions, loop forms, try/except/finally variants
- `reduce_is_invalid` provides a unified reduce-validation entry point

### `Python38LambdaParser` (lambda mode)

- `start_symbol = "lambda_start"`
- `customize_grammar_rules` dispatches to `customize_grammar_rules_lambda38` [decompyle3/parsers/p38/lambda_expr.py:69-70]()
- Adds `p_38walrus` (walrus operator), `p_expr38` (`if_exp_compare38`, `or_in_ifexp`, `list_if_not38`)
- Does **not** include full statement productions (no `for38`, `whilestmt38`, `try_except38`, etc.)
- Used when decompiling lambda bodies, generator expressions, and comprehensions

The `Python38LambdaParser` is also a base class of `Python38Parser` via MRO, so all lambda-level rules are available in exec mode.

---

## Version-Specific Semantic Actions

Grammar changes in 3.8 are matched by version-specific entries in `TABLE_DIRECT` and custom `n_*` handler functions, both registered in `customize_for_version38` [decompyle3/semantics/customize38.py:27-455]().

Notable 3.8 semantic entries include:

| Nonterminal | Format template highlights |
|---|---|
| `named_expr` | `%c := %p` (walrus operator output) |
| `for38` | `%\|for %c in %c:\n%+%c%-\n\n` |
| `whilestmt38` | `%\|while %c:\n%+%c%-\n\n` |
| `whileTruestmt38` | `%\|while True:\n%+%c%-\n\n` |
| `tryfinally38stmt` | `%\|try:\n%+%c%-%\|finally:\n%+%c%-\n\n` |
| `dict_comp_body` | `%c: %c` (key order flipped vs 3.7) |
| `except_handler38` | `%c` (delegates to `except_stmts`) |

Custom procedural handlers registered in the same function include `try_except38r3`, `except_return_value`, `n_suite_stmts_return`, `n_list_afor`, and `n_formatted_value_debug` [decompyle3/semantics/customize38.py:332-455]().

Sources: [decompyle3/semantics/customize38.py:27-455]()

---

# Page: Reduce Checks

# Reduce Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.travis.yml](.travis.yml)
- [appveyor/install.ps1](appveyor/install.ps1)
- [appveyor/run_with_env.cmd](appveyor/run_with_env.cmd)
- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/parsers/reduce_check/joined_str_check.py](decompyle3/parsers/reduce_check/joined_str_check.py)
- [decompyle3/semantics/check_ast.py](decompyle3/semantics/check_ast.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [pytest/Makefile](pytest/Makefile)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)

</details>



## Purpose and Scope

This page documents the **reduce check** system: a layer of semantic validation that runs inside the Earley parser at the moment a grammar rule is about to be applied. Reduce checks allow the decompiler to reject structurally valid grammar reductions that are semantically incorrect for a particular bytecode pattern.

This page covers only the parser-level validation mechanism. For the broader parsing architecture, see the [Parser](#4) page. For post-parse structural simplification, see [Tree Transformation](#5.4).

---

## Background: Why Reduce Checks Are Needed

The Earley parser (from `spark-parser`) works by matching sequences of tokens against grammar rules. For bytecode decompilation, many Python constructs produce bytecode sequences that are syntactically indistinguishable to the grammar alone. For example:

- `if x: ...` and the condition test of a `while` loop can produce identical token sequences.
- `if x: ...\nelse: ...` and a nested `if` without an `else` can share a common prefix.
- Python 3.8 changed loop-exit semantics (`BREAK_LOOP`/`CONTINUE_LOOP` were removed), making it harder to distinguish `break` from a plain jump.

The grammar rules cannot encode all of these distinctions using token sequences alone. Reduce checks provide a hook to inspect bytecode offsets, jump targets, and the partial parse tree to decide whether a candidate reduction is structurally valid for the actual bytecode pattern being parsed.

---

## How Reduce Checks Integrate With the Parser

The `check_reduce` dictionary is an instance attribute of every parser class derived from `PythonBaseParser` ([decompyle3/parsers/parse_heads.py:52-111]()). It maps a nonterminal name (string) to a check function.

When the Earley parser (from `spark-parser`'s `GenericASTBuilder`) considers reducing a sequence of symbols to a nonterminal, it consults `self.check_reduce`. If an entry exists for the target nonterminal, the check function is called. If it returns `True`, the reduction is **rejected** and that parse path is abandoned.

**Reduce check invocation flow:**

```mermaid
flowchart TD
    A["Earley parser finds complete item\n(candidate reduction)"]
    B{"check_reduce has entry\nfor nonterminal?"}
    C["Call check function\n(self, lhs, n, rule, tree, tokens, first, last)"]
    D{"Returns True?"}
    E["Reject reduction\n(prune this parse path)"]
    F["Apply reduction\n(create SyntaxTree node)"]

    A --> B
    B -- "No" --> F
    B -- "Yes" --> C
    C --> D
    D -- "True (invalid)" --> E
    D -- "False (valid)" --> F
```

Sources: [decompyle3/parsers/parse_heads.py:52-111](), [decompyle3/parsers/p38/full_custom.py:20-32]()

---

## Check Function Signature

Every reduce check function follows the same signature:

```
fn(self, lhs, n, rule, tree, tokens, first, last) -> bool
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `self` | parser instance | Access to `self.insts`, `self.offset2inst_index`, `self.opc`, etc. |
| `lhs` | `str` | The left-hand side nonterminal being reduced to (e.g. `"ifstmt"`) |
| `n` | `int` | Total number of tokens in the stream |
| `rule` | `tuple` | The grammar rule: `(lhs, rhs_tuple)` |
| `tree` | `SyntaxTree` | The partial parse tree for the candidate reduction |
| `tokens` | `list` | The full token list from the scanner |
| `first` | `int` | Index of the first token in the candidate span |
| `last` | `int` | Index of the last token in the candidate span |
| **returns** | `bool` | `True` = **reject** reduction; `False` = **allow** reduction |

Sources: [decompyle3/parsers/reduce_check/ifstmt.py:26-28](), [decompyle3/parsers/reduce_check/ifelsestmt.py:19-21](), [decompyle3/parsers/reduce_check/iflaststmt.py:18-20](), [decompyle3/parsers/reduce_check/joined_str_check.py:16-18]()

---

## Registering Checks

Checks are registered by assigning to `self.check_reduce[nonterminal_name]` during grammar customization. This happens in the `customize_grammar_rules` methods and their helpers.

The value `"AST"` is a special marker used to indicate that the check requires access to the full parse tree (as opposed to token-offset-only checks). For example:

```python
self.check_reduce["call_kw"] = "AST"
```

This is set in [decompyle3/parsers/p37/lambda_custom.py:30]() and [decompyle3/parsers/p38/lambda_custom.py:39]().

The bulk of reduce checks for Python 3.8 full (exec-mode) parsing are registered inside `customize_reduce_checks_full38`, which is called from `customize_grammar_rules_full38` in [decompyle3/parsers/p38/full_custom.py:206-210]().

**Diagram: Reduce check functions and their source files**

```mermaid
graph TD
    subgraph "decompyle3/parsers/reduce_check/"
        ifstmt_py["ifstmt.py\nifstmt()"]
        ifelsestmt_py["ifelsestmt.py\nifelsestmt()"]
        iflaststmt_py["iflaststmt.py\niflaststmt()"]
        joined_py["joined_str_check.py\njoined_str_invalid()"]
        or_cond_py["or_cond_check.py\nor_cond_check_invalid()"]
        init_py["__init__.py\nbreak_invalid()\nfor38_invalid()\nforelse38_invalid()\nif_not_stmtc_invalid()\npop_return_check()\nwhilestmt38_check()\nwhileTruestmt38_check()"]
    end

    subgraph "Registration sites"
        p38full["p38/full_custom.py\nPython38FullCustom"]
        p38pypy["p38pypy/full_custom.py\nPython38PyPyFullCustom"]
        lambda37["p37/lambda_custom.py\nPython37LambdaCustom"]
        lambda38["p38/lambda_custom.py\nPython38LambdaCustom"]
    end

    ifstmt_py --> p38full
    ifstmt_py --> p38pypy
    ifelsestmt_py --> p38full
    ifelsestmt_py --> p38pypy
    joined_py --> p38full
    joined_py --> p38pypy
    or_cond_py --> p38full
    or_cond_py --> p38pypy
    init_py --> p38full
    init_py --> p38pypy
    lambda37 --> lambda37
    lambda38 --> lambda38
```

Sources: [decompyle3/parsers/p38/full_custom.py:20-32](), [decompyle3/parsers/p38pypy/full_custom.py:20-32]()

---

## Specific Checks

### `ifstmt`

**File:** [decompyle3/parsers/reduce_check/ifstmt.py:26-230]()

Guards reductions to `ifstmt`, `ifstmtc`, and `if_not_stmtc` nonterminals. The core problem is that the bytecode pattern for an `if` statement can also match a `while` loop test, a nested `if`, or an `if/else`. The check inspects:

- **Jump targets** of `POP_JUMP_IF_TRUE`/`POP_JUMP_IF_FALSE` within `testtrue`/`testfalse` subtrees: the target must fall within the token span of the if-statement.
- **`COME_FROM` offsets**: a `COME_FROM` pseudo-instruction whose source is before the start of the if-statement indicates the reduction spans too many tokens.
- **Loop context**: if `ifstmts_jumpc` is the jump variant used inside loops (`POP_JUMP_IF_FALSE_LOOP`), disambiguates `ifstmtc` from `if_not_stmtc`.

Key edge case handled (marked "Example A" in comments): an inner `if b` that jumps around an outer `else`, whose COME_FROM appears at the outer `if` level.

---

### `ifelsestmt`

**File:** [decompyle3/parsers/reduce_check/ifelsestmt.py:19-286]()

Guards reductions to `ifelsestmt` and `ifelsestmtc`. These cover `if ... else ...` patterns. Checks include:

- The `JUMP_FORWARD` at the end of the `then` block must not jump beyond the `else` block.
- `COME_FROM` offsets at the end of the construct must originate inside the if-statement span, not before it.
- Checks that instructions in the `then` block do not jump to the beginning of the `else` block (which would indicate a misparse).
- Jump-back handling for loops: inside a loop, an `if/else` ending with `jb_elsec` must be followed by a `COME_FROM`, `JUMP_LOOP`, or `COME_FROM_LOOP`.

---

### `iflaststmt`

**File:** [decompyle3/parsers/reduce_check/iflaststmt.py:18-201]()

Guards reductions to `iflaststmt` and `iflaststmtc`. These apply to `if` statements at the end of a block where control does not fall through (e.g., the `then` clause ends with a `raise` or `return`). Checks include:

- The last non-`COME_FROM` instruction in the `then` block must be a no-fallthrough instruction (an opcode in `self.opc.nofollow`) or a `JUMP_LOOP`.
- Forward jumps within the test expression must not escape past the end of the construct.
- Disambiguates from `while` loops by checking whether jumps from the test expression are forward or backward.

---

### `joined_str_invalid`

**File:** [decompyle3/parsers/reduce_check/joined_str_check.py:16-47]()

Guards reductions to `joined_str` (f-string) nonterminals. In Python 3.8, f-strings gained the `=` self-documenting specifier (e.g., `f"{x=}"`). This creates bytecode where a `LOAD_STR` with a trailing `=` appears alongside a `formatted_value`. The check detects when the first expression in a `joined_str` is such an equality-specifier load, to prevent treating a debug f-string as a regular joined string.

Returns `True` (invalid) when `tree[0]` is an `expr → LOAD_STR` whose `attr` ends in `"="` and `tree[1]` is a `formatted_value` whose constant matches the load string minus the `"="`.

---

### `or_cond_check_invalid`

**File:** `decompyle3/parsers/reduce_check/or_cond_check.py`

Guards reductions involving `or` conditions in boolean expressions. Prevents the parser from treating sequences of `POP_JUMP_IF_TRUE` instructions that belong to a chained `and/or` expression as a simpler `or_cond`.

---

### Loop-related checks (Python 3.8)

These are exported from `decompyle3/parsers/reduce_check/__init__.py` and used in `Python38FullCustom` and `Python38PyPyFullCustom`:

| Function | Nonterminal(s) guarded | Problem addressed |
|---|---|---|
| `break_invalid` | `break`-containing rules | Python 3.8 removed `BREAK_LOOP`; `break` is now `POP_BLOCK + JUMP_ABSOLUTE`. Prevents misidentification. |
| `for38_invalid` | `for38` | Python 3.8 for-loop structure differences from 3.7. |
| `forelse38_invalid` | `forelse38` | For-else detection when `SETUP_LOOP` is absent. |
| `whilestmt38_check` | `whilestmt38` | While-loop without `SETUP_LOOP`. |
| `whileTruestmt38_check` | `whileTruestmt38` | `while True:` without `SETUP_LOOP`. |
| `if_not_stmtc_invalid` | `if_not_stmtc` | Distinguishes inverted `if` (with `POP_JUMP_IF_TRUE`) from `while not`. |
| `pop_return_check` | `pop_return` | Verifies that a `POP_TOP + RETURN_VALUE` pattern is a valid pop-return. |

Sources: [decompyle3/parsers/p38/full_custom.py:20-32](), [decompyle3/parsers/p38pypy/full_custom.py:20-32]()

---

## Interaction With the Parse Pipeline

Reduce checks run **during** parsing, not after. They are consulted by the Earley parser each time it would complete an item. This is distinct from:

- **`checker()`** in [decompyle3/semantics/check_ast.py](): runs *after* parsing, validates the completed AST for semantic errors like `break`/`continue` outside loops.
- **`TreeTransform`**: runs after `checker()` to simplify the AST structure.

**Reduce checks in the pipeline context:**

```mermaid
flowchart LR
    T["Token list\n(scanner output)"]
    P["Earley parser\nPython37Parser / Python38Parser"]
    RC["check_reduce dict\nifstmt, ifelsestmt,\niflaststmt, ..."]
    RAW["Raw SyntaxTree"]
    CHK["checker()\ncheck_ast.py"]
    XFORM["TreeTransform\ntransform.py"]
    AST["Transformed SyntaxTree"]

    T --> P
    RC -.->|"consulted during reduction"| P
    P --> RAW
    RAW --> CHK
    CHK --> XFORM
    XFORM --> AST
```

Sources: [decompyle3/parsers/p38/full_custom.py:206-210](), [decompyle3/semantics/check_ast.py:26-51]()

---

# Page: Semantic Layer

# Semantic Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

The semantic layer is the third and final phase of decompilation. It receives a structurally simplified `SyntaxTree` — produced by parsing and then transforming bytecode tokens — and emits Python source text as a string.

This page describes how the four cooperating components of the semantic layer work together:

- **`TABLE_DIRECT`** / **`TABLE_R`**: static dictionaries mapping nonterminal names to format strings
- **`SourceWalker`**: the central class that drives traversal and text emission
- **`NonterminalActions`**: a mixin providing `n_*` handler methods for constructs too complex for a format string
- **`ComprehensionMixin`**: a mixin for comprehension and generator expression handling
- **`TreeTransform`**: a structural preprocessing pass run inside `SourceWalker.build_ast()` before traversal begins

For how the `SyntaxTree` is produced from bytecode tokens, see [Parser](#4). For the tree simplification pass in detail, see [Tree Transformation](#5.4). For how `n_*` handler methods are structured and what they cover, see [Nonterminal Actions](#5.2).

---

## Component Map

The diagram below maps semantic-layer concepts to the actual source files and classes that implement them.

**SourceWalker class composition and ownership**

```mermaid
classDiagram
    class SourceWalker["SourceWalker\n(semantics/pysource.py)"] {
        +version: tuple
        +prec: int
        +indent: str
        +compile_mode: str
        +in_format_string: Optional[str]
        +treeTransform: TreeTransform
        +p: Python37Parser|Python38Parser
        +p_lambda: Optional[parser]
        +build_ast()
        +gen_source()
        +traverse()
        +template_engine()
        +default()
        +customize()
        +_get_mapping()
        +write()
        +println()
    }
    class GenericASTTraversal["GenericASTTraversal\n(spark_parser)"] {
        +preorder(node)
        +prune()
    }
    class NonterminalActions["NonterminalActions\n(semantics/n_actions.py)"] {
        +n_assign()
        +n_classdef()
        +n_return()
        +n_LOAD_CONST()
        +n_bin_op()
        +n_function_def()
        +n_build_slice2()
        +n_const_list()
    }
    class ComprehensionMixin["ComprehensionMixin\n(semantics/gencomp.py)"] {
        +closure_walk()
        +comprehension_walk()
        +comprehension_walk_newer()
        +n_set_comp()
        +n_genexpr()
        +n_list_comp()
    }
    class TreeTransform["TreeTransform\n(semantics/transform.py)"] {
        +transform()
        +preorder()
        +n_ifstmt()
        +n_mkfunc()
        +n_stmts()
        +n_ifelsestmt()
        +n_negated_testtrue()
        +strip_pseudo_ops()
    }
    class TABLE_DIRECT["TABLE_DIRECT\n(semantics/consts.py)"]
    class TABLE_R["TABLE_R\n(semantics/consts.py)"]

    GenericASTTraversal <|-- SourceWalker
    NonterminalActions <|-- SourceWalker
    ComprehensionMixin <|-- SourceWalker
    SourceWalker *-- TreeTransform : "treeTransform"
    SourceWalker ..> TABLE_DIRECT : "default() lookup"
    SourceWalker ..> TABLE_R : "default() lookup"
```

Sources: [decompyle3/semantics/pysource.py:196-311](), [decompyle3/semantics/n_actions.py:38-47](), [decompyle3/semantics/gencomp.py:33-43](), [decompyle3/semantics/transform.py:93-104]()

---

## TABLE_DIRECT: The Format Mapping

`TABLE_DIRECT` is the primary dispatch table. It is a `dict` defined in `decompyle3/semantics/consts.py` and maps nonterminal names (strings) to *format entries*. A format entry is a tuple whose first element is a format string and whose remaining elements are positional arguments — usually integer child indices or index-tuples.

**Selected entries from `TABLE_DIRECT`:**

| Key | Format Entry |
|---|---|
| `"break"` | `("%\|break\n",)` |
| `"assign"` | `("%\|%c = %p\n", -1, (0, ..., prec))` |
| `"for"` | `("%\|for %c in %c:\n%+%c%-\n\n", (3,"store"), (1,"expr"), (4,"for_block"))` |
| `"LOAD_FAST"` | `("%{pattr}",)` |
| `"BINARY_ADD"` | `("+",)` |
| `"if_exp"` | `("%p if %c else %c", (1,27), 0, 3)` |

### Format Specifiers

| Specifier | Argument(s) | Effect |
|---|---|---|
| `%c` | `int` or `(int, str)` | Recursively traverse child at that index |
| `%p` | `(int, int)` or `(int, str, int)` | Traverse child at index, set operator precedence |
| `%C` | `(int, int, str)` | Traverse a slice of children, separated by the given string |
| `%P` | `(int, int, str, int)` | Like `%C` but also sets operator precedence |
| `%D` | `(int, int, str)` | Like `%C` but skips empty (epsilon) children; for left-recursive lists |
| `%\|` | none | Emit current indentation |
| `%+` | none | Increase indentation level |
| `%-` | none | Decrease indentation level |
| `%,` | none | Emit `,` if the last `%C` produced only one item (for single-element tuples) |
| `%{EXPR}` | none | `eval(EXPR)` in context of the node's `__dict__` |
| `%[N]{EXPR}` | varies | `eval(EXPR)` in context of `node[N].__dict__` |
| `%%` | none | Literal `%` |

Sources: [decompyle3/semantics/pysource.py:82-130](), [decompyle3/semantics/consts.py:182-560]()

### TABLE_R

`TABLE_R` uses a *reversed* lookup: the dispatch key is taken from a **child** node (typically the last opcode token) rather than the current nonterminal itself. This is used for constructs like `STORE_ATTR` and `DELETE_ATTR`. At runtime, `SourceWalker.customize()` extends `TABLE_R` with dynamically generated entries for variable-argument opcodes such as `CALL_FUNCTION_3` or `CALL_METHOD_2`.

Sources: [decompyle3/semantics/consts.py:182-186](), [decompyle3/semantics/pysource.py:806-889]()

---

## SourceWalker

`SourceWalker` is defined in `decompyle3/semantics/pysource.py` and is the class that drives the entire semantic phase.

### Construction

`__init__` [decompyle3/semantics/pysource.py:205-311]() accepts the target Python `version`, an output `out` (IO-like), a `scanner` instance, and a `compile_mode`. It:

1. Calls `GenericASTTraversal.__init__`
2. Creates the grammar `parser` via `get_python_parser(version, ...)`
3. Creates a `TreeTransform` instance stored as `self.treeTransform`
4. Calls `customize_for_version(self, python_implementation, version)` — the entry point for all version-specific rule injection

### Key Instance State

| Attribute | Role |
|---|---|
| `version` | Python version tuple, e.g. `(3, 7)` |
| `prec` | Current operator precedence; controls parenthesisation |
| `indent` | Current indentation string |
| `treeTransform` | `TreeTransform` instance for pre-traversal simplification |
| `p` | Grammar parser for `exec`/`single` mode |
| `p_lambda` | Lazily initialized lambda-mode grammar parser |
| `in_format_string` | Set to a string name when inside an f-string; affects lambda rendering |
| `compile_mode` | `"exec"`, `"single"`, or `"lambda"` |
| `linestarts` | Offset→line-number map for source-line mapping |
| `hide_internal` | If `True`, suppress `__module__ = __name__` and `__qualname__` assignments |

### Key Methods

**`build_ast(tokens, customize, code, ...)`** [decompyle3/semantics/pysource.py:998-1060]()

Runs the grammar parser on a token list to get a raw `SyntaxTree`, validates it with `checker()`, then passes it through `self.treeTransform.transform()`. Returns the transformed tree. For lambda mode, uses a separate `p_lambda` parser instance.

**`gen_source(tree, name, customize, ...)`** [decompyle3/semantics/pysource.py:963-996]()

Entry point for source generation. Calls `self.customize(customize)` to register dynamic table entries, then calls `self.traverse(tree)` and writes the resulting text.

**`traverse(node, indent, is_lambda)`** [decompyle3/semantics/pysource.py:421-439]()

Pushes a new parameter frame (fresh `StringIO` output, indent level, lambda mode flag), calls `preorder()`, then returns the generated string. This enables recursive sub-generation for nested constructs such as class bodies and inner functions.

**`default(node)`** [decompyle3/semantics/pysource.py:793-804]()

Called when no `n_*` method matches the current node. Uses `_get_mapping()` to select `TABLE_DIRECT` or `TABLE_R`, looks up the node's kind, then calls `template_engine()`.

**`template_engine(entry, startnode)`** [decompyle3/semantics/pysource.py:616-791]()

Interprets a format entry tuple. Scans the format string for `%`-escape sequences and handles each one — emitting literal text, adjusting indentation, or recursively calling `preorder()` on child nodes.

**`customize(customize_dict)`** [decompyle3/semantics/pysource.py:806-889]()

Registers runtime `TABLE_R` entries for the specific opcode variants seen in the current code object. For example, seeing `CALL_FUNCTION_3` causes it to add `TABLE_R["CALL_FUNCTION_3"]`.

---

## Dispatch Precedence

When `preorder()` visits a node with kind `K`, it searches for a handler in this fixed order:

**Node dispatch order in SourceWalker**

```mermaid
flowchart TD
    A["preorder(node)\nkind = K"] --> B{"Method self.n_K\nexists?"}
    B -- "yes\n(NonterminalActions\nor customize_for_version*)" --> C["Call self.n_K(node)"]
    B -- "no" --> D["SourceWalker.default(node)"]
    D --> E["_get_mapping(node)\nreturns TABLE_DIRECT or TABLE_R"]
    E --> F{"K in table?"}
    F -- "yes" --> G["template_engine(table[K], node)\n→ write() output"]
    F -- "no" --> H["Walk children\nwithout custom formatting"]
    C --> I["prune() stops\nautomatic child descent"]
    G --> I
```

Sources: [decompyle3/semantics/pysource.py:411-413](), [decompyle3/semantics/pysource.py:793-804](), [decompyle3/semantics/n_actions.py:38-47]()

`n_*` methods call `self.prune()` at the end to prevent `GenericASTTraversal` from also descending into children after the handler has already processed them.

---

## Version Customization

The last line of `SourceWalker.__init__` calls `customize_for_version(self, python_implementation, version)` [decompyle3/semantics/pysource.py:310](). This is the entry point to a chain of functions that inject version-specific behavior.

**Customization call chain mapping to files**

```mermaid
flowchart TD
    INIT["SourceWalker.__init__\nsemantics/pysource.py:310"]
    CFV["customize_for_version()\nsemantics/customize.py"]
    CFV3["customize_for_version3()\nsemantics/customize3.py"]
    CFV37["customize_for_version37()\nsemantics/customize37.py"]
    CFV38["customize_for_version38()\nsemantics/customize38.py"]
    TD["TABLE_DIRECT\nsemantics/consts.py"]
    TR["TABLE_R\nsemantics/consts.py"]
    SW["SourceWalker instance\n(self.n_call, self.n_classdef36, ...)"]

    INIT --> CFV
    CFV --> CFV3
    CFV3 --> CFV37
    CFV37 -->|"version >= (3,8)"| CFV38

    CFV3 -->|"TABLE_DIRECT.update(...)" | TD
    CFV37 -->|"TABLE_DIRECT.update(...)\nTABLE_R.update(...)"| TD
    CFV37 -->|"TABLE_R.update(...)"| TR
    CFV38 -->|"TABLE_DIRECT.update(...)"| TD

    CFV37 -->|"self.n_call = n_call\nself.n_classdef36 = n_classdef36\nself.n_await_expr = ..."| SW
    CFV38 -->|"self.n_named_expr = ...\nself.n_except_as = ...\nself.n_try_except38 = ..."| SW
```

Sources: [decompyle3/semantics/pysource.py:310](), [decompyle3/semantics/customize3.py:28-73](), [decompyle3/semantics/customize37.py:48-421]()

### What Each Customization Function Does

Each function in the chain may do any combination of the following:

1. **Extend `TABLE_DIRECT`** with entries for nonterminals that only exist in that Python version (e.g., `"walrus_stmt"`, `"async_for_stmt37"`, `"ann_assign"`)
2. **Extend `TABLE_R`** for version-specific opcodes (e.g., `CALL_FUNCTION_EX` added in 3.7)
3. **Attach `n_*` methods directly onto `self`** as instance attributes. This is a dynamic method-attachment pattern used instead of subclassing. For example, `customize_for_version37` defines `n_call`, `n_classdef36`, `n_and_parts`, `n_or_parts` as local closure functions and assigns them to `self.n_call`, etc.
4. **Adjust `PRECEDENCE`** entries for version-specific nonterminals (e.g., `PRECEDENCE["call_ex"]`, `PRECEDENCE["formatted_value1"]`)

`customize_for_version3` also patches `n_tryfinallystmt` and `listcomp_closure3` as closures on the instance to handle Python-3-specific idioms.

Sources: [decompyle3/semantics/customize37.py:53-70](), [decompyle3/semantics/customize37.py:71-421](), [decompyle3/semantics/customize3.py:29-73]()

---

## Full Semantic-Layer Data Flow

**Data flow from token list to Python source text**

```mermaid
flowchart TD
    TOKENS["Token list + customize dict\n(output of Scanner)"]
    BUILD["SourceWalker.build_ast()\nsemantics/pysource.py"]
    PARSER["Python37Parser / Python38Parser\nparsers/p37/full.py, parsers/p38/full.py"]
    RAWTREE["Raw SyntaxTree\nparsers/treenode.py"]
    CHECK["checker()\nsemantics/check_ast.py"]
    TRANSFORM["TreeTransform.transform()\nsemantics/transform.py"]
    AST["Transformed SyntaxTree"]
    GENSRC["SourceWalker.gen_source()\nsemantics/pysource.py"]
    CUSTOMIZE_RT["SourceWalker.customize()\n(runtime TABLE_R extension)"]
    TRAVERSE["SourceWalker.traverse()"]
    PREORDER["GenericASTTraversal.preorder()\n(spark_parser)"]
    N_STAR["self.n_K(node)\n(NonterminalActions mixin\nor customize_for_version* closures)"]
    DEFAULT["SourceWalker.default()"]
    TABLE["TABLE_DIRECT / TABLE_R\nsemantics/consts.py"]
    TEMPLATE["SourceWalker.template_engine()"]
    WRITE["SourceWalker.write()\n(buffered pending_newlines)"]
    OUT["StringIO output\n→ Python source text"]

    TOKENS --> BUILD
    BUILD --> PARSER
    PARSER --> RAWTREE
    RAWTREE --> CHECK
    CHECK --> TRANSFORM
    TRANSFORM --> AST
    AST --> GENSRC
    GENSRC --> CUSTOMIZE_RT
    CUSTOMIZE_RT --> TRAVERSE
    TRAVERSE --> PREORDER
    PREORDER -->|"n_K found on self"| N_STAR
    PREORDER -->|"no n_K method"| DEFAULT
    DEFAULT --> TABLE
    TABLE --> TEMPLATE
    N_STAR --> WRITE
    TEMPLATE --> WRITE
    WRITE --> OUT
```

Sources: [decompyle3/semantics/pysource.py:963-1060](), [decompyle3/semantics/transform.py:93-143](), [decompyle3/semantics/consts.py:182-560]()

---

## NonterminalActions Overview

`NonterminalActions` in `decompyle3/semantics/n_actions.py` is a mixin whose methods take priority over `TABLE_DIRECT` lookups. All methods follow the `n_<nonterminal>` naming convention.

| Method | Nonterminal | Purpose |
|---|---|---|
| `n_assign` | `assign` | Suppresses Python 3.0–3.2 `__locals__` internal assignment |
| `n_bin_op` | `bin_op` | Manages operator precedence manually for binary expressions |
| `n_classdef` | `classdef` | Calls `build_class()` to recurse into the class body code object |
| `n_LOAD_CONST` | `LOAD_CONST` | Handles `None`, `True`, `False`, strings, ellipsis representation |
| `n_return` | `return` | Suppresses implicit `return None` at module top level |
| `n_build_slice2` / `n_build_slice3` | slice nodes | Emits `:` syntax with optional start/stop/step expressions |
| `n_const_list` | `const_list` | Pretty-prints constant dicts, lists, sets, and tuples |
| `n_function_def` | `function_def` | Dispatches to `make_function36` for closure and annotation reconstruction |

Handler methods must call `self.prune()` to prevent the default child-descent from also firing.

Sources: [decompyle3/semantics/n_actions.py:38-300]()

For a full description of all handlers and how closures and annotations are reconstructed, see [Nonterminal Actions](#5.2).

---

## ComprehensionMixin Overview

`ComprehensionMixin` in `decompyle3/semantics/gencomp.py` handles list, set, and dict comprehensions, and generator expressions. CPython compiles these as nested code objects (implicit inner functions), so the mixin must:

1. Extract the nested code object from the `SyntaxTree` node
2. Call `SourceWalker.build_ast()` recursively on it using a lambda-mode parser
3. Walk the resulting inner tree to emit only the comprehension body, filter clause, and iteration variable — not the surrounding function call scaffolding

Key methods:

| Method | Used for |
|---|---|
| `closure_walk(node, collection_index)` | Dict/set comprehensions using closures (Python 3.x) |
| `comprehension_walk(node, ...)` | List comprehensions and generator expressions |
| `comprehension_walk_newer(node, ...)` | Same, adapted for newer Python bytecode patterns |

Sources: [decompyle3/semantics/gencomp.py:33-128]()

For full detail, see [Comprehensions and Generator Expressions](#5.3).

---

## TreeTransform Integration

`SourceWalker` owns a `TreeTransform` instance created at [decompyle3/semantics/pysource.py:258-262]() and stored as `self.treeTransform`. It is invoked inside `build_ast()` after parsing and validation:

```python
transform_tree = self.treeTransform.transform(parse_tree, code, self.println)
```

`TreeTransform` is a standalone `GenericASTTraversal` subclass that runs as a distinct pass before `SourceWalker` begins its own traversal. It rewrites `ifstmt` nodes that match assertion patterns, resolves `if/elif/else` chains, normalizes `mkfunc` nodes to include docstrings, strips pseudo-opcodes like `_come_froms`, and performs other structural simplifications that make the subsequent source-generation traversal straightforward.

Sources: [decompyle3/semantics/pysource.py:258-262](), [decompyle3/semantics/pysource.py:1034-1040](), [decompyle3/semantics/transform.py:93-143]()

For a full description, see [Tree Transformation](#5.4).

---

# Page: SourceWalker

# SourceWalker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents the `SourceWalker` class — the final stage of the decompilation pipeline. `SourceWalker` takes a transformed `SyntaxTree` and emits Python source text to a `StringIO` stream. It coordinates the template engine, indentation, operator precedence, and all nonterminal-specific rendering logic.

For the preceding stage that produces the `SyntaxTree` that `SourceWalker` receives, see [Tree Transformation](#5.4). For the nonterminal-specific rendering methods that live in a separate mixin but are composed into `SourceWalker`, see [Nonterminal Actions](#5.2). For comprehension and generator expression handling, see [Comprehensions and Generator Expressions](#5.3). For how version-specific rules are loaded into `SourceWalker` at runtime, see [Version Customization](#5.5).

---

## Class Composition

`SourceWalker` is assembled from three base classes. Each contributes a distinct responsibility.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class GenericASTTraversal {
        +preorder(node)
        +prune()
        +typestring(node)
    }
    class NonterminalActions {
        +n_assign()
        +n_classdef()
        +n_return()
        +n_LOAD_CONST()
        +"n_*() methods"
    }
    class ComprehensionMixin {
        +closure_walk()
        +comprehension_walk()
        +n_set_comp()
        +n_genexpr()
    }
    class SourceWalker {
        +version : tuple
        +prec : int
        +indent : str
        +params : dict
        +treeTransform : TreeTransform
        +p : Python37Parser
        +p_lambda : Python37LambdaParser
        +build_ast()
        +gen_source()
        +traverse()
        +template_engine()
        +default()
        +customize()
        +_get_mapping()
    }
    GenericASTTraversal <|-- SourceWalker
    NonterminalActions <|-- SourceWalker
    ComprehensionMixin <|-- SourceWalker
```

Sources: [decompyle3/semantics/pysource.py:196-311]()

| Base Class | Source File | Role |
|---|---|---|
| `GenericASTTraversal` | `spark_parser` (external) | Tree traversal engine; calls `n_*` methods and `default()` |
| `NonterminalActions` | `decompyle3/semantics/n_actions.py` | `n_*` handler methods for specific grammar nonterminals |
| `ComprehensionMixin` | `decompyle3/semantics/gencomp.py` | List/set/dict comprehension and genexpr walking |

---

## Constructor

`SourceWalker.__init__` in [decompyle3/semantics/pysource.py:205-311]() accepts:

| Parameter | Type | Purpose |
|---|---|---|
| `version` | `tuple` | Python version of the bytecode being decompiled |
| `out` | IO-like | Destination for generated source text |
| `scanner` | scanner instance | Used to scan nested code objects (e.g., class bodies) |
| `showast` | `dict` | Controls AST debug output (`before`/`after` phases) |
| `debug_parser` | `dict` | Parser debug flags forwarded to `get_python_parser` |
| `compile_mode` | `str` | `"exec"`, `"single"`, or `"lambda"` |
| `python_implementation` | enum | CPython vs. PyPy — affects rule selection |
| `linestarts` | `dict` | Maps bytecode offsets to line numbers |
| `tolerate_errors` | `bool` | Whether to continue on decompile errors |

Key objects created during `__init__`:

- `self.p` — the main parser, created via `get_python_parser(version, ...)`. Used in `build_ast`.
- `self.p_lambda` — lazily initialized lambda parser; created on first lambda decompilation.
- `self.treeTransform` — a `TreeTransform` instance that runs before source generation.
- `self.prec` — initialized to `NO_PARENTHESIS_EVER` (100), then adjusted throughout traversal.

The final call in `__init__` is `customize_for_version(self, python_implementation, version)`, which populates `TABLE_DIRECT` and installs version-specific `n_*` methods directly on `self`.

Sources: [decompyle3/semantics/pysource.py:205-311]()

---

## Entry Points

There are three main entry points into `SourceWalker`, called in sequence during a normal decompilation.

**Data flow through SourceWalker entry points:**

```mermaid
flowchart TD
    TOKENS["Token list + customize dict"]
    BUILD["build_ast(tokens, customize, code)"]
    PARSE["python_parser.parse(p, tokens, customize)"]
    CHECK["checker(ast)\ncheck_ast.py"]
    TRANSFORM["treeTransform.transform(parse_tree, code)"]
    AST["Transformed SyntaxTree"]
    GENSRC["gen_source(tree, name, customize)"]
    CUST["customize(customize)\nupdates TABLE_R"]
    TRAVERSE["traverse(node)"]
    PREORDER["preorder(node)\nGenericASTTraversal"]
    OUTPUT["StringIO source text"]

    TOKENS --> BUILD
    BUILD --> PARSE
    PARSE --> CHECK
    CHECK --> TRANSFORM
    TRANSFORM --> AST
    AST --> GENSRC
    GENSRC --> CUST
    GENSRC --> TRAVERSE
    TRAVERSE --> PREORDER
    PREORDER --> OUTPUT
```

Sources: [decompyle3/semantics/pysource.py:963-1100]()

### `build_ast`

[decompyle3/semantics/pysource.py:998-1100]()

Converts a flat token list into a transformed `SyntaxTree`. Steps:

1. **Lambda mode**: renames `RETURN_VALUE` → `RETURN_VALUE_LAMBDA`, appends `LAMBDA_MARKER`, uses `self.p_lambda`.
2. **Normal mode**: optionally strips the terminal `return None` from top-level modules.
3. Calls `python_parser.parse(p, tokens, customize, is_lambda)` to produce the raw parse tree.
4. Calls `checker(ast)` to validate structural constraints (e.g., `break`/`continue` placement).
5. Calls `self.treeTransform.transform(parse_tree, code, self.println)` to produce the simplified AST.
6. Returns the transformed tree.

### `gen_source`

[decompyle3/semantics/pysource.py:963-997]()

Converts a `SyntaxTree` into source text written to `self.f`. Steps:

1. Calls `self.customize(customize)` to register variable-arity `CALL_FUNCTION_*` entries in `TABLE_R`.
2. Calls `self.traverse(tree, is_lambda=is_lambda)` to collect the source text string.
3. Writes the collected text using `self.write` (for lambdas/f-strings) or `self.println` (for normal code).

### `traverse`

[decompyle3/semantics/pysource.py:421-439]()

Renders a subtree to a fresh `StringIO` and returns the result as a string. Used internally when a subexpression must be rendered independently (e.g., for function arguments or class bodies):

1. Pushes the current `params` dict onto `self.param_stack`.
2. Creates a new `params` dict with a fresh `StringIO` as `"f"`.
3. Calls `self.preorder(node)` to perform the traversal.
4. Retrieves the string from the `StringIO` via `self.f.getvalue()`.
5. Pops `params` off the stack, restoring the outer context.

The `params` dict and `param_stack` together implement a lightweight context stack, allowing nested traversals without clobbering the outer output stream.

---

## The Template Engine

`template_engine` in [decompyle3/semantics/pysource.py:616-791]() is the core rendering function. It is called by `default()` when a node's kind has an entry in `TABLE_DIRECT` or `TABLE_R`.

### How `TABLE_DIRECT` Works

`TABLE_DIRECT` in [decompyle3/semantics/consts.py:187-540]() maps grammar nonterminal names to format entries. A format entry is a tuple where the first element is a format string and remaining elements are arguments.

Example entries:

```
"assign":  ("%|%c = %p\n",  -1,  (0, ("expr", "branch_op"), 39))
"for":     ("%|for %c in %c:\n%+%c%-\n\n",  (3, "store"),  (1, "expr"),  (4, "for_block"))
"break":   ("%|break\n",)
```

The `escape` regex in `consts.py` drives the parser inside `template_engine`.

### Format Specifiers Reference

| Specifier | Arguments | Behavior |
|---|---|---|
| `%c` | `int` or `(int, str)` | Recursively traverse `node[index]`; optional type assertion |
| `%p` | `(int, int)` or `(int, str, int)` | Like `%c` but sets `self.prec` to the given precedence value |
| `%C` | `(low, high, sep)` | Traverse `node[low:high]`, joining with `sep` |
| `%P` | `(low, high, sep, prec)` | Like `%C` but sets `self.prec` |
| `%D` | `(low, high, sep)` | Like `%C` but skips empty (epsilon) children |
| `%\|` | none | Write `self.indent` |
| `%+` | none | Increment indentation (`indent_more()`) |
| `%-` | none | Decrement indentation (`indent_less()`) |
| `%,` | none | Append `,` if a single-element unpack is present |
| `%{EXPR}` | none | `eval(EXPR)` in the context of `node.__dict__` |
| `%[N]{EXPR}` | varies | Navigate to `node[N]` before evaluating `EXPR` |
| `%%` | none | Literal `%` |

Sources: [decompyle3/semantics/pysource.py:56-131](), [decompyle3/semantics/pysource.py:616-791]()

### How `default()` Selects a Table

`default(node)` in [decompyle3/semantics/pysource.py:793-804]() is the fallback called when no `n_*` method exists for a node:

1. Calls `self._get_mapping(node)` which returns `(table, *index_path)`.
2. Navigates down the index path to find the lookup key.
3. Looks up `key.kind` in `table`.
4. Calls `template_engine(table[key.kind], node)`.
5. Calls `self.prune()` to stop `GenericASTTraversal` from recursing further.

**TABLE_DIRECT vs. TABLE_R lookup:**

```mermaid
flowchart TD
    NODE["node (SyntaxTree)"]
    GETMAP["_get_mapping(node)"]
    DIRECT["TABLE_DIRECT\nkey = node itself\n(most common)"]
    TABLE_R["TABLE_R\nkey = last child of node"]
    FOUND["table[key.kind] found?"]
    TEMPLATE["template_engine(entry, node)"]
    PRUNE["prune()"]
    SKIP["skip (no output)"]

    NODE --> GETMAP
    GETMAP --> DIRECT
    GETMAP --> TABLE_R
    DIRECT --> FOUND
    TABLE_R --> FOUND
    FOUND -- yes --> TEMPLATE
    TEMPLATE --> PRUNE
    FOUND -- no --> SKIP
```

Sources: [decompyle3/semantics/pysource.py:793-888](), [decompyle3/semantics/consts.py:182-540]()

---

## Indentation Management

Indentation is tracked in `self.indent` (a string of spaces), which is backed by `self.params["indent"]`.

| Method | Signature | Effect |
|---|---|---|
| `indent_more` | `(indent=TAB)` | Appends `TAB` (`"    "`) to `self.indent` |
| `indent_less` | `(indent=TAB)` | Removes last `len(indent)` chars from `self.indent` |
| `indent_if_source_nl` | `(line_number, indent_spaces)` | Writes newline + indent if line number changed |

`TAB = " " * 4` and `INDENT_PER_LEVEL = " "` (one extra space) are defined in [decompyle3/semantics/consts.py:177-180]().

In format strings, `%+` and `%-` call `indent_more()` and `indent_less()` respectively, while `%|` writes the current `self.indent`. This pattern appears consistently in block-producing rules:

```
"for": ("%|for %c in %c:\n%+%c%-\n\n", ...)
```

This writes `for ... in ...:\n`, then increases indent, renders the body, then decreases indent.

Sources: [decompyle3/semantics/pysource.py:415-420](), [decompyle3/semantics/consts.py:177-180]()

---

## Operator Precedence Management

`SourceWalker` uses an integer `self.prec` to decide when to emit parentheses around subexpressions.

- `self.prec` is initialized to `NO_PARENTHESIS_EVER = 100` in `__init__`.
- The `PRECEDENCE` dict in [decompyle3/semantics/consts.py:51-130]() assigns a numeric level to each expression kind (higher number = lower precedence in the grammar sense; parentheses appear when a child has higher precedence value than its context).
- When a `%p` specifier is processed in `template_engine`, `self.prec` is temporarily set to the specified value, the child node is traversed, and then `self.prec` is restored.
- Individual `n_*` methods also save and restore `self.prec` around specific sub-traversals (e.g., the `n_call` handler in `customize37.py`).

**Selected precedence values:**

| Expression type | Precedence value |
|---|---|
| `named_expr` (`:=`) | 40 |
| `lambda_body` | 32 |
| `yield` | 30 |
| `if_exp` | 28 |
| `or` | 26 |
| `and` | 24 |
| `not` | 22 |
| `compare` | 20 |
| `call` | 2 |
| `dict`, `list`, `generator_exp` | 0 |
| `NO_PARENTHESIS_EVER` | 100 |
| `PARENTHESIS_ALWAYS` | -2 |

Sources: [decompyle3/semantics/consts.py:27-130](), [decompyle3/semantics/pysource.py:700-728]()

---

## Output Writing

`SourceWalker` uses a deferred-newline buffering strategy to avoid spurious blank lines.

**`write(*data)`** [decompyle3/semantics/pysource.py:441-471]()
- Counts leading newlines and stores them in `self.pending_newlines`.
- Counts trailing newlines and buffers them instead of writing immediately.
- Flushes `pending_newlines` only when non-newline content arrives.

**`println(*data)`** [decompyle3/semantics/pysource.py:473-476]()
- Calls `write(*data)` then ensures `self.pending_newlines >= 1`.

This design allows multiple consecutive `println` calls (from nested statement handlers) to collapse into the correct number of blank lines rather than accumulating unbounded newlines.

The output stream `self.f` is a property backed by `self.params["f"]`, so `traverse()` can swap it out for a fresh `StringIO` without disrupting the outer `self.f`.

Sources: [decompyle3/semantics/pysource.py:379-406](), [decompyle3/semantics/pysource.py:441-476]()

---

## The `customize` Method

`customize(customize)` in [decompyle3/semantics/pysource.py:806-888]() is called by `gen_source` before each traversal. It populates `TABLE_R` with entries for variable-arity call instructions that are only known at scan time (e.g., `CALL_FUNCTION_3`, `CALL_FUNCTION_KW_2`).

The `customize` dict is produced by the scanner's `ingest()` method and passed through the parsing pipeline. Keys are opcode names suffixed with their argument count; values are argument counts or other metadata.

For example, when `CALL_FUNCTION_3` appears in the token stream, `customize` adds:

```
TABLE_R["CALL_FUNCTION_3"] = ("%c(%P)", (0, "expr"), (1, -1, ", ", PRECEDENCE["yield"]-1))
```

Special cases handled:
- `CALL_METHOD_*` — used in PyPy and Python 3.7+.
- `CALL_FUNCTION_KW_*` — keyword-only argument calls.
- `CALL_FUNCTION_VAR*` / `CALL_FUNCTION_VAR_KW` — Python 3.4/3.5 variadic forms.

Sources: [decompyle3/semantics/pysource.py:806-888]()

---

## `build_class` and Class Body Decompilation

`build_class(code)` in [decompyle3/semantics/pysource.py:891-961]() handles the special case of decompiling a class body. Because class bodies are nested code objects, this method:

1. Wraps the raw code object in a `Code` helper to run the scanner.
2. Calls `build_ast` recursively on the class body tokens.
3. Strips internal-only statements (`__module__ = __name__`, `__qualname__ = ...`) when `self.hide_internal` is `True`.
4. Extracts and emits any `global`/`nonlocal` declarations.
5. Calls `gen_source` on the body tree.

The `self.classes` stack tracks the current class nesting, and `self.currentclass` holds the current class name for use by `n_*` methods that need to know the class context.

Sources: [decompyle3/semantics/pysource.py:891-961]()

---

## State Summary

The following diagram maps the key instance attributes of `SourceWalker` to their roles.

**SourceWalker instance state:**

```mermaid
graph LR
    SW["SourceWalker instance"]

    SW --> version["version : tuple\nPython version being decompiled"]
    SW --> prec["prec : int\nCurrent operator precedence threshold"]
    SW --> params["params : dict\nf, indent, is_lambda, _globals, _nonlocals"]
    SW --> param_stack["param_stack : list\nSaved params from outer traverse() calls"]
    SW --> pending_newlines["pending_newlines : int\nDeferred newline buffer"]
    SW --> treeTransform["treeTransform : TreeTransform\nRuns before gen_source"]
    SW --> p["p : Python37Parser / Python38Parser\nMain parser instance"]
    SW --> p_lambda["p_lambda : Python37LambdaParser\nLazy lambda parser"]
    SW --> scanner["scanner : Scanner37 / Scanner38\nUsed to scan nested code objects"]
    SW --> compile_mode["compile_mode : str\nexec | single | lambda"]
    SW --> in_format_string["in_format_string : str or None\nTracks f-string context"]
    SW --> hide_internal["hide_internal : bool\nSuppresses __module__, __qualname__"]
    SW --> classes["classes : list\nClass nesting stack"]
    SW --> linestarts["linestarts : dict\nOffset to line number map"]
```

Sources: [decompyle3/semantics/pysource.py:244-311]()

---

## Interaction with Version Customization

At the end of `__init__`, `customize_for_version(self, python_implementation, version)` from [decompyle3/semantics/customize.py]() is called. This function dispatches to `customize_for_version3`, `customize_for_version37`, and `customize_for_version38` in a version-layered chain.

Each of these functions:

- Calls `TABLE_DIRECT.update({...})` to add version-specific format entries.
- Calls `TABLE_R.update({...})` for version-specific `TABLE_R` entries.
- Assigns closures directly to `self.n_something = some_closure` to install per-instance `n_*` handlers that override or extend the mixin methods.
- Updates `PRECEDENCE` values for version-specific nonterminals.

For example, in `customize_for_version37` [decompyle3/semantics/customize37.py:48-807](), handlers like `n_call`, `n_classdef36`, `n_attribute37`, and many others are installed as closures. This pattern allows version-specific behavior without subclassing `SourceWalker` for each version.

See [Version Customization](#5.5) for a full description of these functions.

Sources: [decompyle3/semantics/pysource.py:310-311](), [decompyle3/semantics/customize37.py:48-807](), [decompyle3/semantics/customize3.py:28-200]()

---

# Page: Nonterminal Actions

# Nonterminal Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug30/02_while1_if_while1.py](test/simple_source/bug30/02_while1_if_while1.py)
- [test/simple_source/bug31/04_def_annotate.py](test/simple_source/bug31/04_def_annotate.py)
- [test/simple_source/bug35/04_call_function.py](test/simple_source/bug35/04_call_function.py)
- [test/simple_source/bug36/05_call_star_kw.py](test/simple_source/bug36/05_call_star_kw.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents the `NonterminalActions` mixin class defined in [decompyle3/semantics/n_actions.py](), which provides the procedural semantic handlers for individual grammar nonterminals during source-text generation.

`NonterminalActions` is one of three base classes of `SourceWalker`. It handles nonterminals that are too complex for the table-driven `TABLE_DIRECT` format strings — cases requiring conditional logic, loops, or calls to sub-routines like `make_function36`. For the overall `SourceWalker` architecture and how `TABLE_DIRECT` templates work, see [SourceWalker](#5.1). For version-specific handlers that are injected at runtime, see [Version Customization](#5.5). For comprehension-specific handlers, see [Comprehensions and Generator Expressions](#5.3).

---

## The `n_*` Method Convention

The spark-parser `GenericASTTraversal` base class drives tree traversal. For each node visited, it looks up a method by name on `self`. The lookup order for a node of kind `"foo"` is:

1. **`n_foo(node)`** — called *before* children are recursed. The method may call `self.prune()` to suppress child traversal entirely, or do custom output and prune, or call `self.default(node)` to fall through to the table.
2. **`n_foo_exit(node)`** — if present, called *after* all children are visited.
3. **`self.default(node)`** — if no `n_foo` method exists, the traversal falls through to the template engine, which looks up the node kind in `TABLE_DIRECT` or `TABLE_R`.

All `n_*` methods in `NonterminalActions` have this signature:

```python
def n_<nonterminal>(self, node: SyntaxTree) -> None:
```

They must call `self.prune()` (or raise `GenericASTTraversalPruningException`) to stop child traversal, or do nothing and allow the default traversal to proceed.

**Sources:** [decompyle3/semantics/n_actions.py:38-48](), [decompyle3/semantics/pysource.py:793-804]()

---

## Dispatch Flow

**Diagram: How a nonterminal node is dispatched during tree traversal**

```mermaid
flowchart TD
    A["preorder(node)"] --> B{"hasattr(self, 'n_' + node.kind)?"}
    B -- Yes --> C["call n_NONTERMINAL(node)"]
    C --> D{"self.prune() called?"}
    D -- Yes --> E["stop: do not recurse into children"]
    D -- No --> F["recurse into children normally"]
    B -- No --> G["default(node)"]
    G --> H{"node.kind in TABLE_DIRECT or TABLE_R?"}
    H -- Yes --> I["template_engine(table[node.kind], node)\nself.prune()"]
    H -- No --> J["recurse into children (no output)"]
    F --> K{"hasattr(self, 'n_' + node.kind + '_exit')?"}
    K -- Yes --> L["call n_NONTERMINAL_exit(node)"]
    K -- No --> M["done"]
    L --> M
```

**Sources:** [decompyle3/semantics/pysource.py:793-804](), [decompyle3/semantics/pysource.py:411-413]()

---

## `NonterminalActions` Class Overview

`NonterminalActions` is defined entirely in [decompyle3/semantics/n_actions.py](). It is mixed into `SourceWalker` in [decompyle3/semantics/pysource.py:196]():

```python
class SourceWalker(GenericASTTraversal, NonterminalActions, ComprehensionMixin):
    ...
```

Because Python MRO resolves left-to-right, `GenericASTTraversal` provides the traversal engine, and `NonterminalActions` provides the `n_*` handlers that override the default traversal for specific nonterminals.

**Diagram: Key components of `NonterminalActions` and their code locations**

```mermaid
classDiagram
    class NonterminalActions {
        +n_alias(node)
        +n_assign(node)
        +n_assign2(node)
        +n_assign3(node)
        +n_classdef(node)
        +n_classdef36(node)
        +n_dict(node)
        +n_docstring(node)
        +n_exec_stmt(node)
        +n_import(node)
        +n_import_from(node)
        +n_list(node)
        +n_LOAD_CONST(node)
        +n_mkfunc(node)
        +n_mkfunc_annotate(node)
        +n_return(node)
        +n_return_if_stmt(node)
        +n_set(node)
        +n_store(node)
        +n_tuple(node)
        +n_unpack(node)
        +n_yield(node)
    }
    class make_function36 {
        <<module function>>
        +make_function36(self, node, is_lambda, nested, code_node)
    }
    NonterminalActions ..> make_function36 : "n_mkfunc calls"
```

**Sources:** [decompyle3/semantics/n_actions.py:38-70](), [decompyle3/semantics/make_function36.py]()

---

## Key Handlers

### Assignments: `n_assign`, `n_assign2`, `n_assign3`

These handle Python assignment statements. The grammar rule `assign ::= expr store` is covered by `TABLE_DIRECT`, but the multi-target forms `assign2` and `assign3` require explicit index manipulation because the operand order in bytecode differs from source order.

For example, `assign2 ::= expr expr ROT_TWO store store` corresponds to simultaneous assignment like `a, b = c, d`, and the handler reorders the children to emit correct source.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/consts.py:247-251]()

---

### Class Definitions: `n_classdef`, `n_classdef36`

Class definition nodes contain a `build_class` subnode that itself encodes the class body as a code object. The handler:

1. Extracts the class name from the node.
2. Calls `self.print_super_classes3(node)` to emit the base class list (including keyword arguments like `metaclass=`).
3. Calls `self.build_class(code)` to recursively parse and emit the class body.

`build_class` in [decompyle3/semantics/pysource.py:891-961]() is a top-level method on `SourceWalker` that:
- Constructs a `Code` object wrapping the class's code object.
- Calls `build_ast` to produce the class body's syntax tree.
- Strips internal assignments like `__module__ = __name__` when `self.hide_internal` is `True`.
- Detects and emits the docstring if present.
- Emits `global` and `nonlocal` declarations found via `find_globals_and_nonlocals`.
- Calls `gen_source` to emit the body statements.

The `n_classdef36` variant, also found in [decompyle3/semantics/customize37.py:809](), handles the Python 3.6+ form where `LOAD_BUILD_CLASS` is used.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/pysource.py:891-961](), [decompyle3/semantics/customize37.py:809-900]()

---

### Imports: `n_alias`, `n_import`, `n_import_from`

- **`n_alias`** [decompyle3/semantics/n_actions.py:49-69]() handles individual import names. It compares the imported module name (`iname`) to the name it is stored under (`sname`). If they differ, it emits `iname as sname`; otherwise just `iname`. It always ends with `self.prune()`.

- **`n_import`** and **`n_import_from`** handle full `import X` and `from X import Y` statements. The version-specific `import_from37` and `import_from38` nonterminals are handled instead via `TABLE_DIRECT` entries added in [decompyle3/semantics/customize37.py:307]().

**Sources:** [decompyle3/semantics/n_actions.py:49-69](), [decompyle3/semantics/customize37.py:307-317]()

---

### Return Statements: `n_return`, `n_return_if_stmt`

`n_return` suppresses the implicit `return None` that CPython appends to every function. The `SourceWalker` maintains `self.return_none`, a flag indicating whether the trailing `return None` should be emitted.

The logic is:
- Check whether the return node is `is_return_none()` (i.e., it returns the `None` constant).
- If yes, and `self.return_none` is `False`, call `self.prune()` without writing anything.
- Otherwise emit `return <expr>`.

`n_return_if_stmt` handles the `RETURN_END_IF` pseudo-opcode case used inside conditionals.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/pysource.py:478-491]()

---

### Constants: `n_LOAD_CONST`

`n_LOAD_CONST` handles the various constant types that `LOAD_CONST` can push:
- Strings: potentially emit with the `b""` prefix for bytes, or handle `FUTURE_UNICODE_LITERALS` flag.
- `None`, `True`, `False`: emit directly.
- Numeric types: use `better_repr()` from [decompyle3/util.py]() for accurate representation (especially for edge cases like negative zero, `inf`, `nan`).
- Code objects: should not appear directly; they are handled by `n_mkfunc` or comprehension handlers.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/pysource.py:292]()

---

### Collections: `n_dict`, `n_list`, `n_tuple`, `n_set`, `n_unpack`

These handle collection literal construction. The bytecode `BUILD_LIST_n`, `BUILD_TUPLE_n`, etc., have a suffix `_n` indicating the number of stack items to consume. The `n_list` and related handlers:
- Iterate over the child `expr` nodes.
- Write separators (`, `) between them.
- Add appropriate brackets (`[...]`, `(...)`, `{...}`).
- Handle the single-element tuple trailing comma case via the `%,` format specifier.

`n_unpack` handles the starred assignment target `*a` on the left-hand side of an assignment.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/consts.py:95-102]()

---

### Function Definitions: `n_mkfunc` and `make_function36`

`n_mkfunc` is the handler for the `mkfunc` nonterminal, which represents a function definition before it is stored. It delegates immediately to `make_function36`.

**Diagram: `n_mkfunc` → `make_function36` call flow**

```mermaid
flowchart TD
    A["n_mkfunc(node)\n[n_actions.py]"] --> B["make_function36(self, node, is_lambda, nested, code_node)\n[make_function36.py]"]
    B --> C{"Inspect MAKE_FUNCTION flags\n(bit 0: defaults, bit 1: kwonly defaults,\nbit 2: annotations, bit 3: closure)"}
    C --> D["Extract positional default values\nfrom node children"]
    C --> E["Extract keyword-only default values"]
    C --> F["Extract annotation dict\n(parameter names + types + return)"]
    C --> G["Extract closure variables\nfrom load_closure children"]
    D & E & F & G --> H["Emit 'def name(params):'\nusing code object's co_varnames,\nco_flags, co_annotations"]
    H --> I["Recursively call build_ast()\non the function's code object"]
    I --> J["Emit function body\nvia gen_source()"]
```

#### `make_function36` Detail

`make_function36` in [decompyle3/semantics/make_function36.py]() performs the following steps:

| Step | What it does |
|---|---|
| Flag inspection | Reads the `MAKE_FUNCTION` opcode's argument bitmask to determine which optional components are present |
| Default args | Walks backward through node children collecting `expr` nodes for positional defaults |
| KW-only defaults | Reads keyword-only parameter defaults from a `dict`-like subtree |
| Annotations | Reconstructs the annotation dict from `BUILD_CONST_KEY_MAP` or `kvlist` subtrees |
| Closure | Reads `LOAD_CLOSURE` tokens to determine which free variables form the closure |
| Signature | Reconstructs the parameter signature from `code.co_varnames`, `code.co_argcount`, `code.co_kwonlyargcount`, `co_flags`, and the extracted defaults/annotations |
| Body | Calls `self.build_ast()` then `self.gen_source()` on the function's inner code object |

The function object's code is found by locating the `LOAD_CODE` or `LOAD_LAMBDA` child node, then reading its `.attr` which holds the raw Python code object.

**Sources:** [decompyle3/semantics/make_function36.py](), [decompyle3/semantics/n_actions.py:34]()

---

### Stores: `n_store`

`n_store` handles the assignment target side. A `store` nonterminal wraps opcodes like `STORE_FAST`, `STORE_NAME`, `STORE_GLOBAL`, `STORE_DEREF`, `STORE_ATTR`, and `STORE_SUBSCR`. For most cases, `TABLE_DIRECT` has sufficient entries, but `n_store` provides special handling for cases where the target is a subscript or attribute access that needs parenthesis-aware formatting.

**Sources:** [decompyle3/semantics/n_actions.py](), [decompyle3/semantics/consts.py:182-185]()

---

## Interaction with `TABLE_DIRECT`

The two mechanisms — `n_*` methods and `TABLE_DIRECT` — are complementary. The rule is simple: if a nonterminal name has an `n_*` method, that method runs first and may prune further traversal. If it does not prune, `default()` still runs and consults the table. If no `n_*` method exists, `default()` runs directly.

**Diagram: `NonterminalActions` methods vs. `TABLE_DIRECT` entries**

```mermaid
flowchart LR
    subgraph "Procedural (n_actions.py)"
        direction TB
        na1["n_mkfunc → make_function36"]
        na2["n_classdef → build_class"]
        na3["n_alias → iname/sname logic"]
        na4["n_return → suppress implicit None"]
        na5["n_LOAD_CONST → better_repr()"]
        na6["n_list / n_dict / n_tuple / n_set"]
    end
    subgraph "Table-driven (consts.py TABLE_DIRECT)"
        direction TB
        td1["assign: '%|%c = %p\\n'"]
        td2["for: '%|for %c in %c:\\n%+%c%-'"]
        td3["break: '%|break\\n'"]
        td4["bin_op: '%c %c %c'"]
        td5["attribute: '%c.%[1]{pattr}'"]
        td6["call_stmt: '%|%p\\n'"]
    end
    A["preorder(node)"] --> B{"n_* method?"}
    B -- Yes --> C["Procedural (n_actions.py)"]
    B -- No --> D["default() → TABLE_DIRECT"]
    C --> na1 & na2 & na3 & na4 & na5 & na6
    D --> td1 & td2 & td3 & td4 & td5 & td6
```

**Sources:** [decompyle3/semantics/pysource.py:793-804](), [decompyle3/semantics/consts.py:187-500](), [decompyle3/semantics/n_actions.py:38-48]()

---

## Version-Specific `n_*` Methods

Some nonterminals only exist for specific Python versions. Rather than placing version-conditional logic inside `NonterminalActions`, the version-specific `n_*` handlers are injected as instance methods on `SourceWalker` at initialization time, inside the `customize_for_version37` and `customize_for_version38` functions.

For example, in [decompyle3/semantics/customize37.py](), these handlers are defined as closures and then assigned to `self`:

| Handler | Assigned at | Purpose |
|---|---|---|
| `n_call` | [customize37.py:727-807]() | Handles different `CALL_FUNCTION_*` variants |
| `n_classdef36` | [customize37.py:809]() | 3.6+ `LOAD_BUILD_CLASS`-based class defs |
| `n_async_call` | [customize37.py:613-622]() | Prefixes `async ` before call output |
| `n_attribute37` | [customize37.py:625-636]() | Adds parens when attribute base is a constant |
| `n_build_list_unpack` | [customize37.py:639-700]() | Emits `*arg` unpacking in calls |
| `n_await_expr` | [customize37.py:574-587]() | Routes async dict comprehensions |
| `n_and_parts` | [customize37.py:563-570]() | Collapses single-child `and_parts` |
| `n_or_parts` | [customize37.py:592-600]() | Collapses single-child `or_parts` |
| `n_c_with` | [customize37.py:703-710]() | Normalizes `c_with` to `with` |
| `n_assert_invert` | [customize37.py:605-610]() | Converts `testtrue` kind to `assert` |

These injected methods behave identically to those in `NonterminalActions` — they are resolved by `hasattr(self, 'n_' + node.kind)` during traversal. For further detail on how these are injected, see [Version Customization](#5.5).

**Sources:** [decompyle3/semantics/customize37.py:563-807](), [decompyle3/semantics/pysource.py:309-310]()

---

## `make_function36.py` Reference

The `make_function36` function in [decompyle3/semantics/make_function36.py]() is the central routine for reconstructing any Python 3.6+ function definition from its `mkfunc` parse tree node.

### MAKE_FUNCTION Flags

The `MAKE_FUNCTION` opcode in Python 3.6+ encodes a bitmask in its argument:

| Bit | Value | Meaning |
|---|---|---|
| 0 | 1 | Positional-or-keyword default values tuple present |
| 1 | 2 | Keyword-only parameter defaults dict present |
| 2 | 4 | Parameter annotations dict present |
| 3 | 8 | Closure (`__closure__`) present — `LOAD_CLOSURE` instructions precede `MAKE_FUNCTION` |

`make_function36` reads these bits to determine how many children of the `mkfunc` node to consume for each component, then reconstructs the signature and body.

### Closure Reconstruction

When bit 3 is set, the `load_closure` subtree contains one or more `LOAD_CLOSURE` tokens, each naming a free variable. The function emits these as part of the function signature (they appear in `co_freevars` of the code object) and verifies they match `code.co_freevars`.

### Annotation Reconstruction

When bit 2 is set, a `kvlist` or `BUILD_CONST_KEY_MAP` subtree encodes parameter annotations as `{param_name: type_expr, ...}`. `make_function36` reads this dict and attaches each annotation to the appropriate parameter in the emitted signature, and handles the `return` key specially as the return annotation.

**Sources:** [decompyle3/semantics/make_function36.py](), [decompyle3/scanners/scanner37base.py:180-183]()

---

# Page: Comprehensions and Generator Expressions

# Comprehensions and Generator Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/decompyle3-tokens](bin/decompyle3-tokens)
- [decompyle3/bin/decompile_tokens.py](decompyle3/bin/decompile_tokens.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_custom.py](decompyle3/parsers/p37/lambda_custom.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/full_custom.py](decompyle3/parsers/p38/full_custom.py)
- [decompyle3/parsers/p38/lambda_custom.py](decompyle3/parsers/p38/lambda_custom.py)
- [decompyle3/parsers/p38pypy/full_custom.py](decompyle3/parsers/p38pypy/full_custom.py)
- [decompyle3/parsers/p38pypy/lambda_custom.py](decompyle3/parsers/p38pypy/lambda_custom.py)
- [decompyle3/parsers/p38pypy/lambda_expr.py](decompyle3/parsers/p38pypy/lambda_expr.py)
- [decompyle3/parsers/parse_heads.py](decompyle3/parsers/parse_heads.py)
- [decompyle3/parsers/reduce_check/ifelsestmt.py](decompyle3/parsers/reduce_check/ifelsestmt.py)
- [decompyle3/parsers/reduce_check/iflaststmt.py](decompyle3/parsers/reduce_check/iflaststmt.py)
- [decompyle3/parsers/reduce_check/ifstmt.py](decompyle3/parsers/reduce_check/ifstmt.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/gencomp.py](decompyle3/semantics/gencomp.py)
- [decompyle3/semantics/helper.py](decompyle3/semantics/helper.py)
- [decompyle3/semantics/n_actions.py](decompyle3/semantics/n_actions.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc](test/bytecode_3.8pypy/exec/00_while_true_passpy38.pyc)
- [test/bytecode_3.8pypy/run/00_importpy38.pyc](test/bytecode_3.8pypy/run/00_importpy38.pyc)
- [test/simple_source/bug30/06_listcomp.py](test/simple_source/bug30/06_listcomp.py)
- [test/simple_source/bug31/06_listcomp.py](test/simple_source/bug31/06_listcomp.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



## Purpose and Scope

This page documents how `decompyle3` reconstructs Python comprehensions and generator expressions from bytecode. The core challenge is that in Python 3, all of these constructs are compiled as nested, anonymous code objects that look like function calls in bytecode — but must be emitted as inline syntax in source.

This page covers the `ComprehensionMixin` class ([decompyle3/semantics/gencomp.py]()) and supporting code in [decompyle3/semantics/customize3.py]() and [decompyle3/semantics/customize37.py](). For the general `SourceWalker` architecture and how mixins are combined, see [5.1](#5.1). For how grammar rules for comprehension-producing opcodes are added dynamically, see [4.1](#4.1) and [4.2](#4.2).

---

## The Core Problem: Hidden Code Objects

In Python 3, every comprehension or generator expression is compiled into a separate, nested `co` (code object). A list comprehension like `[x * 2 for x in iterable if x > 0]` compiles to roughly:

1. `LOAD_LISTCOMP` — push a reference to the comprehension's code object
2. `LOAD_STR` — push the name string `<listcomp>`
3. `MAKE_FUNCTION` — assemble the code object into a function
4. `GET_ITER` on the input iterable
5. `CALL_FUNCTION_1` — invoke the hidden function

The decompiler must detect this pattern, recursively decompile the inner code object, and merge the result back as an inline expression — discarding all the invisible function-call scaffolding.

**Sources:** [decompyle3/semantics/gencomp.py:33-45](), [decompyle3/semantics/customize3.py:75-93]()

---

## SourceWalker Composition

`SourceWalker` inherits from `ComprehensionMixin` alongside `NonterminalActions` and `GenericASTTraversal`. All three classes contribute `n_*` methods that handle specific grammar nonterminals. The comprehension-specific methods live in `ComprehensionMixin`.

**Diagram: ComprehensionMixin in SourceWalker**

```mermaid
classDiagram
    class GenericASTTraversal {
        +preorder(node)
        +prune()
    }
    class NonterminalActions {
        +n_assign()
        +n_classdef()
        +n_return()
    }
    class ComprehensionMixin {
        +closure_walk(node, collection_index)
        +comprehension_walk(node, iter_index, collection_index)
        +get_comprehension_function(node, code_index)
        +n_set_comp(node)
        +n_genexpr(node)
    }
    class SourceWalker {
        +version: tuple
        +compile_mode: str
        +scanner
        +p_lambda
        +build_ast()
        +gen_source()
        +traverse()
    }

    GenericASTTraversal <|-- SourceWalker
    NonterminalActions <|-- SourceWalker
    ComprehensionMixin <|-- SourceWalker
```

**Sources:** [decompyle3/semantics/pysource.py:196-196](), [decompyle3/semantics/gencomp.py:33-43]()

---

## Grammar Nonterminals for Comprehensions

The parser produces named nonterminals for each comprehension type. These names are the bridge between parse tree and semantic action:

| Nonterminal | Comprehension type | Handler method |
|---|---|---|
| `list_comp` | `[expr for ...]` | `listcomp_closure3` (customize3) |
| `set_comp` | `{expr for ...}` | `n_set_comp` (ComprehensionMixin) |
| `dict_comp` | `{k: v for ...}` | `n_set_comp` with `compile_mode="dictcomp"` |
| `generator_exp` | `(expr for ...)` | `n_genexpr` (ComprehensionMixin) |
| `genexpr_func` | inner generator func | walked by `closure_walk` |
| `dict_comp_func` | inner dict comp func | walked by `closure_walk` |
| `set_comp_func` | inner set comp func | walked by `closure_walk` |
| `dict_comp_async` | `{k: v async for ...}` | `n_await_expr` → `n_set_comp` |

Inside the inner (nested) code object, comprehension bodies and iteration are expressed via these nonterminals:

| Nonterminal | Meaning |
|---|---|
| `comp_iter` | iteration chain inside a comprehension |
| `comp_body` | the expression being collected |
| `gen_comp_body` | generator body |
| `dict_comp_body` | `k: v` pair |
| `comp_if` | `if condition` filter |
| `comp_if_not` | `if not condition` filter |
| `comp_for` | `for var in iterable` inside comprehension |
| `list_for` | `for` inside list comprehension |
| `list_if37` | Python 3.7 `if` filter in list comp |

`comp_body` is mapped in `TABLE_DIRECT` as an empty string (`("",)`), meaning it is intentionally silent — its children are printed directly by the comprehension walk logic without the nonterminal itself generating any output.

**Sources:** [decompyle3/semantics/consts.py:308-344](), [decompyle3/semantics/customize37.py:323-330](), [decompyle3/parsers/p37/lambda_custom.py:93-107]()

---

## Grammar Rule Addition: Dynamic Comprehension Rules

Comprehension grammar rules are added dynamically in `customize_grammar_rules37` (and `customize_grammar_rules38`) when the scanner has seen specific opcodes. The key opcodes are:

- `LOAD_LISTCOMP` → adds rules for `list_comp`
- `LOAD_SETCOMP` → adds rules for `set_comp`
- `LOAD_DICTCOMP` → adds rules for `dict_comp`
- `LOAD_GENEXPR` → adds rules for `generator_exp`
- `MAKE_FUNCTION_CLOSURE` → adds closure-form rules for dict/set comprehensions

Example closure rule added when `MAKE_FUNCTION_CLOSURE` and `LOAD_DICTCOMP` are both present:

```
dict_comp ::= load_closure LOAD_DICTCOMP LOAD_STR
              MAKE_FUNCTION_CLOSURE expr
              GET_ITER CALL_FUNCTION_1
```

**Sources:** [decompyle3/parsers/p37/lambda_custom.py:92-108](), [decompyle3/parsers/p37/base.py:130-200]()

---

## `closure_walk`: Dict and Set Comprehensions

`closure_walk` in `ComprehensionMixin` handles the case where a comprehension is implemented as a Python closure (using `MAKE_FUNCTION_CLOSURE`). This is the common case for dict and set comprehensions.

**Diagram: closure_walk execution flow**

```mermaid
flowchart TD
    entry["closure_walk(node, collection_index)"]
    get_func["get_comprehension_function(node, code_index)\nbuild inner AST via build_ast()"]
    strip["Strip single-child reductions\nfrom stmts / lambda_start"]
    dispatch["Determine tree.kind:\ngenexpr_func_async | genexpr_func\ndict_comp_func | set_comp_func | set_comp"]
    extract["Extract: store (loop variable)\niter_index\ncollection"]
    walk_iter["Walk comp_iter chain:\n- list_for / comp_for: update store\n- comp_if / comp_if_not: set if_condition\n- list_if / list_if_not: set if_condition"]
    find_body["Find innermost node:\nassert comp_body or set_comp_body"]
    emit["Write: open_char\ntraverse(collection)\nfor traverse(store) in ...\n[if traverse(if_condition)]\nbody_expr\nclose_char"]

    entry --> get_func
    get_func --> strip
    strip --> dispatch
    dispatch --> extract
    extract --> walk_iter
    walk_iter --> find_body
    find_body --> emit
```

Key details of `closure_walk`:

- `code_index` is `0` if `node[0] == "load_genexpr"`, otherwise `1`.
- `collection` is obtained from `node[collection_index]`, unwrapping a `get_iter` wrapper if present.
- The `comp_iter` chain is walked iteratively. Each step descends one level and may update `store` (for nested `for` clauses) or set `if_condition`.
- The final node must be either `comp_body` or `set_comp_body`.

**Sources:** [decompyle3/semantics/gencomp.py:44-129]()

---

## `comprehension_walk`: List Comprehensions and Generator Expressions

`comprehension_walk` handles the simpler (non-closure) form of comprehensions, where the comprehension code object is a direct argument to `MAKE_FUNCTION` rather than a closure. It is also used for generator expressions via `n_genexpr`.

The method signature is:
```
comprehension_walk(node, iter_index, collection_index)
```

Where:
- `iter_index` — position of the `comp_iter` subtree in the inner function tree
- `collection_index` — position of the source iterable in the outer call node

**Sources:** [decompyle3/semantics/gencomp.py:33-43]()

---

## `listcomp_closure3`: List Comprehensions in Python 3

List comprehensions in Python 3 use a separate handling path. `listcomp_closure3` is defined in `customize_for_version3` ([decompyle3/semantics/customize3.py:75-93]()) and attached dynamically as `self.n_listcomp` (or a variant) on the `SourceWalker` instance.

Its logic:
1. Sets `self.prec = 27`.
2. Extracts the nested code object from `node[1].attr`.
3. Wraps it in a `Code` object: `Code(code_obj, self.scanner, self.currentclass, ...)`.
4. Calls `self.build_ast(code._tokens, code._customize, code, is_lambda=is_lambda_mode(self.compile_mode))`.
5. Applies `self.customize(code._customize)`.
6. Writes `[`, traverses the decompiled body, writes `]`.

The `is_lambda_mode` helper ([decompyle3/semantics/helper.py]()) checks whether `compile_mode` is `"lambda"`, which controls which parser is used for the inner AST.

**Sources:** [decompyle3/semantics/customize3.py:75-105](), [decompyle3/semantics/helper.py:1-50]()

---

## `n_set_comp` and `n_genexpr`

These `n_*` methods on `ComprehensionMixin` are the entry points called by `SourceWalker.preorder` when it encounters `set_comp` or `genexpr_func` nonterminals.

They delegate to either `closure_walk` or `comprehension_walk` depending on the node structure. The `compile_mode` attribute on `SourceWalker` is temporarily adjusted to the appropriate mode (`"dictcomp"`, `"genexpr"`, etc.) before entering the inner code walk, then restored afterward.

**Diagram: Nonterminal → method dispatch for comprehensions**

```mermaid
flowchart LR
    set_comp_node["set_comp\nnonterminal node"]
    dict_comp_node["dict_comp\nnonterminal node"]
    genexpr_node["generator_exp\nnonterminal node"]
    listcomp_node["list_comp\nnonterminal node"]
    dict_comp_async_node["dict_comp_async\nnonterminal node"]

    n_set_comp["ComprehensionMixin.n_set_comp()"]
    n_genexpr["ComprehensionMixin.n_genexpr()"]
    listcomp_closure3["customize3.listcomp_closure3()"]
    n_await_expr["customize37.n_await_expr()"]

    closure_walk["ComprehensionMixin.closure_walk()"]
    comprehension_walk["ComprehensionMixin.comprehension_walk()"]
    build_ast_inner["SourceWalker.build_ast()\n(inner code object)"]

    set_comp_node --> n_set_comp
    dict_comp_node --> n_set_comp
    genexpr_node --> n_genexpr
    listcomp_node --> listcomp_closure3
    dict_comp_async_node --> n_await_expr

    n_set_comp --> closure_walk
    n_genexpr --> comprehension_walk
    n_await_expr --> n_set_comp

    closure_walk --> build_ast_inner
    comprehension_walk --> build_ast_inner
    listcomp_closure3 --> build_ast_inner
```

**Sources:** [decompyle3/semantics/gencomp.py:33-250](), [decompyle3/semantics/customize3.py:75-105](), [decompyle3/semantics/customize37.py:574-589]()

---

## Async Comprehensions

Async dict comprehensions (`dict_comp_async`) are handled in `n_await_expr`, defined in `customize_for_version37` ([decompyle3/semantics/customize37.py:574-589]()):

```python
def n_await_expr(node):
    dict_comp_async = node[0][0]
    if dict_comp_async == "dict_comp_async":
        compile_mode = self.compile_mode
        self.compile_mode = "dictcomp"
        try:
            self.n_set_comp(dict_comp_async)
        except GenericASTTraversalPruningException:
            pass
        self.compile_mode = compile_mode
    else:
        self.default(node)
    self.prune()
```

The pattern: when the `await_expr` wraps a `dict_comp_async`, the walker switches `compile_mode` to `"dictcomp"` and routes to `n_set_comp`. This reuse ensures the async dict comp is emitted with `{k: v async for ...}` syntax.

**Sources:** [decompyle3/semantics/customize37.py:574-589]()

---

## Lambda Mode and Comprehensions

When a comprehension appears inside a `lambda` expression, the inner code object is deparsed using the lambda parser (`p_lambda`) rather than the full statement parser. The lambda grammar includes specific rules for this:

```
return_expr_lambda ::= genexpr_func LOAD_CONST RETURN_VALUE_LAMBDA
return_expr_lambda ::= dict_comp_func
return_expr_lambda ::= set_comp_func
```

These rules allow `genexpr_func`, `dict_comp_func`, and `set_comp_func` to appear as the body of a lambda return. The `build_ast` method in `SourceWalker` lazily initialises `self.p_lambda` on first use via `get_python_parser(..., compile_mode="lambda")`.

**Sources:** [decompyle3/parsers/p37/lambda_expr.py:47-80](), [decompyle3/semantics/pysource.py:1011-1040]()

---

## `TABLE_DIRECT` Entries Relevant to Comprehensions

These entries in `TABLE_DIRECT` handle the sub-parts of comprehension syntax:

| Key | Format string | Notes |
|---|---|---|
| `"comp_body"` | `""` | Silent; children printed by walk logic |
| `"comp_if"` | `" if %c%c"` | Inline `if` filter |
| `"comp_if_not"` | `" if not %p%c"` | Negated `if` filter |
| `"comp_if_or"` | `"%p or %p "` | OR-combined filter |
| `"comp_if_not_and"` | `"not (%p and %p)"` | Negated AND filter |
| `"comp_iter"` | `"%c"` | Passes through to child |
| `"comp_for"` | `" for %c in %c"` | Inner `for` clause |
| `"dict_comp_body"` | `"%c: %c"` | Key-value pair |
| `"gen_comp_body"` | `"%c"` | Generator body expression |
| `"list_if37"` | `" if %p%c"` | Python 3.7 list comp filter |
| `"list_if37_not"` | `" if not %p%c"` | Python 3.7 negated filter |

**Sources:** [decompyle3/semantics/consts.py:308-344](), [decompyle3/semantics/customize37.py:323-330]()

---

## Precedence Values for Comprehension Nonterminals

All comprehension and generator expression nonterminals are assigned a precedence of `0` in `PRECEDENCE`, meaning they receive the lowest priority and thus will rarely need parentheses around them — only when inside an expression with even lower implicit precedence.

| Nonterminal | Precedence |
|---|---|
| `generator_exp` | 0 |
| `list_comp` | 0 |
| `dict_comp` | 0 |
| `set_comp` | 0 |
| `set_comp_expr` | 0 |

**Sources:** [decompyle3/semantics/consts.py:122-129]()

---

## End-to-End Data Flow Summary

**Diagram: Full data flow for a list comprehension**

```mermaid
flowchart TD
    PYC["LOAD_LISTCOMP + MAKE_FUNCTION + GET_ITER + CALL_FUNCTION_1\n(outer bytecode)"]
    INNER_CO["Inner code object\n(contains FOR_ITER, STORE_FAST, list append logic)"]
    SCANNER["Scanner37Base.ingest()\nProduces LOAD_LISTCOMP token + customize dict"]
    GRAMMAR["Python37BaseParser.customize_grammar_rules37()\nAdds: list_comp ::= LOAD_LISTCOMP LOAD_STR MAKE_FUNCTION ..."]
    PARSE_TREE["SyntaxTree: list_comp\n  LOAD_LISTCOMP (code_obj attr)\n  LOAD_STR\n  MAKE_FUNCTION\n  expr (iterable)\n  GET_ITER\n  CALL_FUNCTION_1"]
    LISTCOMP_HANDLER["listcomp_closure3() / n_listcomp()\nin SourceWalker (from customize3)"]
    BUILD_AST_INNER["SourceWalker.build_ast(inner tokens)\nusing p_lambda parser"]
    INNER_TREE["Inner SyntaxTree:\n  genexpr_func / list_comp_func\n    comp_iter\n      comp_for / list_for\n      comp_if (optional)\n      comp_body"]
    CLOSURE_WALK["ComprehensionMixin.closure_walk()\nor comprehension_walk()"]
    OUTPUT["[expr for var in iterable if cond]"]

    PYC --> SCANNER
    PYC --> INNER_CO
    SCANNER --> GRAMMAR
    GRAMMAR --> PARSE_TREE
    PARSE_TREE --> LISTCOMP_HANDLER
    LISTCOMP_HANDLER --> BUILD_AST_INNER
    INNER_CO --> BUILD_AST_INNER
    BUILD_AST_INNER --> INNER_TREE
    INNER_TREE --> CLOSURE_WALK
    CLOSURE_WALK --> OUTPUT
```

**Sources:** [decompyle3/semantics/gencomp.py:33-250](), [decompyle3/semantics/customize3.py:75-105](), [decompyle3/parsers/p37/base.py:130-200](), [decompyle3/semantics/pysource.py:998-1040]()

---

# Page: Tree Transformation

# Tree Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/treenode.py](decompyle3/parsers/treenode.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [decompyle3/show.py](decompyle3/show.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.7/run/01_lambda_call.pyc-notyet](test/bytecode_3.7/run/01_lambda_call.pyc-notyet)
- [test/bytecode_3.7/run/10_for_if_loopback.pyc-notyet](test/bytecode_3.7/run/10_for_if_loopback.pyc-notyet)
- [test/bytecode_3.7/run/10_fstring.pyc](test/bytecode_3.7/run/10_fstring.pyc)
- [test/bytecode_3.8/exec/00_while_true_pass.pyc-notyet](test/bytecode_3.8/exec/00_while_true_pass.pyc-notyet)
- [test/bytecode_3.8/run/00_docstring.pyc-notyet](test/bytecode_3.8/run/00_docstring.pyc-notyet)
- [test/simple_source/bug36/10_fstring.py](test/simple_source/bug36/10_fstring.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)

</details>



This page documents the `TreeTransform` class in `decompyle3/semantics/transform.py`, which performs structural simplification of the raw `SyntaxTree` produced by the parser before it is handed to `SourceWalker` for source-text emission. This is a distinct, independent pass and is not part of the parsing step (see page [4]()) or the source-walking step (see page [5.1]()).

---

## Role in the Decompilation Pipeline

After the Earley parser produces a raw `SyntaxTree`, two validation/transformation steps run before `SourceWalker` generates source text:

1. `checker()` — validates structural constraints (e.g. `break`/`continue` inside loops)
2. **`TreeTransform`** — rewrites tree nodes into canonical, simplified forms

`TreeTransform` is instantiated inside `SourceWalker.__init__` and called once per code unit inside `SourceWalker.build_ast`.

**Pipeline position diagram**

```mermaid
flowchart TD
    P["spark-parser\n(Earley parse)"] --> R["Raw SyntaxTree"]
    R --> C["checker()\ncheck_ast.py"]
    C --> T["TreeTransform.transform()\ntransform.py"]
    T --> A["Transformed SyntaxTree"]
    A --> S["SourceWalker\npysource.py"]
    S --> SRC["Python source text"]
```

Sources: [decompyle3/semantics/pysource.py:998-1040](), [decompyle3/semantics/transform.py:93-143]()

---

## Class Structure

`TreeTransform` inherits from `spark_parser.GenericASTTraversal`, the same base class used by `SourceWalker`. Unlike `SourceWalker`, however, its traversal is **tree-rewriting**: each `n_*` handler returns a (possibly replaced) node, and `preorder` propagates those replacements back into the parent's child list.

```mermaid
classDiagram
    class GenericASTTraversal {
        +preorder(node)
        +typestring(node)
    }
    class TreeTransform {
        +version: tuple
        +showast: dict
        +str_with_template: Callable
        +transform(parse_tree, code, print_fn)
        +preorder(node) node
        +strip_pseudo_ops(node) node
        +n_await_expr(node) node
        +n_mkfunc(node) node
        +n_ifstmt(node) node
        +n_ifelsestmt(node, preprocess) node
        +n_import_from37(node) node
        +n_list_for(node) node
        +n_negated_testtrue(node) node
        +n_stmts(node) node
        +maybe_show_tree(tree, phase, print_fn)
    }
    GenericASTTraversal <|-- TreeTransform
```

Sources: [decompyle3/semantics/transform.py:93-143]()

### Construction and Ownership

`SourceWalker` constructs `TreeTransform` during its own `__init__` and holds it as `self.treeTransform`:

```python
self.treeTransform = TreeTransform(
    version=self.version,
    show_ast=showast,
    str_with_template=self.str_with_template,
)
```

`build_ast` calls it:

```python
transform_tree = self.treeTransform.transform(parse_tree, code, self.println)
```

Sources: [decompyle3/semantics/pysource.py:258-262](), [decompyle3/semantics/pysource.py:1035-1037]()

---

## Data Structures

`TreeTransform` operates on two main data structures:

| Type | File | Description |
|---|---|---|
| `SyntaxTree` | `decompyle3/parsers/treenode.py` | A node in the parse/abstract tree. Has `kind` (string), `data` (list of children), and `transformed_by` (debug annotation). Extends spark's `AST`. |
| `Token` | `decompyle3/scanners/tok.py` | A leaf terminal node representing a single bytecode instruction. Has `kind`, `pattr`, `attr`, `offset`. |
| `NoneToken` | `decompyle3/scanners/tok.py` | A sentinel `Token` used to represent the absence of a real token in synthetic tree nodes. |

The `transformed_by` field on `SyntaxTree` is set by each handler to record which transformation method modified the node. This is used exclusively for debug tree display.

```mermaid
classDiagram
    class SyntaxTree {
        +kind: str
        +data: list
        +transformed_by: str
        +first_child() Token
        +last_child() Token
        +isNone() bool
    }
    class Token {
        +kind: str
        +pattr: object
        +attr: object
        +offset: int
    }
    class NoneToken {
        +kind: str
    }
    SyntaxTree --> "0..*" SyntaxTree : "data (children)"
    SyntaxTree --> "0..*" Token : "data (leaves)"
    Token <|-- NoneToken
```

Sources: [decompyle3/parsers/treenode.py:1-78](), [decompyle3/semantics/transform.py:16-26]()

---

## The `preorder` Traversal

`TreeTransform.preorder` differs from the `GenericASTTraversal` default: it **returns** the (possibly replaced) node and re-assigns children in-place.

```
for each node:
  1. if n_{kind} method exists, call it; result replaces node
  2. if node.kind is in STRIPPED_NODES, call strip_pseudo_ops(node)
  3. otherwise, recurse into each child, replacing child[i] with result
  4. return node
```

This makes the traversal a tree rewrite, not just a tree walk.

Sources: [decompyle3/semantics/transform.py:116-143]()

---

## Pseudo-Op Stripping

`STRIPPED_NODES` is a module-level tuple of nonterminal names that exist in the parse tree only as structural scaffolding. When `preorder` encounters a node whose `kind` is in this set, it calls `strip_pseudo_ops`, which removes the node and replaces it with its children inline.

The following node kinds are stripped:

| Nonterminal | Reason |
|---|---|
| `_come_froms` | Jump-target markers; not needed in output |
| `come_froms` | Same — join points from control flow |
| `bb_start_opt` | Basic block start marker |
| `compare_chained_middle` | Internal chained-comparison structure |
| `compare_chained_middle_return` | Same, in return context |
| `compare_chained_right` | Right side of chained compare |
| `compare_chained_right_return` | Same, in return context |
| `ending_return` | Trailing implicit return |
| `forelsestmt38` | Python 3.8-specific for-else structure, flattened |
| `genexpr_func_async` | Async generator expression scaffolding |
| `if_exp_compare38` | 3.8-specific conditional expression structure |
| `tryfinallystmt` | try/finally scaffolding node |
| `with_as` | `with ... as ...` binding scaffolding |

Sources: [decompyle3/semantics/transform.py:30-71]()

---

## Specific Transformations

**Transformations and their handler methods**

```mermaid
flowchart LR
    subgraph "n_ifstmt / n_iflaststmt / n_ifstmtc / n_iflaststmtc"
        IF1["ifstmt with raise AssertionError"] --> AS1["assert or assert2 node"]
        IF2["ifstmt with or_in_ifexp"] --> AS2["if_or_not_stmt node"]
    end
    subgraph "n_ifelsestmt / n_ifelsestmtc"
        IE1["if ... else if ..."] --> EL1["ifelifstmt / elifstmt"]
        IE2["if ... else if ... else ..."] --> EL2["ifelifstmt / elifelsestmt"]
    end
    subgraph "n_mkfunc"
        MK1["mkfunc with docstring in co_consts"] --> MK2["mkfunc with injected docstring node"]
    end
    subgraph "n_await_expr"
        AW1["await(await expr)"] --> AW2["flattened await_expr"]
    end
    subgraph "n_negated_testtrue"
        NT1["negated_testtrue(testtrue(...))"] --> NT2["inner test node (negation removed)"]
    end
    subgraph "n_import_from37"
        IM1["import_from37 (alias matches module tail)"] --> IM2["import_as37 node"]
    end
    subgraph "n_list_for"
        LF1["list_for with get_iter wrapping expr"] --> LF2["list_for with bare expr"]
    end
```

Sources: [decompyle3/semantics/transform.py:145-495]()

### `n_mkfunc` — Docstring Injection

When a `mkfunc` node's code object (`co_consts[0]`) contains a string, that string is a docstring. The transformation synthesizes a new `SyntaxTree("docstring", ...)` child node and inserts it into the `mkfunc` tree so that `SourceWalker` can emit it as the function's docstring literal without inspecting raw constants.

Sources: [decompyle3/semantics/transform.py:155-181]()

### `n_ifstmt` — Assert Detection

This handler checks whether an `ifstmt` whose body is a single `raise_stmt1` raising `AssertionError` can be rewritten as an `assert` or `assert2` node. The check inspects:

- Whether the test is a `testtrue` or `testfalse`
- Whether the `raise` target is `LOAD_ASSERT` or `LOAD_GLOBAL`
- The kind of jump opcode (`POP_JUMP_IF_TRUE` vs `POP_JUMP_IF_FALSE`)

The alias `n_ifstmtc = n_iflaststmtc = n_iflaststmt = n_ifstmt` applies the same logic to all four `if` statement variants.

Sources: [decompyle3/semantics/transform.py:183-343]()

### `n_ifelsestmt` — `elif` Chain Collapsing

When the `else` branch of an `ifelsestmt` contains exactly one `ifstmt` or `ifelsestmt`, this transformation renames nodes:

| Before | After |
|---|---|
| `ifelsestmt` → else → `ifstmt` | `ifelifstmt` → `elifstmt` |
| `ifelsestmt` → else → `ifelsestmt` | `ifelifstmt` → `elifelsestmt` |
| `ifelsestmt` → else → `ifelifstmt` | `ifelifstmt` → `elifelifstmt` |

This is the mechanism that produces `elif` in generated source rather than a nested `else: if`.

Sources: [decompyle3/semantics/transform.py:347-461]()

### `n_import_from37` — Import Alias Simplification

Detects a specific `import_from37` pattern where the imported name matches the last component of the module path (i.e., `import a.b.c` where `c` is also the store target). Rewrites this as an `import_as37` node, which has a simpler `TABLE_DIRECT` format string.

Sources: [decompyle3/semantics/transform.py:463-486]()

### `n_list_for` — Comprehension Cleanup

Removes a redundant `get_iter(expr)` wrapping when the iterable in a list comprehension is already an expression. Replaces `list_for[0] = expr(get_iter(expr))` with `list_for[0] = expr`.

Sources: [decompyle3/semantics/transform.py:488-495]()

### `n_negated_testtrue` — Double-Negation Removal

A `negated_testtrue` wrapping a `testtrue` introduces a double negation. This handler unwraps the outer node and returns the inner test expression directly, allowing the semantic layer to emit the test without a spurious `not`.

Sources: [decompyle3/semantics/transform.py:497-501]()

---

## Interaction with `SourceWalker`

The following diagram shows how `TreeTransform` fits into the `SourceWalker` object and where it is called.

```mermaid
sequenceDiagram
    participant BA as "SourceWalker.build_ast()"
    participant P as "python_parser.parse()"
    participant TT as "TreeTransform.transform()"
    participant GS as "SourceWalker.gen_source()"

    BA->>P: "tokens, customize"
    P-->>BA: "parse_tree (raw SyntaxTree)"
    BA->>TT: "transform(parse_tree, code, println)"
    TT-->>BA: "transform_tree (rewritten SyntaxTree)"
    BA->>GS: "transform_tree"
    GS-->>BA: "source text"
```

Sources: [decompyle3/semantics/pysource.py:998-1060]()

---

## Debug Support

`TreeTransform` can optionally display the parse tree before and after transformation. The `show_ast` dict (passed at construction time) controls this:

| Key | Phase displayed |
|---|---|
| `"before"` | Raw parse tree before any transformation |
| `"after"` | Transformed abstract tree |

The `str_with_template` callable (provided by `SourceWalker`) is used when displaying the `"after"` phase, because by that point the `TABLE_DIRECT` mapping is populated and can annotate each node with its format string.

`maybe_show_tree` in `decompyle3/show.py` handles the actual output, calling `walker.str_with_template(tree)` when the `"after"` key is set and the callable is available.

Sources: [decompyle3/semantics/transform.py:106-114](), [decompyle3/show.py:36-60](), [decompyle3/semantics/pysource.py:313-317]()

---

## Summary of `TreeTransform` Entry Points

| Method | Input → Output | Purpose |
|---|---|---|
| `transform(parse_tree, code, print_fn)` | raw `SyntaxTree` → rewritten `SyntaxTree` | Public entry point; calls `preorder` and shows debug trees |
| `preorder(node)` | `SyntaxTree` → `SyntaxTree` | Recursive rewriter; dispatches `n_*` or strips pseudo-ops |
| `strip_pseudo_ops(node)` | `SyntaxTree` → inline children | Removes scaffolding-only nonterminals |
| `n_mkfunc(node)` | `mkfunc` → `mkfunc` with `docstring` child | Docstring extraction |
| `n_ifstmt(node)` | `ifstmt` → `assert` / `assert2` | Assert detection |
| `n_ifelsestmt(node)` | `ifelsestmt` → `ifelifstmt` | `elif` chain collapsing |
| `n_await_expr(node)` | `await_expr(await_expr(...))` → `await_expr` | Nested await flattening |
| `n_negated_testtrue(node)` | `negated_testtrue(testtrue(...))` → test node | Double-negation removal |
| `n_import_from37(node)` | `import_from37` → `import_as37` | Import alias simplification |
| `n_list_for(node)` | `list_for` with `get_iter` wrapper → `list_for` with bare `expr` | Comprehension cleanup |
| `n_stmts(node)` | `stmts` with `SETUP_ANNOTATIONS` → reordered `stmts` | Annotation hoisting |

Sources: [decompyle3/semantics/transform.py:93-600]()

---

# Page: Version Customization

# Version Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompyle3/parsers/main.py](decompyle3/parsers/main.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/parsers/p38/base.py](decompyle3/parsers/p38/base.py)
- [decompyle3/parsers/p38/full.py](decompyle3/parsers/p38/full.py)
- [decompyle3/parsers/p38/lambda_expr.py](decompyle3/parsers/p38/lambda_expr.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize.py](decompyle3/semantics/customize.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/customize38.py](decompyle3/semantics/customize38.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [test/bytecode_3.7/run/10_extendedargifelse.pyc](test/bytecode_3.7/run/10_extendedargifelse.pyc)
- [test/bytecode_3.8/exec/02_try_except_ret.pyc](test/bytecode_3.8/exec/02_try_except_ret.pyc)
- [test/simple_source/bug36/01_fstring.py](test/simple_source/bug36/01_fstring.py)
- [test/simple_source/bug36/02_kwargs.py](test/simple_source/bug36/02_kwargs.py)
- [test/simple_source/bug36/03_build_tuple_call.py](test/simple_source/bug36/03_build_tuple_call.py)
- [test/simple_source/bug37/10_async.py](test/simple_source/bug37/10_async.py)
- [test/simple_source/bug37/10_extendedargifelse.py](test/simple_source/bug37/10_extendedargifelse.py)
- [test/simple_source/bug38/02_try_except_ret.py](test/simple_source/bug38/02_try_except_ret.py)
- [test/simple_source/bug_pypy37/01_callback.py](test/simple_source/bug_pypy37/01_callback.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests3.sh](test/stdlib/runtests3.sh)

</details>



This page documents how `SourceWalker`'s source generation behavior is adapted per Python version (and per Python implementation) at runtime. The mechanism involves a layered set of functions that mutate the shared `TABLE_DIRECT` and `TABLE_R` format-string dictionaries, add entries to the `PRECEDENCE` table, and install version-specific `n_*` handler methods directly on the `SourceWalker` instance.

For a general overview of `SourceWalker` and `TABLE_DIRECT`, see page [5.1](#5.1). For the `NonterminalActions` mixin and the `n_*` naming convention, see page [5.2](#5.2). For the tree transformation pass that runs before `SourceWalker`, see page [5.4](#5.4).

---

## How Customization Fits Into the Pipeline

`SourceWalker.__init__` calls `customize_for_version` as its final initialization step. By the time the walker begins traversing a parse tree, all version-specific format rules and handler overrides are already in place.

**Diagram: Customization Call Site in SourceWalker.__init__**

```mermaid
flowchart LR
    A["SourceWalker.__init__"] --> B["get_python_parser(version)"]
    A --> C["TreeTransform(version)"]
    A --> D["customize_for_version(self, python_implementation, version)"]
    D --> E["TABLE_DIRECT mutated"]
    D --> F["TABLE_R mutated"]
    D --> G["PRECEDENCE mutated"]
    D --> H["self.n_* methods assigned as closures"]
```

Sources: [decompyle3/semantics/pysource.py:305-311]()

---

## Layered Call Chain

Customization is split across four functions in three files. Each layer calls the next, so every `SourceWalker` instance accumulates all applicable rules.

**Diagram: Customize Function Call Chain**

```mermaid
flowchart TD
    Entry["customize_for_version\n(customize.py)"]
    Py3["customize_for_version3\n(customize3.py)"]
    Py37["customize_for_version37\n(customize37.py)"]
    Py38["customize_for_version38\n(customize38.py)"]
    PyPy["PyPy TABLE_DIRECT block\n+ n_call_kw_pypy37 closure"]

    Entry --> PyPy
    Entry --> Py3
    Py3 --> Py37
    Py3 -->|"version >= (3,8)"| Py38
```

Sources: [decompyle3/semantics/customize.py:30-145](), [decompyle3/semantics/customize3.py:28-73]()

The version guard in `customize_for_version3` is:

```
assert version >= (3, 7)
...
if version >= (3, 8):
    customize_for_version38(self, version)
```

This means `customize_for_version37` always runs for any supported version, and `customize_for_version38` is additionally applied on 3.8.

Sources: [decompyle3/semantics/customize3.py:52-73]()

---

## What Each Layer Modifies

Each layer can do three things:

| Mechanism | Example target | Effect |
|---|---|---|
| `TABLE_DIRECT.update({...})` | `"async_for_stmt37"` → format string | Drives `SourceWalker.default()` for that nonterminal |
| `TABLE_R.update({...})` | `"CALL_FUNCTION_EX"` → format string | Drives right-recursive opcode rendering |
| `PRECEDENCE[key] = value` | `"call_ex"` → `1` | Controls when `template_engine` wraps in parentheses |
| `self.n_foo = closure` | `self.n_call` | Overrides `GenericASTTraversal` dispatch for `n_call` |

The `self.n_foo = closure` pattern assigns a locally-defined function to the walker instance. When `GenericASTTraversal.preorder` visits a node of type `foo`, it looks up `n_foo` on the instance and calls it. This allows version-specific handlers to fully replace behavior defined in `NonterminalActions`.

---

## `customize_for_version` — Top-Level Entry Point

File: [decompyle3/semantics/customize.py:30-145]()

This is the single function called from `SourceWalker.__init__`. It:

1. Checks `python_implementation` for `PythonImplementation.PyPy`.
2. If PyPy, adds several `TABLE_DIRECT` entries for PyPy-specific assertion and assignment patterns (`assert_pypy`, `assert2_pypy`, `assign2_pypy`, etc.).
3. If PyPy and `version >= (3, 7)`, installs `n_call_kw_pypy37` to handle the `CALL_METHOD_KW` opcode, which does not exist in CPython.
4. Calls `customize_for_version3`.

---

## `customize_for_version3` — Python 3 Base Rules

File: [decompyle3/semantics/customize3.py:28-73]()

Adds Python 3-specific nonterminals that are present regardless of minor version:

| Nonterminal key | Format string summary |
|---|---|
| `comp_for` | `" for %c in %c"` |
| `if_exp_not` | `"%c if not %c else %c"` |
| `except_cond2` | `"%|except %c as %c:\n"` |
| `function_def_annotate` | `"\n\n%|def %c%c\n"` |
| `call_generator` | `"%c%P"` — omits outer parens |
| `importmultiple` | `"%|import %c%c\n"` |
| `raise_stmt2` | `"%|raise %c from %c\n"` |
| `with` | `"%|with %c:\n%+%c%-"` |

It also installs:
- `self.n_tryfinallystmt` — rewrites `try_except` nested inside `try_finally` into a combined `tf_try_except` nonterminal kind.
- `listcomp_closure3` — walks list comprehensions that were compiled as closures (Python 3 always does this).

---

## `customize_for_version37` — Python 3.7 Rules

File: [decompyle3/semantics/customize37.py:48-end]()

This is the largest customization block. It covers all constructs that changed significantly in 3.7.

### PRECEDENCE updates

```
PRECEDENCE["attribute37"]      =  2
PRECEDENCE["call_ex"]          =  1
PRECEDENCE["formatted_value1"] = 38
PRECEDENCE["if_exp_37a"]       = 28
PRECEDENCE["dict_unpack"]      =  0
```

Sources: [decompyle3/semantics/customize37.py:54-69]()

### TABLE_DIRECT entries (selected)

| Nonterminal | Purpose |
|---|---|
| `and_parts`, `or_parts` | Boolean operator sequences |
| `ann_assign`, `ann_assign_init` | Variable annotations (PEP 526) |
| `async_for_stmt37`, `async_forelse_stmt` | `async for` loop variants |
| `async_with_stmt`, `async_with_as_stmt` | `async with` statements |
| `await_expr` | `await` expression |
| `attribute37` | Attribute access with 3.7 token layout |
| `import_from37`, `import_from_as37` | New import forms using `IMPORT_NAME_ATTR` |
| `if_exp_37a`, `if_exp_37b` | Ternary expression variants |
| `compare_chained_middlea_37` etc. | Chained comparison parts |
| `dict_unpack` | `{**d}` syntax |
| `yield_from` | `yield from` expression |
| `try_except36`, `tryfinally36` | Try/except patterns |

Sources: [decompyle3/semantics/customize37.py:71-421]()

### TABLE_R entries

```python
TABLE_R.update({
    "CALL_FUNCTION_EX":    ("%c(*%P)", 0, (1, 2, ", ", 100)),
    "CALL_FUNCTION_EX_KW": ("%c(**%C)", 0, (2, 3, ",")),
})
```

Sources: [decompyle3/semantics/customize37.py:423-429]()

### Closure-style `n_*` handler installs

**Diagram: n_* Handlers Installed by customize_for_version37**

```mermaid
graph TD
    subgraph "customize_for_version37 closures"
        H1["self.call36_tuple"]
        H2["self.call36_dict"]
        H3["self.n_and_parts"]
        H4["self.n_or_parts"]
        H5["self.n_await_expr"]
        H6["self.n_assert_invert"]
        H7["self.n_async_call"]
        H8["self.n_attribute37"]
        H9["self.n_build_list_unpack"]
        H10["self.n_c_with"]
        H11["self.n_c_except_suite"]
        H12["self.n_call"]
        H13["self.n_classdef36"]
        H14["self.n_formatted_value1"]
        H15["self.n_formatted_value2"]
        H16["self.n_mkfunc_annotate"]
    end
```

Sources: [decompyle3/semantics/customize37.py:431-end]()

Key behaviors:

- **`n_call`** — handles `CALL_FUNCTION_VAR_KW`, `CALL_FUNCTION_VAR`, and `CALL_FUNCTION_1` as special cases, including swapping argument order for 3.5-style VAR_KW calls, adjusting parenthesis for generator function calls, and delegating to `gen_function_parens_adjust`.
- **`n_classdef36`** — reconstructs class definitions including `classdefdeco2`, handles PyPy-specific `<locals>` class name mangling.
- **`n_await_expr`** — detects the `dict_comp_async` case and routes through `n_set_comp` with a temporary compile mode override.
- **`n_formatted_value1` / `n_formatted_value2`** — reconstruct f-string format specifiers using `FSTRING_CONVERSION_MAP` (`{1: "!s", 2: "!r", 3: "!a"}`).
- **`call36_tuple` / `call36_dict`** — format tuple and dict arguments in 3.6+ `CALL_FUNCTION_EX` patterns without enclosing brackets or braces.

---

## `customize_for_version38` — Python 3.8 Rules

File: [decompyle3/semantics/customize38.py:27-end]()

Python 3.8 introduced changes to exception handling bytecode, removed `CONTINUE_LOOP`, changed `for` loop structure, reversed dict comprehension key/value order, and added the walrus operator (`:=`).

### TABLE_DIRECT additions (selected)

| Nonterminal | Change from 3.7 |
|---|---|
| `for38` | New `for` loop nonterminal without `SETUP_LOOP` |
| `forelsestmt38`, `forelselaststmt38` | 3.8-specific for-else layouts |
| `whilestmt38`, `whileTruestmt38` | 3.8 while loops without `SETUP_LOOP` |
| `dict_comp_body` | Reverses `%c: %c` child order (3.8 swapped key/value on stack) |
| `named_expr` | `"%c := %p"` — walrus operator |
| `try_except38`, `try_except38r`…`r7` | New exception handling patterns |
| `tryfinally38stmt`, `tryfinally38rstmt`…`5` | New finally patterns |
| `pop_return`, `popb_return`, `pop_ex_return` | Returns that have a preceding POP |
| `async_for_stmt38`, `async_forelse_stmt38` | Revised async for |
| `async_with_stmt38`, `async_with_as_stmt38` | Revised async with |

Sources: [decompyle3/semantics/customize38.py:34-end]()

### Closure-style `n_*` handler installs (3.8)

- **`n_build_string`** — handles `BUILD_STRING` opcode for adjacent string concatenation (used in complex f-strings).
- **`n_formatted_value1` / `n_formatted_value2`** — overrides the 3.7 versions to adapt for 3.8 token layout differences.
- **`n_set_comp`** / f-string handlers — minor adjustments for 3.8 dict comprehension stack order.

---

## PyPy-Specific Handling

PyPy implements certain opcodes differently from CPython. The version customization system handles this in `customize_for_version` before calling the version chain.

**Diagram: PyPy CALL_METHOD_KW Handler Install**

```mermaid
flowchart LR
    A["customize_for_version\nchecks PythonImplementation.PyPy"]
    B["TABLE_DIRECT.update\nassert_pypy, assign2_pypy, etc."]
    C{"version >= (3,7)?"}
    D["define n_call_kw_pypy37 closure"]
    E["self.n_call_kw_pypy37 = closure"]

    A --> B
    A --> C
    C -->|yes| D
    D --> E
```

Sources: [decompyle3/semantics/customize.py:31-120]()

The `n_call_kw_pypy37` handler is the main piece. PyPy 3.7+ emits `CALL_METHOD_KW` with a `pypy_kw_keys` node containing keyword names. The handler:

1. Reads `arg_count` from the `CALL_METHOD_KW` token.
2. Reads `kwargs_names` from the `pypy_kw_keys` node.
3. Computes `pos_argc = arg_count - kwarg_count`.
4. Formats positional args then keyword args as `name=value` pairs.

This is not covered by any `TABLE_R` or `TABLE_DIRECT` rule because the argument layout is structurally different from CPython's `CALL_FUNCTION_KW`.

Sources: [decompyle3/semantics/customize.py:64-120]()

---

## `SourceWalker.customize` — Per-Code-Object `TABLE_R` Extension

In addition to the at-init customization, `SourceWalker.customize` is called once per code object during source generation (from `gen_source`). It reads from the scanner's `customize` dict (produced during tokenization) and adds per-count variants to `TABLE_R`.

```
def customize(self, customize):
    for k, v in customize.items():
        if k in TABLE_R: continue
        op = k[:k.rfind("_")]
        if k.startswith("CALL_METHOD"):
            TABLE_R[k] = ("%c(%P)", 0, (1, -1, ", ", 100))
        elif k.startswith("CALL_FUNCTION_KW"):
            TABLE_R[k] = ("%c(%P)", 0, (1, -1, ", ", 100))
        elif op == "CALL_FUNCTION":
            TABLE_R[k] = ("%c(%P)", ...)
        ...
```

This handles entries like `CALL_FUNCTION_3` → a specific arity rendering. It is not version-specific but is called on every code object encountered.

Sources: [decompyle3/semantics/pysource.py:806-889]()

---

## Summary: Data Flow Through Customization

**Diagram: Version Customization Data Flow**

```mermaid
flowchart TD
    SW["SourceWalker.__init__\n(pysource.py)"]
    CFV["customize_for_version\n(customize.py)"]
    CFV3["customize_for_version3\n(customize3.py)"]
    CFV37["customize_for_version37\n(customize37.py)"]
    CFV38["customize_for_version38\n(customize38.py)"]

    TD["TABLE_DIRECT\n(consts.py)"]
    TR["TABLE_R\n(consts.py)"]
    PREC["PRECEDENCE\n(consts.py)"]
    NM["self.n_* methods\n(SourceWalker instance)"]

    SW -->|"calls once"| CFV
    CFV --> CFV3
    CFV3 --> CFV37
    CFV3 -->|"version >= 3.8"| CFV38

    CFV -->|"PyPy rules"| TD
    CFV -->|"PyPy n_* closures"| NM
    CFV3 --> TD
    CFV3 --> NM
    CFV37 --> TD
    CFV37 --> TR
    CFV37 --> PREC
    CFV37 --> NM
    CFV38 --> TD
    CFV38 --> NM

    TD -->|"used by SourceWalker.default()"| OUT["Source text output"]
    TR -->|"used by SourceWalker.default()"| OUT
    PREC -->|"used by template_engine %p"| OUT
    NM -->|"dispatched by GenericASTTraversal.preorder()"| OUT
```

Sources: [decompyle3/semantics/pysource.py:196-311](), [decompyle3/semantics/customize.py:30-145](), [decompyle3/semantics/customize3.py:28-73](), [decompyle3/semantics/customize37.py:48-end](), [decompyle3/semantics/customize38.py:27-end](), [decompyle3/semantics/consts.py:182-end]()

---

# Page: CLI and Public API

# CLI and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [NEWS.md](NEWS.md)
- [admin-tools/.gitignore](admin-tools/.gitignore)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/install-all-3.7-3.10.sh](admin-tools/install-all-3.7-3.10.sh)
- [admin-tools/make-dist-3.7-3.10.sh](admin-tools/make-dist-3.7-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-3.7.sh](admin-tools/merge-for-3.7.sh)
- [admin-tools/pyenv-3.7-3.10-versions](admin-tools/pyenv-3.7-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-3.7.sh](admin-tools/setup-python-3.7.sh)
- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/bin/decompile.py](decompyle3/bin/decompile.py)
- [decompyle3/bin/decompile_code_type.py](decompyle3/bin/decompile_code_type.py)
- [decompyle3/code_fns.py](decompyle3/code_fns.py)
- [decompyle3/disas.py](decompyle3/disas.py)
- [decompyle3/linenumbers.py](decompyle3/linenumbers.py)
- [decompyle3/main.py](decompyle3/main.py)
- [decompyle3/scanner.py](decompyle3/scanner.py)
- [decompyle3/scanners/scanner37.py](decompyle3/scanners/scanner37.py)
- [decompyle3/scanners/scanner37base.py](decompyle3/scanners/scanner37base.py)
- [decompyle3/scanners/scanner38.py](decompyle3/scanners/scanner38.py)
- [decompyle3/scanners/scanner39.py](decompyle3/scanners/scanner39.py)
- [decompyle3/scanners/tok.py](decompyle3/scanners/tok.py)
- [decompyle3/semantics/fragments.py](decompyle3/semantics/fragments.py)
- [decompyle3/semantics/linemap.py](decompyle3/semantics/linemap.py)
- [decompyle3/semantics/make_function36.py](decompyle3/semantics/make_function36.py)
- [decompyle3/util.py](decompyle3/util.py)
- [decompyle3/version.py](decompyle3/version.py)
- [pyproject.toml](pyproject.toml)
- [pytest/test_basic.py](pytest/test_basic.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_deparse_offset.py](pytest/test_deparse_offset.py)
- [pytest/validate.py](pytest/validate.py)
- [tox.ini](tox.ini)

</details>



This page documents the user-facing surface of `decompyle3`: the three command-line tools installed by the package, the orchestration functions in `decompyle3/main.py` that those tools call, and the public Python API exported from `decompyle3/__init__.py`. For the internal decompilation pipeline that these entry points invoke, see the [Decompilation Pipeline](#2.1) page. For scanner and parser internals, see [Scanner](#3) and [Parser](#4).

---

## Entry Points

The package registers three CLI commands via `pyproject.toml`:

[pyproject.toml:48-51]()

| Command | Module | Function |
|---|---|---|
| `decompyle3` | `decompyle3.bin.decompile` | `main_bin` |
| `decompyle3-code` | `decompyle3.bin.decompile_code_type` | `main` |
| `decompyle3-tokenize` | `decompyle3.bin.decompile_tokens` | `main` |

All three commands require Python 3.7 or higher at runtime and reject earlier versions with an explicit error message.

Sources: [pyproject.toml:48-51](), [decompyle3/bin/decompile.py:104-110](), [decompyle3/bin/decompile_code_type.py:93-99]()

---

## `decompyle3` — Main Decompiler Command

**File:** `decompyle3/bin/decompile.py`  
**Entry function:** `main_bin` (decorated with `@click.command`)

This is the primary tool. It accepts one or more `.pyc` files (or directories with `--recurse`) and writes decompiled Python source to stdout or a file.

### Options

[decompyle3/bin/decompile.py:27-86]()

| Option | Short | Type | Effect |
|---|---|---|---|
| `--asm` | `-a` | flag | Print scanner tokenization after |
| `--asm++` | `-A` | flag | Print xdis disassembly and tokenization |
| `--tree` | `-t` | flag | Print parse tree before source emission |
| `--tree++` | `-T` | flag | Print parse tree and transformed AST |
| `--grammar` | `-g` | flag | Show grammar reduce steps |
| `--linemaps` | | flag | Emit bytecode-to-source line mapping |
| `--verify` | | `run`\|`syntax` | After decompiling, syntax-check or execute the output |
| `--recurse` | `-r` | flag | Walk directories recursively for `.pyc`/`.pyo` files |
| `--output` | `-o` | path | Directory or file to write output to |
| `--start-offset` | | int | Begin decompilation at this bytecode offset (default 0) |
| `--stop-offset` | | int | Stop decompilation at this bytecode offset (default -1, meaning no limit) |

### Invocation flow

**Diagram: `decompyle3` CLI invocation chain**

```mermaid
flowchart TD
    CLI["decompyle3 (CLI)"]
    main_bin["main_bin()\ndecompyle3/bin/decompile.py"]
    main["main()\ndecompyle3/main.py"]
    compile_file["compile_file()\ndecompyle3/main.py"]
    decompile_file["decompile_file()\ndecompyle3/main.py"]
    decompile["decompile()\ndecompyle3/main.py"]
    syntax_check["syntax_check()\ndecompyle3/main.py"]
    code_deparse["code_deparse()\ndecompyle3/semantics/pysource.py"]

    CLI --> main_bin
    main_bin --> main
    main --> compile_file
    main --> decompile_file
    decompile_file --> decompile
    decompile --> code_deparse
    main --> syntax_check
```

Sources: [decompyle3/bin/decompile.py:87-198](), [decompyle3/main.py:275-486]()

### `--verify` flag behavior

When `--verify syntax` is passed, `main()` calls `syntax_check()` on each decompiled output file. `syntax_check()` calls `ast.parse()` on the decompiled source and returns `True` if it is valid Python. When `--verify run` is passed, the decompiled file is executed via `subprocess.run([sys.executable, filename])`.

[decompyle3/main.py:57-65](), [decompyle3/main.py:378-411]()

---

## `decompyle3-code` — Code-Type Decompiler

**File:** `decompyle3/bin/decompile_code_type.py`  
**Entry function:** `main`

This command decompiles only code objects of a specific type within a `.pyc` file. It is useful for targeting lambdas, comprehensions, or generators without decompiling the entire module.

### `--format` option values

[decompyle3/bin/decompile_code_type.py:33-50]()

| `--format` value | Dispatched function |
|---|---|
| `exec` | `decompile_file` |
| `lambda` | `decompile_lambda_fns` |
| `generator` | `decompile_generators` |
| `list-comprehension` | `decompile_list_comprehensions` |
| `dict-comprehension` | `decompile_dict_comprehensions` |
| `set-comprehension` | `decompile_set_comprehensions` |
| `code-fragments` | `decompile_all_fragments` |

All non-`exec` functions are defined in `decompyle3/code_fns.py`. They use `decompile_code_type()` internally, which scans the code object tree and matches inner code objects by their `co_name` field (e.g., `<lambda>`, `<genexpr>`).

[decompyle3/code_fns.py:130-181]()

---

## `decompyle3-tokenize` — Tokenizer Tool

**File:** `decompyle3/bin/decompile_tokens.py`

This tool runs the scanner phase only and prints the resulting token stream. It is primarily a debugging aid for inspecting how bytecode is classified into tokens before parsing. It does not perform full decompilation.

---

## Orchestration Functions (`decompyle3/main.py`)

These functions are called by the CLI tools and are also usable directly.

**Diagram: `main.py` function relationships and signatures**

```mermaid
flowchart TD
    main["main(in_base, out_base, compiled_files,\nsource_files, outfile, showasm,\nshowast, do_verify, showgrammar,\nsource_encoding, do_linemaps,\ndo_fragments, start_offset, stop_offset)\n→ Tuple[int,int,int,int]"]

    decompile_file["decompile_file(filename, outstream,\nshowasm, showast, showgrammar,\nsource_encoding, mapstream,\ndo_fragments, start_offset, stop_offset)\n→ list[deparsed]"]

    decompile["decompile(co, bytecode_version, out,\nshowasm, showast, timestamp,\nshowgrammar, source_encoding,\ncode_objects, source_size,\npython_implementation, magic_int,\nmapstream, do_fragments,\ncompile_mode, start_offset, stop_offset)\n→ deparsed"]

    compile_file["compile_file(source_path) → str\n(produces a .pyc file)"]

    xdis_load["load_module()\nfrom xdis"]

    code_deparse["code_deparse()\ndecompyle3/semantics/pysource.py"]
    code_deparse_fragments["code_deparse_fragments()\ndecompyle3/semantics/fragments.py"]
    deparse_code_with_map["deparse_code_with_map()\ndecompyle3/semantics/linemap.py"]

    main --> compile_file
    main --> decompile_file
    decompile_file --> xdis_load
    decompile_file --> decompile
    decompile --> code_deparse
    decompile --> code_deparse_fragments
    decompile --> deparse_code_with_map
```

Sources: [decompyle3/main.py:68-180](), [decompyle3/main.py:198-271](), [decompyle3/main.py:275-486]()

### `decompile(co, bytecode_version, out, ...)`

[decompyle3/main.py:68-180]()

The primary decompilation function. Accepts a Python code object `co` directly. Key behavior:

- Writes a header comment block to `out` with the decompyle3 version, bytecode version, source filename, and compile timestamp.
- If `mapstream` is set, delegates to `deparse_code_with_map()` and writes a line-number map to the stream.
- If `do_fragments` is set, delegates to `code_deparse_fragments()` from `decompyle3.semantics.fragments`.
- Otherwise, delegates to `code_deparse()` from `decompyle3.semantics.pysource`.
- Returns the deparsed object (a `SourceWalker` instance after traversal).

### `decompile_file(filename, outstream, ...)`

[decompyle3/main.py:198-271]()

Loads a `.pyc` file using `xdis.load_module()` and calls `decompile()` for each code object found. Returns a list of deparsed objects. `compile_mode` is always `"exec"` here since whole-module bytecode is being processed.

### `main(in_base, out_base, compiled_files, source_files, ...)`

[decompyle3/main.py:275-486]()

Batch orchestrator. Iterates over `source_files` (compiling each with `compile_file()`) and `compiled_files`, calls `decompile_file()` for each, handles output stream management, and optionally runs verification. Returns a 4-tuple `(tot_files, okay_files, failed_files, verify_failed_files)`.

---

## Public Python API

`decompyle3/__init__.py` exports a small set of convenience symbols intended for programmatic use:

[decompyle3/__init__.py:40-52]()

| Symbol | Source module | Purpose |
|---|---|---|
| `code_deparse` | `decompyle3.semantics.pysource` | Decompile a code object, return a walker |
| `deparse_code2str` | `decompyle3.semantics.pysource` | Decompile a code object, return source as a string |
| `decompile_file` | `decompyle3.main` | Decompile a `.pyc` file |
| `__version__` | `decompyle3.version` | Package version string |
| `fragments` | `decompyle3.semantics.fragments` | Fragment-aware deparser module |
| `pysource` | `decompyle3.semantics.pysource` | Main source-walker module |

**Diagram: Public API entry points and their code locations**

```mermaid
flowchart LR
    init["decompyle3/__init__.py\n(public re-exports)"]

    code_deparse["code_deparse(co, out, version, ...)\ndecompyle3/semantics/pysource.py"]
    deparse_code2str["deparse_code2str(co, out, ...)\ndecompyle3/semantics/pysource.py"]
    decompile_file["decompile_file(filename, outstream, ...)\ndecompyle3/main.py"]
    SourceWalker["SourceWalker\ndecompyle3/semantics/pysource.py\n(returned by code_deparse)"]
    FragmentsWalker["FragmentsWalker\ndecompyle3/semantics/fragments.py\n(returned by fragments.code_deparse)"]

    init --> code_deparse
    init --> deparse_code2str
    init --> decompile_file
    code_deparse --> SourceWalker
    FragmentsWalker -.->|"alternate entry point\nfragments.code_deparse"| init
```

Sources: [decompyle3/__init__.py:40-52](), [decompyle3/semantics/pysource.py](), [decompyle3/semantics/fragments.py:1-104]()

### `code_deparse`

```python
from decompyle3 import code_deparse
from io import StringIO

out = StringIO()
deparsed = code_deparse(co, out=out, version=(3, 8))
print(out.getvalue())   # decompiled source text
print(deparsed.text)    # same text, stored on the walker
```

`code_deparse` runs the full pipeline: scanner → parser → `TreeTransform` → `SourceWalker`. It returns the `SourceWalker` instance. The `compile_mode` parameter (see below) controls which grammar start symbol is used.

Usage in tests: [pytest/test_code_deparse.py:26-28]()

### `deparse_code2str`

A thin wrapper around `code_deparse` that returns the decompiled source text as a string directly, without requiring the caller to manage a `StringIO`.

Usage in tests: [pytest/test_deparse_offset.py:36-37]()

### `decompile_file`

```python
from decompyle3 import decompile_file
import sys

decompile_file("example.pyc", outstream=sys.stdout)
```

Loads and decompiles a `.pyc` file. Appropriate when starting from a file rather than an in-memory code object.

---

## The `compile_mode` Parameter

`compile_mode` controls how the parser interprets the code object's start symbol. It is accepted by `decompile()`, `code_deparse()`, and `deparse_code2str()`.

| Value | Grammar start symbol | Typical use |
|---|---|---|
| `"exec"` | `stmts` | Module-level bytecode (default) |
| `"single"` | `stmts` | Interactive-mode single statement |
| `"eval"` | Expression grammar | Expression-only bytecode from `compile(..., "eval")` |
| `"lambda"` | Lambda grammar | Lambda code objects |

`"lambda"` uses `"eval"` internally when calling `compile()` but dispatches to a separate parser class (`Python37LambdaParser` / `Python38LambdaParser`) that understands the lambda start symbol. See [Python 3.7 Parser](#4.1) and [Python 3.8 Parser](#4.2) for the parser class details.

Sources: [decompyle3/main.py:83](), [pytest/test_code_deparse.py:18-28]()

---

## Debug Options

Both `main()` and `code_deparse()` accept a `debug_opts` dict (or equivalent `showasm`, `showast`, `showgrammar` parameters) that enable intermediate output at each pipeline phase:

| Key | Values | Effect |
|---|---|---|
| `"asm"` | `None`, `"after"`, `"before"`, `"both"` | Print scanner token stream |
| `"tree"` | `{"before": bool, "after": bool}` | Print parse tree before/after `TreeTransform` |
| `"grammar"` | dict with `"reduce"`, `"rules"`, etc. | Print parser reduce steps |

[decompyle3/main.py:131-135](), [decompyle3/bin/decompile.py:162-173]()

---

## Error Handling

`main()` catches and reports several exception types during batch decompilation:

[decompyle3/main.py:416-439]()

| Exception | Behavior |
|---|---|
| `ValueError`, `SyntaxError` | Log to stderr, increment `failed_files`, continue |
| `ParserError` | Log to stderr, increment `failed_files`, continue |
| `pysource.SourceWalkerError` | Log to stderr, increment `failed_files`, continue |
| `KeyboardInterrupt` | Remove partial output file if applicable, re-raise |
| `RuntimeError` (Unsupported Python) | Log to stderr, continue |

This means a batch run over many `.pyc` files will not abort on individual failures; it collects counts and reports them at the end via `status_msg()`.

[decompyle3/main.py:492-513]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [decompyle3/util.py](decompyle3/util.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [pytest/validate.py](pytest/validate.py)
- [test/Makefile](test/Makefile)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [tox.ini](tox.ini)

</details>



This page describes the testing infrastructure for `python-decompyle3`: how the test suites are organized, what each suite validates, and how to run them. For details on specific sub-systems tested, see:

- Grammar rule structure → [Parser](#4)
- `SourceWalker` and semantic output → [Semantic Layer](#5)
- CI/CD pipeline configuration → [CI/CD Workflows](#7.3)

---

## Overview

The test infrastructure consists of three distinct layers:

| Layer | Location | Runner | Purpose |
|---|---|---|---|
| Unit tests | `pytest/` | `pytest` / `tox` | Validate grammar rules, bytecode round-trips, and specific decompiler behaviors |
| Integration tests | `test/` | `make` + Python scripts | Compile, decompile, and optionally run stdlib `.pyc` files end-to-end |
| Stdlib round-trip tests | `test/stdlib/` | `runtests3.sh` + Makefile | Full Python stdlib decompilation and execution per supported version |

The two supported bytecode versions throughout the test suite are **Python 3.7** and **Python 3.8**.

---

## Test Suite Organization

**Top-level Makefile** (`Makefile`) delegates to sub-directories:

```
make check          → runs make check-<detected-python-version>
make pytest         → make -C pytest check
make check-short    → pytest + make -C test check-short
make check-3.7      → pytest + PYTHONLIB_OPTS="--run --verify-run" make -C test check
make check-3.8      → pytest + PYTHONLIB_OPTS="--run --verify-run" make -C test check
make check-3.9      → pytest + make -C test check-bytecode-3.7 (no 3.9 decompilation support)
```

Sources: [Makefile:1-120]()

---

## pytest Unit Tests

All unit tests live in `pytest/`. They are run with `pytest` and configured in `tox.ini` for environments `py37`, `py38`, and `pypy`.

### Test files

| File | Key functions | What it tests |
|---|---|---|
| `pytest/test_grammar.py` | `test_grammar()`, `test_dup_rule()` | Grammar rule consistency and duplicate detection |
| `pytest/test_code_deparse.py` | `test_single_mode()`, `test_eval_mode()`, `test_lambda_mode()` | Round-trip deparse of Python expressions via `code_deparse` |
| `pytest/test_build_const_key_map.py` | `test_build_const_key_map()` | Dict literal decompilation using `BUILD_CONST_KEY_MAP` |
| `pytest/validate.py` | `validate_decompile()`, `are_instructions_equal()` | Shared bytecode comparison utilities |
| `pytest/test_deparse.py` | `check_expect()`, `get_parsed_for_fn()` | Fragment-based deparse with offset tracking |

Sources: [pytest/test_grammar.py:1-113](), [pytest/test_code_deparse.py:1-130](), [pytest/test_build_const_key_map.py:1-31](), [pytest/validate.py:1-120](), [pytest/test_deparse.py:1-90]()

---

### `test_grammar.py` — Grammar Rule Validation

`test_grammar()` instantiates the current Python version's parser via `get_python_parser()` and calls `p.check_sets()`, which returns four sets:

- `lhs` — nonterminals that appear only on the left-hand side (unreachable)
- `rhs` — nonterminals that appear only on the right-hand side (unused)
- `right_recursive` — right-recursive productions
- `dup_rhs` — duplicate RHS definitions

The test asserts known-good values against each set. Any new grammar rule that creates an unresolvable nonterminal or an unintended duplicate will cause this test to fail.

`test_dup_rule()` parses the test function's own code object via `python_parser()` with `dups: True` in the debug flags, exercising the duplicate-rule detection path.

Both tests are skipped unless `(3, 6) <= PYTHON_VERSION_TRIPLE < (3, 9)`.

Sources: [pytest/test_grammar.py:1-113]()

---

### `test_code_deparse.py` — Round-Trip Expression Tests

The helper `run_deparse(expr, compile_mode)` does:
1. Compile `expr` with Python's built-in `compile()` in the given mode
2. Call `code_deparse()` from `decompyle3`
3. Return the `deparsed` object

Three test functions validate different compile modes:

- **`test_single_mode()`** — verifies `deparsed.text == expr + "\n"` for REPL-style statements
- **`test_eval_mode()`** — verifies `deparsed.text == expr` for expression-only inputs
- **`test_lambda_mode()`** — verifies round-trip of lambda expressions

All three are skipped outside `(3, 7) <= PYTHON_VERSION_TRIPLE < (3, 9)`.

Sources: [pytest/test_code_deparse.py:1-130]()

---

### `validate.py` — Shared Bytecode Comparison

`validate_decompile(text)` is the shared helper used by `test_build_const_key_map.py` and others. It:

1. Compiles `text` to a code object
2. Deparsed it via `code_deparse()`
3. Re-compiles the deparsed source
4. Compares the bytecode instruction-by-instruction using `are_instructions_equal()`

`are_instructions_equal(i1, i2)` compares two `xdis` instructions, ignoring line numbers and code-object addresses (since those legitimately differ).

Sources: [pytest/validate.py:1-120]()

---

### Diagram: pytest Unit Test Data Flow

**Figure 1: pytest Unit Test Execution Flow**

```mermaid
flowchart TD
    SRC["Python source string\n(expr)"]
    CO1["code object\n(compile())"]
    DEP["code_deparse()\nfrom decompyle3"]
    TEXT["deparsed.text"]
    CO2["re-compiled code object"]
    BYTECMP["are_instructions_equal()\ninstruction-by-instruction compare"]
    PASS["assert pass"]

    SRC --> CO1
    CO1 --> DEP
    DEP --> TEXT
    TEXT --> CO2
    CO2 --> BYTECMP
    CO1 --> BYTECMP
    BYTECMP --> PASS

    GRAMMAR["get_python_parser()"]
    CHECKSETS["p.check_sets()"]
    GRAMMAR --> CHECKSETS
    CHECKSETS --> LHS["assert lhs == expect_lhs"]
    CHECKSETS --> RHS["assert rhs == unused_rhs"]
    CHECKSETS --> RR["assert right_recursive == expect_right_recursive"]
```

Sources: [pytest/test_code_deparse.py:12-29](), [pytest/validate.py:65-120](), [pytest/test_grammar.py:13-54]()

---

## Integration Tests

Integration tests live in `test/` and are driven by `test/Makefile`. They operate on compiled `.pyc` files, calling `decompyle3.main.main()` directly.

### `test_pythonlib.py`

`do_tests(src_dir, obj_patterns, target_dir, opts)` is the core function. It:

1. Walks `src_dir` collecting `.pyc` files matching `obj_patterns`
2. Optionally re-compiles Python source files (via `py_compile.compile()`) when `--compile` is passed
3. Calls `main()` from `decompyle3.main` on the collected files
4. Reports `(tot_files, okay_files, failed_files, failed_verify)` counts
5. Optionally removes the output directory on success (`--no-rm` suppresses this)

The `test_options` dict maps CLI flag names to `(src_basedir, pattern, output_base_suffix, version)` tuples. Entries for versions `3.7`, `3.8`, and `3.8pypy` are generated programmatically.

```
test_options["bytecode-3.7"] → ("bytecode_3.7", PYC, "bytecode_3.7", "3.7")
test_options["bytecode-3.8"] → ("bytecode_3.8", PYC, "bytecode_3.8", "3.8")
```

Sources: [test/test_pythonlib.py:1-260]()

### `test_pyenvlib.py`

`do_tests()` in `test_pyenvlib.py` operates similarly but targets Python installations managed by `pyenv` under `~/.pyenv/versions/`. It discovers Python library paths for any version listed in `xdis.magics.python_versions` and truncates to the first `max_files` (default 200) after filtering out `site-packages` and `test` directories.

Sources: [test/test_pyenvlib.py:1-200]()

---

### `test/Makefile` Key Targets

| Target | What it does |
|---|---|
| `check-3.7` | `test_pythonlib.py --bytecode-3.7 --run --verify` then decompile 3.8 bytecode |
| `check-3.8` | `test_pythonlib.py --bytecode-3.8 --run --verify` then decompile 3.7 bytecode |
| `check-bytecode-37-run` | `test_pythonlib.py --bytecode-3.7 --run --verify-run` |
| `check-bytecode-38-run` | `test_pythonlib.py --bytecode-3.8 --run --verify-run` |
| `check-bytecode-3` | decompile both 3.7 and 3.8 bytecode (no run/verify) |
| `grammar-coverage-3.7` | run `test_pythonlib.py` with `SPARK_PARSER_COVERAGE` env set to collect grammar rule coverage |
| `clean-py-dis` | remove temporary `/tmp/py-dis-*` directories |

The `--verify` flag triggers syntax verification of the decompiled output. `--run` additionally executes the decompiled file and compares results. `--verify-run` combines both.

Sources: [test/Makefile:1-129]()

---

### Diagram: Integration Test Pipeline

**Figure 2: Integration Test Data Flow (`test_pythonlib.py`)**

```mermaid
flowchart TD
    MAKEFILE["test/Makefile\ncheck-3.7 / check-3.8"]
    SCRIPT["test_pythonlib.py\ndo_tests()"]
    PYCOMPILE["py_compile.compile()\n(optional --compile)"]
    PYC[".pyc files\nbytecode_3.7/ or bytecode_3.8/"]
    MAINPY["decompyle3.main.main()\nin_base, out_base, compiled_files"]
    DECOMPILED["Decompiled .py files\nin /tmp/py-dis-*/"]
    VERIFY{"do_verify mode"}
    SYNTAXCHK["syntax-verify\ncompile() decompiled source"]
    RUNVERIFY["verify-run\nexecute decompiled source\ncompare output"]
    RESULT["Report:\ntot / okay / failed / verify_failed"]

    MAKEFILE --> SCRIPT
    SCRIPT --> PYCOMPILE
    PYCOMPILE --> PYC
    PYC --> MAINPY
    MAINPY --> DECOMPILED
    DECOMPILED --> VERIFY
    VERIFY -- "weak" --> SYNTAXCHK
    VERIFY -- "verify-run" --> RUNVERIFY
    SYNTAXCHK --> RESULT
    RUNVERIFY --> RESULT
```

Sources: [test/test_pythonlib.py:102-200](), [test/Makefile:32-118]()

---

## Stdlib Exclusion Lists

For each supported version, a shell file lists test modules that are unconditionally skipped. These live in `test/stdlib/`:

- `test/stdlib/3.7-exclude.sh` — defines `SKIP_TESTS` associative array for Python 3.7
- `test/stdlib/3.8-exclude.sh` — defines `SKIP_TESTS` associative array for Python 3.8

Reasons for exclusion fall into several categories:

| Category | Examples |
|---|---|
| Parse errors (decompiler bug) | `test_compile.py`, `test_generators.py`, `test_inspect.py` |
| Test self-introspects on line numbers / bytecode | `test_dis.py`, `test_frame.py`, `test_traceback.py` |
| Test runs too long before decompilation | `test_io.py`, `test_datetime.py`, `test_tokenize.py` |
| Test fails on its own (not a decompiler issue) | `test___all__.py`, `test_argparse.py`, `test_ctypes.py` |
| Runtime test assertion failure after decompilation | `test_enum.py`, `test_set.py`, `test_decimal.py` |
| Platform/environment specific | `test_winconsoleio.py`, `test_curses.py`, `test_grp.py` |

The `BATCH` variable in each exclude script gates additional exclusions for headless/CI environments (e.g., POWER8 Debian).

Sources: [test/stdlib/3.7-exclude.sh:1-226](), [test/stdlib/3.8-exclude.sh:1-302]()

---

## Diagram: Test Suite Components and Their Code Entities

**Figure 3: Test Infrastructure Component Map**

```mermaid
graph TD
    subgraph pytest_dir["pytest/"]
        TG["test_grammar.py\ntest_grammar()\ntest_dup_rule()"]
        TCD["test_code_deparse.py\ntest_single_mode()\ntest_eval_mode()\ntest_lambda_mode()"]
        TBCK["test_build_const_key_map.py\ntest_build_const_key_map()"]
        VAL["validate.py\nvalidate_decompile()\nare_instructions_equal()"]
        TDEP["test_deparse.py\ncheck_expect()\nget_parsed_for_fn()"]
    end

    subgraph test_dir["test/"]
        TPL["test_pythonlib.py\ndo_tests()"]
        TPEL["test_pyenvlib.py\ndo_tests()"]
        MK["Makefile\ncheck-3.7, check-3.8\ncheck-bytecode-3.7\ngrammar-coverage-3.7"]
        EX37["stdlib/3.7-exclude.sh\nSKIP_TESTS[]"]
        EX38["stdlib/3.8-exclude.sh\nSKIP_TESTS[]"]
    end

    subgraph decompyle3_core["decompyle3/ (under test)"]
        MAINMOD["main.py\nmain()"]
        CDEP["semantics/pysource.py\ncode_deparse()"]
        GPP["parsers/main.py\nget_python_parser()"]
        CHECKSETS["PythonBaseParser\ncheck_sets()"]
    end

    TG --> GPP
    TG --> CHECKSETS
    TCD --> CDEP
    TBCK --> VAL
    VAL --> CDEP
    TDEP --> CDEP
    TPL --> MAINMOD
    TPEL --> MAINMOD
    MK --> TPL
    MK --> TPEL
    EX37 --> MK
    EX38 --> MK
```

Sources: [pytest/test_grammar.py:1-113](), [pytest/test_code_deparse.py:1-130](), [pytest/validate.py:1-120](), [test/test_pythonlib.py:1-260](), [test/Makefile:1-129]()

---

## `tox.ini` Configuration

`tox.ini` defines three environments: `py37`, `py38`, and `pypy`. Each installs `hypothesis`, `pytest`, and `flake8`, then runs:

```
python -W always make test
```

The `[flake8]` section excludes `.tox`, `./build`, `./tmp`, and `test/` from style checks.

Sources: [tox.ini:1-17]()

---

## Running the Tests

### Quick unit tests only

```bash
cd pytest
pytest
# or from repo root:
make pytest
```

### Integration test for a specific version

```bash
# From repo root, if running Python 3.7:
make check-3.7

# From test/ directory:
python test_pythonlib.py --bytecode-3.7 --run --verify

# Decompile without running:
python test_pythonlib.py --bytecode-3.7
python test_pythonlib.py --bytecode-3.8
```

### Grammar coverage collection

```bash
cd test
SPARK_PARSER_COVERAGE=/tmp/grammar-cover/spark-grammar-3.7.cover \
  python test_pythonlib.py --bytecode-3.7 --syntax-verify
```

### pyenv-based testing

```bash
cd test
python test_pyenvlib.py --3.7.8 --syntax-verify
python test_pyenvlib.py --3.7.8 --max 10
```

Sources: [test/Makefile:22-128](), [Makefile:22-60](), [test/test_pyenvlib.py:1-20]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompyle3/__init__.py](decompyle3/__init__.py)
- [decompyle3/parsers/p37/base.py](decompyle3/parsers/p37/base.py)
- [decompyle3/parsers/p37/full.py](decompyle3/parsers/p37/full.py)
- [decompyle3/parsers/p37/lambda_expr.py](decompyle3/parsers/p37/lambda_expr.py)
- [decompyle3/semantics/consts.py](decompyle3/semantics/consts.py)
- [decompyle3/semantics/customize3.py](decompyle3/semantics/customize3.py)
- [decompyle3/semantics/customize37.py](decompyle3/semantics/customize37.py)
- [decompyle3/semantics/pysource.py](decompyle3/semantics/pysource.py)
- [decompyle3/semantics/transform.py](decompyle3/semantics/transform.py)
- [decompyle3/util.py](decompyle3/util.py)
- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_code_deparse.py](pytest/test_code_deparse.py)
- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [pytest/validate.py](pytest/validate.py)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [tox.ini](tox.ini)

</details>



This page documents the pytest-based unit tests located in the `pytest/` directory. These tests validate specific components of the decompiler in isolation: grammar correctness, bytecode round-trip decompilation, and targeted regression cases. For the broader integration and stdlib round-trip tests, see [Integration and Stdlib Tests](#7.2). For CI configuration that runs these tests, see [CI/CD Workflows](#7.3).

---

## Overview

The unit tests exercise the decompiler's core pipeline at a fine-grained level. Rather than decompiling arbitrary `.pyc` files, they use Python's built-in `compile()` to produce controlled bytecode and verify that the decompiler's output is correct.

All tests skip automatically when the running interpreter version is outside the supported range (3.7 ≤ version < 3.9), enforced via `@pytest.mark.skipif` decorators.

**Test suite layout:**

| File | Primary function(s) tested | Depends on |
|---|---|---|
| `pytest/test_grammar.py` | Grammar rule structure validation | `get_python_parser`, `check_sets` |
| `pytest/test_code_deparse.py` | Source round-trip via `code_deparse` | `code_deparse`, `SourceWalker` |
| `pytest/validate.py` | Bytecode-level round-trip utility | `code_deparse`, `xdis.Bytecode` |
| `pytest/test_build_const_key_map.py` | `BUILD_CONST_KEY_MAP` dict decompilation | `validate_decompile` |
| `pytest/test_fjt.py` | Regression code bodies | Manual inspection |
| `pytest/test_deparse.py` | Fragment-level deparsing with offset tracking | `decompyle3.semantics.fragments` |

---

## `test_grammar.py` — Grammar Rule Validation

[pytest/test_grammar.py:1-113]()

This file contains two tests, both skipped outside Python 3.6–3.8.

### `test_grammar()`

Instantiates the parser for the current Python version via `get_python_parser()` and calls `check_sets()`, which returns:

- `lhs` — nonterminals that appear only on the left side (unreachable from grammar entry point)
- `rhs` — nonterminals that appear only on the right side (never produced)
- `tokens` — terminal tokens in the grammar
- `right_recursive` — right-recursive rules (these can cause ambiguity)
- `dup_rhs` — duplicate RHS productions across multiple rules

The test then asserts exact membership against known-expected sets:

```
expect_lhs = {"load_genexpr", "kv3", "lambda_start"}
unused_rhs = {"mkfunc", "except_pop_except", "classdefdeco1", "tryelsestmtc"}
expect_right_recursive = {("designList", ("store", "DUP_TOP", "designList"))}
```

Duplicate RHS entries for `COME_FROM`, `CONTINUE`, `JUMP_ABSOLUTE`, `LOAD_CONST`, `JUMP_LOOP`, and `JUMP_FORWARD` are expected and excluded from the assertion.

### `test_dup_rule()`

Calls `python_parser()` with `dups: True` in the debug options against the current frame's code object. This exercises the duplicate-rule detection path within the Earley parser infrastructure, ensuring that the grammar-loading machinery reports but does not crash on known duplicate productions.

**Grammar validation flow:**

```mermaid
flowchart TD
    A["test_grammar()"] --> B["get_python_parser(PYTHON_VERSION_TRIPLE)"]
    B --> C["Python37Parser / Python38Parser"]
    C --> D["check_sets()"]
    D --> E1["lhs: unreachable nonterminals"]
    D --> E2["rhs: unproduced nonterminals"]
    D --> E3["right_recursive: right-recursive rules"]
    D --> E4["dup_rhs: duplicate RHS productions"]
    E1 --> F["assert == expect_lhs"]
    E2 --> G["assert == unused_rhs"]
    E3 --> H["assert == expect_right_recursive"]
```

Sources: [pytest/test_grammar.py:1-113]()

---

## `test_code_deparse.py` — Source Round-Trip Tests

[pytest/test_code_deparse.py:1-129]()

This file tests that compiling a source expression and then deparsing its bytecode produces text identical (or equivalent) to the input. The central helper is `run_deparse()`:

[pytest/test_code_deparse.py:12-29]()

`run_deparse()` calls Python's built-in `compile()` on the expression string, then calls `code_deparse()` (from `decompyle3`) on the resulting code object. The `compile_mode` parameter controls whether the grammar variant used is `"exec"`, `"eval"`, or `"lambda"`. Note that when `compile_mode="lambda"` is requested, `compile()` itself is invoked with `"eval"`.

### Test Functions

| Function | `compile_mode` | Representative inputs |
|---|---|---|
| `test_single_mode` | `"single"` | `"1"`, `"i and (j or k)"`, `"j % 4"`, `"i = {}"` |
| `test_eval_mode` | `"eval"` | `"1"`, `"k == 1 or k == 2"`, `"i and j or k"` |
| `test_lambda_mode` | `"lambda"` | `"lambda *, d=0: d"`, `"lambda x: 1 if x < 2 else 3"` |

Each test iterates over its expression list, calls `run_deparse()`, and asserts `deparsed.text == expr` (modulo trailing newlines). On failure, `maybe_show_tree()` is called to print the full AST for debugging.

**Round-trip flow:**

```mermaid
flowchart LR
    SRC["expr string"] --> COMPILE["compile(expr, mode)"]
    COMPILE --> CO["code object"]
    CO --> CODE_DEPARSE["code_deparse(code, compile_mode=...)"]
    CODE_DEPARSE --> DEPARSED["deparsed.text"]
    DEPARSED --> ASSERT["assert deparsed.text == expr"]
```

Sources: [pytest/test_code_deparse.py:1-129]()

---

## `validate.py` — Bytecode-Level Round-Trip Utility

[pytest/validate.py:1-157]()

This module provides the `validate_decompile()` function used by multiple tests. Unlike the source-level comparison in `test_code_deparse.py`, this utility compares the **compiled bytecode** of the original and decompiled source.

### `validate_decompile(text, mode="exec")`

[pytest/validate.py:114-157]()

Steps:
1. Compile `text` → `original_code`
2. Call `code_deparse(original_code)` → `deparsed.text`
3. Compile `deparsed.text` → `decompiled_code`
4. Compare `original_code` and `decompiled_code` bytecode-for-bytecode using `are_code_objects_equal()`

### `are_instructions_equal(i1, i2)`

[pytest/validate.py:65-93]()

Compares two `xdis` instruction objects, ignoring:
- Line number differences (expected after decompilation)
- Code object address differences (compared symbolically)

Fields compared: `opname`, `opcode`, `arg`, `argval`, `argrepr`, `offset`, `is_jump_target`.

### `are_code_objects_equal(co1, co2)`

[pytest/validate.py:96-111]()

Zips instructions from two code objects via `xdis.Bytecode` and calls `are_instructions_equal` pairwise.

On failure, `print_diff()` attempts to render an HTML side-by-side diff of the original and decompiled source + bytecode text, falling back to a plain `difflib.Differ` diff.

**Bytecode round-trip flow:**

```mermaid
flowchart TD
    TEXT["source text"] --> C1["compile(text)  → original_code"]
    C1 --> CD["code_deparse(original_code)"]
    CD --> DTEXT["deparsed.text"]
    DTEXT --> C2["compile(deparsed.text)  → decompiled_code"]
    C1 --> EQ["are_code_objects_equal(original_code, decompiled_code)"]
    C2 --> EQ
    EQ --> PASS["PASS"]
    EQ --> FAIL["FAIL → print_diff()"]
```

Sources: [pytest/validate.py:1-157]()

---

## `test_build_const_key_map.py` — Dictionary Literal Tests

[pytest/test_build_const_key_map.py:1-31]()

This file exercises decompilation of Python dictionary literals, focusing on the `BUILD_CONST_KEY_MAP` bytecode opcode (used when all keys are compile-time constants).

The test is parameterized via `@pytest.mark.parametrize` over ten dictionary expressions:

```
"{0.: 'a', -1: 'b'}"      # BUILD_MAP (mixed key types)
"{'a':'b'}"                # BUILD_MAP (single string key)
"{b'0':1, b'2':3}"         # BUILD_CONST_KEY_MAP (bytes keys)
"{0: 1, 2: 3}"             # BUILD_CONST_KEY_MAP (int keys)
"{'a':'b','c':'d'}"        # BUILD_CONST_KEY_MAP (string keys)
...
```

Each entry is passed to `validate_decompile()` from `validate.py`, so the check is at the bytecode level.

Sources: [pytest/test_build_const_key_map.py:1-31]()

---

## `test_fjt.py` — Regression Code Bodies

[pytest/test_fjt.py:1-22]()

This file does not contain pytest test functions. Instead it contains Python function definitions that represent known-problematic bytecode patterns discovered during bug fixing:

- `bug(state, slotstate)` — a nested-if with an inner `for` loop
- `bug_loop(disassemble, tb=None)` — a `try/except` inside an `if`, followed by a `while` loop

These functions serve as regression targets. When imported and deparsed (typically via the CLI or manually), they verify that specific control-flow patterns are handled correctly. The `bug_loop` function is documented in the file as testing the case where `COME_FROM` was not being added, causing a `while` loop to not be detected.

Sources: [pytest/test_fjt.py:1-22]()

---

## `test_deparse.py` — Fragment-Level Offset Tests

[pytest/test_deparse.py:1-220]()

This file tests `decompyle3.semantics.fragments.code_deparse` (the fragment-based deparser), which additionally tracks `offsets`: a mapping from `(nonterminal_name, bytecode_offset)` to node information. This supports IDE tooling that needs to map between source positions and bytecode offsets.

The test helper `get_parsed_for_fn(fn)` deparsing the `__code__` object of a Python function defined in the same file. The `check_expect()` function then iterates over `parsed.offsets`, calls `deparsed_find()`, and asserts that `extract_node_info()` produces expected `selectedLine` and `markerLine` values.

> Note: `test_stuff()` currently contains an early `return` statement and does not assert anything at runtime. The function bodies (`map_stmts`, `return_stmt`, `try_stmt`, `for_range_stmt`, `list_comp`) and the expected output strings remain in the file as reference material.

Sources: [pytest/test_deparse.py:1-220]()

---

## Tox Configuration

[tox.ini:1-16]()

The `tox.ini` specifies three test environments:

| Environment | Python version |
|---|---|
| `py37` | Python 3.7 |
| `py38` | Python 3.8 |
| `pypy` | PyPy |

Dependencies for all environments: `hypothesis`, `pytest`, `flake8`.

The test command is:
```
python -W always make test {posargs}
```

Flake8 excludes `.tox`, `./build`, `./tmp`, and `test` directories, and suppresses a large set of style warnings to focus on logic errors only.

Sources: [tox.ini:1-16]()

---

## How Tests Relate to the Decompiler Pipeline

The diagram below maps each unit test to the pipeline stage it validates:

```mermaid
flowchart TD
    subgraph "pytest/ unit tests"
        TG["test_grammar.py\ntest_grammar()\ntest_dup_rule()"]
        TCD["test_code_deparse.py\ntest_single_mode()\ntest_eval_mode()\ntest_lambda_mode()"]
        TBK["test_build_const_key_map.py\ntest_build_const_key_map()"]
        VAL["validate.py\nvalidate_decompile()\nare_code_objects_equal()"]
        TFJ["test_fjt.py\nbug()\nbug_loop()"]
        TDP["test_deparse.py\ntest_stuff()"]
    end

    subgraph "Decompiler pipeline"
        PARSER["Parser\nPython37Parser / Python38Parser\ncheck_sets()"]
        CODEDEPARSE["code_deparse()\nSourceWalker"]
        FRAGMENTS["fragments.code_deparse()\noffsets tracking"]
    end

    TG -->|"validates grammar rules"| PARSER
    TCD -->|"source round-trip"| CODEDEPARSE
    TBK -->|"bytecode round-trip"| VAL
    VAL --> CODEDEPARSE
    TFJ -->|"regression input"| CODEDEPARSE
    TDP -->|"offset mapping"| FRAGMENTS
```

Sources: [pytest/test_grammar.py:1-113](), [pytest/test_code_deparse.py:1-129](), [pytest/validate.py:1-157](), [pytest/test_build_const_key_map.py:1-31](), [pytest/test_fjt.py:1-22](), [pytest/test_deparse.py:1-220]()

---

## Running the Unit Tests

To run all unit tests with pytest directly:

```
cd pytest
pytest
```

To run via tox for a specific environment:

```
tox -e py38
```

Individual test files can be run from the `pytest/` directory. Note that `validate.py` imports `validate_decompile` as a local module, so tests that use it (e.g. `test_build_const_key_map.py`) must be run from within the `pytest/` directory or with the directory on the Python path.

---

# Page: Integration and Stdlib Tests

# Integration and Stdlib Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [decompyle3/parsers/main.py](decompyle3/parsers/main.py)
- [decompyle3/parsers/p37/Makefile](decompyle3/parsers/p37/Makefile)
- [decompyle3/semantics/customize.py](decompyle3/semantics/customize.py)
- [test/.gitignore](test/.gitignore)
- [test/Makefile](test/Makefile)
- [test/run-and-email.sh](test/run-and-email.sh)
- [test/simple_source/bug38/04_misc_pyenv.py](test/simple_source/bug38/04_misc_pyenv.py)
- [test/simple_source/bug_pypy37/01_callback.py](test/simple_source/bug_pypy37/01_callback.py)
- [test/stdlib/run-and-email.sh](test/stdlib/run-and-email.sh)
- [test/stdlib/runtests3.sh](test/stdlib/runtests3.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)

</details>



This page documents the Makefile-driven integration tests and stdlib round-trip tests located in the `test/` directory. These are distinct from the pytest-based unit tests (see [Unit Tests](#7.1)) and the CI configuration that invokes them (see [CI/CD Workflows](#7.3)).

The integration tests verify that the decompiler can process real `.pyc` files — either from the host Python installation or from pyenv-managed versions — and produce output that is syntactically and semantically valid. They are the primary correctness signal for end-to-end decompilation.

---

## Overview

There are three overlapping test mechanisms in the `test/` directory:

| Script / File | Purpose | Entry Point |
|---|---|---|
| `test/test_pythonlib.py` | Decompile pre-compiled `.pyc` bytecode fixtures and optionally verify | `python test_pythonlib.py --bytecode-3.7 ...` |
| `test/test_pyenvlib.py` | Decompile stdlib modules from a pyenv-installed Python and optionally verify | `python test_pyenvlib.py --3.7.8 ...` |
| `test/stdlib/runtests3.sh` | Full round-trip: compile, decompile, then **run** the stdlib test suite | `bash runtests3.sh` |
| `test/Makefile` | Orchestrates all of the above by Python version | `make check-3.7`, `make check-3.8`, etc. |
| `test/run-and-email.sh` | Batch runner for `test_pyenvlib.py` across all pyenv versions, with email reporting | `bash run-and-email.sh` |
| `test/stdlib/run-and-email.sh` | Batch runner for `runtests3.sh` across all pyenv versions, with email reporting | `bash stdlib/run-and-email.sh` |

Both `test_pythonlib.py` and `test_pyenvlib.py` ultimately call `decompyle3.main.main()` — the same orchestration function used by the CLI (see [CLI and Public API](#6)).

---

## `test_pythonlib.py` — Bytecode Fixture Tests

[test/test_pythonlib.py:1-303]()

`test_pythonlib.py` operates on bytecode that is already present in subdirectories of `test/` (e.g., `bytecode_3.7/`, `bytecode_3.8/`). It can also optionally compile `.py` source files before testing.

### Test Option Registry

The script builds a `test_options` dict [test/test_pythonlib.py:61-83]() that maps a string key to a 4-tuple:

```
(src_basedir, file_pattern, output_base_suffix, python_version)
```

Keys are generated for versions `3.7`, `3.8`, and `3.8pypy`. For example:

| Key | Source directory | Pattern | Output suffix |
|---|---|---|---|
| `bytecode-3.7` | `bytecode_3.7/exec` | `*.pyc` | `bytecode_3.7` |
| `bytecode-3.7/run` | `bytecode_3.7/run` | `*.pyc` | `bytecode_3.7_run` |
| `bytecode-3.8` | `bytecode_3.8/exec` | `*.pyc` | `bytecode_3.8` |
| `bytecode-3.8pypy` | `bytecode_3.8pypy` | `*.pyc` | `bytecode_3.8pypy` |

The `compile_type` option selects a subdirectory of the source dir (`exec`, `run`, `lambda`, `list-comprehension`, `dict-comprehension`, `set-comprehension`) [test/test_pythonlib.py:115-126]().

### The `do_tests` Function

[test/test_pythonlib.py:102-201]()

`do_tests(src_dir, obj_patterns, target_dir, opts)` is the core of `test_pythonlib.py`:

1. Walks `src_dir` collecting files that match `obj_patterns` (e.g., `*.pyc`).
2. Optionally compiles `.py` sources if `--compile` is passed and the running Python version matches the target version.
3. Calls `decompyle3.main.main()` with `in_base`, `out_base`, `compiled_files`, and `do_verify`.
4. Exits with code `2` on decompilation failures, `3` on verification failures.
5. Removes the output temp directory on success (unless `--no-rm` is passed).

**Verification modes** passed to `main()` via `do_verify`:

| CLI flag | `do_verify` value | Behavior |
|---|---|---|
| *(none)* | `None` | No verification |
| `--syntax-verify` | `"weak"` | Parse the decompiled output with Python's `compile()` |
| `--verify-run` | `"verify-run"` | Run the decompiled output and check for exceptions |

### Invocation Examples

```sh
# Decompile 3.7 bytecode fixtures; run and verify output
python test_pythonlib.py --bytecode-3.7 --run --verify

# Decompile 3.8 bytecode fixtures; syntax-check the output only
python test_pythonlib.py --bytecode-3.8 --syntax-verify

# Force-compile source files before decompiling
python test_pythonlib.py --bytecode-3.7 --compile --syntax-verify

# Decompile only list-comprehension code fragments
python test_pythonlib.py --bytecode-3.8 --list-comprehension
```

**Sources:** [test/test_pythonlib.py:1-303]()

---

## `test_pyenvlib.py` — pyenv Stdlib Tests

[test/test_pyenvlib.py:1-220]()

`test_pyenvlib.py` is designed to decompile the stdlib from a specific pyenv-installed Python version rather than pre-committed bytecode fixtures. It looks up stdlib paths under `~/.pyenv/versions/`.

### Test Option Registry

The script discovers available Python versions from `xdis.magics.python_versions` [test/test_pyenvlib.py:35-84]() and populates `test_options` with entries of the form:

```
(src_basedir, pattern, output_base_suffix)
```

| Version type | Source path | Pattern |
|---|---|---|
| CPython (e.g. `3.7.8`) | `~/.pyenv/versions/3.7.8/lib/python3.7` | `*.pyc` |
| PyPy (e.g. `pypy3.5-5.9.0`) | `~/.pyenv/versions/pypy3.5-5.9.0/lib_pypy` | `*.pyc` |
| `native` | Last entry of `sys.path` | `*.cpython-{version}.pyc` |

### The `do_tests` Function

[test/test_pyenvlib.py:87-140]()

`do_tests(src_dir, patterns, target_dir, start_with, do_verify, max_files)`:

1. Walks `src_dir`, collecting all matching `.pyc` files.
2. Truncates the list to `max_files` (default 200), excluding `site-packages` and `test` directories if still over the limit [test/test_pyenvlib.py:125-133]().
3. Calls `decompyle3.main.main()`.
4. Returns `verify_failed_files + failed_files` as the exit code.

### Invocation Examples

```sh
# Decompile first 10 files from pyenv Python 3.7.8, with syntax verify
python test_pyenvlib.py --3.7.8 --syntax-verify --max 10

# Decompile up to 200 files from pyenv Python 3.8.5
python test_pyenvlib.py --3.8.5 --max 200
```

**Sources:** [test/test_pyenvlib.py:1-220]()

---

## `runtests3.sh` — Stdlib Round-Trip Tests

[test/stdlib/runtests3.sh:1-208]()

This script performs a full **compile → decompile → execute** round-trip on every `test_*.py` file in the CPython stdlib test suite for the active pyenv Python version. It is the most thorough of the three test mechanisms.

### How It Works

**Setup phase** [test/stdlib/runtests3.sh:28-113]():

1. Reads the active version from `pyenv local`.
2. Copies the stdlib `test/` directory into a temp dir (`/tmp/test${PYVERSION}/`).
3. Sets `PYTHONPATH` to point to the temp dir.
4. Loads a version-specific exclusion list (`3.7-exclude.sh` or `3.8-exclude.sh`) into the `SKIP_TESTS` associative array.

**Per-file loop** [test/stdlib/runtests3.sh:143-198]():

For each `test_*.py` file found:

1. **Pre-flight check**: Run the original file with Python. If it fails on its own, skip it.
2. **Timeout check**: If the file takes more than 30 seconds to run, skip it.
3. **Compile**: Run `compile-file.py` to produce a `.pyc`.
4. **Decompile**: Run `decompyle3` on the `.pyc`, writing the result back to the original filename.
5. **Execute**: Run the decompiled Python file with Python. Record pass/fail.

The `timeout_cmd` function [test/stdlib/runtests3.sh:49-65]() enforces a 30-second wall-clock timeout per test execution using background processes and `SIGTERM`.

**Exit**: Prints a summary (`Ran N unit-test files, M errors`) and exits with the total error count.

### Skip Mechanism

The `SKIP_TESTS` associative array controls which files are excluded. Version-specific excludes are loaded from sourced shell scripts:

- `test/stdlib/3.7-exclude.sh` for Python 3.7
- `test/stdlib/3.8-exclude.sh` for Python 3.8

Files like `test_dis.py` are always skipped because the decompiler changes line numbers, which makes the dis-module test irrelevant.

**Sources:** [test/stdlib/runtests3.sh:1-208]()

---

## Makefile Targets

[test/Makefile:1-130]()

The `test/Makefile` is the primary interface for running the integration tests. The top-level `Makefile` delegates to it via `$(MAKE) -C test`.

**Target map:**

```mermaid
flowchart TD
    toplevel_check["make check (top-level)"]
    check["make check (test/Makefile)"]
    check37["check-3.7"]
    check38["check-3.8"]
    check39["check-3.9"]
    check310["check-3.10"]
    check_bytecode3["check-bytecode-3"]
    check_bytecode_run["check-bytecode-3-run"]
    check_bytecode37_run["check-bytecode-37-run"]
    check_bytecode38_run["check-bytecode-38-run"]
    check_code_frag["check-code-fragments"]
    check_lc["check-bytecode-3-list-comprehension"]
    grammar_cov["grammar-coverage-3.7"]
    test_pythonlib["test_pythonlib.py"]
    test_pyenvlib["test_pyenvlib.py"]

    toplevel_check --> check
    check --> check37
    check --> check38
    check --> check39
    check --> check310

    check37 --> test_pythonlib
    check38 --> test_pythonlib
    check39 --> test_pythonlib
    check310 --> test_pythonlib

    check_bytecode3 --> check_code_frag
    check_bytecode3 --> check_bytecode_run
    check_code_frag --> check_lc
    check_lc --> test_pythonlib
    check_bytecode_run --> check_bytecode37_run
    check_bytecode_run --> check_bytecode38_run
    check_bytecode37_run --> test_pythonlib
    check_bytecode38_run --> test_pythonlib

    grammar_cov --> test_pythonlib
    grammar_cov --> test_pyenvlib
```

Sources: [test/Makefile:1-130](), [Makefile:1-121]()

### Key Makefile Targets

| Target | What it runs |
|---|---|
| `check-3.7` | `test_pythonlib.py --bytecode-3.7 --run --verify` then `--bytecode-3.8` |
| `check-3.8` | `test_pythonlib.py --bytecode-3.8 --run --verify` then `--bytecode-3.7` |
| `check-3.9`, `check-3.10` | No decompile for 3.9/3.10; only runs 3.7 and 3.8 bytecode fixtures |
| `check-bytecode-3.7` | `test_pythonlib.py --bytecode-3.7 --run --verify` |
| `check-bytecode-3.8` | `test_pythonlib.py --bytecode-3.8 --run --verify` |
| `check-bytecode-38pypy` | `test_pythonlib.py --bytecode-3.8pypy --run --verify-run` |
| `check-code-fragments` | `test_pythonlib.py --bytecode-3.8 --list-comprehension` |
| `grammar-coverage-3.7` | Runs `test_pythonlib.py` and `test_pyenvlib.py` with `SPARK_PARSER_COVERAGE` set |
| `clean-py-dis` | Removes temp dirs matching `/tmp/py-dis-*` |

The `COMPILE` variable can be set to `--compile` to force source compilation before each check. The `PYTHONLIB_OPTS` variable passes extra flags through to `test_pythonlib.py`.

**Sources:** [test/Makefile:22-130]()

---

## Data Flow: Compile → Decompile → Verify

The following diagram shows how all three test scripts interact with the core library:

```mermaid
flowchart TD
    subgraph "test_pythonlib.py"
        TPL_walk["os.walk(src_dir)"]
        TPL_compile["py_compile.compile()"]
        TPL_main["decompyle3.main.main()"]
        TPL_verify["do_verify: 'weak' or 'verify-run'"]
    end

    subgraph "test_pyenvlib.py"
        TPEL_walk["os.walk(src_dir)"]
        TPEL_truncate["files[:max_files]"]
        TPEL_main["decompyle3.main.main()"]
        TPEL_verify["do_verify='weak'"]
    end

    subgraph "runtests3.sh"
        RTS_preflight["python test_*.py (pre-flight)"]
        RTS_compile["compile-file.py"]
        RTS_decompile["decompyle3 <file>.pyc"]
        RTS_run["python <decompiled.py>"]
        RTS_timeout["timeout_cmd (30s)"]
    end

    subgraph "decompyle3.main.main()"
        M_scan["Scanner.ingest()"]
        M_parse["python_parser()"]
        M_walk["SourceWalker.gen_source()"]
        M_verify["verify output"]
    end

    PYC_fixtures[".pyc bytecode fixtures\n(test/bytecode_3.7/, test/bytecode_3.8/)"]
    PYENV_stdlib[".pyc files from\n~/.pyenv/versions/X.Y.Z/lib/"]
    CPython_stdlib["CPython stdlib test_*.py\n(/tmp/testX.Y/test/)"]

    PYC_fixtures --> TPL_walk --> TPL_compile --> TPL_main
    TPL_main --> TPL_verify
    TPL_main --> M_scan

    PYENV_stdlib --> TPEL_walk --> TPEL_truncate --> TPEL_main
    TPEL_main --> TPEL_verify
    TPEL_main --> M_scan

    CPython_stdlib --> RTS_preflight --> RTS_compile --> RTS_decompile --> RTS_run
    RTS_timeout --> RTS_run

    M_scan --> M_parse --> M_walk --> M_verify
```

Sources: [test/test_pythonlib.py:102-201](), [test/test_pyenvlib.py:87-140](), [test/stdlib/runtests3.sh:143-198]()

---

## Batch Reporting Scripts

Two shell scripts provide unattended multi-version testing with email notification.

### `test/run-and-email.sh`

[test/run-and-email.sh:1-92]()

Iterates over `$PYVERSIONS` (sourced from `admin-tools/pyenv-versions`) and for each version:

1. Calls `pyenv local $VERSION` to switch the active Python.
2. Runs `test_pyenvlib.py --max $MAX_TESTS --syntax-verify --$VERSION`.
3. Captures stdout/stderr to a log file.
4. Sends a pass/fail email to `$USER@localhost` and optionally to `$EMAIL`.
5. Appends a one-line summary to a shared mail body, sent at the end as a combined report.

Version-specific `MAX_TESTS` overrides are applied inline [test/run-and-email.sh:42-52]() (e.g., 3.7.8 is capped at 10 due to known failures).

### `test/stdlib/run-and-email.sh`

[test/stdlib/run-and-email.sh:1-80]()

Same structure, but invokes `runtests3.sh` instead of `test_pyenvlib.py`. Used for the full stdlib execute-round-trip suite.

### Script Interaction Summary

```mermaid
flowchart LR
    pyenv_versions["admin-tools/pyenv-versions\n($PYVERSIONS)"]

    subgraph "test/run-and-email.sh"
        RAE_loop["for VERSION in $PYVERSIONS"]
        RAE_pyenv["pyenv local $VERSION"]
        RAE_run["python test_pyenvlib.py\n--max $MAX_TESTS --syntax-verify"]
        RAE_mail["mail (pass/fail per version)"]
        RAE_summary["mail (combined summary)"]
    end

    subgraph "test/stdlib/run-and-email.sh"
        SRAE_loop["for VERSION in $PYVERSIONS"]
        SRAE_pyenv["pyenv local $VERSION"]
        SRAE_run["bash runtests3.sh"]
        SRAE_mail["mail (pass/fail per version)"]
        SRAE_summary["mail (combined summary)"]
    end

    pyenv_versions --> RAE_loop --> RAE_pyenv --> RAE_run --> RAE_mail --> RAE_summary
    pyenv_versions --> SRAE_loop --> SRAE_pyenv --> SRAE_run --> SRAE_mail --> SRAE_summary
```

Sources: [test/run-and-email.sh:1-92](), [test/stdlib/run-and-email.sh:1-80]()

---

## Grammar Coverage

A special Makefile target `grammar-coverage-3.7` [test/Makefile:104-109]() measures which grammar rules are exercised during integration tests:

```sh
rm $(COVER_DIR)/spark-grammar-3.7.cover || /bin/true
SPARK_PARSER_COVERAGE=$(COVER_DIR)/spark-grammar-3.7.cover python test_pythonlib.py --bytecode-3.7-run --verify-run
SPARK_PARSER_COVERAGE=$(COVER_DIR)/spark-grammar-3.7.cover python test_pythonlib.py --bytecode-3.7 --syntax-verify
SPARK_PARSER_COVERAGE=$(COVER_DIR)/spark-grammar-3.7.cover python test_pyenvlib.py --3.7.3 --max=1000
```

The `SPARK_PARSER_COVERAGE` environment variable is consumed by spark-parser to record which grammar rules were applied during parsing. The coverage file is written to `../tmp/grammar-cover/spark-grammar-3.7.cover` by default (`COVER_DIR=../tmp/grammar-cover`).

Sources: [test/Makefile:104-109](), [test/Makefile:19]()

---

## Supported Versions and Limitations

| Python version | `test_pythonlib.py` | `test_pyenvlib.py` | `runtests3.sh` |
|---|---|---|---|
| 3.7 | ✅ decompile + verify | ✅ | ✅ |
| 3.8 | ✅ decompile + verify | ✅ | ✅ |
| 3.8 PyPy | ✅ decompile + verify | ✅ | ✅ |
| 3.9 | ❌ no 3.9 support; runs 3.7/3.8 fixtures only | ❌ | ❌ |
| 3.10+ | ❌ no support; runs 3.7/3.8 fixtures only | ❌ | ❌ |

When running under Python 3.9 or later, `check-3.9` and `check-3.10` in the Makefile [test/Makefile:48-57]() still run the 3.7 and 3.8 bytecode fixture checks via `test_pythonlib.py`, but print a note that the current version is not directly supported.

Sources: [test/Makefile:48-57](), [test/test_pythonlib.py:66-82]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.isort.cfg](.isort.cfg)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.travis.yml](.travis.yml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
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
- [appveyor/install.ps1](appveyor/install.ps1)
- [appveyor/run_with_env.cmd](appveyor/run_with_env.cmd)
- [decompyle3/parsers/reduce_check/joined_str_check.py](decompyle3/parsers/reduce_check/joined_str_check.py)
- [decompyle3/version.py](decompyle3/version.py)
- [pyproject.toml](pyproject.toml)
- [pytest/Makefile](pytest/Makefile)
- [requirements-dev.txt](requirements-dev.txt)
- [test/simple_source/expression/06_huge_list.py](test/simple_source/expression/06_huge_list.py)

</details>



This page documents the continuous integration and delivery setup for `python-decompyle3`, covering the GitHub Actions workflows, Travis CI configuration, and CircleCI configuration. It focuses on trigger conditions, Python version matrices, dependency installation strategies, and the two active development branches.

For information about what the `make check` target actually runs, see [Unit Tests](#7.1) and [Integration and Stdlib Tests](#7.2).

---

## Overview

The project uses three CI systems simultaneously:

| System | Configuration File | Status |
|---|---|---|
| GitHub Actions (Ubuntu) | `.github/workflows/ubuntu.yml` | Active |
| GitHub Actions (macOS) | `.github/workflows/macos.yml` | Active |
| GitHub Actions (Windows) | `.github/workflows/windows.yml` | Active |
| Travis CI | `.travis.yml` | Active (older) |
| CircleCI | `.circleci/config.yml` | Partially active |

All CI systems invoke `make check` as the final test step, which runs the pytest unit tests. The full stdlib integration tests (see [Integration and Stdlib Tests](#7.2)) are not run in CI — they are run locally using `runtests3.sh`.

---

## Two-Branch Strategy

The repository maintains two long-lived branches with separate Python version targets. Each CI system is aware of both.

**Branch: `master`**
- Runner Python: **3.13**
- Purpose: Run the decompiler under current Python; decompile 3.7/3.8 bytecode
- Requires xdis from git HEAD (not yet released to PyPI at time of writing)

**Branch: `python-3.7-to-3.10`**
- Runner Python: **3.8**
- Purpose: Support decompiling bytecode for Python 3.7 through 3.10 using an older runtime
- Uses xdis from PyPI release

The `admin-tools/setup-master.sh` and `admin-tools/setup-python-3.7.sh` scripts handle local checkout of corresponding dependency branches.

---

## GitHub Actions

### Trigger Configuration

All three platform workflows share identical trigger rules:

[.github/workflows/ubuntu.yml:3-7]()

```yaml
on:
  push:
    branches: [ master, python-3.7-to-3.10 ]
  pull_request:
    branches: [ master, python-3.7-to-3.10 ]
```

Each workflow defines two jobs, gated by a branch condition so only the appropriate job runs.

### Job Matrix

The following diagram maps branches to jobs and their key parameters across all three platform files.

**Diagram: GitHub Actions Branch-to-Job Mapping**

```mermaid
flowchart TD
    Push["push or pull_request"]
    Push --> BranchCheck{"branch?"}

    BranchCheck -->|"master"| MasterJobs["build-master\n(all 3 platforms)"]
    BranchCheck -->|"python-3.7-to-3.10"| OldJobs["build-37-to-310\n(all 3 platforms)"]

    MasterJobs --> MasterPython["Python 3.13\nactions/setup-python@v5"]
    MasterJobs --> MasterXdis["pip install --local -e\ngit+https://github.com/rocky/python-xdis.git#egg=xdis"]
    MasterJobs --> MasterInstall["pip install -e .\npip install -r requirements-dev.txt"]
    MasterJobs --> MasterTest["make check"]

    OldJobs --> OldPython["Python 3.8\nactions/setup-python@v5"]
    OldJobs --> OldInstall["pip install -e .\npip install -r requirements-dev.txt"]
    OldJobs --> OldTest["make check"]
```

Sources: [.github/workflows/ubuntu.yml:1-50](), [.github/workflows/windows.yml:1-50](), [.github/workflows/macos.yml:1-50]()

### Per-Platform Job Definitions

| Platform | Workflow File | Runner |
|---|---|---|
| Ubuntu | `.github/workflows/ubuntu.yml` | `ubuntu-latest` |
| macOS | `.github/workflows/macos.yml` | `macos-latest` |
| Windows | `.github/workflows/windows.yml` | `windows-latest` |

All three files are structurally identical. The `build-master` job uses `actions/checkout@v4` pinned to the `master` ref; the `build-37-to-310` job checks out `python-3.7-to-3.10`.

### xdis Dependency Strategy

The `master` branch installs `xdis` from its git HEAD rather than PyPI. This is noted inline in the workflow files:

[.github/workflows/ubuntu.yml:23-26]()

```yaml
# Until the next xdis release
pip install --local -e git+https://github.com/rocky/python-xdis.git#egg=xdis
```

The `python-3.7-to-3.10` branch does not do this — it relies on the PyPI-released version of `xdis` installed as a declared dependency via `pip install -e .`.

---

## Travis CI

[.travis.yml:1-19]()

Travis CI tests both Python 3.7 and 3.8 in parallel. Like the `master` GitHub Actions jobs, it installs `xdis` from git:

```yaml
install:
- pip install git://github.com/rocky/python-xdis.git#egg=xdis
- pip install -e .
- pip install -r requirements-dev.txt

script:
- python ./setup.py develop && COMPILE='--compile' make check
```

The `COMPILE='--compile'` flag passed to `make check` causes the test suite to compile test source files before decompiling them, exercising the round-trip more thoroughly.

The `data-driven-pytest` branch is explicitly excluded from Travis CI runs:

[.travis.yml:16-18]()

```yaml
branches:
  except:
    - data-driven-pytest
```

---

## CircleCI

[.circleci/config.yml:1-99]()

CircleCI defines a `build-python-3-11` job (the name is historical; it currently uses a `cimg/python:3.13` Docker image) that runs only on `master`.

The Python 3.8 job (`build-python-3-8`) is fully commented out in the configuration. The workflow filter restricts `build-python-3-11` to the `master` branch only:

```yaml
workflows:
  build-on-branches:
    jobs:
      - build-python-3-11:
          filters:
            branches:
              only: master
```

The CircleCI job uses dependency caching keyed to `v1-dep-{{ .Branch }}-{{ epoch }}` and stores both test results and artifacts at `/tmp/circleci-test-results` and `/tmp/circleci-artifacts`.

Like the GitHub Actions `master` jobs, it installs `xdis` from git HEAD:

[.circleci/config.yml:25-26]()

```yaml
- run: pip install git+https://github.com/rocky/python-xdis#egg=xdis
- run: pip install -e .
```

---

## Dependency Installation Summary

**Diagram: Dependency Installation by Branch and CI System**

```mermaid
flowchart LR
    subgraph "master branch"
        GH_master["GitHub Actions\nbuild-master"]
        Travis["Travis CI\npython 3.7, 3.8"]
        Circle["CircleCI\nbuild-python-3-11"]
    end

    subgraph "python-3.7-to-3.10 branch"
        GH_old["GitHub Actions\nbuild-37-to-310"]
    end

    subgraph "xdis source"
        XdisGit["github.com/rocky/python-xdis\n(git HEAD)"]
        XdisPyPI["xdis\n(PyPI release via pyproject.toml)"]
    end

    subgraph "decompyle3 install"
        EditableInstall["pip install -e ."]
        DevReqs["requirements-dev.txt\n(flake8, hypothesis==6.24.2, pytest)"]
    end

    GH_master --> XdisGit
    Travis --> XdisGit
    Circle --> XdisGit
    GH_old --> XdisPyPI

    GH_master --> EditableInstall
    Travis --> EditableInstall
    Circle --> EditableInstall
    GH_old --> EditableInstall

    GH_master --> DevReqs
    Travis --> DevReqs
    GH_old --> DevReqs
```

Sources: [.github/workflows/ubuntu.yml:1-50](), [.travis.yml:1-19](), [.circleci/config.yml:1-46](), [requirements-dev.txt:1-3]()

---

## What `make check` Runs

All CI systems call `make check` (or `python ./setup.py develop && COMPILE='--compile' make check` in Travis). The `make check` target runs the pytest suite located in the `pytest/` directory. See [Unit Tests](#7.1) for a description of what those tests cover.

---

## Pre-commit Hooks (Local CI)

The repository includes a `.pre-commit-config.yaml` for local developer enforcement of code style. This is not part of remote CI but complements it.

[.pre-commit-config.yaml:1-31]()

| Hook | Tool | Stage |
|---|---|---|
| `check-merge-conflict` | pre-commit-hooks | pre-commit |
| `debug-statements` | pre-commit-hooks | pre-commit |
| `end-of-file-fixer` | pre-commit-hooks | pre-commit |
| `trailing-whitespace` | pre-commit-hooks | pre-commit |
| `isort` | isort 5.13.2 | pre-commit |
| `black` | black 23.12.1 | pre-commit |

`flake8` is present in `requirements-dev.txt` but its pre-commit hook is commented out in `.pre-commit-config.yaml`.

---

## Branch and CI Coverage Matrix

**Diagram: CI Coverage by Branch and Platform**

```mermaid
flowchart TD
    subgraph "Branches"
        B1["master\n(Python 3.13 runner)"]
        B2["python-3.7-to-3.10\n(Python 3.8 runner)"]
    end

    subgraph "GitHub Actions"
        GA_U["ubuntu.yml\nbuild-master / build-37-to-310"]
        GA_M["macos.yml\nbuild-master / build-37-to-310"]
        GA_W["windows.yml\nbuild-master / build-37-to-310"]
    end

    subgraph "Travis CI"
        T1[".travis.yml\npython: 3.7, 3.8"]
    end

    subgraph "CircleCI"
        C1["config.yml\nbuild-python-3-11\n(master only)"]
    end

    B1 --> GA_U
    B1 --> GA_M
    B1 --> GA_W
    B1 --> T1
    B1 --> C1

    B2 --> GA_U
    B2 --> GA_M
    B2 --> GA_W
    B2 --> T1
```

Sources: [.github/workflows/ubuntu.yml:1-50](), [.github/workflows/macos.yml:1-50](), [.github/workflows/windows.yml:1-50](), [.travis.yml:1-19](), [.circleci/config.yml:87-99]()

---

# Page: Contributing and Bug Reporting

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