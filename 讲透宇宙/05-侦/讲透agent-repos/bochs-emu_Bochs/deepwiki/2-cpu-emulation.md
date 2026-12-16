<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 2 CPU Emulation · fetched 2026-11-19 -->

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/bit.cc](bochs/cpu/bit.cc)
- [bochs/cpu/cpu.h](bochs/cpu/cpu.h)

</details>



This page provides an overview of the CPU emulation architecture in Bochs, focusing on the central `BX_CPU_C` class and its responsibilities. The CPU emulation is one of the core components of the Bochs x86 emulator, responsible for executing instructions and maintaining the processor state.

For information about specific CPU features like memory management and paging, see [CPU Core and Registers](#2.1) and [Memory Management and Paging](#2.3). For instruction execution details, see [Instruction Decoding and Execution](#2.2).

## CPU Architecture Overview

The Bochs CPU emulator implements a complete x86 processor with support for various CPU modes and features. The emulation is centered around the `BX_CPU_C` class, which maintains the processor state and handles instruction execution.

```mermaid
graph TD
    subgraph "CPU Core Components"
        CPU["BX_CPU_C Class<br/>Main CPU Implementation"]
        REGS["General Registers<br/>gen_reg[]"]
        FLAGS["EFLAGS Register<br/>eflags, oszapc"]
        SEG["Segment Registers<br/>sregs[]"]
        CR["Control Registers<br/>cr0, cr2, cr3, cr4"]
        MSR["Model-Specific Registers<br/>msr"]
    end

    subgraph "Execution Pipeline"
        FETCH["Instruction Fetch<br/>fetchDecode32/64"]
        DECODE["Instruction Decode<br/>bxInstruction_c"]
        EXEC["Instruction Execute<br/>CPU Functions"]
        NEXT["Next Instruction<br/>BX_NEXT_INSTR"]
    end

    subgraph "Memory Interface"
        TLB["Translation Lookaside Buffer<br/>DTLB, ITLB"]
        ICACHE["Instruction Cache<br/>iCache"]
        ADDR_XLAT["Address Translation<br/>address_xlation"]
    end

    CPU --> REGS
    CPU --> FLAGS
    CPU --> SEG
    CPU --> CR
    CPU --> MSR
    
    CPU --> FETCH
    FETCH --> DECODE
    DECODE --> EXEC
    EXEC --> NEXT
    NEXT --> FETCH
    
    CPU --> TLB
    CPU --> ICACHE
    CPU --> ADDR_XLAT
```

Sources: [bochs/cpu/cpu.h:394-396], [bochs/cpu/cpu.h:920-935], [bochs/cpu/cpu.h:944-947], [bochs/cpu/cpu.h:974-980], [bochs/cpu/cpu.h:989-1002]

## CPU State Management

The `BX_CPU_C` class maintains the complete state of the CPU, including registers, flags, and various control structures. This state is used during instruction execution and is updated as instructions are processed.

### Register Organization

The CPU registers are organized into several categories:

| Register Type | Description | Implementation |
|---------------|-------------|----------------|
| General Purpose | RAX, RBX, RCX, RDX, RSP, RBP, RSI, RDI, R8-R15 | `gen_reg[]` array |
| Segment | CS, DS, ES, FS, GS, SS | `sregs[]` array |
| System | GDTR, IDTR, LDTR, TR | `gdtr`, `idtr`, `ldtr`, `tr` |
| Control | CR0, CR2, CR3, CR4 | `cr0`, `cr2`, `cr3`, `cr4` |
| Debug | DR0-DR7 | `dr[]` array, `dr6`, `dr7` |
| EFLAGS | Status and control flags | `eflags` and `oszapc` |
| MSRs | Model-specific registers | `msr` structure |
| FPU/SIMD | x87 FPU, MMX, SSE, AVX registers | `the_i387`, `vmm[]` array |

Sources: [bochs/cpu/cpu.h:920-935], [bochs/cpu/cpu.h:974-980], [bochs/cpu/cpu.h:982-986], [bochs/cpu/cpu.h:989-1002], [bochs/cpu/cpu.h:1057-1082]

### CPU Modes

Bochs supports all x86 CPU operating modes:

```mermaid
graph LR
    subgraph "CPU Modes"
        REAL["Real Mode<br/>BX_MODE_IA32_REAL"]
        V8086["Virtual 8086 Mode<br/>BX_MODE_IA32_V8086"]
        PROT["Protected Mode<br/>BX_MODE_IA32_PROTECTED"]
        COMPAT["Long Compatibility Mode<br/>BX_MODE_LONG_COMPAT"]
        LONG64["Long 64-bit Mode<br/>BX_MODE_LONG_64"]
    end

    REAL -- "CR0.PE=1<br/>EFLAGS.VM=1" --> V8086
    REAL -- "CR0.PE=1<br/>EFLAGS.VM=0" --> PROT
    PROT -- "EFER.LMA=1<br/>CS.L=0" --> COMPAT
    PROT -- "EFER.LMA=1<br/>CS.L=1" --> LONG64
```

Sources: [bochs/cpu/cpu.h:361-367], [bochs/cpu/cpu.h:1223-1224]

## Instruction Execution Pipeline

The CPU emulation follows a fetch-decode-execute cycle for instruction processing:

```mermaid
flowchart TD
    START["CPU Loop Start"] --> FETCH["Fetch Instruction<br/>From Memory"]
    FETCH --> DECODE["Decode Instruction<br/>bxInstruction_c"]
    DECODE --> EXECUTE["Execute Instruction<br/>Call Handler Function"]
    EXECUTE --> NEXT["BX_NEXT_INSTR<br/>Advance to Next Instruction"]
    NEXT --> CHECK["Check for Events<br/>Interrupts, Exceptions"]
    CHECK -- "No Events" --> FETCH
    CHECK -- "Event Pending" --> HANDLE["Handle Event<br/>Interrupt/Exception"]
    HANDLE --> FETCH
```

Sources: [bochs/cpu/cpu.h:1264-1277], [bochs/cpu/cpu.h:1327-1341]

### Instruction Fetch and Decode

The CPU fetches instructions from memory using the current instruction pointer (EIP/RIP) and decodes them into an internal representation (`bxInstruction_c`). The instruction cache (`iCache`) helps improve performance by caching recently decoded instructions.

Key components involved in instruction fetch and decode:

1. **Instruction Pointer**: Tracks the current execution position (EIP/RIP)
2. **Instruction Cache**: Caches decoded instructions to avoid repeated decoding
3. **Page Translation**: Converts linear addresses to physical addresses
4. **Instruction Decoder**: Parses x86 instruction bytes into executable form

Sources: [bochs/cpu/cpu.h:1264-1267], [bochs/cpu/cpu.h:1327-1341]

### Instruction Execution

Once an instruction is decoded, the CPU executes it by calling the appropriate handler function. These functions are implemented as methods of the `BX_CPU_C` class and are responsible for:

1. Reading operands from registers or memory
2. Performing the operation
3. Writing results back to registers or memory
4. Updating flags
5. Advancing to the next instruction

The CPU supports a wide range of instructions, from basic arithmetic and logic operations to complex system management instructions.

Sources: [bochs/cpu/cpu.h:1430-2116]

## Memory Access and Address Translation

The CPU emulation includes mechanisms for memory access and address translation, which are crucial for implementing the x86 memory model.

```mermaid
graph TD
    subgraph "Memory Access Flow"
        LINEAR["Linear Address<br/>From Instruction"]
        TLB["TLB Lookup<br/>DTLB/ITLB"]
        PAGING["Paging Translation<br/>If TLB Miss"]
        PHYSICAL["Physical Address"]
        MEMORY["Memory Access<br/>Read/Write Data"]
    end

    LINEAR --> TLB
    TLB -- "TLB Hit" --> PHYSICAL
    TLB -- "TLB Miss" --> PAGING
    PAGING --> PHYSICAL
    PHYSICAL --> MEMORY
```

Key components for memory access:

1. **Translation Lookaside Buffers (TLBs)**: Cache for address translations
   - `DTLB`: Data TLB for data accesses
   - `ITLB`: Instruction TLB for instruction fetches

2. **Address Translation**: Converts linear addresses to physical addresses
   - Handles segmentation and paging
   - Implements protection checks

3. **Memory Interface**: Reads and writes physical memory

Sources: [bochs/cpu/cpu.h:1326-1329], [bochs/cpu/cpu.h:1343-1361]

## Exception Handling

The CPU emulation implements the x86 exception model, which includes various types of exceptions such as faults, traps, and aborts.

```mermaid
graph TD
    subgraph "Exception Handling"
        DETECT["Exception Detection<br/>During Instruction Execution"]
        VECTOR["Determine Exception Vector<br/>and Error Code"]
        HANDLER["Invoke Exception Handler<br/>Based on IDT Entry"]
        RESUME["Resume Execution<br/>At Handler or Next Instruction"]
    end

    DETECT --> VECTOR
    VECTOR --> HANDLER
    HANDLER --> RESUME
```

Common exception types:

| Exception | Vector | Type | Description |
|-----------|--------|------|-------------|
| Divide Error | 0 | Fault | Division by zero |
| Debug | 1 | Fault/Trap | Debugging exception |
| Breakpoint | 3 | Trap | INT3 instruction |
| Overflow | 4 | Trap | INTO instruction |
| BOUND Range | 5 | Fault | BOUND instruction |
| Invalid Opcode | 6 | Fault | Undefined opcode |
| Device Not Available | 7 | Fault | FPU not available |
| Double Fault | 8 | Abort | Second exception during handler |
| Page Fault | 14 | Fault | Page not present or protection violation |

Sources: [bochs/cpu/cpu.h:322-342], [bochs/cpu/cpu.h:355-358]

## CPU Features and Extensions

The Bochs CPU emulation supports various CPU features and extensions, which can be enabled or disabled based on the configured CPU level.

```mermaid
graph TD
    subgraph "CPU Features"
        BASE["Base x86 Features<br/>Basic Instructions"]
        FPU["Floating Point Unit<br/>x87 Instructions"]
        MMX["MMX Technology<br/>SIMD Integer"]
        SSE["SSE Extensions<br/>SIMD Floating Point"]
        AVX["AVX Extensions<br/>256/512-bit SIMD"]
        VIRT["Virtualization<br/>VMX/SVM"]
    end

    BASE --> FPU
    FPU --> MMX
    MMX --> SSE
    SSE --> AVX
    BASE --> VIRT
```

Feature support is tracked using bitmasks:

```
ia_extensions_bitmask[]: Tracks supported ISA extensions
vmx_extensions_bitmask: Tracks supported VMX features
svm_extensions_bitmask: Tracks supported SVM features
```

The CPU state includes flags to track which features are currently enabled:

```
cpu_state_use_ok: Format of BX_FETCH_MODE_*
```

Methods to check and set feature availability:

```
set_fpu_mmx_ok() / get_fpu_mmx_ok(): FPU/MMX availability
set_sse_ok() / get_sse_ok(): SSE availability
set_avx_ok() / get_avx_ok(): AVX availability
```

Sources: [bochs/cpu/cpu.h:902-918], [bochs/cpu/cpu.h:1229-1253]

## Event Handling

The CPU emulation includes an event system for handling asynchronous events such as interrupts, exceptions, and other special conditions.

```mermaid
flowchart TD
    subgraph "Event System"
        PENDING["Pending Events<br/>pending_event"]
        MASK["Event Mask<br/>event_mask"]
        ASYNC["Async Event Flag<br/>async_event"]
        CHECK["Check Events<br/>Between Instructions"]
    end

    PENDING --> CHECK
    MASK --> CHECK
    CHECK -- "Unmasked Event" --> HANDLE["Handle Event<br/>Interrupt/Exception"]
    CHECK -- "No Unmasked Events" --> NEXT["Continue Execution"]
```

Event types include:

- Hardware interrupts (NMI, INTR)
- Software interrupts (INT n)
- Exceptions (faults, traps, aborts)
- Special events (SMI, INIT)
- Virtualization events (VMX/SVM)

Methods for event handling:

```
signal_event(): Mark an event as pending
clear_event(): Clear a pending event
mask_event(): Mask an event type
unmask_event(): Unmask an event type
is_pending(): Check if an event is pending
```

Sources: [bochs/cpu/cpu.h:1168-1218]

## Multi-Processor Support

Bochs supports multi-processor emulation through the SMP configuration option. When SMP is enabled, multiple CPU instances are created and managed.

```mermaid
graph TD
    subgraph "SMP Architecture"
        CPUS["CPU Array<br/>bx_cpu_array"]
        CPU0["CPU 0<br/>BX_CPU(0)"]
        CPU1["CPU 1<br/>BX_CPU(1)"]
        CPUn["CPU n<br/>BX_CPU(n)"]
        APIC["Local APIC<br/>Per CPU"]
    end

    CPUS --> CPU0
    CPUS --> CPU1
    CPUS --> CPUn
    CPU0 --> APIC
    CPU1 --> APIC
    CPUn --> APIC
```

In SMP mode:
- Each CPU has a unique ID (`bx_cpuid`)
- CPUs communicate through APIC mechanisms
- Each CPU runs independently with its own state

Sources: [bochs/cpu/cpu.h:202-206], [bochs/cpu/cpu.h:466-470]

## Debugging Support

The CPU emulation includes extensive debugging facilities to aid in development and troubleshooting.

```mermaid
graph TD
    subgraph "Debugging Facilities"
        BREAK["Breakpoints<br/>break_point"]
        TRACE["Instruction Tracing<br/>trace, trace_reg, trace_mem"]
        WATCH["Memory Watchpoints<br/>watchpoint"]
        GUARD["Guard Points<br/>guard_found"]
    end

    BREAK --> HANDLE["Debug Exception<br/>When Breakpoint Hit"]
    TRACE --> LOG["Generate Trace<br/>For Instructions/Memory"]
    WATCH --> NOTIFY["Notify When<br/>Memory Address Accessed"]
    GUARD --> STOP["Stop Simulation<br/>At Guard Point"]
```

Debugging features include:

- Instruction tracing
- Register tracing
- Memory access tracing
- Breakpoints
- Watchpoints
- Mode change detection

Sources: [bochs/cpu/cpu.h:859-875], [bochs/cpu/cpu.h:1288-1302]

## Summary

The CPU emulation in Bochs provides a complete implementation of the x86 architecture, supporting all CPU modes, instructions, and features. The emulation is centered around the `BX_CPU_C` class, which maintains the processor state and handles instruction execution.

Key aspects of the CPU emulation include:

1. Register and flag management
2. Instruction fetch, decode, and execution
3. Memory access and address translation
4. Exception and interrupt handling
5. Support for CPU extensions (FPU, MMX, SSE, AVX, etc.)
6. Multi-processor support
7. Debugging facilities

For more detailed information about specific aspects of the CPU emulation, refer to the related pages:
- [CPU Core and Registers](#2.1)
- [Instruction Decoding and Execution](#2.2)
- [Memory Management and Paging](#2.3)
- [Exceptions and Protected Mode](#2.4)
- [Advanced CPU Features](#2.5)

---

