<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 4 Data Systems · fetched 2026-11-19 -->

# Data Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/datasets/test_glm53_vl_collator.py](tests/datasets/test_glm53_vl_collator.py)
- [tests/datasets/test_glm53_vl_tokenize_fn.py](tests/datasets/test_glm53_vl_tokenize_fn.py)
- [tests/datasets/test_jsonl_dataset.py](tests/datasets/test_jsonl_dataset.py)
- [xtuner/v1/data_proto/sequence_context.py](xtuner/v1/data_proto/sequence_context.py)
- [xtuner/v1/datasets/__init__.py](xtuner/v1/datasets/__init__.py)
- [xtuner/v1/datasets/collator.py](xtuner/v1/datasets/collator.py)
- [xtuner/v1/datasets/config.py](xtuner/v1/datasets/config.py)
- [xtuner/v1/datasets/data_item.py](xtuner/v1/datasets/data_item.py)
- [xtuner/v1/datasets/ftdp.py](xtuner/v1/datasets/ftdp.py)
- [xtuner/v1/datasets/jsonl.py](xtuner/v1/datasets/jsonl.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)
- [xtuner/v1/datasets/utils.py](xtuner/v1/datasets/utils.py)
- [xtuner/v1/utils/dist_utils.py](xtuner/v1/utils/dist_utils.py)

</details>



XTuner's data system transforms raw data sources into optimized training batches through a multi-stage pipeline. The system handles both text-only and multimodal datasets, incorporating optimizations for distributed training via memory-mapped shared files (`SharedMemory`), parallel tokenization, and high GPU utilization through sophisticated packing strategies.

For a detailed breakdown of dataset loading, tokenization pipelines, and cache meta files, see [Dataset Loading and Tokenization](#4.1). For details on packing algorithms, custom samplers, and collation protocols, see [Packing, Sampling, and Collation](#4.2).

## Data Pipeline Architecture

The data pipeline consists of progressive stages that take raw JSONL entries or multimodal records, serialize and cache tokenizations, pack variable-length instances into fixed-length blocks, sample across datasets, and collate them into the unified `SequenceContext` protocol.

**Data Pipeline Flow and Code Mapping**

```mermaid
flowchart LR
    subgraph Loading["Loading Stage"]
        direction TB
        JsonlDataset["xtuner/v1/datasets/jsonl.py:JsonlDataset"]
        VLMJsonlDataset["xtuner/v1/datasets/vlm_jsonl.py:VLMJsonlDataset"]
    end
    
    subgraph Tokenization["Tokenization Stage"]
        direction TB
        CachableTokenizeFunction["xtuner/v1/datasets/utils.py:CachableTokenizeFunction"]
        FTDPTokenizeFunction["xtuner/v1/datasets/ftdp.py:FtdpTokenizeFunction"]
    end
    
    subgraph Packing["Packing Stage"]
        direction TB
        HardPackDataset["xtuner/v1/datasets/packing.py:HardPackDataset"]
        ExpandSoftPackDataset["xtuner/v1/datasets/packing.py:ExpandSoftPackDataset"]
        MLLMPretrainHybridPackDataset["xtuner/v1/datasets/packing.py:MLLMPretrainHybridPackDataset"]
    end
    
    subgraph Collation["Collation & Protocol"]
        direction TB
        Collator["xtuner/v1/datasets/collator.py:sft_llm_collator"]
        SequenceContext["xtuner/v1/data_proto/sequence_context.py:SequenceContext"]
    end
    
    JsonlDataset --> CachableTokenizeFunction
    VLMJsonlDataset --> CachableTokenizeFunction
    CachableTokenizeFunction --> HardPackDataset
    CachableTokenizeFunction --> ExpandSoftPackDataset
    CachableTokenizeFunction --> MLLMPretrainHybridPackDataset
    HardPackDataset --> Collator
    ExpandSoftPackDataset --> Collator
    MLLMPretrainHybridPackDataset --> Collator
    Collator --> SequenceContext
```

Sources: [xtuner/v1/datasets/jsonl.py:59-81](), [xtuner/v1/datasets/packing.py:37-220](), [xtuner/v1/datasets/collator.py:108-132](), [xtuner/v1/datasets/utils.py:136-161]()

## Key Concepts

### SequenceContext Protocol

`SequenceContext` acts as the unified data protocol carrying sequence tensors, cumulative lengths, position IDs, and multimodal attributes (`pixel_values`, `image_grid_thw`, `mm_token_type_ids`) for model forward passes. To avoid extra overhead and avoid triggering `dataclasses.replace` hooks in PyTorch distributed components, `SequenceContext` is implemented as a standard Python class rather than a `@dataclass` [xtuner/v1/data_proto/sequence_context.py:12-16]().

For deeper information on how collators construct `SequenceContext` and manage cumulative sequence lengths, see [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/data_proto/sequence_context.py:16-59]()

### Caching System

The caching system avoids redundant tokenization overhead by storing preprocessed sample lengths, labels, and attention FLOP metrics in memory-mapped `.npy` files governed by `.xpuyu-cache-meta.json` [xtuner/v1/datasets/jsonl.py:42-62](). Cache keys incorporate both file hashes (`calculate_xxhash`) and tokenizer hashes (`tokenizer_xxhash`) to guarantee freshness when configurations change [xtuner/v1/datasets/config.py:113-114]().

For detailed mechanics on cache meta files, distributed index generation, and `CachableTokenizeFunction`, see [Dataset Loading and Tokenization](#4.1).

Sources: [xtuner/v1/datasets/jsonl.py:42-78](), [xtuner/v1/datasets/utils.py:136-197]()

### Packing Strategies

Packing groups multiple individual samples into fixed-length sequence blocks to minimize compute waste from padding. XTuner supports multiple packing algorithms including `HardPackDataset` for prefix-boundary pretraining, `ExpandSoftPackDataset` for SFT sequence combinations, and `MLLMPretrainHybridPackDataset` for multimodal pretraining workloads [xtuner/v1/datasets/config.py:30-31]().

For comprehensive details on packing strategies, sampling samplers (`LengthGroupedSampler`, `ParallelSampler`), and proxy attention FLOPs balancing, see [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/datasets/config.py:30-34](), [xtuner/v1/datasets/packing.py:30-220]()

## Distributed Loading and Processing

To scale across multi-node clusters without redundant disk reads, dataset initialization leverages `SharedMemory` where local rank 0 streams raw file chunks into shared memory segments while remaining ranks open them via mmap [xtuner/v1/datasets/jsonl.py:166-183](). Parallel tokenization workers utilize CPU affinity settings to isolate tokenization overhead [xtuner/v1/datasets/jsonl.py:154-164]().

**Distributed Loading and Tokenization Architecture**

```mermaid
flowchart LR
    subgraph NodeMaster["Local Rank 0 Node"]
        direction TB
        SharedMemoryCreate["xtuner/v1/utils/shm.py:SharedMemory.create"]
        StreamOpen["xtuner/v1/datasets/jsonl.py:_streaming_parallel_open_inplace"]
    end
    
    subgraph WorkerWorkers["Tokenization Workers"]
        direction TB
        TokenizeWorker["xtuner/v1/datasets/jsonl.py:tokenize_worker"]
        Affinity["os.sched_setaffinity"]
    end
    
    SharedMemoryCreate --> StreamOpen
    StreamOpen --> TokenizeWorker
    TokenizeWorker --> Affinity
```

Sources: [xtuner/v1/datasets/jsonl.py:132-183]()

## Multimodal Data Support

Multimodal datasets (`VLMJsonlDataset`) and specialized tokenization functions (`Qwen3VLTokenizeFunction`, `InternS1VLTokenizeFunction`, `Glm53VLTokenizeFunction`) parse rich inputs containing images and videos [xtuner/v1/datasets/__init__.py:13-20](). These structures flow through multimodal collators (`qwen3_vl_sft_collator`, `glm53_vl_sft_collator`) to populate vision tensors alongside text input IDs [xtuner/v1/datasets/collator.py:24-27]().

For details on vision encoders, grid configurations (`image_grid_thw`), and multimodal SequenceContext fields, see [Dataset Loading and Tokenization](#4.1) and [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/datasets/__init__.py:13-34](), [xtuner/v1/datasets/collator.py:24-28]()

---

## Child Pages

- [Dataset Loading and Tokenization](#4.1) — Detailed coverage of `JsonlDataset`, `VLMJsonlDataset`, shared-memory distributed loading, parallel tokenization, chat templates, and cache meta files.
- [Packing, Sampling, and Collation](#4.2) — In-depth guide on packing datasets, parallel/length-grouped samplers, collators producing `SequenceContext`, CSR representation, and attention FLOP balancing.

---

