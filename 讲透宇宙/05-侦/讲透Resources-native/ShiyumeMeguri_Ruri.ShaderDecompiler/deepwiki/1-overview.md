<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 1 Overview · fetched 2026-11-16 -->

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

