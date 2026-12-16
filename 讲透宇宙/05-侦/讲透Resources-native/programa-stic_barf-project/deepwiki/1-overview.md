<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 1 Overview · fetched 2026-11-16 -->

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

