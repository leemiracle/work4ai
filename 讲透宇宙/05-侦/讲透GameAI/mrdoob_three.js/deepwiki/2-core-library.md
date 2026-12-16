<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 2 Core Library · fetched 2026-11-12 -->

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/webgl_geometry_colors.html
- src/core/BufferAttribute.js
- src/core/BufferGeometry.js
- src/core/GLBufferAttribute.js
- src/core/InstancedBufferAttribute.js
- src/core/InstancedBufferGeometry.js
- src/core/InstancedInterleavedBuffer.js
- src/core/InterleavedBuffer.js
- src/core/InterleavedBufferAttribute.js
- src/core/Object3D.js
- src/loaders/ObjectLoader.js
- src/renderers/webgl/WebGLAttributes.js
- test/unit/src/core/BufferAttribute.tests.js
- test/unit/src/core/BufferGeometry.tests.js
- test/unit/src/core/InterleavedBuffer.tests.js
- test/unit/src/core/Object3D.tests.js
- test/unit/src/loaders/BufferGeometryLoader.tests.js
- test/unit/src/loaders/ObjectLoader.tests.js
- test/unit/utils/qunit-utils.js

</details>



The Core Library forms the foundation of Three.js, providing fundamental classes, constants, math primitives, and the aggregation point for the entire engine. It encompasses the scene graph architecture, geometry and material systems, texture management, event handling, and essential mathematical operations.

For information about the rendering pipeline built on top of these core classes, see [Rendering Architecture](#3). For asset loading systems that create core objects from external formats, see [Asset Pipeline](#5).

## Architecture Overview

The Core Library is organized into several interconnected subsystems that transition from abstract mathematical concepts to concrete renderable objects. The library is aggregated in `src/Three.js`, which exports the core classes from `src/Three.Core.js` and the primary renderers [src/Three.js:1-10]().

### Code Entity Space Mapping – System to Core Classes

This diagram illustrates how the main conceptual systems in Three.js correspond to key classes and files within the codebase, bridging natural language domain concepts to primary JavaScript classes.

```mermaid
graph TD
    subgraph "CoreEntityMapping"
        SceneGraph["SceneGraph"] --- Object3D["Object3D"]
        GeometrySystem["GeometrySystem"] --- BufferGeometry["BufferGeometry"]
        MaterialSystem["MaterialSystem"] --- Material["Material"]
        MathLib["MathLibrary"] --- Vector3["Vector3"]
        EventSystem["EventSystem"] --- EventDispatcher["EventDispatcher"]
        SceneRoot["SceneRoot"] --- Scene["Scene"]
    end

    Scene -->|extends| Object3D
    Object3D -->|contains| BufferGeometry
    Object3D -->|contains| Material
    Object3D -.->|extends| EventDispatcher
    
    Object3D -->|transformsWith| Vector3
```

Sources: [src/Three.js:1-10](), [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

### Geometry & Material Code Mapping

This second system-to-code diagram maps the geometry and material storage domains directly to their concrete implementation classes and structural files.

```mermaid
graph TD
    subgraph "GeometryAndMaterialCodeSpace"
        GeoDomain["GeometryDataDomain"] --- BufferAttr["BufferAttribute"]
        MeshDomain["RenderableMeshDomain"] --- MeshClass["Mesh"]
        PBRDomain["PhysicallyBasedShading"] --- StandardMat["MeshStandardMaterial"]
        TexDomain["TextureSourceDomain"] --- TextureClass["Texture"]
    end

    MeshClass -->|references| BufferGeometry["BufferGeometry"]
    MeshClass -->|references| Material["Material"]
    BufferGeometry -->|contains| BufferAttr
    Material -->|linksTo| TextureClass
    StandardMat -->|extends| Material
```

Sources: [src/core/BufferAttribute.js:21-139](), [src/loaders/ObjectLoader.js:1-66]()

---

## Fundamental Class Hierarchies

Three.js builds all its 3D content atop a few fundamental class hierarchies which provide common interfaces and shared behaviors.

### EventDispatcher Pattern

At the root, `EventDispatcher` provides event management capabilities enabling classes to listen for and respond to changes. Major classes inherit from it to allow event-driven behavior.

| Class             | Purpose                      | Key Property / Event          |
|-------------------|------------------------------|-------------------------------|
| `Object3D`        | Base class for scene graph nodes  | `isObject3D`, events `added`, `removed` |
| `BufferGeometry`  | Base class for geometry data       | `isBufferGeometry`            |
| `Material`        | Base class for materials            | `isMaterial`                  |
| `Texture`         | Base class for textures             | `isTexture`                   |

These base classes implement a rich set of methods for managing event listeners and dispatching custom events, e.g., when an object is added or removed from the scene graph [src/core/Object3D.js:26-57]().

Sources: [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

### Specialized Object Types Extending Object3D

`Object3D` serves as the universal node in the scene graph hierarchy and is extended by specialized classes that represent shape or functionality:

- **Mesh**: Polygonal geometry combined with material for rendering solid objects.
- **SkinnedMesh**: Mesh supporting skeleton-based animation for skinning [src/loaders/ObjectLoader.js:33-33]().
- **Line**, **LineSegments**, **LineLoop**: Represent continuous or segmented line primitives [src/loaders/ObjectLoader.js:28-30]().
- **Points**: Render points, such as particles [src/loaders/ObjectLoader.js:27-27]().
- **Sprite**: Camera-facing billboard planes useful for particles and effects [src/loaders/ObjectLoader.js:26-26]().
- **InstancedMesh**: Efficient rendering of many identical meshes using GPU instancing [src/loaders/ObjectLoader.js:24-24]().
- **BatchedMesh**: High-performance rendering of many geometries with reduced draw calls [src/loaders/ObjectLoader.js:25-25]().
- **LOD**: Level-of-detail management switching models based on camera distance [src/loaders/ObjectLoader.js:31-31]().
- **Scene**: Specialized root node holding all objects, lights, and fog [src/loaders/ObjectLoader.js:37-48]().

These classes inherit transform properties (`position`, `rotation`, `scale`) and hierarchical parenting from `Object3D`. Objects automatically update their local and world transformation matrices every frame unless explicitly disabled [src/core/Object3D.js:160-265]().

Sources: [src/core/Object3D.js:64-273](), [src/loaders/ObjectLoader.js:22-52]()

---

## Core Subsystems Overview

The Core Library is divided into several interconnected systems to manage different aspects of 3D data and processing.

### Constants & Configuration (#2.1)

A centralized constants system defines enumerations and configuration values used throughout the library, including rendering modes (`FrontSide`, `BackSide`), texture formats (`RGBAFormat`), blending (`NormalBlending`), and mapping modes (`UVMapping`) [src/loaders/ObjectLoader.js:1-18](). These constants provide a common language across rendering backends and abstraction layers.

For details, see [Constants & Configuration](#2.1).

Sources: [src/loaders/ObjectLoader.js:1-18]()

### Scene Graph & Object3D (#2.2)

Three.js organizes the 3D world via a hierarchical tree of `Object3D` instances. Each node stores local transforms (position, rotation, scale), and parent/child references, enabling complex scene graphs [src/core/Object3D.js:115-144](). Transformations propagate to produce world transforms. Event dispatching mechanisms allow nodes to respond to addition and removal events within the graph [src/core/Object3D.js:26-57]().

The `Scene` class acts as the root container managing backgrounds, environment maps, and fog. It extends `Object3D` for standard graph behaviors [src/loaders/ObjectLoader.js:37-48]().

For details, see [Scene Graph & Object3D](#2.2).

Sources: [src/core/Object3D.js:26-241](), [src/loaders/ObjectLoader.js:37-48]()

### Geometry System (#2.3)

Geometry is represented and managed primarily by `BufferGeometry`, which encapsulates vertex data stored as `BufferAttribute` instances backed by typed arrays for efficient GPU upload [src/core/BufferGeometry.js:22-132](). It supports grouping for multi-material rendering and bounding volume calculations for culling [src/core/BufferGeometry.js:154-180]().

Related classes handle interleaved buffer attributes (`InterleavedBuffer`, `InterleavedBufferAttribute`) and instancing (`InstancedBufferGeometry`, `GLBufferAttribute`) to optimize GPU usage and memory layout [src/core/BufferAttribute.js:21-139](), [src/core/GLBufferAttribute.js:1-169]().

For details, see [Geometry System](#2.3).

Sources: [src/core/BufferGeometry.js:22-211](), [src/core/BufferAttribute.js:21-139](), [src/core/GLBufferAttribute.js:1-169]()

### Material System (#2.4)

Materials define surface appearance and shading models for objects. The base `Material` class is extended by various subclasses implementing physical shading (`MeshStandardMaterial`, `MeshPhysicalMaterial`), shader-based materials (`ShaderMaterial`), and others.

Materials maintain references to `Texture` objects that encompass image data and sampler state. The system supports the new node-based material architecture for flexible shading networks.

For details, see [Material System](#2.4).

Sources: [src/loaders/ObjectLoader.js:49-56]()

### Math & Spatial Primitives (#2.5)

The extensive math library provides vector and matrix classes (`Vector2`, `Vector3`, `Vector4`, `Matrix3`, `Matrix4`), rotation representations (`Quaternion`, `Euler`), and color manipulation classes [src/core/Object3D.js:1-8]().

Spatial primitives like `Box3` (bounding boxes), `Sphere`, `Frustum`, `Ray`, and `Plane` facilitate spatial queries, culling, and collision testing [src/loaders/ObjectLoader.js:63-65]().

```mermaid
graph LR
    subgraph "MathPrimitives"
        V3["Vector3"]
        M4["Matrix4"]
        Q["Quaternion"]
        Euler["Euler"]
        ColorLib["Color"]
        BoundingVolumes["Box3 and Sphere"]
    end

    Object3D["Object3D"] -->|uses| V3
    Object3D -->|uses| Q
    Object3D -->|uses| Euler
    Object3D -->|uses| M4
    BufferGeometry["BufferGeometry"] -->|uses| BoundingVolumes
```

For details, see [Math & Spatial Primitives](#2.5).

Sources: [src/core/Object3D.js:1-8](), [src/core/BufferGeometry.js:1-6](), [src/loaders/ObjectLoader.js:63-65]()

### Cameras & Projection (#2.6)

Cameras represent viewpoints into the 3D scene and provide projection matrices for transforming world coordinates into normalized device coordinates [src/loaders/ObjectLoader.js:46-47]().

Common camera classes include `PerspectiveCamera` and `OrthographicCamera`, both extending `Object3D` [src/loaders/ObjectLoader.js:46-47](). Specialized cameras like `CubeCamera`, `StereoCamera`, and `ArrayCamera` provide additional viewing configurations.

For details, see [Cameras & Projection](#2.6).

Sources: [src/loaders/ObjectLoader.js:46-47]()

### Animation System (#2.7)

The animation subsystem enables timed interpolation and playback of property changes on objects through `AnimationMixer`, `AnimationClip`, and related classes [src/loaders/ObjectLoader.js:55-55](). It supports a variety of property types, including vectors, colors, boolean values, and quaternions. This framework integrates morph targets and skinning for skeletal animations [src/loaders/ObjectLoader.js:33-33]().

For details, see [Animation System](#2.7).

Sources: [src/loaders/ObjectLoader.js:33-33](), [src/loaders/ObjectLoader.js:55-55]()

---

## Core Systems Links

- **[Constants & Configuration](#2.1)** — Document the `constants.js` system defining enumerations for rendering behaviors and formats [src/loaders/ObjectLoader.js:1-18]().
- **[Scene Graph & Object3D](#2.2)** — Explain the hierarchy, transformation system, and `Object3D` base behaviors [src/core/Object3D.js:64-273]().
- **[Geometry System](#2.3)** — Detail `BufferGeometry`, `BufferAttribute`, and typed array configurations [src/core/BufferGeometry.js:48-211]().
- **[Material System](#2.4)** — Cover `Material` base class, physical shaders, and textures [src/loaders/ObjectLoader.js:49-56]().
- **[Math & Spatial Primitives](#2.5)** — Document the math library, vector/matrix classes, and bounding volumes [src/core/Object3D.js:1-8]().
- **[Cameras & Projection](#2.6)** — Document camera types and projection matrices [src/loaders/ObjectLoader.js:46-47]().
- **[Animation System](#2.7)** — Explain clips, mixers, and skeletal/morph animation pipelines [src/loaders/ObjectLoader.js:33-55]().

Sources: [src/Three.js:1-10](), [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

---

