<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · extra page NEC Vx0 Implementation · fetched 2026-11-16 -->

# NEC Vx0 Implementation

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



This page documents the NEC V20/V30 CPU emulation in MartyPC, covering the `NecVx0` struct, its module layout, the native-mode extended instruction set, and the 8080 emulation mode. It focuses on the `cpu_vx0` crate module within `marty_core`.

For the underlying bus cycle model, prefetch queue, and T-state machinery shared with the Intel 8088 (which the Vx0 largely replicates), see the Intel 808x Implementation page ([3.1.1](#3.1.1)). For CPU validation and testing infrastructure, see ([3.1.3](#3.1.3)).

---

## Overview

The NEC V20 and V30 are drop-in replacements for the Intel 8088 and 8086, respectively. They are source-compatible with those processors but add:

- A set of extended native-mode instructions (prefixed `0F`).
- A built-in **8080 emulation mode** that allows direct execution of Intel 8080 programs.
- Additional REP prefix variants (`REPNC`, `REPC`).
- A **Mode flag** (`MD`) in bit 15 of the flags register, which tracks whether the CPU is in native or 8080-emulation mode.

MartyPC's Vx0 emulation lives entirely in `crates/marty_core/src/cpu_vx0/` and is exposed as the `NecVx0` struct. It implements the same `Cpu` trait as `Intel808x`, allowing it to be dispatched through the `CpuDispatch` enum.

---

## Module Layout

The `cpu_vx0` crate module mirrors the structure of `cpu_808x`, with several additions for the extended and 8080-mode instruction sets.

**Title: cpu_vx0 Submodule Breakdown**
```mermaid
graph TD
    A["cpu_vx0/mod.rs\n(NecVx0 struct, constants, LUTs)"] --> B["addressing.rs"]
    A --> C["alu.rs"]
    A --> D["bcd.rs"]
    A --> E["bitwise.rs"]
    A --> F["biu.rs"]
    A --> G["cpu.rs\n(Cpu trait impl)"]
    A --> H["cycle.rs"]
    A --> I["decode.rs\n(DecodeTable, native)"]
    A --> J["decode_8080.rs\n(DECODE_8080, DECODE_8080_ED)"]
    A --> K["decode_v20.rs\n(OperandTemplate, extended)"]
    A --> L["display.rs"]
    A --> M["emulation_mode.rs\n(enter/exit_emulation_mode)"]
    A --> N["execute.rs\n(native instruction dispatch)"]
    A --> O["execute_8080.rs\n(execute_8080_instruction)"]
    A --> P["execute_extended.rs\n(execute_extended_instruction)"]
    A --> Q["fuzzer.rs"]
    A --> R["interrupt.rs"]
    A --> S["jump.rs"]
    A --> T["logging.rs"]
    A --> U["microcode.rs"]
    A --> V["mnemonic.rs"]
    A --> W["modrm.rs"]
    A --> X["muldiv.rs"]
    A --> Y["queue.rs\n(InstructionQueue)"]
    A --> Z["stack.rs"]
    A --> AA["step.rs"]
    A --> AB["string.rs"]
```

Sources: [crates/marty_core/src/cpu_vx0/mod.rs:36-64]()

Modules in bold differ meaningfully from the `cpu_808x` counterpart:

| Module | Purpose |
|---|---|
| `decode.rs` | Native-mode decode table; manages `DecodeTable` and table switching |
| `decode_v20.rs` | Operand templates for extended (0Fh-prefix) V20 instructions |
| `decode_8080.rs` | Static decode tables `DECODE_8080` and `DECODE_8080_ED` |
| `emulation_mode.rs` | `enter_emulation_mode()` / `exit_emulation_mode()` |
| `execute_extended.rs` | Execution logic for 0Fh-prefix extended instructions |
| `execute_8080.rs` | Execution logic for 8080-mode instructions |
| `bitwise.rs` | Extended bitfield operations (BINS, BEXT, TEST1, etc.) |

---

## The NecVx0 Struct

`NecVx0` is the central CPU state struct, defined in `crates/marty_core/src/cpu_vx0/mod.rs`. Its layout is nearly identical to `Intel808x`, with the following important differences:

[crates/marty_core/src/cpu_vx0/mod.rs:488-540]()

| Field | Type | Purpose |
|---|---|---|
| `cpu_type` | `CpuType` | Tracks current type including arch mode (`I86` or `I8080`) |
| `decode` | `DecodeTable` | Holds the active instruction decode table (swaps on mode change) |
| `flags` | `u16` | Flags register; bit 15 is the MD (Mode) flag |
| `emulation_mode` | `bool` | True when in 8080-emulation mode |
| `fetch_size` | `TransferSize` | Byte for V20, Word for V30 |

The `RepType` enum gains two extra variants not present in `Intel808x`:

```
RepType::Repnc   // REP if no carry
RepType::Repc    // REP if carry
```

[crates/marty_core/src/cpu_vx0/mod.rs:383-393]()

---

## CPU Type Representation

In `cpu_common`, the `CpuType` enum represents NEC CPUs as parameterized variants carrying a `CpuArch` field. This allows the same `CpuType::NecV20` or `CpuType::NecV30` value to indicate which instruction set mode is currently active.

[crates/marty_core/src/cpu_common/mod.rs:88-94]()
[crates/marty_core/src/cpu_common/mod.rs:336-343]()

**Title: CpuType and CpuArch Relationship**
```mermaid
graph LR
    CT["CpuType (enum)"] -->|"Intel8088"| I88["Intel8088 (no arch)"]
    CT -->|"Intel8086"| I86["Intel8086 (no arch)"]
    CT -->|"NecV20(arch)"| V20["NecV20(CpuArch)"]
    CT -->|"NecV30(arch)"| V30["NecV30(CpuArch)"]
    V20 -->|"CpuArch::I86"| NM20["Native Mode\n(80x86 ISA)"]
    V20 -->|"CpuArch::I8080"| EM20["Emulation Mode\n(8080 ISA)"]
    V30 -->|"CpuArch::I86"| NM30["Native Mode"]
    V30 -->|"CpuArch::I8080"| EM30["Emulation Mode"]
```

Sources: [crates/marty_core/src/cpu_common/mod.rs:88-94](), [crates/marty_core/src/cpu_common/mod.rs:336-443]()

The `CpuType` is used by the disassembler dispatch in `CpuType::decode()` and `CpuType::tokenize_instruction()`:

```rust
CpuType::NecV20(arch) | CpuType::NecV30(arch) => match arch {
    CpuArch::I86   => NecVx0::decode(bytes, peek),
    CpuArch::I8080 => NecVx0::decode_8080(bytes, peek),
},
```

[crates/marty_core/src/cpu_common/mod.rs:424-432]()

The `CpuDispatch` enum, also in `cpu_common`, holds either an `Intel808x` or a `NecVx0` and dispatches via `#[enum_dispatch]`:

[crates/marty_core/src/cpu_common/mod.rs:544-548]()

---

## The Mode Flag

The V20/V30 use bit 15 of the flags register as the **MD (Mode)** flag. This bit does not exist on the Intel 8088/8086.

```
CPU_FLAG_MODE: u16 = 0b1000_0000_0000_0000   // bit 15
```

[crates/marty_core/src/cpu_vx0/mod.rs:162]()

- **MD = 1**: native mode (80x86 instruction set)
- **MD = 0**: 8080 emulation mode

The `FLAGS_POP_MASK` in the Vx0 includes bit 15 so that `POPF` can restore the mode bit, unlike the 808x where the top four bits are always masked:

```
// Vx0
FLAGS_POP_MASK: u16 = 0b1000_1111_1101_0101

// 808x
FLAGS_POP_MASK: u16 = 0b0000_1111_1101_0101
```

[crates/marty_core/src/cpu_vx0/mod.rs:175]()
[crates/marty_core/src/cpu_808x/mod.rs:171]()

The CPU state viewer in the frontend checks `cpu_type.is_nec()` to conditionally display the MD flag:

[crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:304-305]()

---

## Native Mode: Extended Instructions

The V20/V30 add an extended instruction set accessible via the `0F` opcode prefix. These instructions are decoded in `decode_v20.rs` and executed in `execute_extended.rs`.

**Title: Extended Instruction Execution Flow (Native Mode)**
```mermaid
sequenceDiagram
    participant "step.rs" as step
    participant "execute.rs" as exec
    participant "execute_extended.rs" as ext
    participant "BusInterface" as bus

    step->>exec: "execute_instruction()"
    exec->>exec: "opcode == 0x0F ?"
    exec->>ext: "execute_extended_instruction()"
    ext->>bus: "read_operand8/16()"
    ext->>ext: "ALU / bitfield logic"
    ext-->>exec: "ExecutionResult"
```

Sources: [crates/marty_core/src/cpu_vx0/execute_extended.rs:56-100]()

Notable extended instructions implemented in `execute_extended.rs`:

| Opcode | Mnemonic | Description |
|---|---|---|
| `0F 10` / `0F 18` | `TEST1 r/m8, CL/imm8` | Bit test (byte) |
| `0F 11` / `0F 19` | `TEST1 r/m16, CL/imm8` | Bit test (word) |
| `0F 12` / `0F 1A` | `CLR1 r/m8, CL/imm8` | Clear bit |
| `0F 13` / `0F 1B` | `SET1 r/m8, CL/imm8` | Set bit |
| `0F 14` / `0F 1C` | `NOT1 r/m8, CL/imm8` | Complement bit |
| `0F 20` | `ADD4S` | 4-bit packed BCD add string |
| `0F 22` | `SUB4S` | 4-bit packed BCD subtract string |
| `0F 26` | `CMP4S` | 4-bit packed BCD compare string |
| `0F 28` | `ROL4 r/m8` | Rotate nibble left |
| `0F 2A` | `ROR4 r/m8` | Rotate nibble right |
| `0F 31` | `INS r/m16, reg` | Bitfield insert |
| `0F 33` | `EXT r/m16, reg` | Bitfield extract |

[crates/marty_core/src/cpu_vx0/execute_extended.rs:95-380]()

> **Note:** `BRKEM` (the instruction that formally enters 8080 emulation mode via the native instruction set) is noted in the changelog as not yet implemented as of version 0.2.1. Entry into emulation mode in the current implementation is handled by the internal `enter_emulation_mode()` function when required by the decode path.

---

## 8080 Emulation Mode

### Overview

The NEC V20/V30 contain hardware-level 8080 emulation. When active, the CPU fetches and executes Intel 8080 opcodes. The V20/V30 registers are remapped to simulate the 8080's register set.

### Entering and Exiting Emulation Mode

Mode transitions are managed by `emulation_mode.rs`.

[crates/marty_core/src/cpu_vx0/emulation_mode.rs:35-84]()

**Title: Emulation Mode State Machine**
```mermaid
stateDiagram-v2
    NativeMode: "Native Mode\n(CpuArch::I86)\nMD flag = 1"
    EmulationMode: "8080 Emulation Mode\n(CpuArch::I8080)\nMD flag = 0"

    NativeMode --> EmulationMode: "enter_emulation_mode()\nclears MD flag\ncalls decode.set_emulation_table()"
    EmulationMode --> NativeMode: "exit_emulation_mode()\nsets MD flag\ncalls decode.set_native_table()"
```

Sources: [crates/marty_core/src/cpu_vx0/emulation_mode.rs:42-83]()

`enter_emulation_mode()` performs three actions:
1. Clears the `Flag::Mode` bit in the flags register.
2. Updates `self.cpu_type` to `CpuType::NecV20(CpuArch::I8080)` (or V30 equivalent), which directs the disassembler to use 8080 mnemonics.
3. Calls `self.decode.set_emulation_table()`, which switches the active decode table to `DECODE_8080`.

`exit_emulation_mode()` reverses these steps.

On `reset()`, the CPU always starts in native mode — `CPU_FLAG_MODE` is set in the initial flags and `exit_emulation_mode()` is called:

[crates/marty_core/src/cpu_vx0/cpu.rs:120-125]()

### Register Mapping

The 8080 has a different register set. The V20/V30 map 8080 registers onto their own x86-compatible registers. The lookup tables are defined as constants in `cpu_vx0/mod.rs`:

[crates/marty_core/src/cpu_vx0/mod.rs:281-297]()

**8-bit register mapping (REGISTER8_8080_LUT):**

| 8080 Register | x86 Register (marty_core) |
|---|---|
| B | `Register8::CH` |
| C | `Register8::CL` |
| D | `Register8::DH` |
| E | `Register8::DL` |
| H | `Register8::BH` |
| L | `Register8::BL` |
| MEM (indirect HL) | `None` (handled separately) |
| ACC (accumulator) | `Register8::AL` |

**16-bit register pair mapping (REGISTER16_8080_LUT):**

| 8080 Register Pair | x86 Register |
|---|---|
| BC | `Register16::CX` |
| DE | `Register16::DX` |
| HL | `Register16::BX` |
| SP | `Register16::BP` |

The same mappings appear in `cpu_common/mod.rs` as `From` trait implementations on `Register8_8080` and `Register16_8080`:

[crates/marty_core/src/cpu_common/mod.rs:115-169]()

### Instruction Decoding in 8080 Mode

8080-mode decoding is done by `NecVx0::decode_8080()`, which uses two static tables in `decode_8080.rs`:

- `DECODE_8080`: 256-entry table covering all standard 8080 opcodes.
- `DECODE_8080_ED`: ED-prefix subtable containing `CALLN` (call a native-mode subroutine from emulation mode) and `RETEM` (return to native mode from 8080 code).

[crates/marty_core/src/cpu_vx0/decode_8080.rs:110-116]()
[crates/marty_core/src/cpu_vx0/decode_8080.rs:119-127]()

Each entry in the table is an `InstTemplate` with:
- `mnemonic`: A `Mnemonic::I8080(Mnemonic8080::...)` variant.
- `operand1` / `operand2`: `OperandTemplate` values describing how to decode operands.

### Instruction Execution in 8080 Mode

8080 instructions are executed by `execute_8080_instruction()` in `execute_8080.rs`.

[crates/marty_core/src/cpu_vx0/execute_8080.rs:58-95]()

The function decodes instructions by their octal structure (the 8080 ISA is organized by the top 2 bits and bottom 3 bits of the opcode). For example:

```
param0 = opcode & 0x07      // low 3 bits
param1 = (opcode >> 3) & 0x07  // middle 3 bits
match opcode & 0xC0 { ... } // top 2 bits select quadrant
```

[crates/marty_core/src/cpu_vx0/execute_8080.rs:95-99]()

Operations use the x86 register identifiers with helper methods such as `self.hl_80()`, `self.bc_80()`, etc., which return the 16-bit value of the corresponding mapped register pairs.

**Title: 8080 Mode Instruction Dispatch**
```mermaid
flowchart TD
    A["step()\nstep.rs"] --> B{"emulation_mode?"}
    B -->|"true"| C["decode_8080()\ndecode_8080.rs"]
    B -->|"false"| D{"0x0F prefix?"}
    D -->|"yes"| E["decode_v20()\ndecode_v20.rs"]
    D -->|"no"| F["decode()\ndecode.rs"]
    C --> G["execute_8080_instruction()\nexecute_8080.rs"]
    E --> H["execute_extended_instruction()\nexecute_extended.rs"]
    F --> I["execute_instruction()\nexecute.rs"]
```

Sources: [crates/marty_core/src/cpu_vx0/step.rs](), [crates/marty_core/src/cpu_vx0/decode_8080.rs](), [crates/marty_core/src/cpu_vx0/execute_8080.rs](), [crates/marty_core/src/cpu_vx0/execute_extended.rs]()

---

## Differences from Intel808x

The following table summarizes the main structural differences between `NecVx0` and `Intel808x`:

| Aspect | Intel808x | NecVx0 |
|---|---|---|
| Struct name | `Intel808x` | `NecVx0` |
| Module path | `cpu_808x/` | `cpu_vx0/` |
| Mode flag | Not present | `CPU_FLAG_MODE` (bit 15) |
| `FLAGS_POP_MASK` | `0x0FD5` | `0x8FD5` (includes MD bit) |
| `RepType` variants | 5 | 7 (adds `Repnc`, `Repc`) |
| Decode table | Single static table | `DecodeTable` (switchable: native / 8080) |
| Extended instructions | None | `0F`-prefix set via `execute_extended.rs` |
| 8080 emulation | Not present | `emulation_mode.rs`, `decode_8080.rs`, `execute_8080.rs` |
| `CpuType` | `Intel8088` / `Intel8086` | `NecV20(CpuArch)` / `NecV30(CpuArch)` |
| Queue size (V20/8088) | 4 bytes | 4 bytes |
| Queue size (V30/8086) | 6 bytes | 6 bytes |
| Cycle accuracy | Yes | Not yet (copied from 808x baseline) |

Sources: [crates/marty_core/src/cpu_vx0/mod.rs:150-175](), [crates/marty_core/src/cpu_808x/mod.rs:148-171](), [crates/marty_core/src/cpu_common/mod.rs:413-423]()

---

## Adding the V20 to a Machine Configuration

From a user perspective, the V20 can be substituted into any 8088-based machine using the `cpu_v20` overlay in the machine configuration file. This is described in the Machine Configuration Files documentation ([2.3](#2.3)).

Internally, the `CpuType::NecV20` or `CpuType::NecV30` value is passed to `NecVx0::new()`, which sets the queue size and fetch width according to the CPU model — identical to how `Intel808x::new()` distinguishes between 8088 (byte-wide) and 8086 (word-wide) via `CpuSubType`.

Sources: [CHANGELOG.md:285-291](), [crates/marty_core/src/cpu_common/mod.rs:417-422]()

---

