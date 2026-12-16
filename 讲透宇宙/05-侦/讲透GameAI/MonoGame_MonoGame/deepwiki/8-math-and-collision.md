<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 8 Math and Collision · fetched 2026-11-12 -->

# Math and Collision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework/BoundingBox.cs
- MonoGame.Framework/BoundingFrustum.cs
- MonoGame.Framework/BoundingSphere.cs
- MonoGame.Framework/Color.cs
- MonoGame.Framework/MathHelper.cs
- MonoGame.Framework/Matrix.cs
- MonoGame.Framework/Plane.cs
- MonoGame.Framework/Point.cs
- MonoGame.Framework/Quaternion.cs
- MonoGame.Framework/Ray.cs
- MonoGame.Framework/Rectangle.cs
- MonoGame.Framework/Vector2.cs
- MonoGame.Framework/Vector3.cs
- MonoGame.Framework/Vector4.cs
- Tests/Framework/Bounding.cs
- Tests/Framework/ColorTest.cs
- Tests/Framework/MathHelperTest.cs
- Tests/Framework/PointTest.cs

</details>



This page provides an overview of the mathematical primitives, collision detection systems, and interpolation structures in MonoGame. As a parent overview, it summarizes the core math capabilities and delegates detailed API specifications, struct designs, and mathematical implementations to its child pages.

## Architectural Overview

MonoGame provides a comprehensive suite of math and collision structures built to support 2D and 3D rendering, spatial queries, animation, and object transformation. These systems are divided into three major functional areas:
- **Vectors, Matrices and Color**: Fundamental building blocks for geometry, coordinate transforms, color representation, and general scalar helpers [MonoGame.Framework/Vector2.cs:12-20](), [MonoGame.Framework/Matrix.cs:11-16](), [MonoGame.Framework/Color.cs:12-17]().
- **Bounding Volumes and Intersection Tests**: Spatial partitioning and collision primitives such as axis-aligned boxes, spheres, frustums, rays, and planes [MonoGame.Framework/BoundingBox.cs:12-17](), [MonoGame.Framework/BoundingSphere.cs:12-17](), [MonoGame.Framework/BoundingFrustum.cs:10-14](), [MonoGame.Framework/Ray.cs:11-16]().
- **Curves and Interpolation**: Keyframe-based curve evaluation for animation and procedural movement [MonoGame.Framework/MathHelper.cs:10-13]().

```mermaid
graph TD
    subgraph "Math and Collision System"
        M1["8.1 Vectors, Matrices and Color"]
        M2["8.2 Bounding Volumes and Intersection Tests"]
        M3["8.3 Curves and Interpolation"]
    end

    M1 --> |"Transforms / Positions"| M2
    M1 --> |"Interpolated by"| M3
```

Sources:
- [MonoGame.Framework/Vector2.cs:12-20]()
- [MonoGame.Framework/Matrix.cs:11-16]()
- [MonoGame.Framework/Color.cs:12-17]()
- [MonoGame.Framework/BoundingBox.cs:12-17]()
- [MonoGame.Framework/BoundingSphere.cs:12-17]()
- [MonoGame.Framework/BoundingFrustum.cs:10-14]()
- [MonoGame.Framework/Ray.cs:11-16]()
- [MonoGame.Framework/MathHelper.cs:10-13]()

---

## 8.1. Vectors, Matrices and Color

The mathematical foundation of MonoGame relies on lightweight value types (`struct` implementations) designed for high performance and low garbage collection overhead. These include `Vector2`, `Vector3`, `Vector4`, `Matrix`, `Quaternion`, `Point`, `Rectangle`, and `Color`, alongside general mathematical constants and helper routines in `MathHelper`.

For full details on vector math operations, matrix transformations, rotation quaternions, rectangle geometry, color packing, and design-time type converters, see [Vectors, Matrices and Color](#8.1).

Sources:
- [MonoGame.Framework/Vector2.cs:12-20]()
- [MonoGame.Framework/Vector3.cs:12-20]()
- [MonoGame.Framework/Vector4.cs:11-19]()
- [MonoGame.Framework/Matrix.cs:11-16]()
- [MonoGame.Framework/Quaternion.cs]()
- [MonoGame.Framework/Point.cs:12-17]()
- [MonoGame.Framework/Rectangle.cs:11-16]()
- [MonoGame.Framework/Color.cs:12-17]()
- [MonoGame.Framework/MathHelper.cs:10-13]()

---

## 8.2. Bounding Volumes and Intersection Tests

For collision detection and spatial culling, MonoGame provides geometric structures that wrap around or intersect with vectors and matrices. These include axis-aligned bounding boxes (`BoundingBox`), spheres (`BoundingSphere`), view frustums (`BoundingFrustum`), infinite lines (`Ray`), and flat surfaces (`Plane`).

These structures implement robust containment checks (`ContainmentType`) and plane intersection semantics (`PlaneIntersectionType`) to support ray casting, frustum culling, and broad-phase collision detection.

For full details on bounding volumes, distance calculations, ray-box intersections, and containment semantics, see [Bounding Volumes and Intersection Tests](#8.2).

Sources:
- [MonoGame.Framework/BoundingBox.cs:12-17]()
- [MonoGame.Framework/BoundingSphere.cs:12-17]()
- [MonoGame.Framework/BoundingFrustum.cs:10-14]()
- [MonoGame.Framework/Ray.cs:11-16]()
- [MonoGame.Framework/Plane.cs]()

---

## 8.3. Curves and Interpolation

To facilitate keyframe animation, camera paths, and smooth procedural interpolation, MonoGame implements curve evaluation utilities. These rely on collections of keyframes (`CurveKey`, `CurveKeyCollection`) combined with continuity tangents (incoming and outgoing) and loop behaviors (such as cycle, constant, or oscillate).

For full details on curve evaluation algorithms, tangent calculations, and animation loop types, see [Curves and Interpolation](#8.3).

Sources:
- [MonoGame.Framework/MathHelper.cs:10-13]()

---

