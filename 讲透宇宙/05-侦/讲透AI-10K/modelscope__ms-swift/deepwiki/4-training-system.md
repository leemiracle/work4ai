<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 4 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [swift/trainers/__init__.py](swift/trainers/__init__.py)
- [swift/trainers/seq2seq_trainer.py](swift/trainers/seq2seq_trainer.py)
- [swift/trainers/utils.py](swift/trainers/utils.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/train/test_seq2seq_trainer_ddp.py](tests/train/test_seq2seq_trainer_ddp.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



The training system provides the infrastructure for all model training tasks in `ms-swift`, including pre-training (PT), supervised fine-tuning (SFT), reinforcement learning from human feedback (RLHF), parameter-efficient fine-tuning (PEFT), and specialized tasks such as embedding, reranker, and decision model training. It supports 600+ text-only LLMs and 400+ multimodal LLMs through two primary training paths: **Swift Trainer** (powered by `Seq2SeqTrainer` [swift/trainers/seq2seq_trainer.py:26](), `SwiftMixin` [swift/trainers/mixin.py](), and HuggingFace TRL/Transformers) for standard single-node or multi-GPU training, and **Megatron-SWIFT** for large-scale distributed training with advanced 3D parallelism.

This page serves as an overview of the training architecture, core components, and training paradigms. For detailed technical information, refer to the child pages linked below.

## Architecture Overview

The training system is organized into a layered architecture:
1. **Entry Points Layer**: CLI commands (`swift sft`, `swift pt`, `swift rlhf`, `megatron sft`) and Python API functions.
2. **Arguments Layer**: Configuration classes (`SftArguments`, `RLHFArguments`, `MegatronArguments`, `TrainingArguments`) [swift/trainers/arguments.py:7-19]().
3. **Trainer Layer**: Core trainer implementations (`Seq2SeqTrainer`, `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49](), `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24](), `ScoringTrainer`, etc.) combining `SwiftMixin` [swift/trainers/mixin.py:68]() and `RLHFTrainerMixin` [swift/rlhf_trainers/rlhf_mixin.py:20]().
4. **Components Layer**: Model loading, template preprocessing (`Template`), dataset handling (`DataLoaderMixin`), and tuner integration.

### Dual Training Path Architecture

```mermaid
graph TB
    subgraph "CLI_Entry"["CLI Entry Points"]
        swift_sft["swift sft"]
        swift_pt["swift pt"]
        swift_rlhf["swift rlhf"]
        megatron_sft["megatron sft"]
    end
    
    subgraph "Arguments"["Arguments Configuration"]
        SftArguments["SftArguments"]
        RLHFArguments["RLHFArguments"]
        MegatronArguments["MegatronArguments"]
        TrainingArguments["TrainingArguments<br/>swift/trainers/arguments.py"]
    end
    
    subgraph "Swift_Path"["Swift Training Path"]
        Seq2SeqTrainer["Seq2SeqTrainer<br/>swift/trainers/seq2seq_trainer.py"]
        SwiftMixin["SwiftMixin<br/>swift/trainers/mixin.py"]
        HfTrainer["transformers.Trainer"]
    end
    
    subgraph "Megatron_Path"["Megatron Training Path"]
        MegatronTrainer["BaseMegatronTrainer<br/>swift/trainers/megatron/trainer.py"]
        GPTBridge["GPTBridge<br/>Weight Conversion"]
    end
    
    subgraph "RLHF_Path"["RLHF Training Path"]
        DPOTrainer["DPOTrainer<br/>swift/rlhf_trainers/dpo_trainer.py"]
        PPOTrainer["PPOTrainer<br/>swift/rlhf_trainers/ppo_trainer.py"]
        GRPOTrainer["GRPOTrainer"]
    end
    
    swift_sft --> SftArguments
    swift_pt --> SftArguments
    swift_rlhf --> RLHFArguments
    megatron_sft --> MegatronArguments
    
    SftArguments --> TrainingArguments
    RLHFArguments --> TrainingArguments
    MegatronArguments --> TrainingArguments
    
    TrainingArguments --> Seq2SeqTrainer
    TrainingArguments --> MegatronTrainer
    TrainingArguments --> DPOTrainer
    
    Seq2SeqTrainer --> SwiftMixin
    SwiftMixin --> HfTrainer
    
    RLHFArguments --> GRPOTrainer
    RLHFArguments --> PPOTrainer
```

Sources: [swift/trainers/mixin.py:68-70](), [swift/trainers/arguments.py:18-87](), [swift/trainers/seq2seq_trainer.py:26-38](), [swift/rlhf_trainers/dpo_trainer.py:49-55]()

---

## 4.1 Supervised Fine-Tuning (SFT)

For details, see [Supervised Fine-Tuning (SFT)](#4.1).

The SFT and pre-training pipeline handles instruction tuning and base model pre-training via `swift sft` and `swift pt`. Under the hood, `Seq2SeqTrainer` [swift/trainers/seq2seq_trainer.py:26]() extends HuggingFace's `Seq2SeqTrainer` with `SwiftMixin` [swift/trainers/mixin.py:68]() to support custom losses (such as per-token loss, loss scaling, and sequence parallel cross-entropy), model generation during evaluation (`predict_with_generate`), advanced optimizers (like Muon and GaLore), and flexible checkpointing with DLRover integration [swift/trainers/utils.py:35-50]().

Sources: [swift/trainers/seq2seq_trainer.py:26-140](), [swift/trainers/mixin.py:68-152](), [swift/trainers/utils.py:35-50]()

---

## 4.2 Parameter-Efficient Fine-Tuning (PEFT)

For details, see [Parameter-Efficient Fine-Tuning (PEFT)](#4.2).

`ms-swift` integrates an extensive catalog of tuner types to minimize memory overhead during training. Supported tuners include LoRA, QLoRA, LoRA-GA, FourierFt, BOFT, Vera, GaLore, LLaMAPro, Adapter, Prompt, Side, Part, ResTuning, SCETuning, and ReFT. These tuners are wrapped uniformly through the `SwiftModel` abstraction, allowing seamless adapter combination, weight merging, and multi-adapter serving.

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:4-19]()

---

## 4.3 RLHF and Human Alignment

For details, see [RLHF and Human Alignment](#4.3).

Human preference alignment and reinforcement learning are consolidated under the `swift rlhf --rlhf_type` interface. All RLHF trainers inherit from `RLHFTrainerMixin` [swift/rlhf_trainers/rlhf_mixin.py:20]() which handles token log-probabilities, reference models, and sequence parallelism integration.

### 4.3.1 GRPO Training
Supports Group Relative Policy Optimization (GRPO) and variants (DAPO, GSPO, SAPO, CISPO, CHORD, RLOO, Reinforce++) with support for colocate and async vLLM generation modes, multi-turn scheduling, and pluggable rewards.

### 4.3.2 DPO, KTO, and Other Offline Methods
Includes offline preference optimization trainers such as `DPOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49](), `KTOTrainer`, CPO, SimPO, and ORPO, supporting customizable loss types, label smoothing, and reference-free variants.

### 4.3.3 PPO and Online RL Methods
Implements online RL via `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24]() and Reward Model (RM) training with value heads (`value_head.safetensors`) [docs/source_en/Instruction/RLHF.md:51]().

### 4.3.4 Reward Functions and Reward Models
Provides built-in mathematical, formatting, and toolbench reward functions, ORM/AsyncORM reward function plugins, and generative reward model plugins (`rm_plugin`).

### 4.3.5 Knowledge Distillation (GKD)
Supports Generalized Knowledge Distillation (GKD) and self-distillation variants (OPSD, RLSD, SDAR) utilizing Jensen-Shannon Divergence (JSD) loss and teacher adapters.

Sources: [swift/rlhf_trainers/dpo_trainer.py:49-92](), [swift/rlhf_trainers/ppo_trainer.py:24-40](), [swift/rlhf_trainers/rlhf_mixin.py:20-60](), [docs/source_en/Instruction/RLHF.md:1-138]()

---

## 4.4 Distributed Training with Standard Frameworks

For details, see [Distributed Training with Standard Frameworks](#4.4).

For non-Megatron distributed setups, `ms-swift` supports PyTorch DDP, DeepSpeed ZeRO-2 / ZeRO-3 (including elastic configuration [swift/trainers/utils.py:53-84]() and universal checkpoint loading [swift/trainers/utils.py:59-65]()), FSDP / FSDP2, simple multi-GPU `device_map` sharding, and Ray-based distributed execution.

### 4.4.1 DeepSpeed and FSDP Integration
Configuration of DeepSpeed ZeRO configs, `zero_hpz_partition_size`, `deepspeed_autotp_size`, and FSDP memory-saving strategies.

### 4.4.2 Sequence Parallelism
Implements Ulysses and zigzag ring attention across CUDA and NPU backends via `swift/sequence_parallel`, supporting padding-free and packing modes with per-token loss.

### 4.4.3 Ray-Based Distributed Execution
Leverages Ray worker groups, Ray GRPO/GKD trainers, and `swift/ray` utilities for distributed scaling.

Sources: [swift/trainers/utils.py:53-124](), [swift/sequence_parallel/__init__.py]()

---

## 4.5 Megatron-SWIFT Large-Scale Training

For details, see [Megatron-SWIFT Large-Scale Training](#4.5).

The Megatron-SWIFT integration provides ultra-large-scale training capabilities leveraging NVIDIA Megatron-LM.

### 4.5.1 Megatron Parallelism Strategies
Supports Tensor Parallelism (TP), Pipeline Parallelism (PP), Sequence Parallelism (SP), Context Parallelism (CP), Data Parallelism (DP), Expert Parallelism (EP), and Virtual Pipeline Models (VPP) alongside distributed optimizers and ZeRO-1.

### 4.5.2 Megatron Model Architecture and GPTBridge
Bridges Hugging Face models and Megatron-Core (`mcore`) via `GPTBridge` weight mapping and model registries under `swift/megatron`.

### 4.5.3 Megatron Training and PEFT
Implements `BaseMegatronTrainer`, Megatron SFT/Pretrain arguments, and integration with Megatron LoRA and DPO/KTO/RM/GRPO trainers.

Sources: [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:4-19]()

---

## 4.6 Embedding and Reranker Training

For details, see [Embedding and Reranker Training](#4.6).

Supports embedding model training via `--task_type embedding` using `EmbeddingTrainer` [swift/trainers/__init__.py:10](), supporting InfoNCE, contrastive, and cosine loss functions, alongside reranker and generative reranker training (`RerankerTrainer`) [swift/trainers/__init__.py:12]() with custom ranking metrics.

Sources: [swift/trainers/__init__.py:10-12](), [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md:17-19]()

---

## 4.7 Decision (Typed-Decision Scoring) Models

For details, see [Decision (Typed-Decision Scoring) Models](#4.7).

Provides the typed-decision scoring subsystem (`ScoringTrainer`) [swift/trainers/__init__.py:9]() featuring the `ScoringHead` family, decision preprocessors, prompt templates for scoring/choice tasks, proper scoring-rule losses, temperature calibration, and head persistence.

Sources: [swift/trainers/__init__.py:9]()

---

