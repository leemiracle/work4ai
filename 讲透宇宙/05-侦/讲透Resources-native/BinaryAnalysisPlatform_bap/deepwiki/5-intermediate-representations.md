<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 5 Intermediate Representations · fetched 2026-11-16 -->

# Intermediate Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lib/bap_core_theory/bap_core_theory_pass.ml](lib/bap_core_theory/bap_core_theory_pass.ml)
- [lib/bap_sema/bap_sema.ml](lib/bap_sema/bap_sema.ml)
- [lib/bap_sema/bap_sema_flatten.ml](lib/bap_sema/bap_sema_flatten.ml)
- [lib/bap_sema/bap_sema_flatten.mli](lib/bap_sema/bap_sema_flatten.mli)
- [lib/bap_sema/bap_sema_lift.ml](lib/bap_sema/bap_sema_lift.ml)
- [lib/bap_sema/bap_sema_lift.mli](lib/bap_sema/bap_sema_lift.mli)
- [lib/bap_sema/bap_sema_ssa.ml](lib/bap_sema/bap_sema_ssa.ml)
- [lib/bap_sema/bap_sema_ssa.mli](lib/bap_sema/bap_sema_ssa.mli)
- [lib/bap_types/bap_bil.ml](lib/bap_types/bap_bil.ml)
- [lib/bap_types/bap_exp.ml](lib/bap_types/bap_exp.ml)
- [lib/bap_types/bap_exp.mli](lib/bap_types/bap_exp.mli)
- [lib/bap_types/bap_helpers.ml](lib/bap_types/bap_helpers.ml)
- [lib/bap_types/bap_helpers.mli](lib/bap_types/bap_helpers.mli)
- [lib/bap_types/bap_ir.ml](lib/bap_types/bap_ir.ml)
- [lib/bap_types/bap_ir.mli](lib/bap_types/bap_ir.mli)
- [lib/bap_types/bap_size.ml](lib/bap_types/bap_size.ml)
- [lib/bap_types/bap_var.mli](lib/bap_types/bap_var.mli)
- [plugins/bil/bil_semantics.ml](plugins/bil/bil_semantics.ml)

</details>



This document covers BAP's intermediate representations (IRs), which provide architecture-independent program representations for analysis. BAP uses a multi-layered IR system consisting of BIL (Binary Intermediate Language) for low-level semantics and BAP IR for higher-level structured representations.

For information about the binary processing pipeline that feeds into these IRs, see [Binary Processing Pipeline](#4). For details about analysis frameworks that operate on these IRs, see [Analysis Frameworks](#6).

## IR Architecture Overview

BAP employs a hierarchical system of intermediate representations, each serving different analysis needs and abstraction levels.

```mermaid
graph TB
    subgraph "Machine Level"
        ASM["Assembly Instructions"]
        MC["Machine Code"]
    end
    
    subgraph "Low-Level IR"
        BIL["BIL (Binary Intermediate Language)"]
        STMT["BIL Statements"]
        EXP["BIL Expressions"]
    end
    
    subgraph "High-Level IR"
        PROGRAM["program term"]
        SUB["sub term"]
        BLK["blk term"]
        DEF["def term"]
        JMP["jmp term"]
        PHI["phi term"]
    end
    
    subgraph "Theory Layer"
        CT["Core Theory"]
        SEMANTICS["Theory.Semantics"]
        VALUES["Theory.Value"]
    end
    
    ASM --> BIL
    MC --> BIL
    BIL --> STMT
    BIL --> EXP
    
    BIL --> PROGRAM
    PROGRAM --> SUB
    SUB --> BLK
    BLK --> DEF
    BLK --> JMP
    BLK --> PHI
    
    BIL --> CT
    PROGRAM --> SEMANTICS
    SEMANTICS --> VALUES
    
    style BIL fill:#e1f5fe
    style PROGRAM fill:#f3e5f5
    style CT fill:#e8f5e8
```

**Sources**: [lib/bap_types/bap_bil.ml:1-101](), [lib/bap_types/bap_ir.ml:1-50](), [lib/bap_sema/bap_sema_lift.ml:1-50]()

## BIL (Binary Intermediate Language)

BIL serves as BAP's low-level intermediate language, providing a direct representation of instruction semantics that is architecture-independent but maintains the imperative nature of machine code.

### BIL Expression Types

BIL expressions represent values and computations within the language:

```mermaid
graph TD
    EXP["exp"]
    
    EXP --> LOAD["Load(mem, idx, endian, size)"]
    EXP --> STORE["Store(mem, idx, val, endian, size)"]
    EXP --> BINOP["BinOp(op, exp1, exp2)"]
    EXP --> UNOP["UnOp(op, exp)"]
    EXP --> VAR["Var(var)"]
    EXP --> INT["Int(word)"]
    EXP --> CAST["Cast(cast, size, exp)"]
    EXP --> LET["Let(var, exp, body)"]
    EXP --> UNKNOWN["Unknown(string, typ)"]
    EXP --> ITE["Ite(cond, then, else)"]
    EXP --> EXTRACT["Extract(hi, lo, exp)"]
    EXP --> CONCAT["Concat(exp1, exp2)"]
    
    BINOP --> BINOPS["PLUS, MINUS, TIMES, DIVIDE<br/>LSHIFT, RSHIFT, ARSHIFT<br/>AND, OR, XOR<br/>EQ, NEQ, LT, LE, SLT, SLE"]
    UNOP --> UNOPS["NEG, NOT"]
    CAST --> CASTS["UNSIGNED, SIGNED, HIGH, LOW"]
```

**Sources**: [lib/bap_types/bap_bil.ml:61-83](), [lib/bap_types/bap_bil.ml:22-58]()

### BIL Statement Types

BIL statements represent imperative actions and control flow:

| Statement | Purpose | Example |
|-----------|---------|---------|
| `Move(var, exp)` | Variable assignment | `x := y + 1` |
| `Jmp(exp)` | Unconditional jump | `jmp 0x401000` |
| `Special(string)` | Implementation-specific | `special "syscall"` |
| `While(exp, stmts)` | Loop construct | `while (x > 0) [...]` |
| `If(exp, then_stmts, else_stmts)` | Conditional | `if (x = 0) [...] [...]` |
| `CpuExn(int)` | CPU exception | `cpuexn 3` |

**Sources**: [lib/bap_types/bap_bil.ml:85-99]()

## BAP IR (Structured Intermediate Representation)

BAP IR provides a higher-level, structured representation built on top of BIL, organizing code into hierarchical terms with unique identifiers.

### IR Term Hierarchy

```mermaid
graph TD
    PROGRAM["program term"]
    SUB["sub term"]
    BLK["blk term"]
    DEF["def term"]
    JMP["jmp term"]
    PHI["phi term"]
    ARG["arg term"]
    
    PROGRAM --> SUB
    SUB --> ARG
    SUB --> BLK
    BLK --> PHI
    BLK --> DEF
    BLK --> JMP
    
    subgraph "Term Structure"
        TERM["'a term = {<br/>  tid: tid<br/>  self: 'a<br/>  dict: dict<br/>}"]
    end
    
    subgraph "Term Classes"
        CLS["('a,'b) cls = {<br/>  par: 'a typ<br/>  typ: 'b typ<br/>  nil: 'b term<br/>  set: 'a -> 'b term array -> 'a<br/>  get: 'a -> 'b term array<br/>}"]
    end
```

**Sources**: [lib/bap_types/bap_ir.ml:148-153](), [lib/bap_types/bap_ir.ml:383-389](), [lib/bap_types/bap_ir.ml:470-485]()

### Core IR Components

#### Definition (`def term`)
Represents variable assignments with semantic information:

```mermaid
graph LR
    DEF["def term"]
    DEF --> VAR["var: unit Theory.var"]
    DEF --> RHS["rhs: Rhs.t"]
    DEF --> TID["tid: Theory.Label.t"]
    
    RHS --> EXP["exp: BIL expression"]
    RHS --> VALUE["value: Theory.Value"]
```

#### Jump (`jmp term`) 
Represents control flow transfers:

```mermaid
graph LR
    JMP["jmp term"]
    JMP --> CND["cnd: Cnd.t option"]
    JMP --> DST["dst: dst option"]
    JMP --> ALT["alt: dst option"]
    
    DST --> RESOLVED["Resolved(tid)"]
    DST --> INDIRECT["Indirect{vec, len}"]
```

#### Block (`blk term`)
Contains arrays of phi functions, definitions, and jumps:

```mermaid
graph TD
    BLK["blk term"]
    BLK --> PHIS["phis: phi term array"]
    BLK --> DEFS["defs: def term array"]
    BLK --> JMPS["jmps: jmp term array"]
    
    PHIS --> PHI["phi term:<br/>var + tid->exp map"]
    DEFS --> DEF["def term:<br/>var := exp"]
    JMPS --> JMP["jmp term:<br/>conditional jumps"]
```

**Sources**: [lib/bap_types/bap_ir.ml:275-289](), [lib/bap_types/bap_ir.ml:257-269](), [lib/bap_types/bap_ir.ml:233-238]()

## Lifting Process

The lifting process converts machine instructions into BAP's IR representations through a series of transformations.

### Lifting Pipeline

```mermaid
graph TD
    subgraph "Input"
        INSN["insn (Instruction)"]
        BLOCK["block (Basic Block)"]
        CFG["cfg (Control Flow Graph)"]
    end
    
    subgraph "Lifting Functions"
        LIFT_INSN["lift_insn"]
        LIFT_BLK["blk"]
        LIFT_SUB["lift_sub"]
        LIFT_PROG["program"]
    end
    
    subgraph "IR Builder"
        BUILDER["IrBuilder.insns"]
        PACK["IrBuilder.pack"]
        CONCAT["IrBuilder.append"]
    end
    
    subgraph "Output"
        BLK_TERMS["blk term list"]
        SUB_TERM["sub term"]
        PROG_TERM["program term"]
    end
    
    INSN --> LIFT_INSN
    BLOCK --> LIFT_BLK
    CFG --> LIFT_SUB
    
    LIFT_INSN --> BUILDER
    BUILDER --> PACK
    PACK --> CONCAT
    
    CONCAT --> BLK_TERMS
    LIFT_BLK --> BLK_TERMS
    LIFT_SUB --> SUB_TERM
    LIFT_PROG --> PROG_TERM
    
    style BUILDER fill:#e1f5fe
    style PACK fill:#f3e5f5
```

**Sources**: [lib/bap_sema/bap_sema_lift.ml:74-282](), [lib/bap_sema/bap_sema_lift.ml:402-506]()

### Key Lifting Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `ir_of_insn` | Extract IR from instruction | [lib/bap_sema/bap_sema_lift.ml:100]() |
| `IrBuilder.pack` | Coalesce IR blocks | [lib/bap_sema/bap_sema_lift.ml:237-247]() |
| `lift_insn` | Convert single instruction | [lib/bap_sema/bap_sema_lift.ml:402-405]() |
| `program` | Build complete program | [lib/bap_sema/bap_sema_lift.ml:465-498]() |

## IR Transformations

BAP provides several transformation passes that operate on IR to optimize or restructure representations for analysis.

### SSA Transformation

The SSA (Static Single Assignment) transformation converts IR into a form where each variable is assigned exactly once:

```mermaid
graph LR
    subgraph "Original IR"
        ORIG["x := 1<br/>x := x + 2<br/>y := x"]
    end
    
    subgraph "SSA IR"
        SSA["x₁ := 1<br/>x₂ := x₁ + 2<br/>y₁ := x₂"]
    end
    
    subgraph "With Phi Functions"
        PHI["entry:<br/>  x₁ := 1<br/>loop:<br/>  x₂ := φ(x₁, x₃)<br/>  x₃ := x₂ + 1"]
    end
    
    ORIG --> SSA
    SSA --> PHI
```

**Sources**: [lib/bap_sema/bap_sema_ssa.ml:1-50](), [lib/bap_sema/bap_sema_ssa.ml:108-162]()

### Flattening Transformation

Flattening converts complex nested expressions into sequences of simple assignments:

```mermaid
graph TD
    subgraph "Nested Expression"
        NESTED["x := (y + z) * (a - b)"]
    end
    
    subgraph "Flattened Form"
        FLAT["t₁ := y + z<br/>t₂ := a - b<br/>x := t₁ * t₂"]
    end
    
    NESTED --> FLAT
    
    subgraph "Implementation"
        FLATTEN["flatten_exp"]
        NEW_VAR["new_var"]
        NEW_DEF["new_def"]
    end
    
    FLATTEN --> NEW_VAR
    NEW_VAR --> NEW_DEF
```

**Sources**: [lib/bap_sema/bap_sema_flatten.ml:32-108](), [lib/bap_sema/bap_sema_flatten.ml:110-136]()

## Code Entity Mapping

### Core IR Classes and Constructors

| IR Entity | Constructor Module | Key Functions |
|-----------|-------------------|---------------|
| `program term` | `Ir_program` | `create`, `lookup`, `Builder.create` |
| `sub term` | `Ir_sub` | `create`, `name`, `Builder.create` |
| `blk term` | `Ir_blk` | `create`, `elts`, `Builder.create` |
| `def term` | `Ir_def` | `create`, `reify`, `lhs`, `rhs` |
| `jmp term` | `Ir_jmp` | `create`, `resolved`, `indirect` |
| `phi term` | `Ir_phi` | `create`, `reify`, `values` |

### Transformation Functions

| Transformation | Module | Entry Point |
|----------------|--------|-------------|
| Lifting | `Bap_sema_lift` | `program`, `sub`, `blk`, `insn` |
| SSA | `Bap_sema_ssa` | `sub`, `is_transformed` |
| Flattening | `Bap_sema_flatten` | `flatten_sub`, `flatten_blk` |
| Semantics | `Bil_semantics` | `Basic`, `Core` |

**Sources**: [lib/bap_types/bap_ir.mli:200-242](), [lib/bap_types/bap_ir.mli:245-302](), [lib/bap_sema/bap_sema_lift.mli:8-30](), [lib/bap_sema/bap_sema_ssa.mli:4-9]()

---

