<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 13 I/O and Asset System · fetched 2026-11-12 -->

# I/O and Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/addons_core/io_scene_gltf2/__init__.py
- scripts/addons_core/io_scene_gltf2/blender/com/conversion.py
- scripts/addons_core/io_scene_gltf2/blender/com/extras.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_utils.py
- scripts/addons_core/io_scene_gltf2/blender/com/material_helpers.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/keyframes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/object/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/attribute_utils.py
- scripts/addons_core/io_scene_gltf2/blender/exp/cameras.py
- scripts/addons_core/io_scene_gltf2/blender/exp/export.py
- scripts/addons_core/io_scene_gltf2/blender/exp/exporter.py
- scripts/addons_core/io_scene_gltf2/blender/exp/gather.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/dispersion.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/iridescence.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/image.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/search_node_tree.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/texture_info.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/unlit.py
- scripts/addons_core/io_scene_gltf2/blender/exp/nodes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/obj_data.py
- scripts/addons_core/io_scene_gltf2/blender/exp/pointcloud.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitives.py
- scripts/addons_core/io_scene_gltf2/blender/exp/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/tree.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation_pointer.py
- scripts/addons_core/io_scene_gltf2/blender/imp/material.py
- scripts/addons_core/io_scene_gltf2/blender/imp/pbrMetallicRoughness.py
- source/blender/blenlib/BLI_hash.hh
- source/blender/blenlib/BLI_hash_fwd.hh
- source/blender/io/usd/hydra/util.hh
- source/blender/io/usd/intern/usd_attribute_utils.cc
- source/blender/io/usd/intern/usd_attribute_utils.hh
- source/blender/io/usd/intern/usd_colorspace_utils.cc
- source/blender/io/usd/intern/usd_colorspace_utils.hh
- source/blender/io/usd/intern/usd_mesh_utils.cc
- source/blender/io/usd/intern/usd_reader_curve.cc
- source/blender/io/usd/intern/usd_reader_pointinstancer.cc
- source/blender/io/usd/intern/usd_reader_points.cc
- source/blender/io/usd/intern/usd_reader_shape.cc
- source/blender/io/usd/intern/usd_reader_shape.hh
- source/blender/io/usd/intern/usd_writer_abstract.hh
- source/blender/io/usd/intern/usd_writer_curves.cc
- source/blender/io/usd/intern/usd_writer_hair.cc
- source/blender/io/usd/intern/usd_writer_points.hh
- tests/files/io_tests/gltf/export/01_dispersion.blend
- tests/files/io_tests/gltf/export/24_material_partial_VC.blend
- tests/files/io_tests/gltf/export/38_pointcloud_GN.blend
- tests/files/io_tests/gltf/export/38_pointcloud_object.blend
- tests/files/io_tests/gltf/export/reference/22_node_groups.txt
- tests/files/io_tests/gltf/export/reference/24_material_partial_VC.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_GN.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_object.txt
- tests/files/io_tests/gltf/export/reference/39_iridescence.txt
- tests/files/usd/compare/reference/usd_curve_bspline_all.txt
- tests/files/usd/compare/usd_curve_bspline_all.usda
- tests/files/usd/usd_attribute_test.blend
- tests/files/usd/usd_attribute_varying_test.blend
- tests/files/usd/usd_curves_empty.blend
- tests/files/usd/usd_point_ids.blend
- tests/files/usd/usd_shapes_test.usda
- tests/python/bl_usd_export_test.py
- tests/python/bl_usd_import_test.py

</details>



This page provides a high-level overview of Blender's file import/export subsystems and the Asset System. The I/O subsystems handle reading and writing various 3D file formats, enabling interoperability with other software. The Asset System provides tools for managing, browsing, and reusing data-block assets within Blender and across projects.

## File Import/Export Formats

Blender supports a wide range of file formats for importing and exporting 3D data. The implementation for each format varies, with some being core C/C++ modules (like USD, Alembic, OBJ) and others being Python add-ons (like glTF 2.0, FBX).

The glTF 2.0 format is implemented as a core Python add-on [scripts/addons_core/io_scene_gltf2/__init__.py:5-19](). It manages complex tasks like Draco compression [scripts/addons_core/io_scene_gltf2/__init__.py:160-167]() and MeshOptimizer support [scripts/addons_core/io_scene_gltf2/__init__.py:169-176](). The glTF exporter also includes UI elements for managing material variants [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:72-134]().

Universal Scene Description (USD) is a major C++ subsystem. The `USD_export` and `USD_import` functions [tests/python/bl_usd_export_test.py:51-52]() drive the process. The USD import process reads various USD primitives like meshes [tests/python/bl_usd_import_test.py:108-114](), materials [tests/python/bl_usd_export_test.py:140-141](), and curves [source/blender/io/usd/intern/usd_writer_curves.cc:123-158](). USD parameters are encapsulated in `USDExportParams` and `USDImportParams` [tests/python/bl_usd_export_test.py:45-48]().

For details on specific format implementations, see [File Import/Export Formats](#13.1).

Sources:
- [scripts/addons_core/io_scene_gltf2/__init__.py:5-19]()
- [scripts/addons_core/io_scene_gltf2/__init__.py:160-176]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:72-134]()
- [source/blender/io/usd/intern/usd_writer_curves.cc:123-158]()
- [tests/python/bl_usd_export_test.py:45-48]()
- [tests/python/bl_usd_export_test.py:51-52]()
- [tests/python/bl_usd_export_test.py:140-141]()
- [tests/python/bl_usd_import_test.py:108-114]()

### Diagram: glTF Add-on Structure

```mermaid
graph TD
    A["scripts/addons_core/io_scene_gltf2/__init__.py"] --> B["bl_info"]
    A --> C["reload_package()"]
    A --> D["ensure_filepath_matches_export_format()"]
    A --> E["on_export_format_changed()"]
    A --> F["on_export_action_filter_changed()"]
    A --> G["get_format_items()"]
    A --> H["is_draco_available()"]
    A --> I["is_meshopt_available()"]

    subgraph UI_Components
        M["scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py"] --> N["NODE_OT_GLTF_SETTINGS"]
        M --> O["SCENE_UL_gltf2_variants"]
        M --> P["SCENE_PT_gltf2_variants"]
    end

    subgraph Logic_Modules
        V["blender/exp/exporter.py"]
        W["blender/imp/material.py"]
        X["blender/exp/material/materials.py"]
        Y["blender/exp/primitive_extract.py"]
        Z["blender/exp/tree.py"]
        AA["blender/exp/nodes.py"]
        BB["blender/imp/animation_pointer.py"]
    end

    A --> V
    A --> W
    A --> X
    A --> Y
    A --> Z
    A --> AA
    A --> BB
```
Sources:
- [scripts/addons_core/io_scene_gltf2/__init__.py]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/exporter.py]()
- [scripts/addons_core/io_scene_gltf2/blender/imp/material.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/tree.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/nodes.py]()
- [scripts/addons_core/io_scene_gltf2/blender/imp/animation_pointer.py]()

### Diagram: USD I/O Architecture

```mermaid
graph TD
    A["bpy.ops.wm.usd_export()"] --> B["USDExportParams (kwargs)"]
    A --> C["USDExportTest.export_and_validate()"]
    C --> C1["Usd.Stage.Open()"]
    C --> C2["UsdValidation.ValidationContext()"]
    C --> C3["UsdValidation.ValidationContext.Validate()"]

    D["bpy.ops.wm.usd_import()"] --> E["USDImportParams (kwargs)"]
    D --> F["USDImportTest.test_import_notfound()"]
    D --> G["USDImportTest.test_import_xform_and_mesh_merged_false()"]
    D --> H["USDImportTest.test_import_mesh_topology()"]

    subgraph USD_Internals
        I1["usd_writer_curves.cc"]
        I2["usd_attribute_utils.hh"]
        I3["usd_colorspace_utils.cc"]
        I4["usd_mesh_utils.cc"]
        I5["usd_reader_curve.cc"]
        I6["usd_reader_points.cc"]
        I7["usd_reader_shape.hh"]
        I8["usd_writer_hair.cc"]
    end

    C1 --> I1
    C1 --> I2
    C1 --> I3
    C1 --> I4
    C1 --> I8
    F --> I5
    G --> I6
    H --> I7
```
Sources:
- [source/blender/io/usd/intern/usd_attribute_utils.hh]()
- [source/blender/io/usd/intern/usd_colorspace_utils.cc]()
- [source/blender/io/usd/intern/usd_mesh_utils.cc]()
- [source/blender/io/usd/intern/usd_reader_curve.cc]()
- [source/blender/io/usd/intern/usd_reader_points.cc]()
- [source/blender/io/usd/intern/usd_reader_shape.hh]()
- [source/blender/io/usd/intern/usd_writer_curves.cc]()
- [source/blender/io/usd/intern/usd_writer_hair.cc]()
- [tests/python/bl_usd_export_test.py:45-48]()
- [tests/python/bl_usd_export_test.py:51-52]()
- [tests/python/bl_usd_export_test.py:63-66]()
- [tests/python/bl_usd_import_test.py:63-72]()
- [tests/python/bl_usd_import_test.py:73-96]()
- [tests/python/bl_usd_import_test.py:97-143]()

## Asset System

The Asset System manages data-blocks as reusable assets. It handles libraries, catalogs, and metadata. The core functionality for marking and unmarking assets is handled by operators like `ASSET_OT_mark` [source/blender/editors/asset/intern/asset_ops.cc:214-229]() and `ASSET_OT_unmark` [source/blender/editors/asset/intern/asset_ops.cc:251-266](). These operators use `AssetMarkHelper` [source/blender/editors/asset/intern/asset_ops.cc:116-131]() to process selected data-blocks.

Key components include:
- **Asset Libraries**: Managed by `AssetLibrary` [source/blender/asset_system/intern/asset_library.cc:218-228](). Types include `OnDiskAssetLibrary`, `RemoteAssetLibrary` [source/blender/asset_system/intern/library_types/remote_library.cc:69-77](), and `EssentialsAssetLibrary`.
- **Remote Libraries**: Supports downloading assets from URLs. `RemoteAssetLibrary` handles `force_remote_listing_download()` [source/blender/asset_system/intern/library_types/remote_library.cc:79-82]() and tracks progress via `ProgressTracker` [source/blender/asset_system/intern/library_types/remote_library.cc:207-223](). The UI for running jobs, including asset library loading, is handled by `template_running_jobs` [source/blender/editors/interface/templates/interface_template_running_jobs.cc:208-222]().
- **Asset Service**: `AssetLibraryService` [source/blender/asset_system/intern/asset_library_service.cc:56-62]() is the singleton manager for all libraries. It resolves `AssetLibraryReference` [source/blender/asset_system/intern/asset_library_service.cc:73-76]() to actual library instances.
- **Catalogs**: Hierarchy for organizing assets, represented by `AssetCatalogService` [source/blender/asset_system/intern/asset_library.cc:226-228]().
- **Asset Representations**: Assets are represented by `AssetRepresentation` [source/blender/asset_system/AS_asset_representation.hh:37-47](), which stores metadata and links to the actual data-block.

For a detailed explanation of the Asset System's architecture, see [Asset System](#13.2).

Sources:
- [source/blender/asset_system/AS_asset_representation.hh:37-47]()
- [source/blender/asset_system/intern/asset_library.cc:218-228]()
- [source/blender/asset_system/intern/asset_library.cc:226-228]()
- [source/blender/asset_system/intern/asset_library_service.cc:56-62]()
- [source/blender/asset_system/intern/asset_library_service.cc:73-76]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:69-77]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:79-82]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:207-223]()
- [source/blender/editors/asset/intern/asset_ops.cc:116-131]()
- [source/blender/editors/asset/intern/asset_ops.cc:214-229]()
- [source/blender/editors/asset/intern/asset_ops.cc:251-266]()
- [source/blender/editors/interface/templates/interface_template_running_jobs.cc:208-222]()

### Diagram: Asset Library Hierarchy

```mermaid
graph TD
    subgraph "Asset System Core"
        ALS["AssetLibraryService"]
        AL["AssetLibrary"]
    end

    ALS -->|"get_asset_library()"| AL

    AL <|-- ODL["OnDiskAssetLibrary"]
    AL <|-- RL["RemoteAssetLibrary"]
    
    RL <|-- PRL["PreferencesRemoteAssetLibrary"]
    RL <|-- OEL["OnlineEssentialsLibrary"]

    ODL <|-- EAL["EssentialsAssetLibrary"]
    ODL <|-- PODL["PreferencesOnDiskAssetLibrary"]

    subgraph "Data Structures"
        ALR["AssetLibraryReference"]
        AR["AssetRepresentation"]
    end

    ALS --> ALR
    AL --> AR
```
Sources:
- [source/blender/asset_system/intern/asset_library.cc:218-228]()
- [source/blender/asset_system/intern/asset_library_service.cc:73-130]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:69-118]()

### Diagram: Asset Marking Process

```mermaid
graph TD
    User["User Action (e.g., Mark as Asset)"] --> Operator["ASSET_OT_mark / ASSET_OT_mark_single"]
    Operator --> GetIDs["ED_operator_get_ids_from_context_as_vec()"]
    GetIDs --> IDVecStats["asset_operation_get_id_vec_stats_from_ids()"]
    IDVecStats -- "Poll Check" --> OperatorPoll["asset_mark_poll()"]
    OperatorPoll -- "True" --> AssetMarkHelper["AssetMarkHelper::operator()"]
    AssetMarkHelper --> MarkID["mark_id(ID*)"]
    MarkID --> GeneratePreview["generate_preview()"]
    AssetMarkHelper --> ReportResults["AssetMarkHelper::reportResults()"]
    ReportResults --> WMNotifier["WM_main_add_notifier(NC_ASSET | NA_ADDED)"]
    OperatorPoll -- "False" --> ReportError["BKE_report(RPT_ERROR)"]
```
Sources:
- [source/blender/editors/asset/intern/asset_ops.cc:72-100]()
- [source/blender/editors/asset/intern/asset_ops.cc:116-131]()
- [source/blender/editors/asset/intern/asset_ops.cc:183-199]()
- [source/blender/editors/asset/intern/asset_ops.cc:201-211]()
- [source/blender/editors/asset/intern/asset_ops.cc:214-229]()
- [source/blender/editors/asset/intern/asset_ops.cc:232-250]()

---

