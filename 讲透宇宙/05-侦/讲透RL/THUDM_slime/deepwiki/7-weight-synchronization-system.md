<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 7 Weight Synchronization System · fetched 2026-11-13 -->

# Weight Synchronization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/hf_checkpoint_saver.py](slime/backends/megatron_utils/hf_checkpoint_saver.py)
- [slime/backends/megatron_utils/update_weight/common.py](slime/backends/megatron_utils/update_weight/common.py)
- [slime/backends/megatron_utils/update_weight/expert_routing.py](slime/backends/megatron_utils/update_weight/expert_routing.py)
- [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py](slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py](slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py](slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)
- [tests/test_empty_colocated_weight_bucket.py](tests/test_empty_colocated_weight_bucket.py)
- [tests/test_expert_routing.py](tests/test_expert_routing.py)
- [tests/utils/test_hf_checkpoint_saver.py](tests/utils/test_hf_checkpoint_saver.py)

</details>



This page serves as a high-level overview of the weight synchronization system that transfers updated model parameters from the Megatron training backend to SGLang rollout engines. This ensures that inference engines always use the most recent policy weights for data generation. For training-specific operations, see [Training System (Megatron Backend)](#5). For rollout engine management, see [Rollout System](#6).

As a parent page, this section introduces core concepts and links to detailed child pages for each sub-mechanism.

## Overview and Purpose

The weight synchronization system coordinates three primary phases across training and inference nodes:
1. **Weight Extraction**: Retrieving trained parameters from Megatron's distributed model using parameter iterators and utility functions like `HfWeightIteratorDirect` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27]() and `named_params_and_buffers` [slime/backends/megatron_utils/update_weight/common.py:136-159]().
2. **Format Conversion**: Transforming Megatron tensor-parallel weights into HuggingFace format using specialized iterators and direct conversion routines via `convert_to_hf` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]().
3. **Weight Distribution**: Broadcasting or transferring converted weights to all SGLang rollout engines using Ray IPC, NCCL, disk transport, or delta-sync variants [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]().

For details on the overall architecture, versioning, and update intervals, see [Weight Update Architecture](#7.1).

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27](), [slime/backends/megatron_utils/update_weight/common.py:136-159](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]()

## System Architecture

The following diagram illustrates the relationship between training actors, weight management utilities, and the rollout backend.

Title: "Weight Synchronization Component Flow"
```mermaid
graph TB
    subgraph "TrainingBackendMegatron"
        TRAIN["MegatronTrainRayActor"]
        UPDATER_T["UpdateWeightFromTensor"]
        UPDATER_D["UpdateWeightFromDistributed"]
        UPDATER_DELTA["UpdateWeightFromDiskDelta"]
    end
    
    subgraph "WeightManagementLogic"
        ITER["HfWeightIteratorDirect"]
        ASYNC_GATHER["all_gather_params_async"]
    end
    
    subgraph "RolloutBackendSGLang"
        ENGINES["SGLangEngine actors"]
        PAUSE["pause_generation"]
        FLUSH["flush_cache"]
    end
    
    subgraph "CommunicationLayer"
        RAY["Ray Object Store"]
        NCCL["NCCL Process Group"]
        DISK["File System"]
    end
    
    TRAIN --> UPDATER_T
    TRAIN --> UPDATER_D
    TRAIN --> UPDATER_DELTA
    
    UPDATER_T --> ITER
    UPDATER_D --> ITER
    UPDATER_DELTA --> ITER
    ITER --> ASYNC_GATHER
    
    UPDATER_T --> RAY
    UPDATER_D --> NCCL
    UPDATER_DELTA --> DISK
    
    RAY --> ENGINES
    NCCL --> ENGINES
    DISK --> ENGINES
    
    ENGINES --- PAUSE
    ENGINES --- FLUSH
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-34]()

## Code Entity and Class Mapping

To bridge natural language concepts to concrete code entities, the following diagrams map functional subsystem requirements directly to class implementations and methods in the codebase.

Title: "Code Entity Space Mapping for Weight Sync Subsystems"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS_EXTRACT["Weight Extraction"]
        NS_CONVERT["Format Conversion"]
        NS_DIST["Weight Distribution"]
    end

    subgraph "CodeEntitySpace"
        CE_NAMED_PARAMS["named_params_and_buffers"]
        CE_ITER["HfWeightIteratorDirect"]
        CE_CONVERT_HF["convert_to_hf"]
        CE_TENSOR["UpdateWeightFromTensor"]
        CE_DIST["UpdateWeightFromDistributed"]
        CE_DISK_DELTA["UpdateWeightFromDiskDelta"]
    end

    NS_EXTRACT --> CE_NAMED_PARAMS
    NS_CONVERT --> CE_ITER
    NS_CONVERT --> CE_CONVERT_HF
    NS_DIST --> CE_TENSOR
    NS_DIST --> CE_DIST
    NS_DIST --> CE_DISK_DELTA
```

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27](), [slime/backends/megatron_utils/update_weight/common.py:136-159](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

Title: "Code Entity Space Mapping for SGLang and Saving API"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS_SGLANG_API["SGLang Weight API"]
        NS_CHECKPOINT["Checkpoint Saving"]
    end

    subgraph "CodeEntitySpace"
        CE_CONNECT_DIST["connect_rollout_engines_from_distributed"]
        CE_DISCONNECT_DIST["disconnect_rollout_engines_from_distributed"]
        CE_WRITER["_SafetensorShardWriter"]
    end

    NS_SGLANG_API --> CE_CONNECT_DIST
    NS_SGLANG_API --> CE_DISCONNECT_DIST
    NS_CHECKPOINT --> CE_WRITER
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:147-152](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:86-89](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:125-135]()

## Update Modes

Slime supports multiple update mechanisms depending on configuration flags (`update_weight_mode`, `update_weight_transport`, and `colocate`) as handled by the weight synchronization infrastructure:

| Mode | Update Class | Communication | Description |
| :--- | :--- | :--- | :--- |
| **Colocated Mode** | `UpdateWeightFromTensor` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]() | Ray object store | Training and rollout share GPUs; weights are transferred via CPU memory and Ray IPC. This mode is selected when `args.colocate` is true. For details, see [Colocated Mode Updates (UpdateWeightFromTensor)](#7.2). |
| **Distributed Mode** | `UpdateWeightFromDistributed` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]() | NCCL | Separate GPU pools; broadcasts converted HF chunks via device process groups. This is the default mode when not colocated. For details, see [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3). |
| **Delta Mode** | `UpdateWeightFromDiskDelta` [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]() | File System / REST | Only weight deltas are synchronized via disk, and engines apply these deltas. This mode requires `update_weight_mode` to be "delta" and `update_weight_transport` to be "disk". For details, see [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3). |
| **SGLang API** | HTTP Endpoints / Rollout Engine APIs | REST / JSON | Dynamic memory control and weight ingestion via HTTP. SGLang engines expose endpoints for health checks and weight updates. For details, see [SGLang Weight Management API](#7.4). |

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

## Megatron-to-HuggingFace Conversion

To make trained weights compatible with SGLang, Megatron's distributed representations must be converted into standard HuggingFace formats:
* **TP All-Gather**: Tensor parallel partitions are reassembled using asynchronous gathering primitives like `all_gather_param` and `all_gather_params_async` [slime/backends/megatron_utils/update_weight/common.py:33-38](), [slime/backends/megatron_utils/update_weight/common.py:71-79]().
* **Buffer Management**: Parameters are chunked into buckets based on buffer size configurations via `pack_param_info_buckets` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-148]() to prevent out-of-memory errors during transfer.
* **Checkpoint Saving**: `convert_to_hf` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]() provides safetensors writing for delta-sync and checkpoint persistence.

For a full explanation of the conversion pipeline, see [Megatron-to-HuggingFace Conversion](#7.5).

Sources: [slime/backends/megatron_utils/update_weight/common.py:33-38](), [slime/backends/megatron_utils/update_weight/common.py:71-79](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-148](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]()

## Sub-pages

- [Weight Update Architecture](#7.1) — Overview of weight update flow, versioning system, update intervals, and queue-style update patterns
- [Colocated Mode Updates (UpdateWeightFromTensor)](#7.2) — Explain tensor-based weight updates via Ray object store for colocated training and rollout
- [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3) — Document NCCL-based weight updates for distributed training and rollout with separate GPU pools, plus disk and delta-sync variants
- [SGLang Weight Management API](#7.4) — Cover SGLang HTTP endpoints for weight updates, post-processing, quantization, and memory occupation control
- [Megatron-to-HuggingFace Conversion](#7.5) — Explain the conversion pipeline, model bridges, parameter mapping, and bidirectional conversion across model families

---

