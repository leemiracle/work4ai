<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 5 Debug Infrastructure · fetched 2026-11-19 -->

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

