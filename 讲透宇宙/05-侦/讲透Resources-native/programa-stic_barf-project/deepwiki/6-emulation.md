<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 6 Emulation · fetched 2026-11-16 -->

# Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/symbolic/emulator.py](barf/analysis/symbolic/emulator.py)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/core/reil/emulator/cpu.py](barf/core/reil/emulator/cpu.py)
- [barf/core/reil/emulator/emulator.py](barf/core/reil/emulator/emulator.py)
- [barf/core/reil/emulator/memory.py](barf/core/reil/emulator/memory.py)
- [barf/core/reil/emulator/tainter.py](barf/core/reil/emulator/tainter.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)
- [tests/core/reil/emulator/test_cpu.py](tests/core/reil/emulator/test_cpu.py)

</details>



This page describes the three emulation layers in BARF and how they relate to each other. It serves as an orientation guide — for detailed API documentation of each layer, see the sub-pages: [REIL Emulator](#6.1), [Native Code Emulator](#6.2), and [Symbolic Execution](#6.3). For information about the SMT-based analysis system that symbolic execution depends on, see [SMT-based Code Analysis](#5.2).

---

## Overview

BARF provides three distinct execution engines, each operating at a different level of abstraction and intended for different analytical tasks.

| Layer | Primary Class | Location | Purpose |
|---|---|---|---|
| Concrete REIL Emulation | `ReilEmulator` | `barf/core/reil/emulator/emulator.py` | Execute REIL instructions with concrete values |
| Native Code Emulation | `Emulator` | `barf/arch/emulator.py` | Execute native (x86/ARM) assembly via REIL translation |
| Symbolic Execution | `ReilSymbolicEmulator` | `barf/analysis/symbolic/emulator.py` | Path-exploring execution using SMT constraints |

These are not interchangeable alternatives — they are layered. The native `Emulator` sits on top of `ReilEmulator`, which in turn drives `ReilCpu` and `ReilMemoryEx`. `ReilSymbolicEmulator` operates independently but re-uses the same `ReilCpu` and `ReilMemoryEx` components while routing branching decisions through an SMT solver.

**Architecture diagram — class dependencies:**

```mermaid
graph TD
    BARF["BARF\nbarf/barf.py"] --> Emulator["Emulator\nbarf/arch/emulator.py"]
    BARF --> ReilEmulator["ReilEmulator\nbarf/core/reil/emulator/emulator.py"]
    Emulator --> ReilEmulator
    ReilEmulator --> ReilCpu["ReilCpu\nbarf/core/reil/emulator/cpu.py"]
    ReilEmulator --> ReilMemoryEx["ReilMemoryEx\nbarf/core/reil/emulator/memory.py"]
    ReilEmulator --> ReilEmulatorTainter["ReilEmulatorTainter\nbarf/core/reil/emulator/tainter.py"]
    ReilSymbolicEmulator["ReilSymbolicEmulator\nbarf/analysis/symbolic/emulator.py"] --> ReilCpu
    ReilSymbolicEmulator --> ReilMemoryEx
    ReilSymbolicEmulator --> CodeAnalyzer["CodeAnalyzer\nbarf/analysis/codeanalyzer.py"]
```

Sources: [barf/barf.py:140-200](), [barf/arch/emulator.py:68-110](), [barf/core/reil/emulator/emulator.py:61-82](), [barf/analysis/symbolic/emulator.py:234-253]()

---

## Layer 1 — Concrete REIL Emulation (`ReilEmulator`)

`ReilEmulator` is the lowest-level engine. It takes a `ReilContainer` of REIL instructions and executes them with concrete integer values.

**Key methods:**

| Method | Description |
|---|---|
| `execute(container, start, end, registers)` | Execute a container from `start` to `end` |
| `execute_lite(instructions, context)` | Execute a flat list without following branches |
| `single_step(instruction)` | Execute one REIL instruction, return next address |
| `reset()` | Clear all registers, memory, and taint state |
| `set_instruction_pre_handler(func, param)` | Register a callback before each instruction |
| `set_instruction_post_handler(func, param)` | Register a callback after each instruction |

Internally it delegates to `ReilCpu` for instruction execution, `ReilMemoryEx` for memory storage, and `ReilEmulatorTainter` for taint tracking.

Uninitialized registers and memory locations are initialized to **random values** at first access ([barf/core/reil/emulator/cpu.py:192-193](), [barf/core/reil/emulator/memory.py:73-76]()).

See [REIL Emulator](#6.1) for complete documentation.

Sources: [barf/core/reil/emulator/emulator.py:86-137]()

---

## Layer 2 — Native Code Emulator (`Emulator`)

`Emulator` provides the bridge between native assembly and REIL emulation. It accepts native binary code (ELF or PE), translates each instruction to REIL on the fly using the architecture's translator, and forwards the REIL instructions to `ReilEmulator`.

**Key methods:**

| Method | Description |
|---|---|
| `load_binary(binary)` | Map ELF/PE segments into the REIL memory model |
| `emulate(start_addr, end_addr, hooks, max_instrs, print_asm)` | Run instructions from `start_addr` to `end_addr` |
| `execute(asm_instr)` | Translate and execute a single assembler instruction |
| `set_registers(registers)` | Bulk-load register values |
| `set_memory(memory)` | Write hex-encoded memory data |
| `add_reil_hook(func, param)` | Attach a post-handler at the REIL level |
| `add_asm_hook(func, param)` | Attach a post-handler at the assembly level |
| `read_memory(address, size)` | Read from the emulated memory |
| `write_memory(address, size, value)` | Write to the emulated memory |

**Hook semantics in `emulate()`:** The `hooks` parameter is a dict mapping addresses to `(fn, param, skip, offset)` tuples. When `skip=True` for x86, the emulator pops the return address from the stack and resumes there; for ARM, it reads the link register `r14`. This allows functions to be stubbed out without native code.

An `ExecutionCache` ([barf/arch/emulator.py:212]()) avoids re-translating instructions that have already been seen at a given address.

**Data flow for a single instruction:**

```mermaid
sequenceDiagram
    participant C as "caller"
    participant E as "Emulator"
    participant T as "ir_translator"
    participant R as "ReilEmulator"
    participant CPU as "ReilCpu"

    C->>E: "emulate(start, end, hooks, ...)"
    E->>E: "__fetch_instr(next_addr)"
    E->>T: "translate(asm_instr)"
    T-->>E: "ReilContainer"
    E->>R: "single_step(reil_instr)"
    R->>CPU: "execute(reil_instr)"
    CPU-->>R: "next_addr"
    R-->>E: "next_addr"
    E->>E: "handler_fn_post(self, asm_instr, ...)"
```

Sources: [barf/arch/emulator.py:131-199](), [barf/arch/emulator.py:201-278](), [barf/arch/emulator.py:339-382]()

---

## Layer 3 — Symbolic Execution (`ReilSymbolicEmulator`)

`ReilSymbolicEmulator` executes REIL code symbolically. At each conditional branch (`JCC` with a register operand), it queries the SMT solver to determine which targets are satisfiable, and enqueues both reachable paths into an `execution_state` queue for later exploration.

**Key entry points:**

| Method | Description |
|---|---|
| `find_address(container, start, end, find, avoid, initial_state)` | Explore paths; collect traces that reach `find` |
| `find_state(container, start, end, avoid, initial_state, final_state)` | Explore paths; collect traces satisfying a `final_state` predicate |

The `State` class captures an execution state — registers, memory, and SMT constraints — and is used both for setting up preconditions (`initial_state`) and specifying post-conditions (`final_state`). The `SymExecResult` class wraps a completed trace along with the SMT model that witnesses it, allowing `query_register` and `query_memory` to extract concrete values.

**Branching decision logic:**

```mermaid
flowchart TD
    A["fetch REIL instruction"] --> B{"mnemonic == JCC?"}
    B -- No --> C["cpu.execute(instr)\nadd to trace_current"]
    B -- Yes --> D{"operands[0] is ReilRegisterOperand?"}
    D -- No --> E["unconditional branch\n__process_branch_uncond"]
    D -- Yes --> F["conditional branch\n__process_branch_cond"]
    F --> G["check TAKEN path satisfiability\ncode_analyzer.check()"]
    F --> H["check NOT TAKEN path satisfiability\ncode_analyzer.check()"]
    G -- sat --> I["enqueue TAKEN state\nexecution_state.put(...)"]
    H -- sat --> J["enqueue NOT TAKEN state\nexecution_state.put(...)"]
    C --> A
    I --> A
    J --> A
```

Sources: [barf/analysis/symbolic/emulator.py:254-306](), [barf/analysis/symbolic/emulator.py:324-394](), [barf/analysis/symbolic/emulator.py:71-166]()

---

## The `BARF.emulate()` Top-Level API

The `BARF` class exposes a single `emulate()` method that ties together all layers with a simple dictionary-based interface. It pre-loads register and memory values into `ReilEmulator`, delegates execution to `Emulator.emulate()`, and returns a context dictionary of resulting register values.

```python
# Signature (barf/barf.py:382)
def emulate(self, context=None, start=None, end=None,
            arch_mode=None, hooks=None, max_instrs=None, print_asm=False)
```

**Context dictionary shape:**

```
{
    'registers': { 'eax': 0x1234, 'ebx': 0x5678 },
    'memory':    { 0xdeadbeef: 0xcafe }
}
```

The return value has the same shape but only contains `'registers'`. Memory is not serialized back into the output.

Internally, `BARF._setup_analysis_modules()` constructs the `Emulator` instance ([barf/barf.py:200]()), and `BARF._setup_core_modules()` constructs the `ReilEmulator` ([barf/barf.py:149]()). The `Emulator` receives a reference to the same `ReilEmulator` instance, so register state is shared between the two.

**Object wiring at startup:**

```mermaid
graph LR
    BARF["BARF"] -- "ir_emulator" --> RE["ReilEmulator"]
    BARF -- "emulator" --> E["Emulator"]
    E -- "ir_emulator" --> RE
    E -- "ir_translator" --> T["ArmTranslator / X86Translator"]
    E -- "disassembler" --> D["ArmDisassembler / X86Disassembler"]
    RE -- "cpu" --> CPU["ReilCpu"]
    RE -- "memory" --> MEM["ReilMemoryEx"]
    RE -- "tainter" --> TAINT["ReilEmulatorTainter"]
```

Sources: [barf/barf.py:140-200](), [barf/barf.py:382-430]()

---

## Choosing the Right Layer

| Scenario | Recommended API |
|---|---|
| Classify ROP gadgets by concrete execution | `ReilEmulator.execute_lite()` |
| Emulate a function or loop in a binary | `BARF.emulate()` or `Emulator.emulate()` |
| Replay an x86 execution trace | `Emulator.execute()` (used by `AsmReplayAnalyzer`) |
| Find inputs that reach a target address | `ReilSymbolicEmulator.find_address()` |
| Find inputs that satisfy a post-condition | `ReilSymbolicEmulator.find_state()` |

The gadget classifier (see [Gadget Analysis](#5.3)) uses `ReilEmulator` directly. The `BARFreplay` tool (see [BARFreplay](#7.3)) uses `Emulator.execute()` in a trace-replay loop. Symbolic execution examples appear in the kaos-toy-project and flareon-2015 solve scripts bundled with the repository.

Sources: [barf/barf.py:188](), [barf/tools/replay/replay.py:54-158](), [barf/analysis/symbolic/emulator.py:254-306]()

---

