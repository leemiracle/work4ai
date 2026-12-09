<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 3 SAE Architectures · fetched 2026-11-28 -->

# SAE Architectures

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



This page provides a comprehensive guide to the Sparse Autoencoder (SAE) architectures supported by SAE Lens. It covers the base architecture classes, the specific SAE variants available, and how to select and configure different architectures for your use case.

For information about training SAEs, see [Training SAEs](#4). For loading pretrained SAEs, see [Loading Pretrained SAEs](#2.2). For details about specific architectures beyond what's covered here, see [Advanced Architectures](#3.6).

---

## Architecture Ecosystem Overview

SAE Lens implements a dual-hierarchy architecture system with separate class hierarchies for inference and training. All architectures inherit from common base classes and follow a consistent interface, while each variant implements specific activation functions and loss computation strategies.

### Architecture Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        SAEConfig["SAEConfig<br/>(abstract)"]
        TrainingSAEConfig["TrainingSAEConfig<br/>(abstract)"]
        SAE["SAE[T_SAE_CONFIG]<br/>(abstract)"]
        TrainingSAE["TrainingSAE[T_TRAINING_SAE_CONFIG]<br/>(abstract)"]
    end
    
    subgraph "Inference Architectures"
        StandardSAE["StandardSAE<br/>ReLU activation"]
        GatedSAE["GatedSAE<br/>Gated encoder"]
        TopKSAE["TopKSAE<br/>Top-k selection"]
        JumpReLUSAE["JumpReLUSAE<br/>Learned threshold"]
        TemporalSAE["TemporalSAE<br/>Temporal attention"]
        MatchingPursuitSAE["MatchingPursuitSAE<br/>Iterative selection"]
        Transcoder["Transcoder<br/>Cross-layer"]
    end
    
    subgraph "Training Architectures"
        StandardTrainingSAE["StandardTrainingSAE<br/>L1 penalty"]
        GatedTrainingSAE["GatedTrainingSAE<br/>Gated L1"]
        TopKTrainingSAE["TopKTrainingSAE<br/>Aux loss"]
        BatchTopKTrainingSAE["BatchTopKTrainingSAE<br/>Batch sparsity"]
        JumpReLUTrainingSAE["JumpReLUTrainingSAE<br/>L0 penalty"]
        MatchingPursuitTrainingSAE["MatchingPursuitTrainingSAE<br/>Iterative pursuit"]
        MatryoshkaBatchTopKTrainingSAE["MatryoshkaBatchTopKTrainingSAE<br/>Nested reconstruction"]
    end
    
    SAEConfig --> SAE
    TrainingSAEConfig --> TrainingSAE
    
    SAE --> StandardSAE
    SAE --> GatedSAE
    SAE --> TopKSAE
    SAE --> JumpReLUSAE
    SAE --> TemporalSAE
    SAE --> MatchingPursuitSAE
    SAE --> Transcoder
    
    TrainingSAE --> StandardTrainingSAE
    TrainingSAE --> GatedTrainingSAE
    TrainingSAE --> TopKTrainingSAE
    TrainingSAE --> BatchTopKTrainingSAE
    TrainingSAE --> JumpReLUTrainingSAE
    TrainingSAE --> MatchingPursuitTrainingSAE
    TrainingSAE --> MatryoshkaBatchTopKTrainingSAE
    
    StandardTrainingSAE -.->|"converts to"| StandardSAE
    GatedTrainingSAE -.->|"converts to"| GatedSAE
    TopKTrainingSAE -.->|"converts to"| TopKSAE
    BatchTopKTrainingSAE -.->|"converts to"| JumpReLUSAE
    JumpReLUTrainingSAE -.->|"converts to"| JumpReLUSAE
    MatchingPursuitTrainingSAE -.->|"converts to"| MatchingPursuitSAE
```

**Sources:** [sae_lens/__init__.py:8-154](), [sae_lens/saes/sae.py:148-228]()

### Architecture Registry System

The registry system enables polymorphic construction of SAE architectures using string identifiers. This allows configuration files and API calls to specify architectures by name.

```mermaid
graph LR
    subgraph "Registry Functions"
        register_sae_class["register_sae_class()<br/>sae_lens/registry.py"]
        register_sae_training_class["register_sae_training_class()<br/>sae_lens/registry.py"]
        get_sae_class["get_sae_class()<br/>sae_lens/registry.py"]
        get_sae_training_class["get_sae_training_class()<br/>sae_lens/registry.py"]
    end
    
    subgraph "Registration Example"
        register["register_sae_class(<br/>'standard',<br/>StandardSAE,<br/>StandardSAEConfig)"]
    end
    
    subgraph "Lookup"
        lookup["get_sae_class('standard')<br/>→ (StandardSAE, StandardSAEConfig)"]
    end
    
    register_sae_class --> register
    get_sae_class --> lookup
```

Architecture registration occurs at module initialization:

| Architecture String | Inference Class | Training Class | Config Classes |
|---------------------|----------------|----------------|----------------|
| `"standard"` | `StandardSAE` | `StandardTrainingSAE` | `StandardSAEConfig`, `StandardTrainingSAEConfig` |
| `"gated"` | `GatedSAE` | `GatedTrainingSAE` | `GatedSAEConfig`, `GatedTrainingSAEConfig` |
| `"topk"` | `TopKSAE` | `TopKTrainingSAE` | `TopKSAEConfig`, `TopKTrainingSAEConfig` |
| `"jumprelu"` | `JumpReLUSAE` | `JumpReLUTrainingSAE` | `JumpReLUSAEConfig`, `JumpReLUTrainingSAEConfig` |
| `"batchtopk"` | N/A | `BatchTopKTrainingSAE` | `BatchTopKTrainingSAEConfig` |
| `"matching_pursuit"` | `MatchingPursuitSAE` | `MatchingPursuitTrainingSAE` | `MatchingPursuitSAEConfig`, `MatchingPursuitTrainingSAEConfig` |
| `"temporal"` | `TemporalSAE` | N/A | `TemporalSAEConfig` |
| `"transcoder"` | `Transcoder` | N/A | `TranscoderConfig` |

**Sources:** [sae_lens/__init__.py:127-153](), [sae_lens/registry.py]()

---

## Base Architecture Classes

### SAE Base Class

`SAE` is the abstract base class for all inference SAE architectures. It inherits from `HookedRootModule` (TransformerLens) to support activation hooks.

```mermaid
graph TB
    subgraph "SAE Class Structure"
        SAE_class["SAE[T_SAE_CONFIG]<br/>sae_lens/saes/sae.py:226"]
        
        config["cfg: T_SAE_CONFIG"]
        weights_enc["W_enc: nn.Parameter"]
        weights_dec["W_dec: nn.Parameter"]
        bias_dec["b_dec: nn.Parameter"]
        
        init["initialize_weights()<br/>abstract"]
        encode["encode(x)<br/>→ feature_acts<br/>abstract"]
        decode["decode(feature_acts)<br/>→ reconstruction<br/>abstract"]
        forward["forward(x)<br/>→ output"]
        fold_norm["fold_W_dec_norm()"]
        
        hooks["Hooks:<br/>hook_sae_input<br/>hook_sae_acts_pre<br/>hook_sae_acts_post<br/>hook_sae_output<br/>hook_sae_recons<br/>hook_sae_error"]
    end
    
    SAE_class --> config
    SAE_class --> weights_enc
    SAE_class --> weights_dec
    SAE_class --> bias_dec
    SAE_class --> init
    SAE_class --> encode
    SAE_class --> decode
    SAE_class --> forward
    SAE_class --> fold_norm
    SAE_class --> hooks
```

**Key Methods:**

- `initialize_weights()`: Initialize model parameters (W_enc, W_dec, b_dec)
- `encode(x: torch.Tensor) -> torch.Tensor`: Map inputs to sparse feature activations
- `decode(feature_acts: torch.Tensor) -> torch.Tensor`: Reconstruct inputs from features
- `forward(x: torch.Tensor) -> torch.Tensor`: Complete forward pass (calls encode → decode)
- `fold_W_dec_norm()`: Fold decoder norms into encoder for efficiency
- `process_sae_in(sae_in: torch.Tensor) -> torch.Tensor`: Preprocess inputs (normalization, bias subtraction)

**Key Attributes:**

- `W_enc`: Encoder weight matrix `[d_in, d_sae]`
- `W_dec`: Decoder weight matrix `[d_sae, d_in]`
- `b_dec`: Decoder bias `[d_in]`
- `cfg`: Architecture-specific configuration object
- `dtype`: torch dtype for parameters
- `device`: torch device for parameters
- `use_error_term`: Whether to apply error correction

**Sources:** [sae_lens/saes/sae.py:226-446]()

### SAEConfig Base Class

`SAEConfig` is the abstract base configuration class defining common parameters for all SAE architectures.

**Common Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_in` | `int` | Required | Input dimension (activation dimensionality) |
| `d_sae` | `int` | Required | SAE latent dimension (number of features) |
| `dtype` | `str` | `"float32"` | Data type for parameters |
| `device` | `str` | `"cpu"` | Device for parameters |
| `apply_b_dec_to_input` | `bool` | `True` | Subtract decoder bias from input before encoding |
| `normalize_activations` | `Literal` | `"none"` | Normalization strategy: `"none"`, `"expected_average_only_in"`, `"layer_norm"` |
| `reshape_activations` | `Literal` | `"none"` | Reshape strategy: `"none"` or `"hook_z"` (for attention heads) |
| `metadata` | `SAEMetadata` | `SAEMetadata()` | Metadata about model, hook point, etc. |

**Sources:** [sae_lens/saes/sae.py:147-196]()

### TrainingSAE Base Class

`TrainingSAE` extends `SAE` with training-specific functionality including loss computation and coefficient scheduling.

```mermaid
graph TB
    subgraph "TrainingSAE Structure"
        TrainingSAE_class["TrainingSAE[T_TRAINING_SAE_CONFIG]<br/>sae_lens/saes/sae.py"]
        
        encode_hidden["encode_with_hidden_pre(x)<br/>→ (feature_acts, hidden_pre)<br/>abstract"]
        calc_aux["calculate_aux_loss()<br/>→ dict[str, Tensor]<br/>abstract"]
        train_forward["training_forward_pass()<br/>→ TrainStepOutput"]
        get_coef["get_coefficients()<br/>→ dict[str, float | TrainCoefficientConfig]<br/>abstract"]
        log_hist["log_histograms()<br/>→ dict[str, NDArray]"]
        save_inf["save_inference_model(path)"]
    end
    
    TrainingSAE_class --> encode_hidden
    TrainingSAE_class --> calc_aux
    TrainingSAE_class --> train_forward
    TrainingSAE_class --> get_coef
    TrainingSAE_class --> log_hist
    TrainingSAE_class --> save_inf
```

**Key Training Methods:**

- `encode_with_hidden_pre(x)`: Returns both feature activations and pre-activations for loss computation
- `calculate_aux_loss(...)`: Compute architecture-specific auxiliary losses (L1, L0, auxiliary reconstruction, etc.)
- `training_forward_pass(step_input)`: Complete training forward pass returning `TrainStepOutput`
- `get_coefficients()`: Return loss coefficients with optional warm-up schedules
- `save_inference_model(path)`: Convert training SAE to inference-only format

**TrainStepOutput Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `sae_in` | `torch.Tensor` | Input to SAE |
| `sae_out` | `torch.Tensor` | Reconstruction output |
| `feature_acts` | `torch.Tensor` | Sparse feature activations |
| `hidden_pre` | `torch.Tensor` | Pre-activation values |
| `loss` | `torch.Tensor` | Total loss (requires `.backward()`) |
| `losses` | `dict[str, torch.Tensor]` | Individual loss components |
| `metrics` | `dict[str, ...]` | Additional metrics for logging |

**Sources:** [sae_lens/saes/sae.py:748-1041]()

### TrainingSAEConfig Base Class

`TrainingSAEConfig` extends `SAEConfig` with training-specific parameters.

**Training Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `decoder_init_norm` | `float \| None` | `0.1` | Initial decoder weight norm (0.1 = Anthropic heuristic) |
| `decoder_norm_reschedule` | `bool` | `False` | Whether to reschedule decoder norm during training |

**Sources:** [sae_lens/saes/sae.py:732-746]()

---

## Standard SAE Architecture

Standard SAE uses a simple ReLU activation with L1 sparsity penalty. This is the baseline architecture.

### Architecture Details

```mermaid
graph LR
    subgraph "StandardSAE Forward Pass"
        input["x<br/>(input activations)"]
        preprocess["process_sae_in(x)<br/>- subtract b_dec<br/>- normalization"]
        encode_step["x @ W_enc + b_enc"]
        relu["ReLU()"]
        decode_step["feature_acts @ W_dec + b_dec"]
        output["reconstruction"]
        
        input --> preprocess
        preprocess --> encode_step
        encode_step --> relu
        relu --> decode_step
        decode_step --> output
    end
```

### Implementation Classes

**Inference:** `StandardSAE` (extends `SAE[StandardSAEConfig]`)

**Training:** `StandardTrainingSAE` (extends `TrainingSAE[StandardTrainingSAEConfig]`)

### Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `W_enc` | `nn.Parameter[d_in, d_sae]` | Inherited | Encoder weights |
| `b_enc` | `nn.Parameter[d_sae]` | StandardSAE | Encoder bias |
| `W_dec` | `nn.Parameter[d_sae, d_in]` | Inherited | Decoder weights |
| `b_dec` | `nn.Parameter[d_in]` | Inherited | Decoder bias |

### Training Configuration

**StandardTrainingSAEConfig:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `l1_coefficient` | `float` | `1.0` | L1 penalty coefficient |
| `lp_norm` | `float` | `1.0` | Norm type for sparsity penalty |
| `l1_warm_up_steps` | `int` | `0` | Steps to warm up L1 coefficient |

### Loss Computation

The training loss combines reconstruction error with weighted L1 penalty:

```
total_loss = MSE(x, reconstruction) + l1_coefficient * ||feature_acts * ||W_dec||_2||_p
```

The feature activations are weighted by decoder norms before computing the sparsity penalty.

**Sources:** [sae_lens/saes/standard_sae.py:1-166]()

---

## Gated SAE Architecture

Gated SAE separates the gating decision (which features are active) from magnitude estimation, allowing more expressive feature learning.

### Architecture Details

```mermaid
graph TB
    subgraph "GatedSAE Forward Pass"
        input["x<br/>(input activations)"]
        preprocess["process_sae_in(x)"]
        
        subgraph "Gating Path"
            gate_pre["x @ W_enc + b_gate"]
            gate_act["active_features = (gate_pre > 0)"]
        end
        
        subgraph "Magnitude Path"
            mag_enc["x @ (W_enc * exp(r_mag)) + b_mag"]
            mag_act["ReLU(mag_enc)"]
        end
        
        combine["feature_acts =<br/>active_features * feature_magnitudes"]
        decode["feature_acts @ W_dec + b_dec"]
        output["reconstruction"]
        
        input --> preprocess
        preprocess --> gate_pre
        preprocess --> mag_enc
        gate_pre --> gate_act
        mag_enc --> mag_act
        gate_act --> combine
        mag_act --> combine
        combine --> decode
        decode --> output
    end
```

The key innovation is weight sharing between paths: both use `W_enc`, but the magnitude path scales it by `exp(r_mag)`.

### Implementation Classes

**Inference:** `GatedSAE` (extends `SAE[GatedSAEConfig]`)

**Training:** `GatedTrainingSAE` (extends `TrainingSAE[GatedTrainingSAEConfig]`)

### Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `W_enc` | `nn.Parameter[d_in, d_sae]` | Inherited | Shared encoder weights |
| `b_gate` | `nn.Parameter[d_sae]` | GatedSAE | Gating path bias |
| `b_mag` | `nn.Parameter[d_sae]` | GatedSAE | Magnitude path bias |
| `r_mag` | `nn.Parameter[d_sae]` | GatedSAE | Log-scale magnitude path scaling |
| `W_dec` | `nn.Parameter[d_sae, d_in]` | Inherited | Decoder weights |
| `b_dec` | `nn.Parameter[d_in]` | Inherited | Decoder bias |

Note: `b_enc` does not exist in gated architectures.

### Training Configuration

**GatedTrainingSAEConfig:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `l1_coefficient` | `float` | `1.0` | L1 penalty coefficient |
| `l1_warm_up_steps` | `int` | `0` | Steps to warm up L1 coefficient |

### Loss Computation

Gated SAE training includes two auxiliary losses:

1. **Gated L1 Loss:** `l1_coefficient * sum(ReLU(gating_pre_activation) * ||W_dec||_2)`
2. **Auxiliary Reconstruction Loss:** `MSE(x, ReLU(gating_pre_activation) @ W_dec + b_dec)`

The auxiliary reconstruction encourages the gating path alone to produce reasonable reconstructions.

**Sources:** [sae_lens/saes/gated_sae.py:1-243]()

---

## TopK SAE Architecture

TopK SAE enforces sparsity by keeping only the top-k features per sample active, rather than using a continuous penalty. This provides deterministic sparsity control.

### Architecture Details

```mermaid
graph TB
    subgraph "TopKSAE Forward Pass"
        input["x"]
        preprocess["process_sae_in(x)"]
        encode_step["x @ W_enc + b_enc"]
        
        subgraph "TopK Activation"
            topk_select["torch.topk(hidden_pre, k=k)<br/>select top k values and indices"]
            relu["ReLU(topk_values)"]
            scatter["scatter into zeros_like(hidden_pre)"]
        end
        
        rescale_check{{"cfg.rescale_acts_by_decoder_norm?"}}
        rescale_pre["hidden_pre * ||W_dec||_2"]
        rescale_post["feature_acts / ||W_dec||_2"]
        
        decode["feature_acts @ W_dec + b_dec"]
        output["reconstruction"]
        
        input --> preprocess
        preprocess --> encode_step
        encode_step --> rescale_check
        rescale_check -->|Yes| rescale_pre
        rescale_check -->|No| topk_select
        rescale_pre --> topk_select
        topk_select --> relu
        relu --> scatter
        scatter --> rescale_check
        rescale_check -->|Yes| rescale_post
        rescale_check -->|No| decode
        rescale_post --> decode
        decode --> output
    end
```

### Implementation Classes

**Inference:** `TopKSAE` (extends `SAE[TopKSAEConfig]`)

**Training:** `TopKTrainingSAE` (extends `TrainingSAE[TopKTrainingSAEConfig]`)

### Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `W_enc` | `nn.Parameter[d_in, d_sae]` | Inherited | Encoder weights |
| `b_enc` | `nn.Parameter[d_sae]` | TopKSAE | Encoder bias |
| `W_dec` | `nn.Parameter[d_sae, d_in]` | Inherited | Decoder weights |
| `b_dec` | `nn.Parameter[d_in]` | Inherited | Decoder bias |

### Configuration

**TopKSAEConfig / TopKTrainingSAEConfig:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `k` | `int` | `100` | Number of top features to keep active |
| `rescale_acts_by_decoder_norm` | `bool` | `False` (inference)<br/>`True` (training) | Normalize by decoder norms |
| `use_sparse_activations` | `bool` | `False` | Use sparse tensor representations (training only) |
| `aux_loss_coefficient` | `float` | `1.0` | Auxiliary loss coefficient (training only) |

### TopK Activation Function

The `TopK` activation class implements the top-k selection:

```python
# From sae_lens/saes/topk_sae.py:42-115
class TopK(nn.Module):
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        topk_values, topk_indices = torch.topk(x, k=self.k, dim=-1, sorted=False)
        values = topk_values.relu()
        # Scatter values back to full tensor or return sparse representation
```

### Training: Auxiliary Loss

TopK training uses an auxiliary loss to prevent dead neurons. Dead neurons are encouraged to reconstruct the residual error from live neurons:

```
residual = (sae_in - sae_out).detach()
k_aux = min(d_in // 2, num_dead)
# Select top k_aux dead neurons and have them reconstruct residual
auxk_loss = MSE(auxk_decode, residual)
```

### Sparse Activations

When `use_sparse_activations=True`, feature activations are represented as sparse COO tensors. This reduces memory but only improves performance with float32 (not bfloat16/float16).

**Sources:** [sae_lens/saes/topk_sae.py:1-539]()

---

## JumpReLU SAE Architecture

JumpReLU SAE uses a learned per-feature threshold. Features with pre-activation below their threshold are zeroed; others pass through ReLU. This provides adaptive sparsity per feature.

### Architecture Details

```mermaid
graph TB
    subgraph "JumpReLUSAE Forward Pass"
        input["x"]
        preprocess["process_sae_in(x)"]
        encode_step["hidden_pre = x @ W_enc + b_enc"]
        
        subgraph "JumpReLU Activation"
            base_relu["ReLU(hidden_pre)"]
            threshold_mask["mask = (hidden_pre > threshold)"]
            multiply["base_acts * mask"]
        end
        
        decode["feature_acts @ W_dec + b_dec"]
        output["reconstruction"]
        
        input --> preprocess
        preprocess --> encode_step
        encode_step --> base_relu
        encode_step --> threshold_mask
        base_relu --> multiply
        threshold_mask --> multiply
        multiply --> decode
        decode --> output
    end
```

### Implementation Classes

**Inference:** `JumpReLUSAE` (extends `SAE[JumpReLUSAEConfig]`)

**Training:** `JumpReLUTrainingSAE` (extends `TrainingSAE[JumpReLUTrainingSAEConfig]`)

### Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `W_enc` | `nn.Parameter[d_in, d_sae]` | Inherited | Encoder weights |
| `b_enc` | `nn.Parameter[d_sae]` | JumpReLUSAE | Encoder bias |
| `threshold` | `nn.Parameter[d_sae]` | JumpReLUSAE (inference) | Per-feature threshold |
| `log_threshold` | `nn.Parameter[d_sae]` | JumpReLUTrainingSAE | Log-space threshold for training |
| `W_dec` | `nn.Parameter[d_sae, d_in]` | Inherited | Decoder weights |
| `b_dec` | `nn.Parameter[d_in]` | Inherited | Decoder bias |

During training, `log_threshold` is used for numerical stability: `threshold = exp(log_threshold)`.

### Training Configuration

**JumpReLUTrainingSAEConfig:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `jumprelu_init_threshold` | `float` | `0.01` | Initial threshold value |
| `jumprelu_bandwidth` | `float` | `0.05` | Bandwidth for STE gradient approximation |
| `jumprelu_sparsity_loss_mode` | `Literal["step", "tanh"]` | `"step"` | Sparsity loss mode |
| `l0_coefficient` | `float` | `1.0` | L0 penalty coefficient |
| `l0_warm_up_steps` | `int` | `0` | Steps to warm up L0 coefficient |
| `pre_act_loss_coefficient` | `float \| None` | `None` | Pre-activation loss coefficient (Anthropic) |
| `jumprelu_tanh_scale` | `float` | `4.0` | Scale for tanh sparsity loss |

### Sparsity Loss Modes

**Step Mode (Google Deepmind):**
```
L0 = l0_coefficient * mean(sum(Step(hidden_pre - threshold)))
```
Uses straight-through estimator (STE) for threshold gradients.

**Tanh Mode (Anthropic):**
```
L0 = l0_coefficient * mean(sum(tanh(4.0 * feature_acts * ||W_dec||_2)))
```
Smoother approximation of L0.

### Optional Pre-Activation Loss

When `pre_act_loss_coefficient` is set (e.g., `3e-6` for Anthropic's setup), dead neurons receive an additional loss encouraging them to increase their pre-activations:

```
pre_act_loss = mean(sum(ReLU(threshold - hidden_pre) * dead_mask * ||W_dec||_2))
```

**Sources:** [sae_lens/saes/jumprelu_sae.py:1-368]()

---

## BatchTopK and Matryoshka Architectures

### BatchTopK SAE

`BatchTopKTrainingSAE` enforces sparsity at the batch level rather than per-sample. The top k*batch_size activations across the entire batch are kept, providing adaptive per-sample sparsity while maintaining consistent batch-level sparsity.

**Training Only:** BatchTopK is training-only and converts to `JumpReLUSAE` for inference by learning thresholds that approximate the batch-level sparsity pattern.

```mermaid
graph LR
    subgraph "BatchTopK Training"
        batch_input["Batch of activations<br/>[batch_size, d_sae]"]
        flatten["Flatten to [batch_size * d_sae]"]
        batch_topk["Select top k * batch_size values"]
        reshape["Reshape back to [batch_size, d_sae]"]
        reconstruction["Decode and compute loss"]
    end
    
    batch_input --> flatten
    flatten --> batch_topk
    batch_topk --> reshape
    reshape --> reconstruction
```

**Conversion to Inference:**

After training, thresholds are computed such that the same features would be active under JumpReLU:

```python
# From training forward pass
threshold = topk_values[:, -1]  # k-th largest value per sample
# These thresholds are saved as JumpReLUSAE parameters
```

### Matryoshka BatchTopK SAE

`MatryoshkaBatchTopKTrainingSAE` extends BatchTopK with nested reconstruction at multiple width scales. This allows a single SAE to provide good reconstructions at multiple sparsity levels.

```mermaid
graph TB
    subgraph "Matryoshka Training"
        input["Input activations"]
        encode["Encode to d_sae features"]
        
        subgraph "Multi-Scale Reconstruction"
            width1["Reconstruction at width d_sae/4"]
            width2["Reconstruction at width d_sae/2"]
            width3["Reconstruction at width d_sae"]
            
            loss1["MSE loss for scale 1"]
            loss2["MSE loss for scale 2"]
            loss3["MSE loss for scale 3"]
        end
        
        total_loss["Sum of all scale losses"]
        
        input --> encode
        encode --> width1 --> loss1
        encode --> width2 --> loss2
        encode --> width3 --> loss3
        loss1 --> total_loss
        loss2 --> total_loss
        loss3 --> total_loss
    end
```

This architecture enables efficient deployment where different applications can use different sparsity levels from the same SAE.

**Sources:** [sae_lens/saes/batchtopk_sae.py](), [sae_lens/saes/matryoshka_sae.py](), [CHANGELOG.md:237-312](), [CHANGELOG.md:532-556]()

---

## Matching Pursuit SAE Architecture

Matching Pursuit SAE uses an iterative greedy algorithm to select features, similar to the classical matching pursuit algorithm in signal processing. Instead of selecting all active features simultaneously, it iteratively selects the most relevant feature and updates the residual.

### Algorithm Overview

```mermaid
graph TB
    subgraph "Matching Pursuit Encoding"
        start["Initialize:<br/>residual = input<br/>feature_acts = zeros"]
        
        iterate_start{{"Iteration < max_iters?"}}
        
        compute_scores["Compute scores:<br/>residual @ W_enc"]
        select_best["Select feature with<br/>highest absolute score"]
        
        check_threshold{{"score > threshold?"}}
        
        update_acts["Update feature_acts[best_idx]<br/>with signed score"]
        update_residual["Subtract feature contribution:<br/>residual -= feature_acts[best_idx] * W_dec[best_idx]"]
        
        check_convergence{{"Convergence criteria met?"}}
        
        finish["Return feature_acts"]
        
        start --> iterate_start
        iterate_start -->|Yes| compute_scores
        iterate_start -->|No| finish
        compute_scores --> select_best
        select_best --> check_threshold
        check_threshold -->|Yes| update_acts
        check_threshold -->|No| finish
        update_acts --> update_residual
        update_residual --> check_convergence
        check_convergence -->|No| iterate_start
        check_convergence -->|Yes| finish
    end
```

### Key Features

- **Iterative Selection:** Features are selected one at a time based on their contribution to the reconstruction
- **No Activation Function:** Unlike other SAEs, MP-SAE uses signed activations directly from the dot product
- **Convergence Criteria:** Stops when residual norm is small or max iterations reached
- **Unit Decoder Norm Required:** `decoder_init_norm` must be 1.0 for proper feature scaling

### Implementation Classes

**Inference:** `MatchingPursuitSAE` (extends `SAE[MatchingPursuitSAEConfig]`)

**Training:** `MatchingPursuitTrainingSAE` (extends `TrainingSAE[MatchingPursuitTrainingSAEConfig]`)

### Configuration

**MatchingPursuitTrainingSAEConfig:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mp_threshold` | `float` | `0.01` | Threshold for feature selection |
| `mp_max_iterations` | `int` | `100` | Maximum pursuit iterations |
| `mp_convergence_tolerance` | `float` | `1e-5` | Stop when residual norm < tolerance |
| `decoder_init_norm` | `float` | `1.0` | Must be 1.0 (enforced) |

### When to Use

Matching Pursuit SAE is useful when:
- You want more interpretable feature selection (greedy, sequential)
- You need deterministic sparsity without tuning penalty coefficients
- You're willing to accept slower inference (iterative algorithm)

**Sources:** [sae_lens/saes/matching_pursuit_sae.py](), [CHANGELOG.md:84-130]()

---

## Advanced Architectures

### Temporal SAE

Temporal SAE incorporates temporal attention mechanisms to model sequential dependencies in activations. It's designed for sequence models where features may have temporal structure.

**Key Features:**
- Attention-based temporal modeling
- Tied encoder-decoder weights (W_enc is optional)
- Scaling factor applied during inference

**Loading:** Only inference models are currently supported through `SAE.from_pretrained()`.

**Sources:** [sae_lens/saes/temporal_sae.py](), [CHANGELOG.md:402-466]()

### Transcoder Architectures

Transcoders map activations between different layers of a model, rather than reconstructing the same layer.

**Variants:**
- **Transcoder:** Maps from layer N to layer N+1 or similar cross-layer mappings
- **SkipTranscoder:** Handles skip connections
- **JumpReLUTranscoder:** Combines transcoding with JumpReLU activation
- **JumpReLUSkipTranscoder:** JumpReLU with skip connections

**Key Difference:** 
- `d_in` (input dimension) may differ from `d_out` (output dimension)
- `b_dec` is not applied to input in transcoder architectures

```mermaid
graph LR
    subgraph "Transcoder Flow"
        layer_n["Layer N Activations<br/>[d_in]"]
        transcoder["Transcoder SAE<br/>W_enc: [d_in, d_sae]<br/>W_dec: [d_sae, d_out]"]
        layer_m["Layer M Activations<br/>[d_out]"]
        
        layer_n --> transcoder
        transcoder --> layer_m
    end
```

**Loading:** Supported for Gemma Scope models and other pretrained transcoders.

**Sources:** [sae_lens/saes/transcoder.py](), [CHANGELOG.md:1029-1057]()

---

## Selecting an Architecture

### Decision Matrix

| Use Case | Recommended Architecture | Reason |
|----------|-------------------------|---------|
| Baseline / Getting Started | **Standard** | Simple, well-understood, widely used |
| Better feature quality | **Gated** | Separates gating from magnitude |
| Exact sparsity control | **TopK** or **BatchTopK** | Deterministic k features active |
| Minimize L0 sparsity | **JumpReLU** | Direct L0 penalty, learned thresholds |
| Multiple sparsity levels | **Matryoshka BatchTopK** | Nested reconstruction at different widths |
| Interpretable feature selection | **Matching Pursuit** | Greedy sequential selection |
| Sequential/temporal data | **Temporal** | Attention-based temporal modeling |
| Cross-layer features | **Transcoder** | Maps between different layers |

### Training Performance Considerations

| Architecture | Training Speed | Memory Usage | Tuning Difficulty |
|--------------|---------------|--------------|-------------------|
| Standard | Fast | Low | Easy (one hyperparameter: l1_coefficient) |
| Gated | Medium | Medium | Medium (l1_coefficient, learning rate) |
| TopK | Medium | Low-Medium | Easy (k value is intuitive) |
| BatchTopK | Medium | Medium | Easy (k value is intuitive) |
| JumpReLU | Medium-Slow | Medium | Medium (threshold init, bandwidth, l0_coefficient) |
| Matching Pursuit | Slow | Medium | Hard (threshold, max_iterations) |

### Common Configuration Patterns

**For most use cases:**
```python
cfg = StandardTrainingSAEConfig(
    d_in=768,
    d_sae=24576,  # Typical expansion factor: 32x
    l1_coefficient=1e-3,
    decoder_init_norm=0.1,  # Anthropic heuristic
)
```

**For exact sparsity control:**
```python
cfg = TopKTrainingSAEConfig(
    d_in=768,
    d_sae=24576,
    k=100,  # Exactly 100 active features per sample
    rescale_acts_by_decoder_norm=True,
    aux_loss_coefficient=1.0,
)
```

**For minimal L0:**
```python
cfg = JumpReLUTrainingSAEConfig(
    d_in=768,
    d_sae=24576,
    jumprelu_init_threshold=0.01,
    l0_coefficient=1.0,
    jumprelu_sparsity_loss_mode="step",  # or "tanh" for Anthropic style
)
```

**Sources:** Based on training configurations throughout codebase

---

## Loading and Converting Between Architectures

### Loading Pretrained SAEs

All architectures can be loaded using `SAE.from_pretrained()`:

```python
from sae_lens import SAE

# The architecture is automatically detected from config
sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda",
)
```

### Training to Inference Conversion

Training SAEs are automatically converted to inference format when saved:

```mermaid
graph LR
    subgraph "Conversion Process"
        training["TrainingSAE<br/>(with training parameters)"]
        save_method["save_inference_model(path)"]
        
        subgraph "Conversion Steps"
            fold_norm["Optional: fold_W_dec_norm()"]
            strip_params["Remove training-only parameters"]
            convert_format["Convert parameter formats<br/>(e.g., log_threshold → threshold)"]
        end
        
        inference["SAE<br/>(inference-only)"]
        
        training --> save_method
        save_method --> fold_norm
        fold_norm --> strip_params
        strip_params --> convert_format
        convert_format --> inference
    end
```

**Architecture-Specific Conversions:**

| Training Architecture | Inference Architecture | Notes |
|----------------------|------------------------|-------|
| `StandardTrainingSAE` | `StandardSAE` | Direct conversion |
| `GatedTrainingSAE` | `GatedSAE` | Direct conversion |
| `TopKTrainingSAE` | `TopKSAE` | Direct conversion |
| `BatchTopKTrainingSAE` | `JumpReLUSAE` | Converts batch-level sparsity to per-feature thresholds |
| `JumpReLUTrainingSAE` | `JumpReLUSAE` | Converts `log_threshold` → `threshold` |
| `MatchingPursuitTrainingSAE` | `MatchingPursuitSAE` | Direct conversion |

### Example: Converting BatchTopK to JumpReLU

During `save_inference_model()`, BatchTopK computes thresholds that approximate its sparsity pattern:

```python
# From sae_lens/saes/batchtopk_sae.py
def process_state_dict_for_saving_inference(self, state_dict):
    # Compute thresholds from training data
    threshold = compute_threshold_from_topk_activations(...)
    state_dict["threshold"] = threshold
    # Remove training-specific parameters
    del state_dict["k"]
```

The resulting `JumpReLUSAE` achieves similar sparsity patterns without batch-level coordination.

**Sources:** [sae_lens/saes/sae.py:1003-1021](), [sae_lens/saes/batchtopk_sae.py]()

---

## Advanced Configuration Features

### Activation Normalization

All architectures support activation normalization strategies controlled by `normalize_activations`:

| Mode | Behavior | When to Use |
|------|----------|-------------|
| `"none"` | No normalization | Default, most common |
| `"expected_average_only_in"` | Scale by expected norm | Anthropic April 2024 update |
| `"layer_norm"` | Layer normalization | Experimental, for normalized inputs |
| `"constant_norm_rescale"` | Constant norm rescaling | Experimental |

**Folding Normalization:**

For `"expected_average_only_in"`, normalization can be folded into weights after training:

```python
sae.fold_activation_norm_scaling_factor(scaling_factor)
```

This eliminates runtime normalization overhead.

### Activation Reshaping

For attention mechanism hook points (e.g., `hook_z`), activations have shape `[batch, pos, n_heads, d_head]` and need reshaping:

```python
cfg = StandardSAEConfig(
    d_in=768,  # n_heads * d_head
    d_sae=24576,
    reshape_activations="hook_z",  # Enable automatic reshaping
)
```

The SAE automatically:
1. Flattens `[..., n_heads, d_head]` → `[..., d_in]` before encoding
2. Reshapes `[..., d_in]` → `[..., n_heads, d_head]` after decoding

### Decoder Bias Handling

`apply_b_dec_to_input` controls whether decoder bias is subtracted from input before encoding:

```python
# With apply_b_dec_to_input=True (default):
sae_in = x - b_dec  # Center input before encoding

# With apply_b_dec_to_input=False:
sae_in = x  # Use raw input
```

This is important for models where the mean activation is meaningful (e.g., GPT-2).

### Error Term Mode

All SAEs support `use_error_term=True` to add back unmodeled reconstruction error:

```python
sae = StandardSAE(cfg, use_error_term=True)

# Forward pass computes:
# 1. sae_out_clean = decode(encode(x))  # Without hooks
# 2. error = x - sae_out_clean
# 3. final_output = sae_out + error     # Add error back
```

This ensures perfect reconstruction when the SAE is used in a model, at the cost of removing interpretability.

**Sources:** [sae_lens/saes/sae.py:284-334](), [sae_lens/saes/sae.py:459-473]()

---

## Summary

SAE Lens provides a comprehensive suite of SAE architectures through a unified interface:

**Core Architectures:**
- **Standard**: Baseline ReLU + L1 penalty
- **Gated**: Separate gating and magnitude paths
- **TopK**: Exact k-sparse activations per sample
- **JumpReLU**: Learned per-feature thresholds with L0 penalty

**Advanced Architectures:**
- **BatchTopK/Matryoshka**: Batch-level sparsity with multi-scale reconstruction
- **Matching Pursuit**: Iterative greedy feature selection
- **Temporal**: Attention-based temporal modeling
- **Transcoder**: Cross-layer feature mapping

All architectures:
- Share common base classes (`SAE`, `TrainingSAE`)
- Support the same configuration patterns
- Can be loaded via `SAE.from_pretrained()`
- Follow consistent encode/decode interfaces
- Include TransformerLens hook integration

Choose your architecture based on your sparsity requirements, computational budget, and whether you need deterministic sparsity control or adaptive learned sparsity.

**Sources:** [sae_lens/__init__.py:8-154](), [sae_lens/saes/sae.py:1-1041](), [sae_lens/saes/standard_sae.py](), [sae_lens/saes/gated_sae.py](), [sae_lens/saes/topk_sae.py](), [sae_lens/saes/jumprelu_sae.py]()

---

