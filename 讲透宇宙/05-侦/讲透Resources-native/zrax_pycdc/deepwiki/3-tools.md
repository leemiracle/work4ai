<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 3 Tools · fetched 2026-11-16 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [ASTree.h](ASTree.h)
- [README.markdown](README.markdown)
- [bytecode.cpp](bytecode.cpp)
- [bytecode.h](bytecode.h)
- [data.cpp](data.cpp)
- [data.h](data.h)
- [pycdas.cpp](pycdas.cpp)
- [pycdc.cpp](pycdc.cpp)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page provides a high-level overview of the two command-line tools provided by the Decompyle++ repository: `pycdas` and `pycdc`. These tools serve as the primary interface for interacting with the underlying C++ library to analyze Python bytecode.

## Tool Overview

The repository provides two distinct executables that share a common infrastructure for loading and representing Python objects.

1.  **pycdas (Disassembler)**: Decodes and displays the structure of a `.pyc` file, including its constant tables, variable names, and a mnemonic representation of the bytecode instructions. For details, see [pycdas Disassembler](#3.1).
2.  **pycdc (Decompiler)**: Analyzes the bytecode to reconstruct high-level Python source code. For details, see [pycdc Decompiler](#3.2).

### Shared Infrastructure

Both tools utilize the `PycModule` class to manage the ingestion of Python bytecode files and the `PycData` hierarchy for stream-based reading.

```mermaid
graph TD
    subgraph "CLI Layer"
        PYCDAS["pycdas.cpp [main]"]
        PYCDC["pycdc.cpp [main]"]
    end

    subgraph "Object Model"
        MOD["PycModule [pyc_module.h]"]
        CODE["PycCode [pyc_code.h]"]
    end

    subgraph "Data Ingestion"
        FILE["PycFile [data.h]"]
        BUF["PycBuffer [data.h]"]
    end

    PYCDAS --> MOD
    PYCDC --> MOD
    MOD --> FILE
    MOD --> BUF
    MOD --> CODE
```

Sources: [pycdas.cpp:307-310](), [pycdc.cpp:62-65](), [data.h:28-58]()

## Command-Line Interface

The tools share a similar set of command-line arguments for file handling and version specification.

| Option | Description | Code Reference |
| :--- | :--- | :--- |
| `-o <file>` | Redirects output from `stdout` to the specified file. | [pycdc.cpp:21-34](), [pycdas.cpp:257-266]() |
| `-c` | Specifies that the input is a marshalled code object (raw bytecode) rather than a full `.pyc` file. | [pycdc.cpp:35-36](), [pycdas.cpp:267-268]() |
| `-v <x.y>` | Forces a specific Python version. Required when using `-c`. | [pycdc.cpp:37-43](), [pycdas.cpp:269-275]() |
| `-h` / `--help` | Displays usage instructions and available flags. | [pycdc.cpp:44-51](), [pycdas.cpp:295-303]() |

Sources: [pycdc.cpp:12-55](), [pycdas.cpp:251-304]()

## pycdas — Disassembler

The `pycdas` tool provides a recursive view of a Python module. It traverses the `PycCode` object and its constants, printing metadata such as argument counts, stack size, and flags.

*   **Recursive Traversal**: Uses `output_object` to walk through code objects and their nested constants (tuples, lists, dicts). [pycdas.cpp:79-168]()
*   **Safety**: Implements circular reference detection using `std::unordered_set<PycObject *>` to prevent infinite loops in malformed files. [pycdas.cpp:77-91]()
*   **Instruction Mapping**: Converts raw bytes into human-readable mnemonics using `Pyc::OpcodeName`. [bytecode.cpp:43-69]()

For more detailed information on disassembly flags and formatting, see [pycdas Disassembler](#3.1).

Sources: [pycdas.cpp:79-168](), [bytecode.cpp:43-69]()

## pycdc — Decompiler

The `pycdc` tool is the primary decompiler. It transforms the flat list of bytecode instructions into a structured Abstract Syntax Tree (AST) before serializing it back to Python source.

*   **Ingestion Pipeline**: Loads the file into a `PycModule`, which validates the magic number and identifies the Python version. [pycdc.cpp:62-89]()
*   **Decompilation Loop**: Invokes `decompyle()`, which triggers `BuildFromCode()` to generate the AST and `print_src()` to output the result. [ASTree.h:6-9](), [pycdc.cpp:97]()
*   **Error Handling**: Catches `std::exception` during the decompilation process to report failures without crashing the tool. [pycdc.cpp:98-101]()

For details on the AST construction and version-specific output, see [pycdc Decompiler](#3.2).

Sources: [pycdc.cpp:62-101](), [ASTree.h:6-9]()

## Tool Invocation Logic

The following diagram illustrates the logical flow from command-line invocation to the core processing engines.

```mermaid
sequenceDiagram
    participant User
    participant Main as Tool Main (pycdc/pycdas)
    participant Mod as PycModule
    participant Data as PycData (File/Buffer)
    participant Core as Core Engine (AST/Disasm)

    User->>Main: Invoke with filename
    Main->>Mod: loadFromFile(infile)
    Mod->>Data: Open stream
    Data-->>Mod: Raw bytes
    Mod->>Mod: Validate Magic & Version
    Main->>Core: Process mod.code()
    Core-->>User: Formatted Output (Source or Disasm)
```

Sources: [pycdc.cpp:62-97](), [pycdas.cpp:307-343](), [data.cpp:41-69]()

---

