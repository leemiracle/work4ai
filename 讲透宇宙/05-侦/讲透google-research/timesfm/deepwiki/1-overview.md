<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)

</details>



This page introduces the TimesFM repository, its purpose, and a high-level map of how its components fit together. TimesFM (Time Series Foundation Model) is a pretrained time-series foundation model family developed by Google Research [README.md:1-4](). The current release is **TimesFM 3.0** (featuring both a PyTorch backend and a new MLX backend for Apple Silicon), with archived versions covering 2.5, 2.0, and 1.0 [README.md:25-33](), [pyproject.toml:26-30](). 

For installation instructions, see [Installation and Setup](#1.1). For details on the directory layout, see [Repository Structure](#1.2). For technical architecture details, refer to the child pages under Section 2 and Section 3.

Sources: [README.md:1-33](), [pyproject.toml:1-30]()

---

## What is TimesFM?

TimesFM is a decoder-only foundation model family designed for time-series forecasting [README.md:3-8](). The open-source repository provides the historical TimesFM 2.5 backend codebase (`src/timesfm`), the latest TimesFM 3.0 PyTorch implementation (`src/timesfm3/torch`), and the Apple Silicon MLX implementation (`src/timesfm3/mlx`) [README.md:25-33](), [pyproject.toml:26-30](). 

The model produces:
- **Univariate and Multivariate Forecasts** — native support for multi-channel multivariate series as well as individual univariate series [README.md:40-49]().
- **Covariate Support** — flexible handling of past-only and past-and-future dynamic covariates without requiring per-task fine-tuning [README.md:40-50]().
- **Quantile Forecasts** — distributional predictions across multiple quantile levels [README.md:173-180]().

The package is distributed under Apache-2.0 for code, though pretrained weights carry specific licensing terms depending on the version [README.md:58-65]().

Sources: [README.md:3-50](), [pyproject.toml:1-30]()

---

## Key Capabilities and Benchmark Standing

TimesFM 3.0 achieves top-tier performance across major public zero-shot forecasting benchmarks [README.md:41-57]().

| Capability / Benchmark | Status & Standing in TimesFM 3.0 |
|---|---|
| **fev-bench** | Rank #1 overall across 100 diverse real-world forecasting tasks [README.md:51-53]() |
| **TIME Benchmark** | Rank #1 overall across 50 domain datasets and 98 evaluation tasks [README.md:54-55]() |
| **GIFT-Eval** | Rank #1 among all foundation models [README.md:56-56]() |
| **Multivariate Forecasting** | Native multi-channel support [README.md:46-49]() |
| **Covariates** | Past-only and past-future dynamic covariate support [README.md:47-50]() |
| **Parameters** | 200M base model configurations [README.md:102-102]() |

Sources: [README.md:41-57]()

---

## Licensing Note for Pretrained Weights

While the TimesFM source code and model weights up to version 2.5 are distributed under the **Apache-2.0** license, the **TimesFM 3.0 pretrained weights** are distributed under a separate `timesfm-non-commercial-license-v1.0` license [README.md:58-65](). They are restricted to non-commercial and non-production use [README.md:62-65]().

Sources: [README.md:58-65]()

---

## Architecture and Code Entity Mapping

The repository organizes code into distinct namespaces separating the latest 3.0 implementations (`src/timesfm3`) from the archived 2.5 implementation (`src/timesfm`) [README.md:25-33](). 

### Natural Language to Code Entity Mapping: Core Architecture

Natural Language Concept Space to Code Entity mapping for TimesFM core evaluation and model interfaces.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Concept Space"]
      Eval["TimesFM 3.0 Evaluation Interface"]
      TorchModel["TimesFM 3.0 PyTorch Core Model"]
      Legacy2p5["TimesFM 2.5 Backends"]
    end

    subgraph CodeSpace["Code Entity Space"]
      TimesFM3Evaluator["TimesFM3Evaluator\n(src/timesfm3/torch/evaluator.py)"]
      ModelConfig["ModelConfig dataclass\n(src/timesfm3/torch/configs.py)"]
      TimesFM3Torch["TimesFM3Torch\n(src/timesfm3/torch/model.py)"]
      TimesFM2p5Torch["TimesFM_2p5_200M_torch\n(src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)"]
      TimesFM2p5Flax["TimesFM_2p5_200M_flax\n(src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)"]
    end

    Eval --> TimesFM3Evaluator
    Eval --> ModelConfig
    TorchModel --> TimesFM3Torch
    Legacy2p5 --> TimesFM2p5Torch
    Legacy2p5 --> TimesFM2p5Flax
```

Sources: [src/timesfm/__init__.py:17-34](), [README.md:159-167]()

### Natural Language to Code Entity Mapping: Execution Backends

Mapping execution backends from conceptual descriptions to concrete classes.

```mermaid
flowchart TD
    subgraph NL["Natural Language Concept Space"]
      MLXBackend["MLX Apple Silicon Backend"]
      TorchBackend["PyTorch Backend"]
    end

    subgraph Code["Code Entity Space"]
      MLXForecaster["TimesFM3MlxForecaster\n(src/timesfm3/mlx/timesfm3_forecaster.py)"]
      TorchForecaster["TimesFM3Evaluator\n(src/timesfm3/torch/evaluator.py)"]
    end

    MLXBackend --> MLXForecaster
    TorchBackend --> TorchForecaster
```

Sources: [pyproject.toml:23-30](), [README.md:121-129]()

---

## Package Extras and Dependencies

The `timesfm` package requires Python >=3.10 and relies on optional dependency groups defined in `pyproject.toml` [pyproject.toml:15-37]().

| Extra Group | Key Dependencies | Purpose |
|---|---|---|
| `torch` | `torch>=2.0.0` | Enables PyTorch execution backend [pyproject.toml:23-25]() |
| `mlx` | `mlx>=0.32`, `safetensors>=0.4.0`, `huggingface-hub>=0.24.0` | Enables Apple Silicon MLX backend [pyproject.toml:26-30]() |
| `flax` | `flax`, `jax[cuda]`, `orbax-checkpoint`, `optax`, `einshape`, `jaxtyping` | Enables JAX/Flax high-performance backend [pyproject.toml:31-38]() |
| `xreg` | `jax[cuda]`, `scikit-learn` | Enables external covariate regression models [pyproject.toml:39-42]() |
| *(none)* | `numpy>=1.26.4`, `huggingface_hub>=0.28.0`, `safetensors>=0.5.3` | Core hub interaction and array utilities [pyproject.toml:16-20]() |

Sources: [pyproject.toml:15-42]()

---

## Model Version Evolution

| Version | Context Length | Key Features | Code Location / Package |
|---|---|---|---|
| **1.0 / 2.0** | 512 – 2,048 | Frequency indicator, 500M params (v2.0) | `v1/` directory [README.md:27-33]() |
| **2.5** | 16,384 | 200M params, continuous quantile head, XReg covariates | `src/timesfm/` [README.md:27-29]() |
| **3.0** | 16,384 | Native multivariate, past/future covariates, non-autoregressive decode, MLX support | `src/timesfm3/` [README.md:25-26](), [README.md:38-50](), [pyproject.toml:26-30]() |

Sources: [README.md:25-50](), [README.md:98-107](), [pyproject.toml:26-30]()

---

## Child Pages

For further details, refer to the following child pages:
- [Installation and Setup](#1.1) — Detailed instructions on package installation using `pip` or `uv`, virtual environments, Python version constraints, and optional package extras (`torch`, `mlx`, `flax`, `xreg`).
- [Repository Structure](#1.2) — Overview of the directory tree, including `src/timesfm3` (`torch/` and `mlx/`), `src/timesfm`, testing suites, benchmark utilities, and agent skill configurations.
- [Package API and Backward-Compatibility Shims](#1.3) — Documentation of top-level lazy loading, conditional imports, and root-level re-export shims.

Sources: [README.md:121-147](), [pyproject.toml:1-49]()

---

