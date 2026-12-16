<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 3 Frontend: Binary Ninja Lifting · fetched 2026-11-16 -->

# Frontend: Binary Ninja Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/frontend/binaryninja/lifter.py](decompiler/frontend/binaryninja/lifter.py)
- [decompiler/frontend/binaryninja/parser.py](decompiler/frontend/binaryninja/parser.py)
- [decompiler/frontend/lifter.py](decompiler/frontend/lifter.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [tests/frontend/test_parser.py](tests/frontend/test_parser.py)

</details>



The Binary Ninja frontend is the primary ingestion point for `dewolf`. It is responsible for interfacing with the Binary Ninja API, extracting Medium Level IL (MLIL) in SSA form, and transforming it into the internal Pseudo IR used by the decompiler pipeline. This process involves lifting architectural types, variables, constants, and control flow structures into a platform-independent representation.

## Overview of the Lifting Process

The lifting process is orchestrated by the `BinaryninjaFrontend`, which coordinates the interaction between the Binary Ninja `BinaryView` and the internal `DecompilerTask`.

1.  **Function Retrieval**: The frontend locates the target function within the `BinaryView` using a string name or hex address [[decompiler/frontend/binaryninja/frontend.py:113-139]()] [[decompiler/frontend/binaryninja/frontend.py:141-166]()].
2.  **Lifting & Parsing**: It initializes a `BinaryninjaLifter` to convert individual IL expressions and a `BinaryninjaParser` to reconstruct the Control Flow Graph (CFG) [[decompiler/frontend/binaryninja/frontend.py:71-81]()].
3.  **Metadata Extraction**: Function signatures, return types, and parameter locations are lifted and stored in the `DecompilerTask` [[decompiler/frontend/binaryninja/frontend.py:76-83]()].

### Frontend Component Interaction

The following diagram illustrates how the frontend components bridge the gap between Binary Ninja's internal representation and the `dewolf` IR.

**Frontend Data Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BV["binaryninja.BinaryView"]
        BN_FUNC["binaryninja.function.Function"]
        MLIL_SSA["MLIL SSA Form"]
    end

    subgraph "Dewolf Frontend"
        BN_FRONT["BinaryninjaFrontend"]
        BN_PARSER["BinaryninjaParser"]
        BN_LIFTER["BinaryninjaLifter"]
        HANDLERS["MLIL Handlers"]
    end

    subgraph "Dewolf IR Space"
        TASK["DecompilerTask"]
        CFG["ControlFlowGraph"]
        PSEUDO_IR["Pseudo IR (Expressions)"]
    end

    BV -->|resolves| BN_FUNC
    BN_FRONT -->|invokes| BN_PARSER
    BN_PARSER -->|iterates| MLIL_SSA
    BN_PARSER -->|calls| BN_LIFTER
    BN_LIFTER -->|dispatches to| HANDLERS
    HANDLERS -->|produces| PSEUDO_IR
    BN_PARSER -->|constructs| CFG
    CFG -->|stored in| TASK
    PSEUDO_IR -->|stored in| CFG
```
**Sources:**
- `BinaryninjaFrontend` definition: [[decompiler/frontend/binaryninja/frontend.py:21-39]()]
- `BinaryninjaParser` and `BinaryninjaLifter` instantiation: [[decompiler/frontend/binaryninja/frontend.py:167-175]()]
- `DecompilerTask` structure: [[decompiler/task.py:18-30]()]

## The Handler Registration Pattern

`dewolf` uses an observer-based pattern to lift MLIL instructions. The `BinaryninjaLifter` maintains a registry of handlers, where each handler is responsible for a specific subset of MLIL instruction types.

- **`ObserverLifter`**: A base class that dispatches MLIL expressions to registered callables based on their class type [[decompiler/frontend/lifter.py:24-32]()].
- **`Handler`**: A base class for specific implementation categories (e.g., `AssignmentHandler`, `TypeHandler`). Upon initialization, these handlers register their specific MLIL-to-IR mapping into the lifter's `HANDLERS` dictionary [[decompiler/frontend/lifter.py:44-52]()] [[decompiler/frontend/binaryninja/lifter.py:22-23]()].
- **Unknown Expressions**: If no handler is registered for a specific IL type, the lifter falls back to `lift_unknown`, which generates an `UnknownExpression` to prevent pipeline failure [[decompiler/frontend/binaryninja/lifter.py:38-44]()].

**Handler Registry Logic**
```mermaid
graph LR
    subgraph "Registry Mechanism"
        LIFTER["BinaryninjaLifter"]
        REG["HANDLERS Dict"]
    end

    subgraph "MLIL Handlers"
        TH["TypeHandler"]
        VH["VariableHandler"]
        AH["AssignmentHandler"]
        CH["ConstantHandler"]
    end

    TH -->|register| REG
    VH -->|register| REG
    AH -->|register| REG
    CH -->|register| REG

    MLIL_INST["MLIL Instruction"] --> LIFTER
    LIFTER -->|lookup| REG
    REG -->|dispatch| AH
    AH -->|return| IR_EXPR["Pseudo IR Expression"]
```
**Sources:**
- `BinaryninjaLifter` initialization and handler registration: [[decompiler/frontend/binaryninja/lifter.py:14-23]()]
- `ObserverLifter.lift` dispatch logic: [[decompiler/frontend/lifter.py:29-32]()]

## Sub-System Details

The lifting process is divided into three major functional areas, detailed in the following child pages:

### [Parser and Lifter: CFG Construction from MLIL](#3.1)
Details the `BinaryninjaParser`, which performs a two-pass construction of the `ControlFlowGraph`. It covers the resolution of control flow edges (True/False, Unconditional, and Indirect), switch table extraction using Binary Ninja's `LookupTableValue`, and tail-call recovery.
For details, see [Parser and Lifter: CFG Construction from MLIL](#3.1).

### [MLIL Handlers: Types, Variables, and Assignments](#3.2)
Focuses on the core data movement handlers. This includes the `TypeHandler` for lifting primitive and complex types, the `VariableHandler` for SSA variables and register pairs, and the `AssignmentHandler` for handling memory stores and variable sets.
For details, see [MLIL Handlers: Types, Variables, and Assignments](#3.2).

### [MLIL Handlers: Constants, Globals, Calls, and Control Flow](#3.3)
Covers the lifting of static data and execution flow. This includes `ConstantHandler` for literals, `GlobalHandler` for data variables and recursive struct resolution, and handlers for function calls and branch instructions.
For details, see [MLIL Handlers: Constants, Globals, Calls, and Control Flow](#3.3).

## Key Classes and Interfaces

| Class | Role |
| :--- | :--- |
| `BinaryninjaFrontend` | Entry point; manages Binary Ninja interaction and high-level lifting task orchestration [[decompiler/frontend/binaryninja/frontend.py:21]()] |
| `BinaryninjaParser` | Converts MLIL basic blocks and edges into a `ControlFlowGraph` [[decompiler/frontend/binaryninja/parser.py:26]()] |
| `BinaryninjaLifter` | Dispatches individual MLIL instructions to specific `Handler` implementations [[decompiler/frontend/binaryninja/lifter.py:14]()] |
| `DecompilerTask` | Data container holding the resulting `CFG`, `Type` information, and `ComplexTypeMap` [[decompiler/task.py:18]()] |

**Sources:**
- `BinaryninjaFrontend`: [[decompiler/frontend/binaryninja/frontend.py:21-166]()]
- `BinaryninjaParser`: [[decompiler/frontend/binaryninja/parser.py:26-150]()]
- `BinaryninjaLifter`: [[decompiler/frontend/binaryninja/lifter.py:14-54]()]
- `DecompilerTask`: [[decompiler/task.py:18-30]()]

---

