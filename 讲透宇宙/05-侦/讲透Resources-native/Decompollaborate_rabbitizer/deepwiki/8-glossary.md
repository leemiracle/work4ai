<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [cplusplus/include/generated/AccessType_enum_class.hpp](cplusplus/include/generated/AccessType_enum_class.hpp)
- [cplusplus/include/generated/InstrIdType_enum_class.hpp](cplusplus/include/generated/InstrIdType_enum_class.hpp)
- [cplusplus/include/instructions/InstructionBase.hpp](cplusplus/include/instructions/InstructionBase.hpp)
- [cplusplus/src/instructions/InstructionBase.cpp](cplusplus/src/instructions/InstructionBase.cpp)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/analysis/RabbitizerRegistersTracker.h](include/analysis/RabbitizerRegistersTracker.h)
- [include/analysis/RabbitizerTrackedRegisterState.h](include/analysis/RabbitizerTrackedRegisterState.h)
- [include/common/RabbitizerConfig.h](include/common/RabbitizerConfig.h)
- [include/common/Utils.h](include/common/Utils.h)
- [include/generated/AccessType_enum.h](include/generated/AccessType_enum.h)
- [include/generated/InstrIdType_Names_array.h](include/generated/InstrIdType_Names_array.h)
- [include/generated/InstrIdType_enum.h](include/generated/InstrIdType_enum.h)
- [include/instructions/RabbitizerInstrDescriptor.h](include/instructions/RabbitizerInstrDescriptor.h)
- [include/instructions/RabbitizerInstrId.h](include/instructions/RabbitizerInstrId.h)
- [include/instructions/RabbitizerInstruction.h](include/instructions/RabbitizerInstruction.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [rabbitizer/AccessType.pyi](rabbitizer/AccessType.pyi)
- [rabbitizer/Config.pyi](rabbitizer/Config.pyi)
- [rabbitizer/InstrIdType.pyi](rabbitizer/InstrIdType.pyi)
- [rabbitizer/rabbitizer.pyi](rabbitizer/rabbitizer.pyi)
- [rabbitizer/rabbitizer_global_config.c](rabbitizer/rabbitizer_global_config.c)
- [rabbitizer/rabbitizer_type_Instruction.c](rabbitizer/rabbitizer_type_Instruction.c)
- [rust/src/access_type_enum.rs](rust/src/access_type_enum.rs)
- [rust/src/config.rs](rust/src/config.rs)
- [rust/src/instr_id_type_enum.rs](rust/src/instr_id_type_enum.rs)
- [rust/src/instruction.rs](rust/src/instruction.rs)
- [src/analysis/RabbitizerRegistersTracker.c](src/analysis/RabbitizerRegistersTracker.c)
- [src/analysis/RabbitizerTrackedRegisterState.c](src/analysis/RabbitizerTrackedRegisterState.c)
- [src/common/RabbitizerConfig.c](src/common/RabbitizerConfig.c)
- [src/instructions/RabbitizerInstrDescriptor.c](src/instructions/RabbitizerInstrDescriptor.c)
- [src/instructions/RabbitizerInstrId.c](src/instructions/RabbitizerInstrId.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)
- [tables/tables/AccessType.inc](tables/tables/AccessType.inc)
- [tables/tables/instr_id/cpu/cpu_normal.inc](tables/tables/instr_id/cpu/cpu_normal.inc)
- [tables/tables/instr_id/r5900/r5900_cop2_viwr.inc](tables/tables/instr_id/r5900/r5900_cop2_viwr.inc)
- [tables/tables/instr_id/r5900/r5900_normal.inc](tables/tables/instr_id/r5900/r5900_normal.inc)

</details>



This page provides definitions for codebase-specific terms, MIPS architecture jargon, and internal subsystem names used within `rabbitizer`.

## Core Concepts

### RabbitizerInstruction
The primary structure representing a decoded MIPS instruction. It is designed to be allocation-less, meaning the core C library does not perform heap allocations during its lifecycle.

*   **Implementation**: Defined as a C `struct` containing the raw 32-bit word, the identified `uniqueId`, a pointer to its static `descriptor`, and metadata like `vram` and `category`.
*   **Data Flow**: Initialized via `RabbitizerInstruction_init` and identified via `processUniqueId` functions.
*   **Key File**: [include/instructions/RabbitizerInstruction.h:24-71]()

### UniqueId (RabbitizerInstrId)
A unique numeric identifier for every supported instruction across all architectures. It acts as an index into the global descriptor array.

*   **Implementation**: An enum generated from instruction tables.
*   **Key File**: [include/instructions/RabbitizerInstrId.h:12-20]()
*   **Identification**: [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c]() (implied by logic in [rabbitizer/rabbitizer_type_Instruction.c:45-71]())

### Descriptor (RabbitizerInstrDescriptor)
A static metadata structure associated with a `UniqueId`. It contains properties that define how an instruction behaves without needing to re-decode the bitfield.

*   **Fields**: Includes flags for `isBranch`, `isJump`, `modifiesRd`, `readsRs`, `isFloat`, and an array of `operands`.
*   **Key File**: [include/instructions/RabbitizerInstrDescriptor.h:36-157]()

## Architecture Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Word** | The raw 32-bit encoded MIPS instruction. | [include/instructions/RabbitizerInstruction.h:25-25]() |
| **VRAM** | The Virtual RAM address where the instruction is located; used for calculating branch/jump targets. | [include/instructions/RabbitizerInstruction.h:32-32]() |
| **Delay Slot** | The instruction immediately following a branch or jump which is executed before the jump takes effect. | [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c:162-164]() |
| **GPR** | General Purpose Register (e.g., `$s0`, `$t1`). | [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:145-153]() |
| **COP0/1/2** | Coprocessors. COP0 is System Control, COP1 is FPU, COP2 is architecture-specific (e.g., RSP/GTE). | [include/instructions/RabbitizerInstruction.h:81-110]() |

## Internal Subsystems

### Registers Tracker
A static analysis component that tracks the state of the 32 GPRs across a stream of instructions. It is primarily used to resolve `%hi`/`%lo` (LUI/ADDIU) pointer pairs.

*   **Logic**: It monitors `lui` instructions and subsequent additions or loads/stores to pair constants with their base addresses.
*   **Key Functions**: `RabbitizerRegistersTracker_moveRegisters`, `RabbitizerRegistersTracker_overwriteRegisters`.
*   **Key File**: [src/analysis/RabbitizerRegistersTracker.c:12-21]()

### Toolchain Tweaks
Configuration toggles that adjust disassembly output to match specific legacy compilers or assemblers (e.g., SN64, ProDG, or GNU).

*   **Examples**: `gnuMode`, `sn64DivFix`, `r5900ProdgSnAsInvertedRegs`.
*   **Key File**: [include/common/RabbitizerConfig.h:60-75]()

## Technical Diagrams

### Instruction Identification Data Flow
This diagram illustrates how a raw 32-bit word is transformed into a high-level `RabbitizerInstruction` entity.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw 32-bit Word"]
        Context["VRAM Address"]
    end

    subgraph "Code Entity Space"
        Init["RabbitizerInstruction_init()"]
        Word["self->word"]
        Process["RabbitizerInstruction_processUniqueId()"]
        Lookup["RabbitizerInstrDescriptor_Descriptors[uniqueId]"]
        ID["self->uniqueId"]
        Desc["self->descriptor"]
    end

    Input --> Init
    Context --> Init
    Init --> Word
    Word --> Process
    Process --> ID
    ID --> Lookup
    Lookup --> Desc
```
**Sources**: [include/instructions/RabbitizerInstruction.h:24-35](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:15-30](), [rabbitizer/rabbitizer_type_Instruction.c:45-71]()

### Register Tracking State Machine
This diagram shows how the `RabbitizerRegistersTracker` updates the state of a `TrackedRegisterState` based on instruction types.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LUI["High Half Constant (LUI)"]
        ADDIU["Low Half Constant (ADDIU)"]
        Call["Function Call"]
    end

    subgraph "Code Entity Space: RabbitizerRegistersTracker"
        State["RabbitizerTrackedRegisterState"]
        ProcessLUI["processLui()"]
        ProcessLO["processLo()"]
        Unset["unsetRegistersAfterFuncCall()"]
        Clobber["RabbitizerRegisterDescriptor_isClobberedByFuncCall()"]
    end

    LUI --> ProcessLUI
    ProcessLUI -->|Sets hasLuiValue| State
    ADDIU --> ProcessLO
    ProcessLO -->|Sets hasLoValue| State
    Call --> Unset
    Unset --> Clobber
    Clobber -->|Clears State| State
```
**Sources**: [src/analysis/RabbitizerRegistersTracker.c:150-166](), [include/analysis/RabbitizerTrackedRegisterState.h:15-40](), [src/analysis/RabbitizerRegistersTracker.c:93-148]()

## Abbreviations Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **ISA** | Instruction Set Architecture | The specific MIPS version (MIPS I, II, etc.). |
| **ABI** | Application Binary Interface | Determines register naming (o32, n32, n64). |
| **RSP** | Reality Signal Processor | N64-specific vector processor. |
| **GTE** | Geometry Transformation Engine | PS1-specific coprocessor for 3D math. |
| **VU** | Vector Unit | PS2 R5900-specific vector processors. |
| **MSRV** | Minimum Supported Rust Version | Currently set to 1.66.1. |

**Sources**: [README.md:44-52](), [CHANGELOG.md:153-153](), [rabbitizer/rabbitizer_type_Instruction.c:93-102]()