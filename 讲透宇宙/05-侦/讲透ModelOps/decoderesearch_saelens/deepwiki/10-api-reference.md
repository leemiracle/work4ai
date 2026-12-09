<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 10 API Reference · fetched 2026-11-28 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [sae_lens/__init__.py](sae_lens/__init__.py)
- [sae_lens/saes/gated_sae.py](sae_lens/saes/gated_sae.py)
- [sae_lens/saes/jumprelu_sae.py](sae_lens/saes/jumprelu_sae.py)
- [sae_lens/saes/sae.py](sae_lens/saes/sae.py)
- [sae_lens/saes/standard_sae.py](sae_lens/saes/standard_sae.py)
- [sae_lens/saes/topk_sae.py](sae_lens/saes/topk_sae.py)

</details>



This page provides comprehensive documentation of the SAE Lens public API. It covers the main classes, functions, and configuration objects that users interact with when working with Sparse Autoencoders.

For practical usage examples, see [Quick Tutorial](#2.3). For detailed guides on training SAEs, see [Training SAEs](#4). For evaluation workflows, see [Evaluation and Analysis](#5).

---

## SAE Class Hierarchy

SAE Lens provides a dual-hierarchy architecture with separate base classes for inference and training:

```mermaid
graph TB
    subgraph "Base Classes"
        SAE["SAE[T_SAE_CONFIG]<br/>Abstract base class<br/>sae.py:226-732"]
        SAEConfig["SAEConfig<br/>Abstract config base<br/>sae.py:148-195"]
        TrainingSAE["TrainingSAE[T_TRAINING_SAE_CONFIG]<br/>Abstract training base<br/>sae.py:753-1019"]
        TrainingSAEConfig["TrainingSAEConfig<br/>Abstract training config<br/>sae.py:734-750"]
    end
    
    subgraph "Standard Architecture"
        StandardSAE["StandardSAE<br/>standard_sae.py:31-80"]
        StandardSAEConfig["StandardSAEConfig<br/>standard_sae.py:20-28"]
        StandardTrainingSAE["StandardTrainingSAE<br/>standard_sae.py:98-158"]
        StandardTrainingSAEConfig["StandardTrainingSAEConfig<br/>standard_sae.py:83-96"]
    end
    
    subgraph "Gated Architecture"
        GatedSAE["GatedSAE<br/>gated_sae.py:31-100"]
        GatedSAEConfig["GatedSAEConfig<br/>gated_sae.py:20-28"]
        GatedTrainingSAE["GatedTrainingSAE<br/>gated_sae.py:117-228"]
        GatedTrainingSAEConfig["GatedTrainingSAEConfig<br/>gated_sae.py:103-114"]
    end
    
    subgraph "TopK Architecture"
        TopKSAE["TopKSAE<br/>topk_sae.py:214-281"]
        TopKSAEConfig["TopKSAEConfig<br/>topk_sae.py:118-155"]
        TopKTrainingSAE["TopKTrainingSAE<br/>topk_sae.py:336-491"]
        TopKTrainingSAEConfig["TopKTrainingSAEConfig<br/>topk_sae.py:284-334"]
    end
    
    subgraph "JumpReLU Architecture"
        JumpReLUSAE["JumpReLUSAE<br/>jumprelu_sae.py:100-179"]
        JumpReLUSAEConfig["JumpReLUSAEConfig<br/>jumprelu_sae.py:89-97"]
        JumpReLUTrainingSAE["JumpReLUTrainingSAE<br/>jumprelu_sae.py:214-350"]
        JumpReLUTrainingSAEConfig["JumpReLUTrainingSAEConfig<br/>jumprelu_sae.py:182-212"]
    end
    
    SAE --> StandardSAE
    SAE --> GatedSAE
    SAE --> TopKSAE
    SAE --> JumpReLUSAE
    
    SAEConfig --> StandardSAEConfig
    SAEConfig --> GatedSAEConfig
    SAEConfig --> TopKSAEConfig
    SAEConfig --> JumpReLUSAEConfig
    
    TrainingSAE --> StandardTrainingSAE
    TrainingSAE --> GatedTrainingSAE
    TrainingSAE --> TopKTrainingSAE
    TrainingSAE --> JumpReLUTrainingSAE
    
    TrainingSAEConfig --> StandardTrainingSAEConfig
    TrainingSAEConfig --> GatedTrainingSAEConfig
    TrainingSAEConfig --> TopKTrainingSAEConfig
    TrainingSAEConfig --> JumpReLUTrainingSAEConfig
    
    StandardSAEConfig -.->|configures| StandardSAE
    StandardTrainingSAEConfig -.->|configures| StandardTrainingSAE
    GatedSAEConfig -.->|configures| GatedSAE
    GatedTrainingSAEConfig -.->|configures| GatedTrainingSAE
    TopKSAEConfig -.->|configures| TopKSAE
    TopKTrainingSAEConfig -.->|configures| TopKTrainingSAE
    JumpReLUSAEConfig -.->|configures| JumpReLUSAE
    JumpReLUTrainingSAEConfig -.->|configures| JumpReLUTrainingSAE
```

**Sources:** [sae_lens/saes/sae.py:148-1019](), [sae_lens/saes/standard_sae.py:20-158](), [sae_lens/saes/gated_sae.py:20-228](), [sae_lens/saes/topk_sae.py:118-491](), [sae_lens/saes/jumprelu_sae.py:89-350]()

---

## Base SAE Classes

### SAE

```python
class SAE(HookedRootModule, Generic[T_SAE_CONFIG], ABC)
```

Abstract base class for all SAE architectures used for inference. All architecture variants inherit from this class.

**Key Attributes:**
- `cfg: T_SAE_CONFIG` - Configuration object defining architecture parameters
- `W_enc: nn.Parameter` - Encoder weight matrix `[d_in, d_sae]`
- `W_dec: nn.Parameter` - Decoder weight matrix `[d_sae, d_in]`
- `b_dec: nn.Parameter` - Decoder bias vector `[d_in]`
- `dtype: torch.dtype` - Parameter data type
- `device: torch.device` - Device for parameters

**Key Methods:**

| Method | Description |
|--------|-------------|
| `encode(x: torch.Tensor) -> torch.Tensor` | Encode input to feature activations |
| `decode(feature_acts: torch.Tensor) -> torch.Tensor` | Decode features back to input space |
| `forward(x: torch.Tensor) -> torch.Tensor` | Full forward pass (encode + decode) |
| `fold_W_dec_norm() -> None` | Fold decoder norms into encoder weights |
| `save_model(path: str \| Path) -> tuple[Path, Path]` | Save weights and config to disk |
| `from_pretrained(release: str, sae_id: str, ...) -> SAE` | Load pretrained SAE from HuggingFace Hub |
| `load_from_disk(path: str \| Path, ...) -> SAE` | Load SAE from local disk |

**Sources:** [sae_lens/saes/sae.py:226-732]()

---

### TrainingSAE

```python
class TrainingSAE(SAE[T_TRAINING_SAE_CONFIG], ABC)
```

Abstract base class for SAE architectures during training. Extends `SAE` with training-specific functionality including loss calculation and coefficient scheduling.

**Additional Methods:**

| Method | Description |
|--------|-------------|
| `encode_with_hidden_pre(x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]` | Encode with pre-activation values for loss calculation |
| `training_forward_pass(step_input: TrainStepInput) -> TrainStepOutput` | Complete training forward pass with losses |
| `calculate_aux_loss(...) -> dict[str, torch.Tensor]` | Calculate architecture-specific auxiliary losses |
| `get_coefficients() -> dict[str, TrainCoefficientConfig \| float]` | Get loss coefficient configurations |
| `save_inference_model(path: str \| Path) -> tuple[Path, Path]` | Save as inference-only SAE |

**Sources:** [sae_lens/saes/sae.py:753-1019]()

---

## Configuration Classes

### SAEConfig

```python
@dataclass
class SAEConfig(ABC)
```

Base configuration dataclass for all SAE architectures.

**Core Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `d_in` | `int` | Required | Input dimension (activation dimensionality) |
| `d_sae` | `int` | Required | SAE latent dimension (number of features) |
| `dtype` | `str` | `"float32"` | Parameter data type |
| `device` | `str` | `"cpu"` | Device placement |
| `apply_b_dec_to_input` | `bool` | `True` | Whether to subtract decoder bias from input |
| `normalize_activations` | `Literal` | `"none"` | Normalization strategy: `"none"`, `"expected_average_only_in"`, `"layer_norm"` |
| `reshape_activations` | `Literal` | `"none"` | Reshaping strategy: `"none"`, `"hook_z"` |
| `metadata` | `SAEMetadata` | `SAEMetadata()` | Metadata (model name, hook name, etc.) |

**Methods:**
- `to_dict() -> dict[str, Any]` - Convert to dictionary
- `from_dict(config_dict: dict[str, Any]) -> T_SAE_CONFIG` - Create from dictionary
- `architecture() -> str` - Return architecture name (abstract classmethod)

**Sources:** [sae_lens/saes/sae.py:148-195]()

---

### TrainingSAEConfig

```python
@dataclass
class TrainingSAEConfig(SAEConfig, ABC)
```

Base configuration for training SAEs. Extends `SAEConfig` with training-specific parameters.

**Additional Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `decoder_init_norm` | `float \| None` | `0.1` | Norm for decoder weight initialization |

**Sources:** [sae_lens/saes/sae.py:734-750]()

---

### SAEMetadata

```python
class SAEMetadata
```

Flexible metadata container for SAE configuration. Behaves like a dictionary but with attribute-style access. Commonly used fields include:

| Field | Description |
|-------|-------------|
| `sae_lens_version` | SAE Lens version used to train the SAE |
| `model_name` | Name of the model the SAE was trained on |
| `hook_name` | Hook point in the model (e.g., `"blocks.0.hook_resid_pre"`) |
| `model_from_pretrained_kwargs` | Additional kwargs for loading the model |

**Sources:** [sae_lens/saes/sae.py:60-145]()

---

## Architecture-Specific Classes

### Standard SAE

Standard L1-penalized SAE with ReLU activation.

**Inference:**
- Class: `StandardSAE`
- Config: `StandardSAEConfig`
- Encoder: Linear transformation with bias
- Activation: ReLU
- Additional parameters: `b_enc: nn.Parameter`

**Training:**
- Class: `StandardTrainingSAE`
- Config: `StandardTrainingSAEConfig`
- Additional config fields:
  - `l1_coefficient: float = 1.0` - L1 penalty coefficient
  - `lp_norm: float = 1.0` - p-norm to use for sparsity penalty
  - `l1_warm_up_steps: int = 0` - Warm-up steps for L1 coefficient

**Sources:** [sae_lens/saes/standard_sae.py:20-166]()

---

### Gated SAE

SAE with separate gating and magnitude pathways.

**Inference:**
- Class: `GatedSAE`
- Config: `GatedSAEConfig`
- Encoder: Gated encoder with magnitude scaling
- Additional parameters:
  - `b_gate: nn.Parameter` - Gating bias
  - `b_mag: nn.Parameter` - Magnitude bias
  - `r_mag: nn.Parameter` - Magnitude scaling

**Training:**
- Class: `GatedTrainingSAE`
- Config: `GatedTrainingSAEConfig`
- Additional config fields:
  - `l1_coefficient: float = 1.0` - L1 penalty on gating activations
  - `l1_warm_up_steps: int = 0` - Warm-up steps

**Sources:** [sae_lens/saes/gated_sae.py:20-243]()

---

### TopK SAE

SAE that keeps only the top-k features active per sample.

**Inference:**
- Class: `TopKSAE`
- Config: `TopKSAEConfig`
- Activation: `TopK` - selects top-k features and applies ReLU
- Config fields:
  - `k: int = 100` - Number of top features to keep
  - `rescale_acts_by_decoder_norm: bool = False` - Whether to rescale by decoder norms

**Training:**
- Class: `TopKTrainingSAE`
- Config: `TopKTrainingSAEConfig`
- Additional config fields:
  - `use_sparse_activations: bool = False` - Use sparse tensor representations
  - `aux_loss_coefficient: float = 1.0` - Auxiliary loss for dead neurons
  - `rescale_acts_by_decoder_norm: bool = True` - Rescale by decoder norms during training

**Sources:** [sae_lens/saes/topk_sae.py:118-539]()

---

### JumpReLU SAE

SAE with learned per-feature thresholds.

**Inference:**
- Class: `JumpReLUSAE`
- Config: `JumpReLUSAEConfig`
- Activation: JumpReLU - applies threshold before ReLU
- Additional parameters:
  - `threshold: nn.Parameter` - Per-feature thresholds

**Training:**
- Class: `JumpReLUTrainingSAE`
- Config: `JumpReLUTrainingSAEConfig`
- Additional config fields:
  - `jumprelu_init_threshold: float = 0.01` - Initial threshold value
  - `jumprelu_bandwidth: float = 0.05` - Bandwidth for straight-through estimator
  - `jumprelu_sparsity_loss_mode: Literal["step", "tanh"] = "step"` - Sparsity loss mode
  - `l0_coefficient: float = 1.0` - L0 sparsity penalty
  - `l0_warm_up_steps: int = 0` - Warm-up steps
  - `pre_act_loss_coefficient: float | None = None` - Pre-activation loss (set to `3e-6` for Anthropic setup)
  - `jumprelu_tanh_scale: float = 4.0` - Scale for tanh sparsity loss

**Sources:** [sae_lens/saes/jumprelu_sae.py:89-368]()

---

## Training Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        LLMRunnerConfig["LanguageModelSAERunnerConfig<br/>Main training configuration<br/>config.py"]
        TrainingSAECfg["TrainingSAEConfig<br/>Architecture-specific config<br/>sae.py:734-750"]
        LoggingConfig["LoggingConfig<br/>Logging and checkpointing config<br/>config.py"]
    end
    
    subgraph "Training Orchestration"
        Runner["LanguageModelSAETrainingRunner<br/>Main training orchestrator<br/>llm_sae_training_runner.py"]
        Trainer["SAETrainer<br/>Training loop handler<br/>training/sae_trainer.py"]
    end
    
    subgraph "Data Pipeline"
        ActStore["ActivationsStore<br/>Manages activation buffering<br/>training/activations_store.py"]
        Scaler["ActivationScaler<br/>Handles normalization<br/>training/activation_scaler.py"]
    end
    
    subgraph "SAE Models"
        TrainingSAEInstance["TrainingSAE instance<br/>Architecture-specific training SAE"]
    end
    
    LLMRunnerConfig -->|contains| TrainingSAECfg
    LLMRunnerConfig -->|contains| LoggingConfig
    LLMRunnerConfig -->|configures| Runner
    
    Runner -->|creates| Trainer
    Runner -->|creates| ActStore
    Runner -->|creates| Scaler
    Runner -->|creates| TrainingSAEInstance
    
    Trainer -->|uses| TrainingSAEInstance
    Trainer -->|gets data from| ActStore
    Trainer -->|scales with| Scaler
    
    ActStore -->|streams activations to| Trainer
```

**Sources:** [sae_lens/llm_sae_training_runner.py](), [sae_lens/config.py](), [sae_lens/training/sae_trainer.py](), [sae_lens/training/activations_store.py]()

---

### LanguageModelSAERunnerConfig

```python
@dataclass
class LanguageModelSAERunnerConfig
```

Main configuration class for SAE training runs. Combines model settings, data settings, training hyperparameters, and logging configuration.

**Key Field Groups:**

**Model Configuration:**
- `model_name: str` - Name of the language model
- `model_from_pretrained_kwargs: dict[str, Any]` - Additional model loading kwargs
- `hook_name: str` - Hook point for extracting activations

**Data Configuration:**
- `dataset_path: str` - HuggingFace dataset path
- `streaming: bool` - Whether to stream the dataset
- `is_dataset_tokenized: bool` - Whether dataset is pre-tokenized
- `context_size: int` - Token sequence length
- `store_batch_size_prompts: int` - Batch size for activation collection

**Training Configuration:**
- `sae_cfg: TrainingSAEConfig` - SAE architecture configuration
- `n_batches_in_buffer: int` - Number of batches in activation buffer
- `training_tokens: int` - Total training tokens
- `lr: float` - Learning rate
- `lr_scheduler_name: str` - Learning rate scheduler

**Logging Configuration:**
- `logging_cfg: LoggingConfig` - Logging and checkpointing settings
- `wandb_project: str` - Weights & Biases project name
- `run_name: str` - Name for this training run

**Methods:**
- `from_dict(config_dict: dict[str, Any]) -> LanguageModelSAERunnerConfig` - Create from dictionary
- `total_training_steps() -> int` - Calculate total training steps

**Sources:** [sae_lens/config.py]()

---

### LanguageModelSAETrainingRunner

```python
class LanguageModelSAETrainingRunner
```

Main orchestrator for SAE training. Manages the complete training pipeline including data loading, model training, evaluation, and checkpointing.

**Initialization:**
```python
runner = LanguageModelSAETrainingRunner(cfg: LanguageModelSAERunnerConfig)
```

**Key Methods:**

| Method | Description |
|--------|-------------|
| `run() -> TrainingSAE` | Execute the complete training run |
| `load_checkpoint(checkpoint_path: str) -> dict` | Load training state from checkpoint |

**Workflow:**
1. Initializes language model and activation store
2. Creates training SAE from `sae_cfg`
3. Sets up optimizer and learning rate scheduler
4. Creates `SAETrainer` instance
5. Runs training via `trainer.fit()`
6. Saves checkpoints and final model
7. Optionally runs evaluation

**Sources:** [sae_lens/llm_sae_training_runner.py]()

---

### SAETrainer

```python
class SAETrainer
```

Handles the core training loop for SAEs. Manages gradient updates, loss computation, dead neuron detection, and metric logging.

**Key Responsibilities:**
- Execute training steps via `TrainingSAE.training_forward_pass()`
- Track and resample dead neurons
- Log metrics to Weights & Biases
- Save checkpoints periodically
- Run evaluations during training

**Sources:** [sae_lens/training/sae_trainer.py]()

---

### ActivationsStore

```python
class ActivationsStore
```

Manages streaming and buffering of model activations for SAE training.

**Key Attributes:**
- `model: HookedTransformer` - Source language model
- `dataset: Dataset` - Training dataset
- `hook_name: str` - Hook point for extraction
- `cached_activations_path: str | None` - Path to cached activations

**Key Methods:**

| Method | Description |
|--------|-------------|
| `next_batch() -> torch.Tensor` | Get next batch of activations |
| `get_batch_tokens() -> torch.Tensor` | Get next batch of tokens |
| `get_activations(batch_tokens: torch.Tensor) -> torch.Tensor` | Extract activations from tokens |
| `from_sae(model, sae, ...) -> ActivationsStore` | Create from existing SAE |

**Sources:** [sae_lens/training/activations_store.py]()

---

## Evaluation Functions

### run_evals

```python
def run_evals(
    sae: SAE,
    activation_store: ActivationsStore,
    model: HookedTransformer,
    n_eval_batches: int = 10,
    eval_batch_size_prompts: int = 8,
    ...
) -> dict[str, Any]
```

Comprehensive evaluation function that computes multiple metrics for an SAE.

**Computed Metrics:**

| Metric Category | Metrics |
|----------------|---------|
| Sparsity | `l0`, `l1_norm`, `l2_norm` |
| Reconstruction | `explained_variance`, `mse_loss`, `normalized_mse` |
| CE Loss | `ce_loss_without_sae`, `ce_loss_with_sae`, `ce_loss_with_ablation` |
| Feature Statistics | Feature-wise density, L2 norms |

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sae` | `SAE` | SAE to evaluate |
| `activation_store` | `ActivationsStore` | Source of evaluation data |
| `model` | `HookedTransformer` | Language model |
| `n_eval_batches` | `int` | Number of evaluation batches |
| `compute_kl` | `bool` | Whether to compute KL divergence |
| `compute_ce_loss` | `bool` | Whether to compute CE loss |

**Returns:** Dictionary with all computed metrics

**Sources:** [sae_lens/evals.py]()

---

## Model Loading

### Loading Pretrained SAEs

```mermaid
graph LR
    subgraph "User API"
        FromPretrained["SAE.from_pretrained()<br/>sae.py:566-593"]
        LoadFromDisk["SAE.load_from_disk()<br/>sae.py:529-563"]
    end
    
    subgraph "Loader Infrastructure"
        Directory["get_pretrained_saes_directory()<br/>Reads pretrained_saes.yaml"]
        Loaders["NAMED_PRETRAINED_SAE_LOADERS<br/>Architecture-specific loaders"]
    end
    
    subgraph "Loader Implementations"
        HFLoader["PretrainedSaeHuggingfaceLoader<br/>Load from HuggingFace Hub"]
        DiskLoader["PretrainedSaeDiskLoader<br/>Load from local disk"]
        CustomLoaders["Custom loaders for<br/>Gemma Scope, SAEBench, etc."]
    end
    
    FromPretrained -->|queries| Directory
    Directory -->|returns repo_id| FromPretrained
    FromPretrained -->|selects| Loaders
    Loaders -->|delegates to| HFLoader
    Loaders -->|delegates to| CustomLoaders
    
    LoadFromDisk -->|delegates to| DiskLoader
```

**Sources:** [sae_lens/saes/sae.py:529-709](), [sae_lens/loading/pretrained_sae_loaders.py](), [sae_lens/loading/pretrained_saes_directory.py]()

---

### SAE.from_pretrained()

```python
@classmethod
def from_pretrained(
    cls: type[T_SAE],
    release: str,
    sae_id: str,
    device: str = "cpu",
    dtype: str = "float32",
    force_download: bool = False,
    converter: PretrainedSaeHuggingfaceLoader | None = None,
) -> T_SAE
```

Load a pretrained SAE from HuggingFace Hub using the pretrained SAEs directory.

**Parameters:**

| Parameter | Description |
|-----------|-------------|
| `release` | Release name (e.g., `"sae_bench_pythia70m_sweep_standard_ctx128_0712"`) |
| `sae_id` | SAE identifier within the release (e.g., `"blocks.4.hook_resid_pre__trainer_10"`) |
| `device` | Device to load SAE on |
| `dtype` | Data type for parameters |
| `force_download` | Force re-download from HuggingFace |
| `converter` | Custom loader (auto-detected if None) |

**Example:**
```python
from sae_lens import SAE

sae = SAE.from_pretrained(
    release="sae_bench_pythia70m_sweep_standard_ctx128_0712",
    sae_id="blocks.4.hook_resid_pre__trainer_10",
    device="cuda"
)
```

**Sources:** [sae_lens/saes/sae.py:566-593]()

---

### SAE.load_from_disk()

```python
@classmethod
def load_from_disk(
    cls: type[T_SAE],
    path: str | Path,
    device: str = "cpu",
    dtype: str | None = None,
    converter: PretrainedSaeDiskLoader = sae_lens_disk_loader,
) -> T_SAE
```

Load an SAE from a local directory containing weights and config.

**Parameters:**

| Parameter | Description |
|-----------|-------------|
| `path` | Path to directory with `sae_weights.safetensors` and `sae_cfg.json` |
| `device` | Device to load SAE on |
| `dtype` | Data type (defaults to value in config) |
| `converter` | Loader for handling different save formats |

**Sources:** [sae_lens/saes/sae.py:529-563]()

---

## Pretrained SAE Loaders

### PretrainedSaeHuggingfaceLoader

```python
PretrainedSaeHuggingfaceLoader = Callable[
    [str, str, str, bool, dict[str, Any] | None],
    tuple[dict[str, Any], dict[str, torch.Tensor], torch.Tensor | None]
]
```

Function type for loading SAEs from HuggingFace Hub. Returns config dict, state dict, and optional log sparsities.

**Named Loaders:**

| Loader Name | Description |
|-------------|-------------|
| `"sae_lens"` | Standard SAE Lens format |
| `"gemma_scope"` | Google's Gemma Scope SAEs |
| `"gemma_scope_2"` | Gemma Scope 2 with transcoders |
| `"sae_bench_pythia70m_sweep"` | SAEBench Pythia sweeps |
| `"dictionary_learning"` | EleutherAI dictionary_learning library format |

**Sources:** [sae_lens/loading/pretrained_sae_loaders.py]()

---

### PretrainedSaeDiskLoader

```python
PretrainedSaeDiskLoader = Callable[
    [str | Path, str, dict[str, Any] | None],
    tuple[dict[str, Any], dict[str, torch.Tensor]]
]
```

Function type for loading SAEs from local disk. Returns config dict and state dict.

**Built-in Loaders:**
- `sae_lens_disk_loader` - Standard SAE Lens format from disk

**Sources:** [sae_lens/loading/pretrained_sae_loaders.py]()

---

## Additional Runners

### CacheActivationsRunner

```python
class CacheActivationsRunner
```

Pre-computes and caches model activations to disk for faster training.

**Configuration:**
```python
@dataclass
class CacheActivationsRunnerConfig
```

**Key Fields:**
- `model_name: str` - Model to extract activations from
- `hook_name: str` - Hook point
- `dataset_path: str` - Dataset for activation extraction
- `cached_activations_path: str` - Output path for cached activations
- `n_tokens_in_buffer: int` - Tokens per buffer file

**Usage:**
```python
from sae_lens import CacheActivationsRunner, CacheActivationsRunnerConfig

cfg = CacheActivationsRunnerConfig(
    model_name="gpt2",
    hook_name="blocks.0.hook_resid_pre",
    dataset_path="Skylion007/openwebtext",
    cached_activations_path="./cached_activations",
)
runner = CacheActivationsRunner(cfg)
runner.run()
```

**Sources:** [sae_lens/cache_activations_runner.py](), [sae_lens/config.py]()

---

### PretokenizeRunner

```python
def pretokenize_runner(cfg: PretokenizeRunnerConfig) -> None
```

Pre-tokenizes a dataset and saves it to disk for faster loading during training.

**Configuration:**
```python
@dataclass
class PretokenizeRunnerConfig
```

**Key Fields:**
- `tokenizer_name: str` - Tokenizer to use
- `dataset_path: str` - HuggingFace dataset path
- `split: str` - Dataset split (e.g., "train")
- `num_proc: int` - Number of preprocessing processes
- `save_path: str` - Output path

**Sources:** [sae_lens/pretokenize_runner.py](), [sae_lens/config.py]()

---

## Upload Utilities

### upload_saes_to_huggingface

```python
def upload_saes_to_huggingface(
    sae_paths: list[str],
    hf_repo_id: str,
    hf_token: str | None = None,
    sae_release: str | None = None,
) -> None
```

Upload trained SAEs to HuggingFace Hub for sharing.

**Parameters:**

| Parameter | Description |
|-----------|-------------|
| `sae_paths` | List of local paths to SAE directories |
| `hf_repo_id` | HuggingFace repository ID (e.g., `"username/repo-name"`) |
| `hf_token` | HuggingFace API token (uses `HF_TOKEN` env var if None) |
| `sae_release` | Optional release name/tag |

**Example:**
```python
from sae_lens import upload_saes_to_huggingface

upload_saes_to_huggingface(
    sae_paths=["./trained_saes/sae_1", "./trained_saes/sae_2"],
    hf_repo_id="myusername/my-saes",
    sae_release="v1.0"
)
```

**Sources:** [sae_lens/training/upload_saes_to_huggingface.py]()

---

## Registry System

```mermaid
graph TB
    subgraph "Registration"
        RegInf["register_sae_class()<br/>Maps architecture name to SAE class"]
        RegTrain["register_sae_training_class()<br/>Maps architecture name to TrainingSAE class"]
    end
    
    subgraph "Lookup"
        GetInf["get_sae_class()<br/>Returns SAE class and config class"]
        GetTrain["get_sae_training_class()<br/>Returns TrainingSAE class and config class"]
    end
    
    subgraph "Usage"
        FromDict["SAE.from_dict()<br/>Uses registry to instantiate correct class"]
        CreateTraining["Create TrainingSAE from config<br/>Uses registry for polymorphism"]
    end
    
    RegInf -->|populates| GetInf
    RegTrain -->|populates| GetTrain
    
    GetInf -->|used by| FromDict
    GetTrain -->|used by| CreateTraining
```

**Sources:** [sae_lens/registry.py](), [sae_lens/__init__.py:127-153]()

---

### register_sae_class

```python
def register_sae_class(
    architecture: str,
    sae_class: type[SAE],
    config_class: type[SAEConfig],
) -> None
```

Register an SAE architecture for inference. Called automatically for built-in architectures in `__init__.py`.

**Example:**
```python
from sae_lens import register_sae_class, SAE, SAEConfig

# Custom architecture
register_sae_class("custom", CustomSAE, CustomSAEConfig)
```

**Built-in Registrations:**
- `"standard"` → `StandardSAE`, `StandardSAEConfig`
- `"gated"` → `GatedSAE`, `GatedSAEConfig`
- `"topk"` → `TopKSAE`, `TopKSAEConfig`
- `"jumprelu"` → `JumpReLUSAE`, `JumpReLUSAEConfig`
- Plus transcoder and temporal variants

**Sources:** [sae_lens/registry.py](), [sae_lens/__init__.py:127-153]()

---

### register_sae_training_class

```python
def register_sae_training_class(
    architecture: str,
    training_sae_class: type[TrainingSAE],
    config_class: type[TrainingSAEConfig],
) -> None
```

Register a training SAE architecture. Maps architecture names to training classes.

**Sources:** [sae_lens/registry.py](), [sae_lens/__init__.py:128-153]()

---

## Data Structures

### TrainStepOutput

```python
@dataclass
class TrainStepOutput
```

Output from a single training step.

| Field | Type | Description |
|-------|------|-------------|
| `sae_in` | `torch.Tensor` | Input to SAE |
| `sae_out` | `torch.Tensor` | SAE reconstruction |
| `feature_acts` | `torch.Tensor` | Feature activations |
| `hidden_pre` | `torch.Tensor` | Pre-activation values |
| `loss` | `torch.Tensor` | Total loss (call `.backward()` on this) |
| `losses` | `dict[str, torch.Tensor]` | Individual loss components |
| `metrics` | `dict[str, torch.Tensor \| float \| int]` | Additional metrics |

**Sources:** [sae_lens/saes/sae.py:198-209]()

---

### TrainStepInput

```python
@dataclass
class TrainStepInput
```

Input to a training step.

| Field | Type | Description |
|-------|------|-------------|
| `sae_in` | `torch.Tensor` | Activations to train on |
| `coefficients` | `dict[str, float]` | Loss coefficients (with warm-up applied) |
| `dead_neuron_mask` | `torch.Tensor \| None` | Mask of dead neurons for resampling |
| `n_training_steps` | `int` | Current training step number |

**Sources:** [sae_lens/saes/sae.py:212-219]()

---

### TrainCoefficientConfig

```python
class TrainCoefficientConfig(NamedTuple)
```

Configuration for a loss coefficient with warm-up.

| Field | Type | Description |
|-------|------|-------------|
| `value` | `float` | Final coefficient value |
| `warm_up_steps` | `int` | Number of steps to linearly warm up from 0 to value |

**Sources:** [sae_lens/saes/sae.py:221-223]()

---

## Integration Classes

### HookedSAETransformer

```python
class HookedSAETransformer(HookedTransformer)
```

Extended `HookedTransformer` that can integrate SAEs into the forward pass for analysis and steering.

**Key Methods:**

| Method | Description |
|--------|-------------|
| `add_sae(sae: SAE) -> None` | Add SAE at its configured hook point |
| `reset_saes() -> None` | Remove all attached SAEs |
| `run_with_saes(*args, **kwargs)` | Run forward pass with SAEs active |

**Sources:** [sae_lens/analysis/hooked_sae_transformer.py]()

---

## Version Information

The current API version can be accessed via:

```python
import sae_lens
print(sae_lens.__version__)  # e.g., "6.26.2"
```

**Sources:** [sae_lens/__init__.py:2](), [pyproject.toml:3]()

---

