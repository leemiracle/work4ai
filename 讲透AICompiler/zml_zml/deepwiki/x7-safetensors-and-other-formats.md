<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page SafeTensors and Other Formats · fetched 2026-11-17 -->

# SafeTensors and Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/safetensors.zig](zml/safetensors.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

This document details ZML's support for loading and handling model weight formats, with emphasis on the **SafeTensors** format and the surrounding loading infrastructure. It explains the mechanisms for parsing SafeTensors indexes, reading tensor data, managing metadata, and the integration of other formats. The goal is to provide a comprehensive technical understanding of how model weights from various formats are ingested and made available as in-memory tensors, ready for use in inference or further compilation.

The section pertains to the leaf page "4.2.2" in the larger model development documentation hierarchy. For context on model creation and execution, see [Section 4.1 Creating Models](4.1) and [Section 4.3 Model Compilation and Execution](4.3).

---

## Supported File Formats in ZML

ZML currently supports several formats for model weights, each integrated via dedicated parsing and loading logic:

| Format              | Extension(s)            | Implementation Module       | Description                                   |
|---------------------|------------------------|-----------------------------|-----------------------------------------------|
| **SafeTensors**     | `.safetensors`          | `zml/safetensors.zig`       | Single-file binary format with JSON header indexing multiple tensors safely. |
| **SafeTensors Index** | `.safetensors.index.json` | `zml/safetensors.zig`       | Multi-file, sharded format with JSON index mapping multiple tensor files.     |
| **GGUF (Planned)**  | `.gguf`                  | `zml/io.zig`                 | GGML Unified Format, with partial or planned support.                        |
| **NeMo Archives**   | `.nemo`                  | `zml/io.zig`                 | NVIDIA NeMo archive format (often YAML + SafeTensors).                       |

The format detection and registry construction process centers on the `fetchRegistry` function in `zml/safetensors.zig`. It identifies the type by file extension and dispatches to the corresponding parsing routine, ultimately producing a `TensorRegistry` which catalogs all tensors in the model.

### Format Detection and Registry Construction

```mermaid
graph TB
    Input["safetensors.fetchRegistry()<br/>[zml/safetensors.zig]"]
    
    Detect["resolveFiletype()<br/>[zml/safetensors.zig]"]
    Single["parseSafetensors()<br/>[zml/safetensors.zig]"]
    Sharded["parseSafetensorsIndex()<br/>[zml/safetensors.zig]"]
    
    Input --> Detect
    Detect -->|".safetensors"| Single
    Detect -->|".index.json"| Sharded
    
    Single --> Registry["TensorRegistry<br/>[zml/safetensors.zig]"]
    Sharded --> Registry
    Registry --> Store["TensorStore<br/>[zml/io.zig]"]
```

Sources: `[zml/safetensors.zig:22-64]()`, `[zml/io.zig:26-47]()`

---

## SafeTensors Format and Implementation

SafeTensors is the primary format due to its safety guarantees, zero-copy potential, and wide adoption. ZML's implementation focuses on efficient parsing, aligned streaming from disk, and seamless integration with the system's abstract TensorStore.

### TensorRegistry

The `TensorRegistry` is a central data structure that holds metadata (name, shape, dtype, file offset, file URI) for all tensors discovered in the model files or index. It supports both single-file (classic `.safetensors`) and multi-file sharded (index-based) formats.

- Tensors are stored as `safetensors.Tensor` structures, each containing:
  - `DataType`: The datatype of tensor elements.
  - `Shape`: The shape as an array of dimensions.
  - `offset`: Byte offset inside the file for the tensor data.
  - `file_uri`: The name or path of the data file.

### TensorReader

To read tensor data efficiently, `TensorReader` handles files with mmap-like access and supports alignment-aware reading, crucial for DMA and hardware acceleration.

- `TensorReader.init` opens the data file, seeks to the tensor's byte offset, and calculates padding if alignment constraints exist.
- The reader provides an `interface` exposing two modes:
  - Unaligned streaming (`stream`, `discard`).
  - Aligned streaming (`streamAligned`, `discardAligned`), which ensures that data blocks read are correctly aligned both on disk and in memory buffers.

The alignment handling uses byte offset adjustments and writer buffer manipulation to maintain required buffer boundaries, minimizing overhead and CPU underutilization.

```mermaid
graph LR
    TensorReader_Init["TensorReader.init() Opens file, seeks offset, calculates padding<br/>[zml/safetensors.zig:82-125]"]
    StreamAligned["streamAligned() Reads with alignment<br/>[zml/safetensors.zig:159-207]"]
    Stream["stream() Reads without alignment"]

    TensorReader_Init --> StreamAligned
    TensorReader_Init --> Stream
```

Sources: `[zml/safetensors.zig:66-125]()`, `[zml/safetensors.zig:159-207]()`

---

## TensorStore: Unified Weight Access Abstraction

The `TensorStore` in `zml/io.zig` is the principal interface for users and other subsystems to access model weights by name or ID.

- It wraps a `TensorRegistry` and manages mappings from tensor IDs to sources, allowing for multiple backing tensors per logical weight.
- Uses an arena allocator to duplicate and manage tensor descriptors ensuring lifetime safety.
- Supports explicit association of tensors to memory kinds (default, host pinned, etc.).

### View and Prefixing Hierarchy

To support hierarchical model naming (e.g., `layer1.attention.weight`), the `TensorStore.View` struct provides scoped, prefix-based views:

- `withPrefix(prefix)` - narrows the tensor namespace by appending a prefix.
- `withLayer(index)` - helper to scope tensors under numeric-layered keys.
- `parent()` and `root()` - traverse view scopes upward and to the root.

### Creating Tensors in TensorStore

`View.maybeCreateTensor()` attempts to instantiate a `zml.Tensor` from the store using a subkey, plus dimension tags and sharding directives. If the tensor is found, it calls format-specific readers under the hood to load or map the tensor data.

### Flow: From Model Path and Weight Name to Live Tensor

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelPath["'path/to/model'"]
        WeightName["'layers.0.weight'"]
        DType["'F16'"]
    end

    subgraph "Code Entity Space"
        TR["safetensors.TensorRegistry<br/>[zml/safetensors.zig]"]
        TS["io.TensorStore<br/>[zml/io.zig]"]
        View["io.TensorStore.View<br/>[zml/io.zig]"]
        Tensor["zml.Tensor<br/>[zml/tensor.zig]"]
    end

    ModelPath --> TR
    TR --> TS
    TS --> View
    WeightName --> View
    View -->|"maybeCreateTensor() / createTensor()"| Tensor
    DType --> Tensor
```

Sources: `[zml/io.zig:26-40]()`, `[zml/io.zig:63-91]()`, `[zml/io.zig:169-179]()`

---

## Integration with the Virtual File System (VFS)

ZML employs a Virtual File System abstraction to uniformly handle different model storage backends:

- Allows transparent access to local files, HTTP(S), HuggingFace Hub repositories, S3 buckets, and Google Cloud Storage.
- The VFS handlers (e.g., `VFS.File`, `VFS.HTTP`, `VFS.HF`, `VFS.S3`) register themselves to handle URI schemes and provide async streaming capabilities.
- This abstraction enhances modularity and enables straightforward remote model weight streaming.

Example VFS registration and usage occurs in `examples/io/main.zig`, demonstrating protocols for:

- `file`: local filesystem.
- `https`: HTTPS remote files.
- `hf`: HuggingFace Hub model repository streaming.

### Memory and DMA Allocators

Loading weights from disk or remote sources into device-ready memory involves different DMA-capable allocators:

- `DmaMapAllocator` maps host memory for CUDA platforms, using `pjrt_client.dmaMap`.
- `UninitializedBufferAllocator` creates zero-copy PJRT buffers for TPU and OneAPI backends.

These allocators ensure the loaded tensors are optimally placed in memory suitable for the target accelerator without superfluous copies.

Sources: `[zml/io.zig:5,26-33]()`, `[examples/io/main.zig:31-55]()`, `[zml/mem.zig:17-60]()`, `[zml/mem.zig:121-180]()`

---

## Sharding and Partitioning of Weights on Load

ZML supports sharding models across multiple devices, and the TensorStore integrates with this system to apply partitioning rules at tensor creation time.

- Sharding abstractions (`Sharding`, `Partitioning`) define how tensors are split over axes and devices.
- The `TensorStore.View.maybeCreateTensorInternal` applies a `Partitioning` strategy (e.g., replicated, sharded across devices).
- This axis-based sharding ensures that tensors loaded are consistent with the compiled computation partitioning and physical mesh.

### Sharding Resolution and Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Mesh["Device Mesh (e.g. 2x4 GPU grid)"]
        Axis["Logical Axis (e.g. 'hidden')"]
    end

    subgraph "Code Entity Space"
        SD["Sharding [zml/Sharding.zig]"]
        PT["Partitioning [zml/Sharding.zig]"]
        TSV["TensorStore.View [zml/io.zig]"]
        ResTensor["zml.Tensor"]
    end

    Mesh --> SD
    Axis --> SD
    SD --> PT
    PT --> TSV
    TSV -->|"applyPartitioning()"| ResTensor
```

Sources: `[zml/Sharding.zig:57-77]()`, `[zml/io.zig:161-179]()`, `[examples/sharding/main.zig:194-197]()`

---

## Format-Specific Parsing and TensorStore Population

- SafeTensors and SafeTensors Index formats are parsed by `parseSafetensors` and `parseSafetensorsIndex` respectively, which populate the `TensorRegistry`.
- The `TensorStore` leverages this registry to map tensor keys and IDs to retrieval metadata, instantiating `TensorReader`s on-demand for reading raw data.
- Other formats such as GGUF or NeMo, while supported by the general loader framework, may have custom parsing logic integrated into loaders in `zml/io.zig` or external tools.

Loading large models involves asynchronous I/O and memory mapping, ensuring efficient parallel loading and minimal runtime overhead.

---

## Example: `examples/io/main.zig` Utility

The `examples/io/main.zig` program demonstrates the capabilities and usage of the model loading stack:

- Commands to browse VFS repositories (`ls`, `tree`, `cat`).
- Inspect SafeTensors contents (`safetensors` command) by parsing tensor metadata and printing structured trees.
- Benchmark and test full model loading (`load` command) that connects the registry, TensorStore, platform selection, and memory loading.

This example is a practical reference for the end-to-end flow of loading weights in different formats.

Sources: `[examples/io/main.zig:19-170]()`

---

# Summary

ZML provides robust support for SafeTensors and related model weight formats through a layered architecture:

- Format detection and parsing yield a `TensorRegistry` of tensor metadata.
- `TensorStore` wraps the registry, enables hierarchical namespace views, and lazily instantiates `TensorReader`s that perform aligned streaming.
- VFS abstractions enable uniform access to local and remote model weight sources.
- Memory allocators optimize for device-specific requirements (CUDA, TPU, etc.).
- Sharding integration ensures loaded weights fit distributed execution topologies.

This design enables safe, fast, zero-copy model loading, critical to high-performance AI inference workflows.

# References

- `zml/safetensors.zig` [22-64, 66-125, 159-207]()
- `zml/io.zig` [26-51, 63-93, 169-179]()
- `zml/Sharding.zig` [57-77]()
- `examples/io/main.zig` [19-170]()
- `zml/mem.zig` [17-60, 121-180]()
- `examples/sharding/main.zig` [194-197]()

---

