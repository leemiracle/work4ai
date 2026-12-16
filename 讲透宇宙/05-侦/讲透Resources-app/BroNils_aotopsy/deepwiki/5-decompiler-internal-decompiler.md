<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 5 Decompiler (internal/decompiler) · fetched 2026-11-16 -->

# Decompiler (internal/decompiler)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/ir.go](internal/decompiler/ir.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)

</details>



## Purpose and Scope

The `internal/decompiler` package implements the SSA-based lifting and Dart pseudocode synthesis engine for AOTopsy [internal/decompiler/ir.go:1-10](). It transforms architecture-specific disassembled machine code (ARM64 and x86_64) into arch-neutral intermediate representations (`FuncIR`) and subsequently synthesizes readable, Dart-like pseudocode [internal/decompiler/ir.go:33-42,87-90](). 

As an architectural finding inherited from the `flutterdec` design, this decompiler functions as a symbolic string-rewriting engine rather than a traditional AST-based compiler [internal/decompiler/lift.go:11-16](). Expressions are managed as string fragments, while register states, stack slots, spills, and control-flow branches are coordinated through `LiftState` operations [internal/decompiler/lift.go:17-48]().

This is a parent wiki page. For detailed technical discussions, consult the designated child pages:
- [IR and Lifting (LiftState)](#5.1)
- [SSA, Dominators and Dataflow](#5.2)
- [Structuring and Statement Emission](#5.3)
- [Output Validation and Quality Gates](#5.4)

Sources: `[internal/decompiler/ir.go:1-10]`, `[internal/decompiler/lift.go:11-48]`

---

## Decompiler Architecture and Pipeline

The decompiler pipeline processes raw instruction streams through several sequential layers: converting raw instruction byte arrays into `FuncIR` blocks, performing symbolic lifting via `LiftState`, structuring control flow (loops, try/catch blocks), and emitting valid Dart syntax verified by internal quality gates [internal/decompiler/ir.go:33-117]().

Title: Decompiler Pipeline Architecture
```mermaid
graph TD
    A["ELF/Snapshot Disassembly"] --> B["internal/decompiler.FuncIR"]
    B --> C["internal/decompiler.LiftState"]
    C --> D["internal/decompiler/stmt Structuring"]
    D --> E["internal/decompiler.emitWalk"]
    E --> F["internal/decompiler.validate.go"]
```
Sources: `[internal/decompiler/ir.go:87-90]`, `[internal/decompiler/lift.go:17-48]`

---

## Child Pages Overview

### 5.1 IR and Lifting (LiftState)
The intermediate representation (`FuncIR`) captures basic blocks, instructions (`Instr`), register roles (such as `PoolReg`, `ThreadReg`, `NullReg`, and `FrameReg`), and argument descriptor maps [internal/decompiler/ir.go:38-117](). The `LiftState` struct manages registers (`Regs`), local variable frame offsets (`Locals`), register typing context (`RegClass`), and temporary expression spills (`Spills`) [internal/decompiler/lift.go:17-48](). 

For full details on ARM64 and x86_64 lift backends, operand parsing, pointer decompression, and stack spills, see [IR and Lifting (LiftState)](#5.1).

Sources: `[internal/decompiler/ir.go:38-117]`, `[internal/decompiler/lift.go:17-48]`

---

### 5.2 SSA, Dominators and Dataflow
To manage complex control-flow graphs (CFGs) and variable mutations across branches, the decompiler relies on dataflow algorithms. This includes reaching-definition fixpoints, `MergeJoin` state combinations for conditional branches [internal/decompiler/lift.go:126-157](), dominator tree calculations, phi induction locals, and condition inversions.

Title: Symbolic Lift and State Transition Flow
```mermaid
graph TD
    A["decompiler.newLiftState"] --> B["LiftState.Clone"]
    B --> C["LiftState.MergeJoin"]
    C --> D["LiftState.AttachSpillSink"]
    D --> E["LiftState.TakeSpills"]
```
Sources: `[internal/decompiler/lift.go:71-77]`, `[internal/decompiler/lift.go:93-104]`, `[internal/decompiler/lift.go:126-157]`

For complete technical coverage of dominators, verification, and dataflow mechanics, see [SSA, Dominators and Dataflow](#5.2).

---

### 5.3 Structuring and Statement Emission
Once instructions are lifted and dataflow is established, the structuring package (`internal/decompiler/stmt`) recovers high-level control constructs like loops, conditional statements, and try/catch regions using PC descriptor mappings [internal/cluster/pcdescriptors.go:11-16](). The emitter (`emit.go`) walks the structured nodes, handles string hoisting, compaction passes, call dispatches, and parameter arity alignment.

For implementation details on statement emission and loop structuring, see [Structuring and Statement Emission](#5.3).

Sources: `[internal/cluster/pcdescriptors.go:11-16]`, `[internal/decompiler/ir.go:1-10]`

---

### 5.4 Output Validation and Quality Gates
To prevent the generation of malformed code or hallucinated structures, `validate.go` runs strict syntax checks and computes fabrication rate metrics against known golden corpuses. Differential testing harnesses and `dartfmt` integrations ensure that decompiled outputs maintain high fidelity and semantic correctness.

For information on quality metrics and corpus validation tests, see [Output Validation and Quality Gates](#5.4).

Sources: `[internal/decompiler/ir.go:1-10]`

---

