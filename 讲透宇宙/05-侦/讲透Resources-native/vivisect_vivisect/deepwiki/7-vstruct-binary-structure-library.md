<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 7 vstruct: Binary Structure Library · fetched 2026-11-16 -->

# vstruct: Binary Structure Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)

</details>



`vstruct` is a powerful, pure-python library used throughout the Vivisect project to define, parse, and emit binary data structures. It provides a declarative way to map raw bytes to Python objects, supporting complex nesting, conditional parsing, and bit-level manipulation.

The library is designed to be architecture-independent while providing the flexibility needed for low-level binary analysis, such as parsing executable headers (PE, ELF, Mach-O), filesystem structures, and network protocols.

### Relationship to Code Entities

The following diagram illustrates how `vstruct` abstractions bridge the gap between raw binary data and structured Python objects.

**Structure Parsing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Binary Data" --> "Field Definitions"
        "Field Definitions" --> "Structured Object"
    end

    subgraph "Code Entity Space"
        "Bytes"["Raw Bytes / File Descriptor"] -- "vsParse() / vsParseFd()" --> "VStruct_Instance"["VStruct Instance"]
        "VStruct_Instance" -- "contains" --> "v_prim_Subclasses"["v_prim Subclasses (v_uint32, v_str, etc.)"]
        "VStruct_Instance" -- "triggers" --> "Callbacks"["pcb_&lt;fieldname&gt; / vsAddParseCallback"]
        
        "VStruct"["class VStruct"] -- "inherits" --> "v_base"["class v_base"]
        "v_prim"["class v_prim"] -- "inherits" --> "v_base"
        "v_number"["class v_number"] -- "inherits" --> "v_prim"
    end

    "Bytes" -.-> "VStruct"
    "v_prim_Subclasses" -.-> "v_prim"
```
Sources: [vstruct/primitives.py:32-64](), [vstruct/__init__.py:45-74](), [vstruct/__init__.py:159-185]()

---

### Core Components

`vstruct` is built on a hierarchy of base classes that define the behavior of individual fields and aggregate structures.

| Component | Description | Key Code Symbols |
| --- | --- | --- |
| **Primitives** | Basic data types like integers (8-64 bit), strings, and pointers. | `v_uint32`, `v_str`, `v_ptr`, `v_enum` |
| **VStruct** | The primary container for grouping fields into a logical structure. | `VStruct`, `vsAddField`, `vsParse` |
| **Bitfields** | Specialized structures for parsing non-byte-aligned data. | `VBitField`, `v_bits` |
| **Callbacks** | Mechanism to handle dynamic structures where one field determines the size or type of another. | `vsAddParseCallback`, `pcb_<name>` |

#### vstruct Core: Primitives and VStruct
The core library defines the `v_base` and `v_prim` classes which handle endianness and the basic `vsParse`/`vsEmit` interface [vstruct/primitives.py:32-72](). `VStruct` allows for complex nesting, where a structure can contain other `VStruct` instances or `VArray` collections [vstruct/__init__.py:45-63]().

For details, see [vstruct Core: Primitives, VStruct, and Bitfields](#7.1).

#### vstruct Format Definitions
The `vstruct/defs/` directory contains a vast library of pre-defined structures for common file formats and operating system internals. These definitions allow Vivisect to automatically apply structure metadata to workspaces.

For details, see [vstruct Format Definitions](#7.2).

---

### Integration with Vivisect

In the Vivisect workspace, `vstruct` is used to define `LOC_STRUCT` locations. When a structure is applied to a memory address, the `WorkspaceRenderer` uses the `vstruct` definition to display the data in a human-readable format.

**Vivisect Structure Application**
```mermaid
graph LR
    subgraph "Vivisect Workspace"
        "VivWorkspace"["VivWorkspace"] -- "makeStructure()" --> "LOC_STRUCT"["Location: LOC_STRUCT"]
    end

    subgraph "vstruct Engine"
        "VStructDef"["VStruct Definition"] -- "instantiates" --> "VInstance"["VStruct Instance"]
        "VInstance" -- "vsParse()" --> "MemCanvas"["Memory Canvas / Renderer"]
    end

    "LOC_STRUCT" -- "references" --> "VStructDef"
    "VivWorkspace" -- "readMemory()" --> "VInstance"
```
Sources: [vivisect/renderers/__init__.py:160-214](), [vivisect/tests/testvstruct.py:10-34]()

### Key Features

*   **Endianness Support**: Fields can be individually set as big or little endian, or the entire structure can be toggled using `vsSetEndian()` [vstruct/__init__.py:120-124]().
*   **Fast Mode**: For performance-critical parsing (e.g., large arrays of simple primitives), `vstruct` supports a "fast" mode that bypasses callbacks and uses the `struct` module directly [vstruct/__init__.py:159-177]().
*   **C-Style Parsing**: The library includes a `CVStruct` helper that can approximate C structure definitions [vstruct/tests/testbasic.py:22-35]().
*   **Memory Mapping**: The `MemObjFile` class allows `vstruct` to treat a Vivisect memory object like a standard file descriptor for parsing [vstruct/__init__.py:9-36]().

Sources: [vstruct/primitives.py:1-240](), [vstruct/__init__.py:1-210](), [vstruct/bitfield.py:1-41](), [vivisect/renderers/__init__.py:160-214]()

---

