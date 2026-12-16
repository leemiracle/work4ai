<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 4 Entity System · fetched 2026-11-12 -->

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/base_entity.py

</details>



## Purpose and Scope
The Entity System provides the primary architectural interface for representing physical objects—such as articulated robots, rigid bodies, deformable solids, particles, fluids, and static tools—within Genesis. An entity encapsulates geometry, material properties, visual appearance, and solver-specific state. This parent page provides an overview of how entities are structured (`genesis/engine/entities/base_entity.py:28-56]`), how geometries and assets are defined and loaded, and how states are queried and controlled. For deep technical details, refer to the child pages:
- [Entity Architecture and Types](#4.1)
- [Morphs and Geometry Definition](#4.2)
- [Asset Loading and Parsing](#4.3)
- [State Queries and Control](#4.4)

Sources: [genesis/engine/entities/base_entity.py:27-56]()

## Entity Architecture and Types
Genesis routes entity creation through `Scene.add_entity()`, dispatching to specific physics solvers based on the supplied `Material` [genesis/engine/entities/base_entity.py:32-55](). Each material type maps to a corresponding entity class managed by its respective solver (e.g., `RigidEntity` via `RigidSolver`, `FEMEntity` via `FEMSolver`).

**Diagram: Entity Routing and Class Hierarchy**
```mermaid
graph TB
    subgraph "EntityCreation"
        A["Scene.add_entity"] --> B["Entity.__init__"]
        B --> C["RigidEntity"]
    end
    subgraph "SolverMapping"
        E["RigidMaterial"] --> F["RigidSolver"]
        G["FEMMaterial"] --> H["FEMSolver"]
    end
    C -.-> E
    C -.-> G
```
Sources: [genesis/engine/entities/base_entity.py:27-56]()

For a comprehensive breakdown of entity hierarchies, component structures (`Links`, `Geoms`, `Joints`), heterogeneous variants, and lifecycles, see [Entity Architecture and Types](#4.1).

## Morphs and Geometry Definition
The `Morph` base class and its subclasses define the initial geometry, position, orientation, and offsets of an entity independently of backend solver choices [genesis/options/morphs.py:70-116](). Morphs encapsulate shape primitives (boxes, spheres, cylinders, planes), volumetric meshes, terrain generators, and file-based descriptions.

Underneath the morph layer, Genesis uses the `Mesh` class to wrap `trimesh.Trimesh` objects, handling operations like convexification, decimation, watertightening, and SDF caching [genesis/engine/mesh.py:31-72]().

**Diagram: Morph and Mesh Pipeline**
```mermaid
graph LR
    M["Morph"] --> N["Mesh"]
    N --> O["trimesh.Trimesh"]
    N --> P["convexify"]
    N --> Q["watertighten"]
    N --> R["decimate"]
```
Sources: [genesis/options/morphs.py:70-116](), [genesis/engine/mesh.py:31-72]()

For detailed documentation on primitive generation, mesh processing, and terrain options, see [Morphs and Geometry Definition](#4.2).

## Asset Loading and Parsing
Genesis supports loading complex multi-body systems and assets from standard file formats including URDF, MJCF (MuJoCo), USD, glTF, and raw mesh files. The asset pipeline parses hierarchy descriptions, resolves inertial properties, handles mesh conversions, and initializes link-joint trees.

For details on the asset loading workflows, parsers, and conversion utilities, see [Asset Loading and Parsing](#4.3).

Sources: [genesis/options/morphs.py:2-6]()

## State Queries and Control
Entities provide uniform interfaces to query spatial states (positions, quaternions, velocities) and configuration coordinates (`get_qpos()`, `get_qvel()`) across batched parallel environments. Control inputs (such as position, velocity, and force commands) are tracked using a decorator-based tape mechanism (`@tracked`) to support differentiable physics and gradient computations.

**Diagram: State Query and Control Flow**
```mermaid
graph TB
    S["Entity State Methods"] --> T["get_pos / get_quat"]
    S --> U["get_vel / get_ang"]
    V["Control Inputs"] --> W["tracked"]
    W --> X["_update_tgt"]
    X --> Y["RigidSolver"]
```
Sources: [genesis/engine/entities/base_entity.py:144-168]()

For complete documentation on querying states, contact info, control application, and domain randomization, see [State Queries and Control](#4.4).

---

