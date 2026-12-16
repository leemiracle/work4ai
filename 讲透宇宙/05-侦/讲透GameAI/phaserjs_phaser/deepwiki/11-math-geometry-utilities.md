<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 11 Math, Geometry & Utilities · fetched 2026-11-12 -->

# Math, Geometry & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/geom/line/Line.js
- src/geom/line/NormalX.js
- src/geom/polygon/ContainsPoint.js
- src/geom/polygon/GetPoints.js
- src/geom/polygon/Polygon.js
- src/geom/rectangle/Rectangle.js
- src/geom/triangle/Centroid.js
- src/geom/triangle/CircumCenter.js
- src/geom/triangle/CircumCircle.js
- src/geom/triangle/ContainsArray.js
- src/geom/triangle/ContainsPoint.js
- src/geom/triangle/GetPoint.js
- src/geom/triangle/GetPoints.js
- src/geom/triangle/InCenter.js
- src/geom/triangle/Random.js
- src/geom/triangle/RotateAroundPoint.js
- src/geom/triangle/Triangle.js
- src/math/Bernstein.js
- src/math/Matrix3.js
- src/math/Matrix4.js
- src/math/Quaternion.js
- src/math/Rotate.js
- src/math/RotateAround.js
- src/math/RotateAroundDistance.js
- src/math/TransformXY.js
- src/math/Vector2.js
- src/math/Vector3.js
- src/math/Vector4.js
- src/math/random-data-generator/RandomDataGenerator.js
- src/utils/array/Shuffle.js

</details>



Phaser provides a comprehensive suite of mathematical, geometric, and general utility functions and classes to support game development. This includes robust vector and matrix operations for transformations, various geometry primitives for collision detection and spatial reasoning, and a collection of general-purpose utilities for array manipulation, random data generation, and more. These systems are fundamental building blocks used throughout the Phaser engine, from rendering and physics to input handling and animation.

This page offers a high-level overview of these core components. For detailed information on specific classes and functions, please refer to their respective child pages.

## Math Library

The Phaser Math Library (`Phaser.Math`) provides a wide array of mathematical tools essential for game development. This includes classes for representing vectors and matrices in 2D, 3D, and 4D space, as well as a powerful seeded random data generator. It also offers various interpolation methods, easing functions, and utilities for angle manipulation and distance calculations. These components are crucial for handling transformations, physics calculations, animation curves, and generating procedural content.

For details on specific math functions, vector and matrix classes, random data generation, easing, and interpolation, see [Math Library](#11.1).

### Vector and Matrix Operations

Phaser provides dedicated classes for handling vector and matrix mathematics. These are optimized for performance and integrate seamlessly with the rendering and physics systems.

#### Vectors

- `Phaser.Math.Vector2`: Represents a 2D vector with `x` and `y` components [src/math/Vector2.js:32-70](). It is used for positions, directions, and velocities. Many APIs accept a `Vector2Like` object [src/math/Vector2.js:13-22]().
- `Phaser.Math.Vector3`: Represents a 3D vector with `x`, `y`, and `z` components [src/math/Vector3.js:38-86](). Essential for 3D transformations, camera unprojection, and normals [src/math/Vector3.js:13-27]().
- `Phaser.Math.Vector4`: Represents a 4D vector with `x`, `y`, `z`, and `w` components [src/math/Vector4.js:33-93](). Used for homogeneous coordinates, RGBA colors, and quaternions [src/math/Vector4.js:13-22]().

#### Matrices

- `Phaser.Math.Matrix3`: A 3x3 column-major matrix stored as a `Float32Array` of 9 values [src/math/Matrix3.js:28-42](). Typically used for 2D affine transformations and normal matrices [src/math/Matrix3.js:13-19]().
- `Phaser.Math.Matrix4`: A 4x4 column-major matrix stored as a `Float32Array` of 16 values [src/math/Matrix4.js:33-58](). This is the primary matrix class for WebGL rendering, supporting projection, view, and model matrices [src/math/Matrix4.js:16-24]().

#### Quaternions

- `Phaser.Math.Quaternion`: Represents a rotation in 3D space using four components (`x`, `y`, `z`, `w`) [src/math/Quaternion.js:45-102](). Quaternions avoid gimbal lock and provide smooth interpolation between orientations [src/math/Quaternion.js:28-34]().

### Random Data Generation

The `Phaser.Math.RandomDataGenerator` class provides a seeded random number generator [src/math/random-data-generator/RandomDataGenerator.js:29-105](). This allows for reproducible random sequences, which is invaluable for debugging and creating consistent procedural content. Access is typically via `Phaser.Math.RND` [src/math/random-data-generator/RandomDataGenerator.js:13-17]().

### Math Library Entity Map

The following diagram maps natural language mathematical concepts to their specific code entities in Phaser.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ["2D Point"]
        ["3D Rotation"]
        ["Seeded Randomness"]
        ["Transform Matrix"]
    end

    subgraph "Code Entity Space"
        ["Phaser.Math.Vector2"]
        ["Phaser.Math.Quaternion"]
        ["Phaser.Math.RandomDataGenerator"]
        ["Phaser.Math.Matrix4"]
    end

    ["2D Point"] --- ["Phaser.Math.Vector2"]
    ["3D Rotation"] --- ["Phaser.Math.Quaternion"]
    ["Seeded Randomness"] --- ["Phaser.Math.RandomDataGenerator"]
    ["Transform Matrix"] --- ["Phaser.Math.Matrix4"]
```

Sources:
- [src/math/Vector2.js:32-70]()
- [src/math/Vector3.js:38-86]()
- [src/math/Vector4.js:33-93]()
- [src/math/Matrix3.js:28-42]()
- [src/math/Matrix4.js:33-58]()
- [src/math/Quaternion.js:45-102]()
- [src/math/random-data-generator/RandomDataGenerator.js:29-105]()

## Geometry

Phaser's Geometry library (`Phaser.Geom`) provides a set of fundamental geometric primitives and utilities for working with shapes in 2D space. These primitives are used for defining areas, collision detection, hit testing, and drawing.

For detailed information on geometry primitives, intersection tests, and the Curves/Path system, see [Geometry](#11.2).

### Geometric Primitives

- `Phaser.Geom.Line`: Represents a finite line segment defined by two endpoints (`x1`, `y1`) and (`x2`, `y2`) [src/geom/line/Line.js:36-93]().
- `Phaser.Geom.Polygon`: Represents a closed shape defined by a series of connected straight lines [src/geom/polygon/Polygon.js:34-74](). Supports multiple input formats like strings or arrays [src/geom/polygon/Polygon.js:93-111]().
- `Phaser.Geom.Rectangle`: Represents an axis-aligned rectangle defined by `x`, `y`, `width`, and `height` [src/geom/rectangle/Rectangle.js:36-97](). Used extensively for bounds and viewports [src/geom/rectangle/Rectangle.js:16-25]().
- `Phaser.Geom.Triangle`: Represents a triangle defined by three vertices [src/geom/triangle/Triangle.js:37-120](). Useful for hit testing and defining spawn regions [src/geom/triangle/Triangle.js:16-24]().

### Geometry Class Relationships

This diagram illustrates how geometry primitives interact with mathematical vectors and internal utility functions.

```mermaid
graph TD
    subgraph "Geometry Primitives"
        ["Line"]
        ["Triangle"]
        ["Polygon"]
        ["Rectangle"]
    end

    subgraph "Internal Logic & Math"
        ["Vector2"]
        ["Contains"]
        ["GetPoints"]
        ["ShoelaceFormula"]
    end

    ["Line"] -- "uses" --> ["Vector2"]
    ["Triangle"] -- "calls" --> ["Contains"]
    ["Polygon"] -- "uses" --> ["ShoelaceFormula"]
    ["Rectangle"] -- "calls" --> ["GetPoints"]
```

Sources:
- [src/geom/line/Line.js:36-93]()
- [src/geom/polygon/Polygon.js:34-74]()
- [src/geom/triangle/Triangle.js:37-120]()
- [src/geom/rectangle/Rectangle.js:36-97]()

## Display Utilities

The Display Utilities (`Phaser.Display`) provide a collection of tools for managing colors, aligning display objects, and applying masks.

For details on color management, alignment, masking, and canvas utilities, see [Display Utilities](#11.3).

- `Phaser.Display.Color`: A class for representing and manipulating colors, supporting RGB and HSV.
- `Phaser.Display.GeometryMask`: A mask that uses a geometric shape to define visible areas.
- `Phaser.Display.CanvasPool`: Manages a pool of reusable HTML Canvas elements.

## Utility Functions

The `Phaser.Utils` and `Phaser.Structs` namespaces contain general-purpose utility functions and data structures.

For detailed information on array utilities, string utilities, object utilities, and specialized data structures, see [Utility Functions](#11.4).

### Specialized Data Structures

Phaser includes several optimized data structures designed for game loop environments:

| Class | Purpose | Source |
|-------|---------|--------|
| `List` | A generic, ordered collection of items. | [src/structs/List.js]() |
| `Map` | A custom map implementation storing key-value pairs. | [src/structs/Map.js]() |
| `ProcessQueue` | Safely manages item lifecycle during update loops. | [src/structs/ProcessQueue.js]() |
| `Size` | A structure for representing and scaling dimensions. | [src/structs/Size.js]() |

Sources:
- [src/structs/List.js:38-103]()
- [src/structs/Map.js:44-72]()
- [src/structs/ProcessQueue.js:40-107]()

---

