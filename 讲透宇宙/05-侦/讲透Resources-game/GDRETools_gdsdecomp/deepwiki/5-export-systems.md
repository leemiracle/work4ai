<!-- source: DeepWiki mcp.deepwiki.com · repo GDRETools/gdsdecomp · page 5 Export Systems · fetched 2026-11-16 -->

# Export Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/export_report.cpp](exporters/export_report.cpp)
- [exporters/export_report.h](exporters/export_report.h)
- [exporters/obj_exporter.cpp](exporters/obj_exporter.cpp)
- [exporters/obj_exporter.h](exporters/obj_exporter.h)
- [exporters/resource_exporter.cpp](exporters/resource_exporter.cpp)
- [exporters/resource_exporter.h](exporters/resource_exporter.h)
- [exporters/scene_exporter.cpp](exporters/scene_exporter.cpp)
- [exporters/scene_exporter.h](exporters/scene_exporter.h)
- [utility/shader_material_converter.cpp](utility/shader_material_converter.cpp)
- [utility/shader_material_converter.h](utility/shader_material_converter.h)

</details>



## Purpose and Scope

The Export Systems provide comprehensive functionality for converting Godot Engine resources and assets from their native binary formats to standard interchange formats. These systems enable users to extract and convert scenes, textures, translations, and other assets from Godot projects for use in external tools or for project recovery purposes.

The export systems handle format conversion, cross-version compatibility, and metadata preservation during the extraction process. For information about the core import/export engine that coordinates these systems, see [Import and Export Engine](#2.1). For details about resource loading and compatibility handling, see [Resource Loading and Compatibility](#2.2).

## Export System Architecture

```mermaid
graph TB
    subgraph "Export System Core"
        RE["ResourceExporter<br/>(Base Class)"]
        ER["ExportReport<br/>(Results & Metadata)"]
        II["ImportInfo<br/>(Import Parameters)"]
    end
    
    subgraph "Specialized Exporters"
        SE["SceneExporter<br/>(.tscn → .gltf/.obj)"]
        TE["TextureExporter<br/>(.tex → .png/.bmp/.tga)"]
        TRE["TranslationExporter<br/>(.translation → .csv)"]
        OE["ObjExporter<br/>(.mesh → .obj/.mtl)"]
        GE["GDScriptExporter<br/>(.gdc/.gde → .gd)"]
    end
    
    subgraph "Output Formats"
        GLTF["glTF/GLB Files"]
        OBJ["OBJ/MTL Files"]
        PNG["PNG/BMP/TGA Images"]
        CSV["CSV Translation Files"]
        SVG["SVG Vector Graphics"]
        GD["GDScript Source"]
    end
    
    subgraph "Support Systems"
        COMMON["gdre::common<br/>(Utilities)"]
        RCL["ResourceCompatLoader<br/>(Cross-version Loading)"]
        SMC["ShaderMaterialConverter<br/>(Shader Translation)"]
    end
    
    RE --> SE
    RE --> TE
    RE --> TRE
    RE --> OE
    
    SE --> GLTF
    SE --> OBJ
    TE --> PNG
    TRE --> CSV
    TE --> SVG
    OE --> OBJ
    
    SE --> RCL
    SE --> SMC
    TE --> RCL
    
    SE --> COMMON
    TE --> COMMON
    TRE --> COMMON
    OE --> COMMON
    
    SE --> ER
    TE --> ER
    TRE --> ER
    OE --> ER
    
    ER --> II
```

Sources: [exporters/scene_exporter.h:20-72](), [exporters/resource_exporter.h:7-32](), [exporters/obj_exporter.h:6-45](), [exporters/export_report.h:9-118]()

## ResourceExporter Base Class

The `ResourceExporter` class [exporters/resource_exporter.h:7-32]() serves as the abstract base for all export implementations, defining the common interface and workflow for asset conversion. It provides hooks for multithreading support [exporters/resource_exporter.cpp:30-32]() and version detection [exporters/resource_exporter.cpp:23-28]().

```mermaid
classDiagram
    class ResourceExporter {
        +export_file(out_path, res_path) Error
        +export_resource(output_dir, import_info) ExportReport
        +get_handled_types(types) void
        +get_handled_importers(importers) void
        +supports_multithread() bool
        +supports_nonpack_export() bool
        +get_name() String
        #handles_import(importer, resource_type) bool
    }
    
    class SceneExporter {
        +export_file_with_options(out_path, res_path, options) ExportReport
        +export_file_to_non_glb(src_path, dest_path, iinfo) Error
        +prebatch_export() void
        +postbatch_export() void
    }
    
    class ObjExporter {
        +write_meshes_to_obj(meshes, path) Error
        +write_materials_to_mtl(materials, path, output_dir) Error
        +rewrite_import_params(import_info, mesh_info) void
    }
    
    ResourceExporter <|-- SceneExporter
    ResourceExporter <|-- ObjExporter
```

Sources: [exporters/resource_exporter.h:7-32](), [exporters/scene_exporter.h:20-72](), [exporters/obj_exporter.h:6-45]()

## Scene and Mesh Export

The `SceneExporter` [exporters/scene_exporter.h:20-72]() handles conversion of Godot scenes to industry-standard 3D formats, primarily glTF (via `GLBExporterInstance`) and OBJ. It performs comprehensive dependency resolution, animation track conversion for Godot 4 compatibility [exporters/scene_exporter.h:179-180](), and material conversion using the `ShaderMaterialConverter` [utility/shader_material_converter.h:10-95]().

For details, see [Scene and Mesh Export](#5.1).

### Import Parameter Rewriting
The exporter reconstructs import parameters for meshes using `ObjExporter::MeshInfo` [exporters/obj_exporter.h:17-29]() to ensure that re-imported assets in the recovered project maintain their original properties such as tangents, LODs, and shadow meshes [exporters/obj_exporter.cpp:235-245]().

Sources: [exporters/scene_exporter.cpp:1-108](), [exporters/obj_exporter.cpp:154-210](), [utility/shader_material_converter.cpp:124-148]()

## Texture Export System

The texture export system converts Godot texture resources (`.tex`, `.stex`, `.ctex`) to standard image formats like PNG, BMP, and TGA. It utilizes `TextureLoaderCompat` to handle various VRAM compression formats across different Godot versions and supports SVG conversion for vector assets.

For details, see [Texture Export](#5.2).

Sources: [exporters/resource_exporter.cpp:207-215](), [utility/common.cpp:166-386]()

## Translation Export System

The `TranslationExporter` recovers localization data from Godot's binary `.translation` files. It leverages the `OptimizedTranslationExtractor` to recover original keys from hashed data, allowing for the regeneration of source CSV files.

For details, see [Translation Export](#5.3).

Sources: [exporters/export_report.h:13-20]()

## Audio and Script Export

This system handles the extraction of audio streams (WAV, OGG, MP3) and the restoration of GDScript source code from compiled bytecode (`.gdc`, `.gde`). It also manages the export of font resources and other miscellaneous binary assets.

For details, see [Audio and Script Export](#5.4).

Sources: [exporters/resource_exporter.h:34-60](), [exporters/export_report.cpp:61-109]()

## Export Reports

Every export operation produces an `ExportReport` [exporters/export_report.h:9-118](), which tracks the success of the operation, logs error messages [exporters/export_report.h:87-90](), and records metadata such as `loss_type` (e.g., whether a texture was recovered from a lossy format) [exporters/export_report.h:78-79]().

### Export Report Metadata Status
The system tracks the state of recovered metadata via the `MetadataStatus` enum [exporters/export_report.h:13-20]():
* `NOT_DIRTY`: No changes needed.
* `REWRITTEN`: Metadata was successfully reconstructed.
* `FAILED`: Metadata recovery failed.
* `MD5_FAILED`: The recovered file does not match the expected checksum.

Sources: [exporters/export_report.h:13-20](), [exporters/export_report.cpp:61-109]()

---

