<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 2 TimesFM 3.0 Architecture (PyTorch Backend) · fetched 2026-11-19 -->

# TimesFM 3.0 Architecture (PyTorch Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/torch/__init__.py](src/timesfm3/torch/__init__.py)
- [src/timesfm3/torch/configs.py](src/timesfm3/torch/configs.py)
- [src/timesfm3/torch/model.py](src/timesfm3/torch/model.py)

</details>



## Purpose and Scope

This page provides a technical overview of the **TimesFM 3.0** PyTorch implementation located in `src/timesfm3/torch/`. TimesFM 3.0 represents a major evolution from earlier versions by introducing native multivariate forecasting, robust covariate handling, a mixing transformer stack with sequence and variate attention, non-autoregressive decoding, and iterative Context Patch Masking (CPM) RevIN refinement. 

As a parent page, this document outlines the high-level system structure, core components, and data flow. For deep technical implementation details, see the respective child pages linked throughout.

Sources:
- [`src/timesfm3/torch/__init__.py:1-38`]()
- [`src/timesfm3/torch/model.py:15-21`]()

---

## Architecture Overview & Code Entity Mapping

The TimesFM 3.0 architecture bridges high-level forecasting abstractions to concrete PyTorch modules across the `src/timesfm3/torch/` package. The diagram below illustrates how user-facing forecasters and evaluators orchestrate core models, transformer layers, and normalization utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Forecaster API"] --> B["Core Model Stack"]
        B --> C["Mixing Transformer"]
        C --> D["Normalization & Primitives"]
    end

    subgraph "Code Entity Space"
        A2["TimesFM3Forecaster / TimesFM3Evaluator<br/>src/timesfm3/torch/timesfm3_forecaster.py"] --> B2["TimesFM3Torch<br/>src/timesfm3/torch/model.py"]
        B2 --> C2["StackedMixingTransformer<br/>src/timesfm3/torch/transformer.py"]
        C2 --> D2["ResidualBlock & PerDimScale<br/>src/timesfm3/torch/dense.py & normalization.py"]
        B2 --> E2["CPM / RevIN Refinement<br/>src/timesfm3/torch/cpm_revin_refine.py"]
    end

    A -.-> A2
    B -.-> B2
    C -.-> C2
    D -.-> D2
```

Sources:
- [`src/timesfm3/torch/__init__.py:15-38`]()
- [`src/timesfm3/torch/model.py:37-41`]()

---

## 2.1. Forecaster API (`TimesFM3Forecaster`)

The user-facing forecasting interface is centered around `TimesFM3Forecaster` and `TimesFM3Evaluator`, defined along with `ModelConfig` and `ForecastOutput` in `src/timesfm3/torch/timesfm3_forecaster.py`. These classes manage model weight loading from Hugging Face (`from_pretrained`), input preprocessing, missing value interpolation, z-normalization, symmetric averaging, batching, padding modes, and output quantile sorting and positivity constraints.

For details, see [Forecaster API (TimesFM3Forecaster)](#2.1).

### 2.1.1. Evaluator and Variate Chunking

To handle large-scale benchmarking and massive multivariate panels, `TimesFM3Evaluator` (defined in `src/timesfm3/torch/evaluator.py`) provides benchmark-locked defaults, univariate unrolling, covariate subsampling, and automatic variate chunking when input variates exceed `_MAX_VARIATES_PER_FORWARD`, followed by result concatenation.

For details, see [Evaluator and Variate Chunking](#2.1.1).

### 2.1.2. Multivariate and Covariate Inputs

TimesFM 3.0 supports 1D and multi-variate `(num_variates, context)` tensors, as well as `past_only_covariates` and `past_future_covariates`. This section governs window alignment, truncation, and quantile forecast generation.

For details, see [Multivariate and Covariate Inputs](#2.1.2).

Sources:
- [`src/timesfm3/torch/__init__.py:18-25`]()
- [`src/timesfm3/torch/model.py:37-76`]()

---

## 2.2. TimesFM3Torch Model

The core inference model `TimesFM3Torch` is implemented in `src/timesfm3/torch/model.py`. It integrates model construction from configuration dataclasses, a pre-transformer residual block, the stacked transformer module, an output projection head, and a forward pass supporting non-autoregressive decoding, padding, stitching, and linear detrending. It also inherits from Hugging Face `PyTorchModelHubMixin` for weight saving and loading.

For details, see [TimesFM3Torch Model](#2.2).

```mermaid
graph TD
    subgraph "Model Pipeline"
        Input["Raw Input Tensors"] --> Detrend["Linear Detrending<br/>src/timesfm3/torch/model.py"]
        Detrend --> ResBlock["Pre-Transformer ResidualBlock<br/>src/timesfm3/torch/dense.py"]
        ResBlock --> Trans["StackedMixingTransformer<br/>src/timesfm3/torch/transformer.py"]
        Trans --> Head["Output Projection Head<br/>nn.Linear"]
        Head --> Stitch["Patch Stitching & Quantiles<br/>src/timesfm3/torch/model.py"]
    end
```

Sources:
- [`src/timesfm3/torch/model.py:37-160`]()

---

## 2.3. Mixing Transformer Stack

The transformer stack in `src/timesfm3/torch/transformer.py` implements attention masking (`make_attn_mask`, `make_segment_mask`), Rotary Positional Embeddings (`RotaryPositionalEmbedding`), and Multi-Head Attention with QK-normalization, `PerDimScale`, and KV caching (`DecodeCache`). The `MixingTransformer` combines sequence-dimension and variate-dimension attention, wrapped in `StackedMixingTransformer` with support for Scaled Dot-Product Attention (SDPA).

For details, see [Mixing Transformer Stack](#2.3).

Sources:
- [`src/timesfm3/torch/configs.py:35-59`]()
- [`src/timesfm3/torch/__init__.py:17-35`]()

---

## 2.4. Primitives, Utilities and Configs

Utility functions, activation helpers, and core primitives reside across `src/timesfm3/torch/util.py`, `transformations.py`, `dense.py`, and `normalization.py`. Configuration classes (`ResidualBlockConfig`, `TransformerConfig`, `StackedTransformersConfig`) are defined in `src/timesfm3/torch/configs.py` using frozen dataclasses.

For details, see [Primitives, Utilities and Configs](#2.4).

Sources:
- [`src/timesfm3/torch/configs.py:21-67`]()

---

## 2.5. RevIN and CPM Refinement

TimesFM 3.0 utilizes Reversible Instance Normalization (RevIN) alongside an iterative Context Patch Masking (CPM) refinement loop implemented in `src/timesfm3/torch/cpm_revin_refine.py`. This mechanism addresses failures of frozen running statistics on CPM-masked patches via an iterative statistics carry loop and value clipping.

For details, see [RevIN and CPM Refinement](#2.5).

Sources:
- [`src/timesfm3/torch/model.py:34-34`]()

---

