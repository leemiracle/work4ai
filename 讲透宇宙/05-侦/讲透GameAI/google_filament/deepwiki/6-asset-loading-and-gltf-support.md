<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 6 Asset Loading and glTF Support · fetched 2026-11-12 -->

# Asset Loading and glTF Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/CMakeLists.txt
- android/filament-android/CMakeLists.txt
- android/filament-utils-android/CMakeLists.txt
- android/gltfio-android/CMakeLists.txt
- android/gltfio-android/src/main/cpp/AssetLoader.cpp
- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.h
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- libs/gltfio/CMakeLists.txt
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/ResourceLoader.cpp

</details>



This page documents the high-level architecture of the `gltfio` library, Filament's primary solution for loading and managing glTF 2.0 assets. The library abstracts the complexities of parsing glTF hierarchies, creating Filament entities, and managing the asynchronous loading of GPU resources like textures and vertex buffers.

For detailed information on specific subsystems, see the child pages:
- [glTF Asset Loading Pipeline](#6.1)
- [Resource Loading and Textures](#6.2)
- [Animation and Skinning](#6.3)

## Architecture Overview

The asset loading system is built around several key components that work together to transform glTF content into renderable Filament objects.

### System Interaction Diagram

This diagram maps the natural language concepts of "Loading" and "Assets" to the specific code entities found in the `gltfio` library.

```mermaid
graph TD
    subgraph "Loading Logic"
        AssetLoader["AssetLoader<br/>(libs/gltfio/src/AssetLoader.cpp)"]
        ResourceLoader["ResourceLoader<br/>(libs/gltfio/src/ResourceLoader.cpp)"]
    end
    
    subgraph "Data Containers"
        FilamentAsset["FilamentAsset / FFilamentAsset<br/>(libs/gltfio/src/FFilamentAsset.h)"]
        FilamentInstance["FilamentInstance / FFilamentInstance<br/>(libs/gltfio/src/FFilamentInstance.h)"]
    end
    
    subgraph "Filament Engine Space"
        Engine["filament::Engine"]
        Entity["utils::Entity"]
        VB["filament::VertexBuffer"]
        IB["filament::IndexBuffer"]
    end

    AssetLoader -->|"creates"| FilamentAsset
    FilamentAsset -->|"contains"| FilamentInstance
    ResourceLoader -->|"populates"| FilamentAsset
    FilamentAsset -->|"owns"| Entity
    FilamentAsset -->|"owns"| VB
    FilamentAsset -->|"owns"| IB
    ResourceLoader -->|"interacts with"| Engine
```

Sources: [libs/gltfio/include/gltfio/AssetLoader.h:89-152](), [libs/gltfio/include/gltfio/FilamentAsset.h:41-58](), [libs/gltfio/include/gltfio/ResourceLoader.h:55-67]()

## Core Components

### AssetLoader
`AssetLoader` is the entry point for the pipeline. It parses the glTF JSON or GLB blob using the `cgltf` library and creates the initial entity hierarchy in Filament's `TransformManager`. It also sets up empty `VertexBuffer` and `IndexBuffer` objects to be filled later.

For details on the two-phase loading process and instance management, see [glTF Asset Loading Pipeline](#6.1).

Sources: [libs/gltfio/src/AssetLoader.cpp:255-356](), [libs/gltfio/include/gltfio/AssetLoader.h:174-180]()

### ResourceLoader
`ResourceLoader` handles the heavy lifting of resource management. It is responsible for fetching external URI data, decoding images via `TextureProvider` plugins (like STB, KTX2, or WebP), and uploading vertex data to the GPU. It also handles tangent space computation and Draco mesh decompression.

For details on URI caching, texture providers, and asynchronous loading, see [Resource Loading and Textures](#6.2).

Sources: [libs/gltfio/src/ResourceLoader.cpp:82-114](), [libs/gltfio/include/gltfio/ResourceLoader.h:68-162]()

### FilamentAsset and FilamentInstance
A `FilamentAsset` represents the shared resources of a glTF file (buffers, textures, materials). A `FilamentInstance` represents a specific occurrence of that asset in the scene, with its own set of `Entity` handles and `Transform` components. This separation allows for efficient memory usage when rendering many instances of the same model.

Sources: [libs/gltfio/src/FFilamentAsset.h:107-201](), [libs/gltfio/src/FilamentInstance.cpp:33-100]()

### Animator
The `Animator` system manages glTF animations and skinning. It samples animation channels to update `TransformManager` components and computes bone matrices for GPU-skinned meshes.

For details on skeletal animation and morph targets, see [Animation and Skinning](#6.3).

Sources: [libs/gltfio/src/Animator.cpp:188-215](), [libs/gltfio/include/gltfio/Animator.h:37-100]()

## Asset Data Flow

The following diagram illustrates how data flows from a raw glTF file into the Filament engine components.

```mermaid
sequenceDiagram
    participant GLTF as "glTF/GLB Source"
    participant AL as "AssetLoader"
    participant FA as "FilamentAsset"
    participant RL as "ResourceLoader"
    participant FE as "Filament Engine"

    GLTF->>AL: bytes + size
    AL->>AL: cgltf_parse()
    AL->>FE: Create Entities
    AL->>FA: Construct(Entities, Empty Buffers)
    FA-->>RL: getResourceUris()
    RL->>GLTF: Fetch Buffers/Images
    RL->>FE: VertexBuffer::setBuffer()
    RL->>FE: Texture::Builder::build()
    RL->>FA: Apply Material Bindings
```

Sources: [libs/gltfio/src/AssetLoader.cpp:255-356](), [libs/gltfio/src/ResourceLoader.cpp:524-624](), [libs/gltfio/src/FilamentAsset.cpp:107-159]()

## Resource and Material Management

`gltfio` uses a flexible material system. Depending on the `MaterialProvider` used during `AssetLoader` creation, it can either use "Ubershaders" (precompiled materials covering common glTF features) or "JIT Shaders" (materials generated on the fly for specific glTF configurations).

| Component | File Path | Role |
| :--- | :--- | :--- |
| `UbershaderProvider` | [libs/gltfio/src/UbershaderProvider.cpp]() | Manages precompiled `.filamat` ubershaders. |
| `MaterialInstanceCache` | [libs/gltfio/src/AssetLoader.cpp:184-245]() | Caches and shares material instances across primitives. |
| `MeshCache` | [libs/gltfio/src/FFilamentAsset.h:89-105]() | Shares `VertexBuffer` and `IndexBuffer` objects across nodes. |

Sources: [libs/gltfio/include/gltfio/AssetLoader.h:62-86](), [libs/gltfio/src/AssetLoader.cpp:184-245]()

## Progressive Reveal

`FilamentAsset` supports a "progressive reveal" feature through `popRenderable()`. As `ResourceLoader` completes the asynchronous loading of textures and buffers, entities become "ready" and can be added to the `filament::Scene` one by one.

Sources: [libs/gltfio/include/gltfio/FilamentAsset.h:147-158](), [libs/gltfio/src/FilamentAsset.cpp:324-326]()

---

