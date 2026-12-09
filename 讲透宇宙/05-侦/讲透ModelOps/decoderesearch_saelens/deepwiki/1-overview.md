<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 1 Overview · fetched 2026-11-28 -->

# Overview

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



SAE Lens is a Python library for training and analyzing Sparse Autoencoders (SAEs) on neural networks, with a focus on mechanistic interpretability research. The library provides tools for training SAEs from scratch, loading pretrained SAEs, and conducting feature-level analysis to understand the internal representations of language models.

For an introduction to the concept of Sparse Autoencoders and their role in interpretability, see [What are Sparse Autoencoders](#1.1). For detailed information about the system's architecture and components, see [System Architecture](#1.2).

**Sources:** [README.md:1-61](), [docs/index.md:1-94](), [pyproject.toml:1-18]()

## Core Capabilities

SAE Lens provides three primary capabilities:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Training SAEs** | Train SAEs on language model activations with multiple architecture variants | `LanguageModelSAETrainingRunner`, `SAETrainer`, `ActivationsStore` |
| **Loading Pretrained SAEs** | Load and use SAEs from HuggingFace Hub or local disk | `SAE.from_pretrained()`, `SAE.load_from_disk()` |
| **Analysis & Evaluation** | Analyze learned features, compute metrics, generate visualizations | `run_evals()`, `HookedSAETransformer`, Neuronpedia integration |

**Sources:** [sae_lens/__init__.py:1-154](), [README.md:11-22]()

## Primary Use Cases

### Use Case 1: Loading and Analyzing Pretrained SAEs

```python
from sae_lens import SAE

# Load a pretrained SAE from HuggingFace
sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda"
)

# Use the SAE for feature extraction
feature_acts = sae.encode(activations)
reconstructed = sae.decode(feature_acts)
```

This is the most common use case for researchers who want to analyze existing SAEs without training their own.

### Use Case 2: Training New SAEs

```python
from sae_lens import (
    LanguageModelSAERunnerConfig,
    LanguageModelSAETrainingRunner,
    StandardTrainingSAEConfig
)

cfg = LanguageModelSAERunnerConfig(
    model_name="gpt2-small",
    hook_name="blocks.8.hook_resid_pre",
    sae=StandardTrainingSAEConfig(
        d_in=768,
        d_sae=12288,
        l1_coefficient=5.0,
    ),
    training_tokens=100_000_000,
    # ... other training parameters
)

sae = LanguageModelSAETrainingRunner(cfg).run()
```

Researchers use this to train custom SAEs on specific models and layers.

### Use Case 3: Evaluating SAE Quality

```python
from sae_lens import run_evals

results = run_evals(
    sae=sae,
    activation_store=activation_store,
    model=model,
    n_eval_batches=10
)
# Results include L0, MSE, explained variance, etc.
```

This allows researchers to quantitatively assess SAE performance and compare different training configurations.

**Sources:** [docs/index.md:24-62](), [docs/training_saes.md:1-467]()

## System Components Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        PythonAPI["Python API<br/>import sae_lens"]
        CLI["CLI<br/>python -m sae_lens.llm_sae_training_runner"]
        Notebooks["Jupyter Notebooks<br/>tutorials/"]
    end
    
    subgraph "Core SAE Classes"
        SAEBase["SAE<br/>(Abstract Base)"]
        StandardSAE["StandardSAE"]
        GatedSAE["GatedSAE"]
        TopKSAE["TopKSAE"]
        JumpReLUSAE["JumpReLUSAE"]
        TrainingSAE["TrainingSAE variants"]
    end
    
    subgraph "Training System"
        Runner["LanguageModelSAETrainingRunner<br/>sae_lens.llm_sae_training_runner"]
        Trainer["SAETrainer<br/>sae_lens.training.sae_trainer"]
        ActStore["ActivationsStore<br/>sae_lens.training.activations_store"]
        Configs["Config Classes<br/>LanguageModelSAERunnerConfig"]
    end
    
    subgraph "Model Integration"
        TLens["TransformerLens<br/>HookedTransformer"]
        HFProxy["HookedProxyLM<br/>Wraps HF AutoModelForCausalLM"]
        LoadModel["load_model()<br/>sae_lens.load_model"]
    end
    
    subgraph "Evaluation & Analysis"
        RunEvals["run_evals()<br/>sae_lens.evals"]
        HookedSAETransformer["HookedSAETransformer<br/>sae_lens.analysis"]
        Neuronpedia["Neuronpedia Integration<br/>sae_lens.neuronpedia"]
    end
    
    subgraph "Persistence"
        Disk["Local Disk<br/>checkpoints/"]
        HFHub["HuggingFace Hub<br/>SAE.from_pretrained()"]
        WandB["Weights & Biases<br/>Experiment tracking"]
    end
    
    PythonAPI --> SAEBase
    CLI --> Runner
    Notebooks --> SAEBase
    Notebooks --> Runner
    
    SAEBase --> StandardSAE
    SAEBase --> GatedSAE
    SAEBase --> TopKSAE
    SAEBase --> JumpReLUSAE
    
    Runner --> Trainer
    Runner --> ActStore
    Runner --> Configs
    Trainer --> TrainingSAE
    
    ActStore --> LoadModel
    LoadModel --> TLens
    LoadModel --> HFProxy
    
    SAEBase --> RunEvals
    SAEBase --> HookedSAETransformer
    SAEBase --> Neuronpedia
    
    Runner --> Disk
    Runner --> WandB
    SAEBase --> HFHub
```

**SAE Lens System Architecture - Code Entity View**

This diagram maps the major system components to their corresponding code entities. The system is organized into layers:
- **User Interfaces**: Entry points for interacting with the library
- **Core SAE Classes**: The SAE architecture implementations
- **Training System**: Components for training SAEs on model activations
- **Model Integration**: Adapters for different model frameworks
- **Evaluation & Analysis**: Tools for assessing and analyzing SAEs
- **Persistence**: Storage and sharing mechanisms

**Sources:** [sae_lens/__init__.py:1-154](), [sae_lens/llm_sae_training_runner.py]()

## SAE Architecture Variants

SAE Lens supports multiple SAE architectures, each with different sparsity mechanisms:

| Architecture | Class Name | Sparsity Mechanism | Key Parameters | Status |
|--------------|------------|-------------------|----------------|---------|
| Standard | `StandardSAE` | L1 penalty on activations | `l1_coefficient` | Legacy but stable |
| Gated | `GatedSAE` | Separate gating network | `l1_coefficient` | Legacy |
| TopK | `TopKSAE` | Fixed k per sample | `k` | Legacy |
| BatchTopK | Trains as `BatchTopKTrainingSAE` | Fixed k averaged over batch | `k` | State-of-the-art |
| JumpReLU | `JumpReLUSAE` | Learned thresholds | `l0_coefficient`, `jumprelu_bandwidth` | State-of-the-art |
| Matryoshka | `MatryoshkaBatchTopKTrainingSAE` | Nested reconstruction | `k`, `matryoshka_widths` | State-of-the-art |
| Matching Pursuit | `MatchingPursuitSAE` | Serial feature selection | `residual_threshold`, `max_iterations` | Research |

All architecture variants inherit from the base `SAE` class and implement a common interface for encoding and decoding.

**Sources:** [sae_lens/__init__.py:8-47](), [sae_lens/saes/](), [docs/training_saes.md:111-357]()

## Configuration System

```mermaid
graph LR
    subgraph "Training Configuration"
        RunnerConfig["LanguageModelSAERunnerConfig<br/>Model, dataset, training params"]
        SAEConfig["Architecture-specific config<br/>StandardTrainingSAEConfig<br/>TopKTrainingSAEConfig<br/>JumpReLUTrainingSAEConfig<br/>etc."]
        LogConfig["LoggingConfig<br/>WandB settings"]
        
        RunnerConfig -->|"cfg.sae"| SAEConfig
        RunnerConfig -->|"cfg.logger"| LogConfig
    end
    
    subgraph "Inference Configuration"
        SAEInfConfig["SAEConfig<br/>Architecture-specific"]
        SAEMetadata["SAEMetadata<br/>Non-essential metadata"]
        
        SAEInfConfig -->|"cfg.metadata"| SAEMetadata
    end
    
    subgraph "Registry System"
        Registry["SAE Registry<br/>sae_lens.registry"]
        RegClass["register_sae_class()<br/>Maps architecture names to classes"]
        
        Registry --> RegClass
    end
    
    SAEConfig -->|"Saves as"| SAEInfConfig
    Registry --> SAEInfConfig
```

**Configuration Architecture**

The configuration system uses a nested structure:
- `LanguageModelSAERunnerConfig` holds training-level settings (model, dataset, learning rate)
- Architecture-specific configs (e.g., `StandardTrainingSAEConfig`) nest within `cfg.sae`
- `LoggingConfig` nests within `cfg.logger`
- After training, SAEs save with an inference-focused config containing only essential parameters

**Sources:** [sae_lens/config.py](), [sae_lens/saes/config.py](), [docs/migrating.md:22-64]()

## Data Flow Through the System

```mermaid
graph TB
    HFDataset["HuggingFace Dataset<br/>dataset_path"]
    
    Tokenizer["Tokenization<br/>model.to_tokens()"]
    
    ActStore["ActivationsStore<br/>Buffers and streams activations"]
    
    Model["Language Model<br/>HookedTransformer or HookedProxyLM"]
    
    Hook["Hook Point Extraction<br/>e.g., blocks.8.hook_resid_pre"]
    
    Scaler["ActivationScaler<br/>normalize_activations"]
    
    TrainingSAE["TrainingSAE<br/>encode() / decode()"]
    
    Loss["Loss Computation<br/>MSE + sparsity penalty"]
    
    Optimizer["Optimizer Step<br/>Adam with LR schedule"]
    
    DeadCheck["Dead Feature Handling<br/>Resampling"]
    
    Checkpoint["Checkpointing<br/>Save to disk/WandB"]
    
    HFDataset --> Tokenizer
    Tokenizer --> ActStore
    ActStore --> Model
    Model --> Hook
    Hook --> ActStore
    ActStore --> Scaler
    Scaler --> TrainingSAE
    TrainingSAE --> Loss
    Loss --> Optimizer
    Optimizer --> DeadCheck
    DeadCheck --> Checkpoint
    Checkpoint -.->|Resume| ActStore
```

**Training Data Flow**

Data flows from HuggingFace datasets through tokenization, model forward passes, and into the SAE training loop. The `ActivationsStore` is the central component that manages buffering, shuffling, and streaming of activations to ensure efficient training.

**Sources:** [sae_lens/training/activations_store.py](), [sae_lens/training/sae_trainer.py](), [sae_lens/llm_sae_training_runner.py]()

## Integration with the ML Ecosystem

SAE Lens integrates with several key tools in the machine learning ecosystem:

| Integration | Purpose | Key Classes/Functions |
|-------------|---------|----------------------|
| **TransformerLens** | Native model support with activation hooks | `HookedTransformer`, `load_model()` |
| **HuggingFace Transformers** | Support for arbitrary AutoModelForCausalLM | `HookedProxyLM` wrapper |
| **HuggingFace Hub** | Model hosting and sharing | `SAE.from_pretrained()`, `upload_saes_to_huggingface()` |
| **HuggingFace Datasets** | Training data streaming | `ActivationsStore` with `streaming=True` |
| **Weights & Biases** | Experiment tracking and metrics | `LoggingConfig`, automatic logging in training |
| **Neuronpedia** | Feature visualization and dashboards | Neuronpedia integration module |

The library is designed to work seamlessly with TransformerLens as the primary interface, but can wrap any HuggingFace model via `HookedProxyLM` when needed.

**Sources:** [sae_lens/load_model.py](), [sae_lens/training/upload_saes_to_huggingface.py](), [docs/training_saes.md:413-414]()

## Entry Points and Key APIs

### Loading SAEs

```python
# From HuggingFace Hub (pretrained)
from sae_lens import SAE
sae = SAE.from_pretrained(release="...", sae_id="...")

# From local disk
sae = SAE.load_from_disk(path="...")
```

**Code:** [sae_lens/saes/sae.py](), [sae_lens/loading/pretrained_sae_loaders.py]()

### Training SAEs

```python
# Programmatic training
from sae_lens import LanguageModelSAETrainingRunner
runner = LanguageModelSAETrainingRunner(cfg)
sae = runner.run()

# CLI training
# python -m sae_lens.llm_sae_training_runner --config args...
```

**Code:** [sae_lens/llm_sae_training_runner.py]()

### Evaluating SAEs

```python
# Run comprehensive evaluation
from sae_lens import run_evals
metrics = run_evals(sae=sae, activation_store=store, model=model)
```

**Code:** [sae_lens/evals.py]()

### Data Preparation

```python
# Pretokenize datasets
from sae_lens import PretokenizeRunner, PretokenizeRunnerConfig
runner = PretokenizeRunner(cfg)
dataset = runner.run()

# Cache activations
from sae_lens import CacheActivationsRunner, CacheActivationsRunnerConfig
runner = CacheActivationsRunner(cfg)
runner.run()
```

**Code:** [sae_lens/pretokenize_runner.py](), [sae_lens/cache_activations_runner.py]()

**Sources:** [sae_lens/__init__.py:68-124](), [docs/index.md:32-62]()

## Project Structure

The codebase is organized into the following main modules:

```
sae_lens/
├── saes/              # SAE architecture implementations
│   ├── sae.py        # Base SAE class
│   ├── standard_sae.py
│   ├── gated_sae.py
│   ├── topk_sae.py
│   ├── jumprelu_sae.py
│   └── ...
├── training/          # Training infrastructure
│   ├── sae_trainer.py
│   ├── activations_store.py
│   ├── activation_scaler.py
│   └── ...
├── loading/           # Pretrained model loaders
│   └── pretrained_sae_loaders.py
├── analysis/          # Analysis tools
│   └── hooked_sae_transformer.py
├── config.py          # Configuration classes
├── evals.py          # Evaluation functions
├── llm_sae_training_runner.py  # Main training runner
├── load_model.py     # Model loading utilities
└── registry.py       # Architecture registry
```

**Sources:** [sae_lens/__init__.py:1-154]()

## Version and Maintenance

SAE Lens is actively maintained and follows semantic versioning. The current version is defined in [sae_lens/__init__.py:2]() and [pyproject.toml:3](). 

**Current Version:** 6.26.2

The library is maintained by Joseph Bloom, Curt Tigges, Anthony Duong, and David Chanin, with contributions from the broader mechanistic interpretability research community.

**Sources:** [README.md:25-26](), [pyproject.toml:1-10](), [CHANGELOG.md:1-1500]()

## Getting Started

For new users, we recommend:

1. **Installation**: See [Installation](#2.1) for setup instructions
2. **Quick Tutorial**: Follow the [Quick Tutorial](#2.3) to load and analyze your first SAE
3. **Training Guide**: Read [Training SAEs](#4) if you want to train your own SAEs
4. **Pretrained SAEs**: Browse available SAEs in the [Pretrained SAE Directory](#9)

For questions and support, join the [Open Source Mechanistic Interpretability Slack](https://join.slack.com/t/opensourcemechanistic/shared_invite/zt-375zalm04-GFd5tdBU1yLKlu_T_JSqZQ).

**Sources:** [README.md:45-48](), [docs/index.md:24-76](), [.github/ISSUE_TEMPLATE/question.md:1-12]()

---

