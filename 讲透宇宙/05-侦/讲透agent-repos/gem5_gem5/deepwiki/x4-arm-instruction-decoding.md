<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page ARM Instruction Decoding · fetched 2026-11-19 -->

# ARM Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/insts/branch.cc](src/arch/arm/insts/branch.cc)
- [src/arch/arm/insts/branch.hh](src/arch/arm/insts/branch.hh)
- [src/arch/arm/insts/fplib.cc](src/arch/arm/insts/fplib.cc)
- [src/arch/arm/insts/fplib.hh](src/arch/arm/insts/fplib.hh)
- [src/arch/arm/insts/macromem.cc](src/arch/arm/insts/macromem.cc)
- [src/arch/arm/insts/macromem.hh](src/arch/arm/insts/macromem.hh)
- [src/arch/arm/insts/mem.cc](src/arch/arm/insts/mem.cc)
- [src/arch/arm/insts/mem.hh](src/arch/arm/insts/mem.hh)
- [src/arch/arm/insts/mem64.cc](src/arch/arm/insts/mem64.cc)
- [src/arch/arm/insts/mem64.hh](src/arch/arm/insts/mem64.hh)
- [src/arch/arm/insts/misc.cc](src/arch/arm/insts/misc.cc)
- [src/arch/arm/insts/misc.hh](src/arch/arm/insts/misc.hh)
- [src/arch/arm/insts/vfp.cc](src/arch/arm/insts/vfp.cc)
- [src/arch/arm/insts/vfp.hh](src/arch/arm/insts/vfp.hh)
- [src/arch/arm/isa/arminstobjparams.isa](src/arch/arm/isa/arminstobjparams.isa)
- [src/arch/arm/isa/decoder/arm.isa](src/arch/arm/isa/decoder/arm.isa)
- [src/arch/arm/isa/decoder/thumb.isa](src/arch/arm/isa/decoder/thumb.isa)
- [src/arch/arm/isa/formats/basic.isa](src/arch/arm/isa/formats/basic.isa)
- [src/arch/arm/isa/formats/branch.isa](src/arch/arm/isa/formats/branch.isa)
- [src/arch/arm/isa/formats/data.isa](src/arch/arm/isa/formats/data.isa)
- [src/arch/arm/isa/formats/formats.isa](src/arch/arm/isa/formats/formats.isa)
- [src/arch/arm/isa/formats/fp.isa](src/arch/arm/isa/formats/fp.isa)
- [src/arch/arm/isa/formats/macromem.isa](src/arch/arm/isa/formats/macromem.isa)
- [src/arch/arm/isa/formats/mem.isa](src/arch/arm/isa/formats/mem.isa)
- [src/arch/arm/isa/formats/misc.isa](src/arch/arm/isa/formats/misc.isa)
- [src/arch/arm/isa/formats/mult.isa](src/arch/arm/isa/formats/mult.isa)
- [src/arch/arm/isa/formats/neon64.isa](src/arch/arm/isa/formats/neon64.isa)
- [src/arch/arm/isa/formats/uncond.isa](src/arch/arm/isa/formats/uncond.isa)
- [src/arch/arm/isa/includes.isa](src/arch/arm/isa/includes.isa)
- [src/arch/arm/isa/insts/aarch64.isa](src/arch/arm/isa/insts/aarch64.isa)
- [src/arch/arm/isa/insts/amo64.isa](src/arch/arm/isa/insts/amo64.isa)
- [src/arch/arm/isa/insts/branch.isa](src/arch/arm/isa/insts/branch.isa)
- [src/arch/arm/isa/insts/data.isa](src/arch/arm/isa/insts/data.isa)
- [src/arch/arm/isa/insts/div.isa](src/arch/arm/isa/insts/div.isa)
- [src/arch/arm/isa/insts/fp.isa](src/arch/arm/isa/insts/fp.isa)
- [src/arch/arm/isa/insts/fp64.isa](src/arch/arm/isa/insts/fp64.isa)
- [src/arch/arm/isa/insts/insts.isa](src/arch/arm/isa/insts/insts.isa)
- [src/arch/arm/isa/insts/ldr.isa](src/arch/arm/isa/insts/ldr.isa)
- [src/arch/arm/isa/insts/ldr64.isa](src/arch/arm/isa/insts/ldr64.isa)
- [src/arch/arm/isa/insts/macromem.isa](src/arch/arm/isa/insts/macromem.isa)
- [src/arch/arm/isa/insts/mem.isa](src/arch/arm/isa/insts/mem.isa)
- [src/arch/arm/isa/insts/misc.isa](src/arch/arm/isa/insts/misc.isa)
- [src/arch/arm/isa/insts/mult.isa](src/arch/arm/isa/insts/mult.isa)
- [src/arch/arm/isa/insts/neon.isa](src/arch/arm/isa/insts/neon.isa)
- [src/arch/arm/isa/insts/neon64.isa](src/arch/arm/isa/insts/neon64.isa)
- [src/arch/arm/isa/insts/str.isa](src/arch/arm/isa/insts/str.isa)
- [src/arch/arm/isa/insts/str64.isa](src/arch/arm/isa/insts/str64.isa)
- [src/arch/arm/isa/operands.isa](src/arch/arm/isa/operands.isa)
- [src/arch/arm/isa/templates/basic.isa](src/arch/arm/isa/templates/basic.isa)
- [src/arch/arm/isa/templates/branch.isa](src/arch/arm/isa/templates/branch.isa)
- [src/arch/arm/isa/templates/crypto.isa](src/arch/arm/isa/templates/crypto.isa)
- [src/arch/arm/isa/templates/macromem.isa](src/arch/arm/isa/templates/macromem.isa)
- [src/arch/arm/isa/templates/mem.isa](src/arch/arm/isa/templates/mem.isa)
- [src/arch/arm/isa/templates/mem64.isa](src/arch/arm/isa/templates/mem64.isa)
- [src/arch/arm/isa/templates/misc.isa](src/arch/arm/isa/templates/misc.isa)
- [src/arch/arm/isa/templates/mult.isa](src/arch/arm/isa/templates/mult.isa)
- [src/arch/arm/isa/templates/neon.isa](src/arch/arm/isa/templates/neon.isa)
- [src/arch/arm/isa/templates/neon64.isa](src/arch/arm/isa/templates/neon64.isa)
- [src/arch/arm/isa/templates/pred.isa](src/arch/arm/isa/templates/pred.isa)
- [src/arch/arm/isa/templates/semihost.isa](src/arch/arm/isa/templates/semihost.isa)
- [src/arch/arm/isa/templates/templates.isa](src/arch/arm/isa/templates/templates.isa)
- [src/arch/arm/isa/templates/vfp.isa](src/arch/arm/isa/templates/vfp.isa)

</details>



## Purpose and Scope

This page documents the ARM instruction decoding infrastructure in gem5, which translates raw instruction bytes into executable `StaticInst` objects. The decoding process supports multiple ARM instruction sets (AArch32 ARM/Thumb and AArch64) and handles architecture-specific features including system register access, vector extensions (NEON, SVE, SME), and privilege-level checks.

For information about the ARM ISA class and system register management, see [6.1.1](). For x86 and RISC-V decoding mechanisms, see [6.2.1]() and [6.3.1]() respectively.

## Decoder Architecture Overview

The ARM decoder converts instruction bytes fetched from memory into `StaticInst` objects. The decoder is instantiated per thread context and maintains state information needed for context-dependent decoding decisions, such as the current execution mode and vector lengths.

### Code-to-System Mapping
The following diagram maps high-level decoding concepts to the specific C++ classes and functions implemented in the gem5 ARM architecture support.

```mermaid
graph TB
    subgraph "Execution State"
        TC["gem5::ThreadContext"]
        ISA["gem5::ArmISA::ISA"]
        Decoder["gem5::ArmISA::Decoder"]
    end
    
    subgraph "Decoding Logic (Generated)"
        DecodeTree["decodeInst() in decoder.cc"]
        FormatBlocks["ISA Format decode_block"]
    end
    
    subgraph "Instruction Objects"
        SInst["gem5::StaticInst"]
        ArmInst["gem5::ArmISA::ArmStaticInst"]
        MicroOp["gem5::ArmISA::MicroOp"]
    end
    
    TC --> Decoder
    ISA --> Decoder
    Decoder --> DecodeTree
    DecodeTree --> FormatBlocks
    FormatBlocks --> ArmInst
    ArmInst -- "can be" --> MicroOp
    ArmInst -- "inherits" --> SInst
```

**Decoder Context Management**
The decoder maintains execution context including:
- Current instruction set (ARM/Thumb/AArch64) [src/arch/arm/decoder.hh:100-110]()
- SVE/SME vector lengths [src/arch/arm/isa.cc:722-725]()
- Floating-point state (FPSCR) [src/arch/arm/isa/insts/fp.isa:48-55]()

Sources: [src/arch/arm/isa.cc:717-734](), [src/arch/arm/decoder.hh:45-120]()

## ISA Description Language and Code Generation

gem5 uses a domain-specific ISA description language (`.isa` files) to specify instruction formats and decoding logic. During the build process, these are compiled into C++ decoder code.

### Operand Definitions
Operands are defined with specific types and accessors in `operands.isa`. For ARM, this includes complex handling for the Program Counter (PC) which may require alignment or interworking logic depending on the mode.

| Operand Class | Implementation Detail | Source |
|---------------|-----------------------|--------|
| `IntReg` | Handles PC reads/writes via `readPC` and `setNextPC` | [src/arch/arm/isa/operands.isa:119-137]() |
| `IntRegIWPC` | Interworking PC write (switches ARM/Thumb) | [src/arch/arm/isa/operands.isa:150-161]() |
| `VectorReg` | Maps SIMD registers to `VecRegContainer` | [src/arch/arm/isa/operands.isa:90-101]() |
| `MatrixReg` | SME Matrix register support | [src/arch/arm/isa/operands.isa:107-109]() |

Sources: [src/arch/arm/isa/operands.isa:40-180]()

### Format Definitions
Instruction formats define a `decode_block` that parses `machInst` bits to return a `StaticInst`.

| Format | Purpose | Example File |
|--------|---------|--------------|
| `ArmDataProcReg` | AArch32 Data processing (Register) | [src/arch/arm/isa/formats/data.isa:75-162]() |
| `AddrMode3` | AArch32 Load/Store with offsets | [src/arch/arm/isa/formats/mem.isa:106-138]() |
| `VfpData` | Floating-point operations | [src/arch/arm/isa/insts/fp.isa:63-73]() |

Sources: [src/arch/arm/isa/formats/data.isa:1-162]()

## Hierarchical Decode Trees

The decoder uses hierarchical decision trees. For AArch32, it first checks the condition code, then the encoding class.

### AArch32 Decoding Logic (ARM Mode)
The top-level decoder for ARM mode uses the `COND_CODE` and `ENCODING` bitfields to branch into specific instruction groups.

```mermaid
graph TD
    Start["decode COND_CODE"]
    Uncond["0xF: ArmUnconditional"]
    Default["default: decode ENCODING"]
    
    subgraph "Data Processing / Memory"
        DataOp["0x0: DataOp"]
        Misc["0x1: ArmMisc"]
        Addr2["0x2: AddrMode2"]
    end
    
    Start --> Uncond
    Start --> Default
    Default --> DataOp
    Default --> Misc
    Default --> Addr2
    
    DataOp --> S4{"SEVEN_AND_FOUR"}
    S4 -->|1| Sync["ArmSyncMem / AddrMode3"]
    S4 -->|0| DPReg["ArmDataProcReg"]
```
Sources: [src/arch/arm/isa/decoder/arm.isa:51-134]()

### Thumb Decoding Logic
Thumb instructions (16-bit and 32-bit) are decoded by checking if the instruction is "Big Thumb" (32-bit).
- **16-bit**: Decoded via `TOPCODE_15_13` [src/arch/arm/isa/decoder/thumb.isa:43-64]()
- **32-bit**: Decoded via `HTOPCODE_12_11` [src/arch/arm/isa/decoder/thumb.isa:67-150]()

Sources: [src/arch/arm/isa/decoder/thumb.isa:41-150]()

## Floating-Point and SIMD Decoding

ARM's FP/SIMD (NEON, SVE) instructions often use templates to handle different data types (8, 16, 32, 64-bit) within the same instruction format.

### Macro-ops and Micro-ops
For VFP (Vector Floating Point) instructions in AArch32, gem5 may decompose a single instruction into multiple micro-ops if the `fpscrLen` indicates a vector operation. The `VfpMacroOp` class and its derivatives (`VfpMacroRegRegOp`, `VfpMacroRegImmOp`, etc.) manage this decomposition.

```cpp
// From src/arch/arm/isa/insts/fp.isa:40-60
template <class Micro>
class VfpMacroRegRegOp : public VfpMacroOp
{
  public:
    VfpMacroRegRegOp(ExtMachInst _machInst, RegIndex _dest,
                     RegIndex _op1, bool _wide) :
        VfpMacroOp("VfpMacroRegRegOp", _machInst, No_OpClass, _wide)
    {
        numMicroops = machInst.fpscrLen + 1;
        assert(numMicroops > 1);
        microOps = new StaticInstPtr[numMicroops];
        for (unsigned i = 0; i < numMicroops; i++) {
            VfpMicroMode mode = VfpMicroop;
            if (i == 0)
                mode = VfpFirstMicroop;
            else if (i == numMicroops - 1)
                mode = VfpLastMicroop;
            microOps[i] = new Micro(_machInst, _dest, _op1, mode);
            nextIdxs(_dest, _op1);
        }
    }
};
```
Sources: [src/arch/arm/isa/insts/fp.isa:40-175]()

### AArch64 SIMD (NEON)
AArch64 SIMD instructions use helper functions like `threeEqualRegInstX` to generate execution code that iterates over vector elements. These functions are defined in `neon64.isa` and handle various SIMD operations, including element-wise processing, pairwise operations, and scalar operations.

```cpp
// From src/arch/arm/isa/insts/neon64.isa:146-155
            eWalkCode += '''
        for (unsigned i = 0; i < eCount; i++) {
            %(scalarCheck)s
            Element srcElem1 = letoh(srcReg1.elements[i]);
            Element srcElem2 = letoh(srcReg2.elements[%(src2Index)s]);
            Element destElem;
            %(readDest)s
            %(op)s
            destReg.elements[i] = htole(destElem);
        }
        ''' % { "op" : op, "readDest" : readDestCode,
                "scalarCheck" : scalarCheck if scalar else "",
                "src2Index" : "imm" if byElem else "i" }
```
Sources: [src/arch/arm/isa/insts/neon64.isa:53-175]()

## System Register Access Decoding

Access to system registers (MSR/MRS in AArch64, MCR/MRC in AArch32) involves mapping instruction bitfields to a `MiscRegIndex`.

### MCR/MRC Decoding (CP14/CP15)
The decoder extracts `crn`, `opc1`, `crm`, and `opc2` to identify the register.
- **CP14**: Handled by `decodeMcrMrc14` [src/arch/arm/isa/formats/misc.isa:154-183]()
- **CP15**: Handled by `decodeMcrMrc15` (system control)

The `ArmMsrMrs` format handles MRS/MSR instructions for CPSR/SPSR and banked registers [src/arch/arm/isa/formats/misc.isa:92-146]().

### Exception and Fault Generation
Instructions like `SVC`, `HVC`, and `SMC` are decoded into classes that generate faults upon execution. The decoding logic includes checks for fine-grained traps (FGT) and privilege levels. For example, `SVC` (Supervisor Call) can result in a `HypervisorTrap` if FGT is enabled and certain conditions are met, or a `SupervisorCall` fault otherwise [src/arch/arm/isa/insts/misc.isa:40-60](). Similarly, `HLT` (Halt) instructions are treated as undefined if not handled as semihosting calls [src/arch/arm/isa/insts/misc.isa:74-86]().

```cpp
// From src/arch/arm/isa/insts/misc.isa:40-60
    svcCode = '''
    ThreadContext *tc = xc->tcBase();

    if (fgtEnabled(tc) && currEL(tc) == EL0 && !ELIsInHost(tc, EL0) &&
        ELIs64(tc, EL1) && static_cast<HFGITR>(
            tc->readMiscReg(MISCREG_HFGITR_EL2)).svcEL0) {
        return std::make_shared<HypervisorTrap>(
            machInst, imm, ExceptionClass::SVC);
    }

    bool have_semi = ArmSystem::haveSemihosting(tc);
    if (have_semi && Thumb && imm == ArmSemihosting::T32Imm) {
        // Enable gem5 extensions since we can't distinguish in thumb.
        ArmSystem::callSemihosting32(tc, true);
    } else if (have_semi && imm == ArmSemihosting::A32Imm) {
        ArmSystem::callSemihosting32(tc);
    } else if (have_semi && imm == ArmSemihosting::Gem5Imm) {
        ArmSystem::callSemihosting32(tc, true);
    } else {
        fault = std::make_shared<SupervisorCall>(machInst, imm);
    }
    '''
```
Sources: [src/arch/arm/isa/insts/misc.isa:40-69](), [src/arch/arm/isa/formats/misc.isa:92-183]()

## Macromem Instructions

Macromemory instructions (e.g., `LDM`, `STM`) are handled by the `ArmMacroMem` format [src/arch/arm/isa/formats/macromem.isa](). These instructions perform multiple memory accesses and are often decomposed into micro-operations or handled by specialized instruction classes. The `AddrMode2` format also handles various load/store operations with different addressing modes [src/arch/arm/isa/formats/mem.isa:41-104]().

## Instruction Class Generation

The `.isa` files define instruction classes and their properties. For example, `ArmInstObjParams` is used to define instruction objects with specific execution code, predicate tests, and instruction flags (e.g., `IsSyscall`, `IsNonSpeculative`). This is evident in `misc.isa` for instructions like `SVC` and `HLT` [src/arch/arm/isa/insts/misc.isa:63-97]().

```mermaid
graph TD
    ISA_Definition["src/arch/arm/isa/*.isa"] --> Code_Generation["SCons Build System"]
    Code_Generation --> Cpp_Header["Generated .hh files (e.g., insts/arm/insts.hh)"]
    Code_Generation --> Cpp_Source["Generated .cc files (e.g., insts/arm/insts.cc)"]

    subgraph "Instruction Object Parameters"
        ArmInstObjParams["ArmInstObjParams (Python class)"]
        svcIop["svcIop (SVC instruction)"]
        hltIop["hltIop (HLT instruction)"]
    end

    ArmInstObjParams --> svcIop
    ArmInstObjParams --> hltIop

    svcIop -- "Defines" --> Svc_Class["Svc (C++ class)"]
    hltIop -- "Defines" --> Hlt_Class["Hlt (C++ class)"]

    Cpp_Header --> Svc_Class
    Cpp_Header --> Hlt_Class
    Cpp_Source --> Svc_Class
    Cpp_Source --> Hlt_Class

    Svc_Class -- "Inherits from" --> ArmStaticInst["ArmISA::ArmStaticInst"]
    Hlt_Class -- "Inherits from" --> ArmStaticInst

    ArmStaticInst -- "Inherits from" --> StaticInst["StaticInst"]
```
Sources: [src/arch/arm/isa/insts/misc.isa:63-97](), [src/arch/arm/isa/formats/macromem.isa](), [src/arch/arm/isa/formats/mem.isa:41-104]()

## Summary of Key Decoder Files

| File Path | Role |
|-----------|------|
| `src/arch/arm/decoder.cc` | Main C++ entry point for the decoder [src/arch/arm/decoder.cc:1-50]() |
| `src/arch/arm/isa/decoder/arm.isa` | Hierarchical decode tree for AArch32 ARM [src/arch/arm/isa/decoder/arm.isa:51-134]() |
| `src/arch/arm/isa/decoder/thumb.isa` | Hierarchical decode tree for Thumb [src/arch/arm/isa/decoder/thumb.isa:41-155]() |
| `src/arch/arm/isa/insts/neon64.isa` | AArch64 SIMD instruction generation [src/arch/arm/isa/insts/neon64.isa:1-200]() |
| `src/arch/arm/isa/operands.isa` | Definitions of register and immediate operands [src/arch/arm/isa/operands.isa:1-180]() |

Sources: [src/arch/arm/isa/decoder/arm.isa:1-134](), [src/arch/arm/isa/decoder/thumb.isa:1-155](), [src/arch/arm/isa/insts/neon64.isa:1-200]()

---

