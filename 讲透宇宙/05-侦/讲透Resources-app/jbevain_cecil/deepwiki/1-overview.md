<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.nuspec](Mono.Cecil.nuspec)
- [Mono.Cecil/AssemblyInfo.cs](Mono.Cecil/AssemblyInfo.cs)
- [ProjectInfo.cs](ProjectInfo.cs)
- [Test/Mono.Cecil.Tests/AssemblyInfo.cs](Test/Mono.Cecil.Tests/AssemblyInfo.cs)
- [rocks/Mono.Cecil.Rocks/AssemblyInfo.cs](rocks/Mono.Cecil.Rocks/AssemblyInfo.cs)
- [symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs](symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs)
- [symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs](symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs)

</details>



This document provides a comprehensive introduction to Mono.Cecil, its purpose as a .NET assembly manipulation library, and an overview of its core architectural systems. For detailed information about specific subsystems, see [Core Architecture](#2), [Working with Code](#3), [Debug Information](#4), and [Project Structure](#5).

## Purpose and Scope

Mono.Cecil is a library for generating and inspecting programs and libraries in the ECMA Common Intermediate Language (CIL) format. It enables developers to load existing managed assemblies, browse contained types, modify them programmatically, and save the modified assemblies back to disk. Cecil provides full support for generics and multiple debugging symbol formats.

The library serves as a foundation for tools that need to analyze, transform, or generate .NET assemblies without requiring the full .NET runtime or reflection system.

## Core Functionality

Mono.Cecil operates on .NET assemblies by providing a complete object model for the Portable Executable (PE) format and ECMA-335 metadata specification. The library can:

- **Read and Write Assemblies**: Load .NET assemblies from disk or streams and write modified versions back
- **Navigate Type Systems**: Browse types, methods, fields, properties, and events with full metadata access
- **Manipulate IL Code**: Read, modify, and generate Common Intermediate Language instructions
- **Handle Debug Information**: Process multiple debug symbol formats including Windows PDB, Mono MDB, and Portable PDB
- **Resolve Dependencies**: Locate and load referenced assemblies and resolve type references across assembly boundaries

## System Architecture Overview

The following diagram illustrates the major subsystems and their relationships within Mono.Cecil:

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Assembly_Processing" ["Assembly Processing Layer"]
        ModuleDefinition["ModuleDefinition"]
        AssemblyReader["AssemblyReader"]
        AssemblyWriter["AssemblyWriter"]
    end
    
    subgraph "PE_Layer" ["PE File Format Layer"]
        ImageReader["ImageReader"]
        ImageWriter["ImageWriter"]
        Image["Image"]
    end
    
    subgraph "Type_System" ["Type System"]
        TypeDefinition["TypeDefinition"]
        MethodDefinition["MethodDefinition"]
        FieldDefinition["FieldDefinition"]
        MetadataSystem["MetadataSystem"]
    end
    
    subgraph "CIL_Processing" ["CIL Processing"]
        MethodBody["MethodBody"]
        CodeReader["CodeReader"]
        CodeWriter["CodeWriter"]
        ILProcessor["ILProcessor"]
    end
    
    subgraph "Resolution" ["Import and Resolution"]
        MetadataResolver["MetadataResolver"]
        AssemblyResolver["AssemblyResolver"]
        MetadataImporter["MetadataImporter"]
        ReflectionImporter["ReflectionImporter"]
    end
    
    subgraph "Debug_Info" ["Debug Information"]
        ISymbolReader["ISymbolReader"]
        NativePdbReader["NativePdbReader"]
        MdbReader["MdbReader"]
        PortablePdbReader["PortablePdbReader"]
    end
    
    AssemblyReader --> ImageReader
    ImageReader --> Image
    Image --> ModuleDefinition
    ModuleDefinition --> MetadataSystem
    MetadataSystem --> TypeDefinition
    TypeDefinition --> MethodDefinition
    MethodDefinition --> MethodBody
    MethodBody --> CodeReader
    
    ModuleDefinition --> MetadataResolver
    ModuleDefinition --> MetadataImporter
    ModuleDefinition --> ReflectionImporter
    MetadataResolver --> AssemblyResolver
    
    ModuleDefinition --> ISymbolReader
    ISymbolReader --> NativePdbReader
    ISymbolReader --> MdbReader
    ISymbolReader --> PortablePdbReader
    
    ModuleDefinition --> AssemblyWriter
    AssemblyWriter --> ImageWriter
    CodeWriter --> ImageWriter
    MethodBody --> ILProcessor
```

Sources: [Mono.Cecil.nuspec:12-13]()

**Assembly Processing Pipeline**

```mermaid
flowchart TD
    Assembly_File["Assembly File (.dll/.exe)"] --> ImageReader["ImageReader"]
    ImageReader --> Parse_PE["Parse PE Headers"]
    Parse_PE --> Parse_CLI["Parse CLI Header"]
    Parse_CLI --> Parse_Metadata["Parse Metadata Tables"]
    Parse_Metadata --> Image_Object["Image"]
    
    Image_Object --> ModuleReader_CreateModule["ModuleReader.CreateModule()"]
    ModuleReader_CreateModule --> Reading_Mode{"Reading Mode?"}
    Reading_Mode -->|"Immediate"| ImmediateModuleReader["ImmediateModuleReader"]
    Reading_Mode -->|"Deferred"| DeferredModuleReader["DeferredModuleReader"]
    
    ImmediateModuleReader --> MetadataReader["MetadataReader"]
    DeferredModuleReader --> MetadataReader
    MetadataReader --> Parse_Types["Parse Types, Methods, Fields"]
    MetadataReader --> Parse_Attributes["Parse Custom Attributes"]
    
    Parse_Types --> ModuleDefinition["ModuleDefinition"]
    Parse_Attributes --> ModuleDefinition
    
    ModuleDefinition --> Type_System_Access["Type System Access"]
    ModuleDefinition --> Method_Body_Access["Method Body Access"]
    ModuleDefinition --> Debug_Info_Access["Debug Info Access"]
    
    Method_Body_Access --> CodeReader["CodeReader"]
    Debug_Info_Access --> Symbol_Readers["Symbol Readers"]
    
    ModuleDefinition --> AssemblyWriter["AssemblyWriter"]
    AssemblyWriter --> MetadataBuilder["MetadataBuilder"]
    MetadataBuilder --> Build_Heaps["Build Heaps & Tables"]
    Build_Heaps --> ImageWriter["ImageWriter"]
    ImageWriter --> Output_Assembly["Output Assembly"]
```

Sources: [Mono.Cecil.nuspec:12-13]()

## Library Distribution

Mono.Cecil is distributed as a NuGet package containing multiple assemblies targeting .NET Framework 4.0 and .NET Standard 2.0:

| Assembly | Purpose |
|----------|---------|
| `Mono.Cecil.dll` | Core assembly manipulation functionality |
| `Mono.Cecil.Rocks.dll` | Extension methods and utility functions |
| `Mono.Cecil.Pdb.dll` | Windows PDB debug symbol support |
| `Mono.Cecil.Mdb.dll` | Mono MDB debug symbol support |

The current version is 0.11.6.0, authored by Jb Evain and distributed under the MIT license. The library supports both immediate and deferred loading modes to optimize memory usage and performance based on use case requirements.

Sources: [Mono.Cecil.nuspec:4-5,12-13,22-40](), [ProjectInfo.cs:18-20](), [Mono.Cecil/AssemblyInfo.cs:15](), [rocks/Mono.Cecil.Rocks/AssemblyInfo.cs:14](), [symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs:14](), [symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs:14]()

## Key Design Principles

Mono.Cecil follows several architectural principles:

- **Lazy Loading**: Metadata can be loaded on-demand to reduce memory footprint
- **Extensibility**: Plugin architecture for symbol readers and custom processing
- **Format Compliance**: Full adherence to ECMA-335 and PE format specifications  
- **Cross-Platform**: Works across different .NET implementations and operating systems
- **Performance**: Optimized for both memory usage and processing speed

The library abstracts the complexity of the PE file format and metadata tables while providing a clean, strongly-typed API for assembly manipulation tasks.

Sources: [Mono.Cecil.nuspec:12-13,15]()

---

