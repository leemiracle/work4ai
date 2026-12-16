<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 3 Devirtualisation Pipeline · fetched 2026-11-16 -->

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

