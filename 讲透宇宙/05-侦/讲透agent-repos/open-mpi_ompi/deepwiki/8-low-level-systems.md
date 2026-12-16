<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 8 Low-Level Systems · fetched 2026-11-19 -->

# Low-Level Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/riscv64-qemu-test.yaml](.github/workflows/riscv64-qemu-test.yaml)
- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/opal_config_asm.m4](config/opal_config_asm.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/tools/wrappers/Makefile.am](ompi/tools/wrappers/Makefile.am)
- [opal/include/opal/sys/Makefile.am](opal/include/opal/sys/Makefile.am)
- [opal/include/opal/sys/arm64/atomic.h](opal/include/opal/sys/arm64/atomic.h)
- [opal/include/opal/sys/arm64/timer.h](opal/include/opal/sys/arm64/timer.h)
- [opal/include/opal/sys/atomic.h](opal/include/opal/sys/atomic.h)
- [opal/include/opal/sys/atomic_impl_spinlock.h](opal/include/opal/sys/atomic_impl_spinlock.h)
- [opal/include/opal/sys/atomic_stdc.h](opal/include/opal/sys/atomic_stdc.h)
- [opal/include/opal/sys/cma.h](opal/include/opal/sys/cma.h)
- [opal/include/opal/sys/gcc_builtin/atomic.h](opal/include/opal/sys/gcc_builtin/atomic.h)
- [opal/include/opal/sys/powerpc/atomic.h](opal/include/opal/sys/powerpc/atomic.h)
- [opal/include/opal/sys/powerpc/timer.h](opal/include/opal/sys/powerpc/timer.h)
- [opal/include/opal/sys/riscv64/Makefile.am](opal/include/opal/sys/riscv64/Makefile.am)
- [opal/include/opal/sys/riscv64/timer.h](opal/include/opal/sys/riscv64/timer.h)
- [opal/include/opal/sys/timer.h](opal/include/opal/sys/timer.h)
- [opal/include/opal/sys/x86_64/atomic.h](opal/include/opal/sys/x86_64/atomic.h)
- [opal/include/opal/sys/x86_64/timer.h](opal/include/opal/sys/x86_64/timer.h)
- [opal/include/opal_stdatomic.h](opal/include/opal_stdatomic.h)
- [opal/mca/threads/mutex.h](opal/mca/threads/mutex.h)
- [opal/mca/timer/base/base.h](opal/mca/timer/base/base.h)
- [opal/mca/timer/base/timer_base_open.c](opal/mca/timer/base/timer_base_open.c)
- [opal/mca/timer/linux/Makefile.am](opal/mca/timer/linux/Makefile.am)
- [opal/mca/timer/linux/configure.m4](opal/mca/timer/linux/configure.m4)
- [opal/mca/timer/linux/help-opal-timer-linux.txt](opal/mca/timer/linux/help-opal-timer-linux.txt)
- [opal/mca/timer/linux/timer_linux.h](opal/mca/timer/linux/timer_linux.h)
- [opal/mca/timer/linux/timer_linux_component.c](opal/mca/timer/linux/timer_linux_component.c)
- [opal/tools/wrappers/Makefile.am](opal/tools/wrappers/Makefile.am)
- [oshmem/Makefile.am](oshmem/Makefile.am)
- [oshmem/runtime/Makefile.am](oshmem/runtime/Makefile.am)
- [oshmem/shmem/Makefile.am](oshmem/shmem/Makefile.am)
- [oshmem/shmem/help-shmem-api.txt](oshmem/shmem/help-shmem-api.txt)
- [oshmem/tools/Makefile.am](oshmem/tools/Makefile.am)
- [oshmem/tools/wrappers/Makefile.am](oshmem/tools/wrappers/Makefile.am)
- [oshmem/tools/wrappers/oshmem-c.pc.in](oshmem/tools/wrappers/oshmem-c.pc.in)
- [oshmem/tools/wrappers/oshmem-cxx.pc.in](oshmem/tools/wrappers/oshmem-cxx.pc.in)
- [oshmem/tools/wrappers/oshmem-fort.pc.in](oshmem/tools/wrappers/oshmem-fort.pc.in)
- [oshmem/tools/wrappers/oshmem.pc.in](oshmem/tools/wrappers/oshmem.pc.in)
- [test/asm/atomic_cmpset.c](test/asm/atomic_cmpset.c)

</details>



## Purpose and Scope

This document covers the foundational low-level systems that underpin Open MPI's performance and portability. These systems provide hardware abstraction, atomic operations, high-resolution timing, and modular component loading mechanisms that enable Open MPI to achieve optimal performance across diverse architectures and platforms.

The low-level systems include the Modular Component Architecture (MCA) framework for dynamic component selection, atomic operations for lock-free data structures, high-resolution timers for performance measurement, and out-of-band communication for runtime coordination. For information about network transport implementations that build on these foundations, see [Network Transport Layers](#7).

## Modular Component Architecture (MCA)

The MCA framework provides Open MPI's plugin architecture, enabling runtime selection of optimal implementations for different hardware and software environments. Components are discovered, loaded, and selected during initialization based on priority and availability.

### MCA Framework Structure

```mermaid
graph TB
    subgraph "Component Discovery"
        ConfigSys["configure.ac<br/>MCA Detection"]
        AutoGen["autogen.pl<br/>Component Scanning"]
        StaticComps["static-components.h<br/>Component Registration"]
    end
    
    subgraph "Framework Types"
        BTL["BTL Framework<br/>mca_btl_base"]
        PML["PML Framework<br/>mca_pml_base"]
        OSC["OSC Framework<br/>mca_osc_base"]
        Timer["Timer Framework<br/>mca_timer_base"]
        Memory["Memory Framework<br/>mca_memory_base"]
    end
    
    subgraph "Component Loading"
        Priority["Priority-Based<br/>Selection"]
        Runtime["Runtime<br/>Discovery"]
        Static["Static<br/>Linking"]
        DSO["Dynamic<br/>Loading"]
    end
    
    ConfigSys --> AutoGen
    AutoGen --> StaticComps
    StaticComps --> BTL
    StaticComps --> PML
    StaticComps --> OSC
    StaticComps --> Timer
    StaticComps --> Memory
    
    BTL --> Priority
    PML --> Priority
    OSC --> Runtime
    Timer --> Static
    Memory --> DSO
```

**MCA Component Selection Process**

```mermaid
graph LR
    Init["Framework<br/>Initialization"] --> Discover["Component<br/>Discovery"]
    Discover --> Filter["Availability<br/>Filtering"]
    Filter --> Priority["Priority<br/>Ranking"]
    Priority --> Select["Component<br/>Selection"]
    Select --> Open["Component<br/>Open"]
    Open --> Active["Active<br/>Component"]
    
    Filter -.-> Exclude["Excluded<br/>Components"]
    Priority -.-> Backup["Backup<br/>Components"]
```

Sources: [configure.ac:284-320](), [config/oshmem_configure_options.m4:18-154]()

## Atomics and Timers

Open MPI implements a sophisticated atomic operations system with multiple backend implementations selected at configure time based on compiler and architecture capabilities. The system provides memory barriers, compare-and-swap operations, atomic arithmetic, and spinlocks.

### Atomic Operations Architecture

**Atomic Implementation Selection Hierarchy**

```mermaid
graph TB
    Configure["configure.ac<br/>OPAL_CONFIG_ASM"] --> Detect["config/opal_config_asm.m4<br/>Implementation Detection"]
    
    Detect --> C11Check["OPAL_CHECK_C11_CSWAP_INT128<br/>C11 Atomics Test"]
    Detect --> GCCCheck["OPAL_CHECK_GCC_BUILTIN_CSWAP_INT128<br/>GCC Builtin Test"]
    Detect --> ASMCheck["OPAL_CHECK_INLINE_C_GCC<br/>Assembly Support Test"]
    
    C11Check --> C11Impl["opal/sys/atomic_stdc.h<br/>C11 Implementation"]
    GCCCheck --> GCCImpl["opal/sys/gcc_builtin/atomic.h<br/>GCC Builtin Implementation"]
    ASMCheck --> ArchImpl["Architecture-Specific<br/>Assembly Implementation"]
    
    ArchImpl --> X86["opal/sys/x86_64/atomic.h<br/>x86_64 Assembly"]
    ArchImpl --> ARM["opal/sys/arm64/atomic.h<br/>ARM64 Assembly"]
    ArchImpl --> PPC["opal/sys/powerpc/atomic.h<br/>PowerPC Assembly"]
    
    C11Impl --> Interface["opal/sys/atomic.h<br/>Unified Interface"]
    GCCImpl --> Interface
    X86 --> Interface
    ARM --> Interface
    PPC --> Interface
```

**Atomic Operations Interface**

```mermaid
graph LR
    subgraph "Memory Barriers"
        MB["opal_atomic_mb()"]
        RMB["opal_atomic_rmb()"]
        WMB["opal_atomic_wmb()"]
    end
    
    subgraph "Compare-and-Swap"
        CAS32["opal_atomic_compare_exchange_strong_32()"]
        CAS64["opal_atomic_compare_exchange_strong_64()"]
        CAS128["opal_atomic_compare_exchange_strong_128()"]
        CASPTR["opal_atomic_compare_exchange_strong_ptr()"]
    end
    
    subgraph "Atomic Math"
        ADD["opal_atomic_add_fetch_32/64()"]
        SUB["opal_atomic_sub_fetch_32/64()"]
        AND["opal_atomic_and_fetch_32/64()"]
        OR["opal_atomic_or_fetch_32/64()"]
        XOR["opal_atomic_xor_fetch_32/64()"]
    end
    
    subgraph "Spinlocks"
        LOCK["opal_atomic_lock()"]
        TRYLOCK["opal_atomic_trylock()"]
        UNLOCK["opal_atomic_unlock()"]
    end
```

### Timer System Architecture

The timer system provides high-resolution, architecture-optimized timing capabilities with automatic frequency detection and optional monotonic guarantees.

**Timer Implementation Hierarchy**

```mermaid
graph TB
    TimerFramework["opal_timer_base_framework"] --> LinuxTimer["mca_timer_linux_component"]
    
    LinuxTimer --> SysTimer["opal_sys_timer_get_cycles()"]
    LinuxTimer --> ClockGetTime["clock_gettime(CLOCK_MONOTONIC)"]
    
    SysTimer --> ArchTimer["Architecture-Specific<br/>Timer Implementation"]
    
    ArchTimer --> X86Timer["opal/sys/x86_64/timer.h<br/>RDTSC/RDTSCP"]
    ArchTimer --> ARMTimer["opal/sys/arm64/timer.h<br/>CNTVCT_EL0"]
    ArchTimer --> PPCTimer["opal/sys/powerpc/timer.h<br/>mftb"]
    ArchTimer --> RISCVTimer["opal/sys/riscv64/timer.h<br/>rdtime"]
    
    LinuxTimer --> FreqDetect["opal_timer_linux_find_freq()<br/>Frequency Detection"]
    FreqDetect --> ProcCpuInfo["/proc/cpuinfo<br/>CPU Frequency"]
    FreqDetect --> DeviceTree["/proc/device-tree<br/>Timebase Frequency"]
```

**Timer Frequency Detection Process**

```mermaid
graph LR
    Start["Timer Initialization"] --> SysFreq["opal_sys_timer_get_freq()"]
    SysFreq --> Success1{Available?}
    Success1 -->|Yes| UseSysFreq["Use System<br/>Frequency"]
    Success1 -->|No| Timebase["Check /proc/cpuinfo<br/>timebase field"]
    
    Timebase --> Success2{Found?}
    Success2 -->|Yes| UseTimebase["Use Timebase<br/>Frequency"]
    Success2 -->|No| BogoMips["Check bogomips<br/>field"]
    
    BogoMips --> Success3{Found?}
    Success3 -->|Yes| UseBogo["Calculate from<br/>BogoMips"]
    Success3 -->|No| CpuMHz["Check 'cpu MHz'<br/>field"]
    
    CpuMHz --> Success4{Found?}
    Success4 -->|Yes| UseCpuMHz["Use CPU MHz<br/>* 1000000"]
    Success4 -->|No| DevTree["Check device-tree<br/>timebase-frequency"]
```

Sources: [opal/include/opal/sys/atomic.h:1-469](), [config/opal_config_asm.m4:597-713](), [opal/mca/timer/linux/timer_linux_component.c:112-204](), [opal/include/opal/sys/timer.h:1-96]()

## Atomic Implementation Details

### Memory Barriers and Ordering

Open MPI's atomic system provides three types of memory barriers with architecture-specific implementations:

- `opal_atomic_mb()` - Full memory barrier (read and write)
- `opal_atomic_rmb()` - Read memory barrier  
- `opal_atomic_wmb()` - Write memory barrier

**Architecture-Specific Memory Barriers**

| Architecture | Full Barrier | Read Barrier | Write Barrier |
|--------------|--------------|--------------|---------------|
| x86_64 | `mfence` | compiler barrier | compiler barrier |
| ARM64 | `dmb sy` | `dmb ld` | `dmb st` |
| PowerPC | `sync` | `isync` | `lwsync` |

### Compare-and-Swap Operations

The atomic compare-and-swap operations form the foundation of lock-free data structures throughout Open MPI:

```mermaid
graph LR
    subgraph "CAS Variants"
        Basic["opal_atomic_compare_exchange_strong_XX()"]
        Acquire["opal_atomic_compare_exchange_strong_acq_XX()"]
        Release["opal_atomic_compare_exchange_strong_rel_XX()"]
    end
    
    subgraph "Size Variants"
        CAS32["32-bit CAS"]
        CAS64["64-bit CAS"]
        CAS128["128-bit CAS<br/>(when available)"]
        CASPTR["Pointer CAS"]
    end
    
    Basic --> CAS32
    Acquire --> CAS64  
    Release --> CAS128
    Basic --> CASPTR
```

### 128-bit Atomic Support

Open MPI provides 128-bit compare-and-swap when supported by the hardware and compiler:

**128-bit CAS Implementation Priority**
1. C11 atomics (`atomic_compare_exchange_strong`)
2. GCC builtins (`__atomic_compare_exchange_n`) 
3. Legacy GCC sync (`__sync_val_compare_and_swap`)
4. x86_64 inline assembly (`cmpxchg16b`)

Sources: [opal/include/opal/sys/gcc_builtin/atomic.h:125-153](), [opal/include/opal/sys/x86_64/atomic.h:103-125](), [config/opal_config_asm.m4:270-330]()

## Timer Frequency Detection

The Linux timer component implements sophisticated frequency detection across multiple architectures:

### Detection Methods by Architecture

**x86/x86_64**: Uses BogoMIPS from `/proc/cpuinfo` when TSC is monotonic, converting `bogomips * 100.0 * 5000` to get TSC frequency.

**PowerPC**: Reads `timebase` field directly from `/proc/cpuinfo` which provides the timebase frequency in Hz.

**SPARC**: Extracts `Cpu0ClkTck` field from `/proc/cpuinfo` as a hexadecimal value representing CPU frequency.

**RISC-V**: Reads binary `timebase-frequency` from `/proc/device-tree/cpus/timebase-frequency` in big-endian format.

**Fallback**: Uses `cpu MHz` field from `/proc/cpuinfo`, converting MHz to Hz.

Sources: [opal/mca/timer/linux/timer_linux_component.c:127-195]()

## Out-of-Band Communication

The out-of-band (OOB) communication system provides a separate communication channel for runtime coordination, process management, and control messages that operate independently of the main MPI communication fabric.

### OOB System Architecture

```mermaid
graph TB
    subgraph "OOB Framework"
        OOBBase["mca_oob_base"]
        OOBComponents["OOB Components"]
    end
    
    subgraph "Transport Implementation"
        OOBTCP["OOB TCP Component<br/>mca_oob_tcp"]
        Sockets["TCP Socket<br/>Management"]
        ConnMgmt["Connection<br/>Management"]
    end
    
    subgraph "Message Types"
        Control["Control Messages"]
        PMI["PMI/PMIx Messages"]  
        Error["Error Reporting"]
        Collective["Runtime Collectives"]
    end
    
    OOBBase --> OOBTCP
    OOBTCP --> Sockets
    OOBTCP --> ConnMgmt
    
    Control --> OOBBase
    PMI --> OOBBase
    Error --> OOBBase
    Collective --> OOBBase
```

The OOB system operates on separate network connections from the main MPI traffic, enabling:

- **Process Management**: Coordination between `mpirun` and worker processes
- **Runtime Services**: PMIx wire protocol for scalable process coordination  
- **Error Handling**: Propagation of errors and abort signals
- **Collective Coordination**: Bootstrap operations for MPI collective setup

Sources: [configure.ac:1-100]()

## Cross Memory Attach (CMA)

Open MPI includes optimized support for Linux Cross Memory Attach syscalls (`process_vm_readv`/`process_vm_writev`) for efficient intra-node communication.

### CMA Syscall Definitions

```mermaid
graph LR
    subgraph "CMA Operations"
        ReadV["process_vm_readv()"]
        WriteV["process_vm_writev()"]
    end
    
    subgraph "Architecture Support"
        X86_64["x86_64: syscalls 310/311"]
        X86_32["x86: syscalls 347/348"] 
        PPC32["ppc32: syscalls 351/352"]
        PPC64["ppc64: syscalls 351/352"]
        ARM32["arm: syscalls 376/377"]
        ARM64["aarch64: syscalls 270/271"]
    end
    
    ReadV --> X86_64
    WriteV --> X86_32
    ReadV --> PPC32
    WriteV --> PPC64
    ReadV --> ARM32
    WriteV --> ARM64
```

The CMA interface provides zero-copy memory transfers between processes on the same node, bypassing kernel buffer copies for improved performance in shared memory scenarios.

Sources: [opal/include/opal/sys/cma.h:34-78]()

---

