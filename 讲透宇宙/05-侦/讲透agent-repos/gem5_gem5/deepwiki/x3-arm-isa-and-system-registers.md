<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page ARM ISA and System Registers · fetched 2026-11-19 -->

# ARM ISA and System Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/ArmISA.py](src/arch/arm/ArmISA.py)
- [src/arch/arm/ArmPMU.py](src/arch/arm/ArmPMU.py)
- [src/arch/arm/ArmSemihosting.py](src/arch/arm/ArmSemihosting.py)
- [src/arch/arm/ArmSystem.py](src/arch/arm/ArmSystem.py)
- [src/arch/arm/insts/misc64.cc](src/arch/arm/insts/misc64.cc)
- [src/arch/arm/insts/misc64.hh](src/arch/arm/insts/misc64.hh)
- [src/arch/arm/isa.cc](src/arch/arm/isa.cc)
- [src/arch/arm/isa.hh](src/arch/arm/isa.hh)
- [src/arch/arm/isa/formats/aarch64.isa](src/arch/arm/isa/formats/aarch64.isa)
- [src/arch/arm/isa/insts/data64.isa](src/arch/arm/isa/insts/data64.isa)
- [src/arch/arm/isa/insts/misc64.isa](src/arch/arm/isa/insts/misc64.isa)
- [src/arch/arm/isa/templates/branch64.isa](src/arch/arm/isa/templates/branch64.isa)
- [src/arch/arm/isa/templates/data64.isa](src/arch/arm/isa/templates/data64.isa)
- [src/arch/arm/isa/templates/misc64.isa](src/arch/arm/isa/templates/misc64.isa)
- [src/arch/arm/isa/templates/vfp64.isa](src/arch/arm/isa/templates/vfp64.isa)
- [src/arch/arm/isa_device.cc](src/arch/arm/isa_device.cc)
- [src/arch/arm/isa_device.hh](src/arch/arm/isa_device.hh)
- [src/arch/arm/pmu.cc](src/arch/arm/pmu.cc)
- [src/arch/arm/pmu.hh](src/arch/arm/pmu.hh)
- [src/arch/arm/regs/misc.cc](src/arch/arm/regs/misc.cc)
- [src/arch/arm/regs/misc.hh](src/arch/arm/regs/misc.hh)
- [src/arch/arm/regs/misc_types.hh](src/arch/arm/regs/misc_types.hh)
- [src/arch/arm/semihosting.cc](src/arch/arm/semihosting.cc)
- [src/arch/arm/semihosting.hh](src/arch/arm/semihosting.hh)
- [src/arch/arm/system.cc](src/arch/arm/system.cc)
- [src/arch/arm/system.hh](src/arch/arm/system.hh)
- [src/dev/arm/FlashDevice.py](src/dev/arm/FlashDevice.py)
- [src/python/gem5/simulate/exit_event.py](src/python/gem5/simulate/exit_event.py)

</details>





## Purpose and Scope

This page documents the ARM ISA object (`ArmISA::ISA` class) and the system register (miscellaneous register) management infrastructure in gem5. It covers how ARM architectural state is encapsulated, how system registers are organized and accessed, and how architectural features and extensions are managed through the `ArmRelease` framework.

For information about ARM instruction decoding, see [ARM Instruction Decoding](#6.1.2). For ARM fault and exception handling, see [ARM Fault and Exception Handling](#6.1.3). For ARM memory management and TLB implementation, see [ARM Memory Management](#6.1.4).

## ARM ISA Object Overview

The `ArmISA::ISA` class is the central object that encapsulates ARM architectural state and provides the interface between CPU models and ARM-specific functionality. Each thread context has an associated ISA object that maintains per-thread architectural state.

```mermaid
graph TB
    TC["ThreadContext"]
    ISA["ArmISA::ISA<br/>isa.hh:72"]
    
    subgraph "Architectural State"
        MiscRegs["miscRegs[NUM_MISCREGS]<br/>isa.hh:124"]
        IntRegMap["intRegMap<br/>isa.hh:125"]
        RegClasses["_regClasses<br/>isa.cc:90"]
    end
    
    subgraph "ISA Devices"
        PMU["BaseISADevice *pmu<br/>isa.hh:85"]
        Timer["BaseISADevice *timer<br/>isa.hh:88"]
        GICv3["BaseISADevice *gicv3CpuInterface<br/>isa.hh:91"]
    end
    
    subgraph "System Context"
        ArmSys["ArmSystem *system<br/>isa.hh:76"]
        Release["ArmRelease *release<br/>isa.hh:106"]
        SelfDebug["SelfDebug *selfDebug<br/>isa.hh:114"]
    end
    
    TC --> ISA
    ISA --> MiscRegs
    ISA --> IntRegMap
    ISA --> RegClasses
    ISA --> PMU
    ISA --> Timer
    ISA --> GICv3
    ISA --> ArmSys
    ISA --> Release
    ISA --> SelfDebug
```

**Key ISA Object Responsibilities:**
- Maintain system register state (`miscRegs` array) [src/arch/arm/isa.hh:124]()
- Handle register banking for AArch32 modes [src/arch/arm/isa.cc:337-356]()
- Manage architectural feature availability through `ArmRelease` [src/arch/arm/isa.cc:111-129]()
- Integrate with ISA devices (PMU, Generic Timer, GICv3) [src/arch/arm/isa.cc:102-107]()
- Provide register access interfaces for CPU models [src/arch/arm/isa.hh:164-167]()

**Sources:** [src/arch/arm/isa.hh:72-232](), [src/arch/arm/isa.cc:87-136]()

## System Register Architecture

ARM architecture defines numerous system registers (called miscellaneous registers in gem5) that control processor behavior, manage virtual memory, configure security and virtualization features, and provide access to various system services.

### Register Organization

System registers are organized into several categories in the `MiscRegIndex` enumeration:

| Category | Description | Examples |
|----------|-------------|----------|
| Core State | Processor state and control | `MISCREG_CPSR`, `MISCREG_SPSR_*` |
| System Control | Memory management and configuration | `MISCREG_SCTLR_EL1`, `MISCREG_TCR_EL1` |
| Exception Handling | Exception and interrupt control | `MISCREG_VBAR_EL1`, `MISCREG_ESR_EL1` |
| Memory Attributes | Cache and memory type configuration | `MISCREG_MAIR_EL1` |
| Debug/Trace | Debug and trace unit control | `MISCREG_DBGBVR*`, `MISCREG_DBGBCR*` |
| Performance Monitoring | PMU configuration and counters | `MISCREG_PMCR_EL0`, `MISCREG_PMEVCNTR*` |
| Generic Timer | Timer configuration and values | `MISCREG_CNTFRQ_EL0`, `MISCREG_CNTP_CTL_EL0` |
| GICv3 | Interrupt controller interface | `MISCREG_ICC_SRE_EL1`, `MISCREG_ICH_HCR_EL2` |
| Identification | Feature and implementation IDs | `MISCREG_MIDR_EL1`, `MISCREG_ID_AA64*` |

**Sources:** [src/arch/arm/regs/misc.hh:73-1150]()

### MiscRegIndex Enumeration

All system registers are identified by the `MiscRegIndex` enumeration [src/arch/arm/regs/misc.hh:73](), which provides a flat namespace for register access. The enumeration includes:

- **AArch32 registers**: CP14 (debug) and CP15 (system control) registers.
- **AArch64 registers**: System registers accessed via MSR/MRS instructions.
- **Helper registers**: Virtual registers for implementation convenience (e.g., `MISCREG_LOCKADDR`, `MISCREG_TLBINEEDSYNC`) [src/arch/arm/regs/misc.hh:91-107]().

```mermaid
graph LR
    subgraph "Register Namespace (misc.hh:73)"
        CPSR["MISCREG_CPSR"]
        SCTLR["MISCREG_SCTLR_EL1"]
        TCR["MISCREG_TCR_EL1"]
        TTBR0["MISCREG_TTBR0_EL1"]
        MPIDR["MISCREG_MPIDR_EL1"]
    end
    
    subgraph "Access Methods (isa.cc)"
        RdNoEff["readMiscRegNoEffect()<br/>isa.cc:399"]
        RdMisc["readMiscReg()<br/>isa.cc:423"]
        WrNoEff["setMiscRegNoEffect()<br/>isa.cc:674"]
        WrMisc["setMiscReg()<br/>isa.cc:696"]
    end
    
    CPSR -.-> RdMisc
    SCTLR -.-> RdMisc
    TCR -.-> RdMisc
    TTBR0 -.-> RdMisc
    MPIDR -.-> RdMisc
    
    RdMisc --> RdNoEff
    WrMisc --> WrNoEff
```

**Sources:** [src/arch/arm/regs/misc.hh:73-1150](), [src/arch/arm/isa.hh:164-167]()

## The ISA Class Structure

### Class Declaration

The `ArmISA::ISA` class inherits from `BaseISA` and provides ARM-specific implementations:

```mermaid
graph TB
    BaseISA["BaseISA<br/>arch/generic/isa.hh"]
    ISA["ArmISA::ISA<br/>isa.hh:72"]
    
    subgraph "Key Member Variables (isa.hh)"
        System["ArmSystem *system"]
        DecoderFlavor["enums::DecoderFlavor _decoderFlavor"]
        PMU["BaseISADevice *pmu"]
        MiscRegs["RegVal miscRegs[NUM_MISCREGS]"]
        IntRegMap["const RegId *intRegMap"]
        HighestEL["ExceptionLevel highestEL"]
        SVEVL["unsigned sveVL"]
        Release["const ArmRelease *release"]
    end
    
    subgraph "Key Methods (isa.cc)"
        ReadMiscReg["readMiscReg()"]
        WriteMiscReg["setMiscReg()"]
        FlattenMiscIndex["flattenMiscIndex()"]
        RedirectRegVHE["redirectRegVHE()"]
        CopyRegsFrom["copyRegsFrom()"]
    end
    
    BaseISA --> ISA
    ISA --> System
    ISA --> DecoderFlavor
    ISA --> PMU
    ISA --> MiscRegs
    ISA --> IntRegMap
    ISA --> HighestEL
    ISA --> SVEVL
    ISA --> Release
    
    ISA --> ReadMiscReg
    ISA --> WriteMiscReg
    ISA --> FlattenMiscIndex
    ISA --> RedirectRegVHE
    ISA --> CopyRegsFrom
```

**Constructor Initialization:**
The ISA object is constructed with parameters from `ArmISAParams` [src/arch/arm/isa.cc:87-89]() and performs several initialization tasks:

1. Registers register classes (integer, float, vector, predicate, matrix, condition code, misc) [src/arch/arm/isa.cc:90-97]().
2. Sets up PMU device (or dummy device if not configured) [src/arch/arm/isa.cc:102-107]().
3. Caches system-level properties (highest EL, physical address range, SVE/SME vector lengths) from `ArmSystem` [src/arch/arm/isa.cc:111-129]().
4. Initializes miscellaneous register metadata and state [src/arch/arm/isa.cc:132-136]().

**Sources:** [src/arch/arm/isa.hh:72-232](), [src/arch/arm/isa.cc:87-136]()

## Miscellaneous Register Management

### Register Storage and Metadata

System registers are stored in a flat array `miscRegs[NUM_MISCREGS]` [src/arch/arm/isa.hh:124]() and accessed through index-based operations. Each register has associated metadata that controls its behavior:

```mermaid
graph TB
    subgraph "Register Metadata (misc_info.hh)"
        LUT["lookUpMiscReg[NUM_MISCREGS]<br/>MiscRegLUTEntry"]
        Info["info bitset<br/>MISCREG_IMPLEMENTED<br/>MISCREG_BANKED<br/>MISCREG_MUTEX"]
        BitMasks["Bit masks<br/>res0, res1<br/>raz, rao"]
    end
    
    subgraph "Register Access (isa.cc)"
        Idx["MiscRegIndex idx"]
        Flatten["flattenMiscIndex(idx)<br/>isa.cc:337"]
        RdNoEff["readMiscRegNoEffect(idx)<br/>isa.cc:399"]
        RdMisc["readMiscReg(idx)<br/>isa.cc:423"]
    end
    
    Idx --> Flatten
    Flatten --> LUT
    LUT --> Info
    LUT --> BitMasks
    Flatten --> RdNoEff
    RdNoEff --> RdMisc
```

**Metadata Attributes:**
- `MISCREG_IMPLEMENTED`: Register is fully implemented.
- `MISCREG_WARN_NOT_FAIL`: Generate warning instead of fault for unimplemented registers.
- `MISCREG_MUTEX`: Register is mutually exclusive (mapped to different registers based on state).
- `MISCREG_BANKED`: Register has banked versions (secure/non-secure).

**Sources:** [src/arch/arm/regs/misc.hh:1152-1175](), [src/arch/arm/isa.cc:399-419]()

### Register Flattening and Banking

ARM architecture includes register banking, where certain registers have multiple physical instances depending on processor mode or security state. The `flattenMiscIndex()` method resolves the banked register name to the actual storage location [src/arch/arm/isa.cc:337-356]():

```mermaid
graph TD
    Start["flattenMiscIndex(reg)"]
    IsSPSR{"reg == MISCREG_SPSR?"}
    CheckMode["Check CPSR.mode"]
    
    IsMutex{"Is MISCREG_MUTEX?"}
    CheckTTBCR["Check TTBCR.eae<br/>for PRRR/MAIR muxing"]
    
    IsBanked{"Is MISCREG_BANKED?"}
    CheckSecure["Check secure state"]
    
    Return["Return flat_idx"]
    
    Start --> IsSPSR
    IsSPSR -->|Yes| CheckMode
    CheckMode --> Return
    IsSPSR -->|No| IsMutex
    
    IsMutex -->|Yes| CheckTTBCR
    CheckTTBCR --> Return
    IsMutex -->|No| IsBanked
    
    IsBanked -->|Yes| CheckSecure
    CheckSecure --> Return
    IsBanked -->|No| Return
```

**Banking Examples:**

1. **SPSR Banking**: `MISCREG_SPSR` maps to different physical registers based on current processor mode (e.g., `MISCREG_SPSR_FIQ`, `MISCREG_SPSR_SVC`).
2. **Security State Banking**: Registers like `MISCREG_SCTLR` have separate secure and non-secure versions (`MISCREG_SCTLR_S`, `MISCREG_SCTLR_NS`).
3. **Mutually Exclusive Registers**: `MISCREG_PRRR_MAIR0` maps to either `MISCREG_PRRR` or `MISCREG_MAIR0` depending on `TTBCR.eae` bit.

**Sources:** [src/arch/arm/isa.hh:172-182](), [src/arch/arm/isa.cc:337-356]()

### VHE Register Redirection

The Virtualization Host Extensions (VHE) feature allows EL2 to operate as a host OS. When `HCR_EL2.E2H` is enabled and executing at EL2, certain EL1 register accesses are redirected to their EL2 equivalents [src/arch/arm/isa.cc:232-396]():

```mermaid
graph LR
    subgraph "EL1 Register"
        SCTLR_EL1["MISCREG_SCTLR_EL1"]
        TTBR0_EL1["MISCREG_TTBR0_EL1"]
        TCR_EL1["MISCREG_TCR_EL1"]
    end
    
    subgraph "Redirection Logic (isa.cc:232)"
        Check["HCR_EL2.E2H == 1<br/>and currEL() == EL2"]
    end
    
    subgraph "EL2 Register"
        SCTLR_EL2["MISCREG_SCTLR_EL2"]
        TTBR0_EL2["MISCREG_TTBR0_EL2"]
        TCR_EL2["MISCREG_TCR_EL2"]
    end
    
    SCTLR_EL1 --> Check
    TTBR0_EL1 --> Check
    TCR_EL1 --> Check
    
    Check -->|Redirect| SCTLR_EL2
    Check -->|Redirect| TTBR0_EL2
    Check -->|Redirect| TCR_EL2
```

The `redirectRegVHE()` method implements this redirection for registers such as `SCTLR_EL1`, `TTBR0_EL1`, and `TCR_EL1` to their EL2 counterparts [src/arch/arm/isa.cc:232-396]().

**Sources:** [src/arch/arm/isa.cc:232-396]()

## Register Access Operations

### Read Operations

Register reads are implemented through two main methods:

**`readMiscRegNoEffect(RegIndex idx)`** [src/arch/arm/isa.cc:399-419]():
- Performs a raw read without side effects.
- Applies architectural bit masks (RAZ/RAO bits).
- Checks RES0/RES1 bits and logs warnings if violated.

**`readMiscReg(RegIndex idx)`** [src/arch/arm/isa.cc:423-671]():
- Applies VHE redirection if applicable.
- Handles special register cases with dynamic values:
  - `CPSR`: Updates `t` bit from PC state.
  - `MPIDR`: Returns multiprocessor ID.
  - PMU registers: Delegates to PMU device [src/arch/arm/isa.cc:490-508]().
  - Generic Timer registers: Delegates to timer device [src/arch/arm/isa.cc:510-544]().
  - GICv3 registers: Delegates to GICv3 CPU interface [src/arch/arm/isa.cc:546-574]().

**Sources:** [src/arch/arm/isa.cc:399-671]()

### Write Operations

**`setMiscRegNoEffect(RegIndex idx, RegVal val)`** [src/arch/arm/isa.cc:674-693]():
- Performs a raw write without side effects.
- Applies write-ignore (WI) mask.
- Enforces RAO bits and stores the value in `miscRegs`.

**`setMiscReg(RegIndex idx, RegVal val)`** [src/arch/arm/isa.cc:696-1424]():
- Handles `CPSR` updates specially (updates register banking map, PC state, decoder state) [src/arch/arm/isa.cc:699-735]().
- Invalidates TLB/cache state when memory management registers (like `SCTLR`, `TCR`, `TTBR`) change.
- Updates ISA devices (PMU, self-debug) when their control registers change.

**Sources:** [src/arch/arm/isa.cc:674-1424]()

## Architectural Extensions and Features

### ArmRelease Framework

The `ArmRelease` class [src/arch/arm/ArmSystem.py:144]() provides a flexible mechanism to configure which architectural features and extensions are available in a simulation.

```mermaid
graph TB
    ArmRelease["ArmRelease<br/>ArmSystem.py:144"]
    
    subgraph "Extension Map"
        ExtList["extensions<br/>VectorParam.ArmExtension"]
        HasMethod["has(ArmExtension ext)"]
    end
    
    subgraph "Predefined Releases"
        Armv8["Armv8"]
        ArmDefault["ArmDefaultRelease"]
        ArmSERelease["ArmDefaultSERelease"]
    end
    
    subgraph "Example Extensions (ArmSystem.py:66)"
        SECURITY["SECURITY"]
        VIRTUALIZATION["VIRTUALIZATION"]
        SVE["FEAT_SVE"]
        SME["FEAT_SME"]
        TME["TME"]
    end
    
    ArmRelease --> ExtList
    ArmRelease --> Armv8
    Armv8 --> ArmDefault
    ArmRelease --> ArmSERelease
    
    ExtList -.Contains.-> SECURITY
    ExtList -.Contains.-> VIRTUALIZATION
    ExtList -.Contains.-> SVE
    ExtList -.Contains.-> SME
    ExtList -.Contains.-> TME
```

**Extension Enumeration:**
The `ArmExtension` enum [src/arch/arm/ArmSystem.py:66]() defines all architectural features such as `FEAT_SVE`, `FEAT_VHE`, `SECURITY`, and `VIRTUALIZATION`.

**Sources:** [src/arch/arm/ArmSystem.py:66-308](), [src/arch/arm/ArmISA.py:53-86]()

### ArmSystem Integration

The `ArmSystem` class maintaining system-level architectural state:
- **Highest EL Configuration**: Whether the highest exception level is 64-bit or 32-bit.
- **Physical Address Range**: Supported physical address width.
- **Vector Lengths**: Default SVE and SME vector lengths at reset [src/arch/arm/ArmSystem.py:46-64]().

**Sources:** [src/arch/arm/ArmSystem.py:46-308](), [src/arch/arm/isa.cc:111-129]()

## ISA Object Lifecycle and Integration

### Initialization and Setup

1. **Construction** [src/arch/arm/isa.cc:87-136](): Register classes, set up PMU, cache system properties, and clear state.
2. **Startup** [src/arch/arm/isa.cc:154-166](): Associate ISA with `ThreadContext` and initialize HTM checkpoints if `FEAT_TME` is enabled.
3. **Thread Context Setup** [src/arch/arm/isa.cc:169-182](): Associate PMU and GICv3 interfaces with the `ThreadContext`.

### Register State Transfer

When switching contexts or copying state, the ISA provides `copyRegsFrom()` [src/arch/arm/isa.cc:192-226]():

```mermaid
graph TD
    Start["copyRegsFrom(src_tc)"]
    
    CopyInt["Copy integer registers"]
    CopyCC["Copy condition code regs"]
    CopyMisc["Copy misc registers"]
    CopyVec["Copy vector registers"]
    CopyMat["Copy matrix registers"]
    
    SetCPSR["setMiscReg(MISCREG_CPSR)<br/>Update regmap"]
    CopyPC["Copy PC state"]
    
    Start --> CopyInt
    CopyInt --> CopyCC
    CopyCC --> CopyMisc
    CopyMisc --> CopyVec
    CopyVec --> CopyMat
    CopyMat --> SetCPSR
    SetCPSR --> CopyPC
```

This operation copies all architectural state, ensuring that register banking maps and PC state are properly updated [src/arch/arm/isa.cc:192-226]().

**Sources:** [src/arch/arm/isa.cc:154-226]()

---

