<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 7 Code Generation and SDK Tools · fetched 2026-11-16 -->

# Code Generation and SDK Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in](UE4SS/include/SDKGenerator/BuiltinSDKBackend.hpp.in)
- [UE4SS/include/SDKGenerator/Common.hpp](UE4SS/include/SDKGenerator/Common.hpp)
- [UE4SS/include/SDKGenerator/SDKGenerator.hpp](UE4SS/include/SDKGenerator/SDKGenerator.hpp)
- [UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp](UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp)
- [UE4SS/src/SDKGenerator/Common.cpp](UE4SS/src/SDKGenerator/Common.cpp)
- [UE4SS/src/SDKGenerator/SDKGenerator.cpp](UE4SS/src/SDKGenerator/SDKGenerator.cpp)
- [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp](UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp)
- [assets/UE4SS_SDK_Backends/UE4SS.json](assets/UE4SS_SDK_Backends/UE4SS.json)
- [docs/feature-overview/sdk-generator.md](docs/feature-overview/sdk-generator.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the build-time and runtime code generation systems that enable UE4SS to support multiple Unreal Engine versions and provide powerful development tools for modders. The system is split into two primary operational domains:

1.  **Build-Time Code Generation (UVTD)**: Processes PDB debug symbols during the build pipeline to generate version-specific wrapper code and structural layouts (`RC::UVTD`).
2.  **Runtime Code Generation**: Operates while attached to a live game process to inspect reflection data, construct C++ SDK headers (`RC::UEGenerator::UEHeaderGenerator`), and export unversioned property maps (`RC::USMapGenerator`).

For deep technical details, refer to the child pages:
*   SDK Header Generation: see [SDK Header Generation System](#7.1)
*   Property Mapping (.usmap and JMap): see [USMap and JMap Generators](#7.2)
*   PDB Analysis and VTable Dumping Pipeline: see [UVTD - PDB Analysis and VTable Dumping](#7.3)

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-46](), [UVTD/src/UVTD.cpp:34-127]()

## Architecture Overview

The following diagram maps natural language descriptions of the code generation subsystems to their corresponding code entities in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        BuildTimeAnalysis["Build-Time PDB Analysis"]
        RuntimeSDKGen["Runtime SDK Header Generation"]
        PropertyMapping["Unversioned Property Mapping"]
    end
    
    subgraph "Code Entity Space"
        UVTDMain["RC::UVTD::main()<br/>UVTD/src/UVTD.cpp"]
        UEHeaderGen["RC::UEGenerator::UEHeaderGenerator<br/>UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp"]
        USMapGen["RC::USMapGenerator<br/>UE4SS/src/USMapGenerator/Generator.cpp"]
    end
    
    BuildTimeAnalysis --> UVTDMain
    RuntimeSDKGen --> UEHeaderGen
    PropertyMapping --> USMapGen
```

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-46](), [UVTD/src/UVTD.cpp:34-127]()

## 7.1 SDK Header Generation System

The runtime SDK header generator (`UEHeaderGenerator`) iterates through live `UPackage` and reflection instances within a running Unreal Engine process [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:14-46](). It validates subtypes, structures, and properties to emit memory-accurate C++ headers complete with proper member offsets, padding, and type mappings [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:48-122]().

For comprehensive documentation on validation rules, backend configuration settings, and disk serialization, see [SDK Header Generation System](#7.1).

**Sources:** [UE4SS/src/SDKGenerator/UEHeaderGenerator.cpp:1-122](), [UE4SS/include/SDKGenerator/UEHeaderGenerator.hpp:1-50]()

## 7.2 USMap and JMap Generators

To support games utilizing unversioned property serialization, UE4SS includes property mapping generators [UE4SS/src/USMapGenerator/Generator.cpp:27-74](). The USMap generator converts reflection properties (`FProperty` subclasses) into `.usmap` layout files [UE4SS/src/USMapGenerator/Generator.cpp:76-206](). Alongside USMap, the JMap generator produces JSON-formatted reflection data structures for external analysis tools.

For details on property type translation and output structures, see [USMap and JMap Generators](#7.2).

**Sources:** [UE4SS/src/USMapGenerator/Generator.cpp:27-206]()

## 7.3 UVTD - PDB Analysis and VTable Dumping

The UnrealVTableDumper (UVTD) tool acts as the core build-time code generator. It ingests Program Database (`.pdb`) files, parses streams via `PDB::RawFile` and `PDB::TPIStream`, and resolves class definitions, virtual method tables, and bitfield alignments across multiple engine versions [UVTD/src/Symbols.cpp:181-233](), [UVTD/src/TypeContainer.cpp:56-147]().

For detailed breakdowns of individual dumpers, template generation, JSON configuration filters (`types_filter.json`, `pdbs_to_dump.json`), and layout INIs, see [UVTD - PDB Analysis and VTable Dumping](#7.3).

**Sources:** [UVTD/src/UVTD.cpp:34-127](), [UVTD/src/Symbols.cpp:181-233](), [UVTD/src/TypeContainer.cpp:56-147]()

---

