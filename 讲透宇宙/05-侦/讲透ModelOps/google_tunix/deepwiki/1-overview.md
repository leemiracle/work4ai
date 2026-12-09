<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test_tunix_nightly_regression.yml](.github/workflows/build_and_test_tunix_nightly_regression.yml)
- [.github/workflows/cpu-tests.yml](.github/workflows/cpu-tests.yml)
- [.github/workflows/tpu-nightly-regression.yml](.github/workflows/tpu-nightly-regression.yml)
- [.github/workflows/tpu-tests.yml](.github/workflows/tpu-tests.yml)
- [README.md](README.md)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [pyproject.toml](pyproject.toml)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)
- [tests/examples/deepswe_mllog_utils_test.py](tests/examples/deepswe_mllog_utils_test.py)
- [tests/sft/sft_tpu_smoke_test.sh](tests/sft/sft_tpu_smoke_test.sh)
- [tunix/utils/mllog_utils.py](tunix/utils/mllog_utils.py)

</details>



Tunix (`Tune-in-JAX`) is a JAX-native library designed to streamline the post-training of Large Language Models on TPU and accelerator hardware [README.md:9-10](). It provides efficient and scalable support for supervised fine-tuning, reinforcement learning (RL), and agentic RL workflows across distributed device meshes [README.md:9-16]().

This page provides a high-level overview of Tunix's purpose, architecture, and role in the ML ecosystem. 

- For installation guides, dependency setup (`requirements/`), and running your first job, see [Installation and Getting Started](#1.1).
- For fundamental concepts, design philosophy, and distributed execution models, see [Core Concepts and Architecture](#1.2).
- For development workflows, testing infrastructure, and CI/CD pipelines, see [Development, Testing, and CI/CD](#1.3).

Sources: [README.md:1-29](), [pyproject.toml:1-20]()

## What Tunix Provides

Tunix delivers state-of-the-art training and alignment capabilities across three primary methodologies:

| Methodology | Supported Algorithms / Classes | Key Code Entity / Entry Point |
|-------------|-------------------------------|------------------------------|
| **Supervised Fine-Tuning** | Full Weights, LoRA, QLoRA, DPO, ORPO | `tunix.cli.peft_main` [tests/sft/sft_tpu_smoke_test.sh:18](), `PeftTrainer` |
| **Reinforcement Learning** | PPO, GRPO, GSPO-Token, DAPO, Dr.GRPO | `RLLearner`, `RLCluster` [README.md:48-57]() |
| **Agentic RL** | Multi-turn tool use, async rollout collection | `AgenticRLLearner`, `TrajectoryCollectEngine` [README.md:58-61]() |

Sources: [README.md:42-62](), [pyproject.toml:20-43](), [tests/sft/sft_tpu_smoke_test.sh:18]()

## Position in the JAX Ecosystem

Tunix occupies an intermediate layer between foundational JAX libraries (`flax`, `optax`, `orbax`) and optimized LLM backbones (`maxtext`) [README.md:32-37](). It abstracts away low-level training loops while exposing fine-grained control over model sharding and execution.

Title: "Tunix Ecosystem and Component Mapping"
```mermaid
graph TB
    subgraph "Hardware Layer"
        TPU["TPU v5e/v6e Pods"]
        XLA["XLA Compiler"]
    end
    
    subgraph "Core JAX Stack"
        JAX["jax>=0.6.0 [pyproject.toml:31]()"]
        Flax["flax>=0.12.5 [pyproject.toml:22]()<br/>nnx.Module"]
        Optax["optax<br/>Optimizers"]
        Orbax["orbax-checkpoint>=0.12.0 [pyproject.toml:37]()"]
    end
    
    subgraph "Tunix Framework"
        Models["tunix.models<br/>AutoModel"]
        Training["tunix.training<br/>PeftTrainer"]
        RL["tunix.rl<br/>RLCluster"]
        Generation["tunix.generate<br/>Sampler / VllmSampler"]
    end
    
    subgraph "External Integrations"
        HF["huggingface_hub [pyproject.toml:27]()"]
        vLLM["vLLM / tpu-inference [docs/rollout.md:19]()"]
        SGLang["sglang_jax [docs/rollout.md:20]()"]
        MaxText["MaxText Interop [README.md:77]()"]
    end
    
    XLA --> JAX
    JAX --> Flax
    JAX --> Optax
    JAX --> Orbax
    
    Flax --> Models
    Flax --> Training
    Optax --> Training
    Orbax --> Training
    
    Models --> RL
    Training --> RL
    Models --> Generation
    
    HF --> Models
    vLLM --> Generation
    SGLang --> Generation
    MaxText --> Models
    
    TPU --> XLA
    
    style Tunix Framework fill:#f9f9f9
```

Sources: [README.md:32-39](), [pyproject.toml:20-63]()

## Core Architecture

Tunix is organized into modular subsystems handling model creation, supervised optimization, RL orchestration, and high-performance inference rollout.

Title: "Tunix Architecture and Code Entities"
```mermaid
graph TB
    subgraph "Model Management"
        AutoModel["tunix.models.automodel.AutoModel<br/>from_pretrained()"]
        ModelClasses["Model Implementations<br/>GemmaModel, LlamaModel, QwenModel"]
        LoRA["LoRA / QLoRA Integration<br/>apply_lora_to_model()"]
    end
    
    subgraph "Training Infrastructure"
        PeftTrainer["tunix.sft.PeftTrainer<br/>Base training loop"]
        Trainer["tunix.rl.learners.RLLearner<br/>RL algorithm base"]
        CheckpointMgr["CheckpointManager<br/>Orbax Checkpointing"]
    end
    
    subgraph "RL System"
        RLCluster["tunix.rl.rl_cluster.RLCluster<br/>Device & model orchestration"]
        GRPOLearner["GRPOLearner, PPOLearner<br/>Policy learners"]
        BaseRollout["tunix.rl.rollout.base_rollout.BaseRollout<br/>Generation interface"]
    end
    
    subgraph "Generation"
        Sampler["tunix.generate.Sampler<br/>JAX-native Sampler"]
        VllmSampler["tunix.generate.vllm_sampler.VllmSampler<br/>vLLM Rollout"]
        TokenAdapter["tunix.generate.tokenizer_adapter.Tokenizer<br/>Tokenizer abstraction"]
    end
    
    AutoModel --> ModelClasses
    ModelClasses --> LoRA
    LoRA --> PeftTrainer
    
    PeftTrainer --> Trainer
    Trainer --> GRPOLearner
    
    RLCluster --> GRPOLearner
    ModelClasses --> RLCluster
    
    BaseRollout --> RLCluster
    Sampler --> BaseRollout
    VllmSampler --> BaseRollout
    TokenAdapter --> Sampler
    
    CheckpointMgr --> PeftTrainer
```

Sources: [pyproject.toml:72](), [README.md:32-80](), [docs/rollout.md:32](), [docs/models.md:82]()

## Supported Models and Algorithms

Tunix supports a wide array of transformer architectures across major open model families, loadable via the unified `AutoModel` factory [docs/models.md:70]().

- **Model Families**: Gemma (Gemma, Gemma2, Gemma3, Gemma4), Llama (Llama3, Llama3.1, Llama3.2), and Qwen (Qwen2.5, Qwen3, Qwen3.5), including Mixture-of-Experts (MoE) and multimodal configurations [docs/models.md:9-20]().
- **Supervised Methods**: Full fine-tuning, PEFT/LoRA, Direct Preference Optimization (`DPO`), and Odds Ratio Preference Optimization (`ORPO`) [README.md:42-47]().
- **Reinforcement Learning**: Proximal Policy Optimization (`PPO`), Group Relative Policy Optimization (`GRPO`), Token-level GSPO (`GSPO-Token`), Direct Alignment via Preference Optimization (`DAPO`), and Distributionally Robust GRPO (`Dr.GRPO`) [README.md:48-57]().

Sources: [README.md:42-62](), [docs/models.md:9-20]()

## Key Infrastructure Components

- **Distributed Mesh & Sharding**: Leverages JAX meshes with FSDP (Fully Sharded Data Parallel) and TP (Tensor Parallel) partitioning strategies, scaling across multi-host TPU pods via Pathways [README.md:75-83]().
- **Inference Rollout Engines**: Integrates JAX-native `Sampler` alongside high-throughput inference backends like `VllmSampler` and `sglang_jax` for continuous batching and agentic rollout [README.md:21](), [docs/rollout.md:16-20]().
- **Checkpointing and Logging**: Utilizes `orbax-checkpoint` for reliable asynchronous state persistence and Metrax/OpenTelemetry for telemetry and performance profiling [pyproject.toml:24-37](), [README.md:84]().

Sources: [README.md:75-85](), [pyproject.toml:20-50](), [docs/rollout.md:16-20]()

## Training Pipeline Data Flow

The RL and fine-tuning pipelines coordinate data loading, tokenization, model generation, reward evaluation, and weight synchronization.

```mermaid
graph LR
    subgraph "Data Input"
        Dataset["HuggingFace / TFDS / Grain<br/>datasets, grain"]
    end
    
    subgraph "Preprocessing"
        Tokenizer["TokenizerAdapter<br/>tunix.generate.tokenizer_adapter"]
        DataLoader["Grain DataLoader<br/>Batching & shuffling"]
    end
    
    subgraph "RL Training Loop"
        Rollout["Rollout Generation<br/>BaseRollout.generate()"]
        Reward["Reward Computation<br/>reward_manager"]
        Advantage["Advantage Estimation<br/>GAE / Group-relative"]
        Update["Model Update<br/>PeftTrainer / RLLearner"]
    end
    
    subgraph "Checkpointing"
        Save["CheckpointManager<br/>Orbax persistence"]
    end
    
    Dataset --> Tokenizer
    Tokenizer --> DataLoader
    DataLoader --> Rollout
    Rollout --> Reward
    Reward --> Advantage
    Advantage --> Update
    Update --> Save
    Update -.->|"In-memory weight sync"| Rollout
```

Sources: [pyproject.toml:20-43](), [docs/rollout.md:53-59]()

## Extension Points

Tunix provides clean extension points via object-oriented interfaces and function registries:
- **Models**: Implement custom architectures via the `nnx.Module` base class [README.md:70]().
- **Tokenizers**: Adapt tokenization schemes using `TokenizerAdapter` [docs/quickstart.md:224]().
- **Rollout Backends**: Add custom generation engines by subclassing `BaseRollout` [docs/rollout.md:32]().
- **Training Hooks & Metrics**: Customize execution loops and callback hooks within `PeftTrainer` and `MetricsLogger`.

Sources: [README.md:70-75](), [docs/quickstart.md:224](), [docs/rollout.md:32]()

## Version and Status

- **Current Version**: `0.1.8` [pyproject.toml:3]()
- **Development Status**: Alpha / V2 Release [pyproject.toml:12](), [README.md:25]()
- **Python Compatibility**: Python `>=3.11` [pyproject.toml:8]()
- **License**: Apache-2.0 [pyproject.toml:10]()

For complete instructions on getting started, refer to [Installation and Getting Started](#1.1).

Sources: [pyproject.toml:1-20](), [README.md:25-29]()

---

