# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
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
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>



## Purpose and Scope

This document describes the high-level architecture of the P4C compiler, focusing on the core infrastructure that underlies all compilation workflows. It covers:

- The overall compiler pipeline from source parsing to backend code generation
- The Intermediate Representation (IR) system and how it is defined and generated
- The visitor pattern framework that enables IR traversal and transformation
- The pass management system that orchestrates compilation stages
- How frontend, midend, and backend components interact through the IR

For specific implementation details of the IR structure, see [IR Structure](#3.1). For visitor pattern mechanics, see [Visitor Pattern](#3.2). For pass orchestration details, see [Pass Manager](#3.3). For frontend parsing and type checking, see [Frontend](#4). For backend implementations, see [Backends](#5).

## Overall Compiler Architecture

P4C follows a classic multi-pass compiler design with three major layers: frontend, midend, and backend. The IR serves as the central data structure that flows through all stages.

```mermaid
graph TB
    subgraph "Input"
        P4_14["P4-14 Source<br/>(.p4)"]
        P4_16["P4-16 Source<br/>(.p4)"]
    end
    
    subgraph "Frontend"
        Lexer["Lexer<br/>p4lexer.ll<br/>v1lexer.ll"]
        Parser["Parser<br/>p4parser.ypp<br/>v1parser.ypp"]
        FromV1["P4v1_to_v16<br/>Converter"]
        TypeChecker["TypeChecking<br/>TypeInferenceBase<br/>ReferenceMap<br/>TypeMap"]
    end
    
    subgraph "IR Core"
        IRDef[".def Files<br/>ir/base.def<br/>ir/type.def<br/>ir/expression.def<br/>ir/ir.def"]
        IRGen["ir-generator<br/>tools/ir-generator"]
        IRClasses["IR Classes<br/>IR::Node<br/>IR::P4Program<br/>IR::Declaration<br/>IR::Expression<br/>IR::Type"]
    end
    
    subgraph "Pass Infrastructure"
        Visitor["Visitor Framework<br/>Visitor<br/>Inspector<br/>Modifier<br/>Transform"]
        PassMgr["PassManager<br/>PassRepeated<br/>PassIf"]
    end
    
    subgraph "Midend"
        Evaluator["EvaluatorPass<br/>Program Instantiation"]
        Passes["Common Passes<br/>SimplifyControlFlow<br/>CopyStructures<br/>EliminateNewtype"]
        ToplevelBlock["IR::ToplevelBlock<br/>Instantiated Program"]
    end
    
    subgraph "Backends"
        BMV2["BMv2 Backend<br/>backends/bmv2"]
        EBPF["eBPF Backend<br/>backends/ebpf"]
        DPDK["DPDK Backend<br/>backends/dpdk"]
        P4Test["p4test Backend<br/>backends/p4test"]
    end
    
    P4_14 --> Lexer
    P4_16 --> Lexer
    Lexer --> Parser
    Parser --> FromV1
    FromV1 --> TypeChecker
    Parser --> TypeChecker
    
    IRDef --> IRGen
    IRGen --> IRClasses
    
    TypeChecker --> IRClasses
    IRClasses --> Visitor
    Visitor --> PassMgr
    
    PassMgr --> Passes
    Passes --> Evaluator
    Evaluator --> ToplevelBlock
    
    ToplevelBlock --> BMV2
    ToplevelBlock --> EBPF
    ToplevelBlock --> DPDK
    ToplevelBlock --> P4Test
```

**Sources:** [README.md:49-60](), [CMakeLists.txt:405-514]()

### Data Flow

The compilation process follows this sequence:

1. **Parsing**: Source files are lexically analyzed and parsed into an initial IR tree (`IR::P4Program`)
2. **Type Checking**: The frontend performs semantic analysis, type inference, and reference resolution
3. **Midend Processing**: Common optimization and transformation passes are applied
4. **Evaluation**: The program is instantiated (generics are specialized, constructors are evaluated)
5. **Backend Translation**: The instantiated IR is translated to target-specific code

At each stage, the IR tree is traversed and transformed using the visitor pattern. The `PassManager` orchestrates sequences of transformation passes.

**Sources:** [frontends/p4/frontend.cpp:193-213](), [backends/p4test/midend.cpp:39-100]()

## IR (Intermediate Representation) System

### IR Definition and Generation

P4C uses a declarative approach to define its IR. IR nodes are specified in `.def` files using a domain-specific language, which are then processed by the `ir-generator` tool to produce C++ class definitions.

```mermaid
graph LR
    BaseDef["ir/base.def<br/>Base classes<br/>interfaces"]
    TypeDef["ir/type.def<br/>Type hierarchy"]
    ExprDef["ir/expression.def<br/>Expressions"]
    IRDef["ir/ir.def<br/>P4 constructs<br/>declarations"]
    BackendDef["Backend .def<br/>dpdk.def<br/>tc.def"]
    
    IRGenParser["ir-generator.ypp<br/>Parser for .def syntax"]
    
    IRGenTool["irgenerator<br/>tools/ir-generator"]
    
    Generated["ir-generated.h<br/>ir-generated.cpp<br/>C++ Classes"]
    
    BaseDef --> IRGenParser
    TypeDef --> IRGenParser
    ExprDef --> IRGenParser
    IRDef --> IRGenParser
    BackendDef --> IRGenParser
    
    IRGenParser --> IRGenTool
    IRGenTool --> Generated
```

**Key IR Definition Files:**
- `ir/base.def` - Base classes (`Node`, `INode`), interfaces, fundamental types
- `ir/type.def` - Type system (`Type_Bits`, `Type_Struct`, `Type_Control`, etc.)
- `ir/expression.def` - Expression nodes (`Add`, `Member`, `MethodCallExpression`, etc.)
- `ir/ir.def` - P4 program constructs (`P4Parser`, `P4Control`, `P4Action`, `P4Table`, etc.)

The `.def` syntax supports:
- Class definitions with inheritance
- Field declarations with modifiers (`optional`, `NullOK`, `inline`)
- Method implementations (`validate`, `toString`, `operator==`)
- Abstract and concrete classes
- Interfaces

**Sources:** [tools/ir-generator/ir-generator.ypp:1-100](), [tools/ir-generator/irclass.cpp:38-41]()

### IR Node Hierarchy

```mermaid
graph TB
    INode["IR::INode<br/>(Interface)"]
    Node["IR::Node<br/>id, srcInfo<br/>visit_children()"]
    
    Type["IR::Type<br/>width_bits()<br/>getP4Type()"]
    Expression["IR::Expression<br/>type"]
    Statement["IR::Statement"]
    Declaration["IR::Declaration<br/>name<br/>IDeclaration"]
    
    Type_Base["IR::Type_Base<br/>Type_Boolean<br/>Type_Bits<br/>Type_String"]
    Type_Struct["IR::Type_StructLike<br/>Type_Struct<br/>Type_Header<br/>Type_HeaderUnion"]
    Type_Control["IR::Type_Control<br/>Type_Parser<br/>Type_Package"]
    
    Operation["IR::Operation<br/>Operation_Unary<br/>Operation_Binary<br/>Operation_Ternary"]
    PathExpr["IR::PathExpression"]
    Member["IR::Member"]
    MethodCall["IR::MethodCallExpression"]
    
    AssignStmt["IR::AssignmentStatement"]
    BlockStmt["IR::BlockStatement"]
    IfStmt["IR::IfStatement"]
    
    P4Program["IR::P4Program<br/>Top-level node"]
    P4Parser["IR::P4Parser"]
    P4Control["IR::P4Control"]
    P4Action["IR::P4Action"]
    P4Table["IR::P4Table"]
    
    INode -.implements.-> Node
    Node --> Type
    Node --> Expression
    Node --> Statement
    Node --> Declaration
    
    Type --> Type_Base
    Type --> Type_Struct
    Type --> Type_Control
    
    Expression --> Operation
    Expression --> PathExpr
    Expression --> Member
    Expression --> MethodCall
    
    Statement --> AssignStmt
    Statement --> BlockStmt
    Statement --> IfStmt
    
    Declaration --> P4Program
    Declaration --> P4Parser
    Declaration --> P4Control
    Declaration --> P4Action
    Declaration --> P4Table
```

All IR nodes inherit from `IR::Node` which provides:
- Unique node ID (`id` field) [ir/node.h:81]()
- Source location information (`srcInfo` field) [ir/node.h:81]()
- Visitor dispatch mechanism (`apply()` method) [ir/node.h:93]()
- Child traversal (`visit_children()` method) [ir/node.h:122]()
- Equality and hashing operators [ir/node.h:113-117]()

**Sources:** [ir/node.h:43-120]()

### Generated Code Structure

The `ir-generator` produces for each IR class:

| Generated Method | Purpose |
|-----------------|---------|
| `operator==` | Structural equality comparison |
| `equiv()` | Semantic equivalence (ignores node IDs) |
| `toString()` | Human-readable string representation |
| `visit_children()` | Visitor traversal of child nodes |
| `validate()` | Runtime consistency checks |
| `toJSON()` | JSON serialization |
| Constructor | Initializes all fields |

**Sources:** [tools/ir-generator/methods.cpp:28-66](), [ir/node.h:113-117]()

## Visitor Pattern Framework

P4C uses an extensive visitor pattern to traverse and transform the IR tree. The framework provides multiple visitor types optimized for different use cases.

```mermaid
graph TB
    VisitorBase["Visitor<br/>(Abstract Base)<br/>apply_visitor()<br/>init_apply()<br/>end_apply()"]
    
    Inspector["Inspector<br/>(Read-only)<br/>preorder()<br/>postorder()<br/>Returns: void"]
    
    Modifier["Modifier<br/>(In-place)<br/>preorder()<br/>postorder()<br/>Returns: void<br/>Clone-on-write"]
    
    Transform["Transform<br/>(Replacement)<br/>preorder()<br/>postorder()<br/>Returns: IR::Node*"]
    
    CFVisitor["ControlFlowVisitor<br/>(Data-flow)<br/>flow_merge()<br/>flow_clone()"]
    
    PassMgr["PassManager<br/>Orchestrates sequences"]
    
    VisitorBase --> Inspector
    VisitorBase --> Modifier
    VisitorBase --> Transform
    VisitorBase --> CFVisitor
    
    Inspector -.used by.-> PassMgr
    Modifier -.used by.-> PassMgr
    Transform -.used by.-> PassMgr
```

**Sources:** [ir/visitor.h:75-224](), [ir/visitor.cpp:47-250]()

### Visitor Types

| Visitor Type | Mutability | Return Type | Use Case |
|-------------|-----------|-------------|----------|
| `Inspector` | Read-only | `void` | Analysis, information gathering, validation |
| `Modifier` | In-place | `void` | Small modifications, updates existing nodes |
| `Transform` | Replacement | `const IR::Node*` | Major transformations, node replacement |
| `ControlFlowVisitor` | Read-only | `void` | Data-flow analysis with merge points |

**Key Concepts:**

- **Clone-on-write**: `Modifier` automatically clones nodes when modifications are detected [ir/visitor.cpp:120]()
- **Visit order**: `preorder()` executes before children, `postorder()` after children [ir/visitor.h:340-445]()
- **Pruning**: Calling `prune()` in `preorder()` skips child traversal [ir/visitor.h:340-445]()
- **Context tracking**: `getContext()` provides access to ancestor nodes during traversal [ir/visitor.h:57-69]()
- **visitDagOnce**: Controls whether shared nodes are visited once or multiple times [ir/visitor.cpp:85]()

**Sources:** [ir/visitor.h:57-69](), [ir/visitor.cpp:85-120]()

### Visitor State Tracking

The `Visitor::ChangeTracker` class tracks visitation state for each node:

```mermaid
graph LR
    New["New<br/>Never seen"]
    Busy["Busy<br/>Currently visiting"]
    Done["Done<br/>Visit complete"]
    Revisit["Revisit<br/>Visit again"]
    
    New -->|"start()"| Busy
    Busy -->|"finish()"| Done
    Done -->|"revisit_visited()"| Revisit
    Revisit -->|"start()"| Busy
```

This enables:
- Detection of node changes (structural or semantic) [ir/visitor.cpp:111-134]()
- Prevention of infinite loops in cyclic graphs [ir/visitor.cpp:89]()
- Caching of results for DAG nodes [ir/visitor.cpp:185-189]()
- Controlled re-visitation when needed [ir/visitor.cpp:146-155]()

**Sources:** [ir/visitor.cpp:59-156]()

## Pass Management System

The `PassManager` class orchestrates sequences of transformation passes, providing:

- Sequential execution of multiple passes [ir/visitor.h:500-580]()
- Automatic iteration until fixpoint (via `PassRepeated`) [ir/visitor.h:500-580]()
- Conditional execution (via `PassIf`) [ir/visitor.h:500-580]()
- Backtracking on errors [ir/visitor.h:500-580]()
- Debug hooks and profiling [ir/visitor.h:78-94]()

```mermaid
graph TB
    PassMgr["PassManager<br/>addPasses()<br/>setName()"]
    
    PassRepeated["PassRepeated<br/>Iterate until no changes"]
    PassIf["PassIf<br/>Conditional execution"]
    VisitFunctor["VisitFunctor<br/>Lambda as visitor"]
    
    V1["Visitor/Transform 1"]
    V2["Visitor/Transform 2"]
    V3["Visitor/Transform 3"]
    
    PassMgr -->|contains| V1
    PassMgr -->|contains| V2
    PassMgr -->|contains| V3
    
    PassMgr -.uses.-> PassRepeated
    PassMgr -.uses.-> PassIf
    PassMgr -.uses.-> VisitFunctor
```

**Example Pass Sequence:**
```cpp
PassManager passes({
    new P4::ClearTypeMap(&typeMap),
    new P4::TypeInference(&refMap, &typeMap, false),
    new P4::ApplyTypesToExpressions(&typeMap),
    new P4::ResolveReferences(&refMap, true),
});
```

**Sources:** [frontends/p4/frontend.cpp:193-213]()

### Pass Execution Flow

1. `PassManager::init_apply()` - Initialize profiling, prepare passes [ir/visitor.cpp:300-305]()
2. For each pass:
   - Call pass's `init_apply()` [ir/visitor.cpp:310]()
   - Execute pass on IR tree [ir/visitor.cpp:311]()
   - Call pass's `end_apply()` [ir/visitor.cpp:312]()
3. `PassManager::end_apply()` - Finalize profiling, cleanup [ir/visitor.cpp:315-319]()

**PassRepeated Behavior:**
- Executes contained pass repeatedly [ir/visitor.cpp:400-401]()
- Stops when pass reports no changes (`apply_visitor()` returns same node) [ir/visitor.cpp:402-403]()
- Useful for optimization passes that need multiple iterations to converge [ir/visitor.cpp:400-401]()

**Sources:** [ir/visitor.cpp:300-450]()

## Compiler Pipeline Stages

### Frontend

The frontend transforms P4 source code into a typed, semantically-validated IR tree.

**Key Frontend Classes:**
- `P4Parser` / `P4Lexer` - Parse P4-16 source ([frontends/parsers/p4/p4parser.ypp]())
- `V1::V1Parser` / `V1Lexer` - Parse P4-14 source ([frontends/parsers/v1/v1parser.ypp]())
- `Converter` - Convert P4-14 to P4-16 IR
- `TypeChecking` - Orchestrate type inference and reference resolution [frontends/p4/frontend.cpp:185]()
- `TypeInferenceBase` - Bidirectional type inference algorithm
- `ReferenceMap` - Maps `IR::Path` to declarations
- `TypeMap` - Maps `IR::Expression` to types

**Frontend Output:** A fully-typed `IR::P4Program` where every expression has a resolved type, and every reference points to its declaration.

**Sources:** [frontends/p4/frontend.cpp:185-213]()

### Midend

The midend applies target-independent optimizations and transformations.

**Common Midend Passes:**
- `EliminateNewtype` - Remove newtype wrappers
- `ConvertEnums` - Lower enum types
- `SimplifyControlFlow` - Remove dead code, simplify conditionals
- `CopyStructures` - Expand struct copies to field-wise copies
- `LocalCopyPropagation` - Propagate local variable values [midend/local_copyprop.cpp:1-100]()
- `EvaluatorPass` - Instantiate generic types and evaluate constructors

**Midend Output:** `IR::ToplevelBlock` - An instantiated program ready for backend translation.

**Sources:** [midend/local_copyprop.cpp:1-100](), [frontends/p4/frontend.cpp:40-79]()

### Backend

Backends translate the `IR::ToplevelBlock` into target-specific representations.

**Available Backends:**
- `backends/bmv2` - BMv2 JSON for behavioral model [README.md:72]()
- `backends/ebpf` - eBPF C code for Linux kernel/XDP [README.md:76]()
- `backends/dpdk` - DPDK assembly and context JSON [README.md:74]()
- `backends/p4test` - Testing backend (pretty-prints P4) [README.md:80]()
- `backends/tc` - Linux Traffic Control eBPF

Each backend defines:
- Architecture model (e.g., v1model, PSA, PNA)
- Translation from IR to target code
- Runtime support libraries
- Test harnesses

**Sources:** [README.md:71-85](), [CMakeLists.txt:37-46]()

## Serialization

The IR can be serialized to/from JSON for:
- Debugging and inspection
- Caching compilation results
- Tool interoperability
- Testing

**Key Classes:**
- `JSONGenerator` - Converts IR tree to JSON [ir/json_generator.h:39-65]()
- `JSONLoader` - Reconstructs IR tree from JSON [ir/json_loader.h:1-50]()
- Node deduplication via `node_refs` tracking

**JSON Structure:**
```json
{
  "Node_ID": 12345,
  "Node_Type": "P4Program",
  "declarations": [
    { "Node_ID": 12346, "Node_Type": "P4Control", ... }
  ]
}
```

**Sources:** [ir/json_generator.h:39-65](), [ir/json_loader.h:1-50]()

## Summary

P4C's architecture is built around:

1.  **Declarative IR Definition**: `.def` files specify IR structure, `ir-generator` produces C++ code
2.  **Visitor-Based Traversal**: Multiple visitor types enable flexible IR analysis and transformation
3.  **Pass Management**: `PassManager` orchestrates sequences of transformation passes
4.  **Layered Pipeline**: Frontend → Midend → Backend, connected by the IR
5.  **Serialization**: JSON I/O enables debugging, caching, and tool integration

This architecture provides:
-   **Modularity**: Easy to add new passes, backends, or IR node types
-   **Maintainability**: Generated code reduces boilerplate
-   **Flexibility**: Multiple visitor types suit different use cases
-   **Extensibility**: Backends can extend IR with custom node types

For detailed information on specific subsystems, see the related pages:
-   [IR Structure](#3.1) - IR node definitions and organization
-   [Visitor Pattern](#3.2) - Visitor mechanics and best practices
-   [Pass Manager](#3.3) - Pass orchestration details
-   [Frontend](#4) - Parsing and type checking
-   [Frontend Pipeline](#4.5) - Midend transformation passes
-   [Backends](#5) - Backend implementations

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/common/options.h](backends/bmv2/common/options.h)
- [backends/bmv2/pna_nic/options.cpp](backends/bmv2/pna_nic/options.cpp)
- [backends/bmv2/portable_common/options.cpp](backends/bmv2/portable_common/options.cpp)
- [backends/bmv2/psa_switch/options.h](backends/bmv2/psa_switch/options.h)
- [backends/bmv2/simple_switch/options.h](backends/bmv2/simple_switch/options.h)
- [backends/dpdk/options.cpp](backends/dpdk/options.cpp)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/ebpfOptions.cpp](backends/ebpf/ebpfOptions.cpp)
- [backends/ebpf/ebpfOptions.h](backends/ebpf/ebpfOptions.h)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/tofino/bf-p4c/bf-p4c-options.cpp](backends/tofino/bf-p4c/bf-p4c-options.cpp)
- [backends/tofino/bf-p4c/bf-p4c-options.h](backends/tofino/bf-p4c/bf-p4c-options.h)
- [backends/tofino/bf-p4c/driver/barefoot.py](backends/tofino/bf-p4c/driver/barefoot.py)
- [backends/tofino/bf-p4c/driver/p4c.tofino.cfg](backends/tofino/bf-p4c/driver/p4c.tofino.cfg)
- [backends/tofino/bf-p4c/driver/p4c.tofino2.cfg](backends/tofino/bf-p4c/driver/p4c.tofino2.cfg)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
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
- [frontends/common/options.cpp](frontends/common/options.cpp)
- [frontends/common/options.h](frontends/common/options.h)
- [frontends/common/parser_options.cpp](frontends/common/parser_options.cpp)
- [frontends/common/parser_options.h](frontends/common/parser_options.h)
- [lib/options.cpp](lib/options.cpp)
- [lib/options.h](lib/options.h)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/driver/p4c.in](tools/driver/p4c.in)
- [tools/driver/p4c_src/__init__.py](tools/driver/p4c_src/__init__.py)
- [tools/driver/p4c_src/config.py](tools/driver/p4c_src/config.py)
- [tools/driver/p4c_src/driver.py](tools/driver/p4c_src/driver.py)
- [tools/driver/p4c_src/main.py](tools/driver/p4c_src/main.py)
- [tools/driver/p4c_src/p4c.bmv2.cfg](tools/driver/p4c_src/p4c.bmv2.cfg)
- [tools/driver/p4c_src/p4c.dpdk.cfg](tools/driver/p4c_src/p4c.dpdk.cfg)
- [tools/driver/p4c_src/p4c.ebpf.cfg](tools/driver/p4c_src/p4c.ebpf.cfg)
- [tools/driver/p4c_src/util.py](tools/driver/p4c_src/util.py)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)

</details>





## Purpose and Scope

This page provides instructions for installing, building, and running the P4C compiler. It covers installation from both packaged distributions and source code, platform-specific dependencies, build system configuration, and basic usage examples. For detailed information about the build system architecture, see [Build System](#2). For backend-specific configuration and usage, see [Backends](#5).

## What is P4C

P4C is the reference compiler for the P4 programming language, supporting both P4-14 and P4-16 specifications. It implements a modular architecture with a shared frontend and midend that can be combined with target-specific backends. The compiler translates P4 programs into target-specific output formats such as JSON configurations, C code, or assembly.
Sources: [README.md:55-67]()

P4C includes several production-ready backends:
*   **p4c-bm2-ss**: can be used to target the P4 `simple_switch` written using the [BMv2 behavioral model](https://github.com/p4lang/behavioral-model).
*   **p4c-dpdk**: can be used to target the [DPDK software switch (SWX) pipeline](https://doc.dpdk.org/guides/rel_notes/release_20_11.html).
*   **p4c-ebpf**: can be used to generate C code which can be compiled to [eBPF](https://en.wikipedia.org/wiki/Berkeley_Packet_Filter) and then loaded in the Linux kernel. The eBPF backend currently implements three architecture models: [ebpf_model.p4 for packet filtering, xdp_model.p4 for XDP](./backends/ebpf/README.md) and [the fully-featured PSA (Portable Switch Architecture) model](./backends/ebpf/psa/README.md).
*   **p4test**: a source-to-source P4 translator which can be used for testing, learning compiler internals and debugging.
*   **p4c-graphs**: can be used to generate visual representations of a P4 program; for now it only supports generating graphs of top-level control flows.
*   **p4c-ubpf**: can be used to generate eBPF code that runs in user-space.
*   **p4tools**: a platform for P4 test utilities, including a test-case generator for P4 programs.
Sources: [README.md:71-85]()

## Installation Options

### Packaged Versions

P4C has package support for several Ubuntu and Debian distributions.
Sources: [README.md:156-158]()

**Ubuntu Installation:**

```bash
source /etc/lsb-release
echo "deb http://download.opensuse.org/repositories/home:/p4lang/xUbuntu_${DISTRIB_RELEASE}/ /" | sudo tee /etc/apt/sources.list.d/home:p4lang.list
curl -fsSL https://download.opensuse.org/repositories/home:p4lang/xUbuntu_${DISTRIB_RELEASE}/Release.key | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/home_p4lang.gpg > /dev/null
sudo apt-get update
sudo apt install p4lang-p4c
```
Sources: [README.md:161-170]()

**Debian 11 Installation:**

```bash
echo 'deb https://download.opensuse.org/repositories/home:/p4lang/Debian_11/ /' | sudo tee /etc/apt/sources.list.d/home:p4lang.list
curl -fsSL https://download.opensuse.org/repositories/home:p4lang/Debian_11/Release.key | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/home_p4lang.gpg > /dev/null
sudo apt update
sudo apt install p4lang-p4c
```
Sources: [README.md:173-181]()

### Building from Source

For development or when packages are unavailable, P4C can be built from source using CMake.

**Quick Start:**

```bash
git clone https://github.com/p4lang/p4c.git
cd p4c
# Install dependencies (see platform-specific sections below)
mkdir build
cd build
cmake ..
make -j4
make -j4 check
sudo make install
```
Sources: [README.md:190-261]()

## Dependencies

P4C requires C++17 compiler support (GCC 9.1+ or Clang 6.0+), CMake 3.16.3+, and various libraries. Python 3 with `uv` is used for dependency management and testing.
Sources: [README.md:263-291]()

```mermaid
graph TB
    subgraph "Core Dependencies"
        CMake["CMake 3.16.3+"]
        Compiler["C++17 Compiler<br/>(GCC 9.1+ or Clang 6.0+)"]
        Python["Python 3 + uv"]
        Flex["GNU Flex"]
        Bison["GNU Bison 3.1+"]
        Git["git"]
    end
    
    subgraph "Required Libraries"
        Boost["Boost<br/>(iostreams, graph)"]
        BDWGC["Boehm-Weiser GC"]
        Protobuf["Protobuf 3.25.3+"]
        Abseil["Abseil LTS 20240116.1"]
    end
    
    subgraph "Backend-Specific"
        EBPF_Deps["eBPF: libpcap, libelf,<br/>zlib, clang, llvm"]
        BMV2_Deps["BMv2: libgc, libgmp,<br/>libnanomsg, python3-dev"]
        DPDK_Deps["DPDK: protobuf,<br/>netaddr (Python)"]
        P4TC_Deps["P4TC: libmnl, bridge-utils,<br/>virtme-ng, clang-15"]
    end
    
    CMake --> Compiler
    CMake --> Python
    Python --> Testing["Test Framework<br/>(scapy, nnpy)"]
    
    Compiler --> Boost
    Compiler --> BDWGC
    Compiler --> Protobuf
    Compiler --> Abseil
    
    Boost --> BackendBuild["Backend Compilation"]
    BDWGC --> MemMgmt["Memory Management"]
    Protobuf --> ControlPlane["P4Runtime Generation"]
    
    EBPF_Deps --> BackendBuild
    BMV2_Deps --> BackendBuild
    DPDK_Deps --> BackendBuild
    P4TC_Deps --> BackendBuild
```
Sources: [README.md:263-291](), [CMakeLists.txt:202-248]()

### Ubuntu Dependencies

Install core dependencies on Ubuntu 22.04:

```bash
sudo apt-get install bison \
          build-essential \
          ccache \
          flex \
          ninja-build \
          g++ \
          git \
          lld \
          libboost-dev \
          libboost-graph-dev \
          libboost-iostreams-dev \
          libfl-dev \
          pkg-config \
          python3 \
          python3-pip \
          python3-setuptools \
          tcpdump
```
Sources: [tools/ci-build.sh:97-113]()

Install Python dependency manager:

```bash
sudo apt-get install -y python3-venv curl
curl -LsSf https://astral.sh/uv/0.6.12/install.sh | sh
export PATH="${PATH}:$HOME/.local/bin"
uv sync
uv tool update-shell
```
Sources: [tools/ci-build.sh:122-128]()

**Protobuf and Abseil:** P4C uses CMake's `FetchContent` to automatically download and build Protobuf 3.25.3 and Abseil LTS 20240116.1. To use system-provided versions instead:

```bash
# For system Protobuf
cmake -DP4C_USE_PREINSTALLED_PROTOBUF=ON ..

# For system Abseil  
cmake -DP4C_USE_PREINSTALLED_ABSEIL=ON ..
```
Sources: [README.md:339-350]()

### Fedora Dependencies

Install dependencies on Fedora:

```bash
sudo dnf install -y -q \
    awk \
    automake \
    bison \
    boost-devel \
    boost-filesystem \
    boost-graph \
    boost-iostreams \
    boost-program-options \
    boost-test \
    boost-thread \
    ccache \
    clang-15 \
    cmake \
    cpp \
    elfutils-libelf-devel \
    flex \
    g++ \
    git \
    gmp-devel \
    grpc-devel \
    grpc-plugins \
    iproute \
    iptables-legacy \
    jsoncpp-devel \
    libevent-devel \
    libfl-devel \
    libpcap-devel \
    libtool \
    llvm \
    make \
    nanomsg-devel \
    net-tools \
    openssl-devel \
    pkg-config \
    procps-ng \
    python3 \
    python3-devel \
    python3-pip \
    python3-virtualenv \
    python3-thrift \
    uv \
    curl \
    readline-devel \
    tcpdump \
    thrift-devel \
    valgrind \
    zlib-devel \
    glibc-devel.i686 \
    ninja-build \
    xxhash-devel
```
Sources: [tools/install_fedora_deps.sh:17-67]()

```bash
uv sync
```
Sources: [tools/install_fedora_deps.sh:70-70]()

### macOS Dependencies

Install Homebrew (if not present), then install dependencies:

```bash
# Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install autoconf automake ccache cmake jsoncpp libtool \
    openssl coreutils bison grep ninja virtualenv uv \
    libevent nanomsg thrift xxhash \
    boost@1.85
```
Sources: [tools/install_mac_deps.sh:36-51]()

```bash
# Link Boost
brew link boost@1.85
```
Sources: [tools/install_mac_deps.sh:57-57]()

```bash
# Add bison to PATH
echo 'export PATH="$(brew --prefix bison)/bin:$PATH"' >> ~/.bash_profile
source ~/.bash_profile
```
Sources: [tools/install_mac_deps.sh:61-69]()

```bash
# Set up Python dependencies
uv sync
```
Sources: [tools/install_mac_deps.sh:72-72]()

## Building P4C

### Build System Overview

```mermaid
graph LR
    subgraph "Source Files"
        P4CSrc["p4c/<br/>Source Tree"]
        IRDef["ir/*.def<br/>IR Definitions"]
        FrontendSrc["frontends/"]
        BackendSrc["backends/"]
    end
    
    subgraph "Build Directory"
        BuildDir["build/"]
        CMakeCache["CMakeCache.txt"]
        Makefiles["Generated Makefiles"]
    end
    
    subgraph "CMake Configuration"
        CMakeLists["CMakeLists.txt"]
        Options["Build Options<br/>-DENABLE_BMV2<br/>-DENABLE_EBPF<br/>-DCMAKE_BUILD_TYPE"]
    end
    
    subgraph "Generated Artifacts"
        IRGen["ir-generated.h/cpp<br/>(from ir-generator)"]
        Libraries["libp4ctoolkit.a<br/>libir.a<br/>libfrontend.a<br/>libmidend.a"]
        Backends["p4c-bm2-ss<br/>p4c-dpdk<br/>p4c-ebpf<br/>p4c-pna-p4tc"]
        Driver["p4c<br/>(Python driver)"]
    end
    
    subgraph "Installation"
        BinDir["/usr/local/bin/<br/>Executables"]
        ShareDir["/usr/local/share/p4c/<br/>Headers & Configs"]
    end
    
    P4CSrc --> CMakeLists
    CMakeLists --> Options
    Options --> BuildDir
    BuildDir --> CMakeCache
    CMakeCache --> Makefiles
    
    IRDef --> IRGen
    IRGen --> Libraries
    FrontendSrc --> Libraries
    Libraries --> Backends
    
    Backends --> BinDir
    Driver --> BinDir
    P4CSrc --> ShareDir
```
Sources: [CMakeLists.txt:1-664](), [README.md:201-261]()

### CMake Configuration Options

The build system provides numerous configuration options. Common options include:

| Option | Default | Description |
|--------|---------|-------------|
| `CMAKE_BUILD_TYPE` | Release | Build type: Release or Debug |
| `CMAKE_INSTALL_PREFIX` | /usr/local | Installation directory |
| `ENABLE_BMV2` | ON | Enable BMv2 backend |
| `ENABLE_EBPF` | ON | Enable eBPF backend |
| `ENABLE_DPDK` | ON | Enable DPDK backend |
| `ENABLE_P4TC` | ON | Enable P4TC backend |
| `ENABLE_UBPF` | ON | Enable uBPF backend |
| `ENABLE_P4TEST` | ON | Enable p4test backend |
| `ENABLE_P4C_GRAPHS` | ON | Enable graphs backend |
| `ENABLE_GTESTS` | ON | Enable GTest unit tests |
| `ENABLE_GC` | ON | Enable garbage collector |
| `ENABLE_WERROR` | OFF | Treat warnings as errors |
| `CMAKE_UNITY_BUILD` | OFF | Enable unity builds for faster compilation |
Sources: [CMakeLists.txt:34-70](), [README.md:209-242]()

### Build Process

```mermaid
graph TB
    Start["mkdir build && cd build"]
    
    subgraph "Configuration Phase"
        CMakeConfig["cmake .. [options]"]
        FetchDeps["FetchContent Downloads<br/>Protobuf, Abseil, GTest"]
        FindDeps["Find System Libraries<br/>Boost, GC, Flex, Bison"]
        GenMakefiles["Generate Makefiles"]
    end
    
    subgraph "Compilation Phase"
        IRGenerator["Build ir-generator<br/>(tools/ir-generator/)"]
        GenIR["Generate IR Classes<br/>(ir-generated.h/cpp)"]
        BuildLibs["Build Core Libraries<br/>p4ctoolkit, ir, frontend, midend"]
        BuildBackends["Build Backend Executables<br/>p4c-bm2-ss, p4c-ebpf, etc."]
        BuildDriver["Link p4c Driver<br/>(tools/driver/)"]
    end
    
    subgraph "Testing Phase"
        RunTests["make check<br/>(CTest execution)"]
        STFTests["STF Tests<br/>(run-*-test.py)"]
        GTests["GTest Unit Tests"]
    end
    
    subgraph "Installation Phase"
        Install["sudo make install"]
        InstallBin["Install to bin/"]
        InstallHeaders["Install to share/p4c/"]
    end
    
    Start --> CMakeConfig
    CMakeConfig --> FetchDeps
    FetchDeps --> FindDeps
    FindDeps --> GenMakefiles
    
    GenMakefiles --> IRGenerator
    IRGenerator --> GenIR
    GenIR --> BuildLibs
    BuildLibs --> BuildBackends
    BuildBackends --> BuildDriver
    
    BuildDriver --> RunTests
    RunTests --> STFTests
    RunTests --> GTests
    
    BuildDriver --> Install
    Install --> InstallBin
    Install --> InstallHeaders
```

**Standard Build:**

```bash
cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
make -j$(nproc) check
sudo make install
```
Sources: [README.md:201-261]()

**Development Build with Debug Symbols:**

```bash
cmake .. \
  -DCMAKE_BUILD_TYPE=Debug \
  -DENABLE_WERROR=ON \
  -DENABLE_GTESTS=ON
make -j$(nproc)
```
Sources: [tools/ci-build.sh:329-333]()

**Minimal Build (Frontend/Midend Only):**

```bash
cmake .. \
  -DENABLE_BMV2=OFF \
  -DENABLE_EBPF=OFF \
  -DENABLE_DPDK=OFF \
  -DENABLE_P4TC=OFF \
  -DENABLE_UBPF=OFF \
  -DENABLE_P4C_GRAPHS=OFF
make -j$(nproc)
```
Sources: [tools/ci-build.sh:358-364]()

### Docker Build

A `Dockerfile` is provided that encapsulates the entire build process:

```bash
docker build -t p4c .
```
Sources: [Dockerfile:1-56]()

The Docker build delegates to `tools/ci-build.sh`, which handles dependency installation and compilation. Build arguments can be passed to customize the build:

```bash
docker build -t p4c \
  --build-arg MAKEFLAGS=-j8 \
  --build-arg ENABLE_WERROR=ON \
  --build-arg IMAGE_TYPE=test \
  .
```
Sources: [Dockerfile:1-56](), [tools/ci-build.sh:1-378]()

## Basic Usage

### P4C Driver

The `p4c` Python driver provides a unified interface to all backends. It automatically selects the appropriate backend executable based on `--target` and `--arch` options.
Sources: [tools/driver/p4c_src/main.py:189-210]()

```mermaid
graph LR
    subgraph "User Command"
        P4Src["program.p4"]
        CLI["p4c --target TARGET<br/>--arch ARCH<br/>program.p4"]
    end
    
    subgraph "Driver (tools/driver/p4c)"
        Driver["p4c Python Script"]
        Config["Backend Config<br/>(p4c_src/*.cfg)"]
    end
    
    subgraph "Backend Selection"
        BMV2["p4c-bm2-ss<br/>(--target bmv2)"]
        DPDK["p4c-dpdk<br/>(--target dpdk)"]
        EBPF["p4c-ebpf<br/>(--target ebpf)"]
        P4TC["p4c-pna-p4tc<br/>(--target pna-p4tc)"]
        P4Test["p4test<br/>(no backend)"]
    end
    
    subgraph "Output Files"
        JSON[".json<br/>(BMv2 config)"]
        CCode[".c<br/>(eBPF code)"]
        Spec[".spec<br/>(DPDK assembly)"]
        P4I[".p4i<br/>(Preprocessed)"]
        P4Info[".p4info.txt<br/>(P4Runtime)"]
    end
    
    CLI --> Driver
    Driver --> Config
    Config --> BMV2
    Config --> DPDK
    Config --> EBPF
    Config --> P4TC
    Config --> P4Test
    
    BMV2 --> JSON
    BMV2 --> P4I
    BMV2 --> P4Info
    EBPF --> CCode
    EBPF --> P4I
    DPDK --> Spec
    DPDK --> P4I
```
Sources: [README.md:80-146]()

### Sample Commands

**Compile P4-16 for BMv2:**

```bash
p4c --target bmv2 --arch v1model program.p4
```
Sources: [README.md:99-99]()

This generates:
*   `program.p4i` - Preprocessed source
*   `program.json` - BMv2 JSON configuration
Sources: [README.md:93-96]()

**Compile with P4Runtime Generation:**

```bash
p4c --target bmv2 --arch v1model \
  --p4runtime-files program.p4info.txt \
  program.p4
```
Sources: [README.md:110-110]()

This additionally generates:
*   `program.p4info.txt` - P4Info file for control plane API
Sources: [README.md:103-107]()

**Compile P4-14 Program:**

```bash
p4c --target bmv2 --arch v1model --std p4-14 legacy.p4
```
Sources: [README.md:100-100]()

**Check Syntax Only (No Backend):**

```bash
p4test program.p4
```
Sources: [README.md:134-134]()

**Auto-Translate P4-14 to P4-16:**

```bash
p4test --std p4-14 legacy.p4 --pp translated.p4
```
Sources: [README.md:126-126]()

**Generate Control Flow Graphs:**

```bash
p4c-graphs program.p4
dot -Tpdf ParserImpl.dot > ParserImpl.pdf
```
Sources: [README.md:142-152]()

### Command-Line Options

View available options:

```bash
p4c --help                 # General help
p4c --target-help          # Show supported target/arch pairs
p4c-bm2-ss --help         # Backend-specific options
```
Sources: [README.md:119-120]()

Common options:

| Option | Description |
|--------|-------------|
| `--target TARGET` | Backend target (bmv2, dpdk, ebpf, etc.) |
| `--arch ARCH` | Architecture (v1model, psa, pna) |
| `--std p4-14\|p4-16` | P4 language version |
| `-o FILE` | Output file name |
| `--p4runtime-files FILE` | Generate P4Runtime P4Info file |
| `-I DIR` | Add include directory |
| `-D MACRO` | Define preprocessor macro |
| `--Werror` | Treat warnings as errors |
Sources: [frontends/common/options.cpp:138-150](), [frontends/common/parser_options.cpp:81-85](), [frontends/common/parser_options.cpp:181-193](), [frontends/common/options.cpp:102-106]()

## Running Tests

P4C includes comprehensive test suites covering frontend, midend, and backend functionality.

### Test Execution

```bash
# Run all tests
make check

# Run tests for specific backend
make check-bmv2
make check-ebpf
make check-dpdk

# Run tests with custom flags
make check P4C_ARGS="-Xp4c=MY_CUSTOM_FLAG"

# Re-run failed tests only
make recheck
```
Sources: [README.md:606-662]()

Test results are stored in `Testing/Temporary/`. Expected failures are tracked in XFAIL files.
Sources: [README.md:650-651]()

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Definition"
        STFFiles[".stf Files<br/>(Simple Test Format)"]
        P4Files[".p4 Test Programs"]
        PTFFiles[".py PTF Tests"]
        GTestFiles["*_test.cpp<br/>(GTest Unit Tests)"]
    end
    
    subgraph "Test Registration (CMake)"
        P4CAddTests["p4c_add_tests()<br/>(P4CUtils.cmake)"]
        TestTargets["Generated .test Scripts"]
        CTestRegistry["CTest Test Database"]
    end
    
    subgraph "Test Drivers"
        RunBMV2["run-bmv2-test.py<br/>(STF execution)"]
        RunEBPF["run-ebpf-test.py<br/>(Network namespace)"]
        RunP4Test["run-p4-sample.py<br/>(Syntax checking)"]
        GTestRunner["GTest Runner"]
    end
    
    subgraph "Test Execution"
        CTest["ctest -j N<br/>(Parallel execution)"]
        SimpleSwitchCLI["simple_switch_CLI<br/>(BMv2 control)"]
        IPNetns["ip netns<br/>(eBPF isolation)"]
    end
    
    P4Files --> P4CAddTests
    STFFiles --> P4CAddTests
    P4CAddTests --> TestTargets
    TestTargets --> CTestRegistry
    
    CTestRegistry --> CTest
    CTest --> RunBMV2
    CTest --> RunEBPF
    CTest --> RunP4Test
    CTest --> GTestRunner
    
    RunBMV2 --> SimpleSwitchCLI
    RunEBPF --> IPNetns
    
    PTFFiles --> RunBMV2
    GTestFiles --> GTestRunner
```
Sources: [CMakeLists.txt:606-644]()

## Verifying Installation

After installation, verify P4C is working:

```bash
# Check installation
which p4c
p4c --version

# Check available backends
p4c --target-help

# Compile a simple program
cat > simple.p4 << 'EOF'
#include <core.p4>
#include <v1model.p4>

struct headers { }
struct metadata { }

parser MyParser(packet_in packet,
                out headers hdr,
                inout metadata meta,
                inout standard_metadata_t standard_metadata) {
    state start { transition accept; }
}

control MyVerifyChecksum(inout headers hdr, inout metadata meta) {
    apply { }
}

control MyIngress(inout headers hdr,
                  inout metadata meta,
                  inout standard_metadata_t standard_metadata) {
    apply { }
}

control MyEgress(inout headers hdr,
                 inout metadata meta,
                 inout standard_metadata_t standard_metadata) {
    apply { }
}

control MyComputeChecksum(inout headers hdr, inout metadata meta) {
    apply { }
}

control MyDeparser(packet_out packet, in headers hdr) {
    apply { }
}

V1Switch(
    MyParser(),
    MyVerifyChecksum(),
    MyIngress(),
    MyEgress(),
    MyComputeChecksum(),
    MyDeparser()
) main;
EOF

p4c --target bmv2 --arch v1model simple.p4

# Check outputs
ls simple.*
# Should show: simple.p4  simple.p4i  simple.json
```
Sources: [README.md:254-259]()

## Environment Configuration

### Python Environment

P4C uses `uv` for Python dependency management. The dependencies are defined in `pyproject.toml` and include test frameworks, formatters, and utilities:

```bash
# Synchronize Python environment
uv sync

# Activate the virtual environment (optional)
source .venv/bin/activate
```
Sources: [tools/ci-build.sh:122-128]()

### Git Configuration

For contributors, set up git hooks and ignore formatting commits:

```bash
# Ignore formatting commits in git blame
git config blame.ignoreRevsFile .git-blame-ignore-revs

# Install pre-commit hooks (runs linters)
./tools/install_git_hooks.sh
```
Sources: [README.md:494-501]()

## Troubleshooting

### Common Build Issues

**CMake version too old:**
```bash
# Ubuntu 18.04: Install newer CMake via pip
uv pip install cmake==3.16.3
```
Sources: [tools/ci-build.sh:143-144]()

**Bison version too old:**
```bash
# macOS: Force link newer bison
brew link --force bison
```
Sources: [tools/install_mac_deps.sh:57-57]()

**Protobuf version conflicts:**
P4C fetches Protobuf 3.25.3 automatically. To use system Protobuf, it must be version 3.0 or higher:
```bash
cmake -DP4C_USE_PREINSTALLED_PROTOBUF=ON ..
```
Sources: [README.md:339-350]()

**Out of memory during compilation:**
Reduce parallel jobs or enable unity builds:
```bash
make -j2  # Instead of -j$(nproc)
# Or
cmake -DCMAKE_UNITY_BUILD=ON ..
```
Sources: [CMakeLists.txt:134-146]()

## Next Steps

*   **Architecture Overview**: See [Architecture](#1.1) for P4C's compiler design and data flow
*   **Build System Details**: See [CMake Build System](#2.1) for advanced build configuration
*   **IR System**: See [Intermediate Representation (IR)](#3) for understanding the IR framework
*   **Frontend Details**: See [Frontend](#4) for parsing and type checking internals
*   **Backend Development**: See [Backends](#5) for backend-specific documentation
*   **P4Runtime**: See [P4Runtime Serialization](#6.1) for control plane API generation

For additional resources:
*   P4 language specifications: https://p4.org/specs
*   P4 tutorials: https://github.com/p4lang/tutorials
*   Community chat: https://p4lang.zulipchat.com/
*   Issue tracker: https://github.com/p4lang/p4c/issues
Sources: [README.md:721-741]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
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
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)

</details>



This page documents the build configuration, dependency management, and test framework integration used in P4C. It provides a high-level overview of the build architecture, options, dependency acquisition, library organization, IR generation integration, testing infrastructure, CI/CD orchestration, backend registration, linter integration, and installation/packaging workflows.

Details and technical specifics about each topic are covered in dedicated child pages:

- [CMake Build System](#2.1) — Primary CMake-based build system including configuration options, backend registration, and test integration
- [Bazel Build System](#2.2) — Alternative Bazel build system support
- [CI/CD Pipeline](#2.3) — Continuous integration with ci-build.sh, GitHub Actions, Docker, and dependency installation

---

## Overview

P4C adopts a primarily CMake-based build system, with optional Bazel support. The build system handles compiling the core libraries, registering backends, resolving dependencies across platforms (Ubuntu, Fedora, macOS), managing tests and linters, and packaging/installing releases.

Key responsibilities of the build system include:

- Multi-platform build configuration
- Dependency downloading and building using CMake FetchContent
- Layered library compilation: core utilities, IR, frontend, midend, backends
- Backend build and test registration
- Generating IR code from declarative `.def` files
- Test framework integration using CTest and backend-specific drivers
- Installation targets and packaging, including Debian packages
- CI/CD orchestration via scripts and Docker

For backend-specific build details and test framework usage, see child pages linked above.

Sources: [README.md:534-677](), [CMakeLists.txt:1-664]()

---

## Build Configuration Structure

The entire build system is orchestrated via the root `CMakeLists.txt` supported by modular CMake scripts:

```mermaid
graph TB
    subgraph "Root Configuration"
        RootCMake["CMakeLists.txt<br/>Project setup<br/>Options definition"]
        ConfigH["config.h.cmake<br/>Platform detection<br/>Feature flags"]
        BootstrapSh["bootstrap.sh<br/>Initial setup<br/>CMake invocation"]
    end
    
    subgraph "CMake Modules"
        P4CUtils["P4CUtils.cmake<br/>p4c_add_tests()<br/>p4c_add_library()"]
        Protobuf["Protobuf.cmake<br/>p4c_obtain_protobuf()"]
        Abseil["Abseil.cmake<br/>p4c_obtain_abseil()"]
        BDWGC["BDWGC.cmake<br/>p4c_obtain_bdwgc()"]
        GoogleTest["GoogleTest.cmake<br/>p4c_obtain_googletest()"]
        Linters["Linters.cmake<br/>cpplint, clang-format"]
    end
    
    subgraph "Core Libraries"
        LibCMake["lib/CMakeLists.txt<br/>p4ctoolkit library"]
        IRCMake["ir/CMakeLists.txt<br/>IR generation<br/>ir-generated library"]
        FrontCMake["frontends/CMakeLists.txt<br/>frontend library"]
        MidCMake["midend/CMakeLists.txt<br/>midend library"]
    end
    
    subgraph "Backend Registration"
        BackendCMake["backends/*/CMakeLists.txt<br/>Backend executables<br/>Test registration"]
        BMV2["backends/bmv2/CMakeLists.txt"]
        EBPF["backends/ebpf/CMakeLists.txt"]
        DPDK["backends/dpdk/CMakeLists.txt"]
        P4TC["backends/tc/CMakeLists.txt"]
    end
    
    subgraph "Test Infrastructure"
        TestCMake["test/CMakeLists.txt<br/>GTest suites"]
        Driver["tools/driver/CMakeLists.txt<br/>p4c driver script"]
    end
    
    RootCMake --> ConfigH
    BootstrapSh --> RootCMake
    
    RootCMake --> P4CUtils
    RootCMake --> Protobuf
    RootCMake --> Abseil
    RootCMake --> BDWGC
    RootCMake --> GoogleTest
    RootCMake --> Linters
    
    RootCMake --> LibCMake
    RootCMake --> IRCMake
    RootCMake --> FrontCMake
    RootCMake --> MidCMake
    RootCMake --> Driver
    
    RootCMake --> BackendCMake
    BackendCMake --> BMV2
    BackendCMake --> EBPF
    BackendCMake --> DPDK
    BackendCMake --> P4TC
    
    RootCMake --> TestCMake
    
    P4CUtils --> BackendCMake
```

This hierarchy ensures modular compilation, clear dependency management, and integration of external dependencies.

Sources: [CMakeLists.txt:1-117](), [cmake/P4CUtils.cmake:1-122]()

---

## Build Options and Configuration

The root CMake configuration defines many options controlling compilation, optimization, backend enablement, and testing.

### Core Build Options

| Option                        | Default  | Description                      |
|-------------------------------|----------|--------------------------------|
| `CMAKE_BUILD_TYPE`             | Release  | Debug or Release build          |
| `CMAKE_INSTALL_PREFIX`         | /usr/local | Installation directory         |
| `ENABLE_GC`                   | ON       | Use Boehm garbage collector     |
| `ENABLE_GTESTS`               | ON       | Build and run GTest unit tests  |
| `ENABLE_WERROR`               | OFF      | Treat warnings as errors        |
| `CMAKE_UNITY_BUILD`           | OFF      | Unity build for faster compile  |
| `ENABLE_LTO`                  | OFF (ON for static) | Link time optimization    |

### Backend Enable Flags

| Backend Flag | Default | Description                    |
|--------------|---------|--------------------------------|
| `ENABLE_BMV2` | ON      | BMv2 behavioral model backend   |
| `ENABLE_EBPF` | ON      | eBPF kernel/XDP backend         |
| `ENABLE_DPDK` | ON      | DPDK software switch backend    |
| `ENABLE_P4TC` | ON      | P4 Traffic Control backend      |
| `ENABLE_UBPF` | ON      | User-space BPF backend          |
| `ENABLE_P4TEST` | ON     | Frontend test backend           |
| `ENABLE_P4C_GRAPHS` | ON | Graph visualization backend      |
| `ENABLE_TEST_TOOLS` | OFF | P4Tools test platform           |

### Static Build Options

For creating mostly static release binaries, two options are provided:

- `STATIC_BUILD_WITH_DYNAMIC_GLIBC=ON` links all except glibc statically
- `STATIC_BUILD_WITH_DYNAMIC_STDLIB=ON` links glibc and libstdc++ dynamically

These switch build parameters such as `BUILD_SHARED_LIBS`, Boost linkage, linker flags, and enable LTO.

Sources: [CMakeLists.txt:39-77](), [tools/ci-build.sh:49-62](), [README.md:210-242]()

---

## Dependency Management

The build installs system packages, downloads dependencies with FetchContent, and manages Python dependencies with `uv`.

```mermaid
graph TB
    subgraph "System Dependencies"
        SysPackages["System Packages<br/>apt-get/dnf/brew<br/>CMake, Flex, Bison<br/>Boost, Python3"]
    end
    
    subgraph "CMake FetchContent"
        FetchContent["FetchContent Module<br/>Automatic download<br/>Source integration"]
        
        ProtobufFC["Protobuf v3.25.3<br/>Required for P4Runtime"]
        AbseilFC["Abseil LTS 20240116.1<br/>Hash tables, utilities"]
        BDWGCFC["Boehm GC v8.2.6<br/>Memory management"]
        GTestFC["GoogleTest<br/>For unit tests"]
        P4RuntimeFC["P4Runtime proto<br/>Git submodule"]
        LibBPFFC["Libbpf v7.5.0<br/>eBPF backend"]
    end
    
    subgraph "Python Dependencies"
        UV["uv Package Manager<br/>uv sync"]
        VirtualEnv["Virtual Environment<br/>Isolated packages"]
    end
    
    subgraph "Optional Build Tools"
        LLVM["LLVM/Clang<br/>eBPF compilation<br/>Min 3.7.1"]
        Doxygen["Doxygen + Graphviz<br/>Documentation"]
        Linters["clang-format, cpplint<br/>black, isort"]
    end
    
    SysPackages --> FetchContent
    FetchContent --> ProtobufFC
    FetchContent --> AbseilFC
    FetchContent --> BDWGCFC
    FetchContent --> GTestFC
    FetchContent --> P4RuntimeFC
    FetchContent --> LibBPFFC
    
    SysPackages --> UV
    UV --> VirtualEnv
    
    SysPackages --> LLVM
    SysPackages --> Doxygen
    UV --> Linters
```

Dependencies are declared and downloaded automatically using CMake FetchContent modules such as `Protobuf.cmake`, `Abseil.cmake`, and `BDWGC.cmake`.

Python dependencies (e.g., `ply`, `scapy`, `nnpy`) are managed with the `uv` tool, described in `tools/ci-build.sh` and relevant scripts.

Sources: [CMakeLists.txt:203-247](), [tools/ci-build.sh:91-137]()

---

## Library Organization and Linking

P4C's core is organized into layered static libraries with clear dependencies. Backends link against these with additional backend-specific libraries.

```mermaid
graph LR
    subgraph "Core Libraries - P4C_LIBRARIES"
        P4CToolkit["libp4ctoolkit.a<br/>GC, bitvec, logging, options"]
        IR["libir.a<br/>IR base classes, visitor, json"]
        IRGenerated["ir-generated.o<br/>Auto-generated IR classes"]
        Frontend["libfrontend.a<br/>Parser, lexers, type checker"]
        Midend["libmidend.a<br/>Common midend passes"]
    end
    
    subgraph "Optional Libraries"
        ControlPlane["libcontrolplane.a<br/>P4Runtime serialization"]
    end
    
    subgraph "Backend Libraries"
        BackendsCommon["backends-common.a<br/>Shared backend code"]
        BMV2Backend["libbmv2backend.a<br/>BMv2 JSON generation"]
        PortableCommon["libportable-common.a<br/>PSA/PNA common code"]
    end
    
    subgraph "Backend Executables"
        P4CBM2SS["p4c-bm2-ss<br/>v1model compiler"]
        P4CBM2PSA["p4c-bm2-psa<br/>PSA compiler"]
        P4CEBPF["p4c-ebpf<br/>kernel/XDP backend"]
        P4CDPDK["p4c-dpdk<br/>DPDK SWX backend"]
        P4Test["p4test<br/>Frontend test backend"]
    end
    
    subgraph "External Dependencies - P4C_LIB_DEPS"
        Threads["Threads (pthread)"]
        Boost["Boost libraries"]
        BoostGraph["Boost Graph (optional)"]
        GC["Boehm GC (libgc)"]
        Abseil["Abseil(flat_hash_map/set)"]
        Protobuf["Protobuf (control plane)"]
    end
    
    P4CToolkit --> GC
    P4CToolkit --> Abseil
    P4CToolkit --> Boost
    P4CToolkit --> Threads
    
    IR --> P4CToolkit
    IRGenerated --> IR
    Frontend --> IR
    Frontend --> IRGenerated
    Midend --> Frontend
    
    ControlPlane --> Protobuf
    ControlPlane --> Midend
    
    BackendsCommon --> Midend
    BMV2Backend --> BackendsCommon
    BMV2Backend --> IRGenerated
    PortableCommon --> BMV2Backend
    
    P4CBM2SS --> BMV2Backend
    P4CBM2PSA --> PortableCommon
    P4CEBPF --> BackendsCommon
    P4CDPDK --> BackendsCommon
    P4Test --> Midend
    
    BoostGraph -.-> P4CToolkit
```

Each static library encapsulates logical compiler components, with dependencies injected bottom-up. Backends compile their own libraries and link in core libraries plus external dependencies.

Sources: [CMakeLists.txt:405-409](), [backends/bmv2/CMakeLists.txt:103-120]()

---

## IR Generation Integration

P4C’s IR classes are auto-generated from declarative `.def` files using a custom toolchain:

```mermaid
graph TB
    subgraph "IR Definition Files"
        BaseDef["ir/base.def<br/>Core Node, INode"]
        TypeDef["ir/type.def<br/>Type hierarchy"]
        ExprDef["ir/expression.def<br/>Expressions"]
        IRDef["ir/ir.def<br/>Program, declarations"]
        BackendDef["Backend .def files<br/>e.g. bmv2.def"]
    end
    
    subgraph "IR Generator Tool"
        IRGenYpp["tools/ir-generator/ir-generator.ypp<br/>Parser for .def"]
        IRGenTool["irgenerator executable"]
    end
    
    subgraph "Generated IR Files"
        GenCpp["ir-generated.cpp.tmp"]
        GenH["ir-generated.h.tmp"]
        GenMacro["gen-tree-macro.h.tmp"]
        FixupScript["irgen-fixup.awk<br/>Canonicalizes #line directives"]
        FinalCpp["ir-generated.cpp"]
        FinalH["ir-generated.h"]
        FinalMacro["gen-tree-macro.h"]
    end
    
    subgraph "Build Targets"
        IRGenTarget["irgenerator target"]
        GenIRTarget["genIR target<br/>Depends on irgenerator"]
        IRGenLib["ir-generated library"]
    end
    
    BaseDef --> IRGenTool
    TypeDef --> IRGenTool
    ExprDef --> IRGenTool
    IRDef --> IRGenTool
    BackendDef --> IRGenTool
    
    IRGenYpp --> IRGenTarget
    IRGenTarget --> IRGenTool
    
    IRGenTool --> GenCpp
    IRGenTool --> GenH
    IRGenTool --> GenMacro
    
    GenCpp --> FixupScript
    GenH --> FixupScript
    GenMacro --> FixupScript
    
    FixupScript --> FinalCpp
    FixupScript --> FinalH
    FixupScript --> FinalMacro
    
    FinalCpp --> GenIRTarget
    FinalH --> GenIRTarget
    FinalMacro --> GenIRTarget
    
    GenIRTarget --> IRGenLib
```

**Process**:
1. The `ir-generator` executable parses all `.def` files, including core and backend-specific extensions.
2. Generates temporary C++ files.
3. Runs an AWK script to normalize line markers for cleaner debugging.
4. Copies only if the output differs to avoid rebuilds.
5. Compiles into `ir-generated` object library.

Backends extend the IR by appending `.def` files to `IR_DEF_FILES` and adding other IR source files to `EXTENSION_IR_SOURCES`.

Sources: [CMakeLists.txt:516-560](), [backends/bmv2/CMakeLists.txt:101]()

---

## Test Framework Integration

Testing is implemented via CTest, with tests registered in CMake using custom macros. Each test corresponds to a shell script wrapper invoking a backend-specific driver.

```mermaid
graph TB
    subgraph "Test Registration Macros"
        P4CAddTests["p4c_add_tests(tag, driver,<br/>testsuites, xfails, args)"]
        P4CAddTestList["p4c_add_test_list(tag, driver,<br/>tests, xfails, args)"]
        P4CAddTestWithArgs["p4c_add_test_with_args(tag, driver,<br/>isXfail, alias, p4test, args)"]
    end
    
    subgraph "Test Discovery"
        FindTestNames["p4c_find_test_names()<br/>Expands glob patterns"]
        SanitizePath["p4c_sanitize_path()<br/>Absolute paths"]
    end
    
    subgraph "Test Scripts"
        TestScript["${tag}/${p4test}.test<br/>Shell wrapper"]
        TestContent["bash script:<br/>cd BUILD_DIR<br/>driver SRC_DIR args p4file"]
    end
    
    subgraph "CTest Integration"
        AddTest["add_test(NAME ${tag}/${alias})"]
        TestProperties["Labels, timeout, can mark XFAIL"]
    end
    
    subgraph "Test Targets"
        CheckAll["make check-all"]
        CheckTag["make check-${tag}"]
        RecheckAll["make recheck-all"]
        RecheckTag["make recheck-${tag}"]
    end
    
    subgraph "Test Drivers"
        BMV2Driver["run-bmv2-test.py"]
        EBPFDriver["run-ebpf-test.py"]
        P4TestDriver["run-p4-sample.py"]
    end
    
    P4CAddTests --> FindTestNames
    FindTestNames --> SanitizePath
    SanitizePath --> P4CAddTestList
    
    P4CAddTestList --> P4CAddTestWithArgs
    P4CAddTestWithArgs --> TestScript
    TestScript --> TestContent
    
    TestContent --> AddTest
    AddTest --> TestProperties
    
    TestProperties --> CheckAll
    TestProperties --> CheckTag
    TestProperties --> RecheckAll
    TestProperties --> RecheckTag
    
    BMV2Driver -.-> TestScript
    EBPFDriver -.-> TestScript
    P4TestDriver -.-> TestScript
```

**Macro Example** registering BMv2 tests:

```cmake
set(BMV2_V1MODEL_TEST_SUITES
  "${P4C_SOURCE_DIR}/testdata/p4_16_samples/*-bmv2.p4"
  "${P4C_SOURCE_DIR}/testdata/p4_14_samples/*.p4"
)
set(XFAIL_TESTS
  testdata/p4_16_samples/issue907-bmv2.p4
  testdata/p4_16_samples/issue986-bmv2.p4
)
p4c_add_tests("bmv2" ${BMV2_DRIVER} 
  "${BMV2_V1MODEL_TEST_SUITES}" 
  "${XFAIL_TESTS}")
```

The registered shell script wraps test execution, invoking the driver with appropriate arguments, allowing extensibility and consistent test invocation.

Sources: [cmake/P4CUtils.cmake:114-239](), [backends/bmv2/CMakeLists.txt:149-264]()

---

## CI/CD Build Orchestration

The build system is integrated into CI pipelines and Docker using `tools/ci-build.sh`, which performs environment detection, dependency installation, build configuration, compilation, and installation.

```mermaid
graph TB
    subgraph "Entry Points"
        CIBuildSh["tools/ci-build.sh<br/>Main CI build orchestration"]
        Dockerfile["Dockerfile<br/>Copies source, runs ci-build.sh"]
        GitHubActions["GitHub Actions workflows<br/>ci-test.yml, ci-validation.yml"]
    end
    
    subgraph "Platform Detection"
        LSBRelease["/etc/lsb-release<br/>Detect Ubuntu version"]
        InDocker["IN_DOCKER env var<br/>Skip sudo if set"]
    end
    
    subgraph "Dependency Installation"
        CoreDeps["Core packages<br/>bison, flex, boost, python3"]
        BMV2Deps["build_bmv2()<br/>Simple_switch packages"]
        EBPFDeps["build_ebpf()<br/>llvm, clang, libelf"]
        P4TCDeps["build_p4tc()<br/>libbpf, iproute2"]
        DPDKDeps["build_dpdk()<br/>protobuf, netaddr"]
    end
    
    subgraph "Build Configuration"
        CMakeFlags["CMake flags assembly<br/>Backend enables"]
        CompilerSetup["Compiler env variables<br/>CXXFLAGS optimization"]
        BuildGen["Build generator<br/>Makefiles or Ninja"]
    end
    
    subgraph "Build Execution"
        CMakeConfig["uv run cmake -B build<br/>With flags, generator"]
        CMakeBuild["uv run cmake --build build<br/>Parallel jobs"]
        CMakeInstall["sudo uv run cmake --install build"]
        CCacheStats["ccache -p -s<br/>Show cache stats"]
    end
    
    subgraph "Cleanup"
        TestImage["IMAGE_TYPE=test<br/>Keep sources/deps"]
        BuildImage["IMAGE_TYPE=build<br/>Clean sources/deps"]
    end
    
    CIBuildSh --> LSBRelease
    Dockerfile --> CIBuildSh
    GitHubActions --> CIBuildSh
    
    CIBuildSh --> InDocker
    LSBRelease --> CoreDeps
    
    CoreDeps --> BMV2Deps
    CoreDeps --> EBPFDeps
    CoreDeps --> P4TCDeps
    CoreDeps --> DPDKDeps
    
    BMV2Deps --> CMakeFlags
    EBPFDeps --> CMakeFlags
    P4TCDeps --> CMakeFlags
    DPDKDeps --> CMakeFlags
    
    CMakeFlags --> CompilerSetup
    CompilerSetup --> BuildGen
    BuildGen --> CMakeConfig
    
    CMakeConfig --> CMakeBuild
    CMakeBuild --> CMakeInstall
    CMakeInstall --> CCacheStats
    
    CCacheStats --> TestImage
    CCacheStats --> BuildImage
```

The script uses environment variables for customization such as backend enablement, build type, unity builds, and static linking.

Dependencies are installed conditionally per platform and backend enable flags.

Sources: [tools/ci-build.sh:1-378](), [Dockerfile:1-56]()

---

## Backend Registration and Testing

Backends follow a common pattern in their `CMakeLists.txt` files for IR extension, compilation, test registration, and installation.

Typical structure:

1. **IR Extension**: Append backend-specific `.def` files to `IR_DEF_FILES` for IR generation.

2. **Source Lint Registration**: Add backend source and Python files for linting with `add_cpplint_files()` and `add_black_files()`.

3. **Library and Executable Targets**:

```cmake
add_library(bmv2backend STATIC ${BMV2_BACKEND_COMMON_SRCS})
target_link_libraries(bmv2backend ir-generated frontend backends-common)

add_executable(p4c-bm2-ss ${BMV2_SIMPLE_SWITCH_SRCS})
target_link_libraries(p4c-bm2-ss bmv2backend ${P4C_LIBRARIES} ${P4C_LIB_DEPS})
add_dependencies(p4c-bm2-ss genIR frontend)
```

4. **Installation**:

```cmake
install(TARGETS p4c-bm2-ss
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/p4include
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY})
```

5. **Test Registration**: Backend tests registered using macros like `p4c_add_tests()` with driver scripts.

Sources: [backends/bmv2/CMakeLists.txt:1-301](), [backends/ebpf/CMakeLists.txt:1-255]()

Test drivers follow a consistent invocation pattern:

- Required arguments: root directory, P4 source file
- Optional arguments: STF test file, test directory, verbosity
- Test phases: compilation, STF parsing, backend-specific execution, output validation

Example:

```bash
run-bmv2-test.py /path/to/p4c testdata/basic-bmv2.p4 -tf testdata/basic-bmv2.stf
```

---

## Linter Integration

P4C enforces style compliance using several linters managed via CMake:

```mermaid
graph TB
    subgraph "File Registration"
        AddCpplint["add_cpplint_files(dir, files)"]
        AddClangFormat["add_clang_format_files(dir, files)"]
        AddBlack["add_black_files(dir, files)"]
    end
    
    subgraph "Global Properties"
        CpplintFiles["CPPLINT-files"]
        ClangFormatFiles["CLANG_FORMAT-files"]
        BlackFiles["BLACK-files"]
    end
    
    subgraph "Linter Tools"
        Cpplint["tools/cpplint.py<br/>Google C++ style"]
        ClangFormat["clang-format<br/>Code formatter"]
        Black["black<br/>Python formatter"]
        Isort["isort<br/>Python import sorter"]
    end
    
    subgraph "Execution Targets"
        CpplintTarget["make cpplint"]
        ClangFormatTarget["make clang-format"]
        ClangFormatFix["make clang-format-fix-errors"]
        BlackTarget["make black"]
        BlackFix["make black-fix-errors"]
        IsortTarget["make isort"]
        IsortFix["make isort-fix-errors"]
    end
    
    subgraph "Git Hooks"
        InstallHooks["tools/install_git_hooks.sh"]
        PreCommit[".git/hooks/pre-commit<br/>Runs linters before commit"]
    end
    
    AddCpplint --> CpplintFiles
    AddClangFormat --> ClangFormatFiles
    AddBlack --> BlackFiles
    
    CpplintFiles --> CpplintTarget
    ClangFormatFiles --> ClangFormatTarget
    ClangFormatFiles --> ClangFormatFix
    BlackFiles --> BlackTarget
    BlackFiles --> BlackFix
    BlackFiles --> IsortTarget
    BlackFiles --> IsortFix
    
    InstallHooks --> PreCommit
    PreCommit --> Cpplint
    PreCommit --> ClangFormat
    PreCommit --> Black
```

Backends register their `.cpp`, `.h`, and Python files for linting in their CMakeLists with macros documented in `cmake/P4CUtils.cmake`.

Linters are run prior to integration and can be enforced as blocking steps.

Sources: [cmake/Linters.cmake:1-175](), [cmake/P4CUtils.cmake:71-112](), [README.md:494-502]()

---

## Installation and Packaging

### Install Targets

Installation rules cover executable binaries, headers, configuration files, and documentation:

```cmake
install(TARGETS p4c-bm2-ss p4c-bm2-psa p4c-ebpf p4c-dpdk p4test
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(DIRECTORY ${P4C_SOURCE_DIR}/p4include
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY})

install(TARGETS p4c_driver
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(FILES driver/p4c.*.cfg
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY}/p4c_src)

install(DIRECTORY ${P4C_BINARY_DIR}/doxygen-out/html/
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY}/docs)
```

By default, binaries are installed in `/usr/local/bin` and shared artifacts in `/usr/local/share/p4c`.

A simple `sudo make install` from the build directory performs installation.

Sources: [CMakeLists.txt:584-654](), [backends/bmv2/CMakeLists.txt:109-120]()

### Packaging

CPack is configured for source tarballs:

```cmake
SET(CPACK_SOURCE_GENERATOR "TXZ")
SET(CPACK_SOURCE_PACKAGE_FILE_NAME "p4c-${P4C_SEM_VERSION_STRING}")
SET(CPACK_SOURCE_IGNORE_FILES
  "${PROJECT_SOURCE_DIR}/build/"
  "/.git/"
  "/CMakeFiles/"
  "CMakeCache.txt$"
  ".tar.gz$"
  "~$"
)

ADD_CUSTOM_TARGET(dist 
  COMMAND ${CMAKE_MAKE_PROGRAM} clean package_source)
```

Running `make dist` produces a `.tar.xz` tarball of the source at the configured version.

### Debian Packaging

Debian packaging is supported via the `tools/debian-build/` directory.

Optimized builds use:

```bash
CONFOPT=""
export CXXFLAGS="${CXXFLAGS} -O3"
CONFOPT+="-DCMAKE_UNITY_BUILD=ON "
CONFOPT+="-DSTATIC_BUILD_WITH_DYNAMIC_GLIBC=ON "
CONFOPT+="-DENABLE_LTO=ON "
```

Pre-built apt packages are distributed from OpenSUSE Build Service for Ubuntu 20.04+ and Debian 11+.

Sources: [tools/debian-build/packaging.conf:1-27](), [README.md:150-189]()

---

# See Also

- [CMake Build System](#2.1)
- [Bazel Build System](#2.2)
- [CI/CD Pipeline](#2.3)

---

*End of Build System documentation section.*

Sources:  
[README.md:534-677](),  
[CMakeLists.txt:1-664](),  
[tools/ci-build.sh:1-378](),  
[Dockerfile:1-56](),  
[backends/bmv2/CMakeLists.txt:1-301](),  
[cmake/P4CUtils.cmake:1-239](),  
[cmake/Linters.cmake:1-175](),  
[tools/install_fedora_deps.sh:1-100](),  
[tools/install_mac_deps.sh:1-82](),  
[tools/debian-build/packaging.conf:1-27]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindLibGc.cmake](cmake/FindLibGc.cmake)
- [cmake/FindLibGmp.cmake](cmake/FindLibGmp.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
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
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)
- [tools/ir-generator/CMakeLists.txt](tools/ir-generator/CMakeLists.txt)

</details>



## Purpose and Scope

This document details the P4C compiler's CMake-based build system. It covers project configuration, dependency management, library structure, standard backend registration patterns, and integration with the test framework. The build system supports modular compilation of core libraries (such as `p4ctoolkit`, `ir`, `frontend`, `midend`) and various backends (e.g., BMv2, eBPF, DPDK, P4TC, etc.), with facilities for testing, linting, and packaging.

For related topics, see the [CI/CD Pipeline](#2.3) and the alternative [Bazel Build System](#2.2).

---

## Build System Architecture

P4C employs a hierarchical CMake project. The root `CMakeLists.txt` orchestrates core libraries, backends, extensions, and test integration.

### High-Level Structure

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>[CMakeLists.txt:1-664]()"]
    Bootstrap["bootstrap.sh<br/>Build initialization"]
    CIBuild["ci-build.sh<br/>CI orchestration"]
    
    subgraph "CMake Modules"
        P4CUtils["P4CUtils.cmake<br/>Test macros, utilities"]
        Protobuf["Protobuf.cmake<br/>p4c_obtain_protobuf()"]
        Abseil["Abseil.cmake<br/>p4c_obtain_abseil()"]
        BDWGC["BDWGC.cmake<br/>p4c_obtain_bdwgc()"]
        GoogleTest["GoogleTest.cmake<br/>p4c_obtain_googletest()"]
        Linters["Linters.cmake<br/>cpplint, clang-format"]
    end
    
    subgraph "Core Libraries"
        LibCMake["lib/CMakeLists.txt<br/>p4ctoolkit library"]
        IRGenCMake["ir/CMakeLists.txt<br/>IR generation"]
        FrontendCMake["frontends/CMakeLists.txt<br/>frontend library"]
        MidendCMake["midend/CMakeLists.txt<br/>midend library"]
        ControlPlaneCMake["control-plane/CMakeLists.txt<br/>control-plane library"]
    end
    
    subgraph "Backends"
        BMV2CMake["backends/bmv2/CMakeLists.txt<br/>p4c-bm2-ss, p4c-bm2-psa, p4c-bm2-pna"]
        EBPFCMake["backends/ebpf/CMakeLists.txt<br/>p4c-ebpf"]
        DPDKCMake["backends/dpdk/CMakeLists.txt<br/>p4c-dpdk"]
        P4TCCMake["backends/tc/CMakeLists.txt<br/>p4c-pna-p4tc"]
        P4TestCMake["backends/p4test/CMakeLists.txt<br/>p4test"]
        GraphsCMake["backends/graphs/CMakeLists.txt<br/>p4c-graphs"]
    end
    
    subgraph "Test Infrastructure"
        CTest["CTest<br/>Test discovery & execution"]
        TestDrivers["Test Drivers<br/>run-*-test.py"]
        STF["STF Framework<br/>stf_parser.py"]
    end
    
    Bootstrap --> Root
    CIBuild --> Bootstrap
    Root --> P4CUtils
    Root --> Protobuf
    Root --> Abseil
    Root --> BDWGC
    Root --> GoogleTest
    Root --> Linters
    
    Root --> LibCMake
    Root --> IRGenCMake
    Root --> FrontendCMake
    Root --> MidendCMake
    Root --> ControlPlaneCMake
    
    Root --> BMV2CMake
    Root --> EBPFCMake
    Root --> DPDKCMake
    Root --> P4TCCMake
    Root --> P4TestCMake
    Root --> GraphsCMake
    
    P4CUtils --> CTest
    P4CUtils --> TestDrivers
    TestDrivers --> STF
```

**Sources:** [CMakeLists.txt:1-664](), [cmake/P4CUtils.cmake:1-408](), [bootstrap.sh:1-121](), [tools/ci-build.sh:1-378]()

---

## Build Configuration and Options

### Key Configuration Variables

The root `CMakeLists.txt` defines numerous build options controlling features and backend inclusion:

| CMake Option                        | Default | Description                                      |
|-----------------------------------|---------|------------------------------------------------|
| `CMAKE_BUILD_TYPE`                 | `Release` | Build type: Release, Debug, or RelWithDebInfo  |
| `CMAKE_INSTALL_PREFIX`             | `/usr/local` | Installation directory                        |
| `ENABLE_BMV2`                     | `ON`       | Build BMv2 backend                             |
| `ENABLE_EBPF`                    | `ON`       | Build eBPF backend                            |
| `ENABLE_DPDK`                    | `ON`       | Build DPDK backend                            |
| `ENABLE_P4TC`                    | `ON`       | Build P4TC backend                            |
| `ENABLE_UBPF`                    | `ON`       | Build uBPF backend                            |
| `ENABLE_P4TEST`                  | `ON`       | Build P4Test backend                          |
| `ENABLE_P4C_GRAPHS`              | `ON`       | Build p4c-graphs backend                       |
| `ENABLE_P4FMT`                   | `ON`       | Build p4fmt backend                           |
| `ENABLE_TEST_TOOLS`              | `OFF`      | Build P4Tools development platform            |
| `ENABLE_CONTROL_PLANE`           | `ON`       | Build control-plane (protobuf-based) library  |
| `ENABLE_GC`                     | `ON`       | Use Boehm-Demers-Weiser garbage collector      |
| `ENABLE_GTESTS`                 | `ON`       | Enable building and running GTest unit tests   |
| `ENABLE_DOCS`                   | `OFF`      | Build Doxygen documentation                     |
| `ENABLE_WERROR`                 | `OFF`      | Treat compiler warnings as errors              |
| `ENABLE_SANITIZERS`             | `OFF`      | Enable UBSan and ASan sanitizers                |
| `ENABLE_LTO`                   | `OFF`      | Enable Link-Time Optimization                   |
| `CMAKE_UNITY_BUILD`             | `OFF`      | Enable unity builds (jumbo compilation units)  |
| `STATIC_BUILD_WITH_DYNAMIC_GLIBC` | `OFF`  | Mostly static build, glibc dynamic              |
| `STATIC_BUILD_WITH_DYNAMIC_STDLIB` | `OFF` | Mostly static build, glibc and libstdc++ dynamic|

These options provide flexible control for enabling or disabling backends and features during build configuration.

**Sources:** [CMakeLists.txt:39-82](), [CMakeLists.txt:148-176]()

### Initialization with `bootstrap.sh`

`bootstrap.sh` streamlines configuring the project with CMake:

```bash
# Basic build (default Release, default build directory: build)
./bootstrap.sh

# Specify build directory and build type
./bootstrap.sh --build-dir build-debug --build-type Debug

# Pass custom CMake options (e.g., enable warnings as errors)
./bootstrap.sh -DENABLE_WERROR=ON -DENABLE_GTESTS=OFF

# Enable unity build for faster compile times
./bootstrap.sh --build-type Release
```

This script handles command-line parsing, creates the build directory, runs `cmake` with the specified options, and creates GDB init symlinks for debugging.

**Sources:** [bootstrap.sh:1-121](), [README.md:201-208]()

---

## Dependency Management

### Dependency Architecture

P4C relies on a mix of system packages and C++ libraries automatically fetched via CMake's `FetchContent` mechanism:

```mermaid
graph TB
    subgraph "System Dependencies"
        System[System Packages:<br/>CMake ≥3.16.3, GCC ≥9.1 or Clang ≥6.0,<br/>Bison, Flex, Boost (iostreams, graph), Python3 + uv]
    end
    
    subgraph "CMake FetchContent Dependencies"
        Protobuf["Protobuf 3.25.3<br/>p4c_obtain_protobuf()"]
        Abseil["Abseil LTS 20240116.1<br/>p4c_obtain_abseil()"]
        BDWGC["Boehm GC<br/>p4c_obtain_bdwgc()"]
        GTest["GoogleTest<br/>p4c_obtain_googletest()"]
        P4Runtime["P4Runtime<br/>Protocol buffer APIs"]
    end
    
    subgraph "Backend-specific Dependencies"
        BMV2Deps["BMv2: nanomsg, thrift"]
        EBPFDeps["eBPF: libbpf, llvm, clang, iproute2, iptables"]
        DPDKDeps["DPDK: protobuf, netaddr"]
        P4TCDeps["P4TC: libbpf, libmnl, iproute2-p4tc, virtme-ng"]
    end
    
    System --> Protobuf
    System --> Abseil
    System --> BDWGC
    System --> GTest
    
    Protobuf --> P4Runtime
    Abseil --> Protobuf
    
    P4Runtime --> BMV2Deps
    P4Runtime --> DPDKDeps
    
    BDWGC --> P4CCore["P4C core libs: GC memory management"]
    GTest --> UnitTests["test/gtest unit tests"]
    
    System --> EBPFDeps
    System --> P4TCDeps
```

**Sources:** [CMakeLists.txt:203-249](), [tools/ci-build.sh:91-147]()

### Installation of Dependencies in CI

The `tools/ci-build.sh` script installs OS-level dependencies (e.g., `bison`, `flex`, `libboost-dev`) via package managers on Ubuntu or Fedora.

Python dependencies are managed with [uv](https://github.com/astral-sh/uv) to create isolated virtual environments.

Backend-specific dependencies (BMv2, eBPF, etc.) are installed conditionally based on enabled backends.

**Excerpt from Ubuntu setup in ci-build.sh:**

```bash
sudo apt-get install cmake g++ git bison flex libgc-dev \
    libboost-dev libboost-graph-dev libboost-iostreams-dev \
    python3 python3-pip tcpdump

curl -LsSf https://astral.sh/uv/0.6.12/install.sh | sh
uv sync
```

**Sources:** [tools/ci-build.sh:91-122](), [README.md:295-347]()

### Protobuf and Abseil Versioning

Protobuf 3.25.3 and Abseil LTS 20240116.1 are fetched automatically (via `FetchContent`) if `ENABLE_CONTROL_PLANE=ON`. Users may override this to use system-installed versions:

```cmake
- DP4C_USE_PREINSTALLED_PROTOBUF=ON
- DP4C_USE_PREINSTALLED_ABSEIL=ON
```

The fetch logic is implemented in cmake modules `Protobuf.cmake` and `Abseil.cmake`.

**Sources:** [CMakeLists.txt:215-216](), [CMakeLists.txt:230-235](), [CMakeLists.txt:453-456]()

---

## Library Organization and Build Order

### Library Layers and Dependencies

The project is structured into multiple layered libraries organized by functional concerns:

```mermaid
graph TB
    subgraph "IR Generation Phase"
        IRDefFiles[".def files<br/>ir/base.def, ir/type.def, ir/ir.def, plus backend .def files"]
        IRGenerator["irgenerator executable<br/>runs on .def files"]
        IRGenerated["ir-generated.h/cpp<br/>IR classes and dispatch code"]
    end
    
    subgraph "Core Libraries"
        P4CToolkit["p4ctoolkit (libp4ctoolkit.a)<br/>utilities: gc, bitvec, logging, options"]
        IR["libir.a<br/>IR classes and pass manager<br/>depends on ir-generated"]
        Frontend["libfrontend.a<br/>frontend passes & parser"]
        Midend["libmidend.a<br/>common midend compiler passes"]
    end
    
    subgraph "Control Plane Library"
        ControlPlane["libcontrolplane.a<br/>P4Runtime serialization, P4Info generation"]
    end
    
    subgraph "Backends"
        BackendsCommon["libbackends-common<br/>common backend utilities"]
        BMV2Backend["libbmv2backend<br/>common BMv2 backend code"]
        BMV2SS["p4c-bm2-ss executable"]
        BMV2PSA["p4c-bm2-psa executable"]
        BMV2PNA["p4c-bm2-pna executable"]
        EBPF["p4c-ebpf executable"]
        DPDK["p4c-dpdk executable"]
        P4TC["p4c-pna-p4tc executable"]
        P4Test["p4test executable"]
        Graphs["p4c-graphs executable"]
    end
    
    IRDefFiles --> IRGenerator
    IRGenerator --> IRGenerated
    IRGenerated --> IR
    
    P4CToolkit --> IR
    IR --> Frontend
    Frontend --> Midend
    IR --> ControlPlane
    
    Midend --> BackendsCommon
    ControlPlane --> BMV2Backend
    BackendsCommon --> BMV2Backend
    
    BMV2Backend --> BMV2SS
    BMV2Backend --> BMV2PSA
    BMV2Backend --> BMV2PNA
    
    Frontend --> EBPF
    Midend --> EBPF
    BackendsCommon --> EBPF
    
    Midend --> DPDK
    ControlPlane --> DPDK
    
    Midend --> P4TC
    ControlPlane --> P4TC
    
    Frontend --> P4Test
    Midend --> P4Test
    
    Midend --> Graphs
```

This approach enforces strict dependencies: e.g., frontends depend on IR, backends depend on midend and frontend as applicable.

**Sources:** [CMakeLists.txt:405-410](), [CMakeLists.txt:516-560]()

### IR Generation Process

The IR classes are created using an external code generator (`irgenerator`) that parses declarative `.def` files describing the IR nodes and auto-generates C++ code with the class hierarchy and visitor dispatch logic.

The process:

```mermaid
sequenceDiagram
    participant DefFiles as ".def Files"
    participant IRGen as "irgenerator"
    participant TmpFiles as "Temporary output"
    participant FixupAWK as "irgen-fixup.awk"
    participant FinalSrc as "ir-generated.h/cpp"
    participant IRLib as "libir-generated.a"
    
    DefFiles ->> IRGen: input IR node definitions
    IRGen ->> TmpFiles: generate .tmp files (header, cpp, macros)
    TmpFiles ->> FixupAWK: fix up #line directives for debug info
    FixupAWK ->> FinalSrc: write final .h and .cpp if changed
    FinalSrc ->> IRLib: compile as static library
    IRLib -->> Backends: linked as dependency
```

In CMake, this is implemented as a custom command with dependencies on the `.def` files and the irgenerator binary.

**Key CMake lines:**

```cmake
add_custom_command (OUTPUT ${IR_GENERATED_SRCS}
  COMMAND ${IR_GENERATOR} -i ir/ir-generated.cpp.tmp 
                          -o ir/ir-generated.h.tmp 
                          -t ir/gen-tree-macro.h.tmp ${IR_DEF_FILES}
  COMMAND awk -v name=ir-generated.cpp -f ${fixup_file} 
          < ir/ir-generated.cpp.tmp >  ir/ir-generated.cpp
  COMMAND awk -v name=ir-generated.h   -f ${fixup_file} 
          < ir/ir-generated.h.tmp >  ir/ir-generated.h
  ...
  DEPENDS irgenerator ${IR_DEF_FILES}
  COMMENT "Generating IR class files"
)
add_library(ir-generated OBJECT ${IR_GENERATED_SRCS} ${EXTENSION_IR_SOURCES})
add_dependencies(ir-generated ir genIR)
```

**Sources:** [CMakeLists.txt:516-560](), [Diagram 4 from overview]()

### Core Library Composition

The key core libraries include:

- `p4ctoolkit`: Basic utilities like garbage collection wrappers, bit vectors, logging, command line options
- `libir.a`: Intermediate Representation classes, visitors, pass manager, depends on generated IR files
- `libfrontend.a`: Frontend passes including parser interfaces, type checking, and P4-14 to P4-16 conversion
- `libmidend.a`: Common midend transformation passes, optimizations, simplifications
- `libcontrolplane.a`: Control plane API generation, P4Runtime integration (enabled by option)

Backends link against these core libraries collectively via the `P4C_LIBRARIES` list:

```cmake
set (P4C_LIBRARIES midend frontend ir p4ctoolkit ir-generated)
if (ENABLE_CONTROL_PLANE)
  list (APPEND P4C_LIBRARIES controlplane)
endif()
```

**Sources:** [CMakeLists.txt:405-410](), [backends/bmv2/CMakeLists.txt:106-107]()

---

## Backend Registration

Backends are registered in the root `CMakeLists.txt` through conditional `add_subdirectory()` calls. Each backend provides its own `CMakeLists.txt` that follows a standard pattern to integrate with the main build.

### Backend Registration Pattern

```mermaid
graph LR
    RootCMake["Root CMakeLists.txt"]
    EnableCheck["if(ENABLE_BACKEND)"]
    AddSubdir["add_subdirectory(backends/backend)"]

    BackendCMake["backends/backend/CMakeLists.txt"]
    IRDefs["Append to IR_DEF_FILES"]
    ExtSrcs["Append to EXTENSION_IR_SOURCES"]
    Lib["add_library(backend-lib STATIC ...)"]
    Exec["add_executable(p4c-backend ...)"]
    LinkLibs["target_link_libraries(... P4C_LIBRARIES ...)"]
    Install["install(TARGETS ...)"]
    Tests["p4c_add_tests(...)"]
    Linters["add_cpplint_files() + add_clang_format_files()"]

    Symlinks["create_symlink for test scripts & p4include"]

    RootCMake --> EnableCheck --> AddSubdir --> BackendCMake
    BackendCMake --> IRDefs --> ExtSrcs --> Lib --> Exec --> LinkLibs --> Install
    Install --> Tests --> Linters --> Symlinks
```

This modular structure allows plugging in new backends easily by adding a folder with a `CMakeLists.txt` defining sources, linking to core libraries, and registering tests.

**Sources:** [CMakeLists.txt:481-511](), [backends/bmv2/CMakeLists.txt:1-301]()

### Example: BMv2 Backend Registration

The BMv2 backend demonstrates this pattern clearly:

- Extends IR with `bmv2.def`
- Defines `bmv2backend` static library for common backend code
- Defines several executables: `p4c-bm2-ss` (simple switch), `p4c-bm2-psa` (PSA target), `p4c-bm2-pna` (PNA target)
- Each executable links to `bmv2backend` and core libraries
- Installs executables and headers
- Registers test suites
- Creates symlinks for convenience in the build root

Example excerpt:

```cmake
set(IR_DEF_FILES ${IR_DEF_FILES} ${CMAKE_CURRENT_SOURCE_DIR}/bmv2.def PARENT_SCOPE)

add_library(bmv2backend STATIC ${BMV2_BACKEND_COMMON_SRCS})
target_link_libraries(bmv2backend ir-generated frontend backends-common)

add_executable(p4c-bm2-ss ${BMV2_SIMPLE_SWITCH_SRCS})
target_link_libraries(p4c-bm2-ss bmv2backend ${P4C_LIBRARIES} ${P4C_LIB_DEPS})

install(TARGETS p4c-bm2-ss RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

# create symlinks for binaries and includes
```

**Sources:** [backends/bmv2/CMakeLists.txt:101-145]()

### Extension Backends

The build system supports loading experimental or custom backends from the `extensions/` directory. The root CMakeLists iterates over any subdirectories in `extensions/` and conditionally enables them:

```cmake
file(GLOB p4c_extensions RELATIVE ${P4C_SOURCE_DIR}/extensions ${P4C_SOURCE_DIR}/extensions/*)
foreach(ext ${p4c_extensions})
  if(EXISTS ${P4C_SOURCE_DIR}/extensions/${ext}/CMakeLists.txt)
    string(MAKE_C_IDENTIFIER ${ext} EXT_AS_IDENTIFIER)
    string(TOUPPER ${EXT_AS_IDENTIFIER} EXT_AS_OPTION_NAME)
    string(CONCAT ENABLE_EXT_OPTION "ENABLE_" ${EXT_AS_OPTION_NAME})
    OPTION(${ENABLE_EXT_OPTION} "Build the ${ext} backend" ON)
    if(${ENABLE_EXT_OPTION})
      add_subdirectory(extensions/${ext})
    endif()
  endif()
endforeach()
```

This mechanism simplifies experimenting with new targets without cluttering the main backend tree.

**Sources:** [CMakeLists.txt:459-474](), [README.md:541-543]()

---

## Test Framework Integration

The build system tightly integrates with the CTest testing framework to provide parallel test execution, expected failure handling, and flexible backend test harnesses.

### Test Registration and Execution Architecture

```mermaid
graph TB
    subgraph "CMake Test Macros"
        P4CAddTests["p4c_add_tests(tag, driver, suites, xfails)<br/>cmake/P4CUtils.cmake:177-196"]
        P4CAddTestWithArgs["p4c_add_test_with_args(tag, driver, isxfail, ...)"]
        P4CFindTests["p4c_find_tests(patterns, output)"]
    end
    
    subgraph "Test File Generation"
        TestPatterns["Test Patterns<br/>e.g., testdata/p4_16_samples/*.p4"]
        GenScripts["Generate .test shell scripts<br/>build/tag/test.p4.test"]
        DriverScripts["Test Driver Scripts<br/>run-bmv2-test.py, run-ebpf-test.py, run-p4-sample.py"]
    end
    
    subgraph "CTest Integration"
        AddCTest["add_test() calls"]
        SetProperties["set_tests_properties()"]
        TestTags["Global TEST_TAGS list"]
        MakeCheckTargets["make check / make check-tag targets"]
    end
    
    subgraph "Test Drivers"
        BMv2Driver["run-bmv2-test.py: compile, run BMv2, STF"]
        EBPFDriver["run-ebpf-test.py: compile, load eBPF kernel/BCC"]
        P4TestDriver["run-p4-sample.py: frontend/midend tests"]
    end
    
    subgraph "Test Execution"
        CTestRun["ctest -j N for parallel run"]
        XFailLog["LastXfail.txt to track expected failures"]
        TestLogs["Log test output"]
    end
    
    TestPatterns --> P4CFindTests
    P4CFindTests --> P4CAddTests
    P4CAddTests --> P4CAddTestWithArgs
    P4CAddTestWithArgs --> GenScripts
    GenScripts --> AddCTest
    AddCTest --> SetProperties
    SetProperties --> TestTags
    
    GenScripts --> DriverScripts
    DriverScripts --> BMv2Driver
    DriverScripts --> EBPFDriver
    DriverScripts --> P4TestDriver
    
    TestTags --> MakeCheckTargets
    MakeCheckTargets --> CTestRun
    CTestRun --> XFailLog
    CTestRun --> TestLogs
```

**Sources:** [cmake/P4CUtils.cmake:114-196](), [CMakeLists.txt:606-623]()

### Test Registration Macro: `p4c_add_tests`

This macro registers tests with tags, specifying the test driver script, test files, and expected failures (xfails). It generates shell scripts that invoke the driver with proper arguments.

```cmake
macro(p4c_add_tests tag driver tests xfail)
  set (__xfail_list "${xfail}")
  set (__test_list "${tests}")
  set (__testCounter 0)
  set (__xfailCounter 0)
  list (LENGTH __test_list __nTests)
  foreach(t ${__test_list})
    list (FIND __xfail_list ${t} __xfail_test)
    if(__xfail_test GREATER -1)
      p4c_add_test_with_args (${tag} ${driver} TRUE ${t} ${t} "${ARGN}" "")
      math (EXPR __xfailCounter "${__xfailCounter} + 1")
    else()
      p4c_add_test_with_args (${tag} ${driver} FALSE ${t} ${t} "${ARGN}" "")
    endif()
  endforeach()
  MESSAGE(STATUS "Added ${__testCounter} tests to '${tag}' (${__xfailCounter} xfails)")
endmacro()
```

Each test produces a generated `.test` shell script like:

```bash
#! /usr/bin/env bash
# Generated script to invoke the test driver

cd ${P4C_BINARY_DIR}
${driver} ${test_args} "$@" ${P4C_SOURCE_DIR}/${p4test}
```

**Sources:** [cmake/P4CUtils.cmake:177-196](), [cmake/P4CUtils.cmake:140-160]()

### Example Backend Test Suites

#### BMv2 Backend

BMv2 tests run using `run-bmv2-test.py` driver. Tests cover P4-16 v1model and P4-14 inputs. Some tests are marked as expected failures (`xfails`).

Snippet from backend registration:

```cmake
set(BMV2_DRIVER ${CMAKE_CURRENT_SOURCE_DIR}/run-bmv2-test.py)

set(BMV2_V1MODEL_TEST_SUITES "${P4C_SOURCE_DIR}/testdata/p4_16_samples/*-bmv2.p4"
                             "${P4C_SOURCE_DIR}/testdata/p4_14_samples/*.p4")

set(XFAIL_TESTS # list of known xfails
  testdata/p4_14_samples/issue60.p4
  testdata/p4_16_samples/issue907-bmv2.p4
  ...
)

if (HAVE_SIMPLE_SWITCH)
  p4c_add_tests("bmv2" ${BMV2_DRIVER} "${BMV2_V1MODEL_TEST_SUITES}" "${XFAIL_TESTS}")
endif()
```

**Sources:** [backends/bmv2/CMakeLists.txt:149-276]()

#### eBPF Backend

eBPF tests use `run-ebpf-test.py` with kernel, BCC, or test modes. The tests pull from `_ebpf`-tagged test files.

Example snippet:

```cmake
set(EBPF_DRIVER_KERNEL "${CMAKE_CURRENT_SOURCE_DIR}/run-ebpf-test.py -t kernel ...")
set(EBPF_DRIVER_BCC "${CMAKE_CURRENT_SOURCE_DIR}/run-ebpf-test.py -t bcc ...")
set(EBPF_DRIVER_TEST "${CMAKE_CURRENT_SOURCE_DIR}/run-ebpf-test.py -t test ...")

set(EBPF_TEST_SUITES "${P4C_SOURCE_DIR}/testdata/p4_16_samples/*_ebpf.p4")

if (SUPPORTS_KERNEL)
  p4c_add_tests("ebpf-kernel" ${EBPF_DRIVER_KERNEL} ${EBPF_TEST_SUITES} "${XFAIL_TESTS_KERNEL}")
endif()
p4c_add_tests("ebpf-bcc" ${EBPF_DRIVER_BCC} ${EBPF_TEST_SUITES} "${XFAIL_TESTS_BCC}")
p4c_add_tests("ebpf" ${EBPF_DRIVER_TEST} ${EBPF_TEST_SUITES} "${XFAIL_TESTS_TEST}")
```

**Sources:** [backends/ebpf/CMakeLists.txt:164-246]()

### Test Driver Scripts

The test drivers are Python scripts located within backend directories:

- **run-bmv2-test.py**: Builds JSON output for BMv2 targets, runs `simple_switch` simulator with Simple Test Format (STF) packets, checks outputs.
- **run-ebpf-test.py**: Generates eBPF C code, compiles and optionally loads into Linux kernel or runs alternative BCC/test backend.
- **run-p4-sample.py**: Runs frontend and midend tests only (no backend generation), compares compiler output to reference files.

These drivers handle test orchestration, compilation, execution, and validation, automating end-to-end testing.

**Sources:** [backends/bmv2/run-bmv2-test.py:1-408](), [backends/ebpf/run-ebpf-test.py:1-350](), [backends/p4test/run-p4-sample.py:1-500]()

### Running Tests

The build system exposes convenient test targets:

```bash
# Run all tests in parallel
make check -j4

# Run tests for a specific backend
make check-bmv2
make check-ebpf
make check-p4

# Re-run last failed tests
make recheck

# Run individual test with verbose output
ctest --output-on-failure -R 'p4/testdata/p4_16_samples/issue1062-bmv2.p4'

# Replace reference outputs when desired (e.g., after compiler changes)
P4TEST_REPLACE=1 make check

# Pass custom compiler options during tests
make check P4C_ARGS="-Xp4c=MY_FLAG"
```

**Sources:** [CMakeLists.txt:606-661](), [README.md:280-330]()

### `make check` Infrastructure

`CTest` is configured to run all registered tests with explicit test filters.

The root `CMakeLists.txt` defines:

```cmake
p4c_get_nprocs(__parallel_test)
set(P4C_TEST_FLAGS -j "${__parallel_test}")

p4c_add_make_check(all)
list(REMOVE_DUPLICATES TEST_TAGS)
foreach(t ${TEST_TAGS})
  p4c_add_make_check(${t})
endforeach()

add_custom_target(check DEPENDS check-all)
add_custom_target(recheck DEPENDS recheck-all)
```

Where `p4c_add_make_check()` generates targets to invoke tests with filtering and expected failure handling.

**Sources:** [CMakeLists.txt:606-623](), [cmake/P4CUtils.cmake:243-303]()

---

## Build Process Flow

### Standard Build Workflow

```mermaid
sequenceDiagram
    participant User
    participant Bootstrap as bootstrap.sh
    participant CMake
    participant FetchContent
    participant Make
    participant IRGen as IR Generator
    participant Compile as Compiler
    participant Link as Linker
    participant Test as CTest
    
    User->>Bootstrap: ./bootstrap.sh
    Bootstrap->>CMake: cmake -B build -DOPTIONS...
    CMake->>CMake: Parse CMakeLists.txt
    CMake->>FetchContent: Fetch dependencies (Protobuf, Abseil, GC, GTest)
    FetchContent-->>CMake: Dependencies obtained
    CMake->>CMake: Configure all subdirectories
    CMake-->>Bootstrap: Configuration complete
    
    User->>Make: make -j4
    Make->>IRGen: Build irgenerator
    IRGen->>IRGen: Generate IR source files
    Make->>Compile: Compile core libraries (p4ctoolkit, ir, frontend, midend)
    Make->>Compile: Compile backends
    Make->>Link: Link backend executables
    Link-->>Make: Binary artifacts ready
    
    User->>Make: make check
    Make->>Test: Run tests using CTest with parallel execution
    Test->>Test: Execute test drivers and validate outputs
    Test-->>User: Test results reported
    
    User->>Make: sudo make install
    Make->>Make: Install binaries, shared headers, and includes
```

**Sources:** [bootstrap.sh:1-121](), [CMakeLists.txt:1-664]()

### Continuous Integration Build

The `tools/ci-build.sh` script automates full environment setup, dependency installation, configuration, build, and package installation in a CI context.

Excerpt:

```bash
# Set default environment variables
: "${MAKEFLAGS:=-j2}"
: "${CMAKE_UNITY_BUILD:=ON}"
: "${ENABLE_GTESTS:=ON}"
: "${ENABLE_WERROR:=ON}"

# Install system dependencies
sudo apt-get install -y cmake g++ git bison flex libgc-dev ...

# Python dependency management with uv
curl -LsSf https://astral.sh/uv/0.6.12/install.sh | sh
uv sync

# Install backend-specific dependencies if enabled
if [[ "${ENABLE_BMV2}" == "ON" ]]; then
  build_bmv2
fi

# Configure build with CMake
mkdir -p ${P4C_DIR}/build
uv run cmake -B ${P4C_DIR}/build -DCMAKE_UNITY_BUILD=${CMAKE_UNITY_BUILD} ...

# Build and install
uv run cmake --build ${P4C_DIR}/build -- -j$(nproc)
sudo uv run cmake --install ${P4C_DIR}/build
```

**Sources:** [tools/ci-build.sh:1-378](), [Dockerfile:1-56]()

### Docker Build Layer

The `Dockerfile` employs `ci-build.sh` to build P4C in a reproducible container environment.

```dockerfile
FROM p4lang/behavioral-model:latest

ARG MAKEFLAGS=-j2
ARG CMAKE_UNITY_BUILD=ON
ARG ENABLE_GTESTS=ON
ARG ENABLE_WERROR=ON
ARG IN_DOCKER=TRUE

COPY . /p4c/
RUN /p4c/tools/ci-build.sh
WORKDIR /p4c/
```

**Sources:** [Dockerfile:1-56]()

---

## Static Analysis and Linting

### Overview of Linting Integration

P4C integrates several static analysis and formatting tools in the build system:

- **cpplint.py** for C++ style checks
- **clang-format** for code formatting checks and fixes
- **black** for Python code formatting
- **isort** for Python import sorting

Files are registered with these tools through global CMake properties. Dedicated CMake targets exist to run the linters independently or as part of pre-commit.

```mermaid
graph TB
    subgraph "Source Files"
        CppSources["C++ sources (.cpp, .h)"]
        PyFiles["Python scripts (.py)"]
    end
    
    CppSources --> AddCppLint["add_cpplint_files()"]
    CppSources --> AddClangFormat["add_clang_format_files()"]
    PyFiles --> AddBlack["add_black_files()"]
    
    AddCppLint --> CppLintList["Global CPPLINT-files property"]
    AddClangFormat --> ClangFormatList["Global CLANG_FORMAT-files property"]
    AddBlack --> BlackList["Global BLACK-files property"]
    
    CppLintList --> CpplintTarget["make cpplint"]
    ClangFormatList --> ClangFormatTarget["make clang-format"]
    ClangFormatList --> ClangFormatFixTarget["make clang-format-fix-errors"]
    BlackList --> BlackCheckTarget["make black"]
    BlackList --> BlackFixTarget["make black-fix-errors"]
    
    PreCommitHook["pre-commit hook"]
    InstallHooks["./tools/install_git_hooks.sh"]
    
    InstallHooks --> PreCommitHook
    PreCommitHook --> CpplintTarget
    PreCommitHook --> ClangFormatTarget
    PreCommitHook --> BlackCheckTarget
```

**Sources:** [cmake/Linters.cmake:1-180](), [README.md:499-593]()

### Linter Macros Usage

Libraries and backends add their source files to lint and format lists:

Example: BMv2 backend

```cmake
set(BMV2_BACKEND_COMMON_SRCS
  common/JsonObjects.cpp
  common/action.cpp
  ...
)

set(BMV2_BACKEND_COMMON_HDRS
  common/JsonObjects.h
  common/action.h
  ...
)

add_cpplint_files(${CMAKE_CURRENT_SOURCE_DIR}
                  "${BMV2_BACKEND_COMMON_SRCS};${BMV2_BACKEND_COMMON_HDRS}")
add_clang_format_files(${CMAKE_CURRENT_SOURCE_DIR}
                       "${BMV2_BACKEND_COMMON_SRCS};${BMV2_BACKEND_COMMON_HDRS}")
```

**Sources:** [cmake/P4CUtils.cmake:95-112](), [README.md:568-593]()

### Git Hooks for Lint Enforcement

Pre-commit git hooks auto-run the linters on staged files:

```bash
./tools/install_git_hooks.sh
# Hooks on commit:
# - cpplint on C++ files
# - clang-format on C++ files
# - black on Python files
# - isort on Python files (not shown)
```

To bypass lint checks (not recommended):

```
git commit --no-verify
```

**Sources:** [README.md:499-502](), [README.md:589-593]()

---

## Installation and Packaging

### Installation Rules

Executable binaries, headers, and included files are installed under user-selectable prefixes.

Typical locations when using the default `CMAKE_INSTALL_PREFIX=/usr/local`:

| Item                          | Installed Location                            |
|-------------------------------|----------------------------------------------|
| Backend binaries (e.g., p4c-bm2-ss) | `/usr/local/bin/`                          |
| Shared backend libraries       | `/usr/local/lib/`                            |
| P4 include files               | `/usr/local/share/p4c/p4include/`            |
| Documentation                 | `/usr/local/share/p4c/docs/`                  |

CMake install calls look like:

```cmake
install(TARGETS p4c-bm2-ss RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})
install(DIRECTORY ${P4C_SOURCE_DIR}/p4include DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY})
install(FILES ${CMAKE_CURRENT_SOURCE_DIR}/driver/p4c.backend.cfg DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY}/p4c_src)
```

**Sources:** [CMakeLists.txt:583-587](), [backends/bmv2/CMakeLists.txt:109-121](), [README.md:246-252]()

### Uninstall Target

P4C defines an uninstall target for convenience:

```cmake
configure_file(
    "${CMAKE_CURRENT_SOURCE_DIR}/cmake/Uninstall.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake"
    IMMEDIATE @ONLY)

add_custom_target(uninstall
    COMMAND ${CMAKE_COMMAND} -P ${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake)
```

Run with:

```bash
sudo make uninstall
```

**Sources:** [CMakeLists.txt:624-631]()

### Source Distribution via CPack

The build system supports building source distribution archives:

```cmake
SET(CPACK_SOURCE_GENERATOR "TXZ")
SET(CPACK_SOURCE_PACKAGE_FILE_NAME "p4c-${P4C_SEM_VERSION_STRING}")
SET(CPACK_SOURCE_IGNORE_FILES
   "${PROJECT_SOURCE_DIR}/build/;/.git/;/CMakeFiles/;CMakeCache.txt$;cmake_uninstall.cmake")

ADD_CUSTOM_TARGET(dist COMMAND ${CMAKE_MAKE_PROGRAM} clean package_source)
```

Run:

```bash
make dist
```

Packages `p4c-<version>.tar.xz` in the build directory.

**Sources:** [CMakeLists.txt:656-664]()

---

## Advanced Build Features

### Unity Builds (Jumbo Builds)

Enable unity builds to speed up compilation by compiling several source files together:

```cmake
# Enable unity build globally
set(CMAKE_UNITY_BUILD ON)
set(CMAKE_UNITY_BUILD_BATCH_SIZE 10)  # Number of source files per unity translation unit
```

P4C enables unity builds optionally with the `ENABLE_UNIFIED_COMPILATION` or `CMAKE_UNITY_BUILD` flags.

**Impact:** Faster compilation at the potential cost of higher memory usage during compile.

**Sources:** [CMakeLists.txt:133-145](), [README.md:241]()

### Static Linked Builds

Options exist to produce mostly statically linked release binaries for portability:

```bash
cmake .. -DSTATIC_BUILD_WITH_DYNAMIC_GLIBC=ON
cmake .. -DSTATIC_BUILD_WITH_DYNAMIC_STDLIB=ON
```

They set `BUILD_SHARED_LIBS=OFF`, configure Boost for static linking, and link libstdc++ and libgcc statically.

**Sources:** [CMakeLists.txt:148-176](), [README.md:55-61]()

### Link Time Optimization (LTO)

LTO can be enabled for performance:

```bash
cmake .. -DENABLE_LTO=ON
```

The build system switches to Gold linker automatically if using GCC LTO because LLD is incompatible.

**Sources:** [CMakeLists.txt:334-340]()

### Compiler and Linker Selection

The build system supports GCC and Clang as compilers:

```bash
export CC=clang
export CXX=clang++
```

Linkers are auto-detected in this preference order:

- LLVM LLD (if available and compatible)
- GNU Gold linker
- Default system linker

Flags are adjusted accordingly to ensure compatibility.

**Sources:** [CMakeLists.txt:329-363](), [tools/ci-build.sh:323-326]()

### ccache Integration

Automatic detection of ccache enables faster rebuilds:

```cmake
find_program(CCACHE_PROGRAM ccache)
if(CCACHE_PROGRAM)
    message(STATUS "Using ccache")
    set_property(GLOBAL PROPERTY RULE_LAUNCH_COMPILE "${CCACHE_PROGRAM}")
endif()
```

**Sources:** [CMakeLists.txt:19-23](), [tools/ci-build.sh:137]()

---

## Troubleshooting

| Issue                            | Solution                                                 |
|---------------------------------|----------------------------------------------------------|
| `CMake version too old`          | Install CMake ≥ 3.16.3 via `pip3 install cmake==3.16.3`   |
| Missing `ir-generated.h`         | Make sure `irgenerator` builds successfully first         |
| Protobuf version mismatch        | Use fetch content version or install Protobuf 3.25.3 from source |
| `simple_switch` not found        | Install BMv2 backend or disable `ENABLE_BMV2=OFF`        |
| `libbpf` not found               | Build libbpf via `backends/ebpf/build_libbpf` or disable eBPF backend |
| Out of memory in link step       | Lower `make -j` value or disable unity build             |

**Sources:** [README.md:348-350](), [backends/ebpf/CMakeLists.txt:40-48]()

### Debugging Build Issues

Enable verbose output for diagnosis:

```bash
# Verbose compilation output
make VERBOSE=1

# Verbose CMake output when configuring
cmake .. -DCMAKE_VERBOSE_MAKEFILE=ON

# Export compile commands for IDE
cmake .. -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

To rebuild cleanly:

```bash
rm -rf build
./bootstrap.sh --force
```

**Sources:** [docs/README.md:233](), [bootstrap.sh:55-57]()

---

## Summary

The P4C CMake build system provides:

- **Modular and hierarchical structure** supporting core libraries, backend targets, and extensions
- **Automated dependency management** with CMake FetchContent for C++ dependencies and scripted OS-level installs for external tools
- **Standard backend registration patterns** facilitating flexible addition of new backend targets
- **Robust test infrastructure** supporting parallel execution, expected failure handling, and specialized backend test drivers
- **Support for build optimizations** like unity builds, LTO, static linking, and ccache acceleration
- **Integrated linting and formatting** with cpplint, clang-format, and black, enforced by git pre-commit hooks
- **CI and Docker-ready automation** via `ci-build.sh` and Dockerfile to ensure reproducible builds

This system enables consistent, flexible, and efficient compilation of a complex multi-backend compiler.

**Sources:** Aggregated from all cited sources above.

---

# Page: Bazel Build System

# Bazel Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.clang-format](.clang-format)
- [.clangd](.clangd)
- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE.bazel](WORKSPACE.bazel)
- [backends/p4tools/BUILD.bazel](backends/p4tools/BUILD.bazel)
- [backends/p4tools/modules/testgen/targets/pna/CMakeLists.txt](backends/p4tools/modules/testgen/targets/pna/CMakeLists.txt)
- [backends/p4tools/modules/testgen/targets/pna/backend/stf/stf.cpp](backends/p4tools/modules/testgen/targets/pna/backend/stf/stf.cpp)
- [backends/p4tools/modules/testgen/targets/pna/backend/stf/stf.h](backends/p4tools/modules/testgen/targets/pna/backend/stf/stf.h)
- [backends/p4tools/modules/testgen/targets/pna/test_backend.cpp](backends/p4tools/modules/testgen/targets/pna/test_backend.cpp)
- [backends/tofino/bf-asm/asm-types.h](backends/tofino/bf-asm/asm-types.h)
- [backends/tofino/bf-asm/atcam_match.cpp](backends/tofino/bf-asm/atcam_match.cpp)
- [backends/tofino/bf-asm/deparser.cpp](backends/tofino/bf-asm/deparser.cpp)
- [backends/tofino/bf-asm/exact_match.cpp](backends/tofino/bf-asm/exact_match.cpp)
- [backends/tofino/bf-asm/gtest/gtestasm.cpp](backends/tofino/bf-asm/gtest/gtestasm.cpp)
- [backends/tofino/bf-asm/input_xbar.h](backends/tofino/bf-asm/input_xbar.h)
- [backends/tofino/bf-asm/json.h](backends/tofino/bf-asm/json.h)
- [backends/tofino/bf-asm/misc.h](backends/tofino/bf-asm/misc.h)
- [backends/tofino/bf-asm/proxy_hash.cpp](backends/tofino/bf-asm/proxy_hash.cpp)
- [backends/tofino/bf-asm/sram_match.cpp](backends/tofino/bf-asm/sram_match.cpp)
- [backends/tofino/bf-asm/tables.cpp](backends/tofino/bf-asm/tables.cpp)
- [backends/tofino/bf-asm/tables.h](backends/tofino/bf-asm/tables.h)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/example/.bazelrc](bazel/example/.bazelrc)
- [bazel/example/.bazelversion](bazel/example/.bazelversion)
- [bazel/example/BUILD.bazel](bazel/example/BUILD.bazel)
- [bazel/example/MODULE.bazel](bazel/example/MODULE.bazel)
- [bazel/example/p4/BUILD.bazel](bazel/example/p4/BUILD.bazel)
- [bazel/example/p4/vxlan.p4](bazel/example/p4/vxlan.p4)
- [bazel/p4_library.bzl](bazel/p4_library.bzl)
- [docs/C++.md](docs/C++.md)
- [lib/rtti_utils.h](lib/rtti_utils.h)
- [test/gtest/ir-traversal.cpp](test/gtest/ir-traversal.cpp)
- [test/gtest/rtti_test.cpp](test/gtest/rtti_test.cpp)

</details>



This document describes the Bazel build system for the P4C compiler. Bazel provides an alternative to the CMake build system (documented in [CMake Build System]()) with reproducible builds, better dependency management, and integration with continuous integration systems. This page covers how to set up, configure, and use Bazel to build P4C and its components, as well as how to use P4C as a dependency in other Bazel projects.

## 1. Overview

P4C supports Bazel as a build system, allowing users to build the compiler and its backends using Bazel's reproducible build infrastructure. The Bazel configuration supports all major P4C components, including the frontend, midend, and various backends (BMv2, DPDK, graphs, etc.).

```mermaid
flowchart LR
    subgraph "Bazel Build System"
        BuildRules["Build Rules
        - p4_library
        - p4_graphs"]
        Deps["Dependencies 
        Management"]
        Targets["P4C Targets
        - p4c_bmv2
        - p4c_dpdk
        - p4c_graphs"]
    end

    P4Source["P4 Source Files"] --> BuildRules
    BuildRules --> Outputs["Compiled Outputs
    - BMv2 JSON
    - P4Info
    - DPDK Spec"]
    
    Deps --> Targets
    Targets --> Outputs
```

Sources: [BUILD.bazel](), [bazel/p4_library.bzl]()

## 2. Setting Up Bazel Build

### 2.1. Prerequisites

To build P4C with Bazel, you need:

1. Bazel (version 9.0.0 or compatible)
2. Clang compiler
3. Flex and Bison for lexer and parser generation

Sources: [.bazelversion:1-2](), [.bazelrc:14-15]()

### 2.2. Configuration Files

P4C's Bazel build system uses the following configuration files:

| File | Purpose |
|------|---------|
| `MODULE.bazel` | Defines the module and external dependencies (Bzlmod) |
| `BUILD.bazel` | Main build file with targets for P4C components |
| `.bazelrc` | Bazel configuration options |
| `.bazelversion` | Specifies the required Bazel version |
| `bazel/p4_library.bzl` | Defines custom rules for P4 compilation |
| `bazel/extensions.bzl` | Defines extensions for IR generation |

Sources: [MODULE.bazel](), [BUILD.bazel](), [.bazelrc](), [.bazelversion](), [bazel/p4_library.bzl](), [bazel/extensions.bzl]()

```mermaid
flowchart TD
    subgraph "Bazel Configuration Files"
        ModuleFile["MODULE.bazel
        - External dependencies (Bzlmod)
        - Module extensions"]
        BuildFile["BUILD.bazel
        - Main build targets
        - Library definitions"]
        BazelRC[".bazelrc
        - Build options
        - C++ standard settings"]
        BazelVersion[".bazelversion
        - Required Bazel version"]
        P4Library["bazel/p4_library.bzl
        - P4 compilation rules"]
        Extensions["bazel/extensions.bzl
        - IR extensions"]
    end

    ModuleFile --> BuildFile
    BazelRC --> BuildProcess["Build Process"]
    BazelVersion --> BuildProcess
    BuildFile --> BuildProcess
    P4Library --> BuildProcess
    Extensions --> BuildProcess
```

Sources: [MODULE.bazel](), [BUILD.bazel](), [.bazelrc](), [.bazelversion](), [bazel/p4_library.bzl](), [bazel/extensions.bzl]()

## 3. Building P4C with Bazel

### 3.1. Basic Build Commands

To build all P4C components:

```bash
bazel build //...
```

To build specific targets, such as the BMv2 backend:

```bash
bazel build //:p4c_bmv2
```

Sources: [BUILD.bazel:313-327]()

### 3.2. Available Targets

The main targets in P4C's Bazel build are:

| Target | Description |
|--------|-------------|
| `//:p4c_bmv2` | BMv2 backend for P4 programs |
| `//:p4c_dpdk` | DPDK backend for P4 programs |
| `//:p4c_backend_p4test` | P4Test backend for testing |
| `//:p4c_graphs` | Graphs backend for visualizing P4 programs |
| `//:ir_generator` | Tool to generate IR code |
| `//:lib` | Core P4C library |
| `//:ir_frontend_midend_control_plane` | Frontend/midend libraries |
| `//backends/p4tools:p4testgen` | P4Testgen tool for test generation |

Sources: [BUILD.bazel:313-327](), [BUILD.bazel:385-397](), [BUILD.bazel:400-410](), [BUILD.bazel:436-448](), [BUILD.bazel:158-166](), [BUILD.bazel:51-67](), [BUILD.bazel:206-256](), [backends/p4tools/BUILD.bazel:184-199]()

## 4. Dependency Management

P4C uses Bazel's Bzlmod (Bazel Modules) for dependency management. Dependencies are declared in `MODULE.bazel`.

```mermaid
flowchart TD
    P4C["P4C"] --> Boost["Boost
    - Format
    - Multi_index
    - Multiprecision
    - Serialization"]
    P4C --> Protobuf["Google Protobuf"]
    P4C --> Abseil["Abseil
    - Containers
    - Strings
    - Numeric"]
    P4C --> P4Runtime["P4Runtime"]
    P4C --> Googletest["Google Test"]
    P4C --> Z3["Z3 Prover"]
    P4C --> Inja["Inja Template Library"]
    P4C --> NlohmannJson["nlohmann_json"]
    P4C --> Googleapis["Google APIs"]
    
    P4Runtime --> Protobuf
    Googleapis --> Protobuf
```

Sources: [MODULE.bazel:6-29](), [BUILD.bazel:60-76](), [BUILD.bazel:241-254](), [backends/p4tools/BUILD.bazel:90-97](), [backends/p4tools/BUILD.bazel:171-179]()

### 4.1. Extensions Support

P4C supports extensions through a special `filegroup` target named `ir_extension`, which allows third-party projects to provide additional IR definition files. These are then included in the IR generation process.

```mermaid
flowchart LR
    P4CCore["P4C Core IR"] --> IRBuilder["IR Generator"]
    
    subgraph "Extension Project"
        CustomDef["Custom .def Files"]
    end
    
    CustomDef --> IRExtension["ir_extension Target"]
    IRExtension --> IRBuilder
    IRBuilder --> GeneratedIR["Generated IR Code"]
```

Sources: [MODULE.bazel:36-41](), [BUILD.bazel:168-178](), [backends/p4tools/BUILD.bazel:21-24]()

## 5. P4 Compilation Rules

P4C defines custom Bazel rules for compiling P4 programs in `bazel/p4_library.bzl`.

### 5.1. p4_library Rule

The `p4_library` rule is used to compile P4 programs into various outputs, including P4Info, BMv2 JSON, and DPDK specifications.

```mermaid
flowchart LR
    P4File["P4 Source (.p4)"] --> P4Library["p4_library Rule"]
    P4Deps["P4 Include Files"] --> P4Library
    
    P4Library --> P4CBackend["P4C Backend
    (p4c_bmv2, p4c_dpdk, etc.)"]
    
    P4CBackend --> P4Info["P4Info Output"]
    P4CBackend --> TargetOutput["Target-Specific Output
    (BMv2 JSON, DPDK Spec, etc.)"]
    P4CBackend --> BFRTSchema["BF-RT Schema (DPDK only)"]
    P4CBackend --> Context["Context File (DPDK only)"]
```

Sources: [bazel/p4_library.bzl:117-179](), [bazel/example/p4/BUILD.bazel:3-31]()

Key attributes of the `p4_library` rule:

| Attribute | Description |
|-----------|-------------|
| `src` | P4 source file to pass to p4c. [bazel/p4_library.bzl:121-125]() |
| `deps` | Additional P4 dependencies (optional). Use for #include-ed files. [bazel/p4_library.bzl:126-131]() |
| `bf_rt_schema_out` | The name of the dpdk bf rt schema output file. [bazel/p4_library.bzl:132-135]() |
| `context_out` | The name of the dpdk context output file. [bazel/p4_library.bzl:136-139]() |
| `p4info_out` | The name of the p4info output file. [bazel/p4_library.bzl:140-143]() |
| `target_out` | The name of the target output file, passed to p4c via -o. [bazel/p4_library.bzl:144-147]() |
| `target` | The `--target` argument passed to p4c (default: bmv2). [bazel/p4_library.bzl:148-152]() |
| `arch` | The `--arch` argument passed to p4c (default: v1model). [bazel/p4_library.bzl:153-157]() |
| `std` | The `--std` argument passed to p4c (default: p4-16). [bazel/p4_library.bzl:158-162]() |
| `extra_args` | String of additional command line arguments to pass to p4c. [bazel/p4_library.bzl:163-167]() |
| `p4c_backend` | The p4c backend executable to use. [bazel/p4_library.bzl:168-172]() |

Sources: [bazel/p4_library.bzl:117-179](), [bazel/example/p4/BUILD.bazel:3-31]()

### 5.2. p4_graphs Rule

The `p4_graphs` rule is used to generate graphical representations of P4 programs in DOT format:

```mermaid
flowchart LR
    P4File["P4 Source (.p4)"] --> P4Graphs["p4_graphs Rule"]
    P4Deps["P4 Include Files"] --> P4Graphs
    
    P4Graphs --> P4CGraphs["P4C Graphs Backend"]
    P4CGraphs --> GraphsDir["Temporary Graphs Directory"]
    GraphsDir --> MergedDOT["Merged DOT File"]
```

Sources: [bazel/p4_library.bzl:181-209](), [bazel/example/p4/BUILD.bazel:33-38]()

## 6. Using P4C in External Projects

P4C can be used as a dependency in other Bazel projects. This is demonstrated in the `bazel/example/` directory.

### 6.1. Depending on P4C

To use P4C in an external Bazel project, add P4C as a dependency in your `MODULE.bazel` file:

```mermaid
flowchart TD
    ExternalProject["External Bazel Project"] --> ProjectModule["MODULE.bazel"]
    ProjectModule --> P4CModule["p4c module"]
    
    P4CModule --> Boost["Boost"]
    P4CModule --> Protobuf["Protobuf"]
    P4CModule --> P4C["P4C"]
    
    ExternalProject --> P4Source["P4 Source Files"]
    P4Source --> P4Library["p4_library Rules"]
    P4Library --> CompiledOutputs["Compiled Outputs"]
```

Sources: [bazel/example/MODULE.bazel](), [bazel/example/BUILD.bazel](), [bazel/example/p4/BUILD.bazel]()

### 6.2. Example Project Structure

An example project that uses P4C looks like:

| File | Purpose |
|------|---------|
| `MODULE.bazel` | Defines module and loads P4C |
| `.bazelrc` | Bazel configuration |
| `.bazelversion` | Required Bazel version |
| `BUILD.bazel` | Project targets and potential IR extensions |
| `p4/BUILD.bazel` | P4 compilation targets |
| `p4/*.p4` | P4 source files |

Sources: [bazel/example/MODULE.bazel](), [bazel/example/.bazelrc](), [bazel/example/.bazelversion](), [bazel/example/BUILD.bazel](), [bazel/example/p4/BUILD.bazel](), [bazel/example/p4/vxlan.p4]()

## 7. CI/CD Integration

P4C includes GitHub Actions workflows for Bazel builds in `.github/workflows/ci-bazel.yml`. These workflows handle:

1. Formatting Bazel files
2. Building P4C directly
3. Building an example project that depends on P4C

```mermaid
flowchart TD
    PR["Pull Request"] --> GithubActions["GitHub Actions"]
    
    GithubActions --> FormatCheck["Format Bazel Files
    tools/format-bazel-files.sh"]
    
    FormatCheck --> BuildDirect["Build P4C Directly
    bazel build //..."]
    
    BuildDirect --> BuildIndirect["Build Example Project
    cd bazel/example && bazel build //..."]
    
    BuildIndirect --> Success["Success/Failure Report"]
```

Sources: [.github/workflows/ci-bazel.yml](), [tools/format-bazel-files.sh]()

The CI process uses caching to speed up builds and runs Buildifier to ensure consistent formatting of Bazel files.

## 8. Advanced Features

### 8.1. Custom Build Rules

P4C defines custom build rules to handle specialized tasks like flex/bison integration and IR generation:

| Rule | Purpose |
|------|---------|
| `genyacc` | Generates parser code from yacc files. [BUILD.bazel:79-86](), [BUILD.bazel:88-95](), [BUILD.bazel:127-134]() |
| `genlex` | Generates lexer code from lex files. [BUILD.bazel:102-108](), [BUILD.bazel:110-116](), [BUILD.bazel:118-125]() |
| `flex_lexer_h` | Generates a common header for Flex lexers. [BUILD.bazel:97-100]() |

Sources: [BUILD.bazel:79-86](), [BUILD.bazel:88-95](), [BUILD.bazel:97-100](), [BUILD.bazel:102-108](), [BUILD.bazel:110-116](), [BUILD.bazel:118-125](), [BUILD.bazel:127-134]()

### 8.2. IR Generation Process

The IR generation system uses a special process to generate IR code from definition files:

```mermaid
flowchart LR
    DefFiles["IR Definition Files (.def)"] --> IRGenerator["IR Generator Tool"]
    IRExtension["Extension .def Files"] --> IRGenerator
    
    IRGenerator --> TreeMacro["gen-tree-macro.h"]
    IRGenerator --> IRGenCpp["ir-generated.cpp"]
    IRGenerator --> IRGenH["ir-generated.h"]
    
    TreeMacro --> IRLibrary["IR Library"]
    IRGenCpp --> IRLibrary
    IRGenH --> IRLibrary
```

Sources: [BUILD.bazel:181-202](), [BUILD.bazel:158-166]()

## 9. Best Practices

1. Use the provided `.bazelversion` file to ensure consistent Bazel versions. [MODULE.bazel:3-4]()
2. Run the formatter with `tools/format-bazel-files.sh` before submitting changes.
3. When depending on P4C, use a specific commit or version for reproducibility. [MODULE.bazel:3-4]()
4. For custom extensions, provide `ir_extension` target with `.def` files. [backends/p4tools/BUILD.bazel:21-24]()

Sources: [.bazelversion:1-2](), [MODULE.bazel:3-4](), [backends/p4tools/BUILD.bazel:21-24]()

## 10. Conclusion

The Bazel build system provides a modern, reproducible build environment for P4C. It supports all major P4C components and allows easy integration with external projects. The custom rules for P4 compilation make it straightforward to compile P4 programs for various targets.

For more information about the general P4C architecture, refer to [Architecture](), and for the original CMake build system, see [CMake Build System]().

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci-bazel.yml](.github/workflows/ci-bazel.yml)
- [.github/workflows/ci-container-image.yml](.github/workflows/ci-container-image.yml)
- [.github/workflows/ci-lint.yaml](.github/workflows/ci-lint.yaml)
- [.github/workflows/ci-p4tools.yml](.github/workflows/ci-p4tools.yml)
- [.github/workflows/ci-ptf.yml](.github/workflows/ci-ptf.yml)
- [.github/workflows/ci-static-build-test.yml](.github/workflows/ci-static-build-test.yml)
- [.github/workflows/ci-test-debian.yml](.github/workflows/ci-test-debian.yml)
- [.github/workflows/ci-test-fedora.yml](.github/workflows/ci-test-fedora.yml)
- [.github/workflows/ci-test-mac.yml](.github/workflows/ci-test-mac.yml)
- [.github/workflows/ci-ubuntu-24-sanitizer-nightly.yml](.github/workflows/ci-ubuntu-24-sanitizer-nightly.yml)
- [.github/workflows/ci-ubuntu-p4tc-stf.yml](.github/workflows/ci-ubuntu-p4tc-stf.yml)
- [.github/workflows/ci-validation-nightly.yml](.github/workflows/ci-validation-nightly.yml)
- [.github/workflows/dco-welcome.yml](.github/workflows/dco-welcome.yml)
- [.github/workflows/docs-build.yml](.github/workflows/docs-build.yml)
- [.github/workflows/docs-deploy.yml](.github/workflows/docs-deploy.yml)
- [.github/workflows/monthly-release.yml](.github/workflows/monthly-release.yml)
- [backends/ubpf/tests/environment/setup-pktgen.sh](backends/ubpf/tests/environment/setup-pktgen.sh)
- [backends/ubpf/tests/environment/setup-switch.sh](backends/ubpf/tests/environment/setup-switch.sh)
- [debian/changelog](debian/changelog)
- [debian/compat](debian/compat)
- [debian/control](debian/control)
- [debian/copyright](debian/copyright)
- [debian/p4lang-p4c.install](debian/p4lang-p4c.install)
- [debian/rules](debian/rules)
- [debian/source/format](debian/source/format)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the P4C compiler. It covers the GitHub Actions workflows, testing frameworks, build processes, and release mechanisms used in the project.

For information on the overall build system, see [Build System](#2).

## Overview

P4C uses GitHub Actions for CI/CD automation. The primary build orchestrator is [tools/ci-build.sh:1-377](), which is invoked by workflow files in `.github/workflows/`. Docker builds delegate to this same script via [Dockerfile:52-53]().

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Trigger Events"
        Push["push to main"]
        PR["pull_request"]
        MergeGroup["merge_group"]
        Schedule["schedule"]
        VersionChange["Version.txt modified"]
    end

    subgraph "Workflow Files"
        TestDebian[".github/workflows/ci-test-debian.yml"]
        TestFedora[".github/workflows/ci-test-fedora.yml"]
        TestMac[".github/workflows/ci-test-mac.yml"]
        Lint[".github/workflows/ci-lint.yaml"]
        Validation[".github/workflows/ci-validation-nightly.yml"]
        Release[".github/workflows/monthly-release.yml"]
        Container[".github/workflows/ci-container-image.yml"]
        Bazel[".github/workflows/ci-bazel.yml"]
        P4Tools[".github/workflows/ci-p4tools.yml"]
        PTF[".github/workflows/ci-ptf.yml"]
        P4TCSFT[".github/workflows/ci-ubuntu-p4tc-stf.yml"]
        StaticBuild[".github/workflows/ci-static-build-test.yml"]
        DocsDeploy[".github/workflows/docs-deploy.yml"]
        AutoLabel[".github/workflows/auto-label.yml"]
    end

    subgraph "Build Orchestration"
        CIBuild["tools/ci-build.sh"]
        Dockerfile["Dockerfile → tools/ci-build.sh"]
    end

    subgraph "Output Artifacts"
        BinaryBuild["Compiled binaries in build/"]
        DockerImage["Docker image on DockerHub"]
        GitHubRelease["GitHub release with tarball"]
        DocsPreview["Doxygen Docs Preview"]
        Labels["GitHub Issue/PR Labels"]
    end

    Push --> TestDebian & TestFedora & TestMac & Lint & Container & Bazel & P4Tools & PTF & P4TCSFT & StaticBuild & Validation
    PR --> TestDebian & TestFedora & TestMac & Lint & Container & Bazel & P4Tools & PTF & P4TCSFT & StaticBuild & Validation & AutoLabel
    MergeGroup --> TestDebian & TestFedora & TestMac & Lint & Container & Bazel & P4Tools & PTF
    Schedule --> Container & Validation & StaticBuild & P4TCSFT & Release
    VersionChange --> Release

    TestDebian --> CIBuild
    TestFedora --> CIBuild
    TestMac --> CIBuild
    Lint --> CIBuild
    Validation --> CIBuild
    P4Tools --> CIBuild
    PTF --> CIBuild
    P4TCSFT --> CIBuild
    StaticBuild --> CIBuild
    Container --> Dockerfile

    CIBuild --> BinaryBuild
    Dockerfile --> DockerImage
    Release --> GitHubRelease
    DocsDeploy --> DocsPreview
    AutoLabel --> Labels
```

Sources: [tools/ci-build.sh:1-377](), [Dockerfile:52-53](), [.github/workflows/ci-test-debian.yml:1-14](), [.github/workflows/ci-test-fedora.yml:1-14](), [.github/workflows/ci-test-mac.yml:1-14](), [.github/workflows/monthly-release.yml:1-19](), [.github/workflows/ci-container-image.yml:1-14](), [.github/workflows/ci-bazel.yml:1-9](), [.github/workflows/ci-p4tools.yml:1-14](), [.github/workflows/ci-ptf.yml:1-14](), [.github/workflows/ci-ubuntu-p4tc-stf.yml:1-15](), [.github/workflows/ci-static-build-test.yml:1-11](), [.github/workflows/docs-deploy.yml:1-6](), [.github/workflows/auto-label.yml:1-7]()

## GitHub Actions Workflows

P4C uses multiple GitHub Actions workflows to handle different aspects of the CI/CD pipeline:

### Testing Workflows

The following workflows ensure that the P4C compiler builds and passes tests on different platforms:

| Workflow | Description | Trigger Events |
|----------|-------------|----------------|
| ci-test-debian.yml | Tests on Ubuntu/Debian | Push to main, Pull Requests, Merge Group |
| ci-test-fedora.yml | Tests on Fedora | Push to main, Pull Requests, Merge Group |
| ci-test-mac.yml | Tests on macOS (Intel and M1) | Push to main, Pull Requests, Merge Group |
| ci-static-build-test.yml | Tests static builds | Schedule, PR with `run-static` label |
| ci-validation-nightly.yml | Translation validation tests | Schedule, PR with `run-validation` label |
| ci-ptf.yml | Packet Testing Framework tests for eBPF | Push to main, Pull Requests, Merge Group |
| ci-ubuntu-p4tc-stf.yml | P4TC STF tests | Schedule, Pull Requests with `p4tc` label, Push to main |
| ci-p4tools.yml | Builds and tests P4Tools (P4Testgen, P4Smith) | Push to main, Pull Requests, Merge Group |
| ci-bazel.yml | Builds with Bazel and checks Bazel formatting | Push to main, Pull Requests, Merge Group |

Sources: [.github/workflows/ci-test-debian.yml:1-14](), [.github/workflows/ci-test-fedora.yml:1-14](), [.github/workflows/ci-test-mac.yml:1-14](), [.github/workflows/ci-static-build-test.yml:1-11](), [.github/workflows/ci-validation-nightly.yml:1-15](), [.github/workflows/ci-ptf.yml:1-14](), [.github/workflows/ci-ubuntu-p4tc-stf.yml:1-15](), [.github/workflows/ci-p4tools.yml:1-14](), [.github/workflows/ci-bazel.yml:1-9]()

### Quality and Linting Workflows

| Workflow | Description | Trigger Events |
|----------|-------------|----------------|
| ci-lint.yaml | Runs linters (cpplint, clang-format, black, isort) | Push to main, Pull Requests, Merge Group |
| ci-ubuntu-24-sanitizer-nightly.yml | Runs sanitizer tests on Ubuntu 24.04 | Schedule |
| auto-label.yml | Automatically labels issues and PRs based on title keywords | Issue/PR opened/edited, Manual trigger |

Sources: [.github/workflows/ci-lint.yaml:1-57](), [.github/workflows/ci-ubuntu-24-sanitizer-nightly.yml:1-11](), [.github/workflows/auto-label.yml:1-7]()

### Release and Container Workflows

| Workflow | Description | Trigger Events |
|----------|-------------|----------------|
| monthly-release.yml | Automated monthly releases, creates PR for version bump | Schedule (monthly) |
| ci-container-image.yml | Builds/publishes Docker images to DockerHub | Push to main, Pull Requests, Merge Group, Schedule |
| docs-build.yml | Builds Doxygen documentation | Push to main, Pull Requests, Merge Group |
| docs-deploy.yml | Deploys Doxygen documentation to GitHub Pages | `docs-build.yml` completion |

Sources: [.github/workflows/monthly-release.yml:1-19](), [.github/workflows/ci-container-image.yml:1-15](), [.github/workflows/docs-build.yml:1-14](), [.github/workflows/docs-deploy.yml:1-6]()

## Build Process

The CI/CD pipeline uses [tools/ci-build.sh:1-377]() as the standardized build orchestrator. All workflows invoke this script with environment variables to configure the build.

### ci-build.sh Architecture

Title: **ci-build.sh Build Flow**

```mermaid
flowchart TD
    subgraph "Environment Variables (inputs)"
        ImageType["IMAGE_TYPE: build|test"]
        UnityBuild["CMAKE_UNITY_BUILD: ON|OFF"]
        StaticBuild["STATIC_BUILD_WITH_DYNAMIC_GLIBC/STDLIB"]
        Sanitizers["ENABLE_SANITIZERS: ON|OFF"]
        Werror["ENABLE_WERROR: ON|OFF"]
        BackendFlags["ENABLE_BMV2, ENABLE_EBPF, ENABLE_P4TC, etc."]
    end

    subgraph "Installation Functions"
        CoreDeps["Install P4C_DEPS (lines 91-121)
        - bison, flex, cmake, g++, boost, etc."]
        BMV2Deps["build_bmv2() (lines 140-181)
        - boost, libgc, libgmp, nanomsg"]
        EBPFDeps["build_ebpf() (lines 185-194)
        - libpcap, libelf, llvm, clang"]
        P4TCDeps["build_p4tc() (lines 244-277)
        - libbpf, llvm-15, iproute2"]
        DPDKDeps["build_dpdk() (lines 281-289)
        - protobuf, netaddr"]
        TofinoDeps["build_tofino() (lines 294-303)
        - rapidjson, jsl, pyinstaller"]
        ValidationDeps["build_gauntlet() (lines 307-318)
        - toz3 extension"]
    end

    subgraph "CMake Configuration"
        BuildCMakeString["build_cmake_enabled_backend_string() (lines 63-73)"]
        CMakeFlags["CMAKE_FLAGS assembly (lines 331-347)
        - CMAKE_UNITY_BUILD
        - ENABLE_WERROR
        - ENABLE_SANITIZERS
        - Backend flags"]
        CMakeInvoke["uv run cmake (line 356)"]
    end

    subgraph "Build and Install"
        CMakeBuild["cmake --build (line 360)"]
        CMakeInstall["sudo cmake --install (line 361)"]
    end

    ImageType --> CoreDeps
    BackendFlags --> BMV2Deps & EBPFDeps & P4TCDeps & DPDKDeps & TofinoDeps

    CoreDeps --> BuildCMakeString
    BMV2Deps --> BuildCMakeString
    EBPFDeps --> BuildCMakeString
    P4TCDeps --> BuildCMakeString
    DPDKDeps --> BuildCMakeString
    TofinoDeps --> BuildCMakeString
    ValidationDeps --> CMakeFlags

    UnityBuild --> CMakeFlags
    StaticBuild --> CMakeFlags
    Sanitizers --> CMakeFlags
    Werror --> CMakeFlags
    BuildCMakeString --> CMakeFlags

    CMakeFlags --> CMakeInvoke
    CMakeInvoke --> CMakeBuild
    CMakeBuild --> CMakeInstall
```

Sources: [tools/ci-build.sh:1-377]()

### Core Build Functions

The `ci-build.sh` script defines several key functions:

| Function | Lines | Purpose |
|----------|-------|---------|
| `build_cmake_enabled_backend_string()` | 63-73 | Assembles `-DENABLE_*` flags for CMake |
| `build_bmv2()` | 140-181 | Installs BMv2 dependencies and optionally simple_switch |
| `build_ebpf()` | 185-194 | Installs eBPF dependencies (libpcap, libelf, llvm) |
| `install_ptf_ebpf_test_deps()` | 196-218 | Installs NIKSS and bpftool for eBPF PTF tests |
| `build_p4tc()` | 244-277 | Builds libbpf and iproute2-p4tc for P4TC backend |
| `install_stf_p4tc_test_deps()` | 229-242 | Installs P4TC STF test dependencies (virtme-ng, qemu) |
| `build_dpdk()` | 281-289 | Installs DPDK-specific Python packages |
| `build_tofino()` | 294-303 | Installs Tofino backend dependencies |
| `build_gauntlet()` | 307-318 | Clones toz3 extension for translation validation |

Sources: [tools/ci-build.sh:63-318]()

### Core Build Options

The main build options used in CI/CD:

| Option | Description | Default |
|--------|-------------|---------|
| CMAKE_UNITY_BUILD | Enable unity builds for faster compilation | ON in CI |
| STATIC_BUILD_WITH_DYNAMIC_GLIBC | Build statically linked binaries (except glibc) | OFF |
| STATIC_BUILD_WITH_DYNAMIC_STDLIB | Build statically linked binaries (except stdlib and glibc) | OFF |
| ENABLE_SANITIZERS | Build with sanitizers (ASAN, UBSAN) | OFF |
| ENABLE_WERROR | Treat warnings as errors | ON in CI |
| ENABLE_TEST_TOOLS | Build the P4Tools platform | ON in some workflows |
| Backend flags (ENABLE_BMV2, etc.) | Enable/disable specific backends | Varies |

Sources: [tools/ci-build.sh:13-63](), [CMakeLists.txt:37-62](), [Dockerfile:13-43]()

### Backend-specific Dependencies

Title: **Backend Dependency Installation Flow**

```mermaid
flowchart LR
    subgraph "ENABLE_BMV2=ON"
        BMV2Func["build_bmv2()
        lines 140-181"]
        BMV2Deps["Installs:
        - P4C_RUNTIME_DEPS
        - boost, libgc, libgmp
        - nanomsg
        Conditionally installs simple_switch"]
        BMV2Func --> BMV2Deps
    end

    subgraph "ENABLE_EBPF=ON"
        EBPFFunc["build_ebpf()
        lines 185-194"]
        EBPFDeps["Installs P4C_EBPF_DEPS:
        - libpcap-dev, libelf-dev
        - llvm, clang, iproute2"]
        PTFFunc["install_ptf_ebpf_test_deps()
        lines 196-218"]
        PTFDeps["Builds from source:
        - NIKSS (v0.3.1)
        - bpftool (v7.3.0)"]
        EBPFFunc --> EBPFDeps
        EBPFDeps --> PTFFunc
        PTFFunc --> PTFDeps
    end

    subgraph "ENABLE_P4TC=ON"
        P4TCFunc["build_p4tc()
        lines 244-277"]
        P4TCDeps["Installs P4TC_DEPS:
        - llvm-15, libelf-dev
        Builds libbpf v1.5.0
        Builds iproute2-p4tc"]
        STFFunc["install_stf_p4tc_test_deps()
        lines 229-242"]
        STFDeps["Installs:
        - virtme-ng, qemu-kvm
        - clang-15, python3-scapy"]
        P4TCFunc --> P4TCDeps
        P4TCDeps --> STFFunc
        STFFunc --> STFDeps
    end

    subgraph "ENABLE_DPDK=ON"
        DPDKFunc["build_dpdk()
        lines 281-289"]
        DPDKDeps["uv pip install:
        - protobuf==3.20.3
        - netaddr==0.9.0"]
        DPDKFunc --> DPDKDeps
    end

    subgraph "ENABLE_TOFINO=ON"
        TofinoFunc["build_tofino()
        lines 294-303"]
        TofinoDeps["Installs:
        - rapidjson-dev
        uv pip install:
        - jsl, pyinstaller
        - jsonschema, pyyaml"]
        TofinoFunc --> TofinoDeps
    end
```

Sources: [tools/ci-build.sh:140-303]()

## Test Framework

The P4C test infrastructure is registered in CMake via [cmake/P4CUtils.cmake:140-253]() and executed through backend-specific Python test drivers.

### Test Registration and Execution Flow

Title: **Test Infrastructure Architecture**

```mermaid
flowchart TD
    subgraph "CMake Test Registration"
        P4CAddTests["p4c_add_tests() macro
        cmake/P4CUtils.cmake:233-239"]
        P4CAddTestWithArgs["p4c_add_test_with_args() macro
        cmake/P4CUtils.cmake:140-160"]
        GenerateTestFile["Generates .test shell script
        P4C_BINARY_DIR/tag/testfile.test"]
        AddTestCMake["add_test() CMake command
        Registers with CTest"]
    end

    subgraph "Backend CMakeLists.txt"
        BMv2Tests["backends/bmv2/CMakeLists.txt:264-295
        - BMV2_DRIVER = run-bmv2-test.py
        - BMV2_PTF_DRIVER = run-bmv2-ptf-test.py"]
        EBPFTests["backends/ebpf/CMakeLists.txt:234-246
        - EBPF_DRIVER_KERNEL
        - EBPF_DRIVER_BCC
        - EBPF_DRIVER_TEST"]
        P4TestTests["backends/p4test/CMakeLists.txt:115-124
        - P4TEST_DRIVER = run-p4-sample.py"]
    end

    subgraph "Test Drivers"
        RunP4Sample["backends/p4test/run-p4-sample.py
        - process_file() (line 233)
        - compare_files() (line 146)
        - recompile_file() (line 170)"]
        RunBMv2["backends/bmv2/run-bmv2-test.py
        - process_file() (line 234)
        - run_model() (line 198)
        - create_options() (line 305)"]
        RunBMv2PTF["backends/bmv2/run-bmv2-ptf-test.py
        - PTFTestEnv class (line 99)
        - compile_program() (line 130)
        - run_simple_switch_grpc() (line 142)"]
        RunEBPF["backends/ebpf/run-ebpf-test.py
        - EBPFFactory.create() (line 104)
        - Target classes (kernel/bcc/test)"]
    end

    subgraph "Test Execution"
        CTest["ctest command
        Runs generated .test scripts"]
        TestScript["${{tag}}/${{testfile}}.test
        Shell wrapper"]
        PythonDriver["Python test driver
        with testutils.py helpers"]
    end

    P4CAddTests --> P4CAddTestWithArgs
    P4CAddTestWithArgs --> GenerateTestFile
    GenerateTestFile --> AddTestCMake

    BMv2Tests --> P4CAddTests
    EBPFTests --> P4CAddTests
    P4TestTests --> P4CAddTests

    AddTestCMake --> CTest
    CTest --> TestScript
    TestScript --> RunP4Sample
    TestScript --> RunBMv2
    TestScript --> RunBMv2PTF
    TestScript --> RunEBPF

    RunP4Sample --> PythonDriver
    RunBMv2 --> PythonDriver
    RunBMv2PTF --> PythonDriver
    RunEBPF --> PythonDriver
```

Sources: [cmake/P4CUtils.cmake:140-253](), [backends/bmv2/CMakeLists.txt:149-295](), [backends/ebpf/CMakeLists.txt:164-246](), [backends/p4test/CMakeLists.txt:62-124]()

### Test Driver Implementations

Each backend has a Python test driver that compiles P4 programs and validates output:

| Driver Script | Key Functions | Purpose |
|--------------|---------------|---------|
| `backends/p4test/run-p4-sample.py` | `process_file()` (233), `compare_files()` (146), `recompile_file()` (170) | Compiles P4 to intermediate outputs, checks determinism |
| `backends/bmv2/run-bmv2-test.py` | `process_file()` (234), `run_model()` (198), `ConfigH` class (157) | Compiles to BMv2 JSON, runs simple_switch with STF |
| `backends/bmv2/run-bmv2-ptf-test.py` | `PTFTestEnv` (99), `compile_program()` (130), `run_ptf()` (145) | Compiles to BMv2 JSON, runs PTF tests via simple_switch_grpc |
| `backends/ebpf/run-ebpf-test.py` | `EBPFFactory.create()` (104), `run_test()` (151) | Invokes eBPF target-specific test harness (kernel/bcc/test) |

Sources: [backends/p4test/run-p4-sample.py:233-376](), [backends/bmv2/run-bmv2-test.py:234-290](), [backends/bmv2/run-bmv2-ptf-test.py:99-146](), [backends/ebpf/run-ebpf-test.py:99-151]()

### STF (Simple Test Format) Parsing

STF files define test cases with packet inputs and expected outputs. They are parsed by:

- **BMv2 STF Parser**: [backends/bmv2/bmv2stf.py:350-411]()
  - `Bmv2StfParser` extends `STFParser` from [tools/stf/stf_parser.py:1-394]()
  - `RunBMV2` class (line 503) manages BMv2 test execution
  - `parse_stf_file()` method parses STF into command dict
  - `execute_stf_command()` (line 542) translates STF to BMv2 CLI commands

- **eBPF STF Parser**: [backends/ebpf/targets/ebpfstf.py:1-188]()
  - `parse_stf_file()` (line 100) parses STF with `STFParser`
  - `create_table_file()` (line 41) generates C code for eBPF map operations

Sources: [backends/bmv2/bmv2stf.py:350-595](), [backends/ebpf/targets/ebpfstf.py:1-188](), [tools/stf/stf_parser.py:1-394]()

### Test Types and Execution

Title: **Test Execution Flow by Type**

```mermaid
flowchart TD
    subgraph "STF Tests"
        STFFile[".stf file with packet/expect commands"]
        STFParser["tools/stf/stf_parser.py
        STFParser class"]
        BMv2STF["backends/bmv2/bmv2stf.py
        Bmv2StfParser extends STFParser"]
        EBPFSTF["backends/ebpf/targets/ebpfstf.py
        parse_stf_file()"]
        STFExec["Execute via simple_switch
        or eBPF kernel target"]
        STFFile --> STFParser
        STFParser --> BMv2STF
        STFParser --> EBPFSTF
        BMv2STF --> STFExec
        EBPFSTF --> STFExec
    end

    subgraph "PTF Tests"
        PTFFile[".py PTF test file"]
        PTFEnv["backends/bmv2/run-bmv2-ptf-test.py
        PTFTestEnv class (line 99)"]
        SwitchGRPC["simple_switch_grpc process
        run_simple_switch_grpc() (line 142)"]
        PTFRun["run_ptf() method (line 145)
        Invokes ptf with test.py"]
        PTFFile --> PTFEnv
        PTFEnv --> SwitchGRPC
        SwitchGRPC --> PTFRun
    end

    subgraph "GTest Unit Tests"
        GTestCPP["test/**/*.cpp unit tests"]
        GTestRegistry["ENABLE_GTESTS=ON in CMake
        GoogleTest via cmake/GoogleTest.cmake"]
        GTestRun["ctest discovers GTest tests
        Runs test binaries"]
        GTestCPP --> GTestRegistry
        GTestRegistry --> GTestRun
    end

    subgraph "Validation Tests"
        ValidationWorkflow[".github/workflows/ci-validation-nightly.yml"]
        GauntletExt["extensions/toz3
        Translation validation via Z3"]
        ValidationFlag["VALIDATION=ON in ci-build.sh
        build_gauntlet() (line 307)"]
        ValidationWorkflow --> ValidationFlag
        ValidationFlag --> GauntletExt
    end

    subgraph "Result Processing"
        ExecResult["Test exit code"]
        IsError["is_err() check
        testutils.py:80"]
        XFailCheck["XFAIL list in CMakeLists.txt"]
        FinalResult["SUCCESS/FAILURE/SKIPPED"]
        ExecResult --> IsError
        ExecResult --> XFailCheck
        IsError --> FinalResult
        XFailCheck --> FinalResult
    end

    STFExec --> ExecResult
    PTFRun --> ExecResult
    GTestRun --> ExecResult
```

Sources: [backends/bmv2/bmv2stf.py:350-595](), [backends/ebpf/targets/ebpfstf.py:1-188](), [tools/stf/stf_parser.py:1-394](), [backends/bmv2/run-bmv2-ptf-test.py:99-146](), [.github/workflows/ci-validation-nightly.yml:1-22](), [tools/ci-build.sh:307-318](), [tools/testutils.py:80-82]()

## Release Process

P4C supports both manual and automated releases:

### Manual Releases

Manual releases are triggered whenever the `Version.txt` file is updated in the main branch:

1. When `Version.txt` is changed, the `monthly-release.yml` workflow is triggered. This workflow is primarily for automated releases but can be manually triggered or triggered by a push to main.
2. The workflow extracts the version number and creates a corresponding Git tag.
3. A GitHub release is created with auto-generated release notes.
4. A Docker image with the version tag is built and published to Docker Hub by the `ci-container-image.yml` workflow.

Sources: [.github/workflows/monthly-release.yml:1-19](), [Version.txt:1-2](), [.github/workflows/ci-container-image.yml:58-59]()

### Automated Releases

Automated releases occur monthly and follow this process:

1. The `monthly-release.yml` workflow runs on a monthly schedule.
2. It automatically increments the patch version in `Version.txt`.
3. It generates a changelog from Git commits since the last release.
4. It creates a pull request with the version change.
5. When merged, this triggers the manual release process (as described above).

Sources: [.github/workflows/monthly-release.yml:1-19]()

### Release Flow

```mermaid
flowchart TD
    subgraph "Manual Release"
        VersionUpdate["Update Version.txt"] -->
        PushToMain["Push to Main"] -->
        TriggerWorkflow["Trigger monthly-release.yml"] -->
        CreateRelease["Create GitHub Release"] -->
        BuildDockerImage["Build Docker Image (ci-container-image.yml)"] -->
        PublishDockerImage["Publish to Docker Hub"]
    end

    subgraph "Automated Release"
        Schedule["Monthly Schedule"] -->
        MonthlyReleaseWorkflow["monthly-release.yml"]
        MonthlyReleaseWorkflow --> IncrementVersion["Increment Version"]
        IncrementVersion --> GenerateChangelog["Generate Changelog"]
        GenerateChangelog --> CreatePR["Create Pull Request"]
        CreatePR --> PushToMain
    end
```

Sources: [.github/workflows/monthly-release.yml:1-19](), [.github/workflows/ci-container-image.yml:1-15]()

## Cross-Platform Support

The CI/CD pipeline tests P4C on multiple platforms to ensure cross-platform compatibility:

| Platform | Workflow | Test Types |
|----------|----------|------------|
| Ubuntu/Debian | ci-test-debian.yml | Full test suite |
| Fedora | ci-test-fedora.yml | Full test suite |
| macOS (Intel) | ci-test-mac.yml | Full test suite except uBPF and testgen |
| macOS (M1) | ci-test-mac.yml | Full test suite except uBPF and testgen |

Each platform has its own dependency installation script:
- Ubuntu/Debian: `tools/ci-build.sh`
- Fedora: `tools/install_fedora_deps.sh`
- macOS: `tools/install_mac_deps.sh`

Sources: [.github/workflows/ci-test-debian.yml:1-14](), [.github/workflows/ci-test-fedora.yml:1-14](), [.github/workflows/ci-test-mac.yml:1-14](), [tools/install_mac_deps.sh:1-68](), [tools/install_fedora_deps.sh:1-95](), [tools/ci-build.sh:1-18]()

## CI/CD Integration with Build Systems

### CMake Test Target Generation

Title: **CMake Test Target Flow**

```mermaid
flowchart TD
    subgraph "Backend CMakeLists.txt"
        DefineTests["Define test suites and XFAIL lists
        e.g., BMV2_V1MODEL_TEST_SUITES"]
        CallP4CAddTests["Call p4c_add_tests() macro
        cmake/P4CUtils.cmake:233"]
    end

    subgraph "p4c_add_tests Macro"
        FindTestNames["p4c_find_test_names()
        Glob test file patterns"]
        LoopTests["Iterate over test files"]
        CallP4CAddTestWithArgs["p4c_add_test_with_args()
        for each test"]
    end

    subgraph "p4c_add_test_with_args Macro"
        WriteTestFile["file(WRITE) .test script
        Lines 142-145"]
        TestScript["#!/usr/bin/env bash
        cd P4C_BINARY_DIR
        driver rootdir args testfile"]
        AddTestCommand["add_test(NAME tag/testname
        COMMAND .test)
        Lines 149-151"]
        SetProperties["set_tests_properties()
        LABELS, TIMEOUT, WILL_FAIL
        Lines 155-158"]
    end

    subgraph "CTest Integration"
        MakeCheck["make check target
        cmake/P4CUtils.cmake:264-270"]
        MakeCheckTag["make check-<tag> targets
        For each TEST_TAGS entry"]
        CTestCommand["ctest with regex filter
        e.g., --tests-regex 'bmv2/.*'"]
    end

    DefineTests --> CallP4CAddTests
    CallP4CAddTests --> FindTestNames
    FindTestNames --> LoopTests
    LoopTests --> CallP4CAddTestWithArgs

    CallP4CAddTestWithArgs --> WriteTestFile
    WriteTestFile --> TestScript
    TestScript --> AddTestCommand
    AddTestCommand --> SetProperties

    SetProperties --> MakeCheck
    SetProperties --> MakeCheckTag
    MakeCheck --> CTestCommand
    MakeCheckTag --> CTestCommand
```

Sources: [cmake/P4CUtils.cmake:140-270](), [backends/bmv2/CMakeLists.txt:149-295](), [backends/ebpf/CMakeLists.txt:164-246](), [backends/p4test/CMakeLists.txt:62-124]()

### Key CMake Test Macros

| Macro | File | Purpose |
|-------|------|---------|
| `p4c_add_tests(tag, driver, testsuites, xfails, ...)` | [cmake/P4CUtils.cmake:233-239]() | Top-level macro to register test suites |
| `p4c_add_test_with_args(tag, driver, isXfail, alias, p4test, test_args, cmake_args)` | [cmake/P4CUtils.cmake:140-160]() | Registers a single test with CTest |
| `p4c_find_test_names(testsuites, tests)` | [cmake/P4CUtils.cmake:199-207]() | Globs test file patterns to generate test list |
| `p4c_add_make_check(tag)` | [cmake/P4CUtils.cmake:256-270]() | Creates `make check-<tag>` target for a test group |

Sources: [cmake/P4CUtils.cmake:140-270]()

### Bazel Integration

The CI pipeline validates Bazel builds via [.github/workflows/ci-bazel.yml]():

- Uses `bazel build //...` to compile the entire project [ci-bazel.yml:56]()
- Tests `p4_library` Bazel rule from [bazel/p4_library.bzl]()
- Example usage in [bazel/example]()

Sources: [.github/workflows/ci-bazel.yml:56](), [bazel/p4_library.bzl](), [bazel/example]()

## Status Badges

The CI/CD pipeline status is displayed on the project's README using status badges:

| Badge | Workflow |
|-------|----------|
| Main Build (Debian) | ci-test-debian.yml |
| Main Build (Fedora) | ci-test-fedora.yml |
| Main Build (macOS) | ci-test-mac.yml |
| Bazel Build | ci-bazel.yml |
| Validation | ci-validation-nightly.yml |
| Docker Container | ci-container-image.yml |

Sources: [README.md:14-19]()

## Common Issues and Troubleshooting

When the CI/CD pipeline fails, the most common issues are:

1.  **Compilation Errors**: New code doesn't compile with all backends
2.  **Test Failures**: Tests fail on certain platforms or configurations
3.  **Lint Errors**: Code doesn't pass style checks
4.  **Dependency Issues**: Missing or incompatible dependencies

For these issues:
- Check the workflow logs for specific error messages
- Try reproducing the issue locally with the same build flags
- For platform-specific issues, test on that platform or use Docker

Sources: [tools/ci-build.sh:1-18](), [README.md:507-516]()

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/common/constantFolding.cpp](frontends/common/constantFolding.cpp)
- [frontends/common/constantFolding.h](frontends/common/constantFolding.h)
- [frontends/p4-14/header_type.cpp](frontends/p4-14/header_type.cpp)
- [frontends/p4/directCalls.cpp](frontends/p4/directCalls.cpp)
- [frontends/p4/hierarchicalNames.cpp](frontends/p4/hierarchicalNames.cpp)
- [frontends/p4/reassociation.h](frontends/p4/reassociation.h)
- [frontends/p4/toP4/toP4.cpp](frontends/p4/toP4/toP4.cpp)
- [frontends/p4/toP4/toP4.h](frontends/p4/toP4/toP4.h)
- [frontends/p4/typeChecking/typeChecker.cpp](frontends/p4/typeChecking/typeChecker.cpp)
- [frontends/p4/typeChecking/typeChecker.h](frontends/p4/typeChecking/typeChecker.h)
- [ir/base.cpp](ir/base.cpp)
- [ir/base.def](ir/base.def)
- [ir/dbprint-expression.cpp](ir/dbprint-expression.cpp)
- [ir/dbprint-p4.cpp](ir/dbprint-p4.cpp)
- [ir/dbprint-stmt.cpp](ir/dbprint-stmt.cpp)
- [ir/dbprint-type.cpp](ir/dbprint-type.cpp)
- [ir/dbprint.cpp](ir/dbprint.cpp)
- [ir/dbprint.h](ir/dbprint.h)
- [ir/expression.def](ir/expression.def)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.def](ir/ir.def)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/type.cpp](ir/type.cpp)
- [ir/type.def](ir/type.def)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>



The Intermediate Representation (IR) is the core data structure used throughout the P4C compiler to represent P4 programs. It provides a structured, tree-based representation of all P4 language constructs, from types and expressions to complete program declarations. The IR system supports traversal via the visitor pattern (see [Visitor Pattern](#3.2)), transformation through passes (see [Pass Manager](#3.3)), and serialization for persistence (see [JSON Serialization](#3.4)).

For information about how the IR is populated from source code, see [Parsing and Lexing](#4.1). For details on how the IR is traversed and transformed, see [Visitor Pattern](#3.2).

## IR Node Hierarchy

The IR is organized as a hierarchy of node classes, all inheriting from a common base. This hierarchy is defined declaratively in `.def` files and converted to C++ classes by the `ir-generator` tool. For details on this process, see [IR Structure](#3.1).

### Base Node Classes

```mermaid
graph TB
    INode["IR::INode<br/>(interface)"]
    Node["IR::Node<br/>(base class)"]
    Type["IR::Type<br/>(abstract)"]
    Expression["IR::Expression<br/>(abstract)"]
    Statement["IR::Statement<br/>(abstract)"]
    Declaration["IR::Declaration<br/>(abstract)"]
    Type_Declaration["IR::Type_Declaration<br/>(abstract)"]
    StatOrDecl["IR::StatOrDecl<br/>(abstract)"]
    
    INode --> Node
    Node --> Type
    Node --> Expression
    Node --> Statement
    Node --> StatOrDecl
    StatOrDecl --> Declaration
    Type --> Type_Declaration
    
    Node -.-> SourceInfo["Util::SourceInfo<br/>srcInfo field"]
    Node -.-> NodeID["long id<br/>(unique identifier)"]
```

Sources: [ir/base.def:1-205](), [ir/node.h:1-150]()

The base hierarchy consists of:
- `IR::INode` - The interface that all IR nodes implement, providing `getNode()`, `toJSON()`, `validate()`, and RTTI methods [ir/node.h:53-54]().
- `IR::Node` - The concrete base class containing `srcInfo` (source location) and `id` (unique identifier) [ir/node.h:81-82]().
- `IR::Type` - Abstract base for all type representations [ir/base.def:32-55]().
- `IR::Expression` - Abstract base for all expressions (with optional `type` field) [ir/base.def:174-183]().
- `IR::Statement` - Abstract base for all statements.
- `IR::Declaration` - Abstract base for declarations that introduce names (with `name` and `declid` fields) [ir/base.def:145-154]().
- `IR::Type_Declaration` - Abstract base for declarations that introduce types [ir/base.def:157-171]().
- `IR::StatOrDecl` - Abstract base for either a statement or a declaration [ir/base.def:142]().

### Key Structural Properties

```mermaid
graph LR
    Node["IR::Node"]
    
    Node --> SourceInfo["srcInfo<br/>Util::SourceInfo<br/>(not visited by default)"]
    Node --> ID["id<br/>long<br/>(unique per node)"]
    
    Expression["IR::Expression"] --> Type["type<br/>IR::Type*<br/>(result of type inference)"]
    
    Declaration["IR::Declaration"] --> Name["name<br/>IR::ID"]
    Declaration --> DeclID["declid<br/>long<br/>(distinguishes same-named decls)"]
```

Sources: [ir/base.def:94-174](), [ir/node.h:94-150]()

Important characteristics:
- The `srcInfo` field in `Node` is marked `optional` and tracks source file location [ir/node.h:81]().
- The `type` field in `Expression` is not visited by default - it holds type inference results [ir/base.def:177-180]().
- `Declaration` nodes use both `name` (the identifier) and `declid` (unique distinguisher) [ir/base.def:146-147]().
- All IR node pointers in field declarations are automatically converted to `const T*` unless marked `inline` [ir/ir.def:41-45]().

## Code Generation from .def Files

The IR system uses a code generation approach where IR node classes are declaratively defined in `.def` files and automatically converted to C++ code by the `ir-generator` tool. For a detailed explanation of the `.def` file system and the `ir-generator` toolchain, see [IR Structure](#3.1).

### IR Definition File Structure

```mermaid
graph TB
    DefFiles["IR Definition Files<br/>.def syntax"]
    
    DefFiles --> BaseDef["ir/base.def<br/>- INode, Node<br/>- Type, Expression<br/>- Statement, Declaration<br/>- Path, Annotation"]
    DefFiles --> TypeDef["ir/type.def<br/>- Type hierarchy<br/>- Type_Bits, Type_Boolean<br/>- Type_Struct, Type_Header<br/>- Parameters, TypeParameters"]
    DefFiles --> ExprDef["ir/expression.def<br/>- Literals, Operations<br/>- Constant, BoolLiteral<br/>- Binary/Unary ops<br/>- Member, ArrayIndex"]
    DefFiles --> IrDef["ir/ir.def<br/>- P4Program<br/>- P4Parser, P4Control<br/>- P4Action, P4Table<br/>- High-level constructs"]
    
    DefFiles --> Generator["ir-generator<br/>(parser + code gen)"]
    Generator --> ParseDef["Parse .def syntax<br/>tools/ir-generator/ir-generator.ypp"]
    ParseDef --> IrClass["Build IrClass objects<br/>tools/ir-generator/irclass.cpp"]
    IrClass --> GenCode["Generate C++ code<br/>methods.cpp, generate.cpp"]
    GenCode --> Output["ir/ir-generated.h<br/>ir/ir-generated.cpp"]
```

Sources: [ir/base.def:1-50](), [ir/type.def:1-100](), [ir/expression.def:1-50](), [ir/ir.def:1-100](), [tools/ir-generator/ir-generator.ypp:1-100](), [tools/ir-generator/irclass.cpp:1-50]()

### .def File Syntax

The `.def` files use a domain-specific language with the following constructs:

| Construct | Purpose | Example |
|-----------|---------|---------|
| `class ClassName` | Define concrete IR class | `class Constant : Literal { ... }` [ir/expression.def:268]() |
| `abstract ClassName` | Define abstract IR class | `abstract Operation : Expression { ... }` [ir/base.def:185]() |
| `interface IName` | Define interface | `interface IDeclaration { ... }` [ir/base.def:145]() |
| `FieldType fieldName` | Declare field | `Expression expr;` [ir/expression.def:14]() |
| `optional` | Mark field as optional | `optional inline Vector<Annotation> annotations;` [ir/ir.def:62]() |
| `inline` | Store by value, not pointer | `optional inline IndexedVector<StatOrDecl> components;` [ir/ir.def:63]() |
| `NullOK` | Allow null pointer | `NullOK Expression selectExpression;` [ir/ir.def:65]() |
| `#noconstructor` | Suppress auto constructor | `#noconstructor` [ir/expression.def:85]() |
| `method{ ... }` | Define custom method | `validate{ ... }` [ir/ir.def:81]() |
| `toString` | Define toString method | `toString { return "parser "_cs + externalName(); }` [ir/ir.def:128]() |
| `dbprint` | Define debug print | `dbprint { out << "ANYTYPE/" << declid; }` [ir/type.def:94]() |

Sources: [ir/base.def:1-205](), [tools/ir-generator/ir-generator.ypp:1-500]()

### Generated Code Components

For each IR class defined in `.def` files, `ir-generator` produces:

```mermaid
graph TB
    DefClass["IR Class Definition<br/>in .def file"]
    
    DefClass --> Constructor["Constructor(s)<br/>- All fields as arguments<br/>- Optional overloads<br/>- Copy constructor"]
    DefClass --> Equality["operator==<br/>- Compares all fields<br/>- Excludes srcInfo"]
    DefClass --> Equiv["equiv()<br/>- Semantic equivalence<br/>- Ignores declid"]
    DefClass --> Validate["validate()<br/>- Check invariants<br/>- Debug assertions"]
    DefClass --> ToString["toString()<br/>- String representation"]
    DefClass --> DbPrint["dbprint()<br/>- Debug output"]
    DefClass --> VisitChildren["visit_children()<br/>- Visitor dispatch<br/>- Apply visitor to fields"]
    DefClass --> ToJSON["toJSON()<br/>- JSON serialization"]
    DefClass --> ApplyVisitor["apply_visitor_preorder/postorder<br/>- Visitor integration"]
    
    Constructor --> GenH["ir-generated.h"]
    Equality --> GenCpp["ir-generated.cpp"]
    Equiv --> GenCpp
    Validate --> GenCpp
    ToString --> GenCpp
    DbPrint --> GenCpp
    VisitChildren --> GenCpp
    ToJSON --> GenCpp
    ApplyVisitor --> GenCpp
```

Sources: [tools/ir-generator/methods.cpp:39-520](), [tools/ir-generator/irclass.cpp:1-100]()

### Field Modifiers and Their Effects

```mermaid
graph LR
    Field["IR Field Declaration"]
    
    Field --> Optional["optional<br/>- Creates constructor overloads<br/>- Can be omitted"]
    Field --> NullOK["NullOK<br/>- Pointer can be nullptr<br/>- validate() allows null"]
    Field --> Inline["inline<br/>- Stored by value<br/>- Not converted to pointer"]
    Field --> Default["= value<br/>- Default initializer<br/>- Used if not provided"]
    
    Optional --> Example1["optional Expression init = nullptr"]
    NullOK --> Example2["NullOK Expression condition"]
    Inline --> Example3["inline Vector<Annotation> annotations"]
    Default --> Example4["optional bool absolute = false"]
```

Sources: [ir/base.def:40-60](), [ir/ir.def:62-65]()

## Type System Representation

The IR represents P4's rich type system through a hierarchy of `IR::Type` subclasses.

### Core Type Classes

```mermaid
graph TB
    Type["IR::Type<br/>(abstract base)"]
    
    Type --> TypeBase["IR::Type_Base<br/>Primitive types"]
    Type --> TypeDecl["IR::Type_Declaration<br/>User-defined types"]
    Type --> TypeSpecial["Special types"]
    
    TypeBase --> TypeBits["IR::Type_Bits<br/>bit&lt;W&gt;, int&lt;W&gt;"]
    TypeBase --> TypeBoolean["IR::Type_Boolean<br/>bool"]
    TypeBase --> TypeVarbits["IR::Type_Varbits<br/>varbit&lt;W&gt;"]
    TypeBase --> TypeVoid["IR::Type_Void<br/>void"]
    TypeBase --> TypeString["IR::Type_String<br/>string"]
    
    TypeDecl --> TypeStruct["IR::Type_Struct<br/>struct { ... }"]
    TypeDecl --> TypeHeader["IR::Type_Header<br/>header { ... }"]
    TypeDecl --> TypeHeaderUnion["IR::Type_HeaderUnion<br/>header_union { ... }"]
    TypeDecl --> TypeEnum["IR::Type_Enum<br/>enum { ... }"]
    TypeDecl --> TypeExtern["IR::Type_Extern<br/>extern { ... }"]
    
    TypeSpecial --> TypeInfInt["IR::Type_InfInt<br/>Infinite precision int"]
    TypeSpecial --> TypeUnknown["IR::Type_Unknown<br/>Unknown/unresolved"]
    TypeSpecial --> TypeVar["IR::Type_Var<br/>Type variable"]
    TypeSpecial --> TypeAny["IR::Type_Any<br/>Any type (unification)"]
```

Sources: [ir/base.def:28-46](), [ir/type.def:1-700]()

### Structured Type Components

```mermaid
graph TB
    StructLike["IR::Type_StructLike<br/>(abstract base)"]
    
    StructLike --> Fields["fields<br/>IndexedVector&lt;StructField&gt;<br/>Field declarations"]
    StructLike --> TypeParams["typeParameters<br/>TypeParameters*<br/>Generic type parameters"]
    StructLike --> Annotations["annotations<br/>Vector&lt;Annotation&gt;<br/>Metadata annotations"]
    
    StructField["IR::StructField"]
    StructField --> FieldName["name: IR::ID"]
    StructField --> FieldType["type: IR::Type*"]
    StructField --> FieldAnnot["annotations: Vector&lt;Annotation&gt;"]
    
    Fields --> StructField
    
    TypeParams --> TypeVar["IR::Type_Var<br/>Named type parameter"]
    
    StructLike --> Struct["IR::Type_Struct<br/>struct S { bit&lt;32&gt; x; }"]
    StructLike --> Header["IR::Type_Header<br/>header H { bit&lt;32&gt; x; }"]
    StructLike --> HeaderUnion["IR::Type_HeaderUnion<br/>header_union U { H h; }"]
```

Sources: [ir/type.def:389-446]()

### Type Methods and Properties

Key methods on `IR::Type` classes:

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `width_bits()` | Return width in bits | `Type_Bits(32)->width_bits() == 32` [ir/type.def:201]() |
| `getP4Type()` | Get corresponding P4 type | Returns `Type_Name` for user types [ir/base.def:54]() |
| `getField(name)` | Get field by name (structs) | `typeStruct->getField("x")` [ir/type.def:409]() |
| `getFieldBitOffset(name)` | Offset of field in bits | `typeHeader->getFieldBitOffset("field")` [frontends/p4-14/header_type.cpp:100-100]() |
| `equiv()` | Semantic equivalence | Ignores `declid`, checks structure [tools/ir-generator/methods.cpp:67-145]() |

Sources: [ir/base.def:28-46](), [ir/type.def:396-445]()

### Parameter and Type Parameter Representation

```mermaid
graph LR
    Parameter["IR::Parameter<br/>Function/method parameter"]
    Parameter --> ParamName["name: IR::ID"]
    Parameter --> ParamType["type: IR::Type*"]
    Parameter --> ParamDir["direction: Direction<br/>(In, Out, InOut, None)"]
    Parameter --> ParamDefault["defaultValue: Expression*<br/>(optional)"]
    
    ParameterList["IR::ParameterList<br/>parameters:<br/>IndexedVector&lt;Parameter&gt;"]
    
    TypeParameters["IR::TypeParameters<br/>parameters:<br/>IndexedVector&lt;Type_Var&gt;"]
    TypeParameters --> TypeVar["IR::Type_Var<br/>Type parameter<br/>(e.g., &lt;T&gt;)"]
```

Sources: [ir/type.def:222-267](), [ir/type.def:365-387]()

## Expression Representation

Expressions in the IR represent all P4 value-producing constructs.

### Expression Hierarchy

```mermaid
graph TB
    Expression["IR::Expression<br/>(abstract base)<br/>type: IR::Type*"]
    
    Expression --> Literal["IR::Literal<br/>(abstract)"]
    Expression --> Operation["IR::Operation<br/>(abstract)"]
    Expression --> PathExpr["IR::PathExpression<br/>Identifier reference"]
    Expression --> Member["IR::Member<br/>expr.member"]
    Expression --> ArrayIndex["IR::ArrayIndex<br/>expr[index]"]
    Expression --> MethodCall["IR::MethodCallExpression<br/>method(args)"]
    Expression --> ConstructorCall["IR::ConstructorCallExpression<br/>Type(args)"]
    Expression --> Cast["IR::Cast<br/>(Type)expr"]
    Expression --> Mux["IR::Mux<br/>cond ? true : false"]
    Expression --> SelectExpr["IR::SelectExpression<br/>select(...) { ... }"]
    Expression --> StructExpr["IR::StructExpression<br/>{ field1=val1, ... }"]
    Expression --> ListExpr["IR::ListExpression<br/>{ val1, val2, ... }"]
    
    Literal --> Constant["IR::Constant<br/>Integer literal"]
    Literal --> BoolLiteral["IR::BoolLiteral<br/>true/false"]
    Literal --> StringLiteral["IR::StringLiteral<br/>String literal"]
    
    Operation --> UnaryOp["IR::Operation_Unary<br/>-expr, ~expr, !expr"]
    Operation --> BinaryOp["IR::Operation_Binary<br/>left + right"]
    Operation --> TernaryOp["IR::Operation_Ternary<br/>e0 ? e1 : e2"]
```

Sources: [ir/base.def:164-174](), [ir/expression.def:1-600]()

### Operation Types

```mermaid
graph TB
    Operation["IR::Operation"]
    
    Operation --> Unary["Unary Operations<br/>expr: Expression"]
    Operation --> Binary["Binary Operations<br/>left, right: Expression"]
    Operation --> Relation["Relation Operations<br/>(return bool)"]
    
    Unary --> Neg["IR::Neg (-expr)"]
    Unary --> Cmpl["IR::Cmpl (~expr)"]
    Unary --> LNot["IR::LNot (!expr)"]
    Unary --> UPlus["IR::UPlus (+expr)"]
    
    Binary --> Arithmetic["Arithmetic<br/>Add, Sub, Mul, Div, Mod<br/>AddSat, SubSat"]
    Binary --> Bitwise["Bitwise<br/>BAnd, BOr, BXor<br/>Shl, Shr"]
    Binary --> Logical["Logical<br/>LAnd, LOr"]
    
    Relation --> Comparison["Comparison<br/>Equ, Neq<br/>Lss, Leq, Grt, Geq"]
```

Sources: [ir/expression.def:9-250]()

### Specialized Expression Forms

```mermaid
graph LR
    SpecializedExpr["Specialized Expression Forms"]
    
    SpecializedExpr --> Member["IR::Member<br/>expr.member<br/>- expr: Expression<br/>- member: IR::ID"]
    
    SpecializedExpr --> ArrayIndex["IR::ArrayIndex<br/>expr[index]<br/>- left: Expression<br/>- right: Expression"]
    
    SpecializedExpr --> Slice["IR::Slice<br/>expr[msb:lsb]<br/>- e0: Expression (base)<br/>- e1: Expression (msb)<br/>- e2: Expression (lsb)"]
    
    SpecializedExpr --> MethodCall["IR::MethodCallExpression<br/>method(args)<br/>- method: Expression<br/>- typeArguments: Vector&lt;Type&gt;<br/>- arguments: Vector&lt;Argument&gt;"]
    
    SpecializedExpr --> Cast["IR::Cast<br/>(destType)expr<br/>- destType: Type<br/>- expr: Expression"]
```

Sources: [ir/expression.def:350-550]()

### Constant Representation

```mermaid
graph TB
    Constant["IR::Constant<br/>Integer literal with arbitrary precision"]
    
    Constant --> Value["value: big_int<br/>Arbitrary precision value"]
    Constant --> Base["base: unsigned<br/>10, 16, 8, or 2"]
    Constant --> Type["type: IR::Type*<br/>Type_Bits or Type_InfInt"]
    
    Constant --> Methods["Key Methods"]
    Methods --> FitsInt["fitsInt() / fitsLong()<br/>Check if fits in native type"]
    Methods --> AsInt["asInt() / asLong()<br/>Convert to native type"]
    Methods --> AsUnsigned["asUnsigned()<br/>Get as unsigned value"]
    
    Constant --> Creation["Creation Methods"]
    Creation --> GetMask["GetMask(width)<br/>Create mask constant"]
    Creation --> Get["get(type, value)<br/>Interned constant"]
```

Sources: [ir/expression.def:268-350]()

## Statement Representation

Statements represent P4 imperative constructs that do not produce values.

### Statement Hierarchy

```mermaid
graph TB
    Statement["IR::Statement<br/>(abstract base)"]
    
    Statement --> EmptyStmt["IR::EmptyStatement<br/>; (no-op)"]
    Statement --> BlockStmt["IR::BlockStatement<br/>{ ... }<br/>components: IndexedVector&lt;StatOrDecl&gt;"]
    Statement --> ReturnStmt["IR::ReturnStatement<br/>return expr;"]
    Statement --> ExitStmt["IR::ExitStatement<br/>exit;"]
    Statement --> IfStmt["IR::IfStatement<br/>if (cond) then else"]
    Statement --> SwitchStmt["IR::SwitchStatement<br/>switch (expr) { cases }"]
    Statement --> Assignment["IR::AssignmentStatement<br/>left = right;"]
    Statement --> MethodCallStmt["IR::MethodCallStatement<br/>method(args);"]
    Statement --> ForLoop["IR::ForStatement<br/>for (...) ..."]
    Statement --> ForInLoop["IR::ForInStatement<br/>for (x in set) ..."]
    Statement --> BreakStmt["IR::BreakStatement<br/>break;"]
    Statement --> ContinueStmt["IR::ContinueStatement<br/>continue;"]
```

Sources: [ir/ir.def:1-100]()

### Control Flow Statements

```mermaid
graph LR
    IfStatement["IR::IfStatement"]
    IfStatement --> Condition["condition: Expression<br/>Boolean expression"]
    IfStatement --> ThenBranch["ifTrue: Statement<br/>Then block"]
    IfStatement --> ElseBranch["ifFalse: Statement*<br/>Else block (optional)"]
    
    SwitchStatement["IR::SwitchStatement"]
    SwitchStatement --> SwitchExpr["expression: Expression<br/>Value to switch on"]
    SwitchStatement --> Cases["cases: Vector&lt;SwitchCase&gt;<br/>Case branches"]
    
    SwitchCase["IR::SwitchCase"]
    SwitchCase --> Label["label: Expression<br/>Case label (or default)"]
    SwitchCase --> CaseStmt["statement: Statement<br/>Case body"]
```

Sources: [ir/ir.def:1-200]()

### Assignment Forms

```mermaid
graph TB
    AssignmentBase["Assignment Statements"]
    
    AssignmentBase --> SimpleAssign["IR::AssignmentStatement<br/>left = right;<br/>- left: Expression (lvalue)<br/>- right: Expression"]
    
    AssignmentBase --> OpAssign["Compound Assignments<br/>(abstract base)"]
    OpAssign --> AddAssign["IR::AddAssign<br/>left += right;"]
    OpAssign --> SubAssign["IR::SubAssign<br/>left -= right;"]
    OpAssign --> MulAssign["IR::MulAssign<br/>left *= right;"]
    OpAssign --> DivAssign["IR::DivAssign<br/>left /= right;"]
    OpAssign --> ModAssign["IR::ModAssign<br/>left %= right;"]
    OpAssign --> AndAssign["IR::BAndAssign<br/>left &= right;"]
    OpAssign --> OrAssign["IR::BOrAssign<br/>left |= right;"]
    OpAssign --> XorAssign["IR::BXorAssign<br/>left ^= right;"]
```

Sources: [ir/expression.def:76-230]()

## Declaration Representation

Declarations introduce named entities in P4 programs.

### P4 Program Structure

```mermaid
graph TB
    P4Program["IR::P4Program<br/>Top-level program"]
    P4Program --> Objects["objects: Vector&lt;Node&gt;<br/>Top-level declarations"]
    
    Objects --> ConstDecl["IR::Declaration_Constant<br/>const Type name = init;"]
    Objects --> VarDecl["IR::Declaration_Variable<br/>Type name = init;"]
    Objects --> InstanceDecl["IR::Declaration_Instance<br/>Type(args) name;"]
    Objects --> TypeDecl["Type Declarations"]
    Objects --> Parser["IR::P4Parser<br/>parser { ... }"]
    Objects --> Control["IR::P4Control<br/>control { ... }"]
    Objects --> Action["IR::P4Action<br/>action { ... }"]
    Objects --> Function["IR::Function<br/>Type name(...) { ... }"]
    Objects --> Extern["IR::Type_Extern<br/>extern { ... }"]
    Objects --> Package["IR::Type_Package<br/>package { ... }"]
    Objects --> Error["IR::Type_Error<br/>error { ... }"]
    Objects --> MatchKind["IR::Declaration_MatchKind<br/>match_kind { ... }"]
```

Sources: [ir/ir.def:437-500](), [ir/base.def:132-162]()

### Parser and Control Representation

```mermaid
graph TB
    P4Parser["IR::P4Parser<br/>Parser declaration"]
    P4Parser --> ParserType["type: IR::Type_Parser<br/>Type signature"]
    P4Parser --> ParserParams["constructorParams: ParameterList<br/>Constructor parameters"]
    P4Parser --> ParserLocals["parserLocals: IndexedVector&lt;Declaration&gt;<br/>Local declarations"]
    P4Parser --> States["states: IndexedVector&lt;ParserState&gt;<br/>Parser states"]
    
    ParserState["IR::ParserState<br/>Individual state"]
    ParserState --> StateName["name: IR::ID<br/>State name"]
    ParserState --> Components["components: IndexedVector&lt;StatOrDecl&gt;<br/>Statements and locals"]
    ParserState --> SelectExpr["selectExpression: Expression<br/>Transition expression"]
    
    P4Control["IR::P4Control<br/>Control declaration"]
    P4Control --> ControlType["type: IR::Type_Control<br/>Type signature"]
    P4Control --> ControlParams["constructorParams: ParameterList"]
    P4Control --> ControlLocals["controlLocals: IndexedVector&lt;Declaration&gt;"]
    P4Control --> Body["body: BlockStatement<br/>Apply body"]
```

Sources: [ir/ir.def:57-156]()

### Action and Table Representation

```mermaid
graph TB
    P4Action["IR::P4Action<br/>Action definition"]
    P4Action --> ActionAnnot["annotations: Vector&lt;Annotation&gt;"]
    P4Action --> ActionParams["parameters: ParameterList<br/>Action parameters"]
    P4Action --> ActionBody["body: BlockStatement<br/>Action implementation"]
    
    P4Table["IR::P4Table<br/>Table definition"]
    P4Table --> TableAnnot["annotations: Vector&lt;Annotation&gt;"]
    P4Table --> Properties["properties: TableProperties<br/>Table properties"]
    
    TableProperties["IR::TableProperties"]
    Properties --> ActionsProperty["actions: ActionList<br/>List of actions"]
    Properties --> KeyProperty["key: Key<br/>Match key"]
    Properties --> DefaultAction["default_action: Expression"]
    Properties --> SizeProperty["size: Constant"]
    Properties --> EntriesProperty["entries: EntriesList"]
    
    Key["IR::Key"]
    Key --> KeyElements["keyElements: Vector&lt;KeyElement&gt;"]
    
    KeyElement["IR::KeyElement"]
    KeyElement --> KeyExpr["expression: Expression<br/>Key field"]
    KeyElement --> MatchType["matchType: PathExpression<br/>Match kind (exact, lpm, etc.)"]
```

Sources: [ir/ir.def:159-384]()

## Container Types

The IR uses specialized container classes for holding collections of IR nodes.

### Vector and IndexedVector

```mermaid
graph TB
    VectorBase["IR::VectorBase<br/>Base for IR vectors<br/>(inherits from IR::Node)"]
    
    VectorBase --> Vector["IR::Vector&lt;T&gt;<br/>Ordered collection<br/>Allows duplicates"]
    VectorBase --> IndexedVector["IR::IndexedVector&lt;T&gt;<br/>Ordered + indexed by name<br/>T must be IDeclaration"]
    
    Vector --> VectorOps["Operations:<br/>- push_back(elem)<br/>- at(index)<br/>- size()<br/>- begin()/end()<br/>- parallel_visit_children()"]
    
    IndexedVector --> IndexOps["Additional:<br/>- getDeclaration(name)<br/>- getDeclarations()<br/>- Name → Declaration map<br/>- Validates no duplicates"]
    
    Vector --> Usage1["Used for:<br/>- Annotations<br/>- Arguments<br/>- Expressions<br/>- Statements"]
    
    IndexedVector --> Usage2["Used for:<br/>- Parameters<br/>- StructFields<br/>- Parser states<br/>- Control locals"]
```

Sources: [ir/vector.h:1-300](), [ir/indexed_vector.h:1-200]()

### Common Usage Patterns

| Container | Element Type | Use Case | Example |
|-----------|--------------|----------|---------|
| `Vector<Annotation>` | `IR::Annotation` | Metadata annotations | `@name("table") @priority(10)` [ir/ir.def:62]() |
| `Vector<Argument>` | `IR::Argument` | Method call arguments | `action(1, 2, 3)` [ir/ir.def:400]() |
| `Vector<Expression>` | `IR::Expression` | Expression lists | `{ expr1, expr2 }` [ir/expression.def:560]() |
| `IndexedVector<Parameter>` | `IR::Parameter` | Parameter lists | `(in bit<32> x, out bit<8> y)` [ir/type.def:266]() |
| `IndexedVector<StructField>` | `IR::StructField` | Struct/header fields | `header H { bit<32> f; }` [ir/type.def:445]() |
| `IndexedVector<ParserState>` | `IR::ParserState` | Parser states | `state start { ... }` [ir/ir.def:94]() |
| `IndexedVector<Declaration>` | `IR::Declaration` | Declarations | Control locals, parser locals [ir/ir.def:93]() |

Sources: [ir/vector.h:30-150](), [ir/indexed_vector.h:35-100]()

## IR Construction and Modification

The IR is designed to be immutable after construction, supporting safe concurrent access and DAG sharing.

### Construction Patterns

```mermaid
graph LR
    Construction["IR Node Construction"]
    
    Construction --> DirectNew["Direct Construction<br/>auto* node = new IR::Constant(42);<br/>- All fields via constructor<br/>- Optional fields can be omitted"]
    
    Construction --> WithSrcInfo["With Source Info<br/>auto* node = new IR::Constant(srcInfo, type, 42);<br/>- First arg is Util::SourceInfo<br/>- Tracks source location"]
    
    Construction --> Clone["Clone with Changes<br/>auto* newNode = oldNode->clone();<br/>- Creates identical copy<br/>- Can modify fields after"]
    
    Construction --> Factory["Factory Methods<br/>IR::Type_Bits::get(32)<br/>IR::Type_Boolean::get()<br/>- Interned singletons<br/>- Memory efficient"]
```

Sources: [ir/base.def:1-205](), [ir/type.def:1-200](), [frontends/p4/typeChecking/typeChecker.cpp:232-480]()

### Immutability and Cloning

The IR follows an immutability pattern to ensure safe sharing and transformation:

```mermaid
graph TB
    Original["Original IR Node<br/>(shared, immutable)"]
    
    Original --> Read["Inspectors read<br/>without modification<br/>- Inspector visitors<br/>- Type checking<br/>- Analysis passes"]
    
    Original --> Transform["Transforms create<br/>modified copies<br/>- Modifier visitors<br/>- Transform visitors<br/>- Clone + modify"]
    
    Transform --> Clone1["clone()<br/>Shallow copy<br/>- Same children<br/>- New id"]
    
    Transform --> Clone2["Modify fields<br/>Replace child nodes"]
    
    Clone2 --> NewNode["New IR Node<br/>(with changes)"]
    
    NewNode --> Return["Return from visitor<br/>Replaces in parent"]
```

Sources: [ir/node.h:94-150](), [ir/visitor.h:75-400]()

### Field Access and Modification

| Access Pattern | Description | Use Case |
|----------------|-------------|----------|
| Direct field access | `node->field` | Read field values |
| Constructor initialization | `new IR::Node(field1, field2)` | Create with all fields |
| Clone + modify | `auto* n = node->clone(); n->field = newVal;` | Modify immutable node |
| Visitor transformation | `return new IR::Node(...)` in `postorder()` | Transform during traversal |

Sources: [ir/node.h:1-150](), [ir/visitor.cpp:1-400]()

## IR Validation

Each IR node can implement a `validate()` method to check invariants.

### Validation Mechanism

```mermaid
graph LR
    Validation["IR Validation"]
    
    Validation --> DefValidate["validate{ } in .def<br/>Define invariants<br/>BUG_CHECK() for violations"]
    
    Validation --> Generated["Generated validate()<br/>- Check null pointers<br/>- Check required fields<br/>- Call custom validation"]
    
    Validation --> Called["Called by:<br/>- Constructor (debug mode)<br/>- After transformations<br/>- Explicit validation passes"]
    
    DefValidate --> Example["Example:<br/>validate{<br/>  BUG_CHECK(left != nullptr);<br/>  BUG_CHECK(size > 0);<br/>}"]
```

Sources: [ir/base.def:77-196](), [ir/ir.def:81-86]()

### Common Validation Patterns

| Pattern | Purpose | Example |
|---------|---------|---------|
| `check_null()` | Ensure non-null | `fields.check_null()` for collections [ir/ir.def:122]() |
| `BUG_CHECK()` | Assert invariant | `BUG_CHECK(expr != nullptr, "...")` [ir/ir.def:82]() |
| Type checks | Validate node types | `BUG_CHECK(expr->is<IR::Constant>())` [frontends/common/constantFolding.cpp:113]() |
| Structure checks | Verify relationships | Check parent-child consistency [ir/ir.def:120]() |

Sources: [ir/ir.def:57-500](), [ir/type.def:183-444]()

## Complete Example: IR for Simple P4 Construct

Consider this P4 code:
```p4
header ethernet_t {
    bit<48> dstAddr;
    bit<48> srcAddr;
    bit<16> etherType;
}
```

The corresponding IR structure:

```mermaid
graph TB
    TypeHeader["IR::Type_Header<br/>name='ethernet_t'"]
    
    TypeHeader --> Annotations["annotations: Vector&lt;Annotation&gt;<br/>(empty)"]
    TypeHeader --> TypeParams["typeParameters: TypeParameters<br/>(empty)"]
    TypeHeader --> Fields["fields: IndexedVector&lt;StructField&gt;<br/>(3 fields)"]
    
    Fields --> Field1["StructField 'dstAddr'<br/>type: Type_Bits(48, false)"]
    Fields --> Field2["StructField 'srcAddr'<br/>type: Type_Bits(48, false)"]
    Fields --> Field3["StructField 'etherType'<br/>type: Type_Bits(16, false)"]
    
    Field1 --> Type1["IR::Type_Bits<br/>size=48<br/>isSigned=false"]
    Field2 --> Type2["IR::Type_Bits<br/>size=48<br/>isSigned=false"]
    Field3 --> Type3["IR::Type_Bits<br/>size=16<br/>isSigned=false"]
```

Sources: [ir/type.def:447-463](), [ir/type.def:173-197](), [ir/type.def:389-446]()

---

The IR system provides a comprehensive, type-safe representation of P4 programs that enables powerful analysis and transformation through the visitor pattern. Its declarative definition approach ensures consistency and reduces boilerplate code, while the generated methods provide rich functionality for traversal, comparison, and serialization.

---

# Page: IR Structure

# IR Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindLibGc.cmake](cmake/FindLibGc.cmake)
- [cmake/FindLibGmp.cmake](cmake/FindLibGmp.cmake)
- [frontends/common/constantFolding.cpp](frontends/common/constantFolding.cpp)
- [frontends/common/constantFolding.h](frontends/common/constantFolding.h)
- [frontends/p4-14/header_type.cpp](frontends/p4-14/header_type.cpp)
- [frontends/p4/directCalls.cpp](frontends/p4/directCalls.cpp)
- [frontends/p4/hierarchicalNames.cpp](frontends/p4/hierarchicalNames.cpp)
- [frontends/p4/reassociation.h](frontends/p4/reassociation.h)
- [frontends/p4/toP4/toP4.cpp](frontends/p4/toP4/toP4.cpp)
- [frontends/p4/toP4/toP4.h](frontends/p4/toP4/toP4.h)
- [frontends/p4/typeChecking/typeChecker.cpp](frontends/p4/typeChecking/typeChecker.cpp)
- [frontends/p4/typeChecking/typeChecker.h](frontends/p4/typeChecking/typeChecker.h)
- [ir/base.cpp](ir/base.cpp)
- [ir/base.def](ir/base.def)
- [ir/dbprint-expression.cpp](ir/dbprint-expression.cpp)
- [ir/dbprint-p4.cpp](ir/dbprint-p4.cpp)
- [ir/dbprint-stmt.cpp](ir/dbprint-stmt.cpp)
- [ir/dbprint-type.cpp](ir/dbprint-type.cpp)
- [ir/dbprint.cpp](ir/dbprint.cpp)
- [ir/dbprint.h](ir/dbprint.h)
- [ir/expression.def](ir/expression.def)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.def](ir/ir.def)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/type.cpp](ir/type.cpp)
- [ir/type.def](ir/type.def)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [tools/ir-generator/CMakeLists.txt](tools/ir-generator/CMakeLists.txt)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>





This page documents the Intermediate Representation (IR) structure in p4c, which is defined declaratively using `.def` files and generated into C++ classes by the `ir-generator` tool. The IR forms a hierarchical tree of nodes representing P4 programs, with automatically generated methods for visitor pattern dispatch, equality comparison, JSON serialization, and validation. For information about traversing and transforming the IR, see [Visitor Pattern](#3.2).

## The .def File System

The p4c IR is defined declaratively in `.def` files rather than directly in C++ code. This allows for automatic generation of boilerplate code including constructors, visitor dispatch, equality operators, and JSON serialization methods.

### IR Definition Files

**Diagram: IR Definition File Organization**

```mermaid
flowchart TD
    base["ir/base.def"]
    type["ir/type.def"]
    expr["ir/expression.def"]
    ir["ir/ir.def"]
    backend["backends/*/ir.def<br/>(backend-specific)"]
    
    base -->|"Base classes:<br/>Node, Expression,<br/>Type, Declaration"| irgen["ir-generator"]
    type -->|"Type hierarchy:<br/>Type_Bits, Type_Struct,<br/>Type_Header, etc."| irgen
    expr -->|"Expressions:<br/>Operations, Literals,<br/>Casts, etc."| irgen
    ir -->|"Program structure:<br/>P4Program, P4Parser,<br/>P4Control, P4Table"| irgen
    backend -->|"Backend extensions"| irgen
    
    irgen -->|generates| generated["ir/ir-generated.h<br/>ir/ir-generated.cpp"]
```

Sources: [ir/base.def:1-27](), [ir/type.def:1-9](), [ir/expression.def:1-7](), [ir/ir.def:1-10]()

### Definition Syntax

The `.def` files use a custom syntax parsed by `ir-generator.ypp`. Key constructs include:

| Construct | Syntax | Purpose |
|-----------|--------|---------|
| **Class** | `class ClassName : ParentClass { ... }` | Define a concrete IR node class |
| **Abstract** | `abstract ClassName : ParentClass { ... }` | Define an abstract base class |
| **Interface** | `interface IName { ... }` | Define an interface |
| **Field** | `Type fieldName;` | Declare a field in the class |
| **Optional** | `optional Type fieldName;` | Field with default value/nullable |
| **Inline** | `inline Type fieldName;` | Field stored by value, not pointer |
| **NullOK** | `NullOK Type fieldName;` | Pointer field allowed to be null |

Sources: [tools/ir-generator/ir-generator.ypp:200-500](), [ir/base.def:42-55]()

**Example IR Definition:**

```
class Constant : Literal {
    big_int value;
    optional unsigned base;
    
    inline Constant(int v, unsigned base = 10) :
        Literal(Type_InfInt::get()), value(v), base(base) {}
    
    toString { return absl::StrCat(value); }
}
```

Sources: [ir/expression.def:270-309]()

## The ir-generator Tool

The `ir-generator` tool processes `.def` files to generate C++ classes with automatic code generation for standard methods.

**Diagram: IR Generation Pipeline**

```mermaid
flowchart LR
    def["*.def files"] --> lexer["ir-generator lexer"]
    lexer --> parser["ir-generator.ypp<br/>Bison parser"]
    parser --> irclass["IrClass objects<br/>(in-memory representation)"]
    irclass --> methodgen["Method generation<br/>(tools/ir-generator/methods.cpp)"]
    methodgen --> header["ir-generated.h"]
    methodgen --> impl["ir-generated.cpp"]
    
    subgraph "Generated Methods"
        eq["operator=="]
        equiv["equiv()"]
        visitor["apply_visitor_*()"]
        json["toJSON()"]
        validate["validate()"]
    end
    
    methodgen --> eq
    methodgen --> equiv
    methodgen --> visitor
    methodgen --> json
    methodgen --> validate
```

Sources: [tools/ir-generator/ir-generator.ypp:1-50](), [tools/ir-generator/irclass.h:1-50](), [tools/ir-generator/methods.cpp:1-50]()

### Automatically Generated Methods

The ir-generator creates several methods for each IR class:

| Method | Purpose | Location |
|--------|---------|----------|
| `operator==` | Structural equality comparison | Generated in `.cpp` file |
| `equiv()` | Equivalence comparison (ignores IDs) | Generated in `.cpp` file |
| `apply_visitor_*()` | Visitor pattern dispatch | Generated in `.h` file |
| `visit_children()` | Visit child nodes | Generated in `.cpp` file |
| `toJSON()` | Serialize to JSON | Generated in `.cpp` file |
| `validate()` | Run validation checks | Generated in `.cpp` file |
| `node_type_name()` | Return type name as string | Generated in `.h` file |

Sources: [tools/ir-generator/methods.cpp:39-77](), [tools/ir-generator/methods.cpp:78-106]()

**Example Generated Code Structure:**

For a class defined in a `.def` file, ir-generator produces:

```cpp
// In ir-generated.h
class Constant : public Literal {
 public:
    big_int value;
    unsigned base;
    
    // Constructors
    Constant(const Type *type, big_int value, unsigned base = 10);
    
    // Generated methods
    const char *node_type_name() const override { return "Constant"; }
    bool operator==(const Constant &a) const;
    bool equiv(const Node &a_) const override;
    void visit_children(Visitor &v) const override;
    void toJSON(JSONGenerator &json) const override;
    DECLARE_TYPEINFO(Constant, Literal);
};
```

Sources: [tools/ir-generator/methods.cpp:200-300]()

## IR Node Hierarchy

The generated IR creates a class hierarchy with `Node` as the root. This hierarchy is defined across multiple `.def` files.

**Diagram: Core IR Class Hierarchy**

```mermaid
classDiagram
    class INode {
        <<interface>>
        +getNode() Node*
        +toJSON(JSONGenerator)
        +validate()
    }
    
    class Node {
        +SourceInfo srcInfo
        +int id
        +apply_visitor(Visitor)
        +clone()
        +operator==()
        +equiv()
    }
    
    class StatOrDecl {
        <<abstract>>
    }
    
    class Expression {
        +Type type
    }
    
    class Type {
        <<abstract>>
        +getP4Type() Type*
        +width_bits() int
    }
    
    class Declaration {
        <<abstract>>
        +ID name
        +long declid
        +getName() ID
    }
    
    class Statement {
        <<abstract>>
    }
    
    INode <|.. Node
    Node <|-- Expression
    Node <|-- Type
    Node <|-- StatOrDecl
    StatOrDecl <|-- Declaration
    StatOrDecl <|-- Statement
```

Sources: [ir/node.h:66-96](), [ir/base.def:28-46](), [ir/base.def:132-146](), [ir/base.def:164-175]()

### Key Base Classes

The IR hierarchy includes several abstract base classes that define major categories:

- **`INode`**: Interface for all IR nodes, provides basic methods
- **`Node`**: Concrete base class with visitor support and source info
- **`Expression`**: Base for all P4 expressions (has a `type` field)
- **`Type`**: Base for all type representations
- **`Declaration`**: Base for named declarations (has a `name` and `declid`)
- **`Statement`**: Base for all P4 statements
- **`StatOrDecl`**: Union of statements and declarations

Sources: [ir/base.def:28-175]()

## IR Node Storage and Management

The IR uses specialized containers to store collections of nodes, which are themselves IR nodes.

```mermaid
classDiagram
    class "Node" {
    }
    
    class "VectorBase" {
        +size(): size_t
        +empty(): bool
        +begin(): iterator
        +end(): iterator
    }
    
    class "Vector~T~" {
        -safe_vector~const T *~ vec
        +push_back(const T *): void
        +pop_back(): void
        +operator[](size_t): const T *
        +range(): RangeIter
    }
    
    class "IndexedVector~T~" {
        -string_map~const IDeclaration *~ declarations
        +getDeclaration(cstring): const T *
        +getDeclByName(cstring): IDeclaration *
        +insertByName(T *): void
        +clear(): void
    }
    
    Node <|-- VectorBase
    VectorBase <|-- "Vector~T~"
    "Vector~T~" <|-- "IndexedVector~T~"
```

Sources: [ir/vector.h:35-54](), [ir/vector.h:58-63](), [ir/indexed_vector.h:39-42]()

Key features of IR node containers:

1. **Vector\<T\>**: A container that stores a collection of IR nodes of type T. It inherits from `Node`, so it can be stored in the IR tree and visited by visitors.

2. **IndexedVector\<T\>**: Extends Vector with name-based lookup capability, primarily used for declarations that have names and need to be looked up by name.

## Type Hierarchy (ir/type.def)

The `ir/type.def` file defines the type system hierarchy. Types are IR nodes themselves and are used to represent P4 type information throughout the compiler.

**Diagram: Type System Hierarchy**

```mermaid
classDiagram
    class Type {
        <<abstract>>
        +getP4Type() Type*
        +width_bits() int
    }
    
    class Type_Base {
        <<abstract>>
    }
    
    class Type_Boolean {
        +width_bits() 1
        +get() Type_Boolean*
    }
    
    class Type_Bits {
        +int size
        +bool isSigned
        +get(int, bool) Type_Bits*
    }
    
    class Type_Varbits {
        +int size
        +get(int) Type_Varbits*
    }
    
    class Type_Declaration {
        <<abstract>>
        +ID name
        +long declid
    }
    
    class Type_StructLike {
        <<abstract>>
        +Vector~Annotation~ annotations
        +TypeParameters typeParameters
        +IndexedVector~StructField~ fields
        +getField(cstring) StructField*
    }
    
    class Type_Struct {
    }
    
    class Type_Header {
    }
    
    class Type_HeaderUnion {
    }
    
    class Type_Var {
        +cstring name
        +getVarName() cstring
    }
    
    Type <|-- Type_Base
    Type <|-- Type_Declaration
    Type_Base <|-- Type_Boolean
    Type_Base <|-- Type_Bits
    Type_Base <|-- Type_Varbits
    Type_Declaration <|-- Type_Var
    Type_Declaration <|-- Type_StructLike
    Type_StructLike <|-- Type_Struct
    Type_StructLike <|-- Type_Header
    Type_StructLike <|-- Type_HeaderUnion
```

Sources: [ir/type.def:1-100](), [ir/type.def:135-152](), [ir/type.def:174-220](), [ir/type.def:270-275](), [ir/type.def:396-446](), [ir/type.def:448-451]()

### Key Type Classes

**Primitive Types** (defined in `ir/type.def`):
- `Type_Boolean`: Boolean type (width = 1 bit) [ir/type.def:139-160]()
- `Type_Bits`: Fixed-width bit types `bit<N>` or `int<N>` [ir/type.def:181-202]()
- `Type_Varbits`: Variable-width fields `varbit<N>` [ir/type.def:223-244]()
- `Type_Void`: Void type for functions with no return [ir/type.def:300-310]()
- `Type_String`: String literals [ir/type.def:312-322]()

**Structured Types**:
- `Type_Struct`: P4 structs [ir/type.def:453-456]()
- `Type_Header`: P4 headers (with validity bit) [ir/type.def:458-461]()
- `Type_HeaderUnion`: Header unions [ir/type.def:463-466]()
- `Type_Enum`: Enumeration types [ir/type.def:468-471]()
- `Type_SerEnum`: Serializable enums with underlying type [ir/type.def:473-476]()

**Type Variables**:
- `Type_Var`: Type parameters for generic types [ir/type.def:396-405]()
- `Type_InfInt`: Infinite-precision integer (for untyped constants) [ir/type.def:324-334]()

Sources: [ir/type.def:135-363]()

### Type Factory Methods

Many type classes provide static factory methods with caching for common instances:

```cpp
// From generated code
class Type_Bits : public Type_Base {
    static const Type_Bits* get(int size, bool isSigned = false);
    // Returns cached instance for common bit widths
};

class Type_Boolean : public Type_Base {
    static const Type_Boolean* get();
    // Singleton - only one instance exists
};
```

Sources: [ir/type.def:174-197](), [ir/type.def:135-152]()

## Expression Hierarchy (ir/expression.def)

The `ir/expression.def` file defines P4 expressions, including operations, literals, and complex expressions like member access and function calls.

**Diagram: Expression Class Organization**

```mermaid
classDiagram
    class Expression {
        +Type type
    }
    
    class Operation {
        <<abstract>>
        +getPrecedence() int
        +getStringOp() cstring
    }
    
    class Operation_Unary {
        +Expression expr
    }
    
    class Neg {
        +stringOp "-"
    }
    
    class Cmpl {
        +stringOp "~"
    }
    
    class LNot {
        +stringOp "!"
    }
    
    class Operation_Binary {
        +Expression left
        +Expression right
    }
    
    class Add {
        +stringOp "+"
        +precedence Prec_Add
    }
    
    class Mul {
        +stringOp "*"
        +precedence Prec_Mul
    }
    
    class BAnd {
        +stringOp "&"
        +precedence Prec_BAnd
    }
    
    class Literal {
        <<abstract>>
    }
    
    class Constant {
        +big_int value
        +unsigned base
        +handleOverflow()
    }
    
    class BoolLiteral {
        +bool value
    }
    
    class PathExpression {
        +Path path
    }
    
    class Member {
        +Expression expr
        +ID member
    }
    
    Expression <|-- Operation
    Expression <|-- Literal
    Expression <|-- PathExpression
    Expression <|-- Member
    Operation <|-- Operation_Unary
    Operation <|-- Operation_Binary
    Operation_Unary <|-- Neg
    Operation_Unary <|-- Cmpl
    Operation_Unary <|-- LNot
    Operation_Binary <|-- Add
    Operation_Binary <|-- Mul
    Operation_Binary <|-- BAnd
    Literal <|-- Constant
    Literal <|-- BoolLiteral
```

Sources: [ir/expression.def:1-100](), [ir/expression.def:9-38](), [ir/expression.def:40-61](), [ir/expression.def:72-249](), [ir/expression.def:267-500]()

### Expression Categories

**Operations** (defined with `stringOp` and `precedence`):
- **Unary**: `Neg` (-), `Cmpl` (~), `LNot` (!), `UPlus` (+) [ir/expression.def:22-42]()
- **Binary Arithmetic**: `Add`, `Sub`, `Mul`, `Div`, `Mod`, `AddSat`, `SubSat` [ir/expression.def:76-154]()
- **Binary Bitwise**: `BAnd`, `BOr`, `BXor`, `Shl`, `Shr` [ir/expression.def:155-234]()
- **Binary Logical**: `LAnd`, `LOr` [ir/expression.def:235-253]()
- **Relational**: `Equ`, `Neq`, `Lss`, `Leq`, `Grt`, `Geq` [ir/expression.def:178-201]()

**Literals**:
- `Constant`: Integer constants with arbitrary precision (`big_int`) [ir/expression.def:270-309]()
- `BoolLiteral`: Boolean true/false [ir/expression.def:311-320]()
- `StringLiteral`: String constants [ir/expression.def:322-331]()

**Complex Expressions**:
- `PathExpression`: References to named entities [ir/expression.def:333-342]()
- `Member`: Member access (e.g., `hdr.ipv4.dstAddr`) [ir/expression.def:344-353]()
- `ArrayIndex`: Array/header stack indexing [ir/expression.def:355-364]()
- `Slice`: Bit slicing operations [ir/expression.def:366-375]()
- `Cast`: Type casts [ir/expression.def:377-386]()
- `MethodCallExpression`: Function/method calls [ir/expression.def:388-397]()
- `ConstructorCallExpression`: Constructor invocations [ir/expression.def:399-408]()

Sources: [ir/expression.def:1-700]()

### Special Expression Features

**String Operators**: The `.def` syntax `stringOp = "+"` automatically generates `getStringOp()` method:

```
class Add : Operation_Binary {
    stringOp = "+";
    precedence = DBPrint::Prec_Add;
}
```

**Precedence**: The `precedence` field controls pretty-printing parenthesization:

```
class Mul : Operation_Binary {
    stringOp = "*";
    precedence = DBPrint::Prec_Mul;  // Higher than Add
}
```

Sources: [ir/expression.def:72-130]()

## Program Structure (ir/ir.def)

The `ir/ir.def` file defines top-level P4 program constructs including parsers, controls, tables, and actions.

**Diagram: Program Structure Classes**

```mermaid
classDiagram
    class P4Program {
        +Vector~Node~ objects
        +getDeclarations() Enumerator*
    }
    
    class Type_Declaration {
        <<abstract>>
        +ID name
        +long declid
    }
    
    class P4Parser {
        +Type_Parser type
        +ParameterList constructorParams
        +IndexedVector~Declaration~ parserLocals
        +IndexedVector~ParserState~ states
        +getApplyMethodType() Type_Method*
    }
    
    class ParserState {
        +ID name
        +Vector~Annotation~ annotations
        +IndexedVector~StatOrDecl~ components
        +Expression selectExpression
    }
    
    class P4Control {
        +Type_Control type
        +ParameterList constructorParams
        +IndexedVector~Declaration~ controlLocals
        +BlockStatement body
        +getApplyMethodType() Type_Method*
    }
    
    class P4Action {
        +Vector~Annotation~ annotations
        +ParameterList parameters
        +BlockStatement body
    }
    
    class P4Table {
        +Vector~Annotation~ annotations
        +TableProperties properties
        +getActionList() ActionList*
        +getKey() Key*
    }
    
    class Declaration_Instance {
        +Type type
        +Vector~Argument~ arguments
        +NameMap~Property~ properties
    }
    
    P4Program --> P4Parser
    P4Program --> P4Control
    P4Program --> P4Action
    P4Program --> P4Table
    P4Program --> Declaration_Instance
    P4Parser --> ParserState
    P4Parser --> Type_Declaration
    P4Control --> Type_Declaration
```

Sources: [ir/ir.def:438-450](), [ir/ir.def:57-125](), [ir/ir.def:86-125](), [ir/ir.def:127-156](), [ir/ir.def:159-172](), [ir/ir.def:331-384](), [ir/ir.def:417-435]()

### Key Program Elements

**Top-Level Container**:
- `P4Program`: Root of the IR tree, contains a `Vector<Node>` of all top-level declarations [ir/ir.def:438-450]()

**Declarations**:
- `P4Parser`: Parser declarations with states and local variables [ir/ir.def:90-129]()
- `P4Control`: Control block declarations with local variables and body [ir/ir.def:132-156]()
- `P4Action`: Action definitions with parameters and body [ir/ir.def:159-172]()
- `P4Table`: Table definitions with properties (key, actions, entries, size) [ir/ir.def:331-384]()
- `Declaration_Instance`: Instantiations of externs, parsers, or controls [ir/ir.def:417-435]()

**Parser Components**:
- `ParserState`: Individual parser states with transition expressions [ir/ir.def:61-87]()
- `SelectExpression`: Select statements for parser transitions [ir/ir.def:200-209]()

**Table Components**:
- `TableProperties`: Container for table properties [ir/ir.def:386-395]()
- `Key`: Table key specification [ir/ir.def:397-406]()
- `ActionList`: List of actions in a table [ir/ir.def:408-415]()
- `EntriesList`: Constant entries for a table [ir/ir.def:417-426]()

Sources: [ir/ir.def:1-500]()

## Container Classes

The IR includes special container classes that are themselves IR nodes, allowing nested collections to be properly visited and serialized.

**Diagram: IR Container Types**

```mermaid
classDiagram
    class Node {
    }
    
    class VectorBase {
        <<abstract>>
        +size() size_t
        +empty() bool
        +VectorBase_begin() iterator
        +VectorBase_end() iterator
    }
    
    class Vector~T~ {
        -safe_vector~const T*~ vec
        +push_back(const T*)
        +at(size_t) const T*
        +operator[](size_t) const T*
        +erase(iterator)
    }
    
    class IndexedVector~T~ {
        -string_map~const IDeclaration*~ declarations
        +getDeclaration(cstring) const T*
        +getDeclByName(cstring) IDeclaration*
        +getDeclarations() Enumerator*
    }
    
    class NameMap~T~ {
        -ordered_map~cstring~ declarations
        +addUnique(cstring, const T*)
        +get(cstring) const T*
    }
    
    Node <|-- VectorBase
    VectorBase <|-- Vector
    Vector <|-- IndexedVector
    Node <|-- NameMap
```

Sources: [ir/vector.h:35-90](), [ir/indexed_vector.h:39-80](), [ir/namemap.h:1-50]()

### Container Details

**`Vector<T>`**: 
- Stores a sequence of IR node pointers [ir/vector.h:58-63]()
- Supports iteration, indexing, and modification [ir/vector.h:100-150]()
- Automatically visits children during traversal [ir/vector.h:152-160]()
- Example: `Vector<Expression>` for expression lists

**`IndexedVector<T>`**: 
- Extends `Vector<T>` with name-based lookup [ir/indexed_vector.h:39-42]()
- Maintains a `string_map` index for declarations [ir/indexed_vector.h:40]()
- Used for declaration lists (e.g., struct fields, parser states) [ir/ir.def:94]()
- Provides `getDeclaration(name)` for fast name lookup [ir/indexed_vector.h:50-51]()
- Example: `IndexedVector<StructField>` in `Type_Struct` [ir/type.def:440]()

**`NameMap<T>`**:
- Stores named IR nodes with guaranteed unique names [ir/namemap.h:1-50]()
- Backed by `ordered_map` for deterministic iteration [ir/namemap.h:17]()
- Used when order and naming both matter
- Example: `NameMap<Property>` in `Declaration_Instance` [ir/ir.def:421]()

Sources: [ir/vector.h:58-200](), [ir/indexed_vector.h:40-150]()

## Generated Code Features

The ir-generator automatically creates several important features for each IR class.

### Visitor Pattern Support

Every generated IR class includes methods for the visitor pattern:

```cpp
// Generated in ir-generated.h
class Add : public Operation_Binary {
 public:
    // Visitor dispatch methods (one per visitor type)
    bool apply_visitor_preorder(Visitor &v) override;
    void apply_visitor_postorder(Visitor &v) override;
    void apply_visitor_revisit(Visitor &v) override;
    
    // Visit children
    void visit_children(Visitor &v) override;
    void visit_children(Visitor &v) const override;
};
```

These methods enable the [Visitor Pattern](#3.2) to traverse and transform the IR.

Sources: [ir/node.h:54-66](), [ir/node.h:163-175]()

### Equality and Equivalence

The ir-generator creates two comparison methods:

- **`operator==`**: Structural equality (compares all fields including IDs) [ir/node.h:113]()
- **`equiv()`**: Semantic equivalence (ignores `declid` fields) [ir/node.h:117]()

```cpp
// Generated comparison logic
bool Add::operator==(const Add &a) const {
    return Operation_Binary::operator==(a)
        && left == a.left
        && right == a.right;
}

bool Add::equiv(const Node &a_) const {
    if (!Operation_Binary::equiv(a_)) return false;
    auto &a = static_cast<const Add &>(a_);
    return left->equiv(*a.left) && right->equiv(*a.right);
}
```

Sources: [tools/ir-generator/methods.cpp:39-106]()

### JSON Serialization

Each IR class gets a `toJSON()` method for serialization:

```cpp
void Add::toJSON(JSONGenerator &json) const {
    json.toJSON(this);  // Delegates to JSONGenerator
}
```

The `JSONGenerator` uses runtime type information to serialize all fields, and `JSONLoader` reconstructs the IR from JSON.

Sources: [ir/json_generator.h:39-150](), [ir/json_loader.h:1-100]()

### Validation

IR classes can include validation logic in their `.def` definitions:

```
class ParserState : Declaration {
    Expression selectExpression;
    
    validate {
        if (selectExpression != nullptr)
            BUG_CHECK(selectExpression->is<PathExpression>() ||
                      selectExpression->is<SelectExpression>(),
                      "%1%: unexpected select expression", selectExpression);
    }
}
```

The `validate()` method is called during IR construction in debug builds.

Sources: [ir/ir.def:57-83]()

## IR Debugging

The IR includes several facilities for debugging, including string conversion and dumping.

```mermaid
flowchart TD
    IR["IR Nodes"] --> TS["toString()"]
    IR --> DB["dbprint()"]
    
    subgraph "Debug Printing"
        DB --> OST["std::ostream"]
        TS --> STR["cstring"]
        STR --> OST
    end
    
    subgraph "Visualization"
        IR --> TP4["ToP4"]
        TP4 --> P4["P4 Source"]
    end
```

Sources: [frontends/p4/toP4/toP4.h](), [frontends/p4/toP4/toP4.cpp]()

The IR debugging facilities include:

1. **toString()**: Converts IR nodes to strings for debugging. [ir/node.h:106]()

2. **dbprint()**: Prints detailed information about IR nodes to a stream. [ir/node.h:98]()

3. **ToP4**: Converts IR back to P4 source code, useful for debugging transformations. [frontends/p4/toP4/toP4.cpp:31-48]()

---

# Page: Visitor Pattern

# Visitor Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/p4tools/common/lib/gen_eq.cpp](backends/p4tools/common/lib/gen_eq.cpp)
- [backends/p4tools/common/lib/gen_eq.h](backends/p4tools/common/lib/gen_eq.h)
- [backends/p4tools/common/lib/table_utils.cpp](backends/p4tools/common/lib/table_utils.cpp)
- [backends/p4tools/common/lib/table_utils.h](backends/p4tools/common/lib/table_utils.h)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.h](ir/ir.h)
- [ir/irutils.cpp](ir/irutils.cpp)
- [ir/irutils.h](ir/irutils.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/call_graph_test.cpp](test/gtest/call_graph_test.cpp)
- [test/gtest/dumpjson.cpp](test/gtest/dumpjson.cpp)
- [test/gtest/exception_test.cpp](test/gtest/exception_test.cpp)
- [test/gtest/format_test.cpp](test/gtest/format_test.cpp)
- [test/gtest/gtestp4c.cpp](test/gtest/gtestp4c.cpp)
- [test/gtest/helpers.cpp](test/gtest/helpers.cpp)
- [test/gtest/helpers.h](test/gtest/helpers.h)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [test/gtest/opeq_test.cpp](test/gtest/opeq_test.cpp)
- [test/gtest/source_file_test.cpp](test/gtest/source_file_test.cpp)
- [test/gtest/transforms.cpp](test/gtest/transforms.cpp)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>





## Purpose and Scope

The Visitor Pattern infrastructure provides the core mechanism for traversing and transforming the IR tree in P4C. This page documents the visitor framework including `Inspector`, `Modifier`, `Transform`, and `ControlFlowVisitor` classes that enable read-only inspection, in-place modification, node replacement, and data-flow analysis respectively.

For information about how visitors are orchestrated in sequences, see [Pass Manager](#3.3). For details about the IR node structure that visitors traverse, see [IR Structure](#3.1).

## Overview

P4C uses a double-dispatch visitor pattern to traverse and transform IR trees. The pattern is implemented through a base `Visitor` class and three main specializations:

```mermaid
graph TB
    Visitor["Visitor<br/>(Base Class)"]
    Inspector["Inspector<br/>(Read-Only)"]
    Modifier["Modifier<br/>(In-Place Clone)"]
    Transform["Transform<br/>(Node Replacement)"]
    CFV["ControlFlowVisitor<br/>(Data-Flow Analysis)"]
    
    Visitor --> Inspector
    Visitor --> Modifier
    Visitor --> Transform
    Visitor --> CFV
    
    Inspector --> InspExample["Example: TypeInference,<br/>SideEffectDetection"]
    Modifier --> ModExample["Example: SimplifyControlFlow,<br/>RemoveUnusedDeclarations"]
    Transform --> TransExample["Example: DoConstantFolding,<br/>SimplifyDefUse"]
    CFV --> CFExample["Example: ReachabilityAnalysis,<br/>DefiniteAssignment"]
```

Each IR node class (derived from `IR::Node`) provides `apply_visitor_preorder` and `apply_visitor_postorder` methods for each visitor type. The visitor framework automatically handles tree traversal, cloning when needed, and tracking visited nodes.

**Sources:** [ir/visitor.h:75-471](), [ir/visitor.cpp:48-433]()

## Visitor Base Class

The `Visitor` base class provides core functionality for all visitor types:

| Feature | Description | Location |
|---------|-------------|----------|
| Context Stack | Linked list tracking parent nodes during traversal | [ir/visitor.h:47-69]() |
| `visitDagOnce` | Controls whether shared nodes are visited once or multiple times | [ir/visitor.h:327-334]() |
| `apply_visitor` | Main traversal entry point (virtual) | [ir/visitor.h:123]() |
| `init_apply` / `end_apply` | Lifecycle hooks called at start/end of traversal | [ir/visitor.h:111-118]() |
| Context Navigation | `getContext()`, `findContext<T>()`, `getOriginal()` | [ir/visitor.h:230-305]() |

### Context Mechanism

```mermaid
graph LR
    subgraph "Visitor Context Stack"
        C3["Context<br/>node=BlockStatement<br/>depth=3"]
        C2["Context<br/>node=IfStatement<br/>depth=2"]
        C1["Context<br/>node=P4Control<br/>depth=1"]
        C0["Context<br/>node=P4Program<br/>depth=0"]
    end
    
    C3 -->|parent| C2
    C2 -->|parent| C1
    C1 -->|parent| C0
    
    Current["Current Node<br/>Being Visited"] -.->|ctxt| C3
```

The context provides access to ancestor nodes during traversal. Each `Visitor_Context` stores:
- `node`: Current node being visited
- `original`: Original node before any modifications
- `parent`: Pointer to parent context
- `child_name`: Field name in parent
- `depth`: Nesting level

**Sources:** [ir/visitor.h:47-69](), [ir/visitor.cpp:436-458]()

## Inspector: Read-Only Traversal

`Inspector` performs read-only traversal without modifying the IR tree. It maintains a `Tracker` to record which nodes have been visited.

```mermaid
graph TB
    subgraph "Inspector Traversal"
        Start["apply_visitor(node)"]
        Check["Already visited?"]
        Busy["In progress?"]
        PreOrder["preorder(node)"]
        CheckPrune["Return false?"]
        Children["visit_children(node)"]
        PostOrder["postorder(node)"]
        Done["Mark as done"]
        
        Start --> Check
        Check -->|No| PreOrder
        Check -->|Yes, done| Skip["Skip node"]
        Check -->|Yes, busy| LoopRevisit["loop_revisit(node)"]
        PreOrder --> CheckPrune
        CheckPrune -->|false| Done
        CheckPrune -->|true| Children
        Children --> PostOrder
        PostOrder --> Done
    end
```

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `preorder(const IR::Node *)` | Called before visiting children | `bool` (false = prune) |
| `postorder(const IR::Node *)` | Called after visiting children | `void` |
| `revisit(const IR::Node *)` | Called when revisiting a node | `void` |
| `loop_revisit(const IR::Node *)` | Called when detecting a loop | `void` |

### Example Usage Pattern

```cpp
class FindTableApplications : public Inspector {
    std::set<const IR::P4Table*> appliedTables;
    
    bool preorder(const IR::MethodCallExpression* mce) override {
        if (auto table = isTableApply(mce)) {
            appliedTables.insert(table);
        }
        return true; // Continue visiting children
    }
};
```

**Sources:** [ir/visitor.h:413-435](), [ir/visitor.cpp:368-372, 510-536]()

## Modifier: In-Place Modification

`Modifier` enables in-place modification of the IR tree using clone-on-write semantics. When a node is visited, it is cloned, and modifications are made to the clone. If no changes occur, the original node is retained.

```mermaid
graph TB
    subgraph "Modifier Clone-on-Write"
        Original["Original Node"]
        Clone["Clone Node"]
        Forward["Forward Children<br/>(Apply previous results)"]
        PreMod["preorder(clone)<br/>(Can modify fields)"]
        VisitChildren["visit_children(clone)"]
        PostMod["postorder(clone)<br/>(Can modify fields)"]
        Changed{"Changed?"}
        ReturnClone["Return clone<br/>(tree changed)"]
        ReturnOrig["Return original<br/>(no change)"]
        
        Original --> Clone
        Clone --> Forward
        Forward --> PreMod
        PreMod --> VisitChildren
        VisitChildren --> PostMod
        PostMod --> Changed
        Changed -->|Yes| ReturnClone
        Changed -->|No| ReturnOrig
    end
```

### Key Characteristics

- **Clone on Write**: Each node is cloned before modification
- **Automatic Cloning**: Framework handles cloning transparently
- **Change Tracking**: `ChangeTracker` determines if modifications occurred
- **In-Place Semantics**: Modifications are made directly to cloned fields

### Example Usage Pattern

```cpp
class RemoveEmptyStatements : public Modifier {
    void postorder(IR::BlockStatement* block) override {
        // Remove empty statements from components
        auto it = block->components.begin();
        while (it != block->components.end()) {
            if ((*it)->is<IR::EmptyStatement>()) {
                it = block->components.erase(it);
            } else {
                ++it;
            }
        }
    }
};
```

**Sources:** [ir/visitor.h:385-411](), [ir/visitor.cpp:363-367, 473-508]()

## Transform: Node Replacement

`Transform` allows complete replacement of nodes in the IR tree. Unlike `Modifier`, `Transform` methods return pointers that specify the replacement node.

```mermaid
graph TB
    subgraph "Transform Node Replacement"
        Original["Original Node"]
        Clone["Clone Node"]
        PreTrans["preorder(clone)"]
        PreResult{"Returned different<br/>node?"}
        VisitChildren["visit_children(clone)"]
        PostTrans["postorder(clone)"]
        PostResult["Return final node"]
        
        Original --> Clone
        Clone --> PreTrans
        PreTrans --> PreResult
        PreResult -->|No| VisitChildren
        PreResult -->|Yes, prune| SkipChildren["Skip children<br/>(already visited)"]
        VisitChildren --> PostTrans
        PostTrans --> PostResult
        SkipChildren --> PostResult
    end
```

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `preorder(IR::Node *)` | Replace node before visiting children | `const IR::Node *` |
| `postorder(IR::Node *)` | Replace node after visiting children | `const IR::Node *` |
| `prune()` | Skip visiting children | `void` |

### Example Usage Pattern

```cpp
class ConstantFolding : public Transform {
    const IR::Node* postorder(IR::Add* add) override {
        // If both operands are constants, fold them
        auto left = add->left->to<IR::Constant>();
        auto right = add->right->to<IR::Constant>();
        if (left && right) {
            return new IR::Constant(left->value + right->value);
        }
        return add; // No change
    }
};
```

**Sources:** [ir/visitor.h:437-471](), [ir/visitor.cpp:373-377, 538-603]()

## ControlFlowVisitor: Data-Flow Analysis

`ControlFlowVisitor` extends `Inspector` to support data-flow analysis by handling control flow merge points. It automatically clones visitor state at branches and merges state at join points.

```mermaid
graph TB
    subgraph "Control Flow Visitor Flow Joining"
        Setup["SetupJoinPoints<br/>(Count incoming edges)"]
        Node1["Visit Node 1<br/>(Branch A)"]
        Node2["Visit Node 2<br/>(Branch B)"]
        JoinNode["Join Point Node<br/>(Has 2 parents)"]
        FirstVisit["First Visit:<br/>Clone & Store State"]
        SecondVisit["Second Visit:<br/>Merge Stored State"]
        Continue["Continue Traversal"]
        
        Setup --> Node1
        Setup --> Node2
        Node1 --> JoinNode
        Node2 --> JoinNode
        JoinNode --> FirstVisit
        FirstVisit -.->|Wait| Pause["Pause Traversal"]
        Pause -.->|Other branch| SecondVisit
        SecondVisit --> Continue
    end
```

### Flow Merge Protocol

1. **Setup Phase**: `SetupJoinPoints` counts incoming edges for each node
2. **First Visit**: Clone visitor state and store it
3. **Subsequent Visits**: Merge incoming state with stored state
4. **Final Visit**: After all parents visited, merge complete state and continue

### Abstract Methods to Implement

| Method | Purpose |
|--------|---------|
| `clone()` | Create copy of visitor for parallel flows |
| `flow_merge(Visitor &)` | Merge another visitor's state into this one |
| `flow_copy(ControlFlowVisitor &)` | Copy state from another visitor |
| `operator==` | Check if two visitors have equivalent state (for loops) |

### Example Usage Pattern

```cpp
class ReachabilityAnalysis : public ControlFlowVisitor {
    std::set<const IR::Node*> reachable;
    
    ControlFlowVisitor* clone() const override {
        return new ReachabilityAnalysis(*this);
    }
    
    void flow_merge(Visitor& other_) override {
        auto& other = static_cast<ReachabilityAnalysis&>(other_);
        reachable.insert(other.reachable.begin(), 
                        other.reachable.end());
    }
    
    bool preorder(const IR::Statement* stmt) override {
        reachable.insert(stmt);
        return true;
    }
};
```

**Sources:** [ir/visitor.h:476-616](), [ir/visitor.cpp:645-728]()

## Context and Navigation

Visitors provide rich context navigation APIs to access ancestor nodes during traversal:

### Context Access Methods

| Method | Description | Example |
|--------|-------------|---------|
| `getContext()` | Get parent context | `auto parent = getContext()->node;` |
| `getOriginal()` | Get original node before cloning | `auto orig = getOriginal<IR::P4Control>();` |
| `findContext<T>()` | Search up for ancestor of type T | `auto control = findContext<IR::P4Control>();` |
| `getParent<T>()` | Get immediate parent as type T | `auto ifStmt = getParent<IR::IfStatement>();` |
| `isInContext<T>()` | Check if ancestor of type T exists | `if (isInContext<IR::P4Parser>()) ...` |
| `getCurrentNode()` | Get current node being visited | `auto curr = getCurrentNode<IR::Expression>();` |

```mermaid
graph LR
    subgraph "Context Navigation Example"
        Program["P4Program"]
        Control["P4Control"]
        Apply["BlockStatement"]
        If["IfStatement"]
        Assign["AssignmentStatement"]
        
        Program --> Control
        Control --> Apply
        Apply --> If
        If --> Assign
        
        Current["Current: Assign"] -.->|getCurrentNode| Assign
        Current -.->|getParent| If
        Current -.->|findContext| Control
        Current -.->|findContext| Program
    end
```

**Sources:** [ir/visitor.h:230-305](), [ir/visitor.cpp:411-424]()

## DAG Traversal and visitDagOnce

The IR tree is actually a directed acyclic graph (DAG) where nodes can have multiple parents. The `visitDagOnce` flag controls whether shared nodes are visited once or multiple times:

### visitDagOnce Behavior

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `true` (default) | Visit each node only once | Most passes |
| `false` | Visit node every time it appears | Context-dependent analysis |

### Node Revisitation

```mermaid
graph TB
    subgraph "DAG with Shared Node"
        Root["Root"]
        Left["Left Branch"]
        Right["Right Branch"]
        Shared["Shared Node"]
        
        Root --> Left
        Root --> Right
        Left --> Shared
        Right --> Shared
    end
    
    subgraph "visitDagOnce = true"
        V1["Visit Shared<br/>(first time)"]
        V2["Skip Shared<br/>(already visited)"]
    end
    
    subgraph "visitDagOnce = false"
        V3["Visit Shared<br/>(from Left)"]
        V4["Visit Shared<br/>(from Right)"]
    end
```

### Dynamic Control

Visitors can override `visitDagOnce` behavior for specific nodes:
- `visitOnce()`: Force single visit for current node
- `visitAgain()`: Force revisit for current node

**Sources:** [ir/visitor.h:327-334, 373-374](), [ir/visitor.cpp:403-409]()

## Preorder and Postorder Hooks

The visitor pattern uses a double-dispatch mechanism where each IR node type can provide specialized behavior for each visitor type:

### Dispatch Mechanism

```mermaid
graph LR
    subgraph "Double Dispatch Flow"
        V["Visitor::apply_visitor(node)"]
        N["node->apply_visitor_preorder(this)"]
        Pre["preorder(node)<br/>(Specific IR type)"]
        Children["visit_children()"]
        Post["node->apply_visitor_postorder(this)"]
        PostOrder["postorder(node)<br/>(Specific IR type)"]
        
        V --> N
        N --> Pre
        Pre --> Children
        Children --> Post
        Post --> PostOrder
    end
```

### Method Resolution

For a visitor class `MyVisitor` visiting node type `IR::IfStatement`:

1. `node->apply_visitor_preorder(*this)` calls `preorder(this)` on the node
2. `IR::IfStatement::apply_visitor_preorder(Visitor &v)` calls `v.preorder(this)`
3. Virtual dispatch resolves to `MyVisitor::preorder(IR::IfStatement *)`
4. If not overridden, falls back to `MyVisitor::preorder(IR::Statement *)`
5. Continues up hierarchy to `MyVisitor::preorder(IR::Node *)`

### Return Value Semantics

| Visitor Type | preorder Return | postorder Return | Semantics |
|--------------|----------------|------------------|-----------|
| Inspector | `bool` | `void` | `false` = prune children |
| Modifier | `bool` | `void` | `false` = prune children |
| Transform | `const IR::Node *` | `const IR::Node *` | Return replacement node |

**Sources:** [ir/visitor.h:393-455](), [ir/visitor.cpp:612-643](), [ir/node.h:96-107]()

## Usage Patterns

### Pattern 1: Simple Inspector

Collect information without modifying the tree:

```cpp
class CountStatements : public Inspector {
    int count = 0;
    
    bool preorder(const IR::Statement*) override {
        count++;
        return true;
    }
    
    int getCount() const { return count; }
};
```

### Pattern 2: Conditional Modification

Modify only when conditions are met:

```cpp
class RenameVariable : public Modifier {
    cstring oldName, newName;
    
    void postorder(IR::PathExpression* path) override {
        if (path->path->name == oldName) {
            path->path->name = newName;
        }
    }
};
```

### Pattern 3: Structural Transform

Replace entire subtrees:

```cpp
class SimplifyIfTrue : public Transform {
    const IR::Node* postorder(IR::IfStatement* ifStmt) override {
        if (auto boolLit = ifStmt->condition->to<IR::BoolLiteral>()) {
            if (boolLit->value) {
                return ifStmt->ifTrue;  // Replace with then branch
            } else {
                return ifStmt->ifFalse; // Replace with else branch
            }
        }
        return ifStmt;
    }
};
```

### Pattern 4: Context-Aware Processing

Use context to make decisions:

```cpp
class FindLocalVariables : public Inspector {
    std::set<cstring> locals;
    
    bool preorder(const IR::Declaration_Variable* var) override {
        // Only collect if inside a P4Control
        if (findContext<IR::P4Control>()) {
            locals.insert(var->name);
        }
        return false; // Don't visit children of declaration
    }
};
```

### Pattern 5: Multi-Pass Pattern

Combine multiple visitor types:

```cpp
class TwoPassOptimizer : public PassManager {
    TwoPassOptimizer() {
        passes.push_back(new FindDeadCode());    // Inspector
        passes.push_back(new RemoveDeadCode());  // Modifier
    }
};
```

**Sources:** [ir/visitor.h:75-471](), Examples from [midend/local_copyprop.cpp:69-196]()

## Visitor Lifecycle and State Management

### Initialization and Cleanup

```mermaid
graph TB
    subgraph "Visitor Lifecycle"
        Create["Visitor Created"]
        Init["init_apply(root)"]
        Profile["Create profile_t"]
        Apply["apply_visitor(node)"]
        End["end_apply(root)"]
        Destroy["~profile_t<br/>(logs timing)"]
        
        Create --> Init
        Init --> Profile
        Profile --> Apply
        Apply --> End
        End --> Destroy
    end
```

### State Tracking Classes

| Class | Purpose | Used By |
|-------|---------|---------|
| `Tracker` | Tracks visited nodes (read-only) | `Inspector` |
| `ChangeTracker` | Tracks visited nodes + changes | `Modifier`, `Transform` |
| `flow_join_points_t` | Tracks control flow merge points | `ControlFlowVisitor` |

### Visit Status Tracking

Nodes can be in one of four states during traversal:

| Status | Description | Meaning |
|--------|-------------|---------|
| `New` | First time seeing node | Proceed with visit |
| `Revisit` | Seen before, visitOnce=false | Visit again |
| `Busy` | Currently being visited | Loop detected |
| `Done` | Visited and finished | Skip or call revisit() |

**Sources:** [ir/visitor.cpp:49-214, 353-401]()

## Helper Classes and Utilities

### SplitFlowVisit

Enables coroutine-like processing for control flow visitors:

```cpp
void IR::IfStatement::visit_children(Visitor &v) {
    SplitFlowVisit<Expression> split(v, condition);
    SplitFlowVisit<Statement> branches(v, ifTrue, ifFalse);
    split.run_visit();
    branches.run_visit();
}
```

Allows visiting different children with independent visitor state, automatically merging results.

### VisitFunctor

Wrap lambda functions as visitors:

```cpp
// Count tables in a single expression
int tableCount = 0;
program->apply(VisitFunctor([&](const IR::P4Table*) {
    tableCount++;
}));
```

### Convenience Functions

| Function | Purpose |
|----------|---------|
| `forAllMatching<T>(root, fn)` | Apply inspector function to all nodes of type T |
| `transformAllMatching<T>(root, fn)` | Apply transform function to all nodes of type T |
| `modifyAllMatching<T>(root, fn)` | Apply modifier function to all nodes of type T |

**Sources:** [ir/visitor.h:618-853](), [ir/visitor.cpp:1245-1271]()

---

# Page: Pass Manager

# Pass Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CPPLINT.cfg](CPPLINT.cfg)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [cmake/BDWGC.cmake](cmake/BDWGC.cmake)
- [cmake/config.h.cmake](cmake/config.h.cmake)
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/common/parseInput.cpp](frontends/common/parseInput.cpp)
- [frontends/common/parseInput.h](frontends/common/parseInput.h)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [ir/configuration.h](ir/configuration.h)
- [ir/id.h](ir/id.h)
- [ir/pass_manager.cpp](ir/pass_manager.cpp)
- [ir/pass_manager.h](ir/pass_manager.h)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/alloc_trace.cpp](lib/alloc_trace.cpp)
- [lib/alloc_trace.h](lib/alloc_trace.h)
- [lib/backtrace_exception.cpp](lib/backtrace_exception.cpp)
- [lib/backtrace_exception.h](lib/backtrace_exception.h)
- [lib/big_int.h](lib/big_int.h)
- [lib/big_int_util.cpp](lib/big_int_util.cpp)
- [lib/big_int_util.h](lib/big_int_util.h)
- [lib/bitops.h](lib/bitops.h)
- [lib/bitrange.h](lib/bitrange.h)
- [lib/bitvec.cpp](lib/bitvec.cpp)
- [lib/bitvec.h](lib/bitvec.h)
- [lib/bug_helper.h](lib/bug_helper.h)
- [lib/crash.cpp](lib/crash.cpp)
- [lib/cstring.cpp](lib/cstring.cpp)
- [lib/cstring.h](lib/cstring.h)
- [lib/gc.cpp](lib/gc.cpp)
- [lib/gc.h](lib/gc.h)
- [lib/hash.cpp](lib/hash.cpp)
- [lib/hash.h](lib/hash.h)
- [lib/indent.cpp](lib/indent.cpp)
- [lib/indent.h](lib/indent.h)
- [lib/log.cpp](lib/log.cpp)
- [lib/log.h](lib/log.h)
- [lib/ltbitmatrix.h](lib/ltbitmatrix.h)
- [lib/match.cpp](lib/match.cpp)
- [lib/match.h](lib/match.h)
- [lib/n4.h](lib/n4.h)
- [lib/safe_vector.h](lib/safe_vector.h)
- [lib/set.h](lib/set.h)
- [lib/sourceCodeBuilder.h](lib/sourceCodeBuilder.h)
- [lib/stringify.cpp](lib/stringify.cpp)
- [lib/stringify.h](lib/stringify.h)
- [lib/symbitmatrix.h](lib/symbitmatrix.h)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/bitvec_test.cpp](test/gtest/bitvec_test.cpp)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/cstring.cpp](test/gtest/cstring.cpp)
- [test/gtest/hash.cpp](test/gtest/hash.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [tools/cpplint.diff](tools/cpplint.diff)
- [tools/cpplint.py](tools/cpplint.py)

</details>



The Pass Manager is a core component of the P4C compiler infrastructure that orchestrates the execution of compiler passes on the Intermediate Representation (IR) of P4 programs. It provides a framework for sequencing, combining, and applying transformations to the IR, handling errors, and implementing debugging facilities. For information about the IR itself, see [Intermediate Representation (IR)](#3).

## Purpose and Role in the Compiler

The Pass Manager acts as the execution engine for compiler passes, which implement visitor patterns to traverse and modify the IR. It is responsible for:

1. Organizing passes into sequential execution pipelines
2. Handling errors and backtracking during pass execution
3. Providing debugging hooks for monitoring pass execution
4. Supporting specialized pass sequencing patterns like repetition

```mermaid
flowchart TD
    P4Source["P4 Source Code"] --> Parser["Parser"]
    Parser --> Frontend["Frontend Passes"]
    Frontend --> MiddleIR["Transformed IR"]
    MiddleIR --> Midend["Midend Passes"]
    Midend --> OptimizedIR["Optimized IR"]
    OptimizedIR --> Backend["Backend Passes"]
    Backend --> TargetCode["Target-specific Code"]
    
    subgraph "PassManager Orchestration"
        Frontend
        Midend
        Backend
    end
    
    class Frontend,Midend,Backend passManager;
```

*Diagram: The PassManager in P4C Compiler Pipeline*

Sources: [ir/pass_manager.h:40-44](), [frontends/p4/frontend.cpp:150-156](), [backends/p4test/midend.cpp:81-87]()

## Core Components and Architecture

The Pass Manager is built upon the visitor design pattern. It inherits from the `Visitor` class and extends it to coordinate the application of multiple visitors in sequence.

```mermaid
classDiagram
    class Visitor {
        +apply_visitor(IR::Node*): IR::Node*
        +init_apply(IR::Node*): profile_t
        +end_apply()
        #ctxt: Context*
        +name(): cstring
    }
    
    class Backtrack {
        +backtrack(trigger&): bool
        +never_backtracks(): bool
    }
    
    class PassManager {
        #passes: vector<Visitor*>
        #debugHooks: vector<DebugHook>
        #stop_on_error: bool
        #seqNo: unsigned
        +addPasses(...)
        +removePasses(vector<cstring>)
        +apply_visitor(IR::Node*): IR::Node*
        +addDebugHooks(DebugHook)
        +setStopOnError(bool)
    }
    
    class PassRepeated {
        -repeats: int
        +apply_visitor(IR::Node*): IR::Node*
    }
    
    class PassRepeatUntil {
        -predicate: function
        +apply_visitor(IR::Node*): IR::Node*
    }

    class PassIf {
        -cond: function
        +apply_visitor(IR::Node*): IR::Node*
    }
    
    Visitor <|-- PassManager
    Backtrack <|-- PassManager
    PassManager <|-- PassRepeated
    PassManager <|-- PassRepeatUntil
    PassManager <|-- PassIf
```

*Diagram: PassManager Class Hierarchy*

Sources: [ir/pass_manager.h:40-240](), [ir/visitor.h:75-105]()

### Key Components

1.  **PassManager**: The main class that manages a sequence of passes [ir/pass_manager.h:40-44]().
2.  **Visitor**: Base class for all compiler passes [ir/visitor.h:75-105]().
3.  **DebugHook**: Callback function for debugging and monitoring [ir/pass_manager.h:35-38]().
4.  **Specialized PassManagers**:
    *   **PassRepeated**: Repeats passes until there's no change in the IR or a fixed number of repeats [ir/pass_manager.h:146-160]().
    *   **PassRepeatUntil**: Repeats passes until a condition is met [ir/pass_manager.h:162-171]().
    *   **PassIf**: Executes passes only if a condition is met [ir/pass_manager.h:173-182]().

Sources: [ir/pass_manager.h:40-44](), [ir/pass_manager.h:129-170](), [ir/pass_manager.h:177-238]()

## Using the Pass Manager

### Creating and Configuring a Pass Manager

A `PassManager` is typically created and configured as follows:

```cpp
// Create a PassManager
PassManager passes;

// Add passes
passes.addPasses({
    new Pass1(),
    new Pass2(),
    new Pass3()
});

// Configure options
passes.setName("MyPassManager");
passes.setStopOnError(true);

// Add debug hooks
passes.addDebugHooks(myHooks);

// Apply to IR
const IR::Node* result = program->apply(passes);
```

You can also create a `PassManager` with an initializer list:

```cpp
PassManager passes({
    new Pass1(),
    new Pass2(),
    new Pass3()
});
```

Sources: [frontends/p4/frontend.cpp:161-281](), [backends/p4test/midend.cpp:90-177]()

### Specialized Pass Sequencing

`PassManager` offers specialized classes for common pass patterns:

```cpp
// Repeat passes until no changes occur
PassRepeated repeated({
    new Pass1(),
    new Pass2()
});

// Repeat passes until a condition is met
PassRepeatUntil repeatUntil(
    [&]() { return someCondition(); }, // Lambda function for the condition
    {
        new Pass1(),
        new Pass2()
    }
);

// Execute passes only if a condition is met
PassIf passIf(
    [&]() { return someOtherCondition(); }, // Lambda function for the condition
    {
        new Pass3(),
        new Pass4()
    }
);
```

Sources: [ir/pass_manager.h:129-170](), [ir/pass_manager.h:173-182](), [frontends/p4/frontend.cpp:191-199]()

## Pass Execution Flow

The following diagram illustrates how the `PassManager` executes a sequence of passes:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant PM as PassManager
    participant P1 as Pass 1
    participant P2 as Pass 2
    participant PN as Pass N

    Client->>PM: apply(node)
    Note over PM: Initialize pass execution (running = true)
    
    PM->>P1: init_apply(node)
    PM->>P1: apply_visitor(node)
    Note over P1: Process node
    P1-->>PM: transformed node
    PM->>PM: runDebugHooks(P1, node)
    PM->>PM: Increment seqNo
    
    PM->>P2: init_apply(transformedNode)
    PM->>P2: apply_visitor(transformedNode)
    Note over P2: Process node
    P2-->>PM: transformed node
    PM->>PM: runDebugHooks(P2, node)
    PM->>PM: Increment seqNo
    
    Note over PM: Continue with remaining passes
    
    PM->>PN: init_apply(transformedNode)
    PM->>PN: apply_visitor(transformedNode)
    Note over PN: Process node
    PN-->>PM: final result
    PM->>PM: runDebugHooks(PN, node)
    PM->>PM: Increment seqNo
    
    Note over PM: Set running = false
    PM-->>Client: final result
```

*Diagram: Pass Execution Flow*

Sources: [ir/pass_manager.cpp:62-110](), [ir/visitor.h:122-125]()

During execution:

1.  The `PassManager` calls `init_apply` on each pass [ir/pass_manager.cpp:83]().
2.  It then applies the pass to the current IR node via `apply_visitor` [ir/pass_manager.cpp:84]().
3.  Debug hooks are called after each pass completes [ir/pass_manager.cpp:115]().
4.  The result of each pass is used as input to the next pass.
5.  If a pass reports errors and `stop_on_error` is true, execution stops [ir/pass_manager.cpp:90-91]().

Sources: [ir/pass_manager.cpp:62-110]()

## Error Handling and Backtracking

The `PassManager` supports sophisticated error handling:

1.  **Error Detection**: Tracks the error count before and after each pass [ir/pass_manager.cpp:72]().
2.  **Early Exit**: Can be configured to stop after the first pass that reports an error (`stop_on_error` flag) [ir/pass_manager.h:47-48](), [ir/pass_manager.cpp:90-91]().
3.  **Backtracking**: Supports visitor passes that can backtrack to previous states using `Backtrack::trigger` [ir/pass_manager.cpp:93-114](). The `PassManager` maintains a stack of program states to revert to if a `Backtrack::trigger` is thrown [ir/pass_manager.cpp:63]().

```mermaid
flowchart TD
    Start["Start Pass Execution"] --> RunPass["Run Pass (Visitor::apply)"]
    RunPass --> ErrorCheck{"Error Count Increased?"}
    ErrorCheck -- "Yes & stop_on_error" --> EarlyExit["Early Exit"]
    ErrorCheck -- "No or !stop_on_error" --> DebugHook["Run Debug Hooks"]
    DebugHook --> NextPass{"More Passes?"}
    NextPass -- "Yes" --> RunPass
    NextPass -- "No" --> End["End Execution"]
    
    RunPass -- "Throws Backtrack::trigger" --> BacktrackHandler["Handle Backtracking"]
    BacktrackHandler --> RestoreState{"Restore Previous State?"}
    RestoreState -- "Yes (Pass can backtrack)" --> PreviousPass["Revert to Previous Pass"]
    RestoreState -- "No (No more states to revert)" --> PropagateBacktrack["Propagate Backtrack Up"]
    PreviousPass --> RunPass
```

*Diagram: Error Handling and Backtracking Flow*

Sources: [ir/pass_manager.cpp:81-83](), [ir/pass_manager.cpp:103-122]()

## Debugging Facilities

The `PassManager` provides built-in support for debugging:

1.  **Debug Hooks**: Custom callbacks that are called after each pass [ir/pass_manager.h:35-38](). These hooks can be added using `addDebugHook` or `addDebugHooks` [ir/pass_manager.h:109-122]().
2.  **Logging**: Detailed logging of pass execution and memory usage using the `LOGN` macros [lib/log.h:116-120](). The `LOG1` macro is used to log pass invocation [ir/pass_manager.cpp:83](). Memory usage is logged at level 3 [ir/pass_manager.cpp:86-88]().
3.  **Pass Naming**: Passes and `PassManager`s can be named for easier debugging using `setName()` [ir/visitor.h:103]().

Example debug hook:

```cpp
void myDebugHook(const char *manager, unsigned seqNo, const char *pass, const IR::Node *node) {
    std::cout << "Pass " << pass << " in " << manager << " (seq " << seqNo << ") produced:\n";
    // node->dbprint(std::cout); // Uncomment to print the IR after each pass
}

// Add to PassManager
passes.addDebugHooks({myDebugHook});
```

Sources: [ir/pass_manager.h:35-38](), [ir/pass_manager.cpp:90-96](), [lib/log.h:116-120](), [ir/pass_manager.cpp:83](), [ir/pass_manager.cpp:86-88]()

## Common Pass Types

Passes managed by the `PassManager` are implemented as visitors. There are three main types:

| Pass Type | Base Class | Purpose | Example |
|-----------|------------|---------|---------|
| Inspector | `Inspector` | Read-only analysis | `TypeChecker` [frontends/p4/typeChecking/typeChecker.h]() |
| Modifier | `Modifier` | In-place modification | `ConstantFolding` [frontends/common/constantFolding.h]() |
| Transform | `Transform` | Create new IR | `RemoveExits` [midend/removeExits.h]() |

Sources: [ir/visitor.h:385-414](), [ir/visitor.h:413-471]()

### Common Pass Patterns

Several common patterns are often used when implementing passes:

1.  **Simple Transformation**: A pass that transforms one IR node to another.
2.  **Analysis Pass**: Collects information without modifying the IR.
3.  **Analysis + Transform**: First analyzes the IR, then transforms it based on the analysis.
4.  **Repeated Application**: Applies a pass repeatedly until convergence, using `PassRepeated` [ir/pass_manager.h:146-160]().

Sources: [frontends/p4/frontend.cpp:191-199](), [backends/p4test/midend.cpp:202-214]()

## Real-World Examples

### Frontend Passes

The frontend pipeline in `P4::FrontEnd::run` [frontends/p4/frontend.cpp:180-281]() demonstrates a typical `PassManager` setup:

```cpp
PassManager passes({
    // Parse annotations
    new ParseAnnotationBodies(parseAnnotations, &typeMap),
    new PrettyPrint(options),
    // Basic validation
    new ValidateParsedProgram(),
    // Synthesize some built-in constructs
    new CreateBuiltins(),
    new CheckShadowing(),
    new WarnAboutUnusedDeclarations(*policy),
    // First pass of constant folding, before types are known --
    // may be needed to compute types.
    new ConstantFolding(constantFoldingPolicy),
    new ValidateSwitchStatements(),
    // Validate @name/@deprecated/@noWarn. Should run after constant folding.
    new ValidateStringAnnotations(),
    // Desugars direct parser and control applications
    // into instantiations followed by application
    new InstantiateDirectCalls(),
    new Deprecated(),
    // ... many more passes ...
});
```

Sources: [frontends/p4/frontend.cpp:161-195]()

### Midend Passes

The midend pipeline in `P4::P4Test::MidEnd::MidEnd` [backends/p4test/midend.cpp:71-177]() shows a more complex `PassManager` with `PassRepeated` and conditional passes:

```cpp
MidEnd::MidEnd(P4TestOptions &options, std::ostream *outStream) {
    // ... initialization ...
    addPasses(
        {new P4::DumpPipe("MidEnd start"),
         options.ndebug ? new P4::RemoveAssertAssume(&typeMap) : nullptr,
         new P4::RemoveMiss(&typeMap),
         new P4::EliminateNewtype(&typeMap),
         // ... many more passes ...
         new PassRepeated({
             new P4::LocalCopyPropagation(&typeMap),
             new P4::ConstantFolding(&typeMap),
         }),
         new P4::StrengthReduction(&typeMap),
         new P4::MoveDeclarations(),  // more may have been introduced
         new P4::SimplifyControlFlow(&typeMap, true),
         new P4::CompileTimeOperations(),
         new P4::TableHit(&typeMap),
         !options.preferSwitch ? new P4::EliminateSwitch(&typeMap) : nullptr,
         options.preferSwitch ? new P4::ElimActionRun() : nullptr,
         // ... more passes and PassRepeated blocks ...
        });
}
```

Sources: [backends/p4test/midend.cpp:90-177]()

## Conclusion

The Pass Manager is a crucial component of the P4C compiler, providing a flexible framework for organizing and executing compiler passes. It supports sophisticated error handling, debugging, and specialized pass sequencing patterns, enabling the implementation of complex compilation strategies for P4 programs.

By understanding the Pass Manager, you can better understand how the P4C compiler processes and transforms P4 programs, and potentially extend the compiler with your own passes.

Sources: [ir/pass_manager.h:40-44](), [ir/pass_manager.cpp:62-110]()

---

# Page: JSON Serialization

# JSON Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/extern.cpp](backends/bmv2/common/extern.cpp)
- [backends/bmv2/common/extern.h](backends/bmv2/common/extern.h)
- [backends/bmv2/common/globals.cpp](backends/bmv2/common/globals.cpp)
- [backends/bmv2/common/helpers.cpp](backends/bmv2/common/helpers.cpp)
- [backends/bmv2/common/helpers.h](backends/bmv2/common/helpers.h)
- [backends/bmv2/common/sharedActionSelectorCheck.h](backends/bmv2/common/sharedActionSelectorCheck.h)
- [backends/bmv2/psa_switch/psaSwitch.cpp](backends/bmv2/psa_switch/psaSwitch.cpp)
- [backends/bmv2/psa_switch/psaSwitch.h](backends/bmv2/psa_switch/psaSwitch.h)
- [backends/bmv2/simple_switch/simpleSwitch.cpp](backends/bmv2/simple_switch/simpleSwitch.cpp)
- [backends/bmv2/simple_switch/simpleSwitch.h](backends/bmv2/simple_switch/simpleSwitch.h)
- [backends/dpdk/control-plane/bfruntime_ext.cpp](backends/dpdk/control-plane/bfruntime_ext.cpp)
- [backends/dpdk/control-plane/bfruntime_ext.h](backends/dpdk/control-plane/bfruntime_ext.h)
- [cmake/GoogleTest.cmake](cmake/GoogleTest.cmake)
- [control-plane/bfruntime.cpp](control-plane/bfruntime.cpp)
- [control-plane/bfruntime.h](control-plane/bfruntime.h)
- [frontends/p4/defaultArguments.cpp](frontends/p4/defaultArguments.cpp)
- [frontends/p4/moveDeclarations.cpp](frontends/p4/moveDeclarations.cpp)
- [frontends/p4/moveDeclarations.h](frontends/p4/moveDeclarations.h)
- [frontends/p4/parserControlFlow.cpp](frontends/p4/parserControlFlow.cpp)
- [frontends/p4/parserControlFlow.h](frontends/p4/parserControlFlow.h)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [lib/json.cpp](lib/json.cpp)
- [lib/json.h](lib/json.h)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/frontend_test.cpp](test/gtest/frontend_test.cpp)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [test/gtest/json_test.cpp](test/gtest/json_test.cpp)
- [test/gtest/load_ir_from_json.cpp](test/gtest/load_ir_from_json.cpp)
- [testdata/p4_16_errors/serenum-typedef.p4](testdata/p4_16_errors/serenum-typedef.p4)
- [testdata/p4_16_errors_outputs/serenum-typedef.p4](testdata/p4_16_errors_outputs/serenum-typedef.p4)
- [testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err-1.p4.bfrt.json](testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err-1.p4.bfrt.json)
- [testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err.p4.bfrt.json](testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err.p4.bfrt.json)
- [testdata/p4_16_samples/issue2409.p4](testdata/p4_16_samples/issue2409.p4)
- [testdata/p4_16_samples/issue2599.p4](testdata/p4_16_samples/issue2599.p4)
- [testdata/p4_16_samples_outputs/issue2409-first.p4](testdata/p4_16_samples_outputs/issue2409-first.p4)
- [testdata/p4_16_samples_outputs/issue2409-frontend.p4](testdata/p4_16_samples_outputs/issue2409-frontend.p4)
- [testdata/p4_16_samples_outputs/issue2409-midend.p4](testdata/p4_16_samples_outputs/issue2409-midend.p4)
- [testdata/p4_16_samples_outputs/issue2409.p4](testdata/p4_16_samples_outputs/issue2409.p4)
- [testdata/p4_16_samples_outputs/issue2409.p4-stderr](testdata/p4_16_samples_outputs/issue2409.p4-stderr)
- [testdata/p4_16_samples_outputs/issue2599-first.p4](testdata/p4_16_samples_outputs/issue2599-first.p4)
- [testdata/p4_16_samples_outputs/issue2599-frontend.p4](testdata/p4_16_samples_outputs/issue2599-frontend.p4)
- [testdata/p4_16_samples_outputs/issue2599-midend.p4](testdata/p4_16_samples_outputs/issue2599-midend.p4)
- [testdata/p4_16_samples_outputs/issue2599.p4](testdata/p4_16_samples_outputs/issue2599.p4)
- [testdata/p4_16_samples_outputs/issue2599.p4-stderr](testdata/p4_16_samples_outputs/issue2599.p4-stderr)
- [testdata/p4_16_samples_outputs/pna-example-dpdk-optional.p4.bfrt.json](testdata/p4_16_samples_outputs/pna-example-dpdk-optional.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.bfrt.json](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-dpdk-table-entries-exact-ternary.p4.bfrt.json](testdata/p4_16_samples_outputs/psa-dpdk-table-entries-exact-ternary.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-dpdk-table-key-isValid4.p4.bfrt.json](testdata/p4_16_samples_outputs/psa-dpdk-table-key-isValid4.p4.bfrt.json)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)

</details>



## Purpose and Scope

This document describes the JSON serialization and deserialization system employed within the P4C compiler's Intermediate Representation (IR). It covers how IR nodes are converted to JSON for persistence, inspection, and communication, and how the JSON representation is converted back into the IR data structures.

This serialization system supports DAG-shaped IR, preserving node identity and types, and can optionally include source location information for debugging. It also relies on auto-generated methods triggered by the IR class definitions and uses the global `unpacker_table` to instantiate IR nodes during deserialization.

For broader context on the IR, see [IR Structure](#3.1). For visitor traversal patterns over IR nodes, see [Visitor Pattern](#3.2).

---

## Overview

JSON serialization is bidirectional:

- **Serialization**: IR nodes invoke `toJSON()` methods that recursively emit JSON objects via `JSONGenerator`.
- **Deserialization**: JSONLoader reads JSON and reconstructs IR nodes by invoking factory functions from `unpacker_table`.

The system supports sharing (DAGs) by referencing nodes by their unique IDs, ensuring a node is serialized only once but can be referenced multiple times. Each node stores type information for proper reconstruction.

```mermaid
graph TB
    subgraph "Serialization Flow"
        IRNode["IR::Node (in memory)"]
        JSONGen["JSONGenerator"]
        JSONText["JSON Text (file/stream)"]
    end
    
    subgraph "Deserialization Flow"
        JSONText2["JSON Text (file/stream)"]
        JSONLoader["JSONLoader"]
        IRNode2["IR::Node (in memory)"]
    end
    
    subgraph "Node Reference Tracking"
        NodeRefs["node_refs set/map"]
        NodeID["Node_ID field"]
    end
    
    subgraph "Type Dispatch"
        UnpackerTable["unpacker_table map<cstring, NodeFactoryFn>"]
        NodeType["Node_Type field"]
    end
    
    IRNode -->|node->toJSON(json)| JSONGen
    JSONGen -->|emit()| JSONText
    JSONGen -.->|tracks serialized ids| NodeRefs
    JSONGen -->|writes id| NodeID
    
    JSONText2 -->|reads| JSONLoader
    JSONLoader -->|calls fromJSON()| IRNode2
    JSONLoader -.->|caches loaded nodes| NodeRefs
    JSONLoader -->|reads id| NodeID
    JSONLoader -->|looks up factory| UnpackerTable
    JSONLoader -->|reads type| NodeType
    UnpackerTable -->|factory fn| IRNode2
```

Sources: [ir/json_generator.h:30-182](), [ir/json_loader.h:40-160](), [ir/node.h:53-110]()

---

## Core Components

### JSONGenerator

`JSONGenerator` is responsible for emitting JSON text representing IR nodes.

- Maintains a set `node_refs` of node IDs already serialized to handle DAG sharing.
- Keeps track of output JSON state to properly emit commas, indentation, and delimiters for objects and arrays.
- Supports emitting primitives, containers, maps, and complex IR nodes.
- Optionally emits detailed source information if `dumpSourceInfo` is enabled.
  
**Major Fields:**

| Field          | Type                        | Purpose                                         |
|----------------|-----------------------------|------------------------------------------------|
| `node_refs`    | `std::unordered_set<int>`   | Tracks already serialized node IDs             |
| `out`          | `std::ostream&`             | Output stream for JSON text                      |
| `dumpSourceInfo` | `bool`                    | Whether to include source location metadata     |
| `output_state` | Enum (`TOP`, `VEC_START`, etc.) | Controls JSON formatting state                  |

**Key Methods:**

| Method          | Description                                               |
|-----------------|-----------------------------------------------------------|
| `begin_vector()`  | Begin JSON array (`[`), returns RAII state restore object |
| `end_vector()`    | End JSON array (`]`) using RAII guard                   |
| `begin_object()`  | Begin JSON object (`{`), returns RAII state restore       |
| `end_object()`    | End JSON object (`}`) via RAII state restore             |
| `emit(tag, val)`  | Emit field `"tag": val`, calling appropriate `generate()`|
| `emit_tag(tag)`   | Emit field name only, prepare for emitting value next    |

Internally, `generate()` template methods branch on value type and handle IR nodes, containers, or primitives.

```mermaid
graph LR
    subgraph "JSONGenerator"
        BeginVector["begin_vector()"]
        EndVector["end_vector()"]
        BeginObject["begin_object()"]
        EndObject["end_object()"]
        Emit["emit(tag, val)"]
        EmitTag["emit_tag(tag)"]
    end
    
    BeginVector -->|returns| EndVector
    BeginObject -->|returns| EndObject
    Emit -->|calls| generate()
```

Sources: [ir/json_generator.h:30-182]()

---

### JSONLoader

`JSONLoader` reconstructs IR nodes from the JSON representation.

- Uses a map `node_refs` keyed by node IDs to cache and reuse nodes when shared via references.
- Reads JSON objects, extracts `Node_ID` and `Node_Type`.
- Looks up constructor functions in `unpacker_table` and calls `fromJSON()` constructors.
- Loads fields using `load()` method, supporting primitives and nested nodes.
  
**Major Fields:**

| Field          | Type                             | Purpose                                    |
|----------------|---------------------------------|--------------------------------------------|
| `node_refs`    | `std::unordered_map<int, Node*>` | Caches already loaded nodes by ID          |
| `json`         | `const JsonData*`                | Current JSON value being processed         |
| `json_root`    | `std::unique_ptr<JsonData>`      | Owned root JSON document                    |
| `locinfo`      | `JsonData::LocationInfo*`        | Optional source location info for errors   |

**Key Methods:**

| Method          | Description                                   |
|-----------------|-----------------------------------------------|
| `get_node(factory)` | Checks node cache by ID, else constructs node via factory |
| `load(field, var)`  | Load JSON field into per-type C++ variable  |
| `unpack_json(container)` | Load container elements recursively     |

```mermaid
graph TD
    subgraph "JSONLoader"
        GetNode["get_node(factory)"]
        Load["load(field, var)"]
        Unpack["unpack_json(container)"]
    end
    
    GetNode -->|cache lookup| ReturnCached["return existing node"]
    GetNode -->|new node| FactoryCall["call factory(json_loader)"]
    FactoryCall --> Load
    Load --> Unpack
```

Sources: [ir/json_loader.h:40-160]()

---

## Node Reference Management (DAG Handling)

### Serialization Behavior

During serialization with `JSONGenerator`:

- If a node's unique ID has **not** been seen before, emit the full node:
  - Emit `"Node_ID": id`
  - Emit `"Node_Type": class_name`
  - Emit full JSON fields via `toJSON()`
  - Add ID to `node_refs`
- If a node's ID **has** been serialized before, emit a reference:
  - Emit JSON object: `{"Node_ID": id}` only (no type or fields)

```mermaid
graph TD
    Start["Serialize IR Node"]
    IdSeen{"node.id in node_refs?"}
    EmitFull["Emit full node JSON with Node_ID and Node_Type"]
    EmitRef["Emit JSON {\"Node_ID\": id} (reference)"]
    
    Start --> IdSeen
    IdSeen -->|No| EmitFull
    IdSeen -->|Yes| EmitRef
```

**Example:**

```json
// First serialization of PathExpression node:
{
  "Node_ID": 42,
  "Node_Type": "PathExpression",
  "path": {
    "Node_ID": 100,
    "Node_Type": "Path",
    "name": "foo"
  }
}

// Later, reference to the same PathExpression:
{
  "Node_ID": 43,
  "Node_Type": "Member",
  "expr": {
    "Node_ID": 42
  }
}
```

Sources: [ir/json_generator.h:321-334](), [ir/visitor.cpp:59-214]()

### Deserialization Behavior

During deserialization with `JSONLoader`:

- Read `"Node_ID"`
- Check cache `node_refs` for existing node by that ID
- If cached, return cached node pointer
- Otherwise:
  - Read `"Node_Type"`
  - Look up constructor in `unpacker_table`
  - Call factory function: e.g. `NodeType::fromJSON(jsonLoader)`
  - Cache newly created node by ID
  - Return created node

This ensures node identity and shared substructures are preserved correctly as DAGs.

Sources: [ir/json_loader.h:108-134]()

---

## Auto-Generation of Serialization Methods

The serialization and deserialization code for each IR class is automatically generated by `ir-generator` based on `.def` files. This includes:

- `toJSON(JSONGenerator&) const` method
- JSONLoader constructor `T(JSONLoader&)` for deserialization
- Static factory function `fromJSON(JSONLoader&)`
- Registration in `IR::unpacker_table` map from type name to factory pointer

### Generated Methods Summary

| Method               | Signature                                  | Description                          |
|----------------------|--------------------------------------------|-------------------------------------|
| `toJSON`             | `void toJSON(JSONGenerator &json) const`  | Serialize class fields to JSON      |
| JSONLoader constructor| `T(JSONLoader &json)`                      | Deserialize fields from JSON         |
| `fromJSON`           | `static Node* fromJSON(JSONLoader &json)` | Factory; creates instance via constructor |

### toJSON Method Generation

`toJSON()` implementations:

- Call parent's `toJSON()` first (if it exists)
- For each field:
  - Skip SourceInfo fields (handled separately)
  - If `nullOK` and pointer is non-null, emit field
  - Otherwise emit field directly
- For inline fields, invoke their own `toJSON()` directly instead of pointer emission

**Snippet from generator [methods.cpp:341-360]:**

```cpp
"toJSON"_cs, {
    &NamedType::Void(),
    {new IrField(new ReferenceType(&NamedType::JSONGenerator()), "json"_cs)},
    CONST + IN_IMPL + OVERRIDE + INCL_NESTED,
    [](IrClass *cl, Util::SourceInfo srcInfo, cstring) -> cstring {
        std::stringstream buf;
        buf << "{" << std::endl;
        if (auto parent = cl->getParent())
            buf << cl->indent << parent->qualified_name(cl->containedIn) << "::toJSON(json);" << std::endl;
        for (auto f : *cl->getFields()) {
            if (f->type && *f->type == NamedType::SourceInfo())
                continue;
            buf << cl->indent;
            if (!f->isInline && f->nullOK)
                buf << "if (" << f->name << " != nullptr) ";
            if (f->isInline)
                buf << f->name << ".toJSON(json);";
            else
                buf << "json.emit(\"" << f->name << "\", " << f->name << ");";
            buf << std::endl;
        }
        buf << "}";
        return buf.str();
    }
}
```
This recursive emission ensures the JSON reflects the full IR structure.

Sources: [tools/ir-generator/methods.cpp:341-360]()

### fromJSON Factory Method Generation

The `fromJSON()` factory for each class is simple:

```cpp
static Node *fromJSON(JSONLoader &json) {
    return new ClassName(json);
}
```

The real deserialization logic resides in the constructor `ClassName(JSONLoader &json)`, which uses `json.load("field", field)` calls for each field.

Sources: [tools/ir-generator/methods.cpp:361-391]()

---

## Unpacker Table

This global map associates string `"Node_Type"` field values with factory functions that create node instances from JSON.

- Populated during build by the IR generator
- Contains one entry per concrete IR class
- Enables JSONLoader to perform dynamic dispatch to the correct constructor

```mermaid
graph LR
    subgraph "Unpacker Table Initialization"
        DefFiles[".def files"]
        IRGen["ir-generator"]
        Table["IR::unpacker_table (map<cstring, NodeFactoryFn>)"]
    end
    
    subgraph "Unpacker Table Entries"
        Entry1["\"P4Program\" -> &P4Program::fromJSON"]
        Entry2["\"PathExpression\" -> &PathExpression::fromJSON"]
        Entry3["\"Type_Bits\" -> &Type_Bits::fromJSON"]
        EntryN["..."]
    end
    
    subgraph "Runtime Usage"
        Loader["JSONLoader::get_node()"]
        Lookup["Read 'Node_Type'"]
        GetFactory["unpacker_table.at(type)"]
        CallFactory["factory(json_loader)"]
    end
    
    DefFiles --> IRGen
    IRGen --> Table
    Table --> Entry1
    Table --> Entry2
    Table --> Entry3
    Table --> EntryN
    
    Loader --> Lookup
    Lookup --> GetFactory
    GetFactory --> CallFactory
```

The map is defined in `ir-generated.cpp`:

```cpp
std::map<cstring, NodeFactoryFn> IR::unpacker_table = {
    {"P4Program"_cs, NodeFactoryFn(&IR::P4Program::fromJSON)},
    {"PathExpression"_cs, NodeFactoryFn(&IR::PathExpression::fromJSON)},
    {"Type_Bits"_cs, NodeFactoryFn(&IR::Type_Bits::fromJSON)},
    // ... all other concrete IR classes
};
```

Sources: [tools/ir-generator/irclass.cpp:178-192](), [ir/json_loader.h:117-130]()

---

## JSON Output Format

### Node JSON Object Format

Each IR node is serialized as a JSON object with these fields:

| Field        | Type    | Required | Description                                  |
|--------------|---------|----------|----------------------------------------------|
| `Node_ID`    | integer | Yes      | Unique node identifier                        |
| `Node_Type`  | string  | First occurrence | IR class name (emitted with node content)|
| `<field>`    | varies  | Per node | The IR node's fields serialized recursively |
| `Source_Info`| object  | Optional | Source location meta if `dumpSourceInfo`=true|

Example:

```json
{
  "Node_ID": 123,
  "Node_Type": "P4Program",
  "declarations": [...],
  "objects": [...]
}
```

### Vector Serialization

`IR::Vector<T>` instances serialize to JSON arrays with node metadata:

```json
{
  "Node_ID": 456,
  "Node_Type": "Vector<Declaration>",
  [
    { "Node_ID": 457, "Node_Type": "Declaration_Variable", ... },
    { "Node_ID": 458, "Node_Type": "Declaration_Constant", ... }
  ]
}
```

Sources: [ir/json_generator.h:193-213](), [ir/ir-inline.h:138-140]()

### Source Information

If enabled, detailed source info is included per node under `Source_Info`:

```json
{
  "Node_ID": 789,
  "Node_Type": "PathExpression",
  "path": { "Node_ID": 790, ... },
  "Source_Info": {
    "filename": "file.p4",
    "line": 42,
    "column": 10,
    "source_fragment": "x + y"
  }
}
```

Sources: [ir/node.cpp:98-107](), [ir/node.cpp:140-156]()

---

## Usage Patterns

### Serializing IR to a File

Example code snippet to serialize the IR with source info:

```cpp
if (!options.dumpJsonFile.empty())
    JSONGenerator(*openFile(options.dumpJsonFile, true), true).emit(program);
```

This creates a `JSONGenerator` writing to the file and dumps the entire IR tree.

Sources: [backends/p4test/p4test.cpp:226-227]()

### Deserializing IR from a File

Example reading JSON into an IR node:

```cpp
std::ifstream json(options.file);
if (json) {
    JsonData::strict = true;
    JSONLoader loader(json);
    const IR::Node *node = nullptr;
    loader >> node;
    if (!(program = node->to<IR::P4Program>()))
        error(ErrorType::ERR_INVALID, "%s is not a P4Program in json format", options.file);
}
```

The `operator>>` overload drives JSONLoader to reconstruct nodes.

Sources: [backends/p4test/p4test.cpp:158-169]()

### Round-Trip Consistency Testing

For testing, p4test verifies JSON serialization round-trips:

```cpp
if (options.debugJson) {
    std::stringstream ss1, ss2;
    JSONGenerator gen1(ss1), gen2(ss2);
    JsonData::strict = true;
    gen1.emit(program);

    const IR::Node *node = nullptr;
    JSONLoader loader(ss1);
    loader >> node;

    gen2.emit(node);
    if (ss1.str() != ss2.str()) {
        error(ErrorType::ERR_UNEXPECTED, "json mismatch");
        // Optional: diffs printed here
    }
}
```

Sources: [backends/p4test/p4test.cpp:228-248]()

---

## State Management in JSONGenerator

The generator maintains a JSON output state machine to properly format output:

```mermaid
stateDiagram-v2
    [*] --> TOP
    TOP --> VEC_START: begin_vector()
    TOP --> OBJ_START: begin_object()

    VEC_START --> VEC_MID: emit(first element)
    VEC_MID --> VEC_MID: emit(next element)
    VEC_MID --> VEC_END: end_vector()
    VEC_START --> VEC_END: end_vector()

    OBJ_START --> OBJ_AFTERTAG: emit_tag()
    OBJ_AFTERTAG --> OBJ_MID: emit(value)
    OBJ_MID --> OBJ_AFTERTAG: emit_tag()
    OBJ_START --> OBJ_END: end_object()
    OBJ_MID --> OBJ_END: end_object()

    VEC_END --> TOP
    OBJ_END --> TOP
```

This state machine ensures correct commas, line breaks, and indentation for syntactically valid JSON output.

Sources: [ir/json_generator.h:50-70]()

---

## Special Cases and Details

### Template Instantiations

Templates like `Vector<T>` and `IndexedVector<T>` serialize with their parameter types:

- `"Node_Type"` includes template argument (e.g., `"Vector<Expression>"`)
- Factories for template instantiations are generated and registered in `unpacker_table`
- Constructor and serializers operate on template instances properly

Sources: [ir/vector.h:188-189](), [ir/indexed_vector.h:215-218]()

### Inline Fields Serialization

Fields declared as `inline` (members embedded directly) serialize themselves by calling their own `toJSON()` rather than emitting a pointer field.

```cpp
if (f->isInline)
    buf << f->name << ".toJSON(json);";
else
    buf << "json.emit(\"" << f->name << "\", " << f->name << ");";
```

Sources: [tools/ir-generator/methods.cpp:350-357]()

### Variant Fields

Fields defined as `std::variant` are currently not straightforwardly serialized in JSON due to variant semantics and will require custom handling to serialize active index and value.

Sources: [tools/ir-generator/methods.cpp:310-340]()

---

# Summary

The P4C JSON serialization system is a robust, auto-generated, and extensible mechanism enabling full persistence and reconstruction of the compiler's IR state in JSON format. It manages node identity and type dispatch, supports complex IR topologies (DAGs), maintains source information, and integrates cleanly with the visitor traversal infrastructure.

---

# References / Sources

- ir/json_generator.h:30-182
- ir/json_loader.h:40-160
- ir/node.h:53-110
- ir/visitor.cpp:59-214
- tools/ir-generator/methods.cpp:310-391
- tools/ir-generator/irclass.cpp:178-192
- ir/vector.h:188-189
- ir/indexed_vector.h:215-218
- backends/p4test/p4test.cpp:158-169, 226-248

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/flex.bzl](bazel/flex.bzl)
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)

</details>



## Purpose and Scope

The Frontend is responsible for parsing P4 source code (both P4-14 and P4-16) and performing semantic analysis to produce a well-typed intermediate representation (IR) suitable for optimization and code generation. The frontend encompasses lexical analysis, syntactic parsing, symbol resolution, type inference, and various semantic validation passes.

For information about the Intermediate Representation data structures, see [Intermediate Representation (IR)](#3). For information about optimization passes that occur after the frontend, see [Build System](#2). For details about individual frontend subsystems, see the sub-pages: [Parsing and Lexing](#4.1), [Type Checking System](#4.2), [P4-14 to P4-16 Conversion](#4.3), [Definition-Use Analysis](#4.4), and [Frontend Pipeline](#4.5).

## Overview

The frontend transforms textual P4 source code into a typed, validated IR tree. It operates in several phases:

1.  **Lexical Analysis**: Tokenizes source files using Flex-generated lexers
2.  **Syntactic Analysis**: Parses token streams into an Abstract Syntax Tree (AST) using Bison-generated parsers
3.  **Semantic Analysis**: Performs type checking, symbol resolution, and various validation passes
4.  **IR Transformation**: Applies numerous transformation passes to normalize and validate the program

The entry point for the frontend is the `FrontEnd::run()` method in [frontends/p4/frontend.cpp:180-337](), which orchestrates all frontend passes through a `PassManager`.

```mermaid
graph TB
    subgraph "Input"
        P4_14["P4-14 Source<br/>.p4 files"]
        P4_16["P4-16 Source<br/>.p4 files"]
    end

    subgraph "Lexical Layer"
        V1Lexer["V1Lexer<br/>v1lexer.ll"]
        P4Lexer["P4Lexer<br/>p4lexer.ll"]
        Preprocessor["C Preprocessor"]
    end

    subgraph "Syntactic Layer"
        V1Parser["V1Parser<br/>v1parser.ypp"]
        P4Parser["P4Parser<br/>p4parser.ypp"]
        ParserDriver["P4ParserDriver<br/>parserDriver.cpp"]
    end

    subgraph "Semantic Layer"
        TypeInference["TypeInferenceBase<br/>typeChecker.cpp"]
        TypeMap["TypeMap<br/>typeMap.cpp"]
        ReferenceMap["ReferenceMap<br/>resolveReferences.cpp"]
        FromV1["FromV1<br/>programStructure.cpp"]
    end

    subgraph "Pass Management"
        FrontEnd["FrontEnd::run()<br/>frontend.cpp"]
        PassManager["PassManager<br/>pass_manager.h"]
    end

    subgraph "Output"
        TypedIR["IR::P4Program<br/>Typed IR"]
    end

    P4_14 --> Preprocessor
    P4_16 --> Preprocessor
    Preprocessor --> V1Lexer
    Preprocessor --> P4Lexer

    V1Lexer --> V1Parser
    P4Lexer --> P4Parser

    V1Parser --> ParserDriver
    P4Parser --> ParserDriver

    ParserDriver --> FromV1
    FromV1 --> TypeInference
    ParserDriver --> TypeInference

    TypeInference --> TypeMap
    TypeInference --> ReferenceMap

    FrontEnd --> PassManager
    PassManager --> TypeInference
    PassManager --> TypedIR
```

**Sources:** [frontends/p4/frontend.cpp:180-337](), [frontends/parsers/p4/p4parser.ypp](), [frontends/parsers/v1/v1parser.ypp](), [frontends/p4/typeChecking/typeChecker.cpp]()

## Frontend Architecture

The frontend is organized around several key abstractions and components:

```mermaid
graph TB
    subgraph "Parser Infrastructure"
        AbstractP4Lexer["AbstractP4Lexer<br/>Base lexer interface"]
        P4ParserDriver["P4ParserDriver<br/>Manages parsing state"]
        InputSources["InputSources<br/>Tracks source locations"]
        SourceInfo["SourceInfo<br/>Position information"]
    end

    subgraph "Type System"
        TypeInferenceBase["TypeInferenceBase<br/>Base type checker"]
        TypeChecking["TypeChecking<br/>PassManager wrapper"]
        TypeMap["TypeMap<br/>Expression → Type"]
        ReferenceMap["ReferenceMap<br/>Name → Declaration"]
        TypeVariableSubstitution["TypeVariableSubstitution<br/>Type unification results"]
    end

    subgraph "IR Construction"
        IRNode["IR::Node<br/>Base IR class"]
        P4Program["IR::P4Program<br/>Top-level AST"]
        Declaration["IR::Declaration<br/>Named entities"]
        Expression["IR::Expression<br/>Expressions with types"]
        Statement["IR::Statement<br/>Control flow"]
    end

    subgraph "Frontend Passes"
        ValidateParsedProgram["ValidateParsedProgram<br/>Basic checks"]
        CreateBuiltins["CreateBuiltins<br/>Add built-in types"]
        ConstantFolding["ConstantFolding<br/>Evaluate constants"]
        TypeInference["TypeInference<br/>Infer expression types"]
        SpecializeGenericTypes["SpecializeGenericTypes<br/>Type specialization"]
        SimplifyControlFlow["SimplifyControlFlow<br/>Remove dead code"]
    end

    P4ParserDriver --> InputSources
    P4ParserDriver --> P4Program

    P4Program --> ValidateParsedProgram
    ValidateParsedProgram --> CreateBuiltins
    CreateBuiltins --> ConstantFolding
    ConstantFolding --> TypeInference

    TypeInference --> TypeMap
    TypeInference --> ReferenceMap
    TypeInference --> TypeVariableSubstitution

    TypeInference --> SpecializeGenericTypes
    SpecializeGenericTypes --> SimplifyControlFlow

    InputSources --> SourceInfo

    P4Program --> IRNode
    IRNode --> Declaration
    IRNode --> Expression
    IRNode --> Statement
```

**Sources:** [frontends/p4/frontend.cpp](), [frontends/parsers/parserDriver.h](), [frontends/p4/typeChecking/typeChecker.h](), [frontends/p4/typeMap.h]()

## Lexical and Syntactic Analysis

The frontend uses Flex and Bison to generate lexers and parsers for both P4-14 and P4-16. For details, see [Parsing and Lexing](#4.1).

| Language | Lexer | Parser | Purpose |
|----------|-------|--------|---------|
| P4-16 | [frontends/parsers/p4/p4lexer.ll]() | [frontends/parsers/p4/p4parser.ypp]() | Modern P4 language |
| P4-14 | [frontends/parsers/v1/v1lexer.ll]() | [frontends/parsers/v1/v1parser.ypp]() | Legacy P4 version |

The parsing process is coordinated by `P4ParserDriver` [frontends/parsers/parserDriver.cpp:1-300](), which:
-   Manages lexer and parser instances
-   Tracks source file locations through `InputSources` [lib/source_file.cpp:83-140]()
-   Maintains a symbol table during parsing via `structure` field
-   Collects parsed IR nodes in the `nodes` vector

The parser outputs an `IR::P4Program` containing a vector of top-level declarations [ir/ir.def:438-445]().

**Sources:** [frontends/parsers/p4/p4parser.ypp:1-100](), [frontends/parsers/parserDriver.cpp](), [frontends/parsers/parserDriver.h](), [lib/source_file.h]()

## Type Checking System

Type checking is the most complex part of the frontend, implementing bidirectional type inference with support for generics and type variables. For details, see [Type Checking System](#4.2).

```mermaid
graph LR
    subgraph "Type Checking Entry"
        TypeChecking["TypeChecking<br/>PassManager"]
        ClearTypeMap["ClearTypeMap<br/>Reset if changed"]
    end

    subgraph "Core Type Inference"
        TypeInferenceBase["TypeInferenceBase<br/>Base visitor"]
        ReadOnlyTypeInference["ReadOnlyTypeInference<br/>No IR changes"]
        TypeInference["TypeInference<br/>May insert casts"]
    end

    subgraph "Type Information"
        TypeMap["TypeMap<br/>Node → Type<br/>isLeftValue<br/>isCompileTimeConstant"]
        ReferenceMap["ReferenceMap<br/>Path → Declaration<br/>Scope tracking"]
    end

    subgraph "Type System Implementation"
        TypeUnification["Type Unification<br/>unify(), unifyCast()"]
        TypeSubstitution["TypeVariableSubstitution<br/>Type variable bindings"]
        TypeConstraints["TypeConstraints<br/>Constraint solving"]
        Canonicalize["canonicalize()<br/>Normalize types"]
    end

    subgraph "Specialization"
        SpecializeGenericTypes["SpecializeGenericTypes<br/>Type<T>→Type<int>"]
        SpecializeGenericFunctions["SpecializeGenericFunctions<br/>Function specialization"]
        BindTypeVariables["BindTypeVariables<br/>Bind unresolved vars"]
    end

    TypeChecking --> ClearTypeMap
    TypeChecking --> TypeInference
    TypeChecking --> ReferenceMap

    TypeInference --> TypeInferenceBase
    ReadOnlyTypeInference --> TypeInferenceBase

    TypeInferenceBase --> TypeMap
    TypeInferenceBase --> TypeUnification
    TypeUnification --> TypeSubstitution
    TypeUnification --> TypeConstraints
    TypeInferenceBase --> Canonicalize

    TypeInference --> SpecializeGenericTypes
    TypeInference --> SpecializeGenericFunctions
    TypeInference --> BindTypeVariables
```

**Sources:** [frontends/p4/typeChecking/typeChecker.h](), [frontends/p4/typeChecking/typeChecker.cpp](), [frontends/p4/typeMap.h]()

### Type Inference Process

The `TypeInferenceBase` class [frontends/p4/typeChecking/typeChecker.h:80-250]() traverses the IR and:

1.  **Assigns initial types** to literals and simple expressions
2.  **Propagates types bottom-up** from operands to operators (`InferExpressionsBottomUp`)
3.  **Propagates types top-down** from context to expressions (`InferExpressionsTopDown`)
4.  **Unifies types** when expressions appear in typed contexts
5.  **Inserts explicit casts** where implicit conversions are needed

The type checker maintains several key data structures:
-   `TypeMap` [frontends/p4/typeMap.cpp](): Maps IR nodes to their inferred types
-   `ReferenceMap` [frontends/common/resolveReferences/referenceMap.cpp](): Maps `PathExpression` nodes to their declarations
-   `TypeVariableSubstitution` [frontends/p4/typeChecking/typeSubstitution.h](): Records bindings for type variables during unification

**Sources:** [frontends/p4/typeChecking/typeChecker.cpp:52-481](), [frontends/p4/typeMap.h]()

## Frontend Pass Pipeline

The `FrontEnd::run()` method [frontends/p4/frontend.cpp:180-337]() constructs a `PassManager` with the following major pass groups. For details, see [Frontend Pipeline](#4.5).

| Pass Group | Purpose | Key Passes |
|------------|---------|------------|
| Parse Annotations | Extract structured annotations | `ParseAnnotationBodies` |
| Validate | Basic program structure checks | `ValidateParsedProgram`, `CheckShadowing` |
| Constant Folding | Evaluate compile-time constants | `ConstantFolding` |
| Type Checking | Infer and check types | `TypeInference`, `BindTypeVariables` |
| Specialization | Instantiate generics | `SpecializeGenericTypes`, `SpecializeGenericFunctions` |
| Simplification | Normalize program structure | `SimplifyControlFlow`, `SimplifyParsers` |
| Def-Use | Data flow analysis | `SimplifyDefUse` |
| Inlining | Inline functions/actions | `Inline`, `InlineActions` |
| Final Cleanup | Remove dead code, deduplicate | `RemoveAllUnusedDeclarations`, `HierarchicalNames` |

The pipeline uses `PassRepeated` [ir/pass_manager.h]() to iterate passes until convergence. For example, specialization and type inference are repeated because each can enable the other:

```cpp
new PassRepeated({
    new SpecializeGenericTypes(&typeMap),
    new DefaultArguments(&typeMap),
    new TypeInference(&typeMap, false),
    new SpecializeGenericFunctions(&typeMap),
})
```

**Sources:** [frontends/p4/frontend.cpp:193-321]()

## Key Frontend Classes

### TypeInferenceBase

The base class for type checking [frontends/p4/typeChecking/typeChecker.h:80-250]() provides:
-   `getType()`, `setType()`: Access to type information
-   `unify()`, `unifyCast()`: Type unification with and without implicit casts
-   `assignment()`: Handle assignment type checking and conversions
-   `canonicalize()`: Normalize types to canonical form
-   `cloneWithFreshTypeVariables()`: Create fresh type variables for generic instantiation

### TypeMap

Maps IR nodes to their types [frontends/p4/typeMap.h](). Key methods:
-   `getType(node)`: Retrieve the type of an expression or declaration
-   `setType(node, type)`: Record a type for a node
-   `isLeftValue(expr)`: Check if expression can be assigned to
-   `isCompileTimeConstant(expr)`: Check if expression is compile-time constant
-   `equivalent(type1, type2)`: Compare types for equivalence

### ReferenceMap

Resolves name references [frontends/common/resolveReferences/referenceMap.h]():
-   `getDeclaration(path)`: Find the declaration a `PathExpression` refers to
-   `setDeclaration(path, decl)`: Record a name binding
-   Tracks scoping rules and name visibility

**Sources:** [frontends/p4/typeChecking/typeChecker.h:80-250](), [frontends/p4/typeMap.h](), [frontends/common/resolveReferences/referenceMap.h]()

## P4-14 to P4-16 Conversion

For P4-14 programs, the frontend includes a conversion layer that translates legacy constructs to P4-16 equivalents. For details, see [P4-14 to P4-16 Conversion](#4.3).

```mermaid
graph LR
    V1Program["P4-14 IR::P4Program"]
    FromV1["FromV1<br/>programStructure.cpp"]
    Converter["ProgramStructure<br/>Accumulates declarations"]
    V1Model["V1Model architecture<br/>Standard_metadata_t etc."]
    P416Program["P4-16 IR::P4Program"]

    V1Program --> FromV1
    FromV1 --> Converter
    Converter --> V1Model
    Converter --> P416Program
```

The conversion process:
1.  Parses P4-14 using `V1Parser` [frontends/parsers/v1/v1parser.ypp]()
2.  Builds a `ProgramStructure` that accumulates declarations
3.  Converts P4-14-specific constructs (e.g., `header_type`, `field_list`) to P4-16 equivalents
4.  Inserts architecture-specific declarations for v1model

**Sources:** [frontends/p4-14/fromv1.0/programStructure.cpp](), [frontends/parsers/v1/v1parser.ypp]()

## Constant Folding

The `DoConstantFolding` pass [frontends/common/constantFolding.cpp:55-850]() evaluates compile-time constant expressions. It:
-   Evaluates binary operations on constants [frontends/common/constantFolding.cpp:501-584]()
-   Handles unary operations [frontends/common/constantFolding.cpp:281-340]()
-   Folds constant array/tuple indexing [frontends/common/constantFolding.cpp:201-242]()
-   Substitutes named constants with their values [frontends/common/constantFolding.cpp:92-109]()

The pass maintains a map from `Declaration_Constant` to their evaluated values and operates in two modes:
1.  Early constant folding (before type checking): Conservative, may skip some expressions
2.  Late constant folding (after type checking): Can use type information for more aggressive folding

**Sources:** [frontends/common/constantFolding.cpp]()

## Validation Passes

The frontend includes numerous validation passes to check program correctness:

| Pass | File | Purpose |
|------|------|---------|
| `ValidateParsedProgram` | [frontends/p4/validateParsedProgram.h]() | Check basic AST structure |
| `CheckShadowing` | [frontends/p4/validateParsedProgram.h]() | Detect shadowed names |
| `ValidateMatchAnnotations` | [frontends/p4/validateMatchAnnotations.h]() | Check table key annotations |
| `ValidateValueSets` | [frontends/p4/validateValueSets.h]() | Validate parser value sets |
| `CheckConstants` | [frontends/p4/checkConstants.h]() | Verify constant expressions |
| `CheckCoreMethods` | [frontends/p4/checkCoreMethods.h]() | Validate built-in method calls |
| `CheckNamedArgs` | [frontends/p4/checkNamedArgs.h]() | Check named arguments |

**Sources:** [frontends/p4/frontend.cpp:193-234]()

## Integration with IR System

The frontend produces and manipulates IR nodes defined in the `.def` files:

-   **Base structures**: [ir/base.def]() defines `Node`, `Declaration`, `Expression`, `Statement`
-   **Types**: [ir/type.def]() defines the type hierarchy (`Type_Bits`, `Type_Struct`, etc.)
-   **Expressions**: [ir/expression.def]() defines operators and literals
-   **Declarations**: [ir/ir.def]() defines program-level constructs (`P4Parser`, `P4Control`, etc.)

The IR uses the Visitor pattern [ir/visitor.h]() for traversal. The frontend primarily uses:
-   `Inspector`: Read-only traversal for analysis
-   `Transform`: Modification with node replacement
-   `Modifier`: In-place modification (with cloning)

**Sources:** [ir/base.def](), [ir/type.def](), [ir/expression.def](), [ir/ir.def]()

## Build System Integration

The frontend is built as a library `libfrontend.a` configured in [frontends/CMakeLists.txt](). Key source files:

| Component | Sources |
|-----------|---------|
| Type Checking | `typeChecking/bindVariables.cpp`, `typeChecking/syntacticEquivalence.cpp`, `typeChecking/typeChecker.cpp`, `typeChecking/typeCheckDecl.cpp`, `typeChecking/typeCheckExpr.cpp`, `typeChecking/typeCheckStmt.cpp`, `typeChecking/typeCheckTypes.cpp`, `typeChecking/typeConstraints.cpp`, `typeChecking/typeSubstitution.cpp`, `typeChecking/typeSubstitutionVisitor.cpp`, `typeChecking/typeUnification.cpp`, `typeChecking/typeInference.cpp`, `typeChecking/readOnlyTypeInference.cpp` |
| Passes | `actionsInlining.cpp`, `callGraph.cpp`, `checkConstants.cpp`, `checkCoreMethods.cpp`, `checkNamedArgs.cpp`, `createBuiltins.cpp`, `def_use.cpp`, `defaultArguments.cpp`, `defaultValues.cpp`, `deprecated.cpp`, `directCalls.cpp`, `dontcareArgs.cpp`, `enumInstance.cpp`, `entryPriorities.cpp`, `frontend.cpp`, `functionsInlining.cpp`, `hierarchicalNames.cpp`, `duplicateActionControlPlaneNameCheck.cpp`, `inlining.cpp`, `localizeActions.cpp`, `methodInstance.cpp`, `moveConstructors.cpp`, `moveDeclarations.cpp`, `parameterSubstitution.cpp`, `parseAnnotations.cpp`, `parserCallGraph.cpp`, `parserControlFlow.cpp`, `reassociation.cpp`, `redundantParsers.cpp`, `removeParameters.cpp`, `removeReturns.cpp`, `reservedWords.cpp`, `resetHeaders.cpp`, `setHeaders.cpp`, `sideEffects.cpp`, `simplify.cpp`, `simplifyDefUse.cpp`, `simplifyParsers.cpp`, `simplifySwitch.cpp`, `specialize.cpp`, `specializeGenericFunctions.cpp`, `specializeGenericTypes.cpp`, `strengthReduction.cpp`, `structInitializers.cpp`, `switchAddDefault.cpp`, `symbol_table.cpp`, `tableApply.cpp`, `tableKeyNames.cpp`, `ternaryBool.cpp`, `toP4/toP4.cpp`, `typeMap.cpp`, `uniqueNames.cpp`, `unusedDeclarations.cpp`, `uselessCasts.cpp`, `validateParsedProgram.cpp`, `metrics/metricsPassManager.cpp`, `metrics/linesOfCodeMetric.cpp`, `metrics/cyclomaticComplexity.cpp`, `metrics/unusedCodeMetric.cpp`, `metrics/nestingDepthMetric.cpp`, `metrics/halsteadMetrics.cpp`, `metrics/headerMetrics.cpp`, `metrics/headerPacketMetrics.cpp`, `metrics/matchActionTableMetrics.cpp`, `metrics/parserMetrics.cpp`, `metrics/inlinedActionsMetric.cpp`, `metrics/externalObjectsMetric.cpp`, `metrics/exportMetrics.cpp` |
| Evaluation | `evaluator/evaluator.cpp`, `evaluator/substituteParameters.cpp` |
| P4-14 Conversion | `p4-14/typecheck.cpp`, `p4-14/header_type.cpp`, `p4-14/v1.cpp`, `p4-14/fromv1.0/converters.cpp`, `p4-14/fromv1.0/programStructure.cpp`, `p4-14/fromv1.0/v1model.cpp` |
| Parsers | `parsers/parserDriver.cpp`, `parsers/p4/p4AnnotationLexer.cpp` |

The frontend links against:
-   `libir.a`: IR classes and visitor framework
-   `libp4ctoolkit.a`: Utilities (error reporting, options, etc.)
-   `libfrontends_common.a`: Shared frontend code (constant folding, reference resolution)

**Sources:** [frontends/CMakeLists.txt:7-91](), [frontends/CMakeLists.txt:184-241]()

## Output and Pretty Printing

The frontend can output the processed program in several forms:

1.  **IR Tree**: The canonical `IR::P4Program` structure ready for the midend
2.  **P4 Source**: The `ToP4` pass [frontends/p4/toP4/toP4.cpp]() converts IR back to readable P4 source
3.  **Debug Output**: When `showIR` is enabled, `ToP4` annotates output with IR structure

The `PrettyPrint` pass [frontends/p4/frontend.cpp:94-114]() runs early in the pipeline to save the parsed program before transformations.

**Sources:** [frontends/p4/toP4/toP4.cpp](), [frontends/p4/toP4/toP4.h](), [frontends/p4/frontend.cpp:94-114]()

---

# Page: Parsing and Lexing

# Parsing and Lexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/flex.bzl](bazel/flex.bzl)
- [frontends/common/constantParsing.cpp](frontends/common/constantParsing.cpp)
- [frontends/common/constantParsing.h](frontends/common/constantParsing.h)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [ir/expression.cpp](ir/expression.cpp)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [test/gtest/constant_expr_test.cpp](test/gtest/constant_expr_test.cpp)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [testdata/p4_14_samples_outputs/parser_pragma2.p4-stderr](testdata/p4_14_samples_outputs/parser_pragma2.p4-stderr)
- [testdata/p4_16_errors/issue1986-1.p4](testdata/p4_16_errors/issue1986-1.p4)
- [testdata/p4_16_errors/issue1986.p4](testdata/p4_16_errors/issue1986.p4)
- [testdata/p4_16_errors/issue306.p4](testdata/p4_16_errors/issue306.p4)
- [testdata/p4_16_errors/issue3345.p4](testdata/p4_16_errors/issue3345.p4)
- [testdata/p4_16_errors/issue388.p4](testdata/p4_16_errors/issue388.p4)
- [testdata/p4_16_errors/issue401.p4](testdata/p4_16_errors/issue401.p4)
- [testdata/p4_16_errors_outputs/issue1944.p4-stderr](testdata/p4_16_errors_outputs/issue1944.p4-stderr)
- [testdata/p4_16_errors_outputs/issue1986-1.p4-stderr](testdata/p4_16_errors_outputs/issue1986-1.p4-stderr)
- [testdata/p4_16_errors_outputs/issue1986.p4-stderr](testdata/p4_16_errors_outputs/issue1986.p4-stderr)
- [testdata/p4_16_errors_outputs/issue306.p4](testdata/p4_16_errors_outputs/issue306.p4)
- [testdata/p4_16_errors_outputs/issue3335.p4-stderr](testdata/p4_16_errors_outputs/issue3335.p4-stderr)
- [testdata/p4_16_errors_outputs/issue3345.p4](testdata/p4_16_errors_outputs/issue3345.p4)
- [testdata/p4_16_errors_outputs/issue3345.p4-stderr](testdata/p4_16_errors_outputs/issue3345.p4-stderr)
- [testdata/p4_16_errors_outputs/issue388.p4](testdata/p4_16_errors_outputs/issue388.p4)
- [testdata/p4_16_errors_outputs/issue388.p4-stderr](testdata/p4_16_errors_outputs/issue388.p4-stderr)
- [testdata/p4_16_errors_outputs/issue401.p4](testdata/p4_16_errors_outputs/issue401.p4)
- [testdata/p4_16_errors_outputs/issue401.p4-stderr](testdata/p4_16_errors_outputs/issue401.p4-stderr)
- [testdata/p4_16_errors_outputs/issue561-1.p4-stderr](testdata/p4_16_errors_outputs/issue561-1.p4-stderr)
- [testdata/p4_16_errors_outputs/list-error.p4-stderr](testdata/p4_16_errors_outputs/list-error.p4-stderr)
- [testdata/p4_16_errors_outputs/pr2918.p4-stderr](testdata/p4_16_errors_outputs/pr2918.p4-stderr)
- [testdata/p4_16_errors_outputs/select-struct.p4-stderr](testdata/p4_16_errors_outputs/select-struct.p4-stderr)
- [testdata/p4_16_errors_outputs/select-varbits.p4-stderr](testdata/p4_16_errors_outputs/select-varbits.p4-stderr)
- [testdata/p4_16_errors_outputs/tuple-newtype.p4-stderr](testdata/p4_16_errors_outputs/tuple-newtype.p4-stderr)
- [testdata/p4_16_errors_outputs/width_e.p4-stderr](testdata/p4_16_errors_outputs/width_e.p4-stderr)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples_outputs/default2.p4-stderr](testdata/p4_16_samples_outputs/default2.p4-stderr)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)

</details>



This page documents the lexical analysis and syntactic analysis stages of the P4C compiler frontend. These stages transform P4 source code into an Abstract Syntax Tree (IR) representation. The compiler supports both P4-16 and P4-14 (legacy) language versions through separate lexer/parser pairs. For information about subsequent semantic analysis and type checking, see [Type Checking System](#4.2). For details on P4-14 to P4-16 conversion that occurs after parsing, see [P4-14 to P4-16 Conversion](#4.3).

## Architecture Overview

The parsing infrastructure follows a classical compiler design utilizing Flex for lexical analysis and Bison for syntactic analysis. Two distinct lexer/parser implementations support P4-16 and P4-14, enabling modular parsing depending on the source language version.

```mermaid
graph TB
    subgraph "Input Processing"
        P4Src["P4 Source File"]
        Preproc["C Preprocessor<br/>(cpp/cc -E)"]
        PreprocOpts["PreprocessorOptions"]
    end
    
    subgraph "P4-16 Pipeline"
        P4Lex["P4Lexer<br/>(Flex-generated)<br/>p4lexer.ll"]
        P4Parse["P4Parser<br/>(Bison-generated)<br/>p4parser.ypp"]
    end
    
    subgraph "P4-14 Pipeline"
        V1Lex["V1Lexer<br/>(Flex-generated)<br/>v1lexer.ll"]
        V1Parse["V1Parser<br/>(Bison-generated)<br/>v1parser.ypp"]
    end
    
    subgraph "Parser Driver"
        P4Driver["P4ParserDriver"]
        V1Driver["V1ParserDriver"]
        InputSrcs["InputSources<br/>Source tracking"]
        ParserOpts["ParserOptions"]
    end
    
    subgraph "Output"
        AST["IR::P4Program<br/>Abstract Syntax Tree"]
        Errors["ErrorReporter<br/>Parse errors"]
    end
    
    P4Src --> Preproc
    PreprocOpts --> Preproc
    
    Preproc --> P4Lex
    Preproc --> V1Lex
    
    P4Lex --> P4Parse
    V1Lex --> V1Parse
    
    P4Driver --> P4Lex
    P4Driver --> P4Parse
    V1Driver --> V1Lex
    V1Driver --> V1Parse
    
    InputSrcs --> P4Driver
    InputSrcs --> V1Driver
    ParserOpts --> P4Driver
    ParserOpts --> V1Driver
    
    P4Parse --> AST
    V1Parse --> AST
    
    P4Driver --> Errors
    V1Driver --> Errors
```

**Sources:** [frontends/parsers/p4/p4parser.ypp:1-100](), [frontends/parsers/p4/p4lexer.ll:1-50](), [frontends/parsers/v1/v1parser.ypp:1-100](), [frontends/parsers/v1/v1lexer.ll:1-50](), [frontends/parsers/parserDriver.h:1-100]()

---

## Lexical Analysis (Tokenization)

Lexical analysis in P4C is performed by Flex-generated lexers that convert raw source text into token streams consumable by the parsers. Two lexers exist:

- **P4Lexer** for P4-16 (`frontends/parsers/p4/p4lexer.ll`)
- **V1Lexer** for P4-14 (`frontends/parsers/v1/v1lexer.ll`)

### P4-16 Lexer (P4Lexer)

The `P4Lexer` class is defined in `p4lexer.ll`. It operates as a stateful scanner with several states such as `NORMAL`, `COMMENT`, and `PRAGMA_LINE`. The lexer produces `Parser::symbol_type` tokens with text and source location information.

- **States:**
  - `NORMAL` – default scanning for language tokens
  - `COMMENT` – parsing multiline comments `/* ... */`
  - `PRAGMA_LINE` – for scanning pragma directives

- **Token creation macro:**

  ```cpp
  #define makeToken(symbol) \
      Parser::make_ ## symbol(driver.yylloc)
  ```

- The lexer uses Flex's `%option c++` with class name `P4::P4Lexer`. It embeds source location tracking by invoking `driver.onReadToken(yytext)` in the macro `YY_USER_ACTION`.

- The lexer recognizes a comprehensive set of keywords, operators (e.g., `+`, `-`, `*`, `&&`), literals (`STRING_LITERAL`, `INTEGER`), and identifiers.

- Preprocessing directives such as `#line` and `#pragma` are handled to supply proper source file and line tracking.

### P4-14 Lexer (V1Lexer)

The `V1Lexer` in `v1lexer.ll` has similar structure but specialized keywords and token definitions for the older P4-14 syntax version. Like P4Lexer, it tracks source text locations and manages lexer states for comments and pragmas.

### Common Lexical Features

- Both lexers buffer token text to enable tracking source positions for error reporting.
- Lexical tokens include textual content and, where applicable, undecoded constants (`UnparsedConstant`) to defer full evaluation.
- The lexer reports comments via driver callbacks to allow preservation of comments.

**Sources:** [frontends/parsers/p4/p4lexer.ll:1-250](), [frontends/parsers/v1/v1lexer.ll:1-250]()

---

## Syntactic Analysis (Parsing)

Parsing transforms the token streams into Abstract Syntax Trees representing P4 constructs using Bison-generated parsers:

- The P4-16 parser (`P4Parser`) is defined in `p4parser.ypp`.
- The P4-14 parser (`V1Parser`) is defined in `v1parser.ypp`.

### P4-16 Parser (P4Parser)

The `P4Parser` class uses Bison in C++ mode with the LALR(1) parser skeleton.

- **Token and symbol types:** defined via `%token`, `%type`, and use of C++ variant types to hold semantic values.
- **Grammar starting points:**

  ```bison
  start
      : fragment END_ANNOTATION { driver.nodes->push_back($1->getNode()); YYACCEPT; }
      | START_PROGRAM program
      ;

  program : input END { YYACCEPT; };
  ```

- **Operators Precedence:** (in increasing precedence)

  | Level | Operators                       | Associativity |
  |-------|--------------------------------|---------------|
  | 1     | `?:` (ternary)                 | Right         |
  | 2     | `||`                          | Left          |
  | 3     | `&&`                          | Left          |
  | 4     | `==`, `!=`                    | Left          |
  | 5     | `<`, `>`, `<=`, `>=`          | Left          |
  | 6     | `|` (bitwise or)              | Left          |
  | 7     | `^` (bitwise xor)             | Left          |
  | 8     | `&` (bitwise and)             | Left          |
  | 9     | `<<`, `>>`                   | Left          |
  | 10    | `+`, `-`, `|+|`, `|-|`        | Left          |
  | 11    | `*`, `/`, `%`                 | Left          |
  | 12    | PREFIX operators (unary)       |               |
  | 13    | Postfix operators `[`, `(`, `<` |               |
  | 14    | `.` (member access)            |               |

- **Construction of IR nodes:** In semantic actions, AST nodes corresponding to IR classes are constructed with associated source info (`@n` syntax). New nodes are allocated via `new` and stored in `driver.nodes`.

- **Location tracking:** Source locations from tokens are propagated to AST nodes using the Bison location features and the custom `SourceInfo` type.

### P4-14 Parser (V1Parser)

The P4-14 parser follows a similar structure with grammar tailored to the P4-14 language constructs. It also produces an IR compatible with P4-14.

### Parsing Features

- **Verbose error reporting:** Enabled for user-friendly syntax error messages.
- **Error recovery:** Semantic error recovery enabled by `error` tokens in grammar.
- **Token location:** Each token and non-terminal carries source position information for precise diagnostics.

**Sources:** [frontends/parsers/p4/p4parser.ypp:1-500](), [frontends/parsers/v1/v1parser.ypp:1-200]()

---

## Parser Driver

The parser driver classes coordinate lexing, parsing, and source tracking. `P4ParserDriver` is used for P4-16; `V1ParserDriver` for P4-14.

### Responsibilities

- Manage `InputSources` which track the entire source text, including comments and line mappings.
- Maintain current source location via `yylloc` (an instance of `Util::SourceInfo`).
- Provide callbacks invoked by the lexer:
  - `onReadToken(const char *text)` — update source position and append text.
  - `onReadComment(const char *text, bool lineComment)` — preserve comments.
  - `onReadLineNumber(const char *text)` and `onReadFileName(const char *text)` — process `#line` directives for correct source mapping.
  - `onReadIdentifier(cstring id)` — track last seen identifier for error messages.
  - `onParseError(const Util::SourceInfo &location, const std::string &message)` — report errors.

### Parsing Execution Flow

`P4ParserDriver::parse()` initializes the lexer and parser, maps the source file for line tracking, runs the parse, and finalizes symbol structure:

```cpp
P4Parser parser(*this, lexer);
sources->mapLine(sourceFile, sourceLine);
if (parser.parse() != 0) return false;
structure->endParse();
return true;
```

### Output

- The driver exposes parsed result AST (`IR::P4Program`).
- Captured `InputSources` allow error reporting with exact file, line, and column info.

```mermaid
graph TB
    subgraph "P4ParserDriver"
        Structure["ProgramStructure*<br/>Symbol table context"]
        Sources["InputSources*<br/>Source tracking"]
        Nodes["IR::IndexedVector<Node>*<br/>Parsed declarations"]
        Options["ParserOptions<br/>Configuration"]
    end
    
    subgraph "Driver Responsibilities"
        TokenTracking["onReadToken()<br/>Track source positions"]
        ErrorHandling["onParseError()<br/>Report syntax errors"]
        CommentTracking["onReadComment()<br/>Preserve comments"]
        AnnotationParsing["parseAnnotations()<br/>Structured annotations"]
        EOFHandling["onReadEOF()<br/>Finalize sources"]
    end
    
    subgraph "Interaction with Lexer/Parser"
        Lexer["AbstractP4Lexer<br/>Base lexer interface"]
        Parser["P4Parser/V1Parser<br/>Bison-generated"]
        YYLoc["driver.yylloc<br/>Current location"]
    end
    
    Sources --> TokenTracking
    Structure --> AnnotationParsing
    Options --> Structure
    
    TokenTracking --> YYLoc
    ErrorHandling --> Sources
    CommentTracking --> Sources
    EOFHandling --> Sources
    
    Lexer --> TokenTracking
    Parser --> ErrorHandling
    Parser --> Nodes
```

**Sources:** [frontends/parsers/parserDriver.h:30-90](), [frontends/parsers/parserDriver.cpp:70-180]()

---

## Source Tracking Infrastructure

Precise source information is maintained throughout parsing for diagnostics, comment association, and tooling.

### Core Classes

- **SourcePosition:** Holds a line and column number representing a single point in source.

- **SourceInfo:** Represents a range in the source (start and end `SourcePosition`) and a pointer to the `InputSources` owning the text.

- **InputSources:** Manages the entire source text as lines, tracks `#line` directive mappings (file and line number remapping), and preserves comments.

### Key Features

- Source lines are stored in a vector of strings for line-by-line access.
- `line_file_map` stores mappings from logical line to physical file/line (for `#line` directives).
- Comments are stored as `Comment` objects alongside parsed code for documentation purposes.
- InputSources can be "sealed" to prevent further mutation once parsing is complete.

### Location Propagation in Parsing

Bison's `YYLLOC_DEFAULT` macro is overridden to compute source info for parser productions combining all constituent symbols:

```cpp
#define YYLLOC_DEFAULT(Cur, Rhs, N)                                                        \
    ((Cur) = (N) ? YYRHSLOC(Rhs, 1) + YYRHSLOC(Rhs, N)                                     \
        : YYRHSLOC(Rhs, 0) ?  Util::SourceInfo(driver.sources, YYRHSLOC(Rhs, 0).getEnd())   \
                 : Util::SourceInfo(driver.sources, driver.sources->getCurrentPosition()))
```

This ensures that every AST node constructed during parsing carries accurate source range information.

```mermaid
graph TB
    subgraph "Source Position Types"
        SourcePosition["SourcePosition<br/>lineNumber, columnNumber"]
        SourceInfo["SourceInfo<br/>start, end, sources*"]
        SourceFileLine["SourceFileLine<br/>fileName, sourceLine"]
    end
    
    subgraph "InputSources"
        Contents["contents: vector<string><br/>Line-by-line source text"]
        LineMap["line_file_map: map<unsigned, SourceFileLine><br/>Line to file mapping"]
        Comments["comments: vector<Comment*><br/>Preserved comments"]
        Position["currentPosition: unsigned<br/>Current parsing position"]
    end
    
    subgraph "Usage in Parser"
        YYLLoc["YYLLOC_DEFAULT macro<br/>Computes location ranges"]
        NodeLoc["IR::Node::srcInfo<br/>Every node has location"]
    end
    
    SourcePosition --> SourceInfo
    SourceFileLine --> LineMap
    
    InputSources --> Contents
    InputSources --> LineMap
    InputSources --> Comments
    InputSources --> Position
    
    InputSources --> YYLLoc
    YYLLoc --> NodeLoc
    SourceInfo --> NodeLoc
```

**Sources:** [lib/source_file.h:40-200](), [lib/source_file.cpp:40-150](), [frontends/parsers/p4/p4parser.ypp:155-158]()

---

## Input Processing Flow

The overall process from a source file to the IR involves preprocessing, lexing, parsing, and source tracking:

```mermaid
graph TB
    subgraph "File Input"
        SourceFile["P4 Source File<br/>*.p4, *.p4_14"]
        IncludePath["Include Path<br/>-I options"]
        Defines["Preprocessor Defines<br/>-D/-U options"]
    end
    
    subgraph "Preprocessing"
        PreprocCmd["Preprocessor Command<br/>cpp or cc -E"]
        Pipe["FILE* pipe<br/>popen()"]
        PreprocOutput["Preprocessed Text<br/>With #line directives"]
    end
    
    subgraph "Source Buffering"
        InputSources["InputSources<br/>appendText()"]
        LineDirectives["#line Processing<br/>mapLine()"]
    end
    
    subgraph "Tokenization"
        FlexLexer["Flex Lexer<br/>yylex()"]
        Tokens["Token Stream"]
    end
    
    subgraph "Parsing"
        BisonParser["Bison Parser<br/>parse()"]
        AST["IR::P4Program"]
    end
    
    SourceFile --> PreprocCmd
    IncludePath --> PreprocCmd
    Defines --> PreprocCmd
    
    PreprocCmd --> Pipe
    Pipe --> PreprocOutput
    
    PreprocOutput --> InputSources
    InputSources --> LineDirectives
    
    InputSources --> FlexLexer
    FlexLexer --> Tokens
    
    Tokens --> BisonParser
    BisonParser --> AST
```

- The preprocessor is typically `cpp` or `cc -E` invoked with include paths and macro definitions.
- The output includes `#line` directives to guide accurate source locations.
- The parser driver feeds the preprocessed input through the lexer and parser into the AST.

**Preprocessor details:**

- The `ParserOptions::preprocess()` method builds and executes the preprocessor command capturing output for lexing.
- Preprocessor failure or non-zero exit codes propagate errors to abort compilation.

**Sources:** [frontends/common/parser_options.cpp:220-280](), [frontends/common/parser_options.cpp:54-68](), [frontends/parsers/parserDriver.cpp:70-110]()

---

## Annotation Parsing

Parsing P4 annotations requires special handling since annotations can contain complex embedded P4 expressions or structures.

### Annotation Syntax Forms

- **Empty annotation**: `@name`
- **Parenthesized annotation**: `@name(...)`
- **Expression lists**: `@name[expr, expr, ...]`
- **Key-value pair list**: `@name[key=val, ...]`

### Processing Strategy

- Initially annotations are parsed as `IR::Annotation` nodes carrying an unparsed vector of `IR::AnnotationToken`.
- The `P4ParserDriver` uses a specialized `P4AnnotationLexer` to re-lex the annotation body tokens into a token stream suitable for the parser.
- The parser re-parses these tokens starting from specific start symbols such as `START_EXPRESSION_LIST` or `START_KV_LIST`.
- The parsed annotation body replaces the token list in the annotation node, resulting in a fully structured expression or other IR form.

```mermaid
graph TB
    subgraph "Annotation Syntax Forms"
        Empty["@name<br/>Empty annotation"]
        Paren["@name(body)<br/>Tokenized body"]
        List["@name[expr, ...]<br/>Expression list"]
        KV["@name[key=val, ...]<br/>Key-value pairs"]
    end
    
    subgraph "Annotation Parsing Stages"
        Initial["Initial Parse<br/>IR::Annotation with<br/>Vector<AnnotationToken>"]
        Reparse["Annotation Reparsing<br/>parseAnnotationBody()"]
        Parsed["Parsed Annotation<br/>IR::Annotation with<br/>Vector<Expression> or other IR"]
    end
    
    subgraph "P4AnnotationLexer"
        AnnotLexer["Specialized Lexer<br/>Scans annotation tokens"]
        StartSymbol["Start Symbols<br/>START_EXPRESSION_LIST<br/>START_KV_LIST<br/>etc."]
    end
    
    Empty --> Initial
    Paren --> Initial
    List --> Initial
    KV --> Initial
    
    Initial --> Reparse
    Reparse --> AnnotLexer
    AnnotLexer --> StartSymbol
    StartSymbol --> Parsed
```

**Annotation tokens (`IR::AnnotationToken`):**

- Preserve token type and text
- May carry `UnparsedConstant` for constants
- Allow lexing and reparsing without losing token fidelity

### Compiler Support for Annotations

- Annotation bodies are reparsed using parser driver template methods like `parseExpressionList()`.
- Support exists for multiple annotation body types: expressions, key-value lists, constants, string lists, pairs, triples.
- Well-known annotations like `@tableonly`, `@defaultonly`, `@hidden`, `@optional`, and `@p4runtime_translation` are handled for control plane API generation metadata.

**Sources:** [frontends/parsers/parserDriver.cpp:200-350](), [frontends/p4/parseAnnotations.cpp:1-140](), [frontends/parsers/p4/p4parser.ypp:557-573]()

---

## Error Handling

The parser infrastructure integrates closely with the compiler's diagnostic infrastructure.

- Syntax errors reported by Bison invoke the parser driver callback `onParseError()`.
- The error reporter prints human-readable messages with associated source location.
- The lexer and parser attach precise source locations to tokens and AST nodes.
- Warnings and errors can annotate source positions using `Util::SourceInfo`.
- Bison's verbose error mode enhances message clarity.
- Automatic recovery uses `error` tokens in the grammar.

**Sources:** [lib/error_reporter.h:40-100](), [lib/error.h:33-65](), [frontends/parsers/parserDriver.cpp:50-80](), [frontends/parsers/p4/p4parser.ypp:34-36]()

---

## Parser Options Configuration

`ParserOptions` configures the parser's behavior and environment.

- Control which language version to parse (`P4_14` or `P4_16`).
- Manage preprocessor options including include paths and macro definitions.
- Specify input file, output control flags (e.g., `doNotCompile`).
- Determine language mode either from command line, file extensions, or pragmas.
- Enable token cancellation modes for compatibility.

Parsing mode detection priority:

1. Explicit command line `--p4v` option.
2. File extension heuristic:
   - `.p4` for P4-16
   - `.p4_14` for P4-14
3. Pragmas embedded in source

**Sources:** [frontends/common/parser_options.h:50-150](), [frontends/common/parser_options.cpp:167-220](), [frontends/common/options.h:32-106]()

---

## IR Construction During Parsing

The parser constructs IR nodes immediately as grammar rules reduce, using the generated IR classes from `.def` files.

### Node Creation Patterns

- **Declarations:**

  ```cpp
  auto var_decl = new IR::Declaration_Variable(@1, *$1, $2, $3);
  ```

- **Expressions:**

  ```cpp
  auto path = new IR::PathExpression(@1, new IR::Path(*$1));
  ```

- **Vectors and IndexedVectors:**

  ```cpp
  auto vec = new IR::Vector<IR::Expression>();
  vec->push_back($1);
  vec->push_back($3);
  
  auto fields = new IR::IndexedVector<IR::StructField>();
  fields->push_back($1);
  ```

### Source Location Propagation

- The location macro `@n` provides `SourceInfo` for the nth grammar symbol.
- The location of the new node is computed as the combination of relevant symbol locations.
- These ensure precise source code correlation.

### Memory Management

- All nodes are allocated with `new`.
- The P4C compiler uses Boehm garbage collection; no explicit deletes occur.

**Sources:** [ir/ir.def:57-420](), [ir/type.def:1-300](), [frontends/parsers/p4/p4parser.ypp:500-1500]()

---

# Summary

This section detailed the parsing and lexing infrastructure in the P4C compiler frontend. The main components involve:

- Flex lexers `P4Lexer` and `V1Lexer` designed with multiple states and token types.
- Bison parsers `P4Parser` and `V1Parser` with rich grammars and operator precedence.
- Parser drivers managing lexer/parser coordination and source text tracking (`InputSources`).
- Specialized handling and reparsing of annotation bodies.
- Source tracking classes and macros ensuring accurate error/location reporting.
- Support for preprocessing integration and flexible parser options.

This structure enables robust and precise parsing supporting both current and legacy versions of the P4 language.

---

**Sources:**

- [frontends/parsers/p4/p4parser.ypp:1-600]()  
- [frontends/parsers/p4/p4lexer.ll:1-250]()  
- [frontends/parsers/v1/v1parser.ypp:1-200]()  
- [frontends/parsers/v1/v1lexer.ll:1-250]()  
- [frontends/parsers/parserDriver.h:30-90]()  
- [frontends/parsers/parserDriver.cpp:70-180]()  
- [lib/source_file.h:40-200]()  
- [lib/source_file.cpp:40-150]()  
- [frontends/common/parser_options.cpp:54-280]()  
- [frontends/p4/parseAnnotations.cpp:1-140]()  
- [ir/ir.def:57-420]()  
- [frontends/common/constantParsing.cpp:1-100]()

---

# Page: Type Checking System

# Type Checking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/p4tools/common/compiler/reachability.cpp](backends/p4tools/common/compiler/reachability.cpp)
- [backends/p4tools/common/compiler/reachability.h](backends/p4tools/common/compiler/reachability.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/small-step/reachability.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/small-step/reachability.cpp)
- [frontends/common/constantFolding.cpp](frontends/common/constantFolding.cpp)
- [frontends/common/constantFolding.h](frontends/common/constantFolding.h)
- [frontends/common/name_gateways.h](frontends/common/name_gateways.h)
- [frontends/common/resolveReferences/referenceMap.cpp](frontends/common/resolveReferences/referenceMap.cpp)
- [frontends/common/resolveReferences/referenceMap.h](frontends/common/resolveReferences/referenceMap.h)
- [frontends/common/resolveReferences/resolveReferences.cpp](frontends/common/resolveReferences/resolveReferences.cpp)
- [frontends/common/resolveReferences/resolveReferences.h](frontends/common/resolveReferences/resolveReferences.h)
- [frontends/p4-14/header_type.cpp](frontends/p4-14/header_type.cpp)
- [frontends/p4-14/inline_control_flow.h](frontends/p4-14/inline_control_flow.h)
- [frontends/p4/callGraph.h](frontends/p4/callGraph.h)
- [frontends/p4/def_use.cpp](frontends/p4/def_use.cpp)
- [frontends/p4/def_use.h](frontends/p4/def_use.h)
- [frontends/p4/directCalls.cpp](frontends/p4/directCalls.cpp)
- [frontends/p4/hierarchicalNames.cpp](frontends/p4/hierarchicalNames.cpp)
- [frontends/p4/parameterSubstitution.h](frontends/p4/parameterSubstitution.h)
- [frontends/p4/reassociation.h](frontends/p4/reassociation.h)
- [frontends/p4/simplifyDefUse.cpp](frontends/p4/simplifyDefUse.cpp)
- [frontends/p4/toP4/toP4.cpp](frontends/p4/toP4/toP4.cpp)
- [frontends/p4/toP4/toP4.h](frontends/p4/toP4/toP4.h)
- [frontends/p4/typeChecking/readOnlyTypeInference.cpp](frontends/p4/typeChecking/readOnlyTypeInference.cpp)
- [frontends/p4/typeChecking/typeCheckExpr.cpp](frontends/p4/typeChecking/typeCheckExpr.cpp)
- [frontends/p4/typeChecking/typeCheckStmt.cpp](frontends/p4/typeChecking/typeCheckStmt.cpp)
- [frontends/p4/typeChecking/typeChecker.cpp](frontends/p4/typeChecking/typeChecker.cpp)
- [frontends/p4/typeChecking/typeChecker.h](frontends/p4/typeChecking/typeChecker.h)
- [frontends/p4/typeChecking/typeInference.cpp](frontends/p4/typeChecking/typeInference.cpp)
- [frontends/p4/typeChecking/typeSubstitution.h](frontends/p4/typeChecking/typeSubstitution.h)
- [frontends/p4/typeChecking/typeSubstitutionVisitor.h](frontends/p4/typeChecking/typeSubstitutionVisitor.h)
- [frontends/p4/typeChecking/typeUnification.cpp](frontends/p4/typeChecking/typeUnification.cpp)
- [frontends/p4/typeMap.cpp](frontends/p4/typeMap.cpp)
- [frontends/p4/typeMap.h](frontends/p4/typeMap.h)
- [ir/base.cpp](ir/base.cpp)
- [ir/base.def](ir/base.def)
- [ir/dbprint-expression.cpp](ir/dbprint-expression.cpp)
- [ir/dbprint-p4.cpp](ir/dbprint-p4.cpp)
- [ir/dbprint-stmt.cpp](ir/dbprint-stmt.cpp)
- [ir/dbprint-type.cpp](ir/dbprint-type.cpp)
- [ir/dbprint.cpp](ir/dbprint.cpp)
- [ir/dbprint.h](ir/dbprint.h)
- [ir/expression.def](ir/expression.def)
- [ir/ir.cpp](ir/ir.cpp)
- [ir/ir.def](ir/ir.def)
- [ir/type.cpp](ir/type.cpp)
- [ir/type.def](ir/type.def)
- [lib/enumerator.h](lib/enumerator.h)
- [lib/iterator_range.h](lib/iterator_range.h)
- [testdata/p4_16_errors/loop4-err.p4](testdata/p4_16_errors/loop4-err.p4)
- [testdata/p4_16_errors_outputs/issue3273.p4-stderr](testdata/p4_16_errors_outputs/issue3273.p4-stderr)
- [testdata/p4_16_errors_outputs/loop4-err.p4](testdata/p4_16_errors_outputs/loop4-err.p4)
- [testdata/p4_16_errors_outputs/loop4-err.p4-stderr](testdata/p4_16_errors_outputs/loop4-err.p4-stderr)
- [testdata/p4_16_samples/extern-int-arg1.p4](testdata/p4_16_samples/extern-int-arg1.p4)
- [testdata/p4_16_samples/issue5653.p4](testdata/p4_16_samples/issue5653.p4)
- [testdata/p4_16_samples_outputs/extern-int-arg1-first.p4](testdata/p4_16_samples_outputs/extern-int-arg1-first.p4)
- [testdata/p4_16_samples_outputs/extern-int-arg1-frontend.p4](testdata/p4_16_samples_outputs/extern-int-arg1-frontend.p4)
- [testdata/p4_16_samples_outputs/extern-int-arg1-midend.p4](testdata/p4_16_samples_outputs/extern-int-arg1-midend.p4)
- [testdata/p4_16_samples_outputs/extern-int-arg1.p4](testdata/p4_16_samples_outputs/extern-int-arg1.p4)
- [testdata/p4_16_samples_outputs/issue5653-0001-FrontEnd_72_FrontEndLast.p4](testdata/p4_16_samples_outputs/issue5653-0001-FrontEnd_72_FrontEndLast.p4)
- [testdata/p4_16_samples_outputs/issue5653-first.p4](testdata/p4_16_samples_outputs/issue5653-first.p4)
- [testdata/p4_16_samples_outputs/issue5653-frontend.p4](testdata/p4_16_samples_outputs/issue5653-frontend.p4)
- [testdata/p4_16_samples_outputs/issue5653-midend.p4](testdata/p4_16_samples_outputs/issue5653-midend.p4)
- [testdata/p4_16_samples_outputs/issue5653.p4](testdata/p4_16_samples_outputs/issue5653.p4)
- [testdata/p4_16_samples_outputs/issue5653.p4-stderr](testdata/p4_16_samples_outputs/issue5653.p4-stderr)

</details>



The P4C Type Checking System verifies type safety in P4 programs through **bidirectional type inference**. The system combines bottom-up type propagation (from operands to operations) with top-down constraint propagation (from context to expressions) to determine types for all expressions and detect type errors.

The type checker is implemented as a Transform pass (`TypeInferenceBase` and its subclasses) that operates on the P4-16 IR after parsing. It populates a `TypeMap` that associates every IR expression with its type, and uses a `ReferenceMap` (from the name resolution pass) to look up declarations.

For information about the IR (Intermediate Representation) that the type checker operates on, see [Intermediate Representation (IR)](#3). For the parsing stage that precedes type checking, see [Parsing and Lexing](#4.1).

## Type System Overview

P4 has a comprehensive type system with various kinds of types. This section outlines the type hierarchy and special types that the type checker handles.

### Type Hierarchy

```mermaid
classDiagram
    class Type {
        +getP4Type()
        +width_bits()
    }
    
    class Type_Base {
        +getP4Type()
    }
    
    class Type_Declaration {
        +name: ID
        +declid: long
        +getName()
    }
    
    class IMayBeGenericType {
        <<interface>>
        +getTypeParameters()
    }
    
    class Type_StructLike {
        +fields: IndexedVector~StructField~
        +annotations: Vector~Annotation~
        +typeParameters: TypeParameters
    }
    
    Type <|-- Type_Base
    Type <|-- Type_Declaration
    Type <|-- Type_SpecializedCanonical
    Type <|-- Type_BaseList
    Type <|-- ITypeVar
    
    Type_Declaration <|-- Type_StructLike
    Type_Declaration <|-- Type_ArchBlock
    Type_Declaration <|-- Type_Newtype
    Type_Declaration <|-- Type_Var
    Type_Declaration <|-- Type_Enum
    Type_Declaration <|-- Type_SerEnum
    
    Type_Base <|-- Type_Boolean
    Type_Base <|-- Type_Bits
    Type_Base <|-- Type_Varbits
    Type_Base <|-- Type_Void
    Type_Base <|-- Type_String
    Type_Base <|-- Type_Error
    Type_Base <|-- Type_MatchKind
    Type_Base <|-- Type_State
    Type_Base <|-- Type_Unknown
    
    Type_StructLike <|-- Type_Header
    Type_StructLike <|-- Type_Struct 
    Type_StructLike <|-- Type_HeaderUnion
    Type_StructLike <|-- Type_UnknownStruct
    
    Type_ArchBlock <|-- Type_Control
    Type_ArchBlock <|-- Type_Parser
    Type_ArchBlock <|-- Type_Package
    
    IMayBeGenericType <|-- Type_StructLike
    IMayBeGenericType <|-- Type_ArchBlock
    IMayBeGenericType <|-- Type_Extern
    
    ITypeVar <|-- Type_InfInt
    ITypeVar <|-- Type_Var
    ITypeVar <|-- Type_Any
    
    Type_BaseList <|-- Type_Tuple
    Type_BaseList <|-- Type_List
    
    class Type_SpecializedCanonical {
        +baseType: Type
        +arguments: Vector~Type~
        +substituted: Type
    }
```

Sources: [ir/type.def:69-548](), [ir/ir.def:85-156]()

### Special Types

The type system includes several special types that play crucial roles:

- **Type_Any**: Can unify with any other type; used for `...` (dots) in initializers
- **Type_InfInt**: Represents infinite precision integers for constants before they are assigned a specific width
- **Type_Unknown**: Used during type inference when a type hasn't been determined yet
- **Type_Dontcare**: Represents the don't care value (`_`) in P4
- **Type_Type**: Represents the type of a type (e.g., the type of `bit<32>` is `Type_Type(Type_Bits(32))`)

Sources: [ir/type.def:70-110](), [ir/type.def:120-130](), [ir/type.def:281-309]()

## Type Checking Architecture

### Component Overview

The type checking system uses several key classes that interact through the visitor pattern:

**Core Type Checking Pass: TypeChecking**

Title: TypeChecking Pass Manager Structure

```mermaid
flowchart LR
    Input["IR::P4Program"] --> Clear["ClearTypeMap"]
    Clear --> TI["TypeInference or\nReadOnlyTypeInference"]
    TI --> Apply["ApplyTypesToExpressions\n(optional)"]
    Apply --> Resolve["ResolveReferences\n(final resolution)"]
    Resolve --> Output["Typed IR::P4Program"]
    
    ReferenceMap["ReferenceMap\n(from name resolution)"] -.-> TI
    TI --> TypeMap["TypeMap\n(populated)"]
    TypeMap -.-> Apply
```

Sources: [frontends/p4/typeChecking/typeChecker.h:55-59](), [frontends/p4/typeChecking/typeChecker.cpp:31-47]()

The `TypeChecking` class is a `PassManager` that orchestrates multiple passes. In read-only mode (used after initial type checking), it creates:

| Pass | Class | Purpose |
|------|-------|---------|
| Type Inference | `ReadOnlyTypeInference` | Verifies types without modification |
| Type Application | `ApplyTypesToExpressions` | Writes types to `Expression::type` field |
| Reference Resolution | `ResolveReferences` | Final name resolution pass |

Sources: [frontends/p4/typeChecking/typeChecker.cpp:41-47]()

### Core Classes

**TypeMap**

The `TypeMap` class stores the results of type inference. It maintains:
- A map from `IR::Node*` to `IR::Type*` for expression types
- Left-value tracking (which expressions can be assigned to)
- Compile-time constant tracking
- Type variable substitutions from unification

The type map is queried extensively during compilation by later passes that need type information.

Sources: [frontends/p4/typeMap.h](), [frontends/p4/typeChecking/typeChecker.h:82-101]()

**TypeInferenceBase**

`TypeInferenceBase` is the core type checking visitor that traverses the IR tree. It has two main subclasses:

| Class | Behavior | Use Case |
|-------|----------|----------|
| `TypeInference` | Transform (can modify IR) | Initial type checking; inserts explicit casts |
| `ReadOnlyTypeInference` | Inspector (read-only) | Verification; re-checking after modifications |

Both use the same inference algorithm but differ in whether they can insert `IR::Cast` nodes for implicit conversions.

Sources: [frontends/p4/typeChecking/typeChecker.h:70-130](), [frontends/p4/typeChecking/typeChecker.cpp:93-129]()

**Key Methods in TypeInferenceBase**

Title: TypeInferenceBase Method Responsibilities

```mermaid
flowchart TD
    TIBase["TypeInferenceBase"]
    
    TIBase --> canonicalize["canonicalize(type)\nStandardizes type representation"]
    TIBase --> unify["unify(dest, src)\nunifyCast(dest, src)\nType unification with constraints"]
    TIBase --> assignment["assignment(destType, expr)\nHandles assignments and conversions"]
    TIBase --> getType["getType(node)\ngetTypeType(node)\nQuery TypeMap"]
    TIBase --> setType["setType(node, type)\nUpdate TypeMap"]
    TIBase --> constantFold["constantFold(expr)\nEvaluate compile-time constants"]
    
    canonicalize --> TypeMap["TypeMap"]
    unify --> TypeConstraints["TypeConstraints\nsystem"]
    assignment --> unify
    getType --> TypeMap
    setType --> TypeMap
    constantFold --> DoConstantFolding["DoConstantFolding\npass"]
```

Sources: [frontends/p4/typeChecking/typeChecker.h:80-170](), [frontends/p4/typeChecking/typeChecker.cpp:52-91]()

## Type Checking Process

### Bidirectional Type Inference Strategy

The type checker uses a **bidirectional** approach combining two strategies:

**Bottom-Up Inference** (`preorder` methods in `TypeInferenceBase`)
- Visits children first, propagating types upward
- Example: In `a + b`, first determines types of `a` and `b`, then determines type of the addition

**Top-Down Constraint Propagation** (context-sensitive checking)
- Propagates expected types from context downward
- Example: In assignment `bit<32> x = expr;`, the type `bit<32>` constrains `expr`

This bidirectional strategy handles complex cases like:
- Infinite precision integer literals (`Type_InfInt`) that need context to determine width
- Generic type instantiation where type arguments must be inferred
- Method call argument checking where parameter types constrain arguments

Sources: [frontends/p4/typeChecking/typeChecker.h:80-170](), [frontends/p4/typeChecking/typeChecker.cpp:485-492]()

### Multi-Pass Type Checking

The frontend uses multiple type checking passes:

Title: Frontend Type Checking Passes

```mermaid
flowchart TD
    Parse["Parsed IR::P4Program"] --> AssignInitial["AssignInitialTypes\nSet literal types, link references"]
    AssignInitial --> InferBU["InferExpressionsBottomUp\nPropagate types upward"]
    InferBU --> InferTD["InferExpressionsTopDown\nPropagate expected types downward"]
    InferTD --> ActionInfer["InferActionArgs\nHandle action parameter types"]
    ActionInfer --> InferBU2["InferExpressionsBottomUp\n(second pass)"]
    InferBU2 --> MakeCasts["MakeImplicitCastsExplicit\nInsert IR::Cast nodes"]
    MakeCasts --> Output["Fully Typed IR"]
    
    RefMap["ReferenceMap"] -.-> AssignInitial
    RefMap -.-> InferBU
    RefMap -.-> InferTD
    
    TypeMap["TypeMap"] --> InferBU
    TypeMap --> InferTD
    TypeMap --> ActionInfer
    TypeMap --> MakeCasts
```

Sources: [frontends/p4/typeChecking/typeChecker.h:55-59](), [frontends/common/resolveReferences/resolveReferences.h]()

### Type Inference Algorithm

For each IR node, the type checker:

1. **Check if already processed**: `done()` method checks if node is in `TypeMap`
2. **Visit children**: Process sub-expressions bottom-up
3. **Determine node type**: Based on children types and context
4. **Store result**: `setType(node, type)` adds to `TypeMap`
5. **Insert casts if needed**: For implicit conversions (non-read-only mode)

Sources: [frontends/p4/typeChecking/typeChecker.cpp:131-136](), [frontends/p4/typeChecking/typeChecker.cpp:159-161]()

### Type Unification

Type unification determines whether two types are compatible and computes substitutions for type variables. The algorithm uses constraint solving:

Title: Type Unification Process

```mermaid
flowchart TD
    Start["unifyBase(errorPos, destType, srcType, allowCasts)"] --> Quick{"srcType == destType?"}
    Quick -->|Yes| ReturnId["Return identity substitution"]
    Quick -->|No| CreateConstraint["Create TypeConstraints object"]
    
    CreateConstraint --> CheckCast{"allowCasts?"}
    CheckCast -->|Yes| ImplicitCast["Add CanBeImplicitlyCastConstraint"]
    CheckCast -->|No| Equality["Add EqualityConstraint"]
    
    ImplicitCast --> Solve["constraints.solve()"]
    Equality --> Solve
    
    Solve --> Result["TypeVariableSubstitution*"]
    Result --> AddSubs["addSubstitutions(tvs)"]
    AddSubs --> Return["Return substitution"]
```

Sources: [frontends/p4/typeChecking/typeChecker.cpp:167-186]()

**Two Unification Modes**

| Method | Allows Casts | Use Case |
|--------|--------------|----------|
| `unify()` | No | Exact type matching (e.g., equality comparison) |
| `unifyCast()` | Yes | Assignment contexts (implicit conversions allowed) |

Both are wrappers around `unifyBase()` with different `allowCasts` flags.

Sources: [frontends/p4/typeChecking/typeChecker.h:129-139]()

**Type Constraint System**

The unification algorithm creates constraints that are solved by the `TypeConstraints` class:
- `EqualityConstraint`: Types must be identical
- `CanBeImplicitlyCastConstraint`: Types must be convertible

The constraint solver produces a `TypeVariableSubstitution` that maps type variables to concrete types. This is added to the `TypeMap` for use in later passes.

Sources: [frontends/p4/typeChecking/typeConstraints.h](), [frontends/p4/typeChecking/typeChecker.cpp:163-186]()

### Type Compatibility

Type compatibility is checked during operations like:

- Assignment (`assignment` method)
- Method calls
- Binary operations
- Conditional expressions

The `canCastBetween` method determines if two types are compatible:

```cpp
bool TypeInferenceBase::canCastBetween(const IR::Type *dest, const IR::Type *src) const {
    if (src->is<IR::Type_Action>()) return false;
    if (typeMap->equivalent(src, dest)) return true;

    if (auto *nt = dest->to<IR::Type_Newtype>()) {
        auto dt = getTypeType(nt->type);
        if (typeMap->equivalent(dt, src)) return true;
    }

    if (auto *f = src->to<IR::Type_Bits>()) {
        if (auto *t = dest->to<IR::Type_Bits>()) {
            if (f->size == t->size)
                return true;
            else if (f->isSigned == t->isSigned)
                return true;
        } else if (dest->is<IR::Type_Boolean>()) {
            return f->size == 1 && !f->isSigned;
        } else if (auto de = dest->to<IR::Type_SerEnum>()) {
            return typeMap->equivalent(src, getTypeType(de->type));
        } else if (dest->is<IR::Type_InfInt>()) {
            return true;
        }
    }
    // ... other cases
    return false;
}
```

Sources: [frontends/p4/typeChecking/typeChecker.cpp:500-542]()

### Type Canonicalization

Canonicalization converts types to a standard representation before unification. The `canonicalize` method:

1. **Checks cache**: Returns cached result from `TypeMap` if available
2. **Unwraps Type_Type**: Extracts the actual type from type-of-type wrappers
3. **Handles singleton types**: Returns singleton instances (e.g., `Type_Boolean::get()`)
4. **Recursively canonicalizes**: Processes nested types (struct fields, tuple components, etc.)
5. **Specializes generics**: Applies type arguments to generic types
6. **Validates**: Checks for errors (e.g., illegal type compositions)

Title: Type Canonicalization for Key Type Classes

```mermaid
flowchart TD
    Start["canonicalize(type)"] --> CheckCache{"type in TypeMap?"}
    CheckCache -->|Yes| ReturnCached["Return cached canonical form"]
    CheckCache -->|No| CheckTypeType{"type is Type_Type?"}
    
    CheckTypeType -->|Yes| Unwrap["type = typeType->type"]
    CheckTypeType -->|No| CheckKind
    Unwrap --> CheckKind
    
    CheckKind{"Type kind?"} -->|"SpecializedCanonical,\nInfInt, Action,\nError, etc."| ReturnAsIs["Return type as-is"]
    CheckKind -->|"Type_Dontcare"| GetSingleton["Return Type_Dontcare::get()"]
    CheckKind -->|"Type_Bits"| Bits["Canonicalize to Type_Bits::get(size, signed)"]
    CheckKind -->|"Type_Struct,\nType_Header,\nType_HeaderUnion"| CanonFields["canonicalizeFields()"]
    CheckKind -->|"Type_Tuple,\nType_List"| CanonComponents["Recursively canonicalize components"]
    CheckKind -->|"Type_Specialized"| Specialize["Specialize generic type\nwith arguments"]
    CheckKind -->|"Type_Parser,\nType_Control"| CanonParams["Canonicalize parameters"]
    
    CanonFields --> Cache["Store in TypeMap"]
    CanonComponents --> Cache
    Specialize --> Cache
    CanonParams --> Cache
    Bits --> Cache
    Cache --> Return["Return canonical type"]
```

Sources: [frontends/p4/typeChecking/typeChecker.cpp:232-481]()

**Key Canonicalization Cases**

| Type Class | Canonicalization Strategy |
|------------|---------------------------|
| `IR::Type_Bits` | Singleton per (width, signed) pair via `IR::Type_Bits::get()` |
| `IR::Type_StructLike` | Recursively canonicalize field types via `canonicalizeFields()` |
| `IR::Type_Specialized` | Apply type arguments to base type via `specialize()` method |
| `IR::Type_Parser`, `IR::Type_Control` | Canonicalize parameter lists and type parameters |
| `IR::Type_List`, `IR::Type_Tuple` | Recursively canonicalize component types |

Sources: [frontends/p4/typeChecking/typeChecker.cpp:242-275](), [frontends/p4/typeChecking/typeChecker.cpp:329-344](), [frontends/p4/typeChecking/typeChecker.cpp:430-473]()

### Constant Folding Integration

Type checking integrates constant folding via the `constantFold` method, which evaluates compile-time constant expressions. This is essential for:
- Determining array sizes and bit widths
- Evaluating slice indices
- Resolving constant expressions in annotations

The `DoConstantFolding` pass evaluates operations on constants:

| Operation | Implementation |
|-----------|----------------|
| Arithmetic | `postorder(IR::Add*)` [frontends/common/constantFolding.cpp:281](), `postorder(IR::Sub*)` [frontends/common/constantFolding.cpp:301](), etc. |
| Bitwise | `postorder(IR::BAnd*)` [frontends/common/constantFolding.cpp:361](), `postorder(IR::BOr*)` [frontends/common/constantFolding.cpp:381](), etc. |
| Comparison | `postorder(IR::Equ*)` [frontends/common/constantFolding.cpp:401](), `postorder(IR::Lss*)` [frontends/common/constantFolding.cpp:411](), etc. |
| Unary | `postorder(IR::Neg*)` [frontends/common/constantFolding.cpp:421](), `postorder(IR::Cmpl*)` [frontends/common/constantFolding.cpp:432](), etc. |

Each `postorder` method checks if operands are constants (`getConstant()` [frontends/common/constantFolding.cpp:55]()), evaluates the operation, and returns a new `IR::Constant` node.

Sources: [frontends/common/constantFolding.cpp:55-90](), [frontends/p4/typeChecking/typeChecker.cpp:64-71](), [frontends/common/constantFolding.cpp:281-432]()

**Example: Slice Index Resolution**

```
// P4 code
bit<32> x = y[15:8];

// During type checking:
// 1. constantFold() evaluates 15 and 8 to IR::Constant nodes
// 2. Type checker validates msb >= lsb
// 3. Slice type is set to Type_Bits::get(8)
```

Sources: [frontends/common/constantFolding.cpp:625-698]()

## Special Cases

### Generic Types and Type Parameters

P4 supports generic types through type parameters. The `IMayBeGenericType` interface is implemented by types that can be generic:

```cpp
interface IMayBeGenericType {
    /// Allows the retrieval of type parameters
    virtual const TypeParameters* getTypeParameters() const = 0;
}
```

When a generic type is specialized, the type checker creates a `Type_SpecializedCanonical` that captures:
- The base type
- The type arguments
- The substituted type (result of applying arguments to the base type)

Sources: [ir/base.def:59-62](), [frontends/p4/typeChecking/typeChecker.cpp:430-474]()

### Type Variables

Type variables represent unknown types that need to be determined through unification. They're implemented by the `ITypeVar` interface:

```cpp
interface ITypeVar {
    virtual cstring getVarName() const = 0;
    inline Type asType() const { return to<Type>(); }
    virtual int getDeclId() const = 0;
}
```

Sources: [ir/base.def:110-115]()

### Assignment Handling

The `assignment` method handles type checking for assignments, initializers, and argument passing. It performs unification, applies substitutions, and inserts necessary casts.

Title: Assignment Type Checking Flow

```mermaid
flowchart TD
    Start["assignment(errorPosition, destType, sourceExpr)"] --> CheckDest{"destType is Type_Unknown?"}
    CheckDest -->|Yes| BUG["BUG()"]
    CheckDest -->|No| CheckDontcare{"destType is Type_Dontcare?"}
    CheckDontcare -->|Yes| ReturnOrig["Return sourceExpr"]
    CheckDontcare -->|No| GetSrcType["initType = getType(sourceExpr)"]
    
    GetSrcType --> Unify["tvs = unifyCast(destType, initType)"]
    Unify --> CheckTvs{"tvs == nullptr?"}
    CheckTvs -->|Yes| Error["Type error already reported"]
    CheckTvs -->|No| CheckIdentity{"tvs->isIdentity()?"}
    
    CheckIdentity -->|Yes| CheckInfInt
    CheckIdentity -->|No| ApplySubs["Apply ConstantTypeSubstitution\nto sourceExpr"]
    ApplySubs --> CheckInfInt
    
    CheckInfInt{"initType is Type_InfInt\n&& destType is not?"}
    CheckInfInt -->|Yes| InsertCast["Insert IR::Cast to destType"]
    CheckInfInt -->|No| CheckStruct
    
    InsertCast --> CheckStruct{"destType is Type_StructLike?"}
    CheckStruct -->|Yes| HandleStruct["Handle field-by-field assignment"]
    CheckStruct -->|No| CheckTuple{"destType is Type_Tuple?"}
    CheckTuple -->|Yes| HandleTuple["Handle tuple element assignment"]
    CheckTuple -->|No| CheckArray{"destType is Type_Array?"}
    CheckArray -->|Yes| HandleArray["Handle stack element assignment"]
    CheckArray -->|No| Return["Return modified sourceExpr"]
```

Sources: [frontends/p4/typeChecking/typeChecker.cpp:544-702]()

**Complex Assignment Cases**

The `assignment` method handles several special cases:

1. **Infinite Precision Integers**: When `Type_InfInt` is assigned to a fixed-width type, inserts an explicit cast
2. **Struct Initialization**: Recursively checks each field against the struct type
3. **Tuple Initialization**: Checks each tuple component
4. **Header Stack Initialization**: Validates stack size and element types
5. **Dots (`...`) in Initializers**: Handles partial initialization with default values

Each case may recursively call `assignment` on sub-expressions.

Sources: [frontends/p4/typeChecking/typeChecker.cpp:570-699]()

## Error Reporting

The type checker reports errors using the `typeError` function, which formats helpful messages:

```cpp
template <typename... Args>
void typeError(const char *format, Args &&...args) {
    ::P4::error(ErrorType::ERR_TYPE_ERROR, format, std::forward<Args>(args)...);
}
```

Sources: [frontends/p4/typeChecking/typeChecker.h:61-64]()

## Type Checking Examples

### Example 1: Binary Arithmetic Expression

For the expression `a + b` where both operands are `bit<8>`:

Title: Type Checking Sequence for Binary Operation

```mermaid
sequenceDiagram
    participant Visitor as TypeInferenceBase
    participant BinOp as postorder(IR::Add*)
    participant TM as TypeMap
    participant Unify as unifyBase
    
    Note over Visitor: Visit IR::Add node
    Visitor->>BinOp: Process addition
    BinOp->>TM: leftType = getType(left)
    TM-->>BinOp: bit<8>
    BinOp->>TM: rightType = getType(right)
    TM-->>BinOp: bit<8>
    
    BinOp->>BinOp: Check both are numeric types
    BinOp->>Unify: unify(leftType, rightType)
    Unify-->>BinOp: TypeVariableSubstitution (identity)
    
    BinOp->>BinOp: resultType = bit<8>
    BinOp->>TM: setType(addNode, bit<8>)
    BinOp-->>Visitor: Return IR::Add node
```

Sources: [frontends/p4/typeChecking/typeCheckExpr.cpp:1167-1201]()

### Example 2: Generic Type Instantiation

For a generic extern instantiation like `Register<bit<32>>(1024) reg;`:

Title: Generic Type Specialization Process

```mermaid
flowchart TD
    Start["IR::Declaration_Instance\ntype = Type_Specialized"] --> GetBase["baseType = Type_Extern\n(Register)"]
    GetBase --> GetArgs["arguments = [Type_Bits(32)]"]
    GetArgs --> Canon["canonicalize(Type_Specialized)"]
    
    Canon --> CheckGeneric{"baseType is\nIMayBeGenericType?"}
    CheckGeneric -->|Yes| GetParams["Get TypeParameters from base"]
    CheckGeneric -->|No| Error["typeError: Not generic"]
    
    GetParams --> CheckArity{"param count ==\narg count?"}
    CheckArity -->|No| ArityError["typeError: Wrong number of args"]
    CheckArity -->|Yes| Specialize["Call specialize(base, args)"]
    
    Specialize --> CreateBindings["Create TypeVariableSubstitution\nbinding type params to args"]
    CreateBindings --> ApplySubst["Apply substitution visitor\nto base type"]
    ApplySubst --> CreateCanonical["Create Type_SpecializedCanonical\nbaseType, arguments, substituted"]
    CreateCanonical --> StoreInMap["Store in TypeMap"]
    StoreInMap --> Return["Return specialized type"]
```

Sources: [frontends/p4/typeChecking/typeChecker.cpp:430-473](), [frontends/p4/typeChecking/typeCheckExpr.cpp:214-228]()

### Example 3: Implicit Cast Insertion

When assigning an infinite precision integer to a fixed-width variable:

```p4
bit<32> x = 42;  // 42 is Type_InfInt
```

The type checker:
1. Infers `42` has type `Type_InfInt`
2. Calls `assignment(Type_Bits(32), Constant(42, Type_InfInt))`
3. Unifies types with `unifyCast`
4. Detects `Type_InfInt` → `bit<32>` conversion needed
5. Inserts explicit cast: `bit<32> x = (bit<32>)42;`
6. Sets type of cast to `Type_Bits(32)`

Sources: [frontends/p4/typeChecking/typeChecker.cpp:570-576]()

## Conclusion

The Type Checking System in P4C is a sophisticated component that ensures type safety in P4 programs. It uses type inference, unification, and constraint solving to verify type correctness and detect errors early in the compilation process. The system handles a rich type system with generics, type variables, and implicit conversions, making it a powerful tool for ensuring program correctness.

Sources: [frontends/p4/typeChecking/typeChecker.cpp](), [frontends/p4/typeChecking/typeChecker.h](), [ir/type.def]()

---

# Page: P4-14 to P4-16 Conversion

# P4-14 to P4-16 Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)
- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [backends/bmv2/common/backend.h](backends/bmv2/common/backend.h)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/flex.bzl](bazel/flex.bzl)
- [control-plane/flattenHeader.cpp](control-plane/flattenHeader.cpp)
- [control-plane/flattenHeader.h](control-plane/flattenHeader.h)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4-14/header_type.h](frontends/p4-14/header_type.h)
- [frontends/p4-14/typecheck.cpp](frontends/p4-14/typecheck.cpp)
- [frontends/p4-14/typecheck.h](frontends/p4-14/typecheck.h)
- [frontends/p4/createBuiltins.cpp](frontends/p4/createBuiltins.cpp)
- [frontends/p4/createBuiltins.h](frontends/p4/createBuiltins.h)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [midend/actionSynthesis.cpp](midend/actionSynthesis.cpp)
- [midend/actionSynthesis.h](midend/actionSynthesis.h)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [testdata/p4_14_samples/issue767.p4](testdata/p4_14_samples/issue767.p4)
- [testdata/p4_14_samples/simple_router.p4](testdata/p4_14_samples/simple_router.p4)
- [testdata/p4_14_samples_outputs/basic_routing-midend.p4](testdata/p4_14_samples_outputs/basic_routing-midend.p4)
- [testdata/p4_14_samples_outputs/checksum-midend.p4](testdata/p4_14_samples_outputs/checksum-midend.p4)
- [testdata/p4_14_samples_outputs/checksum1-midend.p4](testdata/p4_14_samples_outputs/checksum1-midend.p4)
- [testdata/p4_14_samples_outputs/flowlet_switching-midend.p4](testdata/p4_14_samples_outputs/flowlet_switching-midend.p4)
- [testdata/p4_14_samples_outputs/issue767-first.p4](testdata/p4_14_samples_outputs/issue767-first.p4)
- [testdata/p4_14_samples_outputs/issue767-frontend.p4](testdata/p4_14_samples_outputs/issue767-frontend.p4)
- [testdata/p4_14_samples_outputs/issue767-midend.p4](testdata/p4_14_samples_outputs/issue767-midend.p4)
- [testdata/p4_14_samples_outputs/issue767.p4](testdata/p4_14_samples_outputs/issue767.p4)
- [testdata/p4_14_samples_outputs/name_collision-first.p4](testdata/p4_14_samples_outputs/name_collision-first.p4)
- [testdata/p4_14_samples_outputs/name_collision-frontend.p4](testdata/p4_14_samples_outputs/name_collision-frontend.p4)
- [testdata/p4_14_samples_outputs/name_collision-midend.p4](testdata/p4_14_samples_outputs/name_collision-midend.p4)
- [testdata/p4_14_samples_outputs/name_collision.p4](testdata/p4_14_samples_outputs/name_collision.p4)
- [testdata/p4_14_samples_outputs/parser_dc_full-midend.p4](testdata/p4_14_samples_outputs/parser_dc_full-midend.p4)
- [testdata/p4_14_samples_outputs/port_vlan_mapping-midend.p4](testdata/p4_14_samples_outputs/port_vlan_mapping-midend.p4)
- [testdata/p4_14_samples_outputs/sai_p4-midend.p4](testdata/p4_14_samples_outputs/sai_p4-midend.p4)
- [testdata/p4_14_samples_outputs/simple_nat-midend.p4](testdata/p4_14_samples_outputs/simple_nat-midend.p4)
- [testdata/p4_14_samples_outputs/simple_router-first.p4](testdata/p4_14_samples_outputs/simple_router-first.p4)
- [testdata/p4_14_samples_outputs/simple_router-frontend.p4](testdata/p4_14_samples_outputs/simple_router-frontend.p4)
- [testdata/p4_14_samples_outputs/simple_router-midend.p4](testdata/p4_14_samples_outputs/simple_router-midend.p4)
- [testdata/p4_14_samples_outputs/simple_router.p4](testdata/p4_14_samples_outputs/simple_router.p4)
- [testdata/p4_14_samples_outputs/switch_20160512/switch-first.p4](testdata/p4_14_samples_outputs/switch_20160512/switch-first.p4)
- [testdata/p4_14_samples_outputs/switch_20160512/switch-frontend.p4](testdata/p4_14_samples_outputs/switch_20160512/switch-frontend.p4)
- [testdata/p4_14_samples_outputs/switch_20160512/switch-midend.p4](testdata/p4_14_samples_outputs/switch_20160512/switch-midend.p4)
- [testdata/p4_14_samples_outputs/switch_20160512/switch.p4](testdata/p4_14_samples_outputs/switch_20160512/switch.p4)
- [testdata/p4_16_samples/issue3329-bmv2.p4](testdata/p4_16_samples/issue3329-bmv2.p4)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples/v1model-p4runtime-most-types1.p4](testdata/p4_16_samples/v1model-p4runtime-most-types1.p4)
- [testdata/p4_16_samples_outputs/issue3329-bmv2-first.p4](testdata/p4_16_samples_outputs/issue3329-bmv2-first.p4)
- [testdata/p4_16_samples_outputs/issue3329-bmv2-frontend.p4](testdata/p4_16_samples_outputs/issue3329-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)

</details>



## Purpose and Scope

The P4-14 to P4-16 conversion system enables the P4C compiler to accept legacy P4-14 (v1.0 and v1.1) programs and translate them into P4-16 IR for further processing. This conversion happens in the frontend before the standard P4-16 type checking and semantic analysis passes. The system handles parsing P4-14 syntax, performing P4-14-specific type inference, and mapping legacy constructs (headers, actions, primitives, tables) to their P4-16 equivalents.

For information about P4-16 type checking, see [Type Checking System](#4.2). For the overall frontend pipeline, see [Frontend Pipeline](#4.5). For parsing infrastructure, see [Parsing and Lexing](#4.1).

---

## Conversion Architecture

The P4-14 to P4-16 conversion follows a multi-stage pipeline that integrates with the standard P4C frontend infrastructure:

```mermaid
graph TB
    subgraph "Input"
        P414Src["P4-14 Source File<br/>(.p4 v1.0/v1.1)"]
        Options["ParserOptions<br/>isv1() == true"]
    end
    
    subgraph "V1 Parsing"
        Preproc["Preprocessor<br/>C preprocessor"]
        V1Lexer["V1::V1Lexer<br/>v1lexer.ll"]
        V1Parser["V1::V1ParserDriver<br/>v1parser.ypp"]
        V1AST["IR::V1Program<br/>P4-14 AST"]
    end
    
    subgraph "P4-14 Type Checking"
        V1TypeCheck["TypeCheck Pass<br/>AssignInitialTypes<br/>InferExpressions<br/>InferActionArgs"]
        TypedV1["Typed IR::V1Program"]
    end
    
    subgraph "Conversion to P4-16"
        Converter["P4V1::Converter<br/>programStructure.cpp"]
        ModelLoad["loadModel()<br/>v1model.p4 headers"]
        StructAnalysis["ProgramStructure<br/>Analyze declarations"]
        Convert["convert()<br/>Build P4-16 IR"]
    end
    
    subgraph "Output"
        P416IR["IR::P4Program<br/>P4-16 IR"]
    end
    
    subgraph "Standard Frontend"
        P416TypeCheck["P4-16 Type Checking<br/>see page 4.2"]
    end
    
    P414Src --> Preproc
    Options --> Preproc
    Preproc --> V1Lexer
    V1Lexer --> V1Parser
    V1Parser --> V1AST
    
    V1AST --> V1TypeCheck
    V1TypeCheck --> TypedV1
    
    TypedV1 --> Converter
    Converter --> ModelLoad
    ModelLoad --> StructAnalysis
    StructAnalysis --> Convert
    Convert --> P416IR
    
    P416IR --> P416TypeCheck
```

**Sources:** [frontends/common/parseInput.h:32-52]()

The conversion process consists of:

1. **V1 Parsing**: Use P4-14-specific lexer and parser to build a P4-14 AST (`IR::V1Program`)
2. **P4-14 Type Checking**: Perform type inference using P4-14 semantics
3. **Model Loading**: Load v1model architecture definitions
4. **Structure Analysis**: Analyze the P4-14 program structure (headers, actions, tables, controls)
5. **IR Conversion**: Transform each P4-14 construct to its P4-16 equivalent
6. **P4-16 Processing**: Continue with standard P4-16 frontend passes

---

## Parsing P4-14 Programs

The parsing infrastructure provides unified entry points that automatically detect and handle P4-14 programs:

### parseV1Program Template Function

The `parseV1Program` template function orchestrates P4-14 parsing and conversion:

```mermaid
graph TB
    Input["Input Stream<br/>(FILE* or istringstream)"]
    
    subgraph "parseV1Program<Input, C>"
        Create["Create Converter C<br/>default: P4V1::Converter"]
        LoadModel["converter.loadModel()<br/>Load v1model definitions"]
        Parse["V1::V1ParserDriver::parse()<br/>Generate IR::V1Program"]
        CheckErrors1["Check errorCount()"]
        Convert["v1->apply(converter)<br/>Apply converter transform"]
        CheckErrors2["Check errorCount()"]
        Validate["BUG_CHECK<br/>result is IR::P4Program"]
    end
    
    Output["IR::P4Program<br/>P4-16 result"]
    
    Input --> Create
    Create --> LoadModel
    LoadModel --> Parse
    Parse --> CheckErrors1
    CheckErrors1 -->|no errors| Convert
    CheckErrors1 -->|errors| Fail["return nullptr"]
    Convert --> CheckErrors2
    CheckErrors2 -->|no errors| Validate
    CheckErrors2 -->|errors| Fail
    Validate --> Output
```

**Sources:** [frontends/common/parseInput.h:32-52]()

### parseP4File Integration

The `parseP4File` function determines whether to use P4-14 or P4-16 parsing based on compiler options:

| Option Check | Path Taken | Parser Used |
|-------------|------------|-------------|
| `options.isv1() == true` | P4-14 path | `parseV1Program<FILE*, C>()` |
| `options.isv1() == false` | P4-16 path | `P4ParserDriver::parse()` |
| `options.doNotPreprocess == true` | Direct file read | `fopen(options.file)` |
| `options.doNotPreprocess == false` | Preprocessed input | `options.preprocess()` |

**Sources:** [frontends/common/parseInput.h:62-99]()

---

## The Converter Framework

The conversion from P4-14 to P4-16 is implemented as a visitor pass that transforms the P4-14 IR tree into a P4-16 IR tree.

### P4V1::Converter Class

The `P4V1::Converter` class is the main entry point for conversion:

```mermaid
graph TB
    subgraph "P4V1::Converter"
        Transform["Transform base class<br/>Visitor pattern"]
        LoadModel["loadModel()<br/>Load v1model.p4"]
        ProgStruct["ProgramStructure*<br/>Analyze program"]
        
        Visitors["Visitor Methods"]
        
        subgraph "Per-Node Conversion"
            ConvertHeader["convert(V1::HeaderType)<br/>→ Type_Header"]
            ConvertMeta["convert(V1::Metadata)<br/>→ Type_Struct"]
            ConvertParser["convert(V1::Parser)<br/>→ P4Parser"]
            ConvertAction["convert(V1::ActionFunction)<br/>→ P4Action"]
            ConvertTable["convert(V1::Table)<br/>→ P4Table"]
            ConvertControl["convert(V1::Control)<br/>→ P4Control"]
        end
        
        BuildP416["build P4Program<br/>Assemble components"]
    end
    
    V1Program["IR::V1Program"] --> Transform
    Transform --> LoadModel
    LoadModel --> ProgStruct
    ProgStruct --> Visitors
    
    Visitors --> ConvertHeader
    Visitors --> ConvertMeta
    Visitors --> ConvertParser
    Visitors --> ConvertAction
    Visitors --> ConvertTable
    Visitors --> ConvertControl
    
    ConvertHeader --> BuildP416
    ConvertMeta --> BuildP416
    ConvertParser --> BuildP416
    ConvertAction --> BuildP416
    ConvertTable --> BuildP416
    ConvertControl --> BuildP416
    
    BuildP416 --> P416["IR::P4Program"]
```

**Sources:** [frontends/common/parseInput.h:22]()

### ProgramStructure Component

The `ProgramStructure` class (referenced in `frontends/p4-14/fromv1.0/converters.h` based on the context) performs initial analysis of the P4-14 program structure:

- **Declaration Collection**: Gathers all header types, metadata, actions, tables, controls
- **Dependency Analysis**: Determines order of conversion based on dependencies
- **Name Resolution**: Maps P4-14 names to P4-16 equivalents
- **Architecture Detection**: Identifies v1model-specific constructs

**Sources:** [frontends/parsers/parserDriver.h:117]()

---

## Type Checking P4-14

P4-14 has significantly different type checking semantics compared to P4-16. The P4-14 type checker must run before conversion to ensure all expressions have proper types.

### TypeCheck Pass Organization

The P4-14 `TypeCheck` pass is a `PassManager` that orchestrates multiple sub-passes:

```mermaid
graph TB
    Start["IR::V1Program<br/>(untyped)"]
    
    subgraph "TypeCheck PassManager"
        Pass1["AssignInitialTypes<br/>Transform"]
        
        subgraph "PassRepeated (max 100)"
            Pass2["InferExpressionsBottomUp<br/>Modifier"]
            Pass3["InferExpressionsTopDown<br/>Modifier"]
            Pass4["InferActionArgsBottomUp<br/>Inspector"]
            Pass5["InferActionArgsTopDown<br/>Inspector"]
            Pass6["AssignActionArgTypes<br/>Modifier"]
        end
        
        Pass7["MakeImplicitCastsExplicit<br/>Transform"]
    end
    
    End["IR::V1Program<br/>(fully typed)"]
    
    Start --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Pass4
    Pass4 --> Pass5
    Pass5 --> Pass6
    Pass6 -->|converged| Pass7
    Pass6 -->|not converged| Pass2
    Pass7 --> End
```

**Sources:** [frontends/p4-14/typecheck.cpp:598-608]()

### AssignInitialTypes Transform

The `AssignInitialTypes` pass performs initial type assignment based on immediate context:

| Operation | Description | Example |
|-----------|-------------|---------|
| **Replace ActionParam refs** | Replace named references to action parameters with actual `IR::ActionParam` nodes | `PathExpression("x")` → `ActionParam*` |
| **Link header instances** | Link header/metadata instances to their type definitions | `HeaderOrMetadata` → `Type_StructLike` |
| **Create ConcreteHeaderRef** | Replace named references to global headers with direct references | `PathExpression("hdr")` → `ConcreteHeaderRef(hdr)` |
| **Set Member types** | Compute types for member access expressions | `Member(hdr, "field")` → type from field |
| **Set HeaderStackItemRef types** | Compute types for header stack indexing | `hdr[0]` → element type |

**Sources:** [frontends/p4-14/typecheck.cpp:34-279]()

Key methods in `AssignInitialTypes`:

- `preorder(IR::V1Program*)` [frontends/p4-14/typecheck.cpp:49-52](): Capture global program reference
- `preorder(IR::PathExpression*)` [frontends/p4-14/typecheck.cpp:54-78](): Handle action argument resolution and attribute references
- `preorder(IR::Metadata*)` [frontends/p4-14/typecheck.cpp:80-88](): Link metadata to header types
- `preorder(IR::HeaderOrMetadata*)` [frontends/p4-14/typecheck.cpp:95-103](): Link headers to header types
- `postorder(IR::PathExpression*)` [frontends/p4-14/typecheck.cpp:175-233](): Resolve global references (headers, objects, externs)
- `postorder(IR::Member*)` [frontends/p4-14/typecheck.cpp:259-273](): Set member field types

### Bottom-Up Type Inference

The `InferExpressionsBottomUp` modifier propagates types from operands to operations:

```mermaid
graph BT
    Operand1["Operand 1<br/>Type: bit&lt;8&gt;"]
    Operand2["Operand 2<br/>Type: bit&lt;16&gt;"]
    
    Operation["Binary Operation<br/>left + right"]
    
    CheckTypes["Check operands<br/>are bit types"]
    CompareTypes["Compare operand types"]
    
    subgraph "Type Computation"
        SameType["Types equal<br/>→ use that type"]
        InfInt["One is Type_InfInt<br/>→ use other type"]
        DiffSizes["Different sizes<br/>→ use larger + insert cast"]
    end
    
    Result["Operation Type<br/>Type: bit&lt;16&gt;"]
    
    Operand1 --> Operation
    Operand2 --> Operation
    Operation --> CheckTypes
    CheckTypes --> CompareTypes
    CompareTypes --> SameType
    CompareTypes --> InfInt
    CompareTypes --> DiffSizes
    
    SameType --> Result
    InfInt --> Result
    DiffSizes --> Result
```

**Sources:** [frontends/p4-14/typecheck.cpp:315-383]()

Special handling for operations:

- **Binary operations** [frontends/p4-14/typecheck.cpp:337-358](): Promote to larger type, insert casts
- **Logical operations** (`LAnd`, `LOr`, `LNot`) [frontends/p4-14/typecheck.cpp:366-379](): Convert bit values to boolean using `!= 0`
- **Unary operations** (`Neg`, `Cmpl`) [frontends/p4-14/typecheck.cpp:380-381](): Preserve operand type
- **Relational operations** [frontends/p4-14/typecheck.cpp:382](): Always produce `Type::Boolean`

### Top-Down Type Inference

The `InferExpressionsTopDown` modifier propagates expected types from context downward:

```mermaid
graph TD
    Context["Context Node<br/>(parent expression)"]
    
    InferContext["inferTypeFromContext()"]
    
    subgraph "Context-Based Inference"
        Relation["In Relation<br/>→ use sibling type"]
        Binary["In Binary Op<br/>→ use parent type"]
        Unary["In Unary Op<br/>→ use parent type"]
        Primitive["In Primitive<br/>→ use action param type"]
    end
    
    Expression["Expression Node<br/>Type: Unknown"]
    
    SetType["Set inferred type<br/>if not Unknown"]
    
    Context --> InferContext
    InferContext --> Relation
    InferContext --> Binary
    InferContext --> Unary
    InferContext --> Primitive
    
    Relation --> SetType
    Binary --> SetType
    Unary --> SetType
    Primitive --> SetType
    
    SetType --> Expression
```

**Sources:** [frontends/p4-14/typecheck.cpp:385-449]()

The `inferTypeFromContext` function [frontends/p4-14/typecheck.cpp:385-424]() examines the parent node to determine expected type:

- **Relation operations**: Use the other operand's type (larger if both are bit types)
- **Binary operations**: Use the parent operation's type (except shift count)
- **Unary operations**: Use the parent operation's type
- **Primitives**: Use action function parameter type or primitive-inferred type

### Action Argument Type Inference

Action arguments in P4-14 require special handling because they may be used in multiple contexts with different type constraints:

```mermaid
graph TB
    subgraph "InferActionArgsBottomUp"
        CollectUses["Collect all uses<br/>of ActionArg in<br/>Primitive operands"]
        CombineTypes1["Combine types from<br/>all use sites<br/>combineTypes()"]
        StoreMap1["Store in<br/>actionArgUseTypes map"]
    end
    
    subgraph "InferActionArgsTopDown"
        VisitDag["visitDagOnce = false<br/>Visit each occurrence"]
        GetBottomUp["Get bottom-up type<br/>from actionArgUseTypes"]
        GetContext["Get context type<br/>inferTypeFromContext()"]
        CombineTypes2["Combine all types<br/>combineTypes()"]
        StoreMap2["Update<br/>actionArgUseTypes map"]
    end
    
    subgraph "AssignActionArgTypes"
        ReadWrite["Determine read/write<br/>from Primitive context"]
        AssignFinal["Assign final type<br/>from actionArgUseTypes"]
    end
    
    ActionArg["IR::ActionArg<br/>Initial type: Unknown"]
    
    ActionArg --> CollectUses
    CollectUses --> CombineTypes1
    CombineTypes1 --> StoreMap1
    
    StoreMap1 --> VisitDag
    VisitDag --> GetBottomUp
    GetBottomUp --> GetContext
    GetContext --> CombineTypes2
    CombineTypes2 --> StoreMap2
    
    StoreMap2 --> ReadWrite
    ReadWrite --> AssignFinal
    
    AssignFinal --> Result["IR::ActionArg<br/>Typed and annotated"]
```

**Sources:** [frontends/p4-14/typecheck.cpp:451-569]()

The three-pass strategy for action arguments:

1. **InferActionArgsBottomUp** [frontends/p4-14/typecheck.cpp:451-486](): 
   - Inspector pass that collects type constraints from primitive operands
   - Combines types from all use sites using `combineTypes()`
   - Stores results in `TypeCheck::actionArgUseTypes` map

2. **InferActionArgsTopDown** [frontends/p4-14/typecheck.cpp:488-528]():
   - Inspector with `visitDagOnce = false` to visit shared nodes multiple times
   - Combines bottom-up type, previous inferred type, and context type
   - Updates `actionArgUseTypes` map iteratively

3. **AssignActionArgTypes** [frontends/p4-14/typecheck.cpp:530-569]():
   - Modifier pass that assigns final computed types
   - Determines read/write status based on primitive usage
   - Sets `arg->type`, `arg->read`, and `arg->write` fields

### Type Combination Rules

The `combineTypes` function [frontends/p4-14/typecheck.cpp:281-302]() merges type information from multiple sources:

| Type A | Type B | Result | Notes |
|--------|--------|--------|-------|
| Unknown | T | T | Unknown absorbs any type |
| T | Unknown | T | Unknown absorbs any type |
| Type_InfInt | T | T | Infinite precision promotes to concrete type |
| T | Type_InfInt | T | Infinite precision promotes to concrete type |
| bit<N> signed | bit<M> unsigned | Error | Signedness conflict |
| bit<N> signed | bit<M> signed | bit<max(N,M)> signed | Promote to larger width |
| bit<N> unsigned | bit<M> unsigned | bit<max(N,M)> unsigned | Promote to larger width |
| T | T | T | Identical types unify |
| T1 | T2 | Error (T1 returned) | Incompatible types |

**Sources:** [frontends/p4-14/typecheck.cpp:281-302]()

### Making Casts Explicit

The `MakeImplicitCastsExplicit` transform inserts explicit `IR::Cast` nodes where P4-14 performs implicit conversions:

```mermaid
graph TD
    Expression["IR::Expression<br/>has type T1"]
    
    GetContext["Get expected type T2<br/>from context"]
    
    CheckNeeded{"Cast needed?<br/>T1 ≠ T2<br/>T2 ≠ Unknown<br/>T2 ≠ InfInt<br/>!isWrite()"}
    
    CheckP14{"P4-14 cast<br/>size AND sign differ?"}
    
    IntermediateCast["Insert intermediate cast<br/>Cast(bit&lt;N&gt; sign1, expr)<br/>P4-16 requires 2 steps"]
    
    FinalCast["Insert cast<br/>Cast(T2, expr)"]
    
    NoChange["Return expression<br/>unchanged"]
    
    Expression --> GetContext
    GetContext --> CheckNeeded
    CheckNeeded -->|yes| CheckP14
    CheckNeeded -->|no| NoChange
    
    CheckP14 -->|yes| IntermediateCast
    CheckP14 -->|no| FinalCast
    IntermediateCast --> FinalCast
```

**Sources:** [frontends/p4-14/typecheck.cpp:571-596]()

The `makeP14Cast` function [frontends/p4-14/typecheck.cpp:304-312]() handles the special case where P4-14 allows changing both size and signedness in a single cast, but P4-16 requires two separate casts:

```cpp
// P4-14: (bit<8>)((int<16>)x)  -- changes sign and size
// P4-16: (bit<8>)((bit<16>)((int<16>)x))  -- two casts needed
```

---

## Legacy Construct Migration

The converter maps P4-14 constructs to their P4-16 equivalents. This section outlines some key migrations.

### Header and Metadata Mapping

| P4-14 Construct | P4-16 Equivalent | Notes |
|-----------------|------------------|-------|
| `header_type` | `header` type | P4-16 headers have validity bit |
| `header` instance | `header` variable | Instantiation syntax changes |
| `metadata` | `struct` type | Metadata becomes plain structs |
| `field_list` | Parameter list or struct | Context-dependent conversion. For example, `@field_list` annotations in P4-14 metadata fields (e.g., `fabric_metadata_t` [testdata/p4_14_samples_outputs/switch_20160512/switch-midend.p4:43-44]()) are converted to `FieldLists` enum members in P4-16 (e.g., `fabric_metadata_t` [testdata/p4_14_samples_outputs/switch_20160512/switch-frontend.p4:53-54]()). |
| `field_list_calculation` | `hash` extern | Maps to Hash extern |

**Sources:** [testdata/p4_14_samples_outputs/switch_20160512/switch-midend.p4:43-44](), [testdata/p4_14_samples_outputs/switch_20160512/switch-frontend.p4:53-54]()

### Action Mapping

| P4-14 Construct | P4-16 Equivalent | Notes |
|-----------------|------------------|-------|
| `action` | `action` | Syntax mostly compatible |
| Action parameters | Direction parameters | P4-16 requires direction (`in`, `out`, `inout`) |
| `modify_field` | Assignment `=` | Direct field assignment |
| `add_header` | `setValid()` | Method call on header |
| `remove_header` | `setInvalid()` | Method call on header |
| `clone_ingress_pkt_to_egress` | `clone()` | v1model extern |
| `resubmit` | `resubmit()` | v1model extern |
| `recirculate` | `recirculate()` | v1model extern |

**Sources:** [midend/actionSynthesis.cpp:26-83]()

### Table Mapping

| P4-14 Construct | P4-16 Equivalent | Notes |
|-----------------|------------------|-------|
| `table` | `table` | Declaration style changes |
| `reads` | `key` | Renamed property |
| `actions` | `actions` | Syntax similar |
| `action_profile` | `ActionProfile` extern | Becomes extern object |
| `action_selector` | `ActionSelector` extern | Becomes extern object |
| `size` | `size` | Property preserved |
| `min_size` / `max_size` | Annotations | Becomes `@min_size`, `@max_size` |

**Sources:** [midend/actionSynthesis.cpp:51-56]()

### Control Flow Mapping

| P4-14 Construct | P4-16 Equivalent | Notes |
|-----------------|------------------|-------|
| `control` | `control` | Becomes parameterized control block |
| `apply(table)` | `table.apply()` | Method call syntax |
| Table hit/miss | `table.apply().hit` | Result object |
| `if (valid(hdr))` | `if (hdr.isValid())` | Method call |

**Sources:** Referenced from conversion context and P4-14 specification knowledge integrated into converter implementation

---

## Integration with Frontend Pipeline

The conversion integrates seamlessly into the frontend pipeline:

```mermaid
graph LR
    subgraph "File Input"
        File[".p4 source file"]
        Options["CompilerOptions<br/>version detection"]
    end
    
    subgraph "Dispatch"
        Check{"isv1()?"}
    end
    
    subgraph "P4-14 Path"
        V1Parse["V1ParserDriver"]
        V1Type["P4-14 TypeCheck"]
        Convert["P4V1::Converter"]
    end
    
    subgraph "P4-16 Path"
        P16Parse["P4ParserDriver"]
    end
    
    subgraph "Common Pipeline"
        IR["IR::P4Program<br/>P4-16 IR"]
        P16Type["P4-16 TypeCheck<br/>see page 4.2"]
        Midend["Midend Passes<br/>see page 4.5"]
    end
    
    File --> Options
    Options --> Check
    
    Check -->|true| V1Parse
    Check -->|false| P16Parse
    
    V1Parse --> V1Type
    V1Type --> Convert
    Convert --> IR
    
    P16Parse --> IR
    
    IR --> P16Type
    P16Type --> Midend
```

After conversion, the resulting P4-16 IR enters the standard frontend pipeline at the same point as native P4-16 programs. The P4-16 type checker must still run because:

1. The conversion may generate new expressions that need type checking
2. The P4-16 type system has additional constraints (e.g., table key match types)
3. Some P4-16 features (e.g., `typedef`, `enum`, `struct`) need resolution
4. The `TypeMap` and `ReferenceMap` must be populated for midend passes

**Sources:** [frontends/common/parseInput.h:62-99](), [frontends/common/parseInput.cpp:28-44]()

---

## Error Handling During Conversion

The conversion process includes comprehensive error checking:

| Error Condition | Detection Point | Error Type |
|----------------|-----------------|------------|
| Undefined header type | `AssignInitialTypes` [frontends/p4-14/typecheck.cpp:85]() | `ERR_TYPE_ERROR` |
| Undefined reference | `AssignInitialTypes` [frontends/p4-14/typecheck.cpp:229]() | `ERR_TYPE_ERROR` |
| Type mismatch | `combineTypes` [frontends/p4-14/typecheck.cpp:299]() | `ERR_TYPE_ERROR` |
| Signedness conflict | `combineTypes` [frontends/p4-14/typecheck.cpp:292]() | `ERR_TYPE_ERROR` |
| Wrong argument count | `InferActionArgsBottomUp` [frontends/p4-14/typecheck.cpp:467]() | `ERR_TYPE_ERROR` |
| Parse errors | `parseV1Program` [frontends/common/parseInput.h:44]() | Parser errors |
| Conversion failure | `parseV1Program` [frontends/common/parseInput.h:49]() | `BUG_CHECK` failure |

Errors are reported using the standard `ErrorReporter` system (see [Error Handling](#7.3)) with source location information preserved from the original P4-14 source.

**Sources:** [frontends/p4-14/typecheck.cpp:85-86](), [frontends/p4-14/typecheck.cpp:229-230](), [frontends/p4-14/typecheck.cpp:292-294](), [frontends/p4-14/typecheck.cpp:299-301]()

---

# Page: Definition-Use Analysis

# Definition-Use Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/p4tools/common/compiler/reachability.cpp](backends/p4tools/common/compiler/reachability.cpp)
- [backends/p4tools/common/compiler/reachability.h](backends/p4tools/common/compiler/reachability.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/small-step/reachability.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/small-step/reachability.cpp)
- [frontends/common/name_gateways.h](frontends/common/name_gateways.h)
- [frontends/common/resolveReferences/referenceMap.cpp](frontends/common/resolveReferences/referenceMap.cpp)
- [frontends/common/resolveReferences/referenceMap.h](frontends/common/resolveReferences/referenceMap.h)
- [frontends/common/resolveReferences/resolveReferences.cpp](frontends/common/resolveReferences/resolveReferences.cpp)
- [frontends/common/resolveReferences/resolveReferences.h](frontends/common/resolveReferences/resolveReferences.h)
- [frontends/p4-14/inline_control_flow.h](frontends/p4-14/inline_control_flow.h)
- [frontends/p4/callGraph.h](frontends/p4/callGraph.h)
- [frontends/p4/cloner.h](frontends/p4/cloner.h)
- [frontends/p4/def_use.cpp](frontends/p4/def_use.cpp)
- [frontends/p4/def_use.h](frontends/p4/def_use.h)
- [frontends/p4/localizeActions.cpp](frontends/p4/localizeActions.cpp)
- [frontends/p4/parameterSubstitution.h](frontends/p4/parameterSubstitution.h)
- [frontends/p4/setHeaders.cpp](frontends/p4/setHeaders.cpp)
- [frontends/p4/sideEffects.cpp](frontends/p4/sideEffects.cpp)
- [frontends/p4/sideEffects.h](frontends/p4/sideEffects.h)
- [frontends/p4/simplifyDefUse.cpp](frontends/p4/simplifyDefUse.cpp)
- [frontends/p4/simplifyDefUse.h](frontends/p4/simplifyDefUse.h)
- [frontends/p4/symbol_table.cpp](frontends/p4/symbol_table.cpp)
- [frontends/p4/symbol_table.h](frontends/p4/symbol_table.h)
- [frontends/p4/typeChecking/typeUnification.cpp](frontends/p4/typeChecking/typeUnification.cpp)
- [frontends/p4/typeMap.cpp](frontends/p4/typeMap.cpp)
- [frontends/p4/typeMap.h](frontends/p4/typeMap.h)
- [ir/ir.cpp](ir/ir.cpp)
- [lib/enumerator.h](lib/enumerator.h)
- [lib/iterator_range.h](lib/iterator_range.h)
- [midend/predication.cpp](midend/predication.cpp)
- [midend/predication.h](midend/predication.h)
- [testdata/p4_16_samples/header-stack-cast-init.p4](testdata/p4_16_samples/header-stack-cast-init.p4)
- [testdata/p4_16_samples/issue4500.p4](testdata/p4_16_samples/issue4500.p4)
- [testdata/p4_16_samples/pred.p4](testdata/p4_16_samples/pred.p4)
- [testdata/p4_16_samples/pred1.p4](testdata/p4_16_samples/pred1.p4)
- [testdata/p4_16_samples_outputs/gauntlet_list_as_in_argument-bmv2-midend.p4](testdata/p4_16_samples_outputs/gauntlet_list_as_in_argument-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/header-stack-cast-init-first.p4](testdata/p4_16_samples_outputs/header-stack-cast-init-first.p4)
- [testdata/p4_16_samples_outputs/header-stack-cast-init-frontend.p4](testdata/p4_16_samples_outputs/header-stack-cast-init-frontend.p4)
- [testdata/p4_16_samples_outputs/header-stack-cast-init-midend.p4](testdata/p4_16_samples_outputs/header-stack-cast-init-midend.p4)
- [testdata/p4_16_samples_outputs/header-stack-cast-init.p4](testdata/p4_16_samples_outputs/header-stack-cast-init.p4)
- [testdata/p4_16_samples_outputs/header-stack-cast-init.p4-stderr](testdata/p4_16_samples_outputs/header-stack-cast-init.p4-stderr)
- [testdata/p4_16_samples_outputs/issue1937-1-bmv2-frontend.p4](testdata/p4_16_samples_outputs/issue1937-1-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/issue1937-1-bmv2-midend.p4](testdata/p4_16_samples_outputs/issue1937-1-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/issue2288-1-midend.p4](testdata/p4_16_samples_outputs/issue2288-1-midend.p4)
- [testdata/p4_16_samples_outputs/issue2543-1-frontend.p4](testdata/p4_16_samples_outputs/issue2543-1-frontend.p4)
- [testdata/p4_16_samples_outputs/issue2543-1-midend.p4](testdata/p4_16_samples_outputs/issue2543-1-midend.p4)
- [testdata/p4_16_samples_outputs/issue4500-first.p4](testdata/p4_16_samples_outputs/issue4500-first.p4)
- [testdata/p4_16_samples_outputs/issue4500-midend.p4](testdata/p4_16_samples_outputs/issue4500-midend.p4)
- [testdata/p4_16_samples_outputs/pred-first.p4](testdata/p4_16_samples_outputs/pred-first.p4)
- [testdata/p4_16_samples_outputs/pred-frontend.p4](testdata/p4_16_samples_outputs/pred-frontend.p4)
- [testdata/p4_16_samples_outputs/pred.p4](testdata/p4_16_samples_outputs/pred.p4)
- [testdata/p4_16_samples_outputs/pred1-first.p4](testdata/p4_16_samples_outputs/pred1-first.p4)
- [testdata/p4_16_samples_outputs/pred1-frontend.p4](testdata/p4_16_samples_outputs/pred1-frontend.p4)
- [testdata/p4_16_samples_outputs/pred1.p4](testdata/p4_16_samples_outputs/pred1.p4)
- [testdata/p4_16_samples_outputs/side_effects-midend.p4](testdata/p4_16_samples_outputs/side_effects-midend.p4)

</details>



Definition-use (def-use) analysis is a foundational data-flow analysis used within the P4C compiler to track the definitions and usages of program variables across the control flow graph. In the context of the P4 programming language, def-use analysis enables critical semantic checks such as uninitialized variable detection, dead code identification, and header validity tracking. It also supports several optimization passes by providing precise information about variable lifetimes and usages.

This page documents the def-use analysis infrastructure in P4C, detailing the implementation of key passes like `SimplifyDefUse` and `LocalCopyPropagation`. It explains core classes such as `StorageLocation`, `Definitions`, and visitors that compute and utilize definition sets. The discussion includes interactions with P4-specific semantics such as header validity and control flow constructs.

---

## Overview and Context in P4C

Def-use analysis in P4C occurs after the frontend has completed type checking and resolution and before midend optimizations. It produces results used by multiple passes, including:

- **Uninitialized Variable Detection:** Identifies variables potentially read before assignment.
- **Dead Code Elimination:** Detects definitions without corresponding uses.
- **Header Validity Tracking:** Tracks the validity bits of P4 headers for correct semantic checks.
- **Side Effects Analysis:** Helps determine side-effecting expressions in conjunction with other analyses.

The analysis is built on top of the compiler's IR and leverages reference mapping and type information provided by earlier passes.

```mermaid
flowchart TD
    Parser["P4 Program Parsing"]
    TypeChecker["Type Checking & Reference Resolution"]
    DefUse["Definition-Use Analysis (ComputeWriteSet, FindUninitialized)"]
    SimplifyDefUse["SimplifyDefUse Pass"]
    LocalCopyProp["LocalCopyPropagation Pass"]
    Optimization["Midend Optimizations"]

    Parser --> TypeChecker
    TypeChecker --> DefUse
    DefUse --> SimplifyDefUse
    SimplifyDefUse --> LocalCopyProp
    LocalCopyProp --> Optimization
```

**Sources:** [frontends/p4/def_use.h:23-233](), [frontends/p4/def_use.cpp:16-762](), [frontends/p4/simplifyDefUse.cpp:1-324]() 

---

## Core Data Structures and Classes

The def-use analysis models program storage, control-flow locations, and definitions using the following primary components:

```mermaid
classDiagram
    class StorageLocation {
        +const IR::Type* type
        +cstring name
        +getValidBits()
        +removeHeaders()
        +addLastIndexField()
    }
    class BaseLocation {
        +StorageLocation base (simple variables)
    }
    class WithFieldsLocation {
        +fieldLocations: map[cstring, StorageLocation*]
        +addField(field: cstring)
    }
    class StructLocation {
        +isHeader()
        +isHeaderUnion()
        +isStruct()
    }
    class IndexedLocation {
        +elements: vector[StorageLocation*]
        +addElement(index: unsigned)
    }
    class TupleLocation
    class ArrayLocation
    class LocationSet {
        +join(LocationSet*)
        +getField(cstring)
        +canonicalize()
        +getValidBits()
    }
    class ProgramPoint {
        +stack: vector[IR::Node*]
        +isBeforeStart()
    }
    class Definitions {
        +definitions: map[BaseLocation*, ProgramPoints*]
        +getPoints(locationSet: LocationSet)
        +setDefinition(locationSet: LocationSet, points: ProgramPoints*)
    }
    class AllDefinitions {
        +storageMap: StorageMap
        +getDefinitions(point: ProgramPoint)
        +setDefinitionsAt(point: ProgramPoint, defs: Definitions*)
    }
    class ComputeWriteSet {
        +allDefinitions: AllDefinitions*
        +currentDefinitions: Definitions*
        +expressionWrites(expr: IR::Expression*, writes: LocationSet*)
    }
    class FindUninitialized {
        +definitions: AllDefinitions*
        +hasUses: HasUses
        +getCurrentDefinitions()
    }

    BaseLocation --|> StorageLocation
    StructLocation --|> WithFieldsLocation
    TupleLocation --|> IndexedLocation
    ArrayLocation --|> IndexedLocation

    LocationSet o-- StorageLocation
    ProgramPoint --o Definitions
    Definitions --o AllDefinitions
    AllDefinitions --o ComputeWriteSet
    AllDefinitions --o FindUninitialized
```

- **StorageLocation & subclasses:** Represent all memory locations that can be defined or used. This includes simple variables (`BaseLocation`), structured types (`StructLocation`), tuples (`TupleLocation`), and arrays or header stacks (`ArrayLocation`). The hierarchy supports nested field accesses and collections.

- **LocationSet:** Represents sets of storage locations on which definitions or uses may occur. Supports operations like joining two sets or extracting specific fields.

- **ProgramPoint:** Models a particular point in the program with context—a stack of IR nodes representing control flow and program structure.

- **Definitions:** Maps `BaseLocation`s to the set of `ProgramPoints` where a definition occurs (locations in the control flow where a variable is assigned).

- **AllDefinitions:** The top-level mapping that associates program points with `Definitions`. Maintains and queries data flow of definitions through control flow edges.

- **ComputeWriteSet (visitor):** Traverses the IR to compute writes (definitions) at program points, collecting which variables may be assigned.

- **FindUninitialized (visitor):** Traverses expressions to detect uses of variables that are not defined at the given program point, using stored definitions.

**Sources:** [frontends/p4/def_use.h:43-233](), [frontends/p4/def_use.cpp:16-400](), [frontends/p4/simplifyDefUse.cpp:20-90]()

---

## Program Points and Definition Tracking

The `ProgramPoint` class is central to capturing where in the program a definition or use occurs. It uses an inlined vector stack of IR nodes that reflects control flow context, e.g., nested blocks or expressions, to disambiguate locations precisely.

Definitions for variables are tracked via the `Definitions` class which maps `BaseLocation*` to `ProgramPoints*`. The complete set of definitions at a particular program point is maintained by `AllDefinitions`. This hierarchy provides efficient operations to query which locations are defined at any point in the program.

```mermaid
sequenceDiagram
    participant IR as IR Nodes
    participant CWS as ComputeWriteSet
    participant AD as AllDefinitions
    participant FU as FindUninitialized
    participant HU as HasUses

    IR->>CWS: Traverse program IR to identify writes
    CWS->>AD: Update Definitions with variable writes
    IR->>FU: Traverse to find uninitialized variable uses
    FU->>AD: Query definitions at current point
    FU->>IR: Report warnings on uninitialized use
    FU->>HU: Track which definitions have uses
    IR->>HU: Query used definitions after analysis
```

Together, these classes model the data-flow lattice of definitions and provide a basis for propagation and error detection.

**Sources:** [frontends/p4/def_use.h:391-464](), [frontends/p4/def_use.cpp:277-370](), [frontends/p4/simplifyDefUse.cpp:372-466]()

---

## Main Passes and Visitors for Def-Use Analysis

### ComputeWriteSet Visitor

`ComputeWriteSet` computes the set of storage locations that each statement or expression writes to. It handles:

- Assignments, declarations, modifications of variables.
- Method calls when their side effects modify storage.
- Control flow including branching and looping.

It uses `AllDefinitions` to record writes at each program point.

```cpp
class ComputeWriteSet : public Inspector {
    AllDefinitions *allDefinitions;
    Definitions *currentDefinitions;

    void expressionWrites(const IR::Expression* expression, const LocationSet* writes);
    // More traversal logic...
};
```

Writes collected here feed into the overall def-use information.

**Sources:** [frontends/p4/def_use.h:608-631](), [frontends/p4/def_use.cpp:497-636]()

---

### FindUninitialized Visitor

`FindUninitialized` detects variables that might be used before they are defined. It checks for each variable use if there is a reaching definition at the program point. It tracks used definitions with a `HasUses` helper, enabling the identification of dead code.

This visitor also handles special P4 constructs such as header valid bits and provides warnings for uninitialized usages.

```cpp
class FindUninitialized : public Inspector {
    AllDefinitions *definitions;
    HasUses &hasUses;

    Definitions* getCurrentDefinitions() const;
    // Handles detection logic...
};
```

**Sources:** [frontends/p4/simplifyDefUse.cpp:330-466]()

---

### SimplifyDefUse and LocalCopyPropagation Passes

- **SimplifyDefUse:** Cleans and simplifies IR nodes based on def-use information, performing expression flattening and removal of unnecessary temporaries, ensuring side-effect ordering.

- **LocalCopyPropagation:** Performs copy propagation using def-use sets, replacing copies of values by their root definitions where safe and possible. This helps remove redundant assignments and simplify the IR.

These passes rely heavily on def-use analysis results to ensure correctness.

**Sources:** [frontends/p4/simplifyDefUse.cpp:10-324](), [frontends/p4/sideEffects.cpp:16-270]()

---

## Header Validity Tracking

P4's header types have semantic "validity" bits indicating if the header has been parsed and thus contains valid data. Def-use analysis tracks these bits carefully to catch invalid accesses.

The `HeaderDefinitions` class in `simplifyDefUse.cpp` maintains an abstraction of header validity as ternary logic states (`Yes`, `No`, `Maybe`). It:

- Tracks setting and clearing of header valid bits through methods (`setValid()`, `setInvalid()`, etc.).
- Handles branching control-flow where validity can diverge.
- Correctly propagates validity information in assignments and accesses between headers, header stacks, and unions.

```mermaid
flowchart TD
    Declarations["Declarations & Types"]
    InitState["Initialize Header Validity States"]
    TrackOps["Track Validity-changing Operations"]
    BranchMerge["Merge Branch Validities"]
    CheckUse["Check Validity on Header Field Use"]

    Declarations --> InitState
    InitState --> TrackOps
    TrackOps --> BranchMerge
    BranchMerge --> CheckUse
```

This specialized handling ensures the compiler respects P4 header validity semantics during transformations.

**Sources:** [frontends/p4/simplifyDefUse.cpp:90-321]()

---

## Integration and Usage of Def-Use Analysis

Def-use information produced by the above infrastructure is leveraged by:

- **RemoveUnusedDeclarations Pass:** Identifies unused variables and declarations for elimination, reducing code size and improving performance.

- **SideEffects Analysis:** Uses def-use info to clarify which expressions can be considered pure or side-effect free.

- **StrengthReduction and Constant Folding:** Optimize arithmetic and logical operations using knowledge of variable lifetimes and values.

- **Frontend Error Detection:** Detects uninitialized variables and warns the user during compilation, improving program correctness.

```mermaid
flowchart LR
    DefUseAnalysis --> RemoveUnusedDeclarations
    DefUseAnalysis --> SideEffects
    DefUseAnalysis --> Optimizations
    DefUseAnalysis --> ErrorReporting
```

This tight integration underlines the centrality of def-use analysis in the P4C compiler pipeline.

**Sources:** [frontends/p4/unusedDeclarations.cpp:20-70](), [frontends/p4/sideEffects.cpp:10-120]()

---

## Summary

The P4C def-use analysis framework models program variables as hierarchical storage locations and tracks their definitions across program points. The core architecture uses IR visitors such as `ComputeWriteSet` and `FindUninitialized` to compute and check definitions relative to control flow. It supports specialized P4 features like header validity tracking.

The analysis enables uninitialized variable detection, supports optimizations like copy propagation, and assists in dead code elimination. Its design abstracts program state through stable data structures (`StorageLocation`, `Definitions`, `ProgramPoint`) that precisely represent the semantics of P4 programs and their control flows.

---

# References

- `frontends/p4/def_use.h:23-233`  
- `frontends/p4/def_use.cpp:16-762`  
- `frontends/p4/simplifyDefUse.cpp:1-324`  
- `frontends/p4/sideEffects.cpp:16-270`  
- `frontends/p4/unusedDeclarations.cpp` (indirect)  
- `frontends/p4/def_use.cpp:497-762`  
- `frontends/p4/simplifyDefUse.cpp:90-321`

---

# Page: Frontend Pipeline

# Frontend Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/p4test/p4test.h](backends/p4test/p4test.h)
- [backends/p4tools/common/compiler/configuration.h](backends/p4tools/common/compiler/configuration.h)
- [backends/p4tools/common/compiler/convert_struct_expr.cpp](backends/p4tools/common/compiler/convert_struct_expr.cpp)
- [backends/p4tools/common/compiler/convert_struct_expr.h](backends/p4tools/common/compiler/convert_struct_expr.h)
- [backends/p4tools/common/compiler/midend.cpp](backends/p4tools/common/compiler/midend.cpp)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4/actionsInlining.cpp](frontends/p4/actionsInlining.cpp)
- [frontends/p4/actionsInlining.h](frontends/p4/actionsInlining.h)
- [frontends/p4/alias.h](frontends/p4/alias.h)
- [frontends/p4/commonInlining.h](frontends/p4/commonInlining.h)
- [frontends/p4/coreLibrary.h](frontends/p4/coreLibrary.h)
- [frontends/p4/deprecated.cpp](frontends/p4/deprecated.cpp)
- [frontends/p4/deprecated.h](frontends/p4/deprecated.h)
- [frontends/p4/evaluator/evaluator.cpp](frontends/p4/evaluator/evaluator.cpp)
- [frontends/p4/evaluator/evaluator.h](frontends/p4/evaluator/evaluator.h)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/functionsInlining.cpp](frontends/p4/functionsInlining.cpp)
- [frontends/p4/functionsInlining.h](frontends/p4/functionsInlining.h)
- [frontends/p4/inlining.cpp](frontends/p4/inlining.cpp)
- [frontends/p4/inlining.h](frontends/p4/inlining.h)
- [frontends/p4/localizeActions.h](frontends/p4/localizeActions.h)
- [frontends/p4/methodInstance.cpp](frontends/p4/methodInstance.cpp)
- [frontends/p4/methodInstance.h](frontends/p4/methodInstance.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/specialize.cpp](frontends/p4/specialize.cpp)
- [frontends/p4/specialize.h](frontends/p4/specialize.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [frontends/p4/typeChecking/constantTypeSubstitution.h](frontends/p4/typeChecking/constantTypeSubstitution.h)
- [frontends/p4/typeChecking/typeCheckDecl.cpp](frontends/p4/typeChecking/typeCheckDecl.cpp)
- [frontends/p4/typeChecking/typeCheckTypes.cpp](frontends/p4/typeChecking/typeCheckTypes.cpp)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [ir/loop-visitor.cpp](ir/loop-visitor.cpp)
- [ir/pattern.h](ir/pattern.h)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [midend/compileTimeOps.h](midend/compileTimeOps.h)
- [midend/convertEnums.cpp](midend/convertEnums.cpp)
- [midend/convertEnums.h](midend/convertEnums.h)
- [midend/copyStructures.cpp](midend/copyStructures.cpp)
- [midend/copyStructures.h](midend/copyStructures.h)
- [midend/def_use.cpp](midend/def_use.cpp)
- [midend/def_use.h](midend/def_use.h)
- [midend/eliminateTuples.h](midend/eliminateTuples.h)
- [midend/flattenUnions.h](midend/flattenUnions.h)
- [midend/interpreter.cpp](midend/interpreter.cpp)
- [midend/interpreter.h](midend/interpreter.h)
- [midend/parserUnroll.cpp](midend/parserUnroll.cpp)
- [midend/parserUnroll.h](midend/parserUnroll.h)
- [midend/simplifyBitwise.cpp](midend/simplifyBitwise.cpp)
- [midend/simplifyBitwise.h](midend/simplifyBitwise.h)
- [midend/unrollLoops.cpp](midend/unrollLoops.cpp)
- [midend/unrollLoops.h](midend/unrollLoops.h)
- [p4include/core.p4](p4include/core.p4)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/env.h.in](test/gtest/env.h.in)
- [test/gtest/midend_def_use.cpp](test/gtest/midend_def_use.cpp)
- [test/gtest/parser_unroll.cpp](test/gtest/parser_unroll.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_errors/div3.p4](testdata/p4_16_errors/div3.p4)
- [testdata/p4_16_errors/enumcrash1.p4](testdata/p4_16_errors/enumcrash1.p4)
- [testdata/p4_16_errors/issue5268.p4](testdata/p4_16_errors/issue5268.p4)
- [testdata/p4_16_errors_outputs/const1_e.p4-stderr](testdata/p4_16_errors_outputs/const1_e.p4-stderr)
- [testdata/p4_16_errors_outputs/div.p4-stderr](testdata/p4_16_errors_outputs/div.p4-stderr)
- [testdata/p4_16_errors_outputs/div0.p4-stderr](testdata/p4_16_errors_outputs/div0.p4-stderr)
- [testdata/p4_16_errors_outputs/div1.p4-stderr](testdata/p4_16_errors_outputs/div1.p4-stderr)
- [testdata/p4_16_errors_outputs/div3-first.p4](testdata/p4_16_errors_outputs/div3-first.p4)
- [testdata/p4_16_errors_outputs/div3-frontend.p4](testdata/p4_16_errors_outputs/div3-frontend.p4)
- [testdata/p4_16_errors_outputs/div3.p4](testdata/p4_16_errors_outputs/div3.p4)
- [testdata/p4_16_errors_outputs/div3.p4-stderr](testdata/p4_16_errors_outputs/div3.p4-stderr)
- [testdata/p4_16_errors_outputs/enumcrash1.p4](testdata/p4_16_errors_outputs/enumcrash1.p4)
- [testdata/p4_16_errors_outputs/enumcrash1.p4-stderr](testdata/p4_16_errors_outputs/enumcrash1.p4-stderr)
- [testdata/p4_16_errors_outputs/function1_e.p4-stderr](testdata/p4_16_errors_outputs/function1_e.p4-stderr)
- [testdata/p4_16_errors_outputs/issue5268.p4](testdata/p4_16_errors_outputs/issue5268.p4)
- [testdata/p4_16_errors_outputs/issue5268.p4-stderr](testdata/p4_16_errors_outputs/issue5268.p4-stderr)
- [testdata/p4_16_errors_outputs/neg.p4-stderr](testdata/p4_16_errors_outputs/neg.p4-stderr)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples/forloop8.p4](testdata/p4_16_samples/forloop8.p4)
- [testdata/p4_16_samples/forloop9.p4](testdata/p4_16_samples/forloop9.p4)
- [testdata/p4_16_samples/header_union_is_valid_in_parser.p4](testdata/p4_16_samples/header_union_is_valid_in_parser.p4)
- [testdata/p4_16_samples/inline-function2.p4](testdata/p4_16_samples/inline-function2.p4)
- [testdata/p4_16_samples/issue4739.p4](testdata/p4_16_samples/issue4739.p4)
- [testdata/p4_16_samples/issue4796.p4](testdata/p4_16_samples/issue4796.p4)
- [testdata/p4_16_samples/non_header_array_access_in_parser.p4](testdata/p4_16_samples/non_header_array_access_in_parser.p4)
- [testdata/p4_16_samples/slice-def-use2.p4](testdata/p4_16_samples/slice-def-use2.p4)
- [testdata/p4_16_samples/tuple5a.p4](testdata/p4_16_samples/tuple5a.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/forloop8-first.p4](testdata/p4_16_samples_outputs/forloop8-first.p4)
- [testdata/p4_16_samples_outputs/forloop8-frontend.p4](testdata/p4_16_samples_outputs/forloop8-frontend.p4)
- [testdata/p4_16_samples_outputs/forloop8-midend.p4](testdata/p4_16_samples_outputs/forloop8-midend.p4)
- [testdata/p4_16_samples_outputs/forloop8.p4](testdata/p4_16_samples_outputs/forloop8.p4)
- [testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-first.p4](testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-first.p4)
- [testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-frontend.p4](testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-frontend.p4)
- [testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-midend.p4](testdata/p4_16_samples_outputs/header_union_is_valid_in_parser-midend.p4)
- [testdata/p4_16_samples_outputs/header_union_is_valid_in_parser.p4](testdata/p4_16_samples_outputs/header_union_is_valid_in_parser.p4)
- [testdata/p4_16_samples_outputs/header_union_is_valid_in_parser.p4-stderr](testdata/p4_16_samples_outputs/header_union_is_valid_in_parser.p4-stderr)
- [testdata/p4_16_samples_outputs/inline-function2-first.p4](testdata/p4_16_samples_outputs/inline-function2-first.p4)
- [testdata/p4_16_samples_outputs/inline-function2-frontend.p4](testdata/p4_16_samples_outputs/inline-function2-frontend.p4)
- [testdata/p4_16_samples_outputs/inline-function2-midend.p4](testdata/p4_16_samples_outputs/inline-function2-midend.p4)
- [testdata/p4_16_samples_outputs/inline-function2.p4](testdata/p4_16_samples_outputs/inline-function2.p4)
- [testdata/p4_16_samples_outputs/inline-function2.p4-stderr](testdata/p4_16_samples_outputs/inline-function2.p4-stderr)
- [testdata/p4_16_samples_outputs/issue1466-frontend.p4](testdata/p4_16_samples_outputs/issue1466-frontend.p4)
- [testdata/p4_16_samples_outputs/issue1466-midend.p4](testdata/p4_16_samples_outputs/issue1466-midend.p4)
- [testdata/p4_16_samples_outputs/issue4739-first.p4](testdata/p4_16_samples_outputs/issue4739-first.p4)
- [testdata/p4_16_samples_outputs/issue4796-first.p4](testdata/p4_16_samples_outputs/issue4796-first.p4)
- [testdata/p4_16_samples_outputs/issue4796-frontend.p4](testdata/p4_16_samples_outputs/issue4796-frontend.p4)
- [testdata/p4_16_samples_outputs/issue4796-midend.p4](testdata/p4_16_samples_outputs/issue4796-midend.p4)
- [testdata/p4_16_samples_outputs/issue4796.p4](testdata/p4_16_samples_outputs/issue4796.p4)
- [testdata/p4_16_samples_outputs/issue982-first.p4](testdata/p4_16_samples_outputs/issue982-first.p4)
- [testdata/p4_16_samples_outputs/issue982-frontend.p4](testdata/p4_16_samples_outputs/issue982-frontend.p4)
- [testdata/p4_16_samples_outputs/issue982-midend.p4](testdata/p4_16_samples_outputs/issue982-midend.p4)
- [testdata/p4_16_samples_outputs/issue982.p4](testdata/p4_16_samples_outputs/issue982.p4)
- [testdata/p4_16_samples_outputs/non_header_array_access_in_parser-first.p4](testdata/p4_16_samples_outputs/non_header_array_access_in_parser-first.p4)
- [testdata/p4_16_samples_outputs/non_header_array_access_in_parser-frontend.p4](testdata/p4_16_samples_outputs/non_header_array_access_in_parser-frontend.p4)
- [testdata/p4_16_samples_outputs/non_header_array_access_in_parser-midend.p4](testdata/p4_16_samples_outputs/non_header_array_access_in_parser-midend.p4)
- [testdata/p4_16_samples_outputs/non_header_array_access_in_parser.p4](testdata/p4_16_samples_outputs/non_header_array_access_in_parser.p4)
- [testdata/p4_16_samples_outputs/non_header_array_access_in_parser.p4-stderr](testdata/p4_16_samples_outputs/non_header_array_access_in_parser.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [testdata/p4_16_samples_outputs/slice-def-use2-first.p4](testdata/p4_16_samples_outputs/slice-def-use2-first.p4)
- [testdata/p4_16_samples_outputs/slice-def-use2-frontend.p4](testdata/p4_16_samples_outputs/slice-def-use2-frontend.p4)
- [testdata/p4_16_samples_outputs/slice-def-use2-midend.p4](testdata/p4_16_samples_outputs/slice-def-use2-midend.p4)
- [testdata/p4_16_samples_outputs/slice-def-use2.p4](testdata/p4_16_samples_outputs/slice-def-use2.p4)
- [testdata/p4_16_samples_outputs/slice-def-use2.p4-stderr](testdata/p4_16_samples_outputs/slice-def-use2.p4-stderr)
- [testdata/p4_16_samples_outputs/tuple5a-first.p4](testdata/p4_16_samples_outputs/tuple5a-first.p4)
- [testdata/p4_16_samples_outputs/tuple5a-frontend.p4](testdata/p4_16_samples_outputs/tuple5a-frontend.p4)
- [testdata/p4_16_samples_outputs/tuple5a-midend.p4](testdata/p4_16_samples_outputs/tuple5a-midend.p4)
- [testdata/p4_16_samples_outputs/tuple5a.p4](testdata/p4_16_samples_outputs/tuple5a.p4)

</details>



## Purpose and Scope

The Frontend Pipeline in the P4C compiler covers the entire set of passes that transform a parsed P4 program into a fully type-checked and elaborated representation. It includes semantic validation, generic specialization, inlining, constant folding, control flow simplification, and program evaluation through the `EvaluatorPass`. The pipeline bridges the conceptual source code and the intermediate representation ready for backend compilation.

This page details the full sequence of frontend and midend passes, their implementation, orchestration, data flow, and key components such as `TypeMap`, `ReferenceMap`, and the `EvaluatorPass`. It also describes how specialization and inlining are interleaved with constant folding and control flow simplification to prepare the P4 program for backend processing.

## Pipeline Architecture

The frontend pipeline operates after parsing and before the backend passes. It consumes the IR generated by the parser and produces a fully elaborated IR typed and resolved, exposing the program’s components through a `IR::ToplevelBlock`. 

The architecture can be summarized as:

```mermaid
graph LR
    SourceCode["P4 Source File"]
    Frontend["FrontEnd Pipeline<br/>frontends/p4/frontend.cpp"]
    Midend["MidEnd Pipeline<br/>Backend-specific"]
    Backend["Backend Codegen"]
    Output["Target Artifact"]
    
    SourceCode --> Frontend
    Frontend --> Midend
    Midend --> Backend
    Backend --> Output
    
    Frontend -- "Symbol Resolution" --> RefMap["ReferenceMap"]
    Frontend -- "Type Info" --> TypeMap["TypeMap"]
    Frontend --> EvaluatorPass["EvaluatorPass"]
    EvaluatorPass --> IRBlock["IR::ToplevelBlock"]
    IRBlock --> Midend
```

The `FrontEnd` class manages this pipeline in `frontends/p4/frontend.cpp`. The midend, which follows frontend, is backend-dependent but shares many common transformations and simplifications (see [Backends](#5)). 

Sources: frontends/p4/frontend.cpp:180-337, frontends/p4/evaluator/evaluator.h

## Frontend Pass Sequence

The sequence of passes in the frontend pipeline can be logically divided into six main phases:

```mermaid
graph TD
    ParsedIR["Parsed IR::P4Program"]
    
    subgraph InitialValidation
        ParseAnnotations["ParseAnnotationBodies"]
        PrettyPrint["PrettyPrint"]
        ValidateParsedProgram["ValidateParsedProgram"]
        CreateBuiltins["CreateBuiltins"]
    end
    
    subgraph TypeInference
        ConstantFolding1["ConstantFolding (pre-type)"]
        TypeInference["TypeInference (Bidirectional)"]
        DefaultValues["DefaultValues"]
        SpecializationLoop["PassRepeated: SpecializeGenericTypes, DefaultArguments, SpecializeGenericFunctions"]
        CheckCoreMethods["CheckCoreMethods & StaticAssert"]
    end
    
    subgraph Optimization
        ConstantFolding2["ConstantFolding (post-type)"]
        StrengthReduction["StrengthReduction"]
        Reassociation["Reassociation"]
        RemoveUselessCasts["UselessCasts"]
        SimplifyControlFlow["SimplifyControlFlow"]
        RemoveParserIfs["RemoveParserIfs"]
        SimplifyParsers["SimplifyParsers"]
        SideEffectOrdering["SideEffectOrdering"]
        UniqueNames["UniqueNames"]
        MoveDeclarations["MoveDeclarations"]
        AddSwitchDefaults["SwitchAddDefault"]
        SimplifySwitch["SimplifySwitch"]
    end
    
    subgraph SpecializationAndElaboration
        SpecializeAll["SpecializeAll"]
        RemoveParserControlFlow["RemoveParserControlFlow"]
        RemoveReturns["RemoveReturns"]
        RemoveDontcareArgs["RemoveDontcareArgs"]
        MoveConstructors["MoveConstructors"]
        RemoveRedundantParsers["RemoveRedundantParsers"]
        ClearTypeMap["ClearTypeMap"]
        EvaluatorPass["EvaluatorPass (create ToplevelBlock)"]
    end
    
    subgraph Inlining
        Inline["Inline (Parsers & Controls)"]
        InlineActions["InlineActions"]
        LocalizeAllActions["LocalizeAllActions"]
        RemoveActionParameters["RemoveActionParameters"]
        InlineFunctions["InlineFunctions"]
        SetHeaders["SetHeaders"]
        CheckConstants["CheckConstants"]
        SimplifyDefUse["SimplifyDefUse"]
        RemoveUnusedDeclarations["RemoveAllUnusedDeclarations"]
        HierarchicalNames["HierarchicalNames"]
    end
    
    subgraph Finalization
        CheckShadowing["CheckShadowing (Final)"]
        FrontEndLast["FrontEndLast (Marker pass)"]
    end

    ParsedIR --> ParseAnnotations
    ParseAnnotations --> PrettyPrint
    PrettyPrint --> ValidateParsedProgram
    ValidateParsedProgram --> CreateBuiltins

    CreateBuiltins --> ConstantFolding1
    ConstantFolding1 --> TypeInference
    TypeInference --> DefaultValues
    DefaultValues --> SpecializationLoop
    SpecializationLoop --> CheckCoreMethods

    CheckCoreMethods --> ConstantFolding2
    ConstantFolding2 --> StrengthReduction
    StrengthReduction --> Reassociation
    Reassociation --> RemoveUselessCasts
    RemoveUselessCasts --> SimplifyControlFlow
    SimplifyControlFlow --> RemoveParserIfs
    RemoveParserIfs --> SimplifyParsers
    SimplifyParsers --> SideEffectOrdering
    SideEffectOrdering --> UniqueNames
    UniqueNames --> MoveDeclarations
    MoveDeclarations --> AddSwitchDefaults
    AddSwitchDefaults --> SimplifySwitch

    SimplifySwitch --> SpecializeAll
    SpecializeAll --> RemoveParserControlFlow
    RemoveParserControlFlow --> RemoveReturns
    RemoveReturns --> RemoveDontcareArgs
    RemoveDontcareArgs --> MoveConstructors
    MoveConstructors --> RemoveRedundantParsers
    RemoveRedundantParsers --> ClearTypeMap
    ClearTypeMap --> EvaluatorPass

    EvaluatorPass --> Inline
    Inline --> InlineActions
    InlineActions --> LocalizeAllActions
    LocalizeAllActions --> RemoveActionParameters
    RemoveActionParameters --> InlineFunctions
    InlineFunctions --> SetHeaders
    SetHeaders --> CheckConstants
    CheckConstants --> SimplifyDefUse
    SimplifyDefUse --> RemoveUnusedDeclarations
    RemoveUnusedDeclarations --> HierarchicalNames

    HierarchicalNames --> CheckShadowing
    CheckShadowing --> FrontEndLast
```

### Phase 1: Initial Validation and Setup

This phase parses annotation bodies, optionally pretty prints the input, validates basic program syntax, and synthesizes built-in constructs.

- **`ParseAnnotationBodies`** — Parses and structures annotation syntax to attach metadata to nodes.
- **`PrettyPrint`** — Conditionally outputs the parsed program in pretty-printed P4 for debugging.
- **`ValidateParsedProgram`** — Checks fundamental syntactic and semantic consistency post-parse.
- **`CreateBuiltins`** — Inserts synthesized standard library constructs and built-in declarations.
- **`CheckShadowing`** — Reports issues due to name shadowing.

These passes initialize the groundwork for semantic checks and transformations.

Sources: frontends/p4/frontend.cpp:194-202

### Phase 2: Type Inference and Checking

This multi-pass phase uses bidirectional type inference to determine all types, instantiate generics, insert explicit casts, and ensure type correctness.

Key passes:

- **`ConstantFolding`** (pre-type inference) evaluates constant expressions needed for typing (e.g., default constants).
- **`TypeInference`** performs main bidirectional inference with strict struct checking.
- **`DefaultValues`** assigns default values where missing.
- **`PassRepeated`** for specialization: runs `SpecializeGenericTypes`, `DefaultArguments`, and `SpecializeGenericFunctions` repeatedly until no changes occur.
- **`CheckCoreMethods`** verifies basic method adherence and enforces static assertions.

This iterative approach handles circular dependencies between generics and types.

Sources: frontends/p4/frontend.cpp:205-233

### Phase 3: Optimization and Simplification

Once typing is complete, the program undergoes expression simplifications and control flow cleanups:

- **`ConstantFolding`** (post-type) optimizes constant expressions.
- **`StrengthReduction`** replaces expensive ops with cheaper forms.
- **`Reassociation`** reorders expressions to enable further optimization.
- **`UselessCasts`** removes redundant casts.
- **`SimplifyControlFlow`**, **`RemoveParserIfs`**, **`SimplifyParsers`** — optimize dead code, unreachable statements, and streamline parser states.
- **`SideEffectOrdering`** enforces correct evaluation order.
- Naming and declaration handling passes like **`UniqueNames`**, **`MoveDeclarations`** prepare IR for backend consumption.
- **`SwitchAddDefault`** and **`SimplifySwitch`** fix switch statements.

Sources: frontends/p4/frontend.cpp:236-265

### Phase 4: Specialization and Elaboration

Central to frontend, **`SpecializeAll`** expands generic packages into concrete instantiations, eliminating abstractions:

- Instantiates the main package declaration.
- Substitutes type and value parameters.
- Removes generic constructs.
- Produces a simplified, monomorphic program IR ready for evaluation.

Further cleanup removes parser state variables, returns, and unnecessary parameters.

Then `ClearTypeMap` prepares for reevaluation.

Finally, **`EvaluatorPass`** interprets the specialized program, producing the `IR::ToplevelBlock` that contains instantiated parsers, controls, and externs.

Sources: frontends/p4/frontend.cpp:266-274

### Phase 5: Inlining (when optimizing)

Conditional on optimization settings, aggressive inlining proceeds:

- **`Inline`** inlines parsers and controls, removing direct calls.
- **`InlineActions`** and **`LocalizeAllActions`** inline action invocations and move them to tables.
- **`RemoveActionParameters`** removes action parameters to simplify calls.
- **`InlineFunctions`** inlines function calls.
- Followed by passes setting header validity (**`SetHeaders`**), checking constants (**`CheckConstants`**), and simplifying def-use chains (**`SimplifyDefUse`**).
- Dead declarations are pruned (**`RemoveAllUnusedDeclarations`**).
- Hierarchical names are flattened (**`HierarchicalNames`**) for backend compatibility.

Sources: frontends/p4/frontend.cpp:276-310

### Phase 6: Finalization

Final passes ensure clean IR:

- **`CheckShadowing`** runs a last check on the entire program's naming hygiene.
- **`FrontEndLast`** is an empty marker pass marking frontend completion for debugging.

Sources: frontends/p4/frontend.cpp:316-320

## Pass Management and Configuration

### PassManager Framework

Pass orchestration uses the `PassManager` infrastructure of the compiler. Passes are chained sequentially or repeated until fixpoint (`PassRepeated`). Conditional passes use `PassIf`, and arbitrary functions can embed as `VisitFunctor`.

```mermaid
graph LR
    PassManager["PassManager<br/>ir/pass_manager.h"]
    Seq["addPasses()"]
    Repeated["PassRepeated"]
    Conditional["PassIf"]
    Functor["VisitFunctor (lambda)"]
    
    PassManager --> Seq
    PassManager --> Repeated
    PassManager --> Conditional
    PassManager --> Functor
    
    Seq -.-> TypeCheckingAfterModifications
```

This design supports flexible, modular configuration of passes, including the complex specialization and type checking interplay.

Sources: frontends/p4/frontend.cpp:193-275, ir/pass_manager.h

### Debug Hooks and Pass Dumping

The frontend pipeline registers debug hooks through `addDebugHooks()` that invoke `ParserOptions::dumpPass()` after each pass:

- Pass name matching against `--top4` CLI option patterns.
- Output file naming with pass sequence number and name for traceability.
- IR pretty-printed using the `ToP4` visitor.

This mechanism enables deep debugging and incremental IR inspection.

Sources: frontends/p4/frontend.cpp:334, frontends/common/parser_options.cpp:459-501

### Command-Line Control of Passes

The compiler options allow selective pass listing and exclusion:

- `--listFrontendPasses` lists all frontend passes.
- `--excludeFrontendPasses` skips named frontend passes.
- `--excludeMidendPasses` controls midend passes.
- Pass removal is handled by `PassManager::removePasses()`.

Sources: frontends/common/options.cpp:23-54, frontends/p4/frontend.cpp:322-330

## Key Data Structures

### TypeMap

`TypeMap` stores type information for IR nodes and manages flags:

- Stores computed types for expressions and declarations.
- Supports strict struct checking enabling/disabling.
- Cleared before final evaluation since types are recalculated in evaluation.
  
It is instantiated once and shared across many passes needing type info.

Sources: frontends/p4/typeMap.h, frontends/p4/frontend.cpp:184

### ReferenceMap

`ReferenceMap` handles name resolution:

- Maps IR `PathExpression` nodes to their declaration definitions.
- Tracks nested scopes and symbol lifetime.
- Supports P4-14 and P4-16 semantics through configuration.

Widely used in type checking, specialization, and inlining.

Sources: frontends/common/resolveReferences/referenceMap.h, frontends/p4/frontend.cpp:184

## EvaluatorPass and ToplevelBlock

### EvaluatorPass

The `EvaluatorPass` is responsible for:

- Finding the main package instantiation.
- Evaluating constructor arguments.
- Instantiating package blocks (parsers, controls, externs).
- Substituting parameters.
- Producing an `IR::ToplevelBlock` encapsulating the fully elaborated program.

```mermaid
graph TD
    Program["IR::P4Program"]
    EvalPass["EvaluatorPass<br/>frontends/p4/evaluator/evaluator.h"]

    FindMain["Find main declaration"]
    InstantiatePkg["Instantiate package"]
    SubstituteParams["Substitute constructor params"]
    ExtractBlocks["Extract parsers & controls"]

    ToplevelBlock["IR::ToplevelBlock"]

    Program --> EvalPass
    EvalPass --> FindMain --> InstantiatePkg --> SubstituteParams --> ExtractBlocks --> ToplevelBlock
```

This pass marks the semantic transition from frontend to midend and backend.

Sources: frontends/p4/evaluator/evaluator.h, frontends/p4/frontend.cpp:274

### IR::ToplevelBlock

`IR::ToplevelBlock` provides structured access to the instantiated program’s elements:

- `getMain()`: Returns the main package instance (`IR::PackageBlock`).
- `getParsers()`: Mapping from parser names to `IR::ParserBlock`.
- `getControls()`: Mapping from control names to `IR::ControlBlock`.

All components have their type-checked and instantiated IR ready for code generation or further transformations.

```mermaid
graph LR
    ToplevelBlock["IR::ToplevelBlock"]
    MainPkg["main: IR::PackageBlock"]
    Parsers["parsers: Map<cstring, IR::ParserBlock>"]
    Controls["controls: Map<cstring, IR::ControlBlock>"]

    ToplevelBlock --> MainPkg
    ToplevelBlock --> Parsers
    ToplevelBlock --> Controls
```

Sources: frontends/p4/evaluator/evaluator.h, backends/p4test/midend.cpp:145-175

## Backend-Specific Pipelines and Midend Integration

Different backends define their own midend pipelines that consume the elaborated frontend output. However, they share many common midend passes, including:

- Type elimination (`EliminateNewtype`, `EliminateSerEnums`, `ConvertEnums`)
- Structure flattening (`FlattenHeaders`, `CopyStructures`)
- Expression simplification (`ExpandEmit`, `SimplifySelectCases`)
- Control flow optimization (`SimplifyControlFlow`, `TableHit`, `EliminateSwitch`)
- Parser loop unrolling (`ParsersUnroll`) for explicit control flow (see [midend/parserUnroll.cpp])

Midend passes typically finalize the program into a simpler and backend-targeted IR.

Sources: backends/p4test/midend.cpp, backends/bmv2/simple_switch/midend.cpp, backends/ebpf/midend.cpp, midend/parserUnroll.cpp

## Summary

The frontend pipeline is a comprehensive sequence of passes orchestrated primarily in `frontends/p4/frontend.cpp`. It transforms the parsed P4 program by:

- Parsing and validating annotations and syntax.
- Performing rigorous bidirectional type inference including handling generics and default parameters.
- Iteratively specializing generic types and functions.
- Applying optimization passes such as constant folding, strength reduction, control flow simplification, and dead code elimination.
- Inlining parsers, controls, actions, and functions when optimizing.
- Evaluating the program into a `ToplevelBlock` using `EvaluatorPass`.
- Producing a final elaborated IR suited for backend compilation.

This pipeline is the critical bridge from high-level P4 source to architectural IR and enables modular backend implementations.

---

## References

- Primary frontend pipeline driver: [frontends/p4/frontend.cpp:180-337]()
- Frontend pass management: [frontends/p4/frontend.cpp:193-275]()
- EvaluatorPass and ToplevelBlock: [frontends/p4/evaluator/evaluator.h](), [frontends/p4/frontend.cpp:274]()
- Midend standard passes example: [backends/p4test/midend.cpp:82-163]()
- Inlining sequence: [frontends/p4/frontend.cpp:276-310]()
- Debug hooks and pass dumping: [frontends/common/parser_options.cpp:459-501]()
- `TypeMap` and `ReferenceMap`: [frontends/p4/typeMap.h](), [frontends/common/resolveReferences/referenceMap.h]()

---

**Pipeline Pass Flow Diagram**

```mermaid
flowchart TD
    PI[Parsed P4Program]
    PA[ParseAnnotationBodies]
    PP[PrettyPrint]
    VP[ValidateParsedProgram]
    CB[CreateBuiltins]
    CF1[ConstantFolding (pre-type)]
    TI[TypeInference & Binding]
    PL[PassRepeated SpecializeGenericTypes & Functions]
    CM[CheckCoreMethods & StaticAssert]
    CF2[ConstantFolding (post-type)]
    SR[StrengthReduction]
    RE[Reassociation]
    UC[UselessCasts]
    SC[SimplifyControlFlow]
    RP[RemoveParserIfs]
    SP[SimplifyParsers]
    SO[SideEffectOrdering]
    UN[UniqueNames]
    MD[MoveDeclarations]
    AD[SwitchAddDefault]
    SS[SimplifySwitch]
    SA[SpecializeAll]
    RPc[RemoveParserControlFlow]
    RR[RemoveReturns]
    RD[RemoveDontcareArgs]
    MC[MoveConstructors]
    RRp[RemoveRedundantParsers]
    CTM[ClearTypeMap]
    EP[EvaluatorPass]
    IN[Inlining Passes (if optimize)]
    FH[SetHeaders]
    CC[CheckConstants]
    SD[SimplifyDefUse]
    RU[RemoveUnusedDeclarations]
    HN[HierarchicalNames]
    CS[CheckShadowing]
    FE[FrontEndLast]

    PI --> PA --> PP --> VP --> CB
    CB --> CF1 --> TI --> PL --> CM
    CM --> CF2 --> SR --> RE --> UC --> SC --> RP --> SP --> SO --> UN --> MD --> AD --> SS
    SS --> SA --> RPc --> RR --> RD --> MC --> RRp --> CTM --> EP
    EP --> IN
    IN --> FH --> CC --> SD --> RU --> HN --> CS --> FE
```

---

**Conceptual to Code Entity Mapping (Frontend Pipeline)**

```mermaid
graph TD
    src[P4 Source File]
    frontend[FrontEnd Class<br/>frontends/p4/frontend.cpp]
    passMgr[PassManager]
    typeMap[TypeMap Instance<br/>frontends/p4/typeMap.h]
    refMap[ReferenceMap Instance<br/>common/resolveReferences/referenceMap.h]
    evaluator[EvaluatorPass<br/>frontends/p4/evaluator/evaluator.h]
    toplevel[IR::ToplevelBlock<br/>Program representation]

    src --> frontend
    frontend --> passMgr
    passMgr --> typeMap
    passMgr --> refMap
    passMgr --> evaluator
    evaluator --> toplevel
```

---

**EvaluatorPass and ToplevelBlock Access Pattern**

```mermaid
graph TD
    evaluatorPass[EvaluatorPass Class]
    mainPkg[main: IR::PackageBlock]
    parsers[parsers: Map<cstring, IR::ParserBlock>]
    controls[controls: Map<cstring, IR::ControlBlock>]

    evaluatorPass --> mainPkg
    evaluatorPass --> parsers
    evaluatorPass --> controls
```

---

This detailed description and diagrams together provide a comprehensive view of the frontend pipeline’s role, structure, and implementation in P4C.

---

# Page: Backends

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/dpdk/DPDK_context_schema.json](backends/dpdk/DPDK_context_schema.json)
- [backends/dpdk/DpdkXfail.cmake](backends/dpdk/DpdkXfail.cmake)
- [backends/dpdk/backend.cpp](backends/dpdk/backend.cpp)
- [backends/dpdk/backend.h](backends/dpdk/backend.h)
- [backends/dpdk/constants.h](backends/dpdk/constants.h)
- [backends/dpdk/control-plane/bfruntime_arch_handler.h](backends/dpdk/control-plane/bfruntime_arch_handler.h)
- [backends/dpdk/dbprint-dpdk.cpp](backends/dpdk/dbprint-dpdk.cpp)
- [backends/dpdk/dpdk.def](backends/dpdk/dpdk.def)
- [backends/dpdk/dpdkArch.cpp](backends/dpdk/dpdkArch.cpp)
- [backends/dpdk/dpdkArch.h](backends/dpdk/dpdkArch.h)
- [backends/dpdk/dpdkCheckExternInvocation.h](backends/dpdk/dpdkCheckExternInvocation.h)
- [backends/dpdk/dpdkContext.cpp](backends/dpdk/dpdkContext.cpp)
- [backends/dpdk/dpdkContext.h](backends/dpdk/dpdkContext.h)
- [backends/dpdk/dpdkHelpers.cpp](backends/dpdk/dpdkHelpers.cpp)
- [backends/dpdk/dpdkHelpers.h](backends/dpdk/dpdkHelpers.h)
- [backends/dpdk/dpdkProgram.cpp](backends/dpdk/dpdkProgram.cpp)
- [backends/dpdk/dpdkProgram.h](backends/dpdk/dpdkProgram.h)
- [backends/dpdk/dpdkProgramStructure.h](backends/dpdk/dpdkProgramStructure.h)
- [backends/dpdk/main.cpp](backends/dpdk/main.cpp)
- [backends/dpdk/midend.h](backends/dpdk/midend.h)
- [backends/dpdk/options.h](backends/dpdk/options.h)
- [backends/dpdk/spec.cpp](backends/dpdk/spec.cpp)
- [backends/dpdk/version.h.cmake](backends/dpdk/version.h.cmake)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/codeGen.cpp](backends/ebpf/codeGen.cpp)
- [backends/ebpf/codeGen.h](backends/ebpf/codeGen.h)
- [backends/ebpf/ebpfBackend.cpp](backends/ebpf/ebpfBackend.cpp)
- [backends/ebpf/ebpfControl.cpp](backends/ebpf/ebpfControl.cpp)
- [backends/ebpf/ebpfControl.h](backends/ebpf/ebpfControl.h)
- [backends/ebpf/ebpfDeparser.cpp](backends/ebpf/ebpfDeparser.cpp)
- [backends/ebpf/ebpfDeparser.h](backends/ebpf/ebpfDeparser.h)
- [backends/ebpf/ebpfObject.h](backends/ebpf/ebpfObject.h)
- [backends/ebpf/ebpfParser.cpp](backends/ebpf/ebpfParser.cpp)
- [backends/ebpf/ebpfParser.h](backends/ebpf/ebpfParser.h)
- [backends/ebpf/ebpfProgram.cpp](backends/ebpf/ebpfProgram.cpp)
- [backends/ebpf/ebpfProgram.h](backends/ebpf/ebpfProgram.h)
- [backends/ebpf/ebpfTable.cpp](backends/ebpf/ebpfTable.cpp)
- [backends/ebpf/ebpfTable.h](backends/ebpf/ebpfTable.h)
- [backends/ebpf/ebpfType.cpp](backends/ebpf/ebpfType.cpp)
- [backends/ebpf/ebpfType.h](backends/ebpf/ebpfType.h)
- [backends/ebpf/psa/ebpfPsaDeparser.cpp](backends/ebpf/psa/ebpfPsaDeparser.cpp)
- [backends/ebpf/psa/ebpfPsaDeparser.h](backends/ebpf/psa/ebpfPsaDeparser.h)
- [backends/ebpf/psa/ebpfPsaGen.h](backends/ebpf/psa/ebpfPsaGen.h)
- [backends/ebpf/psa/ebpfPsaParser.cpp](backends/ebpf/psa/ebpfPsaParser.cpp)
- [backends/ebpf/psa/ebpfPsaParser.h](backends/ebpf/psa/ebpfPsaParser.h)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.cpp](backends/ebpf/psa/externs/ebpfPsaChecksum.cpp)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.h](backends/ebpf/psa/externs/ebpfPsaChecksum.h)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/target.cpp](backends/ebpf/target.cpp)
- [backends/ebpf/target.h](backends/ebpf/target.h)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/ebpf/tests/p4testdata/conditional-emit.p4](backends/ebpf/tests/p4testdata/conditional-emit.p4)
- [backends/ebpf/tests/p4testdata/hash-wide-field.p4](backends/ebpf/tests/p4testdata/hash-wide-field.p4)
- [backends/ebpf/tests/p4testdata/internet-checksum.p4](backends/ebpf/tests/p4testdata/internet-checksum.p4)
- [backends/ebpf/tests/p4testdata/verify.p4](backends/ebpf/tests/p4testdata/verify.p4)
- [backends/ebpf/tests/ptf/checksum.py](backends/ebpf/tests/ptf/checksum.py)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples/verify_ebpf.p4](testdata/p4_16_samples/verify_ebpf.p4)
- [testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec](testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-template.p4.spec](testdata/p4_16_samples_outputs/pna-example-template.p4.spec)
- [testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec](testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec)
- [testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec](testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec)
- [tools/testutils.py](tools/testutils.py)

</details>





## Introduction

Backends in the P4C compiler translate the Intermediate Representation (IR) produced by the frontend and midend into target-specific code or configuration artifacts. Each backend implementation focuses on a distinct execution environment or hardware target, enabling modular and extensible support for multiple platforms.

The backends consume an `IR::ToplevelBlock`—a fully elaborated and typed representation of the P4 program's instantiated architecture. They then convert this abstract, architecture-neutral form into native target artifacts such as JSON files, eBPF C code, DPDK assembly specifications, or eBPF programs integrated with Linux traffic control utilities.

## Backend Architecture

The basic flow from the P4 compiler IR to backend executables and their outputs is illustrated below:

```mermaid
flowchart TD
    TLB["IR::ToplevelBlock"] --> p4c-bm2-ss["p4c-bm2-ss<br/>(v1model)"]
    TLB --> p4c-bm2-psa["p4c-bm2-psa<br/>(PSA)"]
    TLB --> p4c-bm2-pna["p4c-bm2-pna<br/>(PNA)"]
    TLB --> p4c-ebpf["p4c-ebpf<br/>(kernel/BCC/test)"]
    TLB --> p4c-dpdk["p4c-dpdk<br/>(PNA/PSA)"]
    TLB --> p4c-pna-p4tc["p4c-pna-p4tc<br/>(Linux TC)"]
    TLB --> p4test["p4test"]
    TLB --> p4c-graphs["p4c-graphs"]
    
    p4c-bm2-ss --> BMV2JSON["BMv2 JSON<br/>+ P4Runtime P4Info"]
    p4c-bm2-psa --> BMV2JSON
    p4c-bm2-pna --> BMV2JSON
    p4c-ebpf --> EBPFC["eBPF C Code<br/>+ Headers"]
    p4c-dpdk --> DPDKSpec[".spec File<br/>+ context.json"]
    p4c-pna-p4tc --> TCEBPF["TC eBPF<br/>+ Templates"]
    p4test --> IR["Validated IR"]
    p4c-graphs --> DOT["Graphviz DOT"]
```

This diagram maps compiler artifacts:
- **IR::ToplevelBlock** is the central input from the frontend/midend phases.
- Backend executables consume it and emit artifact files.
- These artifacts are consumed by target runtime systems or further tools.

Sources: [backends/bmv2/CMakeLists.txt:96-110](), [backends/ebpf/CMakeLists.txt:116-118](), [backends/dpdk/backend.cpp:39-116](), [backends/p4test/CMakeLists.txt:21-37]()

## Backend Components

The main backend implementations, their primary executables, and key components are summarized in the table below:

| Backend | Executable | Backend Class | Main Output | Test Driver |
|---------|------------|---------------|-------------|-------------|
| BMv2 (Behavioral Model v2) | `p4c-bm2-ss`, `p4c-bm2-psa`, `p4c-bm2-pna` | `BMV2::Backend` | JSON configuration for BMv2 | `run-bmv2-test.py` |
| eBPF (Linux eBPF) | `p4c-ebpf` | `EBPF::EBPFBackend` | eBPF C code and headers | `run-ebpf-test.py` |
| DPDK (Intel Data Plane Development Kit) | `p4c-dpdk` | `DPDK::DpdkBackend` | `.spec` assembly file + context JSON | `run-dpdk-test.py` |
| P4TC (Linux Traffic Control) | `p4c-pna-p4tc` | `P4TC::P4TCBackend` | eBPF for TC + iproute2 integration | `run-p4tc-test.py` |
| p4test (Validation & Testing) | `p4test` | `p4test` backend | Validated IR output | `run-p4-sample.py` |
| Graphs | `p4c-graphs` | Visualization backend | Graphviz DOT files | - |

All backends reside in `backends/` subdirectories specialized by target platform, and share common core utilities in `backends/common/`.

Sources: [backends/bmv2/CMakeLists.txt:16-89](), [backends/ebpf/CMakeLists.txt:43-119](), [backends/dpdk/backend.cpp:39-116](), [backends/p4test/CMakeLists.txt:11-46]()

---

## BMv2 Backend (#5.1)

The BMv2 backend generates JSON configuration files for the Behavioral Model version 2 (BMv2) software switch simulator. It supports three P4 architectures:

- **v1model** (simple_switch)
- **PSA** (psa_switch)
- **PNA** (pna_nic)

Each architecture variant is a separate executable (`p4c-bm2-ss`, `p4c-bm2-psa`, `p4c-bm2-pna`) but shares core JSON generation code.

### BMv2 Backend Pipeline

```mermaid
flowchart TB
    subgraph "BMv2 Backend Pipeline"
        TLB["IR::ToplevelBlock"] --> Backend["BMV2::Backend"]
        Backend --> JsonObjects["JsonObjects"]
        
        JsonObjects --> Headers["headers<br/>(JsonObjects::create_headers)"]
        JsonObjects --> Parsers["parsers<br/>(JsonObjects::create_parser)"]
        JsonObjects --> Deparsers["deparsers<br/>(JsonObjects::create_deparser)"]
        JsonObjects --> Actions["actions<br/>(JsonObjects::create_actions)"]
        JsonObjects --> Pipelines["pipelines<br/>(JsonObjects::create_pipelines)"]
        JsonObjects --> Tables["tables<br/>(ConvertTables)"]
        
        Headers --> JSON["BMv2 JSON"]
        Parsers --> JSON
        Deparsers --> JSON
        Actions --> JSON
        Pipelines --> JSON
        Tables --> JSON
    end
    
    subgraph "Testing"
        JSON --> RunBMV2["RunBMV2"]
        STF["STF File"] --> Bmv2StfParser["Bmv2StfParser"]
        Bmv2StfParser --> RunBMV2
        RunBMV2 --> simple_switch["simple_switch<br/>(BMv2 simulator)"]
        simple_switch --> PCAP["PCAP Output"]
    end
```

- The `JsonObjects` module builds JSON representations of headers, parsers, tables, actions, and pipelines conforming to BMv2 specification.
- Testing uses STF (Simple Test Format) files processed by `Bmv2StfParser` and executed against the `simple_switch` executable.

### Architecture Variants

- The **v1model** backend targets the original BMv2 architecture with standard_metadata and basic ingress/egress pipelines.
- The **PSA** variant supports the PSA architecture with corresponding metadata and externs.
- The **PNA** variant targets the PNA NIC architecture with specialized program structures.

### Testing

BMv2 tests use STF-based tests run by `run-bmv2-test.py`, integrating the BMv2 behavioral model simulator and verifying packet input/output.

Sources: [backends/bmv2/CMakeLists.txt:16-110](), [backends/bmv2/common/JsonObjects.cpp:50-100](), [backends/bmv2/bmv2stf.py:1-926](), [backends/bmv2/run-bmv2-test.py:1-220]()

For details, see [BMv2 Backend](#5.1).

---

## DPDK Backend (#5.3)

The DPDK backend generates a specialized assembly (`.spec`) file and runtime context JSON for Intel DPDK-based targets, primarily supporting PSA and PNA architectures.

### Compilation and Transformation Pipeline

```mermaid
flowchart TB
    subgraph "DPDK Backend Passes"
        TLB["IR::ToplevelBlock"] --> ParseDpdkArch["ParseDpdkArchitecture"]
        ParseDpdkArch --> DpdkProgramStructure["DpdkProgramStructure"]
        
        DpdkProgramStructure --> ConvertToDpdkArch["ConvertToDpdkArch"]
        ConvertToDpdkArch --> ByteAlignment["ByteAlignment"]
        ByteAlignment --> StatementUnroll["StatementUnroll"]
        StatementUnroll --> ConvertToDpdkProgram["ConvertToDpdkProgram"]
        
        ConvertToDpdkProgram --> DpdkAsmProgram["IR::DpdkAsmProgram"]
    end
    
    subgraph "Output Generation"
        DpdkAsmProgram --> toSpec["toSpec()"]
        DpdkAsmProgram --> DpdkContextGenerator["DpdkContextGenerator"]
        
        toSpec --> SpecFile[".spec File"]
        DpdkContextGenerator --> ContextJSON["context.json"]
    end
    
    subgraph "Assembly Optimization"
        DpdkAsmProgram --> ThreadJumps["ThreadJumps"]
        ThreadJumps --> RemoveRedundantLabel["RemoveRedundantLabel"]
        RemoveRedundantLabel --> RemoveLabelAfterLabel["RemoveLabelAfterLabel"]
        RemoveLabelAfterLabel --> OptimizedSpec["Optimized .spec"]
    end
```

- **ConvertToDpdkArch** rewrites PSA control and parser signatures to a simplified form expected by the DPDK backend.
- The **ByteAlignment** pass merges and aligns header fields to 8-bit boundaries for DPDK hardware constraints.
- **StatementUnroll** flattens complex expressions and statements suitable for the DPDK assembly model.
- **ConvertToDpdkProgram** collects all parts into an `IR::DpdkAsmProgram` IR node representing the assembly program.

### Statement and Expression Translation

The backend includes `ConvertStatementToDpdk` which converts P4 IR statements into DPDK-specific instructions, including jumps, moves, and arithmetic.

### Assembly Optimizations

Optimization passes clean up jump chains, eliminate redundant labels, and shorten token names to conform to DPDK identifier limits.

### Outputs

- `.spec` assembly file representing the data plane program in the DPDK runtime's assembly language.
- `context.json` file describing match-action tables and control plane metadata.

Sources: [backends/dpdk/backend.cpp:39-116](), [backends/dpdk/dpdkArch.cpp:36-571](), [backends/dpdk/dpdkProgram.cpp:30-246](), [backends/dpdk/dpdkContext.cpp:35-334](), [backends/dpdk/spec.cpp:27-68]()

For details, see [DPDK Backend](#5.3).

---

## eBPF Backend (#5.2)

The eBPF backend produces C code compiled to eBPF bytecode for packet processing in the Linux kernel environment, supporting multiple runtimes (kernel, BCC, and test). 

### eBPF Backend Overview

```mermaid
flowchart TB
    subgraph "eBPF Backend"
        TLB["IR::ToplevelBlock"] --> Target["EBPFTarget<br/>(kernel/bcc/test)"]
        Target --> EBPFProgram["EBPFProgram"]
        
        EBPFProgram --> EBPFParser["EBPFParser"]
        EBPFProgram --> EBPFControl["EBPFControl"]
        EBPFProgram --> EBPFDeparser["EBPFDeparser"]
        
        EBPFControl --> EBPFTable["EBPFTable"]
        EBPFTable --> EBPFHashTable["EBPFHashTable"]
        EBPFTable --> EBPFArrayTable["EBPFArrayTable"]
        EBPFTable --> EBPFLPMTable["EBPFLPMTable"]
        
        EBPFProgram --> CodeGen["CodeGenInspector"]
        CodeGen --> CCode["C Code<br/>.c and .h files"]
    end
    
    subgraph "Compilation & Testing"
        CCode --> LLVM["clang/llc"]
        LLVM --> BPF["BPF Bytecode<br/>.o file"]
        BPF --> TestTarget["Test Target"]
        TestTarget --> KernelTarget["KernelTarget<br/>(Linux namespace)"]
        TestTarget --> BCCTarget["BCCTarget<br/>(BCC framework)"]
        TestTarget --> TestTarget2["TestTarget<br/>(userspace)"]
    end
```

- Different target classes manage runtime specifics:
  - **KernelTarget** attaches eBPF code to TC/XDP in Linux.
  - **BCCTarget** integrates with BCC APIs.
  - **TestTarget** runs userspace simulation.
  
### Program Structure

- `EBPFProgram` composes parser, control, deparser, and tables.
- `EBPFParser` and `EBPFDeparser` convert parse and emit logic into C.
- `EBPFControl` maps P4 tables to BPF maps and translates actions.
- Table types correspond to BPF map types: hash, LPM trie, array.

### Code Generation

- The backend uses a `CodeGenInspector` class to turn P4 IR constructs into C code, including:
  - P4 expressions and statements translated into C.
  - Table apply operations mapped to BPF map lookups.
  - Extern operations translated to BPF helper calls.

### Testing Infrastructure

- Uses `run-ebpf-test.py` to run tests across kernel, BCC, and test runtimes.
- Supports isolation via Linux network namespaces and veth pairs.
- Uses `tcpdump` for output capture and verification.

Sources: [backends/ebpf/ebpfBackend.cpp:58-89](), [backends/ebpf/ebpfProgram.cpp:32-84](), [backends/ebpf/ebpfTable.cpp:26-83](), [backends/ebpf/run-ebpf-test.py:1-60](), [backends/ebpf/targets/ebpfenv.py:1-120]()

For details, see [eBPF Backend](#5.2).

---

## P4TC Backend (#5.4)

The P4TC backend targets the Linux Traffic Control (TC) subsystem by generating eBPF programs integrated via iproute2 tools with P4 extensions.

### Backend Processing Flow

```mermaid
flowchart TB
    subgraph "P4TC Backend"
        TLB["IR::ToplevelBlock"] --> P4TCBackend["P4TC::P4TCBackend"]
        P4TCBackend --> ConvertToBackendIR["ConvertToBackendIR"]
        ConvertToBackendIR --> IntrospectionGenerator["IntrospectionGenerator"]
        IntrospectionGenerator --> TCCode["TC eBPF C Code<br/>+ Templates"]
    end
    
    subgraph "Control Plane Integration"
        TCCode --> p4tc["iproute2-p4tc"]
        p4tc --> Pipeline["TC P4 Pipeline"]
        Pipeline --> Kernel["Linux Kernel TC"]
    end
    
    subgraph "Testing"
        TCCode --> Virtme["Virtme VM"]
        Virtme --> CustomKernel["Custom Kernel<br/>with P4TC support"]
        CustomKernel --> TCTest["TC Test Environment"]
    end
```

- Generates eBPF C code and metadata to enable P4 processing in the Linux kernel TC subsystem.
- Integrates with customized iproute2 utilities (`iproute2-p4tc`).
- Testing environment relies on Virtme VMs with patched kernels supporting P4TC features.

Sources: (Main code in `backends/p4tc/`, see child page)

For details, see [P4TC Backend](#5.4).

---

## P4Test Backend

The p4test backend provides a testing framework focusing on frontend and midend validation. It does not produce target-specific code but validates IR correctness and optionally produces pretty-printed IR.

- Executable: `p4test`
- Validates frontend parsing, semantic checks, and IR transformations.
- Supports idempotency tests by recompiling outputs.
- Integrates P4Runtime generation for testing P4Info artifacts.
- Test driver: `run-p4-sample.py`

Sources: [backends/p4test/CMakeLists.txt:11-46](), [backends/p4test/run-p4-sample.py:1-467]()

For details, see child pages related to testing (#5.6).

---

## Graphs Backend

The graphs backend generates Graphviz DOT files to visualize P4 program components such as parsers, controls, and tables.

- Executable: `p4c-graphs`
- Produces graphs useful for debugging and understanding program control and data flow.

Sources: [backends/graphs/CMakeLists.txt:1-73]()

---

## Backend Common Infrastructure

Common utilities shared by backends are located under `backends/common/` and provide building blocks such as:

- Backend base classes and interfaces (`backend.h`).
- Architecture parsing utilities (`programStructure.h`).
- Backend options and expression handling (`options.h`, `expression.h`).
- P4Runtime generation support for backends (`control-plane/p4RuntimeSerializer.h`).

This code is reused across backend implementations to reduce duplication.

---

## Backend Testing Framework (#5.6)

A robust testing infrastructure supports backend validation through a combination of:

- **Test Format:** STF (Simple Test Format) files define input packets, expected outputs, and control plane operations.
- **Test Drivers:** Specialized Python scripts (`run-bmv2-test.py`, `run-ebpf-test.py`, `run-dpdk-test.py`, `run-p4-sample.py`) automate compilation and runtime test execution.
- **Execution Environment:**
  - BMv2: Executes `simple_switch` behavioral simulator.
  - eBPF: Uses Linux namespaces and veth pairs to isolate tests.
  - DPDK: Runs tests against the DPDK runtime environment.
  
- **CTest Integration:** Tests are registered in CMake for parallel execution with timeouts and expected failure support.

Example test registration macros and details are implemented in `cmake/P4CUtils.cmake`.

### Diagram of Backend Testing Flow

```mermaid
flowchart LR
    STF["STF Test File"] --> DriverScript["run-*-test.py"]
    
    subgraph BMv2_Test["BMv2 Testing"]
        DriverScript --> SimpleSwitch["simple_switch Simulator"]
        SimpleSwitch --> PCAP["Packet Capture (PCAP)"]
    end
    
    subgraph eBPF_Test["eBPF Testing"]
        DriverScript --> LinuxNS["Linux Network Namespace"]
        LinuxNS --> TCOrBCC["TC / BCC Target"]
        TCOrBCC --> PacketVerification["Packet Capture & Verification"]
    end
    
    subgraph DPDK_Test["DPDK Testing"]
        DriverScript --> DpdkRuntime["DPDK Runtime"]
        DpdkRuntime --> PacketVerification
    end
    
    DriverScript --> ResultsVerification["Expected Outputs Comparison"]
    ResultsVerification --> CTest["CTest Framework"]
```

Sources: [cmake/P4CUtils.cmake:140-278](), [tools/testutils.py:1-400](), [backends/bmv2/bmv2stf.py:1-926](), [backends/ebpf/targets/ebpfenv.py:1-120]()

---

## Summary

The P4C compiler’s backend system provides a flexible architecture to target diverse platforms ranging from software switches (BMv2), kernel-based packet processing (eBPF), optimized hardware targets (DPDK), to Linux kernel traffic control (P4TC). Backend implementations share a common interface but realize target-specific transformations, code generation, and testing.

This structure enables users and developers to extend P4C with new backends and maintain consistency across diverse compilation targets.

For detailed technical information on individual backends and testing, refer to the respective child pages:

- [BMv2 Backend](#5.1)
- [eBPF Backend](#5.2)
- [DPDK Backend](#5.3)
- [P4TC Backend](#5.4)
- [Tofino Backend](#5.5)
- [Backend Testing Framework](#5.6)

---

# Page: BMv2 Backend

# BMv2 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/common/JsonObjects.cpp](backends/bmv2/common/JsonObjects.cpp)
- [backends/bmv2/common/JsonObjects.h](backends/bmv2/common/JsonObjects.h)
- [backends/bmv2/common/deparser.cpp](backends/bmv2/common/deparser.cpp)
- [backends/bmv2/common/deparser.h](backends/bmv2/common/deparser.h)
- [backends/bmv2/common/expression.cpp](backends/bmv2/common/expression.cpp)
- [backends/bmv2/common/expression.h](backends/bmv2/common/expression.h)
- [backends/bmv2/common/extern.cpp](backends/bmv2/common/extern.cpp)
- [backends/bmv2/common/extern.h](backends/bmv2/common/extern.h)
- [backends/bmv2/common/globals.cpp](backends/bmv2/common/globals.cpp)
- [backends/bmv2/common/helpers.cpp](backends/bmv2/common/helpers.cpp)
- [backends/bmv2/common/helpers.h](backends/bmv2/common/helpers.h)
- [backends/bmv2/common/parser.cpp](backends/bmv2/common/parser.cpp)
- [backends/bmv2/common/parser.h](backends/bmv2/common/parser.h)
- [backends/bmv2/common/sharedActionSelectorCheck.h](backends/bmv2/common/sharedActionSelectorCheck.h)
- [backends/bmv2/pna_nic/pnaNic.cpp](backends/bmv2/pna_nic/pnaNic.cpp)
- [backends/bmv2/portable_common/portable.cpp](backends/bmv2/portable_common/portable.cpp)
- [backends/bmv2/psa_switch/psaSwitch.cpp](backends/bmv2/psa_switch/psaSwitch.cpp)
- [backends/bmv2/psa_switch/psaSwitch.h](backends/bmv2/psa_switch/psaSwitch.h)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/bmv2/simple_switch/simpleSwitch.cpp](backends/bmv2/simple_switch/simpleSwitch.cpp)
- [backends/bmv2/simple_switch/simpleSwitch.h](backends/bmv2/simple_switch/simpleSwitch.h)
- [backends/dpdk/control-plane/bfruntime_ext.cpp](backends/dpdk/control-plane/bfruntime_ext.cpp)
- [backends/dpdk/control-plane/bfruntime_ext.h](backends/dpdk/control-plane/bfruntime_ext.h)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [cmake/GoogleTest.cmake](cmake/GoogleTest.cmake)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [control-plane/bfruntime.cpp](control-plane/bfruntime.cpp)
- [control-plane/bfruntime.h](control-plane/bfruntime.h)
- [frontends/p4/defaultArguments.cpp](frontends/p4/defaultArguments.cpp)
- [frontends/p4/typeChecking/bindVariables.cpp](frontends/p4/typeChecking/bindVariables.cpp)
- [lib/json.cpp](lib/json.cpp)
- [lib/json.h](lib/json.h)
- [p4include/v1model.p4](p4include/v1model.p4)
- [test/gtest/json_test.cpp](test/gtest/json_test.cpp)
- [testdata/p4_16_errors/select-struct.p4](testdata/p4_16_errors/select-struct.p4)
- [testdata/p4_16_errors/select-varbits.p4](testdata/p4_16_errors/select-varbits.p4)
- [testdata/p4_16_errors_outputs/issue584.p4-stderr](testdata/p4_16_errors_outputs/issue584.p4-stderr)
- [testdata/p4_16_errors_outputs/issue764.p4-stderr](testdata/p4_16_errors_outputs/issue764.p4-stderr)
- [testdata/p4_16_errors_outputs/select-struct.p4](testdata/p4_16_errors_outputs/select-struct.p4)
- [testdata/p4_16_errors_outputs/select-varbits.p4](testdata/p4_16_errors_outputs/select-varbits.p4)
- [testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err-1.p4.bfrt.json](testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err-1.p4.bfrt.json)
- [testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err.p4.bfrt.json](testdata/p4_16_pna_errors_outputs/pna-example-tcp-connection-tracking-err.p4.bfrt.json)
- [testdata/p4_16_samples/issue1325-bmv2.p4](testdata/p4_16_samples/issue1325-bmv2.p4)
- [testdata/p4_16_samples/issue2599.p4](testdata/p4_16_samples/issue2599.p4)
- [testdata/p4_16_samples/psa-metadata-bmv2.p4](testdata/p4_16_samples/psa-metadata-bmv2.p4)
- [testdata/p4_16_samples/psa-metadata-bmv2.stf](testdata/p4_16_samples/psa-metadata-bmv2.stf)
- [testdata/p4_16_samples/select-struct.p4](testdata/p4_16_samples/select-struct.p4)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples_outputs/drop-bmv2-midend.p4](testdata/p4_16_samples_outputs/drop-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/issue1325-bmv2-first.p4](testdata/p4_16_samples_outputs/issue1325-bmv2-first.p4)
- [testdata/p4_16_samples_outputs/issue1325-bmv2-frontend.p4](testdata/p4_16_samples_outputs/issue1325-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/issue1325-bmv2-midend.p4](testdata/p4_16_samples_outputs/issue1325-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/issue1325-bmv2.p4](testdata/p4_16_samples_outputs/issue1325-bmv2.p4)
- [testdata/p4_16_samples_outputs/issue2599-first.p4](testdata/p4_16_samples_outputs/issue2599-first.p4)
- [testdata/p4_16_samples_outputs/issue2599-frontend.p4](testdata/p4_16_samples_outputs/issue2599-frontend.p4)
- [testdata/p4_16_samples_outputs/issue2599-midend.p4](testdata/p4_16_samples_outputs/issue2599-midend.p4)
- [testdata/p4_16_samples_outputs/issue2599.p4](testdata/p4_16_samples_outputs/issue2599.p4)
- [testdata/p4_16_samples_outputs/issue2599.p4-stderr](testdata/p4_16_samples_outputs/issue2599.p4-stderr)
- [testdata/p4_16_samples_outputs/issue841.p4-stderr](testdata/p4_16_samples_outputs/issue841.p4-stderr)
- [testdata/p4_16_samples_outputs/pna-example-dpdk-optional.p4.bfrt.json](testdata/p4_16_samples_outputs/pna-example-dpdk-optional.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.bfrt.json](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-dpdk-table-entries-exact-ternary.p4.bfrt.json](testdata/p4_16_samples_outputs/psa-dpdk-table-entries-exact-ternary.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-dpdk-table-key-isValid4.p4.bfrt.json](testdata/p4_16_samples_outputs/psa-dpdk-table-key-isValid4.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2-first.p4](testdata/p4_16_samples_outputs/psa-metadata-bmv2-first.p4)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2-frontend.p4](testdata/p4_16_samples_outputs/psa-metadata-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2-midend.p4](testdata/p4_16_samples_outputs/psa-metadata-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4](testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4-error](testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4-error)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4-stderr](testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4-stderr)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4.bfrt.json](testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4.bfrt.json)
- [testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4.entries.txtpb](testdata/p4_16_samples_outputs/psa-metadata-bmv2.p4.entries.txtpb)
- [testdata/p4_16_samples_outputs/select-struct-first.p4](testdata/p4_16_samples_outputs/select-struct-first.p4)
- [testdata/p4_16_samples_outputs/select-struct-frontend.p4](testdata/p4_16_samples_outputs/select-struct-frontend.p4)
- [testdata/p4_16_samples_outputs/select-struct-midend.p4](testdata/p4_16_samples_outputs/select-struct-midend.p4)
- [testdata/p4_16_samples_outputs/select-struct.p4](testdata/p4_16_samples_outputs/select-struct.p4)
- [tools/testutils.py](tools/testutils.py)

</details>



The BMv2 Backend is a component of the P4C compiler responsible for generating code that targets the Behavioral Model version 2 (BMv2) software switch. BMv2 is a reference implementation of the P4 programming language that allows developers to test and simulate P4 programs without specialized hardware. This document describes the architecture, components, and workflow of the P4C BMv2 backend.

For information about other backends like eBPF, see [eBPF Backend](#5.2), or for DPDK, see [DPDK Backend](#5.3).

## Architecture Overview

The BMv2 backend transforms the P4 compiler's intermediate representation (IR) into a JSON configuration file that can be loaded by the BMv2 software switch. The backend supports three main target architectures:

1.  **Simple Switch (v1model)** - The traditional BMv2 target implementing the v1model architecture [p4include/v1model.p4:17-114]().
2.  **PSA Switch** - Implements the Portable Switch Architecture [backends/bmv2/psa_switch/psaSwitch.cpp:66-135]().
3.  **PNA NIC** - Implements the Portable NIC Architecture [backends/bmv2/CMakeLists.txt:44-54]().

Title: BMv2 Compiler Flow
```mermaid
flowchart TB
    subgraph "P4C Compiler"
        IR["Intermediate Representation"]
        MidEnd["BMv2 Mid-End Transforms"]
        Backend["BMv2 Backend Components"]
    end
    
    subgraph "Target Executables"
        SimpleSwitch["p4c-bm2-ss (Simple Switch)"]
        PSASwitch["p4c-bm2-psa (PSA)"]
        PNANic["p4c-bm2-pna (PNA)"]
    end
    
    subgraph "Output"
        JSON["BMv2 JSON Configuration"]
    end
    
    subgraph "Runtime"
        BMv2["BMv2 Software Switch"]
        ControlPlane["Control Plane Commands"]
    end
    
    IR --> MidEnd
    MidEnd --> Backend
    Backend --> SimpleSwitch & PSASwitch & PNANic
    SimpleSwitch & PSASwitch & PNANic --> JSON
    JSON --> BMv2
    ControlPlane --> BMv2
```
Sources: [backends/bmv2/CMakeLists.txt:15-68](), [backends/bmv2/psa_switch/psaSwitch.cpp:66-135]()

## Backend Components

The BMv2 backend is organized into several components across multiple directories:

### Directory Structure and Core Components

Title: BMv2 Codebase Structure
```mermaid
graph TB
    subgraph "backends/bmv2/"
        subgraph "common/"
            JsonObjects["JsonObjects.cpp/h<br/>JSON generation"]
            action["action.cpp/h<br/>Action conversion"]
            controlFlowGraph["controlFlowGraph.cpp/h<br/>CFG analysis"]
            deparser["deparser.cpp/h<br/>Deparser logic"]
            expression["expression.cpp/h<br/>Expression conversion"]
            extern["extern.cpp/h<br/>Extern handling"]
            globals["globals.cpp/h<br/>Global state"]
            header["header.cpp/h<br/>Header definitions"]
            helpers["helpers.cpp/h<br/>Utilities"]
            lower["lower.cpp/h<br/>IR lowering"]
            parser["parser.cpp/h<br/>Parser conversion"]
        end
        
        subgraph "simple_switch/"
            ss_main["main.cpp"]
            ss_midend["midend.cpp/h"]
            simpleSwitch["simpleSwitch.cpp/h"]
            ss_options["options.h"]
        end
        
        subgraph "psa_switch/"
            psa_main["main.cpp"]
            psa_midend["midend.cpp/h"]
            psaSwitch["psaSwitch.cpp/h"]
            psa_options["options.cpp/h"]
        end
        
        subgraph "pna_nic/"
            pna_main["main.cpp"]
            pna_midend["midend.cpp/h"]
            pnaNic["pnaNic.cpp/h"]
            pnaProgramStructure["pnaProgramStructure.cpp/h"]
            pna_options["options.cpp/h"]
        end
        
        subgraph "portable_common/"
            portable["portable.cpp/h"]
            port_options["options.cpp/h"]
            port_midend["midend.cpp/h"]
        end
    end
    
    subgraph "Build Targets"
        libbmv2backend["libbmv2backend.a"]
        libportable["libportable-common.a"]
        p4c_bm2_ss["p4c-bm2-ss"]
        p4c_bm2_psa["p4c-bm2-psa"]
        p4c_bm2_pna["p4c-bm2-pna"]
    end
    
    JsonObjects --> libbmv2backend
    action --> libbmv2backend
    controlFlowGraph --> libbmv2backend
    deparser --> libbmv2backend
    expression --> libbmv2backend
    extern --> libbmv2backend
    globals --> libbmv2backend
    header --> libbmv2backend
    helpers --> libbmv2backend
    lower --> libbmv2backend
    parser --> libbmv2backend
    
    portable --> libportable
    port_options --> libportable
    port_midend --> libportable
    libbmv2backend --> libportable
    
    ss_main --> p4c_bm2_ss
    ss_midend --> p4c_bm2_ss
    simpleSwitch --> p4c_bm2_ss
    libbmv2backend --> p4c_bm2_ss
    
    psa_main --> p4c_bm2_psa
    psa_midend --> p4c_bm2_psa
    psaSwitch --> p4c_bm2_psa
    libportable --> p4c_bm2_psa
    
    pna_main --> p4c_bm2_pna
    pna_midend --> p4c_bm2_pna
    pnaNic --> p4c_bm2_pna
    pnaProgramStructure --> p4c_bm2_pna
    libportable --> p4c_bm2_pna
```
Sources: [backends/bmv2/CMakeLists.txt:16-110]()

### Common Backend Components

The `common/` directory contains core conversion logic used by all BMv2 targets [backends/bmv2/CMakeLists.txt:56-89]().

| Source File | Component | Description |
| :--- | :--- | :--- |
| `JsonObjects.cpp/h` | `P4::BMV2::JsonObject` | Creates and manages JSON representation of P4 program elements [backends/bmv2/common/JsonObjects.h:35-40](). |
| `action.cpp/h` | `P4::BMV2::ActionConverter` | Converts P4 actions to BMv2 JSON format [backends/bmv2/common/action.h:31-35](). |
| `controlFlowGraph.cpp/h` | `P4::BMV2::ControlFlowGraph` | Builds control flow graph for the program [backends/bmv2/common/controlFlowGraph.h:32-35](). |
| `deparser.cpp/h` | `P4::BMV2::DeparserConverter` | Handles packet deparsing logic [backends/bmv2/common/deparser.h:31-35](). |
| `expression.cpp/h` | `P4::BMV2::ExpressionConverter` | Converts P4 expressions to BMv2 format [backends/bmv2/common/expression.h:32-35](). |
| `extern.cpp/h` | `P4::BMV2::ExternConverter` | Handles P4 extern functions [backends/bmv2/common/extern.h:34-40](). |
| `header.cpp/h` | `P4::BMV2::HeaderConverter` | Converts header definitions to BMv2 format [backends/bmv2/common/header.h:31-35](). |
| `parser.cpp/h` | `P4::BMV2::ParserConverter` | Converts P4 parser to BMv2 format [backends/bmv2/common/parser.h:31-35](). |

Sources: [backends/bmv2/CMakeLists.txt:56-89](), [backends/bmv2/common/JsonObjects.h:35-40]()

### Target-Specific Components

Each target variant implements architecture-specific code generation:

*   **Simple Switch (`simple_switch/`)**: Implements the `v1model` [backends/bmv2/simple_switch/simpleSwitch.cpp:28-84]().
    *   `main.cpp`: Entry point for `p4c-bm2-ss` [backends/bmv2/simple_switch/main.cpp:15-20]().
    *   `simpleSwitch.cpp`: Contains `ParseV1Architecture` and `v1model` specific converters [backends/bmv2/simple_switch/simpleSwitch.cpp:33-105]().
*   **PSA Switch (`psa_switch/`)**: Implements the Portable Switch Architecture.
    *   `psaSwitch.cpp`: Contains `PsaCodeGenerator` and `PsaSwitchBackend` [backends/bmv2/psa_switch/psaSwitch.cpp:15-135]().
*   **PNA NIC (`pna_nic/`)**: Implements the Portable NIC Architecture.
    *   `pnaNic.cpp`: PNA backend logic [backends/bmv2/pna_nic/pnaNic.cpp:15-30]().
*   **Portable Common (`portable_common/`)**: Shared logic for PSA and PNA [backends/bmv2/CMakeLists.txt:25-32]().

Sources: [backends/bmv2/CMakeLists.txt:16-54](), [backends/bmv2/psa_switch/psaSwitch.cpp:66-135]()

## Compilation Process

The BMv2 backend follows a workflow of midend simplification followed by JSON generation.

### MidEnd Passes
For PSA, the midend includes passes like `SynthesizeActions`, `MoveActionsToTables`, `LowerExpressions`, and `RemoveComplexExpressions` [backends/bmv2/psa_switch/psaSwitch.cpp:88-102]().

### Backend Conversion Flow
Title: PSA Backend Conversion
```mermaid
flowchart TD
    Start["PsaSwitchBackend::convert()"] --> Struct["P4::PsaProgramStructure"]
    Struct --> Parse["P4::ParsePsaArchitecture"]
    Parse --> Simplify["PassManager simplify"]
    Simplify --> Eval["P4::EvaluatorPass"]
    Eval --> Resource["P4::BuildResourceMap"]
    Resource --> ToJson["PassManager toJson"]
    ToJson --> JSON["ConvertPsaToJson"]
```
Sources: [backends/bmv2/psa_switch/psaSwitch.cpp:66-135]()

## Testing Framework

The BMv2 backend includes a comprehensive testing framework implemented in Python that uses STF (Simple Test Framework) files to validate P4 program behavior.

### Test Framework Architecture

Title: BMv2 Testing Infrastructure
```mermaid
flowchart TD
    subgraph "Test Driver - run-bmv2-test.py"
        TestDriver["run-bmv2-test.py<br/>Main test driver"]
        Options["Options class<br/>Test configuration"]
        ConfigH["ConfigH class<br/>Parse config.h"]
    end
    
    subgraph "Compilation Phase"
        P4File["P4 Source File"] --> CompileStep["exec_process()<br/>p4c-bm2-ss/psa/pna"]
        CompileStep --> JSONFile["BMv2 JSON File"]
    end
    
    subgraph "STF Parsing - bmv2stf.py"
        STFFile[".stf Test File"] --> Bmv2StfParser["Bmv2StfParser<br/>extends STFParser"]
        Bmv2StfParser --> STFLexer["BMv2StfLexer<br/>extends STFLexer"]
        Bmv2StfParser --> ParsedCommands["Parsed STF Commands"]
    end
    
    subgraph "BMv2 Execution - bmv2stf.py"
        RunBMV2["RunBMV2 class"]
        JSONFile --> RunBMV2
        ParsedCommands --> RunBMV2
        RunBMV2 --> BMV2Table["BMV2Table<br/>table metadata"]
        RunBMV2 --> BMV2Action["BMV2Action<br/>action metadata"]
        RunBMV2 --> TableKeyInstance["TableKeyInstance<br/>match entries"]
    end
    
    subgraph "Switch Runtime"
        SimpleSwitch["simple_switch<br/>or psa_switch/pna_nic"]
        SimpleSwitchCLI["simple_switch_CLI"]
        RunBMV2 --> SimpleSwitch
        RunBMV2 --> SimpleSwitchCLI
    end
```
Sources: [backends/bmv2/run-bmv2-test.py:28-130](), [backends/bmv2/bmv2stf.py:17-410]()

### Key Testing Classes

*   **`run-bmv2-test.py`**:
    *   `Options`: Holds test configuration [backends/bmv2/run-bmv2-test.py:28-130]().
    *   `ConfigH`: Parses autoconf `config.h` to detect installed features like BMv2 [backends/bmv2/run-bmv2-test.py:157-191]().
*   **`bmv2stf.py`**:
    *   `RunBMV2`: Main execution class that manages the `simple_switch` lifecycle [backends/bmv2/bmv2stf.py:503-692]().
    *   `BMV2Table`: Represents a BMv2 table from the generated JSON [backends/bmv2/bmv2stf.py:153-167]().
    *   `TableKeyInstance`: Manages match field values (exact, LPM, ternary) for a specific table entry [backends/bmv2/bmv2stf.py:169-242]().
    *   `BMV2Action`: Represents a BMv2 action and its arguments [backends/bmv2/bmv2stf.py:244-252]().

Sources: [backends/bmv2/run-bmv2-test.py:28-191](), [backends/bmv2/bmv2stf.py:153-252]()

### STF Test Execution Process

The `RunBMV2` class in `bmv2stf.py` handles the runtime validation [backends/bmv2/bmv2stf.py:503-692]():
1.  **Port Allocation**: `ConcurrentInteger` generates safe port numbers for parallel testing [backends/bmv2/bmv2stf.py:114-143]().
2.  **Switch Launch**: Starts `simple_switch` with appropriate Thrift ports and log files [backends/bmv2/bmv2stf.py:725-780]().
3.  **CLI Interaction**: Uses `simple_switch_CLI` to populate tables via `table_add` and `table_set_default` [backends/bmv2/bmv2stf.py:812-855]().
4.  **Packet I/O**: Injects packets into virtual interfaces and captures outputs for comparison [backends/bmv2/bmv2stf.py:782-810]().
5.  **Validation**: `checkOutputs()` compares received packets against STF `expect` commands [backends/bmv2/bmv2stf.py:864-927]().

Sources: [backends/bmv2/bmv2stf.py:114-927]()

## Command Line Usage

The BMv2 backend targets are invoked via specific executables or the `p4c` driver [backends/bmv2/CMakeLists.txt:96-110]().

```bash
# Compile for Simple Switch (v1model)
p4c-bm2-ss -o output.json input.p4

# Compile for PSA Switch
p4c-bm2-psa --target bmv2 --arch psa -o output.json input.p4

# Run BMv2 STF test
./run-bmv2-test.py . testdata/p4_16_samples/test.p4
```

Sources: [backends/bmv2/run-bmv2-test.py:28-130](), [backends/bmv2/CMakeLists.txt:96-110]()

---

# Page: eBPF Backend

# eBPF Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/codeGen.cpp](backends/ebpf/codeGen.cpp)
- [backends/ebpf/codeGen.h](backends/ebpf/codeGen.h)
- [backends/ebpf/ebpfBackend.cpp](backends/ebpf/ebpfBackend.cpp)
- [backends/ebpf/ebpfControl.cpp](backends/ebpf/ebpfControl.cpp)
- [backends/ebpf/ebpfControl.h](backends/ebpf/ebpfControl.h)
- [backends/ebpf/ebpfDeparser.cpp](backends/ebpf/ebpfDeparser.cpp)
- [backends/ebpf/ebpfDeparser.h](backends/ebpf/ebpfDeparser.h)
- [backends/ebpf/ebpfModel.h](backends/ebpf/ebpfModel.h)
- [backends/ebpf/ebpfObject.h](backends/ebpf/ebpfObject.h)
- [backends/ebpf/ebpfParser.cpp](backends/ebpf/ebpfParser.cpp)
- [backends/ebpf/ebpfParser.h](backends/ebpf/ebpfParser.h)
- [backends/ebpf/ebpfProgram.cpp](backends/ebpf/ebpfProgram.cpp)
- [backends/ebpf/ebpfProgram.h](backends/ebpf/ebpfProgram.h)
- [backends/ebpf/ebpfTable.cpp](backends/ebpf/ebpfTable.cpp)
- [backends/ebpf/ebpfTable.h](backends/ebpf/ebpfTable.h)
- [backends/ebpf/ebpfType.cpp](backends/ebpf/ebpfType.cpp)
- [backends/ebpf/ebpfType.h](backends/ebpf/ebpfType.h)
- [backends/ebpf/p4include/ebpf_model.p4](backends/ebpf/p4include/ebpf_model.p4)
- [backends/ebpf/psa/README.md](backends/ebpf/psa/README.md)
- [backends/ebpf/psa/ebpfPipeline.cpp](backends/ebpf/psa/ebpfPipeline.cpp)
- [backends/ebpf/psa/ebpfPipeline.h](backends/ebpf/psa/ebpfPipeline.h)
- [backends/ebpf/psa/ebpfPsaControl.cpp](backends/ebpf/psa/ebpfPsaControl.cpp)
- [backends/ebpf/psa/ebpfPsaControl.h](backends/ebpf/psa/ebpfPsaControl.h)
- [backends/ebpf/psa/ebpfPsaDeparser.cpp](backends/ebpf/psa/ebpfPsaDeparser.cpp)
- [backends/ebpf/psa/ebpfPsaDeparser.h](backends/ebpf/psa/ebpfPsaDeparser.h)
- [backends/ebpf/psa/ebpfPsaGen.cpp](backends/ebpf/psa/ebpfPsaGen.cpp)
- [backends/ebpf/psa/ebpfPsaGen.h](backends/ebpf/psa/ebpfPsaGen.h)
- [backends/ebpf/psa/ebpfPsaParser.cpp](backends/ebpf/psa/ebpfPsaParser.cpp)
- [backends/ebpf/psa/ebpfPsaParser.h](backends/ebpf/psa/ebpfPsaParser.h)
- [backends/ebpf/psa/ebpfPsaTable.cpp](backends/ebpf/psa/ebpfPsaTable.cpp)
- [backends/ebpf/psa/ebpfPsaTable.h](backends/ebpf/psa/ebpfPsaTable.h)
- [backends/ebpf/psa/examples/bng.p4](backends/ebpf/psa/examples/bng.p4)
- [backends/ebpf/psa/examples/l2l3-acl.p4](backends/ebpf/psa/examples/l2l3-acl.p4)
- [backends/ebpf/psa/examples/upf.p4](backends/ebpf/psa/examples/upf.p4)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.cpp](backends/ebpf/psa/externs/ebpfPsaChecksum.cpp)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.h](backends/ebpf/psa/externs/ebpfPsaChecksum.h)
- [backends/ebpf/psa/externs/ebpfPsaCounter.cpp](backends/ebpf/psa/externs/ebpfPsaCounter.cpp)
- [backends/ebpf/psa/externs/ebpfPsaCounter.h](backends/ebpf/psa/externs/ebpfPsaCounter.h)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h)
- [backends/ebpf/psa/externs/ebpfPsaRegister.cpp](backends/ebpf/psa/externs/ebpfPsaRegister.cpp)
- [backends/ebpf/psa/externs/ebpfPsaTableImplementation.cpp](backends/ebpf/psa/externs/ebpfPsaTableImplementation.cpp)
- [backends/ebpf/psa/externs/ebpfPsaTableImplementation.h](backends/ebpf/psa/externs/ebpfPsaTableImplementation.h)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/runtime/ebpf_common.h](backends/ebpf/runtime/ebpf_common.h)
- [backends/ebpf/runtime/ebpf_kernel.h](backends/ebpf/runtime/ebpf_kernel.h)
- [backends/ebpf/runtime/ebpf_runtime_kernel.h](backends/ebpf/runtime/ebpf_runtime_kernel.h)
- [backends/ebpf/runtime/ebpf_runtime_test.c](backends/ebpf/runtime/ebpf_runtime_test.c)
- [backends/ebpf/runtime/ebpf_runtime_test.h](backends/ebpf/runtime/ebpf_runtime_test.h)
- [backends/ebpf/runtime/ebpf_test.h](backends/ebpf/runtime/ebpf_test.h)
- [backends/ebpf/runtime/kernel.mk](backends/ebpf/runtime/kernel.mk)
- [backends/ebpf/target.cpp](backends/ebpf/target.cpp)
- [backends/ebpf/target.h](backends/ebpf/target.h)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/ebpf/tests/p4testdata/conditional-emit.p4](backends/ebpf/tests/p4testdata/conditional-emit.p4)
- [backends/ebpf/tests/p4testdata/counters.p4](backends/ebpf/tests/p4testdata/counters.p4)
- [backends/ebpf/tests/p4testdata/direct-counters.p4](backends/ebpf/tests/p4testdata/direct-counters.p4)
- [backends/ebpf/tests/p4testdata/hash-wide-field.p4](backends/ebpf/tests/p4testdata/hash-wide-field.p4)
- [backends/ebpf/tests/p4testdata/internet-checksum.p4](backends/ebpf/tests/p4testdata/internet-checksum.p4)
- [backends/ebpf/tests/p4testdata/register-action.p4](backends/ebpf/tests/p4testdata/register-action.p4)
- [backends/ebpf/tests/p4testdata/register-apply.p4](backends/ebpf/tests/p4testdata/register-apply.p4)
- [backends/ebpf/tests/p4testdata/register-big-key.p4](backends/ebpf/tests/p4testdata/register-big-key.p4)
- [backends/ebpf/tests/p4testdata/register-default.p4](backends/ebpf/tests/p4testdata/register-default.p4)
- [backends/ebpf/tests/p4testdata/register-structs.p4](backends/ebpf/tests/p4testdata/register-structs.p4)
- [backends/ebpf/tests/p4testdata/verify.p4](backends/ebpf/tests/p4testdata/verify.p4)
- [backends/ebpf/tests/ptf/bng.py](backends/ebpf/tests/ptf/bng.py)
- [backends/ebpf/tests/ptf/checksum.py](backends/ebpf/tests/ptf/checksum.py)
- [backends/ebpf/tests/ptf/common.py](backends/ebpf/tests/ptf/common.py)
- [backends/ebpf/tests/ptf/l2l3_acl.py](backends/ebpf/tests/ptf/l2l3_acl.py)
- [backends/ebpf/tests/ptf/meters.py](backends/ebpf/tests/ptf/meters.py)
- [backends/ebpf/tests/ptf/register.py](backends/ebpf/tests/ptf/register.py)
- [backends/ebpf/tests/ptf/table_implementation.py](backends/ebpf/tests/ptf/table_implementation.py)
- [backends/ebpf/tests/ptf/test.py](backends/ebpf/tests/ptf/test.py)
- [backends/ebpf/tests/ptf/upf.py](backends/ebpf/tests/ptf/upf.py)
- [backends/ebpf/tests/test.sh](backends/ebpf/tests/test.sh)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [frontends/common/model.h](frontends/common/model.h)
- [testdata/extern_modules/extern-checksum-ebpf.c](testdata/extern_modules/extern-checksum-ebpf.c)
- [testdata/extern_modules/extern-conntrack-ebpf.c](testdata/extern_modules/extern-conntrack-ebpf.c)
- [testdata/p4_16_samples/count_add_ebpf.p4](testdata/p4_16_samples/count_add_ebpf.p4)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples/verify_ebpf.p4](testdata/p4_16_samples/verify_ebpf.p4)
- [testdata/p4_16_samples_outputs/count_add_ebpf-first.p4](testdata/p4_16_samples_outputs/count_add_ebpf-first.p4)
- [testdata/p4_16_samples_outputs/count_add_ebpf-frontend.p4](testdata/p4_16_samples_outputs/count_add_ebpf-frontend.p4)
- [testdata/p4_16_samples_outputs/count_add_ebpf-midend.p4](testdata/p4_16_samples_outputs/count_add_ebpf-midend.p4)
- [testdata/p4_16_samples_outputs/count_add_ebpf.p4](testdata/p4_16_samples_outputs/count_add_ebpf.p4)
- [testdata/p4_16_samples_outputs/count_add_ebpf.p4-stderr](testdata/p4_16_samples_outputs/count_add_ebpf.p4-stderr)
- [tools/testutils.py](tools/testutils.py)

</details>



The eBPF backend translates P4 programs into C code that can be compiled to eBPF bytecode and loaded into the Linux kernel for packet processing. It supports three deployment targets: kernel (TC/XDP), BCC (BPF Compiler Collection), and test (userspace simulation). The backend generates C code that uses eBPF maps for tables and eBPF helper functions for packet manipulation.

Main entry point: `p4c-ebpf` binary built from [backends/ebpf/p4c-ebpf.cpp]()

Sources: [backends/ebpf/CMakeLists.txt:46-76](), [backends/ebpf/p4c-ebpf.cpp:1-50]()

## Architecture Overview

Compilation Pipeline: P4 Source → Frontend IR → Midend (simplification) → eBPF Backend → C Code → LLVM/Clang → eBPF Bytecode

```mermaid
flowchart TD
    P4Source["P4 Source"] --> Frontend["Frontend IR"]
    Frontend --> EBPFMidend["EBPFMidend"]
    
    EBPFMidend --> Lower["lower.cpp<br/>ConvertToEbpfC"]
    Lower --> TransformedIR["Simplified IR"]
    
    TransformedIR --> EBPFBackend["EBPFBackend"]
    
    EBPFBackend --> EBPFProgram["EBPFProgram::emit()"]
    
    EBPFProgram --> EBPFParser["EBPFParser"]
    EBPFProgram --> EBPFControl["EBPFControl"]
    EBPFProgram --> EBPFDeparser["EBPFDeparser"]
    EBPFProgram --> EBPFTable["EBPFTable"]
    
    EBPFParser --> CFile["*.c file"]
    EBPFControl --> CFile
    EBPFDeparser --> CFile
    EBPFTable --> CFile
    
    CFile --> Target{Target Type}
    
    Target -->|kernel| KernelMk["kernel.mk<br/>Clang + LLC"]
    Target -->|bcc| BCCPython["BCC Python"]
    Target -->|test| TestMk["test.mk<br/>GCC"]
    
    KernelMk --> EBPFObj["*.o eBPF object"]
    BCCPython --> BCCRuntime["BCC Runtime"]
    TestMk --> TestBinary["Test Binary"]
    
    EBPFObj --> TCLoader["tc qdisc/filter<br/>or XDP attach"]
    TCLoader --> Kernel["Linux Kernel"]
```

**Backend Class Structure:**

```mermaid
classDiagram
    class EBPF_Target {
        +Target* target
        +EBPFProgram* program
        +run()
    }
    
    class EBPFProgram {
        +EBPFParser* parser
        +EBPFControl* control
        +EBPFDeparser* deparser
        +CodeGenInspector* codeGen
        +build()
        +emitC()
        +emitH()
    }
    
    class EBPFParser {
        +StateTranslationVisitor visitor
        +emit()
    }
    
    class EBPFControl {
        +ControlBodyTranslator translator
        +EBPFTable* tables
        +emit()
    }
    
    class EBPFDeparser {
        +emit()
    }
    
    class Target {
        +KernelSamplesTarget
        +BccTarget
        +TestTarget
        +XdpTarget
    }
    
    EBPF_Target --> EBPFProgram
    EBPF_Target --> Target
    EBPFProgram --> EBPFParser
    EBPFProgram --> EBPFControl
    EBPFProgram --> EBPFDeparser
    EBPFControl --> EBPFTable
```

Sources: [backends/ebpf/ebpfProgram.cpp:32-84](), [backends/ebpf/ebpfBackend.cpp:1-50](), [backends/ebpf/target.cpp:17-35](), [backends/ebpf/lower.cpp:1-50]()

## Target Support

The eBPF backend supports three targets, each using different compilation and loading mechanisms:

| Target | Implementation Class | Output | Loader | Use Case |
|--------|---------------------|---------|---------|----------|
| kernel | `KernelSamplesTarget` | `.o` eBPF object | `tc` command or XDP | Production deployment |
| bcc | `BccTarget` | `.c` file | BCC Python API | Development/debugging |
| test | `TestTarget` | User-space binary | Direct execution | CI/CD testing |

**Kernel Target (`kernel_target.py`):**

Compilation flow with `kernel.mk`:
```mermaid
flowchart LR
    CFile["*.c"] --> Clang["clang -O2 -target bpf"]
    Clang --> LLVMObj["*.ll LLVM IR"]
    LLVMObj --> LLC["llc -march=bpf"]
    LLC --> EBPFObj["*.o eBPF object"]
    
    EBPFObj --> Attach{Attach Method}
    Attach -->|TC| TCFilter["tc filter add<br/>bpf obj *.o"]
    Attach -->|XDP| XDPAttach["ip link set<br/>xdp obj *.o"]
    
    TCFilter --> BridgeNS["Network Namespace<br/>Bridge + veth pairs"]
    XDPAttach --> BridgeNS
```

**BCC Target (`bcc_target.py`):**
- Generates C code with BCC-specific pragmas
- Uses Python BCC API for loading: `BPF(src_file=...)`
- Supports table operations via Python interface

**Test Target (`test_target.py`):**
- Compiles with GCC to native binary using `test.mk`
- Uses `ebpf_test.h` runtime for userspace simulation
- Processes PCAP files without kernel interaction

**Target Selection:**

The `Target` class in [backends/ebpf/target.cpp]() determines code generation based on `Target::suitableFor()` checks:
- `KernelSamplesTarget`: Requires kernel headers, TC architecture [backends/ebpf/target.cpp:17-35]()
- `XdpTarget`: XDP architecture with `xdp_model.p4` [backends/ebpf/target.cpp:17-35]()
- `BccTarget`: BCC-compatible code generation [backends/ebpf/target.cpp:17-35]()
- `TestTarget`: Always available fallback [backends/ebpf/target.cpp:17-35]()

Sources: [backends/ebpf/target.h:31-54](), [backends/ebpf/targets/kernel_target.py:36-110](), [backends/ebpf/targets/target.py:1-100](), [backends/ebpf/runtime/kernel.mk:1-20]()

## Key Components

### EBPFProgram

Core class in [backends/ebpf/ebpfProgram.cpp]() that orchestrates compilation:

```mermaid
classDiagram
    class EBPFProgram {
        +P4::ReferenceMap* refMap
        +P4::TypeMap* typeMap
        +EBPFParser* parser
        +EBPFControl* control
        +EBPFDeparser* deparser
        +Target* progTarget
        +CodeBuilder* builder
        +build() bool
        +emitC(CodeBuilder*, CodeGenInspector*)
        +emitH(CodeBuilder*)
        +emitTypes(CodeBuilder*)
        +emitInstances(CodeBuilder*)
    }
    
    class EBPF_Target {
        +void run()
        +void compile()
    }
    
    EBPF_Target --> EBPFProgram : creates
    EBPFProgram --> EBPFParser : instantiates
    EBPFProgram --> EBPFControl : instantiates
    EBPFProgram --> EBPFDeparser : instantiates
```

**`EBPFProgram::build()` Process:**
1. Extract P4 package components (parser, control, deparser) [backends/ebpf/ebpfProgram.cpp:32-84]()
2. Create `EBPFParser` instance from `IR::P4Parser` [backends/ebpf/ebpfProgram.cpp:32-84]()
3. Create `EBPFControl` instance from `IR::P4Control` [backends/ebpf/ebpfProgram.cpp:32-84]()
4. Create `EBPFDeparser` if applicable (XDP model) [backends/ebpf/ebpfProgram.cpp:32-84]()
5. Build each component via `build()` method [backends/ebpf/ebpfProgram.cpp:32-84]()

**Output Generation:**
- `emitC()`: Emits main C function with packet processing logic [backends/ebpf/ebpfProgram.cpp:32-84]()
- `emitH()`: Emits header declarations for tables and externs [backends/ebpf/ebpfProgram.cpp:32-84]()
- `emitTypes()`: Emits C struct definitions for P4 types [backends/ebpf/ebpfProgram.cpp:32-84]()
- `emitInstances()`: Emits global instances (tables, externs) [backends/ebpf/ebpfProgram.cpp:32-84]()

Sources: [backends/ebpf/ebpfProgram.cpp:32-84](), [backends/ebpf/ebpfProgram.h:26-120](), [backends/ebpf/ebpfBackend.cpp:1-50]()

### EBPFParser

Translates `IR::P4Parser` to C code that implements packet parsing as a state machine. Located in [backends/ebpf/ebpfParser.cpp]().

**State Translation (`StateTranslationVisitor`):**

```mermaid
flowchart TD
    ParserState["IR::ParserState"] --> STV["StateTranslationVisitor"]
    
    STV --> CheckBounds["Check packet bounds:<br/>if (cursor > end) reject()"]
    
    CheckBounds --> Components["Process components:"]
    Components --> Extract["extract() → memcpy"]
    Components --> Lookahead["lookahead() → load_*"]
    Components --> Advance["advance() → cursor +="]
    Components --> Verify["verify() → if check"]
    
    Extract --> Select["Process select"]
    Advance --> Select
    Lookahead --> Select
    Verify --> Select
    
    Select --> NextState{Next State?}
    NextState -->|"constant"| GotoState["goto state_label"]
    NextState -->|"expression"| Switch["switch() case"]
    NextState -->|"accept"| Return["return 0"]
    NextState -->|"reject"| Reject["return 1"]
```

**Key Methods:**
- `compileLookahead()`: Generates lookahead logic by saving packet pointer [backends/ebpf/ebpfParser.cpp:26-43]()
- `compileAdvance()`: Advances packet cursor by specified bits with bounds checks [backends/ebpf/ebpfParser.cpp:45-93]()
- `compileVerify()`: Implements P4 `verify()` statements with error state transitions [backends/ebpf/ebpfParser.cpp:95-125]()
- `preorder(const IR::ParserState*)`: Emits complete state with tracing and error handling [backends/ebpf/ebpfParser.cpp:148-173]()

**Packet Access:**
- Uses `ebpf_packetPointer` for current position
- Bounds checking via `ebpf_packetEnd`
- Helper macros: `load_byte()`, `load_half()`, `load_word()` from [backends/ebpf/runtime/ebpf_kernel.h:42-45]()

Sources: [backends/ebpf/ebpfParser.cpp:26-173](), [backends/ebpf/ebpfParser.h:36-130](), [backends/ebpf/runtime/ebpf_kernel.h:42-45]()

### EBPFControl

Translates `IR::P4Control` to C code implementing packet processing logic. Located in [backends/ebpf/ebpfControl.cpp]().

**Control Flow Translation (`ControlBodyTranslator`):**

```mermaid
flowchart TD
    IRControl["IR::P4Control"] --> EBPFControl["EBPFControl"]
    
    EBPFControl --> Locals["Declare local variables"]
    EBPFControl --> Tables["Create EBPFTable instances"]
    
    Tables --> TableDecl["Table declarations:<br/>struct key/value types<br/>BPF map definitions"]
    
    EBPFControl --> Body["ControlBodyTranslator"]
    
    Body --> Stmt{Statement Type}
    
    Stmt -->|"MethodCallStatement"| TableApply["Table.apply():<br/>lookup + action call"]
    Stmt -->|"AssignmentStatement"| Assign["Variable assignment"]
    Stmt -->|"IfStatement"| IfElse["if-else branches"]
    Stmt -->|"BlockStatement"| Block["Sequential statements"]
    Stmt -->|"ReturnStatement"| Return["return TC_ACT_*"]
    Stmt -->|"EmitStatement"| Emit["emit(): header write"]
    
    TableApply --> MapLookup["bpf_map_lookup_elem()"]
    MapLookup --> ActionCall["Call action from value"]
```

**Table Application:**

Table `apply()` generates:
1. Construct key from match fields [backends/ebpf/ebpfControl.cpp:85-153]()
2. `bpf_map_lookup_elem(table, &key)` [backends/ebpf/ebpfControl.cpp:85-153]()
3. If hit: call action from value struct [backends/ebpf/ebpfControl.cpp:85-153]()
4. If miss: call default action [backends/ebpf/ebpfControl.cpp:85-153]()

**Action Translation:**

Actions become C code fragments embedded in the control flow or as parameters to `ActionTranslationVisitor` [backends/ebpf/ebpfTable.cpp:26-54]().

**Emit Translation:**

`compileEmitField()` generates logic to write fields back to the packet buffer, including endianness swapping for 16/32-bit fields [backends/ebpf/ebpfControl.cpp:155-193]().

Sources: [backends/ebpf/ebpfControl.cpp:30-193](), [backends/ebpf/ebpfControl.h:29-120](), [backends/ebpf/ebpfTable.cpp:26-54]()

### EBPFTable

Implements P4 tables as eBPF maps. Located in [backends/ebpf/ebpfTable.cpp]().

**Map Type Selection:**

```mermaid
flowchart TD
    P4Table["IR::P4Table"] --> MatchType{Match Type}
    
    MatchType -->|"exact"| HashDecision{Key Size}
    MatchType -->|"lpm"| LPMTrie["BPF_MAP_TYPE_LPM_TRIE"]
    MatchType -->|"ternary"| TernaryImpl["Custom ternary<br/>Multiple maps"]
    
    HashDecision -->|"fixed"| Array["BPF_MAP_TYPE_ARRAY"]
    HashDecision -->|"variable"| Hash["BPF_MAP_TYPE_HASH<br/>or PERCPU_HASH"]
    
    Array --> MapDecl["Map Declaration"]
    Hash --> MapDecl
    LPMTrie --> MapDecl
    TernaryImpl --> MapDecl
```

**Generated Structures:**

For each table, generates:

1. **Key Type** (`struct <table>_key`): Emitted by `emitKeyType()`, including prefix fields for LPM tables [backends/ebpf/ebpfTable.cpp:153-193]().
2. **Value Type** (`struct <table>_value`): Emitted by `emitValueType()`, containing an `action_id` and a union of action parameters [backends/ebpf/ebpfTable.cpp:241-267]().
3. **Map Declaration**: Uses `REGISTER_TABLE` macro from [backends/ebpf/runtime/ebpf_kernel.h:106-114]().

**Table Operations:**

- `validateKeys()`: Validates LPM key ordering (must be last) and ternary field sorting [backends/ebpf/ebpfTable.cpp:111-151]().
- `emitKeyType()`: Defines the C struct for the map key [backends/ebpf/ebpfTable.cpp:153-193]().
- `emitValueType()`: Defines the C struct for the map value [backends/ebpf/ebpfTable.cpp:241-267]().

Sources: [backends/ebpf/ebpfTable.cpp:58-267](), [backends/ebpf/ebpfTable.h:31-170](), [backends/ebpf/runtime/ebpf_kernel.h:106-114]()

## Code Generation

The backend uses a visitor-based approach to generate C code from the IR. The `CodeGenInspector` class traverses the IR and emits appropriate C code for each P4 construct.

```mermaid
flowchart TD
    IR["IR Node"] --> CGI["CodeGenInspector"]
    CGI --> Expr["Expression Translation"]
    CGI --> Stmt["Statement Translation"]
    CGI --> Type["Type Translation"]
    
    Expr --> BinaryOp["Binary Operations"]
    Expr --> UnaryOp["Unary Operations"]
    Expr --> Method["Method Calls"]
    
    Stmt --> Assignment["Assignments"]
    Stmt --> Conditional["Conditionals"]
    Stmt --> Block["Blocks"]
    
    Type --> Scalar["Scalar Types"]
    Type --> Header["Header Types"]
    Type --> Struct["Struct Types"]
```

The code generation process handles:
- Expression translation (arithmetic, comparison, etc.) [backends/ebpf/codeGen.cpp:26-98]()
- Statement translation (assignments, conditionals, etc.) [backends/ebpf/codeGen.cpp:26-98]()
- Type mapping (P4 types to C types) [backends/ebpf/ebpfType.cpp:21-25]()

Sources: [backends/ebpf/codeGen.cpp:26-98](), [backends/ebpf/codeGen.h:31-50](), [backends/ebpf/ebpfType.cpp:21-25]()

## Type System

The eBPF backend includes a type system that maps P4 types to eBPF-compatible C types:

```mermaid
classDiagram
    class EBPFType {
        +emit() void
        +declare() void
        +widthInBits() unsigned
    }
    
    EBPFType <|-- EBPFScalarType
    EBPFType <|-- EBPFBoolType
    EBPFType <|-- EBPFStructType
    EBPFType <|-- EBPFHeaderType
    
    class EBPFTypeFactory {
        +create(IR::Type) EBPFType*
    }
    
    EBPFTypeFactory --> EBPFType
```

The type system provides scalar types (bit<N>, int<N>), boolean types, and struct types for headers [backends/ebpf/ebpfType.h:1-100]().

Sources: [backends/ebpf/ebpfType.cpp:21-25](), [backends/ebpf/ebpfType.h:1-100]()

## Runtime Support

The backend includes runtime headers that provide eBPF primitives for the generated C code:

**Runtime Header Organization:**

```mermaid
flowchart TD
    Generated["Generated C Code"] --> Target{Target}
    
    Target -->|kernel| KernelH["ebpf_kernel.h"]
    Target -->|test| TestH["ebpf_test.h"]
    
    KernelH --> CommonH["ebpf_common.h"]
    TestH --> CommonH
    
    CommonH --> Types["Basic types:<br/>u8, u16, u32, u64"]
    CommonH --> Constants["Constants:<br/>ETH_HLEN, etc"]
    
    KernelH --> BPFHelpers["BPF helpers:<br/>bpf_map_lookup_elem<br/>bpf_map_update_elem<br/>bpf_trace_printk"]
    KernelH --> PacketAccess["Packet access:<br/>load_byte()<br/>load_half()<br/>load_word()"]
    KernelH --> MapMacros["Map macros:<br/>REGISTER_TABLE<br/>BPF_ANNOTATE_KV_PAIR"]
    
    TestH --> SimHelpers["Simulation helpers:<br/>User-space table ops<br/>Packet buffer handling"]
```

**Key Runtime Components:**

1. **Map Registration (`ebpf_kernel.h:106-114`):**
```c
#define REGISTER_TABLE(NAME, TYPE, KEY_TYPE, VALUE_TYPE, MAX_ENTRIES)
```
Declares eBPF map with BTF annotations for introspection.

2. **Packet Access Macros (`ebpf_kernel.h:42-45`):**
```c
#define load_byte(data, b)  (*(((u8*)(data)) + (b)))
#define load_half(data, b)  bpf_ntohs(*(u16*)((u8*)(data) + (b)))
#define load_word(data, b)  bpf_ntohl(*(u32*)((u8*)(data) + (b)))
```

3. **Endianness Conversion (`ebpf_kernel.h:32-40`):**
Wrappers around `bpf_htons`, `bpf_htonl`, `bpf_htonll` from libbpf.

Sources: [backends/ebpf/runtime/ebpf_kernel.h:1-150](), [backends/ebpf/runtime/ebpf_common.h:1-30](), [backends/ebpf/runtime/ebpf_test.h:1-50]()

## Testing Framework

Testing infrastructure in [backends/ebpf/run-ebpf-test.py]() supports all three targets with STF-based packet testing.

**Test Execution Flow:**

```mermaid
flowchart TD
    Input["P4 file + STF file"] --> Driver["run-ebpf-test.py"]
    
    Driver --> Factory["EBPFFactory.create()"]
    Factory --> Target{Select Target}
    
    Target -->|kernel| KernelTarget["kernel_target.py"]
    Target -->|bcc| BCCTarget["bcc_target.py"]
    Target -->|test| TestTarget["test_target.py"]
    
    KernelTarget --> Compile1["compile_dataplane()"]
    BCCTarget --> Compile2["compile_dataplane()"]
    TestTarget --> Compile3["compile_dataplane()"]
    
    Compile1 --> KernelBinary["*.o eBPF object"]
    Compile2 --> BCCCode["*.c BCC code"]
    Compile3 --> TestBinary["Test executable"]
    
    Input --> STFParser["parse_stf_file()"]
    STFParser --> Packets["PCAP packets"]
    STFParser --> Tables["Table entries"]
    STFParser --> Expected["Expected outputs"]
    
    KernelBinary --> Load1["load(): tc/XDP attach"]
    BCCCode --> Load2["load(): BCC API"]
    TestBinary --> Load3["load(): exec binary"]
    
    Load1 --> Bridge["Network namespace<br/>Bridge + veth pairs"]
    Load2 --> Bridge
    Load3 --> StdIO["stdin/stdout pipes"]
    
    Packets --> Inject["send_packet()"]
    Tables --> TableSetup["setup_tables()"]
    
    Inject --> Bridge
    Inject --> StdIO
    
    Bridge --> Receive1["tcpdump capture"]
    StdIO --> Receive2["stdout capture"]
    
    Receive1 --> Verify["verify_packet()"]
    Receive2 --> Verify
    Expected --> Verify
    
    Verify --> Result["Test Pass/Fail"]
```

**CMake Test Registration:**

[backends/ebpf/CMakeLists.txt:155-157]() defines driver commands:
- `EBPF_DRIVER_KERNEL`: Runs with `-t kernel` [backends/ebpf/CMakeLists.txt:155-157]()
- `EBPF_DRIVER_BCC`: Runs with `-t bcc` [backends/ebpf/CMakeLists.txt:155-157]()
- `EBPF_DRIVER_TEST`: Runs with `-t test` [backends/ebpf/CMakeLists.txt:155-157]()

Sources: [backends/ebpf/run-ebpf-test.py:1-100](), [backends/ebpf/targets/ebpfstf.py:1-100](), [backends/ebpf/targets/kernel_target.py:36-120](), [backends/ebpf/CMakeLists.txt:155-157]()

## Build Process

CMake build configuration in [backends/ebpf/CMakeLists.txt]():

**Dependency Setup:**

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> Platform{Platform Check}
    
    Platform -->|macOS| Skip["Skip eBPF backend<br/>(not supported)"]
    Platform -->|Linux| FetchBPF["FetchContent: bpftool<br/>v7.5.0 sources"]
    
    FetchBPF --> FindLib["find_library(libbpf)"]
    
    FindLib -->|"Not found"| BuildLib["Execute build_libbpf<br/>Build libbpf from source"]
    FindLib -->|"Found"| CheckLLVM["Check LLVM version"]
    
    BuildLib --> CheckLLVM
    
    CheckLLVM --> LLVMCmd["llvm-config --version"]
    LLVMCmd -->|">= 3.7.1"| CheckKernel["Check kernel version"]
    LLVMCmd -->|"< 3.7.1"| DisableKernel["Disable kernel tests"]
    
    CheckKernel -->|">= 4.15.0"| EnableKernel["Enable kernel tests"]
    CheckKernel -->|"< 4.15.0"| DisableKernel
    
    EnableKernel --> BuildBackend["Build p4c-ebpf binary"]
    DisableKernel --> BuildBackend
```

**Build Targets:**

1. **Compiler Binary** ([backends/ebpf/CMakeLists.txt:116-118]()):
```cmake
add_executable(p4c-ebpf ${P4C_EBPF_SRCS})
target_link_libraries(p4c-ebpf ${P4C_LIBRARIES} ${P4C_LIB_DEPS} backends-common)
```

2. **Runtime Setup** ([backends/ebpf/CMakeLists.txt:15-38]()):
- Downloads bpftool sources via `fetchcontent_declare` [backends/ebpf/CMakeLists.txt:15-38]()
- Executes `build_libbpf` script to compile libbpf [backends/ebpf/CMakeLists.txt:15-38]()

Sources: [backends/ebpf/CMakeLists.txt:1-118](), [backends/ebpf/build_libbpf]()

## Usage Examples

**Basic Compilation:**

```bash
# Compile for kernel target (default)
p4c-ebpf program.p4 -o program.c

# Compile for specific target
p4c-ebpf --target kernel program.p4 -o program.c
p4c-ebpf --target bcc program.p4 -o program.c
p4c-ebpf --target test program.p4 -o program.c
```

**Running Tests:**

```bash
# Run kernel tests
backends/ebpf/run-ebpf-test.py -t kernel -c p4c-ebpf program.p4

# Run test target (no kernel required)
backends/ebpf/run-ebpf-test.py -t test -c p4c-ebpf program.p4
```

Sources: [backends/ebpf/run-ebpf-test.py:1-50](), [backends/ebpf/CMakeLists.txt:155-157]()

## Limitations and Known Issues

**eBPF VM Constraints:**

1. **Instruction Limit:** eBPF programs have a maximum instruction count. Complex P4 programs may exceed this limit.
2. **Stack Size:** Limited to 512 bytes.
3. **No Loops:** eBPF verifier rejects backward jumps.

**P4 Feature Support:**

| Feature | Status | Notes |
|---------|--------|-------|
| Exact match tables | ✓ Supported | Via `BPF_MAP_TYPE_HASH` |
| LPM tables | ✓ Supported | Via `BPF_MAP_TYPE_LPM_TRIE` |
| Ternary match | ⚠ Limited | Not in BCC target [backends/ebpf/CMakeLists.txt:160-163]() |
| Counters | ✓ Supported | Via PSA externs [backends/ebpf/CMakeLists.txt:68-76]() |

**Test Exclusions:**

From [backends/ebpf/CMakeLists.txt:160-168]():
```cmake
set (XFAIL_TESTS_BCC
  # ternary not implemented for BCC
  ${P4C_SOURCE_DIR}/testdata/p4_16_samples/ternary_ebpf.p4
)
set (XFAIL_TESTS_TEST
  # lpm and ternary not implemented for stf tests  
  ${P4C_SOURCE_DIR}/testdata/p4_16_samples/lpm_ebpf.p4
  ${P4C_SOURCE_DIR}/testdata/p4_16_samples/ternary_ebpf.p4
)
```

Sources: [backends/ebpf/CMakeLists.txt:160-168](), [backends/ebpf/ebpfTable.cpp:111-151]()

---

# Page: DPDK Backend

# DPDK Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/dpdk/DPDK_context_schema.json](backends/dpdk/DPDK_context_schema.json)
- [backends/dpdk/DpdkXfail.cmake](backends/dpdk/DpdkXfail.cmake)
- [backends/dpdk/README.md](backends/dpdk/README.md)
- [backends/dpdk/backend.cpp](backends/dpdk/backend.cpp)
- [backends/dpdk/backend.h](backends/dpdk/backend.h)
- [backends/dpdk/constants.h](backends/dpdk/constants.h)
- [backends/dpdk/control-plane/bfruntime_arch_handler.h](backends/dpdk/control-plane/bfruntime_arch_handler.h)
- [backends/dpdk/dbprint-dpdk.cpp](backends/dpdk/dbprint-dpdk.cpp)
- [backends/dpdk/dpdk.def](backends/dpdk/dpdk.def)
- [backends/dpdk/dpdkArch.cpp](backends/dpdk/dpdkArch.cpp)
- [backends/dpdk/dpdkArch.h](backends/dpdk/dpdkArch.h)
- [backends/dpdk/dpdkAsmOpt.cpp](backends/dpdk/dpdkAsmOpt.cpp)
- [backends/dpdk/dpdkAsmOpt.h](backends/dpdk/dpdkAsmOpt.h)
- [backends/dpdk/dpdkCheckExternInvocation.h](backends/dpdk/dpdkCheckExternInvocation.h)
- [backends/dpdk/dpdkContext.cpp](backends/dpdk/dpdkContext.cpp)
- [backends/dpdk/dpdkContext.h](backends/dpdk/dpdkContext.h)
- [backends/dpdk/dpdkHelpers.cpp](backends/dpdk/dpdkHelpers.cpp)
- [backends/dpdk/dpdkHelpers.h](backends/dpdk/dpdkHelpers.h)
- [backends/dpdk/dpdkMetadata.cpp](backends/dpdk/dpdkMetadata.cpp)
- [backends/dpdk/dpdkMetadata.h](backends/dpdk/dpdkMetadata.h)
- [backends/dpdk/dpdkProgram.cpp](backends/dpdk/dpdkProgram.cpp)
- [backends/dpdk/dpdkProgram.h](backends/dpdk/dpdkProgram.h)
- [backends/dpdk/dpdkProgramStructure.h](backends/dpdk/dpdkProgramStructure.h)
- [backends/dpdk/dpdkUtils.cpp](backends/dpdk/dpdkUtils.cpp)
- [backends/dpdk/dpdkUtils.h](backends/dpdk/dpdkUtils.h)
- [backends/dpdk/main.cpp](backends/dpdk/main.cpp)
- [backends/dpdk/midend.h](backends/dpdk/midend.h)
- [backends/dpdk/options.h](backends/dpdk/options.h)
- [backends/dpdk/spec.cpp](backends/dpdk/spec.cpp)
- [backends/dpdk/version.h.cmake](backends/dpdk/version.h.cmake)
- [backends/tc/README.md](backends/tc/README.md)
- [backends/ubpf/README.md](backends/ubpf/README.md)
- [testdata/p4_16_samples/psa-dpdk-token-too-big.p4](testdata/p4_16_samples/psa-dpdk-token-too-big.p4)
- [testdata/p4_16_samples/ubpf_checksum_extern.p4](testdata/p4_16_samples/ubpf_checksum_extern.p4)
- [testdata/p4_16_samples/ubpf_hash_extern.p4](testdata/p4_16_samples/ubpf_hash_extern.p4)
- [testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec](testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec)
- [testdata/p4_16_samples_outputs/pna-direction-main-parser-err.p4.spec](testdata/p4_16_samples_outputs/pna-direction-main-parser-err.p4.spec)
- [testdata/p4_16_samples_outputs/pna-direction.p4.spec](testdata/p4_16_samples_outputs/pna-direction.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec)
- [testdata/p4_16_samples_outputs/pna-elim-hdr-copy-dpdk.p4.spec](testdata/p4_16_samples_outputs/pna-elim-hdr-copy-dpdk.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-SelectByDirection.p4.spec](testdata/p4_16_samples_outputs/pna-example-SelectByDirection.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-SelectByDirection1.p4.spec](testdata/p4_16_samples_outputs/pna-example-SelectByDirection1.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-SelectByDirection2.p4.spec](testdata/p4_16_samples_outputs/pna-example-SelectByDirection2.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-pass-2.p4.spec](testdata/p4_16_samples_outputs/pna-example-pass-2.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-template.p4.spec](testdata/p4_16_samples_outputs/pna-example-template.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-tunnel.p4.spec](testdata/p4_16_samples_outputs/pna-example-tunnel.p4.spec)
- [testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec](testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec)
- [testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-first.p4](testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-first.p4)
- [testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-frontend.p4](testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-frontend.p4)
- [testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-midend.p4](testdata/p4_16_samples_outputs/psa-dpdk-token-too-big-midend.p4)
- [testdata/p4_16_samples_outputs/psa-dpdk-token-too-big.p4](testdata/p4_16_samples_outputs/psa-dpdk-token-too-big.p4)
- [testdata/p4_16_samples_outputs/psa-dpdk-token-too-big.p4.spec](testdata/p4_16_samples_outputs/psa-dpdk-token-too-big.p4.spec)
- [testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec](testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec)
- [testdata/p4_16_samples_outputs/ubpf_checksum_extern-first.p4](testdata/p4_16_samples_outputs/ubpf_checksum_extern-first.p4)
- [testdata/p4_16_samples_outputs/ubpf_checksum_extern-frontend.p4](testdata/p4_16_samples_outputs/ubpf_checksum_extern-frontend.p4)
- [testdata/p4_16_samples_outputs/ubpf_checksum_extern-midend.p4](testdata/p4_16_samples_outputs/ubpf_checksum_extern-midend.p4)
- [testdata/p4_16_samples_outputs/ubpf_checksum_extern.p4](testdata/p4_16_samples_outputs/ubpf_checksum_extern.p4)
- [testdata/p4_16_samples_outputs/ubpf_hash_extern-first.p4](testdata/p4_16_samples_outputs/ubpf_hash_extern-first.p4)
- [testdata/p4_16_samples_outputs/ubpf_hash_extern-frontend.p4](testdata/p4_16_samples_outputs/ubpf_hash_extern-frontend.p4)
- [testdata/p4tc_samples/default_action_with_param.p4](testdata/p4tc_samples/default_action_with_param.p4)
- [testdata/p4tc_samples/default_action_with_param_01.p4](testdata/p4tc_samples/default_action_with_param_01.p4)

</details>



The DPDK backend translates P4-16 programs into DPDK-specific assembly (`.spec` files) for the DPDK Software Switch (SWX) pipeline and generates Context JSON for control plane integration. It supports both the Portable Switch Architecture (PSA) and the Portable NIC Architecture (PNA).

## Architecture Overview

The backend compilation process is managed by the `DpdkBackend` class, which orchestrates a pipeline of transformation passes from the IR to the final assembly generation.

**DPDK Backend Compilation Pipeline**

```mermaid
flowchart TD
    TLB["IR::ToplevelBlock"] --> DpdkBackend["DpdkBackend::convert()"]
    
    subgraph PassManager["PassManager Pipeline"]
        ParseArch["ParseDpdkArchitecture"] --> ByteAlign["ByteAlignment"]
        ByteAlign --> LowerExpr["BMV2::LowerExpressions"]
        LowerExpr --> RemoveComplex["RemoveComplexExpressions"]
        RemoveComplex --> StatementUnroll["StatementUnroll"]
        StatementUnroll --> ConvertArch["ConvertToDpdkArch"]
        ConvertArch --> ConvertProg["ConvertToDpdkProgram"]
    end
    
    DpdkBackend --> PassManager
    ConvertProg --> DpdkAsmProg["IR::DpdkAsmProgram"]
    
    subgraph PostCodeGen["Post-Assembly Optimization"]
        AsmOpt["DpdkAsmOptimization"]
        CopyProp["CopyPropagationAndElimination"]
        ShortenToken["ShortenTokenLength"]
        EmitConfig["EmitDpdkTableConfig"]
    end
    
    DpdkAsmProg --> PostCodeGen
    PostCodeGen --> SpecFile[".spec Assembly File"]
    
    ConvertProg -.-> ContextGen["DpdkContextGenerator"]
    ContextGen --> CtxtJSON["Context JSON"]
```

Sources: [backends/dpdk/backend.cpp:28-153](), [backends/dpdk/dpdkProgram.cpp:84-180](), [backends/dpdk/backend.h:28-69]()

## Key Components

The backend architecture associates P4 high-level constructs with DPDK-specific IR nodes and transformation classes.

**DPDK Backend Core Classes**

```mermaid
classDiagram
    class DpdkBackend {
        +ReferenceMap refMap
        +TypeMap typeMap
        +p4configv1::P4Info p4info
        +IR::DpdkAsmProgram dpdk_program
        +convert(IR::ToplevelBlock)
        +codegen(ostream)
    }
    
    class DpdkProgramStructure {
        +ordered_map~cstring,P4Parser~ parsers
        +ordered_map~cstring,P4Control~ pipelines
        +ordered_map~cstring,P4Control~ deparsers
        +cstring local_metadata_type
        +cstring header_type
        +bool isPNA()
        +bool isPSA()
    }
    
    class ConvertToDpdkProgram {
        +IR::DpdkAsmProgram create(IR::P4Program)
        +UpdateHeaderMetadata()
        +create_pna_preamble()
        +create_psa_preamble()
    }
    
    class ConvertToDpdkParser {
        +IndexedVector~DpdkAsmStatement~ instructions
        +preorder(IR::P4Parser)
        +preorder(IR::ParserState)
    }
    
    class ConvertToDpdkControl {
        +IndexedVector~DpdkAsmStatement~ instructions
        +preorder(IR::P4Action)
        +preorder(IR::P4Table)
    }
    
    class ConvertStatementToDpdk {
        +process_relation_operation()
        +process_logical_operation()
        +preorder(IR::AssignmentStatement)
    }
    
    class DpdkAsmProgram {
        +IndexedVector~DpdkHeaderType~ headerType
        +IndexedVector~DpdkAction~ actions
        +IndexedVector~DpdkTable~ tables
        +IndexedVector~DpdkAsmStatement~ statements
        +toSpec(ostream)
    }
    
    DpdkBackend --> DpdkProgramStructure
    DpdkBackend --> ConvertToDpdkProgram
    ConvertToDpdkProgram --> ConvertToDpdkParser
    ConvertToDpdkProgram --> ConvertToDpdkControl
    ConvertToDpdkControl --> ConvertStatementToDpdk
    ConvertToDpdkProgram --> DpdkAsmProgram
```

Sources: [backends/dpdk/backend.h:28-69](), [backends/dpdk/dpdkProgramStructure.h:16-80](), [backends/dpdk/dpdkProgram.h:40-129](), [backends/dpdk/dpdkHelpers.h:150-253](), [backends/dpdk/dpdkContext.h:115-158]()

### DpdkProgramStructure
Defined in [backends/dpdk/dpdkProgramStructure.h:16-80](), this class maintains the metadata of the P4 program structure, including mappings for pipelines, parsers, deparsers, and architecture-specific type names. It tracks which tables are `learner` tables (add-on-miss) and maps direct resources to their owning tables.

### ConvertToDpdkProgram
This pass in [backends/dpdk/dpdkProgram.cpp:84-180]() is the entry point for generating the assembly IR. It:
- Creates architecture-specific preambles (e.g., `rx` instructions) using `create_pna_preamble` [backends/dpdk/dpdkProgram.cpp:51-56]() or `create_psa_preamble` [backends/dpdk/dpdkProgram.cpp:58-66]().
- Orchestrates `ConvertToDpdkParser` and `ConvertToDpdkControl` to populate the `IR::DpdkAsmProgram`.
- Updates header and metadata structures to include compiler-generated temporary variables [backends/dpdk/dpdkProgram.cpp:19-49]().

### ConvertStatementToDpdk
This helper class in [backends/dpdk/dpdkHelpers.cpp:14-111]() handles the mapping of P4 statements to DPDK assembly instructions:
- **Relation Operations**: Converts `==`, `!=`, `<`, `>` etc., into branching instructions like `jmp_eq`, `jmp_neq`, `jmp_lt` [backends/dpdk/dpdkHelpers.cpp:20-69]().
- **Logical Operations**: Converts `&&` and `||` into if-else branching logic since DPDK assembly does not support direct logical storage [backends/dpdk/dpdkHelpers.cpp:86-111]().
- **Binary Operations**: Maps arithmetic to `add`, `sub`, `shl`, `shr` etc., while handling constant sign-extension requirements for non-8-bit aligned operands [backends/dpdk/dpdkHelpers.cpp:113-152]().

## Architecture Transformations

### ConvertToDpdkArch
DPDK requires control blocks to have a unified signature (header and metadata parameters only). `ConvertToDpdkArch` rewrites the P4 IR to conform to this:
- **Signature Rewriting**: Transforms `Ingress`, `Egress`, and `Deparser` blocks to take exactly two parameters: `h` (header) and `m` (metadata) [backends/dpdk/dpdkArch.cpp:45-95]().
- **Reference Mapping**: Updates member and path expressions. For metadata, `struct_name.field_name` becomes `m.struct_name_field_name`. For headers, `headers.name.field` becomes `h.name.field` [backends/dpdk/dpdkArch.h:43-47]().

### ConvertLookahead
DPDK supports the `lookahead` instruction only with header operands. This pass transforms `pkt.lookahead<T>()` where `T` is not a header type by:
1. Creating a temporary header containing `T` as a field [backends/dpdk/dpdkArch.h:83-87]().
2. Replacing the lookahead call with a call using the temporary header [backends/dpdk/dpdkArch.h:92-97]().

## Assembly Generation (.spec)

The `IR::DpdkAsmProgram` is serialized to the `.spec` format via the `toSpec` method.

| Component | Assembly Representation | Code Pointer |
|-----------|-------------------------|--------------|
| Header Types | `struct` and `header` blocks | [backends/dpdk/spec.cpp:199-218]() |
| Externs | `regarray`, `metarray`, `hash` | [backends/dpdk/spec.cpp:84-197]() |
| Actions | `action` blocks with `args instanceof` | [backends/dpdk/dpdk.def:41-50]() |
| Tables | `table` blocks with `key`, `actions`, `default_action` | [backends/dpdk/spec.cpp:395-512]() |
| Learners | `learner` blocks for add-on-miss | [backends/dpdk/spec.cpp:563-604]() |

### Extern Serialization
- **Registers/Counters**: Both map to `regarray`. Counters of type `PACKETS_AND_BYTES` result in two separate `regarray` declarations suffixed with `_packets` and `_bytes` [backends/dpdk/spec.cpp:123-131]().
- **Meters**: Map to `metarray` [backends/dpdk/spec.cpp:166-177]().
- **Hash**: Emits `hash` declarations specifically for Toeplitz algorithms [backends/dpdk/spec.cpp:91-98]().

## Context JSON Generation

The `DpdkContextGenerator` produces a JSON file used by the control plane to manipulate tables and actions.

**Context Generation Logic**

```mermaid
flowchart TD
    Collect["CollectTablesAndSetAttributes()"] --> AttrMap["Populate tableAttrmap"]
    AttrMap --> Handles["getHandleId() from P4Info"]
    Handles --> JSON["genContextJsonObject()"]
    
    subgraph Attributes
        Direction["Direction: ingress/egress"]
        Type["TableType: match/selection/action"]
        AddOnMiss["is_add_on_miss flag"]
    end
    Attributes -.-> AttrMap
```

Sources: [backends/dpdk/dpdkContext.cpp:24-99](), [backends/dpdk/dpdkContext.h:115-158]()

- **Table Attributes**: Tracks direction, handles, and table types (match, selection, or action) [backends/dpdk/dpdkContext.h:35-53]().
- **Add-on-Miss**: Specifically handles `add_on_miss` and `idle_timeout_with_auto_delete` properties from P4 table definitions [backends/dpdk/dpdkContext.cpp:46-79]().
- **Extern Info**: Collects counter types (packets, bytes, or both) and associates direct resources with their owner tables [backends/dpdk/dpdkContext.cpp:115-144]().

## Assembly Optimization

The backend includes a post-codegen optimization phase to clean up the generated assembly:
- **DpdkAsmOptimization**: Implements a `PassManager` for assembly-level transforms [backends/dpdk/backend.cpp:141]().
- **Copy Propagation**: Eliminates redundant `mov` instructions [backends/dpdk/backend.cpp:142]().
- **Unused Metadata Elimination**: Removes metadata fields that are never read or written [backends/dpdk/backend.cpp:144]().
- **Token Shortening**: Truncates long P4 identifiers to meet DPDK's token length limits while preserving original names in comments for debugging [backends/dpdk/spec.cpp:20-29]().

Sources: [backends/dpdk/backend.cpp:130-153](), [backends/dpdk/dpdkAsmOpt.h:42-145]()

---

# Page: P4TC Backend

# P4TC Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/tc/TCTests.cmake](backends/tc/TCTests.cmake)
- [backends/tc/backend.cpp](backends/tc/backend.cpp)
- [backends/tc/backend.h](backends/tc/backend.h)
- [backends/tc/ebpfCodeGen.cpp](backends/tc/ebpfCodeGen.cpp)
- [backends/tc/ebpfCodeGen.h](backends/tc/ebpfCodeGen.h)
- [backends/tc/run-tc-test.py](backends/tc/run-tc-test.py)
- [backends/tc/runtime/include/pna.h](backends/tc/runtime/include/pna.h)
- [backends/tc/runtime/send_packet](backends/tc/runtime/send_packet)
- [backends/tc/tc.def](backends/tc/tc.def)
- [backends/tc/tcExterns.cpp](backends/tc/tcExterns.cpp)
- [backends/tc/tcExterns.h](backends/tc/tcExterns.h)
- [backends/tc/tc_defines.h](backends/tc/tc_defines.h)
- [backends/tc/test_infra.py](backends/tc/test_infra.py)
- [testdata/p4tc_samples/random.p4](testdata/p4tc_samples/random.p4)
- [testdata/p4tc_samples_outputs/add_entry_1_example_control_blocks.c](testdata/p4tc_samples_outputs/add_entry_1_example_control_blocks.c)
- [testdata/p4tc_samples_outputs/add_entry_3_example_control_blocks.c](testdata/p4tc_samples_outputs/add_entry_3_example_control_blocks.c)
- [testdata/p4tc_samples_outputs/add_entry_example_control_blocks.c](testdata/p4tc_samples_outputs/add_entry_example_control_blocks.c)
- [testdata/p4tc_samples_outputs/default_action_example.template](testdata/p4tc_samples_outputs/default_action_example.template)
- [testdata/p4tc_samples_outputs/default_hit_const_example.template](testdata/p4tc_samples_outputs/default_hit_const_example.template)
- [testdata/p4tc_samples_outputs/drop_packet_example.template](testdata/p4tc_samples_outputs/drop_packet_example.template)
- [testdata/p4tc_samples_outputs/mix_matchtype_example.template](testdata/p4tc_samples_outputs/mix_matchtype_example.template)
- [testdata/p4tc_samples_outputs/multiple_tables_example_01.template](testdata/p4tc_samples_outputs/multiple_tables_example_01.template)
- [testdata/p4tc_samples_outputs/multiple_tables_example_02.template](testdata/p4tc_samples_outputs/multiple_tables_example_02.template)
- [testdata/p4tc_samples_outputs/name_annotation_example.template](testdata/p4tc_samples_outputs/name_annotation_example.template)
- [testdata/p4tc_samples_outputs/noaction_example_01.template](testdata/p4tc_samples_outputs/noaction_example_01.template)
- [testdata/p4tc_samples_outputs/noaction_example_02.template](testdata/p4tc_samples_outputs/noaction_example_02.template)
- [testdata/p4tc_samples_outputs/nummask_annotation_example.template](testdata/p4tc_samples_outputs/nummask_annotation_example.template)
- [testdata/p4tc_samples_outputs/random.json](testdata/p4tc_samples_outputs/random.json)
- [testdata/p4tc_samples_outputs/random.template](testdata/p4tc_samples_outputs/random.template)
- [testdata/p4tc_samples_outputs/random_control_blocks.c](testdata/p4tc_samples_outputs/random_control_blocks.c)
- [testdata/p4tc_samples_outputs/random_parser.c](testdata/p4tc_samples_outputs/random_parser.c)
- [testdata/p4tc_samples_outputs/random_parser.h](testdata/p4tc_samples_outputs/random_parser.h)
- [testdata/p4tc_samples_outputs/send_to_port_example.template](testdata/p4tc_samples_outputs/send_to_port_example.template)
- [testdata/p4tc_samples_outputs/tc_type_annotation_example.template](testdata/p4tc_samples_outputs/tc_type_annotation_example.template)
- [testdata/p4tc_samples_stf/ipip.p4](testdata/p4tc_samples_stf/ipip.p4)
- [testdata/p4tc_samples_stf/ipip_decap.stf](testdata/p4tc_samples_stf/ipip_decap.stf)
- [testdata/p4tc_samples_stf/ipip_encap.stf](testdata/p4tc_samples_stf/ipip_encap.stf)
- [testdata/p4tc_samples_stf/routing.p4](testdata/p4tc_samples_stf/routing.p4)
- [testdata/p4tc_samples_stf/routing.stf](testdata/p4tc_samples_stf/routing.stf)
- [testdata/p4tc_samples_stf/routing_default.stf](testdata/p4tc_samples_stf/routing_default.stf)
- [testdata/p4tc_samples_stf_outputs/ipip.json](testdata/p4tc_samples_stf_outputs/ipip.json)
- [testdata/p4tc_samples_stf_outputs/ipip.template](testdata/p4tc_samples_stf_outputs/ipip.template)
- [testdata/p4tc_samples_stf_outputs/ipip_control_blocks.c](testdata/p4tc_samples_stf_outputs/ipip_control_blocks.c)
- [testdata/p4tc_samples_stf_outputs/ipip_parser.c](testdata/p4tc_samples_stf_outputs/ipip_parser.c)
- [testdata/p4tc_samples_stf_outputs/ipip_parser.h](testdata/p4tc_samples_stf_outputs/ipip_parser.h)
- [testdata/p4tc_samples_stf_outputs/routing.json](testdata/p4tc_samples_stf_outputs/routing.json)
- [testdata/p4tc_samples_stf_outputs/routing.template](testdata/p4tc_samples_stf_outputs/routing.template)
- [testdata/p4tc_samples_stf_outputs/routing_control_blocks.c](testdata/p4tc_samples_stf_outputs/routing_control_blocks.c)
- [testdata/p4tc_samples_stf_outputs/routing_parser.c](testdata/p4tc_samples_stf_outputs/routing_parser.c)
- [testdata/p4tc_samples_stf_outputs/routing_parser.h](testdata/p4tc_samples_stf_outputs/routing_parser.h)

</details>



## Purpose and Scope

The P4TC Backend generates eBPF programs for the Linux kernel Traffic Control (TC) subsystem from P4 programs written using the Portable NIC Architecture (PNA). This backend enables P4 data plane programs to run as TC filters in the Linux kernel, providing programmable packet processing integrated with standard Linux networking.

The backend specifically translates P4 constructs into a combination of eBPF C code and control-plane metadata that is compatible with the `iproute2-p4tc` toolset.

**Key Characteristics:**
- **Target**: Linux kernel TC subsystem using eBPF.
- **Architecture**: PNA (Portable NIC Architecture) model.
- **Control Plane**: iproute2-p4tc integration for table and pipeline management.
- **Testing**: Virtme-based virtual machine environment for kernel-level validation.

Sources: [backends/tc/ebpfCodeGen.cpp:10-21](), [backends/tc/backend.cpp:17-35](), [backends/tc/TCTests.cmake:1-15]()

---

## Architecture and Code Structure

The P4TC backend extends the existing eBPF infrastructure in P4C but introduces specialized classes for PNA architecture support and TC-specific control flow.

### Backend Class Hierarchy

```mermaid
classDiagram
    class EbpfCodeGenerator {
        <<EBPF>>
    }
    class PNAEbpfGenerator {
        +EBPFPipeline pipeline
        +ConvertToBackendIR tcIR
        +emitPreamble()
        +emitInternalStructures()
    }
    class PNAArchTC {
        +XDPHelpProgram xdp
        +emit()
        +emitParser()
    }
    class TCIngressPipelinePNA {
        +emit()
        +emitTrafficManager()
    }
    
    EbpfCodeGenerator <|-- PNAEbpfGenerator
    PNAEbpfGenerator <|-- PNAArchTC
    TCIngressPipeline <|-- TCIngressPipelinePNA
```

**Sources:** [backends/tc/ebpfCodeGen.h:20-45](), [backends/tc/ebpfCodeGen.h:82-100](), [backends/tc/ebpfCodeGen.h:102-114]()

### Data Flow: P4 to Kernel TC

The transformation from P4 source to a running TC filter involves multiple intermediate representations and code generation steps.

```mermaid
graph TD
    subgraph "P4C Backend Space"
        P4IR["P4 IR (PNA)"]
        TCIR["ConvertToBackendIR"]
        TC_DEF["tc.def (Internal IR)"]
    end

    subgraph "Code Generation Space"
        EBPF_GEN["PNAEbpfGenerator"]
        C_CODE["Generated C Code<br/>(Parser/Control)"]
        TEMPLATE["TC Template<br/>(.template)"]
    end

    subgraph "Runtime Space"
        CLANG["Clang-19"]
        EBPF_OBJ["eBPF Object (.o)"]
        IPROUTE["iproute2-p4tc"]
        KERNEL["Linux Kernel TC"]
    end

    P4IR --> TCIR
    TCIR --> TC_DEF
    TC_DEF --> EBPF_GEN
    EBPF_GEN --> C_CODE
    TCIR --> TEMPLATE
    
    C_CODE --> CLANG
    CLANG --> EBPF_OBJ
    EBPF_OBJ --> IPROUTE
    TEMPLATE --> IPROUTE
    IPROUTE --> KERNEL
```

**Sources:** [backends/tc/ebpfCodeGen.cpp:169-190](), [backends/tc/tc.def:222-250](), [backends/tc/run-tc-test.py:122-151]()

---

## Implementation Details

### eBPF Code Generation
The backend generates specialized C code for the PNA architecture. This includes handling PNA-specific metadata and the TC-specific filter fields used by the kernel to identify pipelines.

- **Internal Metadata**: The backend defines `struct internal_metadata` and `struct skb_aggregate` to bridge the gap between Linux `sk_buff` and P4 metadata [backends/tc/ebpfCodeGen.cpp:45-57]().
- **TC Filter Fields**: The `PNAEbpfGenerator::emitP4TCFilterFields` function generates a structure containing `pipeid`, `handle`, `chain`, and `prio`, which are essential for TC's filter management [backends/tc/ebpfCodeGen.cpp:95-124]().
- **Action Parameters**: Action parameters are mapped to C struct members. The `TCActionParam::getParamDecl` function in the `.def` file handles the translation of P4 types (BIT, IPV4, MACADDR) to Linux kernel types like `__u32` or `__u8[6]` [backends/tc/tc.def:70-105]().

### Table and Action Management
P4TC uses a unique approach to table entries. Unlike standard eBPF maps, P4TC tables can be managed via `iproute2`.

- **Table Definitions**: Tables are represented by `TCTable` in the internal IR [backends/tc/tc.def:222-250]().
- **Action IDs**: Each action is assigned an ID (`actId`) used by the kernel to dispatch the correct eBPF function block [backends/tc/tc.def:161-188]().
- **Entry Creation**: The backend supports creating table entries directly from eBPF on a "miss" using `bpf_p4tc_entry_create_on_miss` [testdata/p4tc_samples_outputs/add_entry_1_example_control_blocks.c:107-118]().

### Extern Support
The backend provides implementations for standard PNA externs adapted for the TC environment:
- **Counters**: Supported via `EBPFCounterPNA`. It differentiates between direct and indirect counters and uses kernel helpers like `bpf_p4tc_extern_count_pktsnbytes` [backends/tc/tcExterns.cpp:91-118]().
- **Registers**: Implemented via `EBPFRegisterPNA`. These use `bpf_p4tc_extern_md_read` and `bpf_p4tc_extern_md_write` to access stateful memory [backends/tc/tcExterns.cpp:36-77]().

---

## Testing and Integration

### Virtme Testing Environment
To test the generated eBPF code without risking host stability, the P4TC backend uses a virtualized environment.

1. **Setup**: The `backends/tc/runtime/setup` script downloads a specialized Linux kernel with P4TC support [backends/tc/TCTests.cmake:49-50]().
2. **Virtme-ng**: The test driver `run-tc-test.py` spawns a `Virtme` instance to run the kernel [backends/tc/test_infra.py:34-45]().
3. **Bridge/Veth**: A bridge and veth pairs are created within the VM to simulate network interfaces [backends/tc/test_infra.py:202-215]().

### STF Integration
The backend uses the Simple Test Format (STF) to define packet-in/packet-out expectations.
- **Packet Generation**: Scapy is used to generate PCAPs from STF hex strings [backends/tc/test_infra.py:71-109]().
- **Command Injection**: STF `add` commands are converted into `iproute2` (tc p4ctrl) commands by the `build_runtime_file` function [backends/tc/test_infra.py:157-199]().

### Test Execution Pipeline

```mermaid
graph LR
    P4[".p4 Source"] --> COMP["p4c-pna-p4tc"]
    COMP --> C[".c / .h Code"]
    COMP --> JSON[".json Metadata"]
    C --> CLANG["Clang-19"]
    CLANG --> OBJ[".o eBPF"]
    
    STF[".stf File"] --> PARSE["STF Parser"]
    PARSE --> RULES["TC Rules Script"]
    PARSE --> PCAP["Input PCAP"]
    
    OBJ --> VIRTME["Virtme VM"]
    RULES --> VIRTME
    PCAP --> VIRTME
    VIRTME --> VERIFY["Compare Output PCAP"]
```

**Sources:** [backends/tc/run-tc-test.py:122-151](), [backends/tc/TCTests.cmake:55-64](), [backends/tc/test_infra.py:157-199]()

---

## Configuration and Dependencies

### Compiler Options
The P4TC backend introduces specific options via the `EbpfOptions` class (inherited from the eBPF backend).
- **Clang Binary**: Defaults to `clang-19` [backends/tc/run-tc-test.py:37-39]().
- **Compiler Path**: Defaults to `p4c-pna-p4tc` [backends/tc/run-tc-test.py:29-31]().

### External Tooling
| Tool | Purpose | Source Pointer |
| :--- | :--- | :--- |
| `clang-19` | Compiles generated C to BPF bytecode | [backends/tc/TCTests.cmake:28-29]() |
| `brctl` | Manages Linux bridges for STF tests | [backends/tc/TCTests.cmake:38-42]() |
| `iproute2-p4tc` | Loads pipelines and manages tables | [backends/tc/test_infra.py:161-164]() |
| `virtme-ng` | Kernel virtualization | [backends/tc/test_infra.py:34]() |

Sources: [backends/tc/TCTests.cmake:28-42](), [backends/tc/run-tc-test.py:171-190](), [backends/tc/test_infra.py:34-45]()

---

# Page: Tofino Backend

# Tofino Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/p4tools/modules/testgen/targets/bmv2/p4runtime_translation.cpp](backends/p4tools/modules/testgen/targets/bmv2/p4runtime_translation.cpp)
- [backends/tofino/CMakeLists.txt](backends/tofino/CMakeLists.txt)
- [backends/tofino/bf-asm/CMakeLists.txt](backends/tofino/bf-asm/CMakeLists.txt)
- [backends/tofino/bf-asm/crash.cpp](backends/tofino/bf-asm/crash.cpp)
- [backends/tofino/bf-p4c/CMakeLists.txt](backends/tofino/bf-p4c/CMakeLists.txt)
- [backends/tofino/bf-p4c/arch/arch.cpp](backends/tofino/bf-p4c/arch/arch.cpp)
- [backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp](backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp)
- [backends/tofino/bf-p4c/arch/fromv1.0/programStructure.cpp](backends/tofino/bf-p4c/arch/fromv1.0/programStructure.cpp)
- [backends/tofino/bf-p4c/arch/fromv1.0/v1_converters.cpp](backends/tofino/bf-p4c/arch/fromv1.0/v1_converters.cpp)
- [backends/tofino/bf-p4c/arch/v1model.cpp](backends/tofino/bf-p4c/arch/v1model.cpp)
- [backends/tofino/bf-p4c/midend/type_categories.cpp](backends/tofino/bf-p4c/midend/type_categories.cpp)
- [backends/tofino/compiler_interfaces/p4c-build-logs.spec](backends/tofino/compiler_interfaces/p4c-build-logs.spec)
- [backends/tofino/compiler_interfaces/pyproject.toml](backends/tofino/compiler_interfaces/pyproject.toml)
- [backends/tofino/compiler_interfaces/schemas/bfrt_schema.py](backends/tofino/compiler_interfaces/schemas/bfrt_schema.py)
- [backends/tofino/compiler_interfaces/schemas/context_schema.py](backends/tofino/compiler_interfaces/schemas/context_schema.py)
- [backends/tofino/compiler_interfaces/schemas/jgf_schema.py](backends/tofino/compiler_interfaces/schemas/jgf_schema.py)
- [backends/tofino/compiler_interfaces/schemas/mau_schema.py](backends/tofino/compiler_interfaces/schemas/mau_schema.py)
- [backends/tofino/compiler_interfaces/schemas/metrics_schema.py](backends/tofino/compiler_interfaces/schemas/metrics_schema.py)
- [backends/tofino/compiler_interfaces/schemas/phv_schema.py](backends/tofino/compiler_interfaces/schemas/phv_schema.py)
- [frontends/p4/unusedDeclarations.cpp](frontends/p4/unusedDeclarations.cpp)
- [frontends/p4/unusedDeclarations.h](frontends/p4/unusedDeclarations.h)
- [ir/inode.h](ir/inode.h)
- [testdata/p4_16_samples/issue414-bmv2.p4](testdata/p4_16_samples/issue414-bmv2.p4)
- [testdata/p4_16_samples_outputs/interface.p4-stderr](testdata/p4_16_samples_outputs/interface.p4-stderr)
- [testdata/p4_16_samples_outputs/interface1.p4-stderr](testdata/p4_16_samples_outputs/interface1.p4-stderr)
- [testdata/p4_16_samples_outputs/issue414-bmv2-first.p4](testdata/p4_16_samples_outputs/issue414-bmv2-first.p4)
- [testdata/p4_16_samples_outputs/issue414-bmv2-frontend.p4](testdata/p4_16_samples_outputs/issue414-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/issue414-bmv2-midend.p4](testdata/p4_16_samples_outputs/issue414-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/issue414-bmv2.p4](testdata/p4_16_samples_outputs/issue414-bmv2.p4)
- [testdata/p4_16_samples_outputs/issue414-bmv2.p4-stderr](testdata/p4_16_samples_outputs/issue414-bmv2.p4-stderr)
- [testdata/p4_16_samples_outputs/issue496-frontend.p4](testdata/p4_16_samples_outputs/issue496-frontend.p4)
- [testdata/p4_16_samples_outputs/issue496-midend.p4](testdata/p4_16_samples_outputs/issue496-midend.p4)
- [testdata/p4_16_samples_outputs/module-frontend.p4](testdata/p4_16_samples_outputs/module-frontend.p4)
- [testdata/p4_16_samples_outputs/module.p4-stderr](testdata/p4_16_samples_outputs/module.p4-stderr)
- [testdata/p4_16_samples_outputs/spec-ex16-frontend.p4](testdata/p4_16_samples_outputs/spec-ex16-frontend.p4)
- [testdata/p4_16_samples_outputs/spec-ex16.p4-stderr](testdata/p4_16_samples_outputs/spec-ex16.p4-stderr)
- [testdata/p4_16_samples_outputs/unused-counter-bmv2.p4-stderr](testdata/p4_16_samples_outputs/unused-counter-bmv2.p4-stderr)

</details>



The Tofino backend (often referred to as `bf-p4c`) is a specialized compiler for the Intel Tofino family of Programmable Intelligent Search Architecture (PISA) ASICs. It translates P4-16 and P4-14 programs into a set of configuration artifacts, including Barefoot Assembly (`.bfas`), Context JSON for the control plane, and binary configurations for the Match-Action Unit (MAU) pipeline and Packet Header Vector (PHV) allocation.

## Compiler Architecture

The Tofino backend extends the standard P4C modular architecture. It introduces Tofino-specific IR nodes and a series of transformation passes that map P4 constructs to the physical resources of the Tofino chip, such as stages, logical tables, and action buses.

### Pipeline Overview
The compilation flow follows these high-level stages:
1.  **Frontend/Midend**: Standard P4C semantic analysis and Tofino-specific midend optimizations (e.g., hash folding, register read/write checks).
2.  **Architecture Translation**: Mapping P4 architectures (TNA, T2NA, V1Model, PSA) to the Tofino-specific hardware model.
3.  **Backend Core**: Resource allocation (PHV, MAU), table placement, and dependency analysis.
4.  **Assembly & Artifact Generation**: Producing `.bfas` files for the `bf-asm` tool and metadata schemas.

### Architecture Mapping
The class `BFN::Architecture` identifies the P4 architecture used in the program [backends/tofino/bf-p4c/arch/arch.cpp:109-131](). It supports:
*   **TNA (Tofino Native Architecture)**: The primary architecture for Tofino.
*   **T2NA**: The architecture for Tofino 2.
*   **V1Model**: Supported via a translation layer [backends/tofino/bf-p4c/arch/v1model.cpp:46-60]().

### Code-to-System Mapping: Compiler Pipeline
The following diagram illustrates how high-level compilation stages map to specific classes and file structures within the Tofino backend.

Title: Tofino Backend System Mapping
```mermaid
graph TD
    subgraph "P4C Frontend/Midend"
        A["P4::UnusedDeclarations"] --> B["BFN::Midend"]
    end

    subgraph "Tofino Architecture Layer"
        C["BFN::ArchTranslation"] --> D["BFN::TnaArchTranslation"]
        C --> E["BFN::SimpleSwitchTranslation"]
        F["BFN::V1::ControlConverter"]
    end

    subgraph "Backend Resource Allocation"
        G["PHV Allocation"]
        H["MAU Placement"]
        I["BFN::CollectBridgedFields"]
    end

    subgraph "Output Generation"
        J["bf-asm (Tofino Assembler)"]
        K["Context JSON Generation"]
    end

    B --> C
    D --> G
    D --> H
    F --> I
    G --> J
    H --> J
    I --> K
```
Sources: [backends/tofino/bf-p4c/arch/arch.cpp:87-107](), [backends/tofino/bf-p4c/arch/fromv1.0/v1_converters.cpp:36-87](), [backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp:117-123]().

## Backend Components and IR Transformations

### 1. Architecture Translation (TNA/V1Model)
Tofino programs often start as V1Model or PSA. The backend uses `SimpleSwitchTranslation` and `V1::ControlConverter` to map these to Tofino-compatible threads (Ingress/Egress) [backends/tofino/bf-p4c/arch/v1model.cpp:89-106](). This includes renaming standard metadata fields to hardware-specific intrinsic metadata, such as `ig_intr_md` [backends/tofino/bf-p4c/arch/v1model.cpp:71-115]().

### 2. Bridged Field Collection
The `CollectBridgedFields` pass is critical for multi-pipe or multi-gress programs. It identifies metadata fields that must be preserved ("bridged") across the Ingress-to-Egress boundary [backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp:150-160](). It uses `ControlFlowVisitor` to track the lifecycle of fields and determine which ones are read in Egress without being initialized there [backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp:139-155]().

### 3. Tofino-Specific Midend
The Tofino midend performs hardware-aware transformations:
*   **Hash Folding**: Consolidating constant hashes [backends/tofino/bf-p4c/CMakeLists.txt:120]().
*   **Register Checks**: Ensuring stateful ALU operations conform to Tofino constraints [backends/tofino/bf-p4c/CMakeLists.txt:112]().
*   **Header Alignment**: Validating that header fields are aligned for the deparser [backends/tofino/bf-p4c/CMakeLists.txt:111]().

### 4. Unused Declaration Removal
While part of the common frontend, Tofino utilizes `P4::RemoveAllUnusedDeclarations` to prune the IR before resource-heavy allocation passes [frontends/p4/unusedDeclarations.h:196-200](). This pass specifically avoids removing nodes like `IR::Type_Extern` or `IR::Parameter` which are required for backend external references [frontends/p4/unusedDeclarations.h:81-90]().

### Code-to-System Mapping: Data Flow and Resource Analysis
This diagram shows the relationship between IR nodes and the analysis classes that handle hardware constraints.

Title: Tofino Hardware Resource Analysis Data Flow
```mermaid
graph LR
    subgraph "IR Input"
        P4Prog["IR::P4Program"]
        P4Table["IR::P4Table"]
    end

    subgraph "Analysis Classes"
        BUD["P4::CollectUsedDeclarations"]
        CBF["BFN::CollectBridgedFields"]
        TC["BFN::TypeChecker"]
    end

    subgraph "Hardware Constraints"
        Device["BFN::Device"]
        MauSpec["MAU Spec"]
        PhvSpec["PHV Spec"]
    end

    P4Prog --> BUD
    P4Table --> CBF
    CBF --> TC
    TC --> Device
    Device --> MauSpec
    Device --> PhvSpec
```
Sources: [frontends/p4/unusedDeclarations.h:59-63](), [backends/tofino/bf-p4c/arch/collect_bridged_fields.cpp:117-123](), [backends/tofino/bf-p4c/arch/v1model.cpp:71-72]().

## Build System and Schema Management

The Tofino backend build is integrated into the P4C CMake system. It relies on several schema files to define the interface between the compiler and the control plane/assembler.

### Schema Versions
The compiler tracks versions for several JSON schemas to ensure compatibility:
| Schema | Purpose | Version Definition |
| :--- | :--- | :--- |
| **Context** | Control plane interface | `CONTEXT_SCHEMA_VERSION` [backends/tofino/bf-p4c/CMakeLists.txt:69-70]() |
| **PHV** | Packet Header Vector allocation | `PHV_SCHEMA_VERSION` [backends/tofino/bf-p4c/CMakeLists.txt:61-63]() |
| **Manifest** | Compilation artifacts list | `MANIFEST_SCHEMA_VERSION` [backends/tofino/bf-p4c/CMakeLists.txt:52-53]() |
| **MAU** | Match-Action Unit configuration | `mau_schema.py` [backends/tofino/compiler_interfaces/schemas/mau_schema.py]() |

### The `bf-asm` Tool
The backend generates Barefoot Assembly (`.bfas`) which is then processed by `bf-asm`. The `bf-asm` tool is a separate component within the Tofino directory that includes its own parser (Bison-based `asm-parse.ypp`) and lexer [backends/tofino/bf-asm/CMakeLists.txt:181-193](). It handles the final binary encoding of the Tofino pipeline stages, including:
*   Action Table configuration [backends/tofino/bf-asm/CMakeLists.txt:131]()
*   Deparser instruction generation [backends/tofino/bf-asm/CMakeLists.txt:139-140]()
*   Exact and Ternary match engine settings [backends/tofino/bf-asm/CMakeLists.txt:143-170]()

## Target Support
The Tofino backend supports multiple chip variants, which are configured during the build and selected via compiler options:
*   **Tofino (Series 1)**: `tofino`
*   **Tofino 2**: `tofino2`, `tofino2m`, `tofino2u`
*   **Architectures**: `tna`, `t2na`, `psa`, `v1model` [backends/tofino/bf-p4c/CMakeLists.txt:46-47]()

Sources: [backends/tofino/bf-p4c/CMakeLists.txt:17-107](), [backends/tofino/bf-asm/CMakeLists.txt:129-178]().

---

# Page: Backend Testing Framework

# Backend Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/common/action.cpp](backends/bmv2/common/action.cpp)
- [backends/bmv2/common/action.h](backends/bmv2/common/action.h)
- [backends/bmv2/common/check_unsupported.h](backends/bmv2/common/check_unsupported.h)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/AGENTS.md](backends/p4tools/AGENTS.md)
- [backends/p4tools/modules/testgen/lib/test_framework.h](backends/p4tools/modules/testgen/lib/test_framework.h)
- [backends/p4tools/modules/testgen/targets/bmv2/CMakeLists.txt](backends/p4tools/modules/testgen/targets/bmv2/CMakeLists.txt)
- [backends/p4tools/modules/testgen/targets/bmv2/table_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/table_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/AssumeAssertTests.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/AssumeAssertTests.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2MetadataXfail.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/BMV2MetadataXfail.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2PTFXfail.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/BMV2PTFXfail.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2ProtobufIrXfail.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/BMV2ProtobufIrXfail.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2ProtobufXfail.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/BMV2ProtobufXfail.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2STFXfail.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/BMV2STFXfail.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/TestTemplate.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.h](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.h](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_spec.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_spec.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_spec.h](backends/p4tools/modules/testgen/targets/bmv2/test_spec.h)
- [backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.cpp](backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.h](backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.h)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/p4tools/modules/testgen/targets/ebpf/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/ebpf/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/TestTemplate.cmake)
- [backends/p4tools/modules/testgen/targets/ebpf/test_backend.cpp](backends/p4tools/modules/testgen/targets/ebpf/test_backend.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/test_backend.h](backends/p4tools/modules/testgen/targets/ebpf/test_backend.h)
- [backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.cpp](backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.cpp)
- [backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.h](backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.h)
- [backends/p4tools/modules/testgen/targets/pna/backend/ptf/ptf.cpp](backends/p4tools/modules/testgen/targets/pna/backend/ptf/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/pna/shared_table_stepper.cpp](backends/p4tools/modules/testgen/targets/pna/shared_table_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/pna/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/pna/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/pna/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/pna/test/TestTemplate.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [testdata/p4_16_samples/forloop-bmv2.p4](testdata/p4_16_samples/forloop-bmv2.p4)
- [testdata/p4_16_samples/forloop-bmv2.stf](testdata/p4_16_samples/forloop-bmv2.stf)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples_outputs/forloop-bmv2-first.p4](testdata/p4_16_samples_outputs/forloop-bmv2-first.p4)
- [tools/ptf/base_test.py](tools/ptf/base_test.py)
- [tools/testutils.py](tools/testutils.py)

</details>



## Purpose and Scope

The Backend Testing Framework provides the infrastructure for testing P4 compiler backends by compiling P4 programs, executing them on target platforms, and validating their behavior. This framework supports multiple test formats (STF and PTF), various backend targets (BMv2, eBPF, DPDK, p4test), and integrates with CMake/CTest for automated test execution.

For information about the build system that integrates these tests, see section 2.1. For backend-specific implementation details, see section 5.1 (BMv2), 5.2 (eBPF), and 5.3 (DPDK).

---

## Test Format Types

### STF (Simple Test Format)

STF is a declarative test format for data plane testing that supports packet injection, expected output validation, and control plane operations. The format uses human-readable commands to specify test scenarios.

**Key STF Commands:**
- `packet <port> <hex_data>` - Inject a packet on a port
- `expect <port> <hex_data>` - Expect a packet on a port
- `add <table> <match> <action>` - Add table entry
- `setdefault <table> <action>` - Set default action
- `check_counter <name> <index>` - Validate counter values

**STF Parser Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `STFLexer` | [tools/stf/stf_parser.py]() | Tokenizes STF files |
| `STFParser` | [tools/stf/stf_parser.py]() | Parses STF grammar using PLY |
| `Bmv2StfParser` | [backends/bmv2/bmv2stf.py:39-40]() | BMv2-specific STF extensions and parsing |

Sources: [tools/stf/stf_parser.py](), [backends/bmv2/bmv2stf.py:39-40]()

### PTF (P4 Test Framework)

PTF provides Python-based testing with full control over packet generation, P4Runtime API calls, and test logic. PTF tests are more flexible than STF but require more code.

**PTF Test Structure:**
- Python test classes inherit from base test framework
- Direct P4Runtime gRPC API access via `simple_switch_grpc` [backends/bmv2/run-bmv2-ptf-test.py:175-198]()
- Network namespace isolation for testing using the `Bridge` class [backends/bmv2/run-bmv2-ptf-test.py:118-135]()
- Support for both nanomsg (`NNEnv`) and veth-based (`use_veth`) packet delivery [backends/bmv2/run-bmv2-ptf-test.py:57-62]()

Sources: [backends/bmv2/run-bmv2-ptf-test.py:106-203](), [tools/ptf/base_test.py]()

---

## Test Driver Architecture

### Architecture Diagram

```mermaid
graph TB
    subgraph "Test Registration (CMake)"
        p4c_add_tests["p4c_add_tests()<br/>cmake/P4CUtils.cmake:181"]
        p4c_add_test_with_args["p4c_add_test_with_args()<br/>cmake/P4CUtils.cmake:144"]
        test_file["test.test<br/>Generated shell script"]
    end
    
    subgraph "Backend Test Drivers"
        bmv2_driver["run-bmv2-test.py<br/>backends/bmv2/"]
        ebpf_driver["run-ebpf-test.py<br/>backends/ebpf/"]
        p4test_driver["run-p4-sample.py<br/>backends/p4test/"]
        ptf_driver["run-bmv2-ptf-test.py<br/>backends/bmv2/"]
    end
    
    subgraph "Common Test Utilities"
        testutils["testutils.py<br/>tools/"]
        exec_process["exec_process()"]
        compare_pkt["compare_pkt()"]
        open_process["open_process()"]
    end
    
    subgraph "STF Processing"
        stf_parser["STFParser<br/>tools/stf/stf_parser.py"]
        bmv2stf["RunBMV2<br/>backends/bmv2/bmv2stf.py:502"]
    end
    
    subgraph "Backend Execution"
        simple_switch["simple_switch<br/>BMv2 simulator"]
        ebpf_kernel["eBPF kernel<br/>tc/XDP"]
        p4test_bin["p4test<br/>Frontend tester"]
    end
    
    p4c_add_tests --> p4c_add_test_with_args
    p4c_add_test_with_args --> test_file
    
    test_file --> bmv2_driver
    test_file --> ebpf_driver
    test_file --> p4test_driver
    test_file --> ptf_driver
    
    bmv2_driver --> testutils
    ebpf_driver --> testutils
    p4test_driver --> testutils
    ptf_driver --> testutils
    
    testutils --> exec_process
    testutils --> compare_pkt
    testutils --> open_process
    
    bmv2_driver --> bmv2stf
    bmv2stf --> stf_parser
    
    bmv2stf --> simple_switch
    ebpf_driver --> ebpf_kernel
    p4test_driver --> p4test_bin
```

Sources: [cmake/P4CUtils.cmake:144-164](), [cmake/P4CUtils.cmake:181-220](), [tools/testutils.py:1-200](), [backends/bmv2/bmv2stf.py:502-926]()

---

## Test Registration System

### CMake Test Registration

The `p4c_add_tests` macro in `P4CUtils.cmake` generates test files and registers them with CTest. Each test becomes a shell script that invokes the appropriate test driver.

**Test Registration Flow:**

```mermaid
graph LR
    subgraph "Backend CMakeLists.txt"
        test_suite["Test Suite Pattern<br/>testdata/p4_16_samples/*.p4"]
        xfail_list["XFAIL Test List"]
        driver["Test Driver Script"]
    end
    
    subgraph "p4c_add_tests Macro"
        p4c_find_tests["p4c_find_tests()<br/>Glob test files"]
        add_list["p4c_add_test_list()<br/>Register each test"]
    end
    
    subgraph "p4c_add_test_with_args"
        gen_script["Generate .test Script<br/>${tag}/${p4test}.test"]
        add_test["add_test()<br/>Register with CTest"]
        set_props["set_tests_properties()<br/>Labels, timeout, WILL_FAIL"]
    end
    
    subgraph "CTest Execution"
        ctest["ctest<br/>Run tests"]
        test_exec[".test Script<br/>Invoke driver"]
    end
    
    test_suite --> p4c_find_tests
    xfail_list --> add_list
    driver --> add_list
    
    p4c_find_tests --> add_list
    add_list --> gen_script
    gen_script --> add_test
    add_test --> set_props
    
    set_props --> ctest
    ctest --> test_exec
```

**Key CMake Functions:**

| Function | File Location | Purpose |
|----------|---------------|---------|
| `p4c_add_test_list` | [cmake/P4CUtils.cmake:181-220]() | Iterates over test lists and calls add_test |
| `p4c_add_test_with_args` | [cmake/P4CUtils.cmake:144-164]() | Generates individual bash test scripts |
| `p4c_find_tests` | [cmake/P4CUtils.cmake:242-255]() | Glob pattern matching for test files with include/exclude filters |

**Generated Test Script Structure:**

```bash
#! /usr/bin/env bash
# Generated file, modify with care

cd ${P4C_BINARY_DIR}
${driver} ${P4C_SOURCE_DIR} ${test_args} "$@" ${P4C_SOURCE_DIR}/${p4test}
```
[cmake/P4CUtils.cmake:145-149]()

Sources: [cmake/P4CUtils.cmake:144-164](), [cmake/P4CUtils.cmake:181-220]()

### XFAIL Mechanism

Tests expected to fail are marked with the `XFAIL` label and `WILL_FAIL` property. This allows tracking of known issues without blocking CI.

**XFAIL Configuration Examples:**
- BMv2: [backends/bmv2/CMakeLists.txt:199-257]()
- eBPF: [backends/ebpf/CMakeLists.txt:159-168]()
- P4Tools Testgen: [backends/p4tools/modules/testgen/targets/bmv2/test/BMV2PTFXfail.cmake:14-258]()

Sources: [cmake/P4CUtils.cmake:159-160](), [backends/bmv2/CMakeLists.txt:199-257]()

---

## Test Execution Flow

### BMv2 STF Test Execution

```mermaid
sequenceDiagram
    participant CTest
    participant run-bmv2-test.py
    participant Options
    participant Compiler as p4c-bm2-ss
    participant RunBMV2
    participant simple_switch
    participant STFParser
    
    CTest->>run-bmv2-test.py: Execute .test script
    run-bmv2-test.py->>Options: Parse ARGS
    run-bmv2-test.py->>Compiler: exec_process(p4c-bm2-ss)
    Compiler-->>run-bmv2-test.py: Generate JSON
    
    run-bmv2-test.py->>RunBMV2: Initialize(tmpdir, options, jsonfile)
    RunBMV2->>STFParser: parse_stf_file()
    STFParser-->>RunBMV2: Return parsed commands
    
    RunBMV2->>RunBMV2: generate_model_inputs()<br/>Create pcap files
    
    RunBMV2->>simple_switch: Start with --log-file
    simple_switch-->>RunBMV2: Process running
    
    loop For each packet
        RunBMV2->>simple_switch: Write packet to interface
        simple_switch-->>RunBMV2: Process packet
    end
    
    RunBMV2->>RunBMV2: checkOutputs()<br/>Compare expected vs actual
    RunBMV2-->>run-bmv2-test.py: Return result
    run-bmv2-test.py-->>CTest: Exit code
```

**Key Classes and Methods:**

| Class/Function | File | Responsibility |
|----------------|------|----------------|
| `run_model()` | [backends/bmv2/run-bmv2-test.py:198-221]() | Orchestrates compilation and model execution |
| `RunBMV2` | [backends/bmv2/bmv2stf.py:502-503]() | Main class for managing BMv2 simulation |
| `RunBMV2.run()` | [backends/bmv2/bmv2stf.py:725-855]() | Launches `simple_switch` and handles I/O |
| `RunBMV2.checkOutputs()` | [backends/bmv2/bmv2stf.py:864-919]() | Compares generated pcap with expected STF packets |
| `STFParser` | [tools/stf/stf_parser.py]() | Parses the Simple Test Format files |

Sources: [backends/bmv2/run-bmv2-test.py:198-221](), [backends/bmv2/bmv2stf.py:502-926]()

### eBPF Test Execution

The eBPF backend supports three target types: `kernel` (tc/XDP), `bcc` (BCC framework), and `test` (userspace simulation).

**Target Selection Factory:**
The `EBPFFactory` class dynamically loads target subclasses based on the `--target` option [backends/ebpf/run-ebpf-test.py:90-105]().

**Target Implementations:**
- `KernelTarget`: Loads eBPF into the Linux kernel using `tc` or `xdp` [backends/ebpf/targets/kernel_target.py]().
- `BCCTarget`: Uses the BPF Compiler Collection framework [backends/ebpf/targets/bcc_target.py]().
- `TestTarget`: Uses a userspace simulator for BPF bytecode [backends/ebpf/targets/test_target.py]().

Sources: [backends/ebpf/run-ebpf-test.py:90-105](), [backends/ebpf/targets/target.py]()

### p4test Execution

The `p4test` backend is used for frontend and midend testing without executing backend code. It validates compiler passes and output files.

**Test Phases:**
1. **Compilation**: Runs `p4test` with flags like `--pp` (pretty-print) or `--dump` [backends/p4test/run-p4-sample.py:165-173]().
2. **Validation**: Compares produced files against reference outputs in `*_outputs` directories [backends/p4test/run-p4-sample.py:188-218]().
3. **Idempotence**: Recompiles the generated output to ensure the compiler can parse its own output [backends/p4test/run-p4-sample.py:162-185]().

Sources: [backends/p4test/run-p4-sample.py:1-386](), [backends/p4test/CMakeLists.txt:53-122]()

---

## Common Test Utilities

### testutils.py

The `testutils` module provides common utilities used by all test drivers [tools/testutils.py:8-9]().

**Core Functions:**

| Function | File | Purpose |
|----------|------|---------|
| `exec_process()` | [tools/testutils.py:194-215]() | Execute command with timeout and return result |
| `compare_pkt()` | [tools/testutils.py:86-122]() | Compare expected vs actual hex packet strings |
| `open_process()` | [tools/testutils.py:140-170]() | Start subprocess with standardized I/O pipes |
| `is_tcp_port_in_use()` | [tools/testutils.py:125-128]() | Check if a port is available for simulation |

**Constants:**
- `SUCCESS`: 0 [tools/testutils.py:26]()
- `FAILURE`: 1 [tools/testutils.py:27]()
- `SKIPPED`: 999 [tools/testutils.py:29]()

Sources: [tools/testutils.py:1-250]()

---

## Network Environment Testing

### Bridge-Based Testing (eBPF, P4TC)

The `Bridge` class in `ebpfenv.py` manages virtual network environments using Linux network namespaces [backends/ebpf/targets/ebpfenv.py:32]().

**Key Bridge Operations:**
- `ns_init()`: Creates a new network namespace [backends/ebpf/targets/ebpfenv.py:43-50]().
- `create_virtual_env()`: Sets up a central bridge and veth pairs for each P4 port [backends/ebpf/targets/ebpfenv.py:160-170]().
- `ns_exec()`: Runs a command inside the isolated namespace [backends/ebpf/targets/ebpfenv.py:64-71]().

Sources: [backends/ebpf/targets/ebpfenv.py:32-195]()

### PTF Network Environment

PTF tests for BMv2 support two packet delivery mechanisms:

1. **NNEnv (Nanomsg)**: Uses nanomsg IPC sockets for packet delivery. It can run in isolated namespaces or on the host [backends/bmv2/run-bmv2-ptf-test.py:156-198]().
2. **VethEnv**: Uses virtual Ethernet interfaces created by the `Bridge` class [backends/bmv2/run-bmv2-ptf-test.py:205-244]().

Sources: [backends/bmv2/run-bmv2-ptf-test.py:156-244]()

---

## Test Output Validation

### Expected Output Management

Test outputs are stored in directory structures with `_outputs` suffix. For example, `testdata/p4_16_samples/` outputs are compared against files in `testdata/p4_16_samples_outputs/`.

**File Comparison Logic:**
The `compare_files()` function uses `diff -B -u -w` to compare files while ignoring blank lines and whitespace [backends/p4test/run-p4-sample.py:149-152](). Stderr comparisons use the `-i` flag for case-insensitive matching [backends/p4test/run-p4-sample.py:151-152]().

Sources: [backends/p4test/run-p4-sample.py:138-160](), [backends/p4test/run-p4-sample.py:188-218]()

---

# Page: Control Plane

# Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [backends/dpdk/CMakeLists.txt](backends/dpdk/CMakeLists.txt)
- [backends/p4tools/CMakeLists.txt](backends/p4tools/CMakeLists.txt)
- [backends/p4tools/cmake/common.cmake](backends/p4tools/cmake/common.cmake)
- [backends/p4tools/common/CMakeLists.txt](backends/p4tools/common/CMakeLists.txt)
- [backends/p4tools/common/control_plane/CMakeLists.txt](backends/p4tools/common/control_plane/CMakeLists.txt)
- [backends/p4tools/modules/testgen/CMakeLists.txt](backends/p4tools/modules/testgen/CMakeLists.txt)
- [cmake/Abseil.cmake](cmake/Abseil.cmake)
- [cmake/Protobuf.cmake](cmake/Protobuf.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [control-plane/CMakeLists.txt](control-plane/CMakeLists.txt)
- [control-plane/p4RuntimeArchHandler.cpp](control-plane/p4RuntimeArchHandler.cpp)
- [control-plane/p4RuntimeArchHandler.h](control-plane/p4RuntimeArchHandler.h)
- [control-plane/p4RuntimeArchStandard.cpp](control-plane/p4RuntimeArchStandard.cpp)
- [control-plane/p4RuntimeArchStandard.h](control-plane/p4RuntimeArchStandard.h)
- [control-plane/p4RuntimeSerializer.cpp](control-plane/p4RuntimeSerializer.cpp)
- [control-plane/p4RuntimeSerializer.h](control-plane/p4RuntimeSerializer.h)
- [control-plane/typeSpecConverter.cpp](control-plane/typeSpecConverter.cpp)
- [control-plane/typeSpecConverter.h](control-plane/typeSpecConverter.h)
- [test/gtest/p4runtime.cpp](test/gtest/p4runtime.cpp)

</details>



The Control Plane module in `p4c` generates the P4Runtime API from P4 programs. P4Runtime is a standardized control plane interface that enables external controller software to configure and manage P4-programmable data planes at runtime, including programming tables, manipulating counters and registers, and handling packet-in/packet-out operations.

The control plane API generation system is organized into two main topics:

- **[P4Runtime Serialization](#6.1)**: The core two-pass serialization process that converts P4 IR into P4Info protobuf messages. For details, see [P4Runtime Serialization](#6.1).
- **[Architecture-Specific Handlers](#6.2)**: Architecture-specific implementations that customize control plane generation for v1model, PSA, PNA, and other architectures. For details, see [Architecture-Specific Handlers](#6.2).

## Control Plane API Generation Overview

The Control Plane API generation system transforms a P4 program (IR) into a P4Info protobuf message describing the program's control plane interface. The system processes tables, actions, counters, meters, value sets, controller packet metadata, and other control-plane-visible P4 constructs.

**High-Level Architecture**

```mermaid
flowchart TD
    P4Program["IR::P4Program"] --> generateP4Runtime["P4RuntimeSerializer::generateP4Runtime()"]
    
    generateP4Runtime --> createHandler["Create P4RuntimeArchHandlerIface"]
    generateP4Runtime --> createSymbols["Create P4RuntimeSymbolTable"]
    
    subgraph ArchHandlers["Architecture Handlers"]
        V1ModelHandler["P4RuntimeArchHandlerV1Model"]
        PSAHandler["P4RuntimeArchHandlerPSA"]
        PNAHandler["P4RuntimeArchHandlerPNA"]
        UBPFHandler["P4RuntimeArchHandlerUBPF"]
    end
    
    createHandler --> ArchHandlers
    
    createSymbols --> Pass1["Pass 1: Collect Symbols"]
    Pass1 --> collectTableProperties["collectTableProperties()"]
    Pass1 --> collectExternInstance["collectExternInstance()"]
    Pass1 --> collectExternFunction["collectExternFunction()"]
    
    collectTableProperties --> SymbolTable["P4RuntimeSymbolTable"]
    collectExternInstance --> SymbolTable
    collectExternFunction --> SymbolTable
    
    SymbolTable --> Pass2["Pass 2: Build P4Info"]
    Pass2 --> addTableProperties["addTableProperties()"]
    Pass2 --> addExternInstance["addExternInstance()"]
    Pass2 --> addExternFunction["addExternFunction()"]
    
    addTableProperties --> P4InfoMsg["p4::config::v1::P4Info"]
    addExternInstance --> P4InfoMsg
    addExternFunction --> P4InfoMsg
    
    P4Program --> TypeSpecConverter["TypeSpecConverter::convert()"]
    TypeSpecConverter --> P4TypeInfo["p4::config::v1::P4TypeInfo"]
    P4TypeInfo --> Pass2
    
    P4InfoMsg --> P4RuntimeAPI["P4RuntimeAPI struct"]
    P4RuntimeAPI --> writers["writers namespace"]
    writers --> Binary["writeTo() - Binary"]
    writers --> JSON["writeJsonTo() - JSON"]
    writers --> Text["writeTextTo() - Text"]
```

Sources:
- [control-plane/p4RuntimeSerializer.cpp:507-523]()
- [control-plane/p4RuntimeSerializer.h:90-142]()
- [control-plane/p4RuntimeArchHandler.h:130-199]()
- [control-plane/typeSpecConverter.cpp:78-83]()

## Key Components

### P4RuntimeSerializer

The entry point for P4Runtime API generation is the `P4RuntimeSerializer` class, which orchestrates the entire process of converting a P4 program to a P4Info message.

```mermaid
classDiagram
    class P4RuntimeSerializer {
        -archHandlerBuilders: map<cstring, P4RuntimeArchHandlerBuilderIface*>
        +get(): P4RuntimeSerializer*
        +registerArch(archName, builder)
        +generateP4Runtime(program, arch): P4RuntimeAPI
        +serializeP4RuntimeIfRequired(program, options)
        +resolveArch(options): cstring
    }
    
    class P4RuntimeAPI {
        +p4Info: ::p4::config::v1::P4Info*
        +entries: ::p4::v1::WriteRequest*
        +jsonPrintOptions: JsonPrintOptions
        +serializeP4InfoTo(destination, format)
        +serializeEntriesTo(destination, format)
    }
    
    P4RuntimeSerializer --> P4RuntimeAPI : creates
```

The `P4RuntimeSerializer` singleton:
1. Determines which architecture handler to use based on the architecture name via `resolveArch` [control-plane/p4RuntimeSerializer.h:126-127]().
2. Creates a symbol table for managing control plane entity IDs.
3. Uses the architecture handler to collect symbols from the P4 program.
4. Generates the P4Info message using the internal analyzer.

Sources:
- [control-plane/p4RuntimeSerializer.h:81-133]()
- [control-plane/p4RuntimeSerializer.cpp:395-420]()

### Architecture Handlers

The architecture handlers implement architecture-specific logic for collecting and processing control plane entities.

```mermaid
classDiagram
    class P4RuntimeArchHandlerIface {
        <<interface>>
        +getControlPlaneName(block): cstring
        +collectTableProperties(symbols, tableBlock)
        +collectExternInstance(symbols, externBlock)
        +collectExternMethod(symbols, externMethod)
        +collectExternFunction(symbols, externFunction)
        +collectAssignmentStatement(symbols, assign)
        +addTableProperties(symbols, p4info, table, tableBlock)
        +addExternInstance(symbols, p4info, externBlock)
        +addExternFunction(symbols, p4info, externFunction)
    }
    
    class P4RuntimeArchHandlerCommon~Arch~ {
        #refMap: ReferenceMap*
        #typeMap: TypeMap*
        #evaluatedProgram: ToplevelBlock*
    }
    
    class P4RuntimeArchHandlerV1Model {
        +collectExternFunction()
        +addTableProperties()
        +addExternFunction()
        +getDigestCall(): std::optional~Digest~
        +getSupportsTimeout(): bool
    }
    
    P4RuntimeArchHandlerIface <|-- P4RuntimeArchHandlerCommon
    P4RuntimeArchHandlerCommon <|-- P4RuntimeArchHandlerV1Model
```

The architecture handlers are responsible for:
- Collecting P4 entities that should be exposed to the control plane.
- Handling architecture-specific control plane constructs (e.g., `digest()` calls in `v1model` [control-plane/p4RuntimeArchStandard.cpp:66-112]().
- Adding architecture-specific properties to P4Info entities (e.g., table idle timeout support [control-plane/p4RuntimeArchStandard.cpp:49-54]().

Sources:
- [control-plane/p4RuntimeArchHandler.h:130-199]()
- [control-plane/p4RuntimeArchStandard.cpp:31-137]()

## Two-Pass Architecture

The P4Runtime API generation follows a two-pass architecture:

**Pass 1: Symbol Collection**
- Architecture handler invokes `collect*()` methods for each P4 construct [control-plane/p4RuntimeArchHandler.h:140-157]().
- Symbols are added to `P4RuntimeSymbolTable` with their types.
- IDs are allocated: user-provided `@id` annotations take precedence, otherwise IDs are auto-generated via hash.

**Pass 2: P4Info Generation**
- Architecture handler invokes `add*()` methods to populate protobuf message [control-plane/p4RuntimeArchHandler.h:166-184]().
- Type conversion occurs via `TypeSpecConverter::convert()` [control-plane/typeSpecConverter.h:77-80]().
- Architecture-specific properties are added to entities.

**Symbol Table and ID Management**

```mermaid
flowchart TD
    Program["IR::P4Program"] --> Pass1Collect["Pass 1: Symbol Collection"]
    
    Pass1Collect --> Tables["P4RT_TABLE symbols"]
    Pass1Collect --> Actions["P4RT_ACTION symbols"]
    Pass1Collect --> ValueSets["P4RT_VALUE_SET symbols"]
    Pass1Collect --> ControllerHeaders["P4RT_CONTROLLER_HEADER symbols"]
    
    Tables --> SymbolTable["P4RuntimeSymbolTable"]
    Actions --> SymbolTable
    ValueSets --> SymbolTable
    ControllerHeaders --> SymbolTable
    
    SymbolTable --> CheckID["Check for @id annotation"]
    CheckID -->|"Has @id"| ValidateID["Validate ID format"]
    CheckID -->|"No @id"| AutoGen["Auto-generate via hash"]
    
    ValidateID --> PrefixID["Add 8-bit type prefix"]
    AutoGen --> PrefixID
    
    PrefixID --> IDFormat["Final ID: type(8) | id(24)"]
```

**ID Allocation Rules:**
1. User-defined IDs from `@id` annotations are preserved if valid [test/gtest/p4runtime.cpp:124-135]().
2. For entities without user-defined IDs, an ID is auto-generated based on a hash of the entity's name [test/gtest/p4runtime.cpp:202]().
3. The final ID format is `[type_prefix(8 bits)][id(24 bits)]` where type_prefix comes from `p4::config::v1::P4Ids` [control-plane/p4RuntimeArchHandler.h:61-95]().

Sources:
- [control-plane/p4RuntimeSerializer.cpp:420-503]()
- [control-plane/p4RuntimeSymbolTable.h]()
- [control-plane/p4RuntimeArchHandler.h:54-96]()

### Type Conversion

The `TypeSpecConverter` handles the conversion of P4 types to P4Runtime type specifications.

```mermaid
flowchart TD
    P4Types["P4 Types"] --> TypeSpecConverter["TypeSpecConverter::convert()"]
    
    TypeSpecConverter --> BitTypes["bit<W>, int<W>"]
    TypeSpecConverter --> VarBit["varbit<W>"]
    TypeSpecConverter --> Bool["bool"]
    TypeSpecConverter --> Struct["struct"]
    TypeSpecConverter --> Enum["enum"]
    TypeSpecConverter --> Newtype["newtype"]
    
    BitTypes --> P4TypeInfo["P4TypeInfo protobuf"]
    VarBit --> P4TypeInfo
    Bool --> P4TypeInfo
    Struct --> P4TypeInfo
    Enum --> P4TypeInfo
    Newtype --> P4TypeInfo
    
    TypeSpecConverter --> TypeAnnotations["Type Annotations"]
    TypeAnnotations --> TranslationAnnotation["@p4runtime_translation"]
```

Type conversion is used for match field types, action parameters, and controller packet metadata fields. It also handles `@p4runtime_translation` annotations [control-plane/typeSpecConverter.cpp:32-66]().

Sources:
- [control-plane/typeSpecConverter.h:37-81]()
- [control-plane/typeSpecConverter.cpp:91-154]()

### Output Formats

The P4Runtime API can be serialized in three formats via the `writers` namespace [control-plane/p4RuntimeSerializer.cpp:88-154]():

| Format | Function | Output | Use Case |
|--------|----------|--------|----------|
| Binary Protobuf | `writers::writeTo()` | `.pb` files | Production use by P4Runtime clients |
| JSON | `writers::writeJsonTo()` | `.json` files | Human-readable debugging, testing |
| Text Protobuf | `writers::writeTextTo()` | `.txt` files | Human-readable protobuf inspection |

Sources:
- [control-plane/p4RuntimeSerializer.cpp:95-152]()
- [control-plane/p4RuntimeSerializer.h:48-74]()

---

# Page: P4Runtime Serialization

# P4Runtime Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [backends/bmv2/psa_switch/main.cpp](backends/bmv2/psa_switch/main.cpp)
- [backends/bmv2/simple_switch/main.cpp](backends/bmv2/simple_switch/main.cpp)
- [backends/dpdk/CMakeLists.txt](backends/dpdk/CMakeLists.txt)
- [backends/ebpf/p4c-ebpf.cpp](backends/ebpf/p4c-ebpf.cpp)
- [backends/graphs/README.md](backends/graphs/README.md)
- [backends/graphs/controls.cpp](backends/graphs/controls.cpp)
- [backends/graphs/controls.h](backends/graphs/controls.h)
- [backends/graphs/graph_visitor.cpp](backends/graphs/graph_visitor.cpp)
- [backends/graphs/graph_visitor.h](backends/graphs/graph_visitor.h)
- [backends/graphs/graphs.cpp](backends/graphs/graphs.cpp)
- [backends/graphs/graphs.h](backends/graphs/graphs.h)
- [backends/graphs/p4c-graphs.cpp](backends/graphs/p4c-graphs.cpp)
- [backends/graphs/parsers.cpp](backends/graphs/parsers.cpp)
- [backends/graphs/parsers.h](backends/graphs/parsers.h)
- [backends/graphs/resources/flowlet_switching-bmv2.ingress.png](backends/graphs/resources/flowlet_switching-bmv2.ingress.png)
- [backends/graphs/resources/flowlet_switching-bmv2.parser.png](backends/graphs/resources/flowlet_switching-bmv2.parser.png)
- [backends/p4test/p4test.cpp](backends/p4test/p4test.cpp)
- [backends/p4tools/CMakeLists.txt](backends/p4tools/CMakeLists.txt)
- [backends/p4tools/cmake/common.cmake](backends/p4tools/cmake/common.cmake)
- [backends/p4tools/common/CMakeLists.txt](backends/p4tools/common/CMakeLists.txt)
- [backends/p4tools/common/control_plane/CMakeLists.txt](backends/p4tools/common/control_plane/CMakeLists.txt)
- [backends/p4tools/modules/testgen/CMakeLists.txt](backends/p4tools/modules/testgen/CMakeLists.txt)
- [backends/p4tools/modules/testgen/test/small-step/util.cpp](backends/p4tools/modules/testgen/test/small-step/util.cpp)
- [backends/tofino/bf-p4c/ir/arch.def](backends/tofino/bf-p4c/ir/arch.def)
- [backends/tofino/bf-p4c/ir/tofino.def](backends/tofino/bf-p4c/ir/tofino.def)
- [backends/tofino/bf-p4c/ir/unique_id.cpp](backends/tofino/bf-p4c/ir/unique_id.cpp)
- [backends/tofino/bf-p4c/mau/hash_function.cpp](backends/tofino/bf-p4c/mau/hash_function.cpp)
- [backends/tofino/bf-p4c/parde/clot/clot.cpp](backends/tofino/bf-p4c/parde/clot/clot.cpp)
- [backends/tofino/bf-p4c/parde/marshal.cpp](backends/tofino/bf-p4c/parde/marshal.cpp)
- [cmake/Abseil.cmake](cmake/Abseil.cmake)
- [cmake/Protobuf.cmake](cmake/Protobuf.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [control-plane/CMakeLists.txt](control-plane/CMakeLists.txt)
- [control-plane/p4RuntimeArchHandler.cpp](control-plane/p4RuntimeArchHandler.cpp)
- [control-plane/p4RuntimeArchHandler.h](control-plane/p4RuntimeArchHandler.h)
- [control-plane/p4RuntimeArchStandard.cpp](control-plane/p4RuntimeArchStandard.cpp)
- [control-plane/p4RuntimeArchStandard.h](control-plane/p4RuntimeArchStandard.h)
- [control-plane/p4RuntimeSerializer.cpp](control-plane/p4RuntimeSerializer.cpp)
- [control-plane/p4RuntimeSerializer.h](control-plane/p4RuntimeSerializer.h)
- [control-plane/p4RuntimeSymbolTable.cpp](control-plane/p4RuntimeSymbolTable.cpp)
- [control-plane/typeSpecConverter.cpp](control-plane/typeSpecConverter.cpp)
- [control-plane/typeSpecConverter.h](control-plane/typeSpecConverter.h)
- [frontends/p4/typeChecking/typeConstraints.cpp](frontends/p4/typeChecking/typeConstraints.cpp)
- [frontends/p4/typeChecking/typeConstraints.h](frontends/p4/typeChecking/typeConstraints.h)
- [frontends/p4/typeChecking/typeSubstitution.cpp](frontends/p4/typeChecking/typeSubstitution.cpp)
- [ir/json_parser.cpp](ir/json_parser.cpp)
- [lib/crash.h](lib/crash.h)
- [test/gtest/complex_bitwise.cpp](test/gtest/complex_bitwise.cpp)
- [test/gtest/diagnostics.cpp](test/gtest/diagnostics.cpp)
- [test/gtest/p4runtime.cpp](test/gtest/p4runtime.cpp)

</details>



## Purpose and Scope

This document describes the P4Runtime serialization system, which generates control plane API specifications from P4 programs. The system produces P4Info protobuf messages that describe tables, actions, match fields, and other control plane objects, along with static table entries. This serialization enables control plane software to configure and manage P4-programmable devices.

For information about architecture-specific handlers that extend P4Runtime for different targets (v1model, PSA, PNA), see [Architecture-Specific Handlers](#6.2).

## System Overview

The P4Runtime serialization system converts the intermediate representation (IR) of a compiled P4 program into a standardized control plane API encoded as Protocol Buffer (protobuf) messages. The primary output is a `P4Info` message containing metadata about all control plane visible objects.

```mermaid
graph TB
    Input["IR::P4Program<br/>(Evaluated)"]
    Serializer["P4RuntimeSerializer"]
    Analyzer["P4RuntimeAnalyzer"]
    SymTable["P4RuntimeSymbolTable"]
    TypeConv["TypeSpecConverter"]
    ArchHandler["P4RuntimeArchHandlerIface"]
    
    P4Info["p4::config::v1::P4Info"]
    Entries["p4::v1::WriteRequest"]
    Output["P4RuntimeAPI"]
    
    Input --> Serializer
    Serializer --> Analyzer
    Analyzer --> SymTable
    Analyzer --> TypeConv
    Analyzer --> ArchHandler
    
    SymTable --> P4Info
    TypeConv --> P4Info
    ArchHandler --> P4Info
    Analyzer --> Entries
    
    P4Info --> Output
    Entries --> Output
    
    subgraph "Pass 1: Collection"
        SymTable
    end
    
    subgraph "Pass 2: Generation"
        P4Info
        Entries
    end
```

**Diagram: P4Runtime Serialization System Components**

Sources: [control-plane/p4RuntimeSerializer.cpp:850-928](), [control-plane/p4RuntimeSerializer.h:86-113]()

## Two-Pass Architecture

The serialization process uses a two-pass strategy to handle forward references and ensure consistent ID allocation:

### Pass 1: Symbol Collection

The first pass traverses the evaluated program and collects all control plane visible symbols into the symbol table. This includes:

- **Tables**: Control plane name and optional `@id` annotation.
- **Actions**: Action names and parameter information.
- **Externs**: Counter, meter, register, digest, and other extern instances.
- **Match Fields**: Field names and optional `@id` annotations.
- **Action Parameters**: Parameter names and optional `@id` annotations.

```mermaid
graph LR
    Program["IR::P4Program"]
    
    subgraph "Collection Methods"
        CollectTables["analyzeControl()<br/>Visits IR::P4Action<br/>Visits IR::TableBlock"]
        CollectExterns["forAllEvaluatedBlocks()<br/>Visits IR::ExternBlock"]
        CollectHeaders["Visits IR::Type_Header<br/>with @controller_header"]
    end
    
    subgraph "Symbol Types"
        Tables["P4RT_TABLE<br/>prefix: 0x02"]
        Actions["P4RT_ACTION<br/>prefix: 0x03"]
        Counters["P4RT_COUNTER<br/>prefix: 0x11"]
        Others["Other types with<br/>8-bit prefixes"]
    end
    
    SymbolTable["P4RuntimeSymbolTable<br/>Manages ID allocation"]
    
    Program --> CollectTables
    Program --> CollectExterns
    Program --> CollectHeaders
    
    CollectTables --> Tables
    CollectTables --> Actions
    CollectExterns --> Counters
    CollectExterns --> Others
    
    Tables --> SymbolTable
    Actions --> SymbolTable
    Counters --> SymbolTable
    Others --> SymbolTable
```

**Diagram: Pass 1 Symbol Collection Flow**

Sources: [control-plane/p4RuntimeSerializer.cpp:765-849](), [control-plane/p4RuntimeSymbolTable.h:100-119]()

### Pass 2: P4Info Generation

The second pass uses the symbol table to build the actual P4Info protobuf message. Each control plane object is serialized with its allocated ID and complete metadata:

```mermaid
graph TB
    SymTable["P4RuntimeSymbolTable<br/>(populated in Pass 1)"]
    
    subgraph "Generation Methods"
        AddTable["addTable()<br/>Serializes table metadata<br/>Match fields, actions"]
        AddAction["addAction()<br/>Serializes action<br/>Parameters"]
        AddExtern["addExtern()<br/>Arch-specific serialization"]
        AddController["addControllerHeader()<br/>Packet-in/out metadata"]
    end
    
    subgraph "P4Info Components"
        TableMsg["tables<br/>name, id, size<br/>match_fields, action_refs"]
        ActionMsg["actions<br/>name, id<br/>params"]
        TypeInfo["type_info<br/>structs, headers<br/>enums, newtypes"]
        ExternMsg["counters, meters<br/>registers, digests<br/>controller_packet_metadata"]
    end
    
    P4Info["p4::config::v1::P4Info"]
    
    SymTable --> AddTable
    SymTable --> AddAction
    SymTable --> AddExtern
    SymTable --> AddController
    
    AddTable --> TableMsg
    AddAction --> ActionMsg
    AddExtern --> ExternMsg
    AddController --> ExternMsg
    
    TypeInfo --> P4Info
    TableMsg --> P4Info
    ActionMsg --> P4Info
    ExternMsg --> P4Info
```

**Diagram: Pass 2 P4Info Generation Flow**

Sources: [control-plane/p4RuntimeSerializer.cpp:526-596](), [control-plane/p4RuntimeSerializer.cpp:653-758]()

## Symbol Table and ID Allocation

The `P4RuntimeSymbolTable` manages the mapping from control plane names to numeric IDs. Each resource type has an 8-bit prefix that forms the upper byte of the 32-bit ID.

### ID Structure

```mermaid
graph LR
    subgraph "32-bit P4Runtime ID"
        Prefix["8-bit Type Prefix<br/>TABLE: 0x02<br/>ACTION: 0x03<br/>COUNTER: 0x11"]
        Value["24-bit Value<br/>User @id or<br/>Auto-generated hash"]
    end
    
    Prefix --- Value
```

**Diagram: P4Runtime ID Structure**

### ID Allocation Strategy

The system supports three ID allocation methods:

1.  **Explicit with prefix**: `@id(0x02000123)` - Full 32-bit ID including type prefix.
2.  **Explicit without prefix**: `@id(123)` - System adds type prefix automatically.
3.  **Auto-generated**: Hash of fully-qualified name with type prefix.

```mermaid
graph TD
    Symbol["Symbol<br/>(name, type)"]
    
    CheckAnnotation{"Has @id<br/>annotation?"}
    CheckPrefix{"ID has<br/>type prefix?"}
    ValidatePrefix{"Prefix<br/>matches type?"}
    
    UseExplicit["Use explicit ID"]
    AddPrefix["Add type prefix<br/>to ID"]
    GenerateHash["Generate hash<br/>from name"]
    
    AllocatedID["Allocated ID<br/>(32-bit)"]
    
    Symbol --> CheckAnnotation
    CheckAnnotation -->|Yes| CheckPrefix
    CheckAnnotation -->|No| GenerateHash
    
    CheckPrefix -->|Yes| ValidatePrefix
    CheckPrefix -->|No| AddPrefix
    
    ValidatePrefix -->|Valid| UseExplicit
    ValidatePrefix -->|Invalid| Error["Error:<br/>Wrong prefix"]
    
    UseExplicit --> AllocatedID
    AddPrefix --> AllocatedID
    GenerateHash --> AllocatedID
```

**Diagram: ID Allocation Decision Flow**

Sources: [control-plane/p4RuntimeArchHandler.h:45-96](), [control-plane/p4RuntimeSerializer.cpp:200-256]()

### Field ID Allocation

For nested objects like match fields and action parameters, `FieldIdAllocator` assigns sequential IDs within each parent object:

```mermaid
graph LR
    subgraph "Table: ingress.myTable"
        direction TB
        MF1["match_field[0]<br/>@id(99) or sequential"]
        MF2["match_field[1]<br/>@id or auto: next available"]
    end
    
    subgraph "Action: ingress.myAction"
        direction TB
        P1["param[0]<br/>@id or sequential: 1"]
        P2["param[1]<br/>@id or auto: 2"]
    end
```

**Diagram: Field ID Allocation Within Parent Objects**

The `FieldIdAllocator` template class handles this in two passes:
1.  First pass: Process user-assigned `@id` annotations via `preRegisterId()`.
2.  Second pass: Allocate sequential IDs for remaining fields via `allocateId()`.

Sources: [control-plane/p4RuntimeSerializer.cpp:205-256](), [test/gtest/p4runtime.cpp:191-213]()

## Type Conversion System

The `TypeSpecConverter` translates P4 IR types to P4Runtime's `P4DataTypeSpec` protobuf representation. This enables the control plane to understand the data layout of match fields, action parameters, and other typed objects.

### Type Mapping

| IR Type | P4DataTypeSpec Field | Notes |
| :--- | :--- | :--- |
| `IR::Type_Bits` | `bitstring.bit` or `bitstring.int_` | Signed vs unsigned [control-plane/typeSpecConverter.cpp:91-101]() |
| `IR::Type_Varbits` | `bitstring.varbit` | Variable-length bitstring [control-plane/typeSpecConverter.cpp:103-109]() |
| `IR::Type_Boolean` | `bool_` | Boolean type [control-plane/typeSpecConverter.cpp:111-117]() |
| `IR::Type_Struct` | `struct_` | References `P4TypeInfo.structs` [control-plane/typeSpecConverter.cpp:123-124]() |
| `IR::Type_Header` | `header` | References `P4TypeInfo.headers` [control-plane/typeSpecConverter.cpp:125-126]() |
| `IR::Type_HeaderUnion` | `header_union` | References `P4TypeInfo.header_unions` [control-plane/typeSpecConverter.cpp:127-128]() |
| `IR::Type_Enum` | `enum_` | References `P4TypeInfo.enums` [control-plane/typeSpecConverter.cpp:129-130]() |
| `IR::Type_SerEnum` | `serializable_enum` | References `P4TypeInfo.serializable_enums` [control-plane/typeSpecConverter.cpp:131-132]() |
| `IR::Type_Newtype` | `new_type` | References `P4TypeInfo.new_types` [control-plane/typeSpecConverter.cpp:146-147]() |

### Type Information Registry

Named types (structs, headers, enums, etc.) are registered in the `P4TypeInfo` section of P4Info to avoid duplication:

```mermaid
graph TB
    TypeExpr["IR::Type"]
    
    Converter["TypeSpecConverter::convert()"]
    
    IsNamed{"Named<br/>type?"}
    InRegistry{"Already in<br/>P4TypeInfo?"}
    
    AddToRegistry["Add to P4TypeInfo<br/>(structs, headers, etc.)"]
    
    TypeSpec["P4DataTypeSpec<br/>(references type by name)"]
    
    TypeExpr --> Converter
    Converter --> IsNamed
    
    IsNamed -->|Yes| InRegistry
    IsNamed -->|No| TypeSpec
    
    InRegistry -->|No| AddToRegistry
    InRegistry -->|Yes| TypeSpec
    
    AddToRegistry --> TypeSpec
```

**Diagram: Type Conversion and Registry Flow**

Sources: [control-plane/typeSpecConverter.cpp:119-154](), [control-plane/typeSpecConverter.h:45-90]()

### User-Defined Type Translation

The `@p4runtime_translation` annotation enables user-defined types to be represented differently in the control plane:

```mermaid
graph LR
    P4Type["P4 Type<br/>@p4runtime_translation<br/>('uri', bit<W> or string)"]
    
    ParseAnnotation["hasTranslationAnnotation()"]
    
    TranslatedType["P4NewTypeSpec.translated_type<br/>uri: 'uri'<br/>sdn_bitwidth or sdn_string"]
    
    OriginalType["P4NewTypeSpec.original_type<br/>underlying P4 type"]
    
    P4Type --> ParseAnnotation
    ParseAnnotation -->|Has annotation| TranslatedType
    ParseAnnotation -->|No annotation| OriginalType
```

**Diagram: User-Defined Type Translation**

Sources: [control-plane/typeSpecConverter.cpp:32-66](), [control-plane/typeSpecConverter.cpp:170-221]()

## Serialization Formats

The P4Runtime API supports three serialization formats for output:

```mermaid
graph TB
    P4RuntimeAPI["P4RuntimeAPI<br/>(p4Info + entries)"]
    
    Format{"Output<br/>Format"}
    
    Binary["Binary Protobuf<br/>.pb file<br/>SerializeToOstream()"]
    JSON["JSON Protobuf<br/>.json file<br/>MessageToJsonString()"]
    Text["Text Protobuf<br/>.txt file<br/>TextFormat::Printer"]
    
    P4RuntimeAPI --> Format
    Format -->|"P4RuntimeFormat::BINARY"| Binary
    Format -->|"P4RuntimeFormat::JSON"| JSON
    Format -->|"P4RuntimeFormat::TEXT"| Text
```

**Diagram: P4Runtime Serialization Format Options**

The format is controlled by the `P4RuntimeFormat` enum. JSON format includes whitespace for readability and is commonly used for debugging and human inspection.

Sources: [control-plane/p4RuntimeSerializer.cpp:95-152](), [control-plane/p4RuntimeSerializer.h:61-64]()

## Static Entry Generation

In addition to P4Info, the serialization system generates static table entries from P4 programs that specify initial table contents:

### Entry Generation Process

```mermaid
graph TB
    Table["IR::P4Table<br/>with entries property"]
    
    CheckConst{"Is<br/>const?"}
    CheckInitial{"Has<br/>entries?"}
    
    EntryList["IR::EntriesList"]
    
    ProcessEntry["For each entry:<br/>- Extract match keys<br/>- Extract action call<br/>- Convert to protobuf"]
    
    Update["p4::v1::Update<br/>type: INSERT<br/>entity: TableEntry"]
    
    WriteRequest["p4::v1::WriteRequest<br/>Collection of updates"]
    
    Table --> CheckConst
    Table --> CheckInitial
    
    CheckConst -->|Yes| EntryList
    CheckInitial -->|Yes| EntryList
    
    EntryList --> ProcessEntry
    ProcessEntry --> Update
    Update --> WriteRequest
```

**Diagram: Static Table Entry Generation**

The system marks tables with static entries using flags in P4Info:
- `is_const_table`: Set to `true` if entries are marked `const`.
- `has_initial_entries`: Set to `true` if entries exist (const or not).

Sources: [control-plane/p4RuntimeSerializer.cpp:303-319](), [control-plane/p4RuntimeSerializer.cpp:668-707]()

## Architecture-Specific Extensions

While the core serialization logic is architecture-neutral, specific P4 architectures require custom handling for their extern types and table properties. This is accomplished through the `P4RuntimeArchHandlerIface`:

```mermaid
graph TB
    ArchHandler["P4RuntimeArchHandlerIface"]
    
    subgraph "Collection Hooks"
        CollectTable["collectTableProperties()"]
        CollectExtern["collectExternInstance()"]
        CollectMethod["collectExternMethod()"]
        CollectFunc["collectExternFunction()"]
    end
    
    subgraph "Generation Hooks"
        AddTable["addTableProperties()"]
        AddExtern["addExternInstance()"]
        AddFunc["addExternFunction()"]
    end
    
    subgraph "Implementations"
        V1Model["P4RuntimeArchHandlerV1Model"]
        PSA["P4RuntimeArchHandlerPSA"]
        PNA["P4RuntimeArchHandlerPNA"]
        UBPF["UBPFArchHandler"]
    end
    
    ArchHandler --> CollectTable
    ArchHandler --> CollectExtern
    ArchHandler --> CollectMethod
    ArchHandler --> CollectFunc
    
    ArchHandler --> AddTable
    ArchHandler --> AddExtern
    ArchHandler --> AddFunc
    
    V1Model -.implements.-> ArchHandler
    PSA -.implements.-> ArchHandler
    PNA -.implements.-> ArchHandler
    UBPF -.implements.-> ArchHandler
```

**Diagram: Architecture Handler Extension Points**

For details on specific architecture implementations, see [Architecture-Specific Handlers](#6.2).

Sources: [control-plane/p4RuntimeArchHandler.h:130-198](), [control-plane/p4RuntimeArchStandard.cpp:31-62]()

## Key Classes and Their Roles

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `P4RuntimeSerializer` | Public API and architecture registration | `generateP4Runtime()`, `serializeP4RuntimeIfRequired()` |
| `P4RuntimeAnalyzer` | Orchestrates two-pass analysis | `analyze()`, `addTable()`, `addAction()` |
| `P4RuntimeSymbolTable` | Manages symbol-to-ID mapping | `add()`, `getId()`, `getAlias()` |
| `TypeSpecConverter` | Converts IR types to P4DataTypeSpec | `convert()`, `preorder()` overloads |
| `FieldIdAllocator` | Allocates IDs for nested fields | `preRegisterId()`, `allocateId()` |
| `P4RuntimeArchHandlerIface` | Architecture-specific extension point | `collectExternInstance()`, `addExternInstance()` |

Sources: [control-plane/p4RuntimeSerializer.h:115-151](), [control-plane/p4RuntimeArchHandler.h:100-119]()

## Entry Point and Usage

The typical usage flow from a backend or test driver:

```mermaid
sequenceDiagram
    participant Backend
    participant Serializer as P4RuntimeSerializer
    participant Program as IR::P4Program
    participant API as P4RuntimeAPI
    participant File as Output Files
    
    Backend->>Serializer: generateP4Runtime(program, arch)
    Serializer->>Program: Analyze (2 passes)
    Program-->>Serializer: Return symbols and IR data
    Serializer->>API: Create P4RuntimeAPI<br/>(p4Info + entries)
    Serializer-->>Backend: Return API
    Backend->>API: serializeP4InfoTo(stream, format)
    API->>File: Write .p4info file
    Backend->>API: serializeEntriesTo(stream, format)
    API->>File: Write .entries file
```

**Diagram: P4Runtime Serialization Usage Flow**

Sources: [control-plane/p4RuntimeSerializer.cpp:850-928](), [backends/p4test/p4test.cpp:188-188]()

---

# Page: Architecture-Specific Handlers

# Architecture-Specific Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [backends/dpdk/CMakeLists.txt](backends/dpdk/CMakeLists.txt)
- [backends/ebpf/runtime/runtime.mk](backends/ebpf/runtime/runtime.mk)
- [backends/p4tools/CMakeLists.txt](backends/p4tools/CMakeLists.txt)
- [backends/p4tools/cmake/common.cmake](backends/p4tools/cmake/common.cmake)
- [backends/p4tools/common/CMakeLists.txt](backends/p4tools/common/CMakeLists.txt)
- [backends/p4tools/common/control_plane/CMakeLists.txt](backends/p4tools/common/control_plane/CMakeLists.txt)
- [backends/p4tools/modules/testgen/CMakeLists.txt](backends/p4tools/modules/testgen/CMakeLists.txt)
- [backends/ubpf/p4c-ubpf.cpp](backends/ubpf/p4c-ubpf.cpp)
- [backends/ubpf/p4include/ubpf_model.p4](backends/ubpf/p4include/ubpf_model.p4)
- [backends/ubpf/runtime/ebpf_runtime_ubpf.h](backends/ubpf/runtime/ebpf_runtime_ubpf.h)
- [backends/ubpf/runtime/ubpf_test.h](backends/ubpf/runtime/ubpf_test.h)
- [backends/ubpf/target.cpp](backends/ubpf/target.cpp)
- [backends/ubpf/target.h](backends/ubpf/target.h)
- [backends/ubpf/ubpfControl.cpp](backends/ubpf/ubpfControl.cpp)
- [backends/ubpf/ubpfDeparser.cpp](backends/ubpf/ubpfDeparser.cpp)
- [backends/ubpf/ubpfModel.h](backends/ubpf/ubpfModel.h)
- [backends/ubpf/ubpfParser.cpp](backends/ubpf/ubpfParser.cpp)
- [backends/ubpf/ubpfProgram.cpp](backends/ubpf/ubpfProgram.cpp)
- [backends/ubpf/ubpfProgram.h](backends/ubpf/ubpfProgram.h)
- [backends/ubpf/ubpfRegister.cpp](backends/ubpf/ubpfRegister.cpp)
- [backends/ubpf/ubpfRegister.h](backends/ubpf/ubpfRegister.h)
- [backends/ubpf/ubpfTable.cpp](backends/ubpf/ubpfTable.cpp)
- [backends/ubpf/ubpfTable.h](backends/ubpf/ubpfTable.h)
- [backends/ubpf/ubpfType.cpp](backends/ubpf/ubpfType.cpp)
- [backends/ubpf/ubpfType.h](backends/ubpf/ubpfType.h)
- [cmake/Abseil.cmake](cmake/Abseil.cmake)
- [cmake/Protobuf.cmake](cmake/Protobuf.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [control-plane/CMakeLists.txt](control-plane/CMakeLists.txt)
- [control-plane/p4RuntimeArchHandler.cpp](control-plane/p4RuntimeArchHandler.cpp)
- [control-plane/p4RuntimeArchHandler.h](control-plane/p4RuntimeArchHandler.h)
- [control-plane/p4RuntimeArchStandard.cpp](control-plane/p4RuntimeArchStandard.cpp)
- [control-plane/p4RuntimeArchStandard.h](control-plane/p4RuntimeArchStandard.h)
- [control-plane/p4RuntimeSerializer.cpp](control-plane/p4RuntimeSerializer.cpp)
- [control-plane/p4RuntimeSerializer.h](control-plane/p4RuntimeSerializer.h)
- [control-plane/typeSpecConverter.cpp](control-plane/typeSpecConverter.cpp)
- [control-plane/typeSpecConverter.h](control-plane/typeSpecConverter.h)
- [test/gtest/p4runtime.cpp](test/gtest/p4runtime.cpp)
- [testdata/p4_16_samples/advance_ubpf.p4](testdata/p4_16_samples/advance_ubpf.p4)
- [testdata/p4_16_samples/advance_ubpf.stf](testdata/p4_16_samples/advance_ubpf.stf)
- [testdata/p4_16_samples/lookahead_ubpf.p4](testdata/p4_16_samples/lookahead_ubpf.p4)
- [testdata/p4_16_samples/lookahead_ubpf.stf](testdata/p4_16_samples/lookahead_ubpf.stf)
- [testdata/p4_16_samples/lpm_ubpf.p4](testdata/p4_16_samples/lpm_ubpf.p4)
- [testdata/p4_16_samples/truncate_ubpf.p4](testdata/p4_16_samples/truncate_ubpf.p4)
- [testdata/p4_16_samples/truncate_ubpf.stf](testdata/p4_16_samples/truncate_ubpf.stf)
- [testdata/p4_16_samples_outputs/lpm_ubpf-first.p4](testdata/p4_16_samples_outputs/lpm_ubpf-first.p4)

</details>



This page explains the architecture-specific handlers used in the P4C compiler, focusing on their role in generating control plane APIs through P4Runtime. These handlers are responsible for processing architecture-specific constructs and generating appropriate P4Runtime representations. For information about the general P4Runtime serialization process, see [P4Runtime Serialization](6.1).

## Purpose and Overview

P4 architectures (v1model, PSA, PNA, UBPF) define different extern types, table properties, and control plane constructs. The architecture handler system provides a polymorphic interface for `P4RuntimeSerializer` to process these differences during P4Info generation.

Architecture handlers implement the `P4RuntimeArchHandlerIface` interface [control-plane/p4RuntimeArchHandler.h:130-199]() to:
- Collect architecture-specific symbols in the first pass via `collectExternInstance()`, `collectExternFunction()`, `collectTableProperties()`
- Add architecture-specific protobuf messages in the second pass via `addExternInstance()`, `addExternFunction()`, `addTableProperties()`
- Filter architecture-specific annotations via `filterAnnotations()`

### Handler Selection and Registration Flow

```mermaid
flowchart TD
    P4Program["IR::P4Program"] --> analyze["P4RuntimeAnalyzer::analyze()"]
    arch["cstring arch parameter"] --> analyze
    
    analyze --> getBuilder["archHandlerBuilders.at(arch)"]
    getBuilder --> builder["P4RuntimeArchHandlerBuilderIface"]
    
    builder --> V1Builder["V1ModelArchHandlerBuilder::operator()"]
    builder --> PSABuilder["PSAArchHandlerBuilder::operator()"]
    builder --> PNABuilder["PNAArchHandlerBuilder::operator()"]
    builder --> UBPFBuilder["UBPFArchHandlerBuilder::operator()"]
    
    V1Builder --> V1Handler["P4RuntimeArchHandlerV1Model"]
    PSABuilder --> PSAHandler["P4RuntimeArchHandlerPSA"]
    PNABuilder --> PNAHandler["P4RuntimeArchHandlerPNA"]
    UBPFBuilder --> UBPFHandler["P4RuntimeArchHandlerUBPF"]
    
    V1Handler --> pass1["Pass 1: Symbol Collection"]
    PSAHandler --> pass1
    PNAHandler --> pass1
    UBPFHandler --> pass1
    
    pass1 --> pass2["Pass 2: P4Info Generation"]
    pass2 --> p4info["p4::config::v1::P4Info"]
```

Sources: [control-plane/p4RuntimeSerializer.cpp:81-133](), [control-plane/p4RuntimeArchStandard.cpp:139-160](), [control-plane/p4RuntimeArchHandler.h:130-199]()

## P4RuntimeArchHandlerIface Interface

The `P4RuntimeArchHandlerIface` class [control-plane/p4RuntimeArchHandler.h:130-199]() defines the contract for architecture-specific handlers. All implementations must provide these virtual methods:

### Architecture Handler Class Hierarchy

```mermaid
classDiagram
    class P4RuntimeArchHandlerIface {
        <<interface>>
        +getControlPlaneName(IR::Block*) cstring
        +collectTableProperties(P4RuntimeSymbolTableIface*, IR::TableBlock*)
        +collectExternInstance(P4RuntimeSymbolTableIface*, IR::ExternBlock*)
        +collectAssignmentStatement(P4RuntimeSymbolTableIface*, IR::BaseAssignmentStatement*)
        +collectExternMethod(P4RuntimeSymbolTableIface*, P4::ExternMethod*)
        +collectExternFunction(P4RuntimeSymbolTableIface*, P4::ExternFunction*)
        +collectExtra(P4RuntimeSymbolTableIface*)
        +postCollect(P4RuntimeSymbolTableIface&)
        +addTableProperties(P4RuntimeSymbolTableIface&, p4configv1::P4Info*, p4configv1::Table*, IR::TableBlock*)
        +addExternInstance(P4RuntimeSymbolTableIface&, p4configv1::P4Info*, IR::ExternBlock*)
        +addExternFunction(P4RuntimeSymbolTableIface&, p4configv1::P4Info*, P4::ExternFunction*)
        +postAdd(P4RuntimeSymbolTableIface&, p4configv1::P4Info*)
        +addExternEntries(p4v1::WriteRequest*, P4RuntimeSymbolTableIface&, IR::ExternBlock*)
        +filterAnnotations(cstring) bool
        +getJsonPrintOptions() JsonPrintOptions
    }
    
    class P4RuntimeArchHandlerCommon~Arch~ {
        #ReferenceMap* refMap
        #TypeMap* typeMap
        #IR::ToplevelBlock* evaluatedProgram
        #ordered_map~cstring,std::set~cstring~~ actionProfilesRefs
        +collectTableProperties()
        +collectExternInstance()
        +collectExternMethod()
        +addTableProperties()
        +addExternInstance()
        #addActionProfile()
        #addActionSelector()
        #addCounter()
        #addDirectCounter()
        #addMeter()
        #addDirectMeter()
        #addDigest()
    }
    
    P4RuntimeArchHandlerIface <|-- P4RuntimeArchHandlerCommon
    
    class P4RuntimeArchHandlerV1Model {
        +collectExternFunction(symbols, P4::ExternFunction*)
        +addTableProperties(symbols, p4info, table, tableBlock)
        +addExternFunction(symbols, p4info, P4::ExternFunction*)
        -getDigestCall() std::optional~Digest~
        -getSupportsTimeout() bool
    }
    
    P4RuntimeArchHandlerCommon <|-- P4RuntimeArchHandlerV1Model
```

### P4RuntimeArchHandlerIface Method Categories

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| **Collection Phase** | `collectTableProperties()`, `collectExternInstance()`, `collectExternMethod()`, `collectExternFunction()`, `collectAssignmentStatement()`, `collectExtra()` | Populate `P4RuntimeSymbolTableIface` with architecture-specific symbols during first pass |
| **Post-Collection** | `postCollect()` | Perform logic after symbol collection but before P4Info generation |
| **P4Info Generation** | `addTableProperties()`, `addExternInstance()`, `addExternFunction()`, `addExternEntries()` | Add architecture-specific protobuf messages to `p4configv1::P4Info` during second pass |
| **Post-Addition** | `postAdd()` | Perform logic after P4Info generation |
| **Utilities** | `getControlPlaneName()`, `filterAnnotations()`, `getJsonPrintOptions()` | Support methods for naming and filtering |

Sources: [control-plane/p4RuntimeArchHandler.h:130-199]()

### P4RuntimeArchHandlerBuilderIface and Registration

The `P4RuntimeArchHandlerBuilderIface` [control-plane/p4RuntimeSerializer.h:77]() is a functor interface that instantiates architecture-specific handlers.

Standard architecture builders are defined in [control-plane/p4RuntimeArchStandard.cpp:139-160]():
- `V1ModelArchHandlerBuilder` → constructs `P4RuntimeArchHandlerV1Model` [control-plane/p4RuntimeArchStandard.cpp:139-142]()
- `PSAArchHandlerBuilder` → constructs `P4RuntimeArchHandlerPSA` [control-plane/p4RuntimeArchStandard.cpp:144-147]()
- `PNAArchHandlerBuilder` → constructs `P4RuntimeArchHandlerPNA` [control-plane/p4RuntimeArchStandard.cpp:149-152]()
- `UBPFArchHandlerBuilder` → constructs `P4RuntimeArchHandlerUBPF` [control-plane/p4RuntimeArchStandard.cpp:154-157]()

The `P4RuntimeSerializer` singleton maintains a registry `archHandlerBuilders` [control-plane/p4RuntimeSerializer.h:131-132]() mapping architecture names to builders. Architectures register via `P4RuntimeSerializer::registerArch()` [control-plane/p4RuntimeSerializer.h:85-86]().

Sources: [control-plane/p4RuntimeSerializer.h:77-133](), [control-plane/p4RuntimeArchStandard.cpp:139-160]()

## Two-Pass Serialization with Architecture Handlers

The serialization logic uses the architecture handler to process target-specific constructs in two distinct passes.

### Pass 1: Symbol Collection
During Pass 1, the handler's `collect*()` methods populate the `P4RuntimeSymbolTableIface` [control-plane/p4RuntimeArchHandler.h:100-119]() by:
- Calling `symbols->add()` to register symbols by type [control-plane/p4RuntimeArchHandler.h:104-107]().
- Collecting architecture-specific externs like digests, counters, and meters.
- Identifying table properties that refer to control-plane objects.

### Pass 2: P4Info Generation
During Pass 2, the handler's `add*()` methods generate protobuf messages by:
- Creating `p4configv1::Table`, `p4configv1::Counter`, `p4configv1::Meter`, etc [control-plane/p4RuntimeArchHandler.h:161-174]().
- Calling `Helpers::setPreamble()` to set id, name, alias, and annotations [control-plane/p4RuntimeSerializer.cpp:67]().
- Packing architecture-specific data into the `p4::config::v1::P4Info` message.

Sources: [control-plane/p4RuntimeArchHandler.h:100-199](), [control-plane/p4RuntimeSerializer.cpp:63-71]()

## Standard Architecture Handler Implementations

### P4RuntimeArchHandlerV1Model
The `P4RuntimeArchHandlerV1Model` class specializes for the v1model architecture by overriding:

- `collectExternFunction()`: Calls `getDigestCall()` to detect `digest<T>()` calls [control-plane/p4RuntimeArchStandard.cpp:37-41]().
- `addTableProperties()`: Sets `idle_timeout_behavior` based on the `support_timeout` table property [control-plane/p4RuntimeArchStandard.cpp:43-55]().
- `addExternFunction()`: Adds digests to `p4configv1::P4Info` [control-plane/p4RuntimeArchStandard.cpp:57-62]().

The `getDigestCall()` method [control-plane/p4RuntimeArchStandard.cpp:66-112]() extracts:
- Type argument `T` from the `digest<T>(receiver, fields)` call.
- Control plane name from `T::controlPlaneName()` or auto-generates a name.
- `P4DataTypeSpec` via `TypeSpecConverter::convert()` [control-plane/p4RuntimeArchStandard.cpp:107]().

The `getSupportsTimeout()` method [control-plane/p4RuntimeArchStandard.cpp:116-136]() checks the `support_timeout` property defined in `P4V1::V1Model::instance.tableAttributes.supportTimeout.name`.

Sources: [control-plane/p4RuntimeArchStandard.cpp:31-137]()

## Architecture-Specific Traits System

The traits system [control-plane/p4RuntimeArchStandard.h:31-161]() parameterizes architecture-specific names and semantics using template specialization.

### Traits and Architecture Parameters

```mermaid
classDiagram
    class Arch {
        <<enumeration>>
        V1MODEL
        PSA
        PNA
        V1MODEL2020
    }
    
    class CounterlikeTraits~CounterExtern_Arch~ {
        <<specialization>>
        +name() cstring$
        +directPropertyName() cstring$
        +typeName() cstring$
        +directTypeName() cstring$
        +sizeParamName() cstring$
        +mapUnitName(cstring) CounterSpec::Unit$
        +indexTypeParamIdx() std::optional_size_t_$
    }
```

### CounterlikeTraits Specializations
The `CounterlikeTraits` template is specialized for each architecture's counters and meters:

| Trait Method | V1Model Counter [control-plane/p4RuntimeArchStandard.h:65-84]() | PSA Counter [control-plane/p4RuntimeArchStandard.h:110-129]() |
|-------------|----------------|-------------|
| `name()` | `"counter"` | `"counter"` |
| `directPropertyName()` | `counters.name` (v1model) | `"psa_direct_counter"` |
| `typeName()` | `counter.name` (v1model) | `"Counter"` |
| `directTypeName()` | `directCounter.name` (v1model) | `"DirectCounter"` |
| `sizeParamName()` | `"size"` | `"n_counters"` |
| `indexTypeParamIdx()` | `std::nullopt` | `1` |

Sources: [control-plane/p4RuntimeArchStandard.h:63-161]()

## Handling Architecture-Specific Types

The `TypeSpecConverter` [control-plane/typeSpecConverter.h:37-81]() works with architecture handlers to convert P4 types to P4Runtime type specifications.

- `TypeSpecConverter::convert()`: Generates the appropriate `p4.P4DataTypeSpec` message for a given IR type [control-plane/typeSpecConverter.h:77-80]().
- `hasTranslationAnnotation()`: Detects and parses `@p4runtime_translation` annotations for user-defined types [control-plane/typeSpecConverter.h:99]().
- `getTypeName()`: Returns a `cstring` for use as `type_name` for `Type_Newtype` [control-plane/typeSpecConverter.h:103]().

The converter handles base types (bits, bools), named types (structs, headers, enums), and `Type_Newtype` chains [control-plane/typeSpecConverter.cpp:91-154]().

Sources: [control-plane/typeSpecConverter.h:37-105](), [control-plane/typeSpecConverter.cpp:91-154]()

## Testing Architecture Handlers

The P4C codebase includes tests for architecture handlers to verify their functionality. The `P4Runtime` test fixture [test/gtest/p4runtime.cpp:94]() uses `createP4RuntimeTestCase` to validate:

- **Id Assignment**: Verifies `@id` annotations and auto-allocation for tables and actions [test/gtest/p4runtime.cpp:96-182]().
- **Match Fields**: Validates the conversion of match types (exact, ternary, etc.) to P4Info [test/gtest/p4runtime.cpp:193-203]().
- **Annotations**: Ensures annotations are correctly parsed and serialized [test/gtest/p4runtime.cpp:59-73]().

Sources: [test/gtest/p4runtime.cpp:59-203]()

---

# Page: Compiler Infrastructure

# Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CPPLINT.cfg](CPPLINT.cfg)
- [backends/bmv2/common/options.h](backends/bmv2/common/options.h)
- [backends/bmv2/pna_nic/options.cpp](backends/bmv2/pna_nic/options.cpp)
- [backends/bmv2/portable_common/options.cpp](backends/bmv2/portable_common/options.cpp)
- [backends/bmv2/psa_switch/options.h](backends/bmv2/psa_switch/options.h)
- [backends/bmv2/simple_switch/options.h](backends/bmv2/simple_switch/options.h)
- [backends/dpdk/options.cpp](backends/dpdk/options.cpp)
- [backends/ebpf/ebpfOptions.cpp](backends/ebpf/ebpfOptions.cpp)
- [backends/ebpf/ebpfOptions.h](backends/ebpf/ebpfOptions.h)
- [backends/tofino/bf-p4c/bf-p4c-options.cpp](backends/tofino/bf-p4c/bf-p4c-options.cpp)
- [backends/tofino/bf-p4c/bf-p4c-options.h](backends/tofino/bf-p4c/bf-p4c-options.h)
- [cmake/BDWGC.cmake](cmake/BDWGC.cmake)
- [cmake/config.h.cmake](cmake/config.h.cmake)
- [frontends/common/options.cpp](frontends/common/options.cpp)
- [frontends/common/options.h](frontends/common/options.h)
- [frontends/common/parseInput.cpp](frontends/common/parseInput.cpp)
- [frontends/common/parseInput.h](frontends/common/parseInput.h)
- [frontends/common/parser_options.cpp](frontends/common/parser_options.cpp)
- [frontends/common/parser_options.h](frontends/common/parser_options.h)
- [ir/configuration.h](ir/configuration.h)
- [ir/id.h](ir/id.h)
- [ir/pass_manager.cpp](ir/pass_manager.cpp)
- [ir/pass_manager.h](ir/pass_manager.h)
- [lib/alloc_trace.cpp](lib/alloc_trace.cpp)
- [lib/alloc_trace.h](lib/alloc_trace.h)
- [lib/backtrace_exception.cpp](lib/backtrace_exception.cpp)
- [lib/backtrace_exception.h](lib/backtrace_exception.h)
- [lib/big_int.h](lib/big_int.h)
- [lib/big_int_util.cpp](lib/big_int_util.cpp)
- [lib/big_int_util.h](lib/big_int_util.h)
- [lib/bitops.h](lib/bitops.h)
- [lib/bitrange.h](lib/bitrange.h)
- [lib/bitvec.cpp](lib/bitvec.cpp)
- [lib/bitvec.h](lib/bitvec.h)
- [lib/bug_helper.h](lib/bug_helper.h)
- [lib/compile_context.cpp](lib/compile_context.cpp)
- [lib/compile_context.h](lib/compile_context.h)
- [lib/crash.cpp](lib/crash.cpp)
- [lib/cstring.cpp](lib/cstring.cpp)
- [lib/cstring.h](lib/cstring.h)
- [lib/error.h](lib/error.h)
- [lib/error_catalog.cpp](lib/error_catalog.cpp)
- [lib/error_catalog.h](lib/error_catalog.h)
- [lib/error_helper.h](lib/error_helper.h)
- [lib/error_message.cpp](lib/error_message.cpp)
- [lib/error_message.h](lib/error_message.h)
- [lib/error_reporter.h](lib/error_reporter.h)
- [lib/exceptions.h](lib/exceptions.h)
- [lib/gc.cpp](lib/gc.cpp)
- [lib/gc.h](lib/gc.h)
- [lib/hash.cpp](lib/hash.cpp)
- [lib/hash.h](lib/hash.h)
- [lib/indent.cpp](lib/indent.cpp)
- [lib/indent.h](lib/indent.h)
- [lib/log.cpp](lib/log.cpp)
- [lib/log.h](lib/log.h)
- [lib/ltbitmatrix.h](lib/ltbitmatrix.h)
- [lib/match.cpp](lib/match.cpp)
- [lib/match.h](lib/match.h)
- [lib/n4.h](lib/n4.h)
- [lib/options.cpp](lib/options.cpp)
- [lib/options.h](lib/options.h)
- [lib/safe_vector.h](lib/safe_vector.h)
- [lib/set.h](lib/set.h)
- [lib/sourceCodeBuilder.h](lib/sourceCodeBuilder.h)
- [lib/stringify.cpp](lib/stringify.cpp)
- [lib/stringify.h](lib/stringify.h)
- [lib/symbitmatrix.h](lib/symbitmatrix.h)
- [test/gtest/bitvec_test.cpp](test/gtest/bitvec_test.cpp)
- [test/gtest/cstring.cpp](test/gtest/cstring.cpp)
- [test/gtest/hash.cpp](test/gtest/hash.cpp)
- [testdata/p4_16_errors_outputs/issue2373.p4-stderr](testdata/p4_16_errors_outputs/issue2373.p4-stderr)
- [testdata/p4_16_samples/noWarn-unknown-diagnostic.p4](testdata/p4_16_samples/noWarn-unknown-diagnostic.p4)
- [testdata/p4_16_samples_outputs/extract_for_header_union.p4-stderr](testdata/p4_16_samples_outputs/extract_for_header_union.p4-stderr)
- [testdata/p4_16_samples_outputs/issue1406.p4-stderr](testdata/p4_16_samples_outputs/issue1406.p4-stderr)
- [testdata/p4_16_samples_outputs/issue4796.p4-stderr](testdata/p4_16_samples_outputs/issue4796.p4-stderr)
- [testdata/p4_16_samples_outputs/issue823.p4-stderr](testdata/p4_16_samples_outputs/issue823.p4-stderr)
- [testdata/p4_16_samples_outputs/noMatch.p4-stderr](testdata/p4_16_samples_outputs/noMatch.p4-stderr)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-first.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-first.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-frontend.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-frontend.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-midend.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-midend.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4-stderr](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4-stderr)
- [testdata/p4_16_samples_outputs/reject.p4-stderr](testdata/p4_16_samples_outputs/reject.p4-stderr)
- [testdata/p4_16_samples_outputs/unreachable-accept.p4-stderr](testdata/p4_16_samples_outputs/unreachable-accept.p4-stderr)
- [tools/cpplint.diff](tools/cpplint.diff)
- [tools/cpplint.py](tools/cpplint.py)

</details>



## Purpose and Scope

This page documents the core compiler infrastructure that underpins the P4C compiler. This includes the command-line options processing system, error reporting and diagnostic infrastructure, compilation context management, and fundamental utility libraries for memory management, data structures, and logging.

For information about the compiler driver that wraps these components, see [Compiler Driver](#7.1). For details on specific subsystems, see [Command Line Options](#7.2), [Error Handling](#7.3), and [Core Utilities](#7.4).

## Infrastructure Architecture

The compiler infrastructure provides foundational services used throughout the compilation pipeline. The following diagram shows the major components and their relationships:

Title: Core Infrastructure Component Map
```mermaid
graph TB
    subgraph "Command Line Processing"
        UtilOpts["Util::Options<br/>lib/options.h"]
        ParserOpts["ParserOptions<br/>frontends/common/parser_options.h"]
        CompilerOpts["CompilerOptions<br/>frontends/common/options.h"]
    end
    
    subgraph "Compilation Context"
        CompileCtx["BaseCompileContext<br/>lib/compile_context.h"]
        P4CCtx["P4CContext<br/>frontends/common/parser_options.h"]
        CtxStack["CompileContextStack<br/>lib/compile_context.h"]
    end
    
    subgraph "Error Reporting"
        ErrorRep["ErrorReporter<br/>lib/error_reporter.h"]
        DiagAction["DiagnosticAction<br/>lib/error_reporter.h"]
        ErrorCat["ErrorCatalog<br/>lib/error_catalog.h"]
        ErrorMsg["ErrorMessage<br/>lib/error_message.h"]
    end
    
    subgraph "Pass Management"
        PassMgr["PassManager<br/>ir/pass_manager.h"]
        DebugHook["DebugHook<br/>ir/pass_manager.h"]
    end
    
    subgraph "Core Utilities"
        GC["Memory Management<br/>lib/gc.h"]
        Bitvec["bitvec<br/>lib/bitvec.h"]
        Logging["Log::Detail<br/>lib/log.h"]
        Crash["Crash Handling<br/>lib/crash.cpp"]
        CString["cstring<br/>lib/cstring.h"]
    end
    
    UtilOpts --> ParserOpts
    ParserOpts --> CompilerOpts
    
    CompilerOpts --> P4CCtx
    CompileCtx --> P4CCtx
    P4CCtx --> CtxStack
    
    P4CCtx --> ErrorRep
    ErrorRep --> DiagAction
    ErrorRep --> ErrorCat
    ErrorRep --> ErrorMsg
    
    ParserOpts --> DebugHook
    PassMgr --> DebugHook
    
    ErrorRep -.uses.-> Logging
    PassMgr -.uses.-> GC
    PassMgr -.uses.-> Logging
```

**Sources:** [frontends/common/options.h:31-106](), [frontends/common/parser_options.h:40-110](), [lib/options.h:34-125](), [lib/compile_context.h:26-87](), [lib/error_reporter.h:28-180](), [ir/pass_manager.h:34-126](), [lib/gc.h:17-34](), [lib/bitvec.h:120-646](), [lib/log.h:34-104]()

## Options System Architecture

The options system provides a hierarchical framework for command-line argument processing. The base `Util::Options` class defines the registration and processing machinery, while derived classes add domain-specific options.

Title: Options Registration and Processing Flow
```mermaid
graph TB
    subgraph "Options Class Hierarchy"
        UtilOptions["Util::Options"]
        ParserOptions["ParserOptions"]
        CompilerOptions["CompilerOptions"]
    end
    
    subgraph "Option Processing Flow"
        Register["registerOption()<br/>lib/options.cpp:27"]
        Process["process(argc, argv)<br/>lib/options.cpp:115"]
        Validate["validateOptions()<br/>lib/options.h:103"]
    end
    
    subgraph "Option Components"
        OptStruct["Option struct<br/>option, argName, description"]
        Processor["OptionProcessor<br/>std::function callback"]
    end
    
    UtilOptions --> ParserOptions
    ParserOptions --> CompilerOptions
    
    Register --> OptStruct
    OptStruct --> Processor
    
    Process --> Validate
```

**Key Classes and Methods:**

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Util::Options` | Base options framework | `registerOption()`, `process()`, `validateOptions()` |
| `ParserOptions` | Frontend-specific options | `preprocess()`, `dumpPass()`, `getDebugHook()` |
| `CompilerOptions` | Midend/backend options | `controlPlaneAPIGenEnabled()`, `optimizationLevel` |

The `registerOption()` method at [lib/options.cpp:27-45]() takes an option string (e.g., `--help`), optional argument name, processor callback, and description. The `CompilerOptions` class at [frontends/common/options.cpp:23-228]() registers high-level flags like `--target`, `--arch`, and `--p4runtime-files`.

**Sources:** [lib/options.h:34-125](), [lib/options.cpp:23-177](), [frontends/common/parser_options.h:40-110](), [frontends/common/parser_options.cpp:62-522](), [frontends/common/options.h:31-106](), [frontends/common/options.cpp:23-228]()

## Compilation Context Management

The compilation context system provides a stack-based mechanism for maintaining compiler state and configuration. Each compilation unit can have its own context containing options, error reporter, and other state.

The `P4CContext::get()` static method at [frontends/common/parser_options.cpp:523]() retrieves the current context from the top of the `CompileContextStack`. The `P4CContextWithOptions<OptionsType>` template at [frontends/common/parser_options.h:170-185]() provides a convenient way to create contexts with specific option types.

**Sources:** [lib/compile_context.h:26-87](), [frontends/common/parser_options.h:114-205](), [frontends/common/parser_options.cpp:523-538]()

## Error Reporting System

The error reporting system provides comprehensive diagnostic management with support for filtering, severity control, and source location tracking.

**Diagnostic Action Flow:**

The `ErrorReporter::diagnose()` method at [lib/error_reporter.h:129-160]() is the central diagnostic sink. It:

1. Resolves the diagnostic action using `DiagnosticAction` [lib/error_reporter.h:28-33]()
2. Checks if the error was already reported using `error_reported()` [lib/error_reporter.h:67-71]()
3. Updates counters (`errorCount`, `warningCount`, `infoCount`)
4. Formats the message using `error_helper()` and `boost::format`
5. Emits the message via `emit_message()` [lib/error_reporter.h:53-61]()
6. Aborts if `errorCount > maxErrorCount` [lib/error_reporter.h:158-159]()

**Error Type System:**

The error catalog at [lib/error_catalog.h]() provides typed error codes (e.g., `ErrorType::ERR_INVALID`, `ErrorType::WARN_DEPRECATED`). Each error type is managed by the `ErrorCatalog` [lib/error_catalog.h:34]().

**Sources:** [lib/error_reporter.h:40-274](), [lib/error.h:19-191](), [lib/error_catalog.h](), [lib/error_message.h](), [lib/error_helper.h]()

## Pass Management and Debug Hooks

The pass manager integrates with the infrastructure to provide debugging capabilities through configurable hooks. The `DebugHook` type is defined at [ir/pass_manager.h:36-38]() as a callback invoked after each pass.

The `PassManager::runDebugHooks()` method at [ir/pass_manager.cpp:145-147]() invokes all registered hooks after each pass completes. The `ParserOptions::dumpPass()` method at [frontends/common/parser_options.cpp:459-501]() implements the standard debug hook that matches the pass name against `--top4` regex patterns and dumps the IR to a file.

**Sources:** [ir/pass_manager.h:34-126](), [ir/pass_manager.cpp:62-122](), [frontends/common/parser_options.h:50](), [frontends/common/parser_options.cpp:459-521]()

## Core Utility Libraries

### Memory Management (Boehm GC)

The compiler uses the Boehm-Demers-Weiser conservative garbage collector for automatic memory management. GC-aware allocation is handled by overriding `operator new` at [lib/gc.cpp:79-139](). The system maintains an `emergency_pool` at [lib/gc.cpp:57]() to allow error reporting even during memory exhaustion.

### Bit Vector Operations (`bitvec`)

The `bitvec` class provides efficient bit manipulation with automatic size expansion. It uses a union at [lib/bitvec.h:122-125]() to store a single `uintptr_t` inline or a pointer to a heap-allocated array for larger vectors. Key operations include `setbit()` [lib/bitvec.h:272](), `getbit()` [lib/bitvec.h:268](), and bitwise operators.

### Interned Strings (`cstring`)

The `cstring` class at [lib/cstring.h:85]() represents an immutable, interned string. Interning allows for O(1) equality comparison via pointer comparison. Strings are stored in a global `cache()` [lib/cstring.cpp:172]() and are never freed during the program lifetime [lib/cstring.h:55-56]().

### Logging Infrastructure

The logging system provides per-file verbosity control. The `LOGN` macros (e.g., `LOG1` at [lib/log.h:121]()) check if logging is enabled for the current file and level using `fileLogLevelIsAtLeast()` [lib/log.h:83](). It supports automatic indentation via `indent_t` [lib/log.h:27]().

**Sources:** [lib/gc.cpp:16-336](), [lib/bitvec.h:120-689](), [lib/cstring.h:32-74](), [lib/cstring.cpp:172-212](), [lib/log.h:34-209](), [lib/crash.cpp:16-346]()

---

For detailed information on specific infrastructure components, refer to the child pages:
- [Compiler Driver](#7.1)
- [Command Line Options](#7.2)
- [Error Handling](#7.3)
- [Core Utilities](#7.4)

---

# Page: Compiler Driver

# Compiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/tofino/bf-p4c/driver/barefoot.py](backends/tofino/bf-p4c/driver/barefoot.py)
- [backends/tofino/bf-p4c/driver/p4c.tofino.cfg](backends/tofino/bf-p4c/driver/p4c.tofino.cfg)
- [backends/tofino/bf-p4c/driver/p4c.tofino2.cfg](backends/tofino/bf-p4c/driver/p4c.tofino2.cfg)
- [tools/driver/CMakeLists.txt](tools/driver/CMakeLists.txt)
- [tools/driver/p4c.in](tools/driver/p4c.in)
- [tools/driver/p4c_src/__init__.py](tools/driver/p4c_src/__init__.py)
- [tools/driver/p4c_src/config.py](tools/driver/p4c_src/config.py)
- [tools/driver/p4c_src/driver.py](tools/driver/p4c_src/driver.py)
- [tools/driver/p4c_src/main.py](tools/driver/p4c_src/main.py)
- [tools/driver/p4c_src/p4c.bmv2.cfg](tools/driver/p4c_src/p4c.bmv2.cfg)
- [tools/driver/p4c_src/p4c.dpdk.cfg](tools/driver/p4c_src/p4c.dpdk.cfg)
- [tools/driver/p4c_src/p4c.ebpf.cfg](tools/driver/p4c_src/p4c.ebpf.cfg)
- [tools/driver/p4c_src/setup.cfg](tools/driver/p4c_src/setup.cfg)
- [tools/driver/p4c_src/setup.cfg___for_pycodestyle](tools/driver/p4c_src/setup.cfg___for_pycodestyle)
- [tools/driver/p4c_src/util.py](tools/driver/p4c_src/util.py)
- [tools/driver/test_scripts/driver_inputs_test_1](tools/driver/test_scripts/driver_inputs_test_1)
- [tools/driver/test_scripts/driver_inputs_test_1___one_bad_pathname.bash](tools/driver/test_scripts/driver_inputs_test_1___one_bad_pathname.bash)
- [tools/driver/test_scripts/driver_inputs_test_2](tools/driver/test_scripts/driver_inputs_test_2)
- [tools/driver/test_scripts/driver_inputs_test_2___two_bad_pathnames.bash](tools/driver/test_scripts/driver_inputs_test_2___two_bad_pathnames.bash)
- [tools/driver/test_scripts/driver_inputs_test_3](tools/driver/test_scripts/driver_inputs_test_3)
- [tools/driver/test_scripts/driver_inputs_test_3___three_bad_pathnames.bash](tools/driver/test_scripts/driver_inputs_test_3___three_bad_pathnames.bash)
- [tools/driver/test_scripts/driver_inputs_test_4](tools/driver/test_scripts/driver_inputs_test_4)
- [tools/driver/test_scripts/driver_inputs_test_4___two_good_pathnames___check_for_no_misleading_error_messages.bash](tools/driver/test_scripts/driver_inputs_test_4___two_good_pathnames___check_for_no_misleading_error_messages.bash)
- [tools/driver/test_scripts/driver_inputs_test___shared_code.bash](tools/driver/test_scripts/driver_inputs_test___shared_code.bash)

</details>



The P4C compiler driver is a Python-based wrapper that provides a unified command-line interface (CLI) for the P4 toolchain. It manages the orchestration of multiple compilation stages—including preprocessing, frontend/midend processing, and target-specific backend code generation—across various architectures like BMv2, eBPF, and DPDK.

## Overview

The driver acts as a "traffic controller," translating user-provided CLI arguments into specific sequences of external tool calls (like `cc` for preprocessing) and internal compiler binary calls (like `p4c-bm2-ss`). It handles environment discovery for both installed and developer builds, ensuring that include paths and binaries are correctly located.

```mermaid
flowchart TB
    User["User CLI Input"] --> Driver["P4C Driver (p4c.in / main.py)"]
    Driver --> BackendSelection["Backend Selection (config.py)"]
    BackendSelection --> Backend["Selected Backend (e.g., BMV2Backend)"]
    Backend --> Commands["Command Execution (driver.py)"]
    
    subgraph Toolchain
        Commands --> |"cc -E"| Preprocessor["C Preprocessor"]
        Commands --> |"p4c-*"| CompilerExe["P4C Backend Binary"]
        Commands --> |"as"| Assembler["Target Assembler"]
    end
    
    ConfigFiles["Target Configs (.cfg)"] -.-> |"exec()"| BackendSelection
    EnvVars["Env: P4C_16_INCLUDE_PATH"] --> Driver
```

*Diagram: Overall Architecture of the P4C Compiler Driver*

Sources: [tools/driver/p4c.in:7-45](), [tools/driver/p4c_src/main.py:131-260](), [tools/driver/p4c_src/driver.py:15-45]()

## Driver Components

The driver implementation is partitioned into a core logic library and target-specific configuration files.

### Core Classes and Logic
- **`main.py`**: Contains the `main()` function which initializes the `argparse.ArgumentParser` and iterates through loaded targets to find a match for the user's `-b` (target) and `-a` (arch) flags [tools/driver/p4c_src/main.py:131-425]().
- **`BackendDriver`**: The base class defined in `driver.py`. it maintains a dictionary of `_commands` and a list of `_commandsEnabled` to track what needs to run (e.g., 'preprocessor', 'compiler', 'assembler') [tools/driver/p4c_src/driver.py:15-45]().
- **`Config`**: Located in `config.py`, this class uses Python's `exec()` to dynamically load backend definitions from `.cfg` files at runtime [tools/driver/p4c_src/config.py:10-48]().

### Data Flow and Entity Mapping
The following diagram maps the logical driver components to their specific code entities.

```mermaid
classDiagram
    class MainModule ["main.py"] {
        +main()
        +add_developer_options(parser)
    }
    
    class BackendDriver ["driver.py: BackendDriver"] {
        +target: string
        +arch: string
        +commands: dict
        +add_command(name, cmd)
        +add_command_option(name, opt)
        +run()
    }
    
    class ConfigLoader ["config.py: Config"] {
        +target: list
        +load_from_config(path, argParser)
    }
    
    class TargetConfig ["p4c.bmv2.cfg"] {
        +BMV2Backend(target, arch, argParser)
    }

    MainModule --> ConfigLoader : uses to load .cfg files
    ConfigLoader --> TargetConfig : compiles/executes
    TargetConfig --|> BackendDriver : inherits from
```

*Diagram: Bridge between Driver Logic and Code Entities*

Sources: [tools/driver/p4c_src/main.py:16-17](), [tools/driver/p4c_src/driver.py:15-28](), [tools/driver/p4c_src/config.py:10-21]()

## Execution Flow

The driver follows a strict sequence to transform source P4 into target artifacts.

1. **Environment Setup**: `p4c.in` (the template for the `p4c` executable) determines if it is running in `DEVELOPER` or `INSTALLED` mode to set `P4C_BIN_DIR` and include paths [tools/driver/p4c.in:12-36]().
2. **Target Registration**: The driver searches `P4C_CFG_PATH` for `.cfg` files. Each file instantiates a `BackendDriver` subclass and appends it to `config.target` [tools/driver/p4c_src/config.py:21-25]().
3. **Command Configuration**: Once a target is selected, `process_command_line_options` is called to populate command-specific arguments (e.g., adding `-D` macros to both preprocessor and compiler) [tools/driver/p4c_src/driver.py:106-180]().
4. **Subprocess Execution**: The `run()` method iterates through `_commandsEnabled`, calling `runCmd()` for each. This uses `subprocess.Popen` to execute the toolchain components [tools/driver/p4c_src/driver.py:246-348]().

```mermaid
sequenceDiagram
    participant CLI as p4c (main.py)
    participant Cfg as Config (config.py)
    participant Bnd as BackendDriver (driver.py)
    participant Sub as Subprocess

    CLI->>Cfg: load_from_config("p4c.bmv2.cfg")
    Cfg->>Bnd: __init__(target, arch)
    CLI->>Bnd: process_command_line_options(opts)
    Bnd->>Bnd: add_command_option("compiler", "--p4v=16")
    CLI->>Bnd: run()
    loop For each enabled command
        Bnd->>Sub: Popen(command_string)
        Sub-->>Bnd: exit_code
    end
```

*Diagram: Driver Execution Sequence*

Sources: [tools/driver/p4c_src/main.py:427-658](), [tools/driver/p4c_src/driver.py:246-289](), [tools/driver/p4c_src/config.py:23-48]()

## Backend Configuration System

Backends are defined in `.cfg` files which are valid Python snippets. This allows backends to perform complex logic during option processing.

### BMv2 Backend Example
The BMv2 configuration (`p4c.bmv2.cfg`) selects different binaries based on the architecture:
- `v1model` -> `p4c-bm2-ss`
- `psa` -> `p4c-bm2-psa`
- `pna` -> `p4c-bm2-pna`

It also forces the preprocessor to output a `.p4i` file, which is then consumed by the compiler stage [tools/driver/p4c_src/p4c.bmv2.cfg:13-56]().

### Tofino (Barefoot) Extension
The Tofino backend provides a specialized `BarefootBackend` in `barefoot.py` that adds complex directory cleaning (`preclean-dirs`) and manifest verification stages [backends/tofino/bf-p4c/driver/barefoot.py:79-136](). It handles hardware-specific variants like `tofino2a0` vs `tofino2m` by passing variant-specific macros to the preprocessor [backends/tofino/bf-p4c/driver/p4c.tofino2.cfg:21-38]().

Sources: [tools/driver/p4c_src/p4c.bmv2.cfg:9-57](), [backends/tofino/bf-p4c/driver/barefoot.py:79-136](), [backends/tofino/bf-p4c/driver/p4c.tofino2.cfg:29-41]()

## Key Functions and Methods

| Function/Method | Location | Purpose |
| :--- | :--- | :--- |
| `add_command` | `driver.py:49` | Registers a tool (e.g., 'compiler') and its base executable path. |
| `add_command_option` | `driver.py:59` | Appends a flag or argument to a specific registered command. |
| `process_command_line_options` | `driver.py:106` | Maps global driver flags (like `-I` or `-D`) to specific tool commands. |
| `runCmd` | `driver.py:246` | Handles the low-level `subprocess` invocation, including signal handling (SIGINT). |
| `load_from_config` | `config.py:23` | Dynamically loads backend classes into the driver's target registry. |

Sources: [tools/driver/p4c_src/driver.py:49-289](), [tools/driver/p4c_src/config.py:23-48]()

---

# Page: Command Line Options

# Command Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/options.h](backends/bmv2/common/options.h)
- [backends/bmv2/pna_nic/options.cpp](backends/bmv2/pna_nic/options.cpp)
- [backends/bmv2/portable_common/options.cpp](backends/bmv2/portable_common/options.cpp)
- [backends/bmv2/psa_switch/options.h](backends/bmv2/psa_switch/options.h)
- [backends/bmv2/simple_switch/options.h](backends/bmv2/simple_switch/options.h)
- [backends/dpdk/options.cpp](backends/dpdk/options.cpp)
- [backends/ebpf/ebpfOptions.cpp](backends/ebpf/ebpfOptions.cpp)
- [backends/ebpf/ebpfOptions.h](backends/ebpf/ebpfOptions.h)
- [backends/tofino/bf-p4c/bf-p4c-options.cpp](backends/tofino/bf-p4c/bf-p4c-options.cpp)
- [backends/tofino/bf-p4c/bf-p4c-options.h](backends/tofino/bf-p4c/bf-p4c-options.h)
- [frontends/common/options.cpp](frontends/common/options.cpp)
- [frontends/common/options.h](frontends/common/options.h)
- [frontends/common/parser_options.cpp](frontends/common/parser_options.cpp)
- [frontends/common/parser_options.h](frontends/common/parser_options.h)
- [lib/options.cpp](lib/options.cpp)
- [lib/options.h](lib/options.h)

</details>



## Purpose and Scope

This document describes the command-line options system in P4C, including the options framework architecture, option registration and processing mechanisms, and the various categories of options available to users. The system provides a hierarchical options infrastructure that backends can extend with target-specific options while maintaining a consistent user interface.

For information about the compiler driver that invokes backends with appropriate options, see [Compiler Driver](#7.1). For error handling mechanisms that options control, see [Error Handling](#7.3).

---

## Options Class Hierarchy

The P4C options system uses a multi-level inheritance hierarchy that allows backends to extend compiler options while reusing common functionality.

### Core Class Structure

```mermaid
classDiagram
    class Util_Options {
        +registerOption(option, argName, processor, description, flags)
        +process(argc, argv) vector~char*~*
        +usage()
        +validateOptions() bool
        #options map~cstring,Option*~
        #remainingOptions vector~char*~
        #binaryName char*
        #message cstring
    }
    
    class ParserOptions {
        +langVersion FrontendVersion
        +preprocessor_options cstring
        +file filesystem_path
        +doNotCompile bool
        +doNotPreprocess bool
        +top4 vector~cstring~
        +dumpFolder filesystem_path
        +disabledAnnotations set~cstring~
        +preprocess() PreprocessorResult
        +getIncludePath() char*
        +isv1() bool
        +getDebugHook() DebugHook
    }
    
    class CompilerOptions {
        +excludeFrontendPasses bool
        +excludeMidendPasses bool
        +passesToExcludeFrontend vector~cstring~
        +passesToExcludeMidend vector~cstring~
        +dumpJsonFile filesystem_path
        +p4RuntimeFiles cstring
        +p4RuntimeFormat P4RuntimeFormat
        +prettyPrintFile filesystem_path
        +target cstring
        +arch cstring
        +optimizationLevel int
        +controlPlaneAPIGenEnabled() bool
    }
    
    class EbpfOptions {
        +outputFile filesystem_path
        +generateToXDP bool
        +emitTraceMessages bool
        +xdp2tcMode XDP2TC
    }

    class BMV2Options {
        +emitExterns bool
        +outputFile filesystem_path
        +loadIRFromJson bool
    }
    
    Util_Options <|-- ParserOptions
    ParserOptions <|-- CompilerOptions
    CompilerOptions <|-- EbpfOptions
    CompilerOptions <|-- BMV2Options
    CompilerOptions <|-- DpdkOptions
```

**Sources:** [lib/options.h:34-125](), [frontends/common/parser_options.h:40-110](), [frontends/common/options.h:31-106](), [backends/ebpf/ebpfOptions.h:26-70](), [backends/bmv2/common/options.h:18-53]()

---

## Option Registration and Processing

Options are registered declaratively using lambda functions that process option arguments. The system supports various option types including flags, options with required arguments, and options with optional arguments.

### Registration Mechanism

The `registerOption` function stores option definitions in a map and maintains insertion order for help display.

```mermaid
graph TB
    subgraph "Option Registration [lib/options.cpp:16-34]"
        RegOpt["registerOption()"]
        OptStruct["Option struct"]
        OptMap["options map&lt;cstring, Option*&gt;"]
        OptOrder["optionOrder vector"]
    end
    
    subgraph "Option Structure [lib/options.h:58-64]"
        OptOption["option: cstring"]
        OptArgName["argName: char*"]
        OptProc["processor: OptionProcessor"]
        OptDesc["description: char*"]
        OptFlags["flags: OptionFlags"]
    end
    
    subgraph "Option Flags [lib/options.h:36-49]"
        FlagDefault["Default = 0"]
        FlagHide["Hide = 1 &lt;&lt; 0"]
        FlagOptArg["OptionalArgument = 1 &lt;&lt; 1"]
    end
    
    RegOpt --> OptStruct
    OptStruct --> OptMap
    OptStruct --> OptOrder
    
    OptStruct --> OptOption
    OptStruct --> OptArgName
    OptStruct --> OptProc
    OptStruct --> OptDesc
    OptStruct --> OptFlags
    
    OptFlags --> FlagDefault
    OptFlags --> FlagHide
    OptFlags --> FlagOptArg
```

**Sources:** [lib/options.h:36-64](), [lib/options.cpp:16-34]()

### Option Processing Flow

The `process_options` method iterates through `argv`, matching strings against registered options and executing their processors.

```mermaid
sequenceDiagram
    participant Main as main()
    participant Opts as Options::process()
    participant ProcOpts as process_options()
    participant Validate as validateOptions()
    participant Processor as OptionProcessor (Lambda)
    
    Main->>Opts: process(argc, argv)
    Opts->>Opts: Set binaryName, compileCommand, buildDate
    Opts->>ProcOpts: process_options(argc, argv)
    
    loop For each argument [lib/options.cpp:58-110]
        ProcOpts->>ProcOpts: Parse option string
        alt Option found
            ProcOpts->>ProcOpts: Extract argument if needed
            ProcOpts->>Processor: processor(arg)
            Processor-->>ProcOpts: success status
        else Not an option
            ProcOpts->>ProcOpts: Add to remainingOptions
        end
    end
    
    ProcOpts->>Validate: validateOptions()
    Validate-->>ProcOpts: bool
    ProcOpts-->>Opts: remainingOptions or nullptr
    Opts-->>Main: remainingOptions or nullptr
```

**Sources:** [lib/options.cpp:38-55](), [lib/options.cpp:57-119]()

---

## Parser Options

`ParserOptions` handles frontend-specific options including preprocessor configuration and language standard selection.

### Language and Preprocessing Options

| Option | Argument | Description | File:Line |
|--------|----------|-------------|-----------|
| `--std` | `{p4-14\|p4-16}` | Specify P4 language version to compile | [frontends/common/parser_options.cpp:181-193]() |
| `-I` | `path` | Add include path (passed to preprocessor) | [frontends/common/parser_options.cpp:81-86]() |
| `-D` | `arg=value` | Define macro (passed to preprocessor) | [frontends/common/parser_options.cpp:88-93]() |
| `-E` | None | Preprocess only, do not compile | [frontends/common/parser_options.cpp:102-107]() |
| `--nocpp` | None | Skip preprocessing, assume input is preprocessed | [frontends/common/parser_options.cpp:195-200]() |

### Include Path Resolution

The compiler looks for standard headers (like `core.p4`) in paths determined at build time or via environment variables.

```mermaid
graph TB
    subgraph "Include Path Resolution [frontends/common/parser_options.cpp:30-45]"
        EnvVar["Env Vars: P4C_16_INCLUDE_PATH"]
        PkgData["CONFIG_PKGDATADIR / p4include"]
        RelPath["Relative: ../p4include"]
    end
    
    subgraph "Backend Specifics [backends/dpdk/options.cpp:33-42]"
        DpdkInc["p4include/dpdk"]
    end
    
    EnvVar --> Final["Final -I Flags"]
    PkgData --> Final
    DpdkInc --> Final
```

**Sources:** [frontends/common/parser_options.cpp:30-45](), [backends/dpdk/options.cpp:33-42]()

---

## Compiler Options

`CompilerOptions` extends `ParserOptions` with midend and backend control, P4Runtime generation, and optimization levels.

### Pass Control and Debugging

Users can manipulate the pass pipeline using these options:

| Option | Argument | Description |
|--------|----------|-------------|
| `--excludeFrontendPasses` | `pass1,pass2` | Skip specific frontend passes |
| `--listFrontendPasses` | None | List all frontend pass names and exit |
| `--toJSON` | `file` | Dump IR after midend as JSON |
| `--pp` | `file` | Pretty-print program to file |

**Sources:** [frontends/common/options.cpp:24-44](), [frontends/common/options.cpp:56-82]()

### P4Runtime Generation

The P4Runtime options control the generation of control-plane API descriptions.

```mermaid
graph LR
    subgraph "P4Runtime Options [frontends/common/options.cpp:84-136]"
        Files["--p4runtime-files"]
        Entries["--p4runtime-entries-files"]
        Format["--p4runtime-format"]
    end
    
    subgraph "Output Types"
        P4Info[".txt / .json / .bin P4Info"]
        StaticEntries["Static Table Entries"]
    end
    
    Files --> P4Info
    Entries --> StaticEntries
```

**Sources:** [frontends/common/options.cpp:84-136](), [frontends/common/options.h:99-105]()

### Optimization Control

| Option | Effect | Source |
|--------|--------|--------|
| `-O0` | Optimization level 0 | [frontends/common/options.cpp:165]() |
| `-Og` | Optimize for debuggability | [frontends/common/options.cpp:166-169]() |
| `-Oz` | Optimize for code size | [frontends/common/options.cpp:170-173]() |
| `--loopsUnroll` | Unroll parser loops in midend | [frontends/common/options.cpp:152-157]() |

---

## Backend-Specific Extensions

Backends typically subclass `CompilerOptions` to add target-specific flags.

### eBPF Backend Options
The eBPF backend adds options for XDP generation and tracing.

*   `-o <file>`: Write output to file.
*   `--trace`: Generate tracing messages.
*   `--xdp`: Generate program for XDP hook.
*   `--xdp2tc <mode>`: Mode for passing metadata (meta, head, cpumap).

**Sources:** [backends/ebpf/ebpfOptions.cpp:25-103]()

### Tofino (BFN) Options
The Tofino backend includes hardware-specific constraints like power budgeting.

*   `--display-power-budget`: Display MAU power summary.
*   `--set-max-power <arg>`: Set maximum allowed power.
*   `--stage-alloc`: Write out PHV allocation results.

**Sources:** [backends/tofino/bf-p4c/bf-p4c-options.cpp:97-205]()

---

## Compile Context Integration

The options system is tied to the `P4CContext`, which provides a global way to access options and error reporting within the compiler passes.

```mermaid
classDiagram
    class P4CContext {
        <<abstract>>
        +options() ParserOptions&
        +getConfig() P4CConfiguration&
        +setDiagnosticAction(diag, action)
    }
    
    class P4CContextWithOptions~T~ {
        +optionsInstance T
        +options() T&
    }
    
    class CompileContextStack {
        +top() ContextType&
    }
    
    P4CContext <|-- P4CContextWithOptions
    P4CContextWithOptions ..> CompileContextStack : uses
```

**Sources:** [frontends/common/parser_options.h:114-182](), [lib/compile_context.h:87-115]()

### Validation and Errors

The `validateOptions` method is called at the end of `process_options` to ensure provided flags are compatible. If validation fails, `shortUsage()` is called, and the compiler exits.

**Sources:** [lib/options.cpp:112-116](), [frontends/common/options.cpp:214-226]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/flex.bzl](bazel/flex.bzl)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [lib/compile_context.cpp](lib/compile_context.cpp)
- [lib/compile_context.h](lib/compile_context.h)
- [lib/error.h](lib/error.h)
- [lib/error_catalog.cpp](lib/error_catalog.cpp)
- [lib/error_catalog.h](lib/error_catalog.h)
- [lib/error_helper.h](lib/error_helper.h)
- [lib/error_message.cpp](lib/error_message.cpp)
- [lib/error_message.h](lib/error_message.h)
- [lib/error_reporter.h](lib/error_reporter.h)
- [lib/exceptions.h](lib/exceptions.h)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [testdata/p4_16_errors_outputs/issue2373.p4-stderr](testdata/p4_16_errors_outputs/issue2373.p4-stderr)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/noWarn-unknown-diagnostic.p4](testdata/p4_16_samples/noWarn-unknown-diagnostic.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples_outputs/extract_for_header_union.p4-stderr](testdata/p4_16_samples_outputs/extract_for_header_union.p4-stderr)
- [testdata/p4_16_samples_outputs/issue1406.p4-stderr](testdata/p4_16_samples_outputs/issue1406.p4-stderr)
- [testdata/p4_16_samples_outputs/issue4796.p4-stderr](testdata/p4_16_samples_outputs/issue4796.p4-stderr)
- [testdata/p4_16_samples_outputs/issue823.p4-stderr](testdata/p4_16_samples_outputs/issue823.p4-stderr)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/noMatch.p4-stderr](testdata/p4_16_samples_outputs/noMatch.p4-stderr)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-first.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-first.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-frontend.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-frontend.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-midend.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic-midend.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4)
- [testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4-stderr](testdata/p4_16_samples_outputs/noWarn-unknown-diagnostic.p4-stderr)
- [testdata/p4_16_samples_outputs/reject.p4-stderr](testdata/p4_16_samples_outputs/reject.p4-stderr)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)
- [testdata/p4_16_samples_outputs/unreachable-accept.p4-stderr](testdata/p4_16_samples_outputs/unreachable-accept.p4-stderr)

</details>



This document describes the error handling and diagnostic system used in the P4C compiler. The system provides mechanisms for reporting errors, warnings, and informational messages during compilation, configuring how these diagnostics are processed, and managing compilation failure through source location tracking and context-aware reporting.

## Overview

The P4C compiler implements a flexible error handling system that allows different components (parsers, type checkers, midend passes, and backends) to report issues. It supports multiple types of diagnostics with configurable actions, error filtering, and integration with the compilation pipeline.

```mermaid
flowchart TD
    subgraph "Error Reporting Space"
        ErrorReporter["class ErrorReporter"]
        DiagnosticAction["enum DiagnosticAction\nIgnore/Info/Warn/Error"]
        ErrorCatalog["class ErrorCatalog"]
        ErrorType["class ErrorType"]
        ErrorMessage["class ErrorMessage"]
        ParserErrorMessage["class ParserErrorMessage"]
        HelperFuncs["Helper Functions\nerror()/warning()/info()"]
    end

    subgraph "Context Management"
        BaseCompileContext["class BaseCompileContext"]
        CompileContextStack["CompileContextStack"]
    end

    subgraph "Source Tracking"
        InputSources["class InputSources"]
        SourceInfo["struct SourceInfo"]
        SourcePosition["class SourcePosition"]
    end

    subgraph "Exception Handling"
        P4CExceptionBase["class P4CExceptionBase"]
        CompilerBug["class CompilerBug"]
        CompilationError["class CompilationError"]
        ErrorMacros["BUG/BUG_CHECK/FATAL_ERROR"]
    end

    CompilerPhases["Compiler Phases"] --> |"report error"| HelperFuncs
    HelperFuncs --> BaseCompileContext
    BaseCompileContext --> ErrorReporter
    ErrorType --> ErrorCatalog
    ErrorCatalog --> ErrorReporter
    ErrorReporter --> DiagnosticAction
    ErrorReporter --> ErrorMessage
    ErrorReporter --> ParserErrorMessage
    ErrorReporter --> |"emit message"| Output["std::ostream (cerr)"]
    
    SourceInfo --> ErrorMessage
    InputSources --> SourceInfo
    
    CompilerPhases --> |"throw"| P4CExceptionBase
    ErrorMacros --> P4CExceptionBase
```

Sources: [lib/error_reporter.h:25-40](), [lib/error.h:31-53](), [lib/error_catalog.h:26-98](), [lib/source_file.h:132-150](), [lib/exceptions.h:68-80]()

## Core Components

### ErrorReporter Class

The `ErrorReporter` class is the central component defined in `lib/error_reporter.h`. It tracks diagnostic counts and handles the actual emission of messages to the output stream.

```mermaid
classDiagram
    class ErrorReporter {
        -unsigned int infoCount
        -unsigned int warningCount
        -unsigned int errorCount
        -unsigned int maxErrorCount
        -std::ostream* outputstream
        -set<pair<int, SourceInfo>> errorTracker
        +diagnose(DiagnosticAction action, int errorCode, format, suffix, node, args)
        +getErrorCount()
        +getWarningCount()
        +getInfoCount()
        +parser_error(sources, format, args)
        +emit_message(msg)
    }

    class DiagnosticAction {
        <<enumeration>>
        Ignore
        Info
        Warn
        Error
    }

    ErrorReporter --> DiagnosticAction: determines behavior
```

The `ErrorReporter` maintains a `set<std::pair<int, const Util::SourceInfo>> errorTracker` [lib/error_reporter.h:50-50]() to prevent duplicate reporting of the same error at the same source location. It also enforces a `maxErrorCount` (defaulting to 20), triggering a `FATAL_ERROR` if exceeded [lib/error_reporter.h:158-159]().

Sources: [lib/error_reporter.h:40-185]()

### Diagnostic Actions

The `DiagnosticAction` enum [lib/error_reporter.h:28-33]() defines how a message is treated:
- `Ignore`: No action taken.
- `Info`: Prints an info message; suppressed if errors have already occurred [lib/error_reporter.h:137-137]().
- `Warn`: Prints a warning; suppressed if errors have already occurred [lib/error_reporter.h:143-143]().
- `Error`: Increments `errorCount` and signals compilation failure.

Sources: [lib/error_reporter.h:28-33](), [lib/error_reporter.h:130-160]()

### Error Catalog and Types

The `ErrorCatalog` [lib/error_catalog.h:100-100]() provides a mapping between integer error codes and human-readable names. `ErrorType` [lib/error_catalog.h:26-26]() defines standard ranges for error codes:
- **Errors**: 0-999 (e.g., `ERR_TYPE_ERROR = 11`) [lib/error_catalog.h:30-51]().
- **Warnings**: 1000-2141 (e.g., `WARN_DEPRECATED = 1005`) [lib/error_catalog.h:55-87]().
- **Info**: 2142-3999 (e.g., `INFO_PROGRESS = 2143`) [lib/error_catalog.h:91-97]().

Backends are encouraged to extend these ranges starting at `ERR_MIN_BACKEND = 500` or `WARN_MIN_BACKEND = 1500` [lib/error_catalog.h:50-86]().

Sources: [lib/error_catalog.h:26-106](), [lib/error_catalog.cpp:18-73]()

## Source Location Tracking

Diagnostics are associated with source code via `Util::SourceInfo`.

### SourcePosition and SourceInfo
- `SourcePosition`: Represents a `lineNumber` and `columnNumber` [lib/source_file.h:56-117]().
- `SourceInfo`: Represents a range in the source, containing a pointer to `InputSources` and start/end `SourcePosition` objects [lib/source_file.h:132-150]().

### InputSources
The `InputSources` class [lib/source_file.h:232-232]() manages the actual text content of the P4 program. It handles:
- Line mapping for `#line` directives via `mapLine` [lib/source_file.cpp:174-178]().
- Retrieving source fragments for error markers via `getSourceFragment` [lib/source_file.cpp:211-211]().
- Tracking comments found during lexing [lib/source_file.cpp:88-95]().

Sources: [lib/source_file.h:56-250](), [lib/source_file.cpp:40-210]()

## Parsing Errors

Parser errors are handled through the `ParserDriver` and `ErrorReporter::parser_error`.

```mermaid
sequenceDiagram
    participant L as P4Lexer
    participant D as P4ParserDriver
    participant P as P4Parser (Bison)
    participant R as ErrorReporter

    L->>D: onReadToken(text)
    D->>D: update yylloc (SourceInfo)
    P->>D: onParseError(location, message)
    D->>R: parser_error(location, message)
    R->>R: emit_message(ParserErrorMessage)
```

In `p4parser.ypp`, the `YYLLOC_DEFAULT` macro is customized to use `Util::SourceInfo`, ensuring that every grammar rule has access to precise source coordinates [frontends/parsers/p4/p4parser.ypp:143-146](). When Bison encounters a syntax error, it calls `onParseError` in the driver [frontends/parsers/parserDriver.cpp:105-115]().

Sources: [frontends/parsers/p4/p4parser.ypp:143-146](), [frontends/parsers/parserDriver.cpp:76-115](), [frontends/parsers/parserDriver.h:30-86]()

## Exception Handling

P4C uses a hierarchy of exceptions for unrecoverable internal states:

- `CompilerBug`: Triggered by the `BUG()` and `BUG_CHECK()` macros [lib/exceptions.h:103-116]().
- `CompilerUnimplemented`: Triggered by `P4C_UNIMPLEMENTED()` [lib/exceptions.h:123-134]().
- `CompilationError`: Triggered by `FATAL_ERROR()` for terminal user-facing errors [lib/exceptions.h:141-152]().

These exceptions capture the C++ source file and line number where the failure occurred, distinct from the P4 source location [lib/exceptions.h:71-75]().

Sources: [lib/exceptions.h:68-158]()

## Usage Patterns

### Standard Diagnostic Reporting
The preferred way to report errors is using the global `error()`, `warning()`, or `info()` functions in `lib/error.h`. These functions automatically retrieve the current `ErrorReporter` from the `BaseCompileContext` [lib/error.h:58-62]().

```cpp
// Reporting an error with an IR node (automatic source location)
error(ErrorType::ERR_INVALID, "%1%: Invalid header type", node);

// Reporting a warning without a specific node
warning(ErrorType::WARN_DEPRECATED, "Feature 'X' is deprecated");
```

### Formatting
Messages use `boost::format` syntax (e.g., `%1%`, `%2%`). The `error_helper` [lib/error_reporter.h:155-155]() handles the expansion of IR nodes into their source-level representations or names during formatting.

Sources: [lib/error.h:54-158](), [lib/error_reporter.h:89-130]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [CPPLINT.cfg](CPPLINT.cfg)
- [cmake/BDWGC.cmake](cmake/BDWGC.cmake)
- [cmake/config.h.cmake](cmake/config.h.cmake)
- [frontends/common/parseInput.cpp](frontends/common/parseInput.cpp)
- [frontends/common/parseInput.h](frontends/common/parseInput.h)
- [ir/configuration.h](ir/configuration.h)
- [ir/dump.cpp](ir/dump.cpp)
- [ir/dump.h](ir/dump.h)
- [ir/id.h](ir/id.h)
- [ir/pass_manager.cpp](ir/pass_manager.cpp)
- [ir/pass_manager.h](ir/pass_manager.h)
- [lib/alloc_trace.cpp](lib/alloc_trace.cpp)
- [lib/alloc_trace.h](lib/alloc_trace.h)
- [lib/backtrace_exception.cpp](lib/backtrace_exception.cpp)
- [lib/backtrace_exception.h](lib/backtrace_exception.h)
- [lib/big_int.h](lib/big_int.h)
- [lib/big_int_util.cpp](lib/big_int_util.cpp)
- [lib/big_int_util.h](lib/big_int_util.h)
- [lib/bitops.h](lib/bitops.h)
- [lib/bitrange.h](lib/bitrange.h)
- [lib/bitvec.cpp](lib/bitvec.cpp)
- [lib/bitvec.h](lib/bitvec.h)
- [lib/bug_helper.h](lib/bug_helper.h)
- [lib/crash.cpp](lib/crash.cpp)
- [lib/cstring.cpp](lib/cstring.cpp)
- [lib/cstring.h](lib/cstring.h)
- [lib/gc.cpp](lib/gc.cpp)
- [lib/gc.h](lib/gc.h)
- [lib/hash.cpp](lib/hash.cpp)
- [lib/hash.h](lib/hash.h)
- [lib/hashvec.cpp](lib/hashvec.cpp)
- [lib/hashvec.h](lib/hashvec.h)
- [lib/hvec_map.h](lib/hvec_map.h)
- [lib/hvec_set.h](lib/hvec_set.h)
- [lib/indent.cpp](lib/indent.cpp)
- [lib/indent.h](lib/indent.h)
- [lib/log.cpp](lib/log.cpp)
- [lib/log.h](lib/log.h)
- [lib/ltbitmatrix.h](lib/ltbitmatrix.h)
- [lib/map.h](lib/map.h)
- [lib/match.cpp](lib/match.cpp)
- [lib/match.h](lib/match.h)
- [lib/n4.h](lib/n4.h)
- [lib/ordered_map.h](lib/ordered_map.h)
- [lib/ordered_set.h](lib/ordered_set.h)
- [lib/safe_vector.h](lib/safe_vector.h)
- [lib/set.h](lib/set.h)
- [lib/sourceCodeBuilder.h](lib/sourceCodeBuilder.h)
- [lib/stringify.cpp](lib/stringify.cpp)
- [lib/stringify.h](lib/stringify.h)
- [lib/stringref.h](lib/stringref.h)
- [lib/symbitmatrix.h](lib/symbitmatrix.h)
- [midend/flattenHeaders.cpp](midend/flattenHeaders.cpp)
- [midend/flattenHeaders.h](midend/flattenHeaders.h)
- [midend/flattenInterfaceStructs.cpp](midend/flattenInterfaceStructs.cpp)
- [midend/flattenInterfaceStructs.h](midend/flattenInterfaceStructs.h)
- [midend/nestedStructs.cpp](midend/nestedStructs.cpp)
- [midend/nestedStructs.h](midend/nestedStructs.h)
- [midend/simplifySelectList.cpp](midend/simplifySelectList.cpp)
- [test/gtest/bitvec_test.cpp](test/gtest/bitvec_test.cpp)
- [test/gtest/cstring.cpp](test/gtest/cstring.cpp)
- [test/gtest/hash.cpp](test/gtest/hash.cpp)
- [test/gtest/hvec_map.cpp](test/gtest/hvec_map.cpp)
- [test/gtest/hvec_set.cpp](test/gtest/hvec_set.cpp)
- [test/gtest/map.cpp](test/gtest/map.cpp)
- [test/gtest/ordered_map.cpp](test/gtest/ordered_map.cpp)
- [test/gtest/ordered_set.cpp](test/gtest/ordered_set.cpp)
- [testdata/p4_16_samples/issue2982.p4](testdata/p4_16_samples/issue2982.p4)
- [testdata/p4_16_samples_outputs/issue2982-first.p4](testdata/p4_16_samples_outputs/issue2982-first.p4)
- [testdata/p4_16_samples_outputs/issue2982-frontend.p4](testdata/p4_16_samples_outputs/issue2982-frontend.p4)
- [testdata/p4_16_samples_outputs/issue2982-midend.p4](testdata/p4_16_samples_outputs/issue2982-midend.p4)
- [testdata/p4_16_samples_outputs/issue2982.p4](testdata/p4_16_samples_outputs/issue2982.p4)
- [testdata/p4_16_samples_outputs/issue2982.p4-stderr](testdata/p4_16_samples_outputs/issue2982.p4-stderr)
- [testdata/p4_16_samples_outputs/issue383-bmv2-first.p4](testdata/p4_16_samples_outputs/issue383-bmv2-first.p4)
- [testdata/p4_16_samples_outputs/issue383-bmv2-frontend.p4](testdata/p4_16_samples_outputs/issue383-bmv2-frontend.p4)
- [testdata/p4_16_samples_outputs/issue383-bmv2-midend.p4](testdata/p4_16_samples_outputs/issue383-bmv2-midend.p4)
- [testdata/p4_16_samples_outputs/issue383-bmv2.p4](testdata/p4_16_samples_outputs/issue383-bmv2.p4)
- [tools/cpplint.diff](tools/cpplint.diff)
- [tools/cpplint.py](tools/cpplint.py)

</details>



The Core Utilities module provides fundamental infrastructure components that support the P4C compiler's operation. These utilities include memory management through garbage collection, bit manipulation classes, logging facilities, error handling mechanisms, and various helper classes. These components are used throughout the compiler and provide essential services that other parts of the system rely on.

For information about compiler driver architecture, see [Compiler Driver](#7.1). For error handling specifics, see [Error Handling](#7.3).

## Overview of Core Utilities

The P4C compiler infrastructure includes several low-level utility systems that provide essential functionality across the codebase:

**Core Utility Components**

```mermaid
graph TD
    subgraph "Memory Management"
        GC["Boehm GC<br>lib/gc.cpp<br>operator new/delete"]
        AT["alloc_trace.cpp<br>set_alloc_trace()"]
    end

    subgraph "Data Structures"
        BV["bitvec class<br>lib/bitvec.cpp<br>setbit/clrbit/operator&"]
        OM["ordered_map<br>lib/ordered_map.h"]
        OS["ordered_set<br>lib/ordered_set.h"]
    end
    
    subgraph "Logging & Debugging"
        LOG["Log::Detail<br>lib/log.cpp<br>LOG1-LOG9 macros"]
        IND["indent_t<br>lib/indent.cpp"]
        CRASH["setup_signals()<br>lib/crash.cpp<br>backtrace_exception"]
    end
    
    subgraph "String & Formatting"
        CS["cstring cache<br>lib/cstring.cpp"]
        N4["n4 formatter<br>lib/n4.h"]
    end
    
    GC --> BV
    GC --> OM
    GC --> OS
    LOG --> IND
    CRASH --> LOG
```

**Integration in p4ctoolkit library**

The core utilities are built into the compiler toolkit, which is linked by all compiler components. The library exposes memory management through overridden global operators, provides data structures for efficient storage, and offers logging/debugging facilities used throughout compilation.

Sources: [lib/gc.h:1-34](), [lib/bitvec.h:120-130](), [lib/log.h:112-130](), [lib/ordered_map.h:30-40](), [lib/ordered_set.h:31-40]()

## Memory Management with Boehm GC

P4C uses the Boehm-Demers-Weiser garbage collector (BDWGC) to provide automatic memory management through global operator overloading in [lib/gc.cpp]().

**Global Operator Overloading in lib/gc.cpp**

```mermaid
graph LR
    subgraph "Application Code"
        NEW["new expression"]
        DELETE["delete expression"]
    end
    
    subgraph "lib/gc.cpp Overrides"
        NEW_OP["operator new()<br>line 79"]
        DEL_OP["operator delete()<br>line 154"]
        MAL_FN["malloc()<br>line 257"]
        REAL["realloc()<br>line 224"]
    end
    
    subgraph "Boehm GC (gc/gc.h)"
        GC_INIT["GC_INIT()<br>line 74"]
        GC_MAL["GC_malloc()"]
        GC_REAL["GC_realloc()"]
        GC_FREE["GC_free()"]
    end
    
    subgraph "Emergency Pool"
        POOL["emergency_pool[16K]<br>line 57"]
        PTR["emergency_ptr<br>line 58"]
    end
    
    NEW --> NEW_OP
    DELETE --> DEL_OP
    
    NEW_OP --> GC_INIT
    NEW_OP --> GC_MAL
    NEW_OP --> POOL
    MAL_FN --> GC_MAL
    REAL --> GC_REAL
    DEL_OP --> GC_FREE
```

**Memory Management Components**

| Function | Location | Purpose |
|----------|----------|---------|
| `operator new(size_t)` | [lib/gc.cpp:79-94]() | Allocates via `GC_malloc`, falls back to emergency pool |
| `operator delete(void*)` | [lib/gc.cpp:154-159]() | Releases memory through GC |
| `malloc(size_t)` | [lib/gc.cpp:257-262]() | GC-aware malloc replacement |
| `realloc(void*, size_t)` | [lib/gc.cpp:224-253]() | Handles raw and GC-allocated pointers |
| `gc_mem_inuse()` | [lib/gc.cpp:324-335]() | Reports heap usage statistics |

**Emergency Pool Mechanism**

The system maintains a 16KB emergency pool at [lib/gc.cpp:57-58]() that is used when `GC_malloc` fails (typically due to memory exhaustion). This allows the compiler to throw `backtrace_exception<std::bad_alloc>` with a stack trace rather than crashing immediately [lib/gc.cpp:89-91]().

**Configuration**

GC usage is controlled by the `HAVE_LIBGC` macro. When disabled (e.g., for Valgrind testing), standard malloc/free are used instead [lib/gc.cpp:52-53]().

Sources: [lib/gc.cpp:52-110](), [lib/gc.cpp:154-166](), [lib/gc.cpp:224-262](), [lib/gc.h:1-34]()

## Bit Vector Utilities

The bit vector utilities provide efficient manipulation of bit arrays with dynamic sizing. The primary class is `bitvec`, with specialized subclasses for different matrix representations.

```mermaid
classDiagram
    class bitvec {
        -uintptr_t data
        -uintptr_t* ptr
        -size_t size
        +setbit(size_t idx)
        +clrbit(size_t idx)
        +getbit(size_t idx)
        +setrange(size_t idx, size_t sz)
        +operator&= operator|= operator^=
        +operator<< operator>>
        +popcount()
    }

    class bv {
        +count_trailing_zeroes()
        +count_leading_zeroes()
        +popcount()
    }

    bv ..> bitvec : utility functions
```

The bit vector system provides:

- Efficient bit manipulation with dynamic sizing [lib/bitvec.h:120-126]()
- Support for common bit operations (AND, OR, XOR, shift, etc.)
- Specialized template-based bit operations in the `bv` namespace [lib/bitvec.h:49-118]()
- Iteration support through `iterator` and `const_iterator` classes [lib/bitvec.h:175-215]()

Key operations include:

| Operation | Purpose |
|-----------|---------|
| `setbit/clrbit/getbit` | Manipulate individual bits |
| `popcount()` | Count set bits using compiler builtins where available [lib/bitvec.h:58-60]() |
| `count_trailing_zeroes` | Efficiently find the first set bit [lib/bitvec.h:72-89]() |

Sources: [lib/bitvec.h:49-215](), [lib/bitvec.cpp]()

## Logging System

The logging system provides flexible, configurable logging capabilities throughout the compiler. It supports multiple log levels, file-specific configuration, and formatted output.

```mermaid
graph TD
    subgraph "Logging Components"
        LOG["Log Functions<br>LOG1() - LOG9()"]
        LF["Log Facility<br>fileLogLevelIsAtLeast()"]
        OL["OutputLogPrefix<br>class"]
    end
    
    subgraph "Configuration"
        DS["Debug Specs<br>addDebugSpec()"]
        VL["Verbosity Level<br>verbosity()"]
        LL["Log Levels<br>1-9"]
    end
    
    DS --> LF
    VL --> LF
    LL --> LOG
    LF --> LOG
    LOG --> OL
    
    subgraph "Output"
        FL["File Output<br>fileLogOutput()"]
        IND["Indentation<br>indent_t"]
    end
    
    LOG --> FL
    OL --> IND
```

The logging system features:

- Nine configurable log levels (LOG1 through LOG9) [lib/log.h:121-129]()
- Per-file log level configuration using `addDebugSpec` [lib/log.h:94]()
- Thread-safe logging support when `MULTITHREAD` is defined [lib/log.cpp:85-102]()
- Automatic indentation for log readability via `indent_t` [lib/log.cpp:110-114]()

Key components include:

| Component | Purpose |
|-----------|---------|
| `LOG1()` - `LOG9()` | Macros for logging at different verbosity levels [lib/log.h:121-129]() |
| `addDebugSpec()` | Configure logging for specific files and levels [lib/log.cpp:212-230]() |
| `OutputLogPrefix` | Adds source file and log level information to output [lib/log.cpp:116-156]() |
| `format_container()` | Serializes containers (vector, set) into streams [lib/log.h:163-195]() |

Sources: [lib/log.h:17-208](), [lib/log.cpp:44-161](), [lib/log.cpp:212-230]()

## Crash Handling and Stack Traces

P4C includes robust crash handling through signal interception and enhanced exception handling with automatic stack traces.

**Signal Handling Infrastructure in lib/crash.cpp**

```mermaid
graph TD
    subgraph "Signal Handlers"
        SIGINT["SIGINT handler<br>sigint_shutdown()"]
        SIGSEGV["SIGSEGV/SIGABRT<br>crash_shutdown()"]
        SETUP["setup_signals()"]
    end
    
    subgraph "Stack Trace Generation"
        ADDR2LINE["addr2line()"]
    end
    
    subgraph "Exception Enhancement"
        BT_EX["backtrace_exception<T>"]
    end
    
    SETUP --> SIGINT
    SETUP --> SIGSEGV
    SIGINT --> ADDR2LINE
    SIGSEGV --> ADDR2LINE
```

**Crash Handler Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| `setup_signals()` | [lib/crash.cpp]() | Installs SIGINT, SIGSEGV, SIGABRT handlers |
| `sigint_shutdown()` | [lib/crash.cpp:76-80]() | Handles Ctrl-C gracefully with LOG1 output |
| `backtrace_exception<T>` | [lib/gc.cpp:91]() | Template wrapping std::exception with backtrace |

The system maintains a thread-local variable `shutdown_loop` to prevent infinite loops if the shutdown handler itself crashes [lib/crash.cpp:74]().

Sources: [lib/crash.cpp:74-80](), [lib/gc.cpp:89-91]()

## Ordered Container Classes

P4C provides `ordered_map` and `ordered_set` containers that maintain insertion order while providing efficient lookup through internal indexing.

**ordered_map Implementation in lib/ordered_map.h**

```mermaid
graph LR
    subgraph "ordered_map<K,V>"
        LIST["std::list<pair<K,V>><br>data<br>insertion order"]
        MAP["std::map<K*, iterator><br>data_map<br>fast lookup"]
        INIT["init_data_map()"]
    end
    
    subgraph "Operations"
        INSERT["insert()/emplace()"]
        FIND["find(K)"]
        INDEX["operator[K]"]
    end
    
    LIST --> INIT
    INIT --> MAP
    
    INSERT --> LIST
    INSERT --> MAP
    FIND --> MAP
    MAP --> LIST
    INDEX --> FIND
```

**ordered_set Implementation in lib/ordered_set.h**

```mermaid
graph LR
    subgraph "ordered_set<T>"
        LIST2["std::list<T><br>data<br>insertion order"]
        MAP2["std::map<T*, iterator><br>data_map<br>fast lookup"]
        INIT2["init_data_map()"]
    end
    
    subgraph "Special Features"
        SORTED["sorted_iterator"]
        ITER["const_iterator<br>insertion order"]
    end
    
    LIST2 --> INIT2
    INIT2 --> MAP2
    
    SORTED --> MAP2
    ITER --> LIST2
```

**Key Implementation Details**

Both containers use a dual-structure approach:
- A `std::list` stores elements in insertion order [lib/ordered_map.h:45](), [lib/ordered_set.h:45]()
- A `std::map` maps from element pointers to list iterators for fast lookup [lib/ordered_map.h:74](), [lib/ordered_set.h:65]()

The `init_data_map()` method rebuilds the index after copy operations [lib/ordered_map.h:75-78](), [lib/ordered_set.h:66-69]().

Sources: [lib/ordered_map.h:29-87](), [lib/ordered_set.h:31-78]()

## Pass Management Utilities

The `PassManager` and its variants coordinate the execution of transformation passes over the IR.

**Pass Manager Execution Flow in ir/pass_manager.cpp**

```mermaid
graph TD
    subgraph "PassManager::apply_visitor"
        START["Loop through passes<br>line 74"]
        BACKTRACK["Check for Backtrack<br>line 76"]
        APPLY["program->apply(**it)<br>line 84"]
        ERROR["Check stop_on_error<br>line 90"]
        DEBUG["runDebugHooks()<br>line 115"]
    end
    
    subgraph "Pass Variants"
        REPEATED["PassRepeated<br>Until convergence"]
        IF["PassIf<br>Conditional execution"]
    end

    START --> BACKTRACK
    BACKTRACK --> APPLY
    APPLY --> ERROR
    ERROR --> DEBUG
```

**Key Pass Management Features**

| Class | Purpose |
|-------|---------|
| `PassManager` | Executes a sequence of visitors [ir/pass_manager.h:40-126]() |
| `PassRepeated` | Repeats passes until convergence or limit [ir/pass_manager.h:146-160]() |
| `PassIf` | Executes passes only if a condition is met [ir/pass_manager.h:173-181]() |
| `DebugHook` | Callback executed after each pass for inspection [ir/pass_manager.h:34-38]() |

The `PassManager` supports a backtracking mechanism via the `Backtrack` interface, allowing passes to signal a need to retry with different parameters [ir/pass_manager.cpp:96-114]().

Sources: [ir/pass_manager.h:34-181](), [ir/pass_manager.cpp:37-122](), [ir/pass_manager.cpp:149-180]()

## String Handling with cstring

The `cstring` class provides interned, immutable strings that allow for extremely fast equality comparisons via pointer checks.

**cstring Interning Mechanism**

```mermaid
graph LR
    subgraph "cstring Interface"
        CONS["Constructor"]
        LIT["cstring::literal()"]
    end
    
    subgraph "Internal Cache"
        CACHE["absl::node_hash_set<br>table_entry"]
        SAVE["save_to_cache()"]
    end
    
    CONS --> SAVE
    LIT --> SAVE
    SAVE --> CACHE
```

**cstring Characteristics**

- **Interning**: Strings are stored in a global `node_hash_set` [lib/cstring.cpp:172-178]().
- **Pointer Equality**: Comparisons are cheap because identical strings share the same address [lib/cstring.h:32-46]().
- **Memory**: Interned strings persist for the lifetime of the program [lib/cstring.h:56-57]().
- **Thread Safety**: The current interning implementation is not thread-safe [lib/cstring.h:58-59]().

Sources: [lib/cstring.h:31-74](), [lib/cstring.cpp:172-202]()

---

# Page: P4Tools Platform

# P4Tools Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dco.yml](.github/dco.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backends/p4tools/cmake/README.md](backends/p4tools/cmake/README.md)
- [backends/p4tools/common/README.md](backends/p4tools/common/README.md)
- [backends/p4tools/common/lib/README.md](backends/p4tools/common/lib/README.md)
- [backends/p4tools/common/lib/model.cpp](backends/p4tools/common/lib/model.cpp)
- [backends/p4tools/common/lib/model.h](backends/p4tools/common/lib/model.h)
- [backends/p4tools/common/lib/symbolic_env.cpp](backends/p4tools/common/lib/symbolic_env.cpp)
- [backends/p4tools/common/lib/trace_event_types.cpp](backends/p4tools/common/lib/trace_event_types.cpp)
- [backends/p4tools/common/lib/trace_event_types.h](backends/p4tools/common/lib/trace_event_types.h)
- [backends/p4tools/modules/smith/README.md](backends/p4tools/modules/smith/README.md)
- [backends/p4tools/modules/testgen/README.md](backends/p4tools/modules/testgen/README.md)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.h](backends/p4tools/modules/testgen/core/small_step/expr_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.h](backends/p4tools/modules/testgen/core/small_step/table_stepper.h)
- [backends/p4tools/modules/testgen/lib/README.md](backends/p4tools/modules/testgen/lib/README.md)
- [backends/p4tools/modules/testgen/lib/execution_state.cpp](backends/p4tools/modules/testgen/lib/execution_state.cpp)
- [backends/p4tools/modules/testgen/lib/final_state.cpp](backends/p4tools/modules/testgen/lib/final_state.cpp)
- [backends/p4tools/modules/testgen/lib/final_state.h](backends/p4tools/modules/testgen/lib/final_state.h)
- [backends/p4tools/modules/testgen/lib/test_backend.cpp](backends/p4tools/modules/testgen/lib/test_backend.cpp)
- [backends/p4tools/modules/testgen/lib/test_backend.h](backends/p4tools/modules/testgen/lib/test_backend.h)
- [backends/p4tools/modules/testgen/lib/test_spec.cpp](backends/p4tools/modules/testgen/lib/test_spec.cpp)
- [backends/p4tools/modules/testgen/lib/test_spec.h](backends/p4tools/modules/testgen/lib/test_spec.h)
- [backends/p4tools/modules/testgen/options.cpp](backends/p4tools/modules/testgen/options.cpp)
- [backends/p4tools/modules/testgen/options.h](backends/p4tools/modules/testgen/options.h)
- [backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/constants.h](backends/p4tools/modules/testgen/targets/bmv2/constants.h)
- [backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp](backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.h](backends/p4tools/modules/testgen/targets/bmv2/program_info.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/README.md](backends/p4tools/modules/testgen/targets/bmv2/test/README.md)
- [backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h](backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp](backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp)
- [backends/p4tools/modules/testgen/testgen.cpp](backends/p4tools/modules/testgen/testgen.cpp)
- [backends/p4tools/modules/testgen/testgen.h](backends/p4tools/modules/testgen/testgen.h)
- [backends/p4tools/p4tools.def](backends/p4tools/p4tools.def)
- [backends/ubpf/docs/EXAMPLES.md](backends/ubpf/docs/EXAMPLES.md)
- [backends/ubpf/tests/README.md](backends/ubpf/tests/README.md)
- [docs/assets/Architecture.drawio](docs/assets/Architecture.drawio)
- [docs/assets/Architecture.svg](docs/assets/Architecture.svg)
- [docs/assets/Architecture_unanimated.svg](docs/assets/Architecture_unanimated.svg)
- [docs/assets/architecture_unanimated.html](docs/assets/architecture_unanimated.html)
- [docs/assets/css/cards.css](docs/assets/css/cards.css)
- [docs/assets/css/flow.css](docs/assets/css/flow.css)
- [docs/assets/css/p4c_custom.css](docs/assets/css/p4c_custom.css)
- [docs/doxygen/Doxymain.md](docs/doxygen/Doxymain.md)
- [ir/solver.h](ir/solver.h)
- [midend/coverage.cpp](midend/coverage.cpp)
- [midend/coverage.h](midend/coverage.h)

</details>



The P4Tools platform is a collection of tools designed to enhance the development, testing, and verification of P4 programs. It leverages the core P4C infrastructure to provide advanced analysis capabilities, such as automated test generation and random program synthesis.

The platform is architected as an extensible framework within the `p4tools` directory, supporting multiple target-specific modules.

### Platform Components

| Tool | Purpose | Primary Classes |
|:---|:---|:---|
| **P4Testgen** | Automated input-output test generation using symbolic execution. | `TestgenOptions`, `SymbolicExecutor`, `TestBackEnd` |
| **P4Smith** | Random P4 program generation for compiler fuzzing. | `P4Smith` |

---

## P4Testgen

P4Testgen is an extensible test oracle that uses symbolic execution to automatically generate tests for P4 programs [backends/p4tools/modules/testgen/README.md:49-50](). For a given P4 program, it explores execution paths and generates a test suite consisting of an input packet, control-plane configuration, and the expected output packet [backends/p4tools/modules/testgen/README.md:53-55]().

### Symbolic Execution Engine
The core of P4Testgen is a symbolic executor that traverses the program's control flow. It maintains an `ExecutionState` that tracks symbolic variables and path constraints [backends/p4tools/modules/testgen/lib/execution_state.h:1-20](). When the executor reaches a branching point (e.g., an `IfStatement`), it uses an SMT solver (typically Z3) to determine which branches are feasible [backends/p4tools/modules/testgen/README.md:95-97]().

### Path Selection Policies
P4Testgen supports several heuristics to manage path exploration:
* **Depth First Search**: Explores paths deeply before backtracking [backends/p4tools/modules/testgen/testgen.cpp:54-54]().
* **Greedy Statement Coverage**: Prioritizes paths that cover previously unvisited P4 statements [backends/p4tools/modules/testgen/testgen.cpp:44-46]().
* **Random Backtrack**: Randomly selects a branch point to explore upon backtracking [backends/p4tools/modules/testgen/testgen.cpp:47-49]().

### Small-Step Semantics
The execution is driven by "steppers" that implement small-step operational semantics for P4 constructs:
* `CmdStepper`: Handles statements like assignments, parser states, and control blocks [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp:53-173]().
* `ExprStepper`: Evaluates expressions, including method calls and member accesses [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp:45-88]().
* `TableStepper`: Models P4 table matching logic, including Exact, Ternary, and LPM match types [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp:90-147]().

### Test Generation Workflow

The following diagram illustrates the transition from a P4 source program to a concrete test case.

**P4Testgen Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["P4 Source Code"]
        Strategy["Search Strategy"]
    end

    subgraph "Code Entity Space"
        P4C["P4C Frontend/Midend"]
        TGO["TestgenOptions"]
        SE["SymbolicExecutor"]
        Z3["Z3Solver"]
        TBE["TestBackEnd"]
    end

    Input --> P4C
    P4C --> SE
    Strategy --> TGO
    TGO --> SE
    SE <--> Z3
    SE --> TBE
    TBE --> Final["Concrete Test (STF/PTF)"]
```
Sources: [backends/p4tools/modules/testgen/testgen.cpp:41-103](), [backends/p4tools/modules/testgen/options.h:25-115]()

For details, see [P4Testgen](#8.1).

---

## P4Smith

P4Smith is a random P4 program generator used primarily for compiler fuzzing and stress-testing backends. It generates syntactically correct and type-consistent P4 programs to uncover bugs in the P4C compiler or target-specific backends.

### Architecture
P4Smith is designed to be extensible, allowing developers to define target-specific constraints (e.g., maximum table sizes or supported externs) to ensure the generated programs are compatible with specific architectures like BMv2 or DPDK.

### Random Generation Logic
The tool uses a set of generation rules to produce:
* Random header and metadata structures.
* Complex parser graphs with loops and transitions.
* Control blocks containing randomized table matches and action logic.

**P4Smith System Overview**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Target["Target Specification"]
        Prob["Generation Probabilities"]
    end

    subgraph "Code Entity Space"
        PS["P4Smith"]
        GEN["AbstractGenerator"]
        TGEN["TargetSpecificGenerator"]
        IR["IR::P4Program"]
    end

    Target --> TGEN
    Prob --> GEN
    GEN --> TGEN
    TGEN --> IR
    IR --> Out["Random .p4 File"]
```
Sources: [backends/p4tools/modules/smith/README.md:1-20]()

For details, see [P4Smith](#8.2).

---

## Target Support

Both P4Testgen and P4Smith utilize a target-specific extension system to model different P4 architectures.

| Target | Architecture | Location |
|:---|:---|:---|
| **BMv2** | v1model | `backends/p4tools/modules/testgen/targets/bmv2` |
| **DPDK** | PNA | `backends/p4tools/modules/testgen/targets/pna` |
| **eBPF** | ebpf_model | `backends/p4tools/modules/testgen/targets/ebpf` |

Sources: [backends/p4tools/modules/testgen/README.md:74-90](), [backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp:39-45]()

---

# Page: P4Testgen

# P4Testgen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/p4tools/AGENTS.md](backends/p4tools/AGENTS.md)
- [backends/p4tools/common/compiler/compiler_target.cpp](backends/p4tools/common/compiler/compiler_target.cpp)
- [backends/p4tools/common/compiler/compiler_target.h](backends/p4tools/common/compiler/compiler_target.h)
- [backends/p4tools/common/compiler/midend.h](backends/p4tools/common/compiler/midend.h)
- [backends/p4tools/common/core/z3_solver.cpp](backends/p4tools/common/core/z3_solver.cpp)
- [backends/p4tools/common/core/z3_solver.h](backends/p4tools/common/core/z3_solver.h)
- [backends/p4tools/common/lib/model.cpp](backends/p4tools/common/lib/model.cpp)
- [backends/p4tools/common/lib/model.h](backends/p4tools/common/lib/model.h)
- [backends/p4tools/common/lib/symbolic_env.cpp](backends/p4tools/common/lib/symbolic_env.cpp)
- [backends/p4tools/common/lib/taint.cpp](backends/p4tools/common/lib/taint.cpp)
- [backends/p4tools/common/lib/trace_event_types.cpp](backends/p4tools/common/lib/trace_event_types.cpp)
- [backends/p4tools/common/lib/trace_event_types.h](backends/p4tools/common/lib/trace_event_types.h)
- [backends/p4tools/common/lib/variables.cpp](backends/p4tools/common/lib/variables.cpp)
- [backends/p4tools/common/options.cpp](backends/p4tools/common/options.cpp)
- [backends/p4tools/common/options.h](backends/p4tools/common/options.h)
- [backends/p4tools/common/p4ctool.h](backends/p4tools/common/p4ctool.h)
- [backends/p4tools/modules/testgen/README.md](backends/p4tools/modules/testgen/README.md)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.h](backends/p4tools/modules/testgen/core/small_step/expr_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/small_step.cpp](backends/p4tools/modules/testgen/core/small_step/small_step.cpp)
- [backends/p4tools/modules/testgen/core/small_step/small_step.h](backends/p4tools/modules/testgen/core/small_step/small_step.h)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.h](backends/p4tools/modules/testgen/core/small_step/table_stepper.h)
- [backends/p4tools/modules/testgen/core/symbolic_executor/depth_first.cpp](backends/p4tools/modules/testgen/core/symbolic_executor/depth_first.cpp)
- [backends/p4tools/modules/testgen/core/symbolic_executor/depth_first.h](backends/p4tools/modules/testgen/core/symbolic_executor/depth_first.h)
- [backends/p4tools/modules/testgen/core/symbolic_executor/random_backtrack.cpp](backends/p4tools/modules/testgen/core/symbolic_executor/random_backtrack.cpp)
- [backends/p4tools/modules/testgen/core/symbolic_executor/random_backtrack.h](backends/p4tools/modules/testgen/core/symbolic_executor/random_backtrack.h)
- [backends/p4tools/modules/testgen/core/symbolic_executor/selected_branches.cpp](backends/p4tools/modules/testgen/core/symbolic_executor/selected_branches.cpp)
- [backends/p4tools/modules/testgen/core/symbolic_executor/selected_branches.h](backends/p4tools/modules/testgen/core/symbolic_executor/selected_branches.h)
- [backends/p4tools/modules/testgen/core/symbolic_executor/symbolic_executor.cpp](backends/p4tools/modules/testgen/core/symbolic_executor/symbolic_executor.cpp)
- [backends/p4tools/modules/testgen/core/symbolic_executor/symbolic_executor.h](backends/p4tools/modules/testgen/core/symbolic_executor/symbolic_executor.h)
- [backends/p4tools/modules/testgen/lib/continuation.cpp](backends/p4tools/modules/testgen/lib/continuation.cpp)
- [backends/p4tools/modules/testgen/lib/continuation.h](backends/p4tools/modules/testgen/lib/continuation.h)
- [backends/p4tools/modules/testgen/lib/execution_state.cpp](backends/p4tools/modules/testgen/lib/execution_state.cpp)
- [backends/p4tools/modules/testgen/lib/execution_state.h](backends/p4tools/modules/testgen/lib/execution_state.h)
- [backends/p4tools/modules/testgen/lib/final_state.cpp](backends/p4tools/modules/testgen/lib/final_state.cpp)
- [backends/p4tools/modules/testgen/lib/final_state.h](backends/p4tools/modules/testgen/lib/final_state.h)
- [backends/p4tools/modules/testgen/lib/test_backend.cpp](backends/p4tools/modules/testgen/lib/test_backend.cpp)
- [backends/p4tools/modules/testgen/lib/test_backend.h](backends/p4tools/modules/testgen/lib/test_backend.h)
- [backends/p4tools/modules/testgen/lib/test_framework.h](backends/p4tools/modules/testgen/lib/test_framework.h)
- [backends/p4tools/modules/testgen/lib/test_spec.cpp](backends/p4tools/modules/testgen/lib/test_spec.cpp)
- [backends/p4tools/modules/testgen/lib/test_spec.h](backends/p4tools/modules/testgen/lib/test_spec.h)
- [backends/p4tools/modules/testgen/main.cpp](backends/p4tools/modules/testgen/main.cpp)
- [backends/p4tools/modules/testgen/options.cpp](backends/p4tools/modules/testgen/options.cpp)
- [backends/p4tools/modules/testgen/options.h](backends/p4tools/modules/testgen/options.h)
- [backends/p4tools/modules/testgen/targets/bmv2/CMakeLists.txt](backends/p4tools/modules/testgen/targets/bmv2/CMakeLists.txt)
- [backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/constants.h](backends/p4tools/modules/testgen/targets/bmv2/constants.h)
- [backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp](backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.h](backends/p4tools/modules/testgen/targets/bmv2/program_info.h)
- [backends/p4tools/modules/testgen/targets/bmv2/table_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/table_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/AssumeAssertTests.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/AssumeAssertTests.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/bmv2/test/TestTemplate.cmake)
- [backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h](backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/small-step/binary.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/small-step/binary.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/small-step/unary.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/small-step/unary.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/small-step/value.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/small-step/value.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.h](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/ptf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.h](backends/p4tools/modules/testgen/targets/bmv2/test/test_backend/stf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/z3-solver/asrt_model.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/z3-solver/asrt_model.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/z3-solver/expressions.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/z3-solver/expressions.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/common.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/metadata.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf_ir.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.h](backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test_spec.cpp](backends/p4tools/modules/testgen/targets/bmv2/test_spec.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test_spec.h](backends/p4tools/modules/testgen/targets/bmv2/test_spec.h)
- [backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.cpp](backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.h](backends/p4tools/modules/testgen/targets/ebpf/backend/stf/stf.h)
- [backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/constants.cpp](backends/p4tools/modules/testgen/targets/ebpf/constants.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp](backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/ebpf/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/TestTemplate.cmake)
- [backends/p4tools/modules/testgen/targets/ebpf/test_backend.cpp](backends/p4tools/modules/testgen/targets/ebpf/test_backend.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/test_backend.h](backends/p4tools/modules/testgen/targets/ebpf/test_backend.h)
- [backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.cpp](backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.cpp)
- [backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.h](backends/p4tools/modules/testgen/targets/pna/backend/metadata/metadata.h)
- [backends/p4tools/modules/testgen/targets/pna/backend/ptf/ptf.cpp](backends/p4tools/modules/testgen/targets/pna/backend/ptf/ptf.cpp)
- [backends/p4tools/modules/testgen/targets/pna/constants.cpp](backends/p4tools/modules/testgen/targets/pna/constants.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/pna/shared_table_stepper.cpp](backends/p4tools/modules/testgen/targets/pna/shared_table_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/pna/test/P4Tests.cmake](backends/p4tools/modules/testgen/targets/pna/test/P4Tests.cmake)
- [backends/p4tools/modules/testgen/targets/pna/test/TestTemplate.cmake](backends/p4tools/modules/testgen/targets/pna/test/TestTemplate.cmake)
- [backends/p4tools/modules/testgen/test/gtest_utils.cpp](backends/p4tools/modules/testgen/test/gtest_utils.cpp)
- [backends/p4tools/modules/testgen/test/gtest_utils.h](backends/p4tools/modules/testgen/test/gtest_utils.h)
- [backends/p4tools/modules/testgen/test/lib/taint.cpp](backends/p4tools/modules/testgen/test/lib/taint.cpp)
- [backends/p4tools/modules/testgen/test/small-step/util.h](backends/p4tools/modules/testgen/test/small-step/util.h)
- [backends/p4tools/modules/testgen/test/z3-solver/constraints.cpp](backends/p4tools/modules/testgen/test/z3-solver/constraints.cpp)
- [backends/p4tools/modules/testgen/testgen.cpp](backends/p4tools/modules/testgen/testgen.cpp)
- [backends/p4tools/modules/testgen/testgen.h](backends/p4tools/modules/testgen/testgen.h)
- [backends/p4tools/p4tools.def](backends/p4tools/p4tools.def)
- [ir/solver.h](ir/solver.h)
- [midend/coverage.cpp](midend/coverage.cpp)
- [midend/coverage.h](midend/coverage.h)
- [test/gtest/visitor.cpp](test/gtest/visitor.cpp)
- [tools/ptf/base_test.py](tools/ptf/base_test.py)

</details>



P4Testgen is a test generation framework for P4 programs, part of the P4Tools platform. It utilizes symbolic execution to explore paths in a P4 program and generates test cases (packets and control plane configurations) that achieve specific coverage goals.

## Architecture Overview

P4Testgen operates by transforming a P4 program into a symbolic representation and then exploring possible execution paths using a small-step semantics engine. For each path, it utilizes the Z3 SMT solver to find concrete values for input packets and table entries that satisfy the path constraints.

### High-Level Data Flow

The following diagram illustrates the flow from a P4 source program to generated test cases:

**P4Testgen Data Flow**
```mermaid
graph TD
    subgraph "Frontend & Midend"
        P4Src["P4 Source"] --> P4C["P4C Compiler Target"]
        P4C --> IR["Intermediate Representation (IR)"]
    end

    subgraph "P4Testgen Core"
        IR --> ProgInfo["ProgramInfo (Target-Specific)"]
        ProgInfo --> SymEx["SymbolicExecutor"]
        SymEx --> Stepper["Small-Step Stepper (Cmd/Expr/Table)"]
        Stepper --> ExecState["ExecutionState"]
        ExecState --> Solver["Z3 SMT Solver"]
    end

    subgraph "Test Generation"
        Solver --> FinalState["FinalState"]
        FinalState --> TestBackend["TestBackEnd (STF/PTF/Protobuf)"]
        TestBackend --> Output["Generated Tests (.stf, .py, .txtpb)"]
    end
```
**Sources:** [backends/p4tools/modules/testgen/testgen.cpp:150-165](), [backends/p4tools/modules/testgen/lib/test_backend.cpp:47-119]()

---

## Symbolic Execution Engine

The core of P4Testgen is the symbolic executor, which manages the exploration of the program's state space.

### Execution State
The `ExecutionState` class [backends/p4tools/modules/testgen/lib/execution_state.h]() maintains the current status of a symbolic execution path, including:
*   **Symbolic Environment:** Mapping of P4 variables to symbolic expressions.
*   **Path Constraints:** A collection of boolean expressions that must be true to reach the current state.
*   **Packet Buffer:** A symbolic representation of the input and output packets [backends/p4tools/modules/testgen/lib/execution_state.cpp]().
*   **Continuation Stack:** A stack of remaining commands to execute, implementing the small-step semantics [backends/p4tools/modules/testgen/lib/continuation.h]().

### Path Selection Policies
P4Testgen supports multiple strategies for exploring the state space, implemented in `pickExecutionEngine` [backends/p4tools/modules/testgen/testgen.cpp:41-55]():
*   **DepthFirstSearch:** Standard DFS exploration.
*   **GreedyNodeSelection:** Prioritizes paths that lead to uncovered IR nodes [backends/p4tools/modules/testgen/core/symbolic_executor/greedy_node_cov.h]().
*   **RandomBacktrack:** Randomly selects a branch point to backtrack to [backends/p4tools/modules/testgen/core/symbolic_executor/random_backtrack.h]().

**Sources:** [backends/p4tools/modules/testgen/testgen.cpp:41-55](), [backends/p4tools/modules/testgen/lib/execution_state.cpp:50-80]()

---

## Small-Step Semantics

P4Testgen breaks down P4 program execution into small, discrete steps using "Steppers". This allows the engine to handle complex control flows and symbolic branching.

### Stepper Hierarchy
The steppers interpret different IR constructs:
*   **CmdStepper:** Handles statements like assignments, `if` statements, and parser state transitions [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp:53-181]().
*   **ExprStepper:** Evaluates symbolic expressions and handles method calls [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp:45-101]().
*   **TableStepper:** Specifically manages P4 table properties, including hit/miss logic and action selection [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp]().

**Stepper Interaction Diagram**
```mermaid
graph TD
    "SymbolicExecutor::step()" --> "AbstractStepper"
    "AbstractStepper" -- "inherits" --> "CmdStepper::preorder(IR::AssignmentStatement*)"
    "AbstractStepper" -- "inherits" --> "ExprStepper::preorder(IR::Member*)"
    "CmdStepper" -- "uses" --> "ExecutionState::set()"
    "ExprStepper" -- "uses" --> "ExecutionState::get()"
    "TableStepper" -- "generates" --> "TableConfig"
```
**Sources:** [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp:49-51](), [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp:41-43]()

---

## SMT Solver Integration

P4Testgen uses the Z3 SMT solver to check path feasibility and generate concrete values.

### Z3Solver Class
The `Z3Solver` class [backends/p4tools/common/core/z3_solver.h]() wraps the Z3 API. Key responsibilities include:
*   **Checkpointing:** Using `push()` and `pop()` to manage solver state during backtracking.
*   **Model Generation:** When a path is complete, `Z3Solver::getCheckSatResult()` triggers Z3 to find a satisfying assignment for all symbolic variables [backends/p4tools/common/core/z3_solver.cpp]().
*   **Memory Management:** Periodically calling `z3Solver->clearMemory()` to handle long-running test generation sessions [backends/p4tools/modules/testgen/lib/test_backend.cpp:83-88]().

**Sources:** [backends/p4tools/modules/testgen/testgen.cpp:87-88](), [backends/p4tools/modules/testgen/lib/test_backend.cpp:83-88]()

---

## Test Backends

Once a symbolic execution path reaches a terminal state (e.g., the packet is emitted or dropped), the `FinalState` is passed to a `TestBackEnd` to produce a target-specific test file.

### Supported Targets and Formats
P4Testgen provides specialized backends for different architectures:

| Target | Backend Format | Implementation Class |
| :--- | :--- | :--- |
| **BMv2 (v1model)** | STF | `P4::P4Tools::P4Testgen::Bmv2::STF` [backends/p4tools/modules/testgen/targets/bmv2/test_backend/stf.cpp]() |
| **BMv2 (v1model)** | PTF (Python) | `P4::P4Tools::P4Testgen::Bmv2::PTF` [backends/p4tools/modules/testgen/targets/bmv2/test_backend/ptf.cpp]() |
| **BMv2 (v1model)** | Protobuf | `P4::P4Tools::P4Testgen::Bmv2::Protobuf` [backends/p4tools/modules/testgen/targets/bmv2/test_backend/protobuf.cpp]() |
| **eBPF** | STF | `P4::P4Tools::P4Testgen::EBPF::EBPFTestBackend` [backends/p4tools/modules/testgen/targets/ebpf/test_backend.cpp]() |

### Test Specification Generation
The `produceTestInfo` and `createTestSpec` functions [backends/p4tools/modules/testgen/lib/test_backend.cpp:118-132]() extract data from the `Model` provided by the solver to build a `TestSpec`. This specification includes:
*   Input port and packet data.
*   Expected output port and packet data (if not dropped).
*   Table entries (keys and action data) required to exercise the path.

**Sources:** [backends/p4tools/modules/testgen/targets/bmv2/test_backend.cpp:39-70](), [backends/p4tools/modules/testgen/lib/test_backend.cpp:118-132]()

---

## Configuration and Options

Users control P4Testgen via `TestgenOptions` [backends/p4tools/modules/testgen/options.h]().

### Key CLI Options
*   `--max-tests <n>`: Stop after generating `n` tests [backends/p4tools/modules/testgen/options.cpp:41-59]().
*   `--stop-metric MAX_NODE_COVERAGE`: Stop once all coverable IR nodes are reached [backends/p4tools/modules/testgen/options.cpp:60-75]().
*   `--test-backend <backend>`: Select output format (e.g., `STF`, `PTF`) [backends/p4tools/modules/testgen/options.h:53]().
*   `--packet-size-range <min>:<max>`: Constraints on symbolic packet length [backends/p4tools/modules/testgen/options.cpp:76-109]().

**Sources:** [backends/p4tools/modules/testgen/options.cpp:31-150](), [backends/p4tools/modules/testgen/options.h:25-115]()

---

# Page: P4Smith

# P4Smith

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dco.yml](.github/dco.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backends/p4tools/cmake/README.md](backends/p4tools/cmake/README.md)
- [backends/p4tools/common/README.md](backends/p4tools/common/README.md)
- [backends/p4tools/common/lib/README.md](backends/p4tools/common/lib/README.md)
- [backends/p4tools/modules/smith/CMakeLists.txt](backends/p4tools/modules/smith/CMakeLists.txt)
- [backends/p4tools/modules/smith/README.md](backends/p4tools/modules/smith/README.md)
- [backends/p4tools/modules/smith/common/declarations.cpp](backends/p4tools/modules/smith/common/declarations.cpp)
- [backends/p4tools/modules/smith/common/expressions.cpp](backends/p4tools/modules/smith/common/expressions.cpp)
- [backends/p4tools/modules/smith/common/expressions.h](backends/p4tools/modules/smith/common/expressions.h)
- [backends/p4tools/modules/smith/common/parser.cpp](backends/p4tools/modules/smith/common/parser.cpp)
- [backends/p4tools/modules/smith/common/scope.cpp](backends/p4tools/modules/smith/common/scope.cpp)
- [backends/p4tools/modules/smith/common/scope.h](backends/p4tools/modules/smith/common/scope.h)
- [backends/p4tools/modules/smith/scripts/compilation-test.sh](backends/p4tools/modules/smith/scripts/compilation-test.sh)
- [backends/p4tools/modules/testgen/lib/README.md](backends/p4tools/modules/testgen/lib/README.md)
- [backends/p4tools/modules/testgen/targets/bmv2/test/README.md](backends/p4tools/modules/testgen/targets/bmv2/test/README.md)
- [backends/tofino/bf-p4c/midend/defuse.cpp](backends/tofino/bf-p4c/midend/defuse.cpp)
- [backends/tofino/bf-p4c/midend/remove_action_params.h](backends/tofino/bf-p4c/midend/remove_action_params.h)
- [backends/ubpf/docs/EXAMPLES.md](backends/ubpf/docs/EXAMPLES.md)
- [backends/ubpf/tests/README.md](backends/ubpf/tests/README.md)
- [docs/assets/Architecture.drawio](docs/assets/Architecture.drawio)
- [docs/assets/Architecture.svg](docs/assets/Architecture.svg)
- [docs/assets/Architecture_unanimated.svg](docs/assets/Architecture_unanimated.svg)
- [docs/assets/architecture_unanimated.html](docs/assets/architecture_unanimated.html)
- [docs/assets/css/cards.css](docs/assets/css/cards.css)
- [docs/assets/css/flow.css](docs/assets/css/flow.css)
- [docs/assets/css/p4c_custom.css](docs/assets/css/p4c_custom.css)
- [docs/doxygen/Doxymain.md](docs/doxygen/Doxymain.md)
- [frontends/p4/removeParameters.cpp](frontends/p4/removeParameters.cpp)
- [frontends/p4/removeParameters.h](frontends/p4/removeParameters.h)
- [testdata/p4_16_samples/inline-function-to-array-index-chained.p4](testdata/p4_16_samples/inline-function-to-array-index-chained.p4)
- [testdata/p4_16_samples/inline-function-to-array-index.p4](testdata/p4_16_samples/inline-function-to-array-index.p4)
- [testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-first.p4](testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-first.p4)
- [testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-frontend.p4](testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-frontend.p4)
- [testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-midend.p4](testdata/p4_16_samples_outputs/inline-function-to-array-index-chained-midend.p4)
- [testdata/p4_16_samples_outputs/inline-function-to-array-index-chained.p4](testdata/p4_16_samples_outputs/inline-function-to-array-index-chained.p4)
- [testdata/p4_16_samples_outputs/inline-function-to-array-index-chained.p4-stderr](testdata/p4_16_samples_outputs/inline-function-to-array-index-chained.p4-stderr)

</details>



P4Smith is an extensible random P4 program generator designed to find compiler bugs by generating valid, yet complex, P4-16 programs. It is part of the **P4Tools** platform and is the successor to the "Bludgeon" tool used in the Gauntlet testing framework [[backends/p4tools/modules/smith/README.md:45-45](), [backends/p4tools/modules/smith/README.md:84-85]()]. P4Smith generates programs that adhere to the P4-16 specification and target-specific constraints, supporting various architectures like `v1model`, `psa`, `pna`, and `tna` [[backends/p4tools/modules/smith/README.md:45-47](), [backends/p4tools/modules/smith/README.md:61-75]()].

## Architecture and Design

P4Smith is built on a modular architecture where a core generation engine is extended by target-specific implementations. The generation process is driven by probability distributions and a global scope manager that ensures the semantic validity of generated identifiers and types.

### Core Components

*   **SmithTarget**: The abstract base class that defines the interface for target-specific generators. It provides access to generators for expressions, statements, declarations, and tables [[backends/p4tools/modules/smith/common/expressions.cpp:19-19](), [backends/p4tools/modules/smith/common/declarations.cpp:17-17]()].
*   **P4Scope**: A static manager that tracks available declarations (headers, structs, variables) and properties (e.g., whether the generator is currently inside an action or a function) to ensure that generated code uses valid references [[backends/p4tools/modules/smith/common/scope.h:1-20](), [backends/p4tools/modules/smith/common/declarations.cpp:113-114]()].
*   **Probabilities**: A configuration system that defines the likelihood of generating specific P4 constructs (e.g., the probability of a statement being an assignment vs. a method call) [[backends/p4tools/modules/smith/common/declarations.cpp:28-31]()].

### P4Smith Class Relationships
This diagram illustrates how the `SmithTarget` coordinates various generator classes to produce P4 IR nodes.

```mermaid
classDiagram
    class SmithTarget {
        <<abstract>>
        +expressionGenerator() ExpressionGenerator
        +statementGenerator() StatementGenerator
        +declarationGenerator() DeclarationGenerator
        +tableGenerator() TableGenerator
    }
    class Generator {
        #SmithTarget target
    }
    class ExpressionGenerator {
        +genExpression(Type) IR::Expression
        +pickRndType(TyperefProbs) IR::Type
    }
    class DeclarationGenerator {
        +genVariableDeclaration() IR::Declaration_Variable
        +genActionDeclaration() IR::P4Action
        +genControlDeclaration() IR::P4Control
    }
    class StatementGenerator {
        +genBlockStatement() IR::BlockStatement
        +genAssignmentOrMethodCallStatement() IR::StatOrDecl
    }
    
    Generator <|-- ExpressionGenerator
    Generator <|-- DeclarationGenerator
    Generator <|-- StatementGenerator
    SmithTarget --> ExpressionGenerator : provides
    SmithTarget --> DeclarationGenerator : provides
    SmithTarget --> StatementGenerator : provides
    DeclarationGenerator ..> P4Scope : tracks identifiers
```
**Sources:** [backends/p4tools/modules/smith/common/expressions.h:54-57](), [backends/p4tools/modules/smith/common/declarations.cpp:27-55](), [backends/p4tools/modules/smith/common/scope.h:1-20]()

## Program Generation Flow

The generation process starts at the top-level P4 program structure and recursively drills down into declarations, control blocks, and statements.

### Expression Generation
The `ExpressionGenerator` is responsible for creating typed expressions. It uses `TyperefProbs` to decide which types to instantiate [[backends/p4tools/modules/smith/common/expressions.h:23-52]()].
1.  **Type Selection**: `pickRndType` selects a P4 type (bit, bool, header, etc.) based on configured probabilities [[backends/p4tools/modules/smith/common/expressions.cpp:73-187]()].
2.  **Literal/Variable Selection**: Depending on the required type, it generates literals (e.g., `genIntLiteral`) or picks an existing variable from the `P4Scope` [[backends/p4tools/modules/smith/common/expressions.cpp:204-220](), [backends/p4tools/modules/smith/common/expressions.h:91-91]()].
3.  **Recursive Construction**: Complex expressions (binary, ternary, etc.) are built recursively up to a `MAX_DEPTH` (default 3) [[backends/p4tools/modules/smith/common/expressions.h:59-59](), [backends/p4tools/modules/smith/common/expressions.h:82-88]()].

### Declaration and Statement Generation
The `DeclarationGenerator` handles the creation of variables, constants, actions, and controls.
*   **Scope Management**: When generating a control or action, it calls `P4Scope::startLocalScope()` to push a new namespace and `P4Scope::endLocalScope()` upon completion [[backends/p4tools/modules/smith/common/declarations.cpp:113-122](), [backends/p4tools/modules/smith/common/declarations.cpp:171-181]()].
*   **Statement Dispatch**: `generateRandomStatementOrDeclaration` decides whether to produce a variable declaration, a constant, or an executable statement using `StatementGenerator` [[backends/p4tools/modules/smith/common/declarations.cpp:27-55]()].

### Data Flow: Generation to IR
The following diagram maps the generation logic to the resulting IR entities.

```mermaid
graph TD
    subgraph "Logic Space (P4Smith)"
        DG["DeclarationGenerator::genActionDeclaration()"]
        SG["StatementGenerator::genBlockStatement()"]
        EG["ExpressionGenerator::genExpression()"]
        PS["P4Scope::addToScope()"]
    end

    subgraph "IR Space (P4C)"
        ACT["IR::P4Action"]
        BLK["IR::BlockStatement"]
        VAR["IR::PathExpression"]
        CONST["IR::Constant"]
    end

    DG -->|creates| ACT
    SG -->|creates| BLK
    EG -->|creates| VAR
    EG -->|creates| CONST
    ACT -->|contains| BLK
    BLK -->|contains| VAR
    PS -.->|manages| VAR
```
**Sources:** [backends/p4tools/modules/smith/common/declarations.cpp:109-127](), [backends/p4tools/modules/smith/common/expressions.cpp:189-220](), [backends/p4tools/modules/smith/common/scope.cpp:1-50]()

## Target-Specific Extensions

P4Smith supports multiple targets by specializing the generator classes:
*   **Generic**: Targets `core.p4` and is used with `p4test` to validate general P4-16 compliance [[backends/p4tools/modules/smith/README.md:57-60]()].
*   **BMv2**: Supports `v1model.p4` and `psa.p4` architectures for the Behavioral Model [[backends/p4tools/modules/smith/README.md:61-65]()].
*   **DPDK**: Supports the `pna.p4` architecture for DPDK SoftNIC [[backends/p4tools/modules/smith/README.md:67-69]()].
*   **Tofino**: Supports `tna.p4` for Intel Tofino 1, often used to find bugs in the proprietary Tofino compiler [[backends/p4tools/modules/smith/README.md:71-74]()].

## Compilation Testing Scripts

P4Smith includes a shell script, `compilation-test.sh`, to automate the fuzzing process [[backends/p4tools/modules/smith/scripts/compilation-test.sh:1-6]()].

### Test Loop
The script performs the following steps in a loop:
1.  **Generation**: Runs the `p4smith` binary with a specific `--seed`, `--arch`, and `--target` to generate a random `.p4` file [[backends/p4tools/modules/smith/scripts/compilation-test.sh:81-82]()].
2.  **Compilation**: Invokes the target compiler (e.g., `p4c-bm2-ss`) on the generated file [[backends/p4tools/modules/smith/scripts/compilation-test.sh:88-90]()].
3.  **Bug Classification**: If compilation fails, the script checks the output against a list of `KNOWN_BUGS` (regular expressions) [[backends/p4tools/modules/smith/scripts/compilation-test.sh:11-32]()].
    *   If the error matches a known bug, it logs the encounter and continues [[backends/p4tools/modules/smith/scripts/compilation-test.sh:91-93]()].
    *   If the error is new, it aborts, signaling a potential new compiler bug [[backends/p4tools/modules/smith/scripts/compilation-test.sh:95-96]()].

### Known Bug Filtering
The script filters out documented issues such as unimplemented DPDK features or specific type-checking regressions (e.g., issue #5560) [[backends/p4tools/modules/smith/scripts/compilation-test.sh:12-20]()].

**Sources:**
*   [backends/p4tools/modules/smith/README.md:1-110]()
*   [backends/p4tools/modules/smith/common/expressions.cpp:25-220]()
*   [backends/p4tools/modules/smith/common/expressions.h:21-138]()
*   [backends/p4tools/modules/smith/common/declarations.cpp:25-189]()
*   [backends/p4tools/modules/smith/scripts/compilation-test.sh:1-102]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CPPLINT.cfg](CPPLINT.cfg)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/dpdk/CMakeLists.txt](backends/dpdk/CMakeLists.txt)
- [backends/dpdk/DPDK_context_schema.json](backends/dpdk/DPDK_context_schema.json)
- [backends/dpdk/DpdkXfail.cmake](backends/dpdk/DpdkXfail.cmake)
- [backends/dpdk/backend.cpp](backends/dpdk/backend.cpp)
- [backends/dpdk/backend.h](backends/dpdk/backend.h)
- [backends/dpdk/constants.h](backends/dpdk/constants.h)
- [backends/dpdk/control-plane/bfruntime_arch_handler.h](backends/dpdk/control-plane/bfruntime_arch_handler.h)
- [backends/dpdk/dbprint-dpdk.cpp](backends/dpdk/dbprint-dpdk.cpp)
- [backends/dpdk/dpdk.def](backends/dpdk/dpdk.def)
- [backends/dpdk/dpdkArch.cpp](backends/dpdk/dpdkArch.cpp)
- [backends/dpdk/dpdkArch.h](backends/dpdk/dpdkArch.h)
- [backends/dpdk/dpdkCheckExternInvocation.h](backends/dpdk/dpdkCheckExternInvocation.h)
- [backends/dpdk/dpdkContext.cpp](backends/dpdk/dpdkContext.cpp)
- [backends/dpdk/dpdkContext.h](backends/dpdk/dpdkContext.h)
- [backends/dpdk/dpdkHelpers.cpp](backends/dpdk/dpdkHelpers.cpp)
- [backends/dpdk/dpdkHelpers.h](backends/dpdk/dpdkHelpers.h)
- [backends/dpdk/dpdkProgram.cpp](backends/dpdk/dpdkProgram.cpp)
- [backends/dpdk/dpdkProgram.h](backends/dpdk/dpdkProgram.h)
- [backends/dpdk/dpdkProgramStructure.h](backends/dpdk/dpdkProgramStructure.h)
- [backends/dpdk/main.cpp](backends/dpdk/main.cpp)
- [backends/dpdk/midend.h](backends/dpdk/midend.h)
- [backends/dpdk/options.h](backends/dpdk/options.h)
- [backends/dpdk/spec.cpp](backends/dpdk/spec.cpp)
- [backends/dpdk/version.h.cmake](backends/dpdk/version.h.cmake)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/CMakeLists.txt](backends/p4tools/CMakeLists.txt)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/cmake/common.cmake](backends/p4tools/cmake/common.cmake)
- [backends/p4tools/common/CMakeLists.txt](backends/p4tools/common/CMakeLists.txt)
- [backends/p4tools/common/control_plane/CMakeLists.txt](backends/p4tools/common/control_plane/CMakeLists.txt)
- [backends/p4tools/modules/testgen/CMakeLists.txt](backends/p4tools/modules/testgen/CMakeLists.txt)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/example/README.md](bazel/example/README.md)
- [bazel/flex.bzl](bazel/flex.bzl)
- [bootstrap.sh](bootstrap.sh)
- [cmake/Abseil.cmake](cmake/Abseil.cmake)
- [cmake/BDWGC.cmake](cmake/BDWGC.cmake)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [cmake/Protobuf.cmake](cmake/Protobuf.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/config.h.cmake](cmake/config.h.cmake)
- [control-plane/CMakeLists.txt](control-plane/CMakeLists.txt)
- [control-plane/p4RuntimeArchHandler.cpp](control-plane/p4RuntimeArchHandler.cpp)
- [control-plane/p4RuntimeArchHandler.h](control-plane/p4RuntimeArchHandler.h)
- [control-plane/p4RuntimeArchStandard.cpp](control-plane/p4RuntimeArchStandard.cpp)
- [control-plane/p4RuntimeArchStandard.h](control-plane/p4RuntimeArchStandard.h)
- [control-plane/p4RuntimeSerializer.cpp](control-plane/p4RuntimeSerializer.cpp)
- [control-plane/p4RuntimeSerializer.h](control-plane/p4RuntimeSerializer.h)
- [control-plane/typeSpecConverter.cpp](control-plane/typeSpecConverter.cpp)
- [control-plane/typeSpecConverter.h](control-plane/typeSpecConverter.h)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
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
- [frontends/common/constantFolding.cpp](frontends/common/constantFolding.cpp)
- [frontends/common/constantFolding.h](frontends/common/constantFolding.h)
- [frontends/common/parseInput.cpp](frontends/common/parseInput.cpp)
- [frontends/common/parseInput.h](frontends/common/parseInput.h)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4-14/header_type.cpp](frontends/p4-14/header_type.cpp)
- [frontends/p4/directCalls.cpp](frontends/p4/directCalls.cpp)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/hierarchicalNames.cpp](frontends/p4/hierarchicalNames.cpp)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/p4/reassociation.h](frontends/p4/reassociation.h)
- [frontends/p4/toP4/toP4.cpp](frontends/p4/toP4/toP4.cpp)
- [frontends/p4/toP4/toP4.h](frontends/p4/toP4/toP4.h)
- [frontends/p4/typeChecking/typeChecker.cpp](frontends/p4/typeChecking/typeChecker.cpp)
- [frontends/p4/typeChecking/typeChecker.h](frontends/p4/typeChecking/typeChecker.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [ir/base.cpp](ir/base.cpp)
- [ir/base.def](ir/base.def)
- [ir/configuration.h](ir/configuration.h)
- [ir/dbprint-expression.cpp](ir/dbprint-expression.cpp)
- [ir/dbprint-p4.cpp](ir/dbprint-p4.cpp)
- [ir/dbprint-stmt.cpp](ir/dbprint-stmt.cpp)
- [ir/dbprint-type.cpp](ir/dbprint-type.cpp)
- [ir/dbprint.cpp](ir/dbprint.cpp)
- [ir/dbprint.h](ir/dbprint.h)
- [ir/expression.def](ir/expression.def)
- [ir/id.h](ir/id.h)
- [ir/indexed_vector.h](ir/indexed_vector.h)
- [ir/ir-inline.h](ir/ir-inline.h)
- [ir/ir.def](ir/ir.def)
- [ir/ir.h](ir/ir.h)
- [ir/json_generator.h](ir/json_generator.h)
- [ir/json_loader.h](ir/json_loader.h)
- [ir/json_parser.h](ir/json_parser.h)
- [ir/namemap.h](ir/namemap.h)
- [ir/node.cpp](ir/node.cpp)
- [ir/node.h](ir/node.h)
- [ir/pass_manager.cpp](ir/pass_manager.cpp)
- [ir/pass_manager.h](ir/pass_manager.h)
- [ir/type.cpp](ir/type.cpp)
- [ir/type.def](ir/type.def)
- [ir/vector.h](ir/vector.h)
- [ir/visitor.cpp](ir/visitor.cpp)
- [ir/visitor.h](ir/visitor.h)
- [ir/write_context.cpp](ir/write_context.cpp)
- [lib/alloc_trace.cpp](lib/alloc_trace.cpp)
- [lib/alloc_trace.h](lib/alloc_trace.h)
- [lib/backtrace_exception.cpp](lib/backtrace_exception.cpp)
- [lib/backtrace_exception.h](lib/backtrace_exception.h)
- [lib/big_int.h](lib/big_int.h)
- [lib/big_int_util.cpp](lib/big_int_util.cpp)
- [lib/big_int_util.h](lib/big_int_util.h)
- [lib/bitops.h](lib/bitops.h)
- [lib/bitrange.h](lib/bitrange.h)
- [lib/bitvec.cpp](lib/bitvec.cpp)
- [lib/bitvec.h](lib/bitvec.h)
- [lib/bug_helper.h](lib/bug_helper.h)
- [lib/crash.cpp](lib/crash.cpp)
- [lib/cstring.cpp](lib/cstring.cpp)
- [lib/cstring.h](lib/cstring.h)
- [lib/gc.cpp](lib/gc.cpp)
- [lib/gc.h](lib/gc.h)
- [lib/hash.cpp](lib/hash.cpp)
- [lib/hash.h](lib/hash.h)
- [lib/indent.cpp](lib/indent.cpp)
- [lib/indent.h](lib/indent.h)
- [lib/log.cpp](lib/log.cpp)
- [lib/log.h](lib/log.h)
- [lib/ltbitmatrix.h](lib/ltbitmatrix.h)
- [lib/match.cpp](lib/match.cpp)
- [lib/match.h](lib/match.h)
- [lib/n4.h](lib/n4.h)
- [lib/safe_vector.h](lib/safe_vector.h)
- [lib/set.h](lib/set.h)
- [lib/sourceCodeBuilder.h](lib/sourceCodeBuilder.h)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [lib/stringify.cpp](lib/stringify.cpp)
- [lib/stringify.h](lib/stringify.h)
- [lib/symbitmatrix.h](lib/symbitmatrix.h)
- [midend/local_copyprop.cpp](midend/local_copyprop.cpp)
- [midend/local_copyprop.h](midend/local_copyprop.h)
- [test/gtest/bitvec_test.cpp](test/gtest/bitvec_test.cpp)
- [test/gtest/cstring.cpp](test/gtest/cstring.cpp)
- [test/gtest/hash.cpp](test/gtest/hash.cpp)
- [test/gtest/indexed_vector.cpp](test/gtest/indexed_vector.cpp)
- [test/gtest/p4runtime.cpp](test/gtest/p4runtime.cpp)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec](testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-template.p4.spec](testdata/p4_16_samples_outputs/pna-example-template.p4.spec)
- [testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec](testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec)
- [testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec](testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/cpplint.diff](tools/cpplint.diff)
- [tools/cpplint.py](tools/cpplint.py)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)
- [tools/ir-generator/ir-generator-lex.l](tools/ir-generator/ir-generator-lex.l)
- [tools/ir-generator/ir-generator.ypp](tools/ir-generator/ir-generator.ypp)
- [tools/ir-generator/irclass.cpp](tools/ir-generator/irclass.cpp)
- [tools/ir-generator/irclass.h](tools/ir-generator/irclass.h)
- [tools/ir-generator/methods.cpp](tools/ir-generator/methods.cpp)
- [tools/ir-generator/type.cpp](tools/ir-generator/type.cpp)
- [tools/ir-generator/type.h](tools/ir-generator/type.h)
- [tools/testutils.py](tools/testutils.py)

</details>



This glossary defines technical terms, domain-specific jargon, and core implementation concepts used within the P4C compiler codebase. It is intended to help onboarding engineers navigate the modular architecture and the P4-specific domain logic.

## Core Compiler Concepts

### IR (Intermediate Representation)
The core data structure representing a P4 program. In P4C, the IR is a tree of immutable nodes.
*   **Definition**: IR nodes are defined in `.def` files (e.g., `ir/ir.def`, `ir/type.def`) and processed by the `ir-generator` tool to produce C++ classes [ir/ir.def:1-60]().
*   **Immutability**: IR nodes are generally immutable; transformations create new nodes rather than modifying existing ones [ir/ir.def:41-45]().
*   **Node Types**: Includes `Expression`, `StatOrDecl`, `Type`, and specialized P4 constructs like `P4Parser` and `P4Control` [ir/ir.def:90-131]().

### Visitor Pattern
The primary mechanism for traversing and manipulating the IR.
*   **Inspector**: A visitor that traverses the IR without modifying it, typically for analysis or type checking [ir/visitor.h:73]().
*   **Modifier**: A visitor that can modify IR nodes in-place (rarely used due to immutability).
*   **Transform**: A visitor that returns a new IR node, effectively transforming the tree [frontends/common/constantFolding.cpp:28-30]().
*   **Context**: The `Visitor_Context` tracks the path from the root to the current node during traversal [ir/visitor.h:47-69]().

### PassManager
Orchestrates a sequence of `Visitor` passes.
*   **Implementation**: `PassManager` executes a list of passes, stopping on errors if configured [ir/pass_manager.h:48-55]().
*   **Control Flow**: Supports conditional execution (`PassIf`) and repeated execution until a fixed point (`PassRepeated`) [ir/pass_manager.h:110-120]().

---

## Type System & Semantic Analysis

### TypeMap
A mapping from IR nodes (expressions, declarations) to their inferred types.
*   **Role**: Populated during the `TypeChecking` pass and used by backends to generate target code [frontends/p4/typeChecking/typeChecker.cpp:122-125]().
*   **Implementation**: Defined in `frontends/p4/typeMap.h`.

### ReferenceMap
Maps names (PathExpressions) to their corresponding declarations.
*   **Role**: Resolves scoping and identifier bindings [frontends/p4/typeChecking/typeChecker.cpp:21-22]().

### Unification
The process of finding a common type for two expressions, used heavily in type inference for generics and polymorphic operators.
*   **Implementation**: Managed by `TypeConstraints` and `TypeUnification` [frontends/p4/typeChecking/typeChecker.cpp:169-182]().

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **TypeType** | `IR::Type_Type` | The type of a type (e.g., the type of the word `bit<32>`) [ir/type.def:131-137](). |
| **InfInt** | `IR::Type_InfInt` | Arbitrary-precision integers used for literals before their width is constrained [frontends/common/constantFolding.cpp:39-42](). |
| **Canonical Type** | `Type::toCanonical()` | The simplified, unique representation of a type after resolving typedefs and type variables. |

---

## Frontend & Parsing

### Frontend Pipeline
The sequence of passes that converts raw P4 source into a semantically validated IR.
*   **Lexer/Parser**: Uses Flex (`p4lexer.ll`) and Bison (`p4parser.ypp`) to generate the initial IR [frontends/parsers/p4/p4parser.ypp:7-25]().
*   **Midend**: Target-independent transformations (e.g., inlining, constant folding) that prepare the IR for backends [frontends/common/constantFolding.cpp:1-20]().

### SourceInfo
Metadata attached to IR nodes indicating their original location in the source code (file, line, column).
*   **Implementation**: `Util::SourceInfo` [frontends/parsers/p4/p4parser.ypp:134]().

---

## Backends & Targets

### Backend
A target-specific component that translates the Midend IR into target code (e.g., JSON for BMv2, C for eBPF).
*   **BMv2 (Behavioral Model v2)**: The standard software switch target. Generates a JSON configuration [backends/bmv2/CMakeLists.txt:16-23]().
*   **eBPF**: Generates C code for the Linux kernel's Berkeley Packet Filter [backends/ebpf/CMakeLists.txt:1-10]().
*   **DPDK**: Targets the DPDK SoftNic/SWX pipeline [backends/dpdk/dpdkArch.h:1-20]().

### Architecture (Arch)
Defines the P4 programmable blocks (e.g., Parsers, Controls) and intrinsics available for a target.
*   **v1model**: The legacy architecture for BMv2 `simple_switch` [backends/bmv2/CMakeLists.txt:142-145]().
*   **PSA (Portable Switch Architecture)**: A standardized architecture for network switches [backends/bmv2/CMakeLists.txt:157-165]().
*   **PNA (Portable NIC Architecture)**: Standardized architecture for SmartNICs [backends/bmv2/CMakeLists.txt:169-175]().

---

## Control Plane & Tooling

### P4Runtime
A framework for controlling P4 switches. The compiler generates `P4Info` files (Protobuf) describing the program's control plane interface.
*   **Serializer**: `P4RuntimeSerializer` handles the conversion of IR objects (tables, actions) into Protobuf messages [control-plane/p4RuntimeSerializer.cpp:63-86]().

### P4Tools
A sub-platform within P4C for automated testing and analysis.
*   **P4Testgen**: Generates test cases (packets and control plane entries) using symbolic execution [README.md:85]().

---

## System Architecture Diagrams

### Data Flow: From Source to Target
The following diagram maps the logical stages of compilation to the primary C++ classes and file structures.

Title: P4C Compilation Data Flow
```mermaid
graph TD
    subgraph "Frontend Space"
        Source["P4 Source Code"] --> Lexer["p4lexer.ll / v1lexer.ll"]
        Lexer --> Parser["P4::P4Parser (Bison)"]
        Parser --> RawIR["Raw IR Tree"]
        RawIR --> TypeCheck["P4::TypeChecking"]
        TypeCheck --> RefMap["P4::ReferenceMap"]
        TypeCheck --> TMap["P4::TypeMap"]
    end

    subgraph "Midend / Optimization"
        TMap --> ConstFold["P4::DoConstantFolding"]
        ConstFold --> MidIR["Optimized IR"]
    end

    subgraph "Backend Space"
        MidIR --> BMv2["P4::BMV2::Backend"]
        MidIR --> EBPF["P4::EBPF::Backend"]
        BMv2 --> JSON["target.json"]
        EBPF --> CCode["target.c"]
    end

    subgraph "Control Plane Space"
        MidIR --> P4RT["P4::P4RuntimeSerializer"]
        P4RT --> P4Info["p4info.pb.txt"]
    end
```
Sources: [frontends/parsers/p4/p4parser.ypp:12-25](), [frontends/p4/typeChecking/typeChecker.cpp:32-48](), [frontends/common/constantFolding.cpp:55-90](), [control-plane/p4RuntimeSerializer.cpp:93-120]()

### IR Node Hierarchy
Mapping the logical P4 language constructs to their IR definitions in the code.

Title: Natural Language to IR Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        P4Prog["'A P4 Program'"]
        P4Parser["'A Parser State'"]
        P4Table["'A Match-Action Table'"]
        P4Type["'A 32-bit Integer'"]
    end

    subgraph "Code Entity Space (ir/*.def)"
        P4Prog --- IRProg["IR::P4Program"]
        P4Parser --- IRState["IR::ParserState"]
        P4Table --- IRTable["IR::P4Table"]
        P4Type --- IRBits["IR::Type_Bits (size=32)"]
    end

    IRProg --> IRState
    IRState --> IRTable
    IRTable --> IRBits
```
Sources: [ir/ir.def:61-87](), [ir/ir.def:90-129](), [ir/type.def:182-200]()

---

## Infrastructure & Build

### Driver
The `p4c` Python script that provides a unified interface for invoking the frontend and specific backends based on the `--target` and `--arch` flags [README.md:98-101]().

### Garbage Collection
P4C uses the **Boehm-Demers-Weiser** conservative garbage collector to manage IR node memory, as the immutable tree structure leads to high allocation rates [README.md:38](), [CMakeLists.txt:47]().

Sources:
- `frontends/p4/typeChecking/typeChecker.cpp`
- `ir/ir.def`
- `ir/type.def`
- `ir/visitor.h`
- `control-plane/p4RuntimeSerializer.cpp`
- `frontends/parsers/p4/p4parser.ypp`
- `frontends/common/constantFolding.cpp`
- `README.md`
- `CMakeLists.txt`
- `docs/README.md`