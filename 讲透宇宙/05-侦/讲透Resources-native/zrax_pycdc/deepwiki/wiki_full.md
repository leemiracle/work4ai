# Page: Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [bytecode.cpp](bytecode.cpp)
- [bytecode.h](bytecode.h)
- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_numeric.cpp](pyc_numeric.cpp)
- [pyc_numeric.h](pyc_numeric.h)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)
- [pyc_string.cpp](pyc_string.cpp)
- [pyc_string.h](pyc_string.h)
- [pycdas.cpp](pycdas.cpp)

</details>



This page provides an overview of the main components that make up the pycdc Python bytecode decompiler system. These components work together to transform Python bytecode (.pyc files) into readable Python source code. For information about the command-line tools provided by the repository, see [Tools](#3), and for specific language features supported by the decompiler, see [Python Language Features Support](#7).

## System Architecture

The following diagram illustrates the core components of pycdc and their interactions:

```mermaid
graph TD
    PYC[".pyc File"] --> PM["PycModule"]
    PM --> BC["Bytecode Processing"]
    PM --> OBJ["Python Object Representation"]
    BC --> AST["Abstract Syntax Tree"]
    OBJ --> AST
    AST --> SRC["Python Source Code"]
```

Sources: [ASTree.cpp:76-103](), [bytecode.cpp:71-116](), [pyc_object.h:161-162]()

## PycModule System

The PycModule system is responsible for loading and parsing .pyc files, detecting the Python version, and managing module-level data. It acts as the container for the deserialized Python environment.

```mermaid
graph TD
    PYC[".pyc File"] --> PF["PycFile/PycBuffer"]
    PF --> PM["PycModule"]
    PM --> VD["Version Detection"]
    PM --> CO["PycCode Objects"]
    PM --> IS["Interned Strings"]
    PM --> REFS["Object References"]
```

### Key Components:

- **PycModule**: Main class that manages a loaded module, including versioning and interned string tables [pyc_module.h:16-94]().
- **PycBuffer**: Class for reading from memory buffers, used extensively during bytecode traversal [ASTree.cpp:78-78]().
- **Version Detection**: Identifies Python version from magic numbers. The `verCompare` method is used throughout the codebase to gate version-specific logic [pyc_code.cpp:31-67]().
- **Code Objects**: Represented by the `PycCode` class, these contain the raw bytecode, constants, and variable names [pyc_code.h:23-121]().

For details, see [Version Detection and Module Loading](#4.1).

Sources: [pyc_module.h:16-94](), [pyc_code.cpp:29-120](), [ASTree.cpp:76-81]()

## Python Object Representation

Python objects from bytecode are represented in C++ through a class hierarchy starting with `PycObject`. The system uses a custom reference counting smart pointer, `PycRef`, to manage object lifetimes.

```mermaid
classDiagram
    class PycObject {
        +int m_type
        +type()
        +load(PycData, PycModule)
        +isEqual(PycRef)
    }
    class PycCode {
        +argCount()
        +flags()
        +code()
        +consts()
        +exceptionTableEntries()
    }
    class PycString {
        +value()
        +print()
    }
    class PycSequence {
        +size()
        +get(int)
    }
    
    PycObject <|-- PycCode
    PycObject <|-- PycString
    PycObject <|-- PycSequence
    PycObject <|-- PycInt
    PycSequence <|-- PycTuple
    PycSequence <|-- PycList
    PycSequence <|-- PycSet
```

### Key Classes:

- **PycObject**: Base class for all Python objects [pyc_object.h:95-153]().
- **PycRef**: A template-based smart pointer that implements `addRef` and `delRef` logic [pyc_object.h:7-88]().
- **PycCode**: Holds the executable bytecode and associated metadata like `stackSize` and `exceptionTable` [pyc_code.h:23-121]().
- **PycString**: Handles various Python string types (ASCII, Unicode, Interned) and their printing logic [pyc_string.cpp:18-156]().
- **Numeric Types**: Includes `PycInt`, `PycLong`, `PycFloat`, and complex variants [pyc_numeric.h:9-114]().

For details, see [Python Object Representation](#2.3).

Sources: [pyc_object.h:7-153](), [pyc_code.h:23-121](), [pyc_sequence.h:8-71](), [pyc_numeric.h:9-114]()

## Bytecode Processing

The bytecode processing layer bridges the gap between raw bytes and high-level operations. It handles instruction fetching and opcode normalization across different Python versions.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
    B[Bytecode] --> BN["bc_next()"]
    BN --> BTO["ByteToOpcode()"]
    BTO --> MAP["python_X_Y_map()"]
    end
    MAP --> OP["Normalized Opcode"]
```

### Key Functions:

- **ByteToOpcode**: A central dispatcher that converts version-specific byte values into a normalized `Pyc::Opcode` enum [bytecode.cpp:71-116]().
- **bc_next**: Fetches the next instruction and its operand, handling the transition from 8-bit to 16-bit (wordcode) formats [bytecode.h:32-32]().
- **bc_disasm**: The engine behind `pycdas`, providing a human-readable representation of the bytecode [pycdas.cpp:155-155]().
- **X-Macros**: The system uses `bytecode_ops.inl` to define opcodes once and generate enums and name tables automatically [bytecode.h:7-18](), [bytecode.cpp:45-53]().

For details, see [Bytecode Processing](#2.2).

Sources: [bytecode.cpp:43-116](), [bytecode.h:5-28](), [pycdas.cpp:154-156]()

## Abstract Syntax Tree (AST)

The AST system is the core of the decompiler. It emulates the Python virtual machine stack to reconstruct high-level language constructs from linear bytecode.

```mermaid
classDiagram
    class ASTNode {
        +Type m_type
        +type()
    }
    class ASTBlock {
        +BlkType m_blktype
        +append(ASTNode)
    }
    class ASTBinary {
        +left()
        +right()
        +op_str()
    }
    
    ASTNode <|-- ASTBlock
    ASTNode <|-- ASTBinary
    ASTNode <|-- ASTObject
    ASTNode <|-- ASTFunction
    ASTBlock <|-- ASTCondBlock
```

### Key Components:

- **BuildFromCode**: The main emulation loop that iterates through bytecode and builds the tree [ASTree.cpp:76-170]().
- **FastStack**: A specialized stack implementation used during `BuildFromCode` to track `ASTNode` references [ASTree.cpp:80-80]().
- **ASTNode Hierarchy**: A wide range of node types representing everything from simple constants (`ASTObject`) to complex structures like `ASTFunction` and `ASTClass` [ASTNode.h:10-270]().
- **Control Flow Resolution**: Uses `ASTBlock` types (e.g., `BLK_IF`, `BLK_TRY`, `BLK_WHILE`) to manage nested scopes and jumps [ASTNode.h:581-605]().

For details, see [Abstract Syntax Tree (AST) System](#2.1).

Sources: [ASTree.cpp:76-170](), [ASTNode.h:10-610](), [ASTNode.cpp:187-207]()

---

# Page: Abstract Syntax Tree (AST) System

# Abstract Syntax Tree (AST) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [ASTree.h](ASTree.h)
- [FastStack.h](FastStack.h)
- [data.cpp](data.cpp)
- [data.h](data.h)
- [pycdc.cpp](pycdc.cpp)
- [tests/compiled/test_loops3.3.12.pyc](tests/compiled/test_loops3.3.12.pyc)
- [tests/input/test_loops3.py](tests/input/test_loops3.py)
- [tests/tokenized/test_loops3.txt](tests/tokenized/test_loops3.txt)

</details>



## Purpose and Overview

The Abstract Syntax Tree (AST) system is a central component of the pycdc decompiler, responsible for representing Python code in a structured tree format that bridges the gap between raw bytecode and human-readable source code. This page documents the AST class hierarchy, node types, and the tree building process.

The AST system transforms the linear sequence of bytecode instructions into a hierarchical representation that preserves the logical structure of the original Python code, making it possible to generate readable source code that closely resembles the original program.

```mermaid
flowchart TB
    subgraph "AST System (ASTree.cpp)"
        direction TB
        ASTNode["ASTNode (ASTNode.h)"] --> ASTBlock["ASTBlock"]
        ASTNode --> ASTBinary["ASTBinary"]
        ASTNode --> ASTUnary["ASTUnary"]
        ASTNode --> ASTObject["ASTObject"]
        ASTNode --> ASTNodeList["ASTNodeList"]
        ASTNode --> ASTReturn["ASTReturn"]
        ASTNode --> ASTStore["ASTStore"]
        
        ASTBlock --> ASTCondBlock["ASTCondBlock"]
        ASTBlock --> ASTIterBlock["ASTIterBlock"]
        ASTBlock --> ASTContainerBlock["ASTContainerBlock"]
        
        BuildFromCode["BuildFromCode() loop"]
    end
    
    Bytecode["PycCode (bytecode.h)"] --> BuildFromCode
    BuildFromCode --> AST["Complete AST Tree"]
    AST --> PrintSrc["print_src() engine"]
    PrintSrc --> DecompileSrc["Python Source Output"]
```

Sources: [ASTNode.h:10-61](), [ASTree.cpp:76-77](), [ASTree.h:6-9]()

## AST Node Class Hierarchy

The AST system is built on a class hierarchy with `ASTNode` as the base class. Each node represents a specific Python language construct.

### Base ASTNode Class

The `ASTNode` class serves as the foundation for all AST node types and provides:
- Type identification through the `type()` method [ASTNode.h:30]().
- Manual reference counting for memory management (`addRef`/`delRef`) [ASTNode.h:59-60]().
- Processing state tracking to avoid duplicate handling [ASTNode.h:32-33]().

```mermaid
classDiagram
    class ASTNode {
        +Type m_type
        +int m_refs
        +bool m_processed
        +type() int
        +processed() bool
        +addRef() void
        +delRef() void
    }
    
    ASTNode <|-- ASTNodeList
    ASTNode <|-- ASTObject
    ASTNode <|-- ASTBinary
    ASTNode <|-- ASTUnary
    ASTNode <|-- ASTStore
    ASTNode <|-- ASTReturn
    ASTNode <|-- ASTBlock
    
    class ASTNodeList {
        +list_t m_nodes
        +nodes() list_t&
        +append(node) void
        +removeLast() void
    }
    
    class ASTBinary {
        +int m_op
        +ASTNode m_left
        +ASTNode m_right
        +op_str() const char*
    }
    
    class ASTBlock {
        +BlkType m_blktype
        +int m_end
        +nodes() list_t&
        +type_str() const char*
    }
```

Sources: [ASTNode.h:10-61](), [ASTNode.h:64-82](), [ASTNode.h:130-163](), [ASTNode.h:530-565](), [ASTNode.cpp:200-207]()

### Node Types

The AST system includes various node types to represent Python language constructs [ASTNode.h:12-25]():

| Category | Node Types | Purpose |
|----------|------------|---------|
| Basic | `NODE_OBJECT`, `NODE_NAME` | Represent literals and identifiers. |
| Operations | `NODE_BINARY`, `NODE_UNARY`, `NODE_COMPARE` | Arithmetic, logical, and comparison operations. |
| Structures | `NODE_TUPLE`, `NODE_LIST`, `NODE_SET`, `NODE_MAP` | Python data structures. |
| Functions | `NODE_FUNCTION`, `NODE_CALL`, `NODE_RETURN` | Function definitions, calls, and returns. |
| Control Flow | `NODE_BLOCK` | If, While, For, Try/Except blocks. |
| Advanced | `NODE_JOINEDSTR`, `NODE_FORMATTEDVALUE` | Python 3.6+ f-strings. |
| Assignment | `NODE_STORE`, `NODE_CHAINSTORE`, `NODE_ANNOTATED_VAR` | Variable assignments and type hints. |

Sources: [ASTNode.h:12-25]()

## AST Construction Process

The AST is built from Python bytecode using the `BuildFromCode` function [ASTree.cpp:76]().

### The Emulation Loop

`BuildFromCode` operates as a bytecode emulation loop. It reads instructions from a `PycBuffer` [ASTree.cpp:78]() and maintains a virtual execution environment.

- **`FastStack`**: A performance-optimized stack that mirrors Python's operand stack [FastStack.h:7-67]().
- **`stackhist_t`**: A stack of `FastStack` states used to manage stack depth across control flow boundaries, such as `try/except` blocks [ASTree.cpp:81](), [FastStack.h:69]().
- **Block Stack**: A `std::stack<PycRef<ASTBlock>>` that tracks nested control structures [ASTree.cpp:83]().

```mermaid
flowchart TD
    Start["BuildFromCode(code, mod)"] --> Loop["while (!source.atEof())"]
    Loop --> ExcCheck["Check 3.11+ Exception Table"]
    ExcCheck --> BlockCheck["Check current block end == pos"]
    BlockCheck --> ReadOp["Read opcode & operand"]
    ReadOp --> Switch["Switch (opcode)"]
    Switch --> Binary["Pop 2, Push ASTBinary"]
    Switch --> Store["Pop 1, Push ASTStore"]
    Switch --> Jump["Resolve Jump Targets"]
    Switch --> Loop
```

Sources: [ASTree.cpp:76-115](), [ASTree.cpp:143-168](), [FastStack.h:7-69]()

### Stack History and Control Flow

Decompyle++ handles complex control flow by tracking "stack history." When entering certain blocks (like `try` or `except`), the current stack state is saved to `stack_hist` [ASTree.cpp:135](). When the block ends, the stack is restored to ensure that subsequent instructions see the same stack state that existed at the block's entry [ASTree.cpp:153-154]().

### Python 3.11+ Exception Tables

Starting with Python 3.11, exception handling is no longer managed via `SETUP_FINALLY` opcodes but through a separate exception table. `BuildFromCode` iterates through `exception_entries` [ASTree.cpp:117-141](). If the current instruction offset (`pos`) matches an entry in the table, it automatically initiates an `ASTContainerBlock` or `ASTBlock(BLK_TRY)` [ASTree.cpp:130-137]().

Sources: [ASTree.cpp:96-101](), [ASTree.cpp:117-141]()

## Serialization Engine: `print_src`

The `print_src` function [ASTree.h:7]() is the serialization engine that converts the constructed AST back into Python source code. It performs a recursive traversal of the tree.

- **Indentation Management**: It maintains the current indentation level based on the depth of `ASTBlock` nodes.
- **Operator Precedence**: When printing `ASTBinary` nodes, it references `op_str()` to get the correct symbol (e.g., `+`, `*`, `**`) [ASTNode.cpp:29-39]().
- **Special Formatting**:
    - **f-strings**: Uses `F_STRING_QUOTE` (triple quotes) to handle complex interpolated literals [ASTree.cpp:10-16]().
    - **Lambdas**: Uses the `inLambda` global flag to suppress `return` keywords and newlines within lambda expressions [ASTree.cpp:25-26]().
    - **Docstrings**: The `printDocstringAndGlobals` flag ensures that module/class/function docstrings are printed at the start of blocks [ASTree.cpp:28-30]().

Sources: [ASTree.cpp:10-33](), [ASTNode.cpp:19-39](), [ASTree.h:7-9]()

## Block Resolution Logic

The decompiler must distinguish between similar bytecode patterns, such as ternary expressions vs. standard `if/else` blocks.

### `CheckIfExpr`

This utility function [ASTree.cpp:53]() examines the current block's last two nodes. If it detects an `ASTBlock::BLK_IF` followed by an `ASTBlock::BLK_ELSE`, it attempts to collapse them into an `ASTTernary` node [ASTree.cpp:73](). This transforms:
```python
if a: b = 1
else: b = 2
```
back into:
```python
b = 1 if a else 2
```

Sources: [ASTree.cpp:43-74]()

### Block Types

The `ASTBlock` class supports various types defined in the `BlkType` enum [ASTNode.h:532-536]():
- `BLK_IF`, `BLK_ELSE`, `BLK_ELIF`
- `BLK_WHILE`, `BLK_FOR`, `BLK_ASYNCFOR`
- `BLK_TRY`, `BLK_EXCEPT`, `BLK_FINALLY`
- `BLK_WITH`
- `BLK_CONTAINER` (used for grouping exception logic)

Sources: [ASTNode.h:532-536](), [ASTNode.cpp:200-207]()

---

# Page: Bytecode Processing

# Bytecode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode.cpp](bytecode.cpp)
- [bytecode.h](bytecode.h)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/bytecode_map.h](bytes/bytecode_map.h)
- [bytes/python_1_0.cpp](bytes/python_1_0.cpp)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pycdas.cpp](pycdas.cpp)

</details>



This document details the bytecode processing system in pycdc, which handles the interpretation, mapping, and traversal of Python bytecode across multiple Python versions (1.0 through 3.13). Bytecode processing serves as the crucial bridge between raw compiled Python files and the Abstract Syntax Tree (AST) construction process.

## Bytecode Representation and Structure

Python bytecode consists of sequential operations (opcodes) with optional operands. The pycdc system reads this bytecode from `.pyc` files, which are compiled Python modules, and processes it through the following components:

Title: Bytecode Processing Data Flow
```mermaid
flowchart TB
    subgraph "Bytecode Processing System"
        PycBuffer["PycBuffer (data.h)"]
        ByteToOpcode["Pyc::ByteToOpcode() (bytecode.cpp)"]
        BytecodeOps["bytecode_ops.inl (X-Macro)"]
        VersionMaps["Version Maps (bytes/python_X_Y.cpp)"]
        OpcodeName["Pyc::OpcodeName() (bytecode.cpp)"]
        bc_next["bc_next() (bytecode.cpp)"]
        bc_disasm["bc_disasm() (bytecode.cpp)"]
    end

    PycFile[".pyc file"] --> PycModule["PycModule (pyc_module.cpp)"]
    PycModule --> PycBuffer
    PycBuffer --> bc_next
    bc_next --> ByteToOpcode
    ByteToOpcode --> VersionMaps
    BytecodeOps --> ByteToOpcode
    BytecodeOps --> OpcodeName
    bc_next --> |"opcode, operand"| bc_disasm
    bc_disasm --> |"disassembled output"| pycdas["pycdas.cpp"]
    bc_next --> |"opcode, operand"| ASTBuilder["BuildFromCode (ASTree.cpp)"]
```
Sources: [bytecode.h:1-35](), [bytecode.cpp:1-69](), [pyc_module.cpp:206-235]()

The bytecode buffer (`PycBuffer`) is populated with the raw bytecode extracted from the `PycCode` object contained within a `PycModule`. The system then processes this bytecode using `bc_next()` to extract opcodes and their operands.

## Opcode System and Version Mapping

### Opcode Structure

Python bytecode operations are defined using an X-macro system in `bytecode_ops.inl`. They are categorized into:
1.  **Simple opcodes**: Operations without parameters.
2.  **Parameterized opcodes** (marked with `_A` suffix): Operations requiring operands (e.g., `LOAD_CONST_A`).

Title: Code Entity Space - Opcode Definitions
```mermaid
classDiagram
    class "Pyc::Opcode" {
        <<enumeration>>
        STOP_CODE
        POP_TOP
        ...
        PYC_HAVE_ARG
        LOAD_CONST_A
        STORE_NAME_A
        ...
        PYC_LAST_OPCODE
        PYC_INVALID_OPCODE
    }
    note for "Pyc::Opcode" "Defined via bytecode_ops.inl X-macros"
```
Sources: [bytecode.h:7-18](), [bytecode_ops.inl:1-125]()

### Version-Specific Mapping

Python's bytecode has evolved significantly. The system handles this via `Pyc::ByteToOpcode`, which dispatches to version-specific mappers defined in the `bytes/` directory.

Title: Version-Specific Dispatch
```mermaid
flowchart LR
    subgraph "ByteToOpcode (bytecode.cpp)"
        direction TB
        Input["Raw Byte"] --> VerSwitch{"Switch(maj, min)"}
        VerSwitch --> v10["python_1_0_map()"]
        VerSwitch --> v27["python_2_7_map()"]
        VerSwitch --> v311["python_3_11_map()"]
        VerSwitch --> v313["python_3_13_map()"]
    end

    subgraph "Mapping Implementation (bytes/)"
        v10 --> Map10["bytes/python_1_0.cpp"]
        v313 --> Map313["bytes/python_3_13.cpp"]
    end

    Map10 --> Out["Pyc::Opcode Enum"]
    Map313 --> Out
```
Sources: [bytecode.cpp:71-116](), [bytes/bytecode_map.h:3-14](), [bytes/python_3_13.cpp:3-142]()

## Bytecode Traversal and Interpretation

### The bc_next Function

The `bc_next` function handles the "Wordcode" change introduced in Python 3.6, where every instruction is 2 bytes (1 byte opcode, 1 byte operand), as well as the legacy format where operands were only present for certain opcodes.

Title: Instruction Fetch Logic (bc_next)
```mermaid
flowchart TD
    Start["bc_next()"] --> GetOp["Read raw byte"]
    GetOp --> Map["Map to Pyc::Opcode"]
    Map --> VerCheck{"Version >= 3.6?"}
    
    VerCheck -->|"Yes (Wordcode)"| ReadArg1["Read 1-byte operand"]
    ReadArg1 --> ExtCheck36{"Is EXTENDED_ARG?"}
    ExtCheck36 -->|"Yes"| Loop36["Recurse/Shift operand"]
    ExtCheck36 -->|"No"| Done
    
    VerCheck -->|"No (Legacy)"| ArgCheck{"Opcode >= PYC_HAVE_ARG?"}
    ArgCheck -->|"Yes"| ReadArg2["Read 2-byte operand"]
    ArgCheck -->|"No"| Done
    
    ReadArg2 --> ExtCheckLegacy{"Is EXTENDED_ARG?"}
    ExtCheckLegacy -->|"Yes"| LoopLegacy["Shift and Add next arg"]
    ExtCheckLegacy -->|"No"| Done
```
Sources: [bytecode.cpp:279-303]()

## Disassembly and Metadata

### Disassembly Engine
`bc_disasm` converts the raw stream into human-readable text. It uses `print_const` to format Python objects (strings, tuples, dicts) associated with opcodes like `LOAD_CONST_A`.

### Python 3.11+ Exception Tables
Starting with Python 3.11, exception handling moved from opcodes like `SETUP_FINALLY` to a separate `bc_exceptiontable`. This table is parsed from the `PycCode` object and displayed after the disassembly.

Title: Metadata Processing
```mermaid
flowchart LR
    CodeObj["PycCode Object"] --> Disasm["bc_disasm()"]
    CodeObj --> ExcTable["bc_exceptiontable()"]
    Disasm --> OpName["OpcodeName()"]
    Disasm --> PConst["print_const()"]
```
Sources: [bytecode.h:33-36](), [bytecode.cpp:118-226](), [pycdas.cpp:154-160]()

## Version-Specific Opcode Features

The `bytecode_ops.inl` file acts as the central registry. Recent Python versions (3.11-3.13) introduced specialized opcodes like `CACHE` for the specializing interpreter and `INSTRUMENTED_` variants for debugging.

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Wordcode** | 2-byte fixed width fetch in `bc_next` | [bytecode.cpp:279-303]() |
| **X-Macros** | `OPCODE`, `OPCODE_A` in `bytecode_ops.inl` | [bytecode_ops.inl:1-125]() |
| **3.11 Tables** | `bc_exceptiontable` call in `pycdas` | [pycdas.cpp:157-160]() |
| **Mapping** | `BEGIN_MAP` / `MAP_OP` macros | [bytes/bytecode_map.h:3-14]() |

Sources: [bytecode_ops.inl:105-125](), [bytes/python_3_13.cpp:123-141](), [pycdas.cpp:157-160]()

---

# Page: Python Object Representation

# Python Object Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_numeric.cpp](pyc_numeric.cpp)
- [pyc_numeric.h](pyc_numeric.h)
- [pyc_object.cpp](pyc_object.cpp)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)
- [pyc_string.cpp](pyc_string.cpp)
- [pyc_string.h](pyc_string.h)

</details>



This document covers the system used by pycdc to represent Python objects found in bytecode files. The representation system enables accurate parsing and interpretation of Python objects across different Python versions, serving as a critical foundation for the decompilation process.

## Object Type Hierarchy

The pycdc decompiler uses a comprehensive class hierarchy to represent different Python object types that may be encountered in bytecode. All object types inherit from a common base class called `PycObject` [pyc_object.h:95-130]().

### C++ Class Hierarchy to Python Type Mapping
The following diagram bridges the C++ implementation classes to the Python types they represent.

```mermaid
classDiagram
    class PycObject {
        <<Base>>
        +int m_type
        +load(PycData*, PycModule*)
        +isEqual(PycRef)
    }
    class PycString {
        <<Python str/bytes>>
        +string m_value
        +print()
    }
    class PycCode {
        <<Python code>>
        +globals_t m_globalsUsed
        +exceptionTableEntries()
    }
    class PycSequence {
        <<Abstract>>
        +int m_size
    }
    class PycSimpleSequence {
        <<Python list/tuple/set>>
        +vector m_values
    }
    class PycDict {
        <<Python dict>>
        +vector m_values
    }

    PycObject <|-- PycString
    PycObject <|-- PycCode
    PycObject <|-- PycSequence
    PycObject <|-- PycDict
    PycSequence <|-- PycSimpleSequence
    PycSimpleSequence <|-- PycTuple
    PycSimpleSequence <|-- PycList
    PycSimpleSequence <|-- PycSet
    
    PycObject <|-- PycInt
    PycObject <|-- PycLong
    PycObject <|-- PycFloat
    PycFloat <|-- PycComplex
```

Sources: [pyc_object.h:95-153](), [pyc_string.h:9-35](), [pyc_numeric.h:9-113](), [pyc_sequence.h:8-71](), [pyc_code.h:23-121]()

## Base Object System

### PycObject
`PycObject` is the base class for all Python object representations. It provides reference counting via `m_refs`, which is managed through `addRef()` and `delRef()` [pyc_object.h:151-152](). It defines an enumeration `Type` that maps directly to Python marshal type markers, such as `TYPE_INT = 'i'` or `TYPE_CODE = 'c'` [pyc_object.h:97-130]().

### PycRef Template
The system uses `PycRef<T>` as a smart pointer to manage `PycObject` lifetimes [pyc_object.h:7-88]().
- **Casting**: It provides `cast<T>()` and `try_cast<T>()` which utilize `dynamic_cast` to safely navigate the object hierarchy [pyc_object.h:72-82]().
- **Type Checking**: The `type()` method on a `PycRef` returns the underlying object's type or `TYPE_NULL` if the reference is empty [pyc_object.h:156-159]().

Sources: [pyc_object.h:7-171]()

## Object Loading and Factory Functions

The creation of objects from a stream is handled by two primary functions:

1.  **`CreateObject(int type)`**: A factory function that instantiates the correct C++ class based on the Python type marker [pyc_object.cpp:14-69]().
2.  **`LoadObject(PycData* stream, PycModule* mod)`**: The entry point for deserialization. It reads the type byte, handles object referencing (via the `0x80` flag), and manages `TYPE_OBREF` for back-references in the marshal stream [pyc_object.cpp:71-89]().

### Deserialization Data Flow
This diagram illustrates how raw bytes from `PycData` are transformed into a `PycRef` hierarchy.

```mermaid
sequenceDiagram
    participant S as PycData (Stream)
    participant L as LoadObject()
    participant F as CreateObject()
    participant O as PycObject (Instance)
    participant M as PycModule (Context)

    L->>S: getByte()
    S-->>L: type_marker
    alt is TYPE_OBREF
        L->>S: get32()
        L->>M: getRef(index)
        M-->>L: existing_obj
    else standard type
        L->>F: CreateObject(type & 0x7F)
        F-->>L: new_obj
        opt type & 0x80
            L->>M: refObject(new_obj)
        end
        L->>O: load(S, M)
        O->>S: getBytes/get32/etc
    end
    L-->>L: return PycRef
```

Sources: [pyc_object.cpp:71-89](), [pyc_object.h:161-162]()

## Specific Type Implementations

### String Objects (`PycString`)
`PycString` handles multiple Python string representations, including ASCII, Unicode, and Interned variants [pyc_string.h:11-35]().
- **Interning**: During `load()`, if the type is interned (e.g., `TYPE_INTERNED`, `TYPE_ASCII_INTERNED`), the object is added to the `PycModule` intern table [pyc_string.cpp:44-46]().
- **References**: `TYPE_STRINGREF` allows a string to be loaded by looking up its index in the module's intern table [pyc_string.cpp:20-23]().
- **Formatting**: The `print()` method handles complex Python string escaping, including triple quotes and f-string brace doubling [pyc_string.cpp:59-156]().

Sources: [pyc_string.cpp:18-48](), [pyc_string.h:9-35]()

### Numeric Objects
The system distinguishes between several numeric representations:
- **`PycInt`**: Simple 32-bit integers [pyc_numeric.h:9-26]().
- **`PycLong`**: Arbitrary-precision integers stored as a `std::vector<int>`. It handles the legacy `TYPE_INT64` (Python 1.5-3.3) by converting it into a 4-digit long [pyc_numeric.cpp:18-36]().
- **`PycFloat`**: Stored as strings in older Python versions [pyc_numeric.h:47-60]().
- **`PycCFloat` / `PycCComplex`**: Represent binary floats (IEEE 754) introduced in Python 2.5 [pyc_numeric.h:77-113]().

Sources: [pyc_numeric.cpp:10-161](), [pyc_numeric.h:1-115]()

### Sequence and Mapping Objects
- **`PycSimpleSequence`**: Base for `PycTuple`, `PycList`, and `PycSet`. It recursively calls `LoadObject` for its elements [pyc_sequence.cpp:7-13]().
- **`PycTuple`**: Specialized to handle `TYPE_SMALL_TUPLE` (Python 3.4+), which uses an 8-bit length instead of 32-bit [pyc_sequence.cpp:35-45]().
- **`PycDict`**: Loads key-value pairs in a loop until a `NULL` key is encountered [pyc_sequence.cpp:49-59]().

Sources: [pyc_sequence.cpp:6-80](), [pyc_sequence.h:8-71]()

### Code Objects (`PycCode`)
`PycCode` represents the Python code object and is the most version-sensitive structure in the system.
- **Versioned Loading**: The `load()` method contains extensive logic to handle the changing marshal structure from Python 1.0 through 3.11+ [pyc_code.cpp:29-120]().
- **Exception Tables**: For Python 3.11+, it includes `exceptionTableEntries()`, which parses the variable-length integer (varint) encoded exception table into `PycExceptionTableEntry` objects [pyc_code.cpp:148-171]().
- **Flag Remapping**: Python 3.8 shifted future flags by 4 bits; `PycCode::load` automatically remaps these for consistency [pyc_code.cpp:67-72]().

Sources: [pyc_code.cpp:5-171](), [pyc_code.h:11-121]()

---

# Page: Tools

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

# Page: pycdas Disassembler

# pycdas Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode.cpp](bytecode.cpp)
- [bytecode.h](bytecode.h)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pycdas.cpp](pycdas.cpp)

</details>



pycdas is a command-line tool that disassembles Python bytecode (.pyc) files, converting the raw bytecode into a human-readable representation of the operations. Unlike the pycdc decompiler that produces Python source code, pycdas produces a low-level view of the bytecode instructions, making it useful for understanding and debugging Python's compilation process.

## Overview

```mermaid
flowchart LR
    subgraph "Input"
        PYC[".pyc File"]
        MARSHAL["Marshalled Code Object"]
    end
    
    subgraph "pycdas Process"
        LOAD["PycModule::loadFromFile"]
        MAP["Pyc::ByteToOpcode"]
        DISASM["bc_disasm"]
        FORMAT["output_object"]
    end
    
    subgraph "Output"
        RESULT["Disassembly Text"]
    end
    
    PYC --> LOAD
    MARSHAL -->|"-c -v version"| LOAD
    LOAD --> MAP
    MAP --> DISASM
    DISASM --> FORMAT
    FORMAT --> RESULT
```

Sources: [pycdas.cpp:251-348](), [bytecode.cpp:305-598](), [pyc_module.cpp:206-252]()

The pycdas disassembler serves as a valuable tool for:
- Inspecting compiled Python code.
- Understanding Python's bytecode execution model.
- Debugging issues in compiled Python code.
- Analyzing performance bottlenecks at the bytecode level.
- Examining differences between Python versions.

## Command-line Interface

The pycdas tool provides several command-line options to control its behavior:

| Option | Description |
|--------|-------------|
| `-o <filename>` | Write output to `<filename>` (default: stdout). [pycdas.cpp:280-285]() |
| `-c` | Specify loading a compiled code object (requires version setting). [pycdas.cpp:286-287]() |
| `-v <x.y>` | Specify a Python version for loading a compiled code object. [pycdas.cpp:288-294]() |
| `--pycode-extra` | Set `DISASM_PYCODE_VERBOSE` flag to show extra fields in PyCode object dumps. [pycdas.cpp:295-296]() |
| `--show-caches` | Set `DISASM_SHOW_CACHES` flag to show CACHE instructions in Python 3.11+. [pycdas.cpp:297-298]() |

Sources: [pycdas.cpp:251-304](), [bytecode.h:20-23]()

## Architecture and Process Flow

```mermaid
graph TD
    subgraph "Input Processing"
        PycFile[".pyc File"] --> PycModule_loadFromFile["PycModule::loadFromFile()"]
        MarshalFile["Marshalled Code Object"] --> PycModule_loadFromMarshalledFile["PycModule::loadFromMarshalledFile()"]
    end
    
    subgraph "Version Detection"
        PycModule_loadFromFile --> VersionDetect["PycModule::setVersion()"]
        ManualVersion["Manual Version Specification"] -->|"-v option"| PycModule_loadFromMarshalledFile
    end
    
    subgraph "Disassembly Process"
        PycModule_loadFromFile --> CodeObject["PycRef&lt;PycCode&gt;"]
        CodeObject --> Disassembler["bc_disasm()"]
        BytecodeMapping["Pyc::ByteToOpcode()"] --> Disassembler
        Disassembler --> OutputFormatter["output_object()"]
    end
    
    OutputFormatter --> DisassemblyOutput["Formatted Disassembly"]
```

Sources: [pycdas.cpp:251-348](), [bytecode.cpp:305-598](), [pyc_module.cpp:5-190](), [pyc_module.cpp:206-252]()

### Core Components

1.  **PycModule**: Loads and parses .pyc files, detecting the Python version from the magic number [pyc_module.cpp:206-235]().
2.  **ByteToOpcode**: Maps raw bytecode bytes to opcode enumerations based on Python version [bytecode.cpp:71-116]().
3.  **bc_disasm**: Main disassembly function that processes each instruction by iterating through the `PycCode` buffer [bytecode.cpp:305-598]().
4.  **output_object**: Recursively formats different Python objects (code, constants, etc.) for human-readable output [pycdas.cpp:79-249]().

## Bytecode Processing

```mermaid
flowchart LR
    subgraph "Bytecode Translation"
        RawByte["Raw Bytecode Byte"] -->|"Pyc::ByteToOpcode"| Opcode["Mapped Opcode"]
        Opcode -->|"Pyc::OpcodeName"| ReadableName["Human-Readable Name"]
    end
    
    subgraph "Operand Processing"
        RawOperand["bc_next()"] --> ProcessedOperand["Operand Value"]
        CodeContext["PycCode Context"] --> ProcessedOperand
    end
    
    ReadableName --> FormattedInstruction["Formatted Instruction"]
    ProcessedOperand --> FormattedInstruction
```

Sources: [bytecode.cpp:43-69](), [bytecode.cpp:71-116](), [bytecode.h:32]()

### Recursive Traversal and Circular Reference Detection
The `output_object` function performs a recursive traversal of Python objects. To prevent infinite loops in malformed or complex files, it maintains an `out_seen` set of `PycObject` pointers to detect circular references [pycdas.cpp:77-92]().

### Verbose Disassembly Flags
- **DISASM_PYCODE_VERBOSE**: When enabled (via `--pycode-extra`), pycdas outputs additional metadata such as `First Line` number and the raw `Line Number Table` object [pycdas.cpp:162-166](). For Python 3.11+, it also displays `Locals+Kinds` [pycdas.cpp:135-138]().
- **DISASM_SHOW_CACHES**: In Python 3.11+, many instructions are followed by `CACHE` slots. By default, pycdas suppresses these for readability, but they can be toggled on with this flag [bytecode.cpp:333-335]().

Sources: [pycdas.cpp:79-249](), [bytecode.h:20-23]()

## Disassembly Output Format

The disassembly output is hierarchically structured. Code object metadata is formatted using `iprintf` and `iputs` for consistent indentation [pycdas.cpp:54-75]().

### Code Object Metadata
For `PycObject::TYPE_CODE`, the disassembler outputs:
- **Qualified Name**: For Python 3.11+ [pycdas.cpp:101-102]().
- **Positional-Only Arg Count**: For Python 3.8+ [pycdas.cpp:104-105]().
- **Flags**: Decoded into human-readable strings like `CO_OPTIMIZED` or `CO_GENERATOR` using `print_coflags` [pycdas.cpp:30-52](), [pycdas.cpp:119]().
- **Exception Table**: For Python 3.11+, processed via `bc_exceptiontable` [pycdas.cpp:157-160]().

### Constant Formatting
Constants are formatted via `print_const`, which recursively handles sequences (Tuples, Lists, Sets, Dicts) and handles Python 3 strings vs Python 2 bytes [bytecode.cpp:118-245]().

Sources: [pycdas.cpp:94-168](), [bytecode.cpp:118-245]()

## Multi-Version Python Support

pycdas supports a wide range of Python versions from 1.0 to 3.13.

### Version Mapping
The `Pyc::ByteToOpcode` function acts as a dispatcher, calling version-specific mapping functions (e.g., `python_3_13_map`) defined in the `bytes/` directory [bytecode.cpp:71-116](). These maps translate the raw byte from the `.pyc` file into a stable internal `Opcode` enum [bytecode.h:7-18]().

### Version-Specific Logic
- **Python 3.6+**: Handles "wordcode" where instructions are 2 bytes [bytecode.cpp:319]().
- **Python 3.11+**: Handles inline caches and the new exception table format [bytecode.cpp:333](), [bytecode.cpp:590]().
- **Python 3.12+**: Logic for `RESUME` opcodes and changed internal structure for locals [pycdas.cpp:127-132]().

Sources: [bytecode.cpp:11-41](), [pyc_module.cpp:192-204](), [CMakeLists.txt:37-64](), [bytes/python_3_13.cpp:3-142]()

---

# Page: pycdc Decompiler

# pycdc Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [ASTree.h](ASTree.h)
- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [data.cpp](data.cpp)
- [data.h](data.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pycdc.cpp](pycdc.cpp)

</details>



## Introduction

The `pycdc` decompiler is a command-line tool designed to transform Python bytecode files (`.pyc`) back into human-readable Python source code. It is part of the Decompyle++ repository, which also includes a bytecode disassembler (`pycdas`).

This tool handles the binary ingestion of bytecode via `PycFile` or `PycBuffer`, identifies the Python version via magic numbers, and executes a pipeline consisting of `BuildFromCode` to generate an Abstract Syntax Tree (AST) and `print_src` to serialize that AST back into Python source.

Sources: [pycdc.cpp:1-104](), [ASTree.h:1-12]()

## Command-line Usage

`pycdc` accepts `.pyc` files or marshalled code objects as input and outputs decompiled Python source code.

### Options

| Option | Description |
|--------|-------------|
| `-o <filename>` | Write output to the specified file (default: `stdout`). [pycdc.cpp:21-34]() |
| `-c` | Specify loading a compiled code object (marshalled). Requires the version to be set. [pycdc.cpp:35-36]() |
| `-v <x.y>` | Specify a Python version (e.g., `3.10`) for loading a compiled code object. [pycdc.cpp:37-43]() |
| `--help` or `-h` | Display help information and usage instructions. [pycdc.cpp:44-51]() |

Sources: [pycdc.cpp:12-60]()

## Decompilation Pipeline

The decompilation process is managed by the `decompyle` function, which orchestrates the transition from raw binary data to a structured AST and finally to formatted source code.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Binary Ingestion"
        FILE["input.pyc"] --> PFILE["PycFile"]
        BUFF["Memory Buffer"] --> PBUFF["PycBuffer"]
    end

    subgraph "Object Model"
        PFILE --> PMOD["PycModule"]
        PBUFF --> PMOD
        PMOD --> PCODE["PycCode Object"]
    end

    subgraph "Decompilation Engine"
        PCODE --> BFC["BuildFromCode()"]
        BFC --> AST["ASTNode Tree"]
        AST --> PS["print_src()"]
    end

    PS --> SRC["Python Source Code"]

    style PMOD stroke-width:2px
    style BFC stroke-width:2px
    style PS stroke-width:2px
```
Sources: [pycdc.cpp:62-98](), [ASTree.h:6-9](), [data.h:28-58]()

### Pipeline Stages

1.  **Binary Ingestion (`PycFile`/`PycBuffer`)**: `pycdc` uses `PycFile` to read from disk or `PycBuffer` to wrap memory-mapped bytecode. These classes inherit from `PycData` and provide endian-aware methods like `get32()` to extract magic numbers and headers. [data.cpp:7-93]()
2.  **Version Detection**: `PycModule::loadFromFile` reads the first 4 bytes (magic number) and calls `setVersion()` to determine the major and minor Python versions. [pyc_module.cpp:5-235]()
3.  **AST Construction (`BuildFromCode`)**: This is the core emulation loop. It iterates through bytecode, maintains a `FastStack` of `ASTNode` objects, and resolves control flow blocks (loops, try/except). [ASTree.cpp:76-103]()
4.  **Serialization (`print_src`)**: Traverses the resulting `ASTNode` tree and writes the corresponding Python syntax to the output stream. [ASTree.h:7]()

## Internal Architecture

### AST Node Hierarchy
The decompiler represents Python constructs as a hierarchy of `ASTNode` subclasses.

```mermaid
classDiagram
    class ASTNode {
        <<Abstract>>
        +Type m_type
        +type() int
        +addRef()
        +delRef()
    }
    class ASTBlock {
        +BlkType m_blktype
        +list_t m_nodes
        +append(ASTNode)
    }
    class ASTBinary {
        +BinOp m_op
        +ASTNode m_left
        +ASTNode m_right
    }
    class ASTFunction {
        +ASTNode m_code
        +defarg_t m_defargs
    }

    ASTNode <|-- ASTBlock
    ASTNode <|-- ASTBinary
    ASTNode <|-- ASTObject
    ASTNode <|-- ASTFunction
    ASTBlock <|-- ASTCondBlock
    ASTBlock <|-- ASTContainerBlock
```
Sources: [ASTNode.h:10-255]()

### Execution State Management
During `BuildFromCode`, the decompiler maintains several critical structures:
*   **`FastStack stack`**: Emulates the Python virtual machine stack, storing `PycRef<ASTNode>` instead of actual objects. [ASTree.cpp:80]()
*   **`std::stack<PycRef<ASTBlock>> blocks`**: Tracks nested scopes (e.g., a `while` block inside an `if` block). [ASTree.cpp:83]()
*   **`stackhist_t stack_hist`**: Stores stack states to facilitate reconstruction of complex expressions and branching. [ASTree.cpp:81]()

## Version-Specific Logic

`pycdc` supports Python versions from 1.0 to 3.13. It handles structural changes in bytecode across versions:

*   **Unicode Flags**: For versions 1.6 through 2.7, `pycdc` detects if the `-U` (Unicode) flag was used by checking if the magic number is incremented by 1. [pyc_module.cpp:32-95]()
*   **Python 3.11+ Exception Tables**: `BuildFromCode` checks for `exceptionTableEntries()` in `PycCode` and uses them to initialize `ASTContainerBlock` and `ASTBlock::BLK_TRY` nodes. [ASTree.cpp:99-141]()
*   **Opcode Mapping**: The system uses a version-specific mapping (e.g., `bytes/python_3_13.cpp`) to translate raw byte values into normalized opcodes defined in `bytecode_ops.inl`. [bytes/python_3_13.cpp:3-142](), [bytecode_ops.inl:1-125]()

## Error Handling and Debugging

### Malformed Bytecode
The decompiler handles malformed or truncated bytecode through:
*   **Unexpected EOF**: `PycFile` and `PycBuffer` will print an error to `stderr` and call `std::exit(1)` if a read operation fails due to truncated data. [data.cpp:56-61](), [data.cpp:75-82]()
*   **Invalid Magic**: `PycModule::loadFromFile` checks the validity of the magic number; if unknown, it marks the module as invalid and `pycdc` aborts. [pyc_module.cpp:214-217](), [pycdc.cpp:86-89]()
*   **Exception Catching**: The `main` function wraps the `decompyle` call in a try-catch block to report runtime errors during AST construction or printing. [pycdc.cpp:96-101]()

### Debugging Flags
Developers can enable verbose debugging via CMake options:
*   `ENABLE_BLOCK_DEBUG`: Prints block entry/exit and current bytecode position to `stderr`. [CMakeLists.txt:8](), [ASTree.cpp:104-115]()
*   `ENABLE_STACK_DEBUG`: Prints the current depth of the `stack_hist` during processing. [CMakeLists.txt:9](), [ASTree.cpp:106-108]()

Sources: [CMakeLists.txt:7-17](), [pycdc.cpp:96-101](), [data.cpp:53-82]()

---

# Page: Multi-Version Python Support

# Multi-Version Python Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/bytecode_map.h](bytes/bytecode_map.h)
- [bytes/python_1_0.cpp](bytes/python_1_0.cpp)
- [bytes/python_1_1.cpp](bytes/python_1_1.cpp)
- [bytes/python_2_0.cpp](bytes/python_2_0.cpp)
- [bytes/python_3_11.cpp](bytes/python_3_11.cpp)
- [bytes/python_3_12.cpp](bytes/python_3_12.cpp)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)

</details>



This document explains how pycdc supports decompiling Python bytecode from multiple Python versions (1.0 through 3.13). It covers the version detection mechanism, bytecode mapping system, and operational differences between Python versions that the decompiler accounts for.

## Version Detection System

Python bytecode files (`.pyc`) contain a magic number in their header that identifies the Python version that created the file. The pycdc system uses these magic numbers to determine the appropriate bytecode handling approach.

### Magic Number Mapping

The magic numbers for all supported Python versions are defined as constants in the `PycMagic` enum:

```mermaid
flowchart TD
    subgraph "PycModule::loadFromFile"
        PYC["PYC File"] --> HEADER["Read 32-bit Magic"]
        HEADER --> SET_VER["setVersion(magic)"]
        SET_VER --> SWITCH["Switch(magic)"]
        SWITCH --> V1["MAGIC_1_0...MAGIC_1_5"]
        SWITCH --> V2["MAGIC_1_6...MAGIC_2_7"]
        SWITCH --> V3["MAGIC_3_0...MAGIC_3_13"]
        V1 --> DONE["Set m_maj, m_min"]
        V2 --> UNICODE["Check magic+1 (Unicode Mode)"]
        V3 --> DONE
        UNICODE --> DONE
    end
```

The magic numbers are defined in `pyc_module.h` [pyc_module.h:7-41](). When loading a `.pyc` file via `PycModule::loadFromFile` [pyc_module.cpp:206-213](), the system reads this 32-bit value and dispatches it to `PycModule::setVersion` [pyc_module.cpp:5-190]().

### Header Structure Evolution
The header format has changed significantly over time, which `PycModule` handles during the loading process:
*   **Python < 3.3**: Magic (4 bytes) + Timestamp (4 bytes).
*   **Python 3.3 - 3.6**: Added a 4-byte Size field [pyc_module.cpp:230-231]().
*   **Python 3.7+**: Added PEP 552 support with a 4-byte Flags field. If the lowest bit is set, it uses a 64-bit hash instead of a timestamp/size [pyc_module.cpp:220-232]().

For details, see [Version Detection and Module Loading](#4.1).

Sources: [pyc_module.h:7-41](), [pyc_module.cpp:5-190](), [pyc_module.cpp:206-235]()

## Bytecode Mapping System

Each Python version has its own set of bytecode operations (opcodes) with different numeric values. The system maps these version-specific opcodes to a common internal representation.

### Opcode Mapping Process

The central dispatch mechanism is `ByteToOpcode` in `bytecode.cpp`, which routes to version-specific maps defined in the `bytes/` directory.

```mermaid
flowchart LR
    BC["Bytecode Value (uint8)"] --> BTO["ByteToOpcode(maj, min, val)"]
    BTO --> DISPATCH{"Switch(maj, min)"}
    DISPATCH --> M10["python_1_0_map"]
    DISPATCH --> M313["python_3_13_map"]
    M10 --> INT["Internal Pyc::Opcode Enum"]
    M313 --> INT
```

These maps are generated using macros defined in `bytecode_map.h` [bytes/bytecode_map.h:3-14](). For example, `bytes/python_3_13.cpp` maps opcode `36` to the internal `Pyc::RETURN_VALUE` [bytes/python_3_13.cpp:39]().

For details, see [Version-Specific Opcode Maps](#4.2).

Sources: [bytecode.cpp:71-116](), [bytes/bytecode_map.h:1-15](), [bytes/python_3_13.cpp:1-142]()

## Code Object Evolution

The `PycCode::load` function is the primary site for handling structural changes in Python's `code` object (the internal representation of a compiled function or module).

### Marshal Structure Comparison
The following table illustrates how the `PycCode` object is deserialized based on the version [pyc_code.cpp:5-27]():

| Field | Python 1.0 | Python 2.3 | Python 3.8 | Python 3.11 |
| :--- | :--- | :--- | :--- | :--- |
| `argcount` | N/A | `get32()` | `get32()` | `get32()` |
| `posonlyargc` | N/A | N/A | `get32()` | `get32()` |
| `nlocals` | N/A | `get32()` | `get32()` | N/A (merged) |
| `exceptiontable`| N/A | N/A | N/A | `LoadObject()` |

### Major Structural Shifts
*   **Python 3.6 (Wordcode)**: Instructions shifted from variable-length (1 or 3 bytes) to fixed 2-byte "words" [bytecode.cpp:279-281]().
*   **Python 3.11 (Exception Tables)**: Introduced a dedicated `exceptiontable` [pyc_code.cpp:116-119]() and a variable-length integer parsing utility `_parse_varint` [pyc_code.cpp:132-146]() to decode it.
*   **Python 3.12 (Adaptive Instructions)**: Increased use of `CACHE` opcodes [bytecode_ops.inl:105]() which must be skipped during disassembly.

Sources: [pyc_code.cpp:29-120](), [pyc_code.cpp:132-171](), [pyc_code.h:23-50]()

## Supported Python Versions

The current implementation supports Python versions from 1.0 through 3.13.

| Major Version | Supported Range | Logic Pointer |
| :--- | :--- | :--- |
| **1.x** | 1.0 - 1.6 | [pyc_module.cpp:195-196]() |
| **2.x** | 2.0 - 2.7 | [pyc_module.cpp:197-198]() |
| **3.x** | 3.0 - 3.13 | [pyc_module.cpp:199-200]() |

The `PycModule::isSupportedVersion` function provides a runtime check for these ranges [pyc_module.cpp:192-204]().

Sources: [pyc_module.cpp:192-204](), [CMakeLists.txt:37-64]()

## Opcodes and Their History

The system maintains a comprehensive list of all Python bytecode operations across all versions in `bytecode_ops.inl`. This file uses an X-Macro pattern where `OPCODE(NAME)` is defined by the includer to generate enums, strings, or logic.

```cpp
/* Example from bytecode_ops.inl */
OPCODE(STOP_CODE)                       // Python 1.0 - 3.2
OPCODE(POP_TOP)                         // Python 1.0 ->
OPCODE(BINARY_POWER)                    // Python 1.4 - 3.10
OPCODE(CACHE)                           // Python 3.11 ->
```

Sources: [bytecode_ops.inl:1-125]()

## Adding Support for New Python Versions

To add support for a new Python version (e.g., Python 3.14), the following steps are required:

1.  **Define Magic**: Add the new `MAGIC_X_Y` constant to `PycMagic` [pyc_module.h:7-41]().
2.  **Update Detection**: Add a case to `PycModule::setVersion` [pyc_module.cpp:5-190]().
3.  **Create Map**: Add `bytes/python_X_Y.cpp` and populate it with `MAP_OP` macros [bytes/python_3_13.cpp:1-142]().
4.  **Register Map**: Add the new file to `pycxx` library in `CMakeLists.txt` [CMakeLists.txt:37-64]() and add a dispatch case in `ByteToOpcode` [bytecode.cpp:71-116]().
5.  **Adjust Loading**: If the `code` object structure changed, update `PycCode::load` [pyc_code.cpp:29-120]().

Sources: [pyc_module.h:7-41](), [pyc_module.cpp:5-190](), [bytecode.cpp:71-116](), [CMakeLists.txt:37-64]()

---

# Page: Version Detection and Module Loading

# Version Detection and Module Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)

</details>



The `PycModule` class serves as the entry point for the pycdc ingestion pipeline. It is responsible for identifying the Python version of a compiled bytecode file (`.pyc`), validating its header, and orchestrating the deserialization of the root `PycCode` object.

## The Loading Pipeline

The loading process is divided into two primary paths: `loadFromFile`, which handles standard `.pyc` files with headers, and `loadFromMarshalledFile`, which handles raw marshalled data where the version is provided externally.

### 1. Magic Number Extraction
The first 4 bytes of a `.pyc` file contain the magic number. This number is mapped to a specific Python version using the `PycMagic` enum [pyc_module.h:7-41](). The `setVersion` function performs a switch-case on this magic number to set the internal `m_maj` (major) and `m_min` (minor) version fields [pyc_module.cpp:5-190]().

### 2. Header Validation and PEP 552
Starting with Python 3.7, the header format was expanded under PEP 552 to support hash-based source validation. `PycModule` detects this by checking if the version is 3.7 or higher and reading a flags field [pyc_module.cpp:220-221]().

*   **Hash-based (Flag 0x1):** If the bitwise flag is set, two 32-bit values representing the source hash are consumed and ignored [pyc_module.cpp:223-226]().
*   **Timestamp-based:** Otherwise, a 32-bit timestamp is read. For Python 3.3+, an additional 32-bit size field is also consumed [pyc_module.cpp:228-231]().

### 3. Version Support Check
The `isSupportedVersion` static method validates whether the detected major and minor versions are within the range supported by the decompiler [pyc_module.cpp:192-204]().

### 4. Root Object Loading
Once the header is processed, the remaining data is passed to `LoadObject`, which recursively deserializes the bytecode into a `PycRef<PycCode>` [pyc_module.cpp:234]().

## Loading Logic Flow

The following diagram illustrates the data flow from a file on disk into the internal `PycModule` representation.

**Figure 1: PycModule Ingestion Pipeline**
```mermaid
graph TD
    A["File (.pyc)"] --> B["PycFile in(filename)"]
    B --> C["in.get32()"]
    C --> D["PycModule::setVersion(magic)"]
    D --> E{"isValid()?"}
    E -- "No" --> F["Error: Bad MAGIC"]
    E -- "Yes" --> G{"Version >= 3.7?"}
    G -- "Yes" --> H["Read flags (in.get32)"]
    H --> I{"flags & 0x1?"}
    I -- "Yes (Hash)" --> J["Skip 8 bytes (Hash)"]
    I -- "No (Time)" --> K["Skip 4 bytes (Time)"]
    K --> L{"Version >= 3.3?"}
    L -- "Yes" --> M["Skip 4 bytes (Size)"]
    L -- "No" --> N
    J --> N
    G -- "No" --> K
    N["LoadObject(&in, this)"] --> O["m_code.cast<PycCode>()"]
    O --> P["PycModule Ready"]
```
Sources: [pyc_module.cpp:206-235](), [pyc_module.h:43-93]()

## Key Code Entities

The loading system relies on the interaction between the file stream wrapper and the module metadata container.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `PycMagic` | Enum containing hardcoded magic numbers for Python 1.0 through 3.13. | [pyc_module.h:7-41]() |
| `PycModule` | Main container for a Python module, holding version info and interned strings. | [pyc_module.h:43-93]() |
| `setVersion` | Maps `PycMagic` to `m_maj` and `m_min` integers. | [pyc_module.cpp:5-190]() |
| `loadFromFile` | Parses the `.pyc` header (magic, timestamp, size/hash) and starts object loading. | [pyc_module.cpp:206-235]() |
| `isSupportedVersion` | Returns true if the version is within 1.0-1.6, 2.0-2.7, or 3.0-3.12. | [pyc_module.cpp:192-204]() |

### Code-to-Logic Mapping

This diagram bridges the natural language concept of "Version Detection" to the specific C++ functions and variables that implement it.

**Figure 2: Version Detection Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        V_DET["Version Detection"]
        H_VAL["Header Validation"]
        U_SEL["Unicode Selection"]
    end

    subgraph "Code Entities (pyc_module.cpp)"
        SV["setVersion(magic)"]
        LFF["loadFromFile(filename)"]
        MMAJ["m_maj"]
        MMIN["m_min"]
        MUNI["m_unicode"]
    end

    V_DET --> SV
    SV --> MMAJ
    SV --> MMIN
    H_VAL --> LFF
    U_SEL --> MUNI
    
    LFF -- "calls" --> SV
```
Sources: [pyc_module.cpp:5-10](), [pyc_module.cpp:206-213](), [pyc_module.h:87-88]()

## Version-Specific Module Flags

`PycModule` tracks several flags that change behavior based on the detected version:

1.  **Unicode Support:** In versions 1.6 through 2.7, Python used a "Unicode Increment" where the magic number was increased by 1 if the interpreter was built in Unicode mode [pyc_module.cpp:32-95](). Python 3.0 and above are always treated as Unicode [pyc_module.cpp:97-184]().
2.  **Interning:** The module maintains a vector of interned strings (`m_interns`) and object references (`m_refs`) to handle `TYPE_INTERNED` and `TYPE_OBREF` objects during the `LoadObject` phase [pyc_module.h:91-92]().
3.  **String Behavior:** The `strIsUnicode` and `internIsBytes` methods use the version and the root code object's flags (e.g., `CO_FUTURE_UNICODE_LITERALS`) to determine how string data should be interpreted during decompilation [pyc_module.h:63-71]().

## Load Paths Comparison

| Feature | `loadFromFile` | `loadFromMarshalledFile` |
| :--- | :--- | :--- |
| **Input** | Filename only | Filename + Major + Minor |
| **Magic Number** | Extracted from file | Ignored |
| **Header Fields** | Consumes timestamp/size/hash | No header expected |
| **Validation** | Checks magic against `PycMagic` | Checks version via `isSupportedVersion` |
| **Use Case** | Standard `.pyc` files | Embedded/Raw marshalled bytecode |

Sources: [pyc_module.cpp:206-235](), [pyc_module.cpp:237-252]()

---

# Page: Version-Specific Opcode Maps

# Version-Specific Opcode Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/bytecode_map.h](bytes/bytecode_map.h)
- [bytes/python_1_0.cpp](bytes/python_1_0.cpp)
- [bytes/python_1_1.cpp](bytes/python_1_1.cpp)
- [bytes/python_2_7.cpp](bytes/python_2_7.cpp)
- [bytes/python_3_10.cpp](bytes/python_3_10.cpp)
- [bytes/python_3_11.cpp](bytes/python_3_11.cpp)
- [bytes/python_3_12.cpp](bytes/python_3_12.cpp)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)

</details>



Python bytecode is not stable across versions; opcodes are frequently added, removed, or reassigned to different numeric values between releases. To handle this, `pycdc` utilizes a modular architecture in the `bytes/` directory to define version-specific lookup tables that map raw byte values to internal operation identifiers.

## The Architecture of `bytes/`

The system decouples the numeric value of an opcode (which varies by Python version) from its semantic meaning within the decompiler. This is achieved through three primary components:

1.  **`bytecode_ops.inl`**: A central registry using X-Macros to define every opcode supported by `pycdc` across all Python versions.
2.  **`bytes/bytecode_map.h`**: Defines the macros used to build version-specific translation functions.
3.  **`bytes/python_X_Y.cpp`**: Individual implementation files for every supported Python version (e.g., `python_2_7.cpp`, `python_3_11.cpp`) that map numeric bytes to the central registry.

### Mapping Data Flow

The following diagram illustrates how a raw byte from a `.pyc` file is translated into a constant used by the decompiler's logic.

**Opcode Translation Flow**
```mermaid
graph TD
    subgraph "File Space"
        Byte["Raw Byte (e.g., 0x64)"]
    end

    subgraph "Dispatch Logic"
        ByteToOpcode["ByteToOpcode(major, minor, byte)"]
    end

    subgraph "Version Maps (bytes/ directory)"
        Map10["python_1_0_map(id)"]
        Map27["python_2_7_map(id)"]
        Map313["python_3_13_map(id)"]
    end

    subgraph "Registry (bytecode_ops.inl)"
        PycOp["Pyc::LOAD_CONST_A"]
    end

    Byte --> ByteToOpcode
    ByteToOpcode -- "major=2, minor=7" --> Map27
    ByteToOpcode -- "major=3, minor=13" --> Map313
    Map27 -- "case 100" --> PycOp
    Map313 -- "case 83" --> PycOp
```
**Sources:** [bytes/python_1_0.cpp:1-90](), [bytes/python_2_7.cpp:1-124](), [bytes/python_3_13.cpp:1-143](), [bytes/bytecode_map.h:1-15]()

---

## The Central Opcode Registry

The file `bytecode_ops.inl` serves as the single source of truth for all opcode names used in the codebase. It uses the `OPCODE` macro to list operations. This file is included within an `enum` definition in `bytecode.h` (not provided in snippet, but implied by the `Pyc::` namespace) to generate unique integer IDs for each operation.

| Opcode Example | Version Range Notes |
| :--- | :--- |
| `STOP_CODE` | Python 1.0 - 3.2 [bytecode_ops.inl:2]() |
| `BINARY_ADD` | Python 1.0 - 3.10 [bytecode_ops.inl:18]() |
| `SETUP_ANNOTATIONS` | Python 3.6 -> [bytecode_ops.inl:85]() |
| `CACHE` | Python 3.11 -> [bytecode_ops.inl:105]() |

**Sources:** [bytecode_ops.inl:1-125]()

---

## Implementation of Version Maps

Each version-specific file in `bytes/` (e.g., `python_3_12.cpp`) implements a function named `python_maj_min_map`. These files use macros defined in `bytecode_map.h` to create a switch statement that performs the lookup.

### Macro Definitions
The macros in `bytecode_map.h` simplify the boilerplate required for hundreds of opcodes:
*   `BEGIN_MAP(maj, min)`: Opens a function `int python_maj_min_map(int id)` and starts a `switch(id)`. [bytes/bytecode_map.h:3-6]()
*   `MAP_OP(op, name)`: Creates a `case op: return Pyc::name;` entry. [bytes/bytecode_map.h:8-9]()
*   `END_MAP()`: Closes the switch with a `default` returning `PYC_INVALID_OPCODE`. [bytes/bytecode_map.h:11-14]()

### Example: Python 3.13 Map
In `python_3_13.cpp`, the mapping reflects the massive changes in recent Python versions, including "Instrumented" opcodes for PEP 669.

```cpp
BEGIN_MAP(3, 13)
    MAP_OP(0, CACHE)
    MAP_OP(32, POP_TOP)
    MAP_OP(83, LOAD_CONST_A) // Note the '_A' suffix for opcodes with arguments
    // ...
    MAP_OP(244, INSTRUMENTED_CALL_A)
END_MAP()
```
**Sources:** [bytes/python_3_13.cpp:3-142](), [bytes/bytecode_map.h:3-14]()

---

## Runtime Dispatch and Module Integration

The `PycModule` class is responsible for detecting the Python version from the `.pyc` header magic number and ensuring the correct map is used during disassembly or decompilation.

### Version Detection
The `PycModule::setVersion` function maps the 32-bit magic number to major and minor version integers.
*   **Legacy Versions**: Versions 1.6 through 2.7 use a bit-shift or increment logic to indicate "Unicode mode" (e.g., `MAGIC_2_7 + 1`). [pyc_module.cpp:89-95]()
*   **Modern Versions**: Python 3.2+ stopped using the unicode increment, as they are unicode-by-default. [pyc_module.cpp:109-114]()

### Code Entity Association
The following diagram maps the high-level loading process to the specific C++ entities involved in the opcode dispatch.

**Code Entity Map: Header to Opcode Dispatch**
```mermaid
classDiagram
    class PycModule {
        -int m_maj
        -int m_min
        +loadFromFile(char* filename)
        +setVersion(uint magic)
    }
    class PycFile {
        +get32() uint
    }
    class ByteToOpcode {
        <<Global Function>>
        +ByteToOpcode(int maj, int min, int byte)
    }
    class VersionMap {
        <<Namespace bytes/>>
        +python_3_11_map(int id)
        +python_3_12_map(int id)
    }

    PycModule ..> PycFile : Uses to read MAGIC [pyc_module.cpp:213]
    PycModule --> PycModule : setVersion(magic) [pyc_module.cpp:5]
    PycModule ..> ByteToOpcode : Dispatches with m_maj, m_min
    ByteToOpcode ..> VersionMap : Calls specific python_X_Y_map
```
**Sources:** [pyc_module.cpp:5-190](), [pyc_module.cpp:206-235](), [pyc_module.h:43-93]()

### Supported Versions
The project maintains a comprehensive list of supported versions in `PycModule::isSupportedVersion`:
*   **Python 1.x**: 1.0 through 1.6 [pyc_module.cpp:195-196]()
*   **Python 2.x**: 2.0 through 2.7 [pyc_module.cpp:197-198]()
*   **Python 3.x**: 3.0 through 3.12 (with 3.13 support present in `bytes/` files) [pyc_module.cpp:199-200]()

**Sources:** [pyc_module.cpp:192-204](), [CMakeLists.txt:37-64]()

---

# Page: Testing System

# Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [FastStack.h](FastStack.h)
- [README.markdown](README.markdown)
- [scripts/token_dump](scripts/token_dump)
- [tests/compiled/f-string.3.7.pyc](tests/compiled/f-string.3.7.pyc)
- [tests/compiled/test_loops3.3.12.pyc](tests/compiled/test_loops3.3.12.pyc)
- [tests/compiled/unicode_future.2.6.pyc](tests/compiled/unicode_future.2.6.pyc)
- [tests/compiled/unicode_future.2.7.pyc](tests/compiled/unicode_future.2.7.pyc)
- [tests/input/f-string.py](tests/input/f-string.py)
- [tests/input/test_loops3.py](tests/input/test_loops3.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tokenized/f-string.txt](tests/tokenized/f-string.txt)
- [tests/tokenized/test_loops3.txt](tests/tokenized/test_loops3.txt)

</details>



## Purpose and Scope

The Testing System in the pycdc repository is designed to verify the correctness of Python bytecode decompilation across multiple Python versions. It provides infrastructure to systematically test the decompiler against various Python language constructs and features, ensuring that bytecode can be accurately converted back to human-readable source code.

This page documents the testing architecture, including how tests are structured, executed, and validated through tokenized comparison rather than direct text comparison. For details on the execution flow, see [Test Pipeline and Infrastructure](#5.1). For a survey of the features tested, see [Test Case Coverage](#5.2).

Sources: [tests/run_tests.py:1-139](), [README.markdown:29-30]()

## Overview of the Testing Architecture

The testing system takes a systematic approach to verify decompilation correctness without being sensitive to formatting differences like whitespace or minor syntax variations.

### System Flow: Source to Validation
```mermaid
flowchart TD
    subgraph "Test Inputs"
        Input["Input Python Source"]
        Compiled["Compiled .pyc Files<br>(Multiple Python Versions)"]
        Tokenized["Expected Tokenized Output"]
    end
    
    subgraph "Test Execution"
        RunTests["run_tests.py"]
        PYCDC["pycdc Decompiler"]
        TokenDump["token_dump Script"]
    end
    
    subgraph "Test Outputs"
        DecompiledSource["Decompiled Source Code"]
        TokenizedOutput["Tokenized Decompiled Code"]
        TestResults["Test Results"]
    end
    
    Input --> |"compile to bytecode"| Compiled
    Input --> |"tokenize"| Tokenized
    
    Compiled --> RunTests
    RunTests --> PYCDC
    PYCDC --> DecompiledSource
    DecompiledSource --> TokenDump
    TokenDump --> TokenizedOutput
    
    Tokenized --> |"compare"| TokenizedOutput
    TokenizedOutput --> |"match?"| TestResults
```

Sources: [tests/run_tests.py:14-53](), [scripts/token_dump:1-271]()

## Test Directory Structure

The testing system organizes test files across several directories:

| Directory | Purpose |
|-----------|---------|
| `tests/input/` | Original Python source files that serve as reference implementations. [tests/input/f-string.py:1-38]() |
| `tests/compiled/` | Compiled Python bytecode (`.pyc`) files generated for different Python versions. [tests/compiled/f-string.3.7.pyc:1-14]() |
| `tests/tokenized/` | Expected tokenized output for successful decompilation. [tests/tokenized/f-string.txt:1-33]() |
| `tests/xfail/` | Bytecode files that are expected to fail or produce incorrect results. [tests/run_tests.py:68-69]() |
| `tests-out/` | Generated during testing to store decompilation results and comparisons. [.gitignore:8-8]() |

Sources: [tests/run_tests.py:63-69](), [.gitignore:7-8]()

## Tokenized Comparison System

Rather than comparing raw source code directly (which would be sensitive to whitespace and formatting differences), the testing system uses a normalized token stream generated by `scripts/token_dump`.

### Token Entity Model
```mermaid
classDiagram
    class PyToken {
        +type: int
        +n_line: int
        +__str__()
        +__eq__()
    }
    
    PyToken <|-- WordToken
    PyToken <|-- IntToken
    PyToken <|-- FloatToken
    PyToken <|-- StringToken
    
    class WordToken {
        +word: string
    }
    
    class IntToken {
        +value: int
    }
    
    class FloatToken {
        +value: float
    }
    
    class StringToken {
        +prefix: string
        +content: string
    }
```

The `token_dump` script converts Python source code into a normalized token stream, representing indentation, keywords, literals, and symbols while ignoring comments and non-significant whitespace. For example, `f-string.txt` uses `<EOL>`, `<INDENT>`, and `<OUTDENT>` tokens to represent structure.

Sources: [scripts/token_dump:10-107](), [tests/tokenized/f-string.txt:1-33](), [scripts/token_dump:24-30]()

## Test Execution Process

The orchestrator `run_tests.py` manages the lifecycle of a test case. It invokes the `pycdc` binary, pipes the output to `token_dump`, and compares the result against the reference in `tests/tokenized/`.

```mermaid
sequenceDiagram
    participant RunTests as "run_tests.py"
    participant PYCDC as "pycdc"
    participant TokenDump as "token_dump"
    participant Files as "Filesystem"
    
    RunTests->>Files: Load test configuration
    RunTests->>Files: Read expected tokenized output
    
    loop For each test case
        RunTests->>PYCDC: Decompile bytecode (.pyc)
        PYCDC->>Files: Write decompiled source
        RunTests->>TokenDump: Tokenize decompiled source
        TokenDump->>Files: Write tokenized output
        RunTests->>RunTests: Compare tokenized outputs
        alt Outputs match
            RunTests->>RunTests: Record test success
        else Outputs differ
            RunTests->>Files: Write difference to tests-out/
            RunTests->>RunTests: Record test failure
        end
    end
```

The script supports parallel execution using `multiprocessing.Pool` to speed up the suite.

Sources: [tests/run_tests.py:14-109](), [tests/run_tests.py:112-136]()

## XFail and Version Testing

The system explicitly tracks "Expected Failures" (XFail) and "Unexpected Passes" (UPass). If a test in the `xfail/` directory fails, it is considered an `XFAIL` (success for the test suite); if it passes, it is marked as `UPASS`, indicating the decompiler has improved and the test should be moved to `compiled/`.

Multi-version testing is handled by including multiple `.pyc` files for the same input, such as `test_loops3.3.12.pyc` and `unicode_future.2.7.pyc`.

Sources: [tests/run_tests.py:86-108](), [tests/compiled/test_loops3.3.12.pyc:1-5](), [tests/compiled/unicode_future.2.7.pyc:1-2]()

## CI Integration

The testing system is integrated with GitHub Actions. Both `linux-ci.yml` and `msvc-ci.yml` utilize the `check` target in CMake to run the suite in both Debug and Release configurations.

| CI System | Configuration File | Features |
|-----------|-------------------|----------|
| Linux (Ubuntu) | `.github/workflows/linux-ci.yml` | Uses `make check` with parallel jobs. |
| Windows (MSVC) | `.github/workflows/msvc-ci.yml` | Uses `cmake --target check` for Visual Studio. |

Sources: [.github/workflows/linux-ci.yml:27-30](), [.github/workflows/msvc-ci.yml:20-24]()

## Child Pages

- [Test Pipeline and Infrastructure](#5.1) — Detailed mechanics of `run_tests.py`, `token_dump` normalization, and the diff-based comparison pipeline.
- [Test Case Coverage](#5.2) — Detailed survey of language features (loops, f-strings, async/await) and the specific test files covering them.

---

# Page: Test Pipeline and Infrastructure

# Test Pipeline and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [README.markdown](README.markdown)
- [scripts/token_dump](scripts/token_dump)
- [tests/compiled/f-string.3.7.pyc](tests/compiled/f-string.3.7.pyc)
- [tests/compiled/unicode_future.2.6.pyc](tests/compiled/unicode_future.2.6.pyc)
- [tests/compiled/unicode_future.2.7.pyc](tests/compiled/unicode_future.2.7.pyc)
- [tests/input/f-string.py](tests/input/f-string.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tokenized/f-string.txt](tests/tokenized/f-string.txt)

</details>



The pycdc testing system is designed to validate the decompiler's accuracy across a vast range of Python versions (from 1.x to 3.13) by comparing decompiled source code against a normalized reference. The pipeline uses a tokenization-based comparison strategy to ensure that functional equivalence is maintained even if formatting or non-semantic whitespace differs.

### Pipeline Architecture

The test orchestrator is `run_tests.py`, which manages the discovery of test artifacts, execution of the decompiler, and validation of the output. The pipeline relies on three primary directories:
*   `tests/compiled/`: Contains `.pyc` files that are expected to decompile correctly.
*   `tests/xfail/`: Contains `.pyc` files with known issues (Expected Failures).
*   `tests/tokenized/`: Contains the reference `.txt` files representing the expected token stream for a given test case.

#### Test Execution Flow
The diagram below illustrates the data flow from a compiled `.pyc` file to a pass/fail result.

**Test Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        PYC["tests/compiled/*.pyc"]
        XF_PYC["tests/xfail/*.pyc"]
        REF["tests/tokenized/*.txt"]
    end

    subgraph "Execution Space (run_tests.py)"
        PYCDC["pycdc (Binary)"]
        TD["token_dump (Script)"]
        DIFF["difflib.unified_diff"]
    end

    subgraph "Output Space"
        SRC["tests-out/*.src.py"]
        TOK["tests-out/*.tok.txt"]
        RSLT["Test Result (PASS/FAIL/XFAIL/UPASS)"]
    end

    PYC --> PYCDC
    XF_PYC --> PYCDC
    PYCDC -- "decompyle" --> SRC
    SRC --> TD
    TD -- "tokenize" --> TOK
    TOK --> DIFF
    REF --> DIFF
    DIFF --> RSLT
```
Sources: [tests/run_tests.py:11-53](), [tests/run_tests.py:62-91]()

### Test Discovery and Normalization

The `run_tests.py` script discovers tests by globbing the `tests/tokenized/` directory for `.txt` files. For every base test name (e.g., `f-string`), it searches for corresponding compiled files across different Python versions in the `compiled/` and `xfail/` directories using the pattern `<test_name>.<version>.pyc` [tests/run_tests.py:62-64]().

#### Tokenization with `token_dump`
To avoid false negatives caused by trivial differences in indentation or comment placement, the pipeline uses `scripts/token_dump`. This utility converts Python source code into a stream of normalized tokens:
1.  **Normalization**: It strips comments and standardizes whitespace [scripts/token_dump:180-181]().
2.  **String Handling**: It normalizes string prefixes (e.g., `rf''` vs `fr''`) by sorting the prefix characters [scripts/token_dump:93](). It also escapes special characters to a standard format [scripts/token_dump:96-98]().
3.  **Literal Comparison**: Numeric literals (Int, Float) are parsed and compared by value rather than string representation to handle underscores or different bases (octal/hex) [scripts/token_dump:52-85]().

**Token Mapping Example**
| Source Code | `token_dump` Output |
| :--- | :--- |
| `var1 = 'x'` | `var1 = 'x' <EOL>` |
| `if x:` | `<INDENT> if x : <EOL>` |
| `  return` | `return <EOL> <OUTDENT>` |

Sources: [scripts/token_dump:10-34](), [scripts/token_dump:88-108](), [tests/tokenized/f-string.txt:1-10]()

### Comparison and State Handling

The core logic for a single test iteration is encapsulated in `decompyle_one` [tests/run_tests.py:14]().

1.  **Invocation**: It calls the `pycdc` binary with the `-o` flag to write the decompiled source to a temporary file in `tests-out/` [tests/run_tests.py:16-17]().
2.  **Tokenization**: It invokes `token_dump` on the resulting `.src.py` file to generate a `.tok.txt` file [tests/run_tests.py:28-35]().
3.  **Diffing**: It performs a line-by-line comparison between the generated tokens and the reference file in `tests/tokenized/`. If they differ, a `.tok.diff` file is generated using `difflib.unified_diff` [tests/run_tests.py:43-51]().

#### Test States
The pipeline tracks four distinct states for every `.pyc` file:

| State | Origin Directory | Result | Description |
| :--- | :--- | :--- | :--- |
| **PASS** | `compiled/` | Match | The decompiler correctly reproduced the logic. |
| **FAIL** | `compiled/` | Mismatch | A regression occurred in a previously working feature. |
| **XFAIL** | `xfail/` | Mismatch | A known bug or unsupported feature (Expected Failure). |
| **UPASS** | `xfail/` | Match | An Unexpected Pass; a previously failing test now works. |

Sources: [tests/run_tests.py:77-91](), [tests/run_tests.py:102-108]()

### Parallel Execution and Infrastructure

To handle the large volume of version-specific test cases (e.g., `f-string.3.6.pyc`, `f-string.3.7.pyc`, etc.), the orchestrator uses `multiprocessing.Pool` to distribute tests across available CPU cores [tests/run_tests.py:115-128]().

**Test Orchestration Entities**
```mermaid
classDiagram
    class run_tests_py {
        +main()
        +run_test(test_file)
        +decompyle_one(test_name, pyc_file, ...)
    }
    class token_dump_py {
        +read_tokens(pysrc)
        +PyToken
        +StringToken
    }
    class pycdc_binary {
        <<executable>>
        +BuildFromCode()
        +print_src()
    }

    run_tests_py --> pycdc_binary : "subprocess.run()"
    run_tests_py --> token_dump_py : "subprocess.run()"
    run_tests_py --> multiprocessing_Pool : "parallelize"
```

#### Integration with Build Systems
*   **CMake**: The `check` target in `CMakeLists.txt` invokes `run_tests.py`. It supports environment variables like `JOBS` for concurrency control and `FILTER` to run specific subsets of tests [README.markdown:29-30](), [tests/run_tests.py:115-116]().
*   **CI Pipelines**: Both Linux (GCC/Clang) and Windows (MSVC) CI workflows execute the `check` target for both Debug and Release builds to ensure stability across platforms [.github/workflows/linux-ci.yml:26-29](), [.github/workflows/msvc-ci.yml:20-23]().

Sources: [tests/run_tests.py:112-138](), [README.markdown:29-30]()

---

# Page: Test Case Coverage

# Test Case Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/compiled/GEN_START.3.10.pyc](tests/compiled/GEN_START.3.10.pyc)
- [tests/compiled/async_for.3.7.pyc](tests/compiled/async_for.3.7.pyc)
- [tests/compiled/binary_slice.3.12.pyc](tests/compiled/binary_slice.3.12.pyc)
- [tests/compiled/list_extend.3.9.pyc](tests/compiled/list_extend.3.9.pyc)
- [tests/compiled/op_precedence.2.7.pyc](tests/compiled/op_precedence.2.7.pyc)
- [tests/compiled/op_precedence.3.10.pyc](tests/compiled/op_precedence.3.10.pyc)
- [tests/compiled/op_precedence.3.5.pyc](tests/compiled/op_precedence.3.5.pyc)
- [tests/compiled/private_name.3.0.pyc](tests/compiled/private_name.3.0.pyc)
- [tests/compiled/store_slice.3.12.pyc](tests/compiled/store_slice.3.12.pyc)
- [tests/compiled/swap.3.11.pyc](tests/compiled/swap.3.11.pyc)
- [tests/compiled/test_class_method_py3.3.3.pyc](tests/compiled/test_class_method_py3.3.3.pyc)
- [tests/compiled/test_exception_match_py311.3.11.pyc](tests/compiled/test_exception_match_py311.3.11.pyc)
- [tests/compiled/test_functions_py3.3.0.pyc](tests/compiled/test_functions_py3.3.0.pyc)
- [tests/compiled/test_functions_py3.3.4.pyc](tests/compiled/test_functions_py3.3.4.pyc)
- [tests/compiled/test_raise_varargs.3.12.pyc](tests/compiled/test_raise_varargs.3.12.pyc)
- [tests/compiled/unpack_empty.3.7.pyc](tests/compiled/unpack_empty.3.7.pyc)
- [tests/compiled/yield_from.3.5.pyc](tests/compiled/yield_from.3.5.pyc)
- [tests/compiled/yield_from.3.7.pyc](tests/compiled/yield_from.3.7.pyc)
- [tests/compiled/yield_from.3.9.pyc](tests/compiled/yield_from.3.9.pyc)
- [tests/input/GEN_START.py](tests/input/GEN_START.py)
- [tests/input/async_for.py](tests/input/async_for.py)
- [tests/input/binary_slice.py](tests/input/binary_slice.py)
- [tests/input/list_extend.py](tests/input/list_extend.py)
- [tests/input/loop_try_except.py](tests/input/loop_try_except.py)
- [tests/input/op_precedence.py](tests/input/op_precedence.py)
- [tests/input/store_slice.py](tests/input/store_slice.py)
- [tests/input/swap.py](tests/input/swap.py)
- [tests/input/test_class.py](tests/input/test_class.py)
- [tests/input/test_class_method.py](tests/input/test_class_method.py)
- [tests/input/test_exception_match_py311.py](tests/input/test_exception_match_py311.py)
- [tests/input/test_functions_py3.py](tests/input/test_functions_py3.py)
- [tests/input/test_raise_varargs.py](tests/input/test_raise_varargs.py)
- [tests/input/unpack_empty.py](tests/input/unpack_empty.py)
- [tests/tokenized/GEN_START.txt](tests/tokenized/GEN_START.txt)
- [tests/tokenized/async_for.txt](tests/tokenized/async_for.txt)
- [tests/tokenized/binary_slice.txt](tests/tokenized/binary_slice.txt)
- [tests/tokenized/list_extend.txt](tests/tokenized/list_extend.txt)
- [tests/tokenized/loop_try_except.txt](tests/tokenized/loop_try_except.txt)
- [tests/tokenized/op_precedence.txt](tests/tokenized/op_precedence.txt)
- [tests/tokenized/store_slice.txt](tests/tokenized/store_slice.txt)
- [tests/tokenized/swap.txt](tests/tokenized/swap.txt)
- [tests/tokenized/test_class_method_py3.txt](tests/tokenized/test_class_method_py3.txt)
- [tests/tokenized/test_class_py3.txt](tests/tokenized/test_class_py3.txt)
- [tests/tokenized/test_exception_match_py311.txt](tests/tokenized/test_exception_match_py311.txt)
- [tests/tokenized/test_functions_py3.txt](tests/tokenized/test_functions_py3.txt)
- [tests/tokenized/test_raise_varargs.txt](tests/tokenized/test_raise_varargs.txt)
- [tests/tokenized/unpack_empty.txt](tests/tokenized/unpack_empty.txt)
- [tests/xfail/loop_try_except.3.7.pyc](tests/xfail/loop_try_except.3.7.pyc)
- [tests/xfail/test_class_py3.3.3.pyc](tests/xfail/test_class_py3.3.3.pyc)
- [tests/xfail/test_functions_py3.3.7.pyc](tests/xfail/test_functions_py3.3.7.pyc)
- [tests/xfail/test_with.3.4.pyc](tests/xfail/test_with.3.4.pyc)
- [tests/xfail/test_with.3.5.pyc](tests/xfail/test_with.3.5.pyc)

</details>



The `pycdc` test suite is designed to validate the decompiler's ability to reconstruct high-level Python source code from bytecode across a vast range of Python versions (from 1.x to 3.13). The testing infrastructure uses a comparison-based approach where decompiled output is tokenized and matched against reference files to ensure structural correctness despite minor formatting differences.

## Control Flow Coverage

The decompiler must resolve flat jump instructions into structured Python blocks. The test suite covers standard branching, various loop configurations, and complex exception handling logic.

### Loops and Conditionals
Tests in `tests/input/` verify the reconstruction of `if/elif/else` chains and both `while` and `for` loops. A critical aspect of this coverage is ensuring that `break` and `continue` statements are associated with the correct nesting level.
*   **Async Loops**: `tests/input/async_for.py` provides extensive coverage for `async for` blocks, including ridiculous nesting and interactions with `try/except` blocks [tests/input/async_for.py:1-71]().
*   **Loop-Exception Interaction**: Complex edge cases, such as `try` blocks inside loops, are tracked (and sometimes marked as expected failures in specific versions) [tests/xfail/loop_try_except.3.7.pyc:1-1]().

### Exception Handling and Context Managers
The suite covers the evolution of Python's exception model, including the structural changes in Python 3.11.
*   **Exception Matching**: `tests/input/test_exception_match_py311.py` targets the `CHECK_EXC_MATCH` logic introduced in newer versions [tests/input/test_exception_match_py311.py:1-5]().
*   **Raise Variants**: `tests/input/test_raise_varargs.py` covers different forms of the `raise` statement [tests/input/test_raise_varargs.py:1-5]().
*   **With Statements**: Context managers are tested extensively, though some legacy versions (3.4, 3.5) remain in `xfail` due to specific bytecode patterns in `WITH_CLEANUP` [tests/xfail/test_with.3.4.pyc:1-1]().

**Sources:** [tests/input/async_for.py:1-71](), [tests/input/test_exception_match_py311.py:1-5](), [tests/input/test_raise_varargs.py:1-5](), [tests/xfail/loop_try_except.3.7.pyc:1-1]().

## Expressions and Operators

Expression coverage ensures that operator precedence and specialized Python syntax like f-strings or slices are correctly handled by the AST engine.

### Slicing and Binary Operations
Python's slicing syntax undergoes significant transformations in bytecode.
*   **Binary Slices**: `tests/input/binary_slice.py` covers various slice combinations including start, stop, and negative indices [tests/input/binary_slice.py:1-7]().
*   **Operator Precedence**: `tests/input/op_precedence.py` ensures that the decompiler correctly inserts parentheses to maintain logic during serialization [tests/input/op_precedence.py:1-10]().

### List and Collection Operations
*   **List Construction**: `tests/input/list_extend.py` covers the creation of nested lists and tuples [tests/input/list_extend.py:1-9]().
*   **Unpacking**: Empty unpacking and unpacking in loops are verified in `tests/input/unpack_empty.py` [tests/input/unpack_empty.py:1-5]().

**Sources:** [tests/input/binary_slice.py:1-7](), [tests/input/op_precedence.py:1-10](), [tests/input/list_extend.py:1-9](), [tests/input/unpack_empty.py:1-5]().

## Functions and Classes

The decompiler must reconstruct class hierarchies and function signatures, including modern features like `async/await`.

### Function Definitions
*   **Signatures**: `tests/input/test_functions_py3.py` covers Python 3 specific features like keyword-only arguments and annotations [tests/input/test_functions_py3.py:1-10]().
*   **Generators**: Support for `yield` and `yield from` is validated across multiple versions [tests/compiled/yield_from.3.7.pyc:1-1](). `GEN_START` bytecode (Python 3.10+) is specifically targeted in `tests/input/GEN_START.py` [tests/input/GEN_START.py:1-5]().

### Class Mechanics
*   **Methods**: Tests like `tests/input/test_class_method.py` verify the reconstruction of instance methods and the `LOAD_BUILD_CLASS` flow [tests/input/test_class_method.py:1-5]().
*   **Private Names**: Name mangling for private members (e.g., `__attr`) is tested to ensure the decompiler handles `_ClassName__attr` correctly [tests/compiled/private_name.3.0.pyc:1-1]().

**Sources:** [tests/input/test_functions_py3.py:1-10](), [tests/input/GEN_START.py:1-5](), [tests/input/test_class_method.py:1-5]().

## Assignments and Mutability

This category covers how the decompiler handles the storage of values into variables, attributes, and subscripts.

| Feature | Test File | Description |
| :--- | :--- | :--- |
| **Chain Assignment** | `tests/input/store_slice.py` | Assigning to multiple targets or slices [tests/input/store_slice.py:1-8](). |
| **Augmented Assign** | `tests/input/op_precedence.py` | Handling of `+=`, `-=`, etc. [tests/input/op_precedence.py:1-10](). |
| **Variable Swapping** | `tests/input/swap.py` | Detection of `ROT_TWO` / `ROT_THREE` for `a, b = b, a` [tests/input/swap.py:1-5](). |
| **Slice Assignment** | `tests/input/store_slice.py` | Support for `obj[1:3] = val` [tests/input/store_slice.py:3-6](). |

**Sources:** [tests/input/store_slice.py:1-8](), [tests/input/swap.py:1-5]().

## Known Failures (xfail)

The `xfail/` directory contains bytecode that the decompiler currently cannot process correctly. These serve as a backlog for future development.

### Test Coverage Data Flow
This diagram illustrates how a Python source feature moves through the testing pipeline to validate coverage.

**Coverage Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Feature["Python Language Feature (e.g., Async For)"]
    end

    subgraph "Code Entity Space"
        InputFile["tests/input/async_for.py"]
        Compiled["tests/compiled/async_for.3.7.pyc"]
        Tokenized["tests/tokenized/async_for.txt"]
        Pycdc["pycdc (Decompiler)"]
        TokenDump["token_dump (Normalizer)"]
        RunTests["run_tests.py (Orchestrator)"]
    end

    Feature --> InputFile
    InputFile -- "Compiled by Python X.Y" --> Compiled
    Pycdc -- "Decompiles" --> Compiled
    Pycdc --> TokenDump
    TokenDump -- "Generates Tokens" --> RunTests
    Tokenized -- "Reference" --> RunTests
    RunTests -- "Compare" --> Result["Pass/Fail/XFail"]
```

**Sources:** [tests/input/async_for.py:1-71](), [tests/tokenized/async_for.txt:1-122]().

### AST Reconstruction Mapping
The following diagram bridges the bytecode operations found in test cases to the AST entities they are expected to produce.

**Bytecode to AST Mapping**
```mermaid
graph LR
    subgraph "Bytecode (Compiled Space)"
        OP_FOR["FOR_ITER"]
        OP_SLICE["STORE_SLICE"]
        OP_ASYNC["GET_AITER / GET_ANEXT"]
    end

    subgraph "AST Entities (Code Space)"
        ASTIter["ASTIterBlock"]
        ASTSlice["ASTSlice"]
        ASTAsync["ASTAsyncIterBlock"]
    end

    subgraph "Source (Natural Language Space)"
        SrcFor["for x in y:"]
        SrcSlice["a[1:2] = b"]
        SrcAsync["async for x in y:"]
    end

    OP_FOR --> ASTIter --> SrcFor
    OP_SLICE --> ASTSlice --> SrcSlice
    OP_ASYNC --> ASTAsync --> SrcAsync
```

**Sources:** [tests/input/store_slice.py:3-6](), [tests/input/async_for.py:1-12](), [tests/input/unpack_empty.py:3-4]().

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.markdown](README.markdown)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This document provides detailed instructions for building the Decompyle++ tools (`pycdc` and `pycdas`) from source code. It covers build requirements, platform-specific instructions, and testing procedures.

## Prerequisites

Before building Decompyle++, ensure you have the following tools installed:

- C++ compiler (GCC, Clang, or MSVC) supporting C++11 [CMakeLists.txt:4-5]()
- [CMake](https://cmake.org/) (version 3.12 or later) [CMakeLists.txt:1]()
- Python 3.6 or later (required for running the test suite) [CMakeLists.txt:79-80]()

## Build Process Overview

The build process involves generating project files or makefiles with CMake and then building the actual executables using your platform's build tools.

```mermaid
flowchart TD
    Clone["git clone repository"]
    Configure["CMake configuration"]
    Generate["Generate project/makefile"]
    Build["Build executables"]
    Test["Run tests (optional)"]
    
    Clone --> Configure
    Configure --> Generate
    Generate --> Build
    Build --> Test
    
    Configure -- "-DCMAKE_BUILD_TYPE=Debug" --> Configure
    Configure -- "-DENABLE_BLOCK_DEBUG=ON" --> Configure
    Configure -- "-DENABLE_STACK_DEBUG=ON" --> Configure
```

Sources: [README.markdown:16-26]()

## Building on Linux/macOS

The project uses a standard CMake workflow. The `pycxx` static library is compiled first, containing the core logic for bytecode parsing and version-specific opcode maps [CMakeLists.txt:28-65]().

1. Clone the repository:
   ```bash
   git clone https://github.com/zrax/pycdc.git
   cd pycdc
   ```

2. Create build directories and configure with CMake:
   ```bash
   # For release build
   mkdir build-release && cd build-release
   cmake -DCMAKE_BUILD_TYPE=Release ..
   
   # For debug build
   mkdir build-debug && cd build-debug
   cmake -DCMAKE_BUILD_TYPE=Debug ..
   ```

3. Build the project:
   ```bash
   make -j4
   ```

Sources: [.github/workflows/linux-ci.yml:12-24](), [CMakeLists.txt:28-74]()

## Building on Windows

On Windows, the build system supports MSVC and generates solution files for Visual Studio.

1. Clone the repository:
   ```cmd
   git clone https://github.com/zrax/pycdc.git
   cd pycdc
   ```

2. Create a build directory and configure with CMake:
   ```cmd
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -A Win32 ..
   ```

3. Build the project using the CMake CLI:
   ```cmd
   cmake --build . --config Release
   ```

Sources: [.github/workflows/msvc-ci.yml:12-18](), [CMakeLists.txt:21-24]()

## CMake Build Options

The `CMakeLists.txt` file defines several options to control the build and enable internal debugging features.

| Option | Preprocessor Flag | Description |
|--------|-------------------|-------------|
| `-DCMAKE_BUILD_TYPE=Debug` | N/A | Build with debugging symbols. |
| `-DENABLE_BLOCK_DEBUG=ON` | `BLOCK_DEBUG` | Enable debug output for AST block processing. |
| `-DENABLE_STACK_DEBUG=ON` | `STACK_DEBUG` | Enable debug output for stack operations. |

Sources: [CMakeLists.txt:8-17](), [README.markdown:18-24]()

## Project Components and Build Outputs

The build produces two primary executables and a supporting library.

```mermaid
graph TD
    subgraph "pycxx (STATIC LIBRARY)"
        direction LR
        BMap["bytes/python_X_Y.cpp"]
        POBJ["pyc_object.cpp"]
        PMOD["pyc_module.cpp"]
    end
    
    subgraph "Tools"
        pycdas["pycdas.cpp"]
        pycdc["pycdc.cpp"]
        AST["ASTree.cpp / ASTNode.cpp"]
    end
    
    BMap --> pycxx
    POBJ --> pycxx
    PMOD --> pycxx
    
    pycxx -- "target_link_libraries" --> pycdas
    pycxx -- "target_link_libraries" --> pycdc
    AST -- "Source File" --> pycdc
```

Sources: [CMakeLists.txt:28-74]()

## Running Tests

The project includes a comprehensive test suite orchestrated by `run_tests.py` [tests/run_tests.py:112]().

### Running via CMake
If Python 3.6+ is detected, a `check` target is created [CMakeLists.txt:79-81]().
```bash
# On Linux/macOS
make check JOBS=4

# On Windows
cmake --build . --config Release --target check
```

### Manual Invocation
The test runner compares the tokenized output of `pycdc` against reference files in `tests/tokenized/` [tests/run_tests.py:43-51]().
```bash
python3 tests/run_tests.py --jobs 4 --filter lambda
```

```mermaid
flowchart TD
    Build["Build pycdc"]
    RunTests["run_tests.py"]
    TestPyc["compiled/*.pyc"]
    PycdcExec["pycdc.cpp"]
    TokenDump["scripts/token_dump"]
    Compare["difflib.unified_diff"]
    
    Build --> RunTests
    RunTests --> TestPyc
    TestPyc --> PycdcExec
    PycdcExec -- "decompiled source" --> TokenDump
    TokenDump -- "tokens" --> Compare
    Compare -- "match" --> Result["PASS"]
```

Sources: [tests/run_tests.py:14-53](), [CMakeLists.txt:79-85]()

## Child Pages

For more granular details on specific parts of the build and automation infrastructure, see:
- [CMake Build Configuration](#6.1) — Details on `pycxx` targets, compiler flags, and installation rules.
- [CI/CD and Multi-Version Build Scripts](#6.2) — Documentation for GitHub Actions and `scripts/pymultic`.

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)

</details>



The `pycdc` project utilizes CMake as its primary build system to manage cross-platform compilation of the `pycxx` library and the associated CLI tools, `pycdc` and `pycdas`. The configuration supports C++11 and provides specific optimizations and debugging flags for both Unix-like (GCC/Clang) and Windows (MSVC) environments.

### Project Architecture and Targets

The build system is organized into three primary targets: a static library containing the core Python bytecode logic and two executable tools that link against it.

#### 1. The pycxx Static Library
The `pycxx` library is the core engine of the project. It includes the Python object model, module loading logic, and version-specific bytecode maps [CMakeLists.txt:28-65]().

*   **Core Logic**: Files like `pyc_module.cpp` [CMakeLists.txt:32]() and `pyc_code.cpp` [CMakeLists.txt:31]() handle the deserialization of `.pyc` files and management of `PycModule` objects.
*   **Version Support**: The library includes a large suite of version-specific mapping files located in the `bytes/` directory (e.g., `bytes/python_1_0.cpp` through `bytes/python_3_13.cpp`) [CMakeLists.txt:37-64](). These files define how raw byte values map to internal opcodes for every supported Python version.

#### 2. Executable Targets
*   **pycdas**: The Python Bytecode Disassembler. It links against `pycxx` and is built from `pycdas.cpp` [CMakeLists.txt:67-68]().
*   **pycdc**: The Decompyle++ Decompiler. It includes the AST reconstruction engine (`ASTree.cpp` and `ASTNode.cpp`) and links against `pycxx` [CMakeLists.txt:73-74]().

**Target Dependency and Data Flow**

The following diagram illustrates how the CMake targets are structured and how source files contribute to the final binaries.

Title: CMake Target Dependency Graph
```mermaid
graph TD
    subgraph "Static Library [pycxx]"
        A["pyc_module.cpp"] --> Lib["pycxx (STATIC)"]
        B["pyc_code.cpp"] --> Lib
        C["pyc_object.cpp"] --> Lib
        D["bytes/python_*.cpp"] --> Lib
    end

    subgraph "Executables"
        Lib --> E["pycdas (Executable)"]
        Lib --> F["pycdc (Executable)"]
        G["pycdas.cpp"] --> E
        H["pycdc.cpp"] --> F
        I["ASTree.cpp"] --> F
        J["ASTNode.cpp"] --> F
    end

    subgraph "Build System Entities"
        K["project(pycdc)"]
        L["add_library(pycxx)"]
        M["add_executable(pycdc)"]
        N["add_executable(pycdas)"]
    end
```
Sources: [CMakeLists.txt:28-74]()

### Compiler Configurations

The build script detects the compiler environment to apply appropriate warning levels and error handling.

| Compiler | Flags / Definitions | Purpose |
| :--- | :--- | :--- |
| **GCC / Clang** | `-Wall -Wextra -Werror` | Enables strict warnings and treats them as errors [CMakeLists.txt:20](). |
| **GCC / Clang** | `-Wno-error=shadow` | Prevents variable shadowing from breaking the build [CMakeLists.txt:20](). |
| **MSVC** | `/WX` | Treats all warnings as errors [CMakeLists.txt:22](). |
| **MSVC** | `-D_CRT_SECURE_NO_WARNINGS` | Suppresses deprecation warnings for standard C functions [CMakeLists.txt:23](). |

The project requires `CMAKE_CXX_STANDARD 11` to ensure compatibility with modern C++ features like `std::vector` and `std::move` used in `PycModule` [CMakeLists.txt:4-5](), [pyc_module.h:75-78]().

Sources: [CMakeLists.txt:4-24](), [pyc_module.h:75-78]()

### Debugging Options

Two specific preprocessor macros can be enabled via CMake options to assist in debugging the decompilation process. These are particularly useful when analyzing how the decompiler emulates the Python stack or resolves control flow blocks.

*   **ENABLE_BLOCK_DEBUG**: When `ON`, defines `-DBLOCK_DEBUG`. This is used to trace the identification and nesting of code blocks (loops, conditionals) during AST generation [CMakeLists.txt:8,12-14]().
*   **ENABLE_STACK_DEBUG**: When `ON`, defines `-DSTACK_DEBUG`. This provides visibility into the virtual stack state as instructions are processed [CMakeLists.txt:9,15-17]().

Sources: [CMakeLists.txt:8-17]()

### Testing Infrastructure (`make check`)

The build configuration integrates with a Python-based testing suite. It requires a Python 3.6+ interpreter to be present on the host system [CMakeLists.txt:79-80]().

*   **Target**: `check`
*   **Command**: Runs `tests/run_tests.py` using the discovered `Python3_EXECUTABLE` [CMakeLists.txt:82]().
*   **Dependencies**: The `check` target depends on the `pycdc` executable, ensuring the decompiler is up-to-date before tests run [CMakeLists.txt:84]().
*   **Working Directory**: The tests are executed within the directory where the `pycdc` binary resides (`$<TARGET_FILE_DIR:pycdc>`) [CMakeLists.txt:83]().

Sources: [CMakeLists.txt:79-85]()

### Installation Rules

The project defines standard installation rules for the compiled binaries. Both `pycdc` and `pycdas` are installed to the `bin` destination relative to the `CMAKE_INSTALL_PREFIX` [CMakeLists.txt:70-71, 76-77]().

Title: Build to Code Entity Mapping
```mermaid
graph LR
    subgraph "CMake Command Space"
        CMD1["add_library(pycxx STATIC ...)"]
        CMD2["add_executable(pycdc ...)"]
        CMD3["add_custom_target(check ...)"]
    end

    subgraph "Code Entity Space"
        E1["PycModule::loadFromFile"]
        E2["PycCode"]
        E3["ASTree::BuildFromCode"]
        E4["run_tests.py"]
    end

    CMD1 -.-> E1
    CMD1 -.-> E2
    CMD2 -.-> E3
    CMD3 -.-> E4
```
Sources: [CMakeLists.txt:28-85](), [pyc_module.cpp:206-235]()

---

# Page: CI/CD and Multi-Version Build Scripts

# CI/CD and Multi-Version Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [README.markdown](README.markdown)
- [scripts/.gitignore](scripts/.gitignore)
- [scripts/Dockerfile.pybuild](scripts/Dockerfile.pybuild)
- [scripts/pymultic](scripts/pymultic)
- [scripts/python-builds/Python-1.0.1.patch](scripts/python-builds/Python-1.0.1.patch)
- [scripts/python-builds/Python-1.1.patch](scripts/python-builds/Python-1.1.patch)
- [scripts/python-builds/Python-1.2.patch](scripts/python-builds/Python-1.2.patch)
- [scripts/python-builds/Python-1.3.patch](scripts/python-builds/Python-1.3.patch)
- [scripts/python-builds/Python-1.4.patch](scripts/python-builds/Python-1.4.patch)
- [scripts/python-builds/Python-1.5.2.patch](scripts/python-builds/Python-1.5.2.patch)
- [scripts/python-builds/Python-2.3.7.patch](scripts/python-builds/Python-2.3.7.patch)
- [scripts/python-builds/Python-2.4.6.patch](scripts/python-builds/Python-2.4.6.patch)
- [scripts/python-builds/Python-2.5.6.patch](scripts/python-builds/Python-2.5.6.patch)
- [scripts/python-builds/Python-2.6.9.patch](scripts/python-builds/Python-2.6.9.patch)
- [scripts/python-builds/Python-3.1.5.patch](scripts/python-builds/Python-3.1.5.patch)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page documents the automation and infrastructure used to maintain `pycdc`. It covers the GitHub Actions continuous integration pipelines, the security analysis workflows, and the specialized tooling for managing dozens of legacy Python versions required for generating test artifacts.

## GitHub Actions Workflows

`pycdc` utilizes GitHub Actions to ensure cross-platform compatibility and code quality. The CI system validates every push to the `master` branch and all incoming pull requests.

### Linux CI (GCC/Clang)
The Linux workflow executes on `ubuntu-latest` and performs a dual-configuration build (Debug and Release) using `cmake` and `make`.

*   **Build Process**: It creates separate directories for `build-debug` and `build-release` to avoid artifact contamination [.github/workflows/linux-ci.yml:14-24]().
*   **Validation**: It executes the `check` target for both configurations, which triggers the `run_tests.py` orchestrator [.github/workflows/linux-ci.yml:28-29]().

### MSVC CI (Windows)
The Windows workflow validates the codebase against the Microsoft Visual C++ compiler on `windows-latest`.

*   **Build Process**: It uses the `Visual Studio 17 2022` generator with the `Win32` architecture [.github/workflows/msvc-ci.yml:16]().
*   **Artifacts**: Upon successful completion, the Release build of `pycdc.exe` and `pycdas.exe` are uploaded as workflow artifacts [.github/workflows/msvc-ci.yml:25-30]().

### CodeQL Security Analysis
A dedicated CodeQL workflow performs semantic analysis of the codebase to identify potential vulnerabilities. It scans both the C++ core and the Python-based testing scripts [.github/workflows/codeql-analysis.yml:28-29]().

### CI/CD Data Flow

The following diagram illustrates the flow from a code contribution to validated artifacts.

**Title: CI/CD Pipeline Logic**
```mermaid
graph TD
    "Push/PR" --> "Trigger_Workflows"
    subgraph "Linux_Runner" [Linux-CI]
        "cmake_debug" --> "make_check_debug"
        "cmake_release" --> "make_check_release"
    end
    subgraph "Windows_Runner" [MSVC-CI]
        "cmake_vs2022" --> "build_win32"
        "build_win32" --> "run_check_target"
        "run_check_target" --> "upload_exe"
    end
    subgraph "Security_Runner" [CodeQL]
        "init_codeql" --> "autobuild_py"
        "init_codeql" --> "cmake_build_cpp"
        "cmake_build_cpp" --> "analyze"
    end
    "Trigger_Workflows" --> "Linux_Runner"
    "Trigger_Workflows" --> "Windows_Runner"
    "Trigger_Workflows" --> "Security_Runner"
```
Sources: [.github/workflows/linux-ci.yml:1-30](), [.github/workflows/msvc-ci.yml:1-30](), [.github/workflows/codeql-analysis.yml:1-68]()

---

## Multi-Version Python Management

Because `pycdc` supports Python versions from 1.0 through 3.13, it requires a mechanism to compile `.py` test files into `.pyc` files using the original compilers. The `scripts/` directory contains a suite of tools for this purpose.

### PyMultiC Utility
The `scripts/pymultic` script is the primary tool for fetching, patching, and building historical Python interpreters.

*   **Version Mapping**: The `PYVERS` dictionary maps major/minor versions (e.g., `2.7`) to specific patch releases (e.g., `2.7.18`) [.scripts/pymultic:10-39]().
*   **Source Retrieval**: It automatically calculates download URLs from `legacy.python.org` for 1.x versions and `www.python.org` for 2.x/3.x versions [.scripts/pymultic:41-43]().
*   **Containerization**: For modern environments, it supports building Python versions inside containers using `Dockerfile.pybuild` to avoid dependency conflicts on the host system [.scripts/pymultic:163-188]().

### Legacy Patching System
Many historical Python versions fail to build on modern Linux distributions due to changes in `glibc` or toolchain behavior. `pycdc` maintains a collection of patches in `scripts/python-builds/` to fix these issues.

*   **GC Alignment Fixes**: Patches for Python 2.4, 2.5, and 2.6 address alignment issues in `PyGC_Head` that cause crashes on modern 64-bit systems [scripts/python-builds/Python-2.5.6.patch:23-32]().
*   **Library Paths**: Patches update `setup.py` to look for system libraries in multiarch paths like `/usr/lib/x86_64-linux-gnu` [scripts/python-builds/Python-2.6.9.patch:41-45]().
*   **Build Logic**: Adjusts `Makefile.pre.in` to ensure correct symlinking of the `python` executable during installation [scripts/python-builds/Python-3.1.5.patch:1-17]().

### Multi-Version Build Flow

The diagram below shows how `pymultic` manages the lifecycle of a specific Python version for testing.

**Title: Multi-Version Interpreter Acquisition**
```mermaid
graph LR
    "pymultic" -- "acquire_python(ver)" --> "check_exists"
    "check_exists" -- "No" --> "fetch_python"
    "fetch_python" -- "curl" --> "tarball"
    "tarball" -- "tar_xaf" --> "source_dir"
    "source_dir" -- "apply_patch" --> "patched_source"
    "patched_source" -- "build_python_container" --> "Dockerfile.pybuild"
    "Dockerfile.pybuild" -- "make_install" --> "python_container_tag"
    "python_container_tag" -- "local_compile" --> "test_pyc"
```
Sources: [scripts/pymultic:81-131](), [scripts/pymultic:154-160](), [scripts/pymultic:163-188](), [scripts/Dockerfile.pybuild:23-43]()

---

## Test Execution Infrastructure

The testing system bridges the C++ decompiler and the multi-version Python interpreters.

### run_tests.py Orchestrator
This script automates the comparison between `pycdc` output and expected tokens.

1.  **Discovery**: It searches for `.pyc` files in `tests/compiled/` (expected to pass) and `tests/xfail/` (known failures) [tests/run_tests.py:62-64]().
2.  **Decompilation**: It invokes the compiled `pycdc` binary on the target `.pyc` file [tests/run_tests.py:16-17]().
3.  **Tokenization**: It runs the resulting source through `scripts/token_dump` to normalize the output for comparison, ignoring trivial formatting differences [tests/run_tests.py:28-32]().
4.  **Diffing**: It performs a unified diff between the generated tokens and the reference tokens in `tests/tokenized/` [tests/run_tests.py:43-51]().

### Parallel Execution
To handle the large volume of tests across multiple Python versions, `run_tests.py` uses `multiprocessing.Pool` to distribute test cases across available CPU cores [tests/run_tests.py:128-131]().

**Title: Test Pipeline Code Entities**
| Entity | File Path | Role |
| :--- | :--- | :--- |
| `decompyle_one` | `tests/run_tests.py` | Orchestrates a single test file through pycdc and token_dump |
| `run_test` | `tests/run_tests.py` | High-level wrapper that manages xfail/pass status and diffing |
| `token_dump` | `scripts/token_dump` | Normalizes Python source into a token stream for stable comparison |
| `pycdc` | `pycdc.cpp` | The C++ decompiler being tested |

Sources: [tests/run_tests.py:14-53](), [tests/run_tests.py:56-109](), [tests/run_tests.py:112-138]()

---

# Page: Python Language Features Support

# Python Language Features Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [scripts/token_dump](scripts/token_dump)
- [tests/compiled/async_for.3.7.pyc](tests/compiled/async_for.3.7.pyc)
- [tests/compiled/binary_slice.3.12.pyc](tests/compiled/binary_slice.3.12.pyc)
- [tests/compiled/f-string.3.7.pyc](tests/compiled/f-string.3.7.pyc)
- [tests/compiled/load_classderef.3.4.pyc](tests/compiled/load_classderef.3.4.pyc)
- [tests/compiled/op_precedence.2.7.pyc](tests/compiled/op_precedence.2.7.pyc)
- [tests/compiled/op_precedence.3.10.pyc](tests/compiled/op_precedence.3.10.pyc)
- [tests/compiled/op_precedence.3.5.pyc](tests/compiled/op_precedence.3.5.pyc)
- [tests/compiled/store_slice.3.12.pyc](tests/compiled/store_slice.3.12.pyc)
- [tests/compiled/test_exception_match_py311.3.11.pyc](tests/compiled/test_exception_match_py311.3.11.pyc)
- [tests/compiled/unicode_future.2.6.pyc](tests/compiled/unicode_future.2.6.pyc)
- [tests/compiled/unicode_future.2.7.pyc](tests/compiled/unicode_future.2.7.pyc)
- [tests/compiled/variable_annotations.3.8.pyc](tests/compiled/variable_annotations.3.8.pyc)
- [tests/compiled/yield_from.3.5.pyc](tests/compiled/yield_from.3.5.pyc)
- [tests/compiled/yield_from.3.7.pyc](tests/compiled/yield_from.3.7.pyc)
- [tests/compiled/yield_from.3.9.pyc](tests/compiled/yield_from.3.9.pyc)
- [tests/input/async_for.py](tests/input/async_for.py)
- [tests/input/binary_slice.py](tests/input/binary_slice.py)
- [tests/input/f-string.py](tests/input/f-string.py)
- [tests/input/load_classderef.py](tests/input/load_classderef.py)
- [tests/input/loop_try_except.py](tests/input/loop_try_except.py)
- [tests/input/op_precedence.py](tests/input/op_precedence.py)
- [tests/input/store_slice.py](tests/input/store_slice.py)
- [tests/input/test_exception_match_py311.py](tests/input/test_exception_match_py311.py)
- [tests/input/variable_annotations.py](tests/input/variable_annotations.py)
- [tests/tokenized/async_for.txt](tests/tokenized/async_for.txt)
- [tests/tokenized/binary_slice.txt](tests/tokenized/binary_slice.txt)
- [tests/tokenized/f-string.txt](tests/tokenized/f-string.txt)
- [tests/tokenized/load_classderef.txt](tests/tokenized/load_classderef.txt)
- [tests/tokenized/loop_try_except.txt](tests/tokenized/loop_try_except.txt)
- [tests/tokenized/op_precedence.txt](tests/tokenized/op_precedence.txt)
- [tests/tokenized/store_slice.txt](tests/tokenized/store_slice.txt)
- [tests/tokenized/test_exception_match_py311.txt](tests/tokenized/test_exception_match_py311.txt)
- [tests/tokenized/variable_annotations.txt](tests/tokenized/variable_annotations.txt)
- [tests/xfail/loop_try_except.3.7.pyc](tests/xfail/loop_try_except.3.7.pyc)

</details>



## Purpose and Scope

This document details the Python language features supported by the pycdc decompiler. It provides information about which Python syntax constructs and language elements can be successfully reconstructed from bytecode into an Abstract Syntax Tree (AST) and subsequently back to source code. For details on how specific features are implemented, see the child pages:
* [Control Flow and Exception Handling](#7.1)
* [Functions, Classes, and Modern Python Features](#7.2)

## Overview of Feature Support

The pycdc decompiler supports a wide range of Python language features across versions 1.x through 3.13. The system relies on a mapping between bytecode instructions and `ASTNode` types defined in `ASTNode.h`.

### AST System Mapping
The following diagram bridges the "Natural Language" Python features to the internal "Code Entity" `ASTNode` types used to represent them.

**Diagram: Python Feature to AST Node Mapping**
```mermaid
graph TD
    subgraph "Python Syntax Space"
        IfElse["if / else / ternary"]
        Loops["for / while / async for"]
        Ops["+ / - / * / @ / <<"]
        Slices["obj[1:3] / obj[:]"]
        Strings["f-strings / literals"]
    end

    subgraph "Code Entity Space (ASTNode.h)"
        ASTTernary["ASTTernary"]
        ASTBlock["ASTBlock (BLK_IF, BLK_ELSE)"]
        ASTIterBlock["ASTIterBlock"]
        ASTBinary["ASTBinary"]
        ASTSlice["ASTSlice"]
        ASTJoinedStr["ASTJoinedStr"]
        ASTFormattedValue["ASTFormattedValue"]
    end

    IfElse --> ASTTernary
    IfElse --> ASTBlock
    Loops --> ASTIterBlock
    Ops --> ASTBinary
    Slices --> ASTSlice
    Strings --> ASTJoinedStr
    Strings --> ASTFormattedValue

    style ASTTernary stroke-dasharray: 5 5
```
Sources: [ASTNode.h:12-25](), [ASTree.cpp:53-74]()

## Core Language Features

### Expressions and Operators
Pycdc supports a full suite of unary, binary, and comparison operators. These are handled by `ASTUnary`, `ASTBinary`, and `ASTCompare` respectively.

| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| **Unary Ops** | `ASTUnary` | Handles `+`, `-`, `~`, `not`. [ASTNode.cpp:19-25]() |
| **Binary Ops** | `ASTBinary` | Handles arithmetic, bitwise, and matrix multiplication (`@`). [ASTNode.cpp:29-39]() |
| **Inplace Ops** | `ASTBinary` | Supports `+=`, `-=`, `*=`, etc. via `is_inplace()`. [ASTNode.h:151]() |
| **Comparisons** | `ASTCompare` | Reconstructs `<`, `<=`, `==`, `!=`, `in`, `is`. [ASTNode.cpp:167-174]() |

### Slicing and Subscripting
The decompiler distinguishes between simple indexing and complex slicing.
* **Subscripts**: Handled via `NODE_SUBSCR`. [ASTNode.h:16]()
* **Slices**: `ASTSlice` supports various slice formats (`obj[:]`, `obj[1:]`, `obj[:2]`, `obj[1:2]`). [ASTNode.h:181-189]()
* **Store Slicing**: Supported via `ASTStore` where the destination is an `ASTSlice`. [tests/input/store_slice.py:3-6]()

Sources: [ASTNode.h:109-189](), [ASTNode.cpp:19-174]()

## Advanced and Modern Features

### F-Strings (Python 3.6+)
F-strings are reconstructed using a combination of `ASTJoinedStr` and `ASTFormattedValue`. The decompiler handles complex interpolations, including lambda expressions and format specifiers.

**Diagram: F-String AST Structure**
```mermaid
graph TD
    subgraph "ASTNode Hierarchy"
        JS["ASTJoinedStr (NODE_JOINEDSTR)"]
        FV["ASTFormattedValue (NODE_FORMATTEDVALUE)"]
        CONST["ASTObject (Literal String)"]
    end

    JS -->|"contains list of"| JS_List["ASTNodeList"]
    JS_List --> FV
    JS_List --> CONST
    FV -->|"expression"| EXPR["ASTNode (e.g., ASTBinary)"]
    FV -->|"format_spec"| FS["ASTNode (Optional)"]
```
Sources: [ASTNode.h:18-21](), [ASTree.cpp:10-16](), [tests/input/f-string.py:21-31]()

### Async/Await and Generators
Pycdc supports the evolution of Python's asynchronous model:
* **Generators**: Reconstructs `yield` and `yield from` using `ASTReturn` with specific `RetType` enums. [ASTNode.h:206-221]()
* **Async Control Flow**: Supports `async def`, `await` (`NODE_AWAITABLE`), and `async for` (`BLK_AS_FOR`). [ASTNode.h:18](), [ASTNode.cpp:205]()

Sources: [ASTNode.h:206-221](), [tests/input/async_for.py:1-38]()

### Exception Handling (Python 3.11+)
The decompiler has been updated to support the "zero-cost" exception handling introduced in Python 3.11, which uses an exception table instead of explicit `SETUP_FINALLY` opcodes.
* **Exception Tables**: Parsed in `BuildFromCode` using `code->exceptionTableEntries()`. [ASTree.cpp:99-101]()
* **Block Reconstruction**: Logic in `BuildFromCode` uses these entries to inject `ASTContainerBlock` and `ASTBlock::BLK_TRY` at the correct offsets. [ASTree.cpp:117-141]()

For more details, see [Control Flow and Exception Handling](#7.1).

## Limitations and Known Issues

1.  **Nested F-Strings**: Currently not supported. [ASTree.cpp:15]()
2.  **F-String Backslashes**: Expressions within f-strings containing backslashes are not supported due to Python language restrictions often not being mirrored in bytecode. [ASTree.cpp:14]()
3.  **Complex Control Flow**: Certain combinations of `try/except` inside loops (especially with `continue`) are marked as known failures (`xfail`). [tests/xfail/loop_try_except.3.7.pyc]()

Sources: [ASTree.cpp:10-15](), [tests/xfail/loop_try_except.3.7.pyc]()

---

# Page: Control Flow and Exception Handling

# Control Flow and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [tests/compiled/async_for.3.7.pyc](tests/compiled/async_for.3.7.pyc)
- [tests/compiled/test_exception_match_py311.3.11.pyc](tests/compiled/test_exception_match_py311.3.11.pyc)
- [tests/compiled/test_raise_varargs.3.12.pyc](tests/compiled/test_raise_varargs.3.12.pyc)
- [tests/input/async_for.py](tests/input/async_for.py)
- [tests/input/loop_try_except.py](tests/input/loop_try_except.py)
- [tests/input/test_exception_match_py311.py](tests/input/test_exception_match_py311.py)
- [tests/input/test_raise_varargs.py](tests/input/test_raise_varargs.py)
- [tests/tokenized/async_for.txt](tests/tokenized/async_for.txt)
- [tests/tokenized/loop_try_except.txt](tests/tokenized/loop_try_except.txt)
- [tests/tokenized/test_exception_match_py311.txt](tests/tokenized/test_exception_match_py311.txt)
- [tests/tokenized/test_raise_varargs.txt](tests/tokenized/test_raise_varargs.txt)
- [tests/xfail/loop_try_except.3.7.pyc](tests/xfail/loop_try_except.3.7.pyc)
- [tests/xfail/test_with.3.4.pyc](tests/xfail/test_with.3.4.pyc)
- [tests/xfail/test_with.3.5.pyc](tests/xfail/test_with.3.5.pyc)

</details>



The reconstruction of structured control flow from flat bytecode is one of the most complex tasks in `pycdc`. Python bytecode uses jump instructions (`JUMP_FORWARD`, `POP_JUMP_IF_FALSE`, etc.) to implement high-level constructs like `if` statements and loops. `pycdc` analyzes these jump targets to rebuild the Abstract Syntax Tree (AST) using specialized block nodes.

## Block Architecture

All control flow structures are represented by subclasses of `ASTBlock`. A block defines a scope of execution with a specific start and end offset within the bytecode.

| Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `ASTBlock` | Base class for all blocks. | Manages a list of `ASTNode` children and the block type [ASTNode.h:261-285](). |
| `ASTCondBlock` | Handles `if`, `elif`, `else`, and `except`. | Stores a condition expression and a jump target for the "next" branch [ASTNode.h:290-307](). |
| `ASTIterBlock` | Handles `for` and `while` loops. | Stores the iterator (for loops) and the loop end offset [ASTNode.h:322-340](). |
| `ASTContainerBlock` | A meta-block for `try` and `with`. | Groups multiple related blocks (e.g., `try`, `except`, `finally`) together [ASTNode.h:310-319](). |

### Control Flow Data Structures
The following diagram illustrates how the `BuildFromCode` function uses a stack of blocks to manage nesting.

**Block Nesting and Stack Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        BFC["BuildFromCode()"]
        BLOCK_STACK["std::stack&lt;PycRef&lt;ASTBlock&gt;&gt; blocks"]
        CUR_BLOCK["PycRef&lt;ASTBlock&gt; curblock"]
        STACK_HIST["stackhist_t stack_hist"]
    end

    subgraph "Logic Flow"
        BFC -->|Initializes| BLOCK_STACK
        BLOCK_STACK -->|Top element| CUR_BLOCK
        BFC -->|Encounter Jump/Exception| PUSH_BLOCK["Push new ASTBlock"]
        PUSH_BLOCK --> BLOCK_STACK
        BFC -->|Offset == block->end()| POP_BLOCK["Pop ASTBlock"]
        POP_BLOCK -->|Append to parent| PARENT_BLOCK["curblock->append(prev)"]
    end
    
    subgraph "Context Management"
        STACK_HIST -->|Saves stack state| BFC
        BFC -->|Restores on Exception| STACK_HIST
    end
```
**Sources:** [ASTree.cpp:76-88](), [ASTree.cpp:143-168](), [ASTree.cpp:170-195]()

## If/Else and Ternary Reconstruction

Python uses conditional jumps (`POP_JUMP_IF_FALSE` or `JUMP_IF_FALSE_OR_POP`) to branch. `pycdc` identifies these and creates an `ASTCondBlock`.

1.  **Branching**: When a conditional jump is met, `pycdc` creates an `ASTCondBlock` (type `BLK_IF`) with the jump target as the block's end [ASTree.cpp:1255-1275]().
2.  **Else/Elif**: If the end of an `if` block is reached and a `JUMP_FORWARD` is found, it typically indicates an `else` or `elif`. The decompiler transforms the current block and extends the analysis [ASTree.cpp:1278-1290]().
3.  **Ternary Detection**: `pycdc` performs a post-processing check in `CheckIfExpr`. If it detects an `else` block immediately followed by an `if` block where both are producing values for the stack, it collapses them into an `ASTTernary` node [ASTree.cpp:53-74]().

## Loops: While and For

Loops are identified by backward jumps (`JUMP_ABSOLUTE` or `JUMP_BACKWARD`).

*   **For Loops**: Triggered by `FOR_ITER`. The decompiler pushes an `ASTIterBlock` (type `BLK_FOR`). The instruction's operand determines the jump target for when the iteration completes [ASTree.cpp:1098-1115]().
*   **While Loops**: Often identified by the structure of the conditional jump and the presence of a backward jump at the end of the block.
*   **Async For**: Python 3.5+ uses `GET_AITER` and `GET_ANEXT`. These are handled by `ASTIterBlock` with the type `BLK_ASYNCFOR` [ASTree.cpp:1118-1134]().

**Sources:** [ASTree.cpp:1098-1134](), [ASTNode.h:322-340](), [ASTNode.cpp:200-207]()

## Exception Handling

Exception handling implementation differs significantly between older Python versions and Python 3.11+.

### Traditional Try/Except/Finally (Pre-3.11)
The decompiler relies on `SETUP_FINALLY` and `SETUP_EXCEPT` opcodes. These opcodes define the start of a protected region and provide a jump target for the handler. `pycdc` uses `ASTContainerBlock` to wrap the `try` block and its associated `except`/`finally` blocks [ASTree.cpp:1440-1460]().

### Python 3.11+ Exception Tables
Python 3.11 removed `SETUP_` opcodes in favor of a flat "Exception Table" stored in the code object.
1.  **Table Parsing**: `PycCode` parses the table into `PycExceptionTableEntry` structures [pyc_code.cpp:500-530]().
2.  **Table Analysis**: Inside `BuildFromCode`, the decompiler checks if the current `pos` matches a `start_offset` in the exception table [ASTree.cpp:117-141]().
3.  **Block Insertion**: If a match is found with `stack_depth == 0`, a `BLK_CONTAINER` and a `BLK_TRY` are pushed onto the block stack [ASTree.cpp:127-140]().

**Exception Table Processing Flow**
```mermaid
graph LR
    subgraph "Data Input"
        CODE_OBJ["PycCode Object"]
        EX_TABLE["Exception Table (bytes)"]
    end

    subgraph "Parsing Logic"
        CODE_OBJ -->|exceptionTableEntries()| PARSER["PycExceptionTableEntry Parser"]
        PARSER --> ENTRIES["std::vector&lt;PycExceptionTableEntry&gt;"]
    end

    subgraph "Decompilation Loop"
        ENTRIES -->|Compare pos| MATCH{"pos == entry.start_offset?"}
        MATCH -->|Yes| PUSH_TRY["Push BLK_TRY"]
        PUSH_TRY -->|Set Target| TARGET["entry.target"]
    end
```
**Sources:** [ASTree.cpp:99-141](), [pyc_code.h:118-124](), [pyc_code.cpp:500-530]()

## With Statements

`with` statements are handled via `SETUP_WITH` (pre-3.11) or by analyzing the `BEFORE_WITH` opcode (3.11+).

*   The decompiler pushes an `ASTBlock` of type `BLK_WITH`.
*   The context manager expression is popped from the stack and assigned to the block [ASTree.cpp:1462-1485]().
*   For `async with`, the decompiler looks for `BEFORE_ASYNC_WITH` or `GET_AWAITABLE` sequences following the context manager setup [ASTree.cpp:1487-1505]().

**Sources:** [ASTree.cpp:1462-1505](), [ASTNode.h:202-207]()

---

# Page: Functions, Classes, and Modern Python Features

# Functions, Classes, and Modern Python Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [scripts/token_dump](scripts/token_dump)
- [tests/compiled/GEN_START.3.10.pyc](tests/compiled/GEN_START.3.10.pyc)
- [tests/compiled/f-string.3.7.pyc](tests/compiled/f-string.3.7.pyc)
- [tests/compiled/private_name.3.0.pyc](tests/compiled/private_name.3.0.pyc)
- [tests/compiled/test_class_method_py3.3.3.pyc](tests/compiled/test_class_method_py3.3.3.pyc)
- [tests/compiled/test_functions_py3.3.0.pyc](tests/compiled/test_functions_py3.3.0.pyc)
- [tests/compiled/test_functions_py3.3.4.pyc](tests/compiled/test_functions_py3.3.4.pyc)
- [tests/compiled/unicode_future.2.6.pyc](tests/compiled/unicode_future.2.6.pyc)
- [tests/compiled/unicode_future.2.7.pyc](tests/compiled/unicode_future.2.7.pyc)
- [tests/compiled/variable_annotations.3.8.pyc](tests/compiled/variable_annotations.3.8.pyc)
- [tests/compiled/yield_from.3.5.pyc](tests/compiled/yield_from.3.5.pyc)
- [tests/compiled/yield_from.3.7.pyc](tests/compiled/yield_from.3.7.pyc)
- [tests/compiled/yield_from.3.9.pyc](tests/compiled/yield_from.3.9.pyc)
- [tests/input/GEN_START.py](tests/input/GEN_START.py)
- [tests/input/f-string.py](tests/input/f-string.py)
- [tests/input/test_class.py](tests/input/test_class.py)
- [tests/input/test_class_method.py](tests/input/test_class_method.py)
- [tests/input/test_functions_py3.py](tests/input/test_functions_py3.py)
- [tests/input/variable_annotations.py](tests/input/variable_annotations.py)
- [tests/tokenized/GEN_START.txt](tests/tokenized/GEN_START.txt)
- [tests/tokenized/f-string.txt](tests/tokenized/f-string.txt)
- [tests/tokenized/test_class_method_py3.txt](tests/tokenized/test_class_method_py3.txt)
- [tests/tokenized/test_class_py3.txt](tests/tokenized/test_class_py3.txt)
- [tests/tokenized/test_functions_py3.txt](tests/tokenized/test_functions_py3.txt)
- [tests/tokenized/variable_annotations.txt](tests/tokenized/variable_annotations.txt)
- [tests/xfail/test_class_py3.3.3.pyc](tests/xfail/test_class_py3.3.3.pyc)
- [tests/xfail/test_functions_py3.3.7.pyc](tests/xfail/test_functions_py3.3.7.pyc)

</details>



This section documents the decompiler's support for Python's structural components—functions and classes—along with modern syntax features introduced in Python 3.x, such as asynchronous programming, f-strings, and type annotations.

## Function Definitions and Argument Handling

`pycdc` reconstructs function definitions by identifying the `MAKE_FUNCTION` opcode. The decompiler supports a wide array of argument types across different Python versions, including positional-only, keyword-only, and variable arguments (`*args`, `**kwargs`).

### Implementation Details
When `MAKE_FUNCTION` is encountered in `BuildFromCode`, the decompiler pops the function name and the associated code object from the stack [ASTree.cpp:1150-1160](). Depending on the Python version and the flags passed to `MAKE_FUNCTION`, it also pops default values and keyword-only defaults [ASTree.cpp:1170-1200]().

*   **ASTFunction**: This node stores the code object, default arguments, and keyword-only arguments [ASTNode.h:252-254]().
*   **Lambda Expressions**: Identified by checking if the function name is `<lambda>`. The `inLambda` flag is used during serialization to suppress `return` keywords and newlines [ASTree.cpp:25-26]().

### Argument Types Mapping
| Feature | Implementation Logic |
| :--- | :--- |
| **Positional-only** | Handled via the code object's `co_argcount` and `co_posonlyargcount` (Python 3.8+) [ASTree.cpp:1180-1200](). |
| **Keyword-only** | Popped from the stack when the `0x02` flag is set on `MAKE_FUNCTION` [ASTree.cpp:1175-1185](). |
| **\*args / \*\*kwargs** | Detected by inspecting the `CO_VARARGS` and `CO_VARKEYWORDS` flags in the code object's flags [ASTree.cpp:1210-1220](). |

**Sources:** [ASTree.cpp:1150-1220](), [ASTNode.h:248-265]()

---

## Class Definitions and LOAD_BUILD_CLASS

Python classes are built using a specialized protocol involving the `LOAD_BUILD_CLASS` opcode.

### The Build Process
1.  **LOAD_BUILD_CLASS**: Pushes the built-in `__build_class__` function onto the stack [ASTree.cpp:1100-1110]().
2.  **Function Creation**: A function (the class body) is created and pushed.
3.  **CALL_FUNCTION**: The decompiler recognizes a call where the first argument is the result of `LOAD_BUILD_CLASS`. This is transformed into an `ASTClass` node [ASTree.cpp:1120-1140]().

### Data Flow for Class Construction
The following diagram illustrates how bytecode instructions are transformed into an `ASTClass` entity.

**Diagram: Class Construction Data Flow**
```mermaid
graph TD
    OpBC["LOAD_BUILD_CLASS (Opcode)"] --> NodeBC["ASTLoadBuildClass (Node)"]
    OpFunc["MAKE_FUNCTION (Class Body)"] --> NodeFunc["ASTFunction"]
    OpCall["CALL_FUNCTION"] --> Resolver{"Is stack[0] ASTLoadBuildClass?"}
    NodeBC --> Resolver
    NodeFunc --> Resolver
    Resolver -- Yes --> ClassNode["ASTClass (Entity)"]
    ClassNode --> Source["print_src: 'class Name(Bases):'"]
```
**Sources:** [ASTree.cpp:1100-1140](), [ASTNode.h:270-285]()

---

## Modern Python Features

### Async/Await and Generators
`pycdc` supports `async def` and `await` expressions by tracking the `CO_COROUTINE` and `CO_ASYNC_GENERATOR` flags in the `PycCode` object.
*   **Yield / Yield From**: Mapped to `ASTReturn` with types `YIELD` or `YIELD_FROM` [ASTNode.h:209-213]().
*   **Await**: Handled via the `GET_AWAITABLE` opcode, which wraps an expression in an `ASTAwaitable` node [ASTNode.h:355-360]().

### F-Strings (Formatted String Literals)
Introduced in Python 3.6, f-strings are represented in bytecode as a series of values followed by `BUILD_STRING` or `FORMAT_VALUE` and `JOIN_STR`.

*   **ASTFormattedValue**: Handles individual interpolated expressions, including conversion flags (e.g., `!r`, `!s`) and format specifiers [ASTNode.h:365-375]().
*   **ASTJoinedStr**: Aggregates multiple `ASTFormattedValue` and `ASTObject` (static string parts) nodes [ASTNode.h:380-385]().
*   **Quoting**: `pycdc` uses triple quotes (`F_STRING_QUOTE`) for f-strings to safely handle nested quotes within expressions [ASTree.cpp:10-16]().

### Variable Annotations
Supported via the `SETUP_ANNOTATIONS` and `STORE_ANNOTATION` opcodes. The decompiler tracks whether `variable_annotations` are active in the current scope to correctly associate `NODE_ANNOTATED_VAR` with its target and type hint [ASTree.cpp:95-100](), [ASTNode.h:400-405]().

---

## Comprehensions
List, set, dict, and generator comprehensions are decompiled by identifying the specialized function scopes created by the Python compiler.

**Diagram: Comprehension Resolution**
```mermaid
graph LR
    subgraph "Bytecode Space"
        BC_LC["BUILD_LIST"]
        BC_FOR["FOR_ITER"]
        BC_APP["LIST_APPEND / SET_ADD / MAP_ADD"]
    end

    subgraph "AST Entity Space"
        AST_COMP["ASTComprehension"]
        AST_GEN["ASTReturn (YIELD)"]
    end

    BC_LC --> AST_COMP
    BC_FOR --> AST_COMP
    BC_APP --> AST_COMP
    AST_COMP --> Serializer["print_src: '[x for x in list]'"]
```

### Implementation Mapping
| Node Type | Bytecode Trigger | Logic |
| :--- | :--- | :--- |
| **List Comp** | `LIST_APPEND` | Accumulates expressions into an `ASTComprehension` [ASTNode.h:340-350](). |
| **Set Comp** | `SET_ADD` | Similar to list, but uses `NODE_SET` context. |
| **Dict Comp** | `MAP_ADD` | Captures key and value pairs for the comprehension. |
| **Gen Expr** | `YIELD` | Inside a nested code object, identified as a generator expression. |

**Sources:** [ASTree.cpp:1400-1450](), [ASTNode.h:338-352](), [tests/input/f-string.py:28-30]()

---

## Decorators
Decorators are handled by detecting a sequence of `LOAD_NAME` (the decorator) followed by the function/class definition, and finally a `CALL_FUNCTION` that wraps the defined entity. The decompiler rolls these into the `ASTFunction` or `ASTClass` decorator list for clean source output.

**Sources:** [ASTree.cpp:1150-1180](), [ASTNode.h:255-260]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms applicable to the pycdc Python bytecode decompiler project. It provides information about the rights granted to users and the obligations they must fulfill when using, modifying, or distributing the software.

## License Overview

The pycdc project is licensed under the GNU General Public License version 3 (GPL-3.0), a free, copyleft license published by the Free Software Foundation on June 29, 2007 [LICENSE:1-2](). This license ensures users have the freedom to use, study, modify, and share the software while requiring that derivative works remain under the same license terms [LICENSE:10-20]().

```mermaid
flowchart TD
    subgraph "GNU GPL v3 Core Freedoms"
        Freedom0["Freedom to Run"]
        Freedom1["Freedom to Study"]
        Freedom2["Freedom to Share"]
        Freedom3["Freedom to Modify"]
        
        Freedom0 --- Copyleft["Copyleft Protection"]
        Freedom1 --- Copyleft
        Freedom2 --- Copyleft
        Freedom3 --- Copyleft
        
        Copyleft --> Derivatives["Derivative Works<br>Must Remain GPL"]
    end
```

Sources: [LICENSE:1-67]()

## License Applicability to pycdc Components

The GPL-3.0 license applies to "The Program", which refers to any copyrightable work licensed under these terms [LICENSE:80-82](). In this repository, it encompasses all source code, including the decompiler logic, disassembler logic, and the core library.

```mermaid
graph TD
    subgraph "pycdc Codebase Entities"
        GPL["GNU GPL v3 License"] --> Components
        
        subgraph "Components"
            Tools["Executable Tools"]
            Core["pycxx Library"]
        end
        
        subgraph "Tools"
            pycdc["pycdc.cpp"]
            pycdas["pycdas.cpp"]
        end
        
        subgraph "Core Library (pycxx)"
            AST["AST.cpp / ASTNode.h"]
            BytecodeProc["pyc_code.cpp / bytecode_ops.inl"]
            PycObjects["pyc_object.cpp / PycObject.h"]
        end
    end
    
    Tools --> pycdc
    Tools --> pycdas
    Core --> AST
    Core --> BytecodeProc
    Core --> PycObjects
```

Sources: [LICENSE:80-91]()

## User Rights and Obligations

### Rights Granted

Under the GPL-3.0, users of pycdc have the following rights:

1.  **Run the Software**: Use pycdc and pycdas tools without restriction [LICENSE:22-27]().
2.  **Access Source Code**: The "Corresponding Source" must be available for any object code distributed [LICENSE:134-144]().
3.  **Modify**: Create "modified versions" based on the original Program [LICENSE:84-88]().
4.  **Convey**: Distribute copies of the software to others [LICENSE:99-101]().

### License Compliance Requirements

When using or distributing pycdc, users must comply with the following requirements:

| Activity | Requirements |
| :--- | :--- |
| Using pycdc/pycdas without modification | No special requirements for private use. |
| Modifying pycdc for private use | No requirement to publish changes if not "conveying" [LICENSE:92-97](). |
| Distributing original pycdc | Must include a copy of the license and copyright notices [LICENSE:154-159](). |
| Distributing modified pycdc | Must provide "Corresponding Source" and mark the work as modified [LICENSE:208-215](). |
| Incorporating pycdc code into another project | The combined work becomes a "covered work" and must be GPL-3.0 [LICENSE:89-91](). |

Sources: [LICENSE:92-101](), [LICENSE:154-178](), [LICENSE:195-244]()

## Source Code Distribution Requirements

The GPL-3.0 requires that when "conveying" (distributing) pycdc in object code form, the "Corresponding Source" must be provided [LICENSE:245-250]().

```mermaid
flowchart TD
    Distribution["Conveying Object Code<br>(e.g. Compiled Binaries)"]
    
    Distribution --> OptionA["Section 6a:<br>Physical Distribution"]
    Distribution --> OptionB["Section 6b:<br>Written Offer"]
    Distribution --> OptionC["Section 6d:<br>Network Server Access"]
    
    OptionA --> RequirementA["Include Source on<br>Physical Medium"]
    OptionB --> RequirementB["Provide Written Offer<br>Valid for 3+ Years"]
    OptionC --> RequirementC["Offer Source from same<br>Network Location"]
    
    RequirementA --> Compliance["GPL-3.0 Compliance"]
    RequirementB --> Compliance
    RequirementC --> Compliance
```

Sources: [LICENSE:245-294]()

## No Warranty Provision

As specified in the license, the Program is provided "as is" without warranty of any kind [LICENSE:589-594](). The authors and copyright holders are not liable for damages resulting from the use of the software [LICENSE:604-610]().

```mermaid
graph LR
    subgraph "Warranty and Liability Disclaimers"
        NoWarranty["Disclaimer of Warranty<br>(Section 15)"]
        LimitedLiability["Limitation of Liability<br>(Section 16)"]
    end
    
    NoWarranty --> UserRisk["'AS IS' Condition"]
    LimitedLiability --> UserRisk["No Liability for Damages"]
```

Sources: [LICENSE:589-619]()

## License Implications for Derivative Works

When creating projects that build upon or incorporate pycdc code, the GPL-3.0 "copyleft" nature applies to the "work as a whole" [LICENSE:227-230]().

| Type of Work | License Requirement |
| :--- | :--- |
| Modified version of `AST.cpp` | Must be licensed under GPL-3.0 [LICENSE:211-213](). |
| Linking `pycxx` library into a new app | The entire application must be licensed under GPL-3.0 [LICENSE:227-230](). |
| Shell script calling `pycdc` binary | Generally considered "mere aggregation" if they remain separate programs [LICENSE:237-244](). |
| Documentation or non-software assets | May be under different licenses unless they contain Program code. |

Sources: [LICENSE:208-244](), [LICENSE:343-405]()

## Full License Text

The complete text of the GNU General Public License version 3 is included in the repository in the `LICENSE` file [LICENSE:1-674](). It contains detailed definitions of "Corresponding Source", "System Libraries", and the legal framework for termination of rights in case of violation [LICENSE:406-424]().

For additional guidance on GPL compliance, users can refer to:
*   [GNU GPL Frequently Asked Questions](https://www.gnu.org/licenses/gpl-faq.html)
*   [Free Software Foundation Licensing Information](https://www.fsf.org/licensing/)

Sources: [LICENSE:1-674]()

---

# Page: Glossary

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