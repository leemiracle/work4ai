<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [ASTree.h](ASTree.h)
- [CMakeLists.txt](CMakeLists.txt)
- [README.markdown](README.markdown)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [data.cpp](data.cpp)
- [data.h](data.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pycdc.cpp](pycdc.cpp)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page provides a high-level overview of the pycdc system (Decompyle++), a Python bytecode decompiler and disassembler designed to translate compiled Python bytecode (.pyc files) back into human-readable Python source code. Unlike similar projects, pycdc is unique in its aim to support bytecode from all Python versions (from 1.0 through 3.13). For details about specific components, please refer to the more detailed pages in this wiki.

## Introduction to pycdc

The pycdc repository consists of two primary command-line tools:

1.  **pycdc** - The Python bytecode decompiler that transforms `.pyc` files into Python source code. [pycdc.cpp:12-104]()
2.  **pycdas** - The Python bytecode disassembler that displays the raw bytecode operations and metadata. [pycdas.cpp:251-348]()

Both tools are implemented in C++ and utilize a shared library, `pycxx`, which contains the core logic for object representation and bytecode mapping. [CMakeLists.txt:28-65]()

Sources: [README.markdown:1-14](), [CMakeLists.txt:1-4](), [pycdc.cpp:12-104]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "Input Layer"
        pyc[".pyc File"]
        marshalled["Marshalled Code Object"]
        PycFile["PycFile / PycBuffer"]
    end
    
    subgraph "Core Components (pycxx)"
        module["PycModule
        (Version & Magic Detection)"]
        bytecode["Bytecode Processing
        (ByteToOpcode / bc_next)"]
        objects["Python Object Model
        (PycObject / PycCode)"]
    end

    subgraph "Transformation Layer"
        ast["AST Builder
        (BuildFromCode)"]
        astree["Abstract Syntax Tree
        (ASTNode Hierarchy)"]
    end
    
    subgraph "Output Tools"
        pycdas["pycdas (Disassembler)"]
        pycdc["pycdc (Decompiler)"]
    end
    
    pyc --> PycFile
    marshalled --> PycFile
    PycFile --> module
    module --> objects
    objects --> bytecode
    bytecode -- "Opcode stream" --> ast
    objects -- "Constants/Names" --> ast
    ast -- "Populates" --> astree
    astree -- "Disassemble" --> pycdas
    astree -- "print_src" --> pycdc
```

Sources: [pyc_module.h:43-93](), [data.h:28-58](), [ASTree.h:1-25](), [pycdc.cpp:62-97]()

The diagram above shows the high-level architecture. The process begins with `PycData` abstractions (`PycFile` or `PycBuffer`) [data.h:13-58]() feeding into `PycModule`. The module performs version detection and initializes the `PycObject` tree. The `AST` builder uses the `PycCode` object to simulate the stack and build an `ASTNode` hierarchy. Finally, the tools serialize this tree into either disassembly or Python source.

## Decompilation Process Flow

```mermaid
flowchart LR
    pyc[".pyc File"] --> load["PycModule::loadFromFile
    (Magic Check)"]
    load --> bc["Bytecode Normalization
    (ByteToOpcode)"]
    bc --> build["AST::BuildFromCode
    (Stack Emulation)"]
    build --> ast["ASTNode Tree"]
    ast --> print["print_src
    (Source Generation)"]
    print --> src["Python Source Code"]
```

Sources: [pyc_module.cpp:206-235](), [bytecode.cpp:71-116](), [pycdc.cpp:96-101]()

The decompilation process follows these steps:

1.  **Loading**: `PycModule::loadFromFile` reads the magic number to set `m_maj` and `m_min` versions. [pyc_module.cpp:206-217]()
2.  **Object Loading**: `LoadObject` recursively deserializes the Python object graph (constants, names, code objects). [pyc_module.cpp:234]()
3.  **Normalization**: Raw bytes are converted to standard opcodes via `ByteToOpcode`, which dispatches to version-specific maps like `python_3_13_map`. [bytecode.cpp:71-116](), [bytes/python_3_13.cpp:3-142]()
4.  **AST Construction**: `BuildFromCode` processes the opcode stream, simulating the Python stack to resolve expressions and control flow.
5.  **Source Generation**: `print_src` performs a depth-first traversal of the AST to output formatted Python code. [pycdc.cpp:97]()

## Core Components

### PycModule - Loading and Version Detection
The `PycModule` class manages the lifecycle of a loaded module. It identifies the Python version using the `PycMagic` enum [pyc_module.h:7-41]() and handles version-specific file headers, including Python 3.7+ hash-based PEP 552 validation. [pyc_module.cpp:219-232]()

### Bytecode Processing
The system uses an X-macro pattern in `bytecode_ops.inl` to define a master list of all Python opcodes across history. [bytecode_ops.inl:1-125]() Version-specific files in the `bytes/` directory map raw byte values to these master opcodes using `MAP_OP` macros. [bytes/python_3_13.cpp:4-121]()

### Abstract Syntax Tree (AST) System
The AST is composed of `ASTNode` objects. [ASTNode.h:10-20]() It includes specialized nodes for:
*   **Control Flow**: `ASTCondBlock`, `ASTIterBlock`.
*   **Operations**: `ASTBinary`, `ASTUnary`.
*   **Data**: `ASTObject`, `ASTName`.

### Python Object Representation
Python objects are mapped to a C++ hierarchy starting at `PycObject`. [pyc_object.h]() Smart pointers (`PycRef`) are used for memory management. [pyc_module.h:90-92]() Key classes include `PycCode` for bytecode and metadata, and `PycString` for interned strings. [pyc_module.h:73-79]()

## Multi-Version Python Support

pycdc supports Python 1.0 through 3.13. Structural changes in bytecode are handled via:
*   **Wordcode**: Python 3.6+ uses 16-bit wordcode.
*   **Exception Tables**: Python 3.11+ moves exception handling to a separate table.
*   **Magic Numbers**: Mapped in `PycModule::setVersion`. [pyc_module.cpp:5-190]()

## Building and Testing

The project uses CMake for cross-platform builds (Linux/GCC/Clang and Windows/MSVC). [CMakeLists.txt:1-24]()

**Build Commands:**
```bash
mkdir build && cd build
cmake ..
make
```

**Testing:**
The repository includes a comprehensive test suite in `tests/run_tests.py` that compares decompiled output against known-good tokenized references. [CMakeLists.txt:79-85]()

Sources: [README.markdown:16-30](), [CMakeLists.txt:67-85]()

---

