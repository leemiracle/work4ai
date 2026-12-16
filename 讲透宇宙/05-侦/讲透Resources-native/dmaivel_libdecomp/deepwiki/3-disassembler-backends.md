<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 3 Disassembler Backends · fetched 2026-11-16 -->

# Disassembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/backend.h](include/libdecomp/backend.h)
- [include/libdecomp/backend/capstone.h](include/libdecomp/backend/capstone.h)
- [include/libdecomp/backend/zydis.h](include/libdecomp/backend/zydis.h)

</details>



libdecomp employs a pluggable architecture for machine code analysis through the `DCDisassemblerBackend` interface. This abstraction allows the decompiler to remain agnostic of the specific disassembly library (e.g., Capstone or Zydis) and the underlying instruction set architecture (ISA). By implementing a standard vtable of function pointers, a backend provides the core logic for control flow detection, operand analysis, and lifting native instructions into the decompiler's Intermediate Language (IL).

### The Backend Interface

The `DCDisassemblerBackend` structure [include/libdecomp/backend.h:17-170]() defines the contract between the core decompiler and the disassembly provider. It operates on opaque instruction (`iobj`) and operand (`oobj`) pointers, which are cast to library-specific types within the implementation.

**Key Responsibilities:**
*   **Control Flow Analysis**: Identifying branches (`instruction_is_jump`), calls (`instruction_is_call`), and returns (`instruction_is_ret`) to reconstruct the Control Flow Graph (CFG) [include/libdecomp/backend.h:26-48]().
*   **Operand Introspection**: Extracting register indices, immediate values, and memory displacements [include/libdecomp/backend.h:98-151]().
*   **Register Normalization**: Mapping sub-registers to their largest enclosing parent (e.g., `EAX` to `RAX`) via `operand_register_largest_enclosing_index` [include/libdecomp/backend.h:106-111]().
*   **IL Lifting**: Translating native instructions into the `DCLangOpcodeEnum` set via the `lift_instruction` callback [include/libdecomp/backend.h:163-169]().

For a full technical breakdown of the vtable and how to implement custom backends, see **[DCDisassemblerBackend Interface](#3.1)**.

### Built-in Implementations

libdecomp includes two primary backends that support common architectures.

#### Capstone Backend
The Capstone backend (`DC_DisassemblerCapstone`) provides multi-architecture support, specifically targeting X86, X86-64, and ARM64 [include/libdecomp/backend/capstone.h:24-31](). It manages state using the `DCCapstoneData` structure [include/libdecomp/backend/capstone.h:11-13]() and includes extensive register aliasing tables for X86 modes [include/libdecomp/backend/capstone.h:183-207]().

For details on ARM64 filtering and Capstone-specific lifting, see **[Capstone Backend](#3.2)**.

#### Zydis Backend
The Zydis backend (`DC_DisassemblerZydis`) is optimized for X86 and X86-64. It leverages Zydis's high-performance decoding and provides deep operand comparison logic in `dc_zy_operand_cmp` [include/libdecomp/backend/zydis.h:125-152](). It handles complex X86 memory addressing and provides a direct mapping from Zydis mnemonics to IL opcodes [include/libdecomp/backend/zydis.h:154-178]().

For details on Zydis machine modes and the lifting pipeline, see **[Zydis Backend](#3.3)**.

### Architecture Overview

The following diagram illustrates how the `DCDisassemblerBackend` bridges the gap between third-party disassembly libraries and the libdecomp IL layer.

**Backend Integration Topology**
```mermaid
graph TD
    subgraph "Native Layer (Third-Party)"
        CAP["Capstone (cs_insn)"]
        ZYD["Zydis (ZydisDisassembledInstruction)"]
    end

    subgraph "Backend Interface Space"
        INT["DCDisassemblerBackend (VTable)"]
        DATA["backend_dependent_data"]
    end

    subgraph "Code Entity Space"
        LIFT["lift_instruction()"]
        OP["operand_get_type()"]
        REG["operand_register_largest_enclosing_index()"]
    end

    CAP -->|Wrapped by| INT
    ZYD -->|Wrapped by| INT
    INT --> DATA
    INT --> LIFT
    INT --> OP
    INT --> REG
    
    LIFT -->|Populates| IL["DCLangBasicBlock"]
```
**Sources:** [include/libdecomp/backend.h:17-170](), [include/libdecomp/backend/capstone.h:11-13](), [include/libdecomp/backend/zydis.h:11-13]()

### Instruction Translation Flow

This diagram tracks the flow of a single instruction through the backend's classification and lifting logic.

**Native to IL Transformation Flow**
```mermaid
flowchart LR
    RAW["Raw Bytes"] --> DIS["Disassembler Engine"]
    DIS --> IOBJ["iobj (Opaque)"]
    
    subgraph "Classification"
        IOBJ --> JMP{"instruction_is_jump()"}
        IOBJ --> CALL{"instruction_is_call()"}
    end
    
    subgraph "Lifting Pipeline"
        IOBJ --> LIFT["lift_instruction()"]
        LIFT --> LOAD["il_load()"]
        LIFT --> STORE["il_store()"]
    end
    
    LOAD --> IL["DCLangInstruction"]
    STORE --> IL
```
**Sources:** [include/libdecomp/backend.h:163-169](), [include/libdecomp/backend/zydis.h:180-194](), [include/libdecomp/backend/capstone.h:275-290]()

### Summary Table

| Backend | Supported Architectures | Dependency | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Capstone** | X86, X86-64, ARM64 | `capstone` | Multi-arch support and ARM64 analysis. |
| **Zydis** | X86, X86-64 | `zydis` | High-fidelity X86/X64 decompilation. |

**Sources:**
*   [include/libdecomp/backend.h]()
*   [include/libdecomp/backend/capstone.h]()
*   [include/libdecomp/backend/zydis.h]()

---

