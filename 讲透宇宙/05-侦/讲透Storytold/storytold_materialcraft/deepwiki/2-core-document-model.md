<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 2 Core Document Model · fetched 2026-11-16 -->

# Core Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/package.rs](crates/core/src/package.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/formats/Cargo.toml](crates/formats/Cargo.toml)
- [crates/formats/src/lib.rs](crates/formats/src/lib.rs)
- [crates/formats/src/mesh.rs](crates/formats/src/mesh.rs)

</details>



## Purpose and Scope

The Core Document Model (L0 data model) defines the foundational data structures for procedural material authoring in `materialcraft-core`. It manages the hierarchical containers of packages, graphs, nodes, connections, parameter typing, and canvas annotations that drive evaluation and rendering workflows.

Sources: `crates/core/src/lib.rs:1-89`

---

### Document Structure Hierarchy

```mermaid
graph TD
    Pkg["Package (crates/core/src/package.rs:7)"] -->|contains| Grp["Graph (crates/core/src/graph.rs:11)"]
    Grp -->|contains| Nd["Node (crates/core/src/node.rs)"]
    Grp -->|contains| Conn["Connection (crates/core/src/connection.rs)"]
    Grp -->|contains| Frm["Frame (crates/core/src/frame.rs)"]
```

Sources: `crates/core/src/package.rs:7-25`, `crates/core/src/graph.rs:11-61`

---

## 2.1 Packages, Graphs and Nodes

A `Package` acts as the root container holding a collection of `Graph` instances, folder hierarchies, embedded resources, and cached package dependencies (`crates/core/src/package.rs:7-25`). Each `Graph` encapsulates a node-based procedural network comprising `Node` structs, directed `Connection` edges, and layout structural elements such as `Frame` regions (`crates/core/src/graph.rs:11-61`).

For detailed specifications on package storage, graph folders, instance resolution, and document paths, see [Packages, Graphs and Nodes](#2.1).

Sources: `crates/core/src/package.rs:7-25`, `crates/core/src/graph.rs:11-61`

---

## 2.2 Parameters, Values and Exposed Inputs

Nodes and graphs expose configurable properties through strongly-typed `Value` enums and `ExposedParameter` descriptors (`crates/core/src/value.rs`, `crates/core/src/exposed_parameter.rs`). Nodes maintain base parameters (`BaseParameters`) that control output resolution, pixel formats, random seeds, and tiling inheritance (`crates/core/src/base_parameters.rs`), while presets (`Preset`) store named sets of parameter overrides (`crates/core/src/preset.rs`).

---

### Parameter and Evaluation Mapping

```mermaid
graph TD
    Exp["ExposedParameter (crates/core/src/exposed_parameter.rs)"] -->|definesDefault| Val["Value (crates/core/src/value.rs)"]
    Base["BaseParameters (crates/core/src/base_parameters.rs)"] -->|configures| Nd["Node (crates/core/src/node.rs)"]
    Pst["Preset (crates/core/src/preset.rs)"] -->|overrides| Val
```

Sources: `crates/core/src/lib.rs:44-85`, `crates/core/src/graph.rs:11-61`

For details on value types, parameter editors, exposed inputs, and preset management, see [Parameters, Values and Exposed Inputs](#2.2).

Sources: `crates/core/src/lib.rs:44-85`

---

## 2.3 Function Graphs and Pattern Graphs

The L0 data model extends beyond static material graphs to support reusable subroutines and procedural pattern generators via `FunctionGraph` and `PatternGraph` models (`crates/core/src/function_graph.rs`, `crates/core/src/pattern_graph.rs`). These structures handle parameter function compilation, instance scoping (`FunctionGraphTarget`), and canvas visual metadata (`CanvasAnnotations`).

For details on function compilation, symbol resolution, FX-Map pattern graphs, and canvas comment annotations, see [Function Graphs and Pattern Graphs](#2.3).

Sources: `crates/core/src/lib.rs:18-39`

---

