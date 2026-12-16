<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 7 Model Import and Storage · fetched 2026-11-19 -->

# Model Import and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/saving-and-loading.md](burn-book/src/saving-and-loading.md)
- [crates/burn-store/README.md](crates/burn-store/README.md)
- [crates/burn-store/src/adapter.rs](crates/burn-store/src/adapter.rs)
- [crates/burn-store/src/keyremapper.rs](crates/burn-store/src/keyremapper.rs)
- [crates/burn-store/src/lib.rs](crates/burn-store/src/lib.rs)
- [crates/burn-store/src/pytorch/store.rs](crates/burn-store/src/pytorch/store.rs)
- [crates/burn-store/src/pytorch/tests/store/mod.rs](crates/burn-store/src/pytorch/tests/store/mod.rs)
- [crates/burn-store/src/safetensors/store.rs](crates/burn-store/src/safetensors/store.rs)
- [crates/burn-store/src/safetensors/tests/direct_access.rs](crates/burn-store/src/safetensors/tests/direct_access.rs)
- [crates/burn-store/tests/safetensors_atomic_save.rs](crates/burn-store/tests/safetensors_atomic_save.rs)

</details>



Burn provides a robust ecosystem for model persistence, external weight checkpoint ingestion, and cross-framework interoperability. This ecosystem includes two main capabilities:

1. **Model Import**: Converting pre-trained models from external formats such as ONNX and PyTorch into Burn-compatible representations and Rust code.
2. **Model Storage**: Persisting and loading trained Burn models using efficient and flexible storage formats like Burnpack (`.bpk`), SafeTensors (`.safetensors`), and legacy PyTorch checkpoint files (`.pt`, `.pth`).

Detailed information on importing and storage mechanisms is covered in dedicated child pages. This page offers a high-level overview linking those concepts and illustrating how they fit together in the Burn framework.

Sources: [burn-book/src/saving-and-loading.md:3-190]()

---

## Overview

Burn supports two complementary systems for model management, addressing both the conversion of existing models into Burn and the serialization of Burn models for reuse and deployment:

| System | Primary Use Case | When It Runs | Key Crates & Modules |
|---|---|---|---|
| **Model Import** | Importing pre-trained ONNX or PyTorch models | Build or Initialization time | `burn-onnx`, `pytorch-reader` |
| **Model Storage** | Saving/loading Burn model weights and states | Runtime | `burn-store`, `burn-pack`, `burn_store::BurnpackStore` |

Within runtime storage, Burn exposes two abstraction tiers:

| API Tier | Core Types & Traits | Key Features |
|---|---|---|
| **burn-store API** | `BurnpackStore`, `SafetensorsStore`, `PytorchStore`, `ModuleSnapshot` | Zero-copy mmap, cross-framework adapters, key remapping, lazy loading |
| **Core Record API** | `ModuleRecord` | Simple non-generic record serialization, format-agnostic |

Sources: [burn-book/src/saving-and-loading.md:11-17](), [burn-book/src/saving-and-loading.md:24-36](), [crates/burn-store/src/lib.rs:1-125]()

---

## System Architecture

The following diagram illustrates how model import and storage concepts relate to concrete code entities in the Burn codebase, bridging natural language descriptions to code entities like `BurnpackStore`, `SafetensorsStore`, and `ModuleSnapshot`.

### Model Import and Storage Code Entity Architecture

```mermaid
graph TB
    subgraph "External Formats"
        onnx["Model.onnx"]
        pytorch["Model.pt / .pth"]
        safetensors["Model.safetensors"]
    end

    subgraph "Import & Reading Crates"
        burnonnx["burn-onnx"]
        pyreader["pytorch_reader::PytorchReader"]
    end

    subgraph "Burn Store Crate"
        burnpackstore["burn_store::BurnpackStore"]
        safetensorsstore["burn_store::SafetensorsStore"]
        pytorchstore["burn_store::PytorchStore"]
        modulesnapshot["burn_store::ModuleSnapshot"]
    end

    onnx --> burnonnx
    pytorch --> pyreader
    pytorch --> pytorchstore
    safetensors --> safetensorsstore
    pyreader --> pytorchstore
    
    modulesnapshot --> burnpackstore
    modulesnapshot --> safetensorsstore
    modulesnapshot --> pytorchstore
```

Sources: [burn-book/src/saving-and-loading.md:79-125](), [crates/burn-store/src/pytorch/store.rs:73-130](), [crates/burn-store/src/lib.rs:108-125]()

---

## Model Import and Ingestion Overview

Burn enables importing model weights and parameters from prominent external deep learning frameworks, facilitating reuse of pre-trained networks:

- The **PyTorch import** workflow relies on the `pytorch-reader` crate [crates/burn-store/src/lib.rs:116-124](), a standalone checkpoint and pickle parser that supports various PyTorch checkpoint formats including nested `state_dict`s. This allows Burn to directly load `.pt` and `.pth` files seamlessly with automatic weight transformation (e.g., transposing linear layers, renaming normalization parameters) [crates/burn-store/src/pytorch/store.rs:73]().
- **ONNX import** is supported via the external `burn-onnx` crate, which converts ONNX model files into Burn IR and Rust code representations.

These import workflows allow the translation of popular model formats into Burn’s tensor and module abstractions, preparing them for training or inference in Rust.

For detailed information on the ONNX and PyTorch import mechanisms, including pickle reading, storage, and nested data deserialization, see the child page **[ONNX and PyTorch Import](#7.1)**.

Sources: [crates/burn-store/src/lib.rs:108-125](), [burn-book/src/saving-and-loading.md:115-165]()

---

## Model Storage and Persistence Overview

Burn’s runtime model persistence is encapsulated in the `burn-store` crate [crates/burn-store/src/lib.rs:3-9](), which manages model weight storage and loading with flexible and efficient support for multiple serialization formats:

- **Burnpack format (`.bpk`)**: Burn’s native binary format featuring CBOR metadata, ParamId-based persistence for stateful training, and built-in support for no-std environments [crates/burn-store/src/lib.rs:13-18](). Offers memory-efficient streaming saves and zero-copy loading.
- **SafeTensors format (`.safetensors`)**: An industry-standard serialization offering secure, fast tensor storage used widely in HuggingFace projects and supported by Burn for model interchange [burn-book/src/saving-and-loading.md:86-86]().
- **PyTorch checkpoint files (`.pt` / `.pth`)**: Supported for read-only loading using `PytorchStore` [crates/burn-store/src/pytorch/store.rs:71-72](), with automatic adaptations for naming and tensor layout differences.

The `burn-store` API provides:

- **Zero-copy memory-mapped loading** for large models to minimize memory usage.
- **Filtering and remapping** to selectively load subsets of model parameters and rename keys for compatibility. The `KeyRemapper` struct [crates/burn-store/src/keyremapper.rs:26-30]() handles pattern-based remapping rules.
- **Adapters** that transform tensor data during load/save (e.g., PyTorch-to-Burn conversions, dtype casting) [crates/burn-store/src/adapter.rs:4-7](). The `ModuleAdapter` trait [crates/burn-store/src/adapter.rs:93-144]() defines the interface for these transformations.
- **Flexible partial loading** for incomplete checkpoint recovery [burn-book/src/saving-and-loading.md:71-72]().

At the core, the `ModuleSnapshot` trait allows uniform collection (`collect()`) and application (`apply()`) of parameters across modules with the different stores exposing common interfaces. The `Applier` struct is responsible for applying loaded tensors to module parameters, while `Collector` gathers module tensors.

For deep details on zero-copy loading, key remapping, filtering, appliers, collectors, and backward compatibility, please visit **[Model Records and Persistence](#7.2)**.

Sources: [burn-book/src/saving-and-loading.md:72-88](), [burn-book/src/saving-and-loading.md:81-190](), [crates/burn-store/src/lib.rs:1-155](), [crates/burn-store/src/keyremapper.rs:26-30](), [crates/burn-store/src/adapter.rs:4-7](), [crates/burn-store/src/adapter.rs:93-144]()

---

## Child Pages

This parent page primarily introduces foundational concepts and links to the following child pages for technical detail:

- **[ONNX and PyTorch Import](#7.1)**  
  Describes how Burn imports models: ONNX workflow via `burn-onnx`, PyTorch import via `pytorch-reader` and `burn-store` for loading `.pt`/`.pth` weights, pickle reading, and deserialization strategies.  
  Sources: [crates/burn-store/src/pytorch/store.rs:73-130](), [crates/burn-store/src/lib.rs:108-125]()

- **[Model Records and Persistence](#7.2)**  
  Covers `burn-store` internals for saving/loading parameters using Burnpack format, SafeTensors support, zero-copy loading, tensor remapping/filtering approaches, appliers and collectors, adapters for cross-format transformation, and backward compatibility mechanisms.  
  Sources: [burn-book/src/saving-and-loading.md:72-102](), [crates/burn-store/src/lib.rs:1-155]()

---

By structuring model import and storage capabilities with modular crates and adapters, Burn provides a flexible foundation for high-performance training and deployment workflows compatible with popular external frameworks and formats.

Sources: [burn-book/src/saving-and-loading.md:1-190](), [crates/burn-store/src/lib.rs:1-155](), [crates/burn-store/src/pytorch/store.rs:1-130]()

---

