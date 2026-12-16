# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



This page provides a comprehensive guide for setting up the HLSL Decompiler development environment, building the project from source, and verifying the generated binaries. The HLSL Decompiler is designed to bridge various shader bytecode formats (DXBC, DXIL, SPIR-V) back into HLSL, specifically optimized for Unreal Engine 5 workflows.

## Prerequisites

Before beginning the installation, ensure your environment meets the following technical requirements:

| Requirement | Minimum Version | Note |
| :--- | :--- | :--- |
| **CMake** | 3.10+ | Required for project configuration and `ExternalProject` management. |
| **C++ Compiler** | C++17 Support | Required for `main.cpp` and vendor dependencies. |
| **Git** | Latest | Required for cloning and submodule synchronization. |

**Sources:**
- [CMakeLists.txt:1-1]()
- [CMakeLists.txt:5-6]()
- [README.md:9-9]()

## 1. Cloning the Repository

The project relies on three critical vendor submodules. You must clone the repository recursively to ensure these dependencies are populated.

```bash
git clone --recursive https://github.com/YYadorigi/HLSL-Decompiler.git
cd HLSL-Decompiler
```

If you have already cloned the repository without submodules, you can initialize them manually:
```bash
git submodule update --init --recursive
```

The `CMakeLists.txt` file also contains an automated safety check that attempts to update submodules during the configuration phase using `execute_process`.

**Sources:**
- [CMakeLists.txt:13-22]()

## 2. Building the Project

The build process uses CMake's `ExternalProject` module to isolate the compilation of vendor dependencies, preventing header or library conflicts between `DirectXShaderCompiler`, `dxil-spirv`, and `SPIRV-Cross`.

### Build Commands
Run the following commands from the root directory:

```bash
# 1. Configure the project
cmake -B build -S .

# 2. Build in Release mode
cmake --build build --config Release
```

### Build Pipeline Logic
The following diagram illustrates how `CMakeLists.txt` orchestrates the build and how the entities in the code relate to the filesystem output.

**Title: Build Orchestration and Binary Aggregation**
```mermaid
graph TD
    subgraph "Natural Language: Build Steps"
        A["1. Fetch Submodules"] --> B["2. Compile Vendors"]
        B --> C["3. Compile HLSLDecompiler"]
        C --> D["4. Aggregate Binaries"]
    end

    subgraph "Code Entity Space: CMakeLists.txt"
        direction TB
        sub_update["find_package(Git)"] -- "execute_process" --> git_cmd["git submodule update"]
        
        ext_dxil["ExternalProject_Add(dxil_spirv_external)"]
        ext_cross["ExternalProject_Add(spirv_cross_external)"]
        ext_dxc["ExternalProject_Add(dxcompiler_external)"]
        
        main_exe["add_executable(HLSLDecompiler main.cpp)"]
        
        post_build["add_custom_command(POST_BUILD)"]
    end

    subgraph "Filesystem: Release Directory"
        output_exe["HLSLDecompiler.exe"]
        output_bat["HLSLDecompiler.bat"]
        vendor_bins["dxil-spirv.exe, spirv-cross.exe, dxbc2dxil.exe"]
        vendor_dlls["dxcompiler.dll, dxilconv.dll, dxil-spirv-c-shared.dll"]
    end

    git_cmd -.-> ext_dxil
    ext_dxil & ext_cross & ext_dxc -.-> main_exe
    main_exe -.-> post_build
    post_build --> output_exe
    post_build --> output_bat
    post_build --> vendor_bins
    post_build --> vendor_dlls
```

**Sources:**
- [CMakeLists.txt:10-11]()
- [CMakeLists.txt:26-64]()
- [CMakeLists.txt:67-67]()
- [CMakeLists.txt:78-99]()

## 3. Verifying the Output

Upon successful completion of the build, all necessary components are aggregated into the `build/Release` directory. The project is designed to be "portable" within this folder; the main executable expects its dependencies to be in the same relative path.

### Expected Binary Manifest
The `POST_BUILD` command in `CMakeLists.txt` ensures the following files are present:

| File | Source Component | Role |
| :--- | :--- | :--- |
| `HLSLDecompiler.exe` | Main Project | Orchestrator for the translation pipeline. |
| `HLSLDecompiler.bat` | Generated Script | Wrapper for RenderDoc stdout redirection. |
| `dxbc2dxil.exe` | DirectXShaderCompiler | Converts DXBC (SM 5.x) to DXIL. |
| `dxil-spirv.exe` | dxil-spirv | Converts DXIL to SPIR-V. |
| `spirv-cross.exe` | SPIRV-Cross | Converts SPIR-V to HLSL. |
| `dxcompiler.dll` | DirectXShaderCompiler | Required by `dxbc2dxil.exe`. |
| `dxilconv.dll` | DirectXShaderCompiler | Required by `dxbc2dxil.exe`. |
| `dxil-spirv-c-shared.dll`| dxil-spirv | Required by `dxil-spirv.exe`. |

**Sources:**
- [CMakeLists.txt:70-75]()
- [CMakeLists.txt:78-99]()
- [CMakeLists.txt:117-125]()

### Data Flow Verification
The decompiler operates by chaining these binaries. The following diagram maps the logical flow of data through the generated entities.

**Title: Decompilation Data Flow through Binaries**
```mermaid
graph LR
    subgraph "Input Formats"
        DXBC[".dxbc"]
        DXIL[".dxil"]
        SPV[".spv"]
    end

    subgraph "Execution Pipeline (HLSLDecompiler.exe)"
        direction TB
        proc1["dxbc2dxil.exe"]
        proc2["dxil-spirv.exe"]
        proc3["spirv-cross.exe"]
    end

    subgraph "Output"
        HLSL[".hlsl"]
    end

    DXBC --> proc1
    proc1 --> proc2
    DXIL --> proc2
    proc2 --> proc3
    SPV --> proc3
    proc3 --> HLSL
    
    subgraph "RenderDoc Integration"
        BAT["HLSLDecompiler.bat"]
        STDOUT["Stdout (RenderDoc UI)"]
    end

    HLSL --> BAT
    BAT --> STDOUT
```

**Sources:**
- [CMakeLists.txt:102-115]()
- [README.md:20-49]()

## Troubleshooting the Build

1.  **Submodule Errors**: If `ExternalProject_Add` fails, ensure you have an active internet connection and Git is in your system PATH. The build attempts to run `git submodule update` automatically.
2.  **Missing DLLs**: If `HLSLDecompiler.exe` fails to run, verify that `dxcompiler.dll` and `dxil-spirv-c-shared.dll` were correctly copied to the `Release` folder by the `copy_if_different` commands.
3.  **Compiler Version**: Ensure your compiler supports C++17 (e.g., Visual Studio 2017 15.8+, GCC 7+, or Clang 5+).

**Sources:**
- [CMakeLists.txt:14-22]()
- [CMakeLists.txt:78-97]()

---

# Page: RenderDoc Plugin Integration

# RenderDoc Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)

</details>



This page provides a detailed technical guide for integrating the HLSL Decompiler into RenderDoc as a **Custom Tool**. This integration allows developers to view decompiled HLSL source code directly within the RenderDoc shader viewer for DXBC, DXIL, and SPIR-V formats.

## Overview

RenderDoc's Custom Tool interface expects an external executable to process a shader binary and return the resulting source code via `stdout`. Since the `HLSLDecompiler.exe` writes its output to a physical `.hlsl` file on disk, a bridge is required. The system uses `HLSLDecompiler.bat` to orchestrate the execution and pipe the file contents back to RenderDoc.

### Data Flow Architecture

The following diagram illustrates how RenderDoc interacts with the decompiler components:

**RenderDoc to HLSLDecompiler Data Flow**

```mermaid
graph TD
    subgraph "RenderDoc Environment"
        RD["RenderDoc UI"]
        CT["Custom Tool Settings"]
    end

    subgraph "Decompiler Bridge"
        BAT["HLSLDecompiler.bat"]
        EXE["HLSLDecompiler.exe"]
    end

    subgraph "Translation Pipeline"
        DXBC["dxbc2dxil.exe"]
        DXIL["dxil-spirv.exe"]
        SPV["spirv-cross.exe"]
    end

    RD -->|Invoke| BAT
    BAT -->|1. Execute| EXE
    EXE -->|2. Chain Tools| DXBC
    EXE -->|3. Chain Tools| DXIL
    EXE -->|4. Chain Tools| SPV
    SPV -->|5. Write File| HLSL[".hlsl File"]
    HLSL -->|6. Type/Stdout| BAT
    BAT -->|7. Return String| RD
```

**Sources:** [CMakeLists.txt:102-113](), [README.md:18-49]()

## The Bridge Script: HLSLDecompiler.bat

The `HLSLDecompiler.bat` script is generated during the post-build step of the CMake process. It solves the discrepancy between the decompiler's file-based output and RenderDoc's expectation of a standard output stream.

### Implementation Details

The script performs two primary actions:
1.  **Execution**: It calls `HLSLDecompiler.exe`, passing the input file and the format flag provided by RenderDoc [CMakeLists.txt:107]().
2.  **Redirection**: It uses the Windows `type` command to read the generated `.hlsl` file and output its contents to `stdout` [CMakeLists.txt:110]().

The script content is defined in the `BATCH_SCRIPT_CONTENT` variable within the build system:

```batch
@echo off
setlocal enabledelayedexpansion

: Decompile DXBC/DXIL/SPIR-V to HLSL
"%~dp0HLSLDecompiler.exe" %* 

: Redirect to stdout
for %%f in ("%1") do type "%%~dpnf.hlsl"

endlocal
```

**Sources:** [CMakeLists.txt:102-113](), [CMakeLists.txt:117-125]()

## RenderDoc Configuration Settings

To enable the decompiler, you must add three separate entries in RenderDoc under **Settings > Tools**. Each entry corresponds to a specific shader binary format.

### 1. DXBC (DirectX 11 / Shader Model 5.x)
This configuration handles legacy DirectX bytecode.

| Field | Value |
| :--- | :--- |
| **Name** | `DXBC Decompiler` |
| **Tool Type** | `Custom Tool` |
| **Executable** | Absolute path to `HLSLDecompiler.bat` |
| **Command Line** | `{input_file} -dxbc` |
| **Input/Output** | `DXBC` / `HLSL` |

### 2. DXIL (DirectX 12 / Shader Model 6.x)
This configuration handles modern DirectX Intermediate Language.

| Field | Value |
| :--- | :--- |
| **Name** | `DXIL Decompiler` |
| **Tool Type** | `Custom Tool` |
| **Executable** | Absolute path to `HLSLDecompiler.bat` |
| **Command Line** | `{input_file} -dxil` |
| **Input/Output** | `DXIL` / `HLSL` |

### 3. SPIR-V (Vulkan / OpenGL)
This configuration handles Standard Portable Intermediate Representation.

| Field | Value |
| :--- | :--- |
| **Name** | `SPIR-V Decompiler` |
| **Tool Type** | `Custom Tool` |
| **Executable** | Absolute path to `HLSLDecompiler.bat` |
| **Command Line** | `{input_file} -spirv` |
| **Input/Output** | `SPIR-V` / `HLSL` |

**Sources:** [README.md:20-49]()

## Deployment and Dependencies

For the integration to function, the `HLSLDecompiler.bat` must reside in the same directory as the compiled binaries and their associated DLLs. The build system ensures this by copying all required assets to the output directory.

**Code Entity to Binary Mapping**

```mermaid
graph LR
    subgraph "Output Directory (Release)"
        BAT["HLSLDecompiler.bat"]
        EXE["HLSLDecompiler.exe"]
        
        subgraph "Submodule Binaries"
            D2D["dxbc2dxil.exe"]
            DXS["dxil-spirv.exe"]
            SVC["spirv-cross.exe"]
        end
        
        subgraph "Required Libraries"
            DXC_DLL["dxcompiler.dll"]
            DXV_DLL["dxilconv.dll"]
            DXS_DLL["dxil-spirv-c-shared.dll"]
        end
    end

    BAT -.-> EXE
    EXE -.-> D2D
    EXE -.-> DXS
    EXE -.-> SVC
    D2D -.-> DXC_DLL
    D2D -.-> DXV_DLL
    DXS -.-> DXS_DLL
```

### Binary Locations
The following paths are defined in the build system to ensure correct aggregation:
*   **DXIL-SPIRV**: `vendor/dxil-spirv/Release/dxil-spirv.exe` [CMakeLists.txt:70]()
*   **SPIRV-Cross**: `vendor/SPIRV-Cross/Release/spirv-cross.exe` [CMakeLists.txt:72]()
*   **DXBC2DXIL**: `vendor/DirectXShaderCompiler/Release/bin/dxbc2dxil.exe` [CMakeLists.txt:73]()

**Sources:** [CMakeLists.txt:70-75](), [CMakeLists.txt:78-99]()

---

# Page: Architecture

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

# Page: Translation Pipeline

# Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.cpp](main.cpp)

</details>



The translation pipeline is the core logic of the HLSL Decompiler, responsible for orchestrating external vendor tools to transform binary shader formats back into human-readable HLSL. The pipeline is implemented within `main.cpp`, which acts as a controller that manages temporary files, validates dependencies, and executes sub-processes based on the input shader type.

## Pipeline Orchestration Overview

The application supports three distinct entry points depending on the source format: DXBC (DirectX 11), DXIL (DirectX 12), and SPIR-V (Vulkan). The orchestrator determines the necessary sequence of transformations by parsing the command-line arguments and verifying the existence of the required vendor binaries in the application's directory.

### Code-to-System Mapping: Orchestrator Logic
The following diagram maps the logical pipeline stages to the specific code entities and external executables involved in the process.

**Translation Pipeline Entity Map**
```mermaid
graph TD
    subgraph "main.cpp [main]"
        A["CLI Argument Parsing"] --> B["Tool Validation"]
        B --> C{"Mode Switch"}
        C -- "-dxbc" --> D["DXBC Pipeline"]
        C -- "-dxil" --> E["DXIL Pipeline"]
        C -- "-spirv" --> F["SPIR-V Pipeline"]
    end

    subgraph "External Tool Invocations (std::system)"
        D --> D1["dxbc2dxil.exe"]
        D1 --> D2["dxil-spirv.exe"]
        D2 --> D3["spirv-cross.exe"]
        
        E --> E1["dxil-spirv.exe"]
        E1 --> E2["spirv-cross.exe"]
        
        F --> F1["spirv-cross.exe"]
    end

    subgraph "File Artifacts"
        D1 -.-> T1[".dxil (temp)"]
        D2 -.-> T2[".spv (temp)"]
        E1 -.-> T3[".spv (temp)"]
        D3 -.-> O1[".hlsl (output)"]
        E2 -.-> O2[".hlsl (output)"]
        F1 -.-> O3[".hlsl (output)"]
    end
```
**Sources:** [main.cpp:9-41](), [main.cpp:62-138]()

## Pipeline Stages

### 1. DXBC to HLSL (Three-Stage)
This pipeline is designed for legacy DirectX 11 shaders. Because no direct DXBC-to-HLSL decompiler is used, the code performs a multi-hop translation.

*   **Step 1 (DXBC → DXIL):** Invokes `dxbc2dxil.exe` with the `-emit-bc` flag to convert the legacy bitcode into LLVM-based DXIL [main.cpp:71-73]().
*   **Step 2 (DXIL → SPIR-V):** Invokes `dxil-spirv.exe` using the `--raw-llvm` flag [main.cpp:81-83](). This flag is critical when processing DXIL generated from the `dxbc2dxil` converter.
*   **Step 3 (SPIR-V → HLSL):** Invokes `spirv-cross.exe` with `--shader-model 50` to target the appropriate HLSL version for DX11-era shaders [main.cpp:92-94]().

### 2. DXIL to HLSL (Two-Stage)
Targeting modern DirectX 12 shaders, this pipeline skips the initial conversion step.

*   **Step 1 (DXIL → SPIR-V):** Invokes `dxil-spirv.exe` to generate a SPIR-V intermediate representation [main.cpp:109-110]().
*   **Step 2 (SPIR-V → HLSL):** Invokes `spirv-cross.exe` with `--shader-model 60`, reflecting the capabilities of DXIL-based shaders [main.cpp:118-120]().

### 3. SPIR-V to HLSL (Single-Stage)
Used for Vulkan shaders or shaders already converted to SPIR-V.

*   **Step 1:** Directly invokes `spirv-cross.exe` with the `--hlsl` and `--shader-model 60` flags [main.cpp:130-132]().

**Sources:** [main.cpp:62-102](), [main.cpp:103-127](), [main.cpp:128-138]()

## Execution Environment & Tool Invocation

The decompiler relies on `std::system` to call external binaries. To ensure cross-tool compatibility and path resolution on Windows, the application performs specific environment setup:

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Working Directory** | Changes the current path to the executable's directory (`exePath`) to ensure vendor DLLs are found. | [main.cpp:55]() |
| **Shell Invocation** | Uses `cmd /c` with nested quotes to handle spaces in file paths safely. | [main.cpp:71](), [main.cpp:81](), [main.cpp:92]() |
| **Path Handling** | Uses `std::filesystem::absolute` for all input/output paths to avoid relative path resolution errors after `chdir`. | [main.cpp:43-47]() |

**Sources:** [main.cpp:22-25](), [main.cpp:54-56](), [main.cpp:71-74]()

## Error Handling and Cleanup

The pipeline implements a "fail-fast" strategy with mandatory cleanup of intermediate artifacts.

### Temporary File Management
Intermediate files (`.dxil` and `.spv`) are generated using the input filename as a base [main.cpp:64-68](). These files are strictly internal to the translation process.
*   **Success Path:** Files are removed immediately after the final `spirv-cross` invocation [main.cpp:100-101](), [main.cpp:126]().
*   **Failure Path:** If a middle stage fails (e.g., `dxil-spirv` fails during a DXBC conversion), the code catches the non-zero exit code, deletes any existing temporary files, and exits with an error message [main.cpp:85-89]().

### Process Exit Codes
The orchestrator monitors the `int result` returned by `std::system`. If any tool in the chain returns a non-zero value, the orchestrator terminates the sequence and propagates the error to `stderr` [main.cpp:75-78](), [main.cpp:140-143]().

**Sources:** [main.cpp:58-60](), [main.cpp:75-78](), [main.cpp:85-89](), [main.cpp:100-101](), [main.cpp:140-147]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



The HLSL Decompiler build system is designed to orchestrate the compilation of multiple complex vendor dependencies and aggregate them into a unified deployment directory. It leverages CMake's `ExternalProject` module to isolate the build environments of three distinct third-party projects, ensuring that their internal configurations do not conflict with the main orchestrator or each other.

## Submodule Initialization

The build process begins by ensuring all required vendor source code is present. The system uses a `find_package(Git REQUIRED)` call followed by an automated submodule update command.

### Automated Dependency Fetching
The `CMakeLists.txt` executes a process to synchronize the Git submodules defined in `.gitmodules`. This step is critical because the project relies on specific external repositories:
*   `vendor/dxil-spirv` [ .gitmodules:1-3 ]()
*   `vendor/SPIRV-Cross` [ .gitmodules:4-6 ]()
*   `vendor/DirectXShaderCompiler` [ .gitmodules:7-9 ]()

The command `git submodule update --init --recursive` is invoked within the `CMAKE_SOURCE_DIR` to ensure that even nested dependencies within the vendor directories are correctly populated [ CMakeLists.txt:15-19 ]().

**Sources:** [ CMakeLists.txt:13-22 ](), [ .gitmodules:1-10 ]()

## ExternalProject Integration

To manage the complexity of building three different large-scale projects (including the LLVM-based DirectXShaderCompiler), the system uses `ExternalProject_Add`. This allows each dependency to be configured and built as an isolated sub-project during the build phase of the main `HLSLDecompiler` target.

### Build Configuration Table

| Dependency | ExternalProject Target | Built Binaries | Key Configuration Flags |
| :--- | :--- | :--- | :--- |
| **dxil-spirv** | `dxil_spirv_external` | `dxil-spirv.exe`, `dxil-spirv-c-shared.dll` | `-DCMAKE_BUILD_TYPE=Release` |
| **SPIRV-Cross** | `spirv_cross_external` | `spirv-cross.exe` | `-DCMAKE_BUILD_TYPE=Release` |
| **DirectXShaderCompiler** | `dxcompiler_external` | `dxbc2dxil.exe`, `dxcompiler.dll`, `dxilconv.dll` | `-DLLVM_TARGETS_TO_BUILD=None`, `-C PredefinedParams.cmake` |

### Isolated Build Flow
The diagram below illustrates how `ExternalProject_Add` separates the configuration and build steps for each vendor dependency.

**ExternalProject Dependency Flow**
```mermaid
graph TD
    subgraph "Main Project: HLSLDecompiler"
        M["CMakeLists.txt"]
    end

    subgraph "ExternalProject: dxil_spirv_external"
        D1["SOURCE_DIR: vendor/dxil-spirv"]
        D2["BINARY_DIR: vendor/dxil-spirv"]
        D3["BUILD_COMMAND: --target dxil-spirv"]
    end

    subgraph "ExternalProject: spirv_cross_external"
        S1["SOURCE_DIR: vendor/SPIRV-Cross"]
        S2["BINARY_DIR: vendor/SPIRV-Cross"]
        S3["BUILD_COMMAND: --target spirv-cross"]
    end

    subgraph "ExternalProject: dxcompiler_external"
        X1["SOURCE_DIR: vendor/DirectXShaderCompiler"]
        X2["BINARY_DIR: vendor/DirectXShaderCompiler"]
        X3["BUILD_COMMAND: --target dxbc2dxil"]
    end

    M -->|"Configures"| D1
    M -->|"Configures"| S1
    M -->|"Configures"| X1
    D1 --> D2 --> D3
    S1 --> S2 --> S3
    X1 --> X2 --> X3
```

### Optimization of DirectXShaderCompiler
Because `DirectXShaderCompiler` (DXC) is a massive project based on LLVM, specific flags are used to minimize build time:
*   `LLVM_TARGETS_TO_BUILD=None`: Disables standard LLVM backends (x86, ARM, etc.) as they are not needed for shader translation [ CMakeLists.txt:57 ]().
*   `LLVM_INCLUDE_TESTS=OFF`: Skips building the extensive LLVM test suite [ CMakeLists.txt:58 ]().
*   `PredefinedParams.cmake`: Uses a vendor-provided cache file to pre-set optimal build parameters [ CMakeLists.txt:61 ]().

**Sources:** [ CMakeLists.txt:24-64 ]()

## Binary Aggregation (POST_BUILD)

After the `HLSLDecompiler` executable and all external projects are built, the system performs a `POST_BUILD` aggregation step. This ensures that all required `.exe` and `.dll` files are co-located in the same output directory, allowing `main.cpp` to invoke them via relative paths.

### Asset Mapping to Output Directory
The system defines paths to the binaries produced by the sub-projects [ CMakeLists.txt:70-75 ]() and uses `cmake -E copy_if_different` to move them into the final `$<TARGET_FILE_DIR:HLSLDecompiler>` [ CMakeLists.txt:78-99 ]().

**Binary Distribution Map**
```mermaid
graph LR
    subgraph "Build Artifacts"
        A["HLSLDecompiler.exe"]
        B["dxil-spirv.exe"]
        C["dxil-spirv-c-shared.dll"]
        D["spirv-cross.exe"]
        E["dxbc2dxil.exe"]
        F["dxcompiler.dll"]
        G["dxilconv.dll"]
    end

    subgraph "Output Directory (Release/)"
        Dest["Final Deployment Package"]
    end

    A --> Dest
    B --> Dest
    C --> Dest
    D --> Dest
    E --> Dest
    F --> Dest
    G --> Dest

    style Dest stroke-width:4px
```

**Sources:** [ CMakeLists.txt:67-99 ]()

## RenderDoc Bridge Generation

RenderDoc's custom decompiler integration expects the decompiled source code to be returned via `stdout`. Since the underlying translation pipeline is file-based (generating `.hlsl` files on disk), the build system generates a helper batch script: `HLSLDecompiler.bat`.

### Batch Script Logic
The script performs two primary functions:
1.  **Invocation**: Calls `HLSLDecompiler.exe` with all passed arguments [ CMakeLists.txt:107 ]().
2.  **Redirection**: Uses the `type` command to read the generated `.hlsl` file and output its contents to `stdout`, satisfying RenderDoc's requirement [ CMakeLists.txt:110 ]().

The script is generated using the `file(WRITE ...)` command and then moved to the output directory using another `POST_BUILD` custom command [ CMakeLists.txt:115-125 ]().

**Sources:** [ CMakeLists.txt:101-126 ]()

---

# Page: Vendor Dependencies

# Vendor Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



The HLSL Decompiler functions as an orchestrator that chains together several industry-standard shader translation tools. These tools are managed as Git submodules within the `vendor/` directory and are integrated into the project using CMake's `ExternalProject_Add` module. This architecture ensures that the decompiler can leverage specialized logic for each stage of the DXBC → DXIL → SPIR-V → HLSL pipeline.

### Dependency Management
Submodules are automatically initialized and updated during the CMake configuration phase using `git submodule update --init --recursive` [[CMakeLists.txt:15-22](), [.gitmodules:1-10]()]. The build system isolates these dependencies to avoid header or symbol conflicts with the main project [[CMakeLists.txt:10-11]().

### Translation Pipeline Architecture

The following diagram illustrates how the three vendor dependencies are orchestrated by `HLSLDecompiler.exe` to handle different input formats.

**Vendor Tool Chain Map**
```mermaid
graph TD
    subgraph "Input Formats"
        DXBC["DXBC (.dxbc)"]
        DXIL_IN["DXIL (.dxil)"]
        SPV_IN["SPIR-V (.spv)"]
    end

    subgraph "Vendor Dependencies"
        DXC["DirectXShaderCompiler (dxbc2dxil)"]
        DXIL_SPV["dxil-spirv"]
        SPV_CROSS["SPIRV-Cross"]
    end

    DXBC -->|Stage 1| DXC
    DXC -->|".dxil"| DXIL_SPV
    
    DXIL_IN -->|Stage 1| DXIL_SPV
    
    DXIL_SPV -->|".spv"| SPV_CROSS
    SPV_IN -->|Stage 1| SPV_CROSS
    
    SPV_CROSS -->|Output| HLSL["HLSL (.hlsl)"]

    style DXC stroke-dasharray: 5 5
    style DXIL_SPV stroke-dasharray: 5 5
    style SPV_CROSS stroke-dasharray: 5 5
```
**Sources:** [[CMakeLists.txt:25-64](), [CMakeLists.txt:70-75]()]

---

### 3.1 DirectXShaderCompiler (dxbc2dxil)
The `vendor/DirectXShaderCompiler` submodule provides the entry point for legacy DirectX 11 shaders. Its primary role is to convert DXBC (DirectX Bytecode) into DXIL (DirectX Intermediate Language).

*   **Key Targets:** `dxbc2dxil`, `dxcompiler`, and `dxilconv` [[CMakeLists.txt:62]().
*   **Role:** Acts as the first stage in the DXBC pipeline.
*   **Runtime Requirements:** Requires `dxcompiler.dll` and `dxilconv.dll` to be present in the executable directory [[CMakeLists.txt:93-97]().

For details on build optimization and DLL requirements, see **[DirectXShaderCompiler (dxbc2dxil)](#3.1)**.

---

### 3.2 dxil-spirv
The `vendor/dxil-spirv` submodule (by Hans-Kristian Arntzen) bridges the gap between the Microsoft shader ecosystem and the Khronos ecosystem. It translates DXIL into SPIR-V.

*   **Key Targets:** `dxil-spirv` (CLI) and `dxil-spirv-c-shared` (Library) [[CMakeLists.txt:33]().
*   **Role:** Essential for both DXBC-originating shaders (after they become DXIL) and native DXIL shaders.
*   **Runtime Requirements:** Requires `dxil-spirv-c-shared.dll` [[CMakeLists.txt:84-85]().

For details on the `--raw-llvm` flag and library configuration, see **[dxil-spirv](#3.2)**.

---

### 3.3 SPIRV-Cross
The `vendor/SPIRV-Cross` submodule (by Khronos Group) is the final stage of every translation path. It performs the high-level reconstruction of HLSL source code from SPIR-V bytecode.

*   **Key Targets:** `spirv-cross` [[CMakeLists.txt:45]().
*   **Role:** The final decompiler that produces human-readable HLSL.
*   **Versatility:** This is the only dependency utilized in all three pipeline modes (DXBC, DXIL, and SPIR-V) [[CMakeLists.txt:87-88]().

For details on shader model versioning and HLSL code generation flags, see **[SPIRV-Cross](#3.3)**.

---

### Summary of Binaries
After the build process, the following vendor binaries are aggregated into the `Release` directory alongside `HLSLDecompiler.exe`:

| Submodule | Binary / Artifact | Purpose |
| :--- | :--- | :--- |
| **DirectXShaderCompiler** | `dxbc2dxil.exe`, `dxcompiler.dll`, `dxilconv.dll` | DXBC to DXIL conversion [[CMakeLists.txt:73-75]()] |
| **dxil-spirv** | `dxil-spirv.exe`, `dxil-spirv-c-shared.dll` | DXIL to SPIR-V conversion [[CMakeLists.txt:70-71]()] |
| **SPIRV-Cross** | `spirv-cross.exe` | SPIR-V to HLSL reconstruction [[CMakeLists.txt:72]()] |

**Sources:** [[CMakeLists.txt:78-99](), [.gitmodules:1-10]()]

---

# Page: DirectXShaderCompiler (dxbc2dxil)

# DirectXShaderCompiler (dxbc2dxil)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page provides a technical deep-dive into the `vendor/DirectXShaderCompiler` submodule, its integration into the HLSL Decompiler build system, and its critical role as the bridge between legacy DXBC (DirectX Bytecode) and modern DXIL (DirectX Intermediate Language).

## Purpose and Role

The `DirectXShaderCompiler` (DXC) submodule is used primarily for its `dxbc2dxil` utility. In the decompiler pipeline, this tool acts as the entry point for legacy shaders. Because modern decompilation tools like `dxil-spirv` and `SPIRV-Cross` operate on DXIL or SPIR-V, legacy DXBC must first be lifted to DXIL before it can be processed further.

### Data Flow: DXBC Pipeline
The following diagram illustrates how the entities built from this submodule interact within the broader system when processing a DXBC input.

**Title: DXBC to DXIL Conversion Flow**
```mermaid
graph TD
    subgraph "DirectXShaderCompiler Submodule"
        DXBC2DXIL_EXE["dxbc2dxil.exe"]
        DXCOMPILER_DLL["dxcompiler.dll"]
        DXILCONV_DLL["dxilconv.dll"]
    end

    INPUT_FILE[".dxbc Shader Binary"] --> DXBC2DXIL_EXE
    DXBC2DXIL_EXE -->|loads| DXCOMPILER_DLL
    DXBC2DXIL_EXE -->|loads| DXILCONV_DLL
    
    DXBC2DXIL_EXE -->|converts| OUTPUT_FILE[".dxil Intermediate Binary"]

    style DXBC2DXIL_EXE stroke-width:2px
```
**Sources:** [CMakeLists.txt:73-75](), [CMakeLists.txt:90-97]()

## Build Configuration

The DirectXShaderCompiler is a massive project based on LLVM. To maintain a reasonable build time for the HLSL Decompiler project, specific CMake flags and cache files are used to strip away unnecessary components (like the full LLVM backend and testing suites).

### Optimization Flags
The `ExternalProject_Add` configuration for `dxcompiler_external` uses the following parameters to minimize the build footprint:

| Flag | Purpose |
| :--- | :--- |
| `-DLLVM_TARGETS_TO_BUILD=None` | Disables all LLVM hardware backends (X86, ARM, etc.), as only the IR conversion is needed. |
| `-DLLVM_INCLUDE_TESTS=OFF` | Disables the extensive LLVM test suite. |
| `-DHLSL_INCLUDE_TESTS=OFF` | Disables DXC-specific HLSL tests. |
| `-DSPIRV_BUILD_TESTS=OFF` | Disables SPIR-V backend tests within DXC. |
| `-C .../PredefinedParams.cmake` | Loads a predefined cache file from the vendor directory to set optimal defaults. |

**Sources:** [CMakeLists.txt:50-61]()

### Targeted Build Entities
Rather than building the entire DXC suite, the build system explicitly targets three specific entities required for the decompiler's operation:

1.  **`dxbc2dxil`**: The command-line executable that performs the conversion.
2.  **`dxcompiler`**: The core library providing the compiler infrastructure.
3.  **`dxilconv`**: The conversion library specifically responsible for the DXBC-to-DXIL lifting logic.

**Sources:** [CMakeLists.txt:62]()

## Implementation and Deployment

The HLSL Decompiler orchestrates the build and ensures that the necessary binaries are co-located for runtime execution.

### Build Orchestration
The main `CMakeLists.txt` defines the dependency and ensures the submodule is initialized via Git before attempting the build.

**Title: DXC Build and Asset Migration**
```mermaid
graph LR
    subgraph "ExternalProject: dxcompiler_external"
        SOURCE["vendor/DirectXShaderCompiler"]
        BUILD["Build: Release Target"]
    end

    subgraph "Main Project: HLSLDecompiler"
        EXE["HLSLDecompiler.exe"]
        POST_BUILD["POST_BUILD Step"]
    end

    SOURCE -->|cmake --build| BUILD
    BUILD -->|bin/dxbc2dxil.exe| POST_BUILD
    BUILD -->|bin/dxcompiler.dll| POST_BUILD
    BUILD -->|bin/dxilconv.dll| POST_BUILD
    
    POST_BUILD -->|copy_if_different| OUTPUT_DIR["Release/"]
    EXE -->|output to| OUTPUT_DIR
```
**Sources:** [CMakeLists.txt:13-22](), [CMakeLists.txt:50-64](), [CMakeLists.txt:78-99]()

### Required Runtime Binaries
For the decompiler to successfully process DXBC files, the following files must exist in the same directory as `HLSLDecompiler.exe`:

*   `dxbc2dxil.exe`: Invoked via `std::system` by the main application.
*   `dxcompiler.dll`: Required dependency for the converter.
*   `dxilconv.dll`: Required dependency for the converter.

The build system automates this via `add_custom_command` using the `copy_if_different` directive to ensure the environment is correctly staged without redundant file operations.

**Sources:** [CMakeLists.txt:73-75](), [CMakeLists.txt:90-97]()

---

# Page: dxil-spirv

# dxil-spirv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



The `dxil-spirv` component is a critical intermediary in the HLSL Decompiler pipeline. It serves as the translator between Microsoft's DirectX Intermediate Language (DXIL) and the Khronos Group's SPIR-V format. This allows shaders originating from modern DirectX environments (or converted from DXBC) to be processed by SPIR-V-based decompilation tools like SPIRV-Cross.

### Role in the Translation Pipeline

In the HLSL Decompiler architecture, `dxil-spirv` is invoked by `main.cpp` as the second stage for DXBC inputs and the first stage for DXIL inputs. It consumes a `.dxil` file and produces a `.spv` file.

| Input Format | Primary Tool | Output Format |
| :--- | :--- | :--- |
| DXIL (Standard) | `dxil-spirv.exe <input>.dxil <output>.spv` | SPIR-V |
| DXIL (from DXBC) | `dxil-spirv.exe --raw-llvm <input>.dxil <output>.spv` | SPIR-V |

The `--raw-llvm` flag is specifically utilized when processing DXIL generated by the `dxbc2dxil` tool. This flag instructs the translator to handle the LLVM bitcode representation produced during the DXBC-to-DXIL conversion process, which may differ from standard DXIL emitted by modern compilers.

**Sources:**
- [.gitmodules:1-3]() (Submodule definition)
- [CMakeLists.txt:26-35]() (Build configuration for dxil-spirv)
- [CMakeLists.txt:70-71]() (Executable and DLL path definitions)

### System Architecture and Data Flow

The following diagram illustrates how the `HLSLDecompiler` orchestrator interacts with the `dxil-spirv` binaries and the surrounding file system during a translation task.

**Diagram: dxil-spirv Integration Flow**
```mermaid
graph TD
    subgraph "Orchestrator (main.cpp)"
        A["main()"] -- "std::system()" --> B["dxil-spirv.exe"]
    end

    subgraph "dxil-spirv Submodule"
        B -- "links to" --> C["dxil-spirv-c-shared.dll"]
        B -- "processes" --> D["DXIL Input (.dxil)"]
        D -- "translation logic" --> E["SPIR-V Output (.spv)"]
    end

    subgraph "File System"
        F["<working_dir>/input.dxil"] --> D
        E --> G["<working_dir>/input.spv"]
    end
```
**Sources:**
- [CMakeLists.txt:33]() (Targets built: dxil-spirv and dxil-spirv-c-shared)
- [CMakeLists.txt:81-85]() (POST_BUILD copy operations for deployment)

### Build and Deployment

The project treats `dxil-spirv` as an external project managed via CMake's `ExternalProject_Add`. This ensures that the submodule is built with its own configuration while remaining isolated from the main project's compiler settings.

#### Built Targets
The build system targets two specific outputs from the `vendor/dxil-spirv` directory:
1.  **`dxil-spirv`**: The command-line interface (CLI) executable used for the translation.
2.  **`dxil-spirv-c-shared`**: The shared library (DLL) containing the core translation logic, which the CLI depends on at runtime.

#### Deployment Requirements
For the decompiler to function, the following files must be co-located in the same directory as `HLSLDecompiler.exe`:
- `dxil-spirv.exe`
- `dxil-spirv-c-shared.dll`

The build system automates this via `POST_BUILD` commands that copy these files from the submodule's build directory to the main output folder.

**Diagram: Build System Entity Mapping**
```mermaid
graph LR
    subgraph "CMake Entity Space"
        E["ExternalProject_Add(dxil_spirv_external)"]
        P1["DXIL_SPIRV_EXE_PATH"]
        P2["DXIL_SPIRV_C_SHARED_DLL_PATH"]
        C["add_custom_command(POST_BUILD)"]
    end

    subgraph "Code/Binary Entity Space"
        V["vendor/dxil-spirv"]
        B1["dxil-spirv.exe"]
        B2["dxil-spirv-c-shared.dll"]
    end

    E -- "references" --> V
    P1 -- "points to" --> B1
    P2 -- "points to" --> B2
    C -- "copies" --> B1
    C -- "copies" --> B2
```

**Sources:**
- [CMakeLists.txt:26-35]() (ExternalProject_Add definition)
- [CMakeLists.txt:70-71]() (Path variables)
- [CMakeLists.txt:80-85]() (Copy commands using `copy_if_different`)

### Technical Implementation Details

The `dxil-spirv` translator handles the complex mapping between DXIL's LLVM-based representation and the structured SPIR-V format.

| Feature | Description |
| :--- | :--- |
| **Source Code** | Located in `vendor/dxil-spirv` as a Git submodule. |
| **Upstream** | [HansKristian-Work/dxil-spirv](https://github.com/HansKristian-Work/dxil-spirv). |
| **Build Type** | Forced to `Release` in `CMakeLists.txt` to ensure optimal translation performance. |
| **Target Architecture** | Primarily focused on supporting Vulkan-compatible SPIR-V generation from DX12-style DXIL. |

**Sources:**
- [.gitmodules:3]() (Upstream URL)
- [CMakeLists.txt:32]() (Release build configuration)
- [CMakeLists.txt:33]() (Build command and targets)

---

# Page: SPIRV-Cross

# SPIRV-Cross

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



SPIRV-Cross is a critical vendor dependency located in the `vendor/SPIRV-Cross` submodule. Within the HLSL Decompiler architecture, it serves as the final stage of every translation pipeline, responsible for converting SPIR-V intermediate representation into human-readable HLSL code.

### Role in the Translation Pipeline

SPIRV-Cross is the only tool utilized in all three decompilation paths supported by the project. Regardless of whether the original source was DXBC, DXIL, or native SPIR-V, the orchestrator ensures the data is eventually lowered to SPIR-V so that `spirv-cross.exe` can perform the final high-level language reconstruction.

| Pipeline Source | Intermediate Steps | Final Tool |
| :--- | :--- | :--- |
| **DXBC** | `dxbc2dxil` -> `dxil-spirv` | `spirv-cross` |
| **DXIL** | `dxil-spirv` | `spirv-cross` |
| **SPIR-V** | None (Direct) | `spirv-cross` |

**Sources:**
- [CMakeLists.txt:38-47]() (Definition of the SPIRV-Cross external project)
- [main.cpp:66-70]() (Invocation of SPIRV-Cross in the DXBC pipeline)
- [main.cpp:88-92]() (Invocation of SPIRV-Cross in the DXIL pipeline)
- [main.cpp:103-107]() (Invocation of SPIRV-Cross in the SPIR-V pipeline)

---

### Build Configuration

The project integrates SPIRV-Cross as an external project via CMake. It is pinned to the [KhronosGroup/SPIRV-Cross](https://github.com/KhronosGroup/SPIRV-Cross) repository.

#### Build Parameters
- **Target:** The build system specifically targets the `spirv-cross` CLI tool [CMakeLists.txt:45]().
- **Configuration:** Forced to `Release` mode to ensure optimal decompilation performance [CMakeLists.txt:44-45]().
- **Output:** The resulting `spirv-cross.exe` is captured from the vendor binary directory and relocated to the main project's output folder during the `POST_BUILD` step [CMakeLists.txt:72, 87-88]().

**Sources:**
- [CMakeLists.txt:38-47]()
- [CMakeLists.txt:72]()
- [CMakeLists.txt:87-88]()
- [.gitmodules:4-6]()

---

### Implementation and Data Flow

The `main.cpp` orchestrator invokes `spirv-cross.exe` using `std::system`. The tool is configured with specific flags depending on the origin of the shader to ensure compatibility with DirectX standards.

#### CLI Flag Logic
The decompiler uses two primary flags to control the output:
1.  `--hlsl`: Instructs the tool to emit HLSL code.
2.  `--shader-model`: Sets the target Shader Model (SM).

| Originating Format | Target Shader Model | Reason |
| :--- | :--- | :--- |
| **DXBC** | `50` | DXBC shaders are typically SM 4.0/5.0; SM 5.0 provides the best compatibility for reconstructed HLSL [main.cpp:68](). |
| **DXIL** | `60` | DXIL is the native format for SM 6.0+; this preserves modern hardware features [main.cpp:90](). |
| **SPIR-V** | `60` | Standardized for modern Vulkan-to-DX12 translation paths [main.cpp:105](). |

#### Execution Flow Diagram

The following diagram illustrates how the `main.cpp` orchestrator interacts with the `spirv_cross_external` artifacts.

**Orchestrator to SPIRV-Cross Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN["main.cpp"]
        STDSYS["std::system()"]
        SPV_FILE["temp.spv"]
        HLSL_FILE["output.hlsl"]
    end

    subgraph "Vendor Artifacts"
        EXE["spirv-cross.exe"]
    end

    MAIN -- "Constructs Command" --> STDSYS
    STDSYS -- "Executes with --hlsl" --> EXE
    SPV_FILE -- "Input Buffer" --> EXE
    EXE -- "Decompiled Source" --> HLSL_FILE
    HLSL_FILE -- "Final Output" --> MAIN
```

**Sources:**
- [main.cpp:68]()
- [main.cpp:90]()
- [main.cpp:105]()
- [CMakeLists.txt:72]()

---

### Key Integration Points

The integration relies on the `SPIRV_CROSS_EXE_PATH` defined during the CMake configuration phase. This path points to the `Release` build of the submodule, ensuring that the orchestrator can find the tool regardless of the local environment setup.

**Component Association Map**
```mermaid
graph LR
    subgraph "Logic (main.cpp)"
        DXBC_PATH["DXBC Pipeline"]
        DXIL_PATH["DXIL Pipeline"]
        SPV_PATH["SPIR-V Pipeline"]
    end

    subgraph "Tool (SPIRV-Cross)"
        EXE_BIN["spirv-cross.exe"]
        SM50["--shader-model 50"]
        SM60["--shader-model 60"]
    end

    DXBC_PATH --> EXE_BIN
    DXBC_PATH -.-> SM50
    DXIL_PATH --> EXE_BIN
    DXIL_PATH -.-> SM60
    SPV_PATH --> EXE_BIN
    SPV_PATH -.-> SM60
```

**Sources:**
- [CMakeLists.txt:72]()
- [main.cpp:66-107]()
- [main.cpp:13-25]() (Argument parsing logic)

### Summary of Flags used in HLSLDecompiler
*   `--hlsl`: Mandatory for generating HLSL output.
*   `--shader-model <version>`: 50 for legacy DXBC paths, 60 for modern DXIL/SPIR-V paths.
*   `--output <filename>`: Used to direct the decompiled string into the `.hlsl` file expected by the RenderDoc batch script.

**Sources:**
- [main.cpp:68-69]()
- [main.cpp:90-91]()
- [main.cpp:105-106]()
- [CMakeLists.txt:110]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



This page provides technical definitions for the terminology, tools, and shader formats utilized within the `HLSL-Decompiler` project. It serves as a reference for onboarding engineers to understand the underlying data flow and the specific roles of the vendor dependencies.

## Shader Formats and Domain Jargon

| Term | Definition | Code Context |
| :--- | :--- | :--- |
| **DXBC** | DirectX Bytecode. Used by Shader Model 5.x and lower. The decompiler treats this as the starting point for the three-stage pipeline [main.cpp:62-102](). | `mode == "-dxbc"` |
| **DXIL** | DirectX Intermediate Language. Based on LLVM bitcode, used by Shader Model 6.x. It acts as an intermediate stage for DXBC or a starting point for SM 6.x shaders [main.cpp:103-127](). | `tempDxil` |
| **SPIR-V** | Standard Portable Intermediate Representation. A cross-platform intermediate language for graphics. Used as the final intermediate format before decompiling to HLSL [main.cpp:128-138](). | `tempSpv` |
| **HLSL** | High-Level Shader Language. The target output format of this tool [main.cpp:51-52](). | `outputFile` |
| **Shader Model (SM)** | A versioned set of shader capabilities. The tool targets SM 50 for DXBC-origin shaders and SM 60 for DXIL/SPIR-V-origin shaders [main.cpp:94, 120, 132](). | `--shader-model` |

**Sources:** [main.cpp:62-138](), [README.md:3-3]()

## Core Orchestration Entities

The following diagram maps the high-level conceptual stages to the specific logic blocks and command-line invocations within the orchestrator.

### Logic Flow to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Parsing"]
        B["Tool Validation"]
        C["Pipeline Selection"]
        D["External Invocation"]
        E["Cleanup"]
    end

    subgraph "Code Entity Space (main.cpp)"
        A1["argc/argv check"]
        B1["fs::exists(dxbc2dxil)"]
        C1["if (mode == '-dxbc')"]
        D1["std::system(cmd)"]
        E1["fs::remove(tempDxil)"]

        A --> A1
        B --> B1
        C --> C1
        D --> D1
        E --> E1
    end

    A1 --> B1
    B1 --> C1
    C1 --> D1
    D1 --> E1
```
**Sources:** [main.cpp:11-148]()

## Vendor Tools and Binaries

### `dxbc2dxil.exe`
A tool from the **DirectXShaderCompiler** project used to convert legacy DXBC into DXIL bitcode.
*   **Implementation:** Invoked with the `-emit-bc` flag to ensure the output is LLVM bitcode compatible with subsequent stages [main.cpp:71-73]().
*   **Dependencies:** Requires `dxcompiler.dll` and `dxilconv.dll` to be present in the same directory [CMakeLists.txt:93-97]().

### `dxil-spirv.exe`
A translator that converts DXIL (SM 6.x) into SPIR-V.
*   **Implementation:** For DXBC pipelines, it is called with the `--raw-llvm` flag [main.cpp:81-83]().
*   **Dependencies:** Requires `dxil-spirv-c-shared.dll` [CMakeLists.txt:84-85]().

### `spirv-cross.exe`
The final stage decompiler from the Khronos Group.
*   **Implementation:** Converts SPIR-V into HLSL using the `--hlsl` flag and a specified `--shader-model` [main.cpp:92-94]().

### `HLSLDecompiler.bat`
A wrapper script generated during the build process to facilitate RenderDoc integration.
*   **Purpose:** RenderDoc's "Custom Tool" interface expects decompiled code on `stdout`. Since the underlying tools are file-based, this batch script executes the decompiler and then calls `type` on the output file to stream the content to `stdout` [CMakeLists.txt:102-115]().

### Build and Deployment Mapping
```mermaid
graph LR
    subgraph "ExternalProject_Add (CMakeLists.txt)"
        DXC["dxcompiler_external"]
        DXS["dxil_spirv_external"]
        SPC["spirv_cross_external"]
    end

    subgraph "POST_BUILD Artifacts"
        B1["dxbc2dxil.exe"]
        B2["dxil-spirv.exe"]
        B3["spirv-cross.exe"]
        B4["HLSLDecompiler.bat"]
    end

    DXC -->|copy_if_different| B1
    DXS -->|copy_if_different| B2
    SPC -->|copy_if_different| B3
    B4 -.->|file WRITE| B4
```
**Sources:** [CMakeLists.txt:26-64](), [CMakeLists.txt:78-99](), [CMakeLists.txt:115-125]()

## CMake Concepts

*   **ExternalProject_Add**: A CMake module used to manage the build of the three vendor submodules (`dxil-spirv`, `SPIRV-Cross`, `DirectXShaderCompiler`) as independent build trees. This prevents header/library conflicts between the different LLVM-based projects [CMakeLists.txt:11, 26, 38, 50]().
*   **POST_BUILD**: A target-specific command execution that occurs after `HLSLDecompiler` is linked. It is used to aggregate all vendor binaries into a single portable directory [CMakeLists.txt:78-99]().
*   **PredefinedParams.cmake**: A configuration cache file used specifically for `DirectXShaderCompiler` to set complex LLVM build parameters, such as disabling unnecessary targets to reduce build time [CMakeLists.txt:57-61]().

**Sources:** [CMakeLists.txt:1-126]()