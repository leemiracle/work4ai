# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Ruri.ShaderDecompiler.csproj](Ruri.ShaderDecompiler.csproj)

</details>



Ruri.ShaderDecompiler is an engine-agnostic tool designed to decompile shader binaries (DXBC, DXIL, and SPIR-V) into high-level shading languages like HLSL and GLSL. It also supports reassembly of Unity ShaderLab code. The core philosophy is to provide a universal decompilation pipeline that can serve various game engines without requiring engine-specific branches within its logic. Engine-specific knowledge is introduced solely through symbol tables provided by the caller.

This page provides a high-level overview of the project's architecture and its main components. Detailed explanations for each subsystem are available in the linked child pages.

## Architecture Overview

The decompilation process in Ruri.ShaderDecompiler follows a staged pipeline, transforming the input binary through several intermediate representations before emitting the final source code. This pipeline is orchestrated by the `DecompilePipeline` class [Pipeline/DecompilePipeline.cs:29]().

### Decompilation Pipeline Stages

The `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29]() executes a series of stages, each responsible for a specific transformation or analysis of the shader binary. The `DecompileStage` enum [DecompileContract.cs:31-57]() defines these stages:

```mermaid
graph TD
    A[Input Binary] --> B{Frontend Conversion};
    B --> C{Scalar Layout Normalization};
    C --> D{Interstage Slot Assignment};
    D --> E{Constant Buffer Structuring};
    E --> F{Symbol Enrichment};
    F --> G{Symbol Injection};
    G --> H{Source Emission};
    H --> I[Output Source Code];

    subgraph DecompilePipeline.Run
        B -- "SpirvFrontend.Convert" --> C;
        C -- "ScalarBlockVectorizer.Vectorize" --> D;
        D -- "InterstageSlotAssigner.Assign" --> E;
        E -- "ConstantBufferStructurer.Rewrite" --> F;
        F -- "DecompileOptions.SymbolEnricher" --> G;
        G -- "DebugNameInjector.Inject" --> H;
        H -- "SpirvCrossDriver.Emit" --> I;
    end
```
**Diagram 1: High-Level Decompilation Pipeline**
Sources: [Pipeline/DecompilePipeline.cs:57-81](), [DecompileContract.cs:31-57]()

Each stage is designed to be engine-agnostic. Engine-specific information, such as resource names and types, is provided via a `SerializedProgramData` object [Pipeline/DecompilePipeline.cs:48](), which is part of the `DecompileOptions` [DecompileContract.cs:72]().

For a detailed breakdown of the pipeline's execution flow, error handling, and diagnostic capabilities, see [Pipeline Orchestration](#2.1).

### Public API Contracts

The primary entry point for interacting with the decompiler is through the `DecompileOptions` [DecompileContract.cs:67]() and `DecompileResult` [DecompileContract.cs:141]() classes. These define the input parameters and the output structure of a decompilation request.

- `DecompileOptions` [DecompileContract.cs:67-103()]: Configures the decompilation process, including the input `ShaderBinaryFormat` [DecompileContract.cs:70](), engine-supplied `Symbols` [DecompileContract.cs:72](), and optional `UnityMetadata` [DecompileContract.cs:75]().
- `DecompileResult` [DecompileContract.cs:141-196()]: Contains the outcome of the decompilation, including the `SourceCode` [DecompileContract.cs:146](), `SourceLanguage` [DecompileContract.cs:147](), and various intermediate SPIR-V snapshots for debugging.
- `ShaderBinaryFormat` [DecompileContract.cs:12-25()]: Specifies the format of the input shader binary (e.g., `Dxbc`, `Dxil`, `SpirV`).
- `DecompileStage` [DecompileContract.cs:31-57()]: Indicates the current or failed stage of the decompilation pipeline.
- `PipelineStage` [DecompileContract.cs:114-131()]: Represents the shader's pipeline stage (e.g., `Vertex`, `Fragment`, `Compute`).

For a comprehensive description of these contracts and their usage, see [Public API Contracts](#1.2).

### Command-Line Interface (CLI)

Ruri.ShaderDecompiler also provides a command-line interface for batch processing and direct decompilation. This CLI leverages the public API contracts to enable various workflows, including decompiling single shaders or entire directories.

For details on CLI commands, argument parsing, and batch processing capabilities, see [Command-Line Interface](#1.3).

## Getting Started & Build Setup

The project is a .NET application targeting `net10.0` [Ruri.ShaderDecompiler.csproj:4](). It relies on several NuGet packages for core functionalities:

- `Silk.NET.SPIRV.Cross`: Provides managed bindings for `spirv-cross`, which is used for SPIR-V to HLSL/GLSL emission [Ruri.ShaderDecompiler.csproj:15-19]().
- `AssetRipper.Bindings.DxilSpirV`: Handles the conversion of DXBC/DXIL binaries to SPIR-V [Ruri.ShaderDecompiler.csproj:21-33]().
- `Newtonsoft.Json`: Used for serializing and deserializing symbol tables [Ruri.ShaderDecompiler.csproj:35-36]().

The `Program.cs` file serves as the entry point for the command-line application.

For detailed instructions on building the project, managing dependencies, and understanding the project structure, see [Getting Started & Build Setup](#1.1).

Sources: [Ruri.ShaderDecompiler.csproj:1-39]()

---

# Page: Getting Started & Build Setup

# Getting Started & Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Ruri.ShaderDecompiler.csproj](Ruri.ShaderDecompiler.csproj)
- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page provides an overview of how to set up and build the Ruri.ShaderDecompiler project. It covers the project file configuration, required NuGet and native dependencies, the main program entry point, and guidance on settings files.

## Project File and Dependencies

The Ruri.ShaderDecompiler project is a .NET application targeting `net10.0` [Ruri.ShaderDecompiler.csproj:4-4] and is configured as an executable (`OutputType>Exe`) [Ruri.ShaderDecompiler.csproj:5-5]. It uses implicit usings and nullable reference types [Ruri.ShaderDecompiler.csproj:6-7]. The root namespace is `Ruri.ShaderTools` [Ruri.ShaderDecompiler.csproj:8-8] and the assembly name is `Ruri.ShaderDecompiler` [Ruri.ShaderDecompiler.csproj:9-9]. Unsafe blocks are allowed [Ruri.ShaderDecompiler.csproj:10-10].

### NuGet Dependencies

The project relies on several NuGet packages for its core functionality:

*   **Silk.NET.SPIRV.Cross**: This package provides managed bindings to `spirv-cross`, a library for converting SPIR-V to other shader languages like HLSL. It exposes the full `spvc_*` C ABI, enabling reflection and configuration of HLSL remapping [Ruri.ShaderDecompiler.csproj:16-19]().
*   **AssetRipper.Bindings.DxilSpirV**: This package bundles `dxil-spirv-c-shared`, which handles the conversion of DXBC/DXIL to SPIR-V. It includes a legacy translator for Shader Model 5 DXBC [Ruri.ShaderDecompiler.csproj:22-25](). The version of this package is deliberately pinned to ensure compatibility with the scalar-layout vectorizer and constant-buffer lowering [Ruri.ShaderDecompiler.csproj:27-28]().
*   **Newtonsoft.Json**: Used for serializing and deserializing symbol tables, which are stored in JSON sidecar files [Ruri.ShaderDecompiler.csproj:36-36]().

It is important to perform a clean rebuild (deleting `obj` and `bin` folders) after changing any `PackageReference` to avoid issues like `dxil_spv_parse_dxil_blob failed (-4)` [Ruri.ShaderDecompiler.csproj:30-34]().

### Native Dependencies

The `Silk.NET.SPIRV.Cross` and `AssetRipper.Bindings.DxilSpirV` NuGet packages automatically pull in their respective native libraries. These are essential for the cross-compilation and conversion processes.

#### Diagram: Core Dependencies

```mermaid
graph TD
    A[Ruri.ShaderDecompiler.csproj] --> B[Silk.NET.SPIRV.Cross]
    A --> C[AssetRipper.Bindings.DxilSpirV]
    A --> D[Newtonsoft.Json]
    B --> E[spirv-cross (native library)]
    C --> F[dxil-spirv-c-shared (native library)]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
    style F fill:#afa,stroke:#333,stroke-width:2px
```
Sources:
- [Ruri.ShaderDecompiler.csproj:1-39]()

## Program Entry Point

The main entry point for the application is typically `Program.cs`. This file orchestrates the command-line interface (CLI) and the overall decompilation workflow. For detailed information on the CLI, refer to the "Command-Line Interface" wiki page.

Sources:
- [Ruri.ShaderDecompiler.csproj:5-5]()

## README/CLAUDE.md Guidance

While not explicitly provided in the given files, a `README.md` or `CLAUDE.md` file would typically contain high-level instructions for building and running the project, including prerequisites, build commands, and basic usage examples. These files are crucial for new contributors or users to quickly get started with the codebase.

## Settings Files

The decompiler uses a settings class, `ShaderDecompilerSettings`, to manage persistent user-configurable options [ShaderDecompilerSettings.cs:10-11](). These settings are read and written by the host UI layer (e.g., FModel hook tab, RipperHookGUI settings menu) using `Ruri.Hook.Config.HookModuleSettings` keyed by `ModuleKey` [ShaderDecompilerSettings.cs:5-8]().

Adding new fields to `ShaderDecompilerSettings` is non-breaking, as `HookModuleSettings.Get<T>` handles unknown JSON nodes, allowing forward and backward compatibility of settings files [ShaderDecompilerSettings.cs:8-9]().

### `ShaderDecompilerSettings` Fields

*   `ModuleKey`: A constant string `"ShaderDecompiler"` used by the host UI to retrieve settings [ShaderDecompilerSettings.cs:16-16]().
*   `SplitVariantsToHlslFiles`: A boolean (default `true`) that controls whether each program body is emitted as a separate `.hlsl` file and included in the main `.shader` file, or if all bodies remain inline. Splitting is preferred for large multi-variant shaders (e.g., URP/HDRP) to maintain editor responsiveness [ShaderDecompilerSettings.cs:19-36]().
*   `WarnIfNoMappings`: A boolean (default `true`) that, when enabled, causes the FModel-side decompile hook to issue a warning if no `.usmap` mappings are loaded during `.ushaderbytecode` export. This prevents the loss of author-facing parameter names [ShaderDecompilerSettings.cs:38-45]().
*   `TryMatchBaseEngineVersion`: A boolean (default `true`) that enables a fallback mechanism. If no engine-UB metadata folder matches the game's exact `EGame` name, the loader attempts to use a base UE folder (e.g., `GAME_UE5_4`). This is generally correct as most games do not customize Constant Buffer layouts [ShaderDecompilerSettings.cs:47-56]().

#### Diagram: `ShaderDecompilerSettings` Usage

```mermaid
graph TD
    A[Host UI Layer] --> B{HookModuleSettings.Get<ShaderDecompilerSettings>(ModuleKey)}
    B --> C[ShaderDecompilerSettings Instance]
    C --> D[SplitVariantsToHlslFiles]
    C --> E[WarnIfNoMappings]
    C --> F[TryMatchBaseEngineVersion]
    D -- "Controls file splitting" --> G[ShaderLabWriter.WriteSplit()]
    E -- "Controls warning prompt" --> H[FModel Decompile Hook]
    F -- "Controls metadata fallback" --> I[Engine UB Metadata Loader]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#afa,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
    style F fill:#afa,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [ShaderDecompilerSettings.cs:1-57]()
- [Unity/ShaderLab/ShaderLabWriter.cs:37-43]()

## ShaderLab Reassembly

The `Ruri.ShaderTools.Unity.ShaderLab` namespace contains logic for reassembling decompiled Unity shader assets into ShaderLab source code. The `ShaderLabWriter` class is responsible for this process [Unity/ShaderLab/ShaderLabWriter.cs:22-28](). It delegates specific concerns like render-state formatting, property declarations, keyword conditions, and variant files to other types to maintain modularity [Unity/ShaderLab/ShaderLabWriter.cs:22-28]().

The `ShaderLabWriter` provides two main methods for rendering:
*   `Write(UnityShaderMetadata metadata)`: Renders the ShaderLab document with every variant body inlined [Unity/ShaderLab/ShaderLabWriter.cs:26-27]().
*   `WriteSplit(UnityShaderMetadata metadata, string variantFolderName)`: Renders the ShaderLab document with multi-variant stage bodies split into separate `.hlsl` files, referenced by `#include` directives. This is preferred for pipeline shaders with many variants to prevent large `.shader` files from stalling editor imports [Unity/ShaderLab/ShaderLabWriter.cs:29-43](). The `SplitVariantsToHlslFiles` setting in `ShaderDecompilerSettings` controls this behavior.

The `VariantChainWriter` class is a key component in `ShaderLabWriter`, specifically handling the `HLSLPROGRAM` block of a pass [Unity/ShaderLab/VariantChainWriter.cs:23-24](). It manages pragmas, the keyword universe, and creates preprocessor branches for each shader variant [Unity/ShaderLab/VariantChainWriter.cs:3-11](). This addresses the problem of compiling multiple bytecode blobs (one per keyword combination per stage) into a single ShaderLab source file [Unity/ShaderLab/VariantChainWriter.cs:6-8]().

The `VariantChainWriter` implements two layers of guards:
*   **Outer, per stage**: Uses `#ifdef SHADER_STAGE_*` to prevent collision of file-scope declarations between different stages [Unity/ShaderLab/VariantChainWriter.cs:13-16]().
*   **Inner, per variant**: Uses an `#if / #elif / #else` chain to ensure exactly one body is visible per permutation. The chain always ends in `#else` to prevent "Did not find shader kernel 'main'" errors [Unity/ShaderLab/VariantChainWriter.cs:17-21]().

The `WriteProgram` method in `VariantChainWriter` orchestrates the writing of the `HLSLPROGRAM` block, including pragmas for `target 5.0` and `use_dxc` [Unity/ShaderLab/VariantChainWriter.cs:37-39](), and `#include "HLSLSupport.cginc"` which defines `SHADER_STAGE_*` macros [Unity/ShaderLab/VariantChainWriter.cs:41-46](). It also declares `multi_compile_local` pragmas for each keyword [Unity/ShaderLab/VariantChainWriter.cs:63-66]().

Sources:
- [Unity/ShaderLab/ShaderLabWriter.cs:1-189]()
- [Unity/ShaderLab/VariantChainWriter.cs:1-158]()
- [ShaderDecompilerSettings.cs:19-36]()

---

# Page: Public API Contracts

# Public API Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/Backend/ShaderStage.cs](Pipeline/Backend/ShaderStage.cs)

</details>



This page details the public API contracts of the `Ruri.ShaderDecompiler` library, focusing on the core data structures and the main facade for decompilation. It covers `DecompileOptions`, `DecompileResult`, `DecompileStage`, `ShaderBinaryFormat`, `PipelineStage`, and the `ShaderDecompiler` class. These components define how users interact with the decompiler, configure its behavior, and interpret its output.

## ShaderBinaryFormat

The `ShaderBinaryFormat` enum [DecompileContract.cs:12-25]() specifies the container format of a compiled shader binary. It's crucial for the decompiler to correctly identify the input format to select the appropriate frontend.

| Member | Description |
|---|---|
| `Unknown` | Detect from the binary's magic bytes. [DecompileContract.cs:15]() |
| `Dxbc` | Legacy DXBC container (shader model 5.x bytecode). [DecompileContract.cs:18]() |
| `Dxil` | DXIL — raw LLVM bitcode, or a container holding a DXIL chunk. [DecompileContract.cs:21]() |
| `SpirV` | SPIR-V, already in the pipeline's intermediate form. [DecompileContract.cs:24]() |

Sources:
- [DecompileContract.cs:12-25]()

## DecompileStage

The `DecompileStage` enum [DecompileContract.cs:31-57]() tracks the progress of the decompilation pipeline. This is particularly useful for debugging, as it indicates how far the process got before encountering an error.

| Member | Description |
|---|---|
| `NotStarted` | Initial state. [DecompileContract.cs:33]() |
| `FrontendConversion` | Compiled binary → SPIR-V. [DecompileContract.cs:36]() |
| `ScalarLayoutNormalization` | Scalar constant-buffer layout normalised to `float4`. [DecompileContract.cs:39]() |
| `InterstageSlotAssignment` | Component-packed interstage variables given one location each. [DecompileContract.cs:42]() |
| `ConstantBufferStructuring` | Flat constant buffers rewritten into named block members. [DecompileContract.cs:45]() |
| `SymbolEnrichment` | Host callback enriching symbols with SPIR-V-derived facts. [DecompileContract.cs:48]() |
| `SymbolInjection` | Recovered names written into the module's debug section. [DecompileContract.cs:51]() |
| `SourceEmission` | SPIR-V → high-level source. [DecompileContract.cs:54]() |
| `Completed` | Decompilation finished successfully. [DecompileContract.cs:57]() |

Sources:
- [DecompileContract.cs:31-57]()

## PipelineStage

The `PipelineStage` enum [DecompileContract.cs:114-131]() identifies the shader's execution stage (e.g., Vertex, Fragment, Compute). This information is derived from the SPIR-V module's entry point, ensuring accuracy regardless of external container metadata. The `ShaderStageClassifier.FromExecutionModel` method [Pipeline/Backend/ShaderStage.cs:7-34]() maps raw SPIR-V execution models to these stages, handling both KHR and NV ray-tracing model numbers.

```mermaid
graph TD
    subgraph "SPIR-V Execution Model (uint)"
        EM0["0 (Vertex)"] --> PSV[PipelineStage.Vertex]
        EM1["1 (TessControl)"] --> PSTC[PipelineStage.TessControl]
        EM2["2 (TessEvaluation)"] --> PSTE[PipelineStage.TessEvaluation]
        EM3["3 (Geometry)"] --> PSG[PipelineStage.Geometry]
        EM4["4 (Fragment)"] --> PSF[PipelineStage.Fragment]
        EM5["5 (Compute)"] --> PSC[PipelineStage.Compute]
        EM5267["5267 (RayGeneration KHR)"] --> PSRG[PipelineStage.RayGeneration]
        EM5313["5313 (RayGeneration NV)"] --> PSRG
        EM5268["5268 (Intersection KHR)"] --> PSI[PipelineStage.Intersection]
        EM5314["5314 (Intersection NV)"] --> PSI
        EM5269["5269 (AnyHit KHR)"] --> PSAH[PipelineStage.AnyHit]
        EM5315["5315 (AnyHit NV)"] --> PSAH
        EM5270["5270 (ClosestHit KHR)"] --> PSCH[PipelineStage.ClosestHit]
        EM5316["5316 (ClosestHit NV)"] --> PSCH
        EM5271["5271 (Miss KHR)"] --> PSM[PipelineStage.Miss]
        EM5317["5317 (Miss NV)"] --> PSM
        EM5272["5272 (Callable KHR)"] --> PSCAL[PipelineStage.Callable]
        EM5318["5318 (Callable NV)"] --> PSCAL
        EM5364["5364 (Task)"] --> PST[PipelineStage.Task]
        EM5365["5365 (Mesh)"] --> PSMH[PipelineStage.Mesh]
        EMOther["Other"] --> PSU[PipelineStage.Unknown]
    end

    style EM0 fill:#fff,stroke:#333,stroke-width:2px
    style EM1 fill:#fff,stroke:#333,stroke-width:2px
    style EM2 fill:#fff,stroke:#333,stroke-width:2px
    style EM3 fill:#fff,stroke:#333,stroke-width:2px
    style EM4 fill:#fff,stroke:#333,stroke-width:2px
    style EM5 fill:#fff,stroke:#333,stroke-width:2px
    style EM5267 fill:#fff,stroke:#333,stroke-width:2px
    style EM5313 fill:#fff,stroke:#333,stroke-width:2px
    style EM5268 fill:#fff,stroke:#333,stroke-width:2px
    style EM5314 fill:#fff,stroke:#333,stroke-width:2px
    style EM5269 fill:#fff,stroke:#333,stroke-width:2px
    style EM5315 fill:#fff,stroke:#333,stroke-width:2px
    style EM5270 fill:#fff,stroke:#333,stroke-width:2px
    style EM5316 fill:#fff,stroke:#333,stroke-width:2px
    style EM5271 fill:#fff,stroke:#333,stroke-width:2px
    style EM5317 fill:#fff,stroke:#333,stroke-width:2px
    style EM5272 fill:#fff,stroke:#333,stroke-width:2px
    style EM5318 fill:#fff,stroke:#333,stroke-width:2px
    style EM5364 fill:#fff,stroke:#333,stroke-width:2px
    style EM5365 fill:#fff,stroke:#333,stroke-width:2px
    style EMOther fill:#fff,stroke:#333,stroke-width:2px

    style PSV fill:#fff,stroke:#333,stroke-width:2px
    style PSTC fill:#fff,stroke:#333,stroke-width:2px
    style PSTE fill:#fff,stroke:#333,stroke-width:2px
    style PSG fill:#fff,stroke:#333,stroke-width:2px
    style PSF fill:#fff,stroke:#333,stroke-width:2px
    style PSC fill:#fff,stroke:#333,stroke-width:2px
    style PSRG fill:#fff,stroke:#333,stroke-width:2px
    style PSI fill:#fff,stroke:#333,stroke-width:2px
    style PSAH fill:#fff,stroke:#333,stroke-width:2px
    style PSCH fill:#fff,stroke:#333,stroke-width:2px
    style PSM fill:#fff,stroke:#333,stroke-width:2px
    style PSCAL fill:#fff,stroke:#333,stroke-width:2px
    style PST fill:#fff,stroke:#333,stroke-width:2px
    style PSMH fill:#fff,stroke:#333,stroke-width:2px
    style PSU fill:#fff,stroke:#333,stroke-width:2px
```
**PipelineStage Classification**

Sources:
- [DecompileContract.cs:114-131]()
- [Pipeline/Backend/ShaderStage.cs:7-34]()

## DecompileOptions

The `DecompileOptions` class [DecompileContract.cs:67-103]() encapsulates all engine-agnostic settings required for a decompilation. It allows the host application to provide input format hints, symbol tables, and debug configuration.

| Property | Type | Description |
|---|---|---|
| `Format` | `ShaderBinaryFormat` | Input container format. Detected from magic bytes when unset. [DecompileContract.cs:70]() |
| `Symbols` | `SerializedProgramData?` | Engine-supplied symbols. Without them, the output compiles but is unnamed. [DecompileContract.cs:73]() |
| `UnityMetadata` | `UnityShaderMetadata?` | Optional Unity shader-asset context, carried through to the result. [DecompileContract.cs:76]() |
| `ShaderModel` | `uint` | Target shader model for the source backend (default: 51). [DecompileContract.cs:79]() |
| `SymbolEnricher` | `Action<byte[], SerializedProgramData>?` | Callback invoked after constant-buffer structuring and before symbol injection to enrich symbols. [DecompileContract.cs:92]() |
| `DebugDumpDirectory` | `string?` | When set, a failed decompile writes every intermediate artifact here. [DecompileContract.cs:99]() |
| `DebugDumpStem` | `string?` | File-name prefix for the debug dump. [DecompileContract.cs:102]()

Sources:
- [DecompileContract.cs:67-103]()

## DecompileResult

The `DecompileResult` class [DecompileContract.cs:141-183]() holds the outcome of a single decompilation attempt. It includes the generated source code, success status, error messages, and — crucially for debugging — snapshots of the SPIR-V module at various stages of the pipeline.

| Property | Type | Description |
|---|---|---|
| `Success` | `bool` | Indicates if the decompilation was successful. [DecompileContract.cs:143]() |
| `SourceCode` | `string?` | The generated high-level source code. [DecompileContract.cs:145]() |
| `SourceLanguage` | `string` | The language of the generated source code (e.g., "hlsl"). [DecompileContract.cs:146]() |
| `SourceFileExtension` | `string` | The file extension for the generated source (e.g., ".hlsl"). [DecompileContract.cs:147]() |
| `ErrorMessage` | `string?` | Details of any error that occurred. [DecompileContract.cs:149]() |
| `FailedStage` | `DecompileStage` | How far the pipeline got before failure. [DecompileContract.cs:152]() |
| `Stage` | `PipelineStage` | What stage the binary declared itself to run at. [DecompileContract.cs:155]() |
| `SpirvAfterFrontend` | `byte[]?` | SPIR-V after frontend conversion and layout normalisation. [DecompileContract.cs:159]() |
| `SpirvAfterStructuring` | `byte[]?` | SPIR-V after constant-buffer structuring. [DecompileContract.cs:162]() |
| `SpirvAfterSymbolInjection` | `byte[]?` | SPIR-V after symbol injection, handed to the source backend. [DecompileContract.cs:165]() |
| `FinalSpirv` | `byte[]?` | Deepest SPIR-V the run produced, whatever stage it reached. [DecompileContract.cs:168]() |
| `NativeToolDiagnostics` | `string?` | Message from the last failed native tool call. [DecompileContract.cs:174]() |
| `PatchPlanReport` | `string?` | Report on what name injection planned to do. [DecompileContract.cs:177]() |
| `BuiltInDecorationReport` | `string?` | Built-in decorations present in the module. [DecompileContract.cs:180]() |

Sources:
- [DecompileContract.cs:141-183]()

## ShaderDecompiler Facade

The `ShaderDecompiler` class (not provided in the snippet, but implied as the main entry point) acts as the facade for the entire decompilation process. It orchestrates the pipeline, taking `DecompileOptions` and a binary input, and returning a `DecompileResult`.

```mermaid
graph TD
    A[Input Binary (byte[])] --> B{ShaderDecompiler.Decompile(binary, options)}
    B --> C[DecompileOptions]
    C --> D{FrontendConversion}
    D --> E{ScalarLayoutNormalization}
    E --> F{InterstageSlotAssignment}
    F --> G{ConstantBufferStructuring}
    G --> H{SymbolEnrichment (via DecompileOptions.SymbolEnricher)}
    H --> I{SymbolInjection}
    I --> J{SourceEmission}
    J --> K[DecompileResult]

    subgraph "DecompileResult Contents"
        K -- "Success/Failure" --> L[bool Success]
        K -- "Generated Source" --> M[string SourceCode]
        K -- "Error Details" --> N[string ErrorMessage]
        K -- "Progress Tracking" --> O[DecompileStage FailedStage]
        K -- "Shader Type" --> P[PipelineStage Stage]
        K -- "Intermediate SPIR-V" --> Q[byte[] SpirvAfterFrontend]
        K -- "Intermediate SPIR-V" --> R[byte[] SpirvAfterStructuring]
        K -- "Intermediate SPIR-V" --> S[byte[] SpirvAfterSymbolInjection]
        K -- "Intermediate SPIR-V" --> T[byte[] FinalSpirv]
        K -- "Diagnostics" --> U[string NativeToolDiagnostics]
        K -- "Diagnostics" --> V[string PatchPlanReport]
        K -- "Diagnostics" --> W[string BuiltInDecorationReport]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style T fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
    style V fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
```
**ShaderDecompiler Workflow**

The `ShaderDecompiler` class (not explicitly provided in the given code snippets, but implied as the main entry point for the library) would expose a method like `Decompile(byte[] binary, DecompileOptions options)` to initiate the decompilation. This method would internally manage the sequence of `DecompileStage` operations, leveraging the settings provided in `DecompileOptions` and populating the `DecompileResult` with the outcome and diagnostic information.

Sources:
- [DecompileContract.cs:67-103]()
- [DecompileContract.cs:141-183]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/Batching/CpuAdmissionGate.cs](Pipeline/Batching/CpuAdmissionGate.cs)
- [Pipeline/Batching/ShaderDecompileBatch.cs](Pipeline/Batching/ShaderDecompileBatch.cs)

</details>



This page details the command-line interface (CLI) of the Ruri.ShaderDecompiler, focusing on argument parsing, the available commands, and the underlying workflows for single and batch decompilations. It covers the `Cli/CommandLine.cs` file, the `DecompileCommand` for individual shader decompilation, the `BatchCommand` for processing multiple shaders, and the `SymbolSidecar` for managing external symbol data.

## CLI Architecture

The CLI is built using `System.CommandLine`, providing a structured way to define commands, options, and arguments. The main entry point for the CLI is typically handled by `Program.cs`, which then dispatches to specific command handlers.

### Command Structure

The CLI defines two primary commands: `decompile` and `batch`.

*   **`decompile`**: Handles the decompilation of a single shader binary.
*   **`batch`**: Manages the decompilation of multiple shader binaries, often with concurrency controls.

Each command has its own set of options and arguments to configure the decompilation process.

```mermaid
graph TD
    A[Program.cs] --> B{RootCommand};
    B --> C[DecompileCommand];
    B --> D[BatchCommand];

    C --> C1[InputFileOption];
    C --> C2[OutputFileOption];
    C --> C3[FormatOption];
    C --> C4[SymbolsFileOption];
    C --> C5[UnityMetadataFileOption];
    C --> C6[ShaderModelOption];
    C --> C7[DebugDumpDirectoryOption];
    C --> C8[DebugDumpStemOption];

    D --> D1[InputDirectoryOption];
    D --> D2[OutputDirectoryOption];
    D --> D3[FormatOption];
    D --> D4[SymbolsDirectoryOption];
    D --> D5[UnityMetadataDirectoryOption];
    D --> D6[ShaderModelOption];
    D --> D7[DebugDumpDirectoryOption];
    D --> D8[DebugDumpStemOption];
    D --> D9[MaxConcurrencyOption];
    D --> D10[CpuUsageCapOption];
    D --> D11[ProgressFileOption];
    D --> D12[LogFileOption];
```
**Diagram 1: CLI Command Structure**

Sources:
* [Cli/CommandLine.cs:1-127]()

## Decompile Command

The `DecompileCommand` is responsible for decompiling a single shader binary. It takes various options to control the input, output, and decompilation parameters.

### Options

*   `--input <file>`: Specifies the path to the input shader binary file.
*   `--output <file>`: Specifies the path for the output HLSL/GLSL source file.
*   `--format <format>`: Explicitly sets the `ShaderBinaryFormat` [DecompileContract.cs:12-25]() (e.g., `Dxbc`, `Dxil`, `SpirV`). If not provided, the format is detected from magic bytes.
*   `--symbols <file>`: Path to a JSON file containing `SerializedProgramData` [DecompileContract.cs:73]() for symbol enrichment.
*   `--unity-metadata <file>`: Path to a JSON file containing `UnityShaderMetadata` [DecompileContract.cs:76]() for Unity-specific context.
*   `--shader-model <model>`: Target shader model (e.g., `51` for SM 5.1). Defaults to `51` [DecompileContract.cs:79]().
*   `--debug-dump-directory <directory>`: If provided, intermediate artifacts and diagnostics are dumped to this directory on failure.
*   `--debug-dump-stem <stem>`: File name prefix for debug dumps.

### Workflow

1.  **Parse Arguments**: The `DecompileCommand` handler parses the provided command-line arguments.
2.  **Load Data**: If `--symbols` or `--unity-metadata` are specified, the corresponding JSON files are loaded and deserialized into `SerializedProgramData` and `UnityShaderMetadata` objects, respectively.
3.  **Construct `DecompileOptions`**: An instance of `DecompileOptions` [DecompileContract.cs:67-103]() is created, populated with the parsed arguments.
4.  **Decompile**: A `ShaderDecompiler` instance is created, and its `Decompile` method is invoked with the binary content and the constructed `DecompileOptions`.
5.  **Output Result**: The `DecompileResult` [DecompileContract.cs:141-195]() is then processed. If successful, the `SourceCode` [DecompileContract.cs:145]() is written to the specified output file. If an error occurs, the `ErrorMessage` [DecompileContract.cs:149]() and `FailedStage` [DecompileContract.cs:152]() are reported.

```mermaid
graph TD
    A[CLI Call: decompile] --> B{Parse Arguments};
    B --> C{Load Symbols & Unity Metadata};
    C --> D[Construct DecompileOptions];
    D --> E[ShaderDecompiler.Decompile(binary, options)];
    E -- DecompileResult --> F{Check Success};
    F -- Success --> G[Write SourceCode to OutputFile];
    F -- Failure --> H[Report ErrorMessage & FailedStage];
```
**Diagram 2: Decompile Command Workflow**

Sources:
* [Cli/CommandLine.cs:1-127]()
* [DecompileContract.cs:67-103]()
* [DecompileContract.cs:141-195]()

## Batch Command

The `BatchCommand` facilitates the decompilation of multiple shader binaries, typically found within a directory structure. It includes options for concurrency control and progress reporting.

### Options

In addition to options similar to `DecompileCommand` (e.g., `--format`, `--shader-model`, `--debug-dump-directory`, `--debug-dump-stem`), the `BatchCommand` introduces:

*   `--input-directory <directory>`: Specifies the root directory containing shader binaries to decompile.
*   `--output-directory <directory>`: Specifies the root directory where decompiled source files will be written, mirroring the input directory structure.
*   `--symbols-directory <directory>`: Path to a directory containing symbol sidecar files. The `SymbolSidecar` class is used to locate and load symbol data for each shader.
*   `--unity-metadata-directory <directory>`: Path to a directory containing Unity metadata sidecar files.
*   `--max-concurrency <count>`: Limits the maximum number of concurrent decompilation tasks. Defaults to `Environment.ProcessorCount`.
*   `--cpu-usage-cap <percent>`: Sets a CPU usage cap (1-100%) for the batch process. This is managed by `CpuAdmissionGate` [Pipeline/Batching/CpuAdmissionGate.cs:21-23]().
*   `--progress-file <file>`: Path to a file where progress updates are written.
*   `--log-file <file>`: Path to a file where detailed logs are written.

### Workflow

1.  **Parse Arguments**: The `BatchCommand` handler parses the command-line arguments.
2.  **Discover Shaders**: It scans the `--input-directory` for shader binaries. For each binary, it attempts to locate corresponding symbol and Unity metadata sidecar files in the specified `--symbols-directory` and `--unity-metadata-directory`.
3.  **Prepare Requests**: For each discovered shader, a `(byte[] Binary, DecompileOptions Options)` tuple is created, forming a list of requests. The `DecompileOptions` are populated based on global batch options and any sidecar data.
4.  **Run Batch**: The `ShaderDecompileBatch.Run` [Pipeline/Batching/ShaderDecompileBatch.cs:20-55]() method is invoked. This method orchestrates the concurrent decompilation using a worker pool.
    *   **`CpuAdmissionGate`**: A `CpuAdmissionGate` [Pipeline/Batching/CpuAdmissionGate.cs:21-23]() is used to control the number of concurrently running tasks based on the `--cpu-usage-cap`. It dynamically adjusts the allowed concurrency to prevent monopolizing system resources.
    *   **Worker Pool**: Multiple worker tasks are launched. Each worker gets its own `ShaderDecompiler` instance to avoid state contamination [Pipeline/Batching/ShaderDecompileBatch.cs:8-13]().
    *   **Work Queue**: Requests are pulled from a `BlockingCollection` [Pipeline/Batching/ShaderDecompileBatch.cs:31]() to ensure dynamic load balancing.
5.  **Process Results**: As each shader is decompiled, its `DecompileResult` is stored. Progress is reported to the `--progress-file` if specified.
6.  **Output Files**: Upon completion, successful decompilations write their `SourceCode` to the `--output-directory`, maintaining the input directory structure. Errors are logged.

```mermaid
graph TD
    A[CLI Call: batch] --> B{Parse Arguments};
    B --> C[Discover Shaders in InputDirectory];
    C --> D{For each shader: Load SymbolSidecar & UnityMetadataSidecar};
    D --> E[Prepare (Binary, DecompileOptions) Requests];
    E --> F[ShaderDecompileBatch.Run(requests, results, onProgress, maxConcurrency, cpuUsageCap)];

    F --> G[CpuAdmissionGate];
    F --> H[Worker Pool (ShaderDecompiler instances)];
    F --> I[BlockingCollection (Work Queue)];

    H -- Decompile(binary, options) --> J[DecompileResult];
    J --> K{Report Progress};
    J --> L{Check Success};
    L -- Success --> M[Write SourceCode to OutputDirectory];
    L -- Failure --> N[Log ErrorMessage & FailedStage];
```
**Diagram 3: Batch Command Workflow**

Sources:
* [Cli/CommandLine.cs:1-127]()
* [Pipeline/Batching/ShaderDecompileBatch.cs:20-55]()
* [Pipeline/Batching/ShaderDecompileBatch.cs:8-13]()
* [Pipeline/Batching/ShaderDecompileBatch.cs:31]()
* [Pipeline/Batching/CpuAdmissionGate.cs:21-23]()

## Symbol Sidecar

The `SymbolSidecar` class (not explicitly provided in the snippets but implied by the `--symbols-directory` and `--unity-metadata-directory` options) is a mechanism to associate external data (like `SerializedProgramData` and `UnityShaderMetadata`) with individual shader binaries in a batch decompilation scenario.

When a batch decompile runs, for each shader binary `shader.bin` found in the input directory, the `BatchCommand` will look for `shader.bin.symbols.json` and `shader.bin.unity.json` (or similar naming conventions) in the respective sidecar directories. These JSON files contain the `SerializedProgramData` and `UnityShaderMetadata` that are then used to populate the `DecompileOptions` for that specific shader. This allows for fine-grained control over symbol injection and Unity-specific processing for each shader in a batch.

Sources:
* [Cli/CommandLine.cs:1-127]()
* [DecompileContract.cs:73]()
* [DecompileContract.cs:76]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)

</details>



This page provides a high-level overview of the Ruri.ShaderDecompiler's staged pipeline, which transforms a shader binary into human-readable source code. It outlines the major steps involved, from initial format detection and conversion to SPIR-V, through various analysis and transformation passes, and finally to source code emission. For detailed information on each stage, refer to the linked child pages.

The pipeline is designed to be engine-agnostic, with engine-specific knowledge primarily introduced via the `SerializedProgramData` symbol table provided by the caller [Pipeline/DecompilePipeline.cs:20-27](). This allows a single pipeline to serve different engines without requiring internal branching.

## Pipeline Overview

The decompilation process follows a sequence of stages, each building upon the output of the previous one. The `DecompilePipeline.Run` method orchestrates these stages, handling data flow and error management.

### Decompilation Pipeline Stages

```mermaid
graph TD
    A[Binary Input] --> B{Frontend & Native Conversion};
    B --> C[SPIR-V Module];
    C --> D[Scalar Layout Normalization];
    D --> E[Interstage Slot Assignment];
    E --> F[Constant Buffer Structuring];
    F --> G[Symbol Enrichment];
    G --> H[Symbol Injection];
    H --> I[Source Emission Planning];
    I --> J[Source Emission];
    J --> K[Source Code Output];

    subgraph "DecompilePipeline.Run"
        B; C; D; E; F; G; H; I; J;
    end
```
Sources:
- [Pipeline/DecompilePipeline.cs:46-91]()

For a detailed explanation of how these stages are sequenced, how errors are handled, and how debug information is generated, see [Pipeline Orchestration](#2.1).

## Frontend & Native Conversion

The first step in the pipeline is to identify the format of the input binary and convert it into a standardized intermediate representation, SPIR-V. This involves detecting formats like DXBC or DXIL and using native tools for conversion. The `SpirvFrontend` class handles this initial conversion [Pipeline/DecompilePipeline.cs:44-45]().

For details on format detection, DXBC input signatures, and the `dxil-spirv` native conversion process, see [Frontend & Native Conversion](#2.2).

## Backend Emission

After the SPIR-V module has been processed and enriched with symbols, the final stage is to emit the target source code (HLSL or GLSL). This involves planning the emission based on the processed SPIR-V and then driving the `spirv-cross` native tool to generate the source.

For an overview of how emission is planned and how `spirv-cross` is driven, see [Backend Emission](#2.3).

## Batch Decompilation & Concurrency

To handle multiple decompilation requests efficiently, the system supports batch processing. This involves a worker pool and a CPU-aware throttling mechanism to manage concurrency and prevent resource exhaustion.

For details on the `ShaderDecompileBatch` worker pool and the `CpuAdmissionGate` throttling mechanism, see [Batch Decompilation & Concurrency](#2.4).

---

# Page: Pipeline Orchestration

# Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)

</details>


The `DecompilePipeline` class orchestrates the end-to-end decompilation process, transforming a shader binary into high-level source code. This page details the sequencing of stages, how failures are handled, and the mechanisms for debug dumps and diagnostics. The pipeline is designed to be engine-agnostic, with engine-specific knowledge introduced only via the `SerializedProgramData` symbol table provided by the caller.

## Pipeline Overview
The `DecompilePipeline.Run` method [Pipeline/DecompilePipeline.cs:47-97]() defines the sequence of operations. It takes a raw shader binary and `DecompileOptions` as input, producing a `DecompileResult`. The process involves several distinct stages, each transforming the shader's intermediate representation (primarily SPIR-V) and enriching it with symbolic information.

The general flow is:
`binary` → `SPIR-V` → `scalar-layout normalise` → `structure constant buffers` → `[host symbol enrichment]` → `inject symbols` → `plan emission` → `emit HLSL/GLSL`.

```mermaid
graph TD
    A[Input Binary] --> B{Detect Format};
    B --> C[Frontend Conversion (to SPIR-V)];
    C --> D[Scalar Layout Normalization];
    D --> E[Interstage Slot Assignment];
    E --> F[Constant Buffer Structuring];
    F --> G{Symbol Enrichment (Optional Host Callback)};
    G --> H[Symbol Injection];
    H --> I[Source Emission Planning];
    I --> J[Source Emission (to HLSL/GLSL)];
    J --> K[DecompileResult];

    subgraph DecompilePipeline.Run
        C -- "SpirvAfterFrontend" --> K;
        F -- "SpirvAfterStructuring" --> K;
        H -- "SpirvAfterSymbolInjection" --> K;
        J -- "SourceCode" --> K;
    end
```
**Diagram 1: Decompilation Pipeline Stages**
Sources: [Pipeline/DecompilePipeline.cs:16-20](), [Pipeline/DecompilePipeline.cs:47-97]()

## Stage Sequencing and Execution
The `Run` method [Pipeline/DecompilePipeline.cs:47-97]() executes the stages sequentially. Each stage updates a `DecompileStage` enum value, which is crucial for tracking progress and reporting failures.

1.  **Frontend Conversion**: The input binary is converted into SPIR-V using `_frontend.Convert` [Pipeline/DecompilePipeline.cs:58](). This step also detects the `ShaderBinaryFormat` if not explicitly provided [Pipeline/DecompilePipeline.cs:49]().
2.  **Scalar Layout Normalization**: `ScalarBlockVectorizer.Vectorize` [Pipeline/DecompilePipeline.cs:60]() normalizes scalar constant buffer layouts to `float4` to simplify subsequent processing.
3.  **Interstage Slot Assignment**: `InterstageSlotAssigner.Assign` [Pipeline/DecompilePipeline.cs:63]() assigns unique locations to component-packed interstage variables.
4.  **Constant Buffer Structuring**: `_structurer.Rewrite` [Pipeline/DecompilePipeline.cs:108]() transforms flat constant buffers into typed, named structures based on the provided symbols.
5.  **Symbol Enrichment**: An optional host-provided `SymbolEnricher` callback [Pipeline/DecompilePipeline.cs:120]() is invoked. This allows external logic to add or modify symbols based on the structured SPIR-V module.
6.  **Symbol Injection**: `AnonymousMemberNamer.Apply` [Pipeline/DecompilePipeline.cs:141]() first names members without existing names. Then, `ResourceNamePlanner` and `BlockMemberNamePlanner` [Pipeline/DecompilePipeline.cs:151-152]() plan names for resources and block members, respectively, based on `SerializedProgramData`. Finally, `DebugNameInjector.Inject` [Pipeline/DecompilePipeline.cs:155]() applies these names to the SPIR-V module's debug section.
7.  **Source Emission**:
    *   `EntryPointResolver.Resolve` [Pipeline/DecompilePipeline.cs:78]() determines the entry point.
    *   `EmitLanguageSelector.Select` [Pipeline/DecompilePipeline.cs:79]() chooses the target language (HLSL or GLSL).
    *   `BuildPlan` [Pipeline/DecompilePipeline.cs:80]() constructs an `EmissionPlan` detailing how the source should be emitted.
    *   `Emit` [Pipeline/DecompilePipeline.cs:81]() uses `_driver` (a `SpirvCrossDriver`) to generate the final source code.

Throughout the process, intermediate SPIR-V states (`SpirvAfterFrontend`, `SpirvAfterStructuring`, `SpirvAfterSymbolInjection`, `FinalSpirv`) are captured in the `DecompileResult` [DecompileContract.cs:159-170](), even on success, to aid in debugging and analysis.

Sources: [Pipeline/DecompilePipeline.cs:47-97](), [Pipeline/DecompilePipeline.cs:104-161](), [DecompileContract.cs:31-57](), [DecompileContract.cs:159-170]()

## Failure Handling and Diagnostics
The `Run` method [Pipeline/DecompilePipeline.cs:47-97]() wraps the entire pipeline in a `try-catch` block. If any stage throws an exception, the `Fail` method [Pipeline/DecompilePipeline.cs:95]() is invoked.

The `Fail` method [Pipeline/DecompilePipeline.cs:200-249]() populates the `DecompileResult` with:
*   `Success = false` [Pipeline/DecompilePipeline.cs:202]().
*   The `FailedStage` where the exception occurred [Pipeline/DecompilePipeline.cs:203]().
*   An `ErrorMessage` detailing the exception [Pipeline/DecompilePipeline.cs:204]().
*   `NativeToolDiagnostics` if available from the `SpirvCrossDriver` [Pipeline/DecompilePipeline.cs:205]().
*   `PatchPlanReport` and `BuiltInDecorationReport` for symbol injection and structuring failures, respectively [Pipeline/DecompilePipeline.cs:206-207]().

Each wrapper method for a stage (`Structure`, `Inject`, `Emit`) [Pipeline/DecompilePipeline.cs:104-195]() catches exceptions and re-throws them as `InvalidOperationException` with additional context, such as descriptions of built-in SPIR-V decorations or the symbol patch plan. This ensures that the error message is highly actionable.

```mermaid
graph TD
    A[DecompilePipeline.Run] --> B{try};
    B --> C[Execute Stages];
    C --> D[Success: Populate DecompileResult];
    B --> E{catch (Exception)};
    E --> F[Call Fail() method];
    F --> G[Set DecompileResult.Success = false];
    F --> H[Set DecompileResult.FailedStage];
    F --> I[Set DecompileResult.ErrorMessage];
    F --> J[Capture NativeToolDiagnostics];
    F --> K[Capture PatchPlanReport];
    F --> L[Capture BuiltInDecorationReport];
    F --> M[Return DecompileResult];
```
**Diagram 2: Failure Handling Flow**
Sources: [Pipeline/DecompilePipeline.cs:93-96](), [Pipeline/DecompilePipeline.cs:200-249]()

## Debug Dumps
If `DecompileOptions.DebugDumpDirectory` is set [DecompileContract.cs:99](), the `Fail` method [Pipeline/DecompilePipeline.cs:200-249]() will write various intermediate artifacts to disk. This includes:
*   The original input binary.
*   SPIR-V snapshots after each major stage (`SpirvAfterFrontend`, `SpirvAfterStructuring`, `SpirvAfterSymbolInjection`).
*   The `SerializedProgramData` symbols.
*   The structuring log.
*   Captured native tool diagnostics.
*   The full exception details.

This comprehensive dumping mechanism allows for offline diagnosis of complex decompilation failures. The `DebugDumpStem` option [DecompileContract.cs:102]() provides a prefix for the dump filenames.

Sources: [Pipeline/DecompilePipeline.cs:200-249](), [DecompileContract.cs:99-102]()

## Key Classes and Enums

*   `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29-30](): The main orchestrator class.
*   `DecompileOptions` [DecompileContract.cs:67-68](): Configuration for the decompilation process, including input format, symbols, shader model, and debug settings.
*   `DecompileResult` [DecompileContract.cs:141-142](): The outcome of a decompilation, containing source code, diagnostics, and intermediate SPIR-V modules.
*   `DecompileStage` [DecompileContract.cs:31-57](): An enum tracking the current stage of the pipeline, used for progress reporting and failure attribution.
*   `ShaderBinaryFormat` [DecompileContract.cs:12-25](): An enum indicating the format of the input shader binary (e.g., DXBC, DXIL, SPIR-V).
*   `SerializedProgramData`: Represents the symbol table provided by the host, crucial for naming and structuring.
*   `SpirvFrontend`: Handles the conversion of various binary formats to SPIR-V.
*   `ScalarBlockVectorizer`: Normalizes SPIR-V constant buffer layouts.
*   `InterstageSlotAssigner`: Assigns unique locations to interstage variables.
*   `ConstantBufferStructurer`: Rewrites flat constant buffers into structured types.
*   `AnonymousMemberNamer`: Provides placeholder names for unnamed members.
*   `ResourceNamePlanner`, `BlockMemberNamePlanner`: Plan names for resources and block members.
*   `DebugNameInjector`: Injects planned names into the SPIR-V module.
*   `EntryPointResolver`: Determines the shader's entry point.
*   `EmitLanguageSelector`: Selects the target emission language (HLSL/GLSL).
*   `EmissionPlan`: Defines how the source code should be emitted.
*   `SpirvCrossDriver`: Interfaces with the `spirv-cross` native library for source emission.

Sources: [Pipeline/DecompilePipeline.cs:29-30](), [DecompileContract.cs:67-68](), [DecompileContract.cs:141-142](), [DecompileContract.cs:31-57](), [DecompileContract.cs:12-25]()

---

# Page: Frontend & Native Conversion

# Frontend & Native Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Frontend/SpirvFrontend.cs](Pipeline/Frontend/SpirvFrontend.cs)
- [Pipeline/Native/DxilSpirvLibrary.cs](Pipeline/Native/DxilSpirvLibrary.cs)
- [Pipeline/Native/NativeLibraryResolver.cs](Pipeline/Native/NativeLibraryResolver.cs)
- [Spirv/Decoration.cs](Spirv/Decoration.cs)

</details>



This page details the initial stages of the decompilation pipeline, focusing on how Ruri.ShaderDecompiler identifies the input shader binary format, converts it into the internal SPIR-V representation, and resolves native library dependencies for this conversion. It covers the `SpirvFrontend`'s role in format detection and orchestrating the conversion, the extraction of DXBC input signatures, and the use of the `dxil-spirv` native library for DXBC/DXIL to SPIR-V conversion, including its library resolution mechanism.

## Format Detection

The decompilation process begins with identifying the format of the input shader binary. This is handled by `ShaderBinaryFormatDetector.Detect()` [Pipeline/Frontend/SpirvFrontend.cs:40](). This method examines the provided byte array to determine if it's DXBC, DXIL, or SPIR-V. Once the format is known, the `SpirvFrontend` class takes over to perform the necessary conversion to SPIR-V.

Sources:
* [Pipeline/Frontend/SpirvFrontend.cs:40]()

## SpirvFrontend

The `SpirvFrontend` [Pipeline/Frontend/SpirvFrontend.cs:19-76]() is the entry point for converting various shader binary formats into a normalized SPIR-V representation. Its primary responsibility is to ensure that all subsequent pipeline stages receive a SPIR-V module, abstracting away the complexities of different input formats.

The `TryConvert` static method [Pipeline/Frontend/SpirvFrontend.cs:28-48]() provides a robust way to attempt conversion, returning `null` on failure and populating an `error` message, which is useful for batch processing where individual failures should not halt the entire operation.

The core conversion logic resides in the `Convert` instance method [Pipeline/Frontend/SpirvFrontend.cs:52-57](), which uses a `switch` statement based on the detected `ShaderBinaryFormat` to dispatch to the appropriate handler:
*   `ShaderBinaryFormat.Dxbc`: Calls `ConvertContainer` [Pipeline/Frontend/SpirvFrontend.cs:54]() with `rawLlvm: false`.
*   `ShaderBinaryFormat.Dxil`: Calls `ConvertContainer` [Pipeline/Frontend/SpirvFrontend.cs:55]() after checking if it's raw LLVM bitcode.
*   `ShaderBinaryFormat.SpirV`: Returns the input binary directly as SPIR-V [Pipeline/Frontend/SpirvFrontend.cs:56]().

After conversion, `SpirvFrontend` also applies a `ScalarBlockVectorizer` transform [Pipeline/Frontend/SpirvFrontend.cs:41]() to normalize constant buffer layouts, ensuring that scalar members are vectorized into `vec4` registers for consistent processing downstream.

### Frontend Data Flow

The following diagram illustrates the data flow through the `SpirvFrontend`:

```mermaid
graph TD
    A[Input Shader Binary (byte[])] --> B{ShaderBinaryFormatDetector.Detect};
    B --> C{ShaderBinaryFormat};
    C -- DXBC --> D[SpirvFrontend.ConvertContainer(Dxbc)];
    C -- DXIL --> E[SpirvFrontend.ConvertContainer(Dxil)];
    C -- SPIR-V --> F[SpirvFrontend.Convert(SpirV)];
    D --> G[DxilSpirvLibrary.Convert];
    E --> G;
    G -- SPIR-V byte[] --> H[ScalarBlockVectorizer.Vectorize];
    F --> H;
    D -- DXBC --> I[DxbcInputSignature.Read];
    I -- InputSignatureElement[] --> J[FrontendOutput];
    H -- SPIR-V byte[] --> J;
    J --> K[Output SPIR-V (byte[]) & InputSignature (IReadOnlyList<InputSignatureElement>)];
```

Sources:
* [Pipeline/Frontend/SpirvFrontend.cs:19-76]()
* [Pipeline/Frontend/SpirvFrontend.cs:28-48]()
* [Pipeline/Frontend/SpirvFrontend.cs:52-57]()
* [Pipeline/Frontend/SpirvFrontend.cs:41]()

## DXBC Input Signatures

For DXBC shaders, the `SpirvFrontend` extracts the input signature alongside the SPIR-V conversion. This is crucial because the conversion process itself only preserves numeric locations for shader inputs, losing the original semantic names. The `DxbcInputSignature.Read(container)` method [Pipeline/Frontend/SpirvFrontend.cs:74]() is responsible for parsing the DXBC container and retrieving these semantic names, which are then included in the `FrontendOutput` [Pipeline/Frontend/SpirvFrontend.cs:6]().

Sources:
* [Pipeline/Frontend/SpirvFrontend.cs:74]()
* [Pipeline/Frontend/SpirvFrontend.cs:6]()

## dxil-spirv Native Conversion

The conversion of DXBC and DXIL binaries to SPIR-V is performed by the `DxilSpirvLibrary` [Pipeline/Native/DxilSpirvLibrary.cs:25-118](), which wraps the `dxil-spirv` C API. This library is a critical component for handling Microsoft's shader formats.

The `Convert` method [Pipeline/Native/DxilSpirvLibrary.cs:50-51]() in `DxilSpirvLibrary` takes the DXIL/DXBC bytes and a flag indicating if it's raw LLVM bitcode. It uses P/Invoke to call the native `dxil_spv_parse_dxil` or `dxil_spv_parse_dxil_blob` functions, followed by `dxil_spv_create_converter` and `dxil_spv_converter_run`.

Key aspects of the `DxilSpirvLibrary` implementation:
*   **In-process conversion**: Avoids shelling out to an external executable, improving performance and reducing overhead [Pipeline/Native/DxilSpirvLibrary.cs:8-10]().
*   **Memory management**: Input bytes are pinned, and remapper callbacks use `[UnmanagedCallersOnly]` for efficiency, avoiding managed allocations and marshalling overhead. A per-call thread allocator context (`dxil_spv_begin_thread_allocator_context`) ensures native scratch memory is bounded [Pipeline/Native/DxilSpirvLibrary.cs:20-23]().
*   **Converter options**: Specific options are set to match the behavior of the `dxil-spirv` reference driver, such as `OPT_SSBO_ALIGNMENT` (set to 1 to prevent issues with directly bound SSBOs), `OPT_SHADER_DEMOTE_TO_HELPER`, and `OPT_MIN_PRECISION_NATIVE_16BIT` [Pipeline/Native/DxilSpirvLibrary.cs:78-88]().
*   **Resource remapping**: All four resource kinds (SRV, UAV, CBV, Sampler) are remapped using `dxil_spv_converter_set_srv_remapper`, `dxil_spv_converter_set_uav_remapper`, `dxil_spv_converter_set_cbv_remapper`, and `dxil_spv_converter_set_sampler_remapper` [Pipeline/Native/DxilSpirvLibrary.cs:101-104](). This ensures that structured/raw SRV and UAV buffers are correctly routed through SSBO storage, addressing issues like "raw 64-bit load-store must be SSBO/UBO/BDA" and enabling proper handling of SM 6.6 bindless references.

The `dxil-spirv` library also captures its own diagnostics, providing detailed error messages if conversion fails [Pipeline/Native/DxilSpirvLibrary.cs:57-58]().

Sources:
* [Pipeline/Native/DxilSpirvLibrary.cs:25-118]()
* [Pipeline/Native/DxilSpirvLibrary.cs:50-51]()
* [Pipeline/Native/DxilSpirvLibrary.cs:8-10]()
* [Pipeline/Native/DxilSpirvLibrary.cs:20-23]()
* [Pipeline/Native/DxilSpirvLibrary.cs:78-88]()
* [Pipeline/Native/DxilSpirvLibrary.cs:101-104]()
* [Pipeline/Native/DxilSpirvLibrary.cs:57-58]()

## Native Library Resolution

The `NativeLibraryResolver` [Pipeline/Native/NativeLibraryResolver.cs:22-95]() is responsible for locating and loading the `dxil-spirv-c-shared.dll` native library. This is crucial for the `DxilSpirvLibrary` to function correctly.

The resolver is registered once per process using `NativeLibrary.SetDllImportResolver` [Pipeline/Native/NativeLibraryResolver.cs:36]() and probes several directories to find the native library:
1.  `runtimes/<rid>/native` within the assembly's directory.
2.  `runtimes/<rid>/native` within the application's base directory.
3.  The assembly's directory itself.
4.  The application's base directory.
5.  A `Tools/` subdirectory within the application's base directory.
6.  Any additional directory provided by the host via `EnsureInitialized` [Pipeline/Native/NativeLibraryResolver.cs:29]().

This search order prioritizes NuGet-restored native libraries to prevent issues with older, incompatible versions that might be present in a `Tools/` directory [Pipeline/Native/NativeLibraryResolver.cs:46-52](). The `Resolve` method [Pipeline/Native/NativeLibraryResolver.cs:80-95]() iterates through these directories, attempting to load the library using `NativeLibrary.TryLoad`.

### Native Library Resolution Flow

```mermaid
graph TD
    A[Application Startup] --> B{NativeLibraryResolver.EnsureInitialized};
    B -- First Call --> C[NativeLibrary.SetDllImportResolver(typeof(NativeLibraryResolver).Assembly, Resolve)];
    C --> D[DefaultDirectories: Calculate Search Paths];
    D -- Paths --> E[searchDirectories (string[])];
    B -- Subsequent Calls / toolsDir --> F[Add toolsDir to searchDirectories if not present];
    G[DxilSpirvLibrary.Convert Call] --> H[P/Invoke to dxil-spirv-c-shared.dll];
    H --> I{NativeLibraryResolver.Resolve(libraryName, assembly, searchPath)};
    I -- Iterate searchDirectories --> J{File.Exists(fullPath) AND NativeLibrary.TryLoad(fullPath)};
    J -- Success --> K[Return handle to loaded library];
    J -- Failure --> L[Return IntPtr.Zero (let default resolver try)];
```

Sources:
* [Pipeline/Native/NativeLibraryResolver.cs:22-95]()
* [Pipeline/Native/NativeLibraryResolver.cs:36]()
* [Pipeline/Native/NativeLibraryResolver.cs:29]()
* [Pipeline/Native/NativeLibraryResolver.cs:46-52]()
* [Pipeline/Native/NativeLibraryResolver.cs:80-95]()

---

# Page: Backend Emission

# Backend Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Backend/EmissionPlan.cs](Pipeline/Backend/EmissionPlan.cs)

</details>



The "Backend Emission" stage of the decompilation pipeline is responsible for translating the processed SPIR-V module into the target high-level shading language (HLSL or GLSL). This involves planning the emission based on various factors derived during earlier pipeline stages and then driving the `spirv-cross` native library to perform the actual source code generation. This page provides a high-level overview of these two main components: the `EmissionPlan` and the `SpirvCrossDriver`.

## Emission Planning and Language Selection

Before `spirv-cross` can generate source code, the system needs to determine specific emission parameters. This includes selecting the target language, identifying how vertex attributes should be declared, and specifying which constant buffer members should have their original names restored. These decisions are encapsulated within the `EmissionPlan` object [Pipeline/Backend/EmissionPlan.cs:39-50]().

The `EmissionPlan` [Pipeline/Backend/EmissionPlan.cs:39-50]() holds crucial information such as the `EmitLanguage` [Pipeline/Backend/EmissionPlan.cs:8-12]() (HLSL or GLSL), a list of `VertexAttributeSemantic` [Pipeline/Backend/EmissionPlan.cs:15]() entries for HLSL vertex shaders, and `FlattenedBlock` [Pipeline/Backend/EmissionPlan.cs:29]() details for HLSL constant buffers. The `EmitLanguageSelector` (not directly shown in provided files but implied by `EmitLanguage` enum) determines the appropriate language based on the shader's characteristics, especially for ray-tracing, mesh, or buffer-device-address modules which might only be expressible in GLSL. The `EntryPointResolver` (not directly shown in provided files but implied by `EntryPoint` property) identifies the primary entry point for the shader.

For details, see [EmissionPlan & Language Selection](#2.3.1).

### Emission Planning Overview

```mermaid
graph TD
    A["SPIR-V Module (Processed)"] --> B("EmissionPlan Creation")
    B --> C{{"EmitLanguageSelector.Select()"}}
    C -- "Determines Language" --> D("EmissionPlan.Language")
    B --> E{{"EntryPointResolver.Resolve()"}}
    E -- "Identifies Entry Point" --> F("EmissionPlan.EntryPoint")
    B --> G("Vertex Attribute Analysis")
    G -- "Generates Semantics" --> H("EmissionPlan.VertexAttributes")
    B --> I("Constant Buffer Structuring Results")
    I -- "Identifies Authored Members" --> J("EmissionPlan.FlattenedBlocks")
    D & F & H & J --> K("Final EmissionPlan Object")
    K --> L("SpirvCrossDriver")

    style A fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Pipeline/Backend/EmissionPlan.cs:8-12](), [Pipeline/Backend/EmissionPlan.cs:15](), [Pipeline/Backend/EmissionPlan.cs:29](), [Pipeline/Backend/EmissionPlan.cs:39-50]()

## SpirvCrossDriver

The `SpirvCrossDriver` is the component that interfaces with the native `spirv-cross` library. It takes the `EmissionPlan` and the processed SPIR-V module as input and orchestrates the actual source code generation. This involves setting up `spirv-cross` options according to the target language (HLSL or GLSL), applying specific transformations like vertex attribute remapping for HLSL, and restoring authored member names in constant buffers.

The driver manages the lifecycle of the native `spirv-cross` instance, passing the SPIR-V binary and the configured options. It then retrieves the generated source code. For HLSL, it also handles the post-processing required to restore original names for constant buffer members that were identified as "authored" in the `FlattenedBlock` [Pipeline/Backend/EmissionPlan.cs:29]() part of the `EmissionPlan`.

For details, see [SpirvCrossDriver](#2.3.2).

### Backend Emission Flow

```mermaid
graph TD
    A["Processed SPIR-V Module"] --> B("SpirvCrossDriver.Decompile()")
    C["EmissionPlan"] --> B
    B --> D("Configure spirv-cross options")
    D -- "HLSL options" --> E("Set HLSL-specific options (e.g., vertex attribute remap, shader model)")
    D -- "GLSL options" --> F("Set GLSL-specific options")
    E --> G("Call native spirv-cross")
    F --> G
    G --> H("Generated Source Code (Raw)")
    H --> I{"Post-process for HLSL?"}
    I -- "Yes (HLSL)" --> J("Restore Authored Member Names (using FlattenedBlock info)")
    I -- "No (GLSL)" --> K("Return Raw Source Code")
    J --> K
    K --> L["Decompiled Shader Source"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Pipeline/Backend/EmissionPlan.cs:29]()

---

# Page: EmissionPlan & Language Selection

# EmissionPlan & Language Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Backend/EmissionPlan.cs](Pipeline/Backend/EmissionPlan.cs)
- [Pipeline/Backend/EmitLanguageSelector.cs](Pipeline/Backend/EmitLanguageSelector.cs)
- [Pipeline/Backend/EntryPointResolver.cs](Pipeline/Backend/EntryPointResolver.cs)

</details>



This page details the `EmissionPlan` class, which encapsulates all decisions required by the backend for source code emission that are not directly derivable from the SPIR-V module itself. It also covers the `EmitLanguageSelector` responsible for determining the target language (HLSL or GLSL) and the `EntryPointResolver` for identifying the correct entry point within a SPIR-V module.

## EmissionPlan

The `EmissionPlan` class [Pipeline/Backend/EmissionPlan.cs:39-50]() serves as a blueprint for the source code emission process. It holds critical information that guides the `SpirvCrossDriver` (covered in 2.3.2. SpirvCrossDriver) in generating the final shader source. This information includes the target `EmitLanguage`, vertex attribute semantics for HLSL, details about flattened constant buffers, the selected entry point, and the target shader model.

```mermaid
classDiagram
    class EmissionPlan {
        +EmitLanguage Language
        +List~VertexAttributeSemantic~ VertexAttributes
        +List~FlattenedBlock~ FlattenedBlocks
        +EntryPointSelection EntryPoint
        +uint ShaderModel
    }
    class EmitLanguage {
        <<enum>>
        Hlsl
        Glsl
    }
    class VertexAttributeSemantic {
        +uint Location
        +string Semantic
    }
    class FlattenedBlock {
        +uint VariableId
        +uint StructTypeId
        +IReadOnlyList~uint~ AuthoredMembers
    }
    class EntryPointSelection {
        +PipelineStage Stage
        +string? Name
        +uint ExecutionModel
    }

    EmissionPlan --> EmitLanguage : "has"
    EmissionPlan --> VertexAttributeSemantic : "contains many"
    EmissionPlan --> FlattenedBlock : "contains many"
    EmissionPlan --> EntryPointSelection : "has one"
```
Title: EmissionPlan Class Diagram
Sources: [Pipeline/Backend/EmissionPlan.cs:39-50]()

### EmitLanguage

The `EmitLanguage` enum [Pipeline/Backend/EmissionPlan.cs:8-12]() specifies whether the shader module should be emitted as HLSL or GLSL. HLSL is the primary target, but GLSL is used for specific cases where the `spirv-cross` HLSL backend lacks support, such as ray-tracing, mesh, or buffer-device-address modules.

Sources: [Pipeline/Backend/EmissionPlan.cs:8-12]()

### VertexAttributeSemantic

The `VertexAttributeSemantic` record struct [Pipeline/Backend/EmissionPlan.cs:15]() defines a single vertex input. It stores the SPIR-V `Location` of the attribute and the D3D `Semantic` string it must declare in HLSL. This is crucial for correctly mapping vertex inputs in HLSL. For GLSL, this list remains empty as GLSL handles vertex locations differently and does not flatten blocks.

Sources: [Pipeline/Backend/EmissionPlan.cs:15]()

### FlattenedBlock

The `FlattenedBlock` record struct [Pipeline/Backend/EmissionPlan.cs:29]() describes a constant buffer that the backend will flatten. Flattening means that every member within the block will be spelled as `<variable>_<member>`. The `AuthoredMembers` list contains the SPIR-V IDs of members whose original names (symbols) were recovered. These members will have their bare symbols restored in the emitted text. Members not in this list will retain the `<variable>_<member>` naming convention, as their names are generated placeholders. This mechanism is specific to HLSL, as GLSL does not flatten blocks.

Sources: [Pipeline/Backend/EmissionPlan.cs:29]()

### EntryPointSelection

The `EntryPointSelection` record struct [Pipeline/Backend/EntryPointResolver.cs:6]() identifies the specific entry point to be emitted. It includes the `PipelineStage` (e.g., vertex, fragment), the optional `Name` of the entry point, and its SPIR-V `ExecutionModel`. The `ExecutionModel` is important for the backend to disambiguate entry points, especially when a module contains multiple.

Sources: [Pipeline/Backend/EntryPointResolver.cs:6]()

## Language Selection

The `EmitLanguageSelector` class [Pipeline/Backend/EmitLanguageSelector.cs:29]() is responsible for determining the appropriate `EmitLanguage` (HLSL or GLSL) for a given SPIR-V module and its entry point. This decision is made early in the pipeline to avoid attempting HLSL emission for modules that are inherently incompatible with the `spirv-cross` HLSL backend.

The selection logic prioritizes HLSL but falls back to GLSL if the module declares features that the `spirv-cross` HLSL backend cannot handle. These features include:

*   **Ray-tracing, task, or mesh execution models**: Their built-ins lack HLSL representation in the backend [Pipeline/Backend/EmitLanguageSelector.cs:43-51]().
*   **Inline ray tracing (ray query)**: This capability, usable from any stage, causes failures deep within constant emission when attempted with the HLSL backend [Pipeline/Backend/EmitLanguageSelector.cs:80-85]().
*   **Physical addressing model (buffer device address)**: The HLSL backend explicitly refuses modules using this model [Pipeline/Backend/EmitLanguageSelector.cs:95-99](). This is a common scenario for ray-traced reflections.

The `Select` method [Pipeline/Backend/EmitLanguageSelector.cs:40]() orchestrates this decision by checking if the `PipelineStage` requires GLSL via `StageNeedsGlsl` [Pipeline/Backend/EmitLanguageSelector.cs:43-51]() or if the SPIR-V binary declares a GLSL-only feature via `DeclaresGlslOnlyFeature` [Pipeline/Backend/EmitLanguageSelector.cs:54-110]().

The `DeclaresGlslOnlyFeature` method [Pipeline/Backend/EmitLanguageSelector.cs:54-110]() performs a lightweight scan of the SPIR-V binary's header section. It directly reads raw words to identify `OpCapability`, `OpExtension`, and `OpMemoryModel` instructions. This scan is optimized to stop as soon as an `OpEntryPoint` is encountered, as all relevant declarations for language selection are guaranteed to appear before the first entry point.

```mermaid
graph TD
    A[Start Language Selection] --> B{EntryPointSelection.Stage requires GLSL?};
    B -- Yes --> C[EmitLanguage.Glsl];
    B -- No --> D{SPIR-V Declares GLSL-Only Feature?};
    D -- Yes --> C;
    D -- No --> E[EmitLanguage.Hlsl];
    C --> F[End Language Selection];
    E --> F;

    subgraph StageNeedsGlsl(Stage Needs GLSL)
        direction LR
        SG1[PipelineStage.RayGeneration] --> SG_OR;
        SG2[PipelineStage.Intersection] --> SG_OR;
        SG3[PipelineStage.AnyHit] --> SG_OR;
        SG4[PipelineStage.ClosestHit] --> SG_OR;
        SG5[PipelineStage.Miss] --> SG_OR;
        SG6[PipelineStage.Callable] --> SG_OR;
        SG7[PipelineStage.Task] --> SG_OR;
        SG8[PipelineStage.Mesh] --> SG_OR;
        SG_OR{Any of these?} --> B_Yes[Yes];
    end

    subgraph DeclaresGlslOnlyFeature(Declares GLSL-Only Feature)
        direction LR
        DF1[Scan SPIR-V Header] --> DF2{OpCapability: RayQueryProvisionalKhr or RayQueryKhr?};
        DF2 -- Yes --> D_Yes[Yes];
        DF2 -- No --> DF3{OpExtension: SPV_KHR_ray_query?};
        DF3 -- Yes --> D_Yes;
        DF3 -- No --> DF4{OpMemoryModel: Not AddressingModelLogical?};
        DF4 -- Yes --> D_Yes;
        DF4 -- No --> DF5{OpEntryPoint encountered?};
        DF5 -- Yes --> D_No[No];
        DF5 -- No --> DF1;
    end
```
Title: EmitLanguageSelector Logic Flow
Sources: [Pipeline/Backend/EmitLanguageSelector.cs:40](), [Pipeline/Backend/EmitLanguageSelector.cs:43-51](), [Pipeline/Backend/EmitLanguageSelector.cs:54-110]()

## EntryPointResolver

The `EntryPointResolver` class [Pipeline/Backend/EntryPointResolver.cs:17]() is responsible for identifying the correct entry point within a SPIR-V module to be used for decompilation. It prioritizes a `preferredName` provided by the engine symbols. If no preferred name is given or found, it falls back to the first entry point declared in the module.

The `Resolve` method [Pipeline/Backend/EntryPointResolver.cs:18-44]() parses the SPIR-V module using `SpirvModule.Parse` [Pipeline/Backend/EntryPointResolver.cs:20]() and iterates through its instructions. It specifically looks for `OpEntryPoint` instructions [Pipeline/Backend/EntryPointResolver.cs:24](). For each `OpEntryPoint`, it extracts the `execution-model` and the entry point `name`. It then creates an `EntryPointSelection` object [Pipeline/Backend/EntryPointResolver.cs:33]() using `ShaderStageClassifier.FromExecutionModel` to determine the `PipelineStage`.

If a `preferredName` is provided and matches an entry point's name, that `EntryPointSelection` is immediately returned [Pipeline/Backend/EntryPointResolver.cs:37-39](). Otherwise, the first encountered entry point is stored and returned if no preferred name match is found. If no entry points are found at all, a default `EntryPointSelection` with `PipelineStage.Unknown` is returned [Pipeline/Backend/EntryPointResolver.cs:42-44]().

```mermaid
graph TD
    A[Start EntryPointResolver.Resolve] --> B{SpirvModule.Parse(spirv)};
    B --> C{Initialize first = null};
    C --> D{Iterate SpirvModule.Instructions};
    D -- For each instruction --> E{Is OpEntryPoint and valid?};
    E -- No --> D;
    E -- Yes --> F[Extract execution-model and name];
    F --> G[Create EntryPointSelection candidate];
    G --> H{Is first null?};
    H -- Yes --> I[Set first = candidate];
    H -- No --> J[Continue];
    I --> J;
    J --> K{preferredName is not null/empty AND name matches preferredName?};
    K -- Yes --> L[Return candidate];
    K -- No --> D;
    D -- End of instructions --> M{Is first null?};
    M -- Yes --> N[Return new EntryPointSelection(Unknown, preferredName, 0)];
    M -- No --> O[Return first];
```
Title: EntryPointResolver Logic Flow
Sources: [Pipeline/Backend/EntryPointResolver.cs:18-44](), [Pipeline/Backend/EntryPointResolver.cs:20](), [Pipeline/Backend/EntryPointResolver.cs:24](), [Pipeline/Backend/EntryPointResolver.cs:33](), [Pipeline/Backend/EntryPointResolver.cs:37-39](), [Pipeline/Backend/EntryPointResolver.cs:42-44]()

---

# Page: SpirvCrossDriver

# SpirvCrossDriver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Backend/SpirvCrossDriver.cs](Pipeline/Backend/SpirvCrossDriver.cs)

</details>



The `SpirvCrossDriver` [Pipeline/Backend/SpirvCrossDriver.cs:24-24]() class is responsible for orchestrating the native `spirv-cross` library to convert SPIR-V bytecode into human-readable HLSL or GLSL source code. It acts as a bridge between the internal `Ruri.ShaderDecompiler` representation and the `spirv-cross` C ABI, configuring the compilation process based on an `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:11-12]() rather than patching the output afterward.

The driver's primary role is to supply `spirv-cross` with information that cannot be directly expressed within the SPIR-V module itself, such as vertex input semantics and backend-specific compilation options. It also handles the restoration of authored member names in HLSL output, which `spirv-cross` might otherwise flatten.

## Spirv-Cross Lifecycle

The `Emit` method [Pipeline/Backend/SpirvCrossDriver.cs:37-134]() encapsulates the entire lifecycle of interacting with the `spirv-cross` native library. This involves creating a context, parsing the SPIR-V, creating a compiler instance, configuring compiler options, and finally compiling the SPIR-V into source code.

The process is as follows:

1.  **Context Creation**: A `spvc_context` is created using `Api.ContextCreate` [Pipeline/Backend/SpirvCrossDriver.cs:51-53](). This context manages all subsequent `spirv-cross` operations.
2.  **SPIR-V Parsing**: The input SPIR-V bytecode (`ReadOnlySpan<byte> spirv`) is parsed into a `spvc_parsed_ir` using `Api.ContextParseSpirv` [Pipeline/Backend/SpirvCrossDriver.cs:59-64]().
3.  **Compiler Creation**: A `spvc_compiler` is instantiated from the parsed IR, specifying either `CrossBackend.Hlsl` or `CrossBackend.Glsl` based on the `EmissionPlan.Language` [Pipeline/Backend/SpirvCrossDriver.cs:67-71]().
4.  **Compiler Options Configuration**:
    *   A `spvc_compiler_options` object is created [Pipeline/Backend/SpirvCrossDriver.cs:81-84]().
    *   For HLSL, `HlslShaderModel` is set from `plan.ShaderModel` [Pipeline/Backend/SpirvCrossDriver.cs:89-89]() and `ForceZeroInitializedVariables` is enabled [Pipeline/Backend/SpirvCrossDriver.cs:90-90]().
    *   For GLSL, `GlslVersion` is set to `VulkanGlslVersion` (460) [Pipeline/Backend/SpirvCrossDriver.cs:94-94]() and `GlslVulkanSemantics` is enabled [Pipeline/Backend/SpirvCrossDriver.cs:95-95]().
    *   These options are then installed into the compiler [Pipeline/Backend/SpirvCrossDriver.cs:98-101]().
5.  **Entry Point Setting**: If the `EmissionPlan` specifies an entry point name, it is set on the compiler using `Api.CompilerSetEntryPoint` [Pipeline/Backend/SpirvCrossDriver.cs:103-106]().
6.  **Compilation**: The `Api.CompilerCompile` function is called to generate the source code [Pipeline/Backend/SpirvCrossDriver.cs:108-111]().
7.  **Error Handling**: Throughout the process, `Fail` [Pipeline/Backend/SpirvCrossDriver.cs:151-158]() is called to capture any `spirv-cross` error messages.
8.  **Context Destruction**: Finally, the `spvc_context` is destroyed in a `finally` block to release native resources [Pipeline/Backend/SpirvCrossDriver.cs:129-133]().

```mermaid
graph TD
    A[SpirvCrossDriver.Emit(spirv, plan)] --> B{ContextCreate};
    B -- Success --> C{ContextParseSpirv};
    C -- Success --> D{ContextCreateCompiler};
    D -- Success --> E{Configure Compiler Options};
    E --> F{AddVertexAttributeRemap (HLSL only)};
    F --> G{Set Entry Point};
    G --> H{CompilerCompile};
    H -- Success --> I[Marshal.PtrToStringUTF8];
    I --> J{RestoreAuthoredMembers (HLSL only)};
    J -- Success --> K[Return Generated Source];
    B -- Failure --> L[Fail(context)];
    C -- Failure --> L;
    D -- Failure --> L;
    E -- Failure --> L;
    H -- Failure --> L;
    J -- Failure --> L;
    L --> M[Set LastFailure];
    M --> N[Return null];
    K --> O[ContextDestroy];
    N --> O;
```
**Diagram: SpirvCrossDriver.Emit Workflow**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:37-134]()

## HLSL/GLSL Options

The `SpirvCrossDriver` configures `spirv-cross` with specific options depending on the target language specified in the `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:87-96]().

### HLSL Options

For HLSL, the following options are set:
*   `CompilerOption.HlslShaderModel`: Set to the `plan.ShaderModel` [Pipeline/Backend/SpirvCrossDriver.cs:89-89]().
*   `CompilerOption.ForceZeroInitializedVariables`: Enabled to ensure variables are zero-initialized [Pipeline/Backend/SpirvCrossDriver.cs:90-90]().

### GLSL Options

For GLSL, the driver targets a modern Vulkan-compatible GLSL version:
*   `CompilerOption.GlslVersion`: Set to `VulkanGlslVersion` (460) [Pipeline/Backend/SpirvCrossDriver.cs:94-94](). This ensures compatibility with advanced features like ray tracing and buffer device addresses.
*   `CompilerOption.GlslVulkanSemantics`: Enabled to ensure Vulkan semantics are used [Pipeline/Backend/SpirvCrossDriver.cs:95-95]().

Sources: [Pipeline/Backend/SpirvCrossDriver.cs:87-96]()

## Vertex Attribute Remap

When targeting HLSL, `spirv-cross` needs to be informed about the mapping of vertex input locations to their corresponding HLSL semantics. This is crucial for correct vertex shader input declaration.

The `AddVertexAttributeRemap` method [Pipeline/Backend/SpirvCrossDriver.cs:137-149]() iterates through the `plan.VertexAttributes` [Pipeline/Backend/SpirvCrossDriver.cs:75-78]() and for each `VertexAttributeSemantic`:
1.  It converts the `Semantic` string to a null-terminated byte array [Pipeline/Backend/SpirvCrossDriver.cs:139-142]().
2.  It creates an `HlslVertexAttributeRemap` entry with the `Location` and the prepared `Semantic` [Pipeline/Backend/SpirvCrossDriver.cs:144-144]().
3.  It calls `Api.CompilerHlslAddVertexAttributeRemap` [Pipeline/Backend/SpirvCrossDriver.cs:145-145]() to register this mapping with the `spirv-cross` compiler.

```mermaid
graph TD
    A[SpirvCrossDriver.Emit] --> B{Is HLSL?};
    B -- Yes --> C[Loop through plan.VertexAttributes];
    C --> D[For each VertexAttributeSemantic attribute];
    D --> E[Convert attribute.Semantic to byte* name];
    E --> F[Create HlslVertexAttributeRemap {Location, Semantic = name}];
    F --> G[Api.CompilerHlslAddVertexAttributeRemap(compiler, &entry, 1)];
    G --> C;
    C -- End Loop --> H[Continue Compilation];
    B -- No --> H;
```
**Diagram: Vertex Attribute Remapping for HLSL**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:75-78](), [Pipeline/Backend/SpirvCrossDriver.cs:137-149]()

## Authored Member Restoration

A significant challenge with `spirv-cross`'s HLSL backend is its tendency to flatten constant buffer members into a `<variable>_<member>` naming scheme, which can break Unity's property binding. The `RestoreAuthoredMembers` method [Pipeline/Backend/SpirvCrossDriver.cs:174-266]() addresses this by replacing these flattened identifiers with their original authored names.

The process involves:
1.  Iterating through `FlattenedBlock`s in the `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:174-179]().
2.  For each block, it retrieves the `spirv-cross` generated name for the block variable using `Api.CompilerGetUndecoratedStructMemberName` [Pipeline/Backend/SpirvCrossDriver.cs:200-200]().
3.  It then iterates through each `AuthoredMember` within the block [Pipeline/Backend/SpirvCrossDriver.cs:203-203]().
4.  For each member, it constructs the expected `spirv-cross` flattened identifier by joining the variable name and the member name with an underscore, collapsing multiple underscores [Pipeline/Backend/SpirvCrossDriver.cs:206-210]().
5.  It performs a token-based replacement in the generated HLSL source code, replacing the `spirv-cross` flattened identifier with the `AuthoredMember.Name` [Pipeline/Backend/SpirvCrossDriver.cs:212-240]().
6.  A critical aspect is the validation: if a planned member's joined identifier is not found in the generated text, it indicates that Unity would not be able to bind that property. In such cases, the method returns an error message, preventing the generation of a potentially broken shader [Pipeline/Backend/SpirvCrossDriver.cs:242-247](). This ensures that any naming path issues are caught early.

```mermaid
graph TD
    A[SpirvCrossDriver.Emit] --> B{Is HLSL?};
    B -- Yes --> C[RestoreAuthoredMembers(compiler, ref text, plan.FlattenedBlocks)];
    C --> D{Loop through FlattenedBlock blocks};
    D --> E[Get spirv-cross variable name for block];
    E --> F{Loop through AuthoredMember members in block};
    F --> G[Construct expected spirv-cross flattened identifier: var_name_member_name];
    G --> H[Search and Replace flattened identifier with AuthoredMember.Name in text];
    H -- Not Found --> I[Return Error: Member not found in output];
    H -- Found --> F;
    F -- End Loop --> D;
    D -- End Loop --> J[Return null (success) or error string];
    B -- No --> K[Skip RestoreAuthoredMembers];
```
**Diagram: Authored Member Restoration Workflow**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:174-266]()

---

# Page: Batch Decompilation & Concurrency

# Batch Decompilation & Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Batching/CpuAdmissionGate.cs](Pipeline/Batching/CpuAdmissionGate.cs)
- [Pipeline/Batching/ShaderDecompileBatch.cs](Pipeline/Batching/ShaderDecompileBatch.cs)

</details>



This page details the implementation of batch shader decompilation, focusing on the `ShaderDecompileBatch` worker pool and the `CpuAdmissionGate` for CPU-aware throttling. It explains how multiple decompilation requests are processed concurrently while managing system resource usage.

## ShaderDecompileBatch Worker Pool

The `ShaderDecompileBatch` static class [Pipeline/Batching/ShaderDecompileBatch.cs:18-117]() is responsible for orchestrating the parallel decompilation of multiple shaders. It utilizes a worker pool pattern to distribute the workload and a `BlockingCollection` [Pipeline/Batching/ShaderDecompileBatch.cs:32-37]() to manage the queue of decompilation requests.

Each worker in the pool operates independently, owning its own instance of `ShaderDecompiler` [Pipeline/Batching/ShaderDecompileBatch.cs:65](). This is crucial because `ShaderDecompiler` instances maintain per-call state (e.g., structuring logs, native diagnostics, resolved block names), and sharing them across threads would lead to data corruption and incorrect diagnostics [Pipeline/Batching/ShaderDecompileBatch.cs:8-12]().

The work is pulled from a single `BlockingCollection<int>` [Pipeline/Batching/ShaderDecompileBatch.cs:32]() rather than being partitioned upfront. This dynamic work distribution is essential because the time required to decompile individual shaders can vary significantly. A static partition would risk leaving many workers idle if one worker gets stuck with a particularly complex shader [Pipeline/Batching/ShaderDecompileBatch.cs:13-16]().

The `Run` method [Pipeline/Batching/ShaderDecompileBatch.cs:20-55]() initializes the worker pool. It determines the `workerCount` based on `maxConcurrency` or the number of processor cores [Pipeline/Batching/ShaderDecompileBatch.cs:29-30](). It then creates a `BlockingCollection` to hold the indices of the requests and starts `workerCount` number of `Task`s, each running the `Work` method [Pipeline/Batching/ShaderDecompileBatch.cs:41-45]().

The `Work` method [Pipeline/Batching/ShaderDecompileBatch.cs:57-116]() is executed by each worker. It continuously attempts to take an index from the `queue` [Pipeline/Batching/ShaderDecompileBatch.cs:72](). If successful, it acquires a slot from the `CpuAdmissionGate` [Pipeline/Batching/ShaderDecompileBatch.cs:86]() before performing the decompilation using its private `ShaderDecompiler` instance [Pipeline/Batching/ShaderDecompileBatch.cs:95-96](). Any exceptions during decompilation are caught, and a `DecompileResult` indicating failure is returned, preventing a single problematic shader from crashing the entire batch [Pipeline/Batching/ShaderDecompileBatch.cs:97-107](). Finally, the result is stored, and progress is reported via the `onProgress` callback [Pipeline/Batching/ShaderDecompileBatch.cs:113-114]().

### ShaderDecompileBatch Data Flow

```mermaid
graph TD
    A[ShaderDecompileBatch.Run] --> B{Determine workerCount}
    B --> C[Initialize BlockingCollection<int> 'queue']
    C --> D[Populate 'queue' with request indices]
    D --> E[Create CpuAdmissionGate]
    E --> F{Loop workerCount times}
    F --> G[Start Task: ShaderDecompileBatch.Work]
    G --> H[ShaderDecompiler instance per worker]
    H --> I{Worker loop: !cancellationToken.IsCancellationRequested}
    I --> J[queue.TryTake(index)]
    J -- Success --> K[gate.Acquire()]
    K -- Success --> L[decompiler.Decompile(binary, options)]
    L -- Success --> M[Store DecompileResult]
    L -- Exception --> N[Create Error DecompileResult]
    M --> O[gate.Release()]
    N --> O
    O --> P[onProgress?.Invoke(index, result)]
    P --> I
    J -- Failure (queue drained/canceled) --> Q[Worker exits]
    K -- Failure (canceled) --> Q
    F --> R[Task.WaitAll(workers)]
    R --> S[Dispose queue]
```
Sources:
- [Pipeline/Batching/ShaderDecompileBatch.cs:1-117]()

## CpuAdmissionGate CPU-aware Throttling

The `CpuAdmissionGate` class [Pipeline/Batching/CpuAdmissionGate.cs:21-198]() provides CPU-aware throttling for batch operations. Its primary purpose is to control the number of concurrent decompilation tasks to prevent the batch process from monopolizing system resources, especially on Windows where CPU usage can be sampled. On other operating systems, the gate simply opens to its maximum allowed concurrency [Pipeline/Batching/CpuAdmissionGate.cs:17-19]().

Instead of a fixed concurrency, the `CpuAdmissionGate` uses an admission-gated approach. It starts with an initial allowance and dynamically increases it if the system CPU usage remains below a specified `_cpuCapPercent` [Pipeline/Batching/CpuAdmissionGate.cs:9-12](). The allowance never shrinks, as jobs already running cannot be stopped [Pipeline/Batching/CpuAdmissionGate.cs:12-15](). This strategy ensures that the batch process is responsive to system load, starting conservatively and scaling up as resources become available.

### Key Components and Logic

*   **Constructor** [Pipeline/Batching/CpuAdmissionGate.cs:35-48](): Initializes the gate with a `ceiling` (maximum allowed concurrency) and `cpuCapPercent`. It calculates an initial `_allowed` concurrency based on the `cpuCapPercent` of the `ceiling` [Pipeline/Batching/CpuAdmissionGate.cs:40-42](). It also sets up a `_monitorCts` (CancellationTokenSource) and starts a `_monitor` `Task` that runs the `MonitorLoop` [Pipeline/Batching/CpuAdmissionGate.cs:46-47]().
*   **`Acquire`** [Pipeline/Batching/CpuAdmissionGate.cs:57-73](): This method is called by workers to request a slot. It blocks until `_inFlight` (currently running jobs) is less than `_allowed` (the current concurrency limit). If the `cancellationToken` is requested while waiting, it returns `false` [Pipeline/Batching/CpuAdmissionGate.cs:60-68](). Once a slot is acquired, `_inFlight` is incremented [Pipeline/Batching/CpuAdmissionGate.cs:70]().
*   **`Release`** [Pipeline/Batching/CpuAdmissionGate.cs:75-85](): Called by workers when a job completes. It decrements `_inFlight` and uses `Monitor.PulseAll` to notify any waiting workers that a slot has become free [Pipeline/Batching/CpuAdmissionGate.cs:78-83]().
*   **`MonitorLoop`** [Pipeline/Batching/CpuAdmissionGate.cs:108-159](): This method runs in a separate `Task` and periodically samples system CPU usage.
    *   It first attempts to get a baseline CPU time sample [Pipeline/Batching/CpuAdmissionGate.cs:112-116](). If sampling fails (e.g., not on Windows), it calls `OpenFully()` [Pipeline/Batching/CpuAdmissionGate.cs:114-115](), allowing maximum concurrency.
    *   It waits for `SampleIntervalMs` (750ms) using `cancellationToken.WaitHandle.WaitOne` [Pipeline/Batching/CpuAdmissionGate.cs:123-127](), which avoids `OperationCanceledException` noise.
    *   It samples CPU times using `TrySampleCpuTimes` [Pipeline/Batching/CpuAdmissionGate.cs:132]().
    *   It calculates the CPU `usage` percentage [Pipeline/Batching/CpuAdmissionGate.cs:150-151]().
    *   If the `usage` is below `_cpuCapPercent`, it calls `GrantOneMore()` [Pipeline/Batching/CpuAdmissionGate.cs:152-154]() to increase the `_allowed` concurrency.
    *   If the usage is at or above the cap, the allowance remains unchanged, effectively pausing the admission of new jobs until the load drops [Pipeline/Batching/CpuAdmissionGate.cs:157-158]().
*   **`TrySampleCpuTimes`** [Pipeline/Batching/CpuAdmissionGate.cs:161-180](): This private helper method uses `GetSystemTimes` via P/Invoke [Pipeline/Batching/CpuAdmissionGate.cs:182-183]() to retrieve system idle, kernel, and user times. This functionality is specific to Windows [Pipeline/Batching/CpuAdmissionGate.cs:167-169]().

### CpuAdmissionGate Interaction

```mermaid
graph TD
    A[ShaderDecompileBatch.Run] --> B[new CpuAdmissionGate(ceiling, cpuCapPercent, cancellationToken)]
    B --> C[CpuAdmissionGate Constructor]
    C --> D[Initialize _allowed, _ceiling, _cpuCapPercent]
    C --> E[Start _monitor Task: MonitorLoop]

    subgraph Worker Thread (ShaderDecompileBatch.Work)
        F[Worker Loop] --> G[gate.Acquire(cancellationToken)]
        G -- Blocks if _inFlight >= _allowed --> H{Wait on _lock}
        H -- Canceled --> I[Return false]
        H -- Slot available / Pulsed --> J[_inFlight++]
        J --> K[Decompile Shader]
        K --> L[gate.Release()]
        L --> M[_inFlight--]
        M --> N[Monitor.PulseAll(_lock)]
        N --> F
    end

    subgraph Monitor Thread (MonitorLoop)
        O[Monitor Loop] --> P{TrySampleCpuTimes}
        P -- Success (Windows) --> Q[Calculate CPU Usage]
        Q -- Usage < _cpuCapPercent --> R[GrantOneMore()]
        R --> S[_allowed++]
        S --> T[Monitor.PulseAll(_lock)]
        T --> U[Wait SampleIntervalMs]
        U --> O
        P -- Failure (Not Windows) --> V[OpenFully()]
        V --> W[_allowed = _ceiling]
        W --> X[Monitor.PulseAll(_lock)]
        X --> Y[Monitor Loop Exits]
    end
```
Sources:
- [Pipeline/Batching/CpuAdmissionGate.cs:1-198]()
- [Pipeline/Batching/ShaderDecompileBatch.cs:39]()
- [Pipeline/Batching/ShaderDecompileBatch.cs:86-89]()
- [Pipeline/Batching/ShaderDecompileBatch.cs:110]()

---

# Page: SPIR-V Infrastructure

# SPIR-V Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Spirv/SpirvModule.cs](Spirv/SpirvModule.cs)

</details>



This page provides a high-level overview of the SPIR-V infrastructure within Ruri.ShaderDecompiler. It covers the core module representation, the analysis passes that extract information from the module, and the transform passes that modify it. These components are fundamental to processing and decompiling SPIR-V binaries into human-readable shader languages.

The SPIR-V infrastructure is designed to be efficient and robust, handling various forms of SPIR-V input and preparing it for subsequent decompilation stages. It focuses on a data-oriented approach for module representation and mutation, enabling complex transformations while maintaining performance.

## Module Model & Opcode Tables

The `SpirvModule` class [Spirv/SpirvModule.cs:46-46]() is the central data structure for representing a SPIR-V binary. It employs a chunked word arena and instruction handles to efficiently store and manipulate SPIR-V instructions. This design allows for in-place modifications and efficient allocation of new instruction words without invalidating existing references. The `SpirvInstruction` struct [Spirv/SpirvModule.cs:109-109]() acts as a handle, pointing to a specific instruction within the module's word chunks.

The module model is complemented by opcode tables, which provide metadata about each SPIR-V operation. These tables, such as `SpvOpCode` [Spirv/SpirvModule.cs:102-102](), are crucial for parsing, validating, and manipulating instructions. They define the structure and semantics of each opcode, including its word count and operand types.

For details, see [Module Model & Opcode Tables](#3.1).

### SpirvModule Architecture

```mermaid
graph TD
    A[SpirvModule] --> B{_chunks: List<uint[]>};
    A --> C{Instructions: List<SpirvInstruction>};
    A --> D[Header: uint[]];
    B --> E[Chunk 0: Original Words];
    B --> F[Chunk N: Overflow Words];
    C --> G[SpirvInstruction Handle];
    G --> H[OpCode];
    G --> I[Chunk Index];
    G --> J[Start Offset];
    G --> K[Length];

    subgraph "SpirvModule.Parse()"
        P[Parse(byte[] bytes)] --> Q{Read Header};
        Q --> R{Populate Instructions List};
        R --> S{ObserveResultId};
    end

    subgraph "SpirvModule.ToBytes()"
        T[ToBytes()] --> U{Calculate Total Size};
        U --> V{Copy Header};
        V --> W{Iterate Instructions};
        W --> X{Reconstruct Word 0};
        X --> Y{Copy Instruction Words};
    end

    subgraph "SpirvModule.AllocateId()"
        Z[AllocateId()] --> AA{Calculate nextId};
        AA --> BB{Update Header[IdBoundWord]};
        AA --> CC{Update _maxResultId};
    end
```
Sources: [Spirv/SpirvModule.cs:46-432]()

## Module Analysis

Before transformations can be applied, the SPIR-V module needs to be analyzed to understand its structure and dependencies. The `Spirv/Analysis` namespace contains various helpers for this purpose. Key components include `ModuleShape` and `ResultIdTable`.

`ModuleShape` provides a comprehensive view of the module's layout, identifying different sections like capabilities, extensions, debug information, annotations, types, constants, and functions. This structural understanding is vital for navigating the module and applying targeted transformations. `ResultIdTable` maps SPIR-V result IDs to their corresponding `SpirvInstruction` instances, enabling efficient lookup and traversal of the instruction graph. These analysis tools are heavily utilized by subsequent transform passes to make informed decisions about module modifications.

For details, see [Module Analysis](#3.2).

## Layout & Interstage Transforms

The SPIR-V infrastructure includes several transform passes designed to normalize and optimize the module's layout. Two prominent examples are `ScalarBlockVectorizer` and `InterstageSlotAssigner`.

`ScalarBlockVectorizer` addresses the common issue of scalar members within SPIR-V blocks (like uniform buffers or push constants) that might need to be normalized to `float4` vectors for compatibility with certain hardware or APIs. This transform ensures consistent data alignment and access patterns. `InterstageSlotAssigner` is responsible for packing interstage variables (e.g., vertex shader outputs and fragment shader inputs) into optimal locations, reducing register pressure and improving performance. These transforms are crucial for preparing the SPIR-V module for efficient execution and correct interpretation by target graphics APIs.

For details, see [Layout & Interstage Transforms](#3.3).

## Constant Buffer Structuring

The `Spirv/ConstantBuffers` subsystem is a significant part of the SPIR-V infrastructure, dedicated to rebuilding flat constant buffers into typed structs. SPIR-V often represents constant buffers as flat arrays of bytes, which can be difficult to decompile into meaningful HLSL or GLSL structs. This subsystem analyzes memory access patterns and type information to reconstruct the original struct definitions.

This process involves several stages, including identifying access chains, determining member types, and ultimately generating a structured representation of the constant buffer. The goal is to produce decompiled code that closely resembles the original authored shader, improving readability and maintainability.

For details, see [Constant Buffer Structuring](#3.4).

## Symbol Injection into SPIR-V

The final stage of the SPIR-V infrastructure involves injecting symbolic information back into the module. This is critical for generating human-readable decompiled code. Components like `BindingScanner`, `DescriptorBindingInfo`, `AnonymousMemberNamer`, and `DebugNameInjector` work together to achieve this.

`BindingScanner` and `DescriptorBindingInfo` identify and categorize descriptor bindings, providing context for resource access. `AnonymousMemberNamer` assigns meaningful names to members of structs that might otherwise be anonymous, while `DebugNameInjector` applies debug names to various SPIR-V entities. These processes ensure that the decompiled output includes relevant names for variables, functions, and types, making the code much easier to understand and debug.

For details, see [Symbol Injection into SPIR-V](#3.5).

---

# Page: Module Model & Opcode Tables

# Module Model & Opcode Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Native/NativeLibraryResolver.cs](Pipeline/Native/NativeLibraryResolver.cs)
- [Spirv/Decoration.cs](Spirv/Decoration.cs)
- [Spirv/SpirvModule.cs](Spirv/SpirvModule.cs)
- [Spirv/SpvInstructionTraits.cs](Spirv/SpvInstructionTraits.cs)
- [Spirv/SpvOpCode.cs](Spirv/SpvOpCode.cs)
- [Spirv/StorageClass.cs](Spirv/StorageClass.cs)

</details>



This page details the core SPIR-V module representation within `Ruri.ShaderDecompiler`, focusing on the `SpirvModule` class, the `SpvOpCode` and `SpvInstructionTraits` tables, and the `Decoration` and `StorageClass` constants. These components form the foundational layer for parsing, manipulating, and analyzing SPIR-V bytecode.

## SpirvModule: The SPIR-V Module Representation

The `SpirvModule` class is the central data structure for representing a parsed SPIR-V shader module. It provides a memory-efficient, mutable representation of the SPIR-V binary, designed for high-performance transformations.

### Storage Model

`SpirvModule` employs a chunked word arena for storing the raw SPIR-V words. This design optimizes for both initial parsing and subsequent modifications:
*   **Initial Parse**: The entire input binary's words are copied verbatim into the first chunk, minimizing allocations and copies. [Spirv/SpirvModule.cs:93-95]()
*   **Overflow Chunks**: For instructions that grow in size during transformations, new words are allocated from append-only overflow chunks. This ensures that `Span<uint>` references to existing instruction words remain valid even when other instructions are resized. [Spirv/SpirvModule.cs:18-21]()
*   **`SpirvInstruction` as Handle**: Instead of owning its own `uint[]`, `SpirvInstruction` acts as a handle, storing `(chunk, start, length)` information along with its opcode. This allows for zero-allocation operand reading via `Span<uint>` during module walks. [Spirv/SpirvModule.cs:13-16]()

### Mutation Model

The `SpirvModule` supports various mutation operations:
*   **`Nop()`**: Shrinks an instruction in place to a length of 1 (an `OpNop`). This is a free operation as it only modifies the instruction's metadata, not the underlying storage. [Spirv/SpirvModule.cs:28]()
*   **`SetWords()`**: For instructions that change length, if the new length is the same, the words are rewritten in place. If the new length is longer, a fresh arena slice is allocated, and the old storage is abandoned. Abandoned words are not emitted during serialization. [Spirv/SpirvModule.cs:29-32]()
*   **Inserts**: Instructions can be inserted into the `Instructions` list at specific section anchors, such as for decorations or debug information. [Spirv/SpirvModule.cs:33-35]()

### Key Properties and Methods

*   **`MagicNumber`**: The SPIR-V module magic number (`0x07230203`). [Spirv/SpirvModule.cs:49]()
*   **`Header`**: An array of `uint` representing the SPIR-V module header (magic, version, generator, id bound, reserved). [Spirv/SpirvModule.cs:64]()
*   **`Instructions`**: A `List<SpirvInstruction>` holding all instructions in the module. [Spirv/SpirvModule.cs:68]()
*   **`Parse(ReadOnlySpan<byte> bytes)`**: Static method to parse a byte array into a `SpirvModule`. It validates the magic number and populates the `Header` and `Instructions` list. [Spirv/SpirvModule.cs:74-114]()
*   **`ToBytes()`**: Serializes the `SpirvModule` back into a byte array. It reconstructs the instruction word 0 (opcode and word count) from the `SpirvInstruction`'s `OpCode` and `Length` properties, ensuring correctness even after modifications. [Spirv/SpirvModule.cs:118-145]()
*   **`AllocateId()`**: Allocates a new unique result ID, ensuring it is greater than the current maximum result ID and updating the module's ID bound in the header. [Spirv/SpirvModule.cs:152-161]()

### SpirvModule Internal Structure

The following diagram illustrates the internal structure of the `SpirvModule` and its relationship with `SpirvInstruction` and the underlying word storage.

```mermaid
classDiagram
    class SpirvModule {
        -List<uint[]> _chunks
        -int _tailChunk
        -int _tailUsed
        -uint _maxResultId
        +uint[] Header
        +List<SpirvInstruction> Instructions
        +Parse(byte[] bytes) SpirvModule
        +ToBytes() byte[]
        +AllocateId() uint
    }

    class SpirvInstruction {
        -SpirvModule _module
        -ushort _opCode
        -int _chunk
        -int _start
        -int _length
        +ushort OpCode
        +int Length
        +Span<uint> Words
        +uint ResultId
        +uint ResultTypeId
        +uint GetOperand(int index)
        +SetOperand(int index, uint value)
        +Nop()
        +SetWords(Span<uint> newWords)
    }

    SpirvModule "1" -- "*" SpirvInstruction : "contains"
    SpirvInstruction "1" -- "1" SpirvModule : "references"
    SpirvModule "1" -- "*" uint[] : "_chunks"
    SpirvInstruction "1" -- "1" uint[] : "references chunk"
```
Title: "SpirvModule and SpirvInstruction Relationship"
Sources:
*   [Spirv/SpirvModule.cs:6-45]()
*   [Spirv/SpirvModule.cs:63-68]()
*   [Spirv/SpirvModule.cs:74-114]()
*   [Spirv/SpirvModule.cs:118-145]()
*   [Spirv/SpirvModule.cs:152-161]()

## SpvOpCode: SPIR-V Instruction Opcodes

The `SpvOpCode` static class defines constants for SPIR-V instruction opcodes and provides utility methods for packing and unpacking instruction words.

### Key Features

*   **Opcode Constants**: A comprehensive list of `ushort` constants for various SPIR-V opcodes, categorized for readability (e.g., miscellaneous/debug, types, constants, memory, annotation, composite, image, conversion/arithmetic/bit, control flow, extended debug). [Spirv/SpvOpCode.cs:14-126]()
*   **`IsTypeDeclaration(ushort opCode)`**: A helper method to check if an opcode falls within the contiguous range of type declaration opcodes (`OpTypeVoid` to `OpTypePointer`). This is crucial for identifying the module's type section anchors. [Spirv/SpvOpCode.cs:132-133]()
*   **`GetOpCode(uint instructionWord)`**: Extracts the opcode (low 16 bits) from an instruction's first word. [Spirv/SpvOpCode.cs:136]()
*   **`GetWordCount(uint instructionWord)`**: Extracts the word count (high 16 bits) from an instruction's first word. [Spirv/SpvOpCode.cs:139]()
*   **`MakeInstructionWord(ushort opCode, ushort wordCount)`**: Combines an opcode and word count into a single instruction word. [Spirv/SpvOpCode.cs:141]()

### Opcode Word Structure

```mermaid
graph TD
    A["Instruction Word (uint)"] --> B["High 16 bits: Word Count"]
    A --> C["Low 16 bits: OpCode"]
```
Title: "SPIR-V Instruction Word Structure"
Sources:
*   [Spirv/SpvOpCode.cs:136]()
*   [Spirv/SpvOpCode.cs:139]()
*   [Spirv/SpvOpCode.cs:141]()

## SpvInstructionTraits: Instruction Metadata

The `SpvInstructionTraits` enum and related types provide metadata about SPIR-V instructions, particularly concerning their result ID and type ID layout.

### `SpvResultLayout`

This enum specifies how result IDs and type IDs are laid out in an instruction:
*   `None`: The instruction has no result ID or type ID. [Spirv/SpvInstructionTraits.cs:5]()
*   `Id`: The instruction has a result ID. [Spirv/SpvInstructionTraits.cs:6]()
*   `TypeAndId`: The instruction has both a result type ID and a result ID. [Spirv/SpvInstructionTraits.cs:7]()

### `SpvOperandLayoutOpcode`

This internal enum lists a subset of opcodes that are relevant for operand layout analysis. It's used internally to determine the structure of operands for specific instructions. [Spirv/SpvInstructionTraits.cs:10-243]()

Sources:
*   [Spirv/SpvInstructionTraits.cs:3-8]()
*   [Spirv/SpvInstructionTraits.cs:10-243]()

## Decoration: SPIR-V Decoration IDs

The `Decoration` static class defines constants for SPIR-V decoration IDs. These IDs are used in `OpDecorate` and `OpMemberDecorate` instructions to add metadata to variables, types, and members.

### Key Decoration IDs

*   **`Block`**: Marks a uniform block (cbuffer). [Spirv/Decoration.cs:14]()
*   **`BufferBlock`**: Marks a storage buffer in SPIR-V 1.0 modules. This is crucial for distinguishing SSBOs from uniform buffers before SPIR-V 1.3 introduced `StorageBuffer` storage class. [Spirv/Decoration.cs:16-24]()
*   **`RowMajor` / `ColMajor`**: Specifies matrix packing order. [Spirv/Decoration.cs:26-27]()
*   **`ArrayStride`**: Specifies the stride of an array. [Spirv/Decoration.cs:28]()
*   **`MatrixStride`**: Specifies the stride of a matrix. [Spirv/Decoration.cs:29]()
*   **`BuiltIn`**: Marks a variable as a built-in. [Spirv/Decoration.cs:30]()
*   **`Location`**: Specifies the input/output location. [Spirv/Decoration.cs:31]()
*   **`Component`**: Specifies the first scalar slot a variable occupies within its location. [Spirv/Decoration.cs:34]()
*   **`Binding`**: Specifies the descriptor binding number. [Spirv/Decoration.cs:35]()
*   **`DescriptorSet`**: Specifies the descriptor set number. [Spirv/Decoration.cs:36]()
*   **`Offset`**: Specifies the byte offset of a struct member within its block. [Spirv/Decoration.cs:39]()

Sources:
*   [Spirv/Decoration.cs:3-10]()
*   [Spirv/Decoration.cs:14-41]()

## StorageClass: SPIR-V Storage Classes

The `StorageClass` static class defines constants for SPIR-V storage classes. These are used in `OpTypePointer` and `OpVariable` instructions to specify where a variable resides in memory.

### Key Storage Classes

*   **`UniformConstant`**: For variables in the `UniformConstant` storage class. [Spirv/StorageClass.cs:15]()
*   **`Input`**: For shader input variables. [Spirv/StorageClass.cs:16]()
*   **`Uniform`**: For variables in the `Uniform` storage class. This is critical for identifying constant buffers. [Spirv/StorageClass.cs:17]()
*   **`Output`**: For shader output variables. [Spirv/StorageClass.cs:18]()
*   **`Function`**: For function-local variables. [Spirv/StorageClass.cs:19]()
*   **`StorageBuffer`**: The dedicated storage class for SSBOs introduced in SPIR-V 1.3+. [Spirv/StorageClass.cs:22]()

Sources:
*   [Spirv/StorageClass.cs:3-11]()
*   [Spirv/StorageClass.cs:15-23]()

---

# Page: Module Analysis

# Module Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Spirv/Analysis/ModuleShape.cs](Spirv/Analysis/ModuleShape.cs)
- [Spirv/Analysis/ResultIdTable.cs](Spirv/Analysis/ResultIdTable.cs)

</details>



This page details the core analysis components within the `Ruri.ShaderTools.Spirv.Analysis` namespace, which are crucial for understanding and transforming SPIR-V modules. These helpers, particularly `ModuleShape` and `ResultIdTable`, provide efficient ways to query structural facts about a SPIR-V module, enabling various transform passes to operate effectively without redundant module traversals.

## ModuleShape

The `ModuleShape` class [Spirv/Analysis/ModuleShape.cs:1-142]() is a central component for gathering structural information about a SPIR-V module. It's designed to be built by a single forward pass over the module's instructions, ensuring efficiency. The principle behind `ModuleShape` is that any structural fact needed by a downstream stage should be recorded during this initial walk, preventing multiple, potentially expensive, module traversals.

`ModuleShape` stores various dictionaries mapping SPIR-V IDs to their associated properties or relationships:

*   `SetBindingById`: Maps a decorated ID to its `DescriptorSet` and `Binding` values [Spirv/Analysis/ModuleShape.cs:14-14]().
*   `PointerTypes`: Maps a pointer type ID to its storage class and the ID of the type it points to [Spirv/Analysis/ModuleShape.cs:17-17]().
*   `VariablePointerTypes`: Maps a variable ID to the ID of its pointer type [Spirv/Analysis/ModuleShape.cs:20-20]().
*   `StructMembers`: Maps a struct type ID to an array of its member type IDs, in declaration order [Spirv/Analysis/ModuleShape.cs:23-23]().
*   `VectorShapes`: Maps a vector type ID to its component type ID and component count [Spirv/Analysis/ModuleShape.cs:26-26]().
*   `ArrayTypes`: Maps an array type ID to its element type ID and the ID of the constant representing its length [Spirv/Analysis/ModuleShape.cs:29-29]().
*   `Constants`: Maps an `OpConstant` result ID to its literal `uint` value [Spirv/Analysis/ModuleShape.cs:32-32]().
*   `ArrayStrides`: Maps an array type ID to its `ArrayStride` decoration value [Spirv/Analysis/ModuleShape.cs:35-35]().

### Building the ModuleShape

The `ModuleShape.Build(SpirvModule module)` static method [Spirv/Analysis/ModuleShape.cs:37-80]() performs the single forward pass over the `SpirvModule`'s instructions. It iterates through each instruction and, based on its `OpCode`, populates the various dictionaries within the `ModuleShape` instance.

```csharp
public static ModuleShape Build(SpirvModule module)
{
    var shape = new ModuleShape();
    List<SpirvInstruction> instructions = module.Instructions;

    for (int i = 0; i < instructions.Count; i++)
    {
        SpirvInstruction instruction = instructions[i];
        Span<uint> words = instruction.Words;

        switch (instruction.OpCode)
        {
            case SpvOpCode.OpDecorate when words.Length >= 4:
                shape.RecordDecoration(words[1], words[2], words[3]);
                break;
            // ... other cases for OpTypePointer, OpVariable, OpTypeStruct, etc.
        }
    }
    return shape;
}
```
[Spirv/Analysis/ModuleShape.cs:37-80]()

The `RecordDecoration` private method [Spirv/Analysis/ModuleShape.cs:82-102]() handles `OpDecorate` instructions, specifically extracting `DescriptorSet`, `Binding`, and `ArrayStride` decorations and storing them in the respective dictionaries.

### Key Query Methods

`ModuleShape` provides several helper methods for querying specific structural information:

*   `TryGetVectorShape(uint vectorTypeId, out uint componentTypeId, out uint componentCount)`: Attempts to retrieve the component type and count for a given vector type ID [Spirv/Analysis/ModuleShape.cs:104-116]().
*   `TryGetUniformBlockArrayLength(uint variableId, out int arrayLength)`: Determines if a given variable ID represents a uniform-storage variable whose struct has a single fixed-length array member, as often seen in `dxil-spirv` output for constant buffers. If so, it reports the array's element count [Spirv/Analysis/ModuleShape.cs:124-141]().

#### ModuleShape Construction and Usage
```mermaid
graph TD
    A[SpirvModule] --> B{ModuleShape.Build(module)};
    B --> C{Iterate Instructions};
    C -- OpDecorate --> D[RecordDecoration];
    C -- OpTypePointer --> E[Populate PointerTypes];
    C -- OpVariable --> F[Populate VariablePointerTypes];
    C -- OpTypeStruct --> G[Populate StructMembers];
    C -- OpTypeVector --> H[Populate VectorShapes];
    C -- OpTypeArray --> I[Populate ArrayTypes];
    C -- OpConstant --> J[Populate Constants];
    D -- Decoration.DescriptorSet --> K[SetBindingById];
    D -- Decoration.Binding --> K;
    D -- Decoration.ArrayStride --> L[ArrayStrides];
    K & L & E & F & G & H & I & J --> M[ModuleShape Instance];
    M -- Query --> N[Transforms / Other Analysis];

    subgraph "ModuleShape Internal Dictionaries"
        K["SetBindingById<uint, (int?, int?)>"]
        L["ArrayStrides<uint, uint>"]
        E["PointerTypes<uint, (uint, uint)>"]
        F["VariablePointerTypes<uint, uint>"]
        G["StructMembers<uint, uint[]>"]
        H["VectorShapes<uint, (uint, uint)>"]
        I["ArrayTypes<uint, (uint, uint)>"]
        J["Constants<uint, uint>"]
    end
```
**ModuleShape Construction and Usage**

Sources:
*   [Spirv/Analysis/ModuleShape.cs:1-142]()

## ResultIdTable

The `ResultIdTable` class [Spirv/Analysis/ResultIdTable.cs:1-61]() provides an efficient lookup mechanism for SPIR-V instructions based on their result ID. Its primary purpose is to replace linear scans of the instruction list, which can lead to quadratic performance in scenarios involving frequent lookups within loops.

Instead of searching for an instruction by its result ID every time, `ResultIdTable` pre-builds a direct mapping from result ID to the defining `SpirvInstruction`. This mapping is stored in a flat array, `_definitions`, indexed by the result ID [Spirv/Analysis/ResultIdTable.cs:19-20]().

### Lifetime and Immutability

`ResultIdTable` is designed as a snapshot. It's built at a specific point in a stage and reflects the module's state at that moment. Instructions inserted *after* the table is built are not indexed. This design choice is deliberate: it prevents a stale table from silently providing incorrect information if the module is modified. Any stage that both mutates and queries the module should build a new `ResultIdTable` before its mutation loop and only use it to look up IDs that existed prior to its modifications [Spirv/Analysis/ResultIdTable.cs:10-15]().

### Building the ResultIdTable

The `ResultIdTable.Build(SpirvModule module)` static method [Spirv/Analysis/ResultIdTable.cs:22-51]() constructs the table. It initializes an array `_definitions` with a size equal to `module.IdBound`, which is the exclusive upper limit for all legal result IDs in the module [Spirv/Analysis/ResultIdTable.cs:24-27](). It then iterates through all instructions in the `SpirvModule`:

1.  It skips `OpNop` instructions [Spirv/Analysis/ResultIdTable.cs:33-36]().
2.  It determines if the instruction has a result ID using `SpvInstructionTraits.GetResultIdIndex(instruction)` [Spirv/Analysis/ResultIdTable.cs:37-37]().
3.  If a result ID is found and is within the bounds of the `_definitions` array, the instruction is stored at the corresponding index [Spirv/Analysis/ResultIdTable.cs:43-47]().

### Querying the Table

*   `DefinitionOf(uint id)`: Returns the `SpirvInstruction` that defines the given `id`, or `null` if not found or out of bounds [Spirv/Analysis/ResultIdTable.cs:53-54]().
*   `TryGetDefinition(uint id, out SpirvInstruction definition)`: A `bool` returning version of `DefinitionOf` for more idiomatic C# usage [Spirv/Analysis/ResultIdTable.cs:56-61]().

#### ResultIdTable Construction and Usage
```mermaid
graph TD
    A[SpirvModule] --> B{ResultIdTable.Build(module)};
    B --> C{Initialize _definitions array (size = module.IdBound)};
    C --> D{Iterate module.Instructions};
    D -- For each instruction --> E{Check OpCode != OpNop};
    E -- Yes --> F{GetResultIdIndex};
    F -- Has Result ID --> G{Store instruction in _definitions[id]};
    G --> D;
    D -- End Iteration --> H[ResultIdTable Instance];
    H -- Query DefinitionOf(id) --> I[SpirvInstruction or null];
    H -- Query TryGetDefinition(id, out instruction) --> J[bool and SpirvInstruction];
```
**ResultIdTable Construction and Usage**

Sources:
*   [Spirv/Analysis/ResultIdTable.cs:1-61]()
*   [Spirv/Analysis/ResultIdTable.cs:10-15]()
*   [Spirv/Analysis/ResultIdTable.cs:19-20]()
*   [Spirv/Analysis/ResultIdTable.cs:22-51]()
*   [Spirv/Analysis/ResultIdTable.cs:24-27]()
*   [Spirv/Analysis/ResultIdTable.cs:33-36]()
*   [Spirv/Analysis/ResultIdTable.cs:37-37]()
*   [Spirv/Analysis/ResultIdTable.cs:43-47]()
*   [Spirv/Analysis/ResultIdTable.cs:53-54]()
*   [Spirv/Analysis/ResultIdTable.cs:56-61]()

---

# Page: Layout & Interstage Transforms

# Layout & Interstage Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Spirv/Interstage/InterstageSlotAssigner.cs](Spirv/Interstage/InterstageSlotAssigner.cs)
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs](Spirv/ScalarLayout/ScalarBlockVectorizer.cs)

</details>



This page details two SPIR-V transformation passes: `ScalarBlockVectorizer` and `InterstageSlotAssigner`. The `ScalarBlockVectorizer` normalizes scalar-laid-out constant buffers into a `float4[N]` form, which is crucial for consistent processing by later stages of the decompilation pipeline, especially for symbol injection. The `InterstageSlotAssigner` re-packs interstage variable locations to resolve conflicts that arise from D3D signature packing when translating to HLSL.

## ScalarBlockVectorizer: Scalar-to-Float4 Normalization

The `ScalarBlockVectorizer` pass addresses a specific issue arising from certain legacy-bytecode translation routes. These routes can lower a constant buffer into a single scalar array member, such as `OpTypeStruct { float _m0[4N] }` with `ArrayStride 4` and scalar block layout. This representation is incompatible with HLSL constant buffers, which are `float4`-aligned. If not corrected, this can lead to source emission failures, fallback to GLSL, and the loss of constant-buffer names during symbol injection.

The `Vectorize` method [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:40-71]() is the entry point for this transformation. It first parses the SPIR-V module and then performs a `ScalarBlockSurvey` [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:54]() to identify scalar-laid-out constant buffer members. If no such members are found, the module is returned unchanged [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:55-57]().

The transformation proceeds in three main phases:

1.  **Widen Member Types**: The `WidenMemberTypes` method [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:75-95]() transforms scalar arrays (e.g., `float[4N]`) into `float4[N]` arrays. It identifies the `scalarArrayId` for each scalar member [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:84](), calculates the new `vec4Length` [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:87](), and then uses `SpirvTypeInterner` to create a new `vec4ArrayId` with a `Vec4ArrayStride` of 16 [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:88](). Finally, it repoints the struct member to this newly widened array [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:93]().

2.  **Plan Index Splits**: The `PlanIndexSplits` method [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:99-133]() identifies `OpAccessChain` or `OpInBoundsAccessChain` instructions that access the scalar members. It looks for access chains with exactly six words, indicating an access to a scalar float within the problematic structure [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:105-106](). For each such access, it extracts the `structId`, `memberIndex`, and `scalarIndexId` [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:116-127]() and creates an `IndexSplit` object.

3.  **Rewrite Indices**: The `ApplyIndexSplits` method [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:137-172]() rewrites the indices within the identified access chains. For constant scalar indices, it directly calculates the new register and component IDs using bitwise operations (`>> 2` for register, `& 3` for component) [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:166-167](). For dynamic scalar indices, it prepares to insert `OpShiftRightLogical` and `OpBitwiseAnd` instructions to perform the same calculation at runtime [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:170-171]().

The transformation is representational; it only changes the SPIR-V type and index expressions from scalar to `vec4` granularity, without altering the underlying buffer's byte layout.

### ScalarBlockVectorizer Data Flow

The following diagram illustrates the data flow within the `ScalarBlockVectorizer`.

```mermaid
graph TD
    A[Input SPIR-V Bytes] --> B{SpirvModule.Parse};
    B --> C[SpirvModule];
    C --> D{ScalarBlockSurvey.Collect};
    D --> E{Is Survey Empty?};
    E -- Yes --> F[Return Original SPIR-V Bytes];
    E -- No --> G[SpirvTypeInterner];
    C --> H[WidenMemberTypes];
    G --> H;
    D --> H;
    H --> I[PlanIndexSplits];
    C --> I;
    D --> I;
    I --> J{Are there any IndexSplits?};
    J -- No --> K[module.ToBytes];
    J -- Yes --> L[ApplyIndexSplits];
    C --> L;
    G --> L;
    I --> L;
    L --> K;
    K --> M[Output SPIR-V Bytes];
```
Sources:
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:40-71]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:54]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:55-57]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:75-95]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:84]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:87]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:88]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:93]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:99-133]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:105-106]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:116-127]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:137-172]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:166-167]()
- [Spirv/ScalarLayout/ScalarBlockVectorizer.cs:170-171]()

## InterstageSlotAssigner: Location Packing

The `InterstageSlotAssigner` addresses a problem where D3D signatures pack multiple semantics into a single register, which is then translated into a single SPIR-V `Location` with a `Component` offset. When the HLSL backend emits source, it typically spells a location as a semantic and ignores the component. This can lead to multiple varyings being assigned the same semantic (e.g., `TEXCOORD2`), which HLSL compilers reject as an overlap.

The `Assign` method [Spirv/Interstage/InterstageSlotAssigner.cs:30-86]() is the entry point for this transformation. It parses the SPIR-V module and determines its `executionModel` [Spirv/Interstage/InterstageSlotAssigner.cs:34](). If no execution model is found, or if there are no interstage variables, the original SPIR-V is returned [Spirv/Interstage/InterstageSlotAssigner.cs:35-44]().

The core of the transformation is to assign a unique "scalar slot index" to each interstage variable. This index is a bijection calculated as `location × 4 + component` [Spirv/Interstage/InterstageSlotAssigner.cs:15](). This ensures that even if vertex and fragment stages are decompiled separately, they arrive at identical numbering.

The `Assign` method performs the following steps:

1.  **Collect Interstage Variables**: The `CollectInterstageVariables` method [Spirv/Interstage/InterstageSlotAssigner.cs:101-124]() identifies variables that are `Output` in non-fragment stages or `Input` in non-vertex stages [Spirv/Interstage/InterstageSlotAssigner.cs:113-115](). These are the variables that participate in interstage communication.

2.  **Identify Location and Component Decorations**: It iterates through the module's instructions to find `OpDecorate` instructions for `Decoration.Component` and `Decoration.Location` that apply to the collected interstage variables [Spirv/Interstage/InterstageSlotAssigner.cs:50-67]().

3.  **Rewrite Locations**: For each `Location` decoration, it retrieves the corresponding `Component` value (defaulting to 0 if not present) [Spirv/Interstage/InterstageSlotAssigner.cs:75](). It then updates the `Location` decoration's operand to the new packed value: `(original_location * ComponentsPerRegister) + component` [Spirv/Interstage/InterstageSlotAssigner.cs:76](). `ComponentsPerRegister` is defined as 4 [Spirv/Interstage/InterstageSlotAssigner.cs:25]().

4.  **Remove Component Decorations**: After rewriting the locations, all `Component` decorations are marked as NOPs (`MakeNop`) [Spirv/Interstage/InterstageSlotAssigner.cs:81-82]() as their information has been folded into the `Location`.

This process ensures that each interstage variable gets a unique location, preventing conflicts during HLSL emission. Vertex `INPUTS` and fragment `OUTPUTS` are explicitly excluded from this transformation, as their locations serve as join keys to input signatures and render target indices, respectively [Spirv/Interstage/InterstageSlotAssigner.cs:19-21]().

### InterstageSlotAssigner Data Flow

The following diagram illustrates the data flow within the `InterstageSlotAssigner`.

```mermaid
graph TD
    A[Input SPIR-V Bytes] --> B{SpirvModule.Parse};
    B --> C[SpirvModule];
    C --> D{FindExecutionModel};
    D --> E{Execution Model Found?};
    E -- No --> F[Return Original SPIR-V Bytes];
    E -- Yes --> G[CollectInterstageVariables];
    C --> G;
    G --> H{Interstage Variables Found?};
    H -- No --> F;
    H -- Yes --> I[Iterate Instructions for Decorations];
    C --> I;
    G --> I;
    I --> J[Dictionary: componentById];
    I --> K[List: componentDecorations];
    I --> L[List: locationDecorations];
    L --> M[Rewrite Location Decorations];
    J --> M;
    K --> N[MakeNop Component Decorations];
    M --> O[module.ToBytes];
    N --> O;
    O --> P[Output SPIR-V Bytes];
```
Sources:
- [Spirv/Interstage/InterstageSlotAssigner.cs:30-86]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:34]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:35-44]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:15]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:101-124]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:113-115]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:50-67]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:75]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:76]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:25]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:81-82]()
- [Spirv/Interstage/InterstageSlotAssigner.cs:19-21]()

---

# Page: Constant Buffer Structuring

# Constant Buffer Structuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)

</details>



The `Spirv/ConstantBuffers` subsystem is responsible for transforming flat, unstructured constant buffers within a SPIR-V module into typed structs. This process is crucial for generating readable and maintainable HLSL/GLSL code, as it reconstructs the original data structures that were flattened during shader compilation.

The decompilation pipeline, orchestrated by `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29-30](), includes a dedicated stage for this process: `DecompileStage.ConstantBufferStructuring` [Pipeline/DecompilePipeline.cs:66-67](). During this stage, the `ConstantBufferStructurer` [Pipeline/DecompilePipeline.cs:42-42]() analyzes the SPIR-V module and applies a series of passes to identify and reconstruct constant buffer structures.

This subsystem operates by analyzing how data within constant buffers is accessed and then inferring the original struct layouts. It aims to reverse the flattening process that compilers perform, where complex data structures are often reduced to a linear array of bytes. The output of this structuring process is a SPIR-V module where constant buffers are represented as well-defined structs, making the subsequent source code emission more accurate and human-readable.

For details on the models and analysis techniques used, see [Structuring Models & Access Analysis](#3.4.1). For a breakdown of the individual stages involved in the structuring process, see [Structuring Stage Pipeline](#3.4.2).

Sources:
* [Pipeline/DecompilePipeline.cs:29-30]()
* [Pipeline/DecompilePipeline.cs:42-42]()
* [Pipeline/DecompilePipeline.cs:66-67]()

## Constant Buffer Structuring in the Decompilation Pipeline

The `ConstantBufferStructurer` is a key component within the overall `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29-30](). It takes the SPIR-V module after scalar layout normalization and interstage slot assignment, and before symbol enrichment and injection.

The `DecompilePipeline.Run` method [Pipeline/DecompilePipeline.cs:46-97]() explicitly calls the `_structurer.Rewrite` method [Pipeline/DecompilePipeline.cs:108-108]() during the `DecompileStage.ConstantBufferStructuring` [Pipeline/DecompilePipeline.cs:66-67]() stage. This ensures that constant buffers are structured before any symbol injection or source emission occurs, allowing subsequent stages to benefit from the reconstructed type information.

```mermaid
graph TD
    A[DecompilePipeline.Run] --> B{DecompileStage.FrontendConversion};
    B --> C{DecompileStage.ScalarLayoutNormalization};
    C --> D{DecompileStage.InterstageSlotAssignment};
    D --> E{DecompileStage.ConstantBufferStructuring};
    E -- Calls _structurer.Rewrite --> F[ConstantBufferStructurer];
    F --> G{DecompileStage.SymbolEnrichment};
    G --> H{DecompileStage.SymbolInjection};
    H --> I{DecompileStage.SourceEmission};
```
Title: Constant Buffer Structuring in DecompilePipeline
Sources:
* [Pipeline/DecompilePipeline.cs:29-30]()
* [Pipeline/DecompilePipeline.cs:46-97]()
* [Pipeline/DecompilePipeline.cs:66-67]()
* [Pipeline/DecompilePipeline.cs:108-108]()

### Structuring Models & Access Analysis

This sub-system relies on several models and analysis components to understand and reconstruct constant buffer layouts. Key components include `AccessModel`, `BlockLayoutBuilder`, `FlatAccessChainParser`, `SlotExpressionDecomposer`, `ComponentReadProbe`, `PlanModel`, and `StructuringContext`. These components work together to analyze how individual components of a constant buffer are accessed within the shader, inferring the original structure from these access patterns.

For a detailed explanation of these models and their roles in analyzing constant buffer access, see [Structuring Models & Access Analysis](#3.4.1).

Sources:
* No direct citations for this section, as it's an overview and defers to child page.

### Structuring Stage Pipeline

The constant buffer structuring process is not a single step but a pipeline of ten distinct stages. These stages, implemented as `Stages/*.cs` files, include: shape scan, symbol buffer match, access admission, layout, member type, block type emit, retarget, prune, and aliased binding merge. Each stage performs a specific transformation or analysis on the SPIR-V module to progressively refine the constant buffer structures.

For a comprehensive breakdown of each stage and its function within the structuring pipeline, see [Structuring Stage Pipeline](#3.4.2).

Sources:
* No direct citations for this section, as it's an overview and defers to child page.

---

# Page: Structuring Models & Access Analysis

# Structuring Models & Access Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Spirv/Analysis/ModuleShape.cs](Spirv/Analysis/ModuleShape.cs)

</details>



This page details the components involved in analyzing and restructuring constant buffers within SPIR-V modules. The primary goal is to transform flat, untyped constant buffer layouts into structured, typed representations that are more amenable to decompilation into high-level shading languages like HLSL or GLSL. This process involves identifying memory access patterns, inferring data types, and rebuilding the SPIR-V module to reflect these inferred structures.

## Overview of Constant Buffer Structuring

The `ConstantBufferStructurer` [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:18-18]() orchestrates a series of stages to achieve this restructuring. It is invoked during the `DecompileStage.ConstantBufferStructuring` [Pipeline/DecompilePipeline.cs:66-67]() of the `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29-29](). The core idea is to analyze how shader instructions access memory within constant buffers and use this information to reconstruct the original C-like struct definitions.

The process can be broadly summarized as:
1.  **Access Analysis**: Identifying all memory accesses to constant buffers.
2.  **Layout Inference**: Determining the size, offset, and type of each member within the constant buffer.
3.  **Model Building**: Creating a structured representation of the constant buffer.
4.  **SPIR-V Rewrite**: Modifying the SPIR-V module to use the new structured types.

## Key Components

### `AccessModel`

The `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]() is a central data structure that captures all identified memory accesses within a SPIR-V module relevant to constant buffer structuring. It's built by the `AccessModelBuilder` [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]() which performs a single pass over the SPIR-V instructions.

The `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]() stores:
*   `Accesses`: A list of `Access` [Spirv/ConstantBuffers/AccessModel.cs:12-12]() objects, each representing a memory access. An `Access` [Spirv/ConstantBuffers/AccessModel.cs:12-12]() includes the `OpAccessChain` [Spirv/ConstantBuffers/AccessModel.cs:14-14]() instruction, the `ResultId` [Spirv/ConstantBuffers/AccessModel.cs:15-15]() of the access chain, the `BaseId` [Spirv/ConstantBuffers/AccessModel.cs:16-16]() (the variable being accessed), and a list of `Indices` [Spirv/ConstantBuffers/AccessModel.cs:17-17]() (the components of the access chain).
*   `Reads`: A list of `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() objects, which are used to determine the type of data being read from a specific memory location.
*   `Writes`: Similar to `Reads`, but for write operations.
*   `ModuleShape`: A snapshot of the module's structural information, such as pointer types, struct members, and constant values [Spirv/ConstantBuffers/AccessModel.cs:20-20](). This is built by `ModuleShape.Build` [Spirv/Analysis/ModuleShape.cs:37-37]().

The `AccessModelBuilder` [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]() iterates through the SPIR-V instructions, identifying `OpAccessChain` [Spirv/ConstantBuffers/AccessModelBuilder.cs:30-30](), `OpLoad` [Spirv/ConstantBuffers/AccessModelBuilder.cs:36-36](), and `OpStore` [Spirv/ConstantBuffers/AccessModelBuilder.cs:42-42]() instructions to populate the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]().

```mermaid
graph TD
    A[SpirvModule] --> B{AccessModelBuilder.Build};
    B --> C[AccessModel];
    C --> D[Accesses: List<Access>];
    C --> E[Reads: List<ComponentReadProbe>];
    C --> F[Writes: List<ComponentReadProbe>];
    C --> G[ModuleShape];

    subgraph "Access"
        D1[OpAccessChain]
        D2[ResultId]
        D3[BaseId]
        D4[Indices]
    end

    subgraph "ModuleShape"
        G1[SetBindingById]
        G2[PointerTypes]
        G3[VariablePointerTypes]
        G4[StructMembers]
        G5[VectorShapes]
        G6[ArrayTypes]
        G7[Constants]
        G8[ArrayStrides]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: AccessModel Construction**
Sources:
* [Spirv/ConstantBuffers/AccessModel.cs:10-20]()
* [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-45]()
* [Spirv/Analysis/ModuleShape.cs:10-34]()
* [Spirv/Analysis/ModuleShape.cs:37-37]()

### `BlockLayoutBuilder` and `BlockLayoutModel`

The `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() is responsible for inferring the structure of constant buffers based on the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10](). It produces a `BlockLayoutModel` [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-10](), which represents the proposed new layout for each constant buffer.

A `BlockLayoutModel` [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-10]() contains:
*   `BlockLayouts`: A dictionary mapping the `ResultId` [Spirv/ConstantBuffers/BlockLayoutModel.cs:12-12]() of a constant buffer variable to its `BlockLayout` [Spirv/ConstantBuffers/BlockLayout.cs:10-10]().
*   `ModuleShape`: The same `ModuleShape` [Spirv/ConstantBuffers/BlockLayoutModel.cs:13-13]() used by the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]().

Each `BlockLayout` [Spirv/ConstantBuffers/BlockLayout.cs:10-10]() describes a single constant buffer and includes:
*   `VariableId`: The SPIR-V `ResultId` [Spirv/ConstantBuffers/BlockLayout.cs:12-12]() of the constant buffer variable.
*   `Members`: A list of `MemberLayout` [Spirv/ConstantBuffers/MemberLayout.cs:10-10]() objects, representing the inferred members of the struct.
*   `Size`: The total size of the block in bytes [Spirv/ConstantBuffers/BlockLayout.cs:14-14]().

The `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() uses `FlatAccessChainParser` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]() and `SlotExpressionDecomposer` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]() to analyze access chains and determine member offsets and sizes.

Sources:
* [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-13]()
* [Spirv/ConstantBuffers/BlockLayout.cs:10-14]()

### `FlatAccessChainParser`

The `FlatAccessChainParser` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]() is a utility class that takes an `OpAccessChain` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:12-12]() instruction and determines the byte offset and size of the accessed memory location within a flat buffer. It does this by traversing the indices of the access chain and consulting the `ModuleShape` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:14-14]() for type information (e.g., struct member offsets, array strides).

Key function: `Parse` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:16-16]() which returns a `FlatAccess` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:12-12]() object containing the `BaseId` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:13-13](), `Offset` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:14-14](), and `Size` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:15-15]() of the access.

Sources:
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-15]()
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:16-16]()

### `SlotExpressionDecomposer`

The `SlotExpressionDecomposer` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]() is used to break down complex access chain indices into their constituent parts. For example, an index like `(x + y) * 4` would be decomposed to identify `x`, `y`, and the constant `4`. This is crucial for understanding dynamic indexing into arrays within constant buffers. It works by recursively analyzing `OpCompositeExtract` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:30-30](), `OpVectorShuffle` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:33-33](), `OpAccessChain` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:36-36](), and other arithmetic operations.

Sources:
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]()
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:30-36]()

### `ComponentReadProbe`

A `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() represents a read operation from a specific memory location within a constant buffer. It stores the `ResultId` [Spirv/ConstantBuffers/ComponentReadProbe.cs:12-12]() of the `OpLoad` [Spirv/ConstantBuffers/ComponentReadProbe.cs:12-12]() instruction, the `PointerId` [Spirv/ConstantBuffers/ComponentReadProbe.cs:13-13]() of the memory location, and the `ComponentType` [Spirv/ConstantBuffers/ComponentReadProbe.cs:14-14]() (e.g., `float`, `int`, `uint`) of the data being read.

The `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() is used by the `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() to infer the data type of constant buffer members. By examining all reads from a particular offset, the builder can determine the most appropriate type (e.g., if both `float` and `vec4` reads occur, it might infer `vec4`).

Sources:
* [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-14]()

### `PlanModel`

The `PlanModel` [Spirv/ConstantBuffers/PlanModel.cs:10-10]() is the output of the constant buffer structuring process. It encapsulates all the information needed to rewrite the SPIR-V module.

It contains:
*   `BlockLayouts`: The `BlockLayoutModel` [Spirv/ConstantBuffers/PlanModel.cs:12-12]() describing the new constant buffer structures.
*   `NewTypes`: A list of `SpirvInstruction` [Spirv/ConstantBuffers/PlanModel.cs:13-13]() objects representing the newly created `OpTypeStruct` [Spirv/ConstantBuffers/PlanModel.cs:13-13]() and related type definitions.
*   `NewVariables`: A list of `SpirvInstruction` [Spirv/ConstantBuffers/PlanModel.cs:14-14]() objects for the new `OpVariable` [Spirv/ConstantBuffers/PlanModel.cs:14-14]() instructions that will replace the old flat buffer variables.
*   `Rewrites`: A list of `Rewrite` [Spirv/ConstantBuffers/PlanModel.cs:15-15]() objects, each detailing how an `OpAccessChain` [Spirv/ConstantBuffers/PlanModel.cs:15-15]() instruction should be modified to access the new structured types.

The `PlanModel` [Spirv/ConstantBuffers/PlanModel.cs:10-10]() is generated by the `PlanBuilder` [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]() stage and is then used by the `ModuleRewriter` [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]() to apply the changes to the SPIR-V module.

Sources:
* [Spirv/ConstantBuffers/PlanModel.cs:10-15]()
* [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]()

### `StructuringContext`

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() is a container for all the intermediate data and state required during the constant buffer structuring process. It's passed between the various structuring stages.

It holds:
*   `Module`: The `SpirvModule` [Spirv/ConstantBuffers/StructuringContext.cs:12-12]() being processed.
*   `Symbols`: The `SerializedProgramData` [Spirv/ConstantBuffers/StructuringContext.cs:13-13]() containing external symbol information.
*   `AccessModel`: The `AccessModel` [Spirv/ConstantBuffers/StructuringContext.cs:14-14]() built from the module.
*   `BlockLayoutModel`: The `BlockLayoutModel` [Spirv/ConstantBuffers/StructuringContext.cs:15-15]() representing the inferred layouts.
*   `PlanModel`: The `PlanModel` [Spirv/ConstantBuffers/StructuringContext.cs:16-16]() detailing the rewrite operations.
*   `NextId`: The next available SPIR-V `ResultId` [Spirv/ConstantBuffers/StructuringContext.cs:17-17]() for new instructions.
*   `Log`: A `StructuringLog` [Spirv/ConstantBuffers/StructuringContext.cs:18-18]() to record the actions taken during structuring.

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() ensures that all stages operate on a consistent view of the module and its derived data.

Sources:
* [Spirv/ConstantBuffers/StructuringContext.cs:10-18]()

## Data Flow and Relationships

The constant buffer structuring process is a multi-stage pipeline, where each component builds upon the output of the previous one.

```mermaid
graph TD
    A[SpirvModule] --> B{AccessModelBuilder.Build};
    B --> C[AccessModel];
    C --> D{BlockLayoutBuilder.Build};
    D --> E[BlockLayoutModel];
    E --> F{PlanBuilder.Build};
    F --> G[PlanModel];
    G --> H{ModuleRewriter.Rewrite};
    H --> I[Rewritten SpirvModule];

    subgraph "AccessModel Construction"
        B -- uses --> J[ModuleShape.Build];
        C -- contains --> J;
    end

    subgraph "BlockLayout Inference"
        D -- uses --> K[FlatAccessChainParser];
        D -- uses --> L[SlotExpressionDecomposer];
        D -- uses --> M[ComponentReadProbe];
        E -- contains --> J;
    end

    subgraph "StructuringContext"
        SC[StructuringContext]
        SC -- holds --> A;
        SC -- holds --> C;
        SC -- holds --> E;
        SC -- holds --> G;
        SC -- holds --> N[SerializedProgramData];
        SC -- holds --> O[NextId];
        SC -- holds --> P[StructuringLog];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style SC fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Constant Buffer Structuring Data Flow**
Sources:
* [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]()
* [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]()
* [Spirv/ConstantBuffers/StructuringContext.cs:10-18]()
* [Spirv/Analysis/ModuleShape.cs:37-37]()
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]()
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]()
* [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]()

---

# Page: Structuring Stage Pipeline

# Structuring Stage Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



The constant buffer structuring pipeline is a series of ten passes designed to reconstruct typed structures from flat SPIR-V constant buffers. This process is crucial for generating readable and semantically correct HLSL/GLSL code, as compilers often flatten complex data structures into linear memory layouts. The pipeline operates on the SPIR-V module, progressively refining its representation of constant buffer data.

The overall constant buffer structuring process is orchestrated by the `ConstantBufferStructurer` class [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21](), which is invoked during the `DecompileStage.ConstantBufferStructuring` stage of the main decompilation pipeline [Pipeline/DecompilePipeline.cs:66-67](). The `Rewrite` method [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:30-30]() of `ConstantBufferStructurer` executes the sequence of passes.

## Pipeline Stages

The ten passes, implemented as separate classes within the `Spirv/ConstantBuffers/Stages` namespace, are executed sequentially. Each pass takes the SPIR-V module and a `StructuringContext` as input, modifying the context or the module itself.

```mermaid
graph TD
    A[Start] --> B{Shape Scan};
    B --> C{Symbol Buffer Match};
    C --> D{Access Admission};
    D --> E{Layout};
    E --> F{Member Type};
    F --> G{Block Type Emit};
    G --> H{Retarget};
    H --> I{Prune};
    I --> J{Aliased Binding Merge};
    J --> K[End];

    subgraph Constant Buffer Structuring Pipeline
        B(Spirv/ConstantBuffers/Stages/ShapeScan.cs)
        C(Spirv/ConstantBuffers/Stages/SymbolBufferMatch.cs)
        D(Spirv/ConstantBuffers/Stages/AccessAdmission.cs)
        E(Spirv/ConstantBuffers/Stages/Layout.cs)
        F(Spirv/ConstantBuffers/Stages/MemberType.cs)
        G(Spirv/ConstantBuffers/Stages/BlockTypeEmit.cs)
        H(Spirv/ConstantBuffers/Stages/Retarget.cs)
        I(Spirv/ConstantBuffers/Stages/Prune.cs)
        J(Spirv/ConstantBuffers/Stages/AliasedBindingMerge.cs)
    end
```
**Diagram: Constant Buffer Structuring Pipeline Overview**

Sources:
- [Pipeline/DecompilePipeline.cs:66-67]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:30-30]()

### 1. Shape Scan (`ShapeScan.Apply`)

This initial pass analyzes the SPIR-V module to identify all constant buffer blocks and their internal structure. It populates the `StructuringContext` with information about the original, compiler-generated layout of these blocks. This includes identifying the types of members within the blocks and their byte offsets.

Sources:
- [Spirv/ConstantBuffers/Stages/ShapeScan.cs]()

### 2. Symbol Buffer Match (`SymbolBufferMatch.Apply`)

The `SymbolBufferMatch` pass attempts to match the identified constant buffer blocks with external symbol information provided by the `SerializedProgramData` [Pipeline/DecompilePipeline.cs:48-48](). This is where engine-specific knowledge about buffer names and their contents is integrated. It tries to associate SPIR-V `OpTypeStruct` definitions with known constant buffer names and their corresponding `ConstantBufferParameter` entries.

Sources:
- [Pipeline/DecompilePipeline.cs:48-48]()
- [Spirv/ConstantBuffers/Stages/SymbolBufferMatch.cs]()

### 3. Access Admission (`AccessAdmission.Apply`)

This pass determines which constant buffer members are actually accessed within the shader. It analyzes `OpAccessChain` instructions to build an `AccessModel` for each block [Spirv/ConstantBuffers/AccessModel.cs:10-10](). Only members that are read from or written to are considered for structuring. This helps in pruning unused members and simplifying the resulting structures.

Sources:
- [Spirv/ConstantBuffers/AccessModel.cs:10-10]()
- [Spirv/ConstantBuffers/Stages/AccessAdmission.cs]()

### 4. Layout (`Layout.Apply`)

The `Layout` pass is responsible for planning the new, structured layout of the constant buffers. It uses the `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() to propose a more semantically meaningful arrangement of members, potentially grouping related scalar values into vectors or matrices, and identifying nested structures. This pass aims to reverse the flattening performed by the compiler.

Sources:
- [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
- [Spirv/ConstantBuffers/Stages/Layout.cs]()

### 5. Member Type (`MemberType.Apply`)

This pass refines the types of individual members within the proposed structured blocks. Based on the layout plan and access patterns, it assigns appropriate SPIR-V types (e.g., `OpTypeFloat`, `OpTypeVector`, `OpTypeMatrix`) to each member. This is a critical step in ensuring type correctness for the emitted HLSL/GLSL.

Sources:
- [Spirv/ConstantBuffers/Stages/MemberType.cs]()

### 6. Block Type Emit (`BlockTypeEmit.Apply`)

The `BlockTypeEmit` pass generates new `OpTypeStruct` instructions in the SPIR-V module for the structured constant buffers. These new types reflect the planned layout and member types. It effectively creates the new, higher-level data structures that will be used in the decompiled source.

Sources:
- [Spirv/ConstantBuffers/Stages/BlockTypeEmit.cs]()

### 7. Retarget (`Retarget.Apply`)

This pass modifies the SPIR-V instructions to use the newly emitted structured types. Specifically, it retargets `OpAccessChain` instructions that previously accessed flat memory regions to now access the members of the newly defined structured types. This involves updating `ResultId`s and operand lists to reflect the new type hierarchy.

Sources:
- [Spirv/ConstantBuffers/Stages/Retarget.cs]()

### 8. Prune (`Prune.Apply`)

The `Prune` pass removes any now-unused SPIR-V instructions or types that were part of the original, flat constant buffer representation. This includes old `OpTypeStruct` definitions and potentially `OpVariable` declarations that are no longer referenced after retargeting. This step cleans up the module and reduces its size.

Sources:
- [Spirv/ConstantBuffers/Stages/Prune.cs]()

### 9. Aliased Binding Merge (`AliasedBindingMerge.Apply`)

This final structuring pass handles cases where multiple descriptor bindings might refer to the same underlying constant buffer data. It merges these aliased bindings into a single, canonical representation, ensuring that the decompiled output correctly reflects the shared memory. This is particularly relevant for optimizing resource usage.

Sources:
- [Spirv/ConstantBuffers/Stages/AliasedBindingMerge.cs]()

## Data Flow and Key Classes

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() is central to the entire pipeline, acting as a mutable container for all intermediate state and decisions made by the passes.

```mermaid
graph TD
    A[SpirvModule] --> B(ShapeScan.Apply);
    B --> C(StructuringContext);
    C --> D(SymbolBufferMatch.Apply);
    D --> E(AccessAdmission.Apply);
    E --> F(Layout.Apply);
    F --> G(MemberType.Apply);
    G --> H(BlockTypeEmit.Apply);
    H --> I(Retarget.Apply);
    I --> J(Prune.Apply);
    J --> K(AliasedBindingMerge.Apply);
    K --> L[Modified SpirvModule];

    subgraph Input
        A
    end

    subgraph Output
        L
    end

    subgraph Intermediate State
        C
    end

    subgraph Passes
        B
        D
        E
        F
        G
        H
        I
        J
        K
    end

    style C fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Data Flow through Structuring Pipeline**

Key classes involved in the structuring process include:

*   `ConstantBufferStructurer`: Orchestrates the execution of all structuring passes [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]().
*   `StructuringContext`: Holds the mutable state throughout the structuring process, including `PlanModel`s, `AccessModel`s, and mappings between original and new SPIR-V IDs [Spirv/ConstantBuffers/StructuringContext.cs:10-10]().
*   `AccessModel`: Represents the access patterns to a constant buffer, detailing which byte offsets are read or written [Spirv/ConstantBuffers/AccessModel.cs:10-10]().
*   `BlockLayoutBuilder`: Proposes a structured layout for a constant buffer based on access patterns and symbol information [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]().
*   `PlanModel`: Stores the proposed new structure for a constant buffer, including its members, their types, and offsets [Spirv/ConstantBuffers/PlanModel.cs:10-10]().
*   `FlatAccessChainParser`: Used by `AccessAdmission` to analyze `OpAccessChain` instructions and determine byte offsets [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]().
*   `ComponentReadProbe`: Helps in determining the specific components (e.g., x, y, z, w) of a vector that are accessed [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]().

After the `ConstantBufferStructuring` stage, the `BlockMemberNamePlanner` [Pipeline/Naming/BlockMemberNamePlanner.cs:27-28]() uses the resolved block names from the structurer to plan names for individual members within the structured constant buffers. This ensures that the emitted HLSL/GLSL uses meaningful names for struct fields.

Sources:
- [Spirv/ConstantBuffers/AccessModel.cs:10-10]()
- [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
- [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]()
- [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]()
- [Spirv/ConstantBuffers/PlanModel.cs:10-10]()
- [Spirv/ConstantBuffers/StructuringContext.cs:10-10]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:27-28]()

---

# Page: Symbol Injection into SPIR-V

# Symbol Injection into SPIR-V

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



This page details the process of injecting symbolic information into a SPIR-V module. This is a crucial step in the decompilation pipeline, as it restores meaningful names to resources and their members, which are often stripped during compilation. The process involves scanning the SPIR-V module for descriptor bindings, planning names based on provided symbol tables, and then applying these names as debug information within the SPIR-V binary.

## Overview of Symbol Injection

The symbol injection stage (`DecompileStage.SymbolInjection` [Pipeline/DecompilePipeline.cs:73]()) is responsible for enriching the SPIR-V module with human-readable names. This is necessary because compilers often strip debug names to reduce binary size, leaving only numerical identifiers. The `Ruri.ShaderDecompiler` uses external symbol tables (provided by the `SerializedProgramData` [Pipeline/DecompilePipeline.cs:48]()) to restore these names.

The overall flow for symbol injection is:
1.  **Anonymous Member Naming**: Apply placeholder names to members that lack any existing debug names. This ensures every member has a name, even if it's a generated one.
2.  **Binding Scanning**: Identify all descriptor bindings within the SPIR-V module.
3.  **Resource Name Planning**: Determine the names for resources (e.g., constant buffers, textures) based on the provided symbol data.
4.  **Block Member Name Planning**: Determine the names for individual members within constant buffer blocks.
5.  **Flattened Block Collection**: Collect information about the flattened structure of constant buffers.
6.  **Debug Name Injection**: Apply the planned names as `OpName` decorations in the SPIR-V module.

The `DecompilePipeline.Inject` method orchestrates these steps [Pipeline/DecompilePipeline.cs:135-155]().

```mermaid
graph TD
    A[SPIR-V Binary] --> B{AnonymousMemberNamer.Apply};
    B --> C[SPIR-V with Anonymous Member Names];
    C --> D{BindingScanner.Scan};
    D --> E[List<DescriptorBindingInfo>];
    E --> F{ResourceNamePlanner.Plan};
    E --> G{BlockMemberNamePlanner.Plan};
    F --> H[List<NamePatch>];
    G --> I[List<MemberNamePatch>];
    H & I --> J{CollectFlattenedBlocks};
    J --> K[List<FlattenedBlock>];
    C & H & I --> L{DebugNameInjector.Inject};
    L --> M[SPIR-V with Injected Symbols];
    M & K --> N[Output: (SPIR-V, Flattened Blocks)];

    subgraph "Symbol Injection Stage"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Symbol Injection Data Flow**
Sources: [Pipeline/DecompilePipeline.cs:135-155]()

## Anonymous Member Namer

The `AnonymousMemberNamer.Apply` method is the first step in ensuring all members have a name. It iterates through the SPIR-V module and assigns placeholder names to any members that do not already have an `OpName` decoration. This is crucial because subsequent naming passes rely on the presence of a name, even if it's a temporary one, to identify and potentially overwrite.

The `AnonymousMemberNamer` ensures that the `BindingScanner` and subsequent planners have a consistent baseline of named entities to work with.

Sources: [Pipeline/DecompilePipeline.cs:142]()

## Binding Scanner

The `BindingScanner.Scan` method is responsible for extracting all descriptor binding information from the SPIR-V module. It identifies resources such as uniform buffers, sampled images, storage buffers, and their associated descriptor sets and bindings. This information is encapsulated in `DescriptorBindingInfo` objects.

The `DescriptorBindingInfo` class holds details like:
*   `Id`: The SPIR-V result ID of the descriptor.
*   `Kind`: The type of descriptor (e.g., `UniformBuffer`, `SampledImage`).
*   `Set`: The descriptor set number.
*   `Binding`: The binding number within the set.
*   `StructTypeId`: The SPIR-V result ID of the underlying structure type, if applicable.
*   `StructMemberCount`: The number of members in the structure.
*   `MemberOffsets`: A dictionary mapping member index to its byte offset.
*   `CurrentMemberNames`: A dictionary mapping member index to its current (potentially compiler-generated) name.

This scanned information forms the basis for planning new, more meaningful names.

Sources: [Pipeline/DecompilePipeline.cs:150]()

## Resource Name Planner

The `ResourceNamePlanner` is responsible for determining the names of top-level resources (e.g., constant buffers, textures, samplers, UAVs). It takes the `DescriptorBindingInfo` from the `BindingScanner` and the `SerializedProgramData` (which contains the engine's symbol table) as input.

The planner matches the SPIR-V descriptor bindings with the resource bindings provided in the `SerializedProgramData`. For each match, it generates a `NamePatch` object, which specifies the SPIR-V ID of the resource and its new, desired name. The `ResourceNamePlanner.Plan` method returns a list of these `NamePatch` objects [Pipeline/DecompilePipeline.cs:151]().

Sources: [Pipeline/DecompilePipeline.cs:151]()

## Block Member Name Planner

The `BlockMemberNamePlanner` focuses on naming individual members within constant buffer blocks. It operates on the `DescriptorBindingInfo` and `SerializedProgramData`, similar to the `ResourceNamePlanner`.

The naming strategy for block members follows a priority order [Pipeline/Naming/BlockMemberNamePlanner.cs:10-17]():
1.  **Engine Symbol**: If an engine symbol exists at a specific byte offset within the block, its name is preferred.
2.  **Existing Module Name**: If no engine symbol is found, the existing name in the SPIR-V module (if any) is sanitized and used.
3.  **Placeholder**: If neither of the above yields a name, a placeholder like `SymbolStripped_<offset>` is generated using `HlslIdentifier.PlaceholderAt` [Pipeline/Naming/BlockMemberNamePlanner.cs:120]().

A crucial aspect is handling name collisions. If multiple sources (engine symbols, existing names) resolve to the same sanitized identifier within a block, the `BlockMemberNamePlanner` disambiguates them by appending an offset suffix using `HlslIdentifier.DisambiguateAt` [Pipeline/Naming/BlockMemberNamePlanner.cs:125](). This prevents compilation errors in the emitted HLSL/GLSL.

The `PlanBlock` method [Pipeline/Naming/BlockMemberNamePlanner.cs:65]() handles the logic for a single constant buffer block. It also includes special handling for cases where a single SPIR-V member represents an entire block of 4x4 matrices [Pipeline/Naming/BlockMemberNamePlanner.cs:71-77]() or an unstructured block [Pipeline/Naming/BlockMemberNamePlanner.cs:88-95]().

The `BlockMemberNamePlanner.Plan` method returns a list of `MemberNamePatch` objects [Pipeline/DecompilePipeline.cs:152]().

```mermaid
graph TD
    A[ConstantBufferParameter 'block'] --> B{BuildSeedIndex};
    B --> C[Dictionary<int, string?> 'seedByOffset'];
    D[DescriptorBindingInfo 'binding'] --> E{Iterate binding.MemberOffsets};
    E --> F{For each memberIndex, byteOffset};
    F --> G{Lookup candidate name};
    G -- "1. seedByOffset" --> H{HlslIdentifier.Sanitize};
    G -- "2. binding.CurrentMemberNames" --> H;
    G -- "3. Fallback" --> H;
    H --> I[Sanitized Name];
    I --> J{Check for collision in 'claimed'};
    J -- "No collision" --> K[Final Name = Sanitized Name];
    J -- "Collision" --> L{HlslIdentifier.DisambiguateAt};
    L --> K[Final Name = Disambiguated Name];
    K --> M[Add MemberNamePatch];
    M --> N[List<MemberNamePatch> 'patches'];

    subgraph "Block Member Naming Logic (PlanBlock)"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
    end
```
**Diagram: Block Member Naming Logic**
Sources: [Pipeline/Naming/BlockMemberNamePlanner.cs:65-131]()

## Debug Name Injector

The `DebugNameInjector.Inject` method is the final step in applying the planned names to the SPIR-V module. It takes the SPIR-V binary, the list of `NamePatch` objects (for resources), and the list of `MemberNamePatch` objects (for block members) as input.

This method modifies the SPIR-V binary by inserting `OpName` instructions for the specified SPIR-V result IDs. These `OpName` instructions associate a string literal with a result ID, effectively giving it a human-readable name. This debug information is then used by `spirv-cross` during source emission to generate well-named HLSL or GLSL code.

Sources: [Pipeline/DecompilePipeline.cs:155]()

---

# Page: Symbols & Naming

# Symbols & Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



This page provides a high-level overview of how `Ruri.ShaderDecompiler` handles symbols and naming. The decompilation process often involves recovering meaningful names for shader resources and variables, which can be lost or obfuscated during compilation. This section describes the engine-supplied symbol tables that inform this process and the strategies employed to plan and sanitize names for the decompiled output.

The codebase leverages symbol information, when available, to produce more readable and accurate decompiled shader code. When symbol information is absent or incomplete, robust naming strategies are used to generate sensible identifiers and avoid conflicts.

## Symbol Table Model

The `Ruri.ShaderDecompiler` uses a structured model to represent shader symbols and parameters, primarily derived from engine-supplied metadata. This model is crucial for understanding the original intent of shader resources, such as constant buffers, textures, samplers, UAVs, and descriptor sets. The core components of this model include `SerializedProgramData`, `ShaderParamType`, and `ShaderResourceType`, which collectively describe the various types of symbols and parameters encountered during decompilation. These structures allow the decompiler to map low-level SPIR-V constructs back to their higher-level, named counterparts.

For details, see [Symbol Table Model](#4.1).

Sources:
- [Ruri.ShaderTools.Spirv.SymbolInjection/DescriptorBindingInfo.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/MemberNamePatch.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/ResourceNamePatch.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/SpirvModule.cs]()
- [Ruri.ShaderTools/ShaderParamType.cs]()
- [Ruri.ShaderTools/ShaderResourceType.cs]()
- [Ruri.ShaderTools/SerializedProgramData.cs]()

## Name Planning

Name planning is a critical phase where the decompiler decides on the final names for resources and block members in the output HLSL/GLSL. This involves several steps, including sanitization of identifiers and the generation of placeholder names when original names are unavailable or ambiguous. Key components in this process are `ResourceNamePlanner` and `BlockMemberNamePlanner`, which are responsible for assigning names to resources and individual members within constant buffers, respectively. The `HlslIdentifier` utility plays a vital role in ensuring that all generated names conform to HLSL syntax rules and in creating informative placeholders.

The `BlockMemberNamePlanner` [Pipeline/Naming/BlockMemberNamePlanner.cs:9-26]() prioritizes naming sources in the following order:
1. Engine symbol at a specific byte offset.
2. Existing member name in the module (after sanitization).
3. A placeholder indicating the name was stripped, such as `SymbolStripped_<offset>`.

A deduplication pass then resolves any naming collisions that might arise from different sources collapsing to the same identifier, appending an offset suffix to ensure uniqueness [Pipeline/Naming/BlockMemberNamePlanner.cs:124-127]().

### Diagram: Block Member Naming Priority
```mermaid
graph TD
    A["Start BlockMemberNamePlanner"] --> B{{"Has Engine Symbol at Offset?"}};
    B -- "Yes" --> C["Use Engine Symbol Name"];
    B -- "No" --> D{{"Has Module Member Name?"}};
    D -- "Yes" --> E["Sanitize Module Member Name"];
    D -- "No" --> F["Generate Placeholder Name (e.g., SymbolStripped_&lt;offset&gt;)"];
    C --> G["Sanitize Candidate Name"];
    E --> G;
    F --> G;
    G --> H{{"Is Name Unique in Block?"}};
    H -- "Yes" --> I["Assign Final Name"];
    H -- "No" --> J["Disambiguate with Offset Suffix"];
    J --> I;
    I --> K["Add MemberNamePatch"];
    K --> L["End"];
```
Sources:
- [Pipeline/Naming/BlockMemberNamePlanner.cs:9-26]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:107-127]()

For details, see [Name Planning](#4.2).

Sources:
- [Pipeline/Naming/BlockMemberNamePlanner.cs:1-213]()
- [Pipeline/Naming/HlslIdentifier.cs]()
- [Pipeline/Naming/ResourceNamePlanner.cs]()

---

# Page: Symbol Table Model

# Symbol Table Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



The symbol table model in Ruri.ShaderDecompiler defines the structure for representing shader parameters and resources, which are crucial for reassembling human-readable shader code. This model is primarily encapsulated by the `SerializedProgramData` class and its associated types, such as `ShaderParamType` and `ShaderResourceType`. These types allow the decompiler to understand and utilize engine-supplied metadata about constant buffers, textures, samplers, UAVs, and descriptor sets.

## SerializedProgramData

The `SerializedProgramData` class serves as the central repository for all engine-supplied symbol information. It contains collections of various shader parameters and resources, allowing the decompiler to map low-level SPIR-V constructs back to their original, named counterparts in the source shader. This data is passed into the decompilation pipeline via `DecompileOptions.Symbols` [DecompileContract.cs:73-73]().

### Structure of SerializedProgramData

`SerializedProgramData` aggregates several lists of parameters and resources:

*   **`ConstantBuffers`**: A list of `ConstantBufferParameter` objects, representing named constant buffers.
*   **`Textures`**: A list of `TextureParameter` objects, representing sampled textures.
*   **`Samplers`**: A list of `SamplerParameter` objects, representing samplers.
*   **`UAVs`**: A list of `UAVParameter` objects, representing unordered access views.
*   **`ShaderParameters`**: A list of `ShaderParameter` objects, which is a base type for various parameter kinds.

The `EnumerateResourceBindings()` method [Pipeline/Naming/BlockMemberNamePlanner.cs:37-37]() provides a convenient way to iterate over all resource bindings, abstracting away the specific type of resource. This is used, for example, by `BlockMemberNamePlanner` to process constant buffer resources [Pipeline/Naming/BlockMemberNamePlanner.cs:37-37]().

### ShaderParamType and ShaderResourceType

These enumerations categorize the different kinds of shader parameters and resources.

*   **`ShaderParamType`**: Defines the type of a shader parameter, such as `Float`, `Int`, `Bool`, `Struct`, `Texture2D`, `SamplerState`, etc. This helps in reconstructing the correct data types for variables.
*   **`ShaderResourceType`**: Categorizes shader resources, including `ConstantBuffer`, `Texture`, `Sampler`, `UAV`, and `StructuredBuffer`. This is used to distinguish between different resource binding types.

### Symbols and Parameters Types

The symbol table model includes specific classes for different types of shader resources and parameters:

#### Constant Buffers

*   **`ConstantBufferParameter`**: Represents a constant buffer. It contains:
    *   `Name`: The name of the constant buffer.
    *   `Size`: The size of the constant buffer in bytes.
    *   `StructParameters`: A list of `StructParameter` objects, detailing the structured members within the constant buffer.
    *   `NumericParameters`: A list of `NumericShaderParameter` objects, representing individual numeric members.

#### Textures

*   **`TextureParameter`**: Represents a texture resource. It typically includes:
    *   `Name`: The name of the texture.
    *   `Type`: The `ShaderParamType` of the texture (e.g., `Texture2D`, `Texture3D`).
    *   `Binding`: The binding slot.
    *   `Set`: The descriptor set.

#### Samplers

*   **`SamplerParameter`**: Represents a sampler state. It includes:
    *   `Name`: The name of the sampler.
    *   `Binding`: The binding slot.
    *   `Set`: The descriptor set.

#### UAVs (Unordered Access Views)

*   **`UAVParameter`**: Represents an unordered access view. It includes:
    *   `Name`: The name of the UAV.
    *   `Binding`: The binding slot.
    *   `Set`: The descriptor set.

#### Descriptor Sets

While not a distinct class in the `SerializedProgramData` model, descriptor sets are implicitly handled through the `Set` property present in `ResourceBinding` and various parameter types. This `Set` value groups resources into logical descriptor sets, which is a core concept in modern graphics APIs like Vulkan and DirectX 12.

### Data Flow and Key Functions

The `SerializedProgramData` is typically populated by an external host (e.g., a game engine integration) and then passed to the decompiler. The decompiler then uses this data during various stages, particularly during constant buffer structuring and symbol injection.

One key consumer of this model is the `BlockMemberNamePlanner` [Pipeline/Naming/BlockMemberNamePlanner.cs:27-27](). This class uses the `ConstantBufferParameter` data to determine appropriate names for members within constant buffers. It prioritizes names from the engine symbol table, then existing module names, and finally generates placeholders if no name is available [Pipeline/Naming/BlockMemberNamePlanner.cs:10-24]().

```mermaid
graph TD
    A[External Host / Engine] --> B{DecompileOptions};
    B -- "Symbols: SerializedProgramData" --> C[DecompilePipeline.Run];

    subgraph "SerializedProgramData"
        D[ConstantBufferParameter]
        E[TextureParameter]
        F[SamplerParameter]
        G[UAVParameter]
        H[ShaderParameter]
    end

    C --> I[ConstantBufferStructuring Stage];
    C --> J[SymbolInjection Stage];

    I -- "Uses ConstantBuffers" --> D;
    J -- "Uses all resource types" --> D;
    J -- "Uses all resource types" --> E;
    J -- "Uses all resource types" --> F;
    J -- "Uses all resource types" --> G;
    J -- "Uses all resource types" --> H;

    subgraph "SymbolInjection Stage"
        K[BlockMemberNamePlanner]
        L[ResourceNamePlanner]
    end

    J --> K;
    J --> L;

    K -- "Reads ConstantBufferParameter" --> D;
    L -- "Reads TextureParameter, SamplerParameter, UAVParameter" --> E;
    L -- "Reads TextureParameter, SamplerParameter, UAVParameter" --> F;
    L -- "Reads TextureParameter, SamplerParameter, UAVParameter" --> G;

    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Flow of SerializedProgramData through the Decompilation Pipeline**
Sources:
- [DecompileContract.cs:73-73]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:27-27]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:10-24]()

The `BlockMemberNamePlanner`'s `Plan` method [Pipeline/Naming/BlockMemberNamePlanner.cs:33-63]() iterates through `ResourceBinding`s from `SerializedProgramData` and, for constant buffers, retrieves the corresponding `ConstantBufferParameter` to plan member names.

```mermaid
graph TD
    A[BlockMemberNamePlanner.Plan(bindings, symbols)] --> B{symbols.EnumerateResourceBindings()};
    B --> C{For each ResourceBinding resource};

    C -- "resource.RegisterType == 'b' (constant buffer)" --> D{ResourceNamePlanner.Match(bindings, resource)};
    D --> E{For each DescriptorBindingInfo binding};

    E -- "binding.Kind == UniformBuffer && binding.StructTypeId > 0" --> F{symbols.GetConstantBufferByName(blockName)};
    F -- "block is not null" --> G[PlanBlock(binding, block, patches)];

    subgraph "PlanBlock"
        G --> H[FlattenNumericMembers(block)];
        G --> I{Check for 4x4 matrix array};
        I -- "Yes" --> J[Add MemberNamePatch for joined name];
        I -- "No" --> K{Check for unstructured block};
        K -- "Yes" --> L[Add MemberNamePatch for HlslIdentifier.UnstructuredBlockName];
        K -- "No" --> M[BuildSeedIndex(block)];
        M --> N{Iterate binding.MemberOffsets};
        N --> O[Determine candidate name (seedByOffset, baked)];
        O --> P[Sanitize name];
        P --> Q[Handle duplicates and add MemberNamePatch];
    end

    Q --> R[Return List<MemberNamePatch>];
```
**Diagram: BlockMemberNamePlanner Logic**
Sources:
- [Pipeline/Naming/BlockMemberNamePlanner.cs:33-63]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:37-37]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:10-24]()

---

# Page: Name Planning

# Name Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GeneratedNames.cs](GeneratedNames.cs)
- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)
- [Pipeline/Naming/HlslIdentifier.cs](Pipeline/Naming/HlslIdentifier.cs)
- [Unity/ShaderLab/GeneratedNameLegend.cs](Unity/ShaderLab/GeneratedNameLegend.cs)

</details>



This page details the mechanisms for planning and sanitizing names within the Ruri.ShaderDecompiler pipeline. It covers how resource names and constant buffer member names are determined, the rules for sanitizing identifiers to be compatible with HLSL, and the system for generating placeholder names that clearly indicate their non-authored origin.

## ResourceNamePlanner

The `ResourceNamePlanner` is responsible for determining the final names of shader resources (like constant buffers, textures, samplers, and UAVs) based on available symbol data. It aims to use the most accurate and descriptive name possible, prioritizing engine-supplied symbols.

The planning process involves:
1.  **Matching Bindings**: It takes a list of `DescriptorBindingInfo` (representing the SPIR-V descriptor bindings) and `SerializedProgramData` (containing engine-supplied symbols).
2.  **Prioritizing Symbols**: For each resource binding, it attempts to find a matching symbol in the `SerializedProgramData`. If a symbol is found, its name is preferred.
3.  **Sanitization**: All names, whether from symbols or existing SPIR-V names, are passed through `HlslIdentifier.Sanitize` to ensure they conform to HLSL identifier rules.
4.  **Placeholder Generation**: If no suitable name can be derived, a placeholder name is generated.

The `ResourceNamePlanner` works by iterating through the `DescriptorBindingInfo` and for each binding, it tries to find a corresponding `ResourceBinding` from the `SerializedProgramData`. The `Match` method [Pipeline/Naming/ResourceNamePlanner.cs:30-40]() is crucial here, as it links the SPIR-V binding information (set, binding, kind) to the engine's symbol data.

```mermaid
graph TD
    A[Start ResourceNamePlanner.Plan] --> B{Iterate DescriptorBindingInfo};
    B --> C{Get ResourceBinding from SerializedProgramData};
    C -- No Match --> D[Use existing SPIR-V name or generate placeholder];
    C -- Match --> E[Use ResourceBinding.Name];
    D --> F[Sanitize name with HlslIdentifier.Sanitize];
    E --> F;
    F --> G[Add ResourceNamePatch];
    G --> B;
    B -- End --> H[Return List<ResourceNamePatch>];
```
**Diagram: ResourceNamePlanner Flow**

Sources:
* [Pipeline/Naming/ResourceNamePlanner.cs]()

## BlockMemberNamePlanner

The `BlockMemberNamePlanner` focuses on naming individual members within constant buffer blocks. This is a more complex task due to the potential for multiple sources of names (engine symbols, existing SPIR-V names) and the need to handle name collisions and unstructured blocks.

The priority order for choosing a member name is:
1.  **Engine Symbol**: The engine symbol at the member's byte offset [Pipeline/Naming/BlockMemberNamePlanner.cs:108-111]().
2.  **Existing Module Name**: The member name already present in the SPIR-V module, after sanitization [Pipeline/Naming/BlockMemberNamePlanner.cs:112-115]().
3.  **Placeholder**: A marker indicating the name did not survive compilation, generated using `HlslIdentifier.PlaceholderAt` [Pipeline/Naming/BlockMemberNamePlanner.cs:118-120]().

A critical aspect is the handling of special cases:
*   **Single 4x4 Matrix Array**: If a block consists of a single SPIR-V member that is an array of 4x4 matrices, and the symbol data indicates multiple numeric members, the planner joins the names of these numeric members to form a single, descriptive name for the array [Pipeline/Naming/BlockMemberNamePlanner.cs:73-77]().
*   **Unstructured Blocks**: If a block has only one SPIR-V member but the symbol data shows multiple distinct field offsets, it implies the block's structuring was abandoned. In this case, the member is named `UnstructuredBlock` [Pipeline/Naming/BlockMemberNamePlanner.cs:80-94](), indicating it's an opaque member spanning the entire buffer.
*   **Deduplication**: After a candidate name is chosen and sanitized, a deduplication pass runs. If a name collides with an already claimed name within the same block, an offset suffix (`_at_<byteOffset>`) is appended using `HlslIdentifier.DisambiguateAt` [Pipeline/Naming/BlockMemberNamePlanner.cs:124-127](). This prevents compilation errors in the emitted source. The `FlattenedIdentity` method [Pipeline/Naming/BlockMemberNamePlanner.cs:139-140]() is used to determine if two names would become identical after the backend flattens the block and collapses underscores.

The `PlanBlock` method [Pipeline/Naming/BlockMemberNamePlanner.cs:65-132]() orchestrates this process. It first flattens numeric members and builds a `seedByOffset` dictionary [Pipeline/Naming/BlockMemberNamePlanner.cs:97]() to prioritize engine-supplied names. Then, it iterates through the SPIR-V members, applying the naming logic and deduplication.

```mermaid
graph TD
    A[Start BlockMemberNamePlanner.Plan] --> B{Iterate ResourceBindings from SerializedProgramData};
    B -- Filter for 'b' (constant buffer) --> C{Iterate DescriptorBindingInfo matching resource};
    C -- Filter for UniformBuffer & StructTypeId > 0 --> D[Call PlanBlock];

    subgraph PlanBlock
        D --> E{Is single 4x4 matrix array?};
        E -- Yes --> F[Join numeric member names, Sanitize, Add Patch];
        E -- No --> G{Is single SPIR-V member, but multiple symbol offsets?};
        G -- Yes --> H[Add Patch with HlslIdentifier.UnstructuredBlockName];
        G -- No --> I[Build seedByOffset Dictionary];
        I --> J{Iterate binding.MemberOffsets (memberIndex, byteOffset)};
        J --> K{Resolve Candidate Name};
        K -- Priority 1: seedByOffset --> L[Sanitize Candidate];
        K -- Priority 2: CurrentMemberNames --> L;
        K -- Priority 3: None --> M[Generate HlslIdentifier.PlaceholderAt(byteOffset)];
        L --> N{Check for Name Collision (claimed set)};
        M --> N;
        N -- Collision --> O[Disambiguate with _at_<byteOffset>];
        N -- No Collision --> P[Add to claimed set];
        O --> P;
        P --> Q[Add MemberNamePatch];
        Q --> J;
        J -- End --> R[Return];
    end
    R --> C;
    C -- End --> B;
    B -- End --> S[Return List<MemberNamePatch>];
```
**Diagram: BlockMemberNamePlanner Flow**

Sources:
* [Pipeline/Naming/BlockMemberNamePlanner.cs:1-152]()

## HlslIdentifier Sanitization

The `HlslIdentifier` static class [Pipeline/Naming/HlslIdentifier.cs:21-22]() provides the core logic for sanitizing names to be valid HLSL identifiers. The goal is to transform any input string into an identifier that the HLSL backend will emit *unchanged*, ensuring consistency between the injected name and the output.

The sanitization rules are:
1.  **Character Replacement**: Any character outside `[A-Za-z0-9_]` is replaced with an underscore `_` [Pipeline/Naming/HlslIdentifier.cs:38-43](). This is encoding-agnostic.
2.  **Underscore Collapse**: Runs of multiple underscores are collapsed into a single underscore [Pipeline/Naming/HlslIdentifier.cs:63-86](). This is applied both during initial sanitization and when constructing flattened block identifiers.
3.  **Leading Digit Guard**: If the sanitized identifier starts with a digit, a leading underscore `_` is prepended [Pipeline/Naming/HlslIdentifier.cs:50-53]().
4.  **Empty Result**: If no alphanumeric character survives the sanitization, an empty string is returned [Pipeline/Naming/HlslIdentifier.cs:45-48](). The caller is then responsible for substituting an offset-based placeholder.

It's important to note that leading underscores are preserved if they are part of the original name (e.g., `_Color`), as these are often significant for engine-side bindings [Pipeline/Naming/HlslIdentifier.cs:14-16]().

```mermaid
graph TD
    A[Input: raw string] --> B{Is null or empty?};
    B -- Yes --> C[Return empty string];
    B -- No --> D[Initialize StringBuilder];
    D --> E{Iterate characters};
    E --> F{Is alphanumeric or underscore?};
    F -- Yes --> G[Append character];
    F -- No --> H[Append '_' character];
    G --> E;
    H --> E;
    E -- End --> I{Any alphanumeric character found?};
    I -- No --> C;
    I -- Yes --> J{Does it start with a digit?};
    J -- Yes --> K[Prepend '_' to StringBuilder];
    J -- No --> L[Continue];
    K --> M[CollapseUnderscores];
    L --> M;
    M --> N[Output: Sanitized HLSL Identifier];
```
**Diagram: HlslIdentifier.Sanitize Flow**

Sources:
* [Pipeline/Naming/HlslIdentifier.cs:1-133]()

## GeneratedNames Placeholders and Legend

The `GeneratedNames` class [GeneratedNames.cs:20-21]() defines a set of constant strings used for names that the decompiler *invents* rather than recovers from symbols or the original binary. The core design principle is that these names should clearly communicate that they are generated and why, preventing confusion with authored names.

The key generated names are:
*   `StrippedSymbol`: Used for a member whose name did not survive compilation. It's always followed by `_byteOffset` (e.g., `Stripped_64`) [GeneratedNames.cs:27-28](). This indicates that the byte offset is the only remaining identifier.
*   `UnstructuredBlock`: Used when a constant buffer block could not be split into individual members, meaning a single member spans the entire buffer [GeneratedNames.cs:34-35](). This is distinct from `StrippedSymbol` as it reports a different structuring failure.
*   `UnmappedRegion`: Used for a byte range within a block that no symbol describes, but is bridged to allow naming of surrounding members [GeneratedNames.cs:41-42]().

The `HlslIdentifier` class provides helper methods to construct these placeholders:
*   `PlaceholderAt(int byteOffset)`: Returns `StrippedSymbol_<byteOffset>` [Pipeline/Naming/HlslIdentifier.cs:119]().
*   `UnstructuredBlockName`: Returns `UnstructuredBlock` [Pipeline/Naming/HlslIdentifier.cs:127]().
*   `DisambiguateAt(string sanitized, int byteOffset)`: Appends `_at_<byteOffset>` to a sanitized name to resolve collisions [Pipeline/Naming/HlslIdentifier.cs:132]().

To ensure that users understand these generated names, the `GeneratedNameLegend` class [Unity/ShaderLab/GeneratedNameLegend.cs:18-19]() can generate a comment block for the output shader source. This legend explains the meaning of each generated name marker that is present in the decompiled body [Unity/ShaderLab/GeneratedNameLegend.cs:31-47](). This prevents readers (human or automated) from mistaking generated names for authored properties.

```mermaid
graph TD
    A[GeneratedNames Class] --> B[StrippedSymbol: "Stripped"];
    A --> C[UnstructuredBlock: "Unstructured"];
    A --> D[UnmappedRegion: "Unmapped"];

    B --> E[HlslIdentifier.PlaceholderAt(offset)];
    C --> F[HlslIdentifier.UnstructuredBlockName];
    G[HlslIdentifier.DisambiguateAt(name, offset)];

    H[Decompiled Shader Body] --> I[GeneratedNameLegend.For(body)];
    I -- Contains Generated Names --> J[Output: Legend Comment Block];
    J --> K[Explains StrippedSymbol_<offset>];
    J --> L[Explains UnstructuredBlock];
    J --> M[Explains UnmappedRegion];
    I -- No Generated Names --> N[Output: null];
```
**Diagram: Generated Names and Legend**

Sources:
* [GeneratedNames.cs:1-57]()
* [Pipeline/Naming/HlslIdentifier.cs:106-133]()
* [Unity/ShaderLab/GeneratedNameLegend.cs:1-51]()

---

# Page: Unity Integration

# Unity Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page provides a high-level overview of how Ruri.ShaderDecompiler integrates with Unity's shader ecosystem. It covers the handling of Unity-specific metadata, the decoding of SMOL-V (Unity's custom SPIR-V format), and the reassembly of decompiled shader code into ShaderLab source files. The process involves extracting Unity's internal shader data, converting its bytecode, and then structuring the output to conform to the ShaderLab syntax, including managing shader variants and their associated keywords.

For detailed technical information on each sub-topic, please refer to the linked child pages.

## Unity Metadata & SMOL-V

Unity shaders are distributed with extensive metadata that describes their structure, properties, and variants. Ruri.ShaderDecompiler processes this `UnityShaderMetadata` to understand the original shader's intent. A key aspect of Unity's shader compilation is its use of SMOL-V, a custom wrapper around SPIR-V bytecode. The decompiler includes functionality to decode this SMOL-V format back into standard SPIR-V, which can then be processed by the core decompilation pipeline. This stage also involves understanding `UnityVertexAttributeOrder` semantics to correctly map vertex inputs.

For details, see [Unity Metadata & SMOL-V](#5.1).

Sources:
- [Unity/ShaderLab/VariantChainWriter.cs:28-31]()
- [Unity/ShaderLab/ShaderLabWriter.cs:25-26]()
- [Unity/ShaderLab/ShaderLabWriter.cs:46-47]()
- [Unity/ShaderLab/ShaderLabWriter.cs:54-55]()
- [Unity/ShaderLab/ShaderLabWriter.cs:102-103]()
- [Unity/ShaderLab/ShaderLabWriter.cs:128-130]()

## ShaderLab Writer

The `ShaderLabWriter` is responsible for reassembling the decompiled shader components into a human-readable ShaderLab (`.shader`) file. This involves rendering properties, subshaders, and passes, while adhering to the specific syntax and structure of ShaderLab. It leverages helper classes like `IndentedWriter` for formatting, `ShaderLabDeclarations` for generating property and tag declarations, and `RenderStateFormatter` for translating Unity's internal render state into ShaderLab commands. The `ShaderLabWriter` can either embed all variant code directly into the `.shader` file or split it into separate `.hlsl` files for better manageability, especially for complex shaders with many variants.

For details, see [ShaderLab Writer](#5.2).

```mermaid
graph TD
    A[UnityShaderMetadata] --> B{ShaderLabWriter.Render};
    B --> C[IndentedWriter];
    B --> D[VariantFileSet];
    C -- "Writes Shader Header" --> E[Shader "Name" {];
    E --> F{WriteProperties};
    F --> G[UnitySerializedProperties];
    G --> H[ShaderLabDeclarations.BuildProperty];
    H --> I[Properties { ... }];
    I --> J{WriteSubShader};
    J --> K[UnitySerializedSubShader];
    K --> L[ShaderLabDeclarations.WriteTags];
    K --> M{WritePass};
    M --> N[UnitySerializedPass];
    N --> O[RenderStateFormatter.BuildCommands];
    N --> P[VariantChainWriter.WriteProgram];
    P --> Q[HLSLPROGRAM ... ENDHLSL];
    Q --> R[ShaderLabDocument];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style P fill:#ace,stroke:#333,stroke-width:2px;
    style R fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: ShaderLab Document Generation Flow**

Sources:
- [Unity/ShaderLab/ShaderLabWriter.cs:22-23]()
- [Unity/ShaderLab/ShaderLabWriter.cs:25-26]()
- [Unity/ShaderLab/ShaderLabWriter.cs:46-47]()
- [Unity/ShaderLab/ShaderLabWriter.cs:54-55]()
- [Unity/ShaderLab/ShaderLabWriter.cs:77-78]()
- [Unity/ShaderLab/ShaderLabWriter.cs:88-90]()
- [Unity/ShaderLab/ShaderLabWriter.cs:110-111]()
- [Unity/ShaderLab/ShaderLabWriter.cs:153-159]()
- [Unity/ShaderLab/ShaderLabWriter.cs:163-167]()
- [Unity/ShaderLab/ShaderLabWriter.cs:171-172]()

## Variant Chains & File Splitting

Unity shaders often contain multiple variants, each compiled for a specific combination of keywords. The `VariantChainWriter` is crucial for organizing these variants within the ShaderLab output. It constructs the `HLSLPROGRAM` block, including pragmas, the keyword universe declaration (`#pragma multi_compile_local`), and a series of preprocessor `#if / #elif / #else` chains. These chains ensure that only the relevant shader body is compiled for a given variant. The system also supports splitting these variant bodies into separate `.hlsl` files, which is particularly useful for large shaders with many variants to improve editor performance and readability. The `VariantFileSet` manages these split files.

For details, see [Variant Chains & File Splitting](#5.3).

```mermaid
graph TD
    A[UnitySerializedPass] --> B{VariantChainWriter.WriteProgram};
    B --> C[IndentedWriter];
    B --> D[List<string> KeywordNames];
    B --> E[VariantFileSet];

    C -- "Writes HLSLPROGRAM" --> F[HLSLPROGRAM];
    F -- "Pragmas" --> G["#pragma target 5.0", "#pragma use_dxc", "#include 'HLSLSupport.cginc'"];
    F -- "Entry Point Pragmas" --> H[#pragma vertex EntryPointName, #pragma fragment EntryPointName];
    F -- "Keyword Declarations" --> I[#pragma multi_compile_local _ KEYWORD_A, #pragma multi_compile_local _ KEYWORD_B];

    F -- "Iterates Program Slots" --> J{VariantChainWriter.WriteStage};
    J --> K[Stage: "Vertex"];
    J --> L[#ifdef SHADER_STAGE_VERTEX];
    L --> M{Group SubPrograms by Keyword Set};
    M --> N[#if KEYWORD_A && !KEYWORD_B];
    N --> O[WriteVariantHeader];
    N --> P[WriteBody];
    P -- "Includes decompiled HLSL" --> Q[Decompiled HLSL for Variant 1];
    N --> R[#elif !KEYWORD_A && KEYWORD_B];
    R --> S[Decompiled HLSL for Variant 2];
    N --> T[#else];
    T --> U[Decompiled HLSL for Catch-All Variant];
    L --> V[#endif];
    F -- "Writes ENDHLSL" --> W[ENDHLSL];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style P fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Variant Chain Writing Process**

Sources:
- [Unity/ShaderLab/VariantChainWriter.cs:3-22]()
- [Unity/ShaderLab/VariantChainWriter.cs:25-31]()
- [Unity/ShaderLab/VariantChainWriter.cs:33-77]()
- [Unity/ShaderLab/VariantChainWriter.cs:107-114]()
- [Unity/ShaderLab/VariantChainWriter.cs:127-133]()
- [Unity/ShaderLab/VariantChainWriter.cs:144-157]()
- [ShaderDecompilerSettings.cs:24-35]()

---

# Page: Unity Metadata & SMOL-V

# Unity Metadata & SMOL-V

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)
- [Unity/UnityVertexAttributeOrder.cs](Unity/UnityVertexAttributeOrder.cs)

</details>



This page details the structures used to represent Unity shader metadata, the process of decoding Unity's custom SPIR-V format (SMOL-V), and how Unity's vertex attribute semantics are handled during decompilation.

## Unity Shader Metadata Structures

The `Ruri.ShaderTools.Unity` namespace contains the data structures that represent the deserialized metadata from Unity shader assets. These structures are crucial for reassembling the ShaderLab source code, as they provide information about properties, subshaders, passes, keywords, and program binaries.

The primary entry point for Unity shader metadata is the `UnityShaderMetadata` class. This class encapsulates the parsed form of the shader, including its name, properties, subshaders, and keyword names.

```csharp
public sealed record ShaderLabDocument(string ShaderText, IReadOnlyDictionary<string, string> VariantFiles);

public static class ShaderLabWriter
{
    public static string Write(UnityShaderMetadata metadata) { /* ... */ }
    public static ShaderLabDocument WriteSplit(UnityShaderMetadata metadata, string variantFolderName) { /* ... */ }
    private static ShaderLabDocument Render(UnityShaderMetadata metadata, VariantFileSet variants) { /* ... */ }
    // ... other methods for writing properties, subshaders, passes
}
```
[Unity/ShaderLab/ShaderLabWriter.cs:11-47]()

The `ShaderLabWriter` class [Unity/ShaderLab/ShaderLabWriter.cs:22-23]() is responsible for taking a `UnityShaderMetadata` object and generating the corresponding ShaderLab source code. It orchestrates the writing of various sections of the shader, such as properties, subshaders, and passes, by delegating to specialized helper classes.

The `UnitySerializedProperties` structure [Unity/ShaderLab/ShaderLabWriter.cs:78]() holds a list of `UnitySerializedProperty` objects, each representing a shader property. These properties are then formatted into ShaderLab declarations by `ShaderLabDeclarations.BuildProperty` [Unity/ShaderLab/ShaderLabWriter.cs:89]().

Subshaders and passes are represented by `UnitySerializedSubShader` and `UnitySerializedPass` respectively. The `ShaderLabWriter` iterates through these structures to generate the `SubShader` and `Pass` blocks in the output.
[Unity/ShaderLab/ShaderLabWriter.cs:56-59]()
[Unity/ShaderLab/ShaderLabWriter.cs:100-106]()

### Keyword Handling

Unity shaders often use keywords to define variants. The `VariantChainWriter` class [Unity/ShaderLab/VariantChainWriter.cs:23]() is responsible for generating the `HLSLPROGRAM` block within a pass, including pragmas, the keyword universe, and preprocessor branches for each shader variant.

The `EffectiveKeywordNames` method [Unity/ShaderLab/VariantChainWriter.cs:88-105]() determines the actual keyword names to use. This is important because older Unity builds might store keyword names per pass rather than globally for the shader.

```mermaid
graph TD
    A[UnityShaderMetadata] --> B{ShaderLabWriter.Render};
    B --> C[IndentedWriter];
    B --> D[metadata.ParsedForm.Name];
    B --> E[WriteProperties];
    B --> F[WriteSubShader*];
    B --> G[metadata.ParsedForm.FallbackName];
    B --> H[metadata.ParsedForm.CustomEditorName];

    E --> I[metadata.ParsedForm.PropInfo];
    I --> J[ShaderLabDeclarations.BuildProperty];

    F --> K[metadata.ParsedForm.SubShaders];
    K --> L[ShaderLabDeclarations.WriteTags];
    K --> M[WritePass*];

    M --> N[pass.UseName];
    M --> O[pass.State.Name];
    M --> P[pass.State.LOD];
    M --> Q[RenderStateFormatter.BuildCommands];
    M --> R[ShaderLabDeclarations.WriteTags];
    M --> S[VariantChainWriter.WriteProgram];

    S --> T[metadata.ParsedForm.KeywordNames];
    S --> U[pass];
    S --> V[subShaderIndex];
    S --> W[passIndex];
    S --> X[variants];
    S --> Y[EffectiveKeywordNames];
    S --> Z[KeywordSymbols.ForPass];
    S --> AA[WriteStage*];

    AA --> BB[subPrograms];
    AA --> CC[KeywordSymbols.DistinctIndices];
    AA --> DD[WriteVariantHeader];
    AA --> EE[WriteBody];

    B -- "Returns" --> FF[ShaderLabDocument];
```
**Diagram: Unity ShaderLab Writing Process**
Sources:
[Unity/ShaderLab/ShaderLabWriter.cs:11-189]()
[Unity/ShaderLab/VariantChainWriter.cs:23-158]()

## SMOL-V Decoding of Unity SPIR-V

Unity uses a custom, compressed format for its SPIR-V binaries, often referred to as SMOL-V. The `Ruri.ShaderDecompiler` project handles the decoding of this format to obtain standard SPIR-V modules for decompilation.

The `SpirvFrontend` class is responsible for detecting the binary format and performing the necessary conversions. When a Unity-specific SPIR-V binary is encountered, it will be identified and then decompressed or decoded into a standard SPIR-V module. This process typically involves:
1. **Format Detection**: Identifying if the input binary is a Unity-specific SPIR-V variant.
2. **Decoding/Decompression**: Applying Unity's specific decoding logic to transform the SMOL-V into a standard SPIR-V binary. This step is crucial as `spirv-cross` (the backend emitter) expects a standard SPIR-V input.
3. **Module Loading**: Loading the resulting standard SPIR-V binary into a `SpirvModule` object for further analysis and transformation.

While the specific implementation details of SMOL-V decoding are not directly shown in the provided snippets, the overall pipeline implies this step must occur before the `SpirvCrossDriver` can operate. The `SpirvFrontend` would contain the logic to interact with any necessary native libraries or custom C# implementations for SMOL-V.

## Unity Vertex Attribute Order Semantics

When decompiling shaders, especially vertex shaders, it's critical to correctly map input `Location`s to their corresponding semantic names (e.g., `POSITION`, `NORMAL`, `TEXCOORD0`). For Unity-sourced SPIR-V modules, Unity assigns these locations based on a predefined order of vertex attributes.

The `UnityVertexAttributeOrder` class [Unity/UnityVertexAttributeOrder.cs:17-35]() defines this mapping. It contains a static `Table` of `VertexAttributeSemantic` objects. Each entry in the table associates a `Location` (implicitly, by array index) with a semantic name.

```csharp
internal static class UnityVertexAttributeOrder
{
    private static readonly VertexAttributeSemantic[] Table =
    [
        new(0, "POSITION0"),
        new(1, "NORMAL0"),
        new(2, "TANGENT0"),
        new(3, "COLOR0"),
        new(4, "TEXCOORD0"),
        new(5, "TEXCOORD1"),
        new(6, "TEXCOORD2"),
        new(7, "TEXCOORD3"),
        new(8, "TEXCOORD4"),
        new(9, "TEXCOORD5"),
        new(10, "TEXCOORD6"),
        new(11, "TEXCOORD7"),
        new(12, "BLENDWEIGHT0"),
        new(13, "BLENDINDICES0"),
    ];

    public static void AppendAll(List<VertexAttributeSemantic> attributes) => attributes.AddRange(Table);
}
```
[Unity/UnityVertexAttributeOrder.cs:17-38]()

The `AppendAll` method [Unity/UnityVertexAttributeOrder.cs:37]() allows other parts of the system, specifically the backend emission pipeline, to retrieve this ordered list of semantics. The `SpirvCrossDriver` [2.3.2. SpirvCrossDriver]() would then use this information to remap the generic `Location` decorations in SPIR-V to Unity-specific HLSL or GLSL semantics during the emission phase. This ensures that the decompiled shader uses the correct and expected input semantic names, making it more readable and compatible with Unity's shader compilation pipeline.

```mermaid
graph TD
    A[Unity SPIR-V Binary] --> B{SMOL-V Decoder};
    B --> C[Standard SPIR-V Module];
    C --> D{SpirvFrontend};
    D --> E[SpirvModule];
    E --> F{SpirvCrossDriver};
    F --> G[VertexAttributeSemantic Remapping];
    G --> H[UnityVertexAttributeOrder.Table];
    H --> I[AppendAll];
    I --> G;
    F --> J[Decompiled HLSL/GLSL];
```
**Diagram: SMOL-V Decoding and Vertex Attribute Remapping**
Sources:
[Unity/UnityVertexAttributeOrder.cs:1-38]()

## Variant Splitting

The `ShaderDecompilerSettings` class [ShaderDecompilerSettings.cs:10]() includes a setting `SplitVariantsToHlslFiles` [ShaderDecompilerSettings.cs:36-37]() which controls whether individual shader variants are emitted as separate `.hlsl` files or inlined directly into the main `.shader` file.

When `SplitVariantsToHlslFiles` is `true`, the `ShaderLabWriter.WriteSplit` method [Unity/ShaderLab/ShaderLabWriter.cs:30-44]() is used. This method creates a `ShaderLabDocument` containing the main `.shader` text and a dictionary of variant files. The `VariantChainWriter` then generates `#include` directives in the main `.shader` file to reference these external variant files. This approach is particularly useful for large URP/HDRP shaders with many variants, as it prevents the main `.shader` file from becoming excessively large and slowing down Unity's editor import process.
[Unity/ShaderLab/VariantChainWriter.cs:126-127]()

If `SplitVariantsToHlslFiles` is `false`, `ShaderLabWriter.Write` [Unity/ShaderLab/ShaderLabWriter.cs:26-27]() is used, and all variant bodies are inlined.

Sources:
[Unity/ShaderLab/VariantChainWriter.cs:1-158]()
[Unity/ShaderLab/ShaderLabWriter.cs:1-189]()
[ShaderDecompilerSettings.cs:1-57]()
[Unity/UnityVertexAttributeOrder.cs:1-38]()

---

# Page: ShaderLab Writer

# ShaderLab Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page details the `ShaderLabWriter` component, which is responsible for reassembling decompiled Unity shader assets into ShaderLab source code. It focuses on how properties, subshaders, and passes are rendered, and the roles of helper classes like `IndentedWriter`, `ShaderLabDeclarations`, and `RenderStateFormatter`. The `ShaderLabWriter` aims to produce human-readable `.shader` files, optionally splitting variant-specific HLSL code into separate files for better manageability, especially for complex shaders with many variants.

## Architecture and Data Flow

The `ShaderLabWriter` acts as an orchestrator, traversing the `UnityShaderMetadata` structure and delegating the rendering of specific ShaderLab constructs to specialized helper classes. This modular design ensures that concerns like render-state formatting, property declarations, and keyword conditions are handled independently.

The primary entry points are `ShaderLabWriter.Write()` [Unity/ShaderLab/ShaderLabWriter.cs:25-26]() for inlined output and `ShaderLabWriter.WriteSplit()` [Unity/ShaderLab/ShaderLabWriter.cs:28-44]() for output with variant files. Both methods ultimately call `ShaderLabWriter.Render()` [Unity/ShaderLab/ShaderLabWriter.cs:46-75](), which initializes an `IndentedWriter` and begins the recursive writing process.

```mermaid
graph TD
    A[UnityShaderMetadata] --> B{ShaderLabWriter.Write() / WriteSplit()};
    B --> C[ShaderLabWriter.Render()];
    C --> D[IndentedWriter];
    C --> E[ShaderLabWriter.WriteProperties()];
    C --> F[ShaderLabWriter.WriteSubShader()];
    F --> G[ShaderLabWriter.WritePass()];
    G --> H[VariantChainWriter.WriteProgram()];
    E --> I[ShaderLabDeclarations.BuildProperty()];
    F --> J[ShaderLabDeclarations.WriteTags()];
    G --> K[RenderStateFormatter.BuildCommands()];
    G --> L[ShaderLabDeclarations.WriteTags()];
    H --> M[VariantFileSet];
    C --> N[ShaderLabDocument];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style N fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: ShaderLabWriter Data Flow**
Sources: [Unity/ShaderLab/ShaderLabWriter.cs:25-75]()

## Core Components

### `ShaderLabWriter` Class

The `ShaderLabWriter` class [Unity/ShaderLab/ShaderLabWriter.cs:22-189]() is the main entry point for ShaderLab reassembly. It orchestrates the writing of the entire `.shader` file.

- **`ShaderLabDocument`**: A `record` type [Unity/ShaderLab/ShaderLabWriter.cs:11-11]() that encapsulates the generated ShaderLab text and any associated variant files.
- **`Write(UnityShaderMetadata metadata)`**: Renders the ShaderLab document with all variant bodies inlined [Unity/ShaderLab/ShaderLabWriter.cs:25-26]().
- **`WriteSplit(UnityShaderMetadata metadata, string variantFolderName)`**: Renders the ShaderLab document, splitting multi-variant stage bodies into separate `.hlsl` files referenced by `#include` directives [Unity/ShaderLab/ShaderLabWriter.cs:28-44](). This is preferred for large shaders to improve editor performance.
- **`Render(UnityShaderMetadata metadata, VariantFileSet variants)`**: The internal method that drives the rendering process, handling the top-level `Shader` block, properties, subshaders, and fallback/custom editor declarations [Unity/ShaderLab/ShaderLabWriter.cs:46-75]().
- **`WriteProperties(IndentedWriter writer, UnitySerializedProperties properties)`**: Writes the `Properties` block of the shader, iterating through `UnitySerializedProperty` objects and using `ShaderLabDeclarations.BuildProperty()` to format each property [Unity/ShaderLab/ShaderLabWriter.cs:77-98]().
- **`WriteSubShader(IndentedWriter writer, UnityShaderMetadata metadata, UnitySerializedSubShader subShader, int subShaderIndex, VariantFileSet variants)`**: Writes a `SubShader` block, including its tags, LOD, and iterating through its passes [Unity/ShaderLab/ShaderLabWriter.cs:100-123]().
- **`WritePass(IndentedWriter writer, UnityShaderMetadata metadata, UnitySerializedSubShader subShader, UnitySerializedPass pass, int subShaderIndex, int passIndex, VariantFileSet variants)`**: Writes a `Pass` block. This method handles `UsePass` directives, pass name, LOD, render states (via `RenderStateFormatter`), tags, and crucially, calls `VariantChainWriter.WriteProgram()` to handle the HLSL program block [Unity/ShaderLab/ShaderLabWriter.cs:125-176]().

Sources: [Unity/ShaderLab/ShaderLabWriter.cs:11-189]()

### `IndentedWriter`

The `IndentedWriter` is a utility class used throughout the ShaderLab writing process to manage indentation, making the generated ShaderLab code readable. It provides methods like `Line()`, `Indent()`, and `Unindent()` to control the output format.

Sources: [Unity/ShaderLab/ShaderLabWriter.cs:50]()

### `ShaderLabDeclarations`

This static helper class is responsible for formatting specific ShaderLab declarations.

- **`BuildProperty(UnitySerializedProperty property)`**: Formats a single property declaration for the `Properties` block [Unity/ShaderLab/ShaderLabWriter.cs:89]().
- **`WriteTags(IndentedWriter writer, IReadOnlyDictionary<string, string> tags)`**: Writes a `Tags` block, used for both `SubShader` and `Pass` tags [Unity/ShaderLab/ShaderLabWriter.cs:110]().
- **`WithoutInherited(IReadOnlyDictionary<string, string> passTags, IReadOnlyDictionary<string, string> subShaderTags)`**: Filters pass tags to only include those that are not inherited from the subshader or override inherited values [Unity/ShaderLab/ShaderLabWriter.cs:163]().

Sources: [Unity/ShaderLab/ShaderLabWriter.cs:89](), [Unity/ShaderLab/ShaderLabWriter.cs:110](), [Unity/ShaderLab/ShaderLabWriter.cs:163]()

### `RenderStateFormatter`

The `RenderStateFormatter` class is responsible for converting `UnitySerializedRenderState` objects into ShaderLab render state commands.

- **`BuildCommands(UnitySerializedRenderState state)`**: Generates a list of ShaderLab commands (e.g., `Blend`, `Cull`, `ZWrite`) based on the provided render state [Unity/ShaderLab/ShaderLabWriter.cs:153]().

Sources: [Unity/ShaderLab/ShaderLabWriter.cs:153]()

### `VariantChainWriter`

The `VariantChainWriter` [Unity/ShaderLab/VariantChainWriter.cs:23-77]() is a critical component for handling the `HLSLPROGRAM` block within a ShaderLab pass. It addresses the challenge of reassembling multiple compiled shader bytecode blobs (one per keyword combination per stage) into a single ShaderLab source file.

- **`WriteProgram(IndentedWriter writer, List<string> keywordNames, UnitySerializedPass pass, int subShaderIndex, int passIndex, VariantFileSet variants)`**: This is the main method that writes the `HLSLPROGRAM` block.
    - It starts with `HLSLPROGRAM` and ends with `ENDHLSL` [Unity/ShaderLab/VariantChainWriter.cs:33](), [Unity/ShaderLab/VariantChainWriter.cs:76]().
    - It includes pragmas like `#pragma target 5.0` and `#pragma use_dxc` [Unity/ShaderLab/VariantChainWriter.cs:37-38]().
    - It includes `HLSLSupport.cginc` to define `SHADER_STAGE_*` macros [Unity/ShaderLab/VariantChainWriter.cs:45-47]().
    - It declares stage-specific entry points using pragmas like `#pragma vertex main` [Unity/ShaderLab/VariantChainWriter.cs:48-54]().
    - It determines effective keyword names using `EffectiveKeywordNames()` [Unity/ShaderLab/VariantChainWriter.cs:60-60]().
    - It declares keywords using `#pragma multi_compile_local` [Unity/ShaderLab/VariantChainWriter.cs:64-67]().
    - It iterates through program slots (stages) and calls `WriteStage()` for each [Unity/ShaderLab/VariantChainWriter.cs:71-74]().
- **`EffectiveKeywordNames(List<string> shaderNames, UnitySerializedPass pass)`**: Resolves the correct keyword names, prioritizing shader-level names if available, otherwise using pass-level name-index maps [Unity/ShaderLab/VariantChainWriter.cs:88-105]().
- **`WriteStage(IndentedWriter writer, List<string> keywordNames, string stage, List<UnitySerializedSubProgram> subPrograms, int subShaderIndex, int passIndex, VariantFileSet variants)`**: Writes the content for a specific shader stage.
    - It adds `#ifdef SHADER_STAGE_*` guards for stage-specific code [Unity/ShaderLab/VariantChainWriter.cs:130-133]().
    - It groups subprograms by keyword set [Unity/ShaderLab/VariantChainWriter.cs:144-146]().
    - If there's only one keyword set, it writes each subprogram directly [Unity/ShaderLab/VariantChainWriter.cs:149-156]().
    - If there are multiple keyword sets, it generates an `#if / #elif / #else` chain to guard each variant's body [Unity/ShaderLab/VariantChainWriter.23-22](). The chain always ends in `#else` to ensure every permutation finds a body [Unity/ShaderLab/VariantChainWriter.23-22]().

Sources: [Unity/ShaderLab/VariantChainWriter.cs:23-158]()

### `VariantFileSet`

The `VariantFileSet` class manages the collection of variant-specific HLSL files when `ShaderLabWriter.WriteSplit()` is used. It stores the content of these files, which are then written to disk by the caller.

- **`IsSplitting`**: A boolean indicating whether variant splitting is enabled [Unity/ShaderLab/VariantChainWriter.cs:127]().
- **`Files`**: A dictionary mapping file names to their content [Unity/ShaderLab/ShaderLabWriter.cs:74]().

Sources: [Unity/ShaderLab/ShaderLabWriter.cs:46](), [Unity/ShaderLab/VariantChainWriter.cs:31]()

## Variant Splitting

The `ShaderDecompilerSettings.SplitVariantsToHlslFiles` [ShaderDecompilerSettings.cs:36-36]() setting controls whether variant bodies are inlined or split into separate `.hlsl` files. When `true`, `ShaderLabWriter.WriteSplit()` is used, and `VariantChainWriter` will write `#include` directives to reference these external files. This is particularly useful for complex URP/HDRP shaders with many variants, as inlining all variants can lead to very large `.shader` files that cause performance issues in Unity's editor.

```mermaid
graph TD
    A[ShaderDecompilerSettings.SplitVariantsToHlslFiles] --> B{ShaderLabWriter.WriteSplit()};
    B -- "true" --> C[VariantFileSet];
    C --> D[VariantChainWriter.WriteProgram()];
    D -- "IsSplitting = true" --> E[WriteStage()];
    E -- "subPrograms.Count > 1" --> F[Generate #include directives];
    E -- "subPrograms.Count <= 1" --> G[Inline variant body];
    C --> H[ShaderLabDocument.VariantFiles];
    H --> I[Caller writes files to disk];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Variant Splitting Logic**
Sources: [ShaderDecompilerSettings.cs:36-36](), [Unity/ShaderLab/ShaderLabWriter.cs:28-44](), [Unity/ShaderLab/VariantChainWriter.cs:127]()

---

# Page: Variant Chains & File Splitting

# Variant Chains & File Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/GeneratedNameLegend.cs](Unity/ShaderLab/GeneratedNameLegend.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page details how `Ruri.ShaderDecompiler` handles Unity shader variants, specifically focusing on the `VariantChainWriter`'s role in generating the keyword universe, stage guards, and preprocessor chains within the `HLSLPROGRAM` block. It also covers the `VariantFileSet` mechanism for splitting shader variant bodies into separate `.hlsl` files and the associated settings. The primary goal is to reassemble multiple compiled shader bytecode blobs (one per keyword combination per stage) into a single ShaderLab source file that Unity can recompile.

## VariantChainWriter: Keyword Universe and Preprocessor Chains

The `VariantChainWriter` class [Unity/ShaderLab/VariantChainWriter.cs:23-23]() is responsible for writing the `HLSLPROGRAM` block within a ShaderLab pass. This block includes pragmas, the declaration of the keyword universe, and a preprocessor branch for each shader variant.

The core problem addressed by `VariantChainWriter` is that Unity compiles each unique combination of keywords for each shader stage into a separate bytecode blob. However, ShaderLab expects a single source file for a pass. To reconcile this, `VariantChainWriter` embeds the decompiled body of every variant into the `HLSLPROGRAM` block, each guarded by its specific keyword condition. The pass then declares the keywords using `#pragma multi_compile_local` [Unity/ShaderLab/VariantChainWriter.cs:64-67]() so that the Unity compiler can regenerate the permutations.

### Guard Layers

`VariantChainWriter` employs two layers of preprocessor guards to ensure correct compilation and prevent collisions:

1.  **Outer, per-stage guard**: This layer uses `#ifdef SHADER_STAGE_*` [Unity/ShaderLab/VariantChainWriter.cs:132-134]() macros. These macros are defined by `HLSLSupport.cginc` [Unity/ShaderLab/VariantChainWriter.cs:44-47](), which is included at the beginning of the `HLSLPROGRAM` block. This ensures that file-scope declarations (like input/output structs or static globals) for one stage do not conflict with those of another stage. Without `HLSLSupport.cginc`, Unity would not set these macros, making the stage-guarded blocks invisible and leading to "Did not find shader kernel 'main'" errors.

2.  **Inner, per-variant guard**: This layer uses an `#if / #elif / #else` chain [Unity/ShaderLab/VariantChainWriter.cs:19-21]() to ensure that exactly one variant's body is visible for any given keyword permutation. The chain always ends with an `#else` branch, never a bare `#endif`. This is crucial because every permutation the compiler generates must resolve to some body; a permutation that resolves to none will result in a compilation error.

### Keyword Universe Declaration

The `VariantChainWriter.WriteProgram` method [Unity/ShaderLab/VariantChainWriter.cs:25-76]() first determines the effective keyword names using `EffectiveKeywordNames` [Unity/ShaderLab/VariantChainWriter.cs:88-105](). This function handles cases where keyword names are defined at the shader level or per-pass. It then declares these keywords using `#pragma multi_compile_local _ <keyword>` [Unity/ShaderLab/VariantChainWriter.cs:64-67](). Each keyword gets its own `multi_compile_local` pragma, as bundling them would incorrectly imply mutual exclusivity.

### Stage-Specific Writing

The `WriteStage` method [Unity/ShaderLab/VariantChainWriter.cs:107-158]() is responsible for writing the content for a specific shader stage. It applies the outer `#ifdef SHADER_STAGE_*` guard [Unity/ShaderLab/VariantChainWriter.cs:132-134]() and then groups sub-programs by their keyword sets [Unity/ShaderLab/VariantChainWriter.cs:144-146]().

#### Catch-All Branch

If there is more than one group of sub-programs (i.e., multiple keyword combinations), `WriteStage` constructs the `#if / #elif / #else` chain. The final branch is always an `#else` [Unity/ShaderLab/VariantChainWriter.cs:19-21](), which serves as a catch-all for any keyword permutation not explicitly covered by the preceding `#if` or `#elif` conditions. This ensures that every possible variant combination has a corresponding shader body, preventing compilation failures.

### Diagram: Variant Chain Writing Process

```mermaid
graph TD
    A["VariantChainWriter.WriteProgram(writer, keywordNames, pass, ...)"] --> B["writer.Line('HLSLPROGRAM')"]
    B --> C["writer.Line('#pragma target 5.0')"]
    C --> D["writer.Line('#pragma use_dxc')"]
    D --> E["writer.Line('#include \"HLSLSupport.cginc\"')"]
    E --> F{Enumerate Program Slots}
    F --> G["TryGetStagePragma(stage, out pragma)"]
    G --> H["writer.Line(pragma + ' ' + EntryPointName)"]
    H --> I["EffectiveKeywordNames(shaderNames, pass)"]
    I --> J{For each keyword in KeywordSymbols.ForPass(...)}
    J --> K["writer.Line('#pragma multi_compile_local _ ' + keyword)"]
    K --> L{For each (stage, program) in pass.EnumerateProgramSlots()}
    L --> M["VariantChainWriter.WriteStage(writer, names, stage, subPrograms, ...)"]
    M --> N{subPrograms.Count == 0?}
    N -- No --> O["writer.Line('// Stage: ' + stage)"]
    O --> P{variants.IsSplitting && subPrograms.Count > 1?}
    P -- Yes --> Q["split = true"]
    P -- No --> R["split = false"]
    Q --> S{GetStageMacro(stage) is not null?}
    R --> S
    S -- Yes --> T["writer.Line('#ifdef ' + stageMacro)"]
    S -- No --> U[Continue]
    T --> V["KeywordSymbols.DistinctIndices(subPrograms)"]
    U --> V
    V --> W["Group subPrograms by KeywordIndices"]
    W --> X{groups.Count <= 1?}
    X -- Yes --> Y["WriteVariantHeader(writer, stage, only, isCatchAll: false, split)"]
    Y --> Z["WriteBody(writer, stage, only, keywordNames, ..., split)"]
    X -- No --> AA["Write #if / #elif / #else chain"]
    AA --> Y
    Z --> BB["writer.Line('ENDHLSL')"]
    BB --> CC["Return"]

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
    classDef keyword fill:#FFFDE7,stroke:#FFC107,stroke-width:2px;
    classDef pragma fill:#E0F2F7,stroke:#03A9F4,stroke-width:2px;
    classDef method fill:#E8F5E9,stroke:#4CAF50,stroke-width:2px;

    class B,C,D,E,H,K pragma;
    class I,V,W method;
    class M method;
    class Y,Z method;
    class AA method;
    class F,L,N,P,S,X decision;
    class O,T,BB,CC output;
```
Sources:
- [Unity/ShaderLab/VariantChainWriter.cs:23-23]()
- [Unity/ShaderLab/VariantChainWriter.cs:25-76]()
- [Unity/ShaderLab/VariantChainWriter.cs:44-47]()
- [Unity/ShaderLab/VariantChainWriter.cs:64-67]()
- [Unity/ShaderLab/VariantChainWriter.cs:88-105]()
- [Unity/ShaderLab/VariantChainWriter.cs:107-158]()
- [Unity/ShaderLab/VariantChainWriter.cs:132-134]()
- [Unity/ShaderLab/VariantChainWriter.cs:19-21]()
- [Unity/ShaderLab/VariantChainWriter.cs:144-146]()

## VariantFileSet and File Splitting

The `VariantFileSet` class [Unity/ShaderLab/ShaderLabWriter.cs:26-26]() manages the splitting of shader variant bodies into separate `.hlsl` files. This feature is particularly useful for complex shaders (like those in URP/HDRP) that can have dozens or hundreds of variants per pass, leading to extremely large `.shader` files that can cause Unity's importer to stall.

### Splitting Mechanism

The `ShaderLabWriter.WriteSplit` method [Unity/ShaderLab/ShaderLabWriter.cs:37-45]() is the entry point for enabling file splitting. It creates a `VariantFileSet` with a specified `variantFolderName`. When splitting is enabled (`variants.IsSplitting` is true) and a stage contains more than one sub-program (`subPrograms.Count > 1`) [Unity/ShaderLab/VariantChainWriter.cs:127-127](), the `VariantChainWriter` will write each variant's body to a separate `.hlsl` file within the specified folder. The main `.shader` file then includes these external `.hlsl` files using `#include` directives.

If a stage has only one sub-program, it is not split into a separate file, even if splitting is enabled, as there's no benefit to creating a file for a single body [Unity/ShaderLab/VariantChainWriter.cs:149-157]().

### `ShaderDecompilerSettings.SplitVariantsToHlslFiles`

The behavior of splitting variants is controlled by the `ShaderDecompilerSettings.SplitVariantsToHlslFiles` property [ShaderDecompilerSettings.cs:36-36]().

*   **`true` (default)**: Each program body is emitted as its own `<stem>/<variantKey>.hlsl` file. The main `.shader` file then `#include`s these files, one per `#if defined(KEYWORD)` branch. This is the preferred setting for large, multi-variant shaders to maintain editor responsiveness.
*   **`false`**: Every variant body remains inline within the `.shader` file.

The decision to split is made per stage by `VariantChainWriter.WriteStage` [Unity/ShaderLab/VariantChainWriter.cs:127-127](). Even if `SplitVariantsToHlslFiles` is true, a shader with no multi-compile directives (and thus only one variant per stage) will not generate external `.hlsl` files.

### Diagram: ShaderLab Document Generation with Splitting

```mermaid
graph TD
    A["ShaderLabWriter.WriteSplit(metadata, variantFolderName)"] --> B["new VariantFileSet(variantFolderName)"]
    B --> C["ShaderLabWriter.Render(metadata, variants)"]
    C --> D["IndentedWriter writer"]
    D --> E["writer.Line('Shader \"' + metadata.ParsedForm.Name + '\" {')"]
    E --> F{For each subShader in metadata.ParsedForm.SubShaders}
    F --> G["ShaderLabWriter.WriteSubShader(writer, metadata, subShader, subShaderIndex, variants)"]
    G --> H{For each pass in subShader.Passes}
    H --> I["ShaderLabWriter.WritePass(writer, metadata, subShader, pass, subShaderIndex, passIndex, variants)"]
    I --> J{HasAnyProgram(pass)?}
    J -- Yes --> K["VariantChainWriter.WriteProgram(writer, metadata.ParsedForm.KeywordNames, pass, subShaderIndex, passIndex, variants)"]
    K --> L["VariantChainWriter.WriteStage(...)"]
    L --> M{variants.IsSplitting && subPrograms.Count > 1?}
    M -- Yes --> N["Write variant body to <variantKey>.hlsl file"]
    N --> O["Add file to variants.Files"]
    N --> P["writer.Line('#include \"' + variantKey + '.hlsl\"')"]
    M -- No --> Q["Write variant body inline"]
    Q --> R["writer.Line('ENDHLSL')"]
    R --> S["new ShaderLabDocument(writer.ToString(), variants.Files)"]
    S --> T["Return ShaderLabDocument"]

    classDef default fill:#ECEFF1,stroke:#333,stroke-width:2px;
    classDef method fill:#E8F5E9,stroke:#4CAF50,stroke-width:2px;
    classDef decision fill:#CFD8DC,stroke:#607D8B,stroke-width:2px;
    classDef data fill:#F3E5F5,stroke:#9C27B0,stroke-width:2px;

    class A,C,G,I,K,L method;
    class B data;
    class D,E,P,Q,R,S output;
    class F,H,J,M decision;
    class N,O file_operation;
```
Sources:
- [Unity/ShaderLab/ShaderLabWriter.cs:26-26]()
- [Unity/ShaderLab/ShaderLabWriter.cs:37-45]()
- [Unity/ShaderLab/ShaderLabWriter.cs:22-75]()
- [Unity/ShaderLab/VariantChainWriter.cs:127-127]()
- [Unity/ShaderLab/VariantChainWriter.cs:149-157]()
- [ShaderDecompilerSettings.cs:36-36]()

## Generated Name Legend

When splitting files or even when keeping them inline, the decompiled HLSL might contain generated names for elements that were stripped or unstructured in the original binary. To aid readability and understanding, `GeneratedNameLegend.For` [Unity/ShaderLab/GeneratedNameLegend.cs:20-50]() generates a comment explaining these markers. This legend is appended to the shader body if any generated names like `_Stripped_`, `_UnstructuredBlock`, or `_UnmappedRegion` are present [Unity/ShaderLab/GeneratedNameLegend.cs:20-50](). This helps users distinguish between authored names (which might correspond to CPU-side properties) and automatically generated placeholders.
Sources:
- [Unity/ShaderLab/GeneratedNameLegend.cs:20-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/Backend/EmissionPlan.cs](Pipeline/Backend/EmissionPlan.cs)
- [Pipeline/Native/NativeLibraryResolver.cs](Pipeline/Native/NativeLibraryResolver.cs)
- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Spirv/Decoration.cs](Spirv/Decoration.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page provides definitions for key terms and concepts used within the Ruri.ShaderDecompiler codebase. It aims to clarify the purpose, implementation, and relationships of various components, offering a technical reference for developers working with the decompiler.

## Core Shader Binary Formats

### SPIR-V
SPIR-V (Standard Portable Intermediate Representation - V) is a Khronos Group-defined intermediate language for parallel computation and graphics. It is a binary format that represents shaders in a hardware-agnostic way, allowing them to be compiled for various graphics APIs (Vulkan, OpenGL, OpenCL, etc.). In Ruri.ShaderDecompiler, SPIR-V serves as the primary intermediate representation for all shaders after the initial frontend conversion.
Sources: [DecompileContract.cs:24-25]()

### DXBC/DXIL
DXBC (DirectX Bytecode) and DXIL (DirectX Intermediate Language) are Microsoft's proprietary shader binary formats for DirectX.
*   **DXBC**: The legacy format used for shader models up to 5.x. [DecompileContract.cs:17-18]()
*   **DXIL**: A newer, LLVM-based intermediate representation used for DirectX 12 and later. It can exist as raw LLVM bitcode or within a container. [DecompileContract.cs:20-21]()

The decompiler handles both formats, converting them to SPIR-V using native tools like `dxil-spirv-c-shared.dll` [Native/NativeLibraryResolver.cs:7-9]().

### SMOL-V
SMOL-V is a compact, optimized binary format for SPIR-V, often used by Unity to reduce shader size. The Ruri.ShaderDecompiler includes functionality to decode SMOL-V back into standard SPIR-V for processing.
Sources: (Implicit from Unity integration context, not explicitly defined as a term in provided files, but mentioned in the TOC)

## Decompilation Pipeline Concepts

### DecompileStage
An enumeration representing the various stages of the decompilation pipeline. It tracks the progress of a decompile operation and is reported on failure to pinpoint where an issue occurred.
Examples include `FrontendConversion`, `ScalarLayoutNormalization`, `ConstantBufferStructuring`, `SymbolInjection`, and `SourceEmission`.
Sources: [DecompileContract.cs:31-57]()

### PipelineStage
An enumeration representing the type of shader stage (e.g., Vertex, Fragment, Compute, RayGeneration). This information is read from the module's entry point, rather than external tables, to ensure accuracy.
Sources: [DecompileContract.cs:113-131]()

### CpuAdmissionGate
(Not explicitly defined in provided files, but mentioned in TOC as part of batch decompilation and concurrency)
This likely refers to a mechanism for CPU-aware throttling during batch decompilation, managing the number of concurrent operations to prevent system overload.

## Backend Emission

### EmissionPlan
A class that encapsulates all the decisions and metadata required by the source backend (e.g., `spirv-cross`) to emit high-level source code from a SPIR-V module. It includes information that the SPIR-V module itself cannot carry, such as the target language (`EmitLanguage`), vertex attribute semantics, and details about flattened blocks.
Sources: [Pipeline/Backend/EmissionPlan.cs:39-50]()

### EmitLanguage
An enumeration within `EmissionPlan` that specifies the target source language for emission. Currently, this is either `Hlsl` or `Glsl`. GLSL is used for specific shader types (ray-tracing, mesh, buffer-device-address) that the backend might not fully support in HLSL.
Sources: [Pipeline/Backend/EmissionPlan.cs:8-12](), [Pipeline/Backend/EmissionPlan.cs:41]()

### FlattenedBlock
A record within `EmissionPlan` that describes a constant buffer (or similar block) whose members will be "flattened" by the backend. This means that instead of being accessed as `block.member`, they are accessed as `block_member`. The `AuthoredMembers` list specifies which members should have their original, authored names restored, while others will retain generated placeholder names.
Sources: [Pipeline/Backend/EmissionPlan.cs:29-36]()

### AuthoredMembers
A property within `FlattenedBlock` that is a list of `uint` IDs. These IDs correspond to the member indices whose names should be restored to their bare symbols in the emitted source code. Members not in this list will keep their generated `variable_member` names.
Sources: [Pipeline/Backend/EmissionPlan.cs:29]()

### VertexAttributeSemantic
A record within `EmissionPlan` that associates a SPIR-V `Location` with a D3D `Semantic` string for vertex inputs. This is crucial for correctly declaring vertex shader inputs in HLSL.
Sources: [Pipeline/Backend/EmissionPlan.cs:15]()

## SPIR-V Module Model & Analysis

### Decoration
A static class containing `const uint` fields that represent SPIR-V decoration IDs. Decorations are metadata attached to SPIR-V instructions or operands, providing additional information about their meaning or layout. Examples include `Block`, `BufferBlock`, `Location`, `Binding`, `DescriptorSet`, and `Offset`. These are distinct from opcodes and are used extensively for resource binding, block layout, and matrix packing.
Sources: [Spirv/Decoration.cs:11-41]()

### BufferBlock
A specific `Decoration` ID (`3`) used to mark a uniform block as a storage buffer (SSBO) in SPIR-V 1.0 modules. This is important because the dedicated `StorageBuffer` storage class was only introduced in SPIR-V 1.3. Without this decoration, older SSBOs would be incorrectly identified as uniform buffers.
Sources: [Spirv/Decoration.cs:20-25]()

### descriptor set/binding
These are SPIR-V decorations (`DescriptorSet` and `Binding`) that specify how resources are organized and bound in a shader.
*   **DescriptorSet**: A grouping of resources (e.g., textures, samplers, uniform buffers) that can be bound together. [Spirv/Decoration.cs:37]()
*   **Binding**: The specific index within a descriptor set where a resource is located. [Spirv/Decoration.cs:36]()

## Unity Integration

### keyword universe
In the context of Unity ShaderLab, the "keyword universe" refers to the set of all keywords declared for a shader pass using `#pragma multi_compile_local`. These keywords define the different permutations (variants) of a shader that the Unity compiler will generate. The `VariantChainWriter` is responsible for declaring these keywords.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:4-5](), [Unity/ShaderLab/VariantChainWriter.cs:63-67]()

### stage guard
A preprocessor directive, typically `#ifdef SHADER_STAGE_*`, used in Unity ShaderLab to conditionally compile code based on the shader stage (e.g., vertex, fragment). This prevents collisions between declarations from different stages within a single ShaderLab source file.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:13-16](), [Unity/ShaderLab/VariantChainWriter.cs:129-133]()

### catch-all branch
In Unity ShaderLab's variant chain, this refers to the final `#else` block in an `#if / #elif / #else` sequence. Every possible keyword permutation must resolve to a shader body; if a permutation falls through all specific `#if` and `#elif` conditions, it will execute the code in the `#else` block. This prevents "Did not find shader kernel 'main'" errors.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:19-21]()

### SymbolStripped
(Not explicitly defined in provided files, but mentioned in TOC)
This likely refers to a state where a shader binary has had its original, human-readable symbols (like variable names, function names) removed, often for optimization or obfuscation. The decompiler's goal is to restore these symbols where possible.

### unstructured block
(Not explicitly defined in provided files, but mentioned in TOC)
This likely refers to a block of memory or data in a shader (e.g., a constant buffer) that lacks clear, named member definitions, appearing as a flat array of bytes or scalars. The decompiler's constant buffer structuring passes aim to rebuild these into typed structs with named members.

## Other Terms

### ShaderBinaryFormat
An enumeration that identifies the container format of a compiled shader binary, such as `Dxbc`, `Dxil`, or `SpirV`. `Unknown` allows for automatic detection based on magic bytes. This refers to the container, not necessarily the shader model.
Sources: [DecompileContract.cs:12-25]()

### NativeLibraryResolver
A utility class responsible for locating and loading native libraries (e.g., `dxil-spirv-c-shared.dll`) required by the decompiler. It probes various directories, including NuGet runtime folders and the assembly's own directory, to ensure the correct native binaries are found.
Sources: [Pipeline/Native/NativeLibraryResolver.cs:22-23]()

### DecompileOptions
A class that holds engine-agnostic settings for a decompilation operation. This includes the input `ShaderBinaryFormat`, optional `Symbols` for naming, `UnityMetadata` for Unity-specific context, the target `ShaderModel`, and an optional `SymbolEnricher` callback. It also allows specifying a `DebugDumpDirectory` for diagnostic output.
Sources: [DecompileContract.cs:60-103]()

### DecompileResult
A class that encapsulates the outcome of a decompilation, including whether it was `Success`, the `SourceCode`, `ErrorMessage` on failure, the `FailedStage`, and various intermediate SPIR-V snapshots for debugging.
Sources: [DecompileContract.cs:141-183]()

## Diagrams

### Diagram: Decompile Pipeline Stages and Data Flow
```mermaid
graph TD
    A[Shader Binary Input] --> B{Detect Format};
    B -- DXBC/DXIL --> C[FrontendConversion (dxil-spirv)];
    B -- SPIR-V --> D[SpirV Input];
    C --> E[SPIR-V Module];
    D --> E;
    E -- DecompileStage.FrontendConversion --> F[ScalarLayoutNormalization];
    F -- DecompileStage.ScalarLayoutNormalization --> G[InterstageSlotAssignment];
    G -- DecompileStage.InterstageSlotAssignment --> H[ConstantBufferStructuring];
    H -- DecompileStage.ConstantBufferStructuring --> I[SymbolEnrichment (Optional)];
    I --> J[SymbolInjection];
    J -- DecompileStage.SymbolInjection --> K[SourceEmission (spirv-cross)];
    K -- DecompileStage.SourceEmission --> L[High-Level Source Output];

    subgraph "DecompileResult Snapshots"
        E -- SpirvAfterFrontend --> M[SpirvAfterFrontend];
        H -- SpirvAfterStructuring --> N[SpirvAfterStructuring];
        J -- SpirvAfterSymbolInjection --> O[SpirvAfterSymbolInjection];
        K -- FinalSpirv --> P[FinalSpirv];
    end

    L --> Q[DecompileResult.SourceCode];
    Q --> R[ShaderLabWriter (Unity)];
    R --> S[ShaderLabDocument];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [DecompileContract.cs:31-57](), [DecompileContract.cs:159-170](), [Unity/ShaderLab/ShaderLabWriter.cs:11]()

### Diagram: EmissionPlan and its Components
```mermaid
classDiagram
    class "EmissionPlan" {
        +EmitLanguage Language
        +List~VertexAttributeSemantic~ VertexAttributes
        +List~FlattenedBlock~ FlattenedBlocks
        +EntryPointSelection EntryPoint
        +uint ShaderModel
    }

    class "EmitLanguage" {
        Hlsl
        Glsl
    }

    class "VertexAttributeSemantic" {
        +uint Location
        +string Semantic
    }

    class "FlattenedBlock" {
        +uint VariableId
        +uint StructTypeId
        +IReadOnlyList~uint~ AuthoredMembers
    }

    "EmissionPlan" *-- "EmitLanguage" : "has"
    "EmissionPlan" *-- "VertexAttributeSemantic" : "contains"
    "EmissionPlan" *-- "FlattenedBlock" : "contains"
```
Sources: [Pipeline/Backend/EmissionPlan.cs:8-12](), [Pipeline/Backend/EmissionPlan.cs:15](), [Pipeline/Backend/EmissionPlan.cs:29-36](), [Pipeline/Backend/EmissionPlan.cs:39-50]()

### Diagram: Unity ShaderLab Variant Chain Writing
```mermaid
graph TD
    A[UnityShaderMetadata] --> B[ShaderLabWriter.WriteSplit];
    B --> C[IndentedWriter];
    C --> D[WriteProperties];
    C --> E[WriteSubShader];
    E --> F[WritePass];
    F --> G[VariantChainWriter.WriteProgram];

    subgraph "VariantChainWriter.WriteProgram"
        G --> H[HLSLPROGRAM block];
        H --> I[#pragma target 5.0];
        H --> J[#pragma use_dxc];
        H --> K[#include "HLSLSupport.cginc"];
        H --> L[Stage Pragmas (e.g., #pragma vertex main)];
        H --> M[EffectiveKeywordNames];
        M --> N[#pragma multi_compile_local _ KEYWORD];
        N --> O[WriteStage (per stage)];
    end

    subgraph "VariantChainWriter.WriteStage"
        O --> P[#ifdef SHADER_STAGE_* (stage guard)];
        P --> Q[Group SubPrograms by KeywordIndices];
        Q -- Single Group --> R[WriteVariantHeader];
        Q -- Single Group --> S[WriteBody (inline)];
        Q -- Multiple Groups --> T[#if KEYWORD_CONDITION];
        T --> U[WriteVariantHeader];
        T --> V[WriteBody (split or inline)];
        V --> W[#elif KEYWORD_CONDITION];
        W --> X[WriteVariantHeader];
        X --> Y[WriteBody (split or inline)];
        Y --> Z[#else (catch-all branch)];
        Z --> AA[WriteVariantHeader];
        AA --> BB[WriteBody (split or inline)];
        BB --> CC[#endif];
        CC --> DD[ENDHLSL];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style DD fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Unity/ShaderLab/ShaderLabWriter.cs:22-46](), [Unity/ShaderLab/VariantChainWriter.cs:23-77](), [Unity/ShaderLab/VariantChainWriter.cs:107-158]()