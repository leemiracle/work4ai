<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConstruct](SConstruct)
- [build_tools/marshal.py](build_tools/marshal.py)
- [site_scons/gem5_scons/__init__.py](site_scons/gem5_scons/__init__.py)
- [site_scons/gem5_scons/configure.py](site_scons/gem5_scons/configure.py)
- [site_scons/gem5_scons/defaults.py](site_scons/gem5_scons/defaults.py)
- [site_scons/gem5_scons/kconfig.py](site_scons/gem5_scons/kconfig.py)
- [src/SConscript](src/SConscript)
- [src/arch/arm/ArmISA.py](src/arch/arm/ArmISA.py)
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
- [src/arch/arm/regs/misc.cc](src/arch/arm/regs/misc.cc)
- [src/arch/arm/regs/misc.hh](src/arch/arm/regs/misc.hh)
- [src/arch/arm/regs/misc_types.hh](src/arch/arm/regs/misc_types.hh)
- [src/arch/arm/semihosting.cc](src/arch/arm/semihosting.cc)
- [src/arch/arm/semihosting.hh](src/arch/arm/semihosting.hh)
- [src/arch/arm/system.cc](src/arch/arm/system.cc)
- [src/arch/arm/system.hh](src/arch/arm/system.hh)
- [src/arch/x86/bios/ACPI.py](src/arch/x86/bios/ACPI.py)
- [src/arch/x86/bios/IntelMP.py](src/arch/x86/bios/IntelMP.py)
- [src/arch/x86/bios/SMBios.py](src/arch/x86/bios/SMBios.py)
- [src/arch/x86/bios/acpi.cc](src/arch/x86/bios/acpi.cc)
- [src/arch/x86/bios/acpi.hh](src/arch/x86/bios/acpi.hh)
- [src/arch/x86/bios/e820.cc](src/arch/x86/bios/e820.cc)
- [src/arch/x86/bios/intelmp.cc](src/arch/x86/bios/intelmp.cc)
- [src/arch/x86/bios/intelmp.hh](src/arch/x86/bios/intelmp.hh)
- [src/arch/x86/bios/smbios.cc](src/arch/x86/bios/smbios.cc)
- [src/arch/x86/bios/smbios.hh](src/arch/x86/bios/smbios.hh)
- [src/base/bitfield.cc](src/base/bitfield.cc)
- [src/base/bitfield.hh](src/base/bitfield.hh)
- [src/base/bitfield.test.cc](src/base/bitfield.test.cc)
- [src/base/inet.cc](src/base/inet.cc)
- [src/base/inet.hh](src/base/inet.hh)
- [src/base/intmath.hh](src/base/intmath.hh)
- [src/base/intmath.test.cc](src/base/intmath.test.cc)
- [src/base/sat_counter.hh](src/base/sat_counter.hh)
- [src/base/sat_counter.test.cc](src/base/sat_counter.test.cc)
- [src/cpu/BaseCPU.py](src/cpu/BaseCPU.py)
- [src/cpu/base.cc](src/cpu/base.cc)
- [src/cpu/base.hh](src/cpu/base.hh)
- [src/cpu/checker/cpu.cc](src/cpu/checker/cpu.cc)
- [src/cpu/checker/cpu.hh](src/cpu/checker/cpu.hh)
- [src/cpu/checker/cpu_impl.hh](src/cpu/checker/cpu_impl.hh)
- [src/cpu/exec_context.hh](src/cpu/exec_context.hh)
- [src/cpu/inst_res.hh](src/cpu/inst_res.hh)
- [src/cpu/minor/exec_context.hh](src/cpu/minor/exec_context.hh)
- [src/cpu/minor/execute.cc](src/cpu/minor/execute.cc)
- [src/cpu/minor/lsq.cc](src/cpu/minor/lsq.cc)
- [src/cpu/minor/lsq.hh](src/cpu/minor/lsq.hh)
- [src/cpu/minor/stats.cc](src/cpu/minor/stats.cc)
- [src/cpu/minor/stats.hh](src/cpu/minor/stats.hh)
- [src/cpu/o3/O3CPU.py](src/cpu/o3/O3CPU.py)
- [src/cpu/o3/cpu.cc](src/cpu/o3/cpu.cc)
- [src/cpu/o3/cpu.hh](src/cpu/o3/cpu.hh)
- [src/cpu/o3/dyn_inst.cc](src/cpu/o3/dyn_inst.cc)
- [src/cpu/o3/dyn_inst.hh](src/cpu/o3/dyn_inst.hh)
- [src/cpu/simple/atomic.cc](src/cpu/simple/atomic.cc)
- [src/cpu/simple/atomic.hh](src/cpu/simple/atomic.hh)
- [src/cpu/simple/base.cc](src/cpu/simple/base.cc)
- [src/cpu/simple/base.hh](src/cpu/simple/base.hh)
- [src/cpu/simple/exec_context.hh](src/cpu/simple/exec_context.hh)
- [src/cpu/simple/timing.cc](src/cpu/simple/timing.cc)
- [src/cpu/simple/timing.hh](src/cpu/simple/timing.hh)
- [src/dev/arm/FlashDevice.py](src/dev/arm/FlashDevice.py)
- [src/mem/cache/Cache.py](src/mem/cache/Cache.py)
- [src/mem/cache/SConscript](src/mem/cache/SConscript)
- [src/mem/cache/base.cc](src/mem/cache/base.cc)
- [src/mem/cache/base.hh](src/mem/cache/base.hh)
- [src/mem/cache/cache.cc](src/mem/cache/cache.cc)
- [src/mem/cache/cache.hh](src/mem/cache/cache.hh)
- [src/mem/cache/mshr.cc](src/mem/cache/mshr.cc)
- [src/mem/cache/mshr.hh](src/mem/cache/mshr.hh)
- [src/mem/cache/mshr_queue.cc](src/mem/cache/mshr_queue.cc)
- [src/mem/cache/mshr_queue.hh](src/mem/cache/mshr_queue.hh)
- [src/mem/cache/noncoherent_cache.cc](src/mem/cache/noncoherent_cache.cc)
- [src/mem/cache/noncoherent_cache.hh](src/mem/cache/noncoherent_cache.hh)
- [src/mem/cache/queue.hh](src/mem/cache/queue.hh)
- [src/mem/cache/queue_entry.hh](src/mem/cache/queue_entry.hh)
- [src/mem/cache/tags/SConscript](src/mem/cache/tags/SConscript)
- [src/mem/cache/tags/Tags.py](src/mem/cache/tags/Tags.py)
- [src/mem/cache/tags/base.cc](src/mem/cache/tags/base.cc)
- [src/mem/cache/tags/base.hh](src/mem/cache/tags/base.hh)
- [src/mem/cache/tags/base_set_assoc.cc](src/mem/cache/tags/base_set_assoc.cc)
- [src/mem/cache/tags/base_set_assoc.hh](src/mem/cache/tags/base_set_assoc.hh)
- [src/mem/cache/tags/fa_lru.cc](src/mem/cache/tags/fa_lru.cc)
- [src/mem/cache/tags/fa_lru.hh](src/mem/cache/tags/fa_lru.hh)
- [src/mem/cache/tags/sector_tags.cc](src/mem/cache/tags/sector_tags.cc)
- [src/mem/cache/tags/sector_tags.hh](src/mem/cache/tags/sector_tags.hh)
- [src/mem/cache/write_queue.cc](src/mem/cache/write_queue.cc)
- [src/mem/cache/write_queue.hh](src/mem/cache/write_queue.hh)
- [src/mem/cache/write_queue_entry.cc](src/mem/cache/write_queue_entry.cc)
- [src/mem/cache/write_queue_entry.hh](src/mem/cache/write_queue_entry.hh)
- [src/mem/packet.cc](src/mem/packet.cc)
- [src/mem/packet.hh](src/mem/packet.hh)
- [src/mem/request.hh](src/mem/request.hh)
- [src/mem/ruby/profiler/Profiler.cc](src/mem/ruby/profiler/Profiler.cc)
- [src/mem/ruby/profiler/Profiler.hh](src/mem/ruby/profiler/Profiler.hh)
- [src/mem/ruby/slicc_interface/AbstractController.cc](src/mem/ruby/slicc_interface/AbstractController.cc)
- [src/mem/ruby/slicc_interface/AbstractController.hh](src/mem/ruby/slicc_interface/AbstractController.hh)
- [src/mem/ruby/slicc_interface/Controller.py](src/mem/ruby/slicc_interface/Controller.py)
- [src/mem/ruby/system/DMASequencer.cc](src/mem/ruby/system/DMASequencer.cc)
- [src/mem/ruby/system/DMASequencer.hh](src/mem/ruby/system/DMASequencer.hh)
- [src/mem/ruby/system/RubyPort.cc](src/mem/ruby/system/RubyPort.cc)
- [src/mem/ruby/system/RubyPort.hh](src/mem/ruby/system/RubyPort.hh)
- [src/mem/ruby/system/RubySystem.py](src/mem/ruby/system/RubySystem.py)
- [src/mem/ruby/system/Sequencer.cc](src/mem/ruby/system/Sequencer.cc)
- [src/mem/ruby/system/Sequencer.hh](src/mem/ruby/system/Sequencer.hh)
- [src/mem/ruby/system/Sequencer.py](src/mem/ruby/system/Sequencer.py)
- [src/python/SConscript](src/python/SConscript)
- [src/python/embedded.cc](src/python/embedded.cc)
- [src/python/embedded.hh](src/python/embedded.hh)
- [src/python/gem5py.cc](src/python/gem5py.cc)
- [src/python/importer.cc](src/python/importer.cc)
- [src/python/importer.py](src/python/importer.py)
- [src/python/m5/SimObject.py](src/python/m5/SimObject.py)
- [src/python/m5/__init__.py](src/python/m5/__init__.py)
- [src/python/m5/event.py](src/python/m5/event.py)
- [src/python/m5/main.py](src/python/m5/main.py)
- [src/python/m5/objects/__init__.py](src/python/m5/objects/__init__.py)
- [src/python/m5/options.py](src/python/m5/options.py)
- [src/python/m5/proxy.py](src/python/m5/proxy.py)
- [src/python/m5/simulate.py](src/python/m5/simulate.py)
- [src/python/m5/ticks.py](src/python/m5/ticks.py)
- [src/python/m5/trace.py](src/python/m5/trace.py)
- [src/python/m5/util/__init__.py](src/python/m5/util/__init__.py)
- [src/python/m5/util/convert.py](src/python/m5/util/convert.py)
- [src/python/m5/util/dot_writer.py](src/python/m5/util/dot_writer.py)
- [src/python/m5/util/terminal.py](src/python/m5/util/terminal.py)
- [src/sim/drain.cc](src/sim/drain.cc)
- [src/sim/drain.hh](src/sim/drain.hh)
- [src/sim/init.cc](src/sim/init.cc)
- [src/sim/init.hh](src/sim/init.hh)
- [src/sim/main.cc](src/sim/main.cc)
- [src/sim/sim_object.cc](src/sim/sim_object.cc)
- [src/sim/sim_object.hh](src/sim/sim_object.hh)
- [src/sim/stat_register.hh](src/sim/stat_register.hh)
- [util/slicc](util/slicc)

</details>



This page provides definitions and technical details for gem5-specific terminology, domain concepts, and abbreviations. It serves as a reference for onboarding engineers to navigate the codebase and understand the underlying architectural abstractions.

## Core Framework Concepts

### SimObject
The fundamental building block of a gem5 simulation. Every significant component (CPU, Cache, Bus, etc.) is a `SimObject`.
*   **Implementation**: Defined in C++ as `gem5::SimObject` [src/python/m5/SimObject.py:1-40]().
*   **Python Integration**: Every C++ `SimObject` has a corresponding Python class used for configuration and parameterization [src/python/m5/SimObject.py:82-110](). The `MetaSimObject` metaclass handles the creation and validation of these Python classes [src/python/m5/SimObject.py:132-164]().
*   **Lifecycle**: Python creates the hierarchy, and `m5.instantiate()` triggers the C++ object creation via the `create()` method generated by the build system [src/python/m5/simulate.py:1-50]().

### ThreadContext (TC)
An abstract interface representing the state of a single hardware thread (e.g., registers, PC, memory pointers).
*   **Role**: It provides a way for non-CPU objects (like a System Call emulator or a Debugger) to access and modify CPU state without knowing the specific CPU model implementation [src/cpu/thread_context.hh:1-100]().
*   **ISA Interface**: The `ISA` class interacts with the `ThreadContext` to manage architectural state like Control Status Registers (CSRs) [src/arch/arm/isa.cc:169-182]().

## Memory System Jargon

### Packet & Request
gem5 splits a memory transaction into two entities:
1.  **Request**: Contains the static attributes of a transaction (virtual address, physical address, PC that initiated it, stream ID) [src/mem/request.hh:1-100]().
2.  **Packet**: Contains the dynamic state of a transaction as it moves through the memory hierarchy (data payload, command type, sender state) [src/mem/packet.hh:70-153]().

### MSHR (Miss Status Holding Register)
A structure used in caches to track outstanding misses.
*   **Function**: If a request misses in the cache, an MSHR is allocated to track the request until the data returns from a lower level. It allows "miss-under-miss" parallelism [src/mem/cache/mshr.hh:1-60]().
*   **Target List**: Each MSHR can track multiple requests to the same cache line (coalescing) using a list of `Target` objects [src/mem/cache/mshr.cc:1-50]().

### Classic vs. Ruby
*   **Classic Memory**: A simplified, highly performant memory system using C++ ports and direct function calls for timing [src/mem/cache/cache.cc:1-47](). The `Cache` class [src/mem/cache/cache.hh:70-71]() and `BaseCache` class [src/mem/cache/base.hh:82-119]() are central to this system.
*   **Ruby**: A detailed, domain-specific language (SLICC) based memory system used for complex cache coherence protocol modeling (e.g., MESI, MOESI, CHI) [src/mem/ruby/system/RubySystem.hh:1-50]().

### Sequencer (Ruby)
In the Ruby memory system, the `Sequencer` is the component that interfaces between a CPU/DMA port and the Ruby cache hierarchy. It handles the conversion of gem5 `Packets` into Ruby `Requests` [src/mem/ruby/system/Sequencer.cc:65-145]().

## CPU and Execution Concepts

### SE Mode vs. FS Mode
*   **SE (Syscall Emulation)**: Simulates a user-space application by intercepting system calls and emulating them on the host OS [src/sim/syscall_emul.hh:53-113]().
*   **FS (Full System)**: Simulates the entire hardware platform, including a real OS kernel, interrupt controllers, and peripheral devices [src/sim/system.hh:1-100]().

### DynInst (O3 CPU)
The `DynInst` (Dynamic Instruction) represents an instruction as it flows through the `O3CPU` out-of-order pipeline. It carries state such as renamed registers, its position in the ROB, and execution results [src/cpu/o3/dyn_inst.hh:1-100]().

### ExecContext
A temporary interface provided by a CPU model to the ISA-specific execution code. It allows an instruction's `execute()` method to read/write registers and memory [src/cpu/simple/exec_context.hh:1-50]().

## Build System and Infrastructure

### SCons & SConscript
gem5 uses SCons as its build engine.
*   **SConstruct**: The top-level build script [SConstruct:1-67](). It defines global build options and initiates the build process.
*   **SConscript**: Local scripts in subdirectories that define source files, SimObjects, and compiler flags [src/SConscript:1-53](). The `PySource` class in `src/SConscript` is used to add Python source files to packages, and `SimObject` is a specialized `PySource` for SimObject definitions [src/SConscript:100-160]().

### SimObject Parameter Generation
The build system parses Python `SimObject` definitions and generates C++ structs to hold parameters.
*   **Source**: `sim_object_param_struct_hh.py` generates the `params/*.hh` files [src/SConscript:172-180]().

## Mapping Concepts to Code

### Diagram 1: Memory Transaction Flow
This diagram maps the natural language "Memory Request" to the specific C++ classes and data flow involved in a cache access.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CPU Instruction"] --> B["Memory Access"]
    end

    subgraph "Code Entity Space"
        B --> C["gem5::Request (src/mem/request.hh)"]
        C --> D["gem5::Packet (src/mem/packet.hh)"]
        D -- "send to" --> E["gem5::Cache::access() (src/mem/cache/cache.cc)"]
        E --> F{"Cache Hit?"}
        F -- "No" --> G["gem5::MSHR (src/mem/cache/mshr.hh)"]
        G -- "allocated in" --> H["gem5::MSHRQueue (src/mem/cache/base.hh)"]
        F -- "Yes" --> I["gem5::Packet::makeResponse() (src/mem/packet.cc)"]
        I -- "return to" --> D
    end

    style C stroke-width:2px
    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources**: [src/mem/packet.hh:70-153](), [src/mem/cache/cache.cc:161-175](), [src/mem/cache/base.hh:82-144](), [src/mem/request.hh:1-100](), [src/mem/cache/mshr.hh:1-60](), [src/mem/packet.cc:1-50]()

### Diagram 2: O3 CPU Pipeline Abstractions
This diagram bridges the conceptual "Out-of-Order Pipeline" to the specific stage classes and instruction containers in the gem5 O3 model.

```mermaid
graph LR
    subgraph "O3 CPU Pipeline Stages (src/cpu/o3/cpu.cc)"
        F["gem5::o3::Fetch"] --> D["gem5::o3::Decode"]
        D --> R["gem5::o3::Rename"]
        R --> I["gem5::o3::IEW"]
        I --> C["gem5::o3::Commit"]
    end

    subgraph "Instruction Data Structures"
        DI["gem5::o3::DynInst (src/cpu/o3/dyn_inst.hh)"]
        ROB["gem5::o3::ROB (src/cpu/o3/cpu.hh)"]
        IQ["InstructionQueue (src/cpu/o3/cpu.hh)"]
    end

    DI -- "Flows through" --> F
    DI -- "Stored in" --> ROB
    DI -- "Scheduled in" --> IQ
    IQ -- "Managed by" --> I
    ROB -- "Managed by" --> C
```
**Sources**: [src/cpu/o3/cpu.cc:73-117](), [src/cpu/o3/cpu.hh:1-100](), [src/cpu/o3/dyn_inst.hh:1-100]()

### Diagram 3: ARM ISA Register Management
This diagram illustrates how ARM ISA registers are managed and accessed within gem5.

```mermaid
graph TD
    subgraph "ARM ISA Register Management"
        A["ThreadContext (src/cpu/thread_context.hh)"] --> B["ArmISA::ISA (src/arch/arm/isa.hh)"]
        B -- "Manages" --> C["miscRegs[] (RegVal array) (src/arch/arm/isa.hh)"]
        B -- "Uses" --> D["lookUpMiscReg[] (MiscReg metadata) (src/arch/arm/regs/misc.cc)"]
        B -- "Updates" --> E["intRegMap (RegId array) (src/arch/arm/isa.hh)"]
        A -- "Accesses" --> F["readMiscReg() / setMiscReg() (src/arch/arm/isa.cc)"]
        F -- "Interacts with" --> C
        F -- "Uses metadata from" --> D
        A -- "Accesses" --> G["mapIntRegId() (src/arch/arm/isa.hh)"]
        G -- "Uses" --> E
    end
```
**Sources**: [src/arch/arm/isa.hh:72-128](), [src/arch/arm/isa.cc:1-214](), [src/arch/arm/regs/misc.cc:61-140](), [src/cpu/thread_context.hh:1-100]()

## Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ISA** | Instruction Set Architecture | CPU/Decoder | [src/arch/arm/isa.hh:72-128]() |
| **TLB** | Translation Lookaside Buffer | Memory/MMU | [src/arch/arm/mmu.hh:1-50]() |
| **ROB** | Reorder Buffer | O3 CPU | [src/cpu/o3/cpu.cc:98-98]() |
| **MSHR** | Miss Status Holding Register | Cache | [src/mem/cache/mshr.hh:1-60]() |
| **VPtr** | Virtual Pointer | SE Mode/Syscalls | [src/sim/syscall_emul.hh:157-160]() |
| **EL** | Exception Level | ARM ISA | [src/arch/arm/isa.cc:111-129]() |
| **GIC** | Generic Interrupt Controller | ARM Platform | [src/arch/arm/isa.cc:64-65]() |
| **PMU** | Performance Monitoring Unit | CPU Stats | [src/arch/arm/isa.cc:45-45]() |

**Sources**: [src/arch/arm/isa.cc:1-136](), [src/cpu/o3/cpu.cc:73-117](), [src/sim/syscall_emul.hh:1-113](), [src/mem/cache/mshr.hh:1-60]()