<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 4 Raycasting & Intersection Testing · fetched 2026-11-12 -->

# Raycasting & Intersection Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/screenshots/webgl_geometry_text.jpg
- src/core/Raycaster.js
- src/math/Box2.js
- src/math/Box3.js
- src/math/Line3.js
- src/math/MathUtils.js
- src/math/Plane.js
- src/math/Ray.js
- src/math/Sphere.js
- src/math/Triangle.js
- test/unit/src/core/Raycaster.tests.js
- test/unit/src/math/Box2.tests.js
- test/unit/src/math/Box3.tests.js
- test/unit/src/math/Cylindrical.tests.js
- test/unit/src/math/Frustum.tests.js
- test/unit/src/math/Line3.tests.js
- test/unit/src/math/MathUtils.tests.js
- test/unit/src/math/Ray.tests.js
- test/unit/src/math/Sphere.tests.js
- test/unit/src/math/Triangle.tests.js

</details>



This document provides a high-level overview of the raycasting and intersection testing system within Three.js. Raycasting is fundamental for spatial queries such as mouse picking, collision detection, and determining visibility or line-of-sight in 3D scenes. The system combines the `Raycaster` class for interface and configuration, the `Ray` primitive for mathematical operations, geometry-specific intersection algorithms, and bounding volume acceleration techniques.

---

## System Overview

Three.js implements a comprehensive raycasting system that abstracts diverse geometric intersection tests into a uniform API. This design allows objects of various types to define custom ray intersection behavior while enabling efficient broad-phase and fine-grained intersection testing.

### Core Components

- **`Raycaster`**: Main interface class encapsulating a `Ray` instance and configuration parameters to perform intersection tests against `Object3D` hierarchies. It supports filtering by distance (`near`, `far`), type-specific thresholds, and layer masks. The `Raycaster` delegates intersection tests to the objects' own `raycast()` methods [src/core/Raycaster.js:13-96]().
- **`Ray`**: A mathematical half-line defined by an origin point and a normalized direction vector. It provides primitive intersection tests with basic geometry components like spheres, boxes, planes, and triangles, which are used internally by more complex intersection routines [src/math/Ray.js:14-38]().
- **`Object3D.raycast()`**: Polymorphic method implemented by subclasses such as `Mesh`, `Line`, `Points`, and `Sprite` that encapsulate the specific geometry and intersection logic for those object types. This method allows each object class to optimize intersection testing as needed for its primitive form.
- **Bounding Volumes**: Acceleration structures to hasten raycasting by quickly discarding objects whose bounding volumes are not intersected by the ray.
  - `Box3` (Axis-Aligned Bounding Box) is commonly used for quick pruning [src/math/Box3.js:4-6]().
  - `Sphere` bounding volumes provide a fast conservative test [src/math/Sphere.js:8-12]().
  These bounding volumes enable an efficient early-exit mechanism before expensive per-primitive intersection tests are invoked.

Sources: [src/core/Raycaster.js:13-96](), [src/math/Ray.js:14-38](), [src/math/Box3.js:4-6](), [src/math/Sphere.js:8-12]()

---

### Raycasting Execution Flow

```mermaid
graph TD
    subgraph "Input_Layer"
        coords["Vector2 coords (NDC)"] --> SetFromCamera["Raycaster.setFromCamera()"]
        camera["Camera instance"] --> SetFromCamera
        controller["WebXRController"] --> SetFromXR["Raycaster.setFromXRController()"]
    end

    subgraph "Raycaster_System (src/core/Raycaster.js)"
        Raycaster["Raycaster"]
        SetFromCamera --> Raycaster
        SetFromXR --> Raycaster
        Raycaster --> IntersectObj["intersectObject(object, recursive)"]
        Raycaster --> IntersectObjs["intersectObjects(objects, recursive)"]
    end

    subgraph "Object_3D_Implementations"
        MeshCast["Mesh.raycast()"]
        LineCast["Line.raycast()"]
        PointsCast["Points.raycast()"]
        SpriteCast["Sprite.raycast()"]
    end

    IntersectObj --> MeshCast
    IntersectObj --> LineCast
    IntersectObj --> PointsCast
    IntersectObj --> SpriteCast

    MeshCast --> IntersectObjResults["Intersection[] (sorted by distance)"]
```

This diagram summarizes the typical usage pattern where input coordinates or controller poses define a ray, which the `Raycaster` uses to query intersecting objects with polymorphic `raycast()` algorithms.

Sources: [src/core/Raycaster.js:13-202](), [src/objects/Mesh.js:238-247](), [src/objects/Line.js:172-188](), [src/objects/Points.js:110-125](), [src/objects/Sprite.js:141-184]()

---

## Raycaster Class Overview

The `Raycaster` class is the central API for raycasting operations in Three.js. It encapsulates a `Ray` and configuration options that affect intersection queries. For detailed documentation on the API, ray math, and intersection methods, see [Raycaster API & Ray Math](#4.1).

Key properties and methods include:

| Property/Method         | Description                                                                                         | Reference                              |
|------------------------|-------------------------------------------------------------------------------------------------|--------------------------------------|
| `ray`                  | The internal `Ray` instance representing origin and normalized direction.                        | [src/core/Raycaster.js:30]()         |
| `near`                 | Minimum distance threshold for intersections; results closer than `near` are ignored.            | [src/core/Raycaster.js:38]()         |
| `far`                  | Maximum distance threshold for intersections; results farther than `far` are ignored.            | [src/core/Raycaster.js:46]()         |
| `camera`               | Reference to camera used for view-dependent raycasting (e.g., sprites).                         | [src/core/Raycaster.js:56]()         |
| `layers`               | Layer mask to restrict intersection tests to objects on specific layers.                         | [src/core/Raycaster.js:69]()         |
| `params`               | Configuration object with intersection thresholds per object type (e.g., `Line`, `Points`).     | [src/core/Raycaster.js:88-94]()      |
| `set(origin, direction)`   | Sets ray origin and direction explicitly (expects normalized direction).                         | [src/core/Raycaster.js:104-110]()    |
| `setFromCamera(coords, camera)` | Sets ray based on 2D normalized device coordinates and camera parameters.                        | [src/core/Raycaster.js:119-139]()    |
| `setFromXRController(controller)` | Sets ray from a WebXR controller's pose matrix.                                               | [src/core/Raycaster.js:147-156]()    |

Sources: [src/core/Raycaster.js:13-156]()

---

## Intersection Algorithms & Spatial Queries

Intersection testing employs a multi-stage process with object-type specialization to efficiently produce accurate results. Mesh, line, point, and sprite primitives handle ray queries via specialized routines that evaluate geometry buffers or analytical bounds.

Bounding volume tests (e.g., `Box3` and `Sphere`) often preface detailed geometry tests. If bounding volumes are not intersected, the detailed tests are skipped to improve performance. For advanced spatial query patterns, GPU-based picking, bounding volume hierarchies (BVH), and spatial helpers like Octrees, OBBs, and Convex Hulls, see [Picking & Spatial Queries](#4.2).

Sources: [src/core/Raycaster.js:158-202](), [src/math/Box3.js:141-161](), [src/math/Sphere.js:172-195]()

---

## Raycaster Class Relationships

```mermaid
classDiagram
    class Raycaster {
      +Ray ray
      +number near
      +number far
      +intersectObject(object, recursive) Array
      +setFromCamera(coords, camera)
      +setFromXRController(controller)
    }
    class Ray {
      +Vector3 origin
      +Vector3 direction
    }
    class Mesh {
      +raycast(raycaster, intersects)
    }
    class Line {
      +raycast(raycaster, intersects)
    }
    class Points {
      +raycast(raycaster, intersects)
    }
    class Sprite {
      +raycast(raycaster, intersects)
    }

    Raycaster "1" *-- "1" Ray : "has"
    Raycaster ..> Mesh : "intersects"
    Raycaster ..> Line : "intersects"
    Raycaster ..> Points : "intersects"
    Raycaster ..> Sprite : "intersects"
```

This class diagram clarifies how `Raycaster` contains a `Ray` and delegates intersection to various object types implementing `raycast()`.

Sources: [src/core/Raycaster.js:13-30](), [src/objects/Mesh.js:238-247](), [src/objects/Line.js:172-188](), [src/objects/Points.js:110-125](), [src/objects/Sprite.js:141-184]()

---

## Child Pages

For comprehensive technical details on raycasting and intersection testing, see the following child pages:

- [Raycaster API & Ray Math](#4.1) — Covers the full `Raycaster` class API, mathematical `Ray` primitives, detailed intersection algorithms for mesh, line, points, and sprites; including threshold tuning and layer filtering.
- [Picking & Spatial Queries](#4.2) — Discusses GPU-accelerated picking patterns, interactive examples such as voxel painting and cube selection, spatial helpers like Octrees and bounding volume queries, and common mouse-based selection patterns.

Sources: 
[src/core/Raycaster.js:13-202](), 
[src/math/Ray.js:14-38]()

---

