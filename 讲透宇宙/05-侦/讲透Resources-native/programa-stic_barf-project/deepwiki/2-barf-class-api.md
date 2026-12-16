<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 2 BARF Class API · fetched 2026-11-16 -->

# BARF Class API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/core/binary.py](barf/core/binary.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [examples/flareon-2015/2/solve.py](examples/flareon-2015/2/solve.py)
- [examples/kaos-toy-project/README.md](examples/kaos-toy-project/README.md)
- [examples/kaos-toy-project/bin/toyproject.exe](examples/kaos-toy-project/bin/toyproject.exe)
- [examples/kaos-toy-project/solve.py](examples/kaos-toy-project/solve.py)
- [setup.py](setup.py)
- [tests/analysis/symbolic/test_emulator.py](tests/analysis/symbolic/test_emulator.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)

</details>



This page documents the `BARF` class — the primary programmatic entry point for the framework — along with the `BinaryFile` class that backs it. It covers construction, all public methods, the sub-system wiring that happens during initialization, and the properties exposed by both classes.

For details on the sub-systems that `BARF` wires together, see the relevant pages:
- REIL translation and IR: see [REIL Intermediate Language](#3)
- CFG and call graph recovery: see [Control Flow and Call Graph Analysis](#5.1)
- SMT-based code analysis: see [SMT-based Code Analysis](#5.2)
- Gadget analysis: see [Gadget Analysis](#5.3)
- Concrete and native emulation: see [Emulation](#6)

---

## Overview

The `BARF` class is defined in [barf/barf.py]() and acts as a façade over the entire framework. Constructing a `BARF` instance with a binary file path causes it to:

1. Parse the binary file with `BinaryFile`.
2. Detect the architecture and instantiate the matching disassembler, translator, and architecture-information object.
3. Create the REIL emulator, SMT solver, and SMT translator.
4. Create analysis modules: CFG recoverer, code analyzer, gadget finder, gadget classifier, gadget verifier, and the native-code emulator.
5. Optionally load the binary image into the REIL emulator's memory.

All resulting objects are exposed as public attributes, so user code can interact with sub-systems directly as well as through the convenience methods.

**Subsystem wiring diagram**

```mermaid
flowchart TD
    BARF["BARF"]
    BinaryFile["BinaryFile"]
    ArchInfo["arch_info\n(ArchitectureInformation)"]
    Disassembler["disassembler\n(X86Disassembler / ArmDisassembler)"]
    Translator["ir_translator\n(X86Translator / ArmTranslator)"]
    ReilEmulator["ir_emulator\n(ReilEmulator)"]
    SmtSolver["smt_solver\n(Z3Solver / CVC4Solver)"]
    SmtTranslator["smt_translator\n(SmtTranslator)"]
    CFGRecoverer["bb_builder\n(CFGRecoverer)"]
    CodeAnalyzer["code_analyzer\n(CodeAnalyzer)"]
    GadgetFinder["gadget_finder\n(GadgetFinder)"]
    GadgetClassifier["gadget_classifier\n(GadgetClassifier)"]
    GadgetVerifier["gadget_verifier\n(GadgetVerifier)"]
    Emulator["emulator\n(Emulator)"]

    BARF --> BinaryFile
    BARF --> ArchInfo
    BARF --> Disassembler
    BARF --> Translator
    BARF --> ReilEmulator
    BARF --> SmtSolver
    BARF --> SmtTranslator
    BARF --> CFGRecoverer
    BARF --> CodeAnalyzer
    BARF --> GadgetFinder
    BARF --> GadgetClassifier
    BARF --> GadgetVerifier
    BARF --> Emulator
```

Sources: [barf/barf.py:64-200]()

---

## BinaryFile

`BinaryFile` is defined in [barf/core/binary.py:127-426]() and is responsible for parsing ELF and PE executables. It is instantiated by `BARF.open()` and stored as `BARF.binary`.

### Constructor

```
BinaryFile(filename: str)
```

Reads the file signature to determine the format (`_open_elf` or `_open_pe`) and populates internal state: the `.text` section's address range and byte content, the architecture constant, the architecture mode constant, and the entry point.

Sources: [barf/core/binary.py:132-161]()

### Properties

| Property | Type | Description |
|---|---|---|
| `filename` | `str` | Path to the binary file on disk |
| `architecture` | `int` | Architecture constant (e.g., `ARCH_X86`, `ARCH_ARM`) |
| `architecture_mode` | `int` | Mode constant (e.g., `ARCH_X86_MODE_32`, `ARCH_X86_MODE_64`) |
| `entry_point` | `int` | Virtual address of the binary's entry point |
| `ea_start` | `int` | Start address of the `.text` section |
| `ea_end` | `int` | End address (last addressable byte) of `.text` |
| `text_section` | `Memory` | Byte-addressable view of the `.text` section |
| `data_section` | `Memory` | Byte-addressable view of `.data`, `.rodata`, `.got`, `.got.plt` |

Sources: [barf/core/binary.py:162-216]()

### Architecture detection

`BinaryFile` uses `pyelftools` for ELF files and `pefile` for PE files. The architecture and mode are mapped from the file's machine field:

| ELF `e_machine` | `architecture` | `architecture_mode` |
|---|---|---|
| `EM_X86_64` | `ARCH_X86` | `ARCH_X86_MODE_64` |
| `EM_386` / `EM_486` | `ARCH_X86` | `ARCH_X86_MODE_32` |
| `EM_ARM` | `ARCH_ARM` | `ARCH_ARM_MODE_ARM` |

Sources: [barf/core/binary.py:350-368]()

---

## BARF Class

### Constructor

```
BARF(filename: str, load_bin: bool = True)
```

- `filename` — path to the binary to analyze. Immediately passed to `open()`.
- `load_bin` — if `True` (the default), the binary's segments are mapped into the `ir_emulator`'s memory via `emulator.load_binary()`. Pass `False` if you only need static analysis without memory-backed emulation.

[barf/barf.py:67-90]()

### Public attributes

| Attribute | Type | Populated by |
|---|---|---|
| `binary` | `BinaryFile` | `open()` |
| `text_section` | `Memory` | `open()` (alias of `binary.text_section`) |
| `name` | `str` | `_setup_arch()` (`"x86"` or `"ARM"`) |
| `arch_info` | `ArchitectureInformation` | `_setup_arch()` |
| `disassembler` | `X86Disassembler` / `ArmDisassembler` | `_setup_arch()` |
| `ir_translator` | `X86Translator` / `ArmTranslator` | `_setup_arch()` |
| `ir_emulator` | `ReilEmulator` | `_setup_core_modules()` |
| `smt_solver` | `Z3Solver` / `CVC4Solver` / `None` | `_setup_core_modules()` |
| `smt_translator` | `SmtTranslator` / `None` | `_setup_core_modules()` |
| `bb_builder` | `CFGRecoverer` | `_setup_analysis_modules()` |
| `code_analyzer` | `CodeAnalyzer` / `None` | `_setup_analysis_modules()` |
| `gadget_finder` | `GadgetFinder` | `_setup_analysis_modules()` |
| `gadget_classifier` | `GadgetClassifier` | `_setup_analysis_modules()` |
| `gadget_verifier` | `GadgetVerifier` / `None` | `_setup_analysis_modules()` |
| `emulator` | `Emulator` | `_setup_analysis_modules()` |

`code_analyzer`, `gadget_verifier`, and `smt_translator` are `None` when no SMT solver is found.

Sources: [barf/barf.py:67-200]()

---

## Initialization sequence

**Internal call chain from `__init__` to fully initialized state**

```mermaid
flowchart TD
    init["__init__\n(filename, load_bin)"]
    open["open(filename)"]
    BinaryFile["BinaryFile(filename)"]
    _load["_load(arch_mode)"]
    _setup_arch["_setup_arch(arch_mode)"]
    _setup_x86["_setup_x86_arch()"]
    _setup_arm["_setup_arm_arch()"]
    _setup_core["_setup_core_modules()"]
    _setup_analysis["_setup_analysis_modules()"]
    load_binary["emulator.load_binary(binary)"]

    init --> open
    open --> BinaryFile
    open --> _load
    _load --> _setup_arch
    _setup_arch --> _setup_x86
    _setup_arch --> _setup_arm
    _load --> _setup_core
    _load --> _setup_analysis
    _load --> load_binary
```

Sources: [barf/barf.py:67-103]()

### `_setup_core_modules()`

Creates the `ReilEmulator`, attempts to instantiate either `Z3Solver` or `CVC4Solver` (controlled by the module-level `SMT_SOLVER` constant, defaulting to `"Z3"`), and if a solver is available, creates `SmtTranslator` and configures it with the architecture's alias mapper and register sizes.

[barf/barf.py:140-173]()

### `_setup_analysis_modules()`

Constructs all analysis objects from the already-initialized arch/emulator/solver objects:

- `bb_builder` = `CFGRecoverer(RecursiveDescent(disassembler, text_section, ir_translator, arch_info))`
- `code_analyzer` = `CodeAnalyzer(smt_solver, smt_translator, arch_info)` (if solver available)
- `gadget_classifier` = `GadgetClassifier(ir_emulator, arch_info)`
- `gadget_finder` = `GadgetFinder(disassembler, text_section, ir_translator, binary.architecture, binary.architecture_mode)`
- `gadget_verifier` = `GadgetVerifier(code_analyzer, arch_info)` (if solver available)
- `emulator` = `Emulator(arch_info, ir_emulator, ir_translator, disassembler)`

[barf/barf.py:174-200]()

---

## Public methods

### `open(filename)`

```
open(filename: str) -> None
```

Instantiates `BinaryFile`, sets `self.binary` and `self.text_section`, then calls `_load()` with the architecture mode read from the binary. This method is called automatically from `__init__` and can be called again to reload a different file into the same `BARF` instance.

[barf/barf.py:204-214]()

---

### `load_architecture(name, arch_info, disassembler, translator)`

```
load_architecture(
    name: str,
    arch_info: ArchitectureInformation,
    disassembler: Disassembler,
    translator: Translator
) -> None
```

Replaces the currently active architecture with a caller-supplied set of objects and re-runs `_setup_analysis_modules()`. Use this when you want to override the auto-detected architecture or work with a custom architecture without opening a binary file.

[barf/barf.py:216-232]()

---

### `disassemble(start, end, arch_mode)`

```
disassemble(
    start: int = None,
    end: int = None,
    arch_mode: int = None
) -> Iterator[(int, Instruction, int)]
```

Generator. Reads bytes from the `ir_emulator`'s memory starting at `start` (defaults to `binary.ea_start`) and ending at `end` (defaults to `binary.ea_end`). At each address it fetches up to `arch_info.max_instruction_size` bytes and passes them to `self.disassembler.disassemble()`. Stops early if the disassembler returns `None`.

Each iteration yields:
- `addr` — address of the instruction
- `asm_instr` — decoded instruction object
- `asm_instr.size` — byte size of the instruction

[barf/barf.py:253-283]()

---

### `translate(start, end, arch_mode)`

```
translate(
    start: int = None,
    end: int = None,
    arch_mode: int = None
) -> Iterator[(int, Instruction, list)]
```

Generator. Calls `disassemble()` internally and passes each `asm_instr` through `ir_translator.translate()`. The translator is reset once before the loop begins. Each iteration yields:
- `addr` — address of the native instruction
- `asm_instr` — decoded native instruction
- `reil_instrs` — list of `ReilInstruction` objects

This is typically the first method used when working with REIL:

```python
from barf import BARF
barf = BARF("binary")
for addr, asm, reil_instrs in barf.translate():
    for reil_instr in reil_instrs:
        print(reil_instr)
```

[barf/barf.py:234-251]()

---

### `recover_cfg(start, end, symbols, callback, arch_mode)`

```
recover_cfg(
    start: int = None,
    end: int = None,
    symbols: dict = None,
    callback: callable = None,
    arch_mode: int = None
) -> ControlFlowGraph
```

Recovers a single CFG starting from `start` (defaults to `binary.entry_point`). Internally calls `_load()` to reset modules to the requested `arch_mode`, then delegates to `_recover_cfg()`, which uses `bb_builder.build()` and wraps the result in a `ControlFlowGraph`.

The `symbols` parameter is a `dict` mapping address → `(name, size)`. The `callback` receives `(start_addr, name, size)` after the basic block builder begins each function.

[barf/barf.py:285-310]()

---

### `recover_cfg_all(entries, symbols, callback, arch_mode)`

```
recover_cfg_all(
    entries: list,
    symbols: dict = None,
    callback: callable = None,
    arch_mode: int = None
) -> list[ControlFlowGraph]
```

Recovers CFGs for multiple functions using a work-list algorithm. Starts from the addresses in `entries`, and each call to `_recover_cfg()` returns a set of discovered call targets (`calls`). Those are added to the work list if not already processed. Returns a list of `ControlFlowGraph` objects in discovery order.

[barf/barf.py:312-352]()

---

### `emulate(context, start, end, arch_mode, hooks, max_instrs, print_asm)`

```
emulate(
    context: dict = None,
    start: int = None,
    end: int = None,
    arch_mode: int = None,
    hooks: dict = None,
    max_instrs: int = None,
    print_asm: bool = False
) -> dict
```

Sets up the `ir_emulator` with registers and memory from `context`, then calls `emulator.emulate()` over the address range. Returns a dict with the resulting register state.

**`context` format:**

```python
context = {
    'registers': {'eax': 0, 'esp': 0x7fff0000},
    'memory':    {0x1000: 42}   # 4-byte writes
}
```

Note: memory values are written with a hard-coded size of 4 bytes. Only supports simple concrete emulation — for symbolic execution see [Symbolic Execution](#6.3).

Returns:
```python
{'registers': {'eax': ..., 'ebx': ..., ...}, 'memory': {}}
```

[barf/barf.py:382-430]()

---

## Data flow for common use cases

**Disassembly and REIL translation flow**

```mermaid
flowchart LR
    mem["ir_emulator.memory\n(byte store)"]
    fetch["__fetch_instr(addr)"]
    dis["disassembler.disassemble(encoding, addr)"]
    trans["ir_translator.translate(asm_instr)"]
    out["(addr, asm_instr, reil_instrs)"]

    mem --> fetch
    fetch --> dis
    dis --> trans
    trans --> out
```

Sources: [barf/barf.py:234-283](), [barf/barf.py:432-439]()

**CFG recovery flow**

```mermaid
flowchart LR
    entry["start address"]
    bb_builder["bb_builder\n(CFGRecoverer)"]
    rd["RecursiveDescent\n.build(start, end, symbols)"]
    bbs["basic blocks list"]
    cfg["ControlFlowGraph(bbs)"]
    calls["discovered call targets"]

    entry --> bb_builder
    bb_builder --> rd
    rd --> bbs
    rd --> calls
    bbs --> cfg
```

Sources: [barf/barf.py:285-380]()

---

## SMT solver selection

The active SMT solver is chosen by the module-level constant `SMT_SOLVER` in [barf/barf.py:59-61]():

| `SMT_SOLVER` value | Solver instantiated |
|---|---|
| `"Z3"` (default) | `Z3Solver` |
| `"CVC4"` | `CVC4Solver` |
| any other | Exception raised |

If the selected solver is not installed (`SmtSolverNotFound` raised), a warning is logged and `smt_solver`, `smt_translator`, `code_analyzer`, and `gadget_verifier` are left as `None`. All other functionality remains available.

[barf/barf.py:154-198]()

---

## Attribute reference diagram

**Mapping public attributes to their source classes**

```mermaid
flowchart TD
    BARF["BARF\n(barf/barf.py)"]

    subgraph "barf/core/binary.py"
        BF["BinaryFile"]
        MEM["Memory"]
    end

    subgraph "barf/arch/x86/"
        XD["X86Disassembler"]
        XT["X86Translator"]
        XI["X86ArchitectureInformation"]
    end

    subgraph "barf/arch/arm/"
        AD["ArmDisassembler"]
        AT["ArmTranslator"]
        AI["ArmArchitectureInformation"]
    end

    subgraph "barf/core/reil/emulator/"
        RE["ReilEmulator"]
    end

    subgraph "barf/core/smt/"
        Z3["Z3Solver"]
        CVC4["CVC4Solver"]
        ST["SmtTranslator"]
    end

    subgraph "barf/analysis/"
        CFG["CFGRecoverer"]
        CA["CodeAnalyzer"]
        GF["GadgetFinder"]
        GC["GadgetClassifier"]
        GV["GadgetVerifier"]
    end

    subgraph "barf/arch/emulator.py"
        EM["Emulator"]
    end

    BARF -- "binary" --> BF
    BARF -- "text_section" --> MEM
    BARF -- "disassembler" --> XD
    BARF -- "disassembler" --> AD
    BARF -- "ir_translator" --> XT
    BARF -- "ir_translator" --> AT
    BARF -- "arch_info" --> XI
    BARF -- "arch_info" --> AI
    BARF -- "ir_emulator" --> RE
    BARF -- "smt_solver" --> Z3
    BARF -- "smt_solver" --> CVC4
    BARF -- "smt_translator" --> ST
    BARF -- "bb_builder" --> CFG
    BARF -- "code_analyzer" --> CA
    BARF -- "gadget_finder" --> GF
    BARF -- "gadget_classifier" --> GC
    BARF -- "gadget_verifier" --> GV
    BARF -- "emulator" --> EM
```

Sources: [barf/barf.py:34-55](), [barf/barf.py:64-200]()

---

