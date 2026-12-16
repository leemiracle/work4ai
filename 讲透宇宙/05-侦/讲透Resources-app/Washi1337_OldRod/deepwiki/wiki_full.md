# Page: Overview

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

# Page: Getting Started & Build

# Getting Started & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [OldRod.sln](OldRod.sln)
- [appveyor.yml](appveyor.yml)
- [src/OldRod.Core/Disassembly/Inference/IExitKeyResolver.cs](src/OldRod.Core/Disassembly/Inference/IExitKeyResolver.cs)
- [src/OldRod.Pipeline/OldRod.Pipeline.csproj](src/OldRod.Pipeline/OldRod.Pipeline.csproj)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs)
- [src/OldRod/OldRod.csproj](src/OldRod/OldRod.csproj)
- [src/OldRod/packages.config](src/OldRod/packages.config)

</details>



## Purpose and Scope

This page documents the solution layout, project structure, external dependencies, submodule configuration, continuous integration setup, and build instructions for `OldRod`. 

Sources: [OldRod.sln:1-44](), [appveyor.yml:1-22]()

---

## Solution Layout and Projects

The `OldRod` solution (`OldRod.sln`) aggregates four primary projects organized into `src/` and `deps/` directories. 

```mermaid
graph TD
    Solution["OldRod.sln"] --> OldRodExe["OldRod\n(src/OldRod/OldRod.csproj)"]
    Solution --> OldRodPipeline["OldRod.Pipeline\n(src/OldRod.Pipeline/OldRod.Pipeline.csproj)"]
    Solution --> OldRodCore["OldRod.Core\n(src/OldRod.Core/OldRod.Core.csproj)"]
    Solution --> RiversLib["Rivers\n(deps/Rivers/Rivers/Rivers.csproj)"]

    OldRodExe --> OldRodCore
    OldRodExe --> OldRodPipeline
    OldRodPipeline --> OldRodCore
    OldRodPipeline --> RiversLib
```
*Figure 1.1.1: Solution structure and project reference hierarchy.*

Sources: [OldRod.sln:1-44](), [src/OldRod/OldRod.csproj:1-30](), [src/OldRod.Pipeline/OldRod.Pipeline.csproj:1-17]()

### Project Breakdown

| Project Name | Path | Target Framework(s) | Output Type | Description |
| :--- | :--- | :--- | :--- | :--- |
| `OldRod` | `src/OldRod/OldRod.csproj` | `net471`, `netcoreapp3.1` | `Exe` | Command-line frontend, argument parser, and orchestration entry point. [src/OldRod/OldRod.csproj:11-13]() |
| `OldRod.Pipeline` | `src/OldRod.Pipeline/OldRod.Pipeline.csproj` | `netstandard2.0` | Library | Devirtualisation pipeline stages, AST transforms, and instruction recompilers. [src/OldRod.Pipeline/OldRod.Pipeline.csproj:11-12]() |
| `OldRod.Core` | `src/OldRod.Core/OldRod.Core.csproj` | (Implicitly via solution/pipeline) | Library | Core data models, architecture specifications, disassembly, and emulation logic. [OldRod.sln:5-6]() |
| `Rivers` | `deps/Rivers/Rivers/Rivers.csproj` | (Submodule) | Library | Control flow graph and graph analysis dependency library. [OldRod.sln:9-10](), [.gitmodules:1-3]() |

Sources: [OldRod.sln:1-44](), [src/OldRod/OldRod.csproj:1-30](), [src/OldRod.Pipeline/OldRod.Pipeline.csproj:1-17](), [.gitmodules:1-3]()

---

## Rivers Submodule Dependency

`OldRod` relies on the `Rivers` library for control-flow graph manipulation and analysis. `Rivers` is integrated via a Git submodule located at `deps/Rivers`.

```ini
[submodule "src/Rivers"]
	path = deps/Rivers
	url = https://github.com/Washi1337/Rivers
```

Sources: [.gitmodules:1-3]()

To initialise and clone the submodule during setup, execute:
```cmd
git submodule update --init
```
Sources: [appveyor.yml:10-11]()

---

## NuGet Packages and External Dependencies

The `OldRod` executable project explicitly consumes the following NuGet packages:
- `Newtonsoft.Json` (`Version="13.0.3"`) for configuration parsing [src/OldRod/OldRod.csproj:20]()
- `System.Drawing.Common` (`Version="6.0.0"`) for rendering/graphics utilities [src/OldRod/OldRod.csproj:21]()
- `Microsoft.NETFramework.ReferenceAssemblies` (`Version="1.0.3"`) for targeting .NET Framework build compatibility [src/OldRod/OldRod.csproj:22-25]()

Sources: [src/OldRod/OldRod.csproj:19-26]()

---

## Continuous Integration (AppVeyor)

`OldRod` uses AppVeyor for automated builds on the `master` branch under the `Visual Studio 2022` environment image.

```mermaid
graph TD
    Start["Git Push / Build Trigger"] --> Init["git submodule update --init"]
    Init --> Restore["nuget restore"]
    Restore --> Build["msbuild OldRod.sln /p:Configuration=Release"]
    Build --> Artifacts["Collect src/OldRod/bin/Release"]
```
*Figure 1.1.2: AppVeyor CI build pipeline workflow.*

Sources: [appveyor.yml:1-22]()

The build configuration executes the following lifecycle:
1. **Branch Filter**: Restricted to `master`. [appveyor.yml:2-4]()
2. **Environment**: `Visual Studio 2022`, Release configuration, versioning scheme `0.10.{build}`. [appveyor.yml:6-8]()
3. **Install Phase**: Initializes submodules (`git submodule update --init`). [appveyor.yml:10-11]()
4. **Before Build**: Restores NuGet dependencies (`nuget restore`). [appveyor.yml:13-14]()
5. **Build Phase**: Compiles `OldRod.sln` with minimal verbosity. [appveyor.yml:16-18]()
6. **Artifacts**: Archives release binaries from `src/OldRod/bin/Release`. [appveyor.yml:20-22]()

Sources: [appveyor.yml:1-22]()

---

## How to Build and Run

### Prerequisites
- Visual Studio 2022 or the .NET SDK (`netcoreapp3.1` and .NET Framework 4.7.1 targeting packs).
- Git (with submodule support).

### Building Locally

1. Clone the repository including submodules:
   ```cmd
   git clone --recursive https://github.com/Washi1337/OldRod.git
   cd OldRod
   ```
   Sources: [.gitmodules:1-3](), [appveyor.yml:10-11]()

2. Restore NuGet dependencies and build via the .NET CLI or MSBuild:
   ```cmd
   nuget restore OldRod.sln
   dotnet build OldRod.sln -c Release
   ```
   Sources: [appveyor.yml:14-18]()

### Running OldRod

The compiled executable is placed under `src/OldRod/bin/Release/netcoreapp3.1/OldRod.exe` (or `net471/OldRod.exe`). 

Run the executable via the command-line interface:
```cmd
OldRod.exe <protected_assembly.exe> [options]
```
Sources: [src/OldRod/OldRod.csproj:11](), [appveyor.yml:20-22]()

---

# Page: KoiVM Architecture Primer

# KoiVM Architecture Primer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/KoiStream.cs](src/OldRod.Core/Architecture/KoiStream.cs)
- [src/OldRod.Core/Architecture/Utils.cs](src/OldRod.Core/Architecture/Utils.cs)
- [src/OldRod.Core/Architecture/VMExportInfo.cs](src/OldRod.Core/Architecture/VMExportInfo.cs)
- [src/OldRod.Core/Architecture/VMFunctionSignature.cs](src/OldRod.Core/Architecture/VMFunctionSignature.cs)
- [src/OldRod.Core/Architecture/VMRegisters.cs](src/OldRod.Core/Architecture/VMRegisters.cs)
- [src/OldRod.Core/Architecture/VMType.cs](src/OldRod.Core/Architecture/VMType.cs)
- [src/OldRod.Pipeline/KoiVmAwareStreamReader.cs](src/OldRod.Pipeline/KoiVmAwareStreamReader.cs)

</details>



## Purpose and Scope

This page documents the foundational architecture concepts of the KoiVM virtual machine as modeled within OldRod (`OldRod.Core.Architecture`). It details the virtual machine registers, operand types, stack management structures, the custom `#Koi` metadata stream layout, and virtual method export definitions. 

---

## Virtual Machine Registers and Data Types

KoiVM utilises a register-based virtual machine architecture equipped with general-purpose registers, pointer registers, flags, and stack control pointers. OldRod models these registers using the `VMRegisters` enumeration.

```csharp
public enum VMRegisters
{
    R0 = 0, R1 = 1, R2 = 2, R3 = 3,
    R4 = 4, R5 = 5, R6 = 6, R7 = 7,
    BP = 8,
    SP = 9,
    IP = 10,
    FL = 11,
    K1 = 12,
    K2 = 13,
    M1 = 14,
    M2 = 15,
    Max
}
```

* **General-Purpose Registers (`R0`-`R7`)**: Used for intermediate arithmetic, logical operations, and local variable storage.
* **Base Pointer (`BP`)**: Points to the base of the current virtual stack frame.
* **Stack Pointer (`SP`)**: Points to the top of the virtual stack.
* **Instruction Pointer (`IP`)**: Tracks the current execution offset within the virtual bytecode stream.
* **Flags Register (`FL`)**: Stores conditional status flags resulting from comparison and arithmetic operations.
* **Constants & Managed Pointers (`K1`, `K2`, `M1`, `M2`)**: Auxiliary registers used for constant loading and metadata mapping.

Data types manipulated by the virtual machine are categorised via the `VMType` enum, which maps stack behaviors to primitive and reference types.

```mermaid
graph TD
    A["VMRegisters"] -->|"Models"| B["R0-R7, BP, SP, IP, FL, K1, K2, M1, M2"]
    C["VMType"] -->|"Categorises"| D["Unknown, Object, Pointer, Byte, Word, Dword, Qword, Real32, Real64"]
    E["Utils"] -->|"Defines Stack Behaviour"| F["_argumentTypes & _resultTypes mappings"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/OldRod.Core/Architecture/VMRegisters.cs:17-41`(), `src/OldRod.Core/Architecture/VMType.cs:17-31`(), `src/OldRod.Core/Architecture/Utils.cs:27-64`()*

---

## The `#Koi` Metadata Stream

Protected assemblies obfuscated with KoiVM introduce a custom metadata stream named `#Koi`. OldRod integrates with AsmResolver's metadata reading pipeline via `KoiVmAwareStreamReader` to intercept and parse this stream into a `KoiStream` instance.

The stream begins with a 4-byte signature (`0x68736966`), followed by counts for metadata references, strings, and exports.

```mermaid
graph TD
    A["KoiVmAwareStreamReader"] -->|"Detects #Koi stream"| B["KoiStream"]
    B -->|"Reads Header"| C["Magic Signature (0x68736966)"]
    B -->|"Parses Compressed UInts"| D["References (MetadataToken)"]
    B -->|"Decodes UTF-16"| E["Strings"]
    B -->|"Parses Export Blocks"| F["VMExportInfoCollection"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/OldRod.Core/Architecture/KoiStream.cs:28-83`(), `src/OldRod.Pipeline/KoiVmAwareStreamReader.cs:26-58`()*

### Stream Parsing Mechanics

The `KoiStream` class constructor executes the parsing procedure:
1. Validates the magic signature integer (`0x68736966`), raising a warning if it diverges (`src/OldRod.Core/Architecture/KoiStream.cs:38-43`()).
2. Reads compressed unsigned integers representing metadata reference IDs and decodes coded tokens into standard `MetadataToken` instances (`src/OldRod.Core/Architecture/KoiStream.cs:49-54`()).
3. Reads UTF-16 string entries and stores them in `Strings` (`src/OldRod.Core/Architecture/KoiStream.cs:56-65`()).
4. Iterates over export entries, instantiating `VMExportInfo` structures via `VMExportInfo.FromReader` (`src/OldRod.Core/Architecture/KoiStream.cs:67-82`()).

Members referenced within virtual instructions are resolved against the target module using `KoiStream.ResolveReference`:

```csharp
public IMetadataMember ResolveReference(ILogger logger, int instructionOffset, uint id, params TableIndex[] expectedMembers)
```
If a reference ID is missing or fails resolution within `ResolutionContext`, a `DisassemblyException` is thrown (`src/OldRod.Core/Architecture/KoiStream.cs:108-130`()).

*Sources: `src/OldRod.Core/Architecture/KoiStream.cs:28-160`()*

---

## Exports, Function Signatures, and Entry Keys

Virtual methods are exposed through export entries stored in the `#Koi` stream. Each export is encapsulated by the `VMExportInfo` class.

```csharp
public class VMExportInfo
{
    public uint EntrypointAddress { get; set; }
    public uint EntryKey { get; set; }
    public bool IsSignatureOnly => EntrypointAddress == 0;
    public VMFunctionSignature Signature { get; set; }
}
```

* **`EntrypointAddress`**: The virtual bytecode address where execution of the method begins. If zero (`IsSignatureOnly`), the export acts purely as a signature descriptor for intra-linked methods referenced via instructions like `ldftn` (`src/OldRod.Core/Architecture/KoiStream.cs:73-80`(), `src/OldRod.Core/Architecture/VMExportInfo.cs:36-48`()).
* **`EntryKey`**: A cryptographic or mathematical obfuscation key required to decrypt or initialise the virtual function's entry block.
* **`Signature`**: An instance of `VMFunctionSignature` detailing the function flags, parameter metadata tokens, and return type token (`src/OldRod.Core/Architecture/VMFunctionSignature.cs:23-43`()).

```mermaid
graph TD
    A["KoiStream"] -->|"Populates"| B["VMExportInfo"]
    B -->|"Contains Entry Data"| C["EntrypointAddress & EntryKey"]
    B -->|"Parses Signature"| D["VMFunctionSignature"]
    D -->|"Holds Tokens"| E["ParameterTokens & ReturnToken"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/OldRod.Core/Architecture/VMExportInfo.cs:21-60`(), `src/OldRod.Core/Architecture/VMFunctionSignature.cs:23-66`()*

---

# Page: Command-Line Frontend

# Command-Line Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Pipeline/DevirtualisationOptions.cs](src/OldRod.Pipeline/DevirtualisationOptions.cs)
- [src/OldRod/CommandLine/CommandLineSwitches.cs](src/OldRod/CommandLine/CommandLineSwitches.cs)
- [src/OldRod/Program.cs](src/OldRod/Program.cs)

</details>



## Purpose and Scope
This page provides a high-level overview of the OldRod executable frontend (`OldRod.exe`), which serves as the primary terminal user interface (TUI) and orchestrator for the devirtualisation toolchain. The frontend is responsible for parsing command-line arguments, displaying the ASCII banner and application information, constructing the `DevirtualisationOptions` configuration object, setting up logging, and invoking the core pipeline.

For detailed information on specific configuration options and switches, see [Options and Switches](#2.1). For details on the logging abstractions and outputs, see [Logging Infrastructure](#2.2).

Sources: `[src/OldRod/Program.cs:34-161]()`, `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-23]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-36]()`

---

## Architecture Overview

The command-line frontend acts as the bridge between raw user inputs (arguments, configuration files) and the core pipeline library (`OldRod.Pipeline`). Upon execution of `Program.Main`, the application prints its ASCII signature banner, parses command-line switches, populates a `DevirtualisationOptions` instance, and delegates execution to the `Devirtualiser`.

```mermaid
graph TD
    subgraph "OldRod Executable"
        A["Program.Main"] --> B["Program.PrintAbout"]
        B --> C["CommandLineSwitches"]
        C --> D["DevirtualisationOptions"]
    end
    subgraph "OldRod.Pipeline"
        D --> E["Devirtualiser"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2.1: High-level command-line frontend execution flow.*

Sources: `[src/OldRod/Program.cs:156-161]()`, `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-25]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-36]()`

---

## Option Parsing and Configuration

Command-line options are declared statically within `CommandLineSwitches` as collections of switch identifiers and descriptions. The frontend interprets these switches to populate the properties of `DevirtualisationOptions`, which configures file paths, runtime discovery flags, metadata tokens, export/method filtering, and dump behaviors.

For details on all available switches, option fields, and JSON configuration support, see [Options and Switches](#2.1).

Sources: `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-152]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-190]()`

---

## User Interface and Logging

The frontend features a TUI startup routine (`PrintAbout`) that conditionally renders an aligned Magikarp ASCII graphic using `ConsoleAsciiImage` when console buffer dimensions allow, falling back to a plain text summary otherwise. It gathers version metadata across assemblies (`OldRod`, `ILogger`, `Devirtualiser`, `AssemblyDefinition`, and `Rivers`) and prints diagnostic information.

```mermaid
graph TD
    subgraph "Frontend Presentation Layer"
        P["Program"] --> W["Program.WriteAlignedAbout"]
        P --> F["Program.WriteFallbackAbout"]
        W --> M["ConsoleAsciiImage"]
        W --> V["FileVersionInfo"]
        F --> V
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2.2: User interface assembly version gathering and banner rendering.*

For details on the underlying logging framework (`ILogger`, `ConsoleLogger`, `FilteredLogger`, `LoggerCollection`, and file loggers), see [Logging Infrastructure](#2.2).

Sources: `[src/OldRod/Program.cs:38-127]()`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:73-77]()`

---

# Page: Options and Switches

# Options and Switches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Recompiler/IL/SimpleOpCodeRecompiler.cs](src/OldRod.Core/Recompiler/IL/SimpleOpCodeRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs](src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs](src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs](src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs](src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs)
- [src/OldRod.Pipeline/DevirtualisationOptions.cs](src/OldRod.Pipeline/DevirtualisationOptions.cs)
- [src/OldRod.Pipeline/IdSelection.cs](src/OldRod.Pipeline/IdSelection.cs)
- [src/OldRod.Pipeline/OutputOptions.cs](src/OldRod.Pipeline/OutputOptions.cs)
- [src/OldRod/CommandLine/CommandLineParser.cs](src/OldRod/CommandLine/CommandLineParser.cs)
- [src/OldRod/CommandLine/CommandLineSwitch.cs](src/OldRod/CommandLine/CommandLineSwitch.cs)
- [src/OldRod/CommandLine/CommandLineSwitches.cs](src/OldRod/CommandLine/CommandLineSwitches.cs)
- [src/OldRod/CommandLine/CommandParseResult.cs](src/OldRod/CommandLine/CommandParseResult.cs)
- [src/OldRod/Program.cs](src/OldRod/Program.cs)

</details>



This section covers the configuration architecture of OldRod, detailing command-line switches, the argument parsing subsystem, core devirtualisation options, output directory hierarchies, selection filters, and JSON-based opcode configuration handling.

---

## Command-Line Parser and Switches

OldRod parses command-line inputs via `CommandLineParser`, mapping arguments to defined `CommandLineSwitch` instances and accumulating them into a `CommandParseResult` [src/OldRod/CommandLine/CommandParseResult.cs:21-52]. Switches are split into flags (boolean toggles) and options (taking an argument value) [src/OldRod/CommandLine/CommandLineParser.cs:26-34].

```mermaid
graph TD
    subgraph Natural_Language_Space
        CLI["Command-Line Arguments"] --> Parser["CLI Parser"]
    end

    subgraph Code_Entity_Space
        Parser --> CP["CommandLineParser [src/OldRod/CommandLine/CommandLineParser.cs:21-72]"]
        CP -->|Registers switches| CS["CommandLineSwitches [src/OldRod/CommandLine/CommandLineSwitches.cs:21-152]"]
        CP -->|Populates| CPR["CommandParseResult [src/OldRod/CommandLine/CommandParseResult.cs:21-52]"]
        CS -->|Defines| CSw["CommandLineSwitch [src/OldRod/CommandLine/CommandLineSwitch.cs:22-62]"]
    end

    style Parser fill:#fff,stroke:#000,stroke-width:2px
    style CP fill:#fff,stroke:#000,stroke-width:2px
    style CS fill:#fff,stroke:#000,stroke-width:2px
    style CPR fill:#fff,stroke:#000,stroke-width:2px
    style CSw fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language to Code Entity Mapping for CLI Parsing*

Sources: `[src/OldRod/CommandLine/CommandLineParser.cs:21-72]`, `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-152]`, `[src/OldRod/CommandLine/CommandParseResult.cs:21-52]`, `[src/OldRod/CommandLine/CommandLineSwitch.cs:22-62]`

---

## Command-Line Reference Table

The following table summarizes the primary switches exposed by `CommandLineSwitches`:

| Identifier(s) | Description | Argument Type | Code Reference |
| :--- | :--- | :--- | :--- |
| `-h`, `-help` | Displays help information. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:25-28]()` |
| `-no-pause` | Suppresses the exit pause prompt. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:30-33]()` |
| `-v`, `-verbose` | Enables verbose logging output. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:35-38]()` |
| `-vv`, `-very-verbose` | Enables maximum verbosity output. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:40-43]()` |
| `-dump-il` | Dumps disassembled KoiVM IL code. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:45-48]()` |
| `-dump-cfg` | Dumps reconstructed control flow graphs. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:50-53]()` |
| `-dump-cfg-all` | Dumps CFGs after every AST optimization step. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:55-58]()` |
| `-dump-cil` | Dumps recompiled CIL output. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:60-63]()` |
| `-rename-symbols` | Renames VM configuration fields and opcode classes. | None (Flag) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:65-68]()` |
| `-o`, `-output-directory` | Sets the output directory path. | String (Path) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:70-73]()` |
| `-entry-type` | Overrides the metadata token for `VMEntry`. | String (Token) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:75-78]()` |
| `-constants-type` | Overrides the metadata token for `VMConstants`. | String (Token) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:80-83]()` |
| `-context-type` | Overrides the metadata token for `VMContext`. | String (Token) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:85-88]()` |
| `kn`, `-koi-stream-name` | Sets custom KoiVM metadata stream name. | String (Default: `#Koi`) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:90-93]()` |
| `kd`, `-koi-stream-data` | Loads VM metadata stream payload from an external file. | String (Path) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:95-98]()` |
| `-ignore-export` | Excludes specified export IDs from devirtualisation. | String (CSV) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:100-103]()` |
| `-only-export` | Restricts devirtualisation to specified export IDs. | String (CSV) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:105-108]()` |
| `-ignore-method` | Excludes specific method RIDs. | String (CSV) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:110-113]()` |
| `-only-method` | Restricts devirtualisation to specific method RIDs. | String (CSV) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:115-118]()` |
| `-config` | Loads opcode configuration from a JSON file. | String (Path) | `[src/OldRod/CommandLine/CommandLineSwitches.cs:145-148]()` |

Sources: `[src/OldRod/CommandLine/CommandLineSwitches.cs:21-152]`

---

## DevirtualisationOptions Class Model

The `DevirtualisationOptions` class aggregates configuration options passed to the pipeline engine (`Devirtualiser`). It exposes configuration properties for input/runtime assemblies, metadata tokens, stream sources, and filter criteria.

```mermaid
graph TD
    subgraph Natural_Language_Space
        Config["Devirtualisation Options"] --> Pipeline["Pipeline Engine"]
    end

    subgraph Code_Entity_Space
        Config --> DO["DevirtualisationOptions [src/OldRod.Pipeline/DevirtualisationOptions.cs:25-274]"]
        DO --> OO["OutputOptions [src/OldRod.Pipeline/OutputOptions.cs:22-95]"]
        DO --> VM["VMConstants [src/OldRod.Pipeline/DevirtualisationOptions.cs:125-129]"]
        DO --> IS["IdSelection [src/OldRod.Pipeline/IdSelection.cs]"]
    end

    style Config fill:#fff,stroke:#000,stroke-width:2px
    style DO fill:#fff,stroke:#000,stroke-width:2px
    style OO fill:#fff,stroke:#000,stroke-width:2px
    style VM fill:#fff,stroke:#000,stroke-width:2px
    style IS fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Pipeline Options Architecture Mapping*

Key fields in `DevirtualisationOptions`:
* `InputFile`: Path to the target PE assembly [src/OldRod.Pipeline/DevirtualisationOptions.cs:41-44].
* `RuntimeFile`: Path to the assembly containing the KoiVM runtime [src/OldRod.Pipeline/DevirtualisationOptions.cs:54-58].
* `RuntimeIsEmbedded`: Evaluates whether `RuntimeFile == InputFile` [src/OldRod.Pipeline/DevirtualisationOptions.cs:63].
* `VMConstantsToken` / `VMContextToken` / `VMEntryToken`: Optional metadata token overrides [src/OldRod.Pipeline/DevirtualisationOptions.cs:90-94, 107-111, 143-147].
* `KoiStreamName`: Name of the metadata stream (defaults to `#Koi`) [src/OldRod.Pipeline/DevirtualisationOptions.cs:152-156].
* `SelectedExports` / `SelectedMethods`: Selection filters for targeting specific methods [src/OldRod.Pipeline/DevirtualisationOptions.cs:179-190].

Sources: `[src/OldRod.Pipeline/DevirtualisationOptions.cs:25-274]`, `[src/OldRod.Pipeline/OutputOptions.cs:22-95]`

---

## Output Options and Dumping Directory Hierarchy

Output directory generation is managed by `OutputOptions` [src/OldRod.Pipeline/OutputOptions.cs:22-95]. Depending on flags like `-dump-il`, `-dump-cfg`, `-dump-cil`, or `-dump-cfg-all`, output paths are resolved dynamically under the root directory.

```mermaid
graph TD
    Root["RootDirectory [src/OldRod.Pipeline/OutputOptions.cs:24-28]"] --> Dumps["DumpsDirectory [src/OldRod.Pipeline/OutputOptions.cs:30]"]
    Dumps --> IL["ILDumpsDirectory [src/OldRod.Pipeline/OutputOptions.cs:32]"]
    Dumps --> ILAst["ILAstDumpsDirectory [src/OldRod.Pipeline/OutputOptions.cs:34]"]
    Dumps --> CilAst["CilAstDumpsDirectory [src/OldRod.Pipeline/OutputOptions.cs:36]"]
    Dumps --> Cil["CilDumpsDirectory [src/OldRod.Pipeline/OutputOptions.cs:38]"]

    style Root fill:#fff,stroke:#000,stroke-width:2px
    style Dumps fill:#fff,stroke:#000,stroke-width:2px
    style IL fill:#fff,stroke:#000,stroke-width:2px
    style ILAst fill:#fff,stroke:#000,stroke-width:2px
    style CilAst fill:#fff,stroke:#000,stroke-width:2px
    style Cil fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Output Dumps Directory Tree*

The method `EnsureDirectoriesExist()` checks and creates necessary subdirectories prior to pipeline execution [src/OldRod.Pipeline/OutputOptions.cs:86-93].

Sources: `[src/OldRod.Pipeline/OutputOptions.cs:22-95]`

---

## Selection Filters and JSON Configuration

* **Selection Filters**: Targets can be filtered using `IdSelection` (via `-only-export`, `-ignore-export`, `-only-method`, `-ignore-method`) which parses comma-separated string identifiers into numerical ID collections.
* **JSON Configuration**: The `-config` switch points to an external JSON configuration file parsed into opcode translation tables (`OpCodeResolver`), enabling custom or obfuscated opcode mapping overrides without modifying source code.

Sources: `[src/OldRod/CommandLine/CommandLineSwitches.cs:100-118, 145-148]`, `[src/OldRod.Pipeline/DevirtualisationOptions.cs:177-190]`

---

# Page: Logging Infrastructure

# Logging Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs](src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs)
- [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs](src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs)
- [src/OldRod.Core/EmptyLogger.cs](src/OldRod.Core/EmptyLogger.cs)
- [src/OldRod.Core/FileOutputLogger.cs](src/OldRod.Core/FileOutputLogger.cs)
- [src/OldRod.Core/FilteredLogger.cs](src/OldRod.Core/FilteredLogger.cs)
- [src/OldRod.Core/ILogger.cs](src/OldRod.Core/ILogger.cs)
- [src/OldRod.Core/LogCounter.cs](src/OldRod.Core/LogCounter.cs)
- [src/OldRod.Core/LoggerCollection.cs](src/OldRod.Core/LoggerCollection.cs)
- [src/OldRod/ConsoleLogger.cs](src/OldRod/ConsoleLogger.cs)

</details>



The logging infrastructure provides a decoupled, extensible diagnostic pipeline for OldRod. By routing all tracing, debugging, warning, and error events through a central abstraction (`ILogger`), pipeline components and CLI frontends can emit telemetry without being tied to specific output sinks (such as standard output streams, files, or silent collectors).

---

## 1. The `ILogger` Contract

The core abstraction of OldRod's logging system is defined by the `ILogger` interface (`[src/OldRod.Core/ILogger.cs:19-30]()`). It establishes five severity tiers, each accepting a categorization `tag` and a descriptive `message`.

```csharp
public interface ILogger
{
    void Debug2(string tag, string message);
    void Debug(string tag, string message);
    void Log(string tag, string message);
    void Warning(string tag, string message);
    void Error(string tag, string message);
}
```

- `Debug2`: Ultra-verbose tracing for deep internal compiler states and step-by-step abstract interpretation tracking.
- `Debug`: Standard debugging output used during stage execution and analysis.
- `Log`: General informational messages highlighting major pipeline transitions and statistics.
- `Warning`: Non-fatal anomalies or fallback heuristics encountered during devirtualisation.
- `Error`: Critical execution failures that typically halt processing or cause stage aborts.

Sources: `[src/OldRod.Core/ILogger.cs:1-31]()`

---

## 2. Diagram: Logger Type Hierarchy

The following diagram maps the logical logging components to their concrete code entities within the solution structure.

```mermaid
graph TD
    ILogger["ILogger (src/OldRod.Core/ILogger.cs)"] --> ConsoleLogger["ConsoleLogger (src/OldRod/ConsoleLogger.cs)"]
    ILogger --> FileOutputLogger["FileOutputLogger (src/OldRod.Core/FileOutputLogger.cs)"]
    ILogger --> EmptyLogger["EmptyLogger (src/OldRod.Core/EmptyLogger.cs)"]
    ILogger --> FilteredLogger["FilteredLogger (src/OldRod.Core/FilteredLogger.cs)"]
    ILogger --> LoggerCollection["LoggerCollection (src/OldRod.Core/LoggerCollection.cs)"]
    ILogger --> LogCounter["LogCounter (src/OldRod.Core/LogCounter.cs)"]
```

Sources: `[src/OldRod.Core/ILogger.cs:1-31]`, `[src/OldRod/ConsoleLogger.cs:22-57]`, `[src/OldRod.Core/FileOutputLogger.cs:6-58]`, `[src/OldRod.Core/EmptyLogger.cs:19-49]`, `[src/OldRod.Core/FilteredLogger.cs:19-87]`, `[src/OldRod.Core/LoggerCollection.cs:5-36]`, `[src/OldRod.Core/LogCounter.cs:3-58]()`

---

## 3. Concrete Loggers

### ConsoleLogger
`ConsoleLogger` (`[src/OldRod/ConsoleLogger.cs:22-57]`) formats and prints log entries directly to standard output (`System.Console`). It leverages `ConsoleColor` states to visually distinguish severity levels:
- `Debug2` / `Debug`: Rendered in `ConsoleColor.DarkGray`.
- `Log`: Rendered in `ConsoleColor.Gray`.
- `Warning`: Rendered in `ConsoleColor.Yellow`.
- `Error`: Rendered in `ConsoleColor.Red`.

Timestamps are formatted down to the millisecond using `DateTime.Now`.

Sources: `[src/OldRod/ConsoleLogger.cs:22-57]()`

### FileOutputLogger
`FileOutputLogger` (`[src/OldRod.Core/FileOutputLogger.cs:6-58]`) implements both `ILogger` and `IDisposable` to write structured log entries to a target file path on disk using an underlying `StreamWriter`. Each line explicitly writes the severity, timestamp, tag, and message. The `Dispose()` method ensures that the stream is flushed and closed cleanly.

Sources: `[src/OldRod.Core/FileOutputLogger.cs:6-58]()`

### EmptyLogger
`EmptyLogger` (`[src/OldRod.Core/EmptyLogger.cs:19-49]`) acts as a Null Object pattern implementation. Exposing a static singleton instance via `EmptyLogger.Instance`, all logging methods are implemented as empty stubs to discard telemetry when no logging is desired.

Sources: `[src/OldRod.Core/EmptyLogger.cs:19-49]()`

---

## 4. Decorators and Composites

### FilteredLogger
`FilteredLogger` (`[src/OldRod.Core/FilteredLogger.cs:19-87]`) wraps an inner `ILogger` instance and exposes configurable boolean flags (`IncludeDebug2`, `IncludeDebug`, `IncludeLog`, `IncludeWarning`, `IncludeError`) to selectively block or forward messages based on severity. By default, `IncludeDebug2` is `false`, while all other severities default to `true`.

Sources: `[src/OldRod.Core/FilteredLogger.cs:19-87]()`

### LoggerCollection
`LoggerCollection` (`[src/OldRod.Core/LoggerCollection.cs:5-36]`) inherits from `List<ILogger>` and implements `ILogger`. It acts as a composite router, broadcasting each logging invocation across all registered child loggers in the collection.

Sources: `[src/OldRod.Core/LoggerCollection.cs:5-36]()`

### LogCounter
`LogCounter` (`[src/OldRod.Core/LogCounter.cs:3-58]`) implements `ILogger` to act as an analytical monitor. Instead of printing or persisting messages, it increments internal tally properties (`DebugMessages2`, `DebugMessages`, `Messages`, `Warnings`, `Errors`) for each category encountered.

Sources: `[src/OldRod.Core/LogCounter.cs:3-58]()`

---

## 5. Diagram: Telemetry Flow and Composition

The following diagram illustrates how log messages flow through filtering layers and composite collectors to reach multiple physical sinks.

```mermaid
graph TD
    Pipeline["Pipeline Components"] -->|Invocations| FilteredLogger["FilteredLogger (src/OldRod.Core/FilteredLogger.cs)"]
    FilteredLogger -->|Passes Threshold| LoggerCollection["LoggerCollection (src/OldRod.Core/LoggerCollection.cs)"]
    LoggerCollection -->|Broadcast| ConsoleLogger["ConsoleLogger (src/OldRod/ConsoleLogger.cs)"]
    LoggerCollection -->|Broadcast| FileOutputLogger["FileOutputLogger (src/OldRod.Core/FileOutputLogger.cs)"]
    LoggerCollection -->|Tally| LogCounter["LogCounter (src/OldRod.Core/LogCounter.cs)"]
```

Sources: `[src/OldRod.Core/FilteredLogger.cs:19-87]`, `[src/OldRod.Core/LoggerCollection.cs:5-36]`, `[src/OldRod/ConsoleLogger.cs:22-57]`, `[src/OldRod.Core/FileOutputLogger.cs:6-58]`, `[src/OldRod.Core/LogCounter.cs:3-58]()`

---

# Page: Devirtualisation Pipeline

# Devirtualisation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Recompiler/IVMFunctionResolver.cs](src/OldRod.Core/Recompiler/IVMFunctionResolver.cs)
- [src/OldRod.Pipeline/DevirtualisationContext.cs](src/OldRod.Pipeline/DevirtualisationContext.cs)
- [src/OldRod.Pipeline/Devirtualiser.cs](src/OldRod.Pipeline/Devirtualiser.cs)
- [src/OldRod.Pipeline/Stages/IStage.cs](src/OldRod.Pipeline/Stages/IStage.cs)
- [src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs](src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs)
- [src/OldRod.Pipeline/VirtualisedMethod.cs](src/OldRod.Pipeline/VirtualisedMethod.cs)

</details>



The devirtualisation pipeline acts as the central orchestration engine of OldRod, responsible for transforming a KoiVM-protected .NET assembly into a clean, recompiled .NET module. It coordinates metadata parsing, VM instruction analysis, intermediate representation (IR) building, and final CIL code emission.

Sources: [src/OldRod.Pipeline/Devirtualiser.cs:43-67]()

---

## 1. The Orchestrator and Execution Flow

The core orchestration logic resides in the `Devirtualiser` class [src/OldRod.Pipeline/Devirtualiser.cs:43](). Upon initialization, `Devirtualiser` sets up the pipeline stages list [src/OldRod.Pipeline/Devirtualiser.cs:56-66]() and prepares the execution context by loading the target PE file, initializing the `#Koi` metadata stream reader, and resolving runtime module references [src/OldRod.Pipeline/Devirtualiser.cs:97-150]().

When `Devirtualise` is invoked with `DevirtualisationOptions`, it ensures output directories exist, creates the `DevirtualisationContext`, executes each stage sequentially, and finally rebuilds the assembly [src/OldRod.Pipeline/Devirtualiser.cs:79-95]().

```mermaid
graph TD
    A["DevirtualisationOptions"] --> B["Devirtualiser.Devirtualise"]
    B --> C["Devirtualiser.CreateDevirtualisationContext"]
    C --> D["DevirtualisationContext"]
    D --> E["Devirtualiser.RunPipeline"]
    E --> F["IStage.Run"]
    F --> G["Devirtualiser.Rebuild"]
    
    subclass[Code Entities]
    class B Devirtualiser;
    class D DevirtualisationContext;
    class F IStage;
```
*Figure 1: High-level orchestration flow from options initialization to assembly rebuilding.*

Sources: [src/OldRod.Pipeline/Devirtualiser.cs:43-150]()

---

## 2. Pipeline Stage Contract & Shared State

Every phase of the devirtualisation process implements the `IStage` interface [src/OldRod.Pipeline/Stages/IStage.cs:19](), which exposes a human-readable `Name` property and a `Run` method receiving the global `DevirtualisationContext` [src/OldRod.Pipeline/Stages/IStage.cs:21-24]().

The `DevirtualisationContext` class [src/OldRod.Pipeline/DevirtualisationContext.cs:29]() serves as the central shared state container passed across all stages. It holds references to:
- The command-line/configuration `DevirtualisationOptions` [src/OldRod.Pipeline/DevirtualisationContext.cs:43-46]().
- The target `ModuleDefinition` and runtime `ModuleDefinition` [src/OldRod.Pipeline/DevirtualisationContext.cs:53-60]().
- The parsed `#Koi` metadata stream (`KoiStream`) [src/OldRod.Pipeline/DevirtualisationContext.cs:68-72]().
- Extracted VM constants (`VMConstants`) [src/OldRod.Pipeline/DevirtualisationContext.cs:80-84]() and opcode mappings (`OpCodeMapping`) [src/OldRod.Pipeline/DevirtualisationContext.cs:86-90]().
- A collection of `VirtualisedMethod` instances tracking progress per function [src/OldRod.Pipeline/DevirtualisationContext.cs:92-95]().

```mermaid
graph TD
    Context["DevirtualisationContext"] --> Opt["Options: DevirtualisationOptions"]
    Context --> Target["TargetModule: ModuleDefinition"]
    Context --> Runtime["RuntimeModule: ModuleDefinition"]
    Context --> Stream["KoiStream: KoiStream"]
    Context --> Const["Constants: VMConstants"]
    Context --> Opcaps["OpCodeMapping: OpCodeMapping"]
    Context --> Methods["VirtualisedMethods: ICollection<VirtualisedMethod>"]

    subclass[Code Entities]
    class Context DevirtualisationContext;
    class Methods VirtualisedMethod;
```
*Figure 2: Structure of the shared DevirtualisationContext.*

Sources: [src/OldRod.Pipeline/Stages/IStage.cs:19-24](), [src/OldRod.Pipeline/DevirtualisationContext.cs:29-104](), [src/OldRod.Pipeline/VirtualisedMethod.cs:27-99]()

---

## 3. Stage Ordering and Pipeline Architecture

The pipeline executes eight distinct stages in a strict sequential order. Below is an overview of the stage sequence configured in `Devirtualiser`:

```mermaid
graph TD
    S1[ConstantsResolutionStage] --> S2[VMMethodDetectionStage]
    S2 --> S3[OpCodeResolutionStage]
    S3 --> S4[VMCodeRecoveryStage]
    S4 --> S5[CodeAnalysisStage]
    S5 --> S6[AstBuilderStage]
    S6 --> S7[RecompilerStage]
    S7 --> S8[CleanUpStage]
```
*Figure 3: Sequential ordering of the pipeline stages.*

For detailed information on each group of stages, refer to the respective child pages:
- **Constants & OpCode Resolution**: Covered in detail on [Constants & OpCode Resolution Stages](#3.1).
- **VM Method Detection**: Covered in detail on [VM Method Detection](#3.2).
- **VM Code Recovery**: Covered in detail on [VM Code Recovery Stage](#3.3).
- **Code Analysis, AST Building, Recompiling and Clean-Up**: Covered in detail on [Code Analysis, AST Building, Recompiling and Clean-Up Stages](#3.4).
- **Diagnostics and Dumping**: Covered in detail on [Diagnostics and Dumping](#3.5).

Sources: [src/OldRod.Pipeline/Devirtualiser.cs:53-67]()

---

# Page: Constants & OpCode Resolution Stages

# Constants & OpCode Resolution Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/EHType.cs](src/OldRod.Core/Architecture/EHType.cs)
- [src/OldRod.Core/Architecture/VMConstants.cs](src/OldRod.Core/Architecture/VMConstants.cs)
- [src/OldRod.Core/Architecture/VMECallOpCode.cs](src/OldRod.Core/Architecture/VMECallOpCode.cs)
- [src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs](src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs)
- [src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInfo.cs](src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInfo.cs)
- [src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInterfaceInfo.cs](src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInterfaceInfo.cs)
- [src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeMapping.cs](src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeMapping.cs)
- [src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs](src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs)

</details>



## Purpose and Scope

The constants and opcode resolution stages are responsible for inspecting the KoiVM runtime module to recover the mapping of opaque byte values to architectural constructs (such as registers, flags, virtual opcodes, VCalls, ECalls, and exception handler types). These resolved mappings are stored in the `DevirtualisationContext` via `VMConstants` and `OpCodeMapping` for subsequent disassembler and recompiler stages.

Sources: `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:27-48]`, `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:33-49]()`

---

## Constants Resolution Stage (`ConstantsResolutionStage`)

`ConstantsResolutionStage` implements `IStage` and handles the recovery of all virtual machine scalar constants and their associations with architectural entities.

### Execution Flow

During `Run(DevirtualisationContext)`, the stage checks if pre-defined constants are specified via `DevirtualisationOptions`. If overridden, it uses `context.Options.Constants`; otherwise, it executes `AutoDetectConstants(DevirtualisationContext)`. Finally, it resolves the key scalar value using `FindKeyScalarValue(context)`.

```mermaid
graph TD
    A["ConstantsResolutionStage.Run"] --> B{"context.Options.OverrideConstants"}
    B -- "Yes" --> C["context.Constants = context.Options.Constants"]
    B -- "No" --> D["AutoDetectConstants(context)"]
    D --> E["FindConstantFieldsAndValues(context)"]
    E --> F["LocateConstantsType(context)"]
    F --> G["ParseConstantValues(constantsType)"]
    G --> H["Sort fields by MetadataToken"]
    H --> I["Map Registers, Flags, OpCodes, VMCalls, HelperInit, ECalls, FlagInstance, EHTypes"]
    I --> J["FindKeyScalarValue(context)"]
    J --> K["Assign context.Constants.KeyScalar"]
    C --> K
```
Sources: `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:33-48]()`

### Auto-Detection and Metadata Ordering

`AutoDetectConstants` relies on the assumption that constant fields defined in the obfuscated constants type appear in a deterministic sequential order matching their metadata tokens. 

1. **Registers**: Iterates through `VMRegisters.Max`, mapping sequential field values to registers `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:73-78]()`.
2. **Flags**: Iterates through `VMFlags.Max` via bit shifts, mapping field values to flags `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:81-86]()`.
3. **OpCodes**: Iterates through `ILCode.Max`, mapping field values to `ILCode` instructions `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:89-94]()`.
4. **VMCalls**: Iterates through `VMCalls.Max`, mapping field values to virtual calls `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:97-102]()`.
5. **Helper Init & ECalls**: Resolves `HelperInit` and four `VMECallOpCode` definitions `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:104-115]()`.
6. **Instance Flag & EH Types**: Resolves `FlagInstance` and `EHType` enumeration mappings `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:117-127]()`.

Sources: `[src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:50-130]()`

---

## OpCode Mapping Resolution Stage (`OpCodeResolutionStage`)

`OpCodeResolutionStage` resolves concrete opcode handler implementations and correlates them with `ILCode` instructions and VCalls. 

> **Note:** This stage is primarily used for symbol renaming (`context.Options.RenameSymbols`) and debugging purposes; core devirtualisation relies predominantly on `VMConstants`.

Sources: `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:26-49]()`

### Execution Flow

`Run(DevirtualisationContext)` verifies that constant fields are present. If empty, it logs a warning and returns. Otherwise, it invokes `ResolveOpCodeLookupTable(context)`.

```mermaid
graph TD
    A["OpCodeResolutionStage.Run"] --> B{"context.Constants.ConstantFields.Count == 0"}
    B -- "Yes" --> C["Log Warning and Return"]
    B -- "No" --> D["ResolveOpCodeLookupTable(context)"]
    D --> E["LocateOpCodeInterfaces(context)"]
    E --> F{"infos.Count == 0"}
    F -- "Yes" --> G["Log Warning and Return Null"]
    F -- "No" --> H["MatchOpCodeTypes(context, infos)"]
    H --> I["Iterate TopLevelTypes matching interfaces"]
    I --> J["Extract Ldsfld instruction operand"]
    J --> K["Match against ConstantFields values"]
    K --> L["Classify into OpCodes vs VCalls based on mapping counts"]
    L --> M["Populate OpCodeMapping"]
```
Sources: `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:40-154]()`

### Interface Detection and Classification

`LocateOpCodeInterfaces` scans top-level module types for interfaces containing exactly two methods matching:
* `byte get_Code()` with 0 parameters and a `System.Byte` return type `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:80-84]()`.
* `void Run(VMContext, out ExecutionStage)` with 2 parameters and `System.Void` return type `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:85-91]()`.

`MatchOpCodeTypes` collects implementing classes, inspects their `get_Code()` body for `Ldsfld` instructions referencing constant fields, and partitions them into normal opcodes (larger set) and VCalls (smaller set) `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:101-154]()`.

Sources: `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeResolutionStage.cs:51-154]()`

---

## Core Data Structures

### `VMConstants`
`VMConstants` holds dictionaries mapping raw `byte` values loaded from runtime fields to strong pipeline enums (`ILCode`, `VMFlags`, `VMRegisters`, `VMCalls`, `VMECallOpCode`, `EHType`), as well as helper initialization values and the key scalar `[src/OldRod.Core/Architecture/VMConstants.cs:22-75]()`. It provides utility methods such as `ToFlags(byte value)` and `GetFlagMask(VMFlags flags)` for flag conversion `[src/OldRod.Core/Architecture/VMConstants.cs:77-102]()`.

Sources: `[src/OldRod.Core/Architecture/VMConstants.cs:22-103]()`

### `OpCodeMapping` and Supporting Types
* `OpCodeMapping`: Encapsulates dictionaries for resolved `OpCodeInfo` entries and VCall type definitions `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeMapping.cs:22-33]()`.
* `OpCodeInfo`: Pairs an `OpCodeType` (`TypeDefinition`) with its corresponding `ILCode` enum value `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInfo.cs:22-38]()`.
* `OpCodeInterfaceInfo`: Represents the located interface and its `GetCodeMethod` and `RunMethod` definitions `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInterfaceInfo.cs:21-35]()`.

Sources: `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeMapping.cs:22-33]`, `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInfo.cs:22-38]`, `[src/OldRod.Pipeline/Stages/OpCodeResolution/OpCodeInterfaceInfo.cs:21-35]()`

---

# Page: VM Method Detection

# VM Method Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/KoiStream.cs](src/OldRod.Core/Architecture/KoiStream.cs)
- [src/OldRod.Core/Architecture/Utils.cs](src/OldRod.Core/Architecture/Utils.cs)
- [src/OldRod.Core/Architecture/VMExportInfo.cs](src/OldRod.Core/Architecture/VMExportInfo.cs)
- [src/OldRod.Core/Architecture/VMFunctionSignature.cs](src/OldRod.Core/Architecture/VMFunctionSignature.cs)
- [src/OldRod.Pipeline/Devirtualiser.cs](src/OldRod.Pipeline/Devirtualiser.cs)
- [src/OldRod.Pipeline/KoiVmAwareStreamReader.cs](src/OldRod.Pipeline/KoiVmAwareStreamReader.cs)
- [src/OldRod.Pipeline/Stages/VMMethodDetection/VMEntryInfo.cs](src/OldRod.Pipeline/Stages/VMMethodDetection/VMEntryInfo.cs)
- [src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs](src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs)

</details>



## Purpose and Scope
The Virtualised Method Detection stage (`VMMethodDetectionStage`) is the second phase of the OldRod pipeline, executing immediately after constants resolution (`src/OldRod.Pipeline/Devirtualiser.cs:56-66`). Its primary responsibility is identifying the KoiVM bootstrap structure (`VMEntry` type and its associated `Run` methods), parsing metadata from the custom `#Koi` stream (`src/OldRod.Core/Architecture/KoiStream.cs:67-83`), converting VM function signatures into .NET method signatures, and mapping virtualised exports to physical method definitions in the target module.

Sources: `[src/OldRod.Pipeline/Devirtualiser.cs:56-66]`, `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:29-65]`, `[src/OldRod.Core/Architecture/KoiStream.cs:67-83]`

---

## 1. VMEntry Type Discovery and Resolution

KoiVM initializes and bootstraps virtualised methods through a specialized type typically named `VMEntry`, containing specific entry points (`RunMethod1` and `RunMethod2`). `VMMethodDetectionStage` handles this discovery via manual token override or automatic heuristics.

```mermaid
graph TD
    subcode [Natural Language Space to Code Entity Space: VMEntry Detection]
    Start[RunStage] --> CheckOverride{Context.Options.OverrideVMEntryToken}
    CheckOverride -- Yes --> Lookup[RuntimeModule.LookupMember]
    Lookup --> TryExtract[TryExtractVMEntryInfoFromType]
    CheckOverride -- No --> Search[SearchVMEntryType]
    Search --> IterTypes[TopLevelTypes Iterator]
    IterTypes --> TryExtract
    TryExtract --> Validate{RunMethod1 & RunMethod2 Valid?}
    Validate -- No --> Fail[Throw DevirtualisationException]
    Validate -- Yes --> Success[Return VMEntryInfo]
```
Sources: `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:37-97]`

The `ExtractVMEntryInfo` method checks if `OverrideVMEntryToken` is set in `DevirtualisationOptions`. If enabled, it fetches the user-defined token from `RuntimeModule` (`src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:69-83`). Otherwise, `SearchVMEntryType` iterates through the top-level types of the runtime assembly module, searching for a type with at least 5 methods matching expected parameter signatures (`src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:99-113`).

The resulting structure is encapsulated in `VMEntryInfo`:
```csharp
public class VMEntryInfo
{
    public TypeDefinition VMEntryType { get; set; }
    public MethodDefinition RunMethod1 { get; set; }
    public MethodDefinition RunMethod2 { get; set; }
}
```
Sources: `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMEntryInfo.cs:21-40]`, `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:132-158]`

Sources: `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:37-158]`, `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMEntryInfo.cs:21-40]`

---

## 2. Koi Stream Parsing and Export Descriptors

Virtualised methods are cataloged inside the `#Koi` custom metadata stream (`src/OldRod.Core/Architecture/KoiStream.cs:28-83`). The stream reader reads metadata token references, string tables, and an array of export descriptors (`VMExportInfo`).

```mermaid
graph TD
    subcode2 [Natural Language Space to Code Entity Space: Koi Stream Descriptors]
    Stream[KoiStream Constructor] --> ReadHeader[Read Magic, Counts]
    ReadHeader --> ReadRefs[Read Metadata References]
    ReadRefs --> ReadStrs[Read Unicode Strings]
    ReadStrs --> ReadExps[Read VMExportInfo Array]
    ReadExps --> ExportType{IsSignatureOnly?}
    ExportType -- Yes --> SigOnly[Intra-linked Method Signature]
    ExportType -- No --> EntryPoint[Virtualised Function EntrypointAddress]
```
Sources: `[src/OldRod.Core/Architecture/KoiStream.cs:33-83]`, `[src/OldRod.Core/Architecture/VMExportInfo.cs:21-34]`

Each `VMExportInfo` item provides:
- `EntrypointAddress`: The virtual instruction offset where execution begins (`src/OldRod.Core/Architecture/VMExportInfo.cs:36-40`).
- `EntryKey`: The decryption or obfuscation key associated with the entrypoint (`src/OldRod.Core/Architecture/VMExportInfo.cs:42-46`).
- `IsSignatureOnly`: A boolean flag checking if `EntrypointAddress == 0`, denoting an intra-linked method signature rather than a direct entry point (`src/OldRod.Core/Architecture/VMExportInfo.cs:48`).
- `Signature`: A `VMFunctionSignature` detailing parameters and return types (`src/OldRod.Core/Architecture/VMFunctionSignature.cs:23-42`).

Sources: `[src/OldRod.Core/Architecture/KoiStream.cs:33-83]`, `[src/OldRod.Core/Architecture/VMExportInfo.cs:21-60]`, `[src/OldRod.Core/Architecture/VMFunctionSignature.cs:23-66]`

---

## 3. Function Signatures and Export Mapping

Once the export records are loaded from the `#Koi` stream, `VMMethodDetectionStage` converts KoiVM-specific signature tokens into AsmResolver `.NET` method signatures using `VMSignatureToMethodSignature` (`src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:160-169`).

If export mapping is enabled (`!context.Options.NoExportMapping`), `MapVMExportsToMethods` correlates individual exports with physical `MethodDefinition` instances in the target assembly, preparing them for the subsequent disassembly and code recovery stages (`src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:43-56`).

Sources: `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:43-56]`, `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:160-169]`

---

## 4. Symbol Renaming and Stage Wrap-up

As a final cleanup step within `VMMethodDetectionStage`, if `RenameSymbols` is enabled in configuration options, the stage normalises the namespace and names of the detected `VMEntry` type and its run methods to predictable identifiers (`KoiVM.Runtime.VMEntry`, `Run`) to assist downstream debugging and decompilation analyses (`src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:58-64`).

Sources: `[src/OldRod.Pipeline/Stages/VMMethodDetection/VMMethodDetectionStage.cs:58-64]`

---

# Page: VM Code Recovery Stage

# VM Code Recovery Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [OldRod.sln](OldRod.sln)
- [src/OldRod.Core/Disassembly/Inference/IExitKeyResolver.cs](src/OldRod.Core/Disassembly/Inference/IExitKeyResolver.cs)
- [src/OldRod.Core/Disassembly/Inference/ISMCTrampolineDetector.cs](src/OldRod.Core/Disassembly/Inference/ISMCTrampolineDetector.cs)
- [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs](src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs)

</details>



## Purpose and Scope

The VM Code Recovery Stage is responsible for transforming raw KoiVM bytecode streams into fully disassembled control flow graphs (`ControlFlowGraph`) containing annotated instructions, basic blocks, and resolved execution states. It acts as the core orchestration layer bridging metadata analysis and abstract interpretation. 

Managed by `VMCodeRecoveryStage`, this stage configures and executes the `InferenceDisassembler`, coordinates function discovery, handles unknown exit keys via brute-force resolvers, detects self-modifying code (SMC) trampolines, and serialises diagnostic outputs [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95]().

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95`

---

## Pipeline Orchestration and Disassembler Initialization

The `VMCodeRecoveryStage` implements the `IStage` contract, executing within the `DevirtualisationContext` [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-33](). It initializes an `InferenceDisassembler` instance, injecting key infrastructure components:
- An `ExportsAwareFunctionFactory` to manage function instance creation [src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs:7-23]().
- A `SimpleExitKeyBruteForce` strategy assigned to `ExitKeyResolver` [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:11-155]().
- A `BasicSMCTrampolineDetector` assigned to `SMCTrampolineDetector` [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:8-85]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PipelineStage["VM Code Recovery Stage"]
        Disassembler["Inference Disassembler"]
        FunctionFactory["Export-Aware Function Factory"]
    end

    subgraph "CodeEntitySpace"
        VMCodeRecoveryStage["VMCodeRecoveryStage.Run"] --> InferenceDisassembler["InferenceDisassembler.__ctor"]
        InferenceDisassembler --> ExportsAwareFunctionFactory["ExportsAwareFunctionFactory"]
        InferenceDisassembler --> SimpleExitKeyBruteForce["SimpleExitKeyBruteForce"]
        InferenceDisassembler --> BasicSMCTrampolineDetector["BasicSMCTrampolineDetector"]
    end

    PipelineStage ==> VMCodeRecoveryStage
    Disassembler ==> InferenceDisassembler
    FunctionFactory ==> ExportsAwareFunctionFactory
```

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:33-43`, `src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:38-46`, `src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs:7-23`

---

## Exit Key Brute Force Mechanism

KoiVM obfuscates method boundaries and control flows using dynamic decryption keys (exit keys). When an unknown exit key is encountered during disassembly, `SimpleExitKeyBruteForce` attempts to recover the key [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:11-16]().

The algorithm relies on the following strategy:
1. Locates `CALL` references pointing to the target function via `VMFunction.References` [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:31-33]().
2. Inspects the instruction immediately following the call site where post-call cleanup instructions (`PUSHR_` or stack adjustment) reside [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:53-57]().
3. Performs an optimization by bruteforcing the Least Significant Byte (LSB) first to match potential decryption targets before searching the remaining 24 bits of the key space [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:60-81]().
4. Validates decrypted opcodes against expected register operands (`R0` or `SP`) using `DecryptByte` operations [src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:110-153]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BruteForce["Exit Key Brute Force"]
        LSBOpt["LSB Optimization"]
        Validation["Key Validation"]
    end

    subgraph "CodeEntitySpace"
        SimpleExitKeyBruteForce["SimpleExitKeyBruteForce.ResolveExitKey"] --> FindCalls["VMFunction.References"]
        FindCalls --> ReadEncrypted["InstructionDecoder.CreateReader"]
        ReadEncrypted --> TestLSB["SimpleExitKeyBruteForce.IsPotentialLSB"]
        TestLSB --> CheckFullKey["SimpleExitKeyBruteForce.IsValidKey"]
        CheckFullKey --> Decrypt["SimpleExitKeyBruteForce.DecryptByte"]
    end

    BruteForce ==> SimpleExitKeyBruteForce
    LSBOpt ==> TestLSB
    Validation ==> CheckFullKey
```

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/SimpleExitKeyBruteForce.cs:11-155`, `src/OldRod.Core/Disassembly/Inference/IExitKeyResolver.cs:5-13`

---

## Self-Modifying Code (SMC) Trampoline Detection

KoiVM introduces SMC trampolines to obscure code execution paths through runtime decryption. `BasicSMCTrampolineDetector` implements `ISMCTrampolineDetector` to identify and unpack these regions [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:8-15]().

The detection procedure proceeds as follows:
1. Inspects the byte preceding the current Instruction Pointer (`IP`) to extract a non-encrypted single-byte decryption key (`smcKey`) [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:25-33]().
2. Configures an `InstructionDecoder` instance with `SMCTrampolineKey` and `CurrentKey` [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:39-42]().
3. Scans for pattern signatures, specifically looking for leading `NOP` instructions followed by `PUSHR_DWORD` referencing `BP` and `PUSHI_DWORD` [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:56-68]().
4. Verifies that the trampoline block terminates with an unconditional `JMP` instruction within a 200-byte window [src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:70-83]().

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/BasicSMCTrampolineDetector.cs:8-85`, `src/OldRod.Core/Disassembly/Inference/ISMCTrampolineDetector.cs:5-8`

---

## Function Factory and Exports Integration

The `ExportsAwareFunctionFactory` implements `IVMFunctionFactory` to integrate known method exports with dynamically discovered functions during abstract interpretation [src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs:7-14](). 

When `InferenceDisassembler` requests a new function instance via `GetOrCreateFunctionInfo`, the factory checks `DevirtualisationContext.VirtualisedMethods` to see if a function entry point matches a pre-identified export, returning the existing structure or instantiating a new `VMFunction` object accordingly [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:99-114](), [src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs:16-22]().

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/ExportsAwareFunctionFactory.cs:7-23`, `src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:94-114`

---

## Dumps and Diagnostic Output

Upon completing function disassembly, `VMCodeRecoveryStage` processes the returned `ControlFlowGraph` dictionary and evaluates output flags [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:65-94](). 

If enabled in `DevirtualisationOptions`, the stage generates:
- **Disassembled IL Dumps**: Writes export metadata, raw function signatures, inferred method signatures, and instruction traces to `.koi` files under the designated IL dumps directory [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:83-87,97-202]().
- **Control Flow Graph Dumps**: Serialises the CFG using Rivers DOT serialization utilities [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:23,89-93]().

Sources: `src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:83-202`

---

# Page: Code Analysis, AST Building, Recompiling and Clean-Up Stages

# Code Analysis, AST Building, Recompiling and Clean-Up Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs](src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs)
- [src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs](src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs)
- [src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs](src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs)
- [src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs](src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs)

</details>



### Purpose and Scope
This page details the later stages of the OldRod devirtualisation pipeline, executed after instruction decoding and control flow graph (CFG) construction. These stages bridge raw virtual machine instructions and final managed .NET CIL output by performing stack frame analysis, High-Level IL AST construction, CIL recompilation, flag helper injection, and final clean-up.

Sources:
- `src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:31-73`
- `src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:26-89`
- `src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:28-55`
- `src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs:19-29`

---

## Code Analysis Stage (`CodeAnalysisStage`)

The `CodeAnalysisStage` class implements `IStage` (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:31-37]()`) and processes each virtualised function to analyze stack frame layouts, infer method signatures, and assign physical method definitions.

1. **Frame Layout Detection**: For each method, it invokes `FrameLayoutDetector.DetectFrameLayout` using either export metadata or function structures (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:49-54]()`).
2. **Signature Inference**: If a method lacks a formal signature (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:55-56]()`), `CreateMethodSignature` builds a `MethodSignature` object containing parameter types and calling convention attributes derived from the frame layout (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:58-62]`, `[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:75-86]()`).
3. **Physical Method Binding**: If no physical method definition is mapped (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:64-65]()`), `AddPhysicalMethod` creates a new `MethodDefinition` stub within the target module (`[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:69-70]`, `[src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:88-107]()`).

```mermaid
graph TD
    A["CodeAnalysisStage"] -->|Iterates| B["VirtualisedMethod"]
    B -->|Detects Frame| C["DefaultFrameLayoutDetector"]
    B -->|Checks Signature| D{"Signature Exists?"}
    D -->|No| E["CreateMethodSignature"]
    D -->|Yes| F{"Physical Method Mapped?"}
    E --> F
    F -->|No| G["AddPhysicalMethod"]
    F -->|Yes| H["Next Method"]
    G --> H
```
Sources:
- `src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:31-107`

---

## IL AST Building Stage (`AstBuilderStage`)

The `AstBuilderStage` class implements `IStage` (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:26-30]()`) and is responsible for transforming control flow graphs into a structured High-Level IL Abstract Syntax Tree.

- Instantiates an `ILAstBuilder` instance with configured simplification limits (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:43-47]()`).
- Subscribes progress event handlers when `DumpAllControlFlowGraphs` is enabled in `OutputOptions` (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:50-66]()`).
- Invokes `builder.BuildAst` to convert the `ControlFlowGraph` and `FrameLayout` into an `ILCompilationUnit` (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:71-72]()`).
- Serializes graphs to DOT format if requested (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:82-87]`, `[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:91-112]()`).

```mermaid
graph TD
    A["AstBuilderStage"] -->|Configures| B["ILAstBuilder"]
    B -->|Builds AST| C["ILCompilationUnit"]
    C -->|Optional Dump| D["DotWriter"]
```
Sources:
- `src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:26-112`

---

## CIL Recompilation Stage (`RecompilerStage`)

The `RecompilerStage` class implements `IStage` (`[src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:28-32]()`) and handles the translation from IL AST to CIL AST and the final emission of managed CIL method bodies.

1. **Flag Helper Import**: Imports the `VmHelper` runtime class via `VmHelperGenerator.ImportFlagHelper` before processing functions (`[src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:36]()`).
2. **CIL AST Recompilation**: Uses `ILToCilRecompiler` to compile the `ILCompilationUnit` into a `CilCompilationUnit` (`[src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:71-72]`, `[src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:57-90]()`).
3. **CIL Code Generation**: Instantiates `CilMethodBodyGenerator` to compile the `CilCompilationUnit` into an actual `CilMethodBody` attached to the physical `MethodDefinition` (`[src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:122-133]()`).

```mermaid
graph TD
    A["RecompilerStage"] -->|Imports Helper| B["VmHelperGenerator"]
    A -->|Recompiles AST| C["ILToCilRecompiler"]
    C -->|Produces CIL AST| D["CilCompilationUnit"]
    D -->|Generates Body| E["CilMethodBodyGenerator"]
    E -->|Updates Method| F["MethodDefinition"]
```
Sources:
- `src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:28-139`

---

## Clean-Up Stage (`CleanUpStage`)

The `CleanUpStage` class implements `IStage` (`[src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs:19-23]()`) and serves as the final phase in the pipeline execution sequence (`[src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs:25-29]()`). It acts as an extension point for post-processing and module cleanup tasks.

Sources:
- `src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs:19-29`

---

## Pipeline Stage Architecture

```mermaid
graph TD
    subgraph "Pipeline Orchestrator"
        A["DevirtualisationContext"]
    end
    subgraph "Analysis & Build"
        B["CodeAnalysisStage"]
        C["AstBuilderStage"]
    end
    subgraph "Recompilation & Cleanup"
        D["RecompilerStage"]
        E["CleanUpStage"]
    end
    A --> B
    B --> C
    C --> D
    D --> E
```
Sources:
- `src/OldRod.Pipeline/Stages/CodeAnalysis/CodeAnalysisStage.cs:31-73`
- `src/OldRod.Pipeline/Stages/AstBuilding/AstBuilderStage.cs:26-89`
- `src/OldRod.Pipeline/Stages/Recompiling/RecompilerStage.cs:28-55`
- `src/OldRod.Pipeline/Stages/CleanUp/CleanUpStage.cs:19-29`

---

# Page: Diagnostics and Dumping

# Diagnostics and Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs](src/OldRod.Core/Ast/Cil/CilAstFormatter.cs)
- [src/OldRod.Pipeline/BasicBlockSerializer.cs](src/OldRod.Pipeline/BasicBlockSerializer.cs)
- [src/OldRod.Pipeline/DebuggingUtilities.cs](src/OldRod.Pipeline/DebuggingUtilities.cs)
- [src/OldRod.Pipeline/DevirtualisationException.cs](src/OldRod.Pipeline/DevirtualisationException.cs)

</details>



This section details the debugging utilities, GraphViz/DOT graph serialisation, CIL/IL dumping mechanisms, code formatters, and error handling primitives (including salvage mode exceptions) implemented within the OldRod pipeline (`OldRod.Pipeline` and `OldRod.Core`).

---

## 1. Overview of Diagnostic Infrastructure

OldRod includes robust diagnostic and introspection tools to aid developers in tracing the devirtualisation pipeline, visualising control flow graphs (CFGs), inspecting Abstract Syntax Trees (ASTs), and dumping intermediate representations. These facilities rely heavily on the external graph library `Rivers` and custom visitors that format AST nodes into structured string representations suitable for graph annotations and log output.

Sources: `src/OldRod.Pipeline/DebuggingUtilities.cs:29-32`, `src/OldRod.Pipeline/BasicBlockSerializer.cs:28-35`

---

## 2. Graph Serialisation and DOT Output

To inspect control flow graphs and AST structures visually, OldRod converts internal graph structures into the GraphViz DOT format using extension methods defined in `DebuggingUtilities` and `BasicBlockSerializer`.

### `DebuggingUtilities` Graph Conversion

`DebuggingUtilities` provides two primary extension methods for graph serialisation [src/OldRod.Pipeline/DebuggingUtilities.cs:31-90]:

1. **`ConvertToGraphViz(this Graph graph, string nodeContentsProperty)`**:
   - Iterates over subgraphs, creating corresponding `SubGraph` clusters with red styling (`src/OldRod.Pipeline/DebuggingUtilities.cs:38-42`).
   - Transforms graph nodes into `box3d` shapes, extracting contents from user data properties (`src/OldRod.Pipeline/DebuggingUtilities.cs:44-57`).
   - Processes edges, applying conditional styling (e.g., dashed grey lines for exception or end-finally conditions, red lines for condition 0) and formatting condition labels (`src/OldRod.Pipeline/DebuggingUtilities.cs:63-84`).

2. **`ConvertToGraphViz(this IAstNode astNode)`**:
   - Flattens an AST node hierarchy into a `Rivers.Graph` instance using a stack-based traversal (`src/OldRod.Pipeline/DebuggingUtilities.cs:93-126`).
   - Uses `ShortAstFormatter` to render node representations into descriptive labels (`src/OldRod.Pipeline/DebuggingUtilities.cs:103-114`).

### `BasicBlockSerializer`

`BasicBlockSerializer` implements `Rivers.Serialization.Dot.IUserDataSerializer` to control how basic blocks (`ILBasicBlock`, `ILAstBlock`, and `CilAstBlock`) are serialized into DOT node attributes [src/OldRod.Pipeline/BasicBlockSerializer.cs:28-57]:
- Delegates `CilAstBlock` serialisation to `CilAstFormatter` if available.
- Wraps block collections and instructions using `ToLinesWithMaxLength`, ensuring lines do not exceed 100 characters and appending GraphViz newline characters (`\l`) [src/OldRod.Pipeline/BasicBlockSerializer.cs:46-56, 64-84].

```mermaid
title "Graph and AST Serialization Architecture"
graph TD
    A["IAstNode"] -->|ConvertToGraphViz| B["Rivers.Graph"]
    C["Graph (CFG)"] -->|ConvertToGraphViz| B
    B -->|BasicBlockSerializer| D["Rivers.Serialization.Dot.IUserDataSerializer"]
    D -->|ToLinesWithMaxLength| E["GraphViz DOT Output"]

    subgraph "Code Entities"
        A
        C
        B
        D
    end
```
Sources: `src/OldRod.Pipeline/DebuggingUtilities.cs:29-129`, `src/OldRod.Pipeline/BasicBlockSerializer.cs:28-85`

---

## 3. CIL and IL AST Code Dumper Formatters

To present readable representations of instructions and expressions within dumps and graphs, OldRod employs visitor-based formatters.

### `CilAstFormatter`

`CilAstFormatter` implements `ICilAstVisitor<string>` to traverse and format CIL AST nodes into textual instructions [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:24-87]:
- **`VisitBlock`**: Iterates over statements in a `CilAstBlock`, enforces a 100-character line length limit, and formats lines with GraphViz line breaks (`\l`) [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:30-51].
- **`VisitAssignmentStatement`**: Formats variable assignments as `stloc <name> (<value>)` [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:58-61].
- **`VisitInstructionExpression`**: Formats instruction sequences, optionally prefixing with `fl_` if flag updates are required, alongside instruction operands [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:63-75].
- **`VisitUnboxToVmExpression` & `VisitVariableExpression`**: Handle unboxing and local variable loading representations (`unbox.tovm(...)` and `ldloc <name>`) [src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:77-85].

### `ShortAstFormatter`

Nested within `DebuggingUtilities`, `ShortAstFormatter` implements both `ICilAstVisitor<string>` and `IILAstVisitor<string>` to generate compact labels for AST graph nodes [src/OldRod.Pipeline/DebuggingUtilities.cs:131-163]. It maps units, blocks, statements, and expressions to concise string tokens.

```mermaid
title "Formatter and AST Visitor Architecture"
graph TD
    subgraph "OldRod.Core.Ast.Cil"
        CAF["CilAstFormatter"]
        CIF["CilInstructionFormatter"]
    end
    subgraph "OldRod.Pipeline"
        SAF["DebuggingUtilities.ShortAstFormatter"]
    end
    
    CAF -->|Uses| CIF
    SAF -->|Uses| CIF
    CAF -->|Implements| ICV["ICilAstVisitor<string>"]
    SAF -->|Implements| ICV
    SAF -->|Implements| IIV["IILAstVisitor<string>"]

    subgraph "Code Entities"
        CAF
        CIF
        SAF
    end
```
Sources: `src/OldRod.Core/Ast/Cil/CilAstFormatter.cs:24-87`, `src/OldRod.Pipeline/DebuggingUtilities.cs:131-163`

---

## 4. Error Handling and Salvage Mode

During pipeline execution, unexpected assembly structures, corrupted metadata streams, or unhandled VM opcodes can trigger devirtualisation failures. 

`DevirtualisationException` serves as the base exception type thrown across pipeline stages when an unrecoverable condition occurs [src/OldRod.Pipeline/DevirtualisationException.cs:21-36]:
- Provides default constructors, message-overloaded constructors, and inner exception wrappers (`src/OldRod.Pipeline/DevirtualisationException.cs:23-35`).
- Enables higher-level pipeline orchestrators to catch and log errors, facilitating salvage modes or graceful failure reporting without crashing the entire batch frontend.

Sources: `src/OldRod.Pipeline/DevirtualisationException.cs:21-36`

---

# Page: VM Instruction Set and Architecture Model

# VM Instruction Set and Architecture Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/ILCode.cs](src/OldRod.Core/Architecture/ILCode.cs)
- [src/OldRod.Core/Architecture/ILOpCodes.cs](src/OldRod.Core/Architecture/ILOpCodes.cs)
- [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs)
- [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs)

</details>



## Purpose and Scope

This page provides a high-level overview of OldRod's internal architectural model for KoiVM. Because KoiVM bytecode is stack-based, obfuscated, and uses dynamic constants, OldRod abstracts the raw stream into a robust Intermediate Language (`ILCode`), defines metadata and constant mapping structures, and implements instruction emulation to infer program state.

As a parent page, this section introduces the core components of the instruction set and architecture model. For deep technical details, implementation specifics, and edge cases, please refer to the child pages:
- [ILCode, ILOpCode and Pseudo-Opcodes](#4.1)
- [Koi Stream and VM Constants](#4.2)
- [Instruction Emulation](#4.3)

---

## Architecture Overview

OldRod decouples raw KoiVM bytecode interpretation from high-level analysis by mapping raw opcode bytes to structured `ILCode` members and defining helper classes for instruction metadata, flag operations, and stack emulation.

```mermaid
graph TD
    subcode["Code Entity Space"]
    subgraph Architecture ["Architecture & Instruction Model"]
        ILCodeEnum["ILCode.cs\n(ILCode Enum)"]
        ILOpCodesClass["ILOpCodes.cs\n(ILOpCode Definitions)"]
        FlagSimplifier["FlagOperationSimplifier.cs\n(VMConstants & VMFlags)"]
    end

    ILCodeEnum -->| "Defines Opcodes & Pseudo-Opcodes" | ILOpCodesClass
    ILOpCodesClass -->| "Used by Pipeline & Transforms" | FlagSimplifier

    style Architecture fill:none
```
*Figure 4.1: High-level relationship between architecture definitions and instruction models [src/OldRod.Core/Architecture/ILCode.cs:19-149]().*

---

## 4.1. ILCode, ILOpCode and Pseudo-Opcodes

OldRod defines its own intermediate instruction set via the `ILCode` enumeration [src/OldRod.Core/Architecture/ILCode.cs:19-149]() and `ILOpCodes` definitions [src/OldRod.Core/Architecture/ILOpCodes.cs:21-126](). These structures model stack operations, local/register manipulation, arithmetic, control flow, and a set of `__pseudo` opcodes introduced during AST simplification (such as `__NOT_DWORD`, `__NEG_DWORD`, and relational comparisons).

```mermaid
graph TD
    subgraph InstructionModel ["Instruction & Simplification Model"]
        ILCodeFile["ILCode.cs\n(ILCode Enum)"]
        LogicSimplifierFile["LogicSimplifier.cs\n(Pseudo-Opcode Patterns)"]
        FlagSimplifierFile["FlagOperationSimplifier.cs\n(Flag Optimization)"]
    end

    ILCodeFile -->| "Declares __NOT, __NEG, __AND" | LogicSimplifierFile
    ILCodeFile -->| "Declares CMP and FL logic" | FlagSimplifierFile

    style InstructionModel fill:none
```
*Figure 4.2: Instruction model and pseudo-opcode usage in transformation passes [src/OldRod.Core/Architecture/ILCode.cs:111-149]().*

For detailed instruction definitions, flow control semantics, stack behaviors, `VMFlags`, and pseudo-opcodes, see [ILCode, ILOpCode and Pseudo-Opcodes](#4.1).

Sources:
- `src/OldRod.Core/Architecture/ILCode.cs` [1-150]()
- `src/OldRod.Core/Architecture/ILOpCodes.cs` [1-126]()
- `src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs` [33-149]()

---

## 4.2. Koi Stream and VM Constants

Devirtualisation requires parsing the `#Koi` metadata stream embedded within protected .NET modules to recover constant pools, export tables, function signatures, ECall opcodes, and exception handler structures. OldRod maps these runtime constants into strongly-typed representations such as `VMConstants` and `VMFlags` [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:84-89]().

For details on stream parsing, export resolution, and constant mapping, see [Koi Stream and VM Constants](#4.2).

Sources:
- `src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs` [84-125]()

---

## 4.3. Instruction Emulation

To resolve dynamic jumps, evaluate register states, and track stack modifications during disassembly, OldRod utilizes an instruction emulation layer. This includes classes like `InstructionEmulator`, `VMSlot`, and associated register state tracking mechanisms that infer concrete or symbolic values at compile time.

For details on register state inference and slot tracking, see [Instruction Emulation](#4.3).

---

# Page: ILCode, ILOpCode and Pseudo-Opcodes

# ILCode, ILOpCode and Pseudo-Opcodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/ILCode.cs](src/OldRod.Core/Architecture/ILCode.cs)
- [src/OldRod.Core/Architecture/ILFlowControl.cs](src/OldRod.Core/Architecture/ILFlowControl.cs)
- [src/OldRod.Core/Architecture/ILInstruction.cs](src/OldRod.Core/Architecture/ILInstruction.cs)
- [src/OldRod.Core/Architecture/ILOpCode.cs](src/OldRod.Core/Architecture/ILOpCode.cs)
- [src/OldRod.Core/Architecture/ILOpCodes.cs](src/OldRod.Core/Architecture/ILOpCodes.cs)
- [src/OldRod.Core/Architecture/ILOperandType.cs](src/OldRod.Core/Architecture/ILOperandType.cs)
- [src/OldRod.Core/Architecture/ILStackBehaviour.cs](src/OldRod.Core/Architecture/ILStackBehaviour.cs)
- [src/OldRod.Core/Architecture/VMCalls.cs](src/OldRod.Core/Architecture/VMCalls.cs)
- [src/OldRod.Core/Architecture/VMFlags.cs](src/OldRod.Core/Architecture/VMFlags.cs)
- [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs)
- [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs)
- [src/OldRod.Core/Disassembly/Annotations/ThrowAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/ThrowAnnotation.cs)
- [src/OldRod.Core/Emulation/InstructionEmulator.cs](src/OldRod.Core/Emulation/InstructionEmulator.cs)
- [src/OldRod.Core/Recompiler/Transform/CilTransformEventArgs.cs](src/OldRod.Core/Recompiler/Transform/CilTransformEventArgs.cs)

</details>



This page covers the instruction definitions, flow control models, stack behaviour flags, virtual machine flags (`VMFlags`), and pseudo-opcodes (`__`-prefixed instructions) used by OldRod's internal intermediate language (IL) model to represent and simplify KoiVM bytecode.

---

## Purpose and Scope

OldRod converts raw KoiVM virtual machine bytecode streams into a structured, platform-independent intermediate language (`ILInstruction`). The instruction model is defined around two primary components:
1. **`ILCode`**: An enumeration of all supported base and pseudo instruction codes [src/OldRod.Core/Architecture/ILCode.cs:17-150]().
2. **`ILOpCode`**: A lightweight value type (`struct`) that bundles an `ILCode` with metadata attributes such as operand types, flow control, stack consumption/production, and flag side effects [src/OldRod.Core/Architecture/ILOpCode.cs:21-65]().

Sources:
- `src/OldRod.Core/Architecture/ILCode.cs` [src/OldRod.Core/Architecture/ILCode.cs:1-150]()
- `src/OldRod.Core/Architecture/ILOpCode.cs` [src/OldRod.Core/Architecture/ILOpCode.cs:1-65]()

---

## Instruction Definitions and Packing (`ILCode`, `ILOpCode`)

The instruction representation separates the identity of the operation (`ILCode`) from its execution properties (`ILOpCode`). The `ILOpCode` struct packs metadata into an internal 32-bit integer field (`_flags`) using bit shifts and bit masks:

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ILOpCode"] --> B["ILCode Code"]
        A --> C["AffectedFlags (VMFlags)"]
        A --> D["OperandType (ILOperandType)"]
        A --> E["FlowControl (ILFlowControl)"]
        A --> F["StackBehaviourPop (ILStackBehaviour)"]
        A --> G["StackBehaviourPush (ILStackBehaviour)"]
    end
```
*Figure 1: `ILOpCode` metadata property breakdown.*

- **`AffectedFlagsOffset` / `AffectedFlagsMask`**: Tracks which arithmetic/logic flags are modified by the instruction [src/OldRod.Core/Architecture/ILOpCode.cs:23-24]().
- **`OperandTypeOffset` / `OperandTypeMask`**: Determines if an instruction takes no operands, a register, a 32-bit immediate, or a 64-bit immediate [src/OldRod.Core/Architecture/ILOpCode.cs:25-26]().
- **`FlowControlOffset` / `FlowControlMask`**: Specifies the control flow category (`Next`, `Jump`, `Call`, `Return`, `VCall`) [src/OldRod.Core/Architecture/ILOpCode.cs:27-28]().
- **`StackBehaviourPopOffset` / `StackBehaviourPushOffset`**: Encodes virtual stack consumption and production behavior [src/OldRod.Core/Architecture/ILOpCode.cs:29-32]().

Static instances of all instructions are registered inside `ILOpCodes` (e.g., `NOP`, `LIND_PTR`, `PUSHR_DWORD`) [src/OldRod.Core/Architecture/ILOpCodes.cs:21-126]().

Sources:
- `src/OldRod.Core/Architecture/ILOpCode.cs` [src/OldRod.Core/Architecture/ILOpCode.cs:21-65]()
- `src/OldRod.Core/Architecture/ILOpCodes.cs` [src/OldRod.Core/Architecture/ILOpCodes.cs:21-126]()

---

## Flow Control and Stack Behaviour

### Flow Control (`ILFlowControl`)
Instruction flow behaviour is classified using the `ILFlowControl` enumeration, dictating how control proceeds after an instruction executes:
- `Next`: Execution proceeds to the immediately following sequential instruction [src/OldRod.Core/Architecture/ILFlowControl.cs:21]().
- `Jump`: Unconditional jump to a target offset [src/OldRod.Core/Architecture/ILFlowControl.cs:22]().
- `ConditionalJump`: Branch based on flag states (e.g., `JZ`, `JNZ`) [src/OldRod.Core/Architecture/ILFlowControl.cs:23]().
- `Call`: Invokes a virtual function or target [src/OldRod.Core/Architecture/ILFlowControl.cs:24]().
- `Return`: Returns from the current virtual method frame [src/OldRod.Core/Architecture/ILFlowControl.cs:25]().
- `VCall`: Executes a virtual service call (e.g., `BOX`, `ECALL`, `LDFLD`) [src/OldRod.Core/Architecture/ILFlowControl.cs:26]().

### Stack Behaviour (`ILStackBehaviour`)
The virtual stack layout uses `ILStackBehaviour` to declare item types popped from and pushed onto the evaluation stack [src/OldRod.Core/Architecture/ILStackBehaviour.cs:19-51](). Values range from simple types (`PopAny`, `PushDword`, `PushQword`) to compound stack behaviors (`PopDword_PopDword`, `PopObject_PopPtr`) [src/OldRod.Core/Architecture/ILStackBehaviour.cs:22-50]().

Sources:
- `src/OldRod.Core/Architecture/ILFlowControl.cs` [src/OldRod.Core/Architecture/ILFlowControl.cs:1-28]()
- `src/OldRod.Core/Architecture/ILStackBehaviour.cs` [src/OldRod.Core/Architecture/ILStackBehaviour.cs:1-52]()

---

## Virtual Machine Flags (`VMFlags`)

KoiVM utilizes a flag register (`FL`) to store processor status codes resulting from arithmetic and comparison instructions. OldRod models these via the `VMFlags` bitfield enumeration [src/OldRod.Core/Architecture/VMFlags.cs:21-34]():

```mermaid
graph TD
    subgraph "Code Entity Space"
        VMFlags["VMFlags Enum"] --> OVERFLOW["OVERFLOW (1)"]
        VMFlags --> CARRY["CARRY (2)"]
        VMFlags --> ZERO["ZERO (4)"]
        VMFlags --> SIGN["SIGN (8)"]
        VMFlags --> UNSIGNED["UNSIGNED (16)"]
        VMFlags --> BEHAV["BEHAV1, BEHAV2, BEHAV3 (32-128)"]
    end
```
*Figure 2: Structure of `VMFlags`.*

These flags are manipulated during condition checks and are simplified via passes like `FlagOperationSimplifier` to recover standard CIL comparison and branching operators [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:131-160]().

Sources:
- `src/OldRod.Core/Architecture/VMFlags.cs` [src/OldRod.Core/Architecture/VMFlags.cs:1-35]()
- `src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs` [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:1-163]()

---

## Pseudo-Opcodes

Pseudo-opcodes are synthetic instructions prefixed with `__` in the `ILCode` enumeration [src/OldRod.Core/Architecture/ILCode.cs:111-149](). They are not executed directly by KoiVM bytecode interpreters; instead, they are introduced during the AST building and simplification pipeline (such as in `LogicSimplifier` and `FlagOperationSimplifier`) to represent high-level operations derived from instruction patterns.

Examples of pseudo-opcodes include:
- **Bitwise and Logical Operators**: `__NOT_DWORD`, `__NOT_QWORD`, `__OR_DWORD`, `__AND_DWORD`, `__XOR_DWORD` [src/OldRod.Core/Architecture/ILCode.cs:112-128]()
- **Arithmetic Inversions**: `__NEG_DWORD`, `__NEG_QWORD`, `__SUB_DWORD` [src/OldRod.Core/Architecture/ILCode.cs:115-131]()
- **Relational Comparisons**: `__EQUALS_DWORD`, `__GT_DWORD`, `__LT_DWORD` [src/OldRod.Core/Architecture/ILCode.cs:134-149]()
- **Exception Handling**: `__PUSH_EXCEPTION` [src/OldRod.Core/Architecture/ILCode.cs:132]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        Raw["Raw VM Instructions"] --> Disassembler["Inference Disassembler"]
        Disassembler --> ILInst["ILInstruction (Base ILCode)"]
        ILInst --> Simplifier["LogicSimplifier / FlagOperationSimplifier"]
        Simplifier --> Pseudo["Pseudo-Opcodes (__NOT, __EQUALS, __AND)"]
        Pseudo --> AST["IL AST Node Model"]
    end
```
*Figure 3: Introduction of pseudo-opcodes through AST transform pipelines.*

Sources:
- `src/OldRod.Core/Architecture/ILCode.cs` [src/OldRod.Core/Architecture/ILCode.cs:111-149]()
- `src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs` [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs:33-135]()
- `src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs` [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:25-83]()

---

# Page: Koi Stream and VM Constants

# Koi Stream and VM Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/EHType.cs](src/OldRod.Core/Architecture/EHType.cs)
- [src/OldRod.Core/Architecture/KoiStream.cs](src/OldRod.Core/Architecture/KoiStream.cs)
- [src/OldRod.Core/Architecture/Utils.cs](src/OldRod.Core/Architecture/Utils.cs)
- [src/OldRod.Core/Architecture/VMConstants.cs](src/OldRod.Core/Architecture/VMConstants.cs)
- [src/OldRod.Core/Architecture/VMECallOpCode.cs](src/OldRod.Core/Architecture/VMECallOpCode.cs)
- [src/OldRod.Core/Architecture/VMExportInfo.cs](src/OldRod.Core/Architecture/VMExportInfo.cs)
- [src/OldRod.Core/Architecture/VMFunctionSignature.cs](src/OldRod.Core/Architecture/VMFunctionSignature.cs)
- [src/OldRod.Pipeline/KoiVmAwareStreamReader.cs](src/OldRod.Pipeline/KoiVmAwareStreamReader.cs)
- [src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs](src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs)

</details>



## Purpose and Scope
This page details how OldRod interacts with KoiVM's custom PE metadata stream (designated as `#Koi`) and how it recovers, represents, and resolves VM constants, export information, virtual function signatures, ECall opcodes, and exception handler (EH) types. This subsystem bridges raw metadata byte structures and the high-level architecture models used throughout the devirtualisation pipeline.

---

## 1. The `#Koi` Metadata Stream (`KoiStream`)

KoiVM embeds proprietary metadata structures into a custom .NET metadata stream named `#Koi`. OldRod registers a custom metadata stream reader, `KoiVmAwareStreamReader`, which intercepts metadata stream loading and instantiates a `KoiStream` wrapper whenever `#Koi` is encountered.

`KoiStream` extends `CustomMetadataStream` and parses a binary format starting with a 32-bit magic signature (`0x68736966`). The stream body contains three primary collections:
1. **Metadata References (`References`)**: Compressed ID-to-Token mappings linking VM bytecode operands back to original .NET metadata tokens.
2. **String Table (`Strings`)**: Unicode strings indexed by compressed IDs.
3. **Exports (`Exports`)**: Descriptors pointing to entrypoints of virtualised methods or intra-linked method signatures.

The `ResolveReference` method looks up a reference ID from the stack or instruction stream, translates coded tokens via `Utils.FromCodedToken`, and resolves them against the parent `ResolutionContext` module.

```mermaid
graph TD
    A["KoiVmAwareStreamReader"] -->|"Intercepts #Koi stream"| B["KoiStream"]
    B -->|"Parses header (0x68736966)"| C["Metadata References"]
    B -->|"Parses string table"| D["Unicode Strings"]
    B -->|"Parses VMExportInfo entries"| E["VM Exports"]
    B -->|"ResolveReference()"| F["ModuleDefinition.LookupMember()"]

    subCodeSpace["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    style A fill:#fff,stroke:#000,stroke-width:1px;
    style B fill:#fff,stroke:#000,stroke-width:1px;
    style C fill:#fff,stroke:#000,stroke-width:1px;
    style D fill:#fff,stroke:#000,stroke-width:1px;
    style E fill:#fff,stroke:#000,stroke-width:1px;
    style F fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `src/OldRod.Pipeline/KoiVmAwareStreamReader.cs:26-58]`, `src/OldRod.Core/Architecture/KoiStream.cs:28-130`, `src/OldRod.Core/Architecture/Utils.cs:79-100`

---

## 2. Export Information & Function Signatures (`VMExportInfo`, `VMFunctionSignature`)

Exports defined in the `#Koi` stream are parsed into `VMExportInfo` objects, which describe either a callable virtual method entrypoint or an intra-linked method signature (`IsSignatureOnly`).

Each `VMExportInfo` contains:
- `EntrypointAddress`: The virtual address offset where the VM function starts (or `0` if signature-only).
- `EntryKey`: The decryption or entry key used when entering the virtual method.
- `Signature`: A `VMFunctionSignature` instance specifying calling conventions and parameter/return tokens.

`VMFunctionSignature` parses a signature header byte (`Flags`), a compressed count of parameters, parameter metadata tokens, and a return type metadata token.

Sources: `src/OldRod.Core/Architecture/VMExportInfo.cs:21-60]`, `src/OldRod.Core/Architecture/VMFunctionSignature.cs:23-66`

---

## 3. VM Constants and Resolution (`VMConstants`, `ConstantsResolutionStage`)

KoiVM obfuscates VM instruction mappings, registers, flags, opcodes, and internal IDs by storing them across fields in a generated runtime constants class. The `ConstantsResolutionStage` is responsible for populating the `VMConstants` model either via auto-detection or user overrides.

`VMConstants` stores mappings for:
- `ConstantFields`: Raw field-to-byte mappings extracted from the constants class.
- `OpCodes`: Maps obfuscated byte values to `ILCode` opcodes.
- `Flags`: Maps bytes to `VMFlags` bitmasks.
- `Registers`: Maps bytes to `VMRegisters`.
- `VMCalls`: Maps bytes to `VMCalls` intrinsic identifiers.
- `ECallOpCodes`: Maps bytes to `VMECallOpCode` values.
- `EHTypes`: Maps bytes to `EHType` exception handler semantics.
- `HelperInit`: Initialization helper ID.
- `FlagInstance`: Instance flag specifier.
- `KeyScalar`: Extracted key scalar value.

```mermaid
graph TD
    A["ConstantsResolutionStage"] -->|"Locates Constants Type"| B["LocateConstantsType()"]
    B -->|"Parses static fields"| C["ParseConstantValues()"]
    C -->|"AutoDetectConstants()"| D["VMConstants Model"]
    D -->|"Registers"| E["VMRegisters Mapping"]
    D -->|"Flags"| F["VMFlags Mapping"]
    D -->|"OpCodes"| G["ILCode Mapping"]
    D -->|"VMCalls"| H["VMCalls Mapping"]
    D -->|"ECalls"| I["VMECallOpCode Mapping"]
    D -->|"EH Types"| J["EHType Mapping"]

    subCodeSpace["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    style A fill:#fff,stroke:#000,stroke-width:1px;
    style B fill:#fff,stroke:#000,stroke-width:1px;
    style C fill:#fff,stroke:#000,stroke-width:1px;
    style D fill:#fff,stroke:#000,stroke-width:1px;
    style E fill:#fff,stroke:#000,stroke-width:1px;
    style F fill:#fff,stroke:#000,stroke-width:1px;
    style G fill:#fff,stroke:#000,stroke-width:1px;
    style H fill:#fff,stroke:#000,stroke-width:1px;
    style I fill:#fff,stroke:#000,stroke-width:1px;
    style J fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `src/OldRod.Core/Architecture/VMConstants.cs:22-103]`, `src/OldRod.Pipeline/Stages/ConstantsResolution/ConstantsResolutionStage.cs:33-130`

---

## 4. ECall Opcodes and Exception Handler Types (`VMECallOpCode`, `EHType`)

KoiVM handles external calls and exception handling through dedicated byte-code mappings managed by `VMConstants`:

- `VMECallOpCode`: Defines external call dispatch opcodes (`CALL`, `CALLVIRT`, `NEWOBJ`, `CALLVIRT_CONSTRAINED`).
- `EHType`: Defines exception handling block types (`CATCH`, `FILTER`, `FAULT`, `FINALLY`).

These enumerations allow the disassembler and recompiler stages to correctly reconstruct .NET method invocations and structured exception handling clauses.

Sources: `src/OldRod.Core/Architecture/VMECallOpCode.cs:19-25]`, `src/OldRod.Core/Architecture/EHType.cs:19-27`

---

# Page: Instruction Emulation

# Instruction Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/example-config.json](doc/example-config.json)
- [src/OldRod.Core/Architecture/ILInstruction.cs](src/OldRod.Core/Architecture/ILInstruction.cs)
- [src/OldRod.Core/Architecture/ILOpCode.cs](src/OldRod.Core/Architecture/ILOpCode.cs)
- [src/OldRod.Core/Architecture/ILStackBehaviour.cs](src/OldRod.Core/Architecture/ILStackBehaviour.cs)
- [src/OldRod.Core/Architecture/VMFlags.cs](src/OldRod.Core/Architecture/VMFlags.cs)
- [src/OldRod.Core/CodeGen/VmHelper.cs](src/OldRod.Core/CodeGen/VmHelper.cs)
- [src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs](src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs)
- [src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs](src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs)
- [src/OldRod.Core/Emulation/EmulationException.cs](src/OldRod.Core/Emulation/EmulationException.cs)
- [src/OldRod.Core/Emulation/InstructionEmulator.cs](src/OldRod.Core/Emulation/InstructionEmulator.cs)
- [src/OldRod.Core/Emulation/VMSlot.cs](src/OldRod.Core/Emulation/VMSlot.cs)
- [src/OldRod/Json/ConstantsConfiguration.cs](src/OldRod/Json/ConstantsConfiguration.cs)

</details>



## Purpose and Scope

This page documents the instruction emulation subsystem within `OldRod.Core`, which is responsible for simulating KoiVM instruction execution, maintaining local register and stack slot states via `VMSlot`, and inferring concrete runtime values using `InstructionEmulator`. While OldRod primarily relies on static abstract interpretation and data flow analysis for devirtualisation, the mini-emulator is utilized for localized evaluation tasks and target dependency calculations.

---

## 1. `VMSlot` Primitive Storage Layout

KoiVM operates on untyped stack and register data that can represent various primitive widths or object references. OldRod models this using the `VMSlot` structure (`src/OldRod.Core/Emulation/VMSlot.cs`), which utilizes an explicit struct layout (`[StructLayout(LayoutKind.Explicit)]`) to alias different primitive types over the same memory offset.

### Structure Definition

| Field Name | Type | Offset | Description |
| :--- | :--- | :--- | :--- |
| `_u8` / `_r8` | `ulong` / `double` | `0` | 64-bit integer or floating-point value. |
| `_u4` / `_r4` | `uint` / `float` | `0` | 32-bit integer or floating-point value. |
| `_u2` | `ushort` | `0` | 16-bit unsigned integer value. |
| `_u1` | `byte` | `0` | 8-bit unsigned integer / byte value. |
| `_o` | `object` | `8` | Reference type / boxed object slot. |

Properties on `VMSlot` automatically manage mutual exclusivity between raw numeric backing fields and object references. For instance, setting an integer property resets the object reference `_o` to `null`, while setting `O` resets `_u8` to `0` [src/OldRod.Core/Emulation/VMSlot.cs:39-107]().

```mermaid
graph TD
    sub:VMSlot["VMSlot struct (src/OldRod.Core/Emulation/VMSlot.cs)"]
    sub:VMSlot --> fieldU8["_u8 / _r8 (Offset 0)"]
    sub:VMSlot --> fieldU4["_u4 / _r4 (Offset 0)"]
    sub:VMSlot --> fieldU2["_u2 (Offset 0)"]
    sub:VMSlot --> fieldU1["_u1 (Offset 0)"]
    sub:VMSlot --> fieldObj["_o (Offset 8)"]

    style sub:VMSlot fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `VMSlot` primitive union storage.*

Sources: `src/OldRod.Core/Emulation/VMSlot.cs`

---

## 2. The `InstructionEmulator` Engine

The `InstructionEmulator` class (`src/OldRod.Core/Emulation/InstructionEmulator.cs`) acts as a lightweight evaluation engine. Upon construction, it initializes all CPU-like virtual registers (`VMRegisters`) up to `VMRegisters.Max` with fresh `VMSlot` instances [src/OldRod.Core/Emulation/InstructionEmulator.cs:30-34]().

### Key Properties and State Containers
* `Registers`: An `IDictionary<VMRegisters, VMSlot>` holding current register values [src/OldRod.Core/Emulation/InstructionEmulator.cs:36-39]().
* `Stack`: A `Stack<VMSlot>` modeling the virtual evaluation stack [src/OldRod.Core/Emulation/InstructionEmulator.cs:41-44]().

### Execution Flow

When `EmulateInstruction(ILInstruction instruction)` is invoked, the emulator updates the instruction pointer (`IP`) and stack pointer (`SP`) based on the current `ProgramState` associated with the instruction [src/OldRod.Core/Emulation/InstructionEmulator.cs:46-59](). It then switches on the underlying `ILCode` opcode [src/OldRod.Core/Emulation/InstructionEmulator.cs:60-61]().

```mermaid
graph TD
    Start["EmulateInstruction(ILInstruction instruction)"] --> CheckNull["Verify instruction.ProgramState != null"]
    CheckNull --> SetIP["Registers[VMRegisters.IP] = Offset + Size"]
    CheckNull --> SetSP["Registers[VMRegisters.SP] = Stack.Count"]
    SetIP --> SwitchOp["Switch on instruction.OpCode.Code"]
    SetSP --> SwitchOp
    
    SwitchOp -->|"PUSHR_*"| PushReg["Push Register VMSlot to Stack"]
    SwitchOp -->|"PUSHI_*"| PushImm["Push Immediate Value (Sign-extended)"]
    SwitchOp -->|"ADD_*"| AddOp["Pop two values, add, push result"]
    SwitchOp -->|"POP"| PopOp["Pop value from Stack into Register"]
    SwitchOp -->|"NOP"| NopOp["No operation"]
    SwitchOp -->|"Unsupported"| ThrowEx["Throw EmulationException"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style SwitchOp fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Emulation execution and data flow inside `InstructionEmulator`.*

Sources: `src/OldRod.Core/Emulation/InstructionEmulator.cs`

---

## 3. Dependent Instruction Emulation

To evaluate an instruction that depends on prior calculations, `InstructionEmulator` provides `EmulateDependentInstructions(ILInstruction instruction)` [src/OldRod.Core/Emulation/InstructionEmulator.cs:152-161](). This method retrieves all upstream instruction dependencies via `instruction.GetAllDependencies()` [src/OldRod.Core/Emulation/InstructionEmulator.cs:155](), sorts them by code offset [src/OldRod.Core/Emulation/InstructionEmulator.cs:156](), and emulates each prerequisite sequentially before executing the target instruction [src/OldRod.Core/Emulation/InstructionEmulator.cs:159-160]().

Sources: `src/OldRod.Core/Emulation/InstructionEmulator.cs`, `src/OldRod.Core/Architecture/ILInstruction.cs`

---

## 4. Flag Emulation and Type Helpers

While `InstructionEmulator` manages core arithmetic and stack manipulation, helper methods for flag calculation and type normalization reside in `VmHelper` (`src/OldRod.Core/CodeGen/VmHelper.cs`).

### Flag Calculations (`UpdateFL`)
`VmHelper.UpdateFL` computes processor flags (`OVERFLOW`, `CARRY`, `ZERO`, `SIGN`) for 32-bit and 64-bit operations [src/OldRod.Core/CodeGen/VmHelper.cs:42-70]():
* **Zero Flag (`FL_ZERO`)**: Set if `result == 0` [src/OldRod.Core/CodeGen/VmHelper.cs:46,61]().
* **Sign Flag (`FL_SIGN`)**: Set if the most significant bit of `result` is active [src/OldRod.Core/CodeGen/VmHelper.cs:48,63]().
* **Overflow Flag (`FL_OVERFLOW`)**: Evaluated via sign bit comparisons (`((op1 ^ flResult) & (op2 ^ flResult) & SignMask) != 0`) [src/OldRod.Core/CodeGen/VmHelper.cs:50,65]().
* **Carry Flag (`FL_CARRY`)**: Evaluated via bitwise carry propagation logic [src/OldRod.Core/CodeGen/VmHelper.cs:52,67]().

### Type Normalisation (`ConvertToVmType`)
`VmHelper.ConvertToVmType` normalizes .NET runtime objects and primitives into unsigned representations matching KoiVM's internal expectations (e.g., converting signed integers, enums, booleans, and pointers to uniform unsigned backing types) [src/OldRod.Core/CodeGen/VmHelper.cs:72-116]().

Sources: `src/OldRod.Core/CodeGen/VmHelper.cs`

---

# Page: Disassembly and Inference Engine

# Disassembly and Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs](src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs)

</details>



The disassembly and inference engine is responsible for reading raw KoiVM bytecode from the `#Koi` stream, decoding instructions, performing agenda-driven abstract interpretation, and recovering the structural control flow and data dependencies of virtualised functions. Orchestrated primarily by `InferenceDisassembler` [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-379] and invoked during the `VMCodeRecoveryStage` [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95], this subsystem transforms opaque byte streams into graph representations with typed operations and explicit annotations.

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-379](), [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95]()

---

## Component Relationship Overview

The following diagram illustrates how the core components of the disassembly and inference subsystem collaborate to convert raw byte streams into structured control flow graphs.

```mermaid
graph TD
    subgraph "Core Entities"
        KS[KoiStream] --> ID[InstructionDecoder]
        VC[VMConstants] --> ID
        ID --> IP[InstructionProcessor]
        IP --> PS[ProgramState]
        IP --> CFGB[ControlFlowGraphBuilder]
        IDIS[InferenceDisassembler] --> ID
        IDIS --> IP
        IDIS --> CFGB
        CFGB --> CFG[ControlFlowGraph]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:38-46]()

---

## 5.1 Instruction Decoding and Inference Disassembler

The entry point for transforming raw bytecode into higher-level instruction objects is `InstructionDecoder`, which reads byte streams using `VMConstants` for opcode mappings. The `InferenceDisassembler` coordinates an agenda-driven abstract interpretation loop (`DisassembleFunctions`) that traverses basic block branches, discovers new functions dynamically via `IVMFunctionFactory`, resolves unknown exit keys, and detects Self-Modifying Code (SMC) trampolines via `ISMCTrampolineDetector`.

For detailed information, see [Instruction Decoding and Inference Disassembler](#5.1).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-188]()

---

## 5.2 Data Flow and Program State

To reason about register contents, stack layouts, and runtime values without full concrete execution, the engine tracks abstract state across instructions. `ProgramState` encapsulates the current IP, execution key, `StackState`, `RegisterState`, and `EHFrame` states. Values on the stack and in registers are wrapped as `SymbolicValue` instances, allowing the engine to trace expressions and handle state merging at control flow join points.

For detailed information, see [Data Flow and Program State](#5.2).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:164-177]()

---

## 5.3 Instruction Processing and Control Flow Graphs

`InstructionProcessor` handles state transitions for individual opcodes, updating registers, pushing/popping stack values, and determining branch targets. The resulting blocks and branch relationships are fed into `ControlFlowGraphBuilder`, which constructs the final `ControlFlowGraph` complete with basic blocks, exception handling (EH) clusters, and abnormal edge routing.

For detailed information, see [Instruction Processing and Control Flow Graphs](#5.3).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:42-44]()

---

## Data Flow and State Tracking Model

The following diagram maps out the data structures responsible for tracking execution state during abstract interpretation.

```mermaid
graph TD
    subgraph "State Tracking Space"
        PS[ProgramState] --> SS[StackState]
        PS --> RS[RegisterState]
        PS --> EHF[EHFrame]
        SS --> SV[SymbolicValue]
        RS --> SV
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:169-176]()

---

## 5.4 VCall Processing and Annotations

Virtual calls (`VCALL`) encapsulate complex operations such as object boxing, runtime environment calls (`ECALL`), field loads/stores (`LDFLD`/`STFLD`), and metadata token resolution (`TOKEN`). The inference engine resolves these instructions and attaches instances from the `Annotation` type family, embedding high-level semantic metadata directly into the decoded instructions.

For detailed information, see [VCall Processing and Annotations](#5.4).

Sources: [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:130-142]()

---

## 5.5 Stack Frame Layout Detection

KoiVM functions store local variables and parameters within a virtual stack frame structure. The `IFrameLayout` interface and `DefaultFrameLayoutDetector` analyze stack references and frame manipulation patterns to reconstruct parameter lists and local variable types, enabling accurate translation back to standard CIL methods later in the pipeline.

For detailed information, see [Stack Frame Layout Detection](#5.5).

Sources: [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-46]()

---

# Page: Instruction Decoding and Inference Disassembler

# Instruction Decoding and Inference Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/Annotations/CallAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/CallAnnotation.cs)
- [src/OldRod.Core/Disassembly/DisassemblyException.cs](src/OldRod.Core/Disassembly/DisassemblyException.cs)
- [src/OldRod.Core/Disassembly/Inference/FunctionEventArgs.cs](src/OldRod.Core/Disassembly/Inference/FunctionEventArgs.cs)
- [src/OldRod.Core/Disassembly/Inference/IVMFunctionFactory.cs](src/OldRod.Core/Disassembly/Inference/IVMFunctionFactory.cs)
- [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs](src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs)
- [src/OldRod.Core/Disassembly/Inference/VMFunction.cs](src/OldRod.Core/Disassembly/Inference/VMFunction.cs)
- [src/OldRod.Core/Disassembly/InstructionDecoder.cs](src/OldRod.Core/Disassembly/InstructionDecoder.cs)
- [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs](src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs)

</details>



## Purpose and Scope
This page details the instruction decoding mechanism and the agenda-driven abstract interpretation engine responsible for recovering KoiVM bytecode into structured virtual machine functions and control flow graphs. The primary components discussed are `InstructionDecoder`, `VMFunction`, and `InferenceDisassembler`, along with their handling of encrypted bytecode streams, exit keys, and Self-Modifying Code (SMC) trampolines.

Sources:
- `src/OldRod.Core/Disassembly/InstructionDecoder.cs` [src/OldRod.Core/Disassembly/InstructionDecoder.cs:23-188]()
- `src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs` [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-188]()
- `src/OldRod.Core/Disassembly/Inference/VMFunction.cs` [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:25-91]()

---

## Instruction Decoding (`InstructionDecoder`)
The `InstructionDecoder` class is responsible for reading encrypted opcodes and operands from the `#Koi` metadata stream [src/OldRod.Core/Disassembly/InstructionDecoder.cs:23-188](). KoiVM encrypts its bytecode stream dynamically using a rolling key algorithm where each read byte alters the active decryption key.

### Key Sliding and Decryption
When a byte is read, it is decrypted using the current decryption key (`CurrentKey`). The key is then updated multiplicatively and additively using a scalar defined in `VMConstants` [src/OldRod.Core/Disassembly/InstructionDecoder.cs:87-100]():
```csharp
byte b = (byte) (rawValue ^ key);
key = key * _constants.KeyScalar + b;
CurrentKey = key;
```

If an SMC trampoline is active, an additional XOR mask (`SMCTrampolineKey`) is applied to the raw stream byte before key decryption [src/OldRod.Core/Disassembly/InstructionDecoder.cs:91-94]().

### Reading Opcodes and Operands
Instructions consist of a 2-byte opcode identifier followed by optional operands (registers, 32-bit immediate dwords, or 64-bit immediate qwords) [src/OldRod.Core/Disassembly/InstructionDecoder.cs:58-85](), [src/OldRod.Core/Disassembly/InstructionDecoder.cs:163-186](). The decoder maps raw stream values to `ILOpCode` definitions retrieved from `VMConstants` [src/OldRod.Core/Disassembly/InstructionDecoder.cs:116-129]().

```mermaid
graph TD
    A["BinaryStreamReader"] -->|"ReadByte()"| B["InstructionDecoder"]
    B -->|"Apply SMCTrampolineKey"| C["XOR with CurrentKey"]
    C -->|"Slide CurrentKey (KeyScalar)"| D["Lookup ILOpCode"]
    D -->|"Read Operand (Register/Dword/Qword)"| E["ILInstruction"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Instruction Decoding Data Flow bridging stream reading to `InstructionDecoder` and `ILInstruction` generation.*

Sources:
- `src/OldRod.Core/Disassembly/InstructionDecoder.cs` [src/OldRod.Core/Disassembly/InstructionDecoder.cs:23-188]()

---

## Virtual Machine Function Representation (`VMFunction`)
Discovered subroutines are modeled using the `VMFunction` class [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:25-91](). Each instance holds metadata and control flow structures necessary for analysis:

- `EntrypointAddress`: The stream offset where execution of the function begins [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:33-36]().
- `EntryKey`: The initial decryption key required to decode the function's first instruction [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:38-41]().
- `ExitKey`: The resolved exit key used when returning from or exiting the virtualised method [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:43-47]().
- `Instructions`: A dictionary mapping stream offsets to decoded `ILInstruction` nodes [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:55-58]().
- `BlockHeaders`: A set of instruction offsets identified as basic block boundaries [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:60-63]().
- `UnresolvedOffsets`: Offsets where control flow or state propagation could not be immediately resolved [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:65-68]().
- `SMCTrampolineKey` and `SMCTrampolineOffsetRange`: Track self-modifying code trampoline parameters [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:75-85]().

Sources:
- `src/OldRod.Core/Disassembly/Inference/VMFunction.cs` [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:25-91]()

---

## Agenda-Driven Abstract Interpretation (`InferenceDisassembler`)
The `InferenceDisassembler` coordinates the discovery and disassembly of all virtualised functions [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-188](). It employs an agenda-driven abstract interpretation loop via `InstructionProcessor` to trace execution states across branching instructions and dynamically discover referenced subroutines.

### Disassembly Iteration Loop
The main entry point `DisassembleFunctions()` executes an iterative refinement loop [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:116-138]():
1. Initializes root export functions with their respective entry addresses and entry keys [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:167-179]().
2. Iterates over all known functions (`DisassembleFunctionsImpl`), decoding instructions and simulating execution paths [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:140-158]().
3. If unknown exit keys are encountered and `ResolveUnknownExitKeys` is enabled, it attempts brute-force exit key resolution (`TryResolveExitKeys`) to unlock further disassembly paths [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:123-127]().
4. Catches `DisassemblyException` errors and salvages partial control flow graphs if `SalvageCfgOnError` is configured [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:131-135]().

```mermaid
graph TD
    A["InferenceDisassembler"] -->|"DisassembleFunctions()"| B["DisassembleFunctionsImpl"]
    B -->|"ContinueDisassemblyForFunction"| C["InstructionDecoder"]
    C -->|"ReadNextInstruction"| D["InstructionProcessor"]
    D -->|"Abstract Interpretation"| E["ProgramState & CFG"]
    E -->|"New Function / Unresolved Exit Key"| F["ExitKeyResolver / FunctionFactory"]
    F -->|Feedback| B

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Component interaction mapping between `InferenceDisassembler`, `InstructionDecoder`, `InstructionProcessor`, and resolution services.*

Sources:
- `src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs` [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-188]()

---

## Exit Keys and SMC Trampolines
- **Exit Keys**: KoiVM functions often rely on specific export or exit keys to decrypt return paths or handle cross-function calls. When an exit key is missing, `InferenceDisassembler` collaborates with an `IExitKeyResolver` (such as `SimpleExitKeyBruteForce`) to determine the key dynamically [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:40]().
- **SMC Trampolines**: Self-Modifying Code trampolines mutate portions of the bytecode stream at runtime. The `ISMCTrampolineDetector` detects these regions, allowing `InstructionDecoder` to apply secondary XOR decryption keys (`SMCTrampolineKey`) over specified `SMCTrampolineOffsetRange` bounds [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:88-92](), [src/OldRod.Core/Disassembly/Inference/VMFunction.cs:75-85]().

Sources:
- `src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs` [src/OldRod.Core/Disassembly/Inference/InferenceDisassembler.cs:27-92]()
- `src/OldRod.Core/Disassembly/InstructionDecoder.cs` [src/OldRod.Core/Disassembly/InstructionDecoder.cs:52-72]()
- `src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs` [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:35-43]()

---

## Pipeline Integration (`VMCodeRecoveryStage`)
The pipeline stage `VMCodeRecoveryStage` instantiates and configures the `InferenceDisassembler` during devirtualisation [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:33-43](). It registers virtualised method entry points, listens to `FunctionInferred` events to capture newly discovered internal functions, and triggers DOT graph or IL text dumps [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:46-94]().

Sources:
- `src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs` [src/OldRod.Pipeline/Stages/VMCodeRecovery/VMCodeRecoveryStage.cs:27-95]()

---

# Page: Data Flow and Program State

# Data Flow and Program State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs](src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/Block.cs](src/OldRod.Core/CodeGen/Blocks/Block.cs)
- [src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs](src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs](src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs)
- [src/OldRod.Core/CodeGen/EHComparer.cs](src/OldRod.Core/CodeGen/EHComparer.cs)
- [src/OldRod.Core/Disassembly/Annotations/Annotation.cs](src/OldRod.Core/Disassembly/Annotations/Annotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/CastAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/CastAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/JumpAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/JumpAnnotation.cs)
- [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs](src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs)
- [src/OldRod.Core/Disassembly/DataFlow/StackState.cs](src/OldRod.Core/Disassembly/DataFlow/StackState.cs)
- [src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs](src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs)
- [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs](src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs)

</details>



## Purpose and Scope
This page details the data flow mechanisms, state management representations, and state merging logic utilized by OldRod's inference disassembler. Specifically, it covers `SymbolicValue`, `StackState`, `RegisterState`, `ProgramState`, `EHFrame`, and how abstract interpreter states are tracked and merged across control flow graph junctions during KoiVM method analysis.

---

## ProgramState and Component States

The `ProgramState` class encapsulates the execution context of the virtual machine at any specific instruction offset during abstract interpretation. It tracks the contents of the operand stack, CPU registers, flags, and exception handling scopes.

```
+-------------------------------------------------------+
|                    ProgramState                       |
+-------------------------------------------------------+
| + Stack: StackState                                   |
| + Registers: RegisterState                            |
| + Flags: VMSlot                                       |
| + EHFrame: EHFrame                                    |
+-------------------------------------------------------+
                           |
       +-------------------+-------------------+
       |                   |                   |
       v                   v                   v
+--------------+    +--------------+    +--------------+
|  StackState  |    |RegisterState |    |   EHFrame    |
+--------------+    +--------------+    +--------------+
| _slots: List |    | _registers:[]|    | TryStart     |
|   (Symbolic) |    | (Symbolic)   |    | HandlerAddr  |
+--------------+    +--------------+    +--------------+
```

Sources:
- `src/OldRod.Core/Disassembly/DataFlow/StackState.cs:23-76` [src/OldRod.Core/Disassembly/DataFlow/StackState.cs]()
- `src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:22-61` [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs]()

---

## SymbolicValue and Data Dependencies

`SymbolicValue` represents a value residing on the virtual stack or in a register whose concrete content might be unknown during static analysis, but whose provenance is tracked via a set of generating instructions (`DataSources`).

```
+-------------------------------------------------------+
|                    SymbolicValue                      |
+-------------------------------------------------------+
| + DataSources: ISet<ILInstruction>                    |
| + Type: VMType                                        |
+-------------------------------------------------------+
| + IsUnknown(): bool                                   |
| + MergeWith(SymbolicValue): bool                      |
| + Copy(): SymbolicValue                               |
| + InferStackValue(): VMSlot                           |
+-------------------------------------------------------+
```

- **`DataSources`**: A collection of `ILInstruction` instances (`[src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:41-44]()`) that can produce this value. When multiple control flow paths converge, the data sources are merged using `Set.UnionWith` (`[src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:54-63]()`).
- **`InferStackValue()`**: Employs an `InstructionEmulator` to re-execute dependent instructions (`[src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:79-86]()`) and resolve concrete `VMSlot` metadata (such as immediate constants, string offsets, or metadata tokens used by `VCallProcessor` in `[src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:50-53]`).

Sources:
- `src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:24-88` [src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs]()
- `src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:43-121` [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs]()

---

## State Merging Logic

When control flow paths converge (e.g., at the destination of a conditional branch join), OldRod merges incoming `ProgramState` instances. State merging is crucial for propagating abstract data flows without infinite loops in the interpreter.

```
+-----------------------------------------------------------------+
|                    ProgramState.MergeWith(...)                  |
+-----------------------------------------------------------------+
                                |
         +----------------------+----------------------+
         |                                             |
         v                                             v
+-----------------------------+               +-----------------------------+
|    StackState.MergeWith()   |               |   RegisterState.MergeWith() |
+-----------------------------+               +-----------------------------+
| Verifies equal stack counts |               | Iterates all CPU registers  |
| Calls SymbolicValue.Merge() |               | Calls SymbolicValue.Merge() |
+-----------------------------+               +-----------------------------+
```

### Stack and Register Merging Behavior
- **`StackState.MergeWith()`**: Ensures that both stack states have identical slot counts (`[src/OldRod.Core/Disassembly/DataFlow/StackState.cs:51-60]()`). It then performs element-wise merging via `SymbolicValue.MergeWith()`.
- **`SymbolicValue.MergeWith()`**: Combines the `DataSources` sets of two symbolic values (`[src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:54-63]()`). If the combined set changes in size, the merge operation returns `true`, indicating that downstream instructions must be re-queued for abstract interpretation.

Sources:
- `src/OldRod.Core/Disassembly/DataFlow/StackState.cs:51-60` [src/OldRod.Core/Disassembly/DataFlow/StackState.cs]()
- `src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs:54-63` [src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs]()

---

## Exception Handling Frames (`EHFrame`)

Exception handling blocks in KoiVM are modeled via `EHFrame`. An `EHFrame` structure captures the boundaries and metadata for try, catch, filter, and finally regions.

```
+-------------------------------------------------------+
|                        EHFrame                        |
+-------------------------------------------------------+
| + TryStart: ulong                                     |
| + Type: EHType                                        |
| + CatchType: ITypeDefOrRef                            |
| + FilterAddress: ulong                                |
| + HandlerAddress: ulong                               |
+-------------------------------------------------------+
```

- **Properties**:
  - `TryStart`: Bytecode offset where the protected try block begins (`[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:26-30]()`).
  - `Type`: Specifies whether the block is a catch, fault, finally, or filter (`[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:32-36]()`).
  - `CatchType`: Resolved `ITypeDefOrRef` for catch blocks (`[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:38-42]()`).
  - `FilterAddress` & `HandlerAddress`: Entry offsets for filter expressions and exception handlers (`[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:44-54]()`).
- **Nesting and Ordering**: Exception handlers are sorted and matched using comparers like `EHComparer` to properly nest `try`/`handler` block scopes during code generation (`[src/OldRod.Core/CodeGen/EHComparer.cs:6-28]()`).

Sources:
- `src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:22-61` [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs]()
- `src/OldRod.Core/CodeGen/EHComparer.cs:6-28` [src/OldRod.Core/CodeGen/EHComparer.cs]()

---

# Page: Instruction Processing and Control Flow Graphs

# Instruction Processing and Control Flow Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraph.cs](src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraph.cs)
- [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs](src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs)
- [src/OldRod.Core/Disassembly/ControlFlow/ILBasicBlock.cs](src/OldRod.Core/Disassembly/ControlFlow/ILBasicBlock.cs)
- [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs](src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs)

</details>



This page documents the instruction processing mechanisms and control flow graph (CFG) reconstruction pipeline in OldRod. Specifically, it details how the abstract interpreter processes individual virtual machine (VM) instructions via `InstructionProcessor` [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:30-570] and how basic blocks, exception handling (EH) clusters, and abnormal edges are materialized into a structural graph representation via `ControlFlowGraphBuilder` [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:31-423].

---

## 1. Instruction Processor and State Transitions

The `InstructionProcessor` class is responsible for advancing the abstract program state (`ProgramState`) given a current instruction, a `VMFunction`, and an incoming execution key (`nextKey`) [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:50-117]. 

### State Transition Mechanics
When `GetNextStates` is invoked, a copy of the incoming `ProgramState` is updated: the instruction pointer (`IP`) advances by the instruction size, and the decryption key is updated [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:57-59]. If the instruction affects flags (`instruction.OpCode.AffectsFlags`), the `FL` register is updated with a new `SymbolicValue` representing the flag state [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:61-62].

Depending on the opcode category (`ILCode`), control flow and stack transformations branch into specialized handlers:
*   **`ILCode.CALL`**: Pops the target address from the stack, resolves the callee function via `InferenceDisassembler`, and checks if the callee's exit key is known [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:66-68, 119-161].
*   **`ILCode.RET`**: Handles return logic and registers the next instruction offset as a block header (`function.BlockHeaders.Add`) [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:69-72].
*   **`ILCode.VCALL`**: Delegates sub-instruction semantics (such as `BOX`, `ECALL`, `LDFLD`) to `VCallProcessor` [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:73-76].
*   **`ILCode.TRY` / `ILCode.LEAVE`**: Manages exception handling entry points and leave structures, registering block headers for the transition targets [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:77-86].
*   **`ILCode.SWT`**: Processes switch statements, adding all target offsets to the function's block headers [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:90-93].
*   **Default Arithmetic/Stack Opcodes**: Pops and pushes symbolic stack values, performs flow control resolution, and records inferred push/pop counts in the instruction's `Annotation` [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:94-113].

```mermaid
graph TD
    A["ProgramState"] --> B["InstructionProcessor.GetNextStates"]
    B --> C{OpCode Type}
    C -->|ILCode.CALL| D["ProcessCall"]
    C -->|ILCode.RET| E["ProcessRet"]
    C -->|ILCode.VCALL| F["VCallProcessor.GetNextStates"]
    C -->|ILCode.TRY| G["ProcessTry"]
    C -->|ILCode.SWT| H["ProcessSwt"]
    C -->|Default| I["Pop/Push Symbolic Values & Flow Control"]
```
*Sources: [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:50-117]*, [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:31-423]*

---

## 2. Jump Target Inference

Conditional and unconditional jumps require target inference during abstract interpretation to discover valid control flow branch destinations. Jump instructions inspect the stack and operands to evaluate branch targets dynamically.

*   **Stack-based Jumps**: For instructions that manipulate the instruction pointer via stack values (such as indirect jumps), the abstract stack is queried and symbolically evaluated (`InferStackValue()`) to extract target offsets.
*   **Block Header Registration**: Whenever a branch or jump target is resolved, the destination offset is added to `function.BlockHeaders` [src/OldRod.Core/Disassembly/Inference/InstructionProcessor.cs:71, 81, 92]. These headers serve as boundary markers during CFG construction.

---

## 3. Control Flow Graph Construction (`ControlFlowGraphBuilder`)

Once instruction disassembly and abstract interpretation complete for a function, `ControlFlowGraphBuilder.BuildGraph` constructs a graph representation utilizing the `Rivers` graph library [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:31-66].

### Construction Phases
1.  **Block Collection (`CollectBlocks`)**: Iterates through instructions sorted by offset. Whenever an instruction matches a `blockHeaders` entry or is the first instruction, a new `ILBasicBlock` node is instantiated and assigned to `currentNode.UserData` [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:106-128].
2.  **Node Connection (`ConnectNodes`)**: Inspects the last instruction of each basic block and determines its flow control type via `AddNormalEdges` [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:130-141].
3.  **Edge Routing (`AddNormalEdges`)**: Maps `ILFlowControl` attributes to graph edges:
    *   `ILFlowControl.Next`: Creates a fall-through edge to the sequential instruction offset [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:151-153].
    *   `ILFlowControl.Jump`: Creates edges pointing to resolved jump targets [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:154-156].
    *   `ILFlowControl.ConditionalJump`: Adds both jump target edges and fall-through edges [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:157-160].
    *   `ILFlowControl.VCall`: Evaluates the implied flow control of the underlying VCall annotation [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:164-167].

```mermaid
graph TD
    A["ControlFlowGraphBuilder.BuildGraph"] --> B["CollectBlocks"]
    B --> C["ConnectNodes"]
    C --> D["AddNormalEdges"]
    D --> E["CreateEHClusters"]
    E --> F["AddAbnormalEdges"]
```
*Sources: [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:46-66]*, [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:106-171]*

---

## 4. Exception Handling Clusters and Abnormal Edges

KoiVM exception handling constructs (such as `try`, `catch`, `finally`, and `filter` blocks) introduce non-linear control flow that standard fall-through and jump edges cannot capture.

*   **EH Clusters (`CreateEHClusters`)**: Groups basic blocks corresponding to exception handlers and guarded regions into structural clusters within the `ControlFlowGraph`. Nodes are annotated with metadata properties such as `ControlFlowGraph.TryBlockProperty`, `ControlFlowGraph.HandlerBlockProperty`, and `ControlFlowGraph.TopMostEHProperty` [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraph.cs:30-36].
*   **Abnormal Edges (`AddAbnormalEdges`)**: Inserts edges representing exceptional control flow transfers. These edges are tagged with condition labels such as `ControlFlowGraph.ExceptionConditionLabel` (`-1`) or `ControlFlowGraph.EndFinallyConditionLabel` (`-2`) to distinguish them from standard execution paths [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraph.cs:25-27].
*   **Salvage Mode**: If an exception occurs during cluster or abnormal edge creation, `SalvageOnError` allows the builder to log the warning and return the partial graph rather than failing the entire pipeline [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:40-64].

```mermaid
graph TD
    A["ControlFlowGraph"] --> B["CreateEHClusters"]
    A --> C["AddAbnormalEdges"]
    B --> D["TryBlockProperty"]
    B --> E["HandlerBlockProperty"]
    C --> F["ExceptionConditionLabel: -1"]
    C --> G["EndFinallyConditionLabel: -2"]
```
*Sources: [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraph.cs:22-36]*, [src/OldRod.Core/Disassembly/ControlFlow/ControlFlowGraphBuilder.cs:46-64]*

---

# Page: VCall Processing and Annotations

# VCall Processing and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/Annotations/BoxAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/BoxAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/ECallAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/ECallAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/IMemberProvider.cs](src/OldRod.Core/Disassembly/Annotations/IMemberProvider.cs)
- [src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/TypeAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/TypeAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/UnboxAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/UnboxAnnotation.cs)
- [src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs](src/OldRod.Core/Disassembly/DataFlow/SymbolicValue.cs)
- [src/OldRod.Core/Disassembly/Inference/FunctionReference.cs](src/OldRod.Core/Disassembly/Inference/FunctionReference.cs)
- [src/OldRod.Core/Disassembly/Inference/FunctionReferenceType.cs](src/OldRod.Core/Disassembly/Inference/FunctionReferenceType.cs)
- [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs](src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs)

</details>



## Purpose and Scope
This page details how Virtual Calls (VCALLs)—such as `BOX`, `ECALL`, `LDFLD`, `TOKEN`, and others—are resolved during abstract interpretation and the hierarchy of annotation classes attached to disassembled instructions. VCall processing bridges raw VM bytecode operations with .NET metadata entities via `VCallProcessor` [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:28-121] and specific annotation subclasses.

---

## VCall Resolution Mechanism

During instruction inference and control flow traversal, `VCallProcessor.GetNextStates` handles instructions whose execution involves a virtual call [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:43-121]. It pops the virtual call identifier from the stack, queries `VMConstants` or existing metadata annotations, and dispatches to specialized handling routines.

```mermaid
title "VCall Processing Data Flow"
graph TD
    A["ILInstruction"] -->|Has Annotation| B["VCallAnnotation"]
    A -->|Pop Symbolic Value| C["SymbolicValue"]
    C -->|InferStackValue| D["VMConstants.VMCalls Lookup"]
    B --> E["VCallProcessor.GetNextStates"]
    D --> E
    E -->|Switch vcall| F1["ProcessBox"]
    E -->|Switch vcall| F2["ProcessECall"]
    E -->|Switch vcall| F3["ProcessLdfld"]
    E -->|Switch vcall| F4["ProcessToken"]
    E -->|Switch vcall| F5["ProcessThrow"]
    F1 --> G["BoxAnnotation Added"]
    F2 --> H["ECallAnnotation Added"]
    F3 --> I["FieldAnnotation Added"]
    F4 --> J["TokenAnnotation Added"]
    F5 --> K["Return Empty States"]
```

Sources: `src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:43-121`

---

## Annotation Type Family

Annotations enrich low-level instructions with high-level context, mapping VM operations to .NET metadata members (types, methods, fields).

```mermaid
title "Annotation Class Hierarchy"
classDiagram
direction REVERSED
    class VCallAnnotation {
        +VMCalls VMCall
        +VMType ReturnType
    }
    class TypeAnnotation {
        +ITypeDefOrRef Type
        +bool RequiresSpecialAccess
    }
    class BoxAnnotation {
        +object Value
        +bool IsUnknownValue
    }
    class UnboxAnnotation {
        +bool IsUnboxPointer
    }
    class ECallAnnotation {
        +IMethodDescriptor Method
        +VMECallOpCode OpCode
        +bool IsConstrained
    }
    class FieldAnnotation {
        +IFieldDescriptor Field
        +bool IsAddress
    }
    class TokenAnnotation {
        +IMetadataMember Member
    }
    class IMemberProvider {
        <<interface>>
        +IMemberDescriptor Member
        +bool RequiresSpecialAccess
    }

    VCallAnnotation <|-- TypeAnnotation
    VCallAnnotation <|-- ECallAnnotation
    VCallAnnotation <|-- FieldAnnotation
    VCallAnnotation <|-- TokenAnnotation
    TypeAnnotation <|-- BoxAnnotation
    TypeAnnotation <|-- UnboxAnnotation
    TypeAnnotation --> IMemberProvider : implements
    ECallAnnotation --> IMemberProvider : implements
    FieldAnnotation --> IMemberProvider : implements
```

Sources: 
- `src/OldRod.Core/Disassembly/Annotations/ECallAnnotation.cs:23-74`
- `src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs:23-63`
- `src/OldRod.Core/Disassembly/Annotations/BoxAnnotation.cs:22-42`
- `src/OldRod.Core/Disassembly/Annotations/TypeAnnotation.cs:22-44`
- `src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs:22-34`
- `src/OldRod.Core/Disassembly/Annotations/UnboxAnnotation.cs:22-39`
- `src/OldRod.Core/Disassembly/Annotations/IMemberProvider.cs:5-16`

---

## Key VCall Processors & Handlers

### 1. Boxing and Unboxing (`BOX` / `UNBOX`)
`ProcessBox` pops the type reference and the target value from the abstract stack [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:123-165]. It resolves the type using `KoiStream.ResolveReference` and produces a `BoxAnnotation` [src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:135-164]. Similarly, `ProcessUnbox` parses type tokens to build an `UnboxAnnotation`.

### 2. External Calls (`ECALL`)
`ProcessECall` resolves method tokens from the metadata stream, generating an `ECallAnnotation` containing method descriptors and invocation sub-opcodes (`VMECallOpCode`), supporting constrained calls and special access flags [src/OldRod.Core/Disassembly/Annotations/ECallAnnotation.cs:25-66].

### 3. Fields (`LDFLD` / `STFLD`)
`ProcessLdfld` and `ProcessStfld` decode field tokens to construct a `FieldAnnotation` [src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs:23-30], tracking whether the operation accesses a field address (`IsAddress`) [src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs:53-57].

### 4. Metadata Tokens (`TOKEN`)
`ProcessToken` associates raw token operands with general `IMetadataMember` elements via `TokenAnnotation` [src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs:22-34], returning a pointer type `VMType.Pointer` [src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs:25].

Sources:
- `src/OldRod.Core/Disassembly/Inference/VCallProcessor.cs:28-121`
- `src/OldRod.Core/Disassembly/Annotations/BoxAnnotation.cs:22-42`
- `src/OldRod.Core/Disassembly/Annotations/ECallAnnotation.cs:23-74`
- `src/OldRod.Core/Disassembly/Annotations/FieldAnnotation.cs:23-63`
- `src/OldRod.Core/Disassembly/Annotations/TokenAnnotation.cs:22-34`
- `src/OldRod.Core/Disassembly/Annotations/UnboxAnnotation.cs:22-39`

---

# Page: Stack Frame Layout Detection

# Stack Frame Layout Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Memory/DefaultFrameLayout.cs](src/OldRod.Core/Memory/DefaultFrameLayout.cs)
- [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs](src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs)
- [src/OldRod.Core/Memory/FrameField.cs](src/OldRod.Core/Memory/FrameField.cs)
- [src/OldRod.Core/Memory/FrameFieldKind.cs](src/OldRod.Core/Memory/FrameFieldKind.cs)
- [src/OldRod.Core/Memory/FrameLayoutDetectionException.cs](src/OldRod.Core/Memory/FrameLayoutDetectionException.cs)
- [src/OldRod.Core/Memory/IFrameLayout.cs](src/OldRod.Core/Memory/IFrameLayout.cs)
- [src/OldRod.Core/Memory/IFrameLayoutDetector.cs](src/OldRod.Core/Memory/IFrameLayoutDetector.cs)

</details>



## Purpose and Scope

This page documents the stack frame layout detection subsystem in OldRod (`OldRod.Core.Memory`), which is responsible for recovering method signatures, parameter lists, local variables, return types, and instance (`hasThis`) flags from virtual machine frames. This recovery process bridges the gap between KoiVM's stack-based execution model and standard .NET method definitions during devirtualisation.

Sources:
- `src/OldRod.Core/Memory/IFrameLayoutDetector.cs:1-29`
- `src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:1-64`

---

## Frame Detection Interfaces and Detectors

The subsystem defines an abstraction contract via `IFrameLayoutDetector` [src/OldRod.Core/Memory/IFrameLayoutDetector.cs:23-28]() and `IFrameLayout` [src/OldRod.Core/Memory/IFrameLayout.cs:22-50](), with concrete implementations provided by `DefaultFrameLayoutDetector` [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:29-64]() and `DefaultFrameLayout` [src/OldRod.Core/Memory/DefaultFrameLayout.cs:23-113]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    IFD["IFrameLayoutDetector"] -->|"implemented by"| DFSD["DefaultFrameLayoutDetector"]
    IFL["IFrameLayout"] -->|"implemented by"| DFS["DefaultFrameLayout"]
    DFSD -->|"returns"| DFS
    DFS -->|"contains"| FF["FrameField"]
    FF -->|"classified by"| FFK["FrameFieldKind"]
```
*Figure 1: Frame Layout Detection Class Relationships*

Sources:
- `src/OldRod.Core/Memory/IFrameLayoutDetector.cs:23-28`
- `src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:29-35`
- `src/OldRod.Core/Memory/IFrameLayout.cs:22-50`
- `src/OldRod.Core/Memory/DefaultFrameLayout.cs:23-64`
- `src/OldRod.Core/Memory/FrameField.cs:22-51`
- `src/OldRod.Core/Memory/FrameFieldKind.cs:18-24`

---

## Vanilla KoiVM Stack Frame Layout

KoiVM organises method execution frames relative to the Base Pointer (`BP`). `DefaultFrameLayout` [src/OldRod.Core/Memory/DefaultFrameLayout.cs:25-44]() maps stack offsets relative to `BP` into structured `FrameField` elements [src/OldRod.Core/Memory/FrameField.cs:22-51]().

| Offset | Value | `FrameFieldKind` |
| :--- | :--- | :--- |
| `BP - n` to `BP - 2` | Argument 0 to `n-1` | `FrameFieldKind.Parameter` [src/OldRod.Core/Memory/FrameFieldKind.cs:20-20]() |
| `BP - 1` | Return Address | `FrameFieldKind.ReturnAddress` [src/OldRod.Core/Memory/FrameFieldKind.cs:21-21]() |
| `BP` | Caller's Base Pointer | `FrameFieldKind.CallersBasePointer` [src/OldRod.Core/Memory/FrameFieldKind.cs:22-22]() |
| `BP + 1` to `BP + m` | Local 0 to `m-1` | `FrameFieldKind.LocalVariable` [src/OldRod.Core/Memory/FrameFieldKind.cs:23-23]() |

The `Resolve(int offset)` method in `DefaultFrameLayout` [src/OldRod.Core/Memory/DefaultFrameLayout.cs:88-111]() translates raw stack offsets into typed `FrameField` structs [src/OldRod.Core/Memory/FrameField.cs:22-51]().

Sources:
- `src/OldRod.Core/Memory/DefaultFrameLayout.cs:23-113`
- `src/OldRod.Core/Memory/FrameField.cs:22-51`
- `src/OldRod.Core/Memory/FrameFieldKind.cs:18-24`

---

## Reference Analysis Strategies

`DefaultFrameLayoutDetector.DetectFrameLayout` [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:33-64]() inspects the references associated with a `VMFunction` [src/OldRod.Core/Disassembly/Inference/VMFunction.cs]() to deduce frame parameters. It prioritises references by type, handling `FunctionReferenceType.Call` and `FunctionReferenceType.Ldftn` [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:46-54]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    DFD["DefaultFrameLayoutDetector.DetectFrameLayout"] --> FRef["VMFunction.References"]
    FRef --> CheckRef{"ReferenceType"}
    CheckRef -->|"FunctionReferenceType.Ldftn"| Ldftn["InferLayoutFromLdftnReference"]
    CheckRef -->|"FunctionReferenceType.Call"| Call["InferLayoutFromCallReference"]
    Ldftn --> RetLayout["DefaultFrameLayout"]
    Call --> RetLayout
```
*Figure 2: Layout Inference Dispatch Flow*

### `Ldftn` Reference Inference

When a function is referenced via `Ldftn`, `InferLayoutFromLdftnReference` [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:66-107]() parses the `LdftnAnnotation` [src/OldRod.Core/Disassembly/Annotations/LdftnAnnotation.cs](). If intra-linked, parameter tokens and return token types are resolved via the module member lookup. Otherwise, the physical method signature is utilized directly.

### `Call` Reference Inference

When only `Call` references are available, `InferLayoutFromCallReference` [src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:109-158]() inspects the post-call instruction sequence. Vanilla KoiVM uses a caller-cleanup convention where argument counts and return registers (`VMRegisters.R0`) are verified by scanning subsequent stack cleanup instructions (`PUSHR_*`, `POP`, `ADD_DWORD`).

Sources:
- `src/OldRod.Core/Memory/DefaultFrameLayoutDetector.cs:33-158`
- `src/OldRod.Core/Memory/DefaultFrameLayout.cs:50-64`
- `src/OldRod.Core/Memory/FrameLayoutDetectionException.cs:5-16`

---

# Page: IL Abstract Syntax Tree

# IL Abstract Syntax Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/IL/ILAstBuilder.cs](src/OldRod.Core/Ast/IL/ILAstBuilder.cs)
- [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs](src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs)

</details>



The IL Abstract Syntax Tree (IL AST) layer serves as an intermediate representation between the low-level virtual machine Control Flow Graph (`ControlFlowGraph`) and the CIL recompilation stage. It abstracts away raw stack manipulations and VM register assignments into structured expressions, variables, basic blocks, and compilation units. 

For a complete breakdown of the child components, refer to the following sub-topics:
- [IL AST Node Model](#6.1)
- [IL AST Builder](#6.2)
- [Pattern Matching Framework](#6.3)
- [IL AST Transforms](#6.4)

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66]()`, `[src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-78]()`

---

## 6.1. IL AST Node Model

The IL AST node model defines the hierarchical tree structures that represent method bodies after disassembly. At the root of this structure is `ILCompilationUnit`, which encapsulates control flow graphs, block collections, parameter definitions, and local variable scopes. Nodes encompass structured statements, expressions, variable references (`ILVariable`), parameters, phi nodes for SSA form, and explicit VM flags tracking (`FL` register variables).

Traversal and mutation of these structures are facilitated by visitor patterns, allowing analysis passes to inspect or rewrite nodes without coupling traversal logic to node definitions. For detailed information on node classes, hierarchies, and visitor interfaces, see [IL AST Node Model](#6.1).

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:68-104]()`

---

## 6.2. IL AST Builder

The `ILAstBuilder` class is responsible for ingesting a `ControlFlowGraph` along with `IFrameLayout` and `VMConstants` data, translating low-level stack-based instructions into an initial structured AST, and triggering the compilation unit's optimization passes (`BuildAst`) [src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66](). 

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["ControlFlowGraph Input"] -->|BuildBasicAst| B["ILCompilationUnit"]
        B -->|DetermineVariables| C["IntroduceRegisterAndResultVariables"]
        C -->|BuildAstBlocks| D["Structured AST Blocks"]
        D -->|ApplyTransformations| E["Optimised ILAST"]
    end
```
*Figure 1: `ILAstBuilder` transformation flow from control flow graphs to optimised IL AST.*

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66]()`

---

## 6.3. Pattern Matching Framework

To facilitate automated code refactoring and translation, OldRod implements a dedicated pattern matching framework built around the `ILAstPattern` hierarchy. This system allows transforms to query and match specific substructures—such as instruction sequences, complex expressions, variable usage patterns, and conditional branches—returning a `MatchResult` object. 

Pattern matching avoids brittle manual AST traversal code by declaratively defining shape requirements for rewrites. For details on pattern types and matching semantics, see [Pattern Matching Framework](#6.3).

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:62-64]()`

---

## 6.4. IL AST Transforms

Once the basic AST is constructed, it undergoes an extensive pipeline of clean-up and optimization transforms managed by classes like `TransformLoop` [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-78](). These passes clean up SSA artifacts, eliminate redundant phi nodes, inline local variables, normalise stack frame references, simplify boolean logic and flag operations, and minimise push sequences.

```mermaid
graph TD
    subgraph "Transform Pipeline Execution"
        F["TransformLoop"] -->|Iterate| G["IChangeAwareILAstTransform"]
        G -->|ApplyTransformation| H["SSARemovalAndPhiElimination"]
        H -->|NextPass| I["VariableInliningAndSimplification"]
    end
```
*Figure 2: Execution model of iterative passes inside `TransformLoop`.*

For details on individual transformation passes, visitor implementations, and simplification rules, see [IL AST Transforms](#6.4).

Sources: `[src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-92]()`

---

# Page: IL AST Node Model

# IL AST Node Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/AstNodeCollection.cs](src/OldRod.Core/Ast/AstNodeCollection.cs)
- [src/OldRod.Core/Ast/Cil/CilStatement.cs](src/OldRod.Core/Ast/Cil/CilStatement.cs)
- [src/OldRod.Core/Ast/IL/IILArgumentsProvider.cs](src/OldRod.Core/Ast/IL/IILArgumentsProvider.cs)
- [src/OldRod.Core/Ast/IL/IILAstVisitor.cs](src/OldRod.Core/Ast/IL/IILAstVisitor.cs)
- [src/OldRod.Core/Ast/IL/ILAssignmentStatement.cs](src/OldRod.Core/Ast/IL/ILAssignmentStatement.cs)
- [src/OldRod.Core/Ast/IL/ILAstBlock.cs](src/OldRod.Core/Ast/IL/ILAstBlock.cs)
- [src/OldRod.Core/Ast/IL/ILAstNode.cs](src/OldRod.Core/Ast/IL/ILAstNode.cs)
- [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs](src/OldRod.Core/Ast/IL/ILCompilationUnit.cs)
- [src/OldRod.Core/Ast/IL/ILExpression.cs](src/OldRod.Core/Ast/IL/ILExpression.cs)
- [src/OldRod.Core/Ast/IL/ILExpressionStatement.cs](src/OldRod.Core/Ast/IL/ILExpressionStatement.cs)
- [src/OldRod.Core/Ast/IL/ILFlagsVariable.cs](src/OldRod.Core/Ast/IL/ILFlagsVariable.cs)
- [src/OldRod.Core/Ast/IL/ILInstructionExpression.cs](src/OldRod.Core/Ast/IL/ILInstructionExpression.cs)
- [src/OldRod.Core/Ast/IL/ILParameter.cs](src/OldRod.Core/Ast/IL/ILParameter.cs)
- [src/OldRod.Core/Ast/IL/ILPhiExpression.cs](src/OldRod.Core/Ast/IL/ILPhiExpression.cs)
- [src/OldRod.Core/Ast/IL/ILStatement.cs](src/OldRod.Core/Ast/IL/ILStatement.cs)
- [src/OldRod.Core/Ast/IL/ILVariable.cs](src/OldRod.Core/Ast/IL/ILVariable.cs)
- [src/OldRod.Core/Ast/IL/ILVariableExpression.cs](src/OldRod.Core/Ast/IL/ILVariableExpression.cs)
- [src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs](src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs)
- [src/OldRod.Core/Ast/IL/VariableUsageCollector.cs](src/OldRod.Core/Ast/IL/VariableUsageCollector.cs)

</details>



## Purpose and Scope
This page documents the Intermediate Language Abstract Syntax Tree (IL AST) node model used in OldRod (`OldRod.Core.Ast.IL`). The IL AST bridges the gap between low-level control flow graphs (`ControlFlowGraph`) of disassembled virtual machine instructions and high-level CIL generation. It provides a structured representation encompassing compilation units, basic blocks, statements, expressions, local variables, parameters, SSA phi nodes, and virtual machine flags tracking.

Sources:
- `src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:28-155` [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:28-155]()

---

## 1. Compilation Unit and Control Flow Integration

The root of the IL AST model is `ILCompilationUnit`, which manages the overall structure of a method being devirtualised. It binds the Rivers control flow graph (`ControlFlowGraph`), dominator tree information (`DominatorInfo`), method parameters (`ILParameter`), and a symbol table of local and synthetic variables (`ILVariable`).

```mermaid
graph TD
    subGraph "Compilation Unit & CFG"
        ICU["ILCompilationUnit"] --> CFG["ControlFlowGraph"]
        ICU --> DT["DominatorTree (Graph)"]
        ICU --> FL["FrameLayout (IFrameLayout)"]
        ICU --> PAR["Parameters (IList<ILParameter>)"]
        ICU --> VAR["Variables (IDictionary<string, ILVariable>)"]
        CFG --> NOD["Nodes (Node)"]
        NOD --> BLK["ILAstBlock (AstBlockProperty)"]
    end
```
*Figure 1: ILCompilationUnit structure and its relation to control flow graphs.*

Sources:
- `src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:28-155` [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:28-155]()

---

## 2. AST Node Hierarchy: Blocks, Statements, and Expressions

The AST tree nodes derive from a common base class (`ILAstNode`) and are categorised into structural blocks, statements, and expressions.

### Blocks and Statements
- **`ILAstBlock`**: Represents a basic block within the AST, wrapping a Rivers `Node` via `CfgNode` and containing a collection of statements (`Statements`) [src/OldRod.Core/Ast/IL/ILAstBlock.cs:24-43]().
- **`ILAssignmentStatement`**: Represents an assignment to an `ILVariable` from an `ILExpression` (`Variable = Value`) [src/OldRod.Core/Ast/IL/ILAssignmentStatement.cs:22-57]().
- **`ILExpressionStatement`**: Wraps an `ILExpression` when it is evaluated purely for side effects [src/OldRod.Core/Ast/IL/ILExpressionStatement.cs:23-45]().

### Expressions
- **`ILExpression`**: Abstract base for all expressions, tracking `ExpressionType` (`VMType`), side effects (`HasPotentialSideEffects`), and optional flag data source linkage (`FlagsVariable`) [src/OldRod.Core/Ast/IL/ILExpression.cs:21-53]().
- **`ILInstructionExpression`**: Represents a translated virtual machine instruction or pseudo-instruction containing arguments and annotations [src/OldRod.Core/Ast/IL/ILInstructionExpression.cs:24-87]().
- **`ILVariableExpression`**: Represents a read access to an `ILVariable` or reference (`IsReference`) [src/OldRod.Core/Ast/IL/ILVariableExpression.cs:23-52]().
- **`ILPhiExpression`**: Represents an SSA phi node ($\phi$) merging multiple variable expressions at control flow join points [src/OldRod.Core/Ast/IL/ILPhiExpression.cs:23-45]().
- **`ILVCallExpression`**: Represents low-level virtual machine VCall operations.

```mermaid
graph TD
    subGraph "Expression Node Hierarchy"
        ILE["ILExpression"] --> ILIE["ILInstructionExpression"]
        ILE --> ILVE["ILVariableExpression"]
        ILE --> ILPE["ILPhiExpression"]
        ILE --> ILVCE["ILVCallExpression"]
        ILE --> ILEE["ILExceptionExpression"]
    end
```
*Figure 2: Expression type hierarchy inheriting from ILExpression.*

Sources:
- `src/OldRod.Core/Ast/IL/ILAstBlock.cs:24-69` [src/OldRod.Core/Ast/IL/ILAstBlock.cs:24-69]()
- `src/OldRod.Core/Ast/IL/ILAssignmentStatement.cs:22-87` [src/OldRod.Core/Ast/IL/ILAssignmentStatement.cs:22-87]()
- `src/OldRod.Core/Ast/IL/ILExpressionStatement.cs:23-74` [src/OldRod.Core/Ast/IL/ILExpressionStatement.cs:23-74]()
- `src/OldRod.Core/Ast/IL/ILExpression.cs:21-53` [src/OldRod.Core/Ast/IL/ILExpression.cs:21-53]()
- `src/OldRod.Core/Ast/IL/ILInstructionExpression.cs:24-122` [src/OldRod.Core/Ast/IL/ILInstructionExpression.cs:24-122]()
- `src/OldRod.Core/Ast/IL/ILVariableExpression.cs:23-78` [src/OldRod.Core/Ast/IL/ILVariableExpression.cs:23-78]()
- `src/OldRod.Core/Ast/IL/ILPhiExpression.cs:23-76` [src/OldRod.Core/Ast/IL/ILPhiExpression.cs:23-76]()

---

## 3. Variables, Parameters, and Special Flag Variables

Variables in the IL AST are tracked by instances of `ILVariable`, which maintain bidirectional references to assignments (`AssignedBy`) and usages (`UsedBy`) [src/OldRod.Core/Ast/IL/ILVariable.cs:22-60]().

- **`ILParameter`**: Derived variables representing method parameters (`arg_0`, `arg_1`, etc.) initialized in `ILCompilationUnit` [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:39-45]().
- **`ILFlagsVariable`**: Special variables prefixed with `FL_` that model KoiVM CPU flags (e.g., zero, overflow, carry). They track specific data offsets (`DataSources`) and implicit instruction expressions modifying or reading the flags (`ImplicitAssignments`) [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:74-86](), [src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-68]().

Sources:
- `src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:39-86` [src/OldRod.Core/Ast/IL/ILCompilationUnit.cs:39-86]()
- `src/OldRod.Core/Ast/IL/ILVariable.cs:22-60` [src/OldRod.Core/Ast/IL/ILVariable.cs:22-60]()
- `src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-68` [src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-68]()

---

## 4. Visitor Pattern Infrastructure

To traverse and transform the IL AST, OldRod implements the Visitor pattern via `IILAstVisitor` and `IILAstVisitor<TResult>` [src/OldRod.Core/Ast/IL/IILAstVisitor.cs:19-43]().

Key visitor implementations include:
- **`VariableUsageCollector`**: Traverses the AST nodes to aggregate all variable expressions (`ILVariableExpression`) used across blocks [src/OldRod.Core/Ast/IL/VariableUsageCollector.cs:22-88]().
- **`FlagDataSourceMarker`**: Identifies instruction expressions corresponding to flag data source offsets and links them to the appropriate `ILFlagsVariable` [src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-87]().

Sources:
- `src/OldRod.Core/Ast/IL/IILAstVisitor.cs:19-43` [src/OldRod.Core/Ast/IL/IILAstVisitor.cs:19-43]()
- `src/OldRod.Core/Ast/IL/VariableUsageCollector.cs:22-88` [src/OldRod.Core/Ast/IL/VariableUsageCollector.cs:22-88]()
- `src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-87` [src/OldRod.Core/Ast/IL/Transform/FlagDataSourceMarker.cs:22-87]()

---

# Page: IL AST Builder

# IL AST Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/IL/ILAstBuilder.cs](src/OldRod.Core/Ast/IL/ILAstBuilder.cs)
- [src/OldRod.Core/Ast/IL/ILAstBuilderException.cs](src/OldRod.Core/Ast/IL/ILAstBuilderException.cs)
- [src/OldRod.Core/Ast/IL/Transform/ILTransformEventArgs.cs](src/OldRod.Core/Ast/IL/Transform/ILTransformEventArgs.cs)
- [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs](src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs)
- [src/OldRod.Core/Recompiler/RecompilerException.cs](src/OldRod.Core/Recompiler/RecompilerException.cs)

</details>



This section details the purpose and implementation of the Abstract Syntax Tree (AST) builder stage within OldRod (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs`). The `ILAstBuilder` component is responsible for transforming low-level Control Flow Graphs (CFGs) composed of `ILInstruction` nodes into a structured, high-level `ILCompilationUnit` AST. It handles variable scoping, register and result variable introduction, flag dependency analysis, iteration-based transform execution, and specialized error handling.

---

## AST Construction Pipeline

The core entry point for constructing the intermediate representation is the `BuildAst` method, which orchestrates initial structural generation followed by iterative transformations (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:53-66`). 

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["Input Control Flow Graph"] -->|processed by| B["ILAstBuilder.BuildAst"]
        B -->|invokes| C["ILAstBuilder.BuildBasicAst"]
        C -->|allocates registers| D["ILAstBuilder.IntroduceRegisterVariables"]
        C -->|allocates results| E["ILAstBuilder.IntroduceResultVariables"]
        C -->|marks flag sources| F["FlagDataSourceMarker"]
        B -->|applies rules via| G["TransformLoop.ApplyTransformation"]
    end
```
*Sources: [src/OldRod.Core/Ast/IL/ILAstBuilder.cs:53-85](), [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:51-78]()*

### Basic AST Generation

When `BuildBasicAst` is invoked, it instantiates an `ILCompilationUnit` wrapping the input `ControlFlowGraph` and `IFrameLayout` (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:68-70`). The building process executes two primary variable introduction passes before annotating flag behaviors:

1. **Register Variable Introduction**: Iterates through all possible values of the `VMRegisters` enumeration up to `VMRegisters.Max`, creating dedicated AST variables for each register (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:93-104`). Special care is taken with the flags register (`VMRegisters.FL`), assigning it a `VMType.Byte`, while general-purpose registers default to `VMType.Object` (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:100-102`).
2. **Result Variable Introduction**: Scans all basic block instructions to deduce expression dependencies and map stack slots to named variables (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:106-167`). For `CALL` instructions, it inspects the associated `CallAnnotation` to deduce parameter counts and resolve stack arguments (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:120-141`).
3. **Flag Data Source Marking**: Instantiates a `FlagDataSourceMarker` visitor and passes it through the compilation unit to identify and tag expressions that affect processor flags (`src/OldRod.Core/Ast/IL/ILAstBuilder.cs:80-83`).

*Sources: [src/OldRod.Core/Ast/IL/ILAstBuilder.cs:53-168]*

---

## Transform Loop and Orchestration

Once the basic AST is established, transformations are driven iteratively by the `TransformLoop` class (`src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-118`). This class implements `IChangeAwareILAstTransform` and manages lists of inner transformations.

```mermaid
graph TD
    subgraph "Transform Pipeline Execution"
        H["TransformLoop.ApplyTransformation"] -->|starts iteration| I["TransformLoop.PerformSingleIteration"]
        I -->|loops over transforms| J["IChangeAwareILAstTransform.ApplyTransformation"]
        J -->|returns boolean change status| K{AST Changed?}
        K -->|Yes & under MaxIterations| H
        K -->|No or MaxIterations reached| L["Return Change Status"]
    end
```
*Sources: [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:51-92]()*

### Iteration Control and Safety Limits

The `TransformLoop` executes a `while` loop governed by change flags and an optional upper bound (`MaxIterations`) (`src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:55-66`):
* **Change Tracking**: Each inner transform returns a boolean indicating whether the AST was modified during its pass (`src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:87`).
* **Iteration Events**: Fires `IterationStart`, `IterationEnd`, `TransformStart`, and `TransformEnd` events, supplying context objects like `ILTransformEventArgs` (`src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:24-27`, `src/OldRod.Core/Ast/IL/Transform/ILTransformEventArgs.cs:21-44`).
* **Infinite Loop Warnings**: If the maximum iteration limit is reached while the AST is still registering changes, the loop emits a warning log [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:68-75]:
  ```csharp
  logger.Warning(Name,
      $"Reached maximum amount of iterations of {MaxIterations.ToString()} and AST is "
      + "still changing. This might be a bug in the transformer pipeline where transforms keep "
      + "cancelling each other out, or the method to devirtualise is too complex for the provided "
      + "upper bound of iterations.");
  ```

*Sources: [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-118](), [src/OldRod.Core/Ast/IL/Transform/ILTransformEventArgs.cs:21-44]*

---

## Error Handling and Exceptions

During AST building and transformation phases, structural irregularities or unexpected IL constructs trigger specific exception types:
* `ILAstBuilderException`: Thrown when the AST builder encounters unrecoverable states, malformed control flow structures, or invalid register mappings during AST construction (`src/OldRod.Core/Ast/IL/ILAstBuilderException.cs:21-32`). It provides constructors for standard error messages as well as inner exception wrapping (`src/OldRod.Core/Ast/IL/ILAstBuilderException.cs:23-31`).
* `RecompilerException`: Utilized downstream when transforming or serializing the built AST into executable Common Intermediate Language (CIL) constructs (`src/OldRod.Core/Recompiler/RecompilerException.cs:21-32`).

*Sources: [src/OldRod.Core/Ast/IL/ILAstBuilderException.cs:21-32](), [src/OldRod.Core/Recompiler/RecompilerException.cs:21-32]*

---

# Page: Pattern Matching Framework

# Pattern Matching Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/IL/Pattern/ILAssignmentPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILAssignmentPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILExpressionPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILExpressionPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILExpressionStatementPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILExpressionStatementPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILInstructionPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILInstructionPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILOpCodePattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILOpCodePattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILOperandPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILOperandPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILStatementPattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILStatementPattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILVariablePattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILVariablePattern.cs)
- [src/OldRod.Core/Ast/IL/Pattern/MatchResult.cs](src/OldRod.Core/Ast/IL/Pattern/MatchResult.cs)
- [src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs](src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs)

</details>



## Purpose and Scope

The Pattern Matching Framework in OldRod provides a declarative, compositional mechanism to query, inspect, and transform nodes within the Intermediate Language Abstract Syntax Tree (IL AST). Used extensively by AST simplification and optimization passes, this framework enables transforms to search for specific instruction idioms, structural register pushes, assignments, and variable patterns without writing cumbersome manual type checks and nested conditional branches. 

Sources: `[src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:21-96]`, `[src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs:21-26]()`

---

## 1. Core Architecture and `ILAstPattern` Base Hierarchy

At the root of the matching subsystem lies the abstract base class `ILAstPattern`. This class defines the contract for matching an arbitrary `ILAstNode`, manages node capturing (for extracting sub-nodes during a match), and provides a set of static factory helpers for constructing pattern trees fluently.

The match outcome is encapsulated in the `MatchResult` class, which tracks whether the evaluation succeeded and maintains a dictionary of captured nodes mapped to capture names.

### Class Layout and Relationships

```mermaid
classDiagram
    direction TB
    class "ILAstPattern" {
        +bool Captured
        +string CaptureName
        +MatchResult Match(ILAstNode node)
        +ILAstPattern Capture(string name)
        #void AddCaptureIfNecessary(MatchResult result, ILAstNode node)
    }
    class "ILExpressionPattern" {
        +ILExpressionPattern CaptureExpr(string name)
    }
    class "ILStatementPattern" {
    }
    class "ILInstructionPattern" {
        +ILOpCodePattern OpCode
        +ILOperandPattern Operand
        +IList<ILExpressionPattern> Arguments
        +MatchResult Match(ILAstNode node)
    }
    class "ILVariablePattern" {
        +string VariableName
        +MatchResult Match(ILAstNode node)
    }
    class "ILAssignmentPattern" {
        +ILVariablePattern Variable
        +ILExpressionPattern Value
        +MatchResult Match(ILAstNode node)
    }
    class "MatchResult" {
        +bool Success
        +IDictionary<string, IList<ILAstNode>> Captures
        +void AddCapture(string name, ILAstNode node)
        +void CombineWith(MatchResult result)
    }

    "ILAstPattern" <|-- "ILExpressionPattern"
    "ILAstPattern" <|-- "ILStatementPattern"
    "ILExpressionPattern" <|-- "ILInstructionPattern"
    "ILExpressionPattern" <|-- "ILVariablePattern"
    "ILStatementPattern" <|-- "ILAssignmentPattern"
    "ILAstPattern" .. "MatchResult" : creates/returns
```

Sources: `[src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:21-96]`, `[src/OldRod.Core/Ast/IL/Pattern/MatchResult.cs:21-71]`, `[src/OldRod.Core/Ast/IL/Pattern/ILExpressionPattern.cs:19-51]`, `[src/OldRod.Core/Ast/IL/Pattern/ILStatementPattern.cs:19-46]`

---

## 2. Expression and Instruction Patterns

Instruction and expression patterns allow matching complex nested AST expressions such as `PUSHR_DWORD`, operands, and argument lists.

### Instruction and Operand Matching

- **`ILInstructionPattern`**: Inherits from `ILExpressionPattern` [src/OldRod.Core/Ast/IL/Pattern/ILInstructionPattern.cs:23-30]() and matches `ILInstructionExpression` nodes. It verifies the opcode using `ILOpCodePattern`, the operand via `ILOperandPattern`, and recursively validates all argument expressions.
- **`ILOpCodePattern`**: Wraps a set of allowed `ILCode` values, allowing matching against single opcodes or disjunctions (`op1 | op2 | ...`). Supports implicit conversion from `ILCode` [src/OldRod.Core/Ast/IL/Pattern/ILOpCodePattern.cs:23-66]().
- **`ILOperandPattern`**: Validates instruction operands against explicit sets, or matches any operand via `ILOperandPattern.Any` [src/OldRod.Core/Ast/IL/Pattern/ILOperandPattern.cs:22-75]().

### Match Data Flow

The following sequence details how an `ILInstructionPattern` evaluates an AST node and combines nested argument match results:

```mermaid
sequenceDiagram
    participant Transform as "Transform Pass"
    participant Pattern as "ILInstructionPattern"
    participant Node as "ILInstructionExpression"
    participant Result as "MatchResult"

    Transform->>Pattern: Match(ILAstNode node)
    Pattern->>Node: Type check (node is ILInstructionExpression)
    alt Is not instruction expression
        Pattern->>Result: new MatchResult(false)
    else Is instruction expression
        Pattern->>Pattern: Check OpCode.Match(expression.OpCode.Code)
        Pattern->>Pattern: Check Operand.Match(expression.Operand)
        loop For each argument
            Pattern->>ILExpressionPattern: Match(expression.Arguments[i])
            ILExpressionPattern-->>Pattern: argumentMatch
            Pattern->>Result: CombineWith(argumentMatch)
        end
        Pattern->>Pattern: AddCaptureIfNecessary(result, node)
    end
    Pattern-->>Transform: MatchResult
```

Sources: `[src/OldRod.Core/Ast/IL/Pattern/ILInstructionPattern.cs:23-130]`, `[src/OldRod.Core/Ast/IL/Pattern/ILOpCodePattern.cs:23-66]`, `[src/OldRod.Core/Ast/IL/Pattern/ILOperandPattern.cs:22-75]`, `[src/OldRod.Core/Ast/IL/Pattern/ILExpressionPattern.cs:19-51]`

---

## 3. Variable and Statement Patterns

Patterns also extend to variable access and control statements, simplifying the recognition of load/store patterns and assignments.

### Variable and Statement Classes

- **`ILVariablePattern`**: Matches `ILVariableExpression` nodes. It supports matching specific variable names or VM registers (via implicit conversion operators). It includes specialized singletons like `ILVariablePattern.Any` and `ILVariablePattern.FL`, which checks specifically for flag variables (`ILFlagsVariable`) [src/OldRod.Core/Ast/IL/Pattern/ILVariablePattern.cs:21-115]().
- **`ILAssignmentPattern`**: Extends `ILStatementPattern` to match `ILAssignmentStatement` instances, validating both the target variable and matching the assigned value against an inner expression pattern [src/OldRod.Core/Ast/IL/Pattern/ILAssignmentPattern.cs:19-56]().
- **`ILExpressionStatementPattern`**: Matches expression statements wrapping arbitrary expression patterns [src/OldRod.Core/Ast/IL/Pattern/ILExpressionStatementPattern.cs:19-53]().

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual pattern matching constructs with their concrete implementations in the OldRod codebase:

```mermaid
graph TD
    A["Instruction Pattern Matcher"] --> B["OldRod.Core.Ast.IL.Pattern.ILInstructionPattern"]
    C["OpCode Filter"] --> D["OldRod.Core.Ast.IL.Pattern.ILOpCodePattern"]
    E["Operand Matcher"] --> F["OldRod.Core.Ast.IL.Pattern.ILOperandPattern"]
    G["Variable Matcher"] --> H["OldRod.Core.Ast.IL.Pattern.ILVariablePattern"]
    I["Assignment Matcher"] --> J["OldRod.Core.Ast.IL.Pattern.ILAssignmentPattern"]
    K["Match Outcome & Captures"] --> L["OldRod.Core.Ast.IL.Pattern.MatchResult"]
    M["Transform Integration"] --> N["OldRod.Core.Ast.IL.Transform.IILAstTransform"]
```

Sources: `[src/OldRod.Core/Ast/IL/Pattern/ILVariablePattern.cs:21-115]`, `[src/OldRod.Core/Ast/IL/Pattern/ILAssignmentPattern.cs:19-56]`, `[src/OldRod.Core/Ast/IL/Pattern/ILExpressionStatementPattern.cs:19-53]`, `[src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs:21-26]`

---

## 4. Integration with AST Transforms

Patterns are instantiated statically via factory methods on `ILAstPattern` (such as `ILAstPattern.Instruction(...)`, `ILAstPattern.PushDwordReg(...)`, or `ILAstPattern.Assignment(...)`) and consumed by AST optimization transforms implementing `IILAstTransform` or `ChangeAwareILAstTransform` [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:50-96](), `[src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs:21-31]()`.

### Example Pattern Factories

| Factory Method | Target AST Structure | Return Type |
| -------------- | -------------------- | ----------- |
| `ILAstPattern.Instruction(params ILCode[] opCodes)` | Matches an instruction expression matching any of the specified opcodes [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:71-74]() | `ILInstructionPattern` |
| `ILAstPattern.PushDwordReg(VMRegisters register)` | Matches `PUSHR_DWORD` instruction pushing a specific register [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:76-81]() | `ILInstructionPattern` |
| `ILAstPattern.Assignment(VMRegisters variable, ILExpressionPattern value)` | Matches variable assignment statements [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:56-59]() | `ILAssignmentPattern` |
| `ILAstPattern.Sequence<T>(params ILAstPattern[] sequence)` | Matches sequential statements or instructions [src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:50-54]() | `ILSequencePattern<T>` |

Sources: `[src/OldRod.Core/Ast/IL/Pattern/ILAstPattern.cs:50-96]`, `[src/OldRod.Core/Ast/IL/Transform/IILAstTransform.cs:21-55]()`

---

# Page: IL AST Transforms

# IL AST Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Architecture/ILCode.cs](src/OldRod.Core/Architecture/ILCode.cs)
- [src/OldRod.Core/Architecture/ILOpCodes.cs](src/OldRod.Core/Architecture/ILOpCodes.cs)
- [src/OldRod.Core/Ast/IL/Pattern/ILSequencePattern.cs](src/OldRod.Core/Ast/IL/Pattern/ILSequencePattern.cs)
- [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs)
- [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs](src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs)
- [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs](src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs)
- [src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs](src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs)
- [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs](src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs)
- [src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs](src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs)
- [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs](src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs)
- [src/OldRod.Core/FileOutputLogger.cs](src/OldRod.Core/FileOutputLogger.cs)

</details>



The IL AST Transform subsystem is responsible for refining the raw control flow graph and expression structures recovered from KoiVM bytecode into clean, high-level intermediate representations. This phase handles static single assignment (SSA) construction and phi node elimination, variable inlining, stack frame layout translation, logical/arithmetic simplification, and push instruction minimisation.

---

## 1. SSA Construction and Phi Removal

To analyze data dependencies, the pipeline transforms variable assignments into Static Single Assignment (SSA) form and subsequently resolves and removes phi nodes.

* **SSA Construction (`SsaTransform`)**: Implements `IILAstTransform` [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs:27-28]() to calculate dominance frontiers using Rivers analysis tools [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs:19-20](). It identifies variable definitions, inserts `ILPhiExpression` nodes at dominance frontiers via `InsertPhiNodes()` [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs:37-102](), and renames variable versions using a stack-based renaming traversal (`RenameVariables()`) [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs:112-148]().
* **Phi Removal (`PhiRemovalTransform`)**: Implements `IILAstTransform` [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs:23-24]() to group phi-related variables into congruence classes via `ObtainPhiCongruenceClasses()` [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs:89-151](). It replaces variable references with class representatives (`ReplaceVarsWithRepresentative()`) [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs:42-51]() and purges the phi assignment statements (`RemovePhiNodes()`) [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs:53-68]().

```mermaid
graph TD
    subgraph "Natural Language Space: SSA Transformation Pipeline"
        A["Dominance Frontier Computation"] --> B["Phi Node Insertion"]
        B --> C["Variable Version Renaming"]
        C --> D["Phi Congruence Classification"]
        D --> E["Representative Substitution"]
    end

    subgraph "Code Entity Space: Classes and Methods"
        A --> F["SsaTransform.ApplyTransformation"]:::ref
        B --> G["SsaTransform.InsertPhiNodes"]:::ref
        C --> H["SsaTransform.RenameVariables"]:::ref
        D --> I["PhiRemovalTransform.ObtainPhiCongruenceClasses"]:::ref
        E --> J["PhiCongruenceClass.ReplaceVarsWithRepresentative"]:::ref
    end

    classDef ref font-family:monospace,font-size:11px;
```
*Sources: [src/OldRod.Core/Ast/IL/Transform/SsaTransform.cs:27-35](), [src/OldRod.Core/Ast/IL/Transform/PhiRemovalTransform.cs:23-87]()*

---

## 2. Variable Inlining

The `VariableInliner` class inherits from `ChangeAwareILAstTransform` [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:22-23]() and simplifies blocks by eliminating temporary variables that are referenced only once.

* **Usage Analysis**: `VisitBlock` iterates through block statements, evaluating `ILAssignmentStatement` instances [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:38-51](). Variables with zero usages are either removed or converted to standalone expression statements if side effects are present [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:52-78]().
* **Single-Use Inlining**: When a variable has exactly one usage and no conflicting side-effects or phi constraints (`!usages[0].Parent is ILPhiExpression`), `InlineVariable()` replaces the variable reference with its assigned expression [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:79-91](), [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:112-143]().
* **Push Chain Optimization**: Inlining sequences like `R0 = PUSHR_DWORD(expr)` followed by `R1 = PUSHR_DWORD(R0)` is optimized to prevent redundant nested push operations [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:116-140]().

*Sources: [src/OldRod.Core/Ast/IL/Transform/VariableInliner.cs:22-143]*

---

## 3. Stack Frame Transform

KoiVM accesses stack frames via virtual base pointers (`BP`) and stack pointers (`SP`). `StackFrameTransform` identifies these patterns and translates them into high-level local variable accesses.

* **Pattern Matching**: Utilizes `ILSequencePattern` rules to detect local variable allocations (`AllocateLocalsPattern`), store operations (`StoreToLocalPattern`), load operations (`LoadLocalPattern`), and reference loading (`LoadLocalRefPattern`) [src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs:39-125]().
* **Transformation Execution**: `ApplyTransformation` invokes local variable declaration analysis (`DetermineAndDeclareLocals`), strips raw stack pointer manipulations (`RemoveSPAssignments`), and replaces raw stack frame offsets with typed local variable references (`ReplaceRawLocalReferences`) [src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs:129-134](), [src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs:136-137]().

```mermaid
graph TD
    subgraph "Natural Language Space: Stack Frame Translation"
        A["Identify BP/SP Stack Operations"] --> B["Match Allocate, Store, and Load Patterns"]
        B --> C["Determine and Declare Method Locals"]
        C --> D["Strip Raw SP Assignments"]
        D --> E["Replace Offsets with Typed Variables"]
    end

    subgraph "Code Entity Space: Implementation Units"
        A --> F["StackFrameTransform.ApplyTransformation"]:::ref
        B --> G["StackFrameTransform.LoadLocalPattern"]:::ref
        C --> H["StackFrameTransform.DetermineAndDeclareLocals"]:::ref
        D --> I["StackFrameTransform.RemoveSPAssignments"]:::ref
        E --> J["StackFrameTransform.ReplaceRawLocalReferences"]:::ref
    end

    classDef ref font-family:monospace,font-size:11px;
```
*Sources: [src/OldRod.Core/Ast/IL/Transform/StackFrameTransform.cs:25-134]()*

---

## 4. Logic and Flag Simplifiers

Low-level bitwise and comparison operations generated by virtual machine decoding are rewritten into standard arithmetic and logical constructs using pattern matching.

* **Logic Simplification (`LogicSimplifier`)**: Inherits from `ChangeAwareILAstTransform` [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs:23-24]() and converts raw bitwise NOR/NOT combinations into logical operators (`AndPattern`, `OrPattern`, `XorPattern`, `SubPattern`, `NegIntegerPattern`) [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs:34-139](). These maps introduce pseudo-opcodes such as `ILCode.__NOT_DWORD`, `ILCode.__AND_DWORD`, and `ILCode.__XOR_DWORD` [src/OldRod.Core/Architecture/ILCode.cs:111-149]().
* **Flag Operation Simplification (`FlagOperationSimplifier`)**: Inherits from `ChangeAwareILAstTransform` [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:25-26]() and processes `ILFlagsVariable` nodes (`FL`) [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:102](). It uses patterns like `FLAndConstantPattern` and `BigRelationalPattern` to collapse flag checks into direct comparison expressions (`TryOptimizeCompareWithZero`) [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:27-82](), [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:146-162]().

*Sources: [src/OldRod.Core/Ast/IL/Transform/LogicSimplifier.cs:23-139]*, [src/OldRod.Core/Ast/IL/Transform/FlagOperationSimplifier.cs:25-162]*, [src/OldRod.Core/Architecture/ILCode.cs:111-149]*

---

## 5. Push Minimisation

The `PushMinimizer` class inherits from `ChangeAwareILAstTransform` [src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs:22-23]() and removes superfluous push operations.

* **Visit Instruction Expression**: `VisitInstructionExpression` matches push instructions (`PUSHR_BYTE`, `PUSHR_WORD`, `PUSHR_DWORD`, `PUSHR_QWORD`, `PUSHR_OBJECT`) using `PushPattern` [src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs:24-39]().
* **Type Matching**: If the push instruction's expression type matches the type of its wrapped argument (`expression.ExpressionType == expr.ExpressionType`), the push wrapper is removed and replaced directly with the underlying expression [src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs:40-48]().

*Sources: [src/OldRod.Core/Ast/IL/Transform/PushMinimizer.cs:22-51]*

---

# Page: Recompiler: IL AST to CIL AST

# Recompiler: IL AST to CIL AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/OldRod.Core.csproj](src/OldRod.Core/OldRod.Core.csproj)
- [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs](src/OldRod.Core/Recompiler/ILToCilRecompiler.cs)
- [src/OldRod.Core/Recompiler/RecompilerService.cs](src/OldRod.Core/Recompiler/RecompilerService.cs)

</details>



## Purpose and Scope

This page provides a high-level overview of the recompilation layer in OldRod, which translates the high-level IL Abstract Syntax Tree (IL AST) into a Common Intermediate Language Abstract Syntax Tree (CIL AST). This phase bridges OldRod's internal virtual machine architecture model and standard .NET CIL instructions, applying necessary type system transforms and optimizations along the way.

As a parent page, this section summarizes the sub-components and links to child pages for deep technical details.

---

## Architecture Overview

The translation process is orchestrated by `ILToCilRecompiler`, which accepts an `ILCompilationUnit`, visits its control flow graph and nodes, and applies a series of passes and transformations to yield a `CilCompilationUnit` [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-76]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IL AST Compilation Unit"] --> B["ILToCilRecompiler Visitor"]
        B --> C["CIL AST Transformation Pipeline"]
        C --> D["Final CilCompilationUnit"]
    end
    subgraph "CodeEntitySpace"
        A1["ILCompilationUnit\nOldRod.Core.Ast.IL"] --> B1["ILToCilRecompiler\nsrc/OldRod.Core/Recompiler/ILToCilRecompiler.cs"]
        B1 --> C1["ICilAstTransform\nsrc/OldRod.Core/Recompiler/Transform/"]
        C1 --> D1["CilCompilationUnit\nOldRod.Core.Ast.Cil"]
    end
    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```
*Figure 7.1: High-level mapping of the IL-to-CIL AST recompiler flow.*

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-76`

---

## Recompiler Service and Dispatch Context

To convert individual IL instructions and virtual calls into corresponding CIL structures, OldRod relies on lookup registries. The `RecompilerService` initializes static dispatch tables (`OpCodeRecompilers` and `VCallRecompilers`) mapping `ILCode` and `VMCalls` enums to concrete recompiler implementations [src/OldRod.Core/Recompiler/RecompilerService.cs:26-38](). The `RecompilerContext` class maintains state across the recompilation process, such as method signatures, target modules, parameters, variables, and the virtual machine flag variable (`FL`).

For details, see [RecompilerService and Context](#7.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Opcode Lookup"] --> B["IOpCodeRecompiler Instances"]
        C["VCall Lookup"] --> D["IVCallRecompiler Instances"]
    end
    subgraph "CodeEntitySpace"
        A --> A2["RecompilerService.OpCodeRecompilers\nsrc/OldRod.Core/Recompiler/RecompilerService.cs"]
        A2 --> B2["NopRecompiler / PushRecompiler / SimpleOpCodeRecompiler"]
        C --> C2["RecompilerService.VCallRecompilers\nsrc/OldRod.Core/Recompiler/RecompilerService.cs"]
        C2 --> D2["IVCallRecompiler Implementations"]
    end
```
*Figure 7.2: Dispatch registry structure for opcodes and virtual calls.*

Sources: `src/OldRod.Core/Recompiler/RecompilerService.cs:26-151`, `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:41-46`

---

## Opcode and VCall Recompilers

Virtual machine opcodes and VCall instructions require specialized translation rules into standard .NET CIL AST nodes:
- **Opcode Recompilers**: Handle stack pushes, arithmetic (`ADD`, `SUB`, `MUL`, `DIV`), bitwise operations, comparisons, conditional jumps, and indirect loads/stores (`lind`/`sind`) [src/OldRod.Core/Recompiler/RecompilerService.cs:40-151](). For details, see [Opcode Recompilers](#7.2).
- **VCall Recompilers**: Handle complex VM service calls such as object boxing/unboxing (`BOX`/`UNBOX`), type casting (`CAST`), external environment calls (`ECALL`), field accesses (`LDFLD`/`STFLD`), method tokens (`LDFTN`, `TOKEN`), array sizing (`SIZEOF`), exception throwing (`THROW`), and local allocations (`LOCALLOC`). For details, see [VCall Recompilers](#7.3).

Sources: `src/OldRod.Core/Recompiler/RecompilerService.cs:40-151`

---

## Type Inference and CIL AST Transforms

Once the initial CIL AST is generated, OldRod executes a modular pipeline of AST transformations (`ICilAstTransform`) to refine types, simplify array accesses, insert conversions, and minimize unnecessary boxing operations [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:78-97]().

```csharp
var transforms = new ICilAstTransform[]
{
    new TypeInference(),
    new ArrayAccessTransform(),
    new TypeConversionInsertion(),
    new BoxMinimizer(), 
};
```
*[src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:80-86]*

For details on the mechanics of type propagation, helpers, and individual transforms, see [Type Inference and CIL AST Transforms](#7.4).

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:78-97`

---

## CIL AST Node Model

The output of the recompilation and transformation pipeline is represented by the CIL AST node hierarchy. This includes compilation units (`CilCompilationUnit`), control blocks, expressions, statements, local variables, parameters, and special constructs like `CilUnboxToVmExpression` along with dedicated visitors and formatters.

For details, see [CIL AST Node Model](#7.5).

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-175`

---

# Page: RecompilerService and Context

# RecompilerService and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/OldRod.Core.csproj](src/OldRod.Core/OldRod.Core.csproj)
- [src/OldRod.Core/Recompiler/IL/CallRecompiler.cs](src/OldRod.Core/Recompiler/IL/CallRecompiler.cs)
- [src/OldRod.Core/Recompiler/IL/IOpCodeRecompiler.cs](src/OldRod.Core/Recompiler/IL/IOpCodeRecompiler.cs)
- [src/OldRod.Core/Recompiler/IVMFunctionResolver.cs](src/OldRod.Core/Recompiler/IVMFunctionResolver.cs)
- [src/OldRod.Core/Recompiler/RecompilerContext.cs](src/OldRod.Core/Recompiler/RecompilerContext.cs)
- [src/OldRod.Core/Recompiler/RecompilerService.cs](src/OldRod.Core/Recompiler/RecompilerService.cs)
- [src/OldRod.Core/Recompiler/VCall/ECallRecompiler.cs](src/OldRod.Core/Recompiler/VCall/ECallRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/IVCallRecompiler.cs](src/OldRod.Core/Recompiler/VCall/IVCallRecompiler.cs)
- [src/OldRod.Pipeline/DevirtualisationContext.cs](src/OldRod.Pipeline/DevirtualisationContext.cs)
- [src/OldRod.Pipeline/VirtualisedMethod.cs](src/OldRod.Pipeline/VirtualisedMethod.cs)

</details>



### Purpose and Scope

This page details the dispatch architecture and contextual state management used during the translation of the IL Abstract Syntax Tree (IL AST) into the CIL Abstract Syntax Tree (CIL AST). Specifically, it covers `RecompilerService` [src/OldRod.Core/Recompiler/RecompilerService.cs:26]() and its static opcode/vcall lookup tables, `RecompilerContext` [src/OldRod.Core/Recompiler/RecompilerContext.cs:30]() for tracking variables, parameters, and generic constraints during compilation, and `IVMFunctionResolver` [src/OldRod.Core/Recompiler/IVMFunctionResolver.cs:21]() for mapping virtual function addresses back to physical .NET methods.

Sources: `[src/OldRod.Core/Recompiler/RecompilerService.cs:26-38]`, `[src/OldRod.Core/Recompiler/RecompilerContext.cs:30-44]`, `[src/OldRod.Core/Recompiler/IVMFunctionResolver.cs:21-24]()`

---

## 1. RecompilerService Dispatch Architecture

`RecompilerService` acts as a static registry and dispatch hub [src/OldRod.Core/Recompiler/RecompilerService.cs:26]() that houses two primary dictionaries mapping virtual architecture instructions and vcalls to their respective recompiler implementations:

1. `OpCodeRecompilers`: Maps `ILCode` opcodes to `IOpCodeRecompiler` instances [src/OldRod.Core/Recompiler/RecompilerService.cs:28-29]().
2. `VCallRecompilers`: Maps `VMCalls` identifiers to `IVCallRecompiler` instances [src/OldRod.Core/Recompiler/RecompilerService.cs:31-32]().

The static constructor initializes these tables by invoking `SetupOpCodeRecompilers()` and `SetupVCallRecompilers()` [src/OldRod.Core/Recompiler/RecompilerService.cs:34-38](). Common groupings of opcodes share unified recompiler instances (e.g., `SimpleOpCodeRecompiler` for arithmetic/logic operations, `PushRecompiler` for constant/register pushes, and `CmpRecompiler` for comparison operations).

```mermaid
graph TD
    A["ILToCilRecompiler"] -->|"Translates IL AST"| B["RecompilerService"]
    B -->|"Lookup OpCode"| C["IDictionary<ILCode, IOpCodeRecompiler> OpCodeRecompilers"]
    B -->|"Lookup VCall"| D["IDictionary<VMCalls, IVCallRecompiler> VCallRecompilers"]
    C -->|"Returns"| E["CallRecompiler / PushRecompiler / SimpleOpCodeRecompiler"]
    D -->|"Returns"| F["ECallRecompiler / BoxRecompiler / etc"]
    E -->|"Implements"| G["IOpCodeRecompiler.Translate"]
    F -->|"Implements"| H["IVCallRecompiler.Translate"]
```

Sources: `[src/OldRod.Core/Recompiler/RecompilerService.cs:26-151]`, `[src/OldRod.Core/Recompiler/IL/IOpCodeRecompiler.cs:22-25]`, `[src/OldRod.Core/Recompiler/VCall/IVCallRecompiler.cs:22-25]()`

---

## 2. RecompilerContext State Management

While `RecompilerService` provides stateless translation logic via lookup tables, `RecompilerContext` maintains all mutable state required during a method's recompilation pass [src/OldRod.Core/Recompiler/RecompilerContext.cs:30-44]().

### Key Properties and Collections

| Property | Type | Role |
| :--- | :--- | :--- |
| `MethodBody` | `CilMethodBody` | The target AsmResolver CIL method body being populated [src/OldRod.Core/Recompiler/RecompilerContext.cs:52-55](). |
| `TargetModule` | `ModuleDefinition` | The module into which new members and instructions are emitted [src/OldRod.Core/Recompiler/RecompilerContext.cs:57-60](). |
| `ExportResolver` | `IVMFunctionResolver` | Interface to resolve virtual function addresses to method definitions [src/OldRod.Core/Recompiler/RecompilerContext.cs:62-65](). |
| `ReferenceImporter` | `ReferenceImporter` | AsmResolver helper for importing types and members across modules [src/OldRod.Core/Recompiler/RecompilerContext.cs:72-75](). |
| `TypeHelper` | `TypeHelper` | Helper utility for type inference and conversions [src/OldRod.Core/Recompiler/RecompilerContext.cs:77-80](). |
| `Variables` | `IDictionary<ILVariable, CilVariable>` | Maps IL AST variables to CIL AST variables [src/OldRod.Core/Recompiler/RecompilerContext.cs:82-85](). |
| `Parameters` | `IDictionary<ILParameter, CilParameter>` | Maps IL parameters to CIL parameters [src/OldRod.Core/Recompiler/RecompilerContext.cs:87-90](). |
| `FlagVariable` | `CilVariable` | Dedicated local variable tracking VM CPU flags (`FL` register) [src/OldRod.Core/Recompiler/RecompilerContext.cs:92-96](). |
| `GenericContext` | `GenericContext` | Current generic type/method context stack frame [src/OldRod.Core/Recompiler/RecompilerContext.cs:98]() |

Sources: `[src/OldRod.Core/Recompiler/RecompilerContext.cs:30-98]()`

---

## 3. IVMFunctionResolver and Address Resolution

When translating high-level calls (`CALL` or `ECall` opcodes), the recompiler often encounters virtual instruction stream addresses rather than direct physical .NET method references. The `IVMFunctionResolver` interface provides a clean contract for resolving these addresses [src/OldRod.Core/Recompiler/IVMFunctionResolver.cs:21-24]().

```csharp
public interface IVMFunctionResolver
{
    MethodDefinition ResolveMethod(uint functionAddress);
}
```

In the pipeline, `DevirtualisationContext` implements `IVMFunctionResolver` [src/OldRod.Pipeline/DevirtualisationContext.cs:29]() by scanning tracked `VirtualisedMethods` [src/OldRod.Pipeline/DevirtualisationContext.cs:99-103]() to find the matching entrypoint address.

```mermaid
graph TD
    A["CallRecompiler"] -->|"Calls ResolveMethod"| B["IVMFunctionResolver"]
    B -->|"Implemented by"| C["DevirtualisationContext"]
    C -->|"Queries"| D["VirtualisedMethods collection"]
    D -->|"Matches Function.EntrypointAddress"| E["MethodDefinition CallerMethod"]
```

Sources: `[src/OldRod.Core/Recompiler/IVMFunctionResolver.cs:21-24]`, `[src/OldRod.Pipeline/DevirtualisationContext.cs:29-103]`, `[src/OldRod.Core/Recompiler/IL/CallRecompiler.cs:33-35]()`

---

## 4. Generic Context and Argument Recompilation

`RecompilerContext` manages nested generic contexts when emitting generic method invocations or instantiations through `EnterMember(IMetadataMember member)` and `ExitMember()` [src/OldRod.Core/Recompiler/RecompilerContext.cs:100-123]().

Furthermore, `RecompileCallArguments` handles the impedance match between virtual argument layouts and physical method signatures [src/OldRod.Core/Recompiler/RecompilerContext.cs:125-170]() by:
- Inspecting whether a call is instance-based (`HasThis`) or static [src/OldRod.Core/Recompiler/RecompilerContext.cs:142]().
- Automatically handling `this` pointer by-ref casting for value-type instance methods [src/OldRod.Core/Recompiler/RecompilerContext.cs:151-153]().
- Instantiating generic types via `GenericContext` [src/OldRod.Core/Recompiler/RecompilerContext.cs:166]().

Sources: `[src/OldRod.Core/Recompiler/RecompilerContext.cs:98-170]()`

---

# Page: Opcode Recompilers

# Opcode Recompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/VmHelperGenerator.cs](src/OldRod.Core/CodeGen/VmHelperGenerator.cs)
- [src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs](src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs)
- [src/OldRod.Core/Recompiler/IL/NopRecompiler.cs](src/OldRod.Core/Recompiler/IL/NopRecompiler.cs)
- [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs](src/OldRod.Core/Recompiler/IL/PushRecompiler.cs)
- [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs](src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs)
- [src/OldRod.Core/Recompiler/IL/SindRecompiler.cs](src/OldRod.Core/Recompiler/IL/SindRecompiler.cs)
- [src/OldRod.Core/Recompiler/Transform/ArrayAccessTransform.cs](src/OldRod.Core/Recompiler/Transform/ArrayAccessTransform.cs)
- [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs](src/OldRod.Core/Recompiler/Transform/TypeHelper.cs)
- [src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs](src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs)

</details>



This page details the implementation of individual opcode recompilers in OldRod's IL-to-CIL translation pipeline. Opcode recompilers implement the `IOpCodeRecompiler` contract, translating virtual machine IL instruction expressions (`ILInstructionExpression`) into CIL AST expressions (`CilExpression`). 

---

## 1. Overview of Opcode Translation

The recompiler service dispatches individual `ILInstructionExpression` nodes to specific recompiler handlers based on opcode categories. These handlers handle stack management, operand transformation, type coercion, and mapping virtual instruction semantics into valid Common Intermediate Language (CIL) constructs.

```mermaid
graph TD
    A["ILInstructionExpression"] --> B["RecompilerService"]
    B --> C["PushRecompiler"]
    B --> D["SimpleOpCodeRecompiler"]
    B --> E["CmpRecompiler"]
    B --> F["RelationalOpCodeRecompiler"]
    B --> G["SindRecompiler"]
    C --> H["CilExpression"]
    D --> H
    E --> H
    F --> H
    G --> H

    classDef default stroke:#000,fill:#fff;
```
*Diagram: Opcode Recompiler Dispatch Architecture*

Sources:
- `src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:29-144`
- `src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:26-89`
- `src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs:24-41`
- `src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:10-57`

---

## 2. Push Recompilers (`PushRecompiler`)

The `PushRecompiler` handles pushing values onto the evaluation stack. This includes register-based pushes (`PUSHR_OBJECT`, `PUSHR_BYTE`, `PUSHR_WORD`, `PUSHR_DWORD`, `PUSHR_QWORD`) and immediate value pushes (`PUSHI_DWORD`, `PUSHI_QWORD`).

### Implementation Details

For immediate values, the recompiler emits `CilOpCodes.Ldc_I4` or `CilOpCodes.Ldc_I8` instructions with appropriate metadata types sourced from `RecompilerContext` [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:42-54]().

For register pushes, it recursively translates the child argument expression [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:63](). If the expression involves unboxing values from the VM stack (`CilUnboxToVmExpression`), it applies runtime conversions via `System.Convert` methods [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:67-111](). Value types pushed as objects are automatically boxed using `CilOpCodes.Box` [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:113-137]().

```mermaid
graph TD
    A["PushRecompiler.Translate"] --> B{OpCode Type}
    B -->|PUSHI_DWORD| C["CilInstructionExpression(Ldc_I4)"]
    B -->|PUSHI_QWORD| D["CilInstructionExpression(Ldc_I8)"]
    B -->|PUSHR_*| E["CompileRegisterPush"]
    E --> F["Translate Child Expression"]
    F --> G{Is Unbox Expression?}
    G -->|Yes| H["Emit System.Convert Call"]
    G -->|No| I{Is ValueType to Object?}
    H --> I
    I -->|Yes| J["Emit Box Instruction"]
    I -->|No| K["Return CilExpression"]
    J --> K

    classDef default stroke:#000,fill:#fff;
```
*Diagram: Push Instruction Translation Flow*

Sources:
- `src/OldRod.Core/Recompiler/IL/PushRecompiler.cs:29-144`

---

## 3. Simple Arithmetic and Comparison Recompilers

Arithmetic operations (such as addition, subtraction, multiplication) and comparisons are managed primarily through `SimpleOpCodeRecompiler` and its specialized subclass `CmpRecompiler`.

### Comparison Recompilation (`CmpRecompiler`)

The `CmpRecompiler` inherits from `SimpleOpCodeRecompiler` and handles VM comparison instructions (`CMP`, `CMP_R32`, `CMP_R64`, `CMP_DWORD`, `CMP_QWORD`) [src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs:24-33](). It maps these operations to `CilOpCodes.Sub` while configuring inverted flag updates (`InvertedFlagsUpdate = true`) to correctly model KoiVM flag generation semantics [src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs:32]().

Sources:
- `src/OldRod.Core/Recompiler/IL/CmpRecompiler.cs:24-41`

---

## 4. Relational Opcode Recompilers (`RelationalOpCodeRecompiler`)

Relational pseudo-opcodes (introduced during simplification stages, such as `__EQUALS_*`, `__GT_*`, and `__LT_*`) are translated by `RelationalOpCodeRecompiler` [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:26-89]().

### Opcode Mapping

The recompiler maps IL relational operators to their corresponding CIL comparison opcodes:
* `__EQUALS_*` $\rightarrow$ `CilOpCodes.Ceq` [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:37-46]()
* `__GT_R32` / `__GT_R64` $\rightarrow$ `CilOpCodes.Cgt` [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:48-51]()
* `__GT_DWORD` / `__GT_QWORD` $\rightarrow$ `CilOpCodes.Cgt_Un` (Unsigned greater-than) [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:53-56]()
* `__LT_R32` / `__LT_R64` $\rightarrow$ `CilOpCodes.Clt` [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:58-61]()
* `__LT_DWORD` / `__LT_QWORD` $\rightarrow$ `CilOpCodes.Clt_Un` (Unsigned less-than) [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:63-66]()

Arguments are evaluated recursively, assigned expected argument types derived from the stack behavior, and wrapped in a `CilInstructionExpression` returning a `Boolean` type [src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:30-87]().

Sources:
- `src/OldRod.Core/Recompiler/IL/RelationalOpCodeRecompiler.cs:26-89`

---

## 5. Indirect Store Recompilers (`SindRecompiler`)

Memory store indirect operations (`SIND_PTR`, `SIND_BYTE`, `SIND_WORD`, `SIND_DWORD`, `SIND_QWORD`, `SIND_OBJECT`) are handled by `SindRecompiler` [src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:10-57]().

### Translation Logic

1. **Opcode Resolution**: Maps the IL `SIND` variant to the corresponding CIL `Stind_*` instruction (`Stind_I`, `Stind_I1`, `Stind_I2`, `Stind_I4`, `Stind_I8`, or `Stind_Ref`) [src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:14-37]().
2. **Argument Evaluation**: Evaluates both the value expression and the destination address expression [src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:39-40]().
3. **Type Coercion**: Inspects the destination expression type (`PointerTypeSignature` or `ByReferenceTypeSignature`) and assigns the base type as the expected type of the value expression [src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:42-50]().

Sources:
- `src/OldRod.Core/Recompiler/IL/SindRecompiler.cs:10-57`

---

# Page: VCall Recompilers

# VCall Recompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Disassembly/Annotations/LdftnAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/LdftnAnnotation.cs)
- [src/OldRod.Core/Disassembly/Annotations/VCallAnnotation.cs](src/OldRod.Core/Disassembly/Annotations/VCallAnnotation.cs)
- [src/OldRod.Core/Recompiler/IL/SimpleOpCodeRecompiler.cs](src/OldRod.Core/Recompiler/IL/SimpleOpCodeRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/BoxRecompiler.cs](src/OldRod.Core/Recompiler/VCall/BoxRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/CastRecompiler.cs](src/OldRod.Core/Recompiler/VCall/CastRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/CkOverflowRecompiler.cs](src/OldRod.Core/Recompiler/VCall/CkOverflowRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/InitObjRecompiler.cs](src/OldRod.Core/Recompiler/VCall/InitObjRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs](src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/LdftnRecompiler.cs](src/OldRod.Core/Recompiler/VCall/LdftnRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/LocallocRecompiler.cs](src/OldRod.Core/Recompiler/VCall/LocallocRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs](src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs](src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/TokenRecompiler.cs](src/OldRod.Core/Recompiler/VCall/TokenRecompiler.cs)
- [src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs](src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs)
- [src/OldRod.Pipeline/OutputOptions.cs](src/OldRod.Pipeline/OutputOptions.cs)

</details>



## Purpose and Scope

This section details the implementation of virtual call (`VCALL`) recompilers within OldRod's CIL recompilation pipeline. Virtual calls represent high-level operations or complex instruction patterns in KoiVM that cannot be mapped directly to a single standard CIL instruction without context. The `IVCallRecompiler` interface serves as the contract for translating `ILVCallExpression` nodes into corresponding `CilExpression` AST nodes.

Sources:
- `src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs:25-78`

---

## VCall Dispatch Architecture

The translation process is driven by `RecompilerContext`, which delegates `ILVCallExpression` instances to specific `IVCallRecompiler` implementations based on the associated `VCallAnnotation`. 

```mermaid
graph TD
    A["ILVCallExpression"] --> B["RecompilerContext"]
    B --> C["IVCallRecompiler Implementations"]
    C --> D["BoxRecompiler"]
    C --> E["UnboxRecompiler"]
    C --> F["LdfldRecompiler"]
    C --> G["StfldRecompiler"]
    C --> H["LdftnRecompiler"]
    C --> I["TokenRecompiler"]
    C --> J["InitObjRecompiler"]
    C --> K["SizeOfRecompiler"]
    C --> L["CkOverflowRecompiler"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- `src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs:25-78`
- `src/OldRod.Core/Recompiler/VCall/BoxRecompiler.cs:26-83`

---

## Detailed VCall Recompiler Implementations

### Box and Unbox Handlers

The `BoxRecompiler` processes `BOX` virtual calls (`[src/OldRod.Core/Recompiler/VCall/BoxRecompiler.cs:26-83]()`). Depending on the `BoxAnnotation` return type and internal value, it optimizes primitives and strings directly into standard CIL loading instructions (`Ldstr`, `Ldc_I4`, `Ldc_I8`, `Ldc_R4`, `Ldc_R8`) or emits a `CilOpCodes.Box` instruction for proper object boxing.

```mermaid
graph TD
    A["BoxRecompiler.Translate"] --> B{BoxAnnotation.ReturnType}
    B -->|"VMType.Object"| C{Value Type}
    C -->|"String"| D["CilOpCodes.Ldstr"]
    C -->|"Null / Struct"| E["CilOpCodes.Box"]
    B -->|"VMType.Byte/Word/Dword"| F["CilOpCodes.Ldc_I4"]
    B -->|"VMType.Qword"| G["CilOpCodes.Ldc_I8"]
    B -->|"VMType.Real32"| H["CilOpCodes.Ldc_R4"]
    B -->|"VMType.Real64"| I["CilOpCodes.Ldc_R8"]
```
Sources:
- `src/OldRod.Core/Recompiler/VCall/BoxRecompiler.cs:26-83`
- `src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs:23-38`

The `UnboxRecompiler` handles unboxing operations by wrapping the evaluated target expression inside a specialized `CilUnboxToVmExpression` AST node (`[src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs:23-38]()`).

Sources:
- `src/OldRod.Core/Recompiler/VCall/UnboxRecompiler.cs:23-38`

---

### Field Access Handlers (`LDFLD` and `STFLD`)

Field access recompilation is handled by `LdfldRecompiler` and `StfldRecompiler`. 

- **`LdfldRecompiler`**: Resolves `FieldAnnotation`, manages member generic contexts via `context.EnterMember()`, and selects between `Ldfld`, `Ldsfld`, `Ldflda`, and `Ldsflda` depending on whether the field is static and whether an address is requested (`[src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs:25-78]()`).
- **`StfldRecompiler`**: Recompiles assignment to fields (`Stfld` or `Stsfld`). It pulls the instance object expression (if instance-bound) and the value expression from the argument stack, adjusting types for value types where necessary (`[src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs:25-70]()`).

```mermaid
graph TD
    A["ILVCallExpression"] --> B["LdfldRecompiler"]
    B --> C["FieldAnnotation"]
    C --> D["context.EnterMember"]
    D --> E{IsStatic / IsAddress}
    E -->|Instance & Value| F["CilOpCodes.Ldfld"]
    E -->|Static & Value| G["CilOpCodes.Ldsfld"]
    E -->|Instance & Address| H["CilOpCodes.Ldflda"]
    E -->|Static & Address| I["CilOpCodes.Ldsflda"]
```
Sources:
- `src/OldRod.Core/Recompiler/VCall/LdfldRecompiler.cs:25-78`
- `src/OldRod.Core/Recompiler/VCall/StfldRecompiler.cs:25-70`

---

### Function Pointers and Metadata Tokens

- **`LdftnRecompiler`**: Processes `LdftnAnnotation` (`[src/OldRod.Core/Disassembly/Annotations/LdftnAnnotation.cs:23-71]()`). If the function is intra-linked, it resolves the target physical method using `context.ExportResolver.ResolveMethod()`. Otherwise, it uses the explicit method descriptor. It emits `Ldftn` or `Ldvirtftn` depending on virtuality (`[src/OldRod.Core/Recompiler/VCall/LdftnRecompiler.cs:10-45]()`).
- **`TokenRecompiler`**: Translates `TokenAnnotation` members (`TypeDef`, `TypeRef`, `Method`, `Field`, `MemberRef`) into `CilOpCodes.Ldtoken` instructions with appropriate runtime handle types (`RuntimeTypeHandle`, `RuntimeMethodHandle`, `RuntimeFieldHandle`) (`[src/OldRod.Core/Recompiler/VCall/TokenRecompiler.cs:11-55]()`).

Sources:
- `src/OldRod.Core/Recompiler/VCall/LdftnRecompiler.cs:10-45`
- `src/OldRod.Core/Recompiler/VCall/TokenRecompiler.cs:11-55`
- `src/OldRod.Core/Disassembly/Annotations/LdftnAnnotation.cs:23-71`

---

### Memory, Initialization, and Unsupported Opcodes

- **`InitObjRecompiler`**: Emits `CilOpCodes.Initobj` for value type initialization, wrapping the argument with a `ByReferenceTypeSignature` (`[src/OldRod.Core/Recompiler/VCall/InitObjRecompiler.cs:25-43]()`).
- **`SizeOfRecompiler`**: Emits `CilOpCodes.Sizeof` returning an `Int32` expression type based on `TypeAnnotation` (`[src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs:24-34]()`).
- **`CkOverflowRecompiler`**: Since overflow-checked instructions are largely unused or unsupported in standard KoiVM pipelines, `CkOverflowRecompiler` emits a warning via `context.Logger.Warning()` and falls back to a `CilOpCodes.Nop` instruction (`[src/OldRod.Core/Recompiler/VCall/CkOverflowRecompiler.cs:7-29]()`).

Sources:
- `src/OldRod.Core/Recompiler/VCall/InitObjRecompiler.cs:25-43`
- `src/OldRod.Core/Recompiler/VCall/SizeOfRecompiler.cs:24-34`
- `src/OldRod.Core/Recompiler/VCall/CkOverflowRecompiler.cs:7-29`

---

# Page: Type Inference and CIL AST Transforms

# Type Inference and CIL AST Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/IL/ILExceptionExpression.cs](src/OldRod.Core/Ast/IL/ILExceptionExpression.cs)
- [src/OldRod.Core/Ast/IL/ILVCallExpression.cs](src/OldRod.Core/Ast/IL/ILVCallExpression.cs)
- [src/OldRod.Core/CodeGen/VmHelperGenerator.cs](src/OldRod.Core/CodeGen/VmHelperGenerator.cs)
- [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs](src/OldRod.Core/Recompiler/IL/PushRecompiler.cs)
- [src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs](src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs)
- [src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs](src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs)
- [src/OldRod.Core/Recompiler/Transform/TypeConversionInsertion.cs](src/OldRod.Core/Recompiler/Transform/TypeConversionInsertion.cs)
- [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs](src/OldRod.Core/Recompiler/Transform/TypeHelper.cs)
- [src/OldRod.Core/Recompiler/Transform/TypeInference.cs](src/OldRod.Core/Recompiler/Transform/TypeInference.cs)
- [src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs](src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs)

</details>



## Purpose and Scope

The CIL AST transform pipeline refines the raw CIL expressions produced by the initial opcode and VCall recompilation stages. Because KoiVM operates on untyped or loosely typed stack slots, the preliminary CIL translation often results in generalized types (such as `System.Object` or primitive integers) and redundant type conversions or boxing operations. 

This section details the abstract transform infrastructure (`ICilAstTransform`), the type resolution utilities (`TypeHelper`), the propagation engine (`TypeInference`), the coercion and optimization visitor (`TypeConversionInsertion`), and the cleanup stage (`BoxMinimizer`).

Sources:
- `src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs:22-30`
- `src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:26-75`
- `src/OldRod.Core/Recompiler/Transform/TypeInference.cs:26-40`
- `src/OldRod.Core/Recompiler/Transform/TypeConversionInsertion.cs:26-36`
- `src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs:7-10`

---

## The `ICilAstTransform` Pipeline Architecture

Code transformation on the CIL AST is standardized through the `ICilAstTransform` interface and its change-aware base class `ChangeAwareCilAstTransform`. 

```mermaid
graph TD
    A["CilCompilationUnit"] --> B["ChangeAwareCilAstTransform.ApplyTransformation"]
    B --> C["unit.AcceptVisitor(this)"]
    C -->|Changes Detected| C
    C -->|No Changes| D["Pipeline Complete"]
    
    subclass A NodeModel
    subclass B PipelineEngine
    subclass C VisitorLoop
    subclass D OutputUnit
```
*Diagram 1: The iterative transformation loop executed by change-aware CIL AST transforms.*

Sources:
- `src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs:22-70`

The `ChangeAwareCilAstTransform` class implements an iterative execution model [src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs:48-58] where visitors traverse the compilation unit repeatedly until a full pass completes without making any modifications. Each transform visits the compilation unit, blocks, statements, and expressions recursively [src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs:60-106].

Sources:
- `src/OldRod.Core/Recompiler/Transform/ICilAstTransform.cs:36-109`

---

## Type Resolution with `TypeHelper`

The `TypeHelper` class provides type manipulation and hierarchy queries using AsmResolver's .NET metadata structures [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:26-75]. 

Key responsibilities of `TypeHelper`:
- Initialising core library references (`System.Array`, `System.Object`) and categorising signed and unsigned integral type signatures [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:35-74].
- Computing the full inheritance and interface hierarchy of a given type via `GetTypeHierarchy` [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:77-144].
- Determining common base types and testing integral constraints (`IsIntegralType`, `IsOnlyIntegral`, `GetBiggestIntegralType`) [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:146-178].

Sources:
- `src/OldRod.Core/Recompiler/Transform/TypeHelper.cs:26-182`

---

## Type Inference Engine (`TypeInference`)

The `TypeInference` class inspects variable and parameter usages across the entire `CilCompilationUnit` to deduce more specific types than those initially emitted during opcode translation [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:26-55].

```mermaid
graph TD
    A["CilCompilationUnit"] --> B["TypeInference.VisitCompilationUnit"]
    B --> C["TryInferVariableType(CilVariable)"]
    C --> D["CollectExpectedTypes(CilVariable)"]
    D --> E["GetCommonBaseType() / TryInferArrayType()"]
    E --> F["TrySetVariableType()"]
    
    subclass A CilAst
    subclass B TypeInference
    subclass C InferenceLogic
    subclass D UsageCollection
    subclass E BaseTypeResolution
    subclass F StateMutation
```
*Diagram 2: Data flow and method interactions within `TypeInference`.*

Sources:
- `src/OldRod.Core/Recompiler/Transform/TypeInference.cs:26-155`

During `VisitCompilationUnit`, the engine iterates over all local variables and parameters that have active usage references (`UsedBy`) [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:42-53]. For each variable:
1. `CollectExpectedTypes` inspects all consumer expressions (`use.ExpectedType`) [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:77-110]. If a variable is accessed by reference (e.g., via `ldloca`), the base type of the by-reference signature is extracted [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:91-96].
2. `TypeHelper.GetCommonBaseType` computes the nearest common ancestor among all expected types [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:72]. Array types are handled separately via `TryInferArrayType` [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:68-69, 112-128].
3. `TrySetVariableType` updates the variable's `VariableType`, propagates updated expression types to all read sites (`UsedBy`), and adjusts expected types on assignment sites (`AssignedBy`) [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:130-154].

Sources:
- `src/OldRod.Core/Recompiler/Transform/TypeInference.cs:42-155`

---

## Type Conversion Insertion (`TypeConversionInsertion`)

The `TypeConversionInsertion` transform ensures type safety across all expression arguments and assignment statements [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:26-58].

Key behaviours include:
- **Optimization of Constant Pushes (`TryOptimizeLdcI`)**: Detects when KoiVM pushes numeric literals via `pushi_dword`/`pushi_qword` that correspond to `null` (for reference types) or floating-point constants (`Single`, `Double`), replacing them with `ldnull`, `ldc.r4`, or `ldc.r8` instructions [src/OldRod.Core/Recompiler/Transform/TypeConversionInsertion.cs:60-100].
- **Type Safety Validation (`EnsureTypeSafety`)**: Compares `argument.ExpressionType` against `argument.ExpectedType` using `_context.TypeHelper.IsAssignableTo` [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:113]. When discrepancies occur, it handles conversions between reference types, value types, boxing, and unboxing [src/OldRod.Core/Recompiler/Transform/TypeInference.cs:115-141].

Sources:
- `src/OldRod.Core/Recompiler/Transform/TypeConversionInsertion.cs:26-144`

---

## Box Minimisation (`BoxMinimizer`)

The `BoxMinimizer` transform eliminates redundant boxing and unboxing instructions generated during VM stack operations [src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs:7-9].

It identifies patterns where an expression is boxed (`CilCode.Box`) immediately followed by an unboxing operation (`CilCode.Unbox_Any` or `CilUnboxToVmExpression`) matching the original boxed type, and strips both nodes to leave the underlying expression intact [src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs:11-43].

Sources:
- `src/OldRod.Core/Recompiler/Transform/BoxMinimizer.cs:7-43`

---

# Page: CIL AST Node Model

# CIL AST Node Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs](src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs)
- [src/OldRod.Core/Ast/Cil/CilAstBlock.cs](src/OldRod.Core/Ast/Cil/CilAstBlock.cs)
- [src/OldRod.Core/Ast/Cil/CilAstNode.cs](src/OldRod.Core/Ast/Cil/CilAstNode.cs)
- [src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs](src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs)
- [src/OldRod.Core/Ast/Cil/CilExpression.cs](src/OldRod.Core/Ast/Cil/CilExpression.cs)
- [src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs](src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs)
- [src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs](src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs)
- [src/OldRod.Core/Ast/Cil/CilParameter.cs](src/OldRod.Core/Ast/Cil/CilParameter.cs)
- [src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs](src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs)
- [src/OldRod.Core/Ast/Cil/CilVariable.cs](src/OldRod.Core/Ast/Cil/CilVariable.cs)
- [src/OldRod.Core/Ast/Cil/CilVariableExpression.cs](src/OldRod.Core/Ast/Cil/CilVariableExpression.cs)
- [src/OldRod.Core/Ast/Cil/ICilAstVisitor.cs](src/OldRod.Core/Ast/Cil/ICilAstVisitor.cs)
- [src/OldRod.Core/Ast/IAstNode.cs](src/OldRod.Core/Ast/IAstNode.cs)

</details>



## Purpose and Scope

Section 7.5 details the Common Intermediate Language (CIL) Abstract Syntax Tree (AST) node model used in OldRod. This model represents recompiled .NET CIL instructions, blocks, expressions, variables, and parameters before final method body generation. The CIL AST serves as the target structure produced by type inference and CIL AST transforms, which is subsequently linearized and compiled into physical CIL method bodies.

---

## AST Base Model and Node Hierarchy

The CIL AST hierarchy is rooted at `CilAstNode`, which implements the `IAstNode` interface (`[src/OldRod.Core/Ast/Cil/CilAstNode.cs:22-22]()`). It provides common AST manipulation primitives such as parent-child relationship tracking, node replacement, and visitor dispatch (`[src/OldRod.Core/Ast/Cil/CilAstNode.cs:24-58]()`).

Expressions are derived from `CilExpression` (`[src/OldRod.Core/Ast/Cil/CilExpression.cs:23-23]()`), which tracks expression types, expected types, and CPU flags updates (`[src/OldRod.Core/Ast/Cil/CilExpression.cs:29-57]()`). Statements are represented by subclasses of `CilStatement` (such as `CilAstBlock`, `CilAssignmentStatement`, and `CilExpressionStatement`).

Diagram: AST Node Hierarchy Mapping
```mermaid
graph TD
    IAstNode["IAstNode"] --> CilAstNode["CilAstNode\n[src/OldRod.Core/Ast/Cil/CilAstNode.cs:22-68]"]
    CilAstNode --> CilExpression["CilExpression\n[src/OldRod.Core/Ast/Cil/CilExpression.cs:23-59]"]
    CilAstNode --> CilStatement["CilStatement"]
    
    CilExpression --> CilInstructionExpression["CilInstructionExpression\n[src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:23-110]"]
    CilExpression --> CilVariableExpression["CilVariableExpression\n[src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:23-85]"]
    CilExpression --> CilUnboxToVmExpression["CilUnboxToVmExpression\n[src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:7-58]"]
    
    CilStatement --> CilAstBlock["CilAstBlock\n[src/OldRod.Core/Ast/Cil/CilAstBlock.cs:22-68]"]
    CilStatement --> CilAssignmentStatement["CilAssignmentStatement\n[src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:22-85]"]
    CilStatement --> CilExpressionStatement["CilExpressionStatement\n[src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs:22-71]"]
```
Sources: `src/OldRod.Core/Ast/Cil/CilAstNode.cs:22-68`, `src/OldRod.Core/Ast/Cil/CilExpression.cs:23-59`, `src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:23-110`, `src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:23-85`, `src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:7-58`, `src/OldRod.Core/Ast/Cil/CilAstBlock.cs:22-68`, `src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:22-85`, `src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs:22-71`

---

## Compilation Unit, Variables, and Parameters

### `CilCompilationUnit`
`CilCompilationUnit` serves as the root container for a recompiled method's CIL AST (`[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:23-23]()`). It encapsulates:
- A `ControlFlowGraph` holding basic blocks (`[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:46-49]()`).
- A collection of local variables (`Variables`) (`[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:30-33]()`).
- A collection of method parameters (`Parameters`) (`[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:35-38]()`).
- An optional `FlagVariable` used for emulating KoiVM flag registers (`[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:40-44]()`).

### `CilVariable` and `CilParameter`
- `CilVariable` represents a local variable with a `Name`, `VariableType`, and tracking lists (`UsedBy` and `AssignedBy`) (`[src/OldRod.Core/Ast/Cil/CilVariable.cs:22-56]()`).
- `CilParameter` inherits from `CilVariable` and adds `ParameterIndex` along with `HasFixedType` metadata (`[src/OldRod.Core/Ast/Cil/CilParameter.cs:5-23]()`).

Sources: `src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:23-71`, `src/OldRod.Core/Ast/Cil/CilVariable.cs:22-56`, `src/OldRod.Core/Ast/Cil/CilParameter.cs:5-23`

---

## Statements and Blocks

Statements encapsulate executable operations that do not return values or manage control flow scope:

- **`CilAstBlock`**: Represents a sequence of statements wrapped inside a block structure, initialized with a `BlockHeader` instruction (`[src/OldRod.Core/Ast/Cil/CilAstBlock.cs:22-35]()`) and an `AstNodeCollection<CilStatement>` (`[src/OldRod.Core/Ast/Cil/CilAstBlock.cs:28-28]()`).
- **`CilAssignmentStatement`**: Represents assigning an expression `Value` to a target `Variable` (`stloc`), maintaining bidirectional references (`[src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:22-57]()`).
- **`CilExpressionStatement`**: Wraps a standalone `CilExpression` (such as a method call expression) as a statement (`[src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs:22-44]()`).

Sources: `src/OldRod.Core/Ast/Cil/CilAstBlock.cs:22-68`, `src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:22-85`, `src/OldRod.Core/Ast/Cil/CilExpressionStatement.cs:22-71`

---

## Expressions and Specialized Nodes

Expressions represent computations that yield values:

- **`CilInstructionExpression`**: Represents one or more low-level CIL instructions (e.g., `ldc.i4`, `add`, `call`) along with child argument expressions (`[src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:23-68]`).
- **`CilVariableExpression`**: Represents loading a local variable or parameter (`ldloc`, `ldarg`, `ldloca`, `ldarga`), linking back to its corresponding `CilVariable` (`[src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:23-53]`).
- **`CilUnboxToVmExpression`**: Represents specialized VM casting and unboxing logic required when transitioning values between virtual stack representations and strongly-typed .NET operands (`[src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:7-36]`).

Sources: `src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:23-110`, `src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:23-85`, `src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:7-58`

---

## Visitor Pattern and Formatting

AST traversal and analysis are implemented via the Visitor pattern using `ICilAstVisitor` and generic `ICilAstVisitor<TResult>` interfaces (`[src/OldRod.Core/Ast/Cil/ICilAstVisitor.cs:19-39]()`).

Diagram: Visitor Pattern Implementation Mapping
```mermaid
graph TD
    ICilAstVisitor["ICilAstVisitor\n[src/OldRod.Core/Ast/Cil/ICilAstVisitor.cs:19-28]"] --> VisitCompilationUnit["VisitCompilationUnit(CilCompilationUnit unit)\n[src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:61-64]"]
    ICilAstVisitor --> VisitBlock["VisitBlock(CilAstBlock block)\n[src/OldRod.Core/Ast/Cil/CilAstBlock.cs:54-57]"]
    ICilAstVisitor --> VisitAssignmentStatement["VisitAssignmentStatement(CilAssignmentStatement statement)\n[src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:70-73]"]
    ICilAstVisitor --> VisitInstructionExpression["VisitInstructionExpression(CilInstructionExpression expression)\n[src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:86-89]"]
    ICilAstVisitor --> VisitVariableExpression["VisitVariableExpression(CilVariableExpression expression)\n[src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:65-68]"]
    ICilAstVisitor --> VisitUnboxToVmExpression["VisitUnboxToVmExpression(CilUnboxToVmExpression expression)\n[src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:49-52]"]

    CilCompilationUnit["CilCompilationUnit"] --> AcceptVisitor1["AcceptVisitor(...)"]
    CilAstBlock["CilAstBlock"] --> AcceptVisitor2["AcceptVisitor(...)"]
    CilAssignmentStatement["CilAssignmentStatement"] --> AcceptVisitor3["AcceptVisitor(...)"]
    CilInstructionExpression["CilInstructionExpression"] --> AcceptVisitor4["AcceptVisitor(...)"]
```
Sources: `src/OldRod.Core/Ast/Cil/ICilAstVisitor.cs:19-39`, `src/OldRod.Core/Ast/Cil/CilCompilationUnit.cs:61-69`, `src/OldRod.Core/Ast/Cil/CilAstBlock.cs:54-62`, `src/OldRod.Core/Ast/Cil/CilAssignmentStatement.cs:70-78`, `src/OldRod.Core/Ast/Cil/CilInstructionExpression.cs:86-94`, `src/OldRod.Core/Ast/Cil/CilVariableExpression.cs:65-73`, `src/OldRod.Core/Ast/Cil/CilUnboxToVmExpression.cs:49-57`

---

# Page: CIL Code Generation

# CIL Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/CilCodeGenerator.cs](src/OldRod.Core/CodeGen/CilCodeGenerator.cs)
- [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs](src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs)
- [src/OldRod.Core/CodeGen/CodeGenerationContext.cs](src/OldRod.Core/CodeGen/CodeGenerationContext.cs)

</details>



## Purpose and Scope

The CIL Code Generation phase represents the final compilation step in OldRod's devirtualisation pipeline. It takes the lowered and optimized CIL Abstract Syntax Tree (`CilCompilationUnit`) produced by the CIL AST transform pipeline and emits valid, executable Common Intermediate Language (CIL) instructions, local variable declarations, and exception handlers into an AsmResolver `CilMethodBody`.

This page provides a high-level overview of how the code generator translates AST structures into physical method bodies. Detailed technical mechanics are delegated to the following child pages:
- **Method Body Generation** ([Method Body Generation](#8.1)) — Covers `CilMethodBodyGenerator`, the `CilCodeGenerator` visitor, variable binding, validation, and exception handler reconstruction.
- **Block Linearisation** ([Block Linearisation](#8.2)) — Covers block abstractions (`Block`, `BasicBlock`, `ScopeBlock`, `ExceptionHandlerBlock`), `BlockGenerator`, and the topological sorter.
- **VM Flag Emulation Helpers** ([VM Flag Emulation Helpers](#8.3)) — Covers the `VmHelper` runtime class, `VmHelperGenerator` injection, and `UpdateFL` flag-affecting expression emission.

---

## Architecture and Pipeline Overview

The process of emitting CIL code is orchestrated by `CilMethodBodyGenerator`, which instantiates a `CodeGenerationContext` and drives the `CilCodeGenerator` visitor over a `CilCompilationUnit`.

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        A["CompilationUnit"] -->|"CilMethodBodyGenerator.Compile"| B["CilMethodBody"]
        B -->|"Visitor Pattern"| C["CilCodeGenerator"]
        C -->|"Block Linearisation"| D["BlockGenerator"]
        C -->|"Context Management"| E["CodeGenerationContext"]
        E -->|"Flag Emulation"| F["UpdateFL"]
    end
```
*Diagram 1: High-level compilation flow from compilation unit to physical method body.*

Sources: `src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:26-88`, `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-68`, `src/OldRod.Core/CodeGen/CodeGenerationContext.cs:30-52`

---

## 1. Method Body Compilation & Visitor Dispatch

The entry point for generating method code is `CilMethodBodyGenerator.Compile`, which coordinates the setup of the target method body, local variables, and exception handler validation [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:49-88](). 

The traversal is implemented by `CilCodeGenerator`, which implements `ICilAstVisitor<IList<CilInstruction>>` [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-36](). It binds AST variables to physical local variables and parameters, generates linear instruction sequences via block generation, and reconstructs structured exception handlers from control flow subgraphs [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:54-68]().

For deep technical details on visitor implementation, variable binding rules, and exception handler mapping, see [Method Body Generation](#8.1).

```mermaid
graph TD
    CMBG["CilMethodBodyGenerator"] --> CCG["CilCodeGenerator"]
    CCG -->|BindVariables| CCX["CodeGenerationContext"]
    CCG -->|GenerateInstructions| BG["BlockGenerator"]
    CCG -->|CreateExceptionHandlers| EH["CilExceptionHandler"]
```
*Diagram 2: Method body generation components.*

Sources: `src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:49-88`, `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-68`

---

## 2. Block Linearisation and Control Flow

CIL bytecode requires a linear sequence of instructions with explicit branch targets, whereas the CIL AST represents control flow as graphs and structured control flow nodes. 

`CilCodeGenerator` delegates the conversion of control flow graphs into linear instruction lists to `BlockGenerator` and related block abstractions [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:93-96](). Blocks are classified into basic blocks, scope blocks, and exception handler blocks, which are then topologically sorted and flattened.

For detailed information on block hierarchy, structuring algorithms, and label resolution, see [Block Linearisation](#8.2).

Sources: `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:90-102`

---

## 3. VM Flag Emulation and Helper Injection

KoiVM executes arithmetic and logical operations that update CPU-like flags (such as carry, zero, overflow, and sign). Because native CIL instructions do not expose individual processor flags directly, OldRod emulates these flags using helper methods injected into the target module.

The `CodeGenerationContext` class provides emission helpers like `BuildFlagAffectingExpression32` which invoke the `UpdateFL` method on the injected `VmHelper` class [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:116-184]().

For detailed information on the runtime helper class structure, cloning logic, and flag emission routines, see [VM Flag Emulation Helpers](#8.3).

Sources: `src/OldRod.Core/CodeGen/CodeGenerationContext.cs:116-214`

---

# Page: Method Body Generation

# Method Body Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs](src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/Block.cs](src/OldRod.Core/CodeGen/Blocks/Block.cs)
- [src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs](src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs](src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs)
- [src/OldRod.Core/CodeGen/CilCodeGenerator.cs](src/OldRod.Core/CodeGen/CilCodeGenerator.cs)
- [src/OldRod.Core/CodeGen/CilCodeGeneratorException.cs](src/OldRod.Core/CodeGen/CilCodeGeneratorException.cs)
- [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs](src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs)
- [src/OldRod.Core/CodeGen/CodeGenerationContext.cs](src/OldRod.Core/CodeGen/CodeGenerationContext.cs)
- [src/OldRod.Core/CodeGen/EHComparer.cs](src/OldRod.Core/CodeGen/EHComparer.cs)
- [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs](src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs)

</details>



## Purpose and Scope
This section details the final compilation phase in OldRod, where the CIL Abstract Syntax Tree (`CilCompilationUnit`) is translated into a concrete, executable AsmResolver `CilMethodBody`. This process involves binding abstract variables to physical local variables and parameters, generating linear instruction sequences via block generators, reconstructing and validating exception handlers, and performing macro optimizations.

Sources: `[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:26-140](), [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-163]()`

---

## Core Architecture and Workflow

Method body generation is orchestrated by `CilMethodBodyGenerator` and implemented via the visitor pattern in `CilCodeGenerator`. `CilMethodBodyGenerator` serves as the entry point coordinator, initializing the generation environment (`CodeGenerationContext`), triggering compilation, optimizing macros, and sorting/validating exception handlers.

### Compilation Workflow
```mermaid
sequenceDiagram
    participant "CilMethodBodyGenerator" as MBG
    participant "CilCodeGenerator" as CCG
    participant "CodeGenerationContext" as CGC
    participant "BlockGenerator" as BG
    
    MBG->>CGC: "new CodeGenerationContext(methodBody, _constants, unit.FlagVariable, _flagHelperType)"
    MBG->>CCG: "new CilCodeGenerator(context)"
    MBG->>CCG: "unit.AcceptVisitor(cilGenerator)"
    CCG->>CCG: "BindVariablesToSignatures(unit)"
    CCG->>BG: "new BlockGenerator(unit.ControlFlowGraph, this)"
    BG--->CCG: "rootScope"
    CCG->>CCG: "rootScope.GenerateInstructions()"
    CCG->>CCG: "CreateExceptionHandlers(unit, instructions)"
    CCG--->MBG: "instruction collection"
    MBG->>MBG: "methodBody.Instructions.OptimizeMacros()"
    MBG->>MBG: "Sort & Validate Exception Handlers"
    MBG--->Caller: "CilMethodBody"
```
Sources: `[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:49-88](), [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:54-68]()`

### Component Mapping

```mermaid
graph TD
    A["CilMethodBodyGenerator"] -->|creates and configures| B["CodeGenerationContext"]
    A -->|invokes visitor| C["CilCodeGenerator"]
    C -->|uses| D["BlockGenerator"]
    D -->|produces| E["BasicBlock"]
    D -->|produces| F["ScopeBlock"]
    D -->|produces| G["ExceptionHandlerBlock"]
    C -->|sorts with| H["EHComparer"]
    B -->|manages| I["CilLocalVariable"]
    B -->|invokes| J["UpdateFL"]
```
Sources: `[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:26-140](), [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-163](), [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:30-214](), [src/OldRod.Core/CodeGen/EHComparer.cs:6-29]()`

---

## Variable and Parameter Binding

Before instructions are emitted, `CilCodeGenerator` binds the abstract variables and parameters declared in the compilation unit to physical local variables and method parameters within the target .NET module context (`CodeGenerationContext`).

- **Variables**: Each `CilVariable` in `unit.Variables` is mapped to a new `CilLocalVariable` using its designated `VariableType` (`[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:70-74]()`).
- **Parameters**: Each `CilParameter` is resolved against the physical method parameters via `parameter.ParameterIndex`, updating their types accordingly unless it represents the `this` pointer (`[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:75-84]()`).

Sources: `[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:70-85]()`

---

## Instruction Generation and Block Linearisation

Instruction emission relies on converting control flow graphs into linear sequences through block abstractions.

- **`Block`**: The abstract base class defining `GenerateInstructions()` (`[src/OldRod.Core/CodeGen/Blocks/Block.cs:22-25]()`).
- **`BasicBlock`**: Wraps a flat list of `CilInstruction` objects (`[src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs:22-43]()`).
- **`ScopeBlock`**: Contains an ordered list of sub-blocks and flattens them during instruction generation (`[src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs:23-39]()`).
- **`ExceptionHandlerBlock`**: Coordinates `TryBlock` and `HandlerBlock` scopes (`[src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs:22-48]()`).

The `BlockGenerator` service consumes the AST control flow graph and builds a nested block hierarchy that `CilCodeGenerator` transforms into the final flat instruction list (`[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:87-102]()`).

Sources: `[src/OldRod.Core/CodeGen/Blocks/Block.cs:22-25](), [src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs:22-43](), [src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs:23-39](), [src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs:22-48](), [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:87-102]()`

---

## Exception Handler Reconstruction and Validation

Exception handlers are reconstructed from subgraph metadata (`EHFrame`) attached during earlier pipeline stages.

### Exception Handler Reconstruction
`CilCodeGenerator.CreateExceptionHandlers` parses each subgraph's `EHFrame` property, mapping internal exception types (`EHType.CATCH`, `EHType.FILTER`, `EHType.FAULT`, `EHType.FINALLY`) to AsmResolver `CilExceptionHandlerType` values (`[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:104-127]()`). It identifies try/handler boundaries via minimum and maximum nodes and configures instruction labels (`[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:130-156]()`).

### Sorting and Validation
Once generated, exception handlers are sorted using `EHComparer` to guarantee correct nesting and execution order (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:72-73](), [src/OldRod.Core/CodeGen/EHComparer.cs:6-29]()`). 

If `EnableExceptionHandlerValidation` is active, `CilMethodBodyGenerator.AssertValidityExceptionHandler` validates handler integrity (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:43-47,76-78,90-138]()`):
- Ensures try, handler, and filter boundaries are non-null (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:90-101]()`).
- Validates that `CatchType` is present for `CilExceptionHandlerType.Exception` constructs (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:103-113]()`).
- Validates that `FilterStart` is present for filter constructs (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:115-124]()`).
- Ensures `Finally` and `Fault` handlers do not contain extraneous exception types or filter references (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:125-133]()`).

Sources: `[src/OldRod.Core/CodeGen/CilCodeGenerator.cs:104-157](), [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:43-138](), [src/OldRod.Core/CodeGen/EHComparer.cs:6-29](), [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:22-60]()`

---

## Stack Verification and Macro Optimization

Post-emission cleanup steps normalize the generated method body before final serialization:
- **Macro Optimization**: `methodBody.Instructions.OptimizeMacros()` compacts instructions where possible (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:69]()`).
- **Stack Verification**: Controlled by `EnableStackVerification`. If disabled, `ComputeMaxStackOnBuild` is set to `false` and `MaxStack` is assigned `ushort.MaxValue` (`[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:37-41,81-86]()`).

Sources: `[src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:37-88]()`

---

# Page: Block Linearisation

# Block Linearisation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs](src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/Block.cs](src/OldRod.Core/CodeGen/Blocks/Block.cs)
- [src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs](src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs)
- [src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs](src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs](src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs)
- [src/OldRod.Core/CodeGen/Blocks/TopologicalSorter.cs](src/OldRod.Core/CodeGen/Blocks/TopologicalSorter.cs)
- [src/OldRod.Core/CodeGen/EHComparer.cs](src/OldRod.Core/CodeGen/EHComparer.cs)
- [src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs](src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs)

</details>



## Purpose and Scope

The block linearisation subsystem is responsible for transforming a control flow graph (CFG) of IL instructions into a structured, linear hierarchy of instruction blocks (`Block`, `BasicBlock`, `ScopeBlock`, and `ExceptionHandlerBlock`). Implemented primarily within the `OldRod.Core.CodeGen.Blocks` namespace, this stage bridges high-level control flow structures and flat sequences of Common Intermediate Language (CIL) instructions required by the method body generator.

Sources:
- `[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:28-93]()`
- `[src/OldRod.Core/CodeGen/Blocks/Block.cs:22-25]()`

---

## Block Hierarchy Data Model

The block hierarchy models control flow nested structures using an abstract base class and specialized concrete block types.

```mermaid
classDiagram
    direction TB
    class "Block" {
        <<abstract>>
        +GenerateInstructions() IList<CilInstruction>
    }
    class "BasicBlock" {
        +IList<CilInstruction> Instructions
        +GenerateInstructions() IList<CilInstruction>
    }
    class "ScopeBlock" {
        +IList<Block> Blocks
        +GenerateInstructions() IList<CilInstruction>
    }
    class "ExceptionHandlerBlock" {
        +ScopeBlock TryBlock
        +ScopeBlock HandlerBlock
        +GenerateInstructions() IList<CilInstruction>
    }

    "Block" <|-- "BasicBlock" : "inherits"
    "Block" <|-- "ScopeBlock" : "inherits"
    "Block" <|-- "ExceptionHandlerBlock" : "inherits"
    "ScopeBlock" --> "Block" : "contains"
    "ExceptionHandlerBlock" --> "ScopeBlock" : "has Try/Handler"
```
*Figure 1: Block Class Hierarchy Model.*

- `Block`: The abstract base class defining the contract for instruction emission via `GenerateInstructions()` (`[src/OldRod.Core/CodeGen/Blocks/Block.cs:22-25]()`).
- `BasicBlock`: Encapsulates a flat sequence of `CilInstruction` elements (`[src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs:22-43]()`).
- `ScopeBlock`: Represents a container holding an ordered collection of nested `Block` instances, flattening them sequentially when generating instructions (`[src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs:23-39]()`).
- `ExceptionHandlerBlock`: Represents structured exception handling regions containing a `TryBlock` and a `HandlerBlock` (`[src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs:22-48]()`).

Sources:
- `[src/OldRod.Core/CodeGen/Blocks/Block.cs:22-25]()`
- `[src/OldRod.Core/CodeGen/Blocks/BasicBlock.cs:22-43]()`
- `[src/OldRod.Core/CodeGen/Blocks/ScopeBlock.cs:23-39]()`
- `[src/OldRod.Core/CodeGen/Blocks/ExceptionHandlerBlock.cs:22-48]()`

---

## Topological Sorting and Control Flow Graphs

To establish a linear order of graph nodes, OldRod utilizes an iterative topological sorting mechanism. The `TopologicalSorter` class traverses control flow graph nodes while avoiding recursion limits through an explicit stack-based state machine.

```mermaid
graph TD
    subgraph OldRod.Core.CodeGen.Blocks
        BG["BlockGenerator"] --> TS["TopologicalSorter"]
        TS -->|GetTopologicalSorting| NS["State Stack"]
        BG -->|CreateBasicBlock| BB["BasicBlock"]
        BB -->|AcceptVisitor| CCG["CilCodeGenerator"]
    end
    subgraph Rivers
        CFG["ControlFlowGraph"] -->|Entrypoint| TS
        Node["Node"] -->|OutgoingEdges| IsNormal["IsNormalEdge"]
    end
    
    TS -.->|TopologicalChildrenLister| Node
```
*Figure 2: Block Linearisation and Topological Sorting Data Flow.*

The `TopologicalSorter` accepts a `ChildrenLister` delegate to traverse outgoing edges (`[src/OldRod.Core/CodeGen/Blocks/TopologicalSorter.cs:10-25]`). The sorting algorithm tracks permanent and temporary node sets using an explicit stack of `State` structs (`[src/OldRod.Core/CodeGen/Blocks/TopologicalSorter.cs:43-104]()`).

Within `BlockGenerator.CreateBlock()`, outgoing edges from graph nodes are ordered via `IsNormalEdge` to prioritize standard control flow paths over exception or exceptional branches:

```csharp
private static bool IsNormalEdge(Edge edge)
{
    if (!edge.UserData.TryGetValue(ControlFlowGraph.ConditionProperty, out var c))
        return true;

    var conditions = (ICollection<int>) c;

    return !conditions.Contains(ControlFlowGraph.ExceptionConditionLabel)
           && !conditions.Contains(ControlFlowGraph.EndFinallyConditionLabel);
}
```

Sources:
- `[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:52-91]()`
- `[src/OldRod.Core/CodeGen/Blocks/TopologicalSorter.cs:10-104]()`

---

## Block Generation and Entry/Exit Tracking

The `BlockGenerator` class coordinates the conversion of a `ControlFlowGraph` into a root `ScopeBlock`. During this process, it maps CFG nodes to generated CIL instructions, storing boundary references in dictionary properties.

- `BlockEntries`: Maps graph nodes (`Node`) to their entry `CilInstruction` (`[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:42-45]()`).
- `BlockExits`: Maps graph nodes (`Node`) to their exit `CilInstruction` (`[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:47-50]()`).

`CreateBasicBlock` extracts the `CilAstBlock` property from user data on each node, invokes the `CilCodeGenerator` visitor, and constructs the corresponding `BasicBlock` (`[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:71-80]()`).

Sources:
- `[src/OldRod.Core/CodeGen/Blocks/BlockGenerator.cs:30-93]()`

---

## Exception Handling and Region Comparison

Exception handling regions and ranges are validated and sorted using `EHComparer` and `EHFrame`. 

- `EHFrame`: Encapsulates try addresses, `EHType`, catch types, filter addresses, and handler addresses (`[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:22-60]()`).
- `EHComparer`: Implements `IComparer<CilExceptionHandler>` to sort and prioritize nested or overlapping exception handlers based on start offsets, end offsets, and handler start addresses (`[src/OldRod.Core/CodeGen/EHComparer.cs:6-27]()`).

Sources:
- `[src/OldRod.Core/CodeGen/EHComparer.cs:6-27]()`
- `[src/OldRod.Core/Disassembly/DataFlow/EHFrame.cs:22-60]()`

---

# Page: VM Flag Emulation Helpers

# VM Flag Emulation Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/example-config.json](doc/example-config.json)
- [src/OldRod.Core/CodeGen/CilCodeGenerator.cs](src/OldRod.Core/CodeGen/CilCodeGenerator.cs)
- [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs](src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs)
- [src/OldRod.Core/CodeGen/CodeGenerationContext.cs](src/OldRod.Core/CodeGen/CodeGenerationContext.cs)
- [src/OldRod.Core/CodeGen/VmHelper.cs](src/OldRod.Core/CodeGen/VmHelper.cs)
- [src/OldRod.Core/CodeGen/VmHelperGenerator.cs](src/OldRod.Core/CodeGen/VmHelperGenerator.cs)
- [src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs](src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs)
- [src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs](src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs)
- [src/OldRod.Core/Recompiler/IL/PushRecompiler.cs](src/OldRod.Core/Recompiler/IL/PushRecompiler.cs)
- [src/OldRod.Core/Recompiler/Transform/TypeHelper.cs](src/OldRod.Core/Recompiler/Transform/TypeHelper.cs)
- [src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs](src/OldRod.Core/Recompiler/VCall/ThrowRecompiler.cs)
- [src/OldRod/Json/ConstantsConfiguration.cs](src/OldRod/Json/ConstantsConfiguration.cs)

</details>



## Purpose and Scope

Section 8.3 covers the mechanisms responsible for emulating KoiVM CPU flags (`FL_ZERO`, `FL_SIGN`, `FL_OVERFLOW`, `FL_CARRY`, etc.) during the CIL code generation phase of OldRod. Because KoiVM utilizes a dedicated flag register (`FL`) updated by arithmetic and logical operations, the recompiler must accurately replicate these side-effects in the emitted .NET CIL. This is accomplished using the runtime helper class `VmHelper`, its cloning and module-injection pipeline managed by `VmHelperGenerator`, and expression emission routines exposed via `CodeGenerationContext`.

Sources: `src/OldRod.Core/CodeGen/VmHelper.cs`, `src/OldRod.Core/CodeGen/VmHelperGenerator.cs`, `src/OldRod.Core/CodeGen/CodeGenerationContext.cs`

---

## The `VmHelper` Runtime Class

The `VmHelper` static class [src/OldRod.Core/CodeGen/VmHelper.cs:26-118]() provides the runtime logic for computing CPU flags and normalizing operand types during code recompilation. 

### Key Fields and Methods

- **Flag Fields**: Declares private static read-only fields corresponding to KoiVM flag bitmasks, such as `FL_OVERFLOW`, `FL_CARRY`, `FL_ZERO`, `FL_SIGN`, `FL_UNSIGNED`, and behavioral flags [src/OldRod.Core/CodeGen/VmHelper.cs:28-35](). These fields are initialized dynamically during module injection.
- **`UpdateFL` Overloads**: Provides 32-bit [src/OldRod.Core/CodeGen/VmHelper.cs:42-55]() and 64-bit [src/OldRod.Core/CodeGen/VmHelper.cs:57-70]() implementations that evaluate operation inputs (`op1`, `op2`), raw arithmetic results (`flResult`), and final stored values (`result`) against sign masks. They update the reference flag byte (`ref byte fl`) using a bitwise mask (`byte mask`).
- **`ConvertToVmType`**: Normalizes arbitrary .NET objects and primitive types into KoiVM-compatible representations (such as unsigned variants) [src/OldRod.Core/CodeGen/VmHelper.cs:72-116]().

```mermaid
graph TD
    sub5["VmHelper Class"]
    sub5 -->|Contains| sub6["UpdateFL32"]
    sub5 -->|Contains| sub7["UpdateFL64"]
    sub5 -->|Contains| sub8["ConvertToVmType"]
```
Sources: `src/OldRod.Core/CodeGen/VmHelper.cs`

---

## Cloning and Injection via `VmHelperGenerator`

To make the flag emulation logic available within the target recompiled assembly, `VmHelperGenerator` [src/OldRod.Core/CodeGen/VmHelperGenerator.cs:25-77]() extracts and injects the `VmHelper` type into the target module.

### Injection Workflow

1. **Extraction**: The static constructor of `VmHelperGenerator` loads the reference assembly containing `VmHelper` and retrieves its `TypeDefinition` [src/OldRod.Core/CodeGen/VmHelperGenerator.cs:29-33]().
2. **Member Cloning**: `ImportFlagHelper` uses AsmResolver's `MemberCloner` combined with a specialized `UseExistingCorlibReferenceImporter` to clone the `VmHelper` type while preserving existing corlib references [src/OldRod.Core/CodeGen/VmHelperGenerator.cs:35-43]().
3. **Static Constructor Initialization**: The static constructor (`.cctor`) of the cloned helper type is cleared and rewritten to dynamically populate the `FL_*` fields using the concrete flag values parsed from the virtual machine's constant metadata (`VMConstants`) [src/OldRod.Core/CodeGen/VmHelperGenerator.cs:45-60]().

```mermaid
graph TD
    VMHelperSource["VmHelper.Assembly"] -->|Load Module| VmHelperGen["VmHelperGenerator"]
    VmHelperGen -->|MemberCloner| ClonedType["Cloned TypeDefinition"]
    ClonedType -->|Rewrite .cctor| PopulatedFields["Populated Flag Fields from VMConstants"]
    PopulatedFields --> TargetModule["Target ModuleDefinition"]
```
Sources: `src/OldRod.Core/CodeGen/VmHelperGenerator.cs`, `src/OldRod.Core/CodeGen/VmHelper.cs`

---

## Emitting Flag-Affecting Expressions

When compiling operations that modify processor flags (e.g., additions, subtractions, bitwise shifts), `CodeGenerationContext` exposes builder methods that wrap instructions with intermediate variable assignments and calls to `UpdateFL`.

### Unary and Binary Flag Emulation

`CodeGenerationContext` maintains temporary local variables (`__arg0`, `__arg1`, `__result`, and the target flag variable `_flagVariable`) to safely evaluate sub-expressions without corrupting the evaluation stack [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:32-52]().

- **`BuildFlagAffectingExpression32` (Unary)**: Evaluates a single argument, stores it in `__arg0`, executes the operator, stores the result in `__result`, invokes `UpdateFL`, and optionally pushes `__result` back onto the evaluation stack [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:116-152]().
- **`BuildFlagAffectingExpression32` (Binary)**: Evaluates two arguments (`argument0`, `argument1`), stores them into temporary slots, computes the binary operation, invokes the appropriate `UpdateFL` overload with the supplied bitmask, and returns the instruction sequence [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:154-213]().

```mermaid
graph TD
    Start["Emit Flag Expression"] --> EvalArg["Evaluate Argument(s)"]
    EvalArg --> StoreTemp["Store in __arg0 / __arg1"]
    StoreTemp --> ExecOp["Execute Operator & Store in __result"]
    ExecOp --> CallUpdateFL["Call VmHelper.UpdateFL"]
    CallUpdateFL --> PushRes["Push __result (Optional)"]
```
Sources: `src/OldRod.Core/CodeGen/CodeGenerationContext.cs`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/Recompiler.md](doc/Recompiler.md)
- [doc/example-config.json](doc/example-config.json)
- [doc/index.md](doc/index.md)
- [src/OldRod.Core/Architecture/ILOperandType.cs](src/OldRod.Core/Architecture/ILOperandType.cs)
- [src/OldRod.Core/Architecture/VMCalls.cs](src/OldRod.Core/Architecture/VMCalls.cs)
- [src/OldRod.Core/Architecture/VMType.cs](src/OldRod.Core/Architecture/VMType.cs)
- [src/OldRod.Core/CodeGen/VmHelper.cs](src/OldRod.Core/CodeGen/VmHelper.cs)
- [src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs](src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs)
- [src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs](src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs)
- [src/OldRod.Core/Utilities.cs](src/OldRod.Core/Utilities.cs)
- [src/OldRod/Json/ConstantsConfiguration.cs](src/OldRod/Json/ConstantsConfiguration.cs)

</details>



## Purpose and Scope
This page provides precise technical definitions for key terms, data structures, abstractions, and external dependencies used within KoiVM and the Project OldRod codebase. Each entry details the core concept, its role within the devirtualisation architecture, and points directly to relevant code implementations and configuration files.

---

## 1. Devirtualisation
**Definition:** The automated process of analyzing a virtualised program (protected by a custom bytecode interpreter like KoiVM) and transforming its virtual instruction stream back into standard .NET Common Intermediate Language (CIL). OldRod achieves this without relying on pattern matching per CIL instruction, instead utilizing symbolic execution, abstract interpretation, intermediate AST representations, and type inference [README.md:5-58, doc/index.md:1-27].

---

## 2. `#Koi` Stream
**Definition:** A custom .NET metadata stream injected by KoiVM into the Portable Executable (PE) headers of protected assemblies. It contains the encrypted or serialized bytecode, function headers, exception handler tables, and VM constants (`VMConstants`). 

* **Code Pointer:** [`src/OldRod/Json/ConstantsConfiguration.cs:1-145`]() (and related stream parsing services in `OldRod.Core`).
* **Sources:** [`README.md:23-30`]()

---

## 3. `VMEntry`
**Definition:** The entry point type and associated helper methods injected by KoiVM into the target assembly. It initializes the virtual machine state, decodes runtime entry keys, and dispatches execution from native CIL stubs into the virtualised handler loop.

* **Sources:** [`README.md:23-26`]()

---

## 4. Export ID
**Definition:** An integer identifier assigned to each virtualised method exposed by the VM. During VM method detection, OldRod maps these export IDs to physical methods within the .NET metadata module, enabling selective devirtualisation via command-line filters (`--only-export` / `--ignore-export`).

* **Sources:** [`README.md:89-91`]()

---

## 5. Exit Key
**Definition:** A cryptographic or arithmetic key used by KoiVM to obfuscate or protect bytecode jumps and function exits. OldRod's disassembly and inference engine features brute-force routines and symbolic evaluation to recover exit keys during the VM Code Recovery stage.

* **Code Pointer:** [`src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:30-34`]()
* **Sources:** [`README.md:88`]()

---

## 6. SMC Trampoline
**Definition:** Self-Modifying Code (SMC) trampolines are dynamic decryption or dispatch stubs generated by KoiVM to protect method bodies or decrypt blocks on the fly. OldRod's inference disassembler detects these trampolines to trace control flow accurately.

* **Sources:** [`README.md:88`]()

---

## 7. `VCALL`
**Definition:** A virtual machine call instruction (`VMCalls`) representing complex operations that cannot be expressed as simple arithmetic or memory loads/stores (e.g., boxing/unboxing, object instantiation via `ECALL`, field access `LDFLD`/`STFLD`, token resolution, exceptions, and `LOCALLOC`) [src/OldRod.Core/Architecture/VMCalls.cs:19-40].

* **Code Pointer:** [`src/OldRod.Core/Architecture/VMCalls.cs:19-40`]()
* **Sources:** [`doc/example-config.json:100-118`]()

---

## 8. `ECALL`
**Definition:** External call sub-operations dispatched under a `VCALL` (such as regular method calls, virtual calls, new object creation, and constrained call virtuals) used to interact with the external .NET runtime environment [src/OldRod.Core/Json/ConstantsConfiguration.cs:119-124].

* **Code Pointer:** [`src/OldRod.Core/Json/ConstantsConfiguration.cs:119-124`]()
* **Sources:** [`doc/example-config.json:119-124`]()

---

## 9. Symbolic Value
**Definition:** An abstract representation of data during abstract interpretation and data flow analysis. Rather than storing concrete runtime values, `SymbolicValue` tracks expressions, operations, and dependencies across instructions to build the Intermediate Language Abstract Syntax Tree (IL AST).

* **Sources:** [`src/OldRod.Core/Disassembly/DataFlow/RegisterState.cs:23-37`]()

---

## 10. Program State
**Definition:** The complete captured state of the virtual machine at any given instruction pointer (`IP`) during disassembly. It encapsulates the instruction pointer, current key, stack state (`StackState`), register state (`RegisterState`), and exception handling frames (`EHStack`) [src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:22-52].

* **Code Pointer:** [`src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:22-52`]()
* **Sources:** [`src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:1-86`]()

---

## 11. EH Frame
**Definition:** Exception Handling frame (`EHFrame`) pushed onto the VM's execution stack (`EHStack`) to track active `try`, `catch`, `filter`, `fault`, and `finally` regions during control flow recovery.

* **Code Pointer:** [`src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:48-51`]()
* **Sources:** [`src/OldRod.Core/Disassembly/DataFlow/ProgramState.cs:48-51`]()

---

## 12. Pseudo-Opcode
**Definition:** High-level synthetic opcodes prefixed with `__` that are introduced during simplification and AST translation phases to represent complex expressions or compiler-generated constructs without a direct 1:1 hardware/VM mapping.

* **Sources:** [`src/OldRod/Json/ConstantsConfiguration.cs:67-73`]()

---

## 13. FL Register
**Definition:** The flags register (`VMRegisters.fl`) within KoiVM that tracks arithmetic status flags such as overflow, carry, zero, sign, and unsigned behaviors [src/OldRod.Core/CodeGen/VmHelper.cs:28-36, src/OldRod/Json/ConstantsConfiguration.cs:91-99].

* **Code Pointer:** [`src/OldRod.Core/CodeGen/VmHelper.cs:28-36`]()
* **Sources:** [`src/OldRod.Core/CodeGen/VmHelper.cs:28-36`]()

---

## 14. Salvage Mode
**Definition:** An error-handling and recovery mode enabled via CLI (`--salvage`) that forces the devirtualiser to bypass non-fatal disassembly or AST building errors and attempt to recover partial methods and produce output binaries [README.md:91].

* **Sources:** [`README.md:91`]()

---

## 15. Frame Layout
**Definition:** The structural arrangement of local variables, parameters, and evaluation stack slots within a virtualised method's stack frame. OldRod's frame layout detectors analyze stack accesses relative to base pointers (`bp`) and stack pointers (`sp`) to reconstruct local variable slots.

* **Sources:** [`doc/index.md:1-27`]()

---

## 16. IL AST
**Definition:** The Intermediate Language Abstract Syntax Tree. A custom intermediate representation that eliminates raw stack and register references from disassembled VM code, replacing them with typed variables, assignments, and hierarchical expressions [doc/Recompiler.md:35-79].

* **Sources:** [`doc/Recompiler.md:35-79`]()

---

## 17. CIL AST
**Definition:** The Common Intermediate Language Abstract Syntax Tree. The secondary AST layer derived from the IL AST where expressions are mapped closer to .NET CIL semantics, enabling type inference, box/unbox minimization, and insertion of explicit type conversions [doc/Recompiler.md:95-116].

* **Sources:** [`doc/Recompiler.md:95-116`]()

---

## 18. Rivers
**Definition:** An external graph analysis library developed by Washi1337 used extensively throughout OldRod for constructing and manipulating Control Flow Graphs (CFGs) and basic block relationships.

* **Sources:** [`README.md:41-44`]()

---

## 19. AsmResolver
**Definition:** An open-source .NET assembly inspection, editing, and writing library (`Washi1337/AsmResolver`) that serves as the foundation for reading PE headers, parsing metadata streams, modifying method bodies, and serialising recompiled CIL back to disk.

* **Sources:** [`README.md:40-44`]()

---

### Architectural Glossary Mapping Diagram

```mermaid
graph TD
    PE["Protected PE Header"] --> KoiStream["#Koi Stream"]
    KoiStream --> Constants["VMConstants"]
    Constants --> Disassembler["Disassembly & Inference Engine"]
    Disassembler --> CFG["Control Flow Graph (Rivers)"]
    CFG --> ILAST["IL AST"]
    ILAST --> CILAST["CIL AST"]
    CILAST --> AsmResolver["AsmResolver (Code Generation)"]
```
*Sources: [`README.md:40-44`]()*, [`doc/index.md:1-27`]()