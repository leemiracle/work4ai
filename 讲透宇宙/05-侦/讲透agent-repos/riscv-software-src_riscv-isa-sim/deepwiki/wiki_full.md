# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [disasm/disasm.ac](disasm/disasm.ac)
- [disasm/disasm.cc](disasm/disasm.cc)
- [disasm/isa_parser.cc](disasm/isa_parser.cc)
- [disasm/regnames.cc](disasm/regnames.cc)
- [riscv/arith.h](riscv/arith.h)
- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/common.h](riscv/common.h)
- [riscv/disasm.h](riscv/disasm.h)
- [riscv/encoding.h](riscv/encoding.h)
- [riscv/insn_template.cc](riscv/insn_template.cc)
- [riscv/insn_template.h](riscv/insn_template.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/isa_parser.h](riscv/isa_parser.h)
- [riscv/riscv.mk.in](riscv/riscv.mk.in)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [riscv/tracer.h](riscv/tracer.h)
- [spike_dasm/spike_dasm.ac](spike_dasm/spike_dasm.ac)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

Spike is the **RISC-V ISA Simulator**, implementing a functional model of one or more RISC-V hardware threads (harts) [README.md:7-7](). Named after the golden spike used to celebrate the completion of the US transcontinental railway [README.md:8-9](), Spike serves as the primary golden reference implementation for the RISC-V instruction set architecture. It provides functional simulation for software development, ISA compliance testing, debugging infrastructure via the RISC-V Debug Specification [README.md:45-46](), and performance analysis hooks such as instruction histograms and execution logs [spike_main/spike.cc:36-38]().

Spike supports a wide array of base ISAs (`RV32I/E`, `RV64I/E`) and standard instruction set extensions—including Vector (`V`), Bitmanip (`B`), Hypervisor (`H`), and Scalar Cryptography (`Zk*`) [README.md:11-86](). 

This page provides a high-level overview of Spike's architecture, simulation execution model, and configuration. For detailed information, refer to the child pages:
- **[Architecture and Components](#1.1)** — High-level architectural overview of Spike's major subsystems: processor cores, simulation orchestration, memory/device system, debug infrastructure, and host interface.
- **[Getting Started and Command-Line Usage](#1.2)** — Walkthrough of building Spike, running a target program, and core CLI options (`--isa`, memory layouts, hart counts, logging, debug ports).

Sources: `README.md:7-86](), [spike_main/spike.cc:27-98]()

---

## System Architecture

The simulation environment is organized around a top-level controller class, `sim_t`, which coordinates multiple hart instances (`processor_t`), memory regions (`abstract_mem_t`), and memory-mapped input/output (MMIO) devices through an internal bus (`bus_t`) [riscv/sim.h:31-43](), [riscv/sim.cc:44-71]().

### Component Hierarchy

Title: Spike Component Hierarchy

```mermaid
graph TB
    subgraph "Host Entry"
        MAIN["spike_main/spike.cc::main()"]
    end
    
    subgraph "Simulation Controller"
        SIM["sim_t<br/>(riscv/sim.h)"]
        HTIF["htif_t<br/>(fesvr/htif.h)"]
        BUS["bus_t<br/>(riscv/devices.h)"]
    end
    
    subgraph "Hart Instances"
        PROC["processor_t<br/>(riscv/processor.h)"]
        MMU["mmu_t<br/>(riscv/mmu.h)"]
        STATE["state_t<br/>(riscv/processor.h)"]
    end
    
    subgraph "Memory and MMIO Devices"
        MEM["abstract_mem_t<br/>Target Memory"]
        CLINT["clint_t<br/>(riscv/devices.h)"]
        PLIC["plic_t<br/>(riscv/devices.h)"]
        UART["ns16550_t<br/>(riscv/devices.h)"]
        DEBUGMOD["debug_module_t<br/>(riscv/debug_module.h)"]
    end
    
    MAIN -->|"creates"| SIM
    SIM --|"inherits"| HTIF
    SIM -->|"owns"| BUS
    SIM -->|"manages"| PROC
    
    PROC -->|"has_a"| MMU
    PROC -->|"has_a"| STATE
    
    MMU -->|"mmio_load/store"| BUS
    
    BUS -->|"routes_to"| MEM
    BUS -->|"routes_to"| CLINT
    BUS -->|"routes_to"| PLIC
    BUS -->|"routes_to"| UART
    BUS -->|"routes_to"| DEBUGMOD
```

Sources: `riscv/sim.h:31-100](), [riscv/sim.cc:44-122]()

### Key Classes and Responsibilities

| Class | File | Responsibility |
|-------|------|----------------|
| `sim_t` | [riscv/sim.h:31]() | Top-level simulation controller; manages processors, memory, and devices. |
| `processor_t` | [riscv/processor.h]() | Functional model of a RISC-V hardware thread (hart). |
| `mmu_t` | [riscv/mmu.h]() | Memory Management Unit; handles address translation, TLB, and cache interactions. |
| `state_t` | [riscv/processor.h]() | Architectural state container (program counter, GPRs, CSRs). |
| `bus_t` | [riscv/devices.h]() | Address space manager routing MMIO requests to target devices. |
| `isa_parser_t` | [riscv/isa_parser.h:154]() | Parses and validates RISC-V ISA feature strings (e.g., `rv64imafdc`). |

For details, see [Architecture and Components](#1.1).

Sources: `riscv/sim.h:31-100](), [riscv/isa_parser.h:154-192](), [riscv/cfg.h:77-102]()

---

## Execution Model and Scheduling

Spike executes simulated harts using a time-sliced round-robin scheduling loop managed by `sim_t` [riscv/sim.h:78-110](). Each hart executes a discrete quantum of instructions before control yields to the next hart and system devices are updated [riscv/sim.cc:106-163]().

### Simulation Execution Sequence

Title: Simulation Execution Flow

```mermaid
sequenceDiagram
    participant Main as spike_main/spike.cc
    participant Sim as sim_t (riscv/sim.h)
    participant Proc as processor_t (riscv/processor.h)
    participant MMU as mmu_t (riscv/mmu.h)
    participant Bus as bus_t (riscv/devices.h)

    Main->>Sim: sim_t::run()
    loop Simulation Loop
        Sim->>Sim: step(INTERLEAVE)
        loop For each hart
            Sim->>Proc: step(n)
            Proc->>MMU: load_insn(pc)
            MMU-->>Proc: instruction bytes
            Proc->>Proc: execute_insn_fast()
            opt MMIO Access
                MMU->>Bus: mmio_load() / mmio_store()
                Bus-->>MMU: data
            end
        end
        Sim->>Bus: Tick system devices
    end
    Sim-->>Main: Exit Code
```

Sources: `riscv/sim.h:78-110](), [riscv/sim.cc:106-163]()

For details on instruction decoding, execution pipelines, trap handling, and MMU operation, see [Architecture and Components](#1.1).

---

## Getting Started and Command-Line Usage

Spike is built using a modular C++ configuration workflow [README.md:104-116](). Below is a summary of typical build steps and execution commands. For advanced build configurations, testing targets, and command-line options, refer to [Getting Started and Command-Line Usage](#1.2).

### Building Spike

```bash
$ mkdir build
$ cd build
$ ../configure --prefix=$RISCV
$ make
$ [sudo] make install
```
Sources: `README.md:104-116]()

### Running a Program

To simulate a compiled RISC-V ELF binary using the RISC-V Proxy Kernel (`pk`):
```bash
$ spike pk hello
```
To launch Spike in interactive debugging mode (`-d`):
```bash
$ spike -d pk hello
```
Sources: `README.md:140-182]()

For comprehensive details on command-line flags (`--isa`, `-p`, `-m`, `--halted`, `--log`), environment setup, and verification suites, see [Getting Started and Command-Line Usage](#1.2).

Sources: `README.md:104-214](), [spike_main/spike.cc:27-98]()

---

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [fesvr/device.cc](fesvr/device.cc)
- [fesvr/device.h](fesvr/device.h)
- [fesvr/elf.h](fesvr/elf.h)
- [fesvr/elf2hex.cc](fesvr/elf2hex.cc)
- [fesvr/elfloader.cc](fesvr/elfloader.cc)
- [fesvr/elfloader.h](fesvr/elfloader.h)
- [fesvr/fesvr.ac](fesvr/fesvr.ac)
- [fesvr/htif.cc](fesvr/htif.cc)
- [fesvr/htif.h](fesvr/htif.h)
- [fesvr/htif_pthread.h](fesvr/htif_pthread.h)
- [fesvr/memif.cc](fesvr/memif.cc)
- [fesvr/memif.h](fesvr/memif.h)
- [fesvr/option_parser.h](fesvr/option_parser.h)
- [fesvr/rfb.cc](fesvr/rfb.cc)
- [fesvr/rfb.h](fesvr/rfb.h)
- [fesvr/syscall.cc](fesvr/syscall.cc)
- [fesvr/syscall.h](fesvr/syscall.h)
- [fesvr/tsi.h](fesvr/tsi.h)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/rom.cc](riscv/rom.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [riscv/simif.h](riscv/simif.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

This section provides a high-level architectural overview of Spike's major subsystems and how they interact to simulate a RISC-V machine. It identifies the key components, their responsibilities, and the primary code entities that implement them.

For detailed information about specific components:
- Processor implementation details: see **Core Processor Implementation (Section 2)**
- Simulation orchestration and device models: see **Simulation Environment (Section 3)**
- ISA configuration and instruction decoding: see **ISA and Instruction Support (Section 4)**
- Debug infrastructure implementation: see **Debug Infrastructure (Section 5)**

Sources: [spike_main/spike.cc:27-99](), [riscv/sim.h:29-127]()

## System Architecture Overview

Spike implements a functional RISC-V ISA simulator with a modular, layered architecture. At the top level, `sim_t` orchestrates one or more `processor_t` instances (harts) [spike_main/spike.cc:107-112](), each containing its own `state_t` (architectural registers and CSRs) [riscv/processor.h:79](), `mmu_t` (address translation, TLB, and PMP checking) [riscv/processor.h:363](), and instruction execution pipeline [riscv/execute.cc:206](). Memory accesses route through `bus_t` to memory regions (`mem_t`) and memory-mapped devices [spike_main/spike.cc:113-115](). External interfaces include `debug_module_t` for interactive debugging and `htif_t` for host-target communication (system calls, proxy I/O) [riscv/sim.cc:70]().

### Major Components and Their Relationships

Instruction execution and system state management are partitioned into distinct classes to allow for flexible configuration of extensions, privilege modes, and debug facilities.

Title: Spike System Architecture
```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["spike_main() <br/> spike_main/spike.cc:26"]
        CLI["Option Parser <br/> fesvr/option_parser.h"]
    end
    
    subgraph "Simulation Core"
        SIM["sim_t <br/> Main Simulator <br/> riscv/sim.h:29"]
        CFG["cfg_t <br/> Configuration <br/> riscv/cfg.h:32"]
        DTB["Device Tree Blob <br/> libfdt / dts.cc"]
    end
    
    subgraph "Processor Implementation"
        PROC["processor_t <br/> RISC-V Hart <br/> riscv/processor.h:234"]
        STATE["state_t <br/> Architectural State <br/> riscv/processor.h:79"]
        MMU["mmu_t <br/> TLB & PMP <br/> riscv/mmu.h:96"]
        EXEC["execute_insn <br/> riscv/execute.cc:161"]
        TRIGGERS["triggers::trigger_t <br/> riscv/triggers.h:76"]
        VU["vectorUnit_t <br/> riscv/vector_unit.h:16"]
    end
    
    subgraph "Memory System"
        BUS["bus_t <br/> Address Router <br/> riscv/devices.h:17"]
        MEM["mem_t <br/> Main Memory <br/> riscv/devices.h:60"]
        CLINT["clint_t <br/> Timer Controller <br/> riscv/clint.cc"]
        PLIC["plic_t <br/> Interrupt Controller <br/> riscv/plic.cc"]
        UART["ns16550_t <br/> Serial Device <br/> riscv/ns16550.cc"]
    end
    
    subgraph "Debug & Host Interface"
        DEBUG["debug_module_t <br/> riscv/debug_module.h:77"]
        HTIF["htif_t <br/> Host Interface <br/> fesvr/htif.h:35"]
        SYSCALL["syscall_t <br/> Proxy Syscalls <br/> fesvr/syscall.h:23"]
    end
    
    MAIN --> CLI
    CLI --> CFG
    MAIN --> SIM
    CFG --> SIM
    
    SIM --> PROC
    SIM --> BUS
    SIM --> DEBUG
    SIM -.inherits.-> HTIF
    
    PROC --> STATE
    PROC --> MMU
    PROC --> TRIGGERS
    PROC --> VU
    
    MMU --> BUS
    BUS --> MEM
    BUS --> CLINT
    BUS --> PLIC
    BUS --> UART
    
    HTIF --> SYSCALL
```

**Component Interactions:**
- `sim_t` inherits from `htif_t` [riscv/sim.h:29](), bridging the simulation environment with the Host-Target Interface.
- `processor_t` executes instructions via the `step(size_t n)` method [riscv/execute.cc:206](), which manages the transition between fast-path execution and logged/debug execution.
- `mmu_t` handles all memory accesses, performing TLB lookups [riscv/mmu.h:115]() and triggering page table walks on misses [riscv/mmu.cc:91-111]().
- `bus_t` acts as the central interconnect, routing physical addresses to devices [spike_main/spike.cc:113-116]().

Sources: [spike_main/spike.cc:26-99](), [riscv/sim.h:29-127](), [riscv/processor.h:79-234](), [riscv/mmu.h:96-126](), [riscv/execute.cc:161-243]()

## Core Components

### Processor Implementation (processor_t)

The `processor_t` class [riscv/processor.h:234-438]() represents a single RISC-V hardware thread (hart). It inherits from `abstract_device_t` to allow integration into system bus simulations [riscv/processor.h:234]().

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| Architectural State | `state_t` | [riscv/processor.h:79]() | PC, XPR, FPR, and CSR storage |
| Memory Management | `mmu_t*` | [riscv/processor.h:363]() | Address translation, TLB management, and PMP checks |
| ISA Configuration | `isa_parser_t` | [riscv/processor.h:243]() | Parsing and tracking enabled ISA extensions |
| Vector Unit | `vectorUnit_t VU` | [riscv/vector_unit.h:16]() | State for the 'V' extension (VLEN, vtype, vl) |
| Trigger Module | `triggers::module_t TM` | [riscv/triggers.h:76]() | Hardware breakpoints and watchpoints |

**Construction and Initialization:**
The constructor [riscv/processor.cc:33-86]() initializes the MMU, configures physical memory protection (PMP), registers base instructions, and loads custom extensions specified by the ISA string.

**Key Methods:**
- `step(size_t n)`: The main instruction fetch-decode-execute loop [riscv/execute.cc:206]().
- `put_csr(int which, reg_t val)`: Writes a value to a CSR with appropriate side effects [riscv/processor.cc:611]().
- `get_csr(int which, insn_t insn, bool write, bool peek)`: Reads a CSR value with permission checking [riscv/processor.h:254]().

Sources: [riscv/processor.h:234-438](), [riscv/processor.cc:33-86](), [riscv/execute.cc:206-243]()

### Architectural State (state_t)

The `state_t` structure [riscv/processor.h:79-231]() encapsulates the register files and control/status registers of the hart.

Title: Hart State and CSR Mapping
```mermaid
graph LR
    subgraph "state_t Registers"
        PC["reg_t pc <br/> riscv/processor.h:85"]
        XPR["regfile_t XPR <br/> riscv/processor.h:86"]
        FPR["regfile_t FPR <br/> riscv/processor.h:87"]
        PRV["reg_t prv <br/> riscv/processor.h:91"]
        VIRT["bool v <br/> riscv/processor.h:95"]
    end
    
    subgraph "CSR Management"
        MAP["csrmap <br/> unordered_map<reg_t, csr_t_p> <br/> riscv/processor.h:90"]
        CSR_INST["csr_t instances <br/> riscv/csrs.h:30"]
    end
    
    PC --- MAP
    MAP --> CSR_INST
    PRV --> CSR_INST
    VIRT --> CSR_INST
```

**CSR Organization:** CSRs are implemented as polymorphic subclasses of `csr_t` stored in an unordered map [riscv/processor.h:90](). This design enables complex behaviors (such as virtualized shadow copies for hypervisor mode) by overriding methods like `unlogged_write` [riscv/csrs.h:55]().

Sources: [riscv/processor.h:79-231](), [riscv/csrs.h:30-78](), [riscv/csrs.cc:56-61]()

### Simulation Controller (sim_t)

The `sim_t` class [riscv/sim.h:29-127]() manages the complete simulation environment.

**Responsibilities:**
1. **System Construction**: Parses Device Tree Blobs (DTB) or auto-generates a device tree to instantiate harts and memory-mapped devices [riscv/sim.cc:141-165]().
2. **Memory Routing**: Manages the `bus_t` address space routing [riscv/sim.cc:76]().
3. **Execution Coordination**: Interleaves execution across multiple harts [riscv/sim.cc:286-305]().
4. **Host Communication**: Inherits from `htif_t` to proxy system calls and standard I/O [riscv/sim.cc:55]().

Sources: [riscv/sim.h:29-127](), [riscv/sim.cc:44-165]()

### Memory Management Unit (mmu_t)

The `mmu_t` class [riscv/mmu.h:101-104]() handles virtual-to-physical address translation, physical memory protection (PMP), and performance-enhancing software caches.

**Caching Hierarchy:**
- **TLB**: Separate TLBs for instruction fetch, load, and store (`tlb_insn`, `tlb_load`, `tlb_store`) [riscv/mmu.cc:63-65]().
- **ICache**: A direct-mapped instruction cache (`icache`) accelerates fetch operations [riscv/mmu.cc:55-59]().
- **PTE Cache**: Caches page table entries to speed up translation walks [riscv/mmu.cc:66]().

**Address Translation:**
The `translate` function [riscv/mmu.cc:91-111]() performs page table walks when a TLB miss occurs, enforcing PMP and SPMP permission checks before returning the physical address [riscv/mmu.cc:101-110]().

Sources: [riscv/mmu.h:101-126](), [riscv/mmu.cc:33-111]()

### Memory Bus and Device System (bus_t)

The `bus_t` class [riscv/devices.h:17-54]() acts as the memory-mapped I/O interconnect.

**Device Interface:**
All attachable devices (such as memory regions, the Core-Local Interruptor `clint_t`, Platform-Level Interrupt Controller `plic_t`, and UART `ns16550_t`) inherit from `abstract_device_t` [riscv/abstract_device.h:7](), implementing virtual `load` and `store` methods.

Sources: [riscv/devices.h:17-54](), [riscv/abstract_device.h:7-16]()

## Debug Infrastructure

Spike features a robust debugging subsystem compliant with the RISC-V Debug Specification:
- **Debug Module**: `debug_module_t` [riscv/sim.h:70]() implements DMI registers, debug RAM/ROM execution, and abstract commands.
- **JTAG Transport**: `jtag_dtm_t` and `remote_bitbang_t` [riscv/sim.cc:8]() enable external debuggers to connect via TCP/IP or remote bitbang protocols.
- **Trigger System**: The `triggers::trigger_t` hierarchy [riscv/triggers.h:76]() supports hardware breakpoints, watchpoints, and instruction counting (`icount`).

Sources: [riscv/sim.h:29-127](), [riscv/triggers.h:76-151](), [riscv/sim.cc:8-71]()

---

# Page: Getting Started and Command-Line Usage

# Getting Started and Command-Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [config.h.in](config.h.in)
- [configure](configure)
- [configure.ac](configure.ac)
- [customext/customext.ac](customext/customext.ac)
- [customext/customext.mk.in](customext/customext.mk.in)
- [customext/dummy_rocc_test.c](customext/dummy_rocc_test.c)
- [disasm/disasm.mk.in](disasm/disasm.mk.in)
- [fesvr/byteorder.h](fesvr/byteorder.h)
- [fesvr/fesvr.mk.in](fesvr/fesvr.mk.in)
- [riscv-riscv.pc.in](riscv-riscv.pc.in)
- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/riscv.ac](riscv/riscv.ac)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [spike_dasm/spike-dasm.cc](spike_dasm/spike-dasm.cc)
- [spike_dasm/spike_dasm.mk.in](spike_dasm/spike_dasm.mk.in)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)
- [spike_main/spike_main.ac](spike_main/spike_main.ac)
- [spike_main/spike_main.mk.in](spike_main/spike_main.mk.in)
- [spike_main/termios-xspike.cc](spike_main/termios-xspike.cc)
- [spike_main/xspike.cc](spike_main/xspike.cc)

</details>



This leaf page details how to build the Spike RISC-V ISA Simulator from source using the Modular C++ Build System (MCPPBS), configure simulation parameters, execute target programs, and leverage command-line options. It bridges high-level user workflows with core orchestration classes such as `sim_t`, `cfg_t`, and `processor_t`.

---

## 1. Building Spike from Source

Spike uses an autotools-based Modular C++ Build System (MCPPBS) configured via `configure.ac` [configure.ac:1-134]() and built using `Makefile.in` [Makefile.in:1-33](). 

To build and install Spike locally:
```bash
mkdir build
cd build
../configure --prefix=$PWD/install
make -j$(nproc)
make install
```

The build configuration process scans for platform capabilities (such as `__int128_t` support in `configure.ac` [configure.ac:82-84]() and Boost libraries [configure.ac:101-103]()) and compiles subprojects including `fesvr`, `riscv`, `disasm`, and `spike_main` [configure.ac:112]().

Diagram: Build System Orchestration to Code Entities
```mermaid
graph TD
    A["configure.ac"] -->|Generates| B["Makefile"]
    C["Makefile.in"] -->|Processed by| B
    B -->|Compiles Subprojects| D["spike_main/spike.cc"]
    B -->|Compiles Library| E["libriscv.a"]
    D -->|Links with| E
    
    subgraph "Code Entity Space"
    D
    E
    end

    Sources: [configure.ac:1-134](), [Makefile.in:1-33]()
```

Sources: [configure.ac:1-134](), [Makefile.in:1-33]()

---

## 2. Program Execution and Simulation Initialization

When executing a target binary (commonly wrapped by the RISC-V Proxy Kernel `pk`), the entry point `spike_main/spike.cc` processes command-line host options, populates a `cfg_t` configuration structure, and instantiates the main simulation orchestrator `sim_t` [spike_main/spike.cc:26-94](), [riscv/sim.h:30-42]().

Diagram: Initialization Data Flow and Component Instantiation
```mermaid
graph TD
    CLI["spike [host options] target_program"] -->|Parsed by| Main["spike_main/spike.cc"]
    Main -->|Configures| Cfg["cfg_t (riscv/cfg.h)"]
    Main -->|Constructs| Sim["sim_t (riscv/sim.cc)"]
    Sim -->|Instantiates harts| Proc["processor_t (riscv/processor.h)"]
    Sim -->|Loads ELF / HTIF| Target["Target Program (e.g., pk)"]

    subgraph "Code Entity Space"
    Main
    Cfg
    Sim
    Proc
    end

    Sources: [spike_main/spike.cc:26-94](), [riscv/sim.h:30-42](), [riscv/cfg.h:77-100]()
```

Sources: [spike_main/spike.cc:26-94](), [riscv/sim.h:30-42](), [riscv/cfg.h:77-100]()

---

## 3. Key Command-Line Options Reference

Spike provides extensive command-line options to configure harts, memory layouts, ISA extensions, and logging behaviors. These options map directly to fields within `cfg_t` [riscv/cfg.h:77-100]() and parameters passed to the `sim_t` constructor [riscv/sim.cc:44-54]().

| Option Flag | Description | Internal Mapping / Code Reference |
| :--- | :--- | :--- |
| `-p<n>` | Simulate `<n>` processor harts [spike_main/spike.cc:31]() | `cfg_t::hartids` vector size [riscv/cfg.h:98]() |
| `-m<n>` | Provide `<n>` MiB of target memory [spike_main/spike.cc:32]() | `cfg_t::mem_layout` [riscv/cfg.h:89]() |
| `-m<a:m,...>` | Specify custom base addresses and sizes [spike_main/spike.cc:33-34]() | `mem_cfg_t` instances [riscv/cfg.h:39-61]() |
| `--isa=<name>` | RISC-V ISA string (e.g., `rv64gc`) [spike_main/spike.cc:45]() | `cfg_t::isa` parsed by `isa_parser_t` [riscv/sim.cc:151]() |
| `--priv=<mode>` | Supported privilege modes (`m`, `mu`, `msu`) [spike_main/spike.cc:48]() | `cfg_t::priv` [riscv/cfg.h:85]() |
| `-l` | Generate instruction execution log [spike_main/spike.cc:37]() | `sim_t::configure_log()` [riscv/sim.h:54]() |
| `-d` | Enter interactive debug mode on start [spike_main/spike.cc:35]() | `sim_t::interactive()` [riscv/sim.h:131]() |
| `--halted` | Start harts in a halted state for external debuggers [spike_main/spike.cc:42]() | `sim_t` constructor `halted` parameter [riscv/sim.cc:44]() |
| `--rbb-port=<port>` | Listen on port for remote bitbang JTAG [spike_main/spike.cc:65]() | `sim_t::set_remote_bitbang()` [riscv/sim.h:57-59]() |

Sources: [spike_main/spike.cc:26-94](), [riscv/sim.h:30-168](), [riscv/cfg.h:77-100]()

---

## 4. Interactive Debugging and Execution Logging

When launched with `-d`, Spike invokes `sim_t::interactive()`, presenting an interactive command-line prompt (`(spike)`) implemented in `riscv/interactive.cc` [riscv/interactive.cc:109-131](). This environment allows users to inspect registers, examine memory, and single-step harts.

Execution traces generated via `-l` or `--log=<name>` can be parsed using auxiliary tools such as `spike_main/spike-log-parser.cc`, which uses regular expressions to extract disassemblies and match opcodes [spike_main/spike-log-parser.cc:39-60]().

Diagram: Interactive Debug Control Flow
```mermaid
graph TD
    CLI["spike -d bin/prog"] -->|Invokes| SimInteractive["sim_t::interactive() (riscv/sim.cc)"]
    SimInteractive -->|Reads Input via readline| InteractiveLoop["readline() (riscv/interactive.cc)"]
    InteractiveLoop -->|Dispatches Command| RegInspect["interactive_reg / interactive_mem"]
    RegInspect -->|Accesses State| ProcState["processor_t / state_t"]

    subgraph "Code Entity Space"
    SimInteractive
    InteractiveLoop
    ProcState
    end

    Sources: [riscv/sim.h:131](), [riscv/interactive.cc:109-131](), [spike_main/spike-log-parser.cc:39-60]()
```

Sources: [riscv/sim.h:131](), [riscv/interactive.cc:109-131](), [spike_main/spike-log-parser.cc:39-60]()

---

# Page: Core Processor Implementation

# Core Processor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



## Purpose and Scope

This document describes the `processor_t` class and associated subsystems that implement the functional model of a RISC-V hart (hardware thread) in Spike. The processor executes instructions, maintains architectural state, manages virtual memory, processes traps, and handles control and status registers (CSRs). As a parent page, this document provides a high-level architectural overview and links to detailed child pages for each subsystem.

For details on specific subsystems, see:
- [Processor State and Lifecycle](#2.1) — Explain the `state_t` structure, processor initialization, reset behavior, and the overall lifecycle of a simulated hart
- [Instruction Execution Pipeline](#2.2) — Detail the instruction fetch-decode-execute cycle, including fast path vs slow path execution, instruction decoding, and the execution of individual instructions
- [Memory Management Unit (MMU)](#2.3) — Document the `mmu_t` class: virtual-to-physical address translation, TLB operation, page table walking, instruction caching, and PMP checks
- [Control and Status Registers (CSRs)](#2.4) — Explain the CSR system architecture: `csr_t` class hierarchy, specialized CSR implementations (`mstatus`, `mip`, `mie`, `satp`, PMP registers), and CSR access control
- [Trap and Exception Handling](#2.5) — Document the `trap_t` hierarchy, synchronous exceptions, asynchronous interrupts, trap delegation, and the trap handling flow including CSR updates
- [Debug Trigger System](#2.6) — Explain the `triggers::module_t` implementation for hardware breakpoints and watchpoints, including `mcontrol`, `icount`, and `etrigger` types
- [Privilege Levels and Virtualization](#2.7) — Document RISC-V privilege modes (M/S/U), virtualization support (H extension), privilege transitions via `mret`/`sret`/`dret`, and virtual memory fence operations
- [Interrupt Controllers and IMSIC](#2.8) — Document the Advanced Interrupt Architecture support inside the hart: `imsic_t` interrupt files, MSI delivery, and how they interact with CSRs and the APLIC device model

Sources: `[riscv/processor.h:234-428]()`, `[riscv/processor.cc:33-86]()`

## Class Architecture

The central simulation entity is `processor_t`, defined in `[riscv/processor.h:234](),` which inherits from `abstract_device_t` to support memory-mapped local interactions. It encapsulates architectural state (`state_t`), memory management (`mmu_t`), ISA parsing (`isa_parser_t`), vector execution units (`vectorUnit_t`), and debug triggers (`triggers::module_t`).

Title: processor_t Component Relationship Diagram
```mermaid
classDiagram
    class processor_t {
        +state_t state
        +mmu_t* mmu
        +isa_parser_t isa
        +cfg_t* cfg
        +simif_t* sim
        +vectorUnit_t VU
        +triggers__module_t TM
        +imsic_t_p imsic
        +step(n) void
        +reset() void
        +get_csr(int) reg_t
        +put_csr(int, reg_t) void
    }
    
    class state_t {
        +reg_t pc
        +regfile_t~reg_t, NXPR, true~ XPR
        +regfile_t~freg_t, NFPR, false~ FPR
        +csrmap unordered_map
        +reg_t prv
        +bool v
        +reset() void
    }
    
    class mmu_t {
        +load(addr) T
        +store(addr, val) void
        +translate(access_info, len) reg_t
        +flush_tlb() void
    }
    
    class isa_parser_t {
        +extension_enabled(ext) bool
        +get_max_xlen() unsigned
    }
    
    processor_t *-- state_t : "manages"
    processor_t *-- mmu_t : "manages"
    processor_t *-- isa_parser_t : "manages"
```
Sources: `[riscv/processor.h:79-231]()`, `[riscv/processor.h:234-260]()`

## Subsystem Overview

### Processor State and Lifecycle
The architectural state of a RISC-V hart is encapsulated in `state_t` (`[riscv/processor.h:79-231]()`). It contains integer registers (`XPR`), floating-point registers (`FPR`), program counter (`pc`), privilege levels (`prv`, `v`), and control/status registers stored in `csrmap`. Hart lifecycle operations—such as initialization, reset vectors (`DEFAULT_RSTVEC`), and register clearing—are coordinated via `state_t::reset` (`[riscv/processor.cc:105-133]()`) and `processor_t::reset` (`[riscv/processor.cc:155-178]()`).
For details, see [Processor State and Lifecycle](#2.1).

Sources: `[riscv/processor.h:79-231]()`, `[riscv/processor.cc:105-178]()`

### Instruction Execution Pipeline
The core simulation loop runs inside `processor_t::step(size_t n)` (`[riscv/execute.cc:206-340]()`). It distinguishes between a fast path (`execute_insn_fast`) for regular execution and a slow path (`execute_insn_logged`) when debugging, logging, or tracing are active (`[riscv/execute.cc:161-203]()`). Instructions are looked up using pre-decoded function pointers (`insn_func_t`) matching the instruction bit patterns.
For details, see [Instruction Execution Pipeline](#2.2).

Title: Instruction Execution Flow Diagram
```mermaid
graph TD
    STEP["processor_t::step(n)"`[riscv/execute.cc:206]()`] --> CHECK_SLOW["processor_t::slow_path()"`.slow_path()`[riscv/execute.cc:199]()`]
    CHECK_SLOW -->|Fast Path| FETCH_FAST["mmu_t::load_insn()"]
    CHECK_SLOW -->|Slow Path| FETCH_SLOW["mmu_t::fetch_slow_path()"`.fetch_slow_path()`[riscv/mmu.cc:125]()`]
    FETCH_FAST --> EXEC_FAST["execute_insn_fast()"[riscv/execute.cc:161]()]
    FETCH_SLOW --> EXEC_SLOW["execute_insn_logged()"[riscv/execute.cc:164]()]
    EXEC_FAST --> ADVANCE["Advance PC & Instret"]
    EXEC_SLOW --> ADVANCE
```
Sources: `[riscv/execute.cc:161-240]()`, `[riscv/mmu.cc:125-155]()`

### Memory Management Unit (MMU)
The `mmu_t` class (`[riscv/mmu.h:101-661]()`) manages virtual-to-physical address translation, translation lookaside buffers (TLBs), page table walking (`walk()`), physical memory protection (PMP) checks, and instruction caching (`flush_icache()`). It also integrates memory tracing and atomic memory operations (`amo()`).
For details, see [Memory Management Unit (MMU)](#2.3).

Sources: `[riscv/mmu.h:101-150]()`, `[riscv/mmu.cc:33-91]()`

### Control and Status Registers (CSRs)
The CSR architecture is structured around the abstract base class `csr_t` (`[riscv/csrs.h:30-78]()`), with derived classes like `basic_csr_t`, `virtualized_csr_t`, and specialized implementations for `mstatus`, `mip`, `mie`, `satp`, and PMP registers. Permissions are verified prior to access, raising illegal instruction or virtual instruction traps when appropriate (`[riscv/csrs.cc:34-51]()`).
For details, see [Control and Status Registers (CSRs)](#2.4).

Sources: `[riscv/csrs.h:30-200]()`, `[riscv/csrs.cc:26-51]()`

### Trap and Exception Handling
Traps—including synchronous exceptions and asynchronous interrupts—are managed via exception objects (`trap_t` hierarchy). When a trap occurs, privilege transitions, EPC updates (`mepc`/`sepc`), cause recording (`mcause`/`scause`), and vector redirection (`mtvec`/`stvec`) are executed.
For details, see [Trap and Exception Handling](#2.5).

Sources: `[riscv/processor.h:6-6]()`, `[riscv/processor.cc:1-100]()`

### Debug Trigger System
Hardware breakpoints, watchpoints, and instruction counting are driven by the `triggers::trigger_t` classes (`[riscv/triggers.h:76-151]()`). They process matching conditions for memory accesses (`detect_memory_access_match`), instruction count triggers (`detect_icount_fire`), and debug mode transitions.
For details, see [Debug Trigger System](#2.6).

Sources: `[riscv/triggers.h:76-151]()`, `[riscv/triggers.cc:20-106]()`

### Privilege Levels and Virtualization
Spike simulates Machine (`PRV_M`), Supervisor (`PRV_S`), and User (`PRV_U`) privilege modes, alongside virtualization extensions (H extension) providing Virtual Supervisor (VS) and Virtual User (VU) modes. Privilege level shifts and virtual memory fence operations are tracked in `state.prv` and `state.v`.
For details, see [Privilege Levels and Virtualization](#2.7).

Sources: `[riscv/processor.h:79-156]()`, `[riscv/processor.cc:111-115]()`

### Interrupt Controllers and IMSIC
Advanced Interrupt Architecture (AIA) support is implemented via `imsic_t` and `imsic_file_t` (`[riscv/imsic.h:41-76]()`). These components manage interrupt files, Message Signaled Interrupts (MSIs), pending bits (`eip`), enable bits (`eie`), and integration with processor CSRs and APLIC device models.
For details, see [Interrupt Controllers and IMSIC](#2.8).

Sources: `[riscv/imsic.h:41-76]()`, `[riscv/imsic.cc:1-100]()`

---

# Page: Processor State and Lifecycle

# Processor State and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/entropy_source.h](riscv/entropy_source.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



## Purpose and Scope

This page documents the initialization, configuration, architectural state management, and execution control interfaces of the `processor_t` and `state_t` classes [riscv/processor.h:79-260](). It covers how a RISC-V hart is constructed, reset, initialized across control and status registers (CSRs), and advanced through simulation cycles. For instruction execution mechanics, see [Instruction Execution Pipeline](#2.2). For memory management specifics, see [Memory Management Unit (MMU)](#2.3). For CSR implementation details, see [Control and Status Registers (CSRs)](#2.4).

Sources: [riscv/processor.h:79-260]()

---

## Core Components and Architectural Relationship

The simulation of a RISC-V hart centers around two primary classes defined in `processor.h`: `processor_t` (representing the execution engine, bus interface, and extension coordinator) and `state_t` (representing the architectural register file, privilege state, and CSR map).

**Diagram: Processor and State Entity Relationship**

```mermaid
graph TB
    subgraph "Code Entity Space"
        PROC["processor_t"]
        STATE["state_t"]
        ISA["isa_parser_t"]
        MMU["mmu_t"]
        VU["vectorUnit_t"]
        TM["triggers::module_t"]
        IMSIC["imsic_t"]
        
        PROC -->|"state"| STATE
        PROC -->|"isa"| ISA
        PROC -->|"mmu"| MMU
        PROC -->|"VU"| VU
        PROC -->|"TM"| TM
        PROC -->|"imsic"| IMSIC
        
        STATE -->|"XPR / FPR"| REGS["Architectural Registers"]
        STATE -->|"csrmap"| CSRS["CSR Instances (csr_t)"]
        STATE -->|"prv / v"| PRIV["Privilege & Virtualization"]
    end
```

Sources: [riscv/processor.h:79-231](), [riscv/processor.h:234-260]()

---

## Processor Construction

The `processor_t` constructor initializes a single RISC-V hart instance, setting up ISA parsing, vector configuration, memory management units, trigger modules, and initial reset states [riscv/processor.cc:33-86]().

**Diagram: Hart Construction Sequence**

```mermaid
sequenceDiagram
    participant Caller as sim_t
    participant Proc as processor_t
    participant ISA as isa_parser_t
    participant MMU as mmu_t
    participant State as state_t
    
    Caller->>Proc: "processor_t(...)"
    Proc->>ISA: "isa_parser_t(isa_str, priv_str)"
    ISA-->>Proc: "parsed extensions, max_xlen"
    Proc->>MMU: "new mmu_t(...)"
    Proc->>Proc: "set_pmp_granularity(), set_pmp_num()"
    alt Smaia or Ssaia enabled
        Proc->>Proc: "imsic = std::make_shared<imsic_t>(...)"
    end
    Proc->>Proc: "reset()"
    Proc->>State: "state.reset(this, max_isa)"
    State->>State: "csr_init()"
    Proc->>Proc: "register_base_instructions()"
    Proc->>Proc: "register_extension(...)"
```

Sources: [riscv/processor.cc:33-86]()

**Key Construction Parameters and Validation Steps:**
- **Vector Extension Check:** The constructor verifies host support for `__int128` if vector extensions or `Zacas` are enabled [riscv/processor.cc:48-57]().
- **Vector Unit Configuration:** Initializes `VU.VLEN`, `VU.ELEN`, `VU.TE`, and `VU.vlenb` [riscv/processor.cc:60-63]().
- **MMU Allocation:** Instantiates `mmu_t` with target endianness and cache block size [riscv/processor.cc:66]().
- **PMP & AIA Setup:** Configures Physical Memory Protection parameters and constructs `imsic_t` interrupt files when Smaia/Ssaia extensions are present [riscv/processor.cc:68-77]().

Sources: [riscv/processor.cc:33-86]()

---

## Architectural State (`state_t`)

The `state_t` structure [riscv/processor.h:79-231]() holds all architectural storage elements of a hart. 

| Field / Group | Type | Purpose / Code Reference |
|---|---|---|
| `pc` | `reg_t` | Program counter [riscv/processor.h:85]() |
| `XPR` | `regfile_t<reg_t, NXPR, true>` | Integer register file ($x_0$ through $x_{31}$) [riscv/processor.h:86]() |
| `FPR` | `regfile_t<freg_t, NFPR, false>` | Floating-point register file ($f_0$ through $f_{31}$) [riscv/processor.h:87]() |
| `csrmap` | `std::unordered_map<reg_t, csr_t_p>` | Map of CSR addresses to polymorphic `csr_t` smart pointers [riscv/processor.h:90]() |
| `prv`, `prev_prv` | `reg_t` | Current and previous privilege levels (`PRV_M`, `PRV_S`, `PRV_U`) [riscv/processor.h:91-92]() |
| `v`, `prev_v` | `bool` | Current and previous virtualization modes [riscv/processor.h:95-96]() |
| `debug_mode` | `bool` | Flag indicating active debug mode execution [riscv/processor.h:167]() |
| `single_step` | enum (`STEP_NONE`, `STEP_STEPPING`, `STEP_STEPPED`) | Single-stepping control state machine [riscv/processor.h:212-216]() |

Sources: [riscv/processor.h:79-231]()

---

## State Reset Behavior

Hart reset is handled cooperatively by `processor_t::reset()` [riscv/processor.cc:155-178]() and `state_t::reset()` [riscv/processor.cc:105-133]().

**Diagram: Reset Flow**

```mermaid
graph TB
    subgraph "Code Execution Space"
        P_RESET["processor_t::reset()"]
        S_RESET["state_t::reset()"]
        CSR_INIT["state_t::csr_init()"]
        FLUSH["mmu_t::flush_tlb()"]
    end
    
    P_RESET --> S_RESET
    S_RESET -->|"Set PC to DEFAULT_RSTVEC"| S1["pc = 0x1000"]
    S_RESET -->|"Reset Registers"| S2["XPR.reset(), FPR.reset()"]
    S_RESET -->|"Set Privilege"| S3["prv = prev_prv = PRV_M, v = false"]
    S_RESET --> CSR_INIT
    P_RESET --> FLUSH
    P_RESET -->|"Initialize PMP0 if n_pmp > 0"| PMP["put_csr(CSR_PMPADDR0, ~0)"]
    P_RESET -->|"Reset custom extensions"| EXT["extension->reset()"]
    P_RESET -->|"Notify simulator"| SIM["sim->proc_reset(id)"]
```

Sources: [riscv/processor.cc:105-133](), [riscv/processor.cc:155-178]()

**Reset Initializers Table:**
- **Program Counter (`pc`):** Initialized to `DEFAULT_RSTVEC` (`0x1000`) [riscv/processor.cc:107]().
- **Privilege Mode:** Defaults to Machine mode (`PRV_M`), virtualization disabled (`v = false`) [riscv/processor.cc:111-112]().
- **PMP Configuration:** If `n_pmp > 0`, region 0 is initialized to be fully permissive (`PMP_R | PMP_W | PMP_X | PMP_NAPOT`) for backwards compatibility [riscv/processor.cc:163-168]().

Sources: [riscv/processor.cc:105-133](), [riscv/processor.cc:155-178]()

---

## Control and Status Register Initialization (`csr_init`)

During `state_t::reset()`, `csr_init()` instantiates and registers all standard and extension-specific CSRs into `state.csrmap` [riscv/csr_init.cc:23-146]().

- **Base Architecture CSRs:** Instantiates `misa`, `mstatus`, `mepc`, `mtval`, `mtvec`, `mcause`, and scratch registers [riscv/csr_init.cc:29-42]().
- **XLEN-Dependent Width Handling:** On 32-bit targets (`xlen == 32`), registers low and high halves (`rv32_low_csr_t`, `rv32_high_csr_t`) for 64-bit registers like `mstatus`, `minstret`, and `mcycle` [riscv/csr_init.cc:32-34](), [riscv/csr_init.cc:55-60]().
- **Counters and Performance Monitors:** Sets up `minstret`, `mcycle`, `time`, HPM counters, and their configuration registers conditional on extensions such as `EXT_ZICNTR` and `EXT_SMCNTRPMF` [riscv/csr_init.cc:44-105]().
- **Virtualization and Interrupt Proxies:** Registers supervisor/hypervisor CSR views (`sip`, `sie`, `hip`, `hie`, `vsip`, `vsie`) using accessor proxies [riscv/csr_init.cc:118-146]().

Sources: [riscv/csr_init.cc:23-146]()

---

## Stepping Interface and Execution Loop

The simulation loop is driven by `processor_t::step(size_t n)`, which executes `n` instructions while monitoring halt requests, debug mode triggers, and slow-path conditions [riscv/execute.cc:206-289]().

**Slow-Path Execution Triggers:**
Hart execution falls back from the fast instruction path to `slow_path()` when debugging, single-stepping, commit logging, PC histogramming, interrupt waiting (`WFI`), or trigger checking is active [riscv/execute.cc:199-203]().

```cpp
bool processor_t::slow_path() const
{
  return debug || state.single_step != state.STEP_NONE || state.debug_mode ||
         log_commits_enabled || histogram_enabled || is_waiting_for_interrupt() || check_triggers_icount;
}
```

Sources: [riscv/execute.cc:199-203](), [riscv/execute.cc:206-289]()

---

## Commit Logging and State Tracking

When commit logging is enabled (`enable_log_commits()`), `processor_t` records architectural mutations per instruction [riscv/execute.cc:164-197]().

- **Log Containers:** 
  - `state.log_reg_write`: Maps packed register identifiers to written values [riscv/processor.h:218]().
  - `state.log_mem_read` / `state.log_mem_write`: Vectors of memory access tuples `(address, value, size)` [riscv/processor.h:219-220]().
- **Register Identifier Encoding:** Register updates are tagged in `log_reg_write` using the format `(regnum << 4) | type`, where `type` distinguishes integer (`0`), floating-point (`1`), vector (`2`), and CSR (`4`) writes [riscv/execute.cc:89-116]().

Sources: [riscv/processor.h:218-220](), [riscv/execute.cc:62-151](), [riscv/execute.cc:164-197]()

---

# Page: Instruction Execution Pipeline

# Instruction Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [ci-tests/test-dret-pelp.cc](ci-tests/test-dret-pelp.cc)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/decode_macros.h](riscv/decode_macros.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/c_add.h](riscv/insns/c_add.h)
- [riscv/insns/c_addi.h](riscv/insns/c_addi.h)
- [riscv/insns/c_j.h](riscv/insns/c_j.h)
- [riscv/insns/c_jalr.h](riscv/insns/c_jalr.h)
- [riscv/insns/c_jr.h](riscv/insns/c_jr.h)
- [riscv/insns/c_li.h](riscv/insns/c_li.h)
- [riscv/insns/c_lui.h](riscv/insns/c_lui.h)
- [riscv/insns/c_mv.h](riscv/insns/c_mv.h)
- [riscv/insns/dret.h](riscv/insns/dret.h)
- [riscv/insns/hfence_gvma.h](riscv/insns/hfence_gvma.h)
- [riscv/insns/hfence_vvma.h](riscv/insns/hfence_vvma.h)
- [riscv/insns/jal.h](riscv/insns/jal.h)
- [riscv/insns/jalr.h](riscv/insns/jalr.h)
- [riscv/insns/mret.h](riscv/insns/mret.h)
- [riscv/insns/sfence_vma.h](riscv/insns/sfence_vma.h)
- [riscv/insns/sret.h](riscv/insns/sret.h)
- [riscv/insns/wfi.h](riscv/insns/wfi.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)
- [riscv/v_ext_macros.h](riscv/v_ext_macros.h)
- [riscv/vector_unit.cc](riscv/vector_unit.cc)
- [riscv/vector_unit.h](riscv/vector_unit.h)

</details>



## Purpose and Scope

This document details the instruction execution pipeline within a single RISC-V hart simulated by Spike. It covers the fetch-decode-execute cycle implemented by the `processor_t` class [riscv/processor.h:234](), including instruction cache management in `mmu_t` [riscv/mmu.h:101](), opcode decoding via `insn_desc_t` [riscv/processor.h:35](), and the dispatch mechanism that routes instructions to their implementations. 

For information about memory management and address translation during instruction fetch, see [Memory Management Unit (MMU)](2.3). For details about trap handling when execution encounters exceptions, see [Trap and Exception Handling](2.5). For the architectural state managed by the processor, see [Processor State and Lifecycle](2.1).

Sources: [riscv/processor.h:233-260](), [riscv/execute.cc:205-280](), [riscv/mmu.h:101-109]()

## Overview of the Execution Pipeline

The instruction execution pipeline consists of three main stages: **fetch**, **decode**, and **execute**. The pipeline operates in a loop driven by `processor_t::step()` [riscv/execute.cc:206](), which executes a specified number of instructions. Spike implements an optimized two-path execution model: a **fast path** (`execute_insn_fast`) for maximum performance and a **slow path** (`execute_insn_logged`) that supports debugging, logging, and trigger checking [riscv/execute.cc:161-197]().

### Main Execution Loop Structure

Title: Execution Pipeline Architecture and Control Flow

```mermaid
graph TD
    STEP["processor_t::step"] --> SLOW_CHECK{"processor_t::slow_path"}
    SLOW_CHECK -->|"true"| SLOW_LOOP["SlowPathExecutionLoop"]
    SLOW_CHECK -->|"false"| FAST_LOOP["FastPathExecutionLoop"]
    
    FAST_LOOP --> FETCH_FAST["mmu_t::access_icache"]
    FETCH_FAST --> EXEC_FAST["execute_insn_fast"]
    
    SLOW_LOOP --> FETCH_SLOW["mmu_t::fetch_slow_path"]
    FETCH_SLOW --> CHECK_TRIGGERS["mmu_t::check_triggers"]
    CHECK_TRIGGERS --> EXEC_SLOW["execute_insn_logged"]
    EXEC_SLOW --> COMMIT_LOG["commit_log_print_insn"]
    
    EXEC_FAST --> ADVANCE["AdvancePC"]
    COMMIT_LOG --> ADVANCE
    
    ADVANCE --> INTERRUPT{"PendingInterrupt"}
    INTERRUPT -->|"Yes"| TRAP_HANDLER["take_trap"]
    INTERRUPT -->|"No"| STEP
    TRAP_HANDLER --> STEP
```

Sources: [riscv/execute.cc:206-280](), [riscv/execute.cc:199-203]()

The `processor_t::slow_path()` method determines which execution mode to use based on the current simulator state [riscv/execute.cc:199-203](). When debugging features are disabled, the fast path bypasses logging, trigger checking, and disassembly for optimal performance.

Sources: [riscv/execute.cc:199-203]()

## Instruction Fetch

Instruction fetch retrieves instruction parcels from memory and manages caching to minimize translation overhead. The MMU maintains a direct-mapped instruction cache (`icache`) that stores both the decoded instruction bits and a function pointer to the instruction's implementation.

### Instruction Cache Structure

Title: Instruction Cache and Parcel Data Structures

```mermaid
graph LR
    PC["ProgramCounterPC"] --> INDEX["IndexCalculation"]
    INDEX --> ICACHE["icacheArray"]
    ICACHE --> ENTRY["icache_entry_t"]
    ENTRY --> TAG["tag: reg_t"]
    ENTRY --> NEXT["next: icache_entry_t*"]
    ENTRY --> DATA["data: insn_fetch_t"]
    DATA --> FUNC["func: insn_func_t"]
    DATA --> INSN["insn: insn_t"]
    
    TAG -.->|"Compare with PC"| PC
```

Sources: [riscv/mmu.h:47-51](), [riscv/mmu.h:96-103](), [riscv/mmu.h:41-45]()

### Fetch Flow

| Step | Function | Description |
|------|----------|-------------|
| 1 | `access_tlb(tlb_insn, ...)` | Check TLB for instruction fetch permissions and host address [riscv/mmu.cc:127]() |
| 2 | `fetch_slow_path(vaddr)` | Handle TLB misses, triggers, and MMIO fetches [riscv/mmu.cc:125-155]() |
| 3 | `perform_intrapage_fetch` | Retrieve instruction parcel via host pointer or `mmio_fetch` [riscv/mmu.cc:113-123]() |
| 4 | `refill_tlb` | Update TLB entries and flush `icache` tags to maintain consistency [riscv/mmu.cc:151]() |
| 5 | Return `insn_fetch_t` | Contains both instruction bits and implementation function pointer [riscv/mmu.h:46-50]() |

Sources: [riscv/mmu.cc:113-155](), [riscv/mmu.h:46-50]()

The `insn_fetch_t` structure returned by `mmu_t` contains:
- `insn_func_t func`: A function pointer to the instruction's implementation (e.g., `fast_rv64i`) [riscv/processor.h:27](), [riscv/mmu.h:48]().
- `insn_t insn`: The raw instruction bits wrapped in a helper class [riscv/mmu.h:49](), [riscv/decode.h:72]().

Sources: [riscv/mmu.h:46-50](), [riscv/processor.h:27](), [riscv/decode.h:72-78]()

## Instruction Decoding

Instruction decoding maps instruction bit patterns to their implementations. Spike uses `insn_desc_t` descriptors [riscv/processor.h:35]() and opcode maps to route instructions to the correct implementation function based on the current `XLEN` and execution mode.

### Opcode Map Architecture

The `insn_desc_t` structure contains eight different implementations of each instruction to support different execution modes (fast vs. logged, RV32 vs. RV64, and base vs. E extension) [riscv/processor.h:35-63]():

Title: Instruction Descriptor Variant Mapping

```mermaid
graph LR
    INSN_DESC["insn_desc_t"] --> FAST_RV32I["fast_rv32i"]
    INSN_DESC --> FAST_RV64I["fast_rv64i"]
    INSN_DESC --> FAST_RV32E["fast_rv32e"]
    INSN_DESC --> FAST_RV64E["fast_rv64e"]
    INSN_DESC --> LOGGED_RV32I["logged_rv32i"]
    INSN_DESC --> LOGGED_RV64I["logged_rv64i"]
    INSN_DESC --> LOGGED_RV32E["logged_rv32e"]
    INSN_DESC --> LOGGED_RV64E["logged_rv64e"]
```

Sources: [riscv/processor.h:35-63]()

The `insn_t` class provides helper methods to extract fields like `rd`, `rs1`, `rs2`, and various immediates (e.g., `i_imm`, `uj_imm`) from the raw instruction bits [riscv/decode.h:72-101]().

Sources: [riscv/decode.h:72-101]()

## Instruction Execution

Once an instruction is decoded, it is executed by calling the function pointer obtained from the fetch stage. Spike implements two distinct execution paths optimized for different use cases.

### Fast Path Execution

The fast path (`execute_insn_fast`) is designed for maximum simulation speed when debugging features are disabled [riscv/execute.cc:161-163]():

Title: Fast Path Execution Sequence

```mermaid
sequenceDiagram
    participant Step as processor_t::step
    participant MMU as mmu_t
    participant Exec as execute_insn_fast
    participant Impl as insn_func_t
    
    Step->>MMU: access_icache(pc)
    MMU-->>Step: insn_fetch_t{func, insn}
    Step->>Exec: execute_insn_fast(proc, pc, fetch)
    Exec->>Impl: fetch.func(proc, fetch.insn, pc)
    Impl-->>Exec: next_pc
    Exec-->>Step: next_pc
    Step->>Step: update_histogram(pc)
    Step->>Step: state.pc = next_pc
```

Sources: [riscv/execute.cc:161-163](), [riscv/execute.cc:206-280]()

### Slow Path Execution

The slow path (`execute_insn_logged`) supports full instrumentation and debugging [riscv/execute.cc:164-197]():

Title: Slow Path Execution Sequence

```mermaid
sequenceDiagram
    participant Step as processor_t::step
    participant Exec as execute_insn_logged
    participant Log as commit_log_print_insn
    participant Impl as insn_func_t
    
    Step->>Step: commit_log_reset
    Step->>Step: commit_log_stash_privilege
    
    Step->>Exec: execute_insn_logged(proc, pc, fetch)
    Exec->>Impl: fetch.func(proc, fetch.insn, pc)
    
    Note over Impl: Instruction execution logs:<br/>- Register writes<br/>- Memory accesses<br/>- CSR updates
    
    Impl-->>Exec: next_pc
    
    alt log_commits_enabled
        Exec->>Log: commit_log_print_insn(proc, pc, insn)
    end
    
    Exec-->>Step: next_pc
```

Sources: [riscv/execute.cc:164-197](), [riscv/execute.cc:10-151]()

### Commit Logging

When `log_commits_enabled` is true, the simulator records all architectural state changes [riscv/processor.h:248-249](). These are stored in `state_t` during execution [riscv/processor.h:79-228]():

| Field | Type | Contents |
|-------|------|----------|
| `log_reg_write` | `commit_log_reg_t` | Map of register writes (`XPR`, `FPR`, `VU`, `CSR`) [riscv/processor.h:73](), [riscv/processor.h:218]() |
| `log_mem_read` | `commit_log_mem_t` | Vector of memory read operations [riscv/processor.h:76](), [riscv/processor.h:219]() |
| `log_mem_write` | `commit_log_mem_t` | Vector of memory write operations [riscv/processor.h:76](), [riscv/processor.h:220]() |

Sources: [riscv/execute.cc:62-151](), [riscv/processor.h:73-76](), [riscv/processor.h:218-220]()

## Trigger and Breakpoint System

Spike checks for triggers (hardware breakpoints and watchpoints) during the execution cycle via `triggers::module_t` and `mmu_t::check_triggers()` [riscv/mmu.cc:202-222]().

### Trigger Detection Flow

1. **Instruction Triggers:** Checked during `fetch_slow_path` via `check_triggers` with `OPERATION_EXECUTE` [riscv/mmu.cc:135-138](), [riscv/triggers.h:12]().
2. **Memory Triggers:** Checked within `mmu_t` during `load`, `store`, or `amo` operations using `check_triggers()` [riscv/mmu.cc:202-222]().
3. **Trigger Matching:** The `detect_memory_access_match` function evaluates if an address/data combination matches a configured trigger [riscv/triggers.h:96-97]().

Sources: [riscv/mmu.cc:135-138](), [riscv/mmu.cc:202-222](), [riscv/triggers.h:96-97]()

If a trigger matches with `TIMING_BEFORE`, it throws an exception immediately [riscv/triggers.h:46-48](). If `TIMING_AFTER` is used, Spike checks triggers after instruction retirement [riscv/triggers.h:29](), [riscv/execute.cc:231]().

Sources: [riscv/triggers.h:28-55](), [riscv/execute.cc:229-232]()

## Execution Path Selection

The choice between fast and slow paths is determined by `processor_t::slow_path()` [riscv/execute.cc:199-203]():

Title: Slow Path Condition Evaluation

```mermaid
graph TD
    CHECK["processor_t::slow_path"] --> DEBUG{"debug || single_step || debug_mode"}
    DEBUG -->|"Yes"| SLOW["SlowPath"]
    DEBUG -->|"No"| LOG_COMMITS{"log_commits_enabled"}
    
    LOG_COMMITS -->|"Yes"| SLOW
    LOG_COMMITS -->|"No"| HISTOGRAM{"histogram_enabled"}
    
    HISTOGRAM -->|"Yes"| SLOW
    HISTOGRAM -->|"No"| INTERRUPT{"is_waiting_for_interrupt"}
    
    INTERRUPT -->|"Yes"| SLOW
    INTERRUPT -->|"No"| TRIGGERS{"check_triggers_icount"}
    
    TRIGGERS -->|"Yes"| SLOW
    TRIGGERS -->|"No"| FAST["FastPath"]
```

Sources: [riscv/execute.cc:199-203]()

## Instruction Implementation Macros

Instruction implementations use macros defined in `decode_macros.h` to interact with processor state and execute operations:

- `READ_REG(reg)`: Reads from the integer register file `XPR` [riscv/processor.h:86]().
- `WRITE_REG(reg, value)`: Writes to `XPR` and logs the write if commit logging is enabled [riscv/processor.h:86]().
- `MMU`: Accesses the `mmu_t` instance for memory operations [riscv/processor.h:257]().
- `require_privilege(p)`: Throws an illegal instruction trap if the current privilege mode is insufficient [riscv/csrs.h:34-51]().

Sources: [riscv/processor.h:86](), [riscv/processor.h:257](), [riscv/csrs.h:34-51]()

---

# Page: Memory Management Unit (MMU)

# Memory Management Unit (MMU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/hinval_gvma.h](riscv/insns/hinval_gvma.h)
- [riscv/insns/hinval_vvma.h](riscv/insns/hinval_vvma.h)
- [riscv/insns/lr_d.h](riscv/insns/lr_d.h)
- [riscv/insns/lr_w.h](riscv/insns/lr_w.h)
- [riscv/insns/sc_d.h](riscv/insns/sc_d.h)
- [riscv/insns/sc_w.h](riscv/insns/sc_w.h)
- [riscv/insns/sfence_inval_ir.h](riscv/insns/sfence_inval_ir.h)
- [riscv/insns/sfence_w_inval.h](riscv/insns/sfence_w_inval.h)
- [riscv/insns/sinval_vma.h](riscv/insns/sinval_vma.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



The `mmu_t` class manages virtual-to-physical address translation, TLB caching, page table walking, physical memory protection (PMP) checks, instruction caching, and memory-mapped I/O (MMIO) routing for each simulated hart in Spike.

## 1. Overview and Architecture

The `mmu_t` class serves as the hart's interface to the memory subsystem. It coordinates address translation across various RISC-V virtual memory schemes (Sv32, Sv39, Sv48, Sv57, and hypervisor-extended two-stage translation), enforces access controls, and optimizes performance via dedicated instruction and translation caches.

### Diagram: MMU Subsystem to Code Entity Mapping
```mermaid
graph TD
    subgraph "System Architecture"
        VirtualMemory["Virtual Address Translation"]
        TranslationCache["Translation Lookaside Buffers"]
        ProtectionChecks["Memory & PMP Protection"]
        InstructionCache["Instruction Caching"]
    end

    subgraph "Code Entity Space"
        mmu_class["mmu_t<br>[riscv/mmu.h:101]"]
        tlb_structs["tlb_entry_t / dtlb_entry_t<br>[riscv/mmu.h:58-66]"]
        pmp_func["pmp_ok() / translate()<br>[riscv/mmu.cc:71,488]"]
        icache_structs["icache_entry_t<br>[riscv/mmu.h:52-56]"]
    end

    VirtualMemory --> mmu_class
    TranslationCache --> tlb_structs
    ProtectionChecks --> pmp_func
    InstructionCache --> icache_structs
```
Sources: [riscv/mmu.h:52-101](), [riscv/mmu.cc:71]()

---

## 2. Address Translation

Virtual-to-physical address translation is driven by `mmu_t::translate()` [riscv/mmu.cc:91-111](), which invokes page table traversal (`walk()`) when a translation lookaside buffer miss occurs.

### 2.1 Translation and Walk Flow

### Diagram: Translation Control Flow
```mermaid
sequenceDiagram
    participant Proc as "processor_t<br>[riscv/processor.h:234]"
    participant Load as "mmu_t::load&lt;T&gt;<br>[riscv/mmu.h:112]"
    participant TLB as "mmu_t::access_tlb<br>[riscv/mmu.cc:358]"
    participant Trans as "mmu_t::translate<br>[riscv/mmu.cc:91]"
    participant PMP as "mmu_t::pmp_ok<br>[riscv/mmu.cc:488]"

    Proc->>Load: "Request load access"
    Load->>TLB: "access_tlb(tlb_load, addr)"
    alt "TLB Hit"
        TLB-->>Load: "Return host_addr (Fast Path)"
    else "TLB Miss"
        Load->>Trans: "translate(access_info, len)"
        Trans->>PMP: "pmp_ok(paddr, len, type, mode)"
        PMP-->>Trans: "Permission Verified"
        Trans-->>Load: "Physical Address (paddr)"
    end
```
Sources: [riscv/processor.h:234](), [riscv/mmu.h:112](), [riscv/mmu.cc:91](), [riscv/mmu.cc:358](), [riscv/mmu.cc:488]()

The translation flow proceeds as follows:
1. `access_tlb()` performs a tag check against the virtual address [riscv/mmu.h:115]().
2. On a miss, `translate()` calls `walk()` to traverse the page table hierarchy defined by the active `satp` (or `hgatp`/`vsatp` for hypervisor modes) [riscv/mmu.cc:101-103]().
3. Physical Memory Protection (`pmp_ok()`) and optional enhanced physical memory protection (`spmp_ok()`) validate access permissions [riscv/mmu.cc:104-109]().

Sources: [riscv/mmu.cc:91-111]()

---

## 3. Translation Lookaside Buffer (TLB)

To avoid recurring page table walks, `mmu_t` maintains direct-mapped TLB structures defined in [riscv/mmu.h:58-66]().

### 3.1 TLB Data Structures and Methods

| Structure / Function | Purpose | Code Reference |
|----------------------|---------|----------------|
| `tlb_entry_t` | Contains `host_addr` and target `target_addr` | [riscv/mmu.h:58-61]() |
| `dtlb_entry_t` | Pairs a `tlb_entry_t` with a virtual address `tag` | [riscv/mmu.h:63-66]() |
| `tlb_insn`, `tlb_load`, `tlb_store` | Dedicated cache arrays for instruction fetches, loads, and stores | [riscv/mmu.cc:63-65]() |
| `flush_tlb()` | Clears all TLB entries and invalidates the instruction cache | [riscv/mmu.cc:61-69]() |

Sources: [riscv/mmu.h:58-66](), [riscv/mmu.cc:61-69]()

---

## 4. Instruction Fetch and Caching

Instruction fetching uses the `icache` subsystem to cache decoded instruction metadata and avoid repeated decoding overhead.

- **`icache_entry_t`**: Stores the tag, pointer to next entry, and an `insn_fetch_t` structure holding the instruction decoding function pointer (`insn_func_t`) and raw instruction bits [riscv/mmu.h:52-56]().
- **`fetch_slow_path()`**: Handles instruction TLB misses, trigger checks (`check_triggers_fetch`), and TLB refills [riscv/mmu.cc:125-155]().
- **`flush_icache()`**: Resets all instruction cache tags to `-1` [riscv/mmu.cc:55-59]().

Sources: [riscv/mmu.cc:55-155](), [riscv/mmu.h:52-56]()

---

## 5. Physical Memory Protection (PMP)

Once a physical address is resolved, `mmu_t::pmp_ok()` checks permissions against the processor's PMP configuration registers (`pmpcfg` and `pmpaddr`).

- **Matching Modes**: Supports Top of Range (`TOR`), Naturally Aligned 4-byte (`NA4`), and Naturally Aligned Power of Two (`NAPOT`) [riscv/csrs.cc:124-128]().
- **Access Verification**: Validates read, write, and execute permissions (`R`, `W`, `X`), respect for lock bits (`L`), and machine mode memory protection settings (`mseccfg`) [riscv/csrs.cc:204-209]().

Sources: [riscv/csrs.cc:124-128](), [riscv/csrs.cc:204-209]()

---

## 6. Memory Access Implementation

Memory operations are implemented via template methods on `mmu_t` to handle varying data widths and special access requirements:

- **Loads & Stores**: `load<T>()` and `store<T>()` check alignment and test the TLB fast path before invoking `load_slow_path()` or `store_slow_path()` [riscv/mmu.h:112-121](), [riscv/mmu.h:156-166]().
- **Atomics (AMO)**: `amo<T, op>()` performs read-modify-write sequences while converting load exceptions into store exceptions when required [riscv/mmu.h:209-217]().
- **Shadow Stack**: `ss_load<T>()`, `ss_store<T>()`, and `ssamoswap()` implement Zicfiss shadow stack operations with dedicated misalignment checks [riscv/mmu.h:145-148](), [riscv/mmu.h:175-179](), [riscv/mmu.h:220-226]().
- **MMIO Routing**: Unmapped physical addresses fall back to `sim->mmio_load()` or `sim->mmio_store()` [riscv/mmu.cc:167-180]().

Sources: [riscv/mmu.h:112-226](), [riscv/mmu.cc:167-180]()

---

## 7. Hardware Triggers Integration

The MMU integrates with the debug trigger module (`TM`) to intercept memory operations:

- **`check_triggers()`**: Evaluates memory access execution, load, or store operations against active trigger registers [riscv/mmu.cc:210-222]().
- **Timing Control**: Supports `TIMING_BEFORE` (exceptions raised immediately) and `TIMING_AFTER` (flushes TLB to fire on the subsequent instruction) [riscv/triggers.h:27-30]().

Sources: [riscv/mmu.cc:210-222](), [riscv/triggers.h:27-30]()

---

# Page: Control and Status Registers (CSRs)

# Control and Status Registers (CSRs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [ci-tests/seip-rmw.S](ci-tests/seip-rmw.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/csrrc.h](riscv/insns/csrrc.h)
- [riscv/insns/csrrci.h](riscv/insns/csrrci.h)
- [riscv/insns/csrrs.h](riscv/insns/csrrs.h)
- [riscv/insns/csrrsi.h](riscv/insns/csrrsi.h)
- [riscv/insns/csrrw.h](riscv/insns/csrrw.h)
- [riscv/insns/csrrwi.h](riscv/insns/csrrwi.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



Control and Status Registers (CSRs) control processor behavior, trap handling, memory management, and performance monitoring in Spike [riscv/csrs.h:29](). Spike implements the RISC-V CSR space via a polymorphic C++ class hierarchy rooted at `csr_t` [riscv/csrs.h:30](), with instances tracked in `state_t::csrmap` [riscv/processor.h:90]().

Sources: [riscv/csrs.h:29-78](), [riscv/processor.h:79-90]()

## The `csr_t` Class Hierarchy

The abstract base class `csr_t` defines the uniform interface for all simulated control and status registers [riscv/csrs.h:30-78](). Concrete subclasses implement specific register behaviors, such as basic storage, counter logic, virtualized views, or physical memory protection (PMP).

### Class Hierarchy Diagram

Title: "CSR Class Hierarchy"
```mermaid
classDiagram
    class csr_t {
        <<abstract>>
        +verify_permissions(insn_t insn, bool write)
        +read() reg_t
        +write(reg_t val)
        #unlogged_write(reg_t val) bool
        #log_write()
        #processor_t* proc
        #state_t* state
        +reg_t address
    }
    
    class basic_csr_t {
        -reg_t val
        +read() reg_t
        #unlogged_write(reg_t val) bool
    }

    class base_pmpaddr_csr_t {
        #reg_t val
        #uint16_t cfg
        #size_t pmpidx
        +match4(reg_t addr) bool
        +subset_match(reg_t addr, reg_t len) bool
    }

    class pmpaddr_csr_t {
        +verify_permissions(...)
        +read() reg_t
        #unlogged_write(reg_t val) bool
    }

    class virtualized_csr_t {
        #csr_t_p orig_csr
        #csr_t_p virt_csr
        +read() reg_t
        +readvirt(bool virt) reg_t
    }

    csr_t <|-- basic_csr_t
    csr_t <|-- base_pmpaddr_csr_t
    base_pmpaddr_csr_t <|-- pmpaddr_csr_t
    csr_t <|-- virtualized_csr_t
    csr_t <|-- pmpcfg_csr_t
    csr_t <|-- mseccfg_csr_t
    csr_t <|-- epc_csr_t
    csr_t <|-- tvec_csr_t
```
Sources: [riscv/csrs.h:30-197]()

- **`basic_csr_t`**: Manages standard read/write XLEN-bit state variables [riscv/csrs.h:83-95]().
- **`virtualized_csr_t`**: Switches between standard and virtualized register instances based on `state->v` [riscv/csrs.h:189-200]().
- **`base_pmpaddr_csr_t` & `pmpaddr_csr_t`**: Implement PMP address matching, TOR (Top of Range), NAPOT, and NA4 modes [riscv/csrs.h:97-155]().

Sources: [riscv/csrs.h:30-200]()

## Specialized CSR Implementations

Spike implements complex architectural registers with dedicated subclasses to handle side effects, hardware constraints, and privilege interactions:

- **`mstatus_csr_t`**: Manages global interrupt enables (`MIE`, `SIE`, `UIE`), privilege stacks (`MPP`, `SPP`), and extension status (such as `FS`, `VS`, `XS`) [riscv/processor.h:99]().
- **`mip_csr_t` & `mie_csr_t`**: Handle interrupt pending and interrupt enable bitmasks, coordinating external, timer, and software interrupts across machine and supervisor levels [riscv/csr_init.cc:107-108]().
- **`virtualized_csr_t` (e.g., `satp`, `stvec`, `sscratch`)**: Dynamically routes reads and writes to either the hypervisor-controlled or virtualized guest shadow registers depending on `state->v` [riscv/csrs.h:189-200]().
- **`mseccfg_csr_t`**: Implements Machine Security Configuration parameters including Machine Lockdown (`MML`), Machine Memory Protection Write Protection (`MMWP`), and Read/Write Lock Bypass (`RLB`) [riscv/csrs.h:166-177]().

Sources: [riscv/csrs.h:166-200](), [riscv/csr_init.cc:107-108](), [riscv/processor.h:99]()

## CSR Access Control and Permission Verification

Before executing any read or write on a CSR via instructions like `CSRRW` or `CSRRS`, Spike invokes `csr_t::verify_permissions()` [riscv/csrs.cc:34-51]().

```mermaid
graph TD
    Start[“verify_permissions(insn, write)”] --> CheckExt{“Extension Enabled? (S / H)”}
    CheckExt -- "No" --> RaiseIllegal[“throw trap_illegal_instruction”]
    CheckExt -- "Yes" --> CheckRO{“Write & Read-Only?”}
    CheckRO -- "Yes" --> RaiseIllegal
    CheckRO -- "No" --> CheckPriv{“Current prv >= csr_priv?”}
    CheckPriv -- "No" --> CheckVirt{“state->v == true and csr_priv <= PRV_HS?”}
    CheckVirt -- "Yes" --> RaiseVirt[“throw trap_virtual_instruction”]
    CheckVirt -- "No" --> RaiseIllegal
    CheckPriv -- "Yes" --> Allow[“Access Allowed”]
```
Sources: [riscv/csrs.cc:34-51]()

Sources: [riscv/csrs.cc:34-51]()

## Data Flow and Execution Integration

When the simulation pipeline executes a CSR instruction, it interacts with `processor_t` access wrappers which route the request to the underlying `csr_t` instance inside `state_t::csrmap` [riscv/processor.h:90]().

Title: "CSR Access Data Flow"
```mermaid
graph TD
    subgraph "Instruction Execution Space"
        Insn[“insn_t (e.g. CSRRW)”]
        RegFile[“regfile_t XPR”]}
    end

    subgraph "Processor Entity — processor_t"
        GetCSR[“processor_t::get_csr()”]
        PutCSR[“processor_t::put_csr()”]
    end

    subgraph "State Entity — state_t"
        CsrMap[“state_t::csrmap”]}
    end

    subgraph "CSR Implementation Space"
        CsrBase[“csr_t Instance”]
        Verify[“csr_t::verify_permissions()”]
        Read[“csr_t::read()”]
        Write[“csr_t::unlogged_write()”]
        Log[“csr_t::log_write()”]
    end

    Insn -->|“Read value”| GetCSR
    GetCSR --> CsrMap
    CsrMap --> CsrBase
    CsrBase --> Verify
    Verify --> Read
    Read --> GetCSR
    
    Insn -->|“Write value”| PutCSR
    PutCSR --> CsrMap
    CsrMap --> CsrBase
    CsrBase --> Write
    Write --> Log
    Log --> CommitLog[“state_t::log_reg_write”]
```
Sources: [riscv/processor.cc:611-635](), [riscv/csrs.cc:34-61](), [riscv/processor.h:90]()

Sources: [riscv/processor.cc:611-635](), [riscv/csrs.cc:34-61](), [riscv/processor.h:90]()

## Initialization and MMU Integration

During hart reset, `state_t::csr_init()` constructs and registers all supported standard, extension-specific, and custom CSRs into `csrmap` [riscv/csr_init.cc:23-230](). 

The CSR system is tightly coupled with the memory management unit (`mmu_t`). Writes to translation and protection registers immediately invalidate cached address mappings:
- **`satp` / `hgatp` writes**: Invoke `mmu->flush_tlb()` to clear translation lookaside buffers.
- **`pmpaddr` / `pmpcfg` writes**: Flush the TLB to enforce updated physical memory access rules [riscv/csrs.cc:200]().

Sources: [riscv/csr_init.cc:23-230](), [riscv/csrs.cc:200]()

---

# Page: Trap and Exception Handling

# Trap and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/c_ebreak.h](riscv/insns/c_ebreak.h)
- [riscv/insns/ebreak.h](riscv/insns/ebreak.h)
- [riscv/insns/ecall.h](riscv/insns/ecall.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/trap.h](riscv/trap.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



## Purpose and Scope

This page documents Spike's implementation of the RISC-V trap and exception handling mechanism, including synchronous exceptions, asynchronous interrupts, privilege mode transitions, and trap return instructions. It covers the `processor_t::take_trap()` and `processor_t::take_interrupt()` methods defined in `riscv/processor.cc` that implement the architectural behavior specified in the RISC-V Privileged Architecture specification.

For information about hardware-assisted breakpoints and watchpoints that can trigger traps, see [Debug Trigger System](#2.6). For the debug module that can halt harts and enter debug mode, see [Debug Module and Registers](#5.1). For CSR access control and permission checking, see [Control and Status Registers (CSRs)](#2.4).

Sources: [riscv/processor.cc:383-529](), [riscv/trap.h:1-125]()

## Overview

Traps are control flow changes that occur in response to exceptional conditions or external requests. Spike distinguishes between two categories:

- **Synchronous Exceptions**: Caused by instruction execution (e.g., illegal instruction, page fault, breakpoint), handled by `trap_t` subclasses.
- **Asynchronous Interrupts**: Caused by external events (e.g., timer interrupt, external interrupt, software interrupt), represented via interrupt cause codes and managed by `processor_t::take_interrupt()` [riscv/processor.cc:268-315]().

All traps vector to a handler address determined by the `*tvec` CSR of the target privilege mode. The RISC-V architecture supports **trap delegation** via `medeleg`, `mideleg`, `hedeleg`, and `hideleg`, allowing M-mode to delegate certain traps to S-mode or HS-mode, and HS-mode to further delegate traps to VS-mode when the H extension is enabled [riscv/processor.cc:408-433]().

Sources: [riscv/processor.cc:253-529](), [riscv/trap.h:1-125]()

## Trap Class Hierarchy

```mermaid
classDiagram
direction TB
    class "trap_t" as TrapT {
        -reg_t which
        +cause() reg_t
        +has_gva() bool
        +has_tval() bool
        +get_tval() reg_t
        +name() string
    }
    
    class "insn_trap_t" as InsnTrapT {
        -bool gva
        -reg_t tval
    }
    
    class "mem_trap_t" as MemTrapT {
        -bool gva
        -reg_t tval
        -reg_t tval2
        -reg_t tinst
    }
    
    class "trap_illegal_instruction" as TrapIllegal {
    }
    
    class "trap_instruction_page_fault" as TrapInstPageFault {
    }
    
    class "trap_load_page_fault" as TrapLoadPageFault {
    }
    
    class "trap_store_page_fault" as TrapStorePageFault {
    }
    
    class "trap_breakpoint" as TrapBreakpoint {
    }
    
    TrapT <|-- InsnTrapT : inherits
    TrapT <|-- MemTrapT : inherits
    InsnTrapT <|-- TrapIllegal : inherits
    InsnTrapT <|-- TrapInstPageFault : inherits
    InsnTrapT <|-- TrapBreakpoint : inherits
    MemTrapT <|-- TrapLoadPageFault : inherits
    MemTrapT <|-- TrapStorePageFault : inherits
```

**Diagram: Trap Class Hierarchy and Code Mapping**

The `trap_t` base class defined in `riscv/trap.h` provides the `cause()` method that returns the trap cause code [riscv/trap.h:28-28](). Subclasses add architectural information:

- `insn_trap_t`: For instruction-related traps, includes `tval` (faulting instruction bits or address) and `gva` (guest virtual address bit) [riscv/trap.h:43-54]().
- `mem_trap_t`: For memory access traps, additionally includes `tval2` (guest physical address) and `tinst` (transformed instruction) [riscv/trap.h:56-71]().

Sources: [riscv/trap.h:17-125]()

## Exception and Interrupt Cause Codes

Spike utilizes macros and constants defined in `encoding.h` and `trap.h` to identify trap causes. The `trap_t::name()` method uses these codes to generate human-readable strings [riscv/trap.h:30-35]().

| Cause | Type | Name | Description |
|-------|------|------|-------------|
| 0 | Exception | `CAUSE_MISALIGNED_FETCH` | Instruction address misaligned |
| 1 | Exception | `CAUSE_FETCH_ACCESS` | Instruction access fault |
| 2 | Exception | `CAUSE_ILLEGAL_INSTRUCTION` | Illegal instruction |
| 3 | Exception | `CAUSE_BREAKPOINT` | Breakpoint |
| 4 | Exception | `CAUSE_MISALIGNED_LOAD` | Load address misaligned |
| 5 | Exception | `CAUSE_LOAD_ACCESS` | Load access fault |
| 6 | Exception | `CAUSE_MISALIGNED_STORE` | Store/AMO address misaligned |
| 7 | Exception | `CAUSE_STORE_ACCESS` | Store/AMO access fault |
| 8 | Exception | `CAUSE_USER_ECALL` | Environment call from U-mode |
| 9 | Exception | `CAUSE_SUPERVISOR_ECALL` | Environment call from S-mode |
| 11 | Exception | `CAUSE_MACHINE_ECALL` | Environment call from M-mode |
| 12 | Exception | `CAUSE_FETCH_PAGE_FAULT` | Instruction page fault |
| 13 | Exception | `CAUSE_LOAD_PAGE_FAULT` | Load page fault |
| 15 | Exception | `CAUSE_STORE_PAGE_FAULT` | Store/AMO page fault |
| 24 | Exception | `CAUSE_DOUBLE_TRAP` | Double trap (Smdbltrp/Ssdbltrp) |
| 0x8000... | Interrupt | `IRQ_*` | Interrupt with priority |

Sources: [riscv/trap.h:103-124](), [riscv/processor.cc:253-266]()

## Main Trap Handling Flow

```mermaid
graph TB
    subgraph "Execution Context"
        START[""Exception or Interrupt Occurs""] --> THROW[""throw trap_t(cause) in riscv/mmu.cc or insns/""]
        THROW --> CATCH[""Caught in processor_t::step() in riscv/execute.cc""]
    end

    subgraph "Trap Processing Entity"
        CATCH --> TAKETRAP[""processor_t::take_trap(trap_t& t, reg_t epc) in riscv/processor.cc""]
        TAKETRAP --> DEBUG_CHECK{""state.debug_mode?""}
        DEBUG_CHECK -->|Yes| DEBUG_HANDLER[""Jump to DEBUG_ROM_TVEC / ENTRY""]
        DEBUG_CHECK -->|No| DELEG_CHECK[""Check delegation (medeleg/mideleg/hedeleg)""]
        
        DELEG_CHECK --> DELEG{""Delegated to VS-mode?"}
        DELEG -->|Yes| VS_HANDLER[""VS-mode Trap Handler""]
        DELEG -->|No| HS_CHECK{""Delegated to HS-mode?"}
        
        HS_CHECK -->|Yes| HS_HANDLER[""HS-mode Trap Handler""]
        HS_CHECK -->|No| M_HANDLER[""M-mode Trap Handler""]
        
        VS_HANDLER --> VS_CSR[""Update vscause, vsepc, vstval, vsstatus via state_t""]
        HS_HANDLER --> HS_CSR[""Update scause, sepc, stval, sstatus, htval, htinst""]
        M_HANDLER --> M_CSR[""Update mcause, mepc, mtval, mstatus, mtval2, mtinst""]
        
        VS_CSR --> VS_VEC[""PC = vstvec vector calculation""]
        HS_CSR --> HS_VEC[""PC = stvec vector calculation""]
        M_CSR --> M_VEC[""PC = mtvec vector calculation""]
        
        VS_VEC --> PRIV[""set_privilege(PRV_S, true)""]
        HS_VEC --> PRIV2[""set_privilege(PRV_S, false)""]
        M_VEC --> PRIV3[""set_privilege(PRV_M, false)""]
    end

    DEBUG_HANDLER --> END[""Resume Simulation Loop""]
    PRIV --> END
    PRIV2 --> END
    PRIV3 --> END
```

**Diagram: Main Trap Handling Flow and Code Entities**

The `take_trap()` method in `riscv/processor.cc` implements the complete trap handling sequence including:

1. **Debug mode check**: If already in debug mode, traps result in specific jumps to debug ROM [riscv/processor.cc:387-394]().
2. **Delegation determination**: Check `medeleg`/`mideleg` and `hedeleg`/`hideleg` for delegation [riscv/processor.cc:408-433]().
3. **CSR updates**: Write `*cause`, `*epc`, `*tval`, and status registers. This involves calling `write()` or `unlogged_write()` on CSR objects stored in `state.csrmap` [riscv/processor.cc:442-528]().
4. **Handler address calculation**: Vectored mode handles offsets for interrupts by reading the `*tvec` CSR and calculating base + offset [riscv/processor.cc:440, 463, 492]().
5. **Privilege mode transition**: Update `state.prv` and `state.v` via `set_privilege()` [riscv/processor.cc:459, 487, 528]().

Sources: [riscv/processor.cc:383-529](), [riscv/csrs.cc:56-61]()

## Interrupt Processing

### Interrupt Priority and Selection

The `select_an_interrupt_with_default_priority()` method implements the fixed priority scheme defined by the RISC-V specification [riscv/processor.cc:253-266]().

```mermaid
graph LR
    MIP[""mip register state.mip->read()""] --> AND[""Bitwise AND""]
    MIE[""mie register state.mie->read()""] --> AND
    AND --> ENABLED[""enabled_interrupts""]
    
    ENABLED --> PRIORITY[""processor_t::select_an_interrupt_with_default_priority()""]
    
    PRIORITY --> ORDER[""Priority Order: 1. Nonstandard (>IRQ_LCOF) 2. MEI 3. MSI 4. MTI 5. SEI 6. SSI 7. STI 8. LCOFIP 9. VSEIP 10. VSSIP 11. VSTIP""]
    
    ORDER --> SELECTED[""Selected Interrupt Bit""]
    SELECTED --> THROW_INT[""throw trap_t(CAUSE_INTERRUPT | bit)""]
```

**Diagram: Interrupt Priority Selection**

Sources: [riscv/processor.cc:253-266]()

### Interrupt Enable Hierarchy

The `take_interrupt()` method checks interrupt conditions across M-mode, HS-mode, and VS-mode [riscv/processor.cc:268-315]().

```mermaid
graph TB
    PENDING[""pending_interrupts = mip & mie""] --> M_CHECK[""M-mode Enabled? (prv < M) || (prv==M && MIE)""]
    
    M_CHECK -->|Yes| M_INT[""M-mode Interrupts = pending & ~mideleg""]
    M_CHECK -->|No| HS_CHECK
    
    M_INT --> FOUND1{""Found?""}
    FOUND1 -->|Yes| TAKE[""processor_t::take_interrupt()""]
    FOUND1 -->|No| HS_CHECK
    
    HS_CHECK[""HS-mode Enabled? v || prv < S || (prv==S && SIE)""]
    HS_CHECK -->|Yes| HS_INT[""HS-mode Interrupts = pending & mideleg & ~hideleg""]
    HS_CHECK -->|No| VS_CHECK
    
    HS_INT --> FOUND2{""Found?""}
    FOUND2 -->|Yes| TAKE
    FOUND2 -->|No| VS_CHECK
    
    VS_CHECK[""VS-mode Enabled? v && (prv < S || (prv==S && SIE))""]
    VS_CHECK -->|Yes| VS_INT[""VS-mode Interrupts = pending & hideleg""]
    VS_CHECK -->|No| EXIT[""Return (No Interrupt)""]
    
    VS_INT --> FOUND3{""Found?""}
    FOUND3 -->|Yes| TAKE
    FOUND3 -->|No| EXIT
    
    TAKE --> THROW[""throw trap_t(CAUSE_INTERRUPT | bit)""]
```

**Diagram: Interrupt Enable Checking**

Sources: [riscv/processor.cc:268-315]()

## Trap Delegation

Spike implements trap delegation via bitmask checks against `medeleg`, `mideleg`, `hedeleg`, and `hideleg` CSRs [riscv/processor.cc:408-433]().

### Double Trap Detection

The Ssdbltrp/Smdbltrp extensions add double trap detection logic. If a trap occurs while `mstatus.MDT` or `sstatus.SDT` is set, and delegation would lead to that same mode, it triggers a Machine-mode double trap (`CAUSE_DOUBLE_TRAP`) [riscv/processor.cc:421-433](), [riscv/processor.cc:499-508]().

Sources: [riscv/processor.cc:408-433](), [riscv/processor.cc:499-508]()

## Trap Return Instructions

Spike implements `mret`, `sret`, and `dret` as specialized instruction handlers that restore processor state from saved registers:

- **MRET**: Restores privilege from `mstatus.MPP` and virtualization from `mstatus.MPV` [riscv/insns/mret.h:1-24]().
- **SRET**: Handles HS-mode vs VS-mode returns, restoring `hstatus.SPV` if in HS-mode [riscv/insns/sret.h:1-47]().
- **DRET**: Exits debug mode and restores state from `dpc` and `dcsr` [riscv/insns/dret.h:1-28]().

Sources: [riscv/insns/mret.h](), [riscv/insns/sret.h](), [riscv/insns/dret.h]()

## Debug Mode Entry

The `enter_debug_mode()` function transitions the hart to debug mode, saving the current state into `dcsr` and `dpc` registers [riscv/processor.cc:361-371]().

```mermaid
graph TB
    ENTRY[""processor_t::enter_debug_mode(cause, extcause)""] --> SET_FLAG[""state.debug_mode = true""]
    SET_FLAG --> UPDATE_DCSR[""dcsr.cause = cause, dcsr.prv = state.prv, dcsr.v = state.v""]
    UPDATE_DCSR --> CLEAR_ELP[""state.elp = NO_LP_EXPECTED""]
    CLEAR_ELP --> SET_PRIV[""set_privilege(PRV_M, false)""]
    SET_PRIV --> SET_DPC[""dpc = state.pc""]
    SET_DPC --> SET_PC[""state.pc = DEBUG_ROM_ENTRY""]
```

Sources: [riscv/processor.cc:361-371]()

## Integration with Execution Loop

The execution loop in `processor_t::step()` is the primary consumer of the trap system. It wraps instruction execution in a `try-catch` block to handle thrown `trap_t` objects [riscv/execute.cc:242-328](). Memory-related traps are caught specifically to ensure vector instruction side effects and commit logs are handled correctly [riscv/execute.cc:180-190]().

```mermaid
graph TB
    LOOP_START[""processor_t::step() instruction cycle""] --> CHECK_INT[""processor_t::take_interrupt()""]
    CHECK_INT --> FETCH[""mmu->load_insn(pc)""]
    FETCH --> EXEC[""execute_insn_logged() / fast()""]
    EXEC --> TRY{""Exception Thrown?""}
    TRY -->|trap_t| CATCH_TRAP[""Catch trap_t& t""]
    CATCH_TRAP --> TAKE_TRAP[""processor_t::take_trap(t, epc)""]
```

Sources: [riscv/execute.cc:210-328](), [riscv/processor.cc:383-529](), [riscv/execute.cc:164-197]()

---

# Page: Debug Trigger System

# Debug Trigger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apt-packages.txt](.github/workflows/apt-packages.txt)
- [.github/workflows/brew-packages.txt](.github/workflows/brew-packages.txt)
- [.github/workflows/continuous-integration.yml](.github/workflows/continuous-integration.yml)
- [.github/workflows/debug-smoke.yml](.github/workflows/debug-smoke.yml)
- [.gitmodules](.gitmodules)
- [ci-tests/build-spike](ci-tests/build-spike)
- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [ci-tests/lrsc-reservation-set.S](ci-tests/lrsc-reservation-set.S)
- [ci-tests/mcontrol6-napot-maskmax.S](ci-tests/mcontrol6-napot-maskmax.S)
- [ci-tests/mnret-double-trap-rv32.cmd](ci-tests/mnret-double-trap-rv32.cmd)
- [ci-tests/mnret-double-trap.S](ci-tests/mnret-double-trap.S)
- [ci-tests/mnret-double-trap.cmd](ci-tests/mnret-double-trap.cmd)
- [ci-tests/run-snippy-test.sh](ci-tests/run-snippy-test.sh)
- [ci-tests/run-snippy-tests.sh](ci-tests/run-snippy-tests.sh)
- [ci-tests/test-mcontrol6-napot-maskmax](ci-tests/test-mcontrol6-napot-maskmax)
- [ci-tests/test-mnret-double-trap](ci-tests/test-mnret-double-trap)
- [ci-tests/test-spike](ci-tests/test-spike)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/mnret.h](riscv/insns/mnret.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



## Purpose and Scope

This document details Spike's implementation of the RISC-V Debug Specification's trigger system within the `triggers::module_t` framework, providing hardware breakpoint and watchpoint capabilities. The subsystem coordinates instruction execution monitoring, memory access observation via `mmu_t`, instruction count tracking (`icount_t`), and exception/interrupt trigger handling (`etrigger_t`, `itrigger_t`) to generate debug exceptions or transition into debug mode.

For details on the wider debug module and JTAG transport, see [Debug Infrastructure](#5). For general trap flows, see [Trap and Exception Handling](#2.5).

Sources: `[riscv/triggers.h:1-208]()`, `[riscv/triggers.cc:1-166]()`, `[riscv/processor.h:17]()`

---

## Architecture Overview and Code Mapping

The trigger system is managed via `triggers::module_t` (instantiated as `TM` inside `processor_t` `[riscv/processor.cc:43]`). Each processor maintains an array of polymorphic `trigger_t` instances corresponding to the configured hardware trigger slots `[riscv/processor.h:17]()`.

### System-to-Code Entity Architecture

The following diagram bridges natural language subsystems to exact code entities in Spike:

```mermaid
graph TB
    subgraph "ProcessorSubsystem"
        Processor["processor_t [riscv/processor.h]"]
        State["state_t [riscv/processor.h]"]
        TriggerModule["triggers::module_t TM [riscv/processor.h]"]
    end

    subgraph "TriggerPolymorphicHierarchy"
        BaseTrigger["triggers::trigger_t [riscv/triggers.h]"]
        Disabled["triggers::disabled_trigger_t [riscv/triggers.h]"]
        MControl["triggers::mcontrol_common_t [riscv/triggers.h]"]
        Etrigger["triggers::etrigger_t [riscv/triggers.h]"]
        Itrigger["triggers::itrigger_t [riscv/triggers.h]"]
    end

    subgraph "ExecutionInterceptionPoints"
        Mmu["mmu_t [riscv/mmu.h]"]
        StepLoop["processor_t::step [riscv/execute.cc]"]
    end

    Processor --> TriggerModule
    Processor --> State
    TriggerModule --> BaseTrigger
    BaseTrigger --> Disabled
    BaseTrigger --> MControl
    BaseTrigger --> Etrigger
    BaseTrigger --> Itrigger

    Mmu --> TriggerModule
    StepLoop --> TriggerModule
```

Sources: `[riscv/processor.cc:43-46]()`, `[riscv/processor.h:17]()`, `[riscv/triggers.h:76-208]()`

---

## Trigger Types and Implementation

Spike implements several trigger types conforming to the RISC-V Debug Specification, each subclassing `triggers::trigger_t` `[riscv/triggers.h:76]` and registered inside `triggers::module_t`.

| Type Value | Class Name | Functionality | Key Source Files |
|------------|------------|---------------|------------------|
| `0` | `disabled_trigger_t` | Inactive/unconfigured slot | `[riscv/triggers.h:153-162]()` |
| `2` / `6` | `mcontrol_common_t` and derived classes | Address/data matching for loads, stores, and instruction fetches | `[riscv/triggers.h:199-208]()` |
| `3` | `icount_t` | Instruction counting and decrementing for single-stepping | `[riscv/triggers.h:76-101]()` |
| `4` | `itrigger_t` | Interrupt-based matching | `[riscv/triggers.h:180-188]()` |
| `5` | `etrigger_t` | Exception-based matching | `[riscv/triggers.h:190-197]()` |

### Match Data Flow and Evaluation

```mermaid
graph TD
    subgraph "ExecutionFlow [riscv/execute.cc]"
        Exec["Instruction Execution"] --> CheckIcount["Detect Icount Fire"]
    end

    subgraph "MemoryAccessFlow [riscv/mmu.cc]"
        MemAccess["Load / Store / Fetch"] --> CheckMem["mmu_t::check_triggers"]
    end

    subgraph "TriggerModule [riscv/triggers.cc]"
        CheckMem --> DetectMatch["TM.detect_memory_access_match()"]
        CheckIcount --> DetectIcount["TM.detect_icount_fire()"]
        DetectMatch --> CommonMatch["trigger_t::common_match()"]
        CommonMatch --> ModeCheck["Mode & Textra Validation"]
    end

    ModeMatch -->|Match Found| RaiseException["throw triggers::matched_t"]
```

Sources: `[riscv/triggers.h:76-101]()`, `[riscv/triggers.cc:65-153]()`, `[riscv/mmu.cc:210-222]()`

---

## CSR Interface and Configuration

Triggers are configured via control and status registers (CSRs) multiplexed through `tselect` `[riscv/processor.h:159]`. The `processor_t` delegates CSR read and write operations to the active trigger via `triggers::module_t`.

- `CSR_TSELECT` (`0x7A0`): Selects the active trigger index `[riscv/processor.h:159]()`.
- `CSR_TDATA1` (`0x7A1`): Configures trigger type, action, and mode-matching bits (`m`, `s`, `u`, `vs`, `vu`).
- `CSR_TDATA2` (`0x7A2`): Holds comparison addresses or data values `[riscv/processor.h:160]`.
- `CSR_TDATA3` (`0x7A3`): Holds auxiliary match selectors (`textra` fields for ASID, VMID, `mcontext`, and `scontext`).
- `CSR_TCONTROL` (`0x7A4`): Controls global trigger behaviors such as `mte` and `mpte` `[riscv/processor.h:161]`.

Sources: `[riscv/processor.h:159-163]()`, `[riscv/triggers.cc:20-56]()`

---

## Execution Pipeline and MMU Integration

Trigger checks are integrated into both the instruction execution loop (`processor_t::step`) and address translation (`mmu_t`).

### MMU and Execution Hooks

```mermaid
sequenceDiagram
    participant Hart as "processor_t::step [riscv/execute.cc]"
    participant MMU as "mmu_t [riscv/mmu.cc]"
    participant TM as "triggers::module_t [riscv/triggers.cc]"

    Hart->>MMU: fetch_slow_path(vaddr)
    alt check_triggers_fetch is true
        MMU->>TM: detect_memory_access_match(OPERATION_EXECUTE, vaddr)
        TM-->>MMU: match_result_t
        MMU->>MMU: throw matched_t (if triggered)
    end
    Hart->>MMU: load / store (addr)
    alt check_triggers_load / store is true
        MMU->>TM: detect_memory_access_match(OPERATION_LOAD/STORE, addr)
        TM-->>MMU: match_result_t
        MMU->>MMU: throw matched_t (if triggered)
    end
```

Sources: `[riscv/mmu.cc:125-155]`, `[riscv/mmu.cc:210-222]`, `[riscv/execute.cc:199-203]()`

---

## Performance Considerations

To prevent performance degradation during un-monitored execution, Spike employs several optimizations:
- **Fast-Path Flag Caching**: `processor_t` and `mmu_t` maintain boolean flags (`check_triggers_fetch`, `check_triggers_load`, `check_triggers_store`, `check_triggers_icount`) that bypass trigger checks entirely when no relevant triggers are active `[riscv/processor.cc:41]`, `[riscv/mmu.cc:38-40]()`.
- **Slow-Path Delegation**: Instruction execution only enters the slow path (`processor_t::slow_path`) when single-stepping, debugging, or active triggers require per-instruction evaluation `[riscv/execute.cc:199-203]()`.
- **TLB Flushing**: Updating trigger configurations invalidates TLB entries via `mmu_t::flush_tlb()` to ensure memory access checks take immediate effect `[riscv/csrs.cc:200]()`.

Sources: `[riscv/processor.cc:41]`, `[riscv/mmu.cc:38-40]`, `[riscv/execute.cc:199-203]()`, `[riscv/csrs.cc:200]()`

---

# Page: Privilege Levels and Virtualization

# Privilege Levels and Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/test-dret-pelp.cc](ci-tests/test-dret-pelp.cc)
- [riscv/decode_macros.h](riscv/decode_macros.h)
- [riscv/insns/dret.h](riscv/insns/dret.h)
- [riscv/insns/hfence_gvma.h](riscv/insns/hfence_gvma.h)
- [riscv/insns/hfence_vvma.h](riscv/insns/hfence_vvma.h)
- [riscv/insns/hlv_b.h](riscv/insns/hlv_b.h)
- [riscv/insns/hlv_bu.h](riscv/insns/hlv_bu.h)
- [riscv/insns/hlv_d.h](riscv/insns/hlv_d.h)
- [riscv/insns/hlv_h.h](riscv/insns/hlv_h.h)
- [riscv/insns/hlv_hu.h](riscv/insns/hlv_hu.h)
- [riscv/insns/hlv_w.h](riscv/insns/hlv_w.h)
- [riscv/insns/hlv_wu.h](riscv/insns/hlv_wu.h)
- [riscv/insns/hlvx_hu.h](riscv/insns/hlvx_hu.h)
- [riscv/insns/hlvx_wu.h](riscv/insns/hlvx_wu.h)
- [riscv/insns/hsv_b.h](riscv/insns/hsv_b.h)
- [riscv/insns/hsv_d.h](riscv/insns/hsv_d.h)
- [riscv/insns/mret.h](riscv/insns/mret.h)
- [riscv/insns/sfence_vma.h](riscv/insns/sfence_vma.h)
- [riscv/insns/sret.h](riscv/insns/sret.h)
- [riscv/insns/wfi.h](riscv/insns/wfi.h)
- [riscv/v_ext_macros.h](riscv/v_ext_macros.h)
- [riscv/vector_unit.cc](riscv/vector_unit.cc)
- [riscv/vector_unit.h](riscv/vector_unit.h)

</details>



## Purpose and Scope

This page documents Spike's implementation of RISC-V privilege modes (Machine, Supervisor, User) and the Hypervisor extension for virtualization. It covers privilege state management, transitions between privilege levels via return instructions (`mret`, `sret`, `dret`), trap delegation, and the interaction between privilege modes and memory access control.

For trap handling mechanics, see [Trap and Exception Handling](#2.5). For virtual memory translation details, see [Memory Management Unit (MMU)](#2.3). For CSR access control based on privilege, see [Control and Status Registers (CSRs)](#2.4).

---

## Privilege Levels

RISC-V defines three base privilege levels, encoded in the `state_t::prv` field:

| Level | Name | Encoding | Description |
|-------|------|----------|-------------|
| U | User | `PRV_U = 0` | Least privileged, application code |
| S | Supervisor | `PRV_S = 1` | Operating system kernel |
| M | Machine | `PRV_M = 3` | Highest privilege, firmware |

Note that `PRV_HS = 2` is reserved but not used as an independent level. The encoding value 1 is used for both S-mode and (when H extension is enabled) for HS-mode context.

### Privilege State Representation

```mermaid
graph TB
    subgraph "state_t Privilege Fields [riscv/processor.h]"
        PRV["prv (current privilege) reg_t"]
        PREV_PRV["prev_prv (saved privilege) reg_t"]
        V["v (virtualization) bool"]
        PREV_V["prev_v (saved virt) bool"]
        PRV_CHG["prv_changed bool"]
        V_CHG["v_changed bool"]
        DEBUG["debug_mode bool"]
    end
    
    subgraph "Effective Modes"
        M_MODE["Machine Mode prv=3, v=false"]
        HS_MODE["HS-Mode prv=1, v=false"]
        HU_MODE["HU-Mode prv=0, v=false"]
        VS_MODE["VS-Mode prv=1, v=true"]
        VU_MODE["VU-Mode prv=0, v=true"]
        D_MODE["Debug Mode debug_mode=true"]
    end
    
    PRV --> M_MODE
    PRV --> HS_MODE
    PRV --> HU_MODE
    V --> VS_MODE
    V --> VU_MODE
    DEBUG --> D_MODE
```

Sources: [riscv/processor.h:78-221](), [riscv/processor.cc:100-127]()

### Privilege Legalization and Setting

The `processor_t::legalize_privilege()` function ensures that privilege levels are valid based on enabled extensions:

```mermaid
graph LR
    INPUT["Input prv"] --> CHECK_U{"U extension enabled?"}
    CHECK_U -->|No| RETURN_M["Return PRV_M"]
    CHECK_U -->|Yes| CHECK_S{"Is prv == PRV_HS or (PRV_S && no S)?"}
    CHECK_S -->|Yes| RETURN_U["Return PRV_U"]
    CHECK_S -->|No| RETURN_PRV["Return prv"]
```

Sources: [riscv/processor.cc:317-339]()

The `processor_t::set_privilege()` function changes privilege level with these side effects:
1. Flushes the TLB via `mmu->flush_tlb()` [riscv/processor.cc:331-331]()
2. Saves current privilege to `prev_prv` and `prev_v` [riscv/processor.cc:332-333]()
3. Legalizes the new privilege [riscv/processor.cc:334-334]()
4. Sets `v = false` if new privilege is M-mode [riscv/processor.cc:335-336]()
5. Sets change flags `prv_changed` and `v_changed` [riscv/processor.cc:337-338]()

Sources: [riscv/processor.cc:317-339]()

---

## Virtualization Extension (H Extension)

When the H extension is enabled, the processor supports virtualized supervisor and user modes (VS and VU). These modes run with `state.v = true` and have their own set of CSRs (`vsstatus`, `vstvec`, `vsepc`, etc.).

### Virtual vs Non-Virtual Mode

```mermaid
graph TB
    subgraph "Non-Virtualized Modes v=false"
        M["Machine Mode prv=3, v=0"]
        HS["Hypervisor S-Mode prv=1, v=0"]
        HU["Hypervisor U-Mode prv=0, v=0"]
    end
    
    subgraph "Virtualized Modes v=true"
        VS["Virtual S-Mode prv=1, v=1"]
        VU["Virtual U-Mode prv=0, v=1"]
    end
    
    subgraph "CSR Sets"
        NONVIRT_CSR["Non-virtual CSRs mstatus, sstatus, stvec, sepc, stval"]
        VIRT_CSR["Virtual CSRs vsstatus, vstvec, vsepc, vstval, hstatus"]
    end
    
    M --> NONVIRT_CSR
    HS --> NONVIRT_CSR
    HU --> NONVIRT_CSR
    VS --> VIRT_CSR
    VU --> VIRT_CSR
```

Sources: [riscv/processor.cc:330-339](), [riscv/csrs.h:184-197]()

The `state_t::v` flag determines which set of CSRs are active. For example, reading `sstatus` when `v=true` actually accesses `vsstatus`, implemented via `virtualized_csr_t` [riscv/csrs.h:184-197]().

Sources: [riscv/processor.cc:330-339](), [riscv/csrs.h:184-197]()

---

## Privilege Transition Instructions

### Diagram: Return Instruction Flow

```mermaid
stateDiagram-v2
    [*] --> MRET: Execute mret
    [*] --> SRET: Execute sret
    [*] --> DRET: Execute dret
    
    MRET --> RestoreMPP: Read mstatus.MPP
    RestoreMPP --> SetPrivM: p->set_privilege
    SetPrivM --> ClearMDT: Clear mstatus.MDT
    ClearMDT --> ClearSDT: Clear SDT if needed
    ClearSDT --> UpdateMIE: Update MIE flags
    UpdateMIE --> JumpMEPC: PC = mepc
    
    SRET --> CheckVirt{"state.v?"}
    CheckVirt -->|true| RestoreSPV: Read sstatus.SPP
    CheckVirt -->|false| ReadHSTATUS: Read hstatus.SPV
    RestoreSPV --> SetPrivS: p->set_privilege
    ReadHSTATUS --> SetPrivS
    SetPrivS --> ClearSDT_S: Clear SDT flags
    ClearSDT_S --> UpdateSIE: Update SIE flags
    UpdateSIE --> JumpSEPC: PC = sepc
    
    DRET --> RestoreDCSR: Read dcsr.prv, dcsr.v
    RestoreDCSR --> ExitDebug: debug_mode = false
    ExitDebug --> SetPrivD: p->set_privilege
    SetPrivD --> ClearMPRV: Clear MPRV if needed
    ClearMPRV --> JumpDPC: PC = dpc
    
    JumpMEPC --> [*]
    JumpSEPC --> [*]
    JumpDPC --> [*]
```

Sources: [riscv/insns/mret.h:1-24](), [riscv/insns/sret.h:1-47](), [riscv/insns/dret.h:1-28]()

### MRET - Machine Return

`mret` returns from M-mode trap handler:
1. Restores privilege from `mstatus.MPP` and `mstatus.MPV` [riscv/insns/mret.h:4-5]().
2. Clears `mstatus.MDT` (Machine Double Trap) [riscv/insns/mret.h:16-16]().
3. Conditionally clears `sstatus.SDT` and `vsstatus.SDT` based on target privilege and virtualization [riscv/insns/mret.h:17-20]().
4. Updates interrupt enable: `MIE = MPIE`, `MPIE = 1` [riscv/insns/mret.h:8-9]().
5. Jumps to address in `mepc` [riscv/insns/mret.h:2-2]().

Sources: [riscv/insns/mret.h:1-24]()

### SRET - Supervisor Return

`sret` returns from S-mode trap handler:
1. Checks for virtualization trap: if `state.v && hstatus.VTSR`, raises virtual instruction exception [riscv/insns/sret.h:3-5]().
2. Requires privilege based on `mstatus.TSR` flag [riscv/insns/sret.h:7-7]().
3. Restores privilege from `sstatus.SPP` and (if not virtual) `hstatus.SPV` [riscv/insns/sret.h:12-22]().
4. Updates interrupt enable: `SIE = SPIE`, `SPIE = 1` [riscv/insns/sret.h:13-14]().
5. Clears double-trap bits (`MDT`, `SDT`) based on target privilege [riscv/insns/sret.h:30-44]().
6. Clears `MPRV` if returning from non-virtual mode [riscv/insns/sret.h:24-24]().
7. Jumps to address in `sepc` [riscv/insns/sret.h:9-10]().

Sources: [riscv/insns/sret.h:1-47]()

### DRET - Debug Return

`dret` returns from debug mode:
1. Requires `state.debug_mode == true` [riscv/insns/dret.h:1-1]().
2. Restores privilege and virtualization from `dcsr.prv` and `dcsr.v` [riscv/insns/dret.h:6-6]().
3. Clears `MPRV`, `MDT`, and `SDT` bits if not returning to M-mode [riscv/insns/dret.h:7-22]().
4. Sets `debug_mode = false` [riscv/insns/dret.h:25-25]().
5. Optionally enters single-step mode based on `dcsr.step` [riscv/insns/dret.h:27-28]().
6. Jumps to address in `dpc` [riscv/insns/dret.h:2-2]().

Sources: [riscv/insns/dret.h:1-28]()

---

## Trap Handling and Delegation

When a trap occurs, `processor_t::take_trap()` determines which privilege level handles it based on delegation CSRs.

### Trap Delegation Logic

Effective delegation is calculated in `take_trap`:
- **HS-mode delegation**: Checks `mideleg` for interrupts or `medeleg` for exceptions [riscv/processor.cc:405-408]().
- **VS-mode delegation**: Checks `hideleg` for interrupts or `hedeleg` for exceptions when virtualization is active [riscv/processor.cc:409-411]().

Sources: [riscv/processor.cc:383-529]()

---

## Memory Access Control with MPRV

The `mstatus.MPRV` bit modifies effective privilege for load/store operations when in M-mode.

When `in_mprv()` returns true, the MMU uses `mstatus.MPP` and `mstatus.MPV` as the effective privilege and virtualization for address translation [riscv/mmu.h:523-529]().

### Hypervisor Load/Store Instructions

The H-extension provides specialized instructions to access guest memory from HS-mode (e.g., `hlv.w`, `hsv.b`). These instructions:
1. Require `H` extension [riscv/insns/hlv_w.h:1]().
2. Require non-virtual mode (`require_novirt`) [riscv/insns/hlv_w.h:2]().
3. Use effective privilege defined by `hstatus.HU` [riscv/insns/hlv_w.h:3]().
4. Invoke `MMU.guest_load` or `MMU.guest_store` [riscv/insns/hlv_w.h:4]().

Sources: [riscv/insns/hlv_w.h:1-4](), [riscv/insns/hlvx_wu.h:1-4](), [riscv/mmu.h:523-529]()

---

## Virtual Memory Fence Operations

Fence instructions invalidate cached address translations based on privilege level and virtualization state.

| Instruction | Code Implementation | Purpose |
|-------------|---------------------|---------|
| `sfence.vma` | [riscv/insns/sfence_vma.h]() | Invalidate VS-stage translations. Traps if `mstatus.TVM` or `hstatus.VTVM` is set [riscv/insns/sfence_vma.h:3-8](). |
| `hfence.gvma` | [riscv/insns/hfence_gvma.h]() | Invalidate G-stage translations. Requires HS-mode or higher [riscv/insns/hfence_gvma.h:1-3](). |
| `hfence.vvma` | [riscv/insns/hfence_vvma.h]() | Invalidate VS-stage from hypervisor [riscv/insns/hfence_vvma.h:1-4](). |
| `sinval.vma` | [riscv/insns/sinval_vma.h]() | Part of `Svinval` extension for fine-grained invalidation [riscv/insns/sinval_vma.h:1-2](). |

All these instructions trigger `MMU.flush_tlb()` [riscv/insns/sfence_vma.h:9]() to ensure the software-visible state of the TLB is synchronized.

Sources: [riscv/insns/sfence_vma.h:1-9](), [riscv/insns/hfence_gvma.h:1-4](), [riscv/insns/hfence_vvma.h:1-4]()

---

## Wait-for-Interrupt (WFI) Privilege Control

The `wfi` instruction behavior depends on privilege and configuration:

1. If `mstatus.TW` is set, requires `PRV_M` [riscv/insns/wfi.h:1-2]().
2. In virtual mode (`STATE.v`), requires `require_novirt()` if `hstatus.VTW` is set or in `PRV_U` [riscv/insns/wfi.h:3-5]().
3. If `S` extension is present, requires at least `PRV_S` [riscv/insns/wfi.h:6-10]().
4. Sets `STATE.in_wfi = !STATE.debug_mode` [riscv/insns/wfi.h:11]().

Sources: [riscv/insns/wfi.h:1-12]()

---

## Key Code Entities

### State Variables
- `state_t::prv`: Current privilege level [riscv/processor.h:90]().
- `state_t::v`: Virtualization mode flag [riscv/processor.h:94]().
- `state_t::prev_prv`, `state_t::prev_v`: Saved state for trap returns [riscv/processor.h:91,95]().
- `state_t::debug_mode`: Hart is in Debug Mode [riscv/processor.h:161]().
- `state_t::elp`: Expected Landing Pad state for `Zicfilp` extension [riscv/insns/mret.h:13]().

### Functions
- `processor_t::legalize_privilege()`: Validates privilege based on extensions [riscv/processor.cc:317-328]().
- `processor_t::set_privilege()`: Changes privilege with necessary side effects like TLB flushes [riscv/processor.cc:330-339]().
- `processor_t::take_trap()`: Handles the transition into a trap handler and delegation logic [riscv/processor.cc:383-529]().

Sources: [riscv/processor.h:78-221](), [riscv/processor.cc:317-529](), [riscv/insns/mret.h:1-24](), [riscv/insns/sret.h:1-47]()

---

# Page: Interrupt Controllers and IMSIC

# Interrupt Controllers and IMSIC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/abstract_device.h](riscv/abstract_device.h)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/clint.cc](riscv/clint.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/devices.cc](riscv/devices.cc)
- [riscv/devices.h](riscv/devices.h)
- [riscv/dts.cc](riscv/dts.cc)
- [riscv/dts.h](riscv/dts.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/ns16550.cc](riscv/ns16550.cc)
- [riscv/platform.h](riscv/platform.h)
- [riscv/plic.cc](riscv/plic.cc)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



This section documents Spike's support for the RISC-V Advanced Interrupt Architecture (AIA), focusing on the integration of the Incoming Message-Signaled Interrupt Controller (`imsic_t`), Message-Signaled Interrupt (MSI) delivery mechanisms, core Control and Status Registers (CSRs), and their interaction with the Advanced Platform-Level Interrupt Controller (`aplic_t`) device models.

Sources: `riscv/processor.cc()`, `riscv/devices.h()`

---

## 2.8.1 Architecture of AIA and Hart Integration

Spike implements RISC-V AIA specifications via the `EXT_SMAIA` (Supervisor-level AIA) and `EXT_SSAIA` (Guest/Virtual Supervisor-level AIA) extensions. During hart construction in `processor_t::processor_t`, if either AIA extension is detected in the ISA string, an `imsic_t` instance is allocated and associated with the processor instance.

```mermaid
graph TD
    ProcessorInit["processor_t::processor_t"] --> CheckExt["extension_enabled_const(EXT_SMAIA) || EXT_SSAIA"]
    CheckExt --> CreateImsic["imsic = std::make_shared<imsic_t>(this, ...)"Cs]
    CreateImsic --> ImsicStruct["imsic_t class"]

    subgraph "riscv/processor.cc"
        ProcessorInit
        CheckExt
        CreateImsic
    end

    subgraph "riscv/imsic.h"
        ImsicStruct
    end
```
*Figure 2.8.1: Hart-level IMSIC instantiation flow.*

Sources: `riscv/processor.cc:76-78()`, `riscv/imsic.h()`

---

## 2.8.2 MSI Delivery and Interrupt File Management

The `imsic_t` class manages multiple interrupt files (Machine, Supervisor, and Virtual Supervisor interrupt files) per hart. MSIs sent to a hart are processed by the IMSIC via memory-mapped writes or direct delivery functions.

```mermaid
graph TD
    APLIC["aplic_t::send_msi"] -->|Deliver MSI| IMSIC["imsic_t::deliver_msi"]
    IMSIC -->|Target Check| FileSelect["Select Interrupt File (M/S/VS)"]
    FileSelect --> SetPending["Set Pending Bit in File EIDelivery/EITHRESH /EIP"]
    SetPending --> UpdateHart["Notify Hart Interrupt State"]

    subgraph "riscv/devices.h"
        APLIC
    end

    subgraph "riscv/imsic.cc"
        IMSIC
        FileSelect
        SetPending
        UpdateHart
    end
```
*Figure 2.8.2: MSI routing and delivery data flow.*

Sources: `riscv/imsic.cc()`, `riscv/devices.h:191-192()`

---

## 2.8.3 Interaction with APLIC Device Model

The `aplic_t` (and its specializations `aplic_m_t` and `aplic_s_t`) models the Advanced Platform-Level Interrupt Controller. When wired device inputs change via `set_interrupt_level()`, `aplic_t` evaluates pending source states and target priorities.

```mermaid
graph TD
    DeviceInput["set_interrupt_level(uint32_t id, int lvl)"] --> UpdateInt["update_interrupt(uint32_t id)"]
    UpdateInt --> CheckEn["interrupt_enabled(uint32_t id)"]
    CheckEn --> SendMSI["aplic_t::send_msi(uint32_t proc_id, uint32_t guest, uint32_t eiid)"]
    SendMSI --> DeliverMSI["imsic_t::deliver_msi(...)"]

    subgraph "riscv/devices.cc / aplic.cc"
        DeviceInput
        UpdateInt
        CheckEn
        SendMSI
    end

    subgraph "riscv/imsic.cc"
        DeliverMSI
    end
```
*Figure 2.8.3: APLIC-to-IMSIC interaction mapping.*

Sources: `riscv/devices.h:164-195()`, `riscv/aplic.cc()`

---

## 2.8.4 Control and Status Register (CSR) Support for AIA

AIA introduces several new CSRs and indirect register indexing mechanisms into `state_t`, initialized during `state_t::csr_init()`. These include enhanced `mip`/`mie` bits (such as `LCOFIP`, `VSSIP`), indirect CSR pointers (`mireg`, `vsireg`, `nonvirtual_sireg`), and proxy handlers.

```mermaid
graph TD
    CSRInit["state_t::csr_init"] --> MIEInit["mie = std::make_shared<mie_csr_t>"]
    MIEInit --> MIPInit["mip = std::make_shared<mip_csr_t>"]
    MIPInit --> AiaProxies["Add AIA Ireg Proxy / Indirect Registers"]

    subgraph "riscv/csr_init.cc"
        CSRInit
        MIEInit
        MIPInit
        AiaProxies
    end
```
*Figure 2.8.4: AIA CSR initialization flow.*

Sources: `riscv/csr_init.cc()`, `riscv/csrs.h()`

---

# Page: Simulation Environment

# Simulation Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

The Simulation Environment encompasses the `sim_t` class and related infrastructure that orchestrates the overall execution of a RISC-V system simulation. This page covers simulation initialization, configuration, the main execution loop, device management, and interactive debugging facilities. 

For details on the following sub-topics, see their respective child pages:
- [Simulation Orchestration](#3.1) — Explains `sim_t`'s role in managing processor instances, executing the main simulation loop, handling device tree configuration, and coordinating hart execution.
- [Device Models and MMIO Bus](#3.2) — Documents the `bus_t` address space manager and memory-mapped device models (`abstract_device_t`, `mem_t`, `clint_t`, `plic_t`, `aplic_t`, `ns16550_t`, device factories, and libfdt).
- [Host-Target Interface (HTIF)](#3.3) — Explains the `htif_t` class: tohost/fromhost communication protocol, system call proxying via `syscall_t`, ELF loading, and fesvr helpers.
- [Interactive Debugging](#3.4) — Documents the interactive debugging console (`interactive.cc`), command-line interface, register/memory inspection, and execution control commands.
- [Cache Models and Memory Tracing](#3.5) — Documents the optional cache simulator (`cachesim_t`, `cache_sim_t`, `fa_cache_sim_t`) and `memtracer_t` hooks used to instrument MMU accesses.

Sources: [riscv/sim.h:30-43]()

## sim_t: The Simulation Controller

The `sim_t` class serves as the central orchestrator for the entire simulation system. It inherits from `htif_t` for host-target interface operations and `simif_t` to provide services and callbacks for processors and devices [riscv/sim.h:30](). It owns the memory layout (`mems`), simulation configuration (`cfg`), processor instances (`procs`), MMIO bus (`bus`), and optional debug module (`debug_module`) [riscv/sim.h:86-100]().

Title: SimTClassArchitecture

```mermaid
graph TB
subgraph CodeEntitySpace["Code Entity Space"]
    sim_t["sim_t"]
    htif_t["htif_t"]
    simif_t["simif_t"]
    cfg_t["cfg_t"]
    processor_t["processor_t"]
    bus_t["bus_t"]
    debug_module_t["debug_module_t"]
    clint_t["clint_t"]
    plic_t["plic_t"]
end

sim_t --> htif_t
sim_t --> simif_t
sim_t --> cfg_t
sim_t --> processor_t
sim_t --> bus_t
sim_t --> debug_module_t
bus_t --> clint_t
bus_t --> plic_t
```

Sources: [riscv/sim.h:30-43](), [riscv/sim.h:86-100]()

## Configuration and Initialization

The simulation configuration is encapsulated by the `cfg_t` class, which handles default and overridden parameters such as ISA strings, privilege modes, memory region layouts, hart IDs, and PMP region counts [riscv/cfg.h:37-102](). During `sim_t` construction, the environment either parses a Device Tree Blob (DTB) or auto-generates a Device Tree String (DTS) to instantiate harts, the MMIO bus, and standard devices like CLINT and PLIC [riscv/sim.cc:44-165]().

Title: SimulationConfigurationFlow

```mermaid
graph LR
subgraph CodeEntitySpace["Code Entity Space"]
    cfg_t["cfg_t"]
    sim_t["sim_t"]
    processor_t["processor_t"]
    bus_t["bus_t"]
end

cfg_t --> sim_t
sim_t --> processor_t
sim_t --> bus_t
```

Sources: [riscv/cfg.h:77-102](), [riscv/sim.cc:44-165]()

## Device Tree System

Spike utilizes a Device Tree Blob (DTB) to describe the hardware topology to software running on the simulated harts. The `sim_t` constructor can load a user-provided DTB file or auto-generate a DTS string via `make_dts()` and compile it to a DTB using `dts_to_dtb()` [riscv/sim.cc:143-165](). Device factories (`clint_factory`, `plic_factory`, `aplic_m_factory`, `aplic_s_factory`, `ns16550_factory`) generate the corresponding device nodes [riscv/sim.cc:37-42,134-140]().

| Node Path | Description | Associated Code / Factory |
|-----------|-------------|---------------------------|
| `/cpus/cpu@N` | Processor cores, ISA string, hartid | `processor_t` [riscv/sim.cc:109-114]() |
| `/memory@ADDR` | Physical RAM regions | `abstract_mem_t` [riscv/sim.cc:115-117]() |
| `/soc` | MMIO peripherals | `clint_factory`, `plic_factory` [riscv/sim.cc:134-140]() |

Sources: [riscv/sim.cc:37-42](), [riscv/sim.cc:109-165]()

## Execution Loop and Scheduling

Execution is coordinated by `sim_t::run()` which drives the main simulation loop [riscv/sim.h:46](). Spike implements round-robin scheduling across simulated harts using an instruction interleave constant (`sim_t::INTERLEAVE`) [riscv/sim.h:78](). Each hart executes a batch of instructions before control returns to `sim_t` to update timers, handle host-target communication via HTIF, and check for asynchronous events or interactive debug requests [riscv/sim.cc:538-565]().

Sources: [riscv/sim.h:46](), [riscv/sim.h:78](), [riscv/sim.cc:538-565]()

## Memory Access Fast Path

To avoid expensive hash map lookups on every instruction fetch or data access, `sim_t` implements `addr_to_mem()` which maintains an `addr_to_mem_cache` lookup table [riscv/sim.h:90,123](). For physical addresses falling within standard memory regions (`mems`), it bypasses the generic `bus_t` MMIO mechanism and returns a direct host pointer [riscv/sim.cc:571]().

Sources: [riscv/sim.h:90,123](), [riscv/sim.cc:571]()

## Interactive Debugging

Spike includes an integrated interactive debugging console implemented in `riscv/interactive.cc` [riscv/interactive.cc:1-845](). It can be invoked via the `-d` command-line flag or automatically entered upon receiving a `SIGINT` signal (`Ctrl+C`) or hitting an interactive trigger [riscv/sim.cc:72](), [spike_main/spike.cc:35](). The console allows operators to inspect processor registers, dump memory, step execution, and query core state [riscv/sim.h:133-164]().

Sources: [riscv/sim.cc:72](), [spike_main/spike.cc:35](), [riscv/sim.h:133-164](), [riscv/interactive.cc:1-845]()

---

# Page: Simulation Orchestration

# Simulation Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [riscv/simif.h](riscv/simif.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

This document describes how `sim_t` orchestrates the execution of the RISC-V ISA simulator. It covers the initialization sequence, main execution loop, round-robin processor scheduling, and device tree configuration. For details on individual devices and the MMIO bus architecture, see [3.2 Device Models and MMIO Bus](). For information on the HTIF program loading and system call proxying, see [3.3 Host-Target Interface (HTIF)](). For the interactive debugging interface, see [3.4 Interactive Debugging]().

Sources: [riscv/sim.h:1-175](), [riscv/sim.cc:1-213]()

## The `sim_t` Class Architecture

The `sim_t` class is the central orchestrator for the entire simulation. It inherits from both `htif_t` (for host-target communication) and `simif_t` (for providing simulation services to processors and devices) [riscv/sim.h:30-31](). The class manages multiple processor cores, memory regions, memory-mapped devices, and coordinates their execution.

**Key responsibilities:**
- Creating and managing processor instances (`processor_t`) [riscv/sim.h:86-87]()
- Configuring the memory-mapped device bus (`bus_t`) [riscv/sim.h:97]()
- Parsing or generating device tree blobs (DTB) for system configuration [riscv/sim.cc:141-163]()
- Implementing the main simulation loop with round-robin scheduling [riscv/sim.cc:286-305]()
- Providing MMIO services to processors [riscv/sim.cc:124-126]()
- Supporting interactive debugging [riscv/sim.cc:131-131]()

### Simulation Orchestration Structure

This diagram associates the conceptual components of the simulation environment with their specific C++ class implementations and members.

```mermaid
graph TB
    subgraph "SimulationEnvironment[sim_t]"
        sim_t["sim_t (riscv/sim.h)"]
        
        subgraph "ProcessorManagement"
            procs["procs: std::vector<processor_t*>"]
            harts["harts: std::map<size_t, processor_t*>"]
        end
        
        subgraph "MemoryAndIOSystem"
            bus["bus: bus_t"]
            mems["mems: std::vector<std::pair<reg_t, abstract_mem_t*>>"]
            devices["devices: std::vector<std::shared_ptr<abstract_device_t>>"]
        end
        
        subgraph "ConfigurationAndControl"
            cfg["cfg: const cfg_t*"]
            dm["debug_module: debug_module_t"]
            dtb["dtb: std::string"]
        end
    end
    
    sim_t --> procs
    sim_t --> bus
    sim_t --> cfg
    sim_t --> dm
    bus --> devices
    bus --> mems
```

Sources: [riscv/sim.h:30-114](), [riscv/sim.cc:44-71]()

## Initialization Sequence and Configuration

The `sim_t` constructor performs a complex initialization sequence that sets up the entire simulation environment. The process differs based on whether a device tree blob (DTB) is enabled and provided.

### Constructor Parameters

The constructor accepts extensive configuration through multiple parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `cfg` | `const cfg_t*` | System-wide configuration (ISA, privilege, memory layout) [riscv/cfg.h:77-101]() |
| `halted` | `bool` | Whether processors start in halted state [riscv/sim.cc:44]() |
| `mems` | `vector<pair<reg_t, abstract_mem_t*>>` | Memory regions with base addresses [riscv/sim.cc:45]() |
| `plugin_device_factories` | `vector<device_factory_sargs_t>` | Factories for custom devices [riscv/sim.cc:46]() |
| `args` | `vector<string>` | HTIF command-line arguments [riscv/sim.cc:55]() |
| `dm_config` | `debug_module_config_t` | Debug module configuration [riscv/sim.cc:49]() |
| `log_path` | `const char*` | Path for instruction logging [riscv/sim.cc:50]() |
| `dtb_enabled` | `bool` | Enable device tree blob usage [riscv/sim.cc:51]() |
| `dtb_file` | `const char*` | Path to DTB file [riscv/sim.cc:51]() |
| `socket_enabled` | `bool` | Enable socket interface for debugging [riscv/sim.cc:52]() |
| `cmd_file` | `FILE*` | File containing debug commands [riscv/sim.cc:53]() |
| `instruction_limit` | `optional<unsigned long long>` | Stop after N instructions [riscv/sim.cc:54]() |

Sources: [riscv/sim.h:33-42](), [riscv/sim.cc:44-71]()

### Initialization Flow

The initialization follows this sequence:

```mermaid
sequenceDiagram
    participant main as "spike_main/spike.cc"
    participant sim as "sim_t (riscv/sim.cc)"
    participant bus as "bus_t (riscv/devices.h)"
    participant dts as "dts.cc"
    participant proc as "processor_t (riscv/processor.cc)"
    
    main->>sim: "new sim_t(cfg, ...)"
    
    sim->>bus: "add_device(DEBUG_START, &debug_module)"
    
    alt dtb_enabled == false
        loop For each processor
            sim->>proc: "new processor_t(...)"
            sim->>sim: "procs.push_back(proc)"
        end
    else dtb_enabled == true
        alt dtb_file provided
            sim->>sim: "Load DTB from file"
        else auto-generate
            sim->>dts: "make_dts(...)"
            sim->>dts: "dts_to_dtb(dts)"
        end
        
        loop For each CPU in DTB
            sim->>dts: "fdt_parse_isa()"
            sim->>dts: "fdt_parse_hartid()"
            sim->>proc: "new processor_t(...)"
        end
    end
    
    sim-->>main: "Initialized sim_t"
```

**Key initialization steps:**

1. **Signal handling:** Install `SIGINT` handler for Ctrl+C support [riscv/sim.cc:72]().
2. **Memory regions:** Add all provided memory regions to the bus [riscv/sim.cc:113-115]().
3. **Debug module:** Add the `debug_module` at address `DEBUG_START` (0x0) [riscv/sim.cc:76]().
4. **Debug MMU:** Create a special `mmu_t` for debug module access [riscv/sim.cc:103]().

Sources: [riscv/sim.cc:72-121](), [riscv/platform.h:22]()

## Main Execution Loop

The simulation's main execution loop is managed by `sim_t::run()`, which delegates execution control to the `htif_t` base class.

### Execution Call Chain

```mermaid
graph TD
    run["sim_t::run() (riscv/sim.cc)"]
    htif_run["htif_t::run() (fesvr/htif.cc)"]
    idle["sim_t::idle() (riscv/sim.cc)"]
    interactive["sim_t::interactive() (riscv/interactive.cc)"]
    step["sim_t::step() (riscv/sim.cc)"]
    proc_step["processor_t::step() (riscv/processor.cc)"]

    run --> htif_run
    htif_run --> idle
    idle -->|debug or Ctrl-C| interactive
    idle -->|normal execution| step
    step --> proc_step
```

Sources: [riscv/sim.cc:276-305](), [riscv/sim.cc:424-447]()

### `sim_t::run()` Method

The top-level entry point for simulation execution:

```cpp
int sim_t::run()
{
  if (!debug && log)
    set_procs_debug(true);

  htif_t::set_expected_xlen(harts.at(0)->get_isa().get_max_xlen());

  return htif_t::run();
}
```

Sources: [riscv/sim.cc:276-285]()

### `sim_t::idle()` Method

The `idle()` method is called periodically by the HTIF event loop to advance target execution [riscv/sim.cc:424-447](). It handles termination checks, interactive debug entry on `ctrlc_pressed` or `debug` triggers, instruction limits, and execution steps.

Sources: [riscv/sim.cc:424-447]()

## Round-Robin Processor Scheduling

The `step()` method implements round-robin scheduling across multiple processors, ensuring fair execution with periodic device servicing [riscv/sim.cc:286-305]().

### Quantum-Based Execution

The simulation uses a quantum of `INTERLEAVE = 5000` instructions [riscv/sim.h:77](). Each processor executes up to this many instructions before the orchestrator switches to the next hart.

**Implementation details [riscv/sim.cc:286-305]():**

1. **Calculate Steps:** The simulator calculates how many instructions the current processor can execute before reaching the next `INTERLEAVE` boundary [riscv/sim.cc:292]().
2. **Processor Step:** Calls `procs[current_proc]->step(steps)` [riscv/sim.cc:293]().
3. **Quantum Expiration:** When `current_step` reaches `INTERLEAVE`:
   - It yields the load reservation for the current MMU [riscv/sim.cc:299]().
   - It increments `current_proc` to the next hart [riscv/sim.cc:300]().
4. **Device Ticking:** When the round-robin loop wraps back to processor 0, devices are ticked based on the instructions executed [riscv/sim.cc:300-304]().

Sources: [riscv/sim.cc:286-305](), [riscv/sim.h:77-79]()

## Device Tree Configuration and Boot ROM

Spike uses a Device Tree Blob (DTB) to communicate the hardware configuration to the target software (e.g., Linux kernel).

### DTS Generation

The `make_dts()` function constructs a Device Tree String based on the simulation configuration [riscv/sim.cc:161](). It aggregates CPU parameters, memory layouts, and MMIO device nodes (`clint`, `plic`, `imsic`, `aplic`, `ns16550`) [riscv/sim.cc:132-163]().

Sources: [riscv/sim.cc:132-163]()

### Boot ROM and Reset Vector

The `set_rom()` method generates a small boot ROM that processors execute on reset [riscv/sim.cc:357-400]().

**Boot ROM Contents:**
1. **Setup Registers:** Sets `a0` to the Hart ID and `a1` to the address of the DTB [riscv/sim.cc:375-377]().
2. **Jump to Entry:** Loads the entry point address and performs a jump [riscv/sim.cc:382-385]().
3. **DTB Inclusion:** The binary DTB is appended directly into the ROM address space [riscv/sim.cc:393]().

Sources: [riscv/sim.cc:357-400](), [riscv/platform.h:6]()

---

# Page: Device Models and MMIO Bus

# Device Models and MMIO Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fdt/fdt.ac](fdt/fdt.ac)
- [fdt/fdt.c](fdt/fdt.c)
- [fdt/fdt.h](fdt/fdt.h)
- [fdt/fdt.mk.in](fdt/fdt.mk.in)
- [fdt/fdt_addresses.c](fdt/fdt_addresses.c)
- [fdt/fdt_empty_tree.c](fdt/fdt_empty_tree.c)
- [fdt/fdt_overlay.c](fdt/fdt_overlay.c)
- [fdt/fdt_ro.c](fdt/fdt_ro.c)
- [fdt/fdt_rw.c](fdt/fdt_rw.c)
- [riscv/abstract_device.h](riscv/abstract_device.h)
- [riscv/clint.cc](riscv/clint.cc)
- [riscv/devices.cc](riscv/devices.cc)
- [riscv/devices.h](riscv/devices.h)
- [riscv/dts.cc](riscv/dts.cc)
- [riscv/dts.h](riscv/dts.h)
- [riscv/ns16550.cc](riscv/ns16550.cc)
- [riscv/platform.h](riscv/platform.h)
- [riscv/plic.cc](riscv/plic.cc)

</details>



This page documents the memory-mapped I/O (MMIO) bus architecture, memory devices, and standard peripheral device models in Spike. The `bus_t` class implements an address decoder that routes load/store operations to registered devices using a sorted map lookup. Memory devices (`mem_t`, `rom_device_t`) provide storage backends, while platform devices (`clint_t`, `plic_t`, `aplic_t`, `ns16550_t`) implement interrupt controllers and serial I/O according to the RISC-V platform specification. Device configuration and instantiation rely on the device factory system and vendored `fdt`/`libfdt` parsing utilities (`riscv/dts.h`, `riscv/dts.cc`). For processor-level virtual memory translation and TLB operation, see [Memory Management Unit (MMU)](2.3). For simulation orchestration and device ticking, see [Simulation Orchestration](3.1).

Sources: [riscv/devices.h:1-218](), [riscv/devices.cc:1-183](), [riscv/abstract_device.h:1-56](), [riscv/dts.h:1-37]()

## Bus Architecture

### bus_t: MMIO Address Decoder

The `bus_t` class (`[riscv/devices.h:17-35]()`) implements an address decoder that routes memory operations to devices registered at specific base addresses. It maintains a `std::map<reg_t, abstract_device_t*> devices` sorted by base address and uses `upper_bound()` for $O(\log n)$ device lookup.

```mermaid
graph TB
    subgraph "bus_t Class Structure"
        DEVICES["std::map<reg_t, abstract_device_t*> devices"]
        FALLBACK["abstract_device_t* fallback"]
        LOAD_OP["bool load(reg_t addr, size_t len, uint8_t* bytes)"]
        STORE_OP["bool store(reg_t addr, size_t len, const uint8_t* bytes)"]
        FIND_DEV["std::pair<reg_t, abstract_device_t*> find_device(reg_t addr, size_t len)"]
        ADD_DEV["void add_device(reg_t addr, abstract_device_t* dev)"]
    end
    
    subgraph "find_device Algorithm"
        CHECK_OVERFLOW["addr + len - 1 < addr?"]
        UPPER_BOUND["it_after = devices.upper_bound(addr)"]
        GET_PREV["it = std::prev(it_after)"]
        CHECK_CONTAIN["addr - base + len - 1 < size?"]
        RET_DEVICE["return (base, device)"]
        CHECK_OVERLAP["Partial overlap?"]
        RET_NULL["return (0, nullptr)"]
        RET_FALLBACK["return (0, fallback)"]
    end
    
    LOAD_OP --> FIND_DEV
    STORE_OP --> FIND_DEV
    FIND_DEV --> CHECK_OVERFLOW
    CHECK_OVERFLOW -->|Yes| RET_NULL
    CHECK_OVERFLOW -->|No| UPPER_BOUND
    UPPER_BOUND --> GET_PREV
    GET_PREV --> CHECK_CONTAIN
    CHECK_CONTAIN -->|Yes| RET_DEVICE
    CHECK_CONTAIN -->|No| CHECK_OVERLAP
    CHECK_OVERLAP -->|Yes| RET_NULL
    CHECK_OVERLAP -->|No| RET_FALLBACK
    
    ADD_DEV --> DEVICES
    DEVICES --> FIND_DEV
    FALLBACK --> RET_FALLBACK
```
**Diagram: bus_t Address Routing Implementation**

Sources: [riscv/devices.h:17-35](), [riscv/devices.cc:13-97]()

The `find_device()` method (`[riscv/devices.cc:70-97]()`) implements the core routing logic:
1. Validates that `len > 0` and `addr + len - 1 >= addr` to prevent overflow (`[riscv/devices.cc:72-73]()`).
2. Calls `devices.upper_bound(addr)` to find the first device with a base address greater than `addr` (`[riscv/devices.cc:76]()`).
3. Checks the previous device (via `std::prev()`) to see if it fully contains the requested range `[addr, addr+len)` (`[riscv/devices.cc:78-86]()`).
4. Returns `nullptr` if the access would span device boundaries or partially overlap (`[riscv/devices.cc:89-92]()`).
5. Returns the `fallback` device (typically an empty ROM or specific memory region) for unmapped regions (`[riscv/devices.cc:96]()`).

The `load()` and `store()` methods subtract the device base address before calling the target device's implementation (`[riscv/devices.cc:49-61]()`).

### Device Registration and Validation

The `add_device(reg_t addr, abstract_device_t* dev)` method (`[riscv/devices.cc:23-47]()`) validates three constraints before registering a device:

| Validation Check | Implementation | Action on Failure |
|-----------------|----------------|-------------------|
| Non-empty device | `dev->size() == 0` | Return early (silently omit) (`[riscv/devices.cc:26-28]()`) |
| No address overflow | `addr + size - 1 < addr` | `fprintf` and `abort()` (`[riscv/devices.cc:31-35]()`) |
| No overlaps | Check `upper_bound()` and `prev()` | `fprintf` and `abort()` (`[riscv/devices.cc:38-44]()`) |

Sources: [riscv/devices.cc:23-47]()

## Device Interface

### abstract_device_t Base Class

All devices inherit from `abstract_device_t` defined in `[riscv/abstract_device.h:15-22]()`, which specifies the pure virtual interface for memory-mapped access and simulation ticks.

```mermaid
classDiagram
    class abstract_device_t {
        <<interface>>
        +bool load(reg_t addr, size_t len, uint8_t* bytes)*
        +bool store(reg_t addr, size_t len, const uint8_t* bytes)*
        +reg_t size()*
        +void tick(reg_t rtc_ticks)
    }
    
    class mem_t {
        -std::map<reg_t, char*> sparse_memory_map
        -reg_t sz
        +bool load_store(reg_t addr, size_t len, uint8_t* bytes, bool store)
        +char* contents(reg_t addr)
        +void dump(std::ostream&)
    }
    
    class clint_t {
        -uint64_t mtime
        -std::map<size_t, uint64_t> mtimecmp
        -const simif_t* sim
        +uint64_t get_mtimecmp(reg_t hartid)
        +uint64_t get_mtime()
    }
    
    class plic_t {
        -std::vector<plic_context_t> contexts
        -uint8_t priority[PLIC_MAX_DEVICES]
        -uint32_t level[PLIC_MAX_DEVICES/32]
        +void set_interrupt_level(uint32_t id, int lvl)
    }
    
    class aplic_t {
        -uint32_t domaincfg
        -uint32_t sourcecfg[APLIC_MAX_DEVICES]
        -uint32_t deleg_mask[APLIC_MAX_DEVICES/32]
        +void delegate(uint32_t id, bool dm)
    }
    
    class ns16550_t {
        -std::queue<uint8_t> rx_queue
        -uint8_t ier, iir, fcr, lcr, lsr, msr
        -abstract_interrupt_controller_t* intctrl
        +void update_interrupt()
    }
    
    abstract_device_t <|-- mem_t
    abstract_device_t <|-- clint_t
    abstract_device_t <|-- plic_t
    abstract_device_t <|-- aplic_t
    abstract_device_t <|-- ns16550_t
    abstract_device_t <|-- bus_t
```
**Diagram: Device Class Hierarchy bridging code entities**

Sources: [riscv/abstract_device.h:15-22](), [riscv/devices.h:17-193]()

The `tick(rtc_ticks)` method provides a default no-op implementation (`[riscv/abstract_device.h:21]()`) and is overridden by devices requiring periodic updates, such as `clint_t` for timer increments (`[riscv/clint.cc:102-119]()`) and `ns16550_t` for UART polling.

## Memory Devices

### mem_t: Sparse Memory Implementation

The `mem_t` class (`[riscv/devices.h:56-73]`, `[riscv/devices.cc:103-161]()`) implements a sparse memory model using a page-granular map `sparse_memory_map`. This allows Spike to simulate large address spaces without allocating all physical memory upfront.

- **Lazy Allocation**: The `contents(reg_t addr)` method computes `ppn = addr >> PGSHIFT` and `pgoff = addr % PGSIZE` (`[riscv/devices.cc:137-138]()`). If the page is not found in `sparse_memory_map`, it allocates a page via `calloc(PGSIZE, 1)` (`[riscv/devices.cc:140-143]()`).
- **Boundary Handling**: The `load_store()` helper function iterates across page boundaries to fulfill multi-byte requests (`[riscv/devices.cc:116-135]()`).

Sources: [riscv/devices.h:56-73](), [riscv/devices.cc:103-161]()

### rom_device_t: Read-Only Memory

`rom_device_t` provides immutable storage backed by a `std::vector<char>` (`[riscv/devices.h:37-46]()`). Its `store()` method returns `false` (`[riscv/devices.h:41]()`), and it is used for boot ROMs and invariant regions.

Sources: [riscv/devices.h:37-46]()

## Standard Peripheral Device Models

### CLINT: Core-Local Interrupt Controller

The `clint_t` class (`[riscv/devices.h:94-114]`, `[riscv/clint.cc:9-120]()`) implements the RISC-V Core-Local Interruptor:
- **MSIP**: Software interrupts are triggered via writes to MSIP registers, calling `backdoor_write_with_mask(MIP_MSIP, ...)` on the target hart's `mip` CSR (`[riscv/clint.cc:85]()`).
- **MTIME/MTIMECMP**: The `tick()` function advances `mtime` either based on real time (`gettimeofday`) or simulated RTC ticks (`[riscv/clint.cc:102-113]()`). When `mtime >= mtimecmp[hart_id]`, `MIP_MTIP` is asserted in `mip` (`[riscv/clint.cc:117]()`).

Sources: [riscv/devices.h:94-114](), [riscv/clint.cc:1-120]()

### PLIC: Platform-Level Interrupt Controller

The `plic_t` class (`[riscv/devices.h:133-161]`, `[riscv/plic.cc:76-200]()`) manages external interrupts across hart contexts:
- **Interrupt Routing**: `set_interrupt_level(id, lvl)` updates source states (`[riscv/devices.h:138]()`).
- **Thresholds**: Context evaluation checks if the highest pending interrupt priority exceeds `c->priority_threshold` (`[riscv/plic.cc:121-123]()`).
- **MIP Update**: Asserts `MIP_MEIP` or `MIP_SEIP` on the target processor state (`[riscv/plic.cc:131-133]()`).

Sources: [riscv/devices.h:133-161](), [riscv/plic.cc:76-200]()

### APLIC: Advanced Platform-Level Interrupt Controller

The `aplic_t` class (`[riscv/devices.h:164-195]()`) implements the Advanced PLIC specification supporting hierarchical domain configuration, MSI generation (`send_msi()`), and interrupt delegation (`delegate()`) (`[riscv/devices.h:172-192]()`).

Sources: [riscv/devices.h:164-195]()

### ns16550_t: UART Model

The `ns16550_t` class (`[riscv/ns16550.cc:76-89]()`) implements a 16550-compatible UART:
- **FIFO & Registers**: Manages standard UART registers (`IER`, `IIR`, `FCR`, `LCR`, `LSR`, `MSR`, `SCR`) and an input `rx_queue` (`[riscv/ns16550.cc:76-89]()`).
- **Interrupts**: `update_interrupt()` asserts or clears interrupt lines via `intctrl->set_interrupt_level()` depending on data readiness and transmit buffer status (`[riscv/ns16550.cc:91-136]()`).

Sources: [riscv/ns16550.cc:76-330]()

## Device Factory System and FDT Integration

Spike instantiates and configures devices dynamically using a factory pattern combined with Flattened Device Tree (FDT) parsing.

```mermaid
graph LR
    subgraph "Code Entity Space"
        FACTORY["device_factory_t"]
        REG_MACRO["REGISTER_BUILTIN_DEVICE"]
        MAP["mmio_device_map()"]
        FDT_PARSE["fdt_parse_clint / fdt_parse_plic"]
        LIBFDT["libfdt C library"]
        BUS_ADD["bus_t::add_device"]
    end
    
    REG_MACRO --> MAP
    MAP --> FACTORY
    LIBFDT --> FDT_PARSE
    FDT_PARSE --> FACTORY
    FACTORY --> BUS_ADD
```
**Diagram: Device Factory and FDT Parsing Pipeline**

Sources: [riscv/abstract_device.h:26-55](), [riscv/dts.h:1-37](), [fdt/libfdt.h:1-50]()

- **`device_factory_t`**: Abstract interface providing `parse_from_fdt()` and `generate_dts()` methods (`[riscv/abstract_device.h:26-31]()`).
- **Registration Macros**: `REGISTER_BUILTIN_DEVICE` and `REGISTER_DEVICE` register factories into `mmio_device_map()` (`[riscv/abstract_device.h:38-54]()`).
- **`fdt` / `libfdt` Integration**: The vendored `libfdt` library (`[fdt/fdt.mk.in:1-19]`, `[fdt/fdt.c:1-40]()`) provides low-level device tree traversal (`fdt_check_header()`, `fdt_next_node()`), while `[riscv/dts.h:17-37]()` and `[riscv/dts.cc:203-505]()` provide higher-level wrappers like `fdt_parse_clint()`, `fdt_parse_plic()`, and `fdt_parse_ns16550()`.

Sources: [riscv/abstract_device.h:26-55](), [riscv/dts.h:1-37](), [fdt/fdt.mk.in:1-19](), [fdt/fdt.c:1-40]()

---

# Page: Host-Target Interface (HTIF)

# Host-Target Interface (HTIF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [fesvr/context.cc](fesvr/context.cc)
- [fesvr/context.h](fesvr/context.h)
- [fesvr/device.cc](fesvr/device.cc)
- [fesvr/device.h](fesvr/device.h)
- [fesvr/dtm.cc](fesvr/dtm.cc)
- [fesvr/dtm.h](fesvr/dtm.h)
- [fesvr/elf.h](fesvr/elf.h)
- [fesvr/elf2hex.cc](fesvr/elf2hex.cc)
- [fesvr/elfloader.cc](fesvr/elfloader.cc)
- [fesvr/elfloader.h](fesvr/elfloader.h)
- [fesvr/fesvr.ac](fesvr/fesvr.ac)
- [fesvr/htif.cc](fesvr/htif.cc)
- [fesvr/htif.h](fesvr/htif.h)
- [fesvr/htif_hexwriter.cc](fesvr/htif_hexwriter.cc)
- [fesvr/htif_hexwriter.h](fesvr/htif_hexwriter.h)
- [fesvr/htif_pthread.cc](fesvr/htif_pthread.cc)
- [fesvr/htif_pthread.h](fesvr/htif_pthread.h)
- [fesvr/memif.cc](fesvr/memif.cc)
- [fesvr/memif.h](fesvr/memif.h)
- [fesvr/option_parser.h](fesvr/option_parser.h)
- [fesvr/rfb.cc](fesvr/rfb.cc)
- [fesvr/rfb.h](fesvr/rfb.h)
- [fesvr/syscall.cc](fesvr/syscall.cc)
- [fesvr/syscall.h](fesvr/syscall.h)
- [fesvr/tsi.h](fesvr/tsi.h)
- [riscv/rom.cc](riscv/rom.cc)

</details>



## Purpose and Scope

The Host-Target Interface (HTIF) provides the communication infrastructure between a simulated RISC-V target and the host operating system (`fesvr`). HTIF handles ELF binary loading into simulated memory, system call proxying via `syscall_t`, peripheral device management, and debugging/serial transport helpers such as `dtm_t` and `tsi_t`. 

Sources: `[fesvr/htif.h:16-119]()`, `[fesvr/htif.cc:56-110]()`

## Architecture and Components

HTIF is organized around the base `htif_t` class (`[fesvr/htif.h:16-119]()`), which extends `chunked_memif_t` (`[fesvr/memif.h:16-31]()`) to manage memory chunks, device registration, and the tohost/fromhost communication loop. Specialized subclasses and helpers (`dtm_t` in `[fesvr/dtm.h:14-123]()`, `tsi_t`, `syscall_t` in `[fesvr/syscall.h:27-76]()`) handle specific transport layers and service requests.

--- Title: HTIF Class Hierarchy and Architecture ---
```mermaid
graph TB
    subgraph "fesvr/htif.h"
        HTIF["htif_t"]
    end
    subgraph "fesvr/memif.h"
        CHUNKED["chunked_memif_t"]
        MEMIF["memif_t"]
    end
    subgraph "fesvr/dtm.h"
        DTM["dtm_t"]
    end
    subgraph "fesvr/syscall.h"
        SYSCALL["syscall_t"]
    end
    subgraph "fesvr/device.cc"
        DEVLIST["device_list_t"]
    end

    DTM -->|"inherits from"| HTIF
    HTIF -->|"inherits from"| CHUNKED
    HTIF -->|"contains"| MEMIF
    HTIF -->|"contains"| SYSCALL
    HTIF -->|"contains"| DEVLIST
    SYSCALL -->|"implements"| DEVLIST
```

Sources: `[fesvr/htif.h:16-119]()`, `[fesvr/dtm.h:14-123]`, `[fesvr/tsi.h:18-55]()`, `[fesvr/syscall.h:27-76]()`

## Memory Interface Abstraction

HTIF separates chunk-level block operations from byte-level memory access through a two-tier interface structure: `chunked_memif_t` (`[fesvr/memif.h:16-31]()`) and `memif_t` (`[fesvr/memif.h:33-74]()`).

--- Title: Two-Tier Memory Interface Abstraction ---
```mermaid
graph TB
    subgraph "Memory Abstraction Layer"
        CMEM["chunked_memif_t"]
        MEMIF["memif_t"]
        HTIF["htif_t"]
    end

    subgraph "Operations"
        RC["read_chunk(addr, len, dst)"]
        WC["write_chunk(addr, len, src)"]
        RBYTES["read(addr, len, bytes)"]
        WBYTES["write(addr, len, bytes)"]
        RU64["read_uint64(addr)"]
        WU64["write_uint64(addr, val)"]
    end

    HTIF -->|"implements"| CMEM
    MEMIF -->|"wraps"| CMEM
    CMEM -->|"requires"| RC
    CMEM -->|"requires"| WC
    MEMIF -->|"provides"| RBYTES
    MEMIF -->|"provides"| WBYTES
    MEMIF -->|"provides"| RU64
    MEMIF -->|"provides"| WU64
```

The `chunked_memif_t` class defines pure virtual methods for block-level chunk reads and writes. The `memif_t` class wraps a `chunked_memif_t` pointer and provides granular scalar methods (`read_uint32`, `write_uint64`, etc.) and buffer transfers (`[fesvr/memif.cc:9-183]()`).

Sources: `[fesvr/memif.h:16-74]()`, `[fesvr/memif.cc:9-183]()`

## ELF Loading and Symbol Extraction

HTIF loads ELF binaries via `htif_t::load_program()` (`[fesvr/htif.cc:217-229]()`), which invokes `htif_t::load_payload()` (`[fesvr/htif.cc:133-179]()`) and `load_elf()` (`[fesvr/elfloader.cc:21-134]()`).

--- Title: ELF Binary Loading Flow ---
```mermaid
sequenceDiagram
    participant HTIF as "htif_t::load_program()"
    participant Payload as "htif_t::load_payload()"
    participant ElfLoader as "load_elf()"
    participant Memif as "memif_t"

    HTIF->>Payload: "targs[0]"
    Payload->>ElfLoader: "load_elf(path, memif, &entry, load_offset, expected_xlen)"
    ElfLoader->>ElfLoader: "mmap() ELF file and validate headers"
    loop "For each PT_LOAD segment"
        ElfLoader->>Memif: "write(load_addr, p_filesz, file_data)"
    end
    loop "For each symbol in .symtab"
        ElfLoader->>ElfLoader: "Extract symbol name and value"
    end
    ElfLoader-->>Payload: "Return symbol map and entry point"
    Payload-->>HTIF: "Return symbols"
```

The `load_elf()` function validates 32/64-bit XLEN matching (`[fesvr/elfloader.cc:41-43]()`), checks endianness compatibility (`[fesvr/elfloader.cc:109-129]()`), and populates memory segments. Following ELF loading, `htif_t::load_symbols()` (`[fesvr/htif.cc:181-215]()`) parses `tohost`, `fromhost`, `begin_signature`, and `end_signature` symbols.

Sources: `[fesvr/htif.cc:133-229]()`, `[fesvr/elfloader.cc:21-134]()`

## Tohost/Fromhost Communication Protocol

HTIF communicates with the target via two 64-bit memory locations: `tohost` and `fromhost`. The main execution loop is implemented in `htif_t::run()` (`[fesvr/htif.cc:260-313]()`).

--- Title: Tohost and Fromhost Communication Loop ---
```mermaid
sequenceDiagram
    participant Target as "RISC-V Target"
    participant Tohost as "tohost memory"
    participant RunLoop as "htif_t::run()"
    participant Fromhost as "fromhost memory"

    Target->>Tohost: "Write command or exit code"
    RunLoop->>Tohost: "Read tohost value"
    alt "tohost != 0"
        RunLoop->>Tohost: "Clear tohost (write 0)"
        RunLoop->>RunLoop: "Dispatch command to device list"
        RunLoop->>Fromhost: "Write response to fromhost"
    else "tohost == 0"
        RunLoop->>RunLoop: "Execute idle()"
    end
```

Endianness conversion utilities `htif_t::from_target()` and `htif_t::to_target()` (`[fesvr/htif.h:36-50]()`) ensure correct byte-swapping between host and target architectures during command marshaling.

Sources: `[fesvr/htif.cc:260-313]()`, `[fesvr/htif.h:36-50]()`

## System Call Proxying (`syscall_t`)

The `syscall_t` class (`[fesvr/syscall.h:27-76]()`) inherits from `device_t` and services system calls invoked by target binaries.

- **Handler Registration**: Maps Linux-compatible system call numbers (e.g., `sys_openat`, `sys_read`, `sys_write`, `sys_exit`) in `syscall_t::syscall_t()` (`[fesvr/syscall.cc:149-185]()`).
- **Dispatching**: `syscall_t::dispatch()` reads argument blocks from target memory (magic memory layout), executes the corresponding host system call, and writes return values back (`[fesvr/syscall.cc:465-477]()`).

Sources: `[fesvr/syscall.h:27-76]()`, `[fesvr/syscall.cc:149-185]()`, `[fesvr/syscall.cc:465-477]()`

## `fesvr` Helpers: DTM, TSI, and RFB

Fesvr provides alternative communication and debug transports that inherit from or interact with `htif_t`:

- **Debug Transport Module (`dtm_t`)**: Defined in `[fesvr/dtm.h:14-123]()`, `dtm_t` implements abstract RISC-V Debug Module commands over JTAG/DMI links (`[fesvr/dtm.cc:57-214]()`), supporting hart halt, resume, and register/CSR manipulation.
- **Target Serial Interface (`tsi_t`)**: Defined in `[fesvr/tsi.h:18-55]()`, `tsi_t` provides a packet-based serial stream interface for loading memory and controlling execution over an external socket or pipe.
- **Remote Frame Buffer (`rfb`)**: Handled via `--rfb=DISPLAY` command-line options (`[fesvr/htif.h:133-134]()`), enabling graphical framebuffer output emulation (`[fesvr/rfb.cc]()`).

Sources: `[fesvr/dtm.h:14-123]()`, `[fesvr/dtm.cc:57-214]()`, `[fesvr/tsi.h:18-55]()`, `[fesvr/htif.h:133-134]()`

---

# Page: Interactive Debugging

# Interactive Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



This document describes Spike's interactive command-line debugger, which provides direct inspection and control of simulation state during execution. The interactive debugger allows developers to examine registers, memory, program counter values, and control execution flow through a REPL-style interface implemented in `sim_t` [riscv/sim.h:30]() and `riscv/interactive.cc`.

For hardware-assisted debugging via JTAG and GDB integration, see the Debug Infrastructure section. This page focuses specifically on the interactive command-line interface available when Spike is launched with the `-d` flag or when execution is interrupted with `Ctrl+C` [spike_main/spike.cc:35](), [riscv/sim.cc:26-33]().

---

## Overview and Entry Point

The interactive debugger provides a command-line interface for inspecting and controlling the simulation. Users can examine processor state, set conditional breakpoints, and step through execution.

The interactive mode is entered through two primary mechanisms:
1. **Command-line flag**: Launching Spike with `-d` sets the `debug` flag in `sim_t`, causing the simulation loop to enter `sim_t::interactive()` [spike_main/spike.cc:35](), [riscv/sim.h:111](), [riscv/sim.h:131]().
2. **Signal handling**: Pressing `Ctrl+C` triggers the `handle_signal` handler, setting the global `ctrlc_pressed` flag which interrupts normal stepping and invokes interactive mode [riscv/sim.cc:26-33]().

Title: "Interactive Mode Entry Point and Event Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CLI["CommandLineFlag -d"]
        SIG["CtrlCSignalInterrupt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MAIN["main<br/>(spike.cc)"]
        SIM_CONSTRUCTOR["sim_t::sim_t<br/>(sim.cc:44-71)"]
        SIGNAL_HANDLER["handle_signal<br/>(sim.cc:27-33)"]
        INTERACTIVE["sim_t::interactive<br/>(interactive.cc)"]
    end

    CLI -->|"sets debug=true"| SIM_CONSTRUCTOR
    SIG -->|"invokes callback"| SIGNAL_HANDLER
    SIGNAL_HANDLER -->|"sets ctrlc_pressed=true"| INTERACTIVE
    SIM_CONSTRUCTOR -->|"enters REPL"| INTERACTIVE
    MAIN -->|"spawns simulation"| SIM_CONSTRUCTOR
```

Sources: [riscv/sim.cc:26-33](), [riscv/sim.cc:44-71](), [riscv/interactive.cc](), [spike_main/spike.cc:35](), [riscv/sim.h:111](), [riscv/sim.h:131]()

---

## Command System Architecture

The interactive debugger uses a function pointer dispatch table (`funcs`) to route commands to their corresponding handler methods within `sim_t` [riscv/sim.cc:134-160]().

Title: "Command Dispatch Architecture"
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        READLINE["readline<br/>(interactive.cc:109)"]
        PARSER["std::stringstream<br/>(sim.cc)"]
        DISPATCH_MAP["std::map<std::string, Handler><br/>(sim.cc:134-160)"]
        HANDLER["sim_t::interactive_reg<br/>(interactive.cc:607)"]
    end

    READLINE -->|"input string"| PARSER
    PARSER -->|"cmd + args"| DISPATCH_MAP
    DISPATCH_MAP -->|"member pointer"| HANDLER
```

### Command Registration Table

The command map is built in `sim_t::interactive()` mapping command strings to `sim_t` member functions:

| Command | Alias | Handler Method | Purpose |
| :--- | :--- | :--- | :--- |
| `run` | `r` | `interactive_run_noisy` | Resume execution with trace output [riscv/sim.h:137]() |
| `rs` | - | `interactive_run_silent` | Resume execution without trace [riscv/sim.h:138]() |
| `reg` | - | `interactive_reg` | Display integer registers [riscv/sim.h:140]() |
| `freg` | - | `interactive_freg` | Display floating-point registers [riscv/sim.h:141]() |
| `vreg` | - | `interactive_vreg` | Display vector registers [riscv/sim.h:139]() |
| `pc` | - | `interactive_pc` | Display program counter [riscv/sim.h:145]() |
| `insn` | - | `interactive_insn` | Display current instruction [riscv/sim.h:146]() |
| `priv` | - | `interactive_priv` | Display privilege level [riscv/sim.h:147]() |
| `mem` | - | `interactive_mem` | Display memory contents [riscv/sim.h:148]() |
| `str` | - | `interactive_str` | Display null-terminated string [riscv/sim.h:149]() |
| `dump` | - | `interactive_dumpmems` | Dump memory to binary files [riscv/sim.h:150]() |
| `mtime` | - | `interactive_mtime` | Display CLINT mtime value [riscv/sim.h:151]() |
| `mtimecmp` | - | `interactive_mtimecmp` | Display CLINT mtimecmp value [riscv/sim.h:152]() |
| `until` | - | `interactive_until_silent` | Run until condition is met [riscv/sim.h:154]() |
| `quit` | `q` | `interactive_quit` | Exit simulation [riscv/sim.h:135]() |
| `help` | `h` | `interactive_help` | Display help text [riscv/sim.h:134]() |

Sources: [riscv/sim.h:134-160](), [riscv/interactive.cc]()

---

## Command Input Sources

Commands originate from three prioritized sources managed inside `sim_t::interactive()`:
1. **Command File**: Specified via `--debug-cmd=<name>` [spike_main/spike.cc:44](), stored in `sim_t::cmd_file` [riscv/sim.h:100]().
2. **Socket Interface**: Enabled via `-s` when compiled with Boost ASIO, managed by `socketif_t` [riscv/sim.h:104]().
3. **Terminal Input (`stdin`)**: Processed via the custom `readline()` implementation [riscv/interactive.cc:109-254]().

Sources: [riscv/sim.h:100](), [riscv/sim.h:104](), [spike_main/spike.cc:44](), [riscv/interactive.cc:109-254]()

---

## Terminal Input Handling

The `readline()` function supports line editing, command history (`history_commands`), and ANSI escape sequences for cursor and arrow key navigation [riscv/interactive.cc:39](), [riscv/interactive.cc:109-254](). 

Key codes are buffered using `keybuffer_t` to handle multi-byte escape sequences for arrow keys (`KEYCODE_UP`, `KEYCODE_DOWN`, `KEYCODE_LEFT`, `KEYCODE_RIGHT`) and editing keys [riscv/interactive.cc:43-64]().

Sources: [riscv/interactive.cc:39](), [riscv/interactive.cc:43-64](), [riscv/interactive.cc:109-254]()

---

## State Inspection Commands

State inspection commands query individual harts (`processor_t`) via helper functions such as `sim_t::get_core()` [riscv/interactive.cc:66-73]().

Title: "Hart Introspection and State Access"
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        GET_CORE["sim_t::get_core<br/>(interactive.cc:66-73)"]
        PROC["processor_t*"]
        STATE["state_t*"]
        XPR["state->XPR"]
        FPR["state->FPR"]
        VPR["vectorUnit_t VU"]
        CSR["processor_t::get_csr"]
    end

    GET_CORE -->|"returns"| PROC
    PROC -->|"get_state()"| STATE
    STATE --> XPR
    STATE --> FPR
    STATE --> VPR
    PROC --> CSR
```

- **`reg <core> [reg]`**: Inspects integer registers (`XPR`) [riscv/interactive.cc:607-632]().
- **`freg <core> <reg>`**: Inspects floating-point registers (`FPR`) [riscv/interactive.cc:641-674]().
- **`vreg <core> [reg]`**: Inspects vector register state via `vectorUnit_t` [riscv/interactive.cc:550-605](), [riscv/vector_unit.h]().
- **`pc <core>`**: Displays the current program counter [riscv/interactive.cc:447-458]().
- **`insn <core>`**: Disassembles and displays the instruction at the current PC [riscv/interactive.cc:472-484]().

Sources: [riscv/interactive.cc:66-73](), [riscv/interactive.cc:447-484](), [riscv/interactive.cc:550-674]()

---

## Memory Inspection Commands

- **`mem [core] <hex addr>`**: Reads physical memory (if 1 argument) using `debug_mmu` or virtual memory (if 2 arguments) for a given hart [riscv/interactive.cc:676-722](), [riscv/sim.h:103]().
- **`str [core] <hex addr>`**: Traverses memory to print a null-terminated C-string [riscv/interactive.cc:724-747]().
- **`dump`**: Dumps all configured memory regions to binary files [riscv/interactive.cc:817-827]().

Sources: [riscv/sim.h:103](), [riscv/interactive.cc:676-747](), [riscv/interactive.cc:817-827]()

---

## Execution Control and Conditional Breakpoints

- **`run [count]` / `r [count]`**: Resumes simulation execution for a specified or unlimited instruction count, stepping in chunks of `INTERLEAVE` [riscv/sim.h:77](), [riscv/interactive.cc:405-431]().
- **`until` / `untiln` / `while`**: Evaluates conditional expressions involving registers, program counters, instructions, or memory values, running silently (`until`) or with trace output (`untiln`) until the predicate changes [riscv/interactive.cc:749-815]().

Sources: [riscv/sim.h:77](), [riscv/interactive.cc:405-431](), [riscv/interactive.cc:749-815]()

---

## Integration with Main Simulation Loop

The interactive debugger integrates with the execution loop via `sim_t::idle()` called by the `htif_t` simulation runner [riscv/sim.h:30](). When `debug` is true or `ctrlc_pressed` is set, `sim_t::interactive()` takes control, pausing hart execution and processing commands until a continuation or quit command is received [riscv/sim.cc:26-33](), [riscv/sim.h:111](), [riscv/sim.h:131]().

Sources: [riscv/sim.cc:26-33](), [riscv/sim.h:30](), [riscv/sim.h:111](), [riscv/sim.h:131]()

---

## Error Handling

Command validation errors throw `trap_interactive`, declared via `DECLARE_TRAP(-1, interactive)` [riscv/interactive.cc:37](), which is caught in `sim_t::interactive()` to print error messages to the output stream without crashing the simulation loop. Memory access or execution faults generate standard `trap_t` exceptions [riscv/interactive.cc:351]().

Sources: [riscv/interactive.cc:37](), [riscv/interactive.cc:342-352]()

---

# Page: Cache Models and Memory Tracing

# Cache Models and Memory Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/cachesim.cc](riscv/cachesim.cc)
- [riscv/cachesim.h](riscv/cachesim.h)
- [riscv/memtracer.h](riscv/memtracer.h)

</details>



This section documents Spike's optional cache simulation subsystem and memory tracing framework. The cache models (`cachesim_t`, `cache_sim_t`, `fa_cache_sim_t`) and memory tracer hooks (`memtracer_t`) allow developers to instrument instruction fetches, loads, and stores at runtime via command-line options such as `--ic`, `--dc`, and `--l2`.

---

## 1. Memory Tracing Architecture (`memtracer_t`)

Spike decouples memory access generation from analysis tools using the `memtracer_t` interface defined in `[riscv/memtracer.h:16-25]()`. The processor's memory management unit (MMU) reports memory events through this interface.

The core interface defines three primary virtual methods alongside an `access_type` enumeration (`LOAD`, `STORE`, `FETCH`) defined in `[riscv/memtracer.h:10-14]`:
- `interested_in_range(uint64_t begin, uint64_t end, access_type type)`: Determines whether the tracer cares about a specific address range and access type.
- `trace(uint64_t addr, size_t bytes, access_type type)`: Records an observed memory access.
- `clean_invalidate(uint64_t addr, size_t bytes, bool clean, bool inval)`: Handles cache maintenance operations (CMOs).

To allow multiple tracers to run simultaneously (e.g., separate instruction and data cache models), Spike provides `memtracer_list_t`, which aggregates multiple `memtracer_t` instances via its internal `list` vector and broadcasts events to all registered hooks `[riscv/memtracer.h:27-54]()`.

```mermaid
classDiagram
    direction TB
    class memtracer_t {
        <<interface>>
        +interested_in_range(uint64_t begin, uint64_t end, access_type type) bool
        +trace(uint64_t addr, size_t bytes, access_type type) void
        +clean_invalidate(uint64_t addr, size_t bytes, bool clean, bool inval) void
    }
    class memtracer_list_t {
        -std::vector~memtracer_t*~ list
        +empty() bool
        +interested_in_range(...) bool
        +trace(...) void
        +clean_invalidate(...) void
        +hook(memtracer_t* h) void
    }
    class cache_memtracer_t {
        #cache_sim_t* cache
        +set_miss_handler(cache_sim_t* mh) void
        +clean_invalidate(...) void
        +print_stats() void
    }
    class icache_sim_t {
        +interested_in_range(...) bool
        +trace(...) void
    }
    class dcache_sim_t {
        +interested_in_range(...) bool
        +trace(...) void
    }

    memtracer_t <|-- memtracer_list_t
    memtracer_t <|-- cache_memtracer_t
    cache_memtracer_t <|-- icache_sim_t
    cache_memtracer_t <|-- dcache_sim_t
    memtracer_list_t --> memtracer_t : "delegates to"
```
*Figure 3.5.1: Natural Language Space to Code Entity Space mapping for the memory tracer hierarchy.*

Sources: `[riscv/memtracer.h:10-54]`, `[riscv/cachesim.h:80-140]()`

---

## 2. Cache Simulator Core (`cache_sim_t` and `fa_cache_sim_t`)

The cache simulation engine provides parameterized set-associative and fully-associative cache models. The base class `cache_sim_t` is defined in `[riscv/cachesim.h:23-67]()` and implemented in `[riscv/cachesim.cc:9-182]()`.

### Set-Associative vs. Fully-Associative Caches
- **`cache_sim_t`**: Implements a standard $S$-set, $W$-way set-associative cache with configurable line size (`linesz`). It uses an index shift (`idx_shift`) derived from the line size to partition address bits into set index and tag fields `[riscv/cachesim.cc:40-61]()`.
- **`fa_cache_sim_t`**: Inherits from `cache_sim_t` and specializes fully-associative caches (instantiated via `cache_sim_t::construct()` when sets equal 1 and associativity is high) by using a `std::map<uint64_t, uint64_t>` to store tags, improving lookup efficiency for unstructured fully-associative structures `[riscv/cachesim.h:69-78]()`, `[riscv/cachesim.cc:24-38]`, `[riscv/cachesim.cc:184-207]()`.

### Replacement and Miss Handling
- **Replacement Policy**: Employs a linear feedback shift register (`lfsr_t`) to generate pseudorandom replacement indices within a set or fully-associative block `[riscv/cachesim.h:13-21]()`, `[riscv/cachesim.cc:112-119]()`.
- **Miss Handler and Writebacks**: If a cache miss occurs in `cache_sim_t::access()`, or if a dirty line (`DIRTY`) is evicted via `cache_sim_t::victimize()`, the cache generates a writeback or allocation request to its configured `miss_handler` (such as an L2 cache) `[riscv/cachesim.cc:121-157]()`.

```mermaid
flowchart TD
    Start["cache_sim_t::access(addr, bytes, store)"] --> CheckTag["cache_sim_t::check_tag(addr)"]
    CheckTag --> Hit{"Hit found?"}
    
    Hit -- Yes --> MarkDirty{"is store?"}
    MarkDirty -- Yes --> SetDirty["Set DIRTY bit on hit_way"]
    MarkDirty -- No --> Done["Return"]
    SetDirty --> Done

    Hit -- No --> Miss["Increment Read/Write Misses"]
    Miss --> Victimize["cache_sim_t::victimize(addr) -> get victim tag"]
    Victimize --> CheckDirtyVictim{"Victim VALID & DIRTY?"}
    
    CheckDirtyVictim -- Yes --> Writeback["Increment writebacks & forward dirty_addr to miss_handler"]
    CheckDirtyVictim -- No --> FetchLine
    Writeback --> FetchLine["Forward block allocation request to miss_handler"]

    FetchLine --> InstallTag["Install new tag with VALID bit"]
    InstallTag --> StoreCheck{"is store?"}
    StoreCheck -- Yes --> SetNewDirty["Set DIRTY bit on new way"]
    StoreCheck -- No --> Done
    SetNewDirty --> Done
```
*Figure 3.5.2: Control flow of cache access, hit/miss detection, victimization, and miss propagation.*

Sources: `[riscv/cachesim.h:13-78]`, `[riscv/cachesim.cc:9-207]()`

---

## 3. Command-Line Integration and Configuration

Spike exposes cache configuration flags via the command line interface. The configuration string format for `--ic`, `--dc`, and `--l2` follows the syntax parsed by `cache_sim_t::construct()`:
```text
sets:ways:blocksize
```
Where `sets` and `blocksize` must be positive powers of 2, and `blocksize` must be at least 8 bytes `[riscv/cachesim.cc:15-38]()`.

When these options are provided, Spike constructs `icache_sim_t`, `dcache_sim_t`, and optional L2 cache instances, connecting them via `cache_memtracer_t::set_miss_handler()` to form a memory hierarchy tracer attached to the processor's MMU. Upon simulation completion, each cache model automatically invokes `print_stats()` to dump access counts, read/write misses, writebacks, and miss rates to standard output `[riscv/cachesim.h:80-140]()`, `[riscv/cachesim.cc:71-98]()`.

Sources: `[riscv/cachesim.h:80-140]`, `[riscv/cachesim.cc:15-38]()`

---

# Page: ISA and Instruction Support

# ISA and Instruction Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [disasm/disasm.ac](disasm/disasm.ac)
- [disasm/disasm.cc](disasm/disasm.cc)
- [disasm/isa_parser.cc](disasm/isa_parser.cc)
- [disasm/regnames.cc](disasm/regnames.cc)
- [riscv/arith.h](riscv/arith.h)
- [riscv/common.h](riscv/common.h)
- [riscv/disasm.h](riscv/disasm.h)
- [riscv/encoding.h](riscv/encoding.h)
- [riscv/insn_template.cc](riscv/insn_template.cc)
- [riscv/insn_template.h](riscv/insn_template.h)
- [riscv/isa_parser.h](riscv/isa_parser.h)
- [riscv/riscv.mk.in](riscv/riscv.mk.in)
- [riscv/tracer.h](riscv/tracer.h)
- [spike_dasm/spike_dasm.ac](spike_dasm/spike_dasm.ac)

</details>



## Purpose and Scope

This page documents how Spike handles RISC-V ISA configuration, instruction encoding, and extension support across base ISAs and various standard extensions. It provides a high-level architectural overview of the ISA parser, instruction decoding/disassembly framework, vector and floating-point engines, scalar/packed-SIMD extensions, and custom extension plug-ins.

As a parent page, this section introduces key subsystems and links to detailed child pages:
- For ISA string parsing, extension dependency resolution, and configuration validation, see [ISA Parser and Extension Management](#4.1).
- For instruction encodings (`encoding.h`), disassembler implementation, and opcode-overlap checking, see [Instruction Encoding and Disassembly](#4.2).
- For vector register files, `vectorUnit_t`, and vector instruction families, see [Vector Extension Implementation](#4.3).
- For SoftFloat library integration, IEEE 754 types, and rounding modes, see [Floating-Point Support](#4.4).
- For base integer, bit manipulation, scalar crypto, shadow stacks (`Zicfilp`/`Zicfiss`), and packed-SIMD extensions, see [Scalar and Packed-SIMD Extensions](#4.5).
- For the `extension_t` plugin mechanism and RoCC coprocessor interface, see [Custom Extensions and RoCC](#4.6).

Sources: [README.md:11-87](), [riscv/riscv.mk.in:1-85]()

---

## 4.1. ISA Parser and Extension Management

Spike uses an **ISA string** (e.g., `rv64imafdcv`) to configure which instruction set extensions are available. The `isa_parser_t` class parses these strings, populates an extension bitset, and resolves complex extension dependencies (such as `a` implying `zaamo` and `zalrsc`) via `extension_info_t` structures defined in [disasm/isa_parser.cc:55-116](). It also computes core architectural limits like maximum XLEN, VLEN, and ELEN as declared in [riscv/isa_parser.h:148-186]().

**ISA Parser Architecture**

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        Parser["isa_parser_t::isa_parser_t()"]
        Infos["extension_infos[]"]
        Table["extension_table"]
    end
    ISAString["--isa String"] --> Parser
    Parser --> Infos
    Infos --> Table
```
Sources: [disasm/isa_parser.cc:55-116](), [riscv/isa_parser.h:148-186]()

For detailed information on extension dependency resolution, configuration validation, and supported features, see [ISA Parser and Extension Management](#4.1).

---

## 4.2. Instruction Encoding and Disassembly

Instruction bit patterns and match/mask constants are auto-generated from the `riscv-opcodes` repository into `encoding.h` [riscv/encoding.h:1-8](). The `disassembler_t` class utilizes these definitions alongside specialized argument extractors (`xrd`, `xrs1`, `imm`, `csr`) implemented in [disasm/disasm.cc:24-194]() to translate binary machine instructions into human-readable assembly.

**Instruction Match/Mask Flow**

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        Disasm["disassembler_t"]
        Insn["disasm_insn_t"]
        Func["disassembler_t::lookup()"]
    end
    MachineInsn["insn_t bits"] --> Func
    Func --> Disasm
    Disasm --> Insn
```
Sources: [riscv/encoding.h:1-8](), [disasm/disasm.cc:24-194](), [disasm/disasm.h:83-109]()

For details on instruction lookup tables, opcode-overlap checking (`check-opcode-overlap.t.cc`), and disassembly formatting, see [Instruction Encoding and Disassembly](#4.2).

---

## 4.3. Vector Extension Implementation

The Vector (V) extension is managed by the `vectorUnit_t` class, which handles vector register state, dynamic vector length (`vlen`), element width (`elen`), and execution macros (`v_ext_macros.h`) [riscv/isa_parser.h:155-156](). Specialized operations include vector cryptography (`Zvbb`, `Zvbc`, `Zvkned`) and bulk dot products as listed in [README.md:70-80]().

**Vector Unit Organization**

```mermaid
flowchart TB
    PROC["processor_t"]
    VEC_UNIT["vectorUnit_t"]
    REGS["Vector Register File vreg_t"]
    OPS["Vector Operations riscv/insns/v*.h"]
    
    PROC --> VEC_UNIT
    VEC_UNIT --> REGS
    VEC_UNIT --> OPS
```
Sources: [riscv/riscv.mk.in:51](), [README.md:26](), [README.md:70-80]()

### 4.3.1. Vector Instruction Families
Spike organizes vector instructions into modular implementation headers under `riscv/insns/v*.h`, covering arithmetic, saturating ops, permutation/slide/gather, mask operations, type conversions, reductions, and cryptographic augmentations.

For complete implementation details on vector registers and instruction families, see [Vector Extension Implementation](#4.3).

---

## 4.4. Floating-Point Support

Floating-point operations rely on the integrated SoftFloat library, providing full IEEE 754 compliance across single (`f32`), double (`f64`), quad (`f128`), half (`f16`), bfloat16 (`bf16`), and emerging low-precision formats (`e4m3`, `e5m2`) [README.md:20-22, 32](). The subsystem manages dynamic rounding modes, floating-point status flags, and exception handling [disasm/disasm.cc:150-153]().

Sources: [README.md:20-22, 32](), [disasm/disasm.cc:150-153]()

For details on SoftFloat integration, types, rounding modes, and exceptions, see [Floating-Point Support](#4.4).

---

## 4.5. Scalar and Packed-SIMD Extensions

Spike implements a vast range of scalar and packed-SIMD instruction set extensions, including base integer (I, E), multiply/divide (M), atomics (A), compressed instructions (C), bit manipulation (B, `Zba`, `Zbb`, `Zbc`, `Zbs`), scalar cryptography (`Zk*`), control-flow integrity shadow stacks (`Zicfilp`, `Zicfiss`), table-based compression (`Zcmp`, `Zcmt`), and packed-SIMD P extension macros [README.md:12-36](), [README.md:53-66](), and [riscv/riscv.mk.in:93-210]().

Sources: [README.md:12-36](), [README.md:53-66](), [riscv/riscv.mk.in:93-210]()

For implementation specifics on these scalar and packed-SIMD extensions, see [Scalar and Packed-SIMD Extensions](#4.5).

---

## 4.6. Custom Extensions and RoCC

For rapid prototyping and hardware acceleration testing, Spike provides the `extension_t` plugin mechanism and the `rocc_t` (RISC-V Coprocessor Interface) coprocessor framework [riscv/riscv.mk.in:36, 46](). Custom plugins can introduce user-defined instructions, custom CSRs, and state extensions loaded dynamically at runtime. Example plugins include `dummy_rocc` and `cflush`.

Sources: [riscv/riscv.mk.in:36, 46]()

For guidance on writing plugins, utilizing `rocc_t`, and adding custom CSRs, see [Custom Extensions and RoCC](#4.6).

---

# Page: ISA Parser and Extension Management

# ISA Parser and Extension Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [disasm/disasm.ac](disasm/disasm.ac)
- [disasm/disasm.cc](disasm/disasm.cc)
- [disasm/isa_parser.cc](disasm/isa_parser.cc)
- [disasm/regnames.cc](disasm/regnames.cc)
- [riscv/arith.h](riscv/arith.h)
- [riscv/common.h](riscv/common.h)
- [riscv/disasm.h](riscv/disasm.h)
- [riscv/encoding.h](riscv/encoding.h)
- [riscv/insn_template.cc](riscv/insn_template.cc)
- [riscv/insn_template.h](riscv/insn_template.h)
- [riscv/isa_parser.h](riscv/isa_parser.h)
- [riscv/riscv.mk.in](riscv/riscv.mk.in)
- [riscv/tracer.h](riscv/tracer.h)
- [spike_dasm/spike_dasm.ac](spike_dasm/spike_dasm.ac)

</details>



## Purpose and Scope

The `isa_parser_t` class parses RISC-V ISA specification strings (e.g., `rv64imafdcv_zba_zbb_zicond`) and maintains a bitset of enabled RISC-V extensions [riscv/isa_parser.h:154-192](). It validates extension dependencies, detects conflicts, and provides a query interface for determining instruction validity across the simulator. The parser is constructed once during simulator initialization and queried by `processor_t`, `disassembler_t`, and vector/floating-point subsystems.

Key responsibilities:
- Parse ISA strings conforming to RISC-V naming conventions into internal representations.
- Resolve extension dependencies and implication chains (e.g., `D` requires `F`, `V` implies `zve64d` and `zvl128b`) [disasm/isa_parser.cc:84-188]().
- Validate extension compatibility and configure hardware feature flags.
- Determine architectural parameters: `max_xlen`, vector length (`vlen`), maximum element width (`elen`), and the `max_isa` register bitmask [riscv/isa_parser.h:158-162]().
- Provide a high-performance extension query interface via `extension_enabled()` [riscv/isa_parser.h:169-171]().

Sources: [riscv/isa_parser.h:154-192](), [disasm/isa_parser.cc:55-188]()

---

## Class Architecture and Data Structures

**Diagram: Natural Language to Code Entities: isa_parser_t Architecture**

```mermaid
graph TB
"ISA String Input" -->|"const char* str"| PARSER["class isa_parser_t\n[riscv/isa_parser.h:154]"]
"Privilege Input" -->|"const char* priv"| PARSER

subgraph "isa_parser_t State Members"
    PARSER --> MAX_XLEN["unsigned max_xlen\n[riscv/isa_parser.h:179]"]
    PARSER --> MAX_ISA["reg_t max_isa\n[riscv/isa_parser.h:180]"]
    PARSER --> VLEN["reg_t vlen\n[riscv/isa_parser.h:181]"]
    PARSER --> ELEN["reg_t elen\n[riscv/isa_parser.h:182]"]
    PARSER --> EXT_TBL["std::bitset<NUM_ISA_EXTENSIONS> extension_table\n[riscv/isa_parser.h:185]"]
    PARSER --> EXT_SET["std::set<std::string> extensions\n[riscv/isa_parser.h:187]"]
end

subgraph "Public Query API"
    EXT_TBL --> FN_EN["extension_enabled()\n[riscv/isa_parser.h:169]"]
    MAX_XLEN --> FN_XLEN["get_max_xlen()\n[riscv/isa_parser.h:158]"]
    VLEN --> FN_VLEN["get_vlen()\n[riscv/isa_parser.h:161]"]
    ELEN --> FN_ELEN["get_elen()\n[riscv/isa_parser.h:162]"]
end

subgraph "Subsystem Consumers"
    FN_EN --> PROC["processor_t\n[riscv/processor.h]"]
    FN_EN --> DISASM["disassembler_t\n[riscv/disasm.h:83]"]
    FN_VLEN --> VU["vectorUnit_t\n[riscv/vector_unit.h]"]
end
```

Sources: [riscv/isa_parser.h:154-192](), [disasm/isa_parser.cc:55-188]()

The resulting `isa_parser_t` instance is immutable during execution. The internal data structures store parsed states as follows:

| Member Variable | C++ Type | Purpose |
|----------------|----------|---------|
| `extension_table` | `std::bitset<NUM_ISA_EXTENSIONS>` | Bitset tracking enabled standard and multi-letter extensions by enum index [riscv/isa_parser.h:185]() |
| `max_xlen` | `unsigned` | Maximum integer register width (32 or 64) [riscv/isa_parser.h:179]() |
| `max_isa` | `reg_t` | Encoded value used for `misa` CSR initialization [riscv/isa_parser.h:180]() |
| `vlen` | `reg_t` | Vector register length in bits (0 if unconfigured) [riscv/isa_parser.h:181]() |
| `elen` | `reg_t` | Maximum vector element width in bits (0 if unconfigured) [riscv/isa_parser.h:182]() |
| `isa_string` | `std::string` | Normalized lowercase canonical ISA string [riscv/isa_parser.h:186]() |
| `extensions` | `std::set<std::string>` | Set storing custom or vendor extension names (X extensions) [riscv/isa_parser.h:187]() |

Sources: [riscv/isa_parser.h:178-188]()

---

## ISA String Format and Parsing Algorithm

RISC-V ISA strings processed by `isa_parser_t` follow the standard specification format: `rv{32|64}{base}{std_exts}[_{multi_letter_ext}]*`.

### Parsing Workflow

The constructor in `disasm/isa_parser.cc` executes a series of validation and tokenization phases:
1. **String Normalization**: Converts the input string to lowercase via `strtolower()` [disasm/isa_parser.cc:9-15]().
2. **Prefix Extraction**: Inspects the `rv32` or `rv64` prefix to establish `max_xlen`.
3. **Base ISA Parsing**: Identifies base integer instruction sets (`i`, `e`) or shorthand groups like `g` (which expands to `imafd`).
4. **Standard Extension Parsing**: Iterates through single-letter standard extensions in canonical order.
5. **Multi-letter Extension Lookup**: Parses underscore-separated tokens (`z*`, `s*`, `x*`) against the `extension_infos` lookup table [disasm/isa_parser.cc:84-188]().

Sources: [disasm/isa_parser.cc:7-212]()

---

## Extension Enumeration and Table Management

Extensions are indexed using the `isa_extension_t` enumeration [riscv/isa_parser.h:11-147]():
- **Standard Extensions**: Map ASCII characters `'A'` through `'Z'` directly into indices `65` to `90`.
- **Multi-Letter Extensions**: Enumerated sequentially starting at `EXT_ZFH = 'Z' + 1` [riscv/isa_parser.h:13]().
- **Custom Extensions**: Handled via the `extensions` set when prefixed with `x`.

Sources: [riscv/isa_parser.h:11-147]()

---

## Dependency Resolution and Implication Chains

**Diagram: Natural Language to Code Entities: Extension Implication Resolution**

```mermaid
graph TD
subgraph "Extension Definition Table"
    EI["struct extension_info_t\n[disasm/isa_parser.cc:55]"]
    EI -->|"enables vector bit"| V_EXT["'v' extension\n[disasm/isa_parser.cc:95]"]
    EI -->|"implies sub-extensions"| IMP["std::vector<const char*> implies\n[disasm/isa_parser.cc:59]"]
end

subgraph "Code Execution Flow"
    PARSER_CC["isa_parser_t Constructor\n[disasm/isa_parser.cc:7]"] --> ADD_EXT["add_extension()\n[disasm/isa_parser.cc:190]"]
    ADD_EXT --> LOOKUP["Lookup in extension_infos[]\n[disasm/isa_parser.cc:84]"]
    LOOKUP --> SET_BIT["extension_table[enables] = true\n[riscv/isa_parser.h:185]"]
    LOOKUP --> RECURSE["Recursive add_extension() for each item in implies\n[disasm/isa_parser.cc:62]"]
end
```

Sources: [disasm/isa_parser.cc:55-68](), [disasm/isa_parser.cc:190-192]()

The parser resolves dependencies via `extension_info_t` structures, which define direct bits to enable (`enables`) and recursive prerequisite strings to parse (`implies`) [disasm/isa_parser.cc:55-68](). For example, enabling the `v` extension automatically pulls in `zve64d` and `zvl128b`, which in turn imply floating-point and core vector features [disasm/isa_parser.cc:95]().

Sources: [disasm/isa_parser.cc:55-68](), [disasm/isa_parser.cc:84-188]()

---

## Determining Supported Features (XLEN, VLEN, ELEN)

Based on the parsed extension bitset and flags, `isa_parser_t` computes core hardware constraints:
- **XLEN**: Set to `32` or `64` based on the architecture prefix [riscv/isa_parser.h:179]().
- **VLEN**: Evaluated from vector length extension tokens (e.g., `zvl128b`, `zvl32b`, or default vector configurations) [riscv/isa_parser.cc:95]().
- **ELEN**: Determined by maximum element width requirements from `zve32` or `zve64` family extensions [disasm/isa_parser.cc:128-132]().
- **misa Register Mask**: Constructed dynamically by checking enabled standard single-letter extension bits [riscv/isa_parser.h:159]().

Sources: [riscv/isa_parser.h:154-192](), [disasm/isa_parser.cc:84-188]()

---

## Integration and Consumers

The parser instance is queried across instruction decoding, execution pipelines, and disassembler lookups to guard feature-dependent instructions.

### Public Query Interface
- `bool extension_enabled(isa_extension_t ext) const`: Primary lookup query returning whether a given extension bit is set [riscv/isa_parser.h:169-171]().
- `unsigned get_max_xlen() const`: Returns the maximum supported register width [riscv/isa_parser.h:158]().
- `reg_t get_vlen() const`: Returns vector register length in bits [riscv/isa_parser.h:161]().
- `reg_t get_elen() const`: Returns maximum vector element width [riscv/isa_parser.h:162]().

Sources: [riscv/isa_parser.h:154-192]()

---

# Page: Instruction Encoding and Disassembly

# Instruction Encoding and Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [disasm/disasm.ac](disasm/disasm.ac)
- [disasm/disasm.cc](disasm/disasm.cc)
- [disasm/isa_parser.cc](disasm/isa_parser.cc)
- [disasm/regnames.cc](disasm/regnames.cc)
- [riscv/arith.h](riscv/arith.h)
- [riscv/check-opcode-overlap.t.cc](riscv/check-opcode-overlap.t.cc)
- [riscv/common.h](riscv/common.h)
- [riscv/disasm.h](riscv/disasm.h)
- [riscv/encoding.h](riscv/encoding.h)
- [riscv/insn_template.cc](riscv/insn_template.cc)
- [riscv/insn_template.h](riscv/insn_template.h)
- [riscv/insns/c_flw.h](riscv/insns/c_flw.h)
- [riscv/insns/c_flwsp.h](riscv/insns/c_flwsp.h)
- [riscv/insns/c_fsd.h](riscv/insns/c_fsd.h)
- [riscv/insns/c_fsdsp.h](riscv/insns/c_fsdsp.h)
- [riscv/insns/c_fsw.h](riscv/insns/c_fsw.h)
- [riscv/insns/c_fswsp.h](riscv/insns/c_fswsp.h)
- [riscv/insns/c_lw.h](riscv/insns/c_lw.h)
- [riscv/insns/c_lwsp.h](riscv/insns/c_lwsp.h)
- [riscv/insns/c_sw.h](riscv/insns/c_sw.h)
- [riscv/insns/c_swsp.h](riscv/insns/c_swsp.h)
- [riscv/isa_parser.h](riscv/isa_parser.h)
- [riscv/overlap_list.h](riscv/overlap_list.h)
- [riscv/riscv.mk.in](riscv/riscv.mk.in)
- [riscv/tracer.h](riscv/tracer.h)
- [spike_dasm/spike-dasm.cc](spike_dasm/spike-dasm.cc)
- [spike_dasm/spike_dasm.ac](spike_dasm/spike_dasm.ac)
- [spike_dasm/spike_dasm.mk.in](spike_dasm/spike_dasm.mk.in)
- [spike_main/spike_main.ac](spike_main/spike_main.ac)
- [spike_main/termios-xspike.cc](spike_main/termios-xspike.cc)
- [spike_main/xspike.cc](spike_main/xspike.cc)

</details>



This page documents how RISC-V instructions are encoded, generated via external repositories, and disassembled in Spike. It covers instruction encoding constants (`MATCH_*`/`MASK_*`) in `encoding.h`, the `disassembler_t` lookup and hashing implementation, opcode-overlap checking, the standalone `spike-dasm` utility, and the relationship with `riscv-opcodes` code generation.

For instruction execution details, see section 2.2. For ISA string parsing and extension management, see section 4.1.

## Instruction Encoding Constants and `riscv-opcodes` Generation

Spike relies on instruction encoding constants generated automatically from the external [riscv-opcodes](https://github.com/riscv/riscv-opcodes) repository [riscv/encoding.h:5-8](). The build output is written to `riscv/encoding.h`, providing C preprocessor macros for `MATCH_*` and `MASK_*` pairs as well as control and status register (CSR) bitfield definitions (`MSTATUS_*`, `DCSR_*`, `MCONTROL_*`, `MIP_*`) [riscv/encoding.h:21-174]().

During decoding and disassembly, instruction matching is performed by evaluating whether a given binary instruction bit pattern satisfies the match and mask criteria:

$$\text{bits} \ \& \ \text{mask} == \text{match}$$

This comparison logic is encapsulated in `disasm_insn_t::operator==` [riscv/disasm.h:38-41]().

Title: Encoding Data Flow from riscv-opcodes to disasm_insn_t

```mermaid
graph TB
    subgraph "External Tooling"
        ROPC["riscv-opcodes Repository<br/>make install"]
    end
    
    subgraph "Code Entity Space: riscv/encoding.h"
        ENCH["encoding.h<br/>MATCH_* and MASK_* macros<br/>CSR bitfield definitions"]
    end
    
    subgraph "Code Entity Space: riscv/disasm.h"
        DISINS["disasm_insn_t<br/>operator==(insn_t insn)<br/>to_string(insn_t insn)"]
    end
    
    ROPC -->|generates| ENCH
    ENCH -->|supplies match/mask| DISINS
```

Sources: [riscv/encoding.h:1-174](), [riscv/disasm.h:38-41]()

## Disassembler Implementation (`disassembler_t`)

The `disassembler_t` class, declared in `riscv/disasm.h` and implemented in `disasm/disasm.cc`, performs fast instruction decoding and string conversion [riscv/disasm.h:83-109](). It manages instruction lookups using a fixed-size hash table (`chain`) containing vectors of pointers to `disasm_insn_t` [riscv/disasm.h:95-96]().

When `disassembler_t::lookup(insn_t insn)` or `disassembler_t::disassemble(insn_t insn)` is called, the simulator hashes the instruction bits using `disassembler_t::hash` [riscv/disasm.h:105-108]():

```cpp
  static unsigned int hash(insn_bits_t insn, unsigned int mask)
  {
    return (insn & mask) % HASH_SIZE;
  }
```
[riscv/disasm.h:105-108]

The `disassembler_t` constructor initializes lookup tables by calling `add_instructions()` based on the active `isa_parser_t` configuration [riscv/disasm.h:86-98](). Operand formatting is delegated to subclasses of `arg_t` (such as `xrd`, `imm`, `csr`, `frd`, etc.) defined in `disasm/disasm.cc` [disasm/disasm.cc:24-214]().

Title: Disassembler Class Hierarchy and Lookup Flow

```mermaid
graph TB
    subgraph "Code Entity Space: disasm/disasm.h"
        DTOR["disassembler_t<br/>lookup(insn_t insn)<br/>disassemble(insn_t insn)<br/>chain[HASH_SIZE+1]"]
        DINS["disasm_insn_t<br/>match, mask, name, args"]
        ARG["arg_t<br/>Virtual base class"]
    end
    
    subgraph "Code Entity Space: disasm/disasm.cc"
        ARGFMT["Concrete Operands<br/>xrd, xrs1, imm, csr, rm"]
    end
    
    DTOR -->|probes| DINS
    DINS -->|uses| ARG
    ARG <|-- ARGFMT
```

Sources: [riscv/disasm.h:83-111](), [disasm/disasm.cc:3-214]()

## Opcode-Overlap Checking

RISC-V ISA extensions frequently introduce instruction encodings that overlap with existing base or extension instructions (e.g., compressed floating-point loads/stores overlapping with 16-bit stack-pointer loads/stores, or custom control-flow integrity instructions overlapping with `auipc`) [riscv/overlap_list.h:1-35]().

Spike tracks these overlaps explicitly in `riscv/overlap_list.h` using `DECLARE_OVERLAP_INSN` and `DECLARE_OVERLAP_INSN_RV64` macros [riscv/overlap_list.h:1-97](). These declarations are verified by build-time tests in `riscv/check-opcode-overlap.t.cc` to ensure proper disambiguation order and prevent silent decoding ambiguity [riscv/riscv.mk.in:86-88]().

Title: Opcode Overlap Resolution Mechanism

```mermaid
graph TB
    subgraph "Code Entity Space: riscv/overlap_list.h"
        OVERLAP["DECLARE_OVERLAP_INSN(c_flw, EXT_ZCF)<br/>DECLARE_OVERLAP_INSN(lpad, EXT_ZICFILP)<br/>DECLARE_OVERLAP_INSN(cm_push, EXT_ZCMP)"]
    end
    
    subgraph "Code Entity Space: riscv/check-opcode-overlap.t.cc"
        CHECKER["check-opcode-overlap.t.cc<br/>Build-time verification test"]
    end
    
    OVERLAP -->|verified by| CHECKER
```

Sources: [riscv/overlap_list.h:1-97](), [riscv/riscv.mk.in:86-88]()

## Standalone Disassembler (`spike-dasm`)

The `spike-dasm` utility located in `spike_dasm/spike-dasm.cc` provides a command-line tool that scans text inputs for `DASM(...)` patterns containing hexadecimal instruction encodings and replaces them with disassembled assembly strings [spike_dasm/spike-dasm.cc:1-69]().

`spike-dasm` instantiates an `isa_parser_t` and a `disassembler_t`, supports optional custom extension loading via `--extension`, and parses command-line options using `option_parser_t` from `fesvr` [spike_dasm/spike-dasm.cc:25-39]().

Title: Spike-Dasm Execution Flow

```mermaid
graph TB
    subgraph "Code Entity Space: spike_dasm/spike-dasm.cc"
        MAIN["main(int argc, char** argv)<br/>parses --isa and --extension"]
        PARSER["isa_parser_t<br/>Configures ISA capabilities"]
        DISASM["disassembler_t<br/>Disassembles hex bit patterns"]
    end
    
    subgraph "Target Input"
        STDIN["std::cin<br/>Searches for DASM(hex_bits)"]
    end
    
    MAIN --> PARSER
    PARSER --> DISASM
    STDIN -->|pipes stream| MAIN
    DISASM -->|replaces DASM string| MAIN
```

Sources: [spike_dasm/spike-dasm.cc:1-69]()

---

# Page: Vector Extension Implementation

# Vector Extension Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/test-dret-pelp.cc](ci-tests/test-dret-pelp.cc)
- [riscv/bulknormdot.h](riscv/bulknormdot.h)
- [riscv/decode_macros.h](riscv/decode_macros.h)
- [riscv/insns/dret.h](riscv/insns/dret.h)
- [riscv/insns/hfence_gvma.h](riscv/insns/hfence_gvma.h)
- [riscv/insns/hfence_vvma.h](riscv/insns/hfence_vvma.h)
- [riscv/insns/mret.h](riscv/insns/mret.h)
- [riscv/insns/sfence_vma.h](riscv/insns/sfence_vma.h)
- [riscv/insns/sret.h](riscv/insns/sret.h)
- [riscv/insns/vmsgtu_vi.h](riscv/insns/vmsgtu_vi.h)
- [riscv/insns/vmsleu_vi.h](riscv/insns/vmsleu_vi.h)
- [riscv/insns/vmvnfr_v.h](riscv/insns/vmvnfr_v.h)
- [riscv/insns/vs1r_v.h](riscv/insns/vs1r_v.h)
- [riscv/insns/vsaddu_vi.h](riscv/insns/vsaddu_vi.h)
- [riscv/insns/vsetivli.h](riscv/insns/vsetivli.h)
- [riscv/insns/vsetvl.h](riscv/insns/vsetvl.h)
- [riscv/insns/vsetvli.h](riscv/insns/vsetvli.h)
- [riscv/insns/wfi.h](riscv/insns/wfi.h)
- [riscv/v_ext_macros.h](riscv/v_ext_macros.h)
- [riscv/vector_unit.cc](riscv/vector_unit.cc)
- [riscv/vector_unit.h](riscv/vector_unit.h)
- [riscv/zvbdot.h](riscv/zvbdot.h)

</details>



## Purpose and Scope

This document details the high-level implementation of the RISC-V Vector Extension (RVV) in Spike. It focuses on the `vectorUnit_t` class that manages vector architectural state, vector CSRs, vector register storage, and the macro infrastructure (`v_ext_macros.h`) used for implementing vector instructions. 

This is a parent page. For detailed surveys of specific instruction families (arithmetic, permutations, mask operations, reductions, and Zvk crypto/Zvzip macros), see [Vector Instruction Families](#4.3.1).

**Sources:** [riscv/vector_unit.h:87-208](), [riscv/vector_unit.cc:8-28]()

---

## vectorUnit_t Architecture

The `vectorUnit_t` class defined in [riscv/vector_unit.h:87-208]() is instantiated within each `processor_t` instance and acts as the central coordinator for all vector extension state. It maintains the vector register file memory, vector control and status registers (`vl`, `vtype`, `vstart`, `vxrm`, `vxsat`, `vcsr`, `vlenb`, `mtype`), and active configuration parameters such as `vsew`, `vflmul`, and execution limits like `VLEN` and `ELEN`. Initialization and CSR registration are performed in `vectorUnit_t::reset()` [riscv/vector_unit.cc:8-33]().

Title: vectorUnit_t Code Entity Architecture
```mermaid
graph TB
    subgraph "processor_t"
        P["processor_t"]
        VU["vectorUnit_t vectorUnit_t"]
    end
    
    subgraph "vector_unit.cc/h Storage"
        REGFILE["void* reg_file (NVPR * vlenb)"]
        R0["NVPR v0-v31"]
    end
    
    subgraph "Vector CSRs (csrs.h)"
        VL["vector_csr_t vl (CSR_VL)"]
        VTYPE["vector_csr_t vtype (CSR_VTYPE)"]
        VSTART["vector_csr_t vstart (CSR_VSTART)"]
        VLENB["vector_csr_t vlenb (CSR_VLENB)"]
        VXRM["vector_csr_t vxrm (CSR_VXRM)"]
        VCSR["composite_csr_t vcsr (CSR_VCSR)"]
    end
    
    subgraph "Vector Configuration Fields"
        VSEW["reg_t vsew"]
        VFLMUL["float vflmul"]
        VLMAX["reg_t vlmax"]
        VTA["reg_t vta"]
        VMA["reg_t vma"]
        VILL["bool vill"]
    end
    
    P -->|owns| VU
    VU -->|allocates| REGFILE
    REGFILE --> R0
    
    VU -->|manages| VL
    VU -->|manages| VTYPE
    VU -->|manages| VSTART
    VU -->|manages| VLENB
    VU -->|manages| VXRM
    VU -->|manages| VCSR
    
    VU -->|maintains| VSEW
    VU -->|maintains| VFLMUL
    VU -->|maintains| VLMAX
    VU -->|maintains| VTA
    VU -->|maintains| VMA
    VU -->|maintains| VILL
    
    VCSR -->|combines| VXRM
```

**Sources:** [riscv/vector_unit.h:87-208](), [riscv/vector_unit.cc:8-33]()

---

## Vector Register File Management

The vector register file is allocated as a contiguous block of memory (`reg_file`) during `vectorUnit_t::reset()` [riscv/vector_unit.cc:8-15]() sized for 32 vector registers (`NVPR`) multiplied by `vlenb` bytes per register. 

Spike provides robust templated accessors to handle variable element widths (`vsew`) and register group multipliers (`LMUL`):
- `vectorUnit_t::elt<T>(vReg, n, is_write)` [riscv/vector_unit.h:110-126]() accesses individual elements of type `T`.
- `vectorUnit_t::elt_group<EG>(vReg, n, is_write)` [riscv/vector_unit.h:145-174]() accesses element groups (such as `EGU32x4_t`) spanning multiple registers when `LMUL > 1`.
- `vectorUnit_t::mask_elt` and `vectorUnit_t::set_mask_elt` [riscv/vector_unit.h:176-185]() manipulate predicate mask bits within register elements.

Title: Element and Group Access Code Entities
```mermaid
graph LR
    subgraph "vector_unit.h Accessors"
        ELT["vectorUnit_t::elt&lt;T&gt;"]
        ELTGRP["vectorUnit_t::elt_group&lt;EG&gt;"]
        MASKELT["vectorUnit_t::mask_elt"]
        
        CALC["reg_file + vReg * (VLEN / 8) + offset"]
        
        ELT -->|computes index| CALC
        ELTGRP -->|spans registers| CALC
        MASKELT -->|reads bit offset| ELT
    end
```

**Sources:** [riscv/vector_unit.h:110-185](), [riscv/vector_unit.cc:91-102]()

---

## Vector Configuration (`vsetvl`)

Configuration of the vector unit is driven by the `vectorUnit_t::set_vl` method [riscv/vector_unit.cc:91-166](), invoked by `vsetvl`, `vsetvli`, and `vsetivli` instructions. 

This function decodes `vtype` parameters to determine:
- **SEW:** Selected element width (`vsew`) [riscv/vector_unit.cc:97]().
- **LMUL:** Vector register length multiplier (`vflmul`) [riscv/vector_unit.cc:98]().
- **VLMAX:** Maximum vector length (`vlmax`) [riscv/vector_unit.cc:99]().
- **Illegal Configuration (`vill`):** Validates constraint bounds, unsupported formats, or invalid `LMUL`/`SEW` combinations [riscv/vector_unit.cc:134-138]().

**Sources:** [riscv/vector_unit.cc:91-166]()

---

## V Extension Macros (`v_ext_macros.h`)

Spike implements vector instructions using a C++ macro DSL defined in `riscv/v_ext_macros.h`. These macros standardize loop iteration, element skipping, masking behavior, and operand constraint checking across vector instruction widths:
- **Loop and Skip Helpers:** `VI_LOOP_ELEMENT_SKIP` and `VI_ELEMENT_SKIP` check `vstart`, `vl`, and mask registers before executing loop bodies [riscv/v_ext_macros.h:13-28]().
- **Constraint Checkers:** Macros like `VI_CHECK_SSS`, `VI_CHECK_DSS`, and `VI_NARROW_CHECK_COMMON` enforce register alignment, non-overlapping constraints, and legal `LMUL`/`SEW` relations [riscv/v_ext_macros.h:81-206]().

**Sources:** [riscv/v_ext_macros.h:13-206]()

---

## Specialized Operations and Dot Products

In addition to standard arithmetic and memory instructions, Spike supports complex vector cryptography extensions and bulk normalization routines:
- **Vector Cryptography:** Instructions utilize element groups (`vectorUnit_t::elt_group<EGU32x4_t>`) to load and process 128-bit/256-bit cryptographic blocks concurrently [riscv/vector_unit.h:145-174]().
- **Bulk Dot Products:** Floating-point and mixed-precision dot products are accelerated and modeled via helper structures in `riscv/bulknormdot.h`, supporting `bf16_t`, `fp16_norm_t`, and OpenCompute `ofp8_e5m2`/`ofp8_e4m3` formats through `bulk_norm_dot_no_mult` [riscv/bulknormdot.h:33-223]().

Title: Bulk Dot Product and Floating-Point Formats
```mermaid
graph TD
    subgraph "bulknormdot.h Classes"
        BF16["bf16_t"]
        FP16["fp16_norm_t"]
        E5M2["ofp8_e5m2"]
        E4M3["ofp8_e4m3"]
        DOTCFG["DotConfig"]
        BULKFN["bulk_norm_dot_no_mult"]
    end
    
    subgraph "Vector Unit Integration"
        VU["vectorUnit_t"]
        REG["vectorUnit_t::reg_file"]
    end

    BF16 --> BULKFN
    FP16 --> BULKFN
    E5M2 --> BULKFN
    E4M3 --> BULKFN
    DOTCFG --> BULKFN
    BULKFN --> VU
    VU --> REG
```

**Sources:** [riscv/vector_unit.h:145-174](), [riscv/bulknormdot.h:33-223]()

---

## Vector Instruction Families

For a comprehensive survey of how individual instruction implementations (`riscv/insns/v*.h`) are organized—including arithmetic, saturating operations, permutations, slides, gathers, mask operations, widenings, conversions, reductions, and Zvk/Zvzip macros—see [Vector Instruction Families](#4.3.1).

**Sources:** [riscv/insns/vmvnfr_v.h:1-27]()

---

# Page: Vector Instruction Families

# Vector Instruction Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/insns/vcompress_vm.h](riscv/insns/vcompress_vm.h)
- [riscv/insns/vcpop_m.h](riscv/insns/vcpop_m.h)
- [riscv/insns/vfirst_m.h](riscv/insns/vfirst_m.h)
- [riscv/insns/vfncvt_f_f_w.h](riscv/insns/vfncvt_f_f_w.h)
- [riscv/insns/vfncvt_f_x_w.h](riscv/insns/vfncvt_f_x_w.h)
- [riscv/insns/vfncvt_f_xu_w.h](riscv/insns/vfncvt_f_xu_w.h)
- [riscv/insns/vfncvt_rod_f_f_w.h](riscv/insns/vfncvt_rod_f_f_w.h)
- [riscv/insns/vfncvt_rtz_x_f_w.h](riscv/insns/vfncvt_rtz_x_f_w.h)
- [riscv/insns/vfncvt_rtz_xu_f_w.h](riscv/insns/vfncvt_rtz_xu_f_w.h)
- [riscv/insns/vfncvt_x_f_w.h](riscv/insns/vfncvt_x_f_w.h)
- [riscv/insns/vfncvt_xu_f_w.h](riscv/insns/vfncvt_xu_f_w.h)
- [riscv/insns/vfredmax_vs.h](riscv/insns/vfredmax_vs.h)
- [riscv/insns/vfredmin_vs.h](riscv/insns/vfredmin_vs.h)
- [riscv/insns/vfredosum_vs.h](riscv/insns/vfredosum_vs.h)
- [riscv/insns/vfwcvt_f_f_v.h](riscv/insns/vfwcvt_f_f_v.h)
- [riscv/insns/vfwcvt_f_x_v.h](riscv/insns/vfwcvt_f_x_v.h)
- [riscv/insns/vfwcvt_f_xu_v.h](riscv/insns/vfwcvt_f_xu_v.h)
- [riscv/insns/vfwcvt_rtz_x_f_v.h](riscv/insns/vfwcvt_rtz_x_f_v.h)
- [riscv/insns/vfwcvt_rtz_xu_f_v.h](riscv/insns/vfwcvt_rtz_xu_f_v.h)
- [riscv/insns/vfwcvt_x_f_v.h](riscv/insns/vfwcvt_x_f_v.h)
- [riscv/insns/vfwcvt_xu_f_v.h](riscv/insns/vfwcvt_xu_f_v.h)
- [riscv/insns/vfwredosum_vs.h](riscv/insns/vfwredosum_vs.h)
- [riscv/insns/vghsh_vv.h](riscv/insns/vghsh_vv.h)
- [riscv/insns/vgmul_vv.h](riscv/insns/vgmul_vv.h)
- [riscv/insns/vid_v.h](riscv/insns/vid_v.h)
- [riscv/insns/viota_m.h](riscv/insns/viota_m.h)
- [riscv/insns/vmandn_mm.h](riscv/insns/vmandn_mm.h)
- [riscv/insns/vmnand_mm.h](riscv/insns/vmnand_mm.h)
- [riscv/insns/vmnor_mm.h](riscv/insns/vmnor_mm.h)
- [riscv/insns/vmorn_mm.h](riscv/insns/vmorn_mm.h)
- [riscv/insns/vmsbf_m.h](riscv/insns/vmsbf_m.h)
- [riscv/insns/vmsif_m.h](riscv/insns/vmsif_m.h)
- [riscv/insns/vmsof_m.h](riscv/insns/vmsof_m.h)
- [riscv/insns/vmv_s_x.h](riscv/insns/vmv_s_x.h)
- [riscv/insns/vmv_x_s.h](riscv/insns/vmv_x_s.h)
- [riscv/insns/vmxnor_mm.h](riscv/insns/vmxnor_mm.h)
- [riscv/insns/vnclip_wi.h](riscv/insns/vnclip_wi.h)
- [riscv/insns/vnclip_wv.h](riscv/insns/vnclip_wv.h)
- [riscv/insns/vnclip_wx.h](riscv/insns/vnclip_wx.h)
- [riscv/insns/vnclipu_wi.h](riscv/insns/vnclipu_wi.h)
- [riscv/insns/vnclipu_wv.h](riscv/insns/vnclipu_wv.h)
- [riscv/insns/vnclipu_wx.h](riscv/insns/vnclipu_wx.h)
- [riscv/insns/vslide1down_vx.h](riscv/insns/vslide1down_vx.h)
- [riscv/insns/vslide1up_vx.h](riscv/insns/vslide1up_vx.h)
- [riscv/insns/vslidedown_vi.h](riscv/insns/vslidedown_vi.h)
- [riscv/insns/vslidedown_vx.h](riscv/insns/vslidedown_vx.h)
- [riscv/insns/vslideup_vi.h](riscv/insns/vslideup_vi.h)
- [riscv/insns/vslideup_vx.h](riscv/insns/vslideup_vx.h)
- [riscv/insns/vsm3c_vi.h](riscv/insns/vsm3c_vi.h)
- [riscv/insns/vsm3me_vv.h](riscv/insns/vsm3me_vv.h)
- [riscv/insns/vsm4k_vi.h](riscv/insns/vsm4k_vi.h)
- [riscv/insns/vsm4r_vs.h](riscv/insns/vsm4r_vs.h)
- [riscv/insns/vsm4r_vv.h](riscv/insns/vsm4r_vv.h)
- [riscv/insns/vsmul_vv.h](riscv/insns/vsmul_vv.h)
- [riscv/insns/vsmul_vx.h](riscv/insns/vsmul_vx.h)
- [riscv/insns/vwsll_vi.h](riscv/insns/vwsll_vi.h)
- [riscv/insns/vwsll_vv.h](riscv/insns/vwsll_vv.h)
- [riscv/insns/vwsll_vx.h](riscv/insns/vwsll_vx.h)
- [riscv/zvk_ext_macros.h](riscv/zvk_ext_macros.h)
- [riscv/zvkned_ext_macros.h](riscv/zvkned_ext_macros.h)
- [riscv/zvksed_ext_macros.h](riscv/zvksed_ext_macros.h)
- [riscv/zvksh_ext_macros.h](riscv/zvksh_ext_macros.h)

</details>



## Purpose and Scope
This page surveys the organizational patterns and implementation strategies used across Spike's individual RISC-V Vector instruction definitions located in `riscv/insns/v*.h`. Spike implements vector instructions by combining pre-check validation macros, vector loop helper macros (such as `VI_GENERAL_LOOP_BASE` and `VI_LOOP_END`), type-dispatch switches over SEW (Selected Element Width), and specialized helper libraries (like SoftFloat and `riscv/zvk_ext_macros.h`).

---

## 1. Arithmetic and Saturating Operations Organization
Arithmetic and saturating instructions leverage standardized loop macros to iterate over active vector elements up to the vector length (`vl`), starting from `vstart`. Saturating operations (e.g., `vsmul`, `vnclip`) incorporate clipping logic handled via inline functions or macro expansions that clamp results to prevent overflow based on signedness and bit-width.

For example, widening and narrowing arithmetic converters rely on specialized macro families like `VI_VFP_NCVT_FP_TO_INT` and `VI_VFP_WCVT_INT_TO_FP` to handle rounding modes and sign conversions across different source and destination element widths [riscv/insns/vfncvt_xu_f_w.h:1-13](), [riscv/insns/vfwcvt_f_x_v.h:1-13]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      A["Vector_Arithmetic_Execution"]
      B["Saturating_Clip_Logic"]
    end
    subgraph "Code_Entity_Space"
      C["VI_GENERAL_LOOP_BASE"]
      D["softfloat_roundingMode"]
      E["P.VU.elt"]
    end
    A --> C
    B --> D
    C --> E
```
**Figure 1**: Mapping vector arithmetic conceptual execution to macro and template entities.

Sources: `riscv/insns/vfncvt_xu_f_w.h`, `riscv/insns/vfwcvt_f_x_v.h`, `riscv/zvk_ext_macros.h`

---

## 2. Permutation, Slide, Gather, and Compress Families
Permutation, slide, gather, and compress operations (`vcompress`, `viota`, `vmv_x_s`) manage complex intra-register and inter-register data movement. 

- **Compress (`vcompress`)**: Iterates through source elements, checking mask status via `P.VU.mask_elt()`, and packs valid elements densely into the destination vector register starting from position zero [riscv/insns/vcompress_vm.h:1-31]().
- **Iota (`viota`)**: Computes prefix sums of mask bits, storing running counts into destination elements according to the current SEW [riscv/insns/viota_m.h:1-48]().
- **Scalar Move (`vmv_x_s`)**: Extracts scalar values from element zero of a vector register group based on SEW and writes a sign-extended result to an integer register [riscv/insns/vmv_x_s.h:1-27]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      F["Masked_Compression"]
      G["Prefix_Sum_Iota"]
      H["Scalar_Extraction"]
    end
    subgraph "Code_Entity_Space"
      I["vcompress_vm.h"]
      J["viota_m.h"]
      K["vmv_x_s.h"]
    end
    F --> I
    G --> J
    H --> K
```
**Figure 2**: Mapping permutation and move abstractions to header file implementations.

Sources: `riscv/insns/vcompress_vm.h`, `riscv/insns/viota_m.h`, `riscv/insns/vmv_x_s.h`

---

## 3. Mask Operations and Boolean/Find Functions
Mask register instructions (`vmsbf.m`, `vmsof.m`, `vmsif.m`, `vcpop.m`, `vfirst.m`) process boolean bit-arrays stored in mask registers. 
- `vcpop` counts active set bits in a mask.
- `vfirst` finds the index of the first active bit.
- `vmsbf` (set-before-first), `vmsof` (set-only-first), and `vmsif` (set-including-first) modify destination mask states based on occurrence tracking.

These routines access underlying element masks through helper routines in the vector unit state (`P.VU`).

Sources: `riscv/insns/viota_m.h`, `riscv/insns/vcompress_vm.h`

---

## 4. Widening and Narrowing Conversions
Conversion instructions handle type promotion and demotion between floating-point and integer representations, including alternative floating-point formats (such as `bf16`). 

- **Narrowing Floating-Point to Integer (`vfncvt_xu_f_w`)**: Dispatches conversion bodies based on `P.VU.altfmt` and SEW, checking support via `require_zvfbfa_or_zvfh` [riscv/insns/vfncvt_xu_f_w.h:1-13]().
- **Widening Integer to Floating-Point (`vfwcvt_f_x_v`)**: Promotes narrow integer elements to wider floating-point formats [riscv/insns/vfwcvt_f_x_v.h:1-13]().

| Instruction Family | Representative File | Key Macro / Check | Target Conversions |
| :--- | :--- | :--- | :--- |
| Narrowing FP-to-Int | `riscv/insns/vfncvt_x_f_w.h` | `VI_VFP_NCVT_FP_TO_INT` | `f16/bf16/f32/f64` to smaller integer types [riscv/insns/vfncvt_x_f_w.h:1-13]() |
| Widening Int-to-FP | `riscv/insns/vfwcvt_f_x_v.h` | `VI_VFP_WCVT_INT_TO_FP` | Integer to wider `f16/bf16/f32/f64` [riscv/insns/vfwcvt_f_x_v.h:1-13]() |
| Narrowing FP-to-FP | `riscv/insns/vfncvt_f_f_w.h` | `VI_VFP_NCVT_FP_TO_FP` | `f32->bf16/f16`, `f64->f32` [riscv/insns/vfncvt_f_f_w.h:1-7]() |

Sources: `riscv/insns/vfncvt_xu_f_w.h`, `riscv/insns/vfncvt_x_f_w.h`, `riscv/insns/vfncvt_f_xu_w.h`, `riscv/insns/vfncvt_f_x_w.h`, `riscv/insns/vfncvt_f_f_w.h`, `riscv/insns/vfncvt_rod_f_f_w.h`, `riscv/insns/vfwcvt_f_x_v.h`, `riscv/insns/vfwcvt_f_xu_v.h`

---

## 5. Zvk Crypto and Specialized Vector Macros
The Vector Cryptography extension (`Zvk*`) defines specialized instruction helpers and predicate macros in `riscv/zvk_ext_macros.h` [riscv/zvk_ext_macros.h:1-186](). Because standard C++ function templates are constrained by the header inclusion model of instruction definitions, `riscv/zvk_ext_macros.h` provides preprocessor macros for validation and data extraction.

### Predicate and Group Validation Macros
- **Extension Checks**: Macros like `require_zvkb`, `require_zvbb`, `require_zvbc`, and `require_zvkg` verify that both the vector unit and the specific cryptographic extension are active [riscv/zvk_ext_macros.h:18-46]().
- **Element Group Alignment**: `require_element_groups_32x4` and related checks validate that `vl` and `vstart` align with effective element group sizes (`EGS`) required by crypto instructions [riscv/zvk_ext_macros.h:130-172]().
- **Parameter Extraction**: Macros such as `VV_VD_VS1_VS2_EGU32x4_PARAMS` fetch structured element group references (`EGU32x4_t`) from vector registers [riscv/zvk_ext_macros.h:181-184]().

Sources: `riscv/zvk_ext_macros.h`

---

# Page: Floating-Point Support

# Floating-Point Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/insns/fadd_d.h](riscv/insns/fadd_d.h)
- [riscv/insns/fadd_s.h](riscv/insns/fadd_s.h)
- [riscv/insns/fclass_d.h](riscv/insns/fclass_d.h)
- [riscv/insns/fclass_s.h](riscv/insns/fclass_s.h)
- [riscv/insns/fcvtmod_w_d.h](riscv/insns/fcvtmod_w_d.h)
- [riscv/insns/fleq_d.h](riscv/insns/fleq_d.h)
- [riscv/insns/fleq_h.h](riscv/insns/fleq_h.h)
- [riscv/insns/fleq_q.h](riscv/insns/fleq_q.h)
- [riscv/insns/fleq_s.h](riscv/insns/fleq_s.h)
- [riscv/insns/fli_d.h](riscv/insns/fli_d.h)
- [riscv/insns/fli_h.h](riscv/insns/fli_h.h)
- [riscv/insns/fli_q.h](riscv/insns/fli_q.h)
- [riscv/insns/fli_s.h](riscv/insns/fli_s.h)
- [riscv/insns/fltq_d.h](riscv/insns/fltq_d.h)
- [riscv/insns/fltq_h.h](riscv/insns/fltq_h.h)
- [riscv/insns/fltq_q.h](riscv/insns/fltq_q.h)
- [riscv/insns/fltq_s.h](riscv/insns/fltq_s.h)
- [riscv/insns/fmul_d.h](riscv/insns/fmul_d.h)
- [riscv/insns/fmul_s.h](riscv/insns/fmul_s.h)
- [riscv/insns/fnmadd_d.h](riscv/insns/fnmadd_d.h)
- [riscv/insns/fnmadd_s.h](riscv/insns/fnmadd_s.h)
- [riscv/insns/fnmsub_d.h](riscv/insns/fnmsub_d.h)
- [riscv/insns/fnmsub_s.h](riscv/insns/fnmsub_s.h)
- [riscv/insns/fsub_d.h](riscv/insns/fsub_d.h)
- [riscv/insns/fsub_s.h](riscv/insns/fsub_s.h)
- [softfloat/f128_classify.c](softfloat/f128_classify.c)
- [softfloat/f16_classify.c](softfloat/f16_classify.c)
- [softfloat/f32_classify.c](softfloat/f32_classify.c)
- [softfloat/f64_classify.c](softfloat/f64_classify.c)
- [softfloat/internals.h](softfloat/internals.h)
- [softfloat/platform.h](softfloat/platform.h)
- [softfloat/primitiveTypes.h](softfloat/primitiveTypes.h)
- [softfloat/softfloat.h](softfloat/softfloat.h)
- [softfloat/softfloat.mk.in](softfloat/softfloat.mk.in)
- [softfloat/softfloat_types.h](softfloat/softfloat_types.h)
- [softfloat/specialize.h](softfloat/specialize.h)

</details>



This document describes Spike's integration of the SoftFloat library for IEEE 754 floating-point arithmetic. SoftFloat provides software-based implementations of all floating-point operations, ensuring bit-accurate, standards-compliant behavior across all RISC-V floating-point extensions (`F`, `D`, `Q`, `Zfh`, `Zfhmin`, `Zvfh`, `Zfbfmin`, `Zvfbfmin`, and FP8 extensions).

For information about how floating-point extensions are enabled via ISA string parsing, see [ISA Parser and Extension Management](#4.1). For vector floating-point operations, see [Vector Extension Implementation](#4.3).

Sources: `[softfloat/softfloat.h:1-60]`, `[softfloat/softfloat.mk.in:1-264]()`

---

## SoftFloat Library Overview

Spike uses the SoftFloat library (Release 3d by John R. Hauser) as a subproject to implement all IEEE 754 floating-point operations in software. This ensures:

- **Bit-exact IEEE 754 compliance** for all operations across different host architectures.
- **Deterministic behavior** regardless of host FPU characteristics.
- **Complete support** for all RISC-V floating-point types, including emerging formats.

The library is compiled as a separate subproject and linked into Spike. The build system compiles source files covering operations for all supported types `[softfloat/softfloat.mk.in:8-252]()`.

**Key characteristics:**
- Pure C implementation with no dependency on host floating-point hardware.
- Thread-local state for rounding mode and exception flags `[softfloat/softfloat.h:10-14]()`.
- Comprehensive operation coverage: arithmetic, conversions, comparisons, classification.

Sources: `[softfloat/softfloat.mk.in:1-264]()`, `[softfloat/softfloat.h:1-60]()`

---

## Supported Floating-Point Types

SoftFloat implements operations for multiple distinct floating-point formats:

| Type | C Type | Bit Width | Exponent | Mantissa | Usage |
|------|--------|-----------|----------|----------|-------|
| **Half-precision (binary16)** | `float16_t` | 16 | 5 bits | 10 bits | `Zfh`/`Zvfh` extensions |
| **BFloat16** | `bfloat16_t` | 16 | 8 bits | 7 bits | `Zfbfmin`/`Zvfbfmin` extensions |
| **Single-precision** | `float32_t` | 32 | 8 bits | 23 bits | `F` extension (base) |
| **Double-precision** | `float64_t` | 64 | 11 bits | 52 bits | `D` extension |
| **Quadruple-precision** | `float128_t` | 128 | 15 bits | 112 bits | `Q` extension |
| **E4M3 (FP8)** | `e4m3_t` | 8 | 4 bits | 3 bits | FP8 extensions |
| **E5M2 (FP8)** | `e5m2_t` | 8 | 5 bits | 2 bits | FP8 extensions |

**Type definitions:**
The types are defined via structures and typedefs in SoftFloat headers `[softfloat/softfloat_types.h:1-15]()`, `[softfloat/internals.h:10-13]()`.

Sources: `[softfloat/softfloat_types.h:1-15]`, `[softfloat/internals.h:10-13]()`

---

## Floating-Point State Management

### Type System and Conversions

Diagram: Type Conversion Code Mapping
```mermaid
graph TB
    subgraph "Integer_Types"
        I32["int32_t_uint32_t"]
        I64["int64_t_uint64_t"]
    end
    
    subgraph "FP_Formats"
        E4M3["e4m3_t"]
        E5M2["e5m2_t"]
        F16["float16_t"]
        BF16["bfloat16_t"]
        F32["float32_t"]
        F64["float64_t"]
    end
    
    I32 -->|"i32_to_f32()"| F32
    I32 -->|"i32_to_bf16()"| BF16
    I64 -->|"i64_to_f64()"| F64
    E4M3 -->|"e4m3_to_f16()"| F16
    E5M2 -->|"e5m2_to_f16()"| F16
    F16 -->|"f16_to_f32()"| F32
    BF16 -->|"bf16_to_f32()"| F32
    F32 -->|"f32_to_bf16()"| BF16
    F64 -->|"f64_to_bf16()"| BF16
```
Sources: `[softfloat/softfloat.h:25-54]`, `[softfloat/softfloat.mk.in:8-142]()`

### Thread-Local State Variables

SoftFloat maintains thread-local state variables defined in `softfloat_state.c` that control rounding modes and exception flags `[softfloat/softfloat.mk.in:202]()`.

Diagram: Thread-Local State Architecture
```mermaid
graph LR
    subgraph "softfloat_state.c"
        ROUNDING["softfloat_roundingMode"]
        FLAGS["softfloat_exceptionFlags"]
    end
    
    subgraph "Rounding_Modes"
        RNE["softfloat_round_near_even"]
        RMINMAG["softfloat_round_minMag"]
        RMIN["softfloat_round_min"]
        RMAX["softfloat_round_max"]
        RODD["softfloat_round_odd"]
    end
    
    subgraph "Exception_Flags"
        INEXACT["softfloat_flag_inexact"]
        UNDERFLOW["softfloat_flag_underflow"]
        OVERFLOW["softfloat_flag_overflow"]
        INVALID["softfloat_flag_invalid"]
    end

    ROUNDING --> RNE
    ROUNDING --> RMINMAG
    ROUNDING --> RMIN
    ROUNDING --> RMAX
    ROUNDING --> RODD
    FLAGS --> INEXACT
    FLAGS --> UNDERFLOW
    FLAGS --> OVERFLOW
    FLAGS --> INVALID
```
Sources: `[softfloat/softfloat.mk.in:202]`, `[softfloat/softfloat.h:10-14]()`

---

## Operation Categories

### Arithmetic Operations

Binary arithmetic operations follow naming conventions provided by SoftFloat:
- **`mulAdd`**: Fused multiply-add with single rounding [softfloat/softfloat.mk.in:16-189]().
- **`max` / `min`**: Maximum and minimum operations implemented across types [softfloat/softfloat.h:22-46]().
- **`rsqrte7` / `recip7`**: Reciprocal and reciprocal square root estimates utilizing lookup tables [softfloat/softfloat.h:20-44]().

Sources: `[softfloat/softfloat.h:20-46]`, `[softfloat/softfloat.mk.in:13-189]()`

### Comparison Operations
SoftFloat provides quiet and signaling comparisons (`eq`, `le`, `lt`), alongside equality checking routines that integrate with RISC-V floating-point instructions [softfloat/softfloat.mk.in:19-21]().

Sources: `[softfloat/softfloat.mk.in:19-21]`, `[softfloat/softfloat.h:1-60]()`

### Classification
The `classify` functions return bitfields mapping directly to the RISC-V `fclass` instruction results for each format [softfloat/softfloat.h:19-48]().

Sources: `[softfloat/softfloat.h:19-48]()`

---

## NaN Handling and Specialization

SoftFloat defines default NaN bit patterns and NaN conversion macros in `specialize.h` [softfloat/specialize.h:1-61]().

Diagram: NaN Propagation Flow
```mermaid
graph TB
    subgraph "specialize.h"
        START["Operation_Input"]
        IS_NAN{"isNaNE4M3UI / isNaNE5M2UI"}
        RAISE["softfloat_raiseFlags"]
        PICK["Select_NaN_Result"]
        FINISH["Return_Result"]
    end
    
    START --> IS_NAN
    IS_NAN -->|Yes| RAISE
    RAISE --> PICK
    IS_NAN -->|No| PICK
    PICK --> FINISH
```
Sources: `[softfloat/specialize.h:1-61]`, `[softfloat/softfloat.h:1-60]()`

---

## Integration with Spike

Spike maps RISC-V Control and Status Registers (`frm`, `fflags`) and instruction handlers directly to SoftFloat states and functions. For example, floating-point immediate instructions (`fli.s`, `fli.d`, `fli.h`, `fli.q`) load predefined constant bit patterns into floating-point registers [riscv/insns/fli_s.h:1-41](), [riscv/insns/fli_d.h:1-41](), [riscv/insns/fli_h.h:1-41](), [riscv/insns/fli_q.h:1-43](). Specialized conversions like `fcvtmod.w.d` handle truncation and exception raising directly [riscv/insns/fcvtmod_w_d.h:1-59]().

Sources: `[riscv/insns/fli_s.h:1-41]`, `[riscv/insns/fli_d.h:1-41]`, `[riscv/insns/fli_h.h:1-41]`, `[riscv/insns/fli_q.h:1-43]`, `[riscv/insns/fcvtmod_w_d.h:1-59]()`

---

## Build System Integration

SoftFloat is built as an MCPPBS subproject via `softfloat.mk.in`, which configures source files and compiler warning flags (`softfloat_CFLAGS`) before linking into `spike` [softfloat/softfloat.mk.in:1-264]().

Diagram: Build Integration Architecture
```mermaid
graph TD
    subgraph "softfloat.mk.in"
        SRCS["softfloat_c_srcs"]
        FLAGS["softfloat_CFLAGS"]
    end
    
    subgraph "spike_build"
        DEPS["softfloat_subproject_deps"]
    end
    
    SRCS --> LIB["libsoftfloat.a"]
    FLAGS --> LIB
    DEPS --> BIN["spike"]
    LIB --> BIN
```
Sources: `[softfloat/softfloat.mk.in:1-264]()`

---

# Page: Scalar and Packed-SIMD Extensions

# Scalar and Packed-SIMD Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/insns/add_uw.h](riscv/insns/add_uw.h)
- [riscv/insns/aes32dsi.h](riscv/insns/aes32dsi.h)
- [riscv/insns/aes32dsmi.h](riscv/insns/aes32dsmi.h)
- [riscv/insns/aes32esi.h](riscv/insns/aes32esi.h)
- [riscv/insns/aes32esmi.h](riscv/insns/aes32esmi.h)
- [riscv/insns/aes64ds.h](riscv/insns/aes64ds.h)
- [riscv/insns/aes64dsm.h](riscv/insns/aes64dsm.h)
- [riscv/insns/aes64es.h](riscv/insns/aes64es.h)
- [riscv/insns/aes64esm.h](riscv/insns/aes64esm.h)
- [riscv/insns/amoadd_d.h](riscv/insns/amoadd_d.h)
- [riscv/insns/amoadd_w.h](riscv/insns/amoadd_w.h)
- [riscv/insns/amoand_d.h](riscv/insns/amoand_d.h)
- [riscv/insns/amoand_w.h](riscv/insns/amoand_w.h)
- [riscv/insns/amomax_d.h](riscv/insns/amomax_d.h)
- [riscv/insns/amomax_w.h](riscv/insns/amomax_w.h)
- [riscv/insns/amomaxu_d.h](riscv/insns/amomaxu_d.h)
- [riscv/insns/amomaxu_w.h](riscv/insns/amomaxu_w.h)
- [riscv/insns/amomin_d.h](riscv/insns/amomin_d.h)
- [riscv/insns/amomin_w.h](riscv/insns/amomin_w.h)
- [riscv/insns/amominu_d.h](riscv/insns/amominu_d.h)
- [riscv/insns/amominu_w.h](riscv/insns/amominu_w.h)
- [riscv/insns/amoor_d.h](riscv/insns/amoor_d.h)
- [riscv/insns/amoswap_d.h](riscv/insns/amoswap_d.h)
- [riscv/insns/amoswap_w.h](riscv/insns/amoswap_w.h)
- [riscv/insns/andi.h](riscv/insns/andi.h)
- [riscv/insns/bclr.h](riscv/insns/bclr.h)
- [riscv/insns/bclri.h](riscv/insns/bclri.h)
- [riscv/insns/bext.h](riscv/insns/bext.h)
- [riscv/insns/bexti.h](riscv/insns/bexti.h)
- [riscv/insns/binv.h](riscv/insns/binv.h)
- [riscv/insns/binvi.h](riscv/insns/binvi.h)
- [riscv/insns/bset.h](riscv/insns/bset.h)
- [riscv/insns/bseti.h](riscv/insns/bseti.h)
- [riscv/insns/cbo_clean.h](riscv/insns/cbo_clean.h)
- [riscv/insns/cbo_flush.h](riscv/insns/cbo_flush.h)
- [riscv/insns/cbo_inval.h](riscv/insns/cbo_inval.h)
- [riscv/insns/cbo_zero.h](riscv/insns/cbo_zero.h)
- [riscv/insns/cm_mva01s.h](riscv/insns/cm_mva01s.h)
- [riscv/insns/cm_mvsa01.h](riscv/insns/cm_mvsa01.h)
- [riscv/insns/cm_pop.h](riscv/insns/cm_pop.h)
- [riscv/insns/cm_popret.h](riscv/insns/cm_popret.h)
- [riscv/insns/cm_popretz.h](riscv/insns/cm_popretz.h)
- [riscv/insns/cm_push.h](riscv/insns/cm_push.h)
- [riscv/insns/cpop.h](riscv/insns/cpop.h)
- [riscv/insns/cpopw.h](riscv/insns/cpopw.h)
- [riscv/insns/div.h](riscv/insns/div.h)
- [riscv/insns/divu.h](riscv/insns/divu.h)
- [riscv/insns/divuw.h](riscv/insns/divuw.h)
- [riscv/insns/divw.h](riscv/insns/divw.h)
- [riscv/insns/lui.h](riscv/insns/lui.h)
- [riscv/insns/mulh.h](riscv/insns/mulh.h)
- [riscv/insns/mulhsu.h](riscv/insns/mulhsu.h)
- [riscv/insns/mulhu.h](riscv/insns/mulhu.h)
- [riscv/insns/ori.h](riscv/insns/ori.h)
- [riscv/insns/pnclipp_b.h](riscv/insns/pnclipp_b.h)
- [riscv/insns/pnclipp_h.h](riscv/insns/pnclipp_h.h)
- [riscv/insns/pnclipp_w.h](riscv/insns/pnclipp_w.h)
- [riscv/insns/pnclipup_b.h](riscv/insns/pnclipup_b.h)
- [riscv/insns/pnclipup_h.h](riscv/insns/pnclipup_h.h)
- [riscv/insns/pnclipup_w.h](riscv/insns/pnclipup_w.h)
- [riscv/insns/rem.h](riscv/insns/rem.h)
- [riscv/insns/remu.h](riscv/insns/remu.h)
- [riscv/insns/remuw.h](riscv/insns/remuw.h)
- [riscv/insns/remw.h](riscv/insns/remw.h)
- [riscv/insns/sm3p0.h](riscv/insns/sm3p0.h)
- [riscv/insns/sm3p1.h](riscv/insns/sm3p1.h)
- [riscv/insns/sm4ed.h](riscv/insns/sm4ed.h)
- [riscv/insns/sm4ks.h](riscv/insns/sm4ks.h)
- [riscv/insns/ssamoswap_d.h](riscv/insns/ssamoswap_d.h)
- [riscv/insns/ssamoswap_w.h](riscv/insns/ssamoswap_w.h)
- [riscv/insns/xori.h](riscv/insns/xori.h)
- [riscv/p_ext_macros.h](riscv/p_ext_macros.h)

</details>



This page documents Spike's implementation of various scalar instruction-set extensions, including base integer, multiplication/division (`M`), atomic/load-reserved/store-conditional (`A`/`Zalrsc`), compressed (`C`), bit manipulation (`B`/`Zb*`), scalar cryptography (`Zk*`), control-flow integrity shadow stacks (`Zicfilp`/`Zicfiss`), code-size reduction (`Zcmp`), cache management (`Zicbom`), and packed-SIMD (`P`) extension support macros. 

---

## 4.5.1 Base Integer, M, A, and C Instruction Implementations

Spike implements individual instructions as standalone C++ header files located under `riscv/insns/`. These headers are included by the generated instruction decoder switch statement. 

- **Base & M-Extension Arithmetic/Division**: Integer division and remainder instructions enforce requirements on extension flags and register widths. For example, `div.h` checks for the `'M'` extension and sign-extends source registers to XLEN before performing division, handling edge cases like division by zero and overflow [riscv/insns/div.h:1-9](). Similarly, `divw.h`, `remw.h`, and `remuw.h` enforce 32-bit signed/unsigned operations on RV64 platforms [riscv/insns/divw.h:1-8](), [riscv/insns/remw.h:1-8](), [riscv/insns/remuw.h:1-8](). Widening multiplication instructions like `mulhsu.h` check for either `'M'` or `EXT_ZMMUL` [riscv/insns/mulhsu.h:1-5]().
- **Atomic & Zalrsc Extensions**: Load-reserved and store-conditional instructions rely on the `MMU` object to establish and check reservation granules.
- **Cache Management (`Zicbom`)**: Instructions such as `cbo_inval.h` enforce extension and environment configuration requirements (`EXT_ZICBOM`, `CBIE`) before calling MMU cache maintenance methods like `MMU.clean_inval` [riscv/insns/cbo_inval.h:1-11]().
- **Compressed Instructions & Zcmp**: Code-size reduction instructions such as `cm_mvsa01.h` and `cm_popret.h` implement stack pop operations and register moves for compressed code blocks. `cm_popret.h` includes `cm_pop.h` and updates the program counter via `set_pc(RA & ~reg_t(1))` [riscv/insns/cm_popret.h:1-2](), whereas `cm_mvsa01.h` moves argument registers under the `EXT_ZCMP` requirement [riscv/insns/cm_mvsa01.h:1-4]().

```mermaid
graph TD
    instruction_decoder["instruction_decoder"] --> |"Dispatches Opcode"| DivHeader["riscv/insns/div.h"]
    instruction_decoder --> |"Dispatches Cache Op"| CboHeader["riscv/insns/cbo_inval.h"]
    instruction_decoder --> |"Dispatches Zcmp Op"| PopRetHeader["riscv/insns/cm_popret.h"]
    
    DivHeader --> |"Executes Division"| ExecDiv["sreg_t lhs = sext_xlen(RS1); WRITE_RD(...)"]
    CboHeader --> |"Checks CBIE Config"| MmuClean["mmu_t::clean_inval"]
    PopRetHeader --> |"Restores Stack"| ExecPop["#include cm_pop.h \n set_pc(RA & ~reg_t(1))"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.5.1: Code-entity space mapping of instruction headers to processor and MMU routines.*

Sources: [riscv/insns/div.h:1-9](), [riscv/insns/divw.h:1-8](), [riscv/insns/remw.h:1-8](), [riscv/insns/remuw.h:1-8](), [riscv/insns/mulhsu.h:1-5](), [riscv/insns/cbo_inval.h:1-11](), [riscv/insns/cm_popret.h:1-2](), [riscv/insns/cm_mvsa01.h:1-4]()

---

## 4.5.2 Bit Manipulation (B / Zb*) Extensions

The bit manipulation extensions (`Zba`, `Zbb`, `Zbc`, `Zbs`) add instructions for bit-field extraction, insertion, rotation, and single-bit operations. 
- Implementations reside as individual instruction headers (e.g., `bext.h`, `bseti.h`, `bclri.h`, `binvi.h`, `bexti.h`).
- These headers operate directly on raw source register values using standard C++ bitwise operators, verifying the presence of the appropriate extension subset via `require_extension()`.

Sources: [riscv/insns/bext.h](), [riscv/insns/bseti.h](), [riscv/insns/bclri.h](), [riscv/insns/binvi.h](), [riscv/insns/bexti.h]()

---

## 4.5.3 Scalar Cryptography (Zk*) Extensions and Entropy Source

Spike models scalar cryptography primitives (`Zkn`, `Zks`, `Zknd`, `Zkne`, `Zknh`, `Zksed`, `Zksh`, `Zkr`) using dedicated instruction implementations (e.g., `aes32esmi.h`, `sm4ed.h`, `sm3p1.h`).
- **Entropy Source (`entropy_source.h`)**: The `entropy_source` class models the cryptographic entropy source required by the `Zkr` extension [riscv/entropy_source.h:14-121](). It provides methods like `get_seed()` which returns operational status bits alongside true random bytes read from host files such as `/dev/urandom` [riscv/entropy_source.h:46-87](), [riscv/entropy_source.h:93-119]().

```mermaid
graph TD
    entropy_source["entropy_source"] --> |"Calls get_seed()"| SeedGen["Generate OPST_ES16 Status"]
    SeedGen --> |"Reads Host Entropy"| FileRead["std::ifstream fh(/dev/urandom)"]
    FileRead --> |"Returns 16-bit entropy"| ResultReg["reg_t result with entropy & OPST"]

    CryptoInsns["Scalar Crypto Instructions \n riscv/insns/sm4ed.h \n riscv/insns/aes32esmi.h"] --> |"Execute Primitive"| HartState["Processor State Update"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.5.2: Interaction between `entropy_source` and scalar cryptographic instructions.*

Sources: [riscv/entropy_source.h:14-121](), [riscv/insns/sm4ed.h](), [riscv/insns/aes32esmi.h]()

---

## 4.5.4 Control-Flow Integrity (Zicfilp / Zicfiss) Shadow Stacks

Spike models control-flow integrity extensions for landing pads (`Zicfilp`) and shadow stacks (`Zicfiss`).
- Instructions such as `ssamoswap_w.h` and `ssamoswap_d.h` implement shadow stack atomic swap operations under `EXT_ZICFISS` and `SSE` environment configurations [riscv/insns/ssamoswap_w.h:1-3](), [riscv/insns/ssamoswap_d.h:1-4](). They invoke `MMU.ssamoswap` to safely update shadow stack memory locations.

Sources: [riscv/processor.h](), [riscv/sim.h](), [riscv/insns/ssamoswap_w.h:1-3](), [riscv/insns/ssamoswap_d.h:1-4]()

---

## 4.5.5 Code-Size Reduction (Zcmp) Extensions

The `Zcmp` extension introduces block push/pop stack operations and multi-register moves. 
- Implementations like `cm_popret.h` and `cm_mvsa01.h` handle register restoration and function return sequences in a single compressed instruction.
- `cm_popret.h` chains into `cm_pop.h` to restore saved registers from the stack before jumping to the link register `RA` [riscv/insns/cm_popret.h:1-2]().

Sources: [riscv/insns/cm_popret.h:1-2](), [riscv/insns/cm_mvsa01.h:1-4]()

---

## 4.5.6 Packed-SIMD (P) Extension Macros

The packed-SIMD `P` extension provides sub-word vector arithmetic packed into standard integer registers. Spike abstracts these operations using helper macros defined in `riscv/p_ext_macros.h` [riscv/p_ext_macros.h:1-210]().

- **Field Extraction**: Macros like `P_FIELD()` and `P_UFIELD()` extract signed and unsigned sub-fields of specified bit widths (`e8`, `e16`, `e32`) from register operands [riscv/p_ext_macros.h:9-13]().
- **Loop Base Helpers**: Macros such as `P_RD_RS1_RS2_LOOP_BASE()` set up iteration bounds over XLEN/bit-width chunks, extracting `p_rd`, `p_rs1`, and `p_rs2` parameters per lane [riscv/p_ext_macros.h:101-109]().

```mermaid
graph TD
    p_ext_macros["riscv/p_ext_macros.h"] --> |"Defines extractors"| Extractors["P_FIELD / P_UFIELD"]
    p_ext_macros --> |"Defines loop construct"| LoopBase["P_RD_RS1_RS2_LOOP_BASE"]
    
    Extractors --> |"Bit-slice operands"| SIMDInsns["Packed-SIMD Instruction Implementation \n riscv/insns/pnclipup_b.h"]
    LoopBase --> |"Iterate lanes i"| SIMDInsns

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.5.3: Structure of packed-SIMD macro expansions in `riscv/p_ext_macros.h`.*

Sources: [riscv/p_ext_macros.h:1-210]()

---

# Page: Custom Extensions and RoCC

# Custom Extensions and RoCC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/custom-csr.cc](ci-tests/custom-csr.cc)
- [ci-tests/test-customext.cc](ci-tests/test-customext.cc)
- [ci-tests/testlib.cc](ci-tests/testlib.cc)
- [customext/cflush.cc](customext/cflush.cc)
- [customext/dummy_rocc.cc](customext/dummy_rocc.cc)
- [riscv/extension.cc](riscv/extension.cc)
- [riscv/extension.h](riscv/extension.h)
- [riscv/rocc.cc](riscv/rocc.cc)
- [riscv/rocc.h](riscv/rocc.h)

</details>



This page covers Spike's custom extension and coprocessor architecture. The purpose and scope of this subsystem are to allow developers to integrate custom instructions, specialized coprocessors (such as the Rocket Custom Coprocessor - RoCC interface), and custom Control and Status Registers (CSRs) into the simulator at runtime or compile-time without modifying the core processor codebase.

---

## 4.6.1 The `extension_t` Plugin Mechanism

The foundation for all custom extensions in Spike is the `extension_t` abstract base class defined in `riscv/extension.h:11-26` [riscv/extension.h:11-26](). Any custom extension or coprocessor must inherit from `extension_t` and implement its pure virtual methods to supply custom instruction decodings, disassemblers, and metadata.

### Core Interface and Virtual Methods

The `extension_t` class defines the following primary methods:
- `get_instructions(const processor_t &proc)`: Returns a vector of `insn_desc_t` descriptors that map custom opcodes to execution functions (`riscv/extension.h:14` [riscv/extension.h:14]()).
- `get_disasms(const processor_t *proc)`: Returns a vector of `disasm_insn_t*` objects used by Spike's disassembler (`riscv/extension.h:15` [riscv/extension.h:15]()).
- `get_csrs(processor_t &)`: Returns a vector of custom CSR pointers (`csr_t_p`) to extend the processor's register file (`riscv/extension.h:16` [riscv/extension.h:16]()).
- `name()`: Returns a string identifier for the extension (`riscv/extension.h:17` [riscv/extension.h:17]()).
- `reset(processor_t &)`: Called when the hart resets (`riscv/extension.h:18` [riscv/extension.h:18]()).

Helper functions provided for exception and interrupt management inside `extension_t` include `illegal_instruction`, `raise_interrupt`, and `clear_interrupt` (`riscv/extension.cc:6-17` [riscv/extension.cc:6-17]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Extension Plugin Base"] --> B["Instruction Matcher"]
      A --> C["Disassembler Registry"]
      A --> D["Custom CSR Provider"]
    end
    subgraph "Code Entity Space"
      E["extension_t"] --> F["get_instructions"]
      E --> G["get_disasms"]
      E --> H["get_csrs"]
      I["REGISTER_EXTENSION"] --> E
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
    
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 4.6.1: Mapping of architectural extension concepts to `extension_t` code entities.*

Sources: `riscv/extension.h:11-26` [riscv/extension.h:11-26](), `riscv/extension.cc:6-17` [riscv/extension.cc:6-17]()

---

## 4.6.2 The `rocc_t` Coprocessor Interface

Spike implements the Rocket Custom Coprocessor (RoCC) interface via the `rocc_t` class, which extends `extension_t` (`riscv/rocc.h:24-33` [riscv/rocc.h:24-33]()). RoCC provides a standardized protocol for attaching loosely-coupled or tightly-coupled coprocessors that execute custom accelerator instructions (`CUSTOM-0` through `CUSTOM-3`).

### Instruction Layout and Decoding

RoCC instructions share a standardized encoding format represented by the `rocc_insn_t` structure and unionized with standard instructions via `rocc_insn_union_t` (`riscv/rocc.h:6-22` [riscv/rocc.h:6-22]()):

```cpp
struct rocc_insn_t
{
  unsigned opcode : 7;
  unsigned rd : 5;
  unsigned xs2 : 1;
  unsigned xs1 : 1;
  unsigned xd : 1;
  unsigned rs1 : 5;
  unsigned rs2 : 5;
  unsigned funct : 7;
};
```

The `rocc_t` class provides virtual handler functions for the four standard RoCC opcodes (`custom0` to `custom3`) (`riscv/rocc.h:27-30` [riscv/rocc.h:27-30]()):
- `rocc_t::custom0` through `rocc_t::custom3` default to raising an illegal instruction trap if unimplemented (`riscv/rocc.cc:23-27` [riscv/rocc.cc:23-27]()).
- Macro helpers like `define_custom_func` and `push_custom_insn` simplify binding instruction bit patterns to coprocessor member methods (`riscv/rocc.h:35-58` [riscv/rocc.h:35-58]()).

```mermaid
graph TD
    subgraph "Instruction Execution"
      P[processor_t] -->|Decodes Opcode| R[rocc_t]
      R -->|Extracts Fields| U[rocc_insn_union_t]
      U -->|Dispatches| C0[rocc_t::custom0]
      U -->|Dispatches| C1[rocc_t::custom1]
      U -->|Dispatches| C2[rocc_t::custom2]
      U -->|Dispatches| C3[rocc_t::custom3]
    end
    
    style P fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
    style C0 fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 4.6.2: RoCC Instruction Dispatch Flow.*

Sources: `riscv/rocc.h:6-33` [riscv/rocc.h:6-33](), `riscv/rocc.cc:23-48` [riscv/rocc.cc:23-48]()

---

## 4.6.3 Custom Extension Examples: `cflush` and `dummy_rocc`

The repository provides working examples of custom extensions, such as `cflush` (`customext/cflush.cc:1-44` [customext/cflush.cc:1-43]()) and `dummy_rocc` (`customext/dummy_rocc.cc:1-48` [customext/dummy_rocc.cc:1-47]()).

### The `cflush` Extension

The `cflush` extension implements custom cache maintenance instructions (`cflush.d.l1`, `cdiscard.d.l1`, and `cflush.i.l1`) using the `REGISTER_EXTENSION` mechanism (`customext/cflush.cc:19-43` [customext/cflush.cc:19-43]()).

Key components of `cflush_t`:
1. **Instruction Descriptors**: Defined in `cflush_t::get_instructions` mapping bitmasks to `custom_cflush` execution logic (`customext/cflush.cc:26-32` [customext/cflush.cc:26-32]()).
2. **Disassembly Rules**: Provides custom argument formatting via `arg_t` and `disasm_insn_t` (`customext/cflush.cc:6-10` [customext/cflush.cc:6-10](), `34-40` [customext/cflush.cc:34-40]()).
3. **Registration**: Registers the extension class instance globally via `REGISTER_EXTENSION(cflush, ...)` (`customext/cflush.cc:43` [customext/cflush.cc:43]()).

### The `dummy_rocc` Extension

The `dummy_rocc` extension inherits from `rocc_t` and provides a simple accumulator-based coprocessor implementation (`customext/dummy_rocc.cc:5-45` [customext/dummy_rocc.cc:5-45]()):
- Implements `custom0` to execute four different functions depending on `insn.funct` (loading an accumulator from an immediate/register, fetching from memory via `p->get_mmu()->load<uint64_t>(xs1)`, or performing arithmetic additions) (`customext/dummy_rocc.cc:10-35` [customext/dummy_rocc.cc:10-35]()).
- Uses `REGISTER_EXTENSION(dummy_rocc, ...)` for runtime discovery and loading (`customext/dummy_rocc.cc:47` [customext/dummy_rocc.cc:47]()).

Sources: `customext/cflush.cc:1-44` [customext/cflush.cc:1-43](), `customext/dummy_rocc.cc:1-48` [customext/dummy_rocc.cc:1-47]()

---

## 4.6.4 Custom CSRs and Runtime Loading

Extensions can define and manage custom Control and Status Registers (CSRs) and be loaded dynamically at runtime.

### Adding Custom CSRs

Extensions override `get_csrs(processor_t &)` to return a vector of smart pointers to `csr_t` objects (`riscv/extension.h:16` [riscv/extension.h:16]()). For example, the `dummycsr` test extension implements a custom `dummycsr_t` class inheriting from `csr_t` that returns fixed or state-managed values when read or written via `csrr`/`csrw` instructions (`ci-tests/custom-csr.cc:5-38` [ci-tests/custom-csr.cc:5-38]()). When the processor initializes or parses the extension string (e.g., including `xdummycsr`), these CSRs are bound to the hart's CSR address space.

Sources: `riscv/extension.h:16` [riscv/extension.h:16](), `ci-tests/custom-csr.cc:5-38` [ci-tests/custom-csr.cc:5-38]()

---

# Page: Debug Infrastructure

# Debug Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)

</details>



## Purpose and Scope

This document describes Spike's implementation of the RISC-V Debug Specification, enabling external debuggers (such as GDB and OpenOCD) to control hart execution, inspect or modify architectural state, and access system memory. The infrastructure is organized into three primary layers:
1. **Debug Module (`debug_module_t`)**: Implements memory-mapped DMI registers, debug ROM execution, hart state tracking, and abstract commands [riscv/debug_module.h:111-135]().
2. **JTAG Transport (`jtag_dtm_t`)**: Implements the JTAG TAP controller state machine and DMI communication protocol [riscv/jtag_dtm.h:27-39]().
3. **Network Server (`remote_bitbang_t`)**: Exposes the JTAG interface over a TCP socket using the remote bitbang protocol [riscv/remote_bitbang.h:8-16]().

For hardware-assisted breakpoints and watchpoints that operate without entering debug mode, see the Debug Trigger System ([Debug Trigger System](#2.6)). For interactive debugging commands within the Spike CLI, see Interactive Debugging ([Interactive Debugging](#3.4)).

Sources: [riscv/debug_module.h:111-135](), [riscv/jtag_dtm.h:27-39](), [riscv/remote_bitbang.h:8-16]()

## Architecture Overview

The debug infrastructure relies on a three-tier communication stack where commands flow from an external debugger through network sockets, down to the JTAG TAP state machine, and finally into the debug module and simulated harts.

Title: "Debug Infrastructure Architecture"
```mermaid
graph TB
    subgraph "External Tool"
        GDB["GDB / OpenOCD"]
    end
    
    subgraph "Network Transport Layer"
        RBB["remote_bitbang_t<br/>riscv/remote_bitbang.cc"]
    end
    
    subgraph "JTAG DTM Layer"
        JTAG["jtag_dtm_t<br/>riscv/jtag_dtm.cc"]
        TAP["JTAG TAP State Machine<br/>jtag_state_t"]
    end
    
    subgraph "Debug Module Layer"
        DM["debug_module_t<br/>riscv/debug_module.cc"]
        DMI["DMI Registers<br/>dmcontrol, dmstatus, abstractcs"]
        SBA["System Bus Access<br/>sbcs, sbaddress, sbdata"]
    end
    
    subgraph "Processor / Hart Layer"
        PROC["processor_t<br/>riscv/processor.h"]
        ROM["Debug ROM<br/>debug_rom/debug_rom.S"]
    end
    
    GDB -->|"TCP Socket bytes"| RBB
    RBB -->|"set_pins() / tdo()"| JTAG
    JTAG -->|"State transitions"| TAP
    JTAG -->|"dmi_read() / dmi_write()"| DM
    DM -->|"Manages"| DMI
    DM -->|"Executes via SBA"| SBA
    DM -->|"halt_request"| PROC
    PROC -->|"Enters debug mode"| ROM
```

Sources: [riscv/remote_bitbang.cc:29-186](), [riscv/jtag_dtm.cc:42-204](), [riscv/debug_module.cc:58-135]()

---

## 5.1 Debug Module and Registers

The `debug_module_t` class models the RISC-V Debug Module (DM). It exposes memory-mapped DMI registers (`dmcontrol`, `dmstatus`, `abstractcs`, `sbcs`) and maintains per-hart debug state tracking (`hart_debug_state_t`) [riscv/debug_module.h:97-102,188-196](). Harts that enter debug mode jump to a static Debug ROM (`debug_rom_raw`) which polls control flags and executes instructions from abstract command buffers or program buffers [riscv/debug_module.cc:58-126]().

For complete details on DMI registers, hart state tracking, and Debug ROM assembly execution, see [Debug Module and Registers](#5.1).

Sources: [riscv/debug_module.cc:58-126](), [riscv/debug_module.h:97-102,188-196]()

---

## 5.2 JTAG Debug Transport

The `jtag_dtm_t` class implements the JTAG Debug Transport Module (DTM) with a complete 16-state JTAG TAP controller state machine [riscv/jtag_dtm.cc:42-77](). It translates JTAG instruction register (`IR_DBUS`, `IR_DTMCONTROL`) and data register scans into DMI read and write requests [riscv/jtag_dtm.cc:133-204](). The `remote_bitbang_t` class acts as a TCP server listening for client connections, translating incoming ASCII bitbang commands (`0`-`7`, `R`, `r`) into pin updates on `jtag_dtm_t` [riscv/remote_bitbang.cc:29-186]().

Title: "DMI Transaction Dispatch Flow"
```mermaid
graph LR
    subgraph "riscv/jtag_dtm.cc"
        UD["jtag_dtm_t::update_dr"]
    end
    subgraph "riscv/debug_module.cc"
        DR["debug_module_t::dmi_read"]
        DW["debug_module_t::dmi_write"]
    end
    UD -->|"DMI_OP_READ"| DR
    UD -->|"DMI_OP_WRITE"| DW
```

Sources: [riscv/jtag_dtm.cc:42-204](), [riscv/remote_bitbang.cc:29-186]()

---

## 5.3 Abstract Commands and System Bus Access

To facilitate debugger inspection without manually assembling custom instruction streams, `debug_module_t` implements abstract command execution (`perform_abstract_command()`) for register and memory access [riscv/debug_module.cc:206-208](). Additionally, System Bus Access (SBA) allows the debugger to perform direct memory read and write operations across the system address space using `sbcs`, `sbaddress`, and `sbdata` registers [riscv/debug_module.h:81-95,196-198]().

For complete details on abstract command types, program buffer execution, and SBA mechanics, see [Abstract Commands and System Bus Access](#5.3).

Sources: [riscv/debug_module.cc:206-208](), [riscv/debug_module.h:81-95,196-198]()

---

# Page: Debug Module and Registers

# Debug Module and Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug_rom/.gitignore](debug_rom/.gitignore)
- [debug_rom/Makefile](debug_rom/Makefile)
- [debug_rom/debug_rom.S](debug_rom/debug_rom.S)
- [debug_rom/debug_rom.h](debug_rom/debug_rom.h)
- [debug_rom/link.ld](debug_rom/link.ld)
- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/debug_rom_defines.h](riscv/debug_rom_defines.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)

</details>



## Purpose and Scope

The Debug Module (`debug_module_t`) implements the RISC-V Debug Specification's Debug Module (DM), providing the core functionality for controlling and inspecting hart state during debugging. It exposes a Debug Module Interface (DMI) register set that debuggers access to halt/resume harts, read/write registers and memory, and execute custom instruction sequences.

This page covers the Debug Module's internal architecture, DMI register implementation, abstract command execution, system bus access functionality, and the debug ROM assembly build and execution flow. For information about the JTAG transport layer that accesses the DMI, see [JTAG Debug Transport](#5.2). For hardware-assisted breakpoints and watchpoints, see [Debug Trigger System](#2.6).

Sources: [riscv/debug_module.h:111-235](), [riscv/debug_module.cc:37-126]()

## Debug Module Architecture

The `debug_module_t` class serves as the central controller for debug operations, mediating between external debuggers (via `jtag_dtm_t`) and one or more RISC-V harts (`processor_t`). It maintains per-hart state (`hart_state`), manages debug memory regions (`debug_memory_regions`), and executes abstract commands by generating RISC-V instruction sequences into `debug_abstract` or `program_buffer`.

```mermaid
graph TB
    subgraph External["External Debugger"]
        JTAG["jtag_dtm_t"]
    end
    
    subgraph DebugModule["debug_module_t"]
        DMI["dmi_read() / dmi_write()"]
        DMCONTROL["dmcontrol_t dmcontrol"]
        DMSTATUS["dmstatus_t dmstatus"]
        ABSTRACTCS["abstractcs_t abstractcs"]
        SBCS["sbcs_t sbcs"]
        PERFORM["perform_abstract_command()"]
        PERFORM_REG["perform_abstract_register_access()"]
        PERFORM_MEM["perform_abstract_memory_access()"]
        SB_READ["sb_read()"]
        SB_WRITE["sb_write()"]
        HARTSTATE["hart_state vector<hart_debug_state_t>"]
    end
    
    subgraph DebugMemory["Debug Memory at DEBUG_START"]
        DMDATA["dmdata vector<uint8_t>"]
        PROGBUF["program_buffer uint8_t*"]
        DEBUG_ABSTRACT["debug_abstract uint8_t[128]"]
        DEBUG_ROM_WHERETO["debug_rom_whereto uint8_t[4]"]
        DEBUG_ROM_FLAGS["debug_rom_flags uint8_t[1024]"]
    end
    
    subgraph Simulation["simif_t"]
        PROCS["processor_t"]
        DEBUGMMU["debug_mmu mmu_t*"]
    end
    
    JTAG -->|"calls"| DMI
    DMI -->|"reads/writes"| DMCONTROL
    DMI -->|"reads"| DMSTATUS
    DMI -->|"reads"| ABSTRACTCS
    DMI -->|"reads/writes"| SBCS
    DMI -->|"triggers"| PERFORM
    
    PERFORM -->|"cmdtype=0"| PERFORM_REG
    PERFORM -->|"cmdtype=2"| PERFORM_MEM
    PERFORM_REG -->|"write32"| DEBUG_ABSTRACT
    PERFORM_MEM -->|"write32"| DEBUG_ABSTRACT
    
    PERFORM -->|"sets bit"| DEBUG_ROM_FLAGS
    PERFORM -->|"exchanges via"| DMDATA
    PERFORM -->|"may execute"| PROGBUF
    
    DMI -->|"reads sbaddress/sbdata"| SB_READ
    DMI -->|"writes sbaddress/sbdata"| SB_WRITE
    SB_READ -->|"load"| DEBUGMMU
    SB_WRITE -->|"store"| DEBUGMMU
    
    DMCONTROL -->|"sets halt_request"| PROCS
    DMCONTROL -->|"updates"| HARTSTATE
    HARTSTATE -->|"tracks halted/resumeack"| DMSTATUS
    
    PROCS -->|"load/store"| DEBUG_ABSTRACT
    PROCS -->|"store DEBUG_ROM_HALTED"| DEBUG_ROM_FLAGS
    PROCS -->|"load/store"| DMDATA
```

**debug_module_t Class Structure and Method Interactions**

Sources: [riscv/debug_module.h:111-235](), [riscv/debug_module.cc:58-126](), [riscv/debug_module.cc:436-651]()

### Key Classes and Structures

| Type | Purpose | Key Fields | Location |
|------|---------|------------|----------|
| `debug_module_t` | Main debug module class | `dmcontrol`, `dmstatus`, `abstractcs`, `sbcs`, `hart_state`, `dmdata`, `program_buffer` | [riscv/debug_module.h:111-235]() |
| `debug_module_config_t` | Configuration parameters | `progbufsize`, `datacount`, `max_sba_data_width`, `abstract_rti`, `support_impebreak` | [riscv/debug_module.h:14-28]() |
| `dmcontrol_t` | DM_DMCONTROL register | `haltreq`, `resumereq`, `hartsel`, `hasel`, `hartreset`, `dmactive` | [riscv/debug_module.h:30-38]() |
| `dmstatus_t` | DM_DMSTATUS register | `allhalted`, `anyhalted`, `allrunning`, `authenticated`, `version` | [riscv/debug_module.h:40-58]() |
| `abstractcs_t` | DM_ABSTRACTCS register | `busy`, `cmderr`, `datacount`, `progbufsize` | [riscv/debug_module.h:69-74]() |
| `sbcs_t` | DM_SBCS register | `sbaccess`, `sbbusyerror`, `error`, `autoincrement`, `readonaddr` | [riscv/debug_module.h:81-95]() |
| `hart_debug_state_t` | Per-hart debug state | `halted`, `resumeack`, `havereset`, `haltgroup` | [riscv/debug_module.h:97-102]() |
| `cmderr_t` | Abstract command errors | `CMDERR_NONE=0`, `CMDERR_BUSY=1`, `CMDERR_NOTSUP=2`, `CMDERR_EXCEPTION=3` | [riscv/debug_module.h:60-67]() |

Sources: [riscv/debug_module.h:14-102]()

## Debug Module Configuration

The Debug Module is initialized with a `debug_module_config_t` structure that determines its capabilities and behavior. These configuration options control which features are available to debuggers.

```mermaid
graph LR
    CONFIG["debug_module_config_t"]
    
    CONFIG -->|"progbufsize=2"| PROGBUF["Program Buffer Size<br/>2-16 words"]
    CONFIG -->|"datacount=2"| DATA["Data Register Count<br/>1-12 registers"]
    CONFIG -->|"max_sba_data_width=0"| SBA["System Bus Access Width<br/>0,8,16,32,64 bits"]
    CONFIG -->|"abstract_rti=0"| RTI["Abstract Command RTI Cycles<br/>artificial delay"]
    CONFIG -->|"support_impebreak=true"| IMPEBREAK["Implicit ebreak<br/>at progbuf end"]
    CONFIG -->|"support_abstract_csr_access=true"| CSR["CSR Access<br/>via abstract commands"]
    CONFIG -->|"support_abstract_fpr_access=true"| FPR["FPR Access<br/>via abstract commands"]
    CONFIG -->|"support_hasel=true"| HASEL["Hart Array Selection<br/>multi-hart operations"]
    CONFIG -->|"support_haltgroups=true"| HALTGRP["Halt Groups<br/>synchronized halting"]
```

**Debug Module Configuration Options**

Key configuration fields:
- `progbufsize`: Number of 32-bit words in the program buffer (default: 2). Allows debuggers to execute custom instruction sequences [riscv/debug_module.h:17]().
- `datacount`: Number of data registers (1-12, default: 2). Used for data exchange between debugger and hart [riscv/debug_module.h:18]().
- `max_sba_data_width`: Maximum system bus access width in bits (0=disabled, 8/16/32/64). Enables direct memory access without halting [riscv/debug_module.h:19]().
- `abstract_rti`: Extra Run-Test/Idle cycles for abstract command execution. Useful for testing OpenOCD timing handling [riscv/debug_module.h:21]().
- `require_authentication`: Whether debugger must authenticate before access (default: false) [riscv/debug_module.h:20]().

Sources: [riscv/debug_module.h:14-28](), [riscv/debug_module.cc:58-126]()

## DMI Register Interface

The Debug Module Interface (DMI) provides a 32-bit register space accessed via JTAG. The `dmi_read()` and `dmi_write()` methods implement the register protocol, with addresses defined in `debug_defines.h`.

### DMI Register Address Map

| Register | Address | R/W | Implementation |
|----------|---------|-----|----------------|
| DM_DATA0-11 | 0x04-0x0f | R/W | [riscv/debug_module.cc:440-455](), [riscv/debug_module.cc:1002-1014]() |
| DM_DMCONTROL | 0x10 | R/W | [riscv/debug_module.cc:469-481](), [riscv/debug_module.cc:1029-1075]() |
| DM_DMSTATUS | 0x11 | R | [riscv/debug_module.cc:482-540]() |
| DM_HARTINFO | 0x12 | R | [riscv/debug_module.cc:555-560]() |
| DM_HAWINDOWSEL | 0x14 | R/W | [riscv/debug_module.cc:561-563](), [riscv/debug_module.cc:1081-1083]() |
| DM_HAWINDOW | 0x15 | R/W | [riscv/debug_module.cc:564-574](), [riscv/debug_module.cc:1085-1095]() |
| DM_ABSTRACTCS | 0x16 | R | [riscv/debug_module.cc:541-547]() |
| DM_COMMAND | 0x17 | W | [riscv/debug_module.cc:1077-1079]() |
| DM_ABSTRACTAUTO | 0x18 | R/W | [riscv/debug_module.cc:548-551](), [riscv/debug_module.cc:1097-1112]() |
| DM_PROGBUF0-15 | 0x20-0x2f | R/W | [riscv/debug_module.cc:456-465](), [riscv/debug_module.cc:1016-1025]() |
| DM_DMCS2 | 0x32 | R/W | [riscv/debug_module.cc:634-636](), [riscv/debug_module.cc:1114-1133]() |
| DM_SBCS | 0x38 | R/W | [riscv/debug_module.cc:575-590](), [riscv/debug_module.cc:1135-1150]() |
| DM_SBADDRESS0-3 | 0x39-0x3c | R/W | [riscv/debug_module.cc:591-602](), [riscv/debug_module.cc:1152-1167]() |
| DM_SBDATA0-3 | 0x3d-0x40 | R/W | [riscv/debug_module.cc:603-630](), [riscv/debug_module.cc:1169-1195]() |
| DM_AUTHDATA | 0x30 | R/W | [riscv/debug_module.cc:631-633](), [riscv/debug_module.cc:1197-1200]() |
| DM_CUSTOM | 0x1f | R/W | [riscv/debug_module.cc:637-641]() |

```mermaid
graph LR
    subgraph JTAG_Layer["JTAG Layer"]
        JTAG_DTM["jtag_dtm_t"]
    end
    
    subgraph DMI_Methods["DMI Access Methods"]
        DMI_READ["dmi_read()"]
        DMI_WRITE["dmi_write()"]
    end
    
    subgraph Register_Handlers["Register Handlers"]
        HANDLE_DMCONTROL["DM_DMCONTROL<br/>0x10"]
        HANDLE_DMSTATUS["DM_DMSTATUS<br/>0x11"]
        HANDLE_ABSTRACTCS["DM_ABSTRACTCS<br/>0x16"]
        HANDLE_COMMAND["DM_COMMAND<br/>0x17"]
        HANDLE_DATA["DM_DATA0-11<br/>0x04-0x0f"]
        HANDLE_PROGBUF["DM_PROGBUF0-15<br/>0x20-0x2f"]
        HANDLE_SBCS["DM_SBCS<br/>0x38"]
        HANDLE_SBADDR["DM_SBADDRESS0-3<br/>0x39-0x3c"]
        HANDLE_SBDATA["DM_SBDATA0-3<br/>0x3d-0x40"]
    end
    
    JTAG_DTM -->|"calls"| DMI_READ
    JTAG_DTM -->|"calls"| DMI_WRITE
    
    DMI_READ -->|"address 0x10"| HANDLE_DMCONTROL
    DMI_READ -->|"address 0x11"| HANDLE_DMSTATUS
    DMI_READ -->|"address 0x16"| HANDLE_ABSTRACTCS
    DMI_READ -->|"address 0x04-0x0f"| HANDLE_DATA
    DMI_READ -->|"address 0x38"| HANDLE_SBCS
    
    DMI_WRITE -->|"address 0x10"| HANDLE_DMCONTROL
    DMI_WRITE -->|"address 0x17"| HANDLE_COMMAND
    DMI_WRITE -->|"address 0x04-0x0f"| HANDLE_DATA
    DMI_WRITE -->|"address 0x20-0x2f"| HANDLE_PROGBUF
    DMI_WRITE -->|"address 0x38"| HANDLE_SBCS
    DMI_WRITE -->|"address 0x39-0x3c"| HANDLE_SBADDR
    DMI_WRITE -->|"address 0x3d-0x40"| HANDLE_SBDATA
```

**DMI Register Access Flow Through dmi_read() and dmi_write()**

Sources: [riscv/debug_module.cc:436-651](), [riscv/debug_module.cc:994-1200](), [riscv/debug_defines.h]()

### Core Control Registers

#### dmcontrol (0x10)
The `dmcontrol` register controls hart selection and debug operations. Implementation in [riscv/debug_module.cc:1029-1075]() handles writes by activating/resetting the module, selecting target harts, and issuing halt or resume requests.

Sources: [riscv/debug_module.h:30-38](), [riscv/debug_module.cc:469-481](), [riscv/debug_module.cc:1029-1075]()

#### dmstatus (0x11)
The `dmstatus` register reports the aggregate state of selected harts (halted, running, unavailable, etc.). The implementation in [riscv/debug_module.cc:482-539]() iterates over selected harts to compute `all*` and `any*` status flags.

Sources: [riscv/debug_module.h:40-58](), [riscv/debug_module.cc:482-539]()

#### abstractcs (0x16)
The `abstractcs` register reports abstract command status. The `cmderr` field is sticky and must be cleared by writing 7 to it [riscv/debug_module.cc:1078]().

Sources: [riscv/debug_module.h:69-74](), [riscv/debug_module.cc:541-547]()

### Data and Program Registers

- `DM_DATA0-11` (0x04-0x0f): Data registers exchange data between debugger and hart, backed by the `dmdata` vector [riscv/debug_module.h:162](), [riscv/debug_module.cc:90]().
- `DM_PROGBUF0-15` (0x20-0x2f): The program buffer allows execution of arbitrary instruction sequences. If `support_impebreak` is true, an `ebreak` is appended [riscv/debug_module.cc:96-101]().

Sources: [riscv/debug_module.cc:440-465](), [riscv/debug_module.cc:1002-1025]()

### System Bus Access Registers

System bus access (SBA) enables direct memory access via a dedicated `debug_mmu` [riscv/debug_module.cc:371-392]().

```mermaid
graph LR
    subgraph SBA_Registers["System Bus Access Registers"]
        SBCS["DM_SBCS (0x38)<br/>Control & Status"]
        SBADDR["DM_SBADDRESS0-3<br/>(0x39-0x3c)<br/>128-bit Address"]
        SBDATA["DM_SBDATA0-3<br/>(0x3d-0x40)<br/>128-bit Data"]
    end
    
    subgraph SBA_Operation["SBA Operation Flow"]
        WRITE_ADDR["1. Write sbaddress0<br/>(triggers read if readonaddr)"]
        WRITE_DATA["2. Write sbdata0<br/>(triggers write)"]
        WAIT["3. Poll sbcs.sbbusy=0"]
        READ_DATA["4. Read sbdata0<br/>(triggers read if readondata)"]
    end
    
    SBCS -->|"configures"| WRITE_ADDR
    SBCS -->|"configures"| WRITE_DATA
    SBADDR -->|"address"| WRITE_ADDR
    SBDATA -->|"data"| WRITE_DATA
    WRITE_ADDR -->|"after"| WAIT
    WRITE_DATA -->|"after"| WAIT
    WAIT -->|"when done"| READ_DATA
```

**System Bus Access Operation Flow**

Sources: [riscv/debug_module.h:81-95](), [riscv/debug_module.cc:575-590](), [riscv/debug_module.cc:358-427]()

## Abstract Command Execution

Abstract commands (register or memory access) are initiated by writing to `DM_COMMAND`.

```mermaid
graph TB
    subgraph Command_Entry["Command Entry Point"]
        DMI_WRITE["dmi_write(DM_COMMAND, value)"]
        PERFORM["perform_abstract_command()"]
    end
    
    subgraph Command_Dispatch["Command Type Dispatch"]
        CMDTYPE["get_field(command, DM_COMMAND_CMDTYPE)"]
        PERFORM_REG["perform_abstract_register_access()"]
        PERFORM_MEM["perform_abstract_memory_access()"]
    end
    
    subgraph Register_Access["Register Access cmdtype=0"]
        PARSE_REG["Parse: aarsize, write, regno"]
        GEN_GPR["Generate GPR access"]
        GEN_CSR["Generate CSR access"]
        WRITE32_REG["write32(debug_abstract, i++, insn)"]
    end
    
    subgraph Execution_Control["Execution Control"]
        SET_GO["debug_rom_flags[id] |= DEBUG_ROM_FLAG_GO"]
        SET_BUSY["abstractcs.busy = true"]
        RTI_COUNT["rti_remaining = config.abstract_rti"]
        WAIT_RTI["run_test_idle() decrements rti_remaining"]
        CLEAR_BUSY["abstractcs.busy = false"]
    end
    
    DMI_WRITE --> PERFORM
    PERFORM --> CMDTYPE
    CMDTYPE -->|"cmdtype=0"| PERFORM_REG
    CMDTYPE -->|"cmdtype=2"| PERFORM_MEM
    
    PERFORM_REG --> PARSE_REG
    PARSE_REG --> GEN_GPR
    PARSE_REG --> GEN_CSR
    GEN_GPR --> WRITE32_REG
    GEN_CSR --> WRITE32_REG
    
    WRITE32_REG --> SET_GO
    SET_GO --> SET_BUSY
    SET_BUSY --> RTI_COUNT
    RTI_COUNT --> WAIT_RTI
    WAIT_RTI --> CLEAR_BUSY
```

**Abstract Command Execution Flow**

### Register Access Commands
Register access commands (`cmdtype=0`) read or write hart registers. The implementation at [riscv/debug_module.cc:714-890]() generates instructions such as `sw()`, `lw()`, `csrr()`, and `csrw()` and places them in the `debug_abstract` buffer.

Sources: [riscv/debug_module.cc:714-890]()

### Memory Access Commands
Memory access commands (`cmdtype=2`) perform data transfer using the hart's memory pipeline. The implementation at [riscv/debug_module.cc:897-927]() generates sequences that handle virtual addressing (`MPRV`) and post-increment.

Sources: [riscv/debug_module.cc:897-993]()

## Hart State Management

The DM tracks per-hart state in `hart_state` [riscv/debug_module.h:164](). 

### Halt Groups
When `support_haltgroups` is enabled, halting one hart in a group triggers a `HR_GROUP` halt request for all other harts in that group [riscv/debug_module.cc:239-254]().

Sources: [riscv/debug_module.cc:239-275](), [riscv/debug_module.h:97-102]()

## Debug ROM Assembly and Execution

When a hart enters debug mode (upon `ebreak`, halt request, or trigger), it begins execution at the Debug ROM entry point (`DEBUG_ROM_ENTRY`). Spike compiles and embeds a dedicated debug ROM binary (`debug_rom/debug_rom.S`) into the simulation image as byte arrays [debug_rom/debug_rom.h:1-25]().

### Debug ROM Build Process

The debug ROM is written in RISC-V assembly (`debug_rom/debug_rom.S`) and built using a specialized GNU toolchain target configured in `debug_rom/Makefile`:
1. **Compilation**: Assembled and linked with `-nostdlib -nostartfiles` using a link script (`debug_rom/link.ld`) that places `.whereto` at `0x300` and `.text` at `0x800` [debug_rom/Makefile:7-21](), [debug_rom/link.ld:1-15]().
2. **Extraction**: `objcopy` extracts the `.text` section into a raw binary (`.raw`) [debug_rom/Makefile:17-18]().
3. **Header Generation**: `xxd -i` converts the binary into a C byte array (`debug_rom.h`), which is included in `riscv/debug_module.cc` [debug_rom/Makefile:14-15](), [riscv/debug_module.cc:14]().

```mermaid
graph TB
    subgraph BuildSystem["Debug ROM Build System"]
        ASM["debug_rom/debug_rom.S"]
        LINK["debug_rom/link.ld"]
        MAKE["debug_rom/Makefile"]
        GCC["riscv64-unknown-elf-gcc"]
        OBJCOPY["riscv64-unknown-elf-objcopy"]
        XXD["xxd -i"]
        HEADER["debug_rom/debug_rom.h"]
    end
    
    subgraph SimulationRuntime["Spike Simulation Runtime"]
        DM["debug_module_t::debug_module_t"]
        RAW["debug_rom_raw"]
        REGIONS["debug_memory_regions"]
        HART["processor_t (hart)"]
    end
    
    ASM -->|"compiled with"| GCC
    LINK -->|"linked via"| GCC
    MAKE -->|"orchestrates"| GCC
    GCC -->|"produces elf"| OBJCOPY
    OBJCOPY -->|"extracts .text"| XXD
    XXD -->|"generates C array"| HEADER
    HEADER -->|"included by"| DM
    DM -->|"initializes"| RAW
    RAW -->|"registers in"| REGIONS
    REGIONS -->|"executed by"| HART
```

**Debug ROM Build and Integration Flow**

Sources: [debug_rom/debug_rom.S:1-115](), [debug_rom/Makefile:1-24](), [debug_rom/link.ld:1-15](), [riscv/debug_module.cc:58-126]()

### Execution Flow in `debug_rom.S`

The debug ROM implements a polling and dispatch loop that coordinates harts and the debug module:
- `entry`: Entry point on exception, breakpoint, or halt [debug_rom/debug_rom.S:27-33]().
- `entry_loop`: Harts update `DEBUG_ROM_HALTED` to signal they are halted, then poll `debug_rom_flags` for a `GO` or `RESUME` command [debug_rom/debug_rom.S:45-65]().
- `going`: When the Debug Module sets the `GO` flag, the hart jumps to the `%lo(whereto)` variable instruction buffer set up by the DM (such as abstract command sequences or program buffer execution) [debug_rom/debug_rom.S:81-94]().
- `_resume`: When the DM sets the `RESUME` flag, the hart restores scratch registers and executes `dret` to return to normal program execution [debug_rom/debug_rom.S:95-104]().

Sources: [debug_rom/debug_rom.S:27-115]()

## Debug Memory Regions

The DM manages several regions registered in `debug_memory_regions` [riscv/debug_module.cc:111-123]().

| Region | Address | Purpose |
|--------|---------|---------|
| DEBUG_ROM_ENTRY | 0x800 | Debug entry point |
| DEBUG_ROM_WHERETO | 0x300 | Jump to abstract buffer |
| debug_data_start | 0x380 | Data exchange registers |
| debug_abstract_start | Varies | Abstract command instructions |

Sources: [riscv/debug_module.cc:58-124](), [riscv/debug_module.cc:178-286]()

## Integration with Simulation

### Processor Interaction
The DM sets `hart->halt_request` to control processor execution [riscv/debug_module.cc:1053-1056](). Harts interact with the DM by writing to special addresses like `DEBUG_ROM_HALTED` or `DEBUG_ROM_RESUMING` [riscv/debug_module.cc:239-275]().

### Clock-Level Simulation
`run_test_idle()` handles timing for abstract commands and SBA operations, simulating latency via `rti_remaining` and `sb_read_wait`/`sb_write_wait` [riscv/debug_module.cc:653-679]().

Sources: [riscv/debug_module.cc:653-679](), [riscv/jtag_dtm.cc:99-102]()

---

# Page: JTAG Debug Transport

# JTAG Debug Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fesvr/context.cc](fesvr/context.cc)
- [fesvr/context.h](fesvr/context.h)
- [fesvr/dtm.cc](fesvr/dtm.cc)
- [fesvr/dtm.h](fesvr/dtm.h)
- [fesvr/htif_hexwriter.cc](fesvr/htif_hexwriter.cc)
- [fesvr/htif_hexwriter.h](fesvr/htif_hexwriter.h)
- [fesvr/htif_pthread.cc](fesvr/htif_pthread.cc)
- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)

</details>



## Purpose and Scope

This document describes Spike's implementation of the JTAG Debug Transport Module (DTM) as specified in the RISC-V Debug Specification. The JTAG DTM provides the interface between external debuggers (such as OpenOCD/GDB) and Spike's debug module, implementing the complete JTAG Test Access Port (TAP) state machine and Debug Module Interface (DMI) protocol.

The JTAG transport consists of two main classes:
- **`remote_bitbang_t`**: A TCP server defined in `riscv/remote_bitbang.h` that accepts connections from debuggers and translates bitbang protocol commands into JTAG pin manipulations [riscv/remote_bitbang.h:8-36]().
- **`jtag_dtm_t`**: A JTAG TAP controller defined in `riscv/jtag_dtm.h` that implements the IEEE 1149.1 state machine and provides DMI access to the debug module [riscv/jtag_dtm.h:27-70]().

For information about the debug module registers and hart control, see [Debug Module and Registers](#5.1). For details on abstract commands and system bus access, see [Abstract Commands and System Bus Access](#5.3).

Sources: [riscv/remote_bitbang.h:8-36](), [riscv/jtag_dtm.h:27-70]()

---

## Architecture Overview

The debug transport layer sits between external debuggers and the debug module, translating TCP bitbang commands through JTAG signaling into DMI transactions.

### System Entity Mapping

The following diagram bridges high-level system components to their specific C++ classes and data structures within the Spike codebase.

```mermaid
graph TB
    subgraph "External Debugger"
        GDB["GDB / OpenOCD"]
    end
    
    subgraph "Remote Bitbang Layer (remote_bitbang.cc)"
        RBB["remote_bitbang_t<br/>TCP Server"]
        RECV["recv_buf[buf_size]<br/>Command Buffer"]
        SEND["send_buf[buf_size]<br/>Response Buffer"]
    end
    
    subgraph "JTAG TAP Controller (jtag_dtm.cc)"
        JTAG["jtag_dtm_t<br/>TAP State Machine"]
        STATE["_state: jtag_state_t<br/>16 TAP states"]
        PINS["Pin State<br/>_tck, _tms, _tdi, _tdo"]
    end
    
    subgraph "JTAG Registers"
        IR["ir: Instruction Register<br/>5 bits"]
        DR_IDCODE["idcode<br/>0xdeadbeef"]
        DR_DTMCS["dtmcontrol<br/>DTM_DTMCS_* defines"]
        DR_DMI["dmi<br/>abits+34 bits"]
        DR_BYPASS["bypass<br/>1 bit"]
    end
    
    subgraph "Debug Module (debug_module.cc)"
        DM["debug_module_t"]
        DMI_READ["dmi_read()"]
        DMI_WRITE["dmi_write()"]
    end
    
    GDB -->|"TCP port"| RBB
    RBB --> RECV
    RBB --> SEND
    RECV -->|"execute_commands()"| JTAG
    JTAG -->|"tdo() result"| SEND
    
    JTAG --> PINS
    JTAG --> STATE
    JTAG --> IR
    
    IR -.selects.-> DR_IDCODE
    IR -.selects.-> DR_DTMCS
    IR -.selects.-> DR_DMI
    IR -.selects.-> DR_BYPASS
    
    DR_DMI -->|"dmi_read/write"| DM
    JTAG -->|"run_test_idle()"| DM
```

Sources: [riscv/remote_bitbang.h:8-36](), [riscv/jtag_dtm.h:27-70](), [riscv/debug_module.h:111-235](), [riscv/remote_bitbang.cc:29-186](), [riscv/jtag_dtm.cc:42-131]()

---

## Remote Bitbang TCP Server

The `remote_bitbang_t` class implements a non-blocking TCP server that accepts connections from debuggers using the remote bitbang protocol [riscv/remote_bitbang.cc:29-80]().

### Initialization and Connection Handling

The server binds to a specified port and listens for incoming connections. The constructor sets the socket to non-blocking mode via `fcntl` and enables address reuse via `setsockopt` [riscv/remote_bitbang.cc:43-46]().

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `socket_fd` | Server socket file descriptor | [riscv/remote_bitbang.h:26]() |
| `client_fd` | Connected client file descriptor (0 if no client) | [riscv/remote_bitbang.h:27]() |
| `recv_buf` / `send_buf` | 64KB buffers for command/response data | [riscv/remote_bitbang.h:30-31]() |

### Bitbang Command Protocol

The `execute_commands()` method processes bitbang commands from `recv_buf` [riscv/remote_bitbang.cc:108-186](). Commands are single ASCII characters:

| Command | Action | Implementation |
|---------|--------|----------------|
| `'0'` - `'7'` | Set JTAG pins | `tap->set_pins(tck, tms, tdi)` [riscv/remote_bitbang.cc:124-131]() |
| `'R'` | Read TDO | `send_buf[send_offset++] = tap->tdo() ? '1' : '0'` [riscv/remote_bitbang.cc:132]() |
| `'r'` | Reset JTAG | `tap->reset()` [riscv/remote_bitbang.cc:123]() |
| `'Q'` | Disconnect | Sets `quit = true` [riscv/remote_bitbang.cc:133]() |

Processing stops if the TAP enters `RUN_TEST_IDLE` to allow the simulator to advance and process DMI operations [riscv/remote_bitbang.cc:140-143]().

Sources: [riscv/remote_bitbang.cc:29-186](), [riscv/remote_bitbang.h:8-38]()

---

## JTAG TAP State Machine

The `jtag_dtm_t` class implements the IEEE 1149.1 JTAG Test Access Port controller [riscv/jtag_dtm.cc:42-50]().

### Pin-Level State Updates

The `set_pins(bool tck, bool tms, bool tdi)` method updates the TAP state on each clock edge [riscv/jtag_dtm.cc:59-138]().

- **Positive Clock Edge**: TMS is sampled to determine the next state using the `next[16][2]` transition table [riscv/jtag_dtm.cc:60-77](). In `SHIFT_DR` or `SHIFT_IR` states, data is shifted into the registers from `_tdi` [riscv/jtag_dtm.cc:83-94]().
- **Negative Clock Edge**: `_tdo` is updated with the LSB of the active register [riscv/jtag_dtm.cc:115, 121](). Key actions like `capture_dr()` [riscv/jtag_dtm.cc:112]() and `update_dr()` [riscv/jtag_dtm.cc:118]() occur here.

### TAP State Transitions

The state machine transitions are defined in `jtag_dtm.cc`:

```mermaid
stateDiagram-v2
    [*] --> TEST_LOGIC_RESET
    TEST_LOGIC_RESET --> RUN_TEST_IDLE: "TMS=0"
    RUN_TEST_IDLE --> SELECT_DR_SCAN: "TMS=1"
    SELECT_DR_SCAN --> CAPTURE_DR: "TMS=0"
    CAPTURE_DR --> SHIFT_DR: "TMS=0"
    SHIFT_DR --> EXIT1_DR: "TMS=1"
    EXIT1_DR --> UPDATE_DR: "TMS=1"
    UPDATE_DR --> RUN_TEST_IDLE: "TMS=0"
    
    SELECT_DR_SCAN --> SELECT_IR_SCAN: "TMS=1"
    SELECT_IR_SCAN --> CAPTURE_IR: "TMS=0"
    CAPTURE_IR --> SHIFT_IR: "TMS=0"
    SHIFT_IR --> EXIT1_IR: "TMS=1"
    EXIT1_IR --> UPDATE_IR: "TMS=1"
    UPDATE_IR --> RUN_TEST_IDLE: "TMS=0"
```

Sources: [riscv/jtag_dtm.cc:42-138](), [riscv/jtag_dtm.h:8-25]()

---

## JTAG Instruction and Data Registers

The JTAG DTM supports instructions via the 5-bit Instruction Register (`ir`) [riscv/jtag_dtm.h:47-49]():

| IR Value | Mnemonic | Register | Purpose | Code Reference |
|----------|----------|----------|---------|----------------|
| `0x01` | `IR_IDCODE` | `idcode` | Returns `0xdeadbeef` | [riscv/jtag_dtm.h:29](), [riscv/jtag_dtm.cc:143-146]() |
| `0x10` | `IR_DTMCONTROL`| `dtmcontrol`| DTM Status and Control | [riscv/jtag_dtm.cc:16, 147-150]() |
| `0x11` | `IR_DBUS` | `dmi` | Debug Module Interface Access | [riscv/jtag_dtm.cc:17, 151-159]() |
| `0x1f` | `IR_BYPASS` | `bypass` | 1-bit bypass register | [riscv/jtag_dtm.cc:18, 160-163]() |

### DMI Register (DBUS)

The `dmi` register (selected by `IR_DBUS`) is the primary interface for debugging. It is `abits + 34` bits wide [riscv/jtag_dtm.h:57, 59]().

| Field | Bits | Description | Code Reference |
|-------|------|-------------|----------------|
| `ADDRESS` | `[abits+33:34]` | DMI register address | [riscv/jtag_dtm.cc:30, 186]() |
| `DATA` | `[33:2]` | 32-bit data | [riscv/jtag_dtm.cc:29, 185]() |
| `OP` | `[1:0]` | 0=NOP, 1=READ, 2=WRITE | [riscv/jtag_dtm.cc:37-40, 184]() |

Sources: [riscv/jtag_dtm.cc:14-41](), [riscv/jtag_dtm.h:47-64]()

---

## DMI Transaction Flow

The translation from JTAG register shifts to `debug_module_t` calls occurs in `update_dr()` [riscv/jtag_dtm.cc:172-211]().

```mermaid
sequenceDiagram
    participant JTAG as "jtag_dtm_t"
    participant DM as "debug_module_t"
    
    Note over JTAG: "UPDATE_DR state"
    JTAG->>JTAG: "Extract op, data, address from dr"
    
    alt op == DMI_OP_READ (1)
        JTAG->>DM: "dmi_read(address, &value)"
        DM-->>JTAG: "return success/failure"
        JTAG->>JTAG: "Update dmi with value and status"
    else op == DMI_OP_WRITE (2)
        JTAG->>DM: "dmi_write(address, data)"
        DM-->>JTAG: "return success/failure"
        JTAG->>JTAG: "Update dmi with status"
    end
    
    JTAG->>JTAG: "Set rti_remaining = required_rti_cycles"
```

### Busy and Error Handling
If `rti_remaining > 0` or `busy_stuck` is true when `CAPTURE_DR` is entered for `IR_DBUS`, the DTM returns `DMI_OP_STATUS_BUSY` (3) [riscv/jtag_dtm.cc:151-157](). The `busy_stuck` flag is cleared by writing `DTMCONTROL_DMIRESET` (bit 16) to the `dtmcontrol` register [riscv/jtag_dtm.cc:176-178]().

Sources: [riscv/jtag_dtm.cc:151-211](), [riscv/debug_module.h:133-134]()

---

## Run-Test/Idle Timing

The DTM tracks Run-Test/Idle cycles to satisfy timing requirements of the Debug Module.

1.  **Setting Wait**: After a DMI operation, `rti_remaining` is set to `required_rti_cycles` [riscv/jtag_dtm.cc:209]().
2.  **Counting Down**: On each negative TCK edge in `RUN_TEST_IDLE`, `rti_remaining` is decremented [riscv/jtag_dtm.cc:103-107]().
3.  **Module Sync**: `dm->run_test_idle()` is called every cycle the TAP is in `RUN_TEST_IDLE` [riscv/jtag_dtm.cc:106](). This allows the `debug_module_t` to advance its own internal state machines [riscv/debug_module.h:136-137]().

Sources: [riscv/jtag_dtm.cc:102-108](), [riscv/jtag_dtm.h:61-63](), [riscv/debug_module.h:136-137]()

---

# Page: Abstract Commands and System Bus Access

# Abstract Commands and System Bus Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)

</details>



This document explains the debug module's capabilities for accessing hart state and system memory through two primary mechanisms: **Abstract Commands** (which execute small instruction sequences on a halted hart) and **System Bus Access (SBA)** (which performs direct memory operations bypassing the processor entirely). For information regarding debug module registers and hart control, see [Debug Module and Registers](#5.1). For details on the JTAG transport layer, see [JTAG Debug Transport](#5.2).

## Overview

The debug module (`debug_module_t`) provides two distinct methods for a debugger to inspect and modify system resources:

| Method | Purpose | Execution Context | Use Cases |
|--------|---------|------------------|-----------|
| Abstract Commands | Access hart registers/memory via instruction execution | Runs on halted hart (`hart_state.halted`) | Register inspection, CSR access, small memory operations |
| System Bus Access | Direct memory reads/writes via `debug_mmu` | Bypasses hart entirely | Large memory transfers, accessing memory while harts are running |

Sources: [riscv/debug_module.h:111-236](), [riscv/debug_module.cc:687-712]()

## Abstract Command Architecture

```mermaid
graph TB
    subgraph "Debugger Interface"
        CMD["dmi_write(DM_COMMAND)<br/>cmdtype + parameters"]
    end
    
    subgraph "debug_module_t"
        PERFORM["debug_module_t::perform_abstract_command()"]
        REG_ACCESS["debug_module_t::perform_abstract_register_access()"]
        MEM_ACCESS["debug_module_t::perform_abstract_memory_access()"]
        
        subgraph "Instruction Generation"
            WRITE32["write32(debug_abstract, i, insn)"]
        end
        
        subgraph "Debug Memory Regions"
            DMDATA["dmdata (Data Exchange Buffer)"]
            DEBUG_ABS["debug_abstract[96] (Generated Instructions)"]
            PROGBUF["program_buffer (DM_PROGBUF0-n)"]
        end
        
        subgraph "Hart Execution"
            ROM_FLAG["debug_rom_flags[hartid]<br/>Set DEBUG_ROM_FLAG_GO"]
            HART["Hart executes debug_abstract"]
        end
    end
    
    subgraph "abstractcs_t State"
        BUSY["abstractcs.busy"]
        CMDERR["abstractcs.cmderr"]
    end
    
    CMD -->|"dmi_write"| PERFORM
    PERFORM -->|"cmdtype==0"| REG_ACCESS
    PERFORM -->|"cmdtype==2"| MEM_ACCESS
    
    REG_ACCESS --> WRITE32
    MEM_ACCESS --> WRITE32
    
    WRITE32 --> DEBUG_ABS
    REG_ACCESS -.exchanges data.-> DMDATA
    MEM_ACCESS -.exchanges data.-> DMDATA
    
    WRITE32 --> ROM_FLAG
    ROM_FLAG --> HART
    
    PERFORM --> BUSY
    HART -.on error.-> CMDERR
    BUSY -.cleared on completion.-> PERFORM
```

**Abstract Command Execution Flow (`debug_module_t`)**

Sources: [riscv/debug_module.cc:687-712](), [riscv/debug_module.cc:986-992](), [riscv/debug_module.h:69-74]()

### Command Types

The debug module supports two abstract command types, identified by the `cmdtype` field in the `DM_COMMAND` register:

```mermaid
graph LR
    subgraph "Command Dispatch"
        CMD_REG["CMDTYPE_ACCESS_REGISTER (0)<br/>Bits 31:24"]
        CMD_MEM["CMDTYPE_ACCESS_MEMORY (2)<br/>Bits 31:24"]
    end
    
    CMD_REG --> REG_IMPL["debug_module_t::perform_abstract_register_access()"]
    CMD_MEM --> MEM_IMPL["debug_module_t::perform_abstract_memory_access()"]
    
    subgraph "Parameters"
        REG_PARAMS["aarsize, write, regno, transfer, postexec"]
        MEM_PARAMS["aamsize, write, aamvirtual, aampostincrement"]
    end
    
    REG_IMPL -.uses.-> REG_PARAMS
    MEM_IMPL -.uses.-> MEM_PARAMS
```

**Abstract Command Types and Code Mapping**

Sources: [riscv/debug_module.cc:700-712](), [riscv/debug_module.cc:717-720](), [riscv/debug_module.cc:898-902]()

## Abstract Register Access Implementation

Abstract register access generates RISC-V instructions dynamically and stores them in the `debug_abstract` buffer. The target hart executes these instructions when the `DEBUG_ROM_FLAG_GO` flag is set.

### Instruction Sequence Generation

```mermaid
graph TB
    subgraph "debug_module_t Register Access"
        SETUP["aar_emit_prologue()<br/>Save scratch registers S0, S1"]
        FPU_EN["Enable FPU (if FPR access)<br/>Set mstatus.FS"]
        TRANSFER["aar_handle_register_transfer()<br/>GPR / FPR / CSR Transfer"]
        CLEANUP["aar_emit_epilogue()<br/>Restore registers, ebreak"]
    end
    
    subgraph "Instruction Emission"
        I1["csrw(S0, CSR_DSCRATCH0)"]
        I2["lw(S0, ZERO, debug_data_start)"]
        I3["csrw(S0, regno)"]
        I4["ebreak()"]
    end
    
    SETUP --> I1
    TRANSFER --> I2
    TRANSFER --> I3
    CLEANUP --> I4
```

**Abstract Register Access Instruction Generation**

Sources: [riscv/debug_module.cc:733-889]()

### Register Types and Encoding

The `regno` field in the abstract command determines which register to access:

| Register Range | Type | Notes | Code Reference |
|----------------|------|-------|----------------|
| `0x1000-0x101f` | General Purpose (`x0`-`x31`) | GPR access via `lw`/`sw`/`ld`/`sd` | [riscv/debug_module.cc:785-815]() |
| `0x1020-0x103f` | Floating Point (`f0`-`f31`) | FPR access via `flw`/`fsw`/`fld`/`fsd`, requires FPU enable | [riscv/debug_module.cc:817-845]() |
| `0x0000-0x0fff` | Control/Status Registers | CSR access via `csrr`/`csrw` | [riscv/debug_module.cc:748-783]() |
| `0xc000+` (odd) | Custom Registers | Testing support for debugger validation | [riscv/debug_module.cc:847-860]() |

Sources: [riscv/debug_module.cc:736-873](), [riscv/debug_module.cc:681-685]()

## Abstract Memory Access Implementation

Abstract memory access (`cmdtype=2`) provides a streamlined mechanism to read or write memory by generating instruction sequences that load an address, perform the memory operation, and optionally post-increment the address register.

```mermaid
graph TB
    subgraph "debug_module_t Memory Access"
        INIT["generate_initial_sequence()<br/>Save S0, S1<br/>Configure mstatus.MPRV"]
        READ["aam_emit_memory_read()<br/>Load address from Arg1, read to S1, store to Arg0"]
        WRITE["aam_emit_memory_write()<br/>Load address from Arg1, write data from Arg0"]
        INC["aam_emit_post_increment()<br/>Increment Arg1 by (1 << aamsize)"]
        TERM["generate_termination_sequence()<br/>Restore state and ebreak"]
    end
    
    INIT --> READ
    INIT --> WRITE
    READ --> INC
    WRITE --> INC
    INC --> TERM
```

**Abstract Memory Access Flow**

The `aamvirtual` parameter controls address translation:
- `aamvirtual=0`: Physical addressing via `mstatus.MPRV=1` (bypasses translation)
- `aamvirtual=1`: Virtual addressing via `mstatus.MPRV=0` (uses current translation mode)

Sources: [riscv/debug_module.cc:897-927](), [riscv/debug_module.cc:940-984](), [riscv/debug_module.cc:929-933]()

## System Bus Access (SBA)

System Bus Access provides direct memory access through the debug module's `debug_mmu`, completely bypassing the processor harts.

```mermaid
graph TB
    subgraph "SBA Registers & State"
        SBCS["sbcs_t (DM_SBCS)"]
        SBADDR["sbaddress[4] (DM_SBADDRESS0-3)"]
        SBDATA["sbdata[4] (DM_SBDATA0-3)"]
    end
    
    subgraph "debug_module_t SBA Methods"
        START_RD["debug_module_t::sb_read_start()"]
        START_WR["debug_module_t::sb_write_start()"]
        EXEC_RD["debug_module_t::sb_read()"]
        EXEC_WR["debug_module_t::sb_write()"]
        INC_ADDR["debug_module_t::sb_autoincrement()"]
    end
    
    subgraph "Memory Subsystem"
        MMU["sim->debug_mmu"]
    end
    
    SBADDR --> START_RD
    SBDATA --> START_WR
    START_RD --> EXEC_RD
    START_WR --> EXEC_WR
    EXEC_RD --> MMU
    EXEC_WR --> MMU
    EXEC_RD -.if autoincrement.-> INC_ADDR
    EXEC_WR -.if autoincrement.-> INC_ADDR
    INC_ADDR --> SBADDR
```

**System Bus Access Architecture (`debug_module_t`)**

Sources: [riscv/debug_module.h:81-95](), [riscv/debug_module.cc:318-427]()

### SBA Error Handling

The `sbcs.error` field reports operation status:
- `0`: Success
- `2`: Exception (`mem_trap_t` encountered during `debug_mmu` load/store)
- `3`: Unsupported access size

Sources: [riscv/debug_module.cc:360-365](), [riscv/debug_module.cc:386-391](), [riscv/debug_module.cc:422-423]()

## Abstract Command Error Handling

Abstract commands report errors through the `abstractcs.cmderr` field (`cmderr_t` enum):
- `CMDERR_NONE (0)`: No error
- `CMDERR_BUSY (1)`: Command issued while busy
- `CMDERR_NOTSUP (2)`: Unsupported operation or register size
- `CMDERR_EXCEPTION (3)`: Hart exception occurred during instruction execution
- `CMDERR_HALTRESUME (4)`: Hart not halted or unavailable

Sources: [riscv/debug_module.h:60-67](), [riscv/debug_module.cc:687-698](), [riscv/debug_module.cc:277-282]()

## Debug Module Memory Layout

The debug module allocates fixed memory regions for ROM execution, abstract commands, program buffers, and data exchange:

```mermaid
graph TB
    subgraph "debug_module_t Memory Regions"
        ROM["DEBUG_ROM_ENTRY"]
        WHERETO["DEBUG_ROM_WHERETO"]
        FLAGS["DEBUG_ROM_FLAGS"]
        DATA["debug_data_start (dmdata)"]
        ABSTRACT["debug_abstract_start (debug_abstract)"]
        PROGBUF["debug_progbuf_start (program_buffer)"]
    end
    
    ROM --> WHERETO
    WHERETO --> ABSTRACT
    ABSTRACT -.may jump to.-> PROGBUF
```

**Debug Module Memory Map**

Sources: [riscv/debug_module.cc:58-124](), [riscv/debug_module.h:147-162]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apt-packages.txt](.github/workflows/apt-packages.txt)
- [.github/workflows/brew-packages.txt](.github/workflows/brew-packages.txt)
- [.github/workflows/continuous-integration.yml](.github/workflows/continuous-integration.yml)
- [.github/workflows/debug-smoke.yml](.github/workflows/debug-smoke.yml)
- [.gitmodules](.gitmodules)
- [Makefile.in](Makefile.in)
- [ci-tests/build-spike](ci-tests/build-spike)
- [ci-tests/lrsc-reservation-set.S](ci-tests/lrsc-reservation-set.S)
- [ci-tests/mcontrol6-napot-maskmax.S](ci-tests/mcontrol6-napot-maskmax.S)
- [ci-tests/mnret-double-trap-rv32.cmd](ci-tests/mnret-double-trap-rv32.cmd)
- [ci-tests/mnret-double-trap.S](ci-tests/mnret-double-trap.S)
- [ci-tests/mnret-double-trap.cmd](ci-tests/mnret-double-trap.cmd)
- [ci-tests/run-snippy-test.sh](ci-tests/run-snippy-test.sh)
- [ci-tests/run-snippy-tests.sh](ci-tests/run-snippy-tests.sh)
- [ci-tests/test-mcontrol6-napot-maskmax](ci-tests/test-mcontrol6-napot-maskmax)
- [ci-tests/test-mnret-double-trap](ci-tests/test-mnret-double-trap)
- [ci-tests/test-spike](ci-tests/test-spike)
- [config.h.in](config.h.in)
- [configure](configure)
- [configure.ac](configure.ac)
- [customext/customext.ac](customext/customext.ac)
- [customext/customext.mk.in](customext/customext.mk.in)
- [customext/dummy_rocc_test.c](customext/dummy_rocc_test.c)
- [disasm/disasm.mk.in](disasm/disasm.mk.in)
- [fesvr/byteorder.h](fesvr/byteorder.h)
- [fesvr/fesvr.mk.in](fesvr/fesvr.mk.in)
- [riscv-riscv.pc.in](riscv-riscv.pc.in)
- [riscv/insns/mnret.h](riscv/insns/mnret.h)
- [riscv/riscv.ac](riscv/riscv.ac)
- [spike_main/spike_main.mk.in](spike_main/spike_main.mk.in)

</details>



## Purpose and Scope

This document provides an overview of Spike's build system architecture, which uses the **Modular C++ Build System (MCPPBS)** framework [Makefile.in:1-3](), and its testing infrastructure [ci-tests/test-spike:1-137](). It covers the configuration process, subproject organization, installation, and the CI/testing environment [.github/workflows/continuous-integration.yml:1-69](). 

As a parent page, this section introduces the core concepts and links to detailed child pages:
- **[Build Configuration and Compilation](#6.1)** — Details on the `configure` script [configure.ac:1-134](), autoconf m4 macros [configure.ac:46-53](), Makefile generation [Makefile.in:1-193](), subproject template systems, and compiler flags [Makefile.in:96-102]().
- **[Continuous Integration and Testing](#6.2)** — Documentation on the GitHub Actions pipeline [.github/workflows/continuous-integration.yml:1-69](), test scripts (`build-spike`, `test-spike`) [ci-tests/build-spike:1-23](), [ci-tests/test-spike:1-137](), `snippy`-based random testing [ci-tests/run-snippy-test.sh:1-42](), and DTB discovery tests [ci-tests/test-spike:105-118]().
- **[RISC-V Architectural Test Target](#6.3)** — Integration details with `riscv-arch-test`, model macros, and signature generation [ci-tests/build-spike:1-23]().

Sources: [Makefile.in:1-15](), [configure.ac:1-134](), [.github/workflows/continuous-integration.yml:1-69]()

## Build System Architecture

Spike uses the **Modular C++ Build System (MCPPBS)**, a custom build framework built on top of GNU Autoconf and Make [Makefile.in:1-15](), [configure.ac:1-124](). MCPPBS provides a template-based system for managing multiple interdependent subprojects (`fesvr`, `riscv`, `disasm`, `customext`, `fdt`, `softfloat`, `spike_main`, `spike_dasm`) with consistent build rules [configure.ac:112](), [spike_main/spike_main.mk.in:1-7]().

### Diagram: Build System Architecture and Data Flow

```mermaid
graph TB
    subgraph "ConfigurationPhase"
        CONFIGURE_AC["configure.ac"]
        AUTOCONF["autoconf"]
        CONFIGURE["configure"]
        CONFIG_STATUS["config.status"]
    end
    
    subgraph "MakefileGeneration"
        MAKEFILE_IN["Makefile.in"]
        SUBPROJ_MK_IN["*.mk.in"]
        CONFIG_H_IN["config.h.in"]
        MAKEFILE["Makefile"]
        CONFIG_H["config.h"]
        SUBPROJ_MK["*.mk"]
    end
    
    subgraph "BuildPhase"
        MAKE["make"]
        SUBPROJ_TEMPLATE["subproject_template"]
        COMPILE["COMPILE"]
        LINK["LINK"]
        OBJECTS["ObjectFiles"]
        LIBRARIES["Libraries"]
        PROGRAMS["Programs"]
    end
    
    CONFIGURE_AC --> AUTOCONF
    AUTOCONF --> CONFIGURE
    CONFIGURE --> CONFIG_STATUS
    
    CONFIG_STATUS --> MAKEFILE
    CONFIG_STATUS --> CONFIG_H
    CONFIG_STATUS --> SUBPROJ_MK
    
    MAKEFILE_IN --> MAKEFILE
    SUBPROJ_MK_IN --> SUBPROJ_MK
    CONFIG_H_IN --> CONFIG_H
    
    MAKEFILE --> MAKE
    SUBPROJ_MK --> MAKE
    
    MAKE --> SUBPROJ_TEMPLATE
    SUBPROJ_TEMPLATE --> COMPILE
    SUBPROJ_TEMPLATE --> LINK
    
    COMPILE --> OBJECTS
    OBJECTS --> LIBRARIES
    OBJECTS --> PROGRAMS
    LIBRARIES --> LINK
    LINK --> PROGRAMS
```

Sources: [Makefile.in:1-40](), [configure.ac:1-134](), [Makefile.in:160-193]()

The build process has three distinct phases:
1. **Configuration Phase**: `configure.ac` is processed by `autoconf` to generate the `configure` script, which performs platform detection, compiler checks, and library discovery [configure.ac:39-123]().
2. **Makefile Generation**: The `configure` script instantiates templates (`Makefile.in`, `*.mk.in`, `config.h.in`) with detected configuration variables [Makefile.in:35-74](), [configure.ac:129-133]().
3. **Build Phase**: `make` processes the generated `Makefile` using subproject makefile fragments and template rules to compile source files into libraries and binaries [Makefile.in:114-128](), [Makefile.in:160-162]().

Sources: [Makefile.in:1-40](), [configure.ac:1-134](), [Makefile.in:160-193]()

## Build Configuration and Compilation

The configuration system relies on GNU Autoconf to generate a portable `configure` script that detects platform capabilities, compiler flags, and target dependencies [configure.ac:39-123](). Subprojects are organized hierarchically and enabled via MCPPBS macros in `configure.ac`, pulling in corresponding `.mk.in` fragments [configure.ac:112](), [spike_main/spike_main.mk.in:1-7]().

For detailed information on autoconf m4 macros, helper scripts, compiler flags, dependency tracking, and the complete build/test/install workflow, see [Build Configuration and Compilation](#6.1).

Sources: [configure.ac:1-134](), [Makefile.in:35-146](), [spike_main/spike_main.mk.in:1-7]()

## Continuous Integration and Testing

Testing is fully integrated into Spike's development lifecycle. Continuous integration pipelines run automated test suites on GitHub Actions across Linux and macOS environments [.github/workflows/continuous-integration.yml:1-69](), [.github/workflows/debug-smoke.yml:1-68](). The test suite executes unit checks, proxy kernel (`pk`) application tests, `snippy`-based random instruction sequences [ci-tests/run-snippy-test.sh:1-42](), and debug module validation [.github/workflows/debug-smoke.yml:56-68]().

For comprehensive documentation on the CI pipeline, test scripts (`ci-tests/build-spike`, `ci-tests/test-spike`), custom extension tests, and DTB discovery tests, see [Continuous Integration and Testing](#6.2).

Sources: [.github/workflows/continuous-integration.yml:1-69](), [.github/workflows/debug-smoke.yml:1-68](), [ci-tests/test-spike:1-137]()

## RISC-V Architectural Test Target

Spike integrates with the `riscv-arch-test` framework, serving as a standard simulation target for verifying ISA compliance. It relies on target-specific header files (`model_test.h`) and extension makefile fragments to execute architectural tests and collect test signatures [ci-tests/build-spike:1-23]().

For implementation details on model test macros, device makefile includes per extension, and signature generation, see [RISC-V Architectural Test Target](#6.3).

Sources: [ci-tests/build-spike:1-23]()

## Installation Layout

The installation process places compiled artifacts into a prefix-based directory hierarchy defined by make variables [Makefile.in:57-63]():

| Directory Variable | Path | Contents |
|-------------------|------|----------|
| `install_hdrs_dir` | `$prefix/include` | Public header files [Makefile.in:61]() |
| `install_libs_dir` | `$prefix/lib` | Static and shared libraries (`libriscv.a`, etc.) [Makefile.in:62]() |
| `install_exes_dir` | `$prefix/bin` | Binary programs (`spike`, `spike-dasm`) [Makefile.in:63]() |

Sources: [Makefile.in:55-64](), [ci-tests/build-spike:8-22]()

---

# Page: Build Configuration and Compilation

# Build Configuration and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [config.h.in](config.h.in)
- [configure](configure)
- [configure.ac](configure.ac)
- [customext/customext.ac](customext/customext.ac)
- [customext/customext.mk.in](customext/customext.mk.in)
- [customext/dummy_rocc_test.c](customext/dummy_rocc_test.c)
- [disasm/disasm.mk.in](disasm/disasm.mk.in)
- [fesvr/byteorder.h](fesvr/byteorder.h)
- [fesvr/fesvr.mk.in](fesvr/fesvr.mk.in)
- [m4/ax_append_flag.m4](m4/ax_append_flag.m4)
- [m4/ax_append_link_flags.m4](m4/ax_append_link_flags.m4)
- [m4/ax_boost_asio.m4](m4/ax_boost_asio.m4)
- [m4/ax_boost_base.m4](m4/ax_boost_base.m4)
- [m4/ax_boost_regex.m4](m4/ax_boost_regex.m4)
- [m4/ax_check_compile_flag.m4](m4/ax_check_compile_flag.m4)
- [m4/ax_check_link_flag.m4](m4/ax_check_link_flag.m4)
- [m4/ax_require_defined.m4](m4/ax_require_defined.m4)
- [riscv-disasm.pc.in](riscv-disasm.pc.in)
- [riscv-fesvr.pc.in](riscv-fesvr.pc.in)
- [riscv-riscv.pc.in](riscv-riscv.pc.in)
- [riscv/riscv.ac](riscv/riscv.ac)
- [scripts/config.guess](scripts/config.guess)
- [scripts/config.sub](scripts/config.sub)
- [spike_main/spike_main.mk.in](spike_main/spike_main.mk.in)

</details>



This page documents the Modular C++ Build System (MCPPBS) used by Spike, including the `configure` script options, `Makefile` structure, subproject template system (`.mk.in`/`.ac`), autoconf M4 macros, scripts helpers, compiler flags, dependency tracking, pkg-config files, and the build/test/install workflow. Understanding the build system is essential for developers who need to modify Spike's build configuration or integrate it into larger systems.

## Prerequisites

Before building Spike, you need to ensure the following dependencies are installed on your system:

| Dependency | Required Version | Purpose |
|------------|------------------|---------|
| C++ Compiler | C++20 compatible | For compiling the source code [Makefile.in:97]() |
| Boost | ≥ 1.53 | Required for ASIO, Regex [configure.ac:101-103]() |
| Device Tree Compiler | any | Required for device tree processing [configure.ac:63-65]() |
| GNU Make | any | Build system [Makefile.in:1-3]() |
| Autoconf | any | For generating the build system [configure:3]() |
| libpthread | any | For threading support [configure.ac:98-99]() |

Sources: [configure.ac:40-65](), [configure.ac:98-103](), [Makefile.in:97](), [configure:3]()

## Build System Architecture

Spike uses the Modular C++ Build System (MCPPBS), a custom build framework based on GNU Autoconf and Make. The system uses template files processed by the `configure` script to generate platform-specific `Makefile` configurations.

```mermaid
graph TB
    subgraph TemplateFiles ["Configuration Templates"]
        ConfigureAC["configure.ac<br/>line 112: MCPPBS_SUBPROJECTS<br/>line 129-133: AC_CONFIG_FILES"]
        RiscvAC["riscv/riscv.ac<br/>line 7: AC_SEARCH_LIBS<br/>line 12: AC_ARG_ENABLE"]
        MakefileIn["Makefile.in<br/>line 196: subproject_template<br/>line 172: reverse_list"]
        ConfigHIn["config.h.in<br/>line 34: #undef HAVE_INT128<br/>line 31: #undef HAVE_DLOPEN"]
        SubprojMkIn["fesvr/fesvr.mk.in<br/>disasm/disasm.mk.in<br/>Variables: *_srcs, *_install_hdrs"]
    end
    
    subgraph Generation ["Generation Phase (Developer)"]
        Autoconf["autoconf<br/>Reads: configure.ac<br/>Generates: configure"]
        Autoheader["autoheader<br/>Reads: configure.ac<br/>Generates: config.h.in"]
    end
    
    subgraph Configuration ["Configuration Phase (User)"]
        ConfigureRun["./configure [options]<br/>Sets: ac_subst_vars"]
        FeatureDetect["Feature Detection<br/>AC_CHECK_TYPE(__int128_t)<br/>AC_PROG_CC, AC_PROG_CXX<br/>AC_SEARCH_LIBS(dlopen)"]
        SubstEngine["AC_SUBST Engine<br/>Replaces @VAR@ in *.in files<br/>Outputs: Makefile, *.mk, config.h"]
    end
    
    subgraph Artifacts ["Generated Build Files"]
        Makefile["Makefile<br/>line 35: project_name=spike<br/>line 69: sprojs_enabled<br/>line 347: $(foreach sproj,...)"]
        ConfigH["config.h<br/>#define HAVE_INT128 1<br/>#define TARGET_ARCH 'riscv64-unknown-elf'"]
        SubprojMk["fesvr.mk, riscv.mk, disasm.mk<br/>Defines: fesvr_srcs, riscv_srcs"]
        PkgConfig["riscv-fesvr.pc<br/>riscv-riscv.pc<br/>riscv-disasm.pc"]
    end
    
    ConfigureAC -->|"input to"| Autoconf
    ConfigureAC -->|"input to"| Autoheader
    Autoconf -->|"generates"| ConfigureRun
    Autoheader -->|"generates"| ConfigHIn
    
    ConfigureRun -->|"runs"| FeatureDetect
    FeatureDetect -->|"populates"| SubstEngine
    
    MakefileIn -->|"template for"| SubstEngine
    ConfigHIn -->|"template for"| SubstEngine
    SubprojMkIn -->|"template for"| SubstEngine
    RiscvAC -->|"included by"| ConfigureRun
    
    SubstEngine -->|"@VAR@ -> value"| Makefile
    SubstEngine -->|"@VAR@ -> value"| ConfigH
    SubstEngine -->|"@VAR@ -> value"| SubprojMk
    SubstEngine -->|"@VAR@ -> value"| PkgConfig
```

The configuration system uses GNU Autoconf's template processing: the `configure` script (generated by `autoconf` from [configure.ac:1-134]()) performs platform-specific feature detection using macros like `AC_CHECK_TYPE` [configure.ac:82](), `AC_PROG_CC` [configure.ac:59](), and `AC_SEARCH_LIBS` [riscv/riscv.ac:7](). Detected features populate substitution variables. For example, `@HAVE_INT128@` in [Makefile.in:39]() becomes `yes` or empty, while `@subprojects_enabled@` in [Makefile.in:70]() becomes the space-separated list from `MCPPBS_SUBPROJECTS` at [configure.ac:112](). The substitution engine processes all `.in` files declared in `AC_CONFIG_FILES` at [configure.ac:130-133](), replacing `@VAR@` markers with detected values to generate the final build system. Helper scripts under `scripts/` (such as `config.guess`, `config.sub`, `vcs-version.sh`) support canonical system detection and version stamping [Makefile.in:43-53](), [scripts/config.guess:1-100]().

Sources: [Makefile.in:35-73](), [configure.ac:1-134](), [config.h.in:1-129](), [riscv/riscv.ac:1-15](), [scripts/config.guess:1-100]()

## Subproject System and Template Integration

Spike's build system divides the codebase into several subprojects, each with its own `.mk.in` template file that defines sources, dependencies, libraries, and installation targets. The `MCPPBS_SUBPROJECTS` macro in `configure.ac` declares the build order [configure.ac:112]().

```mermaid
graph BT
    fesvr["fesvr<br/>fesvr_srcs = elfloader.cc htif.cc ...<br/>fesvr_install_hdrs = byteorder.h htif.h ...<br/>fesvr_install_lib = yes"]
    
    riscv["riscv<br/>riscv_srcs = processor.cc mmu.cc ...<br/>riscv_subproject_deps = fesvr disasm softfloat fdt customext<br/>Builds: libriscv.a"]
    
    disasm["disasm<br/>disasm_srcs = disasm.cc isa_parser.cc regnames.cc<br/>disasm_install_lib = yes<br/>Builds: libdisasm.a"]
    
    softfloat["softfloat<br/>softfloat_install_lib = yes<br/>Builds: libsoftfloat.a"]
    
    customext["customext<br/>customext_install_lib = yes<br/>Builds: libcustomext.a"]
    
    fdt["fdt<br/>fdt_install_lib = yes<br/>Builds: libfdt.a"]
    
    spike_main["spike_main<br/>spike_main_subproject_deps = riscv fesvr<br/>Builds: spike executable"]
    
    spike_dasm["spike_dasm<br/>spike_dasm_subproject_deps = disasm<br/>Builds: spike-dasm executable"]
    
    spike_main -->|"spike_main_subproject_deps"| riscv
    spike_main -->|"spike_main_subproject_deps"| fesvr
    spike_dasm -->|"spike_dasm_subproject_deps"| disasm
    riscv -->|"riscv_subproject_deps"| fesvr
    riscv -->|"riscv_subproject_deps"| disasm
    riscv -->|"riscv_subproject_deps"| softfloat
    riscv -->|"riscv_subproject_deps"| fdt
    riscv -->|"riscv_subproject_deps"| customext
    customext -->|"customext_subproject_deps"| softfloat
```

Each subproject defines make variables in its `*.mk.in` template file, prefixed with the normalized subproject name (dashes replaced by underscores as per [Makefile.in:188-193]()):

| Variable Pattern | Description | Template Location | Make Rule |
|------------------|-------------|-------------------|-----------|
| `<sproj>_srcs` | C++ source files (`.cc`) | e.g., [fesvr/fesvr.mk.in:24-38]() | Compiled via rule at [Makefile.in:223-224]() |
| `<sproj>_install_hdrs` | Public headers | e.g., [fesvr/fesvr.mk.in:1-16]() | Installed via [Makefile.in:380-386]() |
| `<sproj>_install_lib` | Enable library install | e.g., `fesvr_install_lib = yes` at [fesvr/fesvr.mk.in:20]() | Adds to `install_libs` at [Makefile.in:338]() |
| `<sproj>_install_prog_srcs` | Program sources to install | e.g., [fesvr/fesvr.mk.in:40-41]() | Compiled at [Makefile.in:304]() |
| `<sproj>_subproject_deps` | Dependency list | e.g., [customext/customext.mk.in:1-5]() | Reversed at [Makefile.in:235]() for linking |

The `subproject_template` macro at [Makefile.in:196-343]() is instantiated for each enabled subproject via the loop at [Makefile.in:347-348]():
```make
$(foreach sproj,$(sprojs_enabled), \
  $(eval $(call subproject_template,$(sproj),$(subst -,_,$(sproj)))))
```

Sources: [configure.ac:112](), [Makefile.in:172-348](), [fesvr/fesvr.mk.in:1-41](), [disasm/disasm.mk.in:1-8](), [customext/customext.mk.in:1-11]()

## Autoconf M4 Macros and Configuration Scripts

The build system relies heavily on Autoconf M4 macro files located in `m4/` and `scripts/` to detect toolchains, compiler flags, and boost libraries.

- `m4/ax_require_defined.m4`, `m4/ax_append_flag.m4`, `m4/ax_check_compile_flag.m4`, `m4/ax_check_link_flag.m4`, `m4/ax_append_link_flags.m4`: Used in `configure.ac` to test compiler/linker flag validity and append them securely [configure.ac:46-50]().
- `m4/ax_boost_base.m4`, `m4/ax_boost_asio.m4`, `m4/ax_boost_regex.m4`: Detect Boost installation paths and components [configure.ac:51-53]().
- `scripts/`: Contains utility scripts like `config.guess`, `config.sub`, `vcs-version.sh`, and `mk-install-dirs.sh` [Makefile.in:37,141]().

Sources: [configure.ac:46-54](), [Makefile.in:37,141]()

## Configuration Options

The `configure` script accepts standard Autoconf options plus Spike-specific options for ISA and platform features.

### Standard Configuration Options

| Option | Description | Default | Config Variable |
|--------|-------------|---------|-----------------|
| `--prefix=<path>` | Installation base directory | `/usr/local` | `prefix` [Makefile.in:57]() |
| `CXXFLAGS=<flags>` | C++ compiler flags | `-std=c++2a` + defaults | `@CXXFLAGS@` [Makefile.in:101]() |

### Spike-Specific Options

| Option | Description | Default | Macro/Variable |
|--------|-------------|---------|----------------|
| `--with-target=<target>` | Default target architecture | `riscv64-unknown-elf` | `TARGET_ARCH` [riscv/riscv.ac:1-5]() |
| `--enable-dual-endian` | Enable runtime endianness switching | Disabled | `RISCV_ENABLE_DUAL_ENDIAN` [riscv/riscv.ac:12-15]() |

Sources: [configure.ac:59-62](), [riscv/riscv.ac:1-15](), [Makefile.in:56-64]()

## Feature Detection

The `configure` script performs platform-specific feature detection to enable conditional compilation and set preprocessor macros in `config.h`.

```mermaid
flowchart TD
    Start["configure execution"]
    
    subgraph CompilerChecks ["Compiler Checks"]
        CheckCC["AC_PROG_CC<br/>sets @CC@"]
        CheckCXX["AC_PROG_CXX<br/>sets @CXX@"]
        CheckDTC["AC_PATH_PROG(DTC, dtc)<br/>sets @DTC@"]
    end
    
    subgraph LibraryChecks ["Library Checks"]
        CheckBoost["AX_BOOST_BASE([1.53])<br/>sets BOOST_CPPFLAGS"]
        CheckPthread["AC_CHECK_LIB(pthread)<br/>required"]
        CheckDlopen["AC_SEARCH_LIBS(dlopen)<br/>sets HAVE_DLOPEN"]
    end
    
    subgraph TypeChecks ["Type Checks"]
        CheckInt128["AC_CHECK_TYPE(__int128_t)<br/>sets HAVE_INT128"]
        CheckBigEndian["AC_C_BIGENDIAN<br/>sets WORDS_BIGENDIAN"]
    end
    
    Start --> CheckCC
    Start --> CheckCXX
    Start --> CheckDTC
    Start --> CheckBoost
    Start --> CheckInt128
    
    CheckInt128 --> ConfigH["config.h"]
    CheckDlopen --> ConfigH
    CheckBigEndian --> ConfigH
```

### Key Feature Macros

| Macro | Detection Method | Purpose |
|-------|------------------|---------|
| `HAVE_INT128` | `AC_CHECK_TYPE(__int128_t)` | Enables 128-bit integer operations [fesvr/byteorder.h:18-23]() |
| `HAVE_DLOPEN` | `AC_SEARCH_LIBS(dlopen)` | Enables dynamic library loading [riscv/riscv.ac:7-10]() |
| `WORDS_BIGENDIAN` | `AC_C_BIGENDIAN` | Detects host byte order [configure.ac:67]() |

Sources: [configure.ac:56-92](), [riscv/riscv.ac:7-10](), [config.h.in:31-34](), [fesvr/byteorder.h:18-25]()

## Compilation Process and Dependency Tracking

The build system uses a template-based approach to compile each subproject. The `subproject_template` macro in `Makefile.in` generates rules for compiling sources, building libraries, and linking executables.

### Compiler Flags Precedence

The build system combines compiler flags from multiple sources with specific precedence (lowest to highest) [Makefile.in:83-94]():

1. **Default flags** (`default-CXXFLAGS`) [Makefile.in:96-97]():
   - `-DPREFIX=\"$(prefix)\"`
   - `-Wall -Wno-nonportable-include-path`
   - `-g -O2 -fPIC -std=c++2a`
2. **Configure-time flags** (`mcppbs-CXXFLAGS`): Set via `./configure CXXFLAGS=...` [Makefile.in:100-101]().
3. **Make-time flags** (`CXXFLAGS`): Highest precedence [Makefile.in:109-110]().

The effective compilation command `COMPILE` at [Makefile.in:114]() is:
`$(CXX) -MMD -MP $(all-cxx-flags) $(sprojs_include) @BOOST_CPPFLAGS@`

### Dependency Tracking

The `-MMD -MP` compiler flags generate GNU Make dependency files (`.d`) automatically during compilation [Makefile.in:114](). These files track header dependencies so that incremental builds correctly recompile modified translation units without requiring a full clean.

### Precompiled Headers

When `HAVE_CLANG_PCH=yes` (detected via [configure.ac:92]()), the build system enables precompiled header support to speed up compilation. If a subproject defines `<sproj>_precompiled_hdrs`, it generates a `.h.gch` file used during compilation [Makefile.in:221-224]().

Sources: [Makefile.in:83-127](), [Makefile.in:215-224](), [configure.ac:92]()

## Build, Test, and Install Workflow

The standard developer workflow involves generating the build system, configuring features, compiling, running tests, and installing:

### 1. Configure the Build
Generate the configure script and Makefile:
```bash
./configure --prefix=/path/to/install
```

### 2. Build
Compile the source code using parallel jobs:
```bash
make -j$(nproc)
```

### 3. Test
Run the unit test suite defined in [Makefile.in:149]():
```bash
make check
```

### 4. Install
Install Spike and its libraries/headers to the target prefix:
```bash
make install
```

Sources: [Makefile.in:9-15](), [Makefile.in:32](), [Makefile.in:149](), [Makefile.in:396-420]()

## Makefile Targets and Installation System

The build system provides both global and per-subproject targets.

| Target | Description |
|--------|-------------|
| `default` | Build all libraries and programs [Makefile.in:32]() |
| `check` | Build and run all unit tests [Makefile.in:10]() |
| `install` | Install headers, libraries, and executables [Makefile.in:11]() |
| `clean` | Remove all build artifacts [Makefile.in:12]() |
| `distclean` | Remove everything including configuration [Makefile.in:15]() |

Each subproject `<sproj>` also has `all-<sproj>`, `check-<sproj>`, and `clean-<sproj>` targets [Makefile.in:319-325]().

The installation system copies files to the specified prefix using the following structure:

- `$(prefix)/include/<sproj>/`: Public headers [Makefile.in:380-386]()
- `$(prefix)/lib/`: Static (`.a`) and shared (`.so`) libraries [Makefile.in:397-402]()
- `$(prefix)/bin/`: Executables like `spike` and `spike-dasm` [Makefile.in:404-409]()
- `$(prefix)/lib/pkgconfig/`: `.pc` files for `pkg-config` support [Makefile.in:411-416]()

The `LINK` command at [Makefile.in:127]() includes `-Wl,-rpath,$(install_libs_dir)` to ensure executables can find installed shared libraries at runtime.

Sources: [Makefile.in:9-15](), [Makefile.in:127](), [Makefile.in:319-327](), [Makefile.in:380-416](), [fesvr/fesvr.mk.in:1-22](), [riscv-disasm.pc.in:1-11]()

---

# Page: Continuous Integration and Testing

# Continuous Integration and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apt-packages.txt](.github/workflows/apt-packages.txt)
- [.github/workflows/brew-packages.txt](.github/workflows/brew-packages.txt)
- [.github/workflows/continuous-integration.yml](.github/workflows/continuous-integration.yml)
- [.github/workflows/debug-smoke.yml](.github/workflows/debug-smoke.yml)
- [.gitmodules](.gitmodules)
- [ci-tests/build-spike](ci-tests/build-spike)
- [ci-tests/custom-csr.cc](ci-tests/custom-csr.cc)
- [ci-tests/lrsc-reservation-set.S](ci-tests/lrsc-reservation-set.S)
- [ci-tests/mcontrol6-napot-maskmax.S](ci-tests/mcontrol6-napot-maskmax.S)
- [ci-tests/mnret-double-trap-rv32.cmd](ci-tests/mnret-double-trap-rv32.cmd)
- [ci-tests/mnret-double-trap.S](ci-tests/mnret-double-trap.S)
- [ci-tests/mnret-double-trap.cmd](ci-tests/mnret-double-trap.cmd)
- [ci-tests/run-snippy-test.sh](ci-tests/run-snippy-test.sh)
- [ci-tests/run-snippy-tests.sh](ci-tests/run-snippy-tests.sh)
- [ci-tests/test-customext.cc](ci-tests/test-customext.cc)
- [ci-tests/test-mcontrol6-napot-maskmax](ci-tests/test-mcontrol6-napot-maskmax)
- [ci-tests/test-mnret-double-trap](ci-tests/test-mnret-double-trap)
- [ci-tests/test-spike](ci-tests/test-spike)
- [ci-tests/testlib.cc](ci-tests/testlib.cc)
- [customext/cflush.cc](customext/cflush.cc)
- [customext/dummy_rocc.cc](customext/dummy_rocc.cc)
- [riscv/extension.cc](riscv/extension.cc)
- [riscv/extension.h](riscv/extension.h)
- [riscv/insns/mnret.h](riscv/insns/mnret.h)
- [riscv/rocc.cc](riscv/rocc.cc)
- [riscv/rocc.h](riscv/rocc.h)

</details>



The Spike simulator maintains a comprehensive validation infrastructure to ensure architectural correctness and build stability across different host environments (Ubuntu and macOS). The testing strategy combines static build checks, functional verification via the RISC-V Proxy Kernel (`pk`), randomized instruction stream testing using Snippy, custom extension and CSR validation, DTB discovery tests, and integration with the official RISC-V Architectural Test framework.

## CI Pipeline Architecture

Spike utilizes **GitHub Actions** to automate the build and test lifecycle. The pipeline is triggered on every push and pull request to the `master` branch [.github/workflows/continuous-integration.yml:9-15]().

### Workflow Definitions
1.  **Continuous Integration (`continuous-integration.yml`)**: Executes full build and functional tests across multiple commits on Ubuntu 24.04 and macOS 15 [.github/workflows/continuous-integration.yml:20-58]().
2.  **Debug Quick Test (`debug-smoke.yml`)**: Specifically validates the Debug Module and JTAG interface by integrating with `riscv-openocd` and `gdbserver.py` [.github/workflows/debug-smoke.yml:3-65]().

### Dependency Management
Host dependencies are managed via text-based package lists:
*   **Ubuntu**: Uses `.github/workflows/apt-packages.txt` (includes `device-tree-compiler`, `g++-riscv64-linux-gnu`) [.github/workflows/continuous-integration.yml:31]().
*   **macOS**: Uses `.github/workflows/brew-packages.txt` [.github/workflows/continuous-integration.yml:51]().

### Pipeline Data Flow
The following diagram illustrates how the CI scripts orchestrate the build and testing of Spike, mapping the natural language test stages to code execution scripts.

**CI Execution Flow**
```mermaid
graph TD
    subgraph "Host Environment"
        GH["GitHub Action Runner"]
        APT[".github/workflows/apt-packages.txt"]
    end

    subgraph "Build Phase (ci-tests/build-spike)"
        CONF["configure --prefix=$INSTALL"]
        MAKE["make -jN"]
        CHK["make check"]
    end

    subgraph "Test Phase (ci-tests/test-spike)"
        PK["Build riscv-pk"]
        SNIP["ci-tests/run-snippy-tests.sh"]
        FUNC["Functional Binaries (hello.c, vector-sum.c, atomics.c)"]
        LIB["Library Integration (ci-tests/test-customext.cc)"]
        DTB["DTB Discovery Tests (ci-tests/dtb-discovery/)"]
    end

    GH --> APT
    APT --> CONF
    CONF --> MAKE
    MAKE --> CHK
    CHK --> PK
    PK --> SNIP
    SNIP --> FUNC
    FUNC --> LIB
    LIB --> DTB
```
Sources: [.github/workflows/continuous-integration.yml:28-39](), [ci-tests/build-spike:14-23](), [ci-tests/test-spike:13-70]()

## Primary Test Scripts

The core of the testing logic resides in bash scripts located in `ci-tests/`.

### `build-spike`
This script handles the compilation of the simulator with strict compiler flags to ensure code quality [ci-tests/build-spike:1-23]().
*   **Compiler Flags**: Enforces strict warnings and error handling to maintain code health.
*   **Artifacts**: Installs the binary to a local `install/bin` directory and generates `install-hdrs-list.h` via `make install install-hdrs-list.h` to verify header completeness [ci-tests/build-spike:20]().

### `test-spike`
This script performs high-level functional validation [ci-tests/test-spike:1-135]():
1.  **Environment Setup**: Clones and builds the RISC-V Proxy Kernel (`riscv-pk`) using a cross-compiler (`riscv64-linux-gnu` or `riscv64-unknown-elf`) [ci-tests/test-spike:9-21]().
2.  **Functional Binaries**: Compiles several test programs (`hello.c`, `dummy-slliuw.c`, `customcsr.c`, `atomics.c`, `vector-sum.c`, reservation-set tests, trigger tests) [ci-tests/test-spike:27-57]().
3.  **Execution**: Runs the compiled programs on `spike` and verifies expected output strings (e.g., verifying vector sums, reservation set sizes with ZaNrs, and atomic execution counters) [ci-tests/test-spike:81-94]().
4.  **Library and Extension Verification**: Compiles external test files (`testlib.cc`, `test-customext.cc`, `custom-csr.cc`, `test-dcsr-cause.cc`, `test-debug-wfi.cc`, `test-resethaltreq-priority.cc`, `test-dret-pelp.cc`) against `libriscv` to ensure Spike functions correctly as an embeddable library and supports custom extensions and custom CSR plugins [ci-tests/test-spike:69-75,97-103]().

Sources: [ci-tests/build-spike:1-23](), [ci-tests/test-spike:1-135]()

## Custom Extension and Library Integration Tests

Spike tests its embedding API and plugin mechanisms (`extension_t`, `csr_t`, `sim_t`) through dedicated test suites in `ci-tests/`.

### Custom Extension Testing (`test-customext.cc`)
`test-customext.cc` defines dummy extensions that implement instruction decoding and behavior matching custom specifications, instantiates `sim_t`, and executes a compiled ELF binary [ci-tests/test-spike:98]().

**Custom Extension Code Entity Association**
```mermaid
graph LR
    subgraph "Test Driver Space"
        TC["ci-tests/test-customext.cc"]
        SIM["sim_t (riscv/sim.h)"]
    end

    subgraph "Extension Plugin Space"
        EXT["cflush_t (customext/cflush.cc)"]
        BASE["extension_t (riscv/extension.h)"]
        REG["REGISTER_EXTENSION"]
    end

    TC --> SIM
    SIM --> EXT
    EXT -. inherits .- BASE
    EXT --> REG
```
Sources: [ci-tests/test-spike:69-103](), [customext/cflush.cc:19-43](), [riscv/extension.h:11-35]()

### Custom CSR Testing (`custom-csr.cc`)
`custom-csr.cc` validates the integration of custom control and status registers via `csr_t`. It exposes custom CSRs to simulated harts, ensuring that guest code can interact with user-defined hardware states [ci-tests/test-spike:99]().

Sources: [ci-tests/test-spike:71,99]()

## Randomized Testing with Snippy

Spike uses **Snippy**, an LLVM-based randomized instruction generator, to stress-test the ISA implementation across various configurations [ci-tests/test-spike:59-65]().

### Snippy Test Flow
The testing is orchestrated by `ci-tests/run-snippy-tests.sh` and `ci-tests/run-snippy-test.sh`, which iterate through multiple RISC-V configurations [ci-tests/run-snippy-test.sh:1-42]().

1.  **Generation**: Generates a YAML configuration, excluding instructions that Snippy or the test environment cannot handle [ci-tests/run-snippy-test.sh:27]().
2.  **LLVM-Snippy**: Generates a temporary ELF and linker script [ci-tests/run-snippy-test.sh:28]().
3.  **Compilation**: The generated code is linked with boot code to create a standalone executable [ci-tests/run-snippy-test.sh:29]().
4.  **Simulation**: Spike executes the ELF with a timeout and logs commits/execution traces [ci-tests/run-snippy-test.sh:34-37]().

**Snippy Code Entity Association**
```mermaid
graph LR
    subgraph "Configuration Space"
        YAML["ci-tests/snippy-tests/*.yaml"]
        BOOT["boot-code.s"]
    end

    subgraph "Tooling Space"
        LS["llvm-snippy"]
        GCC["riscv64-linux-gnu-gcc"]
        SPK["spike -l --isa $ARCH"]
    end

    YAML --> LS
    LS --> GCC
    BOOT --> GCC
    GCC --> SPK
```
Sources: [ci-tests/test-spike:59-65](), [ci-tests/run-snippy-test.sh:1-42]()

## Architectural Test Framework Integration

Spike serves as a reference model for the official `riscv-arch-test` suite. The `arch_test_target/spike/` directory provides the necessary shims.

### Target Configuration
*   **Makefile.include**: Defines target configurations and flags to filter which tests are run.
*   **Model Macros**: `model_test.h` defines the hardware abstraction layer required by tests, including halting mechanisms, interrupt setting, and signature output regions.

Sources: [ci-tests/test-spike:35-36]()

## DTB Discovery Tests

Spike includes tests to verify its ability to discover and interact with devices defined in a Device Tree Blob (DTB) [ci-tests/test-spike:105-118]().

*   **Test Driver**: `test-dtb-discovery.cc` is compiled against `libriscv` and sample device implementations like `led-device.cc` [ci-tests/test-spike:106]().
*   **Process**:
    1.  Source Device Tree files (`.dts`) located in `ci-tests/dtb-discovery/dts-samples/` are compiled into `.dtb` format using `dtc` [ci-tests/test-spike:108-116]().
    2.  The test driver loads the DTB alongside a test binary and verifies that the simulator correctly identifies mapped devices and properties [ci-tests/test-spike:117]().

Sources: [ci-tests/test-spike:105-118]()

---

# Page: RISC-V Architectural Test Target

# RISC-V Architectural Test Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch_test_target/spike/Makefile.include](arch_test_target/spike/Makefile.include)
- [arch_test_target/spike/README.md](arch_test_target/spike/README.md)
- [arch_test_target/spike/device/Makefile_common.inc](arch_test_target/spike/device/Makefile_common.inc)
- [arch_test_target/spike/device/rv32e_unratified/C/Makefile.include](arch_test_target/spike/device/rv32e_unratified/C/Makefile.include)
- [arch_test_target/spike/device/rv32e_unratified/E/Makefile.include](arch_test_target/spike/device/rv32e_unratified/E/Makefile.include)
- [arch_test_target/spike/device/rv32e_unratified/M/Makefile.include](arch_test_target/spike/device/rv32e_unratified/M/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/C/Makefile.include](arch_test_target/spike/device/rv32i_m/C/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/F/Makefile.include](arch_test_target/spike/device/rv32i_m/F/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/I/Makefile.include](arch_test_target/spike/device/rv32i_m/I/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/M/Makefile.include](arch_test_target/spike/device/rv32i_m/M/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/Zifencei/Makefile.include](arch_test_target/spike/device/rv32i_m/Zifencei/Makefile.include)
- [arch_test_target/spike/device/rv32i_m/privilege/Makefile.include](arch_test_target/spike/device/rv32i_m/privilege/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/C/Makefile.include](arch_test_target/spike/device/rv64i_m/C/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/D/Makefile.include](arch_test_target/spike/device/rv64i_m/D/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/I/Makefile.include](arch_test_target/spike/device/rv64i_m/I/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/M/Makefile.include](arch_test_target/spike/device/rv64i_m/M/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/Zifencei/Makefile.include](arch_test_target/spike/device/rv64i_m/Zifencei/Makefile.include)
- [arch_test_target/spike/device/rv64i_m/privilege/Makefile.include](arch_test_target/spike/device/rv64i_m/privilege/Makefile.include)
- [arch_test_target/spike/model_test.h](arch_test_target/spike/model_test.h)

</details>



## Purpose and Scope

This section details the integration of Spike as an architectural test target for the `riscv-arch-test` framework (`arch_test_target/spike/README.md:1-3`()). Spike serves as a golden model for validating RISC-V processor implementations against the official ISA specifications. The integration consists of target-specific compliance header macros (`arch_test_target/spike/model_test.h:1-101`()), device-specific `Makefile.include` build rules per ISA extension (`arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-8`()), and command-line interfaces for generating test signatures.

Sources: `arch_test_target/spike/README.md:1-3`(), `arch_test_target/spike/model_test.h:1-101`(), `arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-8`()

---

## Target Integration Architecture

The `riscv-arch-test` framework requires a target directory (`TARGETDIR`) containing initialization macros, trap/halt handlers, and execution commands. Spike provides these collaterals under `arch_test_target/spike/` (`arch_test_target/spike/README.md:13-16`()). 

During test execution, the framework invokes make targets that compile assembly tests against `model_test.h` and execute them via the `spike` simulator binary using extension-specific arguments defined in `Makefile.include` files (`arch_test_target/spike/README.md:36-40`()).

```mermaid
graph TD
    A["riscv-arch-test"] --> B["arch_test_target/spike/Makefile.include"]
    B --> C["arch_test_target/spike/device/Makefile_common.inc"]
    C --> D["spike"]
    E["arch_test_target/spike/model_test.h"] --> F["Test Assembly Compilation"]
    F --> D
    D --> G["Test Signature Output (.signature.output)"]

    subgraph CodeEntitySpace
        B
        C
        E
        D["spike (sim_t)"]
    end
```
*Figure 1: Architectural test execution flow bridging test framework targets to Spike code entities.*

Sources: `arch_test_target/spike/README.md:13-40`(), `arch_test_target/spike/model_test.h:1-101`(), `arch_test_target/spike/device/Makefile_common.inc:1-1`()

---

## Model Test Macros (`model_test.h`)

The `arch_test_target/spike/model_test.h` header defines preprocessor macros required by architectural compliance tests to set up data sections, handle boot/halt sequences, and configure interrupt controllers (`arch_test_target/spike/model_test.h:1-101`()).

### Alignment and Data Sections
Depending on whether `XLEN` is 32 or 64, address alignment is set (`arch_test_target/spike/model_test.h:4-8`()). The `RVMODEL_DATA_SECTION` macro defines the `tohost` and `fromhost` communication symbols, along with `begin_regstate` and `end_regstate` tracking structures (`arch_test_target/spike/model_test.h:10-18`()).

```c
#define RVMODEL_DATA_SECTION \
        .pushsection .tohost,"aw",@progbits;                            \
        .align 8; .global tohost; tohost: .dword 0;                     \
        .align 8; .global fromhost; fromhost: .dword 0;                 \
        .popsection;                                                    \
        .align 8; .global begin_regstate; begin_regstate:               \
        .word 128;                                                      \
        .align 8; .global end_regstate; end_regstate:                   \
        .word 4;
```
*(Cited from `arch_test_target/spike/model_test.h:10-18`())*

### Test Halt and Termination
The `RVMODEL_HALT` macro writes a completion code to `tohost` and enters an infinite self-loop to terminate simulation (`arch_test_target/spike/model_test.h:21-26`()).

```c
#define RVMODEL_HALT                                              \
  addi x1, x1, 4; \
  li x1, 1;                                                                   \
  write_tohost:                                                               \
    sw x1, tohost, t1;                                                        \
  self_loop:  j self_loop;
```
*(Cited from `arch_test_target/spike/model_test.h:21-26`())*

### Signature Boundaries
Signatures are bounded by `RVMODEL_DATA_BEGIN` and `RVMODEL_DATA_END`, marking the start and end of regions dumped to signature files (`arch_test_target/spike/model_test.h:31-38`()).

```c
#define RVMODEL_DATA_BEGIN                                              \
  .align 4; .global begin_signature; begin_signature:

#define RVMODEL_DATA_END                                                      \
  .align 4; .global end_signature; end_signature:  \
  RVMODEL_DATA_SECTION
```
*(Cited from `arch_test_target/spike/model_test.h:31-38`())*

### Interrupt Controller Setup
`model_test.h` provides helper macros for machine-mode software and timer interrupts using standard CLINT base addresses (`arch_test_target/spike/model_test.h:52-96`()):
- `RVMODEL_SET_MSW_INT` / `RVMODEL_CLEAR_MSW_INT`: Control software interrupts via `MSIP` (`arch_test_target/spike/model_test.h:68-78`()).
- `RVMODEL_SET_MTIMER_INT` / `RVMODEL_CLEAR_MTIMER_INT`: Configure timer comparison registers `MTIMECMP` (`arch_test_target/spike/model_test.h:79-96`()).

Sources: `arch_test_target/spike/model_test.h:1-101`()

---

## Device Makefile Include Files

Each extension and device target provides a `Makefile.include` file that configures the ISA string, signature file paths, and invocation parameters passed to Spike (`arch_test_target/spike/README.md:18-24`()).

### Extension-Specific Configurations

| Target Extension / Path | ISA String | Signature Granularity | Cited Source File |
| :--- | :--- | :--- | :--- |
| `rv32e_unratified/M` | `rv32em` | 4 bytes | `arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:2-4`() |
| `rv32e_unratified/E` | `rv32e` | 4 bytes | `arch_test_target/spike/device/rv32e_unratified/E/Makefile.include:2-4`() |
| `rv32e_unratified/C` | `rv32ec` | 4 bytes | `arch_test_target/spike/device/rv32e_unratified/C/Makefile.include:2-4`() |
| `rv32i_m/F` | `rv32if` | 4 bytes | `arch_test_target/spike/device/rv32i_m/F/Makefile.include:2-4`() |
| `rv64i_m/D` | `rv64ifd` | 4 bytes | `arch_test_target/spike/device/rv64i_m/D/Makefile.include:2-4`() |
| `rv32i_m/Zifencei` | `rv32i` | 4 bytes | `arch_test_target/spike/device/rv32i_m/Zifencei/Makefile.include:2-4`() |

### Example `Makefile.include` Structure
A typical device makefile includes common definitions and invokes `spike` with command-line switches specifying the ISA and signature output (`arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-4`()):

```make
include $(TARGETDIR)/spike/device/Makefile_common.inc
RUN_CMD = $(TARGET_SIM) $(TARGET_FLAGS) --isa=rv32em \
        +signature=$(*).signature.output +signature-granularity=4\
        $< 

RUN_TARGET=\
	$(RUN_CMD)
```
*(Cited from `arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-8`())*

Sources: `arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-8`(), `arch_test_target/spike/device/rv32e_unratified/E/Makefile.include:1-7`(), `arch_test_target/spike/device/rv32e_unratified/C/Makefile.include:1-7`(), `arch_test_target/spike/device/rv32i_m/F/Makefile.include:1-7`(), `arch_test_target/spike/device/rv64i_m/D/Makefile.include:1-8`(), `arch_test_target/spike/device/rv32i_m/Zifencei/Makefile.include:1-7`()

---

## Signature Production and Data Flow

Test signatures are generated by accumulating results within the designated signature memory region (`begin_signature` to `end_signature`) defined in `model_test.h` (`arch_test_target/spike/model_test.h:31-36`()). 

```mermaid
graph TD
    A["Test Execution"] --> B["Memory Region begin_signature to end_signature"]
    B --> C["Spike Simulation Loop"]
    C --> D["+signature=file.output Command Line Flag"]
    D --> E["Signature Dumper"]
    E --> F["Test Result File (.signature.output)"]

    subgraph CodeEntitySpace
        C["sim_t::run()"]
        D["spike CLI parser"]
        E["htif_t / memory dump"]
    end
```
*Figure 2: Data flow for test signature extraction and file generation.*

When running tests, Spike captures writes to the signature memory range or uses explicit HTIF/tohost interface triggers, dumping the contents to the file specified by the `+signature=` command-line argument (`arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:2-3`()). The granularity is controlled via `+signature-granularity=` (`arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:3`()).

Sources: `arch_test_target/spike/README.md:18-24`(), `arch_test_target/spike/model_test.h:31-36`(), `arch_test_target/spike/device/rv32e_unratified/M/Makefile.include:1-8`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [fesvr/device.cc](fesvr/device.cc)
- [fesvr/device.h](fesvr/device.h)
- [fesvr/elf.h](fesvr/elf.h)
- [fesvr/elf2hex.cc](fesvr/elf2hex.cc)
- [fesvr/elfloader.cc](fesvr/elfloader.cc)
- [fesvr/elfloader.h](fesvr/elfloader.h)
- [fesvr/fesvr.ac](fesvr/fesvr.ac)
- [fesvr/htif.cc](fesvr/htif.cc)
- [fesvr/htif.h](fesvr/htif.h)
- [fesvr/htif_pthread.h](fesvr/htif_pthread.h)
- [fesvr/memif.cc](fesvr/memif.cc)
- [fesvr/memif.h](fesvr/memif.h)
- [fesvr/option_parser.h](fesvr/option_parser.h)
- [fesvr/rfb.cc](fesvr/rfb.cc)
- [fesvr/rfb.h](fesvr/rfb.h)
- [fesvr/syscall.cc](fesvr/syscall.cc)
- [fesvr/syscall.h](fesvr/syscall.h)
- [fesvr/tsi.h](fesvr/tsi.h)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)
- [riscv/rom.cc](riscv/rom.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

This page defines codebase-specific terms, abbreviations, and domain concepts used within the Spike RISC-V ISA simulator (`riscv-isa-sim`). It serves as a comprehensive technical reference for onboarding engineers to understand the mapping between RISC-V architectural specifications and their concrete C++ implementations in the source tree.

Sources: [riscv/processor.h:234-235]()

## Core Simulation Entities

### Hart (Hardware Thread)
In Spike, a RISC-V hart is represented by the `processor_t` class [riscv/processor.h:234-235](). Each instance manages its own architectural state, execution state machine, MMU, and vector/cryptographic units.

*   **Implementation**: `processor_t` defined in [riscv/processor.h:234-235]().
*   **State Management**: The architectural register file and control registers are encapsulated in `state_t` [riscv/processor.h:79-80]().
*   **Initialization**: Harts are instantiated during simulation setup within `sim_t` [riscv/sim.cc:107-112]().

Sources: [riscv/processor.h:79-235](), [riscv/sim.cc:107-112]()

### Simulation Orchestrator
The `sim_t` class manages the overall simulation environment, including multi-hart scheduling, memory maps, system buses, and host-target interfaces.

*   **Implementation**: Managed via `sim_t` [spike_main/spike.cc:4-5]() (and instantiated in [riscv/sim.cc:44-54]()).
*   **Main Loop**: Simulation execution progresses by coordinating cycles across harts [riscv/execute.cc:206-207]().

Sources: [riscv/sim.cc:44-54](), [riscv/execute.cc:206-207](), [spike_main/spike.cc:4-5]()

### MMU (Memory Management Unit)
The `mmu_t` class handles virtual-to-physical address translation, software TLB management, Physical Memory Protection (PMP) checks, and instruction caching.

*   **Implementation**: `mmu_t` defined in [riscv/mmu.h:101-102]().
*   **Translation & Cache**: Translates virtual addresses via page table walks and caches lookup results in software TLBs (`tlb_insn`, `tlb_load`, `tlb_store`) [riscv/mmu.cc:61-66]().

Sources: [riscv/mmu.h:101-102](), [riscv/mmu.cc:61-66]()

## Code Entity Mapping

The following diagram bridges the gap between high-level architectural terms and their precise C++ classes and structures in the codebase.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RISC-V Hart"]
        B["Physical Memory"]
        C["Address Translation"]
        D["Control Status Regs"]
        E["Peripheral Device"]
    end

    subgraph "CodeEntitySpace"
        A1["processor_t"]
        B1["mem_t"]
        C1["mmu_t"]
        D1["csr_t"]
        E1["abstract_device_t"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|owns| C1
    A1 -->|contains| D1
    B1 --|> E1
```
Sources: [riscv/processor.h:234-257](), [riscv/mmu.h:101-103](), [riscv/csrs.h:29-32]()

## Architectural Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CSR** | Control and Status Register. Implemented via an extensible class hierarchy supporting customized behaviors (read-only, counters, proxying). | [riscv/csrs.h:29-32]() |
| **HTIF** | Host-Target Interface. The communication channel enabling Spike to interact with the host environment (e.g., system call proxying). | [fesvr/htif.h:1-30]() |
| **PMP** | Physical Memory Protection. Hardware logic restricting memory access based on privilege mode and configurable address ranges. | [riscv/csrs.h:97-142]() |
| **Privilege Mode** | The current operating mode of the hart (Machine, Supervisor, User). Tracked in `state.prv`. | [riscv/processor.h:91-91]() |
| **Trap** | An exceptional transfer of control. Represented by the `trap_t` class hierarchy covering exceptions and interrupts. | [riscv/trap.h:1-25]() |
| **XLEN** | The width of an integer register in bits (32 or 64). | [riscv/processor.h:258-258]() |

Sources: [riscv/csrs.h:29-142](), [fesvr/htif.h:1-30](), [riscv/processor.h:91-258](), [riscv/trap.h:1-25]()

## Data Flow: Instruction Execution

Instruction execution proceeds through fetching from the MMU, decoding into an instruction descriptor, and executing against the hart state.

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant P as processor_t
    participant M as mmu_t
    participant D as decode.h
    participant I as Instruction Function

    P->>P: step(n)
    loop n times
        P->>M: fetch_insn(pc)
        M-->>P: insn_t (bits)
        P->>P: opcode_map lookup
        P->>I: execute_insn_fast/logged
        I->>P: update state (XPR, CSRs)
        I-->>P: next_pc
        P->>P: state.pc = next_pc
    end
```
Sources: [riscv/execute.cc:161-240](), [riscv/mmu.h:111-121](), [riscv/processor.h:35-63]()

## Domain Jargon

### Commit Log
A debugging mechanism that records every register write and memory transaction performed by an instruction when enabled via `--log-commits`.
*   **Data Structures**: `commit_log_reg_t` and `commit_log_mem_t` [riscv/processor.h:73-76]().
*   **Logging Logic**: Implemented in `commit_log_print_insn` [riscv/execute.cc:62-151]().

Sources: [riscv/processor.h:73-76](), [riscv/execute.cc:62-151]()

### Slow Path vs. Fast Path
*   **Fast Path**: Optimized instruction execution path used when no debugging features, triggers, or logging are active [riscv/execute.cc:161-163]().
*   **Slow Path**: Execution path invoked when features like single-stepping, breakpoints, debugging mode, or interrupt checks are enabled [riscv/execute.cc:199-203]().

Sources: [riscv/execute.cc:161-203]()

### Trigger Module
Spike's implementation of hardware breakpoints and watchpoints adhering to the RISC-V Debug Specification.
*   **Class**: `triggers::module_t` (aliased as `TM` inside `processor_t`) [riscv/processor.h:43-46]().
*   **Matching**: `detect_memory_access_match` evaluates whether memory operations hit a configured trigger [riscv/triggers.cc:210-222]().

Sources: [riscv/processor.h:43-46](), [riscv/triggers.cc:210-222]()

### Virtualization (H-Extension)
Support for hypervisor mode and guest operating systems.
*   **State**: Tracked via `state.v` (virtualization mode bit) and `state.prv` [riscv/processor.h:91-95]().
*   **Virtualized CSRs**: The `virtualized_csr_t` class dynamically routes reads/writes between original and virtualized CSR copies [riscv/csrs.h:189-200]().

Sources: [riscv/processor.h:91-95](), [riscv/csrs.h:189-200]()