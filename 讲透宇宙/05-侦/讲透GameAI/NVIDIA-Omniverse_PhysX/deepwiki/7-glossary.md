<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h
- blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h
- blast/include/extensions/serialization/NvBlastExtSerialization.h
- blast/include/extensions/shaders/NvBlastExtDamageShaders.h
- blast/include/extensions/stress/NvBlastExtStressSolver.h
- blast/include/globals/NvBlastAllocator.h
- blast/include/globals/NvBlastGlobals.h
- blast/include/globals/NvCMath.h
- blast/include/lowlevel/NvBlast.h
- blast/include/lowlevel/NvBlastTypes.h
- blast/include/toolkit/NvBlastTk.h
- blast/include/toolkit/NvBlastTkFramework.h
- blast/include/toolkit/NvBlastTkGroup.h
- blast/include/toolkit/NvBlastTkJoint.h

</details>



This glossary defines technical terms, architectural components, and data structures specific to the Blast SDK within the PhysX repository. It serves as a reference for onboarding engineers to map conceptual destruction terminology to specific code entities and interfaces.

## Core Simulation Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Asset** | An immutable template for a destructible object, containing chunk and bond hierarchies. | `NvBlastAsset` [blast/include/lowlevel/NvBlast.h:52-101]() |
| **Family** | An instance of an Asset in the simulation world. It tracks the current state of destruction for a specific object. | `NvBlastFamily` [blast/include/lowlevel/NvBlast.h:105-148]() |
| **Actor** | A single physical part of a destructible. When an actor is damaged, it may split into multiple new actors. | `NvBlastTkActor` [blast/include/toolkit/NvBlastTk.h:45-45]() |
| **Chunk** | A piece of the asset. Chunks are hierarchical; leaf chunks are the smallest pieces, while parent chunks represent grouped geometry. | `NvBlastChunk` [blast/include/lowlevel/NvBlastTypes.h:155-186]() |
| **Bond** | The interface between two support chunks. Bonds have health and can be broken by damage or stress. | `NvBlastBond` [blast/include/lowlevel/NvBlastTypes.h:192-213]() |
| **Support Graph** | A graph where nodes represent "support chunks" and edges represent bonds. It is used to calculate connectivity and island discovery. | `NvBlastSupportGraph` [blast/include/lowlevel/NvBlastTypes.h:217-230]() |

**Sources:** [blast/include/lowlevel/NvBlast.h:52-148](), [blast/include/lowlevel/NvBlastTypes.h:155-230](), [blast/include/toolkit/NvBlastTk.h:43-48]()

---

## Authoring and Fracture Terms

### Fracture Concepts
*   **FractureTool**: The primary interface for performing boolean operations and Voronoi partitioning on meshes to create destructible hierarchies. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:76-115]()
*   **Voronoi Sites**: Points in space used to generate Voronoi cells. The `VoronoiSitesGenerator` handles the placement of these sites inside a mesh volume. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:231-239]()
*   **Slicing**: A fracture method that cuts a mesh using planes, often configured with noise for irregular surfaces. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:159-180]()
*   **Cutout**: A fracture method that uses a 2D pattern (bitmap or vector) projected through a mesh to create specific shapes (e.g., bullet holes). [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]()

### Bond Generation
*   **EXACT Mode**: A bond generation mode that searches for common surfaces between chunk meshes. [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:52-61]()
*   **AVERAGE Mode**: A bond generation mode where the interface is approximated by projections or intersections with a midplane. [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:53-61]()

**Fracture Authoring Data Flow**
The following diagram shows how raw mesh data is transformed into a Blast Asset through the authoring extensions.

```mermaid
graph TD
    subgraph "Authoring Extension Space"
        A["Mesh (Raw Geometry)"] --> B["FractureTool"]
        B --> C["VoronoiSitesGenerator"]
        B --> D["SlicingConfiguration"]
        B --> E["CutoutSet"]
        B --> F["finalizeFracturing()"]
    end

    subgraph "Bond Generation Space"
        F --> G["BlastBondGenerator"]
        G --> H["BondGenerationConfig (EXACT/AVERAGE)"]
        H --> I["buildDescFromInternalFracture()"]
    end

    subgraph "Low-Level Asset Space"
        I --> J["NvBlastAssetDesc"]
        J --> K["NvBlastCreateAsset()"]
        K --> L["NvBlastAsset"]
    end
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:76-239](), [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:51-110](), [blast/include/lowlevel/NvBlast.h:78-101]()

---

## Damage and Stress Systems

### Damage Shaders
Shaders are functions that translate a "Damage Description" (like a radial explosion) into health reduction on bonds and chunks.
*   **Radial Damage**: Damage applied within a spherical or capsule-shaped volume. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:126-135]()
*   **Falloff/Cutter**: Specific shader implementations that determine how damage intensity decreases over distance. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-147]()

### Stress Solver
The `ExtStressSolver` calculates the structural integrity of an object based on external forces (gravity, impact) and bond strength.
*   **Elastic Limit**: The pressure threshold below which no permanent damage is done to bonds. [blast/include/extensions/stress/NvBlastExtStressSolver.h:64-64]()
*   **Fatal Limit**: The pressure threshold above which a bond is immediately broken. [blast/include/extensions/stress/NvBlastExtStressSolver.h:65-65]()
*   **Graph Reduction**: An optimization that merges nodes in the support graph to speed up the solver. [blast/include/extensions/stress/NvBlastExtStressSolver.h:61-61]()

**Stress and Damage Code Entities**
```mermaid
graph LR
    subgraph "Damage Application"
        DS["NvBlastExtRadialDamageDesc"] --> Shader["NvBlastExtFalloffGraphShader"]
        Shader --> CB["NvBlastFractureBuffers"]
    end

    subgraph "Structural Stress"
        Solver["ExtStressSolver"] --> Settings["ExtStressSolverSettings"]
        Force["ExtForceMode"] --> Solver
        Solver --> Commands["generateFractureCommands()"]
    end

    CB --> LL["NvBlastFamilyApplyFracture()"]
    Commands --> LL
```
**Sources:** [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:129-147](), [blast/include/extensions/stress/NvBlastExtStressSolver.h:58-115]()

---

## Global Utilities and Serialization

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **ExtSerialization** | Manager for converting Blast objects to/from persistent buffers (e.g., Cap'n Proto). | `Nv::Blast::ExtSerialization` [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143]() |
| **Allocator** | Global callback interface for 16-byte aligned memory management. | `NvBlastGlobalSetAllocatorCallback` [blast/include/globals/NvBlastGlobals.h:55-55]() |
| **SpatialAccelerator** | Interface for spatial data structures (Grids, BBox) used to optimize authoring booleans. | `Nv::Blast::SpatialAccelerator` [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-83]() |
| **NvcVec3 / NvcPlane** | Basic math types used across the SDK to avoid heavy external dependencies. | `NvCTypes.h` (referenced in [blast/include/globals/NvCMath.h:34-34]()) |

### Serialization Encodings
The SDK supports multiple formats for saving assets:
*   **CapnProtoBinary**: `NVBLAST_FOURCC('C', 'P', 'N', 'B')` [blast/include/extensions/serialization/NvBlastExtSerialization.h:52-52]()
*   **RawBinary**: `NVBLAST_FOURCC('R', 'A', 'W', ' ')` [blast/include/extensions/serialization/NvBlastExtSerialization.h:53-53]()

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143](), [blast/include/globals/NvBlastGlobals.h:50-56](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-83]()