<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 10 Pipeline System (Pipebox / Pypeline) · fetched 2026-11-16 -->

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

