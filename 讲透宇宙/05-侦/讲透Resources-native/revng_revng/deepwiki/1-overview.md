<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [mkdocs.yml](mkdocs.yml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/revng/internal/cli/_commands/process_docs_yaml/__init__.py](python/revng/internal/cli/_commands/process_docs_yaml/__init__.py)
- [python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl)
- [python/revng/pypeline/pyproject.toml](python/revng/pypeline/pyproject.toml)
- [share/doc/revng/assets/logo.svg](share/doc/revng/assets/logo.svg)
- [share/doc/revng/developer-manual/code-discovery.md](share/doc/revng/developer-manual/code-discovery.md)
- [share/doc/revng/developer-manual/index.md](share/doc/revng/developer-manual/index.md)
- [share/doc/revng/index.md](share/doc/revng/index.md)
- [share/doc/revng/references/ptml.md](share/doc/revng/references/ptml.md)
- [share/doc/revng/stylesheets/main.css](share/doc/revng/stylesheets/main.css)
- [share/doc/revng/stylesheets/theme.css](share/doc/revng/stylesheets/theme.css)
- [share/doc/revng/user-manual/index.md](share/doc/revng/user-manual/index.md)
- [share/doc/revng/user-manual/initial-setup.md](share/doc/revng/user-manual/initial-setup.md)
- [share/doc/revng/user-manual/key-concepts/metaaddress.md](share/doc/revng/user-manual/key-concepts/metaaddress.md)
- [share/doc/revng/user-manual/key-concepts/model.md](share/doc/revng/user-manual/key-concepts/model.md)
- [share/doc/revng/what-is-revng.md](share/doc/revng/what-is-revng.md)

</details>



RevNG is a binary analysis and decompilation framework designed to ingest compiled binaries, lift machine code into LLVM IR, perform rigorous analyses, and emit readable, high-quality C source code and associated build artifacts.

## Purpose and Scope

RevNG facilitates multi-architecture binary analysis, lifting, optimization, and decompilation. By maintaining a centralized representation of the binary (`model::Binary`) and utilizing an extensible pipeline architecture, it bridges raw binary executables and high-level C semantics.

For details on the primary building blocks, see [Key Concepts and Terminology](#1.1). For an overview of the end-to-end pipeline and data flow, see [System Architecture and Data Flow](#1.2). For information on command-line interfaces and entry points, see [Command-Line Tools and Entry Points](#1.3).

Sources: [CMakeLists.txt:1-12](), [lib/CMakeLists.txt:1-57]()

## 1.1. Key Concepts and Terminology

RevNG relies on several foundational concepts and data structures to represent binaries, intermediate representations, calling conventions, and formatting metadata. Core entities include `model::Binary`, which defines the persistent representation of types, functions, and segments; LLVM IR, which houses the lifted machine code; Control Flow Graphs (CFGs); CPU State Variables (`CSVs`); Application Binary Interfaces (`ABIs`); Plain Text Markup Language (`PTML`) for structured code views; the Clift MLIR dialect; and `MetaAddress` for precise program location tracking.

For a comprehensive explanation of these entities and how they are defined in the codebase, see [Key Concepts and Terminology](#1.1).

Sources: [include/revng/Model/IRHelpers.h:1-66](), [share/doc/revng/references/ptml.md:1-25]()

## 1.2. System Architecture and Data Flow

The RevNG framework processes binaries through a staged pipeline where importers parse binary formats into `model::Binary`, a lifter translates instructions into LLVM IR, isolation passes extract functions, and backend components emit C code or MLIR-based transformations (Clift). 

The following diagram bridges natural language components to their corresponding code entities and files in the repository:

```mermaid
flowchart TD
    BinaryImporter["ELF/PE/MachO Importers\nBinaryImporter"] --> Model["Binary Model\nmodel::Binary"]
    Model --> Lifter["Lifting Engine\nCodeGenerator / LibTcg"]
    Lifter --> IR["LLVM IR & CFG\nllvm::Module / GeneratedCodeBasicInfo"]
    IR --> Isolate["Function Isolation\nIsolateFunctions / EnforceABI"]
    Isolate --> Canonicalize["IR Canonicalization\nCanonicalize / TypeShrinking"]
    Canonicalize --> Clift["Clift Dialect & Backend\nClift / CEmitter"]
    Clift --> Output["C Output & PTML\nPTML / Yield"]

    subgraph "Code Entity Mapping"
        BinaryImporter
        Model
        Lifter
        IR
        Isolate
        Canonicalize
        Clift
        Output
    end
```
Sources: [lib/CMakeLists.txt:1-57](), [share/doc/revng/developer-manual/code-discovery.md:1-35]()

For a detailed breakdown of the execution flow, savepoints, and container management, see [System Architecture and Data Flow](#1.2).

Sources: [python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl:1-40](), [share/doc/revng/developer-manual/code-discovery.md:1-50]()

## 1.3. Command-Line Tools and Entry Points

RevNG exposes functionality through a unified driver (`revng`), specialized standalone binaries under `tools/` (such as `model apply/diff/opt`, `clift-opt`, `merge-llvm`, and pypeline runner scripts), and internal helper utilities residing in `libexec/revng`. 

The following diagram maps high-level user entry points to concrete executable binaries and command structures:

```mermaid
flowchart LR
    UserCLI["User CLI Driver\nscripts/revng"] --> PythonDriver["Python CLI Commands\nrevng.internal.cli"]
    PythonDriver --> CXXTools["C++ Tool Binaries\ntools/ / libexec/revng"]
    CXXTools --> PipeRunner["Pypeline Runner\nrevng.pypeline.main:run"]

    subgraph "Execution Pathways"
        UserCLI
        PythonDriver
        CXXTools
        PipeRunner
    end
```
Sources: [python/CMakeLists.txt:159-193](), [python/revng/pypeline/pyproject.toml:1-37]()

For detailed documentation on command-line options, invocation patterns, and helper binaries, see [Command-Line Tools and Entry Points](#1.3).

Sources: [python/CMakeLists.txt:159-193](), [python/revng/pypeline/pyproject.toml:1-20]()

---

