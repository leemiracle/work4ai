<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 2 Core C Library Architecture · fetched 2026-11-16 -->

# Core C Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstruction.h](include/instructions/RabbitizerInstruction.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [include/rabbitizer.h](include/rabbitizer.h)
- [src/common/RabbitizerVersion.c](src/common/RabbitizerVersion.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)

</details>



The `rabbitizer` C library is designed as a high-performance, allocation-less MIPS instruction decoding and disassembly engine. Its primary objective is to provide a stable and efficient core that can be easily wrapped by higher-level languages (Python, C++, Rust) while maintaining a minimal footprint suitable for embedded or performance-critical static analysis tools.

## Design Philosophy

The architecture is built around three core principles:
1.  **Allocation-less Execution**: The library does not perform internal dynamic memory allocations. The user is responsible for providing the `RabbitizerInstruction` struct and any buffers required for disassembly strings.
2.  **Instruction-Centric State**: All information regarding a decoded word—including its ID, metadata, and VRAM context—is encapsulated within the `RabbitizerInstruction` struct.
3.  **Table-Driven Metadata**: Instruction behavior (operands, flags, categories) is defined in generated tables, allowing the decoding logic to remain generic across different MIPS variants (CPU, RSP, R5900, etc.).

## System Overview

The following diagram illustrates the relationship between the primary code entities and the logical flow from a raw 32-bit word to a fully identified instruction.

### Instruction Decoding Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Binary Data"]
        B["Instruction Identification"]
        C["Metadata Lookup"]
        D["Human Readable Output"]
    end

    subgraph "Code Entity Space"
        Word["uint32_t word"]
        Init["RabbitizerInstruction_init()"]
        Process["RabbitizerInstruction_processUniqueId()"]
        Table["RabbitizerInstrDescriptor_Descriptors[]"]
        Disasm["RabbitizerInstruction_disassemble()"]
    end

    A --> Word
    Word --> Init
    Init --> B
    B --> Process
    Process --> C
    C --> Table
    Table --> D
    D --> Disasm

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
**Sources:** [include/instructions/RabbitizerInstruction.h:24-71](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:15-30]()

## Core Components

### Instruction Lifecycle and Bitfield Extraction
The `RabbitizerInstruction` struct is the central data structure. It stores the raw `word`, the calculated `uniqueId`, and a pointer to a `descriptor` containing instruction metadata. Bitfield extraction (e.g., getting `rs`, `rt`, `immediate`) is handled via high-performance macros that mask and shift the raw word without overhead.

For details, see [RabbitizerInstruction: Lifecycle and Bitfield Extraction](#2.1).

**Sources:** [include/instructions/RabbitizerInstruction.h:24-112](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:43-59]()

### UniqueId and Descriptor System
Decoding is the process of mapping a `word` to a `RabbitizerInstrId`. This is performed by `processUniqueId` functions specific to the instruction category (e.g., `RabbitizerInstruction_processUniqueId` for standard CPU or `RabbitizerInstructionRsp_processUniqueId` for RSP). Once an ID is assigned, the library uses it to index into the `RabbitizerInstrDescriptor_Descriptors` array to retrieve properties like operand types and CPU flags.

For details, see [Instruction Identification: UniqueId and Descriptor System](#2.2).

**Sources:** [include/instructions/RabbitizerInstrDescriptor.h:1-50](), [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c:9-14]()

### Disassembly Engine
The disassembly engine converts the internal state of a `RabbitizerInstruction` into a string. It follows a "buffer-advance" pattern where the user provides a char buffer, and the engine writes to it while returning the total size required. This allows for two-pass disassembly (size calculation followed by writing) or direct writing to a pre-allocated stack buffer.

For details, see [Disassembly Engine](#2.3).

**Sources:** [include/common/Utils.h:84-120](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:1-100]()

### Operands and Registers
MIPS instructions use various operand types (GPRs, FPRs, immediates, jump targets). The library uses the `RabbitizerOperandType` enum to define how each bitfield should be formatted. The register system supports multiple ABIs (O32, N32, N64), ensuring that registers like `$2` are correctly named (e.g., `$v0` vs `$a2`) based on the global `RabbitizerConfig`.

For details, see [Operand Types and Register System](#2.4).

**Sources:** [include/instructions/RabbitizerOperandType.h:1-20](), [src/instructions/RabbitizerRegister.c:1-50]()

### Configuration System
The library's behavior is tunable via a global `RabbitizerConfig_Cfg` singleton. This configuration controls disassembly formatting (e.g., hex vs decimal immediates), toolchain-specific tweaks (e.g., GNU-style disassembly), and architecture-specific flags like R5900 ProDG SN AS register inversion.

For details, see [Configuration System (RabbitizerConfig)](#2.5).

**Sources:** [include/common/RabbitizerConfig.h:1-60](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:28-30]()

## Architecture Summary Table

| Component | Responsibility | Primary Header |
| :--- | :--- | :--- |
| **Instruction** | State container and bitfield access | `RabbitizerInstruction.h` |
| **Descriptor** | Metadata (flags, operands, category) | `RabbitizerInstrDescriptor.h` |
| **Registry** | Register naming and ABI handling | `RabbitizerRegister.h` |
| **Config** | Global formatting and behavior toggles | `RabbitizerConfig.h` |
| **Tracker** | Data-flow and register state analysis | `RabbitizerRegistersTracker.h` |

**Sources:** [include/rabbitizer.h:8-28]()

---

