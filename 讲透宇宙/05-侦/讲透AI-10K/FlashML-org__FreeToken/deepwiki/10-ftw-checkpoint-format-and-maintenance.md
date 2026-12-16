<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 10 FTW Checkpoint Format and Maintenance · fetched 2026-11-19 -->

# FTW Checkpoint Format and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/convert.py](python/freetoken/checkpoint/convert.py)
- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/qwen4_exp/__init__.py](python/freetoken/models/qwen4_exp/__init__.py)
- [python/freetoken/models/qwen4_exp/weight.py](python/freetoken/models/qwen4_exp/weight.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This page provides a high-level overview of the FreeToken Weight (FTW) on-disk format and the tooling used for its creation and maintenance. FTW is a specialized checkpoint format designed for high-performance inference, particularly for large language models with Mixture-of-Experts (MoE) layers. It optimizes for fast, direct I/O operations to efficiently load model weights.

## Purpose and Scope

The FTW format addresses limitations of general-purpose checkpoint formats like HuggingFace `safetensors` by providing an `O_DIRECT`-aligned layout, enabling direct streaming of weights from storage to GPU memory. This page introduces the core concepts of the FTW format and its associated utilities. Detailed technical specifications and usage instructions are delegated to child pages.

## FTW Layout, Writer, Reader, and Conversion

The FTW format is structured to facilitate efficient loading of model weights. It consists of an index JSON file and one or more shard files containing the actual tensor data. This design allows for `O_DIRECT`-aligned reads, which are crucial for high-throughput weight loading. The `FTWWriter` and `FTWReader` classes handle the creation and consumption of this format, respectively. Conversion from HuggingFace `safetensors` to FTW is a key part of the workflow, often involving quantization-specific repacking.

For details on the FTW layout, the `FTWWriter` and `FTWReader` implementations, the conversion process from HuggingFace `safetensors`, and how the engine loads FTW checkpoints, see [FTW Layout, Writer, Reader, and Conversion](#10.1).

Sources: [python/freetoken/checkpoint/ftw.py:1-31](), [python/freetoken/checkpoint/convert.py:1-14]()

## `ftw_hotfix`: Repairing Legacy Checkpoints

Over time, model architectures and quantization schemes evolve, leading to legacy checkpoints that may not be directly compatible with the latest FreeToken engine. The `ftw_hotfix` utility is designed to address these incompatibilities by performing various repair operations on existing FTW checkpoints. These operations can include renaming tensors, dequantizing weights, injecting new components like vision towers or Per-Layer Embedding (PLE) tables, and optimizing shard layouts.

For a comprehensive guide on using the `ftw_hotfix` utility, including planning renames and dequantization, fetching tensors via HTTP byte-range, injecting vision tower and PLE tables, shard compaction, and atomic index swaps, see [ftw_hotfix: Repairing Legacy Checkpoints](#10.2).

Sources: [python/freetoken/models/qwen4_exp/weight.py:1-10](), [python/freetoken/models/qwen4_exp/__init__.py:18-19]()

## FTW Checkpoint Structure

An FTW checkpoint is a directory containing several components that together form a self-contained model.

### Diagram: FTW Checkpoint Directory Structure

```mermaid
graph TD
    A[Checkpoint Directory] --> B[freetoken_weight.json]
    A --> C[freetoken-00000.ftw]
    A --> D[freetoken-00001.ftw]
    A --> E[config.json]
    A --> F[tokenizer.json]
    A --> G[generation_config.json]
    A --> H[...]

    B -- "Index for tensors and shards" --> C
    B -- "Index for tensors and shards" --> D
    H -- "Other model-specific files" --> A
```
Sources: [python/freetoken/checkpoint/ftw.py:27-31]()

### Key Components

1.  **`freetoken_weight.json`**: This JSON file acts as the manifest for the FTW checkpoint. It contains metadata about the model, including the format version, quantization scheme, and a detailed list of all tensors. Each tensor entry specifies its name, kind (e.g., `"weight"`, `"experts_bank"`), data type, shape, and its physical offset and size within the shard files [python/freetoken/checkpoint/ftw.py:169-175](). It also lists the shard files themselves, with their global offsets and sizes [python/freetoken/checkpoint/ftw.py:134-135]().
2.  **`freetoken-XXXXX.ftw`**: These are the binary shard files that store the actual tensor data. Tensors are laid out contiguously within these files, with each tensor padded to a 4096-byte boundary to ensure `O_DIRECT` compatibility. Shards are also cut at 4096-byte aligned boundaries [python/freetoken/checkpoint/ftw.py:13-17](). The default shard limit is 8 GiB [python/freetoken/checkpoint/ftw.py:54]().
3.  **Configuration and Tokenizer Files**: The FTW conversion process copies essential configuration files (e.g., `config.json`, `tokenizer.json`, `generation_config.json`) from the original HuggingFace checkpoint into the FTW directory. This makes the FTW directory a self-contained, loadable checkpoint [python/freetoken/checkpoint/ftw.py:30-31](), [python/freetoken/checkpoint/convert.py:69-103]().

## Tensor Kinds and Expert Banks

The FTW format distinguishes between different "kinds" of tensors to optimize their loading and usage.

### Diagram: FTW Tensor Kinds

```mermaid
graph TD
    FTWTensor[FTW Tensor Entry] --> Name[Name]
    FTWTensor --> Kind[Kind]
    FTWTensor --> Dtype[Dtype]
    FTWTensor --> Shape[Shape]
    FTWTensor --> GlobalOff[Global Offset]
    FTWTensor --> Nbytes[Number of Bytes]

    Kind --> Weight["weight (dense model parameters)"]
    Kind --> ExpertsBank["experts_bank (MoE expert weights)"]
    Kind --> AlphaScales["gate_up_alpha / down_alpha (MoE global scales)"]
    Kind --> PLETable["ple_table (Per-Layer Embedding n-gram table)"]
```
Sources: [python/freetoken/checkpoint/ftw.py:171-175](), [python/freetoken/checkpoint/ftw.py:58-60](), [python/freetoken/models/qwen4_exp/weight.py:56-61]()

-   **`kind="weight"`**: This category includes all dense (non-expert) model parameters. These are typically loaded directly into the model's `state_dict` after potential fusion or tensor-parallel sharding [python/freetoken/checkpoint/convert.py:6-7]().
-   **`kind="experts_bank"`**: This is specifically for Mixture-of-Experts (MoE) expert weights. These weights are often repacked into a layout optimized for the inference kernels and stored as pinned host banks. The `FTWWriter` can stream these banks as individual layer entries (e.g., `bank_name#L00000`) to reduce memory footprint during conversion [python/freetoken/checkpoint/ftw.py:64-67](), [python/freetoken/checkpoint/convert.py:107-110]().
-   **Alpha Scales**: For certain quantization formats like NVFP4, global scales (e.g., `gate_up_alpha`, `down_alpha`) are extracted and stored as separate, contiguous tensors within the FTW. These are critical for the correct dequantization of expert weights [python/freetoken/checkpoint/ftw.py:58-60](), [python/freetoken/moe/expert_banks.py:38-40]().
-   **Per-Layer Embedding (PLE) Table**: For models like Qwen3.8-Flash-Next, a large n-gram table for Per-Layer Embedding (PLE) is stored separately. This table can be substantial (e.g., 47.7 GiB) and is loaded into a pinned `HostBank` [python/freetoken/models/qwen4_exp/weight.py:56-61]().

## Maintenance and Hotfixing

The `ftw_hotfix` utility (`scripts/ftw_hotfix.py`) is a powerful tool for adapting existing FTW checkpoints to new requirements or fixing issues in legacy formats. It can perform various transformations without requiring a full re-conversion from the original HuggingFace `safetensors`.

### Diagram: `ftw_hotfix` Capabilities

```mermaid
graph TD
    A[Legacy FTW Checkpoint] --> B{ftw_hotfix.py}
    B --> C[Tensor Renaming]
    B --> D[Dequantization]
    B --> E[Vision Tower Injection]
    B --> F[PLE Table Injection]
    B --> G[Shard Compaction]
    B --> H[Atomic Index Swaps]
    B --> I[New FTW Checkpoint]

    C -- "Adjusts tensor names for new model versions" --> I
    D -- "Converts quantized weights to higher precision" --> I
    E -- "Adds or updates vision tower weights" --> I
    F -- "Injects or updates Per-Layer Embedding tables" --> I
    G -- "Optimizes shard layout and size" --> I
    H -- "Ensures safe updates to the index file" --> I
```
Sources: [python/freetoken/models/qwen4_exp/weight.py:1-10](), [python/freetoken/models/qwen4_exp/__init__.py:18-19]()

This utility is essential for maintaining compatibility and performance as the FreeToken codebase and supported models evolve. For example, it can be used to inject a vision tower into a text-only model or update the format of a PLE table.

---

