<!-- source: DeepWiki mcp.deepwiki.com · repo YYadorigi/HLSL-Decompiler · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



The **HLSL Decompiler** is a utility designed to translate compiled shader formats—specifically **DXBC** (Shader Model 5.x), **DXIL** (Shader Model 6.x), and **SPIR-V**—back into readable **HLSL** source code [README.md:1-4](). It is primarily optimized for analyzing shaders in modern graphics engines like **Unreal Engine 5** by integrating directly into **RenderDoc** as a custom analysis tool [README.md:18-50]().

### Core Purpose
The project acts as an orchestrator that chains multiple specialized vendor tools into a unified translation pipeline. By automating the intermediate steps (e.g., converting DXBC to DXIL before moving to SPIR-V), it allows developers to view high-level HLSL code even when the source is only available in binary form.

### System Orchestration
The primary entry point is `main.cpp`, which parses command-line arguments to determine the input format and invokes the necessary sequence of vendor binaries via system calls [main.cpp:9-20]().

**Tool Pipeline Mapping**
The following diagram illustrates how the `main` function maps user-provided flags to the internal toolchain:

```mermaid
graph TD
    subgraph "CLI Entry Space"
        A["main(argc, argv)"]
    end

    subgraph "Logic Space (main.cpp)"
        A --> B{"mode check"}
        B -- "-dxbc" --> C["DXBC Pipeline"]
        B -- "-dxil" --> D["DXIL Pipeline"]
        B -- "-spirv" --> E["SPIR-V Pipeline"]
    end

    subgraph "Code Entity Space (Vendor Tools)"
        C --> T1["dxbc2dxil.exe"]
        C --> T2["dxil-spirv.exe"]
        C --> T3["spirv-cross.exe"]
        
        D --> T2
        D --> T3
        
        E --> T3
    end

    style A stroke-width:2px
    style T1 stroke-dasharray: 5 5
    style T2 stroke-dasharray: 5 5
    style T3 stroke-dasharray: 5 5
```
**Sources:** [main.cpp:9-41](), [main.cpp:62-138]()

### Integration & Use Case
The primary use case for this tool is within **RenderDoc**. Because RenderDoc often captures shaders in their compiled binary formats, this decompiler provides a bridge to view the logic in HLSL. The project includes `HLSLDecompiler.bat` to facilitate this integration, ensuring that the decompiler's output is correctly piped to RenderDoc's interface [README.md:26, 36, 46]().

**Workflow Diagram**
This diagram shows the relationship between the user's environment, the `HLSLDecompiler` orchestrator, and the underlying file system.

```mermaid
graph LR
    subgraph "User Space"
        RD["RenderDoc Custom Tool"]
        BAT["HLSLDecompiler.bat"]
    end

    subgraph "Orchestrator (main.cpp)"
        EXE["HLSLDecompiler.exe"]
        FS["std::filesystem"]
    end

    subgraph "Intermediate Artifacts"
        DXIL[".dxil file"]
        SPV[".spv file"]
    end

    RD --> BAT
    BAT --> EXE
    EXE --> FS
    FS -.->|"generates"| DXIL
    FS -.->|"generates"| SPV
    EXE -->|"cleanup"| FS
```
**Sources:** [main.cpp:59-60](), [main.cpp:100-101](), [README.md:22-49]()

### Wiki Map
This wiki is divided into the following sections to guide you through setup and technical understanding:

*   **[Getting Started](#1.1)**: Detailed instructions on prerequisites (CMake 3.10+, C++17) and the build process to generate the `Release` binaries.
*   **[RenderDoc Plugin Integration](#1.2)**: A configuration guide for setting up the decompiler as a "Custom Tool" in RenderDoc, including specific command-line arguments for `-dxbc`, `-dxil`, and `-spirv`.
*   **[Architecture](#2)**: A deep dive into how `main.cpp` manages the translation pipelines and how the CMake build system aggregates vendor dependencies.
*   **[Vendor Dependencies](#3)**: Details on the third-party submodules used: `DirectXShaderCompiler`, `dxil-spirv`, and `SPIRV-Cross`.

**Sources:** [README.md:9-16](), [main.cpp:12-20]()

---

