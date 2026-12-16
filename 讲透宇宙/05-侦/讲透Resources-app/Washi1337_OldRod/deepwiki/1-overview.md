<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/Recompiler.md](doc/Recompiler.md)
- [doc/example-config.json](doc/example-config.json)
- [doc/index.md](doc/index.md)
- [src/OldRod.Core/CodeGen/VmHelper.cs](src/OldRod.Core/CodeGen/VmHelper.cs)
- [src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs](src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs)
- [src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs](src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs)
- [src/OldRod.Core/OldRod.Core.csproj](src/OldRod.Core/OldRod.Core.csproj)
- [src/OldRod.Core/Recompiler/RecompilerService.cs](src/OldRod.Core/Recompiler/RecompilerService.cs)
- [src/OldRod/Json/ConstantsConfiguration.cs](src/OldRod/Json/ConstantsConfiguration.cs)

</details>



Project OldRod is an automated command-line utility and core library designed to disassemble .NET assemblies protected by the KoiVM virtualisation plugin for ConfuserEx [README.md:1-5](). Beyond disassembly, OldRod performs advanced abstract interpretation and translation to recompile virtualised method bodies back into standard .NET Common Intermediate Language (CIL), recovering the original application logic [README.md:1-5]().

Sources: [README.md:1-5]()

## Solution Layout and Core Projects

The OldRod solution is partitioned into modular components that separate the command-line frontend, core devirtualisation engine, and processing pipelines. 

- **`OldRod` (CLI Frontend)**: Handles command-line option parsing, logging setup, user interaction, and configuration file deserialisation (such as mapping custom opcodes via `ConstantsConfiguration`) [src/OldRod/Json/ConstantsConfiguration.cs:25-66]().
- **`OldRod.Pipeline`**: Manages the multi-stage orchestration framework (`IStage`, `DevirtualisationContext`) that drives the devirtualisation process from module loading to final assembly serialisation [doc/index.md:8-26]().
- **`OldRod.Core`**: Houses the core architectural models, instruction definitions, disassembly engine, data-flow analysis (`ProgramState`, `RegisterState`, `StackState`), IL and CIL abstract syntax trees (ASTs), and the recompilation engine (`RecompilerService`) [src/OldRod.Core/OldRod.Core.csproj:3-15]().

External dependencies include [AsmResolver](https://github.com/Washi1337/AsmResolver) for .NET PE metadata inspection (`AsmResolver.DotNet`) [src/OldRod.Core/OldRod.Core.csproj:20-20]() and [Rivers](https://github.com/Washi1337/Rivers) for graph analysis [src/OldRod.Core/OldRod.Core.csproj:17-17]().

Sources: [src/OldRod.Core/OldRod.Core.csproj:3-21](), [src/OldRod/Json/ConstantsConfiguration.cs:25-66]()

## High-Level Devirtualisation Flow

The high-level data flow transitions from a protected Portable Executable (PE) through various analysis and transformation phases until it yields a clean, recompiled .NET assembly. The core orchestrator sequences these operations through the pipeline stages, converting stack-based VM bytecode into variable-based IL ASTs, translating those into CIL ASTs with recovered type information, and finally emitting valid CIL instructions [doc/index.md:6-26]().

### High-Level Devirtualisation Flow

```mermaid
graph TD
    ProtectedPE["Protected PE Module"] --> |"Loaded via AsmResolver"| PipelineOrchestrator["OldRod.Pipeline.Devirtualiser"]
    PipelineOrchestrator --> |"1. Locate VM Constants & Streams"| ConstantsStage["Constants & OpCode Resolution"]
    ConstantsStage --> |"2. Disassemble VM Bytecode"| DisassemblyEngine["OldRod.Core.Disassembly.VMFunction"]
    DisassemblyEngine --> |"3. Build IL AST & Optimise"| ILAstLayer["OldRod.Core.AST.ILCompilationUnit"]
    ILAstLayer --> |"4. Type Inference & CIL AST"| CilAstLayer["OldRod.Core.AST.CilCompilationUnit"]
    CilAstLayer --> |"5. Method Body Generation"| MethodGenerator["OldRod.Core.CodeGen.CilMethodBodyGenerator"]
    MethodGenerator --> RecompiledPE["Recompiled CIL Module"]
```

Sources: [doc/index.md:6-26]()

## Child Pages

For detailed technical documentation on specific subsystems, consult the following child pages:

- **[Getting Started & Build](#1.1)** — Covers solution structure, project files, the `Rivers` git submodule dependency, target `AsmResolver` NuGet versions, Continuous Integration configurations via AppVeyor, and local build instructions [README.md:3-44]().
- **[KoiVM Architecture Primer](#1.2)** — Details the inner architecture of the KoiVM virtual machine, including registers (`VMRegisters`), flags (`VMFlags`), stack slots, the `#Koi` metadata stream, export tables, and entry keys [src/OldRod/Json/ConstantsConfiguration.cs:31-98]().

Sources: [README.md:3-44](), [src/OldRod/Json/ConstantsConfiguration.cs:31-98]()

---

