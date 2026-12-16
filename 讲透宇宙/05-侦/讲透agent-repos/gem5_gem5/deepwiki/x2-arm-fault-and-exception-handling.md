<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page ARM Fault and Exception Handling · fetched 2026-11-19 -->

# ARM Fault and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/faults.cc](src/arch/arm/faults.cc)
- [src/arch/arm/faults.hh](src/arch/arm/faults.hh)
- [src/arch/arm/insts/pred_inst.cc](src/arch/arm/insts/pred_inst.cc)
- [src/arch/arm/insts/pred_inst.hh](src/arch/arm/insts/pred_inst.hh)
- [src/arch/arm/insts/pseudo.cc](src/arch/arm/insts/pseudo.cc)
- [src/arch/arm/insts/pseudo.hh](src/arch/arm/insts/pseudo.hh)
- [src/arch/arm/insts/static_inst.cc](src/arch/arm/insts/static_inst.cc)
- [src/arch/arm/insts/static_inst.hh](src/arch/arm/insts/static_inst.hh)
- [src/arch/arm/isa/bitfields.isa](src/arch/arm/isa/bitfields.isa)
- [src/arch/arm/isa/decoder/decoder.isa](src/arch/arm/isa/decoder/decoder.isa)
- [src/arch/arm/isa/formats/pred.isa](src/arch/arm/isa/formats/pred.isa)
- [src/arch/arm/isa/formats/pseudo.isa](src/arch/arm/isa/formats/pseudo.isa)
- [src/arch/arm/self_debug.cc](src/arch/arm/self_debug.cc)
- [src/arch/arm/self_debug.hh](src/arch/arm/self_debug.hh)
- [src/arch/arm/types.hh](src/arch/arm/types.hh)
- [src/arch/arm/utility.cc](src/arch/arm/utility.cc)
- [src/arch/arm/utility.hh](src/arch/arm/utility.hh)
- [src/arch/generic/debugfaults.hh](src/arch/generic/debugfaults.hh)
- [src/arch/mips/utility.cc](src/arch/mips/utility.cc)
- [src/arch/mips/utility.hh](src/arch/mips/utility.hh)
- [src/arch/power/faults.cc](src/arch/power/faults.cc)
- [src/arch/sparc/faults.cc](src/arch/sparc/faults.cc)
- [src/arch/sparc/faults.hh](src/arch/sparc/faults.hh)
- [src/arch/sparc/insts/branch.cc](src/arch/sparc/insts/branch.cc)
- [src/arch/x86/insts/badmicroop.cc](src/arch/x86/insts/badmicroop.cc)
- [src/arch/x86/insts/badmicroop.hh](src/arch/x86/insts/badmicroop.hh)
- [src/arch/x86/insts/microdebug.hh](src/arch/x86/insts/microdebug.hh)
- [src/arch/x86/utility.cc](src/arch/x86/utility.cc)
- [src/arch/x86/utility.hh](src/arch/x86/utility.hh)
- [src/cpu/profile.cc](src/cpu/profile.cc)
- [src/cpu/profile.hh](src/cpu/profile.hh)
- [src/sim/faults.cc](src/sim/faults.cc)
- [src/sim/faults.hh](src/sim/faults.hh)

</details>



## Purpose and Scope

This document details the ARM fault and exception handling implementation in gem5, covering the fault class hierarchy, exception routing mechanisms, syndrome generation, vector address calculation, and debug system integration. The implementation supports both AArch32 and AArch64 execution states across multiple exception levels (EL0-EL3).

Related documentation: For ARM system registers and ISA structure, see page 6.1.1. For ARM TLB and MMU details, see page 6.1.4. For instruction decoding that generates faults, see page 6.1.2.

## Fault Handling System Architecture

The ARM fault handling system implements the ARMv8 exception model through a class hierarchy rooted at `ArmFault`. The system processes faults through three phases: fault creation, state update via `update()`, and exception entry via `invoke()`. Exception routing considers hypervisor and secure monitor trapping, with final delivery to the appropriate exception level.

### High-Level Fault Processing Flow

```mermaid
graph TB
    subgraph "Fault Sources"
        InstExec["Instruction Execution<br/>(UndefinedInstruction)"]
        MemAccess["Memory Access<br/>(PrefetchAbort, DataAbort)"]
        SysCall["System Calls<br/>(SupervisorCall, HypervisorCall)"]
        AsyncInt["Async Interrupts<br/>(Interrupt, FastInterrupt)"]
        DebugEvt["Debug Events<br/>(HardwareBreakpoint, Watchpoint)"]
    end
    
    subgraph "Fault Classes"
        ArmFault["ArmFault base class"]
        ArmFaultVals["ArmFaultVals<T> template"]
        AbortFault["AbortFault<T> for memory faults"]
    end
    
    subgraph "Processing Steps"
        UpdatePhase["update()<br/>Determine fromEL, toEL, from64, to64"]
        RouteCheck["routeToMonitor()?<br/>routeToHyp()?"]
        InvokePhase["invoke()<br/>invoke32() or invoke64()"]
    end
    
    subgraph "State Changes"
        SaveState["Save CPSR/PSTATE to SPSR"]
        SetSyndrome["setSyndrome() to ESR"]
        CalcVector["getVector() or getVector64()"]
        UpdatePC["Set PC to exception vector"]
    end
    
    InstExec --> ArmFault
    MemAccess --> AbortFault
    SysCall --> ArmFaultVals
    AsyncInt --> ArmFaultVals
    DebugEvt --> ArmFaultVals
    
    ArmFault --> UpdatePhase
    AbortFault --> UpdatePhase
    ArmFaultVals --> UpdatePhase
    
    UpdatePhase --> RouteCheck
    RouteCheck --> InvokePhase
    InvokePhase --> SaveState
    SaveState --> SetSyndrome
    SetSyndrome --> CalcVector
    CalcVector --> UpdatePC
```

Sources: [src/arch/arm/faults.hh:64-121](), [src/arch/arm/faults.hh:255-306](), [src/arch/arm/faults.cc:412-459](), [src/arch/arm/faults.cc:462-486]()

## Abort Fault Source Encoding

Memory abort faults (`PrefetchAbort` and `DataAbort`) encode their source using fault status codes. The encoding differs based on the translation table format: short descriptor (VMSA), long descriptor (LPAE), or AArch64. The `AbortFault<T>::update()` method determines the appropriate encoding format and populates the FSR.

### Fault Source Encoding Arrays

gem5 maintains three static arrays for mapping generic fault sources to architecture-specific FSR encodings:

```mermaid
graph LR
    GenericSource["ArmFault::FaultSource enum<br/>(AlignmentFault, TranslationLL, PermissionLL, etc.)"]
    
    ShortDesc["ArmFault::shortDescFaultSources[]<br/>AArch32 short descriptor format"]
    LongDesc["ArmFault::longDescFaultSources[]<br/>AArch32 LPAE format"]
    AArch64Src["ArmFault::aarch64FaultSources[]<br/>AArch64 format"]
    
    GetFSR["getFsr(tc)<br/>Returns FSR with encoded status"]
    
    GenericSource --> ShortDesc
    GenericSource --> LongDesc
    GenericSource --> AArch64Src
    
    ShortDesc --> GetFSR
    LongDesc --> GetFSR
    AArch64Src --> GetFSR
```

### Common Fault Sources

| Fault Source | Short Desc | Long Desc | AArch64 | Description |
|--------------|------------|-----------|---------|-------------|
| `AlignmentFault` | 0x01 | 0x21 | 0x21 | Address alignment fault |
| `TranslationLL` | 0x05 (L1) | 0x05 (L1) | 0x04 (L0) | Translation fault at level LL |
| `AccessFlagLL` | 0x03 (L1) | 0x09 (L1) | 0x08 (L0) | Access flag fault at level LL |
| `PermissionLL` | 0x0d (L1) | 0x0d (L1) | 0x0c (L0) | Permission fault at level LL |
| `SynchronousExternalAbort` | 0x08 | 0x10 | 0x10 | External abort on memory access |
| `DebugEvent` | 0x02 | 0x22 | 0x22 | Watchpoint debug event |

Sources: [src/arch/arm/faults.hh:125-130](), [src/arch/arm/faults.cc:66-105](), [src/arch/arm/faults.cc:111-150](), [src/arch/arm/faults.cc:156-195]()

## Debug Exception Integration

The debug system generates faults through hardware breakpoints, watchpoints, software breakpoints, and single-step exceptions. The `SelfDebug` class coordinates debug event detection and fault triggering, integrating with the fault handling system via `PrefetchAbort` (breakpoints) and `DataAbort` (watchpoints).

### Debug Fault Generation Flow

```mermaid
graph TD
    MMUCheck["MMU::translateTiming() or<br/>MMU::translateFunctional()"]
    SelfDebugTest["SelfDebug::testDebug(tc, req, mode)"]
    
    CheckMode["mode == Execute?"]
    TestBP["SelfDebug::testBreakPoints(tc, vaddr)"]
    TestWP["SelfDebug::testWatchPoints(tc, vaddr, write, ...)"]
    
    BPMatch["BrkPoint::isActive(pc) &&<br/>BrkPoint::isEnabled(tc, el, ...)"]
    WPMatch["WatchPoint::test(tc, vaddr, el, write, ...)"]
    
    TriggerBP["SelfDebug::triggerException(tc, vaddr)<br/>Returns PrefetchAbort with<br/>DebugEvent source, BRKPOINT type"]
    TriggerWP["SelfDebug::triggerWatchpointException(tc, vaddr, write, cm)<br/>Returns DataAbort with<br/>DebugEvent source, WPOINT_CM/NOCM type"]
    
    ReturnFault["Return Fault"]
    
    MMUCheck --> SelfDebugTest
    SelfDebugTest --> CheckMode
    CheckMode -->|"Yes"| TestBP
    CheckMode -->|"No"| TestWP
    
    TestBP --> BPMatch
    TestWP --> WPMatch
    
    BPMatch -->|"Match"| TriggerBP
    WPMatch -->|"Match"| TriggerWP
    
    TriggerBP --> ReturnFault
    TriggerWP --> ReturnFault
```

### Debug Fault Types

| Fault Class | Exception Class | Debug Type | FSR Source |
|-------------|----------------|------------|------------|
| `HardwareBreakpoint` | `HW_BREAKPOINT` (0x30) | AArch64 only | Not FSR-based (uses ESR) |
| `Watchpoint` | `WATCHPOINT` (0x34) | AArch64 only | Not FSR-based (uses ESR) |
| `SoftwareStepFault` | `SOFTWARE_STEP` (0x32) | AArch64 only | Not FSR-based |
| `PrefetchAbort` | `PREFETCH_ABORT_*` | `ArmFault::BRKPOINT` | `DebugEvent` (0x02/0x22) |
| `DataAbort` | `DATA_ABORT_*` | `ArmFault::WPOINT_CM` / `WPOINT_NOCM` | `DebugEvent` (0x02/0x22) |

Note: `SoftwareBreakpoint` is not explicitly listed in the provided `SelfDebug` code, but it is an architectural debug event. The `SelfDebug` class handles `HardwareBreakpoint` and `Watchpoint` by triggering `PrefetchAbort` and `DataAbort` respectively, with the `DebugEvent` fault source. The `ArmFault::DebugType` enum [src/arch/arm/faults.hh:153-159]() distinguishes between breakpoint and watchpoint debug events.

Sources: [src/arch/arm/self_debug.cc:50-71](), [src/arch/arm/self_debug.cc:73-104](), [src/arch/arm/self_debug.cc:107-118](), [src/arch/arm/self_debug.cc:120-154](), [src/arch/arm/faults.hh:153-159]()

## Fault Class Hierarchy

The fault hierarchy uses the Curiously Recurring Template Pattern (CRTP) through `ArmFaultVals<T>` to provide static polymorphism for fault-specific behavior. The `AbortFault<T>` template adds memory access fault functionality including FSR (Fault Status Register) encoding and FAR (Fault Address Register) updates.

### Fault Class Structure

```mermaid
graph TB
    FaultBase["FaultBase<br/>(sim/faults.hh)"]
    ArmFault["ArmFault<br/>Base class with invoke(), update()"]
    ArmFaultVals["ArmFaultVals<T><br/>CRTP template with FaultVals"]
    AbortFault["AbortFault<T><br/>Memory fault template"]
    
    Reset["Reset"]
    UndefinedInstruction["UndefinedInstruction<br/>EC: UNKNOWN/ILLEGAL_INST"]
    SupervisorCall["SupervisorCall<br/>EC: SVC/SVC_64"]
    SecureMonitorCall["SecureMonitorCall<br/>EC: SMC_64"]
    HypervisorCall["HypervisorCall<br/>EC: HVC/HVC_64"]
    
    PrefetchAbort["PrefetchAbort<br/>EC: PREFETCH_ABORT_*"]
    DataAbort["DataAbort<br/>EC: DATA_ABORT_*"]
    
    Interrupt["Interrupt<br/>IRQ"]
    FastInterrupt["FastInterrupt<br/>FIQ"]
    SystemError["SystemError<br/>SError"]
    
    HardwareBreakpoint["HardwareBreakpoint<br/>EC: HW_BREAKPOINT"]
    Watchpoint["Watchpoint<br/>EC: WATCHPOINT"]
    SoftwareBreakpoint["SoftwareBreakpoint<br/>EC: SOFTWARE_BREAKPOINT"]
    SoftwareStepFault["SoftwareStepFault<br/>EC: SOFTWARE_STEP"]
    
    FaultBase --> ArmFault
    ArmFault --> ArmFaultVals
    
    ArmFaultVals --> Reset
    ArmFaultVals --> UndefinedInstruction
    ArmFaultVals --> SupervisorCall
    ArmFaultVals --> SecureMonitorCall
    ArmFaultVals --> HypervisorCall
    ArmFaultVals --> Interrupt
    ArmFaultVals --> FastInterrupt
    ArmFaultVals --> SystemError
    ArmFaultVals --> HardwareBreakpoint
    ArmFaultVals --> Watchpoint
    ArmFaultVals --> SoftwareBreakpoint
    ArmFaultVals --> SoftwareStepFault
    
    ArmFaultVals --> AbortFault
    AbortFault --> PrefetchAbort
    AbortFault --> DataAbort
```

Sources: [src/arch/arm/faults.hh:64-253](), [src/arch/arm/faults.hh:255-306](), [src/arch/arm/faults.hh:460-511]()

## Exception Routing and Target Selection

The `ArmFault::update()` method determines exception routing by checking trap configuration registers. The process evaluates routing to EL3 (Secure Monitor) first, then EL2 (Hypervisor), and finally falls back to the fault's default target mode. The routing ensures exceptions never target a lower privilege level than the source.

### Exception Routing Decision Flow

```mermaid
graph TD
    UpdateCall["ArmFault::update(tc) called"]
    ReadCPSR["Read MISCREG_CPSR to determine fromMode, fromEL, from64"]
    
    CheckMon["ArmSystem::haveEL(tc, EL3) &&<br/>routeToMonitor(tc)?"]
    CheckHyp["ArmSystem::haveEL(tc, EL2) &&<br/>routeToHyp(tc)?"]
    DefaultMode["Use nextMode from FaultVals"]
    
    SetMon["toMode = MODE_MON<br/>toEL = EL3"]
    SetHyp["toMode = MODE_HYP<br/>toEL = EL2<br/>hypRouted = true"]
    SetDefault["toMode = nextMode<br/>toEL = opModeToEL(toMode)"]
    
    CheckPAN["Check FEAT_PAN<br/>Set span flag"]
    EnforceLower["if (fromEL > toEL)<br/>    toEL = fromEL"]
    SetTo64["to64 = ELIs64(tc, toEL)"]
    
    UpdateCall --> ReadCPSR
    ReadCPSR --> CheckMon
    CheckMon -->|"Yes"| SetMon
    CheckMon -->|"No"| CheckHyp
    CheckHyp -->|"Yes"| SetHyp
    CheckHyp -->|"No"| DefaultMode
    DefaultMode --> SetDefault
    
    SetMon --> CheckPAN
    SetHyp --> CheckPAN
    SetDefault --> CheckPAN
    CheckPAN --> EnforceLower
    EnforceLower --> SetTo64
```

Sources: [src/arch/arm/faults.cc:412-459](), [src/arch/arm/utility.cc:116-124](), [src/arch/arm/utility.cc:134-138]()

## Exception Invocation and State Transition

The `ArmFault::invoke()` method orchestrates the exception entry by calling either `invoke32()` or `invoke64()` based on the `to64` flag. Before invocation, if transitioning between AArch32 and AArch64, vector registers are synchronized.

### AArch64 Exception Entry (`invoke64()`)

The `invoke64()` function performs the following steps:
1.  **Determine Target Registers**: Identifies `ELR_EL<toEL>` and `SPSR_EL<toEL>` based on target EL [src/arch/arm/faults.cc:617-640]().
2.  **Save State**: Saves the current `CPSR` (PSTATE) into the identified `SPSR_EL<x>` [src/arch/arm/faults.cc:644-672]().
3.  **Set Return Address**: Writes the return address (PC + offset) to `ELR_EL<x>` [src/arch/arm/faults.cc:674-679]().
4.  **Update PSTATE**: Configures the new PSTATE (CPSR) for the target EL, including masking interrupts and setting the target stack pointer [src/arch/arm/faults.cc:685-699]().
5.  **Syndrome and PC**: Sets the `ESR_EL<x>` via `setSyndrome()` and updates the PC to the exception vector obtained from `getVector64()` [src/arch/arm/faults.cc:701-709]().

### AArch32 Exception Entry (`invoke32()`)

The `invoke32()` function handles legacy mode transitions:
1.  **Saved PSR**: Copies `CPSR` to `SPSR_<mode>` [src/arch/arm/faults.cc:558-560]().
2.  **Mode Change**: Updates `CPSR.mode` to the target mode [src/arch/arm/faults.cc:509-511]().
3.  **Return Address**: Updates `LR` or `ELR_HYP` depending on whether the fault is routed to Hyp mode [src/arch/arm/faults.cc:551-556]().
4.  **Vector Calculation**: Uses `getVector()` to find the AArch32 vector address, accounting for high vectors (0xFFFF0000) or VBAR [src/arch/arm/faults.cc:569-575]().

Sources: [src/arch/arm/faults.cc:488-613](), [src/arch/arm/faults.cc:615-709](), [src/arch/arm/faults.cc:922-966]()

## Exception Syndrome Register (ESR) Generation

The `setSyndrome()` method populates the Exception Syndrome Register (ESR_EL<x>) with fault details. The syndrome consists of an exception class (EC), instruction length (IL), and instruction-specific syndrome (ISS).

### Exception Class (EC) Mapping

The `ExceptionClass` enum provides the architectural EC values:

| Exception Class | Value | Used By Faults |
|-----------------|-------|----------------|
| `UNKNOWN` | 0x00 | Most faults with no specific EC |
| `SVC_64` | 0x15 | `SupervisorCall` in AArch64 |
| `PREFETCH_ABORT_CURR_EL` | 0x21 | `PrefetchAbort` from same EL |
| `DATA_ABORT_CURR_EL` | 0x25 | `DataAbort` from same EL |
| `HW_BREAKPOINT` | 0x30 | `HardwareBreakpoint` |
| `WATCHPOINT` | 0x34 | `Watchpoint` |

Sources: [src/arch/arm/types.hh:337-390](), [src/arch/arm/faults.cc:382-410](), [src/arch/arm/faults.cc:800-827]()

## Vector Address Calculation

### AArch64 Vector Selection (`getVector64`)

The `getVector64` function calculates the vector address using the base address in `VBAR_EL<x>` and an offset determined by the source EL and execution state:

| Source State | Offset | Description |
|--------------|--------|-------------|
| Current EL with SP_EL0 | 0x000 | Synchronous exception |
| Current EL with SP_ELx | 0x200 | Synchronous exception |
| Lower EL (AArch64) | 0x400 | Synchronous exception |
| Lower EL (AArch32) | 0x600 | Synchronous exception |

Offsets for IRQ (0x80), FIQ (0x100), and SError (0x180) are added to these base offsets [src/arch/arm/faults.cc:343-364]().

Sources: [src/arch/arm/faults.cc:343-364](), [src/arch/arm/faults.cc:311-341]()

---

