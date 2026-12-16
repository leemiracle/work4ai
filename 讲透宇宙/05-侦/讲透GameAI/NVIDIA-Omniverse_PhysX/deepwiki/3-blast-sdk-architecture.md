<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 3 Blast SDK Architecture · fetched 2026-11-12 -->

# Blast SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/globals/NvBlastGlobals.h
- blast/include/lowlevel/NvBlast.h
- blast/include/lowlevel/NvBlastTypes.h
- blast/include/toolkit/NvBlastTk.h

</details>



## Purpose and Scope

This page documents the three-tier architecture of the Blast SDK: the low-level C API, the high-level BlastTk toolkit, and the BlastExt extension system. It explains how these layers interact, their design principles, and the key data structures that form the foundation of Blast's destruction simulation capabilities.

For details on core simulation data structures, see [Core Concepts](#3.1). For information about creating destructible assets, see [Asset Authoring](#4). For API reference documentation on individual extensions, see [Blast Extensions API](#5).

---

## Architectural Overview

The Blast SDK implements a layered architecture with three distinct tiers, ranging from raw data manipulation to high-level object management and physics integration.

```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "BlastExt Extension Layer"
        ExtAuth["NvBlastExtAuthoring"]
        ExtAssetUtils["NvBlastExtAssetUtils"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtPx["NvBlastExtPx"]
        ExtShaders["NvBlastExtShaders"]
    end
    
    subgraph "BlastTk High-Level Toolkit"
        TkFramework["TkFramework"]
        TkAsset["TkAsset"]
        TkFamily["TkFamily"]
        TkActor["TkActor"]
        TkJoint["TkJoint"]
        TkGroup["TkGroup"]
    end
    
    subgraph "Blast Low-Level API"
        NvBlastAsset["NvBlastAsset"]
        NvBlastFamily["NvBlastFamily"]
        NvBlastActor["NvBlastActor"]
        Bonds["NvBlastBond"]
        Chunks["NvBlastChunk"]
    end
    
    App --> ExtAuth
    App --> ExtAssetUtils
    App --> ExtSer
    App --> ExtStress
    App --> ExtPx
    App --> ExtShaders
    App --> TkFramework
    
    ExtAuth --> TkAsset
    ExtAssetUtils --> NvBlastAsset
    ExtSer --> TkAsset
    ExtSer --> TkFamily
    ExtStress --> NvBlastActor
    ExtPx --> TkActor
    ExtShaders --> NvBlastActor
    
    TkFramework --> TkAsset
    TkFramework --> TkFamily
    TkAsset --> NvBlastAsset
    TkFamily --> NvBlastFamily
    TkActor --> NvBlastActor
    
    NvBlastFamily --> NvBlastActor
    NvBlastAsset --> NvBlastFamily
    NvBlastActor --> Bonds
    NvBlastActor --> Chunks
```

**Sources:** [blast/include/lowlevel/NvBlast.h:1-101](), [blast/include/toolkit/NvBlastTk.h:1-51](), [blast/include/lowlevel/NvBlastTypes.h:147-213]()

---

## Layer Responsibilities

| Layer | Purpose | Memory Management | API Style | Dependencies |
|-------|---------|-------------------|-----------|--------------|
| **Low-Level** | Core destruction logic, data structures | User-managed (In-place) | Pure C API | Minimal (NvFoundation) |
| **BlastTk** | High-level abstractions, object lifecycle | Automated (Global Allocator) | C++ Interfaces | Low-Level |
| **BlastExt** | Specialized functionality, integrations | Extension-specific | C++ and C | Low-Level, BlastTk |

**Sources:** [blast/include/lowlevel/NvBlast.h:101](), [blast/include/globals/NvBlastGlobals.h:42-80](), [blast/include/toolkit/NvBlastTk.h:43-49]()

---

## Low-Level API Layer

The low-level layer provides a pure C API designed for high performance and portability. It performs no internal memory allocations, requiring the user to provide memory blocks for all objects.

### Core Data Structures

The low-level API is built around three primary opaque types:

```mermaid
graph LR
    NvBlastAsset["NvBlastAsset<br/>(Immutable Template)"]
    NvBlastFamily["NvBlastFamily<br/>(Instance State)"]
    NvBlastActor["NvBlastActor<br/>(Active Fragment)"]
    
    AssetDesc["NvBlastAssetDesc"]
    ChunkDescs["NvBlastChunkDesc[]"]
    BondDescs["NvBlastBondDesc[]"]
    
    AssetDesc --> ChunkDescs
    AssetDesc --> BondDescs
    AssetDesc -->|"NvBlastCreateAsset()"| NvBlastAsset
    
    NvBlastAsset -->|"NvBlastAssetCreateFamily()"| NvBlastFamily
    NvBlastFamily -->|"NvBlastFamilyCreateFirstActor()"| NvBlastActor
    NvBlastActor -->|"NvBlastActorSplit()"| NvBlastActor
```

- **`NvBlastAsset`**: Contains the hierarchical and topological data (chunks and bonds). It is immutable once created [blast/include/lowlevel/NvBlast.h:101]().
- **`NvBlastFamily`**: Manages the state of a single instance of an asset, tracking which bonds are broken and which chunks are active [blast/include/lowlevel/NvBlast.h:148]().
- **`NvBlastActor`**: Represents a specific connected component within a family. When an actor is damaged, it may split into multiple new actors [blast/include/lowlevel/NvBlast.h:207]().

**Sources:** [blast/include/lowlevel/NvBlast.h:39-215](), [blast/include/lowlevel/NvBlastTypes.h:147-213]()

### Memory Management Pattern

The Low-Level API uses a specific pattern for memory allocation:
1. Call a `GetMemorySize` function (e.g., `NvBlastGetAssetMemorySize`) [blast/include/lowlevel/NvBlast.h:52]().
2. Allocate a 16-byte aligned block of that size.
3. Pass that memory to a `Create` function (e.g., `NvBlastCreateAsset`) [blast/include/lowlevel/NvBlast.h:101]().

---

## BlastTk High-Level Toolkit

BlastTk (Toolkit) provides a C++ object-oriented wrapper. It handles the complexities of the low-level API, such as memory management and event dispatching.

### Core Toolkit Objects

- **`TkFramework`**: The singleton manager for the toolkit [blast/include/toolkit/NvBlastTkFramework.h]().
- **`TkGroup`**: A processing container that allows for parallelizing destruction tasks across multiple actors [blast/include/toolkit/NvBlastTkGroup.h]().
- **`TkJoint`**: Manages logical constraints between actors, which can break based on destruction events [blast/include/toolkit/NvBlastTkJoint.h]().

**Sources:** [blast/include/toolkit/NvBlastTk.h:43-49]()

---

## BlastExt Extension System

Extensions provide high-level features that are not strictly part of the core destruction logic but are essential for a complete destruction system.

### Key Extensions

| Extension | Purpose |
|-----------|---------|
| **NvBlastExtAuthoring** | Tools for fracturing meshes and generating `NvBlastAsset` data [blast/include/extensions/authoring/NvBlastExtAuthoring.h](). |
| **NvBlastExtSerialization** | Universal serialization using Cap'n Proto for `.blast` files [blast/include/extensions/serialization/NvBlastExtSerialization.h](). |
| **NvBlastExtStress** | A stress solver to break bonds based on structural integrity and external forces. |
| **NvBlastExtShaders** | Damage shaders (Radial, Impact, etc.) that calculate how much health to remove from bonds [blast/include/extensions/shaders/NvBlastExtShaders.h](). |
| **NvBlastExtPx** | Integration with NVIDIA PhysX, mapping Blast actors to `PxRigidDynamic` bodies. |

**Sources:** [blast/include/globals/NvBlastGlobals.h:38-40]()

---

## Global Services

The SDK relies on a set of global callbacks for basic services, shared across all layers.

- **`NvBlastGlobalSetAllocatorCallback`**: Set the custom memory allocator used by BlastTk and Extensions [blast/include/globals/NvBlastGlobals.h:55]().
- **`NvBlastGlobalSetErrorCallback`**: Set the callback for error and warning logs [blast/include/globals/NvBlastGlobals.h:68]().
- **`NvBlastGlobalSetProfilerCallback`**: Enable performance profiling across the SDK [blast/include/globals/NvBlastGlobals.h:80]().

**Sources:** [blast/include/globals/NvBlastGlobals.h:42-82]()

---

## Architectural Evolution

For a detailed history of how this architecture has evolved, including API changes and feature additions, see [Changelog and Version History](#3.2).

---

