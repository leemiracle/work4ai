# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [mkdocs.yml](mkdocs.yml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/revng/internal/cli/_commands/process_docs_yaml/__init__.py](python/revng/internal/cli/_commands/process_docs_yaml/__init__.py)
- [python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl)
- [python/revng/pypeline/pyproject.toml](python/revng/pypeline/pyproject.toml)
- [share/doc/revng/assets/logo.svg](share/doc/revng/assets/logo.svg)
- [share/doc/revng/developer-manual/code-discovery.md](share/doc/revng/developer-manual/code-discovery.md)
- [share/doc/revng/developer-manual/index.md](share/doc/revng/developer-manual/index.md)
- [share/doc/revng/index.md](share/doc/revng/index.md)
- [share/doc/revng/references/ptml.md](share/doc/revng/references/ptml.md)
- [share/doc/revng/stylesheets/main.css](share/doc/revng/stylesheets/main.css)
- [share/doc/revng/stylesheets/theme.css](share/doc/revng/stylesheets/theme.css)
- [share/doc/revng/user-manual/index.md](share/doc/revng/user-manual/index.md)
- [share/doc/revng/user-manual/initial-setup.md](share/doc/revng/user-manual/initial-setup.md)
- [share/doc/revng/user-manual/key-concepts/metaaddress.md](share/doc/revng/user-manual/key-concepts/metaaddress.md)
- [share/doc/revng/user-manual/key-concepts/model.md](share/doc/revng/user-manual/key-concepts/model.md)
- [share/doc/revng/what-is-revng.md](share/doc/revng/what-is-revng.md)

</details>



RevNG is a binary analysis and decompilation framework designed to ingest compiled binaries, lift machine code into LLVM IR, perform rigorous analyses, and emit readable, high-quality C source code and associated build artifacts.

## Purpose and Scope

RevNG facilitates multi-architecture binary analysis, lifting, optimization, and decompilation. By maintaining a centralized representation of the binary (`model::Binary`) and utilizing an extensible pipeline architecture, it bridges raw binary executables and high-level C semantics.

For details on the primary building blocks, see [Key Concepts and Terminology](#1.1). For an overview of the end-to-end pipeline and data flow, see [System Architecture and Data Flow](#1.2). For information on command-line interfaces and entry points, see [Command-Line Tools and Entry Points](#1.3).

Sources: [CMakeLists.txt:1-12](), [lib/CMakeLists.txt:1-57]()

## 1.1. Key Concepts and Terminology

RevNG relies on several foundational concepts and data structures to represent binaries, intermediate representations, calling conventions, and formatting metadata. Core entities include `model::Binary`, which defines the persistent representation of types, functions, and segments; LLVM IR, which houses the lifted machine code; Control Flow Graphs (CFGs); CPU State Variables (`CSVs`); Application Binary Interfaces (`ABIs`); Plain Text Markup Language (`PTML`) for structured code views; the Clift MLIR dialect; and `MetaAddress` for precise program location tracking.

For a comprehensive explanation of these entities and how they are defined in the codebase, see [Key Concepts and Terminology](#1.1).

Sources: [include/revng/Model/IRHelpers.h:1-66](), [share/doc/revng/references/ptml.md:1-25]()

## 1.2. System Architecture and Data Flow

The RevNG framework processes binaries through a staged pipeline where importers parse binary formats into `model::Binary`, a lifter translates instructions into LLVM IR, isolation passes extract functions, and backend components emit C code or MLIR-based transformations (Clift). 

The following diagram bridges natural language components to their corresponding code entities and files in the repository:

```mermaid
flowchart TD
    BinaryImporter["ELF/PE/MachO Importers\nBinaryImporter"] --> Model["Binary Model\nmodel::Binary"]
    Model --> Lifter["Lifting Engine\nCodeGenerator / LibTcg"]
    Lifter --> IR["LLVM IR & CFG\nllvm::Module / GeneratedCodeBasicInfo"]
    IR --> Isolate["Function Isolation\nIsolateFunctions / EnforceABI"]
    Isolate --> Canonicalize["IR Canonicalization\nCanonicalize / TypeShrinking"]
    Canonicalize --> Clift["Clift Dialect & Backend\nClift / CEmitter"]
    Clift --> Output["C Output & PTML\nPTML / Yield"]

    subgraph "Code Entity Mapping"
        BinaryImporter
        Model
        Lifter
        IR
        Isolate
        Canonicalize
        Clift
        Output
    end
```
Sources: [lib/CMakeLists.txt:1-57](), [share/doc/revng/developer-manual/code-discovery.md:1-35]()

For a detailed breakdown of the execution flow, savepoints, and container management, see [System Architecture and Data Flow](#1.2).

Sources: [python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl:1-40](), [share/doc/revng/developer-manual/code-discovery.md:1-50]()

## 1.3. Command-Line Tools and Entry Points

RevNG exposes functionality through a unified driver (`revng`), specialized standalone binaries under `tools/` (such as `model apply/diff/opt`, `clift-opt`, `merge-llvm`, and pypeline runner scripts), and internal helper utilities residing in `libexec/revng`. 

The following diagram maps high-level user entry points to concrete executable binaries and command structures:

```mermaid
flowchart LR
    UserCLI["User CLI Driver\nscripts/revng"] --> PythonDriver["Python CLI Commands\nrevng.internal.cli"]
    PythonDriver --> CXXTools["C++ Tool Binaries\ntools/ / libexec/revng"]
    CXXTools --> PipeRunner["Pypeline Runner\nrevng.pypeline.main:run"]

    subgraph "Execution Pathways"
        UserCLI
        PythonDriver
        CXXTools
        PipeRunner
    end
```
Sources: [python/CMakeLists.txt:159-193](), [python/revng/pypeline/pyproject.toml:1-37]()

For detailed documentation on command-line options, invocation patterns, and helper binaries, see [Command-Line Tools and Entry Points](#1.3).

Sources: [python/CMakeLists.txt:159-193](), [python/revng/pypeline/pyproject.toml:1-20]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Helpers.h](include/revng/Model/Helpers.h)
- [include/revng/Support/BasicBlockID.h](include/revng/Support/BasicBlockID.h)
- [include/revng/Support/Debug.h](include/revng/Support/Debug.h)
- [include/revng/Support/ExplicitSpecializations.h](include/revng/Support/ExplicitSpecializations.h)
- [include/revng/Support/MetaAddress.h](include/revng/Support/MetaAddress.h)
- [lib/Support/BasicBlockID.cpp](lib/Support/BasicBlockID.cpp)
- [lib/Support/Debug.cpp](lib/Support/Debug.cpp)
- [lib/Support/MetaAddress.cpp](lib/Support/MetaAddress.cpp)
- [share/doc/revng/references/ptml.md](share/doc/revng/references/ptml.md)
- [share/doc/revng/stylesheets/theme.css](share/doc/revng/stylesheets/theme.css)
- [share/doc/revng/user-manual/index.md](share/doc/revng/user-manual/index.md)
- [share/doc/revng/user-manual/initial-setup.md](share/doc/revng/user-manual/initial-setup.md)
- [share/doc/revng/user-manual/key-concepts/metaaddress.md](share/doc/revng/user-manual/key-concepts/metaaddress.md)
- [share/doc/revng/user-manual/key-concepts/model.md](share/doc/revng/user-manual/key-concepts/model.md)
- [share/doc/revng/what-is-revng.md](share/doc/revng/what-is-revng.md)

</details>



## Purpose and Scope

This page defines the essential terminology and foundational concepts used throughout the revng decompilation framework. Understanding these terms (`model::Binary`, `LLVM IR`, `CFG`, `CSVs`, `ABI`, `PTML`, `Clift`, `MetaAddress`) is crucial for working with any component of the system. For information about the overall architecture and pipeline flow, see [System Architecture and Data Flow](#1.2).

---

## Core Data Structures and Identifiers

### model::Binary

The `model::Binary` is the central data structure representing all knowledge about the analyzed binary. It persists throughout the entire pipeline and accumulates information from each analysis stage, acting as the project configuration and model store [share/doc/revng/what-is-revng.md:10]().

Diagram: Binary Model Structure (Natural Language Space to Code Entity Space)
```mermaid
graph TB
    Binary["model::Binary"]
    Segments["Segments<br/>Memory layout"]
    Functions["Functions<br/>Discovered functions"]
    Types["TypeDefinitions<br/>Type information"]
    DynFuncs["ImportedDynamicFunctions<br/>External symbols"]
    Prototype["DefaultPrototype<br/>Fallback function signature"]
    
    Binary --> Segments
    Binary --> Functions
    Binary --> Types
    Binary --> DynFuncs
    Binary --> Prototype
    
    Functions --> FuncProto["prototype()<br/>Function signature"]
    Functions --> Entry["Entry()<br/>MetaAddress"]
    
    Types --> Struct["StructDefinition"]
    Types --> Union["UnionDefinition"]
    Types --> Typedef["TypedefDefinition"]
    
    style Binary fill:#000000
```
Sources: [share/doc/revng/what-is-revng.md:10-15](), [include/revng/Model/Helpers.h:27-52]()

---

### MetaAddress

A `MetaAddress` represents a code or data address with embedded type information distinguishing different address spaces or execution modes [include/revng/Support/MetaAddress.h:37-74]().

Diagram: MetaAddress Structure and Enums
```mermaid
graph LR
    MA["MetaAddress"]
    
    MA --> Epoch["epoch()<br/>Address space ID"]
    MA --> Addr["address()<br/>Numeric address"]
    MA --> Type["type()<br/>MetaAddressType::Values"]
    
    Type --> CodeArm["Code_arm"]
    Type --> CodeThumb["Code_arm_thumb"]
    Type --> CodeX86["Code_x86_64"]
    Type --> Invalid["Invalid"]
```
Sources: [include/revng/Support/MetaAddress.h:37-74](), [lib/Support/MetaAddress.cpp:16-59]()

---

### BasicBlockID

A `BasicBlockID` uniquely identifies a basic block combining its start `MetaAddress` and an optional inlining index [include/revng/Support/BasicBlockID.h:12-38]().

Diagram: BasicBlockID Mapping
```mermaid
graph TB
    BBID["BasicBlockID"]
    BBID --> Start["start()<br/>MetaAddress"]
    BBID --> Index["inliningIndex()<br/>uint64_t"]
    
    Start --> MA["0x0:0x401000:Code_x86_64"]
    Index --> Val["0 = not inlined, >0 = inlined instance"]
```
Sources: [include/revng/Support/BasicBlockID.h:12-38](), [lib/Support/BasicBlockID.cpp:13-36]()

---

## Intermediate Representations and Dialects

### LLVM IR

LLVM Intermediate Representation (IR) is the primary IR used across revng for optimization, analysis, and transformation passes [share/doc/revng/what-is-revng.md:20-22]().

Diagram: LLVM IR Pipeline Integration
```mermaid
graph TB
    MachineCode["Machine Code"] -->|LibTcg Lifting| LLVMIR["LLVM IR<br/>llvm::Module"]
    LLVMIR -->|Pass Pipeline| Passes["Analysis & Optimization Passes<br/>llvm::FunctionPass"]
    Passes -->|Canonicalization| CanonicalIR["Canonical LLVM IR"]
```
Sources: [share/doc/revng/what-is-revng.md:19-22]()

---

### Clift

Clift is the custom MLIR (Multi-Level Intermediate Representation) dialect developed in revng to bridge LLVM IR and high-level C code generation.

Diagram: Clift Dialect Role
```mermaid
graph LR
    LLVMIR["LLVM IR"] -->|Clifter| CliftDialect["Clift MLIR Dialect<br/>clift::* operations"]
    CliftDialect -->|Legalization & Opt| OptimizedClift["Optimized Clift"]
    OptimizedClift -->|CBackend| CEmitter["CEmitter<br/>C Code Generation"]
```
Sources: [share/doc/revng/what-is-revng.md:7-8]()

---

## Execution State and Control Flow

### CFG (Control Flow Graph)

The Control Flow Graph represents the structure of functions as basic blocks connected by typed control flow edges.

Diagram: CFG Structure
```mermaid
graph TB
    CFG["efa::ControlFlowGraph"]
    CFG --> Entry["Entry Address"]
    CFG --> Blocks["SortedVector of BasicBlock"]
    Blocks --> Block["efa::BasicBlock"]
    Block --> Succs["Successors<br/>DirectBranch, CallEdge, Return"]
```
Sources: [include/revng/Support/BasicBlockID.h:12-38]()

---

### CSVs (CPU State Variables)

CSVs (CPU State Variables) are LLVM global variables representing processor registers and CPU state flags during early lifting stages [share/doc/revng/what-is-revng.md:19-20]().

Diagram: CSV Lifecycle
```mermaid
graph LR
    Lift["Binary Lifting"] -->|Global Variables| CSVs["@rax, @rsp, @pc"]
    CSVs -->|PromoteCSVs Pass| LocalAlloca["Local Alloca Variables"]
    LocalAlloca -->|EnforceABI Pass| FunctionArgs["Function Arguments & Returns"]
```
Sources: [share/doc/revng/what-is-revng.md:19-20]()

---

## Architecture and Interface

### ABI (Application Binary Interface)

The ABI subsystem defines function calling conventions, register usages for arguments and return values, and stack layout rules.

Diagram: ABI Definition Layout
```mermaid
graph TB
    ABI["abi::Definition"]
    ABI --> Args["ArgumentsRegisters"]
    ABI --> Rets["ReturnValueRegisters"]
    ABI --> Preserved["PreservedRegisters"]
    ABI --> Layout["abi::FunctionType::Layout"]
```
Sources: [include/revng/Model/Helpers.h:54-71]()

---

## Markup and Output

### PTML (Plain Text Markup Language)

PTML is an XML-based markup format used to enrich plain text and generated C code with metadata for syntax highlighting, navigation, and user actions [share/doc/revng/references/ptml.md:1-35]().

Diagram: PTML Attributes Hierarchy
```mermaid
graph TB
    PTML["PTML Node<br/>div / span"]
    PTML --> Syntax["Syntax Attributes<br/>data-scope, data-token"]
    PTML --> Navigation["Navigation Attributes<br/>Source location references"]
    PTML --> Action["Action Attributes<br/>Context for UI edits e.g. rename"]
```
Sources: [share/doc/revng/references/ptml.md:1-43]()

---

# Page: System Architecture and Data Flow

# System Architecture and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/Lift/VariableManager.h](include/revng/Lift/VariableManager.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [include/revng/Support/NewPC.h](include/revng/Support/NewPC.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/CliftTransforms/TypeRefinementWithEFA.cpp](lib/CliftTransforms/TypeRefinementWithEFA.cpp)
- [lib/HelperArgumentsAnalysis/CMakeLists.txt](lib/HelperArgumentsAnalysis/CMakeLists.txt)
- [lib/HelperArgumentsAnalysis/FixHelpers.cpp](lib/HelperArgumentsAnalysis/FixHelpers.cpp)
- [lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp](lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [python/revng/internal/cli/_commands/test_docs/__init__.py](python/revng/internal/cli/_commands/test_docs/__init__.py)
- [python/revng/internal/cli/_commands/test_docs/doctest_runner.py](python/revng/internal/cli/_commands/test_docs/doctest_runner.py)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)
- [share/doc/revng/developer-manual/qemu-helpers.md](share/doc/revng/developer-manual/qemu-helpers.md)
- [share/doc/revng/references/cli/revng-common.md](share/doc/revng/references/cli/revng-common.md)
- [share/doc/revng/references/cli/revng-merge-llvm.md](share/doc/revng/references/cli/revng-merge-llvm.md)
- [share/doc/revng/references/cli/revng-ptml.md](share/doc/revng/references/cli/revng-ptml.md)
- [share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md](share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md)
- [share/doc/revng/user-manual/tutorial/comments-and-local-variables.md](share/doc/revng/user-manual/tutorial/comments-and-local-variables.md)
- [share/doc/revng/user-manual/tutorial/editing-types-in-c.md](share/doc/revng/user-manual/tutorial/editing-types-in-c.md)
- [share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md](share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md)

</details>



## Purpose and Scope

This document explains the overall architecture and data flow of the `revng` decompilation framework, detailing how binary executables are transformed into C source code through a series of modular stages. It covers container types, pipeline branches orchestrated by the Pipebox framework, intermediate representations, and how major C++ classes and analyses interact.

Sources: `[python/revng/internal/pipeline.yml:1-50]`, `[lib/Pipebox/Pipebox.cpp:1-50]()`

---

## Pipeline Architecture Overview

The `revng` pipeline processes binaries through sequential transformation phases, migrating data from raw binary bytes into `model::Binary` structures, lifted LLVM IR modules, isolated per-function LLVM IR, Clift MLIR representations, and finally emitting C source code annotated with PTML markup.

Title: End-to-End Pipeline Flow and Code Entities
```mermaid
graph TB
    BinFile["Binary Files"]
    BinariesContainer["BinariesContainer"]
    ImportBinary["ParseBinaryAnalysis<br/>(parse-binary)"]
    
    LiftPipe["Lift<br/>(lift)"]
    LLVMRoot["LLVMRootContainer"]
    
    CollectCFG["CollectCFG<br/>(collect-cfg)"]
    CFGMap["CFGMap"]
    
    IsolatePipe["Isolate<br/>(isolate)"]
    LLVMFunc["LLVMFunctionContainer"]
    
    EnforceABI["EnforceABI<br/>(enforce-abi)"]
    PromoteCSV["PromoteCSVs<br/>(promote-csvs)"]
    
    SegregateStack["SegregateStackAccesses<br/>(segregate-stack-accesses)"]
    
    Clifter["Clifter<br/>(llvm-to-clift)"]
    CliftFunc["CliftFunctionContainer"]
    
    EmitC["EmitC<br/>(emit-c)"]
    PTMLFunc["PTMLCFunctionContainer"]
    
    DecompileSingle["DecompileToSingleFile<br/>(decompile-to-single-file)"]
    PTMLSingle["PTMLCContainer"]

    BinFile --> BinariesContainer
    BinariesContainer --> ImportBinary
    ImportBinary --> BinariesContainer
    BinariesContainer --> LiftPipe
    LiftPipe --> LLVMRoot
    LLVMRoot --> CollectCFG
    CollectCFG --> CFGMap
    CFGMap --> IsolatePipe
    LLVMRoot --> IsolatePipe
    IsolatePipe --> LLVMFunc
    LLVMFunc --> EnforceABI
    EnforceABI --> LLVMFunc
    LLVMFunc --> PromoteCSV
    PromoteCSV --> LLVMFunc
    LLVMFunc --> SegregateStack
    SegregateStack --> LLVMFunc
    LLVMFunc --> Clifter
    Clifter --> CliftFunc
    CliftFunc --> EmitC
    EmitC --> PTMLFunc
    PTMLFunc --> DecompileSingle
    DecompileSingle --> PTMLSingle
```

Sources: `[python/revng/internal/pipeline.yml:115-201]`, `[lib/Pipebox/Pipebox.cpp:98-149]()`

---

## Container Types and Their Roles

Containers are typed storage units declared in the pipeline configuration and managed by the Pipebox orchestration engine. They hold intermediate data objects across pipeline boundaries.

Title: Core Container Hierarchy and Classes
```mermaid
graph TD
    subgraph "Input Layer"
        BinariesContainer["BinariesContainer"]
    end
    
    subgraph "LLVM Layer"
        LLVMRootContainer["LLVMRootContainer"]
        LLVMFunctionContainer["LLVMFunctionContainer"]
    end
    
    subgraph "Analysis Layer"
        CFGMap["CFGMap"]
    end
    
    subgraph "MLIR Layer"
        CliftFunctionContainer["CliftFunctionContainer"]
        CliftModuleContainer["CliftModuleContainer"]
    end
    
    subgraph "Output Layer"
        PTMLCFunctionContainer["PTMLCFunctionContainer"]
        PTMLCContainer["PTMLCContainer"]
    end

    BinariesContainer --> LLVMRootContainer
    LLVMRootContainer --> CFGMap
    LLVMRootContainer --> LLVMFunctionContainer
    LLVMFunctionContainer --> CliftFunctionContainer
    CliftFunctionContainer --> PTMLCFunctionContainer
    PTMLCFunctionContainer --> PTMLCContainer
```

| Container Class | Kind | Contents | Key Registration / Usage |
|----------------|------|----------|--------------------------|
| `BinariesContainer` | Binary | Raw binary images (`ELF`, `PE/COFF`, `Mach-O`) | `[lib/Pipebox/Pipebox.cpp:73]()` |
| `LLVMRootContainer` | Binary | Single `llvm::Module` containing lifted code | `[lib/Pipebox/Pipebox.cpp:84]()` |
| `LLVMFunctionContainer` | Function | Map of `ObjectID` to isolated `llvm::Module` | `[lib/Pipebox/Pipebox.cpp:83]()` |
| `CFGMap` | Function | Control flow graphs and basic block metadata | `[lib/Pipebox/Pipebox.cpp:76]()` |
| `CliftFunctionContainer` | Function | Map of `ObjectID` to Clift MLIR modules | `[lib/Pipebox/Pipebox.cpp:77]()` |
| `CliftModuleContainer` | Binary | Global Clift module (types and global variables) | `[lib/Pipebox/Pipebox.cpp:78]()` |
| `PTMLCFunctionContainer` | Function | Per-function C code with PTML annotations | `[lib/Pipebox/Pipebox.cpp:87]()` |
| `PTMLCContainer` | Binary | Merged single-file C output | `[lib/Pipebox/Pipebox.cpp:86]()` |

Sources: `[python/revng/internal/pipeline.yml:21-76]`, `[lib/Pipebox/Pipebox.cpp:69-90]()`

---

## Pipeline Branches and Execution Stages

The pipeline is organized into declarative branches within `pipeline.yml`. Each branch executes a series of tasks, pipes, and analyses.

Title: Pipeline Branch Dependencies
```mermaid
graph LR
    LiftBranch["lift"]
    CollectCFGBranch["collect-cfg"]
    IsolateBranch["isolate"]
    EnforceABIBranch["enforce-abi"]
    DetectStack["detect-stack-size"]
    BackendBranch["backend"]

    LiftBranch --> CollectCFGBranch
    CollectCFGBranch --> IsolateBranch
    IsolateBranch --> EnforceABIBranch
    EnforceABIBranch --> DetectStack
    DetectStack --> BackendBranch
```

Sources: `[python/revng/internal/pipeline.yml:115-201]()`

---

## Data Transformation Flow and Component Interaction

As execution proceeds, data structures such as `model::Binary`, `VariableManager`, and LLVM modules evolve. The following diagram illustrates how core C++ components interact during the analysis and translation pipeline.

Title: Component Interaction and Data Flow
```mermaid
graph TD
    subgraph "Model Space"
        BinaryModel["model::Binary"]
        ImportTypes["ImportTypes<br/>(ImportTypes.cpp)"]
    end

    subgraph "Lifting Space"
        VarManager["VariableManager<br/>(VariableManager.h)"]
        AccessFixer["AccessFixer<br/>(FixHelpers.cpp)"]
        NewPC["NewPCHelper<br/>(NewPC.h)"]
    end

    subgraph "Backend Space"
        Clifter["Clifter<br/>(Clifter.h)"]
        EmitC["EmitC<br/>(EmitC.h)"]
    end

    BinaryModel --> ImportTypes
    ImportTypes --> Clifter
    VarManager --> AccessFixer
    VarManager --> NewPC
    NewPC --> Clifter
    Clifter --> EmitC
```

- `VariableManager`: Manages CPU state globals (`env`) and temporary variables during lifting `[include/revng/Lift/VariableManager.h:45-78]()`.
- `AccessFixer`: Fixes memory accesses against CPU state offsets using `aua::Annotation` `[lib/HelperArgumentsAnalysis/FixHelpers.cpp:104-120]()`.
- `NewPCHelper`: Embeds instruction metadata (`newpc`) to track instruction IDs, sizes, and jump targets in LLVM IR `[include/revng/Support/NewPC.h:26-28]()`.
- `ImportTypes`: Imports model types into the Clift MLIR module `[lib/CliftPipes/ImportTypes.cpp:13-15]()`.

Sources: `[include/revng/Lift/VariableManager.h:45-78]`, `[lib/HelperArgumentsAnalysis/FixHelpers.cpp:104-120]`, `[include/revng/Support/NewPC.h:26-28]`, `[lib/CliftPipes/ImportTypes.cpp:13-25]()`

---

## Orchestration: The Pipebox Framework

Pipebox coordinates execution via explicit registration of containers, single-output pipes, function pipes, and model analyses. C++ components are registered into the pipeline registry using registration macros.

```cpp
REGISTER(Container, LLVMRootContainer);
REGISTER(SingleOutputPipeRun, Lift);
REGISTER(FunctionPipeRun, Isolate);
REGISTER(Analysis, ParseBinaryAnalysis);
```

Sources: `[lib/Pipebox/Pipebox.cpp:62-169]()`

---

## Build System Integration

The build system defines modular libraries (`revngPipebox`, `revngCanonicalize`, `revngClift`, `revngLift`, `revngModel`, `revngSupport`) that encapsulate distinct pipeline phases and inter-component dependencies.

Sources: `[lib/Pipebox/CMakeLists.txt:5-31]`, `[lib/Canonicalize/CMakeLists.txt:5-31]()`

---

# Page: Command-Line Tools and Entry Points

# Command-Line Tools and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/TypeDefinition.h](include/revng/Model/TypeDefinition.h)
- [include/revng/Model/TypeSystemPrinter.h](include/revng/Model/TypeSystemPrinter.h)
- [include/revng/Support/CDataModel.h](include/revng/Support/CDataModel.h)
- [lib/Model/TypeSystemPrinter.cpp](lib/Model/TypeSystemPrinter.cpp)
- [lib/Support/CDataModel.cpp](lib/Support/CDataModel.cpp)
- [python/revng/README.md](python/revng/README.md)
- [python/revng/internal/README.md](python/revng/internal/README.md)
- [python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py](python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py)
- [python/revng/internal/cli/_commands/fetch_debuginfo/common.py](python/revng/internal/cli/_commands/fetch_debuginfo/common.py)
- [python/revng/internal/cli/_commands/generate_migrations/__init__.py](python/revng/internal/cli/_commands/generate_migrations/__init__.py)
- [python/revng/internal/cli/_commands/hard_purge.py](python/revng/internal/cli/_commands/hard_purge.py)
- [python/revng/internal/cli/_commands/merge_dynamic/__init__.py](python/revng/internal/cli/_commands/merge_dynamic/__init__.py)
- [python/revng/internal/cli/_commands/merge_dynamic/merge_dynamic.py](python/revng/internal/cli/_commands/merge_dynamic/merge_dynamic.py)
- [python/revng/internal/cli/_commands/model_compare.py](python/revng/internal/cli/_commands/model_compare.py)
- [python/revng/internal/cli/_commands/model_to_json/__init__.py](python/revng/internal/cli/_commands/model_to_json/__init__.py)
- [python/revng/internal/cli/_commands/opt.py](python/revng/internal/cli/_commands/opt.py)
- [python/revng/internal/cli/_commands/override_by_name.py](python/revng/internal/cli/_commands/override_by_name.py)
- [python/revng/internal/cli/_commands/tar_to_yaml.py](python/revng/internal/cli/_commands/tar_to_yaml.py)
- [python/revng/internal/cli/revng.py](python/revng/internal/cli/revng.py)
- [python/revng/internal/cli/support.py](python/revng/internal/cli/support.py)
- [python/revng/internal/pyproject.toml](python/revng/internal/pyproject.toml)
- [python/revng/internal/support/__init__.py](python/revng/internal/support/__init__.py)
- [python/revng/internal/support/collect.py](python/revng/internal/support/collect.py)
- [python/scripts/revng](python/scripts/revng)
- [tests/abi/tools/ensure-rft-equivalence/Main.cpp](tests/abi/tools/ensure-rft-equivalence/Main.cpp)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/clift-opt/CMakeLists.txt](tools/clift-opt/CMakeLists.txt)
- [tools/clift-opt/Main.cpp](tools/clift-opt/Main.cpp)
- [tools/lddtree/Main.cpp](tools/lddtree/Main.cpp)
- [tools/model/apply/Main.cpp](tools/model/apply/Main.cpp)
- [tools/model/diff/Main.cpp](tools/model/diff/Main.cpp)
- [tools/model/export/type-graph/Main.cpp](tools/model/export/type-graph/Main.cpp)
- [tools/model/import/debug-info/Main.cpp](tools/model/import/debug-info/Main.cpp)
- [tools/model/opt/Main.cpp](tools/model/opt/Main.cpp)

</details>



This page documents the command-line interface infrastructure of `revng`, including the main Python driver (`revng`), standalone binary and model utilities residing under `tools/` (such as model apply/diff/opt, `clift-opt`, `merge-llvm`, and `lddtree`), pypeline runner integrations, and `libexec` helper mechanisms.

---

## 1. Python Driver and CLI Infrastructure (`revng`)

The primary user-facing entry point for `revng` is the Python wrapper script located at `python/scripts/revng` [python/scripts/revng:1-33](). When executed, it checks whether it is running inside a virtual environment and re-executes using the base interpreter if required [python/scripts/revng:11-16](). It then configures `sys.path` using `sysconfig` to include the local `purelib` build products [python/scripts/revng:17-26]() and invokes `revng.internal.cli.revng:main` [python/scripts/revng:28-33]().

The core CLI implementation is driven by Click and structured via `python/revng/internal/cli/revng.py` [python/revng/internal/cli/revng.py:1-234]() and `python/revng/internal/cli/support.py` [python/revng/internal/cli/support.py:1-134](). 

### Key CLI Components
* **`GroupRegistry`**: Dynamically registers Click groups and maps commands to external executables located in `libexec/revng` [python/revng/internal/cli/revng.py:64-152](). It resolves command paths by inspecting executable names relative to the directory layout and linking them to appropriate command groups [python/revng/internal/cli/revng.py:123-146]().
* **Wrappers (`WRAPPER_REGISTRY`)**: Provides execution environment prefixes for debugging or profiling utilities, such as `valgrind` (`ValgrindWrapperOption`), `perf`, `gdb`, `lldb`, `heaptrack`, and generic shell wrappers (`WrapperWrapperOption`) [python/revng/internal/cli/revng.py:30-61]().
* **Search Prefixes & ASAN Support**: `search_prefixes()` identifies directories where revng components and plugins reside [python/revng/internal/cli/support.py:20-29](). `handle_asan()` injects dynamic library preloads (`libasan` or `libclang_rt.asan`) and configures `ASAN_OPTIONS` when AddressSanitizer builds are detected [python/revng/internal/cli/support.py:44-66]().
* **Command Build Execution**: `build_command_with_loads()` constructs the command argument vector, collecting shared libraries and inserting `-load` parameters as required [python/revng/internal/cli/support.py:69-80]().

```mermaid
graph TD
    Script["python/scripts/revng"] --> MainPy["python/revng/internal/cli/revng.py:main"]
    MainPy --> GroupReg["GroupRegistry"]
    GroupReg --> Libexec["libexec/revng binaries"]
    GroupReg --> ClickCmd["Click Commands"]
    MainPy --> SupportPy["python/revng/internal/cli/support.py"]
    SupportPy --> SearchPref["search_prefixes()"]
    SupportPy --> ASAN["handle_asan()"]
```
*Sources: `python/scripts/revng`, `python/revng/internal/cli/revng.py`, `python/revng/internal/cli/support.py`*

---

## 2. Standalone Model Utilities (`tools/model/`)

`revng` provides specialized C++ command-line utilities under `tools/model/` for manipulating, comparing, and optimizing binary models serialized as `TupleTree<model::Binary>` structures.

### Model Tool Binaries
* **`model apply`**: Defined in `tools/model/apply/Main.cpp` [tools/model/apply/Main.cpp:1-56](). It reads a base binary model via `TupleTree<model::Binary>::fromFileOrSTDIN()` [tools/model/apply/Main.cpp:44-47](), loads a `TupleTreeDiff` patch file [tools/model/apply/Main.cpp:49-50](), applies the diff changes to the model instance (`Diff.apply(*Model)`) [tools/model/apply/Main.cpp:52](), and serializes the result back to disk or standard output [tools/model/apply/Main.cpp:53]().
* **`model diff`**: Defined in `tools/model/diff/Main.cpp` [tools/model/diff/Main.cpp:1-70](). It loads two input models (`LeftModel` and `RightModel`) [tools/model/diff/Main.cpp:46-52](), computes their difference via `diff(**LeftModel, **RightModel)` [tools/model/diff/Main.cpp:62](), dumps the resulting `TupleTreeDiff` stream [tools/model/diff/Main.cpp:63](), and returns an exit code reflecting whether any structural changes were detected [tools/model/diff/Main.cpp:66-70]().
* **`model opt`**: Defined in `tools/model/opt/Main.cpp` [tools/model/opt/Main.cpp:1-86](). It parses a model file [tools/model/opt/Main.cpp:71-72]() and iterates through a list of command-line pass arguments (`PassesList`) [tools/model/opt/Main.cpp:74](). It looks up each pass using `RegisterModelPass::get(PassName)` [tools/model/opt/Main.cpp:75]() and executes the pass transformation directly on the model [tools/model/opt/Main.cpp:81]() before outputting the modified model [tools/model/opt/Main.cpp:85]().

```mermaid
graph TD
    InputModel["model::Binary (TupleTree)"] --> ModelApply["tools/model/apply/Main.cpp"]
    DiffPatch["TupleTreeDiff"] --> ModelApply
    ModelApply --> OutputModel["Updated model::Binary"]

    ModelL["Left model::Binary"] --> ModelDiff["tools/model/diff/Main.cpp"]
    ModelR["Right model::Binary"] --> ModelDiff
    ModelDiff --> DiffStream["TupleTreeDiff Output"]

    ModelIn["model::Binary"] --> ModelOpt["tools/model/opt/Main.cpp"]
    ModelOpt --> PassReg["RegisterModelPass"]
    PassReg --> PassExec["Pass Execution"]
    PassExec --> ModelOut["Optimized model::Binary"]
```
*Sources: `tools/model/apply/Main.cpp`, `tools/model/diff/Main.cpp`, `tools/model/opt/Main.cpp`*

---

## 3. Compilation and IR Optimizers (`tools/clift-opt`, `merge-llvm`, `lddtree`)

In addition to model manipulation, `revng` ships standalone binary tools for MLIR and LLVM intermediate representation manipulation.

### Optimizer Binaries
* **`clift-opt`**: Located in `tools/clift-opt/Main.cpp` [tools/clift-opt/Main.cpp:1-44](). It acts as a standalone MLIR optimizer driver tailored for the Clift dialect. It registers `clift::CliftDialect` in an `mlir::DialectRegistry` [tools/clift-opt/Main.cpp:32-34](), configures target data models with 128-bit integer support via `initializeCliftDialect()` [tools/clift-opt/Main.cpp:21-29](), registers standard and Clift transformation passes [tools/clift-opt/Main.cpp:37-38](), and executes via `mlir::MlirOptMain` [tools/clift-opt/Main.cpp:43]().
* **`merge-llvm` and `lddtree`**: Declared in `tools/CMakeLists.txt` [tools/CMakeLists.txt:1-10]() alongside `clift-opt`, `merge-llvm` handles combining multiple LLVM modules, while `tools/lddtree/Main.cpp` provides dependency tree inspection mimicking `lddtree` for ELF shared libraries.

```mermaid
graph TD
    MLIRInput["MLIR Input File"] --> CliftOpt["tools/clift-opt/Main.cpp"]
    CliftOpt --> Registry["mlir::DialectRegistry"]
    Registry --> CliftDialect["clift::CliftDialect"]
    CliftOpt --> Passes["mlir::registerTransformsPasses & clift::registerCliftPasses"]
    Passes --> OptMain["mlir::MlirOptMain"]
    OptMain --> MLIROutput["Optimized MLIR Output"]
```
*Sources: `tools/clift-opt/Main.cpp`, `tools/CMakeLists.txt`*

---

## 4. Debug Information Utilities (`fetch-debuginfo`)

The `revng` CLI provides debugging symbol retrieval features implemented in Python (`python/revng/internal/cli/_commands/fetch_debuginfo/`) [python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py:1-63]().

### Debug Symbol Acquisition Pipeline
* **CLI Command Registration**: `fetch_debug_info(input_)` registers the `revng model fetch-debuginfo` command [python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py:42-43](). It pulls server configuration endpoints from `revng.yml` (`debug-info-server-urls` mapping) [python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py:16-27]() and invokes `fetch_debuginfo()` with an initialized `Options` object pointing to the local cache directory [python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py:30-36]().
* **Format Parsers (`common.py`)**:
  * **ELF Binaries**: `fetch_dwarf()` opens the input file using `elftools.elf.elffile.ELFFile`, parses `NT_GNU_BUILD_ID` note sections (`parse_build_id()`), and queries configured ELF/debuginfod servers under `buildid/<build_id>/debuginfo` [python/revng/internal/cli/_commands/fetch_debuginfo/common.py:81-135]().
  * **PE/COFF Binaries**: `fetch_pdb()` parses PE headers using `pefile.PE`, extracts PDB file names and GUID/Age signatures from `DIRECTORY_ENTRY_DEBUG`, constructs the PDB ID hash, and downloads matching PDB files from symbol servers [python/revng/internal/cli/_commands/fetch_debuginfo/common.py:137-195]().

```mermaid
graph TD
    CLIInput["revng model fetch-debuginfo INPUT"] --> InitCmd["python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py:fetch_debug_info"]
    InitCmd --> Opts["_make_options()"]
    Opts --> Common["python/revng/internal/cli/_commands/fetch_debuginfo/common.py:fetch_debuginfo"]
    Common --> CheckFormat{Is ELF or PE?}
    CheckFormat -->|ELF| ParseELF["fetch_dwarf() / parse_build_id()"]
    CheckFormat -->|PE| ParsePE["fetch_pdb() / pefile.PE"]
    ParseELF --> Download["download_file()"]
    ParsePE --> Download
    Download --> CacheDir["Cache Directory Storage"]
```
*Sources: `python/revng/internal/cli/_commands/fetch_debuginfo/__init__.py`, `python/revng/internal/cli/_commands/fetch_debuginfo/common.py`*

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/revng/Model/Binary.h](include/revng/Model/Binary.h)
- [include/revng/Model/PrimitiveType.h](include/revng/Model/PrimitiveType.h)
- [include/revng/Model/Type.h](include/revng/Model/Type.h)
- [include/revng/Support/Callgrind.h](include/revng/Support/Callgrind.h)
- [include/revng/Support/ClassSentinel.h](include/revng/Support/ClassSentinel.h)
- [lib/Model/Binary.cpp](lib/Model/Binary.cpp)
- [lib/Model/CMakeLists.txt](lib/Model/CMakeLists.txt)
- [lib/Model/Type.cpp](lib/Model/Type.cpp)
- [tests/unit/CliftType.cpp](tests/unit/CliftType.cpp)
- [tests/unit/ModelType.cpp](tests/unit/ModelType.cpp)
- [tests/unit/ModelType.inc](tests/unit/ModelType.inc)

</details>



The Model System serves as the central data representation framework in `revng`, capturing the complete structure of a binary program, including segments, functions, architecture specifications, and an expressive type system [include/revng/Model/Binary.h:44-46](). It acts as the shared state flowing through the entire decompilation pipeline, being enriched by importers, lifting passes, and analysis components.

This is a parent page providing a high-level overview of the model system. For deep technical details, refer to the child pages:
- [Binary Model and Type System](#2.1)
- [Data Structures and Containers](#2.2)
- [TupleTree Framework](#2.3)
- [Model Verification, Naming and Passes](#2.4)

---

## 2.1. Binary Model and Type System

The core of the model system is `model::Binary`, which inherits from generated tuple-tree classes [include/revng/Model/Binary.h:44]() and organizes binary attributes, memory segments (`Segment`), functions (`Function`, `DynamicFunction`), and type definitions (`UpcastableTypeDefinition`) [include/revng/Model/Binary.h:14-36](). The type system features a rich hierarchy separating concrete type references (`model::Type`, including `PrimitiveType`, `ArrayType`, `PointerType`, and `DefinedType`) from type definitions (`model::TypeDefinition`, including `StructDefinition`, `UnionDefinition`, `EnumDefinition`, `TypedefDefinition`, and function definitions) [include/revng/Model/Binary.h:17-25](), [include/revng/Model/Type.h:14-15]().

For details on the `model::Binary` structure, type hierarchy, size computations, navigation helpers like `skipToDefinition()`, and type operations, see [Binary Model and Type System](#2.1).

Sources: [include/revng/Model/Binary.h:14-36](), [include/revng/Model/Type.h:14-15](), [lib/Model/Type.cpp:12-41]()

---

## 2.2. Data Structures and Containers

Underpinning the model and analysis infrastructure are specialized abstract data types (ADTs) and containers designed for performance and safety. These include `SortedVector<T>` and `MutableSet<T>` for ordered keyed collections, `TrackingContainer<T>` for monitoring element access patterns [include/revng/Model/Binary.h:10-11](), `GenericGraph` for representing complex relations and dependency graphs, and `RecursiveCoroutine<T>` for safe, stack-independent recursion over cyclic type definitions [include/revng/Model/Type.h:7-8]().

For details on these container types, their memory layouts, concepts (`KeyedObjectContainer`), and graph algorithms, see [Data Structures and Containers](#2.2).

Sources: [include/revng/Model/Binary.h:9-12](), [include/revng/Model/Type.h:7-11]()

---

## 2.3. TupleTree Framework

The entire model hierarchy is managed through the TupleTree framework (`TupleTree<T>`), which provides declarative schema definition, zero-overhead tree navigation via paths, serialization/deserialization into formats like YAML, and automated diffing capabilities [include/revng/Model/Binary.h:32-33](). CMake integration via `target_tuple_tree_generator` automatically compiles schema files (`model-schema.yml`) into C++ accessors, Python mixins, and TypeScript bindings [lib/Model/CMakeLists.txt:26-60]().

For details on the TupleTree architecture, serialization mechanics, code generators, and schema definitions, see [TupleTree Framework](#2.3).

Sources: [include/revng/Model/Binary.h:32-33](), [lib/Model/CMakeLists.txt:26-60]()

---

## 2.4. Model Verification, Naming and Passes

To maintain model integrity across transformations, the framework provides comprehensive verification infrastructure (`VerifyHelper`, `Verification.cpp`) that checks for structural invariants, overlapping struct fields, and circular references [include/revng/Model/Type.h:23-25](), [lib/Model/Type.cpp:12-22](). Additionally, `NameBuilder` handles symbol and identifier naming configurations, while pipeline passes such as `FixModel`, deduplication (`dedup`), and purging (`purge`) clean up and normalize the model state.

For details on model verification passes, naming rules, and sanitization algorithms, see [Model Verification, Naming and Passes](#2.4).

Sources: [include/revng/Model/Type.h:23-25](), [lib/Model/Type.cpp:12-22](), [lib/Model/CMakeLists.txt:5-22]()

---

# Page: Binary Model and Type System

# Binary Model and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/revng/Model/Architecture.h](include/revng/Model/Architecture.h)
- [include/revng/Model/Argument.h](include/revng/Model/Argument.h)
- [include/revng/Model/Binary.h](include/revng/Model/Binary.h)
- [include/revng/Model/DynamicFunction.h](include/revng/Model/DynamicFunction.h)
- [include/revng/Model/EnumEntry.h](include/revng/Model/EnumEntry.h)
- [include/revng/Model/Function.h](include/revng/Model/Function.h)
- [include/revng/Model/NamedTypedRegister.h](include/revng/Model/NamedTypedRegister.h)
- [include/revng/Model/OperatingSystem.h](include/revng/Model/OperatingSystem.h)
- [include/revng/Model/PrimitiveType.h](include/revng/Model/PrimitiveType.h)
- [include/revng/Model/Register.h](include/revng/Model/Register.h)
- [include/revng/Model/Segment.h](include/revng/Model/Segment.h)
- [include/revng/Model/StructField.h](include/revng/Model/StructField.h)
- [include/revng/Model/Type.h](include/revng/Model/Type.h)
- [include/revng/Model/UnionField.h](include/revng/Model/UnionField.h)
- [include/revng/Support/Callgrind.h](include/revng/Support/Callgrind.h)
- [include/revng/Support/ClassSentinel.h](include/revng/Support/ClassSentinel.h)
- [lib/Model/Binary.cpp](lib/Model/Binary.cpp)
- [lib/Model/CMakeLists.txt](lib/Model/CMakeLists.txt)
- [lib/Model/Importer/Binary/SegmentImportHelpers.h](lib/Model/Importer/Binary/SegmentImportHelpers.h)
- [lib/Model/Type.cpp](lib/Model/Type.cpp)
- [share/revng/test/configuration/revng/for-import-pe.yml](share/revng/test/configuration/revng/for-import-pe.yml)
- [share/revng/test/configuration/revng/for-import-types.yml](share/revng/test/configuration/revng/for-import-types.yml)
- [share/revng/test/tests/model/import/pe/main.c.model.yml](share/revng/test/tests/model/import/pe/main.c.model.yml)
- [share/revng/test/tests/model/import/pe/qsort.c.model.yml](share/revng/test/tests/model/import/pe/qsort.c.model.yml)
- [share/revng/test/tests/model/import/pe/simple-cpp-class.cpp.model.yml](share/revng/test/tests/model/import/pe/simple-cpp-class.cpp.model.yml)
- [share/revng/test/tests/model/import/pe/zero-sized-class.cpp.model.yml](share/revng/test/tests/model/import/pe/zero-sized-class.cpp.model.yml)
- [share/revng/test/tests/model/import/types/types.c.model.yml](share/revng/test/tests/model/import/types/types.c.model.yml)
- [tests/unit/CliftType.cpp](tests/unit/CliftType.cpp)
- [tests/unit/ModelType.cpp](tests/unit/ModelType.cpp)
- [tests/unit/ModelType.inc](tests/unit/ModelType.inc)
- [tools/model/import/CMakeLists.txt](tools/model/import/CMakeLists.txt)
- [tools/model/import/debug-info/CMakeLists.txt](tools/model/import/debug-info/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the central `model::Binary` container and the type system used throughout revng. The `model::Binary` object serves as the primary data structure that represents a binary being analyzed, containing segments, functions, and type definitions. The type system provides a rich hierarchy for representing C-like types, including primitives, aggregates, pointers, arrays, and function prototypes.

For information about how the model is imported from binaries, see [Binary Importers](#3.1). For details on the ABI layer and function type layouts, see [ABI System and Function Types](#3.3). For information about how types are used during IR transformation, see [Local Variables and Statement Form](#6.1).

Sources: [include/revng/Model/Binary.h:44-71](), [include/revng/Model/Type.h:14-92]()

## The model::Binary Container

The `model::Binary` class is the root container for all information about a binary being analyzed. It is organized as a TupleTree structure that enables serialization, deserialization, and cross-reference management [include/revng/Model/Binary.h:32-34]().

### Core Components

```mermaid
graph TB
    Binary["model::Binary"]
    Segments["generated::Binary::Segments()"]
    Functions["generated::Binary::Functions()"]
    TypeDefs["generated::Binary::TypeDefinitions()"]
    DynFuncs["generated::Binary::ImportedDynamicFunctions()"]
    
    Binary --> Segments
    Binary --> Functions
    Binary --> TypeDefs
    Binary --> DynFuncs
    
    Segments --> Segment1["model::Segment"]
    Functions --> Function1["model::Function"]
    TypeDefs --> TypeDef1["model::TypeDefinition"]
    DynFuncs --> DynFunc1["model::DynamicFunction"]
```

**Diagram: model::Binary Code Entity Architecture**

The `model::Binary` container provides:
- **Architecture**: Target architecture configuration (`model::Architecture`) [include/revng/Model/Binary.h:15]()
- **Segments**: Memory segments loaded from the binary (`model::Segment`) [include/revng/Model/Binary.h:24]()
- **Functions**: Discovered functions with entry points and prototypes (`model::Function`) [include/revng/Model/Binary.h:20]()
- **TypeDefinitions**: All type definitions (structs, enums, typedefs, function prototypes) (`model::TypeDefinition`) [include/revng/Model/Binary.h:25]()
- **ImportedDynamicFunctions**: Functions imported from dynamic libraries (`model::DynamicFunction`) [include/revng/Model/Binary.h:18]()

Sources: [include/revng/Model/Binary.h:14-36](), [lib/Model/Binary.cpp:88-106]()

### Type Definition Management

`model::Binary` provides factory methods for creating type definitions [include/revng/Model/Binary.h:63-96]():

| Method | Returns | Purpose |
|--------|---------|---------|
| `makeTypeDefinition<T>()` | `std::pair<T&, UpcastableType>` | Creates a type definition and returns reference + type wrapper [include/revng/Model/Binary.h:63-71]() |
| `makeStructDefinition()` | `std::pair<StructDefinition&, UpcastableType>` | Creates a struct type [include/revng/Model/Binary.h:73-76]() |
| `makeUnionDefinition()` | `std::pair<UnionDefinition&, UpcastableType>` | Creates a union type [include/revng/Model/Binary.h:77-80]() |
| `makeEnumDefinition()` | `std::pair<EnumDefinition&, UpcastableType>` | Creates an enum type [include/revng/Model/Binary.h:81-84]() |
| `makeTypedefDefinition()` | `std::pair<TypedefDefinition&, UpcastableType>` | Creates a typedef [include/revng/Model/Binary.h:85-88]() |
| `makeCABIFunctionDefinition()` | `std::pair<CABIFunctionDefinition&, UpcastableType>` | Creates a C ABI function prototype [include/revng/Model/Binary.h:89-92]() |
| `makeRawFunctionDefinition()` | `std::pair<RawFunctionDefinition&, UpcastableType>` | Creates a raw function prototype [include/revng/Model/Binary.h:93-96]() |
| `makeType(Key)` | `UpcastableType` | Creates a type reference from a definition key [lib/Model/Binary.cpp:142-144]() |
| `getAvailableTypeID()` | `uint64_t` | Returns next available type ID [lib/Model/Binary.cpp:108-113]() |
| `recordNewType()` | `std::pair<TypeDefinition&, UpcastableType>` | Records a new type with auto-assigned ID [lib/Model/Binary.cpp:88-106]() |

Sources: [include/revng/Model/Binary.h:63-96](), [lib/Model/Binary.cpp:88-144]()

## Type Hierarchy

The type system is built around a polymorphic hierarchy with `model::Type` as the base class. Types are wrapped in `model::UpcastableType` (an `UpcastablePointer<Type>`) for polymorphic storage [include/revng/Model/Type.h:14-15]().

### Type Class Hierarchy

```mermaid
graph TB
    Type["model::Type"]
    Primitive["model::PrimitiveType"]
    Array["model::ArrayType"]
    Pointer["model::PointerType"]
    Defined["model::DefinedType"]
    
    Type --> Primitive
    Type --> Array
    Type --> Pointer
    Type --> Defined
    
    Typedef["model::TypedefDefinition"]
    Struct["model::StructDefinition"]
    Union["model::UnionDefinition"]
    Enum["model::EnumDefinition"]
    CABI["model::CABIFunctionDefinition"]
    Raw["model::RawFunctionDefinition"]
    
    Defined -.->|"references"| Typedef
    Defined -.->|"references"| Struct
    Defined -.->|"references"| Union
    Defined -.->|"references"| Enum
    Defined -.->|"references"| CABI
    Defined -.->|"references"| Raw
```

**Diagram: Type System Class Hierarchy**

Sources: [include/revng/Model/Type.h:14-81](), [lib/Model/Type.cpp:12-86]()

### Primitive Types

`model::PrimitiveType` represents scalar types with a kind and size [include/revng/Model/PrimitiveType.h:12-25](). The `PrimitiveKind` enumeration includes `Void`, `Generic`, `Number`, `PointerOrNumber`, `Unsigned`, `Signed`, and `Float` [include/revng/Model/PrimitiveType.h:23-78]().

**Factory Methods**:
```cpp
// General construction
model::PrimitiveType::make(model::PrimitiveKind::Signed, 4);        // int32_t
model::PrimitiveType::makeConst(model::PrimitiveKind::Unsigned, 8); // const uint64_t

// Kind-specific construction
model::PrimitiveType::makeVoid();           // void
model::PrimitiveType::makeUnsigned(8);      // uint64_t
model::PrimitiveType::makeSigned(4);        // int32_t
model::PrimitiveType::makeFloat(4);         // float32_t
model::PrimitiveType::makeGeneric(8);       // generic64_t
model::PrimitiveType::makeNumber(4);        // number32_t
model::PrimitiveType::makePointerOrNumber(8); // pointer_or_number64_t

// C name conversion
model::PrimitiveType::fromCName("uint64_t"); // Creates PrimitiveType
auto Name = Type->toPrimitive().getCName(); // Returns "uint64_t"
```

Sources: [include/revng/Model/PrimitiveType.h:23-156]()

### Composite Types

- **ArrayType**: Represents fixed-size arrays with an element type and element count [lib/Model/Type.cpp:15-19]().
- **PointerType**: Represents typed pointers with a pointee type and pointer size [lib/Model/Type.cpp:24-25]().

Sources: [lib/Model/Type.cpp:14-36]()

### Defined Types

`model::DefinedType` is a reference to a type definition stored in `model::Binary::TypeDefinitions()`. It wraps a definition reference pointing to concrete definitions such as `StructDefinition`, `UnionDefinition`, `EnumDefinition`, or `TypedefDefinition` [include/revng/Model/Binary.h:25]().

Sources: [include/revng/Model/Binary.h:17-25](), [lib/Model/Type.cpp:43-86]()

### Function Prototypes

Function types come in two forms:
- **CABIFunctionDefinition**: Platform-independent function signature following C ABI conventions [include/revng/Model/Binary.h:90]().
- **RawFunctionDefinition**: Architecture-specific function signature using physical registers [include/revng/Model/Binary.h:94]().

Sources: [include/revng/Model/Binary.h:90-96]()

## Type Operations

### Size Computation

Types support size computation through the `trySize()` method [include/revng/Model/Type.h:41]():

```mermaid
graph LR
    trySize["model::Type::trySize()"]
    Primitive["model::PrimitiveType"]
    Pointer["model::PointerType"]
    Array["model::ArrayType"]
    Defined["model::DefinedType"]
    
    trySize --> Primitive
    trySize --> Pointer
    trySize --> Array
    trySize --> Defined
```

**Diagram: Type Size Computation Code Flow**

The `trySize()` method recursively computes type sizes:
- **PrimitiveType**: Returns the `Size()` field (0 for void) [lib/Model/Type.cpp:27-31]()
- **PointerType**: Returns the `PointerSize()` field [lib/Model/Type.cpp:24-25]()
- **ArrayType**: Returns `ElementCount() * ElementSize` [lib/Model/Type.cpp:15-19]()
- **DefinedType**: Delegates to the underlying definition unwrapped via `unwrap()` [lib/Model/Type.cpp:21-23]()
- Returns `std::nullopt` for recursive types that cannot be sized [lib/Model/Type.cpp:13-36]()

Sources: [lib/Model/Type.cpp:12-40](), [include/revng/Model/Type.h:28-42]()

### Type Verification

The `verify()` method ensures type consistency across the type hierarchy [include/revng/Model/Type.h:23-25](). Cycle detection is managed via `model::VerifyHelper` [include/revng/Model/Type.h:25]().

Sources: [include/revng/Model/Type.h:23-25](), [tests/unit/ModelType.cpp:8-21]()

### Type Navigation

Types provide methods to navigate through type wrappers (arrays, pointers) to reach the underlying definition via `skipToDefinition()` and `skipToDefinedType()` [include/revng/Model/Type.h:44-74]().

Sources: [lib/Model/Type.cpp:43-86](), [include/revng/Model/Type.h:44-74]()

### Type Comparison

Types implement three-way comparison (`operator<=>`) for ordering and equality [lib/Model/Type.cpp:89-133]().

Sources: [lib/Model/Type.cpp:88-133](), [include/revng/Model/Type.h:77-80]()

### Constness Manipulation

The `model::getNonConst()` function removes const qualifiers from types, unwrapping typedefs if necessary [lib/Model/Type.cpp:135-172]().

Sources: [lib/Model/Type.cpp:134-172](), [include/revng/Model/Type.h:97-103]()

## Type Utilities and Integration Points

The type system integrates with binary import, ABI detection, code generation, and pipeline management to enforce correct data typing throughout revng [lib/Model/CMakeLists.txt:5-22]().

Sources: [lib/Model/CMakeLists.txt:5-22]()

---

# Page: Data Structures and Containers

# Data Structures and Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE.mit](LICENSE.mit)
- [README.md](README.md)
- [include/revng/ADT/ConstantRangeSet.h](include/revng/ADT/ConstantRangeSet.h)
- [include/revng/ADT/GenericGraph.h](include/revng/ADT/GenericGraph.h)
- [include/revng/ADT/KeyedObjectContainer.h](include/revng/ADT/KeyedObjectContainer.h)
- [include/revng/ADT/MutableSet.h](include/revng/ADT/MutableSet.h)
- [include/revng/ADT/RecursiveCoroutine-coroutine.h](include/revng/ADT/RecursiveCoroutine-coroutine.h)
- [include/revng/ADT/RecursiveCoroutine-fallback.h](include/revng/ADT/RecursiveCoroutine-fallback.h)
- [include/revng/ADT/RecursiveCoroutine.h](include/revng/ADT/RecursiveCoroutine.h)
- [include/revng/ADT/STLExtras.h](include/revng/ADT/STLExtras.h)
- [include/revng/ADT/SmallMap.h](include/revng/ADT/SmallMap.h)
- [include/revng/ADT/SortedVector.h](include/revng/ADT/SortedVector.h)
- [include/revng/ADT/TrackingContainer.h](include/revng/ADT/TrackingContainer.h)
- [include/revng/ADT/ZipMapIterator.h](include/revng/ADT/ZipMapIterator.h)
- [include/revng/RestructureCFG/MaterializeTrivialGotoPass.h](include/revng/RestructureCFG/MaterializeTrivialGotoPass.h)
- [include/revng/Support/AccessTracker.h](include/revng/Support/AccessTracker.h)
- [include/revng/Support/Generator.h](include/revng/Support/Generator.h)
- [include/revng/Support/GraphAlgorithms.h](include/revng/Support/GraphAlgorithms.h)
- [include/revng/TupleTree/Tracking.h](include/revng/TupleTree/Tracking.h)
- [include/revng/TupleTree/TrackingImpl.h](include/revng/TupleTree/TrackingImpl.h)
- [lib/RestructureCFG/MaterializeTrivialGotoPass.cpp](lib/RestructureCFG/MaterializeTrivialGotoPass.cpp)
- [tests/unit/ConstantRangeSet.cpp](tests/unit/ConstantRangeSet.cpp)
- [tests/unit/DepthFirstVisit.h](tests/unit/DepthFirstVisit.h)
- [tests/unit/GenericGraph.cpp](tests/unit/GenericGraph.cpp)
- [tests/unit/GraphAlgorithms.cpp](tests/unit/GraphAlgorithms.cpp)
- [tests/unit/IRHelpers.cpp](tests/unit/IRHelpers.cpp)
- [tests/unit/KeyedObjectsContainers.cpp](tests/unit/KeyedObjectsContainers.cpp)
- [tests/unit/RecursiveCoroutine.cpp](tests/unit/RecursiveCoroutine.cpp)
- [tests/unit/SimpleRecursiveCoroutine.h](tests/unit/SimpleRecursiveCoroutine.h)
- [tests/unit/SmallMap.cpp](tests/unit/SmallMap.cpp)
- [tests/unit/TestKeyedObject.h](tests/unit/TestKeyedObject.h)
- [tests/unit/ZipMapIterator.cpp](tests/unit/ZipMapIterator.cpp)

</details>



## Purpose and Scope

This document describes the foundational data structures and container abstractions used throughout the revng codebase. These components provide:

- **Graph data structures** (`GenericGraph`) for control flow graphs (CFGs), dominance trees, and other graph-based analyses.
- **Keyed container abstractions** (`SortedVector`, `MutableSet`) that enforce sorted ordering and provide efficient lookup operations.
- **Access tracking mechanisms** (`TrackingContainer`) for dependency analysis and incremental computation.
- **Coroutine utilities** (`RecursiveCoroutine`) for recursive coroutine execution.
- **Iterator and map utilities** (`ZipMapIterator`, `SmallMap`, `STLExtras`) for functional-style transformations and compact collections.

For information about the TupleTree hierarchical model organization, see [TupleTree Framework](#2.3). For the overall model system that uses these containers, see [Binary Model and Type System](#2.1).

Sources: `[include/revng/ADT/GenericGraph.h:20-51](), [include/revng/ADT/SortedVector.h:31-45](), [include/revng/ADT/TrackingContainer.h:34-42](), [include/revng/ADT/RecursiveCoroutine-coroutine.h:1-200]()`

---

## GenericGraph Architecture

The `GenericGraph` system provides a flexible graph ADT tailored for revng's needs. It supports multiple node types optimized for different access patterns and memory usage characteristics.

### Node Type Hierarchy

Diagram: GenericGraph Node Architecture
```mermaid
graph TB
    subgraph "NodeTypes"
        FN["ForwardNode"]
        BN["BidirectionalNode"]
        MN["MutableEdgeNode"]
    end
    
    subgraph "Features"
        F1["SingleLinkedMinimalMemory"]
        F2["DoubleLinkedImmutableEdges"]
        F3["DoubleLinkedMutableHeapEdges"]
    end
    
    subgraph "Container"
        GG["GenericGraph"]
    end
    
    FN --> F1
    BN --> F2
    MN --> F3
    
    F1 --> GG
    F2 --> GG
    F3 --> GG
```

Sources: `[include/revng/ADT/GenericGraph.h:20-76](), [include/revng/ADT/GenericGraph.h:167-190]()`

### ForwardNode

`ForwardNode` is a trivially-simple single-linked node that uses minimal memory by storing only successor lists. It is suitable for graphs where backward traversal is not required or can be computed on-demand from the full graph.

- Template parameters: `Node` (data), `EdgeLabel` (optional), `NeedsParent` (bool), `SmallSize` (optimization hint).
- Stores: `NeighborContainer` of `Edge<DerivedType, EdgeLabel>` objects.
- Methods: `addSuccessor()`, `removeSuccessor()`, `successors()`, `successor_edges()`.

Sources: `[include/revng/ADT/GenericGraph.h:27-31](), [include/revng/ADT/GenericGraph.h:167-190]()`

### BidirectionalNode

`BidirectionalNode` extends `ForwardNode` to support both successor and predecessor lists. Edge labels are copied and stored in both directions.

- Inherits from `ForwardNode`.
- Stores both `Successors` and `Predecessors` containers.
- Methods: `addPredecessor()`, `removePredecessor()`, `predecessors()`, `predecessor_edges()`.
- Maintains bidirectional consistency on insertion and removal.

Sources: `[include/revng/ADT/GenericGraph.h:33-37](), [tests/unit/GenericGraph.cpp:161-223]()`

### MutableEdgeNode

`MutableEdgeNode` provides fully mutable edge labels stored on the heap. This node type ensures safe label modification and guarantees that node and edge removal properly cleans up both directions.

- Uses `OwningEdge` (stores `std::unique_ptr<EdgeLabel>`) for successors.
- Uses `NonOwningEdge` (stores raw pointer) for predecessors.
- Edge labels cannot be `Empty` — use `BidirectionalNode` for label-free graphs.

Sources: `[include/revng/ADT/GenericGraph.h:39-45]()`

### Edge Structure

Diagram: Edge Structure Layout
```mermaid
graph LR
    subgraph "EdgeStruct"
        EN["NeighborPointer"]
        EL["EdgeLabelFields"]
    end
    
    subgraph "StructuredBinding"
        SB["AutoStructuredBinding"]
    end
    
    EN --> SB
    EL --> SB
```

Sources: `[include/revng/ADT/GenericGraph.h:102-139]()`

The `Edge` template provides structured binding support, allowing idiomatic C++ iteration:

```cpp
for (auto [neighbor, label] : node->successor_edges()) {
    // Process neighbor and label
}
```

Sources: `[include/revng/ADT/GenericGraph.h:116-155], [tests/unit/GenericGraph.cpp:71-77]()`

### GenericGraph Container

The `GenericGraph<Node, SmallSize, HasEntryNode>` class manages the node collection and provides graph-level operations such as `addNode()`, `removeNode()`, `nodes()`, `setEntryNode()`, and `getEntryNode()`. It integrates with LLVM's graph algorithms through `llvm::GraphTraits` specializations (`llvm::DepthFirstIterator`, `llvm::PostOrderTraversal`, `llvm::scc_iterator`, etc.).

Sources: `[include/revng/ADT/GenericGraph.h:81-82](), [tests/unit/GenericGraph.cpp:9-15]()`

---

## KeyedObjectContainer Concept

The `KeyedObjectContainer` concept defines an interface for containers where elements are identified by a key derived from the element itself, enabling efficient lookup and ordering without external key management.

### KeyedObjectTraits

Each keyed type must specialize `KeyedObjectTraits<T>` defining `key(const T&)` and `fromKey(Key)`. Trivial specializations exist for primitives like `int`, `std::string`, and `llvm::StringRef` via `IdentityKeyedObjectTraits`.

Sources: `[include/revng/ADT/KeyedObjectContainer.h:17-45]()`

---

## SortedVector and MutableSet

### SortedVector

`SortedVector<T, Compare>` provides a vector-backed sorted container with $O(\log n)$ lookup via binary search (`lower_bound`, `find`) and $O(n)$ insertion. It supports deferred batch insertion via `BatchInserter` and `BatchInsertOrAssigner` which sort upon commit.

Sources: `[include/revng/ADT/SortedVector.h:31-77](), [include/revng/ADT/SortedVector.h:211-241]()`

### MutableSet

`MutableSet<T, Compare>` provides a `std::map`-backed container with $O(\log n)$ operations for both insertion and lookup, allowing element mutation while maintaining key consistency.

Sources: `[tests/unit/KeyedObjectsContainers.cpp:153-155]()`

---

## TrackingContainer

`TrackingContainer<T>` wraps any `KeyedObjectContainer` to track which elements have been accessed. This is used for dependency analysis and incremental computation in the model system.

### Tracking Architecture

Diagram: TrackingContainer Flow
```mermaid
graph TB
    subgraph "TrackingContainer"
        CONT["UnderlyingContent"]
        EX["AccessTrackerExact"]
        EXIST["ExistingBitVector"]
        NONEX["NonExistingSet"]
    end
    
    subgraph "AccessOperations"
        AT["at(key)"]
        FND["find(key)"]
        BEG["begin()/end()"]
    end
    
    AT --> EXIST
    AT --> NONEX
    FND --> EX
    BEG --> EX
```

Sources: `[include/revng/ADT/TrackingContainer.h:41-76](), [include/revng/ADT/TrackingContainer.h:203-222]()`

- `at(key)` and `tryGet(key)` record specific keys as accessed.
- `begin()`, `end()`, and `find(key)` mark the entire container as accessed (`Exact = true`).
- Tracking layers can be nested via `trackingPush()` and `trackingPop()`.

Sources: `[include/revng/ADT/TrackingContainer.h:106-123](), [include/revng/ADT/TrackingContainer.h:153-199]()`

---

## RecursiveCoroutine

`RecursiveCoroutine<ReturnT>` implements C++20 coroutines capable of recursive co-awaiting, allowing a coroutine to await another `RecursiveCoroutine` while correctly propagating return values and managing coroutine handles via symmetric transfer in `final_suspend` and `await_transform`.

- `RecursivePromise<ReturnT>` handles promise allocation, suspension, and resumption.
- `ReturnBase<RetT>` stores the return value and provides `.take()`.
- Supports nested `co_await` operations where child coroutines resume parent coroutines via symmetric transfer.

Sources: `[include/revng/ADT/RecursiveCoroutine-coroutine.h:20-190]()`

---

## Supporting ADT Components

### SmallMap

`SmallMap<K, V, N, C>` stores up to `N` elements inline in a `std::array` for linear search performance, spilling over to an internal `std::map` when capacity is exceeded.

Sources: `[include/revng/ADT/SmallMap.h:158-190]()`

### ZipMapIterator

`ZipMapIterator<LeftMap, RightMap, Comparator>` provides synchronized parallel iteration over two sorted keyed containers or maps, yielding pairs of pointers to matching elements or `nullptr` for missing sides.

Sources: `[include/revng/ADT/ZipMapIterator.h:117-152](), [include/revng/ADT/ZipMapIterator.h:177-206]()`

### STLExtras and AccessTracker

- `revng::mapped_iterator` extends `llvm::mapped_iterator` by prolonging temporary lifetimes during iterator access.
- `AccessTracker` provides a compact boolean stack for tracking access states across nested scopes.

Sources: `[include/revng/ADT/STLExtras.h:113-122](), [include/revng/Support/AccessTracker.h:19-35]()`

---

## Container Comparison and Pipeline Usage

| Feature | SortedVector | MutableSet | GenericGraph | SmallMap |
|---------|--------------|------------|--------------|----------|
| **Backing store** | `std::vector` | `std::map` | `SmallVector` of nodes | `std::array` / `std::map` |
| **Insertion** | $O(n)$ ($O(n/B)$ batched) | $O(\log n)$ | $O(1)$ | $O(n)$ inline / $O(\log n)$ map |
| **Lookup** | $O(\log n)$ | $O(\log n)$ | N/A (edges) | Linear inline / $O(\log n)$ map |
| **Best for** | Read-heavy, batch writes | Frequent modifications | CFGs, dominance trees | Small key-value maps |

These containers are used across revng components: `model::Binary` uses `TrackingContainer<SortedVector>` to track accessed model fields, control flow recovery uses `GenericGraph<BidirectionalNode>`, and instruction analysis makes extensive use of `SortedVector` and `SmallMap`.

Sources: `[include/revng/ADT/SortedVector.h:31-454](), [include/revng/ADT/MutableSet.h:14-240](), [include/revng/ADT/GenericGraph.h:20-51](), [include/revng/ADT/SmallMap.h:158-190]()`

---

# Page: TupleTree Framework

# TupleTree Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ADT/Concepts.h](include/revng/ADT/Concepts.h)
- [include/revng/ADT/TraitfulAny.h](include/revng/ADT/TraitfulAny.h)
- [include/revng/ADT/UpcastablePointer.h](include/revng/ADT/UpcastablePointer.h)
- [include/revng/ADT/UpcastablePointer/YAMLTraits.h](include/revng/ADT/UpcastablePointer/YAMLTraits.h)
- [include/revng/EarlyFunctionAnalysis/efa-schema.yml](include/revng/EarlyFunctionAnalysis/efa-schema.yml)
- [include/revng/Model/README.md](include/revng/Model/README.md)
- [include/revng/Support/YAMLTraits.h](include/revng/Support/YAMLTraits.h)
- [include/revng/TupleTree/DiffError.h](include/revng/TupleTree/DiffError.h)
- [include/revng/TupleTree/DocumentError.h](include/revng/TupleTree/DocumentError.h)
- [include/revng/TupleTree/TupleTree.h](include/revng/TupleTree/TupleTree.h)
- [include/revng/TupleTree/TupleTreeCompatible.h](include/revng/TupleTree/TupleTreeCompatible.h)
- [include/revng/TupleTree/TupleTreeDiff.h](include/revng/TupleTree/TupleTreeDiff.h)
- [include/revng/TupleTree/TupleTreeImpl.h](include/revng/TupleTree/TupleTreeImpl.h)
- [include/revng/TupleTree/TupleTreePath.h](include/revng/TupleTree/TupleTreePath.h)
- [include/revng/TupleTree/TupleTreeReference.h](include/revng/TupleTree/TupleTreeReference.h)
- [include/revng/TupleTree/Visits.h](include/revng/TupleTree/Visits.h)
- [include/revng/Yield/CrossRelations/yield-cross-relations.yml](include/revng/Yield/CrossRelations/yield-cross-relations.yml)
- [include/revng/Yield/yield-internal-schema.yml](include/revng/Yield/yield-internal-schema.yml)
- [python/revng/model/__init__.py](python/revng/model/__init__.py)
- [python/revng/tupletree/__init__.py](python/revng/tupletree/__init__.py)
- [scripts/tuple-tree-generate.py](scripts/tuple-tree-generate.py)
- [scripts/tuple_tree_generator/generators/cpp.py](scripts/tuple_tree_generator/generators/cpp.py)
- [scripts/tuple_tree_generator/generators/jsonschema.py](scripts/tuple_tree_generator/generators/jsonschema.py)
- [scripts/tuple_tree_generator/generators/python.py](scripts/tuple_tree_generator/generators/python.py)
- [scripts/tuple_tree_generator/generators/typescript.py](scripts/tuple_tree_generator/generators/typescript.py)
- [scripts/tuple_tree_generator/schema/enum.py](scripts/tuple_tree_generator/schema/enum.py)
- [scripts/tuple_tree_generator/schema/schema.py](scripts/tuple_tree_generator/schema/schema.py)
- [scripts/tuple_tree_generator/schema/struct.py](scripts/tuple_tree_generator/schema/struct.py)
- [scripts/tuple_tree_generator/templates/enum.h.tpl](scripts/tuple_tree_generator/templates/enum.h.tpl)
- [scripts/tuple_tree_generator/templates/struct.h.tpl](scripts/tuple_tree_generator/templates/struct.h.tpl)
- [scripts/tuple_tree_generator/templates/struct_impl.cpp.tpl](scripts/tuple_tree_generator/templates/struct_impl.cpp.tpl)
- [scripts/tuple_tree_generator/templates/struct_late.h.tpl](scripts/tuple_tree_generator/templates/struct_late.h.tpl)
- [scripts/tuple_tree_generator/templates/tuple_tree_gen.py.tpl](scripts/tuple_tree_generator/templates/tuple_tree_gen.py.tpl)
- [share/revng/cmake/TupleTreeGenerator.cmake](share/revng/cmake/TupleTreeGenerator.cmake)
- [share/revng/tuple-tree-generator/metaschema.yml](share/revng/tuple-tree-generator/metaschema.yml)
- [tests/abi/tools/check-compatibility-with-abi/ABIRuntimeTestResultParser.h](tests/abi/tools/check-compatibility-with-abi/ABIRuntimeTestResultParser.h)
- [tests/unit/Model.cpp](tests/unit/Model.cpp)
- [tests/unit/TupleTreeGenerator/schema.yml](tests/unit/TupleTreeGenerator/schema.yml)
- [tests/unit/UpcastablePointer.cpp](tests/unit/UpcastablePointer.cpp)

</details>



The TupleTree Framework is a serialization, deserialization, and hierarchical modeling system used throughout `revng` to represent complex data structures with type safety, YAML persistence, reference management, and multi-language code generation. It serves as the foundational infrastructure for the binary analysis model (`model::Binary`) and auxiliary schema-driven models.

Sources: [include/revng/TupleTree/TupleTree.h:78-95](), [share/revng/cmake/TupleTreeGenerator.cmake:9-40]()

## Architecture Overview

The TupleTree framework integrates several core C++ classes and concepts to manage structured tree graphs, validate modifications, track property accesses, and support schema-driven code generation across C++, Python, and TypeScript.

```mermaid
classDiagram
    direction TB
    class TupleTree~T~ {
        -std::unique_ptr<T> Root
        -bool CachingEnabled
        +fromString(YAMLString)
        +fromFile(Path)
        +toFile(Path)
        +serialize(Stream)
        +get()
    }
    
    class TupleTreeReference~T,RootType~ {
        -RootVariant Root
        -TupleTreePath Path
        -T* CachedTarget
        +getRoot()
        +setRoot()
        +get()
        +toString()
        +isValid()
    }
    
    class UpcastablePointer~T~ {
        -inner_pointer Pointer
        +upcast(Callable)
        +copy()
        +make()
    }
    
    class TupleTreeDiff~T~ {
        +Changes: vector~Change~
        +apply(TupleTree~T~)
        +invert()
        +add()
        +remove()
        +change()
    }

    class TupleTreeGenerator~CMake~ {
        +tuple_tree_generator_impl()
        +tuple_tree_generator_generate_cpp()
    }

    TupleTree --> TupleTreePath : "uses"
    TupleTreeReference --> TupleTreePath : "contains"
    TupleTreeDiff --> TupleTreePath : "tracks"
    UpcastablePointer --> TupleTreeCompatible : "implements"
    TupleTreeGenerator --> TupleTree : "generates C++/Python/TS"
```

Sources: [include/revng/TupleTree/TupleTree.h:78-312](), [include/revng/ADT/UpcastablePointer.h:102-152](), [include/revng/TupleTree/TupleTreeDiff.h:155-209](), [share/revng/cmake/TupleTreeGenerator.cmake:9-140]()

---

## Core Components

### TupleTree<T>

`TupleTree<T>` is the primary owning container wrapping a root model node of type `T`. It manages memory via `std::unique_ptr<T>` and handles lifecycle operations such as deep copying, moving, file serialization, and deserialization [include/revng/TupleTree/TupleTree.h:87-136]().

```mermaid
flowchart TB
    subgraph "TupleTreeLifecycle"
        YAMLInput["YAMLStringOrFile"] -->|fromString| ParseRoot["revng::detail::fromStringImpl<T>"]
        ParseRoot --> CheckVersion["detail::HasVersion<T> check"]
        CheckVersion --> InitRef["initializeReferences()"]
        InitRef --> Ready["TupleTree<T> Ready"]
        Ready --> Serialize["serialize(Stream)"]
    end
```

Sources: [include/revng/TupleTree/TupleTree.h:167-186](), [include/revng/TupleTree/TupleTree.h:210-221]()

### UpcastablePointer<T>

`UpcastablePointer<T>` extends `std::unique_ptr` semantics to support LLVM-style RTTI-based polymorphism and cloning for abstract base classes [include/revng/ADT/UpcastablePointer.h:33-34](), [include/revng/ADT/UpcastablePointer.h:101-117](). It uses `concrete_types_traits` to inspect available derived types and execute visitor callables safely.

Sources: [include/revng/ADT/UpcastablePointer.h:16-118]()

### TupleTreePath and TupleTreeReference

`TupleTreePath` stores an array of path steps (`TupleTreeKeyWrapper`) representing traversal indices or container keys [include/revng/TupleTree/TupleTreePath.h](). `TupleTreeReference<T, RootType>` pairs a raw or const pointer to the root object with a `TupleTreePath`, maintaining a lazy, cached target pointer (`CachedTarget`) for efficient repeated access [include/revng/TupleTree/TupleTreeReference.h:20-41]().

Sources: [include/revng/TupleTree/TupleTreeReference.h:20-41](), [include/revng/TupleTree/TupleTreePath.h]()

### TupleTreeDiff<T>

`TupleTreeDiff<T>` records structured modifications (`Change` structs containing `Old` and `New` optional variants alongside a `TupleTreePath`) between model states [include/revng/TupleTree/TupleTreeDiff.h:120-153](). Diffs can be applied to a `TupleTree<T>` or inverted using `invert()` [include/revng/TupleTree/TupleTreeDiff.h:168-174]().

Sources: [include/revng/TupleTree/TupleTreeDiff.h:120-209]()

---

## Tuple-Tree Code Generator

The framework includes a code generator defined in CMake and Python scripts (`TupleTreeGenerator.cmake`) that consumes YAML schema specifications (e.g., `efa-schema.yml`) and emits strongly-typed C++ headers/implementations, Python dataclasses, and TypeScript definitions [share/revng/cmake/TupleTreeGenerator.cmake:9-140]().

```mermaid
flowchart LR
    subgraph "CodeGenerationPipeline"
        Schema["efa-schema.yml"] --> CMake["tuple_tree_generator_impl()"]
        CMake --> PythonPaths["tuple-tree-generate-cpp-paths.py"]
        CMake --> CppGen["tuple_tree_generator_generate_cpp()"]
        CMake --> PyGen["tuple_tree_generator_generate_python()"]
        CMake --> TSGen["tuple_tree_generator_generate_typescript()"]
        CppGen --> CppFiles["Generated C++ Headers/Impls"]
        PyGen --> PyFiles["Python Module"]
        TSGen --> TSFiles["TypeScript Bindings"]
    end
```

Sources: [share/revng/cmake/TupleTreeGenerator.cmake:9-140](), [include/revng/EarlyFunctionAnalysis/efa-schema.yml:1-35]()

---

## Serialization and Deserialization

Serialization leverages LLVM's YAML traits system, wrapped by specialized output streams (`revng::yaml::Output`) that disable word wrapping and key padding to guarantee deterministic formatting [include/revng/Support/YAMLTraits.h:23-28](). Deserialization reconstructs objects via `fromString()` and automatically triggers reference fixups and schema version verification [include/revng/TupleTree/TupleTree.h:167-186]().

Sources: [include/revng/TupleTree/TupleTree.h:167-221](), [include/revng/Support/YAMLTraits.h:19-28]()

---

## Tracking and Access Control

To monitor field access patterns and optimize processing, the framework provides `Tracking` and `DisableTracking` RAII guards [include/revng/TupleTree/TupleTree.h:34-76](). If an object enables tracking (`T::HasTracking`), instantiating `DisableTracking` pushes and pops tracking state to suppress observation during internal maintenance routines [include/revng/TupleTree/TupleTree.h:40-75]().

Sources: [include/revng/TupleTree/TupleTree.h:34-76]()

---

## Best Practices

| Practice | Description |
|---|---|
| **Initialize References** | Always ensure `initializeReferences()` or equivalent root-binding runs after deserializing `TupleTreeReference` instances [include/revng/TupleTree/TupleTreeReference.h:191-196](). |
| **Cache Management** | Evict or disable reference caching (`disableReferenceCaching()`) prior to mutating tree structures to avoid stale pointers [include/revng/TupleTree/TupleTree.h:150]() |
| **Diff Inversion** | Use `TupleTreeDiff::invert()` to generate rollback patches or bi-directional change sets [include/revng/TupleTree/TupleTreeDiff.h:168-174](). |

Sources: [include/revng/TupleTree/TupleTree.h:138-164](), [include/revng/TupleTree/TupleTreeReference.h:184-197](), [include/revng/TupleTree/TupleTreeDiff.h:168-174]()

---

# Page: Model Verification, Naming and Passes

# Model Verification, Naming and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Configuration.h](include/revng/Model/Configuration.h)
- [include/revng/Model/NameBuilder.h](include/revng/Model/NameBuilder.h)
- [include/revng/Model/NamingConfiguration.h](include/revng/Model/NamingConfiguration.h)
- [include/revng/Model/Pass/AllPasses.h](include/revng/Model/Pass/AllPasses.h)
- [include/revng/Model/Pass/DeduplicateCollidingNames.h](include/revng/Model/Pass/DeduplicateCollidingNames.h)
- [include/revng/Model/Pass/DeduplicateEquivalentTypes.h](include/revng/Model/Pass/DeduplicateEquivalentTypes.h)
- [include/revng/Model/Pass/FlattenPrimitiveTypedefs.h](include/revng/Model/Pass/FlattenPrimitiveTypedefs.h)
- [include/revng/Model/Pass/PurgeUnnamedAndUnreachableTypes.h](include/revng/Model/Pass/PurgeUnnamedAndUnreachableTypes.h)
- [include/revng/Model/Pass/RegisterModelPass.h](include/revng/Model/Pass/RegisterModelPass.h)
- [include/revng/Model/Pass/Verify.h](include/revng/Model/Pass/Verify.h)
- [include/revng/Model/Processing.h](include/revng/Model/Processing.h)
- [include/revng/Model/VerifyHelper.h](include/revng/Model/VerifyHelper.h)
- [include/revng/Model/model-schema.yml](include/revng/Model/model-schema.yml)
- [include/revng/Support/ManagedStaticRegistry.h](include/revng/Support/ManagedStaticRegistry.h)
- [lib/ABI/CMakeLists.txt](lib/ABI/CMakeLists.txt)
- [lib/CliftPipes/EmitCAsDirectory.cpp](lib/CliftPipes/EmitCAsDirectory.cpp)
- [lib/CliftTransforms/ImplicitCastElision.cpp](lib/CliftTransforms/ImplicitCastElision.cpp)
- [lib/Model/NameBuilder.cpp](lib/Model/NameBuilder.cpp)
- [lib/Model/Pass/CMakeLists.txt](lib/Model/Pass/CMakeLists.txt)
- [lib/Model/Pass/DeduplicateCollidingNames.cpp](lib/Model/Pass/DeduplicateCollidingNames.cpp)
- [lib/Model/Pass/DeduplicateEquivalentTypes.cpp](lib/Model/Pass/DeduplicateEquivalentTypes.cpp)
- [lib/Model/Pass/FixModel.cpp](lib/Model/Pass/FixModel.cpp)
- [lib/Model/Pass/FlattenPrimitiveTypedefs.cpp](lib/Model/Pass/FlattenPrimitiveTypedefs.cpp)
- [lib/Model/Pass/PurgeUnnamedAndUnreachableTypes.cpp](lib/Model/Pass/PurgeUnnamedAndUnreachableTypes.cpp)
- [lib/Model/Pass/Verify.cpp](lib/Model/Pass/Verify.cpp)
- [lib/Model/Processing.cpp](lib/Model/Processing.cpp)
- [lib/Model/Verification.cpp](lib/Model/Verification.cpp)
- [share/doc/revng/user-manual/tutorial/model-from-scratch.md](share/doc/revng/user-manual/tutorial/model-from-scratch.md)
- [share/revng/include/primitive-types.h](share/revng/include/primitive-types.h)
- [share/revng/include/runtime-library.h](share/revng/include/runtime-library.h)
- [share/revng/test/configuration/revng/model-migration.yml](share/revng/test/configuration/revng/model-migration.yml)
- [share/revng/test/tests/model-migration/v9/checks.csv](share/revng/test/tests/model-migration/v9/checks.csv)
- [tests/filecheck/clift/backend/intrinsic.mlir](tests/filecheck/clift/backend/intrinsic.mlir)

</details>



## Purpose and Scope

This page documents the model verification infrastructure, naming policy implementation, and maintenance passes within the revng model subsystem. It details how the model guarantees internal consistency through `VerifyHelper`, how identifiers are generated and checked via `NameBuilder` and `NamingConfiguration`, and how model cleanup, deduplication, and fixing passes maintain valid `model::Binary` instances.

Sources:
- `include/revng/Model/VerifyHelper.h:23-187`
- `include/revng/Model/NameBuilder.h:40-155`
- `lib/Model/Pass/CMakeLists.txt:5-14`

---

## 1. Model Verification (`Verification.cpp` and `VerifyHelper`)

The revng model verification system ensures that a deserialized or programmatically constructed `model::Binary` adheres to structural and semantic rules (such as non-overlapping valid memory ranges, sized type definitions, and correct architecture-register pairings).

### `VerifyHelper` Implementation

Verification is driven by the `model::VerifyHelper` class (`[include/revng/Model/VerifyHelper.h:23-187]()`). Its primary responsibilities include:
* **Caching Verification State**: Maintaining `VerifiedCache` (`[include/revng/Model/VerifyHelper.h:72]`) and an `InProgress` set (`[include/revng/Model/VerifyHelper.h:74]`) to prevent infinite recursion during recursive type validation.
* **Size Caching**: Caching resolved type sizes via `SizeCache` (`[include/revng/Model/VerifyHelper.h:73]`).
* **Error Reporting**: Capturing failure reasons in `ReasonBuffer` (`[include/revng/Model/VerifyHelper.h:80]`) and aborting or logging when `AssertOnFail` is active (`[include/revng/Model/VerifyHelper.h:147-175]`).
* **Tracking Suspension**: Providing a `TrackingSuspender` RAII helper (`[include/revng/Model/VerifyHelper.h:25-67]`) via `suspendTracking()` (`[include/revng/Model/VerifyHelper.h:95-98]`) to temporarily disable TupleTree change tracking during validation checks.

### Structural Verification (`Verification.cpp`)

Individual model components implement a `.verify(VerifyHelper &VH)` member function. Key verified structures include:
* **`Segment::verify`** (`[lib/Model/Verification.cpp:41-111]()`): Validates that `StartAddress` is generic, `VirtualSize` is non-zero, `FileSize` does not exceed `VirtualSize`, arithmetic offsets do not overflow, and associated segment `Type()` is a valid struct whose size precisely matches `VirtualSize`.
* **`Relocation::verify`** (`[lib/Model/Verification.cpp:26-39]()`): Ensures relocations possess valid generic addresses and types.
* **`LocalVariable::verify`** (`[lib/Model/Verification.cpp:197-213]()`): Checks that local identifiers have non-empty names lacking forbidden characters (such as `/`), valid referenced types with known sizes, and non-empty address sets.
* **`CallSitePrototype::verify`** (`[lib/Model/Verification.cpp:132-152]()`): Verifies caller block addresses, prototype presence, and valid function attributes.

```mermaid
title "Model Verification Flow with VerifyHelper"
graph TD
    "Binary::verify" -->|"Calls verify()"| "Segment::verify"
    "Segment::verify" -->|"Calls suspendTracking()"| "VerifyHelper::suspendTracking"
    "Segment::verify" -->|"Validates Sizes & Types"| "TypeDefinition::verify"
    "TypeDefinition::verify" -->|"Checks InProgress / VerifiedCache"| "VerifyHelper::setVerified"
    "VerifyHelper::verifyFailure" -->|"Records Reason"| "VerifyHelper::fail"
```
Sources:
- `include/revng/Model/VerifyHelper.h:23-187`
- `lib/Model/Verification.cpp:26-213`

---

## 2. Naming Framework (`NameBuilder` and `NamingConfiguration`)

The naming subsystem governs how entities within the model receive identifiers and ensures that generated names do not conflict with C reserved keywords, primitive type names, or helper function lists.

### `NameBuilder`

The `model::NameBuilder` class (`[include/revng/Model/NameBuilder.h:40-155]()`) acts as the base generator for automatic names across model entities. It uses a project-level `model::NamingConfiguration` instance retrieved from the binary configuration (`[include/revng/Model/NameBuilder.h:48-49]`).

It provides overloads for `automaticName()` for various model entities:
* **Segments**: Combines `UnnamedSegmentPrefix` with the segment's index (`[include/revng/Model/NameBuilder.h:73-81]()`).
* **Functions**: Uses `UnnamedFunctionPrefix` and the function entry address (`[include/revng/Model/NameBuilder.h:90-96]()`).
* **Type Definitions**: Combines `UnnamedTypeDefinitionPrefix`, the definition kind, and its unique `ID` (`[include/revng/Model/NameBuilder.h:97-104]()`).
* **Struct/Union Fields & Arguments**: Generates offset- or index-based identifiers (`[include/revng/Model/NameBuilder.h:116-147]()`).

### Name Reservation and Validation

`NameBuilder` verifies names using `isNameReserved` and `assertNameIsReserved` (`[include/revng/Model/NameBuilder.h:53-70]()`). The naming constraints check against:
* Standard C keywords (`[lib/Model/NameBuilder.cpp:209-255]()`).
* Standard integer width macros and `stdint.h` limits (`[lib/Model/NameBuilder.cpp:102-207]()`).
* Internal runtime helpers loaded dynamically from `share/revng/helper-list.csv` (`[lib/Model/NameBuilder.cpp:53-97]()`).

```mermaid
title "Name Resolution and Reservation Check"
graph TD
    "EntityCreation" -->|"Requests automaticName()"| "NameBuilder::automaticName"
    "NameBuilder::automaticName" -->|"Fetches NamingConfiguration"| "NamingConfiguration"
    "NameBuilder::automaticName" -->|"Invokes"| "NameBuilder::assertNameIsReserved"
    "NameBuilder::assertNameIsReserved" -->|"Queries"| "NameBuilder::isNameReserved"
    "NameBuilder::isNameReserved" -->|"Validates against"| "ReservedKeywords"
    "NameBuilder::isNameReserved" -->|"Validates against"| "loadHelperNameList"
```
Sources:
- `include/revng/Model/NameBuilder.h:40-155`
- `lib/Model/NameBuilder.cpp:53-255`

---

## 3. Model Passes and Maintenance (`FixModel`, `dedup`, `purge`)

To keep models clean, valid, and free of redundant definitions or naming collisions, revng provides a suite of model passes registered under `revngModelPasses` (`[lib/Model/Pass/CMakeLists.txt:5-14]()`).

### Overview of Model Passes

| Pass Name | Implementation File | Purpose |
| :--- | :--- | :--- |
| **Verify** | `Verify.cpp` (`[lib/Model/Pass/Verify.cpp]`) | Runs `VerifyHelper` checks on the model and reports violations. |
| **FixModel** | `FixModel.cpp` (`[lib/Model/Pass/FixModel.cpp]`) | Automatically repairs common structural defects in loaded models. |
| **DeduplicateCollidingNames** | `DeduplicateCollidingNames.cpp` (`[lib/Model/Pass/DeduplicateCollidingNames.cpp]`) | Resolves duplicate identifier collisions across symbols. |
| **DeduplicateEquivalentTypes** | `DeduplicateEquivalentTypes.cpp` (`[lib/Model/Pass/DeduplicateEquivalentTypes.cpp]`) | Merges identical type definitions to reduce redundancy. |
| **PurgeUnnamedAndUnreachableTypes** | `PurgeUnnamedAndUnreachableTypes.cpp` (`[lib/Model/Pass/PurgeUnnamedAndUnreachableTypes.cpp]`) | Removes dead or unreachable type definitions. |
| **FlattenPrimitiveTypedefs** | `FlattenPrimitiveTypedefs.cpp` (`[lib/Model/Pass/FlattenPrimitiveTypedefs.cpp]`) | Simplifies nested primitive typedef chains. |

### Dependency Analysis and Purging (`Processing.cpp`)

Type purging and dependency tracking are managed by helper utilities in `[lib/Model/Processing.cpp:17-190]()`. 

The `ReverseDependencyGraph` maps type definitions, struct fields, union fields, and pointers into a directed graph (`[lib/Model/Processing.cpp:74-167]`). When types are dropped via `dropTypesDependingOnDefinitions()` (`[lib/Model/Processing.cpp:170-190]()`), deletion cascades through dependent structures, replacing dangling pointer references with `void` (`[lib/Model/Processing.cpp:66-68]`) and resetting unreferenced function prototypes using `purgeFunctions()` (`[lib/Model/Processing.cpp:19-25]()`).

Sources:
- `lib/Model/Pass/CMakeLists.txt:5-14`
- `lib/Model/Processing.cpp:17-190`

---

# Page: Binary Import and Analysis

# Binary Import and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Importer/Binary/BinaryImporter.h](include/revng/Model/Importer/Binary/BinaryImporter.h)
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h](include/revng/Model/Importer/Binary/BinaryImporterHelper.h)
- [include/revng/Model/Importer/DebugInfo/DwarfImporter.h](include/revng/Model/Importer/DebugInfo/DwarfImporter.h)
- [include/revng/Model/Importer/DebugInfo/PDBImporter.h](include/revng/Model/Importer/DebugInfo/PDBImporter.h)
- [include/revng/Support/LDDTree.h](include/revng/Support/LDDTree.h)
- [lib/Model/Importer/Binary/BinaryImporter.cpp](lib/Model/Importer/Binary/BinaryImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.cpp](lib/Model/Importer/Binary/ELFImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.h](lib/Model/Importer/Binary/ELFImporter.h)
- [lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp](lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp)
- [lib/Model/Importer/Binary/Importers.h](lib/Model/Importer/Binary/Importers.h)
- [lib/Model/Importer/Binary/MIPSELFImporter.h](lib/Model/Importer/Binary/MIPSELFImporter.h)
- [lib/Model/Importer/Binary/MachOImporter.cpp](lib/Model/Importer/Binary/MachOImporter.cpp)
- [lib/Model/Importer/Binary/PECOFFImporter.cpp](lib/Model/Importer/Binary/PECOFFImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfImporter.cpp](lib/Model/Importer/DebugInfo/DwarfImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp](lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp)
- [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h](lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h)
- [lib/Model/Importer/DebugInfo/PDBImporter.cpp](lib/Model/Importer/DebugInfo/PDBImporter.cpp)
- [lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp](lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp)

</details>



The purpose of this page is to document how `revng` imports binary executables, debug information, and analyzes Application Binary Interfaces (ABIs) to construct the central `model::Binary` representation [lib/Model/Importer/Binary/BinaryImporter.cpp:21-69](). 

As a PARENT page, this document provides a high-level architectural overview of the import and ABI analysis pipeline. For low-level details, refer to the child pages:
- **Binary Importers** ([Binary Importers](#3.1)) — Format-specific parsing via `ELFImporter`, `PECOFFImporter`, and `MachOImporter`.
- **Debug Information Import** ([Debug Information Import](#3.2)) — Symbol and type extraction via `DwarfImporter`, `PDBImporter`, and `fetch-debuginfo` tooling.
- **ABI System and Function Types** ([ABI System and Function Types](#3.3)) — ABI definitions, function type layouts, and Raw/CABI conversions.

## Import Pipeline Overview

The import subsystem ingests binary files and optional debug files, dispatching them through specialized format importers and debug readers into a unified `model::Binary` tuple-tree model [lib/Model/Importer/Binary/BinaryImporter.cpp:71-101]().

Title: Binary Import Pipeline Architecture
```mermaid
flowchart TD
    BinaryFile["object::ObjectFile"] --> BinaryImporter["BinaryImporter::importBinary()"]
    BinaryImporter --> ELF["ELFObjectFileBase"]
    BinaryImporter --> COFF["COFFObjectFile"]
    BinaryImporter --> MachO["MachOObjectFile"]
    
    ELF --> ELFImp["ELFImporter<T, HasAddend>"]
    COFF --> COFFImp["PECOFFImporter"]
    MachO --> MachOImp["MachOImporter"]
    
    ELFImp --> Model["TupleTree<model::Binary>"]
    COFFImp --> Model
    MachOImp --> Model
    
    DebugFile["DWARF / PDB"] --> Dwarf["DwarfImporter"]
    DebugFile --> PDB["PDBImporter"]
    
    Dwarf --> Model
    PDB --> Model
```
Sources: [lib/Model/Importer/Binary/BinaryImporter.cpp:21-101](), [lib/Model/Importer/Binary/ELFImporter.h:73-110](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-54](), [lib/Model/Importer/Binary/MachOImporter.cpp:169-192]()

## Binary Importers

Binary importers subclass `BinaryImporterHelper` to populate segments, entry points, and symbol tables from raw binaries [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-33](). 

- **`ELFImporter`**: Handles ELF binaries, parsing program headers (`PT_LOAD`), static and dynamic symbol tables, `.eh_frame` exception info, and target-specific extensions such as MIPS GOT fixing [lib/Model/Importer/Binary/ELFImporter.h:73-195](), [lib/Model/Importer/MIPSELFImporter.h:10-134]().
- **`PECOFFImporter`**: Parses Windows PE/COFF files, calculating `ImageBase`, reading section headers into `model::Segment` objects, and recording imported/delay-imported functions [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-172]().
- **`MachOImporter`**: Processes macOS Mach-O binaries, inspecting load commands (`LC_SEGMENT`, `LC_SEGMENT_64`, `LC_UNIXTHREAD`) to establish memory layouts and entry points [lib/Model/Importer/MachOImporter.cpp:169-228]().

For detailed parsing logic and format specifics, see [Binary Importers](#3.1).

Title: Binary Importer Entity Mapping
```mermaid
classDiagram
    class BinaryImporterHelper {
        +TupleTree~model::Binary~ Binary
        +uint64_t BaseAddress
        +relocate(MetaAddress) MetaAddress
        +registerFunctionEntry(MetaAddress)
        +setEntryPoint(MetaAddress)
    }
    
    class ELFImporter {
        +import(ImporterOptions) Error
        -parseSegments(ELFFile)
        -parseSymbols(ELFFile, Elf_Shdr)
    }
    
    class PECOFFImporter {
        +import(ImporterOptions) Error
        -parseSectionsHeaders()
        -parseSymbols()
    }
    
    class MachOImporter {
        +import() Error
        -parseMachOSegment()
    }
    
    BinaryImporterHelper <|-- ELFImporter
    BinaryImporterHelper <|-- PECOFFImporter
    BinaryImporterHelper <|-- MachOImporter
```
Sources: [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-33](), [lib/Model/Importer/Binary/ELFImporter.h:73-110](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-54](), [lib/Model/Importer/MachOImporter.cpp:169-192]()

## Debug Information Import

Debug information integration enriches the binary model with precise type definitions, function signatures, and source-level mappings.

- **`DwarfImporter`**: Parses DWARF debugging sections from ELF/Mach-O objects using LLVM's `DWARFContext`, building types and subprograms via `DwarfToModelConverter` [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-78]().
- **`PDBImporter`**: Processes Microsoft Program Database (PDB) files for PE/COFF binaries utilizing CodeView stream collections and native sessions [include/revng/Model/Importer/DebugInfo/PDBImporter.h:24-63](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:33-45]().
- **`fetch-debuginfo`**: Utility integration via `runFetchDebugInfo()` to automatically locate or download missing debugging symbols [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h:16-25]().

For detailed workflows on type materialization and symbol visitors, see [Debug Information Import](#3.2).

Title: Debug Importer Subsystem Architecture
```mermaid
flowchart TD
    DwarfFile["DWARF Debug Sections"] --> DwarfImp["DwarfImporter::import()"]
    PDBFile["PDB / CodeView Stream"] --> PDBImp["PDBImporter::importPDB()"]
    
    DwarfImp --> Conv["DwarfToModelConverter"]
    PDBImp --> Impl["PDBImporterImpl"]
    
    Conv --> ModelUpd["model::Binary Type Definitions"]
    Impl --> ModelUpd
    
    Fetch["runFetchDebugInfo()"] -.-> DwarfImp
    Fetch -.-> PDBImp
```
Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-78](), [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h:16-25](), [include/revng/Model/Importer/DebugInfo/PDBImporter.h:24-63]()

## ABI System and Function Types

The ABI subsystem manages calling conventions, register assignments, stack layouts, and function signature conversions.

- **`abi::Definition`**: Defines architecture and ABI-specific parameters such as argument registers, return value locations, callee-saved registers, and stack alignment rules.
- **Raw / CABI Conversion**: Bridges low-level register-based function definitions (`RawFunctionDefinition`) with high-level C-style function prototypes (`CABIFunctionDefinition`).
- **`ValueDistributor`**: Implements packing, alignment, and distribution algorithms for complex aggregates across registers and the stack.

For detailed layout computations and YAML definitions, see [ABI System and Function Types](#3.3).

Sources: [lib/ABI/FunctionType/Conversion.cpp:22-223](), [lib/ABI/FunctionType/Layout.cpp:24-495]()

---

# Page: Binary Importers

# Binary Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Importer/Binary/BinaryImporter.h](include/revng/Model/Importer/Binary/BinaryImporter.h)
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h](include/revng/Model/Importer/Binary/BinaryImporterHelper.h)
- [include/revng/Model/Importer/DebugInfo/DwarfImporter.h](include/revng/Model/Importer/DebugInfo/DwarfImporter.h)
- [include/revng/Model/Importer/DebugInfo/PDBImporter.h](include/revng/Model/Importer/DebugInfo/PDBImporter.h)
- [include/revng/Model/Segment.h](include/revng/Model/Segment.h)
- [include/revng/Support/LDDTree.h](include/revng/Support/LDDTree.h)
- [lib/Model/Importer/Binary/BinaryImporter.cpp](lib/Model/Importer/Binary/BinaryImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.cpp](lib/Model/Importer/Binary/ELFImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.h](lib/Model/Importer/Binary/ELFImporter.h)
- [lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp](lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp)
- [lib/Model/Importer/Binary/Importers.h](lib/Model/Importer/Binary/Importers.h)
- [lib/Model/Importer/Binary/MIPSELFImporter.h](lib/Model/Importer/Binary/MIPSELFImporter.h)
- [lib/Model/Importer/Binary/MachOImporter.cpp](lib/Model/Importer/Binary/MachOImporter.cpp)
- [lib/Model/Importer/Binary/PECOFFImporter.cpp](lib/Model/Importer/Binary/PECOFFImporter.cpp)
- [lib/Model/Importer/Binary/SegmentImportHelpers.h](lib/Model/Importer/Binary/SegmentImportHelpers.h)
- [lib/Model/Importer/DebugInfo/DwarfImporter.cpp](lib/Model/Importer/DebugInfo/DwarfImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp](lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp)
- [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h](lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h)
- [lib/Model/Importer/DebugInfo/PDBImporter.cpp](lib/Model/Importer/DebugInfo/PDBImporter.cpp)
- [lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp](lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp)
- [share/revng/test/configuration/revng/for-import-pe.yml](share/revng/test/configuration/revng/for-import-pe.yml)
- [share/revng/test/configuration/revng/for-import-types.yml](share/revng/test/configuration/revng/for-import-types.yml)
- [share/revng/test/tests/model/import/pe/main.c.model.yml](share/revng/test/tests/model/import/pe/main.c.model.yml)
- [share/revng/test/tests/model/import/pe/qsort.c.model.yml](share/revng/test/tests/model/import/pe/qsort.c.model.yml)
- [share/revng/test/tests/model/import/pe/simple-cpp-class.cpp.model.yml](share/revng/test/tests/model/import/pe/simple-cpp-class.cpp.model.yml)
- [share/revng/test/tests/model/import/pe/zero-sized-class.cpp.model.yml](share/revng/test/tests/model/import/pe/zero-sized-class.cpp.model.yml)
- [share/revng/test/tests/model/import/types/types.c.model.yml](share/revng/test/tests/model/import/types/types.c.model.yml)
- [tools/model/import/CMakeLists.txt](tools/model/import/CMakeLists.txt)
- [tools/model/import/debug-info/CMakeLists.txt](tools/model/import/debug-info/CMakeLists.txt)

</details>



Binary Importers parse executable binary files (ELF, PE/COFF, Mach-O) and populate the `model::Binary` structure that serves as the foundation for all subsequent analysis in rev.ng. The importers extract segments, symbols, relocations, and entry points from binary formats, creating a normalized representation that downstream phases can process uniformly.

For debug information import, see page 3.2. For ABI system details, see page 3.3.

## Architecture

The importer system uses a common base class `BinaryImporterHelper` with format-specific subclasses for each binary format. The top-level entry point is `importBinary()` which dispatches to the appropriate format handler.

### Importer Class Hierarchy

```mermaid
classDiagram
    class BinaryImporterHelper {
        +TupleTree~model::Binary~& Binary
        +uint64_t BaseAddress
        +Logger& Logger
        +MetaAddress relocate(MetaAddress)
        +MetaAddress fromPC(uint64_t)
        +MetaAddress fromGeneric(uint64_t)
        +model::Function* registerFunctionEntry(MetaAddress)
        +void setEntryPoint(MetaAddress)
        +void processSegments()
    }
    
    class ELFImporter~T,HasAddend~ {
        +RawBinaryView File
        +TupleTree~model::Binary~& Model
        +const ELFBinary& TheBinary
        +Error import(ImporterOptions)
        -parseSegments(ELFFile~T~)
        -parseSymbols(ELFFile~T~, ConstElf_Shdr*)
        -parseProgramHeaders(ELFFile~T~)
        -parseDynamicSymbol(Elf_Sym_Impl~T~, StringRef)
        -parseEHFrame(MetaAddress, optional~uint64_t~)
        -parseLSDA(MetaAddress, MetaAddress)
        -registerRelocations(StringRef, Elf_Rel_Array, FilePortion, FilePortion)
    }
    
    class PECOFFImporter {
        +TupleTree~model::Binary~& Model
        +const COFFBinary& TheBinary
        +MetaAddress ImageBase
        +Error import(ImporterOptions)
        -parseSectionsHeaders()
        -parseSymbols()
        -parseImportedSymbols()
        -parseDelayImportedSymbols()
    }
    
    class MachOImporter {
        +RawBinaryView File
        +TupleTree~model::Binary~& Model
        +MachOBinary& TheBinary
        +Error import()
        -parseMachOSegment(ArrayRef~uint8_t~, T)
        -registerBindEntry(MachOBindEntry*)
    }
    
    class MIPSELFImporter~T,HasAddend~ {
        -optional~uint64_t~ MIPSFirstGotSymbol
        -optional~uint64_t~ MIPSLocalGotEntries
        -parseTargetDynamicTags() override
        -registerMIPSRelocations()
        -fixupMIPSGOT()
    }
    
    BinaryImporterHelper <|-- ELFImporter
    BinaryImporterHelper <|-- PECOFFImporter
    BinaryImporterHelper <|-- MachOImporter
    ELFImporter <|-- MIPSELFImporter
```

Sources:
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-183]()
- [lib/Model/Importer/Binary/ELFImporter.h:73-195]()
- [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-72]()
- [lib/Model/Importer/Binary/MachOImporter.cpp:169-190]()
- [lib/Model/Importer/Binary/MIPSELFImporter.h:9-134]()

### Entry Point and Dispatch

The `importBinary()` function in [lib/Model/Importer/Binary/BinaryImporter.cpp:21-69]() serves as the main entry point. It detects the binary format and dispatches to the appropriate importer:

```mermaid
flowchart TD
    A["importBinary(Model, ObjectFile, FullPath, Options, BinaryReference)"] --> B["Detect format type"]
    B --> C{"Format?"}
    C -->|"ELF"| D["importELF()"]
    C -->|"PE/COFF"| E["importPECOFF()"]
    C -->|"Mach-O"| F["importMachO()"]
    C -->|"Unknown"| G["Return Error"]
    
    D --> H["ELFImporter~T,HasAddend~::import()"]
    E --> I["PECOFFImporter::import()"]
    F --> J["MachOImporter::import()"]
    
    H --> K["model::Binary populated"]
    I --> K
    J --> K
```

Sources:
- [lib/Model/Importer/Binary/BinaryImporter.cpp:21-69]()
- [lib/Model/Importer/Binary/Importers.h:1-27]()

### Common Import Flow

All importers follow a similar high-level flow, though the specific details vary by format:

```mermaid
flowchart TD
    A["Importer::import()"] --> B["Set Model->Architecture()"]
    B --> C["Parse Segments/Sections"]
    C --> D["processSegments()"]
    D --> E["Parse Static Symbols"]
    E --> F["Parse Dynamic Symbols"]
    F --> G["Process Relocations"]
    G --> H["Identify Entry Point"]
    H --> I["Set Model->DefaultABI()"]
    I --> J{"Debug Info?"}
    J -->|"Yes"| K["Call Debug Importer (DwarfImporter/PDBImporter)"]
    J -->|"No"| L["Skip"]
    K --> M["Model Passes (flattenPrimitiveTypedefs, deduplicateCollidingNames)"]
    L --> M
    M --> N["Return Success"]
```

Sources:
- [lib/Model/Importer/Binary/ELFImporter.cpp:182-222]()
- [lib/Model/Importer/Binary/PECOFFImporter.cpp:52-55]()
- [lib/Model/Importer/Binary/MachOImporter.cpp:192-206]()

## ELF Importer

The `ELFImporter<T, HasAddend>` template class in [lib/Model/Importer/Binary/ELFImporter.h]() handles Executable and Linkable Format files used on Linux and Unix-like systems. The template parameters `T` specify the ELF bitness (32/64-bit) and `HasAddend` indicates whether relocations include addends (RELA vs REL).

### Key Data Structures

The importer uses several helper structures:

| Structure | Purpose |
|-----------|---------|
| `FilePortion` | Represents a portion of the binary file at a specific address with size, providing extraction methods [lib/Model/Importer/Binary/ELFImporter.h:21-53]() |
| `RawBinaryView` | Wrapper around binary data providing address-to-offset mapping |
| `DataSymbol` | Holds address, size, and name of data symbols [lib/Model/Importer/Binary/SegmentImportHelpers.h:13-22]() |
| `Section` | Represents section metadata (name, address, size, executable flag) [lib/Model/Importer/Binary/SegmentImportHelpers.h:76-81]() |

Sources:
- [lib/Model/Importer/Binary/ELFImporter.h:21-53]()
- [lib/Model/Importer/Binary/ELFImporter.cpp:53-140]()
- [lib/Model/Importer/Binary/SegmentImportHelpers.h:13-81]()

### Key Methods

#### parseSegments()

[lib/Model/Importer/Binary/ELFImporter.cpp]() iterates through ELF program headers of type `PT_LOAD` and creates `model::Segment` objects, setting memory protection flags (`p_flags`) and creating structural field mappings via `populateSegmentTypeStruct`.

#### parseSymbols()

[lib/Model/Importer/Binary/ELFImporter.cpp]() processes the static symbol table (`.symtab` section):
- Iterates through symbols via `TheELF.symbols(...)`
- For `STT_FUNC` symbols: calls `registerFunctionEntry()` to create `model::Function`
- For `STT_OBJECT` symbols: adds to `DataSymbols` vector for later segment type population

#### parseDynamicSymbol()

[lib/Model/Importer/Binary/ELFImporter.cpp]() processes dynamic symbols from `.dynsym`, registering imported dynamic functions and data entries.

Sources:
- [lib/Model/Importer/Binary/ELFImporter.h:112-195]()
- [lib/Model/Importer/Binary/ELFImporter.cpp:182-222]()

### MIPS-Specific Extensions

`MIPSELFImporter<T, HasAddend>` in [lib/Model/Importer/Binary/MIPSELFImporter.h:9-134]() extends `ELFImporter` for MIPS-specific features:

- **`parseTargetDynamicTags()`**: Handles `DT_MIPS_SYMTABNO`, `DT_MIPS_GOTSYM`, `DT_MIPS_LOCAL_GOTNO` [lib/Model/Importer/Binary/MIPSELFImporter.h:31-54]()
- **`fixupMIPSGOT()`**: Adjusts GOT size calculation for MIPS conventions [lib/Model/Importer/Binary/MIPSELFImporter.h:56-64]()
- **`registerMIPSRelocations()`**: Creates implicit relocations for MIPS GOT entries (`R_MIPS_IMPLICIT_RELATIVE` and `R_MIPS_JUMP_SLOT`) [lib/Model/Importer/Binary/MIPSELFImporter.h:69-126]()

Sources:
- [lib/Model/Importer/Binary/MIPSELFImporter.h:9-134]()

## PE/COFF Importer

The `PECOFFImporter` class in [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-72]() handles Portable Executable (PE) and Common Object File Format (COFF) files used on Windows. It maintains the `ImageBase` address for proper relocation calculation.

### Key Methods

#### parseSectionsHeaders()

[lib/Model/Importer/Binary/PECOFFImporter.cpp:74-172]() processes PE sections:
- Identifies `ImageBase` from `PE32Header` or `PE32PlusHeader` [lib/Model/Importer/Binary/PECOFFImporter.cpp:87-101]()
- Iterates through sections via `TheBinary.ObjectFile.sections()` [lib/Model/Importer/Binary/PECOFFImporter.cpp:104-147]()
- Creates `model::Segment` at `ImageBase + VirtualAddress` with correct permissions and struct definitions [lib/Model/Importer/Binary/PECOFFImporter.cpp:116-146]()
- Sets entry point if present [lib/Model/Importer/Binary/PECOFFImporter.cpp:151-170]()

#### parseSymbols()

[lib/Model/Importer/Binary/PECOFFImporter.cpp:174-192]() processes static function definition symbols from the COFF symbol table.

#### parseImportedSymbols() and parseDelayImportedSymbols()

[lib/Model/Importer/Binary/PECOFFImporter.cpp:62-67]() process import directories and delay-load import directories, populating `Model->ImportedLibraries()` and creating associated relocations.

Sources:
- [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-72]()
- [lib/Model/Importer/Binary/PECOFFImporter.cpp:74-192]()

## Mach-O Importer

The `MachOImporter` class in [lib/Model/Importer/Binary/MachOImporter.cpp:169-190]() handles Mach Object files used on macOS and iOS systems.

### Key Methods

#### import()

[lib/Model/Importer/Binary/MachOImporter.cpp:192-308]() iterates through load commands to parse segments (`LC_SEGMENT` and `LC_SEGMENT_64`), extracts entry points from `LC_UNIXTHREAD` or `LC_MAIN`, and processes binding tables.

#### parseMachOSegment()

[lib/Model/Importer/Binary/MachOImporter.cpp:187-187]() processes segment load commands to construct `model::Segment` instances with appropriate virtual sizes, file offsets, and protection flags.

#### getInitialPC()

[lib/Model/Importer/Binary/MachOImporter.cpp:76-167]() extracts architecture-specific program counters (`eip`, `rip`, `pc`) from thread states within `LC_UNIXTHREAD` commands.

Sources:
- [lib/Model/Importer/Binary/MachOImporter.cpp:76-190]()
- [lib/Model/Importer/Binary/MachOImporter.cpp:192-308]()

## BinaryImporterHelper Base Class

The `BinaryImporterHelper` class in [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-183]() provides common functionality for all importers:

### Key Methods

| Method | Purpose | Source |
|--------|---------|--------|
| `relocate(MetaAddress)` | Applies base address relocation to an address | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:35-37]() |
| `fromPC(uint64_t)` | Converts architecture-specific PC value to `MetaAddress` | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:53-57]() |
| `fromGeneric(uint64_t)` | Converts generic address to `MetaAddress` | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:59-63]() |
| `registerFunctionEntry(MetaAddress)` | Creates or retrieves `model::Function` at address | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:83-95]() |
| `setEntryPoint(MetaAddress)` | Sets `Model->EntryPoint()` | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:148-157]() |
| `processSegments()` | Validates segments and builds address-to-segment map | [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:66-69]() |

Sources:
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-183]()

## Model Population

All importers populate the `model::Binary` structure with extracted information. The main components populated during import are:

| Field | Description | Set By | Sources |
|-------|-------------|--------|---------|
| `Architecture()` | CPU architecture (x86, x86_64, ARM, etc.) | Detected from binary object file header | [lib/Model/Importer/Binary/BinaryImporter.cpp:33-36]() |
| `DefaultABI()` | Default ABI (SystemV, Microsoft, etc.) | Set based on format and architecture | [lib/Model/Importer/Binary/ELFImporter.cpp:207-216]() |
| `EntryPoint()` | Program entry point address | From entry point field or thread state | [lib/Model/Importer/Binary/PECOFFImporter.cpp:151-170]() |
| `Segments()` | Memory segments with permissions and types | From program headers/sections | [lib/Model/Importer/Binary/PECOFFImporter.cpp:104-147]() |
| `Functions()` | Local functions | From symbol tables and entry point | [lib/Model/Importer/Binary/ELFImporter.cpp:643-711]() |
| `ImportedDynamicFunctions()` | External function references | From import tables/dynamic symbols | [lib/Model/Importer/Binary/ELFImporter.cpp:830-887]() |

Sources:
- [lib/Model/Importer/Binary/BinaryImporter.cpp:21-69]()
- [lib/Model/Importer/Binary/ELFImporter.cpp:182-222]()
- [lib/Model/Importer/Binary/PECOFFImporter.cpp:74-172]()

---

# Page: Debug Information Import

# Debug Information Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Importer/Binary/BinaryImporter.h](include/revng/Model/Importer/Binary/BinaryImporter.h)
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h](include/revng/Model/Importer/Binary/BinaryImporterHelper.h)
- [include/revng/Model/Importer/DebugInfo/DwarfImporter.h](include/revng/Model/Importer/DebugInfo/DwarfImporter.h)
- [include/revng/Model/Importer/DebugInfo/PDBImporter.h](include/revng/Model/Importer/DebugInfo/PDBImporter.h)
- [include/revng/Model/Importer/PrototypeMatching.h](include/revng/Model/Importer/PrototypeMatching.h)
- [include/revng/Support/LDDTree.h](include/revng/Support/LDDTree.h)
- [include/revng/Support/SQLite.h](include/revng/Support/SQLite.h)
- [lib/Model/Importer/Binary/BinaryImporter.cpp](lib/Model/Importer/Binary/BinaryImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.cpp](lib/Model/Importer/Binary/ELFImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.h](lib/Model/Importer/Binary/ELFImporter.h)
- [lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp](lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp)
- [lib/Model/Importer/Binary/Importers.h](lib/Model/Importer/Binary/Importers.h)
- [lib/Model/Importer/Binary/MIPSELFImporter.h](lib/Model/Importer/Binary/MIPSELFImporter.h)
- [lib/Model/Importer/Binary/MachOImporter.cpp](lib/Model/Importer/Binary/MachOImporter.cpp)
- [lib/Model/Importer/Binary/PECOFFImporter.cpp](lib/Model/Importer/Binary/PECOFFImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfImporter.cpp](lib/Model/Importer/DebugInfo/DwarfImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp](lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp)
- [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h](lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h)
- [lib/Model/Importer/DebugInfo/PDBImporter.cpp](lib/Model/Importer/DebugInfo/PDBImporter.cpp)
- [lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp](lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp)
- [lib/Model/Importer/ImportPrototypesFromDatabase.cpp](lib/Model/Importer/ImportPrototypesFromDatabase.cpp)
- [lib/Model/Importer/PrototypeMatching.cpp](lib/Model/Importer/PrototypeMatching.cpp)
- [python/revng/internal/cli/_commands/model_export_sqlite.py](python/revng/internal/cli/_commands/model_export_sqlite.py)
- [share/revng/test/configuration/revng-db/db-invariants.yml](share/revng/test/configuration/revng-db/db-invariants.yml)
- [share/revng/test/tests/db-invariants/no-createfilea-leak.sql](share/revng/test/tests/db-invariants/no-createfilea-leak.sql)

</details>



## Purpose and Scope

This document describes the debug information import subsystem in revng, which extracts type information, function prototypes, and symbol metadata from debug information embedded in or associated with binary files, as well as from precompiled prototype databases. The system supports two primary debug formats: **DWARF** (for ELF binaries via `DwarfImporter`) and **PDB** (for PE/COFF binaries via `PDBImporter`), alongside SQLite-backed prototype databases (`PrototypeDatabase`). 

This page covers the import of debug information specifically. For general binary format parsing (segments, symbols, relocations), see [Binary Importers](#3.1). For the type system that debug information populates, see [Binary Model and Type System](#2.1).

Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-35](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:33-46](), [lib/Model/Importer/ImportPrototypesFromDatabase.cpp:95-115]()

## System Architecture and Code Mapping

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ELFIMPORTER["ELFImporter<br/>lib/Model/Importer/Binary/ELFImporter.cpp"]
        PECOFFIMPORTER["PECOFFImporter<br/>lib/Model/Importer/Binary/PECOFFImporter.cpp"]
        DWARFIMPORTER["DwarfImporter<br/>include/revng/Model/Importer/DebugInfo/DwarfImporter.h"]
        PDBIMPORTER["PDBImporter<br/>include/revng/Model/Importer/DebugInfo/PDBImporter.h"]
        PROTOTYPEDB["PrototypeDatabase<br/>lib/Model/Importer/ImportPrototypesFromDatabase.cpp"]
    end
    
    subgraph "NaturalLanguageSpace"
        DWARF["DWARF Sections<br/>.debug_info, .debug_types"]
        PDBFILE["PDB File<br/>CodeView Type/Symbol Streams"]
        SQLITEDB["SQLite Prototype Database<br/>Platform/Library/Symbol tables"]
    end
    
    ELFIMPORTER -->|"invokes"| DWARFIMPORTER
    PECOFFIMPORTER -->|"invokes"| PDBIMPORTER
    DWARFIMPORTER -->|"reads"| DWARF
    PDBIMPORTER -->|"reads"| PDBFILE
    PROTOTYPEDB -->|"queries"| SQLITEDB
```
**Debug Information Import Architecture**: Binary format-specific importers delegate to debug info importers and prototype database managers, mapping high-level formats to specific C++ implementation classes.

Sources: [lib/Model/Importer/Binary/ELFImporter.cpp:416-440](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:429](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp](), [lib/Model/Importer/ImportPrototypesFromDatabase.cpp:95-115]()

## Debug Information Lifecycle

```mermaid
sequenceDiagram
    participant BI as BinaryImporter
    participant ELF as ELFImporter
    participant DWARF as DwarfImporter
    participant D2M as DwarfToModelConverter
    participant Model as model::Binary
    
    BI->>ELF: import(Options)
    ELF->>ELF: parseSegments()
    ELF->>ELF: parseSymbols()
    
    alt DebugInfo != No
        ELF->>DWARF: import(Buffer, Options)
        DWARF->>D2M: new DwarfToModelConverter
        D2M->>D2M: materializeTypesWithIdentity()
        D2M->>Model: record types with placeholders
        D2M->>D2M: resolveAllTypes()
        D2M->>Model: resolve type definitions
        D2M->>D2M: createFunctions()
        D2M->>Model: populate function prototypes
        D2M->>D2M: purgeUnresolvedPlaceholders()
        DWARF-->>ELF: return
        
        ELF->>ELF: findMissingTypes()
        ELF->>ELF: import dependency libraries
        ELF->>Model: copy missing prototypes via TypeCopier
    end
    
    ELF->>Model: flattenPrimitiveTypedefs()
    ELF->>Model: deduplicateCollidingNames()
    ELF-->>BI: return
```

**Debug Information Import Sequence**: The binary importer first parses the binary structure, then invokes the debug info importer if debug information is available. The debug info importer materializes types, resolves dependencies, and populates function prototypes.

Sources: [lib/Model/Importer/Binary/ELFImporter.cpp:166-449](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]()

## DWARF Import Subsystem

### Overview

The DWARF import subsystem processes debug information from ELF binaries via `DwarfImporter` and `DwarfToModelConverter`. DWARF is a hierarchical tree structure where Debug Information Entries (DIEs) represent types, functions, variables, and compilation units.

Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-78](), [lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp:151-182]()

### Type Materialization Process

The DWARF import process operates in three phases to handle forward references and recursive types:

**Phase 1: Materialize Types with Identity** - Creates placeholder definitions for all types that have an identity in the model (structs, unions, enums, typedefs, function types, base types). This phase scans all DIEs and creates empty `model::TypeDefinition` objects [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]().

**Phase 2: Resolve All Types** - Fills in the details of placeholder types and materializes nested types (arrays, pointers, const qualifiers). This phase recursively traverses type references [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]().

**Phase 3: Create Functions** - Extracts function prototypes from `DW_TAG_subprogram` DIEs and associates them with `model::Function` or `model::DynamicFunction` entries [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]().

Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]()

### DWARF DIE to Model Type Mapping

| DWARF Tag | Model Type | Notes |
|-----------|------------|-------|
| `DW_TAG_base_type` | `model::PrimitiveType` | Encoding and size determine primitive kind |
| `DW_TAG_structure_type` | `model::StructDefinition` | Fields from `DW_TAG_member` children |
| `DW_TAG_union_type` | `model::UnionDefinition` | Fields from `DW_TAG_member` children |
| `DW_TAG_enumeration_type` | `model::EnumDefinition` | Entries from `DW_TAG_enumerator` children |
| `DW_TAG_typedef` | `model::TypedefDefinition` | Wraps underlying type |
| `DW_TAG_pointer_type` | `model::PointerType` | Nested in `model::UpcastableType` |
| `DW_TAG_array_type` | `model::ArrayType` | Nested with element count from `DW_TAG_subrange_type` |
| `DW_TAG_const_type` | Sets `IsConst()` | Modifier flag on the underlying type |
| `DW_TAG_subroutine_type` | `model::CABIFunctionDefinition` | Function prototype with arguments and return type |
| `DW_TAG_subprogram` | Function prototype | Associated with `model::Function` or `model::DynamicFunction` |

Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:254-292](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295](), [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]()

## PDB Import Subsystem

### Overview

The PDB import subsystem processes debug information from PE/COFF binaries. PDB (Program Database) files contain CodeView type and symbol streams, managed via `PDBImporter` and `PDBImporterImpl` (`lib/Model/Importer/DebugInfo/PDBImporter.cpp` [lib/Model/Importer/DebugInfo/PDBImporter.cpp:33-46]()).

Sources: [lib/Model/Importer/DebugInfo/PDBImporter.cpp:33-46](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:190-199]()

### CodeView Type to Model Type Mapping

| CodeView Type | Model Type | Notes |
|---------------|------------|-------|
| `LF_CLASS` / `LF_STRUCTURE` | `model::StructDefinition` | Fields from field list |
| `LF_UNION` | `model::UnionDefinition` | Fields from field list |
| `LF_ENUM` | `model::EnumDefinition` | Entries from enumerator records |
| `LF_POINTER` | `model::PointerType` | Size from pointer kind |
| `LF_ARRAY` | `model::ArrayType` | Element type and count |
| `LF_PROCEDURE` | `model::CABIFunctionDefinition` | Function prototype |
| `LF_MODIFIER` | Sets `IsConst()` | Const/volatile modifier |
| Simple types | `model::PrimitiveType` | Built-in types like `int`, `float` |

Sources: [lib/Model/Importer/DebugInfo/PDBImporter.cpp:331](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:331](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:331]()

## Prototype Databases and SQLite Import

Revng supports importing function prototypes and type definitions from precompiled prototype databases stored in SQLite format (`lib/Model/Importer/ImportPrototypesFromDatabase.cpp` [lib/Model/Importer/ImportPrototypesFromDatabase.cpp:95-115]()). 

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        DBCLASS["PrototypeDatabase<br/>lib/Model/Importer/ImportPrototypesFromDatabase.cpp"]
        ELECT["electPlatform()<br/>lib/Model/Importer/ImportPrototypesFromDatabase.cpp"]
        ENUM["enumerateLibraries()<br/>lib/Model/Importer/ImportPrototypesFromDatabase.cpp"]
        IMPLIB["importLibrary()<br/>lib/Model/Importer/ImportPrototypesFromDatabase.cpp"]
    end
    
    subgraph "NaturalLanguageSpace"
        SQLITE["SQLite Database (.sql / .db)<br/>Schema: Platform, Library, Symbol, TypeDefinition"]
        PLATFORMS["Platform Selection"]
        LIBRARIES["Library Enumeration"]
        PROTOTYPES["Prototype & Type Loading"]
    end
    
    SQLITE -->|"queried via"| DBCLASS
    PLATFORMS -->|"resolved by"| ELECT
    LIBRARIES -->|"discovered by"| ENUM
    PROTOTYPES -->|"imported by"| IMPLIB
```
**Prototype Database Architecture**: Mapping natural language database query tasks to methods inside `PrototypeDatabase`.

The SQLite schema (`python/revng/internal/cli/_commands/model_export_sqlite.py` [python/revng/internal/cli/_commands/model_export_sqlite.py:45-104]()) defines tables including `Platform`, `Library`, `TypeDefinition`, `Symbol`, and `TypeDefinitionDependencies`. `PrototypeDatabase::electPlatform` determines the most compatible platform by matching symbol counts and architecture/operating system parameters [lib/Model/Importer/ImportPrototypesFromDatabase.cpp:120-157]().

Sources: [lib/Model/Importer/ImportPrototypesFromDatabase.cpp:95-205](), [python/revng/internal/cli/_commands/model_export_sqlite.py:45-104]()

## Cross-Module Type Import

Both DWARF and PDB importers support importing type information from dependency libraries to resolve prototypes for imported dynamic functions via `TypeCopier` and dependency discovery (`lddtree` for ELF [lib/Model/Importer/Binary/ELFImporter.cpp:464-468](), import tables for PE/COFF).

Sources: [lib/Model/Importer/Binary/ELFImporter.cpp:452-567](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:404-429]()

## Post-Import Processing

After debug information is imported, several cleanup passes run to normalize the type system:
1. `flattenPrimitiveTypedefs(Model)` — Removes unnecessary typedef wrappers around primitive types [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:295]()
2. `deduplicateEquivalentTypes(Model)` — Merges structurally equivalent types [lib/Model/Importer/DebugInfo/PDBImporter.cpp:298]()
3. `deduplicateCollidingNames(Model)` — Resolves name conflicts by renaming [lib/Model/Importer/Binary/ELFImporter.cpp:446]()
4. `purgeUnreachableTypes(Model)` — Removes types not reachable from functions or segments [lib/Model/Importer/DebugInfo/PDBImporter.cpp:300]()

Sources: [lib/Model/Importer/Binary/ELFImporter.cpp:442-446](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:292-302]()

---

# Page: ABI System and Function Types

# ABI System and Function Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/FunctionType/Conversion.h](include/revng/ABI/FunctionType/Conversion.h)
- [include/revng/ABI/FunctionType/Layout.h](include/revng/ABI/FunctionType/Layout.h)
- [include/revng/ABI/FunctionType/Support.h](include/revng/ABI/FunctionType/Support.h)
- [include/revng/Model/ABI.h](include/revng/Model/ABI.h)
- [include/revng/Support/AlignmentHelpers.h](include/revng/Support/AlignmentHelpers.h)
- [lib/ABI/Analyses/ConvertFunctionsToCABI.cpp](lib/ABI/Analyses/ConvertFunctionsToCABI.cpp)
- [lib/ABI/FunctionType/Conversion.cpp](lib/ABI/FunctionType/Conversion.cpp)
- [lib/ABI/FunctionType/Layout.cpp](lib/ABI/FunctionType/Layout.cpp)
- [lib/ABI/FunctionType/ValueDistributor.cpp](lib/ABI/FunctionType/ValueDistributor.cpp)
- [lib/ABI/FunctionType/ValueDistributor.h](lib/ABI/FunctionType/ValueDistributor.h)
- [lib/ABI/RegisterStateDeductions.cpp](lib/ABI/RegisterStateDeductions.cpp)
- [lib/Model/TypeDefinition.cpp](lib/Model/TypeDefinition.cpp)
- [share/doc/revng/references/abi-definition.md](share/doc/revng/references/abi-definition.md)
- [share/revng/abi/AAPCS.yml](share/revng/abi/AAPCS.yml)
- [share/revng/abi/AAPCS64.yml](share/revng/abi/AAPCS64.yml)
- [share/revng/abi/Apple_AAPCS64.yml](share/revng/abi/Apple_AAPCS64.yml)
- [share/revng/abi/Microsoft_AAPCS64.yml](share/revng/abi/Microsoft_AAPCS64.yml)
- [share/revng/abi/Microsoft_x86_64.yml](share/revng/abi/Microsoft_x86_64.yml)
- [share/revng/abi/Microsoft_x86_64_vectorcall.yml](share/revng/abi/Microsoft_x86_64_vectorcall.yml)
- [share/revng/abi/Microsoft_x86_cdecl.yml](share/revng/abi/Microsoft_x86_cdecl.yml)
- [share/revng/abi/Microsoft_x86_fastcall.yml](share/revng/abi/Microsoft_x86_fastcall.yml)
- [share/revng/abi/Microsoft_x86_stdcall.yml](share/revng/abi/Microsoft_x86_stdcall.yml)
- [share/revng/abi/Microsoft_x86_thiscall.yml](share/revng/abi/Microsoft_x86_thiscall.yml)
- [share/revng/abi/Microsoft_x86_vectorcall.yml](share/revng/abi/Microsoft_x86_vectorcall.yml)
- [share/revng/abi/SystemV_MIPSEL_o32.yml](share/revng/abi/SystemV_MIPSEL_o32.yml)
- [share/revng/abi/SystemV_MIPS_o32.yml](share/revng/abi/SystemV_MIPS_o32.yml)
- [share/revng/abi/SystemV_x86.yml](share/revng/abi/SystemV_x86.yml)
- [share/revng/abi/SystemV_x86_64.yml](share/revng/abi/SystemV_x86_64.yml)
- [share/revng/abi/SystemV_x86_regparm_1.yml](share/revng/abi/SystemV_x86_regparm_1.yml)
- [share/revng/abi/SystemV_x86_regparm_2.yml](share/revng/abi/SystemV_x86_regparm_2.yml)
- [share/revng/abi/SystemV_x86_regparm_3.yml](share/revng/abi/SystemV_x86_regparm_3.yml)
- [share/revng/abi/SystemZ_s390x.yml](share/revng/abi/SystemZ_s390x.yml)
- [tests/abi/tools/check-compatibility-with-abi/Verify.cpp](tests/abi/tools/check-compatibility-with-abi/Verify.cpp)
- [tests/unit/RegisterStateDeductions.cpp](tests/unit/RegisterStateDeductions.cpp)

</details>



This page describes the ABI (Application Binary Interface) system in revng, which provides formal definitions of calling conventions and manages the representation and conversion of function types. The ABI system defines how function arguments and return values are passed through registers and stack locations according to platform-specific conventions.

## Overview

The ABI system consists of several key components:

1. **`abi::Definition`**: Platform-specific ABI rules and conventions
2. **Function Type Representations**: `RawFunctionDefinition` (register-level) and `CABIFunctionDefinition` (C-level)
3. **`abi::FunctionType::Layout`**: Physical layout of arguments and return values
4. **`ValueDistributor`**: Logic for distributing values across registers and stack
5. **Conversion System**: Bidirectional conversion between Raw and CABI representations

These components work together to enable accurate representation of function interfaces across different architectures and calling conventions.

### System Architecture

The following diagram shows how the core ABI system components interact:

```mermaid
flowchart TD
    subgraph "ABI Definition Layer"
        ABIDefinition["abi::Definition"]
        ScalarTypes["ScalarTypes"]
        RegisterLists["Register Lists"]
        BehaviorFlags["Behavior Flags"]
    end

    subgraph "Function Type Layer"
        RawFunctionDef["model::RawFunctionDefinition"]
        CABIFunctionDef["model::CABIFunctionDefinition"]
        FunctionLayout["abi::FunctionType::Layout"]
    end

    subgraph "Distribution Layer"
        ValueDistributor["ValueDistributor"]
        ArgumentDistributor["ArgumentDistributor"]
        ReturnValueDistributor["ReturnValueDistributor"]
        DistributedValue["DistributedValue"]
    end
    
    subgraph "Conversion Layer"
        ToCABIConverter["ToCABIConverter"]
        ToRawConverter["ToRawConverter"]
    end
    
    ABIDefinition --> ScalarTypes
    ABIDefinition --> RegisterLists
    ABIDefinition --> BehaviorFlags
    
    ABIDefinition --> ValueDistributor
    ValueDistributor --> ArgumentDistributor
    ValueDistributor --> ReturnValueDistributor
    ArgumentDistributor --> DistributedValue
    ReturnValueDistributor --> DistributedValue
    
    DistributedValue --> ToCABIConverter
    DistributedValue --> ToRawConverter
    DistributedValue --> FunctionLayout
    
    ToCABIConverter --> CABIFunctionDef
    ToRawConverter --> RawFunctionDef
    RawFunctionDef --> ToCABIConverter
    CABIFunctionDef --> ToRawConverter
    
    RawFunctionDef --> FunctionLayout
    CABIFunctionDef --> FunctionLayout
```

**Diagram: ABI System Component Architecture**

Sources: 
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/FunctionType/Conversion.cpp:1-185]()
- [lib/ABI/FunctionType/Layout.cpp:1-173]()
- [lib/ABI/FunctionType/ValueDistributor.h:1-172]()

## ABI Definition (`abi::Definition`)

The `abi::Definition` class is the central component that encodes platform-specific calling convention rules. Each ABI is defined declaratively in YAML files located in `share/revng/abi/` and loaded at runtime.

### ABI Definition Structure

```mermaid
classDiagram
    class Definition {
        +ABI(): model::ABI::Values
        +GeneralPurposeArgumentRegisters(): span
        +GeneralPurposeReturnValueRegisters(): span
        +VectorArgumentRegisters(): span
        +VectorReturnValueRegisters(): span
        +CalleeSavedRegisters(): span
        +ReturnValueLocationRegister(): Register::Values
        +ReturnValueLocationOnStack(): bool
        +ReturnValueLocationIsReturned(): bool
        +ScalarTypes(): SortedVector
        +FloatingPointScalarTypes(): SortedVector
        +StackAlignment(): uint64_t
        +MinimumStackArgumentSize(): uint64_t
        +UnusedStackArgumentBytes(): uint64_t
        +verify() bool
        +isPreliminarilyCompatibleWith(RFT) bool
        +alignment(Type, Cache) optional~uint64_t~
        +hasNaturalAlignment(Type, Cache) optional~bool~
        +sortArguments(Registers) vector
        +sortReturnValues(Registers) vector
        +tryDeducingArgumentRegisterState(Args) optional~RegisterSet~
        +enforceArgumentRegisterState(Args) RegisterSet
    }
    
    class AlignmentCache {
        <<map>>
        +TypeDefinition* → AlignmentInfo
    }
    
    class AlignmentInfo {
        +Value: uint64_t
        +IsNatural: bool
    }
    
    Definition --> AlignmentCache
    AlignmentCache --> AlignmentInfo
```

**Diagram: abi::Definition Class Structure**

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/Definition.cpp]()

### Key Properties

The `abi::Definition` class encapsulates the following categories of ABI properties:

#### Register Lists
- `GeneralPurposeArgumentRegisters()`: Ordered list of GPRs used for passing arguments
- `GeneralPurposeReturnValueRegisters()`: Ordered list of GPRs used for return values
- `VectorArgumentRegisters()`: Ordered list of vector registers for floating-point arguments
- `VectorReturnValueRegisters()`: Ordered list of vector registers for floating-point returns
- `CalleeSavedRegisters()`: Registers that must be preserved by the callee

#### Stack and Alignment
- `StackAlignment()`: Required alignment of the stack (in bytes)
- `MinimumStackArgumentSize()`: Minimum size for stack arguments (padding is added if needed)
- `UnusedStackArgumentBytes()`: Reserved bytes at the top of the stack for register mirroring

#### Behavior Flags
- `ArgumentsArePositionBased()`: Whether argument positions correspond to register indices [share/revng/abi/AAPCS.yml:1-17]()
- `ArgumentsCanBeSplitBetweenRegistersAndStack()`: Whether single arguments can span registers and stack [share/revng/abi/AAPCS.yml:1-17]()
- `BigArgumentsUsePointersToCopy()`: Whether large arguments are passed via pointer [share/revng/abi/AAPCS.yml:1-17]()
- `NoRegisterArgumentsCanComeAfterStackOnes()`: Whether stack usage prevents further register arguments [share/revng/abi/AAPCS.yml:1-17]()
- `CalleeIsResponsibleForStackCleanup()`: Who cleans up the stack [share/revng/abi/AAPCS.yml:1-17]()
- `PackStackArguments()`: Whether stack arguments are tightly packed (no padding) [share/revng/abi/AAPCS.yml:1-17]()

#### Type Information
- `ScalarTypes()`: Map of scalar type sizes to alignment information [share/revng/abi/SystemV_x86.yml:40-64]()
- `FloatingPointScalarTypes()`: Map of floating-point type sizes to alignment information [share/revng/abi/SystemV_x86.yml:40-64]()

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [share/doc/revng/references/abi-definition.md]()

### Key Methods

#### Alignment Computation

The `alignment()` and `hasNaturalAlignment()` methods compute type alignment according to ABI rules:

```
alignment(Type, Cache) → optional<uint64_t>
hasNaturalAlignment(Type, Cache) → optional<bool>
```

These methods use recursive coroutines to traverse type hierarchies and cache results for efficiency. The alignment depends on primitive type size and kind, struct/union field alignments, array element alignment, and pointer size.

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/Definition.cpp]()

#### Register State Deduction

The `tryDeducingArgumentRegisterState()` method attempts to infer the complete register state from partial information:

```
tryDeducingArgumentRegisterState(Arguments) → optional<RegisterSet>
```

For example, if register `r2` is known to be used as an argument, the method deduces that `r0` and `r1` must also be either arguments or padding. The method returns `std::nullopt` if the given register state is incompatible with the ABI.

The `enforceArgumentRegisterState()` variant is more permissive and filters out incompatible registers rather than failing [lib/ABI/RegisterStateDeductions.cpp:30-101]().

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/RegisterStateDeductions.cpp:1-268]()

#### Register Sorting

The `sortArguments()` and `sortReturnValues()` methods order registers according to ABI conventions:

```
sortArguments(Registers) → vector<Register::Values>
sortReturnValues(Registers) → vector<Register::Values>
```

Sources:
- [include/revng/Model/ABI/Definition.h]()

### Loading ABI Definitions

ABI definitions are loaded on demand from YAML files:

```
const Definition &Definition::get(model::ABI::Values ABI)
```

This static method maintains a cache of loaded definitions and reads from `share/revng/abi/<ABI>.yml`.

Sources:
- [lib/ABI/Definition.cpp]()

## Function Type Representations

Revng uses two complementary representations for function types, each serving different purposes in the decompilation pipeline:

### RawFunctionDefinition vs CABIFunctionDefinition

```mermaid
graph LR
    subgraph Raw["model::RawFunctionDefinition"]
        RawArgs["Arguments<br/>Set&lt;NamedTypedRegister&gt;"]
        RawRets["ReturnValues<br/>Set&lt;NamedTypedRegister&gt;"]
        RawStack["StackArgumentsType<br/>UpcastableType"]
        RawPreserved["PreservedRegisters<br/>Set&lt;Register::Values&gt;"]
        RawOffset["FinalStackOffset<br/>uint64_t"]
    end

    subgraph CABI["model::CABIFunctionDefinition"]
        CABIArgs["Arguments<br/>Set&lt;Argument&gt;"]
        CABIRet["ReturnType<br/>UpcastableType"]
        CABIABI["ABI<br/>model::ABI::Values"]
        CABIComment["ReturnValueComment<br/>string"]
    end
    
    Raw -.->|"tryConvertToCABI()"| CABI
    CABI -.->|"convertToRaw()"| Raw
```

**Diagram: Function Type Representations**

| Aspect | RawFunctionDefinition | CABIFunctionDefinition |
|--------|----------------------|------------------------|
| **Level** | Register-level, machine-specific | C-level, ABI-normalized |
| **Arguments** | Individual registers and stack struct | Ordered list of typed arguments |
| **Return Value** | Set of return value registers | Single return type (or void) |
| **Stack** | Explicit struct type for stack | Implicit stack layout from ABI |
| **Registers** | Explicitly listed | Derived from ABI definition |
| **Use Case** | Binary analysis, lifting | Decompilation, code generation |

Sources:
- [lib/ABI/FunctionType/Conversion.cpp:1-185]()
- [lib/ABI/FunctionType/Layout.cpp:1-173]()

### RawFunctionDefinition

A `RawFunctionDefinition` describes exactly which registers and stack locations are used by a function:

- **Arguments**: Set of `NamedTypedRegister` indicating which registers hold arguments
- **ReturnValues**: Set of `NamedTypedRegister` indicating which registers hold return values
- **StackArgumentsType**: Optional struct type describing the stack layout
- **PreservedRegisters**: Set of callee-saved registers
- **FinalStackOffset**: Stack pointer adjustment at function return

This representation is close to the binary's actual calling convention and is typically created during binary import or ABI detection.

Sources:
- [lib/ABI/FunctionType/Layout.cpp:497-531]()

### CABIFunctionDefinition

A `CABIFunctionDefinition` represents a function in canonical C-style form:

- **ABI**: Which ABI this function follows
- **Arguments**: Ordered list of `model::Argument` with types and indices
- **ReturnType**: Single type representing what the function returns (or empty for void)
- **ReturnValueComment**: Optional metadata about the return value

This representation is more suitable for decompilation and matches C function signatures. The physical location of arguments (registers vs stack) is implicit and determined by ABI rules.

Sources:
- [lib/ABI/FunctionType/Conversion.cpp:155-223]()

## Function Type Layout (`abi::FunctionType::Layout`)

The `Layout` class provides a physical description of how a function's arguments and return values are arranged in registers and on the stack. It abstracts away the differences between `RawFunctionDefinition` and `CABIFunctionDefinition`, providing a unified view for code generation.

### Layout Structure

```mermaid
classDiagram
    class Layout {
        +Arguments: SmallVector~Argument~
        +ReturnValues: SmallVector~ReturnValue~
        +CalleeSavedRegisters: SmallVector~Register::Values~
        +FinalStackOffset: uint64_t
        +Layout(CABIFunctionDefinition)
        +Layout(RawFunctionDefinition)
        +make(TypeDefinition) Layout
        +verify() bool
        +argumentRegisters() vector~Register::Values~
        +returnValueRegisters() vector~Register::Values~
        +hasSPTAR() bool
        +returnMethod() ReturnMethod::Values
    }
    
    class Argument {
        +Type: UpcastableType
        +Registers: SmallVector~Register::Values~
        +Stack: optional~StackSpan~
        +Kind: ArgumentKind::Values
    }
    
    class StackSpan {
        +Offset: uint64_t
        +Size: uint64_t
    }
    
    class ReturnValue {
        +Type: UpcastableType
        +Registers: SmallVector~Register::Values~
    }
    
    Layout *-- Argument
    Layout *-- ReturnValue
    Argument *-- StackSpan
```

**Diagram: abi::FunctionType::Layout Structure**

Sources:
- [include/revng/ABI/FunctionType/Layout.h:76-206]()
- [lib/ABI/FunctionType/Layout.cpp:389-531]()

### Argument Representation

Each `Layout::Argument` describes one function parameter:

- **Type**: The `model::Type` of the argument
- **Registers**: List of registers holding (part of) the argument
- **Stack**: Optional `StackSpan` describing stack location
- **Kind**: Categorizes the argument type:
  - `Scalar`: Basic scalar type passed by value [include/revng/ABI/FunctionType/Layout.h:26-35]()
  - `PointerToCopy`: Large argument passed via pointer [include/revng/ABI/FunctionType/Layout.h:26-35]()
  - `ReferenceToAggregate`: Aggregate passed by reference [include/revng/ABI/FunctionType/Layout.h:26-35]()
  - `ShadowPointerToAggregateReturnValue` (SPTAR): Hidden first argument for large return values [include/revng/ABI/FunctionType/Layout.h:26-35]()

Sources:
- [include/revng/ABI/FunctionType/Layout.h:76-102]()

### Return Value Handling

The layout tracks how return values are passed:

```
returnMethod() → ReturnMethod::Values
```

Possible return methods:
- `Void`: No return value [include/revng/ABI/FunctionType/Layout.h:67-74]()
- `Scalar`: Single scalar value in registers [include/revng/ABI/FunctionType/Layout.h:67-74]()
- `RegisterSet`: Multiple values across registers [include/revng/ABI/FunctionType/Layout.h:67-74]()
- `ModelAggregate`: Aggregate returned via SPTAR or registers [include/revng/ABI/FunctionType/Layout.h:67-74]()

The `hasSPTAR()` method identifies functions that use a shadow pointer to aggregate return value (where the caller allocates space and passes a pointer as a hidden first argument).

Sources:
- [include/revng/ABI/FunctionType/Layout.h:158-196]()

### Construction from Function Types

The `Layout` class can be constructed from either function type representation:

```
Layout(const model::CABIFunctionDefinition &)
Layout(const model::RawFunctionDefinition &)
```

For `CABIFunctionDefinition`, the constructor distributes the return value, handles SPTAR if needed, distributes arguments, and builds the physical layout [lib/ABI/FunctionType/Layout.cpp:389-495](). For `RawFunctionDefinition`, the constructor directly maps registers and stack from the definition [lib/ABI/FunctionType/Layout.cpp:497-531]().

Sources:
- [lib/ABI/FunctionType/Layout.cpp:389-531]()

## Value Distribution System

The value distribution system determines how types are physically allocated across registers and stack according to ABI rules. This is implemented by the `ValueDistributor` class hierarchy.

### ValueDistributor Class Hierarchy

```mermaid
classDiagram
    class ValueDistributor {
        +ABI: const Definition&
        +UsedGeneralPurposeRegisterCount: uint64_t
        +UsedVectorRegisterCount: uint64_t
        +UsedStackOffset: uint64_t
        +CurrentStackAlignment: uint64_t
        +LastAddedStackPadding: uint64_t
        +ArgumentIndex: uint64_t
        #distribute(Size, Alignment, IsNaturallyAligned, ...) pair
    }
    
    class ArgumentDistributor {
        +nextArgument(Type) DistributedValues
        +canNextArgumentUseRegisters() bool
        +addShadowPointerReturnValueLocationArgument()
        -positionBased(IsFloat, Size) DistributedValues
        -nonPositionBased(IsScalar, IsFloat, ...) DistributedValues
    }
    
    class ReturnValueDistributor {
        +returnValue(Type) DistributedValue
    }
    
    class DistributedValue {
        +Registers: SmallVector~Register::Values~
        +Size: uint64_t
        +PrePaddingSize: uint64_t
        +PostPaddingSize: uint64_t
        +SizeOnStack: uint64_t
        +OffsetOnStack: uint64_t
        +UsesPointerToCopy: bool
        +RepresentsPadding: bool
        +voidReturnValue() DistributedValue
    }
    
    ValueDistributor <|-- ArgumentDistributor
    ValueDistributor <|-- ReturnValueDistributor
    ArgumentDistributor --> DistributedValue
    ReturnValueDistributor --> DistributedValue
```

**Diagram: Value Distribution Class Hierarchy**

Sources:
- [lib/ABI/FunctionType/ValueDistributor.h:78-154]()
- [lib/ABI/FunctionType/ValueDistributor.h:156-226]()
- [lib/ABI/FunctionType/ValueDistributor.h:228-235]()

### Distribution Algorithm

The `ValueDistributor::distribute()` method allocates a value of given size and alignment:

1. **Register Allocation**: Attempts to allocate sufficient registers, respecting maximum limits per argument and handling alignment padding [lib/ABI/FunctionType/ValueDistributor.cpp:38-106]().
2. **Stack Fallback**: If registers are insufficient, computes aligned stack offset, adds pre-padding, and allocates space [lib/ABI/FunctionType/ValueDistributor.cpp:129-154]().
3. **Split Allocation**: For ABIs supporting `ArgumentsCanBeSplitBetweenRegistersAndStack`, allocates remaining registers and places the remainder on stack [lib/ABI/FunctionType/ValueDistributor.cpp:111-126]().

Sources:
- [lib/ABI/FunctionType/ValueDistributor.cpp:14-160]()

### Position-Based vs Non-Position-Based

ABIs differ in how they handle argument positions:

**Position-Based ABIs** (e.g., Microsoft x64): Each argument has a designated position determining its register or stack location.

**Non-Position-Based ABIs** (e.g., System V x64): Arguments consume registers sequentially, and large arguments may skip to stack without consuming registers.

Sources:
- [lib/ABI/FunctionType/ValueDistributor.cpp:1-365]()

### Special Cases

#### Shadow Pointer to Aggregate Return Value (SPTAR)

When a function returns a large aggregate, the caller allocates space and passes a pointer as a hidden first argument [lib/ABI/FunctionType/ValueDistributor.h:161-176]().

#### Pointer-to-Copy

For large arguments exceeding register capacity, callers make a copy of the argument and pass a pointer to it (`UsesPointerToCopy`) [lib/ABI/FunctionType/ValueDistributor.h:52-52]().

Sources:
- [lib/ABI/FunctionType/ValueDistributor.h:1-236]()

## Function Type Conversion

The conversion system enables bidirectional transformation between `RawFunctionDefinition` and `CABIFunctionDefinition`.

### Raw to CABI Conversion

```mermaid
flowchart TD
    Start["tryConvertToCABI()"] --> Verify["Verify ABI compatibility"]
    Verify -->|incompatible| Fail["Return std::nullopt"]
    Verify -->|compatible| ConvertArgs["Convert register arguments"]
    ConvertArgs --> DeduceState["Deduce register state"]
    DeduceState --> ConvertStack["Convert stack arguments"]
    ConvertStack --> ConvertRet["Convert return values"]
    ConvertRet --> BuildCABI["Build CABIFunctionDefinition"]
    BuildCABI --> Replace["Replace old type definition"]
    Replace --> Success["Return new type"]
    
    subgraph "ToCABIConverter"
        ConvertArgs
        DeduceState
        ConvertStack
        ConvertRet
    end
```

**Diagram: Raw to CABI Conversion Process**

The `tryConvertToCABI()` function attempts to convert a `RawFunctionDefinition` to `CABIFunctionDefinition` by verifying ABI compatibility, converting register and stack arguments, processing return values, and replacing the type definition in the model [lib/ABI/FunctionType/Conversion.cpp:157-185]().

Sources:
- [lib/ABI/FunctionType/Conversion.cpp:50-185]()

### CABI to Raw Conversion

```mermaid
flowchart TD
    Start["convertToRaw()"] --> CreateRaw["Create RawFunctionDefinition"]
    CreateRaw --> DistributeRet["Distribute return value"]
    DistributeRet --> CheckSPTAR{"Uses SPTAR?"}
    CheckSPTAR -->|yes| AddSPTAR["Add shadow pointer argument"]
    CheckSPTAR -->|no| DistributeArgs["Distribute arguments"]
    AddSPTAR --> DistributeArgs
    DistributeArgs --> BuildStack["Build stack struct"]
    BuildStack --> SetPreserved["Set preserved registers"]
    SetPreserved --> Replace["Replace type definition"]
    Replace --> Success["Return new type"]
    
    subgraph "ToRawConverter"
        DistributeRet
        DistributeArgs
        BuildStack
    end
```

**Diagram: CABI to Raw Conversion Process**

The `convertToRaw()` function converts a `CABIFunctionDefinition` to `RawFunctionDefinition` by distributing return values, handling SPTAR if needed, distributing arguments into registers and stack struct fields, setting preserved registers, and replacing the type definition [lib/ABI/FunctionType/Layout.cpp:73-306]().

Sources:
- [lib/ABI/FunctionType/Layout.cpp:73-306]()

## Type Alignment

The ABI system provides type alignment computation according to platform-specific rules using `abi::Definition::alignment()` and `hasNaturalAlignment()` [include/revng/Model/ABI/Definition.h]().

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/Definition.cpp:219-419]()

## Summary

The ABI detection and analysis system is a foundational component of revng that enables accurate representation and manipulation of function interfaces. By understanding and applying ABI rules, revng can correctly handle function arguments, return values, and calling conventions across different architectures and platforms.

Sources:
- [include/revng/Model/ABI/Definition.h]()
- [lib/ABI/FunctionType/Conversion.cpp:1-749]()
- [lib/ABI/FunctionType/Layout.cpp:1-718]()
- [lib/ABI/Analyses/ConvertFunctionsToCABI.cpp:1-312]()

---

# Page: Binary Lifting

# Binary Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)

</details>



Binary lifting is the foundational process of translating machine code instructions from an input binary into LLVM IR using LibTcg. This page provides a high-level overview of the lifting architecture, orchestration, jump target management, instruction translation, and state management.

For details on preceding steps, see [Binary Import and Analysis](#3). For subsequent processing, see [Early Function Analysis and Isolation](#5).

Sources: [lib/Lift/CodeGenerator.cpp:1-61](), [include/revng/Support/IRHelpers.h:1-36]()

---

## 4.1. Code Generation Overview

The code generation subsystem is responsible for orchestrating the overall translation process. The core component, `CodeGenerator`, initializes the target LLVM module, sets up architecture-specific data layouts, and links both the declarative helper modules (`HelpersModule`) and early-linked modules (`EarlyLinkedModule`) into the translation context [lib/Lift/CodeGenerator.cpp:153-191]().

```mermaid
graph TB
    subgraph "Orchestration"
        CG["CodeGenerator [lib/Lift/CodeGenerator.cpp:153-191]()"]
    end
    
    subgraph "Support Modules"
        HLP["HelpersModule [lib/Lift/CodeGenerator.cpp:169-171]()"]
        EARLY["EarlyLinkedModule [lib/Lift/CodeGenerator.cpp:173-181]()"]
    end
    
    CG --> HLP
    CG --> EARLY

    style CG fill:#f9f9f9
    style HLP fill:#f9f9f9
    style EARLY fill:#f9f9f9
```

For details, see [Code Generation Overview](#4.1).

Sources: [lib/Lift/CodeGenerator.cpp:153-191]()

---

## 4.2. Jump Target Management and CFG Discovery

Discovering control flow entry points and structuring basic blocks is managed by `JumpTargetManager` and `RootAnalyzer`. They track known jump targets via `JumpTargetReason` flags, manage dispatchers, and resolve indirect branches utilizing value materialization and static data analysis [lib/Lift/JumpTargetManager.h:156-219](), [lib/Lift/RootAnalyzer.cpp:44-46]().

```mermaid
graph TB
    subgraph "Control Flow Discovery"
        JTM["JumpTargetManager [lib/Lift/JumpTargetManager.h:156-219]()"]
        RA["RootAnalyzer [lib/Lift/RootAnalyzer.cpp:44-46]()"]
    end
    
    JTM --> RA

    style JTM fill:#f9f9f9
    style RA fill:#f9f9f9
```

For details, see [Jump Target Management and CFG Discovery](#4.2).

Sources: [lib/Lift/JumpTargetManager.h:156-219](), [lib/Lift/RootAnalyzer.cpp:44-46]()

---

## 4.3. Instruction Translation

The `InstructionTranslator` component handles the core translation of LibTcg intermediate instructions into equivalent LLVM IR operations [lib/Lift/InstructionTranslator.cpp:43-51](). It maps arithmetic, logical, and memory access opcodes while emitting instruction-boundary markers (`newpc`) for tracking and disassembly [lib/Lift/InstructionTranslator.cpp:46-139]().

```mermaid
graph TB
    subgraph "Translation Unit"
        IT["InstructionTranslator [lib/Lift/InstructionTranslator.cpp:43-51]()"]
        TCG["LibTcg Instruction Stream"]
    end
    
    TCG --> IT

    style IT fill:#f9f9f9
    style TCG fill:#f9f9f9
```

For details, see [Instruction Translation](#4.3).

Sources: [lib/Lift/InstructionTranslator.cpp:43-51]()

---

## 4.4. Variable and State Management

CPU registers and temporary variables are managed by `VariableManager`, which maps offsets within QEMU's CPU state structures to LLVM global variables known as CPU State Variables (CSVs) [lib/Lift/VariableManager.cpp:144-185](). It also handles QEMU helper function calls, tracking register reads and writes across helper boundaries.

```mermaid
graph TB
    subgraph "State Layer"
        VM["VariableManager [lib/Lift/VariableManager.cpp:144-185]()"]
    end

    style VM fill:#f9f9f9
```

For details, see [Variable and State Management](#4.4).

Sources: [lib/Lift/VariableManager.cpp:144-185]()

---

# Page: Code Generation Overview

# Code Generation Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/Runtime/PlainMetaAddress.h](include/revng/Runtime/PlainMetaAddress.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [lib/Lift/CMakeLists.txt](lib/Lift/CMakeLists.txt)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/NoReturnAnalysis.cpp](lib/Lift/NoReturnAnalysis.cpp)
- [lib/Lift/NoReturnAnalysis.h](lib/Lift/NoReturnAnalysis.h)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Model/Importer/Binary/CMakeLists.txt](lib/Model/Importer/Binary/CMakeLists.txt)
- [lib/Model/Importer/CMakeLists.txt](lib/Model/Importer/CMakeLists.txt)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)
- [share/revng/early-linked.c](share/revng/early-linked.c)
- [share/revng/support.c](share/revng/support.c)
- [share/revng/support.h](share/revng/support.h)

</details>



## Purpose and Scope

This page documents the `CodeGenerator` system, which orchestrates the translation of machine code to LLVM IR. The `CodeGenerator` class defined in `[lib/Lift/CodeGenerator.cpp:1-224]()` is the top-level component in the binary lifting pipeline (`[include/revng/Lift/Lift.h:1-47]()`), coordinating several subsystems to transform executable code into a structured intermediate representation.

For details about how individual instructions are translated, see [Instruction Translation](#4.3). For CFG discovery and basic block management, see [Jump Target Management and CFG Discovery](#4.2). For CPU state and temporary variable handling, see [Variable and State Management](#4.4).

Sources: `[lib/Lift/CodeGenerator.cpp:1-224]()`, `[include/revng/Lift/Lift.h:1-47]()`

## Architecture Overview

The `CodeGenerator` orchestrates five primary subsystems that collaborate to lift binary code. The following diagram bridges natural language functional concepts to code entities (`CodeGenerator`, `LibTcg`, `VariableManager`, `JumpTargetManager`, `InstructionTranslator`, `ProgramCounterHandler`).

Title: "Code Generator Subsystem Architecture"
```mermaid
graph TB
    CG["CodeGenerator (CodeGenerator.cpp)"]
    LIBTCG["LibTcg (LibTcg.h)"]
    VM["VariableManager (VariableManager.h)"]
    JTM["JumpTargetManager (JumpTargetManager.h)"]
    IT["InstructionTranslator (InstructionTranslator.h)"]
    PCH["ProgramCounterHandler (ProgramCounterHandler.h)"]
    
    CG -->|"uses"| LIBTCG
    CG -->|"creates & manages"| VM
    CG -->|"creates & manages"| JTM
    CG -->|"creates & manages"| IT
    CG -->|"provides"| PCH
    
    IT -->|"reads/writes via"| VM
    IT -->|"registers targets in"| JTM
    IT -->|"translates blocks from"| LIBTCG
    IT -->|"uses"| PCH
    
    JTM -->|"uses"| PCH
```

Sources: `[lib/Lift/CodeGenerator.cpp:1-224]`, `[lib/Lift/CodeGenerator.cpp:222-723]`, `[lib/Lift/JumpTargetManager.h:156-219]`, `[include/revng/Lift/VariableManager.h:45-184]`

## Key Components and Their Roles

| Component | Primary Responsibility | Key Types / Classes |
|-----------|----------------------|---------------------|
| **CodeGenerator** | Top-level orchestration, initialization, finalization | `CodeGenerator` `[lib/Lift/CodeGenerator.cpp:155]()` |
| **LibTcg** | Binary-to-TCG translation via QEMU | `LibTcg` `[lib/Lift/LibTcg.cpp:1-14]()`, `TranslationBlock` |
| **VariableManager** | Manage CPU state globals (CSVs) and temporaries | `VariableManager` `[lib/Lift/VariableManager.cpp:144]()` |
| **JumpTargetManager** | Discover and track basic blocks, CFG structure | `JumpTargetManager` `[lib/Lift/JumpTargetManager.h:156]()` |
| **InstructionTranslator** | Convert LibTcg instructions to LLVM IR | `InstructionTranslator` `[lib/Lift/InstructionTranslator.cpp:43]()` |
| **ProgramCounterHandler** | Serialize/deserialize PC values | `ProgramCounterHandler` `[lib/Model/ProgramCounterHandler.h:1-50]()` |

Sources: `[lib/Lift/CodeGenerator.cpp:139-220]`, `[lib/Lift/VariableManager.cpp:144-185]`, `[lib/Lift/JumpTargetManager.h:153-349]`, `[lib/Lift/InstructionTranslator.cpp:43-50]`

## CodeGenerator Class Structure

The structure of the `CodeGenerator` binds raw binary views, target modules, models, and helper bitcode collections.

Title: "CodeGenerator Field Relationships to Code Entities"
```mermaid
graph LR
    subgraph "CodeGenerator Members"
        RB["RawBinaryView RawBinary"]
        TM["llvm::Module* TheModule"]
        MODEL["TupleTree<model::Binary> Model"]
        HM["std::unique_ptr<llvm::Module> HelpersModule"]
        ELM["std::unique_ptr<llvm::Module> EarlyLinkedModule"]
        ARCH["model::Architecture::Values TargetArchitecture"]
    end
    
    subgraph "Created During translate()"
        VAR["VariableManager Variables"]
        JT["JumpTargetManager JumpTargets"]
        TRANS["InstructionTranslator Translator"]
    end
    
    RB -.->|"reads bytes"| TRANS
    MODEL -.->|"provides metadata"| JT
    HM -.->|"linked into"| TM
    ELM -.->|"linked into"| TM
```

Sources: `[lib/Lift/CodeGenerator.cpp:141-220]`

## Translation Workflow

The translation process follows a structured sequence handled by `CodeGenerator::translate(...)` in `[lib/Lift/CodeGenerator.cpp:193-697]()`.

Title: "Translation Pipeline Control Flow"
```mermaid
graph TD
    START["CodeGenerator::translate()"]
    INIT["Initialization Phase"]
    LINK["Linker::linkInModule()"]
    CREATE["Instantiate Managers"]
    HARVEST["RootAnalyzer / Entry Harvesting"]
    
    LOOP_START{"JumpTargets::peek() Valid?"}
    PEEK["Peek Next Address"]
    FETCH["RawBinaryView::getFromAddressOn()"]
    LIBTCG_TRANS["LibTcg::translateBlock()"]
    PREPROC["InstructionTranslator::preprocess()"]
    
    INST_LOOP{"More Tcg Instructions?"}
    NEW_INST["LIBTCG_op_insn_start"]
    TRANS_OP["InstructionTranslator::translate()"]
    EMIT_IR["Emit LLVM IR Instruction"]
    CHECK_PC["Check Jump Targets"]
    
    FINALIZE["Finalization Phase"]
    OPTIMIZE["Run SROA / InstCombine / DCE"]
    END["Translation Complete"]
    
    START --> INIT
    INIT --> LINK
    LINK --> CREATE
    CREATE --> HARVEST
    HARVEST --> LOOP_START
    
    LOOP_START -->|"Yes"| PEEK
    LOOP_START -->|"No"| FINALIZE
    
    PEEK --> FETCH
    FETCH --> LIBTCG_TRANS
    LIBTCG_TRANS --> PREPROC
    PREPROC --> INST_LOOP
    
    INST_LOOP -->|"Yes"| NEW_INST
    NEW_INST --> TRANS_OP
    TRANS_OP --> EMIT_IR
    EMIT_IR --> CHECK_PC
    CHECK_PC --> INST_LOOP
    
    INST_LOOP -->|"No"| LOOP_START
    
    FINALIZE --> OPTIMIZE
    OPTIMIZE --> END
```

Sources: `[lib/Lift/CodeGenerator.cpp:193-723]`, `[lib/Lift/InstructionTranslator.cpp:43-100]`

## Initialization Phase

The initialization phase parses helper bitcode, links libraries, and constructs foundational managers:

1. **Module Linking**: Links `HelpersModule` (`[lib/Lift/CodeGenerator.cpp:169-171]()`) and `EarlyLinkedModule` (`[lib/Lift/CodeGenerator.cpp:173-181]()`) into `TheModule`.
2. **Tagging**: Applies `FunctionTags::QEMU` to early-linked functions and registers exception flags.
3. **VariableManager Creation**: Initializes global CPU state mappings via `VariableManager` constructor (`[lib/Lift/VariableManager.cpp:144-185]()`).
4. **JumpTargetManager Creation**: Sets up trackable basic block targets and metadata links (`[lib/Lift/JumpTargetManager.cpp:70-80]()`).

Sources: `[lib/Lift/CodeGenerator.cpp:155-191]`, `[lib/Lift/VariableManager.cpp:144-185]`, `[lib/Lift/JumpTargetManager.cpp:70-80]`

## Main Translation Loop

Iterates over unexplored basic block addresses (`[lib/Lift/CodeGenerator.cpp:372-599]()`), decoding instructions using `LibTcg` (`[lib/Lift/LibTcg.cpp]`) and generating corresponding LLVM IR operations through `InstructionTranslator` (`[lib/Lift/InstructionTranslator.cpp]`):

- Encounters `LIBTCG_op_insn_start` to emit `newpc` instruction boundary markers (`[lib/Lift/InstructionTranslator.cpp:46-51]()`).
- Translates arithmetic, logic, load, and store operations (`[lib/Lift/InstructionTranslator.cpp:92-140]()`).
- Records direct and indirect control flow targets using `JumpTargetManager` (`[lib/Lift/JumpTargetManager.cpp:75-128]()`).

Sources: `[lib/Lift/CodeGenerator.cpp:372-599]`, `[lib/Lift/InstructionTranslator.cpp:43-140]`, `[lib/Lift/JumpTargetManager.cpp:75-128]`

## Instruction Processing Details

Instruction translation maps TCG (Tiny Code Generator) IR opcodes to LLVM IR instructions while maintaining CPU state consistency.

Sources: `[lib/Lift/InstructionTranslator.cpp:43-140]`, `[lib/Lift/CodeGenerator.cpp:453-577]`

## Jump Target Discovery

`JumpTargetManager` (`[lib/Lift/JumpTargetManager.h:156-219]()`) tracks basic blocks via `JumpTarget` structures containing reasons (`JumpTargetReason::Values`):
- `GlobalData`: Discovered through static data scans.
- `DirectJump`: Target of direct branches (`[lib/Lift/JumpTargetManager.cpp:47-52]()`).
- `PostHelper`: Fallthrough blocks after helper calls.

Sources: `[lib/Lift/JumpTargetManager.h:156-219]`, `[lib/Lift/JumpTargetManager.cpp:47-128]`

## Finalization Phase

The finalization stage (`[lib/Lift/CodeGenerator.cpp:606-697]()`) prepares the lifted LLVM module for downstream analysis and isolation:
1. Reorders basic blocks in Reverse Post-Order (RPOT) for optimal layout.
2. Removes `helpers_list` and resets `cpu_loop_exiting` flags (`[lib/Lift/CodeGenerator.cpp:637-660]()`).
3. Executes optimization passes (SROA, InstCombine, DCE) on the root function (`[lib/Lift/CodeGenerator.cpp:683-691]()`).
4. Finalizes `VariableManager` to produce the `set_register` helper function (`[lib/Lift/VariableManager.cpp:43]`, `[lib/Lift/CodeGenerator.cpp:697]()`).

Sources: `[lib/Lift/CodeGenerator.cpp:606-723]`, `[lib/Lift/VariableManager.cpp:43]`

## CSV and Temporary Management

`VariableManager` (`[lib/Lift/VariableManager.cpp:144-185]()`) maps architectural registers and CPU state structures (`struct ArchCPU`) to LLVM global variables (`@env`), enabling efficient loads and stores across block boundaries.

Sources: `[lib/Lift/VariableManager.cpp:144-185]`, `[include/revng/Lift/VariableManager.h:45-184]`

## Optimization Strategy

Balancing speed and code quality, translation performs minimal optimizations inline, deferring heavy lowering passes (SROA, Dead Code Elimination, and InstCombine) to the end of `CodeGenerator::translate()` (`[lib/Lift/CodeGenerator.cpp:683-691]()`) and subsequent pipeline passes.

Sources: `[lib/Lift/CodeGenerator.cpp:683-704]`

## Error Handling and Validation

Validation checkpoints throughout `CodeGenerator` and `InstructionTranslator` ensure correct block structure, verified PC ranges, and valid LLVM module states (`[lib/Lift/CodeGenerator.cpp:696-697]()`). Abort conditions trigger structured diagnostics and clean termination via `revng_abort()` (`[include/revng/Support/IRHelpers.h:50-70]()`).

Sources: `[lib/Lift/CodeGenerator.cpp:696-698]`, `[include/revng/Support/IRHelpers.h:50-70]`

---

# Page: Jump Target Management and CFG Discovery

# Jump Target Management and CFG Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/BasicAnalyses/MaterializedValue.h](include/revng/BasicAnalyses/MaterializedValue.h)
- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/MFP/DOTGraphTraits.h](include/revng/MFP/DOTGraphTraits.h)
- [include/revng/MFP/Graph.h](include/revng/MFP/Graph.h)
- [include/revng/MFP/MFP.h](include/revng/MFP/MFP.h)
- [include/revng/RegisterUsageAnalyses/Liveness.h](include/revng/RegisterUsageAnalyses/Liveness.h)
- [include/revng/RegisterUsageAnalyses/ReachingDefinitions.h](include/revng/RegisterUsageAnalyses/ReachingDefinitions.h)
- [include/revng/Support/DOTGraphTraits.h](include/revng/Support/DOTGraphTraits.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [include/revng/Support/OpaqueRegisterUser.h](include/revng/Support/OpaqueRegisterUser.h)
- [include/revng/ValueMaterializer/AdvancedValueInfo.h](include/revng/ValueMaterializer/AdvancedValueInfo.h)
- [include/revng/ValueMaterializer/ControlFlowEdgesGraph.h](include/revng/ValueMaterializer/ControlFlowEdgesGraph.h)
- [include/revng/ValueMaterializer/DataFlowGraph.h](include/revng/ValueMaterializer/DataFlowGraph.h)
- [include/revng/ValueMaterializer/ValueMaterializer.h](include/revng/ValueMaterializer/ValueMaterializer.h)
- [lib/BasicAnalyses/MaterializedValue.cpp](lib/BasicAnalyses/MaterializedValue.cpp)
- [lib/EarlyFunctionAnalysis/AnalyzeRegisterUsage.cpp](lib/EarlyFunctionAnalysis/AnalyzeRegisterUsage.cpp)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)
- [lib/ValueMaterializer/AdvancedValueInfo.cpp](lib/ValueMaterializer/AdvancedValueInfo.cpp)
- [lib/ValueMaterializer/DataFlowGraph.cpp](lib/ValueMaterializer/DataFlowGraph.cpp)
- [lib/ValueMaterializer/ValueMaterializer.cpp](lib/ValueMaterializer/ValueMaterializer.cpp)
- [share/revng/test/tests/analysis/CollectCFG/x86_64/switch-jump-table-and-mask.S.cfg.yml](share/revng/test/tests/analysis/CollectCFG/x86_64/switch-jump-table-and-mask.S.cfg.yml)
- [share/revng/test/tests/analysis/CollectCFG/x86_64/switch-jump-table-and-mask.S.filecheck](share/revng/test/tests/analysis/CollectCFG/x86_64/switch-jump-table-and-mask.S.filecheck)
- [tests/unit/AdvancedValueInfo.cpp](tests/unit/AdvancedValueInfo.cpp)
- [tests/unit/RegisterUsageAnalyses.cpp](tests/unit/RegisterUsageAnalyses.cpp)

</details>



## Purpose and Scope

The Jump Target Management and Control Flow Graph (CFG) discovery subsystem is responsible for bridging raw binary machine code with structured LLVM IR control flow. Its core components—`JumpTargetManager`, `RootAnalyzer`, and the `ValueMaterializer` subsystem—cooperate to:

1. **Iteratively Discover Jump Targets**: Scan global data, direct branches, and indirect branches via `JumpTargetManager::registerJT` [lib/Lift/JumpTargetManager.h:220-230]() and `RootAnalyzer` passes.
2. **Resolve Indirect Branches**: Utilize `ValueMaterializer` (such as `AdvancedValueInfoMFI`) to compute constant ranges and track writes to the program counter (`PC`), transforming dynamic control flow into direct edges or dispatcher switch cases [lib/Lift/RootAnalyzer.cpp:40-46](), [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-82]().
3. **Manage Basic Blocks**: Create, split, and purge `llvm::BasicBlock` instances corresponding to discovered machine code instruction boundaries [lib/Lift/JumpTargetManager.cpp:910-978]().

For overall lifting orchestration, see [Code Generation Overview](#4.1), and for instruction-level translation, see [Instruction Translation](#4.3).

Sources: [lib/Lift/JumpTargetManager.h:153-156](), [lib/Lift/JumpTargetManager.cpp:455-508](), [lib/Lift/RootAnalyzer.cpp:40-46](), [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-82]()

## Core Concepts and Data Structures

Jump target management revolves around several foundational classes and enums defined in `JumpTargetManager.h` and associated lift modules:

- `JumpTargetManager`: Manages the mapping of `MetaAddress` to `llvm::BasicBlock`, tracks unexplored targets, executable ranges, and dispatcher state [lib/Lift/JumpTargetManager.h:156-216]().
- `JumpTarget`: Encapsulates an `llvm::BasicBlock` pointer and bitmasked `JTReason` values (`DirectJump`, `IndirectJump`, `GlobalData`, etc.) [lib/Lift/JumpTargetManager.h:168-217]().
- `RootAnalyzer`: Coordinates iterative CFG recovery and invokes value materialization passes on the lifted module [lib/Lift/RootAnalyzer.cpp:40-46]().
- `AdvancedValueInfoMFI`: Monotone Framework Instance (`mfp::MonotoneFrameworkInstance`) implementing range analysis for register and memory values across control flow edges [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-82]().

**Jump Target and Dispatcher Code Entity Architecture**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        TargetDiscovery["JumpTargetDiscovery"]
        IndirectResolution["IndirectBranchResolution"]
    end

    subgraph "CodeEntitySpace"
        JTM["JumpTargetManager"]
        RA["RootAnalyzer"]
        PCH["ProgramCounterHandler"]
        TDBP["TranslateDirectBranchesPass"]
        AVI["AdvancedValueInfoMFI"]
        JT["JumpTargetManager::JumpTarget"]
    end

    TargetDiscovery --> JTM
    TargetDiscovery --> RA
    IndirectResolution --> PCH
    IndirectResolution --> TDBP
    IndirectResolution --> AVI
    JTM --> JT
```

Sources: [lib/Lift/JumpTargetManager.h:156-217](), [lib/Lift/RootAnalyzer.cpp:40-46](), [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-82]()

## CFG Discovery Process and JumpTargetManager

The `JumpTargetManager` drives the iterative discovery loop. It initializes executable ranges from `model::Binary` and sets up the root dispatcher structure [lib/Lift/JumpTargetManager.cpp:464-516]().

**CFG Discovery and Exploration Data Flow**

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        CG["CodeGenerator::translate"] --> JTM_Init["JumpTargetManager::JumpTargetManager"]
        JTM_Init --> Harvest["JumpTargetManager::harvestGlobalData"]
        Harvest --> RegEntry["JumpTargetManager::registerJT"]
        RegEntry --> UnexploredQueue["JumpTargetManager::Unexplored"]
        UnexploredQueue --> Peek["JumpTargetManager::peek"]
        Peek --> IT["InstructionTranslator::translateInstruction"]
        IT --> RegInst["JumpTargetManager::registerInstruction"]
        IT --> NewPC["NewPCHelper::get"]
        NewPC --> RegNew["JumpTargetManager::registerJT"]
        RegNew --> UnexploredQueue
    end
```

### Key Methods and Roles
- `registerJT(MetaAddress Address, JumpTargetReason::Values Reason)`: Creates a new basic block or retrieves an existing one, splitting mid-instruction blocks if necessary [lib/Lift/JumpTargetManager.cpp:910-978]().
- `peek()`: Pops the next unexplored `BlockWithAddress` target from the work queue [lib/Lift/JumpTargetManager.h:165-225]().
- `harvestGlobalData()`: Scans initialized data sections for embedded code pointers to seed initial targets [lib/Lift/JumpTargetManager.cpp:394-462]().

Sources: [lib/Lift/JumpTargetManager.h:156-225](), [lib/Lift/JumpTargetManager.cpp:394-516](), [lib/Lift/JumpTargetManager.cpp:910-978]()

## RootAnalyzer and ValueMaterializer-Driven Indirect Branch Resolution

Indirect branch targets and constant memory loads are resolved using `RootAnalyzer` in conjunction with `ValueMaterializer` and `TranslateDirectBranchesPass`. 

`RootAnalyzer` applies passes such as `ConstantLoadsFolderPass` and invokes data-flow range analyses (`AdvancedValueInfoMFI`) to determine constant values written to the program counter (`PC`) before `exitTB` calls [lib/Lift/RootAnalyzer.cpp:108-166](), [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-204]().

**ValueMaterializer and Branch Resolution Pipeline**

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        RA_Run["RootAnalyzer::run"] --> AVI_MFI["AdvancedValueInfoMFI::applyTransferFunction"]
        AVI_MFI --> LVI["llvm::LazyValueInfo & DFRA"]
        LVI --> RangeCalc["ConstantRangeSet Extraction"]
        RangeCalc --> TDBP_Run["TranslateDirectBranchesPass::runOnModule"]
        TDBP_Run --> PinStore["TranslateDirectBranchesPass::pinMaterializedValues"]
        PinStore --> PCH_Build["ProgramCounterHandler::buildDispatcher"]
    end
```

### TranslateDirectBranchesPass Logic
1. Iterates over users of `exitTB` functions [lib/Lift/JumpTargetManager.cpp:150-175]().
2. Inspects `revng.targets` metadata or materialized value ranges [lib/Lift/JumpTargetManager.cpp:155-172]().
3. Pins static destinations using `ProgramCounterHandler::buildDispatcher`, replacing indirect exits with direct `BranchInst` or `SwitchInst` edges [lib/Lift/JumpTargetManager.cpp:75-128]().

Sources: [lib/Lift/RootAnalyzer.cpp:40-166](), [lib/Lift/JumpTargetManager.cpp:75-189](), [lib/ValueMaterializer/AdvancedValueInfo.cpp:46-204]()

## Basic Block Creation and Splitting Logic

When `JumpTargetManager::registerJT` encounters an address that falls inside an existing basic block (mid-instruction split), it splits the block using `llvm::BasicBlock::splitBasicBlock` [lib/Lift/JumpTargetManager.cpp:910-978]().

| Condition | Action Taken |
|---|---|
| Address already registered in `JumpTargets` | Returns existing `BasicBlock*` and updates reason bits [lib/Lift/JumpTargetManager.cpp:910-930]() |
| Address falls on an existing instruction via `OriginalInstructionAddresses` | Splits containing block at the instruction iterator; marks block for purging [lib/Lift/JumpTargetManager.cpp:931-955]() |
| Address is completely new | Creates a new `llvm::BasicBlock` with a Mangle/MetaAddress-derived name and registers it in `JumpTargets` [lib/Lift/JumpTargetManager.cpp:956-978]() |

Sources: [lib/Lift/JumpTargetManager.cpp:910-978]()

---

# Page: Instruction Translation

# Instruction Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/Support/Error.h](include/revng/Support/Error.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [include/revng/Support/PathList.h](include/revng/Support/PathList.h)
- [include/revng/Support/ProgramRunner.h](include/revng/Support/ProgramRunner.h)
- [include/revng/Support/ResourceFinder.h](include/revng/Support/ResourceFinder.h)
- [include/revng/Support/TemporaryFile.h](include/revng/Support/TemporaryFile.h)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/InstructionTranslator.h](lib/Lift/InstructionTranslator.h)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)
- [lib/Support/PathList.cpp](lib/Support/PathList.cpp)
- [lib/Support/ProgramRunner.cpp](lib/Support/ProgramRunner.cpp)
- [lib/Support/ResourceFinder.cpp](lib/Support/ResourceFinder.cpp)

</details>



## Purpose and Scope

This document describes the instruction translation subsystem within revng, which is responsible for converting machine code instructions into LLVM Intermediate Representation (IR) using LibTcg. Instruction translation is a critical component of the lifting process that enables further analysis and transformation of binary code.

For information about how jump targets are identified and managed during lifting, see [Jump Target Management and CFG Discovery](#4.2).

Sources: `[lib/Lift/InstructionTranslator.cpp:1-5]()`, `[lib/Lift/CodeGenerator.cpp:1-5]()`

## Overview of Instruction Translation

Instruction translation in revng operates on LibTcg instructions, which are produced by QEMU's Tiny Code Generator (TCG) integrated via `LibTcg`. The `InstructionTranslator` class converts these LibTcg instructions into LLVM IR within the `root` function, preserving binary semantics while enabling higher-level analysis.

**LibTcg Translation Flow**

```mermaid
flowchart TB
    BinaryCode["Machine Code"]
    LibTcgBlock["LibTcgTranslationBlock"]
    InstrTrans["InstructionTranslator"]
    LLVMIR["LLVM IR"]
    
    BinaryCode --> |"translateBlock"| LibTcgBlock
    LibTcgBlock --> |"translate"| InstrTrans
    InstrTrans --> |"Builder.Create"| LLVMIR
    
    subgraph SupportingComponents["Supporting Components"]
        VM["VariableManager"]
        JTM["JumpTargetManager"]
        PCH["ProgramCounterHandler"]
    end
    
    InstrTrans -.-> VM
    InstrTrans -.-> JTM
    InstrTrans -.-> PCH
```

Sources: `[lib/Lift/InstructionTranslator.cpp:43-52]`, `[lib/Lift/CodeGenerator.cpp:193-211]()`

## Core Components

### InstructionTranslator Class

The `InstructionTranslator` class translates LibTcg instructions to LLVM IR. It is instantiated once per translation session and reused across multiple `LibTcgTranslationBlock` structures.

**InstructionTranslator Class Structure**

```mermaid
classDiagram
    class InstructionTranslator {
        -LibTcg& LibTcg
        -IRBuilder& Builder
        -VariableManager& Variables
        -JumpTargetManager& JumpTargets
        +newInstruction()
        +translate()
        +translateCall()
        +translateOpcode()
        +preprocess()
        +finalizeNewPCMarkers()
        +reset()
    }
    
    class LibTcgInstruction {
        +opcode: LibTcgOpcode
        +nb_iargs: uint8_t
        +nb_oargs: uint8_t
        +nb_cargs: uint8_t
    }
    
    InstructionTranslator --> LibTcgInstruction : "translates"
    InstructionTranslator --> VariableManager : "loads/stores CSVs"
    InstructionTranslator --> JumpTargetManager : "registers targets"
```

Sources: `[lib/Lift/InstructionTranslator.cpp:43-52]`, `[lib/Lift/VariableManager.cpp:144-185]()`

### LibTcg Instruction Structure

LibTcg instructions contain an opcode and three types of arguments: input arguments (`input_args`), output arguments (`output_args`), and constant arguments (`constant_args`).

**LibTcgInstruction Argument Types**

| Argument Type | Purpose | Example Opcodes |
|---------------|---------|-----------------|
| `input_args` | Source operands | `LIBTCG_op_add_i32`, `LIBTCG_op_and_i32` |
| `output_args` | Destination operands | `LIBTCG_op_mov_i32`, `LIBTCG_op_sub_i32` |
| `constant_args` | Immediate values, labels | `LIBTCG_op_brcond_i32`, `LIBTCG_op_deposit_i32` |

```mermaid
flowchart LR
    LibTcgInstr["LibTcgInstruction"]
    
    LibTcgInstr --> InArgs["input_args"]
    LibTcgInstr --> OutArgs["output_args"]
    LibTcgInstr --> ConstArgs["constant_args"]
    
    InArgs --> LoadVal["Load Value"]
    ConstArgs --> ConstVal["Constant Value"]
    LoadVal --> TranslateOp["translateOpcode"]
    ConstVal --> TranslateOp
    TranslateOp --> Result["Result Value"]
    Result --> OutArgs
```

Sources: `[lib/Lift/InstructionTranslator.cpp:45-51]`, `[lib/Lift/InstructionTranslator.cpp:92-140]()`

### Translation Loop

The translation loop in `CodeGenerator::translate()` processes each `LibTcgTranslationBlock` instruction-by-instruction, distinguishing instruction types by their `opcode`.

**Translation Loop Structure**

```mermaid
flowchart TD
    Start["CodeGenerator::translate"] --> LibTcgTranslate["LibTcg.translateBlock"]
    LibTcgTranslate --> LoopStart["For each LibTcgInstruction"]
    
    LoopStart --> CheckOpcode{"Opcode Type"}
    
    CheckOpcode --> |"LIBTCG_op_insn_start"| NewInstr["InstructionTranslator::newInstruction"]
    CheckOpcode --> |"LIBTCG_op_call"| CallHelper["InstructionTranslator::translateCall"]
    CheckOpcode --> |"Other"| Translate["InstructionTranslator::translate"]
    
    NewInstr --> LoopStart
    CallHelper --> LoopStart
    Translate --> LoopStart
```

Sources: `[lib/Lift/CodeGenerator.cpp:193-211]`, `[lib/Lift/InstructionTranslator.cpp:45-52]()`

## Opcode Translation

The `translateOpcode()` method dispatches on `LibTcgOpcode` values to generate appropriate LLVM IR.

### Binary Operations

Binary operations map directly to LLVM binary operators via `opcodeToBinaryOp()`. The function `getRegisterSize()` determines whether to use 32-bit or 64-bit operations.

**Binary Operation Translation**

| LibTcg Opcode | LLVM Instruction | Register Size |
|---------------|------------------|---------------|
| `LIBTCG_op_add_i32` | `Instruction::Add` | 32-bit |
| `LIBTCG_op_add_i64` | `Instruction::Add` | 64-bit |
| `LIBTCG_op_sub_i32` | `Instruction::Sub` | 32-bit |
| `LIBTCG_op_mul_i64` | `Instruction::Mul` | 64-bit |

Sources: `[lib/Lift/InstructionTranslator.cpp:92-140]`, `[lib/Lift/InstructionTranslator.cpp:156-222]()`

### Memory Operations

Memory operations (`LIBTCG_op_qemu_ld_*`, `LIBTCG_op_qemu_st_*`) translate into LLVM `load`/`store` instructions with pointer arithmetic.

```mermaid
flowchart TD
    MemOp["LIBTCG_op_qemu_ld/st"] --> LoadArgs["Load address & value"]
    LoadArgs --> ComputeAddr["Builder.CreateIntToPtr"]
    ComputeAddr --> Access["Builder.CreateLoad / CreateStore"]
```

Sources: `[lib/Lift/InstructionTranslator.cpp:156-222]()`

### Helper Function Calls

Helper function calls (`LIBTCG_op_call`) are translated by looking up the helper name, retrieving the LLVM function from the module, and emitting a `CallInst`.

Sources: `[lib/Lift/InstructionTranslator.cpp:563-628]()`

## Program Counter Tracking

The `ProgramCounterHandler` manages PC state across translation. `InstructionTranslator::newInstruction()` emits a call to the `newpc` marker function at the start of each machine instruction.

**newpc Marker Arguments**

| Argument | Type | Purpose |
|----------|------|---------|
| 0 | `i8*` | `BasicBlockID` as string |
| 1 | `i64` | Instruction size in bytes |
| 2 | `i32` | IsJumpTarget flag |

Sources: `[lib/Support/IRHelpers.cpp:112-176]`, `[lib/Lift/InstructionTranslator.cpp:45-51]()`

## CPU State Management via VariableManager

The `VariableManager` class manages access to CPU state variables (CSVs) stored in global variables, mapping LibTcg offsets to LLVM `GlobalVariable` instances.

```mermaid
flowchart TB
    Arg["LibTcgArgument"] --> VM["VariableManager::getOrCreate"]
    VM --> CSV["getByCPUStateOffset"]
    CSV --> Global["GlobalVariable (@env)"]
```

Sources: `[lib/Lift/VariableManager.cpp:144-185]`, `[lib/Lift/VariableManager.cpp:187-207]()`

## Temporary Variable Management

`InstructionTranslator` manages temporary variables using `VariableManager`, distinguishing between Translation Block (TB) temporaries and Extended Basic Block (EBB) temporaries.

Sources: `[lib/Lift/VariableManager.cpp:49-86]()`

## Integration with JumpTargetManager

`InstructionTranslator` cooperates with `JumpTargetManager` to check existing basic blocks and register jump targets when encountering new PCs.

Sources: `[lib/Lift/JumpTargetManager.cpp:70-128]`, `[lib/Lift/JumpTargetManager.h:156-217]()`

## Direct Jump Registration

`InstructionTranslator::registerDirectJumps()` processes deferred direct branches after translating a block, resolving target PCs and updating branch destinations.

Sources: `[lib/Lift/JumpTargetManager.cpp:70-128]()`

## Overall Translation Architecture

```mermaid
flowchart TB
    Binary["Machine Code"] --> Translate["CodeGenerator::translate"]
    Translate --> IT["InstructionTranslator"]
    IT --> VM["VariableManager"]
    IT --> JTM["JumpTargetManager"]
    IT --> LLVM["LLVM IR (root function)"]
```

Sources: `[lib/Lift/CodeGenerator.cpp:193-211]`, `[lib/Lift/InstructionTranslator.cpp:43-52]()`

---

# Page: Variable and State Management

# Variable and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Lift/VariableManager.h](include/revng/Lift/VariableManager.h)
- [include/revng/Support/NewPC.h](include/revng/Support/NewPC.h)
- [include/revng/Support/OpaqueFunctionsPool.h](include/revng/Support/OpaqueFunctionsPool.h)
- [lib/CliftTransforms/TypeRefinementWithEFA.cpp](lib/CliftTransforms/TypeRefinementWithEFA.cpp)
- [lib/HelperArgumentsAnalysis/CMakeLists.txt](lib/HelperArgumentsAnalysis/CMakeLists.txt)
- [lib/HelperArgumentsAnalysis/FixHelpers.cpp](lib/HelperArgumentsAnalysis/FixHelpers.cpp)
- [lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp](lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp)
- [python/revng/internal/cli/_commands/test_docs/__init__.py](python/revng/internal/cli/_commands/test_docs/__init__.py)
- [python/revng/internal/cli/_commands/test_docs/doctest_runner.py](python/revng/internal/cli/_commands/test_docs/doctest_runner.py)
- [share/doc/revng/developer-manual/qemu-helpers.md](share/doc/revng/developer-manual/qemu-helpers.md)
- [share/doc/revng/references/cli/revng-common.md](share/doc/revng/references/cli/revng-common.md)
- [share/doc/revng/references/cli/revng-merge-llvm.md](share/doc/revng/references/cli/revng-merge-llvm.md)
- [share/doc/revng/references/cli/revng-ptml.md](share/doc/revng/references/cli/revng-ptml.md)
- [share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md](share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md)
- [share/doc/revng/user-manual/tutorial/comments-and-local-variables.md](share/doc/revng/user-manual/tutorial/comments-and-local-variables.md)
- [share/doc/revng/user-manual/tutorial/editing-types-in-c.md](share/doc/revng/user-manual/tutorial/editing-types-in-c.md)
- [share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md](share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md)

</details>



## Purpose and Scope

This page documents the management of variables, CPU state (CSVs), QEMU helper functions, and annotation analyses during binary lifting and lifting-artifact refinement in revng. The `VariableManager` class orchestrates the translation of CPU state registers and temporary values from LibTcg representation to LLVM IR, while helper analysis modules like `FixHelpers.cpp` annotate and adapt QEMU helper functions.

For information about the overall lifting process, see [Code Generation Overview](#4.1). For instruction translation, see [Instruction Translation](#4.3).

Sources: [include/revng/Lift/VariableManager.h:1-200](), [lib/HelperArgumentsAnalysis/FixHelpers.cpp:1-110]()

## Overview

The variable and state management subsystem bridges LibTcg's representation of CPU state (rooted in QEMU's `CPUArchState` struct) and temporary variables with LLVM IR. It handles:

- **CPU State Variables (CSVs)**: Global variables representing CPU registers exposed to the IR.
- **Temporary Variables**: LLVM `alloca` instructions corresponding to LibTcg temporaries scoped to Translation Blocks (TBs) or Extended Basic Blocks (EBBs).
- **QEMU Helpers**: C functions originating from QEMU implementing complex instruction semantics, marked via section attributes like `REVNG_INLINE` and `REVNG_EXCEPTIONAL`.
- **Annotation Analyses**: Passes like `FixHelpers.cpp` that parse helper memory accesses and bind them to CSV metadata offsets.

Sources: [share/doc/revng/developer-manual/qemu-helpers.md:1-68](), [include/revng/Lift/VariableManager.h:41-78]()

## VariableManager Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
        VM["VariableManager<br/>include/revng/Lift/VariableManager.h"]
        CSG["CPUStateGlobals<br/>map<intptr_t, GlobalVariable*>"]
        TBT["TBTemporaries<br/>map<LibTcgTemp*, AllocaInst*>"]
        EBBT["EBBTemporaries<br/>map<LibTcgTemp*, AllocaInst*>"]
        ENV["Env<br/>GlobalVariable*"]
    end
    
    subgraph "External Entities"
        MOD["llvm::Module"]
        BLD["revng::IRBuilder"]
    end
    
    VM --> CSG
    VM --> TBT
    VM --> EBBT
    VM --> ENV
    MOD -.->|"GlobalVariables"| CSG
    BLD -.->|"allocas"| TBT
    BLD -.->|"allocas"| EBBT
```

Title: "VariableManager and Core Containers"

| Component | Type | Purpose |
|-----------|------|---------|
| `CPUStateGlobals` | `std::map<intptr_t, llvm::GlobalVariable*>` | Maps CPU state byte offsets to individual CSV global variables |
| `TBTemporaries` | `std::map<LibTcgTemp*, llvm::AllocaInst*>` | Translation-block scoped temporary variables |
| `EBBTemporaries` | `std::map<LibTcgTemp*, llvm::AllocaInst*>` | Extended basic-block scoped temporary variables |
| `Env` | `llvm::GlobalVariable*` | Runtime base pointer for the architecture CPU state environment |

Sources: [include/revng/Lift/VariableManager.h:45-78](), [lib/Lift/VariableManager.cpp:1-40]()

## CPU State Variables (CSVs) and State Management

CPU State Variables represent distinct fields or sub-registers inside QEMU's `CPUArchState` structure.

```mermaid
graph LR
    subgraph "Code Entity Space"
        OFFSET["intptr_t Offset<br/>include/revng/Lift/VariableManager.h"]
        LOOKUP["VariableManager::getByCPUStateOffsetWithRemainder()"]
        CSV["llvm::GlobalVariable* CSV"]
        LOADSTORE["VariableManager::load() / store()"]
    end
    
    OFFSET --> LOOKUP
    LOOKUP --> CSV
    CSV --> LOADSTORE
```

Title: "CPU State Access Flow"

The `VariableManager` exposes several lookup and manipulation APIs:
- `getByEnvOffset(intptr_t Offset)`: Resolves an offset relative to the LibTcg environment pointer [include/revng/Lift/VariableManager.h:120-122]().
- `getByCPUStateOffsetWithRemainder(intptr_t Offset)`: Locates the specific CSV corresponding to an absolute CPU state offset and computes any structural remainder [lib/HelperArgumentsAnalysis/FixHelpers.cpp:63-65]().
- `loadFromCPUStateOffset(revng::IRBuilder &Builder, unsigned LoadSize, unsigned Offset)`: Generates load sequences with bitmasking and shifting for partial register or unaligned CSV reads [lib/Lift/VariableManager.cpp:253-300]().
- `storeToCPUStateOffset(revng::IRBuilder &Builder, unsigned StoreSize, unsigned Offset, llvm::Value *ToStore)`: Handles partial or full writes into CSV structures via read-modify-write patterns [lib/Lift/VariableManager.cpp:175-251]().

Sources: [include/revng/Lift/VariableManager.h:113-178](), [lib/HelperArgumentsAnalysis/FixHelpers.cpp:60-84]()

## QEMU Helper Handling and Annotations

Helper functions from QEMU implement complex instruction semantics (e.g., floating point operations, division, flag updates). They are compiled into LLVM IR modules and annotated using special section attributes:

- `REVNG_INLINE` (`__attribute__((section("revng_inline")))`): Marks helpers whose bodies are inlined directly into the lifted LLVM IR [share/doc/revng/developer-manual/qemu-helpers.md:59-64]().
- `REVNG_EXCEPTIONAL` (`__attribute__((section("revng_exceptional")))`): Identifies exceptional paths (such as division by zero or invalid page access) that can be pruned or optimized out under standard assumptions [share/doc/revng/developer-manual/qemu-helpers.md:60-66]().

### Helper Annotation Analysis (`fix-helpers`)

```mermaid
graph TB
    subgraph "Code Entity Space"
        FH["FixHelpers.cpp"]
        AF["AccessFixer"]
        VM["VariableManager"]
        ANN["aua::Annotation"]
        META["Function Metadata<br/>revng.csvaccess.offsets.*"]
    end
    
    FH --> AF
    AF --> VM
    AF --> ANN
    FH --> META
    VM -.->|"getByCPUStateOffsetWithRemainder()"| AF
```

Title: "Helper Access Fixing Pipeline"

The `fix-helpers` utility (`lib/HelperArgumentsAnalysis/FixHelpers.cpp`) processes helper IR modules to identify CPU state interactions. `AccessFixer` scans loads and stores to determine access sizes and offsets, mapping them via `VariableManager::getByCPUStateOffsetWithRemainder` and attaching LLVM metadata nodes (`revng.csvaccess.offsets.load` and `revng.csvaccess.offsets.store`) to the helper functions [lib/HelperArgumentsAnalysis/FixHelpers.cpp:50-102]().

Sources: [share/doc/revng/developer-manual/qemu-helpers.md:1-121](), [lib/HelperArgumentsAnalysis/FixHelpers.cpp:42-206]()

## Temporary Variables and Lifetimes

LibTcg temporaries (`LibTcgTemp`) are mapped to LLVM `AllocaInst` elements managed across two scopes:
- **Translation Block (TB)**: Lifespan covers the entire translation block generated by QEMU [include/revng/Lift/VariableManager.h:57-58]().
- **Extended Basic Block (EBB)**: Lifespan is scoped to a single-entry, multiple-exit region falling through conditional branches. Cleared via `closeExtendedBasicBlock()` [include/revng/Lift/VariableManager.h:136-138]().

Sources: [include/revng/Lift/VariableManager.h:54-62](), [lib/Lift/VariableManager.cpp:568-629]()

## CSV Serialization and `set_register`

During finalization (`VariableManager::finalize()`), revng generates a helper dispatcher function named `set_register(uint32_t RegisterID, uint64_t NewValue)` [lib/Lift/VariableManager.cpp:382-390](). 

This function constructs an LLVM `switch` statement containing one case per CSV (for registers with bit-width $\le 64$), permitting external jump handlers and transition blocks to restore or modify arbitrary CPU register states dynamically at runtime [lib/Lift/VariableManager.cpp:376-435]().

Sources: [lib/Lift/VariableManager.cpp:376-435]()

---

# Page: Early Function Analysis and Isolation

# Early Function Analysis and Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)

</details>



## Purpose and Scope

The **Early Function Analysis and Isolation** phase bridges binary lifting and downstream canonicalization by recovering control flow graphs (CFGs), inferring calling conventions (ABIs), extracting isolated function bodies from the monolithic root module, and promoting global CPU State Variables (CSVs) into proper function parameters and local variables. 

This phase is divided into four major stages, each detailed in its respective child page:
1. **CFG Recovery and ABI Detection** ([CFG Recovery and ABI Detection](#5.1)) — Analyzing control flow and collecting function summaries.
2. **Function Isolation** ([Function Isolation](#5.2)) — Extracting functions from the root module using `Isolate` [include/revng/FunctionIsolation/IsolateFunctions.h:21-30]() and re-invoking them [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-57]().
3. **ABI Enforcement** ([ABI Enforcement](#5.3)) — Rewriting function signatures to be ABI-compliant using `EnforceABI` [lib/FunctionIsolation/EnforceABI.cpp:45-97]().
4. **CSV Promotion and Lifting Artifact Removal** ([CSV Promotion and Lifting Artifact Removal](#5.4)) — Promoting global CSVs via `PromoteCSVs` [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]() and cleaning helper calls [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]().

Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]()

---

## Pipeline Architecture and Code Entities

The following diagram illustrates how raw lifted LLVM modules flow through the early function analysis and isolation pipeline, bridging conceptual transformation stages to actual C++ classes and passes in the codebase.

Title: "Early Function Analysis and Isolation Pipeline Architecture"
```mermaid
graph TB
    subgraph NaturalLanguage["System Concepts"]
        CFG["CFG Recovery"]
        ABI["ABI Detection"]
        ISO["Function Isolation"]
        ENF["ABI Enforcement"]
        CSV["CSV Promotion"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CollectCFGPass["revng::pypeline::piperuns::CollectCFG<br/>lib/EarlyFunctionAnalysis/CollectCFG.cpp"]
        DetectABIPass["efa::DetectABI<br/>lib/EarlyFunctionAnalysis/DetectABI.cpp"]
        IsolatePass["revng::pypeline::piperuns::Isolate<br/>include/revng/FunctionIsolation/IsolateFunctions.h"]
        EnforceABIPass["EnforceABI<br/>lib/FunctionIsolation/EnforceABI.cpp"]
        PromoteCSVsPass["PromoteCSVs<br/>lib/FunctionIsolation/PromoteCSVs.cpp"]
    end

    CFG --> CollectCFGPass
    ABI --> DetectABIPass
    ISO --> IsolatePass
    ENF --> EnforceABIPass
    CSV --> PromoteCSVsPass
```
Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/EarlyFunctionAnalysis/DetectABI.cpp:124-183](), [include/revng/FunctionIsolation/IsolateFunctions.h:21-65](), [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]()

---

## CFG Recovery and ABI Detection

The first stage recovers basic blocks, builds control flow graphs for each identified function, analyzes call sites, and tracks register/stack usage. `CollectCFG` uses `efa::CFGAnalyzer` and `efa::FunctionSummaryOracle` to query prototype data and explore function boundaries [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](). Meanwhile, `efa::DetectABI` executes fixed-point analyses to determine callee-saved registers, final stack offsets, and argument passing conventions [lib/EarlyFunctionAnalysis/DetectABI.cpp:160-183]().

For details, see [CFG Recovery and ABI Detection](#5.1).

Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/EarlyFunctionAnalysis/DetectABI.cpp:160-183](), [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:71-108]()

---

## Function Isolation

Once control flow graphs and call boundaries are known, the `Isolate` pass extracts individual functions from the monolithic root LLVM module [include/revng/FunctionIsolation/IsolateFunctions.h:52-73](). Using outlining facilities (`efa::Outliner`), it clones basic blocks into modular function representations (`LLVMFunctionContainer`) and manages function dispatchers for indirect branches [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-57]().

For details, see [Function Isolation](#5.2).

Sources: [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [include/revng/FunctionIsolation/IsolateFunctions.h:21-73](), [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-75]()

---

## ABI Enforcement

Isolated functions initially retain a generic `void()` signature where state interactions occur via global CSV variables. The `EnforceABI` pass reads function prototypes and register usage metadata (`abi::FunctionType::UsedRegisters`) to transform these signatures into proper LLVM function prototypes with explicit arguments and return values [lib/FunctionIsolation/EnforceABI.cpp:45-97](). It inserts prologues and epilogues to marshal registers to and from global variables, and rewrites all call sites accordingly [lib/FunctionIsolation/EnforceABI.cpp:101-169]().

For details, see [ABI Enforcement](#5.3).

Sources: [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## CSV Promotion and Lifting Artifact Removal

The final stage promotes global CPU State Variables (CSVs) into local `alloca` instructions inside each isolated function using monotone framework analyses (`PromoteCSVs`) [lib/FunctionIsolation/PromoteCSVs.cpp:62-86](). It also generates dedicated helper wrappers for helper functions that require CSV access and invokes cleanup passes like `RemoveHelperCallsPass` to strip lifting artifacts and replace helper invocations with opaque register clobbering [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]().

For details, see [CSV Promotion and Lifting Artifact Removal](#5.4).

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:62-86](), [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]()

---

# Page: CFG Recovery and ABI Detection

# CFG Recovery and ABI Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/EarlyFunctionAnalysis/BasicBlock.h](include/revng/EarlyFunctionAnalysis/BasicBlock.h)
- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CallEdge.h](include/revng/EarlyFunctionAnalysis/CallEdge.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/ControlFlowGraph.h](include/revng/EarlyFunctionAnalysis/ControlFlowGraph.h)
- [include/revng/EarlyFunctionAnalysis/FunctionBundle.h](include/revng/EarlyFunctionAnalysis/FunctionBundle.h)
- [include/revng/EarlyFunctionAnalysis/FunctionEdge.h](include/revng/EarlyFunctionAnalysis/FunctionEdge.h)
- [include/revng/EarlyFunctionAnalysis/FunctionEdgeBase.h](include/revng/EarlyFunctionAnalysis/FunctionEdgeBase.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/FunctionCallIdentification/FunctionCallIdentification.h](include/revng/FunctionCallIdentification/FunctionCallIdentification.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [include/revng/Model/CallSitePrototype.h](include/revng/Model/CallSitePrototype.h)
- [include/revng/Support/BlockType.h](include/revng/Support/BlockType.h)
- [include/revng/Yield/CallEdge.h](include/revng/Yield/CallEdge.h)
- [include/revng/Yield/FunctionEdge.h](include/revng/Yield/FunctionEdge.h)
- [include/revng/Yield/FunctionEdgeBase.h](include/revng/Yield/FunctionEdgeBase.h)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/ControlFlowGraph.cpp](lib/EarlyFunctionAnalysis/ControlFlowGraph.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionCallIdentification/FunctionCallIdentification.cpp](lib/FunctionCallIdentification/FunctionCallIdentification.cpp)
- [lib/FunctionCallIdentification/PruneRetSuccessors.cpp](lib/FunctionCallIdentification/PruneRetSuccessors.cpp)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)
- [lib/Yield/ControlFlow/ConvertFromEFA.cpp](lib/Yield/ControlFlow/ConvertFromEFA.cpp)

</details>



## Purpose and Scope

This page documents the early function analysis subsystem in revng, responsible for recovering control-flow graphs (CFGs) from lifted LLVM IR, identifying function boundaries, determining calling conventions (ABIs), managing function summaries, and detecting function calls. These passes bridge the gap between low-level instruction lifting and high-level ABI-compliant function isolation.

Sources: `[lib/EarlyFunctionAnalysis/CollectCFG.cpp:80-93]()`, `[lib/EarlyFunctionAnalysis/DetectABI.cpp:124-157]()`

---

## 1. Function Call Identification and CFG Collection

Before full control-flow recovery, the framework identifies where function calls occur within the monolithic lifted IR module (`root` function). The `FunctionCallIdentification` pass scans basic blocks for call markers and architectural jump terminators.

```mermaid
graph TD
    RootModule[""llvm::Module root""] --> FCI[""FunctionCallIdentification""]
    FCI --> Marker[""FunctionCallMarker""]
    FCI --> Fallthrough[""FallthroughAddresses""]
    CollectCFG[""revng::pypeline::piperuns::CollectCFG""] --> Analyzer[""efa::CFGAnalyzer""]
    CollectCFG --> Oracle[""efa::FunctionSummaryOracle""]
    Analyzer --> CFGOutput[""efa::ControlFlowGraph""]
```
*Figure 1: Function call identification and CFG collection pipeline mapping.*

Sources: `[lib/FunctionCallIdentification/FunctionCallIdentification.cpp:29-57]`, `[lib/EarlyFunctionAnalysis/CollectCFG.cpp:80-122]()`

### Function Call Identification Details
* `FunctionCallIdentification::runOnModule` traverses the `root` function of the module [lib/FunctionCallIdentification/FunctionCallIdentification.cpp:29-32]().
* It creates or retrieves a `FunctionCallMarker` helper function (`FunctionCall`) to track edges [lib/FunctionCallIdentification/FunctionCallIdentification.cpp:42-49]().
* For each basic block, it inspects terminators to detect register writes, PC stores, and stack manipulations that indicate a function call or return [lib/FunctionCallIdentification/FunctionCallIdentification.cpp:60-181]().

### CollectCFG Pipeline Run
* `revng::pypeline::piperuns::CollectCFG` acts as the orchestrator for per-function CFG recovery [lib/EarlyFunctionAnalysis/CollectCFG.cpp:80-93]().
* It initializes an `efa::FunctionSummaryOracle` (`Oracle`) using basic prototype data imported from the module [lib/EarlyFunctionAnalysis/CollectCFG.cpp:88-91]().
* `CollectCFG::runOnFunction` invokes `efa::CFGAnalyzer::analyze` to populate the `efa::ControlFlowGraph` for each function entry address [lib/EarlyFunctionAnalysis/CollectCFG.cpp:95-104]().
* It recursively collects `AlwaysInline` callees to build function bundles via `collectAlwaysInlineFunctions` [lib/EarlyFunctionAnalysis/CollectCFG.cpp:119-193]().

Sources: `[lib/FunctionCallIdentification/FunctionCallIdentification.cpp:29-181]`, `[lib/EarlyFunctionAnalysis/CollectCFG.cpp:80-193]()`

---

## 2. CFG Recovery and Outlining (`CFGAnalyzer` and `Outliner`)

The `efa::CFGAnalyzer` class coordinates control-flow analysis, interface hooks (`precall_hook`, `postcall_hook`, `retcall_hook`), and invocation of the `efa::Outliner` [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp:137-154]().

```mermaid
graph TD
    Analyzer[""efa::CFGAnalyzer""] --> Outline[""efa::Outliner::outline()""]
    Outline --> Map[""efa::OutlinedFunctionsMap""]
    Map --> RecCheck[""banRecursiveFunctions()""]
    Outline --> CalleeInt[""integrateFunctionCallee()""]
    CalleeInt --> SummaryCheck[""getCallSiteInfo()""]
    SummaryCheck --> InlineDecision{{"IsInline?"}}
    InlineDecision -- Yes --> EmitCall[""CallInst to Callee""]
    InlineDecision -- No --> EmitHooks[""Pre/Post Hooks & Clobber Summary""]
```
*Figure 2: Control flow and data structures inside CFG analysis and outlining.*

Sources: `[lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp:137-168]`, `[lib/EarlyFunctionAnalysis/Outliner.cpp:34-172]()`

### Key Responsibilities of `CFGAnalyzer` and `Outliner`
* **`CFGAnalyzer` Constructor**: Initializes hooks and streams for alias analysis (`AAWriterPath`) and indirect branch summaries (`IndirectBranchInfoSummaryPath`) [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp:137-154]().
* **`OutlinedFunctionsMap`**: Manages a mapping from entry `MetaAddress` to unique LLVM `Function` pointers, and detects recursive cycles to ban unsafe inlining [lib/EarlyFunctionAnalysis/OutlinedFunctionsMap:34-77]() via `scc_begin` / `scc_end` [lib/EarlyFunctionAnalysis/OutlinedFunctionsMap:112-126]().
* **`Outliner::integrateFunctionCallee`**: Determines whether a callee should be directly inlined or replaced with ABI boundary hooks and clobbered register summaries [lib/EarlyFunctionAnalysis/Outliner.cpp:128-200]().

Sources: `[lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp:137-168]`, `[lib/EarlyFunctionAnalysis/Outliner.cpp:34-126]`, `[lib/EarlyFunctionAnalysis/Outliner.cpp:128-200]()`

---

## 3. Function Summaries (`FunctionSummaryOracle`)

The `efa::FunctionSummaryOracle` class acts as the central repository for metadata, prototypes, clobbered registers, final stack offsets, and argument/return register configurations for local and dynamic functions [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:71-108]().

```mermaid
graph TD
    Oracle[""efa::FunctionSummaryOracle""] --> GetCallSite[""getCallSite()""]
    GetCallSite --> Exact[""getExactCallSite()""]
    GetCallSite --> Dyn[""getDynamicFunction()""]
    GetCallSite --> Local[""getLocalFunction()""]
    GetCallSite --> Def[""getDefault()""]
    Def --> Importer[""efa::PrototypeImporter::prototype()""]
    Importer --> Layout[""abi::FunctionType::Layout""]
```
*Figure 3: Summary lookup and prototype import flow in `FunctionSummaryOracle`.*

Sources: `[lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:17-87]`, `[lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:149-185]()`

### Summary Oracle Mechanics
* **`PrototypeImporter::prototype`**: Combines function attributes and `model::TypeDefinition` prototypes to construct an `efa::FunctionSummary`, subtracting callee-saved registers from clobbered register sets [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:17-34]().
* **`FunctionSummaryOracle::getCallSite`**: Resolves call site summaries by checking exact recorded call sites, dynamic function symbols, local function addresses, or falling back to default binary prototypes [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:71-87]().
* **Registration**: Supports registering local functions (`registerLocalFunction`) and dynamic functions (`registerDynamicFunction`) with monotonic combination of summary constraints [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:89-147]().

Sources: `[lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:17-87]`, `[lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:89-147]()`

---

## 4. ABI Detection (`DetectABI`)

The `efa::DetectABI` class executes a fixed-point analysis pass over the module to determine function ABI conformance, argument registers, return values, stack layouts, and whether functions are `noreturn` [lib/EarlyFunctionAnalysis/DetectABI.cpp:124-183]().

Sources: `[lib/EarlyFunctionAnalysis/DetectABI.cpp:124-183]()`

### Analysis Stages in `DetectABI`
1. **`computeApproximateCallGraph`**: Constructs an initial call graph approximation across the LLVM module [lib/EarlyFunctionAnalysis/DetectABI.cpp:162-163]().
2. **`preliminaryFunctionAnalysis`**: Evaluates whether functions are `noreturn`, lists callee-saved registers, computes final stack offsets (`ElectedFSO`), and identifies return-target indirect jumps [lib/EarlyFunctionAnalysis/DetectABI.cpp:173-174]().
3. **`analyzeABI`**: Executes a fixed-point iteration over all recovered functions to propagate register usage and stack state constraints [lib/EarlyFunctionAnalysis/DetectABI.cpp:176-178]().
4. **`applyABIDeductions`**: Refines intermediate summary results using architecture-specific ABI definition rules [lib/EarlyFunctionAnalysis/DetectABI.cpp:180-182]().

Sources: `[lib/EarlyFunctionAnalysis/DetectABI.cpp:160-183]()`

---

# Page: Function Isolation

# Function Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InlineAlwaysInlineFunctions.h](include/revng/FunctionIsolation/InlineAlwaysInlineFunctions.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionIsolation/CMakeLists.txt](lib/FunctionIsolation/CMakeLists.txt)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InlineAlwaysInlineFunctions.cpp](lib/FunctionIsolation/InlineAlwaysInlineFunctions.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)

</details>



## Purpose and Scope

Function Isolation is the transformation that extracts individual functions from the monolithic root module produced by binary lifting. After lifting, all translated machine code resides in a single LLVM function called `root`, which contains the entire program as a continuous sequence of basic blocks. The `IsolateFunctions` pass identifies function boundaries, extracts each function's basic blocks, and places them into separate LLVM function modules.

This page documents the isolation process, the classes involved, and how function boundaries are identified and extracted. For information about enforcing ABI conventions on isolated functions, see [ABI Enforcement](#5.3). For information about promoting CPU state variables after isolation, see [CSV Promotion and Lifting Artifact Removal](#5.4).

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:1-792` [lib/FunctionIsolation/IsolateFunctions.cpp:1-791]()

## Input and Output

### Transformation Overview

```mermaid
graph LR
    subgraph Input["LLVMRootContainer"]
        ROOT["llvm::Function root<br/>(lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:52)"]
        BB1["llvm::BasicBlock BB 0x1000"]
        BB2["llvm::BasicBlock BB 0x1050"]
        ROOT --> BB1
        ROOT --> BB2
    end
    
    subgraph Process["Isolate Pass"]
        IP["revng::pypeline::piperuns::Isolate<br/>(include/revng/FunctionIsolation/IsolateFunctions.h:21)"]
    end
    
    subgraph Output["LLVMFunctionContainer"]
        F1["llvm::Function Function@0x1000<br/>(lib/FunctionIsolation/IsolateFunctions.cpp:550)"]
    end
    
    Input --> Process
    Process --> Output
```
**Diagram: Function Isolation Transformation Mapping**

The pass converts:
- **Input**: `LLVMRootContainer` containing a single `root` function with all basic blocks [lib/FunctionIsolation/IsolateFunctions.h:54]()
- **Output**: `LLVMFunctionContainer` with individual LLVM modules, each containing one isolated function [lib/FunctionIsolation/IsolateFunctions.h:62]()

Each isolated function:
- Has `FunctionTags::Isolated` tag applied [lib/FunctionIsolation/IsolateFunctions.cpp:238]()
- Contains metadata with entry address in `FunctionEntryMDName` [lib/FunctionIsolation/IsolateFunctions.cpp:239]()
- Has function type `void()` initially [lib/FunctionIsolation/IsolateFunctions.cpp:225]()
- Named using `model::CNameBuilder` [lib/FunctionIsolation/IsolateFunctions.cpp:230]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:75-142` [lib/FunctionIsolation/IsolateFunctions.cpp:75-142](), `lib/FunctionIsolation/IsolateFunctions.cpp:544-575` [lib/FunctionIsolation/IsolateFunctions.cpp:544-575]()

## Core Implementation Classes

```mermaid
graph TB
    PIPE["revng::pypeline::piperuns::Isolate<br/>(include/revng/FunctionIsolation/IsolateFunctions.h:21)"]
    CH["CallIsolatedFunction<br/>(lib/FunctionIsolation/IsolateFunctions.cpp:198)"]
    ORACLE["efa::FunctionSummaryOracle<br/>(include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)"]
    OUTLINER["efa::Outliner<br/>(include/revng/EarlyFunctionAnalysis/Outliner.h)"]
    
    PIPE -->|"creates"| CH
    PIPE -->|"uses"| OUTLINER
    OUTLINER -->|"queries"| ORACLE
    CH -->|"implements efa::CallHandler"| OUTLINER
```
**Diagram: Core Classes in Function Isolation**

### IsolateFunctionsImpl

The main implementation class that orchestrates the isolation process, embedded within the `Isolate` pipeline run structure. Defined at `lib/FunctionIsolation/IsolateFunctions.cpp:193-286` [lib/FunctionIsolation/IsolateFunctions.cpp:193-286]().

**Key members:**
- `RootFunction`: Pointer to the `root` function containing all code [lib/FunctionIsolation/IsolateFunctions.cpp:193-286]()
- `IsolatedFunctionsMap`: Maps `MetaAddress` to created LLVM functions [lib/FunctionIsolation/IsolateFunctions.cpp:47-47]()
- `DynamicFunctionsMap`: Maps symbol names to dynamic function stubs [lib/FunctionIsolation/IsolateFunctions.cpp:48-48]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:193-286` [lib/FunctionIsolation/IsolateFunctions.cpp:193-286]()

### CallIsolatedFunction

Implementation of `efa::CallHandler` that generates calls to isolated functions during the outlining process. Defined at `lib/FunctionIsolation/IsolateFunctions.cpp:198-215` [lib/FunctionIsolation/IsolateFunctions.cpp:198-215]().

**Handler methods:**
- `handleCall()`: Generates calls to local or dynamic functions [lib/FunctionIsolation/IsolateFunctions.cpp:209-215]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:198-215` [lib/FunctionIsolation/IsolateFunctions.cpp:198-215]()

## Isolation Process

### Step-by-Step Process

1. **Retrieve Control Flow Graph** [lib/FunctionIsolation/IsolateFunctions.cpp:547]()
   - Obtains `efa::ControlFlowGraph` for the function's entry address [lib/FunctionIsolation/IsolateFunctions.cpp:547]()
2. **Create Function Prototype** [lib/FunctionIsolation/IsolateFunctions.cpp:550]()
   - Calls `getLocalFunction()` to create or retrieve LLVM function [lib/FunctionIsolation/IsolateFunctions.cpp:550]()
3. **Outline Function Body** [lib/FunctionIsolation/IsolateFunctions.cpp:559-561]()
   - Uses `efa::Outliner` with `CallIsolatedFunction` handler [lib/FunctionIsolation/IsolateFunctions.cpp:559-561]()
4. **Handle Unexpected PC** [lib/FunctionIsolation/IsolateFunctions.cpp:563]()
   - Processes `UnexpectedPCCloned` block if present [lib/FunctionIsolation/IsolateFunctions.cpp:563]()
5. **Handle Indirect Branches** [lib/FunctionIsolation/IsolateFunctions.cpp:565]()
   - Processes `AnyPCCloned` block (indirect jump dispatcher) [lib/FunctionIsolation/IsolateFunctions.cpp:565]()
6. **Transfer Blocks** [lib/FunctionIsolation/IsolateFunctions.cpp:572]()
   - Moves all blocks from outlined function into target function [lib/FunctionIsolation/IsolateFunctions.cpp:572]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:544-575` [lib/FunctionIsolation/IsolateFunctions.cpp:544-575](), `lib/FunctionIsolation/IsolateFunctions.cpp:591-678` [lib/FunctionIsolation/IsolateFunctions.cpp:591-678]()

## Dynamic Functions and Dispatcher

### Dynamic Function Creation

During the prologue phase, stubs are created for imported dynamic functions (e.g., `libc` functions) [lib/FunctionIsolation/IsolateFunctions.cpp:502-541](). For each `model::DynamicFunction`:
1. Creates function with `void()` type [lib/FunctionIsolation/IsolateFunctions.cpp:502-541]()
2. Names it `dynamic_<name>` [lib/FunctionIsolation/IsolateFunctions.cpp:513-515]()
3. Tags with `FunctionTags::DynamicFunction` [lib/FunctionIsolation/IsolateFunctions.cpp:516]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:502-541` [lib/FunctionIsolation/IsolateFunctions.cpp:502-541]()

### Function Dispatcher

A special function `function_dispatcher` is created as a placeholder for indirect calls where the target cannot be statically determined [lib/FunctionIsolation/IsolateFunctions.cpp:493-499]().

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:243-247` [lib/FunctionIsolation/IsolateFunctions.cpp:243-247](), `lib/FunctionIsolation/IsolateFunctions.cpp:493-499` [lib/FunctionIsolation/IsolateFunctions.cpp:493-499]()

## Pipeline Integration

### IsolatePipe

The `Isolate` struct integrates function isolation into the pipeline system [lib/FunctionIsolation/IsolateFunctions.h:21-65]().

Pipeline execution steps:
1. Clones `RootContainer` into `OutputContainer` [lib/FunctionIsolation/IsolateFunctions.cpp:75-142]()
2. Runs `IsolateFunctions` pass via legacy pass manager [lib/FunctionIsolation/IsolateFunctions.cpp:75-142]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:75-144` [lib/FunctionIsolation/IsolateFunctions.cpp:75-144](), `include/revng/FunctionIsolation/IsolateFunctions.h:21-65` [include/revng/FunctionIsolation/IsolateFunctions.h:21-65]()

## Module Splitting

After isolation completes, the destructor of `revng::pypeline::piperuns::Isolate` splits isolated functions into individual modules [lib/FunctionIsolation/IsolateFunctions.cpp:758-780]().

Splitting process:
1. Clones the root module containing all isolated functions [lib/FunctionIsolation/IsolateFunctions.cpp:761]()
2. Identifies external functions [lib/FunctionIsolation/IsolateFunctions.cpp:762-768]()
3. Uses `cloneFiltered()` to create individual module outputs [lib/FunctionIsolation/IsolateFunctions.cpp:778]()

Sources: `lib/FunctionIsolation/IsolateFunctions.cpp:758-780` [lib/FunctionIsolation/IsolateFunctions.cpp:758-780]()

---

# Page: ABI Enforcement

# ABI Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/FunctionType/Conversion.h](include/revng/ABI/FunctionType/Conversion.h)
- [include/revng/ABI/FunctionType/Layout.h](include/revng/ABI/FunctionType/Layout.h)
- [include/revng/ABI/FunctionType/Support.h](include/revng/ABI/FunctionType/Support.h)
- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [include/revng/Support/AlignmentHelpers.h](include/revng/Support/AlignmentHelpers.h)
- [lib/ABI/FunctionType/Conversion.cpp](lib/ABI/FunctionType/Conversion.cpp)
- [lib/ABI/FunctionType/Layout.cpp](lib/ABI/FunctionType/Layout.cpp)
- [lib/ABI/FunctionType/ValueDistributor.cpp](lib/ABI/FunctionType/ValueDistributor.cpp)
- [lib/ABI/FunctionType/ValueDistributor.h](lib/ABI/FunctionType/ValueDistributor.h)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)
- [lib/Model/TypeDefinition.cpp](lib/Model/TypeDefinition.cpp)
- [share/doc/revng/references/abi-definition.md](share/doc/revng/references/abi-definition.md)
- [tests/abi/tools/check-compatibility-with-abi/Verify.cpp](tests/abi/tools/check-compatibility-with-abi/Verify.cpp)

</details>



## Purpose and Scope

The ABI Enforcement pass transforms isolated function signatures and call sites to conform to Application Binary Interface (ABI) conventions. After functions have been extracted from the root module ([CFG Recovery and ABI Detection](#5.1)), their signatures consist of no arguments and void returns, with all state manipulation occurring through global CPU State Variables (CSVs). The `EnforceABI` pass rebuilds these functions with proper argument and return value signatures based on register usage analysis, enabling decompilation to generate C-like function prototypes.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:1-100]()

---

## Key Concepts

### CPU State Variables (CSVs)
Global variables representing CPU registers. After isolation, functions read from and write to CSVs to access register state. The ABI enforcement pass transforms this implicit state access into explicit function parameters and return values.

### Used Registers
The `abi::FunctionType::UsedRegisters` type represents which registers are used for function arguments and return values according to the target architecture's ABI:

```cpp
struct UsedRegisters {
  std::vector<model::Register::Values> Arguments;
  std::vector<model::Register::Values> ReturnValues;
};
```

This information is computed from the model prototype using `abi::FunctionType::usedRegisters()`.

### Function Signatures
Functions undergo signature transformation:
- **Before**: `void function_0x1000()` - no arguments, no return value
- **After**: `struct {i64, i32} function_0x1000(i64, i64, i32)` - typed arguments and return values

Sources: [lib/FunctionIsolation/EnforceABI.cpp:45-121]()

---

## Architecture Overview

### EnforceABI Pass Structure

```mermaid
graph TB
    Input["IsolatedFunctions"]
    EA["EnforceABI"]
    Output["ABIEnforcedFunctions"]
    
    subgraph "PassExecutionFlow"
        Prologue["EnforceABI::run() Prologue"]
        RunOnFunc["EnforceABI::recreateFunction()"]
        Epilogue["EnforceABI::run() Epilogue"]
    end
    
    subgraph "SupportingComponents"
        SI["StructInitializers"]
        CFGCache["ControlFlowGraphCache"]
        Model["model::Binary"]
    end
    
    Input --> EA
    EA --> Prologue
    Prologue --> RunOnFunc
    RunOnFunc --> Epilogue
    Epilogue --> Output
    
    SI -.-> RunOnFunc
    CFGCache -.-> RunOnFunc
    Model -.-> Prologue
    Model -.-> RunOnFunc
```

**Pass Execution Flow**: The pass operates in three stages — prologue sets up infrastructure, `run()` transforms each function, and epilogue cleans up.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## Function Signature Transformation

### Signature Recreation Process

The `recreateFunction()` method transforms function signatures by analyzing register usage from the model prototype:

```mermaid
graph LR
    subgraph "InputSpace"
        OldFunc["llvm::Function OldFunction"]
        Proto["model::RawFunctionDefinition"]
    end
    
    subgraph "AnalysisSpace"
        UsedRegs["abi::FunctionType::usedRegisters()"]
    end
    
    subgraph "TypeSpace"
        GetTypes["getLLVMReturnTypeAndArguments()"]
        ArgTypes["ArgumentsTypes"]
        RetType["ReturnType"]
    end
    
    subgraph "OutputSpace"
        NewFunc["llvm::Function NewFunction"]
    end
    
    OldFunc --> UsedRegs
    Proto --> UsedRegs
    UsedRegs --> GetTypes
    GetTypes --> ArgTypes
    GetTypes --> RetType
    ArgTypes --> NewFunc
    RetType --> NewFunc
```

**Signature Transformation Flow**: The transformation maps register usage to typed LLVM function signatures.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:171-240]()

### Type Mapping

The `getLLVMReturnTypeAndArguments()` function converts register sets to LLVM types:

| Register | Size | LLVM Type |
|----------|------|-----------|
| `rax`, `rdi`, `rsi` | 64 bits | `i64` |
| `eax`, `edi`, `esi` | 32 bits | `i32` |
| `ax`, `di`, `si` | 16 bits | `i16` |
| `al`, `dil`, `sil` | 8 bits | `i8` |

Return types follow these rules:
- **Zero registers**: `void`
- **One register**: Single LLVM type (e.g., `i64`)
- **Multiple registers**: Packed struct (e.g., `struct {i64, i32}`)

Sources: [lib/FunctionIsolation/EnforceABI.cpp:171-189]()

---

## Function Prologue and Epilogue Code

### Prologue: Argument Deserialization

The `createPrologue()` method generates code to deserialize function arguments from parameters to CSVs:

```mermaid
graph TB
    subgraph "EntrySpace"
        Entry["BasicBlock entry"]
    end
    
    subgraph "PrologueSpace"
        StoreBuilder["revng::IRBuilder StoreBuilder"]
        Store1["store %arg0, @csv_rdi"]
        Store2["store %arg1, @csv_rsi"]
    end
    
    subgraph "BodySpace"
        Body["Function Body"]
    end
    
    subgraph "ReturnSpace"
        LoadCSVs["Load return value CSVs"]
        PackStruct["StructInitializers::createReturn()"]
        Return["ret struct"]
    end
    
    Entry --> StoreBuilder
    StoreBuilder --> Store1
    Store1 --> Store2
    Store2 --> Body
    Body --> LoadCSVs
    LoadCSVs --> PackStruct
    PackStruct --> Return
```

**Prologue and Epilogue Injection**: Arguments are stored to CSVs at entry, return values are loaded from CSVs and packed before return.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:88-97]()

---

## Call Site Transformation

### Call Site Analysis

The `handleRegularFunctionCall()` method transforms call instructions to match new ABI-compliant signatures:

```mermaid
graph TB
    subgraph "AnalysisSpace"
        Call["llvm::CallInst Call"]
        FindBlock["CFGMap lookup"]
        CallSite["efa::CallEdge"]
    end
    
    subgraph "ResolutionSpace"
        IsDynamic{"DynamicFunction?"}
        IsDirect{"Direct call?"}
        GetDynamic["OldToNew.at(Callee)"]
        GetLocal["EnforceABI::getOrCreateNewFunction()"]
        UseDispatcher["FunctionDispatcher"]
    end
    
    subgraph "GenerationSpace"
        GenCall["EnforceABI::generateCall()"]
        SetPC["ProgramCounterHandler::setPC()"]
    end
    
    Call --> FindBlock
    FindBlock --> CallSite
    CallSite --> IsDynamic
    IsDynamic -->|Yes| GetDynamic
    IsDynamic -->|No| IsDirect
    IsDirect -->|Yes| GetLocal
    IsDirect -->|No| UseDispatcher
    GetDynamic --> GenCall
    GetLocal --> GenCall
    UseDispatcher --> GenCall
    GenCall --> SetPC
```

**Call Site Transformation Process**: Each call is analyzed, the callee is resolved, and a new ABI-compliant call is generated.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:91-96]()

---

## Indirect Call Handling

### Function Dispatcher

For indirect calls where the target is not statically known, `EnforceABI` uses a function dispatcher mechanism:

```mermaid
graph TB
    subgraph "IndirectCall"
        IndirectCall["CallInst indirect"]
        CheckDispatcher{"Callee == FunctionDispatcher?"}
    end
    
    subgraph "DispatcherInfrastructure"
        LoadPC["ProgramCounterHandler::loadJumpablePC()"]
        CreateType["Create FunctionType"]
        IntToPtr["llvm::IRBuilder::CreateIntToPtr"]
    end
    
    subgraph "GeneratedCall"
        FuncPtr["FunctionCallee"]
        IndirectInvoke["call struct %funcptr"]
    end
    
    IndirectCall --> CheckDispatcher
    CheckDispatcher -->|Yes| LoadPC
    LoadPC --> CreateType
    CreateType --> IntToPtr
    IntToPtr --> FuncPtr
    FuncPtr --> IndirectInvoke
    CheckDispatcher -->|No| DirectCall["EnforceABI::getOrCreateNewFunction()"]
```

**Indirect Call Mechanism**: The function dispatcher is replaced with a computed function pointer cast to the appropriate ABI-compliant signature.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## Dynamic Functions

### Dynamic Function Handling

Dynamic functions (imported from shared libraries) are recreated during the prologue phase by iterating over `Binary.ImportedDynamicFunctions()` and applying `recreateFunction()` with appropriate prototypes.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:110-131]()

---

## StructInitializers Helper

### Multi-Value Return Support

The `StructInitializers` class provides infrastructure for functions returning multiple values via `OpaqueFunctionsPool`.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:61-74]()

---

## Pass Execution Flow

### Three-Stage Execution

The `EnforceABI::run()` method proceeds through prologue (setup of dynamic functions and dispatcher), per-function transformation (`getOrCreateNewFunction`, call site processing), and epilogue (removal of old functions, DCE, and module verification).

Sources: [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## Key Classes and Methods

### EnforceABI Class Members

| Member | Type | Purpose |
|--------|------|---------|
| `Binary` | `const model::Binary &` | Access to model data and prototypes |
| `M` | `llvm::Module &` | Target LLVM module |
| `OldToNew` | `std::map<Function *, Function *>` | Maps old to recreated functions |
| `OldFunctions` | `std::vector<Function *>` | Functions to delete in epilogue |
| `FunctionDispatcher` | `Function *` | Handles indirect calls |
| `Initializers` | `StructInitializers` | Multi-value return helper |

Sources: [lib/FunctionIsolation/EnforceABI.cpp:45-75]()

### Principal Methods

| Method | Purpose |
|--------|---------|
| `run()` | Main driver executing prologue, function transformation, and epilogue |
| `getOrCreateNewFunction()` | Get cached or create new ABI-compliant function |
| `recreateFunction()` | Build new function with ABI signature |
| `createPrologue()` | Generate argument store and return load code |
| `handleRegularFunctionCall()` | Transform a single call site |
| `generateCall()` | Construct ABI-compliant call instruction |

Sources: [lib/FunctionIsolation/EnforceABI.cpp:78-97]()

---

## CSV Access Patterns

### Before and After Transformation

**Before EnforceABI** (Isolated function):
```llvm
define void @function_0x1000() {
entry:
  %rdi_val = load i64, i64* @csv_rdi
  ret void
}
```

**After EnforceABI** (ABI-enforced function):
```llvm
define i64 @function_0x1000(i64 %arg0) {
entry:
  store i64 %arg0, i64* @csv_rdi
  %rdi_val = load i64, i64* @csv_rdi
  ret i64 %rdi_val
}
```

Sources: [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## Metadata Preservation

The pass preserves call instruction metadata and prototype string metadata on transformed functions and call sites.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:127-128]()

---

## Analysis Dependencies

`EnforceABI` requires `GeneratedCodeBasicInfoWrapperPass` and `ControlFlowGraphCachePass` analysis usages.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:45-97]()

---

## Relationship to Other Passes

- **Upstream**: Requires isolated functions from `IsolateFunctions` pass.
- **Downstream**: Enables `PromoteCSVs` and downstream type/stack analyses.

Sources: [lib/FunctionIsolation/EnforceABI.cpp:29-30]()

---

# Page: CSV Promotion and Lifting Artifact Removal

# CSV Promotion and Lifting Artifact Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/BasicAnalyses/RemoveHelperCalls.h](include/revng/BasicAnalyses/RemoveHelperCalls.h)
- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/EarlyFunctionAnalysis/SegregateDirectStackAccesses.h](include/revng/EarlyFunctionAnalysis/SegregateDirectStackAccesses.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [include/revng/RemoveLiftingArtifacts/PromoteInitCSVToUndef.h](include/revng/RemoveLiftingArtifacts/PromoteInitCSVToUndef.h)
- [lib/BasicAnalyses/CMakeLists.txt](lib/BasicAnalyses/CMakeLists.txt)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)
- [lib/RemoveLiftingArtifacts/CMakeLists.txt](lib/RemoveLiftingArtifacts/CMakeLists.txt)
- [lib/RemoveLiftingArtifacts/PromoteInitCSVToUndef.cpp](lib/RemoveLiftingArtifacts/PromoteInitCSVToUndef.cpp)
- [lib/RemoveLiftingArtifacts/RemoveLiftingArtifacts.cpp](lib/RemoveLiftingArtifacts/RemoveLiftingArtifacts.cpp)

</details>



## Purpose and Scope

This page documents the pipeline stages responsible for promoting global CPU State Variables (CSVs) into function-local variables, removing helper calls, and cleaning up lifting artifacts. Specifically, it covers the `PromoteCSVs` pass, helper wrapper generation, the `RemoveHelperCalls` pass, and the `RemoveLiftingArtifacts` pass. These transformations operate on functions after ABI enforcement to prepare the LLVM IR for canonicalization and decompilation.

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:1-147](), [lib/BasicAnalyses/RemoveHelperCalls.cpp:1-50](), [lib/RemoveLiftingArtifacts/RemoveLiftingArtifacts.cpp:1-167]()

---

## CSV Concept and Representation

### What are CSVs?

CPU State Variables (CSVs) are LLVM `GlobalVariable` objects representing the architectural state of the CPU during execution. Each CSV corresponds to a physical register (e.g., `rax`, `rsp`, `eflags` on x86-64). During lifting and early analysis, these globals enable uniform access across blocks, but they hinder downstream analyses like local variable recovery and type inference.

Diagram: CSV Promotion Architecture Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        GlobalRegisters["Global CPU State Variables"]
        LocalPromoted["Local Function Allocas"]
        HelperWrap["Explicit Helper Wrappers"]
    end

    subgraph "Code Entity Space"
        GlobalVar["GlobalVariable (CSV)"]
        AllocaInst["AllocaInst (local)"]
        PromoteClass["PromoteCSVs::promoteCSVs"]
        CreateWrap["PromoteCSVs::createWrapper"]
    end

    GlobalRegisters --> GlobalVar
    LocalPromoted --> AllocaInst
    HelperWrap --> CreateWrap
    GlobalVar -.managed by.- PromoteClass
```

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:31-74](), [lib/FunctionIsolation/PromoteCSVs.cpp:310-391]()

---

## Main Components of `PromoteCSVs`

### Pass Orchestration

The `PromoteCSVs` pass transforms global CSV usages into function-local `alloca` allocations and replaces direct helper calls with wrapped versions that accept CSVs as explicit arguments and return values.

Diagram: PromoteCSVs Workflow

```mermaid
graph LR
    InputFunction["llvm::Function (ABI Enforced)"] --> CollectCSVs["Record CSVs & Initializers"]
    CollectCSVs --> WrapCalls["PromoteCSVs::wrapCallsToHelpers"]
    WrapCalls --> Promote["PromoteCSVs::promoteCSVs"]
    Promote --> OutputFunction["llvm::Function (CSVs Promoted)"]
```

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:115-147]()

### Wrapper Creation

When helper functions access global CSVs directly, `PromoteCSVs` creates wrapper functions (`createWrapper`) that take read CSVs as input parameters and output written CSVs via pointer parameters.

| Field / Concept | Type / Implementation | Purpose |
|-----------------|----------------------|---------|
| `WrapperKey` | Struct (`Helper`, `Read`, `Written`) | Unique cache key for helper wrappers based on accessed CSVs |
| `CSVInitializers` | `OpaqueFunctionsPool<StringRef>` | Generates or fetches opaque initializer functions for CSVs |
| `CSVsUsageMap` | Map structure | Tracks CSV read/set usage per function and call site |

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:31-60](), [lib/FunctionIsolation/PromoteCSVs.cpp:150-244]()

---

## CSV Usage Analysis

The analysis pass computes which CSVs are read and written across functions using a monotone framework over a call graph structure.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CallGraphAnalysis["Call Graph CSV Usage Propagation"]
    end

    subgraph "Code Entity Space"
        GraphType["GenericCallGraph"]
        NodeData["FunctionNodeData"]
        Lattice["UsedRegistersMFI"]
    end

    CallGraphAnalysis --> GraphType
    GraphType --> NodeData
    NodeData --> Lattice
```

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:393-454]()

---

## `RemoveHelperCalls` Pass

The `RemoveHelperCalls` pass identifies and eliminates helper function calls that are no longer needed after lifting and early analysis, such as register status markers or internal synchronization hooks introduced during lifting.

Sources: [lib/BasicAnalyses/RemoveHelperCalls.cpp:1-73]()

---

## `RemoveLiftingArtifacts` Pass

The `RemoveLiftingArtifacts` pass cleans up LLVM IR by removing lifting-specific intrinsics, debugging markers, and global variables that are irrelevant to decompilation output.

### Key Cleaning Phases

1. **`removeCallsToArtifacts`**: Erases calls to `newpc`, `set_PlainMetaAddress`, functions tagged with `FunctionTags::Exceptional`, and LLVM debug intrinsics (`DbgInfoIntrinsic`).
2. **`removeStoresToCPULoopExiting`**: Locates the `cpu_loop_exiting` global variable, removes all stores to it within translated functions, and replaces all load uses with `false` constants (`Constant::getNullValue`).
3. **`makeEnvNull`**: Finds all loads from the `env` global variable within the target function and replaces them with null pointer constants.
4. **Non-Isolated Function Handling**: Deletes bodies of non-isolated functions (`deleteOnlyBody`) and marks them with `OptimizeNone` and `NoInline` attributes.

Sources: [lib/RemoveLiftingArtifacts/RemoveLiftingArtifacts.cpp:18-166]()

---

## Pipeline Integration

Both CSV promotion and lifting artifact removal are executed as sequential passes within the pypeline orchestration framework, bridging raw lifted modules into clean, isolated function representations ready for IR canonicalization.

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:595-632](), [lib/RemoveLiftingArtifacts/RemoveLiftingArtifacts.cpp:132-167]()

---

# Page: IR Canonicalization

# IR Canonicalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/DefaultFunctionPrototype.h](include/revng/ABI/DefaultFunctionPrototype.h)
- [include/revng/ABI/ModelHelpers.h](include/revng/ABI/ModelHelpers.h)
- [include/revng/LocalVariables/LocalVariableBuilder.h](include/revng/LocalVariables/LocalVariableBuilder.h)
- [include/revng/LocalVariables/LocalVariableHelpers.h](include/revng/LocalVariables/LocalVariableHelpers.h)
- [include/revng/LocalVariables/Statements.h](include/revng/LocalVariables/Statements.h)
- [include/revng/Model/FunctionTags.h](include/revng/Model/FunctionTags.h)
- [lib/ABI/DefaultFunctionPrototype.cpp](lib/ABI/DefaultFunctionPrototype.cpp)
- [lib/ABI/ModelHelpers.cpp](lib/ABI/ModelHelpers.cpp)
- [lib/Canonicalize/SwitchToStatements.cpp](lib/Canonicalize/SwitchToStatements.cpp)
- [lib/LocalVariables/CMakeLists.txt](lib/LocalVariables/CMakeLists.txt)
- [lib/LocalVariables/LocalVariableBuilder.cpp](lib/LocalVariables/LocalVariableBuilder.cpp)
- [lib/LocalVariables/Statements.cpp](lib/LocalVariables/Statements.cpp)
- [lib/Model/FunctionTags.cpp](lib/Model/FunctionTags.cpp)

</details>



IR Canonicalization is the process of transforming LLVM IR from a function-level, low-level representation into a canonical, decompilation-friendly form. This stage bridges the gap between ABI-compliant LLVM functions and the high-level C-like constructs needed for final code generation and emission. The canonicalization subsystem handles local variable allocation, stack organization, model-aware annotations, scalar analyses, and control flow restructuring.

As a parent page, this document provides a high-level overview of the canonicalization phases. For deep technical details, see the respective child pages linked below.

## Canonicalization Pipeline Overview

The IR Canonicalization pipeline transforms LLVM IR through multiple interconnected phases:

```mermaid
graph TB
    subgraph "Input"
        FUNCS["Function IR
        CSVs promoted
        ABI-compliant"]
    end
    
    subgraph "Stack Management"
        STACK["Stack Management
        Child 6.2"]
    end
    
    subgraph "Model Integration"
        MODEL["Model-Aware Ops & Tags
        Child 6.3"]
    end
    
    subgraph "Scalar & Types"
        TYPES["Type Shrinking & Analyses
        Child 6.4"]
    end
    
    subgraph "Statement Form & Vars"
        VARS["Local Variables & Statements
        Child 6.1"]
    end
    
    subgraph "Control Flow"
        CFG["Control Flow Restructuring
        Child 6.5"]
    end
    
    subgraph "Output"
        CANON["Canonical IR
        Ready for Clift"]
    end
    
    FUNCS --> STACK
    STACK --> MODEL
    MODEL --> TYPES
    TYPES --> VARS
    VARS --> CFG
    CFG --> CANON
```

**Purpose**: This pipeline systematically strips away lifting artifacts, promotes stack accesses, integrates binary model types, optimizes scalar expressions, and structures control flow into lexical scopes suitable for the Clift MLIR dialect and the C backend.

Sources: [lib/Canonicalize/SwitchToStatements.cpp:53-56](), [lib/Model/FunctionTags.cpp:118-125]()

---

## 6.1 Local Variables and Statement Form

The local variables and statement form phase prepares the IR for C-like code generation by eliminating SSA constructs, converting explicit loads and stores into assignments and copies, and organizing allocations via helper utilities such as `LocalVariableBuilder`.

For complete details, see [Local Variables and Statement Form](#6.1).

Sources: [include/revng/LocalVariables/LocalVariableBuilder.h:58-173](), [lib/LocalVariables/LocalVariableBuilder.cpp:50-107]()

---

## 6.2 Stack Management

Stack management canonicalizes stack pointer handling by promoting global stack pointer variables into function-local allocas, detecting stack frame sizes, and segregating stack memory accesses into distinct regions (stack frame, incoming arguments, and outgoing call arguments).

For complete details, see [Stack Management](#6.2).

Sources: [include/revng/LocalVariables/LocalVariableHelpers.h:14-22](), [lib/Model/FunctionTags.cpp:120-122]()

---

## 6.3 Model-Aware Operations and FunctionTags

This phase enriches the IR with domain-specific metadata using `FunctionTags`, opaque function pools (such as `OpaqueExtractValue` and `SegmentGlobalGetter`), and segment references. These constructs prevent premature LLVM optimizations and preserve high-level semantic intent throughout lowering and analysis.

For complete details, see [Model-Aware Operations and FunctionTags](#6.3).

Sources: [lib/Model/FunctionTags.cpp:39-116](), [include/revng/Model/FunctionTags.h:38-66]()

---

## 6.4 Type Shrinking and Scalar Analyses

Scalar analyses and type shrinking optimize integer widths and liveness properties across the IR. Components such as `BitLiveness` and `TypeShrinking` use monotone frameworks to infer minimal required bit widths and remove redundant operations.

For complete details, see [Type Shrinking and Scalar Analyses](#6.4).

Sources: [lib/Canonicalize/SwitchToStatements.cpp:56-57]()

---

## 6.5 Control Flow Restructuring

Control flow restructuring transforms arbitrary unstructured CFGs into well-nested scope graphs and structural regions. Passes like `RestructureCFG`, `DAGify`, and `EnforceSingleExit` organize basic blocks into hierarchies of loops, conditionals, and sequential blocks required by structured C emission.

For complete details, see [Control Flow Restructuring](#6.5).

Sources: [lib/Canonicalize/SwitchToStatements.cpp:18-22]()

---

# Page: Local Variables and Statement Form

# Local Variables and Statement Form

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/DefaultFunctionPrototype.h](include/revng/ABI/DefaultFunctionPrototype.h)
- [include/revng/ABI/ModelHelpers.h](include/revng/ABI/ModelHelpers.h)
- [include/revng/LocalVariables/LocalVariableBuilder.h](include/revng/LocalVariables/LocalVariableBuilder.h)
- [include/revng/LocalVariables/LocalVariableHelpers.h](include/revng/LocalVariables/LocalVariableHelpers.h)
- [include/revng/LocalVariables/Statements.h](include/revng/LocalVariables/Statements.h)
- [include/revng/Model/FunctionTags.h](include/revng/Model/FunctionTags.h)
- [lib/ABI/DefaultFunctionPrototype.cpp](lib/ABI/DefaultFunctionPrototype.cpp)
- [lib/ABI/ModelHelpers.cpp](lib/ABI/ModelHelpers.cpp)
- [lib/Canonicalize/ExitSSAPass.cpp](lib/Canonicalize/ExitSSAPass.cpp)
- [lib/Canonicalize/LoopRewriteWithCanonicalIV.cpp](lib/Canonicalize/LoopRewriteWithCanonicalIV.cpp)
- [lib/Canonicalize/SwitchToStatements.cpp](lib/Canonicalize/SwitchToStatements.cpp)
- [lib/LocalVariables/CMakeLists.txt](lib/LocalVariables/CMakeLists.txt)
- [lib/LocalVariables/LocalVariableBuilder.cpp](lib/LocalVariables/LocalVariableBuilder.cpp)
- [lib/LocalVariables/Statements.cpp](lib/LocalVariables/Statements.cpp)
- [lib/Model/FunctionTags.cpp](lib/Model/FunctionTags.cpp)
- [lib/RemoveExtractValues/CMakeLists.txt](lib/RemoveExtractValues/CMakeLists.txt)
- [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp](lib/RemoveExtractValues/RemoveExtractValuesPass.cpp)
- [tests/filecheck/llvm-passes/exit-ssa.ll](tests/filecheck/llvm-passes/exit-ssa.ll)

</details>



This section documents the canonicalization mechanisms that transform low-level LLVM IR into a statement-oriented, local-variable-based form ready for C code emission or Clift lowering. The principal components involved are `LocalVariableBuilder`, `ExitSSAPass`, `RemoveExtractValues`, and `SwitchToStatements`.

## Purpose and Scope

The primary objectives of this phase are:
1. **Local Variable Provision**: Establishing typed stack locations via `LocalVariableBuilder` [include/revng/LocalVariables/LocalVariableBuilder.h:68-173]().
2. **SSA Elimination**: Converting SSA form (including PHI nodes) into explicit assignments using `ExitSSAPass` [lib/Canonicalize/ExitSSAPass.cpp:40-63]().
3. **Artifact Shielding**: Protecting aggregate extraction operations via `RemoveExtractValues` [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81]().
4. **Statement Optimization**: Using available expression analysis in `SwitchToStatements` to minimize redundant memory operations and structure code into statements [lib/Canonicalize/SwitchToStatements.cpp:148-165]().

Sources: [include/revng/LocalVariables/LocalVariableBuilder.h:68-173](), [lib/Canonicalize/ExitSSAPass.cpp:40-63](), [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81](), [lib/Canonicalize/SwitchToStatements.cpp:148-165]()

---

## Local Variable Infrastructure: `LocalVariableBuilder`

The `LocalVariableBuilder` class provides centralized helper methods to create and manipulate local variables (`llvm::AllocaInst`), stack frames, and argument variables using regular LLVM alloca, load, and store instructions [include/revng/LocalVariables/LocalVariableBuilder.h:68-173]().

### Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        VB["LocalVariableBuilder
        [include/revng/LocalVariables/LocalVariableBuilder.h:68-173]()"]
        VBT["VariableBuilderTypes
        [include/revng/LocalVariables/LocalVariableBuilder.h:33-55]()"]
        CLV["LocalVariableBuilder::createLocalVariable
        [lib/LocalVariables/LocalVariableBuilder.cpp:50-58]()"]
        CSF["LocalVariableBuilder::createStackFrameVariable
        [lib/LocalVariables/LocalVariableBuilder.cpp:77-85]()"]
        ACW["LocalVariableBuilder::createAllocaWithPtrToInt
        [lib/LocalVariables/LocalVariableBuilder.cpp:87-107]()"]
    end
    
    subgraph "Operations"
        Types["Initialize Target/Input
        Pointer-Sized Integers"]
        AllocaAlloc["Emit Alloca Instruction
        at Function Entry"]
        FrameMeta["Attach Stack Frame Metadata
        [include/revng/LocalVariables/LocalVariableHelpers.h:16-23]()"]
    end
    
    VB --> VBT
    VB --> CLV
    VB --> CSF
    VB --> ACW
    VBT --> Types
    CLV --> AllocaAlloc
    CSF --> FrameMeta
```

### Key Types and Functions
- `VariableBuilderTypes`: Configures integer types matching input binary pointer widths and target pointer widths (`[include/revng/LocalVariables/LocalVariableBuilder.h:33-55]()`).
- `LocalVariableBuilder::createLocalVariable`: Allocates an `i8` array of the required model type size at the beginning of the target function (`[lib/LocalVariables/LocalVariableBuilder.cpp:50-58]()`).
- `LocalVariableBuilder::createStackFrameVariable`: Creates a stack frame allocation and applies stack metadata (`[lib/LocalVariables/LocalVariableBuilder.cpp:77-85]()`, `[include/revng/LocalVariables/LocalVariableHelpers.h:16-23]()`).
- `LocalVariableBuilder::createAllocaWithPtrToInt`: Creates an alloca, casts it to an integer pointer, and injects assumptions if target and input pointer bit-widths differ (`[lib/LocalVariables/LocalVariableBuilder.cpp:87-107]()`).

Sources: [include/revng/LocalVariables/LocalVariableBuilder.h:33-173](), [lib/LocalVariables/LocalVariableBuilder.cpp:50-107](), [include/revng/LocalVariables/LocalVariableHelpers.h:16-23]()

---

## ExitSSA: PHI Node Elimination

The `ExitSSAPass` transforms functions out of SSA form by mapping `llvm::PHINode` instructions onto equivalence classes that share explicit local variables [lib/Canonicalize/ExitSSAPass.cpp:40-63]().

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Pass["ExitSSAPass
        [lib/Canonicalize/ExitSSAPass.cpp:40-63]()"]
        FindClass["getPHIEquivalenceClasses
        [lib/Canonicalize/ExitSSAPass.cpp:151-198]()"]
        CheckIncompat["haveIncompatibleIncomings
        [lib/Canonicalize/ExitSSAPass.cpp:73-149]()"]
        BuildStore["ExitSSAPass::buildStore
        [lib/Canonicalize/ExitSSAPass.cpp:60-60]()"]
    end
    
    subgraph "Dataflow"
        Scan["Scan Function for PHINodes"]
        Group["Group into Equivalence Classes
        llvm::EquivalenceClasses<PHINode*>"]
        StorePred["Insert Store Instructions
        in Predecessor Blocks"]
        Replace["Replace PHINode with LoadInst"]
    end
    
    Pass --> FindClass
    FindClass --> CheckIncompat
    FindClass --> Group
    Group --> StorePred
    StorePred --> BuildStore
    StorePred --> Replace
```

### Implementation Details
- `getPHIEquivalenceClasses`: Scans the function, incorporates slot tracking, and clusters `PHINode` objects into compatibility sets [lib/Canonicalize/ExitSSAPass.cpp:151-198]().
- `haveIncompatibleIncomings`: Verifies that no two PHIs assigned to the same variable receive conflicting incoming values from the same predecessor edge [lib/Canonicalize/ExitSSAPass.cpp:73-149]().

Sources: [lib/Canonicalize/ExitSSAPass.cpp:40-198]()

---

## RemoveExtractValues Pass

LLVM `ExtractValueInst` instructions can be aggressively optimized or altered by standard middle-end passes in ways that break structured decompilation. The `RemoveExtractValues` pass substitutes them with calls to opaque functions managed via a function pool [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81]().

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        REV["RemoveExtractValues::runOnFunction
        [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81]()"]
        Pool["FunctionTags::OpaqueExtractValue
        [include/revng/Model/FunctionTags.h:51-51]()"]
        Key["FunctionTags::TypePair
        [include/revng/Model/FunctionTags.h:41-49]()"]
    end
    
    subgraph "Actions"
        Collect["Collect ExtractValueInst"]
        QueryPool["Retrieve or Generate Opaque Function
        using TypePair {RetType, AggregateType}"]
        Inject["Builder.CreateCall to OpaqueExtractvalue"]
        Cleanup["RecursivelyDeleteTriviallyDeadInstructions"]
    end
    
    REV --> Collect
    Collect --> QueryPool
    QueryPool --> Pool
    Pool --> Key
    QueryPool --> Inject
    Inject --> Cleanup
```

### Key Functions
- `RemoveExtractValues::runOnFunction`: Iterates over all `ExtractValueInst` elements, extracts aggregate operands and index attributes, and replaces them with an opaque function call (`[lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81]()`).
- `FunctionTags::OpaqueExtractValue`: A `FunctionPoolTag<TypePair>` that registers helper functions uniquely keyed by return type and argument struct type (`[lib/Model/FunctionTags.cpp:39-55]`, `[include/revng/Model/FunctionTags.h:41-51]()`).

Sources: [lib/RemoveExtractValues/RemoveExtractValuesPass.cpp:27-81](), [include/revng/Model/FunctionTags.h:41-51](), [lib/Model/FunctionTags.cpp:39-55]()

---

## SwitchToStatements and Available Expressions Analysis

The `SwitchToStatements` pass performs available expression analysis over program points to eliminate redundant loads and formulate clean statement sequences [lib/Canonicalize/SwitchToStatements.cpp:1-50]().

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        AE["AvailableExpression
        [lib/Canonicalize/SwitchToStatements.cpp:150-165]()"]
        AS["AvailableSet
        [lib/Canonicalize/SwitchToStatements.cpp:167-167]()"]
        FAR["findAvailableRange
        [lib/Canonicalize/SwitchToStatements.cpp:169-175]()"]
        DNAM["doesNotAccessMemory
        [lib/Canonicalize/SwitchToStatements.cpp:121-132]()"]
    end
    
    subgraph "Analysis Logic"
        Track["Track Expression Instruction & Assignment"]
        Range["Find Available Expressions via lower/upper bound"]
        SideEffects["Check Instruction Side Effects
        mayHaveSideEffects() / mayReadMemory()"]
    end
    
    AE --> AS
    AS --> FAR
    DNAM --> SideEffects
```

### Key Structures and Helpers
- `AvailableExpression`: Struct pairing an expression instruction with its defining `AssignType` assignment (`[lib/Canonicalize/SwitchToStatements.cpp:150-165]()`).
- `doesNotAccessMemory`: Explicitly guards tagged intrinsics such as `FunctionTags::OpaqueExtractValue` and `FunctionTags::StructInitializer` to prevent incorrect alias reordering (`[lib/Canonicalize/SwitchToStatements.cpp:121-132]()`).
- `findAvailableRange`: Queries the `AvailableSet` over specific program ranges (`[lib/Canonicalize/SwitchToStatements.cpp:169-175]()`).

Sources: [lib/Canonicalize/SwitchToStatements.cpp:50-176](), [lib/Model/FunctionTags.cpp:20-55]()

---

# Page: Stack Management

# Stack Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/InstrumentStackAccessesPass.h](include/revng/PromoteStackPointer/InstrumentStackAccessesPass.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [lib/PromoteStackPointer/CMakeLists.txt](lib/PromoteStackPointer/CMakeLists.txt)
- [lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp](lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp)
- [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp](lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp)
- [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp](lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp)
- [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp](lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)
- [share/revng/test/tests/analysis/DetectStackSize/dynamic_native/memcpy-from-stack-arguments.c.model.yml](share/revng/test/tests/analysis/DetectStackSize/dynamic_native/memcpy-from-stack-arguments.c.model.yml)

</details>



## Purpose and Overview

The Stack Management system transforms low-level stack pointer manipulations in lifted LLVM IR into structured stack frames and variables. This transformation is essential for decompilation, converting register-based stack operations into explicit memory allocations and typed accesses. The system consists of multiple interdependent passes that analyze stack usage patterns, detect stack frame sizes, and rewrite memory accesses to use proper local variables or function arguments.

The core transformation replaces global stack pointer accesses with local variables (`PromoteStackPointer`), instruments memory operations to track stack offsets (`InstrumentStackAccessesPass`), analyzes usage patterns to determine frame sizes (`DetectStackSize`), computes stack access bounds (`ComputeStackAccessesBoundsPass`), and finally rewrites all stack accesses to use explicit allocations (`SegregateStackAccesses`).

Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:20-166](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:107-182](), [include/revng/PromoteStackPointer/SegregateStackAccesses.h:14-31]()

## Pass Execution Pipeline

The stack management system executes a sequence of transformation and analysis passes registered within the pipeline framework.

**Pass Execution Order and Code Entity Mapping**
```mermaid
flowchart TD
    Input["LLVM IR with global SP CSV"] --> PSP
    PSP["PromoteStackPointerPassImpl"] --> ISA
    ISA["InstrumentStackAccessesPass"] --> CSA
    CSA["ComputeStackAccessesBoundsPass"] --> DSS
    DSS["DetectStackSize"] --> SSA
    SSA["SegregateStackAccesses"] --> Clean
    Clean["CleanupStackSizeMarkersPass & RemoveStackAlignmentPass"] --> Output
    Output["IR with stack frames and local variables"]
    
    subgraph Legend
        Analysis["Analysis / Transformation Pass"]
    end
    
    style PSP fill:none
    style ISA fill:none
    style CSA fill:none
    style DSS fill:none
    style SSA fill:none
    style Clean fill:none
```
Sources: [lib/Pipebox/Pipebox.cpp:115-122](), [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:159-166](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:107-182]()

Each pass performs specific transformations:
- **PromoteStackPointer**: Replaces global SP with per-function `AllocaInst` initialized by `revng_undefined_local_sp`
- **InstrumentStackAccessesPass**: Wraps memory accesses with `FunctionTags::StackOffsetMarker` calls
- **ComputeStackAccessesBoundsPass**: Computes lower and upper bounds of stack accesses using `ScalarEvolution` and `LazyValueInfo` [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:111-178]()
- **DetectStackSize**: Analyzes markers to populate `model::Function::StackFrameType` and `RawFunctionDefinition::StackArgumentsType`
- **SegregateStackAccesses**: Rewrites memory operations to access `LocalVariableBuilder` allocations or function arguments

Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:116-157](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:107-182](), [lib/Pipebox/Pipebox.cpp:115-122]()

## Stack Pointer Promotion

The stack pointer promotion phase converts the global stack pointer CSV (CPU State Variable) into a function-local `AllocaInst`, making stack operations function-scoped and enabling subsequent analysis.

**Stack Pointer Promotion Architecture**
```mermaid
classDiagram
    class PromoteStackPointerPassImpl {
        +runOnFunction(model::Function, llvm::Function) bool
        +getAnalysisUsage(AnalysisUsage) void
    }
    
    class StackSizeAtCallSite {
        +get(Module) optional~Helper~
    }
    
    class UndefinedLocalSPMarker {
        +get(Module) Function*
    }
    
    PromoteStackPointerPassImpl --> StackSizeAtCallSite : uses
    PromoteStackPointerPassImpl --> UndefinedLocalSPMarker : uses
```
Sources: [lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp:29-37](), [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp:51-53]()

**Transformation Process**

The stack pointer promotion performs the following steps:
1. **Retrieve SP GlobalVariable**: Obtains the global stack pointer CSV.
2. **Create Local Alloca**: Allocates `%local_sp` via `Builder.CreateAlloca(SPType)`.
3. **Initialize with Undefined Value**: Calls `revng_undefined_local_sp()` (tagged with `FunctionTags::OpaqueCSVValue`) to initialize the local stack pointer.
4. **Replace Uses**: Substitutes all function-local uses of the global SP with the new `AllocaInst`.
5. **Tag Function**: Marks the function with `FunctionTags::StackPointerPromoted`.

Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:68-76](), [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp:47-54]()

## Stack Access Instrumentation

### Purpose

After promoting the stack pointer, the system identifies and analyzes all memory accesses that use the stack. The `InstrumentStackAccessesPass` wraps these accesses with marker functions that record their stack offsets [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:20-48]().

### Implementation

```mermaid
flowchart TD
    LSP["Local SP (%local_sp)"] -- "used by" --> MA["Memory Access Instructions\n(load/store)"]
    MA -- "InstrumentStackAccesses" --> WMA["Wrapped Memory Access\nvia stack_offset function"]
    
    subgraph "Stack Access Tracking"
        SO["stack_offset(pointer, start_offset, end_offset)"]
        SO -- "records" --> Range["Stack Access Range"]
    end
    
    WMA -- "calls" --> SO
```
Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:60-114](), [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:116-157]()

The instrumentation process:
1. Identifies memory access instructions (loads and stores) that depend on the local stack pointer [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:60-64]().
2. Computes the offset from the stack pointer for each access [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:127-132]().
3. Wraps the access with a call to the `stack_offset` marker function, which is tagged with `FunctionTags::StackOffsetMarker` [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:134-148]().
4. The marker records the range of stack offsets accessed by the instruction [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:143-147]().

Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:60-157]()

## Stack Access Bounds Analysis

The `ComputeStackAccessesBoundsPass` analyzes loop-based and conditional stack accesses to refine the lower and upper bounds passed to the `stack_offset` markers [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:107-182]().

**Bounds Computation Architecture**
```mermaid
classDiagram
    class ComputeStackAccessesBoundsPass {
        +runOnFunction(Function) bool
        +getAnalysisUsage(AnalysisUsage) void
    }
    
    class ScalarEvolution {
        +getSCEV(Instruction) const SCEV*
        +getBackedgeTakenCount(Loop) const SCEV*
    }
    
    class LazyValueInfo {
        +getConstantRange(Value, Instruction) ConstantRange
    }
    
    class PostDominatorTree {
        +dominates(BasicBlock, BasicBlock) bool
    }
    
    ComputeStackAccessesBoundsPass --> ScalarEvolution : requires
    ComputeStackAccessesBoundsPass --> LazyValueInfo : requires
    ComputeStackAccessesBoundsPass --> PostDominatorTree : requires
```
Sources: [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:111-114](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:184-189]()

**Analysis Workflow**
1. **LazyValueInfo Integration**: Queries `LazyValueInfo` to obtain range constraints for the offset values [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:144-145]().
2. **ScalarEvolution (SCEV) Analysis**: Inspects `SCEVAddRecExpr` nodes to determine precise lower and upper bounds inside loops [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:36-104]().
3. **Operand Replacement**: Replaces dynamic or unbounded arguments in `stack_offset` calls with precise constant boundaries (`ConstantInt`) or `Undef` when bounds cannot be safely established [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:128-174]().

Sources: [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:36-178]()

## Stack Size Detection and Frame Analysis

The `DetectStackSize` pass analyzes instrumented IR to populate `model::Function::StackFrameType` and `model::RawFunctionDefinition::StackArgumentsType` in the binary model. It aggregates minimum lower bounds (for local frame sizing) and maximum upper bounds (for stack arguments passed to callees).

Sources: [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:159-166](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:107-182]()

## Stack Access Segregation (`SegregateStackAccesses`)

The `SegregateStackAccesses` pass rewrites all stack memory accesses to use explicit local variables, function arguments, or call site argument buffers [include/revng/PromoteStackPointer/SegregateStackAccesses.h:14-31]().

**Stack Access Segregation Flow**
```mermaid
flowchart TD
    Func["LLVM Function with Stack Markers"] --> MFI["Monotone Framework Analysis\n(SegregateStackAccessesMFI)"]
    MFI --> SAR["StackAccessRedirector\n(Maps Offsets to Base Addresses)"]
    SAR --> LVB["LocalVariableBuilder\n(Allocates Typed Local Variables)"]
    LVB --> Rewrite["Rewrite Memory Access Instructions"]
    Rewrite --> Output["Structured Stack Accesses"]
```
Sources: [include/revng/PromoteStackPointer/SegregateStackAccesses.h:14-31]()

### StackAccessRedirector Mechanism
The `StackAccessRedirector` maps stack offsets to base addresses of explicit allocations, tracking spans of stack memory accessed by instructions and resolving queries against variable base addresses.

Sources: [include/revng/PromoteStackPointer/SegregateStackAccesses.h:14-31]()

### Monotone Framework Dataflow Analysis
The segregation pass uses a monotone dataflow framework (`SegregateStackAccessesMFI`) to track which stack bytes are written and valid at each program point, ensuring safe elimination and replacement of raw stack pointer math.

Sources: [include/revng/PromoteStackPointer/SegregateStackAccesses.h:14-31]()

## Cleanup Passes

After main transformations and segregation, cleanup passes remove analysis artifacts and dead code:
- **RemoveStackAlignmentPass**: Removes stack alignment operations (such as bitmask operations on stack pointers) that are no longer needed [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp:47-75]().
- **CleanupStackSizeMarkersPass**: Removes temporary marker functions (`FunctionTags::StackOffsetMarker`) and calls inserted during stack analysis [lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp:15-48]().

Sources: [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp:47-75](), [lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp:15-48]()

## Table of Key Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `PromoteStackPointer` | `lib/PromoteStackPointer/PromoteStackPointerPass.cpp` | Converts global stack pointer CSV to function-local alloca |
| `InstrumentStackAccessesPass` | `lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp` | Wraps stack memory accesses with offset markers |
| `ComputeStackAccessesBoundsPass` | `lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp` | Computes constant lower/upper bounds using SCEV and LVI |
| `DetectStackSize` | `lib/PromoteStackPointer/DetectStackSizePass.cpp` | Determines stack frame sizes and stack argument dimensions |
| `SegregateStackAccesses` | `include/revng/PromoteStackPointer/SegregateStackAccesses.h` | Rewrites stack accesses to use explicit variables and buffers |
| `RemoveStackAlignmentPass` | `lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp` | Cleans up stack alignment bitmask instructions |
| `CleanupStackSizeMarkersPass` | `lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp` | Removes stack offset marker functions and metadata calls |

Sources: [lib/PromoteStackPointer/RemoveStackAlignmentPass.cpp:1-84](), [lib/PromoteStackPointer/InstrumentStackAccessesPass.cpp:1-176](), [lib/PromoteStackPointer/ComputeStackAccessesBoundsPass.cpp:1-193](), [lib/PromoteStackPointer/CleanupStackSizeMarkersPass.cpp:1-58](), [include/revng/PromoteStackPointer/SegregateStackAccesses.h:1-33]()

---

# Page: Model-Aware Operations and FunctionTags

# Model-Aware Operations and FunctionTags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/DefaultFunctionPrototype.h](include/revng/ABI/DefaultFunctionPrototype.h)
- [include/revng/ABI/ModelHelpers.h](include/revng/ABI/ModelHelpers.h)
- [include/revng/Canonicalize/SimplifySwitch.h](include/revng/Canonicalize/SimplifySwitch.h)
- [include/revng/LocalVariables/LocalVariableBuilder.h](include/revng/LocalVariables/LocalVariableBuilder.h)
- [include/revng/LocalVariables/LocalVariableHelpers.h](include/revng/LocalVariables/LocalVariableHelpers.h)
- [include/revng/LocalVariables/Statements.h](include/revng/LocalVariables/Statements.h)
- [include/revng/Model/FunctionTags.h](include/revng/Model/FunctionTags.h)
- [include/revng/Model/IRHelpers.h](include/revng/Model/IRHelpers.h)
- [include/revng/Pipebox/Helpers.h](include/revng/Pipebox/Helpers.h)
- [include/revng/RemoveLiftingArtifacts/RemoveLiftingArtifacts.h](include/revng/RemoveLiftingArtifacts/RemoveLiftingArtifacts.h)
- [include/revng/Support/OpaqueFunctionsPool.h](include/revng/Support/OpaqueFunctionsPool.h)
- [lib/ABI/DefaultFunctionPrototype.cpp](lib/ABI/DefaultFunctionPrototype.cpp)
- [lib/ABI/ModelHelpers.cpp](lib/ABI/ModelHelpers.cpp)
- [lib/Canonicalize/SimplifySwitchPass.cpp](lib/Canonicalize/SimplifySwitchPass.cpp)
- [lib/Canonicalize/SwitchToStatements.cpp](lib/Canonicalize/SwitchToStatements.cpp)
- [lib/LocalVariables/CMakeLists.txt](lib/LocalVariables/CMakeLists.txt)
- [lib/LocalVariables/LocalVariableBuilder.cpp](lib/LocalVariables/LocalVariableBuilder.cpp)
- [lib/LocalVariables/Statements.cpp](lib/LocalVariables/Statements.cpp)
- [lib/Model/FunctionTags.cpp](lib/Model/FunctionTags.cpp)

</details>



## Purpose and Scope

This page documents revng's model-aware infrastructure, focusing on `FunctionTags`, opaque function pools (`OpaqueFunctionsPool`), segment references (`SegmentGlobal`, `SegmentGlobalGetter`), and model-aware IR helpers (`IRHelpers.h`). These systems bridge LLVM IR constructs and the high-level `model::Binary` representation, allowing LLVM optimizations and passes to interact directly with binary metadata, segment addresses, and rich function prototypes.

## FunctionTags System and Tag Hierarchy

The `FunctionTags` namespace defines `Tag` and `FunctionPoolTag` instances that attach semantic metadata to LLVM `llvm::Function` and `llvm::GlobalVariable` objects. Tags establish inheritance relationships representing optimization stages and operational categories.

Key tags defined in `include/revng/Model/FunctionTags.h` [include/revng/Model/FunctionTags.h:15-75]() and implemented in `lib/Model/FunctionTags.cpp` [lib/Model/FunctionTags.cpp:13-132]() include:
- `FunctionTags::QEMU`: Marks QEMU-lifted instruction helpers [lib/Model/FunctionTags.cpp:15]().
- `FunctionTags::Isolated`: Marks functions that have been isolated into independent units [lib/Model/FunctionTags.cpp:17]().
- `FunctionTags::ABIEnforced`: Inherits from `Isolated`, denoting functions whose signatures conform to their ABI [lib/Model/FunctionTags.cpp:17]().
- `FunctionTags::CSVsPromoted`: Inherits from `ABIEnforced` [lib/Model/FunctionTags.cpp:18]().
- `FunctionTags::LiftingArtifactsRemoved`: Inherits from `CSVsPromoted` [lib/Model/FunctionTags.cpp:118]().
- `FunctionTags::StackPointerPromoted`: Inherits from `LiftingArtifactsRemoved` [lib/Model/FunctionTags.cpp:120]().
- `FunctionTags::StackAccessesSegregated`: Inherits from `StackPointerPromoted` [lib/Model/FunctionTags.cpp:122]().
- `FunctionTags::OpaqueExtractValue`: A `FunctionPoolTag` managing struct field extraction helpers [lib/Model/FunctionTags.cpp:39-55]().
- `FunctionTags::SegmentGlobal`: Marks global variables representing binary segments [lib/Model/FunctionTags.cpp:58]().
- `FunctionTags::SegmentGlobalGetter`: A `FunctionPoolTag` managing functions that return `intptr_t` base addresses for segments [lib/Model/FunctionTags.cpp:107-116]().

Title: "FunctionTag and Opaque Pool Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_TAG["Function Metadata Tag"]
        N_POOL["Opaque Function Pool"]
        N_SEG["Segment Global Base"]
    end

    subgraph "CodeEntitySpace"
        C_TAG["FunctionTags::Tag<br/>include/revng/Model/FunctionTags.h"]
        C_POOL["OpaqueFunctionsPool<KeyT><br/>include/revng/Support/OpaqueFunctionsPool.h"]
        C_SEGGLOB["SegmentGlobal::get()<br/>include/revng/Model/IRHelpers.h"]
        C_GETTER["FunctionPoolTag<SegmentRefPoolKey> SegmentGlobalGetter<br/>lib/Model/FunctionTags.cpp"]
    end

    N_TAG --> C_TAG
    N_POOL --> C_POOL
    N_SEG --> C_SEGGLOB
    C_SEGGLOB --> C_GETTER
```
Sources: [include/revng/Model/FunctionTags.h:1-75](), [lib/Model/FunctionTags.cpp:1-132](), [include/revng/Support/OpaqueFunctionsPool.h:1-183](), [include/revng/Model/IRHelpers.h:124-165]()

## Opaque Functions Pools (`OpaqueFunctionsPool`)

`OpaqueFunctionsPool<KeyT>` manages collections of synthetic `llvm::Function` instances keyed by a custom type `KeyT` (such as `TypePair` or `SegmentRefPoolKey`) [include/revng/Support/OpaqueFunctionsPool.h:29-37](). It prevents duplicate function declarations and supports factory-driven lazy instantiation within an `llvm::Module`.

- **Factory Pattern**: If a requested key is missing from the pool, `OpaqueFunctionsPool::get()` invokes a registered `Factory` function to create and link the `llvm::Function` [include/revng/Support/OpaqueFunctionsPool.h:91-113]().
- **Attribute & Memory Effect Management**: Pools automatically apply configured `llvm::AttributeList`, `llvm::MemoryEffects`, and `FunctionTags::TagsSet` to all generated functions [include/revng/Support/OpaqueFunctionsPool.h:38-40, 106-108]().
- **Specialized Pools**: `FunctionPoolTag<KeyT>` wraps tag definitions with initialization logic and custom initializers (e.g., `segmentGlobalGetterInitializer`) that inspect existing module functions and register them into the pool [lib/Model/FunctionTags.cpp:63-78]().

Sources: [include/revng/Support/OpaqueFunctionsPool.h:1-183](), [lib/Model/FunctionTags.cpp:39-116]()

## Segment References and Segment Globals

Binary segments are represented in LLVM IR as global variables and accessed via getter functions managed by opaque pools.

- **Segment Globals**: `SegmentGlobal::get()` creates an `llvm::GlobalVariable` of type `[VirtualSize x i8]` with `ExternalLinkage`, tagged with `FunctionTags::SegmentGlobal`, and annotated with `revng.segment.start` metadata [include/revng/Model/IRHelpers.h:140-158]().
- **Segment Getters**: `SegmentGlobalGetter` handles requests for `SegmentRefPoolKey` (`std::pair<MetaAddress, uint64_t>`) [lib/Model/FunctionTags.cpp:63-78, 107-116](). When an address is requested, `segmentGlobalGetterFactory` constructs a function that returns the integer address of the corresponding segment global via `B.CreatePtrToInt` [lib/Model/FunctionTags.cpp:81-100]().

Title: "Segment Reference and Global Resolution Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_REQ["Request Segment Address"]
        NL_GLOB["Create Global Array"]
        NL_FAC["Generate Getter Function"]
    end

    subgraph "CodeEntitySpace"
        CE_POOL["SegmentGlobalGetter.get(Key)<br/>lib/Model/FunctionTags.cpp"]
        CE_FAC["segmentGlobalGetterFactory()<br/>lib/Model/FunctionTags.cpp"]
        CE_GLOB["SegmentGlobal::get(M, StartAddress, VirtualSize)<br/>include/revng/Model/IRHelpers.h"]
        CE_RET["llvm::CallInst / llvm::Function<br/>returning intptr_t"]
    end

    NL_REQ --> CE_POOL
    CE_POOL --> CE_FAC
    CE_FAC --> CE_GLOB
    CE_GLOB --> CE_RET
```
Sources: [include/revng/Model/IRHelpers.h:124-165](), [lib/Model/FunctionTags.cpp:63-116](), [include/revng/Support/OpaqueFunctionsPool.h:91-113]()

## Model-Aware IR Helpers and Transformation Utilities

The codebase provides shared helper functions and builder classes that tie LLVM IR entities back to `model::Binary` structures.

- **Model Function Mapping**: `llvmToModelFunction()` maps an `llvm::Function` back to its `model::Function` definition using `FunctionEntryMDName` metadata [include/revng/Model/IRHelpers.h:44-65]().
- **Prototype Retrieval**: `getCallSitePrototype()` extracts serialized `model::TypeDefinitionReference` metadata from call instructions (`PrototypeMDName`) [include/revng/Model/IRHelpers.h:29-42]().
- **Isolated Functions**: `getUniqueIsolatedFunction()` scans an `llvm::Module` for functions tagged with `FunctionTags::Isolated` matching a specific `MetaAddress` [include/revng/Model/IRHelpers.h:79-109]().
- **LocalVariableBuilder**: Defined in `include/revng/LocalVariables/LocalVariableBuilder.h` [include/revng/LocalVariables/LocalVariableBuilder.h:1-173]() and implemented in `lib/LocalVariables/LocalVariableBuilder.cpp` [lib/LocalVariables/LocalVariableBuilder.cpp:1-107](), this class constructs typed local variables (`AllocaInst`), stack frames (`createStackFrameVariable`), and pointer conversions (`createAllocaWithPtrToInt`) adhering to the architecture model's pointer sizes.
- **Model Type Conversion**: `modelType()` and `fromLLVMString()` in `include/revng/ABI/ModelHelpers.h` [include/revng/ABI/ModelHelpers.h:1-45]() and `lib/ABI/ModelHelpers.cpp` [lib/ABI/ModelHelpers.cpp:27-132]() translate LLVM values and serialized strings into `model::UpcastableType` objects.

Sources: [include/revng/Model/IRHelpers.h:1-165](), [include/revng/LocalVariables/LocalVariableBuilder.h:1-173](), [lib/LocalVariables/LocalVariableBuilder.cpp:1-107](), [include/revng/ABI/ModelHelpers.h:1-45](), [lib/ABI/ModelHelpers.cpp:27-132]()

---

# Page: Type Shrinking and Scalar Analyses

# Type Shrinking and Scalar Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/MFP/DOTGraphTraits.h](include/revng/MFP/DOTGraphTraits.h)
- [include/revng/MFP/Graph.h](include/revng/MFP/Graph.h)
- [include/revng/MFP/MFP.h](include/revng/MFP/MFP.h)
- [include/revng/RegisterUsageAnalyses/Liveness.h](include/revng/RegisterUsageAnalyses/Liveness.h)
- [include/revng/RegisterUsageAnalyses/ReachingDefinitions.h](include/revng/RegisterUsageAnalyses/ReachingDefinitions.h)
- [include/revng/TypeShrinking/BitLiveness.h](include/revng/TypeShrinking/BitLiveness.h)
- [include/revng/TypeShrinking/DataFlowGraph.h](include/revng/TypeShrinking/DataFlowGraph.h)
- [include/revng/TypeShrinking/TypeShrinking.h](include/revng/TypeShrinking/TypeShrinking.h)
- [include/revng/ValueMaterializer/AdvancedValueInfo.h](include/revng/ValueMaterializer/AdvancedValueInfo.h)
- [include/revng/ValueMaterializer/ValueMaterializer.h](include/revng/ValueMaterializer/ValueMaterializer.h)
- [lib/EarlyFunctionAnalysis/AnalyzeRegisterUsage.cpp](lib/EarlyFunctionAnalysis/AnalyzeRegisterUsage.cpp)
- [lib/TypeShrinking/BitLiveness.cpp](lib/TypeShrinking/BitLiveness.cpp)
- [lib/TypeShrinking/CMakeLists.txt](lib/TypeShrinking/CMakeLists.txt)
- [lib/TypeShrinking/DataFlowGraph.cpp](lib/TypeShrinking/DataFlowGraph.cpp)
- [lib/TypeShrinking/TypeShrinking.cpp](lib/TypeShrinking/TypeShrinking.cpp)
- [lib/ValueMaterializer/AdvancedValueInfo.cpp](lib/ValueMaterializer/AdvancedValueInfo.cpp)
- [tests/unit/AdvancedValueInfo.cpp](tests/unit/AdvancedValueInfo.cpp)
- [tests/unit/RegisterUsageAnalyses.cpp](tests/unit/RegisterUsageAnalyses.cpp)

</details>



## Purpose and Scope

The Type Shrinking and Scalar Analyses subsystem in `revng` is responsible for optimizing integer bit-widths, tracking live bits through instructions, and propagating range constraints across the LLVM IR representation. Because binary lifting often generates overly wide integers (e.g., standard 64-bit operations for 8-bit or 16-bit guest architectures), these analyses allow `revng` to recover narrower types and simplify expressions prior to higher-level type recovery and decompilation.

This page documents the Monotone Framework (`mfp`) infrastructure, the `BitLiveness` analysis, the `TypeShrinking` optimization pass, and related scalar analyses like `AdvancedValueInfo`.

Sources: `lib/TypeShrinking/BitLiveness.cpp:1-12](), [lib/TypeShrinking/TypeShrinking.cpp:1-5](), [include/revng/MFP/MFP.h:1-10]()

---

## 1. Monotone Framework (`mfp`) Infrastructure

Many dataflow analyses in `revng` are implemented on top of a generic monotone framework (`mfp`), located under `include/revng/MFP/`. 

The framework abstracts iterative dataflow solvers by requiring users to model an instance satisfying the `MonotoneFrameworkInstance` concept. Key concepts include:
* **Lattice Elements**: Represented by `LatticeElement`, defining the abstract values propagated across the graph nodes (`include/revng/MFP/MFP.h:198-203]`).
* **Combination Operator**: `combineValues(E1, E2)` merges dataflow paths (meet/join operation) (`include/revng/MFP/MFP.h:199-210]`).
* **Partial Order**: `isLessOrEqual(E1, E2)` defines the lattice ordering to check for convergence (`include/revng/MFP/MFP.h:199-210]`).
* **Transfer Functions**: `applyTransferFunction` computes the output lattice element given an input element and a graph node (`include/revng/MFP/MFP.h:199-210]`).
* **Extra State**: Optional tracking via `ExtraState` and `NoExtraState` to record information at specific sub-node positions (`include/revng/MFP/MFP.h:83-156]`).

```mermaid
graph TD
  subgraph "Monotone Framework Space"
    MFI["MonotoneFrameworkInstance"] -->|Defines| CE["combineValues"]
    MFI -->|Defines| LE["isLessOrEqual"]
    MFI -->|Defines| TF["applyTransferFunction"]
    MFPEngine["mfp::MFPResult"] -->|Iterates over| GenericGraph["GenericGraph"]
  end
  subgraph "Code Entity Space"
    BitLivenessAnalysis["BitLivenessAnalysis"] -.->|Satisfies| MFI
    AdvancedValueInfoMFI["AdvancedValueInfoMFI"] -.->|Satisfies| MFI
  end
  
  MFI --> MFPEngine
  
  classDef default font-family:monospace;
```
*Sources: `include/revng/MFP/MFP.h:58-210](), [include/revng/MFP/Graph.h:1-50]()_*

---

## 2. BitLiveness Analysis

`BitLiveness` is a backward dataflow analysis that determines which bits of each instruction's result and operands are actually "alive" (i.e., used by downstream instructions). 

### Implementation and Lattice
`BitLivenessAnalysis` models the index from which all bits are *not* alive; for a lattice element `E`, all bits with index `< E` are considered alive (`lib/TypeShrinking/BitLiveness.cpp:58-79]`). The maximum integer width or top value is represented by `Top` (`include/revng/TypeShrinking/BitLiveness.h:15]`).

* **Combination Function**: Returns `std::max(LHS, RHS)`, finding the widest required bit-range (`lib/TypeShrinking/BitLiveness.cpp:68-70]`).
* **Transfer Functions**: Special handlers exist for bitwise operations, shifts, and masks:
  * `transferAnd`: Computes bounds when and-ing with constant masks (`lib/TypeShrinking/BitLiveness.cpp:144-156]`).
  * `transferShiftLeft` and `transferLogicalShiftRight`: Adjust alive bits considering constant shift amounts (`lib/TypeShrinking/BitLiveness.cpp:168-200]`).
* **Data Flow Sinks**: Instructions with side effects, calls, returns, and branches act as dataflow sinks where all bits are assumed alive (`lib/TypeShrinking/BitLiveness.cpp:95-110]`).

### Pass Interfaces
* `BitLivenessWrapperPass`: A legacy function pass exposing `BitLivenessAnalysisResults` (`include/revng/TypeShrinking/BitLiveness.h:27-44]`).
* `BitLivenessPass`: New pass manager analysis interface returning `BitLivenessAnalysisResults` (`include/revng/TypeShrinking/BitLiveness.h:46-57]`).
* `BitLivenessAnnotatedWriter`: Emits operand and result bitsize annotations into IR dumps (`lib/TypeShrinking/BitLiveness.cpp:34-50]`).

```mermaid
graph TD
  subgraph "Code Entity Space"
    BLWP["BitLivenessWrapperPass"] -->|Runs| BLAnalysis["BitLivenessAnalysis"]
    BLAnalysis -->|Uses| DFG["buildDataFlowGraph"]
    BLAnalysis -->|Computes| IR["InstructionResults"]
    IR -->|Stores| OpBits["Operands bitsize"]
    IR -->|Stores| ResBits["Result bitsize"]
  end
  
  classDef default font-family:monospace;
```
*Sources: `lib/TypeShrinking/BitLiveness.cpp:34-79](), [include/revng/TypeShrinking/BitLiveness.h:19-44](), [lib/TypeShrinking/DataFlowGraph.cpp:14-36]()_*

---

## 3. Type Shrinking Pass

The `TypeShrinking` pass consumes the results of `BitLiveness` to narrow integer operations down to standard bit-widths (`8`, `16`, `32`, or `64`), reducing unnecessary extension instructions and simplifying generated IR.

### Downcasting and Upcasting
In `runTypeShrinking`, instructions that behave like bitwise operations, additions, subtractions, multiplications, shifts, or comparisons are evaluated against `MinimumWidth` (default: 8 bits) (`lib/TypeShrinking/TypeShrinking.cpp:34-93]`).
1. Operands are truncated to the closest rank (`8`, `16`, `32`, `64`) that covers all alive bits (`lib/TypeShrinking/TypeShrinking.cpp:103-120]`).
2. The binary operation is performed on the narrower type (`lib/TypeShrinking/TypeShrinking.cpp:135-136]`).
3. Zero-extension (`zext`) instructions are inserted lazily for uses that require the original wider type (`lib/TypeShrinking/TypeShrinking.cpp:138-161]`).

*Sources: `lib/TypeShrinking/TypeShrinking.cpp:34-165](), [include/revng/TypeShrinking/TypeShrinking.h:16-35]()_*

---

## 4. Scalar and Range Analyses (`AdvancedValueInfo`)

In addition to bit-level liveness, `revng` utilizes range-based scalar analyses to track possible value sets of instructions. `AdvancedValueInfoMFI` integrates with LLVM's `LazyValueInfo` and `DataFlowRangeAnalysis` via the monotone framework (`lib/ValueMaterializer/AdvancedValueInfo.cpp:46-82]`).

* **Lattice Element**: A map from `llvm::Instruction *` to `ConstantRangeSet` (`include/revng/ValueMaterializer/AdvancedValueInfo.h:25]`).
* **Combination**: Computes the set union of ranges across CFG edges (`lib/ValueMaterializer/AdvancedValueInfo.cpp:46-57]`).
* **Transfer Function**: Evaluates branch conditions and edge constraints to narrow possible runtime value ranges for instructions (`lib/ValueMaterializer/AdvancedValueInfo.cpp:79-191]`).

```mermaid
graph TD
  subgraph "Code Entity Space"
    AVI["AdvancedValueInfoMFI"] -->|Combines| CRS["ConstantRangeSet"]
    AVI -->|Queries| LVI["llvm::LazyValueInfo"]
    AVI -->|Queries| DFRA["DataFlowRangeAnalysis"]
    AVI -->|Relies on| DT["llvm::DominatorTree"]
  end
  
  classDef default font-family:monospace;
```
*Sources: `lib/ValueMaterializer/AdvancedValueInfo.cpp:46-191](), [include/revng/ValueMaterializer/AdvancedValueInfo.h:23-67]()_*

---

# Page: Control Flow Restructuring

# Control Flow Restructuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ADT/EagerMaterializationRangeIterator.h](include/revng/ADT/EagerMaterializationRangeIterator.h)
- [include/revng/RestructureCFG/DAGifyPass.h](include/revng/RestructureCFG/DAGifyPass.h)
- [include/revng/RestructureCFG/EnforceSingleExitPass.h](include/revng/RestructureCFG/EnforceSingleExitPass.h)
- [include/revng/RestructureCFG/GenericRegion.h](include/revng/RestructureCFG/GenericRegion.h)
- [include/revng/RestructureCFG/GenericRegionInfo.h](include/revng/RestructureCFG/GenericRegionInfo.h)
- [include/revng/RestructureCFG/GenericRegionPass.h](include/revng/RestructureCFG/GenericRegionPass.h)
- [include/revng/RestructureCFG/InlineDivergentScopesPass.h](include/revng/RestructureCFG/InlineDivergentScopesPass.h)
- [include/revng/RestructureCFG/ScopeGraphAlgorithms.h](include/revng/RestructureCFG/ScopeGraphAlgorithms.h)
- [include/revng/RestructureCFG/ScopeGraphGraphTraits.h](include/revng/RestructureCFG/ScopeGraphGraphTraits.h)
- [include/revng/RestructureCFG/ScopeGraphUtils.h](include/revng/RestructureCFG/ScopeGraphUtils.h)
- [include/revng/RestructureCFG/SelectScopePass.h](include/revng/RestructureCFG/SelectScopePass.h)
- [lib/RestructureCFG/CMakeLists.txt](lib/RestructureCFG/CMakeLists.txt)
- [lib/RestructureCFG/DAGifyPass.cpp](lib/RestructureCFG/DAGifyPass.cpp)
- [lib/RestructureCFG/EnforceSingleExitPass.cpp](lib/RestructureCFG/EnforceSingleExitPass.cpp)
- [lib/RestructureCFG/GenericRegionInfo.cpp](lib/RestructureCFG/GenericRegionInfo.cpp)
- [lib/RestructureCFG/GenericRegionPass.cpp](lib/RestructureCFG/GenericRegionPass.cpp)
- [lib/RestructureCFG/InlineDivergentScopesPass.cpp](lib/RestructureCFG/InlineDivergentScopesPass.cpp)
- [lib/RestructureCFG/ScopeGraphAlgorithms.cpp](lib/RestructureCFG/ScopeGraphAlgorithms.cpp)
- [lib/RestructureCFG/ScopeGraphLoggerPass.cpp](lib/RestructureCFG/ScopeGraphLoggerPass.cpp)
- [lib/RestructureCFG/ScopeGraphUtils.cpp](lib/RestructureCFG/ScopeGraphUtils.cpp)
- [lib/RestructureCFG/SelectScopePass.cpp](lib/RestructureCFG/SelectScopePass.cpp)
- [tests/filecheck/llvm-passes/generic-region-info.ll](tests/filecheck/llvm-passes/generic-region-info.ll)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)

</details>



The `RestructureCFG` library transforms unstructured LLVM IR Control Flow Graphs (CFGs) containing arbitrary jumps and cycles into structured, hierarchical representations (`ScopeGraph` and `GenericRegion`) [lib/RestructureCFG/CMakeLists.txt:9-19](). This restructuring is essential for lifting raw binary analysis artifacts into clean, high-level structured control flow constructs (such as `if`, `while`, and `switch` statements) during decompilation.

---

## 1. ScopeGraph Abstraction and Infrastructure

The `ScopeGraph` is a view over LLVM IR where standard CFG edges are augmented with special edges: `scope_closer` edges (representing region exits) while `goto` edges are filtered out or treated specially [include/revng/RestructureCFG/ScopeGraphGraphTraits.h:82-122](). 

### Key Components

*   **`Scope<GraphType>`**: A wrapper struct that marks a graph pointer to be interpreted using `ScopeGraph` traits [include/revng/RestructureCFG/ScopeGraphGraphTraits.h:89-95]().
*   **`ScopeGraphBuilder`**: Manages the insertion and removal of `goto` blocks, `ScopeCloserMarker` calls, and `GotoBlockMarker` calls [include/revng/RestructureCFG/ScopeGraphUtils.h:37-59](), [lib/RestructureCFG/ScopeGraphUtils.cpp:28-109]().
*   **Marker Functions**: Uniquely tagged LLVM functions (`ScopeCloserMarker` and `GotoBlockMarker`) embedded into basic blocks as penultimate instructions to encode high-level control flow intent without altering native execution semantics [lib/RestructureCFG/ScopeGraphUtils.cpp:28-83]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        SGBuilder["ScopeGraphBuilder\n(include/revng/RestructureCFG/ScopeGraphUtils.h)"] --> ScopeCloser["ScopeCloserMarker Function\n(lib/RestructureCFG/ScopeGraphUtils.cpp)"]
        SGBuilder --> GotoBlock["GotoBlockMarker Function\n(lib/RestructureCFG/ScopeGraphUtils.cpp)"]
        ScopeTrait["Scope<BasicBlock *>\n(include/revng/RestructureCFG/ScopeGraphGraphTraits.h)"] --> Successors["detail::getScopeGraphSuccessors()\n(include/revng/RestructureCFG/ScopeGraphGraphTraits.h)"]
        ScopeTrait --> Predecessors["detail::getScopeGraphPredecessors()\n(include/revng/RestructureCFG/ScopeGraphGraphTraits.h)"]
    end

    Sources: include/revng/RestructureCFG/ScopeGraphGraphTraits.h:27-78, include/revng/RestructureCFG/ScopeGraphUtils.h:37-59, lib/RestructureCFG/ScopeGraphUtils.cpp:28-83
```

Sources: `include/revng/RestructureCFG/ScopeGraphGraphTraits.h:27-122()`, `include/revng/RestructureCFG/ScopeGraphUtils.h:37-59()`, `lib/RestructureCFG/ScopeGraphUtils.cpp:28-83()`

---

## 2. Generic Region Hierarchy (`GenericRegionInfo`)

Before full scope tree construction, `GenericRegionInfo` computes a hierarchical cycle structure over the CFG or `ScopeGraph` [lib/RestructureCFG/GenericRegionInfo.cpp:34-100](). It wraps LLVM's `GenericCycleInfo` analysis to partition basic blocks into nested regions [lib/RestructureCFG/GenericRegionInfo.cpp:34-100]().

### Data Structures

*   **`GenericRegion<NodeT>`**: Represents a set of basic blocks (`block_container`) and child regions (`child_container`) with a designated entry `Head` node [include/revng/RestructureCFG/GenericRegion.h:16-94]().
*   **`GenericRegionInfo`**: Computes top-level regions, maintains the tree hierarchy, and validates region heads via `RegionVisitor::isValidHead` [include/revng/RestructureCFG/GenericRegionInfo.h:18-63](), [lib/RestructureCFG/GenericRegionInfo.cpp:60-100]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        GRI["GenericRegionInfo<GraphT>\n(include/revng/RestructureCFG/GenericRegionInfo.h)"] --> GCI["GenericCycleInfo\n(lib/RestructureCFG/GenericRegionInfo.cpp)"]
        GRI --> Region["GenericRegion<NodeT>\n(include/revng/RestructureCFG/GenericRegion.h)"]
        Region --> Blocks["block_container (SmallSetVector)\n(include/revng/RestructureCFG/GenericRegion.h)"]
        Region --> Children["child_container (SmallSetVector)\n(include/revng/RestructureCFG/GenericRegion.h)"]
    end

    Sources: include/revng/RestructureCFG/GenericRegion.h:16-94, include/revng/RestructureCFG/GenericRegionInfo.h:18-63, lib/RestructureCFG/GenericRegionInfo.cpp:34-100
```

Sources: `include/revng/RestructureCFG/GenericRegion.h:16-94()`, `include/revng/RestructureCFG/GenericRegionInfo.h:18-63()`, `lib/RestructureCFG/GenericRegionInfo.cpp:34-203()`

---

## 3. DAGify Pass

The `DAGifyPassImpl` class transforms retreating edges (backedges forming loops) and abnormal (late) entries into explicit `goto` edges, effectively converting regions into directed acyclic graphs (DAGs) from a scope perspective [lib/RestructureCFG/DAGifyPass.cpp:23-101]().

### Implementation Workflow

1.  Instantiates `GenericRegionInfo` on the raw function CFG [lib/RestructureCFG/DAGifyPass.cpp:103-110]().
2.  Visits regions in a bottom-up post-order traversal [lib/RestructureCFG/DAGifyPass.cpp:118-125]().
3.  Identifies retreating edges relative to the region head and invokes `processRetreating()` to replace them with `goto` blocks via `ScopeGraphBuilder::makeGotoEdge` [lib/RestructureCFG/DAGifyPass.cpp:32-60](), [lib/RestructureCFG/DAGifyPass.cpp:148-164]().
4.  Normalizes abnormal entry nodes via `processAbnormalEntries()` [lib/RestructureCFG/DAGifyPass.cpp:64-101](), [lib/RestructureCFG/DAGifyPass.cpp:166-169]().

Sources: `lib/RestructureCFG/DAGifyPass.cpp:23-175()`

---

## 4. Enforce Single Exit Pass

The `EnforceSingleExitPassImpl` pass ensures that the `ScopeGraph` of a function has exactly one exit node, simplifying subsequent scope selection and region nesting passes [lib/RestructureCFG/EnforceSingleExitPass.cpp:57-62]().

### Exit Classification and Sink Creation

*   **Trivial Exits**: Basic blocks having no successors on the `ScopeGraph` [lib/RestructureCFG/EnforceSingleExitPass.cpp:69-75]().
*   **Non-Trivial Exits**: SCC components identified as infinite loops via `isInfiniteLoop()` [lib/RestructureCFG/EnforceSingleExitPass.cpp:77-107]().
*   **Sink Block Creation**: If no trivial exits exist, a new `sink_block` containing an `UnreachableInst` and a `new_entry_block` conditional branch wrapper are created [lib/RestructureCFG/EnforceSingleExitPass.cpp:122-150]().
*   **Scope Closer Injection**: All extra exits are connected to the chosen `OneTrueExit` via `ScopeGraphBuilder::addScopeCloser` [lib/RestructureCFG/EnforceSingleExitPass.cpp:158-173]().

Sources: `lib/RestructureCFG/EnforceSingleExitPass.cpp:19-176()`

---

## 5. Inline Divergent Scopes Pass

The `InlineDivergentScopesPass` resolves divergent control flow structures where conditional branches lead to paths with disparate exit targets, ensuring that scopes nest properly without crossing boundaries [lib/RestructureCFG/InlineDivergentScopesPass.cpp:1-189]().

*   **`PlaceHolderTargetManager`**: Manages temporary destination basic blocks during divergence analysis [lib/RestructureCFG/InlineDivergentScopesPass.cpp:28-43]().
*   **`DivergenceDescriptor`**: Encapsulates a conditional block, a set of divergent successors, and the divergent exit node [lib/RestructureCFG/InlineDivergentScopesPass.cpp:162-166]().
*   **`getReachablesFromSuccessor`**: Analyzes the depth-first successors from conditional branch targets to map reachable exits [lib/RestructureCFG/InlineDivergentScopesPass.cpp:131-156]().

Sources: `lib/RestructureCFG/InlineDivergentScopesPass.cpp:28-189()`

---

## 6. Select Scope Pass

The `SelectScopePassImpl` identifies scope boundaries between conditional nodes and their post-dominators, assigning scope IDs to candidate basic blocks [lib/RestructureCFG/SelectScopePass.cpp:77-83]().

### Key Operations

*   **Post-Dominator Tree Construction**: Utilizes `PostDomTreeOnView<BasicBlock, Scope>` over the `ScopeGraph` view [lib/RestructureCFG/SelectScopePass.cpp:79]().
*   **Scope Map Initialization**: Maps conditional branch successors to initial scope indices [lib/RestructureCFG/SelectScopePass.cpp:29-41]().
*   **`electMaxScopeID`**: Determines the appropriate scope ID for a candidate block by counting the frequencies of scope IDs among its predecessors [lib/RestructureCFG/SelectScopePass.cpp:46-74]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        Pass["SelectScopePassImpl\n(lib/RestructureCFG/SelectScopePass.cpp)"] --> PDT["PostDomTreeOnView<BasicBlock, Scope>\n(lib/RestructureCFG/SelectScopePass.cpp)"]
        Pass --> InitMap["initializeScopeMap()\n(lib/RestructureCFG/SelectScopePass.cpp)"]
        Pass --> Elect["electMaxScopeID()\n(lib/RestructureCFG/SelectScopePass.cpp)"]
        Pass --> SGBuild["ScopeGraphBuilder\n(lib/RestructureCFG/ScopeGraphUtils.h)"]
    end

    Sources: lib/RestructureCFG/SelectScopePass.cpp:29-170
```

Sources: `lib/RestructureCFG/SelectScopePass.cpp:29-170()`

---

# Page: Data Layout Analysis (Type Recovery)

# Data Layout Analysis (Type Recovery)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)

</details>



## Purpose and Scope

The Data Layout Analysis (DLA) subsystem is responsible for recovering high-level type information—such as structures, arrays, pointers, and scalar types—from low-level memory accesses in LLVM IR. By analyzing Scalar Evolution (`SCEV`) expressions, pointer arithmetic, and load/store instruction patterns across functions, DLA builds an abstract type system graph (`LayoutTypeSystem`) and refines it through a modular pipeline of middle-end transformation steps (`Step`). Finally, the recovered types are written back into the central binary model (`model::Binary`).

This page acts as a high-level parent overview of the DLA subsystem. For deep technical details, refer to the child pages:
- [DLA Frontend and Type System Graph](#7.1)
- [DLA Middleend Steps](#7.2)
- [DLA Backend and Model Update](#7.3)

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33]()

---

## Architecture and Pipeline Overview

The DLA subsystem processes LLVM modules to construct, optimize, and export data types. The pipeline flows from the frontend builder, which inspects IR instructions and SCEV expressions, through an iterative optimization middle-end using `StepManager`, and down to the backend model integration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputIR["LLVM IR Module"]
        Frontend["DLA Frontend"]
        TypeGraph["LayoutTypeSystem Graph"]
        Middleend["DLAStep Optimization Pipeline"]
        Backend["DLA Backend"]
        BinaryModel["model::Binary Type Models"]
    end

    subgraph "Code Entity Space"
        InputIR --> Frontend
        Frontend -->|"DLATypeSystemBuilder / SCEVBaseAddressExplorer"| TypeGraph
        TypeGraph --> Middleend
        Middleend -->|"StepManager / CollapseEqualitySCC / ArrangeAccessesHierarchically"| TypeGraph
        TypeGraph --> Backend
        Backend -->|"DLAMakeModelTypes / DLAUpdateModelTypes"| BinaryModel
    end
```
Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33](), [lib/DataLayoutAnalysis/DLATypeSystem.cpp:106-212](), [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140]()

---

## 7.1 DLA Frontend and Type System Graph

The DLA frontend initializes the type-recovery process by inspecting LLVM IR instructions and exploring memory access patterns. It translates memory operations into nodes and edges within a `LayoutTypeSystem` graph (`dla::LayoutTypeSystemNode`), where edges represent relationships such as equality (`LK_Equality`), instance containment (`LK_Instance`), and pointer indirection (`LK_Pointer`).

Key components include `DLATypeSystemBuilder`, which coordinates intra-procedural and inter-procedural type creation, and `SCEVBaseAddressExplorer`, which uses Scalar Evolution to track down base pointers and offsets of memory accesses.

For details, see [DLA Frontend and Type System Graph](#7.1).

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33](), [include/revng/DataLayoutAnalysis/DLATypeSystem.h:33-211]()

---

## 7.2 DLA Middleend Steps

Once the initial type graph is constructed, the DLA middleend executes a series of discrete optimization steps orchestrated by `StepManager` (`dla::StepManager`). Each step implements the `dla::Step` interface to analyze, mutate, or simplify the `LayoutTypeSystem`.

The pipeline executes passes such as strongly connected component (SCC) collapsing (`CollapseEqualitySCC`, `CollapseInstanceAtOffset0SCC`), backedge removal (`RemoveBackedges.cpp`), hierarchical access arrangement (`ArrangeAccessesHierarchically.cpp`), array compaction, and union resolution.

For details, see [DLA Middleend Steps](#7.2).

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-228](), [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140](), [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp:40-192]()

---

## 7.3 DLA Backend and Model Update

After the middleend pipeline has finalized the `LayoutTypeSystem` graph and resolved all structural ambiguities, the DLA backend translates the recovered layout nodes back into concrete types compatible with revng's central model system.

The backend components `DLAMakeModelTypes` and `DLAUpdateModelTypes` map layout nodes and field offsets to `model::Type` instances, updating the `model::Binary` representation so that subsequent decompilation stages and the C backend can emit accurate struct and array definitions.

For details, see [DLA Backend and Model Update](#7.3).

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33]()

---

# Page: DLA Frontend and Type System Graph

# DLA Frontend and Type System Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/DataLayoutAnalysis/DLALayouts.h](include/revng/DataLayoutAnalysis/DLALayouts.h)
- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp](lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp)
- [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h](lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h)
- [lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp](lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp](lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp](lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.cpp](lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h](lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h)
- [lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp](lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.cpp](lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.cpp)
- [lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.h](lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveInvalidStrideEdges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveInvalidStrideEdges.cpp)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)

</details>



## Purpose and Scope

The Data Layout Analysis (DLA) frontend is responsible for translating lowered LLVM IR modules into a unified, language-agnostic type system graph known as `dla::LayoutTypeSystem` (`[include/revng/DataLayoutAnalysis/DLATypeSystem.h]()`). The frontend extracts type hints, pointer relationships, function signatures, and memory access patterns from LLVM IR instructions, arguments, and `ScalarEvolution` (`llvm::ScalarEvolution`) expressions, establishing nodes and edges that represent memory layout constraints.

Sources: `[lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h()()`, `[lib/DataLayoutAnalysis/CMakeLists.txt]()`

---

## Architecture and Core Data Structures

The core orchestrator of the DLA frontend is `dla::DLATypeSystemLLVMBuilder` (`[lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h()()`), which interfaces between `llvm::Module` instances and the `model::Binary` type definitions (`[lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h()()`).

Key structures include:
* **`dla::LayoutTypeSystem`**: The underlying graph containing `dla::LayoutTypeSystemNode` elements and typed edges (`LK_Equality`, `LK_Instance`, `LK_Pointer`) (`[lib/DataLayoutAnalysis/DLATypeSystem.cpp()()`).
* **`dla::LayoutTypePtr`**: Encapsulates an `llvm::Value` (or function) alongside an optional field index (`[lib/DataLayoutAnalysis/DLATypeSystem.cpp()()`).
* **`dla::DLATypeSystemLLVMBuilder::VisitedMapT`**: A reverse map tracking `LayoutTypePtr` keys to `LayoutTypeSystemNode` pointers (`[lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h()()`).

### Diagram: DLA Frontend Architectural Components

```mermaid
graph TD
    sub:Module["llvm::Module"] --> builder["dla::DLATypeSystemLLVMBuilder"]
    sub:Binary["model::Binary"] --> builder
    builder --> ts["dla::LayoutTypeSystem"]
    builder --> vmap["dla::DLATypeSystemLLVMBuilder::VisitedValues"]
    builder --> instAdd["dla::DLATypeSystemLLVMBuilder::InstanceLinkAdder"]
    instAdd --> scevExp["SCEVBaseAddressExplorer"]
    ts --> ltsn["dla::LayoutTypeSystemNode"]
```
Sources: `[lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h()()`, `[lib/DataLayoutAnalysis/DLATypeSystem.cpp]()`

---

## Inter-Procedural Type Creation

Inter-procedural analysis links function boundaries across the LLVM module using model prototypes retrieved from `model::Binary` (`[lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp()()`).

### Implementation Details

1. **Segment Initialization**: `TSBuilder::initializeSegments` iterates over `Binary::Segments()` to create artificial nodes for each memory segment, setting their `VirtualSize()` and marking `NonScalar = true` (`[lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp()()`).
2. **Function Prototype Resolution**: `getFunctionPrototype` extracts either raw function definitions (`model::RawFunctionDefinition`) or C ABI function definitions (`model::CABIFunctionDefinition`) from `model::Binary` (`[lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp()()`).
3. **Equivalence Propagation**: When multiple functions share the same prototype, `DLATypeSystemLLVMBuilder::createInterproceduralTypes` inserts equality links (`dla::LayoutTypeSystem::addEqualityLink`) between their corresponding return types and argument layout nodes (`[lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp()()`).

Sources: `[lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp]()`

---

## Intra-Procedural Type Creation and SCEV Base Address Exploration

Intra-procedural analysis inspects instructions within basic blocks to discover how pointers are computed and dereferenced.

### SCEV Base Address Exploration

`SCEVBaseAddressExplorer::findBases` traverses `ScalarEvolution` expressions to identify base addresses for pointer operations (`[lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp()()`).
* **`isAlwaysAddress`**: Identifies expressions that unconditionally represent known objects (such as `llvm::GlobalVariable` segment globals), allowing `ptrtoint` casts to be seen through (`[lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp()()`).
* **`checkAddressOrTraverse`**: Dispatches on SCEV types (`scZeroExtend`, `scPtrToInt`, `scAddExpr`, etc.), unwrapping pointer casts while avoiding opaque call targets or unisolated functions (`[lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp()()`).

### Instance Link Construction

`DLATypeSystemLLVMBuilder::InstanceLinkAdder::addInstanceLink` connects base address nodes to pointer offset nodes using `dla::OffsetExpression` objects (`[lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp()()`). It handles:
* Constant byte offsets.
* Recurring loop expressions (`llvm::SCEVAddRecExpr`) to infer array strides and trip counts (`[lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp()()`).

### Diagram: SCEV and Instance Link Flow

```mermaid
graph TD
    val["llvm::Value PointerVal"] --> se["llvm::ScalarEvolution::getSCEV"]
    se --> baseExp["SCEVBaseAddressExplorer::findBases"]
    baseExp --> baseScev["Base Addr SCEV"]
    baseScev --> ila["InstanceLinkAdder::addInstanceLink"]
    ila --> offExpr["dla::OffsetExpression"]
    offExpr --> tsNode["dla::LayoutTypeSystemNode Src/Tgt"]
```
Sources: `[lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp()()`, `[lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp]()`

---

# Page: DLA Middleend Steps

# DLA Middleend Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/CompactCompatibleArrays.cpp](lib/DataLayoutAnalysis/Middleend/CompactCompatibleArrays.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [lib/DataLayoutAnalysis/Middleend/ResolveLeafUnions.cpp](lib/DataLayoutAnalysis/Middleend/ResolveLeafUnions.cpp)
- [lib/DataLayoutAnalysis/Middleend/SimplifyInstanceAtOffset0.cpp](lib/DataLayoutAnalysis/Middleend/SimplifyInstanceAtOffset0.cpp)
- [share/revng/test/tests/analysis/Decompilation/clang/linked-lists.c.filecheck](share/revng/test/tests/analysis/Decompilation/clang/linked-lists.c.filecheck)
- [share/revng/test/tests/analysis/Decompilation/clang/linked-lists.c.model.yml](share/revng/test/tests/analysis/Decompilation/clang/linked-lists.c.model.yml)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)

</details>



## Purpose and Scope
This page documents the middleend pipeline of revng's Data Layout Analysis (DLA) subsystem, implemented as a sequence of discrete optimization and graph transformation steps (`dla::Step`) managed by `dla::StepManager` [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-57](). These steps transform the raw `dla::LayoutTypeSystem` graph built by the DLA frontend into a clean, hierarchical type graph suitable for code generation and model integration.

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-57]()

---

## 1. Pipeline Architecture: `Step` and `StepManager`

The DLA middleend executes transformations via discrete units of work inheriting from the `dla::Step` abstract base class [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-57](). Each step declares its unique identifier, dependencies on other steps, and which prior steps it invalidates [lib/DataLayoutAnalysis/Middleend/DLAStep.h:32-57](). 

The `dla::StepManager` class orchestrates the execution schedule, verifying dependencies and recording DOT graph dump artifacts at each phase when debugging is enabled [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140]().

```mermaid
graph TD
    SM["dla::StepManager"] --> Add["StepManager::addSupplier"]
    SM --> Run["StepManager::run"]
    Run --> StepExec["Step::runOnTypeSystem"]
    StepExec --> Dump["LayoutTypeSystem::dumpDotOnFile"]

    subgraph "Code Entities"
    SM
    Add
    Run
    StepExec
    Dump
    end
```
*Figure 1: Bridge from Pipeline Orchestration to Code Entities.*

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-57](), [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140]()

---

## 2. Strongly Connected Component (SCC) Collapse and Simplification

Before layout hierarchies can be organized, cycles representing type equivalence or trivial identity mappings must be collapsed.

### Equality and Offset-Zero SCC Collapse
* `dla::CollapseEqualitySCC`: Collapses strongly connected components formed exclusively by equality links (`TypeLinkTag::LK_Equality`), merging equivalent nodes into a single representative [lib/DataLayoutAnalysis/Middleend/DLAStep.h:63-74]().
* `dla::CollapseInstanceAtOffset0SCC`: Collapses strongly connected components formed by instance edges at offset 0 (`isInstanceOff0`) [lib/DataLayoutAnalysis/Middleend/DLAStep.h:76-89](), [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp:36-39]().

### Instance Simplification
* `dla::SimplifyInstanceAtOffset0`: Traverses the instance graph in post-order to evaluate if nested types linked via offset-0 instance edges can be absorbed into their parent node [lib/DataLayoutAnalysis/Middleend/SimplifyInstanceAtOffset0.cpp:173-204](). It checks reachability via `ReachabilityCache` to ensure no size conflicts or illegal pointer escalations occur [lib/DataLayoutAnalysis/Middleend/SimplifyInstanceAtOffset0.cpp:49-102]().

```mermaid
graph TD
    NodeA["LayoutTypeSystemNode A"] -->|LK_Equality| NodeB["LayoutTypeSystemNode B"]
    NodeB -->|LK_Equality| NodeA
    CollapseEqualitySCC["dla::CollapseEqualitySCC"] -->|merges| NodeA
    
    subgraph "Code Entities"
    CollapseEqualitySCC
    NodeA
    NodeB
    end
```
*Figure 2: CollapseEqualitySCC mapping to code entities.*

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:63-109](), [lib/DataLayoutAnalysis/Middleend/SimplifyInstanceAtOffset0.cpp:49-204]()

---

## 3. Backedge Removal and Graph Canonicalization

Cycles that span across different logical type components (such as recursive structures or imperfect type graphs) must have their cyclic edges pruned to restore a Directed Acyclic Graph (DAG) structure for tree reconstruction.

* `dla::removeBackedgesFromSCC`: Implemented in `RemoveBackedges.cpp`, this function partitions nodes into equivalence classes based on SCC node views (`InstanceOffsetZeroWithInstanceBackedge`) and performs depth-first traversals to identify and strip back-edges that create mixed loops [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp:36-132]().

```mermaid
graph TD
    RootNode["dla::LayoutTypeSystemNode Root"] -->|SCCNodeView| SubNode["dla::LayoutTypeSystemNode Sub"]
    SubNode -->|Backedge| RootNode
    RemBack["dla::removeBackedgesFromSCC"] -->|cuts backedge| SubNode

    subgraph "Code Entities"
    RootNode
    SubNode
    RemBack
    end
```
*Figure 3: Backedge removal architecture.*

Sources: [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp:36-132]()

---

## 4. Access Arrangement and Component Analysis

Once cycles are removed, the graph is analyzed to compute member access boundaries and non-interfering sub-components.

* `dla::ArrangeAccessesHierarchically`: Pushes down or restructures instance edges and offset expressions to establish a clean hierarchy of accesses [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp:1-40](). It evaluates edge properties like `hasStridedParent`, `hasAnotherParent`, and `hasPointerParent` to determine whether child nodes are fixed or volatile [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp:31-110]().
* `dla::ComputeNonInterferingComponents`: Iterates through type nodes in post-order to group member accesses into non-interfering component sets, enabling field overlapping or union detection [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp:27-98]().

Sources: [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp:1-110](), [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp:27-98]()

---

## 5. Array Compaction and Child Collapse

Repetitive strided accesses are condensed into proper array types, and redundant single-child nodes are eliminated.

* `dla::CompactCompatibleArrays`: Gathers strided instance edges, computes `CompactedArrayInfo` (including start/end offsets, strides, and slack), and attempts to shift and merge adjacent compatible arrays into unified array definitions [lib/DataLayoutAnalysis/Middleend/CompactCompatibleArrays.cpp:79-140]().
* `dla::CollapseSingleChild`: Iterates over nodes containing a single non-strided child at offset 0 and merges them if their sizes match and no circular pointer violations exist [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp:22-133]().

Sources: [lib/DataLayoutAnalysis/Middleend/CompactCompatibleArrays.cpp:79-140](), [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp:22-133]()

---

## 6. Union Resolution and Finalization

The final middleend phases resolve remaining ambiguities, such as overlapping fields (unions) and pointer union pointees.

* `dla::MergePointeesOfPointerUnion`: Merges pointee nodes when multiple pointers share layout targets under pointer unions [lib/DataLayoutAnalysis/Middleend/DLAStep.h:203-225]().
* `dla::ResolveLeafUnions`: Resolves overlapping leaf accesses into C-compatible `union` constructs [lib/DataLayoutAnalysis/CMakeLists.txt:27-27]().

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:203-225](), [lib/DataLayoutAnalysis/CMakeLists.txt:27-27]()

---

# Page: DLA Backend and Model Update

# DLA Backend and Model Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/DataLayoutAnalysis/DLALayouts.h](include/revng/DataLayoutAnalysis/DLALayouts.h)
- [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp](lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp)
- [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h](lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h)
- [lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp](lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp](lib/DataLayoutAnalysis/Frontend/DLACreateInterProceduralTypes.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp](lib/DataLayoutAnalysis/Frontend/DLACreateIntraProceduralTypes.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.cpp](lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.cpp)
- [lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h](lib/DataLayoutAnalysis/Frontend/DLATypeSystemBuilder.h)
- [lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp](lib/DataLayoutAnalysis/Frontend/SCEVBaseAddressExplorer.cpp)
- [lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.cpp](lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.cpp)
- [lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.h](lib/DataLayoutAnalysis/Middleend/FieldSizeComputation.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveInvalidStrideEdges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveInvalidStrideEdges.cpp)

</details>



## Purpose and Scope
This page details the Data Layout Analysis (DLA) backend and model update subsystem in `revng`. The DLA backend is responsible for translating the optimized `LayoutTypeSystem` graph—produced by the DLA frontend and middle-end—back into high-level revng model definitions (`model::Binary`). Specifically, it implements `makeModelTypes` [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:22-24]() to materialize structural types, unions, and scalars, and uses update functions such as `updateFuncSignatures` [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:28-30]() and `updateSegmentsTypes` [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:36-39]() to write these recovered types back into the persistent binary model (`model::Binary`).

---

## 1. Model Generation via `DLAMakeModelTypes`

The translation from the DLA internal type representation to revng's persistent model format is orchestrated by `makeModelTypes` [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:22-24](). Because DLA groups LLVM values into equivalence classes using `dla::EqClasses`, multiple distinct analysis nodes may share the same final recovered type. 

### Key Data Structures and Functions
* `dla::NodeToUpcastableTypeMap`: Wraps equivalence class IDs of `dla::LayoutTypeSystemNode` items and maps them directly to `model::UpcastableType` instances [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp:81-112]().
* `makeStructWrapper`: Constructs a single-field struct wrapper around a primitive or subtype at a specific offset [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp:36-61]().
* `makeStructOrUnion`: Inspects a `dla::LayoutTypeSystemNode` (`LTSN`) and instantiates either a `model::StructDefinition` or a `model::UnionDefinition` inside the model based on graph topology [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp:138-164]().

```mermaid
graph TD
    TS["dla::LayoutTypeSystem"] -->|getEqClasses| EQ["dla::VectEqClasses"]
    EQ -->|NodeToUpcastableTypeMap| MAP["dla::NodeToUpcastableTypeMap"]
    MAP -->|makeModelTypes| MAKE["dla::makeModelTypes"]
    MAKE -->|makeStructOrUnion| STRUCT["model::StructDefinition"]
    MAKE -->|makeStructOrUnion| UNION["model::UnionDefinition"]
    MAKE -->|Returns TypeMapT| TM["TypeMapT (std::map<LayoutTypePtr, UpcastableType>)"]

    subcode [Code Entity Space]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Sources: `lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.cpp:81-164](), [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:15-24]()*

---

## 2. Updating Function Signatures and Stack Layouts

Once the raw type map (`TypeMapT`) is generated, the backend must apply these types to functions (`model::RawFunctionDefinition` and `model::CABIFunctionDefinition`) and memory regions. This is handled by `updateFuncSignatures` [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:28-30]() and implemented extensively in `lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp`.

### Argument and Return Type Upgrades
* `canBeUpgraded`: Checks if an existing model type is a generic or pointer-or-number primitive eligible for refinement [lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp:53-55]().
* `updateArgumentTypes`: Iterates over function parameters and stack argument structs (`StackArgumentsType`), injecting recovered fields into stack structs or wrapping primitive register arguments into pointer types pointing to the DLA-recovered layouts [lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp:71-170]().

```mermaid
graph TD
    TM["TypeMapT (DLATypes)"] -->|updateFuncSignatures| UFS["dla::updateFuncSignatures"]
    UFS -->|updateArgumentTypes| UAT["Update Raw/CABI Function Arguments"]
    UAT -->|StackArgument Check| STACK["model::StackArgumentsType / StructField"]
    UAT -->|RegisterArgument Check| REG["model::PointerType::make"]
    REG -->|Modifies ModelPrototype| MODEL["model::Binary"]

    subcode [Code Entity Space]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Sources: `lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:28-30](), [lib/DataLayoutAnalysis/Backend/DLAUpdateModelTypes.cpp:50-170]()*

---

## 3. Segment Type Updates

In addition to function signatures, DLA recovers memory structures residing in binary segments (e.g., `.data`, `.bss`). The `updateSegmentsTypes` function processes these memory layout discoveries [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:36-39]().

### Mechanism
* Tracks updated memory segments using a `std::set<MetaAddress>` (`UpdatedSegments`) to ensure segments whose getters are duplicated across multiple LLVM modules are only populated once [lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:36-39]().
* Maps recovered layout nodes back to segment offsets, populating struct fields within the corresponding `model::Segment` definitions inside `model::Binary`.

*Sources: `lib/DataLayoutAnalysis/Backend/DLAMakeModelTypes.h:36-39]()*

---

# Page: Clift MLIR Dialect and C Backend

# Clift MLIR Dialect and C Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)

</details>



This page provides a high-level overview of the Clift MLIR dialect, its core transformations, and the C emission backend used in revng to bridge binary analysis representations and structured C code. Detailed technical breakdowns are delegated to child pages.

For dialect registration, dialect traits, and interface roles, see [Clift Dialect Overview](#8.1). For details on operations, types, attributes, and model type import (`ClifterImpl`), see [Clift Operations, Types and Attributes](#8.2). For legalization, expression optimization, and radix deduction passes, see [Clift Transformations](#8.3).

## Big Picture: From Model to Clift and C Code

The Clift dialect acts as an intermediate representation layer that sits between revng's model system (`model::Binary`) and the C emission backend (`CliftToCEmitter`). The process involves importing models, lowering operations, applying MLIR optimization and legalization passes, and finally emitting C source code tokens.

Diagram: Clift Pipeline Component Association
```mermaid
flowchart TD
    BinaryModel["model::Binary"] --> ClifterImpl["revng::clifter::ClifterImpl"]
    ClifterImpl --> CliftModule["mlir::ModuleOp (CliftDialect)"]
    CliftModule --> CliftTransforms["clift::ImmediateRadixDeductionPass & Legalization"]
    CliftTransforms --> CBackend["revng::clifter::CliftToCEmitter"]
    CBackend --> CCodeOutput["ptml::CTokenEmitter"]

    subgraph "Code Entity Space"
        ClifterImpl
        CliftModule
        CliftTransforms
        CBackend
    end
```
Sources:
- [lib/Clifter/Clifter.cpp:116-159]()
- [lib/CliftEmitC/CBackend.cpp:70-83]()
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp:140-153]()

---

## Clift Dialect Overview

The Clift dialect is a custom MLIR dialect designed to model C language constructs directly within MLIR. It provides module-level operations (`clift.func`, `clift.global`), structured control flow, and expression representations that mirror valid C semantics.

For comprehensive details on dialect initialization, context creation (`clift::makeContext`), and operation traits, see [Clift Dialect Overview](#8.1).

Sources:
- [lib/Clift/Clift.cpp:16-27]()
- [include/revng/Clift/Clift.td:135-155]()

---

## Clift Operations, Types and Attributes

Clift defines a rich type system (`IntegerType`, `PointerType`, `ArrayType`, `DefinedType`) that maps closely to C data types. Operations are divided into top-level constructs, statement regions, and side-effect-managed expressions. Attributes store structured type metadata (such as structs, unions, and enums) imported from binary models via `CliftImportModel`.

For a full catalog of operations, type constraints, attributes, and model import procedures, see [Clift Operations, Types and Attributes](#8.2).

Sources:
- [include/revng/Clift/Clift.td:27-114]()
- [lib/Clifter/Clifter.cpp:120-146]()

---

## Clift Transformations

Before emitting C code, Clift representations undergo multiple MLIR-based passes. These include lowering from LLVM IR (`ClifterImpl`), expression optimizations (e.g., De Morgan rewrites, arithmetic simplifications), pointer-size legalization, and radix deduction for literals.

Diagram: Clift Transformation Passes
```mermaid
flowchart TD
    InputIR["Clift Input Module"] --> RadixPass["ImmediateRadixDeductionPass"]
    RadixPass --> LegalizationPass["CliftLegalization / PointerResizePattern"]
    LegalizationPass --> ExprPass["CliftOptimizeExpressions"]
    ExprPass --> OutputIR["Optimized Clift Module"]

    subgraph "Pass Classes in Code"
        RadixPass --> ImmediateRadixDeductionPass["ImmediateRadixDeductionPass"]
        ExprPass --> RewritePatterns["TypePunnedReadPattern & TypePunnedWritePattern"]
    end
```
Sources:
- [lib/CliftTransforms/Legalization.cpp:95-168]()
- [lib/CliftTransforms/Expressions.cpp:84-147]()
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp:140-153]()

For detailed documentation on rewrite patterns, optimization logic, and pass pipelines, see [Clift Transformations](#8.3).

---

## C Emission Backend

The C emission backend (`CliftToCEmitter`) traverses the legalized and optimized Clift MLIR structures to generate C source code and PTML markup. It handles operator precedence (`OperatorPrecedence`), intrinsic macro generation (`emitIntrinsicMacro`), and C semantics verification (`verifyCSemantics`).

Sources:
- [lib/CliftEmitC/CBackend.cpp:70-142]()
- [lib/CliftEmitC/CSemantics.cpp:153-155]()

---

# Page: Clift Dialect Overview

# Clift Dialect Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Clift.h](include/revng/Clift/Clift.h)
- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/Clift/CliftOpHelpers.h](include/revng/Clift/CliftOpHelpers.h)
- [include/revng/Clift/CliftOpInterfaces.h](include/revng/Clift/CliftOpInterfaces.h)
- [include/revng/Clift/CliftOpInterfaces.td](include/revng/Clift/CliftOpInterfaces.td)
- [include/revng/Clift/CliftOpInterfacesBasic.td](include/revng/Clift/CliftOpInterfacesBasic.td)
- [include/revng/Clift/CliftOpInterfacesControlFlow.td](include/revng/Clift/CliftOpInterfacesControlFlow.td)
- [include/revng/Clift/CliftOpInterfacesExpr.td](include/revng/Clift/CliftOpInterfacesExpr.td)
- [include/revng/Clift/CliftOpInterfacesJump.td](include/revng/Clift/CliftOpInterfacesJump.td)
- [include/revng/Clift/CliftOpInterfacesLabel.td](include/revng/Clift/CliftOpInterfacesLabel.td)
- [include/revng/Clift/CliftOpTraits.h](include/revng/Clift/CliftOpTraits.h)
- [include/revng/Clift/CliftOpTraits.td](include/revng/Clift/CliftOpTraits.td)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [include/revng/PipeboxCommon/CliftContainers.h](include/revng/PipeboxCommon/CliftContainers.h)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/Clift/CliftOpHelpers.cpp](lib/Clift/CliftOpHelpers.cpp)
- [lib/Clift/CliftOpInterfaces.cpp](lib/Clift/CliftOpInterfaces.cpp)
- [lib/Clift/CliftOpTraits.cpp](lib/Clift/CliftOpTraits.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftPipes/Clifter.cpp](lib/CliftPipes/Clifter.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/CliftTransforms/Statements.cpp](lib/CliftTransforms/Statements.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)
- [tests/filecheck/clift/expression-rewrites/assign-type-punned-discarded.mlir](tests/filecheck/clift/expression-rewrites/assign-type-punned-discarded.mlir)
- [tests/filecheck/clift/expression-rewrites/assign-type-punned-read.mlir](tests/filecheck/clift/expression-rewrites/assign-type-punned-read.mlir)
- [tests/filecheck/clift/operations/do-while-with-struct-condition.mlir](tests/filecheck/clift/operations/do-while-with-struct-condition.mlir)
- [tests/filecheck/clift/operations/do-while-without-condition.mlir](tests/filecheck/clift/operations/do-while-without-condition.mlir)
- [tests/filecheck/clift/operations/for-with-struct-condition.mlir](tests/filecheck/clift/operations/for-with-struct-condition.mlir)
- [tests/filecheck/clift/operations/if-with-struct-condition.mlir](tests/filecheck/clift/operations/if-with-struct-condition.mlir)
- [tests/filecheck/clift/operations/if-without-condition.mlir](tests/filecheck/clift/operations/if-without-condition.mlir)
- [tests/filecheck/clift/operations/switch-without-condition.mlir](tests/filecheck/clift/operations/switch-without-condition.mlir)
- [tests/filecheck/clift/operations/while-with-struct-condition.mlir](tests/filecheck/clift/operations/while-with-struct-condition.mlir)
- [tests/filecheck/clift/operations/while-without-condition.mlir](tests/filecheck/clift/operations/while-without-condition.mlir)

</details>



## Purpose and Scope

This document details the **Clift** MLIR dialect (`clift`), which serves as the high-level intermediate representation in revng's decompilation pipeline. Clift (C-like IR Transformation) bridges the gap between canonicalized LLVM IR and final C code generation by providing structured, C-like MLIR operations, types, and traits that map directly to the `model::Binary` type system and C semantics.

---

## Dialect Registration and Context Initialization

The Clift dialect is registered within an `mlir::MLIRContext` through helper functions that establish the dialect registry and configure execution environments without multi-threading overhead to ensure deterministic pipeline processing.

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
    makeContext["clift::makeContext<br/>lib/Clift/Clift.cpp:16-27"]
    DialectRegistry["mlir::DialectRegistry<br/>lib/Clift/Clift.cpp:18-22"]
    CliftDialect["clift::CliftDialect<br/>lib/Clift/Clift.cpp:20"]
    registerOperations["CliftDialect::registerOperations<br/>lib/Clift/Clift.cpp:124-129"]
    
    makeContext --> DialectRegistry
    DialectRegistry --> CliftDialect
    CliftDialect --> registerOperations
```

The context factory disables MLIR multi-threading (`mlir::MLIRContext::Threading::DISABLED`) and pre-loads `clift::CliftDialect`. Operation registration is driven by TableGen-generated lists integrated via `CliftDialect::registerOperations()`.

Sources: `[lib/Clift/Clift.cpp:16-27](), [lib/Clift/Clift.cpp:124-129]()`

---

## Op Interfaces and Traits

Clift operations implement core MLIR interfaces and custom Clift-specific traits defined in TableGen files. These interfaces govern how statements, expressions, and global objects interact within regions.

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
    GlobalOpInterface["clift::GlobalOpInterface<br/>include/revng/Clift/CliftOpInterfacesBasic.td:16-35"]
    StatementOpInterface["clift::StatementOpInterface<br/>include/revng/Clift/CliftOpInterfacesBasic.td:37-90"]
    ExpressionOpInterface["clift::ExpressionOpInterface<br/>include/revng/Clift/CliftOpInterfacesBasic.td:92-148"]
    StatementRegionOpInterface["clift::StatementRegionOpInterface<br/>include/revng/Clift/CliftOpInterfacesBasic.td:150-181"]
    ExpressionRegionOpInterface["clift::ExpressionRegionOpInterface<br/>include/revng/Clift/CliftOpInterfacesBasic.td:183-199"]
    
    GlobalOpInterface -->|"extends"| Symbol["mlir::Symbol"]
    StatementOpInterface -->|"provides"| isIndirectlyNoFallthrough["isIndirectlyNoFallthrough"]
    ExpressionOpInterface -->|"provides"| isLvalueExpression["isLvalueExpression"]
    StatementRegionOpInterface -->|"exposes"| StatementRegions["Statement Regions"]
    ExpressionRegionOpInterface -->|"exposes"| ExpressionRegions["Expression Regions"]
```

### Key Interfaces
- **`GlobalOpInterface`**: Implemented by module-level symbols (`clift.func`, global variables), exposing `getType()` and `getHandle()` (`[include/revng/Clift/CliftOpInterfacesBasic.td:16-35]()`).
- **`StatementOpInterface`**: Common interface for statement operations, defining fallthrough classification (`isIndirectlyNoFallthrough`) and block-argument variable lookup (`[include/revng/Clift/CliftOpInterfacesBasic.td:37-90]()`).
- **`ExpressionOpInterface`**: Implemented by computations and yields (`clift.expr`, `clift.imm`, etc.), providing lvalue classification (`isLvalueExpression`) and conversion flags (`[include/revng/Clift/CliftOpInterfacesBasic.td:92-148]()`).
- **`StatementRegionOpInterface` & `ExpressionRegionOpInterface`**: Manage nested regions containing statements and expressions respectively (`[include/revng/Clift/CliftOpInterfacesBasic.td:150-199]()`).

Sources: `[include/revng/Clift/CliftOpInterfacesBasic.td:16-199]()`

---

## Role in the Pipeline and Containers

Clift modules and functions are managed inside pipeline containers (`revng::pypeline`) that handle serialization, deserialization via MLIR bytecode, and memory disposal.

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
    CliftModuleContainer["revng::pypeline::CliftModuleContainer<br/>include/revng/PipeboxCommon/CliftContainers.h:113-189"]
    CliftFunctionContainer["revng::pypeline::CliftFunctionContainer<br/>include/revng/PipeboxCommon/CliftContainers.h:99-105"]
    CliftSingleTypeContainer["revng::pypeline::CliftSingleTypeContainer<br/>include/revng/PipeboxCommon/CliftContainers.h:106-112"]
    CliftMultiObjectContainerBase["revng::pypeline::detail::CliftMultiObjectContainerBase<br/>include/revng/PipeboxCommon/CliftContainers.h:23-95"]
    
    CliftFunctionContainer -->|"inherits"| CliftMultiObjectContainerBase
    CliftSingleTypeContainer -->|"inherits"| CliftMultiObjectContainerBase
    CliftModuleContainer -->|"manages"| ModuleOp["mlir::ModuleOp"]
    CliftMultiObjectContainerBase -->|"deserializes via"| parseSourceString["mlir::parseSourceString"]
```

### Container Types
- **`CliftModuleContainer`**: Stores a single monolithic Clift module representing a binary model translation (`[include/revng/PipeboxCommon/CliftContainers.h:113-189]()`).
- **`CliftFunctionContainer`**: Manages partitioned per-function Clift MLIR modules mapped by `ObjectID` (`[include/revng/PipeboxCommon/CliftContainers.h:99-105]()`).
- **`CliftSingleTypeContainer`**: Manages granular type definition modules (`[include/revng/PipeboxCommon/CliftContainers.h:106-112]()`).

Sources: `[include/revng/PipeboxCommon/CliftContainers.h:23-191]()`

---

## Semantic Verification

Before emitting C code, Clift IR passes through semantic verification (`clift::verifyCSemantics`) to ensure that operations conform strictly to target constraints such as pointer sizes, integer promotions, signedness matching, and canonical boolean types.

```mermaid
graph TB
    subCodeSpace ["Code Entity Space"]
    verifyCSemantics["clift::verifyCSemantics<br/>lib/CliftEmitC/CSemantics.cpp:153-155"]
    CVerifier["clift::<anonymous>::CVerifier<br/>lib/CliftEmitC/CSemantics.cpp:34-149"]
    ModuleVisitor["clift::ModuleVisitor<CVerifier><br/>lib/Clift/ModuleVisitor.h"]
    visitNestedOp["CVerifier::visitNestedOp<br/>lib/CliftEmitC/CSemantics.cpp:38-74"]
    
    verifyCSemantics --> CVerifier
    CVerifier -->|"inherits"| ModuleVisitor
    CVerifier --> visitNestedOp
    visitNestedOp -->|"checks"| PointerOperationType["getPointerOperationType<br/>lib/CliftEmitC/CSemantics.cpp:12-32"]
```

### Verification Checks in `CVerifier`
- **Pointer Representation**: Verifies that pointer operations (`PtrAddOp`, `PtrSubOp`, `IndirectionOp`) respect the target `CDataModel` pointer size (`[lib/CliftEmitC/CSemantics.cpp:43-48]()`).
- **Integer Promotion**: Detects operations causing unintended integer promotions or unrepresentable types under the target data model (`[lib/CliftEmitC/CSemantics.cpp:50-60]()`).
- **Signedness Consistency**: Checks whether operations (`ShrOp`, `UDivOp`, `SCmpLtOp`) match the signedness of their operands (`[lib/CliftEmitC/CSemantics.cpp:116-136]()`).

Sources: `[lib/CliftEmitC/CSemantics.cpp:34-155]()`

---

# Page: Clift Operations, Types and Attributes

# Clift Operations, Types and Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/CliftAttributes.h](include/revng/Clift/CliftAttributes.h)
- [include/revng/Clift/CliftAttributes.td](include/revng/Clift/CliftAttributes.td)
- [include/revng/Clift/CliftDialect.h](include/revng/Clift/CliftDialect.h)
- [include/revng/Clift/CliftDialect.td](include/revng/Clift/CliftDialect.td)
- [include/revng/Clift/CliftMutableStringAttr.h](include/revng/Clift/CliftMutableStringAttr.h)
- [include/revng/Clift/CliftTypes.h](include/revng/Clift/CliftTypes.h)
- [include/revng/Clift/CliftTypes.td](include/revng/Clift/CliftTypes.td)
- [include/revng/Clift/LocationAddresses.h](include/revng/Clift/LocationAddresses.h)
- [include/revng/CliftImportModel/CAttributeListBuilder.h](include/revng/CliftImportModel/CAttributeListBuilder.h)
- [include/revng/CliftImportModel/ImportModel.h](include/revng/CliftImportModel/ImportModel.h)
- [include/revng/PTML/CAttributes.h](include/revng/PTML/CAttributes.h)
- [include/revng/PipeboxCommon/ObjectID.h](include/revng/PipeboxCommon/ObjectID.h)
- [include/revng/Support/IntegerSerialization.h](include/revng/Support/IntegerSerialization.h)
- [lib/Clift/CliftAttributes.cpp](lib/Clift/CliftAttributes.cpp)
- [lib/Clift/CliftDialect.cpp](lib/Clift/CliftDialect.cpp)
- [lib/Clift/CliftTypes.cpp](lib/Clift/CliftTypes.cpp)
- [lib/CliftImportModel/CMakeLists.txt](lib/CliftImportModel/CMakeLists.txt)
- [lib/CliftImportModel/ImportDescriptiveInfo.cpp](lib/CliftImportModel/ImportDescriptiveInfo.cpp)
- [lib/CliftImportModel/ImportTypes.cpp](lib/CliftImportModel/ImportTypes.cpp)
- [lib/CliftImportModel/Verify.cpp](lib/CliftImportModel/Verify.cpp)
- [lib/Model/Importer/Binary/FindMissingTypes.h](lib/Model/Importer/Binary/FindMissingTypes.h)

</details>



## Purpose and Scope

This page provides full technical documentation for the operations, type system, attributes, and model import mechanisms of the `Clift` MLIR dialect in `revng`. It details how Clift represents C-like constructs (expressions, statements, control flow, user-defined types, and attributes) and explains how `CliftImportModel` bridges binary analysis models (`model::Binary`) into the Clift dialect representation.

Sources: [include/revng/CliftImportModel/ImportModel.h:16-83](), [include/revng/Clift/CliftTypes.td:1-225]()

---

## 1. Type System

### Type Hierarchy

The Clift type system implements types corresponding directly to C language types. All value types implement the `ValueType` interface, which provides common methods for querying and manipulating type properties like const-qualification and byte sizes [include/revng/Clift/CliftTypes.td:14-56]().

Title: Clift Type System Architecture and Code Mapping
```mermaid
classDiagram
    class ValueType {
        <<MLIRInterface>>
        +isConst()
        +getByteSize()
        +addConst()
        +removeConst()
    }
    
    class AliasableType {
        <<MLIRInterface>>
        +getAlias()
    }
    
    class Clift_VoidType {
        +bool is_const
    }
    
    class Clift_IntegerType {
        +IntegerKind kind
        +uint64_t size
        +bool is_const
    }
    
    class Clift_PointerType {
        +mlir::Type pointee_type
        +uint64_t pointer_size
        +bool is_const
    }
    
    class Clift_ArrayType {
        +mlir::Type element_type
        +uint64_t elements_count
    }
    
    class Clift_EnumType {
        +EnumAttr definition
        +bool is_const
    }

    ValueType <|.. Clift_VoidType : implements
    ValueType <|.. Clift_IntegerType : implements
    ValueType <|.. Clift_PointerType : implements
    ValueType <|.. Clift_ArrayType : implements
    ValueType <|.. Clift_EnumType : implements
    
    AliasableType <|.. Clift_VoidType : implements
    AliasableType <|.. Clift_IntegerType : implements
    AliasableType <|.. Clift_EnumType : implements

    class CliftTypesCPP {
        <<SourceFile>>
        +lib/Clift/CliftTypes.cpp
    }
    class CliftTypesTD {
        <<TableGen>>
        +include/revng/Clift/CliftTypes.td
    }
    
    CliftTypesTD --> Clift_IntegerType : defines
    CliftTypesCPP --> Clift_IntegerType : implements
```
Sources: [include/revng/Clift/CliftTypes.td:14-185](), [lib/Clift/CliftTypes.cpp:131-228]()

### Concrete Types and Operations

- **VoidType**: Represents `void` with an optional const qualifier [include/revng/Clift/CliftTypes.td:27-46](), [lib/Clift/CliftTypes.cpp:133-170]().
- **IntegerType**: Represents signed, unsigned, generic, pointer-or-number, or number integers of arbitrary bit sizes [include/revng/Clift/CliftTypes.td:48-79](), [lib/Clift/CliftTypes.cpp:174-228]().
- **FloatType**: Represents floating-point types of given sizes [include/revng/Clift/CliftTypes.td:81-105]().
- **PointerType**: Represents pointer types holding a pointee type and pointer byte size [include/revng/Clift/CliftTypes.td:107-137]().
- **ArrayType**: Represents fixed-size C arrays [include/revng/Clift/CliftTypes.td:139-166]().
- **EnumType**: Wraps an `EnumAttr` definition representing enumerated types [include/revng/Clift/CliftTypes.td:168-224]().

Clift provides helper utilities in `clift` namespace for unwrapping typedefs, managing CV-qualifiers, and querying type properties [include/revng/Clift/CliftTypes.h:28-175]():
- `decomposeTypedef(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:36-36]()
- `unwrapTypedefs(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:40-40]()
- `collapseTypedefs(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:50-50]()
- `isConst(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:111-111]()
- `addConst(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:115-115]()
- `removeConst(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:126-126]()
- `equivalent(mlir::Type Lhs, mlir::Type Rhs)` [include/revng/Clift/CliftTypes.h:136-136]()
- `getObjectSize(mlir::Type Type)` [include/revng/Clift/CliftTypes.h:148-148]()

Sources: [include/revng/Clift/CliftTypes.td:27-224](), [include/revng/Clift/CliftTypes.h:28-175](), [lib/Clift/CliftTypes.cpp:131-228]()

---

## 2. Attributes and C-Attribute Builders

Clift defines custom attributes to store rich metadata, such as type definitions, field information, and C-style attributes (`__attribute__((...))`).

### Key Attribute Structures

- **MutableStringAttr**: An attribute whose underlying string value can be mutated in-place, backing names and comments [lib/Clift/CliftAttributes.cpp:60-125]().
- **ClassAttrImpl / StructAttr**: Manages structured class/struct definitions with fields, sizes, and mutability flags [include/revng/Clift/CliftAttributes.h:106-207]().
- **FieldAttr / EnumFieldAttr**: Describe individual fields of structs, unions, or enums [include/revng/Clift/CliftAttributes.td:73-134]().
- **CAttributeAttr / CIdentifierAttr**: Represent compiler-specific annotations and C attributes [include/revng/Clift/CliftAttributes.td:53-71]().

### CAttributeListBuilder and AttributeRegistry

`CAttributeListBuilder` provides a structured API for building and updating C attributes (such as `_PACKED`, `_SIZE`, `_ABI`, `_REG`) [include/revng/CliftImportModel/CAttributeListBuilder.h:49-160](). The `ptml::AttributeRegistry` validates macro names against known static attributes and annotations [include/revng/PTML/CAttributes.h:26-137]().

Sources: [lib/Clift/CliftAttributes.cpp:60-125](), [include/revng/Clift/CliftAttributes.h:106-207](), [include/revng/Clift/CliftAttributes.td:53-134](), [include/revng/CliftImportModel/CAttributeListBuilder.h:49-160](), [include/revng/PTML/CAttributes.h:26-137]()

---

## 3. Operations

Clift operations are categorized into top-level declarations, expressions, statements, and control flow constructs [lib/mlir/Dialect/Clift/IR/CliftOps.cpp:84-1049](), [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:102-812]().

- **Top-Level Operations**: `clift.module`, `clift.func`, `clift.global` [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:102-300]().
- **Expression Operations**: `clift.expr`, `clift.imm`, arithmetic/bitwise/logical operations, `clift.access`, `clift.subscript`, `clift.indirection`, `clift.call` [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:301-650]().
- **Statement Operations**: `clift.local`, `clift.return`, `clift.break`, `clift.continue` [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:651-720]().
- **Control Flow Operations**: `clift.if`, `clift.for`, `clift.while`, `clift.do_while`, `clift.switch`, `clift.make_label`, `clift.assign_label`, `clift.goto` [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:721-812]().

Sources: [lib/mlir/Dialect/Clift/IR/CliftOps.cpp:84-1049](), [include/revng/mlir/Dialect/Clift/IR/CliftOps.td:102-812]()

---

## 4. Model Type Import (`CliftImportModel`)

The `CliftImportModel` library translates revng model definitions (`model::Binary`) into Clift types, function declarations, and global variables [include/revng/CliftImportModel/ImportModel.h:16-83]().

### CliftConverter and Import Workflow

`CliftConverter` handles recursive type definitions using `RecursiveDefinitionGuard` to prevent infinite loops when translating self-referential or mutually recursive structures [lib/CliftImportModel/ImportTypes.cpp:30-187]().

Title: Model Import and Verification Data Flow
```mermaid
flowchart TD
    subgraph ModelSpace ["Binary Model Space"]
        Binary["model::Binary"]
        TypeDefinitions["model::TypeDefinition"]
        CABIFunction["model::CABIFunctionDefinition"]
    end

    subgraph ImportSpace ["CliftImportModel Library"]
        CliftConverter["CliftConverter"]
        ImportTypes["ImportTypes.cpp"]
        CAttrBuilder["CAttributeListBuilder"]
    end

    subgraph VerifySpace ["Verification Space"]
        Verifier["Verifier"]
        VerifyCPP["Verify.cpp"]
    end

    subgraph CliftMLIR ["Clift MLIR Module"]
        CliftTypes["clift::DefinedType / FunctionType"]
        ModuleOp["mlir::ModuleOp"]
    end

    Binary --> TypeDefinitions
    TypeDefinitions --> CliftConverter
    CliftConverter --> ImportTypes
    ImportTypes --> CAttrBuilder
    CAttrBuilder --> CliftTypes
    CliftTypes --> ModuleOp
    ModuleOp --> Verifier
    Verifier --> VerifyCPP
```
Sources: [lib/CliftImportModel/ImportTypes.cpp:30-187](), [lib/CliftImportModel/Verify.cpp:51-165](), [include/revng/CliftImportModel/ImportModel.h:16-83]()

### Verification

The `Verifier` visitor validates that Clift modules correctly align with the model representation, checking valid handles, mandatory `_ABI` attributes on function types, and permitted C-attribute annotations [lib/CliftImportModel/Verify.cpp:51-165]().

Sources: [lib/CliftImportModel/Verify.cpp:51-165]()

---

# Page: Clift Transformations

# Clift Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftTransforms/CMakeLists.txt](include/revng/CliftTransforms/CMakeLists.txt)
- [include/revng/CliftTransforms/EmitFieldAccesses.h](include/revng/CliftTransforms/EmitFieldAccesses.h)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/ExpressionPostProcessing.td](include/revng/CliftTransforms/ExpressionPostProcessing.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [include/revng/CliftTransforms/Passes.h](include/revng/CliftTransforms/Passes.h)
- [include/revng/CliftTransforms/Passes.td](include/revng/CliftTransforms/Passes.td)
- [include/revng/CliftTransforms/PatternRewriter.h](include/revng/CliftTransforms/PatternRewriter.h)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftTransforms/CMakeLists.txt](lib/CliftTransforms/CMakeLists.txt)
- [lib/CliftTransforms/EmitFieldAccesses.cpp](lib/CliftTransforms/EmitFieldAccesses.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/BestTraversal.cpp](lib/CliftTransforms/EmitFieldAccesses/BestTraversal.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/BestTraversal.h](lib/CliftTransforms/EmitFieldAccesses/BestTraversal.h)
- [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp](lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.h](lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.h)
- [lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.cpp](lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.h](lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.h)
- [lib/CliftTransforms/ExpressionPostProcessing.cpp](lib/CliftTransforms/ExpressionPostProcessing.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/PatternRewriter.cpp](lib/CliftTransforms/PatternRewriter.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/CliftTransforms/TerminalBranchComplementHoisting.cpp](lib/CliftTransforms/TerminalBranchComplementHoisting.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [lib/EditCBody/EditCBodyAnalysis.cpp](lib/EditCBody/EditCBodyAnalysis.cpp)
- [tests/filecheck/CMakeLists.txt](tests/filecheck/CMakeLists.txt)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-label.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-label.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-statement.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-statement.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-empty-then-block.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-empty-then-block.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-switch-trailing-statement.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-switch-trailing-statement.mlir)

</details>



## Purpose and Scope

This page explains the transformation passes, expression optimizations, legalization routines, field-access emissions, and radix deductions applied to the Clift MLIR dialect. These passes bridge the gap between imported low-level LLVM IR and high-level, human-readable C code. For information about Clift operations and types, see [Clift Operations, Types and Attributes](#8.2). For details on the C emission backend, see [C Code Generation](#9.1).

---

## Clifter LLVM-to-Clift Import

The `Clifter` component is responsible for translating canonicalized LLVM IR into the Clift MLIR dialect. Implemented via `ClifterImpl`, it inspects instructions, metadata, and data layouts to construct structured Clift functions, basic blocks, statements, and expressions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLVM_MOD["LLVM IR Module"]
        CLIFT_MOD["Clift MLIR Module"]
    end

    subgraph "Code Entity Space"
        IMPL["ClifterImpl (lib/Clifter/Clifter.cpp)"]
        FUNC_CLIFTER["FunctionClifter"]
        BUILDER["mlir::OpBuilder"]
    end

    LLVM_MOD --> IMPL
    IMPL --> FUNC_CLIFTER
    FUNC_CLIFTER --> BUILDER
    BUILDER --> CLIFT_MOD
```

**Diagram: Clifter Import Architecture bridging Natural Language Space to Code Entity Space**
Sources: [lib/Clifter/Clifter.cpp:116-160]()

`ClifterImpl` maintains per-module mappings such as `SymbolMapping`, `StringMapping`, and `HelperMapping` to ensure global objects, string literals, and helper functions are emitted only once and correctly referenced across imported functions.

Sources: [lib/Clifter/Clifter.cpp:132-146]()

---

## Legalization Passes

The `c-legalization` pass (`CliftCLegalization`) prepares Clift code for C emission by adjusting pointer sizes, type signatures, and arithmetic casts to comply with the target data model.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW_IR["Unaligned Clift IR"]
        LEGAL_IR["Legalized C-Compatible Clift IR"]
    end

    subgraph "Code Entity Space"
        PASS["CliftCLegalization (include/revng/CliftTransforms/Passes.td)"]
        PATTERNS["PointerResizePattern / ResizePointerArithmeticPattern"]
        REWRITER["mlir::PatternRewriter"]
    end

    RAW_IR --> PASS
    PASS --> PATTERNS
    PATTERNS --> REWRITER
    REWRITER --> LEGAL_IR
```

**Diagram: Legalization Pipeline bridging Natural Language Space to Code Entity Space**
Sources: [include/revng/CliftTransforms/Passes.td:103-106](), [lib/CliftTransforms/Legalization.cpp:95-183]()

Key operations handled during legalization include pointer resize operations (`PtrResizeOp`), matching pointer arithmetic with target data model pointer widths (`CDataModel::PointerSize`), and ensuring implicit casts are correctly represented.

Sources: [lib/CliftTransforms/Legalization.cpp:20-183]()

---

## Expression Optimization

Expression optimizations simplify arithmetic identities, boolean expressions, bitwise manipulations, and type casts using declarative TableGen patterns and rewrite drivers.

```mermaid
graph TD
    subgraph "Expression Optimization Passes"
        OPT_EXPR["CliftOptimizeExpressions (include/revng/CliftTransforms/Passes.td)"]
        EXPRS_TD["Expressions.td"]
        EXPRS_CC["Expressions.cpp"]
        TP_READ["TypePunnedReadPattern"]
        TP_WRITE["TypePunnedWritePattern"]
    end

    OPT_EXPR --> EXPRS_TD
    OPT_EXPR --> EXPRS_CC
    EXPRS_CC --> TP_READ
    EXPRS_CC --> TP_WRITE
```

**Diagram: Expression Optimization Organization**
Sources: [include/revng/CliftTransforms/Passes.td:39-44](), [include/revng/CliftTransforms/Expressions.td:1-144](), [lib/CliftTransforms/Expressions.cpp:84-205]()

Patterns defined in `Expressions.td` include logical De Morgan laws (`DeMorganConjunctionPattern`, `DeMorganDisjunctionPattern`), zero comparisons (`CmpEqWithZeroPattern`, `CmpNeWithZeroPattern`), and immediate bitcast simplifications. Furthermore, `TypePunnedReadPattern` and `TypePunnedWritePattern` handle type-punning conversions safely over memory references.

Sources: [include/revng/CliftTransforms/Expressions.td:15-143](), [lib/CliftTransforms/Expressions.cpp:84-205]()

---

## Field-Access Emission

The `emit-field-accesses` pass (`CliftEmitFieldAccesses`) translates raw pointer arithmetic and byte-offset offsets into structured struct member accesses (`DirectAccessOp`, `IndirectAccessOp`) and array subscripts.

```mermaid
graph TD
    subgraph "Field Access Analysis"
        EFA["CliftEmitFieldAccesses"]
        BT["BestTraversal.cpp"]
        FAR["FieldAccessReplacement.cpp"]
        PA["PointerArithmetic.cpp"]
    end

    EFA --> PA
    PA --> BT
    BT --> FAR
    FAR -->|"Emits Struct/Array Accesses"| OUT["Structured Clift IR"]
```

**Diagram: Field-Access Emission Pipeline**
Sources: [include/revng/CliftTransforms/Passes.td:46-51](), [lib/CliftTransforms/CMakeLists.txt:9-12](), [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp:34-85]()

`Replacement::make` analyses pointer arithmetic expressions, matches them against derived base types (`deriveBaseType`), and constructs a sequence of `FieldAccessInfo` objects (representing class member or array indices) to emit clean C-style field accesses.

Sources: [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp:34-150]()

---

## Radix Deduction

The `deduce-immediate-radices` pass (`CliftImmediateRadixDeduction`) determines the most readable numeric radix (decimal, hexadecimal, or octal) for integer immediate values (`ImmediateOp`).

```mermaid
graph LR
    IMM["ImmediateOp"] --> DEDUCE["CliftImmediateRadixDeduction"]
    DEDUCE --> ATTR["clift.radix IntegerAttr"]
    ATTR --> EMIT["CEmitter / CBackend.cpp"]
```

**Diagram: Immediate Radix Deduction and Emission Flow**
Sources: [include/revng/CliftTransforms/Passes.td:108-112](), [lib/CliftEmitC/CBackend.cpp:122-128](), [lib/CliftTransforms/ImmediateRadixDeduction.cpp:1-50]()

During C emission, `CliftToCEmitter::getConstantRadix` retrieves the `clift.radix` attribute attached to integer immediates to format the output integer literal accordingly.

Sources: [lib/CliftEmitC/CBackend.cpp:122-128]()

---

## Other Transformation Passes

The Clift transformation pipeline includes several other dedicated analysis and rewriting passes:

| Pass Name | Class / Identifier | Purpose |
|-----------|-------------------|---------|
| Trivial Return Elimination | `CliftTrivialReturnElimination` | Remove redundant void return statements falling through to block ends. |
| Loop Detection | `CliftLoopDetection` | Identify loop structures for high-level C construct emission. |
| Label Merging | `CliftLabelMerging` | Merge duplicate labels pointing to the same instruction. |
| Type Refinement | `CliftTypeRefinement` | Propagate and refine type information across expressions and variables. |
| Variable Scope Tightening | `CliftTightenVariableScopes` | Narrow local variable scopes to their minimum enclosing blocks. |
| C Semantics Verification | `CliftVerifyC` | Verify that Clift semantics align with C target implementation rules. |

Sources: [include/revng/CliftTransforms/Passes.td:15-125](), [include/revng/CliftTransforms/Passes.h:19-42]()

---
Sources: [lib/Clifter/Clifter.cpp:1-179](), [lib/CliftEmitC/CBackend.cpp:1-1466](), [include/revng/Clift/Clift.td:1-189](), [lib/Clift/Clift.cpp:1-191](), [tests/filecheck/CMakeLists.txt:1-151](), [lib/CliftTransforms/Legalization.cpp:1-183](), [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp:1-150](), [include/revng/CliftTransforms/Expressions.td:1-144](), [include/revng/CliftTransforms/Passes.td:1-159](), [lib/CliftTransforms/Expressions.cpp:1-205](), [lib/CliftTransforms/CMakeLists.txt:1-33](), [include/revng/CliftTransforms/Passes.h:1-51]()

---

# Page: Decompilation Output

# Decompilation Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftEmitC/CEmitter.h](include/revng/CliftEmitC/CEmitter.h)
- [include/revng/PTML/CDoxygenEmitter.h](include/revng/PTML/CDoxygenEmitter.h)
- [include/revng/PTML/CTokenEmitter.h](include/revng/PTML/CTokenEmitter.h)
- [include/revng/PTML/Constants.h](include/revng/PTML/Constants.h)
- [include/revng/PTML/DoxygenEmitter.h](include/revng/PTML/DoxygenEmitter.h)
- [include/revng/PTML/PTMLEmitter.h](include/revng/PTML/PTMLEmitter.h)
- [include/revng/PTMLCFormat/Format.h](include/revng/PTMLCFormat/Format.h)
- [lib/CliftEmitC/CEmitter.cpp](lib/CliftEmitC/CEmitter.cpp)
- [lib/PTML/CTokenEmitter.cpp](lib/PTML/CTokenEmitter.cpp)
- [lib/PTML/PTMLEmitter.cpp](lib/PTML/PTMLEmitter.cpp)
- [tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir](tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir)
- [tests/unit/DoxygenEmitter.cpp](tests/unit/DoxygenEmitter.cpp)

</details>



The Decompilation Output subsystem is responsible for translating the internal program representations (such as the Clift MLIR dialect and the `model::Binary`) into concrete artifacts, including C source code, header files, PTML-annotated markup, disassembly, and graphical program representations. It bridges the gap between abstract intermediate representations and human-readable or compiler-ready outputs.

This is a parent page providing a high-level architectural overview. Detailed explanations of individual sub-topics are maintained in the respective child pages:
- [C Code Generation](#9.1) — CEmitter, CliftToCEmitter/CBackend, C semantics verification and emission passes
- [Header and Type Definition Emission](#9.2) — Headers.cpp, TypeDefinitionEmitter, TypeDependencyGraph and the EmitC pipes
- [PTML Output System](#9.3) — PTML tags, emitters, Doxygen comments and C token emission
- [Yield: Disassembly, CFG and Graph Artifacts](#9.4) — Yield library: disassembly helpers, assembly/CFG/call-graph pipes, SVG output and Sugiyama graph layout
- [Recompilation and Translation](#9.5) — LinkForTranslation, CompileModule and producing runnable recompiled binaries

---

## Big-Picture Architecture and Code Mapping

The following diagram bridges conceptual decompilation concepts to the concrete C++ classes and components responsible for generating output artifacts.

**Decompilation Output Architecture to Code Entities**
```mermaid
flowchart TB
    subgraph NaturalLanguage["Output Domain Concepts"]
        CSource["C Code Emission"]
        Headers["Type & Header Emission"]
        Markup["PTML Semantic Annotation"]
        Graphs["CFG & Disassembly Artifacts"]
        Binaries["Recompiled Binaries"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CEmitter["CEmitter<br/>(lib/CliftEmitC/CEmitter.h:19)"]
        TokenEmitter["ptml::CTokenEmitter<br/>(include/revng/PTML/CTokenEmitter.h:44)"]
        DoxyEmitter["ptml::CDoxygenEmitter<br/>(include/revng/PTML/CDoxygenEmitter.h:12)"]
        StreamEmitter["ptml::PTMLStreamEmitter<br/>(include/revng/PTML/PTMLEmitter.h:112)"]
    end

    CSource --> CEmitter
    Headers --> CEmitter
    Markup --> TokenEmitter
    Markup --> DoxyEmitter
    Markup --> StreamEmitter
```
Sources:
- [include/revng/CliftEmitC/CEmitter.h:19-29]()
- [include/revng/PTML/CTokenEmitter.h:44-55]()
- [include/revng/PTML/CDoxygenEmitter.h:10-15]()
- [include/revng/PTML/PTMLEmitter.h:112-115]()

---

## Sub-System Overviews

### 9.1 C Code Generation
The C code generation subsystem translates Clift operations into valid, formatted C source code. The base emission logic is driven by `CEmitter`, which manages primitive types, attributes, declarations, and comments [include/revng/CliftEmitC/CEmitter.h:19-120](). It handles mapping defined types (such as functions, structs, unions, and enums) to their respective C entity kinds [lib/CliftEmitC/CEmitter.cpp:18-31](). For deep technical details, see [C Code Generation](#9.1).

Sources:
- [lib/CliftEmitC/CEmitter.cpp:18-31]()
- [include/revng/CliftEmitC/CEmitter.h:19-120]()

### 9.2 Header and Type Definition Emission
Header generation produces type definition headers, global declarations, and helper prototypes required to compile the decompiled C output. It builds upon dependency graphs to ensure types are declared in topological order and encapsulates them within structured header pipes. For details, see [Header and Type Definition Emission](#9.2).

Sources:
- [tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir:5-6]()

### 9.3 PTML Output System
Program Transformation Markup Language (PTML) embeds semantic metadata directly into generated text streams. The core of this system is `ptml::CTokenEmitter`, which ensures that only lexically valid C code and preprocessor directives are emitted, wrapping tokens in appropriate `span` tags with location tracking and allowed actions [include/revng/PTML/CTokenEmitter.h:20-44](). Additionally, `ptml::CDoxygenEmitter` handles formatting line and block Doxygen comments [include/revng/PTML/CDoxygenEmitter.h:12-40](), verified via unit tests [tests/unit/DoxygenEmitter.cpp:15-71](). For details, see [PTML Output System](#9.3).

**PTML Emitter and Markup Hierarchy**
```mermaid
flowchart TB
    subgraph Emitters["Emitter Classes"]
        CTE["ptml::CTokenEmitter<br/>(CTokenEmitter.h:44)"]
        Doxy["ptml::CDoxygenEmitter<br/>(CDoxygenEmitter.h:12)"]
        Stream["ptml::PTMLStreamEmitter<br/>(PTMLEmitter.h:112)"]
    end

    subgraph Metadata["Format & Metadata"]
        Reformattable["PTMLCReformattableDocument<br/>(Format.h:41)"]
        TagRange["PTMLTagRange<br/>(Format.h:17)"]
    end

    CTE --> Stream
    Doxy --> CTE
    Stream --> Reformattable
    Reformattable --> TagRange
```
Sources:
- [include/revng/PTML/CTokenEmitter.h:44-55]()
- [include/revng/PTML/CDoxygenEmitter.h:10-15]()
- [include/revng/PTML/PTMLEmitter.h:112-138]()
- [include/revng/PTMLCFormat/Format.h:17-51]()

### 9.4 Yield: Disassembly, CFG and Graph Artifacts
The Yield library provides routines for generating low-level architectural artifacts, including disassembly listings, control flow graphs (CFGs), call graphs, and visual SVG outputs using Sugiyama graph layout algorithms. For details, see [Yield: Disassembly, CFG and Graph Artifacts](#9.4).

### 9.5 Recompilation and Translation
Revng supports producing runnable recompiled binaries by linking translated translation units and compiling modules back into native executable code via specialized orchestration pipes like `LinkForTranslation` and `CompileModule`. For details, see [Recompilation and Translation](#9.5).

---

# Page: C Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftEmitC/CEmitter.h](include/revng/CliftEmitC/CEmitter.h)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [include/revng/PTML/CDoxygenEmitter.h](include/revng/PTML/CDoxygenEmitter.h)
- [include/revng/PTML/CTokenEmitter.h](include/revng/PTML/CTokenEmitter.h)
- [include/revng/PTML/Constants.h](include/revng/PTML/Constants.h)
- [include/revng/PTML/DoxygenEmitter.h](include/revng/PTML/DoxygenEmitter.h)
- [include/revng/PTML/PTMLEmitter.h](include/revng/PTML/PTMLEmitter.h)
- [include/revng/PTMLCFormat/Format.h](include/revng/PTMLCFormat/Format.h)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CEmitter.cpp](lib/CliftEmitC/CEmitter.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [lib/PTML/CTokenEmitter.cpp](lib/PTML/CTokenEmitter.cpp)
- [lib/PTML/PTMLEmitter.cpp](lib/PTML/PTMLEmitter.cpp)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)
- [tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir](tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir)
- [tests/unit/DoxygenEmitter.cpp](tests/unit/DoxygenEmitter.cpp)

</details>



This document explains the C Code Generation subsystem in revng, which is responsible for transforming the `clift` MLIR dialect representation into human-readable, semantically equivalent C code and PTML-tagged token streams. It covers the core emitter classes `CEmitter` and `CliftToCEmitter`, the integration with `ptml::CTokenEmitter`, and the overall emission data flow.

## Overview and Architecture

The C code generation stage takes a validated `clift` MLIR module and emits valid C source code or header contents annotated with PTML markup. The orchestration is handled primarily by `CliftToCEmitter` (defined in `lib/CliftEmitC/CBackend.cpp`), which inherits from the base emitter class `CEmitter` (`include/revng/CliftEmitC/CEmitter.h`).

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        CliftModel["Clift MLIR Module"] --> CodeEm["C Code Generation"]
        CodeEm --> TokenStream["Tagged C Tokens"]
    end
    
    subgraph CodeSpace["Code Entity Space"]
        CliftMod["mlir::ModuleOp"] --> CliftToC["CliftToCEmitter"]
        CliftToC --> CEmit["CEmitter"]
        CEmit --> CTE["ptml::CTokenEmitter"]
        CTE --> Extr["extract()"]
    end
    
    CliftModel -.-> CliftMod
    CodeEm -.-> CliftToC
    CodeEm -.-> CEmit
    TokenStream -.-> CTE
```
Sources: [lib/CliftEmitC/CBackend.cpp:70-85](), [lib/CliftEmitC/CEmitter.cpp:18-31](), [include/revng/PTML/CTokenEmitter.h:44-80]()

## CEmitter Class

The `CEmitter` class (`include/revng/CliftEmitC/CEmitter.h`, `lib/CliftEmitC/CEmitter.cpp`) serves as the base class providing common utilities for emitting types, attributes, prototypes, and Doxygen comments from `clift` types and operations.

### Key Responsibilities
- **Type Emission**: `emitPrimitiveType(clift::PrimitiveType Type)` and `emitType(mlir::Type Type)` format C types correctly [lib/CliftEmitC/CEmitter.cpp:18-31]().
- **Attribute Handling**: `emitCAttribute` and `emitCAttributes` emit compiler attributes such as `_REG` or calling convention specifiers [include/revng/CliftEmitC/CEmitter.h:41-48]().
- **Prototype Emission**: `emitFunctionPrototype(clift::FunctionOp Function)` constructs function signatures [include/revng/CliftEmitC/CEmitter.h:52]().
- **Comment Generation**: `emitDoxygenComment` and `emitFunctionDoxygenComment` inject structured Doxygen comments into the output stream [include/revng/CliftEmitC/CEmitter.h:84-96]().

The internal helper class `DeclarationEmitter` handles complex type layouts (pointers, arrays, function pointers) using an inside-out stack approach:

```mermaid
flowchart TD
    subgraph CodeSpace["Code Entity Space"]
        Start["DeclarationEmitter::emit"] --> Init["DeclarationEmitter::emitImpl"]
        Init --> CheckFunc{"Is FunctionType?"}
        CheckFunc -->|Yes| Outermost["Set OutermostFunctionType"]
        CheckFunc -->|No| TerminalLoop["Iterate to Terminal Type"]
        Outermost --> TerminalLoop
        TerminalLoop --> PrimOrPtr{"Primitive or Pointer?"}
        PrimOrPtr -->|Primitive| EmitPrim["Parent.emitPrimitiveType"]
        PrimOrPtr -->|Pointer| EmitPtr["Check Pointer Size & Emit Macro"]
    end
```
Sources: [lib/CliftEmitC/CEmitter.cpp:33-189](), [include/revng/CliftEmitC/CEmitter.h:18-120]()

## CliftToCEmitter and CBackend

`CliftToCEmitter` (defined in `lib/CliftEmitC/CBackend.cpp`) extends `CEmitter` to handle expression trees, statements, operator precedence management (`OperatorPrecedence`), and intrinsic macro emission (`emitIntrinsicMacro`, `emitIntrinsicImmediateExpression`, `emitIntrinsicCastExpression`).

### Operator Precedence and Expressions
To ensure correct C syntax without redundant parentheses, `CliftToCEmitter` tracks ambient operator precedence (`CurrentPrecedence`) across expressions such as assignments, ternary operators, bitwise operations, and arithmetic shifts [lib/CliftEmitC/CBackend.cpp:49-72]().

It also handles special expression types such as undefined values (`emitUndefExpression`) and intrinsic macro wrappers [lib/CliftEmitC/CBackend.cpp:143-213]().

Sources: [lib/CliftEmitC/CBackend.cpp:70-219]()

## PTML Integration and CTokenEmitter

The `ptml::CTokenEmitter` class (`include/revng/PTML/CTokenEmitter.h`, `lib/PTML/CTokenEmitter.cpp`) acts as a secure builder for C tokens, keywords, operators, punctuators, identifiers, and literals. 

### Design Guarantees
- **Syntactic Validity**: Ensures through its API design that only lexically valid C code can be constructed [include/revng/PTML/CTokenEmitter.h:20-24]().
- **PTML Tagging**: Automatically wraps emitted tokens in PTML `<span>` elements with attributes like `data-token`, `data-location-definition`, `data-location-references`, and `data-allowed-actions` [include/revng/PTML/CTokenEmitter.h:27-43]().
- **Clang-Format Integration**: Internally buffers the generated code and reformats it via `clang-format` upon calling `extract()` [include/revng/PTML/CTokenEmitter.h:25-80]().

Sources: [include/revng/PTML/CTokenEmitter.h:20-80](), [lib/PTML/CTokenEmitter.cpp:24-68]()

---

# Page: Header and Type Definition Emission

# Header and Type Definition Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftEmitC/CBackend.h](include/revng/CliftEmitC/CBackend.h)
- [include/revng/CliftEmitC/CSemantics.h](include/revng/CliftEmitC/CSemantics.h)
- [include/revng/CliftEmitC/Configuration.h](include/revng/CliftEmitC/Configuration.h)
- [include/revng/CliftEmitC/Headers.h](include/revng/CliftEmitC/Headers.h)
- [include/revng/CliftEmitC/TypeDefinitionEmitter.h](include/revng/CliftEmitC/TypeDefinitionEmitter.h)
- [include/revng/CliftEmitC/TypeDependencyGraph.h](include/revng/CliftEmitC/TypeDependencyGraph.h)
- [include/revng/CliftPipes/EmitC.h](include/revng/CliftPipes/EmitC.h)
- [include/revng/CliftPipes/EmitCAsDirectory.h](include/revng/CliftPipes/EmitCAsDirectory.h)
- [include/revng/CliftPipes/EmitCAsSingleFile.h](include/revng/CliftPipes/EmitCAsSingleFile.h)
- [include/revng/CliftPipes/Headers.h](include/revng/CliftPipes/Headers.h)
- [include/revng/LLMRename/LLMRenameAnalysis.h](include/revng/LLMRename/LLMRenameAnalysis.h)
- [include/revng/Pipebox/Containers.h](include/revng/Pipebox/Containers.h)
- [lib/CliftEmitC/CEmissionPasses.cpp](lib/CliftEmitC/CEmissionPasses.cpp)
- [lib/CliftEmitC/CMakeLists.txt](lib/CliftEmitC/CMakeLists.txt)
- [lib/CliftEmitC/CSemanticsPass.cpp](lib/CliftEmitC/CSemanticsPass.cpp)
- [lib/CliftEmitC/Headers.cpp](lib/CliftEmitC/Headers.cpp)
- [lib/CliftEmitC/TypeDefinitionEmitter.cpp](lib/CliftEmitC/TypeDefinitionEmitter.cpp)
- [lib/CliftEmitC/TypeDependencyGraph.cpp](lib/CliftEmitC/TypeDependencyGraph.cpp)
- [lib/CliftPipes/CMakeLists.txt](lib/CliftPipes/CMakeLists.txt)
- [lib/CliftPipes/EmitC.cpp](lib/CliftPipes/EmitC.cpp)
- [lib/CliftPipes/EmitCAsSingleFile.cpp](lib/CliftPipes/EmitCAsSingleFile.cpp)
- [lib/CliftPipes/Headers.cpp](lib/CliftPipes/Headers.cpp)
- [lib/LLMRename/LLMRenameAnalysis.cpp](lib/LLMRename/LLMRenameAnalysis.cpp)
- [share/revng/test/tests/analysis/DetectStackSize/dynamic_native/stackframe.c.model.yml](share/revng/test/tests/analysis/DetectStackSize/dynamic_native/stackframe.c.model.yml)
- [share/revng/test/tests/model-to-header/annotate-attibutes.model.yml](share/revng/test/tests/model-to-header/annotate-attibutes.model.yml)
- [share/revng/test/tests/model-to-header/annotate-attibutes.model.yml.filecheck](share/revng/test/tests/model-to-header/annotate-attibutes.model.yml.filecheck)
- [share/revng/test/tests/model-to-header/pointer-to-struct.h.model.yml](share/revng/test/tests/model-to-header/pointer-to-struct.h.model.yml)
- [share/revng/test/tests/model-to-header/pointer-to-struct.h.model.yml.filecheck](share/revng/test/tests/model-to-header/pointer-to-struct.h.model.yml.filecheck)
- [share/revng/test/tests/model-to-header/primitive-types.h.model.yml](share/revng/test/tests/model-to-header/primitive-types.h.model.yml)
- [share/revng/test/tests/model-to-header/primitive-types.h.model.yml.filecheck](share/revng/test/tests/model-to-header/primitive-types.h.model.yml.filecheck)
- [share/revng/test/tests/model-to-header/struct.h.model.yml.filecheck](share/revng/test/tests/model-to-header/struct.h.model.yml.filecheck)
- [share/revng/test/tests/model-to-header/union.h.model.yml.filecheck](share/revng/test/tests/model-to-header/union.h.model.yml.filecheck)
- [tests/filecheck/clift/backend/attributes.mlir](tests/filecheck/clift/backend/attributes.mlir)
- [tests/filecheck/clift/comments/2-emit-headers/CABIFunctionType.mlir](tests/filecheck/clift/comments/2-emit-headers/CABIFunctionType.mlir)
- [tests/filecheck/clift/comments/2-emit-headers/Extra.mlir](tests/filecheck/clift/comments/2-emit-headers/Extra.mlir)

</details>



## Purpose and Scope

This document details the header and type definition emission subsystem in `revng`, implemented primarily within the `lib/CliftEmitC/` and `lib/CliftPipes/` directories. This subsystem is responsible for translating the MLIR-based `clift` type system, function prototypes, global segments, and helper declarations into valid C header files (`.h`) and structured C type definitions. It integrates with `ptml::CTokenEmitter` to output markup-annotated tokens (`text/x.c+ptml` or `text/x.c`) that drive interactive IDE and GUI features (such as tooltips, go-to-definition, and refactoring).

Sources: [lib/CliftEmitC/Headers.cpp:1-203](), [lib/CliftEmitC/TypeDefinitionEmitter.cpp:1-175](), [lib/CliftPipes/Headers.cpp:1-108]()

---

## Architecture and Core Components

Header generation and type emission are orchestrated by specialized emitters inheriting from `CEmitter` and utilizing `TypeDependencyGraph` to ensure correct ordering of mutually recursive or dependent C types.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HCPP["lib/CliftEmitC/Headers.cpp<br/>CHeaderEmitterImpl"]
        TDECPP["lib/CliftEmitC/TypeDefinitionEmitter.cpp<br/>TypeDefinitionEmitter"]
        TDGCPP["lib/CliftEmitC/TypeDependencyGraph.cpp<br/>TypeDependencyGraph"]
        PIPECPP["lib/CliftPipes/Headers.cpp<br/>EmitTypeAndGlobalHeader"]
        PASSCPP["lib/CliftEmitC/CEmissionPasses.cpp<br/>createEmitTypeAndGlobalHeaderPass"]
    end

    subgraph "System Concepts"
        HEADERS["Model & Helper Headers"]
        TYPES["Type Definitions & Structs"]
        GRAPH["Dependency Sorting"]
        PIPES["Pypeline Orchestration"]
    end

    HCPP --> HEADERS
    TDECPP --> TYPES
    TDGCPP --> GRAPH
    PIPECPP --> PIPES
    PASSCPP --> PIPES
    HCPP --> TDECPP
    TDECPP --> TDGCPP

    style HCPP fill:none
    style TDECPP fill:none
    style TDGCPP fill:none
    style PIPECPP fill:none
    style PASSCPP fill:none
    style HEADERS fill:none
    style TYPES fill:none
    style GRAPH fill:none
    style PIPES fill:none
```

Sources: [lib/CliftEmitC/Headers.cpp:46-52](), [include/revng/CliftEmitC/TypeDefinitionEmitter.h:15-23](), [lib/CliftPipes/Headers.cpp:24-52]()

---

## CHeaderEmitterImpl and Header Generation

The core generation logic resides in `CHeaderEmitterImpl`, which inherits from `TypeDefinitionEmitter` [lib/CliftEmitC/Headers.cpp:46](). It controls the emission sequence for model headers, including prologues, include directives, types, functions, dynamic functions, segments, and opaque types.

```mermaid
graph TD
    START["CHeaderEmitterImpl::emitHeaderPrologue()"]
    INCLUDES["emitCommonIncludes()<br/>attributes.h, primitive-types.h, runtime-library.h"]
    TYPES["emitTypes()<br/>TypeDependencyGraph traversal"]
    FUNCS["emitFunctions()<br/>FunctionOp walk"]
    DYN["emitDynamicFunctions()<br/>DynamicFunction walk"]
    SEGS["emitSegments()<br/>GlobalVariableOp walk"]
    OPAQUE["emitOpaqueTypes()<br/>clift::makeOpaqueStruct"]

    START --> INCLUDES
    INCLUDES --> TYPES
    TYPES --> FUNCS
    FUNCS --> DYN
    DYN --> SEGS
    SEGS --> OPAQUE
```

Sources: [lib/CliftEmitC/Headers.cpp:46-203]()

### Key Functions in `Headers.cpp`
- `emitHeaderPrologue()`: Emits `#pragma once` and category comments [lib/CliftEmitC/Headers.cpp:55-65]().
- `emitCommonIncludes()`: Emits standard include directives (`attributes.h`, `primitive-types.h`, `runtime-library.h`) using `ptml::CTokenEmitter::IncludeMode::Quote` [lib/CliftEmitC/Headers.cpp:67-80]().
- `emitTypes()`: Constructs a `TypeDependencyGraph` from an `mlir::ModuleOp` and traverses it [lib/CliftEmitC/Headers.cpp:98-105]().
- `emitSegments()`: Walks `clift::GlobalVariableOp` segments, emitting Doxygen comments and declarations wrapped in commentable regions [lib/CliftEmitC/Headers.cpp:140-174]().

Sources: [lib/CliftEmitC/Headers.cpp:55-174]()

---

## TypeDefinitionEmitter and Type Emission

`TypeDefinitionEmitter` handles individual C type definitions, forward declarations, and padding calculations.

```mermaid
graph LR
    subgraph "Code Entity Space"
        TDE["TypeDefinitionEmitter<br/>lib/CliftEmitC/TypeDefinitionEmitter.cpp"]
        ETK["emitTypeKeyword()"]
        EDT["emitDeclarationTypedef()"]
        ETD["emitTypedefDefinition()"]
        EFT["emitFunctionTypedef()"]
        ECD["emitClassDefinition()"]
    end

    TDE --> ETK
    TDE --> EDT
    TDE --> ETD
    TDE --> EFT
    TDE --> ECD

    style TDE fill:none
    style ETK fill:none
    style EDT fill:none
    style ETD fill:none
    style EFT fill:none
    style ECD fill:none
```

### Type Emission Details
- `emitTypeKeyword()`: Dispatches between `struct`, `union`, and `enum` based on the `mlir::Type` instance (`clift::StructType`, `clift::UnionType`, `clift::EnumType`) [lib/CliftEmitC/TypeDefinitionEmitter.cpp:22-31]().
- `emitDeclarationTypedef()`: Emits forward declarations or packed typedefs with `_PACKED` attributes [lib/CliftEmitC/TypeDefinitionEmitter.cpp:33-59]().
- `emitClassDefinition()`: Emits the full class body, including automatic padding field generation (`emitPaddingField()`) when offsets dictate alignment gaps [lib/CliftEmitC/TypeDefinitionEmitter.cpp:129-175]().

Sources: [include/revng/CliftEmitC/TypeDefinitionEmitter.h:15-79](), [lib/CliftEmitC/TypeDefinitionEmitter.cpp:22-175]()

---

## TypeDependencyGraph and Sorting

To prevent C compilation errors caused by forward references and circular dependencies, `TypeDependencyGraph` (`lib/CliftEmitC/TypeDependencyGraph.cpp`) models type dependencies.

- **Builder (`TypeDependencyGraph::Builder`)**: Walks the MLIR module to discover all type references, unwrapping pointers and arrays via `unwrapType()`, and constructs dependency edges [lib/CliftEmitC/TypeDependencyGraph.cpp:50-179]().
- **Two-Pass Emission**: `emitTypeGraph()` in `Headers.cpp` first visits nodes without successors (real roots), then resolves potential cyclic dependencies by visiting remaining nodes [lib/CliftEmitC/Headers.cpp:83-95]().

Sources: [lib/CliftEmitC/TypeDependencyGraph.cpp:1-198]()

---

## EmitC Pipes and Pipeline Integration

Header and type emission are exposed as pipeline runs via `lib/CliftPipes/Headers.cpp` and MLIR passes via `lib/CliftEmitC/CEmissionPasses.cpp`.

### Pypeline Runners
- `EmitTypeAndGlobalHeader`: Runs `emitTypeAndGlobalHeader()` using `CliftModuleContainer` and outputs via `PTMLCContainer` [lib/CliftPipes/Headers.cpp:24-52]().
- `EmitHelperHeader`: Collects multiple function modules and runs `emitHelperHeader()` [lib/CliftPipes/Headers.cpp:54-66]().
- `EmitSingleTypeDefinition`: Imports a single `model::UpcastableTypeDefinition` into Clift and emits its standalone C type definition via `emitSingleTypeDefinition()` [lib/CliftPipes/Headers.cpp:68-106]().

Sources: [lib/CliftPipes/Headers.cpp:24-106](), [lib/CliftEmitC/CEmissionPasses.cpp:63-118]()

---

## Configuration Options

Emitter behavior is governed by `TypeEmitterConfiguration` (`include/revng/CliftEmitC/Configuration.h`), which supports different emission styles:

| Configuration Field | Editable Mode | Recompilable Mode | Purpose |
|---------------------|---------------|-------------------|---------|
| `EmitMaximumEnumValue` | `true` | `false` | Controls whether maximum enum values are emitted |
| `ExplicitPadding` | `false` | `true` | Controls whether padding bytes are explicitly inserted as array fields |
| `InlineStackFrameType` | `true` | `false` | Determines if stack frame structs are inlined |

Sources: [lib/CliftPipes/Headers.cpp:25-44](), [lib/CliftEmitC/CEmissionPasses.cpp:67-72]()

---

# Page: PTML Output System

# PTML Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/PTML/Doxygen.h](include/revng/PTML/Doxygen.h)
- [include/revng/PTML/Emitter.h](include/revng/PTML/Emitter.h)
- [include/revng/PTML/Tag.h](include/revng/PTML/Tag.h)
- [include/revng/Yield/PTML.h](include/revng/Yield/PTML.h)
- [include/revng/Yield/SVG.h](include/revng/Yield/SVG.h)
- [lib/EditCType/EditCType.cpp](lib/EditCType/EditCType.cpp)
- [lib/PTML/CMakeLists.txt](lib/PTML/CMakeLists.txt)
- [lib/PTML/Doxygen.cpp](lib/PTML/Doxygen.cpp)
- [lib/PTML/Tag.cpp](lib/PTML/Tag.cpp)
- [lib/Yield/Assembly/LLVMTagsToPTML.cpp](lib/Yield/Assembly/LLVMTagsToPTML.cpp)
- [lib/Yield/PTML.cpp](lib/Yield/PTML.cpp)
- [lib/Yield/SVG.cpp](lib/Yield/SVG.cpp)
- [share/doc/revng/references/ptml.md](share/doc/revng/references/ptml.md)
- [share/doc/revng/stylesheets/theme.css](share/doc/revng/stylesheets/theme.css)
- [share/doc/revng/user-manual/index.md](share/doc/revng/user-manual/index.md)
- [share/doc/revng/user-manual/initial-setup.md](share/doc/revng/user-manual/initial-setup.md)
- [share/doc/revng/user-manual/key-concepts/metaaddress.md](share/doc/revng/user-manual/key-concepts/metaaddress.md)
- [share/doc/revng/user-manual/key-concepts/model.md](share/doc/revng/user-manual/key-concepts/model.md)
- [share/doc/revng/what-is-revng.md](share/doc/revng/what-is-revng.md)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/check-against.yml](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/check-against.yml)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/edit.c](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/edit.c)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/check-against.yml](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/check-against.yml)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/edit.c](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/edit.c)

</details>



## Overview and Purpose

The PTML (Plain Text Markup Language) Output System is responsible for generating structured, semantically enriched text representations of decompiled code, assembly, control flow graphs, call graphs, and documentation comments within revng. PTML is an XML-based format designed to gracefully degrade into plain text while embedding rich metadata for syntax highlighting, code navigation, and UI action contexts.

Sources: [share/doc/revng/references/ptml.md:1-25](), [include/revng/PTML/Tag.h:1-20]()

## PTML Tags and MarkupBuilder Architecture

The core data structures for constructing PTML markup are defined in `ptml::Tag` and managed via `ptml::MarkupBuilder`. The `Tag` class holds the tag name, string content, and a string map of attributes (`llvm::StringMap<std::string>`). It provides helper methods such as `addAttribute()` and `addListAttribute()` to serialize XML attributes safely.

```mermaid
classDiagram
    class Tag {
        -string TheTag
        -string Content
        -StringMap~string~ Attributes
        +Tag &setContent(StringRef Content)
        +Tag &addAttribute(StringRef Name, StringRef Value)
        +Tag &addListAttribute(StringRef Name, const T &Values)
        +string open() const
        +string close() const
        +string toString() const
        +ScopeTag scope(raw_ostream &OS, bool Newline) const
    }

    class MarkupBuilder {
        +bool IsInTaglessMode
        +Tag getTag(StringRef Tag) const
        +Tag getTag(StringRef Tag, StringRef Content) const
        +Tag scopeTag(StringRef AttributeName) const
        +Tag tokenTag(StringRef Str, StringRef Token) const
    }

    class ScopeTag {
        -raw_ostream &OS
        -string TagClose
        +~ScopeTag()
    }

    MarkupBuilder --> Tag : "creates"
    Tag --> ScopeTag : "uses RAII scope"
```
Sources: [include/revng/PTML/Tag.h:24-152](), [lib/PTML/Tag.cpp:10-48]()

`MarkupBuilder` controls whether output is generated with tags or in tagless plain-text mode (`IsInTaglessMode`). The `ScopeTag` struct provides RAII-style opening and closing of block-level container tags (such as `<div>` or scopes) over an `llvm::raw_ostream`.

Sources: [include/revng/PTML/Tag.h:120-152](), [lib/PTML/Tag.cpp:10-48]()

## PTML Emitters and C Token Emission

PTML serialization involves dedicated emitters registered in the `revngPTML` library (`lib/PTML/CMakeLists.txt`), including `PTMLEmitter.cpp` and `CTokenEmitter.cpp`. These components translate internal C representations or raw token streams into serialized PTML strings containing attributes like `data-token`, `data-scope`, and navigation anchors.

```mermaid
flowchart TD
    subgraph "Emission Pipeline"
        InputModel["Model Entities / Yield AST"]
        MarkupBuilder["ptml::MarkupBuilder"]
        PTMLEmitter["PTMLEmitter"]
        CTokenEmitter["CTokenEmitter"]
        SerializedPTML["Serialized PTML String"]
    end

    InputModel --> MarkupBuilder
    MarkupBuilder --> PTMLEmitter
    MarkupBuilder --> CTokenEmitter
    PTMLEmitter --> SerializedPTML
    CTokenEmitter --> SerializedPTML
```
Sources: [lib/PTML/CMakeLists.txt:5-11](), [include/revng/PTML/Emitter.h]()

Sources: [lib/PTML/CMakeLists.txt:5-11]()

## Doxygen Comment Emission System

Documentation comments and function signatures are formatted and emitted using the Doxygen helper subsystem (`lib/PTML/Doxygen.cpp` and `include/revng/PTML/Doxygen.h`). The system parses comment bodies, handles indentation, wraps long lines via `CommentBuilder`, and formats specialized keywords or identifiers.

```mermaid
flowchart TD
    subgraph "Doxygen Emission"
        FunctionComment["ptml::functionComment"]
        StatementComment["ptml::statementComment"]
        FreeForm["ptml::freeFormComment"]
        CommentBuilder["CommentBuilder::emit"]
        DoxygenLine["DoxygenLine"]
        DoxygenToken["DoxygenToken::emit"]
    end

    FunctionComment --> FreeForm
    StatementComment --> FreeForm
    FreeForm --> CommentBuilder
    CommentBuilder --> DoxygenLine
    DoxygenLine --> DoxygenToken
```
Sources: [lib/PTML/Doxygen.cpp:83-124](), [include/revng/PTML/Doxygen.h:29-136]()

The `CommentBuilder` structures lines into `DoxygenLine` vectors containing `DoxygenToken` items, tagging them as `doxygen.keyword`, `doxygen.identifier`, indentation, or untagged comment text.

Sources: [lib/PTML/Doxygen.cpp:24-81](), [lib/PTML/Doxygen.cpp:83-124]()

## Assembly Tags and Token Mapping

Assembly generation maps machine instructions and their metadata (such as raw bytes, instruction addresses, register names, and memory operands) into PTML tags.

```mermaid
flowchart TD
    subgraph "Assembly Translation"
        Instruction["yield::Instruction"]
        InstructionPrefixManager["InstructionPrefixManager"]
        SanitizedAddress["yield::sanitizedAddress"]
        FlattenTags["flattenTags"]
        EmbedContent["embedContentIntoTags"]
        EmitTagged["emitTagged"]
    end

    Instruction --> InstructionPrefixManager
    Instruction --> SanitizedAddress
    Instruction --> FlattenTags
    FlattenTags --> EmbedContent
    EmbedContent --> EmitTagged
```
Sources: [lib/Yield/PTML.cpp:130-184](), [lib/Yield/Assembly/LLVMTagsToPTML.cpp:14-122]()

The `InstructionPrefixManager` tracks address and byte string widths across an entire function to align disassembly listings. The `flattenTags` and `embedContentIntoTags` functions process raw instruction byte ranges into hierarchical `SortedVector<yield::TaggedString>` collections.

Sources: [lib/Yield/PTML.cpp:130-184](), [lib/Yield/Assembly/LLVMTagsToPTML.cpp:45-122]()

## System Integration Bridges

To map conceptual entities to codebase structures, the following diagrams associate high-level system functions with their exact code implementations.

### Bridge 1: PTML Generation Architecture to Source Files

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        Tags["PTML Tags & Attributes"]
        Comments["Doxygen Comments"]
        Assembly["Assembly Emitter"]
    end

    subgraph "CodeEntitySpace"
        TagHeader["include/revng/PTML/Tag.h"]
        TagImpl["lib/PTML/Tag.cpp"]
        DoxyImpl["lib/PTML/Doxygen.cpp"]
        PTMLImpl["lib/Yield/PTML.cpp"]
    end

    Tags --> TagHeader
    Tags --> TagImpl
    Comments --> DoxyImpl
    Assembly --> PTMLImpl
```
Sources: [include/revng/PTML/Tag.h:1-167](), [lib/PTML/Tag.cpp:1-48](), [lib/PTML/Doxygen.cpp:1-190](), [lib/Yield/PTML.cpp:1-113]()

### Bridge 2: Output Rendering to Subsystem Code Elements

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        SVGGraphs["Graph & CFG Rendering"]
        CCTokens["C Token Emission"]
        TypeEditing["Edit C Type Support"]
    end

    subgraph "CodeEntitySpace"
        SVGImpl["lib/Yield/SVG.cpp"]
        CMakeConfig["lib/PTML/CMakeLists.txt"]
        EditCTypeImpl["lib/EditCType/EditCType.cpp"]
    end

    SVGGraphs --> SVGImpl
    CCTokens --> CMakeConfig
    TypeEditing --> EditCTypeImpl
```
Sources: [lib/Yield/SVG.cpp:1-120](), [lib/PTML/CMakeLists.txt:1-11](), [lib/EditCType/EditCType.cpp:80-148]()

---

# Page: Yield: Disassembly, CFG and Graph Artifacts

# Yield: Disassembly, CFG and Graph Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/EarlyFunctionAnalysis/CFGHelpers.h](include/revng/EarlyFunctionAnalysis/CFGHelpers.h)
- [include/revng/EarlyFunctionAnalysis/FunctionEdgeType.h](include/revng/EarlyFunctionAnalysis/FunctionEdgeType.h)
- [include/revng/GraphLayout/Traits.h](include/revng/GraphLayout/Traits.h)
- [include/revng/Lift/LinkSupportPipe.h](include/revng/Lift/LinkSupportPipe.h)
- [include/revng/Model/DisassemblyConfiguration.h](include/revng/Model/DisassemblyConfiguration.h)
- [include/revng/Model/DisassemblyConfigurationAddressStyle.h](include/revng/Model/DisassemblyConfigurationAddressStyle.h)
- [include/revng/Model/DisassemblyConfigurationImmediateStyle.h](include/revng/Model/DisassemblyConfigurationImmediateStyle.h)
- [include/revng/Recompile/CompileModulePipe.h](include/revng/Recompile/CompileModulePipe.h)
- [include/revng/Recompile/LinkForTranslationPipe.h](include/revng/Recompile/LinkForTranslationPipe.h)
- [include/revng/Support/Assert.h](include/revng/Support/Assert.h)
- [include/revng/Yield/Assembly/DisassemblyHelper.h](include/revng/Yield/Assembly/DisassemblyHelper.h)
- [include/revng/Yield/Assembly/LLVMDisassemblerInterface.h](include/revng/Yield/Assembly/LLVMDisassemblerInterface.h)
- [include/revng/Yield/BasicBlock.h](include/revng/Yield/BasicBlock.h)
- [include/revng/Yield/CallGraphs/CallGraphSlices.h](include/revng/Yield/CallGraphs/CallGraphSlices.h)
- [include/revng/Yield/CallGraphs/Graph.h](include/revng/Yield/CallGraphs/Graph.h)
- [include/revng/Yield/ControlFlow/Configuration.h](include/revng/Yield/ControlFlow/Configuration.h)
- [include/revng/Yield/ControlFlow/Extraction.h](include/revng/Yield/ControlFlow/Extraction.h)
- [include/revng/Yield/ControlFlow/Graph.h](include/revng/Yield/ControlFlow/Graph.h)
- [include/revng/Yield/ControlFlow/NodeSizeCalculation.h](include/revng/Yield/ControlFlow/NodeSizeCalculation.h)
- [include/revng/Yield/FunctionEdgeType.h](include/revng/Yield/FunctionEdgeType.h)
- [include/revng/Yield/Instruction.h](include/revng/Yield/Instruction.h)
- [include/revng/Yield/Pipes/ProcessAssembly.h](include/revng/Yield/Pipes/ProcessAssembly.h)
- [include/revng/Yield/Pipes/ProcessCallGraph.h](include/revng/Yield/Pipes/ProcessCallGraph.h)
- [include/revng/Yield/Pipes/YieldAssembly.h](include/revng/Yield/Pipes/YieldAssembly.h)
- [include/revng/Yield/Pipes/YieldCallGraph.h](include/revng/Yield/Pipes/YieldCallGraph.h)
- [include/revng/Yield/Pipes/YieldCallGraphSlice.h](include/revng/Yield/Pipes/YieldCallGraphSlice.h)
- [include/revng/Yield/Pipes/YieldControlFlow.h](include/revng/Yield/Pipes/YieldControlFlow.h)
- [include/revng/Yield/TagAttribute.h](include/revng/Yield/TagAttribute.h)
- [include/revng/Yield/TagType.h](include/revng/Yield/TagType.h)
- [include/revng/Yield/TaggedLine.h](include/revng/Yield/TaggedLine.h)
- [include/revng/Yield/TaggedString.h](include/revng/Yield/TaggedString.h)
- [lib/EarlyFunctionAnalysis/CMakeLists.txt](lib/EarlyFunctionAnalysis/CMakeLists.txt)
- [lib/Lift/LinkSupportPipe.cpp](lib/Lift/LinkSupportPipe.cpp)
- [lib/Recompile/CompileModulePipe.cpp](lib/Recompile/CompileModulePipe.cpp)
- [lib/Support/Assert.cpp](lib/Support/Assert.cpp)
- [lib/Yield/Assembly/DisassemblyHelper.cpp](lib/Yield/Assembly/DisassemblyHelper.cpp)
- [lib/Yield/Assembly/LLVMDisassemblerInterface.cpp](lib/Yield/Assembly/LLVMDisassemblerInterface.cpp)
- [lib/Yield/CMakeLists.txt](lib/Yield/CMakeLists.txt)
- [lib/Yield/CallGraphs/CallGraphSlices.cpp](lib/Yield/CallGraphs/CallGraphSlices.cpp)
- [lib/Yield/ControlFlow/Extraction.cpp](lib/Yield/ControlFlow/Extraction.cpp)
- [lib/Yield/CrossRelations.cpp](lib/Yield/CrossRelations.cpp)
- [lib/Yield/HexDump.cpp](lib/Yield/HexDump.cpp)
- [lib/Yield/Pipes/AssemblyPipes.cpp](lib/Yield/Pipes/AssemblyPipes.cpp)
- [lib/Yield/Pipes/CFGPipes.cpp](lib/Yield/Pipes/CFGPipes.cpp)
- [lib/Yield/Pipes/CallGraphPipes.cpp](lib/Yield/Pipes/CallGraphPipes.cpp)
- [lib/Yield/Verify.cpp](lib/Yield/Verify.cpp)
- [tests/unit/Location.cpp](tests/unit/Location.cpp)

</details>



The Yield library (`lib/Yield` and `lib/Yield/Pipes`) is responsible for generating human-readable and machine-analyzable representation artifacts of binary code. It provides disassembly helpers built on top of LLVM's Machine Code (MC) layer, translates Early Function Analysis (EFA) control flow structures into queryable TupleTree representations, builds call graphs and cross-relations, and renders control flow graphs (CFGs), call graphs, and disassembly views into SVG and PTML (Program Text Markup Language) formats utilizing Sugiyama graph layout algorithms.

---

## 1. Disassembly Infrastructure and LLVM MC Integration

The disassembly subsystem bridges raw binary buffers and architectural metadata with LLVM's MC disassembler components. 

### `LLVMDisassemblerInterface`
Defined in `[lib/Yield/Assembly/LLVMDisassemblerInterface.cpp](),` `LLVMDisassemblerInterface` initializes and wraps the LLVM target-specific disassembler, subtarget information, register information, assembly information, and instruction printer (`[lib/Yield/Assembly/LLVMDisassemblerInterface.cpp:31-114]()`). 
- It ensures target disassemblers are initialized exactly once via `ensureDisassemblersWereInitializedOnce()` (`[lib/Yield/Assembly/LLVMDisassemblerIntel.cpp:19-28]()`).
- It configures instruction printing options based on `model::DisassemblyConfiguration`, supporting alternative immediate styles (Decimal, CHexadecimal, AsmHexadecimal) and architectural instruction dialects (such as AT&T vs. Intel syntax on x86) (`[lib/Yield/Assembly/LLVMDisassemblerInterface.cpp:85-110]()`).
- The `disassemble()` method takes a `MetaAddress`, a raw byte buffer slice, and an `llvm::MCDisassembler`, feeding them to `MCDisassembler::getInstruction()` to yield an `llvm::MCInst` and consumed byte length (`[lib/Yield/Assembly/LLVMDisassemblerInterface.cpp:116-141]()`).

### `DissassemblyHelper`
Coordinated through `DissassemblyHelper` in `[lib/Yield/Assembly/DisassemblyHelper.cpp]()`, disassembly iterates over basic blocks retrieved from EFA metadata (`efa::ControlFlowGraph`).
- `DissassemblyHelper::disassemble()` maps each `efa::BasicBlock` to a `yield::BasicBlock`, extracting raw instruction bytes using `RawBinaryView` and decoding them instruction-by-instruction (`[lib/Yield/Assembly/DisassemblyHelper.cpp:109-169]()`).
- It analyzes basic block successor edges to determine whether jump target labels are strictly required (`analyzeBasicBlocks`, `[lib/Yield/Assembly/Disanalysis/DisassemblyHelper.cpp:47-107]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      BinaryInput["Binary Input Buffer"]
      EFA_CFG["EFA Control Flow Graph"]
      YieldFunc["Yield Function TupleTree"]
    end

    subgraph "Code Entity Space"
      ProcAsm["revng::pypeline::piperuns::ProcessAssembly"] --> DH["DissassemblyHelper"]
      DH --> LLVMDI["yield::LLVMDisassemblerInterface"]
      LLVMDI --> MCInst["llvm::MCInst & Printer"]
    end

    BinaryInput --> ProcAsm
    EFA_CFG --> ProcAsm
    DH --> YieldFunc
```
*Sources: `[lib/Yield/Assembly/LLVMDisassemblerInterface.cpp:30-114](), [lib/Yield/Assembly/DisassemblyHelper.cpp:24-114](), [lib/Yield/Pipes/AssemblyPipes.cpp:21-50]()`*

---

## 2. Yield Data Model and TupleTree Schemas

Yield relies heavily on revng's TupleTree infrastructure to define strongly typed, serializable AST-like structures for assembly, functions, basic blocks, and cross-relations.

- **Schemas**: Defined via YAML schemas (`yield-internal-schema.yml` and `yield-cross-relations.yml`), which are processed by `target_tuple_tree_generator()` in CMake (`[lib/Yield/CMakeLists.txt:49-84]()`).
- **Data Structures**:
  - `yield::Function`: Represents a disassembled function, containing basic blocks (`yield::BasicBlock`) and entry addresses (`[lib/Yield/Assembly/DisassemblyHelper.cpp:118-120]()`).
  - `yield::BasicBlock`: Encapsulates basic block IDs, block end addresses, successors, and instruction lists (`[lib/Yield/Assembly/DisassemblyHelper.cpp:129-135]()`).
  - `yield::Instruction`: Holds instruction addresses, opcode identifiers, comments, and decoding errors (`[lib/Yield/Assembly/DisassemblyHelper.cpp:164-169]()`).

---

## 3. Control Flow Extraction and Analysis

Control flow structures from Early Function Analysis (EFA) are translated into Yield-compatible graph abstractions.

- **Extraction & Conversion**: Modules under `lib/Yield/ControlFlow/` (`ConvertFromEFA.cpp`, `Extraction.cpp`, `FallthroughDetection.cpp`) ingest `efa::ControlFlowGraph` instances and produce structured block sequences and control-flow region maps.
- **Fallthrough & Predecessors**: `analyzeBasicBlocks()` determines if consecutive blocks share linear execution paths, allowing unnecessary assembly labels to be pruned (`[lib/Yield/Assembly/DisassemblyHelper.cpp:47-107]()`).

---

## 4. Call Graphs and Cross-Relations

Inter-procedural relations are maintained using `CrossRelations`, which aggregates call sites across all functions and dynamic imports.

### `CrossRelations` Implementation
- `CrossRelations::CrossRelations()` iterates over all binary functions and imported dynamic functions, inspecting EFA basic block successors for `efa::CallEdge` entries (`[lib/Yield/CrossRelations.cpp:17-69]()`).
- It maps each callee location to the set of calling basic block locations (`IsCalledFrom()`).
- `toCallGraph()` and `toYieldGraph()` convert the cross-relation database into graph structures (`GenericGraph` and `yield::calls::PreLayoutGraph`) suitable for layout and rendering (`[lib/Yield/CrossRelations.cpp:83-148]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      CFGCollection["SortedVector<efa::ControlFlowGraph>"]
      CrossRelArtifact["CrossRelations TupleTree"]
      CallGraphSVG["Call Graph SVG Output"]
    end

    subgraph "Code Entity Space"
      ProcessCG["revng::pypeline::piperuns::ProcessCallGraph"] --> CRImpl["yield::crossrelations::CrossRelations"]
      CRImpl --> ToYG["CrossRelations::toYieldGraph()"]
      ToYG --> YieldCG["yield::svg::callGraph()"]
    end

    CFGCollection --> ProcessCG
    ProcessCG --> CrossRelArtifact
    CrossRelArtifact --> YieldCG
    YieldCG --> CallGraphSVG
```
*Sources: `[lib/Yield/CrossRelations.cpp:17-148](), [lib/Yield/Pipes/CallGraphPipes.cpp:19-37](), [include/revng/Yield/Pipes/ProcessCallGraph.h:30-53]()`*

---

## 5. Pipeline Integration, SVG, and PTML Output

Yield pipes integrate into revng's pipeline framework (`pypeline`) to produce artifact files like assembly listings, annotated hex dumps, CFG SVGs, and call graph SVGs.

### Pipe Run Classes
- **`ProcessAssembly` & `YieldAssembly`**: `ProcessAssembly` disassembles functions into `yield::Function` TupleTrees (`[lib/Yield/Pipes/AssemblyPipes.cpp:21-50]()`). `YieldAssembly` formats the function comments and assembly instructions into PTML/HTML strings (`[lib/Yield/Pipes/AssemblyPipes.cpp:52-77]()`).
- **`ProcessCallGraph`, `YieldCallGraph`, & `YieldCallGraphSlice`**: Compute cross-relations across functions and generate whole-program call graphs or individual function call slices rendered to SVG (`[lib/Yield/Pipes/CallGraphPipes.cpp:19-49]()`).
- **`YieldCFG`**: Renders function-level control flow graphs into SVG markup (`[lib/Yield/Pipes/CFGPipes.cpp:12-21]()`).
- **Hex Dump Generation**: `outputHexDump` in `[lib/Yield/HexDump.cpp:34-175]()` pairs raw binary views with instruction intervals to construct interactive PTML-annotated memory hexdumps.

---
Sources: `[lib/Yield/CMakeLists.txt:1-90](), [lib/Yield/Assembly/LLVMDisassemblerInterface.cpp:30-141](), [lib/Yield/Assembly/DisassemblyHelper.cpp:24-169](), [lib/Yield/CrossRelations.cpp:17-148](), [lib/Yield/HexDump.cpp:34-175](), [lib/Yield/Pipes/AssemblyPipes.cpp:21-77](), [lib/Yield/Pipes/CallGraphPipes.cpp:19-49](), [lib/Yield/Pipes/CFGPipes.cpp:12-21]()`

---

# Page: Recompilation and Translation

# Recompilation and Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Recompile/LinkForTranslation.h](include/revng/Recompile/LinkForTranslation.h)
- [include/revng/Runtime/PlainMetaAddress.h](include/revng/Runtime/PlainMetaAddress.h)
- [lib/Recompile/CMakeLists.txt](lib/Recompile/CMakeLists.txt)
- [lib/Recompile/LinkForTranslation.cpp](lib/Recompile/LinkForTranslation.cpp)
- [share/revng/early-linked.c](share/revng/early-linked.c)
- [share/revng/support.c](share/revng/support.c)
- [share/revng/support.h](share/revng/support.h)

</details>



### Purpose and Scope

This page documents the recompilation and translation subsystem in `revng`, which is responsible for taking translated and compiled object files and turning them into fully runnable native binaries. This involves orchestrating system linkers, remapping binary segments from the original input using tools like `dd`, `truncate`, and `objcopy`, configuring program headers, setting up auxiliary vectors, and linking against the `revng` runtime support libraries (`support.c` and `early-linked.c`).

---

## LinkForTranslation Architecture and Implementation

The `linkForTranslation` function orchestrates the creation of a runnable binary from a translated object file and the original binary model. It is declared in `include/revng/Recompile/LinkForTranslation.h:9-12` and implemented in `lib/Recompile/LinkForTranslation.cpp:1-353`.

The core orchestration relies on the `CommandList` and `Command` classes defined in `lib/Recompile/LinkForTranslation.cpp:84-135`. `CommandList` manages a sequence of shell commands (invoked via `::Runner.run`) along with temporary files needed during the pipeline execution `[lib/Recompile/LinkForTranslation.cpp:93-135]`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Binary Input"] --> B["Link For Translation Orchestrator"]
        B --> C["Segment Extraction & Truncation"]
        C --> D["ELF Object Rewriting via Objcopy"]
        D --> E["Linker Invocation with LD.BFD"]
    end
    subgraph "CodeEntitySpace"
        A --> F["model::Binary"]
        B --> G["linkForTranslation()"]
        C --> H["linkingArgs()"]
        D --> I["CommandList::run()"]
        E --> J["TemporaryFile"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
    style I fill:#fff,stroke:#000,stroke-width:2px
    style J fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 1: Linking and Translation Pipeline Architecture mapping natural language concepts to `revng` C++ classes and functions.*

Sources: `include/revng/Recompile/LinkForTranslation.h:9-12`, `lib/Recompile/LinkForTranslation.cpp:84-205`

---

## Segment Extraction and Binary Reconstruction

To preserve memory layouts and data segments from the original input binary, `linkingArgs` iterates over the segments defined in `model::Binary`, extracts raw segment data using `dd`, adjusts their virtual sizes via `truncate`, and converts them into linkable ELF object files using `objcopy` `[lib/Recompile/LinkForTranslation.cpp:137-205]`.

Additionally, program header symbols (`e_phnum`, `e_phentsize`, and `phdr_address`) are dynamically computed from the ELF headers of the target binary and passed as linker flags (`--defsym`) so that runtime components can inspect program headers `[lib/Recompile/LinkForTranslation.cpp:52-82]`.

Sources: `lib/Recompile/LinkForTranslation.cpp:52-205`

---

## Runtime Support and Stack Preparation

Recompiled binaries generated by `revng` require specialized runtime support to initialize registers, handle signals, and set up the initial stack and auxiliary vector (`auxv`). These routines are implemented in `share/revng/support.c` and `share/revng/support.h`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        K["Stack Preparation"] --> L["Auxiliary Vector Setup"]
        L --> M["Target Register Mapping"]
        M --> M1["x86_64 Registers"]
        M --> M2["ARM/MIPS/S390X Registers"]
    end
    subgraph "CodeEntitySpace"
        K --> N["prepare_stack()"]
        L --> O["PUSH_AUX()"]
        M --> P["target_reg"]
        M1 --> Q["REGISTER_RAX"]
        M2 --> R["SWAP()"]
    end
    
    style K fill:#fff,stroke:#000,stroke-width:2px
    style L fill:#fff,stroke:#000,stroke-width:2px
    style M fill:#fff,stroke:#000,stroke-width:2px
    style M1 fill:#fff,stroke:#000,stroke-width:2px
    style M2 fill:#fff,stroke:#000,stroke-width:2px
    style N fill:#fff,stroke:#000,stroke-width:2px
    style O fill:#fff,stroke:#000,stroke-width:2px
    style P fill:#fff,stroke:#000,stroke-width:2px
    style Q fill:#fff,stroke:#000,stroke-width:2px
    style R fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 2: Runtime Environment Setup bridging conceptual stack initialization to concrete functions and types in `support.c` and `support.h`.*

The `prepare_stack` function configures command-line arguments, environment variables, platform strings, random entropy pointers, and auxiliary vector entries such as `AT_PHDR`, `AT_ENTRY`, `AT_PAGESZ`, and `AT_RANDOM` `[share/revng/support.c:63-205]`.

Target register types (`target_reg`) and endianness swapping macros (`SWAP`) are conditionally defined based on the compilation target architecture (`arm`, `aarch64`, `x86_64`, `i386`, `mips`, `mipsel`, `s390x`) `[share/revng/support.h:19-94]`. For instance, x86_64 specific register offsets (e.g., `REGISTER_RAX = 0x8250`, `REGISTER_RSP = 0x8270`) are explicitly mapped `[share/revng/support.h:38-64]`.

Sources: `share/revng/support.c:63-205`, `share/revng/support.h:19-94`

---

## Early-Linked Modules and Artifacts

The early-linked module (`share/revng/early-linked.c`) preserves references to crucial symbols required throughout the lifting and recompilation phases, preventing dead-strip or optimization dropouts of runtime hooks `[share/revng/early-linked.c:1-22]`. It also defines metadata structures like `PlainMetaAddress` and its initialization helper `set_PlainMetaAddress` `[share/revng/early-linked.c:23-33]`, which is also declared in `include/revng/Runtime/PlainMetaAddress.h:9-21`.

The recompilation pipeline library (`revngRecompile`) is structured via CMake configuration in `lib/Recompile/CMakeLists.txt:5-11`, incorporating:
* `LinkForTranslation.cpp`
* `OriginalAssemblyAnnotationWriter.cpp`
* `CompileModulePipe.cpp`

Sources: `share/revng/early-linked.c:1-33`, `include/revng/Runtime/PlainMetaAddress.h:9-21`, `lib/Recompile/CMakeLists.txt:5-11`

---

# Page: Pipeline System (Pipebox / Pypeline)

# Pipeline System (Pipebox / Pypeline)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)

</details>



The Pipeline System—comprising **Pipebox** (the C++ runtime engine and container/pipe registry) and **Pypeline** (the Python orchestration layer and CLI interface)—serves as the core execution framework for `revng`. It manages data flow, declarative task sequencing, dependency tracking, and containerized intermediate artifacts across the binary analysis and decompilation workflow.

For detailed information about specific aspects of the pipeline, refer to the child pages:
- [Pipeline Architecture](#10.1) — Pipeline declarative definitions, branches, savepoints, artifacts, and registration.
- [Container and Data Flow Management](#10.2) — Container types, `ObjectID`, requests, savepoints, and storage providers.
- [LLVM Module Management](#10.3) — `LLVMContainer`, `MergeLLVMModules`, and module cloning/merging operations.
- [Python Bindings, CLI and Daemon](#10.4) — `_pipebox` nanobind bindings, CLI commands, daemon servers, and the project API.

Sources: [python/revng/internal/pipeline.yml:1-50](), [lib/Pipebox/Pipebox.cpp:62-91]()

## Pipeline Architecture and Declarative Workflow

Pipelines in `revng` are defined declaratively via YAML configurations [python/revng/internal/pipeline.yml:1-20]() and executed through registered C++ components [lib/Pipebox/Pipebox.cpp:62-172](). The execution flow is structured around branches, tasks, pipes, and savepoints that capture intermediate states like lifted bitcode, control-flow graphs, and isolated functions.

```mermaid
flowchart TD
    subgraph "Pipeline Space (Python / YAML)"
        YAML[""python/revng/internal/pipeline.yml""] -->|"defines branches & tasks"| Pypeline[""pypeline CLI / Daemon""]
    end

    subgraph "Execution Space (C++ / Pipebox)"
        Pypeline -->|"invokes via nanobind"| Pipebox[""lib/Pipebox/Pipebox.cpp""]
        Pipebox -->|"registers pipes & containers"| Runner[""Pipeline Execution Engine""]
    end

    subgraph "Artifact Space"
        Runner -->|"produces savepoints & artifacts"| Artifacts[""Lifted BC, CFG, Decompiled C""]
    end
```
*Figure 1: Bridge from declarative pipeline definitions to C++ execution via Pipebox.*

For details, see [Pipeline Architecture](#10.1).

Sources: [python/revng/internal/pipeline.yml:1-20](), [lib/Pipebox/Pipebox.cpp:62-172]()

## Container and Data Flow Management

Data passing through the pipeline is encapsulated within specialized containers registered in `lib/Pipebox/Pipebox.cpp`. These containers manage binary blobs, LLVM modules, MLIR Clift modules, control-flow graph maps, and yields. Fine-grained tracking is achieved using `ObjectID` identifiers and request objects that map targets to containers.

```mermaid
classDiagram
    class ContainerBase {
        <<abstract>>
    }
    class BinariesContainer {
        +parseBinary()
    }
    class LLVMRootContainer {
        +llvm::Module& getModule()
    }
    class CliftFunctionContainer {
        +getModule(ObjectID)
    }
    class CFGMap {
        +map~MetaAddress, CFG~
    }

    ContainerBase <|-- BinariesContainer
    ContainerBase <|-- LLVMRootContainer
    ContainerBase <|-- CliftFunctionContainer
    ContainerBase <|-- CFGMap
```
*Figure 2: Container hierarchy managed by the Pipebox storage subsystem.*

For details, see [Container and Data Flow Management](#10.2).

Sources: [python/revng/internal/pipeline.yml:21-76](), [lib/Pipebox/Pipebox.cpp:71-90]()

## LLVM Module Management

LLVM modules form the backbone of binary lifting and early-stage analysis. The pipeline provides dedicated utilities to manipulate, clone, and merge LLVM modules across functions and roots. For instance, `MergeLLVMModules` combines discrete function modules into a single monolithic root module [lib/Pipebox/MergeLLVMModules.cpp:9-18]().

```mermaid
flowchart TD
    InputMod[""LLVMFunctionContainer (lib/Pipebox/MergeLLVMModules.h)""] -->|"cloneIntoContext"| Clone[""Context-Cloned Function Module""]
    Clone -->|"linkFunctionModules"| Merge[""MergeLLVMModules::run (lib/Pipebox/MergeLLVMModules.cpp)""]
    Merge -->|"produces"| OutputMod[""LLVMRootContainer""]
```
*Figure 3: Module merging workflow in LLVM Module Management.*

For details, see [LLVM Module Management](#10.3).

Sources: [include/revng/Pipebox/MergeLLVMModules.h:12-36](), [lib/Pipebox/MergeLLVMModules.cpp:5-19]()

## Python Bindings, CLI and Daemon

The C++ pipeline core is exposed to Python through `nanobind` extensions [lib/Pipebox/CMakeLists.txt:30](). This binding layer powers the `pypeline` command-line interface, background daemon/RSS servers, and the high-level Python project API that script analysis workflows, query pipeline states, and extract artifacts.

```mermaid
flowchart LR
    CLI[""pypeline CLI / Daemon""] -->|"calls project API"| Nanobind[""_pipebox (lib/Pipebox/Pipebox.cpp)""]
    Nanobind -->|"invokes C++ passes"| Engine[""Pipebox Engine""]
    Engine -->|"returns results"| CLI
```
*Bridging Python user tools to the C++ Pipebox execution core.*

For details, see [Python Bindings, CLI and Daemon](#10.4).

Sources: [lib/Pipebox/CMakeLists.txt:5-31](), [lib/Pipebox/Pipebox.cpp:1-172]()

---

# Page: Pipeline Architecture

# Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PipeboxCommon/Common.h](include/revng/PipeboxCommon/Common.h)
- [include/revng/PipeboxCommon/Concepts.h](include/revng/PipeboxCommon/Concepts.h)
- [include/revng/PipeboxCommon/Helpers/PipeRunPipes/Base.h](include/revng/PipeboxCommon/Helpers/PipeRunPipes/Base.h)
- [include/revng/PipeboxCommon/Helpers/PipeRunPipes/FunctionPipe.h](include/revng/PipeboxCommon/Helpers/PipeRunPipes/FunctionPipe.h)
- [include/revng/PipeboxCommon/Helpers/PipeRunPipes/Helpers.h](include/revng/PipeboxCommon/Helpers/PipeRunPipes/Helpers.h)
- [include/revng/PipeboxCommon/Helpers/PipeRunPipes/SingleOutputPipe.h](include/revng/PipeboxCommon/Helpers/PipeRunPipes/SingleOutputPipe.h)
- [include/revng/PipeboxCommon/Helpers/PipeRunPipes/TypeDefinitionPipe.h](include/revng/PipeboxCommon/Helpers/PipeRunPipes/TypeDefinitionPipe.h)
- [include/revng/PipeboxCommon/Helpers/Python/SignatureHelper.h](include/revng/PipeboxCommon/Helpers/Python/SignatureHelper.h)
- [include/revng/PipeboxCommon/Helpers/Registrars.h](include/revng/PipeboxCommon/Helpers/Registrars.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [python/revng/internal/pipebox.py](python/revng/internal/pipebox.py)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)
- [python/revng/pypeline/pipeline-description-schema.yml](python/revng/pypeline/pipeline-description-schema.yml)
- [python/revng/pypeline/pipeline_parser.py](python/revng/pypeline/pipeline_parser.py)
- [python/revng/pypeline/schema.yml](python/revng/pypeline/schema.yml)
- [python/revng/pypeline/task/pipe.py](python/revng/pypeline/task/pipe.py)
- [tests/pypeline/cpp/pipeline.yml](tests/pypeline/cpp/pipeline.yml)
- [tests/pypeline/python/pipeline.yml](tests/pypeline/python/pipeline.yml)

</details>



## Purpose and Scope

This document explains the **Pipebox** pipeline orchestration framework (`lib/Pipebox/Pipebox.cpp`), which manages the transformation of binaries from initial input to decompiled output. It covers the declarative pipeline definition schema (`python/revng/internal/pipeline.yml`), branch-based workflow orchestration, savepoints, artifacts, and C++ component registration via `revng::pypeline` helpers (`include/revng/PipeboxCommon/Helpers/Registrars.h`).

For container implementations and data flow patterns, see [Container and Data Flow Management](#10.2). For LLVM module management, see [LLVM Module Management](#10.3).

## Pipebox Architecture Overview

Pipebox is a declarative orchestration engine combining Python-based pipeline parsing (`python/revng/pypeline/pipeline_parser.py`) with C++ transformation execution. The architecture separates declarative specifications from concrete execution through typed containers, stateless pipes, model-aware piperuns, and state-updating analyses.

```mermaid
graph TB
    subgraph "Python Definition Layer"
        YAML["python/revng/internal/pipeline.yml"] --> PARSER["python/revng/pypeline/pipeline_parser.py:PipelineParser"]
    end
    
    subgraph "Orchestration Layer"
        PARSER --> NODE["python/revng/pypeline/pipeline_node.py:PipelineNode"]
        NODE --> SAVEPOINT["python/revng/pypeline/task/savepoint.py:SavePoint"]
        NODE --> PIPE["python/revng/pypeline/task/pipe.py:Pipe"]
    end
    
    subgraph "C++ Execution Layer"
        PIPE --> REGISTRY["revng::pypeline::native::Registry<br/>include/revng/PipeboxCommon/Helpers/Native/Registry.h"]
        REGISTRY --> REGISTRATION["lib/Pipebox/Pipebox.cpp:RegisterPipe"]
        REGISTRATION --> PIPERUN["revng::pypeline::piperuns::<br/>FunctionPipe / SingleOutputPipe"]
    end
    
    subgraph "State Layer"
        PIPERUN --> MODEL["revng::Model<br/>include/revng/PipeboxCommon/Model.h"]
        PIPERUN --> CONTAINER["revng::pypeline::Container<br/>include/revng/PipeboxCommon/Concepts.h"]
    end
```

**Pipeline Architecture and Control Flow**

Sources: [python/revng/internal/pipeline.yml](), [python/revng/pypeline/pipeline_parser.py:45-118](), [lib/Pipebox/Pipebox.cpp:1-149]()

## Declarative Pipeline Definition (`pipeline.yml`)

The complete pipeline workflow is specified declaratively in `python/revng/internal/pipeline.yml`. The YAML schema (`python/revng/pypeline/schema.yml`) validates container declarations, artifact categories, analysis lists, and branch tasks.

### Container Declarations

Containers define typed storage units flowing through pipeline branches. Each container is mapped to a concrete C++ container class registered via `RegisterContainer` [include/revng/PipeboxCommon/Helpers/Registrars.h:89-119]().

```yaml
containers:
  - name: binaries-container
    type: BinariesContainer
  - name: llvm-root
    type: LLVMRootContainer
  - name: cfg-map
    type: CFGMap
```

Sources: [python/revng/internal/pipeline.yml:21-76](), [lib/Pipebox/Pipebox.cpp:71-90]()

### Branches and Tasks

Branches represent directed acyclic sequences of transformation tasks, inheriting state from parent branches via the `from` property [python/revng/pypeline/schema.yml:49-52]().

```yaml
branches:
  lift:
    tasks:
      - pipe: import-files
        arguments: [binaries-container]
      - pipe: lift
        arguments: [binaries-container, llvm-root]
      - savepoint: lifted
        containers: [llvm-root]
        artifacts:
          - name: lift
            container: llvm-root
            category: debug
            filename: lifted.bc
```

Sources: [python/revng/internal/pipeline.yml:115-156](), [python/revng/pypeline/schema.yml:40-60]()

## Savepoints and Artifacts

### Savepoints

Savepoints (`SavePoint`) establish incremental checkpoints across container states. When a branch executes, savepoints cache container contents to avoid redundant computations. They implement persistence through container serialization `Container::serialize()` and deserialization `Container::deserialize()` [include/revng/PipeboxCommon/Concepts.h:33-41]().

```mermaid
graph LR
    SUB["Task Execution<br/>revng::pypeline::PipelineNode"] --> CHECK["SavePoint::to_save<br/>Containers"]
    CHECK --> SERIALIZE["Container::serialize()<br/>ObjectID -> Buffer"]
    SERIALIZE --> STORE["Storage Provider<br/>FileProvider"]
    STORE --> CACHE["Cached Savepoint State"]
```

**Savepoint Caching Data Flow**

Sources: [python/revng/pypeline/pipeline_parser.py:153-163](), [include/revng/PipeboxCommon/Concepts.h:27-42]()

### Artifacts

Artifacts expose container contents as user-facing or automation-readable files. Defined within savepoints or tasks, artifacts reference a specific container and category (`user`, `automation`, `metadata`, `debug`) [python/revng/internal/pipeline.yml:5-20]().

```yaml
artifacts:
  - name: emit-cfg
    description: "YAML file containing control-flow graphs per function."
    container: cfg-map
    category: debug
```

Sources: [python/revng/internal/pipeline.yml:5-20](), [python/revng/pypeline/schema.yml:192-229]()

## Pipebox C++ Registration Mechanism

C++ pipes, analyses, and containers are registered into the native and Python registries using macro wrappers defined in `lib/Pipebox/Pipebox.cpp` and `include/revng/PipeboxCommon/Helpers/Registrars.h`.

```mermaid
graph TB
    subgraph "C++ Registration Space"
        MACRO["REGISTER(TYPE, NAME)<br/>lib/Pipebox/Pipebox.cpp:62"] --> REGCLASS["RegisterPipe&lt;T&gt;<br/>RegisterContainer&lt;T&gt;<br/>RegisterAnalysis&lt;T&gt;"]
    end
    
    subgraph "Registry Structures"
        REGCLASS --> NATIVEREG["native::Registry<br/>include/revng/PipeboxCommon/Helpers/Native/Registry.h"]
        REGCLASS --> PYREG["python::Registry<br/>nanobind bindings"]
    end
    
    subgraph "Execution Binding"
        NATIVEREG --> PYPECLI["pypeline CLI / Daemon<br/>python/revng/internal/pipebox.py"]
        PYREG --> NANOBIND["_pipebox nanobind module"]
    end
```

**C++ Component Registration Flow**

### Registration Macros and Templates

Components are exposed using static registration templates:

```cpp
#define REGISTER(TYPE, NAME) \
  static Register##TYPE<NAME> CONCAT3(TYPE, _, __COUNTER__)

REGISTER(Container, LLVMRootContainer);
REGISTER(Pipe, FixPointerSize);
REGISTER(FunctionPipeRun, Isolate);
REGISTER(SingleOutputPipeRun, Lift);
REGISTER(Analysis, DetectABI);
```

These templates populate `native::Registry` and register Python bindings via `nanobind` [include/revng/PipeboxCommon/Helpers/Registrars.h:49-119](), allowing `python/revng/internal/pipebox.py` to transparently route native tasks.

Sources: [lib/Pipebox/Pipebox.cpp:58-169](), [include/revng/PipeboxCommon/Helpers/Registrars.h:49-119](), [python/revng/internal/pipebox.py:28-40]()

---

# Page: Container and Data Flow Management

# Container and Data Flow Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/EmitC.h](include/revng/CliftPipes/EmitC.h)
- [include/revng/CliftPipes/EmitCAsDirectory.h](include/revng/CliftPipes/EmitCAsDirectory.h)
- [include/revng/CliftPipes/EmitCAsSingleFile.h](include/revng/CliftPipes/EmitCAsSingleFile.h)
- [include/revng/CliftPipes/Headers.h](include/revng/CliftPipes/Headers.h)
- [include/revng/LLMRename/LLMRenameAnalysis.h](include/revng/LLMRename/LLMRenameAnalysis.h)
- [include/revng/Pipebox/Containers.h](include/revng/Pipebox/Containers.h)
- [lib/CliftPipes/CMakeLists.txt](lib/CliftPipes/CMakeLists.txt)
- [lib/CliftPipes/EmitCAsSingleFile.cpp](lib/CliftPipes/EmitCAsSingleFile.cpp)
- [lib/CliftPipes/Headers.cpp](lib/CliftPipes/Headers.cpp)
- [lib/LLMRename/LLMRenameAnalysis.cpp](lib/LLMRename/LLMRenameAnalysis.cpp)
- [python/revng/pypeline/analysis.py](python/revng/pypeline/analysis.py)
- [python/revng/pypeline/container.py](python/revng/pypeline/container.py)
- [python/revng/pypeline/daemon/daemon.py](python/revng/pypeline/daemon/daemon.py)
- [python/revng/pypeline/object.py](python/revng/pypeline/object.py)
- [python/revng/pypeline/pipeline.py](python/revng/pypeline/pipeline.py)
- [python/revng/pypeline/pipeline_node.py](python/revng/pypeline/pipeline_node.py)
- [python/revng/pypeline/schedule/schedule.py](python/revng/pypeline/schedule/schedule.py)
- [python/revng/pypeline/schedule/scheduled_task.py](python/revng/pypeline/schedule/scheduled_task.py)
- [python/revng/pypeline/storage/__init__.py](python/revng/pypeline/storage/__init__.py)
- [python/revng/pypeline/storage/local_provider.py](python/revng/pypeline/storage/local_provider.py)
- [python/revng/pypeline/storage/memory.py](python/revng/pypeline/storage/memory.py)
- [python/revng/pypeline/storage/null.py](python/revng/pypeline/storage/null.py)
- [python/revng/pypeline/storage/rss.py](python/revng/pypeline/storage/rss.py)
- [python/revng/pypeline/storage/storage_provider.py](python/revng/pypeline/storage/storage_provider.py)
- [python/revng/pypeline/task/requests.py](python/revng/pypeline/task/requests.py)
- [python/revng/pypeline/task/savepoint.py](python/revng/pypeline/task/savepoint.py)
- [python/revng/pypeline/utils/__init__.py](python/revng/pypeline/utils/__init__.py)
- [python/revng/pypeline/utils/pipeline.py](python/revng/pypeline/utils/pipeline.py)
- [tests/pypeline/cpp/python_cpp_test.py](tests/pypeline/cpp/python_cpp_test.py)
- [tests/pypeline/python/test_all.py](tests/pypeline/python/test_all.py)

</details>



## Purpose and Scope

This document details container management, object identification, persistence savepoints, storage providers, and scheduling in revng's Python-based pipeline orchestration framework (`pypeline`). It explains how typed containers manage binary artifacts, functions, and types, how `ObjectID` tracks domain entities, and how storage providers (`LocalStorageProvider`, `InMemoryStorageProvider`, `NullStorageProvider`) handle incremental caching and database transactions.

Sources: [python/revng/pypeline/container.py:1-135](), [python/revng/pypeline/storage/storage_provider.py:1-103]()

---

## Container Types and Serialization

Containers in `pypeline` manage objects of specific kinds (e.g., binaries, functions, types). The core abstraction is the `Container` base class, which defines methods for serialization, deserialization, and verification.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    Container["Container (container.py)"] --> ContainerDeclaration["ContainerDeclaration"]
    Container --> ContainerFormat["ContainerFormat (AUTO, TAR, YAML)"]
    Container --> ObjectSet["ObjectSet"]
    LocalStorageProvider["LocalStorageProvider (local_provider.py)"] --> StorageProvider["StorageProvider (storage_provider.py)"]
    InMemoryStorageProvider["InMemoryStorageProvider (memory.py)"] --> StorageProvider
    NullStorageProvider["NullStorageProvider (null.py)"] --> StorageProvider
    end

    subgraph "NaturalLanguageSpace"
    NC["Container Types"] --> Container
    SP["Storage Backends"] --> StorageProvider
    end
    
    NC -.-> Container
    SP -.-> StorageProvider
```

**Container and Storage Code Entities**

This diagram bridges natural language concepts of container types and storage backends to their respective Python classes in `revng.pypeline`.

Sources: [python/revng/pypeline/container.py:26-217](), [python/revng/pypeline/storage/storage_provider.py:155-201]()

### Container Interface and Formats

The `Container` abstract base class requires implementations for `objects()`, `deserialize()`, `serialize()`, `set_is_disposable()`, `dispose_if_possible()`, `mime_type()`, and `verify()` [python/revng/pypeline/container.py:131-200](). Serialization formats are governed by `ContainerFormat`, supporting `YAML`, `TAR`, and `AUTO` (output-only raw emission) [python/revng/pypeline/container.py:26-51](). `ContainerDeclaration` binds container names to specific container classes in pipeline graphs [python/revng/pypeline/container.py:78-100]().

Sources: [python/revng/pypeline/container.py:26-217]()

---

## Object Identification and ObjectSet

Data items inside containers are identified using `ObjectID` instances grouped within an `ObjectSet` structure, ensuring that individual functions, types, or basic blocks can be tracked across pipeline transformations and cached selectively.

Sources: [python/revng/pypeline/container.py:20-21](), [python/revng/pypeline/storage/storage_provider.py:19]()

---

## Savepoints and Storage Providers

Savepoints define checkpoints in the pipeline where container state is persisted. A `SavePointsRange` represents a subtree of savepoints using integer bounds determined via depth-first search traversal of the pipeline graph [python/revng/pypeline/storage/storage_provider.py:73-103]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    SP["StorageProvider"] --> LSP["LocalStorageProvider"]
    SP --> IMSP["InMemoryStorageProvider"]
    SP --> NSP["NullStorageProvider"]
    LSP --> SQL["SQLiteDatabase"]
    IMSP --> MEM["In-Memory Dicts"]
    NSP --> NIL["No-op Store"]
    end

    subgraph "NaturalLanguageSpace"
    SPS["SQLite Storage"] --> LSP
    IMS["In-Memory Cache"] --> IMSP
    NUL["Null Storage"] --> NSP
    end

    SPS -.-> LSP
    IMS -.-> IMSP
    NUL -.-> NSP
```

**Storage Provider Architecture**

Relates storage abstractions to concrete Python classes implementing `StorageProvider`.

Sources: [python/revng/pypeline/storage/storage_provider.py:155-201](), [python/revng/pypeline/storage/local_provider.py:1-167](), [python/revng/pypeline/storage/memory.py:41-142](), [python/revng/pypeline/storage/null.py:27-112]()

### Storage Provider Implementations

- **`LocalStorageProvider`**: Uses SQLite databases with custom temporary tables (`model_paths_{uuid}`, `additional_objects_{uuid}`, `invalidated_objects_{uuid}`) to execute efficient object invalidation and caching queries [python/revng/pypeline/storage/local_provider.py:48-167]().
- **`InMemoryStorageProvider`**: Maintains internal dictionaries mapping `ContainerLocation` to object byte buffers for lightweight testing [python/revng/pypeline/storage/memory.py:75-142]().
- **`NullStorageProvider`**: Acts as a no-op backend that stores nothing and caches nothing while preserving interface compatibility [python/revng/pypeline/storage/null.py:51-112]().

Sources: [python/revng/pypeline/storage/local_provider.py:48-167](), [python/revng/pypeline/storage/memory.py:75-142](), [python/revng/pypeline/storage/null.py:51-112]()

---

## Scheduling and Task Execution

The `Schedule` class constructs a Directed Acyclic Graph (DAG) of scheduled tasks (`PipeScheduledTask`, `SavepointScheduledTask`) required to fulfill user requests [python/revng/pypeline/schedule/schedule.py:27-46](). 

`Schedule.run()` validates preconditions across pipeline tasks, identifies discardable containers, assigns responsible pipes, and iteratively executes ready tasks using working containers [python/revng/pypeline/schedule/schedule.py:106-141](). Topological sorting via `TopologicalSorter` serializes task execution dependencies [python/revng/pypeline/schedule/schedule.py:167-182]().

Sources: [python/revng/pypeline/schedule/schedule.py:27-182](), [python/revng/pypeline/pipeline.py:115-189]()

---

# Page: LLVM Module Management

# LLVM Module Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)

</details>



## Purpose and Scope

This document describes the infrastructure for managing LLVM Module lifecycles within the revng pipeline system. It covers module creation, cloning, merging, serialization, and the integration of LLVM modules into the pipeline container abstraction. The primary components are `LLVMContainer`, which wraps modules for pipeline use, and `IRHelpers`, which provides low-level module manipulation utilities.

Sources: `[include/revng/Pipeline/LLVMContainer.h]()`, `[include/revng/Support/IRHelpers.h]()`

---

## LLVMContainer: Pipeline Wrapper for Modules

`LLVMContainer` serves as the pipeline system's container abstraction for LLVM modules. It wraps an `llvm::Module` and provides serialization, enumeration, cloning, and merging capabilities required by the pipeline infrastructure.

### Class Structure

```mermaid
graph TB
    subgraph "Container Hierarchy"
        ContainerBase["ContainerBase"]
        EnumerableContainer["EnumerableContainer&lt;LLVMContainer&gt;"]
        LLVMContainer["LLVMContainer"]
    end
    
    subgraph "Core Components"
        Module["std::unique_ptr&lt;llvm::Module&gt;"]
        LLVMContext["llvm::LLVMContext"]
    end
    
    subgraph "Operations"
        Serialize["serialize()"]
        Deserialize["deserialize()"]
        CloneFiltered["cloneFiltered()"]
        MergeBack["mergeBackImpl()"]
    end
    
    ContainerBase --> EnumerableContainer
    EnumerableContainer --> LLVMContainer
    LLVMContainer --> Module
    Module --> LLVMContext
    
    LLVMContainer --> Serialize
    LLVMContainer --> Deserialize
    LLVMContainer --> CloneFiltered
    LLVMContainer --> MergeBack
```

Sources: `[include/revng/Pipeline/LLVMContainer.h]()`

### Container State Management

The `LLVMContainer` maintains module state and provides standard container operations:

| Operation | Method | Description |
|-----------|--------|-------------|
| Clone | `cloneFrom()` | Creates a deep copy of another container's module |
| Swap | `swapWith()` | Exchanges module ownership with another container |
| Clear | `clearImpl()` | Replaces current module with empty module |
| Access | `getModule()` | Returns reference to underlying `llvm::Module` |

Sources: `[include/revng/Pipeline/LLVMContainer.h]()`

---

## Module Serialization and Persistence

### Serialization Format

`LLVMContainer` uses LLVM bitcode compressed with Zstd for efficient storage and transmission:

```mermaid
graph LR
    Module["llvm::Module"]
    Bitcode["LLVM Bitcode"]
    Zstd["Zstd Compressed"]
    Stream["Output Stream"]
    
    Module -->|"WriteBitcodeToFile"| Bitcode
    Bitcode -->|"ZstdCompressedOstream"| Zstd
    Zstd --> Stream
```

Sources: `[lib/Pipeline/LLVMContainer.cpp]()`

### Deserialization and Verification

Deserialization reverses the process and includes mandatory verification:

1. Decompress Zstd-compressed data using `zstdDecompress()`
2. Parse LLVM bitcode into module using `llvm::parseBitcodeFile()`
3. Verify module integrity using `llvm::verifyModule()`
4. Return error if verification fails

Sources: `[lib/Pipeline/LLVMContainer.cpp]()`

---

## Module Cloning Strategies

### Full Module Cloning

Full cloning creates complete copies of modules, preserving all global objects, functions, metadata, and debug information via `llvm::CloneModule()`.

Sources: `[lib/Pipeline/LLVMContainer.cpp]()`

### Filtered Cloning by Target

`cloneFiltered()` extracts only the functions associated with specified pipeline targets, plus untracked helper functions:

```mermaid
graph TB
    subgraph "Input"
        SourceModule["Source Module"]
        Targets["TargetsList"]
    end
    
    subgraph "Selection Process"
        LLVMKind["LLVMKind::functions()"]
        Untracked["LLVMKind::untrackedFunctions()"]
        Union["Set Union"]
    end
    subgraph "Output"
        FilteredClone["Filtered Module"]
    end
    
    SourceModule --> LLVMKind
    Targets --> LLVMKind
    SourceModule --> Untracked
    LLVMKind --> Union
    Untracked --> Union
    Union -->|"cloneFiltered()"| FilteredClone
```

Sources: `[lib/Pipeline/LLVMContainer.cpp]()`, `[include/revng/Pipeline/LLVMKind.h]()`

### Cross-Context Cloning

`cloneIntoContext()` clones a module into a different `LLVMContext` by serializing to bitcode and re-parsing:

```mermaid
graph LR
    SourceMod["Source Module"]
    Bitcode["In-Memory Bitcode"]
    TargetMod["Target Module"]
    
    SourceMod -->|"writeBitcode()"| Bitcode
    Bitcode -->|"parseBitcodeFile()"| TargetMod
```

Sources: `[lib/Support/IRHelpers.cpp:816-825]()`

---

## Module Merging and Linkage Management

### Module Merging Overview

The pipeline system merges function-level modules back into larger containers. This process must preserve function metadata, handle linkage correctly, and ensure deterministic enumeration.

### Linkage Handling in `linkFunctionModules()`

The `linkFunctionModules()` function implements sophisticated linkage management:

```mermaid
graph TB
    subgraph "Pre-Link Phase"
        Record["GlobalsFixer::recordGlobals()"]
        Rename["Rename Declarations"]
        Convert["Convert to LinkOnceODR"]
        Guard["makeGlobalObjectsArray()"]
    end
    
    subgraph "Link Phase"
        Backup["FunctionsMetadata::backup()"]
        Link["llvm::Linker::linkInModule()"]
        Restore["FunctionsMetadata::restore()"]
    end
    
    subgraph "Post-Link Phase"
        RestoreLinkage["GlobalsFixer::restoreGlobals()"]
        Verify["Verify Enumeration"]
    end
    
    Record --> Rename
    Rename --> Convert
    Convert --> Guard
    Guard --> Backup
    Backup --> Link
    Link --> Restore
    Restore --> RestoreLinkage
    RestoreLinkage --> Verify
```

Sources: `[lib/Support/IRHelpers.cpp:700-990]()`

### Merge-Back Implementation in LLVMContainer

The `mergeBackImpl()` method coordinates module merging within the pipeline, ensuring that merging is semantically equivalent to enumeration-level merging.

Sources: `[lib/Pipeline/LLVMContainer.cpp:63-108]()`

---

## IRHelpers: Low-Level Module Utilities

The `IRHelpers` module provides foundational utilities for LLVM module manipulation.

### Module-Level Operations

```mermaid
graph TB
    subgraph "Module Creation And Parsing"
        parseIR["parseIR()"]
        cloneIntoContext["cloneIntoContext()"]
    end
    
    subgraph "Module Transformation"
        cloneFiltered["cloneFiltered()"]
        sortModule["sortModule()"]
        linkModules["linkModules()"]
        linkFunctionModules["linkFunctionModules()"]
    end
    
    subgraph "Module Analysis"
        verify["verify() / forceVerify()"]
        collectTypes["collectTypes()"]
        pruneDICompileUnits["pruneDICompileUnits()"]
    end
    
    subgraph "Serialization"
        dumpModule["dumpModule()"]
        writeBitcode["writeBitcode()"]
    end
```

Sources: `[include/revng/Support/IRHelpers.h:1072-1146]`, `[lib/Support/IRHelpers.cpp:38-634]()`

### Function-Level Operations

Functions are manipulated for type changes, body management, and relocation using helpers such as `moveToNewFunctionType()`, `changeFunctionType()`, `deleteOnlyBody()`, and `moveBlocksInto()`.

Sources: `[lib/Support/IRHelpers.cpp:212-289]`, `[lib/Support/IRHelpers.cpp:532-555]()`

### Module Verification

Verification is conditionally enabled based on flags (`revng::verify()`, `revng::forceVerify()`).

Sources: `[lib/Support/IRHelpers.cpp:407-449]()`

---

## Integration with Pipeline System

### GenericLLVMPipe: Pass Orchestration

`GenericLLVMPipe` wraps LLVM passes for execution within the pipeline system using `llvm::legacy::PassManager`.

Sources: `[include/revng/Pipeline/GenericLLVMPipename.h]()`, `[lib/Pipeline/GenericLLVMPipe.cpp:68-85]()`

### LLVMKind: Target-to-Function Mapping

`LLVMKind` provides the abstraction for associating pipeline targets with LLVM functions via `symbolToTarget()` and static inspectors.

Sources: `[include/revng/Pipeline/LLVMKind.h:14-170]()`

---

## Module Ordering and Canonicalization

### Module Sorting

The `sortModule()` function canonicalizes module layout for deterministic output by sorting global variables, functions alphabetically, and ordering basic blocks using reverse post-order traversal.

Sources: `[lib/Support/IRHelpers.cpp:557-621]()`

### Global String Management

Unique strings are created and deduplicated using `getUniqueString()`.

Sources: `[lib/Support/IRHelpers.cpp:73-114]()`

---

# Page: Python Bindings, CLI and Daemon

# Python Bindings, CLI and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Clift/Helpers.h](include/revng/Clift/Helpers.h)
- [include/revng/PipeboxCommon/Helpers/Native/CLI/Helpers.h](include/revng/PipeboxCommon/Helpers/Native/CLI/Helpers.h)
- [include/revng/PipeboxCommon/Helpers/PipeRuns/CliftFunctionMixin.h](include/revng/PipeboxCommon/Helpers/PipeRuns/CliftFunctionMixin.h)
- [include/revng/PipeboxCommon/Model.h](include/revng/PipeboxCommon/Model.h)
- [lib/PipeboxCommon/Python/_pipebox.cpp](lib/PipeboxCommon/Python/_pipebox.cpp)
- [python/revng/internal/cli/common.py](python/revng/internal/cli/common.py)
- [python/revng/model/mixins.py](python/revng/model/mixins.py)
- [python/revng/project/cli_project.py](python/revng/project/cli_project.py)
- [python/revng/project/common.py](python/revng/project/common.py)
- [python/revng/project/daemon_project.py](python/revng/project/daemon_project.py)
- [python/revng/project/local_daemon_project.py](python/revng/project/local_daemon_project.py)
- [python/revng/project/model/__init__.py](python/revng/project/model/__init__.py)
- [python/revng/project/model/external.py](python/revng/project/model/external.py)
- [python/revng/project/model/mixins.py.tpl](python/revng/project/model/mixins.py.tpl)
- [python/revng/project/project.py](python/revng/project/project.py)
- [python/revng/pypeline/cli/common_options.py](python/revng/pypeline/cli/common_options.py)
- [python/revng/pypeline/cli/context.py](python/revng/pypeline/cli/context.py)
- [python/revng/pypeline/cli/hypercorn.py](python/revng/pypeline/cli/hypercorn.py)
- [python/revng/pypeline/cli/pipeline/__init__.py](python/revng/pypeline/cli/pipeline/__init__.py)
- [python/revng/pypeline/cli/pipeline/run_analysis.py](python/revng/pypeline/cli/pipeline/run_analysis.py)
- [python/revng/pypeline/cli/pipeline/run_pipe.py](python/revng/pypeline/cli/pipeline/run_pipe.py)
- [python/revng/pypeline/cli/project/__init__.py](python/revng/pypeline/cli/project/__init__.py)
- [python/revng/pypeline/cli/project/analyze.py](python/revng/pypeline/cli/project/analyze.py)
- [python/revng/pypeline/cli/project/artifact.py](python/revng/pypeline/cli/project/artifact.py)
- [python/revng/pypeline/cli/project/daemon.py](python/revng/pypeline/cli/project/daemon.py)
- [python/revng/pypeline/cli/utils.py](python/revng/pypeline/cli/utils.py)
- [python/revng/pypeline/daemon/app.py](python/revng/pypeline/daemon/app.py)
- [python/revng/pypeline/daemon/utils.py](python/revng/pypeline/daemon/utils.py)
- [python/revng/pypeline/main.py](python/revng/pypeline/main.py)
- [python/revng/pypeline/model.py](python/revng/pypeline/model.py)
- [python/revng/pypeline/runner_context.py](python/revng/pypeline/runner_context.py)
- [python/revng/support/__init__.py](python/revng/support/__init__.py)
- [python/revng/support/buffered_reader.py](python/revng/support/buffered_reader.py)
- [scripts/generate-project-mixins.py](scripts/generate-project-mixins.py)
- [scripts/generate-project-mixins.sh](scripts/generate-project-mixins.sh)
- [share/doc/revng/user-manual/python-scripting.md](share/doc/revng/user-manual/python-scripting.md)
- [share/revng/test/configuration/revng/scripting.yml](share/revng/test/configuration/revng/scripting.yml)
- [share/revng/test/tests/scripting.py](share/revng/test/tests/scripting.py)
- [tests/pypeline/CMakeLists.txt](tests/pypeline/CMakeLists.txt)
- [tests/pypeline/python/daemon/base.py](tests/pypeline/python/daemon/base.py)
- [tests/pypeline/python/daemon/json_daemon.py](tests/pypeline/python/daemon/json_daemon.py)
- [tests/pypeline/python/daemon/starlette_daemon.py](tests/pypeline/python/daemon/starlette_daemon.py)
- [tests/pypeline/python/pipebox.py](tests/pypeline/python/pipebox.py)
- [tests/pypeline/python/test_daemon.py](tests/pypeline/python/test_daemon.py)
- [tests/pypeline/two-stage-model-edit.sh](tests/pypeline/two-stage-model-edit.sh)
- [tools/pypeline/run-analysis/Main.cpp](tools/pypeline/run-analysis/Main.cpp)
- [tools/pypeline/run-pipe/Main.cpp](tools/pypeline/run-pipe/Main.cpp)

</details>



This page documents the Python bindings (`_pipebox`), command-line interface (`pypeline`), HTTP daemon architecture, and project/model APIs that bridge the C++ pipeline and analysis core with Python-based tooling and user interactions.

---

## 1. `_pipebox` Nanobind C++-to-Python Bindings

The `_pipebox` module is a compiled extension written using `nanobind` that exposes core C++ pipeline primitives, models, and execution handlers to the Python environment. It handles critical runtime integration tasks such as signal forwarding across the Python/C++ boundary, Global Interpreter Lock (GIL) management, and model version migration.

### Signal Handling and Initialization

When `_pipebox.initialize()` is called, it captures existing system signal handlers, registers custom dispatchers via `nanobind::gil_scoped_acquire`, and instantiates the underlying revng initialization structures (`InitRevng`) [lib/PipeboxCommon/Python/_pipebox.cpp:25-50](), [lib/PipeboxCommon/Python/_pipebox.cpp:109-162]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    InitPython["_pipebox.initialize()"] --> CaptureSigs["signal() capture"]
    CaptureSigs --> RegisterInit["InitRevng() capsule"]
    RegisterInit --> SetupHandlers["handleSignal() registration"]
    end
    
    Sources: lib/PipeboxCommon/Python/_pipebox.cpp:25-162
```
*Sources: `lib/PipeboxCommon/Python/_pipebox.cpp`*

### Model Deserialization and Migration

The `deserializeModel` function in C++ attempts to parse binary model payloads using `Model::deserialize`. If parsing fails due to schema evolution in older project files, it invokes the Python model migration subsystem (`revng.model.migrations.migrate_bytes`) to upgrade the byte stream before re-deserializing [lib/PipeboxCommon/Python/_pipebox.cpp:58-103]().

- **`deserializeModel`**: `lib/PipeboxCommon/Python/_pipebox.cpp:58-103` — Primary entry point handling robust model loading and fallback migration.
- **`initialize`**: `lib/PipeboxCommon/Python/_pipebox.cpp:109-162` — Exposes initialization routines, signal safety blocks, and command-line argument propagation.

*Sources: `lib/PipeboxCommon/Python/_pipebox.cpp`*

---

## 2. Pypeline CLI Architecture and Commands

The `pypeline` command-line interface is built on top of `click` and provides tools for orchestrating pipelines, running individual analysis tasks, inspecting artifacts, and managing projects.

### Entry Point and Context Management

The root command group `pype` (`python/revng/pypeline/main.py`) handles global parameters such as `--directory` (`-C`), `--pipebox` path resolution via `EagerParsedPath`, and verbosity flags. It dispatches to subcommand groups like `pipeline`, `project`, and `rss` [python/revng/pypeline/main.py:65-120]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    PypeCLI["pype (click.Group)"] --> ParsePipebox["parse_pipebox() / EagerParsedPath"]
    ParsePipebox --> SubPipeline["pipeline (click.Group)"]
    ParsePipebox --> SubProject["project (click.Group)"]
    ParsePipebox --> SubRss["rss (click.Group)"]
    end

    Sources: python/revng/pypeline/main.py:65-120
```
*Sources: `python/revng/pypeline/main.py`*

### Dynamic Command Groups

Pypeline heavily utilizes dynamic `click.Group` subclasses to generate commands lazily based on the loaded pipeline or registry state:
- **`ArtifactGroup`**: Dynamically exposes pipeline artifacts as CLI subcommands, allowing users to query object lists or dump artifact outputs [python/revng/pypeline/cli/project/artifact.py:28-84]().
- **`AnalyzeGroup`**: Dynamically creates commands for running individual analyses or analysis lists within project sessions [python/revng/pypeline/cli/project/analyze.py:130-154]().
- **`RunPipeGroup`**: Discovers registered `Pipe` classes and builds CLI arguments matching their respective static/runtime signatures [python/revng/pypeline/cli/pipeline/run_pipe.py:49-65]().
- **`RunAnalysisGroup`**: Dynamically generates execution interfaces for individual `Analysis` implementations [python/revng/pypeline/cli/pipeline/run_analysis.py:22-38]().

- **`main`**: `python/revng/pypeline/main.py:178-202` — Entry point parsing click arguments and handling `PypelineException` exits.
- **`ArtifactGroup.get_command`**: `python/revng/pypeline/cli/project/artifact.py:44-51` — Dynamic artifact subcommand builder.
- **`AnalyzeGroup.get_command`**: `python/revng/pypeline/cli/project/analyze.py:139-153` — Dynamic analysis subcommand builder.

*Sources: `python/revng/pypeline/main.py`, `python/revng/pypeline/cli/project/artifact.py`, `python/revng/pypeline/cli/project/analyze.py`, `python/revng/pypeline/cli/pipeline/run_pipe.py`, `python/revng/pypeline/cli/pipeline/run_analysis.py`*

---

## 3. HTTP Daemon and REST Server

Pypeline includes an asynchronous HTTP daemon built on `Starlette` and served via `Hypercorn` to provide remote project interaction, model inspection, and artifact generation over HTTP and WebSockets.

### Starlette Application and Routing

The daemon application factory (`make_starlette`) configures exception handlers and binds REST endpoints to backend operations [python/revng/pypeline/daemon/app.py:90-148]().

| Route | Method | Handler Function | Purpose |
| :--- | :--- | :--- | :--- |
| `/api/epoch` | `GET` | `epoch_endpoint` | Retrieve project epoch information [python/revng/pypeline/daemon/app.py:106-108]() |
| `/api/pipeline` | `GET` | `pipeline_endpoint` | Retrieve pipeline schema and metadata [python/revng/pypeline/daemon/app.py:96-103]() |
| `/api/model` | `GET` | `model_endpoint` | Query current project model data [python/revng/pypeline/daemon/app.py:111-114]() |
| `/api/put-file` | `POST` | `put_file_endpoint` | Upload files into project storage [python/revng/pypeline/daemon/app.py:116-125]() |
| `/api/artifact` | `POST` | `artifact_endpoint` | Request artifact computation [python/revng/pypeline/daemon/app.py:127-129]() |
| `/api/analysis` | `POST` | `analysis_endpoint` | Execute model analyses [python/revng/pypeline/daemon/app.py:131-135]() |
| `/api/notifications` | WS | `NotificationWebsocket` | Real-time project change notification broker [python/revng/pypeline/daemon/app.py:163-164]() |

### Daemon Lifecycle and Hypercorn Integration

The `run_daemon` CLI command initializes the `Daemon` instance, checks Unix socket locks (`unix_socket_has_server`), manages socket location files, and delegates execution to `run_hypercorn` [python/revng/pypeline/cli/project/daemon.py:37-108]().

- **`make_starlette`**: `python/revng/pypeline/daemon/app.py:90-175` — Constructs the Starlette application, routes, and lifespan handlers.
- **`prepare_endpoint`**: `python/revng/pypeline/daemon/app.py:54-87` — Decorator handling header extraction (`project_id`, `token`) and standardizing JSON/binary response serialization.
- **`run_daemon`**: `python/revng/pypeline/cli/project/daemon.py:37-109` — Command entry point validating socket configurations and starting the server.

*Sources: `python/revng/pypeline/daemon/app.py`, `python/revng/pypeline/cli/project/daemon.py`*

---

## 4. Model and Project API

The Python `Model` abstraction (`python/revng/pypeline/model.py`) mirrors the core C++ binary model (`include/revng/PipeboxCommon/Model.h`), providing methods for object enumeration, alias resolution, and differential comparison.

### Key Class Methods

- **`Model` (Python)**: Abstract base class defining model navigation, object set queries via `all_objects()`, alias translation via `resolve_alias()`, and tree node movement via `move_to_kind()` [python/revng/pypeline/model.py:40-184]().
- **`ModelDiff`**: Represents differences between model states, returning sets of modified `ModelPath` identifiers [python/revng/pypeline/model.py:18-38]().
- **`Model` (C++)**: Wraps `TupleTree<model::Binary>`, implementing native bindings for child object enumeration (`children`), name builder alias generation (`aliases`), and strict YAML-based deserialization/verification [include/revng/PipeboxCommon/Model.h:40-197]().

- **`Model.resolve_alias`**: `python/revng/pypeline/model.py:97-128` — Resolves object specifications, paths, or human-friendly names to `ObjectID` instances.
- **`Model::resolveAlias`**: `include/revng/PipeboxCommon/Model.h:99-165` — Native C++ counterpart performing symbol and name-based object lookup.

*Sources: `python/revng/pypeline/model.py`, `include/revng/PipeboxCommon/Model.h`*

---

# Page: Support Libraries and Infrastructure

# Support Libraries and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Support/Tag.h](include/revng/Support/Tag.h)
- [lib/Support/CMakeLists.txt](lib/Support/CMakeLists.txt)
- [lib/Support/Tag.cpp](lib/Support/Tag.cpp)

</details>



This section covers the foundational support utilities, build systems, compiler configurations, testing suites, documentation generation, and interactive editing analyses that underpin the revng framework. The `revngSupport` library acts as the core building block, compiled with strict C++20 standards and integrated deeply with LLVM/MLIR [lib/Support/CMakeLists.txt:5-35]().

For details on individual child components, see the corresponding sub-sections below.

---

## 11.1 Support Library

The `revngSupport` library provides shared support utilities, assertions, debugging infrastructure, path resolution, and process management used throughout the codebase. It compiles core components like `ProgramRunner.cpp`, `Assert.cpp`, `InitRevng.cpp`, and `MetaAddress.cpp` [lib/Support/CMakeLists.txt:5-35](). It also manages function tags via `Tag.h` and `Tag.cpp`, defining metadata tags such as `UniquedByMetadata`, `UniquedByPrototype`, `Isolated`, and `Helper` [include/revng/Support/Tag.h:42-221](), [lib/Support/Tag.cpp:21-29]().

For details, see [Support Library](#11.1).

```mermaid
graph TB
    subgraph "Support Library Components"
        SUPPORT["revngSupport Library<br/>lib/Support/CMakeLists.txt"]
        TAGS["TagsSet & Tag<br/>include/revng/Support/Tag.h"]
        TAGIMPL["Tag Implementations<br/>lib/Support/Tag.cpp"]
    end
    
    SUPPORT --> TAGS
    TAGS --> TAGIMPL
```
Sources: [lib/Support/CMakeLists.txt:5-35](), [include/revng/Support/Tag.h:42-221](), [lib/Support/Tag.cpp:21-29]()

---

## 11.2 CMake Configuration and Helper Module Processing

The build system is orchestrated by CMake and structured around modern C++20 compilation, LLVM/MLIR integration, and multi-architecture helper module generation. It handles dependency discovery, custom build targets, helper bitcode optimization, and code generators [lib/Support/CMakeLists.txt:71-78]().

For details, see [CMake Configuration and Helper Module Processing](#11.2).

```mermaid
graph TB
    subgraph "Build System Infrastructure"
        CMAKE["Top-Level CMakeLists.txt"]
        SUBCMAKE["lib/Support/CMakeLists.txt"]
        GEN["generate-revngModel-tuple-tree-code"]
    end
    
    CMAKE --> SUBCMAKE
    SUBCMAKE --> GEN
```
Sources: [lib/Support/CMakeLists.txt:5-78]()

---

## 11.3 Testing Infrastructure

revng includes a robust testing framework covering unit tests, filecheck verification, end-to-end decompilation and recompilation test configurations, ABI compatibility checks, and mass testing suites across multiple architectures and binaries.

For details, see [Testing Infrastructure](#11.3).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

## 11.4 Documentation, Conventions and TypeScript Bindings

Documentation is maintained via MkDocs and restructured rst/md files, supported by automated check-conventions scripts. Additionally, the infrastructure provides TypeScript model bindings, tuple-tree serialization definitions, and the mass-testing report user interface.

For details, see [Documentation, Conventions and TypeScript Bindings](#11.4).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

## 11.5 Interactive Editing Analyses

To support user interaction and refinement, revng provides interactive editing analyses such as `EditCType`, `EditCBody`, `ClangToModel`, and `LLMRename`. These allow users to modify types and function bodies directly using Clang frontends or language models within the decompilation loop.

For details, see [Interactive Editing Analyses](#11.5).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

# Page: Support Library

# Support Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Helpers.h](include/revng/Model/Helpers.h)
- [include/revng/Support/BasicBlockID.h](include/revng/Support/BasicBlockID.h)
- [include/revng/Support/Configuration.h](include/revng/Support/Configuration.h)
- [include/revng/Support/Debug.h](include/revng/Support/Debug.h)
- [include/revng/Support/Error.h](include/revng/Support/Error.h)
- [include/revng/Support/ExplicitSpecializations.h](include/revng/Support/ExplicitSpecializations.h)
- [include/revng/Support/InitRevng.h](include/revng/Support/InitRevng.h)
- [include/revng/Support/MetaAddress.h](include/revng/Support/MetaAddress.h)
- [include/revng/Support/OnQuit.h](include/revng/Support/OnQuit.h)
- [include/revng/Support/PathList.h](include/revng/Support/PathList.h)
- [include/revng/Support/ProgramRunner.h](include/revng/Support/ProgramRunner.h)
- [include/revng/Support/ResourceFinder.h](include/revng/Support/ResourceFinder.h)
- [include/revng/Support/Statistics.h](include/revng/Support/Statistics.h)
- [include/revng/Support/Tag.h](include/revng/Support/Tag.h)
- [include/revng/Support/TemporaryFile.h](include/revng/Support/TemporaryFile.h)
- [lib/Lift/InstructionTranslator.h](lib/Lift/InstructionTranslator.h)
- [lib/Support/BasicBlockID.cpp](lib/Support/BasicBlockID.cpp)
- [lib/Support/CMakeLists.txt](lib/Support/CMakeLists.txt)
- [lib/Support/Debug.cpp](lib/Support/Debug.cpp)
- [lib/Support/InitRevng.cpp](lib/Support/InitRevng.cpp)
- [lib/Support/MetaAddress.cpp](lib/Support/MetaAddress.cpp)
- [lib/Support/OnQuit.cpp](lib/Support/OnQuit.cpp)
- [lib/Support/PathList.cpp](lib/Support/PathList.cpp)
- [lib/Support/ProgramRunner.cpp](lib/Support/ProgramRunner.cpp)
- [lib/Support/Progress.cpp](lib/Support/Progress.cpp)
- [lib/Support/ResourceFinder.cpp](lib/Support/ResourceFinder.cpp)
- [lib/Support/Statistics.cpp](lib/Support/Statistics.cpp)
- [lib/Support/Tag.cpp](lib/Support/Tag.cpp)

</details>



## Purpose and Scope

The `Support` library (`revngSupport`) serves as the foundational utility layer for the `revng` binary analysis and decompilation framework. Defined within `[lib/Support/CMakeLists.txt:5-35]()`, it provides essential data structures, metadata definitions, debugging infrastructure, error management utilities, path resolution, external process execution wrappers, and progress tracking facilities used across all translation and pipeline stages.

---

## 1. MetaAddress Representation

The `MetaAddress` subsystem defines a composite address representation used to uniquely identify locations within binaries, taking into account architecture variants, execution epochs, and address spaces.

### Implementation and Data Structures

`MetaAddressType::Values` enumerates the supported architectural contexts and address classifications (`[include/revng/Support/MetaAddress.h:39-74]()`):
- `Invalid`: An uninitialized or invalid address.
- `Generic32` / `Generic64`: Generic 32-bit and 64-bit addresses.
- `Code_x86`, `Code_x86_64`, `Code_mips`, `Code_mipsel`, `Code_arm`, `Code_arm_thumb`, `Code_aarch64`, `Code_systemz`: Architecture-specific basic block and instruction pointers.

The `MetaAddress` class encapsulates these components along with an integer address, epoch, and address space index. It provides composition and decomposition routines to pack these fields into 128-bit integers for LLVM IR integration (`[lib/Support/MetaAddress.cpp:24-59]()`):

```cpp
Instruction *MetaAddress::composeIntegerPC(revng::IRBuilder &B,
                                           Value *AddressValue,
                                           Value *EpochValue,
                                           Value *AddressSpaceValue,
                                           Value *TypeValue);
```

String serialization and parsing are implemented via `MetaAddress::toString` and `MetaAddress::fromString` (`[lib/Support/MetaAddress.cpp:93-144]()`), allowing addresses to be embedded into LLVM module metadata and constant strings (`[lib/Support/MetaAddress.cpp:16-22]()`).

**Diagram: MetaAddress Code Entity Mapping**
```mermaid
graph TB
    subgraph "MetaAddressSpace"
        MAT["MetaAddressType::Values"]
        MA["MetaAddress"]
        COMP["MetaAddress::composeIntegerPC"]
        DECOMP["MetaAddress::decomposeIntegerPC"]
        STR["MetaAddress::fromString"]
    end
    
    MAT --> MA
    MA --> COMP
    MA --> DECOMP
    MA --> STR
```
Sources: `[include/revng/Support/MetaAddress.h:39-74]()`, `[lib/Support/MetaAddress.cpp:16-144]()`

---

## 2. Debugging Framework

The debugging subsystem provides a self-registering logging infrastructure with indentation control, scope-based feature toggles, and stream redirection.

### Key Classes and Functions

- `Logger`: Represents an individual logging channel (e.g., `PassesLog`, `VerifyLog`) that automatically registers itself into a global registry (`[include/revng/Support/Debug.h:41-94]()`, `[lib/Support/Debug.cpp:37-74]()`).
- `LoggersRegistry`: Collects all active `Logger` instances, permitting dynamic enabling or disabling via command-line options (`[lib/Support/Debug.cpp:37-72]()`).
- `ScopedDebugFeature`: Automatically enables a named debug feature upon construction and reverts its state upon destruction (`[include/revng/Support/Debug.h:179-190]`, `[lib/Support/Debug.cpp:76-87]()`).
- `LogTerminator`: Stream helper (`DoLog`) used to flush log buffers with file and line metadata (`[include/revng/Support/Debug.h:30-34]()`, `[lib/Support/Debug.cpp:95-141]()`).

---

## 3. Assertions and Error Handling

The framework provides robust assertion macros and error-wrapping utilities to handle expected and unexpected failures cleanly.

### Error Utilities

Defined in `[include/revng/Support/Error.h:12-78]()`, the error-handling wrappers integrate with LLVM's `llvm::Error` infrastructure:
- `cantFail(std::error_code EC)`: Asserts that an error code indicates success (`[include/revng/Support/Error.h:23-25]()`).
- `cantFail(llvm::ErrorOr<T> Obj)`: Unwraps `llvm::ErrorOr` objects after asserting validity (`[include/revng/Support/Error.h:27-31]()`).
- `joinErrors()`: Merges multiple `llvm::Error` instances into a single aggregated error (`[include/revng/Support/Error.h:33-48]()`).
- `unwrapError()`: Extracts string messages from `llvm::StringError` instances (`[include/revng/Support/Error.h:50-67]()`).

Sources: `[include/revng/Support/Error.h:1-78]()`

---

## 4. Tool Initialization

`InitRevng` inherits from `llvm::InitLLVM` to handle initialization and shutdown sequences for all `revng` executables (`[include/revng/Support/InitRevng.h:16-38]()`). It ensures correct stack trace printer configuration on signal crashes and allows filtering or hiding specific LLVM command-line option categories (`[include/revng/Support/InitRevng.h:24-27]()`).

Sources: `[include/revng/Support/InitRevng.h:1-40]()`

---

## 5. Path Lists and Resource Discovery

The path and resource subsystem resolves file paths relative to the installation root and manages standard XDG directories.

### Resource Finder and Path Resolution

- `getCurrentRoot()`: Inspects loaded shared libraries via `dl_iterate_phdr` to locate `librevngSupport.so` and derive the installation root path (`[lib/Support/PathList.cpp:35-72]()`).
- `getCacheDirectory()` / `getConfigDirectory()`: Resolves user cache and configuration paths following XDG specifications (`[lib/Support/PathList.cpp:74-95]()`).
- `PathList::findFile()`: Iterates over configured search paths to locate required resource files with logging support (`[lib/Support/PathList.cpp:102-141]()`).

**Diagram: Resource and Path Discovery Code Entity Mapping**
```mermaid
graph TB
    subgraph "ResourceDiscoverySpace"
        DL["dlIteratePhdrCallback"]
        INIT["initialize"]
        ROOT["getCurrentRoot"]
        CACHE["getCacheDirectory"]
        PL["PathList::findFile"]
    end
    
    DL --> INIT
    INIT --> ROOT
    ROOT --> CACHE
    ROOT --> PL
```
Sources: `[lib/Support/PathList.cpp:35-141]()`

---

## 6. Program Execution

The `ProgramRunner` class provides a safe, structured mechanism to invoke external helper processes without resorting to raw `system()` calls (`[include/revng/Support/ProgramRunner.h:13-64]()`, `[lib/Support/ProgramRunner.cpp:1-128]()`).

### Execution Options and Results

- `RunOptions`: Configures stdin piping and stdout/stderr capture modes (`CaptureOption::None`, `CaptureOption::StdoutOnly`, `CaptureOption::StderrOnly`, `CaptureOption::StdoutAndStderrSeparately`, `CaptureOption::StdoutAndStderrJoined`) (`[include/revng/Support/ProgramRunner.h:26-44]()`).
- `ProgramRunner::Result`: Returns the exit code along with captured `Stdout` and `Stderr` strings (`[include/revng/Support/ProgramRunner.h:15-24]`, `[lib/Support/ProgramRunner.cpp:115-127]()`).
- `Runner`: A global instance of `ProgramRunner` initialized with default search paths (`[lib/Support/ProgramRunner.cpp:25-43]()`).

Sources: `[include/revng/Support/ProgramRunner.h:1-66]()`, `[lib/Support/ProgramRunner.cpp:1-128]()`

---

## 7. Progress Tracking and Metrics

The progress subsystem integrates with LLVM's `ProgressListener` interface to monitor task execution and collect runtime profiling metrics (`[lib/Support/Progress.cpp:62-202]()`).

### Trace Progress Listeners

- `TraceProgressListener`: Emits structured JSON traces compatible with profiling tools (e.g., Chrome tracing), recording task start/end events (`B`, `E`) along with periodic resident set size (RSS) memory telemetry (`[lib/Support/Progress.cpp:62-202]()`).
- Memory usage is polled via `/proc/self/smaps_rollup` or `/proc/self/statm` depending on `HighResolutionMemory` settings (`[lib/Support/Progress.cpp:150-201]()`).
- `PlainProgressListener`: Outputs human-readable progress statements to standard output streams (`[lib/Support/Progress.cpp:204-223]()`).

Sources: `[lib/Support/Progress.cpp:1-477]()`

---

## 8. Statistics and Diagnostics

The `ModuleStatistics` and `Statistics` components accumulate pass execution metrics, instruction counts, and structural modifications across compilation and analysis passes. They integrate directly with the logging and progress pipelines to quantify optimization effectiveness.

Sources: `[lib/Support/CMakeLists.txt:24]`, `[lib/Support/CMakeLists.txt:29]()`

---

# Page: CMake Configuration and Helper Module Processing

# CMake Configuration and Helper Module Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/revng/Lift/VariableManager.h](include/revng/Lift/VariableManager.h)
- [include/revng/Support/NewPC.h](include/revng/Support/NewPC.h)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/CliftTransforms/TypeRefinementWithEFA.cpp](lib/CliftTransforms/TypeRefinementWithEFA.cpp)
- [lib/HelperArgumentsAnalysis/CMakeLists.txt](lib/HelperArgumentsAnalysis/CMakeLists.txt)
- [lib/HelperArgumentsAnalysis/FixHelpers.cpp](lib/HelperArgumentsAnalysis/FixHelpers.cpp)
- [lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp](lib/HelperArgumentsAnalysis/SlimDownHelpersModule.cpp)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/revng/internal/cli/_commands/test_docs/__init__.py](python/revng/internal/cli/_commands/test_docs/__init__.py)
- [python/revng/internal/cli/_commands/test_docs/doctest_runner.py](python/revng/internal/cli/_commands/test_docs/doctest_runner.py)
- [python/revng/pypeline/pyproject.toml](python/revng/pypeline/pyproject.toml)
- [scripts/tuple-tree-generate.py](scripts/tuple-tree-generate.py)
- [scripts/tuple_tree_generator/generators/cpp.py](scripts/tuple_tree_generator/generators/cpp.py)
- [scripts/tuple_tree_generator/schema/enum.py](scripts/tuple_tree_generator/schema/enum.py)
- [scripts/tuple_tree_generator/templates/enum.h.tpl](scripts/tuple_tree_generator/templates/enum.h.tpl)
- [scripts/tuple_tree_generator/templates/struct_impl.cpp.tpl](scripts/tuple_tree_generator/templates/struct_impl.cpp.tpl)
- [scripts/tuple_tree_generator/templates/struct_late.h.tpl](scripts/tuple_tree_generator/templates/struct_late.h.tpl)
- [share/doc/revng/developer-manual/qemu-helpers.md](share/doc/revng/developer-manual/qemu-helpers.md)
- [share/doc/revng/references/cli/revng-common.md](share/doc/revng/references/cli/revng-common.md)
- [share/doc/revng/references/cli/revng-merge-llvm.md](share/doc/revng/references/cli/revng-merge-llvm.md)
- [share/doc/revng/references/cli/revng-ptml.md](share/doc/revng/references/cli/revng-ptml.md)
- [share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md](share/doc/revng/user-manual/key-concepts/artifacts-and-analyses.md)
- [share/doc/revng/user-manual/tutorial/comments-and-local-variables.md](share/doc/revng/user-manual/tutorial/comments-and-local-variables.md)
- [share/doc/revng/user-manual/tutorial/editing-types-in-c.md](share/doc/revng/user-manual/tutorial/editing-types-in-c.md)
- [share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md](share/doc/revng/user-manual/tutorial/running-initial-auto-analysis.md)
- [share/revng/cmake/TupleTreeGenerator.cmake](share/revng/cmake/TupleTreeGenerator.cmake)
- [tests/abi/tools/check-compatibility-with-abi/ABIRuntimeTestResultParser.h](tests/abi/tools/check-compatibility-with-abi/ABIRuntimeTestResultParser.h)

</details>



## Purpose and Scope

This document explains the CMake build configuration for the revng project, covering the top-level build system setup in `CMakeLists.txt`, compiler flags, dependency management (LLVM, MLIR, Clang, Python), custom build targets, code generators such as the TupleTree generator, and multi-architecture helper bitcode generation. The build configuration is primarily defined at the project root [CMakeLists.txt:1-473](), with additional library-specific configurations in [lib/CMakeLists.txt:1-57]() and Python packaging rules in [python/CMakeLists.txt:1-156]().

Sources: `CMakeLists.txt:1-474](), [lib/CMakeLists.txt:1-57](), [python/CMakeLists.txt:1-156]()

## Top-Level Build Configuration and Dependencies

The revng project requires CMake 3.15.0 or later [CMakeLists.txt:5-5]() and establishes its build environment through a top-level configuration script that integrates external packages, establishes global include directories, and handles build-time dependency tracking like component hashes [CMakeLists.txt:1-146]().

### Build System and Target Dependency Architecture

The following diagram bridges natural language concepts to exact code entities, illustrating how `CMakeLists.txt` and `share/revng/cmake/Common.cmake` orchestrate package discovery and build targets.

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        CMakeRoot["CMakeLists.txt"]
        CommonConfig["share/revng/cmake/Common.cmake"]
        FindLLVM["find_package(LLVM)"]
        FindMLIR["find_package(MLIR)"]
        FindClang["find_package(Clang)"]
        GenHashTarget["generate-component-hash"]
        CopyShareTarget["copy_share"]
        SubLibDir["lib/CMakeLists.txt"]
    end

    CMakeRoot --> CommonConfig
    CMakeRoot --> FindLLVM
    CMakeRoot --> FindMLIR
    CMakeRoot --> FindClang
    CMakeRoot --> GenHashTarget
    CMakeRoot --> CopyShareTarget
    CMakeRoot --> SubLibDir

    subgraph TargetArtifacts["Build Outputs & Targets"]
        ComponentHash["share/revng/component-hashes/revng"]
        ShareDir["share/revng/"]
        AnalysesTarget["analyses"]
    end

    GenHashTarget --> ComponentHash
    CopyShareTarget --> ShareDir
    SubLibDir --> AnalysesTarget
```

Sources: `CMakeLists.txt:1-157](), [lib/CMakeLists.txt:9-14]()

### Include Paths and Definitions

The build system establishes include directories for source headers and generated headers, and defines global preprocessor macros [CMakeLists.txt:26-30]():

| Path / Definition | Purpose | Code Reference |
|-------------------|---------|----------------|
| `${CMAKE_SOURCE_DIR}/include` | Project source headers | [CMakeLists.txt:26-26]() |
| `${CMAKE_BINARY_DIR}/include` | Generated build headers | [CMakeLists.txt:27-27]() |
| `INSTALL_PATH` | Runtime installation path definition | [CMakeLists.txt:29-29]() |
| `_FILE_OFFSET_BITS` | Set to 64 for large file support | [CMakeLists.txt:83-83]() |

Sources: `CMakeLists.txt:26-30](), [CMakeLists.txt:83-83]()

## Compiler Configuration and Flags

The project enforces strict C++20 compilation rules and high warning levels across all targets [CMakeLists.txt:41-48]().

### Core Compilation Flags

- **Standard:** `-std=c++20` [CMakeLists.txt:41-41]()
- **Warnings:** `-Wall -Wextra -Werror` [CMakeLists.txt:42-44]()
- **Language Features:** `-fno-rtti -fno-exceptions` [CMakeLists.txt:45-46]()
- **Symbol Visibility:** `-fvisibility-inlines-hidden` [CMakeLists.txt:47-47]()
- **Position Independence:** `CMAKE_POSITION_INDEPENDENT_CODE ON` [CMakeLists.txt:48-48]()

Additionally, the build system selectively enables or disables specific warnings using `add_flag_if_available()` [CMakeLists.txt:66-82]() to maintain compatibility across different compiler versions.

Sources: `CMakeLists.txt:41-82]()`

## Code Generators and TupleTree Generation

Model structures and schema-driven classes are generated at build time using the TupleTree generator framework. The core logic resides in [share/revng/cmake/TupleTreeGenerator.cmake:9-140](), which parses YAML schema definitions and invokes Python scripts under `scripts/tuple_tree_generator/` to emit C++ headers, implementation files, JSON schemas, and Python/TypeScript bindings [share/revng/cmake/TupleTreeGenerator.cmake:56-140]().

The C++ code generator implementation (`CppGenerator`) maps schema definitions to concrete classes, manages dependency graphs, and generates visitor and serialization traits [scripts/tuple_tree_generator/generators/cpp.py:19-87]().

Sources: `share/revng/cmake/TupleTreeGenerator.cmake:9-140](), [scripts/tuple_tree_generator/generators/cpp.py:1-87]()

## Multi-Architecture Helper Bitcode Generation

Rev.ng relies on helper functions originating from QEMU to implement complex CPU instruction semantics [share/doc/revng/developer-manual/qemu-helpers.md:3-8](). These helpers are compiled into architecture-specific LLVM IR modules during the build process [CMakeLists.txt:180-210]().

### Helper Module Pipeline Architecture

The following diagram associates the helper generation steps with their corresponding code entities in `CMakeLists.txt` and source files.

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        EarlyLinkedSrc["share/revng/early-linked.c"]
        CMakeBuild["CMakeLists.txt"]
        TargetClang["${TARGET_CLANG}"]
        EarlyTarget["early-linked-module-${OUTPUT}"]
    end

    subgraph Architectures["Target Architectures"]
        ArchAarch64["aarch64"]
        ArchArm["arm"]
        ArchMips["mips"]
        ArchX8664["x86_64"]
        ArchI386["i386"]
        ArchS390x["s390x"]
    end

    subgraph GeneratedArtifacts["Generated LLVM IR Files"]
        OutAarch64["early-linked-aarch64.ll"]
        OutArm["early-linked-arm.ll"]
        OutMips["early-linked-mips.ll"]
        OutX8664["early-linked-x86_64.ll"]
        OutI386["early-linked-i386.ll"]
        OutS390x["early-linked-s390x.ll"]
    end

    EarlyLinkedSrc --> CMakeBuild
    CMakeBuild --> TargetClang
    TargetClang --> EarlyTarget
    
    ArchAarch64 --> OutAarch64
    ArchArm --> OutArm
    ArchMips --> OutMips
    ArchX8664 --> OutX8664
    ArchI386 --> OutI386
    ArchS390x --> OutS390x

    EarlyTarget --> OutAarch64
    EarlyTarget --> OutArm
    EarlyTarget --> OutMips
    EarlyTarget --> OutX8664
    EarlyTarget --> OutI386
    EarlyTarget --> OutS390x
```

Sources: `CMakeLists.txt:180-210](), [share/doc/revng/developer-manual/qemu-helpers.md:1-65]()

### Early-Linked and Support Modules

For each target architecture (`aarch64`, `arm`, `mips`, `mipsel`, `x86_64`, `i386`, `s390x`) [CMakeLists.txt:190-197](), `CMakeLists.txt` executes Clang to compile `share/revng/early-linked.c` into optimized LLVM IR [CMakeLists.txt:198-206]():

```cmake
add_custom_command(
  OUTPUT "${CMAKE_BINARY_DIR}/share/revng/${OUTPUT}"
  DEPENDS "${CMAKE_SOURCE_DIR}/share/revng/early-linked.c"
  COMMAND
    ${TARGET_CLANG} ARGS "${CMAKE_SOURCE_DIR}/share/revng/early-linked.c" -o
    "${CMAKE_BINARY_DIR}/share/revng/${OUTPUT}" -S -emit-llvm -g
    -DTARGET_${ARCH} -I"${CMAKE_SOURCE_DIR}/share/revng"
    -I"${CMAKE_CURRENT_SOURCE_DIR}/include")
```

Support modules are similarly built for different configurations (e.g., `normal` and `trace`) to support instrumentation and exception handling [CMakeLists.txt:180-184]().

Sources: `CMakeLists.txt:180-210]()`

## Python Packaging and Library Organization

Python bindings and internal packages are defined and packaged into wheels using custom CMake functions defined in `python/CMakeLists.txt` [python/CMakeLists.txt:26-156](). The `python_module()` function copies and configures module sources [python/CMakeLists.txt:26-105](), while `python_wheel()` builds Python wheels [python/CMakeLists.txt:110-156]().

Library organization is managed via `lib/CMakeLists.txt`, which aggregates analysis passes and core libraries using macros such as `revng_add_analyses_library_internal()` and `revng_add_library_internal()` [lib/CMakeLists.txt:9-18]().

Sources: `python/CMakeLists.txt:26-156](), [lib/CMakeLists.txt:9-18]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ADT/FilteredGraphTraits.h](include/revng/ADT/FilteredGraphTraits.h)
- [include/revng/RestructureCFG/ScopeGraphAlgorithms.h](include/revng/RestructureCFG/ScopeGraphAlgorithms.h)
- [include/revng/RestructureCFG/SelectScopePass.h](include/revng/RestructureCFG/SelectScopePass.h)
- [include/revng/UnitTestHelpers/DotGraphObject.h](include/revng/UnitTestHelpers/DotGraphObject.h)
- [include/revng/UnitTestHelpers/UnitTestHelpers.h](include/revng/UnitTestHelpers/UnitTestHelpers.h)
- [lib/CliftTransforms/TerminalBranchComplementHoisting.cpp](lib/CliftTransforms/TerminalBranchComplementHoisting.cpp)
- [lib/RestructureCFG/CMakeLists.txt](lib/RestructureCFG/CMakeLists.txt)
- [lib/RestructureCFG/ScopeGraphAlgorithms.cpp](lib/RestructureCFG/ScopeGraphAlgorithms.cpp)
- [lib/RestructureCFG/SelectScopePass.cpp](lib/RestructureCFG/SelectScopePass.cpp)
- [lib/UnitTestHelpers/DotGraphObject.cpp](lib/UnitTestHelpers/DotGraphObject.cpp)
- [libexec/revng/mass-testing/dump-sections](libexec/revng/mass-testing/dump-sections)
- [libexec/revng/mass-testing/revng-test](libexec/revng/mass-testing/revng-test)
- [libexec/revng/mass-testing/symbolizer-wrapper](libexec/revng/mass-testing/symbolizer-wrapper)
- [libexec/revng/mass-testing/test-harness](libexec/revng/mass-testing/test-harness)
- [python/revng/internal/cli/_commands/mass_testing/__init__.py](python/revng/internal/cli/_commands/mass_testing/__init__.py)
- [python/revng/internal/cli/_commands/mass_testing/configure.py](python/revng/internal/cli/_commands/mass_testing/configure.py)
- [python/revng/internal/cli/_commands/mass_testing/generate_report/__init__.py](python/revng/internal/cli/_commands/mass_testing/generate_report/__init__.py)
- [python/revng/internal/cli/_commands/mass_testing/generate_report/db.py](python/revng/internal/cli/_commands/mass_testing/generate_report/db.py)
- [python/revng/internal/cli/_commands/mass_testing/generate_report/meta.py](python/revng/internal/cli/_commands/mass_testing/generate_report/meta.py)
- [python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py](python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py)
- [python/revng/internal/cli/_commands/mass_testing/generate_report/test_directory.py](python/revng/internal/cli/_commands/mass_testing/generate_report/test_directory.py)
- [python/revng/internal/cli/_commands/mass_testing/run.py](python/revng/internal/cli/_commands/mass_testing/run.py)
- [python/revng/model/external.py](python/revng/model/external.py)
- [share/doc/revng/references/mime-types.md](share/doc/revng/references/mime-types.md)
- [share/revng/mass-testing-meta.yml](share/revng/mass-testing-meta.yml)
- [share/revng/test/configuration/revng/decompilation.yml](share/revng/test/configuration/revng/decompilation.yml)
- [share/revng/test/configuration/revng/detect-stack-size.yml](share/revng/test/configuration/revng/detect-stack-size.yml)
- [share/revng/test/configuration/revng/end-to-end-translation.yml](share/revng/test/configuration/revng/end-to-end-translation.yml)
- [share/revng/test/configuration/revng/end-to-end.yml](share/revng/test/configuration/revng/end-to-end.yml)
- [share/revng/test/configuration/revng/for-collect-cfg.yml](share/revng/test/configuration/revng/for-collect-cfg.yml)
- [share/revng/test/configuration/revng/for-detect-abi.yml](share/revng/test/configuration/revng/for-detect-abi.yml)
- [share/revng/test/configuration/revng/for-invalidation.yml](share/revng/test/configuration/revng/for-invalidation.yml)
- [share/revng/test/configuration/revng/for-propagated-prototypes.yml](share/revng/test/configuration/revng/for-propagated-prototypes.yml)
- [share/revng/test/configuration/revng/model-to-header.yml](share/revng/test/configuration/revng/model-to-header.yml)
- [share/revng/test/configuration/revng/model.yml](share/revng/test/configuration/revng/model.yml)
- [share/revng/test/configuration/revng/runtime-segregation-tests.yml](share/revng/test/configuration/revng/runtime-segregation-tests.yml)
- [share/revng/test/configuration/revng/segregate-stack-accesses.yml](share/revng/test/configuration/revng/segregate-stack-accesses.yml)
- [share/revng/test/tests/abi/verify-abi-test-binaries.sh](share/revng/test/tests/abi/verify-abi-test-binaries.sh)
- [tests/filecheck/CMakeLists.txt](tests/filecheck/CMakeLists.txt)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-label.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-label.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-statement.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-both-goto-trailing-statement.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-empty-then-block.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-empty-then-block.mlir)
- [tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-switch-trailing-statement.mlir](tests/filecheck/clift/statement-rewrites/terminal-branch-complement-hoisting-switch-trailing-statement.mlir)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/FilteredGraphTraits.cpp](tests/unit/FilteredGraphTraits.cpp)
- [tests/unit/test_graphs/001.dot](tests/unit/test_graphs/001.dot)
- [typescript/mass-testing-report/src/crashes.html](typescript/mass-testing-report/src/crashes.html)
- [typescript/mass-testing-report/src/ooms.html](typescript/mass-testing-report/src/ooms.html)
- [typescript/mass-testing-report/src/timeouts.html](typescript/mass-testing-report/src/timeouts.html)

</details>



The testing infrastructure of `revng` provides comprehensive validation across multiple granularities, ranging from fine-grained C++ component unit tests to large-scale mass-testing campaigns, FileCheck-based intermediate representation (IR) pass verification, and end-to-end binary decompilation and re-compilation testing pipelines.

Sources: `tests/unit/CMakeLists.txt` [1-165](), `tests/filecheck/CMakeLists.txt` [1-18]()

---

## 1. Unit Tests

Unit tests validate isolated C++ classes, utilities, graph algorithms, and data structures (such as `LazySmallBitVector`, `MetaAddress`, `GenericGraph`, and stack access analysis helpers). They are implemented using the Boost.Test framework and integrated directly into CMake.

### Implementation and CMake Integration
Test executables are defined using `revng_add_test_executable` and registered via `revng_add_test` inside `tests/unit/CMakeLists.txt`. Test targets link against supporting helper libraries like `revngSupport` and `revngUnitTestHelpers`, alongside the Boost unit test framework and LLVM libraries.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMake["tests/unit/CMakeLists.txt"]
        TestExec["revng_add_test_executable(test_metaaddress ...)"]
        HelperLib["revngUnitTestHelpers"]
        BoostTest["Boost::unit_test_framework"]
        Source["tests/unit/MetaAddress.cpp"]
    end
    
    CMake --> TestExec
    TestExec --> Source
    TestExec --> HelperLib
    TestExec --> BoostTest
    
    style CMake fill:none,stroke:#000,stroke-width:1px
    style TestExec fill:none,stroke:#000,stroke-width:1px
    style HelperLib fill:none,stroke:#000,stroke-width:1px
    style BoostTest fill:none,stroke:#000,stroke-width:1px
    style Source fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Unit testing target creation and linkage flow.*

Sources: `tests/unit/CMakeLists.txt` [7-25](), `tests/unit/CMakeLists.txt` [123-131]()

---

## 2. FileCheck Tests

FileCheck tests ensure that LLVM IR and MLIR compiler passes (especially within the `Clift` dialect, expression rewrites, and c-legalization routines) produce expected output patterns. 

### Execution Model
The `tests/filecheck/CMakeLists.txt` file registers individual `ctest` entries through a custom `add_filecheck_test` CMake function. Each test invokes a wrapper script `simplit` alongside LLVM's `lit` configuration file (`lit.cfg.py`) pointing to test inputs in `tests/filecheck/`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FC_CMake["tests/filecheck/CMakeLists.txt"]
        Simplit["tests/filecheck/simplit"]
        LitConfig["tests/filecheck/lit.cfg.py"]
        TestFile["tests/filecheck/clift/backend/access.mlir"]
        FileCheck["LLVM FileCheck Utility"]
    end
    
    FC_CMake -->|add_filecheck_test| Simplit
    Simplit --> LitConfig
    LitConfig --> TestFile
    TestFile --> FileCheck
    
    style FC_CMake fill:none,stroke:#000,stroke-width:1px
    style Simplit fill:none,stroke:#000,stroke-width:1px
    style LitConfig fill:none,stroke:#000,stroke-width:1px
    style TestFile fill:none,stroke:#000,stroke-width:1px
    style FileCheck fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: FileCheck test execution pipeline.*

Sources: `tests/filecheck/CMakeLists.txt` [5-18]()

---

## 3. End-to-End Test Configurations

End-to-end tests validate complete binary processing workflows, from binary ingestion and project initialization to lifting, ABI enforcement, CFG rendering, and C code emission/verification. These are defined declaratively using YAML configurations.

### Declarative End-to-End Pipelines
The end-to-end pipeline configuration (`share/revng/test/configuration/revng/end-to-end.yml`) orchestrates sequences of `revng` CLI commands across test artifacts:
1. **Initialization (`revng.analyzed-model`)**: Initializes project structures using `revng project init` [share/revng/test/configuration/revng/end-to-end.yml:14]().
2. **Lifting (`revng.lifted`)**: Executes binary lifting artifacts (`project artifact lift`) [share/revng/test/configuration/revng/end-to-end.yml:25]().
3. **ABI Enforcement (`revng.enforce-abi`)**: Runs ABI enforcement checks [share/revng/test/configuration/revng/end-to-end.yml:36]().
4. **Code Emission and Verification (`revng.emit-and-check-c`)**: Exports recompilable archives and verifies decompiled C output via `revng check-decompiled-c` [share/revng/test/configuration/revng/end-to-end.yml:125]().

Sources: `share/revng/test/configuration/revng/end-to-end.yml` [5-127]()

---

## 4. ABI Compatibility Tests

ABI compatibility tests verify that function calling conventions and type definitions remain stable across model transformations, raw/C-ABI conversions, and DWARF debug data imports.

### Verification Script Workflow
The script `share/revng/test/tests/abi/verify-abi-test-binaries.sh` executes the following sequence:
1. Extracts DWARF debugging information using `llvm-dwarfdump` [share/revng/test/tests/abi/verify-abi-test-binaries.sh:21-23]().
2. Initializes a project model via `revng project init` and parses binaries using `project analyze parse-binary` [share/revng/test/tests/abi/verify-abi-test-binaries.sh:30-31]().
3. Prepares the model using `prepare-tested-model.py` [share/revng/test/tests/abi/verify-abi-test-binaries.sh:36-40]().
4. Performs round-trip conversions between `CABIFunctionDefinition` and `RawFunctionDefinition` using `convert-functions-to-raw` and `convert-functions-to-cabi` [share/revng/test/tests/abi/verify-abi-test-binaries.sh:43-57]().
5. Asserts compatibility using `check-compatibility-with-abi` and `ensure-rft-equivalence` [share/revng/test/tests/abi/verify-abi-test-binaries.sh:60-88]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Script["share/revng/test/tests/abi/verify-abi-test-binaries.sh"]
        DwarfDump["llvm-dwarfdump"]
        ParseBinary["revng project analyze parse-binary"]
        PrepModel["prepare-tested-model.py"]
        ToRaw["convert-functions-to-raw"]
        ToCABI["convert-functions-to-cabi"]
        CheckABI["revng check-compatibility-with-abi"]
    end
    
    Script --> DwarfDump
    Script --> ParseBinary
    ParseBinary --> PrepModel
    PrepModel --> ToRaw
    ToRaw --> ToCABI
    ToCABI --> ToRaw
    ToRaw --> CheckABI
    
    style Script fill:none,stroke:#000,stroke-width:1px
    style DwarfDump fill:none,stroke:#000,stroke-width:1px
    style ParseBinary fill:none,stroke:#000,stroke-width:1px
    style PrepModel fill:none,stroke:#000,stroke-width:1px
    style ToRaw fill:none,stroke:#000,stroke-width:1px
    style ToCABI fill:none,stroke:#000,stroke-width:1px
    style CheckABI fill:none,stroke:#000,stroke-width:1px
```

*Figure 3: ABI compatibility test verification pipeline.*

Sources: `share/revng/test/tests/abi/verify-abi-test-binaries.sh` [1-89]()

---

## 5. Mass Testing Infrastructure

Mass testing executes `revng` across large corpora of compiled binaries to detect crashes, performance regressions, and analysis failures. 

### Stacktrace Processing and Flamegraph Generation
The module `python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py` provides automated parsing and aggregation of crash stack traces:
* **`StacktraceLine`**: Represents individual stack frames containing symbol names, file paths, module names, and line numbers [python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py:57-61]().
* **`Stacktrace`**: Aggregates stack frames into unique hash signatures (`id_`) using `shake_256` hashing [python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py:91-101]().
* **`generate_flamegraph`**: Filters uninteresting library paths, calculates 95th-percentile stack lengths via `_percentile`, and outputs performance-compatible collapsed stack traces for visual flamegraph rendering [python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py:32-54, 184-215]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        JSONInput["Crash Log JSON"]
        Transform["stacktrace_transform()"]
        Line["StacktraceLine"]
        Trace["Stacktrace (shake_256 hash)"]
        Flame["generate_flamegraph()"]
    end
    
    JSONInput --> Transform
    Transform --> Line
    Line --> Trace
    Trace --> Flame
    
    style JSONInput fill:none,stroke:#000,stroke-width:1px
    style Transform fill:none,stroke:#000,stroke-width:1px
    style Line fill:none,stroke:#000,stroke-width:1px
    style Trace fill:none,stroke:#000,stroke-width:1px
    style Flame fill:none,stroke:#000,stroke-width:1px
```

*Figure 4: Mass testing stacktrace analysis and flamegraph generation flow.*

Sources: `python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py` [32-172](), `python/revng/internal/cli/_commands/mass_testing/generate_report/stacktrace.py` [184-215]()

---

# Page: Documentation, Conventions and TypeScript Bindings

# Documentation, Conventions and TypeScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/FromIRToExecutable.rst](docs/FromIRToExecutable.rst)
- [docs/GeneratedIRReference.rst](docs/GeneratedIRReference.rst)
- [docs/Overview.rst](docs/Overview.rst)
- [docs/PythonExample.rst](docs/PythonExample.rst)
- [docs/instrument.py](docs/instrument.py)
- [include/revng/CMakeLists.txt](include/revng/CMakeLists.txt)
- [include/revng/TupleTree/Introspection.h](include/revng/TupleTree/Introspection.h)
- [include/revng/TupleTree/TupleLikeTraits.h](include/revng/TupleTree/TupleLikeTraits.h)
- [libexec/revng/check-conventions](libexec/revng/check-conventions)
- [mkdocs.yml](mkdocs.yml)
- [python/revng/internal/cli/_commands/process_docs_yaml/__init__.py](python/revng/internal/cli/_commands/process_docs_yaml/__init__.py)
- [python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/analyses.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/artifacts.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/common.md.tpl)
- [python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl](python/revng/internal/cli/_commands/process_docs_yaml/pipeline.md.tpl)
- [share/doc/revng/assets/logo.svg](share/doc/revng/assets/logo.svg)
- [share/doc/revng/developer-manual/code-discovery.md](share/doc/revng/developer-manual/code-discovery.md)
- [share/doc/revng/developer-manual/index.md](share/doc/revng/developer-manual/index.md)
- [share/doc/revng/index.md](share/doc/revng/index.md)
- [share/doc/revng/javascripts/additional.js](share/doc/revng/javascripts/additional.js)
- [share/doc/revng/stylesheets/main.css](share/doc/revng/stylesheets/main.css)
- [share/revng/flake8-config](share/revng/flake8-config)
- [share/revng/rcc-config.yml](share/revng/rcc-config.yml)
- [typescript/CMakeLists.txt](typescript/CMakeLists.txt)
- [typescript/model.ts](typescript/model.ts)
- [typescript/package-model.json](typescript/package-model.json)
- [typescript/package.json](typescript/package.json)
- [typescript/tuple_tree.ts](typescript/tuple_tree.ts)

</details>



## Purpose and Scope
This page documents the auxiliary infrastructure supporting revng development and usage: the MkDocs documentation site, legacy reStructuredText guides, the coding convention enforcement system (`check-conventions` and `rcc-config.yml`), the TypeScript bindings for the TupleTree framework and binary model, and the mass-testing report UI.

---

## 1. Documentation Site and reStructuredText Guides

The revng documentation infrastructure spans an active Markdown-based documentation site built with `mkdocs` and a set of historical or reference reStructuredText (`.rst`) documents.

### MkDocs Configuration and Structure
The documentation site is configured via `mkdocs.yml` [mkdocs.yml:1-93] and draws content from the `share/doc/revng/` directory [mkdocs.yml:6]. It uses the Material theme (`material`) customized with the `revng` palette, DM Sans text fonts, DM Mono code fonts, and custom styling [mkdocs.yml:7-15]. 

The navigation tree is hierarchically organized into:
* **What's rev.ng?**: High-level introduction [mkdocs.yml:21].
* **User's manual**: Initial setup, key concepts (`MetaAddress`, model, artifacts/analyses), tutorials, and Python scripting [mkdocs.yml:22-34].
* **Developer's manual**: QEMU helpers, code discovery process, and ABI definitions [mkdocs.yml:35-39].
* **References**: Detailed reference documentation for models, artifacts, analyses, CLI interfaces (`revng`, `revng-merge-llvm`, `revng-ptml`), MIME types, PTML, and pipelines [mkdocs.yml:40-66].

### reStructuredText Reference Documents
In addition to the modern MkDocs site, the repository preserves specialized technical reference documents in `docs/`:
* `docs/GeneratedIRReference.rst`: Details the structure of the LLVM IR generated by `revng lift`, explaining global variables, CPU State Variables (CSVs) like `@rsp`, `@rax`, and program counter components (`@pc`, `@pc_epoch`, `@pc_address_space`, `@pc_type`), as well as segment variables [docs/GeneratedIRReference.rst:1-170]. It also defines the `MetaAddress` structure (`Epoch`, `AddressSpace`, `Type`, `Address`) [docs/GeneratedIRReference.rst:74-103].
* `docs/FromIRToExecutable.rst`: Documents how to manually transition from the generated LLVM IR (`translated.ll`) to a working executable via support functions (`support.c`), linking options, static compilation (`llc`), and section placement (`--section-start`) [docs/FromIRToExecutable.rst:1-159].

```mermaid
graph TD
    A["mkdocs.yml"] --> B["share/doc/revng/"]
    B --> C["User Manual"]
    B --> D["Developer Manual"]
    B --> E["References & CLI"]
    
    F["docs/"] --> G["GeneratedIRReference.rst"]
    F --> H["FromIRToExecutable.rst"]
    
    G --> I["MetaAddress & CSVs"]
    H --> J["support.c & Linking"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [mkdocs.yml:1-93] [docs/GeneratedIRReference.rst:1-170] [docs/FromIRToExecutable.rst:1-159]*

---

## 2. Coding Conventions and `check-conventions`

The revng codebase enforces rigorous style and correctness rules via `share/revng/rcc-config.yml` [share/revng/rcc-config.yml:1-192] and the asynchronous python execution engine `libexec/revng/check-conventions` [libexec/revng/check-conventions:1-955].

### Configuration (`rcc-config.yml`)
The convention framework defines matchers for file types (`c`, `python`, `bash`, `cmake`, `prettier`, `codespell`) [share/revng/rcc-config.yml:6-27] and divides verification into two categories:
* **`write_passes`**: Auto-formatting operations executed in parallel or single commands, including `clang-format` (with style rules), `cmake-format`, `black`, `isort`, and `prettier` [share/revng/rcc-config.yml:29-55].
* **`read_passes`**: Linting and checking passes including `flake8`, `mypy`, `LicenseCheckPass`, `CPPCheckPass`, `WhitespaceCheckPass`, `codespell`, and `CheckCommitPass` [share/revng/rcc-config.yml:56-191].

The `CPPCheckPass` enforces strict C++ rules across non-support files, such as:
* Mandating the use of `revng_{assert,check,abort,unreachable}` instead of standard `abort()` or `assert(false)` [share/revng/rcc-config.yml:153-157].
* Disallowing forbidden snippets like `llvm_unreachable`, bare `IRBuilder` usage (requiring `revng::IRBuilder` or forward declarations), and specific end-of-line patterns [share/revng/rcc-config.yml:105-131].
* Restricting header files from utilizing `static` functions, namespace clobbering (`using namespace ...`), or anonymous namespaces [share/revng/rcc-config.yml:167-181].

### Execution Engine (`check-conventions`)
The `libexec/revng/check-conventions` script parses `rcc-config.yml`, manages asynchronous execution subprocesses (`run_with_capture`) [libexec/revng/check-conventions:156-164], validates matchers against files, and accumulates `PassResult` objects to report styling or convention violations with highlighted terminal output [libexec/revng/check-conventions:63-104, 193-204].

```mermaid
graph TD
    A["rcc-config.yml"] --> B["check-conventions Script"]
    
    B --> C["write_passes"]
    B --> D["read_passes"]
    
    C --> E["clang-format"]
    C --> F["black / isort"]
    C --> G["prettier"]
    
    D --> H["flake8 / mypy"]
    D --> I["CPPCheckPass"]
    D --> J["License & Codespell"]
    
    I --> K["Enforce revng_assert"]
    I --> L["Disallow bare IRBuilder"]
    I --> M["Header Scope Rules"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [share/revng/rcc-config.yml:1-192] [libexec/revng/check-conventions:1-955]*

---

## 3. TypeScript Bindings and TupleTree Framework

To interact with revng models and tuple-trees in web interfaces or external tooling, revng provides a robust set of TypeScript bindings built on top of YAML parsing and tree manipulation utilities.

### TupleTree Core (`tuple_tree.ts`)
The `typescript/tuple_tree.ts` module implements core abstractions for navigating, referencing, and diffing tuple-tree structures:
* **`Reference<T, M>`**: Represents a pointer to another element in the tuple tree. Provides `.resolve(root)` to fetch the referenced node via path lookup, serialization via `toJSON()`, and equality comparisons [typescript/tuple_tree.ts:31-65].
* **Path Traversal**: Functions like `_getElementByPath<T>` and `_setElementByPath<T>` split tree paths (e.g., `/functions/0/name`) and traverse nested objects or keyed arrays [typescript/tuple_tree.ts:106-206].
* **`DiffSet`**: Manages and serializes/deserializes tree differences (`IDiffSet`, `Diff`), supporting reversion and YAML serialization (`yaml.Document`) [typescript/tuple_tree.ts:210-243].

### Model Bindings (`model.ts`)
The `typescript/model.ts` module implements concrete model types, most notably `MetaAddress`:
* **`MetaAddress`**: Parses, validates, and manipulates execution addresses across different architectures (`Code_x86_64`, `Code_arm`, `Generic32`, etc.) [typescript/model.ts:7-140].
* Validates address ranges against architecture-specific bit limits (`maxValue`), handles epochs and address spaces, and supports offset additions [typescript/model.ts:22-115].

### Build and Packaging (`typescript/CMakeLists.txt`)
The TypeScript codebase is built and packaged using CMake custom commands and npm scripts defined in `typescript/CMakeLists.txt` [typescript/CMakeLists.txt:1-57]. The `typescript_module` macro configures target packages (such as `model`) by invoking `build-tupletree.sh` against dependencies and producing `.ts.tgz` archives and node modules [typescript/CMakeLists.txt:20-50]. NPM dependencies are managed via `typescript/package.json` [typescript/package.json:1-10], which includes `yaml`, `fast-equals`, and `typescript`.

```mermaid
graph TD
    A["typescript/CMakeLists.txt"] --> B["typescript_module macro"]
    B --> C["build-tupletree.sh"]
    
    C --> D["typescript/tuple_tree.ts"]
    C --> E["typescript/model.ts"]
    
    D --> F["Reference<T, M>"]
    D --> G["DiffSet & Path Resolution"]
    
    E --> H["MetaAddress Parsing"]
    E --> I["Architecture Validation"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [typescript/tuple_tree.ts:1-244] [typescript/model.ts:1-141] [typescript/CMakeLists.txt:1-57] [typescript/package.json:1-10]*

---

## 4. Mass-Testing Report UI

Located within the TypeScript infrastructure (`typescript/mass-testing-report`), revng provides a dedicated reporting user interface [typescript/CMakeLists.txt:57]. This UI consumes test execution results and artifact outputs to render comprehensive reports on decompilation correctness, regression tracking, and mass-testing performance across diverse binary corpora.

```mermaid
graph TD
    A["typescript/CMakeLists.txt"] --> B["mass-testing-report UI"]
    B --> C["Test Result Ingestion"]
    B --> D["Regression Tracking"]
    B --> E["Artifact Visualization"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [typescript/CMakeLists.txt:57]*

---

# Page: Interactive Editing Analyses

# Interactive Editing Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ClangToModel/CompileFlags.h](include/revng/ClangToModel/CompileFlags.h)
- [include/revng/ClangToModel/QualTypeToModel.h](include/revng/ClangToModel/QualTypeToModel.h)
- [include/revng/CliftTransforms/CMakeLists.txt](include/revng/CliftTransforms/CMakeLists.txt)
- [include/revng/CliftTransforms/EmitFieldAccesses.h](include/revng/CliftTransforms/EmitFieldAccesses.h)
- [include/revng/CliftTransforms/ExpressionPostProcessing.td](include/revng/CliftTransforms/ExpressionPostProcessing.td)
- [include/revng/CliftTransforms/Passes.h](include/revng/CliftTransforms/Passes.h)
- [include/revng/CliftTransforms/Passes.td](include/revng/CliftTransforms/Passes.td)
- [include/revng/CliftTransforms/PatternRewriter.h](include/revng/CliftTransforms/PatternRewriter.h)
- [include/revng/PTML/Tag.h](include/revng/PTML/Tag.h)
- [lib/ClangToModel/CMakeLists.txt](lib/ClangToModel/CMakeLists.txt)
- [lib/ClangToModel/CompileFlags.cpp](lib/ClangToModel/CompileFlags.cpp)
- [lib/ClangToModel/QualTypeToModel.cpp](lib/ClangToModel/QualTypeToModel.cpp)
- [lib/CliftTransforms/CMakeLists.txt](lib/CliftTransforms/CMakeLists.txt)
- [lib/CliftTransforms/EmitFieldAccesses.cpp](lib/CliftTransforms/EmitFieldAccesses.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/BestTraversal.cpp](lib/CliftTransforms/EmitFieldAccesses/BestTraversal.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/BestTraversal.h](lib/CliftTransforms/EmitFieldAccesses/BestTraversal.h)
- [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp](lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.h](lib/CliftTransforms/EmitFieldAccesses/FieldAccessReplacement.h)
- [lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.cpp](lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.cpp)
- [lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.h](lib/CliftTransforms/EmitFieldAccesses/PointerArithmetic.h)
- [lib/CliftTransforms/ExpressionPostProcessing.cpp](lib/CliftTransforms/ExpressionPostProcessing.cpp)
- [lib/CliftTransforms/PatternRewriter.cpp](lib/CliftTransforms/PatternRewriter.cpp)
- [lib/EditCBody/EditCBodyAnalysis.cpp](lib/EditCBody/EditCBodyAnalysis.cpp)
- [lib/EditCType/CMakeLists.txt](lib/EditCType/CMakeLists.txt)
- [lib/EditCType/EditCType.cpp](lib/EditCType/EditCType.cpp)
- [lib/EditCType/EditCTypeAnalysis.cpp](lib/EditCType/EditCTypeAnalysis.cpp)
- [lib/PTML/Tag.cpp](lib/PTML/Tag.cpp)
- [libexec/revng/check-decompiled-c](libexec/revng/check-decompiled-c)
- [share/revng/compile-flags-sanity.cfg](share/revng/compile-flags-sanity.cfg)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/check-against.yml](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/check-against.yml)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/edit.c](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-inline/edit.c)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/check-against.yml](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/check-against.yml)
- [share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/edit.c](share/revng/test/tests/analysis/EditCTypeAnalysis/cft-marked-noreturn/edit.c)

</details>



The interactive editing subsystem in `revng` provides mechanisms for analysts to modify binary models (types, function signatures, and function bodies) by writing standard C code. Instead of mutating the internal `TupleTree<model::Binary>` [lib/EditCType/EditCTypeAnalysis.cpp:61]() data structures directly, users can edit C representations. These edits are processed by Clang frontends, validated, and translated back into the model via specialized analyses: `EditCType`, `EditCBody`, `ClangToModel`, and annotation-driven renames.

---

## 1. Interactive Editing Pipeline Architecture

The interactive editing workflow operates as a round-trip transformation pipeline. The system exports model definitions or function decompilations into C source files augmented with metadata annotations. The user or an external tool modifies the C code. Then, Clang parses the modified code, and the AST is visited to apply differences back to the original model.

```mermaid
graph TD
    Model["TupleTree<model::Binary>"] -->|clift::makeHeaderModule| Header["Temporary C Header File"]
    Header -->|parseCompiledC| ClangFrontend["clang::tooling::runToolOnCodeWithArgs"]
    ClangFrontend -->|DeclVisitor| AST["Clang AST (TranslationUnitDecl)"]
    AST -->|QualTypeToModel| ModelUpdates["Model Mutations (Result TupleTree)"]
    
    subnames["Code Entity Mapping"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    Sources: lib/EditCType/EditCTypeAnalysis.cpp:60-185
```

**Sources:** `lib/EditCType/EditCTypeAnalysis.cpp`, `lib/EditCType/EditCType.cpp`

---

## 2. ClangToModel Subsystem

The `ClangToModel` subsystem bridges the Clang Abstract Syntax Tree (AST) space and `revng`'s internal model space (`model::Binary`). When C declarations are parsed, Clang types (`QualType`) and declarations (`Decl`) must be translated into model equivalents (`model::TypeDefinition`, `model::Function`, `model::StructDefinition`, etc.).

### Key Components and Data Flow
* **`QualTypeToModel`**: Translates Clang `QualType` instances into `model::UpcastableType` or specific type definitions [lib/ClangToModel/QualTypeToModel.cpp:1-50](). It handles pointer indirections, integer conversions, array bounds, and record types.
* **`DeclVisitor`**: Inherits from `clang::RecursiveASTVisitor` to walk the parsed AST nodes (`FunctionDecl`, `RecordDecl`, `EnumDecl`, `TypedefDecl`) [lib/EditCType/EditCType.cpp:110-147]().
* **Compile Flags**: `revng` configures Clang compilation arguments through `CompileFlags.h` and helper configuration files to ensure target data models (pointers widths, endianness) match the analyzed binary [include/revng/ClangToModel/CompileFlags.h:1-17]().

```mermaid
graph TD
    ClangAST["clang::Decl"] -->|DeclVisitor::VisitRecordDecl| RecordHandling["Handle Struct/Union Definition"]
    ClangAST -->|DeclVisitor::VisitFunctionDecl| FunctionHandling["Handle Function Signature"]
    ClangAST -->|DeclVisitor::VisitTypedefDecl| TypedefHandling["Handle Typedef Declaration"]
    RecordHandling -->|QualTypeToModel| ModelType["model::TypeDefinition"]
    FunctionHandling -->|QualTypeToModel| ModelFunc["model::Function"]
    
    Sources: lib/EditCType/EditCType.cpp:110-182, lib/ClangToModel/QualTypeToModel.cpp:1-40
```

**Sources:** `lib/EditCType/EditCType.cpp`, `lib/ClangToModel/QualTypeToModel.cpp`, `include/revng/ClangToModel/CompileFlags.h`

---

## 3. EditCType Analysis

`EditCType` allows users to edit type definitions, add new types, or modify function signatures using C syntax. 

### Implementation Details
1. **State Initialization**: `EditCTypeState` wraps the original model (`TupleTree<model::Binary> &Model`) and creates an isolated copy (`Result`) where mutations are applied [lib/EditCType/EditCTypeAnalysis.cpp:59-84]().
2. **Action Dispatch (`prepareActionHelper`)**: Determines whether the user is adding a type, editing a specific function, or editing a type definition based on a location string (e.g., using `pipeline::locationFromString`) [lib/EditCType/EditCTypeAnalysis.cpp:86-125]().
3. **Filtered Header Generation**: `emitFilteredHeader` generates a temporary C header containing existing type declarations while omitting the type currently under edit (to prevent redefinition errors) [lib/EditCType/EditCTypeAnalysis.cpp:139-175](). This utilizes `clift::makeHeaderModule` and `TypeDefinitionEmitter`.
4. **Compilation and AST Walking**: `parseCompiledC` runs Clang on the user-edited code combined with the generated header [lib/EditCType/EditCTypeAnalysis.cpp:177-185](). The `DeclVisitor` processes the resulting declarations and updates the model.

```mermaid
graph TD
    Init["EditCTypeState::EditCTypeState"] --> Prepare["prepareActionHelper"]
    Prepare -->|Type Location| EditType["EditCTypeEditTypeAction"]
    Prepare -->|Function Location| EditFunc["EditCTypeEditFunctionAction"]
    Prepare -->|Empty Location| AddType["EditCTypeAddTypeAction"]
    EditType --> EmitHeader["emitFilteredHeader"]
    EmitHeader --> ParseC["parseCompiledC"]
    ParseC --> ASTVisit["DeclVisitor::run"]

    Sources: lib/EditCType/EditCTypeAnalysis.cpp:59-185
```

**Sources:** `lib/EditCType/EditCTypeAnalysis.cpp`, `lib/EditCType/EditCType.cpp`

---

## 4. EditCBody Analysis

While `EditCType` handles signatures and data structures, `EditCBody` focuses on modifying the executable statements inside function bodies. 

### Mechanism
* **Source Extraction**: Decompiled C code for a function body is extracted using the PTML (Program Text Markup Language) subsystem and presented to the user.
* **Re-parsing**: When the user submits an updated function body, `EditCBody` parses the C code via Clang, mapping statements back to the internal `clift` or LLVM IR representation, or updating local variable metadata (`model::LocalVariable`, `model::GotoLabel`) stored within `model::Function` [lib/EditCBody/EditCBodyAnalysis.cpp:1-50]().
* **Metadata Preservation**: Functions retain their comments, local variables, stack frame definitions, and call site prototypes during body substitution via helper functions like `preserveMetadata` [lib/EditCType/EditCType.cpp:33-43]().

**Sources:** `lib/EditCBody/EditCBodyAnalysis.cpp`, `lib/EditCType/EditCType.cpp`

---

## 5. Annotations and Renaming (`LLMRename`)

Interactive editing relies heavily on Clang attribute annotations to preserve semantic mapping between C declarations and binary model entities (such as original symbol names, register assignments, and calling conventions).

### Annotation Handling
* **Attribute Macros**: The codebase uses Clang `__attribute__((annotate(...)))` to embed metadata into the C source code emitted to the user.
* **`DeclVisitor::parseStringAnnotation` / `parseIntegerAnnotation`**: Extracts annotated metadata from Clang AST nodes during round-trip parsing [lib/EditCType/EditCType.cpp:160-167]().
* **Automatic vs. User Names**: `setNameIfNotAutomatic` checks whether a name was explicitly provided by an analyst or generated automatically by `model::CNameBuilder`, ensuring user-supplied renames (including those assisted by LLM-based renaming tools) persist across model updates [lib/EditCType/EditCType.cpp:57-77]().

```mermaid
graph TD
    UserC["C Source with __attribute__((annotate))"] --> ClangParse["Clang AST Visitor"]
    ClangParse --> ParseAnnot["DeclVisitor::parseStringAnnotation"]
    ParseAnnot --> NameCheck["model::CNameBuilder::isAutomaticName"]
    NameCheck -->|User Defined| UpdateName["Entity.Name() = NewName"]
    NameCheck -->|Automatic| SkipName["Retain Empty / Default Name"]

    Sources: lib/EditCType/EditCType.cpp:57-77, lib/EditCType/EditCType.cpp:160-167
```

**Sources:** `lib/EditCType/EditCType.cpp`, `lib/PTML/Tag.h`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/revng/Clift/Clift.td](include/revng/Clift/Clift.td)
- [include/revng/CliftPipes/Clifter.h](include/revng/CliftPipes/Clifter.h)
- [include/revng/CliftPipes/ImportDescriptiveInfo.h](include/revng/CliftPipes/ImportDescriptiveInfo.h)
- [include/revng/CliftPipes/ImportTypes.h](include/revng/CliftPipes/ImportTypes.h)
- [include/revng/CliftTransforms/ExpressionHelpers.td](include/revng/CliftTransforms/ExpressionHelpers.td)
- [include/revng/CliftTransforms/Expressions.td](include/revng/CliftTransforms/Expressions.td)
- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [include/revng/Model/Binary.h](include/revng/Model/Binary.h)
- [include/revng/Model/Helpers.h](include/revng/Model/Helpers.h)
- [include/revng/Model/PrimitiveType.h](include/revng/Model/PrimitiveType.h)
- [include/revng/Model/Type.h](include/revng/Model/Type.h)
- [include/revng/Pipebox/MLIRPipe.h](include/revng/Pipebox/MLIRPipe.h)
- [include/revng/Pipebox/MergeLLVMModules.h](include/revng/Pipebox/MergeLLVMModules.h)
- [include/revng/PromoteStackPointer/SegregateStackAccesses.h](include/revng/PromoteStackPointer/SegregateStackAccesses.h)
- [include/revng/Support/BasicBlockID.h](include/revng/Support/BasicBlockID.h)
- [include/revng/Support/Callgrind.h](include/revng/Support/Callgrind.h)
- [include/revng/Support/ClassSentinel.h](include/revng/Support/ClassSentinel.h)
- [include/revng/Support/Debug.h](include/revng/Support/Debug.h)
- [include/revng/Support/ExplicitSpecializations.h](include/revng/Support/ExplicitSpecializations.h)
- [include/revng/Support/MetaAddress.h](include/revng/Support/MetaAddress.h)
- [lib/Canonicalize/CMakeLists.txt](lib/Canonicalize/CMakeLists.txt)
- [lib/Clift/Clift.cpp](lib/Clift/Clift.cpp)
- [lib/CliftEmitC/CBackend.cpp](lib/CliftEmitC/CBackend.cpp)
- [lib/CliftEmitC/CSemantics.cpp](lib/CliftEmitC/CSemantics.cpp)
- [lib/CliftPipes/ImportDescriptiveInfo.cpp](lib/CliftPipes/ImportDescriptiveInfo.cpp)
- [lib/CliftPipes/ImportTypes.cpp](lib/CliftPipes/ImportTypes.cpp)
- [lib/CliftTransforms/Expressions.cpp](lib/CliftTransforms/Expressions.cpp)
- [lib/CliftTransforms/ImmediateRadixDeduction.cpp](lib/CliftTransforms/ImmediateRadixDeduction.cpp)
- [lib/CliftTransforms/Legalization.cpp](lib/CliftTransforms/Legalization.cpp)
- [lib/CliftTransforms/RewriteHelpers.cpp](lib/CliftTransforms/RewriteHelpers.cpp)
- [lib/Clifter/Clifter.cpp](lib/Clifter/Clifter.cpp)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [lib/Model/Binary.cpp](lib/Model/Binary.cpp)
- [lib/Model/CMakeLists.txt](lib/Model/CMakeLists.txt)
- [lib/Model/Type.cpp](lib/Model/Type.cpp)
- [lib/Pipebox/CMakeLists.txt](lib/Pipebox/CMakeLists.txt)
- [lib/Pipebox/MLIRPipe.cpp](lib/Pipebox/MLIRPipe.cpp)
- [lib/Pipebox/MergeLLVMModules.cpp](lib/Pipebox/MergeLLVMModules.cpp)
- [lib/Pipebox/Pipebox.cpp](lib/Pipebox/Pipebox.cpp)
- [lib/Support/BasicBlockID.cpp](lib/Support/BasicBlockID.cpp)
- [lib/Support/Debug.cpp](lib/Support/Debug.cpp)
- [lib/Support/MetaAddress.cpp](lib/Support/MetaAddress.cpp)
- [python/revng/internal/pipeline.yml](python/revng/internal/pipeline.yml)
- [tests/filecheck/clift/backend/immediate.mlir](tests/filecheck/clift/backend/immediate.mlir)
- [tests/unit/CliftType.cpp](tests/unit/CliftType.cpp)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)
- [tests/unit/ModelType.cpp](tests/unit/ModelType.cpp)
- [tests/unit/ModelType.inc](tests/unit/ModelType.inc)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, architectural concepts, abbreviations, and domain jargon used throughout the `revng` repository. It provides exact code pointers to locate where these concepts are implemented, structured, or processed.

Sources: [include/revng/Model/Binary.h:1-3](), [lib/Pipebox/Pipebox.cpp:1-4]()

---

## 1. Core Data Structures and Modeling

### `model::Binary`
The central C++ class representing the entire imported binary file, including its segments, functions, types, symbols, and architecture metadata. It acts as the root node of the binary model system.
- Defined in: `include/revng/Model/Binary.h:44-46`()

### `MetaAddress`
An encoded address representation that combines an address value with its architectural interpretation (e.g., `Code_x86_64`, `Code_arm_thumb`, `Generic32`), preventing ambiguities when dealing with multi-architecture binaries or special address spaces.
- Defined in: `include/revng/Support/MetaAddress.h:37-74`()

### TupleTree
A metaprogramming and serialization framework used to define hierarchical model structures, automate JSON/YAML schema generation, handle model diffing, and generate TypeScript bindings.
- Configured in: `lib/Model/CMakeLists.txt:30-60`()

Sources: [include/revng/Model/Binary.h:44-46](), [include/revng/Support/MetaAddress.h:37-74](), [lib/Model/CMakeLists.txt:30-60]()

### Diagram: Domain Concepts to Code Entities
The following diagram maps high-level architectural domain concepts to their concrete C++ classes and file locations in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        BinaryModel["Binary Model Root"]
        AddressEncoding["Cross-Architecture Address"]
        ModelSerialization["Hierarchical Model / TupleTree"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModelBinary["model::Binary\ninclude/revng/Model/Binary.h"]
        MetaAddr["MetaAddress\ninclude/revng/Support/MetaAddress.h"]
        TTGen["target_tuple_tree_generator\nlib/Model/CMakeLists.txt"]
    end

    BinaryModel --> ModelBinary
    AddressEncoding --> MetaAddr
    ModelSerialization --> TTGen
```
Sources: [include/revng/Model/Binary.h:44-46](), [include/revng/Support/MetaAddress.h:37-74](), [lib/Model/CMakeLists.txt:30-60]()

---

## 2. Lifting and Intermediate Representations

### LLVM IR Root Module (`llvm-root`)
The initial lifting output containing a single massive LLVM function where all translated machine code blocks reside before control-flow graph recovery and function isolation.
- Pipeline definition: `python/revng/internal/pipeline.yml:137-156`()

### CSVs (CPU State Variables)
Global or local variables representing the guest architecture's CPU registers and condition flags (e.g., general-purpose registers, program counter) within LLVM IR during lifting.

### Clift
`revng`'s custom MLIR dialect designed to represent C-like high-level control structures, expressions, and statements, serving as the bridge between LLVM IR and C source emission.
- Defined in: `include/revng/Clift/Clift.td:20-24`()
- Context initialization: `lib/Clift/Clift.cpp:16-27`()

Sources: [python/revng/internal/pipeline.yml:137-156](), [include/revng/Clift/Clift.td:20-24](), [lib/Clift/Clift.cpp:16-27]()

### Diagram: Transformation Pipeline Concepts to MLIR/IR Classes
The diagram below connects transformation concepts to their respective MLIR dialects, emitters, and pipeline task configurations.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LiftingOutput["Lifted Machine Code (LLVM IR)"]
        CStyleIR["C-Like MLIR Representation"]
        CodeEmission["C Source Emitter"]
    end

    subgraph CodeSpace["Code Entity Space"]
        LLVMRoot["llvm-root Container\npython/revng/internal/pipeline.yml"]
        CliftDialect["clift::CliftDialect\ninclude/revng/Clift/Clift.td"]
        CEmitterClass["clift::CliftToCEmitter\nlib/CliftEmitC/CBackend.cpp"]
    end

    LiftingOutput --> LLVMRoot
    CStyleIR --> CliftDialect
    CodeEmission --> CEmitterClass
```
Sources: [python/revng/internal/pipeline.yml:137-156](), [include/revng/Clift/Clift.td:20-24](), [lib/CliftEmitC/CBackend.cpp:70-83]()

---

## 3. Analysis and Subsystems

### ABI (Application Binary Interface)
Defines function calling conventions, argument passing registers, stack layout rules, and data models (`CDataModel`) used to translate between raw low-level function signatures and standard C prototypes (`CABIFunctionDefinition`).
- Target ABI resolution: `lib/Model/Binary.cpp:155-174`()

### DLA (Data Layout Analysis)
A type-recovery subsystem that builds a type system graph from LLVM IR memory accesses, collapses strongly connected components (SCCs), arranges access hierarchies, and writes recovered struct/array layouts back into `model::Binary`.
- Node printing & graph dumps: `lib/DataLayoutAnalysis/DLATypeSystem.cpp:35-51`()

### PTML (Program Text Markup Language)
A markup format and token-emission system used to generate syntax-highlighted C code, documentation comments, and clickable code entity references.
- C token emitter usage: `lib/CliftEmitC/CBackend.cpp:14-16`()

### Pipebox / Pypeline
The pipeline orchestration and container management framework that registers pipes, analyses, and container types, exposing them through Python bindings (`_pipebox`) and CLI runners.
- Registered containers and pipes: `lib/Pipebox/Pipebox.cpp:69-90`()

Sources: [lib/Model/Binary.cpp:155-174](), [lib/DataLayoutAnalysis/DLATypeSystem.cpp:35-51](), [lib/CliftEmitC/CBackend.cpp:14-16](), [lib/Pipebox/Pipebox.cpp:69-90]()