<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 12 Memory Management · fetched 2026-11-19 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/checkpoint_engine/test_fsdp_lora_only_checkpoint_on_cpu.py](tests/checkpoint_engine/test_fsdp_lora_only_checkpoint_on_cpu.py)
- [tests/utils/ckpt/test_checkpoint_cleanup_on_cpu.py](tests/utils/ckpt/test_checkpoint_cleanup_on_cpu.py)
- [verl/models/mcore/__init__.py](verl/models/mcore/__init__.py)
- [verl/models/mcore/patch.py](verl/models/mcore/patch.py)
- [verl/models/mcore/registry.py](verl/models/mcore/registry.py)
- [verl/utils/checkpoint/checkpoint_manager.py](verl/utils/checkpoint/checkpoint_manager.py)
- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/checkpoint/megatron_checkpoint_manager.py](verl/utils/checkpoint/megatron_checkpoint_manager.py)
- [verl/utils/megatron_utils.py](verl/utils/megatron_utils.py)
- [verl/utils/model.py](verl/utils/model.py)

</details>



This page documents the memory management strategies in `verl` for large model training and inference. It covers CPU offloading of parameters and optimizer states, hybrid execution sleep/wake cycles for KV cache and model weights, and backend-specific memory optimizations for FSDP and Megatron.

For information on the weight synchronization protocol between training and inference engines (NCCL/IPC transfers), see [Weight Synchronization](#7.6). For performance tuning via dynamic batching and sequence balancing, see [Performance Optimization](#13).

---

## Overview

Training large language models with RL requires managing several distinct memory pools on each GPU simultaneously:

- **Model parameters** — active during both forward and backward passes.
- **Optimizer states** — momentum and variance buffers, often consuming 2–4× the parameter memory footprint.
- **Gradients** — accumulated during backward passes.
- **KV cache / activations** — utilized by inference engines (such as vLLM or SGLang) and gradient checkpointing.

`verl` provides core mechanisms to control this resource budget across training and inference backends:

1. **CPU Offloading** — moving parameters or optimizer states to host RAM via `FSDPCheckpointManager` [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-145]() and `MegatronCheckpointManager` [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-180]().
2. **Hybrid Engine Management** — dynamic state synchronization and storage management using `BaseCheckpointManager` [verl/utils/checkpoint/checkpoint_manager.py:29-176]().
3. **Backend-Specific Sharding** — distributing memory overhead using FSDP sharding or Megatron tensor, pipeline, and data parallelism.
4. **LoRA-Only Checkpointing** — saving and loading adapter-only state dicts to minimize checkpoint storage and VRAM overhead [verl/utils/checkpoint/checkpoint_manager.py:101-113]().

Title: "Memory Architecture and Component Mapping"
```mermaid
graph TD
    subgraph "GPU_Memory"
        BCM["BaseCheckpointManager\n(verl.utils.checkpoint.checkpoint_manager)"]
        FCM["FSDPCheckpointManager\n(verl.utils.checkpoint.fsdp_checkpoint_manager)"]
        MCM["MegatronCheckpointManager\n(verl.utils.checkpoint.megatron_checkpoint_manager)"]
    end

    BCM --> FCM
    BCM --> MCM
    FCM --> |"sharded states"| CPU["CPU RAM"]
    MCM --> |"dist checkpointing"| CPU

    subgraph "Optimizations"
        LoRA["LoRA Adapter State\n(BaseCheckpointManager.is_lora_only_state_dict)"]
    end
    FCM -.-> LoRA
```
Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-176](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-145](), [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-180]()

---

## Parameter and Optimizer Offloading

For details, see [Parameter and Optimizer Offloading](#12.1).

`verl` supports offloading model parameters, gradients, and optimizer states to host CPU memory to reduce peak GPU VRAM consumption. This enables training models that would otherwise exceed single-device or cluster VRAM limits.

Manager classes such as `FSDPCheckpointManager` [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-145]() and `MegatronCheckpointManager` [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-180]() handle sharded parameter states and optimizer buffers, enabling seamless transitions between GPU computation and CPU storage during checkpointing and state synchronization.

Title: "Parameter Offload Dataflow"
```mermaid
graph TD
    A["Model Parameters"] --> B{"Offload Configuration"}
    C["Optimizer States"] --> B
    B -- "Parameter Offload" --> D["CPU RAM Host Buffer"]
    B -- "Optimizer Offload" --> D
    D -- "State Synchronization" --> E["GPU VRAM"]

    subgraph "Managers"
        F["FSDPCheckpointManager\n(verl.utils.checkpoint.fsdp_checkpoint_manager)"]
        G["MegatronCheckpointManager\n(verl.utils.checkpoint.megatron_checkpoint_manager)"]
    end

    B -.-> F
    B -.-> G
```
Sources: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-145](), [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-180]()

---

## Hybrid Mode Memory Management

For details, see [Hybrid Mode Memory Management](#12.2).

In `HYBRID` or `COLOCATED` execution modes, rollout generation (inference) and policy training share the same physical GPUs. To prevent Out-Of-Memory (OOM) errors, `verl` coordinates execution phases so that inference engines release KV cache and model memory before backpropagation begins.

Checkpoint and model utilities coordinate weight transfers between devices, leveraging base classes like `BaseCheckpointManager` [verl/utils/checkpoint/checkpoint_manager.py:29-176]() to manage state persistence and memory reclamation cleanly across execution boundaries.

---

## Backend Specific Memory Features

For details, see [FSDP Memory Features](#12.3).

Training backends provide specialized memory optimizations to maximize throughput and capacity:

- **FSDP / FSDP2** — Sharded parameter states, activation checkpointing, mixed precision policies, and LoRA-only state dict filtering [verl/utils/checkpoint/checkpoint_manager.py:101-113]().
- **Megatron-LM** — Virtual pipeline parallelism, distributed optimizer layouts, and layer-wise DDP wrapping via utilities such as `wrap_model_chunks_with_layerwise_aware_ddp` [verl/utils/megatron_utils.py:72-142]().
- **Model Registration & Patches** — Custom forward functions and fallback shims like `neutralize_broken_flash_attn_cute` to maintain stability in advanced model architectures [verl/models/mcore/patch.py:106-154]().

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-176](), [verl/utils/megatron_utils.py:72-142](), [verl/models/mcore/patch.py:106-154]()

---

