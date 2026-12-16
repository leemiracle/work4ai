<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 3 Node Library and Evaluation · fetched 2026-11-16 -->

# Node Library and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/nodes/src/catalog.rs](crates/nodes/src/catalog.rs)
- [crates/nodes/src/lib.rs](crates/nodes/src/lib.rs)
- [crates/nodes/src/ops.rs](crates/nodes/src/ops.rs)
- [crates/nodes/tests/distance.rs](crates/nodes/tests/distance.rs)

</details>



The Node Library and Evaluation module handles the definition, cataloging, and execution of procedural material graphs in MaterialCraft. It bridges user-authored node structures with high-performance execution routines, image processing primitives, content-addressed caching, and topological evaluation pipelines. 

For complete technical details, see the child pages:
- [Node Catalog and Operations](#3.1)
- [Cooking Pipeline](#3.2)
- [Caching and Cache Keys](#3.3)
- [Image and Geometry Primitives](#3.4)

Sources: [crates/nodes/src/lib.rs:1-40](), [crates/eval/src/lib.rs:1-46]()

---

## 3.1. Node Catalog and Operations

The `crates/nodes` crate defines the comprehensive library of node types available in MaterialCraft. This includes atomic node definitions, mathematical and geometric image operations, function nodes, pattern nodes, and validation warnings. Nodes are registered via a global catalog providing metadata, parameter definitions, port definitions, and execution closures (`Cook`).

Shared image operations such as Gaussian blurs and Euclidean distance transforms are implemented using parallelized algorithms (`rayon`) to maximize throughput on multi-core CPUs [crates/nodes/src/ops.rs:11-92](). For instance, Gaussian filtering uses selectable sampled kernels or multi-pass box approximations, while distance fields use exact linear-time transforms [crates/nodes/src/ops.rs:11-146]().

```mermaid
graph TD
    subgraph "Natural Language Space: Node System"
      NodeCatalog["Node Catalog"]
      AtomicNodes["Atomic Nodes"]
      ImageOperations["Image Operations"]
    end
    subgraph "Code Entity Space: crates/nodes"
      CatalogFn["catalog::catalog()"]
      FindFn["catalog::find()"]
      GaussianOp["ops::gaussian()"]
      DistanceOp["ops::distance_sq()"]
      NodeDef["NodeDefinition"]
    end
    NodeCatalog --> CatalogFn
    NodeCatalog --> FindFn
    AtomicNodes --> NodeDef
    ImageOperations --> GaussianOp
    ImageOperations --> DistanceOp
```
Sources: [crates/nodes/src/lib.rs:4-38](), [crates/nodes/src/catalog.rs:5-24](), [crates/nodes/src/ops.rs:11-146]()

For details, see [Node Catalog and Operations](#3.1).

---

## 3.2. Cooking Pipeline

The `crates/eval` crate implements the evaluation engine ("cooking pipeline") that transforms declarative package graphs into concrete image and data outputs. The pipeline performs topological sorting and dependency analysis to execute nodes in correct evaluation order, propagating values and images through `CookContext` instances.

Graph execution is initiated via `materialcraft_eval::cook`, which evaluates prepared graphs and resolves node outputs, intermediate results, and cache dependencies [crates/eval/src/lib.rs:27-30]().

```mermaid
graph TD
    subgraph "Natural Language Space: Evaluation Engine"
      CookingPipeline["Cooking Pipeline"]
      TopologicalExecution["Topological Execution"]
      GraphExecution["Graph Execution"]
    end
    subgraph "Code Entity Space: crates/eval"
      CookFn["eval::graph_execution::cook"]
      CookCtx["nodes::CookContext"]
      PreparedGraph["eval::prepared_graph::PreparedGraph"]
      NodeResult["eval::node_result::NodeResult"]
    end
    CookingPipeline --> CookFn
    TopologicalExecution --> PreparedGraph
    GraphExecution --> CookCtx
    CookFn --> NodeResult
```
Sources: [crates/eval/src/lib.rs:27-35](), [crates/nodes/src/lib.rs:25]()

For details, see [Cooking Pipeline](#3.2).

---

## 3.3. Caching and Cache Keys

To prevent redundant execution of expensive procedural sub-graphs, the evaluation engine uses a content-addressed Least Recently Used (LRU) cache (`Cache`). Cache keys (`cache_key`) are constructed deterministically from node definitions, input parameters, connection topologies, and dependency hashes. 

When a graph or node is evaluated, the engine checks the cache for an existing `Cooked` result matching the current key before invoking execution callbacks [crates/eval/src/lib.rs:27-28]().

```mermaid
graph TD
    subgraph "Natural Language Space: Caching Subsystem"
      ContentAddressedCache["Content-Addressed LRU Cache"]
      CacheKeyGeneration["Cache Key Construction"]
      InvalidationLogic["Invalidation and Resolution"]
    end
    subgraph "Code Entity Space: crates/eval"
      CacheStruct["eval::cache::Cache"]
      CacheKeyFn["eval::cache_key"]
      CookedStruct["eval::cooked::Cooked"]
    end
    ContentAddressedCache --> CacheStruct
    CacheKeyGeneration --> CacheKeyFn
    InvalidationLogic --> CookedStruct
```
Sources: [crates/eval/src/lib.rs:4-5](), [crates/eval/src/cache.rs](), [crates/eval/src/cache_key.rs]()

For details, see [Caching and Cache Keys](#3.3).

---

## 3.4. Image and Geometry Primitives

Low-level primitives supporting the node library and render pipelines reside in dedicated core crates. `materialcraft_image` provides copy-on-write image planes supporting single-channel grayscale (`Kind::Gray`) and multi-channel color/normal formats with efficient pixel accessors. `materialcraft-geom` provides mesh structures, Bounding Volume Hierarchies (BVH), and camera models used by downstream rendering and spatial sampling nodes [crates/nodes/src/lib.rs:36]().

Sources: [crates/nodes/src/lib.rs:36](), [crates/eval/src/lib.rs:22-23]()

For details, see [Image and Geometry Primitives](#3.4).

---

