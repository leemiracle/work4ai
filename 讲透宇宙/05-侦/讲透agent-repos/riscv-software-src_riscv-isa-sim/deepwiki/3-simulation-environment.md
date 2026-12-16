<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 3 Simulation Environment · fetched 2026-11-19 -->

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

