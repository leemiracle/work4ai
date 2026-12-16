<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 6 Processing Layers · fetched 2026-11-16 -->

# Processing Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs)
- [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs)
- [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs](Cpp2IL.Core/Utils/AttributeInjectionUtils.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



Processing layers are a fundamental component in Cpp2IL's analysis pipeline. They represent discrete phases of code analysis that transform IL2CPP compiled binaries into enriched metadata and understandable .NET structures. Each layer performs a specific task in the reverse engineering process, building upon the `ApplicationAnalysisContext` populated during the initial load [Cpp2IL.Core/Cpp2IlApi.cs:130-134]().

## Overview

The processing layer system provides a modular approach to IL2CPP analysis. It operates on the analysis context hierarchy (Assemblies, Types, Methods) to inject metadata, resolve cross-references, and handle architecture-specific artifacts.

1.  **Progressive Refinement**: Layers add information like call graphs and attributes.
2.  **Isolation**: Specific concerns (like native method detection) are kept in separate classes.
3.  **Extensibility**: New analysis techniques can be added via the plugin system.

**Analysis Pipeline Mapping**
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["ApplicationAnalysisContext"]
        B["AssemblyAnalysisContext"]
        C["TypeAnalysisContext"]
        D["MethodAnalysisContext"]
    end

    A -->|"Contains"| B
    B -->|"Contains"| C
    C -->|"Contains"| D

    subgraph "Natural Language Pipeline"
        P1["PreProcess Phase"]
        P2["Process Phase"]
    end

    D --> P1
    P1 -->|"Layer Registration List"| P2
    
    subgraph "System Processing Layers"
        L1["CallAnalysisProcessingLayer"]
        L2["NativeMethodDetectionProcessingLayer"]
        L3["AttributeInjectorProcessingLayer"]
    end

    P2 --> L1 & L2 & L3
    
    L1 -->|"Injects"| CA["Call Analysis Attributes"]
    L2 -->|"Creates"| NM["NativeMethodAnalysisContext"]
    L3 -->|"Parses"| CAB["Custom Attribute Blobs"]
```
Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-28](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-18](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:19-20]()

## Two-Pass Architecture

Processing layers are executed in a two-pass system managed by the core engine:

1.  **Pre-processing phase**: Layers can implement `PreProcess` to inspect the environment and potentially modify the list of layers that will run (e.g., adding dependencies or removing redundant layers).
2.  **Main processing phase**: Layers implement `Process` to perform the actual analysis. This often involves iterating over all `MethodAnalysisContext` objects in the `ApplicationAnalysisContext` [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:25-28]().

**Execution Lifecycle**
```mermaid
sequenceDiagram
    participant PC as "Processing Controller"
    participant Layer as "Cpp2IlProcessingLayer"
    participant AppCtx as "ApplicationAnalysisContext"
    
    PC->>Layer: PreProcess(appCtx, layerList)
    Note over Layer: Can add/remove layers from list
    
    loop For each Layer in list
        PC->>Layer: Process(appCtx, progressCallback)
        Layer->>AppCtx: Access Methods/Types
        Layer->>AppCtx: Inject Metadata/Attributes
    end
```
Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-28](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-51]()

## Key Processing Components

### Call Analysis
The `CallAnalysisProcessingLayer` is responsible for reconstructing the relationship between methods. It uses the `InstructionSet` to get ISIL (Instruction Set Independent Language) for each method [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:72-73]() and identifies `OpCode.Call` or `OpCode.CallVoid` instructions [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:94-99](). It injects attributes such as `CallsAttribute`, `CalledByAttribute`, and `CallerCountAttribute` into the generated metadata [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:32-44]().

For details, see [Call Analysis](#6.1).

### Attribute Injection
Attributes in IL2CPP are stored in complex metadata structures (or generated by code in older versions). The `AttributeInjectorProcessingLayer` handles the injection of technical metadata such as `FieldOffsetAttribute`, `AddressAttribute`, and `TokenAttribute`. It uses `AttributeInjectionUtils` to create the necessary `InjectedTypeAnalysisContext` and `InjectedMethodAnalysisContext` to represent these attributes across all assemblies.

For details, see [Attribute Injection](#6.2).

## System and Generic Resolution
During processing, layers frequently need to resolve types to their context. `SystemTypesContext` provides a central cache for core types (like `System.Object` or `System.Int32`), while `AttributeInjectionUtils` facilitates the application of `AttributeUsageAttribute` to injected types to ensure they are valid for the .NET runtime [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:92-110]().

**Metadata Injection Logic**
```mermaid
flowchart LR
    subgraph "Injection API"
        A1["appContext.InjectTypeIntoAllAssemblies"] -->|"Creates"| A2["MultiAssemblyInjectedType"]
        A2 -->|"InjectConstructor"| A3["InjectedMethodAnalysisContext"]
        A2 -->|"InjectFieldToAllAssemblies"| A4["InjectedFieldAnalysisContext"]
    end

    subgraph "Metadata Space"
        B1["AttributeInjectionUtils.AddZeroParameterAttribute"] -->|"Uses"| B2["AnalyzedCustomAttribute"]
        B2 -->|"Added to"| B3["MethodAnalysisContext.CustomAttributes"]
    end
```
Sources: [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:18-35](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:112-118]()

## Standard Processing Layers

| Layer ID | Class Name | Primary Role |
| :--- | :--- | :--- |
| `callanalyzer` | `CallAnalysisProcessingLayer` | Populates `Calls` and `CalledBy` metadata via ISIL analysis [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:18](). |
| `nativemethoddetector` | `NativeMethodDetectionProcessingLayer` | Identifies calls to addresses without metadata and creates `NativeMethodAnalysisContext` [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:16](). |
| `attributeinjector` | `AttributeInjectorProcessingLayer` | Parses custom attribute blobs and applies technical metadata (RVA, Token, Offset) [README.md:42-44](). |

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-18](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-16](), [README.md:42-44]()

## Native and Injected Contexts
Not all code in the analysis comes from the IL2CPP metadata. Layers can "inject" new entities:
*   **Native Methods**: Discovered by `NativeMethodDetectionProcessingLayer` when a call target exists in the binary but not in the metadata. It creates a `NativeMethodAnalysisContext` under a synthetic `CppNativeMethods` type [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:40-50]().
*   **Injected Types/Methods**: Created by `AttributeInjectionUtils` to represent synthetic metadata or Cpp2IL-specific markers, such as `DeduplicatedMethodAttribute` [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:34]().

**Context Specialization**
```mermaid
classDiagram
    class MethodAnalysisContext {
        <<abstract>>
        +ulong UnderlyingPointer
        +AnalyzeCustomAttributeData()
    }
    class NativeMethodAnalysisContext {
        +NativeMethodAnalysisContext(TypeAnalysisContext, address, isVoid)
    }
    class InjectedMethodAnalysisContext {
        +bool IsInjected = true
    }

    MethodAnalysisContext <|-- NativeMethodAnalysisContext
    MethodAnalysisContext <|-- InjectedMethodAnalysisContext
```
Sources: [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:45-48](), [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:63-69](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:18-23]()

---

