<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 12 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/data_plugins/converter.py](src/llamafactory/v1/plugins/data_plugins/converter.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/utils/constants.py](src/llamafactory/v1/utils/constants.py)
- [src/llamafactory/v1/utils/types.py](src/llamafactory/v1/utils/types.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/data_plugins/test_converter.py](tests_v1/plugins/data_plugins/test_converter.py)

</details>



This glossary provides definitions for codebase-specific terminology, training methodologies, and infrastructure components used within LLaMA Factory. It is intended to orient onboarding engineers to the jargon and architectural concepts found across the `v0` (Hugging Face-based) and `v1` (Custom Engine) implementations.

## Training Methods

LLaMA Factory supports a wide array of training stages, primarily dispatched via `finetuning_args.stage` in the `tuner` layer [src/llamafactory/train/tuner.py:122-151]().

| Term | Full Name | Description |
| :--- | :--- | :--- |
| **PT** | Pre-Training | Continuous pre-training on raw text data using causal language modeling loss. [src/llamafactory/train/pt.py]() |
| **SFT** | Supervised Fine-Tuning | Training on instruction-response pairs. Uses `IGNORE_INDEX` (-100) to mask prompt tokens from loss calculation. [src/llamafactory/train/sft.py]() |
| **RM** | Reward Modeling | Training a model to output a scalar score representing human preference using pairwise comparison data. [src/llamafactory/train/rm.py]() |
| **PPO** | Proximal Policy Optimization | An RLHF method using a reward model to provide feedback to a policy model. Requires a `valuehead`. [src/llamafactory/train/ppo.py]() |
| **DPO** | Direct Preference Optimization | A preference tuning method that optimizes the policy directly on preference pairs without an explicit reward model. [src/llamafactory/train/dpo.py]() |
| **KTO** | Kahneman-Tversky Optimization | A preference tuning method that works on binary signals (desirable/undesirable) rather than pairs. [src/llamafactory/train/kto.py]() |
| **ORPO** | Odds Ratio Preference Optimization | A method that combines SFT and preference alignment into a single objective. [src/llamafactory/hparams/finetuning_args.py:183]() |
| **SimPO** | Simple Preference Optimization | A reference-free preference optimization method using a target reward margin. [src/llamafactory/hparams/finetuning_args.py:199]() |
| **BCO** | Binary Classifier Optimization | A coefficient used within preference training to improve classification accuracy. [src/llamafactory/hparams/finetuning_args.py:179]() |

**Sources:** [src/llamafactory/extras/constants.py:125-132](), [src/llamafactory/train/tuner.py:122-151](), [src/llamafactory/hparams/finetuning_args.py:168-202]()

## PEFT Techniques

LLaMA Factory integrates Parameter-Efficient Fine-Tuning (PEFT) methods via the `adapter.py` module [src/llamafactory/model/adapter.py]().

*   **LoRA (Low-Rank Adaptation):** Injects trainable low-rank matrices into frozen layers [src/llamafactory/hparams/finetuning_args.py:56-90]().
*   **QLoRA:** LoRA applied to quantized models (e.g., 4-bit NF4) [src/llamafactory/model/adapter.py:159]().
*   **DoRA (Weight-Decomposed Low-Rank Adaptation):** Decomposes weights into magnitude and direction for adaptation [src/llamafactory/hparams/finetuning_args.py:103-106]().
*   **PiSSA (Principal Singular values and Singular vectors Adaptation):** Initializes LoRA matrices using SVD for faster convergence [src/llamafactory/hparams/finetuning_args.py:107-118]().
*   **OFT / QOFT (Orthogonal Fine-Tuning):** Adapts models by learning orthogonal transformations to preserve the hyperspherical structure of weights [src/llamafactory/hparams/finetuning_args.py:126-165]().
*   **GaLore (Gradient Low-Rank Projection):** An optimizer-level technique that allows full-parameter learning with memory efficiency by projecting gradients into low-rank spaces [src/llamafactory/train/trainer_utils.py:43-44]().
*   **APOLLO:** A memory-efficient optimizer for high-dimensional parameter spaces [src/llamafactory/train/trainer_utils.py:47-48]().
*   **BAdam:** Block-wise Adam optimizer that updates specific blocks of parameters to save memory [src/llamafactory/train/trainer_utils.py:5]().
*   **LoRA+:** Uses different learning rates for the $A$ and $B$ matrices in LoRA to improve training stability [src/llamafactory/hparams/finetuning_args.py:91-98]().
*   **Muon:** A high-performance optimizer supported in the `v1` engine [src/llamafactory/v1/utils/constants.py]().

**Sources:** [src/llamafactory/model/adapter.py:141-176](), [src/llamafactory/hparams/finetuning_args.py:56-165](), [src/llamafactory/train/trainer_utils.py:1-48]()

## Model & Data Concepts

### Template
A class that handles the transformation of raw messages into tokenized sequences according to a specific model's chat format (e.g., Llama3, Qwen). It manages system prompts, user queries, and assistant responses [src/llamafactory/data/template.py:41-58]().

### mm_plugin (Multi-Modal Plugin)
A system for processing non-text inputs (images, video, audio). It provides the `BasePlugin` interface to handle token ID injection and tensor preparation for multimodal models [src/llamafactory/data/template.py:25]().

### IGNORE_INDEX
A constant (set to -100) used in data collators to mask out tokens that should not contribute to the loss calculation, typically the prompt/instruction tokens in SFT [src/llamafactory/extras/constants.py:50]().

### 4D Attention Mask
An advanced attention mask used for sequence packing, allowing multiple independent sequences to be processed in a single batch without cross-contamination [src/llamafactory/train/sft.py]().

### mRoPE & cu_seqlens
*   **mRoPE:** Multimodal Rotary Positional Embeddings, used in models like Qwen2-VL to handle spatial/temporal dimensions [src/llamafactory/extras/constants.py:97-109]().
*   **cu_seqlens:** Cumulative sequence lengths, used by FlashAttention to identify sequence boundaries in a packed batch.

### valuehead
A scalar output head added to the base model for Reward Modeling and PPO to predict values or rewards [src/llamafactory/extras/constants.py:142-144]().

**Sources:** [src/llamafactory/data/template.py:41-138](), [src/llamafactory/extras/constants.py:50-144](), [src/llamafactory/model/model_utils/moe.py:32-34]()

## Infrastructure & Parallelism

### Distributed Training
*   **DeepSpeed ZeRO-3:** Partitions model states, gradients, and optimizer states across GPUs. LLaMA Factory includes specific handling for "leaf modules" in MoE models to prevent inefficient partitioning [src/llamafactory/model/model_utils/moe.py:43-158]().
*   **FSDP2 (Fully Sharded Data Parallel v2):** A PyTorch-native sharding strategy used in the `v1` engine for efficient distributed training [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py]().
*   **MCA (Multi-head Control Adapter):** Integration with Megatron-Core for advanced parallelism [src/llamafactory/train/tuner.py:122-136]().
*   **Megatron Bridge:** A layer that bridges Hugging Face models with Megatron-LM training loops [src/llamafactory/train/tuner.py:104-121]().

### Performance Kernels
*   **Unsloth:** Provides highly optimized kernels for LoRA training on NVIDIA GPUs [src/llamafactory/model/model_utils/unsloth.py]().
*   **Liger Kernel:** A collection of Triton-based kernels (e.g., Fused Linear Cross Entropy) to reduce memory and increase throughput [src/llamafactory/model/model_utils/liger_kernel.py:31-111]().
*   **KTransformers:** A backend for running large models on local hardware with heterogeneous compute (CPU/GPU) [src/llamafactory/extras/constants.py:155-158]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:43-158](), [src/llamafactory/model/model_utils/liger_kernel.py:31-111](), [src/llamafactory/train/tuner.py:104-136]()

## v1 Engine Terminology

The `v1` engine represents a custom training subsystem designed for higher performance and custom parallelism strategies.

*   **DataEngine:** The orchestrator for the data pipeline in v1.
*   **Renderer:** Responsible for converting `Sample` objects into model-ready tensors using a `Processor` [src/llamafactory/v1/core/base_trainer.py:48]().
*   **DistributedInterface:** An abstraction layer for handling device placement and process group communication across different backends (NCCL, etc.) [src/llamafactory/v1/accelerator/interface.py]().
*   **Dim (Dimension Enum):** Used to specify types of parallelism, such as `Dim.DP` (Data Parallel) or `Dim.CP` (Context Parallel) [src/llamafactory/v1/core/base_trainer.py:75-76]().
*   **BatchingStrategy:** Defines how sequences are grouped. `PADDING_FREE` uses FlashAttention's varlen interface to avoid padding tokens [src/llamafactory/v1/plugins/trainer_plugins/batching.py]().
*   **Sample / SFTSample / DPOSample:** Type-safe dataclasses representing different data formats throughout the v1 pipeline [src/llamafactory/v1/utils/types.py]().

### Data Flow in v1 Engine

The following diagram maps the transition from raw data (Natural Language Space) to the internal representations (Code Entity Space) within the `v1` engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["Raw Dataset (JSON/CSV)"]
    end

    subgraph "Code Entity Space (v1 Engine)"
        DC["DataConverterPlugin"]
        SMP["Sample / SFTSample"]
        RND["Renderer"]
        BG["BatchGenerator"]
        BT["BaseTrainer"]
        
        RAW -->|"_load_single_dataset"| DC
        DC -->|"convert"| SMP
        SMP -->|"render"| RND
        RND -->|"collate"| BG
        BG -->|"next_batch"| BT
    end

    style RAW stroke-dasharray: 5 5
```

**Sources:** [src/llamafactory/v1/core/base_trainer.py:56-180](), [src/llamafactory/v1/plugins/data_plugins/converter.py](), [src/llamafactory/v1/core/utils/batching.py]()

### Training Execution Dispatch

This diagram illustrates how the `tuner` layer dispatches training requests to various specialized backends and trainers.

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["llamafactory-cli train"]
        RE["run_exp()"]
    end

    subgraph "Tuner Dispatch Logic"
        TF["_training_function"]
        HP["HyperParallelTrainer"]
        MB["Megatron Bridge"]
        MCA["McaDPOTrainer"]
        HF["HuggingFace Trainer (v0)"]
    end

    CLI --> RE
    RE --> TF
    TF -->|"use_hyper_parallel"| HP
    TF -->|"use_megatron_bridge"| MB
    TF -->|"use_mca"| MCA
    TF -->|"default"| HF

    subgraph "Specialized Trainers"
        HF --> SFT["run_sft"]
        HF --> DPO["run_dpo"]
    end
```

**Sources:** [src/llamafactory/train/tuner.py:69-152](), [src/llamafactory/train/tuner.py:163-174]()