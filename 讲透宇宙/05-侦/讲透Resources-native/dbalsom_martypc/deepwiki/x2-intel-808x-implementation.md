<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · extra page Intel 808x Implementation · fetched 2026-11-16 -->

# Intel 808x Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs](crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs)
- [crates/lib/frontend/marty_egui_common/src/lib.rs](crates/lib/frontend/marty_egui_common/src/lib.rs)
- [crates/marty_core/src/cpu_808x/biu.rs](crates/marty_core/src/cpu_808x/biu.rs)
- [crates/marty_core/src/cpu_808x/cycle.rs](crates/marty_core/src/cpu_808x/cycle.rs)
- [crates/marty_core/src/cpu_808x/logging.rs](crates/marty_core/src/cpu_808x/logging.rs)
- [crates/marty_core/src/cpu_808x/mod.rs](crates/marty_core/src/cpu_808x/mod.rs)
- [crates/marty_core/src/cpu_common/mod.rs](crates/marty_core/src/cpu_common/mod.rs)
- [crates/marty_core/src/cpu_vx0/addressing.rs](crates/marty_core/src/cpu_vx0/addressing.rs)
- [crates/marty_core/src/cpu_vx0/cpu.rs](crates/marty_core/src/cpu_vx0/cpu.rs)
- [crates/marty_core/src/cpu_vx0/cycle.rs](crates/marty_core/src/cpu_vx0/cycle.rs)
- [crates/marty_core/src/cpu_vx0/decode_8080.rs](crates/marty_core/src/cpu_vx0/decode_8080.rs)
- [crates/marty_core/src/cpu_vx0/emulation_mode.rs](crates/marty_core/src/cpu_vx0/emulation_mode.rs)
- [crates/marty_core/src/cpu_vx0/execute_8080.rs](crates/marty_core/src/cpu_vx0/execute_8080.rs)
- [crates/marty_core/src/cpu_vx0/execute_extended.rs](crates/marty_core/src/cpu_vx0/execute_extended.rs)
- [crates/marty_core/src/cpu_vx0/mod.rs](crates/marty_core/src/cpu_vx0/mod.rs)

</details>



## Purpose and Scope

This page covers the cycle-accurate emulation of the Intel 8088 and 8086 CPUs implemented in the `cpu_808x` module within `marty_core`. It details the dual EU/BIU architecture, T-state bus cycle model, address cycle pipeline, instruction prefetch queue mechanics, microcode execution model, and the cycle-level trace logging system.

For the common `Cpu` trait and multi-CPU dispatch model, see [3.1](). For the NEC V20/V30 implementation (which shares structural similarities), see [3.1.2](). For the CPU validation and fuzzing infrastructure, see [3.1.3]().

---

## Supported CPU Subtypes

The `Intel808x` struct implements three CPU subtypes, selected at construction time via the `CpuSubType` enum and `CpuType` discriminant.

| `CpuSubType` | Queue Size | Fetch Width | Bus Width |
|---|---|---|---|
| `Intel8088` | 4 bytes | Byte | Byte |
| `Harris80C88` | 4 bytes | Byte | Byte |
| `Intel8086` | 6 bytes | Word | Word |

The Harris 80C88 is treated identically to the Intel 8088 from a bus and queue perspective.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:806-823]()

---

## Module Structure

The `cpu_808x` crate module is split into focused submodules. Each submodule owns a distinct part of the CPU's behavior.

**Diagram: cpu_808x Module Structure**
```mermaid
graph TD
    mod["cpu_808x/mod.rs\n(Intel808x struct, TaCycle,\nTCycle, BusStatus, I8288)"]
    biu["biu.rs\n(BusInterface Unit logic:\nbiu_queue_read, biu_fetch_start,\nbiu_make_fetch_decision,\nbiu_queue_flush, biu_fetch_suspend)"]
    cycle["cycle.rs\n(cycle_i: T-state machine,\ntick_dma, biu_bus_end)"]
    decode["decode.rs\n(Instruction decode table)"]
    execute["execute.rs / execute_fn.rs\n(Instruction execution)"]
    microcode["microcode.rs\n(MC_* constants, microcode table)"]
    logging["logging.rs\n(cycle_state_string,\ncycle_state_tokens,\npush_analyzer_entry)"]
    queue["queue.rs\n(InstructionQueue: push8, push16,\npop, flush, has_room_for_fetch)"]
    interrupt["interrupt.rs"]
    alu["alu.rs / bcd.rs / muldiv.rs"]
    step["step.rs\n(step, step_finish)"]
    fuzzer["fuzzer.rs\n(randomize_regs, randomize_mem)"]

    mod --> biu
    mod --> cycle
    mod --> decode
    mod --> execute
    mod --> microcode
    mod --> logging
    mod --> queue
    mod --> interrupt
    mod --> alu
    mod --> step
    mod --> fuzzer
```

Sources: [crates/marty_core/src/cpu_808x/mod.rs:55-79]()

---

## The `Intel808x` Struct

The `Intel808x` struct holds the complete emulated CPU state. Key fields are grouped below.

### Registers

| Field | Type | Description |
|---|---|---|
| `a`, `b`, `c`, `d` | `GeneralRegister` | AX/BX/CX/DX as unions of `u16` / two `u8` halves |
| `sp`, `bp`, `si`, `di` | `u16` | Pointer and index registers |
| `cs`, `ds`, `ss`, `es` | `u16` | Segment registers |
| `pc` | `u16` | Program Counter — points to the **next byte to be fetched** (not the currently-executing instruction) |
| `flags` | `u16` | CPU flags register |
| `mc_pc` | `u16` | Microcode Program Counter |

`IP` is not a physical register. It is computed on demand by `ip()` as `pc - queue.len_p()`, accounting for bytes in the prefetch queue that have been fetched but not yet consumed.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:462-654](), [crates/marty_core/src/cpu_808x/mod.rs:1042-1047]()

### General Register Union

`GeneralRegister` is a `#[repr(C)]` union of a `u16` word and a `GeneralRegisterBytes` struct with `l` and `h` byte fields. This avoids shifts and masks for byte-register access.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:196-264]()

### Bus and Cycle State

| Field | Type | Description |
|---|---|---|
| `t_cycle` | `TCycle` | Current T-state within a bus cycle |
| `ta_cycle` | `TaCycle` | Current address pipeline cycle |
| `bus_status` | `BusStatus` | Bus status for current cycle (valid T1–T2) |
| `bus_status_latch` | `BusStatus` | Latched bus status (valid T1–T4) |
| `pl_status` | `BusStatus` | Pipelined (upcoming) bus status |
| `fetch_state` | `FetchState` | Current prefetch state |
| `bus_pending` | `BusPendingType` | Whether the EU has claimed the bus |
| `queue` | `InstructionQueue` | The instruction prefetch queue |
| `bus_width` | `BusWidth` | Byte (8088) or Word (8086) |
| `i8288` | `I8288` | Emulated Intel 8288 Bus Controller signal state |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:503-530]()

---

## EU and BIU Architecture

The 808x family splits CPU functionality between two logical units:

- **EU (Execution Unit)**: Decodes and executes instructions, manages registers and ALU operations. Reads instruction bytes from the queue. Drives `bus_pending` to request bus cycles.
- **BIU (Bus Interface Unit)**: Manages the physical bus, drives address and data lines, fills the prefetch queue with code bytes, and arbitrates bus access between the EU and DMA.

The BIU logic is primarily in `biu.rs`. The cycle state machine in `cycle.rs` coordinates both units each clock tick.

**Diagram: EU/BIU Interaction (key code paths)**
```mermaid
sequenceDiagram
    participant EU as "EU (execute.rs)"
    participant queue as "InstructionQueue (queue.rs)"
    participant BIU as "BIU (biu.rs)"
    participant bus as "BusInterface"

    BIU->>bus: "Code fetch (CodeFetch)"
    bus-->>BIU: "Byte data"
    BIU->>queue: "push8 / push16"
    EU->>queue: "biu_queue_read()"
    queue-->>EU: "Instruction byte"
    EU->>BIU: "bus_pending = EuEarly/EuLate"
    BIU->>bus: "MemRead / MemWrite / IoRead / IoWrite"
    bus-->>BIU: "Data"
    BIU-->>EU: "data_bus"
```

Sources: [crates/marty_core/src/cpu_808x/biu.rs:174-255](), [crates/marty_core/src/cpu_808x/cycle.rs:196-213]()

---

## T-State Bus Cycles

Each bus cycle consists of T-states. The `TCycle` enum represents all possible states.

| `TCycle` | Meaning |
|---|---|
| `Tinit` | Internal transition state — immediately becomes `T1` |
| `Ti` | Idle — no bus transaction active |
| `T1` | Address is driven on the bus; ALE asserted |
| `T2` | Read/write command signals asserted; ALE de-asserted |
| `T3` | Data latch; bus transfer occurs if no wait states |
| `Tw` | Wait state(s) inserted between T3 and T4 |
| `T4` | Bus cycle ends; fetched code bytes pushed to queue |

**Diagram: TCycle State Machine (cycle_i)**
```mermaid
stateDiagram-v2
    [*] --> Ti
    Ti --> T1 : "bus_status_latch != Passive"
    Ti --> Ti : "Passive"
    T1 --> T2
    T2 --> T3
    T3 --> Tw : "have_wait_states()"
    T3 --> T4 : "ready"
    Tw --> Tw : "have_wait_states()"
    Tw --> T4 : "ready"
    T4 --> Ti : "bus_status_latch = Passive"
    Tinit --> T1
```

The `READY` signal (`ready` field) is derived from whether any wait states remain. Wait states come from three sources: `bus_wait_states` (memory), `io_wait_states` (I/O), and `dma_wait_states`.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:299-364](), [crates/marty_core/src/cpu_808x/mod.rs:742-765]()

### I8288 Bus Controller Signals

The `I8288` struct models the command and control outputs of the Intel 8288 Bus Controller chip. Signals are set and cleared in `cycle_i()` as T-states advance.

| Signal | Set At | Meaning |
|---|---|---|
| `ale` | T1 | Address Latch Enable — valid address on bus |
| `mrdc` | T2 (read) | Memory Read Command |
| `amwc` | T2 (write) | Advanced Memory Write Command |
| `mwtc` | T3 (write) | Memory Write Command |
| `iorc` | T2 (IO read) | I/O Read Command |
| `aiowc` | T2 (IO write) | Advanced I/O Write Command |
| `iowc` | T3 (IO write) | I/O Write Command |
| `inta` | T2 (INTA) | Interrupt Acknowledge |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:446-460](), [crates/marty_core/src/cpu_808x/cycle.rs:114-145]()

---

## Address Cycle Pipeline (TaCycle)

The 8088 has a total 7-cycle bus access time, but 3 of those cycles — the address calculation cycles — can be **pipelined** during the final cycles of the preceding bus transaction. The `TaCycle` enum models this pipeline slot.

| `TaCycle` | Meaning |
|---|---|
| `Tr` | T-Request: EU or prefetcher requests a bus cycle |
| `Ts` | T-Start: First cycle of address calculation |
| `T0` | T-Zero: Address calculation completes (may repeat) |
| `Td` | T-Done: No address cycle in progress |
| `Ta` | T-Abort: Address cycle aborted (prefetch abort) |

**Diagram: TaCycle Pipeline (cycle_i transitions)**
```mermaid
stateDiagram-v2
    Td --> Td
    Tr --> Ts
    Ts --> T0
    T0 --> Td : "CodeFetch + no EU pending\n+ Ti/T4: calls biu_bus_begin_fetch()"
    T0 --> Ta : "CodeFetch + EuLate pending\n+ Ti/T4: calls biu_fetch_abort()"
    T0 --> T0 : "other conditions"
    Ta --> Ta
    Td --> Tr : "biu_fetch_start() called"
```

The pipeline allows a new bus address to be computed during T3/T4 of the current cycle, so the next bus cycle begins at T1 immediately after T4, with no idle cycles.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:246-295](), [crates/marty_core/src/cpu_808x/mod.rs:699-734]()

---

## Instruction Prefetch Queue

The `InstructionQueue` struct (in `queue.rs`) models the prefetch FIFO.

| CPU | Queue Capacity | Fetch Width | Policy Length |
|---|---|---|---|
| 8088 | 4 bytes | 1 byte | 3 bytes |
| 8086 | 6 bytes | 2 bytes | — |

`QUEUE_POLICY_LEN = 3` — when the queue contains exactly 3 bytes during a code fetch, the next fetch is delayed by `FETCH_DELAY = 2` cycles. This models the real hardware's fetch delay behavior.

### FetchState

| `FetchState` | Meaning |
|---|---|
| `Normal` | Fetching is active and unrestricted |
| `PausedFull` | Queue is full; fetch resumes when a byte is consumed |
| `Delayed(u8)` | Fetch delayed by N cycles (policy length trigger) |
| `Suspended` | Fetch suspended by EU via `biu_fetch_suspend()` (SUSP microcode) |
| `Halted` | Fetch suspended due to CPU HALT state |

### Queue Operations (`QueueOp`)

The `QueueOp` enum is set each cycle and is visible in trace logs. It reflects the state of the queue status pins (QS0/QS1 on real hardware).

| `QueueOp` | Meaning |
|---|---|
| `Idle` | No queue activity |
| `First` | First byte of an instruction read from queue |
| `Flush` | Queue flushed |
| `Subsequent` | Subsequent byte of an instruction read |

### Key BIU Queue Functions

| Function | Description |
|---|---|
| `biu_queue_read()` | Read one byte from queue; blocks until available |
| `biu_fetch_next()` | Preload next instruction byte after current instruction completes |
| `biu_make_fetch_decision()` | Called at Ti/T2/T4; decides whether to start a code fetch |
| `biu_fetch_start()` | Initiates an address cycle for code fetch (`ta_cycle = Tr`) |
| `biu_queue_flush()` | Flushes queue and immediately restarts fetching |
| `biu_fetch_suspend()` | Suspends fetching (used by SUSP microcode); waits for current fetch to complete |

Sources: [crates/marty_core/src/cpu_808x/biu.rs:40-44](), [crates/marty_core/src/cpu_808x/biu.rs:174-400](), [crates/marty_core/src/cpu_808x/mod.rs:385-393]()

---

## Microcode Execution Model

MartyPC models the 808x's internal microcode sequencer. Each instruction execution corresponds to a sequence of microcode operations, each taking one clock cycle. The `mc_pc` field tracks which microcode line is being executed.

The `microcode.rs` module provides `MC_*` constants as `u16` identifiers for specific microcode lines, plus a lookup table `MICROCODE_SRC_8088` mapping line numbers to source mnemonics (used for trace output).

Key constants:
- `MC_NONE` — no specific microcode address (generic cycle)
- `MC_CORR` — the CORR (correct PC) microcode routine
- `MC_RTN` — microcode return
- `MC_JUMP` — microcode jump

### `cycles_mc!` Macro

The `cycles_mc!` macro is used throughout instruction execution to tick the CPU while annotating each cycle with the microcode line being executed:

```rust
// Example: three microcode cycles with addresses 0x1e4, 0x1e5, 0x1e6
cycles_mc!(self, 0x1e4, 0x1e5, 0x1e6);
```

This expands to sequential calls to `cycle_i(address)`, which records the microcode address in `trace_instr` for logging.

### `corr()` — PC Correction

When an instruction is about to flush the queue (jump, call), the `corr()` method corrects `pc` to account for bytes in the queue that will be discarded:

```
self.pc = self.pc.wrapping_sub(self.queue.len())
```

This is a two-cycle operation corresponding to the CORR microcode routine.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:1070-1077](), [crates/marty_core/src/cpu_808x/cycle.rs:61-68](), [crates/marty_core/src/cpu_common/mod.rs:558-565]()

---

## DMA and DRAM Refresh Simulation

The 808x emulation includes an internal scheduler (`tick_dma()`) called every CPU cycle that simulates the DRAM refresh DMA channel (channel 0). This is enabled by the `dram_refresh_simulation` flag.

**Diagram: DmaState Machine (tick_dma)**
```mermaid
stateDiagram-v2
    Idle --> Dreq : "dram_refresh_cycle_num == 0"
    Dreq --> Hrq : "next cycle"
    Hrq --> HoldA : "bus is Passive or T3/Tw/T4 and !lock"
    HoldA --> Operating0 : "bus_wait_states < 2"
    Operating0 --> Operating1 : "dma_wait_states = 7"
    Operating1 --> Operating2 : "dma_ack = true"
    Operating2 --> Operating3
    Operating3 --> Operating4 : "dma_holda = false"
    Operating4 --> Operating5 : "dma_aen = false"
    Operating5 --> Idle
```

The DMA scheduler injects `dma_wait_states` to stall the CPU while the DMA controller has bus ownership (`dma_aen = true`). This models the periodic ~15µs DRAM refresh cycle that reduces effective CPU throughput on real IBM PC hardware.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:382-471](), [crates/marty_core/src/cpu_808x/mod.rs:346-357]()

---

## Cycle-Level Tracing

The `logging.rs` module implements three trace output formats, controlled by the `TraceMode` enum. Tracing is driven from `cycle_i()` via a call to `do_cycle_trace()`.

| `TraceMode` | Format | Output Function | Use |
|---|---|---|---|
| `CycleText` | Human-readable text, one line per cycle | `cycle_state_string()` | Human review, validator comparison |
| `CycleCsv` | Token vector per cycle | `cycle_state_tokens()` | GUI cycle trace table |
| `CycleSigrok` | Edge-pair timestamp CSV | `push_analyzer_entry()` / `emit_analyzer_entries()` | Import into sigrok PulseView |
| `Instruction` | One line per instruction | `instruction_state_string()` | High-level execution log |

### CycleText Format Fields

A single CycleText line captures the complete CPU state for one clock cycle. The `cycle_state_string()` function assembles the following fields:

| Field | Description |
|---|---|
| ALE indicator | `A:` if ALE is asserted |
| Segment | Active bus segment (`CS`, `DS`, `SS`, `ES`) |
| Queue op char | `F`=First, `S`=Subsequent, `E`=Flush, ` `=Idle |
| Preload char | `*` if a queue preload byte is pending |
| I8288 mem signals | `R`=MRDC, `A`=AMWC, `W`=MWTC |
| I8288 I/O signals | `R`=IORC, `A`=AIOWC, `W`=IOWC |
| Data transfer | `<-r XXXX` (read) or `->w XXXX` (write) |
| Address bus | 20-bit hex address |
| Bus status | `BusStatus` display string |
| TCycle | `T1`–`T4`, `Ti`, `Tw` |
| TaCycle | `Tr`, `Ts`, `T0`, `  ` (Td), `Ta` |
| Microcode addr | Hex microcode line or source mnemonic |
| Comment | Trace annotations added via `trace_comment()` |

### CycleSigrok Format

The sigrok format uses `LogicAnalyzer` (`AnalyzerEntry`) to accumulate bus signal states per cycle, then emit two edge rows per cycle (rising and falling clock edge) as a timestamped CSV compatible with sigrok's digital import. Signals captured include: address bus, READY, queue status (QS), bus status (S0-S2), CLK0, INTR, DMA REQ/HOLDA, and video sync signals (VS, HS, DEN).

Sources: [crates/marty_core/src/cpu_808x/logging.rs:61-246](), [crates/marty_core/src/cpu_808x/mod.rs:583-588]()

---

## Bus Status Types

The `BusStatus` enum represents the eight possible bus cycle types, advertised on status pins S0–S2 in Maximum mode. `Passive` (all pins high) indicates no active bus transaction.

| `BusStatus` | Value | Meaning |
|---|---|---|
| `InterruptAck` | 0 | Interrupt acknowledge cycle |
| `IoRead` | 1 | I/O read |
| `IoWrite` | 2 | I/O write |
| `Halt` | 3 | CPU halt notification |
| `CodeFetch` | 4 | Instruction prefetch |
| `MemRead` | 5 | Memory data read |
| `MemWrite` | 6 | Memory write |
| `Passive` | 7 | Idle (no active cycle) |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:767-795]()

---

## Key State Relationships

**Diagram: Core State Fields and Their Governing Logic**
```mermaid
graph LR
    subgraph "TCycle (cycle.rs: cycle_i)"
        Tinit2["Tinit"]
        Ti2["Ti"]
        T12["T1"]
        T22["T2"]
        T32["T3"]
        Tw2["Tw"]
        T42["T4"]
    end

    subgraph "TaCycle (cycle.rs: cycle_i)"
        Tr2["Tr"]
        Ts2["Ts"]
        T02["T0"]
        Td2["Td"]
        Ta2["Ta"]
    end

    subgraph "FetchState (biu.rs)"
        Normal2["Normal"]
        PausedFull2["PausedFull"]
        Delayed2["Delayed(u8)"]
        Suspended2["Suspended"]
        Halted2["Halted"]
    end

    subgraph "BusPendingType (mod.rs)"
        BPN["None"]
        BPEarly["EuEarly"]
        BPLate["EuLate"]
    end

    T02 -->|"decides abort vs start"| BPLate
    FetchState -->|"checked in biu_make_fetch_decision"| Td2
    BPN -->|"allows code fetch"| Td2
    T42 -->|"push to InstructionQueue"| Normal2
```

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:246-295](), [crates/marty_core/src/cpu_808x/biu.rs:402-432](), [crates/marty_core/src/cpu_808x/mod.rs:377-393]()

---

