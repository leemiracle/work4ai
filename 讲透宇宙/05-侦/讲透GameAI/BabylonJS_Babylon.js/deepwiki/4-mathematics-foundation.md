<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 4 Mathematics Foundation · fetched 2026-11-12 -->

# Mathematics Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .vscode/settings.json
- packages/dev/core/src/Behaviors/Meshes/followBehavior.ts
- packages/dev/core/src/Behaviors/Meshes/handConstraintBehavior.ts
- packages/dev/core/src/Behaviors/Meshes/sixDofDragBehavior.ts
- packages/dev/core/src/Debug/directionalLightFrustumViewer.ts
- packages/dev/core/src/Maths/math.plane.ts
- packages/dev/core/src/Maths/math.polar.ts
- packages/dev/core/src/Maths/math.vector.pure.ts
- packages/dev/core/src/Maths/math.vector.ts
- packages/dev/core/test/unit/Behaviors/lookDirectionConsumers.test.ts
- packages/dev/core/test/unit/Math/babylon.math.vector.test.ts
- packages/dev/gui/src/3D/controls/holographicSlate.ts
- packages/dev/gui/test/unit/3D/holographicSlate.test.ts
- packages/dev/serializers/src/exportUtils.ts
- packages/dev/serializers/test/unit/exportUtils.test.ts
- packages/tools/tests/test/unit/cameraLookDirectionFixture.test.ts

</details>



The Mathematics Foundation provides the core mathematical types and operations used throughout the Babylon.js engine for all spatial calculations, transformations, and color operations. This system implements a unified tensor-based abstraction that enables consistent operations across vectors, matrices, and quaternions.

For detailed coverage of each concrete math type — the `Tensor` interface, vectors, matrix, quaternion, colors, and `Plane` — see [Vector, Matrix, and Core Math](#4.1). For bounding volumes (`BoundingBox`, `BoundingSphere`, `BoundingInfo`) and their use in frustum culling and picking, see [Culling, Bounding Volumes, and Spatial Queries](#4.2). For shader compilation and material systems that consume these types, see [Shader and Material System](#5).

## Purpose and Scope

This document describes the mathematical type system that underpins all 3D calculations in Babylon.js. It covers:

- The `Tensor` interface and its unified operation model [packages/dev/core/src/Maths/tensor.ts:26-40]().
- Concrete implementations: `Vector2`, `Vector3`, `Vector4`, `Quaternion`, `Matrix`, `Color3`, `Color4` [packages/dev/core/src/Maths/math.vector.ts:5-8]().
- Coordinate system conversions (Cartesian, Polar) including the `Polar` class [packages/dev/core/src/Maths/math.polar.ts:8-180]().
- Geometric constructs like `Plane` defined by $ax + by + cz + d = 0$ [packages/dev/core/src/Maths/math.plane.ts:8-165]().
- Performance optimizations, including memory reuse to reduce GC pressure and the use of the `ToRef` pattern [packages/dev/core/src/Maths/math.polar.ts:52-56]().
- The `math.like` interfaces providing structural typing for uniforms and inter-package compatibility [packages/dev/core/src/Maths/math.like.ts:6-83]().

## Source File Organization

All core math types reside under `packages/dev/core/src/Maths/`:

| File | Key Exports |
| :--- | :--- |
| `tensor.ts` | `Tensor<V, I>`, `Dimension<T>`, `TensorValue` |
| `math.vector.ts` | `Vector2`, `Vector3`, `Vector4`, `Quaternion`, `Matrix` (runtime side-effects) |
| `math.color.ts` | `Color3`, `Color4` (runtime side-effects) |
| `math.polar.ts` | `Polar` |
| `math.plane.ts` | `Plane` |
| `math.like.ts` | `IVector3Like`, `IMatrixLike`, `IColor4Like`, etc. |
| `math.vector.pure.ts`| Tree-shakeable implementation of Vector/Matrix/Quaternion |
| `math.color.pure.ts`| Tree-shakeable implementation of Color3/Color4 |
| `math.vector.functions.ts`| Standalone math functions (e.g., `Vector3Dot`, `Vector3LerpToRef`) |

**Maths directory — source files mapped to exported types:**

```mermaid
graph LR
    T["packages/dev/core/src/Maths/tensor.ts"] --> TENSOR["Tensor&lt;V,I&gt; / Dimension&lt;T&gt;"]
    MV["packages/dev/core/src/Maths/math.vector.ts"] --> V2V3["Vector2 / Vector3 / Vector4"]
    MV --> QMAT["Quaternion / Matrix"]
    MC["packages/dev/core/src/Maths/math.color.ts"] --> COLORS["Color3 / Color4"]
    MP["packages/dev/core/src/Maths/math.polar.ts"] --> POL["Polar"]
    MPL["packages/dev/core/src/Maths/math.plane.ts"] --> PLANE["Plane"]
    ML["packages/dev/core/src/Maths/math.like.ts"] --> LIKES["IVector3Like / IMatrixLike"]
```

Sources: [packages/dev/core/src/Maths/tensor.ts:1-40](), [packages/dev/core/src/Maths/math.vector.ts:1-8](), [packages/dev/core/src/Maths/math.polar.ts:1-180](), [packages/dev/core/src/Maths/math.plane.ts:1-165](), [packages/dev/core/src/Maths/math.like.ts:1-83]()

## Mathematical Type Hierarchy

At the core of Babylon.js's math foundations is the `Tensor<V, I>` interface, which defines a uniform API and operation set for mathematical objects of various ranks and dimensions. Vectors (rank=1), matrices (rank=2), colors, and other math types implement this interface, enabling polymorphic usage and common arithmetic patterns.

```mermaid
graph TD
    TENSOR["Tensor&lt;V, I&gt;<br/>(Interface)<br/>packages/dev/core/src/Maths/tensor.ts"]
    
    subgraph "Concrete Implementations"
        V2["Vector2<br/>dimension=[2]<br/>rank=1"]
        V3["Vector3<br/>dimension=[3]<br/>rank=1"]
        V4["Vector4<br/>dimension=[4]<br/>rank=1"]
        MAT["Matrix<br/>dimension=[4,4]<br/>rank=2"]
        QUA["Quaternion<br/>dimension=[4]<br/>rank=1"]
        C3["Color3<br/>dimension=[3]<br/>rank=1"]
        C4["Color4<br/>dimension=[4]<br/>rank=1"]
    end
    
    TENSOR --> V2
    TENSOR --> V3
    TENSOR --> V4
    TENSOR --> MAT
    TENSOR --> QUA
    TENSOR --> C3
    TENSOR --> C4
```

Sources: [packages/dev/core/src/Maths/tensor.ts:26-40](), [packages/dev/core/src/Maths/math.vector.pure.ts:5-8]()

## Uniform and Data Flow Integration

Babylon.js uses `math.like` interfaces to decouple math primitives from engine internals. Classes like pipeline contexts consume these interfaces to cache and set GPU uniforms without requiring full class instances [packages/dev/core/src/Maths/math.like.ts:6-83]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UNI["Shader Uniform Update"]
        TRANS["3D Transformation"]
    end

    subgraph "Code Entity Space"
        V3L["IVector3Like<br/>math.like.ts"]
        ML["IMatrixLike<br/>math.like.ts"]
        WPC["WebGLPipelineContext<br/>webGLPipelineContext.ts"]
        NPC["NativePipelineContext<br/>nativePipelineContext.ts"]
        V3["Vector3<br/>math.vector.pure.ts"]
    end

    UNI --> WPC
    UNI --> NPC
    WPC -->|uses| V3L
    NPC -->|uses| ML
    V3 -->|implements| V3L
    TRANS --> V3
```

Sources: [packages/dev/core/src/Maths/math.like.ts:22-32]()

## Vector and Matrix Overview

### Vector Types

The key vector types, `Vector2`, `Vector3`, and `Vector4`, implement vector-specific methods in addition to the tensor operations. `Vector3` is the primary spatial vector in Babylon.js, used extensively for representing positions, directions, and scales in 3D space. Common operations include `length()`, `lengthSquared()`, and `normalize()` [packages/dev/core/test/unit/Math/babylon.math.vector.test.ts:167-181]().

### Matrix Operations

The `Matrix` class represents 4x4 transformation matrices, fundamental for world transforms, view and projection matrices in 3D. The class includes optimized methods for inversion (`invertToRef`) and identity initialization [packages/dev/core/src/Maths/math.plane.ts:9](), [packages/dev/core/src/Maths/math.plane.ts:83]().

For details on vectors, matrices, and their operations, see [Vector, Matrix, and Core Math](#4.1).

Sources: [packages/dev/core/src/Maths/math.vector.ts:1-8](), [packages/dev/core/src/Maths/math.plane.ts:9-83]()

## Color and Coordinate Systems

### Color Types

Babylon.js implements `Color3` (RGB) and `Color4` (RGBA) to represent colors. These are re-exported to support tree-shaking [packages/dev/core/src/Maths/math.vector.ts:1-8]().

### Polar Coordinates

The `Polar` class models 2D vectors in polar coordinates (radius and angle theta) [packages/dev/core/src/Maths/math.polar.ts:8-18](). It provides typical arithmetic operations (`add`, `subtract`, `multiply`, `divide`) with variants that support in-place mutation and reference output [packages/dev/core/src/Maths/math.polar.ts:52-77]().

```mermaid
graph LR
    V["Vector2 (x,y)<br/>math.vector.pure.ts"]
    P["Polar (radius, theta)<br/>math.polar.ts"]
    P -- "addToRef" --> P
    P -- "subtractToRef" --> P
```

Sources: [packages/dev/core/src/Maths/math.polar.ts:8-180]()

## Spatial Structures and Bounding Volumes

Babylon.js relies on key geometric structures to perform spatial queries and frustum culling operations:

### Plane

A `Plane` represents an infinite 3D plane defined by the equation $ax + by + cz + d = 0$ [packages/dev/core/src/Maths/math.plane.ts:8](). It is used extensively in clipping and geometric tests. The `Plane` class provides normalization, transformation by matrices, and distance computations to points (`signedDistanceTo`) [packages/dev/core/src/Maths/math.plane.ts:63-161]().

### Bounding Volumes

Bounding volumes such as `BoundingBox`, `BoundingSphere`, and the combined `BoundingInfo` are used to implement fast spatial culling.

- `BoundingBox`: Stores 8 vectors representing the box in local and world space [packages/dev/core/src/Culling/boundingBox.ts:15-59]().
- `BoundingSphere`: Stores center and radius for fast distance-based culling.
- `BoundingInfo`: Encapsulates both a box and a sphere for hierarchical testing [packages/dev/core/src/Culling/boundingInfo.ts:54-77]().

For details on bounding volumes and spatial queries, see [Culling, Bounding Volumes, and Spatial Queries](#4.2).

```mermaid
graph TD
    BINFO["BoundingInfo<br/>packages/dev/core/src/Culling/boundingInfo.ts"]
    BBOX["BoundingBox<br/>packages/dev/core/src/Culling/boundingBox.ts"]
    BSPHERE["BoundingSphere<br/>packages/dev/core/src/Culling/boundingSphere.ts"]
    
    BINFO --> BBOX
    BINFO --> BSPHERE
    
    BBOX -->|contains| VEC["vectors: Vector3[] (8)"]
    BBOX -->|contains| VECW["vectorsWorld: Vector3[] (8)"]
```

Sources: [packages/dev/core/src/Maths/math.plane.ts:8-165](), [packages/dev/core/src/Culling/boundingInfo.ts:54-77](), [packages/dev/core/src/Culling/boundingBox.ts:15-59]()

## Performance Patterns: The ToRef Pattern

To minimize Garbage Collection (GC) overhead during the render loop, Babylon.js extensively employs the `ToRef` pattern:

- Instead of returning a new object, methods like `addToRef()` or `subtractToRef()` take an existing reference object where the result is written [packages/dev/core/src/Maths/math.polar.ts:52-56](), [packages/dev/core/test/unit/Math/babylon.math.vector.test.ts:42-50]().
- Functional variants in `math.vector.functions.ts` like `Vector3LerpToRef` provide similar non-allocating alternatives for functional programming styles [packages/dev/core/src/Maths/math.vector.functions.ts:121-126]().
- Static temporary objects like `_TmpVecs` or `_TmpMats` are often used internally to avoid local allocations [packages/dev/core/src/Culling/boundingInfo.ts:66]().
- This approach is critical for performance-sensitive code in the engine core [packages/dev/core/src/Maths/tensor.ts:116-117]().

```mermaid
graph TD
    subgraph "Allocation Pattern (GC heavy)"
      OP1["v1.add(v2)"] --> NEWV["returns new instance"]
    end
    
    subgraph "Reference Pattern (GC friendly)"
      OP2["v1.addToRef(v2, result)"] --> UPDV["updates result instance"]
      OP2F["Vector3SubtractToRef(a, b, res)"] --> UPDVF["updates res instance"]
    end
    
    subgraph "In-Place Pattern (GC friendly)"
      OP3["v1.addInPlace(v2)"] --> MODV["updates v1 instance"]
    end
```

Sources: [packages/dev/core/src/Maths/math.polar.ts:52-77](), [packages/dev/core/test/unit/Math/babylon.math.vector.test.ts:25-50](), [packages/dev/core/src/Maths/math.vector.functions.ts:107-112](), [packages/dev/core/src/Culling/boundingInfo.ts:66]()

---

This overview page introduces the core mathematical building blocks of Babylon.js. For full technical details and API documentation, consult the child pages:

- [Vector, Matrix, and Core Math](#4.1) — Detailed classes and operations for vectors, matrices, quaternions, and colors.
- [Culling, Bounding Volumes, and Spatial Queries](#4.2) — Detailed classes and algorithms for bounding volumes, frustum culling, rays, and spatial structures.

---

