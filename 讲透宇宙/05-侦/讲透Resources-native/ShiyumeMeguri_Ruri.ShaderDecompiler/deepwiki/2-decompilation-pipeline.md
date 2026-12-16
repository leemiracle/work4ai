<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 2 Decompilation Pipeline · fetched 2026-11-16 -->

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

