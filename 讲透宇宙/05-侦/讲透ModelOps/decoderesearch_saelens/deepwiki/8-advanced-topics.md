<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 8 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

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



This page covers advanced usage patterns and customization options for SAE Lens. For basic training workflows, see [Training SAEs](#4). For evaluation and analysis techniques, see [Evaluation and Analysis](#5).

**Covered topics:**
- Using SAE features for model steering and intervention
- Implementing custom SAE architectures
- Performance optimization techniques including sparse activations
- Understanding and applying normalization strategies

---

## Model Steering with SAEs

SAE features can be used as steering vectors to control model behavior. The `use_error_term` parameter enables this functionality by computing an error correction term.

### Error Term Mechanism

When `use_error_term=True`, the SAE computes the reconstruction error and adds it back to the output:

```mermaid
graph LR
    Input["Input Activations"] --> Encode["SAE Encode"]
    Encode --> Features["Feature Activations"]
    Features --> Decode["SAE Decode"]
    Decode --> Recons["Reconstruction"]
    
    Input --> CalcError["Calculate Error<br/>(with hooks disabled)"]
    Decode --> CalcError
    CalcError --> Error["Error Term"]
    
    Recons --> Add["Add"]
    Error --> Add
    Add --> Output["Final Output"]
```

The error term is computed without hooks to ensure a "clean" reconstruction for calculating the true residual. See [sae_lens/saes/sae.py:464-471]().

**Sources:** [sae_lens/saes/sae.py:459-473]()

### Feature Intervention

To steer model behavior, modify feature activations using hooks on the SAE:

1. **Activate specific features:** Use `hook_sae_acts_post` to set desired feature values
2. **Suppress features:** Zero out unwanted features in `hook_sae_acts_post`
3. **Scale features:** Multiply feature activations by scaling factors

The `HookPoint` system from TransformerLens enables flexible intervention. Each SAE provides these hook points:

| Hook Point | Location | Purpose |
|------------|----------|---------|
| `hook_sae_input` | Before encoder | Modify input activations |
| `hook_sae_acts_pre` | Before activation function | Access pre-activations |
| `hook_sae_acts_post` | After activation function | Modify feature activations |
| `hook_sae_recons` | After decoder | Modify reconstruction |
| `hook_sae_output` | Final output | Modify final output |
| `hook_sae_error` | Error term (if enabled) | Modify error correction |

**Sources:** [sae_lens/saes/sae.py:266-271](), [sae_lens/saes/sae.py:459-473]()

---

## Custom SAE Architectures

SAE Lens supports implementing custom architectures through the class hierarchy and registry system.

### Architecture Class Hierarchy

```mermaid
graph TB
    SAEConfig["SAEConfig<br/>Abstract base config"]
    SAE["SAE[T_SAE_CONFIG]<br/>Abstract inference class"]
    TrainingSAEConfig["TrainingSAEConfig<br/>Abstract training config"]
    TrainingSAE["TrainingSAE[T_TRAINING_SAE_CONFIG]<br/>Abstract training class"]
    
    SAEConfig --> StandardSAEConfig["StandardSAEConfig<br/>architecture()='standard'"]
    SAEConfig --> GatedSAEConfig["GatedSAEConfig<br/>architecture()='gated'"]
    SAEConfig --> TopKSAEConfig["TopKSAEConfig<br/>architecture()='topk'"]
    SAEConfig --> JumpReLUSAEConfig["JumpReLUSAEConfig<br/>architecture()='jumprelu'"]
    
    SAE --> StandardSAE["StandardSAE<br/>encode(), decode()"]
    SAE --> GatedSAE["GatedSAE<br/>encode(), decode()"]
    SAE --> TopKSAE["TopKSAE<br/>encode(), decode()"]
    SAE --> JumpReLUSAE["JumpReLUSAE<br/>encode(), decode()"]
    
    TrainingSAEConfig --> StandardTrainingSAEConfig["StandardTrainingSAEConfig<br/>l1_coefficient, etc."]
    TrainingSAEConfig --> GatedTrainingSAEConfig["GatedTrainingSAEConfig<br/>l1_coefficient, etc."]
    TrainingSAEConfig --> TopKTrainingSAEConfig["TopKTrainingSAEConfig<br/>k, aux_loss_coefficient"]
    TrainingSAEConfig --> JumpReLUTrainingSAEConfig["JumpReLUTrainingSAEConfig<br/>l0_coefficient, etc."]
    
    TrainingSAE --> StandardTrainingSAE["StandardTrainingSAE<br/>encode_with_hidden_pre()<br/>calculate_aux_loss()"]
    TrainingSAE --> GatedTrainingSAE["GatedTrainingSAE<br/>encode_with_hidden_pre()<br/>calculate_aux_loss()"]
    TrainingSAE --> TopKTrainingSAE["TopKTrainingSAE<br/>encode_with_hidden_pre()<br/>calculate_aux_loss()"]
    TrainingSAE --> JumpReLUTrainingSAE["JumpReLUTrainingSAE<br/>encode_with_hidden_pre()<br/>calculate_aux_loss()"]
    
    StandardSAEConfig -.-> StandardSAE
    GatedSAEConfig -.-> GatedSAE
    TopKSAEConfig -.-> TopKSAE
    JumpReLUSAEConfig -.-> JumpReLUSAE
    
    StandardTrainingSAEConfig -.-> StandardTrainingSAE
    GatedTrainingSAEConfig -.-> GatedTrainingSAE
    TopKTrainingSAEConfig -.-> TopKTrainingSAE
    JumpReLUTrainingSAEConfig -.-> JumpReLUTrainingSAE
```

**Sources:** [sae_lens/saes/sae.py:147-196](), [sae_lens/saes/standard_sae.py:19-97](), [sae_lens/saes/gated_sae.py:19-115](), [sae_lens/saes/topk_sae.py:117-282](), [sae_lens/saes/jumprelu_sae.py:88-179]()

### Implementing a Custom Architecture

To create a new SAE architecture:

#### 1. Define Configuration Classes

```python
from dataclasses import dataclass
from sae_lens.saes import SAEConfig, TrainingSAEConfig

@dataclass
class CustomSAEConfig(SAEConfig):
    # Add architecture-specific config parameters
    custom_param: float = 1.0
    
    @classmethod
    def architecture(cls) -> str:
        return "custom"

@dataclass
class CustomTrainingSAEConfig(TrainingSAEConfig):
    custom_param: float = 1.0
    loss_coefficient: float = 1.0
    
    @classmethod
    def architecture(cls) -> str:
        return "custom"
```

#### 2. Implement Inference SAE

```python
from sae_lens.saes import SAE

class CustomSAE(SAE[CustomSAEConfig]):
    def initialize_weights(self) -> None:
        super().initialize_weights()
        # Initialize custom parameters
        self.custom_weight = nn.Parameter(...)
    
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        sae_in = self.process_sae_in(x)
        hidden_pre = self.hook_sae_acts_pre(...)
        feature_acts = self.hook_sae_acts_post(...)
        return feature_acts
    
    def decode(self, feature_acts: torch.Tensor) -> torch.Tensor:
        sae_out = feature_acts @ self.W_dec + self.b_dec
        sae_out = self.hook_sae_recons(sae_out)
        sae_out = self.run_time_activation_norm_fn_out(sae_out)
        return self.reshape_fn_out(sae_out, self.d_head)
```

**Key methods to implement:**
- `initialize_weights()`: Set up all parameters
- `encode(x)`: Transform input to feature activations
- `decode(feature_acts)`: Reconstruct input from features

**Sources:** [sae_lens/saes/sae.py:336-359](), [sae_lens/saes/standard_sae.py:31-80]()

#### 3. Implement Training SAE

```python
from sae_lens.saes import TrainingSAE, TrainStepInput

class CustomTrainingSAE(TrainingSAE[CustomTrainingSAEConfig]):
    def initialize_weights(self) -> None:
        super().initialize_weights()
        # Initialize custom parameters
    
    def encode_with_hidden_pre(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        sae_in = self.process_sae_in(x)
        hidden_pre = self.hook_sae_acts_pre(...)
        feature_acts = self.hook_sae_acts_post(...)
        return feature_acts, hidden_pre
    
    def calculate_aux_loss(
        self,
        step_input: TrainStepInput,
        feature_acts: torch.Tensor,
        hidden_pre: torch.Tensor,
        sae_out: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        # Compute architecture-specific losses
        custom_loss = ...
        return {"custom_loss": custom_loss}
    
    def get_coefficients(self) -> dict[str, TrainCoefficientConfig | float]:
        return {
            "custom": TrainCoefficientConfig(
                value=self.cfg.loss_coefficient,
                warm_up_steps=0,
            )
        }
```

**Key methods for training:**
- `encode_with_hidden_pre()`: Return both features and pre-activations
- `calculate_aux_loss()`: Compute auxiliary losses (sparsity, etc.)
- `get_coefficients()`: Define loss coefficients and warm-up schedules

**Sources:** [sae_lens/saes/sae.py:197-219](), [sae_lens/saes/standard_sae.py:98-158]()

#### 4. Register with Registry

```python
from sae_lens import register_sae_class, register_sae_training_class

register_sae_class("custom", CustomSAE, CustomSAEConfig)
register_sae_training_class("custom", CustomTrainingSAE, CustomTrainingSAEConfig)
```

The registry enables polymorphic construction via `architecture` strings. See [sae_lens/__init__.py:127-153]().

**Sources:** [sae_lens/__init__.py:127-153](), [sae_lens/registry.py]()

### Custom Activation Functions

Override `get_activation_fn()` to use custom activations:

```python
def get_activation_fn(self) -> Callable[[torch.Tensor], torch.Tensor]:
    # Example: TopK activation
    return TopK(self.cfg.k, use_sparse_activations=self.cfg.use_sparse_activations)
```

**Examples:**
- **TopK:** Selects top-k features per sample ([sae_lens/saes/topk_sae.py:42-114]())
- **JumpReLU:** Applies threshold with straight-through estimator ([sae_lens/saes/jumprelu_sae.py:54-86]())

**Sources:** [sae_lens/saes/sae.py:291-293](), [sae_lens/saes/topk_sae.py:270-271](), [sae_lens/saes/jumprelu_sae.py:132-148]()

### State Dict Processing

Override these methods to handle custom parameters during save/load:

```python
def process_state_dict_for_saving(self, state_dict: dict[str, Any]) -> None:
    # Modify state_dict before saving (e.g., convert log_threshold to threshold)
    pass

def process_state_dict_for_loading(self, state_dict: dict[str, Any]) -> None:
    # Modify state_dict after loading (e.g., convert threshold to log_threshold)
    pass
```

**Example:** JumpReLU converts between `log_threshold` (training) and `threshold` (inference). See [sae_lens/saes/jumprelu_sae.py:337-349]().

**Sources:** [sae_lens/saes/sae.py:476-481](), [sae_lens/saes/jumprelu_sae.py:337-349]()

---

## Performance Optimization

### Sparse Activations in TopK SAEs

TopK SAEs can use sparse tensor representations when `use_sparse_activations=True` to reduce memory and computation:

```mermaid
graph TB
    Input["Input:<br/>Dense Tensor"] --> Encode["TopK.forward()"]
    Encode --> TopK["torch.topk()<br/>Select top k values"]
    TopK --> Decision{"use_sparse_activations?"}
    
    Decision -->|True| Sparse["Create COO sparse tensor<br/>Only store k non-zero values"]
    Decision -->|False| Dense["Create dense tensor<br/>Scatter top-k into zeros"]
    
    Sparse --> SparseMM["_sparse_matmul_nd()<br/>Sparse matrix multiply"]
    Dense --> DenseMM["Standard @ operation<br/>Dense matrix multiply"]
    
    SparseMM --> Output["Output:<br/>Dense Tensor"]
    DenseMM --> Output
```

**Performance considerations:**
- **Memory savings:** Sparse tensors only store `k * batch_size` values instead of `d_sae * batch_size`
- **Compute efficiency:** Sparse matrix multiply skips zero entries
- **Overhead:** COO tensor creation and index management add overhead
- **Best for:** Small `k` relative to `d_sae`, float32 dtype (bfloat16 doesn't support sparse.mm)

**Implementation details:**
- `TopK.forward()` creates sparse COO tensors ([sae_lens/saes/topk_sae.py:59-114]())
- `_sparse_matmul_nd()` handles n-dimensional sparse matmul ([sae_lens/saes/topk_sae.py:157-212]())
- `decode()` automatically uses sparse matmul for sparse inputs ([sae_lens/saes/topk_sae.py:249-267]())

**Sources:** [sae_lens/saes/topk_sae.py:42-114](), [sae_lens/saes/topk_sae.py:157-212](), [sae_lens/saes/topk_sae.py:249-267]()

### Memory-Efficient Loading

SAEs use a "meta device" trick to avoid doubling memory usage during loading:

```mermaid
graph LR
    Config["SAE Config"] --> Meta["Create SAE on<br/>meta device<br/>(no memory allocated)"]
    StateDict["Load state_dict"] --> Meta
    Meta --> Assign["load_state_dict()<br/>with assign=True<br/>(direct assignment)"]
    Assign --> Device["Move to target device<br/>Single memory allocation"]
```

This pattern is used in both `load_from_disk()` and `from_pretrained()`:

```python
# Create on meta device to avoid allocating memory
sae_cfg.device = "meta"
sae = sae_cls(sae_cfg)

# Restore actual device and load weights directly
sae.cfg.device = device
sae.load_state_dict(state_dict, assign=True)
```

**Benefits:**
- Only one copy of weights in memory (not two)
- Faster loading for large SAEs
- Enables loading SAEs larger than available memory (with careful device management)

**Sources:** [sae_lens/saes/sae.py:553-563](), [sae_lens/saes/sae.py:683-690]()

### Device and Dtype Management

The `to()` method automatically updates config to match actual device/dtype:

```python
sae = sae.to(device="cuda", dtype=torch.float16)
# sae.cfg.device is now "cuda"
# sae.cfg.dtype is now "float16"
```

This ensures configs remain synchronized with actual tensor locations, which is important for:
- Saving/loading with correct device/dtype metadata
- Creating compatible `ActivationsStore` instances
- Avoiding device mismatches in training

**Sources:** [sae_lens/saes/sae.py:406-445]()

### Efficient Batch Processing

The `process_sae_in()` method centralizes input preprocessing:

```python
def process_sae_in(self, sae_in: torch.Tensor) -> torch.Tensor:
    sae_in = sae_in.to(self.dtype)  # Cast dtype
    sae_in = self.reshape_fn_in(sae_in)  # Reshape if needed (hook_z)
    sae_in = self.hook_sae_input(sae_in)  # Apply hooks
    sae_in = self.run_time_activation_norm_fn_in(sae_in)  # Normalize
    bias_term = self.b_dec * self.cfg.apply_b_dec_to_input
    return sae_in - bias_term
```

This avoids duplicating preprocessing logic across architectures and ensures consistent behavior.

**Sources:** [sae_lens/saes/sae.py:447-457]()

---

## Normalization Techniques

SAE Lens supports multiple normalization strategies that affect training dynamics and inference behavior.

### Normalization Modes

| Mode | Description | When Applied | Effect |
|------|-------------|--------------|--------|
| `"none"` | No normalization | N/A | Raw activations |
| `"expected_average_only_in"` | Scale by expected norm | Input only | Anthropic April update method |
| `"constant_norm_rescale"` | Scale to constant norm | Input & output | Maintains activation scale |
| `"layer_norm"` | Layer normalization | Input & output | Zero mean, unit variance |

**Configuration:** Set via `SAEConfig.normalize_activations`.

**Sources:** [sae_lens/saes/sae.py:156-158](), [sae_lens/saes/sae.py:185-194]()

### Normalization Function Setup

The `_setup_activation_normalization()` method creates normalization functions based on config:

```mermaid
graph TB
    Config["normalize_activations<br/>config value"] --> Check{"Which mode?"}
    
    Check -->|none| NoOp["Identity functions<br/>lambda x: x"]
    Check -->|constant_norm_rescale| CNR["Constant norm rescale<br/>Scale by sqrt(d_in)/norm"]
    Check -->|layer_norm| LN["Layer normalization<br/>Zero mean, unit std"]
    
    CNR --> Store1["Store x_norm_coeff<br/>for inverse transform"]
    LN --> Store2["Store ln_mu, ln_std<br/>for inverse transform"]
    
    NoOp --> Set["Set run_time_activation_norm_fn_in<br/>and run_time_activation_norm_fn_out"]
    Store1 --> Set
    Store2 --> Set
```

**Key implementation details:**
- Normalization functions are created at initialization ([sae_lens/saes/sae.py:295-334]())
- Input function (`run_time_activation_norm_fn_in`) stores scaling factors
- Output function (`run_time_activation_norm_fn_out`) applies inverse transform
- Applied in `process_sae_in()` and `decode()` respectively

**Sources:** [sae_lens/saes/sae.py:295-334]()

### Folding W_dec Norm

The `fold_W_dec_norm()` method normalizes decoder weights and folds the scaling into encoder:

```mermaid
graph LR
    Before["W_dec: unnormalized<br/>W_enc: standard<br/>b_enc: standard"] --> Compute["Compute W_dec norms<br/>per feature"]
    Compute --> Normalize["W_dec /= norms<br/>W_enc *= norms.T<br/>b_enc *= norms"]
    Normalize --> After["W_dec: unit norm<br/>W_enc: scaled<br/>b_enc: scaled"]
```

**Mathematical effect:**
- Before: `feature_acts = ReLU(x @ W_enc + b_enc)`, `output = feature_acts @ W_dec`
- After: `feature_acts' = ReLU(x @ (W_enc * norms) + (b_enc * norms))`, `output = feature_acts' @ (W_dec / norms)`
- Invariant: `output` remains unchanged (norms cancel out)

**Benefits:**
- Decoder directions are normalized (easier interpretation)
- Encoder magnitudes compensate for decoder norms
- Equivalent computation but cleaner geometry

**Base implementation:**

```python
@torch.no_grad()
def fold_W_dec_norm(self):
    W_dec_norms = self.W_dec.norm(dim=-1).clamp(min=1e-8).unsqueeze(1)
    self.W_dec.data = self.W_dec.data / W_dec_norms
    self.W_enc.data = self.W_enc.data * W_dec_norms.T
    if hasattr(self, "b_enc") and isinstance(self.b_enc, nn.Parameter):
        self.b_enc.data = self.b_enc.data * W_dec_norms.squeeze()
```

**Architecture-specific considerations:**

| Architecture | Special Handling | Reason |
|--------------|------------------|--------|
| Standard | Standard implementation | Simple encoder/decoder |
| Gated | Scale `b_gate` and `b_mag`, not `r_mag` | Gated activation path |
| TopK | Only safe with `rescale_acts_by_decoder_norm=True` | Decoder norms affect topk selection |
| JumpReLU | Also scale `threshold` parameter | Threshold must scale with encoder |

**Sources:** [sae_lens/saes/sae.py:483-492](), [sae_lens/saes/topk_sae.py:274-280](), [sae_lens/saes/jumprelu_sae.py:160-178](), [sae_lens/saes/gated_sae.py:89-99]()

### Folding Activation Norm Scaling

When `normalize_activations="expected_average_only_in"`, the scaling factor can be folded into weights:

```python
@torch.no_grad()
def fold_activation_norm_scaling_factor(self, scaling_factor: float):
    self.W_enc.data *= scaling_factor
    self.W_dec.data /= scaling_factor
    self.b_dec.data /= scaling_factor
    self.cfg.normalize_activations = "none"
```

**Effect:**
- Scales encoder to compensate for normalized inputs
- Inverse scales decoder to produce correct outputs
- Eliminates runtime normalization (faster inference)

This is applied automatically when loading pretrained SAEs with normalization metadata. See [sae_lens/saes/sae.py:693-701]().

**Sources:** [sae_lens/saes/sae.py:284-289](), [sae_lens/saes/sae.py:693-701]()

### TopK Decoder Norm Rescaling

TopK SAEs use `rescale_acts_by_decoder_norm` to handle decoder norm drift during training:

```python
# In encode:
if self.cfg.rescale_acts_by_decoder_norm:
    hidden_pre = hidden_pre * self.W_dec.norm(dim=-1)

# In decode:
if self.cfg.rescale_acts_by_decoder_norm:
    feature_acts = feature_acts / self.W_dec.norm(dim=-1)
```

**Why this matters:**
- Decoder norms can drift during training
- Changes decoder norms → changes which features are in top-k
- Rescaling makes topk selection invariant to decoder norm
- Must be used consistently (training and inference)

**Sources:** [sae_lens/saes/topk_sae.py:244-246](), [sae_lens/saes/topk_sae.py:259-261]()

---

