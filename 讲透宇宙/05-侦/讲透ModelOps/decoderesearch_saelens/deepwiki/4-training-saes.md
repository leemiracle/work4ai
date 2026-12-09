<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 4 Training SAEs · fetched 2026-11-28 -->

# Training SAEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migrating.md](docs/migrating.md)
- [docs/training_saes.md](docs/training_saes.md)
- [pyproject.toml](pyproject.toml)
- [sae_lens/__init__.py](sae_lens/__init__.py)

</details>



This page provides a complete guide to training Sparse Autoencoders (SAEs) from scratch on language models. It covers the overall training architecture, core components, configuration system, and the full training lifecycle. For detailed information on specific aspects of training, see the child pages:

- For step-by-step training pipeline details, see [Training Pipeline Overview](#4.1)
- For comprehensive configuration options, see [Configuration System](#4.2)
- For dataset preparation and tokenization, see [Data Preparation](#4.3)
- For activation buffering mechanics, see [Activation Storage](#4.4)
- For execution and monitoring, see [Running Training](#4.5)
- For tuning learning rates and sparsity, see [Training Hyperparameters](#4.6)
- For saving and resuming runs, see [Checkpointing and Resumption](#4.7)
- For feature resampling strategies, see [Dead Feature Handling](#4.8)

For loading and using pretrained SAEs, see [Loading Pretrained SAEs](#2.2). For understanding SAE architectures, see [SAE Architectures](#3).

## Overview

Training an SAE in SAELens involves three main components working together:

1. **LanguageModelSAETrainingRunner** - Orchestrates the entire training run, managing configuration, initialization, and coordination between components
2. **SAETrainer** - Executes the core training loop, computing losses and updating weights
3. **ActivationsStore** - Buffers and streams activations from the language model to the SAE

The training process extracts activations from a specific layer/hook point in a language model, streams them through a buffering system, and trains the SAE to reconstruct these activations sparsely.

Sources: [sae_lens/__init__.py:58-58](), [docs/training_saes.md:1-107]()

## Core Training Architecture

```mermaid
graph TB
    subgraph "User Entry Points"
        CLI["CLI<br/>python -m sae_lens.llm_sae_training_runner"]
        API["Python API<br/>LanguageModelSAETrainingRunner(cfg).run()"]
    end
    
    subgraph "Configuration Layer"
        RunnerConfig["LanguageModelSAERunnerConfig<br/>- model_name<br/>- hook_name<br/>- dataset_path<br/>- training_tokens<br/>- lr"]
        SAEConfig["Architecture-Specific Config<br/>StandardTrainingSAEConfig<br/>TopKTrainingSAEConfig<br/>JumpReLUTrainingSAEConfig<br/>etc."]
        LogConfig["LoggingConfig<br/>- log_to_wandb<br/>- wandb_project"]
        RunnerConfig -->|"cfg.sae"| SAEConfig
        RunnerConfig -->|"cfg.logger"| LogConfig
    end
    
    subgraph "Orchestration Layer"
        Runner["LanguageModelSAETrainingRunner<br/>.__init__()<br/>.run()"]
        Runner -->|"initializes"| Trainer
        Runner -->|"creates"| ActStore
    end
    
    subgraph "Training Loop"
        Trainer["SAETrainer<br/>.fit()<br/>.train_step()"]
        TrainingSAE["TrainingSAE instances<br/>StandardTrainingSAE<br/>TopKTrainingSAE<br/>JumpReLUTrainingSAE<br/>etc."]
        Trainer -->|"trains"| TrainingSAE
    end
    
    subgraph "Data Pipeline"
        ActStore["ActivationsStore<br/>.get_batch()<br/>.get_buffer()"]
        Model["HookedTransformer or<br/>HookedProxyLM"]
        ActStore -->|"runs forward pass"| Model
    end
    
    subgraph "Outputs"
        Checkpoints["Checkpoints<br/>local disk or WandB"]
        InferenceSAE["Inference SAE<br/>saved via .save_model()"]
        WandB["WandB Metrics<br/>L0, MSE, variance"]
    end
    
    CLI --> RunnerConfig
    API --> RunnerConfig
    RunnerConfig --> Runner
    
    Trainer -->|"fetches activations"| ActStore
    Trainer -->|"logs to"| WandB
    Trainer -->|"saves"| Checkpoints
    Runner -->|"converts and saves"| InferenceSAE
    
    style Runner fill:#f9f9f9
    style Trainer fill:#f9f9f9
    style ActStore fill:#f9f9f9
```

**Training Architecture with Core Classes**

This diagram shows how the main training components interact, using the actual class names from the codebase. The `LanguageModelSAETrainingRunner` coordinates everything, creating an `ActivationsStore` to stream data and a `SAETrainer` to execute the training loop. Configuration flows through nested dataclasses (`LanguageModelSAERunnerConfig` containing architecture-specific SAE configs).

Sources: [sae_lens/llm_sae_training_runner.py:1-500](), [sae_lens/training/sae_trainer.py:1-400](), [sae_lens/training/activations_store.py:1-500](), [sae_lens/config.py:1-300]()

## Configuration System

Training configuration uses a nested structure introduced in SAELens v6. The top-level `LanguageModelSAERunnerConfig` contains overall training parameters, while SAE-specific options live in an architecture-specific config object assigned to the `sae` field.

```mermaid
graph TB
    subgraph "LanguageModelSAERunnerConfig"
        ModelParams["Model Parameters<br/>model_name<br/>hook_name<br/>model_class_name<br/>model_from_pretrained_kwargs"]
        DataParams["Data Parameters<br/>dataset_path<br/>streaming<br/>is_dataset_tokenized<br/>context_size"]
        TrainParams["Training Parameters<br/>lr<br/>train_batch_size_tokens<br/>training_tokens<br/>n_batches_in_buffer"]
        SAEField["sae: TrainingSAEConfig"]
        LoggerField["logger: LoggingConfig"]
    end
    
    subgraph "Architecture-Specific Configs"
        StandardCfg["StandardTrainingSAEConfig<br/>- l1_coefficient<br/>- lp_norm<br/>- l1_warm_up_steps"]
        TopKCfg["TopKTrainingSAEConfig<br/>- k<br/>- aux_k<br/>- dead_feature_threshold"]
        JumpReLUCfg["JumpReLUTrainingSAEConfig<br/>- l0_coefficient<br/>- jumprelu_bandwidth<br/>- jumprelu_init_threshold"]
        BatchTopKCfg["BatchTopKTrainingSAEConfig<br/>- k<br/>- aux_loss_coefficient"]
        MatryoshkaCfg["MatryoshkaBatchTopKTrainingSAEConfig<br/>- k<br/>- matryoshka_widths"]
    end
    
    subgraph "Common SAE Parameters"
        CommonParams["SAEConfig base<br/>d_in<br/>d_sae<br/>normalize_activations<br/>apply_b_dec_to_input<br/>decoder_init_norm"]
    end
    
    SAEField -.->|"one of"| StandardCfg
    SAEField -.->|"one of"| TopKCfg
    SAEField -.->|"one of"| JumpReLUCfg
    SAEField -.->|"one of"| BatchTopKCfg
    SAEField -.->|"one of"| MatryoshkaCfg
    
    StandardCfg -->|"inherits from"| CommonParams
    TopKCfg -->|"inherits from"| CommonParams
    JumpReLUCfg -->|"inherits from"| CommonParams
    BatchTopKCfg -->|"inherits from"| CommonParams
    MatryoshkaCfg -->|"inherits from"| CommonParams
    
    style SAEField fill:#f9f9f9
```

**Configuration Hierarchy**

The configuration system separates concerns: `LanguageModelSAERunnerConfig` handles model, data, and training parameters, while architecture-specific configs (all inheriting from `SAEConfig`) define SAE structure and sparsity mechanisms. This allows each architecture to expose only relevant parameters.

Sources: [sae_lens/config.py:1-300](), [sae_lens/saes/sae_config.py:1-200](), [docs/training_saes.md:10-109]()

## Training Data Flow

```mermaid
graph TB
    subgraph "Dataset Loading"
        HFDataset["HuggingFace Dataset<br/>load_dataset()"]
        Tokenization["Tokenization<br/>model.to_tokens()"]
        HFDataset --> Tokenization
    end
    
    subgraph "ActivationsStore Buffer Management"
        RefillBuffer["refill_buffer()<br/>Fetch store_batch_size_prompts"]
        ConcatBatch["concat_and_batch_sequences()<br/>Create context_size chunks"]
        ShuffleBuffer["shuffle_buffer()<br/>Mix n_batches_in_buffer"]
        GetBatch["get_batch()<br/>Return train_batch_size_tokens"]
        
        RefillBuffer --> ConcatBatch
        ConcatBatch --> ShuffleBuffer
        ShuffleBuffer --> GetBatch
    end
    
    subgraph "Model Forward Pass"
        HookedForward["model.run_with_hooks()<br/>Extract at hook_name"]
        ActScaling["ActivationScaler<br/>.scale() if normalize_activations"]
        HookedForward --> ActScaling
    end
    
    subgraph "SAETrainer Training Step"
        TrainStep["train_step()<br/>Single optimization step"]
        SAEForward["sae.forward_with_loss()<br/>Encode → Activate → Decode"]
        LossCompute["Compute losses<br/>MSE + Sparsity penalty"]
        Backward["loss.backward()<br/>optimizer.step()"]
        
        TrainStep --> SAEForward
        SAEForward --> LossCompute
        LossCompute --> Backward
    end
    
    subgraph "Monitoring"
        DeadFeatures["Dead Feature Detection<br/>Track activation frequency"]
        Resampling["Feature Resampling<br/>Reset dead features"]
        MetricsLog["Log Metrics<br/>L0, MSE, explained_variance"]
        
        Backward --> DeadFeatures
        DeadFeatures -.->|"if threshold reached"| Resampling
        Backward --> MetricsLog
    end
    
    Tokenization --> RefillBuffer
    ActScaling --> TrainStep
    GetBatch -.->|"yields batches"| HookedForward
    Backward -.->|"next batch"| GetBatch
    
    style TrainStep fill:#f9f9f9
    style SAEForward fill:#f9f9f9
```

**Data Flow Through Training Pipeline**

This diagram traces how data flows from raw datasets through tokenization, buffering, model forward passes, and into the SAE training loop. The `ActivationsStore` manages a large buffer (`n_batches_in_buffer`) that is shuffled to provide diverse training batches. Each batch flows through the model at the specified `hook_name`, gets optionally scaled, and enters `SAETrainer.train_step()` for optimization.

Sources: [sae_lens/training/activations_store.py:200-400](), [sae_lens/training/sae_trainer.py:150-300](), [sae_lens/training/activation_scaler.py:1-100]()

## Architecture Selection

SAELens supports multiple SAE architectures, each with different sparsity mechanisms. The architecture is selected by providing the corresponding configuration class to the `sae` field of `LanguageModelSAERunnerConfig`.

| Architecture | Config Class | Sparsity Mechanism | Key Parameters | State-of-the-Art |
|--------------|--------------|-------------------|----------------|-----------------|
| **BatchTopK** | `BatchTopKTrainingSAEConfig` | Fixed mean L0 across batch | `k` (active features per sample) | ✅ Yes |
| **JumpReLU** | `JumpReLUTrainingSAEConfig` | Learned thresholds with L0 penalty | `l0_coefficient`, `jumprelu_bandwidth`, `jumprelu_init_threshold` | ✅ Yes |
| **Standard L1** | `StandardTrainingSAEConfig` | L1 penalty on activations | `l1_coefficient`, `lp_norm` | ❌ Legacy |
| **MatryoshkaBatchTopK** | `MatryoshkaBatchTopKTrainingSAEConfig` | Nested reconstruction at multiple widths | `k`, `matryoshka_widths` | ✅ Yes (advanced) |
| **TopK** | `TopKTrainingSAEConfig` | Fixed L0 per sample | `k` | ❌ Legacy |
| **Gated** | `GatedTrainingSAEConfig` | Separate gating and magnitude | `l1_coefficient` | ❌ Legacy |
| **MatchingPursuit** | `MatchingPursuitTrainingSAEConfig` | Serial feature selection | `residual_threshold`, `max_iterations` | ⚠️ Research |

**Recommended Architectures**: For most use cases, start with **BatchTopK** (easiest to train) or **JumpReLU** (potentially superior but requires more tuning). Both are current state-of-the-art.

Sources: [sae_lens/__init__.py:127-153](), [docs/training_saes.md:111-357](), [sae_lens/saes/]()

## Basic Training Example

Here is a minimal training example using the recommended BatchTopK architecture:

```python
import torch
from sae_lens import (
    LanguageModelSAERunnerConfig,
    LanguageModelSAETrainingRunner,
    BatchTopKTrainingSAEConfig,
    LoggingConfig,
)

device = "cuda" if torch.cuda.is_available() else "cpu"

# Configure training run
cfg = LanguageModelSAERunnerConfig(
    # Model and hook point
    model_name="tiny-stories-1L-21M",
    hook_name="blocks.0.hook_mlp_out",
    
    # Dataset
    dataset_path="apollo-research/roneneldan-TinyStories-tokenizer-gpt2",
    is_dataset_tokenized=True,
    streaming=True,
    
    # SAE architecture (BatchTopK)
    sae=BatchTopKTrainingSAEConfig(
        d_in=1024,  # Must match hook point dimension
        d_sae=16 * 1024,  # SAE hidden dimension
        k=100,  # Number of active features
        normalize_activations="expected_average_only_in",
    ),
    
    # Training parameters
    lr=5e-5,
    train_batch_size_tokens=4096,
    training_tokens=100_000_000,
    
    # Activation store
    context_size=256,
    n_batches_in_buffer=64,
    store_batch_size_prompts=16,
    
    # Logging
    logger=LoggingConfig(
        log_to_wandb=True,
        wandb_project="my_sae_training",
    ),
    
    # Misc
    device=device,
    seed=42,
)

# Run training
runner = LanguageModelSAETrainingRunner(cfg)
trained_sae = runner.run()
```

The `runner.run()` method returns the trained inference SAE, which is also automatically saved to disk.

Sources: [docs/training_saes.md:40-107](), [tutorials/training_a_sparse_autoencoder.ipynb]()

## Training Lifecycle

```mermaid
graph TB
    subgraph "Initialization Phase"
        LoadModel["Load Model<br/>load_model(cfg)"]
        CreateStore["Create ActivationsStore<br/>ActivationsStore.from_config()"]
        InitSAE["Initialize TrainingSAE<br/>TrainingSAEConfig.to_sae()"]
        SetupOptim["Setup Optimizer<br/>Adam with lr schedule"]
        
        LoadModel --> CreateStore
        CreateStore --> InitSAE
        InitSAE --> SetupOptim
    end
    
    subgraph "Training Loop"
        FetchBatch["Fetch Activation Batch<br/>activation_store.get_batch()"]
        TrainStep["Training Step<br/>trainer.train_step()"]
        UpdateMetrics["Update Metrics<br/>L0, loss, lr"]
        LogWandB["Log to WandB<br/>if step % wandb_log_frequency"]
        CheckDead["Check Dead Features<br/>if step % dead_feature_window"]
        SaveCheckpoint["Save Checkpoint<br/>if step at checkpoint interval"]
        
        FetchBatch --> TrainStep
        TrainStep --> UpdateMetrics
        UpdateMetrics --> LogWandB
        UpdateMetrics --> CheckDead
        UpdateMetrics --> SaveCheckpoint
        SaveCheckpoint -.->|"continue"| FetchBatch
    end
    
    subgraph "Evaluation Phase"
        RunEvals["Run Evaluations<br/>run_evals() if eval_every_n_wandb_logs"]
        ComputeMetrics["Compute Metrics<br/>explained_variance, L0, CE loss"]
        LogEvalResults["Log Eval Results<br/>to WandB"]
        
        LogWandB -.->|"if eval interval"| RunEvals
        RunEvals --> ComputeMetrics
        ComputeMetrics --> LogEvalResults
        LogEvalResults -.->|"continue"| FetchBatch
    end
    
    subgraph "Finalization Phase"
        ConvertToInference["Convert to Inference SAE<br/>.save_inference_model()"]
        SaveLocal["Save to Disk<br/>checkpoint_path"]
        SaveWandB["Save to WandB<br/>as artifact"]
        UploadHF["Optional: Upload to HF<br/>upload_saes_to_huggingface()"]
        
        TrainStep -.->|"training_tokens reached"| ConvertToInference
        ConvertToInference --> SaveLocal
        ConvertToInference --> SaveWandB
        SaveLocal -.->|"manual step"| UploadHF
    end
    
    style FetchBatch fill:#f9f9f9
    style TrainStep fill:#f9f9f9
    style RunEvals fill:#f9f9f9
```

**Complete Training Lifecycle**

Training proceeds through initialization (model loading, SAE creation, optimizer setup), a training loop (batch fetching, optimization steps, metric logging, checkpointing), periodic evaluation phases, and finalization (conversion to inference format, saving). The `LanguageModelSAETrainingRunner.run()` method orchestrates this entire lifecycle.

Sources: [sae_lens/llm_sae_training_runner.py:100-500](), [sae_lens/training/sae_trainer.py:50-400]()

## Key Training Decisions

When setting up SAE training, you need to make several key decisions:

### Architecture Choice

Choose based on your goals:
- **BatchTopK**: Easiest to train, structurally enforces sparsity via `k` parameter. Converts to JumpReLU for inference.
- **JumpReLU**: Potentially superior performance but requires tuning `l0_coefficient`, `jumprelu_bandwidth`, and optionally `pre_act_loss_coefficient`.
- **MatryoshkaBatchTopK**: Best performance possible but slower to train and requires careful tuning of `matryoshka_widths`.

For details on each architecture, see [SAE Architectures](#3).

### Sparsity Control

Each architecture controls sparsity differently:

| Architecture | Sparsity Parameter | How It Works |
|--------------|-------------------|--------------|
| BatchTopK | `k` | Keeps top-k features active, averaged across batch |
| JumpReLU | `l0_coefficient` | Penalizes number of active features, learned thresholds |
| Standard/Gated | `l1_coefficient` | Penalizes activation magnitudes with L1 norm |
| TopK | `k` | Keeps top-k features active per sample |
| MatryoshkaBatchTopK | `k`, `matryoshka_widths` | BatchTopK with nested reconstruction levels |

Sources: [docs/training_saes.md:31-36](), [sae_lens/saes/]()

### Hook Point Selection

The `hook_name` parameter specifies where to extract activations. Common choices:

- **Residual stream**: `blocks.{layer}.hook_resid_pre` or `blocks.{layer}.hook_resid_post`
- **MLP output**: `blocks.{layer}.hook_mlp_out`
- **Attention output**: `blocks.{layer}.attn.hook_result`
- **MLP activations**: `blocks.{layer}.hook_mlp_act`

The `d_in` parameter in the SAE config must match the dimensionality of the chosen hook point.

For TransformerLens hook point details, see [Hook Points](#7.4). For using non-TransformerLens models, see [HuggingFace Models](#7.2).

Sources: [docs/training_saes.md:19-19](), [sae_lens/config.py:50-100]()

### Dataset and Context Size

- **dataset_path**: Huggingface dataset identifier. For best results, use large, diverse datasets.
- **is_dataset_tokenized**: Set to `True` if dataset is pre-tokenized, `False` otherwise.
- **streaming**: Set to `True` to stream from Huggingface without downloading entire dataset.
- **context_size**: Sequence length for each sample. Larger contexts improve SAE quality but increase memory usage.

For pre-tokenizing datasets, see [Data Preparation](#4.3).

Sources: [docs/training_saes.md:417-423](), [sae_lens/config.py:100-150]()

### Training Scale

Key parameters for training scale:

- **training_tokens**: Total tokens to train on. Real SAEs typically need 100M+ tokens, often 1B+.
- **train_batch_size_tokens**: Batch size in tokens (not sequences). Adjust to saturate GPU.
- **n_batches_in_buffer**: Number of batches buffered in `ActivationsStore`. Larger buffers improve diversity but use more memory.
- **store_batch_size_prompts**: Number of sequences to fetch per model forward pass. Adjust based on GPU memory.

For hyperparameter details, see [Training Hyperparameters](#4.6).

Sources: [docs/training_saes.md:22-25](), [sae_lens/config.py:150-200]()

### Learning Rate Schedule

- **lr**: Base learning rate. Typical values: 3e-4 to 1e-4 for standard training.
- **lr_warm_up_steps**: Steps to linearly increase LR from 0 to `lr`.
- **lr_decay_steps**: Steps to linearly decay LR to 0. Often set to final 20% of training.
- **lr_scheduler_name**: Scheduler type (`"constant"`, `"cosineannealing"`, etc.)

Sparsity penalties also support warmup:
- **l1_warm_up_steps**: Gradually increase L1/L0 penalty to avoid dead features early in training.

For scheduling details, see [Training Hyperparameters](#4.6).

Sources: [docs/training_saes.md:404-410](), [sae_lens/config.py:200-250]()

### Normalization Strategy

The `normalize_activations` parameter controls how activations are scaled before entering the SAE:

- `"expected_average_only_in"`: Scale by expected average norm (recommended for JumpReLU with Anthropic's setup)
- `"none"`: No normalization
- Other strategies available, see `ActivationScaler` for details

This affects the scale of losses and sparsity penalties, so architecture recommendations may specify preferred normalization.

Sources: [docs/training_saes.md:36-37](), [sae_lens/training/activation_scaler.py:1-100]()

## Command-Line Interface

Training can also be launched via CLI:

```bash
python -m sae_lens.llm_sae_training_runner \
    --model_name "gpt2-small" \
    --hook_name "blocks.8.hook_resid_pre" \
    --dataset_path "Skylion007/openwebtext" \
    --architecture "batchtopk" \
    --d_in 768 \
    --d_sae 24576 \
    --k 100 \
    --lr 3e-4 \
    --training_tokens 100000000 \
    --train_batch_size_tokens 4096
```

All `LanguageModelSAERunnerConfig` parameters can be specified with `--` prefix. For architecture-specific parameters (like `k`, `l1_coefficient`, etc.), use the `--architecture` flag to specify which SAE type, then provide the relevant parameters.

Sources: [docs/training_saes.md:359-365](), [sae_lens/llm_sae_training_runner.py:1-50]()

## Monitoring Training

Training progress is monitored via Weights & Biases (WandB) when `log_to_wandb=True`. Key metrics include:

| Metric | Description | Desired Trend |
|--------|-------------|---------------|
| `losses/overall_loss` | Total loss (reconstruction + sparsity) | Decrease |
| `metrics/l0` | Average number of active features | Stable at target |
| `metrics/explained_variance` | Variance explained by reconstruction | Increase |
| `metrics/mse_loss` | Mean squared reconstruction error | Decrease |
| `sparsity/mean_log10_feature_sparsity` | Feature activation frequency | Monitor for dead features |
| `sparsity/l1_norm` | Average L1 norm of feature activations | Stable |
| `sparsity/dead_features` | Number of features that never activate | Decrease via resampling |

For evaluation and metrics details, see [Evaluation and Analysis](#5).

Sources: [docs/training_saes.md:367-373](), [sae_lens/training/sae_trainer.py:200-300]()

## Next Steps

After completing training:

1. **Evaluate quality**: Use `run_evals()` to compute comprehensive metrics. See [Running Evaluations](#5.2).
2. **Analyze features**: Examine what learned features represent. See [Feature Interpretation](#5.3).
3. **Share your SAE**: Upload to Huggingface for others to use. See [Uploading Your SAEs](#9.3).
4. **Resume training**: Continue training from a checkpoint if needed. See [Checkpointing and Resumption](#4.7).

For production deployment, the trained SAE is automatically converted to an inference-optimized format and can be loaded via `SAE.from_pretrained()` or `SAE.load_from_disk()`. See [Loading Pretrained SAEs](#2.2).

Sources: [sae_lens/training/upload_saes_to_huggingface.py:1-100](), [docs/training_saes.md:375-453]()

---

