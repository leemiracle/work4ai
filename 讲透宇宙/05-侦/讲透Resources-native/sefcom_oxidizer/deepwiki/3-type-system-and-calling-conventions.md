<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 3 Type System and Calling Conventions · fetched 2026-11-16 -->

# Type System and Calling Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/procedures/definitions/common/glibc.json](angr/procedures/definitions/common/glibc.json)
- [angr/procedures/definitions/glibc_decls.txt](angr/procedures/definitions/glibc_decls.txt)
- [angr/procedures/definitions/parse_glibc.py](angr/procedures/definitions/parse_glibc.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_simtypefunction.py](tests/types/test_simtypefunction.py)
- [tests/types/test_types.py](tests/types/test_types.py)

</details>



This section provides an overview of how angr models programming language types and Application Binary Interfaces (ABIs). The system is designed to handle both standard C types and complex Rust abstractions, providing the necessary metadata for symbolic execution, SimProcedures, and decompilation.

The type system and calling convention engine work together to define how data is structured in memory and how it is passed between function boundaries.

## System Architecture

The relationship between types, calling conventions, and variable recovery is foundational to angr's ability to produce high-level pseudocode.

### Data Flow and Code Entity Map
The following diagram illustrates how type definitions from various sources (C headers, JSON databases) are transformed into `SimType` objects and utilized by the `SimCC` engine to resolve function arguments.

**Type and ABI Entity Relationship**
```mermaid
graph TD
    subgraph "Input Space"
        C_Header["C Header Strings"]
        GLIBC_JSON["glibc.json"]
        RUST_DB["Rust Type DB"]
    end

    subgraph "Type System (Code Entity Space)"
        ST[("SimType Hierarchy")]
        ST_Base["SimType [angr/sim_type.py:37-51]"]
        ST_Func["SimTypeFunction [angr/sim_type.py:1000]"]
        ST_Struct["SimStruct [angr/sim_type.py:700]"]
        ST_Rust["RustSimEnum [angr/rust/sim_type.py:44]"]
    end

    subgraph "ABI Engine"
        CC["SimCC Subclasses [angr/calling_conventions.py]"]
        CC_AMD64["SimCCSystemVAMD64"]
        ArgSession["ArgSession"]
    end

    C_Header -->|parse_file| ST
    GLIBC_JSON -->|from_json| ST
    ST_Func -->|arg_locs| CC
    CC -->|locates| SimVariable["SimVariable (Registers/Stack)"]
```
**Sources:** [angr/sim_type.py:37-51](), [angr/calling_conventions.py:1-45](), [angr/procedures/definitions/common/glibc.json:1-25]()

---

## SimType: C and Rust Type Modeling
The `SimType` class hierarchy is the core abstraction for representing data types. It supports basic types (integers, floats), derived types (pointers, arrays), and complex types (structs, unions, and function prototypes).

*   **Hierarchy:** All types inherit from `SimType` [angr/sim_type.py:37](). Specialized classes like `SimStruct` [angr/sim_type.py:700]() and `SimTypePointer` [angr/sim_type.py:450]() model C-style memory layouts.
*   **Parsing:** angr includes a C-style parser powered by `pycparser` and `cxxheaderparser` to convert string declarations into `SimType` objects via `parse_file` [angr/sim_type.py:2000]().
*   **Serialization:** Types can be serialized to and from JSON for persistence in the `KnowledgeBase` [angr/sim_type.py:174-204]().
*   **Rust Extensions:** To support Rust decompilation, the system includes `RustSimEnum`, `RustSimTypeOption`, and `RustSimTypeResult` to handle Algebraic Data Types (ADTs) and fat pointers.

For details, see [SimType: C and Rust Type Modeling](#3.1).

**Sources:** [angr/sim_type.py:37-113](), [angr/utils/library.py:71-104]()

---

## SimCC: Calling Convention Engine
The `SimCC` (Simulation Calling Convention) engine determines how function arguments and return values are mapped to physical hardware entities like registers or stack offsets.

*   **Architecture Support:** angr implements specific ABIs for various architectures, such as `SimCCSystemVAMD64` for Linux x64 and `SimCCMicrosoftAMD64` for Windows [angr/calling_conventions.py:18-21]().
*   **Argument Allocation:** The `ArgSession` lifecycle manages the stateful allocation of arguments, ensuring that complex types (like structs passed by value) are correctly split across multiple registers or spilled to the stack [angr/calling_conventions.py:58-131]().
*   **Refinement:** The system can "refine" abstract memory locations into structured representations based on a `SimType`, allowing the decompiler to show `s->field` instead of `*(base + offset)` [angr/calling_conventions.py:133-181]().

For details, see [SimCC: Calling Convention Engine](#3.2).

**Sources:** [angr/calling_conventions.py:133-200](), [tests/test_calling_conventions.py:33-65]()

---

## Variable Recovery and Type Inference
While `SimType` and `SimCC` provide the *definitions*, the Variable Recovery subsystem discovers the *usage* of variables in a binary.

*   **Variable Recovery:** The `VariableRecoveryFast` analysis identifies `SimVariable` objects, including `SimRegisterVariable` and `SimStackVariable`, by observing how the code accesses registers and memory.
*   **Typehoon:** This is a constraint-based type inference system. It collects constraints from operations (e.g., an addition suggests integer types, a dereference suggests a pointer) and solves them to assign the most likely `SimType` to each recovered variable.
*   **Integration:** Recovered variables and their inferred types are stored in the `VariableManager` within the `KnowledgeBase`.

For details, see [Variable Recovery and Type Inference (Typehoon)](#3.3).

**Sources:** [angr/utils/types.py:79-139](), [angr/sim_type.py:21-24]()

---

## Type System Integration Map

The following table summarizes the primary classes used across the type system:

| Component | Key Classes | Responsibility |
| :--- | :--- | :--- |
| **Definitions** | `SimTypeInt`, `SimStruct`, `SimTypeFunction` | Modeling C/Rust data structures. |
| **Parsing** | `parse_file`, `convert_cproto_to_py` | Converting C source strings to objects. |
| **ABI** | `SimCC`, `SimRegArg`, `SimStackArg` | Mapping types to registers/stack. |
| **Inference** | `Typehoon`, `VariableManager` | Assigning types to raw assembly offsets. |

**Sources:** [angr/sim_type.py:37-42](), [angr/calling_conventions.py:113-130](), [angr/utils/library.py:7-12]()

---

