<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 5 Analysis Systems · fetched 2026-11-16 -->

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

