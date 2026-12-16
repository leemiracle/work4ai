<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 9 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)
- [src/timesfm3/mlx/dense.py](src/timesfm3/mlx/dense.py)
- [src/timesfm3/mlx/model_parity_test.py](src/timesfm3/mlx/model_parity_test.py)
- [src/timesfm3/mlx/transformer.py](src/timesfm3/mlx/transformer.py)
- [src/timesfm3/torch/util.py](src/timesfm3/torch/util.py)

</details>



This glossary defines codebase-specific terms, domain concepts, and architectural components across both TimesFM 2.5 (`src/timesfm/`) and TimesFM 3.0 (`src/timesfm3/`). It serves as an authoritative reference for onboarding engineers to understand the implementation details, mathematical abstractions, and configuration flags used throughout the repository.

---

## 1. Core Forecasting Concepts

### Patch / Input Patch Length (`input_patch_length`)
TimesFM processes time series data by grouping contiguous time steps into non-overlapping or overlapping segments known as patches. This reduces the effective sequence length fed into the transformer stack and allows the model to capture local temporal dynamics efficiently.
*   **Input Patch Length**: The number of time steps contained within a single input patch (`p`). In TimesFM 3.0, the default input patch length is `32` [src/timesfm3/mlx/configs.py:22-22](). In TimesFM 2.5, input patches are also fixed to `32` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:89-89]().
*   **Output Patch Length**: The number of horizon steps predicted per decoding step (`o`). TimesFM 3.0 uses `64` [src/timesfm3/mlx/configs.py:23-23](), whereas TimesFM 2.5 uses `128` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:90-90]().

**Sources:** [src/timesfm3/mlx/configs.py:21-66](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:84-132]()

### RevIN (Reversible Instance Normalization)
A normalization technique used to mitigate non-stationarity in time series forecasting. RevIN normalizes the input context by subtracting its mean and dividing by its standard deviation before feeding it into the core transformer, and subsequently "denormalizes" the model's predictions using the stored statistics.
*   **TimesFM 2.5**: Implemented in backend utility functions [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:33-33]() and [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:41-41]().
*   **TimesFM 3.0**: Integrated into running statistics and feature scaling routines [src/timesfm3/torch/util.py:102-160]().

**Sources:** [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:33-33](), [src/timesfm3/torch/util.py:102-160]()

### CPM (Continuous Patch Masking) & Iterative RevIN Refinement
When patches are masked or partially observed (such as in Continuous Patch Masking or irregular sampling), standard global RevIN statistics computed over the entire context fail because masked tokens distort the mean and variance calculation.
*   **Iterative CPM RevIN Refinement**: TimesFM 3.0 implements an iterative statistics carry loop (`cpm_revin_refine.py`) that dynamically updates running mean and variance across patches while ignoring masked entries.
*   **Flag**: `use_iterative_cpm_revin` in `ModelConfig` [src/timesfm3/mlx/configs.py:53-53]().

**Sources:** [src/timesfm3/mlx/configs.py:53-53]()

### Z-Norm (Z-Normalization)
A scaling transformation that standardizes time series values to have a mean of `0` and a standard deviation of `1`.
*   **Implementation**: Computed via `_znorm_stats` [src/timesfm3/torch/timesfm3_forecaster.py:165-174]() where standard deviations falling below `_SIGMA_THRESHOLD` ($10^{-7}$) are clamped to `1.0` to prevent division by zero.
*   **Flag**: `use_znorm` in `ModelConfig` [src/timesfm3/mlx/configs.py:50-50]().

**Sources:** [src/timesfm3/torch/timesfm3_forecaster.py:165-174](), [src/timesfm3/mlx/configs.py:50-50]()

### Symmetric Averaging
A data augmentation or inference-time stabilization technique where a time series and its vertically flipped counterpart (or multiple augmentations) are processed, and their predictions are averaged symmetrically to improve robustness against scale and sign drift.
*   **Flag**: `use_symmetric_averaging` in `TimesFM3Forecaster.predict_batch` [README.md:177-177]().

**Sources:** [README.md:177-177]()

### Backcast
The model's reconstruction or prediction over the historical input context window. Returning the backcast allows inspecting how well the foundation model interprets the historical data before evaluating the true future forecast horizon.
*   **Flag**: Controlled via `return_backcast` in `ForecastConfig` [src/timesfm/configs.py:48-48]().

**Sources:** [src/timesfm/configs.py:22-61]()

### Stitching
A mechanism in TimesFM 3.0 that combines predictions or patch representations across multiple segments or overlapping windows smoothly, preventing boundary artifacts between input context patches and output horizon patches.
*   **Flag**: Controlled via `use_stitching` in `ModelConfig` [src/timesfm3/mlx/configs.py:48-48]().

**Sources:** [src/timesfm3/mlx/configs.py:48-48]()

### Linear Detrending
A preprocessing step that removes a linear trend from the input time series prior to transformer processing, and adds the projected trend back to the final forecast. This helps stationary-biased attention layers focus on cyclical and residual variations.
*   **Flag**: Controlled via `use_linear_detrending` in `ModelConfig` [src/timesfm3/mlx/configs.py:49-49]().

**Sources:** [src/timesfm3/mlx/configs.py:49-49]()

---

## 2. Architectural Components & Mechanisms

### Variate Attention
An attention mechanism in TimesFM 3.0 that operates across multiple variates (dimensions) simultaneously in multivariate forecasting tasks, enabling cross-channel dependency modeling alongside temporal self-attention.
*   **Flag**: Controlled via `use_variate_attention` in `ModelConfig` [src/timesfm3/mlx/configs.py:47-47]().
*   **Implementation**: Within `MixingTransformer` [src/timesfm3/mlx/transformer.py:122-157](), where it transposes the input to attend over variates.

**Sources:** [src/timesfm3/mlx/configs.py:47-47](), [src/timesfm3/mlx/transformer.py:122-157]()

### Sequence Attention
The standard self-attention mechanism applied along the time (sequence) dimension within each variate.
*   **Implementation**: Within `MixingTransformer` [src/timesfm3/mlx/transformer.py:144-147](), where it operates on `(b * v, n, d)` reshaped input.

**Sources:** [src/timesfm3/mlx/transformer.py:144-147]()

### DecodeCache
A stateful caching structure used during autoregressive decoding to store historical Key and Value tensors for every transformer layer, avoiding redundant re-computation of attention keys and values over previously processed patches.
*   **Class**: `DecodeCache` defined in `src/timesfm3/torch/util.py` [src/timesfm3/torch/util.py:36-52]() and its counterpart in 2.5 torch [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:151-171]().
*   **Attributes**: `next_index`, `num_front_masked`, `key`, and `value` [src/timesfm3/torch/util.py:39-51]().

**Sources:** [src/timesfm3/torch/util.py:36-52](), [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:151-171]()

### Prefill vs. Autoregressive Decode
*   **Prefill**: The initial forward pass where the model consumes the entire historical context window in parallel, populating the `DecodeCache` across all transformer layers.
*   **Autoregressive Decode**: The iterative inference loop where the model generates future output patches step-by-step, appending newly generated tokens to the cache.

**Sources:** [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:122-210]()

### PerDimScale (Per-Dimension Scaling)
A normalization and scaling primitive applied to hidden states to stabilize variance across high-dimensional projection layers.
*   **Class**: `PerDimScale` in MLX backend [src/timesfm3/mlx/normalization.py:30-39]() and used in `MultiHeadAttention` [src/timesfm3/mlx/transformer.py:98-98]().

**Sources:** [src/timesfm3/mlx/normalization.py:30-39](), [src/timesfm3/mlx/transformer.py:98-98]()

### RoPE (Rotary Positional Embeddings)
A positional encoding technique that encodes relative positions by rotating the Query and Key vectors in complex planes, supporting flexible context lengths and length extrapolation.
*   **Function**: `rope` in MLX backend [src/timesfm3/mlx/transformer.py:38-54]().
*   **Config**: Configured via `use_rotary_position_embeddings` [src/timesfm/configs.py:95-95]() or `use_rope_seq` / `use_rope_var` [src/timesfm3/mlx/configs.py:45-46]().

**Sources:** [src/timesfm/configs.py:85-98](), [src/timesfm3/mlx/configs.py:45-46](), [src/timesfm3/mlx/transformer.py:38-54]()

### QK-Norm (Query-Key Normalization)
Applying RMSNorm directly to Query and Key tensors prior to computing attention matrix dot products, preventing attention score explosion in deep transformer stacks.
*   **Config**: Controlled by `qk_norm` [src/timesfm/configs.py:93-93]().
*   **Implementation**: `query_ln` and `key_ln` in `MultiHeadAttention` [src/timesfm3/mlx/transformer.py:75-76]().

**Sources:** [src/timesfm/configs.py:85-98](), [src/timesfm3/mlx/transformer.py:75-76]()

---

## 3. Quantiles & Uncertainty

### Continuous Quantile Head
A dedicated output head designed to predict a continuous distribution of quantiles rather than discrete quantile bins, mitigating quantile collapse and producing smooth uncertainty intervals.
*   **Flag**: `use_continuous_quantile_head` in `ForecastConfig` [src/timesfm/configs.py:40-41]().

**Sources:** [src/timesfm/configs.py:22-61]()

### Quantile Crossing
An undesirable pathology in probabilistic forecasting where predicted lower quantiles (e.g., 10th percentile) exceed higher quantiles (e.g., 90th percentile) due to independent regression outputs.
*   **Correction**: Mitigated via the `fix_quantile_crossing` flag [src/timesfm/configs.py:47-47]().

**Sources:** [src/timesfm/configs.py:22-61]()

### Force Flip Invariance
A mathematical invariance property ensuring that if an input time series $X$ is scaled by $-1$ (flipped), the model's prediction transformations obey expected reflection symmetry: $\text{TimesFM}(aX + b) = a \cdot \text{TimesFM}(X) + b$ for all real $a$.
*   **Flag**: `force_flip_invariance` in `ForecastConfig` [src/timesfm/configs.py:42-44]().

**Sources:** [src/timesfm/configs.py:22-61]()

---

## 4. Covariates & External Regressors

### XReg Modes (External Regressors)
TimesFM supports exogenous covariates (dynamic numerical, dynamic categorical, static numerical, and static categorical) via in-context regression.
*   **Modes**: Defined by `XRegMode` as either `"timesfm + xreg"` or `"xreg + timesfm"` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:30-30](), specifying the combination order of time series foundation model predictions and linear covariate ridge regression residuals.

**Sources:** [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:30-30]()

### Past-Only vs. Past-Future Covariates
*   **Past-Only Covariates**: Exogenous variables known only up to the present (historical context window) and unavailable across the future forecast horizon.
*   **Past-Future Covariates**: Exogenous variables known both historically and across the future horizon (such as calendar features, holidays, or scheduled promotions).
*   **TimesFM 3.0**: Supports both types natively [README.md:49-50]().

**Sources:** [README.md:49-50]()

### Global Context (`global_context`)
In TimesFM 3.0, `global_context` refers to the maximum context length the model can process. Inputs longer than this are truncated.
*   **Field**: `global_context` in `ModelConfig` [src/timesfm3/mlx/configs.py:24-24]().

**Sources:** [src/timesfm3/mlx/configs.py:24-24]()

---

## 5. Configuration & Serialization

### ModelConfig (`_ModelConfig`)
The primary dataclass configuring TimesFM 3.0 forecaster instances, including checkpoint paths, patch lengths, quantiles, device selection, and algorithmic flags (`use_stitching`, `use_linear_detrending`, `use_iterative_cpm_revin`, etc.).
*   **Definition**: `src/timesfm3/mlx/configs.py` [src/timesfm3/mlx/configs.py:21-66]().

**Sources:** [src/timesfm3/mlx/configs.py:21-66]()

### ForecastConfig
The configuration dataclass for TimesFM 2.5 controlling inference execution parameters like `max_context`, `max_horizon`, `normalize_inputs`, `per_core_batch_size`, and quantile correction flags.
*   **Definition**: `src/timesfm/configs.py` [src/timesfm/configs.py:21-61]().

**Sources:** [src/timesfm/configs.py:21-61]()

### Safetensors vs. Orbax
*   **Safetensors**: Fast, safe serialization format used for PyTorch weight distribution (TimesFM 3.0 and PyTorch 2.5). Used for MLX backend weight loading [src/timesfm3/mlx/model_parity_test.py:164-169]().
*   **Orbax**: Checkpoint management library used primarily by JAX/Flax backends in TimesFM 2.5.

**Sources:** [src/timesfm3/mlx/model_parity_test.py:164-169](), [src/timesfm/configs.py:1-62]()

### Per-Core Batch Size (`per_core_batch_size`)
The inference batch size allocated per hardware accelerator core (GPU/TPU) during distributed evaluation.
*   **Field**: `per_core_batch_size` [src/timesfm/configs.py:38-39](), [README.md:167-167]().

**Sources:** [src/timesfm/configs.py:38-39](), [README.md:167-167]()

---

## 6. Backend Specifics

### MLX Backend
A PyTorch-free, native MLX implementation of TimesFM 3.0 designed for Apple Silicon, aiming for numerical parity with the PyTorch backend.
*   **Location**: `src/timesfm3/mlx/` [src/timesfm3/mlx/transformer.py:15-19]().
*   **Installation**: `pip install timesfm[mlx]` [README.md:127-128]().

**Sources:** [src/timesfm3/mlx/transformer.py:15-19](), [README.md:127-128]()

### Parity Test
A suite of tests designed to ensure numerical equivalence between the PyTorch and MLX implementations of TimesFM 3.0.
*   **Location**: `src/timesfm3/mlx/model_parity_test.py` [src/timesfm3/mlx/model_parity_test.py:15-27]().
*   **Mechanism**: Builds tiny models, transplants PyTorch weights to MLX via safetensors, and compares `decode()` outputs [src/timesfm3/mlx/model_parity_test.py:162-188]().

**Sources:** [src/timesfm3/mlx/model_parity_test.py:15-27](), [src/timesfm3/mlx/model_parity_test.py:162-188]()

### Shim / Re-export
Modules or functions that provide a compatibility layer or re-expose functionality from one part of the codebase (e.g., `timesfm3.torch`) at a higher level (e.g., `timesfm3` root) to simplify imports or maintain backward compatibility.
*   **Example**: `src/timesfm/__init__.py` conditionally imports and re-exports `TimesFM3Forecaster` and `TimesFM3Torch` [src/timesfm/__init__.py:32-34]().

**Sources:** [src/timesfm/__init__.py:32-34]()

---

## 7. Natural-to-Code Mapping Diagrams

The following diagrams bridge natural language concepts to their concrete code entities in the repository.

**Core Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NC1["Reversible Instance Normalization"]
        NC2["Autoregressive KV Cache"]
        NC3["External Regressors"]
        NC4["Model Hyperparameters"]
        NC5["Rotary Positional Embeddings"]
        NC6["Query-Key Normalization"]
        NC7["Per-Dimension Scaling"]
    end

    subgraph "Code Entity Space"
        CE1["torch/util.get_running_stats"]
        CE2["torch/util.DecodeCache"]
        CE3["utils/xreg_lib.py"]
        CE4["mlx/configs.TimesFM3MlxConfig"]
        CE5["mlx/transformer.rope"]
        CE6["mlx/transformer.MultiHeadAttention.query_ln"]
        CE7["mlx/normalization.PerDimScale"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
    NC5 --> CE5
    NC6 --> CE6
    NC7 --> CE7
```
**Sources:** [src/timesfm3/torch/util.py:36-160](), [src/timesfm/utils/xreg_lib.py:72-96](), [src/timesfm3/mlx/configs.py:21-66](), [src/timesfm3/mlx/transformer.py:38-54](), [src/timesfm3/mlx/transformer.py:75-76](), [src/timesfm3/mlx/normalization.py:30-39]()

**Configuration Structure Mapping**
```mermaid
graph LR
    subgraph "Configuration Domain"
        CF1["Forecast Horizon & Context"]
        CF2["Transformer Backbone Layers"]
        CF3["Residual MLP Blocks"]
        CF4["MLX Model Configuration"]
    end

    subgraph "Dataclass Definitions"
        DC1["configs.ForecastConfig"]
        DC2["configs.StackedTransformersConfig"]
        DC3["configs.ResidualBlockConfig"]
        DC4["mlx/configs.TimesFM3MlxConfig"]
    end

    CF1 --> DC1
    CF2 --> DC2
    CF3 --> DC3
    CF4 --> DC4
```
**Sources:** [src/timesfm/configs.py:21-105](), [src/timesfm3/mlx/configs.py:21-66]()