<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 8 Robotics Extensions and Asset Loading · fetched 2026-11-12 -->

# Robotics Extensions and Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d-f64/Cargo.toml
- crates/rapier2d/Cargo.toml
- crates/rapier3d-f64/Cargo.toml
- crates/rapier3d-meshloader/Cargo.toml
- crates/rapier3d-urdf/Cargo.toml
- crates/rapier3d/Cargo.toml

</details>



This section provides an overview of extension crates in the Rapier physics ecosystem that support the loading of robots and 3D mesh assets. These crates enable importing complex articulated systems and geometry from external file formats commonly used in robotics and graphics workflows. They extend the core Rapier 3D physics functionality by bridging XML or mesh data formats into rigid bodies, colliders, and joints ready for simulation.

All these extensions are **3D-only** and depend on the `rapier3d` crate.

---

## Purpose and Scope

Robotics and simulation applications often need to ingest data from robot description files or mesh asset files to recreate physical systems in Rapier. This section acts as a parent overview for the key extension crates that serve this purpose:

- Loading robot models described in URDF (Unified Robot Description Format) files.
- Parsing and loading robots and environments described using the MJCF (MuJoCo XML) format.
- Importing 3D mesh files (STL, Collada, Wavefront OBJ) as collider shapes or visual assets.

This page introduces these extensions at a high level and links to dedicated child pages for detailed documentation, usage examples, and design notes.

---

## Extension Crates in the Robotics Ecosystem

The robotics extensions are encapsulated into separate crates designed to modularly augment the core Rapier physics functionality:

| Extension Crate          | Functionality                           | Key Dependencies           |
|-------------------------|---------------------------------------|----------------------------|
| `rapier3d-urdf`         | URDF file loading and conversion       | `rapier3d`, `rapier3d-meshloader`, `urdf-rs` |
| `rapier3d-mjcf`         | MJCF XML parsing and robot loading     | `rapier3d`, `mjcf-rs`, `rapier3d-meshloader` |
| `rapier3d-meshloader`   | Importer for STL, Collada, OBJ formats | `rapier3d`, `mesh-loader`  |

These crates interact by:

- Parsing XML or mesh data into intermediate Rust representations.
- Converting those representations into Rapier simulation entities (rigid bodies, colliders, joints).
- Optionally loading referenced mesh files during robot import.

Their Rust workspace dependencies include optional features for mesh formats like STL, Collada, and Wavefront OBJ, selectable by feature flags for minimal builds.

### High-Level Architecture of Robotics Extensions

```mermaid
graph TB
    subgraph "Core Rapier 3D Physics"
        R3D["rapier3d<br/>Core Physics Engine"]
        PARRY["parry3d<br/>Collision Geometry"]
    end

    subgraph "Robotics Extension Crates"
        URDF["rapier3d-urdf<br/>URDF Loader"]
        MJCF["rapier3d-mjcf<br/>MJCF Loader"]
        MESH["rapier3d-meshloader<br/>Mesh File Loader"]
    end

    subgraph "External Parsers"
        URDF_RS["urdf-rs<br/>URDF XML Parser"]
        MJCF_RS["mjcf-rs<br/>MJCF XML Parser"]
        MESH_LOADER["mesh-loader<br/>Multi-format Mesh Parser"]
    end

    R3D --> PARRY

    URDF --> R3D
    MJCF --> R3D
    MESH --> R3D

    URDF --> URDF_RS
    MJCF --> MJCF_RS

    URDF --> MESH
    MJCF --> MESH
    MESH --> MESH_LOADER
```

---

## Data Flow from Input Files to Rapier Entities

The robotics extensions convert various input file formats into collections of Rapier physics components ready for simulation. The following diagram illustrates the overall input to output flow:

```mermaid
flowchart LR
    subgraph "Input Files"
        URDF_FILE["URDF File (.urdf XML)"]
        MJCF_FILE["MJCF File (.xml)"]
        MESH_FILE["Mesh Files (.stl, .dae, .obj)"]
    end

    subgraph "Parsing & Intermediate Data"
        URDF_PARSE["urdf_rs Parser"]
        URDF_MODEL["urdf_rs::Robot"]
        MJCF_PARSE["mjcf-rs Parser"]
        MJCF_MODEL["mjcf-rs Parsed Model"]
        MESH_LOAD["mesh-loader Loader"]
        MESH_RAW["Raw Mesh"]
    end

    subgraph "Conversion to Rapier Entities"
        URDF_CONVERT["UrdfRobot::from_robot"]
        MJCF_CONVERT["MjcfRobot::from_parsed"]
        MESH_CONVERT["MeshConverter::convert"]
    end

    subgraph "Rapier Simulation Sets"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        IJS["ImpulseJointSet"]
        MJS["MultibodyJointSet"]
    end

    URDF_FILE --> URDF_PARSE --> URDF_MODEL --> URDF_CONVERT
    MJCF_FILE --> MJCF_PARSE --> MJCF_MODEL --> MJCF_CONVERT
    MESH_FILE --> MESH_LOAD --> MESH_RAW --> MESH_CONVERT

    URDF_CONVERT -.->|Loads Mesh References| MESH_LOAD
    URDF_CONVERT -->|Insert Impulse Joints| RBS & CS & IJS
    URDF_CONVERT -->|Insert Multibody Joints| RBS & CS & MJS

    MJCF_CONVERT -->|Insert Entities| RBS & CS & IJS & MJS
    MESH_CONVERT --> CS
```

---

## Code-Level Entity Mapping: Robots and Joints

Both URDF and MJCF loaders convert high-level XML robot descriptions — consisting of links, joints, and geometric shapes — into collections of physics objects with two main insertion strategies:

- **Impulse Joints**: Acts like standard Rapier impulse joints between rigid bodies.
- **Multibody Joints**: Uses Rapier’s Multibody articulation system for reduced-coordinate articulated bodies.

Loader options control this insertion behavior alongside scaling, twisting conventions, and joint actuation parameters.

```mermaid
graph TB
    subgraph "XML Robot Model"
        LINK_GEOS["Links and Geoms"]
        JOINTS["Joints"]
    end

    subgraph "Loader Options"
        URDF_OPTS["UrdfLoaderOptions"]
        MJCF_OPTS["MjcfLoaderOptions"]
        MB_OPTS["UrdfMultibodyOptions"]
    end

    subgraph "Conversion"
        URDF_FROM_STR["UrdfRobot::from_str"]
        MJCF_FROM_STR["MjcfRobot::from_str"]
        INSERT_IMPULSE["insert_using_impulse_joints"]
        INSERT_MULTIBODY["insert_using_multibody_joints"]
    end

    subgraph "Resulting Physics Entities"
        RB["RigidBody"]
        CO["Collider"]
        IJ["ImpulseJoint"]
        MJ["MultibodyJoint"]
    end

    LINK_GEOS --> URDF_FROM_STR
    JOINTS --> URDF_FROM_STR
    URDF_OPTS --> URDF_FROM_STR
    URDF_FROM_STR --> INSERT_IMPULSE
    URDF_FROM_STR --> INSERT_MULTIBODY
    MB_OPTS --> INSERT_MULTIBODY
    INSERT_IMPULSE --> RB & CO & IJ
    INSERT_MULTIBODY --> RB & CO & MJ
```

---

## Mesh Loading and Asset Handling

The `rapier3d-meshloader` crate focuses on loading and converting 3D mesh assets from standard file formats into `SharedShape` objects used in collider construction. It supports:

- **File formats**: STL (`.stl`), Collada (`.dae`), Wavefront OBJ (`.obj`)
- **Conversion callbacks** that enable shape post-processing depending on use cases (convex hull, triangle mesh, etc.)

The mesh loader is integral during URDF and MJCF robot import to provide geometry referenced by links.

```mermaid
graph TB
    subgraph "Supported Mesh Formats"
        STL[".stl"]
        COLLADA[".dae"]
        OBJ[".obj"]
    end

    subgraph "Mesh Loading Flow"
        LOAD_PATH["load_from_path()"]
        LOAD_RAW["load_from_raw_mesh()"]
        CONVERTER["MeshConverter - converts RawMesh"]
    end

    subgraph "Output Shape"
        SHAPE["LoadedShape<br/>SharedShape, Pose, Material"]
    end

    STL & COLLADA & OBJ --> LOAD_PATH --> LOAD_RAW --> CONVERTER --> SHAPE
```

---

## Relationship Summary and Further Exploration

Together, these extension crates enable a complete workflow for robotics simulation and 3D asset integration:

- **URDF & MJCF loaders** provide high-level robotics declarative formats as physics models.
- **Mesh loader** supports complex shape geometry for colliders.
- They are all designed as modular, optional extensions to keep the core Rapier lightweight.

For detailed usage instructions, API references, and configuration options, please refer to the dedicated child pages:

- [URDF Robot Loading](#8.1) — Detailed API and conversion features for `rapier3d-urdf`.
- [MJCF Robot Loading](#8.2) — Parsing, features, and usage of `rapier3d-mjcf`.
- [Mesh Loading and Assets](#8.3) — Supported formats, converter usage, and asset details in `rapier3d-meshloader`.

---

# Child Pages

### 8.1 URDF Robot Loading
Deep dive into `rapier3d-urdf`: `UrdfRobot` structure, loader options, multibody vs impulse joint insertion strategies, link squeezing optimization, RPY angle conventions, mesh scaling and loading.

### 8.2 MJCF Robot Loading
Explore `mjcf-rs` parser and `rapier3d-mjcf` loader: supported geometry, joints, mass and actuator models, runtime hooks, and example integrations from MuJoCo Menagerie.

### 8.3 Mesh Loading and Assets
Details on `rapier3d-meshloader` support for STL, Collada, OBJ formats, the converter callback mechanism, `MeshConverter` post-processing shapes, and descriptions of assets provided in the `assets/` directory.

---

**Sources:**  
- [crates/rapier3d-urdf/Cargo.toml:1-30]()  
- [crates/rapier3d-meshloader/Cargo.toml:1-27]()  
- [crates/rapier3d-urdf/src/lib.rs:1-30, 54-124, 211-261, 337-429]()  
- [crates/rapier3d-meshloader/src/lib.rs:1-40, 48-73]()  
- [.github/workflows/rapier-ci-build.yml:26-43]()

---

