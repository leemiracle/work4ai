# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [setup.py](setup.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)

</details>



This page introduces BARF as a binary analysis framework: its purpose, supported architectures, major capabilities, external dependencies, and a quick-start example. For details on the primary programmatic entry point, see the [BARF Class API](#2). For architecture-specific translation, see [Architecture Support](#4).

---

## What is BARF?

BARF (Binary Analysis and Reverse engineering Framework) is an open-source Python package for binary code analysis. It loads executable files (ELF, PE), lifts native instructions into an architecture-agnostic intermediate representation called REIL, and provides a set of analysis modules built on top of that IR.

The framework is scriptable and designed for human-assisted analysis, though it can also be fully automated. It is developed and maintained by Fundacion Dr. Manuel Sadosky.

Sources: [README.md:1-6](), [barf/barf.py:25-28]()

---

## Supported Architectures

| Architecture | Modes | Notes |
|---|---|---|
| x86 | 32-bit, 64-bit | Full translation coverage; SSE, AVX partial support |
| ARM | 32-bit ARM, Thumb | Full translation coverage |

Sources: [README.md:33-40](), [barf/barf.py:105-138]()

---

## Major Capabilities

| Capability | Description |
|---|---|
| **REIL translation** | Lifts native x86/ARM instructions to REIL IR |
| **Disassembly** | Iterates over instructions in an address range |
| **CFG recovery** | Recovers control-flow graphs using recursive descent or linear sweep |
| **Gadget analysis** | Finds, classifies, and verifies ROP gadgets |
| **Concrete emulation** | Executes REIL or native instructions in a software CPU |
| **SMT-based analysis** | Encodes code fragments as SMT formulae; interfaces with Z3/CVC4 |
| **Symbolic execution** | Path exploration using the `ReilSymbolicEmulator` |
| **Call graph recovery** | Recovers call graphs from binary functions |

Sources: [README.md:33-195](), [barf/barf.py:33-54]()

---

## Framework Structure

The codebase is divided into three major layers: **core**, **arch**, and **analysis**.

**BARF Component Map**

```mermaid
flowchart TD
    BARF["BARF\n(barf/barf.py)"]

    subgraph core["Core"]
        REIL["REIL IR\n(barf/core/reil/)"]
        SMT["SMT Interface\n(barf/core/smt/)"]
        BIN["BinaryFile\n(barf/core/binary/)"]
    end

    subgraph arch["Arch"]
        X86["x86\n(barf/arch/x86/)"]
        ARM["ARM\n(barf/arch/arm/)"]
        EMU["Emulator\n(barf/arch/emulator.py)"]
    end

    subgraph analysis["Analysis"]
        CFG["CFGRecoverer\n(barf/analysis/graphs/)"]
        GADGET["Gadgets\n(barf/analysis/gadgets/)"]
        CODEANA["CodeAnalyzer\n(barf/analysis/codeanalyzer.py)"]
    end

    subgraph tools["CLI Tools"]
        BARFCFG["BARFcfg"]
        BARFCG["BARFcg"]
        BARFGAD["BARFgadgets"]
        BARFRE["BARFreplay"]
    end

    BARF --> core
    BARF --> arch
    BARF --> analysis
    BARF --> tools
    arch --> core
    analysis --> core
    tools --> BARF
```

Sources: [barf/barf.py:33-54](), [README.md:173-194]()

---

## External Dependencies

| Dependency | Role | Required? |
|---|---|---|
| [Capstone](http://www.capstone-engine.org) | Native instruction disassembly (x86, ARM) | Yes |
| Z3 | SMT solver for constraint checking and gadget verification | One of Z3/CVC4 |
| CVC4 | Alternative SMT solver | One of Z3/CVC4 |
| PyAsmJIT | JIT for x86_64/ARM; used to validate REIL translations | For testing only |
| Graphviz | Rendering CFG/CG output as PDF/PNG | For graph output |
| pefile | Loading PE binaries | Yes (via pip) |
| pyelftools | Loading ELF binaries | Yes (via pip) |
| pyparsing | REIL and ARM instruction parsing | Yes (via pip) |
| networkx | Graph data structures (CFG, CG) | Yes (via pip) |

Sources: [setup.py:15-24](), [README.md:44-66]()

---

## Installation

```bash
sudo python setup.py install
```

Or for a local install:

```bash
python setup.py install --user
```

The four CLI tools (`BARFcfg`, `BARFcg`, `BARFgadgets`, `BARFreplay`) are registered as `console_scripts` in `setup.py` and become available on `PATH` after installation.

Sources: [setup.py:41-48](), [README.md:50-66]()

---

## Quick-Start Example

### Translate Instructions to REIL

```python
from barf import BARF

barf = BARF("examples/misc/samples/bin/branch4.x86")

for addr, asm_instr, reil_instrs in barf.translate():
    print("{:#x} {}".format(addr, asm_instr))
    for reil_instr in reil_instrs:
        print("\t{}".format(reil_instr))
```

### Recover a CFG

```python
cfg = barf.recover_cfg()
cfg.save("branch4.x86_cfg")
```

### SMT-Based Constraint Analysis

```python
barf = BARF("examples/misc/samples/bin/constraint1.x86")

for addr, asm_instr, reil_instrs in barf.translate(0x80483ed, 0x8048401):
    for reil_instr in reil_instrs:
        barf.code_analyzer.add_instruction(reil_instr)

ebp = barf.code_analyzer.get_register_expr("ebp", mode="post")
a = barf.code_analyzer.get_memory_expr(ebp-0x8, 4, mode="pre")
b = barf.code_analyzer.get_memory_expr(ebp-0xc, 4, mode="pre")

for constr in [a >= 2, a <= 100, b >= 2, b <= 100]:
    barf.code_analyzer.add_constraint(constr)

if barf.code_analyzer.check() == 'sat':
    print(barf.code_analyzer.get_expr_value(a))
```

Sources: [README.md:68-167]()

---

## How the BARF Class Wires the System

**BARF Initialization Data Flow**

```mermaid
flowchart LR
    filename["filename (str)"]
    BinaryFile["BinaryFile"]
    arch_setup["_setup_arch()"]
    core_setup["_setup_core_modules()"]
    analysis_setup["_setup_analysis_modules()"]

    X86Disassembler["X86Disassembler"]
    X86Translator["X86Translator"]
    ArmDisassembler["ArmDisassembler"]
    ArmTranslator["ArmTranslator"]

    ReilEmulator["ReilEmulator"]
    Z3Solver["Z3Solver / CVC4Solver"]
    SmtTranslator["SmtTranslator"]

    CFGRecoverer["CFGRecoverer"]
    CodeAnalyzer["CodeAnalyzer"]
    GadgetFinder["GadgetFinder"]
    GadgetClassifier["GadgetClassifier"]
    GadgetVerifier["GadgetVerifier"]
    Emulator["Emulator"]

    filename --> BinaryFile
    BinaryFile --> arch_setup
    arch_setup --> X86Disassembler
    arch_setup --> X86Translator
    arch_setup --> ArmDisassembler
    arch_setup --> ArmTranslator
    arch_setup --> core_setup
    core_setup --> ReilEmulator
    core_setup --> Z3Solver
    core_setup --> SmtTranslator
    core_setup --> analysis_setup
    analysis_setup --> CFGRecoverer
    analysis_setup --> CodeAnalyzer
    analysis_setup --> GadgetFinder
    analysis_setup --> GadgetClassifier
    analysis_setup --> GadgetVerifier
    analysis_setup --> Emulator
```

Sources: [barf/barf.py:67-200]()

When `BARF("somefile")` is called:
1. `BinaryFile` loads and parses the executable ([barf/barf.py:211]()).
2. `_setup_arch()` selects x86 or ARM components based on the detected binary format ([barf/barf.py:105-138]()).
3. `_setup_core_modules()` instantiates `ReilEmulator`, and optionally `Z3Solver`/`CVC4Solver` and `SmtTranslator` ([barf/barf.py:140-172]()).
4. `_setup_analysis_modules()` instantiates `CFGRecoverer`, `CodeAnalyzer`, `GadgetFinder`, `GadgetClassifier`, `GadgetVerifier`, and `Emulator` ([barf/barf.py:174-200]()).

---

## CLI Tools Summary

Four command-line tools are built on top of the `BARF` class. For detailed documentation see [BARFcfg and BARFcg](#7.1), [BARFgadgets](#7.2), and [BARFreplay](#7.3).

| Tool | Entry Point | Purpose |
|---|---|---|
| `BARFcfg` | `barf.tools.cfg.cfg:main` | Recover and render control-flow graphs |
| `BARFcg` | `barf.tools.cg.cg:main` | Recover and render call graphs |
| `BARFgadgets` | `barf.tools.gadgets.gadgets:main` | Find, classify, and verify ROP gadgets |
| `BARFreplay` | `barf.tools.replay.replay:main` | Replay x86 execution traces |

Sources: [setup.py:41-48](), [README.md:196-312]()

---

## Key Classes at a Glance

| Class | File | Role |
|---|---|---|
| `BARF` | `barf/barf.py` | Top-level framework entry point |
| `BinaryFile` | `barf/core/binary/` | Loads ELF/PE binary formats |
| `X86Disassembler` | `barf/arch/x86/disassembler.py` | Capstone-backed x86 disassembly |
| `ArmDisassembler` | `barf/arch/arm/disassembler.py` | Capstone-backed ARM/Thumb disassembly |
| `X86Translator` | `barf/arch/x86/translator.py` | x86 → REIL translation |
| `ArmTranslator` | `barf/arch/arm/translator.py` | ARM → REIL translation |
| `ReilEmulator` | `barf/core/reil/emulator/` | Concrete REIL execution engine |
| `Emulator` | `barf/arch/emulator.py` | Native-to-REIL bridge emulator |
| `SmtTranslator` | `barf/core/smt/smttranslator.py` | REIL → SMT formula translation |
| `Z3Solver` / `CVC4Solver` | `barf/core/smt/smtsolver.py` | SMT solver backends |
| `CFGRecoverer` | `barf/analysis/graphs/controlflowgraph.py` | Control-flow graph recovery |
| `CodeAnalyzer` | `barf/analysis/codeanalyzer.py` | High-level SMT analysis API |
| `GadgetFinder` | `barf/analysis/gadgets/` | ROP gadget search |
| `GadgetClassifier` | `barf/analysis/gadgets/` | ROP gadget classification via emulation |
| `GadgetVerifier` | `barf/analysis/gadgets/` | ROP gadget verification via SMT |

Sources: [barf/barf.py:33-54]()

---

# Page: BARF Class API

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

# Page: REIL Intermediate Language

# REIL Intermediate Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/__init__.py](barf/__init__.py)
- [barf/arch/__init__.py](barf/arch/__init__.py)
- [barf/core/reil/__init__.py](barf/core/reil/__init__.py)
- [barf/core/reil/builder.py](barf/core/reil/builder.py)
- [barf/core/reil/container.py](barf/core/reil/container.py)
- [barf/core/reil/emulator/__init__.py](barf/core/reil/emulator/__init__.py)
- [barf/core/reil/helpers.py](barf/core/reil/helpers.py)
- [barf/core/reil/parser.py](barf/core/reil/parser.py)
- [barf/core/reil/reil.py](barf/core/reil/reil.py)
- [barf/utils/utils.py](barf/utils/utils.py)

</details>



## Purpose and Scope

This page provides an overview of BARF's internal intermediate representation (IR): the REIL language. It explains what REIL is, why it exists, and how the subsystem is organized within the codebase. Detailed documentation for each component is split across sub-pages:

- For instruction mnemonics, operand types, and the `ReilBuilder` factory — see [REIL Instructions and Mnemonics](#3.1)
- For text-format parsing of REIL instructions — see [REIL Parser](#3.2)
- For `ReilSequence`, `ReilContainer`, address encoding, and utility classes — see [REIL Container and Address Utilities](#3.3)

---

## What REIL Is

REIL (Reverse Engineering Intermediate Language) is a low-level, architecture-neutral instruction set used as BARF's internal representation of machine code. Every native instruction (x86, x86-64, ARM) is translated into one or more REIL instructions before any analysis takes place.

All algorithms in BARF — control-flow recovery, emulation, SMT-based analysis, gadget classification, taint tracking — operate on REIL rather than on native machine instructions. This decouples analysis logic from architecture-specific encoding details.

The REIL design used in BARF is based on the academic paper *"REIL: A platform-independent intermediate representation of disassembled code for static code analysis."* BARF adds a small set of extensions (signed arithmetic, sign-extension) on top of the original specification.

Sources: [barf/core/reil/reil.py:25-52]()

---

## Instruction Format

Every REIL instruction has exactly three operands:

```
mnemonic oprnd1, oprnd2, oprnd3
```

Operands can be:
- **registers** (`ReilRegisterOperand`) — native CPU registers or temporary IR registers
- **immediates** (`ReilImmediateOperand`) — integer constants
- **empty** (`ReilEmptyOperand`) — placeholder when an operand slot is unused

Each operand carries a **size in bits** (e.g. 8, 16, 32, 64). The textual display form adds a size qualifier when `DISPLAY_SIZE` is enabled:

```
add  [DWORD eax, DWORD t0, QWORD t1]
str  [DWORD ebx, EMPTY, DWORD t0]
```

Sources: [barf/core/reil/reil.py:218-343](), [barf/core/reil/reil.py:364-551]()

---

## Mnemonic Categories

| Category | Mnemonics |
|---|---|
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `BSH` |
| Bitwise | `AND`, `OR`, `XOR` |
| Data Transfer | `LDM`, `STM`, `STR` |
| Conditional | `BISZ`, `JCC` |
| Other | `UNKN`, `UNDEF`, `NOP` |
| Extensions | `SEXT`, `SDIV`, `SMOD`, `SMUL` |

The extension mnemonics are BARF additions to the original REIL specification and handle signed arithmetic that the base set cannot express without multi-instruction workarounds.

Sources: [barf/core/reil/reil.py:61-215]()

---

## Subsystem Map

The following diagram shows the files and classes that make up the REIL subsystem, and how they relate to each other and to the rest of BARF.

**REIL Subsystem — Code Entity Relationships**

```mermaid
graph TD
    subgraph "barf/core/reil/"
        reil["reil.py\nReilMnemonic\nReilInstruction\nReilOperand\nReilImmediateOperand\nReilRegisterOperand\nReilEmptyOperand\nReilLabel"]
        builder["builder.py\nReilBuilder"]
        parser["parser.py\nReilParser"]
        container["container.py\nReilSequence\nReilContainer"]
        helpers["helpers.py\nsplit_address\nto_reil_address\nto_asm_address"]
    end

    subgraph "barf/utils/"
        utils["utils.py\nVariableNamer\nExecutionCache"]
    end

    builder -->|"creates ReilInstruction"| reil
    parser -->|"builds via ReilBuilder"| builder
    container -->|"stores ReilSequence of ReilInstruction"| reil
    container -->|"uses address helpers"| helpers
    helpers -->|"address encoding"| container

    subgraph "Consumers"
        translator["arch translators\n(x86, ARM)"]
        emulator["ReilEmulator\nReilCpu"]
        smt["SmtTranslator"]
        cfg["CFGRecoverer"]
    end

    translator -->|"produces"| container
    emulator -->|"executes"| reil
    smt -->|"reads"| reil
    cfg -->|"reads"| container
    utils -->|"used by translators\nand smt"| translator
```

Sources: [barf/core/reil/reil.py](), [barf/core/reil/builder.py](), [barf/core/reil/parser.py](), [barf/core/reil/container.py](), [barf/core/reil/helpers.py](), [barf/utils/utils.py]()

---

## REIL Address Encoding

A key design detail is how REIL addresses embed both the native assembly address and an intra-sequence offset into a single integer. Because a single native instruction can expand into many REIL instructions, each REIL instruction needs a unique address that also encodes which native instruction it belongs to.

**REIL Address Bit Layout**

```mermaid
packet-beta
  title "32-bit REIL Address"
  0-23: "Assembly address (bits 31..8)"
  24-31: "Intra-sequence offset (bits 7..0)"
```

The three helper functions in `barf/core/reil/helpers.py` manage this encoding:

| Function | Operation |
|---|---|
| `to_reil_address(asm_addr, offset)` | `(asm_addr << 8) \| (offset & 0xff)` |
| `split_address(reil_addr)` | Returns `(reil_addr >> 8, reil_addr & 0xff)` |
| `to_asm_address(reil_addr)` | `reil_addr >> 8` |

Sources: [barf/core/reil/helpers.py:26-35]()

---

## Data Flow Through the REIL Subsystem

The diagram below shows the lifecycle of a native instruction as it is translated and consumed by BARF's analysis components.

**REIL Data Flow**

```mermaid
flowchart LR
    native["Native instruction\n(x86 / ARM bytes)"]
    disasm["Architecture Disassembler\n(Capstone)"]
    trans["Architecture Translator\n(X86Translator / ArmTranslator)"]
    seq["ReilSequence\n(container.py)"]
    cont["ReilContainer\n(container.py)"]

    native --> disasm --> trans
    trans -->|"gen_add / gen_str / ...\nvia ReilBuilder"| seq
    seq --> cont

    cont --> emu["ReilEmulator\n(emulator/)"]
    cont --> smt["SmtTranslator\n(analysis/smt)"]
    cont --> cfg["CFGRecoverer\n(analysis/graphs)"]
    cont --> gadget["GadgetClassifier\n(analysis/gadgets)"]
```

Sources: [barf/core/reil/container.py](), [barf/core/reil/builder.py](), [barf/core/reil/reil.py]()

---

## Package Layout

```
barf/core/reil/
├── __init__.py        # re-exports everything from reil.py
├── reil.py            # ReilMnemonic, ReilInstruction, operand classes, ReilLabel
├── builder.py         # ReilBuilder — static factory methods for each mnemonic
├── parser.py          # ReilParser — pyparsing-based text → ReilInstruction
├── container.py       # ReilSequence, ReilContainer
└── helpers.py         # split_address, to_reil_address, to_asm_address

barf/utils/utils.py    # VariableNamer, ExecutionCache (shared by REIL subsystem)
```

The `__init__.py` uses a star-import from `reil.py`, so all public classes (`ReilMnemonic`, `ReilInstruction`, `ReilImmediateOperand`, `ReilRegisterOperand`, `ReilEmptyOperand`, `ReilLabel`) are accessible directly from `barf.core.reil`.

Sources: [barf/core/reil/__init__.py](), [barf/core/reil/reil.py]()

---

## Relationship to the Rest of BARF

REIL is the connective tissue between all major BARF subsystems. The table below summarises the role each consumer plays:

| Consumer | How It Uses REIL |
|---|---|
| Architecture translators (see [Architecture Support](#4)) | Produce `ReilSequence` objects from native instructions |
| `ReilEmulator` / `ReilCpu` (see [REIL Emulator](#6.1)) | Interprets `ReilInstruction` objects concretely |
| `SmtTranslator` (see [SMT-based Code Analysis](#5.2)) | Converts `ReilInstruction` into SMT formulae |
| `CFGRecoverer` (see [Control Flow and Call Graph Analysis](#5.1)) | Follows `JCC` / `STR` instructions to build graphs |
| `GadgetClassifier` (see [Gadget Analysis](#5.3)) | Emulates REIL sequences to classify ROP gadgets |
| `ReilSymbolicEmulator` (see [Symbolic Execution](#6.3)) | Path-explores REIL sequences symbolically |

---

# Page: REIL Instructions and Mnemonics

# REIL Instructions and Mnemonics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/core/reil/builder.py](barf/core/reil/builder.py)
- [barf/core/reil/reil.py](barf/core/reil/reil.py)

</details>



## Purpose and Scope

This page documents the core data structures and enumerations that define the REIL intermediate language as implemented in BARF: the `ReilMnemonic` enum, the `ReilInstruction` class, the four operand types, and the `ReilBuilder` factory class. These are the fundamental building blocks used throughout the framework wherever REIL is produced, consumed, or analyzed.

For how REIL instructions are organized by address into sequences and containers, see [REIL Container and Address Utilities](#3.3). For how native assembly is translated *into* REIL, see [Translation Framework](#4.1). For how REIL is parsed from text, see [REIL Parser](#3.2). For how REIL is executed, see [REIL Emulator](#6.1).

All primary definitions live in [barf/core/reil/reil.py]() and [barf/core/reil/builder.py]().

---

## Instruction Format

Every REIL instruction has exactly three operands, following the format:

```
mnemonic  oprnd1, oprnd2, oprnd3
```

The third operand is typically the destination. Instructions that use fewer than three operands fill the unused slots with `ReilEmptyOperand` instances. This fixed-width format simplifies analysis passes that operate uniformly across all instruction types.

**Printed form example:**

```
add  [DWORD eax, DWORD 0x1, QWORD t0]
```

The `DISPLAY_SIZE` flag in [barf/core/reil/reil.py:58]() controls whether size annotations appear in the string representation.

Sources: [barf/core/reil/reil.py:25-52](), [barf/core/reil/reil.py:307-342]()

---

## ReilMnemonic Enumeration

`ReilMnemonic` is defined in [barf/core/reil/reil.py:61-98]() as a plain class with integer class attributes, one per mnemonic. The `REIL_MNEMONICS` tuple at [barf/core/reil/reil.py:182-215]() enumerates all valid values and is used by `ReilInstruction.mnemonic.setter` to validate assignments.

### Mnemonic Categories

| Category | Mnemonics | Integer Values |
|---|---|---|
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `BSH` | 1–6 |
| Bitwise | `AND`, `OR`, `XOR` | 7–9 |
| Data Transfer | `LDM`, `STM`, `STR` | 10–12 |
| Conditional | `BISZ`, `JCC` | 13–14 |
| Other | `UNKN`, `UNDEF`, `NOP` | 15–17 |
| Extensions | `SEXT`, `SDIV`, `SMOD`, `SMUL` | 18–21 |

### Instruction Semantics

**Arithmetic Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `ADD` | src1, src2, dst | `dst = src1 + src2` (unsigned) |
| `SUB` | src1, src2, dst | `dst = src1 - src2` (unsigned) |
| `MUL` | src1, src2, dst | `dst = src1 * src2` (unsigned) |
| `DIV` | src1, src2, dst | `dst = src1 / src2` (unsigned) |
| `MOD` | src1, src2, dst | `dst = src1 % src2` (unsigned) |
| `BSH` | src1, src2, dst | `dst = src1 << src2` if src2 ≥ 0; `dst = src1 >> |src2|` if src2 < 0 |

**Bitwise Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `AND` | src1, src2, dst | `dst = src1 & src2` |
| `OR` | src1, src2, dst | `dst = src1 \| src2` |
| `XOR` | src1, src2, dst | `dst = src1 ^ src2` |

**Data Transfer Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `LDM` | src, EMPTY, dst | `dst = Memory[src]` (load from memory) |
| `STM` | src, EMPTY, dst | `Memory[dst] = src` (store to memory) |
| `STR` | src, EMPTY, dst | `dst = src` (register-to-register copy) |

**Conditional Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `BISZ` | src, EMPTY, dst | `dst = (src == 0) ? 1 : 0` |
| `JCC` | src, EMPTY, dst | if `src != 0`, jump to `dst` |

**Other Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `UNKN` | EMPTY, EMPTY, EMPTY | Marks an untranslatable native instruction |
| `UNDEF` | EMPTY, EMPTY, EMPTY | Marks a value as undefined (e.g., undefined flags) |
| `NOP` | EMPTY, EMPTY, EMPTY | No operation |

**Extension Instructions**

| Mnemonic | Operands | Semantics |
|---|---|---|
| `SEXT` | src, EMPTY, dst | Sign-extend `src` into wider `dst` |
| `SDIV` | src1, src2, dst | `dst = src1 / src2` (signed) |
| `SMOD` | src1, src2, dst | `dst = src1 % src2` (signed) |
| `SMUL` | src1, src2, dst | `dst = src1 * src2` (signed) |

### String Conversion

`ReilMnemonic` provides two static methods for serialization:

- `ReilMnemonic.to_string(mnemonic)` — returns the lowercase string name (e.g., `"add"`) [barf/core/reil/reil.py:99-138]()
- `ReilMnemonic.from_string(string)` — returns the integer constant from a lowercase string [barf/core/reil/reil.py:140-179]()

Both methods use plain dictionaries and raise a `KeyError` for unknown inputs.

**Diagram: ReilMnemonic class and its string conversion methods**

```mermaid
classDiagram
    class ReilMnemonic {
        +int ADD
        +int SUB
        +int MUL
        +int DIV
        +int MOD
        +int BSH
        +int AND
        +int OR
        +int XOR
        +int LDM
        +int STM
        +int STR
        +int BISZ
        +int JCC
        +int UNKN
        +int UNDEF
        +int NOP
        +int SEXT
        +int SDIV
        +int SMOD
        +int SMUL
        +to_string(mnemonic)$ str
        +from_string(string)$ int
    }
    class REIL_MNEMONICS {
        <<tuple>>
        "all 21 valid mnemonic ints"
    }
    ReilMnemonic --> REIL_MNEMONICS : "validated against"
```

Sources: [barf/core/reil/reil.py:61-215]()

---

## ReilInstruction

`ReilInstruction` ([barf/core/reil/reil.py:218-362]()) is the concrete representation of a single REIL instruction. It uses `__slots__` to reduce memory overhead.

### Fields

| Field | Type | Description |
|---|---|---|
| `_mnemonic` | `int` (from `ReilMnemonic`) | The instruction's opcode |
| `_operands` | `list[ReilOperand]` (length 3) | The three operands; defaults to `[ReilEmptyOperand()] * 3` |
| `_address` | `int` or `None` | REIL address (see [REIL Container and Address Utilities](#3.3)) |
| `_comment` | `str` or `None` | Optional human-readable annotation |

### Properties

- `mnemonic` / `mnemonic_str` — get the mnemonic integer or its string form
- `operands` — get/set the operand list; setter enforces `len == 3`
- `address` — get/set the REIL address
- `comment` — get/set the annotation string

The `mnemonic` setter validates the value against `REIL_MNEMONICS` and raises an exception for unknown values [barf/core/reil/reil.py:256-263]().

### String and Repr Format

`__str__` renders as:

```
add  [DWORD eax, DWORD 0x1, QWORD t0]
```

`__repr__` prepends the address in `{asm_addr:#08x}:{reil_offset:#02x}` format when an address is set [barf/core/reil/reil.py:338-342]().

**Diagram: ReilInstruction and its dependencies**

```mermaid
classDiagram
    class ReilInstruction {
        -int _mnemonic
        -list _operands
        -int _address
        -str _comment
        +mnemonic
        +mnemonic_str
        +operands
        +address
        +comment
        +__str__()
        +__repr__()
        +__hash__()
        +__getstate__()
        +__setstate__()
    }
    class ReilMnemonic {
        +to_string()$
        +from_string()$
    }
    class ReilEmptyOperand {
        +__str__() "EMPTY"
    }
    class ReilImmediateOperand {
        -int _immediate
        +immediate
    }
    class ReilRegisterOperand {
        -str _name
        +name
    }
    class ReilOperand {
        -int _size
        +size
    }

    ReilInstruction --> ReilMnemonic : "uses for mnemonic validation"
    ReilInstruction "1" *-- "3" ReilOperand : "_operands"
    ReilOperand <|-- ReilEmptyOperand
    ReilOperand <|-- ReilImmediateOperand
    ReilOperand <|-- ReilRegisterOperand
```

Sources: [barf/core/reil/reil.py:218-362]()

---

## Operand Types

All operands inherit from the abstract base class `ReilOperand` ([barf/core/reil/reil.py:364-411]()), which carries a single `_size` field (in bits).

### ReilOperand (base)

| Field | Description |
|---|---|
| `size` | Width in bits (e.g., `8`, `16`, `32`, `64`). `None` means unknown/unset. |

`__eq__` and `__hash__` are defined, making operands usable as dictionary keys.

### ReilImmediateOperand

Defined at [barf/core/reil/reil.py:413-467]().

| Field | Description |
|---|---|
| `_immediate` | The raw integer value |

The `immediate` property returns `_immediate & (2**size - 1)`, masking the value to the declared bit width. Raises an exception if `size` is not set. Constructed as:

```python
ReilImmediateOperand(0x1234, size=32)
```

### ReilRegisterOperand

Defined at [barf/core/reil/reil.py:470-515]().

| Field | Description |
|---|---|
| `_name` | String name of the register (e.g., `"eax"`, `"t0"`) |

Used for both architectural registers (e.g., `eax`) and REIL temporaries (e.g., `t0`). Constructed as:

```python
ReilRegisterOperand("eax", size=32)
```

### ReilEmptyOperand

Defined at [barf/core/reil/reil.py:518-536]().

Represents an absent operand slot. Always has `size=None`. Renders as the string `"EMPTY"`. Equality is purely type-based — any two `ReilEmptyOperand` instances are equal.

### ReilLabel

Defined at [barf/core/reil/reil.py:539-551]().

| Field | Description |
|---|---|
| `_name` | Label name string |

`ReilLabel` is **not** a `ReilOperand` subclass. It is used during instruction sequence construction (within translators) as a symbolic jump target before addresses are resolved. It renders as `"name:"`. It does not appear in finalized `ReilInstruction` operand lists.

**Diagram: Operand type hierarchy and key attributes**

```mermaid
classDiagram
    class ReilOperand {
        -int _size
        +size : int
        +__eq__()
        +__hash__()
        +__getstate__()
        +__setstate__()
    }
    class ReilImmediateOperand {
        -int _immediate
        +immediate : int
        +__str__() "hex(value)"
    }
    class ReilRegisterOperand {
        -str _name
        +name : str
        +__str__() "name"
    }
    class ReilEmptyOperand {
        +__str__() "EMPTY"
        +__eq__() "type check only"
    }
    class ReilLabel {
        -str _name
        +name : str
        +__str__() "name:"
    }

    ReilOperand <|-- ReilImmediateOperand
    ReilOperand <|-- ReilRegisterOperand
    ReilOperand <|-- ReilEmptyOperand
    ReilLabel ..|> ReilLabel : "not a ReilOperand subclass"
```

Sources: [barf/core/reil/reil.py:364-551]()

---

## ReilBuilder

`ReilBuilder` ([barf/core/reil/builder.py:32-220]()) provides a collection of static factory methods that construct `ReilInstruction` objects. It removes the need to manually instantiate and configure instructions. All methods enforce size constraints via `assert` statements.

### Factory Method Summary

**Arithmetic** — all require `src1.size == src2.size`

| Method | Mnemonic | Signature |
|---|---|---|
| `gen_add` | `ADD` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_sub` | `SUB` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_mul` | `MUL` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_div` | `DIV` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_mod` | `MOD` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_bsh` | `BSH` | `(src1, src2, dst) -> ReilInstruction` |

**Bitwise** — all require `src1.size == src2.size`

| Method | Mnemonic | Signature |
|---|---|---|
| `gen_and` | `AND` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_or` | `OR` | `(src1, src2, dst) -> ReilInstruction` |
| `gen_xor` | `XOR` | `(src1, src2, dst) -> ReilInstruction` |

**Data Transfer** — middle operand is automatically set to `ReilEmptyOperand()`

| Method | Mnemonic | Signature |
|---|---|---|
| `gen_ldm` | `LDM` | `(src, dst) -> ReilInstruction` |
| `gen_stm` | `STM` | `(src, dst) -> ReilInstruction` |
| `gen_str` | `STR` | `(src, dst) -> ReilInstruction` |

**Conditional** — middle operand is automatically set to `ReilEmptyOperand()`

| Method | Mnemonic | Signature |
|---|---|---|
| `gen_bisz` | `BISZ` | `(src, dst) -> ReilInstruction` |
| `gen_jcc` | `JCC` | `(src, dst) -> ReilInstruction` |

**Other** — all operands are `ReilEmptyOperand()`

| Method | Mnemonic | Signature |
|---|---|---|
| `gen_unkn` | `UNKN` | `() -> ReilInstruction` |
| `gen_undef` | `UNDEF` | `() -> ReilInstruction` |
| `gen_nop` | `NOP` | `() -> ReilInstruction` |

**Extensions**

| Method | Mnemonic | Signature | Constraint |
|---|---|---|---|
| `gen_sext` | `SEXT` | `(src, dst) -> ReilInstruction` | `src.size <= dst.size` |
| `gen_sdiv` | `SDIV` | `(src1, src2, dst) -> ReilInstruction` | `src1.size == src2.size` |
| `gen_smod` | `SMOD` | `(src1, src2, dst) -> ReilInstruction` | `src1.size == src2.size` |
| `gen_smul` | `SMUL` | `(src1, src2, dst) -> ReilInstruction` | `src1.size == src2.size` |

### Internal `build` Helper

All factory methods delegate to the private `build` static method at [barf/core/reil/builder.py:211-220](), which creates a `ReilInstruction`, sets its `mnemonic`, and assigns the three-element `operands` list.

**Diagram: ReilBuilder factory method dispatch**

```mermaid
flowchart TD
    gen_add["gen_add(src1,src2,dst)"]
    gen_sub["gen_sub(src1,src2,dst)"]
    gen_ldm["gen_ldm(src,dst)"]
    gen_jcc["gen_jcc(src,dst)"]
    gen_nop["gen_nop()"]
    gen_sext["gen_sext(src,dst)"]
    build["build(mnemonic, oprnd1, oprnd2, oprnd3)"]
    ReilInstruction["ReilInstruction\n.mnemonic = mnemonic\n.operands = [oprnd1, oprnd2, oprnd3]"]

    gen_add --> build
    gen_sub --> build
    gen_ldm --> build
    gen_jcc --> build
    gen_nop --> build
    gen_sext --> build
    build --> ReilInstruction
```

Sources: [barf/core/reil/builder.py:32-220]()

---

## Size Annotations in String Output

When `DISPLAY_SIZE = True` (the default), `ReilInstruction.__str__` prefixes each operand with a size label. The mapping is defined inline in [barf/core/reil/reil.py:311-327]():

| Bits | Label |
|---|---|
| 256 | `DDQWORD` |
| 128 | `DQWORD` |
| 72 | `POINTER` |
| 64 | `QWORD` |
| 40 | `POINTER` |
| 32 | `DWORD` |
| 16 | `WORD` |
| 8 | `BYTE` |
| 1 | `BIT` |
| `None` | `UNK` |

`ReilEmptyOperand` instances are printed without a size prefix.

Sources: [barf/core/reil/reil.py:307-336]()

---

# Page: REIL Parser

# REIL Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/__init__.py](barf/__init__.py)
- [barf/arch/__init__.py](barf/arch/__init__.py)
- [barf/core/reil/__init__.py](barf/core/reil/__init__.py)
- [barf/core/reil/builder.py](barf/core/reil/builder.py)
- [barf/core/reil/emulator/__init__.py](barf/core/reil/emulator/__init__.py)
- [barf/core/reil/parser.py](barf/core/reil/parser.py)
- [barf/core/reil/reil.py](barf/core/reil/reil.py)

</details>



## Purpose and Scope

This page documents `ReilParser`, the component responsible for converting REIL instruction strings into `ReilInstruction` objects. It covers the `pyparsing`-based grammar, the two parse action callbacks, the in-memory parse cache, and how to use the `parse()` entry point.

This page is about parsing REIL text into instruction objects. For a description of the instruction and operand types themselves, see [REIL Instructions and Mnemonics](#3.1). For information on how instructions are organized into sequences and containers, see [REIL Container and Address Utilities](#3.3).

---

## Overview

The parser lives in [barf/core/reil/parser.py]() and is self-contained. It defines a `pyparsing` grammar at module level as a set of global `ParserElement` objects, then wraps them in the `ReilParser` class which adds a string-keyed cache to avoid re-parsing identical input.

The output of a successful parse is a list of `ReilInstruction` objects populated with `ReilImmediateOperand`, `ReilRegisterOperand`, or `ReilEmptyOperand` instances.

---

## Instruction Text Format

The grammar expects instructions in this format:

```
mnemonic [operand1, operand2, operand3]
```

Operands may be prefixed with a size qualifier. Examples from the module docstring:

```
add t0, t1, t2
add eax, t0, t1
str ebx, e, t0
str ebx (32), e, t0 (32)
```

The empty operand is written as `e` or `empty`. The parser is case-insensitive; all input is lowercased before processing.

---

## Grammar Structure

**Grammar elements** (all defined at module scope in [barf/core/reil/parser.py:127-184]()):

| Element | pyparsing construct | Matches |
|---|---|---|
| `comma` | `Literal(",")` | Literal comma separator |
| `hex_num` | `Combine("0x" + Word(...))` | Hex literals like `0x1a2b` |
| `dec_num` | `Word("0123456789")` | Decimal integer strings |
| `immediate` | `Optional("-") + Or([hex_num, dec_num])` | Signed or unsigned integers |
| `register` | `Word(alphanums)` | Any alphanumeric token |
| `mnemonic` | `Or([Literal("add"), ...])` | All known REIL mnemonics plus `ret` |
| `size` | `Or([Literal("pointer"), ...])` | Size qualifier keywords |
| `operand` | `Optional(size) + Or([immediate, register])` | A size-qualified immediate or register |
| `instruction` | `mnemonic + "[" + operand × 3 + "]"` | Full REIL instruction string |

The `operand` element has `parse_operand` set as its parse action, and `instruction` has `parse_instruction` set as its parse action.

**Size qualifier mappings** (from `parse_operand` [barf/core/reil/parser.py:77-86]()):

| Keyword | Bit width |
|---|---|
| `bit` | 1 |
| `byte` | 8 |
| `word` | 16 |
| `dword` | 32 |
| `qword` | 64 |
| `dqword` | 128 |
| `pointer` | 40 |

Sources: [barf/core/reil/parser.py:127-184]()

---

## Grammar and Parse Action Flow

**Parse flow: string → ReilInstruction**

```mermaid
flowchart TD
    A["Input string\ne.g. \"str DWORD eax, EMPTY e, DWORD t0\""]
    B["instruction.parseString(instr_lower)"]
    C["operand.setParseAction → parse_operand()"]
    D{{"Token type?"}}
    E["ReilImmediateOperand(imm)"]
    F["ReilEmptyOperand()"]
    G["ReilRegisterOperand(name)"]
    H["Set .size from size qualifier"]
    I["parse_instruction()"]
    J["ReilMnemonic.from_string(tokens[\"mnemonic\"])"]
    K["ReilBuilder.build(mnemonic, op1, op2, op3)"]
    L["ReilInstruction (fully populated)"]

    A --> B
    B --> C
    C --> D
    D -->|"\"immediate\" in tokens"| E
    D -->|"register == 'e' or 'empty'"| F
    D -->|"other register name"| G
    E --> H
    G --> H
    H --> I
    F --> I
    I --> J
    J --> K
    K --> L
```

Sources: [barf/core/reil/parser.py:74-123]()

---

## Parse Action Functions

### `parse_operand`

[barf/core/reil/parser.py:74-109]()

Called by pyparsing for every matched `operand` element. It receives the matched token dict and returns a single-element list containing the constructed operand object.

- If `"immediate"` is in tokens: constructs `ReilImmediateOperand`. Detects base from `0x` prefix.
- If `"register"` is in tokens and value is `"e"` or `"empty"`: constructs `ReilEmptyOperand` and sets its size to `0`.
- If `"register"` is in tokens (any other value): constructs `ReilRegisterOperand`.
- If `"size"` is in tokens: sets `.size` on the constructed operand using the size keyword mapping.

### `parse_instruction`

[barf/core/reil/parser.py:112-123]()

Called by pyparsing for every matched `instruction` element. It:

1. Converts the mnemonic string to a `ReilMnemonic` enum value using `ReilMnemonic.from_string()`.
2. Extracts the three already-constructed operands from `tokens["fst_operand"]`, `tokens["snd_operand"]`, `tokens["trd_operand"]`.
3. Calls `ReilBuilder().build(mnemonic_str, oprnd1, oprnd2, oprnd3)` and returns the resulting `ReilInstruction`.

Sources: [barf/core/reil/parser.py:74-123]()

---

## `ReilParser` Class

[barf/core/reil/parser.py:187-220]()

```mermaid
classDiagram
    class ReilParser {
        -_cache : dict
        +parse(instrs: list) list
    }

    class ReilInstruction {
        +mnemonic
        +operands
        +address
        +comment
    }

    class ReilBuilder {
        +build(mnemonic, op1, op2, op3) ReilInstruction
    }

    class ReilMnemonic {
        +from_string(string) int
    }

    class ReilImmediateOperand {
        +immediate
        +size
    }

    class ReilRegisterOperand {
        +name
        +size
    }

    class ReilEmptyOperand {
        +size
    }

    ReilParser --> ReilInstruction : "returns"
    ReilParser ..> ReilBuilder : "uses in parse_instruction()"
    ReilParser ..> ReilMnemonic : "uses in parse_instruction()"
    ReilInstruction --> ReilImmediateOperand : "operands[n]"
    ReilInstruction --> ReilRegisterOperand : "operands[n]"
    ReilInstruction --> ReilEmptyOperand : "operands[n]"
```

Sources: [barf/core/reil/parser.py:187-220](), [barf/core/reil/builder.py:212-220](), [barf/core/reil/reil.py:218-362]()

### Constructor

`__init__` initializes `self._cache`, a plain `dict` that maps lowercased instruction strings to their parsed `ReilInstruction` objects. No grammar compilation occurs here; the grammar is compiled once at module import time.

### `parse(instrs)`

`instrs` is a list of strings. The method returns a list of `ReilInstruction` objects in the same order.

For each string in `instrs`:

1. The string is lowercased.
2. If the lowercased string is not in `self._cache`, `instruction.parseString(instr_lower)[0]` is called and the result is stored in the cache.
3. A `copy.deepcopy` of the cached instruction is appended to the output list. Deep-copying ensures that the caller receives an independent object; modifying it (e.g., setting an address) does not affect the cached template.
4. If any string fails to parse, the error is logged via `logger.error` and the failed entry is silently skipped; the remaining strings continue to be processed.

Sources: [barf/core/reil/parser.py:197-220]()

---

## Parse Cache Behaviour

```mermaid
flowchart LR
    subgraph "ReilParser.parse()"
        IN["instr_lower = instr.lower()"]
        CHK{"instr_lower\nin self._cache?"}
        MISS["instruction.parseString(instr_lower)[0]\n→ stored in self._cache"]
        HIT["Cache hit"]
        CLONE["copy.deepcopy(self._cache[instr_lower])"]
        OUT["Append to instrs_reil"]
    end

    IN --> CHK
    CHK -->|"No"| MISS --> CLONE
    CHK -->|"Yes"| HIT --> CLONE
    CLONE --> OUT
```

The cache is keyed on the **lowercased** instruction string. Because `pyparsing` grammar compilation has some overhead, and because translators can emit the same REIL instruction text repeatedly across many native instructions, this cache provides a meaningful speedup for workloads that process large binaries.

Sources: [barf/core/reil/parser.py:197-220]()

---

## Usage Example

```python
from barf.core.reil.parser import ReilParser

parser = ReilParser()

instrs = [
    "str DWORD eax, EMPTY e, DWORD t0",
    "add DWORD t0, DWORD 0x1, QWORD t1",
    "jcc BIT t2, EMPTY e, QWORD 0x08048000",
]

reil_instrs = parser.parse(instrs)

for instr in reil_instrs:
    print(instr)
```

`parser.parse()` returns a list of `ReilInstruction` objects. Each instruction's `.mnemonic`, `.operands[0]`, `.operands[1]`, and `.operands[2]` are fully populated. The `.address` field is `None` until set externally.

Sources: [barf/core/reil/parser.py:197-220](), [barf/core/reil/reil.py:218-342]()

---

## Dependencies

| Dependency | Role |
|---|---|
| `pyparsing` | Grammar definition and parsing engine |
| `ReilMnemonic` ([barf/core/reil/reil.py:61-179]()) | Converts mnemonic strings to enum values |
| `ReilImmediateOperand` ([barf/core/reil/reil.py:413-467]()) | Constructed for numeric tokens |
| `ReilRegisterOperand` ([barf/core/reil/reil.py:470-515]()) | Constructed for named register tokens |
| `ReilEmptyOperand` ([barf/core/reil/reil.py:518-536]()) | Constructed for `e` / `empty` tokens |
| `ReilBuilder` ([barf/core/reil/builder.py:32-220]()) | Assembles the three operands and mnemonic into a `ReilInstruction` |

Sources: [barf/core/reil/parser.py:52-70]()

---

# Page: REIL Container and Address Utilities

# REIL Container and Address Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/__init__.py](barf/__init__.py)
- [barf/arch/__init__.py](barf/arch/__init__.py)
- [barf/core/reil/__init__.py](barf/core/reil/__init__.py)
- [barf/core/reil/container.py](barf/core/reil/container.py)
- [barf/core/reil/emulator/__init__.py](barf/core/reil/emulator/__init__.py)
- [barf/core/reil/helpers.py](barf/core/reil/helpers.py)
- [barf/core/reil/parser.py](barf/core/reil/parser.py)
- [barf/utils/utils.py](barf/utils/utils.py)

</details>



## Purpose and Scope

This page documents the infrastructure used to organize, address, and manage REIL instructions as a structured collection. Specifically, it covers:

- The **REIL address encoding scheme** — how a single integer encodes both an assembly address and an intra-instruction offset
- **`ReilSequence`** — a list of REIL instructions produced from one assembly instruction
- **`ReilContainer`** — a map of sequences indexed by assembly address
- **Address helper functions** — `split_address`, `to_reil_address`, `to_asm_address`
- **`VariableNamer`** — a utility for generating sequential temporary variable names
- **`ExecutionCache`** — a flat address-keyed cache for emulator use

For the structure of individual REIL instructions and operands, see [REIL Instructions and Mnemonics](#3.1). For the REIL parser that produces instructions, see [REIL Parser](#3.2). For how the emulator consumes containers during execution, see [REIL Emulator](#6.1).

---

## REIL Address Encoding

Each REIL instruction carries a single integer address that encodes two pieces of information:

| Bits | Meaning |
|------|---------|
| 31–8 (upper 24 bits) | Native assembly instruction address |
| 7–0 (lower 8 bits) | Offset within the REIL sequence for that instruction |

This means one assembly instruction at address `0x401000` maps to REIL addresses `0x40100000`, `0x40100001`, `0x40100002`, etc., up to 255 sub-instructions.

### Helper Functions

All three helpers live in [barf/core/reil/helpers.py]().

**Address encoding/decoding diagram:**

```mermaid
flowchart LR
    A["asm_address (e.g. 0x401000)"]
    O["offset (e.g. 0x03)"]
    R["reil_address (e.g. 0x40100003)"]
    B["base_addr (0x401000)"]
    I["index (0x03)"]

    A -->|"to_reil_address(asm_address, offset)\nasm_address << 8 | offset"| R
    R -->|"to_asm_address(reil_address)\nreil_address >> 8"| B
    R -->|"split_address(reil_address)\nreturns (reil_address >> 8, reil_address & 0xff)"| B
    R -->|"split_address(reil_address)"| I
```

Sources: [barf/core/reil/helpers.py:26-35]()

| Function | Signature | Description |
|---|---|---|
| `split_address` | `(reil_address) → (base, index)` | Splits a REIL address into `(asm_address, offset)` |
| `to_reil_address` | `(asm_address, offset=0x0) → int` | Packs an asm address and offset into one REIL address |
| `to_asm_address` | `(reil_address) → int` | Extracts the native assembly address from a REIL address |

---

## ReilSequence

`ReilSequence` ([barf/core/reil/container.py:36-103]()) holds the list of REIL instructions that correspond to a **single assembly instruction**. It provides address-based and index-based access, and tracks where execution should continue after the sequence ends.

### Construction

```
ReilSequence(assembly=None)
```

The optional `assembly` parameter holds a reference to the source assembly instruction.

### Key Properties and Methods

| Member | Description |
|---|---|
| `assembly` | The original assembly instruction (if set) |
| `address` | REIL address of the first instruction in the sequence |
| `next_sequence_address` | Settable; the REIL start address of the *next* sequence (i.e., the next assembly instruction) |
| `append(instruction)` | Appends a `ReilInstruction` to the sequence |
| `get(index)` | Returns the instruction at `index` (0-based) |
| `fetch(address)` | Validates that `address` belongs to this sequence, then calls `get(index)` |
| `get_next_address(address)` | Returns `address + 1` if still within the sequence; raises `ReilSequenceInvalidAddressError` at the end |
| `dump()` | Prints each instruction with its address in `asm_addr:offset` format |
| `__len__` | Number of REIL instructions in the sequence |
| `__iter__` | Iterates instructions in order |

`fetch` raises `ReilSequenceInvalidAddressError` if the base address portion of the provided REIL address does not match this sequence's base address.

Sources: [barf/core/reil/container.py:36-103]()

---

## ReilContainer

`ReilContainer` ([barf/core/reil/container.py:109-165]()) is a dict-based collection of `ReilSequence` objects, keyed by the native assembly address (the upper 24 bits of the sequence's REIL address). It enables cross-sequence navigation and whole-program iteration.

### Key Methods

| Method | Description |
|---|---|
| `add(sequence)` | Adds a `ReilSequence`; raises `Exception` if a sequence for that base address already exists |
| `fetch(address)` | Returns the single `ReilInstruction` at the given REIL address |
| `fetch_sequence(address)` | Returns the entire `ReilSequence` containing the given address |
| `get_next_address(address)` | Returns `address + 1` within a sequence, or `sequence.next_sequence_address` when crossing into the next sequence |
| `dump()` | Prints all sequences in address order with separator lines |
| `__iter__` | Iterates all instructions across all sequences in address-sorted order |

`fetch` and `fetch_sequence` raise `ReilContainerInvalidAddressError` if the base address is not present.

Sources: [barf/core/reil/container.py:109-165]()

---

## Relationship Between ReilSequence and ReilContainer

**Structure of a ReilContainer:**

```mermaid
classDiagram
    class ReilContainer {
        -__container: dict
        +add(sequence)
        +fetch(address) ReilInstruction
        +fetch_sequence(address) ReilSequence
        +get_next_address(address) int
        +dump()
        +__iter__()
    }

    class ReilSequence {
        -__assembly
        -__sequence: list
        -__next_seq_address: int
        +address: int
        +next_sequence_address: int
        +assembly
        +append(instruction)
        +get(index) ReilInstruction
        +fetch(address) ReilInstruction
        +get_next_address(address) int
        +dump()
        +__len__()
        +__iter__()
    }

    class ReilInstruction {
        +address: int
        +mnemonic
        +operands
    }

    ReilContainer "1" *-- "many" ReilSequence : "keyed by base_addr"
    ReilSequence "1" *-- "many" ReilInstruction : "in order"
```

Sources: [barf/core/reil/container.py]()

**Address navigation across sequences:**

```mermaid
flowchart LR
    subgraph "ReilContainer"
        subgraph "ReilSequence @ 0x401000"
            A["0x40100000\nstr [eax, e, t0]"]
            B["0x40100001\nadd [t0, 1, t1]"]
            C["0x40100002\nstm [t1, e, mem]"]
        end
        subgraph "ReilSequence @ 0x401003"
            D["0x40100300\njcc [t0, e, 0x401010]"]
        end
    end

    A -->|"+1"| B
    B -->|"+1"| C
    C -->|"next_sequence_address"| D
```

Sources: [barf/core/reil/container.py:141-154]()

---

## VariableNamer

`VariableNamer` ([barf/utils/utils.py:62-97]()) generates sequential names for temporary REIL registers. It is used both in translators (see [Translation Framework](#4.1)) and in the SMT subsystem (see [SMT-based Code Analysis](#5.2)).

### Constructor

```
VariableNamer(base_name, separator="_", counter=0)
```

| Parameter | Default | Description |
|---|---|---|
| `base_name` | required | The prefix of the generated name (e.g. `"t"`) |
| `separator` | `"_"` | Character between prefix and counter |
| `counter` | `0` | Starting counter value |

### Methods

| Method | Description |
|---|---|
| `get_init()` | Returns the name at the initial counter value (e.g. `t_0`) |
| `get_current()` | Returns the name at the current counter without incrementing |
| `get_next()` | Increments the counter and returns the new name (e.g. `t_1`, `t_2`, …) |
| `reset()` | Resets the counter to its initial value |

**Example naming sequence** for `VariableNamer("t")`:

| Call | Returns |
|---|---|
| `get_init()` | `t_0` |
| `get_current()` | `t_0` |
| `get_next()` | `t_1` |
| `get_next()` | `t_2` |
| `reset()` | — |
| `get_current()` | `t_0` |

Sources: [barf/utils/utils.py:62-97]()

---

## ExecutionCache

`ExecutionCache` ([barf/utils/utils.py:104-123]()) is a flat address-keyed store used by the emulator to avoid redundant instruction lookups. Each cache entry maps a REIL address to a `(instruction, container)` tuple.

> **Note:** The implementation explicitly does not support self-modifying code — adding an address that already exists raises an exception.

### Methods

| Method | Description |
|---|---|
| `add(address, instruction, container)` | Stores the entry; raises `Exception` if `address` is already present |
| `retrieve(address)` | Returns `(instruction, container)` for the given address; raises `InvalidAddressError` on a cache miss |

`InvalidAddressError` ([barf/utils/utils.py:100-101]()) is a plain exception subclass raised exclusively on cache misses in `retrieve`.

Sources: [barf/utils/utils.py:100-123]()

---

## Module and Class Map

```mermaid
flowchart TD
    subgraph "barf/core/reil/helpers.py"
        H1["split_address()"]
        H2["to_reil_address()"]
        H3["to_asm_address()"]
    end

    subgraph "barf/core/reil/container.py"
        RC["ReilContainer"]
        RS["ReilSequence"]
        E1["ReilContainerInvalidAddressError"]
        E2["ReilSequenceInvalidAddressError"]
    end

    subgraph "barf/utils/utils.py"
        VN["VariableNamer"]
        EC["ExecutionCache"]
        IAE["InvalidAddressError"]
    end

    RC -->|"uses"| H1
    RC -->|"uses"| H3
    RS -->|"uses"| H1
    RS -->|"uses"| H3
    EC -->|"raises"| IAE
    RS -->|"raises"| E2
    RC -->|"raises"| E1
    RC -->|"contains"| RS
```

Sources: [barf/core/reil/helpers.py](), [barf/core/reil/container.py](), [barf/utils/utils.py]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/arch/arm/README.md](barf/arch/arm/README.md)
- [barf/arch/arm/arm.py](barf/arch/arm/arm.py)
- [barf/arch/arm/helpers.py](barf/arch/arm/helpers.py)
- [barf/arch/arm/translator.py](barf/arch/arm/translator.py)
- [barf/arch/arm/translators/__init__.py](barf/arch/arm/translators/__init__.py)
- [barf/arch/arm/translators/branch.py](barf/arch/arm/translators/branch.py)
- [barf/arch/arm/translators/data.py](barf/arch/arm/translators/data.py)
- [barf/arch/arm/translators/loadstore.py](barf/arch/arm/translators/loadstore.py)
- [barf/arch/helper.py](barf/arch/helper.py)
- [barf/arch/translator.py](barf/arch/translator.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [setup.py](setup.py)

</details>



This page describes how BARF abstracts multiple CPU architectures through a shared set of base classes and the conventions each architecture package must follow. It covers the role of `ArchitectureInformation`, the four per-architecture components (architecture info, disassembler, parser, translator), the mode constants, and how these pieces wire together at runtime.

For details on the abstract translator infrastructure (base classes, `TranslationBuilder`, `FlagTranslator`), see page [4.1](#4.1). For x86-specific internals, see [4.2](#4.2). For ARM-specific internals, see [4.3](#4.3).

---

## Package Layout

All architecture-specific code lives under `barf/arch/`. The package root defines the shared base classes and mode constants. Each ISA is a sub-package.

**Figure: Directory structure mapped to key classes**

```mermaid
graph TD
    A["barf/arch/__init__.py\nArchitectureInformation\nAssemblyInstruction\nARCH_* constants"] --> B["barf/arch/translator.py\nInstructionTranslator\nTranslationBuilder\nFlagTranslator\nRegisterTranslator"]
    A --> C["barf/arch/helper.py\nShared REIL helper functions"]
    A --> D["barf/arch/x86/\n(x86 sub-package)"]
    A --> E["barf/arch/arm/\n(ARM sub-package)"]

    D --> D1["arm.py / x86.py\nArchInfo + Instruction classes"]
    D --> D2["disassembler.py\nX86Disassembler"]
    D --> D3["parser.py\nX86Parser"]
    D --> D4["translator.py\nX86Translator"]

    E --> E1["arm/arm.py\nArmArchitectureInformation\nArmInstruction\nOperand classes"]
    E --> E2["arm/disassembler.py\nArmDisassembler"]
    E --> E3["arm/parser.py\nArmParser"]
    E --> E4["arm/translator.py\nArmTranslator\nArmFlagTranslator\nArmOperandAccessTranslator"]
    E --> E5["arm/translators/\nbranch.py | data.py | loadstore.py"]
```

Sources: [barf/arch/arm/arm.py:1-40](), [barf/arch/arm/translator.py:1-63](), [barf/arch/translator.py:1-40](), [barf/arch/arm/translators/__init__.py:1-35]()

---

## Supported Architectures and Modes

BARF supports two ISAs, each with one or more operating modes. The mode constants are defined in `barf/arch/__init__.py` and consumed by both the architecture-info classes and the translators.

| Architecture | Mode Constant | Description |
|---|---|---|
| x86 | `ARCH_X86_MODE_32` | Intel x86, 32-bit |
| x86 | `ARCH_X86_MODE_64` | Intel x86, 64-bit (x86-64) |
| ARM | `ARCH_ARM_MODE_ARM` | ARM, 32-bit classic encoding |
| ARM | `ARCH_ARM_MODE_THUMB` | ARM, Thumb/Thumb-2 encoding |

The mode is passed to the architecture-info class constructor (e.g., `ArmArchitectureInformation(architecture_mode)`) and determines register widths, address sizes, and maximum instruction sizes.

Sources: [barf/arch/arm/arm.py:34-36](), [barf/arch/arm/arm.py:182-230](), [barf/arch/arm/translator.py:353-362]()

---

## The Four Per-Architecture Components

Every supported ISA supplies exactly four components. The `README.md` documents this contract explicitly.

| Component | Purpose | ARM class | x86 class |
|---|---|---|---|
| **Architecture Info** | Describes registers, sizes, branch/call/ret recognition | `ArmArchitectureInformation` | `X86ArchitectureInformation` |
| **Disassembler** | Decodes raw bytes → `AssemblyInstruction` objects using Capstone | `ArmDisassembler` | `X86Disassembler` |
| **Parser** | Converts instruction string form → structured operand objects | `ArmParser` | `X86Parser` |
| **Translator** | Converts `AssemblyInstruction` → REIL instruction sequence | `ArmTranslator` | `X86Translator` |

**Figure: Data flow through the four components**

```mermaid
flowchart LR
    RawBytes["Raw bytes\n(binary section)"] --> Disasm
    subgraph ArchPackage ["barf/arch/{isa}/"]
        Disasm["Disassembler\n(Capstone wrapper)"] --> Parser["Parser\n(pyparsing)"]
        Parser --> Translator["Translator\n(InstructionTranslator subclass)"]
        ArchInfo["ArchitectureInformation\n(register map, sizes)"] --> Translator
        ArchInfo --> Disasm
    end
    Translator --> REIL["ReilSequence\n(REIL instructions)"]
```

Sources: [README.md:185-194](), [barf/arch/arm/translator.py:349-413](), [barf/arch/arm/arm.py:146-377]()

---

## ArchitectureInformation

`ArchitectureInformation` is the abstract base class in `barf/arch/__init__.py`. It declares the interface that all architecture-specific info classes must implement. Concrete subclasses fill in the register catalog, alias maps, and instruction classification predicates.

Key properties and methods that each subclass implements:

| Member | Description |
|---|---|
| `architecture_mode` | The active mode constant |
| `architecture_size` | Address/pointer width in bits |
| `address_size` | Memory address width in bits |
| `operand_size` | Default operand width in bits |
| `registers_all` | List of all register names |
| `registers_gp_all` | General-purpose registers (including aliases) |
| `registers_gp_base` | Base general-purpose registers (no aliases) |
| `registers_flags` | Flag register names |
| `registers_size` | Dict mapping register name → bit width |
| `alias_mapper` | Dict mapping alias name → `(canonical_name, bit_offset)` |
| `max_instruction_size` | Maximum encoded instruction length in bytes |
| `instr_is_ret(instr)` | Returns `True` if instruction is a return |
| `instr_is_call(instr)` | Returns `True` if instruction is a call |
| `instr_is_branch(instr)` | Returns `True` if instruction is a branch |
| `instr_is_branch_cond(instr)` | Returns `True` if branch is conditional |
| `stack_pointer_register()` | Name of the stack pointer register |
| `instr_pointer_register()` | Name of the instruction pointer register |
| `flags_register()` | Name of the combined flags register |

### ARM Implementation

`ArmArchitectureInformation` [barf/arch/arm/arm.py:146-377]() declares three register groups as class-level lists:

- `regs_32` — the 16 general-purpose registers `r0`–`r15` and `apsr` (all 32-bit)
- `regs_32_alias` — `sp`, `lr`, `pc`, `fp`
- `regs_flags` — `nf`, `zf`, `cf`, `vf` (each 1-bit)

Flag bits are mapped as offsets inside `apsr`:

```
nf → apsr[31]
zf → apsr[30]
cf → apsr[29]
vf → apsr[28]
```

The `alias_mapper` [barf/arch/arm/arm.py:335-354]() encodes both the register aliases (`fp`, `sp`, `lr`, `pc`) and the flag aliases so that the REIL emulator and SMT translator can resolve them to a canonical register plus a bit offset.

Sources: [barf/arch/arm/arm.py:146-377]()

---

## AssemblyInstruction

`AssemblyInstruction` is the abstract base class for architecture-specific instruction representations. Each ISA defines a concrete subclass.

`ArmInstruction` [barf/arch/arm/arm.py:380-530]() holds:

| Slot | Type | Description |
|---|---|---|
| `_mnemonic` | `str` | Base mnemonic without condition code |
| `_operands` | `list` | Parsed `ArmOperand` instances |
| `_bytes` | `bytes` | Raw encoded bytes |
| `_size` | `int` | Instruction size in bytes |
| `_address` | `int` | Virtual address |
| `_condition_code` | `int` | One of the `ARM_COND_CODE_*` constants |
| `_update_flags` | `bool` | Whether the S-suffix is present |
| `_ldm_stm_addr_mode` | `int` | One of the `ARM_LDM_STM_*` constants |

The `mnemonic_full` property reconstructs the full mnemonic string including the condition code suffix using `cc_inverse_mapper`.

Sources: [barf/arch/arm/arm.py:380-530]()

---

## ARM Operand Classes

The ARM parser produces typed operand objects. The translator dispatches on operand type to generate correct REIL.

**Figure: ARM operand class hierarchy**

```mermaid
classDiagram
    class ArmOperand {
        +modifier
        +size
        +to_string()
    }
    class ArmImmediateOperand {
        +immediate
    }
    class ArmRegisterOperand {
        +name
        +wb
    }
    class ArmShiftedRegisterOperand {
        +base_reg
        +shift_type
        +shift_amount
    }
    class ArmRegisterListOperand {
        +reg_list
    }
    class ArmMemoryOperand {
        +base_reg
        +index_type
        +displacement
        +disp_minus
    }
    ArmOperand <|-- ArmImmediateOperand
    ArmOperand <|-- ArmRegisterOperand
    ArmOperand <|-- ArmShiftedRegisterOperand
    ArmOperand <|-- ArmRegisterListOperand
    ArmOperand <|-- ArmMemoryOperand
```

`ArmMemoryOperand.index_type` takes one of three constants defined in [barf/arch/arm/arm.py:141-143]():

- `ARM_MEMORY_INDEX_OFFSET` — `[Rn, offset]`
- `ARM_MEMORY_INDEX_PRE` — `[Rn, offset]!` (write-back before access)
- `ARM_MEMORY_INDEX_POST` — `[Rn], offset` (write-back after access)

Sources: [barf/arch/arm/arm.py:532-915]()

---

## The Translation Layer

The shared translation infrastructure lives in `barf/arch/translator.py`. Architecture-specific translators extend these base classes.

**Figure: Translator class relationships**

```mermaid
classDiagram
    class InstructionTranslator {
        +_ir_name_generator VariableNamer
        +translate(instruction)
        +reset()
        #_translate(instruction)
    }
    class TranslationBuilder {
        +_instructions list
        +_builder ReilBuilder
        +add(instruction)
        +temporal(size)
        +immediate(value, size)
        +label(name)
        +instanciate(address)
    }
    class FlagTranslator {
        +__arch ArchitectureInformation
        +__getattr__(flag)
        +__getitem__(flag)
    }
    class RegisterTranslator {
        +__arch ArchitectureInformation
        +__getattr__(register)
        +__getitem__(register)
    }
    class ArmTranslator {
        +_arch_info ArmArchitectureInformation
        +_builder ReilBuilder
        +_registers RegisterTranslator
        +_reg_acc_translator ArmOperandAccessTranslator
        +_flags FlagTranslator
        +_flag_translator ArmFlagTranslator
        #_translate(instruction)
    }
    InstructionTranslator <|-- ArmTranslator
```

Sources: [barf/arch/translator.py:41-193](), [barf/arch/arm/translator.py:349-413]()

### InstructionTranslator

`InstructionTranslator` [barf/arch/translator.py:97-134]() is the abstract base. Its public `translate(instruction)` method wraps `_translate(instruction)` in exception handling and logging. Subclasses must implement `_translate`.

`reset()` restarts the `VariableNamer` (`_ir_name_generator`) so that temporary REIL register names (`t0`, `t1`, …) are re-used between translation calls.

### TranslationBuilder

`TranslationBuilder` [barf/arch/translator.py:137-193]() accumulates REIL instructions during translation of a single assembly instruction. Key methods:

- `temporal(size)` — allocates a fresh REIL temporary register
- `immediate(value, size)` — wraps a constant as a `ReilImmediateOperand`
- `label(name)` — creates a `ReilLabel` for intra-instruction jumps
- `add(instruction)` — appends a REIL instruction or label to the internal list
- `instanciate(address)` — resolves label references and assigns REIL addresses (using `to_reil_address`), returning the final list

### FlagTranslator and RegisterTranslator

`FlagTranslator` [barf/arch/translator.py:45-68]() provides attribute-style access to flag registers: `self._flags.zf` returns a `ReilRegisterOperand` for the zero flag. It validates names against `arch_info.registers_flags`.

`RegisterTranslator` [barf/arch/translator.py:71-94]() does the same for general-purpose registers, validated against `arch_info.registers_gp_all`.

Sources: [barf/arch/translator.py:45-134]()

---

## ARM Translator Dispatch

`ArmTranslator._translate` [barf/arch/arm/translator.py:381-413]() uses a `dispatcher` dict keyed by mnemonic string. The dispatcher is assembled in `barf/arch/arm/translators/__init__.py` by merging three sub-dispatchers.

**Figure: ARM translator dispatch flow**

```mermaid
flowchart TD
    Translate["ArmTranslator._translate(instruction)"]
    Translate --> CondCheck{"condition_code\n!= AL?"}
    CondCheck -- "No (AL)" --> Lookup["translators.dispatcher[mnemonic](self, tb, instruction)"]
    CondCheck -- "Yes" --> EvalCond["ArmConditionCodeHelper.evaluate_cond_code()"]
    EvalCond --> JCC["tb.add(gen_jcc(neg_cond, cond_not_met))"]
    JCC --> Lookup
    Lookup --> BranchGroup{"branch\nmnemonic?"}
    BranchGroup -- "Yes" --> BranchModule["branch.dispatcher\n(branch.py)"]
    BranchGroup -- "No" --> DataOrLoad{"data or\nload/store?"}
    DataOrLoad -- "data" --> DataModule["data.dispatcher\n(data.py)"]
    DataOrLoad -- "load/store" --> LSModule["loadstore.dispatcher\n(loadstore.py)"]
    BranchModule --> Result["tb.instanciate(address)\n→ ReilInstruction list"]
    DataModule --> Result
    LSModule --> Result
```

The merged dispatcher in `barf/arch/arm/translators/__init__.py` [barf/arch/arm/translators/__init__.py:31-34]():

```python
dispatcher = {}
dispatcher.update(branch.dispatcher)
dispatcher.update(data.dispatcher)
dispatcher.update(loadstore.dispatcher)
```

Each sub-module exposes a `dispatcher` dict mapping mnemonic strings to module-level translation functions (e.g. `_translate_mov`, `_translate_ldr`, `_translate_b`).

Sources: [barf/arch/arm/translator.py:381-413](), [barf/arch/arm/translators/__init__.py:1-35](), [barf/arch/arm/translators/branch.py:126-142](), [barf/arch/arm/translators/data.py:267-283](), [barf/arch/arm/translators/loadstore.py:240-255]()

---

## ARM Condition Code Handling

The condition code system is central to ARM translation. Every non-branch instruction may carry a condition suffix (e.g. `MOVEQ`, `ADDNE`). The translator evaluates the condition at the REIL level using `ArmConditionCodeHelper.evaluate_cond_code` [barf/arch/arm/helpers.py:126-155]().

The supported condition codes and their flag tests:

| Constant | Mnemonic suffix | Condition |
|---|---|---|
| `ARM_COND_CODE_EQ` | `eq` | ZF == 1 |
| `ARM_COND_CODE_NE` | `ne` | ZF == 0 |
| `ARM_COND_CODE_CS` / `HS` | `cs` / `hs` | CF == 1 |
| `ARM_COND_CODE_CC` / `LO` | `cc` / `lo` | CF == 0 |
| `ARM_COND_CODE_MI` | `mi` | NF == 1 |
| `ARM_COND_CODE_PL` | `pl` | NF == 0 |
| `ARM_COND_CODE_VS` | `vs` | VF == 1 |
| `ARM_COND_CODE_VC` | `vc` | VF == 0 |
| `ARM_COND_CODE_HI` | `hi` | CF == 1 and ZF == 0 |
| `ARM_COND_CODE_LS` | `ls` | CF == 0 or ZF == 1 |
| `ARM_COND_CODE_GE` | `ge` | NF == VF |
| `ARM_COND_CODE_LT` | `lt` | NF != VF |
| `ARM_COND_CODE_GT` | `gt` | ZF == 0 and NF == VF |
| `ARM_COND_CODE_LE` | `le` | ZF == 1 or NF != VF |
| `ARM_COND_CODE_AL` | `al` | Always |

`ARM_COND_CODE_AL` bypasses the condition wrapper entirely in `_translate`.

Sources: [barf/arch/arm/arm.py:65-101](), [barf/arch/arm/helpers.py:126-230](), [barf/arch/arm/translator.py:387-411]()

---

## Shared Helper Functions

`barf/arch/helper.py` [barf/arch/helper.py:1-173]() provides architecture-independent REIL construction utilities used by both x86 and ARM translators. These functions accept a `TranslationBuilder` (`tb`) and emit REIL instructions into it.

| Function | Description |
|---|---|
| `extract_bit(tb, reg, bit)` | Extract a single bit from a register into a 1-bit temp |
| `extract_msb(tb, reg)` | Extract the most-significant bit |
| `negate_reg(tb, reg)` | Bitwise NOT via XOR with all-ones mask |
| `and_regs(tb, reg1, reg2)` | Bitwise AND of two registers |
| `or_regs(tb, reg1, reg2)` | Bitwise OR of two registers |
| `xor_regs(tb, reg1, reg2)` | Bitwise XOR of two registers |
| `equal_regs(tb, reg1, reg2)` | Returns 1-bit result: `reg1 == reg2` |
| `unequal_regs(tb, reg1, reg2)` | Returns 1-bit result: `reg1 != reg2` |
| `jump_to(tb, target)` | Unconditional JCC with immediate 1 |
| `jump_if_zero(tb, reg, label)` | Conditional jump when register is zero |
| `overflow_from_sub(tb, op0, op1, result)` | Compute overflow flag for subtraction |
| `extract_branch_target(asm_instr)` | Extract immediate branch target from x86 or ARM instruction |
| `extract_call_target(asm_instr)` | Extract immediate call target from x86 or ARM instruction |

Sources: [barf/arch/helper.py:32-173]()

---

## How Architectures Are Selected at Runtime

The top-level `BARF` class (see page [2](#2)) calls `load_architecture()` after opening a binary. Based on the detected or specified ISA and mode, it instantiates the correct disassembler, parser, and translator, all of which accept `ArchitectureInformation` to configure themselves.

```mermaid
flowchart LR
    BARFClass["BARF.load_architecture()"] --> ArchInfo["ArmArchitectureInformation\nor\nX86ArchitectureInformation"]
    ArchInfo --> Disassembler["ArmDisassembler\nor\nX86Disassembler"]
    ArchInfo --> Translator["ArmTranslator\nor\nX86Translator"]
    Disassembler --> Parser["ArmParser\nor\nX86Parser"]
    Translator --> REIL["REIL output\n(ReilSequence)"]
```

Analysis components (CFG recovery, gadget finder, REIL emulator, SMT translator) all operate on the REIL output and are therefore architecture-agnostic. The architecture boundary ends at the translator's output.

Sources: [README.md:172-194](), [barf/arch/arm/translator.py:349-413]()

---

# Page: Translation Framework

# Translation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/arch/arm/README.md](barf/arch/arm/README.md)
- [barf/arch/arm/arm.py](barf/arch/arm/arm.py)
- [barf/arch/arm/helpers.py](barf/arch/arm/helpers.py)
- [barf/arch/arm/translator.py](barf/arch/arm/translator.py)
- [barf/arch/arm/translators/__init__.py](barf/arch/arm/translators/__init__.py)
- [barf/arch/arm/translators/branch.py](barf/arch/arm/translators/branch.py)
- [barf/arch/arm/translators/data.py](barf/arch/arm/translators/data.py)
- [barf/arch/arm/translators/loadstore.py](barf/arch/arm/translators/loadstore.py)
- [barf/arch/helper.py](barf/arch/helper.py)
- [barf/arch/translator.py](barf/arch/translator.py)

</details>



## Purpose and Scope

This page documents the shared infrastructure for translating native assembly instructions into REIL instructions. It covers the abstract base classes and helper types defined in `barf/arch/translator.py` that all architecture-specific translators must extend. For details on the x86-specific translator or ARM-specific translator built on top of this framework, see [x86 Architecture](#4.2) and [ARM Architecture](#4.3) respectively. For the REIL instruction types that the framework emits, see [REIL Instructions and Mnemonics](#3.1).

---

## Architectural Role

Each architecture-specific translator produces REIL instruction sequences from native assembly instructions. The framework in `barf/arch/translator.py` defines the common contract for this process and the utilities used during translation.

**Translation pipeline diagram:**

```mermaid
flowchart TD
    A["AssemblyInstruction"] --> B["InstructionTranslator.translate()"]
    B --> C["_translate() [arch-specific override]"]
    C --> D["TranslationBuilder"]
    D --> E["tb.add() / tb.temporal() / tb.label()"]
    E --> F["tb.instanciate(address)"]
    F --> G["List[ReilInstruction]"]
    G --> H["ReilContainer / ReilSequence"]
```

Sources: [barf/arch/translator.py:97-135](), [barf/arch/arm/translator.py:381-413]()

---

## Class Overview

| Class | File | Role |
|---|---|---|
| `TranslationError` | `barf/arch/translator.py` | Exception raised when translation fails |
| `InstructionTranslator` | `barf/arch/translator.py` | Abstract base class for all arch translators |
| `TranslationBuilder` | `barf/arch/translator.py` | Per-instruction scratch pad that accumulates REIL instructions and resolves labels |
| `FlagTranslator` | `barf/arch/translator.py` | Provides lazy-cached `ReilRegisterOperand` access to flag registers by name |
| `RegisterTranslator` | `barf/arch/translator.py` | Provides lazy-cached `ReilRegisterOperand` access to GP registers by name |
| `VariableNamer` | `barf/utils/utils.py` | Generates unique temporary register names (e.g. `t0`, `t1`, ...) |

Sources: [barf/arch/translator.py:41-193]()

---

## `InstructionTranslator`

Defined at [barf/arch/translator.py:97-134]().

This is the abstract base class that all architecture-specific translators extend. It owns a single shared `VariableNamer` instance (`_ir_name_generator`) that produces unique temporary register names across the lifetime of the translator.

### Methods

| Method | Description |
|---|---|
| `translate(instruction)` | Public entry point. Calls `_translate()`, catches exceptions and re-raises as `TranslationError`. |
| `reset()` | Resets the `VariableNamer` back to index 0. Called between translation sessions to reuse temporary names. |
| `_translate(instruction)` | Abstract. Must be overridden by each architecture to return a list of `ReilInstruction` objects. |
| `_log_not_supported_instruction(instruction)` | Logs a warning when an instruction has no known translation. |
| `_log_translation_exception(instruction)` | Logs an error when an exception is raised during translation. |

The `_ir_name_generator` is initialized as `VariableNamer("t", separator="")`, so temporaries are named `t0`, `t1`, `t2`, and so on.

**Class hierarchy showing concrete implementations:**

```mermaid
classDiagram
    class InstructionTranslator {
        +_ir_name_generator: VariableNamer
        +translate(instruction)
        +reset()
        #_translate(instruction)
    }
    class ArmTranslator {
        +_arch_mode
        +_arch_info: ArmArchitectureInformation
        +_builder: ReilBuilder
        +_registers: RegisterTranslator
        +_flags: FlagTranslator
        +_flag_translator: ArmFlagTranslator
        #_translate(instruction)
    }
    class X86Translator {
        #_translate(instruction)
    }
    InstructionTranslator <|-- ArmTranslator
    InstructionTranslator <|-- X86Translator
```

Sources: [barf/arch/translator.py:97-134](), [barf/arch/arm/translator.py:349-413]()

---

## `TranslationBuilder`

Defined at [barf/arch/translator.py:137-193]().

A `TranslationBuilder` is created fresh for each instruction being translated. It accumulates the REIL instructions being generated and provides factory methods for the most common operand types. It also owns an internal `ReilBuilder` instance (`_builder`) for constructing individual REIL instructions.

### Methods

| Method | Signature | Description |
|---|---|---|
| `add` | `add(instruction)` | Appends a REIL instruction (or a `ReilLabel`) to the internal list. |
| `temporal` | `temporal(size) -> ReilRegisterOperand` | Allocates a new unique temporary register of `size` bits. Uses `_ir_name_generator`. |
| `immediate` | `immediate(value, size) -> ReilImmediateOperand` | Creates an immediate REIL operand. |
| `label` | `label(name) -> ReilLabel` | Creates a `ReilLabel` for use in branching within the generated sequence. |
| `instanciate` | `instanciate(address) -> List[ReilInstruction]` | Finalizes the instruction list: strips labels, assigns REIL addresses, resolves JCC targets. |

### Label Resolution in `instanciate`

`instanciate()` calls the private `__resolve_loops()` method [barf/arch/translator.py:165-193](). This does two things:

1. **Label stripping**: Iterates through the accumulated instruction list, records the index of each `ReilLabel` by name, and removes `ReilLabel` objects from the list.
2. **JCC patching**: For any `JCC` instruction whose third operand is still a `ReilLabel`, replaces it with a concrete `ReilImmediateOperand` using `to_reil_address(address, label_index)`.

The address passed to `instanciate()` is the native assembly address of the instruction being translated. REIL addresses are encoded with the upper 24 bits holding the assembly address and the lower 8 bits holding the intra-sequence offset (see [REIL Container and Address Utilities](#3.3)).

**`TranslationBuilder` interaction diagram:**

```mermaid
sequenceDiagram
    participant "arch._translate()" as arch
    participant "TranslationBuilder" as tb
    participant "ReilBuilder" as rb
    participant "VariableNamer" as vn

    arch->>tb: "tb = TranslationBuilder(ir_name_generator, arch_info)"
    arch->>tb: "tb.temporal(32)"
    tb->>vn: "get_next() -> 't0'"
    vn-->>tb: "'t0'"
    tb-->>arch: "ReilRegisterOperand('t0', 32)"
    arch->>rb: "rb.gen_add(op1, op2, tmp)"
    rb-->>arch: "ReilInstruction(ADD, op1, op2, tmp)"
    arch->>tb: "tb.add(instr)"
    arch->>tb: "tb.instanciate(0x1000)"
    tb-->>arch: "List[ReilInstruction] with addresses resolved"
```

Sources: [barf/arch/translator.py:137-193]()

---

## `FlagTranslator`

Defined at [barf/arch/translator.py:45-68]().

`FlagTranslator` wraps an `ArchitectureInformation` object and provides attribute-style and dictionary-style access to flag registers. It validates that the requested flag is in `arch.registers_flags` and returns a cached `ReilRegisterOperand` of the correct size.

```python
# Both of these are equivalent ways to access the carry flag:
self._flags.cf        # attribute access via __getattr__
self._flags["cf"]     # dictionary access via __getitem__
```

If an invalid flag name is used, a `TranslationError` is raised. Flag names are normalized to lowercase before lookup.

In the ARM translator, a `FlagTranslator` is instantiated and stored as `self._flags` [barf/arch/arm/translator.py:369](). The ARM-specific `ArmFlagTranslator` then uses `self._flags` to obtain operands when generating flag-update REIL instructions.

Sources: [barf/arch/translator.py:45-68](), [barf/arch/arm/translator.py:365-371]()

---

## `RegisterTranslator`

Defined at [barf/arch/translator.py:71-94]().

`RegisterTranslator` is the GP-register counterpart to `FlagTranslator`. It wraps `ArchitectureInformation` and validates names against `arch.registers_gp_all`. It also caches `ReilRegisterOperand` instances.

```python
self._registers = RegisterTranslator(self._arch_info)
eax = self._registers.eax    # attribute-style
eax = self._registers["eax"] # item-style
```

If a name is not in `registers_gp_all`, a `TranslationError` is raised.

Sources: [barf/arch/translator.py:71-94](), [barf/arch/arm/translator.py:365]()

---

## `VariableNamer` and Temporary Registers

`VariableNamer` (from `barf/utils/utils.py`) is used by `InstructionTranslator` to produce unique names for REIL temporary registers across all translated instructions in a session.

- Initialized as `VariableNamer("t", separator="")` [barf/arch/translator.py:102]()
- Produces names: `t0`, `t1`, `t2`, ...
- `reset()` on `InstructionTranslator` calls `_ir_name_generator.reset()`, restarting from `t0`.
- Each call to `tb.temporal(size)` advances the counter.

Temporaries are scoped to the current translation session. The `reset()` method is called by the BARF framework between translation calls to prevent unbounded growth of temporary register indices.

Sources: [barf/arch/translator.py:99-119]()

---

## Helper Functions in `barf/arch/helper.py`

The module [barf/arch/helper.py]() provides stateless utility functions used by translation code in both architectures. These functions emit REIL instructions into a provided `TranslationBuilder` and return a result `ReilRegisterOperand`. They operate directly on the builder, so their output is automatically included in the accumulated instruction list.

| Function | Description |
|---|---|
| `extract_bit(tb, reg, bit)` | Shifts `reg` right by `bit` positions, ANDs with 1, returns 1-bit temp. |
| `extract_msb(tb, reg)` | Returns the MSB of `reg` (calls `extract_bit` at `reg.size - 1`). |
| `negate_reg(tb, reg)` | XORs `reg` with all-ones mask, returns result temp. |
| `and_regs(tb, reg1, reg2)` | ANDs two registers, returns result temp. |
| `or_regs(tb, reg1, reg2)` | ORs two registers, returns result temp. |
| `xor_regs(tb, reg1, reg2)` | XORs two registers, returns result temp. |
| `equal_regs(tb, reg1, reg2)` | Returns 1 if regs are equal (XOR then negate). |
| `unequal_regs(tb, reg1, reg2)` | Returns 1 if regs differ (XOR). |
| `jump_to(tb, target)` | Emits unconditional JCC (condition = immediate 1). |
| `jump_if_zero(tb, reg, label)` | Emits BISZ then conditional JCC to label. |
| `overflow_from_sub(tb, oprnd0, oprnd1, result)` | Computes overflow condition for subtraction. |
| `add_to_reg(tb, reg, value)` | Emits ADD, returns result temp. |
| `sub_to_reg(tb, reg, value)` | Emits SUB, returns result temp. |
| `shift_reg(tb, reg, sh)` | Emits BSH, returns result temp. |
| `extract_bit_with_register(tb, reg, bit)` | Like `extract_bit` but bit number is a register (runtime value). |
| `greater_than_or_equal(tb, reg1, reg2)` | Returns 1 if `reg1 >= reg2` (uses SUB, sign bit, overflow). |

These helpers use `ReilBuilder` static methods directly (`ReilBuilder.gen_bsh`, `ReilBuilder.gen_and`, etc.) [barf/arch/helper.py:54-63]().

Sources: [barf/arch/helper.py:32-173]()

---

## How Architecture Translators Use the Framework

The diagram below maps the abstract base classes to the concrete ARM implementation:

```mermaid
classDiagram
    class TranslationBuilder {
        +_ir_name_generator: VariableNamer
        +_instructions: list
        +_builder: ReilBuilder
        +_arch_info: ArchitectureInformation
        +add(instruction)
        +temporal(size) ReilRegisterOperand
        +immediate(value, size) ReilImmediateOperand
        +label(name) ReilLabel
        +instanciate(address) list
    }
    class FlagTranslator {
        +__arch: ArchitectureInformation
        +__flags: dict
        +__getattr__(flag) ReilRegisterOperand
        +__getitem__(flag) ReilRegisterOperand
    }
    class RegisterTranslator {
        +__arch: ArchitectureInformation
        +__registers: dict
        +__getattr__(register) ReilRegisterOperand
        +__getitem__(register) ReilRegisterOperand
    }
    class InstructionTranslator {
        +_ir_name_generator: VariableNamer
        +translate(instruction)
        +reset()
        #_translate(instruction)
    }
    class ArmTranslator {
        +_arch_info: ArmArchitectureInformation
        +_builder: ReilBuilder
        +_registers: RegisterTranslator
        +_flags: FlagTranslator
        +_flag_translator: ArmFlagTranslator
        +_reg_acc_translator: ArmOperandAccessTranslator
        #_translate(instruction)
    }
    class ArmFlagTranslator {
        +update_nf(tb, op0, op1, result)
        +update_zf(tb, op0, op1, result)
        +update_flags_data_proc_add(tb, op0, op1, result)
        +update_flags_data_proc_sub(tb, op0, op1, result)
        +update_flags_data_proc_other(tb, second_operand, op0, op1, result)
    }
    class ArmOperandAccessTranslator {
        +read(tb, arm_operand) ReilOperand
        +write(tb, arm_operand, value)
        +compute_shifted_register(tb, sh_op)
        +compute_memory_address(tb, mem_operand)
    }

    InstructionTranslator <|-- ArmTranslator
    ArmTranslator --> TranslationBuilder : "creates per instruction"
    ArmTranslator --> FlagTranslator : "_flags"
    ArmTranslator --> RegisterTranslator : "_registers"
    ArmTranslator --> ArmFlagTranslator : "_flag_translator"
    ArmTranslator --> ArmOperandAccessTranslator : "_reg_acc_translator"
    ArmFlagTranslator --> FlagTranslator : "uses _flags"
    ArmFlagTranslator --> TranslationBuilder : "emits via tb.add()"
    ArmOperandAccessTranslator --> TranslationBuilder : "emits via tb.add()"
```

Sources: [barf/arch/translator.py:45-193](), [barf/arch/arm/translator.py:349-413]()

---

## Translation Dispatch Pattern

Each architecture implements `_translate()` by looking up a mnemonic-keyed dispatcher dictionary. The `TranslationBuilder` (`tb`) is passed along to each specific translation function, which emits REIL instructions by calling `tb.add(self._builder.gen_*(...))`  and allocates temporaries with `tb.temporal(size)`.

For ARM, the dispatch flow in `ArmTranslator._translate()` is [barf/arch/arm/translator.py:381-413]():

1. Create a new `TranslationBuilder` with the shared `_ir_name_generator`.
2. If the instruction has a condition code (other than `AL`), pre-pend a conditional JCC that skips the instruction body if the condition is not met.
3. Look up `instruction.mnemonic` in `translators.dispatcher` (the merged dict from `barf/arch/arm/translators/__init__.py`).
4. If found, call the translation function with `(self, tb, instruction)`.
5. If not found, emit a `gen_unkn()` REIL instruction and log a warning.
6. Call `tb.instanciate(instruction.address)` and return the result.

The `barf/arch/arm/translators/__init__.py` merges dispatcher dicts from three sub-modules:

| Sub-module | Instructions |
|---|---|
| `branch.py` | `b`, `bl`, `bx`, `blx`, `bne`, `beq`, and other conditional branches |
| `data.py` | `mov`, `and`, `orr`, `add`, `sub`, `cmp`, `mul`, `lsl`, etc. |
| `loadstore.py` | `ldr`, `str`, `ldrb`, `strb`, `ldm`, `stm`, `push`, `pop`, etc. |

Sources: [barf/arch/arm/translator.py:381-413](), [barf/arch/arm/translators/__init__.py:31-34]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| Instruction mnemonic not in dispatcher | `gen_unkn()` emitted; warning logged via `_log_not_supported_instruction()` |
| Exception raised inside `_translate()` | Caught in `translate()`; error logged via `_log_translation_exception()`; `TranslationError` re-raised |
| Invalid flag name in `FlagTranslator` | `TranslationError("Invalid flag")` raised immediately |
| Invalid register name in `RegisterTranslator` | `TranslationError("Invalid register")` raised immediately |

Sources: [barf/arch/translator.py:41-134](), [barf/arch/arm/translator.py:408-412]()

---

# Page: x86 Architecture

# x86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/arch/arm/README.md](barf/arch/arm/README.md)
- [barf/arch/arm/__init__.py](barf/arch/arm/__init__.py)
- [barf/arch/arm/disassembler.py](barf/arch/arm/disassembler.py)
- [barf/arch/arm/parser.py](barf/arch/arm/parser.py)
- [barf/arch/disassembler.py](barf/arch/disassembler.py)
- [barf/arch/translator.py](barf/arch/translator.py)
- [barf/arch/x86/disassembler.py](barf/arch/x86/disassembler.py)
- [barf/arch/x86/translator.py](barf/arch/x86/translator.py)
- [barf/arch/x86/translators/__init__.py](barf/arch/x86/translators/__init__.py)
- [barf/arch/x86/translators/arithmetic.py](barf/arch/x86/translators/arithmetic.py)
- [barf/arch/x86/translators/bitwise.py](barf/arch/x86/translators/bitwise.py)
- [barf/arch/x86/translators/control.py](barf/arch/x86/translators/control.py)
- [barf/arch/x86/translators/flag.py](barf/arch/x86/translators/flag.py)
- [barf/arch/x86/translators/logical.py](barf/arch/x86/translators/logical.py)
- [barf/arch/x86/translators/misc.py](barf/arch/x86/translators/misc.py)
- [barf/arch/x86/translators/sse.py](barf/arch/x86/translators/sse.py)
- [barf/arch/x86/translators/string.py](barf/arch/x86/translators/string.py)
- [barf/arch/x86/translators/transfer.py](barf/arch/x86/translators/transfer.py)
- [examples/misc/emulate_binary.py](examples/misc/emulate_binary.py)

</details>



This page documents the x86-specific components in BARF: the disassembler, operand translator, flag translator, and the per-category instruction translation modules. Together these components form a pipeline that converts x86 (32-bit and 64-bit) machine instructions into REIL sequences.

For the abstract base classes that x86 builds on (e.g., `InstructionTranslator`, `TranslationBuilder`, `FlagTranslator`, `RegisterTranslator`) see [Translation Framework](#4.1). For REIL itself see [REIL Intermediate Language](#3). For the ARM equivalent of this page see [ARM Architecture](#4.3).

---

## Component Overview

The x86 support layer is split across several files under `barf/arch/x86/`:

| File | Primary class(es) |
|---|---|
| `barf/arch/x86/disassembler.py` | `X86Disassembler` |
| `barf/arch/x86/translator.py` | `X86Translator`, `X86FlagTranslator`, `X86OperandAccessTranslator` |
| `barf/arch/x86/translators/__init__.py` | combined `dispatcher` dict |
| `barf/arch/x86/translators/arithmetic.py` | arithmetic instruction handlers |
| `barf/arch/x86/translators/logical.py` | logical instruction handlers |
| `barf/arch/x86/translators/bitwise.py` | bitwise/shift instruction handlers |
| `barf/arch/x86/translators/control.py` | control-flow instruction handlers |
| `barf/arch/x86/translators/transfer.py` | data-transfer instruction handlers |
| `barf/arch/x86/translators/string.py` | string instruction handlers |
| `barf/arch/x86/translators/misc.py` | miscellaneous instruction handlers |
| `barf/arch/x86/translators/sse.py` | SSE/SIMD instruction handlers |
| `barf/arch/x86/translators/flag.py` | EFLAGS instruction handlers |

Sources: [barf/arch/x86/disassembler.py:1-98](), [barf/arch/x86/translator.py:1-395](), [barf/arch/x86/translators/__init__.py:1-49]()

---

## Pipeline Diagram

The following diagram shows how a raw x86 byte sequence becomes a REIL instruction list.

**x86 disassembly and translation pipeline**

```mermaid
flowchart TD
    A["raw bytes + address"] --> B["X86Disassembler.disassemble()"]
    B --> C["Cs.disasm_lite() (Capstone)"]
    C --> D["asm string + size"]
    D --> E["X86Parser.parse()"]
    E --> F["X86Instruction (mnemonic, operands, bytes, address, size)"]
    F --> G["X86Translator._translate()"]
    G --> H{"mnemonic in dispatcher?"}
    H -- yes --> I["handler(self, tb, instruction)"]
    H -- no --> J["tb.add(gen_unkn())"]
    I --> K["TranslationBuilder.instanciate()"]
    J --> K
    K --> L["list of ReilInstruction"]
```

Sources: [barf/arch/x86/disassembler.py:60-97](), [barf/arch/x86/translator.py:376-394]()

---

## X86Disassembler

`X86Disassembler` ([barf/arch/x86/disassembler.py:42-97]()) wraps the Capstone disassembly engine and feeds its output through an `X86Parser` to produce structured instruction objects.

### Constructor

```
X86Disassembler(architecture_mode)
```

`architecture_mode` must be one of `ARCH_X86_MODE_32` or `ARCH_X86_MODE_64`. Internally this maps to Capstone constants:

| BARF constant | Capstone constant |
|---|---|
| `ARCH_X86_MODE_32` | `CS_MODE_32` |
| `ARCH_X86_MODE_64` | `CS_MODE_64` |

The constructor creates a `Cs(CS_ARCH_X86, ...)` instance and an `X86Parser` instance, both keyed to the same mode.

### `disassemble(data, address)`

[barf/arch/x86/disassembler.py:60-74]()

1. Calls `_cs_disassemble_one(data, address)` to get `(asm_string, size)`.
2. Passes `asm_string` to `X86Parser.parse()` to get an `X86Instruction`.
3. Attaches `address`, `size`, and the raw `bytes` slice to the instruction.
4. Raises `DisassemblerError` if Capstone or the parser returns nothing.

### `_cs_disassemble_one(data, address)`

[barf/arch/x86/disassembler.py:81-97]()

Calls `disasm_lite()` for a single instruction. Applies a quirk fix: if Capstone returns a lone prefix token (`"repne"`, `"rep"`, `"lock"`, `"data16"`) without an operand, it is discarded and `("", 0)` is returned so that callers see a failed disassembly rather than a partial one.

Sources: [barf/arch/x86/disassembler.py:42-97]()

---

## X86Translator

`X86Translator` ([barf/arch/x86/translator.py:337-394]()) extends `InstructionTranslator` and is the main entry point for converting a parsed `X86Instruction` into a list of `ReilInstruction` objects.

### Constructor

[barf/arch/x86/translator.py:341-374]()

The constructor sets up all collaborators needed during translation:

| Attribute | Type | Purpose |
|---|---|---|
| `_arch_info` | `X86ArchitectureInformation` | register names, sizes, alias map |
| `_builder` | `ReilBuilder` | creates REIL instruction objects |
| `_registers` | `RegisterTranslator` | named access to GP registers as `ReilRegisterOperand` |
| `_reg_acc_translator` | `X86OperandAccessTranslator` | read/write x86 operands |
| `_flags` | `FlagTranslator` | named access to flag registers |
| `_flag_translator` | `X86FlagTranslator` | flag update logic |
| `_sp`, `_bp`, `_ip` | `ReilRegisterOperand` | mode-specific stack/frame/instruction-pointer registers |
| `_ws` | `ReilImmediateOperand` | word size in bytes (4 for 32-bit, 8 for 64-bit) |

Mode-specific register assignment:

| Mode | `_sp` | `_bp` | `_ip` |
|---|---|---|---|
| `ARCH_X86_MODE_32` | `esp` | `ebp` | `eip` |
| `ARCH_X86_MODE_64` | `rsp` | `rbp` | `rip` |

### `_translate(instruction)`

[barf/arch/x86/translator.py:376-394]()

1. Reads the mnemonic string.
2. **`movsd` disambiguation**: if the mnemonic is `"movsd"` and the first raw byte is not `\xa4` or `\xa5` (string move opcodes), the mnemonic is rewritten to `"movsd_sse"` so it routes to the SSE handler instead of the string handler.
3. Constructs a fresh `TranslationBuilder` (which owns the instruction list).
4. Looks up the mnemonic in the combined `dispatcher` dict. If found, calls `dispatcher[mnemonic](self, tb, instruction)`. If not found, adds a `gen_unkn()` instruction and logs a warning.
5. Returns `tb.instanciate(instruction.address)`, which resolves label references and assigns REIL addresses.

Sources: [barf/arch/x86/translator.py:337-394]()

---

## X86FlagTranslator

`X86FlagTranslator` ([barf/arch/x86/translator.py:49-205]()) contains all x86 EFLAGS update logic. It operates on a `FlagTranslator` instance (`self._flags`) to obtain `ReilRegisterOperand` handles for each flag, and on a `TranslationBuilder` (`tb`) to emit REIL instructions that compute flag values.

### Flag update methods

| Method | Flag updated | Notes |
|---|---|---|
| `update_cf(tb, oprnd0, result)` | CF | Masks bit at position `oprnd0.size` in the double-wide result |
| `update_of(tb, oprnd0, oprnd1, result, subtraction=False)` | OF | Compares sign bits of both inputs and the result; inverts `oprnd1` sign for subtraction |
| `update_sf(tb, oprnd0, result)` | SF | Extracts the MSB of the result at position `oprnd0.size - 1` |
| `update_zf(tb, oprnd0, result)` | ZF | Masks lower `oprnd0.size` bits of result, applies `gen_bisz` |
| `update_af(tb, oprnd0, oprnd1, subtraction=False, cf=None)` | AF | Operates on lower 4 bits; adds/subtracts optional carry |
| `update_pf(tb, result)` | PF | XOR-folds the low byte in stages (÷4, ÷2, ÷1), then inverts bit 0 |
| `undefine_flag(tb, flag)` | any | Stores 0 (matches observed CPU behavior for "undefined" flags) |
| `clear_flag(tb, flag)` | any | Stores 0 |
| `set_flag(tb, flag)` | any | Stores 1 |

All flag computations use only REIL primitives (`gen_and`, `gen_bsh`, `gen_xor`, `gen_bisz`, etc.) and never read or write x86 registers directly.

Sources: [barf/arch/x86/translator.py:49-205]()

---

## X86OperandAccessTranslator

`X86OperandAccessTranslator` ([barf/arch/x86/translator.py:208-334]()) bridges x86 operand types to REIL operands. It is consulted by every instruction handler via `self._reg_acc_translator`.

### `read(tb, x86_operand)`

[barf/arch/x86/translator.py:220-232]()

| Operand type | REIL output |
|---|---|
| `X86ImmediateOperand` | `ReilImmediateOperand(value, size)` (no instructions emitted) |
| `X86RegisterOperand` | `ReilRegisterOperand(name, size)` (no instructions emitted) |
| `X86MemoryOperand` | temporal register; emits `gen_ldm(addr, temporal)` |

### `write(tb, x86_operand, value)`

[barf/arch/x86/translator.py:234-258]()

| Operand type | Behavior |
|---|---|
| `X86RegisterOperand` | Emits `gen_str(value, reil_operand)`. In 64-bit mode with a 32-bit destination register, first zeroes the full 64-bit base register before writing. |
| `X86MemoryOperand` | Resolves address, then emits `gen_stm(value, addr)`. |

**64-bit zero-extension**: When `ARCH_X86_MODE_64` is active and the destination is a 32-bit register that has a 64-bit alias, `write()` issues `gen_str(0, base_reg_64)` before writing the 32-bit value. This correctly implements the x86-64 rule that any write to a 32-bit register zeroes the upper 32 bits.

### `resolve_memory_access(tb, x86_mem_operand)`

[barf/arch/x86/translator.py:261-322]()

Converts an `X86MemoryOperand` (which may have `base`, `index`, `scale`, `displacement`, and `segment` fields) into a single `ReilRegisterOperand` or `ReilImmediateOperand` holding the effective address.

**Address computation formula**: `addr = base + (index * scale) + displacement`

Each non-zero component conditionally emits REIL arithmetic:

1. If `base` present: starts with `ReilRegisterOperand(base_name, size)`.
2. If `index` present and `scale != 0`: emits `gen_mul(index, scale, scaled_index)`, then optionally `gen_add(addr, scaled_index, tmp)`.
3. If `displacement != 0`: emits `gen_add(addr, disp, tmp)`.
4. **Segment registers**: `gs` and `fs` are handled by adding a synthetic register (`gs_base_addr` or `fs_base_addr`) to the address. Other segments are not implemented.

Sources: [barf/arch/x86/translator.py:208-334]()

---

## Dispatcher Mechanism

The dispatcher is a plain Python `dict` mapping mnemonic strings to handler functions. Each handler has the signature:

```
handler(self, tb, instruction)
```

where `self` is the `X86Translator` instance, `tb` is a `TranslationBuilder`, and `instruction` is the parsed `X86Instruction`.

**Dispatcher aggregation diagram**

```mermaid
flowchart TD
    I["translators/__init__.py\nmerges all sub-dispatchers"] --> A["arithmetic_dispatcher"]
    I --> B["bitwise_dispatcher"]
    I --> C["control_dispatcher"]
    I --> D["flag_dispatcher"]
    I --> E["logical_dispatcher"]
    I --> F["misc_dispatcher"]
    I --> G["sse_dispatcher"]
    I --> H["string_dispatcher"]
    I --> J["transfer_dispatcher"]
    A & B & C & D & E & F & G & H & J --> K["dispatcher dict\n(mnemonic -> handler fn)"]
    K --> L["X86Translator._translate()\ndispatcher[mnemonic](self, tb, instr)"]
```

Sources: [barf/arch/x86/translators/__init__.py:1-49](), [barf/arch/x86/translator.py:387-391]()

---

## Per-Category Translation Modules

Each sub-module defines handler functions and exports a `dispatcher` dict. The functions are module-level (not methods) but receive `self` as their first argument so they can call `self._builder`, `self._flags`, `self._flag_translator`, `self._reg_acc_translator`, and `self._arch_mode`.

### arithmetic.py

[barf/arch/x86/translators/arithmetic.py]()

| Mnemonics | Notes |
|---|---|
| `add`, `adc`, `sub`, `sbb` | Computes using double-wide temporals to capture carry; updates OF, SF, ZF, AF, CF, PF |
| `cmp` | Like `sub` but discards result (only flags) |
| `inc`, `dec` | CF is not updated by `dec`/`inc` per x86 spec |
| `neg` | CF = 1 unless source is 0 |
| `mul`, `imul` | Implicit operands (AX/DX:AX/EDX:EAX/RDX:RAX) via `__get_mul_implicit_operands()`; 1-, 2-, and 3-operand forms of `imul` handled |
| `div`, `idiv` | Implicit dividend pair via `__get_div_implicit_operands()`; all flags undefined |

### logical.py

[barf/arch/x86/translators/logical.py]()

| Mnemonics | Flag behavior |
|---|---|
| `and`, `or`, `xor` | OF and CF cleared; SF, ZF, PF updated; AF undefined |
| `not` | No flags affected (XOR with all-ones mask) |

### bitwise.py

[barf/arch/x86/translators/bitwise.py]()

| Mnemonics | Notes |
|---|---|
| `test` | AND without storing result; OF/CF cleared, SF/ZF/PF updated |
| `bt`, `bts` | CF set to selected bit value |
| `bsf` | Bit scan forward; REIL loop emitted with labels |
| `shl`/`sal`, `shr`, `sar` | Shift left/right; count masked to 5 or 6 bits depending on operand size |
| `rol`, `ror`, `rcl`, `rcr` | Rotate operations; count masking and mod arithmetic applied per operand size |
| `shld`, `shrd` | Double-precision shifts |
| `setcc` variants | All condition codes (seta, setb, etc.) routed through `X86ConditionCodeHelper.evaluate_cc()` |

### control.py

[barf/arch/x86/translators/control.py]()

| Mnemonics | Notes |
|---|---|
| `jmp` | Unconditional; emits `gen_jcc(1, addr)` |
| `jcc` variants | All condition codes (ja, jae, jb, ..., jz, jnz, etc.) evaluated via `X86ConditionCodeHelper.evaluate_cc()` |
| `jecxz` | Implicitly reads ECX; emits `gen_bisz(ecx, tmp); gen_jcc(tmp, addr)` |
| `call` | Decrements SP, stores return address via `gen_stm`, jumps |
| `ret` | Pops return address, optional stack cleanup operand |
| `loop`, `loope`, `loopne`, `loopz`, `loopnz` | Decrements ECX/RCX; conditional jump |

REIL targets for branches always use the REIL address encoding (native address shifted left by 8). The helper `_translate_address()` ([barf/arch/x86/translators/control.py:331-344]()) performs this shift.

### transfer.py

[barf/arch/x86/translators/transfer.py]()

| Mnemonics | Notes |
|---|---|
| `mov` | Direct read/write via `_reg_acc_translator` |
| `movsx`, `movzx` | Sign/zero extension using `gen_sext` or masking |
| `cmovcc` variants | Conditional move; 64-bit destinations: writes `dst` to itself first to enforce upper-32-bit zeroing even when condition is false |
| `push`, `pop` | Adjusts `_sp` by `_ws`; loads/stores via `gen_ldm`/`gen_stm` |
| `xchg` | Swaps two operands through a temporary |
| `cmpxchg` | Atomic-compare-and-exchange semantics; reads implicit accumulator |
| `bswap` | Byte-reversal implemented as a byte-by-byte loop in REIL |
| `cdq`, `cdqe` | Sign-extends EAX → EDX:EAX or RAX |
| `xlatb` | Table lookup using AL as offset into [EBX/RBX+AL] |

### string.py

[barf/arch/x86/translators/string.py]()

Handles the x86 string instruction family (`movs`, `cmps`, `scas`, `lods`, `stos`) in byte/word/dword/qword variants.

**DF-flag pointer update**: All string instructions must update their pointer register(s) either forward or backward depending on the Direction Flag (DF). This is emitted as a conditional branch in REIL using `gen_bisz(df, df_zero); gen_jcc(df_zero, forward_lbl)`.

**REP prefix support**: If `instruction.prefix` is set, two helpers bracket the instruction body:

- `_rep_prefix_begin()` ([barf/arch/x86/translators/string.py:465-485]()): emits the loop label and a `gen_bisz(counter, counter_zero); gen_jcc(counter_zero, end_addr)` guard.
- `_rep_prefix_end()` ([barf/arch/x86/translators/string.py:488-521]()): decrements the counter register (CL/CX/ECX/RCX), checks termination, and for `repz`/`repe` or `repnz`/`repne` adds the ZF-based exit condition.

### misc.py

[barf/arch/x86/translators/misc.py]()

| Mnemonic | REIL translation |
|---|---|
| `nop` | `gen_nop()` |
| `hlt` | `gen_unkn()` |
| `lea` | Calls `resolve_memory_access()` to compute the address, then writes the address value (not the memory contents) to the destination |
| `leave` | `SP ← BP; BP ← [SP]; SP ← SP + ws` |

### flag.py

[barf/arch/x86/translators/flag.py]()

Handles EFLAGS manipulation instructions: `clc`, `stc`, `cld`, `std`, `lahf`, `sahf`, `pushf`/`pushfd`/`pushfq`, `popf`/`popfd`/`popfq`.

`lahf` packs SF, ZF, 0, AF, 0, PF, 1, CF into the AH register using a sequence of `gen_bsh` and `gen_or` operations. `sahf` is the reverse. `pushf`/`popf` serialize/deserialize the flags to/from the stack in the same order.

### sse.py

[barf/arch/x86/translators/sse.py]()

Covers a subset of SSE/MMX instructions. Because REIL is not a vector IR, SIMD operations are lowered to scalar REIL loops.

| Mnemonic | Approach |
|---|---|
| `movaps`, `movdqa`, `movdqu`, `movd`, `movq`, `movsd_sse` | Straight `gen_str` |
| `movhpd`, `movlpd` | High/low 64-bit lane manipulation using `gen_bsh` and `gen_or` |
| `pcmpeqb` | Per-byte equality loop using `gen_bisz` and `gen_mul` |
| `pminub` | Per-byte unsigned minimum using subtraction and sign bit selection |
| `pmovmskb` | Packs MSBs of each byte into a scalar register |
| `pshufd` | Extracts and permutes 32-bit dwords using the `ORDER` byte |
| `pslldq`, `psrldq` | Shift-by-byte using count clamping and `gen_bsh` |
| `psubb` | Per-byte subtraction loop |
| `punpcklbw`, `punpcklwd`, `punpcklqdq` | Interleave low elements |
| `pxor`, `por` | Bitwise ops directly on the whole register |

---

## Instruction-to-REIL Data Flow

The following diagram shows the relationships between the key code entities involved when translating a single instruction.

**Data flow: X86Instruction → REIL list**

```mermaid
flowchart LR
    X86Instruction["X86Instruction\n(mnemonic, operands, bytes)"]
    X86Translator["X86Translator._translate()"]
    dispatcher["dispatcher dict\n(translators/__init__.py)"]
    handler["handler(self, tb, instr)"]
    TB["TranslationBuilder\n(tb)"]
    OAT["X86OperandAccessTranslator\n._reg_acc_translator.read()/write()"]
    FT["X86FlagTranslator\n._flag_translator.update_cf() etc."]
    RB["ReilBuilder\n._builder.gen_add() etc."]
    ReilList["list of ReilInstruction"]

    X86Instruction --> X86Translator
    X86Translator --> dispatcher
    dispatcher --> handler
    handler --> TB
    handler --> OAT
    handler --> FT
    OAT --> RB
    FT --> RB
    RB --> TB
    TB --> ReilList
```

Sources: [barf/arch/x86/translator.py:337-394](), [barf/arch/x86/translators/__init__.py:29-48]()

---

## 32-bit vs. 64-bit Mode Differences

| Feature | 32-bit (`ARCH_X86_MODE_32`) | 64-bit (`ARCH_X86_MODE_64`) |
|---|---|---|
| Stack/frame/IP registers | `esp`, `ebp`, `eip` | `rsp`, `rbp`, `rip` |
| Word size (`_ws`) | `4` (32-bit immediate) | `8` (64-bit immediate) |
| Counter register in `loop`/`rep` | `ecx` (32-bit) | `rcx` (64-bit) |
| 32-bit register write | no zeroing of upper bits | zeroes upper 32 bits of the 64-bit alias |
| String src/dst registers | `esi`/`edi` | `rsi`/`rdi` |
| Address size in memory resolution | `_arch_info.architecture_size` (32) | `_arch_info.architecture_size` (64) |

Sources: [barf/arch/x86/translator.py:361-374](), [barf/arch/x86/translator.py:234-246](), [barf/arch/x86/translators/string.py:572-591](), [barf/arch/x86/translators/control.py:352-358]()

---

# Page: ARM Architecture

# ARM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/arch/arm/README.md](barf/arch/arm/README.md)
- [barf/arch/arm/__init__.py](barf/arch/arm/__init__.py)
- [barf/arch/arm/arm.py](barf/arch/arm/arm.py)
- [barf/arch/arm/disassembler.py](barf/arch/arm/disassembler.py)
- [barf/arch/arm/helpers.py](barf/arch/arm/helpers.py)
- [barf/arch/arm/parser.py](barf/arch/arm/parser.py)
- [barf/arch/arm/translator.py](barf/arch/arm/translator.py)
- [barf/arch/arm/translators/__init__.py](barf/arch/arm/translators/__init__.py)
- [barf/arch/arm/translators/branch.py](barf/arch/arm/translators/branch.py)
- [barf/arch/arm/translators/data.py](barf/arch/arm/translators/data.py)
- [barf/arch/arm/translators/loadstore.py](barf/arch/arm/translators/loadstore.py)
- [barf/arch/disassembler.py](barf/arch/disassembler.py)
- [barf/arch/helper.py](barf/arch/helper.py)
- [barf/arch/translator.py](barf/arch/translator.py)
- [barf/arch/x86/disassembler.py](barf/arch/x86/disassembler.py)
- [examples/misc/emulate_binary.py](examples/misc/emulate_binary.py)

</details>



This page documents the ARM 32-bit architecture support in BARF. It covers the disassembler, parser, translator, flag handling, operand types, condition codes, and load/store multiple addressing modes. All components live under `barf/arch/arm/`.

For the abstract base classes that the ARM translator inherits from (`InstructionTranslator`, `TranslationBuilder`, `FlagTranslator`, `RegisterTranslator`), see [Translation Framework](#4.1). For the x86 equivalents, see [x86 Architecture](#4.2).

---

## Component Overview

The ARM pipeline consists of four main stages: disassembly, instruction representation, translation, and flag/operand access helpers.

**ARM Architecture Pipeline**

```mermaid
flowchart LR
    RawBytes["Raw bytes"]
    ArmDisassembler["ArmDisassembler\nbarf/arch/arm/disassembler.py"]
    Capstone["Capstone\nCS_ARCH_ARM"]
    ArmInstruction["ArmInstruction\nbarf/arch/arm/arm.py"]
    ArmTranslator["ArmTranslator\nbarf/arch/arm/translator.py"]
    TranslationBuilder["TranslationBuilder"]
    Dispatcher["translators.dispatcher\nbarf/arch/arm/translators/__init__.py"]
    ReilInstructions["REIL Instructions"]

    RawBytes --> ArmDisassembler
    ArmDisassembler --> Capstone
    Capstone --> ArmDisassembler
    ArmDisassembler --> ArmInstruction
    ArmInstruction --> ArmTranslator
    ArmTranslator --> TranslationBuilder
    ArmTranslator --> Dispatcher
    Dispatcher --> TranslationBuilder
    TranslationBuilder --> ReilInstructions
```

Sources: [barf/arch/arm/disassembler.py:180-257](), [barf/arch/arm/translator.py:349-413](), [barf/arch/arm/translators/__init__.py:1-34]()

---

## Architecture Information

`ArmArchitectureInformation` (defined in `barf/arch/arm/arm.py`) extends `ArchitectureInformation` and describes the static properties of the ARM 32-bit ISA.

**Register layout:**

| Category | Registers | Size |
|---|---|---|
| General purpose (base) | `r0`–`r15`, `apsr` | 32-bit |
| Aliases | `sp` (r13), `lr` (r14), `pc` (r15), `fp` (r11) | 32-bit |
| Flags | `nf`, `zf`, `cf`, `vf` | 1-bit |

Flag bits are stored as sub-fields of `apsr`:

| Flag | Bit in `apsr` |
|---|---|
| `nf` | 31 |
| `zf` | 30 |
| `cf` | 29 |
| `vf` | 28 |

Both `ARCH_ARM_MODE_ARM` and `ARCH_ARM_MODE_THUMB` report 32-bit architecture/operand/address sizes. The maximum instruction size is 4 bytes in both modes (Thumb 2 can also be 4 bytes).

[barf/arch/arm/arm.py:146-377]()

**Selected identification methods on `ArmArchitectureInformation`:**

| Method | Description |
|---|---|
| `instr_is_ret(instruction)` | `True` for `pop` writing `pc` / `r15`, or `ldr` with `pc` / `r15` as destination |
| `instr_is_call(instruction)` | `True` if mnemonic is `bl` |
| `instr_is_branch(instruction)` | Checks `mnemonic_full` against a fixed list of branch mnemonics |
| `instr_is_branch_cond(instruction)` | Checks `mnemonic_full` against conditional branch mnemonics |
| `stack_pointer_register()` | Returns `"r13"` |
| `instr_pointer_register()` | Returns `"r15"` |
| `flags_register()` | Returns `"apsr"` |

Sources: [barf/arch/arm/arm.py:281-333]()

---

## Disassembler

`ArmDisassembler` (in `barf/arch/arm/disassembler.py`) wraps Capstone and translates its output into BARF's `ArmInstruction` objects.

### Mode Selection

Two Capstone instances are created at construction time and cached:

| BARF mode constant | Capstone mode |
|---|---|
| `ARCH_ARM_MODE_ARM` | `CS_MODE_ARM` |
| `ARCH_ARM_MODE_THUMB` | `CS_MODE_THUMB` |

Both instances are configured with `detail = True` so that operand metadata is available.

[barf/arch/arm/disassembler.py:245-257]()

### `disassemble(data, address, architecture_mode=None)`

1. Selects the active Capstone instance based on `architecture_mode`.
2. Calls `_cs_disassemble_one` which calls `Cs.disasm`. If Thumb fails to decode, it falls back to ARM mode.
3. Calls `_cs_translate_insn` to build an `ArmInstruction`.
4. Sets `address`, `size`, and `bytes` on the result.

[barf/arch/arm/disassembler.py:197-220]()

### Capstone-to-BARF Translation (`_cs_translate_insn`)

This method performs several normalization steps on the Capstone instruction:

1. **Register list detection**: If `{` is present in `op_str`, operands are repackaged as `ArmRegisterListOperand`.
2. **Width suffix removal**: `.w` / `.n` suffixes (Thumb 2 encoding hints) are stripped from the mnemonic.
3. **Condition code extraction**: The CC suffix (e.g., `eq`) is removed from the mnemonic and stored in `ArmInstruction.condition_code`.
4. **Update-flags suffix**: The trailing `s` is stripped and `ArmInstruction.update_flags` is set.
5. **LDM/STM addressing mode**: Suffixes like `ia`, `db`, `fd` are removed from the mnemonic and stored in `ArmInstruction.ldm_stm_addr_mode`.
6. **Thumb shorthand normalization**: Two-operand forms of `add`, `sub`, `eor`, `orr` are expanded to three-operand form (e.g., `add r0, r1` → `add r0, r0, r1`).

Condition code mapping between Capstone and BARF constants is handled by `cc_capstone_barf_mapper`:

[barf/arch/arm/disassembler.py:101-117](), [barf/arch/arm/disassembler.py:356-434]()

---

## Parser

`ArmParser` (in `barf/arch/arm/parser.py`) provides an alternative text-based parser using `pyparsing`. It is no longer the primary path (the disassembler now directly uses Capstone for structured output), but it remains as the text-parsing backend.

### Grammar structure

The parser uses module-level grammar objects. Key elements:

| Grammar symbol | What it parses |
|---|---|
| `immediate` | `#0x...` or decimal numbers |
| `register` | `r0`–`r15`, `sp`, `lr`, `pc`, `fp`, `ip`, `sl`, `sb`, `apsr`, etc. |
| `shifted_register` | `<reg>, <shift_type> [<amount>]` |
| `offset_memory_operand` | `[base, disp]` |
| `pre_indexed_memory_operand` | `[base, disp]!` |
| `post_indexed_memory_operand` | `[base], disp` |
| `register_list_operand` | `{r0, r1 - r4, lr}` |
| `condition_code` | `eq`, `ne`, `cs`, `hs`, `cc`, `lo`, `mi`, `pl`, `vs`, `vc`, `hi`, `ls`, `ge`, `lt`, `gt`, `le`, `al` |
| `ldm_stm_addr_mode` | `ia`, `ib`, `da`, `db`, `fd`, `fa`, `ed`, `ea` |
| `update_flags` | `s` |

[barf/arch/arm/parser.py:190-380]()

### `ArmParser.parse(instr)`

Lowercases the input, checks an internal `_cache` dict for already-parsed results, and on a miss calls `instruction.parseString`. Results are stored by string key. A `copy.deepcopy` of the cached result is always returned to prevent mutation.

[barf/arch/arm/parser.py:383-416]()

The parse actions `parse_instruction` and `parse_operand` build `ArmInstruction` and operand instances from the token stream.

Sources: [barf/arch/arm/parser.py:64-185]()

---

## Operand Types

All operand classes extend `ArmOperand` (in `barf/arch/arm/arm.py`). The `size` field must be set before accessing most properties.

**Operand class hierarchy:**

```mermaid
classDiagram
    class ArmOperand {
        +modifier
        +size
        +to_string()
    }
    class ArmImmediateOperand {
        +immediate
    }
    class ArmRegisterOperand {
        +name
        +wb
    }
    class ArmShiftedRegisterOperand {
        +base_reg
        +shift_type
        +shift_amount
    }
    class ArmMemoryOperand {
        +base_reg
        +index_type
        +displacement
        +disp_minus
    }
    class ArmRegisterListOperand {
        +reg_list
    }
    ArmOperand <|-- ArmImmediateOperand
    ArmOperand <|-- ArmRegisterOperand
    ArmOperand <|-- ArmShiftedRegisterOperand
    ArmOperand <|-- ArmMemoryOperand
    ArmOperand <|-- ArmRegisterListOperand
```

Sources: [barf/arch/arm/arm.py:532-915]()

| Class | Key fields | Notes |
|---|---|---|
| `ArmImmediateOperand` | `immediate` (int) | Accepts `#0xAB` or decimal strings |
| `ArmRegisterOperand` | `name`, `wb` | `wb=True` signals write-back for LDM/STM |
| `ArmShiftedRegisterOperand` | `base_reg`, `shift_type`, `shift_amount` | `shift_type` is a string: `"lsl"`, `"lsr"`, `"asr"`, `"ror"`, `"rrx"` |
| `ArmMemoryOperand` | `base_reg`, `index_type`, `displacement`, `disp_minus` | `index_type` is one of the three `ARM_MEMORY_INDEX_*` constants |
| `ArmRegisterListOperand` | `reg_list` (list of single/range pairs) | Used by LDM/STM/PUSH/POP |

### Memory Index Types

| Constant | Value | Syntax | Semantics |
|---|---|---|---|
| `ARM_MEMORY_INDEX_OFFSET` | 0 | `[Rn, #imm]` | Address = Rn ± displacement; Rn unchanged |
| `ARM_MEMORY_INDEX_PRE` | 1 | `[Rn, #imm]!` | Rn is updated first, then used as address |
| `ARM_MEMORY_INDEX_POST` | 2 | `[Rn], #imm` | Address = Rn, then Rn is updated |

Sources: [barf/arch/arm/arm.py:141-143]()

---

## ArmInstruction

`ArmInstruction` extends `AssemblyInstruction` and adds ARM-specific properties:

| Property | Type | Description |
|---|---|---|
| `condition_code` | int or None | One of the `ARM_COND_CODE_*` constants |
| `update_flags` | bool | Whether the `S` suffix was present |
| `ldm_stm_addr_mode` | int or None | One of the `ARM_LDM_STM_*` constants |
| `mnemonic_full` | str | Base mnemonic + condition code suffix, e.g. `"beq"` |

Sources: [barf/arch/arm/arm.py:380-529]()

---

## Condition Codes

Condition codes are integer constants defined in `barf/arch/arm/arm.py` and evaluated at translation time by `ArmConditionCodeHelper` in `barf/arch/arm/helpers.py`.

| Constant | Value | Suffix | Condition |
|---|---|---|---|
| `ARM_COND_CODE_EQ` | 0 | `eq` | Z set |
| `ARM_COND_CODE_NE` | 1 | `ne` | Z clear |
| `ARM_COND_CODE_CS` | 2 | `cs` | C set |
| `ARM_COND_CODE_CC` | 3 | `cc` | C clear |
| `ARM_COND_CODE_MI` | 4 | `mi` | N set |
| `ARM_COND_CODE_PL` | 5 | `pl` | N clear |
| `ARM_COND_CODE_VS` | 6 | `vs` | V set |
| `ARM_COND_CODE_VC` | 7 | `vc` | V clear |
| `ARM_COND_CODE_HI` | 8 | `hi` | C set AND Z clear |
| `ARM_COND_CODE_LS` | 9 | `ls` | C clear OR Z set |
| `ARM_COND_CODE_GE` | 10 | `ge` | N == V |
| `ARM_COND_CODE_LT` | 11 | `lt` | N != V |
| `ARM_COND_CODE_GT` | 12 | `gt` | Z clear AND N == V |
| `ARM_COND_CODE_LE` | 13 | `le` | Z set OR N != V |
| `ARM_COND_CODE_AL` | 14 | `al` | Always |
| `ARM_COND_CODE_HS` | 15 | `hs` | Alias for CS |
| `ARM_COND_CODE_LO` | 16 | `lo` | Alias for CC |

Sources: [barf/arch/arm/arm.py:65-101](), [barf/arch/arm/helpers.py:126-229]()

### `ArmConditionCodeHelper.evaluate_cond_code(flags, tb, condition_code)`

A static dispatcher that maps each `ARM_COND_CODE_*` constant to a static evaluator method. Each evaluator emits REIL instructions into the `TranslationBuilder` (`tb`) that compute a 1-bit result representing whether the condition is met. Example evaluations:

- `evaluate_eq`: returns `flags.zf`
- `evaluate_hi`: returns `and_regs(tb, flags.cf, negate_reg(tb, flags.zf))`
- `evaluate_ge`: returns `equal_regs(tb, flags.nf, flags.vf)`

Sources: [barf/arch/arm/helpers.py:126-229]()

---

## Translator

`ArmTranslator` (in `barf/arch/arm/translator.py`) extends `InstructionTranslator`. It is instantiated with an `architecture_mode` (ARM or Thumb).

**Internal wiring of `ArmTranslator.__init__`:**

```mermaid
classDiagram
    class ArmTranslator {
        +_arch_mode
        +_arch_info: ArmArchitectureInformation
        +_builder: ReilBuilder
        +_registers: RegisterTranslator
        +_reg_acc_translator: ArmOperandAccessTranslator
        +_flags: FlagTranslator
        +_flag_translator: ArmFlagTranslator
        +_sp: ReilRegisterOperand r13
        +_lr: ReilRegisterOperand r14
        +_pc: ReilRegisterOperand r15
        +_ws: ReilImmediateOperand 4
        +_translate(instruction)
    }
    class ArmArchitectureInformation
    class ReilBuilder
    class RegisterTranslator
    class ArmOperandAccessTranslator
    class FlagTranslator
    class ArmFlagTranslator

    ArmTranslator --> ArmArchitectureInformation
    ArmTranslator --> ReilBuilder
    ArmTranslator --> RegisterTranslator
    ArmTranslator --> ArmOperandAccessTranslator
    ArmTranslator --> FlagTranslator
    ArmTranslator --> ArmFlagTranslator
```

Sources: [barf/arch/arm/translator.py:349-413]()

### `_translate(instruction)` Dispatch Logic

**Conditional execution flow:**

```mermaid
flowchart TD
    A["_translate(instruction)"]
    B{"mnemonic in\ntranslators.dispatcher?"}
    C{"Is a branch\nmnemonic?"}
    D{"condition_code\n!= AL?"}
    E["Emit JCC to skip if\ncondition NOT met"]
    F["Call dispatcher[mnemonic](self, tb, instruction)"]
    G["Add cond_not_met label + NOP"]
    H["gen_unkn()"]

    A --> B
    B -->|"yes"| C
    C -->|"yes (b/bl/bx/blx/bne/...)"| F
    C -->|"no"| D
    D -->|"yes"| E
    E --> F
    F --> G
    D -->|"no"| F
    B -->|"no"| H
```

Branch instructions (`b`, `bl`, `bx`, `blx`, and the explicit conditional branch aliases like `bne`, `beq`) handle their own condition evaluation internally, so no pre-processing wrapper is applied to them. All other instructions default to `ARM_COND_CODE_AL` when `condition_code` is `None`.

Sources: [barf/arch/arm/translator.py:381-413]()

---

## Instruction Translator Modules

The dispatcher is assembled in `barf/arch/arm/translators/__init__.py` by merging three sub-module dispatcher dicts:

```mermaid
flowchart LR
    Init["translators/__init__.py\ndispatcher = {}"]
    Branch["branch.dispatcher\nbranch.py"]
    Data["data.dispatcher\ndata.py"]
    LoadStore["loadstore.dispatcher\nloadstore.py"]

    Branch --> Init
    Data --> Init
    LoadStore --> Init
```

Sources: [barf/arch/arm/translators/__init__.py:31-34]()

### `branch.py`

Handles `b`, `bl`, `bx`, `blx`, and all explicit conditional branch aliases (`bne`, `beq`, `bpl`, `ble`, `bcs`, `bhs`, `blt`, `bge`, `bhi`, `blo`, `bls`).

All route through the internal `_translate_branch(self, tb, instruction, link)` function:

- Evaluates the condition code via `ArmConditionCodeHelper.evaluate_cond_code`.
- For an `ArmImmediateOperand` target: constructs a REIL address by left-shifting by 8.
- For an `ArmRegisterOperand` target: clears the LSB (Thumb bit) and shifts left by 8.
- If `link=True` (i.e., `bl`/`blx`): stores `instruction.address + instruction.size` into `lr`.
- Emits `gen_jcc(condition, target)`.

Sources: [barf/arch/arm/translators/branch.py:98-124]()

### `data.py`

Handles data-processing instructions:

| Mnemonic | Operation |
|---|---|
| `mov` | Rd = operand |
| `mvn` | Rd = NOT operand |
| `movw` | Load 16-bit immediate, zero-extends |
| `and` | Rd = Rn AND operand |
| `orr` | Rd = Rn OR operand |
| `eor` | Rd = Rn XOR operand |
| `add` | Rd = Rn + operand (result is double-width for flag computation) |
| `sub` | Rd = Rn - operand (result is double-width for flag computation) |
| `rsb` | Rd = operand - Rn (swaps operands then calls `_translate_sub`) |
| `mul` | Rd = Rn × operand |
| `cmp` | Sets flags from Rn - operand |
| `cmn` | Sets flags from Rn + operand |
| `cbz` | Branch if register == 0 |
| `cbnz` | Branch if register != 0 |
| `lsl` | Logical shift left |

Flag updates are conditional on `instruction.update_flags`.

Sources: [barf/arch/arm/translators/data.py:40-283]()

### `loadstore.py`

Handles memory access instructions:

| Mnemonic | Description |
|---|---|
| `ldr` / `str` | 32-bit word load/store |
| `ldrb` / `strb` | 8-bit byte load/store |
| `ldrh` / `strh` | 16-bit halfword load/store |
| `ldrd` / `strd` | 64-bit doubleword load/store (two consecutive registers) |
| `ldm` / `stm` | Load/store multiple registers |
| `push` / `pop` | Mapped to `stm`/`ldm` in FD mode with SP and write-back |

Sources: [barf/arch/arm/translators/loadstore.py:43-255]()

---

## Load/Store Multiple Addressing Modes

LDM and STM share a single implementation `_translate_ldm_stm`. Eight addressing mode constants are defined:

| Constant | Value | Meaning |
|---|---|---|
| `ARM_LDM_STM_IA` | 0 | Increment After |
| `ARM_LDM_STM_IB` | 1 | Increment Before |
| `ARM_LDM_STM_DA` | 2 | Decrement After |
| `ARM_LDM_STM_DB` | 3 | Decrement Before |
| `ARM_LDM_STM_FD` | 4 | Full Descending (stack) |
| `ARM_LDM_STM_FA` | 5 | Full Ascending (stack) |
| `ARM_LDM_STM_ED` | 6 | Empty Descending (stack) |
| `ARM_LDM_STM_EA` | 7 | Empty Ascending (stack) |

Stack-relative modes are automatically mapped to their non-stack equivalents before translation. Two conversion maps handle this:

- `ldm_stack_am_to_non_stack_am`: `FA→DA`, `FD→IA`, `EA→DB`, `ED→IB`
- `stm_stack_am_to_non_stack_am`: `ED→DA`, `EA→IA`, `FD→DB`, `FA→IB`

**Pointer movement for each non-stack mode:**

| Mode | Order | Access | Pointer update |
|---|---|---|---|
| IA | Lowest reg first | Access then increment | `ptr += 4` |
| IB | Lowest reg first | Increment then access | `ptr += 4` |
| DA | Highest reg first | Access then decrement | `ptr -= 4` |
| DB | Highest reg first | Decrement then access | `ptr -= 4` |

Write-back (`instruction.operands[0].wb == True`) adjusts the base register by `4 × len(reg_list)` at the end.

`PUSH` and `POP` are implemented as syntactic sugar: the SP (`r13`) is injected as the base register with `wb=True`, and the mode is set to `ARM_LDM_STM_FD`.

Sources: [barf/arch/arm/arm.py:105-139](), [barf/arch/arm/translators/loadstore.py:155-238]()

---

## ArmOperandAccessTranslator

This class (in `barf/arch/arm/translator.py`) bridges ARM operand objects and REIL operand objects within a translation context.

**`read(tb, arm_operand)` dispatch:**

```mermaid
flowchart TD
    In["arm_operand"]
    ImmCheck{"ArmImmediateOperand?"}
    RegCheck{"ArmRegisterOperand?"}
    ShrCheck{"ArmShiftedRegisterOperand?"}
    MemCheck{"ArmMemoryOperand?"}
    ListCheck{"ArmRegisterListOperand?"}
    Err["raise NotImplementedError"]

    In --> ImmCheck
    ImmCheck -->|"yes"| ReilImm["ReilImmediateOperand"]
    ImmCheck -->|"no"| RegCheck
    RegCheck -->|"yes"| ReilReg["ReilRegisterOperand"]
    RegCheck -->|"no"| ShrCheck
    ShrCheck -->|"yes"| ComputeShift["compute_shifted_register()"]
    ShrCheck -->|"no"| MemCheck
    MemCheck -->|"yes"| ComputeMem["compute_memory_address()\n+ gen_ldm"]
    MemCheck -->|"no"| ListCheck
    ListCheck -->|"yes"| ComputeList["_compute_register_list()"]
    ListCheck -->|"no"| Err
```

Sources: [barf/arch/arm/translator.py:205-346]()

### `compute_shifted_register(tb, sh_op)`

Currently only `lsl` is fully implemented. Behavior:

- If `shift_amount` is an `ArmImmediateOperand`: emits a single `gen_bsh(base, sh_am, ret)`.
- If `shift_amount` is an `ArmRegisterOperand`: emits guarded REIL (checks if shift ≥ 33, clamps result to zero if so).
- Other shift types raise `NotImplementedError`.

Sources: [barf/arch/arm/translator.py:245-284]()

### `compute_memory_address(tb, mem_operand)`

Handles all three memory index types, including side-effecting base-register updates for pre- and post-indexed modes:

| `index_type` | Effect |
|---|---|
| `ARM_MEMORY_INDEX_OFFSET` | `address = base ± disp` |
| `ARM_MEMORY_INDEX_PRE` | `base = base ± disp`, `address = base` |
| `ARM_MEMORY_INDEX_POST` | `address = base`, `base = base ± disp` |

The displacement may itself be an `ArmImmediateOperand`, `ArmRegisterOperand`, or `ArmShiftedRegisterOperand`.

Sources: [barf/arch/arm/translator.py:286-328]()

### `_compute_register_list(operand)`

Expands `ArmRegisterListOperand.reg_list` (which may contain ranges like `r2–r5`) into a flat list of `ReilRegisterOperand` objects by iterating between the numeric register indices.

Sources: [barf/arch/arm/translator.py:330-346]()

---

## ArmFlagTranslator

`ArmFlagTranslator` (in `barf/arch/arm/translator.py`) contains flag update logic for the four ARM condition flags.

| Method | Flags Updated | Used By |
|---|---|---|
| `update_nf(tb, oprnd0, oprnd1, result)` | `nf` | Most data instructions |
| `update_zf(tb, oprnd0, oprnd1, result)` | `zf` | Most data instructions |
| `update_flags_data_proc_add` | `zf`, `nf`, `cf` (carry), `vf` (overflow) | `add`, `cmn` |
| `update_flags_data_proc_sub` | `zf`, `nf`, `cf` (NOT borrow), `vf` (overflow) | `sub`, `cmp` |
| `update_flags_data_proc_other` | `zf`, `nf`, `cf` (shifter carry-out), `vf` unchanged | `and`, `orr`, `eor`, `mov` |

**Carry flag semantics**: For subtraction, `cf` is set to `NOT BorrowFrom`, matching the ARM reference manual definition. For addition, it is `CarryFrom`. For logical/shift instructions, `cf` receives the carry-out of the shifter operation.

Sources: [barf/arch/arm/translator.py:66-203]()

### Carry-out for shifted register operands

`_carry_out` computes the shifter carry-out when the second operand of a logical instruction is an `ArmShiftedRegisterOperand`. For `lsl` with an immediate shift amount `n`:

```
carry_out = Rm[32 - n]
```

For a register-specified shift amount, range checks are emitted in REIL to handle the three cases: shift == 0 (carry = current CF), 1 ≤ shift ≤ 32, shift > 32 (carry = 0).

Only `lsl` is implemented; other shift types raise `NotImplementedError`.

Sources: [barf/arch/arm/translator.py:129-196]()

---

## Register Alias Mapping

When Capstone produces register names using architectural aliases, `arm_alias_reg_map` in `barf/arch/arm/arm.py` converts them to canonical `rN` names before constructing operand objects:

| Alias | Canonical |
|---|---|
| `a1`–`a4` | `r0`–`r3` |
| `v1`–`v8` | `r4`–`r11` |
| `sb` | `r9` |
| `sl` | `r10` |
| `fp` | `r11` |
| `ip` | `r12` |
| `sp` | `r13` |
| `lr` | `r14` |
| `pc` | `r15` |

Sources: [barf/arch/arm/arm.py:40-63]()

The alias mapper used at translation time (in `ArmArchitectureInformation._load_alias_mapper`) only maps the four structural aliases (`fp`, `sp`, `lr`, `pc`) plus the four flag bits into `apsr`:

Sources: [barf/arch/arm/arm.py:335-354]()

---

# Page: Analysis Systems

# Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/codeanalyzer/codeanalyzer.py](barf/analysis/codeanalyzer/codeanalyzer.py)
- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/core/smt/smtfunction.py](barf/core/smt/smtfunction.py)
- [barf/core/smt/smtsolver.py](barf/core/smt/smtsolver.py)
- [barf/core/smt/smtsymbol.py](barf/core/smt/smtsymbol.py)
- [barf/core/smt/smttranslator.py](barf/core/smt/smttranslator.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)
- [tests/core/smt/test_smtfunction.py](tests/core/smt/test_smtfunction.py)
- [tests/core/smt/test_smtsolver.py](tests/core/smt/test_smtsolver.py)
- [tests/core/smt/test_smtsymbol.py](tests/core/smt/test_smtsymbol.py)
- [tests/core/smt/test_smttranslator.py](tests/core/smt/test_smttranslator.py)

</details>



This page is a high-level orientation to BARF's three main static and symbolic analysis subsystems. It explains what each system does, how the systems relate to one another, and how they are wired together inside the `BARF` class. Detailed reference documentation for each subsystem is on the child pages: for CFG and call graph analysis see [Control Flow and Call Graph Analysis](#5.1); for the SMT solver layer and code constraint checking see [SMT-based Code Analysis](#5.2); for ROP gadget discovery and classification see [Gadget Analysis](#5.3).

Emulation (including symbolic execution) is a separate concern covered under [Emulation](#6).

---

## Overview

BARF exposes three analysis capabilities that all operate on top of the REIL intermediate representation described in [REIL Intermediate Language](#3):

| Subsystem | Primary classes | Located in |
|---|---|---|
| Control Flow & Call Graph | `CFGRecoverer`, `ControlFlowGraph`, `CallGraph` | `barf/analysis/graphs/` |
| SMT-based Code Analysis | `CodeAnalyzer`, `SmtTranslator`, `Z3Solver` / `CVC4Solver` | `barf/analysis/codeanalyzer/`, `barf/core/smt/` |
| Gadget Analysis | `GadgetFinder`, `GadgetClassifier`, `GadgetVerifier` | `barf/analysis/gadgets/` |

All three subsystems are instantiated and held as attributes of the top-level `BARF` object (`barf/barf.py`). A user who opens a binary file via `BARF(filename)` receives ready-to-use handles to each subsystem without any additional setup.

Sources: [barf/barf.py:174-199]()

---

## Relationship to REIL

Every analysis subsystem works at the REIL level, not directly at the native assembly level. Native instructions are translated to REIL sequences by the architecture-specific translators (see [Architecture Support](#4)), and the results of that translation become the input to each analysis.

**Architecture-to-analysis data flow:**

```mermaid
flowchart TD
    BIN["Binary file\n(ELF / PE)"]
    DASM["Disassembler\n(X86Disassembler / ArmDisassembler)"]
    TRANS["IR Translator\n(X86Translator / ArmTranslator)"]
    REIL["REIL Instructions\n(ReilInstruction)"]

    CFG["CFGRecoverer\n(control flow analysis)"]
    SMT["SmtTranslator + CodeAnalyzer\n(SMT-based analysis)"]
    GADGET["GadgetFinder / GadgetClassifier / GadgetVerifier\n(gadget analysis)"]

    BIN --> DASM --> TRANS --> REIL
    REIL --> CFG
    REIL --> SMT
    REIL --> GADGET
```

Sources: [barf/barf.py:174-199](), [barf/analysis/graphs/controlflowgraph.py:54-75](), [barf/analysis/codeanalyzer/codeanalyzer.py:38-50](), [barf/analysis/gadgets/finder.py:48-88]()

---

## Wiring Inside the BARF Class

The `BARF._setup_analysis_modules()` method in [barf/barf.py:174-200]() is the single place where all three subsystems are constructed and cross-wired. Understanding what is passed to each constructor explains both their capabilities and their inter-dependencies.

**`_setup_analysis_modules` dependency graph:**

```mermaid
flowchart LR
    arch_info["arch_info\n(ArchitectureInformation)"]
    ir_emulator["ir_emulator\n(ReilEmulator)"]
    smt_solver["smt_solver\n(Z3Solver / CVC4Solver)"]
    smt_translator["smt_translator\n(SmtTranslator)"]
    disassembler["disassembler\n(X86Disassembler / ArmDisassembler)"]
    ir_translator["ir_translator\n(X86Translator / ArmTranslator)"]
    text_section["text_section\n(bytearray)"]

    bb_builder["bb_builder\n(CFGRecoverer)"]
    code_analyzer["code_analyzer\n(CodeAnalyzer)"]
    gadget_classifier["gadget_classifier\n(GadgetClassifier)"]
    gadget_finder["gadget_finder\n(GadgetFinder)"]
    gadget_verifier["gadget_verifier\n(GadgetVerifier)"]

    arch_info --> bb_builder
    disassembler --> bb_builder
    text_section --> bb_builder
    ir_translator --> bb_builder

    smt_solver --> code_analyzer
    smt_translator --> code_analyzer
    arch_info --> code_analyzer

    ir_emulator --> gadget_classifier
    arch_info --> gadget_classifier

    disassembler --> gadget_finder
    text_section --> gadget_finder
    ir_translator --> gadget_finder

    code_analyzer --> gadget_verifier
    arch_info --> gadget_verifier
```

Key observations from this diagram:

- `GadgetVerifier` depends on `CodeAnalyzer`, which in turn requires an SMT solver. If no SMT solver is installed, both `code_analyzer` and `gadget_verifier` are set to `None` ([barf/barf.py:182-198]()).
- `GadgetClassifier` depends only on `ReilEmulator` — it works without an SMT solver by running multiple random-input emulations.
- `CFGRecoverer` (`bb_builder`) is independent of both the emulator and the SMT layer.

Sources: [barf/barf.py:174-200]()

---

## Subsystem Summaries

### Control Flow and Call Graph Analysis

`CFGRecoverer` (aliased as `bb_builder`) uses a `RecursiveDescent` strategy to walk native code starting from an entry address, disassemble instructions, translate them to REIL, and group them into `BasicBlock` objects. The resulting list of basic blocks is wrapped in a `ControlFlowGraph`, which provides graph traversal, path enumeration, and rendering to dot/pdf/png.

`CallGraph` recovery collects the set of call targets discovered during CFG recovery and builds a function-level call graph.

The `BARF` class exposes `recover_cfg()` and `recover_cfg_all()` as the public API ([barf/barf.py:285-380]()).

For full detail, see [Control Flow and Call Graph Analysis](#5.1).

Sources: [barf/analysis/graphs/controlflowgraph.py:54-120](), [barf/analysis/graphs/basicblock.py:53-80](), [barf/barf.py:285-380]()

---

### SMT-based Code Analysis

`CodeAnalyzer` provides a high-level interface for reasoning about code semantics using a satisfiability solver. The workflow is:

1. Feed REIL instructions into `CodeAnalyzer.add_instruction()`, which calls `SmtTranslator.translate()` and asserts the resulting SMT expressions into the solver.
2. Add additional constraints via `CodeAnalyzer.add_constraint()`.
3. Call `CodeAnalyzer.check()` to ask the solver whether the accumulated constraints are satisfiable.
4. If satisfiable, extract concrete values with `CodeAnalyzer.get_expr_value()`, `get_register_expr()`, or `get_memory_expr()`.

`SmtTranslator` handles the mapping from REIL mnemonics to SMT-LIB bit-vector expressions. Register aliasing (e.g., `ax` as a sub-field of `eax`) is resolved through the architecture's `alias_mapper` ([barf/core/smt/smttranslator.py:175-194]()).

`Z3Solver` and `CVC4Solver` both implement the same interface (communicating with the external solver subprocess via stdin/stdout in SMT-LIB2 format) and are interchangeable via the `SMT_SOLVER` constant in [barf/barf.py:59-61]().

For full detail, see [SMT-based Code Analysis](#5.2).

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:38-150](), [barf/core/smt/smttranslator.py:62-125](), [barf/core/smt/smtsolver.py:54-162]()

---

### Gadget Analysis

Gadget analysis is a three-phase pipeline:

| Phase | Class | Mechanism |
|---|---|---|
| **Find** | `GadgetFinder` | Byte-level scan for RET/JMP/CALL endings; backtrack up to `byte_depth` bytes and `instrs_depth` instructions |
| **Classify** | `GadgetClassifier` | Run the gadget's REIL code through `ReilEmulator` with `_emu_iters` (default 10) random register states; match observed input/output patterns against known types |
| **Verify** | `GadgetVerifier` | Translate the gadget's REIL to SMT and use `CodeAnalyzer` to formally prove (or disprove) the classification |

`GadgetFinder.find()` returns a list of `RawGadget` objects. `GadgetClassifier.classify()` converts each `RawGadget` into zero or more `TypedGadget` objects annotated with a `GadgetType`. `GadgetVerifier.verify()` sets the `is_valid` flag on each `TypedGadget`.

`GadgetType` values ([barf/analysis/gadgets/gadget.py:286-301]()):

| Value | Meaning |
|---|---|
| `NoOperation` | No register or memory state changes |
| `Jump` | Unconditional control transfer |
| `MoveRegister` | `dst ← src` register copy |
| `LoadConstant` | `dst ← immediate` |
| `Arithmetic` | `dst ← src1 OP src2` (OP ∈ `+`, `-`, `&`, `^`, `\|`) |
| `LoadMemory` | `dst ← mem[addr]` |
| `StoreMemory` | `mem[addr] ← src` |
| `ArithmeticLoad` | `dst ← dst OP mem[addr]` |
| `ArithmeticStore` | `mem[addr] ← mem[addr] OP src` |
| `Undefined` | Does not match any category |

For full detail, see [Gadget Analysis](#5.3).

Sources: [barf/analysis/gadgets/finder.py:48-88](), [barf/analysis/gadgets/classifier.py:50-122](), [barf/analysis/gadgets/verifier.py:50-90](), [barf/analysis/gadgets/gadget.py:41-301]()

---

## SMT Solver Availability and Graceful Degradation

Because the SMT solver is an optional external dependency, the `BARF` class degrades gracefully when it is absent:

```
SMT_SOLVER installed?
    YES → smt_solver, smt_translator, code_analyzer, gadget_verifier are all set
    NO  → smt_solver = None
          smt_translator = None
          code_analyzer = None     (set in _setup_analysis_modules)
          gadget_verifier = None   (set in _setup_analysis_modules)
```

`GadgetFinder` and `GadgetClassifier` remain functional without an SMT solver. Only `GadgetVerifier.verify()` and any direct use of `code_analyzer` require solver availability.

Sources: [barf/barf.py:151-198]()

---

## Public Access Points on the BARF Object

After `BARF(filename)` completes, the following attributes are the entry points for analysis:

| Attribute | Type | Purpose |
|---|---|---|
| `barf.bb_builder` | `CFGRecoverer` | Build basic block lists |
| `barf.recover_cfg()` | method | High-level CFG recovery |
| `barf.recover_cfg_all()` | method | CFG recovery for all reachable functions |
| `barf.code_analyzer` | `CodeAnalyzer` or `None` | SMT-based path/constraint checking |
| `barf.gadget_finder` | `GadgetFinder` | Scan for ROP gadgets |
| `barf.gadget_classifier` | `GadgetClassifier` | Classify found gadgets |
| `barf.gadget_verifier` | `GadgetVerifier` or `None` | Formally verify gadget classifications |

Sources: [barf/barf.py:64-200]()

---

# Page: Control Flow and Call Graph Analysis

# Control Flow and Call Graph Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)

</details>



This page covers BARF's static graph analysis subsystem: the `BasicBlock` data structure, `ControlFlowGraph` recovery and representation, the `CFGRecoverer` and its `RecursiveDescent` strategy, CFG rendering, and the `CallGraph` built from multiple CFGs. For information about how the BARF top-level API calls into this subsystem, see [2](#2). For the CLI tools that wrap these classes, see [7.1](#7.1).

---

## Overview

The CFG and call graph subsystem lives under `barf/analysis/graphs/` and consists of three main modules:

| Module | Key Classes |
|---|---|
| `barf/analysis/graphs/basicblock.py` | `BasicBlock` |
| `barf/analysis/graphs/controlflowgraph.py` | `ControlFlowGraph`, `CFGRecover`, `CFGRecoverer`, `RecursiveDescent`, `CFGSimpleRendererEx` |
| `barf/analysis/graphs/callgraph.py` | `CallGraph`, `CGSimpleRenderer` |

The core workflow is:

**Overall data flow diagram**

```mermaid
flowchart LR
    binary["Binary / text_section"]
    disasm["Disassembler"]
    trans["IR Translator"]
    rd["RecursiveDescent"]
    recoverer["CFGRecoverer"]
    bbs["list[BasicBlock]"]
    cfg["ControlFlowGraph"]
    cfgs["list[ControlFlowGraph]"]
    cg["CallGraph"]
    render_cfg["CFGSimpleRendererEx"]
    render_cg["CGSimpleRenderer"]

    binary --> rd
    disasm --> rd
    trans --> rd
    rd --> recoverer
    recoverer -->|"build(start, end)"| bbs
    bbs --> cfg
    cfg --> cfgs
    cfgs --> cg
    cfg --> render_cfg
    cg --> render_cg
```

Sources: [barf/barf.py:174-380](), [barf/analysis/graphs/controlflowgraph.py:54-200](), [barf/analysis/graphs/callgraph.py:39-170]()

---

## BasicBlock

`BasicBlock` ([barf/analysis/graphs/basicblock.py:53-284]()) represents a maximal straight-line sequence of instructions with a single entry and at most one conditional or unconditional branch at the end.

### Properties

| Property | Type | Description |
|---|---|---|
| `instrs` | `list` | Ordered list of assembly instructions |
| `address` / `start_address` | `int` | Address of the first instruction |
| `end_address` | `int` | Address of the last byte of the last instruction |
| `size` | `int` | Total byte length of all instructions |
| `taken_branch` | `int \| None` | Target address when a conditional branch is taken (condition = True) |
| `not_taken_branch` | `int \| None` | Fall-through address when a conditional branch is not taken (condition = False) |
| `direct_branch` | `int \| None` | Target of an unconditional jump, or the next sequential address |
| `branches` | `list` | Derived: list of `(address, branch_type)` tuples |
| `is_entry` | `bool` | Marks the function entry block |
| `is_exit` | `bool` | Marks blocks with no successors |

The `branches` property aggregates all non-`None` branch fields:

```
taken_branch    → ('taken', address)
not_taken_branch → ('not-taken', address)
direct_branch   → ('direct', address)
```

### Branch type semantics

**BasicBlock branch field assignment**

```mermaid
flowchart TD
    last["Last instruction type"]
    cond["Conditional jump"]
    uncond["Unconditional jump"]
    other["Return / halt / fallthrough"]

    last --> cond
    last --> uncond
    last --> other

    cond --> t["taken_branch = jump target"]
    cond --> nt["not_taken_branch = next sequential address"]
    uncond --> d1["direct_branch = jump target"]
    other --> d2["direct_branch = next sequential address or None"]
```

Sources: [barf/analysis/graphs/basicblock.py:57-215](), [tests/analysis/graphs/test_basicblock.py:140-156]()

---

## ControlFlowGraph

`ControlFlowGraph` ([barf/analysis/graphs/controlflowgraph.py:54-193]()) is a directed graph where each node is a `BasicBlock` and edges correspond to the `branches` of each block. It is backed by a `networkx.DiGraph`.

### Construction

```python
cfg = ControlFlowGraph(bbs, name="main")
```

The constructor:
1. Sorts `basic_blocks` by address.
2. Builds a `networkx.DiGraph` via `_build_graph()` by iterating all blocks and adding edges for each `(bb_src_addr, bb_dst_addr, branch_type)` triple.
3. Identifies entry blocks (nodes with zero in-edges) and exit blocks (nodes with zero out-edges).

### Key API

| Method / Property | Description |
|---|---|
| `basic_blocks` | List of `BasicBlock` sorted by address |
| `start_address` | Minimum start address across all blocks |
| `end_address` | Maximum end address across all blocks |
| `entry_basic_blocks` | Generator of entry `BasicBlock` objects |
| `exit_basic_blocks` | Generator of exit `BasicBlock` objects |
| `find_basic_block(start)` | Find block whose `address == start` |
| `all_simple_bb_paths(start_address, end_address)` | Enumerate all simple paths using `networkx.all_simple_paths` |
| `save(filename, print_ir, format, options)` | Render via `CFGSimpleRendererEx` |

The `all_simple_bb_paths` method is used in path-constraint analysis (see [examples/misc/check_paths.x86.py:117-135]()).

Sources: [barf/analysis/graphs/controlflowgraph.py:54-193]()

---

## CFG Recovery

### Class hierarchy

**CFG recovery class hierarchy**

```mermaid
classDiagram
    class CFGRecover {
        +build(start, end, symbols)
        +_recover_bbs(start, end, symbols)*
        +_split_bbs(bbs, symbols)
        +_extract_call_targets(bbs)
        +_split_bb(bb, address, symbols)
    }
    class RecursiveDescent {
        -_disasm
        -_translator
        -_memory
        -_arch_info
        +_recover_bbs(start, end, symbols)
    }
    class CFGRecoverer {
        -_strategy
        +build(start, end, symbols)
    }

    CFGRecover <|-- RecursiveDescent
    CFGRecoverer o-- CFGRecover : "delegates to"
```

Sources: [barf/analysis/graphs/controlflowgraph.py:195-600](), [barf/barf.py:178-179]()

### CFGRecoverer

`CFGRecoverer` is a thin wrapper that holds a strategy object and delegates to it. The `BARF` class creates it as:

```python
self.bb_builder = CFGRecoverer(
    RecursiveDescent(self.disassembler, self.text_section, self.ir_translator, self.arch_info)
)
```

[barf/barf.py:178-179]()

### RecursiveDescent

`RecursiveDescent` implements `_recover_bbs` by starting at the given address, disassembling instructions, and following branch targets recursively. It uses the REIL translator to identify branch semantics.

### Three-pass build()

`CFGRecover.build()` ([barf/analysis/graphs/controlflowgraph.py:211-229]()) runs three passes:

**CFGRecover.build() pipeline**

```mermaid
flowchart LR
    p1["Pass 1: _recover_bbs(start, end, symbols)"]
    p2["Pass 2: _split_bbs(bbs, symbols)"]
    p3["Pass 3: _extract_call_targets(bbs)"]
    out1["bbs: list[BasicBlock]"]
    out2["bbs: split at back-edge targets"]
    out3["call_targets: list[int]"]

    p1 --> out1 --> p2 --> out2 --> p3 --> out3
```

| Pass | Method | Purpose |
|---|---|---|
| 1 | `_recover_bbs` | Initial basic block recovery via the concrete strategy |
| 2 | `_split_bbs` | Splits any block that another block branches into the middle of (handles back edges) |
| 3 | `_extract_call_targets` | Scans all blocks for `call` instructions and extracts their resolved targets |

`_extract_call_targets` uses `arch_info.instr_is_call()` and `helper.extract_call_target()` to identify calls in an architecture-agnostic way.

Sources: [barf/analysis/graphs/controlflowgraph.py:211-275]()

---

## BARF-level CFG Recovery API

The `BARF` class exposes two public methods for CFG recovery:

### `recover_cfg(start, end, symbols, callback, arch_mode)`

[barf/barf.py:285-310]()

Recovers a single CFG starting from `start`. If `start` is omitted, uses the binary's entry point. Returns a single `ControlFlowGraph`.

### `recover_cfg_all(entries, symbols, callback, arch_mode)`

[barf/barf.py:312-352]()

Recovers CFGs for all reachable functions. Takes an initial list of entry addresses (`entries`). After recovering each CFG, it appends newly discovered call targets to the work queue if they have not already been processed. Returns a `list` of `ControlFlowGraph` objects.

**recover_cfg_all worklist algorithm**

```mermaid
flowchart TD
    init["calls = entries"]
    pop["start = calls.pop(0)"]
    recover["_recover_cfg(start) → cfg, calls_tmp"]
    append["cfgs.append(cfg)"]
    filter["for addr in calls_tmp: if addr not processed and not queued → calls.append(addr)"]
    done{"calls empty?"}

    init --> pop --> recover --> append --> filter --> done
    done -->|No| pop
    done -->|Yes| ret["return cfgs"]
```

Sources: [barf/barf.py:312-380]()

---

## CFG Rendering

`ControlFlowGraph.save()` delegates to `CFGSimpleRendererEx` ([barf/analysis/graphs/controlflowgraph.py:137-141]()).

Supported output formats:

| Format | Description |
|---|---|
| `dot` | Graphviz DOT source |
| `pdf` | PDF via Graphviz |
| `png` | PNG via Graphviz |
| `svg` | SVG via Graphviz |
| `txt` | Plain text (via `barf/tools/cfg/cfg.py`) |

When `print_ir=True`, each assembly instruction node in the graph also shows its REIL translation.

The `options` dict supports:
- `"immediate_format"`: `"hex"` or `"dec"` — controls how immediates are printed

Text format output (from `save_cfg_text` in [barf/tools/cfg/cfg.py:49-68]()) writes:

```
Function : main [0x80483ed - 0x8048420]
[basic block] 0x80483ed:0x8048400 -> 0x8048403, 0x804841c
  0x80483ed    push ebp
  ...
```

Sources: [barf/analysis/graphs/controlflowgraph.py:137-141](), [barf/tools/cfg/cfg.py:41-81]()

---

## CallGraph

`CallGraph` ([barf/analysis/graphs/callgraph.py:39-169]()) represents inter-function call relationships. It is constructed from a list of `ControlFlowGraph` objects.

### Construction

```python
cg = CallGraph(cfgs)
```

`_build_graph()` ([barf/analysis/graphs/callgraph.py:120-149]()) builds a `networkx.DiGraph` by:
1. Adding one node per CFG (keyed by `start_address`).
2. Adding a special `"unknown"` node for indirect calls.
3. For each basic block in each CFG, finding `call` instructions:
   - If the operand is an `X86ImmediateOperand`, adds a `"direct"` edge to the target address.
   - Otherwise, adds an `"indirect"` edge to `"unknown"`.

> **Note:** The call graph edge detection is currently x86-specific, relying on `X86ImmediateOperand` to identify direct call targets.

### Key API

| Method | Description |
|---|---|
| `cfgs` | List of `ControlFlowGraph` sorted by `start_address` |
| `find_function_by_name(name)` | Look up a CFG by its `name` attribute |
| `find_function_by_address(address)` | Look up a CFG by its `start_address` |
| `simple_paths_by_name(start, end)` | Enumerate call-graph paths between two functions by name |
| `simple_paths_by_address(start, end)` | Enumerate call-graph paths between two functions by address |
| `save(filename, format)` | Render via `CGSimpleRenderer` |

### Rendering

`CGSimpleRenderer` ([barf/analysis/graphs/callgraph.py:178-200+]()) produces a Graphviz DOT file. Each node shows the function name and address. Direct call edges and indirect call edges are labeled accordingly.

Sources: [barf/analysis/graphs/callgraph.py:39-252]()

---

## Integration with the BARF class

The diagram below maps BARF API methods to the underlying graph classes.

**BARF class → graph subsystem mapping**

```mermaid
flowchart LR
    BARF["BARF class\nbarf/barf.py"]
    bb_builder["bb_builder: CFGRecoverer"]
    rd["RecursiveDescent"]
    cfg_class["ControlFlowGraph"]
    cg_class["CallGraph"]

    BARF -->|"recover_cfg()"| bb_builder
    BARF -->|"recover_cfg_all()"| bb_builder
    bb_builder --> rd
    rd -->|"list[BasicBlock]"| cfg_class
    cfg_class -->|"multiple cfgs"| cg_class

    BARF -->|"_setup_analysis_modules()"| bb_builder
```

The `bb_builder` attribute is initialized in `_setup_analysis_modules()` ([barf/barf.py:174-200]()) and is available throughout the lifetime of the `BARF` instance.

Sources: [barf/barf.py:174-200](), [barf/barf.py:285-380]()

---

# Page: SMT-based Code Analysis

# SMT-based Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/codeanalyzer/codeanalyzer.py](barf/analysis/codeanalyzer/codeanalyzer.py)
- [barf/core/smt/smtfunction.py](barf/core/smt/smtfunction.py)
- [barf/core/smt/smtsolver.py](barf/core/smt/smtsolver.py)
- [barf/core/smt/smtsymbol.py](barf/core/smt/smtsymbol.py)
- [barf/core/smt/smttranslator.py](barf/core/smt/smttranslator.py)
- [tests/analysis/codeanalyzer/test_codeanalyzer.py](tests/analysis/codeanalyzer/test_codeanalyzer.py)
- [tests/core/reil/emulator/__init__.py](tests/core/reil/emulator/__init__.py)
- [tests/core/reil/emulator/test_emulator.py](tests/core/reil/emulator/test_emulator.py)
- [tests/core/reil/emulator/test_memory.py](tests/core/reil/emulator/test_memory.py)
- [tests/core/reil/emulator/test_tainter.py](tests/core/reil/emulator/test_tainter.py)
- [tests/core/smt/test_smtfunction.py](tests/core/smt/test_smtfunction.py)
- [tests/core/smt/test_smtsolver.py](tests/core/smt/test_smtsolver.py)
- [tests/core/smt/test_smtsymbol.py](tests/core/smt/test_smtsymbol.py)
- [tests/core/smt/test_smttranslator.py](tests/core/smt/test_smttranslator.py)

</details>



This page documents BARF's SMT-based code analysis subsystem: the symbol representation layer, helper functions, solver backends, REIL-to-SMT translator, and the high-level `CodeAnalyzer` API. This subsystem underpins gadget verification (see [Gadget Analysis](#5.3)) and symbolic execution (see [Symbolic Execution](#6.3)). For the REIL instructions that are the inputs to this subsystem, see [REIL Instructions and Mnemonics](#3.1).

---

## Architecture Overview

The subsystem is organized into four layers, each building on the one below it.

**Component Dependency Diagram**

```mermaid
flowchart TD
    CA["CodeAnalyzer\n(barf/analysis/codeanalyzer/codeanalyzer.py)"]
    ST["SmtTranslator\n(barf/core/smt/smttranslator.py)"]
    SF["smtfunction\n(barf/core/smt/smtfunction.py)"]
    SS["smtsymbol\n(barf/core/smt/smtsymbol.py)"]
    SV["Z3Solver / CVC4Solver\n(barf/core/smt/smtsolver.py)"]
    REIL["REIL Instructions\n(ReilMnemonic, ReilInstruction)"]
    ARCH["ArchitectureInformation\n(alias_mapper, registers_size)"]

    CA --> ST
    CA --> SV
    CA --> ARCH
    ST --> SF
    ST --> SS
    ST --> SV
    ST --> REIL
    SF --> SS
```

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:1-150](), [barf/core/smt/smttranslator.py:1-100](), [barf/core/smt/smtfunction.py:1-70](), [barf/core/smt/smtsymbol.py:1-60](), [barf/core/smt/smtsolver.py:1-60]()

---

## SMT Symbol Types

All SMT expressions in BARF are represented as Python objects defined in `barf/core/smt/smtsymbol.py`. These objects produce SMT-LIB2 strings via their `__str__` method.

**Symbol Class Hierarchy**

```mermaid
classDiagram
    class Symbol {
        +_value: str
        +value: str
        +__str__() str
    }
    class Bool {
        +declaration: str
        +__eq__(other) Bool
        +__ne__(other) Bool
        +__and__(other) Bool
        +__or__(other) Bool
        +__xor__(other) Bool
        +__invert__() Bool
    }
    class BitVec {
        +size: int
        +declaration: str
        +__add__(other) BitVec
        +__sub__(other) BitVec
        +__mul__(other) BitVec
        +__floordiv__(other) BitVec
        +__mod__(other) BitVec
        +__neg__() BitVec
        +__and__(other) BitVec
        +__or__(other) BitVec
        +__xor__(other) BitVec
        +__lshift__(other) BitVec
        +__rshift__(other) BitVec
        +__invert__() BitVec
        +__lt__(other) Bool
        +__le__(other) Bool
        +__eq__(other) Bool
        +__gt__(other) Bool
        +__ge__(other) Bool
        +ult(other) Bool
        +ule(other) Bool
        +ugt(other) Bool
        +uge(other) Bool
        +udiv(other) BitVec
        +umod(other) BitVec
    }
    class Constant {
        +size: int
    }
    class Array {
        +key_size: int
        +value_size: int
    }
    class BitVecArray {
        +array: Array
        +name: str
        +key_size: int
        +value_size: int
        +declaration: str
        +select(key) BitVec
        +store(key, value) Array
        +__getitem__(key) BitVec
        +__setitem__(key, value)
        +__eq__(other) Bool
    }

    Symbol <|-- Bool
    Symbol <|-- BitVec
    BitVec <|-- Constant
    Symbol <|-- Array
```

Sources: [barf/core/smt/smtsymbol.py:48-316]()

### Key Points

| Class | SMT-LIB2 Type | Notes |
|-------|--------------|-------|
| `Bool` | `Bool` | Used for constraints, comparisons, JCC conditions |
| `BitVec` | `(_ BitVec N)` | General symbolic bit-vector; holds expression tree as string |
| `Constant` | `(_ BitVec N)` | Truncates value to `size` bits; emits `#xNNN` (hex) or `#bNNN` (binary for `size < 8`) |
| `Array` | `Array` | Internal; wraps SMT array expression |
| `BitVecArray` | `(Array (_ BitVec N) (_ BitVec 8))` | Used for memory model; supports `store`/`select` via `[]` operators |

- `BitVec` comparison operators (`<`, `<=`, `>`, `>=`) produce **signed** comparisons (`bvslt`, etc.)
- Unsigned comparison is available via explicit methods: `.ult()`, `.ule()`, `.ugt()`, `.uge()`
- Unsigned arithmetic: `.udiv()`, `.umod()`
- The `//` operator on `BitVec` maps to signed division (`bvsdiv`), not unsigned

Declaration strings (e.g., `"(declare-fun eax_0 () (_ BitVec 32))"`) are accessed via the `.declaration` property and sent directly to the solver process.

Sources: [barf/core/smt/smtsymbol.py:107-258](), [barf/core/smt/smtsymbol.py:240-316]()

---

## SMT Helper Functions

`barf/core/smt/smtfunction.py` provides five standalone functions for constructing common SMT expressions. All return `BitVec` instances.

| Function | SMT-LIB2 Equivalent | Description |
|----------|---------------------|-------------|
| `zero_extend(s, size)` | `(_ zero_extend N)` | Extend `s` to `size` bits, filling with zeros |
| `sign_extend(s, size)` | `(_ sign_extend N)` | Extend `s` to `size` bits, filling with sign bit |
| `extract(s, offset, size)` | `(_ extract hi lo)` | Extract `size` bits starting at `offset` |
| `ite(size, cond, true, false)` | `ite` | If-then-else; `cond` must be a `Bool` |
| `concat(size, *args)` | `concat` | Concatenate multiple `BitVec` values; result width is `size * len(args)` |

`extract` uses the convention `offset` = low bit index, `size` = number of bits. The SMT high-bit index is computed as `offset + size - 1`.

If `zero_extend` or `sign_extend` is called with `size == s.size`, the input is returned unchanged.

Sources: [barf/core/smt/smtfunction.py:32-69]()

---

## SMT Solver Interface

`barf/core/smt/smtsolver.py` provides two solver implementations. Both launch the solver as a subprocess and communicate using the SMT-LIB2 text protocol over stdin/stdout.

**Solver Interaction Model**

```mermaid
sequenceDiagram
    participant CA as "CodeAnalyzer"
    participant SV as "Z3Solver / CVC4Solver"
    participant PROC as "Solver Process (z3 / cvc4)"

    CA->>SV: "declare_fun(name, symbol)"
    SV->>PROC: "(declare-fun name () ...)"
    CA->>SV: "add(constraint)"
    SV->>PROC: "(assert ...)"
    CA->>SV: "check()"
    SV->>PROC: "(check-sat)"
    PROC-->>SV: "sat / unsat / unknown"
    SV-->>CA: "\"sat\" / \"unsat\" / \"unknown\""
    CA->>SV: "get_value(expr)"
    SV->>PROC: "(get-value (expr))"
    PROC-->>SV: "hex value"
    SV-->>CA: "int"
```

Sources: [barf/core/smt/smtsolver.py:54-161](), [barf/core/smt/smtsolver.py:164-270]()

### Z3Solver

Defined in [barf/core/smt/smtsolver.py:54-161]().

- Starts the process: `z3 -smt2 -in`
- Sets logic `QF_AUFBV` (quantifier-free arrays + uninterpreted functions + bit vectors)
- Sets `(set-option :global-decls false)` to allow declaration scoping across `reset()` calls
- `get_value()` parses the hex response using the regex `\(\(([^\s]+|\(.*\))\s#x([^\s]+)\)\)`

### CVC4Solver

Defined in [barf/core/smt/smtsolver.py:164-270]().

- Starts the process: `cvc4 --incremental --lang=smt2`
- Sets `(set-option :produce-models true)`
- `get_value()` parses a decimal response using the regex `\(\(([^\s]+|\(.*\))\s\(_\sbv([0-9]*)\s[0-9]*\)\)\)`

### Common Interface

Both classes expose the same public API:

| Method | Description |
|--------|-------------|
| `declare_fun(name, symbol)` | Declares a symbol in the solver; raises if already declared |
| `add(constraint)` | Asserts a `Bool` constraint; resets status to `"unknown"` |
| `check()` | Returns `"sat"`, `"unsat"`, or `"unknown"`; caches result |
| `get_value(expr)` | Returns concrete integer value; requires `check() == "sat"` |
| `reset()` | Kills and restarts the solver process; clears all declarations and constraints |
| `declarations` | Property; dict of `name -> symbol` for declared symbols |

`SmtSolverNotFound` is raised if the solver binary is not found on `PATH`.

Sources: [barf/core/smt/smtsolver.py:50-161]()

---

## SmtTranslator

`SmtTranslator` in `barf/core/smt/smttranslator.py` converts individual REIL instructions into sets of SMT-LIB2 constraints and asserts them into the solver.

### Construction and Configuration

```python
# From tests/analysis/codeanalyzer/test_codeanalyzer.py
smt_translator = SmtTranslator(smt_solver, arch_info.address_size)
smt_translator.set_arch_alias_mapper(arch_info.alias_mapper)
smt_translator.set_arch_registers_size(arch_info.registers_size)
```

| Parameter / Method | Purpose |
|--------------------|---------|
| `solver` | An instance of `Z3Solver` or `CVC4Solver` |
| `address_size` | Memory address bit width (32 or 64) |
| `set_arch_alias_mapper(alias_mapper)` | Dict mapping sub-register names to `(base_reg, bit_offset)` pairs |
| `set_arch_registers_size(registers_size)` | Dict mapping register names to their bit widths |

Sources: [barf/core/smt/smttranslator.py:62-124](), [tests/analysis/codeanalyzer/test_codeanalyzer.py:41-54]()

### Variable Versioning

Each register (both architectural and REIL temporaries) is tracked by a `VariableNamer` instance stored in `_var_name_mappers`. Each write to a register allocates a new version:

- `eax` first read → `eax_0` (initial, declared on demand)
- First write to `eax` → `eax_1`
- Second write to `eax` → `eax_2`

The method `_get_var_name(name, fresh=False)` returns the current version when `fresh=False`, and advances to the next when `fresh=True`. This implements static single assignment (SSA) form within the solver context.

`get_name_init(name)` returns the version string for the initial (pre-execution) value.  
`get_name_curr(name)` returns the version string for the most recent value.

Sources: [barf/core/smt/smttranslator.py:228-239]()

### Memory Modeling

Memory is represented as a `BitVecArray` with key width `address_size` and value width 8 (one byte per cell). Two symbolic arrays are tracked:

- `_mem_init`: The initial memory state (`MEM_0`), used to query pre-execution memory.
- `_mem_curr`: The current memory state, updated on each `STM` (store) instruction.

Each `STM` increments `_mem_instance`, creates a new array symbol `MEM_N`, and adds an equality constraint between the new and old arrays with the updated cell:

```
(= MEM_1 (store MEM_0 addr byte))
```

`LDM` (load) generates constraints that equate individual bytes of the destination register with cells of `_mem_curr`.

Sources: [barf/core/smt/smttranslator.py:79-81](), [barf/core/smt/smttranslator.py:534-554](), [barf/core/smt/smttranslator.py:518-532]()

### Register Alias Handling

When a source or destination operand is a sub-register alias (e.g., `ax`, `al`, `ah` on x86), `_arch_alias_mapper` is consulted:

- **Source operand**: The base register is read at its current version, then `smtfunction.extract()` pulls out the relevant bits.
- **Destination operand**: A new version of the base register is allocated. Constraints preserve the bits outside the written range (upper bits, lower bits, or both depending on `offset`).

This ensures that writing to `al` correctly updates `eax` while preserving the bits covered by `ah` and the upper 16 bits.

Sources: [barf/core/smt/smttranslator.py:259-324]()

### REIL Mnemonic Dispatch Table

`translate(instr)` looks up `instr.mnemonic` in `_instr_translators` and delegates to the corresponding private method. The full dispatch table is:

**REIL → SMT Translation Dispatch**

```mermaid
flowchart LR
    T["SmtTranslator.translate(instr)"]

    T --> ADD["_translate_add\nbvadd"]
    T --> SUB["_translate_sub\nbvsub"]
    T --> MUL["_translate_mul\nbvmul"]
    T --> DIV["_translate_div\nbvudiv"]
    T --> MOD["_translate_mod\nbvurem"]
    T --> BSH["_translate_bsh\nbvshl / bvlshr"]
    T --> AND["_translate_and\nbvand"]
    T --> OR["_translate_or\nbvor"]
    T --> XOR["_translate_xor\nbvxor"]
    T --> LDM["_translate_ldm\nselect"]
    T --> STM["_translate_stm\nstore"]
    T --> STR["_translate_str\nassign / extract / zero_extend"]
    T --> BISZ["_translate_bisz\nite"]
    T --> JCC["_translate_jcc\nnot equal zero"]
    T --> SEXT["_translate_sext\nsign_extend"]
    T --> SDIV["_translate_sdiv\nbvsdiv"]
    T --> SMOD["_translate_smod\nbvsmod"]
    T --> SMUL["_translate_smul\nbvmul signed"]
    T --> NOP["_translate_nop\nempty list"]
    T --> UNDEF["_translate_undef\nraises Exception"]
    T --> UNKN["_translate_unkn\nraises Exception"]
```

Sources: [barf/core/smt/smttranslator.py:91-124]()

### Size Mismatch Handling

All binary REIL operations (ADD, SUB, MUL, etc.) accept operands where the destination may be a different size than the sources. The translator handles three cases:

| Case | Strategy |
|------|----------|
| `oprnd3.size > oprnd1.size` | Zero-extend (or sign-extend for signed ops) both sources before the operation |
| `oprnd3.size < oprnd1.size` | Perform the operation at full width, then `extract` the low bits |
| `oprnd3.size == oprnd1.size` | Direct operation with no extension or extraction |

Sources: [barf/core/smt/smttranslator.py:328-455]()

### Public Methods Summary

| Method | Returns | Description |
|--------|---------|-------------|
| `translate(instr)` | `list[Bool]` | Translate one REIL instruction; also asserts all resulting constraints into the solver |
| `make_bitvec(size, name)` | `BitVec` | Declare or retrieve a `BitVec` symbol by name |
| `make_array(size, name)` | `BitVecArray` | Declare or retrieve a `BitVecArray` symbol by name |
| `get_name_init(name)` | `str` | Version string for initial value of `name` |
| `get_name_curr(name)` | `str` | Version string for current value of `name` |
| `get_memory_init()` | `BitVecArray` | Initial memory symbol (`MEM_0`) |
| `get_memory_curr()` | `BitVecArray` | Current memory symbol (latest `MEM_N`) |
| `set_arch_alias_mapper(m)` | — | Configure sub-register alias map |
| `set_arch_registers_size(r)` | — | Configure register widths |
| `reset()` | — | Reset versioning state and clear solver |

Sources: [barf/core/smt/smttranslator.py:126-218]()

---

## CodeAnalyzer

`CodeAnalyzer` in `barf/analysis/codeanalyzer/codeanalyzer.py` is the primary user-facing class. It ties together the solver, translator, and architecture information to provide a clean API for SMT-based code reasoning.

### Construction

```python
# From tests/analysis/codeanalyzer/test_codeanalyzer.py
code_analyzer = CodeAnalyzer(smt_solver, smt_translator, arch_info)
```

| Parameter | Type | Role |
|-----------|------|------|
| `solver` | `Z3Solver` or `CVC4Solver` | Underlying SMT solver |
| `translator` | `SmtTranslator` | REIL → SMT translator |
| `arch` | `ArchitectureInformation` | Register names, sizes, alias mappings |

### Typical Workflow

**CodeAnalyzer Usage Flow**

```mermaid
flowchart TD
    A["Instantiate CodeAnalyzer\n(solver, translator, arch_info)"]
    B["add_instruction(reil_instr)\nfor each REIL instruction"]
    C["get_register_expr(name, mode='pre'/'post')\nget_memory_expr(addr, size, mode)"]
    D["add_constraint(Bool)\npre- and post-conditions"]
    E["check()\nreturns 'sat' / 'unsat'"]
    F["get_expr_value(expr)\nreturns concrete int"]
    G["reset()\nclear all state"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"sat"| F
    E -->|"unsat"| G
    F --> G
```

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:38-149](), [tests/analysis/codeanalyzer/test_codeanalyzer.py:56-137]()

### Pre and Post Modes

`get_register_expr` and `get_memory_expr` both accept a `mode` parameter:

| `mode` | Returns | Use for |
|--------|---------|---------|
| `"pre"` | `VariableNamer.get_init()` version | Register/memory value *before* instructions execute |
| `"post"` | `VariableNamer.get_current()` version | Register/memory value *after* instructions execute |

This allows expressing conditions such as "the value of `eax` before was not 42, but after it is 42."

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:78-114](), [barf/analysis/codeanalyzer/codeanalyzer.py:141-149]()

### Public Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `add_instruction(reil_instruction)` | — | Translates and asserts all constraints for one REIL instruction |
| `add_constraint(constraint)` | — | Asserts an additional `Bool` constraint directly into the solver |
| `check()` | `str` | Returns `"sat"`, `"unsat"`, or `"unknown"` |
| `get_expr_value(expr)` | `int` | Retrieves the concrete model value for a `BitVec` or `Bool` expression |
| `get_register_expr(register_name, mode)` | `BitVec` | Returns the SMT variable for an architectural register at pre/post mode |
| `get_memory_expr(address, size, mode)` | `BitVec` | Returns the concatenated bytes at a memory address (little-endian) |
| `get_memory(mode)` | `BitVecArray` | Returns the raw memory array symbol at pre/post mode |
| `get_operand_expr(operand, mode)` | `BitVec` or `Constant` | Returns the SMT expression for a `ReilRegisterOperand` or `ReilImmediateOperand` |
| `reset()` | — | Delegates to `SmtTranslator.reset()`, which also resets the solver |

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:54-149]()

### Example: Verifying `add eax, ebx`

From [tests/analysis/codeanalyzer/test_codeanalyzer.py:56-81]():

1. Parse `"add eax, ebx"` with `X86Parser`, translate to REIL with `X86Translator`.
2. Call `add_instruction()` for each REIL instruction.
3. Retrieve `eax_pre` via `get_register_expr("eax", mode="pre")` and `eax_post` via `get_register_expr("eax", mode="post")`.
4. Add constraints: `eax_pre != 42` and `eax_post == 42`.
5. Call `check()` → `"sat"`.
6. Verify: `get_expr_value(eax_pre) != 42` and `get_expr_value(eax_post) == 42`.

### Memory Constraint Example

From [tests/analysis/codeanalyzer/test_codeanalyzer.py:110-137]():

`get_memory(mode)` returns a `BitVecArray`, which supports `[]` indexing to form per-byte constraints. For example:

```python
mem_pre = code_analyzer.get_memory(mode="pre")
mem_post = code_analyzer.get_memory(mode="post")
# eax_pre is a BitVec for the pre-execution value of eax
code_analyzer.add_constraint(mem_pre[eax_pre + 0x1000] != 42)
code_analyzer.add_constraint(mem_post[eax_pre + 0x1000] == 42)
```

This constrains a specific memory cell's before/after values across an instruction sequence.

Sources: [tests/analysis/codeanalyzer/test_codeanalyzer.py:110-137]()

---

## End-to-End Data Flow

The following diagram maps the full path from REIL instruction input to satisfiability result, showing the concrete Python classes and methods involved at each step.

**Full SMT Analysis Pipeline**

```mermaid
flowchart LR
    RI["ReilInstruction\n(mnemonic, operands)"]
    CA_ADD["CodeAnalyzer\n.add_instruction()"]
    ST_TRANS["SmtTranslator\n.translate()"]
    DISPATCH["_instr_translators\ndispatch dict"]
    SRC["_translate_src_oprnd()\n-> BitVec / Constant"]
    DST["_translate_dst_oprnd()\n-> BitVec + constraints"]
    ALIASES["alias_mapper\n+ VariableNamer"]
    EXPR["Bool constraints\nlist[Bool]"]
    SOLVER_ADD["Z3Solver / CVC4Solver\n.add(constraint)"]
    PROC["Solver process\n(assert ...)"]
    CHECK["CodeAnalyzer\n.check()"]
    RESULT["'sat' / 'unsat'"]
    VALUE["CodeAnalyzer\n.get_expr_value(expr)"]
    INT["int"]

    RI --> CA_ADD
    CA_ADD --> ST_TRANS
    ST_TRANS --> DISPATCH
    DISPATCH --> SRC
    DISPATCH --> DST
    SRC --> ALIASES
    DST --> ALIASES
    ALIASES --> EXPR
    EXPR --> SOLVER_ADD
    SOLVER_ADD --> PROC
    CHECK --> PROC
    PROC --> RESULT
    RESULT -->|sat| VALUE
    VALUE --> INT
```

Sources: [barf/analysis/codeanalyzer/codeanalyzer.py:116-125](), [barf/core/smt/smttranslator.py:126-136](), [barf/core/smt/smtsolver.py:112-128]()

---

# Page: Gadget Analysis

# Gadget Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/codeanalyzer/codeanalyzer.py](barf/analysis/codeanalyzer/codeanalyzer.py)
- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/core/smt/smtfunction.py](barf/core/smt/smtfunction.py)
- [barf/core/smt/smtsolver.py](barf/core/smt/smtsolver.py)
- [barf/core/smt/smtsymbol.py](barf/core/smt/smtsymbol.py)
- [barf/core/smt/smttranslator.py](barf/core/smt/smttranslator.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)
- [tests/core/smt/test_smtfunction.py](tests/core/smt/test_smtfunction.py)
- [tests/core/smt/test_smtsolver.py](tests/core/smt/test_smtsolver.py)
- [tests/core/smt/test_smtsymbol.py](tests/core/smt/test_smtsymbol.py)
- [tests/core/smt/test_smttranslator.py](tests/core/smt/test_smttranslator.py)

</details>



This page documents BARF's ROP (Return-Oriented Programming) gadget analysis subsystem: the data structures that represent gadgets, the three-stage pipeline for finding, classifying, and verifying them, and the algorithms used at each stage. The subsystem operates on REIL and is architecture-agnostic.

For the command-line tool that wraps these classes, see [BARFgadgets](#7.2). For the REIL emulator used internally by the classifier, see [REIL Emulator](#6.1). For the SMT subsystem used by the verifier, see [SMT-based Code Analysis](#5.2).

---

## Overview

Gadget analysis proceeds in three independent, composable stages:

**Pipeline: GadgetFinder → GadgetClassifier → GadgetVerifier**

```mermaid
flowchart LR
    binary["Binary bytes"] --> finder["GadgetFinder.find()"]
    finder -->|"list[RawGadget]"| classifier["GadgetClassifier.classify()"]
    classifier -->|"list[TypedGadget]"| verifier["GadgetVerifier.verify()"]
    verifier -->|"bool (is_valid)"| output["Verified TypedGadgets"]
```

Sources: [barf/analysis/gadgets/__init__.py:25-34](), [barf/analysis/gadgets/finder.py:48-88](), [barf/analysis/gadgets/classifier.py:104-121](), [barf/analysis/gadgets/verifier.py:97-114]()

---

## Data Structures

### RawGadget

Defined in [barf/analysis/gadgets/gadget.py:41-103]().

`RawGadget` holds a sequence of assembly instructions that form a candidate gadget. It is created by `GadgetFinder` and has not yet been semantically analyzed.

| Property | Description |
|---|---|
| `address` | Start address of the first instruction |
| `instrs` | List of `AssemblyInstruction` objects |
| `ir_instrs` | Flat list of REIL instructions from all `instrs` |
| `id` | Optional numeric identifier |

### TypedGadget

Defined in [barf/analysis/gadgets/gadget.py:106-284]().

`TypedGadget` extends `RawGadget` with semantic metadata assigned by `GadgetClassifier`. One `RawGadget` can produce multiple `TypedGadget` instances (one per matched type).

| Property | Type | Description |
|---|---|---|
| `type` | `GadgetType` | Semantic category |
| `sources` | `list[ReilOperand]` | Input operands (registers or immediates) |
| `destination` | `list[ReilOperand]` | Output operands |
| `modified_registers` | `list[ReilRegisterOperand]` | Registers changed as side effects |
| `operation` | `str` | Arithmetic operator string (e.g. `"+"`, `"-"`, `"&"`) |
| `verified` | `bool` | Whether `GadgetVerifier.verify()` was called |
| `is_valid` | `bool` | Result of verification (raises if not yet verified) |

### GadgetType

Defined in [barf/analysis/gadgets/gadget.py:286-317]().

```mermaid
classDiagram
    class GadgetType {
        +NoOperation = 0
        +Jump = 1
        +MoveRegister = 2
        +LoadConstant = 3
        +Arithmetic = 4
        +LoadMemory = 5
        +StoreMemory = 6
        +ArithmeticLoad = 7
        +ArithmeticStore = 8
        +Undefined = 9
        +to_string(gadget_type) str
    }
```

| Type | Semantic Pattern |
|---|---|
| `NoOperation` | No registers or memory change |
| `Jump` | Control transfer (not yet implemented in classifier) |
| `MoveRegister` | `dst_reg ← src_reg` |
| `LoadConstant` | `dst_reg ← immediate` |
| `Arithmetic` | `dst_reg ← src1_reg OP src2_reg` |
| `LoadMemory` | `dst_reg ← mem[src_reg + offset]` |
| `StoreMemory` | `mem[dst_reg + offset] ← src_reg` |
| `ArithmeticLoad` | `dst_reg ← dst_reg OP mem[src_reg + offset]` |
| `ArithmeticStore` | `mem[...] ← mem[...] OP reg` |
| `Undefined` | Did not match any category |

Sources: [barf/analysis/gadgets/gadget.py:286-317]()

---

## Stage 1: GadgetFinder

Defined in [barf/analysis/gadgets/finder.py:48-88]().

`GadgetFinder` scans a byte buffer for instruction sequences that end in a control-transfer instruction (e.g. `ret`, indirect `jmp`, indirect `call`, ARM `bx`/`blx`). It is constructed once and reused:

```python
GadgetFinder(disasm, mem, ir_trans, architecture, architecture_mode)
```

| Parameter | Description |
|---|---|
| `disasm` | Architecture disassembler (`X86Disassembler` or `ArmDisassembler`) |
| `mem` | `bytearray` of binary memory |
| `ir_trans` | REIL translator (`X86Translator` or `ArmTranslator`) |
| `architecture` | `ARCH_X86` or `ARCH_ARM` constant |
| `architecture_mode` | Mode constant (32/64/ARM/Thumb) |

### `find(start_address, end_address, byte_depth=20, instrs_depth=2)`

Returns a sorted list of `RawGadget` objects. Both parameters control how far back from the tail the finder searches:

| Parameter | Default | Meaning |
|---|---|---|
| `byte_depth` | `20` | Maximum bytes to search before the tail instruction |
| `instrs_depth` | `2` | Maximum number of preceding instructions to include |

**x86 algorithm** ([barf/analysis/gadgets/finder.py:92-171]()):

1. Scan every byte for one of the trigger opcodes: `0xc3` (RET), `0xc2` (RET imm16), `0xeb` (JMP rel8), `0xe8` (CALL), `0xe9` (JMP), `0xff` (indirect JMP/CALL).
2. Disassemble the trigger instruction and translate to REIL.
3. Accept it as a gadget tail only if the last REIL instruction is `JCC` with a `ReilRegisterOperand` destination (i.e., an indirect transfer).
4. Build a `GadgetTreeNode` from the tail and recurse backwards up to `instrs_depth` steps via `_build_from()`.
5. Filter out roots with no preceding instructions, then flatten the tree into `RawGadget` instances.

**ARM algorithm** ([barf/analysis/gadgets/finder.py:175-230]()):

Detects ARM gadget tails using three regex patterns matching `bx reg`, `blx reg`, and `pop {...,pc}` encodings, then performs the same tree-building step.

```mermaid
flowchart TD
    scan["Scan bytes for trigger opcode"] --> disasm["Disassemble tail instruction"]
    disasm --> reil["Translate to REIL"]
    reil --> check{"Last REIL == JCC with register?"}
    check -->|"No"| scan
    check -->|"Yes"| root["Create GadgetTreeNode (tail)"]
    root --> build["_build_from(): trace back instrs_depth instructions"]
    build --> flatten["Flatten tree → list[RawGadget]"]
```

Sources: [barf/analysis/gadgets/finder.py:74-171]()

---

## Stage 2: GadgetClassifier

Defined in [barf/analysis/gadgets/classifier.py:50-396]().

`GadgetClassifier` determines what a gadget does by running it through the REIL emulator multiple times with random register inputs and inspecting the results.

```python
GadgetClassifier(ir_emulator, architecture_info)
```

| Parameter | Description |
|---|---|
| `ir_emulator` | `ReilEmulator` instance (concrete execution engine) |
| `architecture_info` | `ArchitectureInformation` subclass for the target ISA |

### `classify(gadget)` → `list[TypedGadget]`

For each of the nine `GadgetType` categories, runs the corresponding classifier function and collects matches. The result is a sorted list (by string representation) of all `TypedGadget` instances the gadget matched.

### Emulation-based Classification Algorithm

Defined in `_classify()` at [barf/analysis/gadgets/classifier.py:104-121]():

```mermaid
flowchart TD
    start["classify(gadget)"] --> loop["For each GadgetType category"]
    loop --> iters["Repeat _emu_iters=10 times"]
    iters --> init["Initialize all arch registers with random values"]
    init --> emu["ReilEmulator.execute(ir_instrs)"]
    emu --> collect["Collect: regs_init, regs_fini, mem_fini, written_regs, read_regs"]
    collect --> classifier["Call type-specific _classify_* function"]
    classifier --> match{"Match found in this iteration?"}
    match -->|"No"| next["Next iteration"]
    match -->|"Yes"| intersect["Intersect with matches from prior iterations"]
    intersect --> done{"All iterations done?"}
    done -->|"No"| next
    done -->|"Yes"| emit["Emit TypedGadget for each surviving match"]
    next --> iters
```

The intersection logic means a pattern must be observed consistently across all 10 runs to be reported. This eliminates coincidental matches caused by random register values.

Sources: [barf/analysis/gadgets/classifier.py:101-121]()

### Classifier Functions

Each function receives the emulator state snapshots and returns a list of match dictionaries:

| Classifier Method | Pattern Detected | Key Logic |
|---|---|---|
| `_classify_no_operation` | No changes | All `regs_init[r] == regs_fini[r]`, zero memory writes |
| `_classify_move_register` | `dst ← src` | `regs_fini[dst] == regs_init[src]` and `src` was read, `dst` was written, `src != dst` |
| `_classify_load_constant` | `dst ← imm` | `regs_fini[dst]` changed but matches no initial register value |
| `_classify_arithmetic` | `dst ← src1 OP src2` | `regs_fini[dst] == op(regs_init[src1], regs_init[src2])` for supported ops |
| `_classify_load_memory` | `dst ← mem[src + off]` | `mem_fini.read_inverse(dst_val)` gives an address = `regs_init[src] + offset` |
| `_classify_store_memory` | `mem[dst + off] ← src` | `mem_fini.read_inverse(src_val)` gives an address = `regs_init[dst] + offset` |
| `_classify_arithmetic_load` | `dst ← dst OP mem[src + off]` | Combines arithmetic and memory-load checks |
| `_classify_arithmetic_store` | `mem[...] ← mem[...] OP reg` | Combines arithmetic and memory-store checks |

Supported arithmetic operators for `Arithmetic`, `ArithmeticLoad`, and `ArithmeticStore` types:

| Symbol | Operation |
|---|---|
| `"+"` | Addition |
| `"-"` | Subtraction |
| `"&"` | Bitwise AND |
| `"^"` | Bitwise XOR |
| `"|"` | Bitwise OR |

Sources: [barf/analysis/gadgets/classifier.py:125-396]()

---

## Stage 3: GadgetVerifier

Defined in [barf/analysis/gadgets/verifier.py:50-end]().

`GadgetVerifier` uses SMT solving to formally confirm the classification produced by `GadgetClassifier`. It encodes the gadget's REIL instructions and generates a constraint asserting the classification is *violated*, then checks satisfiability. If the solver returns UNSAT, no counter-example exists and the gadget is validated.

```python
GadgetVerifier(code_analyzer, architecture_info)
```

| Parameter | Description |
|---|---|
| `code_analyzer` | `CodeAnalyzer` instance wrapping `SmtTranslator` and a solver |
| `architecture_info` | `ArchitectureInformation` subclass |

### `verify(gadget)` → `bool`

```mermaid
flowchart TD
    verify["verify(gadget)"] --> reset["code_analyzer.reset()"]
    reset --> translate["For each REIL instr in gadget (except last/chaining instr):  code_analyzer.add_instruction(reil_instr)"]
    translate --> constrs["_constraints_generators[gadget.type](gadget)"]
    constrs --> empty{"Constraints empty?"}
    empty -->|"Yes"| false["return False"]
    empty -->|"No"| add["For each constr: code_analyzer.add_constraint(constr)"]
    add --> check["code_analyzer.check()"]
    check -->|"unsat"| valid["gadget.is_valid = True; return True"]
    check -->|"sat"| invalid["gadget.is_valid = False; return False"]
```

The last instruction of the gadget (the chaining instruction such as `ret` or `bx lr`) is excluded from the SMT translation — it is the mechanism for gadget chaining, not part of the semantic behavior being verified.

### Constraint Generators

Each `_get_constrs_*` method queries `code_analyzer.get_register_expr()` for pre- and post-execution register expressions and returns a list of `Bool` SMT expressions that represent the *negation* of the expected behavior:

| Method | Constraint asserted (to be refuted) |
|---|---|
| `_get_constrs_move_register` | `dst_post != src_pre` |
| `_get_constrs_load_constant` | `dst_post != immediate_value` |
| `_get_constrs_arithmetic` | `dst_post != src1_pre OP src2_pre` |
| `_get_constrs_load_memory` | `dst_post != mem[src_pre + offset]` |
| `_get_constrs_store_memory` | `mem_post[dst_pre + offset] != src_pre` |
| `_get_constrs_arithmetic_load` | `dst_post != dst_pre OP mem[src_pre + offset]` |
| `_get_constrs_arithmetic_store` | `mem_post[...] != mem_pre[...] OP src_pre` |

If `check()` returns `"unsat"`, the negation is impossible to satisfy, proving the classification is correct.

Sources: [barf/analysis/gadgets/verifier.py:50-end](), [barf/analysis/codeanalyzer/codeanalyzer.py:38-149]()

---

## Class Relationship Diagram

```mermaid
classDiagram
    class RawGadget {
        +_instrs list
        +address
        +instrs
        +ir_instrs
    }
    class TypedGadget {
        +_gadget_type GadgetType
        +_sources list
        +_destination list
        +_modified_regs list
        +_operation str
        +_verified bool
        +_is_valid bool
        +type
        +sources
        +destination
        +modified_registers
        +operation
        +verified
        +is_valid
    }
    class GadgetFinder {
        +_disasm
        +_mem
        +_ir_trans
        +_architecture
        +_architecture_mode
        +find(start, end, byte_depth, instrs_depth) list
        -_find_x86_candidates()
        -_find_arm_candidates()
        -_build_from()
        -_build_gadgets()
    }
    class GadgetClassifier {
        +_ir_emulator ReilEmulator
        +_arch_info
        +_emu_iters = 10
        +classify(gadget) list
        -_classify()
        -_classify_move_register()
        -_classify_load_constant()
        -_classify_arithmetic()
        -_classify_load_memory()
        -_classify_store_memory()
    }
    class GadgetVerifier {
        +analyzer CodeAnalyzer
        +_arch_info
        +verify(gadget) bool
        -_get_constrs_move_register()
        -_get_constrs_arithmetic()
        -_get_constrs_load_memory()
    }
    class GadgetType {
        +NoOperation = 0
        +MoveRegister = 2
        +LoadConstant = 3
        +Arithmetic = 4
        +LoadMemory = 5
        +StoreMemory = 6
    }

    RawGadget <|-- TypedGadget
    TypedGadget --> GadgetType
    GadgetFinder ..> RawGadget : produces
    GadgetClassifier ..> TypedGadget : produces
    GadgetVerifier ..> TypedGadget : annotates
```

Sources: [barf/analysis/gadgets/gadget.py:41-317](), [barf/analysis/gadgets/finder.py:48-88](), [barf/analysis/gadgets/classifier.py:50-121](), [barf/analysis/gadgets/verifier.py:50-76]()

---

## Dependencies

```mermaid
flowchart TD
    GF["GadgetFinder"] --> D["X86Disassembler / ArmDisassembler"]
    GF --> T["X86Translator / ArmTranslator"]
    GF --> RG["RawGadget"]

    GC["GadgetClassifier"] --> RE["ReilEmulator"]
    GC --> RG
    GC --> TG["TypedGadget"]

    GV["GadgetVerifier"] --> CA["CodeAnalyzer"]
    CA --> ST["SmtTranslator"]
    CA --> SS["Z3Solver / CVC4Solver"]
    GV --> TG
```

Sources: [barf/analysis/gadgets/finder.py:53-56](), [barf/analysis/gadgets/classifier.py:55-58](), [barf/analysis/gadgets/verifier.py:55-58](), [tests/analysis/gadgets/test_gadget_x86.py:50-57]()

---

## Example: Using the Three Stages Together

The test suite in [tests/analysis/gadgets/test_gadget_x86.py]() and [tests/analysis/gadgets/test_gadget_arm.py]() shows the standard usage pattern:

```python
# 1. Find
g_finder = GadgetFinder(
    X86Disassembler(ARCH_X86_MODE_32),
    bytearray(binary),
    X86Translator(ARCH_X86_MODE_32),
    ARCH_X86,
    ARCH_X86_MODE_32
)
g_candidates = g_finder.find(0x00000000, len(binary))

# 2. Classify
ir_emulator = ReilEmulator(arch_info)
g_classifier = GadgetClassifier(ir_emulator, arch_info)
g_classified = g_classifier.classify(g_candidates[0])

# 3. Verify
smt_solver   = Z3Solver()
smt_trans    = SmtTranslator(smt_solver, arch_info.address_size)
code_analyzer = CodeAnalyzer(smt_solver, smt_trans, arch_info)
g_verifier   = GadgetVerifier(code_analyzer, arch_info)
is_valid     = g_verifier.verify(g_classified[0])
```

For ARM, `instrs_depth` is typically raised from its default of `2`:

```python
g_candidates = g_finder.find(0x00000000, len(binary), instrs_depth=4)
```

Sources: [tests/analysis/gadgets/test_gadget_x86.py:107-129](), [tests/analysis/gadgets/test_gadget_arm.py:66-76]()

---

## TypedGadget String Representation

Each `GadgetType` has a corresponding `dump_*` function in [barf/analysis/gadgets/gadget.py:320-470]() that produces a human-readable summary. These are used by `TypedGadget.__str__` and by the `BARFgadgets` CLI output:

| Type | Example String |
|---|---|
| `MoveRegister` | `eax <- ebx > {}` |
| `LoadConstant` | `eax <- 0x00000000 > {}` |
| `Arithmetic` | `ecx <- eax + ecx > {eflags}` |
| `LoadMemory` | `eax <- mem[ebx] > {}` |
| `StoreMemory` | `mem[eax] <- ebx > {}` |
| `ArithmeticLoad` | `eax <- eax + mem[ebx] > {}` |
| `Undefined` | `undefined` |

The `> {reg; reg; ...}` suffix lists all `modified_registers` — architectural registers that changed as side effects but are not part of the primary operation.

Sources: [barf/analysis/gadgets/gadget.py:320-470]()

---

# Page: Emulation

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

# Page: REIL Emulator

# REIL Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/symbolic/emulator.py](barf/analysis/symbolic/emulator.py)
- [barf/core/reil/emulator/cpu.py](barf/core/reil/emulator/cpu.py)
- [barf/core/reil/emulator/emulator.py](barf/core/reil/emulator/emulator.py)
- [barf/core/reil/emulator/memory.py](barf/core/reil/emulator/memory.py)
- [barf/core/reil/emulator/tainter.py](barf/core/reil/emulator/tainter.py)
- [tests/analysis/codeanalyzer/test_codeanalyzer.py](tests/analysis/codeanalyzer/test_codeanalyzer.py)
- [tests/core/reil/emulator/__init__.py](tests/core/reil/emulator/__init__.py)
- [tests/core/reil/emulator/test_cpu.py](tests/core/reil/emulator/test_cpu.py)
- [tests/core/reil/emulator/test_emulator.py](tests/core/reil/emulator/test_emulator.py)
- [tests/core/reil/emulator/test_memory.py](tests/core/reil/emulator/test_memory.py)
- [tests/core/reil/emulator/test_tainter.py](tests/core/reil/emulator/test_tainter.py)

</details>



This page documents the **concrete REIL execution engine**: the set of classes that execute REIL instructions against actual (integer-valued) state. The engine resolves register values, reads and writes memory, and optionally propagates taint through each executed instruction.

This page does not cover symbolic execution over REIL (see [Symbolic Execution](#6.3)) or the native-code bridge that wraps this engine to replay assembly instructions (see [Native Code Emulator](#6.2)). For the REIL instruction and operand types being executed, see [REIL Instructions and Mnemonics](#3.1).

---

## Architecture

The emulator is split into four cooperating components, each in its own module under `barf/core/reil/emulator/`.

**Component overview diagram:**

```mermaid
graph TD
    ReilEmulator["ReilEmulator\n(emulator.py)"]
    ReilCpu["ReilCpu\n(cpu.py)"]
    ReilMemoryEx["ReilMemoryEx\n(memory.py)"]
    ReilEmulatorTainter["ReilEmulatorTainter\n(tainter.py)"]

    ReilEmulator --> ReilCpu
    ReilEmulator --> ReilMemoryEx
    ReilEmulator --> ReilEmulatorTainter
    ReilCpu --> ReilMemoryEx
    ReilEmulatorTainter --> ReilEmulator
```

Sources: [barf/core/reil/emulator/emulator.py:61-80]()

| Component | Class | File | Role |
|---|---|---|---|
| Orchestrator | `ReilEmulator` | `emulator.py` | Controls execution flow, dispatches handlers |
| CPU | `ReilCpu` | `cpu.py` | Executes individual instructions, manages registers |
| Memory | `ReilMemory` / `ReilMemoryEx` | `memory.py` | Byte-addressable dictionary-backed store |
| Taint engine | `ReilEmulatorTainter` | `tainter.py` | Propagates taint through each instruction |

Sources: [barf/core/reil/emulator/emulator.py:61-80](), [barf/core/reil/emulator/cpu.py:54-103](), [barf/core/reil/emulator/memory.py:34-106](), [barf/core/reil/emulator/tainter.py:32-79]()

---

## `ReilEmulator`

**File:** `barf/core/reil/emulator/emulator.py`

`ReilEmulator` is the top-level class callers interact with. It instantiates `ReilCpu`, `ReilMemoryEx`, and `ReilEmulatorTainter` internally, though all three can be injected via constructor parameters.

```
ReilEmulator(arch, cpu=None, memory=None)
```

The `arch` parameter must be an `ArchitectureInformation` instance (e.g., `X86ArchitectureInformation`). It drives address-size selection and register aliasing.

Sources: [barf/core/reil/emulator/emulator.py:65-83]()

### Execution Methods

**Call-flow diagram for a single instruction:**

```mermaid
sequenceDiagram
    participant Caller
    participant ReilEmulator
    participant ReilCpu
    participant ReilEmulatorTainter

    Caller->>ReilEmulator: "execute() or execute_lite()"
    ReilEmulator->>ReilEmulator: "__execute_one(instruction)"
    ReilEmulator->>ReilEmulator: "pre_handler(emulator, instr, param)"
    ReilEmulator->>ReilCpu: "execute(instruction)"
    ReilCpu-->>ReilEmulator: "next_addr (or None)"
    ReilEmulator->>ReilEmulatorTainter: "taint(instruction)"
    ReilEmulator->>ReilEmulator: "post_handler(emulator, instr, param)"
    ReilEmulator-->>Caller: "next_addr"
```

Sources: [barf/core/reil/emulator/emulator.py:122-137]()

#### `execute(container, start=None, end=None, registers=None)`

Executes a `ReilContainer` from `start` to `end` (both are REIL addresses). Respects branches — `JCC` instructions can redirect the instruction pointer. If `start` is omitted, execution begins at `container[0].address`. Returns `(dict[registers], ReilMemory)`.

- Raises `ReilCpuInvalidAddressError` if the container does not hold an instruction at the current IP.

Sources: [barf/core/reil/emulator/emulator.py:86-106]()

#### `execute_lite(instructions, context=None)`

Executes a flat list of REIL instructions from beginning to end, **without following branches**. Suitable for translating a single native instruction whose REIL expansion is known not to contain cross-instruction jumps. `context` is an optional `dict` of register name → value to pre-populate the CPU state. Returns `(dict[registers], ReilMemory)`.

Sources: [barf/core/reil/emulator/emulator.py:108-117]()

#### `single_step(instruction)`

Executes exactly one `ReilInstruction` and returns the next IP (or `None`). Pre/post handlers and taint tracking still fire.

Sources: [barf/core/reil/emulator/emulator.py:119-120]()

### Instruction Handlers

Two slots exist for callbacks that fire before and after every instruction:

| Method | Signature stored | Fires |
|---|---|---|
| `set_instruction_pre_handler(func, parameter)` | `(func, parameter)` | Before `ReilCpu.execute()` |
| `set_instruction_post_handler(func, parameter)` | `(func, parameter)` | After taint propagation |

Each callback receives `(emulator, instruction, parameter)`. By default both slots hold a no-op lambda.

Sources: [barf/core/reil/emulator/emulator.py:165-177]()

### Reset

`reset()` clears all registers, memory, taint state, and resets both handlers to no-ops. Fine-grained variants `reset_memory()`, `reset_cpu()`, and `reset_tainter()` clear only the named subsystem.

Sources: [barf/core/reil/emulator/emulator.py:141-159]()

### Read / Write Convenience Methods

`ReilEmulator` exposes forwarding methods so callers do not need to reach into sub-objects:

| Method | Delegates to |
|---|---|
| `read_operand(operand)` | `ReilCpu.read_operand()` |
| `write_operand(operand, value)` | `ReilCpu.write_operand()` |
| `read_memory(address, size)` | `ReilMemoryEx.read()` |
| `write_memory(address, size, value)` | `ReilMemoryEx.write()` |

Sources: [barf/core/reil/emulator/emulator.py:181-192]()

### Properties

| Property | Type | Description |
|---|---|---|
| `registers` | `dict` | Live view of `ReilCpu` register state; also settable |
| `memory` | `ReilMemoryEx` | The memory object |
| `cpu` | `ReilCpu` | The CPU object |
| `read_registers` | `set` | Native registers read since last reset |
| `written_registers` | `set` | Native registers written since last reset |

Sources: [barf/core/reil/emulator/emulator.py:224-258]()

---

## `ReilCpu`

**File:** `barf/core/reil/emulator/cpu.py`

`ReilCpu` owns the register file and implements per-mnemonic execution logic. It holds a reference to a `ReilMemory` instance for `LDM`/`STM` operations.

```
ReilCpu(memory, arch=None)
```

`arch` is optional but required for correct register aliasing (e.g., mapping `eax` to the base register `eax` at offset 0, or `al` to `eax` at offset 0 with 8-bit width).

Sources: [barf/core/reil/emulator/cpu.py:54-102]()

### Register Model

Registers are stored as a plain `dict` keyed by name. Uninitialized registers are **seeded with random values** on first read to model undefined initial state.

When `arch` is provided:
- `alias_mapper` resolves sub-registers (e.g., `al`, `ah`, `ax`) to their base register and bit offset.
- `extract_value` and `insert_value` (from `barf/utils/utils.py`) isolate or embed the correct bits within the base register's value.

Sources: [barf/core/reil/emulator/cpu.py:179-223]()

### Mnemonic Dispatch Table

`ReilCpu.execute(instr)` looks up `instr.mnemonic` in a fixed `dict` and calls the matching private method:

```mermaid
graph LR
    execute["ReilCpu.execute(instr)"]
    ADD["ADD/SUB/MUL/DIV/MOD/AND/OR/XOR\n→ __execute_binary_op"]
    BSH["BSH → __execute_bsh"]
    LDM["LDM → __execute_ldm"]
    STM["STM → __execute_stm"]
    STR["STR → __execute_str"]
    BISZ["BISZ → __execute_bisz"]
    JCC["JCC → __execute_jcc"]
    UNDEF["UNDEF → __execute_undef"]
    UNKN["UNKN → __execute_unkn"]
    NOP["NOP → __execute_skip"]
    SEXT["SEXT → __execute_sext"]
    SDIV["SDIV/SMOD/SMUL → __execute_binary_op"]

    execute --> ADD
    execute --> BSH
    execute --> LDM
    execute --> STM
    execute --> STR
    execute --> BISZ
    execute --> JCC
    execute --> UNDEF
    execute --> UNKN
    execute --> NOP
    execute --> SEXT
    execute --> SDIV
```

Sources: [barf/core/reil/emulator/cpu.py:69-102]()

### Instruction Semantics

| Mnemonic | Behavior |
|---|---|
| `ADD`, `SUB`, `MUL`, `DIV`, `MOD` | Unsigned arithmetic; `DIV`/`MOD` raise `ReilCpuZeroDivisionError` on zero divisor |
| `BSH` | Left-shift if `op1` sign bit is 0; right-shift by two's complement of `op1` otherwise |
| `AND`, `OR`, `XOR` | Bitwise operations |
| `LDM` | Load from memory at address in `op0` into `op2` |
| `STM` | Store `op0` to memory address in `op2` |
| `STR` | Register-to-register copy |
| `BISZ` | Write 1 to `op2` if `op0 == 0`, else write 0 |
| `JCC` | Return `op2` as the next IP if `op0 != 0`; otherwise return `None` |
| `UNDEF` | Write a random value to `op2` |
| `UNKN` | Raise `ReilCpuInvalidInstruction` |
| `NOP` | No-op |
| `SEXT` | Sign-extend `op0` into `op2`, filling upper bits with the MSB of `op0` |
| `SDIV` / `SMOD` / `SMUL` | Signed variants of division, modulo, multiplication |

Sources: [barf/core/reil/emulator/cpu.py:301-516]()

### Error Types

Both are defined in `barf/core/reil/emulator/cpu.py` and re-exported from the package `__init__`.

| Exception | Raised when |
|---|---|
| `ReilCpuZeroDivisionError` | `DIV` or `MOD` with a zero divisor |
| `ReilCpuInvalidAddressError` | `execute()` is called but the container has no instruction at the current IP |
| `ReilCpuInvalidInstruction` | An `UNKN` instruction is executed |

Sources: [barf/core/reil/emulator/cpu.py:42-51](), [barf/core/reil/emulator/emulator.py:97-100]()

---

## `ReilMemory` and `ReilMemoryEx`

**File:** `barf/core/reil/emulator/memory.py`

Both classes model a **byte-addressable, little-endian** memory backed by a Python `dict`. The unit of storage is one byte per dict entry.

### `ReilMemory`

Base class. Key methods:

| Method | Description |
|---|---|
| `read(address, size)` | Read `size` bytes starting at `address`; assembles into an integer little-endian |
| `write(address, size, value)` | Write `size` bytes of `value` starting at `address` |
| `reset()` | Clear all stored bytes |

Accessing an unwritten address seeds it with a random byte via `random.randint(0x00, 0xff)`.

Sources: [barf/core/reil/emulator/memory.py:34-106]()

### `ReilMemoryEx`

Extends `ReilMemory` with:

| Method | Description |
|---|---|
| `read_inverse(value, size)` | Return all base addresses where a `size`-byte little-endian `value` is stored |
| `try_read(address, size)` | Return `(True, value)` if all bytes were explicitly written, else `(False, None)` |
| `try_read_prev(address, size)` | Return the value at `address` as it was **before** the most recent write |
| `get_addresses()` | List all addresses with stored (written or randomly initialised) bytes |
| `get_write_count()` | Return total number of write calls |

`ReilMemoryEx` also maintains a `__memory_prev` shadow dict so that `try_read_prev` can return pre-write values. The write count is incremented once per `write()` call regardless of the number of bytes written.

Sources: [barf/core/reil/emulator/memory.py:108-240]()

---

## `ReilEmulatorTainter`

**File:** `barf/core/reil/emulator/tainter.py`

`ReilEmulatorTainter` adds dynamic taint tracking on top of concrete execution. It maintains two sets:

- `__taint_reg` — a set of **base register names** that are tainted (one entry per architectural register, not per alias)
- `__taint_mem` — a set of **byte addresses** that are tainted

Taint is a boolean: either a location is tainted or it is not.

Sources: [barf/core/reil/emulator/tainter.py:32-79]()

### Taint Propagation Rules

After each instruction executes, `ReilEmulator` calls `ReilEmulatorTainter.taint(instruction)`, which dispatches to one of:

| Handler | Mnemonics | Rule |
|---|---|---|
| `__taint_binary_op` | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `BSH`, `AND`, `OR`, `XOR`, `SDIV`, `SMOD`, `SMUL` | `op2` tainted iff `op0` or `op1` is tainted |
| `__taint_load` | `LDM` | `op2` tainted iff any byte of memory at `op0` is tainted |
| `__taint_store` | `STM` | Memory bytes at `op2` receive taint of `op0` |
| `__taint_move` | `STR`, `BISZ`, `SEXT` | `op2` tainted iff `op0` is tainted |
| `__taint_undef` | `UNDEF` | `op2` is explicitly un-tainted |
| `__taint_nothing` | `JCC`, `UNKN`, `NOP` | No taint changes |

Sources: [barf/core/reil/emulator/tainter.py:46-79](), [barf/core/reil/emulator/tainter.py:162-214]()

### Register Aliasing in the Tainter

`ReilEmulatorTainter.__get_base_register()` resolves sub-register names through `arch.alias_mapper`, except for flag registers which are tainted individually. This means tainting `al` taints the same entry in `__taint_reg` as tainting `eax`.

Sources: [barf/core/reil/emulator/tainter.py:150-158]()

### Taint API on `ReilEmulator`

`ReilEmulator` exposes all taint operations through forwarding methods:

| Method | Scope |
|---|---|
| `get_register_taint(register)` | Single register |
| `set_register_taint(register, value)` | Single register |
| `clear_register_taint(register)` | Single register |
| `get_operand_taint(operand)` | `ReilRegisterOperand` or `ReilImmediateOperand` (always `False`) |
| `set_operand_taint(operand, taint)` | `ReilRegisterOperand` only |
| `clear_operand_taint(operand)` | `ReilRegisterOperand` only |
| `get_memory_taint(address, size)` | `True` if any byte in the range is tainted |
| `set_memory_taint(address, size, value)` | Set/clear taint for each byte in range |
| `clear_memory_taint(address, size)` | Clear taint for each byte in range |

Sources: [barf/core/reil/emulator/emulator.py:195-220](), [barf/core/reil/emulator/tainter.py:91-133]()

---

## Usage Patterns

### Emulating a flat list of instructions (`execute_lite`)

This is the common path for gadget classification or single-instruction analysis where branching is not a concern.

```python
emulator = ReilEmulator(arch_info)
regs_final, mem = emulator.execute_lite(
    reil_instrs,
    context={"eax": 0x1, "ebx": 0x2}
)
```

Sources: [tests/core/reil/emulator/test_emulator.py:53-70]()

### Emulating a loop (`execute` with a `ReilContainer`)

```python
emulator = ReilEmulator(arch_info)
regs_final, mem = emulator.execute(
    reil_container,
    start=0x08048060 << 8   # REIL address: native addr shifted left by 8
)
```

The `start` address uses the REIL addressing scheme described in [REIL Container and Address Utilities](#3.3) — the upper 24 bits encode the native instruction address and the lower 8 bits encode the intra-sequence index.

Sources: [tests/core/reil/emulator/test_emulator.py:73-104]()

### Registering instruction hooks

```python
def log_hook(emulator, instruction, param):
    param.append(instruction)

trace = []
emulator.set_instruction_post_handler(log_hook, trace)
emulator.execute_lite(reil_instrs)
```

Sources: [tests/core/reil/emulator/test_emulator.py:126-144]()

### Taint tracking example

```python
emulator.set_register_taint("ebx", True)
emulator.execute_lite(reil_instrs, context={"eax": 1, "ebx": 2})
is_eax_tainted = emulator.get_register_taint("eax")  # True after add eax, ebx
```

Sources: [tests/core/reil/emulator/test_tainter.py:46-65]()

---

## Component Interaction Diagram

```mermaid
graph LR
    subgraph "barf/core/reil/emulator/"
        EE["emulator.py\nReilEmulator"]
        CPU["cpu.py\nReilCpu\nReilCpuZeroDivisionError\nReilCpuInvalidAddressError"]
        MEM["memory.py\nReilMemory\nReilMemoryEx"]
        TAINT["tainter.py\nReilEmulatorTainter"]
    end

    subgraph "Callers"
        BARF["BARF.emulate()"]
        ARCH_EMU["arch/emulator.py\nEmulator"]
        SYM["analysis/symbolic/emulator.py\nReilSymbolicEmulator"]
        GADGET["GadgetClassifier"]
    end

    BARF --> EE
    ARCH_EMU --> EE
    SYM --> CPU
    SYM --> MEM
    GADGET --> EE

    EE --> CPU
    EE --> MEM
    EE --> TAINT
    CPU --> MEM
    TAINT --> EE
```

Sources: [barf/core/reil/emulator/emulator.py:61-83](), [barf/analysis/symbolic/emulator.py:234-246]()

---

# Page: Native Code Emulator

# Native Code Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/arch/arm/__init__.py](barf/arch/arm/__init__.py)
- [barf/arch/arm/disassembler.py](barf/arch/arm/disassembler.py)
- [barf/arch/arm/parser.py](barf/arch/arm/parser.py)
- [barf/arch/disassembler.py](barf/arch/disassembler.py)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/arch/x86/disassembler.py](barf/arch/x86/disassembler.py)
- [barf/barf.py](barf/barf.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [examples/misc/emulate_binary.py](examples/misc/emulate_binary.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)

</details>



## Purpose and Scope

This page documents the `Emulator` class defined in [barf/arch/emulator.py](), which bridges native assembly code to the REIL emulation engine. It handles the full cycle of: loading a binary image into memory, setting up processor state, translating individual instructions to REIL on the fly, dispatching them to the REIL executor, and providing hook points at both the assembly and REIL levels.

This page covers concrete, deterministic emulation of native code. For the lower-level REIL instruction executor that `Emulator` delegates to, see [6.1](#6.1). For path-exploring symbolic execution, see [6.3](#6.3). For the `BARF.emulate()` convenience method that wraps this class, see [2](#2).

---

## Architecture

**Execution data flow through the Emulator:**

```mermaid
flowchart TD
    A["Binary image (ELF / PE)"] -->|"load_binary()"| B["ReilEmulator.memory"]
    C["Caller sets state"] -->|"set_registers()"| D["ReilEmulator.registers"]
    C -->|"set_memory()"| B

    E["emulate(start_addr, end_addr, hooks, ...)"] --> F["ExecutionCache.retrieve()"]
    F -->|"cache miss"| G["Disassembler.disassemble()"]
    G --> H["ir_translator.translate()"]
    H --> I["ReilContainer"]
    I --> F
    F --> J["__process_reil_container()"]
    J --> K["ReilEmulator.single_step()"]
    K -->|"next REIL ip"| J
    J -->|"next ASM addr"| E

    E -->|"hook address reached"| L["Hook fn(ir_emulator, param)"]
    L -->|"skip=True (x86)"| M["pop return addr from stack"]
    L -->|"skip=True (ARM)"| N["read r14 link register"]
```

Sources: [barf/arch/emulator.py:201-277]()

---

## The `Emulator` Class

**Class and dependency structure:**

```mermaid
classDiagram
    class Emulator {
        +arch_info: ArchitectureInformation
        +ir_emulator: ReilEmulator
        +ir_translator: Translator
        +disassembler: Disassembler
        +ip: str
        +sp: str
        +ws: int
        +registers: dict
        +set_registers(registers)
        +set_memory(memory)
        +add_reil_hook(func, param)
        +add_asm_hook(func, param)
        +execute(asm_instr) int
        +emulate(start_addr, end_addr, hooks, max_instrs, print_asm)
        +load_binary(binary)
        +write_memory(address, size, value)
        +read_memory(address, size)
        +set_memory_taint(address, size, value)
    }

    class ReilEmulator {
        +registers: dict
        +memory: ReilMemory
        +single_step(reil_instr)
        +read_memory(addr, size)
        +write_memory(addr, size, value)
        +set_instruction_post_handler(func, param)
    }

    class ExecutionCache {
        +retrieve(addr)
        +add(addr, asm_instr, reil_container)
    }

    class ReilContainer {
        +fetch(ip)
        +get_next_address(ip)
        +add(seq)
    }

    Emulator --> ReilEmulator : "delegates execution"
    Emulator --> ExecutionCache : "caches translations"
    Emulator --> ReilContainer : "builds per-instruction"
```

Sources: [barf/arch/emulator.py:68-109](), [barf/arch/emulator.py:279-316]()

### Constructor

`Emulator.__init__(arch_info, ir_emulator, ir_translator, disassembler)` takes four arguments. It reads `arch_info` to determine which register names to use for the instruction pointer (`ip`), stack pointer (`sp`), and word size (`ws`):

| Architecture | Mode | `ip` | `sp` | `ws` |
|---|---|---|---|---|
| x86 | 32-bit | `eip` | `esp` | 4 |
| x86 | 64-bit | `rip` | `rsp` | 8 |
| ARM | ARM | `r15` | `r13` | 4 |
| ARM | Thumb | `r15` | `r13` | 2 |

These are used to implement calling-convention logic inside hooks, specifically to locate the return address on the stack or in the link register.

Sources: [barf/arch/emulator.py:70-108]()

---

## Binary Loading

`load_binary(binary)` reads the first four bytes of the file to detect format, then dispatches to the appropriate loader.

| File signature | Format | Loader |
|---|---|---|
| `\x7fELF` | ELF | `_load_binary_elf()` |
| `MZ` | PE | `_load_binary_pe()` |

**ELF loading** ([barf/arch/emulator.py:339-353]()): Iterates over all ELF segments using `pyelftools`, writing each segment's bytes to the `ReilEmulator` memory at the segment's virtual address (`p_vaddr`).

**PE loading** ([barf/arch/emulator.py:355-367]()): Uses `pefile` to iterate over sections, writing each section's data at `ImageBase + VirtualAddress`.

Both loaders call `ir_emulator.write_memory(addr, 1, byte)` one byte at a time. This means all subsequent instruction fetches during emulation read from the same flat memory model maintained by `ReilEmulator`.

Sources: [barf/arch/emulator.py:369-382]()

---

## State Initialization

### Registers

`set_registers(registers)` takes a `dict` mapping register names to integer values. Keys ending in `_next` are silently skipped (they appear in execution trace formats but are not actual register names).

```python
# Example: set up a stack pointer before emulation
emulator.set_registers({"esp": 0x1500, "eflags": 0x202})
```

Sources: [barf/arch/emulator.py:110-113]()

### Memory

`set_memory(memory)` accepts a `dict` mapping integer addresses to **hex-encoded byte strings**. Each value is decoded from hex and written byte-by-byte into `ReilEmulator` memory.

```python
# Write 4 bytes at address 0x1000
emulator.set_memory({0x1000: "deadbeef"})
```

Sources: [barf/arch/emulator.py:115-118]()

### Direct Memory Access

`write_memory(address, size, value)` and `read_memory(address, size)` are thin pass-throughs to the underlying `ReilEmulator` methods and accept integer values.

Sources: [barf/arch/emulator.py:384-388]()

### Registers Property

The `registers` property exposes `ir_emulator.registers` directly as a mutable dict, so callers can read or write individual register values after emulation has run.

Sources: [barf/arch/emulator.py:393-395]()

---

## Hooks

Two hook mechanisms are available with different granularity.

### ASM-level Hook

`add_asm_hook(func, param)` installs a single post-instruction callback invoked after every assembly instruction completes. The signature is:

```
func(emulator: Emulator, asm_instr, param)
```

Only one ASM hook can be active at a time; a second call replaces the first.

Sources: [barf/arch/emulator.py:123-124]()

### REIL-level Hook

`add_reil_hook(func, param)` delegates to `ir_emulator.set_instruction_post_handler(func, param)`, causing the callback to fire after each individual REIL instruction, not each assembly instruction. This provides finer-grained observation.

Sources: [barf/arch/emulator.py:120-121]()

### Address Hooks in `emulate()`

The `emulate()` method accepts a `hooks` dict whose keys are native addresses and whose values are 4-tuples:

```
hooks[address] = (fn, param, skip, offset)
```

| Field | Type | Meaning |
|---|---|---|
| `fn` | callable | Called as `fn(ir_emulator, param)` when address is reached |
| `param` | any | Arbitrary context passed to `fn` |
| `skip` | bool | If `True`, automatically compute the return address and resume there |
| `offset` | int | Present in the tuple but not used by `emulate()` |

When `skip=True`, return address resolution is architecture-specific:
- **x86**: pops the return address from the stack (`sp` register) and advances `sp` by `ws`.
- **ARM**: reads the return address from register `r14` (the link register).

This allows hooking shared library functions without implementing them, by providing a Python replacement.

Sources: [barf/arch/emulator.py:222-241]()

**Hook dispatch flow in `emulate()`:**

```mermaid
flowchart TD
    A["next_addr = start_addr"] --> B{"next_addr == end_addr?"}
    B -->|"No"| C{"next_addr in hooks?"}
    C -->|"Yes"| D["fn(ir_emulator, param)"]
    D --> E{"skip == True?"}
    E -->|"x86"| F["next_addr = stack pop"]
    E -->|"ARM"| G["next_addr = r14"]
    E -->|"False"| H["continue to fetch"]
    F --> H
    G --> H
    C -->|"No"| H
    H --> I["fetch + translate + execute"]
    I --> J["ASM post-hook"]
    J --> K["advance next_addr"]
    K --> B
    B -->|"Yes"| Z["return"]
```

Sources: [barf/arch/emulator.py:201-277]()

---

## Single Instruction Execution: `execute()`

`execute(asm_instr)` runs one pre-decoded assembly instruction object. It is used when the caller already has an `asm_instr` in hand (e.g., from a trace replay).

Steps performed:
1. Sets `ip` register to `asm_instr.address + asm_instr.size` (simulate CPU fetch).
2. Checks `arch_info.instr_is_syscall(asm_instr)`. If true, raises `Syscall`.
3. Calls `__execute(asm_instr)`:
   - Translates the instruction to a `ReilContainer` via `__translate()`.
   - Iterates REIL instructions using `ir_emulator.single_step()`.
   - If any REIL instruction has mnemonic `UNKN`, raises `InstructionNotImplemented`.
   - Cleans up temporary registers (names starting with `"t"`).
   - Fires the ASM post-hook.
4. Returns the next address to execute.

Sources: [barf/arch/emulator.py:131-187]()

---

## Range Emulation: `emulate()`

`emulate(start_addr, end_addr, hooks, max_instrs, print_asm)` runs a loop from `start_addr` until `next_addr == end_addr` or `max_instrs` is exceeded.

**ARM Thumb detection**: if `start_addr & 0x1 == 0x1`, the address is cleared to even and `_arch_mode` is set to `ARCH_ARM_MODE_THUMB`. Otherwise `ARCH_ARM_MODE_ARM` is used. This is the standard ARM Thumb interworking bit convention.

**Execution cache**: `ExecutionCache` stores `(asm_instr, reil_container)` keyed by address. On a cache hit, translation is skipped. On a miss, the instruction is fetched from memory, disassembled, translated, and stored. See [3.3](#3.3) for the `ExecutionCache` implementation.

**IP update**: The `__update_ip()` method sets the `ip` register before executing each instruction, matching CPU behaviour:
- x86: `ip = asm_instr.address + asm_instr.size`
- ARM (ARM mode): `ip = asm_instr.address + 8` (pipeline offset)
- ARM (Thumb mode): `ip = asm_instr.address + 2`

Sources: [barf/arch/emulator.py:201-277](), [barf/arch/emulator.py:327-335]()

---

## Exception Types

| Exception | When raised |
|---|---|
| `Syscall` | `arch_info.instr_is_syscall()` returns `True` for the current instruction |
| `InstructionNotImplemented` | REIL translation produced an `UNKN` mnemonic |

`InstructionNotImplemented` carries the original `asm_instr` via its `instruction` property, allowing callers to log which instruction was unimplemented.

Sources: [barf/arch/emulator.py:54-65](), [barf/arch/emulator.py:144-148](), [barf/arch/emulator.py:165-166]()

---

## Integration with the `BARF` Class

The `BARF` class in [barf/barf.py]() constructs and owns an `Emulator` instance. It is created in `_setup_analysis_modules()`:

[barf/barf.py:200-200]()

```python
self.emulator = Emulator(self.arch_info, self.ir_emulator, self.ir_translator, self.disassembler)
```

After construction, `_load()` calls `self.emulator.load_binary(self.binary)` to populate memory from the binary file.

`BARF.emulate()` wraps `Emulator.emulate()` with a context dict interface, loading register and memory values from `context['registers']` and `context['memory']`, then returning the post-execution register state:

[barf/barf.py:382-430]()

**BARF.emulate() parameter mapping:**

| `BARF.emulate()` parameter | How it maps to `Emulator` |
|---|---|
| `context['registers']` | Written directly into `ir_emulator.registers` |
| `context['memory']` | Written via `ir_emulator.memory.write(addr, 4, val)` |
| `hooks` | Passed through to `Emulator.emulate()` |
| `max_instrs` | Passed through |
| `print_asm` | Passed through |

Sources: [barf/barf.py:92-103](), [barf/barf.py:200-200](), [barf/barf.py:382-430]()

---

## Example: Emulating a Binary with Hooks

The script [examples/misc/emulate_binary.py]() demonstrates a complete workflow: loading a binary, setting up a calling convention, hooking `atoi` and `printf`, and calling `BARF.emulate()`.

**Workflow:**

```mermaid
flowchart LR
    A["BARF(binary_path)"] --> B["barf.emulator loaded"]
    B --> C["setup_emulator()"]
    C --> D["instantiate calling convention\n(X86SystemV / X86_64SystemV / ArmSystemV)"]
    D --> E["set registers[sp], set argc/argv\nvia cc.parameters"]
    E --> F["build hooks dict\n{addr: (fn, state, True, 0)}"]
    F --> G["barf.emulate(context, start, end, hooks)"]
    G --> H["atoi_hook / printf_hook called\nread params via cc.parameters\nwrite result to cc.return_value"]
```

The hook state dict carries a `cc` key holding the calling convention object. The hook functions read parameters and write return values through it:

[examples/misc/emulate_binary.py:57-91]()

**Hook tuple fields used in the example:**

```python
hooks = {
    atoi_addr:  (atoi_hook,  state, True, 0),
    printf_addr: (printf_hook, state, True, 0),
}
```

`True` for `skip` causes `Emulator.emulate()` to pop the return address from the stack (x86) or read `r14` (ARM) after the hook runs, effectively simulating the function call and return without executing the actual library code.

Sources: [examples/misc/emulate_binary.py:126-196](), [examples/misc/emulate_binary.py:57-91]()

---

## Usage in the BARFreplay Tool

The `AsmReplayAnalyzer` class in [barf/tools/replay/replay.py:54-158]() uses `Emulator.execute()` directly (not `emulate()`) to replay a recorded execution trace instruction-by-instruction. Before each instruction, it calls `set_registers()` and `set_memory()` from the trace data. After execution, it compares the resulting register state to the trace's expected next state.

`Syscall` and `InstructionNotImplemented` exceptions are caught to handle instructions that cannot be emulated, with the option to either abort or resynchronize from trace state at the next instruction.

Sources: [barf/tools/replay/replay.py:78-155]()

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/analysis/codeanalyzer/codeanalyzer.py](barf/analysis/codeanalyzer/codeanalyzer.py)
- [barf/analysis/symbolic/emulator.py](barf/analysis/symbolic/emulator.py)
- [barf/core/binary.py](barf/core/binary.py)
- [barf/core/reil/emulator/cpu.py](barf/core/reil/emulator/cpu.py)
- [barf/core/reil/emulator/emulator.py](barf/core/reil/emulator/emulator.py)
- [barf/core/reil/emulator/memory.py](barf/core/reil/emulator/memory.py)
- [barf/core/reil/emulator/tainter.py](barf/core/reil/emulator/tainter.py)
- [barf/core/smt/smtfunction.py](barf/core/smt/smtfunction.py)
- [barf/core/smt/smtsolver.py](barf/core/smt/smtsolver.py)
- [barf/core/smt/smtsymbol.py](barf/core/smt/smtsymbol.py)
- [barf/core/smt/smttranslator.py](barf/core/smt/smttranslator.py)
- [examples/flareon-2015/2/solve.py](examples/flareon-2015/2/solve.py)
- [examples/kaos-toy-project/README.md](examples/kaos-toy-project/README.md)
- [examples/kaos-toy-project/bin/toyproject.exe](examples/kaos-toy-project/bin/toyproject.exe)
- [examples/kaos-toy-project/solve.py](examples/kaos-toy-project/solve.py)
- [tests/analysis/symbolic/test_emulator.py](tests/analysis/symbolic/test_emulator.py)
- [tests/core/reil/emulator/test_cpu.py](tests/core/reil/emulator/test_cpu.py)
- [tests/core/smt/test_smtfunction.py](tests/core/smt/test_smtfunction.py)
- [tests/core/smt/test_smtsolver.py](tests/core/smt/test_smtsolver.py)
- [tests/core/smt/test_smtsymbol.py](tests/core/smt/test_smtsymbol.py)
- [tests/core/smt/test_smttranslator.py](tests/core/smt/test_smttranslator.py)

</details>



This page covers BARF's symbolic execution engine, implemented in `barf/analysis/symbolic/emulator.py`. It documents the `ReilSymbolicEmulator`, `State`, and `SymExecResult` classes, and explains how to use them to perform path exploration and constraint solving over REIL code.

For documentation on the concrete REIL execution engine, see [6.1](). For the SMT subsystem that this engine builds on, see [5.2](). For the native-code emulator bridge, see [6.2]().

---

## Overview

The symbolic emulator executes REIL instructions with a mix of concrete and symbolic values. At conditional branches, it forks execution: both the taken and not-taken paths are checked for satisfiability using a Z3 SMT solver and, if feasible, enqueued for further exploration. This produces a set of feasible execution traces, each of which can then be queried to recover concrete input values that drive execution along that path.

The primary use cases are:

- **Finding a target address**: given a `find` address and a list of `avoid` addresses, explore all feasible paths and return traces that reach `find`.
- **Finding a final state**: given a set of final-state constraints (register and memory values), find traces where those constraints are satisfiable.

---

## Core Classes

### `State`

**File:** [barf/analysis/symbolic/emulator.py:168-231]()

`State` collects the constraints that describe either the initial or final execution state passed to the emulator. It stores three collections: concrete register values, concrete memory byte values, and symbolic SMT constraints.

| Method | Description |
|---|---|
| `write_register(register, value)` | Bind a register to a concrete integer value |
| `read_register(register)` | Return the previously written concrete value, or `None` |
| `write_memory(address, size, value)` | Write `size` bytes of a concrete value at `address` |
| `read_memory(address, size)` | Read back the concrete byte at `address` (size must be 1) |
| `query_register(register)` | Return an SMT `BitVec` expression for the register |
| `query_memory(address, size)` | Return an SMT `BitVec` expression for a memory location |
| `add_constraint(constraint)` | Add an SMT `Bool` constraint (e.g. `value.uge(0x21)`) |
| `get_registers()` | Return a copy of the concrete register dictionary |
| `get_memory()` | Return a copy of the concrete memory dictionary |
| `get_constraints()` | Return a copy of the constraint list |

`query_register` and `query_memory` produce SMT symbol expressions that can be passed directly to `add_constraint`. This is how you express symbolic variables with bounds — for example, constraining each byte of a password to be a printable ASCII character:

```python
value = initial_state.query_memory(password_addr + i, 1)
initial_state.add_constraint(value.uge(0x21))
initial_state.add_constraint(value.ule(0x7e))
```

See [tests/analysis/symbolic/test_emulator.py:70-81]() for this pattern in a test case.

---

### `ReilSymbolicEmulator`

**File:** [barf/analysis/symbolic/emulator.py:234-end]()

The main engine. Takes an `ArchitectureInformation` object at construction and wires together a `ReilMemoryEx`, `ReilCpu`, `ReilEmulator`, `ReilEmulatorTainter`, `Z3Solver`, `SmtTranslator`, and `CodeAnalyzer`.

#### Construction

```python
sym_exec = ReilSymbolicEmulator(arch_info)
```

#### `find_address`

```python
paths = sym_exec.find_address(
    container,
    start=0x401084,
    end=0x4010de,
    find=0x4010d5,
    avoid=[0x4010d7],
    initial_state=initial_state
)
```

Returns a list of traces (each a list of `(ReilInstruction, branch_taken)` pairs) that reach the `find` address without passing through any `avoid` address.

#### `find_state`

```python
paths = sym_exec.find_state(
    container,
    start=0x4010ec,
    end=0x40111d,
    initial_state=initial_state,
    final_state=final_state
)
```

Returns traces where, after processing, the combined initial + trace + final constraints are satisfiable.

**Parameter summary:**

| Parameter | Type | Description |
|---|---|---|
| `container` | `ReilContainer` | REIL code to execute |
| `start` | `int` (native address) | First instruction to execute |
| `end` | `int` (native address) | Stop when this address is reached |
| `find` | `int` (native address) | Target address (for `find_address` only) |
| `avoid` | `list[int]` | Addresses that must not be reached |
| `initial_state` | `State` | Initial register/memory/constraint setup |
| `final_state` | `State` | Required final register/memory values (for `find_state` only) |

---

### `SymExecResult`

**File:** [barf/analysis/symbolic/emulator.py:71-165]()

Wraps a single trace returned by `find_address` or `find_state` and allows querying for concrete values. It constructs a fresh `Z3Solver` + `SmtTranslator` + `CodeAnalyzer`, loads the initial state constraints, replays the entire trace as SMT formulas (encoding branch directions as constraints), applies any final state constraints, and asserts satisfiability.

| Method | Description |
|---|---|
| `query_register(register)` | Ask the solver for the initial value of a register |
| `query_memory(address, size)` | Ask the solver for the initial byte value at `address` |

```python
se_res = SymExecResult(arch_info, initial_state, paths[0], final_state)
value = se_res.query_memory(password_addr + i, 1)
```

Both query methods operate in `"pre"` mode (querying initial, not post-execution, values), which is the correct mode for recovering inputs.

---

### `ReilContainerBuilder`

**File:** `barf/utils/reil.py` (referenced in examples)

Translates native binary functions into a `ReilContainer` suitable for the symbolic emulator. Takes a `BinaryFile` and a list of `(name, start_addr, end_addr)` tuples.

```python
reil_container = ReilContainerBuilder(binary).build([
    ("check_serial", 0x0804841d, 0x08048452)
])
```

See [3.3]() for `ReilContainer` internals.

---

## System Architecture

**Diagram: Module relationships during symbolic execution**

```mermaid
flowchart TD
    BinaryFile["BinaryFile"] --> ReilContainerBuilder["ReilContainerBuilder"]
    ReilContainerBuilder --> ReilContainer["ReilContainer"]
    ArchInfo["X86ArchitectureInformation"] --> ReilSymbolicEmulator["ReilSymbolicEmulator"]
    ReilContainer --> ReilSymbolicEmulator
    State_init["State (initial)"] --> ReilSymbolicEmulator
    State_final["State (final)"] --> ReilSymbolicEmulator
    ReilSymbolicEmulator --> find_address["find_address()"]
    ReilSymbolicEmulator --> find_state["find_state()"]
    find_address --> traces["list of traces"]
    find_state --> traces
    traces --> SymExecResult["SymExecResult"]
    State_init --> SymExecResult
    State_final --> SymExecResult
    SymExecResult --> query_register["query_register()"]
    SymExecResult --> query_memory["query_memory()"]
```

Sources: [barf/analysis/symbolic/emulator.py:234-306](), [examples/kaos-toy-project/solve.py:66-157](), [examples/flareon-2015/2/solve.py:38-108]()

---

## Path Exploration Internals

**Diagram: Branch processing and the execution_state queue**

```mermaid
flowchart TD
    start["Start at ip"] --> fetch["container.fetch(ip)"]
    fetch --> is_jcc{"instr.mnemonic == JCC?"}
    is_jcc -- "No" --> execute_concrete["ReilCpu.execute(instr)\nappend (instr, None) to trace"]
    execute_concrete --> advance["ip = next_addr"]
    advance --> fetch
    is_jcc -- "Yes, conditional (oprnd0 is register)" --> process_cond["__process_branch_cond()"]
    process_cond --> check_taken["Check TAKEN path satisfiability\n__process_branch_direct(taken=True)"]
    process_cond --> check_not_taken["Check NOT TAKEN path satisfiability\n__process_branch_direct(taken=False)"]
    check_taken -- "sat" --> enqueue_taken["execution_state.put(taken_addr, trace, regs, mem)"]
    check_not_taken -- "sat" --> enqueue_not_taken["execution_state.put(not_taken_addr, trace, regs, mem)"]
    check_taken -- "unsat" --> discard1["Discard"]
    check_not_taken -- "unsat" --> discard2["Discard"]
    is_jcc -- "Yes, unconditional (oprnd0 is immediate)" --> process_uncond["__process_branch_uncond()"]
    process_uncond --> follow["Follow branch, ip = target"]
    follow --> fetch
    enqueue_taken --> check_termination{"ip is None?"}
    enqueue_not_taken --> check_termination
    check_termination -- "Yes" --> pop_queue["execution_state.get()"]
    pop_queue -- "Non-empty" --> restore_state["Restore cpu.registers, cpu.memory"]
    restore_state --> fetch
    pop_queue -- "Empty" --> done["Return trace_final"]
```

Sources: [barf/analysis/symbolic/emulator.py:324-433](), [barf/analysis/symbolic/emulator.py:563-680]()

Each enqueued entry is a tuple of `(target_addr, trace_current, registers, memory)`, where `registers` and `memory` are deep copies of the CPU state at the point of the fork. When popped, the CPU is restored to that state before continuing execution.

Satisfiability is checked by:
1. Resetting the solver (`__reset_solver`)
2. Adding the initial state constraints (`__set_initial_state`)
3. Translating the current trace instructions to SMT and adding them (`__add_trace_to_solver`)
4. Calling `code_analyzer.check()`

This is done for *each branch direction before enqueuing*, which prunes infeasible paths early.

---

## How `SymExecResult` Replays a Trace

**Diagram: SymExecResult internal solver setup**

```mermaid
sequenceDiagram
    participant User
    participant SymExecResult
    participant CodeAnalyzer
    participant Z3Solver

    User->>SymExecResult: "SymExecResult(arch, initial_state, path, final_state)"
    SymExecResult->>Z3Solver: "Z3Solver()"
    SymExecResult->>CodeAnalyzer: "CodeAnalyzer(solver, translator, arch)"
    SymExecResult->>CodeAnalyzer: "__set_initial_state(initial_state)"
    Note over CodeAnalyzer,Z3Solver: "Assert register == val for each concrete register"
    Note over CodeAnalyzer,Z3Solver: "Assert mem[addr] == val for each concrete memory byte"
    Note over CodeAnalyzer,Z3Solver: "Assert user constraints (e.g. value.uge(0x21))"
    SymExecResult->>CodeAnalyzer: "__add_trace_to_solver(path)"
    Note over CodeAnalyzer,Z3Solver: "For each (instr, branch_taken) in path:"
    Note over CodeAnalyzer,Z3Solver: "  If JCC with register: assert branch direction"
    Note over CodeAnalyzer,Z3Solver: "  Else: translate and assert REIL formula"
    SymExecResult->>CodeAnalyzer: "__set_final_state(final_state)"
    SymExecResult->>CodeAnalyzer: "check() → assert == 'sat'"
    User->>SymExecResult: "query_memory(addr, size)"
    SymExecResult->>CodeAnalyzer: "get_memory_expr(addr, size, mode='pre')"
    SymExecResult->>CodeAnalyzer: "get_expr_value(smt_expr)"
    CodeAnalyzer->>Z3Solver: "get_value(smt_expr)"
    Z3Solver-->>User: "concrete integer value"
```

Sources: [barf/analysis/symbolic/emulator.py:71-165]()

For JCC instructions in the trace, the branch direction (`branch_taken`) is encoded as:
- Taken: `oprnd_expr != 0x0`
- Not taken: `oprnd_expr == 0x0`

This reconstructs the exact path constraint that was feasible during exploration.

---

## Limitations

- **Indirect jumps are not supported.** If a `JCC` instruction uses a register as the target operand (e.g. `JCC 0x1, empty, reg`), `__process_branch_uncond` and `__process_branch_cond` both raise `Exception("Indirect jump not supported yet.")`. See [barf/analysis/symbolic/emulator.py:373]() and [barf/analysis/symbolic/emulator.py:388]().
- **`UNKN` and `UNDEF` REIL mnemonics** are not translatable by `SmtTranslator` and will raise an exception if encountered in a trace.
- The path exploration is a **BFS over the work-list** (`Queue`), not depth-first. All satisfiable branches at every conditional are explored, which can be expensive on code with many branches.

---

## Worked Example: Flareon 2015 Challenge 2

**File:** [examples/flareon-2015/2/solve.py]()

This example uses `find_address` to find the path that reaches the "success" branch of a serial checker function.

```
binary = BinaryFile("bin/very_success")
arch_info = X86ArchitectureInformation(binary.architecture_mode)

functions = [("sub_401084", 0x00401084, 0x004010de)]
reil_container = ReilContainerBuilder(binary).build(functions)

initial_state = State(arch_info, mode="initial")
initial_state.write_register("esp", 0xffffceec)
initial_state.write_memory(esp + 0xc, 4, user_password_len)
initial_state.write_memory(esp + 0x8, 4, user_password_addr)
# ... (reference key bytes written from binary)

sym_exec = ReilSymbolicEmulator(arch_info)

paths = sym_exec.find_address(
    reil_container,
    start=0x00401084, end=0x004010de,
    find=0x004010d5, avoid=[0x004010d7],
    initial_state=initial_state
)

se_res = SymExecResult(arch_info, initial_state, paths[0], State(arch_info))

for i in range(user_password_len):
    user_password.append(se_res.query_memory(user_password_addr + i, 1))
```

The password bytes were left uninitialized in the state (no `write_memory` call for them), making them free symbolic variables. The solver finds values that satisfy the path constraint reaching `find=0x004010d5`.

---

## Worked Example: Kaos Toy Project

**File:** [examples/kaos-toy-project/solve.py]()

This example uses `find_state` to match both an input and an output buffer.

```
initial_state = State(arch_info, mode="initial")
initial_state.write_register("esp", esp)
# ... (known input array written to memory)
# Parameters (x, y) left symbolic — not written to memory

final_state = State(arch_info, mode="final")
for i in range(32):
    final_state.write_memory(out_array_addr + i, 1, out_array_expected[i])

paths = sym_exec.find_state(
    reil_container,
    start=0x004010ec, end=0x0040111d,
    initial_state=initial_state,
    final_state=final_state
)

se_res = SymExecResult(arch_info, initial_state, paths[0], final_state)
x_val = se_res.query_memory(esp + 0x4, 4)
y_val = se_res.query_memory(esp + 0x8, 4)
```

`find_state` checks after each conditional branch whether the combined path + output constraint system is satisfiable. When it is, the trace is recorded and queried.

---

## Class Dependency Map

```mermaid
classDiagram
    class ReilSymbolicEmulator {
        +find_address(container, start, end, find, avoid, initial_state)
        +find_state(container, start, end, avoid, initial_state, final_state)
        -__process_instr(instr, avoid, next_addr, ...)
        -__process_branch_cond(...)
        -__process_branch_uncond(...)
        -__process_branch_direct(...)
        -__fa_process_container(...)
        -__fs_process_container(...)
        -execution_state: Queue
    }
    class State {
        +write_register(register, value)
        +write_memory(address, size, value)
        +query_register(register)
        +query_memory(address, size)
        +add_constraint(constraint)
        -_registers: dict
        -_memory: dict
        -_constraints: list
    }
    class SymExecResult {
        +query_register(register)
        +query_memory(address, size)
        -__setup_solver()
        -__set_initial_state(state)
        -__add_trace_to_solver(trace)
        -__set_final_state(state)
    }
    class CodeAnalyzer {
        +add_instruction(reil_instruction)
        +add_constraint(constraint)
        +check()
        +get_expr_value(expr)
        +get_register_expr(register, mode)
        +get_memory_expr(address, size, mode)
    }
    class ReilCpu {
        +execute(instr)
        +registers: dict
        +memory: ReilMemoryEx
    }
    class Z3Solver {
        +add(constraint)
        +check()
        +get_value(expr)
        +reset()
    }
    class ReilContainerBuilder {
        +build(functions)
    }

    ReilSymbolicEmulator --> ReilCpu : "executes instructions concretely"
    ReilSymbolicEmulator --> CodeAnalyzer : "checks path satisfiability"
    ReilSymbolicEmulator --> State : "reads initial state"
    SymExecResult --> CodeAnalyzer : "replays trace for querying"
    SymExecResult --> State : "reads initial/final constraints"
    CodeAnalyzer --> Z3Solver : "sends SMT assertions"
    ReilContainerBuilder --> ReilSymbolicEmulator : "provides ReilContainer"
```

Sources: [barf/analysis/symbolic/emulator.py:234-280](), [barf/analysis/symbolic/emulator.py:71-165](), [barf/analysis/symbolic/emulator.py:168-231](), [barf/analysis/codeanalyzer/codeanalyzer.py:38-149]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [setup.py](setup.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)

</details>



This page describes the four command-line tools bundled with the BARF project, their installation mechanism, and the common patterns they share. Each tool is a standalone script that builds on the BARF Python API to expose a specific analysis capability without requiring users to write code.

For details on the underlying systems these tools invoke, see:
- CFG and call graph analysis: [Control Flow and Call Graph Analysis](#5.1)
- Gadget analysis: [Gadget Analysis](#5.3)
- Native code emulation: [Native Code Emulator](#6.2)

---

## Installation

All four tools are registered as `console_scripts` entry points in [setup.py:41-48](). After running `pip install` or `python setup.py install`, the following commands become available on `$PATH`:

| Command | Entry Point |
|---|---|
| `BARFcfg` | `barf.tools.cfg.cfg:main` |
| `BARFcg` | `barf.tools.cg.cg:main` |
| `BARFgadgets` | `barf.tools.gadgets.gadgets:main` |
| `BARFreplay` | `barf.tools.replay.replay:main` |

**Tool-to-source mapping diagram:**

```mermaid
graph LR
  BARFcfg["BARFcfg"]-->cfg_main["barf/tools/cfg/cfg.py :: main()"]
  BARFcg["BARFcg"]-->cg_main["barf/tools/cg/cg.py :: main()"]
  BARFgadgets["BARFgadgets"]-->gadgets_main["barf/tools/gadgets/gadgets.py :: main()"]
  BARFreplay["BARFreplay"]-->replay_main["barf/tools/replay/replay.py :: main()"]
```

Sources: [setup.py:41-48]()

---

## Shared Structure

Each tool follows the same structural pattern:

**Execution flow diagram:**

```mermaid
flowchart TD
  A["argparse / init_parser()"] --> B["Open binary via BARF(filename)"]
  B --> C["Load symbols"]
  C --> D["Run analysis"]
  D --> E["Write output files or stdout"]
```

All tools use `argparse` for argument parsing (typically via an `init_parser()` function), instantiate the `BARF` class to open the target binary, and write results to disk or stdout.

Sources: [barf/tools/cfg/cfg.py:84-151](), [barf/tools/gadgets/gadgets.py:1-100]()

---

## BARFcfg

`BARFcfg` recovers the control-flow graph (CFG) of one or more functions in a binary and writes the results to files. The entry point is `main()` in [barf/tools/cfg/cfg.py:154-214]().

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `-s / --symbol-file` | — | Load symbol names from a file |
| `-f / --format` | `dot` | Output format: `txt`, `pdf`, `png`, `dot`, `svg` |
| `-t / --time` | off | Print wall-clock process time |
| `-d / --output-dir` | `.` | Directory for output files |
| `-b / --brief` | off | Omit per-instruction listing in `txt` output |
| `--show-reil` | off | Include REIL translation in output |
| `--immediate-format` | `hex` | Display immediates as `hex` or `dec` |
| `-a / --recover-all` | on | Recover all functions (default if neither `-a` nor `-r` is given) |
| `-r / --recover` | — | Comma-separated hex addresses of specific functions |

`-a` and `-r` are mutually exclusive.

### Output

For graphical formats (`pdf`, `png`, `dot`, `svg`), the tool calls `save_cfg_graph()` [barf/tools/cfg/cfg.py:41-46](), which delegates to `cfg.save()` on the `ControlFlowGraph` object. One file is written per recovered function.

For text format, the tool calls `save_cfg_text()` [barf/tools/cfg/cfg.py:49-68](), which writes a `.txt` file per function listing each basic block address range, its branch targets, and optionally its instructions and REIL translations.

### Internal call flow

```mermaid
flowchart TD
  main["main()"] --> parser["init_parser()"]
  main --> barf_open["BARF(filename)"]
  main --> sym["load_symbols() / load_symbols_from_file()"]
  main --> recover["recover_cfg_all() or recover_cfg_some()"]
  recover --> save["save_cfgs()"]
  save --> graph["save_cfg_graph() → cfg.save()"]
  save --> text["save_cfg_text()"]
```

Sources: [barf/tools/cfg/cfg.py:41-214]()

---

## BARFcg

`BARFcg` recovers the call graph of a binary. Its entry point is `main()` in `barf/tools/cg/cg.py`.

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `-s / --symbol-file` | — | Load symbol names from a file |
| `-f / --format` | — | Output format: `pdf`, `png`, `dot` |
| `-t / --time` | off | Print wall-clock process time |
| `-a / --recover-all` | — | Recover all functions |
| `-r / --recover` | — | Comma-separated hex addresses |

Note: `BARFcg` does not support the `txt` or `svg` formats that `BARFcfg` supports.

### Output

One graph file is produced representing the entire program's call graph. The `CallGraph` class (`barf/analysis/graphs/callgraph.py`) builds and renders the graph via its `save()` method.

Sources: [README.md:289-312](), [barf/analysis/graphs/callgraph.py:61-64]()

---

## BARFgadgets

`BARFgadgets` searches for ROP gadgets in a binary and optionally classifies and verifies them. The entry point is `main()` in [barf/tools/gadgets/gadgets.py]().

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `--bdepth BDEPTH` | 20 | Maximum gadget depth in bytes |
| `--idepth IDEPTH` | 2 | Maximum gadget depth in instructions |
| `-u / --unique` | off | Remove duplicate gadgets across all steps |
| `-c / --classify` | off | Run gadget classification (emulation-based) |
| `-v / --verify` | off | Run gadget verification (implies `-c`; SMT-based) |
| `-o / --output` | stdout | Save output to a file |
| `-t / --time` | off | Print time for each processing step |
| `--sort {addr,depth}` | `addr` | Sort output by address or instruction count |
| `--color` | off | Emit ANSI color codes in terminal output |
| `--show-binary` | off | Print raw bytes alongside each gadget |
| `--show-classification` | off | Print semantic classification for each gadget |
| `--show-invalid` | off | Include gadgets that failed verification |
| `--summary SUMMARY` | — | Write a summary report to a file |
| `-r {8,16,32,64}` | — | Filter verified gadgets by register operand size |

### Processing pipeline

```mermaid
flowchart LR
  binary["Binary file"] --> find["GadgetFinder.find()"]
  find --> raw["RawGadget list"]
  raw -->|"-u"| dedup["filter_duplicates()"]
  raw --> classify["GadgetClassifier.classify()"]
  classify --> typed["TypedGadget list"]
  typed --> verify["GadgetVerifier.verify()"]
  verify --> output["print_gadgets_raw() / print_gadgets_typed()"]
```

- **Find**: `GadgetFinder` (`barf/analysis/gadgets/finder.py`) scans the binary for `ret`-, `jmp`-, and `call`-ended sequences.
- **Classify**: `GadgetClassifier` (`barf/analysis/gadgets/classifier.py`) uses the REIL emulator to determine gadget semantics.
- **Verify**: `GadgetVerifier` (`barf/analysis/gadgets/verifier.py`) uses an SMT solver to confirm each classification.

### Output formatting

Two print helpers exist in [barf/tools/gadgets/gadgets.py]():

| Function | Used when |
|---|---|
| `print_gadgets_raw()` | `-u` only (no classification) |
| `print_gadgets_typed()` | `-c` or `-v` |

`print_gadgets_raw()` accepts a `sort_mode` of `addr` or `depth` and dispatches to `sort_gadgets_by_address()` or `sort_gadgets_by_depth()`. `print_gadgets_typed()` groups gadgets by `GadgetType` using `sort_gadgets_by_type()`.

Sources: [barf/tools/gadgets/gadgets.py:41-200](), [README.md:198-250]()

---

## BARFreplay

`BARFreplay` replays recorded x86 execution traces through the BARF emulator. The entry point is `main()` in `barf/tools/replay/replay.py`. The tool was added in v0.6.0 along with the `x86.trace` module.

It uses the `Emulator` class (see [Native Code Emulator](#6.2)) and the `AsmReplayAnalyzer` class defined in the replay module to feed a pre-recorded sequence of instruction contexts into the REIL emulator and observe the results.

Sources: [CHANGELOG.md:26-27](), [barf/tools/replay/__init__.py](), [setup.py:47]()

---

## Dependency Map

The following diagram shows which BARF library components each tool depends on:

```mermaid
graph TD
  BARFcfg["BARFcfg"] --> BARF_class["BARF (barf/barf.py)"]
  BARFcg["BARFcg"] --> BARF_class
  BARFgadgets["BARFgadgets"] --> BARF_class
  BARFreplay["BARFreplay"] --> Emulator_class["Emulator (barf/arch/emulator.py)"]

  BARF_class --> CFGRecoverer["CFGRecoverer"]
  BARF_class --> CallGraph["CallGraph"]
  BARF_class --> GadgetFinder["GadgetFinder"]
  BARF_class --> GadgetClassifier["GadgetClassifier"]
  BARF_class --> GadgetVerifier["GadgetVerifier"]

  BARFcfg --> ControlFlowGraph["ControlFlowGraph.save()"]
  BARFcg --> CallGraph_save["CallGraph.save()"]
  BARFgadgets --> print_gadgets_raw["print_gadgets_raw()"]
  BARFgadgets --> print_gadgets_typed["print_gadgets_typed()"]
```

Sources: [setup.py:41-48](), [barf/tools/cfg/cfg.py:33-38](), [barf/tools/gadgets/gadgets.py:37-38]()

---

# Page: BARFcfg and BARFcg

# BARFcfg and BARFcg

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [setup.py](setup.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)

</details>



This page documents the two graph recovery CLI tools bundled with the BARF project: `BARFcfg` (control-flow graph recovery) and `BARFcg` (call graph recovery). Both tools are thin command-line wrappers over the analysis subsystems described in [Control Flow and Call Graph Analysis](#5.1). For details on the underlying `BARF` Python API used by these tools, see [BARF Class API](#2).

---

## Installation

Both tools are registered as console scripts via `setup.py` and become available system-wide after running `pip install` or `python setup.py install`.

| Tool | Entry Point |
|---|---|
| `BARFcfg` | `barf.tools.cfg.cfg:main` |
| `BARFcg` | `barf.tools.cg.cg:main` |

Sources: [setup.py:41-48]()

---

## BARFcfg

`BARFcfg` recovers the control-flow graph (CFG) of one or more functions in a binary and saves the results to files.

### Arguments

```
usage: BARFcfg [-h] [-s SYMBOL_FILE] [-f {txt,pdf,png,dot,svg}] [-t]
               [-d OUTPUT_DIR] [-b] [--show-reil]
               [--immediate-format {hex,dec}] [-a | -r RECOVER]
               filename
```

| Argument | Description |
|---|---|
| `filename` | Path to the binary file (ELF, PE, etc.) |
| `-s SYMBOL_FILE` | Load function symbols from an external file instead of the binary's own symbol table |
| `-f {txt,pdf,png,dot,svg}` | Output format (default: `dot`) |
| `-d OUTPUT_DIR` | Directory in which to write output files (default: `.`) |
| `-t` | Print the total processing time after completion |
| `-b` | Brief mode: omit per-instruction listings in `txt` output |
| `--show-reil` | Include the REIL translation of each instruction in the output |
| `--immediate-format {hex,dec}` | Format immediate values as hexadecimal or decimal (default: `hex`) |
| `-a` | Recover CFGs for **all** functions found in the binary |
| `-r ADDR[,ADDR...]` | Recover CFGs for the comma-separated list of function start addresses (hex) |

`-a` and `-r` are mutually exclusive. If neither is given, `-a` is assumed.

Sources: [barf/tools/cfg/cfg.py:84-151]()

### Output Formats

| Format | Behavior |
|---|---|
| `dot` | Writes a Graphviz `.dot` file per CFG |
| `pdf` / `png` / `svg` | Writes a rendered image via Graphviz (requires Graphviz to be installed) |
| `txt` | Writes a plain-text summary with basic block address ranges and (optionally) instructions |

For the graph formats, the renderer uses `CFGSimpleRendererEx`, which produces HTML-label nodes with syntax-highlighted assembly. The `txt` format is handled separately by `save_cfg_text`.

Sources: [barf/tools/cfg/cfg.py:41-82](), [barf/analysis/graphs/controlflowgraph.py:590-735]()

### Internal Data Flow

**BARFcfg execution flow diagram**

```mermaid
flowchart TD
    A["main()"] --> B["init_parser()"]
    B --> C["parse args"]
    C --> D["BARF(filename)"]
    D --> E{"symbol source"}
    E -->|"-s flag"| F["load_symbols_from_file()"]
    E -->|"no -s flag"| G["load_symbols(filename)"]
    F --> H["symbols_by_addr"]
    G --> H
    H --> I{"recover mode"}
    I -->|"-a"| J["recover_cfg_all(barf, symbols_by_addr)"]
    I -->|"-r"| K["recover_cfg_some(barf, addresses, symbols_by_addr)"]
    J --> L["cfgs list"]
    K --> L
    L --> M["save_cfgs()"]
    M --> N{"output_format"}
    N -->|"pdf/png/dot/svg"| O["save_cfg_graph()"]
    N -->|"txt"| P["save_cfg_text()"]
    O --> Q["cfg.save() via CFGSimpleRendererEx"]
    P --> R[".txt file"]
```

Sources: [barf/tools/cfg/cfg.py:154-218]()

### Key Functions

| Function | File | Role |
|---|---|---|
| `main()` | `barf/tools/cfg/cfg.py` | CLI entry point; orchestrates parsing, recovery, and saving |
| `init_parser()` | `barf/tools/cfg/cfg.py` | Builds the `argparse.ArgumentParser` |
| `save_cfgs()` | `barf/tools/cfg/cfg.py` | Dispatches each CFG to the appropriate serializer |
| `save_cfg_graph()` | `barf/tools/cfg/cfg.py` | Calls `cfg.save()` with format and REIL options |
| `save_cfg_text()` | `barf/tools/cfg/cfg.py` | Writes `.txt` files with basic block listings |
| `recover_cfg_all()` | `barf/tools/common.py` | Iterates all symbols and calls `barf.recover_cfg()` |
| `recover_cfg_some()` | `barf/tools/common.py` | Calls `barf.recover_cfg()` for a given list of addresses |

Sources: [barf/tools/cfg/cfg.py:41-82](), [barf/tools/cfg/cfg.py:154-218]()

### Output Directory

The tool creates a subdirectory named `<binary_filename>_cfg` under the specified output directory. Each CFG is saved as a separate file named after the function (e.g., `main.dot`).

Sources: [barf/tools/cfg/cfg.py:192-207]()

### Example Invocations

Recover all functions and write `.dot` files to the current directory:
```
BARFcfg ./mybinary
```

Recover all functions as PNG images into a specific directory:
```
BARFcfg -f png -d /tmp/out ./mybinary
```

Recover specific functions by address, show REIL translation, display immediates in decimal:
```
BARFcfg -r 0x08048400,0x0804850a --show-reil --immediate-format dec ./mybinary
```

Use an external symbol file and measure time:
```
BARFcfg -s symbols.txt -f pdf -t ./mybinary
```

---

## BARFcg

`BARFcg` recovers the call graph (CG) of a binary, showing which functions call which other functions.

### Arguments

```
usage: BARFcg [-h] [-s SYMBOL_FILE] [-f {pdf,png,dot}] [-t] [-a | -r RECOVER]
              filename
```

| Argument | Description |
|---|---|
| `filename` | Path to the binary file |
| `-s SYMBOL_FILE` | Load function symbols from an external file |
| `-f {pdf,png,dot}` | Output format (default varies; no `txt` or `svg` option) |
| `-t` | Print the total processing time |
| `-a` | Recover the full call graph |
| `-r ADDR[,ADDR...]` | Recover only the subgraph reachable from specific function addresses |

As with `BARFcfg`, `-a` and `-r` are mutually exclusive. Note that `BARFcg` does **not** support `txt` or `svg` output formats.

Sources: [README.md:287-312]()

### Output Formats Comparison

| Format | BARFcfg | BARFcg |
|---|---|---|
| `txt` | ✓ | ✗ |
| `dot` | ✓ | ✓ |
| `pdf` | ✓ | ✓ |
| `png` | ✓ | ✓ |
| `svg` | ✓ | ✗ |

Sources: [README.md:252-312](), [barf/tools/cfg/cfg.py:84-151]()

### Example Invocations

Recover the full call graph as a `.dot` file:
```
BARFcg ./mybinary
```

Recover the call graph as a PDF using an external symbol file:
```
BARFcg -s symbols.txt -f pdf ./mybinary
```

Recover the subgraph starting from a specific function:
```
BARFcg -r 0x08048540 -f png ./mybinary
```

---

## Shared Infrastructure

Both tools rely on a common module at `barf/tools/common.py` for shared operations. Both also use `barf.core.symbols.load_symbols` to extract function boundaries from the binary's own symbol table when no external symbol file is provided.

**Component relationship diagram**

```mermaid
flowchart LR
    BARFcfg["BARFcfg\nbarf/tools/cfg/cfg.py"] --> common["barf/tools/common.py\nrecover_cfg_all\nrecover_cfg_some\nload_symbols_from_file\ncreate_output_dir"]
    BARFcg["BARFcg\nbarf/tools/cg/cg.py"] --> common
    common --> BARF["BARF class\nbarf/barf.py\nrecover_cfg()\nrecover_cfg_all()"]
    BARF --> CFGRecoverer["CFGRecoverer\nbarf/analysis/graphs/controlflowgraph.py"]
    CFGRecoverer --> RecursiveDescent["RecursiveDescent"]
    CFGRecoverer --> LinearSweep["LinearSweep"]
    BARF --> ControlFlowGraph["ControlFlowGraph\n.save()"]
    ControlFlowGraph --> CFGSimpleRendererEx["CFGSimpleRendererEx\npydot rendering"]
    BARF --> CallGraph["CallGraph\nbarf/analysis/graphs/callgraph.py"]
```

Sources: [barf/tools/cfg/cfg.py:25-39](), [setup.py:41-48](), [barf/analysis/graphs/controlflowgraph.py:444-451](), [barf/analysis/graphs/controlflowgraph.py:590-735]()

---

# Page: BARFgadgets

# BARFgadgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [setup.py](setup.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)

</details>



BARFgadgets is a command-line tool for discovering, classifying, and verifying ROP (Return-Oriented Programming) gadgets in binary files. It is registered as a console script entry point at `barf/tools/gadgets/gadgets.py` and orchestrates the three analysis subsystems described in section [5.3](#5.3): `GadgetFinder`, `GadgetClassifier`, and `GadgetVerifier`.

This page covers the tool's command-line interface, its processing pipeline, and its output formats. For details on the underlying gadget analysis library classes, see [Gadget Analysis (5.3)](#5.3). For the SMT subsystem used during verification, see [SMT-based Code Analysis (5.2)](#5.2). For the REIL emulator used during classification, see [REIL Emulator (6.1)](#6.1).

---

## Overview

BARFgadgets operates in up to three sequential stages:

1. **Find** — Scan binary bytes for gadget-ending instructions and disassemble backwards to collect instruction sequences.
2. **Classify** — Emulate each gadget using the REIL IR and assign one of ten semantic types.
3. **Verify** — Use an SMT solver to formally confirm the classification assigned in stage 2.

Classification and verification are both optional and controlled by flags. The tool always performs the find stage.

**Processing pipeline diagram:**

```mermaid
flowchart LR
    binary["Binary File"]
    finder["GadgetFinder.find()"]
    raw["RawGadget list"]
    classifier["GadgetClassifier.classify()"]
    typed["TypedGadget list"]
    verifier["GadgetVerifier.verify()"]
    verified["Verified TypedGadgets"]
    output["Output (stdout / file)"]

    binary --> finder --> raw
    raw --> classifier --> typed
    typed --> verifier --> verified
    verified --> output
    raw --> output
    typed --> output
```

Sources: [barf/tools/gadgets/gadgets.py:326-517](), [barf/analysis/gadgets/__init__.py:1-34]()

---

## Installation

BARFgadgets is registered as a console script in `setup.py`:

```
"BARFgadgets = barf.tools.gadgets.gadgets:main"
```

After running `python setup.py install`, the `BARFgadgets` command becomes available on the system path.

Sources: [setup.py:41-48]()

---

## Command-Line Arguments

The argument parser is defined in `init_parser()` in [barf/tools/gadgets/gadgets.py:228-323]().

### Positional

| Argument | Description |
|---|---|
| `filename` | Path to the binary file to analyze |

### Depth Control

| Argument | Default | Description |
|---|---|---|
| `--bdepth BDEPTH` | 10 | Maximum number of bytes to look back from each gadget tail |
| `--idepth IDEPTH` | 2 | Maximum number of non-tail instructions to include per gadget |

Both arguments are forwarded directly to `GadgetFinder.find()` as `byte_depth` and `instrs_depth` parameters.

### Stage Selection

| Argument | Description |
|---|---|
| `-c`, `--classify` | Run the classification stage after finding |
| `-v`, `--verify` | Run verification (automatically enables classification) |

### Output and Filtering

| Argument | Description |
|---|---|
| `-u`, `--unique` | Deduplicate gadgets by instruction sequence string (applied at find stage and again at verify stage by semantic equality) |
| `-o OUTPUT`, `--output OUTPUT` | Write output to a file instead of stdout |
| `-t`, `--time` | Print elapsed time for each processing stage |
| `--sort {addr,depth}` | Sort raw gadget output by address or instruction count |
| `--color` | Highlight assembly syntax with ANSI escape codes using `pygments` |
| `--show-binary` | Include hex bytes of each gadget in raw output |
| `--show-classification` | Print the typed gadget table after classification |
| `--show-invalid` | Show gadgets that were classified but failed verification |
| `--summary SUMMARY` | Save a count summary to a separate file |
| `-r {8,16,32,64}` | Filter verified gadgets to those whose operands all match the given register size |

Sources: [barf/tools/gadgets/gadgets.py:228-323]()

---

## Processing Stages in Detail

### Stage 1: Find (`do_find`)

`do_find()` delegates to `barf.gadget_finder.find()`, passing `byte_depth` and `instrs_depth` from the parsed arguments. The search range spans `barf.binary.ea_start` to `barf.binary.ea_end`.

For x86 binaries, `GadgetFinder` scans for bytes matching known tail opcodes (`0xc3` RET, `0xc2` RET imm16, `0xeb` JMP rel8, `0xe9` JMP rel, `0xff` indirect JMP/CALL, `0xe8` CALL). For ARM, it uses regex patterns to find `bx reg`, `blx reg`, and `pop {,pc}` sequences.

From each tail, the finder works backwards byte-by-byte up to `byte_depth` bytes, disassembling each candidate start address and recursively extending up to `instrs_depth` instructions. Valid candidates are assembled into `RawGadget` objects.

**Finder internals diagram:**

```mermaid
flowchart TD
    scan["Scan bytes for tail opcodes"]
    disasm_tail["Disassemble tail instruction"]
    translate_tail["Translate to REIL, check JCC on register"]
    build["_build_from(addr, root, base, depth)"]
    stepback["step back 1..bdepth bytes"]
    try_disasm["Disassemble candidate start"]
    valid["_is_valid_ins: no JCC/UNDEF/UNKN"]
    add_child["add GadgetTreeNode child"]
    recurse["recurse depth-1"]
    assemble["_build_gadgets -> RawGadget list"]

    scan --> disasm_tail --> translate_tail --> build
    build --> stepback --> try_disasm --> valid --> add_child --> recurse
    add_child --> assemble
```

Sources: [barf/analysis/gadgets/finder.py:74-171](), [barf/analysis/gadgets/finder.py:245-336]()

---

### Stage 2: Classify (`do_classify`)

`do_classify()` iterates the `RawGadget` list and calls `barf.gadget_classifier.classify()` for each. `GadgetClassifier` runs 10 emulation iterations with randomized register values to determine the semantic type of each gadget. Each iteration:

1. Resets the `ReilEmulator` and initializes registers with distinct random values.
2. Executes the gadget's REIL instructions (excluding the tail instruction) using `execute_lite()`.
3. Examines the resulting register and memory state against each type's pattern-matching function.
4. Intersects results across iterations to confirm consistent behavior.

**Gadget types and their semantic patterns:**

| `GadgetType` | Pattern |
|---|---|
| `NoOperation` | No register, flag, or memory changes |
| `Jump` | (Not yet implemented) |
| `MoveRegister` | `dst_reg ← src_reg` |
| `LoadConstant` | `dst_reg ← constant` |
| `Arithmetic` | `dst_reg ← src1_reg OP src2_reg` (OP ∈ `+`, `-`, `&`, `^`, `\|`) |
| `LoadMemory` | `dst_reg ← mem[src_reg + offset]` |
| `StoreMemory` | `mem[dst_reg + offset] ← src_reg` |
| `ArithmeticLoad` | `dst_reg ← dst_reg OP mem[src_reg + offset]` |
| `ArithmeticStore` | `mem[dst_reg + offset] ← mem[dst_reg + offset] OP src_reg` |
| `Undefined` | Matches none of the above |

Each classified gadget is returned as a `TypedGadget` with `.type`, `.sources`, `.destination`, `.operation` (for arithmetic types), and `.modified_registers` attributes populated.

Sources: [barf/analysis/gadgets/classifier.py:50-121](), [barf/analysis/gadgets/classifier.py:540-607]()

---

### Stage 3: Verify (`do_verify`)

`do_verify()` iterates `TypedGadget` objects and calls `barf.gadget_verifier.verify()`. The verifier:

1. Adds all REIL instructions of the gadget (excluding the tail) to a `CodeAnalyzer` instance.
2. Generates SMT constraints appropriate for the gadget's classified type using the `_get_constrs_*` methods.
3. Adds those constraints and calls `analyzer.check()`.
4. Returns `True` if the solver returns `'unsat'` — meaning the constraints cannot be violated, confirming the classification.

The `--show-invalid` flag allows displaying gadgets that passed classification but failed SMT verification.

After verification, the `-r` flag filters gadgets whose operand sizes do not all match the requested bit width.

**Code entity map — three stages:**

```mermaid
flowchart LR
    main["main()"]
    do_find["do_find()"]
    do_classify["do_classify()"]
    do_verify["do_verify()"]

    GadgetFinder["GadgetFinder\nbarf/analysis/gadgets/finder.py"]
    GadgetClassifier["GadgetClassifier\nbarf/analysis/gadgets/classifier.py"]
    GadgetVerifier["GadgetVerifier\nbarf/analysis/gadgets/verifier.py"]

    ReilEmulator["ReilEmulator\nbarf/core/reil/emulator/emulator.py"]
    CodeAnalyzer["CodeAnalyzer\nbarf/analysis/codeanalyzer.py"]

    main --> do_find --> GadgetFinder
    main --> do_classify --> GadgetClassifier
    main --> do_verify --> GadgetVerifier

    GadgetClassifier --> ReilEmulator
    GadgetVerifier --> CodeAnalyzer
```

Sources: [barf/tools/gadgets/gadgets.py:326-417](), [barf/analysis/gadgets/verifier.py:97-118](), [barf/analysis/gadgets/classifier.py:540-607]()

---

## Deduplication

Duplicate removal applies at two points, both controlled by `-u`/`--unique`:

- **Find stage**: `filter_duplicates()` groups `RawGadget` objects by the joined string of their assembly instructions and keeps one representative per unique string.
- **Verify stage**: After verification, gadgets of the same type are compared for semantic equivalence using `TypedGadget.__eq__()`, and duplicates are discarded.

Sources: [barf/tools/gadgets/gadgets.py:41-51](), [barf/tools/gadgets/gadgets.py:391-417]()

---

## Output Formats

### Raw Gadgets (`print_gadgets_raw`)

Used for the find stage output and for any raw listing. Sorted by `addr` or `depth`. Each line format:

```
0x<address>: [<hex bytes> | ] <instr1> ; <instr2> ; ...
```

With `--show-binary`, the hex column is included between address and instructions.

### Typed Gadgets (`print_gadgets_typed`)

Used for classified and verified gadgets. Output is organized by `GadgetType` with a tabular layout:

```
# MoveRegister (3 gadgets)
---------------------------------------------------------
 Address   |       Operation        | Clobbered Registers | Instructions 
---------------------------------------------------------
 0x0804ab3 |  eax  <- ebx           |                     | mov eax, ebx ; ret 
```

Columns: address, semantic operation (`lhs <- rhs`), clobbered/modified registers, and raw assembly.

Sources: [barf/tools/gadgets/gadgets.py:95-225]()

---

## Timing

When `-t`/`--time` is passed, elapsed wall-clock time for each stage (find, classify, verify) is printed after the output. The timing is measured using `time.time()` around the respective `do_*` functions.

Sources: [barf/tools/gadgets/gadgets.py:420-510]()

---

## Example Invocations

**Find only, default depth:**
```
BARFgadgets ./target_binary
```

**Find with deeper search, classify, and display classification:**
```
BARFgadgets --bdepth 20 --idepth 4 -c --show-classification ./target_binary
```

**Full pipeline: find, classify, verify, filter to 32-bit operands, deduplicate, save output:**
```
BARFgadgets -v -u -r 32 -o gadgets.txt ./target_binary
```

**Show gadgets that failed verification:**
```
BARFgadgets -v --show-invalid ./target_binary
```

**Sort by instruction depth with ANSI color, print timing:**
```
BARFgadgets --sort depth --color -t ./target_binary
```

Sources: [README.md:214-248](), [barf/tools/gadgets/gadgets.py:420-510]()

---

## Relation to Gadget Analysis Library

The tool is a thin orchestration layer over three library classes. The `BARF` object exposes pre-constructed instances of each:

| Tool reference | `BARF` attribute | Library class |
|---|---|---|
| `barf.gadget_finder` | `gadget_finder` | `GadgetFinder` |
| `barf.gadget_classifier` | `gadget_classifier` | `GadgetClassifier` |
| `barf.gadget_verifier` | `gadget_verifier` | `GadgetVerifier` |

`barf.gadget_verifier` may be `None` if no SMT solver is installed; the tool checks for this before attempting the verify stage.

Sources: [barf/tools/gadgets/gadgets.py:454-477]()

---

# Page: BARFreplay

# BARFreplay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/arch/emulator.py](barf/arch/emulator.py)
- [barf/barf.py](barf/barf.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [barf/tools/replay/replay.py](barf/tools/replay/replay.py)
- [barf/utils/reil.py](barf/utils/reil.py)
- [setup.py](setup.py)
- [tests/arch/test_emulator.py](tests/arch/test_emulator.py)

</details>



BARFreplay is a command-line tool that replays a recorded x86 execution trace through BARF's REIL emulator and checks that the emulated register state after each instruction matches the state recorded in the trace. Its primary use is validating the correctness of x86-to-REIL instruction translation.

This page covers the `BARFreplay` tool specifically. For the underlying `Emulator` class it relies on, see [6.2](#6.2). For the REIL emulator that executes individual instructions, see [6.1](#6.1).

---

## Installation and Entry Point

BARFreplay is registered as a console script in [setup.py:41-48]():

```
BARFreplay = barf.tools.replay.replay:main
```

After `pip install` or `python setup.py install`, the `BARFreplay` command is available on the `PATH`.

**Sources:** [setup.py:41-48]()

---

## Command-Line Arguments

The argument parser is defined in `init_parser()` at [barf/tools/replay/replay.py:194-234]().

| Argument | Short | Type | Default | Description |
|---|---|---|---|---|
| `binary` | — | positional | — | Path to the x86 binary file |
| `trace` | — | positional | — | Path to the trace file |
| `--abort` | `-a` | flag | `False` | Abort execution on any error (mismatch or unimplemented instruction) |
| `--color` | `-c` | flag | `False` | Format disassembly output with ANSI color via Pygments |
| `--verbose` | `-v` | flag | `False` | Print each instruction as it is replayed |
| `--start-address` | `-s` | hex string | binary entry point | Address at which to begin trace replay |

**Sources:** [barf/tools/replay/replay.py:194-234]()

---

## Architecture Overview

The following diagram maps the major components and their relationships, using the actual code entity names:

**Component Diagram: BARFreplay Code Entities**

```mermaid
graph TD
    main["main()"] --> BinaryFile["BinaryFile"]
    main --> parse_trace["parse_trace()"]
    main --> AsmReplayAnalyzer["AsmReplayAnalyzer"]
    AsmReplayAnalyzer --> AsmTraceAnalyzer["AsmTraceAnalyzer (base)"]
    AsmReplayAnalyzer --> Emulator["Emulator"]
    Emulator --> X86Disassembler["X86Disassembler"]
    Emulator --> X86Translator["X86Translator"]
    Emulator --> ReilEmulator["ReilEmulator"]
    AsmReplayAnalyzer --> compare_contexts["compare_contexts()"]
    AsmReplayAnalyzer --> fix_flags["fix_flags()"]
    AsmReplayAnalyzer --> print_contexts["print_contexts()"]
    parse_trace --> X86Parser["X86Parser"]
```

**Sources:** [barf/tools/replay/replay.py:36-52](), [barf/tools/replay/replay.py:54-158]()

---

## `main()` Entrypoint

The `main()` function at [barf/tools/replay/replay.py:237-270]() follows this sequence:

1. Parses arguments using `init_parser()`.
2. Opens the binary with `BinaryFile(args.binary)`.
3. Validates that the binary architecture is `ARCH_X86` with mode `ARCH_X86_MODE_32` or `ARCH_X86_MODE_64`. Exits with an error for any other architecture.
4. Builds `X86ArchitectureInformation` from the detected mode.
5. Resolves the start address: uses `args.start_address` (parsed as hex) if provided, otherwise falls back to `binary.entry_point`.
6. Calls `parse_trace(args.trace, X86Parser(...), start_address=start_address)` to load the trace file.
7. Instantiates `AsmReplayAnalyzer` and calls `analyzer.run()`.

**Sources:** [barf/tools/replay/replay.py:237-270]()

---

## `AsmReplayAnalyzer` Class

`AsmReplayAnalyzer` is defined at [barf/tools/replay/replay.py:54-158]() and extends `AsmTraceAnalyzer` (from `barf.arch.x86.trace`). It implements the lifecycle hooks that `AsmTraceAnalyzer.run()` calls for each entry in the trace.

**Initialization** (`__init__`):
- Creates an `Emulator` wrapping a `ReilEmulator`, `X86Translator`, and `X86Disassembler`.
- Builds `_undefined_flags`: a dict mapping instruction mnemonics to lists of flags whose values are architecturally undefined after that instruction. See [barf/tools/replay/replay.py:66-73]().
- Sets `_set_regs = True` and `_next_addr = start_address`.

### Per-Instruction Lifecycle

**Execution lifecycle per trace entry**

```mermaid
sequenceDiagram
    participant run as "AsmTraceAnalyzer.run()"
    participant init as "initialize()"
    participant before as "before()"
    participant analyze as "analyze()"
    participant after as "after()"
    participant fin as "finalize()"
    participant emu as "Emulator"
    participant trace as "_trace"

    run->>init: "call once at start"
    init->>trace: "set_next_address(start_address)"
    loop "for each trace entry"
        run->>before: "call before()"
        before->>trace: "current() -> (asm_instr, _, reads, regs)"
        before->>emu: "set_registers(regs) if _set_regs"
        before->>emu: "set_memory(reads)"
        run->>analyze: "call analyze()"
        analyze->>trace: "current() -> (asm_instr, ...)"
        analyze->>emu: "execute(asm_instr)"
        run->>after: "call after()"
        after->>trace: "current() -> state_curr"
        after->>trace: "set_next_address(_next_addr)"
        after->>trace: "current() -> state_next"
        after->>emu: "compare_contexts(regs_curr, regs_next, ir_emulator.registers)"
    end
    run->>fin: "finalize()"
    fin->>trace: "close()"
```

**Sources:** [barf/tools/replay/replay.py:54-158]()

---

### `before()` — Pre-instruction Setup

[barf/tools/replay/replay.py:81-90]()

Reads the current trace entry via `self._trace.current()`, which returns a 4-tuple `(asm_instr, _, reads, regs)`:
- `regs`: register values before the instruction executes.
- `reads`: memory reads the instruction will perform.

If `_set_regs` is `True` (initial state, after a syscall, or after an error), `set_registers(regs)` loads the trace's register state into the emulator. Memory reads are always initialized via `set_memory(reads)`.

---

### `analyze()` — Instruction Execution

[barf/tools/replay/replay.py:92-111]()

Calls `self._emulator.execute(asm_instr)`, which translates the assembly instruction to REIL and runs it through `ReilEmulator`. Three outcomes are handled:

| Exception | Behavior |
|---|---|
| `barf.arch.emulator.Syscall` | Sets `_next_addr = None`, `_set_regs = True` (re-sync on next entry) |
| `barf.arch.emulator.InstructionNotImplemented` | Prints message; if `--abort` exits, otherwise advances past the instruction and re-syncs |
| *(no exception)* | Stores returned next address in `_next_addr`, clears `_set_regs` |

---

### `after()` — Context Comparison

[barf/tools/replay/replay.py:112-155]()

Advances the trace cursor to the next instruction and compares register states:

1. Retrieves `regs_next` from the trace (the register values the real CPU had after the instruction).
2. If the instruction mnemonic is in `_undefined_flags`, calls `fix_flags()` to mask out the undefined flag bits before comparing. This prevents false mismatches for instructions like `div`, `bsf`, `shl`, and `shr`.
3. Calls `compare_contexts(regs_curr, regs_next, self._emulator.ir_emulator.registers)`.
4. On mismatch: prints a diff via `print_contexts(...)`. If `--abort` is set, exits; otherwise sets `_set_regs = True` to re-sync on the next instruction.

---

### Undefined Flags Table

Defined at [barf/tools/replay/replay.py:66-73]():

| Mnemonic | Undefined Flags |
|---|---|
| `bsf` | `cf`, `of`, `sf`, `af`, `pf` |
| `bt` | `pf` |
| `div` | `cf`, `of`, `sf`, `zf`, `af`, `pf` |
| `imul` | `pf` |
| `shl` | `of` |
| `shr` | `of` |

---

## Trace Loading

Traces are loaded by `parse_trace()` from `barf.arch.x86.trace`, called at [barf/tools/replay/replay.py:264-265](). It takes the trace file path, an `X86Parser` instance, and an optional `start_address`. It returns a trace object with the following interface used by `AsmReplayAnalyzer`:

| Method | Purpose |
|---|---|
| `set_next_address(addr)` | Move the cursor to the trace entry for the given address |
| `current()` | Return `(asm_instr, _, reads, regs)` for the current entry |
| `close()` | Release the trace file |

**Sources:** [barf/tools/replay/replay.py:264-265](), [barf/tools/replay/replay.py:78-158]()

---

## Data Flow Summary

**Data flow through BARFreplay**

```mermaid
flowchart LR
    TF["trace file"] --> parse_trace["parse_trace()"]
    BF["binary file"] --> BinaryFile["BinaryFile"]
    BinaryFile --> arch_info["X86ArchitectureInformation"]
    parse_trace --> asm_trace["asm_trace object"]
    arch_info --> AsmReplayAnalyzer["AsmReplayAnalyzer"]
    asm_trace --> AsmReplayAnalyzer
    AsmReplayAnalyzer --> Emulator["Emulator.execute(asm_instr)"]
    Emulator --> X86Translator["X86Translator.translate()"]
    X86Translator --> ReilEmulator["ReilEmulator.single_step()"]
    ReilEmulator --> result["emulated register state"]
    asm_trace --> expected["expected register state (regs_next)"]
    result --> compare_contexts["compare_contexts()"]
    expected --> compare_contexts
    compare_contexts --> output["mismatch report or pass"]
```

**Sources:** [barf/tools/replay/replay.py:237-270](), [barf/arch/emulator.py:131-187]()

---

## Helper Utilities

| Symbol | Module | Purpose |
|---|---|---|
| `format_asm_instruction()` | `barf/tools/replay/replay.py` | Optionally highlights disassembly with Pygments `NasmLexer` when `--color` is active |
| `DotDict` | `barf/tools/replay/replay.py` | Dict subclass allowing attribute-style access (`options.abort`) used to pass parsed args to `AsmReplayAnalyzer` |
| `compare_contexts()` | `barf.arch.x86.helpers` | Returns `True` if emulated registers match trace registers |
| `fix_flags()` | `barf.arch.x86.helpers` | Masks undefined flag bits before comparison |
| `print_contexts()` | `barf.arch.x86.helpers` | Formats a diff of expected vs. actual register state |

**Sources:** [barf/tools/replay/replay.py:161-192](), [barf/tools/replay/replay.py:36-52]()

---

## Limitations

- **x86 only**: The `main()` function explicitly rejects any binary that is not `ARCH_X86` with 32- or 64-bit mode. ARM traces are not supported.
- **Syscall handling**: When a syscall is encountered, the emulator cannot model kernel behavior. The tool sets `_set_regs = True` so that the actual post-syscall register state from the trace is used to re-initialize the emulator before the next instruction.
- **Unimplemented instructions**: If `X86Translator` raises `InstructionNotImplemented` (indicated by an `UNKN` REIL mnemonic), the tool either aborts or skips the instruction and re-syncs, depending on `--abort`.

**Sources:** [barf/tools/replay/replay.py:92-155](), [barf/tools/replay/replay.py:244-249]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [setup.py](setup.py)
- [tests/analysis/codeanalyzer/test_codeanalyzer.py](tests/analysis/codeanalyzer/test_codeanalyzer.py)
- [tests/core/reil/emulator/__init__.py](tests/core/reil/emulator/__init__.py)
- [tests/core/reil/emulator/test_emulator.py](tests/core/reil/emulator/test_emulator.py)
- [tests/core/reil/emulator/test_memory.py](tests/core/reil/emulator/test_memory.py)
- [tests/core/reil/emulator/test_tainter.py](tests/core/reil/emulator/test_tainter.py)

</details>



This page covers how to set up BARF for development, the continuous integration pipeline, the structure of the test suite, and the role of PyAsmJIT in validating translator correctness. For information about the BARF class API and its public interface, see [BARF Class API](#2). For information about the CLI tools, see [Command-Line Tools](#7).

---

## Installing from Source

BARF is distributed as a standard Python package managed via `setup.py`. The package supports Python 2.7 and 3.6.

### Core Dependencies

These packages are declared in `install_requires` in [setup.py:15-24]() and are installed automatically:

| Package | Purpose |
|---|---|
| `capstone >= 3.0.5rc2` | Disassembly (x86, ARM) |
| `future` | Python 2/3 compatibility layer |
| `networkx` | Graph structures for CFG/CG |
| `pefile` | PE binary loading |
| `pydot` | Graph rendering output |
| `pyelftools` | ELF binary loading |
| `pygments` | Source highlighting |
| `pyparsing` | Grammar-based parsing (REIL, x86, ARM) |

### Optional Dependencies

These must be installed separately; absence of optional deps causes exceptions only when related functionality is invoked.

| Package | Purpose | Install |
|---|---|---|
| `z3-solver` | SMT solving (Z3 backend) | `pip install z3-solver` |
| `cvc4` | SMT solving (CVC4 backend) | Manual build |
| `pyasmjit` | JIT execution for translator testing | `pip install pyasmjit` |
| `graphviz` | CFG/CG rendering to PDF/PNG | `sudo apt-get install graphviz` |
| `nasm` | Assembler used by PyAsmJIT tests | `sudo apt-get install nasm` |

### Installation Commands

```bash
# System-wide install
sudo python setup.py install

# User-local install
python setup.py install --user
```

Sources: [setup.py:1-51](), [README.md:44-66]()

---

## Travis CI Pipeline

The CI configuration is defined in [.travis.yml:1-40](). The pipeline runs on every push to the `master` branch.

**CI Pipeline Overview**

```mermaid
flowchart TD
    push["Push to master"]
    matrix["Build Matrix\n(Python 2.7 + Python 3.6)"]
    install["apt-get install nasm\npip install pyasmjit\npip install z3-solver\npip install nose\npip install coverage\npip install ."]
    before["before_script:\nDownload cc-test-reporter\n./cc-test-reporter before-build"]
    script["script:\nnosetests --cover-erase\n--with-coverage\n--cover-package=barf\n--cover-tests"]
    after["after_script:\n./cc-test-reporter after-build"]
    success["after_success:\ncoverage xml"]

    push --> matrix
    matrix --> install
    install --> before
    before --> script
    script --> after
    script --> success
```

### Key CI Settings

| Setting | Value |
|---|---|
| OS | Linux |
| Python versions | `2.7`, `3.6` |
| Branches tested | `master` only |
| `sudo` | required (for `apt-get`) |
| Test runner | `nosetests` |
| Coverage tool | `coverage` (via `nose` plugin) |
| Coverage reporter | Code Climate (`cc-test-reporter`) |

The `nosetests` invocation ([.travis.yml:33]()) uses `--cover-package=barf` to restrict coverage measurement to the `barf` package itself, excluding test code from coverage accounting.

Sources: [.travis.yml:1-40]()

---

## Test Suite Organization

Tests are located in the `tests/` directory and mirror the structure of the main `barf/` package. `nosetests` discovers them automatically via standard Python `unittest` conventions.

**Test Directory to Package Mapping**

```mermaid
graph LR
    tests["tests/"]
    analysis["tests/analysis/"]
    codeanalyzer_t["tests/analysis/codeanalyzer/\ntest_codeanalyzer.py"]
    core["tests/core/"]
    reil["tests/core/reil/"]
    emulator_t["tests/core/reil/emulator/\ntest_emulator.py\ntest_tainter.py\ntest_memory.py"]

    barf["barf/"]
    barf_analysis["barf/analysis/\ncodeanalyzer.py"]
    barf_core["barf/core/"]
    barf_reil["barf/core/reil/"]
    barf_emulator["barf/core/reil/emulator/\nemulator.py\ncpu.py\nmemory.py\ntainter.py"]

    tests --> analysis
    tests --> core
    analysis --> codeanalyzer_t
    core --> reil
    reil --> emulator_t

    barf --> barf_analysis
    barf --> barf_core
    barf_core --> barf_reil
    barf_reil --> barf_emulator

    codeanalyzer_t -. "tests" .-> barf_analysis
    emulator_t -. "tests" .-> barf_emulator
```

### Test Modules

| Test File | Class | What It Tests |
|---|---|---|
| `tests/core/reil/emulator/test_emulator.py` | `ReilEmulatorTests` | `ReilEmulator.execute()`, `execute_lite()`, loop execution, error handling |
| `tests/core/reil/emulator/test_tainter.py` | `ReilEmulatorTaintTests` | `ReilEmulatorTainter` register/memory taint propagation |
| `tests/core/reil/emulator/test_memory.py` | `ReilMemoryTests` | `ReilMemory` and `ReilMemoryEx` read/write, `read_inverse()` |
| `tests/analysis/codeanalyzer/test_codeanalyzer.py` | `CodeAnalyzerTests` | `CodeAnalyzer` SMT constraint generation and checking |

### Test Setup Pattern

Each test module follows a common `setUp()` pattern: construct architecture information, instantiate the component under test, and wire together any dependencies. For example, `ReilEmulatorTests.setUp()` in [tests/core/reil/emulator/test_emulator.py:43-51]() creates an `X86ArchitectureInformation`, an `X86Parser`, an `X86Translator`, and a `ReilEmulator`. `CodeAnalyzerTests.setUp()` in [tests/analysis/codeanalyzer/test_codeanalyzer.py:41-54]() additionally constructs an `SmtSolver`, `SmtTranslator`, and `CodeAnalyzer`.

Sources: [tests/core/reil/emulator/test_emulator.py:1-263](), [tests/core/reil/emulator/test_tainter.py:1-164](), [tests/core/reil/emulator/test_memory.py:1-110](), [tests/analysis/codeanalyzer/test_codeanalyzer.py:1-158]()

---

## PyAsmJIT and Translator Validation

PyAsmJIT is a separate package (`pip install pyasmjit`) that provides JIT compilation and native execution of x86_64 and ARM assembly fragments. Its primary role in BARF is to validate that the REIL instruction translators produce semantically correct output.

### Validation Approach

The validation methodology compares two execution paths for the same assembly instruction:

**Translator Validation via PyAsmJIT**

```mermaid
flowchart LR
    asm["Assembly Instruction\n(e.g., add eax, ebx)"]

    subgraph "Native Path"
        pyasmjit["PyAsmJIT\nJIT compile + execute\non real CPU"]
        native_ctx["Native CPU Context\n(register values)"]
        pyasmjit --> native_ctx
    end

    subgraph "REIL Path"
        translator["X86Translator / ArmTranslator\n.translate(instr)"]
        reil_seq["REIL Instruction Sequence"]
        reil_emu["ReilEmulator\n.execute_lite(reil_instrs)"]
        reil_ctx["REIL Emulated Context\n(register values)"]
        translator --> reil_seq
        reil_seq --> reil_emu
        reil_emu --> reil_ctx
    end

    asm --> pyasmjit
    asm --> translator

    native_ctx --> compare["Compare\nContexts"]
    reil_ctx --> compare
    compare --> result["Pass / Fail"]
```

1. The assembly fragment is assembled and executed natively using PyAsmJIT. The resulting CPU register state is captured.
2. The same fragment is passed through `X86Translator.translate()` or `ArmTranslator.translate()` to produce a REIL sequence.
3. That REIL sequence is executed in `ReilEmulator.execute_lite()`.
4. Both final register contexts are compared. A discrepancy indicates a bug in the translator.

This approach allows every supported instruction's translation to be verified against actual hardware behavior without manual inspection of the REIL output.

> **Note:** PyAsmJIT requires `nasm` to be installed (the assembler is invoked internally). The Travis CI pipeline installs both: `sudo apt-get install nasm` and `pip install pyasmjit` ([.travis.yml:20-21]()).

Sources: [README.md:314-328](), [.travis.yml:20-21]()

---

## Dependency Installation Summary

The following diagram shows all direct dependencies by category and how they relate to optional vs. required installation paths:

```mermaid
graph TD
    barf["barf package"]

    subgraph "Required (setup.py install_requires)"
        capstone["capstone"]
        future["future"]
        networkx["networkx"]
        pefile["pefile"]
        pydot["pydot"]
        pyelftools["pyelftools"]
        pygments["pygments"]
        pyparsing["pyparsing"]
    end

    subgraph "Optional (manual install)"
        z3["z3-solver\n(SMT solving)"]
        cvc4["cvc4\n(SMT solving)"]
        pyasmjit["pyasmjit\n(translator testing)"]
        graphviz["graphviz\n(CFG/CG rendering)"]
        nasm["nasm\n(PyAsmJIT dependency)"]
    end

    barf --> capstone
    barf --> future
    barf --> networkx
    barf --> pefile
    barf --> pydot
    barf --> pyelftools
    barf --> pygments
    barf --> pyparsing

    barf -.-> z3
    barf -.-> cvc4
    barf -.-> pyasmjit
    barf -.-> graphviz
    pyasmjit -.-> nasm
```

Sources: [setup.py:15-24](), [README.md:44-66](), [.travis.yml:19-25]()