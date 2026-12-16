<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 5 Blast Extensions API · fetched 2026-11-12 -->

# Blast Extensions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/assetutils/NvBlastExtAssetUtils.h
- blast/include/extensions/authoring/NvBlastExtAuthoring.h
- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h

</details>



## Purpose and Scope

The Blast Extensions API (BlastExt) provides specialized functionality built on top of the Blast low-level API and BlastTk toolkit. Extensions are modular libraries that handle specific tasks such as asset authoring, asset manipulation, serialization, stress simulation, and data export. This page provides an overview of the extension ecosystem and its architecture.

For detailed API documentation of individual extensions, see:
- [NvBlastExtAssetUtils](#5.1) — Asset manipulation and merging utilities
- [NvBlastExtAuthoring](#5.2) — Complete authoring pipeline API
- [NvBlastExtAuthoringBondGenerator](#5.3) — Bond generation between chunks
- [NvBlastExtAuthoringBooleanTool](#5.4) — Boolean operations on meshes
- [NvBlastExtAuthoringCutout](#5.5) — Cutout-based fracturing from bitmaps

For information about core Blast concepts, see [Core Concepts](#3.1). For serialization details, see [Serialization](#3.4).

---

## Extension Architecture

The Blast SDK implements a three-tier architecture where extensions sit alongside or above the BlastTk layer, providing specialized capabilities without adding complexity to the core libraries.

### Extension Layering Diagram

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Extension Layer - BlastExt"
        ExtAuth["NvBlastExtAuthoring"]
        ExtAsset["NvBlastExtAssetUtils"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtExport["NvBlastExtExporter"]
        ExtPx["NvBlastExtPx"]
    end
    
    subgraph "High-Level Toolkit"
        BlastTk["BlastTk Library"]
    end
    
    subgraph "Low-Level Core"
        LowLevel["Blast Low-Level API"]
        NvBlastAsset["NvBlastAsset"]
        NvBlastFamily["NvBlastFamily"]
    end
    
    App --> ExtAuth
    App --> ExtAsset
    App --> ExtSer
    App --> ExtStress
    App --> ExtExport
    App --> ExtPx
    
    ExtAuth --> LowLevel
    ExtAsset --> LowLevel
    ExtSer --> BlastTk
    ExtSer --> LowLevel
    ExtStress --> LowLevel
    ExtPx --> BlastTk
    ExtExport --> ExtAuth
    
    BlastTk --> LowLevel
    LowLevel --> NvBlastAsset
    LowLevel --> NvBlastFamily
```

**Sources:** [blast/docs/CHANGELOG.md:112-115](), [blast/docs/CHANGELOG.md:383-391](), [blast/docs/CHANGELOG.md:519-530]()

---

## Extension Overview

The BlastExt libraries are organized by functionality and major dependencies. The following table summarizes the available extensions:

| Extension | Purpose | Primary Dependencies | Key Use Cases |
|-----------|---------|---------------------|---------------|
| **NvBlastExtAssetUtils** | Asset manipulation and merging | Low-level API | Adding external bonds, merging multiple assets, transforming asset geometry |
| **NvBlastExtAuthoring** | Content creation pipeline | Low-level API, VHACD | Fracturing meshes, generating collision geometry, creating Blast assets |
| **NvBlastExtSerialization** | Universal serialization format | Cap'n Proto, BlastTk, Low-level | Saving/loading assets and families in .blast format |
| **NvBlastExtStress** | Physics-independent stress calculation | Low-level API | Computing bond forces and stress-based damage |
| **NvBlastExtExporter** | Collision data export | Authoring extension | Exporting collision hulls to JSON or FBX formats |
| **NvBlastExtPx** | PhysX integration | BlastTk, PhysX SDK | Creating PhysX rigid bodies from Blast actors |

**Sources:** [blast/docs/CHANGELOG.md:383-391](), [blast/docs/CHANGELOG.md:519-530]()

---

## Key Extension APIs

### NvBlastExtAssetUtils API Functions

The AssetUtils extension provides functions for manipulating `NvBlastAsset` structures without requiring a full authoring pipeline.

```mermaid
graph LR
    subgraph "NvBlastExtAssetUtils Functions"
        AddBonds["NvBlastExtAssetUtilsAddExternalBonds()"]
        CreateDesc["NvBlastExtAssetUtilsCreateDesc()"]
        MergeAssets["NvBlastExtAssetUtilsMergeAssets()"]
        TransformAsset["NvBlastExtAssetTransformInPlace()"]
    end
    
    subgraph "Input Data"
        OrigAsset["NvBlastAsset*"]
        BondData["NvBlastExtAssetUtilsBondDesc"]
        Transforms["Scale/Rotation/Translation"]
        MultiAssets["Multiple NvBlastAsset*"]
    end
    
    subgraph "Output Data"
        ModifiedAsset["Modified NvBlastAsset*"]
        AssetDesc["NvBlastAssetDesc"]
        MergedAsset["Merged NvBlastAsset*"]
    end
    
    OrigAsset --> AddBonds
    BondData --> AddBonds
    AddBonds --> ModifiedAsset
    
    OrigAsset --> CreateDesc
    CreateDesc --> AssetDesc
    
    MultiAssets --> MergeAssets
    BondData --> MergeAssets
    Transforms --> MergeAssets
    MergeAssets --> MergedAsset
    
    OrigAsset --> TransformAsset
    Transforms --> TransformAsset
    TransformAsset --> ModifiedAsset
```

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:51-58](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:71-74](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:129-141](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160]()

### NvBlastExtAuthoring API Functions

The Authoring extension provides the complete asset creation pipeline, from mesh input to fractured output.

```mermaid
graph TD
    subgraph "Mesh Creation Functions"
        CreateMesh["NvBlastExtAuthoringCreateMesh()"]
        CreateMeshTri["NvBlastExtAuthoringCreateMeshOnlyTriangles()"]
        CreateMeshFacets["NvBlastExtAuthoringCreateMeshFromFacets()"]
    end
    
    subgraph "Fracture Setup Functions"
        CreateVoronoi["NvBlastExtAuthoringCreateVoronoiSitesGenerator()"]
        CreateCutout["NvBlastExtAuthoringCreateCutoutSet()"]
        BuildCutout["NvBlastExtAuthoringBuildCutoutSet()"]
        CreateFractureTool["NvBlastExtAuthoringCreateFractureTool()"]
        CreatePattern["NvBlastExtAuthoringCreatePatternGenerator()"]
    end
    
    subgraph "Bond and Collision Functions"
        CreateBondGen["NvBlastExtAuthoringCreateBondGenerator()"]
        BuildConvex["NvBlastExtAuthoringBuildMeshConvexDecomposition()"]
        TrimCollision["NvBlastExtAuthoringTrimCollisionGeometry()"]
        TransformHull["NvBlastExtAuthoringTransformCollisionHullInPlace()"]
    end
    
    subgraph "Processing Functions"
        ProcessFracture["NvBlastExtAuthoringProcessFracture()"]
        UpdateGraphics["NvBlastExtAuthoringUpdateGraphicsMesh()"]
        BuildCollisionMeshes["NvBlastExtAuthoringBuildCollisionMeshes()"]
        FindConnectingBonds["NvBlastExtAuthoringFindAssetConnectingBonds()"]
    end
    
    subgraph "Utility Functions"
        CreateMeshCleaner["NvBlastExtAuthoringCreateMeshCleaner()"]
        CreateSpatialGrid["NvBlastExtAuthoringCreateSpatialGrid()"]
        CreateBoolTool["NvBlastExtAuthoringCreateBooleanTool()"]
    end
    
    CreateMesh --> CreateFractureTool
    CreateVoronoi --> CreateFractureTool
    CreateCutout --> BuildCutout
    BuildCutout --> CreateFractureTool
    CreatePattern --> CreateFractureTool
    
    CreateFractureTool --> ProcessFracture
    CreateBondGen --> ProcessFracture
    BuildConvex --> ProcessFracture
    ProcessFracture --> UpdateGraphics
    ProcessFracture --> BuildCollisionMeshes
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-106](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-146](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152-223]()

---

## Extension Dependencies and External Libraries

Extensions have varying dependencies on external libraries and each other. Understanding these dependencies is important for build configuration and integration.

### Extension Dependency Graph

```mermaid
graph TD
    subgraph "External Libraries"
        PhysX["PhysX SDK"]
        CapnProto["Cap'n Proto"]
        VHACD["V-HACD Library"]
        Boost["Boost Multiprecision"]
    end
    
    subgraph "Blast Core"
        LowLevel["Blast Low-Level API"]
        BlastTk["BlastTk"]
    end
    
    subgraph "Blast Extensions"
        ExtAsset["NvBlastExtAssetUtils"]
        ExtAuth["NvBlastExtAuthoring"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtExport["NvBlastExtExporter"]
        ExtPx["NvBlastExtPx"]
    end
    
    PhysX --> ExtPx
    CapnProto --> ExtSer
    VHACD --> ExtAuth
    Boost --> ExtAuth
    
    LowLevel --> ExtAsset
    LowLevel --> ExtAuth
    LowLevel --> ExtStress
    LowLevel --> ExtSer
    
    BlastTk --> ExtSer
    BlastTk --> ExtPx
    
    ExtAuth --> ExtExport
    ExtAsset -.->|"Used by"| ExtAuth
```

**Sources:** [blast/docs/CHANGELOG.md:519-530](), [blast/docs/CHANGELOG.md:383-391]()

---

## Common API Patterns

### Memory Management

All extension functions that allocate memory use the allocator defined in `NvBlastGlobals`. Functions that return newly allocated data structures document this explicitly and require the user to free memory using `NVBLAST_FREE`.

**Example from NvBlastExtAssetUtils:**

[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-87]() — `NvBlastExtAssetUtilsCreateDesc()` allocates chunk and bond descriptor arrays that must be freed by the user.

[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-105]() — `NvBlastExtAssetUtilsMergeAssets()` allocates descriptor arrays that must be freed.

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-106]()

### Object Lifecycle

Extensions that create objects (like `FractureTool`, `BlastBondGenerator`, `VoronoiSitesGenerator`) return pointers to interface classes. These objects must be explicitly released by calling their `release()` method.

**Examples:**
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-116]() — `NvBlastExtAuthoringCreateVoronoiSitesGenerator()` returns an object requiring `release()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:146]() — `NvBlastExtAuthoringCreateFractureTool()` returns an object requiring `release()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152]() — `NvBlastExtAuthoringCreateBondGenerator()` returns an object requiring `release()`

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:108-152](), [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:84]()

### Transformation API Consistency

Functions that apply geometric transformations follow a consistent pattern: they accept optional pointers to scale (`NvcVec3`), rotation (`NvcQuat`), and translation (`NvcVec3`). If a pointer is NULL, that transformation is not applied.

**Examples:**
- [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160]() — `NvBlastExtAssetTransformInPlace()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:187-194]() — `NvBlastExtAuthoringTransformCollisionHullInPlace()`

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:187-205]()

---

## Extension Evolution

The extension system has evolved significantly since the initial Blast release. Key architectural changes include:

| Version | Changes |
|---------|---------|
| **1.0.0-alpha** | Initial extensions: AssetAuthoring, DataConverter, Materials, Physics Manager |
| **1.1.0** | New serialization system using Cap'n Proto, universal .blast format, world bonds support, ExtStress introduced |
| **1.1.5** | Extensions API refactored to eliminate PhysX types, using Nv types instead |
| **3.1.0** | Boolean tool and spatial accelerators exposed in public API |
| **4.0.0** | Fully integrated stress-damage system |
| **5.0.0** | Removed all PhysX dependencies from code outside ExtPx, replaced Px types with NvShared types |

**Sources:** [blast/docs/CHANGELOG.md:550-574](), [blast/docs/CHANGELOG.md:405-472](), [blast/docs/CHANGELOG.md:255-283](), [blast/docs/CHANGELOG.md:98-110](), [blast/docs/CHANGELOG.md:39-50]()

---

## Extension Function Categories

### Asset Manipulation Functions (NvBlastExtAssetUtils)

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `NvBlastExtAssetUtilsAddExternalBonds()` | Add bonds to external world/body | Asset, chunk indices, bond directions | New asset with added bonds |
| `NvBlastExtAssetUtilsCreateDesc()` | Create descriptor from asset | Asset | `NvBlastAssetDesc` |
| `NvBlastExtAssetUtilsMergeAssets()` | Merge multiple assets into one | Array of assets, transforms, bonds | Merged asset descriptor |
| `NvBlastExtAssetTransformInPlace()` | Transform asset geometry | Asset, scale, rotation, translation | Modified asset |

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:51-161]()

### Authoring Pipeline Functions (NvBlastExtAuthoring)

| Category | Functions |
|----------|-----------|
| **Mesh Creation** | `NvBlastExtAuthoringCreateMesh()`, `NvBlastExtAuthoringCreateMeshOnlyTriangles()`, `NvBlastExtAuthoringCreateMeshFromFacets()` |
| **Fracture Setup** | `NvBlastExtAuthoringCreateVoronoiSitesGenerator()`, `NvBlastExtAuthoringCreateCutoutSet()`, `NvBlastExtAuthoringBuildCutoutSet()`, `NvBlastExtAuthoringCreateFractureTool()`, `NvBlastExtAuthoringCreatePatternGenerator()` |
| **Bond Generation** | `NvBlastExtAuthoringCreateBondGenerator()`, `NvBlastExtAuthoringFindAssetConnectingBonds()` |
| **Collision** | `NvBlastExtAuthoringBuildMeshConvexDecomposition()`, `NvBlastExtAuthoringTrimCollisionGeometry()`, `NvBlastExtAuthoringTransformCollisionHullInPlace()`, `NvBlastExtAuthoringTransformCollisionHull()` |
| **Processing** | `NvBlastExtAuthoringProcessFracture()`, `NvBlastExtAuthoringUpdateGraphicsMesh()`, `NvBlastExtAuthoringBuildCollisionMeshes()` |
| **Utilities** | `NvBlastExtAuthoringCreateMeshCleaner()`, `NvBlastExtAuthoringCreateSpatialGrid()`, `NvBlastExtAuthoringCreateBooleanTool()` |
| **Spatial Acceleration** | `NvBlastExtAuthoringCreateGridAccelerator()`, `NvBlastExtAuthoringCreateSweepingAccelerator()`, `NvBlastExtAuthoringCreateBBoxBasedAccelerator()` |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-333]()

---

## Using Extensions in Applications

### Basic Extension Usage Pattern

1. **Initialize Global Allocator**: Extensions use the allocator from `NvBlastGlobals`.
2. **Create Extension Objects**: Call factory functions (e.g., `NvBlastExtAuthoringCreateFractureTool`) to create extension objects.
3. **Process Data**: Call extension functions with appropriate parameters.
4. **Release Resources**: Call `release()` on extension objects (e.g., `FractureTool::release()`) and `NVBLAST_FREE` on allocated memory.
5. **Use Output**: Integrate results into application pipeline.

### Integration with Core Blast API

Extensions produce data structures compatible with the low-level Blast API:

```mermaid
graph LR
    subgraph "Extension Output"
        AuthResult["Nv::Blast::AuthoringResult"]
        AssetDesc["NvBlastAssetDesc"]
        ModAsset["Modified NvBlastAsset*"]
    end
    
    subgraph "Low-Level API Input"
        CreateAsset["NvBlastCreateAsset()"]
        CreateFamily["NvBlastAssetCreateFamily()"]
    end
    
    subgraph "Runtime Objects"
        Asset["NvBlastAsset*"]
        Family["NvBlastFamily*"]
        Actor["NvBlastActor*"]
    end
    
    AuthResult --> AssetDesc
    AssetDesc --> CreateAsset
    ModAsset --> CreateFamily
    CreateAsset --> Asset
    Asset --> CreateFamily
    CreateFamily --> Family
    Family --> Actor
```

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:129]()

---

## Performance Considerations

### Spatial Acceleration Structures

The authoring extension provides multiple spatial acceleration implementations for different use cases:

| Accelerator Type | Function | Best Use Case |
|------------------|----------|---------------|
| **SpatialGrid** | `NvBlastExtAuthoringCreateSpatialGrid()` | Base grid structure for other accelerators |
| **GridAccelerator** | `NvBlastExtAuthoringCreateGridAccelerator()` | Uniform spatial queries |
| **SweepingAccelerator** | `NvBlastExtAuthoringCreateSweepingAccelerator()` | Ray/segment queries |
| **BBoxBasedAccelerator** | `NvBlastExtAuthoringCreateBBoxBasedAccelerator()` | Bounding box overlap tests |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:303-325](), [blast/docs/CHANGELOG.md:100-110]()

### Memory Allocation Patterns

Extensions that perform complex operations (like fracturing or asset merging) allocate temporary working memory internally. For optimal performance:
- Reuse extension objects across multiple operations.
- Pre-allocate output buffers when buffer sizes are known.
- Release resources promptly after use to avoid memory fragmentation.

**Sources:** [blast/docs/CHANGELOG.md:402](), [blast/docs/CHANGELOG.md:471-472]()

---

## Historical Notes

### Removed Extensions

The following extensions were present in earlier versions but have been removed:

- **ExtImport** (removed in v1.2.0): Previously used for APEX Destructible asset import.
- **DataConverter** (deprecated in v1.1.0): Replaced by universal serialization and LegacyConverter tool.
- **BlastTool** (removed in v1.2.0): Consolidated into authoring tools.
- **ApexImporter** (removed in v1.2.0): APEX dependency eliminated.

**Sources:** [blast/docs/CHANGELOG.md:240-246](), [blast/docs/CHANGELOG.md:411](), [blast/docs/CHANGELOG.md:345-351]()

### API Naming Evolution

- External bonds were previously called "world bonds" (deprecated in v1.4.1).
- `NVBLAST_API` macro renamed to `NV_C_API` in v5.0.0.
- Functions reorganized to use consistent naming: `NvBlast[ObjectName][Action]` pattern.

**Sources:** [blast/docs/CHANGELOG.md:234-238](), [blast/docs/CHANGELOG.md:48-50](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:60-61]()

---

