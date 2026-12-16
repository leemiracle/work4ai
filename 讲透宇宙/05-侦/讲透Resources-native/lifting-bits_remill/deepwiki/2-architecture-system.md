<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 2 Architecture System · fetched 2026-11-16 -->

# Architecture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [include/remill/Arch/Arch.h](include/remill/Arch/Arch.h)
- [include/remill/BC/Util.h](include/remill/BC/Util.h)
- [lib/Arch/AArch64/Arch.cpp](lib/Arch/AArch64/Arch.cpp)
- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/SPARC32/Arch.cpp](lib/Arch/SPARC32/Arch.cpp)
- [lib/Arch/SPARC64/Arch.cpp](lib/Arch/SPARC64/Arch.cpp)
- [lib/Arch/X86/Arch.cpp](lib/Arch/X86/Arch.cpp)
- [lib/BC/InstructionLifter.cpp](lib/BC/InstructionLifter.cpp)
- [lib/BC/InstructionLifter.h](lib/BC/InstructionLifter.h)
- [lib/BC/TraceLifter.cpp](lib/BC/TraceLifter.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)

</details>



The Architecture System in Remill provides the foundation for handling different CPU architectures within the binary translation framework. This system defines abstractions for working with various instruction set architectures (ISAs) like x86, AMD64, AArch64, and SPARC, enabling the translation of machine code to LLVM IR in an architecture-independent way.

For information about instruction lifting mechanisms, see [Instruction Lifting System](#3).

## Architecture Abstraction Overview

The Architecture System uses a hierarchy of classes to represent different CPU architectures with a common interface, while allowing architecture-specific customizations.

```mermaid
classDiagram
    class Arch {
        +OSName os_name
        +ArchName arch_name
        +unsigned address_size
        +llvm::LLVMContext* context
        +Build(context, os, arch_name) ArchPtr
        +Get(context, os, arch_name) ArchPtr
        +DecodeInstruction(address, bytes, inst, context)
        +PopulateRegisterTable()
        +RegisterByName(name) Register*
        +IsX86(), IsAMD64(), IsAArch64() bool
    }

    class ArchBase {
        +RegisterTable registers
        +state_type
        +AddRegister(name, type, offset, parent)
        +RegisterAtStateOffset(offset) Register*
        +ForEachRegister(callback)
        +InitFromSemanticsModule(module)
    }

    class DefaultContextAndLifter {
        +ArchDecodeInstruction(address, bytes, inst)
        +DefaultLifter(intrinsics)
        +CreateInitialContext()
        +FillInFlowFromCategoryAndDefaultContext(inst)
    }

    class X86Arch {
        +X86-specific state
        +X86-specific decoding
    }

    class AArch64Arch {
        +AArch64-specific state
        +AArch64-specific decoding
    }

    class SPARC32Arch {
        +SPARC32-specific state
        +SPARC32-specific decoding
    }

    Arch <|-- ArchBase
    ArchBase <|-- DefaultContextAndLifter
    DefaultContextAndLifter <|-- X86Arch
    DefaultContextAndLifter <|-- AArch64Arch
    DefaultContextAndLifter <|-- SPARC32Arch
```

Sources: [lib/Arch/Arch.cpp:74-85](), [include/remill/Arch/Arch.h:170-170](), [lib/Arch/X86/Arch.cpp](), [lib/Arch/AArch64/Arch.cpp:110-143](), [lib/Arch/SPARC32/Arch.cpp:128-144]()

## Architecture Identification and Selection

Remill uses enumeration values to identify supported architectures, with a factory pattern to instantiate the appropriate architecture implementation.

```mermaid
flowchart TD
    A["Arch::Build/Get"] --> B{"GetArchByName"}
    B -->|"kArchX86/AMD64"| C["GetX86"]
    B -->|"kArchAArch64"| D["GetAArch64"]
    B -->|"kArchAArch32"| E["GetAArch32"]
    B -->|"kArchSparc32"| F["GetSPARC32"]
    B -->|"kArchSparc64"| G["GetSPARC64"]
    B -->|"kArchPPC"| H["GetSleighPPC"]
    B -->|"*_SLEIGH"| I["GetSleigh* variants"]
    
    C --> X["X86Arch instance"]
    D --> Y["AArch64Arch instance"]
    E --> Z["AArch32Arch instance"]
    F --> S32["SPARC32Arch instance"]
    G --> S64["SPARC64Arch instance"]
    H --> P["PPCArch instance"]
    I --> SL["Sleigh-based Arch instances"]
    
    X --> R["Return ArchPtr"]
    Y --> R
    Z --> R
    S32 --> R
    S64 --> R
    P --> R
    SL --> R
```

Sources: [lib/Arch/Arch.cpp:160-254](), [lib/Arch/Name.cpp:37-87](), [include/remill/Arch/Name.h:100-124]()

## Register Management

The Architecture System provides a register abstraction layer to handle different register sets across architectures. Each register is defined with its name, size, offset in the state structure, and relationship to other registers.

```mermaid
classDiagram
    class Register {
        +std::string name
        +uint64_t offset
        +uint64_t size
        +llvm::Type* type
        +llvm::Constant* constant_name
        +Register* parent
        +vector<Register*> children
        +AddressOf(state_ptr, ir) llvm::Value*
        +EnclosingRegister() Register*
        +EnclosedRegisters() vector<Register*>
    }

    class ArchBase {
        +vector<std::unique_ptr<Register>> registers
        +map<std::string, Register*> reg_by_name
        +vector<Register*> reg_by_offset
        +AddRegister(name, type, offset, parent)
        +RegisterByName(name) Register*
        +PopulateRegisterTable()
    }

    ArchBase --> Register : creates and owns
```

The register system handles:
- Register hierarchies (e.g., RAX contains EAX, which contains AX, etc.)
- Register addressing in the state structure
- Register name lookups
- Architecture-specific register characteristics

Sources: [lib/Arch/Arch.cpp:465-682](), [include/remill/Arch/Arch.h:108-168]()

## CPU State Representation

Each architecture defines a state structure that represents the CPU state, including general-purpose registers, floating-point registers, and special-purpose registers.

| Architecture | State Structure | Register Types | Notable Features |
|--------------|----------------|----------------|------------------|
| X86/AMD64    | `X86State`     | General purpose (EAX/RAX, etc.), FPU, XMM/YMM/ZMM | Segment registers, x87 FPU stack |
| AArch64      | `AArch64State` | General purpose (X0-X31), SIMD (V0-V31) | NZCV flags, FP control registers |
| SPARC        | `SPARC32State`/`SPARC64State` | Integer (g/o/l/i registers), FP | Register windows |
| AArch32      | `AArch32State` | General purpose (R0-R15), SIMD | Mode-specific registers |

Example from AArch64:

```mermaid
classDiagram
    class AArch64State {
        +SIMD simd
        +GPR gpr
        +NZCV nzcv
        +FPCR fpcr
        +FPSR fpsr
        +SR sr
    }
    
    class GPR {
        +Reg x0-x30
        +Reg sp
        +Reg pc
    }
    
    class SIMD {
        +vec128_t v[32]
    }
    
    class NZCV {
        +n: bit 31
        +z: bit 30
        +c: bit 29
        +v: bit 28
    }
    
    AArch64State --> GPR
    AArch64State --> SIMD
    AArch64State --> NZCV
```

Sources: [include/remill/Arch/AArch64/Runtime/State.h:307-335](), [lib/Arch/SPARC64/Arch.cpp:110-347](), [lib/Arch/X86/Arch.cpp]()

## The Instruction Decoding Process

Architecture implementations provide methods to decode machine code bytes into a generic `Instruction` structure. The decoding process varies by architecture but follows a common pattern:

```mermaid
flowchart TD
    A["DecodeInstruction(address, bytes, inst, context)"] --> B["Architecture-specific decoder"]
    B -->|"X86"| C["XED-based decoding"]
    B -->|"AArch64"| D["AArch64 custom decoder"]
    B -->|"SPARC"| E["SPARC custom decoder"]
    B -->|"*_SLEIGH"| F["SLEIGH-based decoding"]
    
    C --> G["Populate Instruction fields"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Determine instruction category"]
    H --> I["Set up instruction flow information"]
    I --> J["Create operands"]
    J --> K["Return decoded instruction"]
```

Each architecture implements specialized decoding logic:
- X86/AMD64 uses XED (the X86 Encoder Decoder)
- AArch64 and SPARC use custom decoders
- Sleigh-based architectures use the SLEIGH decompiler from Ghidra

Sources: [lib/Arch/X86/Arch.cpp:356-378](), [lib/Arch/AArch64/Arch.cpp:118-186](), [lib/Arch/SPARC32/Arch.cpp:146-186](), [lib/Arch/Sleigh/AArch64Arch.cpp:54-73]()

## Architecture Factory System

The `Arch` class provides static factory methods for creating architecture instances:

```mermaid
sequenceDiagram
    participant Client
    participant Arch
    participant ArchImpl
    
    Client->>Arch: Get(context, os, arch_name)
    Arch->>Arch: Build(context, os, arch_name)
    Arch->>Arch: GetArchByName(context, os, arch_name)
    
    alt arch_name is X86/AMD64
        Arch->>Arch: GetX86(context, os, arch_name)
        Arch->>ArchImpl: new X86Arch(context, os, arch_name)
    else arch_name is AArch64
        Arch->>Arch: GetAArch64(context, os, arch_name)
        Arch->>ArchImpl: new AArch64Arch(context, os, arch_name)
    else arch_name is SPARC
        Arch->>Arch: GetSPARC32/64(context, os, arch_name)
        Arch->>ArchImpl: new SPARC32/64Arch(context, os, arch_name)
    end
    
    Arch->>ArchImpl: PopulateRegisterTable()
    Arch-->>Client: return ArchPtr
```

This factory system ensures:
1. Architecture-appropriate implementations
2. Proper initialization of register tables
3. Consistent interfaces across architectures

Sources: [lib/Arch/Arch.cpp:255-278](), [lib/Arch/Name.cpp:20-35]()

## Architecture-Specific Features

Different architectures expose features specific to their design:

| Architecture | Specific Features | Methods |
|--------------|-------------------|---------|
| X86/AMD64    | x87 FPU, AVX/AVX512 | `IsX86()`, `IsAMD64()` |
| AArch64      | NEON, ARM features | `IsAArch64()` |
| SPARC        | Register windows, delay slots | `IsSPARC32()`, `IsSPARC64()`, `MayHaveDelaySlot()` |
| PPC          | PowerPC features | `IsPPC()` |

### Architecture Detection and Feature Identification

```mermaid
flowchart TD
    A["Client Code"] --> B["Arch::Get()"]
    B --> C["Architecture Instance"]
    C --> D{"Feature Detection"}
    D -->|"IsX86()"| E["X86-specific handling"]
    D -->|"IsAArch64()"| F["AArch64-specific handling"]
    D -->|"IsSPARC*()"| G["SPARC-specific handling"]
    D -->|"MemoryAccessIsLittleEndian()"| H["Endianness handling"]
    D -->|"MayHaveDelaySlot()"| I["Delay slot handling"]
```

Sources: [lib/Arch/Arch.cpp:391-445](), [lib/Arch/SPARC64/Arch.cpp:94-107]()

## Module Preparation and Function Lifting

The Architecture System provides methods to prepare LLVM modules for binary translation and define lifted functions:

```mermaid
flowchart TD
    A["Arch::PrepareModule()"] --> B["PrepareModuleDataLayout()"]
    B --> C["Set target triple and data layout"]
    C --> D["Remove unwanted attributes"]
    
    E["Arch::DeclareLiftedFunction()"] --> F["Create function declaration"]
    F --> G["Set up function arguments"]
    G --> H["Configure function attributes"]
    
    I["Arch::DefineLiftedFunction()"] --> J["DeclareLiftedFunction()"]
    J --> K["InitializeEmptyLiftedFunction()"]
    K --> L["Add state and local variables"]
    L --> M["FinishLiftedFunctionInitialization()"]
```

The Architecture System ensures that:
1. LLVM modules have correct data layout and target triple
2. Lifted functions have the correct signature and calling convention
3. Architecture-specific initialization is performed

Sources: [lib/Arch/Arch.cpp:684-776]()

## Extending Remill with New Architectures

To add support for a new architecture, one must:

1. Define a new architecture name in `ArchName` enum
2. Create an architecture-specific state structure
3. Implement a new architecture class derived from `ArchBase`
4. Add factory methods to `Arch::GetArchByName`
5. Implement instruction decoding
6. Register the architecture in the build system

This extensibility allows Remill to support a wide range of architectures while maintaining a consistent interface for binary translation.

Sources: [lib/Arch/Arch.cpp:160-254](), [lib/Arch/CMakeLists.txt:15-52]()

---

