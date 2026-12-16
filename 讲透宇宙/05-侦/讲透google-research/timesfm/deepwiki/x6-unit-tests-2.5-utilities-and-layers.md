<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Unit Tests: 2.5 Utilities and Layers · fetched 2026-11-24 -->

# Unit Tests: 2.5 Utilities and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_base_utils.py](tests/test_base_utils.py)
- [tests/test_configs.py](tests/test_configs.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_torch_layers.py](tests/test_torch_layers.py)
- [tests/test_torch_utils.py](tests/test_torch_utils.py)

</details>



This page documents the unit testing suite for the core utility functions, configuration dataclasses, tensor layers, and model loading infrastructure of TimesFM 2.5. These tests lock down critical mathematical invariants, ensure robust error-handling against NaNs, prevent configuration drift, and verify compilation and loading workflows.

---

## 1. NaN-Handling and Interpolation Utilities

The tests in `tests/test_base_utils.py` validate the behavior of `strip_leading_nans` and `linear_interpolation`. These functions sit on the critical path: every user input is processed by them before being patched and fed into the transformer backbone [tests/test_base_utils.py:15-22]().

### Leading NaN Removal
The `strip_leading_nans` function trims the prefix of a time series containing missing values, which is necessary since the model cannot attend to unobserved leading padding.

*   **Behavioral Invariants**:
    *   Arrays without NaNs pass through unmodified [tests/test_base_utils.py:40-44]().
    *   Only leading NaNs are removed; internal NaNs are preserved for subsequent interpolation [tests/test_base_utils.py:46-51]().
    *   **Edge Case**: If an array is entirely composed of NaNs, the implementation returns the full array rather than an empty one, which is handled gracefully downstream [tests/test_base_utils.py:72-86]().
    *   Input `dtype` (e.g., `float32`) is preserved [tests/test_base_utils.py:87-92]().

### Linear Interpolation
The `linear_interpolation` function fills gaps within the time series using `np.interp` to ensure a continuous numerical signal [tests/test_base_utils.py:99-101]().

*   **Interpolation Logic**:
    *   **Interior Gaps**: Filled linearly via neighboring valid values [tests/test_base_utils.py:108-118]().
    *   **Trailing/Leading Gaps**: Extrapolated via boundary clamping (nearest-neighbor) [tests/test_base_utils.py:120-137]().
    *   **Monotonicity**: Monotonically increasing inputs yield non-decreasing interpolated outputs [tests/test_base_utils.py:154-162]().

### Data Flow: Input Sanitization

Input Sanitization Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["UserTimeSeriesWithNaNs"]
    end

    subgraph "Code Entity Space"
        Raw["np.array"]
        Strip["strip_leading_nans"]
        Interp["linear_interpolation"]
        Final["SanitizedArray"]
        
        Raw --> Strip
        Strip --> Interp
        Interp --> Final
    end

    Input --> Raw
    Final --> Model["TimesFMTransformerBackbone"]
```
Sources: [tests/test_base_utils.py:26-29](), [tests/test_base_utils.py:48-51](), [tests/test_base_utils.py:123-126]()

Sources: [tests/test_base_utils.py:15-168]()

---

## 2. Configuration Dataclasses

The tests in `tests/test_configs.py` verify that configuration dataclasses enforce immutability, compose correctly, and maintain default hyperparameters [tests/test_configs.py:15-22]().

### ForecastConfig Validation
`ForecastConfig` controls user-facing inference behavior:
*   **Immutability**: Enforced via `frozen=True` to prevent mutation after `compile()` [tests/test_configs.py:63-72]().
*   **Defaults**: Locks down conservative defaults (e.g., `normalize_inputs=False`, `force_flip_invariance=True`) [tests/test_configs.py:45-62]().
*   **Cloning**: `dataclasses.replace` creates isolated independent copies [tests/test_configs.py:73-85]().

### Architecture and Component Configs
*   **ResidualBlockConfig**: Verifies activation literals (`relu`, `swish`, `none`) and frozen state [tests/test_configs.py:104-130]().
*   **TransformerConfig**: Ensures model dimensions are divisible by the number of heads (`model_dims % num_heads == 0`) [tests/test_configs.py:136-159]().
*   **StackedTransformersConfig**: Validates layer composition [tests/test_configs.py:160-179]().

Configuration Hierarchy
```mermaid
classDiagram
    class ForecastConfig {
        +int max_context
        +int max_horizon
        +bool normalize_inputs
        +bool force_flip_invariance
    }
    class StackedTransformersConfig {
        +int num_layers
        +TransformerConfig transformer
    }
    class TransformerConfig {
        +int model_dims
        +int num_heads
        +str attention_norm
    }
    class ResidualBlockConfig {
        +int input_dims
        +str activation
    }
    
    StackedTransformersConfig *-- TransformerConfig : composes
    ForecastConfig --|> "Used in" compile_method : Parameter
```
Sources: [tests/test_configs.py:28-34](), [tests/test_configs.py:145-156](), [tests/test_configs.py:174-178]()

Sources: [tests/test_configs.py:15-196]()

---

## 3. PyTorch Layers

The tests in `tests/test_torch_layers.py` validate atomic neural network components: `ResidualBlock`, `RMSNorm`, and `RandomFourierFeatures` [tests/test_torch_layers.py:15-22]().

*   **ResidualBlock**: Verifies output shapes for both 2D `(batch, features)` and 3D `(batch, seq, features)` layouts, verifies the residual connection contribution, checks all supported activation types (`relu`, `swish`, `none`), tests error-raising on unsupported activations (`gelu`), and ensures gradient flow through both main and residual paths [tests/test_torch_layers.py:37-143]().
*   **RMSNorm**: Confirms shape preservation, tests zero-initialization scaling behavior (passing through zeros initially to let residual streams dominate), verifies unit scale normalization, and checks numerical stability (`epsilon`) on zero-valued inputs [tests/test_torch_layers.py:150-200]().

Sources: [tests/test_torch_layers.py:15-200]()

---

## 4. PyTorch Utility Functions & Streaming Statistics

The tests in `tests/test_torch_utils.py` examine Welford-style streaming statistics (`update_running_stats`) and Reversible Instance Normalization (`revin`). Bugs in these routines lead to silent numerical drift across long autoregressive rollout horizons [tests/test_torch_utils.py:15-21]().

*   **update_running_stats**: Validates that single-batch updates match NumPy population statistics, incremental multi-batch accumulation equals monolithic calculation, masked padding elements are correctly excluded, all-masked inputs return zero statistics without NaN generation, batched computations remain isolated, and constant inputs produce zero variance (`sigma = 0`) [tests/test_torch_utils.py:40-180]().
*   **revin**: Asserts exact invertibility (`forward` followed by `reverse` acts as an identity transformation) [tests/test_torch_utils.py:182-191]().

Sources: [tests/test_torch_utils.py:15-191]()

---

## 5. Model Loading and Compilation

The tests in `tests/test_model_loading.py` check model checkpoint persistence, local weights discovery via `safetensors`, and PyTorch compilation bindings [tests/test_model_loading.py:15-27]().

*   **Checkpoint & Local Loading**: Verifies that `_save_pretrained`, `load_checkpoint`, and `from_pretrained` work seamlessly with local temporary directories, tolerate extra connection arguments (e.g., `proxies`), and execute forward passes correctly [tests/test_model_loading.py:28-62]().
*   **Compilation Binding**: Asserts that `torch_compile=True` compiles `model.forward` into a compiled callable rather than keeping it as a plain bound method, while `torch_compile=False` leaves it uncompiled [tests/test_model_loading.py:63-88]().
*   **Flax Keyword Argument Acceptance**: Verifies Flax wrapper compatibility with custom kwargs [tests/test_model_loading.py:90-96]().

Sources: [tests/test_model_loading.py:15-96]()

---

## 6. Force Flip Invariance

The tests in `tests/test_force_flip_invariance.py` ensure that symmetry constraints hold throughout the entire forecast horizon, including autoregressive rollouts [tests/test_force_flip_invariance.py:15-29]().

*   **Autoregressive Symmetrization**: Verifies the relation `forecast(-x) == -flip_quantile(forecast(x))` over horizons exceeding the output patch length (e.g., 256 steps where the autoregressive decoder loop is invoked) [tests/test_force_flip_invariance.py:32-73](). This catches regressions where quantile flipping was omitted on autoregressive decoding steps [tests/test_force_flip_invariance.py:36-37]().

Sources: [tests/test_force_flip_invariance.py:15-73]()

---

## 7. Summary of Critical Test Suites

| Test Module | Primary Target | Key Invariants Locked Down |
| :--- | :--- | :--- |
| `test_base_utils.py` | `timesfm_2p5_base.py` | Leading NaN stripping, gap interpolation, dtype preservation. |
| `test_configs.py` | `configs.py` | Immutability (`frozen`), default hyperparameters, head divisibility. |
| `test_torch_layers.py` | `timesfm/torch/dense.py` | Shape guarantees, residual paths, activation validation, RMSNorm. |
| `test_torch_utils.py` | `timesfm/torch/util.py` | Welford online running stats, mask exclusion, RevIN roundtrip identity. |
| `test_model_loading.py` | `timesfm_2p5_torch.py` | Safetensors checkpoint loading, `from_pretrained`, `torch_compile` binding. |
| `test_force_flip_invariance.py` | `timesfm_2p5_torch.py` | Sign-flip symmetry across multi-patch autoregressive decoding. |

Sources: [tests/test_base_utils.py:15-168](), [tests/test_configs.py:15-196](), [tests/test_torch_layers.py:15-200](), [tests/test_torch_utils.py:15-191](), [tests/test_model_loading.py:15-96](), [tests/test_force_flip_invariance.py:15-73]()

---

