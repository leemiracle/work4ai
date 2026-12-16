# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [include/rabbitizer.h](include/rabbitizer.h)
- [pyproject.toml](pyproject.toml)
- [src/common/RabbitizerVersion.c](src/common/RabbitizerVersion.c)

</details>



`rabbitizer` is a high-performance, multi-language MIPS instruction decoder API. Originally designed to support decompilation projects, it provides a robust framework for transforming raw 32-bit MIPS words into human-readable assembly and structured metadata for static analysis.

The library is primarily written in C with a strict **allocation-less** philosophy, ensuring that the core decoding logic does not perform any heap allocations [README.md:15-17](). This design allows for extremely fast execution and easy integration into performance-critical tools.

### Core Purpose and Features

*   **Instruction Decoding:** Translates 32-bit words into mnemonic and operand strings [docs/usage_c_api.md:15-27]().
*   **Multi-Architecture Support:** Extensive support for standard MIPS (I-IV) and specialized variants like N64 RSP, PS1 GTE, PSP Allegrex, and PS2 Emotion Engine [README.md:44-51]().
*   **Static Analysis:** Includes a register tracking subsystem for data-flow analysis, such as pairing `%hi`/`lo` relocations and tracking register state across branches [CHANGELOG.md:169-182]().
*   **Toolchain Compatibility:** Offers tweaks to match specific compiler/assembler behaviors, such as SN64 `div` fixes or ProDG SN AS register inversion [README.md:41-43](), [CHANGELOG.md:33-40]().

### System Architecture

The project is organized as a core C library with thin, idiomatic wrappers for other languages. The following diagram illustrates the relationship between the core C entities and the language bindings.

**Library Organization and Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MIPS Instruction"]
        B["Architecture Variant"]
        C["Analysis State"]
        D["Global Settings"]
    end

    subgraph "Code Entity Space (C Core)"
        E["RabbitizerInstruction"]
        F["InstrCategory"]
        G["RabbitizerRegistersTracker"]
        H["RabbitizerConfig_Cfg"]
    end

    subgraph "Language Bindings"
        I["Python: rabbitizer.Instruction"]
        J["Rust: rabbitizer::Instruction"]
        K["C++: rabbitizer::InstructionBase"]
    end

    A --- E
    B --- F
    C --- G
    D --- H

    E --> I
    E --> J
    E --> K
    
    H --> I
    H --> J
    H --> K
```
Sources: [include/rabbitizer.h:10-26](), [README.md:18-23](), [CHANGELOG.md:38-44]()

---

### Supported Architectures

`rabbitizer` supports a wide range of MIPS-based hardware. The architecture is selected via the `InstrCategory` enum or by using specialized instruction initialization functions.

| Architecture | Code Identifier | Notable Features |
| :--- | :--- | :--- |
| **Standard CPU** | `RABBITIZER_INSTR_CATEGORY_CPU` | MIPS I, II, III, and partial IV support [README.md:45-46](). |
| **N64 RSP** | `RABBITIZER_INSTR_CATEGORY_RSP` | Full vector instruction support for the Reality Signal Processor [README.md:47-48](). |
| **PS1 GTE** | `RABBITIZER_INSTR_CATEGORY_R3000GTE` | Geometry Transformation Engine opcodes [README.md:49](). |
| **PSP Allegrex** | `RABBITIZER_INSTR_CATEGORY_R4000ALLEGREX` | Includes VFPU and FPU instruction sets [CHANGELOG.md:225-231](). |
| **PS2 R5900** | `RABBITIZER_INSTR_CATEGORY_R5900` | Emotion Engine specific opcodes and VU instructions [README.md:51](). |

For details on ISA specifics and category selection, see [Supported Architectures](#1.2).

---

### Multi-Language Support

The project provides official bindings for three major ecosystems, all backed by the same C core.

**Instruction Processing Flow**

```mermaid
sequenceDiagram
    participant User as "Application Code"
    participant Wrap as "Language Binding (Py/RS/CPP)"
    participant Core as "C Core (RabbitizerInstruction)"

    User->>Wrap: Initialize(word, vram)
    Wrap->>Core: RabbitizerInstruction_init()
    Core-->>Wrap: 
    User->>Wrap: Decode()
    Wrap->>Core: RabbitizerInstruction_processUniqueId()
    Note over Core: Identifies InstrId & Descriptor
    Core-->>Wrap: 
    User->>Wrap: Disassemble()
    Wrap->>Core: RabbitizerInstruction_getSizeForBuffer()
    Wrap->>Core: RabbitizerInstruction_disassemble()
    Core-->>User: "lw $t0, 0x0(sp)"
```
Sources: [docs/usage_c_api.md:15-35](), [include/instructions/RabbitizerInstruction.h:1-100]()

*   **Python:** A C-extension providing high-level access to decoding and analysis. Available via `pip install rabbitizer` [README.md:61-67]().
*   **Rust:** A crate providing safe wrappers around the C logic. Available via `cargo add rabbitizer` [README.md:102-114]().
*   **C++:** A header-only wrapper providing an object-oriented interface [include/rabbitizer.h:1-28]().

For installation and minimal examples in each language, see [Getting Started](#1.1).

---

### Navigation

*   [Getting Started](#1.1) — Installation and "Hello World" examples for C, Python, and Rust.
*   [Supported Architectures](#1.2) — Detailed breakdown of MIPS variants and `InstrCategory`.
*   [Core C Library Architecture](#2) — Deep dive into the internal allocation-less design and instruction lifecycle.
*   [Static Analysis: Register Tracking](#3) — Documentation on the `RegistersTracker` and data-flow features.
*   [Language Bindings](#4) — Specifics for Python, C++, and Rust integrations.
*   [Table Generation System](#5) — How the library generates instruction tables from `.inc` files.

Sources: [CHANGELOG.md:1-200](), [README.md:1-150](), [pyproject.toml:1-15](), [Cargo.toml:1-15](), [include/common/RabbitizerVersion.h:1-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [pyproject.toml](pyproject.toml)
- [rabbitizer/__init__.pyi](rabbitizer/__init__.pyi)
- [rabbitizer/rabbitizer_module.c](rabbitizer/rabbitizer_module.c)
- [rabbitizer/rabbitizer_module.h](rabbitizer/rabbitizer_module.h)
- [setup.py](setup.py)

</details>



Rabbitizer is a high-performance MIPS instruction decoder API designed to be allocation-less and portable. It supports a wide variety of MIPS architectures including MIPS I-IV, N64 RSP, PS1 GTE, PS2 R5900, and PSP Allegrex [README.md:16-52](). This page provides the necessary steps to integrate `rabbitizer` into Python, Rust, or C projects.

## Installation

Rabbitizer is distributed via standard package managers for Python and Rust, while the C library is typically built from source or integrated as a submodule.

### Python (via pip)
The Python bindings require Python 3.4+ (3.9+ recommended) [pyproject.toml:11](), [README.md:20-21]().
```bash
python3 -m pip install -U rabbitizer
```

### Rust (via crates.io)
Add the dependency to your `Cargo.toml` [README.md:110-113](). The MSRV (Minimum Supported Rust Version) is 1.66.0 [Cargo.toml:14]().
```toml
[dependencies]
rabbitizer = "1.16"
```

### C Library (Source)
The C library is built using a standard `Makefile`. It requires a C11-compliant compiler [setup.py:17]().
```bash
git clone https://github.com/Decompollaborate/rabbitizer.git
cd rabbitizer
make
```

---

## Minimal Working Examples

### Python Example
The Python API wraps the C `RabbitizerInstruction` struct into an `Instruction` class [rabbitizer/rabbitizer_module.h:33]().

```python
import rabbitizer

word = 0x8D4A7E18  # lw $t2, 0x7E18($t2)
vram = 0x80000000

# Initialize and decode
instr = rabbitizer.Instruction(word, vram)

# Disassemble to string
print(instr.disassemble())
```
**Sources:** [rabbitizer/rabbitizer_module.c:58](), [rabbitizer/__init__.pyi:34]()

### Rust Example
The Rust bindings use a `Drop`-based lifecycle to manage the underlying C instruction state [Cargo.toml:22]().

```rust
use rabbitizer::Instruction;

fn main() {
    let word = 0x8D4A7E18;
    let vram = 0x80000000;

    let instr = Instruction::new(word, vram);
    println!("{}", instr.disassemble(None, 0));
}
```
**Sources:** [Cargo.toml:4-16](), [CHANGELOG.md:43-44]()

### C Example
The C API follows an "initialize -> process -> use -> destroy" pattern. The library is allocation-less, so the user provides the buffer for disassembly [README.md:16-17]().

```c
#include "rabbitizer.h"
#include <stdio.h>
#include <stdlib.h>

int main() {
    RabbitizerInstruction instr;
    uint32_t word = 0x8D4A7E18;
    uint32_t vram = 0x80000000;

    // 1. Initialization
    RabbitizerInstruction_init(&instr, word, vram);
    RabbitizerInstruction_processUniqueId(&instr);

    // 2. Buffer Management
    size_t bufferSize = RabbitizerInstruction_getSizeForBuffer(&instr, 0, 0);
    char *buffer = malloc(bufferSize + 1);

    // 3. Disassembly
    RabbitizerInstruction_disassemble(&instr, buffer, NULL, 0, 0);
    printf("%s\n", buffer);

    // 4. Cleanup
    free(buffer);
    RabbitizerInstruction_destroy(&instr);
    return 0;
}
```
**Sources:** [docs/usage_c_api.md:10-35](), [docs/usage_c_api.md:73-85]()

---

## Data Flow and Logic

### Instruction Lifecycle
The following diagram illustrates how a raw 32-bit word is transformed into a human-readable string through the `RabbitizerInstruction` lifecycle.

**Diagram: Instruction Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Hex Word"]
        Output["MIPS Assembly String"]
    end

    subgraph "Code Entity Space"
        Word["0x8D4A7E18"] --> Init["RabbitizerInstruction_init()"]
        Init --> Proc["RabbitizerInstruction_processUniqueId()"]
        Proc --> ID["RabbitizerInstrId"]
        ID --> Size["RabbitizerInstruction_getSizeForBuffer()"]
        Size --> Disasm["RabbitizerInstruction_disassemble()"]
        Disasm --> Buf["char* buffer"]
    end

    Input --> Word
    Buf --> Output
```
**Sources:** [docs/usage_c_api.md:73-108](), [include/common/RabbitizerVersion.h:15-20]()

### Multi-Language Binding Architecture
Rabbitizer provides a core C library that is wrapped by Python, Rust, and C++. The build system ensures consistency across these languages using a table-generation system.

**Diagram: System Architecture and Bindings**
```mermaid
graph BT
    subgraph "Language Bindings"
        PY["Python (setup.py)"]
        RS["Rust (Cargo.toml)"]
        CPP["C++ (rabbitizer.hpp)"]
    end

    subgraph "Core Library"
        C_CORE["C Core (src/)"]
        TABLES[".inc Tables (tables/)"]
    end

    TABLES --> C_CORE
    C_CORE --> PY
    C_CORE --> RS
    C_CORE --> CPP
```
**Sources:** [setup.py:14-15](), [Cargo.toml:16-17](), [rabbitizer/rabbitizer_module.c:37-63]()

---

## Documentation Pointers

| Resource | Description |
| :--- | :--- |
| **C API Usage** | Detailed guide on manual memory management and immediate overrides. [docs/usage_c_api.md:1-217]() |
| **Version Info** | Semantic versioning details for the current release. [include/common/RabbitizerVersion.h:15-31]() |
| **Changelog** | History of architecture support and bug fixes. [CHANGELOG.md:1-170]() |
| **Config System** | Global settings for register naming and toolchain tweaks. [CHANGELOG.md:37-45]() |

**Sources:** [include/common/RabbitizerVersion.h:15-31](), [docs/usage_c_api.md:1-217](), [CHANGELOG.md:1-170]()

---

# Page: Supported Architectures

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/generated/InstrId_Names_array.h](include/generated/InstrId_Names_array.h)
- [include/generated/InstrId_enum.h](include/generated/InstrId_enum.h)
- [include/instructions/RabbitizerInstrCategory.h](include/instructions/RabbitizerInstrCategory.h)
- [include/instructions/RabbitizerInstructionR3000GTE.h](include/instructions/RabbitizerInstructionR3000GTE.h)
- [include/instructions/RabbitizerInstructionR4000Allegrex.h](include/instructions/RabbitizerInstructionR4000Allegrex.h)
- [include/instructions/RabbitizerInstructionR5900.h](include/instructions/RabbitizerInstructionR5900.h)
- [rabbitizer/InstrCategory.pyi](rabbitizer/InstrCategory.pyi)
- [src/instructions/RabbitizerInstrCategory.c](src/instructions/RabbitizerInstrCategory.c)
- [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_OperandType.c](src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_OperandType.c)
- [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c](src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c)
- [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c](src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c)
- [tables/tables/instr_id/RabbitizerInstrId_r5900.inc](tables/tables/instr_id/RabbitizerInstrId_r5900.inc)
- [tests/c/instruction_checks/r5900_disasm.c](tests/c/instruction_checks/r5900_disasm.c)

</details>



Rabbitizer provides a comprehensive MIPS instruction decoder API supporting multiple generations of MIPS hardware. While the core engine focuses on MIPS I, II, and III, the library includes specialized support for console-specific processors such as the N64's RSP, the PS1's GTE, the PS2's Emotion Engine (R5900), and the PSP's ALLEGREX.

## Instruction Categories

To handle the variations across different MIPS implementations, Rabbitizer uses the `RabbitizerInstrCategory` enum. Selecting the correct category is essential for accurate decoding, as different architectures may reuse the same opcodes for different instructions.

### Architecture to Code Mapping
The following diagram illustrates how natural language architecture names map to specific internal C identifiers and category constants.

**Architecture Category Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Standard MIPS (I-IV)"]
        N2["N64 RSP"]
        N3["PS1 GTE"]
        N4["PS2 R5900 (EE)"]
        N5["PSP ALLEGREX"]
    end

    subgraph "Code Entity Space (RabbitizerInstrCategory)"
        C1["RABBITIZER_INSTRCAT_CPU"]
        C2["RABBITIZER_INSTRCAT_RSP"]
        C3["RABBITIZER_INSTRCAT_R3000GTE"]
        C4["RABBITIZER_INSTRCAT_R5900"]
        C5["RABBITIZER_INSTRCAT_R4000ALLEGREX"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    N5 --> C5
```
**Sources:** [include/instructions/RabbitizerInstrCategory.h:9-17](), [src/instructions/RabbitizerInstrCategory.c:10-22]()

---

## Supported ISA Variants

### 1. Standard CPU (MIPS I-IV)
The base category supporting standard MIPS ISA. It includes core integer instructions, floating-point operations (COP1), and system control (COP0).
*   **Target:** General MIPS R4300i (N64), R3000 (PS1), etc.
*   **Key Features:** Support for numeric, O32, N32, and N64 ABI register names [README.md:40]().
*   **Implementation:** Handled via `RabbitizerInstruction_processUniqueId_Normal` and related sub-decoders [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c:103-129]().

### 2. N64 RSP
Reality Signal Processor (RSP) instructions for the Nintendo 64.
*   **Target:** N64 Coprocessor 2 (Signal Processor).
*   **Key Features:** Specialized vector instructions and register aliasing for the RSP's unique architecture [README.md:47-48]().

### 3. PS1 R3000GTE
Geometry Transformation Engine (GTE) support for the PlayStation 1.
*   **Target:** PS1 Coprocessor 2.
*   **Key Features:** Decoding of GTE-specific instructions like `dpct` [CHANGELOG.md:89](). GTE instructions are unique in that they pack multiple parameters (sf, mx, v, cv, lm) into the instruction word [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c:51-58]().
*   **Special Operands:** Custom processing for GTE bitfields like `gbg` and `sf` [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_OperandType.c:12-26]().

### 4. PS2 R5900 (Emotion Engine)
Extended MIPS III for the PlayStation 2.
*   **Target:** Toshiba R5900 core and Vector Units (VU).
*   **Key Features:** 
    *   Multimedia Instruction (MMI) support [tables/tables/instr_id/RabbitizerInstrId_r5900.inc:14-21]().
    *   Support for `vcallms` and specialized VU instructions [tests/c/instruction_checks/r5900_disasm.c:16-26]().
    *   **Toolchain Tweak:** `r5900ProdgSnAsInvertedRegs` for ProDG SN AS compatibility, which inverts register order for `vadda` and `vmsuba` [CHANGELOG.md:33-45]().

### 5. PSP R4000ALLEGREX
The Sony PlayStation Portable's custom CPU.
*   **Target:** PSP Allegrex core.
*   **Key Features:** Support for the VFPU instruction set and named VFPU control registers [CHANGELOG.md:228-232]().
*   **Errata Handling:** `lvl.q` and `lvr.q` are disassembled as `.word` by default due to early hardware errata and poor compiler support [CHANGELOG.md:24-27]().

---

## Decoding Pipeline by Architecture

When a word is initialized via `RabbitizerInstruction_init`, the category determines which architecture-specific `processUniqueId` logic is invoked.

**Instruction Decoding Data Flow**
```mermaid
flowchart TD
    Word["32-bit Word"] --> Init["RabbitizerInstruction_init()"]
    Init --> Category{"InstrCategory?"}
    
    Category -- "CPU" --> CPU["RabbitizerInstruction_processUniqueId()"]
    Category -- "R5900" --> R5900["RabbitizerInstructionR5900_processUniqueId()"]
    Category -- "GTE" --> GTE["RabbitizerInstructionR3000GTE_processUniqueId()"]
    
    R5900 --> R5900Normal["R5900_processUniqueId_Normal()"]
    R5900 --> R5900Special["R5900_processUniqueId_Special()"]
    R5900 --> R5900MMI["R5900_processUniqueId_MMI()"]
    
    GTE --> GTENormal["R3000GTE_processUniqueId_Normal()"]
    GTE --> GTECOP2["R3000GTE_processUniqueId_Coprocessor2_gte()"]

    subgraph "Descriptor Lookup"
        Lookup["Descriptor Array Lookup"]
        Final["uniqueId & descriptor set"]
    end

    R5900Normal --> Lookup
    R5900MMI --> Lookup
    GTECOP2 --> Lookup
    Lookup --> Final
```
**Sources:** [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c:14-90](), [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c:103-129](), [docs/usage_c_api.md:21-22]()

### Architecture-Specific Macros
Each architecture uses specialized macros to extract bitfields from the `word` member of the `RabbitizerInstruction` struct.

| Architecture | Example Bitfield Macros | File |
| :--- | :--- | :--- |
| **R5900** | `RAB_INSTR_R5900_GET_vfs`, `RAB_INSTR_R5900_GET_imm5` | [include/instructions/RabbitizerInstructionR5900.h:22-38]() |
| **GTE** | `RAB_INSTR_R3000GTE_GET_sf`, `RAB_INSTR_R3000GTE_GET_mx` | [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_OperandType.c:20-34]() |
| **Standard** | `RAB_INSTR_GET_opcode`, `RAB_INSTR_GET_function` | [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c:15-36]() |

**Sources:** [include/instructions/RabbitizerInstructionR5900.h:15-40](), [src/instructions/RabbitizerInstructionR3000GTE/RabbitizerInstructionR3000GTE_ProcessUniqueId.c:46-58]()

---

# Page: Core C Library Architecture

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

# Page: RabbitizerInstruction: Lifecycle and Bitfield Extraction

# RabbitizerInstruction: Lifecycle and Bitfield Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstruction.h](include/instructions/RabbitizerInstruction.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Examination.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Operand.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Operand.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)

</details>



The `RabbitizerInstruction` struct is the central data structure of the library, representing a decoded MIPS instruction. The library follows an "allocation-less" philosophy, where the struct is typically stack-allocated and initialized via specific functions rather than dynamic memory allocation.

### The RabbitizerInstruction Struct

The struct contains the raw 32-bit word, decoded identifiers, and metadata used for disassembly and static analysis.

| Field | Type | Description |
| :--- | :--- | :--- |
| `word` | `uint32_t` | The raw 32-bit instruction encoding. |
| `uniqueId` | `RabbitizerInstrId` | The unique identifier for the specific instruction (e.g., `ADDU`). |
| `descriptor` | `RabbitizerInstrDescriptor*` | Pointer to static metadata about the instruction (operands, flags). |
| `vram` | `uint32_t` | The virtual address where this instruction is located. |
| `category` | `RabbitizerInstrCategory` | The architecture category (CPU, RSP, R5900, etc.). |
| `flags` | `uint32_t` | Bitpacked configuration for R5900 specific disassembly behavior. |

**Sources:** [include/instructions/RabbitizerInstruction.h:24-71]()

---

### Lifecycle: Initialization and Destruction

The lifecycle of a `RabbitizerInstruction` is managed through `init` and `destroy` functions. Because the library avoids internal heap allocations for the instruction struct, the `destroy` function is currently a no-op but is provided for API stability and future-proofing.

#### Initialization Flow
The initialization process sets default values and prepares the struct for decoding. Architecture-specific variants (like RSP) wrap the base CPU initialization.

1.  **`RabbitizerInstruction_init`**: Sets the raw word, VRAM, and defaults the category to `RABBITIZER_INSTRCAT_CPU`. It sets the `uniqueId` to `INVALID` until `processUniqueId` is called. [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:15-30]()
2.  **Architecture Wrappers**: Functions like `RabbitizerInstructionRsp_init` call the base init and then override the category and default ID. [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c:6-14]()

#### Destruction
*   **`RabbitizerInstruction_destroy`**: Simply exists to close the lifecycle. [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:32-33]()

**Sources:** [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:15-33](), [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c:6-18]()

---

### Bitfield Extraction (GET and PACK)

Rabbitizer uses a robust set of macros for extracting (GET) and modifying (PACK) MIPS bitfields. These macros utilize utility functions `SHIFTR`, `SHIFTL`, and `BITREPACK` defined in `Utils.h`.

#### Common Macros
| Field | GET Macro | PACK Macro | Bits |
| :--- | :--- | :--- | :--- |
| Opcode | `RAB_INSTR_GET_opcode` | `RAB_INSTR_PACK_opcode` | 26-31 |
| RS | `RAB_INSTR_GET_rs` | `RAB_INSTR_PACK_rs` | 21-25 |
| RT | `RAB_INSTR_GET_rt` | `RAB_INSTR_PACK_rt` | 16-20 |
| RD | `RAB_INSTR_GET_rd` | `RAB_INSTR_PACK_rd` | 11-15 |
| Immediate | `RAB_INSTR_GET_immediate` | `RAB_INSTR_PACK_immediate` | 0-15 |

**Sources:** [include/instructions/RabbitizerInstruction.h:74-144](), [include/common/Utils.h:78-82]()

#### Implementation Logic Diagram: Bitfield Extraction
This diagram bridges the natural language concept of "extracting a register" to the code entities performing the bitwise operations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request 'rs' register"]
    end

    subgraph "Code Entity Space"
        B["RAB_INSTR_GET_rs(self)"]
        C["SHIFTR(word, 21, 5)"]
        D["MASK(word >> 21, 5)"]
    end

    A --> B
    B --> C
    C --> D
```
**Sources:** [include/instructions/RabbitizerInstruction.h:75](), [include/common/Utils.h:79]()

---

### UniqueId Processing

After initialization, the `word` must be decoded into a `uniqueId`. This is performed by `processUniqueId`. The specific implementation depends on the instruction category.

*   **CPU Decoding**: The primary decoder for standard MIPS.
*   **RSP Decoding**: `RabbitizerInstructionRsp_processUniqueId` handles RSP-specific opcodes and vector instructions. [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c:63]()

**Sources:** [include/instructions/RabbitizerInstructionRsp.h:56-63]()

---

### Address and Immediate Calculation

Rabbitizer provides helper functions to calculate jump targets and branch offsets, handling sign extension and PC-relative addressing.

#### Branch and Jump Targets
*   **`RabbitizerInstruction_getBranchOffset`**: Calculates the relative offset for branch instructions. It converts the 16-bit immediate from 2's complement and calculates `(imm * 4) + 4`. [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:94-98]()
*   **`RabbitizerInstruction_getInstrIndexAsVram`**: Calculates the absolute VRAM target for `J` or `JAL`. It shifts the 26-bit `instr_index` left by 2 and combines it with the upper bits of the delay slot address. [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:68-78]()
*   **`RabbitizerInstruction_getBranchVramGeneric`**: A unified helper that returns the absolute destination VRAM regardless of whether the instruction is a branch or a jump. [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:134-139]()

#### Data Flow: Address Calculation
```mermaid
graph LR
    subgraph "Input"
        W["self->word"]
        V["self->vram"]
    end

    subgraph "Logic: RabbitizerInstruction_getInstrIndexAsVram"
        idx["RAB_INSTR_GET_instr_index"]
        shift["<< 2"]
        region["(vram + 4) & 0xF0000000"]
    end

    W --> idx
    idx --> shift
    V --> region
    shift --> OR["BITWISE OR"]
    region --> OR
    OR --> Result["Target VRAM"]
```
**Sources:** [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:68-78](), [include/instructions/RabbitizerInstruction.h:83]()

---

### BlankOut Mechanism

The `RabbitizerInstruction_blankOut` function is used to zero out all operand fields within the `word` while keeping the opcode/functional bits intact. This is useful for identifying instructions by their base encoding or for template matching.

It iterates through the `descriptor->operands` array and applies the corresponding `RAB_INSTR_PACK` macro with a value of `0` for every detected operand.

**Sources:** [src/instructions/RabbitizerInstruction/RabbitizerInstruction.c:165-200]()

---

# Page: Instruction Identification: UniqueId and Descriptor System

# Instruction Identification: UniqueId and Descriptor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cplusplus/include/generated/UniqueId_enum_class.hpp](cplusplus/include/generated/UniqueId_enum_class.hpp)
- [include/generated/InstrDescriptor_Descriptors_array.h](include/generated/InstrDescriptor_Descriptors_array.h)
- [include/generated/InstrId_Names_array.h](include/generated/InstrId_Names_array.h)
- [include/generated/InstrId_enum.h](include/generated/InstrId_enum.h)
- [include/instructions/RabbitizerInstrDescriptor.h](include/instructions/RabbitizerInstrDescriptor.h)
- [include/instructions/RabbitizerInstrId.h](include/instructions/RabbitizerInstrId.h)
- [include/instructions/RabbitizerInstructionR5900.h](include/instructions/RabbitizerInstructionR5900.h)
- [src/instructions/RabbitizerInstrDescriptor.c](src/instructions/RabbitizerInstrDescriptor.c)
- [src/instructions/RabbitizerInstrId.c](src/instructions/RabbitizerInstrId.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c)
- [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c](src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_ProcessUniqueId.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c)
- [tables/tables/instr_id/RabbitizerInstrId_r5900.inc](tables/tables/instr_id/RabbitizerInstrId_r5900.inc)
- [tests/c/instruction_checks/r5900_disasm.c](tests/c/instruction_checks/r5900_disasm.c)

</details>



The core of the `rabbitizer` library is its ability to map a raw 32-bit MIPS word to a specific instruction identity and its associated metadata. This system relies on a two-step process: identifying a `RabbitizerInstrId` (UniqueId) and using that ID to index into a global `RabbitizerInstrDescriptor` array.

## Instruction Identification (UniqueId)

The identification process is handled by architecture-specific `processUniqueId` functions. These functions perform nested bitfield decoding to narrow down the specific instruction.

### The Decoding Flow

When a `RabbitizerInstruction` is initialized, the library extracts the primary opcode and uses a series of switch statements (often populated via `.inc` table files) to determine the `RabbitizerInstrId` [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:16-24]().

1.  **Primary Opcode**: The top 6 bits (opcode) are checked first.
2.  **Sub-decoding**: Depending on the opcode, the system branches into specialized functions:
    *   `Special`: Decodes based on the `function` field (bits 0-5) [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:58-67]().
    *   `Regimm`: Decodes based on the `rt` field (bits 16-20) [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:132-140]().
    *   `Coprocessor`: Decodes based on the `fmt` or `rs` fields [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:186-203]().
3.  **Pseudo-instruction Detection**: If enabled in `RabbitizerConfig`, the library checks if the instruction matches a pseudo-op pattern (e.g., `beq $zero, $zero, label` becomes `b label`) [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:26-53]().

### Code Entity Mapping: Identification Logic

The following diagram bridges the natural language decoding steps to the specific C functions and macros used in the codebase.

**Identification Logic Flow**
```mermaid
graph TD
    A["Raw 32-bit Word"] --> B["RAB_INSTR_GET_opcode()"]
    B --> C["RabbitizerInstruction_processUniqueId_Normal"]
    C --> D{"Opcode Value"}
    D -- "0x00 (SPECIAL)" --> E["RabbitizerInstruction_processUniqueId_Special"]
    D -- "0x01 (REGIMM)" --> F["RabbitizerInstruction_processUniqueId_Regimm"]
    D -- "0x10 (COP0)" --> G["RabbitizerInstruction_processUniqueId_Coprocessor0"]
    D -- "Other" --> H["Lookup in cpu_normal.inc"]
    
    E --> I["RAB_INSTR_GET_function()"]
    I --> J["Lookup in cpu_special.inc"]
    
    J --> K["RabbitizerInstrId (UniqueId)"]
    H --> K
    
    K --> L["Pseudo-op Check (RabbitizerConfig_Cfg)"]
    L --> M["Final RabbitizerInstrId"]
```
Sources: [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:16-203](), [include/instructions/RabbitizerInstrId.h:16-25]()

## The Descriptor System

Once the `RabbitizerInstrId` is determined, it is used as an index into the `RabbitizerInstrDescriptor_Descriptors` array [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:55](). This array contains static metadata for every supported instruction across all MIPS variants.

### RabbitizerInstrDescriptor Structure

The `RabbitizerInstrDescriptor` struct provides the "truth" about an instruction's behavior and requirements [include/instructions/RabbitizerInstrDescriptor.h:36-157]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `operands` | `RabbitizerOperandType[]` | An array of up to 5 operands defining the instruction's syntax [include/instructions/RabbitizerInstrDescriptor.h:37](). |
| `instrType` | `RabbitizerInstrType` | Classification (I-Type, J-Type, R-Type, etc.) [include/instructions/RabbitizerInstrDescriptor.h:38](). |
| `isBranch` / `isJump` | `bool` | Flags identifying control flow instructions [include/instructions/RabbitizerInstrDescriptor.h:45-50](). |
| `readsRs` / `modifiesRd` | `bool` | Register access flags for data-flow analysis [include/instructions/RabbitizerInstrDescriptor.h:78-99](). |
| `doesDereference` | `bool` | Indicates if the instruction accesses memory [include/instructions/RabbitizerInstrDescriptor.h:135](). |
| `accessType` | `RabbitizerAccessType` | Size of memory access (Byte, Word, etc.) [include/instructions/RabbitizerInstrDescriptor.h:155](). |

### Descriptor Indexing and Usage

The relationship between the ID and the Descriptor is a direct array lookup.

**Descriptor Data Flow**
```mermaid
graph LR
    subgraph "ID Space"
        ID["RabbitizerInstrId (enum)"]
    end

    subgraph "Metadata Space"
        ARRAY["RabbitizerInstrDescriptor_Descriptors[]"]
        DESC["RabbitizerInstrDescriptor (struct)"]
    end

    ID -- "Index" --> ARRAY
    ARRAY -- "Returns" --> DESC
    
    DESC -- "operands" --> OP["Operand Decoding"]
    DESC -- "isBranch" --> CF["Control Flow Analysis"]
    DESC -- "modifiesRd" --> DF["Data Flow Analysis"]
```
Sources: [include/instructions/RabbitizerInstrDescriptor.h:159](), [include/generated/InstrDescriptor_Descriptors_array.h:9-43]()

## Operand Aliasing

The system uses `RabbitizerInstrDescriptor_hasOperandAlias` to simplify logic when different architectures use different operand types for the same logical register [src/instructions/RabbitizerInstrDescriptor.c:25]().

For example, `RAB_OPERAND_cpu_rs` is aliased to `RAB_OPERAND_rsp_rs` and `RAB_OPERAND_cpu_immediate_base`, allowing the analysis engine to treat base registers in load/store instructions as a standard `rs` register [src/instructions/RabbitizerInstrDescriptor.c:27-52]().

## Architecture Specifics

While the base CPU uses `RabbitizerInstruction_processUniqueId_Normal`, other categories have their own identification logic:
*   **RSP**: Uses `RabbitizerInstructionRsp_processUniqueId_Normal` which includes vector-specific sub-decoders like `Lwc2` and `Swc2` [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c:16-69]().
*   **R5900**: Includes complex logic for instructions like `vcallms` and multimedia instructions [tests/c/instruction_checks/r5900_disasm.c:16-34]().

Sources: [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:1-203](), [src/instructions/RabbitizerInstrDescriptor.c:1-156](), [include/instructions/RabbitizerInstrDescriptor.h:1-223](), [include/generated/InstrDescriptor_Descriptors_array.h:1-43](), [src/instructions/RabbitizerInstrId.c:1-43](), [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c:1-203]()

---

# Page: Disassembly Engine

# Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [rabbitizer/Utils.pyi](rabbitizer/Utils.pyi)
- [rabbitizer/rabbitizer_submodule_Utils.c](rabbitizer/rabbitizer_submodule_Utils.c)
- [src/common/Utils.c](src/common/Utils.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c)
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c](src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_ProcessUniqueId.c)

</details>



The disassembly engine in `rabbitizer` is responsible for transforming a decoded `RabbitizerInstruction` into a human-readable string representation. It follows an allocation-less philosophy, utilizing a buffer-advance pattern to write directly into caller-provided memory. The engine handles architecture-specific quirks, pseudo-instruction expansion, and toolchain-specific formatting requirements.

## The Disassembly Pipeline

The disassembly process is split into two primary phases: size calculation and actual string generation. This allows callers to pre-allocate exactly the amount of memory needed.

### 1. Buffer Size Calculation
Before disassembly, the engine calculates the required buffer size using `RabbitizerInstruction_getSizeForBufferInstrDisasm` [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:12-39]().

- **Opcode Name**: Fetches the length of the base mnemonic via `RabbitizerInstrId_getOpcodeName` [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:17]().
- **Instruction Suffixes**: Adds space for architecture-specific suffixes (e.g., `.s`, `.d` in FPU instructions) [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:21]().
- **Alignment (LJust)**: Accounts for `RabbitizerConfig_Cfg.misc.opcodeLJust` and any `extraLJust` passed by the caller to ensure column alignment between the opcode and operands [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:28-33]().
- **Operands**: Recursively calculates the size of the operand string [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:36]().

### 2. Instruction Disassembly
The core logic resides in `RabbitizerInstruction_disassembleInstruction` [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:41-67](). It follows a strict sequence of writing to the `dst` buffer and advancing the pointer.

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | Copy Opcode Mnemonic | [RabbitizerInstruction_Disassemble.c:46]() |
| 2 | Process Suffixes | [RabbitizerInstruction_Disassemble.c:48-49]() |
| 3 | Handle Alignment | [RabbitizerInstruction_Disassemble.c:57-60]() |
| 4 | Disassemble Operands | [RabbitizerInstruction_Disassemble.c:62-63]() |
| 5 | Null-terminate | [RabbitizerInstruction_Disassemble.c:65]() |

**Disassembly Logic Flow**
```mermaid
graph TD
    Start["RabbitizerInstruction_disassembleInstruction"] --> Opcode["Write Opcode Name"]
    Opcode --> Suffix["Process Suffixes"]
    Suffix --> HasOperands{Has Operands?}
    HasOperands -- "No" --> End["Null Terminate & Return"]
    HasOperands -- "Yes" --> Align["Apply opcodeLJust + extraLJust"]
    Align --> Operands["Disassemble Operands"]
    Operands --> ImmOver{immOverride?}
    ImmOver -- "Yes" --> Inject["Inject override string"]
    ImmOver -- "No" --> Standard["Process Standard Operands"]
    Standard --> End
    Inject --> End
```
*Sources: [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:41-67](), [include/common/Utils.h:84-120]()*

---

## Buffer-Advance Pattern

The library uses a set of macros defined in `include/common/Utils.h` to manage the `char *dst` buffer safely and efficiently. These macros update both the pointer and a `totalSize` counter simultaneously.

- `RABUTILS_BUFFER_ADVANCE(buffer, totalSize, expression)`: The foundation macro that increments the buffer pointer and the size counter [include/common/Utils.h:84-91]().
- `RABUTILS_BUFFER_CPY(buffer, totalSize, string)`: Performs a `memcpy` and advances [include/common/Utils.h:113-120]().
- `RABUTILS_BUFFER_SPRINTF(buffer, totalSize, format, ...)`: Handles formatted output, using `snprintf(NULL, 0, ...)` if the buffer is null to calculate size [include/common/Utils.h:101-111]().
- `RABUTILS_BUFFER_WRITE_CHAR(buffer, totalSize, character)`: Writes a single character and advances by 1 [include/common/Utils.h:93-99]().

---

## Data Fallback and Toolchain Tweaks

Certain instructions or conditions require the engine to abandon standard disassembly and emit a `.word` directive instead. This is managed by `RabbitizerInstruction_mustDisasmAsData` [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:96-175]().

### Fallback Scenarios
1. **SN64 Div Fix**: If `RabbitizerConfig_Cfg.toolchainTweaks.sn64DivFix` is enabled, `break` instructions are emitted as `.word` to accommodate specific SN64 toolchain behaviors [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:98-102]().
2. **R5900 GNU Mode**: On the Emotion Engine, `cvt.w.s` and `trunc.w.s` behave identically due to hardware limitations. If `gnuMode` is active, these are emitted as `.word` to prevent GAS (GNU Assembler) from erroring or mis-assembling [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:104-139]().
3. **PSP Errata**: The `lvl.q` and `lvr.q` instructions on the R4000ALLEGREX are always emitted as `.word` because they contain hardware bugs that make them alias with `ldc1`, leading to inconsistent assembler support [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:141-173]().

### Data Disassembly Implementation
When a fallback is triggered, the engine uses `RabbitizerInstruction_disassembleAsData`, which formats the raw instruction word as a hex literal [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:83-94]().

**Toolchain and Fallback Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Entities"
        Tweak["RabbitizerConfig_Cfg.toolchainTweaks"]
        MustData["RabbitizerInstruction_mustDisasmAsData"]
        AsData["RabbitizerInstruction_disassembleAsData"]
    end

    subgraph "Code Entities"
        SN64["sn64DivFix"]
        GNU["gnuMode"]
        WORD[".word"]
    end

    Tweak --> SN64
    Tweak --> GNU
    SN64 --> MustData
    GNU --> MustData
    MustData -- "returns true" --> AsData
    AsData --> WORD
```
*Sources: [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:69-175](), [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:113-129]()*

---

## Operand Injection and Alignment

The engine supports dynamic modification of the output through `immOverride` and `extraLJust`.

### Immediate Overrides
The `immOverride` parameter [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:42]() allows the caller to replace the default numeric immediate (e.g., `0x1234`) with a symbolic name (e.g., `%hi(symbol)`). If provided, the disassembly logic for operands will prioritize this string over the internal bitfield extraction.

### Alignment (extraLJust)
The `extraLJust` parameter [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:13]() is an integer added to the global `opcodeLJust` configuration. This is used by high-level tools to align disassembly columns when multiple instructions are displayed in a list, ensuring that operands start at the same horizontal offset even if instruction mnemonics vary in length.

**Implementation Detail**: Alignment is achieved via `RabbitizerUtils_CharFill`, which writes space characters into the buffer [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:59](), [src/common/Utils.c:19-27]().

---

## Sources
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_Disassemble.c:12-175]()
- [include/common/Utils.h:84-125]()
- [src/common/Utils.c:19-27]()
- [src/instructions/RabbitizerInstruction/RabbitizerInstruction_ProcessUniqueId.c:113-129]()

---

# Page: Operand Types and Register System

# Operand Types and Register System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cplusplus/include/generated/OperandType_enum_class.hpp](cplusplus/include/generated/OperandType_enum_class.hpp)
- [cplusplus/include/instructions/AccessType.hpp](cplusplus/include/instructions/AccessType.hpp)
- [include/generated/OperandType_enum.h](include/generated/OperandType_enum.h)
- [include/generated/OperandType_function_declarations.h](include/generated/OperandType_function_declarations.h)
- [include/generated/Registers_Names_arrays.h](include/generated/Registers_Names_arrays.h)
- [include/generated/instrOpercandCallbacks_array.h](include/generated/instrOpercandCallbacks_array.h)
- [include/instructions/RabbitizerAccessType.h](include/instructions/RabbitizerAccessType.h)
- [include/instructions/RabbitizerOperandType.h](include/instructions/RabbitizerOperandType.h)
- [include/instructions/RabbitizerRegister.h](include/instructions/RabbitizerRegister.h)
- [rabbitizer/OperandType.pyi](rabbitizer/OperandType.pyi)
- [rust/src/operand_type_enum.rs](rust/src/operand_type_enum.rs)
- [src/instructions/RabbitizerInstructionCpu/RabbitizerInstructionCpu_OperandType.c](src/instructions/RabbitizerInstructionCpu/RabbitizerInstructionCpu_OperandType.c)
- [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_OperandType.c](src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_OperandType.c)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_OperandType.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp_OperandType.c)
- [src/instructions/RabbitizerRegister.c](src/instructions/RabbitizerRegister.c)
- [tables/tables/instr_id/r5900/r5900_cop2_special2.inc](tables/tables/instr_id/r5900/r5900_cop2_special2.inc)
- [tables/tables/registers/RabbitizerRegister_R5900VF.inc](tables/tables/registers/RabbitizerRegister_R5900VF.inc)
- [tables/tables/registers/RabbitizerRegister_R5900VI.inc](tables/tables/registers/RabbitizerRegister_R5900VI.inc)

</details>



This section documents the operand and register management systems within `rabbitizer`. The library employs a callback-based architecture for operand disassembly and a configurable register naming system to support various MIPS ABIs (O32, N32, N64) and architecture-specific extensions (RSP, R5900, Allegrex).

## RabbitizerOperandType

`RabbitizerOperandType` is an enumeration that defines every possible operand type across all supported architectures. Each instruction descriptor contains an array of these types to define its syntax [tables/tables/instr_id/r5900/r5900_cop2_special2.inc:31-36]().

### Operand Processing Pipeline

Operand disassembly is handled via the `instrOpercandCallbacks` array, which maps each `RabbitizerOperandType` to a specific C function [include/instructions/RabbitizerOperandType.h:18-20](). These functions extract bitfields from the instruction and format them into the destination buffer.

**Operand Callback System**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RabbitizerInstrDescriptor"] --> B["operands[5] (RabbitizerOperandType)"]
        B --> C["instrOpercandCallbacks[]"]
        C --> D["RabbitizerOperandType_process_..."]
        D --> E["RabbitizerRegister_getName..."]
        D --> F["RABUTILS_BUFFER_SPRINTF"]
    end

    subgraph "Natural Language Space"
        direction LR
        G["Instruction Metadata"] --- A
        H["Operand Type ID"] --- B
        I["Function Pointer Table"] --- C
        J["Disassembly Logic"] --- D
    end
```
**Sources:** [include/instructions/RabbitizerOperandType.h:18-22](), [include/generated/instrOpercandCallbacks_array.h:9-12]()

### Implementation Examples
- **Standard CPU GPRs**: `RabbitizerOperandType_process_cpu_rs` uses `RAB_INSTR_GET_rs` to extract the 5-bit register index and calls `RabbitizerRegister_getNameGpr` for the string representation [src/instructions/RabbitizerInstructionCpu/RabbitizerInstructionCpu_OperandType.c:14-21]().
- **R5900 Specialized Operands**: R5900 operands like `r5900_I` or `r5900_ACC` handle toolchain-specific prefixing (e.g., adding `$` in GNU mode) [src/instructions/RabbitizerInstructionR5900/RabbitizerInstructionR5900_OperandType.c:14-37]().

## Register System

The register system provides a mapping from raw bitfield values to human-readable names. It supports multiple name variants for the same register index based on the active ABI or configuration.

### Register Naming and ABIs

The library handles GPR and FPR naming through `RabbitizerRegister_getName...` functions, which consult the global `RabbitizerConfig_Cfg` to determine the appropriate name [src/instructions/RabbitizerRegister.c:13-28]().

| ABI Type | Config Flag | Supported Register Groups |
| :--- | :--- | :--- |
| **Numeric** | `RABBITIZER_ABI_NUMERIC` | GPR, COP1 (FPR) |
| **O32** | `RABBITIZER_ABI_O32` | GPR, COP1 |
| **N32** | `RABBITIZER_ABI_N32` | GPR, COP1 |
| **N64** | `RABBITIZER_ABI_N64` | GPR, COP1 |

**Sources:** [include/instructions/RabbitizerRegister.h:21-36](), [src/instructions/RabbitizerRegister.c:13-56]()

### Register Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RabbitizerConfig_Cfg"]
        B["RabbitizerRegister_getNameGpr(uint8_t)"]
        C["RabbitizerRegister_GprO32_Names[][]"]
        D["RabbitizerRegister_GprN32_Names[][]"]
        
        B --> A
        B -- "ABI_O32" --> C
        B -- "ABI_N32/N64" --> D
    end

    subgraph "Natural Language Space"
        E["User Configuration"] --- A
        F["Name Resolver"] --- B
        G["O32 Name Table"] --- C
        H["N32/N64 Name Table"] --- D
    end
```
**Sources:** [src/instructions/RabbitizerRegister.c:16-27](), [include/instructions/RabbitizerRegister.h:21-22]()

### Specialized Register Sets
Rabbitizer includes support for architecture-specific register sets beyond standard MIPS:
- **RSP**: GPRs, Vector registers (`$v0`-`$v31`), and Control registers [include/instructions/RabbitizerRegister.h:51-59]().
- **Allegrex (PSP)**: VFPU registers including scalars, vectors (2D, 3D, 4D), and matrices (2x2, 3x3, 4x4) [include/instructions/RabbitizerRegister.h:61-78]().
- **R5900 (PS2)**: VF (Vector Float) and VI (Vector Integer) registers [include/instructions/RabbitizerRegister.h:80-83]().

## RabbitizerAccessType

`RabbitizerAccessType` defines how an operand accesses a register (Read, Write, or both). This is critical for static analysis and register tracking.

| Access Type | Description |
| :--- | :--- |
| `RAB_ACCESS_INVALID` | No access or invalid |
| `RAB_ACCESS_READ` | The register value is read |
| `RAB_ACCESS_WRITE` | The register value is overwritten |
| `RAB_ACCESS_READWRITE` | The register is both read and modified |

**Sources:** [include/instructions/RabbitizerAccessType.h]()

## Operand Aliasing

The system supports operand aliasing through functions like `hasOperandAlias`. This allows the disassembler to handle cases where different instructions use the same bitfield for different logical purposes, or where pseudo-instructions require specific operand formatting that differs from the base instruction [include/instructions/RabbitizerOperandType.h:20]().

**Sources:** [include/instructions/RabbitizerOperandType.h:20](), [src/instructions/RabbitizerInstructionCpu/RabbitizerInstructionCpu_OperandType.c:312-320]()

---

# Page: Configuration System (RabbitizerConfig)

# Configuration System (RabbitizerConfig)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/common/RabbitizerConfig.h](include/common/RabbitizerConfig.h)
- [rabbitizer/Config.pyi](rabbitizer/Config.pyi)
- [rabbitizer/rabbitizer_global_config.c](rabbitizer/rabbitizer_global_config.c)
- [rust/src/config.rs](rust/src/config.rs)
- [src/common/RabbitizerConfig.c](src/common/RabbitizerConfig.c)

</details>



The configuration system in `rabbitizer` is managed through a global singleton structure, `RabbitizerConfig_Cfg`. This system allows users to control register naming conventions, toggle pseudo-instruction generation, apply toolchain-specific workarounds, and adjust the visual formatting of the disassembled output.

## Global Configuration Singleton

The core of the configuration system is the `RabbitizerConfig` struct, which is instantiated as a global variable `RabbitizerConfig_Cfg` [include/common/RabbitizerConfig.h:81-81](). This singleton is accessible across the C library and is mirrored in the Python and Rust bindings to provide consistent behavior across all supported languages.

### Configuration Structure Overview

The `RabbitizerConfig` struct is composed of four specialized sub-structs:

| Sub-struct | Purpose |
| :--- | :--- |
| `RabbitizerConfig_RegisterNames` | Controls ABI selection and named register toggles for various coprocessors. |
| `RabbitizerConfig_PseudoInstr` | Toggles for individual pseudo-instructions (e.g., `move`, `b`, `beqz`). |
| `RabbitizerConfig_ToolchainTweaks` | Workarounds for specific compiler/assembler behaviors (SN64, ProDG, GNU). |
| `RabbitizerConfig_Misc` | General display settings like padding, casing, and comment generation. |

**Sources:** [include/common/RabbitizerConfig.h:74-79](), [src/common/RabbitizerConfig.c:21-55]()

---

## Register Naming Options

The `regNames` category manages how registers are identified in the output string.

### ABI Selection
General Purpose Registers (GPRs) and Floating Point Registers (FPRs) can be named according to different ABIs using the `RabbitizerAbi` enum [include/common/RabbitizerConfig.h:21-22](). Supported ABIs include:
*   `O32`: Standard 32-bit ABI (e.g., `$t0`, `$a0`).
*   `N32`/`N64`: 64-bit ABIs (e.g., `$a4` instead of `$t0`).
*   `NUMERIC`: Purely numeric naming (e.g., `$8`, `$12`).

The function `RabbitizerAbi_fromStr` is used to convert string representations (like "o32" or "64") into the corresponding enum values [src/common/RabbitizerConfig.c:8-19]().

### Named Register Toggles
*   **`namedRegisters`**: A master toggle that enables named registers globally; if `false`, numeric names are used regardless of other settings [include/common/RabbitizerConfig.h:20-20]().
*   **`vr4300Cop0NamedRegisters`**: Enables named registers for the VR4300 (N64) Coprocessor 0 [include/common/RabbitizerConfig.h:24-24]().
*   **`r4000AllegrexVfpuControlNamedRegisters`**: Specifically for the PSP Allegrex VFPU control registers [include/common/RabbitizerConfig.h:26-26]().

**Sources:** [include/common/RabbitizerConfig.h:19-27](), [src/common/RabbitizerConfig.c:22-30]()

---

## Pseudo-Instructions

The `pseudos` category allows the disassembler to emit simplified instructions when the bit-pattern matches a common alias. For example, `addiu $t0, $at, 0` can be disassembled as `move $t0, $at`.

*   **`enablePseudos`**: Global toggle for all pseudo-instructions [include/common/RabbitizerConfig.h:32-32]().
*   **Individual Toggles**: Specific pseudos like `beqz`, `bnez`, `b`, `move`, `not`, `neg`, `negu`, and `bal` can be toggled independently [include/common/RabbitizerConfig.h:33-39]().

**Sources:** [include/common/RabbitizerConfig.h:29-39](), [src/common/RabbitizerConfig.c:31-41]()

---

## Toolchain Tweaks

This section handles non-standard behaviors required to match the output of specific historical compilers and assemblers.

*   **`sn64DivFix`**: Specifically for the SN64 (PsyQ) assembler. It handles a quirk where `div`/`divu` instructions are expanded with a specific `break` instruction for divide-by-zero checks that differs from the standard `break` encoding [include/common/RabbitizerConfig.h:53-53]().
*   **`gnuMode`**: Enables tweaks to make the output compatible with `gas` (GNU Assembler), which sometimes deviates from official MIPS manuals [include/common/RabbitizerConfig.h:58-58]().
*   **`r5900ProdgSnAsInvertedRegs`**: Supports the inverted register order used by the ProDG SN AS (`-snas` flag) for R5900 (PS2) instructions like `vadda` and `vmsuba` [CHANGELOG.md:34-45](), [include/common/RabbitizerConfig.h:63-63]().
*   **`treatJAsUnconditionalBranch`**: If enabled, `j` is treated as an unconditional branch rather than a function call, affecting static analysis [CHANGELOG.md:194-199](), [include/common/RabbitizerConfig.h:42-42]().

**Sources:** [include/common/RabbitizerConfig.h:41-64](), [src/common/RabbitizerConfig.c:42-47]()

---

## Language Space Mapping

The following diagrams illustrate how the configuration system is exposed across the library boundaries.

### C to Python Mapping
The Python binding uses a wrapper `rabbitizer_global_config.c` to expose the C singleton as a Python `config` object.

```mermaid
graph TD
    subgraph "C Space (Core)"
        C_CFG["RabbitizerConfig_Cfg (Singleton)"]
        C_STRUCT["RabbitizerConfig (Struct)"]
    end

    subgraph "Python Space (Binding)"
        PY_MOD["rabbitizer.Config (Module)"]
        PY_OBJ["config (Object Instance)"]
        PY_GETTER["rabbitizer_global_config_get_regNames_namedRegisters"]
    end

    C_CFG -->|Linked via| PY_GETTER
    PY_GETTER -->|Exposed as| PY_OBJ
    PY_MOD --> PY_OBJ
```
**Sources:** [rabbitizer/rabbitizer_global_config.c:13-130](), [rabbitizer/Config.pyi:11-41]()

### C to Rust Mapping
The Rust binding uses an `extern "C"` block to link directly to the C global variable, providing a safe wrapper around the raw pointers.

```mermaid
graph TD
    subgraph "C Space"
        GLOBAL_CFG["extern RabbitizerConfig RabbitizerConfig_Cfg"]
    end

    subgraph "Rust Space"
        RUST_STRUCT["pub struct Config"]
        RUST_EXTERN["extern 'C' { static mut RabbitizerConfig_Cfg: Config }"]
    end

    GLOBAL_CFG --- RUST_EXTERN
    RUST_EXTERN --- RUST_STRUCT
```
**Sources:** [rust/src/config.rs:56-65]()

---

## Implementation and Data Flow

When `RabbitizerInstruction_disassemble` is called, it queries the `RabbitizerConfig_Cfg` singleton to determine the formatting of the output string.

### Disassembly Logic Flow
1.  **Instruction Initialization**: `RabbitizerInstruction_init` sets up the instruction object [docs/usage_c_api.md:73-85]().
2.  **Configuration Query**: During `RabbitizerInstruction_disassemble`, the engine checks `RabbitizerConfig_Cfg.regNames` to decide whether to use `$a0` or `$4`.
3.  **Pseudo Check**: If `pseudos.enablePseudos` is true, the engine checks if the current `UniqueId` can be represented as a pseudo-instruction.
4.  **Buffer Formatting**: `misc.opcodeLJust` is used to calculate the necessary padding between the opcode and operands [include/common/RabbitizerConfig.h:67-67]().

### Default Values
The default configuration is optimized for standard MIPS I-III (N64-era) disassembly:
*   `namedRegisters`: `true`
*   `gprAbiNames`: `O32`
*   `enablePseudos`: `true`
*   `gnuMode`: `true`
*   `opcodeLJust`: `11` (7 + 4)

**Sources:** [src/common/RabbitizerConfig.c:21-55](), [include/common/RabbitizerConfig.h:66-72]()

---

# Page: Static Analysis: Register Tracking

# Static Analysis: Register Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/analysis/RabbitizerLoPairingInfo.h](include/analysis/RabbitizerLoPairingInfo.h)
- [include/analysis/RabbitizerRegistersTracker.h](include/analysis/RabbitizerRegistersTracker.h)
- [include/analysis/RabbitizerTrackedRegisterState.h](include/analysis/RabbitizerTrackedRegisterState.h)
- [rabbitizer/LoPairingInfo.pyi](rabbitizer/LoPairingInfo.pyi)
- [rabbitizer/RegistersTracker.pyi](rabbitizer/RegistersTracker.pyi)
- [src/analysis/RabbitizerLoPairingInfo.c](src/analysis/RabbitizerLoPairingInfo.c)
- [src/analysis/RabbitizerRegistersTracker.c](src/analysis/RabbitizerRegistersTracker.c)
- [src/analysis/RabbitizerTrackedRegisterState.c](src/analysis/RabbitizerTrackedRegisterState.c)

</details>



The static analysis subsystem in `rabbitizer` provides a lightweight data-flow analysis framework designed to track MIPS General Purpose Registers (GPRs) across an instruction stream. This system is primarily used to resolve `%hi`/`%lo` relocation pairings, track `$gp` relative loads, and analyze jump-register (`jr`) targets for control-flow recovery.

### Analysis Architecture Overview

The analysis is centered around the `RabbitizerRegistersTracker` struct, which maintains an array of 32 `RabbitizerTrackedRegisterState` objects. As the user iterates through instructions, they feed them into the tracker to update the internal state of the virtual registers.

#### System Relationship Diagram
This diagram illustrates how the core analysis entities relate to the instruction decoding process.

**Entity Mapping: Analysis to Code Space**
```mermaid
graph TD
    subgraph "Core Analysis Entities"
        RT["RabbitizerRegistersTracker"]
        TRS["RabbitizerTrackedRegisterState"]
        LPI["RabbitizerLoPairingInfo"]
        JRD["RabbitizerJrRegData"]
    end

    subgraph "Instruction Space"
        RI["RabbitizerInstruction"]
        RD["RabbitizerInstrDescriptor"]
    end

    RI -->|"Analyzed by"| RT
    RT -->|"Contains 32x"| TRS
    RT -->|"Produces"| LPI
    RT -->|"Produces"| JRD
    RI -->|"Uses"| RD
    RD -->|"Flags (isFloat, modifiesRt)"| RT
```
**Sources:** [include/analysis/RabbitizerRegistersTracker.h:18-23](), [include/analysis/RabbitizerTrackedRegisterState.h:19-38](), [src/analysis/RabbitizerRegistersTracker.c:120-132]()

---

### RegistersTracker: Data-Flow Analysis

The `RabbitizerRegistersTracker` is the primary interface for performing data-flow analysis. It simulates the effect of instructions on the register file, specifically focusing on operations that affect address calculation and constant loading.

Key responsibilities include:
- **Register Propagation**: Tracking `move` operations between registers via `RabbitizerRegistersTracker_moveRegisters`.
- **Function Call Invalidation**: Automatically clearing caller-saved registers (clobbered registers) after a function call is detected using `RabbitizerRegistersTracker_unsetRegistersAfterFuncCall`.
- **Relocation Pairing**: Managing the state machine for `LUI` (High) and `ADDIU`/`LW`/`SW` (Low) pairings to reconstruct full 32-bit addresses.

For details, see [RegistersTracker: Data-Flow Analysis](#3.1).

**Sources:** [src/analysis/RabbitizerRegistersTracker.c:30-91](), [src/analysis/RabbitizerRegistersTracker.c:150-166](), [include/analysis/RabbitizerRegistersTracker.h:49-63]()

---

### Tracked States and Metadata

The analysis relies on granular state tracking for every register. This is not a full CPU emulator; rather, it is a specialized tracker for metadata required for disassembly and decompilation.

#### Data Structures

| Struct | Purpose |
| :--- | :--- |
| `RabbitizerTrackedRegisterState` | Stores the current "knowledge" of a register: its constant value, whether it holds a `%hi` part, if it's been dereferenced, and its origin offset. |
| `RabbitizerLoPairingInfo` | A transient struct returned when processing `%lo` instructions, containing information needed to link the instruction back to its `%hi` partner. |
| `RabbitizerJrRegData` | Contains resolved address and offset information specifically for `jr` (Jump Register) instructions. |

#### State Transition Diagram
The following diagram shows how a register's state (represented by `RabbitizerTrackedRegisterState`) evolves as instructions are processed.

**State Evolution: Natural Language to Code Entity**
```mermaid
stateDiagram-v2
    [*] --> "RabbitizerTrackedRegisterState_init"
    "RabbitizerTrackedRegisterState_init" --> Empty: "Clear State"
    
    Empty --> LuiSet: "RabbitizerRegistersTracker_processLui"
    LuiSet --> LoPaired: "RabbitizerRegistersTracker_processLo"
    
    Empty --> GpSet: "RabbitizerRegistersTracker_processGpLoad"
    
    LuiSet --> Empty: "RabbitizerRegistersTracker_overwriteRegisters"
    LoPaired --> Dereferenced: "RabbitizerTrackedRegisterState_deref"
    
    state LuiSet {
        direction LR
        "hasLuiValue = true"
    }
    state GpSet {
        direction LR
        "hasGpGot = true"
    }
    state LoPaired {
        direction LR
        "hasLoValue = true"
    }
```
For details, see [TrackedRegisterState, LoPairingInfo, and JrRegData](#3.2).

**Sources:** [src/analysis/RabbitizerTrackedRegisterState.c:11-30](), [include/analysis/RabbitizerLoPairingInfo.h:17-23](), [include/analysis/RabbitizerTrackedRegisterState.h:19-38](), [src/analysis/RabbitizerRegistersTracker.c:93-148]()

---

### Integration with Bindings

The static analysis API is fully exposed to high-level languages, allowing scripts to perform complex MIPS analysis without manual bit manipulation.

- **Python**: Accessible via `rabbitizer.RegistersTracker`. Methods return Pythonic types like `Optional[int]` or helper objects like `LoPairingInfo`.
- **C++**: Provided via the `rabbitizer::RegistersTracker` class.
- **Rust**: Provided via the `RegistersTracker` struct in the crate.

**Sources:** [rabbitizer/RegistersTracker.pyi:13-33](), [rabbitizer/LoPairingInfo.pyi:9-16]()

---

# Page: RegistersTracker: Data-Flow Analysis

# RegistersTracker: Data-Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cplusplus/include/analysis/JrRegData.hpp](cplusplus/include/analysis/JrRegData.hpp)
- [cplusplus/include/analysis/RegistersTracker.hpp](cplusplus/include/analysis/RegistersTracker.hpp)
- [cplusplus/src/analysis/JrRegData.cpp](cplusplus/src/analysis/JrRegData.cpp)
- [include/analysis/RabbitizerJrRegData.h](include/analysis/RabbitizerJrRegData.h)
- [include/analysis/RabbitizerRegistersTracker.h](include/analysis/RabbitizerRegistersTracker.h)
- [include/analysis/RabbitizerTrackedRegisterState.h](include/analysis/RabbitizerTrackedRegisterState.h)
- [rabbitizer/enums/enums_utils.h](rabbitizer/enums/enums_utils.h)
- [rabbitizer/rabbitizer_macro_utilities.h](rabbitizer/rabbitizer_macro_utilities.h)
- [rabbitizer/rabbitizer_type_LoPairingInfo.c](rabbitizer/rabbitizer_type_LoPairingInfo.c)
- [rabbitizer/rabbitizer_type_RegistersTracker.c](rabbitizer/rabbitizer_type_RegistersTracker.c)
- [rabbitizer/rabbitizer_type_TrackedRegisterState.c](rabbitizer/rabbitizer_type_TrackedRegisterState.c)
- [src/analysis/RabbitizerRegistersTracker.c](src/analysis/RabbitizerRegistersTracker.c)
- [src/analysis/RabbitizerTrackedRegisterState.c](src/analysis/RabbitizerTrackedRegisterState.c)

</details>



The `RabbitizerRegistersTracker` is a specialized static analysis component designed to track the state of the 32 General Purpose Registers (GPRs) across a stream of MIPS instructions. Its primary purpose is to resolve address constants (pairing `%hi` and `%lo` expressions), track register aliasing via move operations, and manage register lifecycle state during function calls and branching.

## Data Structure and State

The tracker maintains an array of `RabbitizerTrackedRegisterState` objects, one for each of the 32 MIPS GPRs [include/analysis/RabbitizerRegistersTracker.h:18-23]().

### TrackedRegisterState
Each register's state includes metadata about how its current value was derived:
*   **LUI Tracking**: Stores the value and offset of the last `lui` instruction [include/analysis/RabbitizerTrackedRegisterState.h:22-24]().
*   **GP Tracking**: Tracks values loaded relative to the Global Pointer (`$gp`) [include/analysis/RabbitizerTrackedRegisterState.h:26-27]().
*   **Lo/Dereference Tracking**: Tracks whether a register holds a resolved address and if that address has been dereferenced (e.g., via a load/store) [include/analysis/RabbitizerTrackedRegisterState.h:29-32]().
*   **Branch Tracking**: Records if the register was involved in a branching comparison [include/analysis/RabbitizerTrackedRegisterState.h:34-35]().

### RegistersTracker Entity Relationship
The following diagram maps the logical analysis concepts to the C implementation entities.

**Diagram: Analysis Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Register File State"]
        B["%hi / %lo Pairing"]
        C["Function Call Clobbering"]
        D["Register Aliasing"]
    end

    subgraph "Code Space (C Entities)"
        A1["RabbitizerRegistersTracker"]
        A2["RabbitizerTrackedRegisterState"]
        B1["RabbitizerLoPairingInfo"]
        B2["RabbitizerRegistersTracker_processLui"]
        B3["RabbitizerRegistersTracker_processLo"]
        C1["RabbitizerRegistersTracker_unsetRegistersAfterFuncCall"]
        C2["RabbitizerRegisterDescriptor_isClobberedByFuncCall"]
        D1["RabbitizerRegistersTracker_moveRegisters"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B --- B2
    B --- B3
    C --- C1
    C1 --- C2
    D --- D1
```
Sources: [include/analysis/RabbitizerRegistersTracker.h:21-65](), [src/analysis/RabbitizerRegistersTracker.c:150-166](), [include/analysis/RabbitizerTrackedRegisterState.h:19-38]()

---

## Core Analysis Functions

### Register Aliasing (moveRegisters)
The `RabbitizerRegistersTracker_moveRegisters` function detects instructions that perform register-to-register moves (e.g., `addu rd, rs, $zero` or `or rd, rs, $zero`). If a move is detected, the tracker copies the full `TrackedRegisterState` from the source register to the destination register [src/analysis/RabbitizerRegistersTracker.c:30-91]().

*   It uses `RabbitizerInstrDescriptor_maybeIsMove` to identify candidate instructions [src/analysis/RabbitizerRegistersTracker.c:38]().
*   If a register is moved to itself with an offset (e.g., `addu $v0, $v0, $v1`), it attempts to preserve the `LuiValue` or `GpGot` state if applicable [src/analysis/RabbitizerRegistersTracker.c:58-67]().

### %hi and %lo Pairing
Address resolution is handled by a two-step process:

1.  **LUI Processing**: `RabbitizerRegistersTracker_processLui` records the upper 16 bits of a potential address and the instruction offset [src/analysis/RabbitizerRegistersTracker.c:198-217]().
2.  **LO Processing**: `RabbitizerRegistersTracker_processLo` (and its pre-processor) pairs the current instruction's immediate with a previously tracked `LuiValue` to reconstruct the full 32-bit address [src/analysis/RabbitizerRegistersTracker.c:266-282]().

#### The `luiSetOnBranchLikely` Edge Case
In MIPS, an instruction in the delay slot of a "Branch Likely" instruction is only executed if the branch is taken. The tracker handles this by setting the `luiSetOnBranchLikely` flag if `processLui` is called while the previous instruction was a Branch Likely [src/analysis/RabbitizerRegistersTracker.c:203-207](). This allows decompilers to ignore these values if they are analyzing the "fall-through" path.

### Function Call Clobbering
When a function call (e.g., `jal`) is encountered, the tracker must invalidate registers that are not preserved across calls (caller-saved registers).
*   `RabbitizerRegistersTracker_unsetRegistersAfterFuncCall` iterates through all registers [src/analysis/RabbitizerRegistersTracker.c:157]().
*   It checks `RabbitizerRegisterDescriptor_isClobberedByFuncCall` for each register [src/analysis/RabbitizerRegistersTracker.c:160]().
*   If a register is clobbered, its state is completely cleared [src/analysis/RabbitizerRegistersTracker.c:163]().

Sources: [src/analysis/RabbitizerRegistersTracker.c:30-166](), [src/analysis/RabbitizerRegistersTracker.c:198-282](), [include/analysis/RabbitizerTrackedRegisterState.h:24]()

---

## Data Flow Pipeline

The following diagram illustrates how an instruction updates the tracker state during a typical disassembly pass.

**Diagram: Instruction Processing Data Flow**
```mermaid
flowchart TD
    Start(["Instruction Stream"]) --> Fetch["Fetch RabbitizerInstruction"]
    Fetch --> MoveCheck{"Is Move?"}
    
    MoveCheck -- "Yes" --> Move["RabbitizerRegistersTracker_moveRegisters: \nCopy Source State to Dest"]
    MoveCheck -- "No" --> Overwrite["RabbitizerRegistersTracker_overwriteRegisters: \nClear Modified Regs"]
    
    Move --> LuiCheck{"Is LUI?"}
    Overwrite --> LuiCheck
    
    LuiCheck -- "Yes" --> ProcLui["RabbitizerRegistersTracker_processLui: \nStore Hi Value + Offset"]
    LuiCheck -- "No" --> LoCheck{"Is Lo-type (addi/load)?"}
    
    ProcLui --> CallCheck
    LoCheck -- "Yes" --> ProcLo["RabbitizerRegistersTracker_processLo: \nPair with Hi to get Value"]
    LoCheck -- "No" --> CallCheck{"Prev was Jal?"}
    
    ProcLo --> CallCheck
    CallCheck -- "Yes" --> Unset["RabbitizerRegistersTracker_unsetRegistersAfterFuncCall: \nClear Clobbered Regs"]
    CallCheck -- "No" --> End(["Updated Tracker State"])
    Unset --> End
```
Sources: [src/analysis/RabbitizerRegistersTracker.c:93-101](), [src/analysis/RabbitizerRegistersTracker.c:150-155](), [src/analysis/RabbitizerRegistersTracker.c:198-217](), [src/analysis/RabbitizerRegistersTracker.c:266-282]()

---

## Jump Register (JR) Analysis

The tracker provides specialized logic for resolving `jr` (Jump Register) targets, which is critical for identifying switch statements and indirect jumps.

| Function | Purpose |
| :--- | :--- |
| `getJrInfo` | Returns the offset and resolved address of the register used in a `jr` instruction. (Deprecated) [include/analysis/RabbitizerRegistersTracker.h:43]() |
| `getJrRegData` | Returns a `RabbitizerJrRegData` struct containing the resolved address, offset, and branch comparison history [src/analysis/RabbitizerRegistersTracker.c:198-206](). |

The `RabbitizerJrRegData` structure encapsulates:
*   `hasInfo`: Boolean indicating if the register had a trackable value [include/analysis/RabbitizerJrRegData.h:21]().
*   `address`: The resolved 32-bit jump target [include/analysis/RabbitizerJrRegData.h:24]().
*   `checkedForBranching`: Whether the register was compared against a value (e.g., `slt`) before the jump, often indicating a bounds check for a jump table [include/analysis/RabbitizerJrRegData.h:25]().

Sources: [src/analysis/RabbitizerRegistersTracker.c:185-196](), [include/analysis/RabbitizerJrRegData.h:20-27]()

---

# Page: TrackedRegisterState, LoPairingInfo, and JrRegData

# TrackedRegisterState, LoPairingInfo, and JrRegData

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/analysis/RabbitizerLoPairingInfo.h](include/analysis/RabbitizerLoPairingInfo.h)
- [include/analysis/RabbitizerRegistersTracker.h](include/analysis/RabbitizerRegistersTracker.h)
- [include/analysis/RabbitizerTrackedRegisterState.h](include/analysis/RabbitizerTrackedRegisterState.h)
- [rabbitizer/LoPairingInfo.pyi](rabbitizer/LoPairingInfo.pyi)
- [rabbitizer/RegistersTracker.pyi](rabbitizer/RegistersTracker.pyi)
- [rabbitizer/rabbitizer_type_JrRegData.c](rabbitizer/rabbitizer_type_JrRegData.c)
- [src/analysis/RabbitizerJrRegData.c](src/analysis/RabbitizerJrRegData.c)
- [src/analysis/RabbitizerLoPairingInfo.c](src/analysis/RabbitizerLoPairingInfo.c)
- [src/analysis/RabbitizerRegistersTracker.c](src/analysis/RabbitizerRegistersTracker.c)
- [src/analysis/RabbitizerTrackedRegisterState.c](src/analysis/RabbitizerTrackedRegisterState.c)

</details>



This page documents the auxiliary data structures used by the `RabbitizerRegistersTracker` to maintain state across a stream of MIPS instructions. These structures facilitate the resolution of `%hi`/`%lo` pairs, Global Pointer (`$gp`) relative addressing, and the analysis of indirect jumps (jump-register).

## RabbitizerTrackedRegisterState

The `RabbitizerTrackedRegisterState` struct is the primary unit of storage for the register tracker. The `RabbitizerRegistersTracker` maintains an array of 32 of these structs, one for each General Purpose Register (GPR) [include/analysis/RabbitizerRegistersTracker.h:22-23]().

### Data Representation
Each state object tracks the provenance of a register's value, including whether it originated from an `lui` instruction, a `$gp` load, or a subsequent `%lo` pairing.

| Field | Type | Description |
| :--- | :--- | :--- |
| `registerNum` | `int` | The GPR index (0-31). |
| `hasLuiValue` | `bool` | True if the register currently holds a value from an `lui` instruction. |
| `luiOffset` | `int` | The instruction offset where the `lui` occurred. |
| `hasGpGot` | `bool` | True if the value was loaded via the Global Offset Table (GOT). |
| `hasLoValue` | `bool` | True if a `%lo` (e.g., `addiu` or load/store) has been applied to a `%hi`. |
| `dereferenced` | `bool` | Indicates if the register's value has been used as a memory address in a load/store. |
| `checkedForBranching` | `bool` | Tracks if the register was used in a branch comparison. |
| `value` | `uint32_t` | The current calculated constant value or address held by the register. |

Sources: [include/analysis/RabbitizerTrackedRegisterState.h:19-38](), [src/analysis/RabbitizerTrackedRegisterState.c:11-30]()

### State Lifecycle
The state is initialized via `RabbitizerTrackedRegisterState_init` [src/analysis/RabbitizerTrackedRegisterState.c:11-30]() and can be reset using specific clear functions depending on which part of the data-flow is invalidated (e.g., `clearHi`, `clearLo`, `clearGp`) [src/analysis/RabbitizerTrackedRegisterState.c:54-75]().

### Register State Mapping
The following diagram illustrates how MIPS instruction sequences transform the `RabbitizerTrackedRegisterState`.

**Instruction to State Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Upper Immediate"]
        B["Add Immediate Unsigned (Low)"]
        C["Memory Access (Load/Store)"]
        D["Register Move"]
    end

    subgraph "Code Entity Space"
        A --> E["RabbitizerTrackedRegisterState_setHi"]
        B --> F["RabbitizerTrackedRegisterState_setLo"]
        C --> G["RabbitizerTrackedRegisterState_deref"]
        D --> H["RabbitizerTrackedRegisterState_copyState"]
    end

    E -.-> I["hasLuiValue = true"]
    F -.-> J["hasLoValue = true"]
    G -.-> K["dereferenced = true"]
    H -.-> L["RabbitizerRegistersTracker_moveRegisters"]
```
Sources: [src/analysis/RabbitizerTrackedRegisterState.c:97-138](), [src/analysis/RabbitizerRegistersTracker.c:30-91]()

---

## RabbitizerLoPairingInfo

The `RabbitizerLoPairingInfo` struct is a transient structure returned by `RabbitizerRegistersTracker_preprocessLoAndGetInfo` [include/analysis/RabbitizerRegistersTracker.h:59](). It provides the necessary metadata to resolve a `%lo` relocation to its corresponding `%hi` or `$gp` anchor.

### Struct Definition
```c
typedef struct RabbitizerLoPairingInfo {
    int instrOffset;
    int64_t value;
    bool shouldProcess;
    bool isGpRel;
    bool isGpGot;
} RabbitizerLoPairingInfo;
```
Sources: [include/analysis/RabbitizerLoPairingInfo.h:17-23]()

### Key Fields
*   **`value`**: Stored as `int64_t` to safely accommodate both signed and unsigned 32-bit MIPS immediates during calculation [include/analysis/RabbitizerLoPairingInfo.h:19]().
*   **`shouldProcess`**: A boolean flag indicating if the tracker found a valid high-part (LUI or GP) to pair with this instruction.
*   **`isGpRel` / `isGpGot`**: Flags indicating if the address is relative to the Global Pointer or sourced from the GOT.

Sources: [src/analysis/RabbitizerLoPairingInfo.c:6-14]()

---

## RabbitizerJrRegData

`RabbitizerJrRegData` is used specifically for analyzing `jr` (jump register) instructions, typically to resolve jump table targets or function pointers.

### Data Flow
When the tracker encounters a `jr $reg` instruction, it calls `RabbitizerRegistersTracker_getJrRegData` [include/analysis/RabbitizerRegistersTracker.h:45](). This function populates a `RabbitizerJrRegData` struct using the current state of the source register [src/analysis/RabbitizerJrRegData.c:14-26]().

**Jump Register Analysis Flow**
```mermaid
flowchart TD
    subgraph "Instruction Stream"
        JR["jr $t9"]
    end

    subgraph "RegistersTracker"
        GET["RabbitizerRegistersTracker_getJrRegData"]
    end

    subgraph "State Resolution"
        STATE["RabbitizerTrackedRegisterState"]
        DATA["RabbitizerJrRegData"]
    end

    JR --> GET
    GET --> STATE
    STATE -- "RabbitizerJrRegData_initFromRegisterState" --> DATA
    DATA -- "Contains Target Address" --> Result["Jump Table / Function Resolution"]
```
Sources: [src/analysis/RabbitizerRegistersTracker.c:198-200](), [src/analysis/RabbitizerJrRegData.c:14-26]()

### Struct Fields
| Field | Description |
| :--- | :--- |
| `hasInfo` | True if the register contained a valid dereferenced address at the time of the jump. |
| `address` | The absolute address the register was pointing to. |
| `offset` | The instruction offset where the address was originally loaded/calculated. |
| `checkedForBranching` | Indicates if this jump target was influenced by a prior conditional branch. |

Sources: [src/analysis/RabbitizerJrRegData.c:21-25](), [rabbitizer/rabbitizer_type_JrRegData.c:20-45]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [rabbitizer/__init__.pyi](rabbitizer/__init__.pyi)
- [rabbitizer/rabbitizer_module.c](rabbitizer/rabbitizer_module.c)
- [rabbitizer/rabbitizer_module.h](rabbitizer/rabbitizer_module.h)
- [setup.py](setup.py)

</details>



This page provides a high-level overview of the language bindings available for the `rabbitizer` MIPS instruction decoding library. While the core engine is implemented in C for performance and an allocation-less footprint, these bindings provide idiomatic interfaces for Python, C++, and Rust developers.

## Overview of Bindings Architecture

The `rabbitizer` project maintains three primary wrappers that expose the core C functionality. These bindings ensure that the performance of the C implementation—specifically its allocation-less philosophy [README.md:16-17]()—is preserved while providing language-specific features like automatic memory management (RAII), exception handling, and type safety.

### Binding Strategy

The following diagram illustrates how the different language layers interface with the core C library and its underlying data structures.

**Language Binding Hierarchy**
```mermaid
graph TD
    subgraph "Language Space"
        PY["Python Extension (C API)"]
        CPP["C++ Namespace (rabbitizer::)"]
        RS["Rust Crate (rabbitizer-rs)"]
    end

    subgraph "Core C Entity Space"
        C_API["RabbitizerInstruction [src/instructions/RabbitizerInstruction.c]"]
        C_TRACKER["RabbitizerRegistersTracker [src/analysis/RabbitizerRegistersTracker.c]"]
        C_CONFIG["RabbitizerConfig_Cfg [src/common/RabbitizerConfig.c]"]
    end

    PY --> C_API
    PY --> C_TRACKER
    PY --> C_CONFIG

    CPP --> C_API
    CPP --> C_TRACKER
    CPP --> C_CONFIG

    RS --> C_API
    RS --> C_TRACKER
    RS --> C_CONFIG
```
Sources: [rabbitizer/rabbitizer_module.c:37-63](), [setup.py:14-15](), [README.md:18-23]()

---

## [Python Bindings](#4.1)

The Python bindings are implemented as a C-extension module, providing the highest performance by directly interfacing with Python's C API. They support modern Python versions (3.4 through 3.14) and utilize `abi3` (Limited API) to provide stable binary wheels across different Python versions [CHANGELOG.md:50-53]().

**Key Components:**
* **`rabbitizer.Instruction`**: Wraps the `RabbitizerInstruction` struct.
* **`rabbitizer.RegistersTracker`**: Provides data-flow analysis and register state tracking.
* **`rabbitizer.config`**: A singleton object for global library configuration.
* **Enums**: Comprehensive exports for `InstrId`, `InstrCategory`, and ABI-specific registers (e.g., `RegGprO32`).

For details, see [Python Bindings](#4.1).

**Python Entity Mapping**
```mermaid
graph LR
    subgraph "Python Entity Space"
        P_Instr["class Instruction"]
        P_Tracker["class RegistersTracker"]
        P_Config["object config"]
    end

    subgraph "C Code Entity Space"
        C_Instr["RabbitizerInstruction [rabbitizer/rabbitizer_module.h:33]"]
        C_Tracker["RabbitizerRegistersTracker [rabbitizer/rabbitizer_module.h:36]"]
        C_Cfg["RabbitizerConfig_Cfg [rabbitizer/rabbitizer_module.c:40]"]
    end

    P_Instr --> C_Instr
    P_Tracker --> C_Tracker
    P_Config --> C_Cfg
```
Sources: [rabbitizer/rabbitizer_module.c:37-63](), [rabbitizer/rabbitizer_module.h:33-37](), [rabbitizer/__init__.pyi:12-38]()

---

## [C++ Bindings](#4.2)

The C++ bindings provide a thin, header-only or statically linked wrapper around the C library. They introduce a class hierarchy that simplifies working with different MIPS variants through inheritance and RAII.

**Key Components:**
* **`rabbitizer::InstructionBase`**: The base class for all instruction types.
* **Architecture Classes**: Specific implementations like `InstructionCpu`, `InstructionRsp`, and `InstructionR5900`.
* **`rabbitizer::RegistersTracker`**: C++ wrapper for the analysis engine.
* **`rabbitizer.hpp`**: The main umbrella header for easy inclusion.

For details, see [C++ Bindings](#4.2).

Sources: [README.md:22](), [CHANGELOG.md:43-45]()

---

## [Rust Bindings](#4.3)

The Rust bindings are distributed as a crate on `crates.io`. They leverage Rust's safety features, such as the `Drop` trait for automatic cleanup and `enum` types for exhaustive instruction categorization.

**Key Components:**
* **`Instruction` Struct**: A safe wrapper that manages the lifecycle of the underlying C instruction.
* **Register Accessors**: ABI-aware methods for retrieving register names and values.
* **`build.rs`**: An automated build script that compiles the core C library and links it to the Rust binary during the Cargo build process.
* **MSRV**: Maintains a Minimum Supported Rust Version of 1.66.1 [CHANGELOG.md:153]().

For details, see [Rust Bindings](#4.3).

Sources: [README.md:102-115](), [CHANGELOG.md:43-45](), [CHANGELOG.md:216-222]()

---

## Comparison Table

| Feature | Python | C++ | Rust |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Scripting & Tooling | High-performance Integration | Safety & Modern Tooling |
| **Lifecycle** | Reference Counted | RAII / Manual | `Drop` Trait |
| **Distribution** | PyPI (Wheels) | Source | crates.io |
| **Config Access** | `rabbitizer.config` | `rabbitizer::Config` | `rabbitizer::config` |

Sources: [README.md:61-115](), [CHANGELOG.md:41-45]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rabbitizer/Enum.pyi](rabbitizer/Enum.pyi)
- [rabbitizer/RegCop1N32.pyi](rabbitizer/RegCop1N32.pyi)
- [rabbitizer/RegCop1N64.pyi](rabbitizer/RegCop1N64.pyi)
- [rabbitizer/RegCop1O32.pyi](rabbitizer/RegCop1O32.pyi)
- [rabbitizer/RegGprN32.pyi](rabbitizer/RegGprN32.pyi)
- [rabbitizer/RegGprO32.pyi](rabbitizer/RegGprO32.pyi)
- [rabbitizer/__init__.pyi](rabbitizer/__init__.pyi)
- [rabbitizer/enums/enums_utils.c](rabbitizer/enums/enums_utils.c)
- [rabbitizer/enums/rabbitizer_enum_Abi.c](rabbitizer/enums/rabbitizer_enum_Abi.c)
- [rabbitizer/enums/rabbitizer_enum_InstrCategory.c](rabbitizer/enums/rabbitizer_enum_InstrCategory.c)
- [rabbitizer/enums/rabbitizer_enum_InstrId.c](rabbitizer/enums/rabbitizer_enum_InstrId.c)
- [rabbitizer/enums/rabbitizer_type_Enum.c](rabbitizer/enums/rabbitizer_type_Enum.c)
- [rabbitizer/enums/registers/rabbitizer_enum_Cop1N32.c](rabbitizer/enums/registers/rabbitizer_enum_Cop1N32.c)
- [rabbitizer/enums/registers/rabbitizer_enum_Cop1N64.c](rabbitizer/enums/registers/rabbitizer_enum_Cop1N64.c)
- [rabbitizer/enums/registers/rabbitizer_enum_Cop1O32.c](rabbitizer/enums/registers/rabbitizer_enum_Cop1O32.c)
- [rabbitizer/enums/registers/rabbitizer_enum_GprN32.c](rabbitizer/enums/registers/rabbitizer_enum_GprN32.c)
- [rabbitizer/enums/registers/rabbitizer_enum_GprO32.c](rabbitizer/enums/registers/rabbitizer_enum_GprO32.c)
- [rabbitizer/rabbitizer.pyi](rabbitizer/rabbitizer.pyi)
- [rabbitizer/rabbitizer_module.c](rabbitizer/rabbitizer_module.c)
- [rabbitizer/rabbitizer_module.h](rabbitizer/rabbitizer_module.h)
- [rabbitizer/rabbitizer_type_Instruction.c](rabbitizer/rabbitizer_type_Instruction.c)
- [setup.py](setup.py)

</details>



The `rabbitizer` Python package is a C-extension that provides high-performance MIPS instruction decoding and analysis by wrapping the core C library. It is designed to be allocation-efficient while providing a "Pythonic" interface for static analysis and disassembly tools.

### Module Initialization

The module is initialized via `PyInit_rabbitizer`, which sets up the global configuration, registers all enum types, and initializes the core classes.

#### Data Flow: Module Setup
The initialization process follows a specific sequence to ensure that base types (like `Enum`) are available before the more complex classes that depend on them.

Title: Python Module Initialization Flow
```mermaid
graph TD
    subgraph "PyInit_rabbitizer"
        A["rabbitizer_module_attributes_Ready()"] --> B["PyType_FromSpec(rabbitizer_type_Enum_Spec)"]
        B --> C["Loop: MODULE_ATTRIBUTE_CAT_TYPE"]
        C --> D["PyType_Ready() for Instruction, RegistersTracker, etc."]
        D --> E["rabbitizer_module_attributes_Initialize()"]
        E --> F["Instance Global config singleton"]
        F --> G["Register Enums into Module Namespace"]
    end
```
Sources: [rabbitizer/rabbitizer_module.c:191-200](), [rabbitizer/rabbitizer_module.c:65-100](), [rabbitizer/rabbitizer_module.c:102-141]()

---

### Core Classes

#### Instruction Class
The `Instruction` class is the primary interface for decoding MIPS words. It encapsulates the `RabbitizerInstruction` C struct.

*   **Initialization**: Takes a 32-bit `word`, an optional `vram` address, and an optional `category` (defaulting to `CPU`).
*   **Architecture Support**: Depending on the `category`, it calls specific initialization functions such as `RabbitizerInstructionRsp_init` or `RabbitizerInstructionR5900_init`.
*   **Dynamic Register Access**: Register attributes (`rs`, `rt`, `rd`, `fs`, `ft`, `fd`) are dynamic. They check if the instruction actually uses that register via `RabbitizerInstruction_hasOperandAlias` before returning a value.

| Method/Attribute | Description |
| :--- | :--- |
| `getRaw()` | Returns the current 32-bit word. |
| `disassemble()` | Returns the formatted assembly string. |
| `getProcessedImmediate()` | Extracts the signed/unsigned immediate. |
| `isBranch()` / `isJump()` | Boolean checks for instruction flow types. |
| `vram` | Read/Write access to the instruction's address. |

Sources: [rabbitizer/rabbitizer_type_Instruction.c:20-74](), [rabbitizer/rabbitizer_type_Instruction.c:113-147](), [rabbitizer/rabbitizer.pyi:13-136]()

#### RegistersTracker Class
Wraps `RabbitizerRegistersTracker` to perform data-flow analysis across a stream of instructions. It tracks the state of GPRs, specifically for resolving `%hi`/`lo` pairings and `LUI` constants.

Sources: [rabbitizer/rabbitizer_module.h:36-36](), [rabbitizer/rabbitizer_module.c:61-61]()

---

### The Enum System

Rabbitizer uses a custom `Enum` type defined in `rabbitizer_type_Enum.c`. Unlike standard Python enums, these are optimized for C-extension performance and support efficient rich comparison and hashing.

#### Enum Implementation
Every enum instance (e.g., `InstrId.CPU_ADDU`) is an object containing:
1.  `enumType`: A string representing the category (e.g., "InstrId").
2.  `name`: The string name of the specific value.
3.  `value`: The underlying integer value from the C headers.

Title: Enum Entity Association
```mermaid
graph LR
    subgraph "Python Space"
        P_Enum["rabbitizer.Enum"]
        P_GPR["rabbitizer.RegGprO32.a0"]
    end

    subgraph "C Extension Space"
        C_Meta["RabbitizerEnumMetadata"]
        C_Type["rabbitizer_type_Enum_TypeObject"]
    end

    subgraph "Core C Space"
        C_Val["RABBITIZER_ABI_O32"]
        C_ID["RABBITIZER_INSTR_ID_cpu_addu"]
    end

    P_Enum -- "Wraps" --> C_Type
    P_GPR -- "Mapped by" --> C_Meta
    C_Meta -- "Uses" --> C_Val
    C_Meta -- "Uses" --> C_ID
```
Sources: [rabbitizer/enums/rabbitizer_type_Enum.c:17-41](), [rabbitizer/enums/enums_utils.c:7-26](), [rabbitizer/Enum.pyi:9-27]()

#### Register ABI Handling
Register enums are ABI-aware. When accessing `instr.rs`, the binding checks `RabbitizerConfig_Cfg.regNames.gprAbiNames` to decide whether to return an instance of `RegGprO32` or `RegGprN32`.

Sources: [rabbitizer/rabbitizer_type_Instruction.c:89-111](), [rabbitizer/rabbitizer_type_Instruction.c:124-133]()

---

### Configuration Singleton

The `rabbitizer.config` object is a singleton that mirrors the global `RabbitizerConfig_Cfg` struct in C. Modifying attributes on this Python object immediately affects the behavior of the disassembly engine globally (e.g., toggling `gnuMode` or changing `regNames_gprAbiNames`).

Sources: [rabbitizer/rabbitizer_module.c:40-40](), [rabbitizer/rabbitizer_module.c:118-122]()

---

### Advanced Features

#### Pickle Support
The `Enum` and `Instruction` classes implement `__reduce__` to allow serialization via the `pickle` module. This is crucial for multi-processing workloads in static analysis tools.

*   **Enum Pickle**: Saves `enumType`, `name`, and `value`.
*   **Instruction Pickle**: Saves the `word`, `vram`, and `category`.

Sources: [rabbitizer/enums/rabbitizer_type_Enum.c:167-183](), [rabbitizer/rabbitizer_type_Instruction.c:1164-1180]()

#### TrinaryValue
A special enum type used for configuration overrides:
*   `TrinaryValue.TRUE`: Force enable.
*   `TrinaryValue.FALSE`: Force disable.
*   `TrinaryValue.NONE`: Use global configuration setting.

Sources: [rabbitizer/rabbitizer.pyi:64-87](), [rabbitizer/rabbitizer_module.h:54-54]()

### Build and Distribution
The bindings are built using `setuptools` and `setup.py`. It compiles all C sources in `src/` and `rabbitizer/` into a single shared object. On supported platforms, it targets the `abi3` (Limited API) to provide wheels that work across multiple Python versions.

Sources: [setup.py:14-15](), [setup.py:30-35](), [setup.py:37-50]()

---

# Page: C++ Bindings

# C++ Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [cplusplus/include/analysis/LoPairingInfo.hpp](cplusplus/include/analysis/LoPairingInfo.hpp)
- [cplusplus/include/common/Utils.hpp](cplusplus/include/common/Utils.hpp)
- [cplusplus/include/instructions/InstrId.hpp](cplusplus/include/instructions/InstrId.hpp)
- [cplusplus/include/instructions/InstructionBase.hpp](cplusplus/include/instructions/InstructionBase.hpp)
- [cplusplus/include/instructions/InstructionCpu.hpp](cplusplus/include/instructions/InstructionCpu.hpp)
- [cplusplus/include/instructions/InstructionR3000GTE.hpp](cplusplus/include/instructions/InstructionR3000GTE.hpp)
- [cplusplus/include/instructions/InstructionR5900.hpp](cplusplus/include/instructions/InstructionR5900.hpp)
- [cplusplus/include/instructions/InstructionRsp.hpp](cplusplus/include/instructions/InstructionRsp.hpp)
- [cplusplus/include/instructions/OperandType.hpp](cplusplus/include/instructions/OperandType.hpp)
- [cplusplus/include/instructions/Registers.hpp](cplusplus/include/instructions/Registers.hpp)
- [cplusplus/include/rabbitizer.hpp](cplusplus/include/rabbitizer.hpp)
- [cplusplus/src/analysis/LoPairingInfo.cpp](cplusplus/src/analysis/LoPairingInfo.cpp)
- [cplusplus/src/analysis/RegistersTracker.cpp](cplusplus/src/analysis/RegistersTracker.cpp)
- [cplusplus/src/instructions/InstructionBase.cpp](cplusplus/src/instructions/InstructionBase.cpp)
- [cplusplus/src/instructions/InstructionCpu.cpp](cplusplus/src/instructions/InstructionCpu.cpp)
- [cplusplus/src/instructions/InstructionR3000GTE.cpp](cplusplus/src/instructions/InstructionR3000GTE.cpp)
- [cplusplus/src/instructions/InstructionR5900.cpp](cplusplus/src/instructions/InstructionR5900.cpp)
- [cplusplus/src/instructions/InstructionRsp.cpp](cplusplus/src/instructions/InstructionRsp.cpp)
- [rust/src/instruction.rs](rust/src/instruction.rs)

</details>



The Rabbitizer C++ bindings provide a high-level, object-oriented wrapper around the core C library. These bindings leverage C++ features such as class hierarchies, namespaces, and standard strings to provide a more ergonomic interface for MIPS instruction decoding and analysis while maintaining the performance of the underlying C implementation.

The C++ API is contained within the `rabbitizer` namespace and is accessible via the umbrella header `rabbitizer.hpp` [cplusplus/include/rabbitizer.hpp:1-31]().

## Instruction Hierarchy

The core of the C++ bindings is the `InstructionBase` class, which encapsulates a `RabbitizerInstruction` struct [cplusplus/include/instructions/InstructionBase.hpp:23-25](). Specific architecture support is implemented through a derived class hierarchy.

### Class Structure and Data Flow

The following diagram illustrates how the C++ classes wrap the underlying C structures and the inheritance relationship between different MIPS variants.

**C++ Instruction Wrapper Architecture**
```mermaid
graph TD
    subgraph "C Entity Space"
        C_Struct["RabbitizerInstruction (struct)"]
    end

    subgraph "C++ Entity Space"
        Base["InstructionBase (class)"]
        CPU["InstructionCpu"]
        RSP["InstructionRsp"]
        R3000GTE["InstructionR3000GTE"]
        R4000["InstructionR4000Allegrex"]
        R5900["InstructionR5900"]
    end

    Base -- "contains" --> C_Struct
    CPU -- "inherits" --> Base
    RSP -- "inherits" --> Base
    R3000GTE -- "inherits" --> Base
    R4000 -- "inherits" --> Base
    R5900 -- "inherits" --> Base

    Base -- "wraps" --> C_Funcs["RabbitizerInstruction_* functions"]
    R5900 -- "wraps" --> R5900_Funcs["RabbitizerInstructionR5900_* functions"]
```
Sources: [cplusplus/include/instructions/InstructionBase.hpp:23-25](), [cplusplus/include/instructions/InstructionR5900.hpp:12](), [cplusplus/src/instructions/InstructionCpu.cpp:8-11]()

### InstructionBase
`InstructionBase` provides the common interface for all instructions, including:
* **Field Accessors**: Getters and setters for standard MIPS fields like `opcode`, `rs`, `rt`, `rd`, and `immediate` [cplusplus/include/instructions/InstructionBase.hpp:40-90]().
* **Metadata**: Access to `UniqueId`, `InstrIdType`, and opcode names [cplusplus/include/instructions/InstructionBase.hpp:168-187]().
* **Analysis**: Methods to check instruction properties such as `isNop()`, `isJump()`, `hasDelaySlot()`, and `outputsToGprZero()` [cplusplus/include/instructions/InstructionBase.hpp:202-247]().
* **Disassembly**: The `disassemble` method wraps the C-style buffer management into a `std::string` return [cplusplus/include/instructions/InstructionBase.hpp:270-272]().

### Architecture-Specific Classes
Each subclass handles the specific initialization and unique bitfield extractions for its architecture:
* **InstructionCpu**: Standard MIPS I-IV [cplusplus/src/instructions/InstructionCpu.cpp:8-15]().
* **InstructionRsp**: N64 Reality Signal Processor [cplusplus/include/instructions/InstructionRsp.hpp:12]().
* **InstructionR3000GTE**: PS1 Geometry Transformation Engine, including accessors for `sf`, `mx`, `v`, and `cv` fields [cplusplus/include/instructions/InstructionR3000GTE.hpp:12-24]().
* **InstructionR5900**: PS2 Emotion Engine, providing accessors for VU registers (`vfs`, `vft`, `vfd`) and MMI-specific fields [cplusplus/include/instructions/InstructionR5900.hpp:12-37]().

## Static Analysis Subsystem

The C++ bindings wrap the register tracking logic used for data-flow analysis and constant propagation.

### RegistersTracker
The `RegistersTracker` class manages the state of the 32 General Purpose Registers (GPRs) during a disassembly pass [cplusplus/src/analysis/RegistersTracker.cpp:8-16](). It is used to pair `%hi` and `%lo` relocations and track pointer values.

**Key Methods:**
| Method | Description |
| :--- | :--- |
| `processLui` | Tracks a `LUI` instruction to a register for later pairing [cplusplus/src/analysis/RegistersTracker.cpp:45-50](). |
| `preprocessLoAndGetInfo` | Analyzes a `%lo` instruction (like `ADDIU` or `LW`) to find its matching `%hi` [cplusplus/src/analysis/RegistersTracker.cpp:60-62](). |
| `getJrInfo` | Attempts to resolve the destination address of a `JR` instruction [cplusplus/src/analysis/RegistersTracker.cpp:38-40](). |
| `unsetRegistersAfterFuncCall` | Invalidates volatile registers after a function call (`JAL`) [cplusplus/src/analysis/RegistersTracker.cpp:31-33](). |

### LoPairingInfo
`LoPairingInfo` is a simple wrapper around the `RabbitizerLoPairingInfo` struct. It contains the results of a `%lo` pairing attempt, including the calculated absolute value and whether the result is `$gp`-relative [cplusplus/src/analysis/LoPairingInfo.cpp:8-35]().

Sources: [cplusplus/src/analysis/RegistersTracker.cpp:1-72](), [cplusplus/src/analysis/LoPairingInfo.cpp:1-35]()

## Implementation Details

### Data Flow: C++ to C
The C++ classes act as thin wrappers. Most methods follow a pattern of calling a `RAB_INSTR_GET_*` macro or a `RabbitizerInstruction_*` function using the internal `instr` member.

**Example: Operand Accessor Logic**
```cpp
// From cplusplus/src/instructions/InstructionBase.cpp
Registers::Cpu::GprO32 InstructionBase::GetO32_rs() const {
#ifdef RAB_SANITY_CHECKS
    if (!hasOperandAlias(OperandType::cpu_rs)) {
        throw std::runtime_error("Instruction '" + getOpcodeName() + "' does not have 'rs' operand.");
    }
#endif
    return static_cast<Registers::Cpu::GprO32>(RAB_INSTR_GET_rs(&this->instr));
}
```
Sources: [cplusplus/src/instructions/InstructionBase.cpp:48-57](), [cplusplus/include/instructions/InstructionBase.hpp:25]()

### Memory Management
The C++ bindings use the RAII (Resource Acquisition Is Initialization) pattern. Constructors call the appropriate C `init` function (e.g., `RabbitizerInstruction_init`), and destructors call the corresponding `destroy` function to ensure any allocated metadata in the C struct is freed [cplusplus/src/instructions/InstructionCpu.cpp:8-15](), [cplusplus/src/instructions/InstructionR5900.cpp:12-19]().

### Configuration
Global configuration is handled via the `RabbitizerConfig` class (wrapped from the C singleton). This allows C++ users to toggle settings like `gnuMode`, `regNames`, and architecture-specific tweaks like `r5900ProdgSnAsInvertedRegs` [cplusplus/include/rabbitizer.hpp:10]().

Sources: [cplusplus/include/rabbitizer.hpp:1-30](), [cplusplus/include/instructions/InstructionBase.hpp:152-162]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cplusplus/include/instructions/InstructionBase.hpp](cplusplus/include/instructions/InstructionBase.hpp)
- [cplusplus/src/instructions/InstructionBase.cpp](cplusplus/src/instructions/InstructionBase.cpp)
- [docs/r3000gte/gte_macros.h](docs/r3000gte/gte_macros.h)
- [docs/r3000gte/gte_macros.s](docs/r3000gte/gte_macros.s)
- [docs/r3000gte/gte_macros_volatile.h](docs/r3000gte/gte_macros_volatile.h)
- [rabbitizer/InstrId.pyi](rabbitizer/InstrId.pyi)
- [rust/build.rs](rust/build.rs)
- [rust/src/abi_enum.rs](rust/src/abi_enum.rs)
- [rust/src/instr_category_enum.rs](rust/src/instr_category_enum.rs)
- [rust/src/instr_descriptor.rs](rust/src/instr_descriptor.rs)
- [rust/src/instr_id_enum.rs](rust/src/instr_id_enum.rs)
- [rust/src/instr_suffix_enum.rs](rust/src/instr_suffix_enum.rs)
- [rust/src/instruction.rs](rust/src/instruction.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/opereand_type.rs](rust/src/opereand_type.rs)
- [rust/src/register_descriptor.rs](rust/src/register_descriptor.rs)
- [rust/src/registers_enum.rs](rust/src/registers_enum.rs)
- [rust/src/registers_methods.rs](rust/src/registers_methods.rs)
- [rust/src/utils.rs](rust/src/utils.rs)
- [tables/Makefile](tables/Makefile)
- [tables/tables/instr_id/r3000gte/r3000gte_cop2_gte.inc](tables/tables/instr_id/r3000gte/r3000gte_cop2_gte.inc)
- [tables/templates/rust/registers_enum.tablers.template](tables/templates/rust/registers_enum.tablers.template)
- [tests/c/instruction_checks/r3000gte_disasm.c](tests/c/instruction_checks/r3000gte_disasm.c)

</details>



The Rust bindings for `rabbitizer` provide a high-performance, safe wrapper around the core C library. It exposes MIPS instruction decoding and disassembly capabilities through the `rabbitizer` crate, utilizing Rust's ownership model to manage the lifecycle of instruction objects.

## Instruction Lifecycle and Struct

The primary interface is the `Instruction` struct [rust/src/instruction.rs:12-23](). It is marked with `#[repr(C)]` to match the memory layout of the underlying C `RabbitizerInstruction` struct, allowing direct pointer passing to FFI functions.

### Implementation and Data Flow

The lifecycle of an `Instruction` is managed through `new` and `Drop`.

1.  **Initialization**: The `new` method calls architecture-specific initialization functions (e.g., `RabbitizerInstruction_init`, `RabbitizerInstructionRsp_init`) [rust/src/instruction.rs:38-69]().
2.  **Identification**: The `process_unique_id` method triggers the internal decoding logic to identify the `InstrId` [rust/src/instruction.rs:41-69]().
3.  **Disassembly**: The `disassemble` method calculates the required buffer size and populates a Rust `String` using the C engine [rust/src/instruction.rs:117-124]().
4.  **Cleanup**: The `Drop` trait implementation (not shown but implied by the `_destroy` FFI bindings) ensures that any internal C-allocated resources are freed when the Rust struct goes out of scope [rust/src/instruction.rs:39-67]().

### Instruction System Overview
The following diagram illustrates the relationship between the Rust `Instruction` struct and the underlying C FFI layer.

"Rust to C Instruction Bridge"
```mermaid
graph TD
    subgraph "Rust Space"
        R_Instr["Instruction Struct"]
        R_New["Instruction::new()"]
        R_Dis["Instruction::disassemble()"]
        R_Drop["Drop Trait"]
    end

    subgraph "C FFI Layer"
        C_Init["RabbitizerInstruction_init"]
        C_Proc["RabbitizerInstruction_processUniqueId"]
        C_Disasm["RabbitizerInstruction_disassemble"]
        C_Dest["RabbitizerInstruction_destroy"]
    end

    R_New --> C_Init
    R_New --> C_Proc
    R_Dis --> C_Disasm
    R_Drop --> C_Dest
    R_Instr -- "Raw Pointer" --> C_Proc
```
Sources: [rust/src/instruction.rs:12-124](), [rust/src/lib.rs:46-54]()

## Register Accessors and ABI Support

The crate provides exhaustive accessors for registers based on different MIPS ABIs (O32, N32, N64). These are implemented as methods on the `Instruction` struct that call the underlying bitfield extraction macros from the C library.

*   **GPR Accessors**: Methods like `get_rd_o32()` or `get_rs_n32()` return variants of the `registers` enum [rust/src/lib.rs:65-66]().
*   **Register Descriptors**: Registers themselves have a `.descriptor()` method [rust/src/registers_methods.rs:108-116]() which returns a `RegisterDescriptor` containing metadata such as whether the register is clobbered by function calls [rust/src/lib.rs:96-99]().

### Register Entity Mapping
This diagram maps the Rust register enums to their C naming arrays and descriptors.

"Register Metadata Mapping"
```mermaid
graph LR
    subgraph "Rust Enums"
        GprO32["registers::GprO32"]
        GprN32["registers::GprN32"]
    end

    subgraph "C Static Data"
        Names["RabbitizerRegister_GprO32_Names"]
        Descs["RabbitizerRegister_GprO32_Descriptors"]
    end

    GprO32 -- "name()" --> Names
    GprO32 -- "descriptor()" --> Descs
    GprN32 -- "name()" --> Names
```
Sources: [rust/src/registers_methods.rs:7-139](), [rust/src/lib.rs:96-99]()

## Enum Types and Metadata

The crate exposes several enum types that are automatically generated from the core instruction tables:

| Enum Type | Description |
| :--- | :--- |
| `InstrId` | Unique identifier for every supported instruction (e.g., `cpu_addiu`, `rsp_vadd`) [rust/src/instr_id_enum.rs:9-399](). |
| `InstrCategory` | ISA classification: `CPU`, `RSP`, `R3000GTE`, `R5900`, `R4000ALLEG` [rust/src/lib.rs:22](). |
| `OperandType` | Classification for instruction operands used in disassembly [rust/src/opereand_type.rs:22-46](). |
| `InstrDescriptor` | Metadata about an instruction's behavior (e.g., `is_branch`, `modifies_rd`) [rust/src/instruction.rs:127-166](). |

## Configuration Module

The `config` module allows users to modify the global disassembly behavior of the library [rust/src/lib.rs:6](). This corresponds to the `RabbitizerConfig` singleton in the C library and controls features like:
*   Register naming conventions (numeric vs. named).
*   Pseudo-instruction expansion toggles.
*   Architecture-specific tweaks (e.g., R5900-specific formatting).

## Build Pipeline (build.rs)

The `rabbitizer` Rust crate uses a `build.rs` script to integrate the C compilation into the Cargo workflow.

1.  **Source Discovery**: The script uses `glob` to find all `.c` files in the `src` directory of the C library.
2.  **C Compilation**: It utilizes the `cc` crate to compile the C source files with specific flags (e.g., C11 standard).
3.  **Static Linking**: The resulting object files are archived into `librabbitizer.a` and statically linked into the Rust binary [rust/src/instruction.rs:25]().

Sources: [rust/build.rs:1-10](), [rust/src/instruction.rs:25-30]()

---

# Page: Table Generation System

# Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [cplusplus/include/generated/UniqueId_enum_class.hpp](cplusplus/include/generated/UniqueId_enum_class.hpp)
- [include/generated/InstrDescriptor_Descriptors_array.h](include/generated/InstrDescriptor_Descriptors_array.h)
- [rust/build.rs](rust/build.rs)
- [rust/src/instr_descriptor.rs](rust/src/instr_descriptor.rs)
- [rust/src/opereand_type.rs](rust/src/opereand_type.rs)
- [rust/src/registers_methods.rs](rust/src/registers_methods.rs)
- [rust/src/utils.rs](rust/src/utils.rs)
- [tables/templates/rust/registers_enum.tablers.template](tables/templates/rust/registers_enum.tablers.template)

</details>



The **Table Generation System** is a sophisticated code-generation pipeline designed to maintain consistency across the multiple languages supported by `rabbitizer`. Because the library provides native-feeling APIs for C, C++, Rust, and Python, manual synchronization of instruction metadata (opcodes, operands, register names) would be error-prone. 

Instead, all instruction data is stored in a central set of `.inc` files. The system uses a template-based approach to expand these data tables into source files for each target language.

### System Architecture

The pipeline transforms raw instruction definitions into language-specific artifacts. This ensures that a change to a MIPS instruction's descriptor in the `.inc` files is automatically reflected in the C descriptor arrays, Rust enums, and Python type stubs.

#### Pipeline Flow
The following diagram illustrates how data flows from the static `.inc` tables through the generation scripts into the final codebase.

**Table Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        INC[".inc Data Tables"]
        TEMPL["Language Templates (.template)"]
    end

    subgraph "Code Entity Space (Pipeline)"
        MAKE["tables/Makefile"]
        CGEN["c_table_gen.sh"]
        RSGEN["rs_table_gen.sh"]
        PYGEN["pyi_table_gen.sh"]
        CPP["C Preprocessor"]
    end

    subgraph "Output Artifacts"
        CHEAD["C Headers/Arrays (.h)"]
        CPPHEAD["C++ Enums (.hpp)"]
        RSSRC["Rust Source (.rs)"]
        PYI["Python Stubs (.pyi)"]
    end

    INC --> CPP
    TEMPL --> CPP
    CPP --> MAKE
    MAKE --> CGEN & RSGEN & PYGEN
    CGEN --> CHEAD
    RSGEN --> RSSRC
    PYGEN --> PYI
    CHEAD --> CPPHEAD
```
**Sources:** [.github/workflows/check_tables.yml:15-20](), [tables/templates/rust/registers_enum.tablers.template:1-5]()

### Generated Components

The system generates several critical components used by the core library and its bindings:

1.  **Instruction Descriptors:** The `RabbitizerInstrDescriptor_Descriptors` array in C, which contains flags for every instruction (e.g., `isJump`, `readsRs`, `accessType`).
2.  **Unique IDs:** Enums that identify every supported instruction across all architectures (CPU, RSP, R3000GTE, etc.).
3.  **Register Metadata:** Names and descriptors for various register sets (GPR, COP0, VFPU, etc.) across different ABIs (O32, N32, N64).
4.  **Language Glue:** Rust `enum` definitions with `num_enum` derive macros and Python `.pyi` files for IDE autocompletion.

#### Entity Mapping
This diagram maps the high-level system components to specific code entities and generated files.

**System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "System Logic"
        GenSys["Table Generation System"]
        TemplEng["Template Engine"]
    end

    subgraph "Code Entities"
        Descriptor["RabbitizerInstrDescriptor_Descriptors[]"]
        UIdEnum["enum class UniqueId"]
        RegNames["RabbitizerRegister_GprO32_Names"]
    end

    subgraph "File Entities"
        H_FILE["include/generated/InstrDescriptor_Descriptors_array.h"]
        HPP_FILE["cplusplus/include/generated/UniqueId_enum_class.hpp"]
        RS_FILE["rust/src/registers_methods.rs"]
    end

    GenSys --> Descriptor & UIdEnum & RegNames
    Descriptor --> H_FILE
    UIdEnum --> HPP_FILE
    RegNames --> RS_FILE
```
**Sources:** [include/generated/InstrDescriptor_Descriptors_array.h:9-43](), [cplusplus/include/generated/UniqueId_enum_class.hpp:9-267](), [rust/src/registers_methods.rs:7-40]()

### Sub-Topic Overview

#### [Template Engine and Build Process](#5.1)
The generation process is orchestrated by a dedicated `Makefile` within the `tables/` directory. It utilizes the C Preprocessor (`cpp`) to resolve macros within `.inc` files before passing the expanded data to shell scripts that populate language-specific templates. The CI pipeline strictly enforces that these tables are kept up-to-date.

For details, see [Template Engine and Build Process](#5.1).

**Sources:** [.github/workflows/check_tables.yml:1-30](), [rust/build.rs:10-17]()

#### [Instruction Tables (.inc files)](#5.2)
The `.inc` files are the "Source of Truth" for the entire project. They define the bit patterns, operand requirements, and functional attributes of instructions for every supported MIPS variant, including specialized ones like the PS2's R5900 and the PSP's R4000ALLEGREX.

For details, see [Instruction Tables (.inc files)](#5.2).

**Sources:** [include/generated/InstrDescriptor_Descriptors_array.h:10-63](), [cplusplus/include/generated/UniqueId_enum_class.hpp:268-398]()

---

# Page: Template Engine and Build Process

# Template Engine and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [include/instructions/RabbitizerInstrIdType.h](include/instructions/RabbitizerInstrIdType.h)
- [rust/src/abi_enum.rs](rust/src/abi_enum.rs)
- [rust/src/instr_category_enum.rs](rust/src/instr_category_enum.rs)
- [rust/src/instr_suffix_enum.rs](rust/src/instr_suffix_enum.rs)
- [rust/src/registers_enum.rs](rust/src/registers_enum.rs)
- [src/instructions/RabbitizerInstrIdType.c](src/instructions/RabbitizerInstrIdType.c)
- [tables/Makefile](tables/Makefile)
- [tables/tables/InstrIdType.inc](tables/tables/InstrIdType.inc)
- [tables/templates/c/InstrIdType_enum.table.template](tables/templates/c/InstrIdType_enum.table.template)

</details>



The `rabbitizer` library uses a centralized table-driven generation system to maintain consistency across its C core, C++ wrappers, Rust bindings, and Python type stubs. By using a combination of `.inc` data files, `.template` files, and the C preprocessor, the project ensures that instruction metadata, register names, and category enums are updated simultaneously across all supported languages.

### Build Workflow Overview

The generation process is managed by the `tables/Makefile`. It orchestrates the transformation of raw data in `tables/*.inc` into language-specific source files.

1.  **Dependency Tracking**: The system uses `cpp -M` to generate `.d` dependency files, ensuring that changes to any `.inc` file trigger a regeneration of all dependent templates [tables/Makefile:52-64]().
2.  **Preprocessing**: The C preprocessor (`cpp -P`) expands the `.inc` files within the `.template` files. This allows the use of C macros to format the data into different structures (e.g., enums, arrays, or Rust modules) [tables/Makefile:52-65]().
3.  **Shell Script Post-processing**: Specialized shell scripts (`c_table_gen.sh`, `rs_table_gen.sh`, `pyi_table_gen.sh`) perform final formatting and write the output to the respective language directories [tables/Makefile:1-3]().

#### Build Process Data Flow

The following diagram illustrates how data flows from the static `.inc` tables through the template engine into the final code entities.

**Table Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        INC_FILES["tables/*.inc (Instruction/Register Data)"]
    end

    subgraph "Code Entity Space (Templates)"
        C_TEMP["templates/c/*.table.template"]
        RS_TEMP["templates/rust/*.tablers.template"]
        PY_TEMP["templates/python/*.tablepyi.template"]
    end

    subgraph "Generation Logic"
        MAKE["tables/Makefile"]
        CPP["cpp (C Preprocessor)"]
        C_GEN["tools/c_table_gen.sh"]
        RS_GEN["tools/rs_table_gen.sh"]
        PY_GEN["tools/pyi_table_gen.sh"]
    end

    subgraph "Output Code Entities"
        C_HDR["include/generated/*.h"]
        CPP_HDR["cplusplus/include/generated/*.hpp"]
        RS_SRC["rust/src/*.rs"]
        PYI_STUB["rabbitizer/*.pyi"]
    end

    INC_FILES --> CPP
    C_TEMP --> CPP
    RS_TEMP --> CPP
    PY_TEMP --> CPP

    MAKE --> CPP
    CPP --> C_GEN
    CPP --> RS_GEN
    CPP --> PY_GEN

    C_GEN --> C_HDR
    C_GEN --> CPP_HDR
    RS_GEN --> RS_SRC
    PY_GEN --> PYI_STUB
```
Sources: [tables/Makefile:1-33](), [tables/templates/c/InstrIdType_enum.table.template:1-12]()

---

### Template Expansion Mechanism

Templates utilize C macros to transform a single data source into multiple formats. For example, the `InstrIdType.inc` file is wrapped in different macro definitions depending on whether the target is an enum or a string array.

In `InstrIdType_enum.table.template`, the macro `RABBITIZER_DEF_INSTR_ID_TYPE` is defined to produce enum members before including the `.inc` file [tables/templates/c/InstrIdType_enum.table.template:4-9]().

| Target File | Input Template | Logic |
| :--- | :--- | :--- |
| `include/generated/InstrIdType_enum.h` | `InstrIdType_enum.table.template` | Defines `RabInstrIdType` enum [tables/templates/c/InstrIdType_enum.table.template:7-9]() |
| `rust/src/instr_category_enum.rs` | `InstrCategory.tablers.template` | Generates `pub enum InstrCategory` [rust/src/instr_category_enum.rs:9-16]() |
| `rust/src/registers_enum.rs` | `Registers.tablers.template` | Generates register enums like `GprO32`, `Cop0`, etc. [rust/src/registers_enum.rs:6-120]() |

Sources: [tables/templates/c/InstrIdType_enum.table.template:1-12](), [rust/src/instr_category_enum.rs:1-16](), [rust/src/registers_enum.rs:1-120]()

---

### Build System Integration

The table generation is a prerequisite for the main build systems of each language.

#### C/C++ Build
The C library includes generated headers such as `generated/InstrIdType_enum.h` [include/instructions/RabbitizerInstrIdType.h:14](). The main Makefile handles the compilation of these files into the final library [include/instructions/RabbitizerInstrIdType.h:19-21]().

#### Rust Build
The Rust crate includes the generated files as modules (e.g., `pub mod registers`) [rust/src/registers_enum.rs:6](). These enums use `num_enum` for efficient conversion between primitive integers and enum variants [rust/src/registers_enum.rs:10]().

#### CI/CD Validation
To ensure that generated files are never out of sync with the `.inc` tables, the GitHub Actions workflow `check_tables.yml` performs the following:
1.  Runs `make -C tables distclean` to remove all generated files [ .github/workflows/check_tables.yml:16]().
2.  Runs `make -C tables` to regenerate them [ .github/workflows/check_tables.yml:19]().
3.  Uses `tj-actions/verify-changed-files` to check if the regeneration produced any diffs against the committed code [ .github/workflows/check_tables.yml:21-30]().

**Build Process Entity Relationship**
```mermaid
graph LR
    subgraph "Build Orchestration"
        GH_ACTION[".github/workflows/check_tables.yml"]
        MAKE_ROOT["tables/Makefile"]
    end

    subgraph "C API"
        C_ID_TYPE["RabbitizerInstrIdType.h"]
        C_ENUM_GEN["generated/InstrIdType_enum.h"]
    end

    subgraph "Rust Crate"
        RS_ABI["abi_enum.rs"]
        RS_REG["registers_enum.rs"]
        RS_CAT["instr_category_enum.rs"]
    end

    GH_ACTION -- "validates" --> MAKE_ROOT
    MAKE_ROOT -- "generates" --> C_ENUM_GEN
    MAKE_ROOT -- "generates" --> RS_REG
    MAKE_ROOT -- "generates" --> RS_CAT
    
    C_ID_TYPE -- "includes" --> C_ENUM_GEN
    RS_REG -- "defines" --> GprO32["GprO32 Enum"]
    RS_CAT -- "defines" --> InstrCategory["InstrCategory Enum"]
    RS_ABI -- "defines" --> Abi["Abi Enum"]
```
Sources: [.github/workflows/check_tables.yml:1-31](), [rust/src/registers_enum.rs:6-11](), [rust/src/instr_category_enum.rs:9-16](), [rust/src/abi_enum.rs:9-15](), [include/instructions/RabbitizerInstrIdType.h:14-21]()

---

### Clean and Regeneration Workflow

The system provides specific targets for maintaining the workspace:

*   `make tables`: Generates all missing files and reformats Rust code using `cargo fmt` [tables/Makefile:33-34]().
*   `clean`: Removes generated `.h`, `.hpp`, `.rs`, and `.pyi` files [tables/Makefile:36-40]().
*   `distclean`: Performs a `clean` and also removes the `.d` dependency tracking files [tables/Makefile:42-43]().

This workflow is critical for developers adding new instructions or architecture support, as it propagates the changes from a single `.inc` entry to all language bindings automatically.

Sources: [tables/Makefile:31-48]()

---

# Page: Instruction Tables (.inc files)

# Instruction Tables (.inc files)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cplusplus/include/generated/AccessType_enum_class.hpp](cplusplus/include/generated/AccessType_enum_class.hpp)
- [include/generated/AccessType_enum.h](include/generated/AccessType_enum.h)
- [rabbitizer/AccessType.pyi](rabbitizer/AccessType.pyi)
- [rust/src/access_type_enum.rs](rust/src/access_type_enum.rs)
- [tables/tables/AccessType.inc](tables/tables/AccessType.inc)
- [tables/tables/instr_id/cpu/cpu_cop0.inc](tables/tables/instr_id/cpu/cpu_cop0.inc)
- [tables/tables/instr_id/cpu/cpu_cop0_bc0.inc](tables/tables/instr_id/cpu/cpu_cop0_bc0.inc)
- [tables/tables/instr_id/cpu/cpu_cop0_tlb.inc](tables/tables/instr_id/cpu/cpu_cop0_tlb.inc)
- [tables/tables/instr_id/cpu/cpu_cop1.inc](tables/tables/instr_id/cpu/cpu_cop1.inc)
- [tables/tables/instr_id/cpu/cpu_cop1_bc1.inc](tables/tables/instr_id/cpu/cpu_cop1_bc1.inc)
- [tables/tables/instr_id/cpu/cpu_cop1_fpu_d.inc](tables/tables/instr_id/cpu/cpu_cop1_fpu_d.inc)
- [tables/tables/instr_id/cpu/cpu_cop1_fpu_l.inc](tables/tables/instr_id/cpu/cpu_cop1_fpu_l.inc)
- [tables/tables/instr_id/cpu/cpu_cop1_fpu_s.inc](tables/tables/instr_id/cpu/cpu_cop1_fpu_s.inc)
- [tables/tables/instr_id/cpu/cpu_cop1_fpu_w.inc](tables/tables/instr_id/cpu/cpu_cop1_fpu_w.inc)
- [tables/tables/instr_id/cpu/cpu_cop2.inc](tables/tables/instr_id/cpu/cpu_cop2.inc)
- [tables/tables/instr_id/cpu/cpu_normal.inc](tables/tables/instr_id/cpu/cpu_normal.inc)
- [tables/tables/instr_id/cpu/cpu_regimm.inc](tables/tables/instr_id/cpu/cpu_regimm.inc)
- [tables/tables/instr_id/cpu/cpu_special.inc](tables/tables/instr_id/cpu/cpu_special.inc)
- [tables/tables/instr_id/r5900/r5900_cop0_tlb.inc](tables/tables/instr_id/r5900/r5900_cop0_tlb.inc)
- [tables/tables/instr_id/r5900/r5900_cop2_i.inc](tables/tables/instr_id/r5900/r5900_cop2_i.inc)
- [tables/tables/instr_id/r5900/r5900_cop2_viwr.inc](tables/tables/instr_id/r5900/r5900_cop2_viwr.inc)
- [tables/tables/instr_id/r5900/r5900_mmi.inc](tables/tables/instr_id/r5900/r5900_mmi.inc)
- [tables/tables/instr_id/r5900/r5900_mmi_1.inc](tables/tables/instr_id/r5900/r5900_mmi_1.inc)
- [tables/tables/instr_id/r5900/r5900_normal.inc](tables/tables/instr_id/r5900/r5900_normal.inc)
- [tables/tables/instr_id/rsp/rsp_normal.inc](tables/tables/instr_id/rsp/rsp_normal.inc)
- [tables/tables/instr_id/rsp/rsp_special.inc](tables/tables/instr_id/rsp/rsp_special.inc)
- [tables/tables/operands/RabbitizerOperandType_cpu.inc](tables/tables/operands/RabbitizerOperandType_cpu.inc)
- [tables/tables/operands/RabbitizerOperandType_r5900.inc](tables/tables/operands/RabbitizerOperandType_r5900.inc)
- [tables/tables/operands/RabbitizerOperandType_rsp.inc](tables/tables/operands/RabbitizerOperandType_rsp.inc)

</details>



This page documents the structure and implementation of the `.inc` table files located in the `tables/` directory. These files serve as the "Single Source of Truth" for the entire `rabbitizer` library, defining instruction metadata, operand types, and architecture-specific register sets.

The `.inc` files are designed to be included by the C preprocessor into various templates to generate C/C++ headers, Rust enums, and Python bindings.

## Instruction Definition Tables

Instruction tables are organized by architecture (e.g., `cpu`, `rsp`, `r5900`) and sub-table categories (e.g., `normal`, `special`, `regimm`). Each entry uses macros to define the metadata for a unique instruction ID.

### Macro Variants
*   `RABBITIZER_DEF_INSTR_ID`: The standard macro for defining an instruction. [tables/tables/instr_id/cpu/cpu_normal.inc:24-30]()
*   `RABBITIZER_DEF_INSTR_ID_ALTNAME`: Used when the internal ID name differs from the assembly mnemonic (e.g., `add_s` vs `add.s`). [tables/tables/instr_id/cpu/cpu_cop1_fpu_s.inc:21-29]()

### Structure of an Entry
A typical entry includes the opcode/function value, the mnemonic, and a series of boolean or enum properties that populate the `RabbitizerInstrDescriptor` struct.

| Property | Description | Example |
| :--- | :--- | :--- |
| `operands` | Array of `RabbitizerOperandType` required for disassembly. | `{.operands={RAB_OPERAND_cpu_rs, ...}}` |
| `instrType` | Classification (I, R, J, etc.). | `RABBITIZER_INSTR_TYPE_I` |
| `isBranch` | Flag indicating the instruction is a branch. | `.isBranch=true` |
| `modifiesRt` | Flag indicating the `rt` register is written to. | `.modifiesRt=true` |
| `accessType` | Size of memory access (for loads/stores). | `.accessType=RAB_ACCESSTYPE_WORD` |

### Data Flow: Table to Code Entity
The following diagram illustrates how a raw `.inc` definition is transformed into various code entities across languages.

**Instruction Metadata Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Specs"
        MIPS_DOCS["MIPS ISA Manuals"]
    end

    subgraph "Single Source of Truth (.inc)"
        CPU_INC["cpu_normal.inc"]
        R5900_INC["r5900_normal.inc"]
    end

    subgraph "C/C++ Entity Space"
        ID_ENUM["RabbitizerInstrId (Enum)"]
        DESC_ARRAY["RabbitizerInstrDescriptor (Array)"]
    end

    subgraph "Python Entity Space"
        PY_ID["rabbitizer.InstrId (Enum)"]
    end

    subgraph "Rust Entity Space"
        RS_ID["rabbitizer::InstrId (Enum)"]
    end

    MIPS_DOCS --> CPU_INC
    CPU_INC -- "RABBITIZER_DEF_INSTR_ID" --> ID_ENUM
    CPU_INC -- "Descriptor Struct Fields" --> DESC_ARRAY
    ID_ENUM --> PY_ID
    ID_ENUM --> RS_ID
```
Sources: [tables/tables/instr_id/cpu/cpu_normal.inc:24-48](), [tables/tables/instr_id/r5900/r5900_cop2_viwr.inc:28-35]()

## Operand Type Tables

Operand types define how specific bitfields in an instruction word are interpreted and formatted during disassembly. These are defined in architecture-specific files within `tables/tables/operands/`.

### Implementation
The `RAB_DEF_OPERAND` macro is used to register a new operand type. These types are later used in the `processUniqueId` and disassembly logic to extract bits (like `rs`, `rt`, `rd`, `sa`, or `immediate`).

*   **CPU Operands**: [tables/tables/operands/RabbitizerOperandType_cpu.inc]()
*   **RSP Operands**: [tables/tables/operands/RabbitizerOperandType_rsp.inc]()
*   **R5900 Operands**: Includes specialized vector operands like `vfsxyzw` or `vis_predecr`. [tables/tables/operands/RabbitizerOperandType_r5900.inc:4-15]()

## Access Type Table

The `AccessType.inc` file defines the memory access width and characteristics for load/store instructions. This metadata is critical for static analysis and register tracking.

| Access Type | Description | Code Symbol |
| :--- | :--- | :--- |
| `WORD` | 32-bit access | `RAB_ACCESSTYPE_WORD` |
| `DOUBLEWORD` | 64-bit access | `RAB_ACCESSTYPE_DOUBLEWORD` |
| `WORD_LEFT` | Unaligned load/store (LWL/SWL) | `RAB_ACCESSTYPE_WORD_LEFT` |

Sources: [tables/tables/AccessType.inc](), [rabbitizer/AccessType.pyi:10-23](), [rust/src/access_type_enum.rs:9-23]()

## Architecture-Specific Organization

The instruction tables are highly granular to reflect the opcode sub-tree structure of MIPS.

### CPU (Standard MIPS I-IV)
*   **Normal**: Primary opcodes (0x00-0x3F). [tables/tables/instr_id/cpu/cpu_normal.inc:9-16]()
*   **Special**: Opcodes with primary 0x00 (R-type). [tables/tables/instr_id/cpu/cpu_special.inc:9-16]()
*   **COP1 (FPU)**: Floating point instructions, subdivided by format (`S`, `D`, `W`, `L`). [tables/tables/instr_id/cpu/cpu_cop1_fpu_s.inc:9-16]()

### R5900 (PS2 Emotion Engine)
The R5900 tables include unique Multimedia Extensions (MMI) and specialized COP2 (VU) instructions.
*   **MMI**: [tables/tables/instr_id/r5900/r5900_mmi.inc]()
*   **COP2 VIWR**: Vector Integer Word Register instructions. [tables/tables/instr_id/r5900/r5900_cop2_viwr.inc:5-26]()

### Table Relationship Diagram
The following diagram shows how different `.inc` files are related through the MIPS opcode decoding tree.

**Instruction Table Hierarchy**
```mermaid
graph TD
    ROOT["Instruction Word (32-bit)"]
    
    ROOT --> OP["Primary Opcode (bits 31-26)"]
    
    OP -- "0x00" --> SPECIAL["cpu_special.inc"]
    OP -- "0x01" --> REGIMM["cpu_regimm.inc"]
    OP -- "0x11" --> COP1["cpu_cop1.inc"]
    OP -- "Others" --> NORMAL["cpu_normal.inc"]
    
    COP1 --> COP1_FMT["Format (bits 25-21)"]
    COP1_FMT -- "S (16)" --> FPU_S["cpu_cop1_fpu_s.inc"]
    COP1_FMT -- "D (17)" --> FPU_D["cpu_cop1_fpu_d.inc"]
    
    SPECIAL --> FUNC["Function (bits 5-0)"]
    FUNC -- "0x00 (SLL)" --> SLL_ID["RABBITIZER_INSTR_ID_cpu_sll"]
```
Sources: [tables/tables/instr_id/cpu/cpu_normal.inc:5-21](), [tables/tables/instr_id/cpu/cpu_special.inc:5-18](), [tables/tables/instr_id/cpu/cpu_cop1_fpu_d.inc:5-18]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [pyproject.toml](pyproject.toml)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)

</details>



Rabbitizer employs a multi-tiered build infrastructure to support its core C library and its high-level bindings for Python and Rust. The system is designed to ensure consistent versioning across all languages while providing specialized tooling for each ecosystem.

## Build System Architecture

The build process is orchestrated through three primary entry points: a top-level **Makefile** for the C/C++ core, **setuptools** for the Python extension, and **Cargo** for the Rust crate. All three systems share the same versioning source of truth defined in the C headers.

Instruction tables and architecture-specific logic are generated via a specialized table generation system before the main compilation begins.

### Build Orchestration Flow

```mermaid
graph TD
    subgraph "Source Space"
        INC[".inc Table Files"]
        C_SRC["C/C++ Source"]
        PY_SRC["Python Wrapper"]
        RS_SRC["Rust Wrapper"]
    end

    subgraph "Build Entity Space"
        GEN["Table Generation System"]
        MAKE["Makefile (C/C++)"]
        SETUP["setup.py (Python)"]
        CARGO["Cargo (Rust)"]
    end

    subgraph "Output Space"
        LIB["librabbitizer.a / .so"]
        WHEEL["Python Wheels"]
        CRATE["Rust Crate"]
    end

    INC --> GEN
    GEN --> C_SRC
    C_SRC --> MAKE
    MAKE --> LIB
    
    C_SRC --> SETUP
    PY_SRC --> SETUP
    SETUP --> WHEEL

    C_SRC --> CARGO
    RS_SRC --> CARGO
    CARGO --> CRATE
```

**Sources:**
- `Makefile:101-110` (Main targets and table generation)
- `pyproject.toml:20-22` (Python build system definition)
- `Cargo.toml:16-17` (Rust build script and source inclusion)

---

## C Library Build (Makefile)
The core library is built using a GNU Makefile that supports both `clang` and `gcc`. It manages the compilation of the base instruction decoding logic, architecture-specific extensions (RSP, R5900, etc.), and the C++ wrapper classes.

Key features include:
- **Directory Mirroring:** Object files are stored in a `build/` directory that mirrors the `src/` structure.
- **Sanitization:** Built-in support for AddressSanitizer (`ASAN`) and custom `SANITY_CHECKS`.
- **Dependency Tracking:** Uses `-MMD` flags to generate `.d` files for header dependency management.

For details, see [C Library Build (Makefile)](#6.1).

**Sources:**
- `Makefile:12-32` (Compiler flags and toolchain setup)
- `Makefile:49-62` (ASAN and Sanity Check toggles)
- `Makefile:151-158` (Object file recipes with dependency generation)

---

## Python Package Build and PyPI Distribution
The Python binding is a C extension built using `setuptools`. It targets `Py_LIMITED_API` to provide ABI3 compatibility, allowing a single wheel to work across multiple Python versions.

The distribution pipeline uses `cibuildwheel` to generate binaries for:
- **Operating Systems:** Linux (Intel/ARM), Windows (Intel/ARM), macOS (Intel/ARM), Android, and iOS.
- **Interpreters:** CPython and PyPy.

For details, see [Python Package Build and PyPI Distribution](#6.2).

**Sources:**
- `pyproject.toml:4-11` (Project metadata)
- `pyproject.toml:31-36` (cibuildwheel configuration)
- `.github/workflows/pypi_upload.yml:21-125` (Platform matrix for wheel builds)

---

## Rust Crate Build and crates.io Publication
The Rust binding utilizes a `build.rs` script to compile the underlying C library using the `cc` crate. This ensures that `cargo build` seamlessly handles the multi-language dependency.

The pipeline enforces:
- **MSRV:** Minimum Supported Rust Version (currently 1.66.0).
- **Quality Gates:** Mandatory `clippy` and `fmt` checks in CI.
- **Automated Publishing:** Gated release workflow that dry-runs on PRs and publishes to crates.io on tag pushes.

For details, see [Rust Crate Build and crates.io Publication](#6.3).

**Sources:**
- `Cargo.toml:14-16` (MSRV and build script definition)
- `Cargo.toml:27-30` (Build dependencies for C compilation)
- `.github/workflows/publish_crate.yml:67-89` (Publication workflow logic)

---

## CI/CD Infrastructure

The project uses GitHub Actions to maintain code quality and automate releases. The workflows are divided into verification (formatting/logic) and distribution (PyPI/Crates).

### CI Verification Workflow

```mermaid
graph LR
    subgraph "Verification Pipelines"
        FMT["check_format.yml"]
        TIDY["check_tidy"]
        MAKE_CI["make.yml (C Tests)"]
        RS_CI["publish_crate.yml (Rust Tests)"]
        TAB_CI["check_tables.yml"]
    end

    subgraph "Code Quality Checks"
        CLANG_FMT["clang-format-11"]
        CLANG_TIDY["clang-tidy-11"]
        C_TESTS["tests/*.elf"]
        RS_TESTS["cargo test"]
    end

    FMT --> CLANG_FMT
    TIDY --> CLANG_TIDY
    MAKE_CI --> C_TESTS
    RS_CI --> RS_TESTS
    TAB_CI --> |"Verify"| GEN_OUTPUT["Generated Headers"]
```

### Version Synchronization
Versions are synchronized across all platforms using `include/common/RabbitizerVersion.h` as the source of truth.
- **C/C++:** Uses `RAB_VERSION_MAJOR`, `MINOR`, and `PATCH` macros.
- **Python:** `pyproject.toml` version must match the header.
- **Rust:** `Cargo.toml` version must match the header.

**Sources:**
- `include/common/RabbitizerVersion.h:14-21` (Version macro definitions)
- `.github/workflows/make.yml:1-17` (C API build and test workflow)
- `.github/workflows/check_format.yml:7-31` (Formatting enforcement)
- `.github/workflows/check_tables.yml:7-31` (Table consistency check)

---

# Page: C Library Build (Makefile)

# C Library Build (Makefile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [Makefile](Makefile)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)

</details>



The `rabbitizer` C library is built using a top-level `Makefile` designed for high-performance compilation, strict static analysis, and multi-platform support. It manages the compilation of the core C library, the C++ wrapper library, and the internal test suite.

## Build Overview

The build system utilizes standard GNU Make features combined with compiler-specific flags for `clang` and `gcc`. It employs a directory-mirroring strategy where the `build/` folder replicates the source tree structure to store object files (`.o`) and dependency files (`.d`).

### Primary Build Targets

| Target | Description | Output |
| :--- | :--- | :--- |
| `all` | Default goal: builds static libraries and tests. | `build/librabbitizer.a`, `build/librabbitizerpp.a`, `build/tests/*.elf` |
| `static` | Compiles static archives for C and C++. | `build/librabbitizer.a`, `build/librabbitizerpp.a` |
| `dynamic` | Compiles shared objects for C and C++. | `build/librabbitizer.so`, `build/librabbitizerpp.so` |
| `tables` | Invokes the sub-Makefile in `tables/` to regenerate instruction headers. | See Section 5.1 |
| `clean` | Removes the `build/` directory. | N/A |
| `distclean` | Deep clean: removes `build/`, `dist/`, `target/` (Rust), and triggers `cleantables`. | N/A |

**Sources:** [Makefile:101-122](), [Makefile:132-133]()

---

## Configuration Flags

The Makefile supports several toggleable flags that can be passed via command line (e.g., `make DEBUG=1`) or persisted in a `.make_options` file.

### Compilation Toggles
| Flag | Default | Effect |
| :--- | :--- | :--- |
| `DEBUG` | `0` | If `1`, sets `-O0 -g3` and defines `DEVELOPMENT=1`. Otherwise uses `-Os -g`. |
| `WERROR` | `0` | If `1`, treats all compiler warnings as errors (`-Werror`). |
| `ASAN` | `0` | Enables AddressSanitizer and UndefinedBehaviorSanitizer flags. |
| `EXPERIMENTAL` | `0` | Defines `EXPERIMENTAL` macro to enable WIP features in the source. |
| `SANITY_CHECKS` | `1` | Defines `RAB_SANITY_CHECKS=1` for internal runtime assertions. |

**Sources:** [Makefile:6-10](), [Makefile:37-62]()

---

## Toolchain and Dependency Tracking

The build system defaults to `clang` but provides specific compatibility logic for `gcc`.

### Dependency Logic (`-MMD`)
To ensure incremental builds are reliable, the Makefile uses the `-MMD -MP` flags.
1. **Generation**: During compilation of `.c` or `.cpp` files to `.o`, the compiler generates a `.d` file containing header dependencies [Makefile:151-158]().
2. **Inclusion**: The Makefile uses `-include $(DEP_FILES)` to load these dependencies into the current session [Makefile:160]().
3. **Mirroring**: The `mkdir -p` command ensures the `build/` directory mirrors `src/`, `cplusplus/src/`, and `tests/` so that object files have a valid destination path [Makefile:88-90]().

### Compiler Support
While `clang` is the primary target, the Makefile detects `gcc` to disable specific warnings that are incompatible or overly noisy, such as `-Wno-cast-function-type` and `-Wformat-truncation` [Makefile:33-35]().

**Sources:** [Makefile:12-35](), [Makefile:151-160]()

---

## Build Process Diagram

The following diagram illustrates the flow from source files to final library artifacts, including the C++ wrapper dependency on the core C library.

### Build Artifact Pipeline
```mermaid
graph TD
    subgraph "Source Space"
        C_SRC["src/**/*.c"]
        CXX_SRC["cplusplus/src/**/*.cpp"]
        INC["include/**/*.h"]
        TABLES["tables/*.inc"]
    end

    subgraph "Compilation Stage"
        CC["clang/gcc -c -MMD"]
        CXX["clang++/g++ -c -MMD"]
    end

    subgraph "Object Space (build/)"
        C_OBJ["build/src/**/*.o"]
        CXX_OBJ["build/cplusplus/src/**/*.o"]
        DEP["build/**/*.d"]
    end

    subgraph "Artifact Space"
        STATIC_C["librabbitizer.a"]
        DYNAMIC_C["librabbitizer.so"]
        STATIC_CXX["librabbitizerpp.a"]
        DYNAMIC_CXX["librabbitizerpp.so"]
    end

    TABLES --> CC
    C_SRC --> CC
    INC --> CC
    CC --> C_OBJ
    CC --> DEP

    C_OBJ --> STATIC_C
    C_OBJ --> DYNAMIC_C

    STATIC_C --> CXX
    CXX_SRC --> CXX
    CXX --> CXX_OBJ
    
    C_OBJ --> STATIC_CXX
    CXX_OBJ --> STATIC_CXX
    
    C_OBJ --> DYNAMIC_CXX
    CXX_OBJ --> DYNAMIC_CXX
```
**Sources:** [Makefile:65-86](), [Makefile:94-98](), [Makefile:139-158]()

---

## Static Analysis and Formatting

The Makefile integrates tools for maintaining code quality:

*   **Formatting**: The `make format` target uses `clang-format-11` with the project's `.clang-format` style file to ensure consistent indentation and spacing [Makefile:123-126]().
*   **Linting**: The `make tidy` target runs `clang-tidy-11`, applying checks defined in `.clang-tidy` (including `bugprone-*`, `performance-*`, and `readability-*`) [Makefile:127-129](), [.clang-tidy:1-4]().
*   **Strict Warnings**: The Makefile defines an extensive list of warning flags enforced as errors, including `-Werror=vla`, `-Werror=shadow`, and `-Werror=implicit-function-declaration` [Makefile:23-29]().

### Entity Mapping: Build System to Code
This diagram maps Makefile variables to the specific filesystem entities they manage.

```mermaid
graph LR
    subgraph "Makefile Variables"
        O_FILES["O_FILES"]
        OXX_FILES["OXX_FILES"]
        STATIC_LIB["STATIC_LIB"]
        STATIC_LIB_XX["STATIC_LIB_XX"]
        TESTS_ELFS["TESTS_ELFS"]
    end

    subgraph "Code Entities"
        C_IMPL["src/instructions/RabbitizerInstruction.c"]
        CXX_IMPL["cplusplus/src/InstructionCpu.cpp"]
        C_HEADER["include/rabbitizer.h"]
        TEST_SRC["tests/logic_checks/descriptor_logic_check.c"]
    end

    O_FILES -- "compiled from" --> C_IMPL
    OXX_FILES -- "compiled from" --> CXX_IMPL
    STATIC_LIB -- "archives" --> O_FILES
    STATIC_LIB_XX -- "archives" --> O_FILES
    STATIC_LIB_XX -- "archives" --> OXX_FILES
    TESTS_ELFS -- "links against" --> STATIC_LIB
    TESTS_ELFS -- "compiled from" --> TEST_SRC
```
**Sources:** [Makefile:68](), [Makefile:73](), [Makefile:82](), [Makefile:85](), [Makefile:139-143]()

---

## Utility Macros and Definitions

The C build relies on `include/common/Utils.h` for platform-agnostic attributes and bit manipulation.

*   **Attributes**: The `UNUSED`, `NODISCARD`, and `NON_NULL` macros wrap `__attribute__` for GCC/Clang and standard C23/C++17 attributes where available [include/common/Utils.h:15-39]().
*   **Bit Manipulation**: Core decoding logic uses `SHIFTR` (Shift Right and Mask) and `BITREPACK` to extract and inject values into the 32-bit instruction word [include/common/Utils.h:78-82]().
*   **Buffer Management**: `RABUTILS_BUFFER_ADVANCE` and `RABUTILS_BUFFER_SPRINTF` handle the "allocation-less" disassembly pattern, allowing the library to calculate required buffer sizes before writing [include/common/Utils.h:84-112]().

**Sources:** [include/common/Utils.h:15-112]()

---

# Page: Python Package Build and PyPI Distribution

# Python Package Build and PyPI Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci_check_wheel.ps1](.github/scripts/ci_check_wheel.ps1)
- [.github/scripts/ci_check_wheel.sh](.github/scripts/ci_check_wheel.sh)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [MANIFEST.in](MANIFEST.in)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [pyproject.toml](pyproject.toml)
- [rabbitizer/__init__.pyi](rabbitizer/__init__.pyi)
- [rabbitizer/rabbitizer_module.c](rabbitizer/rabbitizer_module.c)
- [rabbitizer/rabbitizer_module.h](rabbitizer/rabbitizer_module.h)
- [setup.py](setup.py)

</details>



This page documents the build system and distribution pipeline for the `rabbitizer` Python package. The package is implemented as a CPython C-extension that wraps the core C library, utilizing `setuptools` for compilation and `cibuildwheel` for cross-platform binary distribution.

## Package Configuration and Source Discovery

The Python package uses a hybrid configuration involving `pyproject.toml` for modern build-system requirements and `setup.py` for complex C-extension compilation logic.

### Source Discovery Logic
The `setup.py` script dynamically discovers C source files and headers across both the core library and the Python binding directories to ensure all dependencies are included in the compilation unit.

| Variable | Logic | Files Target |
| :--- | :--- | :--- |
| `sourcesList` | `glob("**/*.c")` | `rabbitizer/` and `src/` [setup.py:14-14]() |
| `headersList` | `glob("**/*.h")` | `rabbitizer/` and `src/` [setup.py:15-15]() |
| `include_dirs` | Static List | `include`, `rabbitizer`, `tables` [setup.py:42-42]() |

### Versioning
The package version is defined in `pyproject.toml` [pyproject.toml:7-7]() and `Cargo.toml` [Cargo.toml:7-7](). It must be manually synchronized with the C header versioning macros `RAB_VERSION_MAJOR`, `RAB_VERSION_MINOR`, and `RAB_VERSION_PATCH` in `include/common/RabbitizerVersion.h` [include/common/RabbitizerVersion.h:15-17]().

**Sources:**
- [setup.py:11-15]()
- [setup.py:42-42]()
- [pyproject.toml:4-7]()
- [include/common/RabbitizerVersion.h:14-19]()

---

## C-Extension Compilation and ABI Compatibility

The build system targets **C11** and utilizes Python's Stable ABI (Limited API) where possible to reduce the number of wheels required for distribution.

### Compilation Flags
On Linux systems, the build enforces strict compiler checks, treating several warnings as errors to maintain code quality [setup.py:18-25]().

*   **Standard:** `-std=c11` [setup.py:17-17]()
*   **Optimization:** `-Os` [setup.py:20-20]()
*   **Strict Checks:** `-Werror=vla`, `-Werror=switch`, `-Werror=implicit-fallthrough`, `-Werror=shadow`, `-Werror=incompatible-pointer-types` [setup.py:21-22]()

### Py_LIMITED_API (abi3) Detection
To allow a single wheel to work across multiple Python versions (e.g., 3.7 through 3.14), `rabbitizer` uses `Py_LIMITED_API`. This is conditionally disabled if a "free-threaded" build (PEP 703) is detected via `Py_GIL_DISABLED` [setup.py:9-9]().

```mermaid
graph TD
    Start["setup.py execution"] --> CheckGIL["Check Py_GIL_DISABLED"]
    CheckGIL -- "True (Free-Threaded)" --> StandardBuild["Standard Build (No abi3)"]
    CheckGIL -- "False (Standard)" --> Abi3Build["Enable Py_LIMITED_API 0x03040000"]
    
    Abi3Build --> SetFlag["py_limited_api = True"]
    SetFlag --> SetOpt["options = {'bdist_wheel': {'py_limited_api': 'cp34'}}"]
    
    StandardBuild --> Ext["Extension()"]
    SetOpt --> Ext
    Ext --> Final["setup(ext_modules=[...])"]
```

**Sources:**
- [setup.py:9-9]()
- [setup.py:17-25]()
- [setup.py:27-36]()

---

## CI Build Matrix and Platform Support

The project uses `cibuildwheel` within GitHub Actions to build binaries for a wide array of architectures and operating systems.

### Build Matrix
The `pypi_upload.yml` workflow defines a comprehensive matrix covering Intel and ARM variants for major platforms [pypi_upload.yml:21-125]().

| OS | Architecture | Runner | Python Range |
| :--- | :--- | :--- | :--- |
| **Linux** | x86_64, aarch64 | ubuntu-22.04 / ubuntu-24.04-arm | 3.7 - 3.14 [pypi_upload.yml:22-39]() |
| **Windows** | x86_64, arm64 | windows-latest / windows-11-arm | 3.7 - 3.14 [pypi_upload.yml:40-60]() |
| **macOS** | x86_64, arm64 | macos-15-intel / macos-latest | 3.7 - 3.14 [pypi_upload.yml:61-80]() |
| **Android** | x86_64, arm64_v8a | ubuntu-22.04 | 3.7 - 3.14 [pypi_upload.yml:81-103]() |
| **iOS** | arm64 | macos-latest | 3.7 - 3.14 [pypi_upload.yml:104-113]() |

### PyPy Support
The `pyproject.toml` explicitly enables `pypy` and `pypy-eol` versions for `cibuildwheel` [pyproject.toml:31-35](). The CI workflow verifies these via `pypy3.9`, `pypy3.10`, and `pypy3.11` test steps [pypi_upload.yml:167-169]().

**Sources:**
- [pypi_upload.yml:18-125]()
- [pyproject.toml:31-35]()

---

## Wheel Verification and Upload Workflow

Before distribution, every built wheel undergoes a verification process to ensure it is installable and functional.

### Verification Scripts
The project uses `uv` to manage isolated environments for testing. The script `.github/scripts/ci_check_wheel.sh` performs the following steps:
1.  Creates a virtual environment for a specific Python version [ci_check_wheel.sh:23-23]().
2.  Locates the specific wheel in `wheelhouse/` using a key (e.g., `abi3`, `pypy39`) [ci_check_wheel.sh:31-31]().
3.  Installs the wheel and executes a smoke test: `import rabbitizer; print(rabbitizer.Instruction(0).disassemble())` [ci_check_wheel.sh:33-33]().

### Distribution Pipeline
The workflow is triggered by manual dispatch, pull requests, pushes, or official releases [pypi_upload.yml:6-13]().

```mermaid
graph LR
    subgraph "Build Phase"
        Checkout["actions/checkout"] --> CIBW["pypa/cibuildwheel"]
    end
    
    subgraph "Verification Phase"
        CIBW --> UV["Install uv"]
        UV --> CheckMin["Test Min Python"]
        UV --> CheckMax["Test Max Python"]
        UV --> CheckFree["Test Free-Threaded"]
        UV --> CheckPyPy["Test PyPy"]
    end
    
    subgraph "Release Phase"
        CheckMin & CheckMax & CheckFree & CheckPyPy --> Artifact["Upload Artifact"]
        Artifact --> PyPI["PyPI Upload (on Release)"]
    end
```

**Sources:**
- [.github/scripts/ci_check_wheel.sh:1-34]()
- [pypi_upload.yml:133-189]()
- [pypi_upload.yml:6-13]()

---

## Module Initialization and Metadata

The C-extension metadata is exposed to Python through the `rabbitizer` module initialization.

### Module Metadata Attributes
The `PyInit_rabbitizer` function [rabbitizer_module.c:191]() initializes the module, while a custom `__getattr__` implementation provides access to version and author information defined in the C headers.

*   `__version_info__`: Returns a tuple `(RabVersion_Major, RabVersion_Minor, RabVersion_Patch)` [rabbitizer_module.c:158-160]().
*   `__version__`: Returns the string `RabVersion_Str` [rabbitizer_module.c:161-163]().
*   `__author__`: Returns the string `RabVersion_Author` [rabbitizer_module.c:164-166]().

### Type Registration
The module attributes are categorized and initialized via the `rabbitizer_module_attributes` array [rabbitizer_module.c:37-63](). This includes global configurations, enums, and the core `Instruction` and `RegistersTracker` types.

**Sources:**
- [rabbitizer/rabbitizer_module.c:158-171]()
- [rabbitizer/rabbitizer_module.c:37-63]()
- [rabbitizer/rabbitizer_module.h:24-55]()
- [rabbitizer/__init__.pyi:8-10]()

---

# Page: Rust Crate Build and crates.io Publication

# Rust Crate Build and crates.io Publication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [pyproject.toml](pyproject.toml)
- [rust/build.rs](rust/build.rs)
- [rust/src/instr_descriptor.rs](rust/src/instr_descriptor.rs)
- [rust/src/opereand_type.rs](rust/src/opereand_type.rs)
- [rust/src/registers_methods.rs](rust/src/registers_methods.rs)
- [rust/src/utils.rs](rust/src/utils.rs)
- [tables/templates/rust/registers_enum.tablers.template](tables/templates/rust/registers_enum.tablers.template)

</details>



The `rabbitizer` Rust crate provides idiomatic bindings to the core C MIPS instruction decoding library. The build system is designed to compile the underlying C source code and link it statically into the Rust binary, ensuring a portable and high-performance distribution via [crates.io](https://crates.io/crates/rabbitizer).

## Build Configuration and Dependencies

The crate's metadata and dependencies are managed in `Cargo.toml`. The project enforces a Minimum Supported Rust Version (MSRV) of `1.66.0` [Cargo.toml:14-14]().

### Manifest Dependencies
*   **num_enum**: Used to derive `TryFrom` and `Into` for instruction IDs and register enums, facilitating safe conversion between raw C integers and Rust types [Cargo.toml:25-25]().
*   **cc**: A build-dependency used in `build.rs` to invoke the host's C compiler for the core library [Cargo.toml:28-28]().
*   **glob**: Used during the build phase to discover all `.c` source files within the repository [Cargo.toml:29-29]().

The crate's versioning is strictly synchronized with the C library version defined in `include/common/RabbitizerVersion.h` [Cargo.toml:6-7](), [include/common/RabbitizerVersion.h:15-17]().

### Workspace Structure
The Rust source code is located in the `rust/src` directory, with `rust/src/lib.rs` serving as the library entry point [Cargo.toml:21-22](). The build system includes the core C `src`, `include`, and `tables` directories to ensure all necessary assets are available for the `cc` crate during compilation [Cargo.toml:17-17]().

Sources: [Cargo.toml:1-30](), [include/common/RabbitizerVersion.h:1-38]()

## C Compilation Pipeline (build.rs)

The `rust/build.rs` script automates the compilation of the C library. This ensures that users do not need to manually run `make` before using the Rust crate.

### Compilation Flow
The script performs the following steps:
1.  **Source Discovery**: Uses the `glob` crate to find all `.c` files in the `src` directory.
2.  **Compiler Configuration**: Initializes a `cc::Build` instance.
3.  **Include Paths**: Adds the `include` directory to the compiler's search path.
4.  **Static Linking**: Compiles the discovered C files into a static library (typically `librabbitizer.a`) which is then linked into the final Rust artifact.

### Entity Relationship Diagram
The following diagram illustrates how the Rust build system bridges the gap between the Rust frontend and the C backend.

**Build System Data Flow**
```mermaid
graph TD
    subgraph "Rust Environment"
        "Cargo.toml" -- "Defines" --> "build-dependencies"
        "build.rs" -- "Uses" --> "cc_crate[cc crate]"
        "build.rs" -- "Uses" --> "glob_crate[glob crate]"
    end

    subgraph "C Source Space"
        "C_Headers[include/**/*.h]"
        "C_Sources[src/**/*.c]"
    end

    subgraph "Compilation Process"
        "cc_crate" -- "Compiles" --> "C_Sources"
        "C_Sources" -- "Includes" --> "C_Headers"
        "cc_crate" -- "Produces" --> "Static_Lib[librabbitizer.a]"
    end

    "Static_Lib" -- "Linked into" --> "Rust_Lib[rabbitizer-rs binary]"
```
Sources: [Cargo.toml:16-17](), [Cargo.toml:27-30]()

## Continuous Integration and Quality Control

The repository utilizes GitHub Actions to maintain code quality and ensure that the crate is always in a publishable state. The primary workflow is defined in `.github/workflows/publish_crate.yml`.

### Verification Jobs
*   **check_fmt**: Runs `cargo fmt --check` to ensure adherence to the standard Rust style [publish_crate.yml:7-19]().
*   **check_clippy**: Executes `cargo clippy` with all features enabled and treats warnings as errors (`-D warnings`) to catch common mistakes and non-idiomatic code [publish_crate.yml:21-38]().
*   **run_tests**: Executes the workspace test suite via `cargo test` [publish_crate.yml:40-52]().
*   **msrv**: Uses `cargo-hack` to verify that the crate still compiles on the declared Minimum Supported Rust Version (`1.66.0`) [publish_crate.yml:54-65]().

### Format and Tidy Synchronization
In addition to Rust-specific checks, the repository ensures that generated tables and C code remain formatted. The `check_tables` workflow verifies that no uncommitted changes exist in the `tables/` directory after running the generator [check_tables.yml:7-30](). C code is verified using `clang-format-11` and `clang-tidy-11` [check_format.yml:15-55]().

Sources: [publish_crate.yml:1-65](), [check_tables.yml:1-30](), [check_format.yml:1-56]()

## Publication Workflow

The `publish_crate` job is the final stage of the pipeline, gated by the successful completion of all verification jobs [publish_crate.yml:67-70]().

### Automated Release
The workflow distinguishes between regular pushes and version tags:
1.  **Dry Run**: On any push to a branch (that is not a tag), the system runs `cargo publish --dry-run` to verify the package can be successfully packaged [publish_crate.yml:82-84]().
2.  **Crates.io Upload**: When a new tag starting with `refs/tags/` is pushed, the system executes the actual `cargo publish` using a secure `CARGO_REGISTRY_TOKEN` [publish_crate.yml:86-88]().

**Publication State Machine**
```mermaid
stateDiagram-v2
    [*] --> "Code Push"
    "Code Push" --> "Quality Checks"
    
    state "Quality Checks" as QC {
        "check_fmt" --> "check_clippy"
        "check_clippy" --> "run_tests"
        "run_tests" --> "msrv_check"
    }
    
    QC --> "Decision Branch"
    
    state "Decision Branch" <<choice>>
    "Decision Branch" --> "Dry Run" : "Push (No Tag)"
    "Decision Branch" --> "Publish to Crates.io" : "Push (Version Tag)"
    
    "Dry Run" --> "cargo_publish_dry[cargo publish --dry-run]"
    "Publish to Crates.io" --> "cargo_publish[cargo publish --token]"
    
    cargo_publish_dry --> [*]
    cargo_publish --> [*]
```
Sources: [publish_crate.yml:67-89]()

## Versioning and Synchronization

The project maintains strict version parity across its multiple interfaces. The `RabbitizerVersion.h` header is the "source of truth" for the version number.

| Entity | Configuration File | Version Variable |
| :--- | :--- | :--- |
| **C Library** | `include/common/RabbitizerVersion.h` | `RAB_VERSION_MAJOR/MINOR/PATCH` [include/common/RabbitizerVersion.h:15-17]() |
| **Rust Crate** | `Cargo.toml` | `version` [Cargo.toml:7-7]() |
| **Python Package** | `pyproject.toml` | `version` [pyproject.toml:7-7]() |

The `check_tables` workflow ensures that the Rust register enums (e.g., `GprO32`, `Cop0`) and their corresponding name/descriptor arrays are correctly synchronized with the C implementation by regenerating them from the `.inc` tables [rust/src/registers_methods.rs:7-40](), [check_tables.yml:18-19]().

Sources: [Cargo.toml:4-7](), [pyproject.toml:4-7](), [include/common/RabbitizerVersion.h:14-19](), [rust/src/registers_methods.rs:1-40]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [tests/c/instruction_checks/expected_disasm_utils.h](tests/c/instruction_checks/expected_disasm_utils.h)
- [tests/c/instruction_checks/jalr.c](tests/c/instruction_checks/jalr.c)
- [tests/c/instruction_checks/plain_disassembly.c](tests/c/instruction_checks/plain_disassembly.c)
- [tests/c/instruction_checks/r5900_trunc_cvt.c](tests/c/instruction_checks/r5900_trunc_cvt.c)
- [tests/run_instruction_checks.sh](tests/run_instruction_checks.sh)
- [tests/run_logic_checks.sh](tests/run_logic_checks.sh)

</details>



Rabbitizer employs a multi-layered testing strategy to ensure correctness across its core C library, language bindings, and various MIPS architecture extensions. The test suite ranges from low-level bitfield validation to high-level integration tests using assembly fixtures.

The testing infrastructure is integrated into the GitHub Actions CI/CD pipeline, ensuring that every push and pull request is validated across multiple environments, including C, Python, and Rust workflows [[.github/workflows/make.yml:4-5](), [.github/workflows/publish_crate.yml:3-4](), [.github/workflows/isolated_python_build.yml:3-4]()].

### Test Architecture Overview

The testing suite is divided into four primary categories:

1.  **C Instruction Checks**: Direct validation of the core disassembly engine using predefined word-to-string mappings.
2.  **Logic Checks**: Verification of internal descriptor logic, versioning, and instruction categorization.
3.  **Python & Rust Unit Tests**: Language-specific tests that verify bindings and high-level APIs.
4.  **Assembly Fixtures**: Round-trip verification where assembly files are disassembled and compared against expected outputs.

#### System Testing Flow
"Testing Workflow and Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "C Tests"
        "Logic Validation"
        "Python Bindings Test"
        "Rust Crate Test"
    end

    subgraph "Code Entity Space"
        "C Tests" --> "expected_disasm_utils.h"
        "C Tests" --> "run_instruction_checks.sh"
        
        "Logic Validation" --> "run_logic_checks.sh"
        
        "Python Bindings Test" --> "unit_tests_py.yml"
        "Python Bindings Test" --> "disasm_test.py"
        
        "Rust Crate Test" --> "publish_crate.yml"
        "Rust Crate Test" --> "cargo test"
    end

    subgraph "Execution Layer"
        "run_instruction_checks.sh" --> "plain_disassembly.elf"
        "run_instruction_checks.sh" --> "jalr.elf"
        "run_instruction_checks.sh" --> "r5900_disasm.elf"
        "unit_tests_py.yml" --> "PyInit_rabbitizer"
    end
```
**Sources:** [[tests/run_instruction_checks.sh:8-15](), [.github/workflows/make.yml:65-88](), [.github/workflows/publish_crate.yml:40-53]()]

---

## C Instruction and Logic Tests

The core C library is tested using specialized test binaries compiled from the `tests/c/instruction_checks/` directory. These tests utilize a `TestEntry` structure to define expected disassembly for specific 32-bit words [[tests/c/instruction_checks/expected_disasm_utils.h:64-70]()].

### Key Components
*   **`expected_disasm_utils.h`**: Provides the `TEST_ENTRY` macro and the `check_expected_output` function, which initializes a `RabbitizerInstruction`, disassembles it, and compares the result to a string literal [[tests/c/instruction_checks/expected_disasm_utils.h:72-73](), [tests/c/instruction_checks/expected_disasm_utils.h:153-191]()].
*   **Architecture Specific Tests**: Separate binaries exist for CPU (`plain_disassembly.c`), PS1 GTE (`r3000gte_disasm.c`), PSP Allegrex (`r4000allegrex_disasm.c`), and PS2 R5900 (`r5900_disasm.c`) [[tests/run_instruction_checks.sh:8-15]()].
*   **Combinatorial Tests**: The `jalr.c` test programmatically generates all 1,024 possible `jalr` register combinations to verify both implicit and explicit return address syntaxes [[tests/c/instruction_checks/jalr.c:33-41]()].

For details, see [C Instruction and Logic Tests](#7.1).

**Sources:** [[tests/c/instruction_checks/expected_disasm_utils.h:64-100](), [tests/c/instruction_checks/plain_disassembly.c:14-59](), [tests/c/instruction_checks/jalr.c:20-31]()]

---

## Python and Assembly Tests

The Python bindings are tested via `disasm_test.py` (referenced in CI) to ensure that the C-extension correctly exposes instruction metadata and configuration options to the Python environment [[.github/workflows/isolated_python_build.yml:26-29]()].

### Assembly Verification
Rabbitizer uses assembly fixtures to perform "golden file" testing. These fixtures include:
*   **R3000GTE**: `gte_instrs.s` for PlayStation coprocessor instructions.
*   **R4000ALLEGREX**: Specific fixtures for PSP-specific VFPU and CPU instructions.
*   **R5900**: Tests for Emotion Engine specific behavior, such as `trunc.w.s` vs `cvt.w.s` under different `gnuMode` settings [[tests/c/instruction_checks/r5900_trunc_cvt.c:14-19]()].

For details, see [Python and Assembly Tests](#7.2).

**Sources:** [[tests/c/instruction_checks/r5900_trunc_cvt.c:12-19](), [.github/workflows/isolated_python_build.yml:1-30]()]

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing across different languages and platforms.

| Workflow | Purpose | Key Commands |
| :--- | :--- | :--- |
| `make.yml` | C API & Instruction Checks | `make`, `run_instruction_checks.sh` |
| `publish_crate.yml` | Rust Crate Validation | `cargo test`, `cargo clippy` |
| `check_format.yml` | Code Style Enforcement | `make format`, `make tidy` |
| `check_tables.yml` | Code Generation Integrity | `make -C tables distclean` |

### CI Execution Graph
"CI Pipeline Hierarchy"
```mermaid
graph LR
    subgraph "CI Entry"
        "push/PR"
    end

    subgraph "C Validation"
        "push/PR" --> "build_repo"
        "build_repo" --> "instruction_checks_all"
        "build_repo" --> "logic_checks"
    end

    subgraph "Rust Validation"
        "push/PR" --> "run_tests"
        "run_tests" --> "check_clippy"
        "check_clippy" --> "msrv"
    end

    subgraph "Maintenance"
        "push/PR" --> "check_format"
        "push/PR" --> "check_tables"
    end
```
**Sources:** [[.github/workflows/make.yml:7-88](), [.github/workflows/publish_crate.yml:7-70](), [.github/workflows/check_format.yml:7-56](), [.github/workflows/check_tables.yml:7-30]()]

---

# Page: C Instruction and Logic Tests

# C Instruction and Logic Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/c/build_info_checks/version_number.c](tests/c/build_info_checks/version_number.c)
- [tests/c/instruction_checks/expected_disasm_utils.h](tests/c/instruction_checks/expected_disasm_utils.h)
- [tests/c/instruction_checks/jalr.c](tests/c/instruction_checks/jalr.c)
- [tests/c/instruction_checks/plain_disassembly.c](tests/c/instruction_checks/plain_disassembly.c)
- [tests/c/instruction_checks/r4000allegrex_vfpu_disasm.c](tests/c/instruction_checks/r4000allegrex_vfpu_disasm.c)
- [tests/c/instruction_checks/r5900_prodg_sn_as.c](tests/c/instruction_checks/r5900_prodg_sn_as.c)
- [tests/c/instruction_checks/r5900_trunc_cvt.c](tests/c/instruction_checks/r5900_trunc_cvt.c)
- [tests/c/logic_checks/descriptor_logic_check.c](tests/c/logic_checks/descriptor_logic_check.c)
- [tests/c/r5900test.c](tests/c/r5900test.c)
- [tests/c/registersTrackerTest.c](tests/c/registersTrackerTest.c)
- [tests/c/rsptest.c](tests/c/rsptest.c)
- [tests/c/test.c](tests/c/test.c)
- [tests/run_build_info_checks.sh](tests/run_build_info_checks.sh)
- [tests/run_instruction_checks.sh](tests/run_instruction_checks.sh)
- [tests/run_logic_checks.sh](tests/run_logic_checks.sh)

</details>



The `rabbitizer` library employs a comprehensive C-based testing suite to ensure the correctness of instruction decoding, disassembly formatting, and internal descriptor logic. These tests serve as the primary verification layer for the core C library, ensuring that architectural nuances across MIPS variants (CPU, RSP, GTE, Allegrex, R5900) are handled consistently.

## Overview of Test Infrastructure

The testing suite is categorized into three main areas:
1.  **Instruction Checks**: Disassembly round-trip tests using a table-driven approach.
2.  **Logic Checks**: Verification of the internal `RabbitizerInstrDescriptor` table for consistency.
3.  **Build Info Checks**: Verification of version synchronization across different language bindings.

The execution of these tests is managed by shell scripts located in the `tests/` directory, which execute the compiled ELF binaries [tests/run_instruction_checks.sh:1-16](), [tests/run_logic_checks.sh:1-9]().

### Test Data Flow

The following diagram illustrates how a raw 32-bit word is processed through the test harness to verify disassembly output.

**Disassembly Verification Pipeline**
```mermaid
graph TD
    subgraph "Test Harness (expected_disasm_utils.h)"
        "TestEntry"["TestEntry struct"] -- "word, category, expectedStr" --> "CheckLoop"["check_expected_output()"]
        "CheckLoop" -- "1. Initialize" --> "InstrInit"["RabbitizerInstruction_init"]
        "CheckLoop" -- "2. Decode" --> "InstrProcess"["processUniqueId()"]
        "CheckLoop" -- "3. Disassemble" --> "InstrDisasm"["RabbitizerInstruction_disassemble"]
        "InstrDisasm" -- "Output String" --> "Comparison"["strcmp(buffer, expectedStr)"]
        "Comparison" -- "Success/Failure" --> "Report"["LOG() / assert()"]
    end
    
    subgraph "Rabbitizer Core"
        "InstrInit"
        "InstrProcess"
        "InstrDisasm"
    end
```
**Sources**: [tests/c/instruction_checks/expected_disasm_utils.h:153-191](), [tests/c/instruction_checks/plain_disassembly.c:14-59]()

---

## Instruction Checks

Instruction checks verify that specific 32-bit opcodes result in the exact expected assembly string.

### The `TEST_ENTRY` Macro Pattern
Most disassembly tests utilize a unified utility header `expected_disasm_utils.h`. This header defines the `TestEntry` structure and the `TEST_ENTRY` macro, which simplifies defining test cases [tests/c/instruction_checks/expected_disasm_utils.h:64-73]().

| Field | Description |
| :--- | :--- |
| `category` | The `RabbitizerInstrCategory` (CPU, RSP, etc.) |
| `word` | The 32-bit raw instruction word |
| `immOverride` | Optional string to override immediate/label disassembly |
| `expectedStr` | The exact string expected from the disassembler |
| `gnuMode` | Boolean to toggle GNU-style formatting tweaks |

**Sources**: [tests/c/instruction_checks/expected_disasm_utils.h:64-70]()

### Core Test Binaries

*   **`plain_disassembly`**: Tests standard MIPS I-IV instructions, including complex cases like `%hi`/`%lo` overrides and invalid instruction fallbacks to `.word` [tests/c/instruction_checks/plain_disassembly.c:15-59]().
*   **`jalr`**: A specialized test that exhaustively checks all 1,024 combinations of `rs` and `rd` registers for the `jalr` instruction, verifying both implicit (assuming `$ra`) and explicit return address syntaxes [tests/c/instruction_checks/jalr.c:20-102]().
*   **`r5900_trunc_cvt`**: Specifically targets the R5900 (PS2) `trunc.w.s` and `cvt.w.s` instructions to ensure they correctly handle `gnuMode` toggles [tests/c/instruction_checks/r5900_trunc_cvt.c:14-19]().
*   **`r5900_prodg_sn_as`**: Verifies the `r5900ProdgSnAsInvertedRegs` configuration, which handles a quirk in ProDG/SN Systems assemblers where register operands are inverted for certain instructions [tests/c/instruction_checks/r5900_prodg_sn_as.c:23-30]().
*   **`r4000allegrex_vfpu_disasm`**: An extensive test suite for the PSP's VFPU instructions, verifying matrix/vector register naming (e.g., `S000`, `V110`) [tests/c/instruction_checks/r4000allegrex_vfpu_disasm.c:14-80]().

---

## Logic Checks

The `descriptor_logic_check` binary performs static analysis on the `RabbitizerInstrDescriptor_Descriptors` array. It ensures that the metadata assigned to every `RabbitizerInstrId` is internally consistent [tests/c/logic_checks/descriptor_logic_check.c:24-30]().

### Logic Invariants
The test iterates through all instruction IDs and asserts several invariants:
*   **Branch/Jump Consistency**: If `isBranchLikely` is true, `isBranch` must also be true [tests/c/logic_checks/descriptor_logic_check.c:36](). An instruction cannot be both a `isBranch` and a `isJump` [tests/c/logic_checks/descriptor_logic_check.c:42]().
*   **Register Access**: If a descriptor claims to `modifiesRs`, it cannot also `readsRs` (as modification implies the prior value is overwritten) [tests/c/logic_checks/descriptor_logic_check.c:50]().
*   **Operand Aliasing**: If a register is marked as read or modified, the descriptor must have the corresponding operand alias (e.g., `RAB_OPERAND_cpu_rs`) [tests/c/logic_checks/descriptor_logic_check.c:53-55]().
*   **Memory Operations**: If `doesDereference` is true, either `doesLoad` or `doesStore` must be true [tests/c/logic_checks/descriptor_logic_check.c:80](). Furthermore, `doesDereference` must correspond to a non-invalid `accessType` [tests/c/logic_checks/descriptor_logic_check.c:91]().

**Sources**: [tests/c/logic_checks/descriptor_logic_check.c:31-105]()

---

## Build and Version Checks

The `version_number` test ensures that the version string defined in the core C library (`RabVersion_Str`) matches the versioning metadata in the configuration files of other language bindings [tests/c/build_info_checks/version_number.c:81-85]().

It scans the following files:
*   `pyproject.toml` (Python)
*   `Cargo.toml` (Rust)

The test parses these files for the `version = "` pattern and compares the value against the C library's version [tests/c/build_info_checks/version_number.c:49-78]().

**Sources**: [tests/c/build_info_checks/version_number.c:16-19](), [tests/c/build_info_checks/version_number.c:51-78]()

---

## System Architecture: Code Entity Space

The following diagram maps the test entities to their implementation files and functions.

**C Test Entity Mapping**
```mermaid
graph LR
    subgraph "Test Binaries"
        "PD"["plain_disassembly.elf"]
        "DLC"["descriptor_logic_check.elf"]
        "VN"["version_number.elf"]
    end

    subgraph "Core Components"
        "EDU"["expected_disasm_utils.h"]
        "RID"["RabbitizerInstrDescriptor"]
        "RVS"["RabVersion_Str"]
    end

    "PD" --> "EDU"
    "DLC" --> "RID"
    "VN" --> "RVS"

    subgraph "Logic Assertions"
        "DLC" -- "Verifies" --> "isBranchLikely => isBranch"
        "DLC" -- "Verifies" --> "doesLoad => doesDereference"
    end
```
**Sources**: [tests/c/instruction_checks/expected_disasm_utils.h:1-98](), [tests/c/logic_checks/descriptor_logic_check.c:36-85](), [tests/c/build_info_checks/version_number.c:73-85]()

---

# Page: Python and Assembly Tests

# Python and Assembly Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_tests_py.yml](.github/workflows/unit_tests_py.yml)
- [docs/r3000gte/gte_macros.h](docs/r3000gte/gte_macros.h)
- [docs/r3000gte/gte_macros.s](docs/r3000gte/gte_macros.s)
- [docs/r3000gte/gte_macros_volatile.h](docs/r3000gte/gte_macros_volatile.h)
- [rust/src/lib.rs](rust/src/lib.rs)
- [tables/tables/instr_id/r3000gte/r3000gte_cop2_gte.inc](tables/tables/instr_id/r3000gte/r3000gte_cop2_gte.inc)
- [tests/asm/r3000gte/gte_instrs.s](tests/asm/r3000gte/gte_instrs.s)
- [tests/asm/r5900/Makefile](tests/asm/r5900/Makefile)
- [tests/asm/r5900/vcallms.s](tests/asm/r5900/vcallms.s)
- [tests/c/instruction_checks/r3000gte_disasm.c](tests/c/instruction_checks/r3000gte_disasm.c)
- [tests/python/disasm_test.py](tests/python/disasm_test.py)

</details>



This section covers the Python-based unit testing framework and the assembly fixture files used for round-trip verification of the `rabbitizer` library. These tests ensure that the Python bindings correctly wrap the core C engine and that various architecture-specific instruction extensions (GTE, Allegrex, R5900) are disassembled accurately according to their respective toolchain requirements.

## Python Unit Tests (disasm_test.py)

The primary entry point for Python-side testing is `tests/python/disasm_test.py`. This script performs direct verification of instruction disassembly by comparing `rabbitizer` output against known-good strings.

### Implementation and Data Flow

The test suite uses a `TestEntry` class to encapsulate a single test case, including the raw binary word, optional immediate overrides, the expected disassembly string, and the instruction category [tests/python/disasm_test.py:15-28]().

The tests are organized into lists based on instruction categories:
*   **Standard CPU**: `TEST_ENTRIES_PLAIN` covers standard MIPS I-IV instructions, including pseudo-instructions like `neg` and `negu`, and immediate overrides for `%hi`/`%lo` symbols [tests/python/disasm_test.py:30-75]().
*   **R3000GTE**: `TEST_ENTRIES_R3000GTE` validates PlayStation 1 Geometry Transformation Engine instructions, including complex multi-operand instructions like `mvmva` [tests/python/disasm_test.py:78-114]().

### Python Test Execution Flow

The following diagram illustrates how the Python test script interacts with the `rabbitizer` C-extension to validate disassembly.

**Python Disassembly Validation Logic**
```mermaid
graph TD
    subgraph "Test Runner (disasm_test.py)"
        A["TestEntry List"] --> B{"Loop Entries"}
        B --> C["Instantiate rabbitizer.Instruction"]
        C --> D["Call .disassemble()"]
        D --> E{"Compare result with expectedStr"}
        E -- "Match" --> B
        E -- "Mismatch" --> F["Raise AssertionError"]
    end

    subgraph "rabbitizer C-Extension"
        C -.-> G["PyInit_rabbitizer"]
        D -.-> H["RabbitizerInstruction_disassemble"]
    end
```
Sources: [tests/python/disasm_test.py:12-28](), [tests/python/disasm_test.py:30-45]()

## CI/CD Integration (unit_tests_py.yml)

The Python unit tests are executed automatically via GitHub Actions across a wide matrix of Operating Systems and Python versions.

### Workflow Configuration
The `unit_tests_py.yml` workflow defines two primary jobs:
1.  **unit_tests_modern**: Tests Python 3.8 through 3.14 on Linux, macOS (Intel/ARM), and Windows [unit_tests_py.yml:8-45](). It utilizes `uv` for high-performance environment setup and wheel building [unit_tests_py.yml:59-78]().
2.  **unit_tests_old**: Specifically targets legacy Python versions (3.5, 3.6, 3.7) to ensure backward compatibility [unit_tests_py.yml:89-113]().

### Build and Test Pipeline
For each matrix entry, the workflow:
*   Builds a wheel from the current source [unit_tests_py.yml:76-78]().
*   Installs the wheel into a virtual environment [unit_tests_py.yml:80-83]().
*   Executes `tests/python/disasm_test.py` [unit_tests_py.yml:85-88]().

Sources: [.github/workflows/unit_tests_py.yml:1-194]()

## Assembly Fixtures

The codebase includes various assembly (`.s`) files used as ground-truth for architecture-specific behavior. These are often paired with C-based instruction checks to ensure the disassembler matches the output of standard assemblers like `mips-linux-gnu-as`.

### R3000GTE (PS1 GTE)
The GTE testing infrastructure is extensive due to the complexity of its coprocessor instructions.
*   **gte_instrs.s**: Contains raw GTE instructions and convenience macros for testing [tests/asm/r3000gte/gte_instrs.s:1-62]().
*   **gte_macros.h / .s**: Provides C-preprocessor and GAS macros that translate GTE mnemonic names into raw `.word` directives or `cop2` operations [docs/r3000gte/gte_macros.s:7-108](), [docs/r3000gte/gte_macros.h:7-230]().
*   **r3000gte_disasm.c**: A C test runner that iterates through `test_entries` to verify GTE disassembly [tests/c/instruction_checks/r3000gte_disasm.c:14-82]().

### R5900 (PS2 Emotion Engine)
Specialized tests for the R5900 focus on its unique instruction encoding and toolchain quirks.
*   **vcallms.s**: Tests the `vcallms` instruction across various immediate ranges [tests/asm/r5900/vcallms.s:8-18]().
*   **Makefile**: Configures the assembler with `-march=r5900 -mabi=eabi` to ensure compatibility with PS2-specific extensions [tests/asm/r5900/Makefile:4-5]().

### Assembly Test Mapping

This diagram maps the relationship between the assembly source files, the instruction definitions in the `.inc` tables, and the final verification in the test suite.

**Instruction Verification Pipeline**
```mermaid
graph LR
    subgraph "Source Space"
        S1["gte_instrs.s"]
        S2["vcallms.s"]
    end

    subgraph "Definition Space (.inc)"
        T1["r3000gte_cop2_gte.inc"]
    end

    subgraph "Code Entity Space"
        C1["RABBITIZER_DEF_INSTR_ID"]
        C2["TestEntry struct"]
        C3["Instruction::new"]
    end

    S1 --> T1
    T1 --> C1
    C1 --> C2
    C2 --> C3
```
Sources: [tables/tables/instr_id/r3000gte/r3000gte_cop2_gte.inc:6-114](), [tests/c/instruction_checks/r3000gte_disasm.c:12-14](), [rust/src/lib.rs:36-41]()

## Rust Unit Tests

While primarily a C library with Python bindings, the Rust crate also includes unit tests in `rust/src/lib.rs` to verify the safety and correctness of the Rust wrappers.

*   **Instruction Creation**: Validates `Instruction::new` with specific words and categories [rust/src/lib.rs:44-54]().
*   **Register Checks**: Verifies register classification, such as whether a `jalr` instruction modifies the `ra` register [rust/src/lib.rs:57-68]().
*   **GTE Validation**: Includes a port of the GTE test entries to ensure the Rust binding produces identical strings to the C and Python versions [rust/src/lib.rs:102-231]().

Sources: [rust/src/lib.rs:33-231]()

---

# Page: Glossary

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