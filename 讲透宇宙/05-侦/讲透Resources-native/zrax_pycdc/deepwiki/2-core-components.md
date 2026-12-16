<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 2 Core Components · fetched 2026-11-16 -->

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

