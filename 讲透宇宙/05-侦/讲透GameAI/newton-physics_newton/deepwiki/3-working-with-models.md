<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 3 Working with Models · fetched 2026-11-12 -->

# Working with Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page provides an overview of the model creation and asset ingestion systems in Newton. Building simulation scenes involves accumulating geometric, kinematic, and physical definitions using the `ModelBuilder` class [newton/_src/sim/builder.py:4-4](), which compiles them into an immutable `Model` object suitable for batched GPU execution [newton/_src/sim/model.py:134-142]().

As a parent page, this document outlines the high-level approaches and links to dedicated child pages for deep technical details:
- For file-format specific ingestion (MJCF, USD, URDF, and deformables), see [Importing Models from External Formats](#3.1).
- For procedural construction using builder methods, see [Creating Models Programmatically](#3.2).
- For geometry types, collision properties, and BVH setup, see [Geometry System and Shapes](#3.3).
- For physical parameters like friction, restitution, and stiffness, see [Material Properties and Physics Parameters](#3.4).
- For batched state access and operations on articulated trees, see [ArticulationView Selection API](#3.5).

---

## Model Creation Architecture

Newton supports two primary workflows for assembling simulation models: importing from standard file formats and programmatic construction via the Python API [newton/_src/sim/builder.py:4-4](). Both workflows populate the same underlying `ModelBuilder` state arrays, ensuring a unified representation before finalization [newton/_src/sim/model.py:134-142]().

**Diagram: "ModelConstructionPipeline"**
```mermaid
graph TB
    subgraph "Asset Sources"
        USD[""USD Files (*.usda, *.usd)""]
        URDF[""URDF Files (*.urdf)""]
        MJCF[""MJCF Files (*.xml)""]
        API[""Programmatic API (Python)""]
    end
    
    subgraph "Builder Layer"
        BUILDER[""ModelBuilder (newton/_src/sim/builder.py)""]
    end
    
    subgraph "Compilation"
        FINALIZE[""finalize() (newton/_src/sim/model.py)""]
    end
    
    subgraph "Runtime Representation"
        MODEL[""Model (newton/_src/sim/model.py)""]
    end
    
    USD --> BUILDER
    URDF --> BUILDER
    MJCF --> BUILDER
    API --> BUILDER
    
    BUILDER --> FINALIZE
    FINALIZE --> MODEL
```
Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/sim/model.py:134-142]()

---

## Importing Models from External Formats

External file parsers allow loading industry-standard robot descriptions and scene files directly into a `ModelBuilder` instance [newton/_src/sim/builder.py:4-4](). Newton supports USD (including physics schemas and deformables), URDF (link-joint hierarchies), and MJCF (MuJoCo XML with constraints, actuators, and compiler balance settings via `parse_mjcf` and `ModelBuilder.add_mjcf`) [newton/_src/utils/import_mjcf.py:24-36]().

**Diagram: "ImportParserBridge"**
```mermaid
graph LR
    subgraph "External Format Parsers"
        MJCF_PARSER[""parse_mjcf (newton/_src/utils/import_mjcf.py)""]
        USD_RESOLVER[""SchemaResolver (newton/_src/usd/schema_resolver.py)""]
    end
    
    subgraph "Builder Integration"
        BUILDER[""ModelBuilder (newton/_src/sim/builder.py)""]
        EQ_REG[""_register_equality_constraint_attributes (newton/_src/solvers/mujoco/equality.py)""]
    end
    
    MJCF_PARSER --> BUILDER
    USD_RESOLVER --> BUILDER
    BUILDER --> EQ_REG
```
Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/utils/import_mjcf.py:24-36](), [newton/_src/solvers/mujoco/equality.py:45-73]()

For detailed configuration options, schema resolvers, and import flags, see [Importing Models from External Formats](#3.1).

Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/utils/import_mjcf.py:24-36](), [newton/_src/solvers/mujoco/equality.py:45-73]()

---

## Creating Models Programmatically

For procedural generation, custom mechanisms, or reinforcement learning environments, models can be constructed directly using the `ModelBuilder` API [newton/_src/sim/builder.py:4-4](). Methods such as `add_body()`, `add_joint_*()`, and `add_shape_*()` allow fine-grained control over links, joints, and collision geometry.

For a complete guide on programmatic construction and graph assembly, see [Creating Models Programmatically](#3.2).

Sources: [newton/_src/sim/builder.py:4-4]()

---

## Geometry System and Shapes

Newton's geometry system supports rigid primitives (boxes, spheres, capsules, cylinders, planes), triangle meshes, Signed Distance Fields (SDFs), and heightfields [newton/_src/sim/builder.py:43-58](). Shapes are attached to rigid bodies and decorated with collision flags and spatial transformations.

For details on mesh utilities, BVH acceleration, and volumetric representations, see [Geometry System and Shapes](#3.3).

Sources: [newton/_src/sim/builder.py:43-58]()

---

## Material Properties and Physics Parameters

Physical behavior at contact interfaces and joints is governed by material attributes such as Coulomb friction (`mu`), torsional/rolling friction, restitution, and contact stiffness/damping (`ke`, `kd`) [newton/_src/sim/builder.py:100-120](). These parameters can be configured globally via default configurations or overridden per-shape, with inertia verification and validation handled by internal kernel utilities [newton/_src/geometry/inertia.py:71-79]().

For an in-depth explanation of physical parameters and solver application, see [Material Properties and Physics Parameters](#3.4).

Sources: [newton/_src/sim/builder.py:100-120](), [newton/_src/geometry/inertia.py:71-79]()

---

## ArticulationView Selection API

Once a model containing articulated trees is finalized, the `ArticulationView` interface provides batched access to joint states, generalized coordinates, and control forces across specific articulation subsets. It manages caching and layout validation for high-performance parallel simulation.

For code examples and interface documentation, see [ArticulationView Selection API](#3.5).

Sources: [newton/_src/sim/builder.py:4-4]()

---

