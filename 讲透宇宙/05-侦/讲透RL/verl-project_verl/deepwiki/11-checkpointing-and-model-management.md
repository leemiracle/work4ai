<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 11 Checkpointing and Model Management · fetched 2026-11-13 -->

# Checkpointing and Model Management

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



This page documents the checkpointing infrastructure in `verl`, which manages the saving and restoration of model weights, optimizer states, learning-rate schedulers, and random number generator (RNG) states [verl/utils/checkpoint/checkpoint_manager.py:30-50](). It covers the unified `BaseCheckpointManager` interface, backend-specific implementations for FSDP and Megatron, model format conversion tools, and weight synchronization mechanisms.

As a parent page, this document provides a high-level architectural overview. For comprehensive implementation details, refer to the child pages:
- [Checkpoint Managers](#11.1) — Checkpoint manager architecture, metadata, async saving, callbacks.
- [FSDP Checkpointing](#11.2) — FSDP sharded state dict format and LoRA-only checkpoints.
- [Megatron Checkpointing](#11.3) — Megatron distributed checkpointing, TP/PP state, layout migration, PEFT.
- [Model Format Conversion](#11.4) — model_merger, output validation, LoRA merging, HF conversion.
- [Checkpoint Engine](#11.5) — Unified CheckpointEngine abstraction and delta weight sync.
- [Checkpoint Retention and Cleanup](#11.6) — Checkpoint capacity management and cleanup policies.

---

## Overview

The checkpoint system provides a consistent API across different distributed training backends like FSDP and Megatron-LM. It ensures fault tolerance during long reinforcement learning training runs by serializing model parameters, optimizer momentum, and training metadata [verl/utils/checkpoint/checkpoint_manager.py:30-50]().

**Class hierarchy:**

```mermaid
classDiagram
    class BaseCheckpointManager ["BaseCheckpointManager"] {
        +model
        +optimizer
        +lr_scheduler
        +processing_class
        +checkpoint_load_contents
        +checkpoint_save_contents
        +previous_saved_paths
        +should_save_model() bool
        +should_save_optimizer() bool
        +should_save_extra() bool
        +should_save_hf_model() bool
        +save_checkpoint()
        +load_checkpoint()
        +ensure_checkpoint_capacity()
        +register_checkpoint()
    }
    class FSDPCheckpointManager ["FSDPCheckpointManager"] {
        +trust_remote_code bool
        +save_checkpoint()
        +load_checkpoint()
    }
    class MegatronCheckpointManager ["MegatronCheckpointManager"] {
        +arch str
        +transformer_config
        +hf_config
        +use_dist_checkpointing bool
        +bridge
        +save_checkpoint()
        +load_checkpoint()
    }
    BaseCheckpointManager <|-- FSDPCheckpointManager
    BaseCheckpointManager <|-- MegatronCheckpointManager
```

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-194](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-101]()

---

## Checkpoint Managers

`BaseCheckpointManager` ([verl/utils/checkpoint/checkpoint_manager.py:29-194]()) provides the common SPMD interface for checkpoint persistence. What gets saved or loaded is configured via `checkpoint_config.load_contents` and `checkpoint_config.save_contents`, accepting combinations of `model`, `optimizer`, `extra`, and `hf_model` [verl/utils/checkpoint/checkpoint_manager.py:52-57]().

For details, see [Checkpoint Managers](#11.1).

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-194]()

---

## FSDP Checkpointing

`FSDPCheckpointManager` ([verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-101]()) handles sharded state dictionaries under PyTorch FSDP. Each rank writes its local model and optimizer shards.

When training with PEFT methods, setting `checkpoint_config.save_lora_only = True` ensures only adapter weights are persisted, drastically reducing checkpoint footprints [verl/utils/checkpoint/checkpoint_manager.py:100-107](). The `is_lora_only_state_dict` static method can determine if a given state dictionary contains only LoRA weights [verl/utils/checkpoint/checkpoint_manager.py:110-113](), [tests/checkpoint_engine/test_fsdp_lora_only_checkpoint_on_cpu.py:65-77]().

For details, see [FSDP Checkpointing](#11.2).

Sources: [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-101](), [verl/utils/checkpoint/checkpoint_manager.py:100-113](), [tests/checkpoint_engine/test_fsdp_lora_only_checkpoint_on_cpu.py:65-77]()

---

## Megatron Checkpointing

`MegatronCheckpointManager` coordinates distributed checkpointing for Megatron-LM backends, managing tensor, pipeline, and expert parallelism state via `megatron.core.dist_checkpointing`. It integrates with `Megatron-Bridge` to export HuggingFace-compatible artifacts alongside distributed shards [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-152]().

For details, see [Megatron Checkpointing](#11.3).

Sources: [verl/utils/checkpoint/megatron_checkpoint_manager.py:114-152]()

---

## Model Format Conversion

To bridge internal sharded training checkpoints and standard HuggingFace formats for evaluation or serving, `verl` provides the `verl.model_merger` package and conversion utilities. Output models are validated via validation scripts to guarantee completeness [verl/utils/checkpoint/checkpoint_manager.py:29-50]().

For details, see [Model Format Conversion](#11.4).

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-50]()

---

## Checkpoint Engine

The `CheckpointEngine` abstraction manages efficient weight synchronization between training and rollout/inference workers. It supports various backends including NCCL, HCCL, and peer-to-peer memory engines for disaggregated execution [verl/utils/checkpoint/checkpoint_manager.py:29-194]().

For details, see [Checkpoint Engine](#11.5).

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-194]()

---

## Checkpoint Retention and Cleanup

To prevent disk exhaustion during lengthy training jobs, `BaseCheckpointManager` implements capacity bounds via `ensure_checkpoint_capacity` and checkpoint registration [verl/utils/checkpoint/checkpoint_manager.py:166-194](). These methods prune older step directories according to `max_ckpt_to_keep`. The `.gitignore` file also specifies common checkpoint file patterns to exclude from version control [tests/utils/ckpt/test_checkpoint_cleanup_on_cpu.py:64-77](), [.gitignore:1-6]().

For details, see [Checkpoint Retention and Cleanup](#11.6).

Sources: [verl/utils/checkpoint/checkpoint_manager.py:166-194](), [tests/utils/ckpt/test_checkpoint_cleanup_on_cpu.py:64-77](), [.gitignore:1-6]()

---

## System Architecture Diagrams

The following diagrams map conceptual checkpoint and conversion tasks to underlying codebase entities and execution flows.

**Checkpoint Management Entity Map**
```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CS["Checkpoint Saving"]
        CL["Checkpoint Loading"]
        WS["Weight Synchronization"]
        CR["Capacity Retention"]
        MC["Model Conversion"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MCM["MegatronCheckpointManager"]
        FCM["FSDPCheckpointManager"]
        BCM["BaseCheckpointManager"]
        MM["ModelMergerConfig"]
        OV["validate_hf_model_output"]
        
        MCM -- "inherits" --> BCM
        FCM -- "inherits" --> BCM
        
        CS --> BCM
        CL --> BCM
        CR --> BCM
    end

    subgraph StorageWire ["Storage / Wire"]
        DC["dist_ckpt"]
        HF["huggingface"]
        PT["sharded_rank_pt"]
        LORA_META["lora_train_meta"]
    end

    MCM -- "writes" --> DC
    FCM -- "writes" --> PT
    FCM -- "writes" --> LORA_META
```

Sources: [verl/utils/checkpoint/checkpoint_manager.py:29-194](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:59-101]()

**Training-Checkpoint Sequence**
```mermaid
sequenceDiagram
    participant TRAINER as "RayPPOTrainer"
    participant ENGINE as "FSDPEngine/MegatronEngine"
    participant MCM as "Megatron/FSDP Manager"
    participant BCM as "BaseCheckpointManager"
    
    TRAINER->>ENGINE: "initialize()"
    ENGINE->>MCM: "load_checkpoint()"
    MCM-->>TRAINER: "Weights Loaded"
    
    loop Training Iteration
        Note over TRAINER: iteration++
        opt "Checkpoint Interval"
            TRAINER->>ENGINE: "save_checkpoint(step)"
            ENGINE->>BCM: "ensure_checkpoint_capacity(max_to_keep)"
            BCM->>BCM: "remove_previous_save_local_path()"
            ENGINE->>MCM: "save_checkpoint(local_path)"
            MCM->>MCM: "save_dist_checkpointing()"
            ENGINE->>BCM: "register_checkpoint(new_path)"
        end
    end
```

Sources: [verl/utils/checkpoint/checkpoint_manager.py:166-194](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:138-210]()

---

