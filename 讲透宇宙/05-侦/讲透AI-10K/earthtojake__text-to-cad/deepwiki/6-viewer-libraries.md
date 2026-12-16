<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 6 Viewer Libraries · fetched 2026-11-19 -->

# Viewer Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The `viewer/lib` directory contains the core logic for processing CAD data, simulating kinematics, and managing the state of the 3D workbench. These modules are framework-agnostic utilities—primarily housed within `packages/cadjs` [packages/cadjs/package.json:2-6]()—used by the React components to transform raw assets (GLB, DXF, URDF) into interactive, selectable, and animatable scene entities.

### Data Flow Overview

The following diagram illustrates how natural language concepts are mapped to specific code modules and data structures within the viewer libraries.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ASS["'Assembly structure'"]
        NL_JOINT["'Joint movement'"]
        NL_PICK["'Clicking a face'"]
        NL_PERSIST["'Saving my work'"]
    end

    subgraph "Code Entity Space"
        LIB_ASS["buildAssemblyMeshData()"]
        LIB_KIN["solveUrdfLinkWorldTransforms()"]
        LIB_SEL["runtime.js (Selector Runtime)"]
        LIB_PER["writeCadWorkspaceSessionState()"]
        
        DATA_TOP["topology.json"]
        DATA_URDF["urdfData"]
        DATA_REF["@cad[...] tokens"]
    end

    NL_ASS --> LIB_ASS
    LIB_ASS --> DATA_TOP
    
    NL_JOINT --> LIB_KIN
    LIB_KIN --> DATA_URDF
    
    NL_PICK --> LIB_SEL
    LIB_SEL --> DATA_REF
    
    NL_PERSIST --> LIB_PER
```
**Sources:** [packages/cadjs/package.json:6-18](), [packages/cadjs/src/index.js:1-15]()

---

## Assembly Mesh Data
The Assembly Mesh Data library handles the transformation of multi-part CAD assemblies into a single, GPU-optimized vertex buffer. It uses a two-pass memory allocation strategy to merge disparate GLB files into a unified mesh while maintaining the ability to select individual parts.

*   **Key Functions**: `buildAssemblyMeshData`, `flattenAssemblyLeafParts`, `assemblyCompositionMeshRequests`.
*   **Core Concepts**:
    *   **World-Transform Application**: Vertices are transformed from local part space to assembly world space to ensure correct positioning in the global scene.
    *   **Per-Part Selection**: The library tracks vertex and triangle offsets, enabling the GPU to map a clicked pixel back to a specific `nodeId` via the `buildAssemblyLeafToNodePickMap`.
    *   **Asset Signatures**: Uses specialized hashing to uniquely identify assembly versions for caching and persistence.

For details, see [Assembly Mesh Data](#6.1).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:110-116](), [packages/cadjs/src/lib/entryAssets.test.js:51-60]()

---

## URDF Kinematics and Joint Animation
This library provides a forward kinematics (FK) engine for articulated robots. It parses URDF XML into a structured `urdfData` object and calculates the world-space positions of all links based on joint values.

*   **Key Functions**: `solveUrdfLinkWorldTransforms`, `poseUrdfMeshData`, `buildUrdfMeshData`, `parseUrdf`.
*   **Core Concepts**:
    *   **DFS Solver**: The engine uses a depth-first search to propagate transforms from the root link down the kinematic chain.
    *   **Joint Types**: Supports `revolute`, `continuous`, `prismatic`, and `fixed` joints, as well as `mimic` joint resolution.
    *   **Animation**: The `jointAnimation` module handles intro sequences and automated posing.

For details, see [URDF Kinematics and Joint Animation](#6.2).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:102-108](), [packages/cadjs/src/lib/entryAssets.js:133-140](), [packages/cadjs/src/lib/entryAssets.test.js:89-104]()

---

## Selector Runtime and CAD Refs
The Selector Runtime is the bridge between the 3D viewport and the CAD code. It translates raw GPU intersection data into human-readable `@cad[...]` tokens.

*   **Key Files**: `viewer/lib/selectors/runtime.js`, `viewer/lib/selectors/cadRefs.js`.
*   **Core Concepts**:
    *   **Tokenization**: Functions like `buildCadRefToken` and `parseCadRefToken` manage the string representation of geometry references (occurrence, face, edge, vertex).
    *   **Topology Resolution**: Fetches mapping data required to resolve GPU indices to CAD features defined in the `topology.json` artifacts.
    *   **Caching**: `renderAssetClient` provides a caching layer for topology and mesh data.

For details, see [Selector Runtime and CAD Refs](#6.3).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:94-96](), [packages/cadjs/src/lib/entryAssets.js:118-120](), [packages/cadjs/src/lib/entryAssets.js:141-147]()

---

## DXF Parsing and Preview
The DXF library enables the viewer to render 2D technical drawings and provide a 3D "preview" of sheet metal parts via extrusion.

*   **Key Functions**: `parseDxf`, `buildPreviewMesh`.
*   **Core Concepts**:
    *   **Entity Support**: Parses `LINE`, `ARC`, `CIRCLE`, and `LWPOLYLINE` entities.
    *   **Layer Semantics**: Distinguishes between "cut" layers and "bend" layers to simulate 3D folding using `DxfBendSettings`.
    *   **UI Integration**: Powers the `DxfFileSheet` component for interactive previewing.

For details, see [DXF Parsing and Preview](#6.4).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:157-159](), [packages/cadjs/src/lib/entryAssets.test.js:83-83]()

---

## Workbench Persistence
Persistence utilities manage the serialization of the user's workspace, including open tabs, camera positions, and freehand annotations. It uses a schema-driven approach to normalize state stored in `localStorage` and `sessionStorage`.

*   **Key Functions**: `readCadWorkspaceSessionState`, `writeCadWorkspaceSessionState`.
*   **Core Concepts**:
    *   **Schema Validation**: Uses `TAB_STATE_SCHEMA` and `GLOBAL_STATE_SCHEMA` to ensure data integrity.
    *   **Drawing Persistence**: Stores `DrawingStrokes` including `SurfaceLine` data (UV coordinates and face tokens) to keep annotations pinned to geometry.
    *   **Overrides**: Handles file-specific overrides, such as DXF bend settings or URDF joint poses.

For details, see [Workbench Persistence](#6.5).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:118-120](), [packages/cadjs/src/lib/entryAssets.test.js:89-90]()

---

### Library Inter-dependencies

The libraries interact to form the complete viewer runtime. `packages/cadjs` serves as the shared, UI-agnostic foundation exported for use in the main viewer and documentation site [packages/cadjs/package.json:1-19]().

**Internal Library Dependencies**
```mermaid
graph LR
    subgraph "viewer/lib & packages/cadjs"
        PERS["persistence.js"]
        SEL["selectors/runtime.js"]
        ASS["assembly/meshData.js"]
        KIN["urdf/kinematics.js"]
        DXF["dxf/parser.js"]
        ASSETS["entryAssets.js"]
    end

    PERS -- "Restores selection" --> SEL
    SEL -- "References parts in" --> ASS
    ASS -- "Uses math from" --> KIN
    DXF -- "Feeds 3D preview" --> ASS
    ASSETS -- "Provides URLs/Hashes to" --> PERS
    ASSETS -- "Provides URLs/Hashes to" --> SEL
```
**Sources:** [packages/cadjs/package.json:7-19](), [packages/cadjs/src/lib/entryAssets.js:1-5]()

---

