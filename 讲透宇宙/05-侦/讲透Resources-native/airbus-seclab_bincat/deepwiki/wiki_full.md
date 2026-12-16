# Page: BinCAT Overview

# BinCAT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/linux-unit-test-results.yml](.github/workflows/linux-unit-test-results.yml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [Makefile](Makefile)
- [README.md](README.md)
- [doc/install_manual.md](doc/install_manual.md)
- [doc/windows_build.md](doc/windows_build.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.runtests](docker/Dockerfile.runtests)
- [python/install_plugin.py](python/install_plugin.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of BinCAT, a static binary code analysis toolkit designed for reverse engineers and security researchers. BinCAT performs abstract interpretation on binary code to provide value analysis, taint analysis, type reconstruction, and memory safety detection across multiple CPU architectures.

This overview covers the system architecture, core components, and integration points. For detailed configuration parameters, see [Configuration System](#5). For architecture-specific implementation details, see [Architecture Support](#3). For information about extending the analysis domains, see [Extending Analysis Domains](#8.2).

## System Architecture

BinCAT is built as a multi-layered system with an OCaml-based analysis core and Python-based user interfaces. The architecture supports both local and remote analysis execution.

### High-Level System Components

```mermaid
graph TB
    subgraph "User Interfaces"
        IDA["IDA Pro Plugin<br/>bcplugin.py"]
        Web["Web Service<br/>Flask API"]
        CLI["Command Line<br/>bincat executable"]
    end
    
    subgraph "Core Analysis Engine"
        Config["Configuration Parser<br/>INI to OCaml"]
        Decoder["Architecture Decoders<br/>x86/ARM/PPC/RISC-V"]
        Domain["Abstract Domains<br/>Value + Type + Heap"]
        Fixpoint["Fixpoint Engine<br/>Forward/Backward"]
    end
    
    subgraph "Supporting Components"
        Loader["Binary Loaders<br/>ELF/PE/Raw"]
        Memory["Memory Mapping<br/>Sections + Addresses"]
        Stubs["Function Stubs<br/>Library Models"]
    end
    
    IDA --> Config
    Web --> Config
    CLI --> Config
    
    Config --> Decoder
    Config --> Domain
    Decoder --> Fixpoint
    Domain --> Fixpoint
    
    Loader --> Memory
    Memory --> Decoder
    Stubs --> Fixpoint
    
    Fixpoint --> IDA
    Fixpoint --> Web  
    Fixpoint --> CLI
```

The system operates through a three-tier architecture where user interfaces communicate with the OCaml core engine through configuration files and result parsing. The build system coordinates compilation across these components using Make targets defined in the root [Makefile:19-26]().

Sources: [Makefile:19-26](), [README.md:1-40](), [python/install_plugin.py:19-42]()

### Build and Distribution System

```mermaid
graph LR
    subgraph "Source Components"
        OCamlSrc["OCaml Source<br/>ocaml/"]
        PySrc["Python Source<br/>python/"]
        LibSrc["Library Headers<br/>lib/"]
    end
    
    subgraph "Build Targets"
        Make["make all"]  
        Install["make install"]
        IDAUser["make IDAuser"]
        Test["make test"]
    end
    
    subgraph "Distribution"
        LinDist["make lindist<br/>Static Linux Binary"]
        WinDist["make windist<br/>Windows Binary"]
        Docker["Docker Images<br/>Runtime + Tests"]
    end
    
    OCamlSrc --> Make
    PySrc --> Make  
    LibSrc --> Make
    
    Make --> Install
    Make --> IDAUser
    Make --> Test
    
    Install --> LinDist
    Install --> WinDist
    Install --> Docker
```

The build system supports multiple deployment scenarios including local installation, IDA plugin deployment, and containerized execution. The [Makefile:98-111]() defines distribution targets that create standalone binary packages for different platforms.

Sources: [Makefile:19-26](), [Makefile:98-111](), [docker/Dockerfile:1-31](), [.github/workflows/linux-build-and-test.yaml:16-49]()

## Core Analysis Engine

The analysis engine implements abstract interpretation using OCaml functors and modular domains. The core workflow processes binary instructions through architecture-specific decoders into a common intermediate language for abstract domain analysis.

### Abstract Interpretation Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        Binary["Binary File<br/>ELF/PE/Raw"]
        Config["Configuration<br/>.ini file"]
        InitState["Initial State<br/>Registers + Memory"]
    end
    
    subgraph "Decoding Layer"
        Loader["Binary Loader<br/>Memory Mapping"]
        ArchDecoder["Architecture Decoder<br/>x86/ARM/PPC/RISC-V"]
        IL["Intermediate Language<br/>Asm.stmt"]
    end
    
    subgraph "Abstract Domains"
        UnrelT["Unrel.T Interface<br/>Abstract Value Operations"]
        Vector["Vector Domain<br/>Bit-level Analysis"]
        Pointer["Pointer Domain<br/>Memory Addresses"]
        Taint["Taint Domain<br/>Information Flow"]
        Heap["Heap Domain<br/>Memory Safety"]
    end
    
    subgraph "Analysis Engine"
        Interpreter["Interpreter.Make<br/>Fixpoint Iteration"]
        Forward["Forward Analysis<br/>Program Execution"]
        Backward["Backward Analysis<br/>Dependency Tracking"]
        CFA["Control Flow Automaton<br/>State Graph"]
    end
    
    Binary --> Loader
    Config --> InitState
    Loader --> ArchDecoder
    ArchDecoder --> IL
    
    IL --> Interpreter
    InitState --> Interpreter
    
    Vector --> UnrelT
    Pointer --> UnrelT
    Taint --> UnrelT
    Heap --> UnrelT
    UnrelT --> Interpreter
    
    Interpreter --> Forward
    Interpreter --> Backward
    Forward --> CFA
    Backward --> CFA
```

The analysis engine uses a modular domain architecture where different abstract domains can be combined through reduced products. The `Interpreter.Make` functor creates specialized analyzers for different domain combinations.

Sources: [README.md:8-15](), [CHANGELOG:33-46]()

## Architecture Support

BinCAT supports multiple CPU architectures through a modular decoder framework. Each architecture implements instruction decoding, register models, and calling conventions.

### Multi-Architecture Decoder Framework

```mermaid
graph TB
    subgraph "Supported Architectures"
        X86["x86 Decoder<br/>32-bit + 64-bit"]
        ARM["ARM Decoders<br/>ARMv7 + ARMv8 + Thumb"]
        PPC["PowerPC Decoder<br/>32-bit + 64-bit"]  
        RISCV["RISC-V Decoder<br/>RV32I + RV64I"]
    end
    
    subgraph "Common Infrastructure"
        CoreDecoder["Core Decoder Logic<br/>Shared Utilities"]
        CallingConv["Calling Conventions<br/>ABI Support"]
        ImportMgmt["Import Management<br/>External Functions"]
        IL["Common IL<br/>Asm.stmt"]
    end
    
    subgraph "Architecture Features"
        Register["Register Models<br/>Arch-specific"]
        Memory["Memory Models<br/>Segmentation/Paging"]
        Flags["Flag Computation<br/>Condition Codes"]
    end
    
    X86 --> CoreDecoder
    ARM --> CoreDecoder
    PPC --> CoreDecoder
    RISCV --> CoreDecoder
    
    CoreDecoder --> CallingConv
    CoreDecoder --> ImportMgmt
    CoreDecoder --> IL
    
    IL --> Register
    IL --> Memory
    IL --> Flags
```

The decoder framework uses OCaml functors to create modular, reusable components. Each architecture decoder implements a common interface that produces the shared intermediate language `Asm.stmt`.

Sources: [README.md:32-37](), [CHANGELOG:17-25](), [CHANGELOG:56-68]()

## User Interfaces

BinCAT provides three primary user interfaces: an IDA Pro plugin for interactive analysis, a web service for remote analysis, and a command-line interface for batch processing.

### Interface Integration Architecture

```mermaid
graph TB
    subgraph "IDA Pro Integration"
        Plugin["bcplugin.py<br/>Main Plugin Entry"]
        GUI["Qt Forms<br/>Configuration UI"]
        State["Plugin State<br/>Analysis Management"]
        Netnode["IDA Database<br/>Result Storage"]
    end
    
    subgraph "Web Service"
        Flask["Flask Application<br/>HTTP API"]
        FileStore["Binary Storage<br/>SHA256-based"]
        Sandbox["Firejail Sandbox<br/>Secure Execution"]
        NPKGen["NPK Generator<br/>Type Information"]
    end
    
    subgraph "Command Line"
        BincatExe["bincat executable<br/>OCaml Binary"]
        ConfigParser["INI Parser<br/>Configuration Loading"]
        ResultOutput["Result Formatting<br/>Text/JSON Output"]
    end
    
    subgraph "Core Interface"
        LocalAnalyzer["Local Execution<br/>Direct Binary Call"]
        RemoteAnalyzer["Remote Execution<br/>Web API Client"]
        ConfigValidation["Parameter Validation<br/>Type Checking"]
    end
    
    Plugin --> GUI
    Plugin --> State
    State --> Netnode
    GUI --> ConfigValidation
    
    Flask --> FileStore
    Flask --> Sandbox
    Flask --> NPKGen
    
    BincatExe --> ConfigParser
    BincatExe --> ResultOutput
    
    State --> LocalAnalyzer
    State --> RemoteAnalyzer
    Flask --> LocalAnalyzer
    ConfigParser --> ConfigValidation
```

The IDA plugin integrates through `bcplugin.py` which provides the main entry point and GUI integration. The web service uses Flask for HTTP API endpoints and Firejail for sandboxed execution security.

Sources: [python/install_plugin.py:33-35](), [README.md:85-104](), [docker/Dockerfile:27-30]()

## Configuration and Deployment

BinCAT uses INI-format configuration files to specify analysis parameters, target binaries, and execution options. The system supports both local and containerized deployment.

### Configuration Flow

| Component | Configuration Source | Purpose |
|-----------|---------------------|---------|
| Analysis Parameters | `.ini` files | Defines analysis scope, entry points, memory layout |
| IDA Plugin | `$IDAUSR/idabincat/conf` | Plugin settings, remote server URLs |
| Web Service | Environment variables | Flask configuration, sandbox settings |
| Build System | Makefile variables | Compilation flags, installation paths |

### Deployment Options

```mermaid
graph LR
    subgraph "Local Installation"
        MakeInstall["make install<br/>System-wide"]
        IDAInstall["make IDAuser<br/>User-specific IDA"]
        Manual["Manual Build<br/>Development"]
    end
    
    subgraph "Binary Distribution"
        LinuxDist["Linux Binary<br/>Static Executable"]
        WindowsDist["Windows Binary<br/>MinGW Build"]
        Release["GitHub Releases<br/>Pre-built Packages"]
    end
    
    subgraph "Containerized"
        DockerRuntime["Runtime Container<br/>Analysis Server"]
        DockerTest["Test Container<br/>CI/CD Pipeline"]
        RemoteAPI["Remote Analysis<br/>HTTP API"]
    end
    
    MakeInstall --> LinuxDist
    Manual --> WindowsDist
    LinuxDist --> Release
    WindowsDist --> Release
    
    DockerRuntime --> RemoteAPI
    DockerTest --> RemoteAPI
```

The system provides multiple deployment paths to accommodate different use cases from individual reverse engineering to enterprise-scale analysis services.

Sources: [Makefile:28-46](), [README.md:45-82](), [docker/Dockerfile:1-31](), [doc/install_manual.md:70-101]()

## Testing and Validation

BinCAT includes a comprehensive testing framework that validates instruction semantics across all supported architectures by comparing analysis results against actual CPU execution.

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework"
        Pytest["pytest Framework<br/>Test Discovery"]
        Coverage["Coverage Levels<br/>smoke/small/medium/large"]
        Parameterize["Dynamic Parameterization<br/>Instruction Generation"]
    end
    
    subgraph "Architecture Validation"
        X86Test["X86/X64 Tests<br/>CISC Instructions"]
        ARMTest["ARM Tests<br/>ARMv7/ARMv8/Thumb"]
        PPCTest["PowerPC Tests<br/>PPC32/PPC64"]
        RISCVTest["RISC-V Tests<br/>RV32I/RV64I"]
    end
    
    subgraph "Execution Comparison"
        CrossAsm["Cross Assemblers<br/>GNU Toolchain"]
        QEMUEmul["QEMU Emulation<br/>Reference Execution"]
        BinCATExec["BinCAT Analysis<br/>Abstract Execution"]
        StateCompare["State Comparison<br/>Validation Logic"]
    end
    
    Pytest --> Coverage
    Coverage --> Parameterize
    
    Parameterize --> X86Test
    Parameterize --> ARMTest
    Parameterize --> PPCTest
    Parameterize --> RISCVTest
    
    X86Test --> CrossAsm
    ARMTest --> CrossAsm
    PPCTest --> CrossAsm
    RISCVTest --> CrossAsm
    
    CrossAsm --> QEMUEmul
    CrossAsm --> BinCATExec
    QEMUEmul --> StateCompare
    BinCATExec --> StateCompare
```

The testing system uses cross-compilation toolchains to generate test binaries and QEMU for reference execution. Test results validate that BinCAT's abstract interpretation correctly models real CPU behavior.

Sources: [Makefile:48-49](), [.github/workflows/linux-build-and-test.yaml:20-23](), [docker/Dockerfile.runtests:9-17](), [doc/install_manual.md:31-41]()

---

# Page: Core Analysis Engine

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

# Page: Abstract Domains

# Abstract Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/asm.ml](ocaml/src/data-struct/asm.ml)
- [ocaml/src/domains/domain.mli](ocaml/src/domains/domain.mli)
- [ocaml/src/domains/reduced_unrel_typenv_heap.ml](ocaml/src/domains/reduced_unrel_typenv_heap.ml)
- [ocaml/src/domains/unrel.ml](ocaml/src/domains/unrel.ml)
- [ocaml/src/domains/unrels.ml](ocaml/src/domains/unrels.ml)
- [ocaml/src/fixpoint/interpreter.ml](ocaml/src/fixpoint/interpreter.ml)
- [ocaml/src/fixpoint/stubs.ml](ocaml/src/fixpoint/stubs.ml)
- [ocaml/src/utils/exceptions.ml](ocaml/src/utils/exceptions.ml)
- [ocaml/src/utils/log.ml](ocaml/src/utils/log.ml)

</details>



This page covers the abstract domains system in BinCAT, which forms the foundation of the static analysis engine. Abstract domains represent sets of concrete program states using mathematical structures that enable sound overapproximation while maintaining computational tractability.

For information about how these domains are used in the fixpoint interpretation process, see [Fixpoint Interpretation](#2.2). For details on specific value and type domains, see [Value and Type Domains](#2.3).

## Overview

BinCAT's abstract interpretation engine is built around a modular domain architecture that supports:

- **Unrelational domains** that map program variables to abstract values independently
- **K-set domains** that maintain multiple concrete states to improve precision
- **Reduced product domains** that combine value, type, and heap information
- **Taint tracking** for security analysis across all domain types

The domain system provides a common interface defined in `Domain.T` that abstracts over different concrete domain implementations, allowing the analysis engine to work uniformly across various abstraction strategies.

## Domain Architecture

```mermaid
graph TD
    DomainT["Domain.T Interface<br/>Common Domain Operations"]
    
    subgraph "Core Domains"
        UnrelT["Unrel.T Interface<br/>Abstract Value Operations"]
        Vector["Vector Domain<br/>Bit-level Values"]
        Pointer["Pointer Domain<br/>Memory Addresses"]
    end
    
    subgraph "Compositional Domains"
        UnrelMake["Unrel.Make Functor<br/>Maps Variables to Values"]
        UnrelsMake["Unrels.Make Functor<br/>K-set of Unrel States"]
        ReducedProduct["Reduced Product<br/>Unrel × TypEnv × Heap"]
    end
    
    subgraph "Analysis Integration"
        Interpreter["Interpreter.Make<br/>Fixpoint Iteration"]
        Stubs["Stubs.Make<br/>Function Models"]
    end
    
    Vector --> UnrelT
    Pointer --> UnrelT
    UnrelT --> UnrelMake
    UnrelMake --> UnrelsMake
    UnrelsMake --> ReducedProduct
    ReducedProduct --> DomainT
    
    DomainT --> Interpreter
    DomainT --> Stubs
    
    UnrelT -.-> |"Concrete Implementation"| Vector
    UnrelT -.-> |"Concrete Implementation"| Pointer
```

**Sources:** [ocaml/src/domains/domain.mli:21-185](), [ocaml/src/domains/unrel.ml:27-135](), [ocaml/src/domains/unrels.ml:22-30](), [ocaml/src/domains/reduced_unrel_typenv_heap.ml:24-31]()

## Unrel.T Interface

The `Unrel.T` signature defines the core operations for unrelational abstract domains that represent individual abstract values:

```mermaid
graph LR
    subgraph "Value Operations"
        OfWord["of_word<br/>Data.Word.t → t"]
        OfAddr["of_addr<br/>Data.Address.t → t"] 
        ToZ["to_z<br/>t → Z.t"]
        ToChar["to_char<br/>t → char"]
    end
    
    subgraph "Lattice Operations"
        Bot["bot: t"]
        Top["top: t"]
        Join["join<br/>t → t → t"]
        Meet["meet<br/>t → t → t"]
        Widen["widen<br/>t → t → t"]
    end
    
    subgraph "Arithmetic Operations"
        Binary["binary<br/>Asm.binop → t → t → t"]
        Unary["unary<br/>Asm.unop → t → t"]
        Compare["compare<br/>t → Asm.cmp → t → bool"]
    end
    
    subgraph "Bit Operations"
        Extract["extract<br/>t → int → int → t"]
        Concat["concat<br/>t list → t"]
        Combine["combine<br/>t → t → int → int → t"]
    end
    
    subgraph "Taint Operations"
        TaintSources["taint_sources<br/>t → Taint.t"]
        SpanTaint["span_taint<br/>t → Taint.t → t"]
        GetTaint["get_taint<br/>t → Taint.t"]
    end
```

**Sources:** [ocaml/src/domains/unrel.ml:27-132]()

Key operations include:

- **Value construction**: `of_word`, `of_addr` create abstract values from concrete data
- **Lattice operations**: `join`, `meet`, `widen` for combining and extrapolating states  
- **Arithmetic**: `binary`, `unary` operations on abstract values with proper handling of overflow/underflow
- **Bit manipulation**: `extract`, `concat`, `combine` for sub-word operations
- **Taint tracking**: Operations to propagate and query taint information

## Unrelational Domain Functor

The `Unrel.Make` functor constructs unrelational domains that map program locations to abstract values:

```mermaid
graph TD
    subgraph "Environment Structure"
        EnvT["Env.t<br/>Map from Keys to Values"]
        
        subgraph "Environment Keys"
            RegKey["Env.Key.Reg<br/>Register Keys"]
            MemKey["Env.Key.Mem<br/>Memory Address Keys"]
            MemItvKey["Env.Key.Mem_Itv<br/>Memory Interval Keys"]
        end
    end
    
    subgraph "Core Operations"
        SetLval["set<br/>Assign Expression to LValue"]
        EvalExp["eval_exp<br/>Evaluate Expression"]
        MemAccess["get_mem_value<br/>Read from Memory"]
        MemWrite["write_in_memory<br/>Write to Memory"]
    end
    
    subgraph "Domain Operations"
        DomJoin["join<br/>Merge Two Environments"]
        DomMeet["meet<br/>Intersect Two Environments"]
        DomWiden["widen<br/>Extrapolate Two Environments"]
    end
    
    RegKey --> EnvT
    MemKey --> EnvT
    MemItvKey --> EnvT
    
    EnvT --> SetLval
    EnvT --> EvalExp
    EnvT --> MemAccess
    EnvT --> MemWrite
    
    SetLval --> DomJoin
    EvalExp --> DomMeet
    MemAccess --> DomWiden
```

**Sources:** [ocaml/src/domains/unrel.ml:135-953]()

The unrelational domain maintains:
- **Type**: `D.t Env.t` where `D.t` is the abstract value type [ocaml/src/domains/unrel.ml:139]()
- **Register mapping**: Direct mapping from registers to abstract values
- **Memory handling**: Both precise addresses and memory intervals for scalability
- **Expression evaluation**: Recursive evaluation with taint propagation [ocaml/src/domains/unrel.ml:457-571]()

Key memory operations handle both strong updates (single concrete address) and weak updates (multiple possible addresses) [ocaml/src/domains/unrel.ml:686-726]().

## K-Set Domains

The `Unrels.Make` functor implements k-set domains that maintain multiple unrelational states to improve precision:

```mermaid
graph TD
    subgraph "K-Set Structure"
        KSetType["type t = BOT | Val of (U.t * Log.History.t) list"]
        
        subgraph "State Management"
            Merge["merge<br/>Join states when k exceeded"]
            RemoveDuplicates["remove_duplicates<br/>Eliminate redundant states"]
            FilterSubsumed["Filter subsumed states"]
        end
    end
    
    subgraph "Operations"
        KSetJoin["join<br/>Union of state sets"]
        KSetMeet["meet<br/>Pairwise meet of states"]
        KSetWiden["widen<br/>Merge then widen"]
    end
    
    subgraph "Precision Control"
        KBound["`!Config.kset_bound`<br/>Maximum number of states"]
        History["Log.History.t<br/>Track state origins"]
    end
    
    KSetType --> Merge
    KSetType --> RemoveDuplicates
    
    Merge --> KSetJoin
    RemoveDuplicates --> KSetMeet
    FilterSubsumed --> KSetWiden
    
    KBound -.-> |"Controls"| Merge
    History -.-> |"Tracks"| KSetType
```

**Sources:** [ocaml/src/domains/unrels.ml:22-496]()

K-set domains provide:
- **Multiple states**: Track up to `!Config.kset_bound` concrete states [ocaml/src/domains/unrels.ml:158-159]()
- **History tracking**: Each state maintains provenance information via `Log.History.t` [ocaml/src/domains/unrels.ml:25-26]()
- **Automatic merging**: When bound exceeded, all states are joined [ocaml/src/domains/unrels.ml:121-127]()
- **Duplicate elimination**: Subsumption checking removes redundant states [ocaml/src/domains/unrels.ml:178-192]()

## Reduced Product Domain

The reduced product combines three domain components for comprehensive analysis:

```mermaid
graph LR
    subgraph "Domain Components"
        UnrelComp["U.t<br/>Unrels Domain<br/>Value Analysis"]
        TypeComp["T.t<br/>Typenv Domain<br/>Type Information"]  
        HeapComp["H.t<br/>Abstract_heap Domain<br/>Heap Management"]
    end
    
    subgraph "Combined Operations"
        CombinedType["type t = U.t * T.t * H.t"]
        
        subgraph "Coordinated Updates"
            SetWithType["set<br/>Update value + infer type"]
            TypedMemAccess["mem_to_addresses<br/>Check heap validity"]
            HeapAlloc["allocate_on_heap<br/>Track heap regions"]
        end
    end
    
    UnrelComp --> CombinedType
    TypeComp --> CombinedType  
    HeapComp --> CombinedType
    
    CombinedType --> SetWithType
    CombinedType --> TypedMemAccess
    CombinedType --> HeapAlloc
    
    SetWithType -.-> |"Propagates"| TypeComp
    TypedMemAccess -.-> |"Validates"| HeapComp
    HeapAlloc -.-> |"Updates"| UnrelComp
```

**Sources:** [ocaml/src/domains/reduced_unrel_typenv_heap.ml:24-239]()

The reduced product domain:
- **Coordinates updates**: Value assignments trigger type inference [ocaml/src/domains/reduced_unrel_typenv_heap.ml:100-104]()
- **Heap safety**: Memory operations check heap validity [ocaml/src/domains/reduced_unrel_typenv_heap.ml:180]()
- **Type propagation**: Address assignments propagate pointer types [ocaml/src/domains/reduced_unrel_typenv_heap.ml:107-128]()

## Integration with Analysis Engine

The domain system integrates with the fixpoint interpreter through standardized interfaces:

```mermaid
graph TD
    subgraph "Interpreter Integration"
        InterpreterMake["Interpreter.Make<br/>(D: Domain.T)"]
        
        subgraph "Domain Usage"
            UpdateAbstract["update_abstract_value<br/>Apply statements to domain"]
            FilterVertices["filter_vertices<br/>Subsumption checking"]
            CfaIteration["cfa_iteration<br/>Fixpoint computation"]
        end
    end
    
    subgraph "Stub Integration" 
        StubsMake["Stubs.Make<br/>(D: Domain.T)"]
        
        subgraph "Function Modeling"
            ProcessStub["process<br/>Apply function model"]
            SkipFunction["skip<br/>Skip with return value"]
            HeapAllocator["heap_allocator<br/>Model malloc/free"]
        end
    end
    
    subgraph "Domain Interface"
        DomainT["Domain.T<br/>Uniform Interface"]
        
        subgraph "Required Operations"
            DomainSet["set<br/>Variable assignment"]
            DomainCompare["compare<br/>Conditional branching"]
            DomainMemAccess["mem_to_addresses<br/>Pointer analysis"]
        end
    end
    
    InterpreterMake --> UpdateAbstract
    UpdateAbstract --> FilterVertices
    FilterVertices --> CfaIteration
    
    StubsMake --> ProcessStub
    ProcessStub --> SkipFunction
    SkipFunction --> HeapAllocator
    
    DomainT --> DomainSet
    DomainT --> DomainCompare
    DomainT --> DomainMemAccess
    
    InterpreterMake -.-> |"Requires"| DomainT
    StubsMake -.-> |"Requires"| DomainT
```

**Sources:** [ocaml/src/fixpoint/interpreter.ml:23-195](), [ocaml/src/fixpoint/stubs.ml:38-528]()

The integration provides:
- **Uniform interface**: All domains implement `Domain.T` for consistent usage [ocaml/src/domains/domain.mli:21-185]()
- **Fixpoint iteration**: Domains are updated through statement processing [ocaml/src/fixpoint/interpreter.ml:47-81]()
- **Function modeling**: Stubs use domain operations to model library functions [ocaml/src/fixpoint/stubs.ml:44-63]()
- **Widening control**: Configurable thresholds prevent infinite iteration [ocaml/src/fixpoint/interpreter.ml:31-72]()

---

# Page: Fixpoint Interpretation

# Fixpoint Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/cfa.ml](ocaml/src/disassembly/cfa.ml)
- [ocaml/src/disassembly/cfa.mli](ocaml/src/disassembly/cfa.mli)
- [ocaml/src/domains/reduced_unrel_typenv_heap.ml](ocaml/src/domains/reduced_unrel_typenv_heap.ml)
- [ocaml/src/domains/unrels.ml](ocaml/src/domains/unrels.ml)
- [ocaml/src/fixpoint/backward.ml](ocaml/src/fixpoint/backward.ml)
- [ocaml/src/fixpoint/forward.ml](ocaml/src/fixpoint/forward.ml)
- [ocaml/src/fixpoint/stubs.ml](ocaml/src/fixpoint/stubs.ml)
- [ocaml/src/utils/exceptions.ml](ocaml/src/utils/exceptions.ml)
- [ocaml/src/utils/log.ml](ocaml/src/utils/log.ml)

</details>



## Purpose and Scope

This document covers the fixpoint iteration algorithm that forms the core of BinCAT's abstract interpretation engine. The fixpoint interpreter computes abstract states by repeatedly applying transfer functions until convergence, supporting both forward and backward analysis modes. This module orchestrates the interaction between abstract domains ([see 2.1](#2.1)), control flow management, and widening operations to ensure analysis termination.

For information about the specific abstract domains used in the analysis, see [Abstract Domains](#2.1). For details about value and type domains, see [Value and Type Domains](#2.3).

## Fixpoint Iteration Architecture

The fixpoint interpretation system in BinCAT operates through a sophisticated iteration mechanism that manages abstract state propagation across the Control Flow Automaton (CFA). The core algorithm is implemented in the `Core.cfa_iteration` function which coordinates between forward and backward analysis modes.

### Core Iteration Flow

```mermaid
graph TB
    subgraph "Fixpoint Engine"
        CfaIter["Core.cfa_iteration"]
        UpdateAbs["update_abstract_value"]
        FilterVert["filter_vertices"]
    end
    
    subgraph "Analysis Modes"
        ForwardIter["f_iter (forward)"]
        BackwardIter["back_update_abstract_value"]
        Unroll["unroll/back_unroll"]
    end
    
    subgraph "State Management"
        CfaState["Cfa.State.t"]
        WaitingSet["Vertices.Set (waiting)"]
        AbstractVal["state.v (abstract value)"]
        BackVal["state.back_v (backward value)"]
    end
    
    subgraph "Transfer Functions"
        ForwardTrans["forward_process"]
        BackwardTrans["process (backward)"]
        ProcessValue["process_value"]
    end
    
    CfaIter --> UpdateAbs
    CfaIter --> FilterVert
    UpdateAbs --> ForwardIter
    UpdateAbs --> BackwardIter
    
    ForwardIter --> ForwardTrans
    BackwardIter --> BackwardTrans
    
    ForwardTrans --> ProcessValue
    BackwardTrans --> ProcessValue
    
    CfaState --> AbstractVal
    CfaState --> BackVal
    WaitingSet --> CfaState
    
    FilterVert --> WaitingSet
    Unroll --> CfaState
```

**Sources:** [ocaml/src/fixpoint/forward.ml:32-41](), [ocaml/src/fixpoint/backward.ml:27-35](), [ocaml/src/disassembly/cfa.ml:216-217]()

### State Convergence and Widening

The fixpoint algorithm employs widening operators to ensure termination when analyzing loops. States are marked as `final` when widening has been applied, triggering special handling for loop unrolling.

```mermaid
graph LR
    subgraph "State Evolution"
        InitState["Initial State"]
        Iteration["Iterative Updates"]
        Widening["Widening Applied"]
        FinalState["Final State (final=true)"]
    end
    
    subgraph "Termination Conditions"
        Convergence["Value Convergence"]
        MaxIter["Max Iterations"]
        EmptyWaiting["Empty Waiting Set"]
    end
    
    InitState --> Iteration
    Iteration --> Widening
    Widening --> FinalState
    
    Iteration --> Convergence
    Iteration --> MaxIter
    Convergence --> EmptyWaiting
    MaxIter --> EmptyWaiting
    
    FinalState --> |"Loop Unrolling"| InitState
```

**Sources:** [ocaml/src/fixpoint/forward.ml:296-309](), [ocaml/src/fixpoint/backward.ml:176-189](), [ocaml/src/disassembly/cfa.ml:173]()

## Forward Analysis Implementation

Forward analysis in BinCAT propagates abstract states from predecessors to successors, following the natural execution flow of the program. The implementation centers around the `forward_abstract_value` function which applies transfer functions to each statement in sequence.

### Forward Transfer Function Pipeline

| Component | Function | Purpose |
|-----------|----------|---------|
| **Entry Point** | `forward_abstract_value` | Coordinates forward propagation for a state transition |
| **Statement Processing** | `forward_process` | Applies transfer function to individual statements |
| **Value Processing** | `process_value` | Handles complex statements like conditionals and calls |
| **Restriction** | `restrict` | Implements path conditions for conditional branches |

### Statement-Level Transfer Functions

```mermaid
graph TB
    subgraph "Statement Types"
        Assignment["Set(dst, src)"]
        Conditional["If(e, then_stmts, else_stmts)"]
        Jump["Jmp/Call/Return"]
        Directive["Directive(...)"]
    end
    
    subgraph "Transfer Function Dispatch"
        ProcessValue["process_value"]
        ForwardProcess["forward_process"]
        ProcessIf["process_if"]
        Restrict["restrict"]
    end
    
    subgraph "Domain Operations"
        DomainSet["D.set"]
        DomainJoin["D.join"]
        DomainMeet["D.meet"]
        DomainForget["D.forget"]
    end
    
    Assignment --> ProcessValue
    Conditional --> ProcessIf
    Jump --> ForwardProcess
    Directive --> ProcessValue
    
    ProcessValue --> DomainSet
    ProcessIf --> Restrict
    Restrict --> DomainJoin
    Restrict --> DomainMeet
    
    ForwardProcess --> DomainForget
```

**Sources:** [ocaml/src/fixpoint/forward.ml:284-294](), [ocaml/src/fixpoint/forward.ml:249-282](), [ocaml/src/fixpoint/forward.ml:72-106]()

### Conditional Branch Handling

The forward analysis implements precise handling of conditional statements through path-sensitive restriction operations. When encountering an `If` statement, the analysis splits the abstract state based on the branch condition:

```ocaml
let restrict (d: D.t) (e: Asm.bexp) (b: bool): (D.t * Taint.Set.t)
```

This function at [ocaml/src/fixpoint/forward.ml:72-106]() implements the restriction operation that filters the abstract domain based on the boolean expression `e` being true (`b=true`) or false (`b=false`).

**Sources:** [ocaml/src/fixpoint/forward.ml:72-106](), [ocaml/src/fixpoint/forward.ml:241-247]()

## Backward Analysis Implementation

Backward analysis propagates abstract states from successors to predecessors, enabling dependency analysis and dead code detection. The backward transfer functions implement inverse operations to recover pre-states from post-states.

### Backward Transfer Function Architecture

```mermaid
graph TB
    subgraph "Backward Entry Points"
        BackUpdate["back_update_abstract_value"]
        BackProcess["process (backward)"]
        BackSet["back_set"]
    end
    
    subgraph "Inverse Operations"
        AddSub["back_add_sub"]
        InverseAssign["Inverse Assignment"]
        InverseConditional["Inverse Conditional"]
    end
    
    subgraph "State Management"
        BackV["state.back_v"]
        BackTaint["state.back_taint_sources"]
        BackLoop["state.back_loop"]
    end
    
    BackUpdate --> BackProcess
    BackProcess --> BackSet
    BackSet --> AddSub
    
    BackUpdate --> BackV
    BackUpdate --> BackTaint
    BackV --> BackLoop
    
    AddSub --> InverseAssign
    BackProcess --> InverseConditional
```

**Sources:** [ocaml/src/fixpoint/backward.ml:139-173](), [ocaml/src/fixpoint/backward.ml:104-137](), [ocaml/src/fixpoint/backward.ml:86-101]()

### Inverse Transfer Functions

The backward analysis implements inverse transfer functions for common operations. For example, the `back_add_sub` function at [ocaml/src/fixpoint/backward.ml:44-83]() handles the inverse of addition and subtraction operations:

| Forward Operation | Backward Operation |
|------------------|-------------------|
| `dst := e1 + e2` | `e1 := dst - e2` or `e2 := dst - e1` |
| `dst := e1 - e2` | `e1 := dst + e2` or `e2 := e1 - dst` |
| `dst := not e1` | `e1 := not dst` |

Special handling is provided for self-operations like `x := x + x`, which in backward mode becomes a shift operation.

**Sources:** [ocaml/src/fixpoint/backward.ml:44-83](), [ocaml/src/fixpoint/backward.ml:86-101]()

## Control Flow Automaton Integration

The fixpoint interpretation operates over the Control Flow Automaton (CFA), which maintains the graph structure of program states and transitions. Each state in the CFA contains both forward and backward abstract values.

### CFA State Structure

```mermaid
graph LR
    subgraph "Cfa.State.t Fields"
        StateId["id: int"]
        InstrPtr["ip: Data.Address.t"]
        AbstractVal["v: domain"]
        BackVal["back_v: domain option"]
        Final["final: bool"]
        BackLoop["back_loop: bool"]
        ForwardLoop["forward_loop: bool"]
        Stmts["stmts: Asm.stmt list"]
        TaintSrc["taint_sources: Taint.Set.t"]
        BackTaintSrc["back_taint_sources: Taint.Set.t option"]
    end
    
    subgraph "State Transitions"
        Predecessors["Predecessors"]
        Successors["Successors"]
        Branch["branch: bool option"]
    end
    
    AbstractVal --> |"Forward Analysis"| Successors
    BackVal --> |"Backward Analysis"| Predecessors
    Final --> |"Triggers"| ForwardLoop
    Final --> |"Triggers"| BackLoop
    Branch --> |"Conditional"| Successors
```

**Sources:** [ocaml/src/disassembly/cfa.ml:44-59](), [ocaml/src/disassembly/cfa.ml:166-181]()

### Loop Unrolling Mechanism

The fixpoint interpreter implements sophisticated loop unrolling to improve analysis precision. When a state is marked as `final` (widening applied), the unrolling mechanism creates additional copies of loop states:

```mermaid
graph TB
    subgraph "Forward Loop Unrolling"
        FinalState["State (final=true)"]
        NewSucc["new_succ = copy_state"]
        RemoveEdge["remove_successor(v, succ)"]
        AddNewSucc["add_successor(v, new_succ)"]
        AddLoop["add_successor(new_succ, succ)"]
    end
    
    subgraph "Backward Loop Unrolling"
        BackFinal["State (final=true)"]
        NewPred["new_pred = copy_state"]
        RemoveBackEdge["remove_successor(pred, v)"]
        AddNewPred["add_successor(pred, new_pred)"]
        AddBackLoop["add_successor(new_pred, v)"]
    end
    
    FinalState --> NewSucc
    NewSucc --> RemoveEdge
    RemoveEdge --> AddNewSucc
    AddNewSucc --> AddLoop
    
    BackFinal --> NewPred
    NewPred --> RemoveBackEdge
    RemoveBackEdge --> AddNewPred
    AddNewPred --> AddBackLoop
```

**Sources:** [ocaml/src/fixpoint/forward.ml:296-309](), [ocaml/src/fixpoint/backward.ml:176-189]()

## Function Call and Stub Integration

The fixpoint interpreter handles function calls through a sophisticated mechanism that integrates with the stub system ([see related stub documentation](#8.2)). Function calls can be handled through imports, stubs, or direct analysis.

### Call Handling Pipeline

```mermaid
graph TB
    subgraph "Call Detection"
        CallStmt["Call(A addr) / Call(R target)"]
        JmpStmt["Jmp(A addr) / Jmp(R target)"]
        RetStmt["Return"]
    end
    
    subgraph "Resolution Strategy"
        SkipImport["skip_or_import_call"]
        StubProcess["Stubs.process"]
        DirectAnalysis["Direct CFA Analysis"]
    end
    
    subgraph "Function Stack Management"
        FunStack["fun_stack: fun_stack_t"]
        AddToStack["add_to_fun_stack"]
        ProcessRet["process_ret"]
    end
    
    CallStmt --> SkipImport
    JmpStmt --> SkipImport
    RetStmt --> ProcessRet
    
    SkipImport --> StubProcess
    SkipImport --> DirectAnalysis
    
    AddToStack --> FunStack
    ProcessRet --> FunStack
    
    StubProcess --> |"Cleanup Statements"| FunStack
```

**Sources:** [ocaml/src/fixpoint/forward.ml:322-361](), [ocaml/src/fixpoint/forward.ml:410-433](), [ocaml/src/fixpoint/forward.ml:482-490]()

The function stack maintains calling context through the `fun_stack_t` type, which tracks return addresses, unroll tables, and post-call cleanup statements for proper context restoration.

**Sources:** [ocaml/src/fixpoint/forward.ml:44](), [ocaml/src/fixpoint/forward.ml:425](), [ocaml/src/fixpoint/stubs.ml:422-446]()

---

# Page: Value and Type Domains

# Value and Type Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/types.ml](ocaml/src/data-struct/types.ml)
- [ocaml/src/domains/env.ml](ocaml/src/domains/env.ml)
- [ocaml/src/domains/pointer.ml](ocaml/src/domains/pointer.ml)
- [ocaml/src/domains/reduced_unrel_typenv.ml](ocaml/src/domains/reduced_unrel_typenv.ml)
- [ocaml/src/domains/typenv.ml](ocaml/src/domains/typenv.ml)
- [ocaml/src/domains/vector.ml](ocaml/src/domains/vector.ml)

</details>



This document covers the core abstract domains used in BinCAT's analysis engine for representing program values, pointer relationships, and type information. These domains form the foundation of BinCAT's abstract interpretation framework, providing precise modeling of bit-level operations, memory addresses, and C-style type information.

For information about the higher-level abstract domain interfaces and k-set domains, see [Abstract Domains](#2.1). For details on how these domains integrate with the fixpoint iteration process, see [Fixpoint Interpretation](#2.2).

## Domain Architecture Overview

BinCAT's value and type domains are organized in a hierarchical structure that supports composition and modularity. The core domains include vector domains for bit-level analysis, pointer domains for memory modeling, and type environment domains for C-type reconstruction.

```mermaid
graph TB
    subgraph "Value Domains"
        ValSig["Vector.Val<br/>Signature"]
        VectorT["Vector.T<br/>Bit-level Arrays"]
        PointerT["Pointer.T<br/>Region + Offset"]
    end
    
    subgraph "Type Domains"
        TypesT["Types.t<br/>C Type Representation"]
        TypenvT["Typenv.t<br/>Address → Type Map"]
        EnvT["Env.t<br/>Generic Key-Value Map"]
    end
    
    subgraph "Reduced Products"
        UnrelT["Unrel.T<br/>Unrelational Interface"]
        ReducedUT["Reduced_unrel_typenv<br/>Value × Type Product"]
    end
    
    subgraph "Analysis Integration"
        DomainT["Domain.T<br/>Analysis Interface"]
        InterpreterMake["Interpreter.Make<br/>Fixpoint Engine"]
    end
    
    ValSig --> VectorT
    VectorT --> PointerT
    PointerT --> UnrelT
    
    TypesT --> TypenvT
    EnvT --> TypenvT
    
    UnrelT --> ReducedUT
    TypenvT --> ReducedUT
    
    ReducedUT --> DomainT
    DomainT --> InterpreterMake
    
    classDef valueDomain fill:#e3f2fd
    classDef typeDomain fill:#f1f8e9
    classDef product fill:#fce4ec
    classDef integration fill:#fff3e0
    
    class ValSig,VectorT,PointerT valueDomain
    class TypesT,TypenvT,EnvT typeDomain
    class UnrelT,ReducedUT product
    class DomainT,InterpreterMake integration
```

Sources: [ocaml/src/domains/vector.ml:1-962](), [ocaml/src/domains/pointer.ml:1-273](), [ocaml/src/domains/reduced_unrel_typenv.ml:1-193](), [ocaml/src/domains/typenv.ml:1-126]()

## Vector Domain Implementation

The vector domain provides bit-level precision for analyzing binary operations. It implements arrays of abstract bit values with comprehensive support for arithmetic, logical, and bit manipulation operations.

### Vector Domain Interface

The `Vector.T` module signature defines the core operations for bit-vector analysis:

```mermaid
graph TD
    subgraph "Vector.T Operations"
        CreateOps["Creation Operations<br/>• top(int)<br/>• of_word(Word.t)<br/>• of_config(Config.cvalue)"]
        ArithOps["Arithmetic Operations<br/>• binary(binop)<br/>• unary(unop)<br/>• add, sub, mul, div"]
        BitOps["Bit Operations<br/>• logand, logor, xor<br/>• extract(low, up)<br/>• combine(v1, v2, l, u)"]
        CompOps["Comparison Operations<br/>• compare(cmp)<br/>• is_subset<br/>• to_z, to_char"]
    end
    
    subgraph "Implementation Details"
        ArrayImpl["Array Implementation<br/>V.t array<br/>Big-endian bit order"]
        ValInterface["V: Vector.Val<br/>Abstract bit operations"]
        TaintSupport["Taint Tracking<br/>• taint_sources<br/>• span_taint<br/>• forget_taint"]
    end
    
    CreateOps --> ArrayImpl
    ArithOps --> ArrayImpl
    BitOps --> ArrayImpl
    CompOps --> ArrayImpl
    
    ArrayImpl --> ValInterface
    ArrayImpl --> TaintSupport
```

The vector domain is implemented as an array where `v[0]` represents the most significant bit and `v[Array.length v - 1]` represents the least significant bit.

Sources: [ocaml/src/domains/vector.ml:157-256](), [ocaml/src/domains/vector.ml:258-961]()

### Key Vector Operations

The vector domain provides several categories of operations:

| Operation Category | Key Functions | Purpose |
|-------------------|---------------|---------|
| **Arithmetic** | `add`, `sub`, `mul`, `div`, `imul`, `idiv` | Signed/unsigned arithmetic with carry/borrow |
| **Bitwise** | `logand`, `logor`, `xor`, `lognot` | Logical operations on bit vectors |
| **Shifts** | `shl`, `shr`, `ishl`, `ishr` | Left/right shifts with zero/sign extension |
| **Comparison** | `lt`, `leq`, `compare` | Signed/unsigned comparisons |
| **Extraction** | `extract`, `combine`, `concat` | Bit-level manipulation and composition |

Sources: [ocaml/src/domains/vector.ml:688-703](), [ocaml/src/domains/vector.ml:446-488](), [ocaml/src/domains/vector.ml:933-961]()

## Pointer Domain Implementation

The pointer domain extends the vector domain with region information to model memory addresses and pointer arithmetic safely.

### Pointer Structure

```mermaid
graph LR
    subgraph "Pointer.t Values"
        BOT["BOT<br/>Undefined pointer"]
        TOP["TOP<br/>Imprecise pointer"]
        Val["Val(region, offset)<br/>• region: Address.region<br/>• offset: Vector.t"]
    end
    
    subgraph "Address Regions"
        Global["Global<br/>Universal region"]
        Stack["Stack<br/>Stack region"]
        Heap["Heap<br/>Heap region"]
        Data["Data<br/>Data section"]
    end
    
    subgraph "Operations"
        PtrArith["Pointer Arithmetic<br/>• binary(Add/Sub)<br/>• combine, extract"]
        PtrComp["Pointer Comparison<br/>• Same region: delegate to Vector<br/>• Different region: NEQ only"]
        PtrConv["Conversions<br/>• of_addr, of_word<br/>• to_addresses"]
    end
    
    Val --> Global
    Val --> Stack  
    Val --> Heap
    Val --> Data
    
    Val --> PtrArith
    Val --> PtrComp
    Val --> PtrConv
```

Sources: [ocaml/src/domains/pointer.ml:23-28](), [ocaml/src/domains/pointer.ml:139-157](), [ocaml/src/domains/pointer.ml:163-174]()

### Pointer Operations and Region Handling

The pointer domain enforces region safety by restricting operations between pointers from different regions:

- **Same Region**: Operations delegate to the underlying vector domain
- **Different Regions**: Most operations return `BOT`, except inequality comparisons
- **Global Region**: Acts as a universal region that can combine with any other region

Sources: [ocaml/src/domains/pointer.ml:82-104](), [ocaml/src/domains/pointer.ml:139-157]()

## Type Environment Domain

The type environment domain (`Typenv`) provides abstract type reconstruction capabilities by maintaining mappings from memory addresses and registers to C-style type information.

### Type System Structure

```mermaid
graph TB
    subgraph "Types.t Representation"
        TypeT["T(TypedC.typ)<br/>Concrete C type"]
        TypeBOT["BOT<br/>Inconsistent type"]
        TypeUNKNOWN["UNKNOWN<br/>No type info"]
    end
    
    subgraph "Typenv.t Environment"
        TypenvBOT["BOT<br/>Inconsistent env"]
        TypenvVal["Val(Env.t)<br/>Key → Types.t map"]
    end
    
    subgraph "Environment Keys"
        RegKey["Reg(Register.t)<br/>Register types"]
        MemKey["Mem(Address.t)<br/>Memory location types"] 
        MemItvKey["Mem_Itv(low, high)<br/>Address range types"]
    end
    
    TypeT --> TypenvVal
    TypeBOT --> TypenvVal
    TypeUNKNOWN --> TypenvVal
    
    TypenvVal --> RegKey
    TypenvVal --> MemKey
    TypenvVal --> MemItvKey
    
    classDef types fill:#e8f5e8
    classDef env fill:#e3f2fd
    classDef keys fill:#fff3e0
    
    class TypeT,TypeBOT,TypeUNKNOWN types
    class TypenvBOT,TypenvVal env
    class RegKey,MemKey,MemItvKey keys
```

Sources: [ocaml/src/data-struct/types.ml:22-26](), [ocaml/src/domains/typenv.ml:23-26](), [ocaml/src/domains/env.ml:20-52]()

### Type Operations

The type environment supports standard lattice operations with special handling for type consistency:

| Operation | Behavior |
|-----------|----------|
| **Join** | Returns `UNKNOWN` for incompatible types, preserves compatible types |
| **Meet** | Returns `BOT` for incompatible types, intersects compatible types |
| **Type Setting** | Maps registers/addresses to specific C types |
| **Type Lookup** | Returns `UNKNOWN` for unmapped keys |

Sources: [ocaml/src/data-struct/types.ml:36-47](), [ocaml/src/domains/typenv.ml:95-114]()

## Reduced Product Domain

The `Reduced_unrel_typenv` module implements a reduced product that combines unrelational value analysis with type environment tracking, enabling simultaneous value and type analysis.

### Reduced Product Structure

```mermaid
graph TD
    subgraph "Reduced_unrel_typenv.t"
        Product["(U.t × T.t)<br/>Value env × Type env"]
    end
    
    subgraph "Unrelational Component"
        UnrelEnv["U.t<br/>Unrel.Make(D)"]
        ValueOps["Value Operations<br/>• set, copy<br/>• arithmetic, logic<br/>• memory access"]
    end
    
    subgraph "Type Component" 
        TypeEnv["T.t<br/>Typenv.t"]
        TypeOps["Type Operations<br/>• type_of_exp<br/>• set_type<br/>• type propagation"]
    end
    
    subgraph "Coordination"
        TypeInfer["Type Inference<br/>• Infer types from operations<br/>• Update type env on assignment"]
        Reduction["Domain Reduction<br/>• Maintain consistency<br/>• Prune impossible states"]
    end
    
    Product --> UnrelEnv
    Product --> TypeEnv
    
    UnrelEnv --> ValueOps
    TypeEnv --> TypeOps
    
    ValueOps --> TypeInfer
    TypeOps --> TypeInfer
    TypeInfer --> Reduction
```

Sources: [ocaml/src/domains/reduced_unrel_typenv.ml:24-29](), [ocaml/src/domains/reduced_unrel_typenv.ml:78-101]()

### Type Inference Integration

The reduced product automatically infers and propagates type information during value operations:

```mermaid
graph LR
    subgraph "Assignment: lval := exp"
        SetOp["set(lval, exp)"]
        ValueUpdate["Update value env<br/>U.set(lval, exp)"]
        TypeInfer["Infer exp type<br/>type_of_exp(exp)"]
        TypeUpdate["Update type env<br/>set_type(lval, typ)"]
    end
    
    SetOp --> ValueUpdate
    SetOp --> TypeInfer
    TypeInfer --> TypeUpdate
    ValueUpdate --> TypeUpdate
    
    subgraph "Type Inference Rules"
        RegType["Register: T.of_key(Reg r)"]
        MemType["Memory: T.of_key(Mem addr)<br/>if unique address"]
        DefaultType["Default: Types.UNKNOWN"]
    end
    
    TypeInfer --> RegType
    TypeInfer --> MemType
    TypeInfer --> DefaultType
```

Sources: [ocaml/src/domains/reduced_unrel_typenv.ml:63-77](), [ocaml/src/domains/reduced_unrel_typenv.ml:94-101]()

## Integration with Analysis Engine

These domains integrate with BinCAT's analysis engine through the `Domain.T` interface, which provides the necessary operations for fixpoint iteration and program analysis.

### Domain Interface Implementation

```mermaid
graph TB
    subgraph "Domain.T Interface"
        DomainOps["Core Operations<br/>• init, bot, is_bot<br/>• join, meet, widen<br/>• is_subset"]
        StateOps["State Operations<br/>• set, copy<br/>• add_register, remove_register<br/>• forget_lval"]
        AnalysisOps["Analysis Operations<br/>• compare, mem_to_addresses<br/>• taint operations<br/>• configuration loading"]
    end
    
    subgraph "Implementation Delegation"
        ValueDomain["Value Operations<br/>→ Unrel.Make(Pointer.Make(Vector.Make))"]
        TypeDomain["Type Operations<br/>→ Typenv operations"]
        Coordination["Coordination<br/>→ Reduced product logic"]
    end
    
    DomainOps --> ValueDomain
    StateOps --> ValueDomain
    AnalysisOps --> ValueDomain
    
    DomainOps --> TypeDomain
    StateOps --> TypeDomain
    
    ValueDomain --> Coordination
    TypeDomain --> Coordination
```

This integration allows the analysis engine to work with rich value and type information while maintaining the abstract interpretation framework's modularity and precision.

Sources: [ocaml/src/domains/reduced_unrel_typenv.ml:24-192](), [ocaml/src/domains/vector.ml:157-256](), [ocaml/src/domains/pointer.ml:23-273]()

---

# Page: Taint Analysis

# Taint Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/taint.ml](ocaml/src/data-struct/taint.ml)
- [ocaml/src/domains/bit.ml](ocaml/src/domains/bit.ml)
- [ocaml/src/domains/pointer.ml](ocaml/src/domains/pointer.ml)
- [ocaml/src/domains/reduced_bit_tainting.ml](ocaml/src/domains/reduced_bit_tainting.ml)
- [ocaml/src/domains/vector.ml](ocaml/src/domains/vector.ml)

</details>



## Purpose and Scope

The taint analysis system in BinCAT tracks information flow through binary programs to identify how untrusted data propagates through computations. This capability is essential for security analysis, allowing analysts to determine if untrusted inputs can influence critical program behavior such as control flow decisions or memory accesses.

The taint system operates at the bit level, maintaining precise taint information for each bit of data as it flows through arithmetic operations, memory accesses, and function calls. For general abstract domain concepts, see [Abstract Domains](#2.1). For information about value representation, see [Value and Type Domains](#2.3).

## Taint Source Management

### Taint Source Identity

Each taint source is identified by a unique integer ID generated through the `Src` module. Sources represent different origins of untrusted data, such as user input, network data, or file contents.

```mermaid
graph TD
    subgraph "Taint Source Types"
        TaintedSrc["Tainted(id)"]
        MaybeSrc["Maybe(id)"]
    end
    
    subgraph "Source Generation"
        CurrentId["current_id: ref"]
        NewSrc["new_src()"]
        Clear["clear()"]
    end
    
    CurrentId --> NewSrc
    NewSrc --> TaintedSrc
    NewSrc --> MaybeSrc
    Clear --> CurrentId
```

The system distinguishes between two levels of taint certainty:
- `Tainted id`: Data is definitely tainted by source `id`
- `Maybe id`: Data is possibly tainted by source `id`

Sources: [ocaml/src/data-struct/taint.ml:20-57]()

### Source Set Operations

Taint sources are managed through the `SrcSet` module, which provides set operations with custom predicates for handling the distinction between definite and possible taint.

```mermaid
graph LR
    subgraph "Set Operations"
        Union["union_on_predicate"]
        Inter["inter_on_predicate"]
        JoinPred["join_predicate"]
        InterPred["inter_predicate"]
    end
    
    JoinPred --> Union
    InterPred --> Inter
    
    Union --> |"Maybe dominates"| JoinResult["Join Result"]
    Inter --> |"Tainted dominates"| InterResult["Intersection Result"]
```

Sources: [ocaml/src/data-struct/taint.ml:103-134]()

## Taint Value Lattice

### Lattice Structure

The taint lattice consists of four levels representing different states of taint information:

```mermaid
graph TD
    TOP["TOP (Unknown taint)"]
    SrcSet["S(sources) (Set of taint sources)"]
    U["U (Untainted)"]
    BOT["BOT (Undefined)"]
    
    TOP --> SrcSet
    TOP --> U
    SrcSet --> BOT
    U --> BOT
```

The partial order follows: `BOT ⊑ U ⊑ TOP` and `BOT ⊑ S(sources) ⊑ TOP`

Sources: [ocaml/src/data-struct/taint.ml:68-73]()

### Lattice Operations

The taint domain implements standard abstract domain operations with specialized behavior for information flow tracking:

| Operation | Purpose | Key Behavior |
|-----------|---------|-------------|
| `join` | Upper bound | Combines taint sources, U+S→TOP |
| `meet` | Lower bound | Intersection of sources |
| `logor` | Logical OR | Preserves untainted when appropriate |
| `logand` | Logical AND | Results in untainted for disjoint sources |

Sources: [ocaml/src/data-struct/taint.ml:111-157]()

## Reduced Product Domain

### Bit-Level Taint Tracking

The `reduced_bit_tainting` module implements a reduced product between bit values and taint information, enabling precise tracking of how individual bits become tainted through computations.

```mermaid
graph TD
    subgraph "Reduced Product Structure"
        BitValue["Bit.t (ZERO|ONE|TOP)"]
        TaintValue["Taint.t (BOT|U|S|TOP)"]
        Product["(Bit.t * Taint.t)"]
    end
    
    BitValue --> Product
    TaintValue --> Product
    
    subgraph "Operations"
        Add["add(v1,t1) (v2,t2)"]
        Xor["xor(v1,t1) (v2,t2)"]
        LogAnd["logand(v1,t1) (v2,t2)"]
    end
    
    Product --> Add
    Product --> Xor
    Product --> LogAnd
```

The reduced product maintains both the concrete bit value and its taint status, with operations combining both components appropriately.

Sources: [ocaml/src/domains/reduced_bit_tainting.ml:27-140]()

### Taint Propagation Rules

Arithmetic and logical operations propagate taint according to information flow semantics:

- **Addition/Subtraction**: Result taint is union of operand taints
- **Logical Operations**: Optimizations preserve untainted status when possible
- **Comparison**: Only bit values matter, taint is ignored for comparison results

Sources: [ocaml/src/domains/reduced_bit_tainting.ml:49-136]()

## Vector-Level Taint Operations

### Taint Configuration

The vector domain supports initializing tainted values from configuration specifications, allowing analysts to mark specific memory regions or values as tainted sources.

```mermaid
graph TD
    subgraph "Configuration Types"
        TBytes["TBytes(bytes, id)"]
        TMask["TMask(value, mask, id)"]
        TaintAll["Taint_all(id)"]
        TaintNone["Taint_none"]
    end
    
    subgraph "Vector Operations"
        TaintOfConfig["taint_of_config"]
        SpanTaint["span_taint"]
        GetTaint["get_taint"]
        ForgetTaint["forget_taint"]
    end
    
    TBytes --> TaintOfConfig
    TMask --> TaintOfConfig
    TaintAll --> TaintOfConfig
    TaintNone --> TaintOfConfig
    
    TaintOfConfig --> SpanTaint
    SpanTaint --> GetTaint
    GetTaint --> ForgetTaint
```

Sources: [ocaml/src/domains/vector.ml:790-889]()

### Taint Aggregation

Vector operations provide different strategies for combining taint information across multiple bits:

- `get_minimal_taint`: Returns the minimal taint across all bits
- `taint_sources`: Combines all taint sources with logical OR
- `get_taint`: Alias for `taint_sources`

Sources: [ocaml/src/domains/vector.ml:953-956]()

## Pointer Domain Taint Support

### Memory Address Tainting

The pointer domain extends taint tracking to memory addresses, maintaining taint information for both the base region and offset components of pointers.

```mermaid
graph LR
    subgraph "Pointer Structure"
        Region["Address.region"]
        Offset["Vector.t (with taint)"]
        PointerVal["Val(region, offset)"]
    end
    
    Region --> PointerVal
    Offset --> PointerVal
    
    subgraph "Taint Operations"
        PtrTaint["taint"]
        PtrUntaint["untaint"] 
        PtrSpanTaint["span_taint"]
        PtrGetTaint["get_taint"]
    end
    
    PointerVal --> PtrTaint
    PointerVal --> PtrUntaint
    PointerVal --> PtrSpanTaint
    PointerVal --> PtrGetTaint
```

The pointer domain delegates taint operations to the underlying vector domain for the offset component while preserving the region information.

Sources: [ocaml/src/domains/pointer.ml:67-271]()

## Integration with Analysis Engine

### Domain Interface Compliance

The taint system integrates with BinCAT's analysis engine through the standard domain interfaces:

- `Vector.Val` interface provides bit-level taint operations
- `Vector.T` interface provides vector-level taint operations  
- `Unrel.T` interface provides unrelational domain operations

Each domain level implements the required taint methods (`taint`, `untaint`, `get_taint`, `forget_taint`) ensuring consistent taint propagation throughout the analysis.

```mermaid
graph TD
    subgraph "Domain Hierarchy"
        UnrelT["Unrel.T Interface"]
        VectorT["Vector.T Interface"]
        VectorVal["Vector.Val Interface"]
    end
    
    subgraph "Taint Methods"
        TaintMethod["taint()"]
        UntaintMethod["untaint()"]
        GetTaintMethod["get_taint()"]
        ForgetTaintMethod["forget_taint()"]
    end
    
    VectorVal --> VectorT
    VectorT --> UnrelT
    
    UnrelT --> TaintMethod
    UnrelT --> UntaintMethod
    UnrelT --> GetTaintMethod
    UnrelT --> ForgetTaintMethod
```

Sources: [ocaml/src/domains/vector.ml:26-155](), [ocaml/src/domains/pointer.ml:23-272]()

### Configuration Integration

The taint system supports configuration-driven initialization through the Config module, allowing analysts to specify taint sources in analysis configuration files. This enables automated marking of specific memory regions, function parameters, or data structures as tainted without manual intervention.

Sources: [ocaml/src/domains/vector.ml:758-889](), [ocaml/src/domains/pointer.ml:189-194]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/armv7.ml](ocaml/src/disassembly/armv7.ml)
- [ocaml/src/disassembly/armv8A.ml](ocaml/src/disassembly/armv8A.ml)
- [ocaml/src/disassembly/core_x86.ml](ocaml/src/disassembly/core_x86.ml)
- [ocaml/src/disassembly/decodeutils.ml](ocaml/src/disassembly/decodeutils.ml)
- [ocaml/src/disassembly/powerpcImports.ml](ocaml/src/disassembly/powerpcImports.ml)
- [ocaml/src/disassembly/riscVImports.ml](ocaml/src/disassembly/riscVImports.ml)
- [ocaml/src/disassembly/risc_v.ml](ocaml/src/disassembly/risc_v.ml)
- [ocaml/src/disassembly/x64Imports.ml](ocaml/src/disassembly/x64Imports.ml)

</details>



## Purpose and Scope

This page describes BinCAT's multi-architecture support system, which enables binary analysis across different processor architectures including x86/x64, ARM (ARMv7/ARMv8), PowerPC, and RISC-V. The architecture support framework provides a unified interface for instruction decoding, register modeling, and calling convention handling while maintaining architecture-specific semantics.

For information about the core abstract interpretation engine that processes the decoded instructions, see [Core Analysis Engine](#2). For details about configuration of architecture-specific analysis parameters, see [Configuration System](#5).

## Architecture Support Framework

BinCAT implements architecture support through a modular decoder framework where each architecture provides a standardized interface while maintaining its specific instruction semantics and register models.

### Decoder Module Structure

```mermaid
graph TB
    subgraph "Architecture Interface"
        Make["Make(Domain)(Stubs)"]
        CtxType["ctx_t type"]
        State["state record"]
        Decode["decode function"]
    end
    
    subgraph "x86/x64 Implementation"
        X86Make["core_x86.Make"]
        X86Ctx["ictx_t (segmentation)"]
        X86State["x86 state"]
        X86Decode["x86 instruction decode"]
    end
    
    subgraph "ARM Implementation" 
        ARMv7Make["armv7.Make"]
        ARMv8Make["armv8A.Make"]
        ARMCtx["unit ctx_t"]
        ARMState["ARM state"]
        ARMDecode["ARM instruction decode"]
    end
    
    subgraph "RISC-V Implementation"
        RVMake["risc_v.Make(Isa)"]
        RVCtx["unit ctx_t"]
        RVState["RISC-V state"]
        RVDecode["RISC-V instruction decode"]
    end
    
    subgraph "PowerPC Implementation"
        PPCMake["powerpc.Make"]
        PPCCtx["unit ctx_t"]
        PPCState["PowerPC state"]
        PPCDecode["PowerPC instruction decode"]
    end
    
    Make --> X86Make
    Make --> ARMv7Make
    Make --> ARMv8Make
    Make --> RVMake
    Make --> PPCMake
    
    CtxType --> X86Ctx
    CtxType --> ARMCtx
    CtxType --> RVCtx
    CtxType --> PPCCtx
    
    State --> X86State
    State --> ARMState
    State --> RVState
    State --> PPCState
    
    Decode --> X86Decode
    Decode --> ARMDecode
    Decode --> RVDecode
    Decode --> PPCDecode
```

Each architecture decoder implements the same functor signature `Make(Domain: Domain.T)(Stubs: Stubs.T)` but provides architecture-specific implementations of instruction parsing, register modeling, and semantic translation to the intermediate language.

Sources: [ocaml/src/disassembly/armv7.ml:24-25](), [ocaml/src/disassembly/armv8A.ml:25-26](), [ocaml/src/disassembly/core_x86.ml:148-149](), [ocaml/src/disassembly/risc_v.ml:31-32]()

### Common Decoder Infrastructure

```mermaid
graph LR
    subgraph "Shared Utilities"
        DecodeUtils["decodeutils.ml"]
        Constants["const, const1, const0"]
        SignExt["sign_extension"]
        Carry["carry_stmts"]
        Overflow["overflow_stmts"]
        MSB["msb_expr, msb_reg"]
    end
    
    subgraph "Architecture Decoders"
        X86["core_x86.ml"]
        ARM7["armv7.ml"] 
        ARM8["armv8A.ml"]
        RISCV["risc_v.ml"]
        PPC["powerpc.ml"]
    end
    
    DecodeUtils --> X86
    DecodeUtils --> ARM7
    DecodeUtils --> ARM8
    DecodeUtils --> RISCV
    DecodeUtils --> PPC
    
    Constants --> X86
    Constants --> ARM7
    Constants --> ARM8
    Constants --> RISCV
    
    SignExt --> ARM7
    SignExt --> ARM8
    SignExt --> RISCV
    
    Carry --> X86
    Carry --> ARM7
    Carry --> ARM8
    
    Overflow --> X86
    Overflow --> ARM7
    Overflow --> ARM8
```

The `decodeutils.ml` module provides common functionality used across all architecture decoders, including constant generation, sign extension, and flag computation utilities.

Sources: [ocaml/src/disassembly/decodeutils.ml:8-16](), [ocaml/src/disassembly/decodeutils.ml:41-52](), [ocaml/src/disassembly/decodeutils.ml:66-91]()

## Instruction Processing Pipeline

### Decode to Intermediate Language

```mermaid
graph TD
    subgraph "Input"
        Binary["Binary Instructions"]
        Buffer["Instruction Buffer"]
        Address["Current Address"]
    end
    
    subgraph "Architecture Decoder"
        Parse["Instruction Parsing"]
        Fields["Field Extraction"]
        Semantics["Semantic Translation"]
    end
    
    subgraph "Intermediate Language"
        Stmts["Asm.stmt list"]
        Set["Set operations"]
        BinOp["Binary operations"]
        Jmp["Control flow"]
        Call["Function calls"]
    end
    
    subgraph "Analysis Engine"
        CFA["Control Flow Automaton"]
        Domain["Abstract Domains"]
        Fixpoint["Fixpoint Iteration"]
    end
    
    Binary --> Buffer
    Buffer --> Parse
    Address --> Parse
    
    Parse --> Fields
    Fields --> Semantics
    
    Semantics --> Stmts
    Stmts --> Set
    Stmts --> BinOp
    Stmts --> Jmp
    Stmts --> Call
    
    Set --> CFA
    BinOp --> CFA
    Jmp --> CFA
    Call --> CFA
    
    CFA --> Domain
    Domain --> Fixpoint
```

Each architecture decoder transforms native instructions into a common intermediate language (`Asm.stmt`) that the analysis engine can process uniformly across architectures.

Sources: [ocaml/src/disassembly/armv7.ml:316-333](), [ocaml/src/disassembly/armv8A.ml:187-190](), [ocaml/src/disassembly/risc_v.ml:235-238]()

### Register and Flag Modeling

| Architecture | Register Model | Flag Handling | Special Features |
|--------------|----------------|---------------|------------------|
| x86/x64 | `register_tbl` hash table | Individual flag registers (`fcf`, `fzf`, `fsf`, etc.) | Segment registers, REX prefixes |
| ARMv7 | Named registers (`r0`-`r15`, `sp`, `lr`, `pc`) | Condition flags (`nflag`, `zflag`, `cflag`, `vflag`) | Thumb mode support, IT state |
| ARMv8-A | 64-bit registers (`x0`-`x30`, `sp`, `xzr`) | NZCV flags | Zero register handling, 32/64-bit operations |
| RISC-V | `x0`-`x31` with ABI names | No architectural flags | Hardware zero register (`x0`) |
| PowerPC | `r0`-`r31`, condition register | Condition register fields | Link register, count register |

Sources: [ocaml/src/disassembly/core_x86.ml:158-177](), [ocaml/src/disassembly/armv7.ml:38-63](), [ocaml/src/disassembly/armv8A.ml:38-77](), [ocaml/src/disassembly/risc_v.ml:70-108]()

## Architecture-Specific Implementation

### x86/x64 Architecture Support

```mermaid
graph TB
    subgraph "x86 Core Module"
        CoreX86["core_x86.Make"]
        X86Arch["X86(Domain)(Stubs)"]
        X64Arch["X64(Domain)(Stubs)"]
    end
    
    subgraph "x86 Features"
        Segmentation["Segment Management"]
        GDT["GDT/LDT Tables"]
        REXPrefix["REX Prefix Handling"]
        Operands["Operand Size Control"]
    end
    
    subgraph "x86 Registers"
        GPR["General Purpose (eax-edi)"]
        Flags["EFLAGS Components"]
        Segment["Segment Registers (cs,ds,ss,es,fs,gs)"]
        XMM["XMM Registers (xmm0-xmm7)"]
    end
    
    subgraph "x64 Extensions"
        ExtRegs["Extended Registers (r8-r15)"]
        ExtXMM["Extended XMM (xmm8-xmm15)"]
        WideOps["64-bit Operations"]
        FSGSBase["FS/GS Base Registers"]
    end
    
    CoreX86 --> X86Arch
    CoreX86 --> X64Arch
    
    X86Arch --> Segmentation
    X86Arch --> GPR
    X86Arch --> Flags
    X86Arch --> Segment
    X86Arch --> XMM
    
    X64Arch --> REXPrefix
    X64Arch --> ExtRegs
    X64Arch --> ExtXMM
    X64Arch --> WideOps
    X64Arch --> FSGSBase
```

The x86/x64 implementation in `core_x86.ml` provides the most complex architecture support due to legacy compatibility requirements and segmentation features.

Sources: [ocaml/src/disassembly/core_x86.ml:148-226](), [ocaml/src/disassembly/core_x86.ml:229-335]()

### ARM Architecture Variants

```mermaid
graph LR
    subgraph "ARMv7 (32-bit)"
        ARMv7["armv7.ml"]
        ARM32Regs["r0-r15 (32-bit)"]
        ThumbMode["Thumb Support"]
        ITState["IT State Tracking"]
        ARMFlags["NZCV Flags"]
    end
    
    subgraph "ARMv8-A (64-bit)"
        ARMv8["armv8A.ml"]
        ARM64Regs["x0-x30 (64-bit)"]
        WReg["w0-w30 (32-bit views)"]
        ZeroReg["XZR/WZR Zero Register"]
        SIMD["Q0-Q31 SIMD Registers"]
    end
    
    subgraph "Common ARM Features"
        CondExec["Conditional Execution"]
        LoadStore["Load/Store Architecture"]
        Barrel["Barrel Shifter"]
        AAPCS["AAPCS Calling Convention"]
    end
    
    ARMv7 --> CondExec
    ARMv7 --> LoadStore
    ARMv7 --> Barrel
    ARMv7 --> AAPCS
    
    ARMv8 --> LoadStore
    ARMv8 --> AAPCS
```

ARM support is split between ARMv7 (32-bit) and ARMv8-A (64-bit) implementations, each handling their respective instruction sets and register models.

Sources: [ocaml/src/disassembly/armv7.ml:35-84](), [ocaml/src/disassembly/armv8A.ml:35-163]()

### RISC-V Implementation

```mermaid
graph TB
    subgraph "RISC-V Module Structure"
        RVMake["risc_v.Make(Isa)"]
        I32["I32 (32-bit ISA)"]
        I64["I64 (64-bit ISA)"]
    end
    
    subgraph "Instruction Types"
        RType["R-type (Register-Register)"]
        IType["I-type (Immediate)"]
        SType["S-type (Store)"]
        BType["B-type (Branch)"]
        UType["U-type (Upper Immediate)"]
        JType["J-type (Jump)"]
    end
    
    subgraph "RISC-V Features"
        RegFile["x0-x31 Register File"]
        ZeroReg["x0 Hardware Zero"]
        ABI["Standard ABI Names"]
        SimpleFlags["No Architectural Flags"]
    end
    
    RVMake --> I32
    RVMake --> I64
    
    I32 --> RType
    I32 --> IType
    I32 --> SType
    I32 --> BType
    I32 --> UType
    I32 --> JType
    
    I64 --> RType
    I64 --> IType
    I64 --> SType
    I64 --> BType
    I64 --> UType
    I64 --> JType
    
    RType --> RegFile
    IType --> RegFile
    SType --> RegFile
    BType --> RegFile
    UType --> RegFile
    JType --> RegFile
    
    RegFile --> ZeroReg
    RegFile --> ABI
    RegFile --> SimpleFlags
```

RISC-V implementation follows the ISA specification closely with parameterized support for both RV32I and RV64I base integer instruction sets.

Sources: [ocaml/src/disassembly/risc_v.ml:25-32](), [ocaml/src/disassembly/risc_v.ml:114-174]()

## Calling Conventions and Import Management

### Import Module Architecture

```mermaid
graph TD
    subgraph "Import Modules"
        X86Imports["x86Imports.ml"]
        X64Imports["x64Imports.ml"] 
        ARMv7Imports["armv7Imports.ml"]
        ARMv8Imports["armv8aImports.ml"]
        RVImports["riscVImports.ml"]
        PPCImports["powerpcImports.ml"]
    end
    
    subgraph "Calling Convention Support"
        STDCALL["STDCALL (x86)"]
        SYSV["System V ABI (x64)"]
        MS["Microsoft x64"]
        AAPCS["AAPCS (ARM)"]
        RISCVI["RISC-V Integer ABI"]
        SVR["SVR4 (PowerPC)"]
    end
    
    subgraph "Import Management"
        ImportTbl["Config.import_tbl"]
        Rules["Tainting/Typing Rules"]
        Stubs["Function Stubs"]
        Prologue["Function Prologue"]
        Epilogue["Function Epilogue"]
    end
    
    X86Imports --> STDCALL
    X64Imports --> SYSV
    X64Imports --> MS
    ARMv7Imports --> AAPCS
    ARMv8Imports --> AAPCS
    RVImports --> RISCVI
    PPCImports --> SVR
    
    STDCALL --> ImportTbl
    SYSV --> ImportTbl
    MS --> ImportTbl
    AAPCS --> ImportTbl
    RISCVI --> ImportTbl
    SVR --> ImportTbl
    
    ImportTbl --> Rules
    ImportTbl --> Stubs
    ImportTbl --> Prologue
    ImportTbl --> Epilogue
```

Each architecture provides import management modules that handle calling conventions, function stubs, and library interface modeling specific to that architecture's ABI.

Sources: [ocaml/src/disassembly/x64Imports.ml:30-82](), [ocaml/src/disassembly/riscVImports.ml:28-53](), [ocaml/src/disassembly/powerpcImports.ml:72-96]()

### Calling Convention Implementations

| Architecture | Module | Convention | Argument Registers | Return Register | Stack Management |
|--------------|--------|------------|-------------------|-----------------|------------------|
| x86 | `x86Imports.ml` | STDCALL | Stack-based | `eax` | Callee cleanup |
| x64 | `x64Imports.ml` | System V | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` | `rax` | Caller cleanup |
| x64 | `x64Imports.ml` | Microsoft | `rcx`, `rdx`, `r8`, `r9` | `rax` | Caller cleanup |
| ARM | `armv7Imports.ml` | AAPCS | `r0`-`r3` | `r0` | Mixed |
| RISC-V | `riscVImports.ml` | Integer ABI | `x10`-`x17` | `x1` | Caller cleanup |
| PowerPC | `powerpcImports.ml` | SVR4 | `r3`-`r10` | `r3` | Caller cleanup |

Sources: [ocaml/src/disassembly/x64Imports.ml:33-64](), [ocaml/src/disassembly/riscVImports.ml:31-47](), [ocaml/src/disassembly/powerpcImports.ml:74-88]()

---

# Page: x86 and x64 Support

# x86 and x64 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/armv7Imports.ml](ocaml/src/disassembly/armv7Imports.ml)
- [ocaml/src/disassembly/armv8aImports.ml](ocaml/src/disassembly/armv8aImports.ml)
- [ocaml/src/disassembly/core_x86.ml](ocaml/src/disassembly/core_x86.ml)
- [ocaml/src/disassembly/x64Imports.ml](ocaml/src/disassembly/x64Imports.ml)
- [ocaml/src/disassembly/x86Imports.ml](ocaml/src/disassembly/x86Imports.ml)
- [ocaml/src/fixpoint/rules.ml](ocaml/src/fixpoint/rules.ml)

</details>



This document covers BinCAT's support for Intel x86 (32-bit) and x64 (64-bit) architectures, including instruction decoding, register models, calling conventions, and import management. The implementation provides comprehensive support for both architectures while sharing common infrastructure where possible.

For information about other supported architectures, see [ARM Support](#3.2) and [PowerPC and RISC-V Support](#3.3). For details about the abstract interpretation engine that processes the decoded instructions, see [Core Analysis Engine](#2).

## Architecture Overview

BinCAT's x86/x64 support is implemented through a modular architecture that separates common functionality from architecture-specific features. The implementation uses OCaml functors to provide type-safe, parameterized modules.

### Module Architecture

```mermaid
graph TB
    subgraph "Core x86 Infrastructure"
        CoreX86["core_x86.ml<br/>Core_x86 Module"]
        ArchFunctor["Arch Functor<br/>Common Interface"]
    end
    
    subgraph "x86 (32-bit) Implementation"
        X86Module["X86 Module<br/>32-bit registers<br/>32-bit addressing"]
        X86Imports["x86Imports.ml<br/>CDECL/STDCALL<br/>Stack-based args"]
    end
    
    subgraph "x64 (64-bit) Implementation"
        X64Module["X64 Module<br/>64-bit registers<br/>REX prefix support"]
        X64Imports["x64Imports.ml<br/>SYSV/MS calling<br/>Register-based args"]
    end
    
    subgraph "Common Components"
        RegisterTbl["register_tbl<br/>Hash table mapping"]
        FlagRegisters["Flag Registers<br/>cf, zf, sf, etc."]
        SegmentRegs["Segment Registers<br/>cs, ds, ss, es, fs, gs"]
        XMMRegs["XMM Registers<br/>xmm0-xmm7 (+x64 extended)"]
    end
    
    CoreX86 --> ArchFunctor
    ArchFunctor --> X86Module
    ArchFunctor --> X64Module
    
    X86Module --> X86Imports
    X64Module --> X64Imports
    
    X86Module --> RegisterTbl
    X64Module --> RegisterTbl
    X86Module --> FlagRegisters
    X64Module --> FlagRegisters
    X86Module --> SegmentRegs
    X64Module --> SegmentRegs
    X86Module --> XMMRegs
    X64Module --> XMMRegs
```

Sources: [ocaml/src/disassembly/core_x86.ml:100-139](), [ocaml/src/disassembly/core_x86.ml:148-226](), [ocaml/src/disassembly/core_x86.ml:229-335]()

## Register Models

The x86 and x64 architectures use different register models, with x64 extending the x86 register set significantly.

### x86 Register Set

```mermaid
graph LR
    subgraph "General Purpose (32-bit)"
        EAX["eax (32-bit)"]
        ECX["ecx (32-bit)"]
        EDX["edx (32-bit)"]
        EBX["ebx (32-bit)"]
        ESP["esp (32-bit)<br/>Stack Pointer"]
        EBP["ebp (32-bit)"]
        ESI["esi (32-bit)"]
        EDI["edi (32-bit)"]
    end
    
    subgraph "Flag Registers (1-bit each)"
        CF["cf - Carry Flag"]
        ZF["zf - Zero Flag"]  
        SF["sf - Sign Flag"]
        OF["of - Overflow Flag"]
        PF["pf - Parity Flag"]
        AF["af - Adjust Flag"]
        IF["if - Interrupt Flag"]
        DF["df - Direction Flag"]
    end
    
    subgraph "Segment Registers (16-bit)"
        CS["cs - Code Segment"]
        DS["ds - Data Segment"]
        SS["ss - Stack Segment"]
        ES["es - Extra Segment"]
        FS["fs - Additional Segment"]
        GS["gs - Additional Segment"]
    end
```

Sources: [ocaml/src/disassembly/core_x86.ml:158-176](), [ocaml/src/disassembly/core_x86.ml:346-363](), [ocaml/src/disassembly/core_x86.ml:369-375]()

### x64 Register Set

```mermaid
graph LR
    subgraph "General Purpose (64-bit)"
        RAX["rax (64-bit)"]
        RCX["rcx (64-bit)"]
        RDX["rdx (64-bit)"]
        RBX["rbx (64-bit)"]
        RSP["rsp (64-bit)<br/>Stack Pointer"]
        RBP["rbp (64-bit)"]
        RSI["rsi (64-bit)"]
        RDI["rdi (64-bit)"]
        R8["r8 (64-bit)"]
        R9["r9 (64-bit)"]
        R10["r10 (64-bit)"]
        R11["r11 (64-bit)"]
        R12["r12 (64-bit)"]
        R13["r13 (64-bit)"]
        R14["r14 (64-bit)"]
        R15["r15 (64-bit)"]
    end
    
    subgraph "Extended XMM (128-bit)"
        XMM8["xmm8"]
        XMM9["xmm9"]
        XMM10["xmm10"]
        XMM11["xmm11"]
        XMM12["xmm12"]
        XMM13["xmm13"]
        XMM14["xmm14"]
        XMM15["xmm15"]
    end
    
    subgraph "Base Registers (64-bit)"
        FSBASE["fs_base"]
        GSBASE["gs_base"]
    end
```

Sources: [ocaml/src/disassembly/core_x86.ml:238-270](), [ocaml/src/disassembly/core_x86.ml:247-249]()

## Calling Conventions

BinCAT supports multiple calling conventions for both x86 and x64 architectures, each with different parameter passing mechanisms and stack cleanup responsibilities.

### x86 Calling Conventions

| Convention | Parameters | Return Value | Stack Cleanup | Implementation |
|------------|------------|--------------|---------------|----------------|
| **CDECL** | Stack-based (right-to-left) | `eax` | Caller | `cdecl_calling_convention()` |
| **STDCALL** | Stack-based (right-to-left) | `eax` | Callee | `stdcall_calling_convention()` |

```mermaid
graph TD
    subgraph "x86 CDECL Convention"
        CDECLStack["Stack Layout<br/>(growing down)"]
        CDECLArg3["Argument 3<br/>esp + 16"]
        CDECLArg2["Argument 2<br/>esp + 12"] 
        CDECLArg1["Argument 1<br/>esp + 8"]
        CDECLReturn["Return Address<br/>esp + 4"]
        CDECLESP["ESP"]
        
        CDECLStack --> CDECLArg3
        CDECLArg3 --> CDECLArg2
        CDECLArg2 --> CDECLArg1
        CDECLArg1 --> CDECLReturn
        CDECLReturn --> CDECLESP
    end
    
    subgraph "x86 Return"
        CDECLRAX["Return Value<br/>eax register"]
    end
```

Sources: [ocaml/src/disassembly/x86Imports.ml:32-41](), [ocaml/src/disassembly/x86Imports.ml:43-51]()

### x64 Calling Conventions

| Convention | First 4/6 Args | Additional Args | Return Value | Implementation |
|------------|-----------------|-----------------|--------------|----------------|
| **SYSV** | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` | Stack | `rax` | `sysv_calling_convention()` |
| **MS** | `rcx`, `rdx`, `r8`, `r9` | Stack | `rax` | `ms_calling_convention()` |

```mermaid
graph LR
    subgraph "x64 SYSV Convention"
        SYSVReg1["Arg 0: rdi"]
        SYSVReg2["Arg 1: rsi"] 
        SYSVReg3["Arg 2: rdx"]
        SYSVReg4["Arg 3: rcx"]
        SYSVReg5["Arg 4: r8"]
        SYSVReg6["Arg 5: r9"]
        SYSVStack["Arg 6+: Stack<br/>rsp + offset"]
    end
    
    subgraph "x64 MS Convention"  
        MSReg1["Arg 0: rcx"]
        MSReg2["Arg 1: rdx"]
        MSReg3["Arg 2: r8"] 
        MSReg4["Arg 3: r9"]
        MSStack["Arg 4+: Stack<br/>rsp + offset"]
    end
    
    subgraph "x64 Return"
        X64RAX["Return Value<br/>rax register"]
    end
```

Sources: [ocaml/src/disassembly/x64Imports.ml:33-48](), [ocaml/src/disassembly/x64Imports.ml:51-64]()

## Import Management

The import management system handles external function calls, including library function stubs, parameter type information, and calling convention enforcement.

### Import Processing Pipeline

```mermaid
graph TD
    subgraph "Import Configuration"
        ImportTbl["Config.import_tbl<br/>Address → (libname, fname)"]
        TaintingRules["Config.tainting_rules<br/>Function taint policies"]
        TypingRules["Config.typing_rules<br/>Parameter type info"]
    end
    
    subgraph "Import Descriptor Creation"
        ImportDesc["import_desc_t"]
        Prologue["prologue: Type assignments<br/>Taint propagation setup"]
        Stub["stub: Function call/stub<br/>Register cleanup"]
        Epilogue["epilogue: Return value handling<br/>Taint propagation"]
        RetAddr["ret_addr: Return address<br/>Stack-based lookup"]
    end
    
    subgraph "Architecture-Specific Tables"
        X86Tbl["x86Imports.tbl<br/>Address → (desc, callconv)"]
        X64Tbl["x64Imports.tbl<br/>Address → (desc, callconv)"]
    end
    
    ImportTbl --> ImportDesc
    TaintingRules --> Prologue
    TaintingRules --> Epilogue
    TypingRules --> Prologue
    TypingRules --> Epilogue
    
    ImportDesc --> Prologue
    ImportDesc --> Stub
    ImportDesc --> Epilogue  
    ImportDesc --> RetAddr
    
    ImportDesc --> X86Tbl
    ImportDesc --> X64Tbl
```

Sources: [ocaml/src/disassembly/x86Imports.ml:89-110](), [ocaml/src/disassembly/x64Imports.ml:90-111](), [ocaml/src/fixpoint/rules.ml:1-14](), [ocaml/src/fixpoint/rules.ml:17-42]()

## Segmentation Support

BinCAT provides comprehensive support for x86 segmentation, including Global Descriptor Table (GDT) and Local Descriptor Table (LDT) management.

### Segment Architecture

```mermaid
graph TB
    subgraph "Segment Descriptor Tables"
        GDT["Global Descriptor Table<br/>gdt: desc_tbl"]
        LDT["Local Descriptor Table<br/>ldt: desc_tbl"] 
        IDT["Interrupt Descriptor Table<br/>idt: desc_tbl"]
    end
    
    subgraph "Segment Register Content"
        SegRegMask["segment_register_mask"]
        RPL["rpl: privilege_level<br/>R0, R1, R2, R3"]
        TI["ti: table_indicator<br/>GDT or LDT"]
        Index["index: Word.t<br/>Descriptor index"]
    end
    
    subgraph "Descriptor Entry"
        TblEntry["tbl_entry"]
        Base["base: Z.t<br/>Segment base addr"]
        Limit["limit: Z.t<br/>Segment limit"]
        Type["typ: segment_descriptor_type<br/>Code/Data permissions"]
        DPL["dpl: privilege_level<br/>Descriptor privilege"]
    end
    
    SegRegMask --> RPL
    SegRegMask --> TI
    SegRegMask --> Index
    
    TI --> GDT
    TI --> LDT
    Index --> TblEntry
    
    TblEntry --> Base
    TblEntry --> Limit
    TblEntry --> Type
    TblEntry --> DPL
```

Sources: [ocaml/src/disassembly/core_x86.ml:30-84](), [ocaml/src/disassembly/core_x86.ml:441-450](), [ocaml/src/disassembly/core_x86.ml:476-513]()

### Address Translation

The segmentation system translates segment:offset addresses to linear addresses through descriptor table lookups:

```mermaid
graph LR
    subgraph "Address Translation Process"
        SegOffset["Segment:Offset<br/>segment register + offset"]
        DescLookup["Descriptor Lookup<br/>GDT/LDT[index]"]
        PrivCheck["Privilege Check<br/>RPL ≤ DPL"]
        LimitCheck["Limit Check<br/>offset < limit"]
        LinearAddr["Linear Address<br/>base + offset"]
    end
    
    SegOffset --> DescLookup
    DescLookup --> PrivCheck
    PrivCheck --> LimitCheck
    LimitCheck --> LinearAddr
```

Sources: [ocaml/src/disassembly/core_x86.ml:182-195](), [ocaml/src/disassembly/core_x86.ml:206-222](), [ocaml/src/disassembly/core_x86.ml:283-327]()

## REX Prefix Support

The x64 architecture uses REX prefixes to access extended registers and enable 64-bit operand sizes. BinCAT provides comprehensive REX prefix decoding and handling.

### REX Prefix Structure

| Bit | Field | Purpose |
|-----|-------|---------|
| 3 | `w` | 64-bit operand size |
| 2 | `r` | Extension of ModR/M reg field |
| 1 | `x` | Extension of SIB index field |
| 0 | `b_` | Extension of ModR/M r/m, SIB base, or opcode reg |

```mermaid
graph LR
    subgraph "REX Prefix Decoding"
        REXByte["REX Byte<br/>0x40-0x4F"]
        REXStruct["rex_t structure"]
        WBit["w: 64-bit operand"]
        RBit["r: reg field ext"]
        XBit["x: index field ext"] 
        BBit["b_: base field ext"]
        Used["b_used: tracking flag"]
        OpSwitch["op_switch: size flag"]
    end
    
    REXByte --> REXStruct
    REXStruct --> WBit
    REXStruct --> RBit
    REXStruct --> XBit
    REXStruct --> BBit
    REXStruct --> Used
    REXStruct --> OpSwitch
```

Sources: [ocaml/src/disassembly/core_x86.ml:85-86](), [ocaml/src/disassembly/core_x86.ml:275-281]()

## Flag Computation

BinCAT implements comprehensive flag computation for x86/x64 arithmetic and logical operations, supporting all standard EFLAGS register bits.

### Flag Register Implementation

The flag computation system uses individual 1-bit registers for each flag, allowing precise tracking of flag states during abstract interpretation:

| Flag | Register | Purpose | Size |
|------|----------|---------|------|
| CF | `fcf` | Carry Flag | 1 bit |
| PF | `fpf` | Parity Flag | 1 bit |
| AF | `faf` | Auxiliary Carry Flag | 1 bit |
| ZF | `fzf` | Zero Flag | 1 bit |
| SF | `fsf` | Sign Flag | 1 bit |
| OF | `fof` | Overflow Flag | 1 bit |
| IF | `fif` | Interrupt Flag | 1 bit |
| DF | `fdf` | Direction Flag | 1 bit |

Sources: [ocaml/src/disassembly/core_x86.ml:346-363](), [ocaml/src/disassembly/core_x86.ml:577-645](), [ocaml/src/disassembly/core_x86.ml:647-686]()

---

# Page: ARM Support

# ARM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/armv7.ml](ocaml/src/disassembly/armv7.ml)
- [ocaml/src/disassembly/armv7Imports.ml](ocaml/src/disassembly/armv7Imports.ml)
- [ocaml/src/disassembly/armv8A.ml](ocaml/src/disassembly/armv8A.ml)
- [ocaml/src/disassembly/armv8aImports.ml](ocaml/src/disassembly/armv8aImports.ml)
- [ocaml/src/disassembly/decodeutils.ml](ocaml/src/disassembly/decodeutils.ml)
- [ocaml/src/disassembly/powerpcImports.ml](ocaml/src/disassembly/powerpcImports.ml)
- [ocaml/src/disassembly/riscVImports.ml](ocaml/src/disassembly/riscVImports.ml)
- [ocaml/src/disassembly/risc_v.ml](ocaml/src/disassembly/risc_v.ml)
- [ocaml/src/disassembly/x86Imports.ml](ocaml/src/disassembly/x86Imports.ml)
- [ocaml/src/fixpoint/rules.ml](ocaml/src/fixpoint/rules.ml)

</details>



## Purpose and Scope

This document covers BinCAT's support for ARM architecture instruction decoding and analysis. BinCAT implements comprehensive support for ARMv7 (32-bit) and ARMv8-A (64-bit) instruction sets, including both ARM and Thumb execution modes for ARMv7. The implementation handles instruction decoding, register modeling, flag computation, and calling convention management for ARM-based binaries.

For information about other supported architectures, see [x86 and x64 Support](#3.1) and [PowerPC and RISC-V Support](#3.3). For details about the abstract interpretation engine that processes the decoded instructions, see [Core Analysis Engine](#2).

## Architecture Variants

BinCAT provides dedicated decoder modules for different ARM architecture variants:

```mermaid
graph TD
    ARM["ARM Architecture Support"]
    
    ARMv7["ARMv7 Decoder<br/>armv7.ml"]
    ARMv8["ARMv8-A Decoder<br/>armv8A.ml"]
    
    ARMv7_Features["ARMv7 Features<br/>• 32-bit registers<br/>• ARM/Thumb modes<br/>• Conditional execution<br/>• IT blocks"]
    ARMv8_Features["ARMv8-A Features<br/>• 64-bit registers<br/>• SIMD/FP support<br/>• Advanced addressing<br/>• Load/store pairs"]
    
    ARMv7_Imports["armv7Imports.ml<br/>AAPCS Calling Convention"]
    ARMv8_Imports["armv8aImports.ml<br/>AAPCS Calling Convention"]
    
    ARM --> ARMv7
    ARM --> ARMv8
    
    ARMv7 --> ARMv7_Features
    ARMv7 --> ARMv7_Imports
    
    ARMv8 --> ARMv8_Features
    ARMv8 --> ARMv8_Imports
```

**Sources:** [ocaml/src/disassembly/armv7.ml:1-50](), [ocaml/src/disassembly/armv8A.ml:1-50]()

## Register Models

The ARM decoders implement distinct register models reflecting the architectural differences between ARMv7 and ARMv8-A.

### ARMv7 Register Model

```mermaid
graph LR
    subgraph "General Purpose Registers"
        R0["r0"] --> R3["r3"]
        R4["r4"] --> R12["r12"]
        SP["sp (r13)"]
        LR["lr (r14)"]
        PC["pc (r15)"]
    end
    
    subgraph "Special Registers"
        ITSTATE["itstate<br/>IT block state"]
        TFLAG["tflag<br/>Thumb mode"]
    end
    
    subgraph "Condition Flags"
        NFLAG["nflag<br/>Negative"]
        ZFLAG["zflag<br/>Zero"]
        CFLAG["cflag<br/>Carry"]
        VFLAG["vflag<br/>Overflow"]
    end
```

The ARMv7 decoder defines registers in [ocaml/src/disassembly/armv7.ml:38-63]() using 32-bit sizes and includes special handling for the program counter, stack pointer, and link register.

### ARMv8-A Register Model  

```mermaid
graph LR
    subgraph "64-bit General Purpose"
        X0["x0"] --> X30["x30"]
        XZR["xzr<br/>Zero register"]
        PC64["pc<br/>64-bit"]
        SP64["sp<br/>64-bit"]
    end
    
    subgraph "SIMD/FP Registers"
        Q0["q0<br/>128-bit"] --> Q31["q31<br/>128-bit"]
        D_VIEW["64-bit view<br/>d0-d31"]
        S_VIEW["32-bit view<br/>s0-s31"]
    end
    
    subgraph "Condition Flags"
        NF64["nflag"] --> VF64["vflag"]
    end
```

The ARMv8-A decoder implements 64-bit registers in [ocaml/src/disassembly/armv8A.ml:38-116]() and includes comprehensive SIMD/floating-point register support with multiple views of the same physical registers.

**Sources:** [ocaml/src/disassembly/armv7.ml:38-63](), [ocaml/src/disassembly/armv8A.ml:38-116]()

## Instruction Decoding Architecture

Both ARM decoders follow a similar pattern for instruction processing but handle different instruction formats and semantics.

### ARMv7 Decoding Pipeline

```mermaid
graph TD
    Input["Instruction Buffer"]
    
    ModeCheck["Mode Detection<br/>thumbmode flag"]
    BuildInst["build_instruction<br/>build_thumb16_instruction"]
    
    ARMDecode["ARM Instruction Decode"]
    ThumbDecode["Thumb Instruction Decode"]
    
    DataProc["data_proc<br/>Data Processing"]
    Branch["branch<br/>branch_exchange"]
    LoadStore["single_data_transfer<br/>block_data_transfer"]
    Misc["data_proc_misc_instructions"]
    
    ILGen["IL Statement Generation"]
    Return["return function<br/>Update CFA state"]
    
    Input --> ModeCheck
    ModeCheck --> BuildInst
    BuildInst --> ARMDecode
    BuildInst --> ThumbDecode
    
    ARMDecode --> DataProc
    ARMDecode --> Branch
    ARMDecode --> LoadStore
    ARMDecode --> Misc
    
    ThumbDecode --> DataProc
    ThumbDecode --> Branch
    ThumbDecode --> LoadStore
    
    DataProc --> ILGen
    Branch --> ILGen
    LoadStore --> ILGen
    Misc --> ILGen
    
    ILGen --> Return
```

The ARMv7 decoder implements dual-mode support with functions like `build_instruction` [ocaml/src/disassembly/armv7.ml:294-305]() for ARM mode and `build_thumb16_instruction` [ocaml/src/disassembly/armv7.ml:307-314]() for Thumb mode.

### ARMv8-A Decoding Pipeline

```mermaid
graph TD
    Input64["64-bit Instruction"]
    
    DecodeFields["Instruction Field Extraction<br/>get_sf, get_reg_lv"]
    
    DataProcImm["data_processing_imm<br/>Immediate operands"]
    DataProcReg["data_processing_reg<br/>Register operands"]
    LoadStoreOps["Load/Store Operations"]
    BranchOps["Branch Operations"]
    
    AddSubImm["add_sub_imm"]
    LogicImm["logic_imm"]
    MovWide["mov_wide"]
    Bitfield["bitfield"]
    
    ILGen64["64-bit IL Generation"]
    Return64["return function"]
    
    Input64 --> DecodeFields
    DecodeFields --> DataProcImm
    DecodeFields --> DataProcReg
    DecodeFields --> LoadStoreOps
    DecodeFields --> BranchOps
    
    DataProcImm --> AddSubImm
    DataProcImm --> LogicImm
    DataProcImm --> MovWide
    DataProcImm --> Bitfield
    
    AddSubImm --> ILGen64
    LogicImm --> ILGen64
    MovWide --> ILGen64
    Bitfield --> ILGen64
    
    ILGen64 --> Return64
```

The ARMv8-A decoder uses a more structured approach with functions like `data_processing_imm` [ocaml/src/disassembly/armv8A.ml:545-556]() that dispatch to specific instruction handlers based on opcode fields.

**Sources:** [ocaml/src/disassembly/armv7.ml:294-334](), [ocaml/src/disassembly/armv8A.ml:545-556](), [ocaml/src/disassembly/armv8A.ml:383-442]()

## Calling Convention Implementation

Both ARM variants implement the ARM Architecture Procedure Call Standard (AAPCS) through dedicated import modules.

### ARMv7 AAPCS Implementation

| Component | Implementation | Details |
|-----------|----------------|---------|
| **Return Value** | `reg "r0"` | First general-purpose register |
| **Arguments 0-3** | `reg "r0"` through `reg "r3"` | Register-based parameter passing |
| **Arguments 4+** | Stack-based | `M (BinOp (Add, Lval (reg "sp"), const ((n-5)*4) 32)), 32)` |
| **Callee Cleanup** | None | Caller responsible for stack cleanup |

The ARMv7 calling convention is defined in `aapcs_calling_convention` [ocaml/src/disassembly/armv7Imports.ml:32-42]().

### ARMv8-A AAPCS Implementation

| Component | Implementation | Details |
|-----------|----------------|---------|
| **Return Value** | `reg "x0"` | 64-bit return register |
| **Arguments 0-7** | `reg "x0"` through `reg "x7"` | Extended register parameter passing |
| **Arguments 8+** | Stack-based | Memory locations relative to stack pointer |
| **Callee Cleanup** | None | Caller manages stack |

The ARMv8-A calling convention is defined in `aapcs_calling_convention` [ocaml/src/disassembly/armv8aImports.ml:32-46]().

### Import Management System

```mermaid
graph TD
    ImportTable["Config.import_tbl<br/>External Function Table"]
    
    ARMv7Import["armv7Imports.Make"]
    ARMv8Import["armv8aImports.Make"]
    
    TaintRules["Rules.tainting_rule_stmts<br/>Taint propagation"]
    TypeRules["Rules.typing_rule_stmts<br/>Type information"]
    StubGen["stub_stmts_from_name<br/>Function stubs"]
    
    FuncDesc["import_desc_t<br/>Function descriptor"]
    
    Components["Function Components<br/>• prologue<br/>• stub<br/>• epilogue<br/>• ret_addr"]
    
    ImportTable --> ARMv7Import
    ImportTable --> ARMv8Import
    
    ARMv7Import --> TaintRules
    ARMv7Import --> TypeRules
    ARMv7Import --> StubGen
    
    ARMv8Import --> TaintRules
    ARMv8Import --> TypeRules
    ARMv8Import --> StubGen
    
    TaintRules --> FuncDesc
    TypeRules --> FuncDesc
    StubGen --> FuncDesc
    
    FuncDesc --> Components
```

Both import modules implement `init_imports` functions that process the global import table and generate function descriptors with appropriate calling convention handling.

**Sources:** [ocaml/src/disassembly/armv7Imports.ml:32-42](), [ocaml/src/disassembly/armv8aImports.ml:32-46](), [ocaml/src/disassembly/armv7Imports.ml:76-97](), [ocaml/src/disassembly/armv8aImports.ml:79-99]()

## Flag Computation and Condition Handling

### ARMv7 Condition Code Processing

The ARMv7 decoder implements comprehensive condition code evaluation through the `asm_cond` function [ocaml/src/disassembly/armv7.ml:146-173](), supporting all 16 ARM condition codes:

| Condition | Code | Implementation |
|-----------|------|----------------|
| **EQ** | `0b0000` | `z_is_set` |
| **NE** | `0b0001` | `z_is_clear` |
| **GE** | `0b1010` | `BBinOp(LogOr, BBinOp(LogAnd, n_is_set, v_is_set), BBinOp(LogAnd, n_is_clear, v_is_clear))` |
| **LT** | `0b1011` | `BBinOp(LogOr, BBinOp(LogAnd, n_is_set, v_is_clear), BBinOp(LogAnd, n_is_clear, v_is_set))` |

### Flag Update Operations

Both decoders implement flag update logic for arithmetic and logical operations:

```mermaid
graph LR
    subgraph "ARMv7 Flag Updates"
        OpAdd7["op_add<br/>Addition with flags"]
        OpSub7["op_sub<br/>Subtraction with flags"] 
        VFlagUpd7["vflag_update_exp<br/>Overflow computation"]
        CFlagUpd7["cflag_update_stmts<br/>Carry computation"]
    end
    
    subgraph "ARMv8-A Flag Updates"
        FlagsCore8["flags_stmts<br/>Core flag computation"]
        CarryStmts8["carry_stmts<br/>Carry flag logic"]
        OverflowStmts8["overflow_stmts<br/>Overflow flag logic"]
    end
```

The ARMv7 implementation uses helper functions like `vflag_update_exp` [ocaml/src/disassembly/armv7.ml:109-116]() and `cflag_update_stmts` [ocaml/src/disassembly/armv7.ml:132-136](), while ARMv8-A uses the common `flags_stmts` function [ocaml/src/disassembly/armv8A.ml:274-284]().

**Sources:** [ocaml/src/disassembly/armv7.ml:146-173](), [ocaml/src/disassembly/armv7.ml:109-136](), [ocaml/src/disassembly/armv8A.ml:274-284]()

## Integration with Analysis Engine

The ARM decoders integrate with BinCAT's abstract interpretation framework through the `Make` functor pattern, accepting `Domain` and `Stubs` modules:

```mermaid
graph TD
    Domain["Domain.T<br/>Abstract domain interface"]
    Stubs["Stubs.T<br/>Function stub interface"]
    
    ARMv7Make["Armv7.Make(Domain)(Stubs)"]
    ARMv8Make["Armv8A.Make(Domain)(Stubs)"]
    
    CFA["Cfa.Make(Domain)<br/>Control flow automaton"]
    Imports7["Armv7Imports.Make(Domain)(Stubs)"]
    Imports8["Armv8aImports.Make(Domain)(Stubs)"]
    
    ParseFunc["parse function<br/>Main decoder entry point"]
    InitFunc["init function<br/>Register initialization"]
    
    Domain --> ARMv7Make
    Stubs --> ARMv7Make
    Domain --> ARMv8Make  
    Stubs --> ARMv8Make
    
    ARMv7Make --> CFA
    ARMv7Make --> Imports7
    ARMv8Make --> CFA
    ARMv8Make --> Imports8
    
    ARMv7Make --> ParseFunc
    ARMv7Make --> InitFunc
    ARMv8Make --> ParseFunc
    ARMv8Make --> InitFunc
```

Each decoder provides the standard interface expected by the analysis engine:
- `parse` function for instruction decoding [ocaml/src/disassembly/armv7.ml:2397-2409]()
- `init` function for setup [ocaml/src/disassembly/armv7.ml:2433-2434]()
- `init_registers` for initial register state [ocaml/src/disassembly/armv7.ml:2429-2431]()

**Sources:** [ocaml/src/disassembly/armv7.ml:24-25](), [ocaml/src/disassembly/armv8A.ml:25-26](), [ocaml/src/disassembly/armv7.ml:237-239](), [ocaml/src/disassembly/armv8A.ml:164-166]()

---

# Page: PowerPC and RISC-V Support

# PowerPC and RISC-V Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/armv7.ml](ocaml/src/disassembly/armv7.ml)
- [ocaml/src/disassembly/armv8A.ml](ocaml/src/disassembly/armv8A.ml)
- [ocaml/src/disassembly/decodeutils.ml](ocaml/src/disassembly/decodeutils.ml)
- [ocaml/src/disassembly/powerpc.ml](ocaml/src/disassembly/powerpc.ml)
- [ocaml/src/disassembly/powerpcImports.ml](ocaml/src/disassembly/powerpcImports.ml)
- [ocaml/src/disassembly/riscVImports.ml](ocaml/src/disassembly/riscVImports.ml)
- [ocaml/src/disassembly/risc_v.ml](ocaml/src/disassembly/risc_v.ml)
- [ocaml/src/npk/newspeak/lowspeak.ml](ocaml/src/npk/newspeak/lowspeak.ml)
- [ocaml/src/npk/newspeak/npkil.ml](ocaml/src/npk/newspeak/npkil.ml)
- [test/powerpc64.ini.in](test/powerpc64.ini.in)
- [test/test_powerpc64_isn.py](test/test_powerpc64_isn.py)

</details>



This document covers BinCAT's support for PowerPC and RISC-V instruction set architectures, including instruction decoding, calling conventions, and testing infrastructure. For x86/x64 instruction decoding, see [x86 and x64 Support](#3.1). For ARM architecture support, see [ARM Support](#3.2).

## Architecture Support Overview

BinCAT implements PowerPC and RISC-V support through modular decoders that follow the same architectural patterns as other supported instruction sets. Both architectures support multiple word sizes (32-bit and 64-bit variants) and integrate with BinCAT's abstract interpretation engine through the Control Flow Automaton (CFA) framework.

### PowerPC and RISC-V Architecture Integration

```mermaid
graph TB
    subgraph "PowerPC Support"
        PPC32["PPC (32-bit)<br/>powerpc.ml:134-163"]
        PPC64["PPC64 (64-bit)<br/>powerpc.ml:165-203"]
        PPCMake["PowerPC.Make<br/>powerpc.ml:223"]
        PPCImports["PowerpcImports.Make<br/>powerpcImports.ml:63"]
    end
    
    subgraph "RISC-V Support"
        RV32["I32 (RV32I)<br/>risc_v.ml:26"]
        RV64["I64 (RV64I)<br/>risc_v.ml:29"]
        RVMake["RiscV.Make<br/>risc_v.ml:31"]
        RVImports["RiscVImports.Make<br/>riscVImports.ml:21"]
    end
    
    subgraph "Common Infrastructure"
        CFA["Cfa.Make<br/>powerpc.ml:228, risc_v.ml:41"]
        Domain["Domain.T<br/>Abstract Domains"]
        Stubs["Stubs.T<br/>Function Stubs"]
        DecodeUtils["Decodeutils<br/>decodeutils.ml"]
    end
    
    subgraph "Analysis Engine"
        Interpreter["Fixpoint Interpreter"]
        States["Abstract States"]
    end
    
    PPC32 --> PPCMake
    PPC64 --> PPCMake
    PPCMake --> PPCImports
    PPCMake --> CFA
    
    RV32 --> RVMake
    RV64 --> RVMake
    RVMake --> RVImports
    RVMake --> CFA
    
    CFA --> Domain
    CFA --> Stubs
    PPCMake --> DecodeUtils
    RVMake --> DecodeUtils
    
    CFA --> Interpreter
    Interpreter --> States
```

Sources: [ocaml/src/disassembly/powerpc.ml:134-203](), [ocaml/src/disassembly/risc_v.ml:26-31](), [ocaml/src/disassembly/powerpcImports.ml:63](), [ocaml/src/disassembly/riscVImports.ml:21]()

## PowerPC Implementation

### PowerPC Instruction Forms and Decoding

PowerPC uses multiple instruction formats defined in the PowerISA specification. The decoder implements form-specific decoding functions for each instruction type:

| Instruction Form | Usage | Decoder Function |
|------------------|-------|------------------|
| I-Form | Branch instructions | `decode_I_Form` |
| B-Form | Conditional branches | `decode_B_Form` |
| D-Form | Load/store with displacement | `decode_D_Form` |
| X-Form | Extended format operations | `decode_X_Form` |
| XO-Form | Extended arithmetic | `decode_XO_Form` |
| M-Form | Rotate and mask | `decode_M_Form` |
| XL-Form | Condition register logical | `decode_XL_Form` |

### PowerPC Instruction Decoding Pipeline

```mermaid
graph TD
    Input["Raw Instruction<br/>32-bit word"]
    Opcode["Extract Opcode<br/>bits 0-5"]
    
    subgraph "Form Decoders"
        IForm["I-Form<br/>decode_I_Form<br/>powerpc.ml:45-49"]
        BForm["B-Form<br/>decode_B_Form<br/>powerpc.ml:51-57"]
        DForm["D-Form<br/>decode_D_Form<br/>powerpc.ml:71-80"]
        XForm["X-Form<br/>decode_X_Form<br/>powerpc.ml:91-96"]
        XOForm["XO-Form<br/>decode_XO_Form<br/>powerpc.ml:106-112"]
        MForm["M-Form<br/>decode_M_Form<br/>powerpc.ml:82-89"]
    end
    
    subgraph "Operation Handlers"
        Branch["Branch Operations<br/>decode_branch_*"]
        Arith["Arithmetic<br/>decode_add, decode_sub"]
        Logic["Logic Operations<br/>decode_logic_*"]
        LoadStore["Load/Store<br/>Memory Operations"]
        Compare["Compare<br/>decode_cmp*"]
    end
    
    subgraph "IL Generation"
        ASM["Asm.stmt list<br/>Intermediate Language"]
        CFA["CFA Integration<br/>Control Flow"]
    end
    
    Input --> Opcode
    Opcode --> IForm
    Opcode --> BForm
    Opcode --> DForm
    Opcode --> XForm
    Opcode --> XOForm
    Opcode --> MForm
    
    IForm --> Branch
    BForm --> Branch
    DForm --> LoadStore
    XForm --> Logic
    XOForm --> Arith
    MForm --> Logic
    
    Branch --> ASM
    Arith --> ASM
    Logic --> ASM
    LoadStore --> ASM
    Compare --> ASM
    
    ASM --> CFA
```

Sources: [ocaml/src/disassembly/powerpc.ml:45-112](), [ocaml/src/disassembly/powerpc.ml:418-1100]()

### PowerPC Register Model

PowerPC implements a comprehensive register model supporting both 32-bit and 64-bit modes:

```mermaid
graph LR
    subgraph "General Purpose Registers"
        GPR["r0-r31<br/>powerpc.ml:245-276"]
    end
    
    subgraph "Special Purpose Registers"
        LR["lr (Link Register)<br/>powerpc.ml:278"]
        CTR["ctr (Count Register)<br/>powerpc.ml:279"]
        CR["cr (Condition Register)<br/>powerpc.ml:280"]
    end
    
    subgraph "Condition Flags"
        SO["so (Summary Overflow)<br/>powerpc.ml:285"]
        OV["ov (Overflow)<br/>powerpc.ml:286"]
        CA["ca (Carry)<br/>powerpc.ml:287"]
        CA32["ca32 (Carry32)<br/>powerpc.ml:288"]
    end
    
    subgraph "ISA Variants"
        PPC32Mode["32-bit Mode<br/>Isa.size = 32"]
        PPC64Mode["64-bit Mode<br/>Isa.size = 64"]
    end
    
    GPR --> PPC32Mode
    GPR --> PPC64Mode
    LR --> PPC32Mode
    LR --> PPC64Mode
    CTR --> PPC32Mode
    CTR --> PPC64Mode
```

Sources: [ocaml/src/disassembly/powerpc.ml:245-288]()

## RISC-V Implementation

### RISC-V Instruction Types and Immediate Encoding

RISC-V uses a consistent instruction format with different immediate encoding schemes:

| Type | Purpose | Immediate Bits | Decoder Function |
|------|---------|----------------|------------------|
| R-type | Register-register | None | `r_decode` |
| I-type | Immediate operations | 12 bits | `i_decode` |
| S-type | Store operations | 12 bits split | `s_decode` |
| B-type | Branch operations | 12 bits split | `b_decode` |
| U-type | Upper immediate | 20 bits | `u_decode` |
| J-type | Jump operations | 20 bits split | `j_decode` |

### RISC-V Instruction Processing Pipeline

```mermaid
graph TD
    Input["Raw Instruction<br/>32-bit word"]
    Opcode["Extract Opcode<br/>bits 6:0<br/>risc_v.ml:116-117"]
    
    subgraph "Type Decoders"
        RType["R-type<br/>r_decode<br/>risc_v.ml:214-220"]
        IType["I-type<br/>i_decode<br/>risc_v.ml:198-200"]
        SType["S-type<br/>s_decode<br/>risc_v.ml:223-228"]
        BType["B-type<br/>b_decode<br/>risc_v.ml:178-183"]
        UType["U-type<br/>u_decode<br/>risc_v.ml:208-211"]
        JType["J-type<br/>j_decode<br/>risc_v.ml:186-189"]
    end
    
    subgraph "Operation Handlers"
        RegReg["Register-Register<br/>reg_reg<br/>risc_v.ml:398-430"]
        RegImm["Register-Immediate<br/>reg_imm<br/>risc_v.ml:310-331"]
        Branch["Branch Operations<br/>comparison<br/>risc_v.ml:240-255"]
        LoadStore["Load/Store<br/>load/store<br/>risc_v.ml:433-466"]
        Jump["Jump/Call<br/>jal/jalr<br/>risc_v.ml:260-285"]
    end
    
    subgraph "IL Statements"
        ASM["Asm.stmt list<br/>Set/Jmp/Call"]
        Registers["x0-x31 Updates<br/>risc_v.ml:70-101"]
    end
    
    Input --> Opcode
    
    Opcode --> RType
    Opcode --> IType
    Opcode --> SType
    Opcode --> BType
    Opcode --> UType
    Opcode --> JType
    
    RType --> RegReg
    IType --> RegImm
    SType --> LoadStore
    BType --> Branch
    UType --> RegImm
    JType --> Jump
    
    RegReg --> ASM
    RegImm --> ASM
    Branch --> ASM
    LoadStore --> ASM
    Jump --> ASM
    
    ASM --> Registers
```

Sources: [ocaml/src/disassembly/risc_v.ml:116-466]()

### RISC-V Register Model and Calling Convention

RISC-V implements a 32-register architecture with specific calling convention mappings:

```mermaid
graph TB
    subgraph "Register File"
        X0["x0 (zero)<br/>risc_v.ml:70"]
        X1["x1 (ra)<br/>risc_v.ml:71"]
        X2["x2 (sp)<br/>risc_v.ml:72"]
        X3X31["x3-x31<br/>risc_v.ml:73-101"]
    end
    
    subgraph "Calling Convention Mapping"
        RetAddr["Return Address<br/>x1<br/>riscVImports.ml:32"]
        Args["Arguments<br/>x10-x17<br/>riscVImports.ml:36-43"]
        Stack["Stack Arguments<br/>x2 + offset<br/>riscVImports.ml:46"]
    end
    
    subgraph "ISA Variants"
        RV32I["RV32I (32-bit)<br/>xlen = 32<br/>risc_v.ml:26"]
        RV64I["RV64I (64-bit)<br/>xlen = 64<br/>risc_v.ml:29"]
    end
    
    X1 --> RetAddr
    X2 --> Stack
    X3X31 --> Args
    
    X0 --> RV32I
    X0 --> RV64I
    RetAddr --> RV32I
    RetAddr --> RV64I
```

Sources: [ocaml/src/disassembly/risc_v.ml:70-101](), [ocaml/src/disassembly/riscVImports.ml:31-47]()

## Calling Convention Integration

Both PowerPC and RISC-V implement calling convention support through dedicated import modules that handle external function calls and register management.

### PowerPC Calling Convention (SVR)

The PowerPC implementation supports the System V ABI calling convention:

```mermaid
graph LR
    subgraph "SVR Calling Convention"
        RetReg["Return Value<br/>r3<br/>powerpcImports.ml:75"]
        ArgRegs["Arguments<br/>r3-r10<br/>powerpcImports.ml:78-85"]
        StackArgs["Stack Args<br/>r1 + offset<br/>powerpcImports.ml:86-87"]
    end
    
    subgraph "Function Integration"
        Stubs["Function Stubs<br/>powerpcImports.ml:105-131"]
        Tainting["Taint Rules<br/>powerpcImports.ml:136"]
        Cleanup["Register Cleanup<br/>powerpcImports.ml:108-118"]
    end
    
    RetReg --> Stubs
    ArgRegs --> Stubs
    StackArgs --> Stubs
    Stubs --> Tainting
    Stubs --> Cleanup
```

Sources: [ocaml/src/disassembly/powerpcImports.ml:74-131]()

### RISC-V Calling Convention (Integer ABI)

RISC-V follows the standard integer calling convention defined in the RISC-V ELF psABI:

```mermaid
graph LR
    subgraph "Integer Calling Convention"
        RetReg["Return Address<br/>x1<br/>riscVImports.ml:32"]
        ArgRegs["Arguments<br/>x10-x17<br/>riscVImports.ml:36-43"]
        StackArgs["Stack Args<br/>x2 + offset<br/>riscVImports.ml:46"]
    end
    
    subgraph "Function Integration"
        Stubs["Function Stubs<br/>riscVImports.ml:57-61"]
        Rules["Taint/Type Rules<br/>riscVImports.ml:66-72"]
        RetAddr["Return Handling<br/>riscVImports.ml:80"]
    end
    
    RetReg --> Stubs
    ArgRegs --> Stubs
    StackArgs --> Stubs
    Stubs --> Rules
    Stubs --> RetAddr
```

Sources: [ocaml/src/disassembly/riscVImports.ml:31-83]()

## Testing Infrastructure

The PowerPC and RISC-V implementations include comprehensive testing frameworks that validate instruction semantics against real CPU execution.

### PowerPC Test Framework Structure

```mermaid
graph TB
    subgraph "Test Configuration"
        ConfigTemplate["powerpc64.ini.in<br/>powerpc64.ini.in:1-94"]
        TestUtil["PowerPC64 Util<br/>test_powerpc64_isn.py:3-5"]
    end
    
    subgraph "Test Categories"
        Basics["Basic Operations<br/>test_powerpc64_isn.py:15-40"]
        Arithmetic["Arithmetic Tests<br/>test_powerpc64_isn.py:49-220"]
        Logic["Logic Operations<br/>test_powerpc64_isn.py:229-318"]
        Compare["Compare Tests<br/>test_powerpc64_isn.py:327-370"]
        Branch["Branching Tests<br/>test_powerpc64_isn.py:379-500"]
    end
    
    subgraph "Test Execution"
        Assembly["Assembly Code<br/>GNU Toolchain"]
        BinCAT["BinCAT Analysis<br/>Symbolic Execution"]
        Comparison["Result Comparison<br/>Register/Flag Validation"]
    end
    
    ConfigTemplate --> TestUtil
    TestUtil --> Basics
    TestUtil --> Arithmetic
    TestUtil --> Logic
    TestUtil --> Compare
    TestUtil --> Branch
    
    Basics --> Assembly
    Arithmetic --> Assembly
    Logic --> Assembly
    Compare --> Assembly
    Branch --> Assembly
    
    Assembly --> BinCAT
    BinCAT --> Comparison
```

Sources: [test/test_powerpc64_isn.py:1-500](), [test/powerpc64.ini.in:1-94]()

### Test Parameter Coverage

The PowerPC test suite uses parametrized testing to achieve comprehensive instruction coverage:

| Test Category | Parameters | Example Operations |
|---------------|------------|-------------------|
| Arithmetic | ARITH_OPS | `add`, `sub`, `addc`, `subfc`, `adde`, `subfe` |
| Logic | Logic operations | `or`, `xor`, `and`, `andc`, `orc`, `eqv`, `nand`, `nor` |
| Compare | Condition codes | `cmp`, `cmpl`, `cmpi`, `cmpli` |
| Branch | Condition bytes | Valid condition combinations for `bclr` |

The tests validate both instruction execution and flag updates, ensuring complete semantic accuracy.

Sources: [test/test_powerpc64_isn.py:49-500]()

## Configuration and Integration

Both PowerPC and RISC-V architectures integrate with BinCAT's configuration system and support various analysis modes.

### Architecture Configuration Options

| Architecture | Config Section | Key Parameters |
|-------------|----------------|----------------|
| PowerPC | `[powerpc64]` | `endianness`, `processor_version` |
| RISC-V | `[program]` | `architecture = riscv32/riscv64` |

The configuration system supports both 32-bit and 64-bit variants of each architecture, with appropriate register sizing and instruction set selection.

Sources: [test/powerpc64.ini.in:27-29]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/doc/source/conf.py](python/doc/source/conf.py)
- [python/idabincat/analyzer_conf.py](python/idabincat/analyzer_conf.py)
- [python/idabincat/bcplugin.py](python/idabincat/bcplugin.py)
- [python/idabincat/dump_binary.py](python/idabincat/dump_binary.py)
- [python/idabincat/gui.py](python/idabincat/gui.py)
- [python/idabincat/netnode.py](python/idabincat/netnode.py)
- [python/idabincat/npkgen.py](python/idabincat/npkgen.py)
- [python/idabincat/plugin_options.py](python/idabincat/plugin_options.py)
- [python/pybincat/cfa.py](python/pybincat/cfa.py)
- [python/webbincat/__init__.py](python/webbincat/__init__.py)
- [python/webbincat/run_debug.sh](python/webbincat/run_debug.sh)
- [python/webbincat/wsgi.py](python/webbincat/wsgi.py)

</details>



This document covers the three primary user interfaces for interacting with BinCAT: the IDA Pro plugin, the web service API, and the command line interface. It details the architecture, components, and interaction patterns for each interface, focusing on how users configure and execute binary analysis through these different entry points.

For information about the core analysis engine that these interfaces invoke, see [Core Analysis Engine](#2). For details about configuration file formats used by these interfaces, see [Configuration System](#5).

## Interface Overview

BinCAT provides three distinct user interfaces that all converge on the same core analysis engine:

```mermaid
graph TD
    subgraph "User Interface Layer"
        IDA["IDA Pro Plugin<br/>bcplugin.py"]
        Web["Web Service<br/>wsgi.py"]
        CLI["Command Line<br/>bincat binary"]
    end
    
    subgraph "Analysis Execution"
        LocalAnalyzer["LocalAnalyzer<br/>QProcess execution"]
        WebAnalyzer["WebAnalyzer<br/>HTTP API client"]
        DirectExec["Direct Execution<br/>subprocess call"]
    end
    
    subgraph "Core Engine"
        Engine["BinCAT OCaml Binary<br/>Abstract Interpretation"]
    end
    
    subgraph "Configuration Management"
        AnalyzerConfig["AnalyzerConfig<br/>INI file handling"]
        Templates["Config Templates<br/>Architecture defaults"]
    end
    
    IDA --> LocalAnalyzer
    IDA --> WebAnalyzer
    Web --> LocalAnalyzer
    CLI --> DirectExec
    
    LocalAnalyzer --> Engine
    WebAnalyzer --> Engine
    DirectExec --> Engine
    
    IDA --> AnalyzerConfig
    Web --> AnalyzerConfig
    CLI --> AnalyzerConfig
    
    AnalyzerConfig --> Templates
```

**Interface Comparison**

| Interface | Target Users | Execution Mode | Configuration | Results Display |
|-----------|--------------|----------------|---------------|-----------------|
| IDA Plugin | Reverse engineers | Local/Remote | GUI forms + text editor | Integrated visualization |
| Web Service | Automation/CI | Remote sandboxed | HTTP API | JSON responses |
| Command Line | Scripting/batch | Local | INI files | File output |

Sources: [python/idabincat/bcplugin.py:106-164](), [python/webbincat/wsgi.py:62-71]()

## IDA Pro Plugin Architecture

The IDA Pro plugin provides the most comprehensive user interface, integrating directly with IDA's disassembly environment for interactive analysis.

### Plugin Components

```mermaid
graph TD
    subgraph "Plugin Entry Point"
        BincatPlugin["BincatPlugin<br/>idaapi.plugin_t"]
        State["State<br/>Plugin state container"]
    end
    
    subgraph "GUI Components"
        ConfigForm["BinCATConfigForm_t<br/>Analysis configuration"]
        MemForm["BinCATMemForm_t<br/>Memory visualization"]
        OptionsForm["BinCATOptionsForm_t<br/>Plugin settings"]
        EditForm["EditConfigurationFileForm_t<br/>Raw config editing"]
    end
    
    subgraph "Analysis Management"
        AnalyzerConfigurations["AnalyzerConfigurations<br/>Config persistence"]
        LocalAnalyzer["LocalAnalyzer<br/>QProcess execution"]
        WebAnalyzer["WebAnalyzer<br/>Remote execution"]
    end
    
    subgraph "Data Management"
        Netnode["Netnode<br/>IDB persistence"]
        ConfigHelpers["ConfigHelpers<br/>IDA data extraction"]
        NpkGen["NpkGen<br/>Type info generation"]
    end
    
    BincatPlugin --> State
    State --> ConfigForm
    State --> MemForm
    State --> OptionsForm
    State --> EditForm
    
    ConfigForm --> AnalyzerConfigurations
    ConfigForm --> LocalAnalyzer
    ConfigForm --> WebAnalyzer
    
    State --> Netnode
    AnalyzerConfigurations --> ConfigHelpers
    LocalAnalyzer --> NpkGen
    WebAnalyzer --> NpkGen
```

Sources: [python/idabincat/bcplugin.py:106-181](), [python/idabincat/gui.py:91-976]()

### Configuration Interface

The `BinCATConfigForm_t` class provides the main configuration interface with several key components:

**Register and Memory Configuration**
- Table views for initial register states with custom delegates
- Memory region configuration with add/remove functionality
- Support for both forward and backward analysis modes

**Analysis Parameters**
- Start and stop address specification with "Current" button helpers
- Analysis method selection (forward vs backward)
- Binary remapping options for non-ELF formats

**Configuration Management**
- Save/load configurations to/from IDB with named slots
- Export/import functionality for sharing configurations
- Raw text editing through `EditConfigurationFileForm_t`

Sources: [python/idabincat/gui.py:511-976](), [python/idabincat/analyzer_conf.py:502-876]()

### Analysis Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigForm as "BinCATConfigForm_t"
    participant State
    participant Analyzer as "LocalAnalyzer/WebAnalyzer"
    participant Engine as "BinCAT Engine"
    participant Results as "Result Processing"
    
    User->>ConfigForm: Configure analysis parameters
    ConfigForm->>State: Update edit_config
    User->>ConfigForm: Click "Start" button
    ConfigForm->>State: launch_analysis()
    State->>Analyzer: run()
    
    alt Local Analysis
        Analyzer->>Engine: QProcess.start(bincat, ...)
        Engine-->>Analyzer: Analysis results
    else Remote Analysis
        Analyzer->>Engine: HTTP POST to /analyze
        Engine-->>Analyzer: JSON response
    end
    
    Analyzer->>Results: analysis_finish_cb()
    Results->>State: Parse CFA results
    State->>ConfigForm: Update UI state
```

Sources: [python/idabincat/bcplugin.py:242-341](), [python/idabincat/bcplugin.py:342-519]()

## Web Service Architecture

The web service provides a REST API for remote binary analysis, designed for automation and integration with other tools.

### API Endpoints

```mermaid
graph TD
    subgraph "Flask Application"
        App["Flask app<br/>wsgi.py"]
    end
    
    subgraph "Core Endpoints"
        Version["/version<br/>API version check"]
        Analyze["/analyze<br/>Submit analysis job"]
        Upload["/add<br/>Upload binary files"]
        Download["/download/{sha256}<br/>Retrieve results"]
    end
    
    subgraph "Utility Endpoints"
        Home["/<br/>Service status"]
        ConvertTnpk["/convert_to_tnpk/{sha256}<br/>Generate type info"]
    end
    
    subgraph "Security Layer"
        Firejail["Firejail Sandboxing<br/>Process isolation"]
        FileStorage["SHA256-based Storage<br/>Content addressing"]
    end
    
    App --> Version
    App --> Analyze
    App --> Upload
    App --> Download
    App --> Home
    App --> ConvertTnpk
    
    Analyze --> Firejail
    Analyze --> FileStorage
    Upload --> FileStorage
    Download --> FileStorage
    ConvertTnpk --> Firejail
```

Sources: [python/webbincat/wsgi.py:62-310]()

### Analysis Workflow

The web service implements a secure, stateless analysis workflow:

**File Upload Phase**
1. Client uploads binary and configuration files via `/add` endpoint
2. Files stored with SHA256 content addressing in `BINARY_STORAGE_FOLDER`
3. Configuration references files by SHA256 instead of paths

**Analysis Execution**
1. `/analyze` endpoint validates configuration and input file availability
2. Creates temporary directory with hardlinked input files
3. Executes BinCAT in firejail sandbox with restricted filesystem access
4. Captures all outputs (stdout, stderr, analysis logs, CFA marshal files)

**Result Retrieval**
1. All outputs stored with SHA256 addressing
2. `/download/{sha256}` endpoint serves results with optional zlib compression
3. Results include error codes, logs, and analysis artifacts

Sources: [python/webbincat/wsgi.py:127-310]()

### Security Model

The web service implements multiple security layers:

```mermaid
graph TD
    subgraph "Request Processing"
        Validation["Input Validation<br/>SHA256 checks, INI parsing"]
        FileCheck["File Existence<br/>Referenced files uploaded"]
    end
    
    subgraph "Sandbox Execution"
        Firejail["Firejail Isolation"]
        PrivateFS["--private filesystem"]
        NoNetwork["--net=none"]
        Whitelist["--whitelist analysis dir"]
        NoRoot["--noroot user namespace"]
        Seccomp["--seccomp syscall filtering"]
    end
    
    subgraph "File System"
        ContentAddr["SHA256 Content Addressing"]
        TempDir["Temporary Analysis Directory"]
        Cleanup["Automatic Cleanup"]
    end
    
    Validation --> FileCheck
    FileCheck --> Firejail
    Firejail --> PrivateFS
    Firejail --> NoNetwork
    Firejail --> Whitelist
    Firejail --> NoRoot
    Firejail --> Seccomp
    
    Firejail --> ContentAddr
    ContentAddr --> TempDir
    TempDir --> Cleanup
```

Sources: [python/webbincat/wsgi.py:281-305](), [python/webbincat/wsgi.py:55-60]()

## Interface Integration Patterns

### Configuration Compatibility

All three interfaces use the same `AnalyzerConfig` class for configuration management, ensuring consistent behavior:

```mermaid
graph TD
    subgraph "Configuration Sources"
        IDAForms["IDA GUI Forms<br/>Interactive editing"]
        WebAPI["Web API Requests<br/>JSON/multipart"]
        CLIFiles["CLI INI Files<br/>Direct file input"]
    end
    
    subgraph "Common Configuration Layer"
        AnalyzerConfig["AnalyzerConfig<br/>INI format handling"]
        ConfigHelpers["ConfigHelpers<br/>Architecture detection"]
        InitialState["InitialState<br/>Register/memory defaults"]
    end
    
    subgraph "Output Formats"
        IDAInternal["IDA Internal<br/>State objects"]
        WebJSON["Web JSON<br/>Serialized configs"]
        CLIFiles2["CLI INI Files<br/>Written to disk"]
    end
    
    IDAForms --> AnalyzerConfig
    WebAPI --> AnalyzerConfig
    CLIFiles --> AnalyzerConfig
    
    AnalyzerConfig --> ConfigHelpers
    AnalyzerConfig --> InitialState
    
    AnalyzerConfig --> IDAInternal
    AnalyzerConfig --> WebJSON
    AnalyzerConfig --> CLIFiles2
```

Sources: [python/idabincat/analyzer_conf.py:502-876](), [python/idabincat/analyzer_conf.py:77-421]()

### Analysis Result Processing

Each interface handles analysis results differently while using the same core CFA parsing:

**IDA Plugin Result Processing**
- Parses CFA results using `pybincat.cfa.CFA.parse()`
- Updates IDA database with taint colors and analysis state
- Provides interactive memory and register visualization
- Persists results in IDA netnode for session restoration

**Web Service Result Processing**
- Returns analysis artifacts as SHA256 references in JSON
- Clients download specific files (logs, CFA marshal, output INI)
- Stateless design requires clients to manage result correlation

**Command Line Result Processing**  
- Writes output files directly to specified paths
- No post-processing or visualization
- Suitable for batch processing and automation scripts

Sources: [python/idabincat/bcplugin.py:614-690](), [python/webbincat/wsgi.py:204-254](), [python/pybincat/cfa.py:180-244]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [doc/install_manual.md](doc/install_manual.md)
- [doc/windows_build.md](doc/windows_build.md)
- [python/doc/source/conf.py](python/doc/source/conf.py)
- [python/idabincat/analyzer_conf.py](python/idabincat/analyzer_conf.py)
- [python/idabincat/bcplugin.py](python/idabincat/bcplugin.py)
- [python/idabincat/dump_binary.py](python/idabincat/dump_binary.py)
- [python/idabincat/gui.py](python/idabincat/gui.py)
- [python/idabincat/netnode.py](python/idabincat/netnode.py)
- [python/idabincat/plugin_options.py](python/idabincat/plugin_options.py)
- [python/install_plugin.py](python/install_plugin.py)
- [python/pybincat/cfa.py](python/pybincat/cfa.py)

</details>



This document covers the IDA Pro plugin component of BinCAT, which provides the primary graphical user interface for conducting binary analysis directly within IDA Pro. The plugin integrates BinCAT's abstract interpretation engine with IDA's disassembly and analysis environment, allowing users to configure, execute, and visualize static analysis results.

For information about the core analysis engine that powers this plugin, see [Core Analysis Engine](#2). For details about the web service interface, see [Web Service](#4.2). For configuration file format specifications, see [Configuration Format](#5.1).

## Plugin Architecture

The IDA Pro plugin follows IDA's standard plugin architecture, implementing the required plugin interface while providing a comprehensive GUI framework for BinCAT analysis.

### Plugin Infrastructure

```mermaid
graph TB
    subgraph "IDA Plugin Interface"
        BincatPlugin["BincatPlugin"]
        PluginInit["init()"]
        PluginRun["run()"]
        PluginTerm["term()"]
    end
    
    subgraph "Plugin State Management"
        State["State"]
        GUI["GUI"]
        Netnode["Netnode"]
        PluginOptions["PluginOptions"]
    end
    
    subgraph "Analysis Execution"
        LocalAnalyzer["LocalAnalyzer"]
        WebAnalyzer["WebAnalyzer"]
        AnalyzerTimer["LocalAnalyzerTimer"]
    end
    
    subgraph "Configuration Management"
        AnalyzerConfig["AnalyzerConfig"]
        AnalyzerConfigurations["AnalyzerConfigurations"]
        ConfigHelpers["ConfigHelpers"]
    end
    
    BincatPlugin --> PluginInit
    BincatPlugin --> PluginRun
    BincatPlugin --> PluginTerm
    BincatPlugin --> State
    
    State --> GUI
    State --> Netnode
    State --> AnalyzerConfigurations
    State --> LocalAnalyzer
    State --> WebAnalyzer
    
    GUI --> PluginOptions
    LocalAnalyzer --> AnalyzerTimer
    
    AnalyzerConfigurations --> AnalyzerConfig
    AnalyzerConfig --> ConfigHelpers
```

Sources: [python/idabincat/bcplugin.py:106-182](), [python/idabincat/analyzer_conf.py:502-580]()

The `BincatPlugin` class implements IDA's `idaapi.plugin_t` interface with standard lifecycle methods. The `State` class serves as the central coordinator, managing all plugin state including current analysis results, configuration data, and GUI components.

### State Management and Persistence

```mermaid
graph LR
    subgraph "IDA Database Storage"
        NetNode["Netnode('$ com.bincat.bcplugin')"]
        OutIni["out.ini"]
        AnalyzerLog["analyzer.log"]
        RemappedBin["remapped_bin_path"]
        CurrentEA["current_ea"]
    end
    
    subgraph "Runtime State"
        State["State"]
        CurrentCFA["current_cfa"]
        CurrentUnrel["current_unrel"]
        Overrides["overrides"]
        Configurations["configurations"]
    end
    
    subgraph "Plugin Options"
        PluginOptions["PluginOptions"]
        ConfigFile["options.ini"]
        AutoStart["autostart"]
        SaveToIDB["save_to_idb"]
        WebAnalyzer["web_analyzer"]
    end
    
    State --> NetNode
    NetNode --> OutIni
    NetNode --> AnalyzerLog
    NetNode --> RemappedBin
    NetNode --> CurrentEA
    
    State --> CurrentCFA
    State --> CurrentUnrel
    State --> Overrides
    State --> Configurations
    
    PluginOptions --> ConfigFile
    ConfigFile --> AutoStart
    ConfigFile --> SaveToIDB
    ConfigFile --> WebAnalyzer
```

Sources: [python/idabincat/bcplugin.py:521-603](), [python/idabincat/netnode.py:33-333](), [python/idabincat/plugin_options.py:32-67]()

The plugin uses IDA's netnode system for persistent storage of analysis results and configuration data. The `Netnode` class provides a JSON-serializable key-value store that survives IDA session restarts, allowing users to reload previous analysis results.

## User Interface Components

The plugin provides multiple GUI forms for different aspects of analysis configuration and result visualization.

### Main GUI Forms

```mermaid
graph TB
    subgraph "Primary Forms"
        GUI["GUI"]
        ConfigForm["BinCATConfigForm_t"]
        MemForm["BinCATMemForm_t"]
        OptionsForm["BinCATOptionsForm_t"]
        EditConfigForm["EditConfigurationFileForm_t"]
    end
    
    subgraph "Configuration Components"
        RegModel["CFGRegTableModel"]
        MemModel["CFGMemTableModel"]
        ConfigCombo["cfg_select ComboBox"]
        StartAddr["ip_start_addr LineEdit"]
        StopAddr["ip_stop_addr LineEdit"]
    end
    
    subgraph "Memory Viewer Components"
        HexWidget["HexViewWidget"]
        RegionSelect["region_select ComboBox"]
        RangeSelect["range_select ComboBox"]
        Meminfo["Meminfo"]
    end
    
    subgraph "Analysis Controls"
        StartButton["Start Button"]
        SaveButton["Save Button"]
        LoadButton["Load Button"]
        EditButton["Edit Button"]
        RemapCheckbox["Remap Binary Checkbox"]
    end
    
    GUI --> ConfigForm
    GUI --> MemForm
    GUI --> OptionsForm
    ConfigForm --> EditConfigForm
    
    ConfigForm --> RegModel
    ConfigForm --> MemModel
    ConfigForm --> ConfigCombo
    ConfigForm --> StartAddr
    ConfigForm --> StopAddr
    ConfigForm --> StartButton
    ConfigForm --> SaveButton
    ConfigForm --> LoadButton
    ConfigForm --> EditButton
    ConfigForm --> RemapCheckbox
    
    MemForm --> HexWidget
    MemForm --> RegionSelect
    MemForm --> RangeSelect
    MemForm --> Meminfo
```

Sources: [python/idabincat/gui.py:91-509](), [python/idabincat/gui.py:511-962](), [python/idabincat/gui.py:1077-1267]()

The `GUI` class coordinates multiple Qt-based forms that provide different views and controls for BinCAT analysis. Each form is implemented as an IDA `PluginForm` subclass to integrate properly with IDA's windowing system.

### Configuration Interface

```mermaid
graph TB
    subgraph "Configuration Management"
        BinCATConfigForm_t["BinCATConfigForm_t"]
        ConfigSelect["cfg_select"]
        RegTable["regs_table"]
        MemTable["mem_table"]
        AddressInputs["Address Inputs"]
    end
    
    subgraph "Initial State Models"
        CFGRegTableModel["CFGRegTableModel"]
        CFGMemTableModel["CFGMemTableModel"]
        InitialState["InitialState"]
        RegSpecs["Register Specifications"]
        MemSpecs["Memory Specifications"]
    end
    
    subgraph "Configuration Storage"
        AnalyzerConfigurations["AnalyzerConfigurations"]
        ConfigByEA["config_by_ea"]
        NamesCache["names_cache"]
        DefaultConfigs["Default Configs"]
    end
    
    subgraph "Analysis Options"
        AnalysisMethod["Forward/Backward Radio"]
        RemapBinary["Remap Binary Checkbox"]
        SaveToIDB["Save to IDB Checkbox"]
        StartStop["Start/Stop Addresses"]
    end
    
    BinCATConfigForm_t --> ConfigSelect
    BinCATConfigForm_t --> RegTable
    BinCATConfigForm_t --> MemTable
    BinCATConfigForm_t --> AddressInputs
    BinCATConfigForm_t --> AnalysisMethod
    BinCATConfigForm_t --> RemapBinary
    BinCATConfigForm_t --> SaveToIDB
    BinCATConfigForm_t --> StartStop
    
    RegTable --> CFGRegTableModel
    MemTable --> CFGMemTableModel
    CFGRegTableModel --> InitialState
    CFGMemTableModel --> InitialState
    InitialState --> RegSpecs
    InitialState --> MemSpecs
    
    ConfigSelect --> AnalyzerConfigurations
    AnalyzerConfigurations --> ConfigByEA
    AnalyzerConfigurations --> NamesCache
    AnalyzerConfigurations --> DefaultConfigs
```

Sources: [python/idabincat/gui.py:511-962](), [python/idabincat/gui.py:1375-1700]()

The configuration interface allows users to set up initial register and memory states, configure analysis parameters, and manage multiple configuration profiles. The table models provide editable views of the initial state specifications.

## Analysis Execution System

The plugin supports both local and remote analysis execution through a unified interface.

### Analyzer Selection and Execution

```mermaid
graph TB
    subgraph "Analyzer Factory"
        State["State"]
        NewAnalyzer["new_analyzer()"]
        PluginOptions["PluginOptions"]
        WebAnalyzerFlag["web_analyzer"]
        ServerURL["server_url"]
    end
    
    subgraph "Local Analysis"
        LocalAnalyzer["LocalAnalyzer"]
        QProcess["QtCore.QProcess"]
        LocalAnalyzerTimer["LocalAnalyzerTimer"]
        BincatBinary["bincat executable"]
        ConfigFiles["init.ini, out.ini, log files"]
    end
    
    subgraph "Remote Analysis"
        WebAnalyzer["WebAnalyzer"]
        RequestsModule["requests module"]
        FileUpload["File Upload"]
        SHA256Management["SHA256 Management"]
        ServerAPI["BinCAT Server API"]
    end
    
    subgraph "Analysis Workflow"
        StartAnalysis["start_analysis()"]
        GenerateTNPK["generate_tnpk()"]
        ProcessOutput["process_output()"]
        FinishCallback["analysis_finish_cb()"]
    end
    
    State --> NewAnalyzer
    NewAnalyzer --> PluginOptions
    PluginOptions --> WebAnalyzerFlag
    PluginOptions --> ServerURL
    
    NewAnalyzer --> LocalAnalyzer
    NewAnalyzer --> WebAnalyzer
    
    LocalAnalyzer --> QProcess
    LocalAnalyzer --> LocalAnalyzerTimer
    LocalAnalyzer --> BincatBinary
    LocalAnalyzer --> ConfigFiles
    
    WebAnalyzer --> RequestsModule
    WebAnalyzer --> FileUpload
    WebAnalyzer --> SHA256Management
    WebAnalyzer --> ServerAPI
    
    StartAnalysis --> GenerateTNPK
    GenerateTNPK --> ProcessOutput
    ProcessOutput --> FinishCallback
```

Sources: [python/idabincat/bcplugin.py:183-519](), [python/idabincat/bcplugin.py:564-576]()

The analyzer system automatically selects between local and remote execution based on plugin options. Local analysis uses `QProcess` to execute the BinCAT binary, while remote analysis uploads files to a web service and retrieves results.

### Analysis Result Processing

```mermaid
graph LR
    subgraph "Analysis Output"
        OutIni["out.ini"]
        LogFile["analyzer.log"]
        CFAMarshal["cfaout.marshal"]
    end
    
    subgraph "Result Parsing"
        CFAParser["cfa_module.CFA.parse()"]
        CFAObject["CFA Object"]
        NodeData["Node Data"]
        UnrelData["Unrel Data"]
    end
    
    subgraph "IDA Integration"
        BackgroundColors["Background Colors"]
        TaintColors["Taint Colors"]
        NodeIDs["current_node_ids"]
        CurrentEA["current_ea"]
        SetCurrentEA["set_current_ea()"]
    end
    
    subgraph "Persistent Storage"
        Netnode["Netnode Storage"]
        IDBSave["Save to IDB"]
        ResultCache["Result Cache"]
    end
    
    OutIni --> CFAParser
    LogFile --> CFAParser
    CFAMarshal --> CFAParser
    CFAParser --> CFAObject
    CFAObject --> NodeData
    CFAObject --> UnrelData
    
    CFAObject --> BackgroundColors
    NodeData --> TaintColors
    CFAObject --> NodeIDs
    CFAObject --> CurrentEA
    CurrentEA --> SetCurrentEA
    
    CFAObject --> Netnode
    Netnode --> IDBSave
    Netnode --> ResultCache
```

Sources: [python/idabincat/bcplugin.py:614-693](), [python/pybincat/cfa.py:160-243]()

Analysis results are parsed into a `CFA` (Control Flow Automaton) object that provides access to node states and memory information. The plugin applies visual feedback to IDA by coloring instructions based on taint analysis results.

## Memory Visualization

The plugin provides a specialized hexadecimal memory viewer for examining analysis results.

### Memory Viewer Architecture

```mermaid
graph TB
    subgraph "Memory Form Components"
        BinCATMemForm_t["BinCATMemForm_t"]
        RegionSelect["region_select ComboBox"]
        RangeSelect["range_select ComboBox"]
        HexViewWidget["HexViewWidget"]
    end
    
    subgraph "Memory Data Model"
        Meminfo["Meminfo"]
        UnrelData["Unrel Data"]
        MemRanges["mem_ranges()"]
        ValueAccess["Value Access"]
        TaintAccess["Taint Access"]
    end
    
    subgraph "Memory Regions"
        GlobalMem["global (mem)"]
        HeapMem["heap (h1, h2, ...)"]
        RegMem["registers (reg)"]
        StackMem["stack regions"]
    end
    
    subgraph "Value Display"
        HexDisplay["Hexadecimal Display"]
        ASCIIDisplay["ASCII Display"]
        TaintColors["Taint Coloring"]
        TypeInfo["Type Information"]
    end
    
    BinCATMemForm_t --> RegionSelect
    BinCATMemForm_t --> RangeSelect
    BinCATMemForm_t --> HexViewWidget
    
    HexViewWidget --> Meminfo
    Meminfo --> UnrelData
    UnrelData --> MemRanges
    Meminfo --> ValueAccess
    Meminfo --> TaintAccess
    
    RegionSelect --> GlobalMem
    RegionSelect --> HeapMem
    RegionSelect --> RegMem
    RegionSelect --> StackMem
    
    HexViewWidget --> HexDisplay
    HexViewWidget --> ASCIIDisplay
    HexViewWidget --> TaintColors
    HexViewWidget --> TypeInfo
```

Sources: [python/idabincat/gui.py:210-336](), [python/idabincat/gui.py:337-509]()

The memory viewer uses the `Meminfo` class to abstract access to memory values and taint information from analysis results. It provides both hexadecimal and ASCII views with taint-based coloring to highlight security-relevant data flows.

## Configuration System Integration

The plugin integrates closely with IDA's analysis environment to automatically generate appropriate configurations.

### IDA Integration Helpers

```mermaid
graph TB
    subgraph "IDA Information Extraction"
        ConfigHelpers["ConfigHelpers"]
        GetArch["get_arch()"]
        GetFileType["get_file_type()"]
        GetSections["get_sections()"]
        GetImports["get_imports()"]
        GetBitness["get_bitness()"]
    end
    
    subgraph "Architecture Detection"
        ProcName["ida_ida.inf_get_procname()"]
        ArchMapping["Architecture Mapping"]
        X86Detection["x86/x64"]
        ARMDetection["ARMv7/ARMv8"]
        PPCDetection["PowerPC"]
    end
    
    subgraph "Binary Format Analysis"
        FileTypeDetection["File Type Detection"]
        PEAnalysis["PE Analysis"]
        ELFAnalysis["ELF Analysis"]
        SectionMapping["Section Mapping"]
        ImportAnalysis["Import Analysis"]
    end
    
    subgraph "Default Configuration Generation"
        DefaultConfig["get_default_config()"]
        InitialState["Initial State Generation"]
        RegisterDefaults["Register Defaults"]
        MemoryDefaults["Memory Defaults"]
        CallConvention["Calling Convention"]
    end
    
    ConfigHelpers --> GetArch
    ConfigHelpers --> GetFileType
    ConfigHelpers --> GetSections
    ConfigHelpers --> GetImports
    ConfigHelpers --> GetBitness
    
    GetArch --> ProcName
    ProcName --> ArchMapping
    ArchMapping --> X86Detection
    ArchMapping --> ARMDetection
    ArchMapping --> PPCDetection
    
    GetFileType --> FileTypeDetection
    FileTypeDetection --> PEAnalysis
    FileTypeDetection --> ELFAnalysis
    GetSections --> SectionMapping
    GetImports --> ImportAnalysis
    
    ConfigHelpers --> DefaultConfig
    DefaultConfig --> InitialState
    InitialState --> RegisterDefaults
    InitialState --> MemoryDefaults
    DefaultConfig --> CallConvention
```

Sources: [python/idabincat/analyzer_conf.py:77-421](), [python/idabincat/analyzer_conf.py:804-878]()

The `ConfigHelpers` class provides static methods that extract architectural and binary format information from IDA's database to automatically generate appropriate analysis configurations. This includes detecting the target architecture, extracting section mappings, and setting up default register and memory states.

## Plugin Lifecycle and State Management

The plugin manages complex state transitions and provides mechanisms for analysis persistence and recovery.

### Plugin State Transitions

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized: init() called
    Initialized --> Ready: State created
    Ready --> Configuring: User opens config
    Configuring --> Ready: Config saved
    Ready --> Analyzing: Start analysis
    Analyzing --> Processing: Analysis complete
    Processing --> ResultsReady: Results parsed
    ResultsReady --> Ready: Analysis finished
    ResultsReady --> Analyzing: Re-run analysis
    Ready --> [*]: term() called
    
    note right of Analyzing
        LocalAnalyzer or WebAnalyzer
        QProcess execution
        Timer for cancellation
    end note
    
    note right of Processing
        CFA parsing
        Background coloring
        Netnode storage
    end note
```

Sources: [python/idabincat/bcplugin.py:120-163](), [python/idabincat/bcplugin.py:174-181]()

The plugin follows IDA's standard lifecycle with additional state management for analysis execution and result persistence. The `State` class maintains consistency across analysis runs and provides recovery mechanisms for interrupted sessions.

| Plugin Component | Purpose | Key Classes |
|------------------|---------|-------------|
| Main Plugin | IDA plugin interface | `BincatPlugin` |
| State Management | Centralized state coordination | `State`, `Netnode` |
| Configuration | Analysis setup and management | `AnalyzerConfig`, `ConfigHelpers` |
| GUI Forms | User interface components | `BinCATConfigForm_t`, `BinCATMemForm_t` |
| Analysis Execution | Local and remote analysis | `LocalAnalyzer`, `WebAnalyzer` |
| Result Visualization | Memory and taint display | `Meminfo`, `HexViewWidget` |
| Options Management | Plugin preferences | `PluginOptions` |

The IDA Pro plugin provides a comprehensive interface for conducting static binary analysis within the familiar IDA environment, combining automatic configuration generation with flexible manual control over analysis parameters and visualization of complex analysis results.

---

# Page: Web Service

# Web Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/doc/source/conf.py](python/doc/source/conf.py)
- [python/idabincat/analyzer_conf.py](python/idabincat/analyzer_conf.py)
- [python/idabincat/bcplugin.py](python/idabincat/bcplugin.py)
- [python/idabincat/dump_binary.py](python/idabincat/dump_binary.py)
- [python/idabincat/gui.py](python/idabincat/gui.py)
- [python/idabincat/netnode.py](python/idabincat/netnode.py)
- [python/idabincat/npkgen.py](python/idabincat/npkgen.py)
- [python/idabincat/plugin_options.py](python/idabincat/plugin_options.py)
- [python/pybincat/cfa.py](python/pybincat/cfa.py)
- [python/webbincat/__init__.py](python/webbincat/__init__.py)
- [python/webbincat/run_debug.sh](python/webbincat/run_debug.sh)
- [python/webbincat/wsgi.py](python/webbincat/wsgi.py)

</details>



The BinCAT web service provides a Flask-based HTTP API that enables remote binary analysis capabilities. This service allows users to upload binaries and configuration files, execute BinCAT analysis in a sandboxed environment, and retrieve results through a RESTful interface. The web service also supports type information generation through NPK file conversion.

For information about the IDA Pro plugin interface, see [IDA Pro Plugin](#4.1). For details about configuration file format, see [Configuration System](#5).

## Architecture Overview

The web service implements a client-server architecture where the Flask application serves as the analysis backend, accepting analysis requests and binary files from remote clients. The service ensures security through sandboxing and manages files using SHA256-based storage.

**Web Service Architecture**
```mermaid
graph TB
    subgraph "Client Side"
        WebAnalyzer["WebAnalyzer"]
        PluginOptions["PluginOptions"]
        ConfigUpload["Configuration Upload"]
    end
    
    subgraph "Flask Web Service"
        FlaskApp["Flask Application"]
        VersionEndpoint["/version"]
        AnalyzeEndpoint["/analyze"]
        UploadEndpoint["/add"]
        DownloadEndpoint["/download/<sha256>"]
        NPKEndpoint["/convert_to_tnpk/<sha256>"]
    end
    
    subgraph "File Management"
        BinaryStorage["SHA256-based Storage"]
        FileValidation["File Validation"]
        CompressionHandler["Compression Handler"]
    end
    
    subgraph "Analysis Engine"
        FirejailSandbox["Firejail Sandbox"]
        BincatProcess["BinCAT Process"]
        NPKGenerator["NPK Generator"]
    end
    
    WebAnalyzer --> VersionEndpoint
    WebAnalyzer --> UploadEndpoint
    WebAnalyzer --> AnalyzeEndpoint
    WebAnalyzer --> NPKEndpoint
    
    FlaskApp --> BinaryStorage
    FlaskApp --> FirejailSandbox
    
    AnalyzeEndpoint --> FileValidation
    AnalyzeEndpoint --> FirejailSandbox
    FirejailSandbox --> BincatProcess
    
    NPKEndpoint --> NPKGenerator
    
    UploadEndpoint --> BinaryStorage
    DownloadEndpoint --> BinaryStorage
    DownloadEndpoint --> CompressionHandler
```

Sources: [python/webbincat/wsgi.py:1-310](), [python/idabincat/bcplugin.py:343-519]()

## Flask Application Structure

The web service is implemented as a Flask application with configurable binary storage and integrated security measures. The application validates firejail availability at startup and ensures the binary storage directory exists.

**Core Flask Application Setup**
```mermaid
graph LR
    subgraph "Application Bootstrap"
        FlaskApp["Flask(__name__)"]
        BinaryStorageCheck["Binary Storage Validation"]
        FirejailCheck["Firejail Availability Check"]
        APIVersion["API_VERSION = '1.2'"]
    end
    
    subgraph "Configuration"
        StorageFolder["BINARY_STORAGE_FOLDER"]
        SHA256Regex["SHA256_RE Pattern"]
        LoggingSetup["Logging Configuration"]
    end
    
    FlaskApp --> BinaryStorageCheck
    FlaskApp --> FirejailCheck
    FlaskApp --> StorageFolder
    BinaryStorageCheck --> LoggingSetup
    FirejailCheck --> LoggingSetup
```

The application initializes with essential validation checks and exits if critical dependencies are missing:

Sources: [python/webbincat/wsgi.py:43-59]()

## API Endpoints

The web service exposes five primary endpoints that handle version information, file management, analysis execution, and NPK generation.

### Version and Basic Information

The service provides version information and basic status through simple endpoints:

- `GET /` - Returns basic service information and API version
- `GET /version` - Returns the current API version string

Sources: [python/webbincat/wsgi.py:62-70]()

### File Upload and Download System

The file management system uses SHA256 hashing for content-addressable storage with optional compression support.

**File Management Flow**
```mermaid
graph TD
    subgraph "Upload Process"
        UploadRequest["PUT /add"]
        FileValidation["File Validation"]
        SHA256Calc["calc_sha256()"]
        StoreFile["store_string_to_file()"]
        ReturnHash["Return SHA256 Hash"]
    end
    
    subgraph "Download Process"
        DownloadRequest["GET /download/<sha256>"]
        PathValidation["SHA256_RE.match()"]
        FileExists["os.path.isfile()"]
        CompressionCheck["compression == 'zlib'"]
        ZlibCompress["zlib.compress()"]
        RawFile["Raw File Return"]
    end
    
    UploadRequest --> FileValidation
    FileValidation --> SHA256Calc
    SHA256Calc --> StoreFile
    StoreFile --> ReturnHash
    
    DownloadRequest --> PathValidation
    PathValidation --> FileExists
    FileExists --> CompressionCheck
    CompressionCheck --> ZlibCompress
    CompressionCheck --> RawFile
```

The upload endpoint accepts files and stores them using SHA256-based naming:

Sources: [python/webbincat/wsgi.py:93-124]()

The download endpoint supports both raw and zlib-compressed file retrieval:

Sources: [python/webbincat/wsgi.py:73-91]()

### Analysis Execution Endpoint

The `/analyze` endpoint handles the core analysis functionality, accepting configuration files and orchestrating the sandboxed analysis process.

**Analysis Request Processing**
```mermaid
graph TD
    subgraph "Request Validation"
        AnalyzeRequest["POST /analyze"]
        InitFileCheck["Check 'init.ini' file"]
        ConfigParse["configparser.RawConfigParser()"]
        SectionValidation["Validate required sections"]
        KeyValidation["Validate required keys"]
    end
    
    subgraph "File Reference Validation"
        ExtractBinaryName["Extract binary filepath"]
        ExtractCFAFile["Extract CFA file reference"]
        ExtractHeaders["Extract header files"]
        SHA256Validation["Validate SHA256 format"]
        FileExistence["Check file existence"]
    end
    
    subgraph "Analysis Execution"
        TempDirectory["tempfile.mkdtemp()"]
        FilePreparation["Prepare input files"]
        ConfigWrite["Write configuration"]
        RunBincat["run_bincat()"]
        ResultCollection["Collect output files"]
    end
    
    AnalyzeRequest --> InitFileCheck
    InitFileCheck --> ConfigParse
    ConfigParse --> SectionValidation
    SectionValidation --> KeyValidation
    KeyValidation --> ExtractBinaryName
    ExtractBinaryName --> SHA256Validation
    SHA256Validation --> FileExistence
    FileExistence --> TempDirectory
    TempDirectory --> FilePreparation
    FilePreparation --> RunBincat
    RunBincat --> ResultCollection
```

The endpoint performs comprehensive validation of the configuration file and referenced binaries:

Sources: [python/webbincat/wsgi.py:127-188]()

The analysis execution creates a temporary directory, prepares input files, and executes BinCAT in a sandboxed environment:

Sources: [python/webbincat/wsgi.py:189-254]()

### NPK Generation Endpoint

The NPK conversion endpoint processes header files to generate type information packages for BinCAT analysis.

Sources: [python/webbincat/wsgi.py:257-278]()

## Sandboxed Execution Environment

The web service implements security through firejail sandboxing, creating an isolated execution environment for BinCAT analysis.

**Firejail Security Configuration**
```mermaid
graph LR
    subgraph "Security Measures"
        NoSound["--nosound"]
        DropCaps["--caps.drop=all"]
        Quiet["--quiet"]
        PrivateRoot["--private"]
        PrivateDev["--private-dev"]
        PrivateEtc["--private-etc"]
        NoGroups["--nogroups"]
        NoRoot["--noroot"]
        NoNewPrivs["--nonewprivs"]
        Seccomp["--seccomp"]
        NoNetwork["--net=none"]
        Whitelist["--whitelist=<dirname>"]
    end
    
    subgraph "Process Execution"
        FirejailCmd["firejail command"]
        BincatExec["bincat init.ini out.ini analyzer.log"]
        ProcessCapture["subprocess.check_output()"]
    end
    
    NoSound --> FirejailCmd
    DropCaps --> FirejailCmd
    PrivateRoot --> FirejailCmd
    NoNetwork --> FirejailCmd
    Whitelist --> FirejailCmd
    FirejailCmd --> BincatExec
    BincatExec --> ProcessCapture
```

The `run_bincat` function constructs a comprehensive firejail command that isolates the analysis process:

Sources: [python/webbincat/wsgi.py:281-305]()

## Client-Side Integration

The `WebAnalyzer` class in the IDA plugin provides the client-side interface to the web service, handling file uploads, analysis requests, and result retrieval.

**WebAnalyzer Client Architecture**
```mermaid
graph TD
    subgraph "WebAnalyzer Class"
        Constructor["__init__()"]
        ServerURL["server_url configuration"]
        VersionCheck["check_version()"]
        ReachableServer["reachable_server flag"]
    end
    
    subgraph "File Upload Management"
        SHA256Digest["sha256_digest()"]
        UploadFile["upload_file()"]
        UploadConfirm["User confirmation dialog"]
        HeadRequest["requests.head() check"]
    end
    
    subgraph "Analysis Workflow"
        ConfigPatch["Configuration patching"]
        FileUploadLoop["Upload referenced files"]
        AnalysisRequest["POST /analyze"]
        ResultDownload["Download result files"]
        FinishCallback["finish_cb()"]
    end
    
    Constructor --> ServerURL
    Constructor --> VersionCheck
    VersionCheck --> ReachableServer
    
    UploadFile --> HeadRequest
    HeadRequest --> UploadConfirm
    UploadConfirm --> SHA256Digest
    
    ConfigPatch --> FileUploadLoop
    FileUploadLoop --> AnalysisRequest
    AnalysisRequest --> ResultDownload
    ResultDownload --> FinishCallback
```

The `WebAnalyzer` class manages the complete client workflow:

Sources: [python/idabincat/bcplugin.py:343-365]()

### File Upload Process

The client implements a secure file upload process with user confirmation and duplicate detection:

Sources: [python/idabincat/bcplugin.py:490-518]()

### Analysis Execution Flow

The analysis workflow involves configuration patching, file uploads, and result processing:

Sources: [python/idabincat/bcplugin.py:394-473]()

## NPK Generation Integration

The web service integrates with the NPK generation system to provide type information compilation services.

**NPK Generation Workflow**
```mermaid
graph LR
    subgraph "NPK Request Processing"
        NPKRequest["POST /convert_to_tnpk/<sha256>"]
        FileRetrieval["Retrieve header file"]
        NPKGenCall["idabincat.npkgen.NpkGen()"]
        GenerateTNPK["generate_tnpk()"]
    end
    
    subgraph "NPK Generation Process"
        HeaderData["Header data processing"]
        GCCPreprocess["GCC preprocessing"]
        C2Newspeak["c2newspeak compilation"]
        NPKFile["Generated .npk file"]
    end
    
    subgraph "Result Storage"
        NPKStorage["Store NPK in binary storage"]
        ReturnSHA256["Return SHA256 reference"]
        ErrorHandling["Exception handling"]
    end
    
    NPKRequest --> FileRetrieval
    FileRetrieval --> NPKGenCall
    NPKGenCall --> GenerateTNPK
    GenerateTNPK --> HeaderData
    HeaderData --> GCCPreprocess
    GCCPreprocess --> C2Newspeak
    C2Newspeak --> NPKFile
    NPKFile --> NPKStorage
    NPKStorage --> ReturnSHA256
```

The NPK generation endpoint processes header files through the compilation toolchain:

Sources: [python/webbincat/wsgi.py:257-278](), [python/idabincat/npkgen.py:95-162]()

## Configuration and Security

The web service implements multiple layers of security and configuration management to ensure safe operation in network environments.

### Security Measures

- **Sandboxing**: All analysis executions run within firejail containers with minimal privileges
- **File Validation**: SHA256-based file identification prevents path traversal attacks
- **Network Isolation**: Analysis processes have no network access
- **Privilege Dropping**: Containers run with dropped capabilities and no root access

### File Storage Management

The service uses content-addressable storage with SHA256 hashing, enabling deduplication and preventing filename-based attacks:

Sources: [python/webbincat/wsgi.py:104-118]()

This web service architecture provides a robust, secure, and scalable platform for remote BinCAT analysis while maintaining the security isolation necessary for untrusted binary analysis.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/frontend/lexer.mll](ocaml/src/frontend/lexer.mll)
- [ocaml/src/frontend/parser.mly](ocaml/src/frontend/parser.mly)
- [ocaml/src/main.ml](ocaml/src/main.ml)
- [ocaml/src/utils/config.ml](ocaml/src/utils/config.ml)
- [python/idabincat/conf/default.ini](python/idabincat/conf/default.ini)

</details>



The Configuration System is BinCAT's central component for parsing and managing analysis parameters through INI-style configuration files. It bridges user-specified analysis settings with the internal data structures used by the abstract interpretation engine, providing validation, type conversion, and architecture-specific parameter handling.

For information about the specific format and parameters available in configuration files, see [Configuration Format](#5.1).

## Architecture Overview

The Configuration System consists of three main components: a lexical analyzer, a parser, and a configuration storage module that work together to transform INI files into internal data structures.

### Configuration Processing Pipeline

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(*.ini)"] --> Lexer["Lexer<br/>(lexer.mll)"]
    Lexer --> Parser["Parser<br/>(parser.mly)"]
    Parser --> Validator["Validation Logic<br/>(mandatory_keys check)"]
    Validator --> ConfigModule["Config Module<br/>(config.ml)"]
    
    ConfigModule --> AnalysisEngine["Analysis Engine<br/>(interpreter.ml)"]
    ConfigModule --> ArchDecoder["Architecture Decoders<br/>(x86decoder.ml, etc.)"]
    ConfigModule --> StateInit["State Initialization<br/>(domains)"]
    
    subgraph "Parser Components"
        Lexer
        Parser
        Validator
    end
    
    subgraph "Configuration Storage"
        ConfigModule
        GlobalVars["Global Variables<br/>(!Config.architecture, etc.)"]
        HashTables["Hash Tables<br/>(tainting_rules, etc.)"]
        ConfigModule --> GlobalVars
        ConfigModule --> HashTables
    end
```

Sources: [ocaml/src/frontend/lexer.mll:1-256](), [ocaml/src/frontend/parser.mly:1-634](), [ocaml/src/utils/config.ml:1-377]()

### Parser Architecture

```mermaid
graph TD
    subgraph "Lexical Analysis"
        Keywords["Keywords Table<br/>(Hashtbl.t)"]
        Tokens["Token Generation<br/>(STRING, INT, etc.)"]
        ByteReading["Byte String Reading<br/>(read_bytes function)"]
    end
    
    subgraph "Syntactic Analysis"
        Grammar["Grammar Rules<br/>(section, program_item, etc.)"]
        Sections["Section Parsing<br/>(PROGRAM, ANALYZER, STATE)"]
        Validation["Mandatory Key Validation<br/>(mandatory_keys hashtbl)"]
    end
    
    subgraph "Semantic Actions"
        GlobalUpdate["Global Variable Updates<br/>(Config.architecture := a)"]
        TableUpdate["Table Population<br/>(Hashtbl.replace operations)"]
        TypeConversion["Type Conversion<br/>(Z.to_int, update_boolean)"]
    end
    
    Keywords --> Tokens
    Tokens --> Grammar
    Grammar --> Sections
    Sections --> Validation
    Validation --> GlobalUpdate
    GlobalUpdate --> TableUpdate
    TableUpdate --> TypeConversion
```

Sources: [ocaml/src/frontend/lexer.mll:24-141](), [ocaml/src/frontend/parser.mly:44-161](), [ocaml/src/frontend/parser.mly:92-111]()

## Configuration Sections

The configuration system supports multiple sections, each handling different aspects of the analysis setup:

| Section | Purpose | Key Components |
|---------|---------|----------------|
| `[program]` | Binary file and architecture settings | `architecture`, `format`, `filepath`, `call_conv` |
| `[analyzer]` | Analysis parameters and limits | `unroll`, `analysis_ep`, `analysis`, `loglevel` |
| `[state]` | Initial register and memory state | `reg[...]`, `mem[...]`, `heap[...]` |
| `[sections]` | Binary section mapping | `section[name]` with virtual/raw addresses |
| `[libraries]` | Function tainting rules | Library name with function specifications |
| `[assert]` | Assertion rules for validation | `U` (untainted), `T` (tainted) function calls |
| `[imports]` | Import function mappings | Address to library/function name mappings |
| `[override]` | State overrides at specific addresses | Register, memory, and heap overrides |

### Architecture-Specific Sections

```mermaid
graph TD
    ArchSection["Architecture-Specific Sections"] --> X86Section["[x86] Section"]
    ArchSection --> X64Section["[x64] Section"]
    ArchSection --> ARMSection["[armv7]/[armv8] Sections"]
    ArchSection --> PPCSection["[powerpc]/[powerpc64] Sections"]
    ArchSection --> RISCVSection["[rv32i]/[rv64i] Sections"]
    
    X86Section --> X86Config["mem_model = flat/segmented<br/>cs, ds, ss, es, fs, gs<br/>gdt[index] = value"]
    X64Section --> X64Config["cs, ds, ss, es, fs, gs<br/>fs_base, gs_base<br/>gdt[index] = value"]
    ARMSection --> ARMConfig["endianness = little/big"]
    PPCSection --> PPCConfig["endianness = little/big<br/>processor_version = int"]
    RISCVSection --> RISCVConfig["(architecture-specific settings)"]
    
    subgraph "Validation"
        MandatoryCheck["Mandatory Key Checking<br/>(x86_mandatory_keys, x64_mandatory_keys)"]
        X86Config --> MandatoryCheck
        X64Config --> MandatoryCheck
    end
```

Sources: [ocaml/src/frontend/parser.mly:62-111](), [ocaml/src/frontend/parser.mly:426-494](), [ocaml/src/frontend/parser.mly:452-476]()

## Configuration Data Structures

The configuration system uses a variety of OCaml data types to represent different aspects of the analysis configuration:

### Core Configuration Types

```mermaid
graph TD
    ConfigTypes["Configuration Types"] --> BasicTypes["Basic Types"]
    ConfigTypes --> ComplexTypes["Complex Types"]
    ConfigTypes --> GlobalVars["Global Variables"]
    
    BasicTypes --> ArchType["archi_t<br/>(X86, X64, ARMv7, etc.)"]
    BasicTypes --> FormatType["format_t<br/>(PE, ELF, RAW, etc.)"]
    BasicTypes --> CallConvType["call_conv_t<br/>(CDECL, STDCALL, etc.)"]
    BasicTypes --> AnalysisType["analysis_t<br/>(Forward/Backward)"]
    
    ComplexTypes --> TaintType["tvalue<br/>(Taint_all, Taint, etc.)"]
    ComplexTypes --> ContentType["cvalue<br/>(Content, Bytes, etc.)"]
    ComplexTypes --> FunType["fun_t<br/>(Fun_name, Fun_addr)"]
    
    GlobalVars --> ArchVar["architecture: archi_t ref"]
    GlobalVars --> CallConvVar["call_conv: call_conv_t ref"]
    GlobalVars --> EpVar["ep: Z.t ref"]
    GlobalVars --> UnrollVar["unroll: int ref"]
```

Sources: [ocaml/src/utils/config.ml:49-58](), [ocaml/src/utils/config.ml:110-119](), [ocaml/src/utils/config.ml:168-187](), [ocaml/src/utils/config.ml:225-227]()

### Hash Tables for Rules and Mappings

```mermaid
graph TD
    HashTables["Configuration Hash Tables"] --> TaintingRules["tainting_rules<br/>((string * string), (call_conv_t * taint_t option * taint_t list))"]
    HashTables --> TypingRules["typing_rules<br/>(string, TypedC.ftyp)"]
    HashTables --> ImportTbl["import_tbl<br/>(Z.t, (string * string))"]
    HashTables --> FunSkipTbl["funSkipTbl<br/>(fun_t, Z.t * ((cvalue option * tvalue list) option))"]
    HashTables --> RegOverride["reg_override<br/>(Z.t, ((string * (Register.t -> (cvalue option * tvalue list))) list))"]
    HashTables --> MemOverride["mem_override<br/>(Z.t, ((Z.t * int) * (cvalue option * tvalue list)) list)"]
    HashTables --> AssertTbl["assert_untainted_functions<br/>assert_tainted_functions<br/>(Z.t, taint_t list)"]
    
    TaintingRules --> LibraryFunc["Library Function<br/>Taint Specifications"]
    TypingRules --> FuncTypes["Function Type<br/>Information"]
    ImportTbl --> ImportMapping["Import Address<br/>to Function Mapping"]
    FunSkipTbl --> SkipSpecs["Function Skip<br/>Specifications"]
    RegOverride --> StateOverride["State Override<br/>at Addresses"]
    MemOverride --> StateOverride
    AssertTbl --> AssertRules["Assertion Rules<br/>for Validation"]
```

Sources: [ocaml/src/utils/config.ml:232-236](), [ocaml/src/utils/config.ml:253-254](), [ocaml/src/utils/config.ml:263-271]()

## Validation System

The configuration parser includes a comprehensive validation system that ensures all mandatory parameters are provided and validates architecture-specific requirements:

### Mandatory Parameter Validation

```mermaid
graph TD
    MandatoryValidation["Mandatory Parameter Validation"] --> MandatoryKeys["mandatory_keys<br/>(Hashtbl.t)"]
    MandatoryValidation --> ArchMandatory["Architecture-Specific<br/>Mandatory Keys"]
    
    MandatoryKeys --> GlobalMandatory["Global Mandatory Items<br/>(MODE, CALL_CONV, MEM_SZ, etc.)"]
    
    ArchMandatory --> X86Mandatory["x86_mandatory_keys<br/>(SS, DS, CS, ES, FS, GS, GDT, MEM_MODEL)"]
    ArchMandatory --> X64Mandatory["x64_mandatory_keys<br/>(SS, DS, CS, ES, FS, GS, GDT, FS_BASE, GS_BASE)"]
    
    subgraph "Validation Process"
        UpdateMandatory["update_mandatory function<br/>(marks keys as provided)"]
        CheckContext["check_context function<br/>(validates all required keys)"]
        
        GlobalMandatory --> UpdateMandatory
        X86Mandatory --> UpdateMandatory
        X64Mandatory --> UpdateMandatory
        UpdateMandatory --> CheckContext
    end
    
    CheckContext --> ValidationResult["Validation Result<br/>(abort if missing items)"]
```

Sources: [ocaml/src/frontend/parser.mly:44-60](), [ocaml/src/frontend/parser.mly:62-88](), [ocaml/src/frontend/parser.mly:102-111](), [ocaml/src/frontend/parser.mly:121-161]()

## Integration with Analysis Engine

The Configuration System integrates with other BinCAT components through global variables and hash tables that are consulted throughout the analysis process:

### Configuration Usage Flow

```mermaid
graph TD
    ConfigParsing["Configuration Parsing<br/>(parser.mly)"] --> ConfigStorage["Configuration Storage<br/>(config.ml globals)"]
    
    ConfigStorage --> AnalysisEngine["Analysis Engine"]
    ConfigStorage --> ArchDecoder["Architecture Decoders"]
    ConfigStorage --> StateInit["State Initialization"]
    
    AnalysisEngine --> UnrollLimits["Unroll Limits<br/>(!Config.unroll)"]
    AnalysisEngine --> EntryPoint["Entry Point<br/>(!Config.ep)"]
    AnalysisEngine --> AnalysisType["Analysis Type<br/>(!Config.analysis)"]
    
    ArchDecoder --> Architecture["Architecture<br/>(!Config.architecture)"]
    ArchDecoder --> CallConv["Calling Convention<br/>(!Config.call_conv)"]
    ArchDecoder --> ImportRules["Import Rules<br/>(Config.import_tbl)"]
    
    StateInit --> RegisterInit["Register Initialization<br/>(!Config.register_content)"]
    StateInit --> MemoryInit["Memory Initialization<br/>(!Config.memory_content)"]
    StateInit --> TaintRules["Taint Rules<br/>(Config.tainting_rules)"]
    
    subgraph "Runtime Configuration Access"
        GlobalAccess["Global Variable Access<br/>(direct reference)"]
        TableLookup["Hash Table Lookup<br/>(Hashtbl.find operations)"]
    end
```

Sources: [ocaml/src/utils/config.ml:95-148](), [ocaml/src/utils/config.ml:232-271](), [ocaml/src/main.ml:24-51]()

The Configuration System serves as the central hub for all analysis parameters, ensuring that user-specified settings are properly validated, converted to appropriate data types, and made available to all components of the BinCAT analysis engine through a well-defined interface of global variables and lookup tables.

---

# Page: Configuration Format

# Configuration Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/frontend/lexer.mll](ocaml/src/frontend/lexer.mll)
- [ocaml/src/frontend/parser.mly](ocaml/src/frontend/parser.mly)
- [ocaml/src/main.ml](ocaml/src/main.ml)
- [ocaml/src/utils/config.ml](ocaml/src/utils/config.ml)
- [python/idabincat/conf/default.ini](python/idabincat/conf/default.ini)

</details>



This document describes the INI-based configuration format used by BinCAT for specifying analysis parameters, initial program state, and various analysis options. The configuration format is parsed by BinCAT's OCaml frontend and converted into internal data structures that drive the analysis engine.

For information about using configuration templates and the IDA plugin's configuration interface, see [IDA Pro Plugin](#4.1). For details about the web service configuration API, see [Web Service](#4.2).

## Configuration File Structure

BinCAT uses a structured INI format with multiple sections that define different aspects of the analysis. The configuration is parsed using a custom lexer and parser that converts the INI format into OCaml data structures.

### Configuration Parsing Flow

```mermaid
flowchart TD
    ConfigFile["Configuration File<br/>(*.ini)"] --> Lexer["Lexer.token<br/>(lexer.mll)"]
    Lexer --> Parser["Parser.process<br/>(parser.mly)"]
    Parser --> ConfigModule["Config module<br/>(config.ml)"]
    
    ConfigModule --> ProgSection["Program Settings<br/>Config.binary, Config.architecture"]
    ConfigModule --> StateSection["Initial State<br/>Config.register_content, Config.memory_content"]  
    ConfigModule --> AnalyzerSection["Analysis Parameters<br/>Config.analysis, Config.unroll"]
    ConfigModule --> ArchSection["Architecture-specific<br/>Config.gdt, Config.memory_model"]
    
    ProgSection --> AnalysisEngine["Analysis Engine"]
    StateSection --> AnalysisEngine
    AnalyzerSection --> AnalysisEngine
    ArchSection --> AnalysisEngine
```

Sources: [ocaml/src/frontend/parser.mly:258-259](), [ocaml/src/frontend/lexer.mll:178-256](), [ocaml/src/utils/config.ml:1-377]()

## Configuration Sections

The configuration format supports the following main sections, each enclosed in square brackets:

| Section | Purpose | Required |
|---------|---------|----------|
| `[program]` | Binary file and architecture settings | Yes |
| `[analyzer]` | Analysis parameters and options | Yes |
| `[state]` | Initial register and memory state | Optional |
| `[sections]` | Manual memory section mapping | Optional |
| `[imports]` | Import address table | Optional |
| `[override]` | State override at specific addresses | Optional |
| `[assert]` | Taint assertion rules | Optional |
| `[library_name]` | Library-specific tainting rules | Optional |

### Architecture-Specific Sections

Each supported architecture has its own optional section for architecture-specific settings:

- `[x86]` - x86-specific settings (memory model, segment registers)
- `[x64]` - x64-specific settings (segment registers, base addresses)  
- `[armv7]`, `[armv8]` - ARM-specific settings (endianness)
- `[powerpc]`, `[powerpc64]` - PowerPC settings (endianness, processor version)
- `[rv32i]`, `[rv64i]` - RISC-V settings
- `[IDA]` - IDA Pro plugin settings

Sources: [ocaml/src/frontend/parser.mly:266-283](), [ocaml/src/frontend/parser.mly:426-494]()

## Mandatory Configuration Parameters

### Core Required Parameters

The parser enforces that certain mandatory parameters are present for a valid configuration:

```mermaid
graph TD
    MandatoryCheck["check_context()<br/>(parser.mly:121)"] --> ProgramMandatory["Program Section<br/>Mandatory Items"]
    MandatoryCheck --> AnalyzerMandatory["Analyzer Section<br/>Mandatory Items"]
    MandatoryCheck --> ArchMandatory["Architecture-specific<br/>Mandatory Items"]
    
    ProgramMandatory --> BinaryPath["filepath<br/>Config.binary"]
    ProgramMandatory --> Architecture["architecture<br/>Config.architecture"] 
    ProgramMandatory --> Format["format<br/>Config.format"]
    ProgramMandatory --> CallConv["call_conv<br/>Config.call_conv"]
    ProgramMandatory --> MemSize["mem_sz<br/>Config.address_sz"]
    ProgramMandatory --> OpSize["op_sz<br/>Config.operand_sz"]
    ProgramMandatory --> StackWidth["stack_width<br/>Config.stack_width"]
    ProgramMandatory --> Mode["mode<br/>Config.mode"]
    
    AnalyzerMandatory --> EntryPoint["analyser_ep<br/>Config.ep"]
    AnalyzerMandatory --> Analysis["analysis<br/>Config.analysis"]
    AnalyzerMandatory --> StoreCFA["store_marshalled_cfa<br/>Config.store_mcfa"]
    AnalyzerMandatory --> InCFA["in_marshalled_cfa_file<br/>Config.in_mcfa_file"]
    AnalyzerMandatory --> OutCFA["out_marshalled_cfa_file<br/>Config.out_mcfa_file"]
    
    ArchMandatory --> X86Required["x86: segments, gdt, mem_model"]
    ArchMandatory --> X64Required["x64: segments, gdt, base addresses"]
```

Sources: [ocaml/src/frontend/parser.mly:44-58](), [ocaml/src/frontend/parser.mly:121-161]()

## Data Types and Value Formats

### Basic Data Types

The configuration format supports several data types for values:

| Type | Format | Example | OCaml Type |
|------|--------|---------|------------|
| Integer | Decimal, hex (`0x`), octal (`0o`) | `0x401000`, `1048576` | `Z.t` |
| Heap Integer | `H` prefix | `H0x1000` | `Z.t` |
| String | Alphanumeric | `x86`, `cdecl` | `string` |
| Quoted String | Double quotes | `"C:\path\binary.exe"` | `string` |
| Hex Bytes | Pipe delimited | `\|41424344\|` | `string` |
| Boolean | TRUE/FALSE | `TRUE`, `FALSE` | `bool` |

### Memory and Register Initialization

Memory and register values can be initialized with content and taint information:

```ini
# Register initialization
reg[eax] = 0x12345678
reg[ebx] = |41424344|  # Hex bytes
reg[ecx] = 0x1000 ! 0xFF  # Value with taint mask

# Memory initialization  
mem[0x401000] = 0x12345678
mem[0x402000*4] = |DEADBEEF|  # 4 repetitions
heap[0x1000] = H0x2000  # Heap memory
```

Sources: [ocaml/src/frontend/parser.mly:589-634](), [ocaml/src/utils/config.ml:168-224]()

## Configuration Section Details

### Program Section

The `[program]` section contains essential binary and architecture information:

```ini
[program]
mode = protected
call_conv = cdecl  
mem_sz = 32
op_sz = 32
stack_width = 32
architecture = x86
format = pe
filepath = "C:\path\to\binary.exe"
```

**Key Parameters:**
- `architecture`: One of `x86`, `x64`, `armv7`, `armv8`, `powerpc`, `powerpc64`, `rv32i`, `rv64i`
- `format`: Binary format - `pe`, `elf`, `elfobj`, `raw`, `manual`
- `call_conv`: Calling convention - `cdecl`, `stdcall`, `fastcall`, `aapcs`, `svr`, `sysv`, `ms`, `riscv`
- `mode`: Processor mode - `protected`, `real`

Sources: [ocaml/src/frontend/parser.mly:360-393](), [ocaml/src/utils/config.ml:49-69]()

### Analyzer Section  

The `[analyzer]` section controls analysis behavior and parameters:

```ini
[analyzer]
ini_version = 4
unroll = 300
function_unroll = 50
kset_bound = 10
analysis_ep = 0x401000
loglevel = 3
analysis = forward_binary
store_marshalled_cfa = true
out_marshalled_cfa_file = "output.cfa"
```

**Analysis Types:**
- `forward_binary`: Forward analysis from binary
- `forward_cfa`: Forward analysis from CFA  
- `backward`: Backward analysis

Sources: [ocaml/src/frontend/parser.mly:495-518](), [ocaml/src/utils/config.ml:87-95]()

### State Initialization

The `[state]` section defines initial program state:

```ini
[state]
reg[eax] = 0x12345678
reg[esp] = 0x7ffe0000
mem[0x401000] = |4883EC20|  # mov instruction bytes
mem[0x402000*16] = 0x0      # 16 zero words
heap[0x1000] = H0x2000      # Heap allocation
```

Sources: [ocaml/src/frontend/parser.mly:547-558](), [ocaml/src/utils/config.ml:238-246]()

## Tainting and Function Rules

### Library Tainting Rules

BinCAT supports library-specific tainting rules for modeling external function behavior:

```ini
[msvcrt]
call_conv = cdecl
printf<cdecl>(_,*)  # First arg untainted, second arg buffer taint
fgets<cdecl>(*,_,_)  # Return value gets buffer taint
@ = scanf<cdecl>(_,*) # Address taint on return
```

**Taint Annotations:**
- `_`: No taint (untainted)
- `*`: Buffer taint 
- `@`: Address taint

Sources: [ocaml/src/frontend/parser.mly:560-580](), [ocaml/src/utils/config.ml:256-267]()

### Override Rules

Override rules allow modifying state at specific program addresses during analysis:

```ini
[override]
0x401020 = reg[eax], 0x12345678; mem[0x1000], |DEADBEEF|
0x401030 = heap[0x2000,0x0], H0x3000
```

Sources: [ocaml/src/frontend/parser.mly:285-334](), [ocaml/src/utils/config.ml:234-236]()

## Configuration Parsing Implementation

### Parser Token Flow

```mermaid
flowchart LR
    Input["INI File"] --> Lexer["Lexer Tokens"]
    Lexer --> Parser["Parser Rules"]
    Parser --> Actions["Semantic Actions"]
    Actions --> Config["Config Module"]
    
    subgraph "Token Types"
        StringToken["STRING"]
        IntToken["INT/HINT"] 
        BytesToken["HEX_BYTES"]
        SectionToken["LEFT_SQ_BRACKET"]
        KeywordToken["Keywords<br/>(147 total)"]
    end
    
    subgraph "Parser Rules"
        ProcessRule["process"]
        SectionRule["sections"] 
        ProgramRule["program"]
        StateRule["state"]
        AnalyzerRule["analyzer"]
    end
    
    subgraph "Config Storage"
        GlobalVars["Global References<br/>Config.binary, Config.ep"]
        HashTables["Hash Tables<br/>Config.gdt, Config.import_tbl"] 
        Lists["Lists<br/>Config.memory_content"]
    end
    
    Lexer --> StringToken
    Lexer --> IntToken
    Lexer --> BytesToken
    Lexer --> SectionToken
    Lexer --> KeywordToken
    
    Parser --> ProcessRule
    Parser --> SectionRule
    Parser --> ProgramRule
    Parser --> StateRule 
    Parser --> AnalyzerRule
    
    Actions --> GlobalVars
    Actions --> HashTables
    Actions --> Lists
```

The parser uses semantic actions to populate the `Config` module's global state as it processes each configuration section.

Sources: [ocaml/src/frontend/lexer.mll:24-141](), [ocaml/src/frontend/parser.mly:19-161](), [ocaml/src/utils/config.ml:19-361]()

## Configuration Validation

The parser performs validation during parsing:

1. **Version Check**: Ensures `ini_version = 4` for compatibility
2. **Mandatory Parameters**: Verifies all required parameters are present  
3. **Type Validation**: Converts strings to appropriate OCaml types
4. **Architecture Consistency**: Validates architecture-specific requirements
5. **Boolean Validation**: Accepts only `TRUE`/`FALSE` for boolean values

The validation is implemented in the `check_context()` function which is called after parsing completes.

Sources: [ocaml/src/frontend/parser.mly:114-161](), [ocaml/src/frontend/parser.mly:92-111]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/code.mli](ocaml/src/data-struct/code.mli)
- [ocaml/src/data-struct/data.ml](ocaml/src/data-struct/data.ml)
- [ocaml/src/data-struct/data.mli](ocaml/src/data-struct/data.mli)
- [ocaml/src/data-struct/mapped_mem.ml](ocaml/src/data-struct/mapped_mem.ml)
- [ocaml/src/loaders/elf.ml](ocaml/src/loaders/elf.ml)
- [ocaml/src/loaders/elf_core.ml](ocaml/src/loaders/elf_core.ml)
- [ocaml/src/loaders/elf_coredump.ml](ocaml/src/loaders/elf_coredump.ml)
- [ocaml/src/loaders/loader.mli](ocaml/src/loaders/loader.mli)
- [ocaml/src/loaders/manual.ml](ocaml/src/loaders/manual.ml)
- [ocaml/src/loaders/raw.ml](ocaml/src/loaders/raw.ml)

</details>



## Purpose and Scope

The Data Management system in BinCAT handles the fundamental data types, memory mapping, and binary file loading that support the analysis engine. This encompasses the core data structures for representing words and addresses, the memory mapping abstraction for binary files, and the pluggable loader architecture for different binary formats.

For information about the abstract interpretation domains that operate on these data types, see [Value and Type Domains](#2.3). For details about the configuration system that controls data management behavior, see [Configuration System](#5).

## Core Data Types

BinCAT defines two fundamental data types that form the foundation of all binary analysis operations: `Word.t` for representing bit-level values and `Address.t` for representing memory addresses with region information.

### Word Data Type

The `Word` module provides arbitrary-precision integers with explicit bit-width tracking. Each word consists of a `Z.t` value (arbitrary precision integer) paired with a size in bits.

```mermaid
graph TD
    WordT["Word.t"]
    WordT --> ZValue["Z.t value"]
    WordT --> BitSize["int size"]
    
    WordT --> Operations["Word Operations"]
    Operations --> Arithmetic["add, sub"]
    Operations --> Bitwise["binary, unary"]
    Operations --> Conversion["of_int, to_int, of_string"]
    Operations --> Manipulation["truncate, size_extension"]
    
    WordT --> ByteOps["Byte Operations"]
    ByteOps --> ToBytes["to_bytes"]
    ByteOps --> FromBytes["i_to_bytes"]
```

**Word Operations and Semantics**

| Operation | Function | Description |
|-----------|----------|-------------|
| Creation | `Word.of_int`, `Word.zero`, `Word.one` | Create words from integers or constants |
| Arithmetic | `Word.add`, `Word.sub` | Arithmetic operations with size tracking |
| Bitwise | `Word.binary`, `Word.unary` | Generic bitwise operations with truncation |
| Conversion | `Word.to_string`, `Word.to_int` | String and integer conversion |
| Manipulation | `Word.truncate`, `Word.size_extension` | Bit-width manipulation |

Sources: [ocaml/src/data-struct/data.ml:20-112](), [ocaml/src/data-struct/data.mli:19-69]()

### Address Data Type with Region Management

The `Address` module extends the word concept with memory region information, supporting both global memory and dynamically allocated heap regions.

```mermaid
graph TD
    AddressT["Address.t"]
    AddressT --> Region["region"]
    AddressT --> Offset["Word.t offset"]
    
    Region --> Global["Global"]
    Region --> Heap["Heap(id, size)"]
    
    HeapMgmt["Heap Management"]
    HeapMgmt --> NewHeap["new_heap_region"]
    HeapMgmt --> GetHeap["get_heap_region"] 
    HeapMgmt --> SizeHeap["size_of_heap_region"]
    HeapMgmt --> HeapTbl["heap_tbl hashtable"]
    HeapMgmt --> HeapId["heap_id counter"]
    
    AddressOps["Address Operations"]
    AddressOps --> AddrArith["add_offset, inc, dec"]
    AddressOps --> AddrConv["of_int, to_int, of_word"]
    AddressOps --> AddrComp["compare, equal, sub"]
    AddressOps --> AddrBinary["binary, unary operations"]
```

**Address Region Types**

| Region Type | Description | Storage |
|-------------|-------------|---------|
| `Global` | Static memory regions (code, global variables) | Single global address space |
| `Heap(id, size)` | Dynamic allocations with unique IDs | Tracked in `heap_tbl` hashtable |

Sources: [ocaml/src/data-struct/data.ml:114-252](), [ocaml/src/data-struct/data.mli:71-176]()

## Memory Mapping Architecture

The memory mapping system provides a unified interface for accessing binary data regardless of the underlying file format. The `Mapped_mem` module defines the core abstractions for memory-mapped files and sections.

### Section and Memory Layout

```mermaid
graph TD
    MappedMem["Mapped_mem.t"]
    MappedMem --> Sections["section_t list"]
    MappedMem --> EntryPoint["Data.Address.t entrypoint"]
    
    SectionT["section_t"]
    SectionT --> MappedFile["mapped_file: array_t"]
    SectionT --> FileName["mapped_file_name: string"]
    SectionT --> Name["name: string"]
    SectionT --> VirtAddr["virt_addr: Data.Address.t"]
    SectionT --> VirtEnd["virt_addr_end: Data.Address.t"]
    SectionT --> VirtSize["virt_size: Z.t"]
    SectionT --> RawAddr["raw_addr: Z.t"]
    SectionT --> RawEnd["raw_addr_end: Z.t"]
    SectionT --> RawSize["raw_size: Z.t"]
    
    ArrayT["array_t"]
    ArrayT --> BigArray["Bigarray.Array1.t"]
    ArrayT --> IntUnsigned["int8_unsigned_elt"]
    ArrayT --> CLayout["c_layout"]
```

**Memory Access Functions**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `map_file` | Memory-map a file | Creates `Bigarray` from file descriptor |
| `find_section` | Locate section containing address | Linear search through section list |
| `read` | Read byte at virtual address | Translates vaddr to file offset |
| `string_from_addr` | Read string from virtual address | Bulk read with bounds checking |

Sources: [ocaml/src/data-struct/mapped_mem.ml:23-118]()

## Binary Loader Architecture

BinCAT employs a modular loader architecture supporting multiple binary formats through a common interface. Each loader produces a `Mapped_mem.t` structure containing sections and an entry point.

### Loader Module Structure

```mermaid
graph TD
    LoaderInterface["Loader Module Interface"]
    LoaderInterface --> ElfLoader["Elf.make_mapped_mem"]
    LoaderInterface --> RawLoader["Raw.make_mapped_mem"] 
    LoaderInterface --> ManualLoader["Manual.make_mapped_mem"]
    LoaderInterface --> ElfCoredump["Elf_coredump.make_coredump_mapped_mem"]
    
    ElfLoader --> ElfCore["Elf_core.to_elf"]
    ElfLoader --> ElfReloc["Relocation Processing"]
    ElfLoader --> ElfSections["sections_from_ph"]
    
    ElfReloc --> RelocTypes["Relocation Types"]
    RelocTypes --> JumpSlot["reloc_jump_slot"]
    RelocTypes --> GlobDat["reloc_glob_dat"] 
    RelocTypes --> Relative["reloc_relative"]
    RelocTypes --> Copy["reloc_copy"]
    
    RawLoader --> SingleSection["Single Section Creation"]
    ManualLoader --> ConfigSections["Config.sections"]
    ElfCoredump --> CoreRegs["Register Extraction"]
```

**Loader Function Signatures**

| Loader | Function | Input | Output |
|--------|----------|-------|--------|
| ELF | `Elf.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| Raw | `Raw.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| Manual | `Manual.make_mapped_mem` | `filepath`, `entrypoint` | `Mapped_mem.t` |
| ELF Coredump | `Elf_coredump.make_coredump_mapped_mem` | `filepath` | `Mapped_mem.t` |

Sources: [ocaml/src/loaders/elf.ml:48-223](), [ocaml/src/loaders/raw.ml:26-45](), [ocaml/src/loaders/manual.ml:41-47](), [ocaml/src/loaders/elf_coredump.ml:28-99]()

### ELF Loader Implementation Detail

The ELF loader performs comprehensive processing including relocation handling and import table management:

```mermaid
graph TD
    ElfProcessing["ELF Processing Pipeline"]
    ElfProcessing --> ParseHeader["Parse ELF Header"]
    ElfProcessing --> ParseSections["Parse Program Headers"]
    ElfProcessing --> CreateSections["sections_from_ph"]
    ElfProcessing --> HandleRelocs["Process Relocations"]
    ElfProcessing --> BuildImports["Build Import Table"]
    
    HandleRelocs --> RelTypes["Relocation Type Dispatch"]
    RelTypes --> X86Relocs["X86: R_386_*, R_X86_64_*"]
    RelTypes --> ARMRelocs["ARM: R_ARM_*, R_AARCH64_*"]
    RelTypes --> PPCRelocs["PowerPC: R_PPC_*, R_PPC64_*"]
    
    BuildImports --> ImportTbl["Config.import_tbl"]
    BuildImports --> ImportTblRev["Config.import_tbl_rev"]
    BuildImports --> ChooseAddress["choose_address_for_import"]
    BuildImports --> PatchElf["patch_elf"]
```

**ELF Relocation Handling**

| Relocation Type | Handler Function | Purpose |
|-----------------|------------------|---------|
| `*_JUMP_SLOT` | `reloc_jump_slot` | PLT entry relocation |
| `*_GLOB_DAT` | `reloc_glob_dat` | Global data relocation |
| `*_RELATIVE` | `reloc_relative` | Base address relative |
| `*_COPY` | `reloc_copy` | Copy relocation (ignored) |

Sources: [ocaml/src/loaders/elf.ml:120-194](), [ocaml/src/loaders/elf_core.ml:708-824]()

## Data Flow Overview

The data management system orchestrates the flow from binary files to analysis-ready data structures through a well-defined pipeline:

```mermaid
graph TD
    BinaryFile["Binary File"]
    BinaryFile --> LoaderSelect["Loader Selection"]
    LoaderSelect --> ConfigFormat["Config.format"]
    
    ConfigFormat --> ELF["ELF/ELFOBJ"]
    ConfigFormat --> RAW["RAW"]
    ConfigFormat --> MANUAL["MANUAL"]
    
    ELF --> ElfMappedMem["Elf.make_mapped_mem"]
    RAW --> RawMappedMem["Raw.make_mapped_mem"]
    MANUAL --> ManualMappedMem["Manual.make_mapped_mem"]
    
    ElfMappedMem --> MappedMemT["Mapped_mem.t"]
    RawMappedMem --> MappedMemT
    ManualMappedMem --> MappedMemT
    
    MappedMemT --> CurrentMapping["current_mapping ref"]
    CurrentMapping --> MemoryRead["Memory Read Operations"]
    MemoryRead --> FindSection["find_section"]
    FindSection --> ReadByte["read byte"]
    ReadByte --> WordCreation["Data.Word.of_int"]
    
    WordCreation --> Analysis["Analysis Engine"]
```

**Data Transformation Pipeline**

| Stage | Input | Output | Key Functions |
|-------|-------|--------|---------------|
| File Mapping | File path | `array_t` | `map_file` |
| Format Parsing | `array_t` | Structured data | `to_elf`, format-specific |
| Section Creation | Structured data | `section_t list` | `sections_from_ph` |
| Memory Mapping | Sections + entry point | `Mapped_mem.t` | Loader-specific |
| Address Resolution | Virtual address | File offset | `find_section` |
| Data Access | File offset | `Word.t` | `read` |

Sources: [ocaml/src/data-struct/mapped_mem.ml:48-117](), [ocaml/src/loaders/elf.ml:61-101]()

The data management system provides the foundation for all BinCAT analysis operations by ensuring consistent, efficient access to binary data through well-defined abstractions that hide the complexity of different binary formats while preserving the semantic information needed for analysis.

---

# Page: Binary Loaders

# Binary Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/code.mli](ocaml/src/data-struct/code.mli)
- [ocaml/src/data-struct/data.ml](ocaml/src/data-struct/data.ml)
- [ocaml/src/data-struct/data.mli](ocaml/src/data-struct/data.mli)
- [ocaml/src/data-struct/mapped_mem.ml](ocaml/src/data-struct/mapped_mem.ml)
- [ocaml/src/loaders/elf.ml](ocaml/src/loaders/elf.ml)
- [ocaml/src/loaders/elf_core.ml](ocaml/src/loaders/elf_core.ml)
- [ocaml/src/loaders/elf_coredump.ml](ocaml/src/loaders/elf_coredump.ml)
- [ocaml/src/loaders/loader.mli](ocaml/src/loaders/loader.mli)
- [ocaml/src/loaders/manual.ml](ocaml/src/loaders/manual.ml)
- [ocaml/src/loaders/raw.ml](ocaml/src/loaders/raw.ml)

</details>



## Purpose and Scope

Binary loaders in BinCAT are responsible for reading executable files in various formats and creating a unified memory representation for analysis. They parse binary formats, handle relocations, and map file sections into virtual memory addresses that the analysis engine can process.

For information about how loaded binaries are analyzed, see [Core Analysis Engine](#2). For configuration of loader parameters, see [Configuration System](#5).

## Loader Architecture Overview

The binary loader system follows a modular design where different loader implementations create a common `Mapped_mem.t` structure containing memory sections and entry points.

```mermaid
graph TD
    subgraph "Binary Formats"
        ELF["ELF Executables"]
        ELFCore["ELF Coredumps"] 
        Raw["Raw Binary Files"]
        Manual["Manual Sections"]
    end
    
    subgraph "Loader Modules"
        ElfLoader["elf.ml<br/>make_mapped_mem"]
        ElfCoreLoader["elf_coredump.ml<br/>make_coredump_mapped_mem"]
        RawLoader["raw.ml<br/>make_mapped_mem"]
        ManualLoader["manual.ml<br/>make_mapped_mem"]
    end
    
    subgraph "Core Infrastructure"
        ElfCore["elf_core.ml<br/>ELF Parsing"]
        MappedMem["mapped_mem.ml<br/>Memory Mapping"]
        DataTypes["data.ml<br/>Address & Word Types"]
    end
    
    subgraph "Output"
        MappedMemT["Mapped_mem.t<br/>{sections, entrypoint}"]
        SectionT["section_t list<br/>Virtual Memory Layout"]
    end
    
    ELF --> ElfLoader
    ELFCore --> ElfCoreLoader
    Raw --> RawLoader
    Manual --> ManualLoader
    
    ElfLoader --> ElfCore
    ElfCoreLoader --> ElfCore
    ElfLoader --> MappedMem
    ElfCoreLoader --> MappedMem
    RawLoader --> MappedMem
    ManualLoader --> MappedMem
    
    MappedMem --> DataTypes
    
    ElfLoader --> MappedMemT
    ElfCoreLoader --> MappedMemT
    RawLoader --> MappedMemT
    ManualLoader --> MappedMemT
    
    MappedMemT --> SectionT
```

Sources: [ocaml/src/loaders/elf.ml:48-223](), [ocaml/src/loaders/raw.ml:26-45](), [ocaml/src/loaders/manual.ml:41-47](), [ocaml/src/loaders/elf_coredump.ml:28-87]()

## Core Data Structures

### Memory Section Representation

The `section_t` type in `mapped_mem.ml` represents a contiguous region of memory with both virtual and physical addressing:

| Field | Type | Purpose |
|-------|------|---------|
| `mapped_file_name` | `string` | Source file path |
| `mapped_file` | `array_t` | Memory-mapped file data |
| `name` | `string` | Section identifier |
| `virt_addr` | `Data.Address.t` | Virtual start address |
| `virt_addr_end` | `Data.Address.t` | Virtual end address |
| `virt_size` | `Z.t` | Virtual size in bytes |
| `raw_addr` | `Z.t` | File offset start |
| `raw_size` | `Z.t` | File size in bytes |
| `raw_addr_end` | `Z.t` | File offset end |

### Address and Word Types

```mermaid
graph LR
    subgraph "Data Types"
        WordT["Word.t<br/>(Z.t * int)"]
        AddressT["Address.t<br/>(region * Word.t)"]
        Region["region<br/>Global | Heap(id, size)"]
    end
    
    subgraph "Operations"
        WordOps["Word Operations<br/>add, sub, compare<br/>to_string, of_string"]
        AddressOps["Address Operations<br/>add_offset, inc, dec<br/>to_int, global_of_int"]
        RegionOps["Region Management<br/>new_heap_region<br/>size_of_heap_region"]
    end
    
    WordT --> WordOps
    AddressT --> AddressOps
    Region --> RegionOps
    Region --> AddressT
    WordT --> AddressT
```

Sources: [ocaml/src/data-struct/data.ml:20-112](), [ocaml/src/data-struct/data.ml:115-252](), [ocaml/src/data-struct/mapped_mem.ml:26-41]()

## ELF Loader Implementation

The ELF loader handles the most complex binary format with comprehensive parsing and relocation support.

### ELF Processing Pipeline

```mermaid
graph TD
    subgraph "ELF File Input"
        MapFile["map_file(filepath)<br/>Bigarray memory mapping"]
        ParseELF["Elf_core.to_elf<br/>Parse headers & structures"]
    end
    
    subgraph "ELF Structure Parsing"
        Header["e_hdr_t<br/>ELF header parsing"]
        Programs["e_phdr_t list<br/>Program headers"]
        Sections["e_shdr_t list<br/>Section headers"] 
        Symbols["e_sym_t list<br/>Symbol table"]
        Relocs["e_rel_t/e_rela_t list<br/>Relocations"]
    end
    
    subgraph "Memory Layout Creation"
        PHSections["sections_from_ph<br/>PT_LOAD → section_t"]
        BaseAddr["base_address_from_sections<br/>Compute base address"]
        ExtAddr["reloc_external_addr<br/>External symbol addressing"]
    end
    
    subgraph "Relocation Processing"
        RelocFunc["get_reloc_func<br/>Architecture-specific handlers"]
        PatchELF["patch_elf<br/>Apply relocations"]
        ImportTbl["Config.import_tbl<br/>External symbol table"]
    end
    
    MapFile --> ParseELF
    ParseELF --> Header
    ParseELF --> Programs
    ParseELF --> Sections
    ParseELF --> Symbols
    ParseELF --> Relocs
    
    Programs --> PHSections
    PHSections --> BaseAddr
    Symbols --> ExtAddr
    
    Relocs --> RelocFunc
    RelocFunc --> PatchELF
    PatchELF --> ImportTbl
```

Sources: [ocaml/src/loaders/elf.ml:48-102](), [ocaml/src/loaders/elf.ml:169-206](), [ocaml/src/loaders/elf_core.ml:335-356]()

### Relocation Handling

The ELF loader supports architecture-specific relocations for multiple instruction sets:

| Architecture | Relocation Types | Handler Functions |
|--------------|------------------|-------------------|
| x86/x86_64 | `R_386_JUMP_SLOT`, `R_X86_64_RELATIVE` | `reloc_jump_slot`, `reloc_relative` |
| ARM/AArch64 | `R_ARM_GLOB_DAT`, `R_AARCH64_COPY` | `reloc_glob_dat`, `reloc_copy` |
| PowerPC | `R_PPC_JMP_SLOT`, `R_PPC64_ADDR64` | `reloc_jump_slot`, `reloc_obj_rel` |

Sources: [ocaml/src/loaders/elf.ml:169-194](), [ocaml/src/loaders/elf_core.ml:681-823]()

## Raw and Manual Loaders

### Raw Binary Loader

The raw loader provides the simplest loading mechanism for unstructured binary files:

```mermaid
graph LR
    RawFile["Raw Binary File"] --> MapFile["map_file(filepath)"]
    MapFile --> SingleSection["Single section_t<br/>virt_addr: 0x0<br/>size: file_size"]
    SingleSection --> MappedMem["Mapped_mem.t"]
```

Sources: [ocaml/src/loaders/raw.ml:26-45]()

### Manual Section Loader

The manual loader uses configuration-defined sections for custom memory layouts:

```mermaid
graph TD
    ConfigSections["Config.sections<br/>(virt_addr, virt_size, raw_addr, raw_size, name)"] 
    --> SectionList["section_from_config_entry<br/>Convert to section_t list"]
    --> MappedMem["Mapped_mem.t<br/>{sections, entrypoint}"]
```

Sources: [ocaml/src/loaders/manual.ml:26-47](), [ocaml/src/loaders/manual.ml:41-47]()

## Memory Access Interface

The mapped memory system provides a unified interface for reading binary data regardless of the original format:

### Memory Reading Operations

```mermaid
graph TD
    subgraph "Memory Access API"
        Read["read(mapped_mem, vaddr)<br/>→ Data.Word.t"]
        FindSection["find_section(sections, vaddr)<br/>→ section_t"]
        StringFromAddr["string_from_addr(mapped_mem, vaddr, len)<br/>→ string option"]
    end
    
    subgraph "Address Resolution"
        VirtAddr["Virtual Address<br/>Data.Address.t"]
        SectionLookup["Section Lookup<br/>is_in_section checks"]
        PhysOffset["Physical Offset<br/>raw_addr + offset"]
    end
    
    subgraph "File Access"
        BigarrayGet["Bigarray.Array1.get<br/>Read from mapped file"]
        BoundsCheck["Bounds Checking<br/>raw_addr_end limits"]
    end
    
    Read --> FindSection
    FindSection --> SectionLookup
    SectionLookup --> PhysOffset
    PhysOffset --> BoundsCheck
    BoundsCheck --> BigarrayGet
    
    VirtAddr --> SectionLookup
```

Sources: [ocaml/src/data-struct/mapped_mem.ml:67-93](), [ocaml/src/data-struct/mapped_mem.ml:96-117]()

## Loader Selection and Usage

Binary loaders are selected based on the `Config.format` setting and create the memory mapping used throughout the analysis process:

| Format | Loader Module | Use Case |
|--------|---------------|----------|
| `Config.ELF` | `elf.ml` | Standard ELF executables and shared libraries |
| `Config.ELFOBJ` | `elf.ml` | ELF object files |
| `Config.RAW` | `raw.ml` | Firmware and unstructured binaries |
| Manual sections | `manual.ml` | Custom memory layouts via configuration |

The resulting `Mapped_mem.t` structure becomes the foundation for all subsequent binary analysis operations, providing the memory abstraction that analysis domains operate on.

Sources: [ocaml/src/loaders/elf.ml:99-101](), [ocaml/src/loaders/loader.mli:23-26]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/code.mli](ocaml/src/data-struct/code.mli)
- [ocaml/src/data-struct/data.ml](ocaml/src/data-struct/data.ml)
- [ocaml/src/data-struct/data.mli](ocaml/src/data-struct/data.mli)
- [ocaml/src/domains/pointer.ml](ocaml/src/domains/pointer.ml)
- [ocaml/src/domains/vector.ml](ocaml/src/domains/vector.ml)

</details>



This page covers the core data structures used throughout BinCAT for representing program values, memory addresses, and code during static analysis. These data structures form the foundation for abstract interpretation and support multi-architecture binary analysis.

For information about binary format loading and memory mapping, see [Binary Loaders](#6.1). For details on the abstract interpretation domains that use these structures, see [Abstract Domains](#2.1).

## Core Data Types

BinCAT uses several fundamental data structures to represent different aspects of program state and memory during analysis.

### Word Module

The `Word` module provides fixed-width integer representation with explicit size tracking.

```mermaid
graph TD
    Word["Word.t<br/>(Z.t * int)"] --> ZInt["Z.t<br/>Arbitrary precision integer"]
    Word --> Size["int<br/>Size in bits"]
    
    Word --> Operations["Word Operations"]
    Operations --> Arithmetic["add/sub<br/>binary/unary"]
    Operations --> Conversion["to_int/of_int<br/>to_string/of_string"]
    Operations --> Manipulation["truncate<br/>size_extension<br/>to_bytes"]
```

**Word Structure and Operations**

The `Word` type is defined as a tuple `(Z.t * int)` where the first component holds the actual value and the second tracks the bit width [ocaml/src/data-struct/data.ml:22](). Key operations include:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `of_int` | Create word from integer and size | [ocaml/src/data-struct/data.ml:53]() |
| `to_int` | Extract integer value | [ocaml/src/data-struct/data.ml:55]() |
| `truncate` | Reduce to lower n bits | [ocaml/src/data-struct/data.ml:77-82]() |
| `size_extension` | Extend bit width | [ocaml/src/data-struct/data.ml:68-71]() |
| `to_bytes` | Split into byte-sized words | [ocaml/src/data-struct/data.ml:102-111]() |

Sources: [ocaml/src/data-struct/data.ml:20-112](), [ocaml/src/data-struct/data.mli:20-69]()

### Address Module

The `Address` module represents memory addresses with region information to distinguish between different memory areas.

```mermaid
graph TD
    Address["Address.t<br/>(region * Word.t)"] --> Region["region"]
    Address --> Offset["Word.t<br/>Offset within region"]
    
    Region --> Global["Global<br/>Code/static data"]
    Region --> Heap["Heap (id, size)<br/>Dynamic allocation"]
    
    Address --> AddressOps["Address Operations"]
    AddressOps --> Arithmetic2["add_offset/sub<br/>inc/dec"]
    AddressOps --> Conversion2["to_word/of_word<br/>to_string/of_string"]
    AddressOps --> Regions["new_heap_region<br/>region_from_config"]
```

**Address Regions and Memory Model**

Addresses consist of a region identifier and word offset [ocaml/src/data-struct/data.ml:129](). The region system prevents invalid operations across memory boundaries:

- **Global region**: Contains code and static data [ocaml/src/data-struct/data.ml:125]()
- **Heap regions**: Dynamically allocated memory blocks with unique IDs and size tracking [ocaml/src/data-struct/data.ml:126]()

Key address operations include region-aware arithmetic and validation:

```ocaml
(* Address arithmetic respects region boundaries *)
let binary op (r1, w1) (r2, w2): t =
  let r' = match r1, r2 with
    | Global, r | r, Global -> r
    | r1, r2 -> if equal_region r1 r2 then r1 
                else raise (Exceptions.Error "Invalid binary operation...")
```

Sources: [ocaml/src/data-struct/data.ml:115-252](), [ocaml/src/data-struct/data.mli:72-176]()

## Abstract Value Domains

### Vector Domain

The `Vector` domain provides bit-level representation for abstract interpretation, supporting precise bit-wise operations and taint tracking.

```mermaid
graph LR
    VectorT["Vector.t<br/>V.t array"] --> BitArray["Bit Array<br/>Big-endian order"]
    BitArray --> MSB["v[0]<br/>Most significant bit"]
    BitArray --> LSB["v[n-1]<br/>Least significant bit"]
    
    VectorT --> VectorOps["Vector Operations"]
    VectorOps --> Bitwise["Bitwise<br/>logand/logor/xor/lognot"]
    VectorOps --> Arithmetic3["Arithmetic<br/>add/sub/mul/div"]
    VectorOps --> Shifts["Shifts<br/>shl/shr/rotate"]
    VectorOps --> Extract["Extraction<br/>extract/combine/concat"]
```

**Vector Implementation Details**

Vectors are implemented as arrays where `v[0]` is the most significant bit and `v[Array.length v - 1]` is the least significant bit [ocaml/src/domains/vector.ml:260](). This representation supports:

- **Arithmetic operations**: Add/subtract with carry/borrow tracking [ocaml/src/domains/vector.ml:372-396]()
- **Bitwise operations**: Element-wise logical operations [ocaml/src/domains/vector.ml:468-488]()
- **Shift operations**: Left/right shifts with proper bit ordering [ocaml/src/domains/vector.ml:535-595]()
- **Extraction/combination**: Bit-range operations for register handling [ocaml/src/domains/vector.ml:909-941]()

**Taint Integration**

Vectors integrate with the taint system through the underlying value domain `V` [ocaml/src/domains/vector.ml:27-155]():

```ocaml
(* Vector operations preserve taint information *)
let span_taint v t = Array.map (V.update_taint t) v
let get_minimal_taint v = 
  Array.fold_left (fun acc v -> Taint.min acc (V.get_taint v)) Taint.U v
```

Sources: [ocaml/src/domains/vector.ml:1-962]()

### Pointer Domain

The `Pointer` domain combines region information with vector offsets to represent abstract pointers safely.

```mermaid
graph TD
    PointerT["Pointer.t"] --> BOT2["BOT<br/>Undefined pointer"]
    PointerT --> VAL["Val (region, vector)<br/>Valid pointer"]
    PointerT --> TOP2["TOP<br/>Imprecise pointer"]
    
    VAL --> PtrRegion["region<br/>Memory region"]
    VAL --> PtrOffset["Vector.t<br/>Abstract offset"]
    
    PointerT --> PtrOps["Pointer Operations"]
    PtrOps --> RegionCheck["Region checking<br/>join/meet with region compatibility"]
    PtrOps --> OffsetOps["Offset operations<br/>Delegate to Vector domain"]
    PtrOps --> TaintOps["Taint operations<br/>span_taint/get_taint"]
```

**Pointer Region Safety**

Pointer operations enforce region compatibility to prevent invalid memory accesses [ocaml/src/domains/pointer.ml:86-91]():

```ocaml
(* Join operation respects region boundaries *)
| Val (r1, o1), Val (r2, o2) ->
   match r1, r2 with
   | A.Global, r | r, A.Global -> Val (r, V.join o1 o2)
   | r1, r2 -> if r1 = r2 then Val (r1, V.join o1 o2) else BOT
```

Sources: [ocaml/src/domains/pointer.ml:1-273]()

## Code Representation

The `Code` module represents executable binary code with address mapping information.

```mermaid
graph LR
    CodeT["Code.t"] --> ByteSeq["Byte sequence<br/>Raw instruction bytes"]
    CodeT --> RVA["RVA<br/>Virtual address base"]
    CodeT --> EntryPoint["Entry point<br/>Analysis start address"]
    
    CodeT --> CodeOps["Code Operations"]
    CodeOps --> SubSeq["sub<br/>Extract bytes at address"]
    CodeOps --> ToString["to_string<br/>Debug representation"]
```

**Code Structure**

The code representation links raw instruction bytes to their virtual addresses, supporting instruction decoding across different architectures. The `make` constructor requires the byte sequence, relative virtual address (RVA), and entry point [ocaml/src/data-struct/code.mli:22-26]().

Sources: [ocaml/src/data-struct/code.mli:1-36]()

## Data Structure Relationships

The following diagram shows how these data structures interact within BinCAT's analysis engine:

```mermaid
graph TB
    subgraph "Abstract Interpretation Layer"
        Vector["Vector Domain<br/>Bit-level values"]
        Pointer["Pointer Domain<br/>Abstract pointers"]
        UnrelDomain["Unrel Domains<br/>k-set values"]
    end
    
    subgraph "Concrete Data Layer"
        Word["Word Module<br/>Fixed-width integers"]
        Address["Address Module<br/>Memory addresses"]
        Code["Code Module<br/>Instruction bytes"]
    end
    
    subgraph "Configuration Layer"
        ConfigVal["Config.cvalue<br/>Configuration values"]
        ConfigTaint["Config.tvalue<br/>Taint specifications"]
    end
    
    Vector --> Word
    Pointer --> Vector
    Pointer --> Address
    UnrelDomain --> Vector
    
    ConfigVal --> Vector
    ConfigVal --> Pointer
    ConfigTaint --> Vector
    
    Address --> Word
    Code --> Address
    
    Vector -.-> |"to_addresses"| Address
    Word -.-> |"of_word"| Vector
    Address -.-> |"of_addr"| Pointer
```

**Data Flow and Conversions**

Key conversion functions bridge the abstract and concrete representations:

- `Vector.of_word`: Converts concrete words to bit vectors [ocaml/src/domains/vector.ml:726-751]()
- `Vector.to_addresses`: Maps vectors to address sets [ocaml/src/domains/vector.ml:753-754]()
- `Pointer.of_addr`: Creates abstract pointers from concrete addresses [ocaml/src/domains/pointer.ml:161]()
- `Vector.of_config`: Initializes vectors from configuration values [ocaml/src/domains/vector.ml:758-788]()

Sources: [ocaml/src/domains/vector.ml:726-789](), [ocaml/src/domains/pointer.ml:159-195](), [ocaml/src/data-struct/data.ml:20-252]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/conftest.py](test/conftest.py)
- [test/eggloader_powerpc.c](test/eggloader_powerpc.c)
- [test/powerpc.ini.in](test/powerpc.ini.in)
- [test/test_armv7_isn.py](test/test_armv7_isn.py)
- [test/test_armv8_isn.py](test/test_armv8_isn.py)
- [test/test_coverage.py](test/test_coverage.py)
- [test/test_powerpc_isn.py](test/test_powerpc_isn.py)
- [test/util.py](test/util.py)

</details>



The BinCAT Testing Framework provides comprehensive validation of instruction semantics across multiple architectures by comparing BinCAT's abstract interpretation results against real CPU execution. This framework ensures that BinCAT's analysis engine correctly models the behavior of actual processors for each supported instruction set architecture.

For information about configuring BinCAT analyses, see [Configuration System](#5). For details about the core analysis engine being tested, see [Core Analysis Engine](#2).

## Test Architecture Overview

The testing framework employs a multi-layered architecture that coordinates assembly compilation, BinCAT execution, CPU emulation, and result comparison across different processor architectures.

```mermaid
graph TB
    subgraph "Test Discovery & Execution"
        pytest["pytest Framework"]
        conftest["conftest.py<br/>Test Parameterization"]
        coverage["Coverage Levels<br/>Large/Medium/Small/Smoke"]
    end
    
    subgraph "Architecture-Specific Tests"
        test_ppc["test_powerpc_isn.py<br/>PowerPC Instructions"]
        test_arm7["test_armv7_isn.py<br/>ARMv7 Instructions"]
        test_arm8["test_armv8_isn.py<br/>ARMv8 Instructions"]
        test_other["Other ISA Tests<br/>x86/RISC-V"]
    end
    
    subgraph "Test Execution Framework"
        util["util.py<br/>Core Framework"]
        arch_classes["Architecture Classes<br/>ARM/PowerPC/X86/RISCV64"]
        bctest["BCTest Class<br/>Test Coordination"]
        bincat_class["Bincat Class<br/>Analysis Execution"]
    end
    
    subgraph "CPU Emulation"
        eggloader_ppc["eggloader_powerpc.c<br/>Native PowerPC"]
        eggloader_arm["eggloader_armv7.c<br/>Native ARM"]
        qemu["QEMU Emulation<br/>Cross-platform"]
        toolchain["GNU Toolchain<br/>Assembly/Compilation"]
    end
    
    subgraph "BinCAT Integration"
        ini_templates["*.ini.in Templates<br/>Configuration"]
        bincat_core["BinCAT Core<br/>Analysis Engine"]
        cfa_results["CFA Results<br/>Abstract States"]
    end
    
    pytest --> conftest
    conftest --> coverage
    coverage --> test_ppc
    coverage --> test_arm7
    coverage --> test_arm8
    coverage --> test_other
    
    test_ppc --> util
    test_arm7 --> util
    test_arm8 --> util
    test_other --> util
    
    util --> arch_classes
    arch_classes --> bctest
    bctest --> bincat_class
    bctest --> toolchain
    
    toolchain --> eggloader_ppc
    toolchain --> eggloader_arm
    toolchain --> qemu
    
    bincat_class --> ini_templates
    ini_templates --> bincat_core
    bincat_core --> cfa_results
    
    cfa_results --> util
    eggloader_ppc --> util
    qemu --> util
```

**Sources**: [test/util.py:1-576](), [test/conftest.py:1-125](), [test/test_powerpc_isn.py:1-821](), [test/test_armv7_isn.py:1-798]()

## Test Execution Flow

Each test follows a standardized execution flow that assembles code, runs it through both BinCAT and real CPU execution, then compares the results to validate instruction semantics.

```mermaid
graph TD
    start["Test Function<br/>test_*()"]
    asm_gen["Assembly Generation<br/>Template + Parameters"]
    bctest_create["BCTest.make_bc_test()<br/>Test Object Creation"]
    
    subgraph "Parallel Execution"
        bincat_path["BinCAT Path"]
        cpu_path["CPU Emulation Path"]
        
        assemble["Arch.assemble()<br/>GNU Toolchain"]
        ini_create["InitFile Creation<br/>Configuration Template"]
        bincat_run["Bincat.run()<br/>Analysis Execution"]
        cfa_extract["CFA State Extraction<br/>getReg() / getLastNode()"]
        
        cpu_assemble["Assembly Compilation<br/>Same GNU Toolchain"]
        eggloader["EggLoader Execution<br/>Native CPU / QEMU"]
        reg_extract["Register Extraction<br/>CPU State Parsing"]
    end
    
    compare["Result Comparison<br/>arch.compare()"]
    validation["Validation Logic<br/>Value/Top/Taint Checking"]
    report["Test Report<br/>Pass/Fail with Details"]
    
    start --> asm_gen
    asm_gen --> bctest_create
    bctest_create --> bincat_path
    bctest_create --> cpu_path
    
    bincat_path --> assemble
    assemble --> ini_create
    ini_create --> bincat_run
    bincat_run --> cfa_extract
    
    cpu_path --> cpu_assemble
    cpu_assemble --> eggloader
    eggloader --> reg_extract
    
    cfa_extract --> compare
    reg_extract --> compare
    compare --> validation
    validation --> report
```

**Sources**: [test/util.py:269-325](), [test/util.py:183-232](), [test/util.py:119-143]()

## Architecture Support Matrix

The testing framework supports multiple processor architectures through dedicated classes that handle architecture-specific assembly, execution, and result interpretation.

| Architecture | Test Class | Assembler | CPU Emulation | Flags Extracted |
|-------------|------------|-----------|---------------|------------------|
| **x86** | `X86` | `nasm` | `eggloader_x86` | `cf, pf, af, zf, sf, df, of` |
| **x64** | `X64` | `nasm` | `eggloader_x64` | `cf, pf, af, zf, sf, df, of` |
| **ARMv7** | `ARM` | `arm-linux-gnueabi-as` | `qemu-arm + eggloader_armv7` | `n, z, c, v` |
| **ARMv7 Thumb** | `Thumb` | `arm-linux-gnueabi-as` | `qemu-arm + eggloader_armv7thumb` | `n, z, c, v` |
| **ARMv8** | `AARCH64` | `aarch64-linux-gnu-as` | `qemu-aarch64 + eggloader_armv8` | `n, z, c, v` |
| **PowerPC** | `PowerPC` | `powerpc-linux-gnu-as` | `qemu-ppc + eggloader_powerpc` | `so, ov, ca, tbc` |
| **PowerPC64** | `PowerPC64` | `powerpc64-linux-gnu-as` | `qemu-ppc64 + eggloader_powerpc64` | `so, ov, ca, tbc` |
| **RISC-V 64** | `RISCV64` | `riscv64-linux-gnu-as` | `qemu-riscv64 + eggloader_riscv64` | None |

**Sources**: [test/util.py:359-435](), [test/util.py:444-502](), [test/util.py:510-553](), [test/util.py:562-576]()

## Test Parameterization System

The framework uses pytest parameterization with configurable coverage levels to control test thoroughness and execution time.

```mermaid
graph LR
    subgraph "Coverage Levels"
        smoke["Smoke Tests<br/>hash_single=True<br/>CI/Fast Validation"]
        small["Small Coverage<br/>Minimal Value Sets<br/>Quick Development"]
        medium["Medium Coverage<br/>Representative Values<br/>Default Level"]
        large["Large Coverage<br/>Comprehensive Values<br/>Full Validation"]
    end
    
    subgraph "Test Value Generation"
        conftest_meta["TestValues_Meta<br/>Dynamic Parameterization"]
        value_sets["Value Categories<br/>op8/op16/op32/op64<br/>shifts/flags/immediates"]
        hash_selection["Hash-based Selection<br/>Deterministic Subsets"]
    end
    
    subgraph "Architecture-Specific Values"
        arm_values["ARMv7/ARMv8 Values<br/>armv7op/armv8shift<br/>bitmasks/offsets"]
        x86_values["x86 Values<br/>carry operations<br/>flag combinations"]
        ppc_values["PowerPC Values<br/>register ranges<br/>condition codes"]
    end
    
    smoke --> conftest_meta
    small --> conftest_meta
    medium --> conftest_meta
    large --> conftest_meta
    
    conftest_meta --> value_sets
    value_sets --> hash_selection
    
    value_sets --> arm_values
    value_sets --> x86_values
    value_sets --> ppc_values
```

**Sources**: [test/conftest.py:25-125](), [test/conftest.py:59-91](), [test/conftest.py:113-124]()

## CPU Emulation Infrastructure

The framework employs native CPU emulation programs that execute the same assembly code as BinCAT to provide ground truth for comparison.

### EggLoader Architecture

```mermaid
graph TB
    subgraph "EggLoader Components"
        source_asm["Assembly Source<br/>Test Instructions"]
        compilation["GNU Toolchain<br/>Architecture-specific"]
        binary_code["Binary Opcodes<br/>Raw Machine Code"]
        
        eggloader["EggLoader Program<br/>eggloader_*.c"]
        mmap_exec["Memory Mapping<br/>PROT_EXEC regions"]
        context_save["Register Context<br/>Save/Restore"]
        execution["Native Execution<br/>Direct CPU"]
        
        result_extract["Result Extraction<br/>Register Dump"]
        flag_parsing["Flag Interpretation<br/>Architecture-specific"]
    end
    
    subgraph "PowerPC Example"
        ppc_backup["Backup Zone<br/>0x1000 fixed address"]
        ppc_inline_asm["Inline Assembly<br/>stm/lmw instructions"]
        ppc_special_regs["Special Registers<br/>CR/XER/CTR/LR"]
    end
    
    source_asm --> compilation
    compilation --> binary_code
    binary_code --> eggloader
    
    eggloader --> mmap_exec
    mmap_exec --> context_save
    context_save --> execution
    execution --> result_extract
    result_extract --> flag_parsing
    
    eggloader --> ppc_backup
    ppc_backup --> ppc_inline_asm
    ppc_inline_asm --> ppc_special_regs
```

**Sources**: [test/eggloader_powerpc.c:1-117](), [test/util.py:340-349]()

### QEMU Integration

For cross-platform testing, the framework integrates with QEMU user-mode emulation to execute binaries for non-native architectures.

**Sources**: [test/util.py:452](), [test/util.py:494](), [test/util.py:520](), [test/util.py:572]()

## Test Categories and Coverage

The testing framework organizes tests into functional categories that systematically validate different aspects of instruction behavior.

### PowerPC Instruction Categories

```mermaid
graph LR
    subgraph "Arithmetic Operations"
        basic_arith["Basic Arithmetic<br/>add/sub/addc/subfc<br/>with/without flags"]
        mul_div["Multiplication/Division<br/>mulhw/divw variants<br/>overflow handling"]
        immediate["Immediate Operations<br/>addi/addis/mulli<br/>sign extension"]
    end
    
    subgraph "Logical Operations"
        bitwise["Bitwise Logic<br/>and/or/xor/andc<br/>flag setting variants"]
        shifts["Shift Operations<br/>slw/srw/sraw<br/>immediate/register"]
        rotate["Rotate Operations<br/>rlwimi/rlwinm/rlwnm<br/>mask generation"]
    end
    
    subgraph "Control Flow"
        branches["Branch Instructions<br/>b/bl/bc variants<br/>condition codes"]
        compare["Compare Operations<br/>cmp/cmpl/cmpi<br/>condition register"]
        special["Special Registers<br/>mtspr/mfspr<br/>CR/XER operations"]
    end
    
    subgraph "Memory Operations"
        load_store["Load/Store<br/>lbz/lhz/lwz variants<br/>update forms"]
        string_ops["String Operations<br/>lswi/stswi<br/>multiple registers"]
        indexed["Indexed Operations<br/>lbzx/stwx<br/>base+index addressing"]
    end
```

**Sources**: [test/test_powerpc_isn.py:49-220](), [test/test_powerpc_isn.py:229-316](), [test/test_powerpc_isn.py:375-533](), [test/test_powerpc_isn.py:543-725]()

### ARM Instruction Categories

The ARM tests cover both ARMv7 and ARMv8 instruction sets with comprehensive data processing, memory, and control flow validation.

**Sources**: [test/test_armv7_isn.py:49-333](), [test/test_armv7_isn.py:405-785](), [test/test_armv8_isn.py:10-236]()

### Test Validation Logic

The comparison logic validates multiple aspects of instruction execution:

1. **Register Values**: Primary computation results
2. **Flag States**: Condition code updates
3. **Top Values**: Abstract interpretation precision 
4. **Taint Propagation**: Information flow tracking

**Sources**: [test/util.py:283-325](), [test/util.py:145-156]()

## Configuration Template System

Each architecture uses INI configuration templates that define the analysis environment, memory layout, and initial register states.

### PowerPC Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Sections"
        analyzer["[analyzer]<br/>unroll/loglevel<br/>analysis_ep/cut"]
        program["[program]<br/>mode/call_conv<br/>architecture/format"]  
        arch_specific["[powerpc]<br/>endianness<br/>processor_version"]
        state["[state]<br/>register initialization<br/>memory mapping"]
    end
    
    subgraph "Dynamic Content"
        templates["Template Variables<br/>{filepath}/{code_length}"]
        regmem["Register/Memory<br/>{regmem} substitution"]
        overrides["Analysis Overrides<br/>{overrides} section"]
    end
    
    analyzer --> templates
    program --> templates
    arch_specific --> templates
    state --> regmem
    state --> overrides
```

**Sources**: [test/powerpc.ini.in:1-94](), [test/util.py:61-117]()

The testing framework provides comprehensive validation of BinCAT's instruction semantics across multiple architectures, ensuring reliable binary analysis through systematic comparison with real CPU execution behavior.

---

# Page: ISA Validation Tests

# ISA Validation Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/eggloader_powerpc.c](test/eggloader_powerpc.c)
- [test/powerpc.ini.in](test/powerpc.ini.in)
- [test/test_armv7_isn.py](test/test_armv7_isn.py)
- [test/test_coverage.py](test/test_coverage.py)
- [test/test_powerpc_isn.py](test/test_powerpc_isn.py)
- [test/test_x64_isn.py](test/test_x64_isn.py)
- [test/test_x86_isn.py](test/test_x86_isn.py)
- [test/test_x86_stubs.py](test/test_x86_stubs.py)
- [test/util.py](test/util.py)

</details>



## Purpose and Scope

The ISA (Instruction Set Architecture) Validation Tests form a comprehensive testing framework that validates BinCAT's instruction decoding and analysis capabilities against real CPU execution. These tests ensure that BinCAT's abstract interpretation of machine instructions produces results that match actual processor behavior across multiple architectures.

The validation tests compare BinCAT's static analysis results with dynamic execution on real (or emulated) hardware, providing confidence that the analysis engine correctly models processor semantics. For information about the underlying abstract domains used in analysis, see [Abstract Domains](#2.1). For details about the core analysis engine, see [Core Analysis Engine](#2).

## Test Architecture Overview

The ISA validation framework follows a dual-execution model where the same assembly code is processed through both BinCAT's analysis engine and real CPU execution, with results compared for correctness.

```mermaid
graph TD
    subgraph "Test Input"
        ASM["Assembly Code<br/>Parametrized Tests"]
    end
    
    subgraph "BinCAT Path"
        Assemble1["Cross Assembler<br/>GNU Toolchain"]
        Binary1["Binary Opcodes"]
        BinCatAnalysis["BinCAT Analysis<br/>bctest.run()"]
        BinCatResults["Abstract States<br/>Register Values"]
    end
    
    subgraph "CPU Path"
        Assemble2["Cross Assembler<br/>GNU Toolchain"] 
        Binary2["Binary Opcodes"]
        EggLoader["EggLoader<br/>CPU Execution"]
        QemuExec["QEMU Emulation<br/>Real CPU Semantics"]
        CPUResults["Concrete States<br/>Register Values"]
    end
    
    subgraph "Validation"
        Compare["compare() Function<br/>State Comparison"]
        Result["Test Pass/Fail<br/>Detailed Diff Output"]
    end
    
    ASM --> Assemble1
    ASM --> Assemble2
    Assemble1 --> Binary1
    Assemble2 --> Binary2
    Binary1 --> BinCatAnalysis
    Binary2 --> EggLoader
    EggLoader --> QemuExec
    BinCatAnalysis --> BinCatResults
    QemuExec --> CPUResults
    BinCatResults --> Compare
    CPUResults --> Compare
    Compare --> Result
```

**Sources:** [test/util.py:327-349](), [test/util.py:269-325]()

## Architecture Support Matrix

BinCAT's ISA validation covers multiple processor architectures through dedicated test suites and execution environments:

| Architecture | Test Class | Assembler | Emulator | EggLoader |
|--------------|------------|-----------|----------|-----------|
| x86 | `X86` | `nasm` | Native | `eggloader_x86` |
| x64 | `X64` | `nasm` | Native | `eggloader_x64` |
| ARMv7 | `ARM` | `arm-linux-gnueabi-as` | `qemu-arm` | `eggloader_armv7` |
| ARMv7 Thumb | `Thumb` | `arm-linux-gnueabi-as` | `qemu-arm` | `eggloader_armv7thumb` |
| ARMv8 | `AARCH64` | `aarch64-linux-gnu-as` | `qemu-aarch64` | `eggloader_armv8` |
| PowerPC | `PowerPC` | `powerpc-linux-gnu-as` | `qemu-ppc` | `eggloader_powerpc` |
| PowerPC64 | `PowerPC64` | `powerpc64-linux-gnu-as` | `qemu-ppc64` | `eggloader_powerpc64` |
| RISC-V 64 | `RISCV64` | `riscv64-linux-gnu-as` | `qemu-riscv64` | `eggloader_riscv64` |

**Sources:** [test/util.py:359-575]()

## Test Infrastructure Components

### Base Architecture Class

The `Arch` base class in [test/util.py:158-350]() provides the foundational testing infrastructure:

```mermaid
graph TD
    subgraph "Arch Base Class"
        ALL_REGS["ALL_REGS[]<br/>Register Names"]
        QEMU["QEMU[]<br/>Emulator Command"]
        assemble["assemble()<br/>Code Assembly"]
        cpu_run["cpu_run()<br/>Hardware Execution"]
        compare["compare()<br/>Result Validation"]
        extract_flags["extract_flags()<br/>Flag Extraction"]
    end
    
    subgraph "Architecture Implementations"
        X86Class["X86<br/>NASM Assembly"]
        ARMClass["ARM<br/>GNU AS Assembly"]
        PPCClass["PowerPC<br/>GNU AS Assembly"]
        RISCVClass["RISCV64<br/>GNU AS Assembly"]
    end
    
    subgraph "Test Execution Flow"
        BCTest["BCTest<br/>BinCAT Test Wrapper"]
        Bincat["Bincat<br/>Analysis Execution"]
        InitFile["InitFile<br/>Configuration Template"]
    end
    
    ALL_REGS --> extract_flags
    assemble --> cpu_run
    cpu_run --> compare
    compare --> BCTest
    
    X86Class -.-> ALL_REGS
    ARMClass -.-> ALL_REGS  
    PPCClass -.-> ALL_REGS
    RISCVClass -.-> ALL_REGS
    
    BCTest --> Bincat
    BCTest --> InitFile
```

**Sources:** [test/util.py:158-191](), [test/util.py:119-143](), [test/util.py:42-59]()

### EggLoader Execution Model

The EggLoader system provides a mechanism to execute assembled code on real hardware and capture processor state. The PowerPC implementation demonstrates the pattern:

```mermaid
graph LR
    subgraph "EggLoader Components"
        EggCode["Test Opcodes<br/>Assembled Binary"]
        ReturnCode["Return Sequence<br/>State Capture"]
        BackupZone["Backup Zone<br/>0x1000-0x1008"]
        ScratchStack["Scratch Memory<br/>4KB Stack Space"]
    end
    
    subgraph "Execution Flow"
        SaveState["Save Host State<br/>Registers + Stack"]
        JumpToEgg["Jump to Test Code<br/>(*egg)()"]
        RestoreCapture["Restore + Capture<br/>Test Results"]
        OutputState["printf() Results<br/>Register Dump"]
    end
    
    EggCode --> JumpToEgg
    ReturnCode --> RestoreCapture
    BackupZone --> SaveState
    ScratchStack --> JumpToEgg
    
    SaveState --> JumpToEgg
    JumpToEgg --> RestoreCapture
    RestoreCapture --> OutputState
```

**Sources:** [test/eggloader_powerpc.c:36-117]()

## Test Categories and Coverage

### Instruction Category Organization

ISA validation tests are organized by instruction functional categories to ensure comprehensive coverage:

```mermaid
graph TD
    subgraph "Data Movement"
        MOV["mov, movzx, movsx<br/>Basic Assignment"]
        LOAD["ldr, lwz, lbz<br/>Memory Load Operations"]
        STORE["str, stw, stb<br/>Memory Store Operations"]
    end
    
    subgraph "Arithmetic Operations"
        BASIC_ARITH["add, sub, adc, sbb<br/>Basic Arithmetic"]
        MUL_DIV["mul, div, imul<br/>Multiplication/Division"]
        INC_DEC["inc, dec<br/>Increment/Decrement"]
    end
    
    subgraph "Logic Operations"
        BIT_LOGIC["and, or, xor<br/>Bitwise Operations"]
        SHIFT["shl, shr, sar<br/>Shift Operations"]
        ROTATE["rol, ror, rcl, rcr<br/>Rotate Operations"]
    end
    
    subgraph "Control Flow"
        BRANCHES["b, bl, jmp, call<br/>Unconditional Jumps"]
        COND_BRANCHES["beq, jne, conditional<br/>Conditional Branches"]
        COMPARE["cmp, test<br/>Comparison Operations"]
    end
    
    subgraph "Special Operations"
        FLAGS["msr, mrs, flags<br/>Status Register Access"]
        SPECIAL_REGS["mfspr, mtspr<br/>Special Registers"]
        BLOCK_XFER["ldm, stm, push, pop<br/>Block Transfer"]
    end
```

**Sources:** [test/test_powerpc_isn.py:13-821](), [test/test_armv7_isn.py:42-798](), [test/test_x64_isn.py:16-1164]()

### Parametrized Test Generation

The testing framework uses pytest parameterization to generate comprehensive test coverage across instruction variants and operand combinations:

```mermaid
graph LR
    subgraph "Test Parameters"
        ARITH_OPS["ARITH_OPS<br/>['add', 'sub', 'addc']"]
        OP_VALUES["op32, op16, op8<br/>Value Ranges"]
        FLAG_STATES["Carry States<br/>0x0000, 0x2000"]
        COND_CODES["Condition Codes<br/>['eq', 'ne', 'gt']"]
    end
    
    subgraph "Generated Tests"
        BaseTest["test_arith_op()"]
        FlagTest["test_arith_op_dot()"]
        OverflowTest["test_arith_op_o()"]
        CombinedTest["test_arith_op_o_dot()"]
    end
    
    ARITH_OPS --> BaseTest
    ARITH_OPS --> FlagTest
    OP_VALUES --> BaseTest
    FLAG_STATES --> OverflowTest
    COND_CODES --> CombinedTest
    
    BaseTest --> CombinedTest
    FlagTest --> CombinedTest
    OverflowTest --> CombinedTest
```

**Sources:** [test/test_powerpc_isn.py:49-97](), [test/test_armv7_isn.py:49-57]()

## State Comparison and Validation

### Register State Validation

The comparison engine validates that BinCAT's abstract analysis produces states consistent with concrete CPU execution:

```mermaid
graph TD
    subgraph "BinCAT Analysis Results"
        AbstractValue["value<br/>Concrete Value"]
        AbstractTop["vtop<br/>Unknown Bits Mask"]
        TaintValue["taint<br/>Taint Information"]
        TaintTop["ttop<br/>Taint Top Mask"]
    end
    
    subgraph "CPU Execution Results"
        ConcreteValue["Register Value<br/>Hardware Result"]
        ConcreteFlags["Flag Register<br/>Condition Codes"]
    end
    
    subgraph "Validation Logic"
        MaskComparison["Masked Comparison<br/>(cpu & ~vtop) == (value & ~vtop)"]
        TopValidation["Top Validation<br/>vtop & ~allow_top == 0"]
        TaintCheck["Taint Validation<br/>Expected vs Actual"]
    end
    
    subgraph "Test Results"
        Pass["Test Pass<br/>States Match"]
        Fail["Test Fail<br/>Detailed Diff"]
    end
    
    AbstractValue --> MaskComparison
    AbstractTop --> MaskComparison
    ConcreteValue --> MaskComparison
    AbstractTop --> TopValidation
    TaintValue --> TaintCheck
    
    MaskComparison --> Pass
    TopValidation --> Pass
    TaintCheck --> Pass
    MaskComparison --> Fail
    TopValidation --> Fail
    TaintCheck --> Fail
```

**Sources:** [test/util.py:285-312](), [test/util.py:313-325]()

### Bitfield and Flag Handling

The validation framework handles processor flags and bitfield registers through mask-based comparison:

```mermaid
graph LR
    subgraph "Register Specification"
        RegSpec["'cr:29-31'<br/>Condition Register Bits 29-31"]
        RegName["Register Name<br/>'cr'"]
        BitField["Bit Range<br/>['29', '31']"]
    end
    
    subgraph "Mask Generation"
        BitRange["Bit Range Parsing<br/>start=29, stop=31"]
        MaskCalc["Mask Calculation<br/>mask |= (1 << bit)"]
        FinalMask["Final Mask<br/>0xe0000000"]
    end
    
    subgraph "Comparison"
        MaskedCPU["cpu_value & mask"]
        MaskedBinCAT["bincat_value & mask"]
        Result["Masked Comparison<br/>Values Match"]
    end
    
    RegSpec --> RegName
    RegSpec --> BitField
    BitField --> BitRange
    BitRange --> MaskCalc
    MaskCalc --> FinalMask
    
    FinalMask --> MaskedCPU
    FinalMask --> MaskedBinCAT
    MaskedCPU --> Result
    MaskedBinCAT --> Result
```

**Sources:** [test/util.py:233-246](), [test/util.py:286-300]()

## Configuration and Test Setup

### Configuration Templates

Each architecture uses INI configuration templates that specify analysis parameters and initial processor state:

```mermaid
graph TD
    subgraph "Configuration Sections"
        AnalyzerSection["[analyzer]<br/>Analysis Parameters"]
        ProgramSection["[program]<br/>Binary Format"]
        ArchSection["[powerpc]<br/>Architecture Settings"]
        StateSection["[state]<br/>Initial Register State"]
        OverrideSection["[override]<br/>Memory Overrides"]
    end
    
    subgraph "Template Variables"
        FilePath["{filepath}<br/>Binary File Path"]
        CodeLength["{code_length}<br/>Binary Size"]
        RegMem["{regmem}<br/>Register/Memory Init"]
        Overrides["{overrides}<br/>Address Overrides"]
    end
    
    subgraph "Runtime Substitution"
        InitFile["InitFile Class<br/>Template Processing"]
        TestSetup["Test-Specific Values<br/>Dynamic Configuration"]
        FinalConfig["Final INI File<br/>BinCAT Analysis"]
    end
    
    AnalyzerSection --> InitFile
    ProgramSection --> InitFile
    ArchSection --> InitFile
    StateSection --> InitFile
    OverrideSection --> InitFile
    
    FilePath --> TestSetup
    CodeLength --> TestSetup
    RegMem --> TestSetup
    Overrides --> TestSetup
    
    InitFile --> FinalConfig
    TestSetup --> FinalConfig
```

**Sources:** [test/powerpc.ini.in:1-94](), [test/util.py:61-117]()

### Test Execution Pipeline

The complete test execution pipeline integrates assembly, analysis, and validation:

```mermaid
graph TD
    subgraph "Test Definition"
        TestFunction["test_arith_add()<br/>Parametrized Test"]
        AssemblyCode["Assembly Template<br/>Instruction Sequence"]
        ExpectedRegs["Expected Registers<br/>['r3', 'r4', 'r5']"]
    end
    
    subgraph "Assembly Phase"
        CrossAssembler["GNU Toolchain<br/>powerpc-linux-gnu-as"]
        BinaryOutput["Binary Opcodes<br/>Machine Code"]
        Listing["Disassembly Listing<br/>Verification"]
    end
    
    subgraph "Dual Execution"
        BinCATPath["BinCAT Analysis<br/>Abstract Interpretation"]
        CPUPath["QEMU + EggLoader<br/>Concrete Execution"]
    end
    
    subgraph "Result Processing"
        StateExtraction["Register Extraction<br/>getReg() Function"]
        FlagExtraction["Flag Processing<br/>extract_flags()"]
        Comparison["State Comparison<br/>compare() Method"]
    end
    
    subgraph "Test Output"
        PassResult["Test Pass<br/>States Match"]
        FailResult["Test Fail<br/>Detailed Diff + Listing"]
    end
    
    TestFunction --> AssemblyCode
    AssemblyCode --> CrossAssembler
    CrossAssembler --> BinaryOutput
    BinaryOutput --> Listing
    
    BinaryOutput --> BinCATPath
    BinaryOutput --> CPUPath
    
    BinCATPath --> StateExtraction
    CPUPath --> StateExtraction
    StateExtraction --> FlagExtraction
    FlagExtraction --> Comparison
    
    Comparison --> PassResult
    Comparison --> FailResult
```

**Sources:** [test/util.py:180-191](), [test/util.py:269-325](), [test/test_powerpc_isn.py:15-28]()

---

# Page: Test Configuration

# Test Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/conftest.py](test/conftest.py)
- [test/eggloader_powerpc.c](test/eggloader_powerpc.c)
- [test/powerpc.ini.in](test/powerpc.ini.in)
- [test/test_armv7_isn.py](test/test_armv7_isn.py)
- [test/test_armv8_isn.py](test/test_armv8_isn.py)
- [test/test_coverage.py](test/test_coverage.py)
- [test/test_powerpc_isn.py](test/test_powerpc_isn.py)
- [test/util.py](test/util.py)

</details>



This page documents BinCAT's test parameterization system, coverage levels, and pytest configuration infrastructure that enables comprehensive validation of instruction semantics across multiple architectures. The test configuration system automatically generates thousands of test cases by parameterizing instruction operands, flags, and architectural features.

For information about the actual instruction validation tests, see [ISA Validation Tests](#7.1). For build system configuration, see [Build System](#8.1).

## Test Parameterization System

BinCAT uses pytest's parameterization features to automatically generate test cases with different operand values, instruction variants, and architectural configurations. The parameterization system is designed to achieve comprehensive coverage while maintaining reasonable test execution times.

### Parameter Value Classes

The test system defines several classes of parameter values with different coverage levels:

```mermaid
graph TB
    subgraph "Parameter Value Classes"
        TestValues[TestValues<br/>Base Class]
        Small[Small<br/>Minimal Values]
        Medium[Medium<br/>Balanced Coverage]  
        Large[Large<br/>Comprehensive]
        Smoke[Smoke<br/>Hash-based Selection]
    end
    
    subgraph "Value Categories"
        OpSizes["op8, op16, op32, op64<br/>Operand Sizes"]
        Shifts["shift, armv7shift, armv8shift<br/>Shift Operations"]
        Masks["armv8bitmasks<br/>Bitmask Patterns"]
        Signed["op16_s, op12_s<br/>Signed Values"]
    end
    
    TestValues --> Small
    TestValues --> Medium
    TestValues --> Large
    TestValues --> Smoke
    
    Small --> OpSizes
    Medium --> OpSizes
    Large --> OpSizes
    Smoke --> OpSizes
    
    Small --> Shifts
    Medium --> Shifts
    Large --> Shifts
    
    Small --> Masks
    Medium --> Masks
    Large --> Masks
```

**Sources: [test/conftest.py:25-106]()**

### Coverage Level Configuration

The coverage levels provide different trade-offs between test thoroughness and execution time:

| Coverage Level | Description | Parameter Selection | Use Case |
|---|---|---|---|
| `Small` | Minimal test values | Boundary cases only | Quick smoke testing |
| `Medium` | Balanced coverage | Key values + boundaries | Default CI testing |
| `Large` | Comprehensive testing | Full value ranges | Thorough validation |
| `Smoke` | Hash-based selection | Single value per test | Fast regression testing |

**Sources: [test/conftest.py:92-103]()**

### Test Value Generation

The parameterization system generates test values for different data types and architectural features:

```mermaid
graph LR
    subgraph "Test Value Generation"
        PyTest["pytest_generate_tests()"]
        Coverage["Coverage Selection"]
        HashSelect["Hash-based Selection"]
        Params["Parameter Arrays"]
    end
    
    subgraph "Value Types"
        Basic["op8, op16, op32<br/>Basic Operands"]
        Signed["op16_s, op12_s<br/>Signed Values"]
        ArchSpec["armv7op, armv8bitmasks<br/>Architecture-specific"]
        Shifts["armv7shift, armv8shift<br/>Shift Amounts"]
    end
    
    PyTest --> Coverage
    Coverage --> HashSelect
    HashSelect --> Params
    
    Params --> Basic
    Params --> Signed
    Params --> ArchSpec
    Params --> Shifts
```

**Sources: [test/conftest.py:113-124]()**

The `pytest_generate_tests()` function automatically parameterizes test functions based on their fixture names and the selected coverage level.

## Test Execution Workflow

The test execution system coordinates between BinCAT analysis and real CPU execution to validate instruction semantics:

```mermaid
graph TD
    subgraph "Test Execution Pipeline"
        TestFunc["Test Function<br/>@pytest.mark.parametrize"]
        BCTest["BCTest.make_bc_test()"]
        Assembly["Cross-assembler<br/>Generate opcodes"]
        BinCATRun["BinCAT Analysis<br/>run_bc_test()"]
        CPUExec["CPU Execution<br/>cpu_run()"]
        Compare["Result Comparison<br/>compare()"]
    end
    
    subgraph "Architecture Classes"
        X86Class["X86<br/>NASM + eggloader_x86"]
        ARMClass["ARM<br/>GCC + QEMU"]
        PPCClass["PowerPC<br/>GCC + QEMU"]
        RISCVClass["RISCV64<br/>GCC + QEMU"]
    end
    
    TestFunc --> BCTest
    BCTest --> Assembly
    Assembly --> BinCATRun
    Assembly --> CPUExec
    BinCATRun --> Compare
    CPUExec --> Compare
    
    X86Class --> Assembly
    ARMClass --> Assembly
    PPCClass --> Assembly
    RISCVClass --> Assembly
```

**Sources: [test/util.py:119-189](), [test/util.py:269-325]()**

### Architecture-Specific Configuration

Each supported architecture has its own test configuration class that handles toolchain integration and result validation:

```mermaid
graph TB
    subgraph "Architecture Test Classes"
        ArchBase["Arch<br/>Base Class"]
        X86["X86<br/>NASM + x86 eggloader"]
        X64["X64<br/>NASM + x64 eggloader"]  
        ARM["ARM<br/>GCC + QEMU ARM"]
        Thumb["Thumb<br/>ARM + Thumb mode"]
        AARCH64["AARCH64<br/>GCC + QEMU AArch64"]
        PowerPC["PowerPC<br/>GCC + QEMU PPC"]
        RISCV64["RISCV64<br/>GCC + QEMU RISC-V"]
    end
    
    subgraph "Toolchain Components"
        Assemblers["Cross-assemblers<br/>AS, NASM"]
        Emulators["CPU Emulators<br/>QEMU variants"]
        EggLoaders["EggLoaders<br/>Native execution"]
    end
    
    ArchBase --> X86
    ArchBase --> X64
    ArchBase --> ARM
    ArchBase --> AARCH64
    ArchBase --> PowerPC
    ArchBase --> RISCV64
    
    ARM --> Thumb
    
    X86 --> EggLoaders
    X64 --> EggLoaders
    ARM --> Emulators
    AARCH64 --> Emulators
    PowerPC --> Emulators
    RISCV64 --> Emulators
    
    X86 --> Assemblers
    ARM --> Assemblers
    PowerPC --> Assemblers
    RISCV64 --> Assemblers
```

**Sources: [test/util.py:158-576]()**

Each architecture class defines:
- `ALL_REGS`: Complete register set for validation
- Toolchain commands (`AS`, `OBJCOPY`, `OBJDUMP`)
- Emulation setup (`QEMU`, `EGGLOADER`)
- Flag extraction logic (`extract_flags()`)

## Test Case Examples

### PowerPC Parameterized Tests

PowerPC tests demonstrate extensive use of parameterization for instruction validation:

```python
ARITH_OPS = ["add", "sub", "addc", "subfc", "adde", "subfe"]

@pytest.mark.parametrize("op", ARITH_OPS)
def test_arith_op(tmpdir, op):
    asm = """
        lis %r3, 0x1234
        ori %r3, %r3, 0x5678
        lis %r4, 0xabcd
        ori %r4, %r4, 0xffff
        mtspr 1, %r3       # update XER
        {op} %r5, %r3, %r4
    """.format(**locals())
    compare(tmpdir, asm, ["r3", "r4", "r5" ])
```

**Sources: [test/test_powerpc_isn.py:49-61]()**

### ARM Conditional Testing

ARM tests use parameterization for comprehensive condition code validation:

```python
condition_codes = [ "eq", "ne", "cs", "cc", "mi", "pl",
                    "vs", "vc", "hi", "ls", "ge", "lt",
                    "gt", "le", "al" ]

@pytest.mark.parametrize("flags", list(range(15)))
@pytest.mark.parametrize("cc", condition_codes)
def test_cond(tmpdir, flags, cc):
    asm = """
        mov r0, #{flags:#x}0000000
        msr cpsr, r0
        mov r1, #0
        mov{cc} r1, #1
    """.format(**locals())
    compare(tmpdir, asm, ["n", "z", "v", "c", "r1"])
```

**Sources: [test/test_armv7_isn.py:788-797]()**

## Configuration Templates

Test configuration uses INI templates for each architecture that define the analysis parameters and initial state:

### PowerPC Configuration Template

The PowerPC test template demonstrates typical test configuration structure:

```ini
[analyzer]
ini_version = 4
unroll = 150
analysis = forward_binary
cut = {code_length}

[program]
mode = protected
call_conv = svr
architecture = powerpc
filepath = "{filepath}"
format = raw

[powerpc]
endianness = big
processor_version = 0x200008d0

[state]
reg[r1] = 0x1000  # Stack pointer
reg[cr] = 0x0?0xffffffff  # Condition register with uncertainty
# ... additional register initialization
```

**Sources: [test/powerpc.ini.in:1-94]()**

## pytest Integration

The test system integrates with pytest's command-line interface to provide coverage level selection:

```bash
# Run with different coverage levels
pytest --coverage=small    # Fast execution
pytest --coverage=medium   # Default balanced coverage  
pytest --coverage=large    # Comprehensive testing
pytest --coverage=smoke    # Single-value regression testing
```

The coverage level affects parameter generation through the `pytest_addoption()` and `pytest_generate_tests()` hooks.

**Sources: [test/conftest.py:108-124]()**

## Test Result Validation 

The validation system compares BinCAT analysis results against real CPU execution, supporting:

- Register value comparison with bitfield masking
- Flag state validation
- Taint propagation verification
- Top value (uncertainty) handling
- Architecture-specific result processing

The `compare()` function provides detailed diff output when validation fails, showing both expected and actual values for debugging.

**Sources: [test/util.py:269-325]()**

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/linux-unit-test-results.yml](.github/workflows/linux-unit-test-results.yml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.runtests](docker/Dockerfile.runtests)
- [ocaml/src/data-struct/asm.ml](ocaml/src/data-struct/asm.ml)
- [ocaml/src/domains/domain.mli](ocaml/src/domains/domain.mli)
- [ocaml/src/domains/unrel.ml](ocaml/src/domains/unrel.ml)
- [ocaml/src/fixpoint/interpreter.ml](ocaml/src/fixpoint/interpreter.ml)

</details>



This document provides comprehensive information for developers who want to contribute to, extend, or understand the internal architecture of BinCAT. It covers the build system, core architecture patterns, extension points, and development workflows.

For information about using BinCAT as an end user, see [BinCAT Overview](#1). For details about configuring analysis parameters, see [Configuration System](#5).

## Development Environment Setup

BinCAT requires a multi-language development environment supporting both OCaml and Python components. The build system is designed around a traditional Makefile structure with platform-specific variations.

### Dependencies and Build System

The primary build orchestration occurs through the root [Makefile](). The build process is divided into three main components:

```mermaid
graph TD
    RootMake["Root Makefile"] --> OCamlBuild["OCaml Build System"]
    RootMake --> PythonBuild["Python Build System"] 
    RootMake --> LibBuild["NPK Library Build"]
    
    OCamlBuild --> BinCATBinary["bincat executable"]
    OCamlBuild --> C2NewSpeak["c2newspeak tool"]
    
    PythonBuild --> PyBinCAT["pybincat package"]
    PythonBuild --> IDABinCAT["idabincat plugin"]
    
    LibBuild --> NPKHeaders["C header translations"]
    
    BinCATBinary --> InstallBin["/usr/local/bin/"]
    PyBinCAT --> InstallPython["Python site-packages"]
    IDABinCAT --> IDAInstall["IDA Plugin Directory"]
```

The build system supports several key targets defined in [Makefile:19-26]():
- `all`: Compiles all components (OCaml, Python, headers)
- `install`: System-wide installation
- `IDAuser`: IDA Pro plugin installation to user directory
- `test`: Runs the comprehensive test suite

**Sources:** [Makefile:1-118]()

### Platform-Specific Build Support

BinCAT includes automated build configurations for multiple platforms through Docker and CI/CD pipelines:

| Platform | Build Method | Key Files |
|----------|--------------|-----------|
| Linux | Native + Docker | [docker/Dockerfile](), [.github/workflows/linux-build-and-test.yaml]() |
| Windows | MinGW + Opam | [.github/workflows/windows-build.yaml]() |
| Development | Docker | [docker/Dockerfile.runtests]() |

The Windows build process utilizes OCaml variants with MinGW64 support, as configured in [.github/workflows/windows-build.yaml:20]().

**Sources:** [docker/Dockerfile:1-32](), [docker/Dockerfile.runtests:1-33](), [.github/workflows/linux-build-and-test.yaml:1-60](), [.github/workflows/windows-build.yaml:1-40]()

## Core Architecture for Developers

Understanding BinCAT's architecture requires familiarity with its modular design centered around abstract interpretation and domain theory.

### Abstract Domain Architecture

The core analysis engine is built around the `Domain.T` signature which defines the interface for all abstract domains:

```mermaid
graph TD
    DomainT["Domain.T Interface"] --> UnrelT["Unrel.T Interface"]
    DomainT --> ConcreteImpl["Concrete Domain Implementations"]
    
    UnrelT --> UnrelMake["Unrel.Make Functor"]
    UnrelMake --> VectorDomain["Vector Domain"]
    UnrelMake --> PointerDomain["Pointer Domain"] 
    UnrelMake --> TaintDomain["Taint Domain"]
    
    ConcreteImpl --> ReducedProduct["Reduced Product Domain"]
    ReducedProduct --> TypEnv["Type Environment"]
    ReducedProduct --> HeapAbstraction["Heap Abstraction"]
    
    DomainT --> DomainOps["Domain Operations"]
    DomainOps --> Join["join/meet/widen"]
    DomainOps --> Transfer["Transfer Functions"]
    DomainOps --> Comparison["is_subset/compare"]
```

The `Domain.T` signature in [ocaml/src/domains/domain.mli:21-185]() defines the complete interface that all abstract domains must implement, including operations like `init`, `bot`, `is_subset`, `join`, `meet`, and `widen`.

**Sources:** [ocaml/src/domains/domain.mli:21-185](), [ocaml/src/domains/unrel.ml:26-132]()

### Fixpoint Interpretation Engine

The analysis engine follows the interpreter pattern with parametric modules:

```mermaid
graph TD
    InterpreterMake["Interpreter.Make"] --> DomainParam["Domain Parameter"]
    InterpreterMake --> DecoderParam["Decoder Parameter"] 
    InterpreterMake --> StubsParam["Stubs Parameter"]
    
    InterpreterMake --> CFAIteration["cfa_iteration"]
    CFAIteration --> ForwardAnalysis["Forward.Make"]
    CFAIteration --> BackwardAnalysis["Backward.Make"]
    
    ForwardAnalysis --> UpdateAbstractValue["update_abstract_value"]
    BackwardAnalysis --> UpdateAbstractValue
    
    UpdateAbstractValue --> WideningLogic["Widening Logic"]
    WideningLogic --> UnrollTable["unroll_tbl HashTable"]
    WideningLogic --> ThresholdCheck["Config.unroll threshold"]
```

The `Interpreter.Make` functor in [ocaml/src/fixpoint/interpreter.ml:23-24]() takes three module parameters and produces a complete fixpoint iterator with widening support managed through `unroll_tbl` defined at [ocaml/src/fixpoint/interpreter.ml:31]().

**Sources:** [ocaml/src/fixpoint/interpreter.ml:23-195]()

### Intermediate Language Design

BinCAT uses a custom intermediate language defined in the `Asm` module to represent program statements uniformly across architectures:

```mermaid
graph TD
    AsmStmt["Asm.stmt"] --> SetStmt["Set of lval * exp"]
    AsmStmt --> IfStmt["If of bexp * stmt list * stmt list"]
    AsmStmt --> JmpStmt["Jmp of jmp_target"]
    AsmStmt --> CallStmt["Call of jmp_target"]
    AsmStmt --> DirectiveStmt["Directive of directive_t"]
    
    DirectiveStmt --> RemoveDir["Remove Register.t"]
    DirectiveStmt --> ForgetDir["Forget lval"]
    DirectiveStmt --> TaintDir["Taint exp option * lval"]
    DirectiveStmt --> TypeDir["Type lval * Types.t"]
    DirectiveStmt --> UnrollDir["Unroll exp * int"]
    DirectiveStmt --> StubDir["Stub string * calling_convention_t"]
    
    SetStmt --> LvalTypes["lval types"]
    LvalTypes --> RegLval["V of reg"]
    LvalTypes --> MemLval["M of exp * int"]
    
    SetStmt --> ExpTypes["exp types"]
    ExpTypes --> ConstExp["Const of Word.t"]
    ExpTypes --> LvalExp["Lval of lval"]
    ExpTypes --> BinOpExp["BinOp of binop * exp * exp"]
```

The statement types in [ocaml/src/data-struct/asm.ml:130-139]() provide the foundation for all architecture-specific decoders to target a common representation.

**Sources:** [ocaml/src/data-struct/asm.ml:24-346]()

## Extending the Analysis Engine

### Adding New Abstract Domains

To implement a new abstract domain, developers must provide an implementation of the `Unrel.T` interface. The key functions to implement include:

| Function | Purpose | Requirements |
|----------|---------|--------------|
| `of_word` | Convert concrete values | [ocaml/src/domains/unrel.ml:56]() |
| `join`/`meet`/`widen` | Lattice operations | [ocaml/src/domains/unrel.ml:80-87]() |
| `binary`/`unary` | Arithmetic operations | [ocaml/src/domains/unrel.ml:95-99]() |
| `extract`/`combine` | Bit manipulation | [ocaml/src/domains/unrel.ml:117-123]() |
| `taint_sources` | Taint propagation | [ocaml/src/domains/unrel.ml:43]() |

The `Unrel.Make` functor at [ocaml/src/domains/unrel.ml:135]() automatically provides the map-based unrelational domain infrastructure when given a concrete domain implementation.

**Sources:** [ocaml/src/domains/unrel.ml:26-132](), [ocaml/src/domains/unrel.ml:135-195]()

### Architecture Decoder Extension

Adding support for new architectures requires implementing the decoder interface. The modular design allows architecture-specific components while reusing common infrastructure:

```mermaid
graph TD
    DecoderMake["Decoder.Make Functor"] --> ArchDecoder["Architecture-Specific Decoder"]
    ArchDecoder --> InstructionParser["parse function"]
    ArchDecoder --> CFABuilder["CFA construction"]
    ArchDecoder --> RegisterInit["init_registers"]
    
    InstructionParser --> AsmGeneration["Generate Asm.stmt list"]
    AsmGeneration --> TransferFunctions["Domain Transfer Functions"]
    
    CFABuilder --> StateManagement["Cfa.State.t management"]
    StateManagement --> ContextHandling["Decoding Context"]
    
    RegisterInit --> RegisterTypes["Register.t definitions"]
    RegisterTypes --> CallingConventions["calling_convention_t"]
```

Architecture decoders must implement instruction parsing that produces `Asm.stmt` lists, which are then processed by the common fixpoint engine.

**Sources:** [ocaml/src/fixpoint/interpreter.ml:26-27](), [ocaml/src/data-struct/asm.ml:104-109]()

## Testing and Validation Framework

BinCAT includes a comprehensive testing infrastructure designed around pytest with architecture-specific validation.

### Test Architecture

The testing system validates instruction semantics by comparing BinCAT's analysis against real CPU execution:

```mermaid
graph TD
    TestFramework["pytest Framework"] --> ArchTests["Architecture-Specific Tests"]
    TestFramework --> CoverageReporting["Coverage Analysis"]
    
    ArchTests --> X86Tests["x86/x64 Test Suite"]
    ArchTests --> ARMTests["ARM Test Suite"] 
    ArchTests --> PPCTests["PowerPC Test Suite"]
    ArchTests --> RISCVTests["RISC-V Test Suite"]
    
    X86Tests --> Assembler["Cross-Assemblers"]
    ARMTests --> Assembler
    PPCTests --> Assembler
    RISCVTests --> Assembler
    
    Assembler --> QEMUEmulation["QEMU CPU Emulation"]
    Assembler --> BinCATAnalysis["BinCAT Symbolic Analysis"]
    
    QEMUEmulation --> StateComparison["Register/Flag Validation"]
    BinCATAnalysis --> StateComparison
    
    StateComparison --> TestResults["Pass/Fail Results"]
```

The Docker test environment in [docker/Dockerfile.runtests:17]() installs cross-compilation toolchains for multiple architectures including `gcc-aarch64-linux-gnu`, `gcc-arm-linux-gnueabi`, `gcc-powerpc64-linux-gnu`, and `qemu` for emulation.

**Sources:** [docker/Dockerfile.runtests:9-18](), [.github/workflows/linux-build-and-test.yaml:20-24]()

### Test Execution Pipeline

The CI/CD pipeline executes tests through Docker containers with isolated environments:

```bash
python3 -m pytest --coverage smoke -k "not repne" --junitxml=/install/bincat/test-results/pytest_report.xml
```

As defined in [.github/workflows/linux-build-and-test.yaml:23](), the test suite runs with coverage reporting and JUnit XML output for integration with GitHub Actions.

**Sources:** [.github/workflows/linux-build-and-test.yaml:20-36](), [.github/workflows/linux-unit-test-results.yml:1-41]()

## Contribution Workflow

### Code Organization

The BinCAT codebase follows a clear modular structure:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `ocaml/src/` | Core analysis engine | Domains, fixpoint, data structures |
| `python/` | Integration layers | IDA plugin, web service, pybincat |
| `lib/` | C header translations | NPK files for type information |
| `test/` | Validation framework | Architecture-specific test suites |
| `docker/` | Containerized builds | Development and CI environments |

### Development Process

The recommended development workflow integrates with the existing CI/CD infrastructure:

```mermaid
graph TD
    LocalDev["Local Development"] --> DockerBuild["Docker Build Test"]
    DockerBuild --> UnitTests["Run Unit Tests"]
    UnitTests --> CodeReview["Code Review Process"]
    
    CodeReview --> GitHubActions["GitHub Actions CI"]
    GitHubActions --> LinuxBuild["Linux Build Test"]
    GitHubActions --> WindowsBuild["Windows Build Test"]
    
    LinuxBuild --> TestSuite["Full Test Suite"]
    WindowsBuild --> TestSuite
    TestSuite --> Artifacts["Release Artifacts"]
    
    Artifacts --> LinuxDist["bincat-linux-*.tar.xz"]
    Artifacts --> WindowsDist["bincat-win-*/"]
```

Developers can use the Docker-based development environment by building with [docker/Dockerfile.runtests]() to ensure consistency with the CI environment.

**Sources:** [.github/workflows/linux-build-and-test.yaml:37-49](), [.github/workflows/windows-build.yaml:32-40](), [Makefile:72-96]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/linux-unit-test-results.yml](.github/workflows/linux-unit-test-results.yml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [Makefile](Makefile)
- [README.md](README.md)
- [doc/install_manual.md](doc/install_manual.md)
- [doc/windows_build.md](doc/windows_build.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.runtests](docker/Dockerfile.runtests)
- [python/install_plugin.py](python/install_plugin.py)

</details>



This document describes BinCAT's Makefile-based build system, which coordinates compilation of OCaml binaries, Python packages, C header processing, and distribution packaging across multiple platforms. The build system supports local development, automated testing, and binary distribution creation.

For information about configuring analysis parameters, see [Configuration System](#5). For details about the testing infrastructure that integrates with the build system, see [Testing Framework](#7).

## Build System Architecture

BinCAT uses a hierarchical Makefile-based build system that coordinates compilation across multiple language components and platforms.

```mermaid
graph TD
    RootMakefile["Root Makefile"] --> OCamlBuild["ocaml/Makefile<br/>Core Analysis Engine"]
    RootMakefile --> PythonBuild["python/Makefile<br/>IDA Plugin & Web Service"]
    RootMakefile --> LibBuild["lib/Makefile<br/>C Header Processing"]
    RootMakefile --> TestBuild["test/Makefile<br/>Test Suite Execution"]
    
    OCamlBuild --> BincatBinary["bincat executable"]
    OCamlBuild --> C2NewSpeakBinary["c2newspeak executable"]
    
    PythonBuild --> PyBinCat["pybincat package"]
    PythonBuild --> IdaBinCat["idabincat plugin"]
    
    LibBuild --> NPKFiles[".no header files"]
    
    TestBuild --> ArchTests["Architecture-specific tests"]
    TestBuild --> UnitTests["Python unit tests"]
    
    DockerBuild["Docker Environment"] --> RootMakefile
    GitHubActions["GitHub Actions CI/CD"] --> DockerBuild
    
    RootMakefile --> Distributions["Distribution Packages"]
    Distributions --> WindowsDist["windist target"]
    Distributions --> LinuxDist["lindist target"]
    Distributions --> SourceDist["dist target"]
```

Sources: [Makefile:1-118](), [.github/workflows/linux-build-and-test.yaml:1-60](), [.github/workflows/windows-build.yaml:1-40](), [docker/Dockerfile:1-32]()

## Core Build Targets

The root Makefile defines several key targets that orchestrate the build process across all components.

| Target | Purpose | Components Built |
|--------|---------|------------------|
| `all` | Default build target | OCaml binaries, Python packages, NPK headers |
| `install` | System installation | Installs OCaml and Python components to system paths |
| `IDAuser` | IDA plugin installation | Copies plugin files to IDA user directory |
| `test` | Test execution | Runs comprehensive test suite |
| `doc` | Documentation generation | OCaml and Python API documentation |
| `clean` | Build artifact cleanup | Removes all generated files |
| `dist` | Source distribution | Creates source tarball |
| `windist` | Windows binary distribution | Creates Windows installer package |
| `lindist` | Linux binary distribution | Creates Linux installer package |

```mermaid
graph LR
    AllTarget["all target"] --> OCamlAll["make -C ocaml all"]
    AllTarget --> PythonAll["make -C python all"]  
    AllTarget --> LibAll["make -C lib all"]
    
    InstallTarget["install target"] --> OCamlInst["make -C ocaml install"]
    InstallTarget --> PythonInst["make -C python install"]
    
    IDAUserTarget["IDAuser target"] --> CopyPyBinCat["Copy pybincat to plugins"]
    IDAUserTarget --> CopyIdaBinCat["Copy idabincat to plugins"]
    IDAUserTarget --> CopyBcPlugin["Copy bcplugin.py"]
    IDAUserTarget --> CopyConf["Copy conf directory"]
    IDAUserTarget --> CopyLib["Copy .no files"]
    
    TestTarget["test target"] --> TestMake["make -C test test"]
    
    CleanTarget["clean target"] --> OCamlClean["make -C ocaml clean"]
    CleanTarget --> PythonClean["make -C python clean"]
    CleanTarget --> LibClean["make -C lib clean"]
```

Sources: [Makefile:19-26](), [Makefile:28-32](), [Makefile:34-46](), [Makefile:48-49](), [Makefile:58-69]()

## Build Variables and Paths

The build system uses configurable variables to specify paths and tools across different platforms.

```mermaid
graph TD
    BuildVars["Build Variables"] --> ToolVars["Tool Variables"]
    BuildVars --> PathVars["Path Variables"]
    BuildVars --> PlatformVars["Platform Variables"]
    
    ToolVars --> PYTHON["PYTHON ?= python3"]
    ToolVars --> C2NPK["C2NPK := ../ocaml/build/c2newspeak"]
    
    PathVars --> PYPATH["PYPATH = python"]
    PathVars --> MLPATH["MLPATH = ocaml"]
    PathVars --> NPKPATH["NPKPATH = lib"]
    PathVars --> TESTPATH["TESTPATH = test"]
    
    PlatformVars --> DESTDIR["DESTDIR = /"]
    PlatformVars --> PREFIX["PREFIX = usr/local"]
    PlatformVars --> IDAPATH["IDAPATH ?= $(HOME)/ida-6.95"]
    PlatformVars --> IDAUSR["IDAUSR ?= $(HOME)/.idapro"]
```

Sources: [Makefile:1-17]()

## Platform-Specific Build Procedures

BinCAT supports building on multiple platforms with platform-specific dependencies and procedures.

### Linux Build Environment

```mermaid
graph TD
    LinuxDeps["Linux Dependencies"] --> OCamlDeps["OCaml Dependencies"]
    LinuxDeps --> PythonDeps["Python Dependencies"]
    LinuxDeps --> SystemDeps["System Dependencies"]
    
    OCamlDeps --> OCamlCompiler["ocaml >= 4.03"]
    OCamlDeps --> OCamlFind["ocamlfind"]
    OCamlDeps --> DuneBuilder["dune"]
    OCamlDeps --> MenhirParser["menhir"]
    OCamlDeps --> PPXLib["ppxlib"]
    OCamlDeps --> OCamlGraph["ocamlgraph >= 1.8"]
    OCamlDeps --> ZArithLib["zarith >= 1.4"]
    
    PythonDeps --> Python3["python3"]
    PythonDeps --> PyTest["pytest"]
    PythonDeps --> Sphinx["python-sphinx"]
    
    SystemDeps --> CrossCompilers["Cross-compilation toolchains"]
    SystemDeps --> QEMU["qemu emulators"]
    SystemDeps --> DevLibs["Development libraries"]
    
    LinuxBuild["Linux Build Process"] --> AptInstall["apt install dependencies"]
    LinuxBuild --> MakeAll["make all"]
    LinuxBuild --> MakeInstall["make install"]
    LinuxBuild --> MakeIDAUser["make IDAuser"]
```

Sources: [doc/install_manual.md:18-41](), [docker/Dockerfile:10-16]()

### Windows Build Environment

```mermaid
graph TD
    WindowsEnv["Windows Build Environment"] --> Cygwin["Cygwin Installation"]
    WindowsEnv --> OpamSetup["Opam OCaml Setup"]
    
    Cygwin --> CygwinPkgs["Cygwin Packages"]
    CygwinPkgs --> CygwinGit["git"]
    CygwinPkgs --> CygwinMake["make"]
    CygwinPkgs --> CygwinPython["python3"]
    CygwinPkgs --> CygwinGCC["mingw64-x86_64-gcc-g++"]
    CygwinPkgs --> CygwinGMP["mingw64-x86_64-gmp"]
    
    OpamSetup --> OCamlVariants["ocaml-variants=4.14.0-mingw64"]
    OpamSetup --> OpamPkgs["Opam Packages"]
    OpamPkgs --> OpamDune["dune"]
    OpamPkgs --> OpamMenhir["menhir"]  
    OpamPkgs --> OpamGraph["ocamlgraph"]
    OpamPkgs --> OpamPPX["ppxlib"]
    OpamPkgs --> OpamZarith["zarith"]
    
    WindowsBuild["Windows Build Process"] --> EvalOpam["eval $(opam env)"]
    WindowsBuild --> MakeWindist["make windist"]
```

Sources: [doc/windows_build.md:5-30](), [.github/workflows/windows-build.yaml:16-33]()

## Distribution Packaging

The build system provides targets for creating distributable packages for different platforms.

```mermaid
graph TD
    DistTargets["Distribution Targets"] --> SourceDist["dist target"]
    DistTargets --> WindowsDist["windist target"]
    DistTargets --> LinuxDist["lindist target"]
    
    SourceDist --> CleanFirst["make clean"]
    SourceDist --> CreateDistDir["mkdir bincat-dist"]
    SourceDist --> CopySource["Copy source files"]
    SourceDist --> CreateTarball["tar -czf bincat.tar.gz"]
    
    WindowsDist --> WindowsCheck["OS == Windows_NT check"]
    WindowsDist --> GitDescribe["git describe --tags --dirty"]
    WindowsDist --> CopyBinaries["Copy .exe binaries"]
    WindowsDist --> CopyDLLs["Copy GMP DLLs"]
    WindowsDist --> CopyPython["Copy Python packages"]
    WindowsDist --> CopyNO["Copy .no files"]
    
    LinuxDist --> StaticBuild["STATIC=1 build"]
    LinuxDist --> LinuxBinaries["Copy Linux binaries"]
    LinuxDist --> LinuxPython["Copy Python packages"]
    LinuxDist --> CreateXZ["tar cvJf .tar.xz"]
```

Sources: [Makefile:72-79](), [Makefile:81-96](), [Makefile:98-111]()

## Docker Build Environment

BinCAT provides Docker-based build environments for consistent compilation across different systems.

```mermaid
graph TD
    DockerEnv["Docker Build Environment"] --> BaseImage["ubuntu:22.04"]
    
    BaseImage --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildDeps["Build Dependencies"]
    InstallDeps --> TestDeps["Test Dependencies"] 
    
    BuildDeps --> OCamlStack["OCaml toolchain"]
    BuildDeps --> PythonStack["Python toolchain"]
    BuildDeps --> SystemLibs["System libraries"]
    
    TestDeps --> CrossToolchains["Cross-compilation toolchains"]
    TestDeps --> Emulators["QEMU emulators"]
    TestDeps --> TestLibs["Test libraries"]
    
    DockerBuild["Docker Build Process"] --> CloneRepo["git clone repository"]
    DockerBuild --> MakePrefix["make PREFIX=/usr"]
    DockerBuild --> MakeInstall["make PREFIX=/usr install"]
    
    DockerTest["Docker Test Environment"] --> RunTests["pytest execution"]
    DockerTest --> FlaskApp["Flask web service"]
```

Sources: [docker/Dockerfile:1-32](), [docker/Dockerfile.runtests:1-33]()

## CI/CD Integration

The build system integrates with GitHub Actions for automated building and testing.

```mermaid
graph TD
    GitHubActions["GitHub Actions"] --> LinuxWorkflow["linux-build-and-test.yaml"]
    GitHubActions --> WindowsWorkflow["windows-build.yaml"]
    
    LinuxWorkflow --> DockerBuild["Docker build"]
    LinuxWorkflow --> RunTests["pytest test execution"]
    LinuxWorkflow --> LinuxDist["Linux distribution build"]
    LinuxWorkflow --> UploadArtifacts["Upload test results & binaries"]
    
    WindowsWorkflow --> SetupOCaml["OCaml environment setup"]
    WindowsWorkflow --> InstallCygwin["Cygwin dependency install"]
    WindowsWorkflow --> OpamInstall["Opam package install"]
    WindowsWorkflow --> WindowsBuild["make windist"]
    
    TestResults["Test Results"] --> JUnitXML["pytest_report.xml"]
    TestResults --> PublishResults["EnricoMi/publish-unit-test-result-action"]
    
    ArtifactStorage["Artifact Storage"] --> LinuxBinaries["bincat-linux-*.tar.xz"]
    ArtifactStorage --> WindowsBinaries["bincat-win-*"]
```

Sources: [.github/workflows/linux-build-and-test.yaml:1-60](), [.github/workflows/windows-build.yaml:1-40](), [.github/workflows/linux-unit-test-results.yml:1-41]()

## Manual Build Process

For developers building BinCAT manually, the build process follows a standard sequence.

### Standard Build Sequence

```bash
# Clone repository
git clone https://github.com/airbus-seclab/bincat
cd bincat

# Build all components
make all

# Install to system (optional)
make install

# Install IDA plugin (for IDA users)
make IDAuser

# Run tests
make test

# Generate documentation
make doc

# Clean build artifacts
make clean
```

### Build Dependencies Resolution

The build system expects dependencies to be installed before building. The OCaml components require the most setup, while Python components use standard packaging tools.

```mermaid
graph TD
    BuildPrereqs["Build Prerequisites"] --> CheckOCaml["Check OCaml installation"]
    BuildPrereqs --> CheckPython["Check Python installation"]
    BuildPrereqs --> CheckSystem["Check system tools"]
    
    CheckOCaml --> OCamlVersion["ocaml >= 4.03"]
    CheckOCaml --> OCamlTools["ocamlfind, dune, menhir"]
    CheckOCaml --> OCamlLibs["ppxlib, ocamlgraph, zarith"]
    
    CheckPython --> Python3Version["python3"]
    CheckPython --> PythonTools["pytest, setuptools"]
    CheckPython --> PythonDev["python3-dev"]
    
    CheckSystem --> MakeUtility["make"]
    CheckSystem --> GCCCompiler["gcc/mingw64"]
    CheckSystem --> DevHeaders["development headers"]
    
    BuildProcess["Build Process"] --> CompileOCaml["Compile OCaml binaries"]
    BuildProcess --> BuildPython["Build Python packages"]
    BuildProcess --> ProcessHeaders["Process C headers"]
```

Sources: [Makefile:19-26](), [doc/install_manual.md:3-17](), [doc/windows_build.md:3-19]()

---

# Page: Extending Analysis Domains

# Extending Analysis Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/data-struct/asm.ml](ocaml/src/data-struct/asm.ml)
- [ocaml/src/domains/domain.mli](ocaml/src/domains/domain.mli)
- [ocaml/src/domains/pointer.ml](ocaml/src/domains/pointer.ml)
- [ocaml/src/domains/unrel.ml](ocaml/src/domains/unrel.ml)
- [ocaml/src/domains/vector.ml](ocaml/src/domains/vector.ml)
- [ocaml/src/fixpoint/interpreter.ml](ocaml/src/fixpoint/interpreter.ml)

</details>



This page provides a comprehensive guide for implementing new abstract domains in BinCAT's analysis engine. Abstract domains are the core mathematical structures that represent program state during static analysis, enabling precise yet computationally tractable reasoning about program behavior.

The scope covers the domain interface hierarchy, functor-based composition system, integration with the fixpoint engine, and best practices for domain implementation. For information about the overall analysis architecture, see [Core Analysis Engine](#2). For details about configuration and usage, see [Configuration System](#5).

## Domain Architecture Overview

BinCAT's domain system is built using a hierarchical, functor-based architecture that enables modular composition of abstract domains. The system separates concerns between different levels of abstraction, from individual bits up to complete program states.

### Domain Hierarchy

```mermaid
graph TD
    BitVal["Bit Value Domains<br/>Vector.Val signature"]
    Vector["Vector Domains<br/>Vector.T signature"]
    Pointer["Pointer Domains<br/>Unrel.T signature"]
    Unrel["Unrelational Domains<br/>Unrel.T signature"]
    Domain["Full Program Domains<br/>Domain.T signature"]
    
    BitVal --> Vector
    Vector --> Pointer
    Vector --> Unrel
    Pointer --> Unrel
    Unrel --> Domain
    
    BitVal -.-> |"Vector.Make functor"| Vector
    Vector -.-> |"Pointer.Make functor"| Pointer
    Unrel -.-> |"Unrel.Make functor"| Domain
```

**Sources:** [ocaml/src/domains/domain.mli:21-186](), [ocaml/src/domains/unrel.ml:26-132](), [ocaml/src/domains/vector.ml:26-256](), [ocaml/src/domains/pointer.ml:23-272]()

### Core Interfaces

The domain system defines several key signatures that establish contracts for different abstraction levels:

| Interface | Purpose | Key Operations |
|-----------|---------|----------------|
| `Vector.Val` | Individual bit values | `join`, `meet`, `widen`, `add`, `sub`, `logand` |
| `Vector.T` | Bit-vector values | `binary`, `unary`, `extract`, `combine`, `concat` |
| `Unrel.T` | Abstract values | `of_word`, `to_z`, `compare`, `taint_sources` |
| `Domain.T` | Complete program state | `set`, `mem_to_addresses`, `join`, `meet`, `widen` |

## Core Domain Interfaces

### The Domain.T Signature

The `Domain.T` signature defines the complete interface for program state domains used by the analysis engine. This is the primary interface that the fixpoint interpreter relies on.

```mermaid
graph LR
    subgraph "Domain.T Core Operations"
        Init["init()"]
        StateOps["State Operations<br/>bot, forget, is_bot"]
        Lattice["Lattice Operations<br/>join, meet, widen, is_subset"]
        RegOps["Register Operations<br/>add_register, remove_register"]
    end
    
    subgraph "Expression Evaluation"
        Eval["value_of_exp<br/>value_of_register"]
        Assignment["set<br/>set_lval_to_addr"]
        Compare["compare<br/>mem_to_addresses"]
    end
    
    subgraph "Memory & Configuration"
        MemConfig["set_memory_from_config<br/>set_register_from_config"]
        Taint["taint_lval<br/>taint_register_mask<br/>get_taint"]
        Utility["get_bytes<br/>copy<br/>print"]
    end
    
    Init --> StateOps
    StateOps --> Lattice
    Lattice --> RegOps
    RegOps --> Eval
    Eval --> Assignment
    Assignment --> Compare
    Compare --> MemConfig
    MemConfig --> Taint
    Taint --> Utility
```

**Sources:** [ocaml/src/domains/domain.mli:21-186]()

### The Unrel.T Signature

The `Unrel.T` signature defines operations on individual abstract values. This interface enables the unrelational domain functor to work with different types of abstract values.

Key operations include:

- **Lattice Structure**: `bot`, `top`, `join`, `meet`, `widen`, `is_subset`
- **Value Construction**: `of_word`, `of_addr`, `of_config`
- **Value Extraction**: `to_z`, `to_char`, `to_addresses`
- **Operations**: `binary`, `unary`, `compare`
- **Taint Analysis**: `taint_sources`, `span_taint`, `forget_taint`

**Sources:** [ocaml/src/domains/unrel.ml:26-132]()

### The Vector.T Signature

The `Vector.T` signature provides bit-vector operations built from individual bit domains. It includes specialized operations for bit manipulation and taint tracking at the bit level.

**Sources:** [ocaml/src/domains/vector.ml:157-256]()

## Implementing New Value Domains

### Implementing a Bit-Level Domain

To create a new bit-level domain, implement the `Vector.Val` signature. This example shows the structure:

```mermaid
graph TD
    ValImpl["Custom Bit Domain"]
    ValOps["Required Operations<br/>• top, zero, one<br/>• join, meet, widen<br/>• add, sub, xor<br/>• logand, logor, lognot"]
    TaintOps["Taint Operations<br/>• taint, untaint<br/>• update_taint<br/>• get_taint"]
    ConvOps["Conversion Operations<br/>• to_z, to_int, to_char<br/>• of_z, taint_of_z<br/>• to_string"]
    
    ValImpl --> ValOps
    ValImpl --> TaintOps
    ValImpl --> ConvOps
    
    ValOps --> VectorMake["Vector.Make(YourDomain)"]
    TaintOps --> VectorMake
    ConvOps --> VectorMake
```

**Sources:** [ocaml/src/domains/vector.ml:26-155]()

### Implementing an Abstract Value Domain

To create a domain that can be used directly with `Unrel.Make`, implement the `Unrel.T` signature:

```mermaid
graph TD
    UnrelImpl["Custom Value Domain"]
    BasicOps["Basic Lattice<br/>• bot, top, is_bot<br/>• join, meet, widen<br/>• is_subset"]
    ValueOps["Value Operations<br/>• of_word, of_addr<br/>• to_z, to_char<br/>• to_addresses"]
    CompOps["Computation<br/>• binary, unary<br/>• compare<br/>• extract, combine"]
    TaintSup["Taint Support<br/>• taint_sources<br/>• span_taint<br/>• forget_taint"]
    
    UnrelImpl --> BasicOps
    UnrelImpl --> ValueOps
    UnrelImpl --> CompOps
    UnrelImpl --> TaintSup
    
    BasicOps --> UnrelMake["Unrel.Make(YourDomain)"]
    ValueOps --> UnrelMake
    CompOps --> UnrelMake
    TaintSup --> UnrelMake
```

**Sources:** [ocaml/src/domains/unrel.ml:26-132]()

## Functor-Based Domain Composition

BinCAT uses OCaml functors to compose domains hierarchically. This design enables reuse of domain logic across different abstraction levels.

### The Unrel.Make Functor

The `Unrel.Make` functor transforms domains implementing `Unrel.T` into full program state domains implementing `Domain.T`. It provides:

- **Environment Management**: Maps registers and memory locations to abstract values
- **Expression Evaluation**: Implements `eval_exp` for complex expression evaluation
- **Memory Operations**: Handles memory reads/writes with address resolution
- **Join/Meet Operations**: Pointwise operations over the environment

```mermaid
graph LR
    subgraph "Unrel.Make Functor Process"
        Input["Domain implementing<br/>Unrel.T"]
        Environment["Environment Mapping<br/>Env.Key → Domain.t"]
        Operations["Lifted Operations<br/>• set, eval_exp<br/>• mem_to_addresses<br/>• join, meet, widen"]
        Output["Domain implementing<br/>Domain.T"]
        
        Input --> Environment
        Environment --> Operations
        Operations --> Output
    end
```

**Sources:** [ocaml/src/domains/unrel.ml:135-962]()

### The Vector.Make Functor

The `Vector.Make` functor creates bit-vector domains from bit-level value domains. It implements:

- **Bit-Vector Operations**: Arithmetic, logical, and shift operations
- **Bit Manipulation**: Extract, combine, concatenation
- **Taint Propagation**: Bit-level taint tracking

**Sources:** [ocaml/src/domains/vector.ml:258-961]()

### The Pointer.Make Functor

The `Pointer.Make` functor creates pointer domains from vector domains, adding region tracking:

- **Region Handling**: Separates different memory regions (Global, Stack, Heap)
- **Pointer Arithmetic**: Region-aware pointer operations
- **Address Resolution**: Converts pointers to concrete address sets

**Sources:** [ocaml/src/domains/pointer.ml:23-272]()

## Integration with the Analysis Engine

### Domain Instantiation in the Interpreter

The fixpoint interpreter uses domains through the `Domain.T` interface. The interpreter is parameterized by a domain module:

```mermaid
graph TD
    Interpreter["Interpreter.Make"]
    DomainParam["Domain Parameter<br/>Domain.T"]
    Decoder["Decoder Parameter<br/>Architecture-specific"]
    Stubs["Stubs Parameter<br/>Function models"]
    
    FixpointEngine["Fixpoint Engine<br/>• cfa_iteration<br/>• update_abstract_value<br/>• filter_vertices"]
    ForwardAnalysis["Forward.Make"]
    BackwardAnalysis["Backward.Make"]
    
    Interpreter --> DomainParam
    Interpreter --> Decoder
    Interpreter --> Stubs
    
    DomainParam --> FixpointEngine
    FixpointEngine --> ForwardAnalysis
    FixpointEngine --> BackwardAnalysis
```

**Sources:** [ocaml/src/fixpoint/interpreter.ml:23-195]()

### State Update Process

The interpreter uses domain operations to update abstract states during fixpoint iteration:

1. **Statement Processing**: Converts assembly statements to domain operations
2. **Abstract Value Updates**: Uses `Domain.set`, `Domain.compare`, etc.
3. **Widening Application**: Applies widening when iteration limits are reached
4. **Subsumption Checking**: Uses `Domain.is_subset` for fixpoint detection

**Sources:** [ocaml/src/fixpoint/interpreter.ml:40-82]()

## Domain Implementation Guidelines

### Lattice Requirements

All domains must form proper lattices with the following properties:

- **Bottom Element**: `bot` must be the least element
- **Join Operation**: Must be commutative, associative, and idempotent
- **Meet Operation**: Must be commutative, associative, and idempotent
- **Widening**: Must ensure termination of fixpoint iteration

### Taint Integration

Domains should properly handle taint information for security analysis:

- **Taint Propagation**: Binary operations should propagate taint appropriately
- **Taint Sources**: Track taint source identifiers through `Taint.t`
- **Taint Queries**: Implement `taint_sources` and `get_taint` correctly

### Memory Handling

For domains that handle memory:

- **Address Resolution**: Implement `to_addresses` for memory dereferencing
- **Endianness Support**: Handle both big-endian and little-endian operations
- **Bounds Checking**: Validate memory access bounds where possible

**Sources:** [ocaml/src/domains/unrel.ml:290-433](), [ocaml/src/domains/unrel.ml:855-919]()

## Testing and Validation

### Domain Testing Strategy

New domains should be tested at multiple levels:

1. **Unit Tests**: Test individual domain operations
2. **Property Tests**: Verify lattice properties (associativity, etc.)
3. **Integration Tests**: Test with the fixpoint engine
4. **Architecture Tests**: Validate on real binary analysis examples

### Validation Points

Key validation points for new domains:

- **Fixpoint Termination**: Ensure widening guarantees termination
- **Precision**: Compare analysis results with existing domains
- **Performance**: Measure impact on analysis time
- **Correctness**: Validate against known ground truth examples

**Sources:** Referenced through the testing framework structure visible in the file organization