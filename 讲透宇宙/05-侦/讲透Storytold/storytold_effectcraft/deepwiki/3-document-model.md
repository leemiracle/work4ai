<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 3 Document Model · fetched 2026-11-16 -->

# Document Model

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
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)

</details>



## Purpose and Scope

The EffectCraft document model defines the hierarchical data structures that represent a motion graphics project, including project metadata, items, compositions, layers, property trees, keyframes, and supporting mathematical/time foundations. The core document engine resides primarily in the `effectcraft-project` crate (`crates/project/src/lib.rs`) and is supported by specialized domain crates (`effectcraft-keyframe`, `effectcraft-expr`, and foundation crates L0/L1).

Because this is a PARENT page, this document provides a high-level architectural overview of the document model and its supporting value types. For implementation details, serialization logic, and deep property manipulation, refer to the child pages:
- [Project, Items, Comps and Layers](#3.1)
- [Properties, Keyframes and Values](#3.2)
- [Expressions Engine](#3.3)
- [Foundations: Time, Geometry, Color, Raster, Paths](#3.4)

Sources: `crates/project/src/lib.rs:1-6`

---

## High-Level Architecture

A project in EffectCraft is anchored by the `Project` struct, which contains global `ProjectSettings`, an item table mapping `ItemId` to project items (folders, compositions, footage, and solids), and a render queue specification [crates/project/src/lib.rs:19-20, crates/project/src/lib.rs:56-65]. Compositions (`Comp`) encapsulate a timeline frame rate, duration, dimensions, and an ordered list of `Layer` entries. Layers in turn maintain a hierarchical tree of `Node` and `Property` structs (`props`) representing transform attributes, geometry, masks, effects, and text parameters.

To enable efficient undo history branching and background worker evaluation, compositions and heavy assets are wrapped behind `Arc` pointers, permitting copy-on-write (CoW) sharing across session snapshots [crates/project/src/lib.rs:3-5].

Title: Project Data Model Hierarchy
```mermaid
graph TD
    Project[Project] --> ProjectSettings[ProjectSettings]
    Project --> ItemsTable["BTreeMap<ItemId, Item>"]
    Project --> RenderQueue[RenderQueue]

    ItemsTable --> ItemComp[ItemKind::Comp]
    ItemsTable --> ItemSolid[ItemKind::Solid]
    ItemsTable --> ItemFootage[ItemKind::Footage]
    ItemsTable --> ItemFolder[ItemKind::Folder]

    ItemComp --> Comp[Comp]
    Comp --> Layers["Vec<Layer>"]

    Layers --> Layer[Layer]
    Layer --> LayerSource[LayerSource]
    Layer --> PropTree[props::Node / Property]

    PropTree --> TransformGroup[transform]
    PropTree --> EffectGroup[effects]
    PropTree --> MaskGroup[masks]
```
Sources: `crates/project/src/lib.rs:1-190`

---

## 3.1 Project, Items, Comps and Layers

The project structure manages the containment hierarchy of assets and timeline compositions. Projects serialize to `.ecproj` (JSON format via `Project::to_file_json_with_view` and `Project::from_json_repaired`) as well as XML interchange formats [crates/engine/src/commands/file.rs:45-47, crates/engine/src/commands/file.rs:100-101] for compatibility. Items are referenced globally by `ItemId` types, while layers within a composition use `LayerId` [crates/project/src/lib.rs:97-101].

Copy-on-write access helpers (such as `Arc::make_mut` on compositions and project collections) ensure that modifications during user edits or background rendering do not duplicate unmodified graphs [crates/engine/tests/parenting_3d_position.rs:24-25, crates/engine/tests/parenting_3d_position.rs:87-91]. Essential graphics bindings allow parameters to be exposed for templates (`.ectemplate`).

For comprehensive details on `Project`, `ProjectSettings`, `Item`, `Comp`, `Layer`, `LayerSource`, `Solid`, `Footage`, and serialization mechanics, see [Project, Items, Comps and Layers](#3.1).

Title: Project Serialization and Item Flow
```mermaid
graph LR
    DiskFile["DiskFile (.ecproj / .ecprojx)"] -->|file.open| Parser["Project::from_json_repaired / xml_project::from_xml"]
    Parser --> SessionProject["Session::project (Arc<Project>)"]
    SessionProject -->|Edit Command (e.g., layer.newSolid)| COW["Arc::make_mut / CoW Snapshot"]
    COW --> ModifiedProject["Modified Project State"]
    ModifiedProject -->|file.save / file.saveAs| Serializer["Project::to_file_json_with_view / xml_project::to_xml"]
    Serializer --> DiskFile
```
Sources: `crates/project/src/lib.rs:3-5`, `crates/engine/src/commands/file.rs:45-47`, `crates/engine/src/commands/file.rs:100-101`, `crates/engine/tests/parenting_3d_position.rs:24-25`, `crates/engine/tests/parenting_3d_position.rs:87-91`, `crates/engine/src/commands/layer.rs:95-113`

---

## 3.2 Properties, Keyframes and Values

Parametric data inside EffectCraft is modeled via the `effectcraft-keyframe` crate, integrated directly into property trees [crates/project/src/lib.rs:28-29]. A property node can be a scalar, vector, color, text document (`TextDoc`), or custom variant defined by the `Value` enum [crates/keyframe/src/lib.rs:1-10].

Properties support animation through collections of `Keyframe` structs containing temporal and spatial Bézier handles, interpolation flags, and key labels. Path-based lookups (e.g., `transform/position` or `transform/#7`) query the property tree hierarchically [crates/project/src/lib.rs:25]. The `Value` enum, aliased as `KV` in the engine, is central to representing diverse data types for properties [crates/engine/src/commands/layer.rs:4].

For detailed documentation on property hierarchies, `Value` variants, interpolation modes, and bezier math, see [Properties, Keyframes and Values](#3.2).

Sources: `crates/project/src/lib.rs:28-29`, `crates/project/src/lib.rs:25`, `crates/engine/src/commands/layer.rs:4`, `crates/keyframe/src/lib.rs:1-10`

---

## 3.3 Expressions Engine

The `effectcraft-expr` crate provides a JavaScript-based expression runtime that drives property values dynamically during composition evaluation. It embeds a JS engine execution context alongside a comprehensive `prelude.js` environment, variable rewriting utilities, random noise generators, and host bridging interfaces. Expressions can reference other layer properties, time variables (`time`, `frames`), and spatial parameters. The `Expression` struct is part of the project model, allowing expressions to be stored and evaluated [crates/project/src/lib.rs:25].

For details on the expression runtime, evaluation pipeline, and security/sandbox boundaries, see [Expressions Engine](#3.3).

Sources: `crates/project/src/lib.rs:25`

---

## 3.4 Foundations: Time, Geometry, Color, Raster, Paths

Lower-level data types are implemented across foundational L0 and L1 crates:
- **Time**: The `effectcraft-time` crate defines the rational `Tick` model and `FrameRate` structures to maintain sample-accurate temporal alignment across varied frame rates [crates/project/src/lib.rs:23, crates/engine/src/commands/comp.rs:12-13].
- **Geometry & Color**: Mathematical vectors, matrices, color spaces, and ICC profiles manage color management pipelines and transforms [crates/project/src/lib.rs:22, crates/project/src/lib.rs:117-124]. The `effectcraft_color` crate provides `BlendMode` and `Label` types used throughout the project model [crates/project/src/lib.rs:22].
- **Raster & Paths**: Image buffer storage, raster scopes, and vector path utilities handle boolean operations, offsetting, and curve fitting.

For full architectural breakdown of these foundational modules, see [Foundations: Time, Geometry, Color, Raster, Paths](#3.4).

Sources: `crates/project/src/lib.rs:22-23`, `crates/project/src/lib.rs:117-124`, `crates/engine/src/commands/comp.rs:12-13`

---

