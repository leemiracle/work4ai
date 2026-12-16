<!-- source: DeepWiki mcp.deepwiki.com · repo YYadorigi/HLSL-Decompiler · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)

</details>



The HLSL Decompiler is designed as a modular orchestrator that leverages industry-standard shader translation tools to convert compiled binary formats (DXBC, DXIL, and SPIR-V) back into human-readable HLSL. The system architecture is divided into two primary domains: the **Translation Pipeline**, which handles runtime tool execution, and the **Build System**, which manages complex vendor dependencies.

## System Overview

The core logic resides in `main.cpp`, which acts as a dispatcher. Based on the command-line flags provided (`-dxbc`, `-dxil`, or `-spirv`), the application dynamically constructs a sequence of external process calls. It manages the lifecycle of intermediate temporary files and ensures that all required vendor binaries are present in the execution environment.

### Tool Chain Mapping

The following diagram illustrates how the natural language concept of "Decompilation" maps to specific code entities and external vendor tools.

**Diagram: Logical Translation Flow**
```mermaid
graph TD
    subgraph "main.cpp (Orchestrator)"
        Input["Input File"] --> ModeSelect{"Mode Selection"}
        ModeSelect -- "-dxbc" --> DXBC_Path["DXBC Pipeline"]
        ModeSelect -- "-dxil" --> DXIL_Path["DXIL Pipeline"]
        ModeSelect -- "-spirv" --> SPV_Path["SPIR-V Pipeline"]
    end

    subgraph "Vendor Space (External Tools)"
        DXBC_Path --> T1["dxbc2dxil.exe"]
        T1 --> T2["dxil-spirv.exe"]
        DXIL_Path --> T2
        T2 --> T3["spirv-cross.exe"]
        SPV_Path --> T3
    end

    T3 --> Output["Output .hlsl"]
```
**Sources:** [main.cpp:9-41](), [main.cpp:62-138]()

## Translation Pipeline

The translation pipeline is a multi-stage process that utilizes `std::system` to invoke vendor tools via the Windows command processor (`cmd /c`). The orchestrator determines the necessary stages:
*   **Three-Stage:** DXBC → DXIL → SPIR-V → HLSL.
*   **Two-Stage:** DXIL → SPIR-V → HLSL.
*   **Single-Stage:** SPIR-V → HLSL.

The application performs strict validation of the environment, checking for the existence of `dxbc2dxil.exe`, `dxil-spirv.exe`, and `spirv-cross.exe` in the application's directory before commencing translation.

For a detailed breakdown of CLI parsing, temporary file handling (`.dxil`, `.spv`), and specific tool flags (e.g., `--raw-llvm`), see the **[Translation Pipeline](#2.1)** child page.

**Sources:** [main.cpp:22-33](), [main.cpp:70-98]()

## Build System & Deployment

The build system is managed via CMake and is designed to handle the disparate build requirements of three major submodules: `DirectXShaderCompiler`, `dxil-spirv`, and `SPIRV-Cross`. 

### Dependency Management
The project uses `ExternalProject_Add` to isolate the build environments of these dependencies. This prevents header conflicts and allows for specific optimization flags, such as disabling LLVM targets in `dxcompiler` to speed up build times.

### Output Aggregation
A critical part of the architecture is the `POST_BUILD` step. Because the orchestrator expects all vendor tools to be co-located with the main executable, CMake automatically copies the resulting `.exe` and `.dll` files from their respective build directories into a single deployment folder.

**Diagram: Build and Assembly Process**
```mermaid
graph LR
    subgraph "CMake (ExternalProject_Add)"
        Dxc["DirectXShaderCompiler"]
        DS["dxil-spirv"]
        SC["SPIRV-Cross"]
    end

    subgraph "POST_BUILD Assembly"
        Dxc -- "copy" --> Bin["/Release/"]
        DS -- "copy" --> Bin
        SC -- "copy" --> Bin
        Main["HLSLDecompiler.exe"] -- "copy" --> Bin
        Batch["HLSLDecompiler.bat"] -- "copy" --> Bin
    end

    Bin --> Dist["Deployment Package"]
```

For details on submodule initialization, the specific CMake targets (`dxbc2dxil`, `dxil-spirv-c-shared`, etc.), and the generation of the RenderDoc bridge script, see the **[Build System](#2.2)** child page.

**Sources:** [CMakeLists.txt:26-64](), [CMakeLists.txt:78-99](), [CMakeLists.txt:117-125]()

## Key Components

| Component | File/Path | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `main.cpp` | CLI parsing, tool sequencing, and file cleanup. |
| **Bridge Script** | `HLSLDecompiler.bat` | Interfaces between RenderDoc and the file-based decompiler. |
| **DXBC Converter** | `vendor/DirectXShaderCompiler` | Converts legacy DXBC to DXIL bitcode. |
| **SPIR-V Translator** | `vendor/dxil-spirv` | Bridges the gap between DirectX and Vulkan ecosystems. |
| **HLSL Generator** | `vendor/SPIRV-Cross` | Final stage that produces human-readable HLSL. |

**Sources:** [main.cpp:22-25](), [CMakeLists.txt:102-115]()

---

