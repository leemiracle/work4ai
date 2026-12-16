<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [ASTree.h](ASTree.h)
- [CMakeLists.txt](CMakeLists.txt)
- [FastStack.h](FastStack.h)
- [README.markdown](README.markdown)
- [bytecode.cpp](bytecode.cpp)
- [bytecode.h](bytecode.h)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [data.cpp](data.cpp)
- [data.h](data.h)
- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pyc_numeric.cpp](pyc_numeric.cpp)
- [pyc_numeric.h](pyc_numeric.h)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)
- [pyc_string.cpp](pyc_string.cpp)
- [pyc_string.h](pyc_string.h)
- [pycdas.cpp](pycdas.cpp)
- [pycdc.cpp](pycdc.cpp)
- [tests/compiled/test_loops3.3.12.pyc](tests/compiled/test_loops3.3.12.pyc)
- [tests/input/test_loops3.py](tests/input/test_loops3.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tokenized/test_loops3.txt](tests/tokenized/test_loops3.txt)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Decompyle++ (`pycdc`) codebase. It serves as a reference for onboarding engineers to understand the mapping between Python bytecode concepts and their C++ implementations.

## Core Decompiler Concepts

### AST (Abstract Syntax Tree)
The intermediate representation of Python source code. Unlike a standard compiler AST, `pycdc` uses a specialized AST designed for reconstruction.
*   **Implementation**: Defined by the `ASTNode` base class [ASTNode.h:10-61]() and its numerous subclasses (e.g., `ASTBinary`, `ASTBlock`, `ASTFunction`).
*   **Generation**: Built via the `BuildFromCode` function [ASTree.cpp:76-150](), which emulates the Python stack to transform flat bytecode into a tree structure.

### BuildFromCode
The primary entry point for the decompilation logic. It performs a single pass over the bytecode, maintaining a `FastStack` of `ASTNode` objects and a stack of `ASTBlock` objects to resolve control flow.
*   **Location**: [ASTree.cpp:76]()
*   **Data Flow**: `PycCode` -> `BuildFromCode` -> `ASTNode` tree -> `print_src`.

### FastStack
A high-performance stack implementation used during `BuildFromCode` to emulate the Python Virtual Machine's value stack.
*   **Implementation**: [FastStack.h:10-12]() (referenced in [ASTree.cpp:80]()).
*   **Role**: Stores `PycRef<ASTNode>` elements as they are popped and pushed by bytecode instructions.

### Stack History (`stackhist_t`)
A mechanism used to save and restore the state of the `FastStack` when encountering branching or exception handling boundaries.
*   **Implementation**: Defined as a stack of `FastStack` objects in [ASTree.cpp:81]().
*   **Usage**: Used extensively in Python 3.11+ exception handling to restore stack depth at `jump` targets [ASTree.cpp:152-155]().

---

## Python Object Model (C++ Mapping)

The following diagram bridges the Python bytecode "Natural Language" concepts to the specific C++ entities used to represent them.

**Entity Mapping: Python Objects to C++ Classes**

```mermaid
graph TD
    subgraph "Python Concept Space"
        PY_CODE["Code Object (.pyc)"]
        PY_STR["String / Bytes"]
        PY_INT["Integer / Long"]
        PY_SEQ["Tuple / List / Set"]
    end

    subgraph "Code Entity Space (C++)"
        PycModule["PycModule (pyc_module.h)"]
        PycCode["PycCode (pyc_code.h)"]
        PycString["PycString (pyc_string.h)"]
        PycNumeric["PycNumeric (pyc_numeric.h)"]
        PycSequence["PycSequence (pyc_sequence.h)"]
    end

    PY_CODE --> PycModule
    PycModule --> PycCode
    PY_STR --> PycString
    PY_INT --> PycNumeric
    PY_SEQ --> PycSequence

    PycCode -- "contains" --> PycString
    PycCode -- "contains" --> PycSequence
```
Sources: [pyc_module.h:43-93](), [pyc_code.h:23-121](), [pyc_string.h:12-15](), [pyc_sequence.h:10-15]().

### PycRef
A smart pointer template used for reference counting `PycObject` and `ASTNode` instances.
*   **Implementation**: Defined in [pyc_object.h]() and [ASTNode.h:8-9]().
*   **Role**: Manages the lifecycle of objects across the decompiler to prevent memory leaks during complex tree manipulations.

### PycModule
Represents a loaded `.pyc` file, including its magic number (version), timestamp, and the top-level code object.
*   **Implementation**: [pyc_module.h:43-93]()
*   **Key Function**: `loadFromFile` [pyc_module.cpp:206-235]() handles the initial binary parsing and version detection.

### PycCode
The C++ representation of a Python `PyCodeObject`. It contains the raw bytecode, constants, and variable names.
*   **Implementation**: [pyc_code.h:23-121]()
*   **Members**: `m_code` (raw bytes), `m_consts` (constants tuple), `m_names` (global names), `m_localNames` (local variable names).

---

## Bytecode & Versioning Jargon

### Magic Number
A 4-byte identifier at the start of a `.pyc` file that determines the Python version used to compile it.
*   **Implementation**: `PycMagic` enum [pyc_module.h:7-41]().
*   **Mapping**: `PycModule::setVersion` [pyc_module.cpp:5-190]() maps these constants to major/minor versions.

### Opcode Mapping
The process of converting a raw byte (which varies by Python version) into a normalized internal `Opcode` enum.
*   **Internal Enum**: `Pyc::Opcode` [bytecode.h:7-18]().
*   **Dispatcher**: `Pyc::ByteToOpcode` [bytecode.cpp:71-116]() routes the byte to a version-specific map.
*   **Map Files**: Files in `bytes/` (e.g., `python_3_11.cpp`) use the `MAP_OP` macro to define these relationships.

### Exception Table
Introduced in Python 3.11 (PEP 657), this is a table mapping bytecode ranges to exception handlers, replacing the older `SETUP_FINALLY` opcodes.
*   **Implementation**: `PycExceptionTableEntry` [pyc_code.h:11-21]().
*   **Usage**: Parsed in `PycCode::exceptionTableEntries` [pyc_code.cpp]() and used in `BuildFromCode` to open `ASTBlock::BLK_TRY` blocks [ASTree.cpp:122-141]().

---

## System Architecture & Data Flow

The following diagram illustrates the data flow from a raw file through the system components.

**Data Flow: From Binary to Source**

```mermaid
graph LR
    FILE[".pyc File"] -->|PycFile| MOD["PycModule"]
    MOD -->|LoadObject| CODE["PycCode"]
    CODE -->|BuildFromCode| AST["ASTNode Tree"]
    
    subgraph "Decompilation Loop"
        AST -->|bc_next| OP["Opcode / Operand"]
        OP -->|Stack Emulation| AST
    end
    
    AST -->|print_src| SRC["Python Source"]
```
Sources: [pyc_module.cpp:206-235](), [ASTree.cpp:76-103](), [pycdc.cpp]().

### Marshalled File
A file containing only the serialized Python object (usually a Code object) without the `.pyc` header (magic, timestamp, size).
*   **Function**: `PycModule::loadFromMarshalledFile` [pyc_module.cpp:237-252]().

### X-Macros (`bytecode_ops.inl`)
A technique used to maintain a single source of truth for all supported Python opcodes across all versions.
*   **File**: [bytecode_ops.inl:1-125]()
*   **Usage**: Included in `bytecode.h` to generate the `Opcode` enum and in `bytecode.cpp` to generate the `OpcodeName` string table [bytecode.cpp:45-53]().

### Block Debug / Stack Debug
Preprocessor definitions used to trace the decompiler's logic during development.
*   **Definitions**: `BLOCK_DEBUG` and `STACK_DEBUG` [CMakeLists.txt:8-17]().
*   **Output**: When enabled, `BuildFromCode` prints the current bytecode position, stack depth, and active block nesting to `stderr` [ASTree.cpp:104-115]().

---
**Sources:**
*   `ASTree.cpp:76-155`
*   `ASTNode.h:10-61`
*   `pyc_module.h:7-93`
*   `pyc_module.cpp:5-252`
*   `pyc_code.h:11-121`
*   `bytecode.h:5-37`
*   `bytecode.cpp:43-116`
*   `bytecode_ops.inl:1-125`
*   `CMakeLists.txt:1-25`