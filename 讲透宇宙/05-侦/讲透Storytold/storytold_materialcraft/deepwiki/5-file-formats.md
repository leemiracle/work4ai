<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 5 File Formats · fetched 2026-11-16 -->

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/file.rs](crates/formats/src/file.rs)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)

</details>



## Purpose and Scope
The `materialcraft-formats` crate (`crates/formats/Cargo.toml`) provides serialization, deserialization, and asset import/export pipelines for MaterialCraft. This encompasses native procedural package files, project archives, portable material definitions, texture codecs, vector graphics, and 3D mesh loaders. 

As a parent page, this section outlines the high-level architecture of file handling within the engine. For granular implementation details, refer to the following child pages:
- [SBS Reader and Writer](#5.1) — Substance XML parsing, serialization, and package layout.
- [Projects, Archives and Portable Materials](#5.2) — `.mcraft` project archives and `.mcmat` portable material bundles.
- [Bitmaps, Vectors and Meshes](#5.3) — Image and DDS codecs, vector import, and mesh validation/processing.

Sources:
- `crates/formats/Cargo.toml` [crates/formats/Cargo.toml:1-28]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package File (.sbs)"]
        B["Project Archive (.mcraft)"]
        C["Portable Material (.mcmat)"]
        D["Mesh Asset (.obj/.gltf)"]
    end

    subgraph "Code Entity Space"
        E["crate::sbs"]
        F["crate::project"]
        G["crate::material"]
        H["crate::mesh::load_mesh"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Figure 1: Mapping high-level file formats to their corresponding parsing modules in `crates/formats`.*

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:4-8]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:115-140]()

---

## 5.1 SBS Reader and Writer
Native procedural material graphs are stored in package files using the `.sbs` extension (`crates/core/src/package.rs`). The SBS format captures node graphs, graph parameters, folder taxonomies, resource bindings, and dependencies. 

The reader and writer components handle XML mapping, validation, and warning accumulation during round-trip serialization. For detailed parsing strategies, format parity specs, and embedded resource management, see [SBS Reader and Writer](#5.1).

Sources:
- `crates/core/src/package.rs` [crates/core/src/package.rs:1-25]()

---

## 5.2 Projects, Archives and Portable Materials
MaterialCraft manages multi-file workspaces through the `.mcraft` project archive format, which bundles package definitions alongside workspace configurations and linked assets. Atomic file operations (`write_atomic`) ensure safe writes via temporary staging and renaming (`crates/formats/src/file.rs`).

For cross-project distribution, `.mcmat` portable material files encapsulate fully resolved graphs and baked parameters. For details on archive structures, resource linking, and export packaging, see [Projects, Archives and Portable Materials](#5.2).

Sources:
- `crates/formats/src/file.rs` [crates/formats/src/file.rs:17-46]()

---

## 5.3 Bitmaps, Vectors and Meshes
Asset ingestion supports a wide array of external formats. Bitmaps and DirectDraw Surfaces (`.dds`, `.png`, `.exr`, etc.) are decoded via `crates/image`, while SVG files provide scalable vector assets. 

3D meshes (`.obj`, `.glb`, `.gltf`) are ingested via `load_mesh`, enforcing strict bounds on vertex and triangle counts (`MAX_TRIANGLES = 4_000_000`), validating finite numeric ranges, and generating fallback UVs, normals, and tangents when absent (`crates/formats/src/mesh.rs`). For complete codec specifications and mesh normalization workflows, see [Bitmaps, Vectors and Meshes](#5.3).

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:28-51]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:10-140]()

```mermaid
graph TD
    subgraph "Input Formats"
        I1["BITMAP_EXTENSIONS"]
        I2["VECTOR_EXTENSIONS"]
        I3["MESH_EXTENSIONS"]
    end

    subgraph "Validation & Processing"
        V1["crate::image::decode"]
        V2["resvg"]
        V3["crate::mesh::load_mesh"]
        V4["crate::mesh::check_vertex_bound"]
    end

    I1 --> V1
    I2 --> V2
    I3 --> V3
    V3 --> V4
```
*Figure 2: Asset ingestion and validation flow across image, vector, and geometry pipelines.*

Sources:
- `crates/formats/src/lib.rs` [crates/formats/src/lib.rs:28-51]()
- `crates/formats/src/mesh.rs` [crates/formats/src/mesh.rs:115-140]()

---

