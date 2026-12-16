<!-- source: DeepWiki mcp.deepwiki.com · repo YYadorigi/HLSL-Decompiler · page 3 Vendor Dependencies · fetched 2026-11-16 -->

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

