<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 1 Overview · fetched 2026-11-19 -->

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

