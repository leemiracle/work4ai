<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 2 Core Analysis Engine · fetched 2026-11-16 -->

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/asm.ml](ocaml/src/data-struct/asm.ml)
- [ocaml/src/disassembly/cfa.ml](ocaml/src/disassembly/cfa.ml)
- [ocaml/src/disassembly/cfa.mli](ocaml/src/disassembly/cfa.mli)
- [ocaml/src/domains/domain.mli](ocaml/src/domains/domain.mli)
- [ocaml/src/domains/unrel.ml](ocaml/src/domains/unrel.ml)
- [ocaml/src/fixpoint/backward.ml](ocaml/src/fixpoint/backward.ml)
- [ocaml/src/fixpoint/forward.ml](ocaml/src/fixpoint/forward.ml)
- [ocaml/src/fixpoint/interpreter.ml](ocaml/src/fixpoint/interpreter.ml)

</details>



## Purpose and Scope

The Core Analysis Engine is the heart of BinCAT's static analysis capabilities, implementing abstract interpretation techniques to analyze binary executables. This OCaml-based engine performs forward and backward data flow analysis using configurable abstract domains to track program state, detect vulnerabilities, and analyze information flow.

This document covers the engine's architecture, abstract domain system, fixpoint iteration algorithms, and control flow management. For information about specific domain implementations like taint analysis, see [Taint Analysis](#2.4). For details about architecture-specific instruction decoding, see [Architecture Support](#3).

## Engine Architecture Overview

The core analysis engine is structured around several interconnected components that work together to perform static analysis through abstract interpretation.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Analysis Engine Core"
        Interpreter["Interpreter.Make<br/>Fixpoint Iterator"]
        Forward["Forward.Make<br/>Forward Analysis"]
        Backward["Backward.Make<br/>Backward Analysis"]
        CfaModule["Cfa.Make<br/>Control Flow Automaton"]
    end
    
    subgraph "Abstract Domains"
        DomainT["Domain.T<br/>Domain Interface"]
        UnrelT["Unrel.T<br/>Unrelational Interface"]
        UnrelMake["Unrel.Make<br/>Domain Implementation"]
        ConcreteD["Vector/Pointer/Reduced<br/>Concrete Domains"]
    end
    
    subgraph "Program Representation"
        AsmStmt["Asm.stmt<br/>Statement Types"]
        AsmExp["Asm.exp<br/>Expression Types"]
        AsmLval["Asm.lval<br/>Left Values"]
        Register["Register.t<br/>Register Model"]
    end
    
    subgraph "State Management"
        CfaState["Cfa.State.t<br/>Analysis State"]
        CfaOracle["Cfa.oracle<br/>State Query Interface"]
        StateCtx["State.ctx_t<br/>Decoding Context"]
    end
    
    Interpreter --> Forward
    Interpreter --> Backward
    Interpreter --> CfaModule
    
    Forward --> DomainT
    Backward --> DomainT
    CfaModule --> DomainT
    
    DomainT --> UnrelT
    UnrelT --> UnrelMake
    UnrelMake --> ConcreteD
    
    CfaState --> DomainT
    CfaState --> AsmStmt
    CfaOracle --> DomainT
    
    AsmStmt --> AsmExp
    AsmStmt --> AsmLval
    AsmExp --> Register
```

Sources: [ocaml/src/fixpoint/interpreter.ml:23-26](), [ocaml/src/domains/domain.mli:21-25](), [ocaml/src/domains/unrel.ml:135-139](), [ocaml/src/disassembly/cfa.ml:146-149]()

### Analysis Workflow Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        Config["Configuration<br/>Config.ml"]
        InitState["init_state<br/>Initial State Creation"]
        InitDomain["init_abstract_value<br/>Domain Initialization"]
    end
    
    subgraph "Core Iteration"
        ParseInstr["Core.parse<br/>Instruction Parsing"]
        ProcessStmts["process_stmts<br/>Statement Processing"]
        UpdateAbstract["update_abstract_value<br/>Domain Updates"]
        FilterVertices["filter_vertices<br/>Subsumption Check"]
    end
    
    subgraph "Analysis Modes"
        ForwardBin["from_bin<br/>Forward from Binary"]
        ForwardCfa["from_cfa<br/>Forward from CFA"]
        BackwardCfa["Backward.from_cfa<br/>Backward Analysis"]
        Interleave["interleave_from_cfa<br/>Combined Analysis"]
    end
    
    subgraph "Output"
        CfaResult["Cfa.t<br/>Result Graph"]
        CfaPrint["Cfa.print<br/>Result Output"]
        CfaMarshal["Cfa.marshal<br/>Serialization"]
    end
    
    Config --> InitState
    InitState --> InitDomain
    InitDomain --> ParseInstr
    
    ParseInstr --> ProcessStmts
    ProcessStmts --> UpdateAbstract
    UpdateAbstract --> FilterVertices
    FilterVertices --> ParseInstr
    
    FilterVertices --> ForwardBin
    FilterVertices --> ForwardCfa
    FilterVertices --> BackwardCfa
    ForwardCfa --> Interleave
    BackwardCfa --> Interleave
    
    Interleave --> CfaResult
    CfaResult --> CfaPrint
    CfaResult --> CfaMarshal
```

Sources: [ocaml/src/fixpoint/interpreter.ml:168-195](), [ocaml/src/fixpoint/forward.ml:630-778](), [ocaml/src/fixpoint/backward.ml:192-194](), [ocaml/src/disassembly/cfa.ml:279-287]()

## Abstract Domain System

The abstract domain system provides the foundation for representing and manipulating program state during analysis. It follows a modular design using OCaml functors.

### Domain Interface Hierarchy

| Interface | Purpose | Key Operations |
|-----------|---------|----------------|
| `Domain.T` | Top-level domain interface | `set`, `join`, `meet`, `widen`, `compare` |
| `Unrel.T` | Unrelational domain interface | `binary`, `unary`, `extract`, `concat` |
| Concrete domains | Specific value representations | Vector, Pointer, Reduced product |

### Domain Operations Flow

```mermaid
graph TD
    subgraph "Domain Interface (Domain.T)"
        DomainSet["set<br/>Assignment Operation"]
        DomainJoin["join<br/>Union Operation"]
        DomainMeet["meet<br/>Intersection Operation"]
        DomainWiden["widen<br/>Convergence Operation"]
    end
    
    subgraph "Unrelational Layer (Unrel.Make)"
        UnrelMap["Env.t<br/>Register/Memory Map"]
        EvalExp["eval_exp<br/>Expression Evaluation"]
        SetMemory["write_in_memory<br/>Memory Updates"]
        GetMemValue["get_mem_value<br/>Memory Reads"]
    end
    
    subgraph "Value Domain (Unrel.T)"
        ValueOps["binary/unary<br/>Arithmetic Operations"]
        ValueExtract["extract<br/>Bit Extraction"]
        ValueConcat["concat<br/>Value Concatenation"]
        ValueTaint["span_taint<br/>Taint Propagation"]
    end
    
    subgraph "Storage Management"
        EnvKey["Env.Key<br/>Register/Memory Keys"]
        MemItv["Mem_Itv<br/>Memory Intervals"]
        AddressSet["Data.Address.Set<br/>Address Collections"]
    end
    
    DomainSet --> EvalExp
    DomainSet --> SetMemory
    EvalExp --> GetMemValue
    EvalExp --> ValueOps
    
    UnrelMap --> EnvKey
    SetMemory --> MemItv
    GetMemValue --> AddressSet
    
    ValueOps --> ValueExtract
    ValueOps --> ValueConcat
    ValueOps --> ValueTaint
```

Sources: [ocaml/src/domains/domain.mli:66-68](), [ocaml/src/domains/unrel.ml:456-571](), [ocaml/src/domains/unrel.ml:705-726](), [ocaml/src/domains/unrel.ml:290-320]()

## Fixpoint Iteration Algorithm

The fixpoint engine implements iterative analysis with widening to ensure convergence for programs with loops.

### Iteration Control Structure

```mermaid
graph TB
    subgraph "Fixpoint Control (Interpreter.Make)"
        CfaIteration["cfa_iteration<br/>Main Loop Controller"]
        UnrollTbl["unroll_tbl<br/>Widening Tracker"]
        FilterSubsume["filter_vertices<br/>Subsumption Filter"]
        UpdateAbs["update_abstract_value<br/>Domain Updates"]
    end
    
    subgraph "Forward Analysis (Forward.Make)"
        FromBin["from_bin<br/>Binary Analysis Entry"]
        ProcessStmts["process_stmts<br/>Statement Processing"]
        ForwardProcess["forward_process<br/>Single Statement"]
        ProcessValue["process_value<br/>Value Computation"]
    end
    
    subgraph "Backward Analysis (Backward.Make)"
        FromCfa["from_cfa<br/>CFA Analysis Entry"]
        BackUpdate["back_update_abstract_value<br/>Backward Updates"]
        BackProcess["process<br/>Backward Transfer"]
        BackSet["back_set<br/>Backward Assignment"]
    end
    
    subgraph "Convergence Control"
        WidenCheck["Widening Threshold Check<br/>Config.unroll"]
        IsSubset["is_subset<br/>Fixpoint Detection"]
        UnrollWrapper["unroll_wrapper<br/>Auto Unroll Detection"]
    end
    
    CfaIteration --> FromBin
    CfaIteration --> FromCfa
    
    FromBin --> ProcessStmts
    ProcessStmts --> ForwardProcess
    ForwardProcess --> ProcessValue
    
    FromCfa --> BackUpdate
    BackUpdate --> BackProcess
    BackProcess --> BackSet
    
    UpdateAbs --> WidenCheck
    FilterSubsume --> IsSubset
    ProcessValue --> UnrollWrapper
    
    WidenCheck --> CfaIteration
    IsSubset --> CfaIteration
```

Sources: [ocaml/src/fixpoint/interpreter.ml:136-166](), [ocaml/src/fixpoint/forward.ml:630-778](), [ocaml/src/fixpoint/backward.ml:104-137](), [ocaml/src/fixpoint/interpreter.ml:40-82]()

### Widening and Convergence

The engine employs widening operators to ensure termination when analyzing loops:

| Component | Function | Threshold Control |
|-----------|----------|-------------------|
| `unroll_tbl` | Tracks iteration counts per address | `Config.unroll` (default) |
| `fun_unroll_tbl` | Tracks function call counts | `Config.fun_unroll` |
| `unroll_wrapper` | Automatic unroll detection | Dynamic computation |
| `widen` operation | Applied when threshold exceeded | `D.widen` call |

## Control Flow Automaton

The Control Flow Automaton (CFA) manages the graph structure representing program execution paths and maintains analysis state at each program point.

### CFA State Components

```mermaid
graph LR
    subgraph "State Structure (Cfa.State.t)"
        StateId["id: int<br/>Unique Identifier"]
        StateIP["ip: Data.Address.t<br/>Instruction Pointer"]
        StateV["v: domain<br/>Forward Abstract Value"]
        StateBackV["back_v: domain option<br/>Backward Abstract Value"]
    end
    
    subgraph "Execution Context"
        StateCtx["ctx: ctx_t<br/>Decoding Context"]
        StateStmts["stmts: Asm.stmt list<br/>Statement Sequence"]
        StateBranch["branch: bool option<br/>Branch Condition"]
        StateBytes["bytes: char list<br/>Instruction Bytes"]
    end
    
    subgraph "Analysis Metadata"
        StateFinal["final: bool<br/>Widening Applied"]
        StateLoops["back_loop/forward_loop<br/>Loop Markers"]
        StateTaint["taint_sources<br/>Taint.Set.t"]
        StateHandlers["handlers<br/>Interrupt Handlers"]
    end
    
    subgraph "Graph Operations (Cfa.t)"
        CfaAdd["add_state<br/>Add Vertex"]
        CfaSuccs["succs<br/>Get Successors"]
        CfaPred["pred<br/>Get Predecessor"]
        CfaCopy["copy_state<br/>Clone State"]
    end
    
    StateId --> CfaAdd
    StateIP --> CfaSuccs
    StateV --> CfaPred
    StateStmts --> CfaCopy
    
    StateCtx -.-> StateStmts
    StateBranch -.-> StateV
    StateTaint -.-> StateBackV
```

Sources: [ocaml/src/disassembly/cfa.ml:165-181](), [ocaml/src/disassembly/cfa.mli:40-58](), [ocaml/src/disassembly/cfa.ml:326-376]()

### CFA Graph Management

The CFA maintains both a graph structure and auxiliary data structures for efficient access:

```mermaid
graph TB
    subgraph "CFA Implementation"
        CfaType["type t = G.t * (Data.Address.t, State.t list) Hashtbl.t"]
        GraphG["G.t<br/>Graph.Imperative.Digraph"]
        IpsTable["Hashtbl.t<br/>Address to States Mapping"]
    end
    
    subgraph "Graph Operations"
        AddState["add_state<br/>Add vertex to graph"]
        AddSuccessor["add_successor<br/>Add edge"]
        RemoveState["remove_state<br/>Remove vertex"]
        UpdateIps["update_ips<br/>Update address mapping"]
    end
    
    subgraph "Query Operations"
        IterState["iter_state<br/>Iterate all states"]
        IterStateIP["iter_state_ip<br/>Iterate by address"]
        LastAddr["last_addr<br/>Get latest state at address"]
        Sinks["sinks<br/>Get terminal states"]
    end
    
    GraphG --> AddState
    IpsTable --> UpdateIps
    
    AddState --> AddSuccessor
    UpdateIps --> IterStateIP
    
    AddSuccessor --> RemoveState
    IterStateIP --> LastAddr
    RemoveState --> Sinks
    
    Sinks --> IterState
```

Sources: [ocaml/src/disassembly/cfa.ml:216-216](), [ocaml/src/disassembly/cfa.ml:352-375](), [ocaml/src/disassembly/cfa.ml:362-376]()

## Statement Processing and Transfer Functions

The analysis engine processes intermediate language statements through transfer functions that update abstract state.

### Statement Type Hierarchy

```mermaid
graph TB
    subgraph "Statement Types (Asm.stmt)"
        StmtSet["Set of lval * exp<br/>Assignment"]
        StmtIf["If of bexp * stmt list * stmt list<br/>Conditional"]
        StmtJmp["Jmp of jmp_target<br/>Jump"]
        StmtCall["Call of jmp_target<br/>Function Call"]
        StmtReturn["Return<br/>Function Return"]
        StmtDirective["Directive of directive_t<br/>Analysis Directive"]
    end
    
    subgraph "Expression Types (Asm.exp)"
        ExpConst["Const of Word.t<br/>Constant Value"]
        ExpLval["Lval of lval<br/>Left Value"]
        ExpBinOp["BinOp of binop * exp * exp<br/>Binary Operation"]
        ExpUnOp["UnOp of unop * exp<br/>Unary Operation"]
        ExpTernOp["TernOp of bexp * exp * exp<br/>Conditional Expression"]
    end
    
    subgraph "Left Value Types (Asm.lval)"
        LvalV["V of reg<br/>Register"]
        LvalM["M of exp * int<br/>Memory Location"]
        RegT["T of Register.t<br/>Full Register"]
        RegP["P of Register.t * int * int<br/>Register Part"]
    end
    
    StmtSet --> ExpLval
    StmtIf --> ExpBinOp
    ExpLval --> LvalV
    ExpBinOp --> ExpUnOp
    LvalV --> RegT
    LvalM --> RegP
```

Sources: [ocaml/src/data-struct/asm.ml:130-138](), [ocaml/src/data-struct/asm.ml:74-91](), [ocaml/src/data-struct/asm.ml:82-84](), [ocaml/src/data-struct/asm.ml:25-27]()

### Transfer Function Processing

The core transfer functions implement the semantics of each statement type:

| Statement Type | Forward Processing | Backward Processing |
|----------------|-------------------|-------------------|
| `Set (lval, exp)` | `D.set lval exp` | `back_set lval exp` |
| `If (bexp, t, e)` | `restrict` + branch processing | Branch-aware backward propagation |
| `Jmp/Call` | Address resolution + state updates | Stack pointer analysis |
| `Directive` | Specialized processing per directive | Reverse directive effects |

Sources: [ocaml/src/fixpoint/forward.ml:118-240](), [ocaml/src/fixpoint/backward.ml:86-137](), [ocaml/src/domains/unrel.ml:705-726]()

## Key Interfaces and Integration Points

### Domain Interface Contract

The `Domain.T` interface defines the contract that all abstract domains must implement:

```ocaml
type t
val init: unit -> t
val set: Asm.lval -> Asm.exp -> t -> t * Taint.Set.t
val join: t -> t -> t
val meet: t -> t -> t
val widen: t -> t -> t
val compare: t -> Asm.exp -> Asm.cmp -> Asm.exp -> t * Taint.Set.t
```

### Oracle Interface

The `Cfa.oracle` class provides query capabilities for extracting concrete values from abstract states:

```ocaml
method value_of_register: Register.t -> Z.t
method get_handler: int -> State.handler_kind_t
```

This interface enables the decoder and other components to query analysis results for concrete decision-making during interpretation.

Sources: [ocaml/src/domains/domain.mli:24-185](), [ocaml/src/disassembly/cfa.mli:64-75](), [ocaml/src/disassembly/cfa.ml:205-213]()

---

