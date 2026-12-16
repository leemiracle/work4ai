<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 7 Execution Modes · fetched 2026-11-19 -->

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/common/Benchmarks.py](configs/common/Benchmarks.py)
- [configs/common/CacheConfig.py](configs/common/CacheConfig.py)
- [configs/common/Caches.py](configs/common/Caches.py)
- [configs/common/CpuConfig.py](configs/common/CpuConfig.py)
- [configs/common/FSConfig.py](configs/common/FSConfig.py)
- [configs/common/MemConfig.py](configs/common/MemConfig.py)
- [configs/common/ObjectList.py](configs/common/ObjectList.py)
- [configs/common/Options.py](configs/common/Options.py)
- [configs/common/Simulation.py](configs/common/Simulation.py)
- [configs/common/cores/__init__.py](configs/common/cores/__init__.py)
- [configs/common/cores/arm/__init__.py](configs/common/cores/arm/__init__.py)
- [configs/common/cpu2000.py](configs/common/cpu2000.py)
- [configs/deprecated/example/fs.py](configs/deprecated/example/fs.py)
- [configs/deprecated/example/se.py](configs/deprecated/example/se.py)
- [configs/dram/lat_mem_rd.py](configs/dram/lat_mem_rd.py)
- [configs/dram/low_power_sweep.py](configs/dram/low_power_sweep.py)
- [configs/dram/sweep.py](configs/dram/sweep.py)
- [configs/example/fs.py](configs/example/fs.py)
- [configs/example/memcheck.py](configs/example/memcheck.py)
- [configs/example/memtest.py](configs/example/memtest.py)
- [configs/example/ruby_direct_test.py](configs/example/ruby_direct_test.py)
- [configs/example/ruby_mem_test.py](configs/example/ruby_mem_test.py)
- [configs/example/ruby_random_test.py](configs/example/ruby_random_test.py)
- [configs/example/se.py](configs/example/se.py)
- [configs/splash2/cluster.py](configs/splash2/cluster.py)
- [configs/splash2/run.py](configs/splash2/run.py)
- [src/arch/arm/linux/process.cc](src/arch/arm/linux/process.cc)
- [src/arch/arm/linux/process.hh](src/arch/arm/linux/process.hh)
- [src/arch/arm/linux/se_workload.cc](src/arch/arm/linux/se_workload.cc)
- [src/arch/arm/process.cc](src/arch/arm/process.cc)
- [src/arch/arm/process.hh](src/arch/arm/process.hh)
- [src/arch/mips/linux/se_workload.cc](src/arch/mips/linux/se_workload.cc)
- [src/arch/mips/process.cc](src/arch/mips/process.cc)
- [src/arch/mips/process.hh](src/arch/mips/process.hh)
- [src/arch/power/linux/se_workload.cc](src/arch/power/linux/se_workload.cc)
- [src/arch/power/process.cc](src/arch/power/process.cc)
- [src/arch/power/process.hh](src/arch/power/process.hh)
- [src/arch/riscv/linux/se_workload.cc](src/arch/riscv/linux/se_workload.cc)
- [src/arch/riscv/process.cc](src/arch/riscv/process.cc)
- [src/arch/riscv/process.hh](src/arch/riscv/process.hh)
- [src/arch/sparc/linux/syscalls.cc](src/arch/sparc/linux/syscalls.cc)
- [src/arch/sparc/process.cc](src/arch/sparc/process.cc)
- [src/arch/sparc/process.hh](src/arch/sparc/process.hh)
- [src/arch/x86/linux/syscall_tbl32.cc](src/arch/x86/linux/syscall_tbl32.cc)
- [src/arch/x86/linux/syscall_tbl64.cc](src/arch/x86/linux/syscall_tbl64.cc)
- [src/arch/x86/process.cc](src/arch/x86/process.cc)
- [src/arch/x86/process.hh](src/arch/x86/process.hh)
- [src/sim/process.cc](src/sim/process.cc)
- [src/sim/process.hh](src/sim/process.hh)
- [src/sim/syscall_emul.cc](src/sim/syscall_emul.cc)
- [src/sim/syscall_emul.hh](src/sim/syscall_emul.hh)

</details>



## Purpose and Scope

This page describes gem5's two primary execution modes: **Syscall Emulation (SE)** and **Full System (FS)**. These modes determine the scope of simulation and the level of hardware/software fidelity. SE mode simulates user-space applications by intercepting and emulating system calls, while FS mode simulates complete systems including the operating system kernel, devices, and firmware.

For detailed information about specific subsystems:
- Process management and syscall handling in SE mode: see [Syscall Emulation Mode](#7.1)
- Platform configuration for FS mode: see [Full System Simulation Mode](#7.2)
- CPU models that work with both modes: see [CPU Models](#4)
- Memory system configuration: see [Memory System](#5)

## Execution Mode Overview

```mermaid
graph TB
    subgraph "Syscall Emulation Mode [SE]"
        SEApp["User Application<br/>Binary"]
        SEProcess["Process Class<br/>src/sim/process.hh"]
        SESyscalls["Syscall Emulation<br/>src/sim/syscall_emul.hh"]
        SEProxy["SETranslatingPortProxy<br/>Memory access proxy"]
        SEPageTable["EmulationPageTable<br/>Virtual memory"]
        
        SEApp --> SEProcess
        SEProcess --> SESyscalls
        SEProcess --> SEPageTable
        SESyscalls --> SEProxy
        SEProxy --> SEPageTable
    end
    
    subgraph "Full System Mode [FS]"
        FSKernel["Guest OS Kernel"]
        FSWorkload["Workload<br/>X86FsLinux, ArmFsLinux"]
        FSPlatform["Platform<br/>Pc, VExpress"]
        FSDevices["I/O Devices<br/>Disk, NIC, UART"]
        FSInterrupts["Interrupt Controllers<br/>APIC, GIC"]
        
        FSKernel --> FSWorkload
        FSWorkload --> FSPlatform
        FSPlatform --> FSDevices
        FSPlatform --> FSInterrupts
    end
    
    subgraph "Common Components"
        CPUModels["CPU Models"]
        MemSystem["Memory System"]
        ISAs["ISA Implementations"]
    end
    
    SEProcess -.-> CPUModels
    FSWorkload -.-> CPUModels
    CPUModels --> MemSystem
    CPUModels --> ISAs
```

Sources: [src/sim/process.hh:66-70](), [configs/common/FSConfig.py:128-132]()

## Mode Selection and Configuration

The execution mode is determined during system configuration through Python scripts. The mode affects which components are instantiated and how the system is initialized. In modern gem5 versions, the `gem5.standard_library` (section 3.4) provides a high-level `Simulator` class to manage these modes, though legacy scripts in `configs/example/` (now deprecated) still illustrate the low-level setup [configs/example/se.py:29-33](), [configs/example/fs.py:29-33]().

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Scripts"
        CLI["Command Line<br/>Arguments"]
        Options["Options.py<br/>parse arguments"]
        
        CLI --> Options
    end
    
    subgraph "SE Mode Configuration"
        SEScript["SE Config Script"]
        SEOptions["--cmd, --options<br/>--input, --output"]
        ProcessParams["ProcessParams"]
        ProcessCreate["Process::tryLoaders"]
        
        SEScript --> SEOptions
        SEOptions --> ProcessParams
        ProcessParams --> ProcessCreate
    end
    
    subgraph "FS Mode Configuration"
        FSScript["FS Config Script"]
        FSOptions["--kernel, --disk-image<br/>--machine-type, --os-type"]
        FSConfig["FSConfig.py<br/>makeArmSystem<br/>makeX86System"]
        WorkloadCreate["Workload + Platform<br/>Creation"]
        
        FSScript --> FSOptions
        FSOptions --> FSConfig
        FSConfig --> WorkloadCreate
    end
    
    Options --> SEScript
    Options --> FSScript
    
    ProcessCreate --> System["System Object"]
    WorkloadCreate --> System
    
    System --> Instantiate["m5.instantiate"]
    Instantiate --> Simulate["m5.simulate"]
```

Sources: [configs/common/Options.py:113-131](), [configs/common/FSConfig.py:128-135](), [src/sim/process.cc:93-103]()

## Syscall Emulation (SE) Mode

SE mode provides a lightweight simulation environment for user-space applications. The simulator directly executes application binaries while intercepting and emulating system calls on the host OS. This mode is defined by the `Process` class hierarchy and the syscall emulation framework.

For details, see [Syscall Emulation Mode](#7.1).

### Key SE Mode Components

| Component | Class/File | Purpose |
|-----------|------------|---------|
| Process | `Process` [src/sim/process.hh:66]() | Main abstraction for running process; manages memory, FDs, syscalls |
| Memory State | `MemState` [src/sim/mem_state.hh]() | Tracks heap (brk), stack, and mmap regions |
| Page Table | `EmulationPageTable` [src/mem/page_table.hh]() | Maps virtual to physical addresses in SE mode |
| File Descriptors | `FDArray`, `FDEntry` [src/sim/fd_array.hh]() | Emulates file descriptor table for the guest |
| Syscall Descriptors | `SyscallDesc` [src/sim/syscall_desc.hh]() | Defines syscall number, name, and handler function |
| Syscall Handlers | Functions in [src/sim/syscall_emul.hh]() | `openFunc`, `readFunc`, `writeFunc`, etc. |
| ISA-Specific Process | `X86Process`, `ArmProcess32`, etc. | ISA-specific initialization and stack setup |

Sources: [src/sim/process.hh:66-136](), [src/sim/syscall_emul.hh:135-180](), [src/arch/x86/process.cc:84-103]()

## Full System (FS) Mode

FS mode provides complete system simulation including the operating system kernel, bootloader, firmware, and hardware devices. This enables running unmodified OS kernels and studying system-level behavior.

For details, see [Full System Simulation Mode](#7.2).

### FS Mode System Configuration

The `FSConfig.py` module provides system builder functions for different ISAs, such as `makeSparcSystem` [configs/common/FSConfig.py:115]() or `makeX86System` [configs/common/FSConfig.py:506](). These functions instantiate a `System` object and populate it with a `Platform`, `InterruptController`, and `I/O Devices`.

### Workload Types

FS mode relies on `Workload` objects to manage kernel images and boot parameters:

| Workload Class | Purpose |
|----------------|---------|
| `X86FsLinux` | x86 Linux kernel workload with ACPI/MP tables [configs/common/FSConfig.py:656]() |
| `ArmFsLinux` | ARM Linux kernel workload with DTB support [configs/common/FSConfig.py:288]() |
| `RiscvBareMetal` | RISC-V bare metal workload [configs/common/FSConfig.py:717]() |
| `SparcFsWorkload` | SPARC FS workload with ROM/Hypervisor support [configs/common/FSConfig.py:172]() |

Sources: [configs/common/FSConfig.py:172-192](), [configs/common/FSConfig.py:288-349](), [configs/common/FSConfig.py:656-714]()

## Mode Comparison

### Feature Comparison Table

| Feature | Syscall Emulation (SE) | Full System (FS) |
|---------|------------------------|------------------|
| **Guest OS** | Not simulated | Fully simulated |
| **Kernel Code** | Not executed | Executed in simulation |
| **System Calls** | Emulated on host via `SyscallDesc` [src/sim/syscall_emul.hh:135-150]() | Executed in guest kernel |
| **Devices** | Abstracted via `EmulatedDriver` [src/sim/process.hh:99]() | Fully modeled hardware (NIC, IDE, etc.) |
| **Interrupts** | Not needed | Fully modeled (GIC, APIC) |
| **Memory Management** | `EmulationPageTable` [src/sim/process.hh:113]() | Hardware MMU + Guest OS Page Tables |
| **Simulation Speed** | Faster | Slower |
| **Accuracy** | Functional application-level | Full system cycle-accurate |

Sources: [src/sim/process.hh:113-115](), [configs/common/FSConfig.py:128-144](), [src/sim/syscall_emul.hh:135-150]()

### When to Use Each Mode

**Use SE Mode when:**
- Studying application-level performance.
- Benchmarking user-space workloads with minimal overhead.
- OS behavior (scheduling, driver latency) is not the focus.

**Use FS Mode when:**
- Studying OS kernel behavior or scheduler interactions.
- Testing device drivers or new hardware device models.
- Analyzing system-level interactions including I/O and interrupts.
- Running unmodified OS binaries.

Sources: [configs/common/Options.py:55-63](), [configs/common/Simulation.py:78-95]()

---

