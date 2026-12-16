<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Unit Tests: TimesFM 3.0 · fetched 2026-11-19 -->

# Unit Tests: TimesFM 3.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/backward_compat_test.py](src/timesfm3/backward_compat_test.py)
- [src/timesfm3/torch/cpm_revin_refine_test.py](src/timesfm3/torch/cpm_revin_refine_test.py)
- [src/timesfm3/torch/model_test.py](src/timesfm3/torch/model_test.py)
- [src/timesfm3/torch/primitives_test.py](src/timesfm3/torch/primitives_test.py)
- [src/timesfm3/torch/timesfm3_forecaster_test.py](src/timesfm3/torch/timesfm3_forecaster_test.py)
- [src/timesfm3/torch/transformer_test.py](src/timesfm3/torch/transformer_test.py)

</details>



This page documents the test suite for the TimesFM 3.0 PyTorch implementation (`src/timesfm3`). These unit tests validate the core primitives, transformer building blocks, iterative CPM RevIN refinement, and the end-to-end forecasting pipeline (`TimesFM3Forecaster` and `TimesFM3Evaluator`) using lightweight mocks and synthetic inputs [src/timesfm3/timesfm3_forecaster_test.py:15-50](), [src/timesfm3/torch/primitives_test.py:15-30](), [src/timesfm3/torch/transformer_test.py:15-25](), [src/timesfm3/torch/cpm_revin_refine_test.py:15-23]().

---

## 1. Primitives Test Suite (`primitives_test.py`)

The file `src/timesfm3/torch/primitives_test.py` tests framework-agnostic utilities and neural network building blocks [src/timesfm3/torch/primitives_test.py:15-28]().

*   **TransformationsTest**: Validates reversible transforms (`signed_log`, `signed_sqrt`, `identity`) and their inverses, as well as `max_output` clipping limits [src/timesfm3/torch/primitives_test.py:30-77]().
*   **NormalizationTest**: Verifies `PerDimScale` scaling invariants against expected softplus and dimension scaling factors [src/timesfm3/torch/primitives_test.py:79-95]().
*   **ResidualBlockTest**: Tests `ResidualBlock` across 2D/3D tensors, ensuring correct shape handling, identity versus projection skip connections, pre-normalization options (`rms`, `none`), and activation functions [src/timesfm3/torch/primitives_test.py:97-148]().
*   **UtilTest**: Tests activation helpers (`relu`, `silu`, `swish`), `DecodeCache` initialization tensors, and batched running statistics (`update_running_stats`, `get_running_stats`) [src/timesfm3/torch/primitives_test.py:150-208]().

Sources: [src/timesfm3/torch/primitives_test.py:15-208]()

---

## 2. Transformer Test Suite (`transformer_test.py`)

The file `src/timesfm3/torch/transformer_test.py` validates the attention mechanisms, positional encodings, and mixing transformer stacks [src/timesfm3/torch/transformer_test.py:15-24]().

*   **MaskTest**: Checks `make_attn_mask` for causal and masked KV positions, and `make_segment_mask` for segment boundary isolation [src/timesfm3/torch/transformer_test.py:26-48]().
*   **RotaryPositionalEmbeddingTest**: Tests `RotaryPositionalEmbedding` (RoPE) forward passes on 3D/4D tensors with default and explicit position indices [src/timesfm3/torch/transformer_test.py:50-63]().
*   **MultiHeadAttentionTest**: Verifies `MultiHeadAttention` (MHA) in full forward mode, KV-cache decoding, and heterogeneous batch decoding where different batch elements maintain independent sequence offsets without corrupting the cache [src/timesfm3/torch/transformer_test.py:65-162]().
*   **MixingTransformerTest & StackedMixingTransformerTest**: Validates full sequence and variate mixing layers with SDPA and positional embeddings [src/timesfm3/torch/transformer_test.py:164-190]().

Sources: [src/timesfm3/torch/transformer_test.py:15-190]()

---

## 3. Model Test Suite (`model_test.py`)

The file `src/timesfm3/torch/model_test.py` tests the `TimesFM3Torch` model's forward pass, decoding capabilities, and serialization [src/timesfm3/torch/model_test.py:15-23]().

*   **`setUp`**: Initializes a `TimesFM3Torch` model with specific `ResidualBlockConfig` and `StackedTransformersConfig` for testing [src/timesfm3/torch/model_test.py:25-63]().
*   **`test_forward_pass_training_dict`**: Verifies the model's forward pass with a dictionary of inputs, asserting the output `logits` shape [src/timesfm3/torch/model_test.py:65-82]().
*   **`test_decode_univariate`**: Tests the `decode` method for univariate forecasting, checking the output shape and finiteness of values [src/timesfm3/torch/model_test.py:84-92]().
*   **`test_decode_multivariate_with_covariates`**: Validates multivariate decoding with past-only and past-future covariates, ensuring correct output shape and finite values [src/timesfm3/torch/model_test.py:94-112]().
*   **`test_save_and_from_pretrained`**: Confirms that the model can be saved to a temporary directory and loaded back using `from_pretrained`, with numerical parity between the original and loaded model's decode outputs [src/timesfm3/torch/model_test.py:113-136]().

Sources: [src/timesfm3/torch/model_test.py:15-139]()

---

## 4. CPM RevIN Refine Test (`cpm_revin_refine_test.py`)

The file `src/timesfm3/torch/cpm_revin_refine_test.py` tests the iterative context patch masking (CPM) Reversible Instance Normalization refinement loop [src/timesfm3/torch/cpm_revin_refine_test.py:15-23]().

*   **`test_shape`**: Confirms output tensor shapes for refined mean and sigma [src/timesfm3/torch/cpm_revin_refine_test.py:26-48]().
*   **`test_no_cpm_mask_identity`**: Verifies that when no patches are CPM-masked, the refined statistics match the input statistics identically [src/timesfm3/torch/cpm_revin_refine_test.py:50-74]().
*   **`test_cpm_mask_modifies_cpm_positions_only`**: Ensures that unmasked context patches remain unchanged while CPM-masked patches undergo iterative statistic recalculation, yielding finite and valid positive scale outputs [src/timesfm3/torch/cpm_revin_refine_test.py:75-120]().

Sources: [src/timesfm3/torch/cpm_revin_refine_test.py:15-122]()

---

## 5. Forecaster & Covariate Window Tests (`timesfm3_forecaster_test.py`)

The file `src/timesfm3/torch/timesfm3_forecaster_test.py` tests `TimesFM3Forecaster`, input preprocessing helpers, and model serialization [src/timesfm3/torch/timesfm3_forecaster_test.py:15-52]().

*   **Interpolation & Stats**: Tests `linear_interpolation` (including all-NaN edge cases), `_znorm_stats`, and `_is_nonnegative` [src/timesfm3/torch/timesfm3_forecaster_test.py:63-84]().
*   **Mock Forecasting (`FakeModel`)**: Uses `FakeModel` to test univariate and multivariate forecasting with past-only and past-future covariates [src/timesfm3/torch/timesfm3_forecaster_test.py:28-124]().
*   **Query Padding and Truncation**: Validates `_Query.format` when context length is shorter than or longer than the expected model context length [src/timesfm3/torch/timesfm3_forecaster_test.py:125-154]().
*   **Serialization Round-Trip**: Tests saving a miniature `TimesFM3Torch` model via `save_pretrained` and loading it back via `TimesFM3Forecaster.from_pretrained` [src/timesfm3/torch/timesfm3_forecaster_test.py:155-195]().

Sources: [src/timesfm3/torch/timesfm3_forecaster_test.py:15-195]()

---

## 6. Backward Compatibility Test (`backward_compat_test.py`)

The `src/timesfm3/backward_compat_test.py` module ensures that legacy import paths for `timesfm3` modules still resolve correctly to their new locations within `timesfm3.torch` [src/timesfm3/backward_compat_test.py:15-18](). This is crucial for maintaining backward compatibility after the PyTorch backend was moved into a dedicated `timesfm3.torch` subdirectory.

*   **`_torch_available`**: A helper function to conditionally skip tests if PyTorch is not installed [src/timesfm3/backward_compat_test.py:24-31]().
*   **`BackwardCompatImportTest`**: The main test class, skipped if PyTorch is unavailable [src/timesfm3/backward_compat_test.py:34-35]().
    *   **`test_legacy_named_imports`**: Verifies that specific named imports from the top-level `timesfm3` package (e.g., `from timesfm3.timesfm3_forecaster import TimesFM3Forecaster`) correctly point to their canonical `timesfm3.torch` counterparts [src/timesfm3/backward_compat_test.py:37-50](). It uses `assertIs` to confirm that the imported objects are indeed the same.
    *   **`test_every_moved_module_is_importable`**: Iterates through a list of all modules that were moved to `timesfm3.torch` and attempts to import them using their legacy `timesfm3.<module_name>` path, ensuring that all shims are functional [src/timesfm3/backward_compat_test.py:52-66]().

Sources: [src/timesfm3/backward_compat_test.py:15-69]()

---

## 7. System to Code Mapping

The following diagrams illustrate how the conceptual test modules map to the underlying source files and classes in `src/timesfm3`.

### Primitives and Transformer Mapping

```mermaid
graph TD
    subgraph "Code Entity Space"
        PT[src/timesfm3/torch/primitives_test.py]
        TT[src/timesfm3/torch/transformer_test.py]
        CPMT[src/timesfm3/torch/cpm_revin_refine_test.py]
        
        TR[src/timesfm3/torch/transformations.py]
        NR[src/timesfm3/torch/normalization.py]
        DN[src/timesfm3/torch/dense.py]
        TRSF[src/timesfm3/torch/transformer.py]
        CPMR[src/timesfm3/torch/cpm_revin_refine.py]
    end

    PT --> TR
    PT --> NR
    PT --> DN
    TT --> TRSF
    CPMT --> CPMR
```
Sources: [src/timesfm3/torch/primitives_test.py:20-28](), [src/timesfm3/torch/transformer_test.py:20-23](), [src/timesfm3/torch/cpm_revin_refine_test.py:20-23]()

### Forecaster and Evaluator Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        FT[TimesFM3ForecasterTest src/timesfm3/torch/timesfm3_forecaster_test.py]
        FM[FakeModel src/timesfm3/torch/timesfm3_forecaster_test.py]
        FC[TimesFM3Forecaster src/timesfm3/torch/timesfm3_forecaster.py]
        EV[TimesFM3Evaluator src/timesfm3/torch/evaluator.py]
        MT[TimesFM3TorchTest src/timesfm3/torch/model_test.py]
        TM[TimesFM3Torch src/timesfm3/torch/model.py]
    end

    FT --> FM
    FT --> FC
    EV --> FC
    MT --> TM
    FC --> TM
```
Sources: [src/timesfm3/torch/timesfm3_forecaster_test.py:28-52](), [src/timesfm3/torch/evaluator.py:32-44](), [src/timesfm3/torch/model_test.py:25-63](), [src/timesfm3/torch/timesfm3_forecaster.py:15-52]()

---

## 8. Summary Table of Tests

| Test Module | Test Class / Function | Key Invariants Verified |
| :--- | :--- | :--- |
| `primitives_test.py` | `TransformationsTest`, `NormalizationTest`, `ResidualBlockTest`, `UtilTest` | Reversible transforms, `PerDimScale` factors, `ResidualBlock` skip/prenorm, `DecodeCache` shapes, Welford running stats. |
| `transformer_test.py` | `MaskTest`, `RotaryPositionalEmbeddingTest`, `MultiHeadAttentionTest`, `MixingTransformerTest` | Causal/segment masks, RoPE 3D/4D shapes, MHA KV cache, heterogeneous batch decoding. |
| `model_test.py` | `TimesFM3TorchTest` | Model forward pass, univariate/multivariate decode, covariate handling, `save_pretrained`/`from_pretrained` round-trip. |
| `cpm_revin_refine_test.py` | `CpmRevinRefineTest` | Iterative CPM RevIN shape outputs, no-mask identity, selective CPM patch updates. |
| `timesfm3_forecaster_test.py` | `TimesFM3ForecasterTest`, `FakeModel` | Linear interpolation, z-norm stats, query padding/truncation, multivariate covariate forecasting, local serialization round-trip. |
| `backward_compat_test.py` | `BackwardCompatImportTest` | Legacy `timesfm3.<module>` imports resolve to `timesfm3.torch` modules. |

Sources: [src/timesfm3/torch/primitives_test.py:15-208](), [src/timesfm3/torch/transformer_test.py:15-190](), [src/timesfm3/torch/model_test.py:15-139](), [src/timesfm3/torch/cpm_revin_refine_test.py:15-122](), [src/timesfm3/torch/timesfm3_forecaster_test.py:15-195](), [src/timesfm3/backward_compat_test.py:15-69]()

---

