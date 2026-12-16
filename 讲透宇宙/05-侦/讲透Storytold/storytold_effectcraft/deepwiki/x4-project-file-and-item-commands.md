<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · extra page Project, File and Item Commands · fetched 2026-11-16 -->

# Project, File and Item Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/commands/project_items.rs](crates/engine/src/commands/project_items.rs)
- [crates/engine/src/commands/prop_groups.rs](crates/engine/src/commands/prop_groups.rs)
- [crates/engine/src/psd_import.rs](crates/engine/src/psd_import.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/src/tests_project_items.rs](crates/engine/src/tests_project_items.rs)
- [crates/engine/src/tests_vector_import.rs](crates/engine/src/tests_vector_import.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/psd/README.md](crates/psd/README.md)
- [crates/psd/src/descriptor.rs](crates/psd/src/descriptor.rs)
- [crates/psd/src/engine_data.rs](crates/psd/src/engine_data.rs)
- [crates/psd/src/lib.rs](crates/psd/src/lib.rs)
- [crates/psd/src/memory_tests.rs](crates/psd/src/memory_tests.rs)
- [crates/psd/src/placed.rs](crates/psd/src/placed.rs)
- [crates/psd/src/read.rs](crates/psd/src/read.rs)
- [crates/psd/src/tests.rs](crates/psd/src/tests.rs)
- [crates/psd/src/tests_integration.rs](crates/psd/src/tests_integration.rs)
- [crates/psd/src/tests_opt.rs](crates/psd/src/tests_opt.rs)
- [crates/psd/src/write.rs](crates/psd/src/write.rs)
- [crates/ui-egui/tests/ui_group_rename.rs](crates/ui-egui/tests/ui_group_rename.rs)
- [crates/ui-egui/tests/ui_timeline_shapes.rs](crates/ui-egui/tests/ui_timeline_shapes.rs)

</details>



This page covers technical implementation details for section 2.2.2 of the `effectcraft-engine` command registry and associated frontends. It documents the core command handlers, data flows, and structures governing project persistence (`file.*`), item hierarchy and tree management (`project.*`), footage interpretation, and complex import pipelines for Photoshop (PSD/PSB) and vector formats (SVG, PDF, Illustrator/EPS).

---

## 1. File Command Handlers (`file.*`)

File-level commands control workspace persistence, project initialization, templates, and asset ingestion. They reside primarily in `crates/engine/src/commands/file.rs` and interface with the serialization logic in `crates/project/lib.rs`.

### Key Functions and Data Flow
*   `file.open`: Reads project file bytes via `Session::services.read_file` [crates/engine/src/commands/file.rs:42](), detects XML vs JSON via `crate::xml_project::is_xml` [crates/engine/src/commands/file.rs:44](), parses `Project::from_json_repaired` [crates/engine/src/commands/file.rs:46](), checks project version compatibility (`effectcraft_project::saved_by`) [crates/engine/src/commands/file.rs:60](), and executes lazy footage verification (`crate::footage_check::start`) [crates/engine/src/commands/file.rs:69](). It also resolves relative footage paths [crates/engine/src/commands/file.rs:48,75-94]().
*   `file.save` / `file.saveAs`: Serializes project states into `.ecproj` (JSON) or `.ecprojx` / `.xml` formats through `file_text` [crates/engine/src/commands/file.rs:100-102](), writing out via host file services [crates/engine/src/commands/file.rs:106]().
*   `file.incrementAndSave`: Calculates incremental filenames (e.g., `Intro.aep` → `Intro 2.aep`) mirroring professional non-linear editor save paradigms [crates/engine/src/commands/file.rs:126-128]().
*   `file.import`: Ingests multi-path media or project containers. Supports import modes (`footage`, `composition`, `compositionLayerSizes`) and page indexing for multi-page vector/document formats [crates/engine/src/tests.rs:71-97,103-132]().

```mermaid
graph TD
    subnames["File Command Execution Stack"]
    A["file.open / file.import"] --> B["Session::services.read_file"]
    B --> C{"Format Type"}
    C -->|JSON / .ecproj| D["Project::from_json_repaired"]
    C -->|XML / .ecprojx| E["crate::xml_project::from_xml"]
    C -->|PSD / Vector| F["crate::media::layered::probe"]
    D --> G["Session::replace_project"]
    E --> G
    F --> H["Add Footage Item to Project"]
    G --> I["Update Sentinel & Toast"]
```
Sources: [crates/engine/src/commands/file.rs:39-141](), [crates/engine/src/tests.rs:71-97,103-132]()

---

## 2. Project Item Management & Hierarchy (`project.*`)

Project management commands manipulate items within the document model (compositions, folders, footage items, and solids). They are implemented in `crates/engine/src/commands/project_items.rs`.

### Item Selection and Structure Operations
*   `project.select`: Sets or updates `Session::state.project_selection` using absolute IDs or string names [crates/engine/src/commands/project_items.rs:51-66]().
*   `project.move`: Reparents items into folder nodes. It guards against cyclic graphs by executing a path ascent check via `is_within` [crates/engine/src/commands/project_items.rs:35-49,81-108]().
*   `project.delete` & `project.usage`: Computes dependency closure (`doomed_items` and `usage_of`) to track if deleted project items are actively referenced by compositions in the project tree [crates/engine/src/commands/project_items.rs:144-169]().

### UI Deletion Guard Flow
When a user attempts to delete a project item referenced by active composition layers, the egui UI frontend intercepts the action using a guard check (`crates/ui-egui/src/panels/delete_items.rs`), displaying a warning modal detailing the affected layers and compositions [crates/ui-egui/src/panels/delete_items.rs:28-39]().

```mermaid
graph TD
    subnames["Project Deletion Guard & Execution"]
    A["User presses Delete in Project Panel"] --> B["delete_items::guard"]
    B --> C["Session::execute project.usage"]
    C --> D{"Layers using item > 0?"}
    D -->|Yes| E["Open Dialog::DeleteItems Modal"]
    D -->|No| F["Execute project.delete Directly"]
    E --> G{"User Choice"}
    G -->|Confirm Delete| H["Set answered=true & Invoke project.delete"]
    G -->|Cancel| I["Abort Operation"]
```
Sources: [crates/engine/src/commands/project_items.rs:144-183](), [crates/ui-egui/src/panels/delete_items.rs:28-86]()

---

## 3. Footage Interpretation and Properties

Footage items encapsulate source assets and define interpretation settings. The data model (`Footage`) handles frame rates, alpha channel modes (`AlphaMode`), color profiles, proxies, and source layers [crates/project/src/lib.rs]().

*   **Bit Depth Support**: Defined by `BitDepth` (`Bpc8`, `Bpc16`, `Bpc32`), supporting 8-bit, 16-bit ("15 + 1" bit range), and 32-bit floating-point precision pipelines [crates/project/src/lib.rs:117-160]().
*   **Time Display Modes**: Controlled via `TimeDisplayStyle`, supporting Timecode, Frames, 35mm film, and 16mm film footage counters [crates/project/src/lib.rs:162-190]().

Sources: [crates/project/src/lib.rs:117-190]()

---

## 4. PSD and Vector Import Paths

Photoshop documents and vector files go through specialized import translators that convert complex layer hierarchies, smart objects, and vector paths into native EffectCraft composition trees.

### Photoshop (`effectcraft-psd` & `psd_import.rs`)
*   `effectcraft_psd::Psd::parse` ingests PSD/PSB buffers without immediate pixel decoding [crates/psd/src/lib.rs:10-11]().
*   `crates/engine/src/psd_import.rs` translates layer stacks into comps, precomps (for groups), editable text layers (`TySh`), vector masks (`VectorMask`), and layer styles [crates/engine/src/psd_import.rs:1-122]().
*   Blend modes map via `psd_import::blend_mode` [crates/engine/src/psd_import.rs:25-55]() and `desc_blend` [crates/engine/src/psd_import.rs:58-89]() to compositor `BlendMode` variants.

### Vector Files & Continuously Rasterize (`crates/media/src/layered.rs`)
*   `vector_doc`: Parses SVG documents (`effectcraft-svg`) or PDF/Illustrator/EPS pages (`effectcraft-pdf`), extracting vector geometries [crates/media/src/layered.rs:18-36]().
*   `rasterize_vector`: Generates scaled image buffers on demand when layers are flagged with "Continuously Rasterize" [crates/media/src/layered.rs:118-124]().

```mermaid
graph TD
    subnames["Vector and PSD Import Pipeline"]
    A["file.import Path"] --> B{"File Extension / Sniff"}
    B -->|PSD / PSB| C["effectcraft_psd::Psd::parse"]
    C --> D["psd_import::import"]
    D --> E["Build Comps, Layers & Text Nodes"]
    B -->|SVG / PDF / AI| F["layered::vector_doc"]
    F --> G["effectcraft_svg::parse"]
    G --> H["Register Footage / Shape Source"]
    H --> I["rasterize_vector / Continuous Rasterization"]
```
Sources: [crates/media/src/layered.rs:12-124](), [crates/engine/src/psd_import.rs:1-116](), [crates/psd/src/lib.rs:10-11]()

---

