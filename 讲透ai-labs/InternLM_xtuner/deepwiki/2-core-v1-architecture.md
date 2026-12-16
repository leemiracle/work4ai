<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 2 Core V1 Architecture · fetched 2026-11-19 -->

# Core V1 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/engine/__init__.py](xtuner/v1/engine/__init__.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)

</details>



The XTuner V1 architecture is a high-performance training framework designed for large-scale language model fine-tuning. It features a clean separation between high-level orchestration, execution mechanics, and model abstractions, specifically optimized for distributed training using PyTorch FSDP, Mixture-of-Experts (MoE) architectures, and advanced sequence-parallel pipelines.

## System Design Principles

The architecture follows a three-tier system to decouple configuration, execution, and modeling:
1.  **Orchestration Layer (`Trainer`)**: Manages the high-level training lifecycle, experiment tracking, checkpointing (including asynchronous checkpointing), and data iteration.
2.  **Engine Layer (`TrainEngine`)**: Encapsulates the training step logic, micro-batch scheduling, gradient accumulation, optimizer coordination, and distributed weight sharding.
3.  **Model Layer (`BaseModel`)**: Provides a unified interface for diverse architectures (Dense, MoE, Multimodal, and specialized sparse MLA families) and handles internal module building and FSDP sharding.

```mermaid
graph TB
    subgraph "Orchestration Layer [xtuner/v1/train/]"
        Trainer["[Trainer]"]
        TrainerConfig["[TrainerConfig]"]
        ExpInfo["[ExpInfo] / [XTunerMeta]"]
    end
    
    subgraph "Engine Layer [xtuner/v1/engine/]"
        TrainEngine["[TrainEngine]"]
        ModelItem["[ModelItem]"]
        TrainStepInfo["[TrainStepInfo]"]
    end
    
    subgraph "Model Layer [xtuner/v1/model/]"
        BaseModel["[BaseModel]"]
        Dense["[Dense]"]
        MoE["[MoE]"]
        TransformerConfig["[TransformerConfig]"]
    end
    
    subgraph "Data & Loss [xtuner/v1/data_proto/]"
        SequenceContext["[SequenceContext]"]
        CELossContext["[CELossContext]"]
    end
    
    TrainerConfig --> Trainer
    Trainer --> TrainEngine
    TrainEngine --> BaseModel
    
    Trainer -- "Iterates" --> ModelItem
    ModelItem -- "Contains" --> SequenceContext
    ModelItem -- "Contains" --> CELossContext
    
    TrainEngine -- "Returns" --> TrainStepInfo
    BaseModel -- "Inherited by" --> Dense
    BaseModel -- "Inherited by" --> MoE
```

**Training System Code Entity Mapping**

Sources: [xtuner/v1/train/trainer.py:32-46](), [xtuner/v1/engine/train_engine.py:141-152](), [xtuner/v1/model/base.py:181-183](), [xtuner/v1/model/base.py:48-48]()

---

## 2.1. Training Infrastructure

The training infrastructure manages the execution loop, stepping logic, and robust checkpoint management. The `Trainer` orchestrates overall training epochs, validation intervals, and checkpoint saving strategies (such as Distributed Checkpoint (DCP) with asynchronous saving daemons), while `TrainEngine` executes the low-level model forward/backward passes, gradient clipping, and optimizer steps.

For full details on the training loop, checkpointing workflows, parameter groups, and configuration building via `TrainerConfig`, see [Training Infrastructure](#2.1).

Sources: [xtuner/v1/train/trainer.py:32-80](), [xtuner/v1/engine/train_engine.py:142-260]()

---

## 2.2. Model Architecture and Components

XTuner V1 provides a modular model subsystem anchored by the `BaseModel` abstraction [xtuner/v1/model/base.py:181-183](). It supports both Dense and Mixture-of-Experts (MoE) decoder stacks [xtuner/v1/model/dense/dense.py:129-161](), [xtuner/v1/model/moe/moe.py:157-186](), advanced attention mechanisms including Multi-Head Attention (MHA) and Multi-Latent Attention (MLA), Multi-Token Prediction (MTP) blocks, and GatedDeltaNet layers [xtuner/v1/model/base.py:47-48](). Config classes leverage Pydantic validation to map user specs directly to executable modules.

For details on layer implementations, router configurations, and config-to-instance building, see [Model Architecture and Components](#2.2).

Sources: [xtuner/v1/model/base.py:133-185](), [xtuner/v1/model/dense/dense.py:56-125](), [xtuner/v1/model/moe/moe.py:120-186]()

---

## 2.3. Data Processing Pipeline

Data handling in V1 bridges raw multi-source datasets to optimized batched training data through parallel tokenization, caching mechanisms, advanced packing strategies (such as hard, soft, and hybrid packing), and collators. The unified `SequenceContext` protocol encapsulates token IDs, position IDs, and attention metadata (e.g., cumulative sequence lengths) to ensure seamless compatibility across all model architectures.

For details on dataset loading, tokenization caching, and collation protocols, see [Data Processing Pipeline](#2.3).

Sources: [xtuner/v1/train/trainer.py:441-450](), [xtuner/v1/data_proto/sequence_context.py]()

---

## 2.4. Distributed Training and Parallelism

To train ultra-large models efficiently, XTuner V1 integrates robust distributed training paradigms. This includes PyTorch Fully Sharded Data Parallel (FSDP) and Hybrid Sharded Data Parallel (HSDP), DeepSpeed ZeRO integrations, Sequence Parallelism via Ulysses [tests/engine/test_moe_train_engine.py:97-98](), Expert Parallelism (EP) with device meshes [xtuner/v1/model/moe/moe.py:166-168](), specialized MoE dispatchers (DeepEP, all2all), and distributed tensor (`DTensor`) utility layers.

For details on device mesh topologies, parallel execution plans, and FP8 quantization integration, see [Distributed Training and Parallelism](#2.4).

Sources: [xtuner/v1/model/moe/moe.py:14-21](), [tests/engine/test_moe_train_engine.py:96-99]()

---

## 2.5. GLM-5 Models and Sparse MLA

XTuner V1 incorporates advanced architectural family support for GLM-5.2 and GLM-5.3 models, featuring Dynamic Sparse Attention (DSA) sparse multi-latent attention, indexer chunking, and specialized sparse MLA operator backends (including tilelang, flash_mla, cudnn, and pytorch implementations), alongside Multi-Head Conditioning (MHC) decoder layers and corresponding unit tests.

For details on sparse MLA operator backends, indexer strategies, and GLM-5 model configurations, see [GLM-5 Models and Sparse MLA](#2.5).

Sources: [xtuner/v1/train/arguments/arguments.py:51]()

---

