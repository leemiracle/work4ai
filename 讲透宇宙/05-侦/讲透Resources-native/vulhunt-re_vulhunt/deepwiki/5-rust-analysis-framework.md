<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 5 Rust Analysis Framework · fetched 2026-11-16 -->

# Rust Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-compat-fwhunt/src/group.rs](bias-compat-fwhunt/src/group.rs)
- [bias-core/src/analyses/dataflow/liveness.rs](bias-core/src/analyses/dataflow/liveness.rs)
- [bias-core/src/analyses/dataflow/reaching_constants.rs](bias-core/src/analyses/dataflow/reaching_constants.rs)
- [bias-core/src/analyses/dataflow/reaching_definitions.rs](bias-core/src/analyses/dataflow/reaching_definitions.rs)
- [bias-core/src/analyses/stack/aliases.rs](bias-core/src/analyses/stack/aliases.rs)
- [bias-core/src/analyses/stack/reaching_constants.rs](bias-core/src/analyses/stack/reaching_constants.rs)
- [bias-core/src/analyses/stack/reaching_definitions.rs](bias-core/src/analyses/stack/reaching_definitions.rs)
- [bias-core/src/analyses/stack/reaching_provenance.rs](bias-core/src/analyses/stack/reaching_provenance.rs)
- [bias-core/src/analyses/stack/reaching_uninit.rs](bias-core/src/analyses/stack/reaching_uninit.rs)
- [bias-core/src/cfg/context.rs](bias-core/src/cfg/context.rs)
- [bias-core/src/cfg/guided.rs](bias-core/src/cfg/guided.rs)
- [bias-core/src/cfg/icfg.rs](bias-core/src/cfg/icfg.rs)
- [bias-core/src/cfg/tables.rs](bias-core/src/cfg/tables.rs)
- [bias-core/src/project/mod.rs](bias-core/src/project/mod.rs)
- [bias-core/src/region/mod.rs](bias-core/src/region/mod.rs)

</details>



## Purpose and Scope

The Rust Analysis Framework provides the core analysis infrastructure in `bias-core` that orchestrates binary analysis workflows. This framework manages project state, constructs interprocedural control flow graphs (ICFGs), and performs dataflow analyses on lifted intermediate representation. It serves as the primary interface between the Ghidra decompiler engine and higher-level vulnerability detection tools.

For details on the underlying Ghidra C++ decompiler implementation, see [Ghidra Decompiler Engine](#4). For information on ICFG construction algorithms and table recovery, see [Project and ICFG Construction](#5.1). For specific dataflow analysis implementations, see [Dataflow Analyses](#5.2).

---

## Project: The Central Analysis Orchestrator

The `Project` struct [bias-core/src/project/mod.rs:54-70]() is the primary container for all analysis state and orchestrates the entire analysis pipeline. It maintains references to all critical analysis components and provides a unified interface for binary analysis operations.

### Project Structure and Components

```mermaid
graph TB
    Project["Project<br/>(mod.rs:54)"]
    
    subgraph "Binary Representation"
        Lifter["Lifter<br/>Architecture abstraction"]
        Memory["Memory<br/>Region management"]
        ICFG["ICFG<br/>StableDiGraph"]
    end
    
    subgraph "Instruction & Block Tables"
        InsnTable["InsnTermTable<br/>Instruction storage"]
        CodeBlockTable["CodeBlockTable<br/>Basic blocks"]
        FunctionTable["FunctionTable<br/>Function boundaries"]
    end
    
    subgraph "Analysis Results"
        DataTypeDB["DataTypeDB<br/>Recovered types"]
        TypeDB["TypeDB<br/>Type definitions"]
        AnalysisManager["AnalysisManager<br/>Pluggable analyses"]
    end
    
    subgraph "Metadata & Symbols"
        SymbolTable["SymbolTable<br/>Named entities"]
        InjectionManager["InjectionManager<br/>Fixups & overrides"]
        FunctionSummaryTable["FunctionSummaryTable<br/>Summary info"]
    end
    
    Project --> Lifter
    Project --> Memory
    Project --> ICFG
    Project --> InsnTable
    Project --> CodeBlockTable
    Project --> FunctionTable
    Project --> DataTypeDB
    Project --> TypeDB
    Project --> AnalysisManager
    Project --> SymbolTable
    Project --> InjectionManager
    Project --> FunctionSummaryTable
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `lifter` | `Lifter` | Architecture-specific IR translation and register mapping |
| `memory` | `Memory` | Memory region management with address-based indexing |
| `icfg` | `ICFG` | Interprocedural control flow graph (petgraph-based) |
| `itable` | `InsnTermTable` | Storage for lifted instruction terms |
| `cbtable` | `CodeBlockTable` | Basic block definitions and metadata |
| `ftable` | `FunctionTable` | Function boundaries and entry points |
| `datadb` | `DataTypeDB` | Recovered data type information |
| `typedb` | `TypeDB` | Type definition database |
| `manager` | `AnalysisManager` | Orchestrates pluggable analyses |
| `injections` | `InjectionManager` | Call fixups and register value overrides |

**Sources:** [bias-core/src/project/mod.rs:54-70]()

### Project Contexts

The framework provides immutable and mutable context views for safe concurrent access to project state:

```mermaid
graph LR
    Project["Project"]
    
    ProjectContext["ProjectContext&lt;'a, P&gt;<br/>(mod.rs:72-85)"]
    ProjectContextMut["ProjectContextMut&lt;'a&gt;<br/>(mod.rs:126-139)"]
    
    subgraph "Immutable References"
        PC_Lifter["&lifter"]
        PC_ICFG["&icfg"]
        PC_Tables["&itable, &cbtable,<br/>&ftable, etc."]
    end
    
    subgraph "Mutable References"
        PCM_ICFG["&mut icfg"]
        PCM_Tables["&mut itable,<br/>&mut cbtable, etc."]
    end
    
    Project -->|"tables()"| ProjectContext
    Project -->|"tables_mut()"| ProjectContextMut
    
    ProjectContext --> PC_Lifter
    ProjectContext --> PC_ICFG
    ProjectContext --> PC_Tables
    
    ProjectContextMut --> PCM_ICFG
    ProjectContextMut --> PCM_Tables
```

These context structs [bias-core/src/project/mod.rs:72-174]() enable analyses to access project state without holding direct references to the entire `Project`, facilitating modular analysis implementations.

**Sources:** [bias-core/src/project/mod.rs:54-174](), [bias-core/src/project/mod.rs:297-330]()

---

## Memory Representation and Region Management

The `Memory` struct [bias-core/src/region/mod.rs:350-352]() provides address-space management using interval maps. Binary segments are represented as `Region` objects with permissions, endianness, and byte content.

### Memory Architecture

```mermaid
graph TB
    Memory["Memory<br/>(region/mod.rs:350)"]
    IntervalMap["IntervalMap&lt;Address, Region&gt;<br/>iset crate"]
    
    Region1["Region<br/>'.text' segment"]
    Region2["Region<br/>'.data' segment"]
    Region3["Region<br/>Stack region"]
    
    subgraph "Region Properties"
        Name["name: Ustr"]
        Range["range: Range&lt;Address&gt;"]
        Bytes["bytes: Vec&lt;u8&gt;"]
        Endian["endian: Endian"]
        Flags["code, read_only,<br/>external flags"]
    end
    
    Memory --> IntervalMap
    IntervalMap -->|"intervals"| Region1
    IntervalMap -->|"intervals"| Region2
    IntervalMap -->|"intervals"| Region3
    
    Region1 --> Name
    Region1 --> Range
    Region1 --> Bytes
    Region1 --> Endian
    Region1 --> Flags
```

**Key Operations:**

| Method | Location | Purpose |
|--------|----------|---------|
| `find_region()` | [bias-core/src/region/mod.rs:404-416]() | Locate region containing an address |
| `view_bytes()` | [bias-core/src/region/mod.rs:436-446]() | Read byte slice at address |
| `read_value<T>()` | [bias-core/src/region/mod.rs:479-487]() | Read typed value with endianness |
| `read_pointer()` | [bias-core/src/region/mod.rs:489-498]() | Read pointer value of specified bit width |
| `free_regions()` | [bias-core/src/region/mod.rs:511-548]() | Compute unmapped address ranges |

The `Region` struct [bias-core/src/region/mod.rs:21-31]() encapsulates segment properties including name, address bounds, endianness, permissions (code/read-only/external), and raw bytes. Regions support read/write operations with automatic endianness conversion.

**Sources:** [bias-core/src/region/mod.rs:1-348](), [bias-core/src/region/mod.rs:350-573]()

---

## Control Flow Graph Construction

The ICFG (Interprocedural Control Flow Graph) construction is the core of the binary analysis pipeline. The `ICFG` type [bias-core/src/cfg/icfg.rs:53-71]() is a wrapper around `StableDiGraph<CodeBlockId, FlowKind>` from petgraph.

### ICFG Construction Pipeline

```mermaid
graph TB
    LoadedBinary["LoadedBinary<br/>Input binary"]
    ICFGBuilder["ICFGBuilder<br/>(icfg.rs:374)"]
    
    subgraph "Stage 1: Instruction Discovery"
        LinearSweep["Linear sweep<br/>from entry points"]
        InsnInfo["InsnInfo::new()<br/>(insn/mod.rs)"]
        InsnTable["InsnInfoTable<br/>Lifted instructions"]
    end
    
    subgraph "Stage 2: Block Formation"
        BlockBoundaries["Identify block<br/>boundaries"]
        CodeBlockTable["CodeBlockTable<br/>Basic blocks"]
        ICFGGraph["ICFG Graph<br/>Nodes & edges"]
    end
    
    subgraph "Stage 3: Function Recovery"
        FunctionStarts["Detect function<br/>entry points"]
        ExpandFunction["expand_function()<br/>(icfg.rs:390)"]
        FunctionTable["FunctionTable<br/>Function boundaries"]
    end
    
    subgraph "Stage 4: Refinement"
        TableRecovery["TableRecovery<br/>(tables.rs:88)"]
        SwitchResolution["Resolve indirect<br/>jumps & switches"]
        Fixups["Apply call fixups"]
    end
    
    LoadedBinary --> ICFGBuilder
    ICFGBuilder --> LinearSweep
    LinearSweep --> InsnInfo
    InsnInfo --> InsnTable
    
    InsnTable --> BlockBoundaries
    BlockBoundaries --> CodeBlockTable
    CodeBlockTable --> ICFGGraph
    
    ICFGGraph --> FunctionStarts
    FunctionStarts --> ExpandFunction
    ExpandFunction --> FunctionTable
    
    FunctionTable --> TableRecovery
    TableRecovery --> SwitchResolution
    SwitchResolution --> Fixups
```

**Sources:** [bias-core/src/cfg/icfg.rs:374-651](), [bias-core/src/cfg/icfg.rs:653-1466]()

### ICFG Edge Types

The `FlowKind` enum represents control flow edge types in the ICFG:

| Flow Kind | Description | Example |
|-----------|-------------|---------|
| `Fall` | Fall-through execution | Sequential instructions |
| `Branch` | Conditional/unconditional branch | `jmp`, `je` |
| `Call` | Function call | `call` instruction |
| `CallBranch` | Call that may not return | Call to `exit()` |
| `TailCallBranch` | Tail call optimization | Jump to another function |
| `Return` | Function return | `ret` instruction |
| `SwitchCase` | Switch table case | Computed jump with bounds |

**Sources:** [bias-core/src/cfg/flow.rs]()

### Configuration Options

The `Configuration` struct [bias-core/src/cfg/icfg.rs:461-507]() controls ICFG construction behavior:

```rust
// Key configuration options:
use_loader_hints: bool                    // Use loader-provided entry points
use_function_start_patterns: bool         // Pattern-based function detection
resolve_switch_tables_greedily: bool      // Aggressive switch resolution
scan_indirect_xrefs_for_code: bool       // Follow data references for code
mark_xrefs_as_taken: bool                // Mark cross-references as targets
propagate_invalidity: bool               // Propagate invalid instruction ranges
```

**Sources:** [bias-core/src/cfg/icfg.rs:461-507]()

---

## Dataflow Analysis Framework

The Rust analysis framework provides both general dataflow analyses and stack-specific analyses. These analyses operate on the lifted IR and ICFG to compute variable definitions, liveness, and constant propagation.

### Analysis Architecture

```mermaid
graph TB
    AnalysisManager["AnalysisManager<br/>(project/analysis.rs)"]
    
    subgraph "General Dataflow"
        ReachingDefs["ReachingDefs<br/>(dataflow/reaching_definitions.rs)"]
        Liveness["Liveness<br/>(dataflow/liveness.rs)"]
        ReachingConsts["ReachingConsts<br/>(dataflow/reaching_constants.rs)"]
    end
    
    subgraph "Stack-Oriented"
        StackRefs["StackRefs<br/>(stack/aliases.rs)"]
        ReachingStackDefs["ReachingStackDefs<br/>(stack/reaching_definitions.rs)"]
        ReachingStackConsts["ReachingStackConsts<br/>(stack/reaching_constants.rs)"]
        ReachingUninitValues["ReachingUninitValues<br/>(stack/reaching_uninit.rs)"]
        ReachingStackProv["ReachingStackProv<br/>(stack/reaching_provenance.rs)"]
    end
    
    subgraph "Analysis Pattern"
        FunctionAnalysis["Per-function<br/>analysis"]
        BlockAnalysis["Per-block<br/>state"]
        WorklistAlg["Worklist algorithm<br/>with fixed-point"]
    end
    
    AnalysisManager --> ReachingDefs
    AnalysisManager --> Liveness
    AnalysisManager --> ReachingConsts
    AnalysisManager --> StackRefs
    AnalysisManager --> ReachingStackDefs
    AnalysisManager --> ReachingStackConsts
    AnalysisManager --> ReachingUninitValues
    AnalysisManager --> ReachingStackProv
    
    ReachingDefs --> FunctionAnalysis
    StackRefs --> FunctionAnalysis
    FunctionAnalysis --> BlockAnalysis
    BlockAnalysis --> WorklistAlg
```

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:1-329](), [bias-core/src/analyses/stack/aliases.rs:1-1063]()

### Stack Analysis Pattern

Stack analyses use a common pattern with abstract interpretation over stack references and register values:

```mermaid
graph TB
    StackRefValue["StackRefValue<br/>(aliases.rs:14)"]
    
    Top["Top<br/>Unknown value"]
    Val["Val(BitVec)<br/>Concrete constant"]
    Var["Var(BitVec)<br/>Stack offset"]
    Bot["Bot<br/>Undefined"]
    
    StackRefVisitor["StackRefVisitor<br/>(aliases.rs:617)"]
    BlockStackRefs["BlockStackRefs<br/>(aliases.rs:884)"]
    FunctionStackRefs["FunctionStackRefs<br/>(aliases.rs:920)"]
    
    StackRefValue --> Top
    StackRefValue --> Val
    StackRefValue --> Var
    StackRefValue --> Bot
    
    StackRefVisitor -->|"eval_insn()"| BlockStackRefs
    BlockStackRefs -->|"Per-block state"| FunctionStackRefs
    
    subgraph "Lattice Operations"
        Join["join(other)<br/>Meet in lattice"]
        Lift["lift2_val(), lift2_any()<br/>Arithmetic operations"]
    end
    
    StackRefValue --> Join
    StackRefValue --> Lift
```

The `StackRefValue` enum [bias-core/src/analyses/stack/aliases.rs:14-19]() represents abstract values in the analysis lattice:
- `Top`: Value is unknown (could be anything)
- `Val(BitVec)`: Concrete constant value
- `Var(BitVec)`: Stack pointer relative offset
- `Bot`: Undefined/uninitialized value

**Sources:** [bias-core/src/analyses/stack/aliases.rs:14-214](), [bias-core/src/analyses/stack/aliases.rs:617-882]()

### Reaching Definitions Analysis

The `ReachingDefs` analysis [bias-core/src/analyses/dataflow/reaching_definitions.rs:145-165]() computes which definitions reach each program point. It uses a fixed-point worklist algorithm with gen/kill sets:

```mermaid
graph TB
    GKBuilder["GKBuilder<br/>Gen/kill set builder"]
    RDBuilder["RDBuilder<br/>Reaching def propagator"]
    
    subgraph "Gen/Kill Sets"
        GenSets["gen_sets:<br/>IndexMap&lt;Location, Var&gt;"]
        KillSets["kill_sets:<br/>Map&lt;Var, FixedBitSet&gt;"]
    end
    
    subgraph "Per-Block State"
        Incoming["incoming: FixedBitSet<br/>Defs reaching block entry"]
        Outgoing["outgoing: FixedBitSet<br/>Defs reaching block exit"]
    end
    
    subgraph "Worklist Algorithm"
        Initialize["Initialize all blocks"]
        Iterate["Iterate until<br/>fixed point"]
        Merge["Merge predecessor<br/>outgoing sets"]
    end
    
    GKBuilder --> GenSets
    GKBuilder --> KillSets
    
    GenSets --> RDBuilder
    KillSets --> RDBuilder
    
    RDBuilder --> Incoming
    RDBuilder --> Outgoing
    
    Initialize --> Iterate
    Iterate --> Merge
    Merge -->|"Did change?"| Iterate
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `visit_def_at()` | Records definition in gen set, initializes kill set |
| `visit_use()` | (No-op for reaching definitions) |
| `analyse_function()` | Runs worklist algorithm to fixed point |

**Sources:** [bias-core/src/analyses/dataflow/reaching_definitions.rs:98-329]()

### Stack Constant Propagation

The `ReachingStackConsts` analysis [bias-core/src/analyses/stack/reaching_constants.rs:556-677]() propagates constant values through stack locations and registers. It uses the `ConstValue` lattice [bias-core/src/analyses/stack/reaching_constants.rs:17-21]() similar to `StackRefValue`.

```mermaid
graph TB
    ConstValue["ConstValue"]
    
    Top_C["Top<br/>Non-constant"]
    Val_C["Val(BitVec)<br/>Constant value"]
    Bot_C["Bot<br/>Uninitialized"]
    
    Visitor["ReachingStackConstsVisitor<br/>(reaching_constants.rs:172)"]
    
    subgraph "Evaluation"
        EvalExpr["eval_expr()<br/>Abstract interpretation"]
        EvalStmt["eval_stmt()<br/>Statement evaluation"]
        Loads["Handle stack loads"]
        Stores["Handle stack stores"]
    end
    
    ConstValue --> Top_C
    ConstValue --> Val_C
    ConstValue --> Bot_C
    
    Visitor --> EvalExpr
    Visitor --> EvalStmt
    EvalExpr --> Loads
    EvalStmt --> Stores
```

This analysis is critical for resolving indirect jumps and calls that depend on constant values.

**Sources:** [bias-core/src/analyses/stack/reaching_constants.rs:172-677]()

---

## Analysis Integration and Execution

The `AnalysisManager` [bias-core/src/project/analysis.rs]() provides a pluggable framework for registering and executing analyses with dependency resolution.

### Analysis Registration Pattern

```mermaid
graph LR
    Analysis["Analysis trait<br/>(analysis.rs)"]
    AnalysisInfo["AnalysisInfo trait<br/>Metadata"]
    
    Register["register()<br/>or register_with()"]
    Manager["AnalysisManager"]
    
    Analyse["analyse()<br/>Execute all"]
    Context["AnalysisContext<br/>Execution state"]
    
    Analysis --> AnalysisInfo
    Analysis --> Register
    Register --> Manager
    Manager --> Analyse
    Analyse --> Context
```

**Analysis Trait Requirements:**

```rust
// Every analysis must implement:
trait Analysis {
    fn id(&self) -> &Uuid;
    fn analyse(&mut self, project: &mut Project) -> Result<(), AnalysisError>;
}

trait AnalysisInfo {
    const NAME: &'static str;
    const UUID: Uuid;
    const DEPENDENCIES: &'static [AnalysisSchedule];
}
```

**Sources:** [bias-core/src/project/analysis.rs]()

### Dependency Scheduling

Analyses declare dependencies using `AnalysisSchedule`:

| Schedule Type | Meaning |
|---------------|---------|
| `Before(uuid)` | Must run before the specified analysis |
| `After(uuid)` | Must run after the specified analysis |
| `PreferAfter(uuid)` | Should run after if analysis is registered |

The manager topologically sorts analyses based on these constraints before execution.

**Sources:** [bias-core/src/project/analysis.rs]()

---

## Integration with Ghidra Decompiler

The Rust framework integrates with the Ghidra C++ decompiler through the `Lifter` abstraction, which provides access to the Ghidra translation engine while maintaining Rust safety.

### Lifting Pipeline

```mermaid
graph TB
    RawBytes["Raw Binary Bytes<br/>(Memory regions)"]
    
    Lifter["Lifter<br/>(lifter.rs)"]
    Translator["Translator<br/>Ghidra C++ engine"]
    IRBuilderArena["IRBuilderArena<br/>Temporary IR storage"]
    
    InsnInfo["InsnInfo<br/>(insn/mod.rs)"]
    InsnTerm["InsnTerm<br/>Lifted instruction"]
    
    subgraph "Ghidra Components"
        SleighEngine["Sleigh engine<br/>Decoding"]
        PcodeGen["P-code generation<br/>Semantics"]
        FlowInfo["FlowInfo<br/>Control flow"]
    end
    
    RawBytes --> Lifter
    Lifter --> Translator
    Lifter --> IRBuilderArena
    
    Translator --> SleighEngine
    SleighEngine --> PcodeGen
    PcodeGen --> FlowInfo
    
    IRBuilderArena --> InsnInfo
    InsnInfo --> InsnTerm
```

The `InsnInfo` struct [bias-core/src/cfg/insn/mod.rs]() wraps Ghidra's instruction representation and provides Rust-safe access to:
- Decoded instruction bytes and mnemonics
- Lifted IR operations (P-code translated to Rust IR)
- Control flow properties (branches, calls, returns)
- Target addresses for control flow instructions

**Sources:** [bias-core/src/lifter.rs](), [bias-core/src/cfg/insn/mod.rs]()

---

## Summary: Analysis Workflow

The complete analysis workflow follows this sequence:

```mermaid
graph TB
    Binary["Binary Input"]
    Project_New["Project::new()<br/>or from_file()"]
    
    BuildICFG["build_icfg()<br/>ICFGBuilder"]
    
    subgraph "ICFG Construction"
        Sweep["Linear sweep"]
        Blocks["Form blocks"]
        Functions["Recover functions"]
        Tables["Resolve switch tables"]
    end
    
    RegisterAnalyses["register_analysis()<br/>Stack & dataflow"]
    
    subgraph "Analysis Execution"
        StackAnalysis["Stack analyses<br/>(refs, defs, consts)"]
        DataflowAnalysis["Dataflow analyses<br/>(reaching defs, liveness)"]
    end
    
    QueryResults["Query analysis results<br/>get_analysis()"]
    
    Binary --> Project_New
    Project_New --> BuildICFG
    
    BuildICFG --> Sweep
    Sweep --> Blocks
    Blocks --> Functions
    Functions --> Tables
    
    Tables --> RegisterAnalyses
    RegisterAnalyses --> StackAnalysis
    RegisterAnalyses --> DataflowAnalysis
    
    StackAnalysis --> QueryResults
    DataflowAnalysis --> QueryResults
```

1. **Binary Loading**: `Project::new()` or `Project::from_file()` loads the binary and creates memory regions
2. **ICFG Construction**: `ICFGBuilder::build()` performs instruction discovery, block formation, function recovery, and switch resolution
3. **Analysis Registration**: Analyses are registered with the `AnalysisManager` via `register_analysis()`
4. **Analysis Execution**: `Project::analyse()` executes all registered analyses in dependency order
5. **Result Queries**: Analyses results are retrieved via `get_analysis::<T>()` or `try_get_analysis::<T>()`

This modular architecture allows the framework to support both built-in analyses and user-defined custom analyses through the same interface.

**Sources:** [bias-core/src/project/mod.rs:176-227](), [bias-core/src/project/mod.rs:450-490](), [bias-core/src/cfg/icfg.rs:574-651]()

---

