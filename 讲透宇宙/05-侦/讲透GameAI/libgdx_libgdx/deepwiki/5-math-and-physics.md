<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 5 Math and Physics · fetched 2026-11-12 -->

# Math and Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/distancefield/DistanceFieldGenerator.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/effects/DistanceFieldEffect.java
- gdx/src/com/badlogic/gdx/math/Affine2.java
- gdx/src/com/badlogic/gdx/math/MathUtils.java
- gdx/src/com/badlogic/gdx/math/Matrix3.java
- gdx/src/com/badlogic/gdx/math/Matrix4.java
- gdx/src/com/badlogic/gdx/math/Plane.java
- gdx/src/com/badlogic/gdx/math/Quaternion.java
- gdx/src/com/badlogic/gdx/math/Vector.java
- gdx/src/com/badlogic/gdx/math/Vector2.java
- gdx/src/com/badlogic/gdx/math/Vector3.java
- gdx/src/com/badlogic/gdx/math/Vector4.java
- gdx/test/com/badlogic/gdx/math/MathUtilsTest.java
- gdx/test/com/badlogic/gdx/math/Vector4Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Affine2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java

</details>



The LibGDX Math and Physics system provides essential utilities for game development, including linear algebra, geometry, collision detection, and physics extensions. These components form the foundation for implementing movement, physics simulations, transformations, and coordinate handling in both 2D and 3D games.

## Core Components Overview

The math system is designed for efficiency, utilizing a clean, chainable API and optimized internal structures like lookup tables for trigonometric functions.

```mermaid
graph TD
    A["Math System"] --> B["Vector Math"]
    A --> C["Matrix Math"]
    A --> D["Quaternions"]
    A --> E["Geometry & Shapes"]
    A --> F["Collision Detection"]
    A --> G["Physics Extensions"]
    
    B --> B1["Vector2"]
    B --> B2["Vector3"]
    B --> B3["Vector4"]
    
    C --> C1["Matrix3"]
    C --> C2["Matrix4"]
    C --> C3["Affine2"]
    
    E --> E1["Rectangle/Circle"]
    E --> E2["Polygon/Polyline"]
    E --> E3["Bezier/BSpline"]
    
    F --> F1["Intersector"]
    F --> F2["BoundingBox"]
    F --> F3["Frustum"]
    
    G --> G1["Box2D (2D)"]
    G --> G2["Bullet (3D)"]
```

Sources: 
- [gdx/src/com/badlogic/gdx/math/Vector2.java:26-37]()
- [gdx/src/com/badlogic/gdx/math/Vector3.java:26-40]()
- [gdx/src/com/badlogic/gdx/math/Matrix3.java:27-38]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:29-87]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:28-37]()
- [gdx/src/com/badlogic/gdx/math/MathUtils.java:25-54]()

## Vector and Matrix Math

LibGDX provides a comprehensive suite for linear algebra. Vectors (`Vector2`, `Vector3`, `Vector4`) and Matrices (`Matrix3`, `Matrix4`) are the primary entities for representing spatial data and transformations.

- **Vectors**: Implement the `Vector` interface, supporting common operations like `add`, `sub`, `scl`, `nor` (normalize), and `lerp` (linear interpolation) [gdx/src/com/badlogic/gdx/math/Vector.java:22-113](). `Vector2` handles 2D coordinates [gdx/src/com/badlogic/gdx/math/Vector2.java:35-37](), while `Vector3` handles 3D [gdx/src/com/badlogic/gdx/math/Vector3.java:30-34]().
- **Matrices**: `Matrix4` is a column-major 4x4 matrix typically used for 3D transforms [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-29](). `Matrix3` is a 3x3 matrix useful for 2D transforms or normal matrices [gdx/src/com/badlogic/gdx/math/Matrix3.java:23-27]().
- **Affine2**: A specialized 3x3 matrix for efficient 2D transformations (translation, rotation, scale, shear) that assumes the last row is always (0, 0, 1) [gdx/src/com/badlogic/gdx/math/Affine2.java:23-29]().
- **MathUtils**: Provides fast trigonometric functions using lookup tables [gdx/src/com/badlogic/gdx/math/MathUtils.java:56-93]() and utility methods for random numbers, clamping, and interpolation [gdx/src/com/badlogic/gdx/math/MathUtils.java:25-38]().

For details, see [Vector and Matrix Math](#5.1).

## Collision Detection

Collision detection involves determining if two geometric entities intersect. LibGDX provides both primitive shape classes and high-level intersection utilities.

- **Shapes**: Primitive classes like `Rectangle`, `Circle`, `Polygon`, and `Ellipse` provide basic containment and overlap checks.
- **Bounding Volumes**: `BoundingBox` and `OrientedBoundingBox` are used for complex 3D objects.
- **Intersector**: A utility class containing static methods for complex intersection tests, such as ray-triangle or polygon overlaps.
- **Frustum**: Encapsulates the 6 planes of a camera view frustum to determine if an object is visible [gdx/src/com/badlogic/gdx/math/Plane.java:27-33]().
- **Plane**: Represents a 3D surface defined by a normal and distance from the origin [gdx/src/com/badlogic/gdx/math/Plane.java:24-36]().

For details, see [Collision Detection](#5.2).

## Geometry and Curves

Beyond simple shapes, LibGDX includes utilities for complex geometric operations and parametric curves.

- **Triangulation**: Classes like `DelaunayTriangulator` and `EarClippingTriangulator` convert polygons into triangles for rendering or physics.
- **Convex Hull**: Computes the smallest convex polygon that encloses a set of points.
- **Curves**: Support for `Bezier`, `BSpline`, and `CatmullRomSpline` allows for smooth pathing and interpolation in 2D and 3D space.
- **GeometryUtils**: Contains helper methods for calculating polygon area, centroids, and barycentric coordinates.

For details, see [Geometry and Curves](#5.3).

## Physics Extensions

While the core `math` package handles geometry, LibGDX provides two major extensions for rigid body dynamics and advanced physics simulation.

- **Box2D**: A 2D physics engine. It uses a `World` to manage `Body` objects, which are composed of `Fixture` shapes and connected by `Joint` constraints.
- **Bullet**: A 3D physics engine wrapper. It supports rigid body dynamics, soft body simulation, and advanced collision detection (ray casting, sweep tests).

For details, see [Physics Extensions](#5.4).

## Entity Mapping

The following diagram bridges mathematical concepts to their specific code implementations within the `com.badlogic.gdx.math` package.

```mermaid
graph LR
    subgraph "Linear_Algebra"
        V2["Vector2 (x, y)"]
        V3["Vector3 (x, y, z)"]
        M3["Matrix3 (3x3)"]
        M4["Matrix4 (4x4)"]
        Q["Quaternion (x, y, z, w)"]
    end

    subgraph "Spatial_Logic"
        PL["Plane (normal, d)"]
        FR["Frustum (6 planes)"]
        BB["BoundingBox (min, max)"]
    end

    subgraph "Calculations"
        MU["MathUtils (sin/cos tables)"]
        IS["Intersector (static tests)"]
    end

    V3 -- "mul(Matrix4)" --> M4
    V3 -- "dot(Plane)" --> PL
    M4 -- "extractFrustum()" --> FR
    IS -- "uses" --> BB
    MU -- "provides" --> Q
```

Sources:
- [gdx/src/com/badlogic/gdx/math/Vector3.java:547-550]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:87-95]()
- [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]()
- [gdx/src/com/badlogic/gdx/math/MathUtils.java:70-81]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:121-130]()

## Implementation Details

| Class | Purpose | Primary Data Structure |
| :--- | :--- | :--- |
| `Vector2` | 2D Vector | `float x, y` [gdx/src/com/badlogic/gdx/math/Vector2.java:35-37]() |
| `Vector3` | 3D Vector | `float x, y, z` [gdx/src/com/badlogic/gdx/math/Vector3.java:30-34]() |
| `Matrix4` | 3D Transform | `float[16] val` [gdx/src/com/badlogic/gdx/math/Matrix4.java:87]() |
| `Matrix3` | 2D Transform | `float[9] val` [gdx/src/com/badlogic/gdx/math/Matrix3.java:38]() |
| `Affine2` | Optimized 2D | `float m00, m01, m02...` [gdx/src/com/badlogic/gdx/math/Affine2.java:32-33]() |
| `Quaternion` | 3D Rotation | `float x, y, z, w` [gdx/src/com/badlogic/gdx/math/Quaternion.java:33-36]() |
| `Plane` | 3D Surface | `Vector3 normal, float d` [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]() |

Sources:
- [gdx/src/com/badlogic/gdx/math/Vector2.java:34-37]()
- [gdx/src/com/badlogic/gdx/math/Vector3.java:29-34]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:87]()
- [gdx/src/com/badlogic/gdx/math/Matrix3.java:38]()
- [gdx/src/com/badlogic/gdx/math/Affine2.java:32-33]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:33-36]()
- [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]()

---

