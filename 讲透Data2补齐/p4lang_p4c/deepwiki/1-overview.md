<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/pna_nic/README.md](backends/bmv2/pna_nic/README.md)
- [backends/bmv2/portable_common/README.md](backends/bmv2/portable_common/README.md)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4test/README.md](backends/p4test/README.md)
- [backends/p4tools/CONTRIBUTORS.md](backends/p4tools/CONTRIBUTORS.md)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
- [docs/IR.md](docs/IR.md)
- [docs/README.md](docs/README.md)
- [docs/assets/p4-fav.svg](docs/assets/p4-fav.svg)
- [docs/assets/p4-logo.png](docs/assets/p4-logo.png)
- [docs/doxygen/00_revision_history.md](docs/doxygen/00_revision_history.md)
- [docs/doxygen/01_overview.md](docs/doxygen/01_overview.md)
- [docs/doxygen/bfn_footer.tex](docs/doxygen/bfn_footer.tex)
- [docs/doxygen/bfn_header.tex](docs/doxygen/bfn_header.tex)
- [docs/doxygen/doxygen.cfg](docs/doxygen/doxygen.cfg)
- [docs/doxygen/p4c_footer.html](docs/doxygen/p4c_footer.html)
- [docs/doxygen/p4c_header.html](docs/doxygen/p4c_header.html)
- [docs/doxygen/p4c_layout.xml](docs/doxygen/p4c_layout.xml)
- [docs/p4-mode.el](docs/p4-mode.el)
- [frontends/README.md](frontends/README.md)
- [ir/README.md](ir/README.md)
- [lib/README.md](lib/README.md)
- [midend/README.md](midend/README.md)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)

</details>



P4C is the reference compiler for the P4 programming language, supporting both P4-14 and P4-16 specifications. It provides a modular architecture with a common frontend and midend that can be combined with target-specific backends to generate code for various data plane targets. The compiler transforms P4 source code through multiple stages of analysis, type checking, and optimization before producing target-specific output.

For detailed architectural information, see [Architecture](#1.1). For build and installation instructions, see [Getting Started](#1.2).

**Sources:** [README.md:55-67]()

## Compiler Purpose and Scope

P4C serves as both a reference implementation of the P4 language specification and a production-ready compiler. It compiles P4 programs that describe packet processing behavior into executable code or configuration for programmable network devices.

The compiler accepts:
- **P4-16** programs (current specification)
- **P4-14** programs (legacy specification, also called P4 v1.0/v1.1)

It produces:
- Target-specific code (C for eBPF, assembly for DPDK)
- JSON configuration files (for BMv2 behavioral model)
- Control plane APIs (P4Runtime P4Info files)

**Sources:** [README.md:55-67]()

## High-Level Compiler Architecture

```mermaid
graph TB
    subgraph Input["Input Layer"]
        P4_14["P4-14 Source<br/>.p4 v1.0/v1.1"]
        P4_16["P4-16 Source<br/>.p4 current spec"]
    end
    
    subgraph Frontend["Frontend Layer<br/>[frontends/]"]
        V1Parser["V1Parser<br/>v1parser.ypp<br/>v1lexer.ll"]
        P4Parser["P4Parser<br/>p4parser.ypp<br/>p4lexer.ll"]
        FromV1["P4-14 Converter<br/>programStructure.cpp"]
        TypeChecker["TypeInferenceBase<br/>TypeMap<br/>ReferenceMap"]
    end
    
    subgraph IR["IR Core<br/>[ir/]"]
        IRDef[".def files<br/>base.def, type.def<br/>expression.def, ir.def"]
        IRGen["ir-generator<br/>irgenerator"]
        IRClasses["Generated IR Classes<br/>ir-generated.h/cpp"]
        Visitor["Visitor Framework<br/>Inspector<br/>Modifier<br/>Transform"]
    end
    
    subgraph Midend["Midend Layer<br/>[midend/]"]
        Common["Common Passes<br/>SimplifyControlFlow<br/>ConstantFolding"]
        Evaluator["EvaluatorPass<br/>Program Instantiation"]
        TLB["IR::ToplevelBlock<br/>Instantiated Program"]
    end
    
    subgraph ControlPlane["Control Plane<br/>[control-plane/]"]
        P4RT["P4RuntimeSerializer<br/>P4RuntimeArchHandler"]
        P4Info["P4Info.proto<br/>Tables, Actions"]
    end
    
    subgraph Backends["Backend Targets<br/>[backends/]"]
        BMV2["p4c-bm2-ss<br/>BMv2 JSON"]
        EBPF["p4c-ebpf<br/>eBPF C code"]
        DPDK["p4c-dpdk<br/>.spec assembly"]
        P4TC["p4c-pna-p4tc<br/>TC eBPF"]
        P4Test["p4test<br/>testing"]
    end
    
    P4_14 --> V1Parser
    P4_16 --> P4Parser
    V1Parser --> FromV1
    FromV1 --> TypeChecker
    P4Parser --> TypeChecker
    
    IRDef --> IRGen
    IRGen --> IRClasses
    IRClasses --> Visitor
    
    TypeChecker --> Common
    Common --> Evaluator
    Evaluator --> TLB
    
    TLB --> P4RT
    P4RT --> P4Info
    
    TLB --> BMV2
    TLB --> EBPF
    TLB --> DPDK
    TLB --> P4TC
    TLB --> P4Test
```

**Diagram: P4C Compiler Flow and Module Organization**

The compiler follows a classic multi-stage design where each layer builds upon the previous one. The IR layer serves as the central data structure, with all transformations operating on the IR tree using the visitor pattern.

**Sources:** [README.md:55-67](), [README.md:71-86](), [docs/README.md:31-92]()

## Frontend: Parsing and Type Checking

The frontend converts source code into a typed intermediate representation:

```mermaid
graph LR
    subgraph Parse["Parsing Stage"]
        Source["P4 Source<br/>main.p4"]
        Preprocessor["C Preprocessor<br/>cpp -E"]
        Lexer["Flex Lexer<br/>P4Lexer/V1Lexer"]
        Parser["Bison Parser<br/>P4Parser/V1Parser"]
        AST["IR::P4Program<br/>Abstract Syntax Tree"]
    end
    
    subgraph TypeCheck["Type Checking Stage"]
        InitTypes["AssignInitialTypes"]
        InferBU["InferExpressionsBottomUp"]
        InferTD["InferExpressionsTopDown"]
        ActionInfer["InferActionArgs"]
        MakeCasts["MakeImplicitCastsExplicit"]
    end
    
    subgraph Maps["Symbol Tables"]
        RefMap["ReferenceMap<br/>Name to Declaration"]
        TypeMap["TypeMap<br/>Node to Type"]
    end
    
    Source --> Preprocessor
    Preprocessor --> Lexer
    Lexer --> Parser
    Parser --> AST
    
    AST --> InitTypes
    InitTypes --> InferBU
    InferBU --> InferTD
    InferTD --> ActionInfer
    ActionInfer --> MakeCasts
    
    InitTypes --> RefMap
    InferBU --> TypeMap
    InferTD --> TypeMap
    ActionInfer --> TypeMap
    
    MakeCasts --> TypedIR["Typed IR<br/>Ready for Midend"]
```

**Diagram: Frontend Processing Pipeline**

| Parser Component | File | Purpose |
|-----------------|------|---------|
| `P4Lexer` | `frontends/parsers/p4/p4lexer.ll` | Tokenizes P4-16 source |
| `P4Parser` | `frontends/parsers/p4/p4parser.ypp` | Parses P4-16 grammar |
| `V1Lexer` | `frontends/parsers/v1/v1lexer.ll` | Tokenizes P4-14 source |
| `V1Parser` | `frontends/parsers/v1/v1parser.ypp` | Parses P4-14 grammar |
| `TypeInferenceBase` | `frontends/p4/typeChecking/typeChecker.cpp` | Base class for type inference |
| `TypeMap` | `frontends/p4/typeMap.h` | Maps IR nodes to types |
| `ReferenceMap` | `frontends/common/resolveReferences/referenceMap.h` | Maps names to declarations |

**Sources:** [docs/README.md:54-58]()

## Intermediate Representation (IR)

The IR is automatically generated from declarative `.def` files that specify the node hierarchy and properties:

```mermaid
graph TB
    subgraph DefFiles[".def Files<br/>[ir/]"]
        BaseDef["base.def<br/>Node, INode<br/>Interfaces"]
        TypeDef["type.def<br/>Type hierarchy<br/>Type_Bits, Type_Struct"]
        ExprDef["expression.def<br/>Expression hierarchy<br/>Operation, Literal"]
        IRDef["ir.def<br/>P4Program<br/>Declarations"]
    end
    
    subgraph Generator["IR Generator<br/>[tools/ir-generator/]"]
        GenYpp["ir-generator.ypp<br/>Parser for .def"]
        GenLex["ir-generator-lex.l<br/>Lexer for .def"]
        IRGenTool["irgenerator<br/>Code generator"]
    end
    
    subgraph Generated["Generated Code<br/>[build/ir/]"]
        IRH["ir-generated.h<br/>Class declarations"]
        IRCPP["ir-generated.cpp<br/>Method implementations"]
        TreeMacro["gen-tree-macro.h<br/>Tree macros"]
    end
    
    subgraph IRClasses["Key IR Classes"]
        Node["IR::Node<br/>Base class<br/>ID, srcInfo"]
        Type["IR::Type<br/>Type nodes"]
        Expression["IR::Expression<br/>Expression nodes"]
        Statement["IR::Statement<br/>Statement nodes"]
        Declaration["IR::Declaration<br/>Declaration nodes"]
        P4Program["IR::P4Program<br/>Root node"]
    end
    
    BaseDef --> GenYpp
    TypeDef --> GenYpp
    ExprDef --> GenYpp
    IRDef --> GenYpp
    GenLex --> GenYpp
    
    GenYpp --> IRGenTool
    IRGenTool --> IRH
    IRGenTool --> IRCPP
    IRGenTool --> TreeMacro
    
    IRH --> Node
    IRH --> Type
    IRH --> Expression
    IRH --> Statement
    IRH --> Declaration
    IRH --> P4Program
```

**Diagram: IR Generation System**

The IR generator parses `.def` files and produces C++ classes with automatically generated methods:
- `operator==` and `equiv()` for equality checking
- `visit_children()` for visitor pattern traversal
- `toJSON()` and `fromJSON()` for serialization
- `validate()` for invariant checking
- `dbprint()` for debugging output

**Sources:** [docs/IR.md](), [docs/README.md:59]()

## Visitor Pattern and Pass Management

The compiler uses the visitor pattern to traverse and transform the IR:

| Visitor Type | Class | Use Case |
|-------------|-------|----------|
| Read-only traversal | `Inspector` | Analysis passes that don't modify IR |
| In-place modification | `Modifier` | Transformations with copy-on-write |
| Node replacement | `Transform` | Passes that replace nodes |
| Control flow analysis | `ControlFlowVisitor` | Data-flow analysis with merge points |

```mermaid
graph TB
    subgraph VisitorBase["Visitor Framework<br/>[ir/visitor.h]"]
        Visitor["Visitor<br/>Base class<br/>apply_visitor"]
        Inspector["Inspector<br/>Read-only<br/>preorder/postorder"]
        Modifier["Modifier<br/>In-place modify<br/>Clone on write"]
        Transform["Transform<br/>Replace nodes<br/>return new node"]
        CFVisitor["ControlFlowVisitor<br/>Data flow<br/>flow_merge"]
    end
    
    subgraph PassMgr["Pass Management<br/>[ir/pass_manager.h]"]
        PassManager["PassManager<br/>Sequential execution"]
        PassRepeated["PassRepeated<br/>Iterate to fixpoint"]
        PassIf["PassIf<br/>Conditional execution"]
        VisitFunctor["VisitFunctor<br/>Lambda as pass"]
    end
    
    subgraph Tracking["State Tracking"]
        ChangeTracker["ChangeTracker<br/>Track modifications"]
        Tracker["Tracker<br/>Track visits"]
        visitDagOnce["visitDagOnce<br/>Handle DAG sharing"]
    end
    
    Visitor --> Inspector
    Visitor --> Modifier
    Visitor --> Transform
    Visitor --> CFVisitor
    
    Inspector --> PassManager
    Modifier --> PassManager
    Transform --> PassManager
    CFVisitor --> PassManager
    
    PassManager --> PassRepeated
    PassManager --> PassIf
    PassManager --> VisitFunctor
    
    Modifier --> ChangeTracker
    Transform --> ChangeTracker
    Inspector --> Tracker
```

**Diagram: Visitor Pattern Infrastructure**

**Sources:** [docs/IR.md]()

## Backend Architecture

P4C supports multiple backend targets through a common `IR::ToplevelBlock` interface:

| Backend | Executable | Output Format | Target Platform |
|---------|-----------|---------------|-----------------|
| BMv2 | `p4c-bm2-ss` | JSON configuration | Behavioral Model v2 simple_switch |
| eBPF | `p4c-ebpf` | C code | Linux kernel tc/XDP, BCC |
| DPDK | `p4c-dpdk` | .spec assembly + Context JSON | DPDK software switch |
| P4TC | `p4c-pna-p4tc` | TC eBPF programs | Linux Traffic Control |
| p4test | `p4test` | P4-16 source | Frontend/midend testing |

```mermaid
graph TB
    subgraph Input["Midend Output"]
        Evaluator["EvaluatorPass<br/>Instantiate main"]
        TLB["IR::ToplevelBlock<br/>main, parsers<br/>controls, tables"]
    end
    
    subgraph BMV2["BMv2 Backend<br/>[backends/bmv2/]"]
        BMV2Comp["p4c-bm2-ss"]
        BMV2JSON["JSON Config<br/>Pipeline definition<br/>Table configs"]
    end
    
    subgraph EBPF["eBPF Backend<br/>[backends/ebpf/]"]
        EBPFComp["p4c-ebpf"]
        EBPFCode["C Code<br/>BPF helpers<br/>Map operations"]
    end
    
    subgraph DPDK["DPDK Backend<br/>[backends/dpdk/]"]
        DPDKComp["p4c-dpdk"]
        DPDKSpec[".spec Assembly<br/>DPDK instructions"]
        DPDKCtx["Context JSON<br/>Table metadata"]
    end
    
    subgraph P4TC["P4TC Backend<br/>[backends/tc/]"]
        P4TCComp["p4c-pna-p4tc"]
        P4TCBPF["TC eBPF<br/>iproute2 integration"]
    end
    
    subgraph P4RT["P4Runtime<br/>[control-plane/]"]
        P4RTSer["P4RuntimeSerializer<br/>Architecture handlers"]
        P4Info["P4Info protobuf<br/>Tables, actions<br/>Control plane API"]
    end
    
    Evaluator --> TLB
    
    TLB --> BMV2Comp
    BMV2Comp --> BMV2JSON
    
    TLB --> EBPFComp
    EBPFComp --> EBPFCode
    
    TLB --> DPDKComp
    DPDKComp --> DPDKSpec
    DPDKComp --> DPDKCtx
    
    TLB --> P4TCComp
    P4TCComp --> P4TCBPF
    
    TLB --> P4RTSer
    P4RTSer --> P4Info
```

**Diagram: Backend Architecture and Output Generation**

Each backend implements target-specific code generation while reusing the common frontend and midend infrastructure. Backends can be enabled or disabled at build time using CMake options like `-DENABLE_BMV2=ON`.

**Sources:** [README.md:71-86](), [CMakeLists.txt:37-46](), [docs/README.md:35-43]()

## Build System and Dependencies

P4C uses CMake as its primary build system with support for multiple platforms:

```mermaid
graph TB
    subgraph BuildConfig["Build Configuration<br/>[CMakeLists.txt]"]
        RootCMake["Root CMakeLists.txt<br/>Project setup<br/>Dependencies"]
        P4CUtils["P4CUtils.cmake<br/>p4c_add_tests<br/>Test registration"]
    end
    
    subgraph Dependencies["External Dependencies"]
        Protobuf["Protobuf<br/>P4Runtime"]
        Abseil["Abseil<br/>Utilities"]
        BDWGC["Boehm GC<br/>Memory management"]
        Boost["Boost<br/>iostreams, graph"]
        Bison["Bison<br/>Parser generator"]
        Flex["Flex<br/>Lexer generator"]
    end
    
    subgraph Libraries["Core Libraries<br/>[lib/, ir/]"]
        P4CToolkit["libp4ctoolkit.a<br/>gc, bitvec<br/>error_reporter"]
        IR["libir.a<br/>IR classes<br/>Visitor framework"]
        Frontend["libfrontend.a<br/>Parser<br/>Type checker"]
        Midend["libmidend.a<br/>Common passes"]
        ControlPlane["libcontrolplane.a<br/>P4RuntimeSerializer"]
    end
    
    subgraph BuildScripts["Build Orchestration"]
        Bootstrap["bootstrap.sh<br/>Initial setup"]
        CIBuild["ci-build.sh<br/>CI/CD script"]
        Docker["Dockerfile<br/>Container builds"]
    end
    
    RootCMake --> Dependencies
    RootCMake --> P4CUtils
    
    Protobuf --> ControlPlane
    Abseil --> P4CToolkit
    BDWGC --> P4CToolkit
    Boost --> P4CToolkit
    Bison --> Frontend
    Flex --> Frontend
    
    P4CToolkit --> IR
    IR --> Frontend
    Frontend --> Midend
    
    Bootstrap --> RootCMake
    CIBuild --> Bootstrap
    Docker --> CIBuild
```

**Diagram: Build System and Dependency Structure**

| Build Option | CMake Variable | Default | Purpose |
|-------------|----------------|---------|---------|
| BMv2 backend | `ENABLE_BMV2` | ON | Build BMv2 JSON generator |
| eBPF backend | `ENABLE_EBPF` | ON | Build eBPF C code generator |
| DPDK backend | `ENABLE_DPDK` | ON | Build DPDK backend |
| P4TC backend | `ENABLE_P4TC` | ON | Build P4TC backend |
| GTest tests | `ENABLE_GTESTS` | ON | Build unit tests |
| Garbage collector | `ENABLE_GC` | ON | Use Boehm GC |
| Unity build | `CMAKE_UNITY_BUILD` | OFF | Batch compile for speed |

**Sources:** [CMakeLists.txt:19-70](), [tools/ci-build.sh:18-67](), [Dockerfile:17-32](), [tools/install_fedora_deps.sh:17-67](), [tools/install_mac_deps.sh:45-50]()

## Control Plane API Generation

P4C generates control plane APIs using P4Runtime:

```mermaid
graph LR
    subgraph Input["Input Program"]
        P4Prog["IR::P4Program<br/>Evaluated"]
    end
    
    subgraph Serializer["P4RuntimeSerializer<br/>[control-plane/]"]
        ArchHandler["P4RuntimeArchHandler<br/>v1model/PSA/PNA"]
        SymTable["P4RuntimeSymbolTable<br/>ID allocation<br/>@id or hash"]
        Pass1["Pass 1<br/>Collect symbols"]
        Pass2["Pass 2<br/>Build P4Info"]
    end
    
    subgraph Output["Generated Files"]
        P4Info["P4Info.proto<br/>tables<br/>actions<br/>types"]
        WriteReq["WriteRequest<br/>Static entries"]
    end
    
    P4Prog --> ArchHandler
    ArchHandler --> Pass1
    Pass1 --> SymTable
    SymTable --> Pass2
    Pass2 --> P4Info
    Pass2 --> WriteReq
```

**Diagram: P4Runtime Control Plane Generation**

The serializer uses a two-pass architecture:
1. **Pass 1**: Collects all control-plane visible objects (tables, actions, externs) into the symbol table with ID allocation
2. **Pass 2**: Builds the actual P4Info protobuf message with architecture-specific metadata

**Sources:** [README.md:103-107]()

## Key Compilation Phases

1. **Preprocessing**: C preprocessor expands `#include` and `#define` directives
2. **Lexical Analysis**: Tokenizes source into terminal symbols (`frontends/parsers/p4/p4lexer.ll`)
3. **Syntactic Analysis**: Builds AST from tokens (`frontends/parsers/p4/p4parser.ypp`)
4. **P4-14 Conversion**: Migrates legacy programs to P4-16 (`frontends/p4-14/`)
5. **Type Inference**: Bidirectional type checking with unification (`frontends/p4/typeChecking/typeChecker.cpp`)
6. **Constant Folding**: Evaluates compile-time expressions (`frontends/common/constantFolding.cpp`)
7. **Control Flow Simplification**: Optimizes program structure (`midend/`)
8. **Instantiation**: Creates concrete instances via `EvaluatorPass`
9. **Backend Code Generation**: Target-specific emission (`backends/`)
10. **P4Runtime Generation**: Control plane API creation (`control-plane/`)

**Sources:** [README.md:92-131](), [docs/README.md:110-114]()

## Example Usage

```bash
# Compile P4-16 program for BMv2
p4c --target bmv2 --arch v1model program.p4 -o program.json

# Generate P4Runtime control plane API
p4c --target bmv2 --arch v1model --p4runtime-files program.p4info.txt program.p4

# Compile for eBPF with XDP
p4c --target ebpf program.p4 -o program.c

# Convert P4-14 to P4-16
p4test --std p4-14 legacy.p4 --pp converted.p4
```

**Sources:** [README.md:98-131]()

## Testing Infrastructure

P4C includes comprehensive testing:

| Test Type | Framework | Purpose |
|-----------|-----------|---------|
| Unit tests | GTest | Test individual components |
| STF tests | Simple Test Format | Data-plane packet tests |
| PTF tests | P4 Test Framework | Integration tests with BMv2 |
| End-to-end | Python scripts | Full compilation pipeline tests |

Test execution uses CTest with the `p4c_add_tests` CMake macro to register test suites from P4 program collections.

**Sources:** [CMakeLists.txt:35](), [README.md:20-25]()

---

