<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 6 ISA Support · fetched 2026-11-19 -->

# ISA Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/decoder.cc](src/arch/arm/decoder.cc)
- [src/arch/arm/decoder.hh](src/arch/arm/decoder.hh)
- [src/arch/arm/insts/tme64.cc](src/arch/arm/insts/tme64.cc)
- [src/arch/arm/insts/tme64.hh](src/arch/arm/insts/tme64.hh)
- [src/arch/arm/insts/tme64classic.cc](src/arch/arm/insts/tme64classic.cc)
- [src/arch/arm/insts/tme64ruby.cc](src/arch/arm/insts/tme64ruby.cc)
- [src/arch/generic/decoder.hh](src/arch/generic/decoder.hh)
- [src/arch/isa_parser/isa_parser.py](src/arch/isa_parser/isa_parser.py)
- [src/arch/isa_parser/operand_list.py](src/arch/isa_parser/operand_list.py)
- [src/arch/isa_parser/operand_types.py](src/arch/isa_parser/operand_types.py)
- [src/arch/isa_parser/util.py](src/arch/isa_parser/util.py)
- [src/arch/mips/decoder.hh](src/arch/mips/decoder.hh)
- [src/arch/power/decoder.hh](src/arch/power/decoder.hh)
- [src/arch/riscv/decoder.cc](src/arch/riscv/decoder.cc)
- [src/arch/riscv/decoder.hh](src/arch/riscv/decoder.hh)
- [src/arch/sparc/decoder.hh](src/arch/sparc/decoder.hh)
- [src/arch/x86/decoder.cc](src/arch/x86/decoder.cc)
- [src/arch/x86/decoder.hh](src/arch/x86/decoder.hh)

</details>



## Purpose and Scope

This document describes gem5's multi-ISA architecture support, explaining how different instruction set architectures (ARM, x86, RISC-V, and others) are implemented and integrated into the simulator. It covers the common ISA abstraction layer, ISA-specific implementations, instruction decoding mechanisms, and architectural feature modeling.

For information about how ISAs interact with CPU execution models, see [CPU Models](#4). For details on system configuration with specific ISAs, see [System and Component Configuration](#3.2).

---

## ISA Implementation Architecture

gem5 supports multiple instruction set architectures through a layered abstraction that separates ISA-independent simulation infrastructure from ISA-specific details. The build system uses `ISADesc` in `SConscript` files to trigger the ISA parser for each enabled architecture [src/arch/SConscript:139-176]().

### ISA Class Hierarchy

```mermaid
graph TB
    BaseISA["BaseISA<br/>(src/arch/generic/isa.hh)"]

    BaseISA --> ArmISA["ArmISA::ISA<br/>(src/arch/arm/isa.hh)"]
    BaseISA --> X86ISA["X86ISA::ISA<br/>(src/arch/x86/isa.hh)"]
    BaseISA --> RiscvISA["RiscvISA::ISA<br/>(src/arch/riscv/isa.hh)"]
    BaseISA --> OtherISA["Other ISAs<br/>(SPARC, MIPS, Power)"]

    ArmISA --> ArmSystem["ArmSystem<br/>(src/arch/arm/system.hh)"]
    ArmISA --> ArmRelease["ArmRelease<br/>Extension Management"]
    ArmISA --> ArmMiscRegs["Miscellaneous Registers<br/>NUM_MISCREGS"]

    X86ISA --> X86Decoder["X86Decoder<br/>(src/arch/x86/decoder.cc)"]
    X86ISA --> X86MicroOps["Micro-op Architecture<br/>RegOp, LdStOp, MediaOp"]

    RiscvISA --> RiscvDecoder["RiscvDecoder<br/>(src/arch/riscv/decoder.cc)"]
    RiscvISA --> RiscvExtensions["Extensions<br/>RVV, H-extension, M, A, F, D"]

    subgraph "Common ISA Interface"
        RegFiles["Register Files<br/>Int, Float, Vec, Misc"]
        PCState["PC State Management"]
        ExecContext["Execution Context Interface"]
    end

    BaseISA -.-> RegFiles
    BaseISA -.-> PCState
    BaseISA -.-> ExecContext
```

**Sources:** [src/arch/arm/isa.hh:72-282](), [src/arch/riscv/isa.hh](), [src/arch/x86/SConscript:86-102](), [src/arch/SConscript:59-69]()

### Core ISA Responsibilities

Each ISA implementation provides:

| Responsibility | Description | Example Classes |
|---------------|-------------|-----------------|
| **Register Management** | Define and manage architectural register files | `ISA::readMiscReg()`, `ISA::setMiscReg()` |
| **Instruction Decoding** | Decode binary instructions into StaticInst objects | `Decoder` classes per ISA |
| **PC State** | Manage program counter and execution mode | `ArmISA::PCState`, `RiscvISA::PCState` |
| **System Registers** | Implement control/status registers | ARM: `MISCREG_*`, RISC-V: CSRs |
| **Feature Detection** | Advertise architectural features/extensions | `ArmRelease`, `MISA` register |
| **MMU Integration** | Provide ISA-specific address translation | `ISA::addressTranslation()` |

**Sources:** [src/arch/arm/isa.hh:137-282](), [src/arch/arm/SConscript:127-184](), [src/arch/riscv/SConscript:74-124]()

---

## ARM Architecture Implementation

ARM is the most extensively supported ISA in gem5, with comprehensive modeling of AArch32 and AArch64 modes. Support includes advanced features like the Scalable Vector Extension (SVE) and Transactional Memory Extension (TME) [src/arch/arm/SConscript:85-90]().

For details, see [ARM Architecture](#6.1).

### ARM ISA Class Structure

```mermaid
graph TB
    ArmISA_ISA["ArmISA::ISA"]

    subgraph "Core Components"
        MiscRegs["miscRegs[NUM_MISCREGS]<br/>Array of 64-bit values"]
        IntRegMap["intRegMap<br/>Mode-dependent mapping"]
        Release["const ArmRelease *release<br/>Feature set"]
    end

    subgraph "ISA Devices"
        PMU["BaseISADevice *pmu<br/>Performance Monitor"]
        Timer["BaseISADevice *timer<br/>Generic Timer"]
        GICv3["BaseISADevice *gicv3CpuInterface<br/>Interrupt Controller"]
    end

    subgraph "System Properties"
        HighestEL["highestEL: ExceptionLevel<br/>EL0/EL1/EL2/EL3"]
        HighestELIs64["highestELIs64: bool"]
        SVEVL["sveVL: unsigned<br/>SVE vector length (quadwords)"]
        SMEVL["smeVL: unsigned<br/>SME vector length (quadwords)"]
    end

    subgraph "Methods"
        ReadMiscReg["readMiscReg(RegIndex)<br/>With side effects"]
        ReadMiscRegNoEffect["readMiscRegNoEffect(RegIndex)<br/>No side effects"]
        SetMiscReg["setMiscReg(RegIndex, RegVal)<br/>With side effects"]
        RedirectRegVHE["redirectRegVHE(int misc_reg)<br/>VHE register aliasing"]
    end

    ArmISA_ISA --> MiscRegs
    ArmISA_ISA --> IntRegMap
    ArmISA_ISA --> Release
    ArmISA_ISA --> PMU
    ArmISA_ISA --> Timer
    ArmISA_ISA --> GICv3
    ArmISA_ISA --> HighestEL
    ArmISA_ISA --> HighestELIs64
    ArmISA_ISA --> SVEVL
    ArmISA_ISA --> SMEVL
    ArmISA_ISA --> ReadMiscReg
    ArmISA_ISA --> ReadMiscRegNoEffect
    ArmISA_ISA --> SetMiscReg
    ArmISA_ISA --> RedirectRegVHE
```

**Sources:** [src/arch/arm/isa.hh:72-282](), [src/arch/arm/SConscript:143-147](), [src/arch/arm/insts/tme64ruby.cc:54-84]()

---

## x86 Architecture Implementation

x86 uses a unique micro-op architecture where complex x86 instructions are decomposed into sequences of RISC-like micro-operations. The implementation includes a comprehensive microcode ROM and support for various register classes including Media and Floating Point [src/arch/x86/SConscript:56-59]().

For details, see [x86 Architecture](#6.2).

### x86 Decoding and Micro-op Architecture

```mermaid
graph TB
    X86Decoder["X86ISA::Decoder<br/>(src/arch/x86/decoder.hh)"]
    MacroInst["x86 Macro Instruction"]

    MacroInst --> OneByteCheck{First byte<br/>== 0x0F?}
    OneByteCheck -->|No| OneByteOp["OneByteOpcodeState<br/>(src/arch/x86/decoder.cc)"]
    OneByteCheck -->|Yes| TwoByteOp["TwoByteOpcodeState<br/>(src/arch/x86/decoder.cc)"]

    subgraph "One-Byte Opcodes"
        OneByteOp --> doOneByteOpcodeState["doOneByteOpcodeState()<br/>(src/arch/x86/decoder.cc)"]
    end

    subgraph "Micro-op Generation"
        doOneByteOpcodeState --> MicrocodeRom["X86ISAInst::MicrocodeRom<br/>(src/arch/x86/microcode_rom.hh)"]
        MicrocodeRom --> StaticInstPtr["StaticInstPtr"]
    end

    subgraph "Decoder States"
        PrefixState["PrefixState"]
        Vex2Of2State["Vex2Of2State"]
        Vex3Of3State["Vex3Of3State"]
        ModRMState["ModRMState"]
        SIBState["SIBState"]
        DisplacementState["DisplacementState"]
        ImmediateState["ImmediateState"]
    end

    X86Decoder -- "State machine driven by process()" --> PrefixState
    PrefixState -- "Transitions based on byte" --> Vex2Of2State
    PrefixState -- "Transitions based on byte" --> OneByteOp
    OneByteOp -- "Transitions based on byte" --> ModRMState
    ModRMState -- "Transitions based on byte" --> SIBState
    SIBState -- "Transitions based on byte" --> DisplacementState
    DisplacementState -- "Transitions based on byte" --> ImmediateState
    ImmediateState -- "Instruction Decoded" --> StaticInstPtr
```

**Sources:** [src/arch/x86/SConscript:51-69](), [src/arch/x86/SConscript:110-165](), [src/arch/x86/decoder.hh:57-217](), [src/arch/x86/decoder.cc:44-213]()

---

## RISC-V Architecture Implementation

RISC-V implementation emphasizes modularity through standard extensions and compressed instruction support. It includes specialized components like the Physical Memory Attribute (PMA) checker and Physical Memory Protection (PMP) unit [src/arch/riscv/SConscript:61-62]().

For details, see [RISC-V Architecture](#6.3).

### RISC-V Decoder Structure

```mermaid
graph TB
    RiscvDecoder["RiscvISA::Decoder<br/>(src/arch/riscv/decoder.hh)"]
    PCStateBase["PCStateBase (input)"]
    ExtMachInst["ExtMachInst emi"]
    StaticInstPtr["StaticInstPtr (output)"]

    PCStateBase -- "moreBytes(pc, fetchPC)" --> RiscvDecoder
    RiscvDecoder -- "Reads machInst" --> machInst_val["uint32_t machInst"]
    machInst_val -- "Sets emi.instBits" --> ExtMachInst
    ExtMachInst -- "Checks compressed(emi)" --> CompressedCheck{Is Compressed?}

    CompressedCheck -->|Yes| CompressedInst["16-bit Compressed Instruction"]
    CompressedCheck -->|No| StandardInst["32-bit Standard Instruction"]

    CompressedInst -- "decodeInst(emi)" --> StaticInstPtr
    StandardInst -- "decodeInst(emi)" --> StaticInstPtr

    RiscvDecoder -- "decode(PCStateBase &nextPC)" --> StaticInstPtr
    RiscvDecoder -- "Manages vlen, elen, _enableZcd" --> ISA_Features["ISA Features<br/>(RVV, Zcd)"]
    ISA_Features -- "Set in emi" --> ExtMachInst
```

**Sources:** [src/arch/riscv/SConscript:54-68](), [src/arch/riscv/SConscript:74-124](), [src/arch/riscv/decoder.hh:51-90](), [src/arch/riscv/decoder.cc:43-173]()

---

## Other ISAs (SPARC, MIPS, Power)

gem5 maintains support for several other architectures, primarily for research and legacy compatibility. These implementations follow the same `StaticInst` and `Decoder` patterns but may vary in feature completeness (e.g., SE mode vs FS mode support).

For details, see [Other ISAs (SPARC, MIPS, Power)](#6.4).

| ISA | Key Files | Notable Features |
|-----|-----------|------------------|
| **SPARC** | `src/arch/sparc/` | Register Windows, ASI support [src/arch/sparc/SConscript:38-52]() |
| **MIPS** | `src/arch/mips/` | DSP extension support [src/arch/mips/SConscript:40]() |
| **Power** | `src/arch/power/` | Integer and Floating point instruction sets [src/arch/power/SConscript:44-45]() |

**Sources:** [src/arch/sparc/SConscript:1-104](), [src/arch/mips/SConscript:1-76](), [src/arch/power/SConscript:1-90](), [src/arch/sparc/decoder.hh:47-76](), [src/arch/mips/decoder.hh:51-66](), [src/arch/power/decoder.hh:48-64]()

---

## ISA Definition Language

gem5 uses a custom ISA description language (`.isa` files) that generates C++ instruction classes through code generation. The `ISAParser` in `src/arch/isa_parser/` processes these files [src/arch/SConscript:124-134]().

### ISA Parser Components

```mermaid
graph LR
    ISA_DESC["main.isa"] --> Parser["ISAParser<br/>(src/arch/isa_parser/isa_parser.py)"]
    Parser --> Grammar["Grammar<br/>(src/arch/isa_parser/grammar.py)"]
    Parser --> Operands["OperandList<br/>(src/arch/isa_parser/operand_list.py)"]

    subgraph "Output Generation"
        Parser --> Header["decoder.hh"]
        Parser --> Source["decoder.cc"]
        Parser --> Exec["exec.cc"]
    end
```

**Sources:** [src/arch/isa_parser/isa_parser.py:65-178](), [src/arch/isa_parser/operand_list.py:48-138](), [src/arch/isa_parser/operand_types.py:114-171]()

### Operand Management
The ISA parser identifies operands (registers, memory, PC state) within code blocks. It determines if an operand is a source or destination based on its usage in assignment statements [src/arch/isa_parser/operand_list.py:60-75]().

| Operand Class | Purpose |
|---------------|---------|
| `OperandDesc` | Describes the traits of an operand type [src/arch/isa_parser/operand_types.py:49]() |
| `Operand` | Represents a specific instance in a code block [src/arch/isa_parser/operand_types.py:114]() |
| `OperandList` | Collection of all operands in a block [src/arch/isa_parser/operand_list.py:48]() |

**Sources:** [src/arch/isa_parser/operand_types.py:49-148](), [src/arch/isa_parser/operand_list.py:118-130]()

---

