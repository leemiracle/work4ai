<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 6 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AutoRemoteSyscalls.cc](src/AutoRemoteSyscalls.cc)
- [src/AutoRemoteSyscalls.h](src/AutoRemoteSyscalls.h)
- [src/ExtraRegisters.cc](src/ExtraRegisters.cc)
- [src/ExtraRegisters.h](src/ExtraRegisters.h)
- [src/PerfCounters.cc](src/PerfCounters.cc)
- [src/PerfCounters.h](src/PerfCounters.h)
- [src/PerfCounters_aarch64.h](src/PerfCounters_aarch64.h)
- [src/PerfCounters_x86.h](src/PerfCounters_x86.h)
- [src/Registers.cc](src/Registers.cc)
- [src/Registers.h](src/Registers.h)
- [src/RerunCommand.cc](src/RerunCommand.cc)
- [src/counters-test/counters.cc](src/counters-test/counters.cc)

</details>



This document covers the extended capabilities of rr beyond the core record and replay functionality. These advanced features enable more sophisticated debugging workflows, improved performance, and support for various hardware architectures. For information about the fundamental concepts of rr, see [Core Concepts](#2).

## Performance Counters

rr utilizes hardware performance counters as a fundamental mechanism for capturing and replaying program execution. These counters track events like branch instructions that allow rr to measure program progress deterministically.

```mermaid
flowchart TD
    subgraph "PerfCounters Class"
        PC["PerfCounters"]
        TS["TicksSemantics"]
        PM["Performance Monitoring"]
        TS --> |"defines"| TCB["TICKS_RETIRED_CONDITIONAL_BRANCHES"]
        TS --> |"defines"| TTB["TICKS_TAKEN_BRANCHES"]
        PC --> |"manages"| PM
        PM --> |"tracks"| HPC["Hardware Performance Counters"]
        PM --> |"handles"| HB["Hardware-specific Bugs"]
    end
    
    subgraph "Architecture Support"
        AS["Architecture Detection"]
        MA["Microarchitecture Detection"]
        AS --> |"determines"| MA
        MA --> |"configures"| PC
    end
    
    subgraph "Counter Types"
        HPC --> |"uses"| TI["Ticks Interrupt Counter"]
        HPC --> |"uses"| TM["Ticks Measure Counter"]
        HPC --> |"uses"| TX["Transaction Counter"]
    end
```

### Ticks Semantics

rr defines two different types of "ticks" for measuring program execution progress:

1. **Retired Conditional Branches** - Counts instructions that evaluate a condition and branch accordingly
2. **Taken Branches** - Counts all taken branches (except interrupts, far branches, and returns)

The appropriate tick semantics are chosen based on the CPU's capabilities:

```cpp
static TicksSemantics default_ticks_semantics() {
  init_attributes();
  if (pmu_semantics_flags & PMU_TICKS_TAKEN_BRANCHES) {
    return TICKS_TAKEN_BRANCHES;
  }
  if (pmu_semantics_flags & PMU_TICKS_RCB) {
    return TICKS_RETIRED_CONDITIONAL_BRANCHES;
  }
  FATAL() << "Unsupported architecture";
  return TICKS_TAKEN_BRANCHES;
}
```

This approach ensures that rr can function correctly across different CPU architectures and generations.

Sources: [src/PerfCounters.cc:696-708](), [src/PerfCounters.h:29-32]()

### Microarchitecture Detection

rr detects the CPU microarchitecture to configure the appropriate performance counters, as different CPU models require different counter configurations:

```mermaid
flowchart LR
    subgraph "Microarchitecture Detection"
        X86["X86 Detection"] --> |"uses"| CPUID["CPUID instruction"]
        ARM["ARM Detection"] --> |"reads"| SYSFS["/sys/devices/.../midr_el1"]
        ARM --> |"fallback"| PROCFS["/proc/cpuinfo"]
    end
    
    subgraph "Microarchitecture Configuration"
        CPUID --> |"identifies"| INTEL["Intel CPUs"]
        CPUID --> |"identifies"| AMD["AMD CPUs"]
        SYSFS --> |"identifies"| AARCH64["ARM CPUs"]
        
        INTEL --> |"configures"| PMU_CONFIG["PMU Config\nEvent codes\nFlags\nSkid size"]
        AMD --> |"configures"| PMU_CONFIG
        AARCH64 --> |"configures"| PMU_CONFIG
    end
```

rr maintains a comprehensive database of CPU models and their specific performance counter requirements in the `pmu_configs` array. This includes:

- Event codes for tracking branches
- Skid size (how many instructions might execute after a counter overflow before the interrupt)
- Feature flags indicating hardware capabilities

Sources: [src/PerfCounters.cc:93-289](), [src/PerfCounters_x86.h:11-162](), [src/PerfCounters_aarch64.h:3-347]()

### Hardware Bug Mitigation

rr includes extensive code to detect and work around various CPU and virtualization bugs that could affect performance counter behavior, such as:

1. **KVM IN_TXCP bug** - Affects HLE/RTM transaction tracking
2. **Xen PMI bug** - Causes overcounting in performance monitoring
3. **AMD Zen SpecLockMap** - Requires disabling for correct operation
4. **Intel freeze_on_smi** - Setting required for maximum reliability on newer CPUs

For each potential issue, rr performs detection tests at startup and either employs workarounds or alerts the user about configuration problems.

Sources: [src/PerfCounters_x86.h:167-444](), [src/PerfCounters.cc:817-1051]()

## Remote Syscalls

The `AutoRemoteSyscalls` class provides a mechanism to execute syscalls in the context of a traced process. This is a powerful feature that allows rr to manipulate the target program's state by performing operations like memory mapping, file operations, and more.

```mermaid
flowchart TD
    subgraph "AutoRemoteSyscalls API"
        ARS["AutoRemoteSyscalls Class"]
        ARS --> |"provides"| SC["syscall()\nsyscall_base()"]
        ARS --> |"provides"| ISC["infallible_syscall()"]
        ARS --> |"provides"| MM["mmap/munmap helpers"]
        ARS --> |"provides"| FD["File descriptor transfer"]
    end
    
    subgraph "Syscall Execution Flow"
        SC --> |"sets up"| REGS["Target registers"]
        REGS --> |"jumps to"| ENTRY["Syscall entry point"]
        ENTRY --> |"executes"| SYSCALL["System call"]
        SYSCALL --> |"returns"| RESULT["Syscall result"]
        RESULT --> |"restores"| STATE["Original state"]
    end
    
    subgraph "Supporting Features"
        ARM["AutoRestoreMem"]
        SC --> |"uses"| ARM
        ARM --> |"preserves"| MEM["Memory contents"]
    end
```

### Making Remote Syscalls

The `AutoRemoteSyscalls` class provides different methods for executing syscalls:

1. `syscall()` - Basic remote syscall that returns the raw kernel result
2. `infallible_syscall()` - Aborts on any error
3. `infallible_syscall_if_alive()` - Handles the case where the target process dies

When making a remote syscall, rr:
1. Sets up the traced process's registers with syscall arguments
2. Points the instruction pointer to a specially prepared syscall instruction
3. Executes the syscall in the context of the target process
4. Captures the result and restores the original process state

Sources: [src/AutoRemoteSyscalls.cc:85-501](), [src/AutoRemoteSyscalls.h:94-266]()

### File Descriptor Management

A particularly advanced feature is the ability to transfer file descriptors between rr and the target process:

```mermaid
flowchart LR
    subgraph "rr Process"
        RFD["rr file descriptor"]
    end
    
    subgraph "Target Process"
        TFD["Target file descriptor"]
    end
    
    subgraph "Transfer Mechanisms"
        PIDFD["pidfd_getfd\n(Linux 5.6+)"]
        SCM["SCM_RIGHTS\nvia Unix socket"]
    end
    
    RFD --> |"send_fd()"| PIDFD
    PIDFD --> |"fast path"| TFD
    
    RFD --> |"fallback"| SCM
    SCM --> |"traditional path"| TFD
    
    TFD --> |"retrieve_fd()"| PIDFD
    PIDFD --> |"fast path"| RFD
    
    TFD --> |"fallback"| SCM
    SCM --> |"traditional path"| RFD
```

The code uses two methods for FD transfer:
1. Modern method - `pidfd_getfd` syscall (Linux 5.6+)
2. Traditional method - Unix domain socket with `SCM_RIGHTS` control messages

This allows rr to efficiently transfer file descriptors in both directions, enabling operations like injecting files into the target process.

Sources: [src/AutoRemoteSyscalls.cc:694-789](), [src/AutoRemoteSyscalls.h:232-257]()

## Register Management

rr provides a sophisticated register management system that supports multiple architectures (x86, x86_64, and ARM64) and handles the complexities of register access and manipulation.

```mermaid
flowchart TD
    subgraph "Registers Class Structure"
        RC["Registers Class"]
        RC --> |"contains"| UNION["Register Union"]
        UNION --> X86["x86 registers\nuser_regs_struct"]
        UNION --> X64["x86_64 registers\nuser_regs_struct"]
        UNION --> ARM64["ARM64 registers\nuser_regs_struct"]
    end
    
    subgraph "Register Access"
        RC --> |"provides"| GETTERS["Generic getters\narg1(), syscall_result(), etc."]
        RC --> |"provides"| SETTERS["Generic setters\nset_arg1(), set_ip(), etc."]
        RC --> |"implements"| MACRO["ARCH_SWITCH_CASE macro"]
        MACRO --> |"dispatches to"| ARCH_SPECIFIC["Architecture-specific code"]
    end
    
    subgraph "GDB Integration"
        RC --> |"supports"| GDB["GDB register access"]
        GDB --> |"reads via"| RR["read_register()"]
        GDB --> |"writes via"| WR["write_register()"]
    end
```

### Architecture-Independent Interface

The `Registers` class provides an architecture-independent interface for accessing and manipulating registers. Key features include:

1. **Unified register access** - Common methods like `ip()`, `sp()`, and `syscallno()` work across all architectures
2. **Architecture detection** - The class tracks which architecture it's representing
3. **Architecture-specific implementations** - Internally uses architecture-specific code paths

This design allows most of rr's code to be architecture-independent while still providing efficient access to architecture-specific details.

Sources: [src/Registers.h:54-530](), [src/Registers.cc:18-245]()

### Register Template System

The register system employs templates and macros to provide architecture-specific implementations with a common interface:

```cpp
#define RR_GET_REG(x86case, x64case, arm64case)                                \
  ARCH_SWITCH_CASE(uint64_t,                                                   \
    return (uint32_t)u.x86regs.x86case,                                        \
    return u.x64regs.x64case,                                                  \
    return u.arm64regs.arm64case)
```

This approach enables code like:

```cpp
remote_code_ptr ip() const { return RR_GET_REG(eip, rip, pc); }
```

which provides a uniform interface while generating efficient, architecture-specific code.

Sources: [src/Registers.h:127-180](), [src/Registers.cc:67-169]()

### Register Comparison and Validation

rr includes sophisticated register comparison logic for verifying that register values match between record and replay:

1. **Architecture-specific comparison** - Different rules for each architecture
2. **Register masks** - Some bits in registers are ignored for comparison
3. **Special handling** - Certain registers like `orig_eax` have special comparison rules

This system ensures that record and replay execution remain in sync while tolerating expected differences in certain register bits.

Sources: [src/Registers.cc:321-394](), [src/Registers.h:446-478]()

## Extra Registers

The `ExtraRegisters` class manages registers not included in the main register set, such as floating-point and vector registers (e.g., x87 FPU, SSE, AVX, ARM NEON).

```mermaid
flowchart TD
    subgraph "ExtraRegisters Class"
        ER["ExtraRegisters"]
        ER --> |"manages"| FORMAT["Register Format"]
        FORMAT --> XSAVE["XSAVE Format\n(x86/x86_64)"]
        FORMAT --> NTFPR["NT_FPR Format\n(ARM64)"]
    end
    
    subgraph "Register Types"
        XSAVE --> |"contains"| ST["x87 ST0-ST7"]
        XSAVE --> |"contains"| XMM["XMM0-XMM15"]
        XSAVE --> |"contains"| YMM["YMM0-YMM15"]
        XSAVE --> |"contains"| ZMM["ZMM0-ZMM31"]
        XSAVE --> |"contains"| OPMASK["K0-K7 (AVX-512)"]
        NTFPR --> |"contains"| NEON["NEON Registers\nV0-V31"]
    end
    
    subgraph "Operations"
        ER --> |"provides"| READ["read_register()"]
        ER --> |"provides"| WRITE["write_register()"]
        ER --> |"provides"| XINUSE["read_xinuse()"]
        ER --> |"provides"| COMPARE["compare_with()"]
    end
```

### XSAVE Format Support

For x86/x86_64, rr uses the XSAVE/FXSAVE format to manage extended registers:

1. **FXSAVE area** - First 512 bytes contain FPU, MMX, and XMM registers
2. **XSAVE extensions** - Additional areas for YMM, ZMM, and opmask registers
3. **Feature detection** - Uses XSAVE header to determine which register sets are in use

The code includes a detailed understanding of the XSAVE layout and can navigate its complex structure to access specific registers.

Sources: [src/ExtraRegisters.cc:17-316](), [src/ExtraRegisters.h:29-71]()

### ARM64 Floating-Point Support

For ARM64, rr uses the NT_FPR format which contains:

1. **NEON vector registers** - V0-V31 (each 128 bits)
2. **FPSR and FPCR** - Floating-point status and control registers

The implementation includes mappings from GDB register numbers to the appropriate locations in the NT_FPR data structure.

Sources: [src/ExtraRegisters.cc:267-348](), [src/ExtraRegisters.h:60-65]()

### Register Access and Manipulation

The `ExtraRegisters` class provides methods to:

1. **Read specific registers** - Returns the value of a register by GDB register number
2. **Write specific registers** - Updates individual register values
3. **Compare register sets** - Determines if two sets of extra registers match
4. **Convert between formats** - Translates between different register formats as needed

This provides a complete interface for working with floating-point and vector registers during debugging.

Sources: [src/ExtraRegisters.cc:260-391](), [src/ExtraRegisters.h:104-146]()

## Intel Processor Trace

rr includes support for Intel Processor Trace (PT), a hardware feature that captures detailed control flow information at the instruction level.

```mermaid
flowchart TD
    subgraph "Intel PT Support"
        PT["PT Support"] --> |"maintains"| PTState["PTState Class"]
        PTState --> |"manages"| BUF["PT Buffer"]
        PTState --> |"uses"| PERF["perf_event API"]
        PTState --> |"collects"| DATA["PT Data Packets"]
    end
    
    subgraph "PT Collection Flow"
        PERF --> |"configures"| HW["Hardware PT"]
        HW --> |"generates"| AUX["AUX Buffer"]
        AUX --> |"processed by"| COPY["PT Copy Thread"]
        COPY --> |"stores in"| BUF
        BUF --> |"extracted via"| EXTRACT["extract_intel_pt_data()"]
    end
```

### PT Data Collection

Intel PT data is collected through these components:

1. **PTState** - Class that manages the PT data collection state
2. **PT perf event** - Uses the Linux perf_event API to configure PT collection
3. **PT copy thread** - Background thread that copies PT data from kernel buffers
4. **PT data storage** - Collected data is stored in memory buffers

This system allows rr to gather detailed trace data for advanced debugging scenarios without significant performance impact.

Sources: [src/PerfCounters.cc:783-907](), [src/PerfCounters.h:34-42](), [src/PerfCounters.h:71-82]()

### Memory Buffer Management

The PT implementation includes sophisticated buffer management:

1. **Large buffers** - Uses 8MB data buffer and 128MB AUX buffer for PT data
2. **Packet processing** - Handles various PT packet types (AUX, ITRACE_START, etc.)
3. **Error handling** - Detects and reports buffer overflows and other errors

This ensures that PT data is collected reliably and efficiently.

Sources: [src/PerfCounters.cc:783-907]()

## Rerun Command

The `RerunCommand` provides advanced replay capabilities beyond the basic `rr replay` command, offering detailed tracing and state inspection.

```mermaid
flowchart TD
    subgraph "Rerun Command Options"
        RC["RerunCommand"]
        RC --> |"supports"| TS["--trace-start"]
        RC --> |"supports"| TE["--trace-end"]
        RC --> |"supports"| SS["--singlestep"]
        RC --> |"supports"| ER["--event-regs"]
        RC --> |"supports"| FN["--function"]
        RC --> |"supports"| CP["Checkpoints"]
    end
    
    subgraph "Rerun Output Types"
        OUT["Output Options"]
        OUT --> EVENT["Event Data"]
        OUT --> ICOUNT["Instruction Count"]
        OUT --> IP["Instruction Pointer"]
        OUT --> TICKS["Ticks"]
        OUT --> FLAGS["CPU Flags"]
        OUT --> GP["General Purpose Registers"]
        OUT --> XMM["XMM Registers"]
        OUT --> YMM["YMM Registers"]
    end
    
    subgraph "Execution Flow"
        REPLAY["ReplaySession"] --> |"controlled by"| CMD["RunCommand"]
        CMD --> |"single-steps"| TASK["ReplayTask"]
        TASK --> |"monitored by"| TRACE["Trace Fields"]
        TRACE --> |"outputs"| FORMAT["Raw/Formatted Output"]
    end
```

### Advanced Replay Controls

The rerun command provides fine-grained control over replay execution:

1. **Start/End points** - Specify exact event numbers to begin and end tracing
2. **Singlestepping** - Step through each instruction during replay
3. **Register tracing** - Dump register values after each step or event
4. **Function execution** - Jump to a specific function address and execute it
5. **Checkpoint management** - Export and import execution state checkpoints

These capabilities enable detailed analysis of program execution not possible with standard debugging.

Sources: [src/RerunCommand.cc:43-59](), [src/RerunCommand.cc:95-168]()

### Trace Fields

The rerun command can output various types of trace data:

1. **Event information** - Type and details of each execution event
2. **Instruction counts** - Number of instructions executed
3. **Register values** - Contents of general-purpose, XMM, and YMM registers
4. **Ticks** - Hardware performance counter values

This data can be output in either human-readable or raw binary format, facilitating automated analysis.

Sources: [src/RerunCommand.cc:65-73](), [src/RerunCommand.cc:117-127]()

### Diversion Sessions

A particularly advanced feature is the ability to run "diversion functions" during replay:

1. **Creates a clone** of the replay session
2. **Sets up a call frame** with specified arguments
3. **Redirects execution** to a specified function address
4. **Single-steps** through the function execution
5. **Terminates** when a sentinel return address is reached

This allows for specialized analysis of specific functions in the context of a recorded execution.

Sources: [src/RerunCommand.cc:198-234](), [src/RerunCommand.cc:292-297]()

---

