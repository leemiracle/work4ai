<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [tests/datasets/test_glm53_vl_collator.py](tests/datasets/test_glm53_vl_collator.py)
- [tests/datasets/test_glm53_vl_tokenize_fn.py](tests/datasets/test_glm53_vl_tokenize_fn.py)
- [tests/datasets/test_jsonl_dataset.py](tests/datasets/test_jsonl_dataset.py)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/rl/test_rl_colocate_trainer.py](tests/rl/test_rl_colocate_trainer.py)
- [tests/rl/test_rl_disaggregated_trainer.py](tests/rl/test_rl_disaggregated_trainer.py)
- [tests/rl/test_rl_trainer_checkpoint.py](tests/rl/test_rl_trainer_checkpoint.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/data_proto/sequence_context.py](xtuner/v1/data_proto/sequence_context.py)
- [xtuner/v1/datasets/__init__.py](xtuner/v1/datasets/__init__.py)
- [xtuner/v1/datasets/collator.py](xtuner/v1/datasets/collator.py)
- [xtuner/v1/datasets/config.py](xtuner/v1/datasets/config.py)
- [xtuner/v1/datasets/data_item.py](xtuner/v1/datasets/data_item.py)
- [xtuner/v1/datasets/ftdp.py](xtuner/v1/datasets/ftdp.py)
- [xtuner/v1/datasets/jsonl.py](xtuner/v1/datasets/jsonl.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)
- [xtuner/v1/datasets/utils.py](xtuner/v1/datasets/utils.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/module/__init__.py](xtuner/v1/module/__init__.py)
- [xtuner/v1/module/attention/__init__.py](xtuner/v1/module/attention/__init__.py)
- [xtuner/v1/module/attention/mha.py](xtuner/v1/module/attention/mha.py)
- [xtuner/v1/module/attention/mla.py](xtuner/v1/module/attention/mla.py)
- [xtuner/v1/module/decoder_layer/dense_decoder_layer.py](xtuner/v1/module/decoder_layer/dense_decoder_layer.py)
- [xtuner/v1/module/decoder_layer/moe_decoder_layer.py](xtuner/v1/module/decoder_layer/moe_decoder_layer.py)
- [xtuner/v1/module/grouped_linear/__init__.py](xtuner/v1/module/grouped_linear/__init__.py)
- [xtuner/v1/module/grouped_linear/moe_group_linear.py](xtuner/v1/module/grouped_linear/moe_group_linear.py)
- [xtuner/v1/rl/rollout/controller.py](xtuner/v1/rl/rollout/controller.py)
- [xtuner/v1/rl/rollout/lmdeploy.py](xtuner/v1/rl/rollout/lmdeploy.py)
- [xtuner/v1/rl/rollout/sglang.py](xtuner/v1/rl/rollout/sglang.py)
- [xtuner/v1/rl/rollout/utils.py](xtuner/v1/rl/rollout/utils.py)
- [xtuner/v1/rl/rollout/vllm.py](xtuner/v1/rl/rollout/vllm.py)
- [xtuner/v1/rl/rollout/worker.py](xtuner/v1/rl/rollout/worker.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/rl_trainer.py](xtuner/v1/train/rl_trainer.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)
- [xtuner/v1/utils/dist_utils.py](xtuner/v1/utils/dist_utils.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the XTuner V1 repository, providing precise code pointers for technical navigation.

## Core Training Entities

### TrainEngine
The `TrainEngine` is the execution core that encapsulates the model, optimizer, and learning rate scheduler [xtuner/v1/engine/train_engine.py:142-146](). It manages low-level training mechanics including gradient accumulation, mixed-precision scaling, and distributed communication via PyTorch Fully Sharded Data Parallel (FSDP).
*   **Key Function:** `train_step(data_batches)` orchestrates the micro-batch iteration loop, forward/backward passes, and gradient synchronization [xtuner/v1/engine/train_engine.py:199-254]().
*   **Initialization:** Constructed using `XTunerBaseModelConfig`, `OptimConfig`, and `FSDPConfig` [xtuner/v1/engine/train_engine.py:147-156]().

Sources: [xtuner/v1/engine/train_engine.py:142-254]()

### Trainer
The high-level orchestrator managing the global training lifecycle across epochs and steps. It handles dataset setup, checkpoint serialization (via Distributed Checkpoint - DCP), evaluation hooks, and experiment history persistence.
*   **Metadata Management:** Uses `XTunerMeta` and `ExpInfo` to track experiment states, checkpoint lists, and token consumption metrics [xtuner/v1/train/trainer.py:121-186]().
*   **Execution Loop:** Implements `fit()` to drive the main training epochs and validation cycles [xtuner/v1/train/trainer.py:734-850]().

Sources: [xtuner/v1/train/trainer.py:121-186](), [xtuner/v1/train/trainer.py:734-850]()

### SequenceContext
A unified data protocol container that passes tokenized text, attention parameters, position IDs, and multimodal tensors (e.g., visual embeddings, grid shapes) through model layers. It is designed to minimize auxiliary PyTorch overhead and seamlessly support Flash Attention and Sequence Parallelism.
*   **Attributes:** Holds `input_ids`, `cu_seq_lens_q`, `cu_seq_lens_k`, `max_length_q`, `max_length_k`, and modality-specific fields like `pixel_values` [xtuner/v1/data_proto/sequence_context.py:16-55]().
*   **Sequence Parallelism Metadata:** Stores private attributes (`_shard_start`, `_shard_size`) for sequence parallel shard reconstruction [xtuner/v1/data_proto/sequence_context.py:60-65]().

Sources: [xtuner/v1/data_proto/sequence_context.py:16-65]()

### ModelItem
The standard unit of data output by the dataset collator and consumed directly by the `TrainEngine` during a training step [xtuner/v1/engine/train_engine.py:38-38]().

Sources: [xtuner/v1/engine/train_engine.py:38-38]()

## Architectural Concepts

### Dropless Training
A training strategy for Mixture-of-Experts (MoE) architectures where no tokens are dropped or discarded during the token-to-expert routing phase. XTuner V1 ensures full token processing to preserve training stability and accuracy at scale.
*   **Configuration:** Governed by `MoEConfig` and implemented inside `MoE` and `MoEBlock` components [xtuner/v1/model/moe/moe.py:75-80](), [xtuner/v1/model/moe/moe.py:157-192]().
*   **Dispatchers:** Relies on high-performance dispatchers like `deepep`, `all2all`, and `agrs` for efficient cross-device token routing [xtuner/v1/model/moe/moe.py:168-168]().

Sources: [xtuner/v1/model/moe/moe.py:75-80](), [xtuner/v1/model/moe/moe.py:157-192]()

### Module Dispatch System
A dynamic patching and compilation mechanism that replaces standard HuggingFace or PyTorch module forward paths with optimized XTuner implementations utilizing specialized Triton kernels, Flash Attention, or fused operations.
*   **Compilation Configuration:** Models declare compile option dictionaries such as `DENSE_COMPILE_CFG` or `MOE_NON_EP_COMPILE_CFG` to enforce graph optimizations via `torch.compile` [xtuner/v1/model/dense/dense.py:50-53](), [xtuner/v1/model/moe/moe.py:100-114]().

Sources: [xtuner/v1/model/dense/dense.py:50-53](), [xtuner/v1/model/moe/moe.py:100-114]()

### Sequence Parallelism (Ulysses)
A parallelism strategy that shards intermediate activation tensors along the sequence length dimension across a designated process group (`sequence_parallel_mesh`). It integrates directly with `SequenceContext` and attention layers to scale context lengths beyond single-device memory limits [xtuner/v1/data_proto/sequence_context.py:36-36]().

Sources: [xtuner/v1/data_proto/sequence_context.py:36-36]()

## Reinforcement Learning (RL) Jargon

### RolloutWorker
A Ray-based actor managing an underlying inference backend instance (such as LMDeploy, vLLM, or SGLang) to generate policy rollout samples during RL training loops.
*   **Backend Resolution:** Instantiated dynamically via `get_rollout_worker_base_cls` [xtuner/v1/rl/rollout/worker.py:68-86]().
*   **Configuration:** Controlled via `RolloutConfig`, defining tensor parallelism, batch sizes, and weight sync parameters [xtuner/v1/rl/rollout/worker.py:88-152]().

Sources: [xtuner/v1/rl/rollout/worker.py:68-152]()

### RolloutState
The primary data protocol structure representing an individual rollout trajectory state from prompt generation through execution, scoring, and buffer ingestion [xtuner/v1/data_proto/rl_data.py:22-25]().

Sources: [xtuner/v1/data_proto/rl_data.py:22-25]()

### RolloutControllerProxy
A Ray actor proxy interface coordinating weight updates, synchronization signals, and request routing between the training workers and rollout workers.

Sources: [xtuner/v1/rl/rollout/worker.py:44-44]()

## Code Entity Relationships

### Training Step Execution Flow
The following diagram bridges natural training concepts to their concrete code entities within the execution pipeline.

Title: "Training Step Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Training Loop"]
        B["Optimization Step"]
        C["Batch Processing"]
    end

    subgraph "Code Entity Space"
        Trainer["Trainer.fit()"]
        Engine["TrainEngine.train_step()"]
        Model["BaseModel.forward()"]
        SeqCtx["SequenceContext"]
        
        Trainer -->|"calls"| Engine
        Engine -->|"executes micro-batches"| Model
        Model -->|"consumes"| SeqCtx
    end

    A --- Trainer
    B --- Engine
    C --- SeqCtx
```
Sources: [xtuner/v1/train/trainer.py:734-850](), [xtuner/v1/engine/train_engine.py:199-254](), [xtuner/v1/model/base.py:133-185]()

### RL System Architecture
This diagram maps abstract reinforcement learning roles to the Ray actor hierarchy in XTuner.

Title: "RL Component Mapping"
```mermaid
graph LR
    subgraph "RL Concept"
        Policy["Policy Model"]
        Env["Environment Rollout"]
        Reward["Reward Judger"]
    end

    subgraph "XTuner Ray Implementation"
        Worker["TrainingController"]
        Rollout["RolloutWorker"]
        Session["SessionServerActor"]
        RLT["RLTrainer"]

        RLT -->|"orchestrates"| Worker
        RLT -->|"dispatches"| Rollout
        Rollout -->|"proxies via"| Session
    end

    Policy --- Worker
    Env --- Rollout
    Reward --- Session
```
Sources: [xtuner/v1/train/rl_trainer.py:48-49](), [xtuner/v1/rl/rollout/worker.py:47-47](), [xtuner/v1/rl/rollout/worker.py:68-86]()

## Data Processing Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SharedMemory** | Utilized for zero-copy inter-process data sharing and parallel dataset loading across local ranks. | `SharedMemory` [xtuner/v1/datasets/jsonl.py:166-183]() |
| **CachableTokenizeFunction** | Callable wrapper implementing disk-cached tokenization blocks to accelerate dataset preparation. | `CachableTokenizeFunction` [xtuner/v1/datasets/utils.py]() |
| **InternalMetricsRecorder** | Telemetry recorder tracking run health, memory footprints, and gradient norms. | `InternalMetricsRecorder` [xtuner/v1/train/trainer.py:78-79]() |
| **XTunerMeta** | Persistent metadata container recording experiment history, directories, and checkpoints. | `XTunerMeta` [xtuner/v1/train/trainer.py:156-186]() |

Sources: [xtuner/v1/datasets/jsonl.py:166-183](), [xtuner/v1/train/trainer.py:78-79](), [xtuner/v1/train/trainer.py:156-186]()