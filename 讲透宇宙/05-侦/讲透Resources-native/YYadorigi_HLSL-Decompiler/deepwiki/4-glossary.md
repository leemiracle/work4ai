<!-- source: DeepWiki mcp.deepwiki.com · repo YYadorigi/HLSL-Decompiler · page 4 Glossary · fetched 2026-11-16 -->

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