# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [pyproject.toml](pyproject.toml)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/Makefile](test/Makefile)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page provides a high-level overview of the `uncompyle6` architecture, explaining the main components and their relationships. `uncompyle6` is a Python bytecode decompiler that converts compiled Python bytecode (`.pyc`/`.pyo` files) back into Python source code. The system supports multiple Python versions, from Python 1.0 to Python 3.8 [README.rst:18-22]().

## Core Architecture

The decompilation process in `uncompyle6` follows a pipeline that bridges the gap between raw bytecode and high-level source code [uncompyle6/main.py:171-183]().

```mermaid
flowchart TD
    PYC["Python Bytecode (.pyc/.pyo)"] --> SCANNER["Scanner (uncompyle6.scanner)"]
    SCANNER -->|"Token Stream"| PARSER["Parser (uncompyle6.parser)"]
    PARSER -->|"SyntaxTree"| SOURCEWALKER["SourceWalker (uncompyle6.semantics.pysource)"]
    SOURCEWALKER -->|"Python Source Code"| PY["Python Source (.py)"]
    
    VERSION["Python Version Detection"] -.-> SCANNER
    VERSION -.-> PARSER
    VERSION -.-> SOURCEWALKER
```

Sources: [uncompyle6/main.py:75-93](), [uncompyle6/semantics/pysource.py:19-27](), [uncompyle6/parser.py:47-115]()

Each stage of the pipeline has version-specific implementations to handle the evolution of the Python language. The version detection system, primarily handled via `xdis`, determines which scanner, parser, and source walker implementations to use based on the bytecode's magic number [uncompyle6/main.py:222-233]().

## Scanner System

The Scanner is responsible for ingesting Python bytecode and converting it into tokens. Unlike a simple disassembler, the `uncompyle6` scanner performs "opcode massaging" to prepare the stream for a grammar-based parser [uncompyle6/semantics/pysource.py:21-27]().

```mermaid
flowchart TD
    BYTECODE["Bytecode (co_code)"] --> SCANNER["Scanner.ingest()"]
    SCANNER --> TOKENS["Token Stream"]
    
    subgraph "Scanner Operations"
        OPCODES["Fetch Opcode via xdis"]
        FIND_JUMPS["Identify Jump Targets"]
        MODIFY["Modify Token Stream"]
    end
    
    subgraph "Token Modifications (massaging)"
        COME_FROM["Add COME_FROM pseudo-ops"]
        CLASSIFY["Classify LOAD_CONST types"]
        ARGS["Append argument counts to opnames"]
    end
    
    MODIFY --> COME_FROM
    MODIFY --> CLASSIFY
    MODIFY --> ARGS
```

Sources: [uncompyle6/scanner.py:142-143](), [uncompyle6/semantics/pysource.py:142-143]()

Key features of the scanner system:
1. **COME_FROM insertion**: The scanner identifies jump targets and inserts synthetic `COME_FROM` tokens. These are crucial for the parser to identify the boundaries of blocks like `if`, `while`, and `try` [uncompyle6/parsers/parse3.py:76-76]().
2. **Version-specific subclasses**: Implementations like `Scanner27` or `Scanner38` handle changes in how Python manages the stack or represents constants [uncompyle6/scanner.py:142-143]().
3. **Instruction classification**: Tokens are enriched with attributes like `pattr` (the value of a constant or name) and `offset` [uncompyle6/parser.py:37-40]().

Sources: [uncompyle6/scanner.py:113-143](), [uncompyle6/parsers/parse3.py:74-77]()

## Parser System

The Parser converts the token stream into a `SyntaxTree`. It uses the `spark_parser` framework, which implements an Earley-algorithm parser capable of handling the complex, ambiguous grammars found in Python bytecode [uncompyle6/parser.py:24-47]().

```mermaid
flowchart TD
    TOKENS["Token Stream (Token objects)"] --> PARSER["PythonParser (GenericASTBuilder)"]
    PARSER --> AST["SyntaxTree"]
    
    PARSER --> GRAMMAR["Grammar Rules (p_grammar)"]
    PARSER --> CUSTOMIZE["customize_for_version()"]
    
    subgraph "Parser Entities"
        REDUCE["reducecheck.py (Validation)"]
        SYNTAX_TREE["SyntaxTree (treenode.py)"]
    end
    
    CUSTOMIZE --> GRAMMAR
    GRAMMAR --> REDUCE
```

Sources: [uncompyle6/parser.py:47-115](), [uncompyle6/parsers/parse3.py:50-55](), [uncompyle6/parsers/treenode.py:46-46]()

Key aspects of the parser system:
1. **Grammar Inheritance**: Version-specific parsers (e.g., `Python36Parser`) inherit from base parsers (`Python35Parser`, `Python3Parser`) and add or override rules using docstring-based definitions [uncompyle6/parsers/parse36.py:27-30](), [uncompyle6/parsers/parse3.py:50-53]().
2. **Dynamic Rule Injection**: Functions like `add_unique_rule` allow the parser to adapt to specific bytecode patterns encountered at runtime [uncompyle6/parser.py:122-135]().
3. **Reduce Checks**: Because bytecode can be ambiguous, the parser uses a `reducecheck` system to validate whether a grammar reduction is logically sound based on the surrounding context [uncompyle6/parsers/parse3.py:34-45]().

Sources: [uncompyle6/parser.py:149-156](), [uncompyle6/parsers/parse2.py:37-40](), [uncompyle6/parsers/parse3.py:119-140]()

## Source Code Generation (SourceWalker)

The `SourceWalker` (and its specialized variants) traverses the `SyntaxTree` to produce Python source. It is heavily table-driven, using templates to map non-terminals to strings [uncompyle6/semantics/pysource.py:19-27]().

```mermaid
flowchart TD
    AST["SyntaxTree"] --> SW["SourceWalker.traverse()"]
    SW -->|"Template Lookup"| TABLES["TABLE_DIRECT / TABLE_R"]
    TABLES -->|"Format Engine"| SOURCE["Python Source String"]
    
    subgraph "Formatting Specifiers"
        C["%c (Recurse child)"]
        P["%p (Precedence)"]
        IND["%| %+ %- (Indentation)"]
        EVAL["%{expr} (Eval context)"]
    end
```

Sources: [uncompyle6/semantics/pysource.py:45-59](), [uncompyle6/semantics/pysource.py:80-131](), [uncompyle6/semantics/consts.py:194-200]()

Key aspects of source generation:
1. **Precedence System**: The `PRECEDENCE` table ensures that parentheses are only added when necessary, maintaining readable code [uncompyle6/semantics/consts.py:54-128]().
2. **Template Specifiers**:
    - `%c`: Recursively evaluates a child node [uncompyle6/semantics/pysource.py:82-86]().
    - `%|`, `%+`, `%-`: Manage the indentation stack for blocks like `if` or `for` [uncompyle6/semantics/pysource.py:111-115]().
    - `%{EXPR}`: Executes Python code within the context of the current node to handle dynamic formatting [uncompyle6/semantics/pysource.py:117-117]().
3. **Specialized Walkers**:
    - `FragmentsWalker`: Used for deparsing specific bytecode offsets, mapping instructions to source fragments [uncompyle6/semantics/fragments.py:150-177]().
    - `LineMapWalker`: Generates a mapping between bytecode offsets and source line numbers [uncompyle6/semantics/linemap.py:38-38]().

Sources: [uncompyle6/semantics/pysource.py:157-158](), [uncompyle6/semantics/consts.py:180-183](), [uncompyle6/semantics/fragments.py:104-147]()

## Data Flow Summary

| Stage | Input | Primary Class/Function | Output |
| :--- | :--- | :--- | :--- |
| **Scanning** | Bytecode | `Scanner.ingest()` [uncompyle6/scanner.py:113]() | `list[Token]` |
| **Parsing** | `list[Token]` | `PythonParser.parse()` [uncompyle6/parser.py:47]() | `SyntaxTree` |
| **Transformation** | `SyntaxTree` | `TreeTransform` | Optimized `SyntaxTree` |
| **Generation** | `SyntaxTree` | `SourceWalker` [uncompyle6/semantics/pysource.py:150]() | `str` (Source Code) |

Sources: [uncompyle6/main.py:167-183](), [uncompyle6/semantics/pysource.py:19-54]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [bin/pydisassemble](bin/pydisassemble)
- [bin/uncompyle6](bin/uncompyle6)
- [pyproject.toml](pyproject.toml)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/Makefile](test/Makefile)
- [test/simple_source/bug26/05-ret-or.py](test/simple_source/bug26/05-ret-or.py)
- [test/simple_source/def/03_star_arg.py](test/simple_source/def/03_star_arg.py)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/__init__.py](uncompyle6/bin/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page describes how to install and use `uncompyle6`, a Python cross-version bytecode decompiler. It covers installation methods, basic command-line usage, available options, and programmatic API usage. For information about the overall architecture and internal design, see [Architecture](#1.1).

## Installation

`uncompyle6` can be installed using several methods depending on your target Python version.

### From PyPI

For recent Python releases (Python 3.11+), install directly via pip:

```bash
pip install uncompyle6
```

[README.rst:108-110]()

### Version-Specific Installation (Pre-3.11)

Because Python packaging and language features have drifted significantly, `uncompyle6` maintains separate branches and tarballs for older Python versions. For versions before 3.11, download the specific tarball from GitHub Releases:

| Python Version | Recommended Tarball Pattern |
|----------------|-----------------------------|
| 3.6 - 3.11     | `uncompyle6_36-x.y.z.tar.gz` |
| 3.3 - 3.5      | `uncompyle6_33-x.y.z.tar.gz` |
| 3.0 - 3.2      | `uncompyle6_30-x.y.z.tar.gz` |
| 2.4 - 2.7      | `uncompyle6_24-x.y.z.tar.gz` |

[README.rst:112-123]()

### From Source

To install from source, ensure you have checked out the correct Git branch for your environment (e.g., `master` for 3.11+, `python-3.6-to-3.10` for middle versions, or `python-2.4-to-2.7` for legacy support):

```bash
git checkout <branch-name>
pip install -e .
```

[README.rst:88-98](), [README.rst:137-143]()

### Dependencies

The core functionality relies on:
- `xdis`: Cross-version Python bytecode disassembler and loader.
- `spark-parser`: The Earley-based parser engine used for grammar reduction.
- `click`: Used for the modern CLI implementation.

Sources: [uncompyle6/bin/uncompile.py:15-16](), [uncompyle6/main.py:26-33](), [README.rst:132-133]()

## Command-Line Usage

### CLI Tools

The package provides two main entry points:
1. `uncompyle6`: The primary decompiler.
2. `pydisassemble`: A cross-version disassembler (powered by `xdis`).

[uncompyle6/bin/uncompile.py:22-23](), [uncompyle6/bin/pydisassemble.py]()

### Basic Usage Examples

```bash
uncompyle6 file.pyc                    # Decompile to stdout
uncompyle6 -o . file1.pyc file2.pyc    # Decompile to files in current directory
uncompyle6 -r /usr/lib/python3.6       # Recursively decompile a directory
```

[uncompyle6/bin/uncompile.py:35-50](), [uncompyle6/bin/uncompile.py:179-188]()

### Primary Options

| Option | Description |
|--------|-------------|
| `-o, --output` | Path to output decompiled files. [uncompyle6/bin/uncompile.py:119-126]() |
| `-r, --recurse` | Recurse directories looking for `.pyc` and `.pyo`. [uncompyle6/bin/uncompile.py:112-117]() |
| `--verify` | Compare generated source with input bytecode (`run` or `syntax`). [uncompyle6/bin/uncompile.py:108-111]() |
| `-a, --asm` | Include disassembly in output. [uncompyle6/bin/uncompile.py:91]() |
| `-g, --grammar` | Show matching grammar rules (debug). [uncompyle6/bin/uncompile.py:92]() |
| `-t, --tree` | Show parse tree. [uncompyle6/bin/uncompile.py:93]() |
| `-T, --tree++` | Show parse tree and AST. [uncompyle6/bin/uncompile.py:94-100]() |
| `--fragments` | Use fragment deparser for partial code. [uncompyle6/bin/uncompile.py:56]() |
| `--linemaps` | Generate bytecode-to-source line mappings. [uncompyle6/bin/uncompile.py:101-106]() |

## Decompilation Pipeline

The following diagram bridges the high-level logic to specific code entities within the `uncompyle6` namespace.

```mermaid
graph TD
    subgraph "CLI Entry"
        BIN["uncompyle6/bin/uncompile.py:main_bin"]
    end

    subgraph "Core Logic"
        MAIN["uncompyle6/main.py:decompile_file"]
        LOAD["xdis.load:load_module"]
        DEC["uncompyle6/main.py:decompile"]
    end

    subgraph "Processing Engines"
        WALK["uncompyle6.semantics.pysource:code_deparse"]
        FRAG["uncompyle6.semantics.fragments:code_deparse"]
        MAP["uncompyle6.semantics.linemap:deparse_code_with_map"]
    end

    BIN --> MAIN
    MAIN --> LOAD
    MAIN --> DEC
    DEC --> WALK
    DEC --> FRAG
    DEC --> MAP
```

Sources: [uncompyle6/bin/uncompile.py:142-155](), [uncompyle6/main.py:75-93](), [uncompyle6/main.py:205-233]()

## API Usage

### Programmatic Access

You can integrate decompilation into your own Python tools using the public API in `uncompyle6/__init__.py`.

```mermaid
graph LR
    subgraph "Public API (uncompyle6/__init__.py)"
        DF["decompile_file"]
        CD["code_deparse"]
        DC2S["deparse_code2str"]
    end

    subgraph "Implementation (uncompyle6/main.py)"
        M_DF["decompile_file"]
    end

    subgraph "Implementation (uncompyle6/semantics/pysource.py)"
        S_CD["code_deparse"]
        S_DC2S["deparse_code2str"]
    end

    DF --> M_DF
    CD --> S_CD
    DC2S --> S_DC2S
```

Sources: [uncompyle6/__init__.py:40-52](), [uncompyle6/main.py:205-216](), [uncompyle6/semantics/pysource.py:2463-2475]()

### Code Examples

```python
import uncompyle6
import sys

# 1. Decompile a .pyc file directly to a stream
with open("output.py", "w") as f:
    uncompyle6.decompile_file("example.pyc", outstream=f)

# 2. Decompile a live code object to a string
def target(): return 1 + 2
source_code = uncompyle6.deparse_code2str(target.__code__)
print(source_code)
```

Sources: [uncompyle6/main.py:205-216](), [uncompyle6/__init__.py:41-42]()

## Verification and Testing

### Verification Methods

`uncompyle6` supports different levels of verification to ensure decompilation correctness:

1.  **Syntax Verification**: Uses `ast.parse()` to ensure the output is valid Python code. [uncompyle6/main.py:64-72]()
2.  **Strong Verification**: Compares the bytecode of the decompiled and recompiled source against the original bytecode using `uncompyle6.verify.cmp_code_objects`. [uncompyle6/verify.py:172-184]()
3.  **Runtime Verification**: Compiles and executes the decompiled code, checking for successful exit. [uncompyle6/bin/uncompile.py:58]()

### Running the Test Suite

The repository includes a comprehensive test suite covering Python versions 1.0 through 3.8.

```bash
make check              # Runs tests for the current Python version
make check-short        # Runs a subset of quick tests
python test/test_pyenvlib.py --all --verify  # Exhaustive library test
```

Sources: [test/Makefile:29-31](), [test/test_pyenvlib.py:7-13](), [Makefile:25-27]()

## Troubleshooting

When decompilation fails (resulting in a `.pyc_dis_failed` file), use these options to generate debug info for bug reports:

-   **`--grammar`**: Dumps the grammar reduction steps. If the parser stalls, this identifies which rule failed to match. [uncompyle6/main.py:139-140]()
-   **`--tree`**: Dumps the AST before or after transformations. [uncompyle6/bin/uncompile.py:93-100]()
-   **`--asm`**: Dumps the tokenized assembly. [uncompyle6/bin/uncompile.py:213-216]()

Sources: [uncompyle6/main.py:142-144](), [uncompyle6/bin/uncompile.py:66-73]()

---

# Page: Python Version Support

# Python Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.travis.yml](.travis.yml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-2.4.sh](admin-tools/merge-for-2.4.sh)
- [admin-tools/merge-for-3.0.sh](admin-tools/merge-for-3.0.sh)
- [admin-tools/merge-for-3.3.sh](admin-tools/merge-for-3.3.sh)
- [admin-tools/merge-for-3.6.sh](admin-tools/merge-for-3.6.sh)
- [admin-tools/pyenv-3.0-3.2-versions](admin-tools/pyenv-3.0-3.2-versions)
- [admin-tools/pyenv-3.6-3.10-versions](admin-tools/pyenv-3.6-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-2.4.sh](admin-tools/setup-python-2.4.sh)
- [admin-tools/setup-python-3.0.sh](admin-tools/setup-python-3.0.sh)
- [admin-tools/setup-python-3.3.sh](admin-tools/setup-python-3.3.sh)
- [admin-tools/setup-python-3.6.sh](admin-tools/setup-python-3.6.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page details the Python versions supported by `uncompyle6` for both decompilation and execution, and explains the architectural strategies used to manage the evolution of the Python language over 24 years.

## Supported Python Versions

`uncompyle6` supports decompiling bytecode from Python versions 1.0 through 3.8. While the tool can *run* on more modern interpreters (up to 3.13), it does not yet support decompiling bytecode produced by Python 3.9 or higher [NEWS.md:27-28]().

### Decompilation Support Matrix

| Python Version | Support Level | Technical Context |
| :--- | :--- | :--- |
| **1.0 - 2.3** | Legacy | Inherited from original `decompyle` and `uncompyle` projects [README.rst:50-54](). |
| **2.4 - 2.7** | Excellent | Stable grammar; includes support for PyPy and Dropbox's Python 2.5 [README.rst:20-21](). |
| **3.0 - 3.2** | Good | Handled as "Early Python 3"; 3.0 often resembles 2.6 [README.rst:94-95](). |
| **3.3 - 3.5** | Excellent | Standardized modern Python 3 grammar [README.rst:92-93](). |
| **3.6 - 3.7** | Very Good | Challenges include the transition to wordcode and `CALL_METHOD` optimizations [NEWS.md:103-107](). |
| **3.8** | Fair/Good | Complex due to removal of `SETUP_LOOP` and `SETUP_EXCEPT` opcodes [NEWS.md:74-75](). |
| **3.9+** | Running Only | Supported as a runtime host, but bytecode decompilation is not supported [NEWS.md:61-62](). |

**Sources:** [README.rst:18-21](), [README.rst:92-98](), [NEWS.md:27-28](), [NEWS.md:61-62]()

## Branch-Based Runtime Architecture

Because of the extreme divergence in Python syntax and packaging (e.g., the shift from `easy_install` to `poetry` and the introduction of type annotations), `uncompyle6` maintains multiple active git branches to support running the decompiler on older interpreters [README.rst:85-87]().

### Branch Mapping

*   **`master`**: Supports Python 3.11 and up. Uses `poetry` and modern idioms like type annotations [README.rst:88-89]().
*   **`python-3.6-to-3.10`**: Supports Python 3.6 through 3.10. Uses f-strings and modern type hints [README.rst:90-91]().
*   **`python-3.3-to-3.5`**: Generic Python 3 support [README.rst:92-93]().
*   **`python-3.0-to-3.2`**: Early Python 3 support [README.rst:94-95]().
*   **`python-2.4-to-2.7`**: Generic Python 2 support [README.rst:96-97]().

### Cross-Branch Data Flow
The following diagram illustrates how version-specific environments are initialized using `admin-tools` scripts.

```mermaid
graph TD
    subgraph "Branch Selection"
        B_MASTER["Branch: master (3.11+)"]
        B_36["Branch: python-3.6-to-3.10"]
        B_33["Branch: python-3.3-to-3.5"]
        B_24["Branch: python-2.4-to-2.7"]
    end

    subgraph "Initialization Scripts"
        S_MASTER["setup-master.sh"]
        S_36["setup-python-3.6.sh"]
        S_33["setup-python-3.3.sh"]
        S_24["setup-python-2.4.sh"]
    end

    S_MASTER --> B_MASTER
    S_36 --> B_36
    S_33 --> B_33
    S_24 --> B_24

    subgraph "Core Dependencies"
        XDIS["xdis (Cross-version disassembler)"]
        SPARK["spark-parser (Earley parser)"]
    end

    B_MASTER -.->|requires| XDIS
    B_MASTER -.->|requires| SPARK
```
**Sources:** [README.rst:85-98](), [admin-tools/setup-master.sh:1-21](), [admin-tools/setup-python-3.3.sh:1-23](), [admin-tools/setup-python-2.4.sh:1-24]()

## Version-Specific Component Dispatch

The system manages version differences by dispatching to specific `Scanner`, `Parser`, and `Walker` classes based on the bytecode's magic number, which is identified by the `xdis` library [pyproject.toml:15]().

### Component Hierarchy

```mermaid
classDiagram
    class PythonParser {
        <<Base>>
        +setup_rules()
        +add_rule()
    }
    class Python2Parser {
        <<Base>>
    }
    class Python3Parser {
        <<Base>>
    }
    
    PythonParser <|-- Python2Parser
    PythonParser <|-- Python3Parser
    
    Python2Parser <|-- Python27Parser : "parse27.py"
    Python2Parser <|-- Python24Parser : "parse24.py"
    
    Python3Parser <|-- Python38Parser : "parse38.py"
    Python3Parser <|-- Python37Parser : "parse37.py"
    Python3Parser <|-- Python33Parser : "parse33.py"

    class Scanner {
        <<Base>>
        +ingest()
        +tokenize()
    }
    Scanner <|-- Scanner27
    Scanner <|-- Scanner38
```

### Installation Logic
The `setup.py` file enforces version-specific installation to prevent users from installing incompatible code for their current interpreter [setup.py:11-25]().

```python
# [setup.py:11-25]
if major != 3 or not minor >= 11:
    # Error handling for older versions
if major == 3 and 6 <= minor <= 10:
    sys.stderr.write("Please install using uncompyle6_36-x.y.z.tar.gz...")
elif major == 2:
    sys.stderr.write("Please install using uncompyle6_24-x.y.z.tar.gz...")
```

**Sources:** [setup.py:11-25](), [pyproject.toml:12-16](), [NEWS.md:20-25]()

## Testing and Verification

To ensure support across this vast version range, `uncompyle6` uses a multi-tier testing strategy.

1.  **Standard Library Round-tripping**: The system decompiles the entire Python standard library for a given version and checks for syntax validity using `ast.parse` or by running the resulting code [README.rst:66-72]().
2.  **CI Matrices**:
    *   **Travis CI**: Tests on 3.6, 3.7, and 3.8 [.travis.yml:7-13]().
    *   **CircleCI**: Specifically tests against Python 3.13 and runs standard library tests for 3.6 [.circleci/config.yml:19, 68-69]().
    *   **GitHub Actions**: Runs automated suites on Ubuntu, Windows, and macOS.
3.  **Manual Narrowing**: For reported bugs, developers use a "minimal example" approach (usually under 30 lines) to isolate version-specific grammar failures [.github/ISSUE_TEMPLATE/bug-report.md:10-13]().

**Sources:** [README.rst:66-72](), [.travis.yml:7-13](), [.circleci/config.yml:19-69](), [.github/ISSUE_TEMPLATE/bug-report.md:10-13]()

---

# Page: Core Decompilation Pipeline

# Core Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [test/Makefile](test/Makefile)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



This document explains the main processing pipeline of `uncompyle6` - how it transforms Python bytecode (`.pyc`/`.pyo` files) back into equivalent Python source code. For information about specialized decompilation features, see [Special Decompilation Features](#3).

## Overview

The `uncompyle6` decompilation pipeline consists of four main stages that work in sequence to convert Python bytecode to human-readable source code:

1.  **Bytecode Scanner** - Tokenizes Python bytecode instructions.
2.  **Parser** - Creates an Abstract Syntax Tree (AST) from tokens using version-specific grammar rules.
3.  **Tree Transformer** - Optimizes and simplifies the AST to reconstruct high-level constructs.
4.  **Source Walker** - Traverses the AST to generate Python source code via a template engine.

### System Architecture Flow

The following diagram bridges the natural language stages to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "Input Space"
        CO["code object (co)"]
    end

    subgraph "Code Entity Space"
        SCANNER["Scanner (scanners/scanner*.py)"]
        PARSER["PythonParser (parser.py)"]
        TRANS["TreeTransform (semantics/transform.py)"]
        WALKER["SourceWalker (semantics/pysource.py)"]
    end

    subgraph "Data Structures"
        TOKENS["Token Stream (scanners/tok.py)"]
        AST["SyntaxTree (parsers/treenode.py)"]
    end

    CO -->|"ingest()"| SCANNER
    SCANNER --> TOKENS
    TOKENS -->|"parse()"| PARSER
    PARSER --> AST
    AST -->|"transform()"| TRANS
    TRANS -->|"template_engine()"| WALKER
    WALKER --> SOURCE["Python Source"]

    style SCANNER stroke-dasharray: 5 5
    style PARSER stroke-dasharray: 5 5
```
Sources: [uncompyle6/semantics/pysource.py:19-27](), [uncompyle6/parser.py:19-27](), [uncompyle6/main.py:75-93]()

## Bytecode Scanner

The scanner reads Python bytecode and transforms it into a sequence of `Token` objects. These tokens represent the bytecode instructions in a structured format. Each token includes the instruction type (e.g., `LOAD_CONST`), its offset, and parameters like constant values or jump targets [uncompyle6/scanners/tok.py:21-22]().

The scanner is version-specific; `get_scanner()` returns the appropriate subclass (e.g., `Scanner38`) based on the bytecode version [uncompyle6/semantics/pysource.py:142-142]().

For details, see [Bytecode Scanner System](#2.1).

Sources: [uncompyle6/scanner.py](), [uncompyle6/semantics/pysource.py:230-234]()

## Parser

The parser converts the token stream into a `SyntaxTree` (AST) using a grammar specific to the Python version. It uses the SPARK parsing framework (Earley algorithm) to map low-level instructions to high-level syntax elements like loops and conditionals [uncompyle6/parsers/parse3.py:19-27]().

The parser dynamically customizes grammar rules based on the specific instructions found in the stream, such as adding rules for `MAKE_FUNCTION` with specific argument counts [uncompyle6/parser.py:122-135]().

### Parser Class Hierarchy

```mermaid
classDiagram
    class GenericASTBuilder {
        <<spark_parser>>
    }
    class PythonParser {
        +nt_list
        +add_unique_rule()
    }
    class Python2Parser {
        +p_print2()
        +p_grammar()
    }
    class Python3Parser {
        +p_comprehension3()
        +p_grammar()
    }
    GenericASTBuilder <|-- PythonParser
    PythonParser <|-- Python2Parser
    PythonParser <|-- Python3Parser
    Python2Parser <|-- Python27Parser
    Python3Parser <|-- Python38Parser
```
Sources: [uncompyle6/parser.py:47-49](), [uncompyle6/parsers/parse2.py:37-41](), [uncompyle6/parsers/parse3.py:50-54]()

For details, see [Parser and Grammar Rules](#2.2).

## Tree Transformer

After parsing, the `SyntaxTree` is transformed to simplify complex constructs and reconstruct features like `assert` statements or `elif` blocks that are not directly represented in bytecode patterns [uncompyle6/semantics/pysource.py:289-291]().

The `TreeTransform` class performs pattern-matching on the AST to normalize structures before they reach the source generation phase.

For details, see [Tree Transformation](#2.3).

Sources: [uncompyle6/semantics/pysource.py:144-144]()

## Source Code Generation

The `SourceWalker` (and its variant `FragmentsWalker`) traverses the optimized `SyntaxTree` and produces Python source code using a template-driven engine [uncompyle6/semantics/pysource.py:19-27]().

It relies on two primary mapping tables:
- **`TABLE_DIRECT`**: Maps a non-terminal or instruction directly to a format string [uncompyle6/semantics/consts.py:194-197]().
- **`TABLE_R`**: Maps complex nodes using recursive rules [uncompyle6/semantics/consts.py:180-183]().

### Template Engine Directives
The `template_engine()` method interprets format specifiers such as:
- `%c`: Recursively evaluate a child node [uncompyle6/semantics/pysource.py:82-87]().
- `%p`: Evaluate with a specific operator precedence [uncompyle6/semantics/pysource.py:88-92]().
- `%|`, `%+`, `%-`: Manage indentation levels [uncompyle6/semantics/pysource.py:111-115]().

```python
# Example from TABLE_R
TABLE_R = {
    "STORE_ATTR": ("%c.%[1]{pattr}", 0),
    "DELETE_ATTR": ("%|del %c.%[-1]{pattr}\n", 0),
}
```
Sources: [uncompyle6/semantics/consts.py:180-183](), [uncompyle6/semantics/pysource.py:720-725]()

For details, see [Source Code Generation](#2.4).

## Data Flow Summary

The high-level execution starts in `uncompyle6/main.py` via the `decompile()` function, which orchestrates the components based on the `bytecode_version` [uncompyle6/main.py:75-103]().

| Stage | Code Entry Point | Output |
| :--- | :--- | :--- |
| **Scanning** | `Scanner.ingest()` | `list[Token]` |
| **Parsing** | `PythonParser.parse()` | `SyntaxTree` |
| **Transform** | `TreeTransform.transform()` | `SyntaxTree` (Optimized) |
| **Generation** | `SourceWalker.traverse()` | `str` (Python Source) |

Sources: [uncompyle6/main.py:167-181](), [uncompyle6/semantics/pysource.py:209-333]()

---

# Page: Bytecode Scanner System

# Bytecode Scanner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest/test_build_const_key_map.py](pytest/test_build_const_key_map.py)
- [pytest/test_token.py](pytest/test_token.py)
- [pytest/testdata/if-2.7.right](pytest/testdata/if-2.7.right)
- [pytest/testdata/ifelse-2.7.right](pytest/testdata/ifelse-2.7.right)
- [test/bytecode_1.4/02_continue.pyc](test/bytecode_1.4/02_continue.pyc)
- [test/bytecode_1.4/test_del.pyc](test/bytecode_1.4/test_del.pyc)
- [test/bytecode_1.5/00_unpack_list.pyc](test/bytecode_1.5/00_unpack_list.pyc)
- [test/simple_source/bug14/00_unpack_list.py](test/simple_source/bug14/00_unpack_list.py)
- [uncompyle6/code_fns.py](uncompyle6/code_fns.py)
- [uncompyle6/parsers/parse15.py](uncompyle6/parsers/parse15.py)
- [uncompyle6/scanner.py](uncompyle6/scanner.py)
- [uncompyle6/scanners/pypy27.py](uncompyle6/scanners/pypy27.py)
- [uncompyle6/scanners/pypy32.py](uncompyle6/scanners/pypy32.py)
- [uncompyle6/scanners/pypy33.py](uncompyle6/scanners/pypy33.py)
- [uncompyle6/scanners/pypy35.py](uncompyle6/scanners/pypy35.py)
- [uncompyle6/scanners/pypy36.py](uncompyle6/scanners/pypy36.py)
- [uncompyle6/scanners/pypy37.py](uncompyle6/scanners/pypy37.py)
- [uncompyle6/scanners/pypy38.py](uncompyle6/scanners/pypy38.py)
- [uncompyle6/scanners/scanner10.py](uncompyle6/scanners/scanner10.py)
- [uncompyle6/scanners/scanner11.py](uncompyle6/scanners/scanner11.py)
- [uncompyle6/scanners/scanner12.py](uncompyle6/scanners/scanner12.py)
- [uncompyle6/scanners/scanner15.py](uncompyle6/scanners/scanner15.py)
- [uncompyle6/scanners/scanner2.py](uncompyle6/scanners/scanner2.py)
- [uncompyle6/scanners/scanner21.py](uncompyle6/scanners/scanner21.py)
- [uncompyle6/scanners/scanner22.py](uncompyle6/scanners/scanner22.py)
- [uncompyle6/scanners/scanner23.py](uncompyle6/scanners/scanner23.py)
- [uncompyle6/scanners/scanner24.py](uncompyle6/scanners/scanner24.py)
- [uncompyle6/scanners/scanner25.py](uncompyle6/scanners/scanner25.py)
- [uncompyle6/scanners/scanner26.py](uncompyle6/scanners/scanner26.py)
- [uncompyle6/scanners/scanner27.py](uncompyle6/scanners/scanner27.py)
- [uncompyle6/scanners/scanner3.py](uncompyle6/scanners/scanner3.py)
- [uncompyle6/scanners/scanner30.py](uncompyle6/scanners/scanner30.py)
- [uncompyle6/scanners/scanner31.py](uncompyle6/scanners/scanner31.py)
- [uncompyle6/scanners/scanner32.py](uncompyle6/scanners/scanner32.py)
- [uncompyle6/scanners/scanner33.py](uncompyle6/scanners/scanner33.py)
- [uncompyle6/scanners/scanner34.py](uncompyle6/scanners/scanner34.py)
- [uncompyle6/scanners/scanner35.py](uncompyle6/scanners/scanner35.py)
- [uncompyle6/scanners/scanner36.py](uncompyle6/scanners/scanner36.py)
- [uncompyle6/scanners/scanner37.py](uncompyle6/scanners/scanner37.py)
- [uncompyle6/scanners/scanner37base.py](uncompyle6/scanners/scanner37base.py)
- [uncompyle6/scanners/scanner38.py](uncompyle6/scanners/scanner38.py)
- [uncompyle6/scanners/scanner39.py](uncompyle6/scanners/scanner39.py)
- [uncompyle6/scanners/tok.py](uncompyle6/scanners/tok.py)
- [uncompyle6/semantics/parser_error.py](uncompyle6/semantics/parser_error.py)

</details>



The Bytecode Scanner System is the first major component in the `uncompyle6` decompilation pipeline. It transforms Python bytecode from `.pyc`/`.pyo` files into tokens that can be parsed by the decompiler. This document covers the architecture, process, and features of the scanner system.

For information about the complete decompilation pipeline, see [Core Decompilation Pipeline](#2).

## Architecture Overview

The scanner system uses a class hierarchy to support multiple Python versions (1.0 through 3.8). Each version has specific bytecode characteristics that require specialized handling.

### Scanner Hierarchy
```mermaid
classDiagram
    class Scanner {
        <<Abstract>>
        +opc
        +build_instructions(co)
        +build_lines_data(code_obj)
        +build_prev_op()
        +find_jump_targets(debug)
        +ingest(co, classname, code_objects, show_asm)* 
    }
    
    class Scanner2 {
        +statement_opcodes
        +designator_ops
        +varargs_ops
        +ingest(co, classname, code_objects, show_asm)
    }
    
    class Scanner3 {
        +statement_opcodes
        +designator_ops
        +varargs_ops
        +ingest(co, classname, code_objects, show_asm)
    }
    
    class Scanner37Base {
        +insts
        +setup_ops
        +ingest(co, classname, code_objects, show_asm)
    }
    
    Scanner <|-- Scanner2
    Scanner <|-- Scanner3
    Scanner <|-- Scanner37Base
    
    Scanner2 <|-- Scanner26
    Scanner2 <|-- Scanner27
    
    Scanner3 <|-- Scanner34
    Scanner3 <|-- Scanner35
    Scanner3 <|-- Scanner36
    
    Scanner37Base <|-- Scanner37
    Scanner37 <|-- Scanner38
```

The system is designed to be version-aware, initializing the `self.opc` opcode module based on the provided version tuple [uncompyle6/scanner.py:115-133]().

**Sources:** [uncompyle6/scanner.py:114-136](), [uncompyle6/scanners/scanner2.py:47-56](), [uncompyle6/scanners/scanner3.py:58-207](), [uncompyle6/scanners/scanner37base.py:50-192]()

## The Scanning Process

The bytecode scanning process follows these main steps to bridge raw bytes to semantic tokens:

```mermaid
flowchart TD
    CodeObject["CodeObject (co_code)"] --> BuildInstructions["1. build_instructions()"]
    BuildInstructions --> FindJumpTargets["2. find_jump_targets()"]
    FindJumpTargets --> DetectControlFlow["3. detect_control_flow()"]
    DetectControlFlow --> IngestLoop["4. ingest() loop"]
    
    subgraph "Ingest Logic (uncompyle6/scanners/scanner3.py)"
        IngestLoop --> ClassifyConst["Classify LOAD_CONST (LOAD_LAMBDA, etc)"]
        ClassifyConst --> AddComeFrom["Add COME_FROM tokens"]
        AddComeFrom --> MassageOp["Massage Opcode Names (BUILD_LIST_n)"]
        MassageOp --> CreateToken["Create Token() instance"]
    end
    
    CreateToken --> TokenList["List[Token]"]
```

### 1. Building Instructions
The scanner first converts the raw bytecode into a list of structured instruction objects using the `build_instructions` method, which leverages the `xdis` library [uncompyle6/scanner.py:217-224]().

### 2. Finding Jump Targets
The scanner identifies all locations in the bytecode that are jump targets, which is crucial for reconstructing control flow. This method returns a dictionary mapping target offsets to the source offsets of jumps targeting them [uncompyle6/scanners/scanner3.py:815-890]().

### 3. COME_FROM Pseudo-instructions
Synthetic `COME_FROM` instructions are added to mark locations where jumps target. This assists the Earley parser in identifying block boundaries [uncompyle6/scanners/scanner3.py:564-597](). In Python 3.7+, these are often added at the start of `ingest` logic by iterating through the identified jump targets [uncompyle6/scanners/scanner37base.py:255-283]().

### 4. Opcode Massaging
To simplify the grammar, the scanner "massages" opcode names. For example, `BUILD_LIST` is transformed into `BUILD_LIST_n` where `n` is the number of elements [uncompyle6/scanners/scanner3.py:704-710](). Similarly, `MAKE_FUNCTION` tokens are modified to include flags like `MAKE_FUNCTION_n` [uncompyle6/scanners/scanner37base.py:421-427]().

**Sources:** [uncompyle6/scanner.py:217-231](), [uncompyle6/scanners/scanner3.py:493-805](), [uncompyle6/scanners/scanner37base.py:194-470]()

## The Token Class

Tokens are the output of the scanner, representing bytecode instructions with additional metadata.

```mermaid
classDiagram
    class Token {
        +kind: str (Opcode Name)
        +attr: int (Argument Value)
        +pattr: str (Printable Attribute)
        +offset: Union[int, str]
        +linestart: int
        +op: int
        +opc: module
        +optype: str
        +format()
    }
```

The `Token` class handles offset management, including `EXTENDED_ARG` offsets represented as strings like `"offset_extendedoffset"` [uncompyle6/scanners/tok.py:77-80](). It also provides a `format()` method used for the `--show-asm` output [uncompyle6/scanners/tok.py:138-213]().

**Sources:** [uncompyle6/scanners/tok.py:47-213]()

## Key Features & Transformations

### Collection Optimization
The scanner can optimize sequences of `LOAD_CONST` followed by a collection builder (like `BUILD_LIST`) into a pseudo-instruction sequence. This is handled by `bound_collection_from_tokens` [uncompyle6/scanner.py:137-215]().

### Assertion Detection
In Python 2.6 and 2.7, the scanner explicitly scans for `AssertionError` patterns to distinguish between a manual `raise AssertionError` and an `assert` statement [uncompyle6/scanners/scanner26.py:104-118]().

### Loop Detection (Python 3.8+)
In `Scanner38`, the system uses a hacky but effective way to detect loop ranges by tracking `JUMP_BACK` targets and transforming forward jumps into `BREAK_LOOP` tokens when they exit the current loop scope [uncompyle6/scanners/scanner38.py:71-134]().

## Version-Specific Scanner Subclasses

| Class | Version | Notable Implementation Detail |
| :--- | :--- | :--- |
| `Scanner27` | 2.7 | Adds `SETUP_WITH` and `STORE_SLICE` to statement opcodes [uncompyle6/scanners/scanner27.py:28-44](). |
| `Scanner34` | 3.4 | Inherits from `Scanner3` with version (3, 4) [uncompyle6/scanners/scanner34.py:34-38](). |
| `Scanner36` | 3.6 | Massages `CALL_FUNCTION_EX_KW`, `BUILD_STRING`, and `FORMAT_VALUE` [uncompyle6/scanners/scanner36.py:47-67](). |
| `Scanner37` | 3.7 | Implements optimized collection bounding for `BUILD_CONST_KEY_MAP` [uncompyle6/scanners/scanner37.py:151-164](). |
| `Scanner38` | 3.8 | Implements `BREAK_LOOP` detection logic based on `JUMP_BACK` targets [uncompyle6/scanners/scanner38.py:113-134](). |

**Sources:** [uncompyle6/scanners/scanner27.py:23-105](), [uncompyle6/scanners/scanner36.py:20-68](), [uncompyle6/scanners/scanner37.py:37-185](), [uncompyle6/scanners/scanner38.py:38-144]()

---

# Page: Parser and Grammar Rules

# Parser and Grammar Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_2.6/06_list_ifnot_and.pyc](test/bytecode_2.6/06_list_ifnot_and.pyc)
- [test/bytecode_3.4/05_while1_if_continue.pyc](test/bytecode_3.4/05_while1_if_continue.pyc)
- [test/bytecode_3.5/03_while-if-break.pyc](test/bytecode_3.5/03_while-if-break.pyc)
- [test/bytecode_3.6/01_extended_arg.pyc](test/bytecode_3.6/01_extended_arg.pyc)
- [test/bytecode_3.6/03_while-if-break.pyc](test/bytecode_3.6/03_while-if-break.pyc)
- [test/bytecode_3.7/01_extended_arg.pyc](test/bytecode_3.7/01_extended_arg.pyc)
- [test/bytecode_3.7/02_while1_if_while1.pyc](test/bytecode_3.7/02_while1_if_while1.pyc)
- [test/bytecode_3.7_run/10_extendedargifelse.pyc](test/bytecode_3.7_run/10_extendedargifelse.pyc)
- [test/bytecode_3.8_run/02_fstring_debug.pyc](test/bytecode_3.8_run/02_fstring_debug.pyc)
- [test/simple_source/bug14/01_print.py](test/simple_source/bug14/01_print.py)
- [test/simple_source/bug14/02_continue.py](test/simple_source/bug14/02_continue.py)
- [test/simple_source/bug14/test_builtin.py](test/simple_source/bug14/test_builtin.py)
- [test/simple_source/bug26/.gitignore](test/simple_source/bug26/.gitignore)
- [test/simple_source/bug34/05_while1_if_continue.py](test/simple_source/bug34/05_while1_if_continue.py)
- [test/simple_source/bug35/03_while-if-break.py](test/simple_source/bug35/03_while-if-break.py)
- [test/simple_source/bug36/01_extended_arg.py](test/simple_source/bug36/01_extended_arg.py)
- [test/simple_source/bug37/10_extendedargifelse.py](test/simple_source/bug37/10_extendedargifelse.py)
- [test/simple_source/bug38/02_fstring_debug.py](test/simple_source/bug38/02_fstring_debug.py)
- [test/simple_source/comprehension/06_list_ifnot_and.py](test/simple_source/comprehension/06_list_ifnot_and.py)
- [test/simple_source/looping/10_for_if_loopback.py](test/simple_source/looping/10_for_if_loopback.py)
- [test/stdlib/2.4-exclude.sh](test/stdlib/2.4-exclude.sh)
- [test/stdlib/compile-file-1x.py](test/stdlib/compile-file-1x.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse14.py](uncompyle6/parsers/parse14.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse21.py](uncompyle6/parsers/parse21.py)
- [uncompyle6/parsers/parse22.py](uncompyle6/parsers/parse22.py)
- [uncompyle6/parsers/parse23.py](uncompyle6/parsers/parse23.py)
- [uncompyle6/parsers/parse24.py](uncompyle6/parsers/parse24.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse31.py](uncompyle6/parsers/parse31.py)
- [uncompyle6/parsers/parse32.py](uncompyle6/parsers/parse32.py)
- [uncompyle6/parsers/parse33.py](uncompyle6/parsers/parse33.py)
- [uncompyle6/parsers/parse34.py](uncompyle6/parsers/parse34.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/parse37.py](uncompyle6/parsers/parse37.py)
- [uncompyle6/parsers/parse37base.py](uncompyle6/parsers/parse37base.py)
- [uncompyle6/parsers/parse38.py](uncompyle6/parsers/parse38.py)
- [uncompyle6/parsers/reducecheck/__init__.py](uncompyle6/parsers/reducecheck/__init__.py)
- [uncompyle6/parsers/reducecheck/and_check.py](uncompyle6/parsers/reducecheck/and_check.py)
- [uncompyle6/parsers/reducecheck/and_not_check.py](uncompyle6/parsers/reducecheck/and_not_check.py)
- [uncompyle6/parsers/reducecheck/except_handler.py](uncompyle6/parsers/reducecheck/except_handler.py)
- [uncompyle6/parsers/reducecheck/for_block_check.py](uncompyle6/parsers/reducecheck/for_block_check.py)
- [uncompyle6/parsers/reducecheck/ifelsestmt.py](uncompyle6/parsers/reducecheck/ifelsestmt.py)
- [uncompyle6/parsers/reducecheck/ifelsestmt2.py](uncompyle6/parsers/reducecheck/ifelsestmt2.py)
- [uncompyle6/parsers/reducecheck/iflaststmt.py](uncompyle6/parsers/reducecheck/iflaststmt.py)
- [uncompyle6/parsers/reducecheck/ifstmt.py](uncompyle6/parsers/reducecheck/ifstmt.py)
- [uncompyle6/parsers/reducecheck/ifstmts_jump.py](uncompyle6/parsers/reducecheck/ifstmts_jump.py)
- [uncompyle6/parsers/reducecheck/joined_str_check.py](uncompyle6/parsers/reducecheck/joined_str_check.py)
- [uncompyle6/parsers/reducecheck/or_check.py](uncompyle6/parsers/reducecheck/or_check.py)
- [uncompyle6/parsers/reducecheck/tryelsestmt.py](uncompyle6/parsers/reducecheck/tryelsestmt.py)
- [uncompyle6/parsers/reducecheck/while1elsestmt.py](uncompyle6/parsers/reducecheck/while1elsestmt.py)
- [uncompyle6/parsers/reducecheck/while1stmt.py](uncompyle6/parsers/reducecheck/while1stmt.py)
- [uncompyle6/parsers/reducecheck/whilestmt.py](uncompyle6/parsers/reducecheck/whilestmt.py)
- [uncompyle6/parsers/reducecheck/whilestmt38.py](uncompyle6/parsers/reducecheck/whilestmt38.py)
- [uncompyle6/parsers/treenode.py](uncompyle6/parsers/treenode.py)
- [uncompyle6/scanners/scanner13.py](uncompyle6/scanners/scanner13.py)
- [uncompyle6/scanners/scanner14.py](uncompyle6/scanners/scanner14.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/customize26_27.py](uncompyle6/semantics/customize26_27.py)
- [uncompyle6/semantics/customize3.py](uncompyle6/semantics/customize3.py)
- [uncompyle6/semantics/customize35.py](uncompyle6/semantics/customize35.py)
- [uncompyle6/semantics/customize36.py](uncompyle6/semantics/customize36.py)
- [uncompyle6/semantics/customize37.py](uncompyle6/semantics/customize37.py)
- [uncompyle6/semantics/customize38.py](uncompyle6/semantics/customize38.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/make_function1.py](uncompyle6/semantics/make_function1.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)

</details>



This page details the parser and grammar rule system within uncompyle6, a crucial component that transforms tokenized Python bytecode into an Abstract Syntax Tree (AST) representation. The parser system is built on the Spark Earley-algorithm parser framework and contains specialized parsers for different Python versions.

For information about bytecode scanning that happens before parsing, see [Bytecode Scanner System](2.1). For details about how the AST is transformed after parsing, see [Tree Transformation](2.3).

## Parser Architecture

The uncompyle6 parser module implements a family of parsers that handle different Python language versions. Each parser is responsible for taking bytecode tokens and constructing an AST according to Python grammar rules. The hierarchy starts from `GenericASTBuilder` (from the `spark_parser` library) and specializes down to version-specific logic.

```mermaid
classDiagram
    class GenericASTBuilder {
        <<spark_parser>>
        parse(tokens)
        nonterminal(nt, args)
        error(tok, index)
    }
    
    class PythonParser {
        add_unique_rule(rule, opname, arg_count, customize)
        add_unique_rules(rules, customize)
        customize_grammar_rules(tokens, customize)
        p_start()
        p_stmt()
        p_expr()
        p_function_def()
    }
    
    class Python2Parser {
        p_print2()
        p_print_to()
        p_grammar()
        p_generator_exp2()
        p_expr2()
    }
    
    class Python3Parser {
        p_comprehension3()
        p_dict_comp3()
        p_grammar()
    }
    
    class Python37BaseParser {
        added_rules
        new_rules
        add_make_function_rule(rule, opname, attr, customize)
        custom_build_class_rule(opname, i, token, tokens, customize)
    }
    
    GenericASTBuilder <|-- PythonParser
    PythonParser <|-- Python2Parser
    PythonParser <|-- Python3Parser
    PythonParser <|-- Python37BaseParser
    
    Python2Parser <|-- Python26Parser
    Python2Parser <|-- Python27Parser
    
    Python3Parser <|-- Python30Parser
    Python3Parser <|-- Python31Parser
    Python31Parser <|-- Python32Parser
    
    Python37BaseParser <|-- Python37Parser
    Python37Parser <|-- Python38Parser
```
Sources: [uncompyle6/parser.py:47-59](), [uncompyle6/parsers/parse2.py:37-41](), [uncompyle6/parsers/parse3.py:50-55](), [uncompyle6/parsers/parse37base.py:24-31]()

## Grammar Rule System

Grammar rules in uncompyle6 are defined using a BNF-like syntax, often within docstrings of parser methods (prefixed with `p_`). These rules describe how bytecode tokens (terminal symbols) and nonterminals combine to form higher-level constructs. Terminal symbols represent CPython bytecode instructions like `LOAD_CONST` or `SETUP_LOOP` [uncompyle6/parsers/parse3.py:21-24]().

```mermaid
flowchart TD
    subgraph "Grammar Rule Definition"
        RD["def p_expr(self, args):
        '''
        expr ::= LOAD_CONST
        expr ::= LOAD_NAME
        expr ::= bin_op
        bin_op ::= expr expr binary_operator
        binary_operator ::= BINARY_ADD
        ...
        '''"]
    end
    
    subgraph "Rule Storage and Application"
        RS["Parser Rule Table (self.rules)"]
        RA["GenericASTBuilder.parse()"]
    end
    
    subgraph "Parsing Process"
        T["Bytecode Tokens (Terminal Symbols)"]
        P["PythonParser Instance"]
        A["SyntaxTree (AST)"]
    end
    
    RD -->|"Initialization"| RS
    T -->|"Input"| P
    P -->|"Uses"| RS
    P -->|"Output"| A
    RS -->|"Rules"| RA
    RA -->|"Apply Earley algorithm"| P
```
Sources: [uncompyle6/parser.py:163-165](), [uncompyle6/parsers/parse3.py:19-27](), [uncompyle6/parsers/parse3.py:56-102]()

## Customizable Grammar Rules

A key feature of the uncompyle6 parser is its ability to dynamically customize grammar rules based on the specific bytecode instructions encountered in the token stream. This is necessary because some instructions (like `CALL_FUNCTION` or `BUILD_LIST`) have variable argument counts encoded in their opargs.

The method `add_unique_rule` is used to inject these dynamic rules into the parser at runtime [uncompyle6/parser.py:122-135]().

### Example of Grammar Rule Customization

The parser inspects the token stream and adds specific rules for instructions that access a variable number of stack items. For instance, a `CALL_FUNCTION` with 2 positional arguments results in a rule like `call ::= expr expr expr CALL_FUNCTION` (where the first `expr` is the function object).

```mermaid
flowchart LR
    subgraph "Initialization"
        Base["Base Grammar Rules"]
    end
    
    subgraph "Customization"
        Tokens["Bytecode Tokens"]
        Custom["customize_grammar_rules()"]
        AddRule["add_unique_rule()"]
    end
    
    subgraph "Final Grammar"
        Rules["Complete Grammar Rules"]
    end
    
    Base -->|"Start with"| Custom
    Tokens -->|"Analyze stream"| Custom
    Custom -->|"Call"| AddRule
    AddRule -->|"Enhance"| Rules
    Rules -->|"Used for parsing"| Parse["GenericASTBuilder.parse()"]
```
Sources: [uncompyle6/parser.py:122-135](), [uncompyle6/parsers/parse3.py:654-775](), [uncompyle6/parsers/parse2.py:238-532]()

## Terminal vs. Nonterminal Symbols

In uncompyle6's grammar:

1.  **Terminal symbols** are Python bytecode instructions (e.g., `LOAD_CONST`, `STORE_NAME`, `JUMP_ABSOLUTE`).
2.  **Nonterminal symbols** are higher-level language constructs (e.g., `expr`, `stmt`, `if_stmt`).

The grammar defines the transformation from a flat sequence of instructions into a nested structure. For example, in Python 3, a `dict_comp` is defined as a sequence of `LOAD_DICTCOMP`, `MAKE_FUNCTION`, and `CALL_FUNCTION` instructions [uncompyle6/parsers/parse27.py:36-37]().

Sources: [uncompyle6/parsers/parse3.py:18-24](), [uncompyle6/parsers/parse27.py:35-58]()

## Reduce Check Validation System

To resolve ambiguities in the Earley parsing process, uncompyle6 employs a `reducecheck` system. When the parser is about to "reduce" a sequence of symbols into a nonterminal, it can invoke a validation function to ensure the reduction makes semantic sense for the specific Python version.

Key validation functions include:
*   `ifelsestmt`: Validates if/else structures [uncompyle6/parsers/reducecheck/ifelsestmt.py]().
*   `except_handler`: Validates exception handling blocks [uncompyle6/parsers/reducecheck/except_handler.py]().
*   `and_invalid`: Checks for invalid boolean logic reductions [uncompyle6/parsers/parse3.py:35]().

Sources: [uncompyle6/parsers/parse3.py:34-45](), [uncompyle6/parsers/parse2.py:33]()

## Version-specific Parser Specialization

Each Python version inherits from a base parser and overrides or adds rules to reflect changes in the language's bytecode generation.

| Python Version | Parser Class | Key Features / Differences |
| :--- | :--- | :--- |
| **2.6** | `Python26Parser` | Adds rules for `with` statement and `except ... as ...` [uncompyle6/parsers/parse26.py:116-156]() |
| **2.7** | `Python27Parser` | Introduces set/dict comprehensions and `POP_JUMP_IF_FALSE` [uncompyle6/parsers/parse27.py:25-58]() |
| **3.0** | `Python30Parser` | Handles removal of `PRINT_ITEM` and uses `POP_TOP` extensively [uncompyle6/parsers/parse30.py:32-35]() |
| **3.6** | `Python36Parser` | Implements `async for` and `come_from_loops` for optimized jumps [uncompyle6/parsers/parse36.py:53-90]() |
| **3.7** | `Python37Parser` | Adjusts `attribute` and `binary_operator` rules [uncompyle6/parsers/parse37.py:164-194]() |

Sources: [uncompyle6/parsers/parse26.py:19](), [uncompyle6/parsers/parse27.py:20](), [uncompyle6/parsers/parse30.py:11](), [uncompyle6/parsers/parse36.py:27](), [uncompyle6/parsers/parse37.py:27]()

## Nonterminal Handling and AST Simplification

The `PythonParser` class provides mechanisms to simplify the resulting AST:

*   **`self.collect`**: A set of nonterminals (like `stmts`, `kwargs`, `importlist`) that should be flattened into a list rather than nested deep [uncompyle6/parser.py:56-82]().
*   **`self.singleton`**: Nonterminals that should be elided if they only contain a single child (e.g., `store`, `inplace_op`) [uncompyle6/parser.py:109-111]().
*   **`self.optional_nt`**: Marks nonterminals that represent optional components in the grammar [uncompyle6/parser.py:94-103]().

Sources: [uncompyle6/parser.py:52-111]()

## Semantic Action Customization

Once the AST is parsed, the `SourceWalker` (and its subclass `FragmentsWalker`) uses semantic tables to generate code. These tables map nonterminal names to format strings.

| Table | Purpose |
| :--- | :--- |
| `TABLE_DIRECT` | Maps a nonterminal directly to a format string (e.g., `BINARY_ADD` -> `+`) [uncompyle6/semantics/consts.py:194-195]() |
| `TABLE_R` | Used for right-recursive or attribute-based lookups (e.g., `STORE_ATTR`) [uncompyle6/semantics/consts.py:180-183]() |

The `customize_for_version3` function (and its version-specific variants) dynamically updates these tables to handle syntax changes like annotations or `yield from` [uncompyle6/semantics/customize3.py:32-55]().

Sources: [uncompyle6/semantics/pysource.py:45-55](), [uncompyle6/semantics/fragments.py:104-147](), [uncompyle6/semantics/customize3.py:17-30]()

---

# Page: Tree Transformation

# Tree Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_2.4_run/00_docstring.pyc](test/bytecode_2.4_run/00_docstring.pyc)
- [test/bytecode_2.6/04_withas.pyc](test/bytecode_2.6/04_withas.pyc)
- [test/bytecode_2.7/04_withas.pyc](test/bytecode_2.7/04_withas.pyc)
- [test/bytecode_2.7_run/00_docstring.pyc](test/bytecode_2.7_run/00_docstring.pyc)
- [test/bytecode_3.0/04_withas.pyc](test/bytecode_3.0/04_withas.pyc)
- [test/bytecode_3.1/04_withas.pyc](test/bytecode_3.1/04_withas.pyc)
- [test/bytecode_3.6/04_withas.pyc](test/bytecode_3.6/04_withas.pyc)
- [test/bytecode_3.7/04_withas.pyc](test/bytecode_3.7/04_withas.pyc)
- [test/bytecode_3.7_run/00_docstring.pyc](test/bytecode_3.7_run/00_docstring.pyc)
- [test/simple_source/stmts/00_docstring.py](test/simple_source/stmts/00_docstring.py)
- [test/simple_source/stmts/04_withas.py](test/simple_source/stmts/04_withas.py)
- [tox.ini](tox.ini)
- [uncompyle6/semantics/aligner.py](uncompyle6/semantics/aligner.py)
- [uncompyle6/semantics/check_ast.py](uncompyle6/semantics/check_ast.py)
- [uncompyle6/semantics/helper.py](uncompyle6/semantics/helper.py)
- [uncompyle6/semantics/transform.py](uncompyle6/semantics/transform.py)
- [uncompyle6/show.py](uncompyle6/show.py)
- [uncompyle6/util.py](uncompyle6/util.py)

</details>



Tree Transformation is a critical phase in the uncompyle6 decompilation pipeline that optimizes and simplifies the Abstract Syntax Tree (AST) produced by the parser before code generation. This page describes how the transformation system works, the key transformations it performs, and how it integrates with the rest of the decompilation process.

## Position in the Decompilation Pipeline

The tree transformation phase occurs after parsing and before source code generation. Its primary responsibility is to make the AST more amenable to readable source code generation.

Title: Decompilation Pipeline Stage 3
```mermaid
flowchart LR
    PYC["Python Bytecode"]
    SCANNER["Scanner"]
    PARSER["Parser"]
    TRANSFORM["TreeTransform"]
    SOURCEWALKER["SourceWalker"]
    SOURCE["Python Source Code"]

    PYC --> SCANNER
    SCANNER -->|"Tokens"| PARSER
    PARSER -->|"SyntaxTree (Raw)"| TRANSFORM
    TRANSFORM -->|"SyntaxTree (Optimized)"| SOURCEWALKER
    SOURCEWALKER --> SOURCE
```

Sources: [uncompyle6/semantics/transform.py:71-81](), [uncompyle6/semantics/aligner.py:175-199]()

## The TreeTransform Class

The core of the transformation system is the `TreeTransform` class which inherits from `GenericASTTraversal` [uncompyle6/semantics/transform.py:71](). This class navigates the AST in a modified preorder traversal (top-down) and applies transformations to specific node types.

Title: TreeTransform Class Hierarchy
```mermaid
classDiagram
    class GenericASTTraversal {
        +preorder(node)
        +typestring(node)
    }
    class TreeTransform {
        +version: tuple
        +showast: dict
        +is_pypy: bool
        +preorder(node)
        +n_mkfunc(node)
        +n_ifstmt(node)
        +maybe_show_tree(tree)
    }
    GenericASTTraversal <|-- TreeTransform
```

Sources: [uncompyle6/semantics/transform.py:71-81]()

## Traversal and Transformation Mechanism

The transformation process uses a node type-based dispatching mechanism [uncompyle6/semantics/transform.py:89-113]():

1. For each node in the AST, the traversal determines the node type via `typestring(node)`.
2. If a method named `n_<nodetype>` exists in the `TreeTransform` class, it is called to handle that node [uncompyle6/semantics/transform.py:105-107]().
3. The method can transform the node, its children, or both.
4. Traversal continues recursively to child nodes unless a `GenericASTTraversalPruningException` is raised [uncompyle6/semantics/transform.py:108-112]().

Title: TreeTransform Dispatch Logic
```mermaid
flowchart TD
    START["preorder(node)"] --> NODETYPE["name = 'n_' + self.typestring(node)"]
    NODETYPE --> HANDLER{"hasattr(self, name)?"}
    
    HANDLER -->|"Yes"| TRANSFORM["node = getattr(self, name)(node)"]
    HANDLER -->|"No"| CHILDREN["Loop: node[i] = preorder(kid)"]
    
    TRANSFORM --> CHILDREN
    CHILDREN --> END["Return node"]
    
    TRANSFORM -.->|"Exception"| PRUNE["GenericASTTraversalPruningException"]
    PRUNE --> END
```

Sources: [uncompyle6/semantics/transform.py:89-113]()

## Key AST Transformations

The `TreeTransform` class implements several important transformations that optimize the AST for better source code generation:

### 1. Function Docstring Extraction
In compiled Python bytecode, docstrings are stored as the first constant in the code object. The `n_mkfunc` transformation extracts these and adds them as explicit `docstring` nodes in the AST [uncompyle6/semantics/transform.py:115-142](). It uses `find_code_node` from `uncompyle6.semantics.helper` to locate the code object node within the function creation sequence [uncompyle6/semantics/transform.py:127]().

### 2. If-Statement to Assert Conversion
The transformation recognizes patterns where an `ifstmt` or `iflaststmtl` contains a `raise AssertionError`. It converts these into an `assert` statement structure [uncompyle6/semantics/transform.py:144-180]().

### 3. Docstring Identification Logic
The helper function `is_docstring` determines if a node represents a docstring assignment. This varies by version:
* **Python <= 2.7**: Uses `LOAD_CONST` [uncompyle6/semantics/transform.py:53-54]().
* **Python 3.x**: Uses `LOAD_STR` [uncompyle6/semantics/transform.py:56]().

Sources: [uncompyle6/semantics/transform.py:28-57](), [uncompyle6/semantics/transform.py:115-142](), [uncompyle6/semantics/transform.py:144-180]()

## Helper Utilities

The transformation process relies on several utility functions in `uncompyle6/semantics/helper.py`:

| Function | Purpose |
| :--- | :--- |
| `find_code_node` | Locates the `LOAD_CODE` node within a `mkfunc` node [uncompyle6/semantics/helper.py:71-78](). |
| `flatten_list` | Flattens nested `expr32` and `expr1024` nodes into a single list of expressions [uncompyle6/semantics/helper.py:108-128](). |
| `find_globals_and_nonlocals` | Scans a node to identify variables requiring `global` or `nonlocal` declarations [uncompyle6/semantics/helper.py:81-96](). |
| `escape_string` | Handles quote selection and escaping for string literals [uncompyle6/semantics/helper.py:29-44](). |

Sources: [uncompyle6/semantics/helper.py:29-128]()

## Debugging and Verification

The system provides tools to inspect the tree before and after transformations:
* `maybe_show_tree`: Writes the tree to a stream (default `sys.stdout`) if `showast` is enabled [uncompyle6/show.py:36-60]().
* `checker`: A separate utility in `uncompyle6/semantics/check_ast.py` that validates the transformed AST for common errors, such as `continue` or `break` statements outside of loops [uncompyle6/semantics/check_ast.py:12-37]().

Sources: [uncompyle6/show.py:36-60](), [uncompyle6/semantics/check_ast.py:12-37]()

## Integration in AligningWalker

In specialized workflows like `AligningWalker`, the transformation is part of a larger pipeline that includes identifying global variables and stripping the final `RETURN_NONE` node from modules [uncompyle6/semantics/aligner.py:183-196]().

Sources: [uncompyle6/semantics/aligner.py:183-196]()

---

# Page: Source Code Generation

# Source Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_2.5/06_if_and_bugs.pyc](test/bytecode_2.5/06_if_and_bugs.pyc)
- [test/bytecode_2.7_run/05_long_literals.pyc](test/bytecode_2.7_run/05_long_literals.pyc)
- [test/bytecode_3.1/04_call_function.pyc](test/bytecode_3.1/04_call_function.pyc)
- [test/bytecode_3.2_run/04_call_function.pyc](test/bytecode_3.2_run/04_call_function.pyc)
- [test/bytecode_3.4_run/04_call_function.pyc](test/bytecode_3.4_run/04_call_function.pyc)
- [test/bytecode_3.5_run/04_call_function.pyc](test/bytecode_3.5_run/04_call_function.pyc)
- [test/bytecode_3.6_run/04_call_function.pyc](test/bytecode_3.6_run/04_call_function.pyc)
- [test/bytecode_3.7_run/04_call_function.pyc](test/bytecode_3.7_run/04_call_function.pyc)
- [test/bytecode_3.7_run/05_long_literals.pyc](test/bytecode_3.7_run/05_long_literals.pyc)
- [test/bytecode_3.8_run/05_long_literals.pyc](test/bytecode_3.8_run/05_long_literals.pyc)
- [test/simple_source/bug25/06_if_and_bugs.py](test/simple_source/bug25/06_if_and_bugs.py)
- [test/simple_source/bug35/04_call_function.py](test/simple_source/bug35/04_call_function.py)
- [test/simple_source/expression/05_long_literals.py](test/simple_source/expression/05_long_literals.py)
- [uncompyle6/linenumbers.py](uncompyle6/linenumbers.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/parse37.py](uncompyle6/parsers/parse37.py)
- [uncompyle6/parsers/parse37base.py](uncompyle6/parsers/parse37base.py)
- [uncompyle6/parsers/parse38.py](uncompyle6/parsers/parse38.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/customize.py](uncompyle6/semantics/customize.py)
- [uncompyle6/semantics/customize25.py](uncompyle6/semantics/customize25.py)
- [uncompyle6/semantics/customize26_27.py](uncompyle6/semantics/customize26_27.py)
- [uncompyle6/semantics/customize3.py](uncompyle6/semantics/customize3.py)
- [uncompyle6/semantics/customize35.py](uncompyle6/semantics/customize35.py)
- [uncompyle6/semantics/customize36.py](uncompyle6/semantics/customize36.py)
- [uncompyle6/semantics/customize37.py](uncompyle6/semantics/customize37.py)
- [uncompyle6/semantics/customize38.py](uncompyle6/semantics/customize38.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/gencomp.py](uncompyle6/semantics/gencomp.py)
- [uncompyle6/semantics/make_function2.py](uncompyle6/semantics/make_function2.py)
- [uncompyle6/semantics/make_function3.py](uncompyle6/semantics/make_function3.py)
- [uncompyle6/semantics/make_function36.py](uncompyle6/semantics/make_function36.py)
- [uncompyle6/semantics/n_actions.py](uncompyle6/semantics/n_actions.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)

</details>



This document explains how uncompyle6 converts an Abstract Syntax Tree (AST) into Python source code. This is the final step in the decompilation pipeline where the structured representation of the code gets transformed back into readable Python source.

For information about how the AST is created from bytecode, see [Parser and Grammar Rules](#2.2). For information about transformations performed on the AST before code generation, see [Tree Transformation](#2.3).

## Overview of Source Code Generation

The source code generation system traverses an AST and applies a template-driven approach to convert each node into Python source code. The system is designed to:

1. Handle different Python language versions (1.0 through 3.8+)
2. Respect operator precedence to generate correctly parenthesized expressions
3. Produce properly indented, readable code 
4. Handle complex Python constructs like list comprehensions, generators, and decorators

### Source Generation Architecture

The following diagram bridges the natural language concepts of source generation to the specific classes and tables used in the `uncompyle6` implementation.

```mermaid
flowchart TD
    subgraph "Logic Space"
        AST["Abstract Syntax Tree"]
        TRAV["Tree Traversal"]
        RULE["Rule Lookup"]
        GEN["Text Generation"]
    end

    subgraph "Code Entity Space"
        SyntaxTree["SyntaxTree Node"]
        SourceWalker["SourceWalker Class"]
        TABLE_DIRECT["TABLE_DIRECT Map"]
        TABLE_R["TABLE_R Map"]
        template_engine["template_engine() Method"]
    end

    AST -.-> SyntaxTree
    TRAV -.-> SourceWalker
    RULE -.-> TABLE_DIRECT
    RULE -.-> TABLE_R
    GEN -.-> template_engine

    SourceWalker -- calls --> template_engine
    template_engine -- queries --> TABLE_DIRECT
    template_engine -- queries --> TABLE_R
```

Sources: [uncompyle6/semantics/pysource.py:19-54](), [uncompyle6/semantics/pysource.py:179-333]()

## The SourceWalker Class

The main component for source code generation is the `SourceWalker` class. It inherits from `GenericASTTraversal` (from the `spark_parser` library) to traverse the AST and implements methods to render each node type into source code.

```mermaid
classDiagram
    class GenericASTTraversal {
        +preorder(node)
        +postorder(node)
    }
    
    class SourceWalker {
        -params: dict
        -TABLE_DIRECT: dict
        -TABLE_R: dict
        -prec: int
        -indent: string
        +__init__(version, out, scanner, ...)
        +preorder(node)
        +default(node)
        +template_engine(entry, startnode)
        +traverse(node, indent, is_lambda)
        +write(data)
        +println(data)
        +make_function(node, is_lambda, nested, code_node)
    }
    
    GenericASTTraversal <|-- SourceWalker
```

Sources: [uncompyle6/semantics/pysource.py:209-216](), [uncompyle6/semantics/pysource.py:218-333]()

### Key Features of the SourceWalker

1. **Initialization with Context**: The walker is initialized with the Python version, output stream (`StringIO`), and a scanner. It uses `customize_for_version` to adjust its behavior based on the target Python version [uncompyle6/semantics/pysource.py:218-333]().
2. **AST Traversal**: The `preorder` method traverses the AST starting from the root node. If a specific method (prefixed with `n_`) exists for a nonterminal, it is called; otherwise, it falls back to the `default()` method [uncompyle6/semantics/pysource.py:34-39]().
3. **Code Output Management**: Methods like `write()`, `println()`, `indent_more()`, and `indent_less()` manage the output buffer while tracking the current indentation level [uncompyle6/semantics/pysource.py:478-514]().
4. **Stack-based Parameter Management**: The `traverse()` method uses a stack-based approach to manage parameters like indentation and lambda status when recursively processing nodes [uncompyle6/semantics/pysource.py:458-476]().

Sources: [uncompyle6/semantics/pysource.py:34-54](), [uncompyle6/semantics/pysource.py:218-333](), [uncompyle6/semantics/pysource.py:458-514]()

## Template-Driven Code Generation

The system uses a printf-like syntax to direct substitution from attributes of the nonterminal and its children.

### Template Dictionaries

The system uses two primary dictionaries defined in `uncompyle6/semantics/consts.py`:

1. `TABLE_DIRECT`: Maps a nonterminal name directly to a template [uncompyle6/semantics/consts.py:194-246]().
2. `TABLE_R`: Used when the key is extracted from a subtree (often for attribute or deletion operations) [uncompyle6/semantics/consts.py:180-183]().

### Format Specifiers

The `template_engine()` method interprets these specifiers:

| Specifier | Description | Argument Example |
| :--- | :--- | :--- |
| `%c` | Evaluate/traverse child node recursively | `(index)` or `(index, "expected_name")` |
| `%p` | Like `%c` but sets operator precedence | `(index, prec_value)` |
| `%C` | Evaluate children with a separator string | `(start, end, ", ")` |
| `%D` | For left-recursive lists (avoids leading separator) | `(start, end, ", ")` |
| `%|` | Insert spaces for current indentation level | None |
| `%+` / `%-` | Increase / Decrease indentation level | None |
| `%{EXPR}` | Python `eval(EXPR)` in context of current node | None |
| `%[N]{%X}` | Walk to child `N`, then apply specifier `%X` | `(index, args_for_X)` |

Sources: [uncompyle6/semantics/pysource.py:80-130](), [uncompyle6/semantics/pysource.py:720-898]()

## Precedence and Parenthesization

To generate correctly parenthesized expressions, `uncompyle6` maintains a precedence system. Precedence values are even numbers; odd values are sometimes used in templates to avoid ambiguity in equal-precedence comparisons [uncompyle6/semantics/consts.py:38-41]().

Key constants in `uncompyle6/semantics/consts.py`:
* `NO_PARENTHESIS_EVER = 100` [uncompyle6/semantics/consts.py:50]()
* `PARENTHESIS_ALWAYS = -2` [uncompyle6/semantics/consts.py:51]()
* `PRECEDENCE` dictionary: Maps node types (e.g., `BINARY_ADD`, `call`, `lambda_body`) to integer values [uncompyle6/semantics/consts.py:54-128]().

The `SourceWalker` compares the current node's precedence against its parent's requirements to decide if parentheses are needed [uncompyle6/semantics/pysource.py:407-409]().

Sources: [uncompyle6/semantics/consts.py:38-128](), [uncompyle6/semantics/pysource.py:407-409]()

## Specialized Walkers

### FragmentsWalker
Defined in `uncompyle6/semantics/fragments.py`, this class extends `SourceWalker` to decompile code fragments and index them by instruction offset [uncompyle6/semantics/fragments.py:17-22](). It adds specific format specifiers:
* `%x`: Copies range attributes from a source node to destination nodes [uncompyle6/semantics/fragments.py:29-36]().
* `%r`: Recursively associates location information for the following string [uncompyle6/semantics/fragments.py:38-46]().
* `%b`: Associates text from a specified index to the current output position [uncompyle6/semantics/fragments.py:51-60]().

Sources: [uncompyle6/semantics/fragments.py:17-62](), [uncompyle6/semantics/fragments.py:150-193]()

### LineMapWalker
Used to create a mapping between bytecode offsets and source code lines. This is critical for generating correct `lnotab` or debugging info [uncompyle6/linenumbers.py]().

## Semantic Customization by Version

Code generation is customized per Python version via modules like `uncompyle6/semantics/customize3.py`. These functions update `TABLE_DIRECT` with version-specific templates.

**Example: Python 3.x Customization**
In `customize_for_version3`, templates are updated for constructs like:
* `comp_for`: `(" for %c in %c", (2, "store"), (0, "expr"))` [uncompyle6/semantics/customize3.py:35]()
* `with`: `("%|with %c:\n%+%c%-", 0, 3)` [uncompyle6/semantics/customize3.py:53]()
* `raise_stmt2`: `("%|raise %c from %c\n", 0, 1)` [uncompyle6/semantics/customize3.py:50]()

The `make_function` logic is also version-dispatched:
* `make_function1` (Python 1.x)
* `make_function2` (Python 2.x)
* `make_function3` (Python 3.0-3.5)
* `make_function36` (Python 3.6+)

Sources: [uncompyle6/semantics/customize3.py:32-55](), [uncompyle6/semantics/pysource.py:559-567]()

## Data Flow Diagram

```mermaid
flowchart TD
    AST["SyntaxTree (AST)"] --> SW["SourceWalker.preorder()"]
    SW --> NODE{"Node Type?"}
    
    NODE -- "Custom n_method" --> METH["n_nonterminal()"]
    NODE -- "No custom method" --> DEF["SourceWalker.default()"]
    
    DEF --> TABLE{"Lookup in TABLE_DIRECT"}
    TABLE --> TE["template_engine()"]
    
    TE -- "%c / %p" --> RECURSE["Recursive traverse()"]
    TE -- "%| / %+ / %-" --> INDENT["Indentation Logic"]
    TE -- "%C / %D" --> LISTS["Separator/List Logic"]
    
    RECURSE --> SW
    METH --> WRITE["SourceWalker.write()"]
    INDENT --> WRITE
    LISTS --> WRITE
    
    WRITE --> BUF["StringIO Buffer"]
    BUF --> SRC["Final Python Source"]
```

Sources: [uncompyle6/semantics/pysource.py:448-476](), [uncompyle6/semantics/pysource.py:720-898](), [uncompyle6/semantics/consts.py:194-246]()

---

# Page: Special Decompilation Features

# Special Decompilation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/parse37.py](uncompyle6/parsers/parse37.py)
- [uncompyle6/parsers/parse37base.py](uncompyle6/parsers/parse37base.py)
- [uncompyle6/parsers/parse38.py](uncompyle6/parsers/parse38.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/customize26_27.py](uncompyle6/semantics/customize26_27.py)
- [uncompyle6/semantics/customize3.py](uncompyle6/semantics/customize3.py)
- [uncompyle6/semantics/customize35.py](uncompyle6/semantics/customize35.py)
- [uncompyle6/semantics/customize36.py](uncompyle6/semantics/customize36.py)
- [uncompyle6/semantics/customize37.py](uncompyle6/semantics/customize37.py)
- [uncompyle6/semantics/customize38.py](uncompyle6/semantics/customize38.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)

</details>



This page documents the specialized features of uncompyle6 that enable accurate decompilation of complex Python constructs. While the [Core Decompilation Pipeline](#2) handles the basic process of converting bytecode to source code, this section focuses on the techniques and algorithms used to handle challenging language features that require special treatment during decompilation.

For information about how specific Python language features like functions, control flow, and data types are decompiled, see [Function Decompilation](#3.1), [Control Flow Structures](#3.2), and [Complex Data Types](#3.3) respectively.

## Overview of Special Decompilation Techniques

uncompyle6 employs several specialized techniques to handle complex decompilation scenarios:

1.  **AST Transformations** - Modifies the Abstract Syntax Tree to create more natural Python code.
2.  **Pattern Recognition** - Identifies bytecode patterns that correspond to specific language constructs through grammar rules in files like `parse3.py` [uncompyle6/parsers/parse3.py:56-118]().
3.  **Multi-version Support** - Adapts to different Python versions' bytecode variations using version-specific parsers and semantic customizations [uncompyle6/semantics/customize.py:1-20]().
4.  **Table-Driven Semantic Actions** - Uses `TABLE_DIRECT` and `TABLE_R` to map nonterminal symbols to source code templates [uncompyle6/semantics/pysource.py:45-78]().
5.  **Fragment Indexing** - Associates source code fragments with instruction offsets for precise mapping [uncompyle6/semantics/fragments.py:17-40]().

### Decompilation Logic Mapping

The following diagram bridges the natural language concepts of Python features to the specific code entities responsible for their reconstruction.

**Diagram: Feature to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        FUNC["Function Definitions"]
        FLOW["Control Flow (if/loop)"]
        COMP["Comprehensions"]
        DATA["Complex Data Types"]
    end

    subgraph "Code Entity Space"
        MKF_MOD["make_functionX modules"]
        RED_CHK["reducecheck.py logic"]
        GEN_MIX["ComprehensionMixin"]
        SEM_CONST["semantics/consts.py"]
        WALKER["SourceWalker / FragmentsWalker"]
    end

    FUNC -.->|"Reconstructed by"| MKF_MOD
    FLOW -.->|"Validated by"| RED_CHK
    COMP -.->|"Processed by"| GEN_MIX
    DATA -.->|"Templates in"| SEM_CONST
    MKF_MOD --> WALKER
    RED_CHK --> WALKER
    GEN_MIX --> WALKER
    SEM_CONST --> WALKER
```

Sources: [uncompyle6/semantics/pysource.py:161-172](), [uncompyle6/semantics/gencomp.py:1-30](), [uncompyle6/parsers/reducecheck.py:1-40](), [uncompyle6/semantics/fragments.py:150-193]()

## Specialized Semantic Actions

The `SourceWalker` and `FragmentsWalker` classes utilize a template engine to generate source code. This system supports complex format specifiers such as `%c` for recursive traversal, `%p` for precedence handling, and `%C` for child iteration with separators [uncompyle6/semantics/pysource.py:80-130]().

### Precedence and Parentheses

To avoid excessive parentheses, the system maintains a `PRECEDENCE` table in `consts.py` [uncompyle6/semantics/consts.py:54-128](). This ensures that expressions like `a + b * c` are decompiled correctly without unnecessary wrapping, while `(a + b) * c` retains its grouping.

Sources: [uncompyle6/semantics/consts.py:27-52](), [uncompyle6/semantics/pysource.py:88-92]()

## Function Decompilation

Function decompilation involves extracting metadata from code objects and reconstructing the `def` or `lambda` statement. This includes handling positional and keyword arguments, default values, and annotations.

For details, see [Function Decompilation](#3.1).

**Diagram: Function Reconstruction Pipeline**

```mermaid
flowchart LR
    CO["Code Object"] --> MKF["make_functionX"]
    MKF --> ARGS["Argument Parsing"]
    MKF --> ANNO["Annotation Extraction"]
    MKF --> BODY["Body Decompilation"]
    
    subgraph "Logic Entities"
        MKF_36["make_function36"]
        MKF_3["make_function3"]
        MKF_2["make_function2"]
    end
    
    ARGS --> WALKER["SourceWalker.n_mkfunc"]
    ANNO --> WALKER
    BODY --> WALKER
```

Sources: [uncompyle6/semantics/make_function36.py:1-30](), [uncompyle6/semantics/make_function3.py:1-30](), [uncompyle6/semantics/make_function2.py:1-30]()

## Control Flow Reconstruction

Control flow reconstruction relies on the parser identifying structures like `ifstmt`, `whilestmt`, and `try_except`. A critical component is the `reducecheck` system, which performs validation during the Earley parsing process to ensure that jump targets and block boundaries are logically consistent [uncompyle6/parsers/reducecheck.py:1-50]().

For details, see [Control Flow Structures](#3.2).

Sources: [uncompyle6/parsers/parse3.py:34-45](), [uncompyle6/parsers/parse2.py:33-35]()

## Complex Data Types and Comprehensions

Handling data structures like list comprehensions, set/dict comprehensions, and f-strings requires identifying specific bytecode patterns (e.g., `LIST_APPEND`, `MAP_ADD`, `SET_ADD`). The `ComprehensionMixin` provides the logic for walking these sub-trees and generating the concise Python syntax [uncompyle6/semantics/gencomp.py:1-50]().

For details, see [Complex Data Types](#3.3).

Sources: [uncompyle6/parsers/parse3.py:56-118](), [uncompyle6/parsers/parse27.py:25-58]()

## Version-Specific Customization

Because Python bytecode evolves, `uncompyle6` uses a customization layer to update templates and semantic actions based on the target version. For example, `customize_for_version3` adjusts templates for `except` conditions and `with` statements to match Python 3 semantics [uncompyle6/semantics/customize3.py:32-55]().

Sources: [uncompyle6/semantics/customize3.py:1-31](), [uncompyle6/semantics/customize26_27.py:1-30]()

---

# Page: Function Decompilation

# Function Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_2.6/10_lambda.pyc](test/bytecode_2.6/10_lambda.pyc)
- [test/bytecode_2.7_run/05_long_literals.pyc](test/bytecode_2.7_run/05_long_literals.pyc)
- [test/bytecode_3.0_run/04_def_annotate.pyc](test/bytecode_3.0_run/04_def_annotate.pyc)
- [test/bytecode_3.1_run/04_def_annotate.pyc](test/bytecode_3.1_run/04_def_annotate.pyc)
- [test/bytecode_3.2/10_lambda.pyc](test/bytecode_3.2/10_lambda.pyc)
- [test/bytecode_3.2_run/04_def_annotate.pyc](test/bytecode_3.2_run/04_def_annotate.pyc)
- [test/bytecode_3.3/10_kw+pos_args-bug.pyc](test/bytecode_3.3/10_kw+pos_args-bug.pyc)
- [test/bytecode_3.3_run/04_def_annotate.pyc](test/bytecode_3.3_run/04_def_annotate.pyc)
- [test/bytecode_3.4_run/04_def_annotate.pyc](test/bytecode_3.4_run/04_def_annotate.pyc)
- [test/bytecode_3.5/10_kw+pos_args-bug.pyc](test/bytecode_3.5/10_kw+pos_args-bug.pyc)
- [test/bytecode_3.5_run/04_def_annotate.pyc](test/bytecode_3.5_run/04_def_annotate.pyc)
- [test/bytecode_3.6/02_genexpr.pyc](test/bytecode_3.6/02_genexpr.pyc)
- [test/bytecode_3.6/05_36lambda.pyc](test/bytecode_3.6/05_36lambda.pyc)
- [test/bytecode_3.6_run/04_def_annotate.pyc](test/bytecode_3.6_run/04_def_annotate.pyc)
- [test/bytecode_3.7_run/04_def_annotate.pyc](test/bytecode_3.7_run/04_def_annotate.pyc)
- [test/bytecode_3.7_run/05_long_literals.pyc](test/bytecode_3.7_run/05_long_literals.pyc)
- [test/bytecode_3.8_run/04_def_annotate.pyc](test/bytecode_3.8_run/04_def_annotate.pyc)
- [test/bytecode_3.8_run/05_long_literals.pyc](test/bytecode_3.8_run/05_long_literals.pyc)
- [test/simple_source/bug31/04_def_annotate.py](test/simple_source/bug31/04_def_annotate.py)
- [test/simple_source/bug36/02_genexpr.py](test/simple_source/bug36/02_genexpr.py)
- [test/simple_source/bug36/05_36lambda.py](test/simple_source/bug36/05_36lambda.py)
- [test/simple_source/def/10_kw+pos_args-bug.py](test/simple_source/def/10_kw+pos_args-bug.py)
- [test/simple_source/expression/05_long_literals.py](test/simple_source/expression/05_long_literals.py)
- [test/simple_source/expression/10_lambda.py](test/simple_source/expression/10_lambda.py)
- [uncompyle6/semantics/gencomp.py](uncompyle6/semantics/gencomp.py)
- [uncompyle6/semantics/make_function2.py](uncompyle6/semantics/make_function2.py)
- [uncompyle6/semantics/make_function3.py](uncompyle6/semantics/make_function3.py)
- [uncompyle6/semantics/make_function36.py](uncompyle6/semantics/make_function36.py)
- [uncompyle6/semantics/n_actions.py](uncompyle6/semantics/n_actions.py)

</details>



Function decompilation in `uncompyle6` is the process of reconstructing Python function definitions from compiled bytecode. This includes recovering function signatures (name, parameters, annotations, decorators), default values, and the function body. The system uses version-specific logic to handle the evolution of the `MAKE_FUNCTION` opcode and the internal representation of closures and annotations.

## Function Bytecode Representation

Python functions are represented differently in bytecode across various Python versions. While older versions used multiple opcodes to build functions, newer versions (Python 3.6+) use a single `MAKE_FUNCTION` opcode with a bitmask to indicate the presence of defaults, keyword-only defaults, annotations, and closures.

```mermaid
flowchart TD
    subgraph "Function Definition Space"
        FN["Function Name"]
        ARGS["Arguments & Defaults"]
        ANNO["Type Annotations"]
        BODY["Function Body"]
        CLOS["Closure Variables"]
    end

    subgraph "Code Entity Space"
        MAKEFUNC["MAKE_FUNCTION (Opcode)"]
        CO_CODE["co_code (Bytecode)"]
        CO_VARNAMES["co_varnames (Names)"]
        CO_CONSTS["co_consts (Constants)"]
        CO_FLAGS["co_flags (Metadata)"]
    end

    FN --- CO_CODE
    ARGS --- CO_VARNAMES
    ARGS --- CO_CONSTS
    ANNO --- CO_CONSTS
    BODY --- CO_CODE
    CLOS --- CO_FLAGS
    MAKEFUNC --- CO_CODE
```
Sources:
- [uncompyle6/semantics/make_function36.py:19-35]()
- [uncompyle6/semantics/make_function3.py:115-121]()

## The `make_function` Modules

The logic for reconstructing functions is split into version-specific modules to manage the "crazy things" required for different Python eras.

### Version-Specific Handlers

| Module | Python Versions | Key Features Handled |
| :--- | :--- | :--- |
| `make_function2.py` | 2.0 - 2.7 | Tuple parameters (e.g., `.1`), `co_varnames` reversing. |
| `make_function3.py` | 3.0 - 3.5 | Keyword-only arguments, `annotate_tuple` processing. |
| `make_function36.py` | 3.6 - 3.8+ | `MAKE_FUNCTION` flags, `BUILD_CONST_KEY_MAP` for annotations. |

### Implementation Logic in `make_function36.py`
In Python 3.6+, the `MAKE_FUNCTION` opcode takes an integer argument that acts as a bitmask:
- `0x01`: Default parameter values are on the stack.
- `0x02`: Keyword-only default parameter values are on the stack.
- `0x04`: Annotations are on the stack.
- `0x08`: Closure cells are on the stack.

The `make_function36` function extracts these by looking at the stack offsets relative to the `MAKE_FUNCTION` call [uncompyle6/semantics/make_function36.py:70-114]().

Sources:
- [uncompyle6/semantics/make_function2.py:17-40]()
- [uncompyle6/semantics/make_function3.py:16-32]()
- [uncompyle6/semantics/make_function36.py:16-50]()

## Argument and Annotation Reconstruction

Reconstructing the signature requires merging data from the code object's `co_varnames` with the stack values found during parsing.

### Annotation Data Flow
Annotations in Python 3.6+ are often packed into a dictionary using `BUILD_CONST_KEY_MAP`. The decompiler must traverse this node to map names to types.

```mermaid
sequenceDiagram
    participant P as Parser
    participant MF as make_function36
    participant T as Tree Traversal
    participant W as SourceWriter

    P->>MF: SyntaxTree Node (MAKE_FUNCTION)
    MF->>MF: Check bitmask for 0x04 (Annotations)
    MF->>T: find_code_node(node)
    T-->>MF: Code Object
    MF->>T: traverse(annotate_node)
    T-->>MF: annotate_dict {name: type_string}
    MF->>W: write("def name(param: type):")
```
Sources:
- [uncompyle6/semantics/make_function36.py:96-112]()
- [uncompyle6/semantics/make_function3.py:61-81]()

### Parameter Types Handling
- **Positional & Defaults**: Handled by matching `co_varnames[:co_argcount]` with values popped from the stack [uncompyle6/semantics/make_function36.py:150-154]().
- **Keyword-only**: Identified via `co_kwonlyargcount` [uncompyle6/semantics/make_function3.py:119-121]().
- **Varargs (*args, **kwargs)**: Detected using `xdis` helpers like `code_has_star_arg` [uncompyle6/semantics/make_function36.py:196-204]().

Sources:
- [uncompyle6/semantics/make_function36.py:147-155]()
- [uncompyle6/semantics/make_function2.py:42-61]()

## Lambda Expressions

Lambdas are treated as specialized functions. The `SourceWalker` identifies them through the `is_lambda` flag passed to the `make_function` calls.

### Lambda Body Processing
For lambdas, the decompiler must avoid writing `return` statements and instead directly output the expression.
- In `make_function2.py`, it specifically handles cases where a lambda might end in a `yield` followed by an implicit `return None` [uncompyle6/semantics/make_function2.py:124-143]().
- The `n_actions.py` module contains `n_lambda` (and variants like `n_lambda_body`) to manage the `PRECEDENCE` of the lambda body to ensure correct parenthesization [uncompyle6/semantics/n_actions.py:47-49]().

Sources:
- [uncompyle6/semantics/make_function2.py:124-143]()
- [uncompyle6/semantics/n_actions.py:44-50]()
- [test/simple_source/bug36/05_36lambda.py:4-11]()

## Generators and Comprehensions

Generators and comprehensions are implemented as implicit functions in Python. `uncompyle6` uses the `ComprehensionMixin` to "un-wrap" these functions back into their source form (e.g., `[x for x in list]`).

### `ComprehensionMixin` Methods
- `closure_walk()`: Handles Python 3 style comprehensions that use closures [uncompyle6/semantics/gencomp.py:42-45]().
- `get_comprehension_function()`: Extracts the code object for the implicit function and triggers a nested decompilation [uncompyle6/semantics/gencomp.py:50-55]().
- `comprehension_walk()`: Orchestrates the reconstruction of `for` and `if` clauses from the implicit function's AST [uncompyle6/semantics/gencomp.py:101-110]().

Sources:
- [uncompyle6/semantics/gencomp.py:31-60]()
- [uncompyle6/semantics/gencomp.py:101-140]()

## Key Implementation Classes

| Class/Function | File | Role |
| :--- | :--- | :--- |
| `NonterminalActions` | `uncompyle6/semantics/n_actions.py` | Defines `n_classdef` and `n_assign` logic for scope management. |
| `make_function36` | `uncompyle6/semantics/make_function36.py` | Main entry point for Python 3.6+ function reconstruction. |
| `ComprehensionMixin` | `uncompyle6/semantics/gencomp.py` | Mixin for `SourceWalker` to handle `genexpr` and `list_comp`. |
| `find_all_globals` | `uncompyle6/semantics/helper.py` | Utility to identify `global` statements needed in the function body. |

Sources:
- [uncompyle6/semantics/n_actions.py:33-44]()
- [uncompyle6/semantics/gencomp.py:31-35]()
- [uncompyle6/semantics/make_function2.py:184-188]()

---

# Page: Control Flow Structures

# Control Flow Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_2.6/06_list_ifnot_and.pyc](test/bytecode_2.6/06_list_ifnot_and.pyc)
- [test/bytecode_2.7_run/05_control_flow_bugs.pyc](test/bytecode_2.7_run/05_control_flow_bugs.pyc)
- [test/bytecode_3.5/03_async_await.pyc](test/bytecode_3.5/03_async_await.pyc)
- [test/bytecode_3.5/03_while-if-break.pyc](test/bytecode_3.5/03_while-if-break.pyc)
- [test/bytecode_3.6/01_extended_arg.pyc](test/bytecode_3.6/01_extended_arg.pyc)
- [test/bytecode_3.6/03_async_await.pyc](test/bytecode_3.6/03_async_await.pyc)
- [test/bytecode_3.6/03_while-if-break.pyc](test/bytecode_3.6/03_while-if-break.pyc)
- [test/bytecode_3.6/04_try_finally.pyc](test/bytecode_3.6/04_try_finally.pyc)
- [test/bytecode_3.6/05_if_and_comp.pyc](test/bytecode_3.6/05_if_and_comp.pyc)
- [test/bytecode_3.6_run/05_control_flow_bugs.pyc](test/bytecode_3.6_run/05_control_flow_bugs.pyc)
- [test/bytecode_3.7/01_extended_arg.pyc](test/bytecode_3.7/01_extended_arg.pyc)
- [test/bytecode_3.7/02_ifelse_lambda.pyc](test/bytecode_3.7/02_ifelse_lambda.pyc)
- [test/bytecode_3.7/02_kwargs.pyc](test/bytecode_3.7/02_kwargs.pyc)
- [test/bytecode_3.7/02_while1_if_while1.pyc](test/bytecode_3.7/02_while1_if_while1.pyc)
- [test/bytecode_3.7/03_async_await.pyc](test/bytecode_3.7/03_async_await.pyc)
- [test/bytecode_3.7_run/05_control_flow_bugs.pyc](test/bytecode_3.7_run/05_control_flow_bugs.pyc)
- [test/bytecode_3.7_run/10_extendedargifelse.pyc](test/bytecode_3.7_run/10_extendedargifelse.pyc)
- [test/bytecode_3.8_run/02_fstring_debug.pyc](test/bytecode_3.8_run/02_fstring_debug.pyc)
- [test/bytecode_3.8_run/05_control_flow_bugs.pyc-notyet](test/bytecode_3.8_run/05_control_flow_bugs.pyc-notyet)
- [test/bytecode_pypy2.7/00_assign_pypy.pyc](test/bytecode_pypy2.7/00_assign_pypy.pyc)
- [test/bytecode_pypy2.7/01_assert2.pyc](test/bytecode_pypy2.7/01_assert2.pyc)
- [test/bytecode_pypy2.7/03_try_return.pyc](test/bytecode_pypy2.7/03_try_return.pyc)
- [test/simple_source/bug26/.gitignore](test/simple_source/bug26/.gitignore)
- [test/simple_source/bug35/03_async_await.py](test/simple_source/bug35/03_async_await.py)
- [test/simple_source/bug35/03_while-if-break.py](test/simple_source/bug35/03_while-if-break.py)
- [test/simple_source/bug36/01_extended_arg.py](test/simple_source/bug36/01_extended_arg.py)
- [test/simple_source/bug36/04_try_finally.py](test/simple_source/bug36/04_try_finally.py)
- [test/simple_source/bug36/05_if_and_comp.py](test/simple_source/bug36/05_if_and_comp.py)
- [test/simple_source/bug37/10_extendedargifelse.py](test/simple_source/bug37/10_extendedargifelse.py)
- [test/simple_source/bug38/02_fstring_debug.py](test/simple_source/bug38/02_fstring_debug.py)
- [test/simple_source/bug_pypy27/00_assign_pypy.py](test/simple_source/bug_pypy27/00_assign_pypy.py)
- [test/simple_source/bug_pypy27/01_assert2.py](test/simple_source/bug_pypy27/01_assert2.py)
- [test/simple_source/bug_pypy27/03_try_return.py](test/simple_source/bug_pypy27/03_try_return.py)
- [test/simple_source/comprehension/06_list_ifnot_and.py](test/simple_source/comprehension/06_list_ifnot_and.py)
- [test/simple_source/exception/01_try_except.py](test/simple_source/exception/01_try_except.py)
- [test/simple_source/exception/20_try_except.py](test/simple_source/exception/20_try_except.py)
- [test/simple_source/exception/25_try_except.py](test/simple_source/exception/25_try_except.py)
- [test/simple_source/looping/10_for_if_loopback.py](test/simple_source/looping/10_for_if_loopback.py)
- [test/simple_source/operation_logic/05_control_flow_bugs.py](test/simple_source/operation_logic/05_control_flow_bugs.py)
- [test/stdlib/2.4-exclude.sh](test/stdlib/2.4-exclude.sh)
- [uncompyle6/parsers/reducecheck/__init__.py](uncompyle6/parsers/reducecheck/__init__.py)
- [uncompyle6/parsers/reducecheck/and_check.py](uncompyle6/parsers/reducecheck/and_check.py)
- [uncompyle6/parsers/reducecheck/and_not_check.py](uncompyle6/parsers/reducecheck/and_not_check.py)
- [uncompyle6/parsers/reducecheck/except_handler.py](uncompyle6/parsers/reducecheck/except_handler.py)
- [uncompyle6/parsers/reducecheck/for_block_check.py](uncompyle6/parsers/reducecheck/for_block_check.py)
- [uncompyle6/parsers/reducecheck/ifelsestmt.py](uncompyle6/parsers/reducecheck/ifelsestmt.py)
- [uncompyle6/parsers/reducecheck/ifelsestmt2.py](uncompyle6/parsers/reducecheck/ifelsestmt2.py)
- [uncompyle6/parsers/reducecheck/iflaststmt.py](uncompyle6/parsers/reducecheck/iflaststmt.py)
- [uncompyle6/parsers/reducecheck/ifstmt.py](uncompyle6/parsers/reducecheck/ifstmt.py)
- [uncompyle6/parsers/reducecheck/ifstmts_jump.py](uncompyle6/parsers/reducecheck/ifstmts_jump.py)
- [uncompyle6/parsers/reducecheck/joined_str_check.py](uncompyle6/parsers/reducecheck/joined_str_check.py)
- [uncompyle6/parsers/reducecheck/or_check.py](uncompyle6/parsers/reducecheck/or_check.py)
- [uncompyle6/parsers/reducecheck/tryelsestmt.py](uncompyle6/parsers/reducecheck/tryelsestmt.py)
- [uncompyle6/parsers/reducecheck/while1elsestmt.py](uncompyle6/parsers/reducecheck/while1elsestmt.py)
- [uncompyle6/parsers/reducecheck/while1stmt.py](uncompyle6/parsers/reducecheck/while1stmt.py)
- [uncompyle6/parsers/reducecheck/whilestmt.py](uncompyle6/parsers/reducecheck/whilestmt.py)
- [uncompyle6/parsers/reducecheck/whilestmt38.py](uncompyle6/parsers/reducecheck/whilestmt38.py)

</details>



This document explains how uncompyle6 handles the decompilation of Python control flow structures from bytecode back to source code. Control flow structures include conditional statements (if/else), loops (while/for), exception handling (try/except/finally), and logical short-circuiting.

## Reducecheck System for Control Flow Validation

The uncompyle6 decompiler uses a dedicated `reducecheck` system to validate potential control flow structures during the parsing phase. When the parser identifies a potential match for a grammar rule that defines a control flow structure, it invokes a corresponding reducecheck function to verify if this interpretation is valid.

### Control Flow Validation Logic

```mermaid
flowchart TD
    TOKENS["Bytecode Tokens"] --> PARSER["PythonParser"]
    PARSER --> |"Grammar Rule Match"| REDUCECHECK["reducecheck Validation"]
    REDUCECHECK --> |"Valid (Return False)"| AST["Build SyntaxTree Node"]
    REDUCECHECK --> |"Invalid (Return True)"| BACKTRACK["Earley Backtrack"]
    
    subgraph "Reducecheck Modules (uncompyle6/parsers/reducecheck/)"
        IF["ifstmt.py"]
        IFELSE["ifelsestmt.py"]
        WHILE["while1stmt.py"]
        FOR["for_block_check.py"]
        TRY["tryexcept.py"]
        EXCEPT["except_handler.py"]
        OR["or_check.py"]
    end
    
    REDUCECHECK --- IF
    REDUCECHECK --- IFELSE
    REDUCECHECK --- WHILE
    REDUCECHECK --- FOR
    REDUCECHECK --- TRY
    REDUCECHECK --- EXCEPT
    REDUCECHECK --- OR
```
Sources: [uncompyle6/parsers/reducecheck/__init__.py:1-19](), [uncompyle6/parsers/reducecheck/ifelsestmt.py:151-165]()

The reducecheck functions return `True` to indicate a "bad" match (triggering a rejection of the rule) and `False` to indicate the rule is acceptable. They examine bytecode offsets, jump targets, and `COME_FROM` pseudo-instructions added by the scanner.

## Conditional Statements

### If and If/Else Statements

Conditional statements are identified by test expressions followed by jumps. The scanner inserts `COME_FROM` tokens at jump targets to assist the parser.

The `ifelsestmt` validation logic ensures that:
1. The `testexpr` jumps to the beginning of the `else_suite` [uncompyle6/parsers/reducecheck/ifelsestmt.py:209-213]().
2. The "then" block ends with a jump (like `JUMP_FORWARD`) that targets the instruction immediately following the `else` block [uncompyle6/parsers/reducecheck/ifelsestmt.py:232-239]().
3. `COME_FROM` instructions at the end of the structure actually originate from within the structure [uncompyle6/parsers/reducecheck/ifelsestmt.py:180-189]().

```mermaid
flowchart TD
    TEST["testexpr"] --> PJIF["POP_JUMP_IF_FALSE"]
    PJIF --> |"False"| ELSE["else_suite"]
    PJIF --> |"True"| THEN["c_stmts_opt"]
    THEN --> JF["JUMP_FORWARD / jump_forward_else"]
    JF --> END["COME_FROM"]
    ELSE --> END
```
Sources: [uncompyle6/parsers/reducecheck/ifelsestmt.py:5-148](), [uncompyle6/parsers/reducecheck/ifstmt.py:4-82]()

### Logical Operations (And/Or)

Logical operations use short-circuiting jumps. The `or_check` function prevents `or` expressions from being mistakenly parsed as part of an `assert` statement by checking if the jump target is the `AssertionError` load point [uncompyle6/parsers/reducecheck/or_check.py:17-26](). It also verifies that the `jump_true` target falls within the expected expression range [uncompyle6/parsers/reducecheck/or_check.py:31-45]().

Sources: [uncompyle6/parsers/reducecheck/or_check.py:4-65](), [uncompyle6/parsers/reducecheck/and_check.py:1-19]()

## Loop Structures

### While Loops

The decompiler distinguishes between standard `while` loops and `while 1` (infinite) loops. The `while1stmt` reducecheck verifies:
- The loop begins with a `SETUP_LOOP` (for Python < 3.8) [uncompyle6/parsers/reducecheck/while1stmt.py:31-31]().
- The end of the loop contains a `JUMP_BACK`, `RETURN_VALUE`, or `RAISE_VARARGS_1` [uncompyle6/parsers/reducecheck/while1stmt.py:20-22]().
- No instructions within the loop body jump outside the loop except via designated break sequences [uncompyle6/parsers/reducecheck/while1stmt.py:40-47]().

Sources: [uncompyle6/parsers/reducecheck/while1stmt.py:4-51](), [uncompyle6/parsers/reducecheck/while1elsestmt.py:1-23]()

### For Loops

For loops are validated via `for_block_check`. This ensures that the `FOR_ITER` instruction and the corresponding `JUMP_BACK` at the end of the block are correctly paired and that the block doesn't prematurely exit to an invalid `COME_FROM` target.

Sources: [uncompyle6/parsers/reducecheck/for_block_check.py:1-72]()

## Exception Handling

### Try/Except and Try/Else

Exception handling involves `SETUP_EXCEPT` and `END_FINALLY` opcodes. The `except_handler` reducecheck ensures that `COME_FROM` instructions at the end of a handler originate from within that specific handler block [uncompyle6/parsers/reducecheck/except_handler.py:17-20]().

The `tryelsestmt` function validates the presence of an `else` block by checking if the `except_handler` contains a jump that skips over the subsequent code (which would be the `else` suite) [uncompyle6/parsers/reducecheck/tryelsestmt.py:5-45]().

```mermaid
flowchart LR
    subgraph "Try Block Structure"
        direction TB
        SETUP["SETUP_EXCEPT"] --> BODY["try_suite"]
        BODY --> POP["POP_BLOCK"]
        POP --> JUMP_ELSE["JUMP_FORWARD (Skip Except)"]
    end
    
    subgraph "Handler Structure"
        direction TB
        HANDLER["except_handler"] --> END_FIN["END_FINALLY"]
    end

    JUMP_ELSE --> ELSE["else_suite"]
    HANDLER --> CF["COME_FROM"]
    ELSE --> CF
```
Sources: [uncompyle6/parsers/reducecheck/except_handler.py:4-20](), [uncompyle6/parsers/reducecheck/tryelsestmt.py:5-45]()

## Async and Await

Support for `async def`, `async for`, and `async with` is implemented by recognizing the `BEFORE_ASYNC_WITH`, `GET_AWAITABLE`, and `GET_AITER` opcodes. These are transformed into `await_expr`, `async_for_stmt`, and `async_with_stmt` AST nodes.

Bytecode examples for these structures can be found in version-specific test files such as `test/bytecode_3.5/03_async_await.pyc` [test/bytecode_3.5/03_async_await.pyc:1-10]().

## Implementation Challenges

### Extended Arguments

Python 3.6+ uses `EXTENDED_ARG` to handle jump offsets larger than 8 bits. This complicates offset calculations in reducecheck functions. The system must account for these when calculating `jmp_target` or comparing `tokens[last].attr` [uncompyle6/parsers/reducecheck/ifelsestmt.py:219-222](). Failure to handle these correctly can lead to "if" statements being misidentified when they flow into large loops [test/simple_source/bug36/01_extended_arg.py:5-9]().

### Python 3.8+ Control Flow

Python 3.8 removed the `SETUP_LOOP`, `SETUP_EXCEPT`, and `SETUP_FINALLY` opcodes, relying instead on an exception table and stack depth analysis. uncompyle6 handles this via version-specific parsers (e.g., `parse38.py`) and specialized reducechecks like `whilestmt38.py`.

Sources: [uncompyle6/parsers/reducecheck/whilestmt38.py:1-41](), [uncompyle6/parsers/reducecheck/ifstmt.py:29-41]()

---

# Page: Complex Data Types

# Complex Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bytecode_1.4/emacs.pyc](test/bytecode_1.4/emacs.pyc)
- [test/bytecode_2.6/06_return_if.pyc](test/bytecode_2.6/06_return_if.pyc)
- [test/bytecode_2.6/07_return_end_if.pyc](test/bytecode_2.6/07_return_end_if.pyc)
- [test/bytecode_2.7/03_map.pyc](test/bytecode_2.7/03_map.pyc)
- [test/bytecode_2.7/03_weird26.pyc](test/bytecode_2.7/03_weird26.pyc)
- [test/bytecode_2.7/05_set_comprehension.pyc](test/bytecode_2.7/05_set_comprehension.pyc)
- [test/bytecode_2.7_run/05_dict_comp.pyc](test/bytecode_2.7_run/05_dict_comp.pyc)
- [test/bytecode_2.7_run/05_long_literals.pyc](test/bytecode_2.7_run/05_long_literals.pyc)
- [test/bytecode_3.0_run/06_listcomp.pyc](test/bytecode_3.0_run/06_listcomp.pyc)
- [test/bytecode_3.1_run/05_dict_comp.pyc](test/bytecode_3.1_run/05_dict_comp.pyc)
- [test/bytecode_3.2/03_weird26.pyc](test/bytecode_3.2/03_weird26.pyc)
- [test/bytecode_3.3/03_weird26.pyc](test/bytecode_3.3/03_weird26.pyc)
- [test/bytecode_3.3/05_set_comprehension.pyc](test/bytecode_3.3/05_set_comprehension.pyc)
- [test/bytecode_3.4/03_map.pyc](test/bytecode_3.4/03_map.pyc)
- [test/bytecode_3.4/03_weird26.pyc](test/bytecode_3.4/03_weird26.pyc)
- [test/bytecode_3.4/05_3x_set_comphension.pyc](test/bytecode_3.4/05_3x_set_comphension.pyc)
- [test/bytecode_3.4/05_set_comprehension.pyc](test/bytecode_3.4/05_set_comprehension.pyc)
- [test/bytecode_3.5/03_weird26.pyc](test/bytecode_3.5/03_weird26.pyc)
- [test/bytecode_3.5/05_set_comprehension.pyc](test/bytecode_3.5/05_set_comprehension.pyc)
- [test/bytecode_3.5/07_if_return_bug.pyc](test/bytecode_3.5/07_if_return_bug.pyc)
- [test/bytecode_3.5_run/05_dict_comp.pyc](test/bytecode_3.5_run/05_dict_comp.pyc)
- [test/bytecode_3.5_run/07_build_map_unpack.pyc](test/bytecode_3.5_run/07_build_map_unpack.pyc)
- [test/bytecode_3.6_run/10_fstring.pyc](test/bytecode_3.6_run/10_fstring.pyc)
- [test/bytecode_3.7_run/05_long_literals.pyc](test/bytecode_3.7_run/05_long_literals.pyc)
- [test/bytecode_3.7_run/06_listcomp.pyc](test/bytecode_3.7_run/06_listcomp.pyc)
- [test/bytecode_3.7_run/10_fstring.pyc](test/bytecode_3.7_run/10_fstring.pyc)
- [test/bytecode_3.8_run/05_long_literals.pyc](test/bytecode_3.8_run/05_long_literals.pyc)
- [test/bytecode_3.8_run/10_fstring.pyc](test/bytecode_3.8_run/10_fstring.pyc)
- [test/simple_source/branching/07_if_return_bug.py](test/simple_source/branching/07_if_return_bug.py)
- [test/simple_source/bug30/06_listcomp.py](test/simple_source/bug30/06_listcomp.py)
- [test/simple_source/bug31/06_listcomp.py](test/simple_source/bug31/06_listcomp.py)
- [test/simple_source/bug35/07_build_map_unpack.py](test/simple_source/bug35/07_build_map_unpack.py)
- [test/simple_source/bug36/10_fstring.py](test/simple_source/bug36/10_fstring.py)
- [test/simple_source/comprehension/05_dict_comp.py](test/simple_source/comprehension/05_dict_comp.py)
- [test/simple_source/comprehension/05_set_comprehension.py](test/simple_source/comprehension/05_set_comprehension.py)
- [test/simple_source/expression/05_long_literals.py](test/simple_source/expression/05_long_literals.py)
- [test/simple_source/looping/07_return_end_if.py](test/simple_source/looping/07_return_end_if.py)
- [test/simple_source/stmts/06_return_if.py](test/simple_source/stmts/06_return_if.py)
- [uncompyle6/semantics/gencomp.py](uncompyle6/semantics/gencomp.py)
- [uncompyle6/semantics/n_actions.py](uncompyle6/semantics/n_actions.py)

</details>



This document details how `uncompyle6` identifies and decompiles Python's complex data types, including sets, dictionaries, f-strings, and various forms of comprehensions. These structures often involve specialized bytecode patterns and implicit function calls that must be reconstructed into readable source code.

## Overview of Complex Data Type Decompilation

Decompiling complex types involves mapping specific opcode sequences (like `BUILD_SET`, `BUILD_MAP`, or `BUILD_STRING`) to high-level Python syntax. For comprehensions, the process is more involved, as it requires "melding" a nested code object's decompilation back into the parent's expression context [uncompyle6/semantics/gencomp.py:31-40]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SET["'A collection of unique items'"]
        NL_DICT["'Key-value pairs'"]
        NL_COMP["'Create a list by iterating'"]
    end

    subgraph "Code Entity Space"
        SCANNER["Scanner (scanners/tok.py)"]
        PARSER["PythonParser (parsers/parse38.py)"]
        WALKER["SourceWalker (semantics/n_actions.py)"]
        COMP_MIXIN["ComprehensionMixin (semantics/gencomp.py)"]
        
        SCANNER -->|"Tokens"| PARSER
        PARSER -->|"SyntaxTree"| WALKER
        WALKER -->|"n_dict, n_set"| COMP_MIXIN
    end

    NL_SET -.-> SCANNER
    NL_DICT -.-> SCANNER
    NL_COMP -.-> SCANNER
```
Sources: [uncompyle6/semantics/n_actions.py:33-42](), [uncompyle6/semantics/gencomp.py:31-40]()

## Sets and Dictionaries

### Dictionary Construction
Dictionaries are typically built using `BUILD_MAP` or, in later Python versions, `BUILD_CONST_KEY_MAP`. For large dictionaries, the decompiler must handle a long sequence of constants without performance degradation [test/simple_source/expression/05_long_literals.py:173-175]().

*   **Action Method**: `n_dict` in `NonterminalActions` handles the recursive preorder traversal of key-value pairs [uncompyle6/semantics/n_actions.py:33-42]().
*   **Literal Handling**: The decompiler ensures that keys are correctly typed (e.g., quoted strings vs. integers) [test/simple_source/expression/05_long_literals.py:151-171]().

### Set Literals
Sets are recognized via the `BUILD_SET` opcode. The decompiler manages set literals by traversing the `set_expr` node and emitting elements separated by commas within braces `{}` [test/simple_source/expression/05_long_literals.py:59-71]().

Sources: [uncompyle6/semantics/n_actions.py:33-42](), [test/simple_source/expression/05_long_literals.py:59-71](), [test/simple_source/expression/05_long_literals.py:151-175]()

## F-Strings (Formatted String Literals)

Introduced in Python 3.6, f-strings are represented in bytecode as a series of expressions followed by a `BUILD_STRING` or `FORMAT_VALUE` opcode [test/bytecode_3.6_run/10_fstring.pyc:2-3]().

The `NonterminalActions` class tracks f-string state using `self.in_format_string` to correctly handle nested braces and escaping [uncompyle6/semantics/n_actions.py:49-50]().

| Feature | Bytecode Implementation | Decompiler Handling |
| :--- | :--- | :--- |
| **Expression** | `FORMAT_VALUE` | Extracts expression and optional format spec |
| **Conversion** | `!r`, `!s`, `!a` flags | Maps numeric flags back to prefix characters |
| **Braces** | `{{` or `}}` | Ensures double braces are used for literal braces in source [test/simple_source/bug36/10_fstring.py:68-70]() |

Sources: [uncompyle6/semantics/n_actions.py:49-50](), [test/simple_source/bug36/10_fstring.py:10-15](), [test/simple_source/bug36/10_fstring.py:68-70]()

## Comprehensions and Generators

Comprehensions (List, Set, Dict) and Generator Expressions are among the most complex structures to decompile because Python (especially 3.x) implements them as implicit nested functions [uncompyle6/semantics/gencomp.py:31-40]().

### The `ComprehensionMixin`
The `ComprehensionMixin` class provides the logic to "inline" these implicit functions back into the calling context.

1.  **`closure_walk`**: Used for Python 3 comprehensions that utilize closures. It extracts the code object, decompiles it, and identifies the `store` (loop variable) and `collection` (iterable) [uncompyle6/semantics/gencomp.py:42-51]().
2.  **`comprehension_walk`**: The primary engine for traversing the AST of the comprehension's internal code object. It identifies `comp_for` and `comp_if` nodes to reconstruct the `for ... in ... if ...` syntax [uncompyle6/semantics/gencomp.py:101-108]().

### Logic Flow for Comprehension Reconstruction

```mermaid
sequenceDiagram
    participant W as SourceWalker
    participant M as ComprehensionMixin
    participant P as Parser
    
    W->>M: n_listcomp(node)
    M->>M: find code object in node
    M->>P: build_ast(code_object_tokens)
    P-->>M: returns internal_AST
    M->>M: identify "comp_iter" (for/if)
    M->>M: identify "comp_body" (yield/append)
    M->>W: write("expr for var in iter")
```
Sources: [uncompyle6/semantics/gencomp.py:101-160](), [uncompyle6/semantics/gencomp.py:186-205]()

### Version-Specific Variations
*   **Python 3.0**: Comprehensions often produce different code using `LOAD_CLOSURE` compared to later versions [test/simple_source/bug30/06_listcomp.py:1-8]().
*   **Python 3.7+**: Optimized "chained" comparisons in list comprehensions require specialized rules like `list_if37` [test/simple_source/bug30/06_listcomp.py:37-41]().
*   **Async**: `generator_exp_async` is handled by checking for `co_flags_is_async` and emitting the `async` keyword [uncompyle6/semantics/gencomp.py:22-23](), [uncompyle6/semantics/gencomp.py:206-207]().

Sources: [uncompyle6/semantics/gencomp.py:42-60](), [uncompyle6/semantics/gencomp.py:101-140](), [test/simple_source/bug30/06_listcomp.py:1-41]()

## Slices and Attributes

Complex expressions involving slices or attributes require careful precedence management to avoid unnecessary or missing parentheses.

*   **Attributes**: Handled by `n_attribute`. If the base is a constant, it may be renamed to `attribute_w_parens` to ensure correct formatting (e.g., `(1).real`) [uncompyle6/semantics/n_actions.py:99-107]().
*   **Slices**: `n_build_slice2` and `n_build_slice3` handle `start:stop` and `start:stop:step` patterns respectively. They set precedence to `NO_PARENTHESIS_EVER` to prevent wrapping the colon-separated values [uncompyle6/semantics/n_actions.py:121-144]().

Sources: [uncompyle6/semantics/n_actions.py:99-107](), [uncompyle6/semantics/n_actions.py:121-144]()

---

# Page: Testing and Verification

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [test/Makefile](test/Makefile)
- [test/stdlib/2.5-exclude.sh](test/stdlib/2.5-exclude.sh)
- [test/stdlib/2.6-exclude.sh](test/stdlib/2.6-exclude.sh)
- [test/stdlib/2.7-exclude.sh](test/stdlib/2.7-exclude.sh)
- [test/stdlib/3.2-exclude.sh](test/stdlib/3.2-exclude.sh)
- [test/stdlib/3.3-exclude.sh](test/stdlib/3.3-exclude.sh)
- [test/stdlib/3.4-exclude.sh](test/stdlib/3.4-exclude.sh)
- [test/stdlib/3.5-exclude.sh](test/stdlib/3.5-exclude.sh)
- [test/stdlib/3.6-exclude.sh](test/stdlib/3.6-exclude.sh)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests.sh](test/stdlib/runtests.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



This document provides a comprehensive overview of the testing and verification system in `uncompyle6`, a cross-version Python bytecode decompiler. The testing framework ensures that decompiled code is syntactically correct, semantically equivalent to the original bytecode, and capable of executing with the same behavior as the original code.

## Overview of the Verification System

The `uncompyle6` testing framework employs several verification methods to ensure the correctness of the decompilation process:

1.  **Syntax Verification**: Checks if the decompiled code is valid Python syntax using `ast.parse` [uncompyle6/main.py:64-72]().
2.  **Runtime Verification**: Executes the decompiled code to verify it runs without errors [test/stdlib/runtests.sh:247-249]().
3.  **Code Comparison**: Compares original bytecode with decompiled code features using the `cmp_code_objects` engine [uncompyle6/verify.py:172-225]().

The system supports testing against multiple Python versions (1.0 through 3.8) and includes extensive test suites using Python's standard library, custom bytecode samples, and unit tests [test/test_pythonlib.py:86-113]().

Sources: [uncompyle6/verify.py:1-150](), [uncompyle6/main.py:64-72](), [test/test_pythonlib.py:1-30]()

## Testing Architecture

The testing architecture consists of several interconnected components that handle different aspects of verification. Test runners execute various test suites against multiple Python versions, with version-specific exclusion lists to handle known limitations.

### Test Runner Interaction

```mermaid
flowchart TD
    subgraph "Input Sources"
        A1["Standard Library Tests (test_*.py)"]
        A2["Bytecode Fixtures (bytecode_X.Y/)"]
        A3["Unit Tests (pytest/)"]
    end

    subgraph "Test Runners"
        B1["test_pythonlib.py"]
        B2["test_pyenvlib.py"]
        B3["runtests.sh"]
    end

    subgraph "Verification Engine"
        C1["main.syntax_check()"]
        C2["verify.cmp_code_objects()"]
        C3["timeout_cmd() / Runtime"]
    end

    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B1
    A3 --> B1

    B1 --> C1
    B1 --> C2
    B2 --> C1
    B3 --> C3
    
    C1 --> D["Result Report"]
    C2 --> D
    C3 --> D
```

Sources: [test/Makefile:1-50](), [test/test_pythonlib.py:66-125](), [test/stdlib/runtests.sh:1-50]()

## Verification Methods

The verification system employs three main methods to ensure that decompiled code is correct. For more technical details, see [Verification Methods](#4.3).

### 1. Syntax Verification
This basic verification checks if the decompiled code is valid Python syntax using `ast.parse()`. It ensures the generated code can be parsed by the Python interpreter [uncompyle6/main.py:64-72]().

### 2. Runtime Verification
Known as `--verify-run`, this method executes the decompiled code using a subprocess to verify it runs without errors. This catches dynamic errors that syntax verification might miss [test/test_pythonlib.py:199-200]().

### 3. Code Object Comparison
The most thorough verification method compares the code objects of the original bytecode and the decompiled code. It checks attributes like `co_consts`, `co_varnames`, and `co_code` to ensure they are equivalent [uncompyle6/verify.py:172-225]().

Sources: [uncompyle6/verify.py:106-157](), [uncompyle6/verify.py:172-210](), [uncompyle6/main.py:64-72]()

## Test Suite Architecture

The test suite is organized into several categories, ranging from unit tests to massive standard library round-trips. For details, see [Test Suite Architecture](#4.1).

*   **Bytecode Fixtures**: Located in directories like `bytecode_3.7/`, these are pre-compiled `.pyc` files used to test decompilation across different versions without needing the specific Python interpreter installed [test/test_pythonlib.py:114-119]().
*   **Pytest Suite**: Modern unit tests for specific decompiler components and grammar coverage [test/Makefile:66-67]().
*   **Simple Source**: Test cases derived from small Python snippets to verify specific language constructs.

Sources: [test/test_pythonlib.py:80-132](), [test/Makefile:24-85]()

## Standard Library Tests

Standard library tests use Python's built-in libraries as test material via a round-trip process: `compile` → `decompile` → `re-run`. For details, see [Standard Library Tests](#4.2).

### Exclusion Framework
Each Python version has exclusion lists (e.g., `3.7-exclude.sh`) specifying tests known to fail due to decompiler limitations, such as complex control flow in `test_pickle.py` [test/stdlib/3.7-exclude.sh:13-15]() or introspection issues in `test_compile.py` [test/stdlib/3.7-exclude.sh:43]().

### Test Execution Flow
```mermaid
flowchart LR
    direction LR
    A["Source (.py)"] -->|"py_compile"| B["Bytecode (.pyc)"]
    B -->|"uncompyle6"| C["Decompiled (.py)"]
    C -->|"python interpreter"| D{"Execution Result"}
    D -->| "Match Original" | E["PASS"]
    D -->| "Crash/Mismatch" | F["FAIL"]
```

Sources: [test/stdlib/runtests.sh:241-253](), [test/stdlib/3.7-exclude.sh:1-30](), [test/test_pyenvlib.py:104-165]()

## Running Tests and Verification

### Command-Line Interface
The `uncompyle6` CLI tool provides direct access to verification modes via the `--verify` flag [uncompyle6/bin/uncompile.py:108-111]():
*   `--verify syntax`: Performs an AST parse check [uncompyle6/bin/uncompile.py:59]().
*   `--verify run`: Compiles and executes the result [uncompyle6/bin/uncompile.py:58]().

### Makefile Targets
The project includes numerous `Makefile` targets for testing different scenarios [test/Makefile:1-11]():
*   `make check`: Runs tests for the current native Python version [test/Makefile:29-30]().
*   `make check-bytecode`: Runs decompilation tests across all supported bytecode versions [test/Makefile:125-132]().

Sources: [test/Makefile:24-85](), [uncompyle6/bin/uncompile.py:83-155]()

## Summary of Verification Errors

When `cmp_code_objects` identifies a mismatch, it raises specific exceptions defined in `verify.py`:

| Exception Class | Description |
| :--- | :--- |
| `CmpErrorConsts` | Mismatch in `co_consts` values [uncompyle6/verify.py:64-75]() |
| `CmpErrorCode` | Mismatch in bytecode instructions at a specific offset [uncompyle6/verify.py:106-126]() |
| `CmpErrorMember` | Mismatch in other members like `co_varnames` or `co_flags` [uncompyle6/verify.py:143-158]() |
| `CmpErrorCodeLen` | The length of the instruction sequence differs [uncompyle6/verify.py:128-141]() |

Sources: [uncompyle6/verify.py:60-158]()

***

**Child Pages:**
*   [Test Suite Architecture](#4.1)
*   [Standard Library Tests](#4.2)
*   [Verification Methods](#4.3)

---

# Page: Test Suite Architecture

# Test Suite Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest/test_deparse.py](pytest/test_deparse.py)
- [pytest/test_fjt.py](pytest/test_fjt.py)
- [pytest/test_grammar.py](pytest/test_grammar.py)
- [pytest/test_pysource.py-notyet](pytest/test_pysource.py-notyet)
- [pytest/test_single_compile.py](pytest/test_single_compile.py)
- [pytest/validate.py](pytest/validate.py)
- [test/add-test.py](test/add-test.py)
- [test/bytecode_2.4_run/04_try_except_else.pyc](test/bytecode_2.4_run/04_try_except_else.pyc)
- [test/bytecode_2.7/03_if_elif.pyc](test/bytecode_2.7/03_if_elif.pyc)
- [test/bytecode_3.8/03_loop_try_break.pyc](test/bytecode_3.8/03_loop_try_break.pyc)
- [test/bytecode_3.8_run/10_async.pyc](test/bytecode_3.8_run/10_async.pyc)
- [test/bytecode_pypy2.7/05_with.pyc](test/bytecode_pypy2.7/05_with.pyc)
- [test/grammar-cover/.gitignore](test/grammar-cover/.gitignore)
- [test/grammar-cover/README.md](test/grammar-cover/README.md)
- [test/grammar-cover/convert.sh](test/grammar-cover/convert.sh)
- [test/grammar-cover/grammar-all.sh](test/grammar-cover/grammar-all.sh)
- [test/grammar-cover/grammar.sh](test/grammar-cover/grammar.sh)
- [test/grammar-cover/run-and-email.sh](test/grammar-cover/run-and-email.sh)
- [test/run-and-email.sh](test/run-and-email.sh)
- [test/simple_source/bug38/03_loop_try_break.py](test/simple_source/bug38/03_loop_try_break.py)
- [test/stdlib/.gitignore](test/stdlib/.gitignore)
- [test/stdlib/run-and-email.sh](test/stdlib/run-and-email.sh)

</details>



The `uncompyle6` test suite is a multi-layered verification system designed to ensure decompilation correctness across Python versions 1.0 through 3.8+. It combines unit tests for core components, integration tests using pre-compiled bytecode fixtures, and automated round-trip verification of the Python standard library.

## Test Suite Overview

The architecture bridges the gap between raw bytecode and high-level source verification through a series of specialized test runners and fixture directories.

### Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Test Runners (Code Entities)"
        PYTEST["pytest/"]
        TEST_PYLIB["test/test_pythonlib.py"]
        TEST_PYENV["test/test_pyenvlib.py"]
        ADD_TEST["test/add-test.py"]
    end

    subgraph "Verification Logic"
        VALIDATE["pytest/validate.py"]
        VERIFY_MOD["uncompyle6/verify.py"]
    end

    subgraph "Test Fixtures (Data)"
        BC_DIRS["test/bytecode_X.Y/"]
        SIMPLE_SRC["test/simple_source/"]
    end

    PYTEST -->|"Uses"| VALIDATE
    TEST_PYLIB -->|"Uses"| BC_DIRS
    TEST_PYENV -->|"Triggers"| VERIFY_MOD
    ADD_TEST -->|"Generates"| BC_DIRS
    VALIDATE -->|"Calls"| VERIFY_MOD
```
Sources: [test/test_pythonlib.py:1-41](), [pytest/validate.py:114-128](), [test/add-test.py:32-50]()

## Core Test Components

### 1. Pytest Suite
Located in the `pytest/` directory, these tests focus on specific internal mechanics such as grammar integrity, scanner accuracy, and deparser mapping.

*   **`test_grammar.py`**: Validates the consistency of the Earley parser grammar. It checks for unused RHS rules, duplicate rules, and ensures that all scanner tokens are accounted for in the grammar [pytest/test_grammar.py:7-20]().
*   **`test_fjt.py`**: Specifically tests the `Scanner.find_jump_targets()` method to ensure control flow structures (like `if-then`, `for-loop`, `try-except`) are correctly identified from bytecode offsets [pytest/test_fjt.py:22-43]().
*   **`test_deparse.py`**: Verifies the `SourceWalker`'s ability to map source code fragments back to bytecode offsets using `code_deparse` [pytest/test_deparse.py:31-33]().
*   **`validate.py`**: A utility module used by other tests to perform round-trip validation: compile source → decompile → compile again → compare bytecode [pytest/validate.py:120-130]().

Sources: [pytest/test_grammar.py:7-20](), [pytest/test_fjt.py:22-43](), [pytest/test_deparse.py:31-33](), [pytest/validate.py:114-130]()

### 2. Bytecode Fixtures (`bytecode_X.Y/`)
The `test/` directory contains version-specific subdirectories (e.g., `bytecode_2.7/`, `bytecode_3.8/`) containing `.pyc` files.
*   **Purpose**: These allow testing decompilation of code from a specific Python version even when running the test suite on a different Python version.
*   **`bytecode_X.Y_run/`**: Contains bytecode that is expected to not only decompile but also execute successfully [test/add-test.py:14-18]().

Sources: [test/add-test.py:32-41](), [test/test_pythonlib.py:85-126]()

### 3. `add-test.py` Utility
This utility automates the creation of new bytecode tests. It takes a Python source file, compiles it using the current interpreter, and moves the resulting `.pyc` into the appropriate `bytecode_X.Y` directory [test/add-test.py:32-47](). It then runs `uncompyle6` on the new file to ensure immediate baseline success [test/add-test.py:49-50]().

Sources: [test/add-test.py:1-50]()

## Grammar Coverage System

To ensure that every rule in the complex Spark-based grammar is exercised, the project uses a grammar coverage tool.

```mermaid
flowchart LR
    subgraph "Coverage Pipeline"
        G_SH["grammar.sh"] -->|"Calls"| MAKE["make grammar-coverage-X.Y"]
        MAKE -->|"Generates"| COVER[".cover file"]
        COVER -->|"Analyzed by"| SPARK["spark-parser-coverage"]
        SPARK -->|"Output"| TXT["grammar-X.Y.txt"]
    end
```
Sources: [test/grammar-cover/grammar.sh:23-43]()

*   **`grammar.sh`**: Orchestrates the coverage run for a specific version, managing `pyenv` switching and environment setup [test/grammar-cover/grammar.sh:15-34]().
*   **`spark-parser-coverage`**: A tool that analyzes the execution frequency of grammar rules during a test run, helping developers identify "dead" rules or untested language constructs [test/grammar-cover/grammar.sh:43]().

Sources: [test/grammar-cover/grammar.sh:1-45](), [test/grammar-cover/grammar-all.sh:1-3]()

## Automated Multi-Version Testing

The project uses shell scripts to iterate through multiple Python versions managed by `pyenv`.

### `run-and-email.sh` Implementation
This script is used for long-running batch tests, such as decompiling the entire standard library of multiple Python versions.

| Feature | Implementation Detail |
| :--- | :--- |
| **Environment** | Uses `pyenv local $VERSION` to switch interpreters [test/run-and-email.sh:90-95](). |
| **Test Target** | Primarily runs `test_pyenvlib.py` or `runtests.sh` [test/run-and-email.sh:36-40](). |
| **Throttling** | Uses `MAX_TESTS` to limit the number of files processed per version to prevent infinite hangs [test/run-and-email.sh:53-86](). |
| **Reporting** | Captures stdout/stderr to a log and emails the results upon completion [test/run-and-email.sh:112-121](). |

Sources: [test/run-and-email.sh:49-123](), [test/stdlib/run-and-email.sh:50-85]()

## Data Flow: Validation Logic

The `validate_uncompyle` function in `pytest/validate.py` demonstrates the internal data flow used to verify correctness.

```mermaid
sequenceDiagram
    participant S as Source Text
    participant CO1 as Original CodeObject
    participant UC6 as uncompyle6 (deparse)
    participant CO2 as New CodeObject
    participant VAL as are_code_objects_equal

    S->>CO1: compile(text, mode)
    CO1->>UC6: code_deparse(CO1)
    UC6->>S: uncompyled_text
    S->>CO2: compile(uncompyled_text)
    CO2->>VAL: compare CO1 vs CO2
    VAL->>VAL: are_instructions_equal()
    Note over VAL: Checks opname, opcode, arg, offset
```
Sources: [pytest/validate.py:65-93](), [pytest/validate.py:120-130]()

Verification ignores specific metadata that naturally changes during a round-trip, such as:
*   Memory addresses of nested code objects [pytest/validate.py:83-87]().
*   Specific line number increments (if the logic remains identical) [pytest/validate.py:89-90]().

Sources: [pytest/validate.py:65-93](), [pytest/validate.py:106-111]()

---

# Page: Standard Library Tests

# Standard Library Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [test/Makefile](test/Makefile)
- [test/stdlib/2.5-exclude.sh](test/stdlib/2.5-exclude.sh)
- [test/stdlib/2.6-exclude.sh](test/stdlib/2.6-exclude.sh)
- [test/stdlib/2.7-exclude.sh](test/stdlib/2.7-exclude.sh)
- [test/stdlib/3.2-exclude.sh](test/stdlib/3.2-exclude.sh)
- [test/stdlib/3.3-exclude.sh](test/stdlib/3.3-exclude.sh)
- [test/stdlib/3.4-exclude.sh](test/stdlib/3.4-exclude.sh)
- [test/stdlib/3.5-exclude.sh](test/stdlib/3.5-exclude.sh)
- [test/stdlib/3.6-exclude.sh](test/stdlib/3.6-exclude.sh)
- [test/stdlib/3.7-exclude.sh](test/stdlib/3.7-exclude.sh)
- [test/stdlib/3.8-exclude.sh](test/stdlib/3.8-exclude.sh)
- [test/stdlib/runtests.sh](test/stdlib/runtests.sh)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



Standard Library Tests in `uncompyle6` provide a rigorous and comprehensive way to verify the decompiler's ability to handle real-world Python code across multiple Python versions. By decompiling and testing modules from Python's standard library, these tests ensure that `uncompyle6` can successfully process a wide range of language features, coding patterns, and bytecode variations.

For information about other testing approaches in `uncompyle6`, see [Test Suite Architecture](4.1) and [Verification Methods](4.3).

## Test Purpose and Coverage

The Standard Library Tests serve several critical functions in the `uncompyle6` testing ecosystem:

1.  **Real-world Code Testing**: Python's standard library represents production-quality code using diverse language features.
2.  **Cross-version Validation**: Tests run against standard libraries from Python 2.4 through 3.8.
3.  **Comprehensive Coverage**: Standard libraries contain thousands of modules exercising nearly all Python language constructs.
4.  **Regression Detection**: Changes to the decompiler can be validated against a stable test corpus.

### Logic Flow: Natural Language to Code Entities
This diagram maps the conceptual testing stages to the specific scripts and functions that implement them.

```mermaid
flowchart TD
    subgraph "Test Input Sources"
        STDLIB["Python Standard Library Modules (.py/.pyc)"]
        BYTECODE["Specific Bytecode Tests in bytecode_X.Y/"]
        CUSTOM["Custom Test Cases"]
    end
    
    subgraph "Decompilation Process"
        UNCOMPYLE["uncompyle6/main.py: decompile_file()"]
        VERIFY["uncompyle6/verify.py: cmp_code_objects()"]
    end
    
    subgraph "Verification Methods"
        SYNTAX["main.py: syntax_check()"]
        RUN["runtests.sh: timeout_cmd()"]
        COMPARE["verify.py: code_equal()"]
    end
    
    STDLIB --> UNCOMPYLE
    BYTECODE --> UNCOMPYLE
    CUSTOM --> UNCOMPYLE
    
    UNCOMPYLE --> VERIFY
    VERIFY --> SYNTAX
    VERIFY --> RUN
    VERIFY --> COMPARE
    
    SYNTAX --> RESULTS["Test Results"]
    RUN --> RESULTS
    COMPARE --> RESULTS
```
Sources: [test/stdlib/runtests.sh:1-268](), [test/Makefile:1-138](), [uncompyle6/verify.py:35-36](), [uncompyle6/main.py:64-72](), [uncompyle6/main.py:205-220]()

## Test Framework Organization

The Standard Library Tests are organized around several key components:

```mermaid
graph TD
    subgraph "Test Organization"
        RUNTESTS["runtests.sh<br>(Main test driver)"]
        EXCLUDE["Version-specific exclude files<br>(e.g., 3.7-exclude.sh)"]
        PYENVLIB["test_pyenvlib.py<br>(pyenv library testing)"]
        PYTHONLIB["test_pythonlib.py<br>(generic library testing)"]
        MAKE["Makefile targets<br>(orchestration)"]
    end
    
    RUNTESTS --> EXCLUDE
    RUNTESTS --> DECOMPILE["Decompile standard library files"]
    
    PYENVLIB --> PYENV["Test against pyenv Python installations"]
    PYTHONLIB --> BYTECODE["Test against bytecode files"]
    
    MAKE --> RUNTESTS
    MAKE --> PYENVLIB
    MAKE --> PYTHONLIB
    
    EXCLUDE --> SKIP["Skip problematic tests"]
    SKIP --> DECOMPILE
    
    DECOMPILE --> VERIFY["Verify decompiled code"]
    PYENV --> VERIFY
    BYTECODE --> VERIFY
```
Sources: [test/stdlib/runtests.sh:68-138](), [test/test_pythonlib.py:66-125](), [test/test_pyenvlib.py:68-101]()

### Key Components:

| Component | Description | Location |
|-----------|-------------|----------|
| `runtests.sh` | Main bash script for running standard library tests via round-trip verification. | `test/stdlib/runtests.sh` |
| Version exclude files | Bash scripts that populate `SKIP_TESTS` arrays for specific Python versions. | `test/stdlib/*.sh` |
| `test_pyenvlib.py` | Script for testing against `pyenv` Python installations. | `test/test_pyenvlib.py` |
| `test_pythonlib.py` | Script for testing against generic Python libraries and version-specific bytecode directories. | `test/test_pythonlib.py` |
| `test/Makefile` | Orchestrates the testing process via targets like `check-3.7` or `check-bytecode`. | `test/Makefile` |

## Test Workflow

The Standard Library Tests follow a well-defined workflow, primarily implemented in `runtests.sh`:

1.  **Environment Setup**: Determine the Python version using `pyenv local` [test/stdlib/runtests.sh:30-32]().
2.  **Exclusion Loading**: Source the version-specific exclude script (e.g., `2.7-exclude.sh`) [test/stdlib/runtests.sh:79-81]().
3.  **Library Preparation**: Copy the standard library from the `pyenv` version path to a temporary test directory [test/stdlib/runtests.sh:166-171]().
4.  **Round-Trip Execution**:
    *   Verify the original test file runs successfully [test/stdlib/runtests.sh:221-224]().
    *   Compile the source to `.pyc` using `compile-file.py` [test/stdlib/runtests.sh:241]().
    *   Decompile the `.pyc` back to `.py` using the `uncompyle6` binary [test/stdlib/runtests.sh:244]().
    *   Run the decompiled source and check for exit code 0 using `timeout_cmd` [test/stdlib/runtests.sh:248-249]().

Sources: [test/stdlib/runtests.sh:179-267](), [uncompyle6/main.py:189-203]()

## Running Standard Library Tests

### Using Makefile Targets

The `test/Makefile` defines targets for automated testing across versions. For example, `check-3.7` runs `test_pythonlib.py` with `--bytecode-3.7-run` and `--verify-run` flags [test/Makefile:70-73]().

### Configuration Options

Several environment variables can be set to control `runtests.sh`:

| Variable | Purpose | Default |
|----------|---------|---------|
| `BATCH` | Run in non-interactive mode (influences `SKIP_TESTS`) | `0` [test/stdlib/runtests.sh:7]() |
| `PYTHON` | Python interpreter or `pytest` command | `python` [test/stdlib/runtests.sh:5]() |
| `STOP_ONERROR` | Terminate the test suite immediately upon failure | `1` [test/stdlib/runtests.sh:46]() |
| `DECOMPILER` | Path to the `uncompyle6` executable | `../../bin/uncompyle6` [test/stdlib/runtests.sh:146]() |
| `timeout` | Maximum execution time in seconds for a single test | `15` [test/stdlib/runtests.sh:48]() |

Sources: [test/stdlib/runtests.sh:5-199]()

## Exclude Lists and Test Selection

Exclude lists (e.g., `3.7-exclude.sh`) are used to skip tests that are known to fail for reasons unrelated to decompilation accuracy or that take too long to run.

### Exclusion Categories
*   **Self-failing**: Tests that fail on their own before decompilation [test/stdlib/3.7-exclude.sh:31-33]().
*   **Timeouts**: Tests exceeding the 15-second limit, such as `test_datetime.py` [test/stdlib/3.7-exclude.sh:50]().
*   **Introspection**: Tests like `test_dis.py` that rely on specific line numbers or `co_consts` order [test/stdlib/3.7-exclude.sh:43-55]().
*   **Environment Specific**: Tests requiring specific installations (e.g., `test_curses.py`) [test/stdlib/3.7-exclude.sh:48]().

Sources: [test/stdlib/3.7-exclude.sh:1-145](), [test/stdlib/3.6-exclude.sh:1-180]()

## Implementation of pyenvlib and pythonlib

### test_pyenvlib.py
This runner targets the full standard library of various Python implementations (CPython, PyPy) installed via `pyenv`. It defines `test_options` mapping versions to their library paths [test/test_pyenvlib.py:68-101](). The `do_tests` function uses `main.main` to process batches of files, often truncating the list to a `max_files` limit (default 200) to keep execution times reasonable [test/test_pyenvlib.py:141-158]().

### test_pythonlib.py
This is a more generic runner used for checking "known-good" libraries (`ok_lib2.7/`) and version-specific bytecode directories (`bytecode_3.5/`) [test/test_pythonlib.py:66-125](). It supports flags like `--verify-run` (execute decompiled code) and `--syntax-verify` (only check `ast.parse`) [test/test_pythonlib.py:247-249]().

### Code Mapping: Test Runner Components
This diagram shows how the test runners interact with the core `uncompyle6` API.

```mermaid
classDiagram
    class test_pyenvlib {
        +do_tests()
        +test_options
    }
    class test_pythonlib {
        +do_tests()
        +test_options
    }
    class uncompyle6_main {
        +main()
        +decompile_file()
        +syntax_check()
    }
    class uncompyle6_verify {
        +cmp_code_objects()
        +code_equal()
    }

    test_pyenvlib ..> uncompyle6_main : calls main()
    test_pythonlib ..> uncompyle6_main : calls main()
    uncompyle6_main ..> uncompyle6_verify : calls cmp_code_objects()
```
Sources: [test/test_pyenvlib.py:34](), [test/test_pythonlib.py:43](), [uncompyle6/main.py:370-413](), [uncompyle6/verify.py:172-231]()

## Summary

Standard library testing in `uncompyle6` ensures cross-version stability by performing round-trip verification (Compile -> Decompile -> Execute). The framework leverages `pyenv` for version management and maintains extensive exclusion lists to filter out non-deterministic or environment-sensitive tests.

Sources: [test/stdlib/runtests.sh:1-268](), [test/Makefile:1-138](), [test/test_pythonlib.py:1-319](), [test/test_pyenvlib.py:1-249]()

---

# Page: Verification Methods

# Verification Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [pytest/validate.py](pytest/validate.py)
- [test/Makefile](test/Makefile)
- [test/bytecode_2.6/04_withas.pyc](test/bytecode_2.6/04_withas.pyc)
- [test/bytecode_2.7/04_withas.pyc](test/bytecode_2.7/04_withas.pyc)
- [test/bytecode_3.0/04_withas.pyc](test/bytecode_3.0/04_withas.pyc)
- [test/bytecode_3.1/04_withas.pyc](test/bytecode_3.1/04_withas.pyc)
- [test/bytecode_3.6/04_withas.pyc](test/bytecode_3.6/04_withas.pyc)
- [test/bytecode_3.7/04_withas.pyc](test/bytecode_3.7/04_withas.pyc)
- [test/simple_source/stmts/04_withas.py](test/simple_source/stmts/04_withas.py)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/check_ast.py](uncompyle6/semantics/check_ast.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



Verification in `uncompyle6` ensures that decompiled output is not only syntactically valid but semantically equivalent to the original bytecode. The system employs a tiered approach ranging from simple syntax checks to deep structural comparison of bytecode instructions.

## Overview of Verification Methods

The decompiler provides three primary verification modes, typically controlled via CLI flags or programmatic arguments in `uncompyle6.main.decompile` [uncompyle6/main.py:75-93]().

| Method | Level | Implementation | Purpose |
|:---|:---|:---|:---|
| **Syntax Verification** | Weak | `ast.parse()` | Ensures the output is valid Python code. |
| **Run Verification** | Medium | `subprocess` execution | Ensures the code executes without immediate runtime errors. |
| **Bytecode Comparison** | Strong | `uncompyle6.verify.cmp_code_objects` | Ensures semantic equivalence by comparing recompiled bytecode. |

```mermaid
graph TD
    subgraph "Verification Flow"
    A["Decompiled Source"] --> B{"Verification Level"}
    B -- "--syntax-verify" --> C["ast.parse Check"]
    B -- "--verify-run" --> D["Execution Check"]
    B -- "--verify" --> E["Bytecode Comparison Engine"]
    end

    subgraph "Code Entities"
    C --> C1["uncompyle6.main.syntax_check"]
    D --> D1["uncompyle6.main.main"]
    E --> E1["uncompyle6.verify.cmp_code_objects"]
    end
```
Sources: [uncompyle6/main.py:64-72](), [uncompyle6/verify.py:172-185](), [uncompyle6/bin/uncompile.py:108-111]()

## Weak Verification: Syntax Check

Syntax verification is the baseline check. It validates that the decompiler's `SourceWalker` has produced a string that the current Python interpreter's parser can accept [uncompyle6/main.py:64-72]().

*   **Implementation**: Uses the standard `ast.parse()` function.
*   **Trigger**: CLI flag `--syntax-verify` [uncompyle6/bin/uncompile.py:59]().
*   **Limitation**: It does not catch logic errors or semantic shifts; it only catches "broken" code that won't load.

Sources: [uncompyle6/main.py:64-72](), [uncompyle6/bin/uncompile.py:59]()

## Verify-Run Mode

This mode attempts to run the decompiled code. It is particularly useful for verifying that control flow and imports are preserved well enough for the script to initialize [uncompyle6/bin/uncompile.py:58]().

*   **Implementation**: The code is written to a temporary file and executed.
*   **Validation**: Success is determined by a zero exit code from the Python process.
*   **Usage in Tests**: The `test_pythonlib.py` script uses `--verify-run` to validate standard library decompilation across versions [test/test_pythonlib.py:117-119]().

Sources: [uncompyle6/bin/uncompile.py:58](), [test/test_pythonlib.py:117-119]()

## Strong Verification: Bytecode Comparison

The most robust verification method involves recompiling the decompiled source and comparing the resulting code object against the original. This is handled by the `cmp_code_objects` engine in `verify.py` [uncompyle6/verify.py:172-216]().

### The `cmp_code_objects` Engine

This function performs a recursive comparison of two code objects. It inspects nearly all attributes of the `code` type while allowing for specific differences that occur during the compile-decompile-recompile cycle.

#### Ignored Members
To avoid false negatives, certain metadata is ignored during comparison [uncompyle6/verify.py:163-169]():
*   `co_filename`: Path to the source file.
*   `co_firstlineno`: The starting line number.
*   `co_lnotab`: The line number table (which often changes due to formatting).
*   `co_stacksize`: May vary slightly depending on compiler optimization.

#### Comparison Logic
1.  **Constants (`co_consts`)**: Recursively compares all constants. If a constant is itself a code object (e.g., a nested function), `cmp_code_objects` is called recursively [uncompyle6/verify.py:246-260]().
2.  **Instructions (`co_code`)**: Uses a `Scanner` to tokenize the bytecode into `ScannerToken` objects for comparison [uncompyle6/verify.py:225-235]().
3.  **Exception Handling**: If a mismatch is found, specific error classes like `CmpErrorCode` or `CmpErrorConsts` are raised to provide detailed debugging info, including offsets and token values [uncompyle6/verify.py:60-157]().

```mermaid
sequenceDiagram
    participant V as verify.py
    participant S as Scanner
    participant CO1 as Original CodeObj
    participant CO2 as Recompiled CodeObj

    V->>CO1: Extract co_code
    V->>CO2: Extract co_code
    V->>S: get_scanner(version, is_pypy)
    S-->>V: scanner instance
    V->>S: Tokenize(CO1)
    S-->>V: tokens1
    V->>S: Tokenize(CO2)
    S-->>V: tokens2
    loop For each token
        V->>V: Compare opname, arg, and offset
        Note over V: Raise CmpErrorCode on mismatch
    end
```
Sources: [uncompyle6/verify.py:109-126](), [uncompyle6/verify.py:172-235](), [uncompyle6/verify.py:246-260]()

## Integration in Testing Frameworks

Verification is integrated into the core testing utilities to automate regression testing across Python versions.

### `test_pythonlib.py` and `test_pyenvlib.py`
These scripts are the workhorses of the verification suite. They allow for mass decompilation and verification of entire Python libraries [test/test_pythonlib.py:5-28]().
*   **`do_tests`**: This function in `test_pythonlib.py` coordinates the compilation, decompilation, and verification of file lists [test/test_pythonlib.py:154-220]().
*   **Makefile Integration**: The `test/Makefile` provides targets like `check-3.7` which run `test_pythonlib.py` with both `--verify-run` and `--syntax-verify` [test/Makefile:71-73]().

### `pytest` Validation Engine
In the `pytest` directory, `validate.py` provides `are_code_objects_equal`, which uses `xdis.Bytecode` to perform a more flexible instruction-level comparison [pytest/validate.py:96-111]().
*   **Instruction Normalization**: `are_instructions_equal` ignores differences in code object addresses (pointers) and line numbers while strictly checking `opname`, `opcode`, and `arg` [pytest/validate.py:65-93]().

Sources: [test/test_pythonlib.py:154-220](), [test/Makefile:71-73](), [pytest/validate.py:65-111]()

## Specialized AST Checking

Beyond bytecode, the system includes a `checker` in `uncompyle6/semantics/check_ast.py` that inspects the internal AST for structural anomalies [uncompyle6/semantics/check_ast.py:12-36]().

*   **Loop Validation**: It tracks `in_loop` status to ensure `continue` and `break` statements are not placed outside of loop structures (which would cause a `SyntaxError` upon recompilation) [uncompyle6/semantics/check_ast.py:15-34]().
*   **Augmented Assignment**: Checks for improper augmented assignments (e.g., `+=` on boolean expressions) [uncompyle6/semantics/check_ast.py:21-28]().

Sources: [uncompyle6/semantics/check_ast.py:12-36]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.travis.yml](.travis.yml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/merge-for-2.4.sh](admin-tools/merge-for-2.4.sh)
- [admin-tools/merge-for-3.0.sh](admin-tools/merge-for-3.0.sh)
- [admin-tools/merge-for-3.3.sh](admin-tools/merge-for-3.3.sh)
- [admin-tools/merge-for-3.6.sh](admin-tools/merge-for-3.6.sh)
- [admin-tools/pyenv-3.0-3.2-versions](admin-tools/pyenv-3.0-3.2-versions)
- [admin-tools/pyenv-3.6-3.10-versions](admin-tools/pyenv-3.6-3.10-versions)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-2.4.sh](admin-tools/setup-python-2.4.sh)
- [admin-tools/setup-python-3.0.sh](admin-tools/setup-python-3.0.sh)
- [admin-tools/setup-python-3.3.sh](admin-tools/setup-python-3.3.sh)
- [admin-tools/setup-python-3.6.sh](admin-tools/setup-python-3.6.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page provides information for developers interested in contributing to `uncompyle6`, a cross-version Python bytecode decompiler. It covers setting up a development environment, bug reporting guidelines, CI/CD pipelines, and the complex multi-branch strategy required to support Python versions from 1.0 to 3.8+.

## Multi-Branch Strategy

Because of the vast differences in Python syntax and packaging (e.g., the shift from `easy_install` to `poetry` and `pip`), `uncompyle6` maintains several active branches. Developers must ensure they are working on the branch corresponding to the Python version they are using to *run* the decompiler.

| Branch | Python Version Range (Running) | Packaging Method |
| :--- | :--- | :--- |
| `master` | 3.11 and up | `poetry`, `pyproject.toml` |
| `python-3.6-to-3.10` | 3.6 through 3.10 | `setup.py`, `requirements.txt` |
| `python-3.3-to-3.5` | 3.3 through 3.5 | `setup.py` |
| `python-3.0-to-3.2` | 3.0 through 3.2 | `setup.py` |
| `python-2.4-to-2.7` | 2.4 through 2.7 | `setup.py`, `easy_install` legacy |

Sources: [README.rst:85-98](), [setup.py:11-25](), [pyproject.toml:43-46]()

For details on managing these environments, see [Python Environment Management](#5.3).

## Setting Up for Development

To contribute, clone the repository and install the package in editable mode. Note that dependencies like `xdis` and `spark-parser` are strictly versioned to ensure parsing stability.

```bash
# Example for master branch (Python 3.11+)
git clone https://github.com/rocky/python-uncompyle6.git
cd python-uncompyle6
pip install -e .
pip install -r requirements-dev.txt
```

Sources: [README.rst:142-143](), [.travis.yml:15-19](), [pyproject.toml:12-16]()

## Code Entity Space: Repository & Tooling

The following diagram bridges natural language concepts to specific code entities and scripts used during development.

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["uncompyle6.bin.uncompile:main_bin"]
        TOKEN["uncompyle6.bin.pydisassemble:main"]
    end

    subgraph "Development Tools (admin-tools/)"
        SETUP["setup-master.sh"]
        MERGE["merge-for-3.3.sh"]
        DIST["make-dist-newest.sh"]
        VERS["pyenv-versions"]
    end

    subgraph "Configuration"
        PYPROJ["pyproject.toml"]
        SETUP_PY["setup.py"]
        VERS_FILE["uncompyle6/version.py"]
    end

    CLI --- PYPROJ
    SETUP --- VERS
    DIST --- VERS_FILE
    MERGE --- SETUP_PY
```

Sources: [pyproject.toml:61-63](), [uncompyle6/version.py:17](), [admin-tools/setup-master.sh:1-20](), [admin-tools/merge-for-3.3.sh:1-5]()

## Bug Reporting

The project maintains a high bar for bug reports due to the inherent complexity of decompilation. A "good" bug report must be narrowed to a minimal reproducible example (typically under 30 lines of code).

**Key Requirements:**
- **Minimal Bytecode:** Attach a `.pyc` or a hex dump of the specific bytecode causing the failure.
- **Environment:** Specify the version of `uncompyle6` and `xdis` used.
- **Verification:** Confirm the bytecode is valid using `pydisasm -F extended`.

For the full protocol on narrowing issues and the hand-decompilation fallback, see [Bug Reporting](#5.1).

Sources: [HOW-TO-REPORT-A-BUG.md:68-78](), [.github/ISSUE_TEMPLATE/bug-report.md:10-22]()

## CI/CD Pipeline

The project utilizes multiple CI providers to ensure cross-platform and cross-version compatibility.

- **GitHub Actions:** Handles the primary matrix for Ubuntu, macOS, and Windows.
- **CircleCI:** Focuses on modern Python versions (e.g., 3.13) and runs intensive standard library tests.
- **Travis CI:** Historically used for testing Python 3.6 through 3.8.

### Pipeline Flow

```mermaid
flowchart LR
    subgraph "CI Providers"
        GHA["GitHub Actions<br>(ubuntu.yml)"]
        CCI["CircleCI<br>(config.yml)"]
        TRA["TravisCI<br>(.travis.yml)"]
    end

    subgraph "Verification Steps"
        LINT["Flake8/Lint"]
        CHECK["make check"]
        STDLIB["runtests.sh (stdlib)"]
    end

    GHA --> CHECK
    CCI --> STDLIB
    TRA --> LINT
    CHECK -->|"test_[p-z]*.py"| STDLIB
```

Sources: [.github/workflows/ubuntu.yml:1-30](), [.circleci/config.yml:18-20](), [.travis.yml:7-13](), [.circleci/config.yml:68-69]()

For details on the distribution scripts and version-specific wheel generation, see [CI/CD Pipeline](#5.2).

## Python Environment Management

Managing multiple Python versions is handled via `pyenv` and a suite of synchronization scripts in `admin-tools/`.

- **Branch Sync:** Scripts like `merge-for-3.6.sh` help propagate fixes across the version-specific branches.
- **Dependency Tracking:** Development versions of `xdis` and `spark-parser` are often required and managed via `checkout_common.sh`.

Sources: [admin-tools/setup-python-3.3.sh:9-20](), [admin-tools/checkout_common.sh:1-10](), [admin-tools/merge-for-3.6.sh:1-5]()

For a deep dive into the environment setup and branch merging strategy, see [Python Environment Management](#5.3).

---

# Page: Bug Reporting

# Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page explains how to effectively report bugs in the uncompyle6 decompiler. It covers what constitutes a valid bug, how to prepare a useful bug report, verification methods, and expectations around bug fixes. For information about setting up development environments, see [Python Environment Management](#5.3), and for information about the automated testing infrastructure, see [CI/CD Pipeline](#5.2).

## Bug Reporting and Processing Workflow

Below is a visualization of how bugs are reported, verified, and eventually fixed in the uncompyle6 project:

```mermaid
flowchart TD
    BUG["Bug Encountered"] --> VERIFY["Verify It's Actually a Bug"]
    VERIFY --> NARROW["Narrow Down the Issue"]
    NARROW --> REPORT["Create GitHub Issue"]
    REPORT --> REVIEW["Maintainer Review"]
    REVIEW --> PRIORITIZE["Bug Prioritization"]
    PRIORITIZE --> SPONSOR["Sponsored Issue"] 
    PRIORITIZE --> STANDARD["Standard Issue"]
    SPONSOR --> FAST["Expedited Fix"]
    STANDARD --> WAIT["Wait in Queue"]
    FAST --> FIX["Bug Fix"]
    WAIT --> FIX
    FIX --> RELEASE["Release"]

    classDef process rect,stroke-width:2px;
    class BUG,VERIFY,NARROW,REPORT,REVIEW,PRIORITIZE,SPONSOR,STANDARD,FAST,WAIT,FIX,RELEASE process;
```

Sources: [HOW-TO-REPORT-A-BUG.md:34-67](), [.github/ISSUE_TEMPLATE/bug-report.md:1-44]()

## Ethics and Important Considerations

Uncompyle6 is a decompilation tool that should be used ethically and legally:

- Do not use the tool for unethical or illegal purposes [HOW-TO-REPORT-A-BUG.md:29-30]()
- Do not solicit help for potentially illegal activities [HOW-TO-REPORT-A-BUG.md:30-31]()
- Be aware that the bug tracker is public - there is no confidentiality [HOW-TO-REPORT-A-BUG.md:32-33]()
- You may be asked about the ownership of the bytecode you're attempting to decompile [HOW-TO-REPORT-A-BUG.md:33-34]()
- Suspicious issues may be labeled as questionable [HOW-TO-REPORT-A-BUG.md:34-35]()

The project already has a large backlog of known bugs, and bugs are addressed based on:
1. Ease of fixing [HOW-TO-REPORT-A-BUG.md:22-23]()
2. Community benefit [HOW-TO-REPORT-A-BUG.md:46-47]()
3. Project sponsorship [HOW-TO-REPORT-A-BUG.md:42-43]()
4. Overall impact [HOW-TO-REPORT-A-BUG.md:46-47]()

Sources: [HOW-TO-REPORT-A-BUG.md:28-45](), [HOW-TO-REPORT-A-BUG.md:215-236]()

## Is It Really a Bug?

Before reporting an issue, it's important to verify that you're dealing with a genuine bug. Common misconceptions include:

### Bytecode Verification

Uncompyle6 doesn't handle:
- Obfuscated code [HOW-TO-REPORT-A-BUG.md:70-71]()
- Python release candidates [HOW-TO-REPORT-A-BUG.md:71-72]()
- Python versions 3.9 and up [HOW-TO-REPORT-A-BUG.md:72-73]()

You can verify if your bytecode is valid by disassembling it using either:
- Python's built-in `dis` module [HOW-TO-REPORT-A-BUG.md:75-76]()
- The `pydisasm` tool from the `xdis` package (with `-F extended` for more detail) [HOW-TO-REPORT-A-BUG.md:76-78]()

```mermaid
flowchart LR
    PYC["Python Bytecode (.pyc/.pyo)"] --> CHECK["Validate with\ndisassembler"]
    CHECK --> VALID{"Valid?"}
    VALID -->|"Yes"| DECOMPILE["Try uncompyle6"]
    VALID -->|"No"| INVALID["Not a bug -\nInvalid bytecode"]
    DECOMPILE --> SUCCESS{"Successful?"}
    SUCCESS -->|"No"| REPORT["Report bug"]
    SUCCESS -->|"Yes"| EQUIVALENT{"Output\nequivalent?"}
    EQUIVALENT -->|"No"| CHECK_SEM["Check semantic\nequivalence"]
    EQUIVALENT -->|"Yes"| WORKING["Working correctly"]
    CHECK_SEM --> SEM_EQUIV{"Semantically\nequivalent?"}
    SEM_EQUIV -->|"Yes"| WORKING
    SEM_EQUIV -->|"No"| REPORT
```

Sources: [HOW-TO-REPORT-A-BUG.md:68-78]()

### Semantic Equivalence vs. Exact Source Code

The Python compiler removes information deemed unnecessary, such as:
- Redundant parentheses [HOW-TO-REPORT-A-BUG.md:82-84]()
- Spacing around operators [HOW-TO-REPORT-A-BUG.md:84-85]()
- Certain optimization cases (e.g., `if True:` blocks are collapsed) [HOW-TO-REPORT-A-BUG.md:100-101]()

Therefore, decompiled code may not match the original source code exactly, but if it's semantically equivalent (produces the same behavior), this is not a bug. [HOW-TO-REPORT-A-BUG.md:85-87]()

Examples of equivalent transformations:
- Nested `if` statements may be combined into a single `if` with logical operators [HOW-TO-REPORT-A-BUG.md:102-103]()
- `if`/`else if` chains may use different syntactic forms [HOW-TO-REPORT-A-BUG.md:103-104]()
- Unreachable code (e.g., under `if False:`) may be eliminated entirely [HOW-TO-REPORT-A-BUG.md:104-105]()

Sources: [HOW-TO-REPORT-A-BUG.md:79-142]()

## What to Include in a Bug Report

### Minimum Requirements

A complete bug report should include:

| Required Item | Description |
|--------------|-------------|
| Python Bytecode | The `.pyc` or `.pyo` file that fails to decompile [HOW-TO-REPORT-A-BUG.md:144-145]() |
| Source Code | Original Python source if available [HOW-TO-REPORT-A-BUG.md:145-146]() |
| Command Line | How you ran uncompyle6 [HOW-TO-REPORT-A-BUG.md:146-147]() |
| Error Output | Complete console output including error messages [HOW-TO-REPORT-A-BUG.md:147-148]() |

Do not use download services requiring registration. GitHub issue attachments or gists are preferred. [.github/ISSUE_TEMPLATE/bug-report.md:49-50]()

Sources: [HOW-TO-REPORT-A-BUG.md:144-156](), [.github/ISSUE_TEMPLATE/bug-report.md:75-102]()

### Additional Helpful Information

Including the following details makes debugging more efficient:

| Additional Item | Description |
|----------------|-------------|
| Uncompyle6 Version | Output from `uncompyle6 --version` or `pip show uncompyle6` [.github/ISSUE_TEMPLATE/bug-report.md:104]() |
| Xdis Version | Output from `pydisasm --version` or `pip show xdis` [.github/ISSUE_TEMPLATE/bug-report.md:105]() |
| Python Interpreter Version | Version used to create the bytecode [.github/ISSUE_TEMPLATE/bug-report.md:106-107]() |
| Operating System | OS and version you're running uncompyle6 on [.github/ISSUE_TEMPLATE/bug-report.md:108]() |
| Attempts Made | What you've already tried to resolve the issue [HOW-TO-REPORT-A-BUG.md:160-161]() |

Sources: [HOW-TO-REPORT-A-BUG.md:158-169](), [.github/ISSUE_TEMPLATE/bug-report.md:110-119]()

### When You Don't Have Source Code

If you don't have the original source code (common in reverse engineering scenarios):

1. Use `pydisasm` from the `xdis` package to get a full disassembly [HOW-TO-REPORT-A-BUG.md:172-173]()
2. Attempt to hand-decompile the problematic sections [HOW-TO-REPORT-A-BUG.md:173-174]()
3. Consider [sponsoring](https://github.com/sponsors/rocky) the project for assistance with complex cases [HOW-TO-REPORT-A-BUG.md:174-175]()

Note that hand-decompilation services for complex cases may require payment, with a $100 fee just to look at the bytecode. [HOW-TO-REPORT-A-BUG.md:23-24]()

Sources: [HOW-TO-REPORT-A-BUG.md:171-181]()

## Narrowing Down the Problem

Narrowing down issues is crucial for effective bug reporting. The following process helps isolate the root cause:

```mermaid
flowchart TD
    START["Complete Program"] --> MODULE["Identify Problematic Module"]
    MODULE --> FUNCTION["Isolate to Specific Function"]
    FUNCTION --> SNIPPET["Create Minimal Code Snippet"]
    SNIPPET --> CHECK["Does it still fail?"]
    CHECK -->|"Yes"| REPORT["Report with Minimal Example"]
    CHECK -->|"No"| EXPAND["Incrementally Add Back Code\nUntil Failure Occurs"]
    EXPAND --> REPORT
    
    MODULE --> VERSION["Try Different Python Versions"]
    VERSION -->|"Some work,\nsome fail"| COMPARE["Document Version Differences"]
    COMPARE --> REPORT
```

Guidelines for narrowing down issues:

1. Submit one bug report per file/module [HOW-TO-REPORT-A-BUG.md:183-184]()
2. Remove functions/classes that decompile correctly [HOW-TO-REPORT-A-BUG.md:184-185]()
3. Find the boundary between what decompiles and what doesn't [HOW-TO-REPORT-A-BUG.md:185-186]()
4. Try decompiling on different Python versions to check if it's version-specific [HOW-TO-REPORT-A-BUG.md:186-187]()

Sources: [HOW-TO-REPORT-A-BUG.md:182-198]()

## Testing and Verification Methods

Uncompyle6 includes a comprehensive testing framework that can help verify if your issue is a known bug or reproduce the issue in a controlled environment:

```mermaid
flowchart LR
    SOURCE["Original Source\nCode"] --> COMPILE["Python\nCompiler"]
    COMPILE -->|".pyc file"| UNCOMPYLE["uncompyle6"]
    UNCOMPYLE -->|"Decompiled\nSource"| COMPARE["Verification"]
    SOURCE -->|"Compare"| COMPARE
    
    subgraph "Verification Methods"
        SYNTAX["Syntax Check\n(--syntax-verify)"]
        SEMANTIC["Semantic Equivalence\n(--verify-run)"]
        RECOMPILE["Recompile & Compare"]
    end
    
    COMPARE --- SYNTAX
    COMPARE --- SEMANTIC
    COMPARE --- RECOMPILE
```

When reporting a bug, you can include which verification methods you've tried:

1. **Syntax verification**: `uncompyle6 --syntax-verify file.pyc`
2. **Runtime verification**: `uncompyle6 --verify-run file.pyc`
3. **Test against similar bytecode**: Use test files in `test/bytecode_X.Y/` directory

The project uses these methods in its own testing, as shown in the Makefile targets:

| Test Type | Description |
|-----------|-------------|
| `check-bytecode-X.Y` | Tests decompilation for Python version X.Y |
| `check-short` | Runs a quick subset of tests |
| `check` | Runs standard tests for the current Python version |
| `grammar-coverage-X.Y` | Tests grammar coverage for Python X.Y |

Sources: [admin-tools/check-2.4-2.7-versions.sh:26-27](), [admin-tools/check-3.0-3.2-versions.sh:25-26](), [admin-tools/check-3.3-3.5-versions.sh:25-26](), [admin-tools/check-3.6-3.10-versions.sh:25-26](), [admin-tools/check-newest-versions.sh:24-25]()

## Bug Processing and Timeline

Bug fixing in uncompyle6 follows this general process:

1. Bug reports are reviewed by maintainers [HOW-TO-REPORT-A-BUG.md:62-63]()
2. Prioritization occurs based on:
   - Difficulty to fix [HOW-TO-REPORT-A-BUG.md:22-23]()
   - Community benefit [HOW-TO-REPORT-A-BUG.md:46-47]()
   - Whether you're a project sponsor [HOW-TO-REPORT-A-BUG.md:42-43]()
   - Overall impact [HOW-TO-REPORT-A-BUG.md:46-47]()
3. Fixes may take significant time (weeks, months, or even years) [HOW-TO-REPORT-A-BUG.md:27-28]()
4. Fixed bugs are released in new versions

Project sponsorship can influence prioritization. [HOW-TO-REPORT-A-BUG.md:42-43]() General queries about installation or basic usage should be directed to platforms like StackOverflow or ChatGPT rather than the issue tracker. [HOW-TO-REPORT-A-BUG.md:48-49]()

Sources: [HOW-TO-REPORT-A-BUG.md:47-67](), [.github/ISSUE_TEMPLATE/bug-report.md:27-40]()

## Decompilation Process and Common Bug Sources

Understanding where bugs occur in the decompilation pipeline can help you report issues more effectively:

```mermaid
flowchart LR
    PYC["Python Bytecode File"] --> SCANNER["Scanner\n(scanners.*)"]
    SCANNER -->|"Tokens"| PARSER["Parser\n(parsers.*)"]
    PARSER -->|"Abstract Syntax Tree"| WALKER["SourceWalker\n(semantics.*)"]
    WALKER --> SOURCE["Python Source Code"]
    
    BUG1["Bug: Tokenization\nError"] --> SCANNER
    BUG2["Bug: Parsing\nError"] --> PARSER
    BUG3["Bug: Source Generation\nError"] --> WALKER
```

Common sources of bugs include:

1. **Scanner issues**: Problems tokenizing bytecode for specific Python versions
2. **Parser errors**: Grammar rules that don't match all bytecode patterns
3. **Source generation issues**: Errors in translating AST back to valid Python code
4. **Cross-version compatibility**: Differences in bytecode between Python versions

When reporting a bug, knowing which component likely has the issue helps maintainers track it down faster.

Sources: [HOW-TO-REPORT-A-BUG.md:52-67]()

## Command Line Options for Debugging

The uncompyle6 command line offers several options useful for debugging and reporting issues:

| Option | Description |
|--------|-------------|
| `--asm` | Show assembler-level representation |
| `--tree` | Show parse tree |
| `--grammar` | Show parsing grammar |
| `--verify` | Verify decompilation with different methods |
| `--syntax-verify` | Check only syntax validity |
| `--verify-run` | Compile and run the decompiled code |
| `--linemaps` | Generate line number correspondences |

Example command to help with debugging:
```
uncompyle6 --asm --tree problematic_file.pyc
```

This will show both the disassembled bytecode and the parse tree, which can help pinpoint where the decompilation process is failing.

Sources: [HOW-TO-REPORT-A-BUG.md:146-147]()

## Summary

Effective bug reporting is crucial for improving uncompyle6. By following these guidelines, you'll help maintainers understand, prioritize, and fix issues more efficiently:

1. Verify it's actually a bug (not invalid bytecode or semantic equivalence) [HOW-TO-REPORT-A-BUG.md:68-142]()
2. Include all required information (bytecode, source if available, command used, error output) [HOW-TO-REPORT-A-BUG.md:144-156]()
3. Narrow down the problem to the smallest reproducible example [HOW-TO-REPORT-A-BUG.md:182-198]()
4. Use verification methods to confirm and clarify the issue
5. Be patient - bug fixes may take time depending on complexity and prioritization [HOW-TO-REPORT-A-BUG.md:27-28]()

Remember that uncompyle6 is a complex project dealing with multiple Python versions, and the maintainers balance bug fixes with new feature development based on available resources. [HOW-TO-REPORT-A-BUG.md:52-56]()

Sources: [HOW-TO-REPORT-A-BUG.md:215-236](), [.github/ISSUE_TEMPLATE/bug-report.md:41-53]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/bytecode_2.7/03_if_elif.pyc](test/bytecode_2.7/03_if_elif.pyc)
- [test/grammar-cover/README.md](test/grammar-cover/README.md)
- [test/grammar-cover/grammar-all.sh](test/grammar-cover/grammar-all.sh)
- [test/grammar-cover/grammar.sh](test/grammar-cover/grammar.sh)
- [test/run-and-email.sh](test/run-and-email.sh)
- [test/stdlib/run-and-email.sh](test/stdlib/run-and-email.sh)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the uncompyle6 project. It covers the automated testing, build, and deployment processes that ensure code quality across the multiple Python versions that uncompyle6 supports. For information about managing Python environments for development, see [Python Environment Management](#5.3).

## Overview

The uncompyle6 project uses multiple CI platforms to test code across different operating systems and Python versions. This approach is especially important given that uncompyle6 aims to support a wide range of Python versions, from 1.x to 3.x.

```mermaid
flowchart TD
    subgraph "Code Changes"
        PR["Pull Request"]
        PUSH["Push to Branch"]
    end
    
    subgraph "CI Platforms"
        TRAVIS["Travis CI"]
        CIRCLE["CircleCI"]
        GITHUB["GitHub Actions"]
    end
    
    subgraph "Test Environments"
        PY36["Python 3.6"]
        PY37["Python 3.7"]
        PY38["Python 3.8"]
        PY313["Python 3.13"]
        PY314["Python 3.14"]
        UBUNTU["Ubuntu"]
        MAC["macOS"]
        WIN["Windows"]
    end
    
    subgraph "Outcomes"
        SUCCESS["Success"]
        FAILURE["Failure"]
    end
    
    PR --> TRAVIS
    PR --> CIRCLE
    PR --> GITHUB
    PUSH --> TRAVIS
    PUSH --> CIRCLE
    PUSH --> GITHUB
    
    TRAVIS --> PY36
    TRAVIS --> PY37
    TRAVIS --> PY38
    
    CIRCLE --> PY313
    
    GITHUB --> UBUNTU
    GITHUB --> MAC
    GITHUB --> WIN
    
    PY36 --> SUCCESS
    PY36 --> FAILURE
    PY37 --> SUCCESS
    PY37 --> FAILURE
    PY38 --> SUCCESS
    PY38 --> FAILURE
    PY313 --> SUCCESS
    PY313 --> FAILURE
    PY314 --> SUCCESS
    PY314 --> FAILURE
    UBUNTU --> SUCCESS
    UBUNTU --> FAILURE
    MAC --> SUCCESS
    MAC --> FAILURE
    WIN --> SUCCESS
    WIN --> FAILURE
```

Sources: [.travis.yml](), [.circleci/config.yml](), [.github/workflows/ubuntu.yml](), [.github/workflows/windows.yml](), [.github/workflows/macos.yml]()

## CI Platforms

### Travis CI

Travis CI is configured to test the codebase against Python 3.6, 3.7, and 3.8.
The `install` step uses `pip install -e .` to install the package in editable mode and `pip install -r requirements-dev.txt` for development dependencies [.travis.yml:18-19](). The `script` step executes `python ./setup.py develop && COMPILE='--compile' make check` to run the tests [.travis.yml:22]().

| Configuration Element | Description |
|----------------------|-------------|
| Python Versions | 3.6, 3.7, 3.8 |
| Installation | Installs dependencies via `pip install -e .` and `pip install -r requirements-dev.txt` |
| Test Command | `python ./setup.py develop && COMPILE='--compile' make check` |
| Branch Exclusions | Excludes `data-driven-pytest` branch [.travis.yml:26-27]() |

Sources: [.travis.yml]()

### CircleCI

CircleCI runs a more specialized set of tests, focusing on Python 3.13 and particularly the standard library tests. The `build` job runs in a `cimg/python:3.13` Docker image [.circleci/config.yml:19](). Dependencies are installed using `pip install --user -e git+https://github.com/rocky/python-xdis.git#egg=xdis` for `xdis` and `pip install --user -e .` for `uncompyle6` itself, followed by `pip install --user -r requirements-dev.txt` [.circleci/config.yml:45-50](). The tests include `make check-3.6` and `bash ./runtests.sh 'test_[p-z]*.py'` for standard library tests [.circleci/config.yml:68-69]().

| Configuration Element | Description |
|----------------------|-------------|
| Python Version | 3.13 |
| Docker Image | `cimg/python:3.13` [.circleci/config.yml:19]() |
| Installation | Installs dependencies via `pip install --user -e .` and `pip install --user -r requirements-dev.txt` [.circleci/config.yml:45-50]() |
| Test Commands | `pip install -e . && make check-3.6` and `cd ./test/stdlib && bash ./runtests.sh 'test_[p-z]*.py'` [.circleci/config.yml:68-69]() |
| Resource Class | Large (more CPU and RAM resources) [.circleci/config.yml:81]() |

Sources: [.circleci/config.yml]()

### GitHub Actions

GitHub Actions provides cross-platform testing capabilities. The workflows use `actions/checkout@v6` to check out the repository and `actions/setup-python@v6` to set up the specified Python version [.github/workflows/ubuntu.yml:16-19](). Dependencies are installed via `pip install -e .` and `pip install -r requirements-dev.txt` [.github/workflows/ubuntu.yml:24-27](). The tests are run using `make check` [.github/workflows/ubuntu.yml:29-30]().

| Workflow File | OS | Python Version | Test Command |
|---------------|----|--------------------|-------------|
| ubuntu.yml | Ubuntu | 3.14 | `make check` [.github/workflows/ubuntu.yml:29-30]() |
| windows.yml | Windows | 3.14 | `make check` [.github/workflows/windows.yml:29-30]() |
| macos.yml | macOS | 3.14 | `make check` [.github/workflows/macos.yml:29-30]() |

Sources: [.github/workflows/ubuntu.yml](), [.github/workflows/windows.yml](), [.github/workflows/macos.yml]()

## Branch Strategy

The uncompyle6 project uses a branch strategy that accommodates different Python versions. This approach allows the codebase to maintain compatibility across various Python versions while still moving forward with development. The `master` branch is intended for Python 3.11 and up, while other branches like `python-3.6-to-3.10`, `python-3.3-to-3.5`, `python-3.0-to-3.2`, and `python-2.4-to-2.7` cater to older Python versions [README.rst:88-97]().

```mermaid
flowchart TD
    MASTER["master
    (Python 3.11+)"]
    
    PY36_310["python-3.6-to-3.10
    (Python 3.6-3.10)"]
    
    PY33_35["python-3.3-to-3.5
    (Python 3.3-3.5)"]
    
    PY30_32["python-3.0-to-3.2
    (Python 3.0-3.2)"]
    
    PY24_27["python-2.4-to-2.7
    (Python 2.4-2.7)"]
    
    MASTER --> PY36_310
    PY36_310 --> PY33_35
    PY33_35 --> PY30_32
    PY30_32 --> PY24_27
    
    subgraph "Branch Merge Tools"
        MERGE_NEWEST["admin-tools/merge-for-newest.sh"]
        MERGE36["admin-tools/merge-for-3.6-3.10.sh"]
        MERGE33["admin-tools/merge-for-3.3-3.5.sh"]
        MERGE30["admin-tools/merge-for-3.0-3.2.sh"]
        MERGE24["admin-tools/merge-for-2.4-2.7.sh"]
    end
    
    MERGE_NEWEST -.-> MASTER
    MERGE36 -.-> PY36_310
    MERGE33 -.-> PY33_35
    MERGE30 -.-> PY30_32
    MERGE24 -.-> PY24_27
    
    subgraph "Setup Scripts"
        SETUP_NEWEST["admin-tools/pyenv-newest-versions"]
        SETUP_36_310["admin-tools/pyenv-3.6-3.10-versions"]
        SETUP_33_35["admin-tools/pyenv-3.3-3.5-versions"]
        SETUP_30_32["admin-tools/pyenv-3.0-3.2-versions"]
        SETUP_24_27["admin-tools/pyenv-2.4-2.7-versions"]
    end
    
    SETUP_NEWEST -.-> MASTER
    SETUP_36_310 -.-> PY36_310
    SETUP_33_35 -.-> PY33_35
    SETUP_30_32 -.-> PY30_32
    SETUP_24_27 -.-> PY24_27
```

Sources: [README.rst:88-97](), [admin-tools/pyenv-newest-versions](), [admin-tools/pyenv-versions](), [admin-tools/merge-for-X.Y.sh (conceptual)]()

Each branch has dedicated setup scripts that configure the appropriate Python environment and dependencies. Merge scripts facilitate code propagation between branches while maintaining version-specific compatibility. For example, `test/run-and-email.sh` and `test/stdlib/run-and-email.sh` use `pyenv-older-versions` or `pyenv-newer-versions` based on the current git branch to set up the correct Python environment for testing [test/run-and-email.sh:27-33](), [test/stdlib/run-and-email.sh:26-33]().

## Testing Strategy

The uncompyle6 project employs a comprehensive testing strategy to ensure code quality across all supported Python versions. The `make check` command is the primary testing mechanism, running the project's test suite. For specific Python version ranges, dedicated scripts like `admin-tools/check-2.4-2.7-versions.sh` set up the appropriate environments and run the tests. The `COMPILE='--compile'` environment variable is often used during testing to ensure bytecode compilation is part of the test process [test/run-and-email.sh:98]().

```mermaid
flowchart TD
    subgraph "Testing Process"
        INSTALL["Install Dependencies"]
        DEVELOP["Setup Development Mode"]
        MAKE_CHECK["make check"]
        STDLIB_TEST["Standard Library Tests"]
    end
    
    subgraph "Version-Specific Testing"
        CHECK_24_27["admin-tools/check-2.4-2.7-versions.sh"]
        CHECK_30_32["admin-tools/check-3.0-3.2-versions.sh"]
        CHECK_33_35["admin-tools/check-3.3-3.5-versions.sh"]
        CHECK_36_310["admin-tools/check-3.6-3.10-versions.sh"]
        CHECK_NEWEST["admin-tools/check-newest-versions.sh"]
    end
    
    INSTALL --> DEVELOP --> MAKE_CHECK --> STDLIB_TEST
    
    subgraph "Test Environment Variables"
        COMPILE_VAR["COMPILE='--compile'"]
    end
    
    COMPILE_VAR --> MAKE_CHECK
    
    CHECK_24_27 -- "For Python 2.4-2.7" --> INSTALL
    CHECK_30_32 -- "For Python 3.0-3.2" --> INSTALL
    CHECK_33_35 -- "For Python 3.3-3.5" --> INSTALL
    CHECK_36_310 -- "For Python 3.6-3.10" --> INSTALL
    CHECK_NEWEST -- "For Python 3.11+" --> INSTALL
```

Sources: [.travis.yml](), [.circleci/config.yml](), [.github/workflows/ubuntu.yml](), [admin-tools/check-2.4-2.7-versions.sh](), [admin-tools/check-3.0-3.2-versions.sh](), [admin-tools/check-3.3-3.5-versions.sh](), [admin-tools/check-3.6-3.10-versions.sh](), [admin-tools/check-newest-versions.sh](), [test/run-and-email.sh:98]()

The `make check` command is the primary testing mechanism, running the project's test suite. For specific Python version ranges, dedicated scripts like `check-2.4-2.7-versions.sh` set up the appropriate environments and run the tests.

## Package Building and Distribution

The project has dedicated scripts for building distribution packages for different Python version ranges. These scripts ensure that the correct Python environment is used and that the packages are built with the appropriate metadata.

```mermaid
flowchart TD
    subgraph "Package Building Scripts"
        DIST_NEWEST["admin-tools/make-dist-newest.sh"]
        DIST_36_310["admin-tools/make-dist-3.6-3.10.sh"]
        DIST_33_35["admin-tools/make-dist-3.3-3.5.sh"]
        DIST_30_32["admin-tools/make-dist-3.0-3.2.sh"]
        DIST_24_27["admin-tools/make-dist-2.4-2.7.sh"]
    end
    
    subgraph "Build Commands"
        BDIST_EGG["python setup.py bdist_egg"]
        BDIST_WHEEL["python setup.py bdist_wheel"]
        SDIST["python setup.py sdist"]
    end
    
    DIST_NEWEST --> BDIST_EGG
    DIST_NEWEST --> BDIST_WHEEL
    DIST_NEWEST --> SDIST
    
    DIST_36_310 --> BDIST_EGG
    DIST_36_310 --> BDIST_WHEEL
    DIST_36_310 --> SDIST
    
    DIST_33_35 --> BDIST_EGG
    DIST_33_35 --> BDIST_WHEEL
    DIST_33_35 --> SDIST
    
    DIST_30_32 --> BDIST_EGG
    DIST_30_32 --> BDIST_WHEEL
    DIST_30_32 --> SDIST
    
    DIST_24_27 --> BDIST_EGG
    DIST_24_27 --> BDIST_WHEEL
    
    subgraph "Distribution Artifacts"
        EGG["*.egg files"]
        WHEEL["*.whl files"]
        TARBALL["*.tar.gz files"]
    end
    
    BDIST_EGG --> EGG
    BDIST_WHEEL --> WHEEL
    SDIST --> TARBALL
```

Sources: [admin-tools/make-dist-newest.sh](), [admin-tools/make-dist-3.6-3.10.sh](), [admin-tools/make-dist-3.3-3.5.sh](), [admin-tools/make-dist-3.0-3.2.sh](), [admin-tools/make-dist-2.4-2.7.sh]()

For each Python version range, the appropriate script:
1. Sets up the correct Python environment.
2. Builds egg files (`bdist_egg`).
3. Builds wheel files (`bdist_wheel`).
4. For most versions, creates a source distribution (`sdist`).

Each distribution package is properly tagged with the appropriate Python version compatibility information. The `setup.py` script includes checks to ensure that the installation medium is compatible with the Python version being used, directing users to specific tarballs for older Python versions [setup.py:11-25]().

## Code Quality Tools

The project uses several tools to maintain code quality:

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| pre-commit | Runs checks before commits | [.pre-commit-config.yaml]() |
| black | Code formatting | [.pre-commit-config.yaml]() |
| isort | Import sorting | [.pre-commit-config.yaml]() |
| flake8 | Linting | [setup.cfg]() |

Sources: [.pre-commit-config.yaml](), [setup.cfg]()

The pre-commit hooks ensure that code meets quality standards before it's committed to the repository:
- `check-merge-conflict`: Prevents merge conflicts from being committed
- `debug-statements`: Catches debugging statements
- `end-of-file-fixer`: Ensures files end with a newline
- `isort`: Sorts Python imports
- `black`: Formats Python code

## Version Management

Package versioning is managed through dynamic version attribution in the build system. The `pyproject.toml` file specifies that the `version` attribute should be read from `uncompyle6.version.__version__` [pyproject.toml:66](). The `uncompyle6/version.py` file defines `__version__` [uncompyle6/version.py:17]().

```toml
[tool.setuptools.dynamic]
version = {attr = "uncompyle6.version.__version__"}
```

This approach allows the package version to be defined in the code and automatically used during the build process.

Sources: [pyproject.toml](), [uncompyle6/version.py]()

## CI/CD Workflow Integration

```mermaid
flowchart TD
    DEV["Developer
    Environment"] --> COMMIT["Commit Changes"]
    
    COMMIT --> PRECOMMIT["Pre-commit Hooks
    (black, isort, etc.)"]
    
    PRECOMMIT --> PUSH["Push to GitHub"]
    
    PUSH --> PR["Pull Request"]
    PUSH --> DIRECT["Direct Push
    (to branch)"]
    
    PR --> CI["CI Systems
    (Travis, CircleCI, GitHub Actions)"]
    DIRECT --> CI
    
    CI --> TESTS["Run Tests"]
    
    TESTS --> RESULTS{"Tests Pass?"}
    
    RESULTS -- "Yes" --> MERGE["Merge Changes"]
    RESULTS -- "No" --> FIX["Fix Issues"]
    
    FIX --> COMMIT
    
    MERGE --> RELEASE["Release Process"]
    
    RELEASE --> BUILD["Build Packages
    (make-dist-*.sh scripts)"]
    
    BUILD --> PUBLISH["Publish to PyPI"]
```

Sources: [.travis.yml](), [.circleci/config.yml](), [.github/workflows/ubuntu.yml](), [admin-tools/make-dist-newest.sh](), [.pre-commit-config.yaml]()

This diagram illustrates the complete CI/CD workflow from code change to release:
1. Developer makes changes and commits them.
2. Pre-commit hooks check code quality.
3. Changes are pushed to GitHub.
4. CI systems run tests on multiple platforms and Python versions.
5. If tests pass, changes can be merged.
6. For releases, packages are built for different Python versions.
7. Packages are published to PyPI.

## Summary

The uncompyle6 CI/CD pipeline is designed to ensure code quality across a diverse range of Python versions and platforms. By utilizing multiple CI platforms and version-specific testing strategies, the project maintains compatibility with Python versions spanning more than two decades.

The branch strategy, with separate branches for different Python version ranges, allows for tailored development and testing while still enabling code propagation between branches. The specialized build scripts ensure that packages are correctly built and tagged for each supported Python version.

---

# Page: Python Environment Management

# Python Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ChangeLog-spell-corrected.diff](ChangeLog-spell-corrected.diff)
- [HOW-TO-REPORT-A-BUG.md](HOW-TO-REPORT-A-BUG.md)
- [admin-tools/check-2.4-2.7-versions.sh](admin-tools/check-2.4-2.7-versions.sh)
- [admin-tools/check-3.0-3.2-versions.sh](admin-tools/check-3.0-3.2-versions.sh)
- [admin-tools/check-3.3-3.5-versions.sh](admin-tools/check-3.3-3.5-versions.sh)
- [admin-tools/check-3.6-3.10-versions.sh](admin-tools/check-3.6-3.10-versions.sh)
- [admin-tools/check-newest-versions.sh](admin-tools/check-newest-versions.sh)
- [admin-tools/checkout_common.sh](admin-tools/checkout_common.sh)
- [admin-tools/make-dist-3.6-3.10.sh](admin-tools/make-dist-3.6-3.10.sh)
- [admin-tools/merge-for-2.4.sh](admin-tools/merge-for-2.4.sh)
- [admin-tools/merge-for-3.0.sh](admin-tools/merge-for-3.0.sh)
- [admin-tools/merge-for-3.3.sh](admin-tools/merge-for-3.3.sh)
- [admin-tools/merge-for-3.6.sh](admin-tools/merge-for-3.6.sh)
- [admin-tools/pyenv-3.0-3.2-versions](admin-tools/pyenv-3.0-3.2-versions)
- [admin-tools/pyenv-3.6-3.10-versions](admin-tools/pyenv-3.6-3.10-versions)
- [admin-tools/pyenv-versions](admin-tools/pyenv-versions)
- [admin-tools/setup-master.sh](admin-tools/setup-master.sh)
- [admin-tools/setup-python-2.4.sh](admin-tools/setup-python-2.4.sh)
- [admin-tools/setup-python-3.0.sh](admin-tools/setup-python-3.0.sh)
- [admin-tools/setup-python-3.3.sh](admin-tools/setup-python-3.3.sh)
- [admin-tools/setup-python-3.6.sh](admin-tools/setup-python-3.6.sh)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page documents how to manage multiple Python environments for development and testing with uncompyle6. Due to uncompyle6's purpose as a cross-version Python bytecode decompiler, it requires testing with many different Python versions (2.4 through 3.13). This document explains how to set up and manage these environments properly for development and testing.

For information about the Continuous Integration setup, see [CI/CD Pipeline](#5.2).

## Environment Management Overview

Uncompyle6 uses pyenv to manage multiple Python environments. This enables:

1. Testing against multiple Python versions
2. Branch-specific development environments
3. Version-specific test exclusion and handling
4. Cross-version functionality verification

```mermaid
flowchart TD
    subgraph "Core Branches"
        M["master branch 
        (Python 3.6+)"]
        B1["python-3.3-to-3.5 branch"]
        B2["python-3.0-to-3.2 branch"]
        B3["python-2.4-to-2.7 branch"]
    end

    subgraph "Environment Management"
        P["pyenv"]
        S1["setup scripts
        admin-tools/setup-*.sh"]
        S2["test exclusion files
        test/stdlib/*-exclude.sh"]
        S3["version runners
        admin-tools/check-*-versions.sh"]
    end

    subgraph "Testing Infrastructure"
        T1["test/stdlib/runtests.sh"]
        T2["Python Standard Library Tests"]
        T3["version-specific test excludes"]
    end

    M <--> P
    B1 <--> P
    B2 <--> P
B3 <--> P

    P --> S1
    P --> S3

    S1 --> T1
    S2 --> T3
    S3 --> T1

    T1 --> T2
    T3 --> T2
```

Sources: [admin-tools/setup-master.sh](), [admin-tools/check-newest-versions.sh](), [admin-tools/pyenv-versions]()

## Setting Up pyenv

Uncompyle6 relies on pyenv to manage multiple Python versions. Here's how it's used in the project:

1.  **Installation**: pyenv should be installed and available in your PATH
2.  **Version Selection**: Different branches require different Python versions
3.  **Local Version**: `.python-version` files control the active Python version

### Required Python Versions

Different branches of uncompyle6 target different Python version ranges:

| Branch | Required Python Versions |
|--------|--------------------------|
| master | 3.6+, pypy3.6+, pyston |
| python-3.6-to-3.10 | 3.6 |
| python-3.3-to-3.5 | 3.3 |
| python-3.0-to-3.2 | 3.0, 3.1, 3.2 |
| python-2.4-to-2.7 | 2.4, 2.5, 2.6, 2.7 |

For the master branch, the project maintains a list of recommended versions to install, which currently includes Python 3.13 as the latest target:

```
3.6.15 pypy3.6-7.3.1 3.7.16 pypy3.7-7.3.9 pypy3.8-7.3.10 pyston-2.3.5 3.8.18 3.9.19 3.10.14 3.11.9 3.12.4 3.13.0
```

Sources: [admin-tools/pyenv-versions](), [admin-tools/setup-master.sh:3]()

## Branch and Version Management

Uncompyle6's codebase is organized into multiple branches, each targeting a specific range of Python versions. This approach helps manage incompatibilities between Python versions.

```mermaid
graph TB
    subgraph "Branch Structure"
        M["master
        (Python 3.6+ up to 3.13)"]
        B1["python-3.6-to-3.10"]
        B2["python-3.3-to-3.5"]
        B3["python-3.0-to-3.2"]
        B4["python-2.4-to-2.7"]
    end

    subgraph "Dependencies"
        D1["python-spark"]
        D2["python-xdis"]
    end

    subgraph "Setup Scripts"
        S1["setup-master.sh"]
        S2["setup-python-3.6.sh"]
        S3["setup-python-3.3.sh"]
        S4["setup-python-3.0.sh"]
        S5["setup-python-2.4.sh"]
    end

    M --- S1
    B1 --- S2
    B2 --- S3
    B3 --- S4
    B4 --- S5

    S1 --> D1
    S1 --> D2
    S2 --> D1
    S2 --> D2
    S3 --> D1
    S3 --> D2
    S4 --> D1
    S4 --> D2
    S5 --> D1
    S5 --> D2

    B2 -.-> B1
    B3 -.-> B2
    B4 -.-> B3
```

Sources: [admin-tools/setup-master.sh](), [admin-tools/setup-python-3.6.sh](), [admin-tools/setup-python-3.3.sh](), [admin-tools/setup-python-3.0.sh](), [admin-tools/setup-python-2.4.sh]()

### Setup Scripts

The project includes several scripts to simplify setting up development environments:

-   `admin-tools/setup-master.sh`: Sets up environment for the master branch, targeting Python 3.13 [admin-tools/setup-master.sh:3]()
-   `admin-tools/setup-python-3.6.sh`: Sets up for Python 3.6-3.10
-   `admin-tools/setup-python-3.3.sh`: Sets up for Python 3.3-3.5
-   `admin-tools/setup-python-3.0.sh`: Sets up for Python 3.0-3.2
-   `admin-tools/setup-python-2.4.sh`: Sets up for Python 2.4-2.7

Each script:
1.  Sets the appropriate `PYTHON_VERSION` variable [admin-tools/setup-master.sh:3](), [admin-tools/setup-python-3.3.sh:9](), [admin-tools/setup-python-2.4.sh:10](), [admin-tools/setup-python-3.0.sh:9]()
2.  Uses `pyenv local` to activate the specified Python version [admin-tools/setup-python-3.3.sh:10]()
3.  Checks out the correct branch for `uncompyle6` and its dependencies (`python-spark`, `python-xdis`) using `setup_version` and `checkout_finish` functions from `checkout_common.sh` [admin-tools/setup-master.sh:18-20](), [admin-tools/setup-python-3.3.sh:18-20]()

To use these scripts, they must be sourced rather than executed directly:

```bash
. ./admin-tools/setup-master.sh
```

This is enforced by a check at the beginning of each script [admin-tools/setup-master.sh:4-8]().

Sources: [admin-tools/setup-master.sh:1-8](), [admin-tools/checkout_common.sh](), [admin-tools/setup-python-3.3.sh:1-7](), [admin-tools/setup-python-2.4.sh:1-8](), [admin-tools/setup-python-3.0.sh:1-7]()

## Testing with Multiple Python Versions

Uncompyle6 includes an extensive testing infrastructure designed to verify decompilation works across Python versions.

```mermaid
flowchart TD
    subgraph "Test Setup"
        P["pyenv local <version>"]
        S["Copy Standard Library Tests"]
        E["Load Version Exclusions"]
    end

    subgraph "Test Execution"
        C["Compile Test Files"]
        D["Decompile .pyc Files"]
        R["Run Decompiled Tests"]
        V["Verify Results"]
    end

    subgraph "Version-specific Handling"
        EX["*-exclude.sh Files"]
        TV["Test Version Detection
        PYVERSION=${FULLVERSION%.*}"]
        SK["Skip Known Failing Tests"]
    end

    P --> TV
    TV --> E
    E --> S

    EX --> E
    E --> SK

    S --> C
    C --> D
    D --> R
    R --> V
    SK --> R
```

Sources: [admin-tools/check-2.4-2.7-versions.sh:20-33]()

### Test Execution Script

The main test execution script (`test/stdlib/runtests.sh`) handles:

1.  Detecting Python version from pyenv
2.  Setting up appropriate test environment
3.  Loading version-specific test exclusions
4.  Running tests with timeouts and error handling

The script uses the current pyenv version and processes test files accordingly:

```bash
FULLVERSION=$(pyenv local)
PYVERSION=${FULLVERSION%.*}
```

Sources: [test/stdlib/runtests.sh:29-32]()

### Version-Specific Test Exclusions

Each Python version has its own exclude file that specifies which tests to skip:

-   `test/stdlib/2.4-exclude.sh`
-   `test/stdlib/2.5-exclude.sh`
-   `test/stdlib/2.6-exclude.sh`
-   `test/stdlib/2.7-exclude.sh`
-   `test/stdlib/3.0-exclude.sh` (implied)
-   `test/stdlib/3.1-exclude.sh` (implied)
-   `test/stdlib/3.2-exclude.sh`
-   `test/stdlib/3.3-exclude.sh`
-   `test/stdlib/3.4-exclude.sh`
-   `test/stdlib/3.5-exclude.sh`
-   `test/stdlib/3.6-exclude.sh`
-   `test/stdlib/3.7-exclude.sh`
-   `test/stdlib/3.8-exclude.sh`

These files contain arrays of tests to skip, either because they fail on their own, take too long to run, or have decompilation issues specific to that Python version.

Sources: [test/stdlib/3.7-exclude.sh](), [test/stdlib/3.6-exclude.sh](), [test/stdlib/2.6-exclude.sh]()

## Multi-Version Development Workflow

The typical workflow for developing and testing across multiple Python versions involves:

```mermaid
sequenceDiagram
    participant D as Developer
    participant M as Master Branch
    participant B as Version Branch
    participant P as pyenv
    participant T as Test Script

    D->>P: Install required Python versions
    D->>M: Checkout master branch
    D->>P: pyenv local 3.8.x
    D->>M: Make changes
    D->>M: Run tests on 3.8

    D->>B: Source setup-python-X.Y.sh
    Note over D,B: Branch automatically checked out
    Note over D,B: Python version automatically set

    D->>T: Run tests on branch-specific version

    alt All tests pass
        D->>M: Push changes to master
        D->>B: Merge master into version branch
    else Tests fail on version branch
        D->>B: Fix version-specific issues
        D->>M: Backport fixes if needed
    end
```

Sources: [admin-tools/merge-for-3.3.sh](), [admin-tools/merge-for-2.4.sh](), [admin-tools/merge-for-3.0.sh](), [admin-tools/check-3.0-3.2-versions.sh]()

### Checking Multiple Versions

To run tests across all supported Python versions in a specific branch range:

1.  Use the appropriate check script
    -   `admin-tools/check-2.4-2.7-versions.sh` [admin-tools/check-2.4-2.7-versions.sh]()
    -   `admin-tools/check-3.0-3.2-versions.sh` [admin-tools/check-3.0-3.2-versions.sh]()
    -   `admin-tools/check-3.3-3.5-versions.sh`
    -   `admin-tools/check-3.6-3.10-versions.sh`
    -   `admin-tools/check-newest-versions.sh`

2.  These scripts:
    -   Source the appropriate version list (e.g., `pyenv-3.0-3.2-versions` for `check-3.0-3.2-versions.sh`) [admin-tools/check-3.0-3.2-versions.sh:12]()
    -   Source the corresponding setup script (e.g., `setup-python-3.0.sh`) [admin-tools/check-3.0-3.2-versions.sh:15]()
    -   Iterate through each Python version defined in `PYVERSIONS` [admin-tools/check-3.0-3.2-versions.sh:20]()
    -   Activate the version using `pyenv local` [admin-tools/check-3.0-3.2-versions.sh:22]()
    -   Clean and install the project in development mode (`make clean && python setup.py develop`) [admin-tools/check-3.0-3.2-versions.sh:25]()
    -   Run tests using `make check` [admin-tools/check-3.0-3.2-versions.sh:26]()

Example of version checking workflow:

```bash
$ source admin-tools/setup-python-3.3.sh
$ admin-tools/check-3.3-3.5-versions.sh
```

Sources: [admin-tools/check-3.3-3.5-versions.sh](), [admin-tools/check-2.4-2.7-versions.sh](), [admin-tools/check-3.0-3.2-versions.sh](), [admin-tools/check-3.6-3.10-versions.sh](), [admin-tools/check-newest-versions.sh]()

### Merging Between Branches

The project includes scripts to help merge changes between branches, ensuring that fixes and features propagate from newer Python versions to older ones where applicable:

-   `admin-tools/merge-for-3.6.sh`: Merges master into the `python-3.6-to-3.10` branch.
-   `admin-tools/merge-for-3.3.sh`: Merges `python-3.6-to-3.10` into `python-3.3-to-3.5` branch [admin-tools/merge-for-3.3.sh:5]().
-   `admin-tools/merge-for-3.0.sh`: Merges `python-3.3-to-3.5` into `python-3.0-to-3.2` branch.
-   `admin-tools/merge-for-2.4.sh`: Merges `python-3.0-to-3.2` into `python-2.4-to-2.7` branch.

This cascading merge process helps propagate changes through the version branches. Each merge script first sources the corresponding `setup-python-X.Y.sh` script to ensure the correct environment and branch are active before performing the `git merge` operation [admin-tools/merge-for-3.3.sh:4-5]().

Sources: [admin-tools/merge-for-3.6.sh](), [admin-tools/merge-for-3.3.sh](), [admin-tools/merge-for-3.0.sh](), [admin-tools/merge-for-2.4.sh]()

## Pre-commit Hooks

The project uses pre-commit hooks to maintain code quality across Python versions. The configuration is defined in `.pre-commit-config.yaml`:

```yaml
default_language_version:
  python: python
repos:
-   repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
    - id: check-merge-conflict
    - id: debug-statements
      stages: [pre-commit]
    - id: end-of-file-fixer
      stages: [pre-commit]
-   repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort
        stages: [pre-commit]
-   repo: https://github.com/psf/black
    rev: 25.11.0
    hooks:
    - id: black
      language_version: python3
      stages: [pre-commit]
      additional_dependencies: ["click"]
```

These hooks ensure consistent code formatting (using `black` and `isort`) and prevent common issues like merge conflicts and debug statements from being committed. The `black` hook specifically targets `python3` [admin-tools/../.pre-commit-config.yaml:21](), which is suitable for the `master` branch and newer Python versions.

Sources: [.pre-commit-config.yaml]()

## Conclusion

Python environment management in uncompyle6 is critical to ensuring the decompiler works across multiple Python versions. By using pyenv, branch-specific setup scripts, and version-targeted testing, the project can maintain compatibility with Python 2.4 through 3.13 while allowing for version-specific optimizations and fixes.

The tooling and scripts described in this document help developers manage the complexity of working with multiple Python versions and ensure that changes are properly tested across supported environments.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [pyproject.toml](pyproject.toml)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/Makefile](test/Makefile)
- [test/bytecode_2.4_run/00_docstring.pyc](test/bytecode_2.4_run/00_docstring.pyc)
- [test/bytecode_2.7_run/00_docstring.pyc](test/bytecode_2.7_run/00_docstring.pyc)
- [test/bytecode_3.7_run/00_docstring.pyc](test/bytecode_3.7_run/00_docstring.pyc)
- [test/simple_source/stmts/00_docstring.py](test/simple_source/stmts/00_docstring.py)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/parse37.py](uncompyle6/parsers/parse37.py)
- [uncompyle6/parsers/parse37base.py](uncompyle6/parsers/parse37base.py)
- [uncompyle6/parsers/parse38.py](uncompyle6/parsers/parse38.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/scanner.py](uncompyle6/scanner.py)
- [uncompyle6/scanners/scanner2.py](uncompyle6/scanners/scanner2.py)
- [uncompyle6/scanners/scanner25.py](uncompyle6/scanners/scanner25.py)
- [uncompyle6/scanners/scanner26.py](uncompyle6/scanners/scanner26.py)
- [uncompyle6/scanners/scanner27.py](uncompyle6/scanners/scanner27.py)
- [uncompyle6/scanners/scanner3.py](uncompyle6/scanners/scanner3.py)
- [uncompyle6/scanners/scanner31.py](uncompyle6/scanners/scanner31.py)
- [uncompyle6/scanners/scanner32.py](uncompyle6/scanners/scanner32.py)
- [uncompyle6/scanners/scanner33.py](uncompyle6/scanners/scanner33.py)
- [uncompyle6/scanners/scanner34.py](uncompyle6/scanners/scanner34.py)
- [uncompyle6/scanners/scanner35.py](uncompyle6/scanners/scanner35.py)
- [uncompyle6/scanners/scanner37.py](uncompyle6/scanners/scanner37.py)
- [uncompyle6/scanners/scanner37base.py](uncompyle6/scanners/scanner37base.py)
- [uncompyle6/scanners/scanner38.py](uncompyle6/scanners/scanner38.py)
- [uncompyle6/scanners/scanner39.py](uncompyle6/scanners/scanner39.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/customize26_27.py](uncompyle6/semantics/customize26_27.py)
- [uncompyle6/semantics/customize3.py](uncompyle6/semantics/customize3.py)
- [uncompyle6/semantics/customize35.py](uncompyle6/semantics/customize35.py)
- [uncompyle6/semantics/customize36.py](uncompyle6/semantics/customize36.py)
- [uncompyle6/semantics/customize37.py](uncompyle6/semantics/customize37.py)
- [uncompyle6/semantics/customize38.py](uncompyle6/semantics/customize38.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/helper.py](uncompyle6/semantics/helper.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)
- [uncompyle6/semantics/transform.py](uncompyle6/semantics/transform.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts relevant to the `uncompyle6` codebase. It covers terminology from decompilation, Python bytecode, the grammar system, and important class/function names, providing context for an onboarding engineer.

## Decompilation Terminology

*   **Bytecode**: The intermediate representation of Python source code after it has been compiled by the Python interpreter. `uncompyle6` takes bytecode as input and attempts to reconstruct the original Python source code.
    *   **Code Object (`co`)**: A Python object that represents a compiled piece of Python code (e.g., a function, module, or lambda expression). It contains the bytecode instructions, constants, variable names, and other metadata. [uncompyle6/scanner.py:100-100]()
*   **Decompilation**: The process of converting machine-readable code (like bytecode) back into a higher-level programming language (like Python source code).
*   **Fragment Decompilation**: A specialized form of decompilation where only a portion or "fragment" of the bytecode is decompiled, often associated with a specific instruction offset. This is particularly useful for debugging and showing context around a particular point in execution. [README.rst:33-36]()
    *   **`FragmentsWalker`**: A subclass of `SourceWalker` specifically designed to generate source code fragments and index them by instruction offset. [uncompyle6/semantics/fragments.py:150-150]()
*   **Round-trip Verification**: A testing method where source code is compiled to bytecode, then decompiled back to source code, and finally the decompiled source is re-executed or re-parsed to ensure correctness and equivalence. [README.rst:66-71]()
*   **Strong Verification**: A verification method that compares the bytecode of the original and decompiled code objects to ensure they are identical or semantically equivalent.
*   **Weak/Syntax Verification**: A verification method that checks if the decompiled code is syntactically valid by attempting to parse it using `ast.parse`.

## Bytecode Concepts

*   **Opcode**: A single instruction in the Python bytecode. Each opcode performs a specific operation, such as loading a constant, storing a variable, or performing an arithmetic operation.
*   **Operand**: An argument to an opcode, providing additional data needed for the instruction (e.g., the value to load for `LOAD_CONST`, or the name of a variable for `STORE_NAME`).
*   **`COME_FROM`**: A pseudo-instruction injected by the `uncompyle6` scanner to mark points in the bytecode where control flow could have arrived from a jump instruction. These are crucial for reconstructing control flow structures like `if`/`else` and loops. [uncompyle6/scanners/scanner3.py:24-26]()
*   **`JUMP_BACK`**: An opcode indicating a backward jump in the bytecode, typically used in loops.
*   **`JUMP_FORWARD`**: An opcode indicating a forward jump in the bytecode, often used in `if`/`else` statements or `try`/`except` blocks.
*   **`JUMP_ABSOLUTE`**: An opcode indicating an unconditional jump to an absolute target address in the bytecode.
*   **`POP_JUMP_IF_FALSE` (`PJIF`) / `POP_JUMP_IF_TRUE` (`PJIT`)**: Opcodes that pop a value from the stack and jump if the value is false/true, respectively. These are common in conditional statements. [uncompyle6/scanners/scanner3.py:92-93]()
*   **`LOAD_CONST`**: An opcode that pushes a constant value onto the stack. `uncompyle6` further classifies these into types like lambdas, generator expressions, and comprehensions. [uncompyle6/scanners/scanner3.py:27-30]()
*   **`MAKE_FUNCTION`**: An opcode used to create a function object. The `uncompyle6` scanner appends parameter counts to this opcode to aid parsing. [uncompyle6/scanners/scanner3.py:31-31]()
*   **`BUILD_TUPLE`/`BUILD_LIST`/`BUILD_SET`/`BUILD_SLICE`**: Opcodes used to create tuple, list, set, or slice objects from values on the stack. The `uncompyle6` scanner appends parameter counts to these. [uncompyle6/scanners/scanner3.py:31-31]()

## Grammar System Terms

*   **Grammar**: A set of rules that define the syntax of a language. In `uncompyle6`, the grammar describes how bytecode tokens combine to form Python language constructs.
*   **Terminal Symbol**: The basic building blocks of the grammar, which in `uncompyle6` are the bytecode tokens (opcodes and their operands). [uncompyle6/semantics/pysource.py:20-22]()
*   **Nonterminal Symbol**: A symbol in the grammar that represents a syntactic category (e.g., `stmt` for statement, `expr` for expression). Nonterminals are defined by one or more grammar rules.
*   **Rule**: A definition in the grammar that specifies how a nonterminal symbol can be composed of other terminal or nonterminal symbols (e.g., `stmt ::= ifelsestmtr`). [uncompyle6/parsers/parse3.py:122-122]()
*   **`PythonParser`**: The base class for all Python version-specific parsers, responsible for building the Abstract Syntax Tree (AST) from bytecode tokens. It uses the `spark_parser` library. [uncompyle6/parser.py:47-47]()
*   **`SyntaxTree`**: The class used to represent nodes in the Abstract Syntax Tree (AST) generated by the parser. [uncompyle6/parsers/treenode.py]()
*   **`reducecheck`**: A module containing functions used to validate and refine grammar reductions, especially for complex control flow structures like `if`/`else` and `try`/`except`. [uncompyle6/parsers/parse3.py:34-45]()
*   **`add_unique_rule`**: A method in `PythonParser` to dynamically add grammar rules, ensuring that duplicate rules are not added. This is used for version-specific grammar customizations. [uncompyle6/parser.py:122-134]()
*   **`collect`**: A set of non-terminals in `PythonParser` that should be collected into a list during parsing, rather than forming nested structures. [uncompyle6/parser.py:56-81]()
*   **`singleton`**: A set of non-terminals in `PythonParser` where singleton reductions (a nonterminal reducing to a single child) are simplified. [uncompyle6/parser.py:109-111]()

## Key Classes and Functions

*   **`Scanner`**: The base class for bytecode scanners. Its primary role is to transform raw bytecode instructions into a stream of `Token` objects, enriching them with additional information like `COME_FROM` pseudo-instructions and parameter counts. [uncompyle6/scanner.py:100-100]()
    *   **`ingest(co, classname=None, code_objects={}, show_asm=None)`**: The main method of the `Scanner` class that processes a code object (`co`) and yields `Token` objects. [uncompyle6/scanners/scanner2.py:184-184]()
    *   **`Token`**: Represents a single bytecode instruction or a pseudo-instruction generated by the scanner. It holds the opcode name, its value (if any), offset, and other attributes. [uncompyle6/scanners/tok.py]()
*   **`SourceWalker`**: The base class for generating Python source code from the AST. It traverses the AST and uses a template engine and semantic actions to produce formatted output. [uncompyle6/semantics/pysource.py:155-158]()
    *   **`TABLE_DIRECT`**: A dictionary in `pysource.py` that maps nonterminal names directly to format strings and arguments for source code generation. [uncompyle6/semantics/consts.py:194-196]()
    *   **`TABLE_R`**: A dictionary in `pysource.py` that maps nonterminal names to format strings and arguments, where the key `K` is found as a child of the current node `N`. [uncompyle6/semantics/consts.py:180-182]()
    *   **Format Specifiers (`%c`, `%p`, `%C`, etc.)**: Special sequences used within the format strings in `TABLE_DIRECT` and `TABLE_R` to control how AST nodes and their children are processed and formatted during source code generation. [uncompyle6/semantics/pysource.py:81-125]()
        *   `%c`: Evaluate/traverse a node recursively. [uncompyle6/semantics/pysource.py:81-84]()
        *   `%p`: Like `%c` but sets operator precedence. [uncompyle6/semantics/pysource.py:86-89]()
        *   `%C`: Evaluate/traverse children recursively, separated by a given string. [uncompyle6/semantics/pysource.py:91-94]()
        *   `%|`: Insert current indentation level. [uncompyle6/semantics/pysource.py:111-111]()
        *   `%+`/`%-`: Increase/decrease indentation level. [uncompyle6/semantics/pysource.py:113-114]()
        *   `%x`: Copies range attributes from a source node to destination nodes. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:29-31]()
        *   `%r`: Associates location information recursively for the string that follows. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:38-41]()
        *   `%b`: Associates text from a specified index to the current position. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:51-54]()
*   **`ParserError`**: An exception raised by the parser when it encounters an unparseable sequence of tokens. [uncompyle6/parser.py:30-30]()
*   **`PRECEDENCE`**: A dictionary defining the operator precedence for various Python operations, used by `SourceWalker` to determine when parentheses are needed in the generated source code. [uncompyle6/semantics/consts.py:54-128]()
*   **`customize_for_version`**: A function that applies version-specific customizations to the grammar and semantic actions. [uncompyle6/semantics/customize.py]()

## Architecture Overview

The `uncompyle6` decompilation process follows a pipeline:

1.  **Scanning**: Bytecode is converted into a stream of enriched `Token` objects by a `Scanner` instance (e.g., `Scanner3` for Python 3.x bytecode). This step also injects `COME_FROM` pseudo-instructions.
2.  **Parsing**: The `Token` stream is fed to a `PythonParser` (e.g., `Python3Parser` for Python 3.x bytecode), which uses grammar rules to build an Abstract Syntax Tree (`SyntaxTree`).
3.  **Tree Transformation**: The AST is optimized and refined by `TreeTransform` to reconstruct higher-level Python constructs (e.g., `assert` statements, `elif` blocks).
4.  **Source Code Generation**: A `SourceWalker` (or `FragmentsWalker`) traverses the transformed AST, applying semantic actions and formatting rules to generate the final Python source code.

### `uncompyle6` Decompilation Pipeline

```mermaid
graph TD
    A[Bytecode .pyc/.pyo] --> B{Scanner (e.g., Scanner3)};
    B -- Token Stream (with COME_FROM) --> C{Parser (e.g., Python3Parser)};
    C -- Abstract Syntax Tree (AST) --> D{Tree Transformer};
    D -- Transformed AST --> E{Source Walker (e.g., SourceWalker, FragmentsWalker)};
    E --> F[Python Source Code];

    subgraph Scanner Details
        B_sub1[Code Object (co)] --> B_sub2[Scanner.ingest()];
        B_sub2 --> B_sub3[Token Objects];
        B_sub3 -- Enriched with COME_FROM --> B;
    end

    subgraph Parser Details
        C_sub1[Token Stream] --> C_sub2[PythonParser.parse()];
        C_sub2 -- Applies Grammar Rules --> C_sub3[SyntaxTree];
        C_sub3 --> C;
    end

    subgraph Source Generation Details
        E_sub1[Transformed AST] --> E_sub2[SourceWalker.traverse()];
        E_sub2 -- Uses TABLE_DIRECT, TABLE_R, Precedence --> E_sub3[Formatted Source Code];
        E_sub3 --> E;
    end
```
Sources: [uncompyle6/scanner.py:100-100](), [uncompyle6/scanners/scanner3.py:24-26](), [uncompyle6/scanners/scanner3.py:27-30](), [uncompyle6/scanners/scanner3.py:31-31](), [uncompyle6/parser.py:47-47](), [uncompyle6/parsers/parse3.py:122-122](), [uncompyle6/semantics/pysource.py:20-22](), [uncompyle6/semantics/pysource.py:81-125](), [uncompyle6/semantics/pysource.py:155-158](), [uncompyle6/semantics/consts.py:180-182](), [uncompyle6/semantics/consts.py:194-196]()

### `SourceWalker` Semantic Action Mechanism

The `SourceWalker` uses a table-driven approach for semantic actions, primarily through `TABLE_DIRECT` and `TABLE_R`.

```mermaid
graph TD
    A[AST Node N] --> B{Check for n_N method};
    B -- No method --> C{Determine Rule Type};
    C -- N is key in TABLE_DIRECT --> D[Apply TABLE_DIRECT[N] rule];
    C -- K is child of N, K is key in TABLE_R --> E[Apply TABLE_R[K] rule];
    D -- Format String & Args --> F[Template Engine];
    E -- Format String & Args --> F;
    F --> G[Generated Source Code Fragment];

    subgraph Template Engine Details
        F_sub1[Format String] --> F_sub2{Process Specifiers};
        F_sub2 -- %c (node index) --> F_sub3[Recursively traverse node];
        F_sub2 -- %p (node index, precedence) --> F_sub4[Recursively traverse node with precedence];
        F_sub2 -- %C (start, end, separator) --> F_sub5[Traverse children with separator];
        F_sub2 -- %| (indent) --> F_sub6[Insert indentation];
        F_sub2 -- %{EXPR} (Python expression) --> F_sub7[Evaluate expression];
        F_sub2 -- %x (src, dest) --> F_sub8[Copy range attributes];
        F_sub2 -- %r (string) --> F_sub9[Associate location info];
        F_sub2 -- %b (index) --> F_sub10[Associate text from index];
    end
```
Sources: [uncompyle6/semantics/pysource.py:29-78](), [uncompyle6/semantics/pysource.py:81-125](), [uncompyle6/semantics/fragments.py:29-54]()