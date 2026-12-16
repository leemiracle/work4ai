<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 8 Model Versions and Evolution · fetched 2026-11-24 -->

# Model Versions and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [v1/README.md](v1/README.md)

</details>





## Purpose and Scope

This document traces the evolution of the TimesFM foundation model family across its major releases: Version 1.0, Version 2.0, Version 2.5, and the current Version 3.0. It provides a high-level overview of parameter counts, context length expansions, architectural milestones (such as the removal of the frequency indicator, introduction of continuous quantile heads, and native multivariate and covariate support), and code organization. 

For detailed information on legacy implementations, see [v1 Archive (TimesFM 1.0 and 2.0)](#8.1). For upgrade pathways and API changes, see [Migration Guide](#8.2).

**Sources:** [README.md:1-67](), [v1/README.md:1-44]()

---

## Version Timeline and Key Changes

The following table summarizes the primary characteristics, parameter counts, context limits, and features across all TimesFM versions:

| Feature / Metric | TimesFM 1.0 | TimesFM 2.0 | TimesFM 2.5 | TimesFM 3.0 (Current) |
|------------------|-------------|-------------|-------------|-----------------------|
| **Parameters** | ~200M | ~500M | ~200M | ~200M+ (Expanded) |
| **Context Length** | 512 | 2,048 | 16,384 | 16,384+ |
| **Multivariate Support** | Univariate only | Univariate only | Univariate only | **Native Multivariate** |
| **Covariate Support** | None (Zero-shot XReg later) | XReg (External Regressor) | XReg (External Regressor) | **Native Past & Future Covariates** |
| **Quantile Forecasting** | Experimental | Experimental | Continuous (30M head) | Continuous Quantile Head |
| **Frequency Indicator** | Optional | Optional | **Removed** | **Removed** |
| **Package / Code Path** | `v1/` | `v1/` | `src/timesfm/` | `src/timesfm3/` |
| **Frameworks** | JAX/Flax (Pax) | JAX/Flax (Pax) | PyTorch & Flax | PyTorch & MLX |
| **Weights License** | Apache-2.0 | Apache-2.0 | Apache-2.0 | `timesfm-non-commercial-license-v1.0` |

**Sources:** [README.md:25-66](), [v1/README.md:30-44]()

---

## Version Architecture Evolution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        V1[""TimesFM1.0/2.0""]
        V25[""TimesFM2.5""]
        V3[""TimesFM3.0""]
    end

    subgraph "CodeEntitySpace"
        V1_DIR[""v1/""]
        SRC_2P5[""src/timesfm/""]
        SRC_3_TORCH[""src/timesfm3/torch/""]
        SRC_3_MLX[""src/timesfm3/mlx/""]
    end

    V1 --> V1_DIR
    V25 --> SRC_2P5
    V3 --> SRC_3_TORCH
    V3 --> SRC_3_MLX
```

**Caption:** Mapping of natural language version names to core implementation directories in the repository.

**Sources:** [README.md:25-33](), [src/timesfm/__init__.py:1-34]()

---

## TimesFM 1.0 and 2.0 (Archived)

TimesFM 1.0 and 2.0 established the decoder-only foundation model paradigm for time series forecasting using patched input representations [v1/README.md:30-44](). Version 1.0 supported context lengths up to 512 tokens, while Version 2.0 scaled the parameter count to 500M and extended the context window to 2,048 tokens [v1/README.md:30-44](). Both versions relied on an optional frequency indicator passed to the model and were implemented primarily via Google's `paxml` and `praxis` frameworks [v1/README.md:30-44]().

For installation instructions and legacy code details, see [v1 Archive (TimesFM 1.0 and 2.0)](#8.1).

**Sources:** [README.md:27-32](), [v1/README.md:30-44]()

---

## TimesFM 2.5 (Archived Current Package)

TimesFM 2.5 optimized efficiency by returning to a 200M parameter footprint while extending the maximum context length to 16,384 tokens [README.md:96-108](). Key architectural introductions included:
- **Removal of Frequency Indicator:** Eliminating explicit frequency metadata requirements [README.md:106]().
- **Continuous Quantile Head:** An optional 30M parameter head supporting probabilistic forecasts up to 1,000 horizons [README.md:104-105]().
- **Multi-Framework Support:** Native modules for both PyTorch and Flax/JAX backends under `src/timesfm/` [src/timesfm/__init__.py:1-34]().

For upgrade patterns, see [Migration Guide](#8.2).

**Sources:** [README.md:96-118](), [pyproject.toml:1-50]()

---

## TimesFM 3.0 (Current Release)

TimesFM 3.0 introduces a split backend architecture, with implementations for PyTorch (`src/timesfm3/torch/`) and MLX (`src/timesfm3/mlx/`), and major new capabilities:
- **Native Multivariate Forecasting:** Seamlessly handles multi-channel series alongside traditional univariate inputs [README.md:38-50]().
- **Flexible Covariate Support:** Built-in handling for past-only and past-and-future dynamic covariates without requiring external wrapper libraries like XReg [README.md:38-50]().
- **Top Benchmark Performance:** Achieves rank #1 across fev-bench, TIME, and GIFT-Eval benchmarks [README.md:51-57]().
- **Licensing Notice:** Note that while the codebase is Apache-2.0, the TimesFM 3.0 pretrained weights are distributed under `timesfm-non-commercial-license-v1.0` [README.md:60-65]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T3_FORECASTER[""TimesFM3Forecaster""]
        T3_EVALUATOR[""TimesFM3Evaluator""]
    end

    subgraph "CodeEntitySpace"
        T3_TORCH_FORECASTER[""src/timesfm3/torch/timesfm3_forecaster.py""]
        T3_MLX_FORECASTER[""src/timesfm3/mlx/timesfm3_forecaster.py""]
        T3_TORCH_EVALUATOR[""src/timesfm3/torch/evaluator.py""]
        T3_MODEL_CONFIG[""src/timesfm3/torch/configs.py::ModelConfig""]
    end

    T3_FORECASTER --> T3_TORCH_FORECASTER
    T3_FORECASTER --> T3_MLX_FORECASTER
    T3_EVALUATOR --> T3_TORCH_EVALUATOR
    T3_EVALUATOR --> T3_MODEL_CONFIG
```

**Caption:** TimesFM 3.0 core execution classes (`TimesFM3Forecaster`, `TimesFM3Evaluator`) mapped to their underlying source files and configuration.

**Sources:** [README.md:36-67](), [src/timesfm/__init__.py:31-34]()

---

## Child Pages and Migration

For detailed technical dives and migration paths between these versions, refer to the child pages:
- **[v1 Archive (TimesFM 1.0 and 2.0)](#8.1)** — Detailed exploration of the legacy `v1/` codebase.
- **[Migration Guide](#8.2)** — Step-by-step instructions for migrating from v1/v2 to 2.5 and subsequently to 3.0.

**Sources:** [README.md:27-32](), [src/timesfm/__init__.py:1-34]()

---

