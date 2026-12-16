<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 6 Data Loading · fetched 2026-11-17 -->

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/dataset.md](burn-book/src/building-blocks/dataset.md)
- [crates/burn-communication/src/util.rs](crates/burn-communication/src/util.rs)
- [crates/burn-core/src/data/dataloader/base.rs](crates/burn-core/src/data/dataloader/base.rs)
- [crates/burn-core/src/data/dataloader/batch.rs](crates/burn-core/src/data/dataloader/batch.rs)
- [crates/burn-core/src/data/dataloader/batcher.rs](crates/burn-core/src/data/dataloader/batcher.rs)
- [crates/burn-core/src/data/dataloader/builder.rs](crates/burn-core/src/data/dataloader/builder.rs)
- [crates/burn-core/src/data/dataloader/multithread.rs](crates/burn-core/src/data/dataloader/multithread.rs)
- [crates/burn-core/src/data/dataloader/split.rs](crates/burn-core/src/data/dataloader/split.rs)
- [crates/burn-core/src/data/dataloader/strategy.rs](crates/burn-core/src/data/dataloader/strategy.rs)
- [crates/burn-dataset/src/dataset/base.rs](crates/burn-dataset/src/dataset/base.rs)
- [crates/burn-dataset/src/dataset/dataframe.rs](crates/burn-dataset/src/dataset/dataframe.rs)
- [crates/burn-dataset/src/dataset/iterator.rs](crates/burn-dataset/src/dataset/iterator.rs)
- [crates/burn-dataset/src/dataset/mod.rs](crates/burn-dataset/src/dataset/mod.rs)
- [crates/burn-dataset/src/lib.rs](crates/burn-dataset/src/lib.rs)
- [crates/burn-dataset/src/transform/mod.rs](crates/burn-dataset/src/transform/mod.rs)
- [crates/burn-dataset/src/transform/options.rs](crates/burn-dataset/src/transform/options.rs)
- [crates/burn-dataset/src/transform/partial.rs](crates/burn-dataset/src/transform/partial.rs)
- [crates/burn-dataset/src/transform/sampler.rs](crates/burn-dataset/src/transform/sampler.rs)
- [crates/burn-dataset/src/transform/selection.rs](crates/burn-dataset/src/transform/selection.rs)
- [crates/burn-dataset/src/transform/window.rs](crates/burn-dataset/src/transform/window.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs](crates/burn-train/src/learner/supervised/strategies/ddp/processor.rs)
- [crates/burn-train/tests/gradient_accumulation.rs](crates/burn-train/tests/gradient_accumulation.rs)

</details>



This page provides an overview of the data loading and batching systems in Burn, spanning storage backends, lazy transformations, and parallel data loaders [burn-book/src/building-blocks/dataset.md:1-24](). Burn's data loading architecture is partitioned between the `burn-dataset` crate (handling raw data ingestion, persistence, and transformations) and `burn-core` (handling batching, iteration, and multi-threaded loading) [burn-book/src/building-blocks/dataset.md:1-24](). 

For deep technical details on individual dataset types, error handling, the HuggingFace downloader, and custom batching implementations, see [Dataset API and Batching](#6.1). For GPU-accelerated computer vision operations and image datasets, see [Vision and Computer Vision Ops](#6.2).

Sources: [burn-book/src/building-blocks/dataset.md:1-24]()

---

## Overview

The framework relies on a unified `Dataset<I, E>` abstraction that cleanly decouples how data is stored from how it is transformed, batched, and fed into training pipelines [burn-book/src/building-blocks/dataset.md:3-12](). This architecture enables modular construction of data pipelines that can scale from in-memory datasets to large persistent stores, supporting lazy transformations and efficient iteration with parallel workers [burn-book/src/building-blocks/dataset.md:34-41]().

Sources: [burn-book/src/building-blocks/dataset.md:3-12](), [burn-book/src/building-blocks/dataset.md:34-41]()

---

## The `Dataset` Trait

The core abstraction across all data sources is the `Dataset<I, E>` trait defined in `burn-dataset` [burn-book/src/building-blocks/dataset.md:13-24](). It defines a fixed-length collection supporting random access by index [burn-book/src/building-blocks/dataset.md:34-37]().

```rust
pub trait Dataset<I, E = DatasetError>: Send + Sync
where
    E: Error + Send + Sync + 'static,
{
    fn get(&self, index: usize) -> Result<I, E>;
    fn len(&self) -> usize;
}
``` [burn-book/src/building-blocks/dataset.md:13-24]()

Key design attributes:

- **Random Access:** Items are retrieved via integer indices in constant time, supporting efficient shuffling and batching [burn-book/src/building-blocks/dataset.md:34-37]().
- **Error Propagation:** Retrieval returns a `Result<I, E>` to enable robust handling of data access errors during iteration [burn-book/src/building-blocks/dataset.md:26-28]().
- **Thread Safety:** `Send + Sync` bounds enable safe concurrent loading across worker threads [burn-book/src/building-blocks/dataset.md:17-20]().

This trait models a collection of items accessible by index, analogous to PyTorch’s dataset abstraction but generalized for both synchronous and error-prone IO [burn-book/src/building-blocks/dataset.md:10-12]().

Sources: [burn-book/src/building-blocks/dataset.md:10-38]()

---

## Architectural Mapping: Data Loading Systems and Code Entities

This diagram connects natural language concepts of data loading modules with their corresponding code entities (`Dataset`, `InMemDataset`, `SqliteDataset`, `DataframeDataset`, `SamplerDataset`, `SelectionDataset`, `ShuffledDataset`, `PartialDataset`, `MapperDataset`, `ComposedDataset`, `WindowsDataset`, `Batcher`, `DataLoader`) in the Burn codebase.

Title: "Data Loading System Component Architecture"

```mermaid
flowchart TD
    subgraph StorageBackend["Storage Backends (burn-dataset)"]
        InMemDataset["InMemDataset"]
        SqliteDataset["SqliteDataset"]
        DataframeDataset["DataframeDataset"]
    end

    subgraph Transformations["Dataset Transformations (burn-dataset)"]
        SamplerDataset["SamplerDataset"]
        SelectionDataset["SelectionDataset"]
        ShuffledDataset["ShuffledDataset"]
        PartialDataset["PartialDataset"]
        MapperDataset["MapperDataset"]
        ComposedDataset["ComposedDataset"]
        WindowsDataset["WindowsDataset"]
    end

    subgraph LoadingLayer["Loading & Batching (burn-core)"]
        Batcher["Batcher Trait"]
        DataLoader["DataLoader"]
    end

    subgraph ExternalDatasets["External Sources"]
        HuggingfaceDatasetLoader["HuggingfaceDatasetLoader"]
    end

    HuggingfaceDatasetLoader --> SqliteDataset
    InMemDataset --> SamplerDataset
    SqliteDataset --> SamplerDataset
    DataframeDataset --> SamplerDataset

    SamplerDataset --> SelectionDataset
    SelectionDataset --> ShuffledDataset
    ShuffledDataset --> PartialDataset
    PartialDataset --> MapperDataset
    MapperDataset --> ComposedDataset
    ComposedDataset --> WindowsDataset

    Batcher --> DataLoader
    DataLoader --> TrainingLoop["SupervisedTraining"]
```

Sources: [burn-book/src/building-blocks/dataset.md:53-62](), [crates/burn-dataset/src/dataset/dataframe.rs:32-37](), [crates/burn-dataset/src/transform/sampler.rs:128-133](), [crates/burn-dataset/src/transform/selection.rs:39-47]()

---

## Storage Backends

Burn includes several dataset backends optimized for different scales and modalities [crates/burn-dataset/src/lib.rs:11-18]():

| Dataset Type           | Location                                       | Characteristics                                           |
|-----------------------|------------------------------------------------|-----------------------------------------------------------|
| `InMemDataset<I>`     | `crates/burn-dataset/src/dataset/in_memory.rs` | Small datasets held fully in-memory as vectors [crates/burn-dataset/src/lib.rs:11-12]() |
| `SqliteDataset<I>`    | `crates/burn-dataset/src/dataset/sqlite/mod.rs`  | Large datasets, persistent storage with SQLite/Turso [crates/burn-dataset/src/lib.rs:21-22]() |
| `DataframeDataset<I>` | `crates/burn-dataset/src/dataset/dataframe.rs` | Structured tabular data using Polars DataFrame [crates/burn-dataset/src/dataset/dataframe.rs:32-37]() |

Each backend supports the `Dataset` trait with a default error implementation `DatasetError` or custom error types such as `SqliteDatasetError` or `DataframeDatasetError` [burn-book/src/building-blocks/dataset.md:28-46](), [crates/burn-dataset/src/dataset/dataframe.rs:14-20]().

For more on error handling and backend-specific configurations, see [Dataset API and Batching](#6.1).

Sources: [burn-book/src/building-blocks/dataset.md:28-46](), [crates/burn-dataset/src/dataset/dataframe.rs:14-37](), [crates/burn-dataset/src/lib.rs:11-28]()

---

## Dataset Transformations and Lazy Composition

To enable flexible and efficient data pipeline construction, Burn provides a set of composable, lazy dataset transformations [burn-book/src/building-blocks/dataset.md:39-41]():

| Transformation         | Description                                                                                                     |
|-----------------------|-----------------------------------------------------------------------------------------------------------------|
| `SamplerDataset`       | Samples items from an underlying dataset to model custom distributions and epoch sizes [burn-book/src/building-blocks/dataset.md:55-55]. |
| `SelectionDataset`     | Selects a fixed subset of dataset items by index; supports shuffling and reselection [burn-book/src/building-blocks/dataset.md:56-56]. |
| `ShuffledDataset`      | Shuffles a wrapped dataset; implemented as a thin wrapper around `SelectionDataset` [burn-book/src/building-blocks/dataset.md:57-57]. |
| `PartialDataset`       | Returns a contiguous sub-range view of the base dataset [burn-book/src/building-blocks/dataset.md:58-58]. |
| `MapperDataset`        | Lazily computes transformations on items as they are retrieved [burn-book/src/building-blocks/dataset.md:59-59]. |
| `ComposedDataset`      | Combines multiple datasets together to produce one larger concatenated dataset without copying data [burn-book/src/building-blocks/dataset.md:60-60]. |
| `WindowsDataset`       | Provides overlapping, sliding windows of data from the input dataset; useful for temporal data and sequences [burn-book/src/building-blocks/dataset.md:61-61]. |

These transformations reduce the need for costly pre-processing steps and allow pipelines to start immediately [burn-book/src/building-blocks/dataset.md:39-41](). They can be chained arbitrarily to model complex data distributions or augmentations [burn-book/src/building-blocks/dataset.md:49-52]().

For details on the full transformation suite, see [Dataset API and Batching](#6.1).

Sources: [burn-book/src/building-blocks/dataset.md:39-62]()

---

## Parallel Loading and Batching

The transition from individual dataset items to model-ready batches is handled by the `DataLoader`, `BatchDataLoader`, `MultiThreadDataLoader`, and `Batcher` components defined primarily in `burn-core` [crates/burn-core/src/data/dataloader/multithread.rs:19-36](), [crates/burn-core/src/data/dataloader/batch.rs:11-18](), [burn-core/src/data/dataloader/builder.rs:10-19]().

### Data Loading Flow and Interactions

Title: "DataLoader and Batcher Execution Sequence"

```mermaid
sequenceDiagram
    participant BatchDataLoader as BatchDataLoader
    participant Batcher as Batcher
    participant Dataset as Dataset

    BatchDataLoader->>Dataset: "get(index)"
    Dataset-->>BatchDataLoader: "Result<Item, Error>"
    loop "Batch Accumulation"
        BatchDataLoader->>BatchDataLoader: "Accumulate items into batch strategy"
    end
    BatchDataLoader->>Batcher: "batch(items)"
    Batcher-->>BatchDataLoader: "Batched tensor output"
    BatchDataLoader-->>TrainingLoop: "Feed batch to training loop"
```

Sources: [burn-core/src/data/dataloader/batch.rs:11-18](), [crates/burn-core/src/data/dataloader/multithread.rs:19-36]()

- The `BatchDataLoader` or `MultiThreadDataLoader` uses multiple worker threads to fetch items in parallel via indexed `get` calls [crates/burn-core/src/data/dataloader/multithread.rs:19-36](), [crates/burn-core/src/data/dataloader/batch.rs:76-98]().
- Items gathered are accumulated then passed to the configured `Batcher` implementation [crates/burn-core/src/data/dataloader/batch.rs:191-204]().
- The `Batcher` converts vectors of items into batched tensors suitable for model input [crates/burn-core/src/data/dataloader/batch.rs:203-203]().
- The resulting tensor batches flow into the main training or inference loops [crates/burn-core/src/data/dataloader/batch.rs:203-210]().

This architecture maximizes throughput by overlapping IO and computation and provides flexibility with custom batching or error handling [burn-core/src/data/dataloader/multithread.rs:19-36]().

For details on `DataLoaderBuilder`, worker pools, and batching strategies, see [Dataset API and Batching](#6.1).

Sources: [crates/burn-core/src/data/dataloader/batch.rs:76-216](), [crates/burn-core/src/data/dataloader/multithread.rs:19-36]()

---

## Child Pages

| Page                         | Description                                                                                                           |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| [Dataset API and Batching](#6.1)  | Deep dive on the `Dataset` trait, `DataLoader` parallelization, `Batcher` trait and implementations, SQLite datasets, the HuggingFace downloader, and dataset transforms. Also covers CSV and DataFrame-backed datasets. |
| [Vision and Computer Vision Ops](#6.2) | GPU-accelerated computer vision primitives in the `burn-vision` crate (connected components, NMS, morphology, image transforms), plus support for `image_folder` dataset and custom image datasets. |

Sources: [burn-book/src/building-blocks/dataset.md:1-24]()

---

This page offers a high-level orientation to Burn's data ingestion and batching system, with detailed building blocks and implementation specifics covered in the linked child pages.

---

